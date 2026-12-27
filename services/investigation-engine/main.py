# Five specialist agents live in this service; splitting them across modules
# would separate each from the shared prompt scaffolding they depend on.
# pylint: disable=too-many-lines
"""Investigation Engine Service with AIOps agents analyzing cluster telemetry."""

import json
import os
import re
import http.server
import socketserver
import traceback
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any
import requests

try:
    from neo4j import GraphDatabase
    from neo4j.exceptions import Neo4jError, ServiceUnavailable

    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False

    class Neo4jError(Exception):
        """Stub for neo4j.exceptions.Neo4jError when driver is unavailable."""

    class ServiceUnavailable(Exception):
        """Stub for neo4j.exceptions.ServiceUnavailable when driver is unavailable."""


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


def _parse_answer(content: Any) -> dict:
    """The model's answer as a JSON object. Anything else is a failed call."""
    if not content:
        raise ValueError("the model returned an empty answer")
    answer = json.loads(content)
    if not isinstance(answer, dict):
        raise ValueError(f"the model did not return a JSON object: {content[:200]!r}")
    return answer


def call_llm(  # pylint: disable=too-many-arguments,too-many-locals
    prompt: str,
    system_prompt: str = (
        "You are a helpful AIOps assistant. Output strictly valid JSON."
    ),
    provider: str = "",
    api_key: str = "",
    model: str = "",
    temperature: float = 0.1,
) -> dict:
    """Make a direct HTTP request to the configured cloud LLM provider and
    return parsed JSON. OpenAI and Gemini both expose an OpenAI-compatible
    /chat/completions surface, so they share one request shape. Meta uses a
    different, Responses-API-style surface (/v1/responses) with its own
    request/response shape — handled separately below.
    """
    provider = (provider or os.getenv("LLM_PROVIDER", "openai")).lower().strip()
    api_key = api_key or _key_from_environment(provider)
    if not api_key:
        raise ValueError(
            f"No API key configured for provider {provider!r} — connect one "
            "via the Settings page."
        )
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    if provider in _CHAT_COMPLETIONS_CONFIG:
        url, default_model = _chat_url(provider), _CHAT_COMPLETIONS_CONFIG[provider][1]
        model = model or os.getenv("LLM_MODEL", default_model)
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": temperature,
            **_extra_settings(provider),
        }
        _log_llm_request(provider, url, payload)
        res = requests.post(
            url, headers=headers, json=payload, timeout=_llm_timeout(provider)
        )
        _log_llm_response(provider, res.status_code, res.text)
        res.raise_for_status()
        return _parse_answer(res.json()["choices"][0]["message"]["content"])

    if provider == "meta":
        # Shape taken from one real api.meta.ai/v1/responses example plus the
        # OpenAI Responses API it mirrors, not from Meta's docs.
        url = "https://api.meta.ai/v1/responses"
        model = model or os.getenv("LLM_MODEL", "muse-spark-1.2")
        payload = {
            "model": model,
            "instructions": system_prompt,
            "input": [
                {
                    "role": "user",
                    "content": [{"type": "input_text", "text": prompt}],
                }
            ],
            "temperature": temperature,
            "stream": False,
        }
        _log_llm_request("meta", url, payload)
        res = requests.post(
            url, headers=headers, json=payload, timeout=_llm_timeout(provider)
        )
        _log_llm_response("meta", res.status_code, res.text)
        res.raise_for_status()
        data = res.json()
        message_item = next(
            (item for item in data.get("output", []) if item.get("type") == "message"),
            None,
        )
        if not message_item or not message_item.get("content"):
            raise ValueError(f"Unexpected response shape from Meta API: {data!r}")
        return _parse_answer(message_item["content"][0]["text"])

    raise ValueError(
        f"Unsupported LLM provider: {provider!r} — must be one of "
        f"{sorted(list(_CHAT_COMPLETIONS_CONFIG) + ['meta'])}."
    )


_QUALITATIVE_CONFIDENCE = {
    "very high": 0.95,
    "high": 0.85,
    "medium": 0.6,
    "moderate": 0.6,
    "low": 0.35,
    "very low": 0.15,
}


def _coerce_confidence(value: Any, default: float = 0.5) -> float:
    """Coerce an LLM-provided confidence value to a 0.0-1.0 float.

    Prompts ask for a numeric 0.0-1.0 score, but real LLMs sometimes
    ignore that and return a qualitative label (e.g. "High") instead —
    never crash on this (a bare `float(x)` did, in production, the first
    time this ran against a real model), coerce or fall back to a safe
    default.
    """
    if isinstance(value, (int, float)):
        return max(0.0, min(1.0, float(value)))
    if isinstance(value, str):
        text = value.strip().lower()
        try:
            return max(0.0, min(1.0, float(text)))
        except ValueError:
            pass
        if text in _QUALITATIVE_CONFIDENCE:
            return _QUALITATIVE_CONFIDENCE[text]
    return default


