"""Tests for running and scoring the experiment: money, resuming and scores."""

import json
import contextlib
import importlib.util
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest
import requests

from app.research import experiment_runner as runner
from app.research import gpcs, llm_gateway, llm_settings, scoring
from app.research.llm_gateway import (
    Gateway,
    ModelSettings,
    add_line,
    pack,
    read_lines,
)
from app.research.self_consistency import SelfConsistencyUnavailableError

SERVICES = Path(__file__).resolve().parents[2]
REQUEST = {
    "model": "x",
    "messages": [{"role": "user", "content": "say json"}],
    "temperature": 0.8,
}
USAGE = {
    "prompt_tokens": 1_000_000,
    "prompt_cache_hit_tokens": 400_000,
    "completion_tokens": 100_000,
}


def _reply(usage=None, status=200):
    message = {"content": '{"finding": "x"}'}
    return status, {
        "model": "deepseek-v4-pro",
        "choices": [{"finish_reason": "stop", "message": message}],
        "usage": usage or {"prompt_tokens": 10, "completion_tokens": 5},
    }


@pytest.fixture(name="gateway")
def _gateway(tmp_path):
    """A gateway without waiting times. Set .upstream to script the replies."""
    gateway = Gateway(
        lambda _payload: _reply(),
        ModelSettings("deepseek-v4-pro"),
        1.0,
        tmp_path / "calls.jsonl",
    )
    gateway.retry_wait = 0
    with gateway:
        yield gateway


# --- money ----------------------------------------------------------------


def test_cost_follows_the_price_list():
    """Checked by hand: 0.4 cached, 0.6 new and 0.1 out, in millions."""
    expected = 0.4 * 0.022 + 0.6 * 0.66 + 0.1 * 1.98
    assert llm_gateway.cost_of(USAGE, "deepseek-v4-pro", False) == pytest.approx(
        expected
    )
    assert llm_gateway.cost_of(USAGE, "deepseek-v4-pro", True) == pytest.approx(
        2 * expected
    )


@pytest.mark.parametrize(
    ("day", "hour", "peak"),
    [(25, 1, True), (25, 4, False), (25, 9, True), (25, 10, False), (26, 2, False)],
)
def test_peak_hours(day, hour, peak):
    """25 December 2026 is a Friday, the 26th a Saturday."""
    moment = datetime(2026, 12, day, hour, tzinfo=timezone.utc)
    assert llm_gateway.is_peak(moment) is peak


def test_a_call_that_could_pass_the_cap_is_never_sent(gateway):
    """The cap is checked before the money is spent, not after."""
    sent = []
    gateway.upstream = lambda payload: sent.append(payload) or _reply()
    gateway.cap = 0.01  # 8192 tokens at peak price could cost 0.032
    status, body = gateway.send(REQUEST)
    assert status == 402 and "spending cap" in body["error"]
    assert not sent and gateway.stopped
    gateway.cap = 100
    assert gateway.send(REQUEST)[0] == 402  # stays stopped


def test_calls_at_the_same_time_cannot_pass_the_cap_together(gateway):
    """Five specialists call at once. Each sees what the others may spend."""
    gateway.cap = 0.05
    inner = []

    def _slow(_payload):
        if not inner:
            inner.append(None)
            inner.append(gateway.send(REQUEST)[0])
        return _reply()

    gateway.upstream = _slow
    assert gateway.send(REQUEST)[0] == 200
    assert inner[1] == 402


def test_a_lost_reply_counts_as_paid(gateway):
    """The provider may have billed it, so the most it can cost is counted."""

    def _lost(_payload):
        raise requests.Timeout("no reply")

    gateway.upstream = _lost
    assert gateway.send(REQUEST)[0] == 504
    records = read_lines(gateway.log)
    assert len(records) == 3 and all(r["cost_is_assumed"] for r in records)
    assert gateway.spent == pytest.approx(sum(r["cost"] for r in records), abs=1e-6)
    assert gateway.spent > 0.09


def test_a_wrong_key_stops_everything(gateway):
    """Nothing after it can work, and an empty account is the same."""
    gateway.upstream = lambda _payload: (401, {"error": "bad key"})
    assert gateway.send(REQUEST)[0] == 401
    assert "401" in gateway.stopped


