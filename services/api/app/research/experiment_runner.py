"""Runs the agents on the incidents, one condition at a time.

Every finished run is saved at once, so a stopped experiment carries on where it
was. The known answers are never opened here: scoring is a separate step.
"""

import contextlib
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import requests

from app.demo.seeding import (
    assert_semantic_store_isolated,
    evaluation_store,
    purge_semantic_store,
    seed_incident,
    teardown_benchmark_data,
)
from app.research.claim_verifier import EvidenceIndex, verify_claim
from app.research.diagnosis import evidence_lines
from app.research.llm_gateway import Gateway, add_line, is_peak, read_lines
from app.research.llm_settings import fixed_llm_settings
from app.research.self_consistency import (
    SelfConsistencyUnavailableError,
    generate_and_score,
    generate_and_score_single_llm,
)
from app.retrieval.incident_evidence import (
    hybrid_evidence,
    raw_evidence,
    search_evidence,
)
from app.services.semantic_store import EvidenceUnavailableError

logger = logging.getLogger(__name__)

CONDITIONS = ("none", "raw", "search", "hybrid", "single")
SERVICES = Path(__file__).resolve().parents[3]
# Longer than the gateway needs to try a slow call three times.
AGENT_TIMEOUT_SECONDS = 1900
# Something is wrong with the set-up, not with one answer.
MOST_FAILURES_IN_A_ROW = 3


class ExperimentStopped(RuntimeError):
    """The experiment cannot go on now. It can be resumed."""


def pick_evidence(condition: str, scenario: dict[str, Any]) -> list[dict[str, Any]]:
    """What the models may see. One LLM gets the same as the hybrid agents."""
    if condition == "none":
        return []
    if condition == "raw":
        return raw_evidence(scenario)
    if condition == "search":
        return search_evidence(scenario)
    return hybrid_evidence(scenario)


def check_claims(
    claims: list[dict[str, Any]], scenario: dict[str, Any]
) -> list[dict[str, Any]]:
    """Check each claim against everything recorded about the incident.

    All conditions are checked against the same full record, whatever part of it
    the agents were shown.
    """
    index = EvidenceIndex()
    for service in scenario["services"]:
        index.add_name(service)
    for item in scenario["evidence"]:
        index.add_text(item["text"], {"text": item["text"]}, item["service"].lower())
        if item["kind"] == "call":
            pair = sorted((item["service"].lower(), item["callee"].lower()))
            index.links.setdefault(("CALLS", *pair), len(index.records) - 1)
    # What the users saw is a call too, and the agents quote it.
    for page in re.split(r"Page \d+: ", scenario["query"])[1:]:
        seen = f"call [users -> {scenario['target_service']}] {page.strip(' .')}"
        index.add_text(seen, {"text": seen}, scenario["target_service"].lower())
    checked = []
    for claim in claims:
        result = verify_claim(claim["text"], index)
        checked.append(
            {
                "text": claim["text"],
                "verdict": result.verdict,
                "reason": result.reason,
                "recurrence_rate": claim["recurrence_rate"],
                "not_repeated": claim["unsupported"],
            }
        )
    return checked


def run_condition(
    scenario: dict[str, Any], condition: str, samples: int, temperature: float
) -> dict[str, Any]:
    """Diagnose one incident several times under one condition."""
    evidence = pick_evidence(condition, scenario)
    lines = evidence_lines(evidence)
    if condition == "single":
        result = generate_and_score_single_llm(
            scenario, samples, temperature, retrieval_text="\n".join(lines)
        )
    else:
        result = generate_and_score(
            scenario, samples, temperature, {"retrieval_results": evidence}
        )
    return {
        "incident": scenario["id"],
        "condition": condition,
        "evidence": lines,
        "diagnoses": result["generations"],
        "claims": check_claims(result["claims"], scenario),
    }


# --- The two agent services ----------------------------------------------------


def _wait_until_ready(process: subprocess.Popen, url: str) -> None:
    for _ in range(100):
        if process.poll() is not None:
            break
        with contextlib.suppress(requests.RequestException):
            if requests.get(f"{url}/health", timeout=2).ok:
                return
        time.sleep(0.2)
    raise ExperimentStopped(f"the service at {url} did not start")


@contextlib.contextmanager
def agent_services(gateway_url: str, log: Path) -> Iterator[None]:
    """Start both agent services, with the gateway as their only LLM."""
    ports = {"investigation-engine": "18081", "agent-orchestrator": "18082"}
    urls = {name: f"http://127.0.0.1:{port}" for name, port in ports.items()}
    shared = {
        "DEEPSEEK_BASE_URL": gateway_url,
        "LLM_TIMEOUT_SECONDS": str(AGENT_TIMEOUT_SECONDS),
        "AGENT_ORCHESTRATOR_URL": urls["agent-orchestrator"],
        "INVESTIGATION_ENGINE_URL": urls["investigation-engine"],
    }
    before = {name: os.environ.get(name) for name in shared}
    # The real key stays with the gateway.
    hidden = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY")}
    os.environ.update(shared)
    started = []
    try:
        with log.open("a", encoding="utf-8") as errors:
            for name, port in ports.items():
                # Their normal output repeats every prompt. calls.jsonl has those.
                process = subprocess.Popen(  # pylint: disable=consider-using-with
                    [sys.executable, str(SERVICES / name / "main.py")],
                    env={**hidden, **shared, "PORT": port},
                    stdout=subprocess.DEVNULL,
                    stderr=errors,
                )
                started.append(process)
                _wait_until_ready(process, urls[name])
        yield
    finally:
        for process in started:
            process.terminate()
            process.wait(timeout=20)
        for name, value in before.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