class Neo4jClient:
    """Lightweight Neo4j client connection wrapper."""

    def __init__(self):
        host = os.getenv("NEO4J_HOST", "localhost")
        self.uri = os.getenv("NEO4J_URI", f"bolt://{host}:7687")
        auth = os.getenv("NEO4J_AUTH")
        if auth and "/" in auth:
            self.user, self.password = auth.split("/", 1)
        else:
            self.user = os.getenv("NEO4J_USER", "neo4j")
            self.password = os.getenv("NEO4J_PASSWORD", "")
        self.driver = None

    def connect(self):
        """Establish connection to Neo4j database."""
        if not NEO4J_AVAILABLE:
            raise RuntimeError("neo4j driver not installed")
        if not self.driver:
            self.driver = GraphDatabase.driver(
                self.uri, auth=(self.user, self.password)
            )
        return self.driver

    def close(self):
        """Close the Neo4j database connection driver."""
        if self.driver:
            self.driver.close()
            self.driver = None

    def execute_query(
        self, query: str, parameters: dict = None
    ) -> List[Dict[str, Any]]:
        """Execute a Cypher query on the Neo4j database."""
        self.connect()
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]


# Global Neo4j client instance
neo4j_client = Neo4jClient()


# Raised when Neo4j cannot be read, or returns something unexpected.
GRAPH_ERRORS = (
    RuntimeError,
    ValueError,
    KeyError,
    TypeError,
    AttributeError,
    OSError,
    Neo4jError,
    ServiceUnavailable,
)

# A failed LLM call, or a reply that is not in the expected form.
LLM_ERRORS = (
    ValueError,
    LookupError,
    TypeError,
    AttributeError,
    requests.RequestException,
)

# Whole words only: a bare "auth" substring also matched service names such as
# ts-auth-service, so the security agent fired on every scenario about them.
_CREDENTIAL_PATTERN = re.compile(
    r"(?<![\w-])(?:passwords?|wrong-password|unauthori[sz]ed|access denied|auth"
    r"|authentication|credentials?)(?![\w-])",
    re.IGNORECASE,
)


# Specialist Agents Definition
def _call_llm_agent(
    prompt: str,
    system_prompt: str,
    llm_provider: str | None,
    llm_api_key: str | None,
    llm_model: str | None,
) -> dict | None:
    """Helper to execute LLM calls for agents, catching exceptions."""
    try:
        provider = (llm_provider or os.getenv("LLM_PROVIDER", "openai")).strip().lower()
        api_key = (llm_api_key or "").strip()

        # api_key may be empty: call_llm() falls back to the env-var key and
        # raises its own error if none exists.
        if provider:
            return call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                provider=provider,
                api_key=api_key,
                model=llm_model,
            )
    except LLM_ERRORS as exc:
        print(f"LLM Agent call failed: {str(exc)}")
    return None


def _analyze_metrics_rules(metadata: dict) -> tuple[str, float]:
    """Helper to run rule-based metrics analysis."""
    cpu_vals = metadata.get("cpu_values", [])
    mem_vals = metadata.get("memory_values", [])
    anomalies = []
    confidence = 0.8
    finding = "Pod resource utilization metrics are within normal operational limits."

    if cpu_vals:
        avg_cpu = sum(cpu_vals) / len(cpu_vals)
        if avg_cpu > 80.0:
            anomalies.append(f"High CPU usage ({avg_cpu:.1f}%)")
            confidence = 0.9
        elif max(cpu_vals) > 95.0:
            anomalies.append(f"CPU spike detected ({max(cpu_vals):.1f}%)")
            confidence = 0.88

    if mem_vals:
        avg_mem = sum(mem_vals) / len(mem_vals)
        if avg_mem > 90.0:
            anomalies.append(f"Memory saturation ({avg_mem:.1f}%)")
            confidence = 0.92

    if anomalies:
        finding = f"Metric anomalies observed: {', '.join(anomalies)}."
    metadata["anomalies"] = anomalies
    return finding, confidence