def test_a_busy_provider_is_tried_again(gateway):
    """Paying for a whole diagnosis again would cost far more."""
    replies = [(429, {"error": "busy"}), _reply()]
    gateway.upstream = lambda _payload: replies.pop(0)
    assert gateway.send(REQUEST)[0] == 200
    assert [r["status"] for r in read_lines(gateway.log)] == [429, 200]


def test_money_spent_before_a_restart_counts(gateway, tmp_path):
    """Otherwise every restart would get the full cap again."""
    gateway.send(REQUEST)
    path = tmp_path / "calls.jsonl"
    with path.open("a", encoding="utf-8") as file:
        file.write('{"cost": 0.5, "cut o')
    again = Gateway(_reply, ModelSettings("deepseek-v4-pro"), 1.0, path)
    assert again.spent == pytest.approx(gateway.spent, abs=1e-8) and again.spent > 0
    assert len(read_lines(path)) == 1


def test_every_call_is_recorded_without_the_key(monkeypatch, tmp_path):
    """The key goes to the provider and nowhere else."""
    seen = {}

    def _post(url, headers, json, timeout):  # pylint: disable=redefined-outer-name
        seen.update(url=url, headers=headers, body=json, timeout=timeout)
        status, body = _reply()
        return types.SimpleNamespace(status_code=status, json=lambda: body)

    upstream = llm_gateway.deepseek("secret-key")
    gateway = Gateway(
        upstream, ModelSettings("deepseek-v4-pro"), 1.0, tmp_path / "calls.jsonl"
    )
    gateway.label = {"incident": "orca-1", "condition": "raw"}
    monkeypatch.setattr(llm_gateway.requests, "post", _post)
    gateway.send(REQUEST)
    assert seen["headers"]["Authorization"] == "Bearer secret-key"
    text = gateway.log.read_text(encoding="utf-8")
    assert "secret-key" not in text
    (record,) = read_lines(gateway.log)
    assert record["incident"] == "orca-1" and record["condition"] == "raw"
    assert record["model"] == "deepseek-v4-pro"
    assert record["usage"]["completion_tokens"] == 5
    assert record["request"]["temperature"] == 0.8


# --- the provider ---------------------------------------------------------


def test_the_cheap_model_is_the_default():
    """A forgotten option must not cost several times more, or change the study."""
    assert llm_gateway.ModelSettings().model == "deepseek-flash"


def test_thinking_is_off_unless_asked_for():
    """DeepSeek thinks by default, and then ignores the temperature."""
    assert ModelSettings().apply(REQUEST)["thinking"] == {"type": "disabled"}
    sent = ModelSettings(thinking="high").apply(REQUEST)
    assert sent["thinking"] == {"type": "enabled"}
    assert sent["reasoning_effort"] == "high"


def _load(folder):
    spec = importlib.util.spec_from_file_location(
        folder.replace("-", "_") + "_deepseek", SERVICES / folder / "main.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_all_three_callers_reach_the_gateway(gateway, monkeypatch):
    """A call that goes around it would be neither logged nor capped."""
    monkeypatch.setenv("DEEPSEEK_BASE_URL", gateway.url)
    settings = {"provider": "deepseek", "api_key": "none", "model": "deepseek-v4-pro"}
    engine, orchestrator = _load("investigation-engine"), _load("agent-orchestrator")
    assert engine.call_llm("json", **settings) == {"finding": "x"}
    assert orchestrator.call_llm("json", llm_settings=settings) == {"finding": "x"}
    assert gpcs.call_llm("json", llm_settings=settings) == {"finding": "x"}
    assert len(read_lines(gateway.log)) == 3


def test_deepseek_never_gets_the_key_of_another_provider(monkeypatch):
    """The fallback used to take whichever key it found first."""
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "for-openai")  # gitleaks:allow
    for module in (_load("investigation-engine"), _load("agent-orchestrator")):
        settings = {"provider": "deepseek"}
        if hasattr(module, "ConsensusEngine"):
            settings = {"llm_settings": settings}
        with pytest.raises(ValueError, match="No API key"):
            module.call_llm("x", **settings)
    assert gpcs.call_llm("x", llm_settings={"provider": "deepseek"}) is None