# --- Settings and progress -----------------------------------------------------


def code_fingerprint() -> str:
    """Changes when any code that can affect a result changes."""
    files = [
        *(SERVICES / "api" / "app").rglob("*.py"),
        SERVICES / "investigation-engine" / "main.py",
        SERVICES / "agent-orchestrator" / "main.py",
    ]
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(str(path.relative_to(SERVICES)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def check_settings(folder: Path, settings: dict[str, Any]) -> None:
    """Save the settings, or refuse to go on with other ones.

    Results made with different code, prompts or settings must not end up in one
    table. Only new incidents may be added, after the ones that are there. Each time
    that happens is a phase.
    """
    path = folder / "settings.json"
    settings = dict(settings)
    phase = {
        "incidents": len(settings["incidents"]),
        "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        # Not compared: saving a result makes a new commit. code_sha256 is.
        "git_commit": settings.pop("git_commit"),
    }
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        before = saved["incidents"]
        same = {
            **settings,
            "incidents": settings["incidents"][: len(before)],
            "evidence_sha256": {
                name: settings["evidence_sha256"].get(name) for name in before
            },
        }
        changed = [name for name, value in same.items() if saved.get(name) != value]
        if changed:
            raise ExperimentStopped(
                f"{folder} was started with another {', '.join(changed)}. "
                "Use a new results folder."
            )
        if len(before) == phase["incidents"]:
            return
        phases = [*saved["phases"], phase]
    else:
        phases = [phase]
    text = json.dumps({**settings, "phases": phases}, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


def wait_for_low_price() -> None:
    """Sleep through DeepSeek's peak hours, when every call costs double."""
    told = False
    while is_peak(datetime.now(timezone.utc)):
        if not told:
            logger.warning("peak hours: waiting for the normal price")
            told = True
        time.sleep(60)


class Experiment:  # pylint: disable=too-few-public-methods
    """The incidents still to do, and what happens to each."""

    def __init__(self, folder: Path, gateway: Gateway, options: dict[str, Any]):
        self.folder, self.gateway, self.options = folder, gateway, options
        self.done = {
            (run["incident"], run["condition"])
            for run in read_lines(folder / "runs.jsonl")
        }
        self._failures = 0

    def _run_one(self, scenario: dict[str, Any], condition: str) -> None:
        if not self.options["allow_peak"]:
            wait_for_low_price()
        self.gateway.label = {"incident": scenario["id"], "condition": condition}
        clock = time.monotonic()
        problem = None
        try:
            run = run_condition(
                scenario,
                condition,
                self.options["samples"],
                self.options["temperature"],
            )
        except (SelfConsistencyUnavailableError, EvidenceUnavailableError) as exc:
            problem = str(exc)
        if problem is None:
            self._failures = 0
            seconds = round(time.monotonic() - clock, 1)
            add_line(self.folder / "runs.jsonl", {**run, "seconds": seconds})
            self.done.add((scenario["id"], condition))
            logger.warning(
                "%s %s done, $%.4f spent in total",
                scenario["id"],
                condition,
                self.gateway.spent,
            )
            return
        now = datetime.now(timezone.utc)
        add_line(
            self.folder / "failures.jsonl",
            {
                **self.gateway.label,
                "time": now.isoformat(timespec="seconds"),
                "problem": problem,
            },
        )
        if self.gateway.stopped:
            raise ExperimentStopped(self.gateway.stopped)
        logger.error("%s %s failed: %s", scenario["id"], condition, problem)
        self._failures += 1
        if self._failures >= MOST_FAILURES_IN_A_ROW:
            raise ExperimentStopped(f"{self._failures} failures in a row: {problem}")

    def run(self, scenarios: list[dict[str, Any]]) -> int:
        """Do what is not done yet. Returns how many runs are still missing."""
        with evaluation_store():
            for scenario in scenarios:
                left = [
                    name
                    for name in self.options["conditions"]
                    if (scenario["id"], name) not in self.done
                ]
                if not left:
                    continue
                try:
                    seed_incident(scenario)
                    assert_semantic_store_isolated(scenario["id"])
                    for condition in left:
                        self._run_one(scenario, condition)
                finally:
                    teardown_benchmark_data()
                    purge_semantic_store()
        wanted = {(s["id"], c) for s in scenarios for c in self.options["conditions"]}
        return len(wanted - self.done)


def run_experiment(
    folder: Path,
    scenarios: list[dict[str, Any]],
    gateway: Gateway,
    options: dict[str, Any],
) -> int:
    """Run the experiment in a folder. Returns how many runs are missing."""
    settings = {
        "provider": "deepseek",
        "model": gateway.settings.model,
        # Not the real key. Only the gateway has that.
        "api_key": "held-by-the-gateway",
    }
    experiment = Experiment(folder, gateway, options)
    with gateway, fixed_llm_settings(settings):
        with agent_services(gateway.url, folder / "services.log"):
            return experiment.run(scenarios)