def _analyze_logs_rules(error_text: str, logs_count: int) -> tuple[str, float, dict]:
    """Helper to run rule-based log classification."""
    finding = "Analyzed log streams. Standard runtime errors observed."
    confidence = 0.7
    category = "general"

    if (
        "oom" in error_text
        or "out of memory" in error_text
        or "oomkilled" in error_text
    ):
        finding = "Out-Of-Memory (OOM) signature detected in error logs."
        confidence = 0.96
        category = "oom"
    elif any(
        kw in error_text
        for kw in [
            "connection refused",
            "dial tcp",
            "timeout",
            "network unreachable",
        ]
    ):
        finding = "Network connection failures or downstream timeout errors detected."
        confidence = 0.92
        category = "network"
    elif any(
        kw in error_text
        for kw in [
            "password",
            "unauthorized",
            "access denied",
            "auth",
            "credential",
            "wrong-password",
        ]
    ):
        finding = "Authentication/Credential failure signature detected in logs."
        confidence = 0.94
        category = "auth"
    elif "crashloop" in error_text or "panic" in error_text:
        finding = "Application runtime crash loop or panic trace detected."
        confidence = 0.88
        category = "crash"

    return (
        finding,
        confidence,
        {
            "category": category,
            "scanned_logs_count": logs_count,
        },
    )


def _analyze_deployments_rules(
    deployment_info: dict, _metadata: dict
) -> tuple[str, float]:
    """Helper to run rule-based deployment analysis."""
    finding = (
        f"Correlated with deployment rollout '{deployment_info['name']}' "
        f"(status: {deployment_info['status']})."
    )
    confidence = 0.6
    if deployment_info.get("sha"):
        finding += (
            f" Active git commit revision: {deployment_info['sha'][:8]} "
            f"('{deployment_info['commit_msg']}')."
        )
        confidence = 0.85
    return finding, confidence


def _analyze_topology_rules(topology_info: dict, _metadata: dict) -> tuple[str, float]:
    """Helper to run rule-based topology neighbor analysis."""
    dependencies = topology_info.get("dependencies", [])
    unhealthy = topology_info.get("unhealthy_pods_on_host", [])
    node_name = topology_info.get("node_name", "")

    finding = "Active dependency hierarchy mapped."
    confidence = 0.7
    if dependencies:
        finding += f" Relies on external services: {', '.join(dependencies)}."

    if unhealthy:
        finding += (
            f" Warning: Scheduled on host '{node_name}' "
            f"alongside {len(unhealthy)} failing pods."
        )
        confidence = 0.86
    return finding, confidence


def _analyze_security_rules(metadata: dict, threat_detected: bool) -> tuple[str, float]:
    """Helper to run rule-based security classification."""
    confidence = 0.8
    if threat_detected:
        if "log_sample" in metadata:
            finding = (
                f"Credential or unauthorized permission logs "
                f"detected: '{metadata['log_sample']}'."
            )
            confidence = 0.95
        else:
            finding = (
                "Potential credential exposure or authorization "
                "failure captured in logs."
            )
            confidence = 0.94
    else:
        finding = "No security breaches, secret reference warnings, or RBAC alerts."
    return finding, confidence


def _retrieved_evidence(retrieval_context: Any) -> list[Any]:
    """The evidence items an evaluation run supplied, if any."""
    if isinstance(retrieval_context, dict):
        return list(retrieval_context.get("results") or [])
    return []


def _rules_result(
    name: str, verdict: tuple[str, float] | None, metadata: dict
) -> Dict[str, Any]:
    """The rule-based answer used when the LLM call for an agent failed.

    llm_failed lets callers tell it apart from the model's own finding.
    verdict is None when there was no direct data for the rules to read.
    """
    finding, confidence = verdict or ("The model could not be reached.", 0.0)
    return {
        "name": name,
        "finding": finding,
        "confidence": confidence,
        "metadata": metadata,
        "source": "rules",
        "llm_failed": True,
    }


def _no_data_result(name: str, what: str, error: str | None = None) -> Dict[str, Any]:
    """An agent with nothing to look at says so, at zero confidence.

    It used to answer "within normal operational limits" at 0.8, which the
    consensus step could not tell apart from a real, reassuring finding.
    """
    finding = f"No {what} available for this pod."
    if error:
        finding = f"Could not read {what}: {error}"
    return {
        "name": name,
        "finding": finding,
        "confidence": 0.0,
        "metadata": {},
        "source": "no_data",
    }


def _retrieval_items(retrieval_context: Any) -> Any:
    """Return the retrieved evidence carried by a retrieval_context envelope,
    or None when it carries none.

    Two producers build this field with different, incompatible shapes:

      live path      helpers.build_retrieval_context_for_investigation() ->
                     {"status": "success", "source", "query", "summary",
                      "top_result"}  -- a SUMMARY; no "results" key.
      research path  self_consistency._generate_one_sample() and
                     evaluation.run_investigation() ->
                     {"results": [...]}  -- the ITEMS; no "status" key.

    The guard here used to test `status == "success"` only, which is the live
    envelope's contract. Every research-path call therefore failed the guard
    and silently dropped its retrieval, so the raw and hybrid context
    conditions sent byte-identical prompts to the `none` condition. Keying on
    the payload's actual content instead of on one producer's status string is
    what stops that recurring; the status check is retained so the live
    envelope, which has no "results" key, keeps injecting its summary.
    """
    if not isinstance(retrieval_context, dict):
        return None
    items = retrieval_context.get("results")
    if items:
        return items
    if retrieval_context.get("status") == "success":
        return retrieval_context
    return None