def test_claims_are_read_from_a_json_object(monkeypatch):
    """JSON mode cannot return a bare list, which was all that was accepted."""
    claim = {"claim_id": "claim-1", "text": "stock failed", "claim_type": "state"}
    monkeypatch.setattr(gpcs, "call_llm", lambda *_a, **_k: {"claims": [claim]})
    scorer = gpcs.GraphProvenanceClaimScorer()
    assert [c["text"] for c in scorer.extract_claims({"cause": "x"})] == [
        "stock failed"
    ]
    assert scorer.last_extraction_method == "llm"


def test_the_users_own_settings_are_left_alone(monkeypatch):
    """An experiment must not read or change what the user saved."""

    def _no_database(*_args):
        raise AssertionError("the stored settings must not be read")

    monkeypatch.setattr(llm_settings.neo4j_client, "execute_query", _no_database)
    with llm_settings.fixed_llm_settings({"provider": "deepseek"}):
        assert llm_settings.load_stored_llm_settings() == {"provider": "deepseek"}
    monkeypatch.setattr(llm_settings.neo4j_client, "execute_query", lambda *_a: [])
    assert not llm_settings.load_stored_llm_settings()


# --- running and resuming -------------------------------------------------

SCENARIO = {
    "id": "orca-1",
    "target_service": "web",
    "query": "Users report slow requests on web. Page 1: 0.0% failing before, 0.0% "
    "after; 90% finished within 0.012 s before, 1.82 s after.",
    "services": ["cart", "stock", "web"],
    "evidence": [
        {
            "kind": "metric",
            "service": "stock",
            "text": "metric stock_latency-90: mean 0.1 in the 5min before 17, "
            "2 in the 5min after",
        },
        {
            "kind": "metric",
            "service": "cart",
            "text": "metric cart_latency-90: mean 0.1 in the 5min before 17, "
            "0.4 in the 5min after",
        },
        {
            "kind": "call",
            "service": "cart",
            "callee": "stock",
            "text": "call [cart -> stock] 0.0% failing before, 100.0% after",
        },
    ],
}
OPTIONS = {
    "samples": 3,
    "temperature": 0.8,
    "conditions": ["none", "raw", "hybrid"],
    "allow_peak": True,
}


@pytest.fixture(name="attempts")
def _attempts(monkeypatch):
    """Replace storage and the agents. Returns the attempted conditions."""
    attempts = []

    def _run(scenario, condition, *_options):
        attempts.append(condition)
        return {"incident": scenario["id"], "condition": condition}

    for name in (
        "seed_incident",
        "assert_semantic_store_isolated",
        "teardown_benchmark_data",
        "purge_semantic_store",
    ):
        monkeypatch.setattr(runner, name, lambda *_a: None)
    monkeypatch.setattr(runner, "evaluation_store", contextlib.nullcontext)
    monkeypatch.setattr(runner, "run_condition", _run)
    return attempts


def test_a_stopped_experiment_carries_on_where_it_was(gateway, attempts, tmp_path):
    """Finished runs are paid for. They are never made again."""
    first = runner.Experiment(tmp_path, gateway, {**OPTIONS, "conditions": ["none"]})
    assert first.run([SCENARIO]) == 0
    assert runner.Experiment(tmp_path, gateway, OPTIONS).run([SCENARIO]) == 0
    assert attempts == ["none", "raw", "hybrid"]


def test_failures_are_written_down_and_stay_missing(
    gateway, attempts, tmp_path, monkeypatch
):
    """And three in a row stop the experiment before it wastes money."""

    def _fail(*_args):
        attempts.append("failed")
        raise SelfConsistencyUnavailableError("bad answer")

    monkeypatch.setattr(runner, "run_condition", _fail)
    experiment = runner.Experiment(tmp_path, gateway, OPTIONS)
    with pytest.raises(runner.ExperimentStopped, match="3 failures in a row"):
        experiment.run([SCENARIO, {**SCENARIO, "id": "orca-2"}])
    assert len(attempts) == 3 and not experiment.done
    problems = read_lines(tmp_path / "failures.jsonl")
    assert [p["problem"] for p in problems] == ["bad answer"] * 3


