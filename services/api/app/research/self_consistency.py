"""Asks for a diagnosis several times and measures which claims come back.

Self-consistency (Wang et al.) generates the same answer several times at a raised
temperature and flags claims that do not recur. It is compared with checking claims
against the evidence (app.research.claim_verifier).

This only means something if the answers really vary. A rule-based fallback answer
must never pass as a sample: it is the same every time, so every claim would "recur".
"""

import logging
import os
import time
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

from app.research.claim_verifier import CONFLICT, SAME, compare_claims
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


def _request_one_sample(
    scenario: Dict[str, Any],
    temperature: float,
    orch_addr: str,
    retrieval_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Request one real diagnosis from the five agents and the main agent.

    retrieval_results is the only evidence they receive, so between conditions only
    the evidence varies. Empty means the task alone.
    """
    llm_settings = load_stored_llm_settings()
    try:
        response = requests.post(
            f"{orch_addr.rstrip('/')}/orchestrate",
            json={
                "incident": build_incident(scenario, retrieval_results),
                "direct_telemetry": False,
                "llm_temperature": temperature,
                "llm_provider": llm_settings.get("provider"),
                "llm_api_key": llm_settings.get("api_key"),
                "llm_model": llm_settings.get("model"),
            },
            # Long, because the gateway may repeat a slow call several times.
            timeout=4000,
        )
    except requests.RequestException as exc:
        raise SelfConsistencyUnavailableError(
            f"agent-orchestrator unreachable at {orch_addr}: {exc}"
        ) from exc

    if response.status_code != 200:
        raise SelfConsistencyUnavailableError(
            f"agent-orchestrator returned HTTP {response.status_code} "
            f"for scenario {scenario['id']}: {response.text[:300]}",
            retryable=not _is_quota_exhausted_reason(response.text),
        )

    rdata = response.json()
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
    """Add the diagnosis to be scored, or fail if the answer has none."""
    try:
        diagnosis = read_diagnosis(answer, scenario["services"])
    except InvalidDiagnosis as exc:
        raise SelfConsistencyUnavailableError(
            f"the diagnosis for {scenario['id']} has the wrong form: {exc}"
        ) from exc
    return {**answer, "diagnosis": diagnosis}


RETRY_BACKOFF_SECONDS = 4.0


def failed_specialists(consensus: Dict[str, Any]) -> List[str]:
    """Names of the specialists whose LLM call failed, if any."""
    return [
        str(agent.get("name"))
        for agent in consensus.get("agents") or []
        if agent.get("llm_failed")
    ]


def _generate_one_sample(
    scenario: Dict[str, Any],
    temperature: float,
    orch_addr: str,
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

    call_options holds orch_addr/retrieval_results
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

    call_options holds the rarely-set wiring together: orch_addr (defaults to
    AGENT_ORCHESTRATOR_URL) and retrieval_results, the evidence of this condition
    (none by default).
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
            "retrieval_results": call_options.get("retrieval_results"),
        },
    )

    claims_per_generation = _extract_all_claims(scorer, generations)
    primary_claims = claims_per_generation[0]
    scored_claims, unsupported = _score_claim_recurrence(
        primary_claims,
        claims_per_generation[1:],
        embedder,
        scenario["services"],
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


# --- One LLM instead of five agents --------------------------------------------
#
# The same evidence as the hybrid agents get, the same task and the same number of
# tries, but one direct call per try. Any difference is due to the agents.


def _build_single_llm_prompt(
    scenario: Dict[str, Any], retrieval_text: str
) -> Tuple[str, str]:
    """The task and answer format are word for word those of the main agent."""
    parts = [
        "You are investigating an incident.",
        briefing(scenario),
        f"Evidence:\n{retrieval_text}" if retrieval_text else "",
        answer_format(),
    ]
    return "\n\n".join(filter(None, parts)), (
        "You are an expert incident investigator. You output strictly JSON."
    )


def _generate_one_llm_only_sample(
    scenario: Dict[str, Any],
    temperature: float,
    llm_settings: Dict[str, Any],
    retrieval_text: str,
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
        if llm_res and all(k in llm_res for k in ("title", "summary", "cause")):
            generation = {
                "title": str(llm_res["title"]),
                "summary": str(llm_res["summary"]),
                "cause": str(llm_res["cause"]),
                "generation_source": "llm",
            }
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
            )
        )
    return generations


def generate_and_score_single_llm(
    scenario: Dict[str, Any],
    n_samples: int = DEFAULT_N_SAMPLES,
    temperature: float = DEFAULT_TEMPERATURE,
    retrieval_text: str = "",
) -> Dict[str, Any]:
    """The "single" condition: direct answers of one LLM, scored exactly like
    those of the agents in generate_and_score.

    retrieval_text must be the lines the hybrid agents get (evidence_lines), or a
    difference in evidence could explain any gap.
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
    )

    claims_per_generation = _extract_all_claims(scorer, generations)
    primary_claims = claims_per_generation[0]
    scored_claims, unsupported = _score_claim_recurrence(
        primary_claims,
        claims_per_generation[1:],
        embedder,
        scenario["services"],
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
