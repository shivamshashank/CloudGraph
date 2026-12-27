"""Agent Orchestrator Service."""

import json
import os
import http.server
import socketserver
from typing import List, Dict, Any
import requests

INVESTIGATION_ENGINE_URL = os.getenv(
    "INVESTIGATION_ENGINE_URL", "http://localhost:8081"
).rstrip("/")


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


def _call_chat_completions_provider(provider: str, headers: dict, req: dict) -> dict:
    """OpenAI/Gemini both expose an OpenAI-compatible /chat/completions
    surface, so they share this one request/response shape. `req` carries
    prompt/system_prompt/model/temperature."""
    url, default_model = _chat_url(provider), _CHAT_COMPLETIONS_CONFIG[provider][1]
    payload = {
        "model": req["model"] or os.getenv("LLM_MODEL", default_model),
        "messages": [
            {"role": "system", "content": req["system_prompt"]},
            {"role": "user", "content": req["prompt"]},
        ],
        "response_format": {"type": "json_object"},
        "temperature": req["temperature"],
        **_extra_settings(provider),
    }
    _log_llm_request(provider, url, payload)
    res = requests.post(
        url, headers=headers, json=payload, timeout=_llm_timeout(provider)
    )
    _log_llm_response(provider, res.status_code, res.text)
    res.raise_for_status()
    return _parse_answer(res.json()["choices"][0]["message"]["content"])