def run_monitoring_agent(  # pylint: disable=too-many-arguments,too-many-locals
    pod_name: str,
    llm_config: dict[str, Any] | None = None,
    evidence_context: list[dict[str, Any]] | None = None,
    retrieval_context: dict[str, Any] | None = None,
    direct_telemetry: bool = True,
) -> Dict[str, Any]:
    """Monitoring Agent: Inspects metric trends and utilization anomalies."""
    metadata = {}
    metrics_log = []
    error = None

    try:
        if NEO4J_AVAILABLE and direct_telemetry:
            records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})-[:GENERATES]->(m:Metric)
                RETURN m.name as name, m.value as value, m.timestamp as ts
                ORDER BY m.timestamp DESC LIMIT 10
                """,
                {"pod_name": pod_name},
            )
            if records:
                metrics_log = records
                metadata = {
                    "cpu_values": [
                        r["value"] for r in records if "cpu" in r["name"].lower()
                    ],
                    "memory_values": [
                        r["value"]
                        for r in records
                        if "memory" in r["name"].lower() or "mem" in r["name"].lower()
                    ],
                }
    except GRAPH_ERRORS as exc:
        error = str(exc)

    if not metrics_log and not _retrieved_evidence(retrieval_context):
        return _no_data_result("monitoring", "metric data", error)

    if metrics_log or _retrieved_evidence(retrieval_context):
        prompt = (
            f"You are a Specialist Monitoring Agent.\n"
            f"Analyze metrics for Pod '{pod_name}'.\n\n"
            f"Metrics:\n{json.dumps(metrics_log, indent=2)}\n\n"
        )
        _retrieved = _retrieval_items(retrieval_context)
        if _retrieved is not None:
            prompt += (
                "Retrieved graph evidence:\n"
                f"{json.dumps(_retrieved, indent=2, default=str)}\n\n"
            )
        elif evidence_context:
            prompt += (
                f"Related evidence items:\n{json.dumps(evidence_context, indent=2)}\n\n"
            )
        prompt += "Output JSON with: 'finding', 'confidence', 'anomalies'."
        system_prompt = "You are a monitoring specialist AI. You output strictly JSON."

        config = llm_config or {}
        llm_res = _call_llm_agent(
            prompt,
            system_prompt,
            config.get("provider"),
            config.get("api_key"),
            config.get("model"),
        )

        if llm_res and "finding" in llm_res and "confidence" in llm_res:
            return {
                "name": "monitoring",
                "finding": str(llm_res["finding"]),
                "confidence": round(_coerce_confidence(llm_res.get("confidence")), 2),
                "metadata": {
                    **metadata,
                    "anomalies": llm_res.get("anomalies", []),
                },
                "source": "llm",
            }

    return _rules_result(
        "monitoring",
        _analyze_metrics_rules(metadata) if metrics_log else None,
        metadata,
    )


def run_log_agent(  # pylint: disable=too-many-arguments,too-many-locals
    pod_name: str,
    error_logs: List[str],
    llm_config: dict[str, Any] | None = None,
    evidence_context: list[dict[str, Any]] | None = None,
    retrieval_context: dict[str, Any] | None = None,
    direct_telemetry: bool = True,
) -> Dict[str, Any]:
    """Log Agent: Performs classification and error pattern recognition."""
    error = None

    # Query from database if list is empty
    logs_to_scan = list(error_logs)
    if not logs_to_scan and NEO4J_AVAILABLE and direct_telemetry:
        try:
            records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})-[:GENERATES]->(l:Log)
                WHERE l.level = 'ERROR'
                RETURN l.message as msg, l.timestamp as ts
                ORDER BY l.timestamp DESC LIMIT 5
                """,
                {"pod_name": pod_name},
            )
            logs_to_scan = [r["msg"] for r in records]
        except GRAPH_ERRORS as exc:
            error = str(exc)

    if not logs_to_scan and not _retrieved_evidence(retrieval_context):
        return _no_data_result("logs", "error logs", error)

    if logs_to_scan or _retrieved_evidence(retrieval_context):
        prompt = (
            f"You are a Specialist Log Agent.\n"
            f"Analyze logs for Pod '{pod_name}'.\n\n"
            f"Logs:\n{chr(10).join(logs_to_scan)}\n\n"
        )
        _retrieved = _retrieval_items(retrieval_context)
        if _retrieved is not None:
            prompt += (
                "Retrieved graph evidence:\n"
                f"{json.dumps(_retrieved, indent=2, default=str)}\n\n"
            )
        elif evidence_context:
            prompt += (
                f"Related evidence items:\n{json.dumps(evidence_context, indent=2)}\n\n"
            )
        prompt += "Output JSON with: 'finding', 'confidence', 'category'."
        system_prompt = (
            "You are a log analysis specialist AI. You output strictly JSON."
        )

        config = llm_config or {}
        llm_res = _call_llm_agent(
            prompt,
            system_prompt,
            config.get("provider"),
            config.get("api_key"),
            config.get("model"),
        )

        if llm_res and "finding" in llm_res and "confidence" in llm_res:
            return {
                "name": "logs",
                "finding": str(llm_res["finding"]),
                "confidence": round(_coerce_confidence(llm_res.get("confidence")), 2),
                "metadata": {
                    "category": llm_res.get("category", "general"),
                    "scanned_logs_count": len(logs_to_scan),
                },
                "source": "llm",
            }

    if not logs_to_scan:
        return _rules_result("logs", None, {})
    finding, confidence, metadata = _analyze_logs_rules(
        " ".join(logs_to_scan).lower(), len(logs_to_scan)
    )
    return _rules_result("logs", (finding, confidence), metadata)