def test_packed_logs_can_be_read_and_added_to(tmp_path):
    """So a packed run can still be scored, and carried on."""
    path = tmp_path / "calls.jsonl"
    pack(path)  # nothing to do
    records = [{"n": n, "text": "same\u2028 text"} for n in range(50)]
    for record in records:
        add_line(path, record)
    pack(path)
    assert [file.name for file in tmp_path.iterdir()] == ["calls.jsonl.xz"]
    assert read_lines(path) == records and not path.exists()
    add_line(path, {"n": 50})
    assert [file.name for file in tmp_path.iterdir()] == ["calls.jsonl"]
    assert read_lines(path) == [*records, {"n": 50}]


def test_evidence_is_removed_even_if_the_isolation_check_fails(
    gateway, attempts, tmp_path, monkeypatch
):
    """Or the leftovers would reach the next incident."""

    def _not_alone(_name):
        raise RuntimeError("evidence of another incident")

    removed = []
    monkeypatch.setattr(runner, "assert_semantic_store_isolated", _not_alone)
    monkeypatch.setattr(runner, "teardown_benchmark_data", lambda: removed.append(1))
    monkeypatch.setattr(runner, "purge_semantic_store", lambda: removed.append(2))
    with pytest.raises(RuntimeError, match="another incident"):
        runner.Experiment(tmp_path, gateway, OPTIONS).run([SCENARIO])
    assert removed == [1, 2] and not attempts


def _settings(names, **other):
    evidence = {name: f"evidence of {name}" for name in names}
    base = {"code_sha256": "a", "incidents": names, "evidence_sha256": evidence}
    return {**base, "git_commit": "one", **other}


def test_a_study_can_grow(tmp_path):
    """New incidents go to the end. A commit in between changes nothing."""
    runner.check_settings(tmp_path, _settings(["x"]))
    runner.check_settings(tmp_path, _settings(["x"], git_commit="two"))
    runner.check_settings(tmp_path, _settings(["x", "y"], git_commit="three"))
    saved = json.loads((tmp_path / "settings.json").read_text())
    assert saved["incidents"] == ["x", "y"] and set(saved["evidence_sha256"]) == {
        "x",
        "y",
    }
    phases = [(p["incidents"], p["git_commit"]) for p in saved["phases"]]
    assert phases == [(1, "one"), (2, "three")]


@pytest.mark.parametrize(
    ("settings", "why"),
    [
        (_settings(["x", "y", "z"], code_sha256="b"), "code_sha256"),
        (_settings(["y", "x", "z"]), "incidents"),
        (_settings(["x"]), "incidents, evidence_sha256"),
        (
            _settings(["x", "y"], evidence_sha256={"x": "other", "y": ""}),
            "evidence_sha256",
        ),
    ],
)
def test_nothing_else_may_change(tmp_path, settings, why):
    """One table must come from one version of the code, prompts and evidence."""
    runner.check_settings(tmp_path, _settings(["x", "y"]))
    before = (tmp_path / "settings.json").read_text()
    with pytest.raises(runner.ExperimentStopped, match=f"another {why}"):
        runner.check_settings(tmp_path, settings)
    assert (tmp_path / "settings.json").read_text() == before


def test_the_runner_never_mentions_the_answers():
    """Scoring is a separate command, run afterwards."""
    text = Path(runner.__file__).read_text(encoding="utf-8")
    assert "answers.json" not in text and "service_edges" not in text


def test_claims_are_checked_against_the_whole_incident():
    """Not only against the lines that one condition happened to show."""
    texts = [
        "stock latency-90 rose from 0.1 to 2",
        "stock latency-90 dropped",
        "Users saw p90 web latency rise from 0.012 s to 1.82 s",
        "cart calls stock",
        "The moon is made of cheese",
    ]
    claims = [{"text": t, "recurrence_rate": 1.0, "unsupported": False} for t in texts]
    verdicts = [c["verdict"] for c in runner.check_claims(claims, SCENARIO)]
    assert verdicts == [
        "supported",
        "contradicted",
        "not_enough_evidence",  # web's own latency is not recorded
        "supported",
        "not_enough_evidence",
    ]


# --- scores ---------------------------------------------------------------

ANSWER = {
    "faults": [
        {"service": "stock", "chaos_type": "PodKill", "role": "required"},
        {"service": "web", "chaos_type": "CPUStress", "role": "not_effective"},
    ],
    "service_edges": [["stock", "cart"], ["cart", "web"]],
}