def _call_meta_provider(headers: dict, req: dict) -> dict:
    """Meta uses a different, Responses-API-style surface (/v1/responses).
    Request shape verified against a real example from the account owner
    (api.meta.ai/v1/responses, not the chat-completions shape originally
    assumed here). "instructions" for the system prompt and the exact
    response-parsing shape below are inferred from that one example plus
    the OpenAI Responses API this endpoint appears to mirror — not
    independently confirmed against Meta's own docs, so treat a parsing
    failure here as a signal to check the real response shape, not
    necessarily a bug elsewhere. `req` carries prompt/system_prompt/model/
    temperature."""
    url = "https://api.meta.ai/v1/responses"
    payload = {
        "model": req["model"] or os.getenv("LLM_MODEL", "muse-spark-1.2"),
        "instructions": req["system_prompt"],
        "input": [
            {
                "role": "user",
                "content": [{"type": "input_text", "text": req["prompt"]}],
            }
        ],
        "temperature": req["temperature"],
        "stream": False,
    }
    _log_llm_request("meta", url, payload)
    res = requests.post(
        url, headers=headers, json=payload, timeout=_llm_timeout("meta")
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


def call_llm(
    prompt: str,
    system_prompt: str = (
        "You are a helpful AIOps assistant. Output strictly valid JSON."
    ),
    llm_settings: dict | None = None,
    temperature: float = 0.1,
) -> dict:
    """Make a direct HTTP request to the configured cloud LLM provider and
    return parsed JSON. llm_settings holds the three connection fields
    together (provider, api_key, model) rather than as separate parameters —
    they always travel together from the caller's stored settings."""
    llm_settings = llm_settings or {}
    provider = (
        (llm_settings.get("provider") or os.getenv("LLM_PROVIDER", "openai"))
        .lower()
        .strip()
    )
    api_key = llm_settings.get("api_key") or _key_from_environment(provider)
    if not api_key:
        raise ValueError(
            f"No API key configured for provider {provider!r} — connect one "
            "via the Settings page."
        )
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    req = {
        "prompt": prompt,
        "system_prompt": system_prompt,
        "model": llm_settings.get("model") or "",
        "temperature": temperature,
    }

    if provider in _CHAT_COMPLETIONS_CONFIG:
        return _call_chat_completions_provider(provider, headers, req)
    if provider == "meta":
        return _call_meta_provider(headers, req)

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
    """Coerce an LLM-provided confidence value to a 0.0-1.0 float — real
    LLMs sometimes return a qualitative label (e.g. "High") instead of the
    requested number; never crash on this, coerce or fall back."""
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


# A failed LLM call, or a reply that is not in the expected form.
LLM_ERRORS = (
    ValueError,
    LookupError,
    TypeError,
    AttributeError,
    requests.RequestException,
)


class IncidentFailedError(RuntimeError):
    """A whole-system incident could not be diagnosed by the models."""


def _describe_finding(agent: Dict[str, Any]) -> str:
    """One specialist's finding, saying plainly when it had nothing to look at."""
    name = agent["name"].upper()
    if agent.get("source") == "no_data":
        return f"- {name} specialist: had no evidence to look at."
    return f"- {name} specialist (confidence {agent['confidence']}): {agent['finding']}"


def diagnose_incident(
    agents: List[Dict[str, Any]],
    incident: Dict[str, Any],
    llm_config: Dict[str, Any],
) -> Dict[str, Any]:
    """The main agent's diagnosis of a whole-system incident.

    There is no rule-based stand-in. If a specialist or this call failed, it
    raises, so an incomplete run cannot be taken for a normal one.
    """
    failed = [f"{a['name']} ({a.get('error')})" for a in agents if a.get("llm_failed")]
    if failed:
        raise IncidentFailedError(f"specialists failed: {'; '.join(failed)}")
    prompt = "\n\n".join(
        [
            "You lead a team of five specialists investigating an incident.",
            incident["briefing"],
            "Their findings:\n" + "\n".join(_describe_finding(a) for a in agents),
            incident["answer_format"],
        ]
    )
    try:
        answer = call_llm(
            prompt=prompt,
            system_prompt=(
                "You are an expert incident investigator. You output strictly JSON."
            ),
            llm_settings=llm_config,
            temperature=float(llm_config.get("temperature") or 0.0),
        )
    except LLM_ERRORS as exc:
        raise IncidentFailedError(
            f"main agent failed: {type(exc).__name__}: {exc}"
        ) from exc
    missing = [field for field in incident["answer_fields"] if field not in answer]
    if missing:
        raise IncidentFailedError(f"main agent left out: {', '.join(missing)}")
    return {
        **{field: answer[field] for field in incident["answer_fields"]},
        "agents": agents,
        "generation_source": "llm",
    }


class ConsensusEngine:
    """Consensus Engine for aggregating multi-agent findings."""

    WEIGHTS = {
        "monitoring": 0.20,
        "logs": 0.30,
        "deployments": 0.20,
        "topology": 0.15,
        "security": 0.15,
    }

    @classmethod
    def get_weights(cls) -> Dict[str, float]:
        """Get the weights configuration."""
        return cls.WEIGHTS

    @classmethod
    def resolve_incident(
        cls,
        agents: List[Dict[str, Any]],
        pod_name: str,
        pod_status: str,
        llm_config: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        """Aggregate agent findings, determine root cause, compute consensus.

        Uses LLM if available.
        """
        llm_config = llm_config or {}

        # Try LLM first
        try:
            provider = (
                (llm_config.get("provider") or os.getenv("LLM_PROVIDER", "openai"))
                .strip()
                .lower()
            )
            api_key = (llm_config.get("api_key") or "").strip()

            # api_key may be empty: call_llm() falls back to the env-var key and
            # raises its own error if none exists.
            if provider:
                agent_findings = "\n".join(
                    [
                        f"- {a['name'].upper()} Agent "
                        f"(Conf: {a['confidence']}): {a['finding']}"
                        for a in agents
                    ]
                )

                prompt = (
                    f"You are the Lead Consensus Orchestrator in an AIOps pipeline.\n"
                    f"You received telemetry from 5 agents for pod '{pod_name}' "
                    f"(Status: '{pod_status}'):\n\n"
                    f"{agent_findings}\n\n"
                    f"Correlate these findings to determine the root cause.\n"
                    f"Your response MUST be a JSON object with fields:\n"
                    f"- 'title': A short title.\n"
                    f"- 'summary': A high-level description of impact.\n"
                    f"- 'cause': A detailed explanation of the root cause.\n"
                    f"- 'recommendation': Actionable SRE remediation steps.\n"
                    f"- 'severity': 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', or 'NONE'.\n"
                    f"- 'confidence': score between 0.0 and 1.0.\n"
                    f"- 'evidence': list of decision path messages.\n"
                )

                system_prompt = (
                    "You are an expert AIOps consensus engine. "
                    "You output strictly JSON."
                )

                llm_res = call_llm(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    llm_settings={
                        "provider": provider,
                        "api_key": api_key,
                        "model": llm_config.get("model"),
                    },
                    temperature=float(llm_config.get("temperature", 0.1)),
                )

                required = [
                    "title",
                    "summary",
                    "cause",
                    "recommendation",
                    "severity",
                    "confidence",
                    "evidence",
                ]
                missing = [k for k in required if k not in llm_res]
                if missing:
                    raise ValueError(f"the answer left out: {', '.join(missing)}")
                pct = int(_coerce_confidence(llm_res.get("confidence")) * 100)
                return {
                    "title": str(llm_res["title"]),
                    "summary": str(llm_res["summary"]),
                    "cause": str(llm_res["cause"]),
                    "recommendation": str(llm_res["recommendation"]),
                    "severity": str(llm_res["severity"]).upper(),
                    "relevant_evidence": [
                        {"label": a["name"].upper(), "detail": a["finding"]}
                        for a in agents
                    ],
                    "evidence": [f"Consensus Engine confidence: {pct}%"]
                    + list(llm_res["evidence"]),
                    "agents": agents,
                    "generation_source": "llm",
                }
        except LLM_ERRORS as e:
            print(
                "ConsensusEngine LLM resolution failed, "
                f"falling back to rule-based logic: {str(e)}"
            )
            return cls._resolve_fallback(
                agents, pod_name, pod_status, llm_failure_reason=str(e)
            )

        return cls._resolve_fallback(agents, pod_name, pod_status)

    @classmethod
    def _resolve_fallback(
        cls,
        agents: List[Dict[str, Any]],
        pod_name: str,
        pod_status: str,
        llm_failure_reason: str | None = None,
    ) -> Dict[str, Any]:
        """Rule-based fallback for consensus resolution when LLM is unavailable."""
        # Map agent name -> details
        agent_map = {agent["name"]: agent for agent in agents}

        # Calculate weighted consensus confidence score
        confidence = sum(
            agent_map.get(name, {"confidence": 0.5})["confidence"] * weight
            for name, weight in cls.WEIGHTS.items()
        )
        confidence = round(min(0.99, max(0.1, confidence)), 2)

        category = agent_map.get("security", {}).get("metadata", {}).get(
            "category", ""
        ) or agent_map.get("logs", {}).get("metadata", {}).get("category", "general")

        # Classify root cause based on agent findings
        if category == "oom":
            title = f"Out of memory on {pod_name}"
            summary = "The container was terminated by the OOM killer"
            cause = (
                "The application exceeded its memory limits. "
                "Observed OOM signature in logs."
            )
            recommendation = "Increase memory limits or profile memory usage."
            severity = "CRITICAL"
        elif category == "auth":
            title = f"Database authentication failure on {pod_name}"
            summary = "Invalid database or downstream API credentials detected"
            cause = "Observed incorrect login/authentication credentials error logs."
            recommendation = (
                "Check secret configuration credentials and database settings."
            )
            severity = "CRITICAL"
        elif category == "network":
            title = f"Connection timeout or downstream dependency failure on {pod_name}"
            summary = "Failed network connectivity to external database/service"
            cause = "TCP dial or timeout errors observed in application logs."
            recommendation = (
                "Verify downstream service availability and network security policies."
            )
            severity = "CRITICAL"
        elif category == "crash" or "crash" in pod_status.lower():
            title = f"CrashLoopBackOff on {pod_name}"
            summary = "Workload repeatedly crashing or failing container runtime"
            cause = (
                "Container runtime panic or unhandled application exception detected."
            )
            recommendation = "Inspect pod events and recent application stderr logs."
            severity = "CRITICAL"
        else:
            title = f"Unhealthy workload anomaly on {pod_name}"
            summary = "Pod reported a non-healthy operational lifecycle state"
            cause = (
                "Unusual pattern detected in telemetry; pod is in state: " + pod_status
            )
            recommendation = "Inspect pod logs and scheduled host metrics."
            severity = "HIGH"

        # Build evidence trace list from all agents
        evidence = []
        evidence.append(f"Consensus Engine confidence: {int(confidence * 100)}%")

        for agent in agents:
            if agent.get("confidence", 0) >= 0.7:
                evidence.append(
                    f"Agent '{agent['name']}' signal: {agent['finding']} "
                    f"(Confidence: {agent['confidence']})"
                )

        return {
            "title": title,
            "summary": summary,
            "cause": cause,
            "recommendation": recommendation,
            "severity": severity,
            "relevant_evidence": [
                {"label": agent["name"].upper(), "detail": agent["finding"]}
                for agent in agents
            ],
            "evidence": evidence,
            "agents": agents,
            "generation_source": "rule_based_fallback",
            "llm_failure_reason": llm_failure_reason,
        }


class OrchestratorHandler(http.server.BaseHTTPRequestHandler):
    """HTTP Request Handler for Orchestration services."""

    def _send_json(self, status_code: int, payload: Dict[str, Any]):
        body_bytes = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_get(self):
        """Handle health-check requests."""
        if self.path in {"/health", "/ready", "/"}:
            self._send_json(200, {"status": "ok", "service": "agent-orchestrator"})
        else:
            self._send_json(404, {"status": "not_found"})

    def do_post(self):
        """Orchestrate diagnostic findings from investigation engine."""
        if self.path != "/orchestrate":
            self._send_json(404, {"status": "not_found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except ValueError as exc:
            self._send_json(400, {"status": "error", "error": f"invalid JSON: {exc}"})
            return

        pod_name = payload.get("pod_name", "unknown")
        try:
            agents = self._run_specialists(payload)
        except (requests.RequestException, KeyError, ValueError) as exc:
            # No specialist ran, so there is nothing to reach consensus on. This
            # used to send placeholder findings to the LLM and return its answer
            # labelled as a normal "llm" result.
            self._send_json(
                502,
                {
                    "status": "error",
                    "service": "agent-orchestrator",
                    "error": f"investigation-engine failed: {exc}",
                },
            )
            return

        llm_config = {
            "provider": payload.get("llm_provider"),
            "api_key": payload.get("llm_api_key"),
            "model": payload.get("llm_model"),
            "temperature": payload.get("llm_temperature", 0.1),
        }
        if payload.get("incident"):
            try:
                consensus_res = diagnose_incident(
                    agents, payload["incident"], llm_config
                )
            except IncidentFailedError as exc:
                self._send_json(
                    502,
                    {
                        "status": "error",
                        "service": "agent-orchestrator",
                        "error": str(exc),
                        "agents": agents,
                    },
                )
                return
        else:
            consensus_res = ConsensusEngine.resolve_incident(
                agents,
                pod_name,
                payload.get("pod_status", "Unknown"),
                llm_config=llm_config,
            )
        self._send_json(
            200,
            {
                "status": "success",
                "service": "agent-orchestrator",
                "consensus": consensus_res,
            },
        )

    @staticmethod
    def _run_specialists(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get the five specialists' findings, or raise."""
        engine_res = requests.post(
            f"{INVESTIGATION_ENGINE_URL}/analyze",
            json={
                "pod_name": payload.get("pod_name", "unknown"),
                "pod_status": payload.get("pod_status", "Unknown"),
                "error_logs": payload.get("error_logs", []),
                "evidence_context": payload.get("evidence_context", []),
                "retrieval_context": payload.get("retrieval_context", {}),
                "direct_telemetry": payload.get("direct_telemetry", True),
                "llm_provider": payload.get("llm_provider"),
                "llm_api_key": payload.get("llm_api_key"),
                "llm_model": payload.get("llm_model"),
                "llm_temperature": payload.get("llm_temperature", 0.1),
                "incident": payload.get("incident"),
            },
            # Five specialists one after the other, with a margin.
            timeout=5 * _llm_timeout(payload.get("llm_provider") or "") + 60,
        )
        if engine_res.status_code != 200:
            raise ValueError(f"HTTP {engine_res.status_code}: {engine_res.text[:300]}")
        return engine_res.json()["agents"]


# Map HTTP handlers
OrchestratorHandler.do_GET = OrchestratorHandler.do_get
OrchestratorHandler.do_POST = OrchestratorHandler.do_post


def run_server(port: int):
    """Run the HTTP server on the specified port.

    Threaded, not a plain TCPServer — a single-threaded server can't answer
    the /health liveness probe while a long-running /orchestrate request
    (up to several minutes, waiting on investigation-engine's 5 sequential
    LLM calls) is in flight, which starves the probe and gets the container
    SIGKILLed by kubelet mid-request. Verified live: this was a real,
    currently-active CrashLoopBackOff, not a hypothetical race.
    """
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.daemon_threads = True
    with socketserver.ThreadingTCPServer(("", port), OrchestratorHandler) as httpd:
        print(
            f"Serving real agent orchestrator on port {port} "
            f"pointing to {INVESTIGATION_ENGINE_URL}"
        )
        httpd.serve_forever()


if __name__ == "__main__":
    target_port = os.environ.get("PORT", "8082")
    run_server(int(target_port))
