"""Self-consistency hallucination baseline — compared head-to-head with GPCS.

Self-consistency (Wang et al.-style) is the dominant model-internal
hallucination-detection family in the literature: generate the same answer
multiple times at elevated temperature and flag claims that don't recur
across samples. GPCS (`app.research.gpcs`) is evidence-grounded instead —
this module exists to produce a fair, apples-to-apples comparison between
the two (Contribution 2, `research/NOVEL_CONTRIBUTIONS.md`).

This is only a meaningful measurement when generations actually vary due to
real LLM stochasticity. It must never silently accept the deterministic
rule-based consensus fallback as if it were a valid sample — every claim
would trivially "recur" in 100% of identical generations, which is not a
measurement of anything.
"""

import datetime
import logging
import os
import re
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

import requests

from app.demo.system_seeding import is_system_scenario
from app.research.claim_verifier import CONFLICT, SAME, compare_claims, names_in
from app.research.diagnosis import (
    InvalidDiagnosis,
    answer_format,
    briefing,
    build_incident,
    read_diagnosis,
)
from app.research.gpcs import GraphProvenanceClaimScorer, call_llm
from app.research.llm_settings import load_stored_llm_settings
from app.services.embeddings import SentenceTransformerEmbedder

logger = logging.getLogger(__name__)

DEFAULT_N_SAMPLES = 3
DEFAULT_TEMPERATURE = 0.8
# Same semantic-equivalence threshold GPCS's design doc uses.
RECURRENCE_SIMILARITY_THRESHOLD = 0.8
# Breather between samples to avoid bursting past per-minute rate limits.
INTER_SAMPLE_DELAY_SECONDS = 2.0


class SelfConsistencyUnavailableError(RuntimeError):
    """Raised when a real, LLM-backed generation cannot be obtained.

    Covers: orchestrator unreachable, non-200 response, malformed body, or
    (critically) the orchestrator silently used its deterministic
    rule-based fallback instead of calling an LLM — detected via the
    `generation_source` field added to ConsensusEngine's response
    specifically so callers here can tell the difference.

    `retryable` is False when the underlying cause is a provider quota
    that a retry cannot fix (e.g. Groq's daily-tokens cap) — retrying
    those just burns more of an already-exhausted budget for a request
    that is structurally guaranteed to fail again. See
    `_is_quota_exhausted_reason`.
    """

    def __init__(self, message: str, retryable: bool = True):
        super().__init__(message)
        self.retryable = retryable


# Substrings seen in real provider error bodies (Groq's TPD 429, OpenAI's
# rate_limit_exceeded) that mean a hard quota, not a transient burst.
_QUOTA_EXHAUSTED_MARKERS = (
    "tokens per day",
    "rate_limit_exceeded",
    "429",
    "too many requests",
    # The spending cap of an experiment, or an empty account.
    "402 client error",
)


def _is_quota_exhausted_reason(reason: Optional[str]) -> bool:
    if not reason:
        return False
    text = reason.lower()
    return any(marker in text for marker in _QUOTA_EXHAUSTED_MARKERS)


MAX_ATTEMPTS_PER_SAMPLE = 3

# Called once per /orchestrate attempt, success or failure, with a JSON record:
# {timestamp, scenario_id, request, status_code, response, error}. llm_api_key is
# redacted before the logger sees it. This is for experiment auditability, never
# to persist a credential.
RequestLogger = Callable[[Dict[str, Any]], None]


def _sanitize_request_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    sanitized = dict(payload)
    if sanitized.get("llm_api_key"):
        sanitized["llm_api_key"] = "<redacted>"
    return sanitized