def _diagnosis(service, kind, *steps):
    return {
        "root_causes": [{"service": service, "fault_type": kind}],
        "propagation": [{"from": a, "to": b} for a, b in steps],
    }


def test_scores_of_one_diagnosis():
    """Worked out by hand."""
    wrong_way = _diagnosis("stock", "cpu_stress", ("stock", "cart"), ("web", "cart"))
    assert scoring.score_diagnosis(wrong_way, ANSWER) == {
        "right_service": 1.0,
        "right_fault_type": 0.0,
        "path_found": 0.5,
        "path_correct": 0.5,
    }
    # web had a fault that did nothing, so naming it is wrong.
    nothing = scoring.score_diagnosis(_diagnosis("web", "cpu_stress"), ANSWER)
    assert set(nothing.values()) == {0.0}


def test_only_the_first_cause_counts():
    """Otherwise listing every service would always be right."""
    diagnosis = _diagnosis("cart", "service_down")
    diagnosis["root_causes"].append({"service": "stock", "fault_type": "service_down"})
    assert scoring.score_diagnosis(diagnosis, ANSWER)["right_service"] == 0


def test_a_fault_that_reached_no_other_service_is_skipped():
    """The dataset's rule: naming an optional fault is neither right nor wrong."""
    optional = {"service": "cart", "chaos_type": "PodKill", "role": "optional"}
    answer = {**ANSWER, "faults": [optional, *ANSWER["faults"]]}
    diagnosis = _diagnosis("cart", "service_down")
    assert scoring.score_diagnosis(diagnosis, answer)["right_service"] == 0
    diagnosis["root_causes"].append({"service": "stock", "fault_type": "service_down"})
    scores = scoring.score_diagnosis(diagnosis, answer)
    assert scores["right_service"] == scores["right_fault_type"] == 1


def test_a_second_accepted_service_counts():
    """For three faults the evidence cannot tell the two services apart."""
    fault = {**ANSWER["faults"][0], "also_accept": ["cart"]}
    answer = {**ANSWER, "faults": [fault]}
    scores = scoring.score_diagnosis(_diagnosis("cart", "service_down"), answer)
    assert scores["right_service"] == 1


def test_an_incident_counts_once_however_often_it_is_diagnosed():
    """Three diagnoses of one incident are not three independent results."""
    found = [_diagnosis(s, "service_down") for s in ("stock", "stock", "web")]
    run = {"diagnoses": [{"diagnosis": d} for d in found]}
    assert scoring.score_run(run, ANSWER)["right_service"] == pytest.approx(2 / 3)


def test_simple_rules():
    """What an LLM has to beat."""
    assert scoring.most_worsened_services(SCENARIO) == ["stock", "cart", "web"]
    assert scoring.baseline_scores(SCENARIO, ANSWER) == {
        "most worsened service": 1.0,
        "symptom service": 0.0,
    }


def test_comparisons_use_only_incidents_with_both_conditions():
    """A failed run must not count against one side only."""

    def _row(incident, condition, right):
        scores = {name: 0.0 for name in scoring.MEASURES}
        return {
            "incident": incident,
            "condition": condition,
            "scores": {**scores, "right_service": right},
            "first_is_right": bool(right),
            "claims": [{"verdict": "supported", "not_repeated": False}],
            "cost": 0.1,
            "tokens": 10,
            "calls": 1,
        }

    rows = [
        _row("a", "hybrid", 1.0),
        _row("a", "raw", 0.0),
        _row("b", "hybrid", 1.0),
        _row("b", "raw", 1.0),
        _row("c", "hybrid", 0.0),
    ]
    summary = scoring.summarise(rows, {"a": {"rule": 1.0}, "b": {"rule": 0.0}})
    main = summary["right_service_comparisons"]["main: hybrid against raw"]
    assert main == {"incidents": 2, "difference": 0.5, "interval_95": [0.0, 1.0]}
    assert summary["conditions"]["hybrid"]["incidents"] == 3
    assert summary["conditions"]["hybrid"]["claims_when_wrong"]["runs"] == 1
    assert summary["baselines_right_service"] == {"rule": 0.5}
