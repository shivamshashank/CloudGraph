"""Graph-Provenance Claim Scoring (GPCS) implementation.

Splits a generated analysis into claims, gathers the evidence recorded for the
incident, and checks each claim against it (see claim_verifier).

Until December 2026 this scored how close a claim's named service was in the
graph. It never compared the claim with the evidence, so "CPU rose to 37.52" and
"destroyed by a meteor" both scored 0.705.
"""

import json
import logging
import os
import re
from typing import Any, Callable

import requests
from fastapi import HTTPException

from app.database.neo4j_client import NEO4J_CONNECTION_ERRORS
from app.research.claim_verifier import (
    CONTRADICTED,
    NOT_ENOUGH,
    SUPPORTED,
    EvidenceIndex,
    is_measurement,
    verify_claim,
)
from app.retrieval.graph_traversal import graph_traversal_retriever
from app.schemas import GraphRAGSearchPayload

logger = logging.getLogger(__name__)

ClaimSearchFunc = Callable[[GraphRAGSearchPayload, str], dict[str, Any]]

# Kept for the CSV columns and the UI. It restates the verdict; it is not a
# probability.
TRUST_SCORES = {SUPPORTED: 1.0, NOT_ENOUGH: 0.5, CONTRADICTED: 0.0}

# More than any scenario or single pod holds in one time window.
MAX_GRAPH_RECORDS = 200


def _log_llm_request(provider: str, url: str, payload: dict) -> None:
    """Log the outgoing LLM call — safe to dump the payload verbatim since
    the API key lives in the headers, not here."""
    print(
        f"[LLM REQUEST] provider={provider} url={url}\n{json.dumps(payload, indent=2)}"
    )


def _log_llm_response(provider: str, status_code: int, raw_text: str) -> None:
    """Log the raw response body before any parsing — logged even on a
    non-2xx status, since seeing the actual error body is exactly what's
    needed to debug a bad request."""
    print(f"[LLM RESPONSE] provider={provider} status={status_code}\n{raw_text}")


_CHAT_COMPLETIONS_CONFIG = {
    "openai": (
        "https://api.openai.com/v1/chat/completions",
        "gpt-4o-mini",
    ),
    "gemini": (
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "gemini-1.5-flash",
    ),
    "deepseek": ("https://api.deepseek.com/chat/completions", "deepseek-v4-pro"),
}


def _chat_url(provider: str) -> str:
    """Where chat completions go. An experiment points DeepSeek at its gateway,
    which logs every call and enforces the spending cap."""
    if provider == "deepseek":
        base = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        return f"{base.rstrip('/')}/chat/completions"
    return _CHAT_COMPLETIONS_CONFIG[provider][0]


def _extra_settings(provider: str) -> dict:
    """DeepSeek thinks by default, and then ignores the temperature."""
    return {"thinking": {"type": "disabled"}} if provider == "deepseek" else {}


def _llm_timeout(provider: str) -> float:
    """Seconds to wait for one answer."""
    default = 180 if provider == "deepseek" else 60
    return float(os.getenv("LLM_TIMEOUT_SECONDS") or default)


def _key_from_environment(provider: str) -> str | None:
    """DeepSeek only ever gets its own key, never one of another provider."""
    if provider == "deepseek":
        return os.getenv("DEEPSEEK_API_KEY")
    return (
        os.getenv("OPENAI_API_KEY")
        or os.getenv("GEMINI_API_KEY")
        or os.getenv("META_API_KEY")
    )


def _call_chat_completions_provider(
    provider: str, default_model: str, req: dict[str, Any]
) -> dict[str, Any] | list[dict[str, Any]] | None:
    """OpenAI and Gemini share this /chat/completions shape."""
    url = _chat_url(provider)
    model = req["model"] or os.getenv("LLM_MODEL", default_model)
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": req["system_prompt"]},
            {"role": "user", "content": req["prompt"]},
        ],
        "temperature": req["temperature"],
        "response_format": {"type": "json_object"},
        **_extra_settings(provider),
    }
    _log_llm_request(provider, url, payload)
    res = requests.post(
        url, headers=req["headers"], json=payload, timeout=req["timeout"]
    )
    _log_llm_response(provider, res.status_code, res.text)
    res.raise_for_status()
    content = res.json()["choices"][0]["message"]["content"]
    return json.loads(content)