def run_deployment_agent(  # pylint: disable=too-many-arguments,too-many-locals
    pod_name: str,
    llm_config: dict[str, Any] | None = None,
    evidence_context: list[dict[str, Any]] | None = None,
    retrieval_context: dict[str, Any] | None = None,
    direct_telemetry: bool = True,
) -> Dict[str, Any]:
    """Deployment Agent: Correlates rollout states, replicasets, and git commits."""
    metadata = {}
    deployment_info = {}
    error = None

    try:
        if NEO4J_AVAILABLE and direct_telemetry:
            records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})<-[:MANAGES]-(d:Deployment)
                OPTIONAL MATCH (d)-[:UPDATED_BY|TRIGGERED_BY]->(c:Commit)
                RETURN d.name as name, d.status as status, c.sha as sha,
                       c.message as commit_msg
                LIMIT 1
                """,
                {"pod_name": pod_name},
            )
            if records:
                deployment_info = records[0]
                metadata = {
                    "deployment_name": deployment_info["name"],
                    "status": deployment_info["status"],
                    "commit_sha": deployment_info.get("sha"),
                    "recent_change": True,
                }
    except GRAPH_ERRORS as exc:
        error = str(exc)

    if not deployment_info and not _retrieved_evidence(retrieval_context):
        return _no_data_result("deployments", "deployment data", error)

    if deployment_info or _retrieved_evidence(retrieval_context):
        prompt = (
            f"You are a Specialist Deployment Agent.\n"
            f"Analyze deployment and Git status for Pod '{pod_name}'.\n\n"
            f"Deployment info:\n{json.dumps(deployment_info, indent=2)}\n\n"
        )
        _retrieved = _retrieval_items(retrieval_context)
        if _retrieved is not None:
            prompt += (
                "Retrieved graph evidence:\n"
                f"{json.dumps(_retrieved, indent=2, default=str)}\n\n"
            )
        elif evidence_context:
            prompt += (
                f"Related evidence items:\n{json.dumps(evidence_context, indent=2)}\n\n"
            )
        prompt += "Output JSON with: 'finding', 'confidence'."
        system_prompt = (
            "You are a deployment rollout analysis specialist AI. "
            "You output strictly JSON."
        )

        config = llm_config or {}
        llm_res = _call_llm_agent(
            prompt,
            system_prompt,
            config.get("provider"),
            config.get("api_key"),
            config.get("model"),
        )

        if llm_res and "finding" in llm_res and "confidence" in llm_res:
            return {
                "name": "deployments",
                "finding": str(llm_res["finding"]),
                "confidence": round(_coerce_confidence(llm_res.get("confidence")), 2),
                "metadata": metadata,
                "source": "llm",
            }

    return _rules_result(
        "deployments",
        (
            _analyze_deployments_rules(deployment_info, metadata)
            if deployment_info
            else None
        ),
        metadata,
    )


def run_topology_agent(  # pylint: disable=too-many-arguments,too-many-locals
    pod_name: str,
    llm_config: dict[str, Any] | None = None,
    evidence_context: list[dict[str, Any]] | None = None,
    retrieval_context: dict[str, Any] | None = None,
    direct_telemetry: bool = True,
) -> Dict[str, Any]:
    """Topology Agent: Analyzes cascade paths and scheduled host neighbors."""
    metadata = {}
    topology_info = {}
    error = None

    try:
        if NEO4J_AVAILABLE and direct_telemetry:
            dep_records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})-[:BELONGS_TO]->(s:Service)
                MATCH (s)-[:CALLS]->(other:Service)
                RETURN other.name as service
                """,
                {"pod_name": pod_name},
            )
            node_records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})-[:RUNS_ON]->(n:Node)
                MATCH (n)<-[:RUNS_ON]-(other:Pod)
                WITH n, [pod IN collect(other)
                         WHERE pod.name <> $pod_name
                           AND NOT pod.status IN ['Running', 'Succeeded']
                         | pod.name] AS bad_pods
                RETURN n.name as node, bad_pods
                """,
                {"pod_name": pod_name},
            )

            topology_info = {
                "dependencies": [d["service"] for d in dep_records],
                "node_name": node_records[0]["node"] if node_records else "",
                "unhealthy_pods_on_host": (
                    node_records[0]["bad_pods"] if node_records else []
                ),
            }
            metadata = {
                "dependencies": topology_info["dependencies"],
                "unhealthy_pods_on_host": topology_info["unhealthy_pods_on_host"],
            }
    except GRAPH_ERRORS as exc:
        error = str(exc)

    has_topology = any(topology_info.values())
    if not has_topology and not _retrieved_evidence(retrieval_context):
        return _no_data_result("topology", "topology data", error)

    if has_topology or _retrieved_evidence(retrieval_context):
        prompt = (
            f"You are a Specialist Topology Agent.\n"
            f"Analyze how Pod '{pod_name}' relates to the services it calls "
            f"and the host it runs on.\n\n"
            f"Topology:\n{json.dumps(topology_info, indent=2)}\n\n"
        )
        _retrieved = _retrieval_items(retrieval_context)
        if _retrieved is not None:
            prompt += (
                "Retrieved graph evidence:\n"
                f"{json.dumps(_retrieved, indent=2, default=str)}\n\n"
            )
        elif evidence_context:
            prompt += (
                f"Related evidence items:\n{json.dumps(evidence_context, indent=2)}\n\n"
            )
        prompt += "Output JSON with: 'finding', 'confidence'."
        system_prompt = "You are a topology specialist AI. You output strictly JSON."

        config = llm_config or {}
        llm_res = _call_llm_agent(
            prompt,
            system_prompt,
            config.get("provider"),
            config.get("api_key"),
            config.get("model"),
        )

        if llm_res and "finding" in llm_res and "confidence" in llm_res:
            return {
                "name": "topology",
                "finding": str(llm_res["finding"]),
                "confidence": round(_coerce_confidence(llm_res.get("confidence")), 2),
                "metadata": metadata,
                "source": "llm",
            }

    return _rules_result(
        "topology",
        _analyze_topology_rules(topology_info, metadata) if has_topology else None,
        metadata,
    )


def run_security_agent(  # pylint: disable=too-many-arguments,too-many-locals
    pod_name: str,
    error_logs: List[str],
    llm_config: dict[str, Any] | None = None,
    evidence_context: list[dict[str, Any]] | None = None,
    retrieval_context: dict[str, Any] | None = None,
    direct_telemetry: bool = True,
) -> Dict[str, Any]:
    """Security Agent: Reviews IAM access privileges and credentials."""
    metadata = {}
    threat_detected = False
    error = None
    retrieved = _retrieved_evidence(retrieval_context)
    security_logs = list(error_logs)

    if not security_logs and NEO4J_AVAILABLE and direct_telemetry:
        try:
            records = neo4j_client.execute_query(
                """
                MATCH (p:Pod {name: $pod_name})-[:GENERATES]->(l:Log)
                RETURN l.message as msg
                ORDER BY l.timestamp DESC LIMIT 50
                """,
                {"pod_name": pod_name},
            )
            security_logs = [r["msg"] for r in records]
        except GRAPH_ERRORS as exc:
            error = str(exc)

    if not security_logs and not retrieved:
        return _no_data_result("security", "security logs", error)

    scanned = " ".join(security_logs) + " " + json.dumps(retrieved, default=str)
    if _CREDENTIAL_PATTERN.search(scanned):
        threat_detected = True
        metadata = {"category": "credentials"}

    if threat_detected:
        prompt = (
            f"You are a Specialist Security Agent.\n"
            f"Analyze access and authentication for Pod '{pod_name}'.\n\n"
            f"Logs:\n{chr(10).join(security_logs)}\n\n"
        )
        _retrieved = _retrieval_items(retrieval_context)
        if _retrieved is not None:
            prompt += (
                "Retrieved graph evidence:\n"
                f"{json.dumps(_retrieved, indent=2, default=str)}\n\n"
            )
        elif evidence_context:
            prompt += (
                f"Related evidence items:\n{json.dumps(evidence_context, indent=2)}\n\n"
            )
        prompt += "Output JSON with: 'finding', 'confidence', 'threat_detected'."

        config = llm_config or {}
        llm_res = _call_llm_agent(
            prompt,
            "You are a security analysis specialist AI. You output strictly JSON.",
            config.get("provider"),
            config.get("api_key"),
            config.get("model"),
        )

        if llm_res and "finding" in llm_res and "confidence" in llm_res:
            return {
                "name": "security",
                "finding": str(llm_res["finding"]),
                "confidence": round(_coerce_confidence(llm_res.get("confidence")), 2),
                "metadata": {
                    **metadata,
                    "threat_detected": bool(llm_res.get("threat_detected", True)),
                },
                "source": "llm",
            }

        return _rules_result(
            "security",
            _analyze_security_rules(metadata, threat_detected),
            {**metadata, "threat_detected": True},
        )

    return {
        "name": "security",
        "finding": "No credential or access problems in the evidence reviewed.",
        "confidence": 0.8,
        "metadata": {"threat_detected": False},
        "source": "rules",
    }


# What each specialist looks at in a whole-system incident. These say where to
# look and never what to find: asking the topology agent about "noisy neighbors"
# made it report them.
INCIDENT_FOCUS = {
    "monitoring": "the readings: CPU, memory, traffic, errors and response times",
    "logs": "the log lines: what they say and how their number changed",
    "deployments": (
        "the state of the services: restarts, readiness and missing readings"
    ),
    "topology": (
        "the calls between services: which service depends on which, and which "
        "calls changed"
    ),
    "security": "access: authentication, permissions and credentials",
}


def _incident_prompt(name: str, incident: dict[str, Any]) -> str:
    """The task of one specialist in a whole-system incident."""
    parts = [
        f"You are the {name} specialist in a team investigating an incident.",
        incident["briefing"],
        "Evidence:\n" + "\n".join(incident["evidence"]),
    ]
    if name == "topology" and incident["service_links"]:
        parts.append(
            "Service links in this evidence:\n" + "\n".join(incident["service_links"])
        )
    parts.append(
        f"Look at {INCIDENT_FOCUS[name]}.\n"
        "Report what the evidence shows. Copy service names and numbers exactly. "
        "If it shows nothing of note in your area, say so."
    )
    parts.append("Output JSON with: 'finding' (text) and 'confidence' (0.0 to 1.0).")
    return "\n\n".join(parts)


def run_incident_specialist(
    name: str, incident: dict[str, Any], llm_config: dict[str, Any]
) -> Dict[str, Any]:
    """One specialist's view of a whole-system incident.

    Works from the supplied evidence only and never reads the database. There is
    no rule-based stand-in: a failed call is reported as failed.
    """
    result = {"name": name, "metadata": {}, "confidence": 0.0}
    if not incident["evidence"]:
        return {**result, "finding": "No evidence was provided.", "source": "no_data"}
    try:
        answer = call_llm(
            prompt=_incident_prompt(name, incident),
            system_prompt=f"You are a {name} specialist AI. You output strictly JSON.",
            provider=llm_config.get("provider") or "",
            api_key=llm_config.get("api_key") or "",
            model=llm_config.get("model") or "",
            temperature=float(llm_config.get("temperature") or 0.0),
        )
        finding = answer["finding"]
        if not isinstance(finding, str) or not finding.strip():
            raise ValueError("the 'finding' is empty or not text")
    except LLM_ERRORS as exc:
        return {
            **result,
            "finding": "",
            "source": "failed",
            "llm_failed": True,
            "error": f"{type(exc).__name__}: {exc}",
        }
    return {
        **result,
        "finding": finding,
        "confidence": round(_coerce_confidence(answer.get("confidence")), 2),
        "source": "llm",
    }


def run_incident_team(
    incident: dict[str, Any], llm_config: dict[str, Any]
) -> List[Dict[str, Any]]:
    """All five specialists. They do not see each other's work, so they can work
    side by side."""
    with ThreadPoolExecutor(len(INCIDENT_FOCUS)) as pool:
        return list(
            pool.map(
                lambda name: run_incident_specialist(name, incident, llm_config),
                INCIDENT_FOCUS,
            )
        )


class InvestigationHandler(http.server.BaseHTTPRequestHandler):
    """HTTP Handler for executing microservice agent analysis."""

    def _send_json(self, status_code: int, payload: dict):
        body_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_get(self):
        """Handle health-check endpoints."""
        if self.path in {"/health", "/ready", "/"}:
            neo4j_status = "unconnected"
            if NEO4J_AVAILABLE:
                try:
                    neo4j_client.connect()
                    neo4j_status = "connected"
                except (RuntimeError, Neo4jError, ServiceUnavailable):
                    neo4j_status = "offline"
            self._send_json(
                200,
                {
                    "status": "healthy",
                    "service": "investigation-engine",
                    "neo4j": neo4j_status,
                    "agents": [
                        "monitoring",
                        "logs",
                        "deployments",
                        "topology",
                        "security",
                    ],
                },
            )
            return
        self._send_json(404, {"status": "not_found"})

    def do_post(self):
        """Handle analysis execution request."""
        if self.path != "/analyze":
            self._send_json(404, {"status": "not_found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            result = self._analyze(payload)
        except Exception as exc:  # pylint: disable=broad-exception-caught
            # Reply with the failure. An unhandled error here used to drop the
            # connection, and the caller carried on without any specialist.
            traceback.print_exc()
            self._send_json(
                500, {"status": "error", "error": f"{type(exc).__name__}: {exc}"}
            )
            return
        self._send_json(200, result)

    @staticmethod
    def _analyze(payload: dict[str, Any]) -> dict[str, Any]:
        """Run the five specialists over one request."""
        pod_name = payload.get("pod_name", "unknown")
        pod_status = payload.get("pod_status", "Unknown")
        error_logs = payload.get("error_logs", [])
        evidence_context = payload.get("evidence_context", [])
        retrieval_context = payload.get("retrieval_context", {})
        # Evaluation runs send False: the supplied evidence is then all there is.
        direct_telemetry = payload.get("direct_telemetry", True)
        llm_config = {
            "provider": payload.get("llm_provider"),
            "api_key": payload.get("llm_api_key"),
            "model": payload.get("llm_model"),
            "temperature": payload.get("llm_temperature", 0.1),
        }
        incident = payload.get("incident")
        if incident:
            return {
                "status": "success",
                "service": "investigation-engine",
                "agents": run_incident_team(incident, llm_config),
            }

        # All 5 specialists, sequentially. No inter-agent pacing: add backoff if
        # a real rate limit shows up rather than guessing at per-tier limits.
        monitoring_res = run_monitoring_agent(
            pod_name,
            llm_config=llm_config,
            evidence_context=evidence_context,
            retrieval_context=retrieval_context,
            direct_telemetry=direct_telemetry,
        )
        logs_res = run_log_agent(
            pod_name,
            error_logs,
            llm_config=llm_config,
            evidence_context=evidence_context,
            retrieval_context=retrieval_context,
            direct_telemetry=direct_telemetry,
        )
        deployments_res = run_deployment_agent(
            pod_name,
            llm_config=llm_config,
            evidence_context=evidence_context,
            retrieval_context=retrieval_context,
            direct_telemetry=direct_telemetry,
        )
        topology_res = run_topology_agent(
            pod_name,
            llm_config=llm_config,
            evidence_context=evidence_context,
            retrieval_context=retrieval_context,
            direct_telemetry=direct_telemetry,
        )
        security_res = run_security_agent(
            pod_name,
            error_logs,
            llm_config=llm_config,
            evidence_context=evidence_context,
            retrieval_context=retrieval_context,
            direct_telemetry=direct_telemetry,
        )

        return {
            "status": "success",
            "service": "investigation-engine",
            "pod_name": pod_name,
            "pod_status": pod_status,
            "agents": [
                monitoring_res,
                logs_res,
                deployments_res,
                topology_res,
                security_res,
            ],
        }


# Map HTTP handlers
InvestigationHandler.do_GET = InvestigationHandler.do_get
InvestigationHandler.do_POST = InvestigationHandler.do_post


def run_server(port: int):
    """Run the HTTP server on the specified port.

    Threaded, not a plain TCPServer — a single-threaded server can't answer
    the /health liveness probe while a long-running /analyze request (5
    sequential specialist LLM calls) is in flight, which starves the probe
    and gets the container SIGKILLed by kubelet mid-request. The same bug,
    verified live, took down agent-orchestrator's identical server pattern.
    """
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.daemon_threads = True
    with socketserver.ThreadingTCPServer(("", port), InvestigationHandler) as httpd:
        print(f"Serving real investigation engine on port {port}")
        httpd.serve_forever()


if __name__ == "__main__":
    target_port = os.environ.get("PORT", "8081")
    run_server(int(target_port))
