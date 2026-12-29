"""Tests for how the claim checker is tested: which claims count as true or false."""

import importlib.util
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "evaluate_claim_checker", SCRIPTS / "evaluate_claim_checker.py"
)
checks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checks)

SCENARIO = {
    "id": "orca-1",
    "target_service": "web",
    "query": "Users report slow requests on web.",
    "services": ["ads", "cart", "cart-db", "web"],
    "evidence": [
        {
            "kind": "metric",
            "service": "cart",
            "text": "metric cart_cpu: mean 0.25 in the 5min before 1700000300, "
            "1.5 in the 5min after",
        },
        {
            "kind": "call",
            "service": "web",
            "callee": "cart",
            "text": "call [web -> cart] 0.0% failing before, 99.4% after; "
            "90% finished within 0.012 s before, 1.82 s after",
        },
        {
            "kind": "metric",
            "service": "cart",
            "text": "metric cart_ready: mean 1 in the 5min before 1700000300, "
            "0 in the 5min after",
        },
    ],
}
TRUE = "cart CPU rose from 0.25 to 1.5"


def test_one_fact_is_changed_in_every_false_copy():
    """And a service that is part of a longer name is left alone."""
    assert dict(checks.cases([TRUE], SCENARIO)) == {
        "true": TRUE,
        "values swapped": "cart CPU rose from 1.5 to 0.25",
        "wrong number": "cart CPU rose from 0.25 to 2.25",
        "opposite direction": "cart CPU fell from 0.25 to 1.5",
        "wrong service": "ads CPU rose from 0.25 to 1.5",
    }
    assert not list(checks.cases(["cart-db CPU rose from 0.25 to 1.5"], SCENARIO))


def test_only_claims_that_must_be_true_are_used():
    """No service, a negation, or a pair like 1 and 0 could mean anything."""
    for claim in (
        "CPU rose from 0.25 to 1.5",
        "cart CPU did not rise from 0.25 to 1.5",
        "cart went from 1 to 0",
        "cart CPU rose to 1.5",
    ):
        assert not list(checks.cases([claim], SCENARIO))


def test_the_table_counts_what_each_rule_accepts(tmp_path):
    """From saved runs and calls. The claim came back in one of two tries."""
    (tmp_path / "scenarios").mkdir()
    (tmp_path / "scenarios" / "orca-1.json").write_text(json.dumps(SCENARIO))
    claims = [{"text": TRUE, "recurrence_rate": 1.0, "not_repeated": False}]
    run = {"incident": "orca-1", "condition": "hybrid", "claims": claims}
    (tmp_path / "runs.jsonl").write_text(json.dumps(run) + "\n")

    def call(text):
        prompt = {"content": "Extract the atomic factual claims from this"}
        answer = {"content": json.dumps({"claims": [{"text": text}]})}
        about = {"incident": "orca-1", "condition": "hybrid"}
        return {**about, "request": {"messages": [prompt]}, "answer": answer}

    saved = [call(TRUE), call(TRUE), call("The disk is full")]
    (tmp_path / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in saved))
    accepted = checks.evaluate(tmp_path, [tmp_path])
    kinds = [kind for kind, _ in checks.cases([TRUE], SCENARIO)]
    assert accepted["total"] == accepted[checks.EVERYTHING] == dict.fromkeys(kinds, 1)
    assert accepted[checks.CHECKER] == {**dict.fromkeys(kinds, 0), "true": 1}
    assert accepted[checks.REPEATED]["true"] == 1
    assert not any(accepted[checks.SYMPTOM].values())
