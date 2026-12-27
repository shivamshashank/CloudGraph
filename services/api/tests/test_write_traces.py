"""Tests for the trace pages: one per incident, and nothing left out."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "write_traces", SCRIPTS / "write_traces.py"
)
tracer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tracer)

ANSWER = {
    "system": "hs",
    "faults": [{"service": "stock", "chaos_type": "PodFailure", "role": "required"}],
    "service_edges": [["stock", "web"]],
}
LINE = "call [web -> stock] 0.0% failing before, 99.4% after"
SCENARIO = {
    "id": "orca-1",
    "query": "web is slow | very",
    "evidence": [{"text": LINE, "service": "web", "callee": "stock"}],
    "calls": [
        {"caller": "web", "callee": "stock", "requests_before": 5, "requests_after": 0}
    ],
}
# Long enough to be shared, with everything that could break a code block.
EVIDENCE = "Evidence:\n" + LINE + "\n```\n#### Call 9: x\n**Answer**\n" + "y" * 150
CLAIMS = "Extract the atomic factual claims from this"
AGENT = "You are a logs specialist AI."


def _call(system, prompt="Find the cause", content="{}", clock="03:10:11", **more):
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    return {
        "request": {"model": "m", "temperature": 0.8, "messages": messages},
        "incident": "orca-1",
        "condition": "hybrid",
        "answer": {"content": content} if content else None,
        "error": None if content else "timed out",
        "usage": {"prompt_tokens": 100, "completion_tokens": 7},
        "time": f"2026-12-27T{clock}+00:00",
        "seconds": 1.5,
        "cost": 0.001,
        "status": 200,
        "finish_reason": "stop",
        "model": "m",
        "fingerprint": "f",
        **more,
    }


def _diagnosis(service):
    cause = {"service": service, "fault_type": "service_down"}
    said = {"root_causes": [cause], "propagation": [{"from": service, "to": "web"}]}
    return {"diagnosis": said, "cause": f"{service} is down"}


def _run(condition="hybrid"):
    claim = {"verdict": "supported", "text": "a | b", "reason": "same"}
    return {
        "incident": "orca-1",
        "condition": condition,
        "diagnoses": [_diagnosis("stock"), _diagnosis("web")],
        "evidence": [LINE],
        "claims": [{**claim, "recurrence_rate": 0.5}],
    }


def _said(service):
    return json.dumps({"cause": f"{service} is down"})


def _calls():
    prompt = f"Look.\n\n{EVIDENCE}\n\n\nEnd | of `it`\n"
    return [
        _call(AGENT, prompt, "BEFORE THE FAILURE", "03:09:00"),
        _call(AGENT, prompt, "LOGS SAY\n\n```json\n{}\n```\n"),
        _call("You lead.", "Combine", "not usable"),
        _call("You lead.", "Combine", _said("stock")),
        _call(AGENT, prompt, None),
        _call("You lead.", "Combine", _said("web")),
        _call("x", CLAIMS, "CLAIMS", "03:10:12"),
    ]


FAILURES = [
    {
        "condition": "hybrid",
        "time": "2026-12-27T03:09:30+00:00",
        "problem": "no money",
    }
]


def test_every_call_is_named_after_its_part():
    """The page is only useful if it shows who said what."""
    assert tracer.role_of(_call(AGENT)) == "logs agent"
    assert tracer.role_of(_call("You combine reports.")) == "main agent"
    assert tracer.role_of(_call("You diagnose.", condition="single")) == "single LLM"
    assert tracer.role_of(_call("x", CLAIMS)) == "claim extractor"


def test_every_request_and_answer_can_be_rebuilt_from_the_page():
    """Shared text is written once, and still nothing is lost."""
    calls = _calls()
    text = tracer.page([_run()], calls, FAILURES, SCENARIO, ANSWER)
    assert text.count("y" * 150) == 1
    rebuilt = tracer.read_calls(text)
    assert [request for request, _ in rebuilt] == [call["request"] for call in calls]
    answers = [(call["answer"] or {"content": ""})["content"] for call in calls]
    assert [answer for _, answer in rebuilt] == answers
    tracer.check_page(text, calls)


@pytest.mark.parametrize("change", [("Combine", "Combin"), ("0.8", "0.7")])
def test_a_page_that_differs_from_the_log_is_refused(change):
    """One letter of a request, or one setting."""
    calls = _calls()
    text = tracer.page([_run()], calls, FAILURES, SCENARIO, ANSWER)
    with pytest.raises(ValueError, match="differs from the log"):
        tracer.check_page(text.replace(*change), calls)
    with pytest.raises(ValueError, match="differs from the log"):
        tracer.check_page(text, calls[1:])


def test_a_page_shows_the_truth_the_tries_and_the_checks():
    """Failed attempts and unusable answers are shown as such."""
    text = tracer.page([_run()], _calls(), FAILURES, SCENARIO, ANSWER)
    assert "- True cause: stock (service_down)" in text
    assert "- What users noticed: web is slow / very" in text
    assert "| 1 of 2 | 1 of 2 | 7 | 700 | 49 | $0.0070 |" in text
    assert "| 1 | stock (service_down) | stock (service_down) | yes | yes |" in text
    assert "| 2 | web (service_down) | stock (service_down) | no | no |" in text
    assert "| supported | a / b | same | 50% |" in text
    assert "| 1 | 1 | below |" in text and "| web | stock | 5 | 0 |" in text
    assert "An attempt failed: no money" in text
    assert "No answer: timed out" in text
    places = [
        text.index(part)
        for part in (
            "### hybrid: Failed attempt, done again",
            "BEFORE THE FAILURE",
            "### hybrid: Try 1 (the first answer could not be used",
            "LOGS SAY",
            "### hybrid: Try 2\n",
            "### hybrid: Claims taken",
        )
    ]
    assert places == sorted(places)


def test_the_index_has_one_row_per_incident():
    """With a column for each method that was run."""
    text = tracer.index_page([("orca-1", [_run("raw"), _run()], ANSWER)])
    assert "| Incident | System | True cause | Fault type | raw | hybrid |" in text
    link = "[orca-1](orca-1.md)"
    assert f"| {link} | hs | stock | service_down | 1 of 2 | 1 of 2 |" in text


def test_the_script_writes_the_pages(tmp_path, monkeypatch):
    """Calls of a method without a result yet are left out."""
    (tmp_path / "scenarios").mkdir()
    (tmp_path / "scenarios" / "orca-1.json").write_text(json.dumps(SCENARIO))
    (tmp_path / "answers.json").write_text(json.dumps({"orca-1": ANSWER}))
    calls = [*_calls()[1:], _call("You diagnose.", "UNFINISHED", condition="single")]
    for name, records in (("runs", [_run()]), ("calls", calls)):
        text = "".join(json.dumps(record) + "\n" for record in records)
        (tmp_path / f"{name}.jsonl").write_text(text)
    monkeypatch.setattr(
        sys, "argv", ["x", "--data", str(tmp_path), "--out", str(tmp_path)]
    )
    tracer.main()
    text = (tmp_path / "traces" / "orca-1.md").read_text()
    assert "LOGS SAY" in text and "UNFINISHED" not in text
    assert "orca-1.md" in (tmp_path / "traces" / "README.md").read_text()