def _request_one_sample(
    scenario: Dict[str, Any],
    temperature: float,
    orch_addr: str,
    request_logger: Optional[RequestLogger] = None,
    retrieval_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Request one real, LLM-backed RCA generation for a scenario.

    retrieval_results is the only evidence the agents receive (see
    build_incident_request). Empty is the no-context floor; the raw and
    hybrid conditions pass their retrieval, so only the context varies.

    That injection was broken from the introduction of this path until it was
    fixed: the envelope built here lacked the "status" key the
    investigation-engine guard tested, so retrieval was dropped before prompt
    construction and raw/hybrid sent byte-identical prompts to none. Results
    produced before the fix do not vary the context condition at all. See
    _retrieval_envelope() and docs/TRACE_RAW.md.
    """
    llm_settings = load_stored_llm_settings()
    request_payload = {
        **build_incident_request(scenario, retrieval_results),
        "llm_temperature": temperature,
        "llm_provider": llm_settings.get("provider"),
        "llm_api_key": llm_settings.get("api_key"),
        "llm_model": llm_settings.get("model"),
    }

    def _log(
        status_code: Optional[int], response_body: Any, error: Optional[str]
    ) -> None:
        if request_logger is None:
            return
        request_logger(
            {
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "scenario_id": scenario["id"],
                # Retrieval size and provenance per call, so cross-scenario
                # contamination is auditable from the log. Previously it could
                # only be reconstructed by string-matching other scenarios'
                # entity names, which is how a full invalid run went unnoticed.
                "n_retrieval_results": len(retrieval_results or []),
                "retrieval_scenario_ids": sorted(
                    {
                        str(item.get("metadata", {}).get("scenario_id"))
                        for item in (retrieval_results or [])
                        if isinstance(item, dict)
                        and item.get("metadata", {}).get("scenario_id")
                    }
                ),
                "request": _sanitize_request_payload(request_payload),
                "status_code": status_code,
                "response": response_body,
                "error": error,
            }
        )

    try:
        response = requests.post(
            f"{orch_addr.rstrip('/')}/orchestrate",
            json=request_payload,
            # Must exceed the orchestrator's 360s wait plus 60s for consensus. In
            # an experiment the gateway may repeat a slow call several times.
            timeout=4000 if is_system_scenario(scenario) else 600,
        )
    except requests.RequestException as exc:
        _log(None, None, str(exc))
        raise SelfConsistencyUnavailableError(
            f"agent-orchestrator unreachable at {orch_addr}: {exc}"
        ) from exc

    if response.status_code != 200:
        _log(response.status_code, None, f"HTTP {response.status_code}")
        raise SelfConsistencyUnavailableError(
            f"agent-orchestrator returned HTTP {response.status_code} "
            f"for scenario {scenario['id']}: {response.text[:300]}",
            retryable=not _is_quota_exhausted_reason(response.text),
        )

    rdata = response.json()
    _log(response.status_code, rdata, None)
    consensus = rdata.get("consensus")
    if rdata.get("status") != "success" or not consensus:
        raise SelfConsistencyUnavailableError(
            f"agent-orchestrator response missing consensus for "
            f"scenario {scenario['id']}: {rdata}"
        )
    if consensus.get("generation_source") != "llm":
        failure_reason = consensus.get("llm_failure_reason")
        quota_exhausted = _is_quota_exhausted_reason(failure_reason)
        detail = (
            f" Underlying error: {failure_reason}"
            if failure_reason
            else " No LLM provider configured yet (set one on the Settings "
            "page), or the provider request itself failed."
        )
        raise SelfConsistencyUnavailableError(
            "agent-orchestrator used its deterministic rule-based fallback "
            "instead of a real LLM call —" + detail + " self-consistency "
            "cannot be measured without genuine sample-to-sample variation.",
            retryable=not quota_exhausted,
        )
    if failed_specialists(consensus):
        raise SelfConsistencyUnavailableError(
            "specialists fell back to rules after a failed LLM call: "
            f"{failed_specialists(consensus)}"
        )
    return _with_diagnosis(consensus, scenario)


def _with_diagnosis(answer: Dict[str, Any], scenario: Dict[str, Any]) -> Dict[str, Any]:
    """Add the diagnosis to be scored, or fail if the answer has none.

    Only whole-system incidents ask for one.
    """
    if not is_system_scenario(scenario):
        return answer
    try:
        diagnosis = read_diagnosis(answer, scenario["services"])
    except InvalidDiagnosis as exc:
        raise SelfConsistencyUnavailableError(
            f"the diagnosis for {scenario['id']} has the wrong form: {exc}"
        ) from exc
    return {**answer, "diagnosis": diagnosis}


RETRY_BACKOFF_SECONDS = 4.0


# Bookkeeping that tells a model it is inside a benchmark, or which case it is.
_INTERNAL_KEYS = frozenset(
    {
        "id",
        "source_id",
        "scenario_id",
        "is_benchmark",
        "embedding_backend",
        "embedding",
        "hash",
    }
)
_SCENARIO_MARKER = re.compile(r"\brcaeval-\d+", re.IGNORECASE)


def _strip_internal(value: Any) -> Any:
    """Remove benchmark bookkeeping from evidence before it enters a prompt."""
    if isinstance(value, dict):
        return {
            key: _strip_internal(item)
            for key, item in value.items()
            if key not in _INTERNAL_KEYS
        }
    if isinstance(value, (list, tuple)):
        return [_strip_internal(item) for item in value]
    if isinstance(value, str):
        return _SCENARIO_MARKER.sub("incident", value)
    return value


def build_incident_request(
    scenario: Dict[str, Any], retrieval_results: Optional[List[Dict[str, Any]]]
) -> Dict[str, Any]:
    """The /orchestrate payload shared by every evaluation path.

    Agents get the affected service's name and whatever this context condition
    retrieved, and nothing else. error_logs used to carry all observed symptoms
    in every condition, and the agents also read the seeded graph directly, so
    "none" was not a no-context floor and raw/hybrid mostly repeated evidence
    that was already present. The dataset records no pod status, so none is
    claimed.

    For a whole-system incident the agents get what users noticed and the names
    of all services instead of one suspect (see app.research.diagnosis).
    """
    if is_system_scenario(scenario):
        return {
            "incident": build_incident(scenario, retrieval_results),
            "direct_telemetry": False,
        }
    return {
        "pod_id": scenario["target_entity"],
        "pod_name": scenario["target_entity"],
        "pod_status": "Unknown",
        "namespace": "cloudgraph-system",
        "error_logs": [],
        "evidence_context": [],
        "direct_telemetry": False,
        "retrieval_context": _retrieval_envelope(retrieval_results),
    }


def failed_specialists(consensus: Dict[str, Any]) -> List[str]:
    """Names of the specialists whose LLM call failed, if any."""
    return [
        str(agent.get("name"))
        for agent in consensus.get("agents") or []
        if agent.get("llm_failed")
    ]


def _retrieval_envelope(retrieval_results):
    """Build the retrieval_context payload for an /orchestrate request.

    Carries BOTH "results" (the items, which the specialists inject into their
    prompts) and "status" (the key the live path's envelope uses). Emitting
    both keeps one contract for a field that previously had two: the research
    path sent {"results": [...]} with no status, the investigation-engine
    guard tested status only, and every retrieved item was dropped before
    prompt construction. See investigation-engine `_retrieval_items()`.

    "status" is "empty" rather than "success" when there is nothing to send,
    so the `none` condition stays a true floor instead of injecting an empty
    evidence block.
    """
    items = _strip_internal(list(retrieval_results or []))
    return {
        "status": "success" if items else "empty",
        "source": "evaluation-retrieval",
        "summary": f"Retrieved {len(items)} evidence items for this scenario.",
        "results": items,
    }


def _generate_one_sample(
    scenario: Dict[str, Any],
    temperature: float,
    orch_addr: str,
    request_logger: Optional[RequestLogger] = None,
    retrieval_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Request one real, LLM-backed generation, retrying transient failures
    with a backoff delay between attempts.

    The orchestrator chains 6 sequential LLM calls (5 specialists + 1
    consensus), each subject to ordinary real-world API flakiness — most
    commonly a token-per-minute burst limit (Groq's free tier is 12K TPM,
    easily exceeded by 6 back-to-back calls fired in under 2 seconds).
    Retrying instantly just re-hits the same wall; a short backoff gives
    the provider's rate-limit window time to refill. Retrying is honest —
    each attempt is still a genuine, non-fabricated request — unlike
    silently accepting a rule-based fallback would be.
    """
    last_error: Optional[SelfConsistencyUnavailableError] = None
    for attempt in range(1, MAX_ATTEMPTS_PER_SAMPLE + 1):
        try:
            return _request_one_sample(
                scenario,
                temperature,
                orch_addr,
                request_logger=request_logger,
                retrieval_results=retrieval_results,
            )
        except SelfConsistencyUnavailableError as exc:
            last_error = exc
            logger.warning(
                "Sample generation attempt %d/%d failed for scenario '%s': %s",
                attempt,
                MAX_ATTEMPTS_PER_SAMPLE,
                scenario["id"],
                exc,
            )
            if not exc.retryable:
                # Hard provider quota: retrying only spends more of an
                # already-exhausted budget.
                logger.warning(
                    "Non-retryable quota failure for scenario '%s' — "
                    "stopping after 1 attempt instead of %d.",
                    scenario["id"],
                    MAX_ATTEMPTS_PER_SAMPLE,
                )
                break
            if attempt < MAX_ATTEMPTS_PER_SAMPLE:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    raise SelfConsistencyUnavailableError(
        f"all attempts failed for scenario '{scenario['id']}': {last_error}",
        retryable=last_error.retryable if last_error else True,
    ) from last_error


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    """Both vectors come from SentenceTransformerEmbedder, which L2-
    normalizes — dot product is therefore already cosine similarity."""
    return sum(x * y for x, y in zip(a, b))


def _generate_samples(
    scenario: Dict[str, Any],
    n_samples: int,
    temperature: float,
    call_options: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Generate n_samples real RCA analyses, spacing calls out rather than
    bursting all n_samples * 6 calls back to back — same token-per-minute
    rationale as the retry backoff in _generate_one_sample.

    call_options holds orch_addr/request_logger/retrieval_results
    together — the same rarely-all-set "advanced wiring" bundling
    generate_and_score's own call_options param uses, so this stays under
    the argument-count threshold.
    """
    generations = []
    for i in range(n_samples):
        if i > 0:
            time.sleep(INTER_SAMPLE_DELAY_SECONDS)
        generations.append(
            _generate_one_sample(
                scenario,
                temperature,
                call_options["orch_addr"],
                request_logger=call_options.get("request_logger"),
                retrieval_results=call_options.get("retrieval_results"),
            )
        )
    return generations


def _extract_all_claims(
    scorer: GraphProvenanceClaimScorer, generations: List[Dict[str, Any]]
) -> List[List[Dict[str, str]]]:
    """Segment every generation with the LLM extractor, or fail.

    extract_claims falls back to sentence splitting when its LLM call fails.
    Mixing the two segmentations in one comparison changes claim counts and
    wording, and it happened unreported in two published runs.
    """
    extracted = []
    for generation in generations:
        for attempt in range(1, MAX_ATTEMPTS_PER_SAMPLE + 1):
            claims = scorer.extract_claims(generation)
            if scorer.last_extraction_method == "llm":
                extracted.append(claims)
                break
            if attempt < MAX_ATTEMPTS_PER_SAMPLE:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
        else:
            raise SelfConsistencyUnavailableError(
                "LLM claim extraction failed on every attempt"
            )
    return extracted


def _score_claim_recurrence(
    primary_claims: List[Dict[str, Any]],
    other_generations: List[List[Dict[str, Any]]],
    embedder: SentenceTransformerEmbedder,
    names: Iterable[str] = (),
) -> Tuple[List[Dict[str, Any]], int]:
    """Score how often each primary claim recurs in the other generations.

    A claim recurs in a generation if a claim there is close in wording (cosine
    >= RECURRENCE_SIMILARITY_THRESHOLD) and also agrees with it. Wording alone
    is not enough: "caused" and "did not cause" score 0.96. A close claim that
    says the opposite counts as a conflict, and a generation that contains one
    does not count as agreeing.

    A claim is unsupported if it recurs in fewer than half of the other
    generations. names are the known service names, used to tell apart claims
    that differ only in the service.
    """
    names = set(names)
    other_vectors = [
        [(claim["text"], embedder.embed(claim["text"])) for claim in claims]
        for claims in other_generations
    ]
    scored_claims = []
    for claim in primary_claims:
        vector = embedder.embed(claim["text"])
        recurrences = conflicts = 0
        for generation in other_vectors:
            relations = {
                compare_claims(claim["text"], text, names)
                for text, other in generation
                if _cosine_similarity(vector, other) >= RECURRENCE_SIMILARITY_THRESHOLD
            }
            recurrences += SAME in relations and CONFLICT not in relations
            conflicts += CONFLICT in relations
        n_other = len(other_generations)
        recurrence_rate = round(recurrences / n_other, 3) if n_other else 0.0
        scored_claims.append(
            {
                "claim_id": claim["id"],
                "text": claim["text"],
                "claim_type": claim["type"],
                "recurrence_count": recurrences,
                "conflict_count": conflicts,
                "n_other_generations": n_other,
                "recurrence_rate": recurrence_rate,
                "unsupported": recurrence_rate < 0.5,
            }
        )
    return scored_claims, sum(claim["unsupported"] for claim in scored_claims)


def _service_names(scenario: Dict[str, Any]) -> set[str]:
    """Service names in the scenario's telemetry. Only used to read claims."""
    if is_system_scenario(scenario):
        return set(scenario["services"])
    return names_in(scenario.get("observed_symptoms") or []) | {
        scenario["target_entity"]
    }


def generate_and_score(
    scenario: Dict[str, Any],
    n_samples: int = DEFAULT_N_SAMPLES,
    temperature: float = DEFAULT_TEMPERATURE,
    call_options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate n_samples real RCA analyses for a scenario at elevated
    temperature and score self-consistency.

    A claim from the first ("primary") generation is treated as supported
    if an agreeing claim (see _score_claim_recurrence) recurs in at least half
    of the *other* n_samples - 1 generations — matching GPCS's own claim-level
    granularity so the two methods are comparable claim-for-claim, not just in
    aggregate.

    Uses GraphProvenanceClaimScorer.extract_claims for claim segmentation —
    the identical extractor GPCS uses — so the comparison is fair: the same
    text is split into the same claims by both methods, only the
    verification mechanism differs.

    The returned "extracted_claims" is that exact segmentation of the
    primary generation, and callers comparing against GPCS must hand it
    back to score_claims(claims=...) rather than letting GPCS re-extract.
    extract_claims is an LLM call, so a second invocation on the same text
    returns a *different* segmentation — a different claim count, and
    different text under the same positional "claim-N" id. Joining the two
    outputs by claim_id then silently pairs unrelated claims.

    call_options holds the advanced/rarely-set wiring together —
    orch_addr (defaults to AGENT_ORCHESTRATOR_URL), request_logger, and
    retrieval_results (None by default — no evidence reaches the agents;
    passing Day 3's raw-context or ranked-hybrid retrieval results here
    runs the identical generation+scoring pipeline against a different
    context condition — see app/research/report_runner.py).
    """
    if n_samples < 2:
        raise ValueError("self-consistency requires at least 2 samples")

    call_options = call_options or {}
    orch_addr = call_options.get("orch_addr") or os.getenv(
        "AGENT_ORCHESTRATOR_URL", "http://localhost:8082"
    )
    llm_settings = load_stored_llm_settings()
    scorer = GraphProvenanceClaimScorer(llm_settings=llm_settings)
    embedder = SentenceTransformerEmbedder()

    generations = _generate_samples(
        scenario,
        n_samples,
        temperature,
        {
            "orch_addr": orch_addr,
            "request_logger": call_options.get("request_logger"),
            "retrieval_results": call_options.get("retrieval_results"),
        },
    )

    claims_per_generation = _extract_all_claims(scorer, generations)
    primary_claims = claims_per_generation[0]
    scored_claims, unsupported = _score_claim_recurrence(
        primary_claims,
        claims_per_generation[1:],
        embedder,
        _service_names(scenario),
    )

    total = len(scored_claims)
    return {
        "unsupported_claim_rate": round(unsupported / total, 3) if total else None,
        "claim_count": total,
        "claims": scored_claims,
        "extracted_claims": primary_claims,
        "n_samples": n_samples,
        "temperature": temperature,
        "generations": generations,
    }


# ---------------------------------------------------------------------------
# Matched-compute control (research/NOVEL_CONTRIBUTIONS.md Contribution 5,
# 7_DAY_SPRINT_CHECKLIST.md Day 4): "self-consistency ensemble of a single
# LLM at matched call-count" — one direct LLM call given the same evidence
# the real orchestrator's specialists would see, with none of the 5-agent
# specialization or consensus voting. Sampled DEFAULT_MATCHED_COMPUTE_
# SAMPLES times (matching the real system's ~5-6 calls/scenario) and
# self-consistency-scored the same way as generate_and_score above, so the
# two arms are comparable except for the one variable this control isolates
# — architecture (5 specialists + consensus) vs. raw compute (N independent
# single-LLM samples).
# ---------------------------------------------------------------------------

DEFAULT_MATCHED_COMPUTE_SAMPLES = 5


def _build_single_llm_prompt(
    scenario: Dict[str, Any], retrieval_text: str
) -> Tuple[str, str]:
    """Same task the real ConsensusEngine performs (produce title/summary/
    cause from telemetry), but as one direct call with no specialist
    agents in between — this is the isolated variable for the control.

    For a whole-system incident the task and answer format are word for word
    those of the main agent."""
    if is_system_scenario(scenario):
        parts = [
            "You are investigating an incident.",
            briefing(scenario),
            f"Evidence:\n{retrieval_text}" if retrieval_text else "",
            answer_format(),
        ]
        return "\n\n".join(filter(None, parts)), (
            "You are an expert incident investigator. You output strictly JSON."
        )
    evidence_section = (
        f"\n\nRetrieved evidence:\n{retrieval_text}" if retrieval_text else ""
    )
    prompt = (
        f"You are investigating an incident affecting pod "
        f"'{scenario['target_entity']}' (status: Unknown)."
        f"{evidence_section}\n\n"
        f"Determine the root cause. Your response MUST be a JSON object "
        f"with fields:\n"
        f"- 'title': A short title.\n"
        f"- 'summary': A high-level description of impact.\n"
        f"- 'cause': A detailed explanation of the root cause.\n"
    )
    system_prompt = (
        "You are an expert AIOps incident investigator working alone, "
        "with no other agents to consult. You output strictly JSON."
    )
    return prompt, system_prompt


def _generate_one_llm_only_sample(
    scenario: Dict[str, Any],
    temperature: float,
    llm_settings: Dict[str, Any],
    retrieval_text: str,
    request_logger: Optional[RequestLogger] = None,
) -> Dict[str, Any]:
    """One direct call_llm() invocation — no orchestrator, no specialists.

    Retries transient failures the same way _generate_one_sample does
    (call_llm's own contract is "never raise," so a None return here means
    a real failure — missing key, unreachable provider, malformed
    response — not a signal to fabricate a result).
    """
    prompt, system_prompt = _build_single_llm_prompt(scenario, retrieval_text)
    last_error: Optional[str] = None
    for attempt in range(1, MAX_ATTEMPTS_PER_SAMPLE + 1):
        llm_res = call_llm(
            prompt, system_prompt, llm_settings=llm_settings, temperature=temperature
        )
        if request_logger is not None:
            request_logger(
                {
                    "timestamp": datetime.datetime.now(
                        datetime.timezone.utc
                    ).isoformat(),
                    "scenario_id": scenario["id"],
                    "request": {
                        "provider": llm_settings.get("provider"),
                        "model": llm_settings.get("model"),
                        "temperature": temperature,
                        "prompt": prompt,
                    },
                    "response": llm_res,
                    "error": None if llm_res else "call_llm returned None",
                }
            )
        if llm_res and all(k in llm_res for k in ("title", "summary", "cause")):
            generation = {
                "title": str(llm_res["title"]),
                "summary": str(llm_res["summary"]),
                "cause": str(llm_res["cause"]),
                "generation_source": "llm",
            }
            if not is_system_scenario(scenario):
                return generation
            try:
                diagnosis = read_diagnosis(llm_res, scenario["services"])
                return {**generation, "diagnosis": diagnosis}
            except InvalidDiagnosis as exc:
                last_error = f"the diagnosis has the wrong form: {exc}"
        else:
            last_error = "call_llm returned None or an incomplete response"
        logger.warning(
            "Single-LLM sample attempt %d/%d failed for scenario '%s': %s",
            attempt,
            MAX_ATTEMPTS_PER_SAMPLE,
            scenario["id"],
            last_error,
        )
        if attempt < MAX_ATTEMPTS_PER_SAMPLE:
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    raise SelfConsistencyUnavailableError(
        f"all attempts failed for scenario '{scenario['id']}': {last_error}"
    )


def _generate_llm_only_samples(
    scenario: Dict[str, Any],
    generation_config: Dict[str, Any],
    request_logger: Optional[RequestLogger],
) -> List[Dict[str, Any]]:
    """Generate generation_config["n_samples"] independent direct
    generations, spacing calls out the same way _generate_samples does for
    the orchestrator-based path.

    generation_config holds n_samples/temperature/llm_settings/
    retrieval_text together — the same per-call-site bundling call_llm's
    llm_settings dict uses, so this stays under the argument-count
    threshold without losing any of the four fields each sample needs.
    """
    generations = []
    for i in range(generation_config["n_samples"]):
        if i > 0:
            time.sleep(INTER_SAMPLE_DELAY_SECONDS)
        generations.append(
            _generate_one_llm_only_sample(
                scenario,
                generation_config["temperature"],
                generation_config["llm_settings"],
                generation_config["retrieval_text"],
                request_logger=request_logger,
            )
        )
    return generations


def generate_and_score_single_llm(
    scenario: Dict[str, Any],
    n_samples: int = DEFAULT_MATCHED_COMPUTE_SAMPLES,
    temperature: float = DEFAULT_TEMPERATURE,
    request_logger: Optional[RequestLogger] = None,
    retrieval_text: str = "",
) -> Dict[str, Any]:
    """The matched-compute control's "single LLM" arm: n_samples independent
    direct generations (no specialist orchestration), self-consistency-
    scored identically to generate_and_score so the two arms differ only in
    architecture, not in how "unsupported" is measured.

    retrieval_text should come from whatever context condition the real
    5-agent baseline being compared against used (format
    it with evaluation.extract_text_from_results, or for a whole-system incident
    join diagnosis.evidence_lines, which is what the agents get) — otherwise a
    difference in input evidence, not architecture, would explain any gap.
    """
    if n_samples < 2:
        raise ValueError("self-consistency requires at least 2 samples")

    llm_settings = load_stored_llm_settings()
    scorer = GraphProvenanceClaimScorer(
        llm_settings=llm_settings,
    )
    embedder = SentenceTransformerEmbedder()

    generations = _generate_llm_only_samples(
        scenario,
        {
            "n_samples": n_samples,
            "temperature": temperature,
            "llm_settings": llm_settings,
            "retrieval_text": retrieval_text,
        },
        request_logger,
    )

    claims_per_generation = _extract_all_claims(scorer, generations)
    primary_claims = claims_per_generation[0]
    scored_claims, unsupported = _score_claim_recurrence(
        primary_claims,
        claims_per_generation[1:],
        embedder,
        _service_names(scenario),
    )

    total = len(scored_claims)
    return {
        "unsupported_claim_rate": round(unsupported / total, 3) if total else None,
        "claim_count": total,
        "claims": scored_claims,
        "extracted_claims": primary_claims,
        "n_samples": n_samples,
        "temperature": temperature,
        "generations": generations,
        "llm_call_count": n_samples,
    }