def _call_meta_provider(
    req: dict[str, Any],
) -> dict[str, Any] | list[dict[str, Any]] | None:
    """Meta uses a different, Responses-API-style surface (/v1/responses),
    not the chat-completions shape OpenAI/Gemini share.

    Request shape verified against a real example from the account owner
    (api.meta.ai/v1/responses). "instructions" for the system prompt and
    the response-parsing shape below are inferred from that example plus
    the OpenAI Responses API this endpoint appears to mirror — not
    independently confirmed.
    """
    url = "https://api.meta.ai/v1/responses"
    model = req["model"] or os.getenv("LLM_MODEL", "muse-spark-1.2")
    payload = {
        "model": model,
        "instructions": req["system_prompt"],
        "input": [
            {"role": "user", "content": [{"type": "input_text", "text": req["prompt"]}]}
        ],
        "temperature": req["temperature"],
        "stream": False,
    }
    _log_llm_request("meta", url, payload)
    res = requests.post(
        url, headers=req["headers"], json=payload, timeout=req["timeout"]
    )
    _log_llm_response("meta", res.status_code, res.text)
    res.raise_for_status()
    data = res.json()
    message_item = next(
        (item for item in data.get("output", []) if item.get("type") == "message"),
        None,
    )
    if not message_item or not message_item.get("content"):
        return None
    content = message_item["content"][0]["text"]
    return json.loads(content)


