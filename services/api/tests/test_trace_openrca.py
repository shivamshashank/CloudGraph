"""Tests for the readable trace pages of experiment 4."""

import importlib.util
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "trace_openrca", SCRIPTS / "trace_openrca.py"
)
tracer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tracer)

ANSWER = {
    "system": "hs",
    "faults": [{"service": "stock", "chaos_type": "PodFailure", "role": "required"}],
    "service_edges": [["stock", "web"]],
}


def _call(system, prompt="Find the cause", condition="hybrid", content="{}"):
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    return {
        "request": {"messages": messages},
        "condition": condition,
        "answer": {"content": content} if content else None,
        "error": None if content else "timed out",
        "usage": {"prompt_tokens": 100, "completion_tokens": 7},
        "time": "2026-12-27T03:10:11Z",
        "seconds": 1.5,
        "cost": 0.001,
        "status": 200,
        "finish_reason": "stop",
    }


def _diagnosis(service):
    cause = {"service": service, "fault_type": "service_down"}
    return {"diagnosis": {"root_causes": [cause], "propagation": []}, "cause": "x"}


def test_every_call_is_named_after_its_part():
    """The page is only useful if it shows who said what."""
    agent = _call("You are a logs specialist for microservices.")
    assert tracer.role_of(agent) == "logs agent"
    assert tracer.role_of(_call("You combine reports.")) == "main agent"
    assert tracer.role_of(_call("You diagnose.", condition="single")) == "single LLM"
    claims = _call("x", "Extract the atomic factual claims from this")
    assert tracer.role_of(claims) == "claim extractor"


def test_a_page_shows_the_truth_the_tries_and_every_answer():
    """Right and wrong tries, failed calls, and claims with a pipe in them."""
    run = {
        "incident": "orca-1",
        "condition": "hybrid",
        "seconds": 3.0,
        "diagnoses": [_diagnosis("stock"), _diagnosis("web")],
        "evidence": ["call [web -> stock] slow"],
        "claims": [{"verdict": "supported", "text": "a | b", "reason": "same"}],
    }
    calls = [
        _call("You are a logs specialist for microservices.", content="LOGS SAY"),
        _call("You combine reports.", content="FIRST"),
        _call("You combine reports.", content=None),
        _call("x", "Extract the atomic factual claims from this", content="CLAIMS"),
    ]
    text = tracer.page(run, calls, {"query": "web is slow"}, ANSWER)
    assert "True cause: stock (service_down)" in text
    assert "| 1 | stock (service_down) | yes | yes |" in text
    assert "| 2 | web (service_down) | no | no |" in text
    assert "Cost: $0.0040 for 4 calls" in text
    assert text.index("LOGS SAY") < text.index("FIRST") < text.index("## Try 2")
    assert "no answer: timed out" in text
    assert "| supported | a / b | same |" in text
    assert "CLAIMS" not in text