def call_llm(
    prompt: str,
    system_prompt: str = "You are an expert AIOps assistant. Output valid JSON.",
    llm_settings: dict[str, str] | None = None,
    temperature: float = 0.1,
) -> dict[str, Any] | list[dict[str, Any]] | None:
    """Execute direct LLM queries against OpenAI, Gemini, or Meta's API.

    llm_settings holds the three connection fields together (provider,
    api_key, model) rather than as separate parameters — the same
    consolidation GraphProvenanceClaimScorer.__init__ already uses for the
    same reason (keeps caller sites reading as "these three travel
    together," not an arbitrary parameter list).

    Returns the parsed JSON response, or None on failure (missing key,
    unsupported provider, unreachable server, malformed response).
    """
    llm_settings = llm_settings or {}
    provider = (
        (llm_settings.get("provider") or os.getenv("LLM_PROVIDER", "openai"))
        .lower()
        .strip()
    )
    api_key = llm_settings.get("api_key") or _key_from_environment(provider)
    if not api_key:
        return None

    req = {
        "prompt": prompt,
        "system_prompt": system_prompt,
        "model": llm_settings.get("model") or "",
        "temperature": temperature,
        "headers": {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        "timeout": _llm_timeout(provider),
    }

    try:
        if provider in _CHAT_COMPLETIONS_CONFIG:
            _, default_model = _CHAT_COMPLETIONS_CONFIG[provider]
            return _call_chat_completions_provider(provider, default_model, req)
        if provider == "meta":
            return _call_meta_provider(req)
    except (
        requests.RequestException,
        AttributeError,
        KeyError,
        IndexError,
        TypeError,
        ValueError,
    ):
        # Never raises: any provider or parse failure degrades to the caller's
        # heuristic extraction path.
        return None

    return None


class ClaimScoringError(RuntimeError):
    """Raised in strict mode when a claim could not be checked properly."""


class GraphProvenanceClaimScorer:
    """Implementation of Graph-Provenance Claim Scoring."""

    def __init__(
        self,
        llm_settings: dict[str, str] | None = None,
        scenario_id: str | None = None,
        strict: bool = False,
        subject: str | None = None,
    ):
        # The resource under investigation. Claims often leave it out ("CPU rose
        # to 37.52"), and it is where the graph walk starts.
        self.subject = subject
        # Scopes retrieval to one scenario. Unscoped, a claim can be "supported"
        # by another incident's evidence, which would invalidate the ablation.
        self.scenario_id = scenario_id
        # Evaluation runs set strict: a failed evidence lookup raises instead of
        # scoring the claim as if there had been no evidence.
        self.strict = strict
        self._evidence_errors: list[str] = []
        # How extract_claims last split its text: "llm" or "sentence_split".
        self.last_extraction_method: str | None = None
        # Without these, call_llm() has no credentials (the pod carries none as
        # env vars; the real key lives in Neo4j) and silently falls back to the
        # heuristic sentence-splitter. This was happening on every report run.
        llm_settings = llm_settings or {}
        self.llm_settings = {
            "provider": llm_settings.get("provider", ""),
            "api_key": llm_settings.get("api_key", ""),
            "model": llm_settings.get("model", ""),
        }

    def score_claims(
        self,
        analysis: dict[str, Any],
        search_func: ClaimSearchFunc,
        claims: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        """Score the claims extracted from an analysis against the evidence graph.

        Pass `claims` to score an already-extracted segmentation instead of
        re-extracting from `analysis`. Any caller that joins this output
        against another consumer of extract_claims *must* do so: extraction
        is an LLM call, so re-extracting the same text yields a different
        claim count and different text under the same positional "claim-N"
        id, and an id-based join across the two silently pairs unrelated
        claims (see self_consistency.generate_and_score's extracted_claims).
        """
        extraction = "supplied"
        if claims is None:
            claims = self.extract_claims(analysis)
            extraction = self.last_extraction_method
        if not callable(search_func):
            # The published runs passed the graphrag_search module instead of
            # the function. The TypeError was swallowed for every claim, so no
            # claim was ever scored against retrieved evidence.
            raise TypeError(f"search_func is not callable: {search_func!r}")

        self._evidence_errors = []
        evidence = self._collect_evidence(claims, search_func)
        if self._evidence_errors and self.strict:
            raise ClaimScoringError(
                "evidence lookup failed: " + "; ".join(self._evidence_errors)
            )
        scored_claims = [self._score_claim(claim, evidence) for claim in claims]

        total = len(scored_claims)

        def rate(*verdicts: str) -> float:
            matching = sum(claim["verdict"] in verdicts for claim in scored_claims)
            return round(matching / total, 3) if total else 0.0

        return {
            "unsupported_claim_rate": rate(CONTRADICTED, NOT_ENOUGH),
            "contradicted_claim_rate": rate(CONTRADICTED),
            "claim_count": total,
            "claims": scored_claims,
            "claim_extraction": extraction,
            "errors": sorted(set(self._evidence_errors)),
        }

    def _score_claim(
        self, claim: dict[str, str], evidence: EvidenceIndex
    ) -> dict[str, Any]:
        """Check one claim and list the records that decided it."""
        result = verify_claim(claim["text"], evidence)
        records = [evidence.records[source] for source in result.sources]
        return {
            "claim_id": claim["id"],
            "text": claim["text"],
            "claim_type": claim["type"],
            "verdict": result.verdict,
            "reason": result.reason,
            "trust_score": TRUST_SCORES[result.verdict],
            # True for "not enough evidence" as well as "contradicted".
            "unsupported": result.verdict != SUPPORTED,
            "supporting_evidence": records[:3],
        }

    def extract_claims(self, analysis: dict[str, Any]) -> list[dict[str, str]]:
        """Extract atomic claims from an analysis payload."""
        raw_text = " ".join(
            str(analysis.get(key, ""))
            for key in ("title", "summary", "cause")
            if analysis.get(key)
        )
        llm_claims = self._extract_claims_with_llm(raw_text)
        if llm_claims:
            self.last_extraction_method = "llm"
            return llm_claims

        logger.warning("LLM claim extraction failed; splitting into sentences")
        self.last_extraction_method = "sentence_split"
        raw_text = raw_text.replace(" - ", ". ")
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", raw_text)
            if sentence.strip()
        ]

        claims = []
        claim_id = 1
        for sentence in sentences:
            normalized = self._normalize_claim_text(sentence)
            if not normalized or len(normalized) < 20:
                continue
            claims.append(
                {
                    "id": f"claim-{claim_id}",
                    "text": normalized,
                    "type": self._guess_claim_type(normalized),
                }
            )
            claim_id += 1
        return claims

    def _extract_claims_with_llm(self, raw_text: str) -> list[dict[str, str]]:
        prompt = (
            "Extract the atomic factual claims from the following RCA summary. "
            "Return a JSON object with the key claims: a list of objects with "
            "keys claim_id, text, claim_type. "
            "claim_type must be one of "
            "temporal, causal, entity_relationship, state, general.\n\n"
            f"RCA text:\n{raw_text}\n\n"
            "Example output:\n"
            '{"claims": [{"claim_id": "claim-1", "text": "...", '
            '"claim_type": "state"}]}'
        )
        system_prompt = (
            "You are an expert claim extractor for AIOps incident reports. "
            "Output only JSON."
        )
        llm_res = call_llm(prompt, system_prompt, llm_settings=self.llm_settings)
        # Providers in JSON mode return an object, never a bare list.
        if isinstance(llm_res, dict):
            llm_res = llm_res.get("claims")
        if isinstance(llm_res, list):
            claims = []
            for item in llm_res:
                if isinstance(item, dict) and item.get("claim_id") and item.get("text"):
                    claims.append(
                        {
                            "id": str(item["claim_id"]),
                            "text": self._normalize_claim_text(str(item["text"])),
                            "type": item.get("claim_type", "general"),
                        }
                    )
            return claims
        return []

    def _normalize_claim_text(self, text: str) -> str:
        cleaned = re.sub(r"\s+", " ", text).strip()
        cleaned = cleaned.rstrip(".?")
        return cleaned

    def _guess_claim_type(self, claim: str) -> str:
        lower = claim.lower()
        if any(word in lower for word in ["before", "after", "during", "time"]):
            return "temporal"
        if any(word in lower for word in ["depends on", "belongs to", "calls", "uses"]):
            return "entity_relationship"
        if any(
            word in lower for word in ["failed", "crash", "error", "timed out", "oom"]
        ):
            return "state"
        if any(word in lower for word in ["cause", "reason", "because"]):
            return "causal"
        return "general"

    _ENTITY_KEYWORDS = ("service", "deployment", "pod", "node")

    def extract_entities(self, claim: str) -> list[str]:
        """Return the resource identifiers (pod/service/deployment/node
        names) mentioned in a claim, for evidence retrieval."""
        # Capture the full identifier ("payment-service-pod-7f"), not just up
        # through "pod": retrieve() matches seed.name exactly, so a truncated
        # term finds nothing. This made trust_score hard-zero for ~98% of claims
        # in a real 25-scenario run.
        # The leading group allows zero chars because "node-worker-01" starts
        # with the keyword itself; requiring a prefix char dropped every
        # node-level claim before retrieval was even attempted.
        names = re.findall(
            r"([A-Za-z0-9_-]*(?:"
            + "|".join(self._ENTITY_KEYWORDS)
            + r")[A-Za-z0-9_-]*)",
            claim,
            re.IGNORECASE,
        )
        names = [n for n in names if n and n.lower() not in self._ENTITY_KEYWORDS]
        if names:
            return list(dict.fromkeys(names))
        tokens = re.findall(r"[A-Za-z0-9_-]+", claim)
        return [
            t
            for t in dict.fromkeys(tokens)
            if any(kw in t.lower() for kw in self._ENTITY_KEYWORDS)
        ]

    def _record_evidence_error(self, step: str, exc: Exception) -> None:
        logger.warning("GPCS %s failed: %s", step, exc)
        self._evidence_errors.append(f"{step} failed: {exc}")

    def _collect_evidence(
        self, claims: list[dict[str, str]], search_func: ClaimSearchFunc
    ) -> EvidenceIndex:
        """Gather the records every claim in one analysis is checked against.

        The graph gives what is connected to the investigated resource and to
        any other resource the claims name. Search adds records the graph does
        not link. Neither affects a verdict by itself: a record counts only if
        it says what the claim says.
        """
        evidence = EvidenceIndex(subject=self.subject.lower() if self.subject else None)
        evidence.add_name(self.subject)
        seen: set[str] = set()

        entities = [self.subject] if self.subject else []
        for claim in claims:
            entities.extend(self.extract_entities(claim["text"]))
        for entity in dict.fromkeys(entities):
            self._add_graph_evidence(entity, evidence, seen)
        for claim in claims:
            self._add_search_evidence(claim["text"], search_func, evidence, seen)
        return evidence

    def _add_graph_evidence(
        self, entity: str, evidence: EvidenceIndex, seen: set[str]
    ) -> None:
        try:
            nodes = graph_traversal_retriever.retrieve(
                entity,
                depth=2,
                limit=MAX_GRAPH_RECORDS,
                scenario_id=self.scenario_id,
            )
            for node in nodes:
                properties = node.get("properties") or {}
                text = properties.get("message") or node.get("name")
                # Neo4j ids and vector ids differ, so match copies by text.
                key = str(properties.get("message") or node.get("id"))
                if key in seen:
                    continue
                seen.add(key)
                evidence.add_node(
                    node,
                    {
                        "id": properties.get("id") or node.get("id"),
                        "label": node.get("type", "node"),
                        "name": node.get("name"),
                        "text": text,
                        "hop_distance": node.get("hop_distance"),
                        "sources": ["graph"],
                    },
                )
        except (
            *NEO4J_CONNECTION_ERRORS,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ) as exc:
            self._record_evidence_error("graph lookup", exc)

    def _add_search_evidence(
        self,
        claim: str,
        search_func: ClaimSearchFunc,
        evidence: EvidenceIndex,
        seen: set[str],
    ) -> None:
        try:
            payload = GraphRAGSearchPayload(
                query=claim, depth=2, method="vector", scenario_id=self.scenario_id
            )
            for item in search_func(payload, method="vector").get("results") or []:
                text = str(item.get("detail") or "")
                if not text or text in seen:
                    continue
                label = str(item.get("label", "evidence")).lower()
                if label == "metric" and not is_measurement(text):
                    continue  # a summary, possibly of simulated values
                seen.add(text)
                evidence.add_text(
                    text,
                    {
                        "id": item.get("id"),
                        "label": label,
                        "name": item.get("name"),
                        "text": text,
                        "hop_distance": item.get("hop_distance"),
                        "sources": item.get("sources", ["vector"]),
                    },
                )
        except (ValueError, KeyError, TypeError, RuntimeError, HTTPException) as exc:
            self._record_evidence_error("search", exc)
