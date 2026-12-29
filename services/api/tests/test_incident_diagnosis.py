"""Tests for the diagnosis of whole-system incidents by the five agents.

Requests go through both real services over HTTP. Only the LLM is replaced, by a
function that records every prompt. In the incident, users complain about web;
the cause is stock, behind cart.
"""

import importlib.util
import json
import threading
import types
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from app.research import diagnosis, gpcs, self_consistency
from app.research.self_consistency import SelfConsistencyUnavailableError

SERVICES = Path(__file__).resolve().parents[2]
SPECIALISTS = ["monitoring", "logs", "deployments", "topology", "security"]
SCENARIO = {
    "id": "orca-1a2b3c4d",
    "query": "Users report slow or failing requests on web. Page 1: 0.0% failing "
    "before, 40.0% after",
    "target_service": "web",
    "target_entity": "web",
    "started_at": 1_700_000_300,
    "investigated_at": 1_700_000_600,
    "services": ["cart", "stock", "web"],
    "calls": [],
    "evidence": [],
    "observed_symptoms": [],
}
CALL = "call [cart -> stock] 0.0% failing before, 100.0% after"
LOG = "log [cart] ERROR connection refused"
RAW = [
    {"labels": ["Service"], "properties": {"name": "stock"}, "hop_distance": 0},
    {"labels": ["Trace"], "properties": {"message": CALL, "timestamp": 1_700_000_600}},
    {"labels": ["Log"], "properties": {"message": LOG, "timestamp": 1_700_000_307}},
    {"id": "orca-1a2b3c4d-1", "text": CALL, "metadata": {"timestamp": 1_700_000_600}},
]
HYBRID = [
    {
        "id": "orca-1a2b3c4d-1",
        "text": CALL,
        "score": 0.71,
        "score_breakdown": {"graph_proximity": {"hop_distance": 2}},
        "metadata": {"timestamp": 1_700_000_600, "scenario_id": "orca-1a2b3c4d"},
    },
    {"text": "", "properties": {"message": LOG, "timestamp": 1_700_000_307}},
]
ANSWER = {
    "title": "stock is down",
    "summary": "stock stopped and cart failed.",
    "cause": "stock stopped answering.",
    "root_causes": [{"service": "stock", "fault_type": "service_down"}],
    "propagation": [{"from": "stock", "to": "cart"}, {"from": "cart", "to": "web"}],
}


def _load(folder):
    spec = importlib.util.spec_from_file_location(
        folder.replace("-", "_") + "_incident", SERVICES / folder / "main.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _reply(value):
    if isinstance(value, Exception):
        raise value
    return value


class Team:
    """Both agent services, with a stand-in LLM that records its calls."""

    def __init__(self):
        self.engine = _load("investigation-engine")
        self.orchestrator = _load("agent-orchestrator")
        self.specialist_calls, self.main_calls = [], []
        self.finding = {"finding": "cart cannot reach stock", "confidence": 0.8}
        self.answer = dict(ANSWER)
        self.address = ""

    def ask_specialist(self, **call):
        """Stand-in for the specialists' LLM."""
        self.specialist_calls.append(call)
        return _reply(self.finding)

    def ask_main(self, **call):
        """Stand-in for the main agent's LLM."""
        self.main_calls.append(call)
        return _reply(self.answer)

    def prompts(self):
        """Everything any model was told."""
        calls = self.specialist_calls + self.main_calls
        return [f"{call['system_prompt']}\n{call['prompt']}" for call in calls]

    def diagnose(self, evidence, temperature=0.8):
        """One full run, as the experiment does it."""
        # pylint: disable-next=protected-access
        return self_consistency._request_one_sample(
            SCENARIO, temperature, self.address, retrieval_results=evidence
        )


@pytest.fixture(name="team")
def _team(monkeypatch):
    team = Team()

    def _no_database(*_args, **_kwargs):
        raise AssertionError("the agents must not read the database")

    monkeypatch.setattr(team.engine.neo4j_client, "execute_query", _no_database)
    monkeypatch.setattr(team.engine, "call_llm", team.ask_specialist)
    monkeypatch.setattr(team.orchestrator, "call_llm", team.ask_main)
    monkeypatch.setattr(self_consistency, "load_stored_llm_settings", lambda: {})
    servers = [
        ThreadingHTTPServer(("127.0.0.1", 0), handler)
        for handler in (
            team.engine.InvestigationHandler,
            team.orchestrator.OrchestratorHandler,
        )
    ]
    for server in servers:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    engine, orchestrator = (
        f"http://127.0.0.1:{server.server_address[1]}" for server in servers
    )
    monkeypatch.setattr(team.orchestrator, "INVESTIGATION_ENGINE_URL", engine)
    team.address = orchestrator
    yield team
    for server in servers:
        server.shutdown()
        server.server_close()


# --- what the models are told ---------------------------------------------


def test_all_six_agents_get_the_symptom_and_the_list_of_services(team):
    """They used to be told which service was at fault."""
    result = team.diagnose(HYBRID)
    assert len(team.specialist_calls) == 5 and len(team.main_calls) == 1
    for prompt in team.prompts():
        assert SCENARIO["query"] in prompt
        assert "Services in the system: cart, stock, web." in prompt
    assert result["diagnosis"]["root_causes"] == ANSWER["root_causes"]
    assert [agent["name"] for agent in result["agents"]] == SPECIALISTS


def test_prompts_do_not_suggest_a_cause_or_show_the_method(team):
    """The old prompts asked for "noisy neighbors", and agents found them."""
    team.diagnose(HYBRID)
    assert len(team.prompts()) == 6
    for prompt in team.prompts():
        lower = prompt.lower()
        for hint in ("noisy", "leak", "oom", "regression", "anomal", "threat"):
            assert hint not in lower, hint
        for detail in ("graph", "hybrid", "score", "hop", "benchmark", "orca"):
            assert detail not in lower, detail


def test_without_evidence_nothing_points_at_the_cause(team):
    """Outside the alphabetical list of services, the cause is never named."""
    team.diagnose(None)
    assert not team.specialist_calls
    (prompt,) = team.prompts()
    assert "stock" not in prompt.replace("cart, stock, web", "")
    assert prompt.count("had no evidence to look at") == 5


def test_the_same_evidence_reads_the_same_in_every_condition():
    """Otherwise a difference in layout could pass for a difference in method."""
    raw, hybrid = (diagnosis.build_incident(SCENARIO, items) for items in (RAW, HYBRID))
    assert raw == hybrid
    assert raw["evidence"] == [CALL, f"{LOG} (at 1700000307)"]


def test_only_the_topology_agent_gets_the_links_in_its_evidence(team):
    """Links come from the evidence, so they do not give away the whole map."""
    team.diagnose(HYBRID)
    # They work side by side, so their calls come in any order.
    (told,) = [p for p in team.prompts() if "cart calls stock" in p]
    assert "You are the topology specialist" in told
    assert not diagnosis.service_links([LOG])


def test_the_single_llm_gets_the_same_task(team):
    """The comparison is between one model and a team, not between two tasks."""
    team.diagnose(HYBRID)
    lines = diagnosis.evidence_lines(HYBRID)
    # pylint: disable-next=protected-access
    prompt, _ = self_consistency._build_single_llm_prompt(SCENARIO, "\n".join(lines))
    for text in (diagnosis.briefing(SCENARIO), diagnosis.answer_format()):
        assert text in prompt and text in team.main_calls[0]["prompt"]
    assert all(line in prompt for line in lines)


def test_specialists_use_the_temperature_of_the_run(team):
    """They always used 0.1, so repeated samples varied less than reported."""
    team.diagnose(HYBRID, temperature=0.8)
    calls = team.specialist_calls + team.main_calls
    assert {call["temperature"] for call in calls} == {0.8}


def test_every_fault_in_the_dataset_has_one_answer():
    """An answer that no fault maps to, or the reverse, could not be scored."""
    assert len(diagnosis.FAULT_KINDS) == 23
    assert set(diagnosis.FAULT_KINDS.values()) == set(diagnosis.FAULT_TYPES)


# --- failures stay visible ------------------------------------------------


def test_a_failed_specialist_stops_the_run(team):
    """The main agent used to be asked anyway, and its answer looked normal."""
    team.finding = ValueError("the model returned an empty answer")
    with pytest.raises(SelfConsistencyUnavailableError, match="empty answer") as error:
        team.diagnose(HYBRID)
    assert not team.main_calls
    assert error.value.retryable


def test_an_exhausted_quota_is_not_retried(team):
    """Repeating the call cannot help and may cost money."""
    team.finding = ValueError("429 Client Error: Too Many Requests")
    with pytest.raises(SelfConsistencyUnavailableError) as error:
        team.diagnose(HYBRID)
    assert not error.value.retryable


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"root_causes": None}, "'root_causes' is not a list"),
        ({"root_causes": []}, "'root_causes' is empty"),
        ({"root_causes": ["stock"]}, "without service and fault_type"),
        ({"root_causes": [{"service": "stock"}]}, "without service and fault_type"),
        ({"propagation": "stock to web"}, "'propagation' is not a list"),
    ],
)
def test_an_answer_of_the_wrong_form_is_a_failure(team, change, problem):
    """It is repeated, not repaired or filled in."""
    team.answer.update(change)
    with pytest.raises(SelfConsistencyUnavailableError, match=problem):
        team.diagnose(HYBRID)


def test_a_missing_field_or_failed_main_agent_is_a_failure(team):
    """There is no rule-based answer to take its place."""
    del team.answer["propagation"]
    with pytest.raises(SelfConsistencyUnavailableError, match="left out: propagation"):
        team.diagnose(HYBRID)
    team.answer = KeyError("choices")
    with pytest.raises(SelfConsistencyUnavailableError, match="main agent failed"):
        team.diagnose(HYBRID)


def test_unknown_names_are_kept_as_wrong_answers():
    """Naming a service that does not exist is the model's mistake to score."""
    answer = {
        "root_causes": [{"service": " database ", "fault_type": "gremlins"}],
        "propagation": [],
    }
    result = diagnosis.read_diagnosis(answer, SCENARIO["services"])
    assert result["root_causes"][0]["service"] == "database"
    assert result["unknown_names"] == ["database", "gremlins"]


@pytest.mark.parametrize("content", [None, "", "[]", '"text"', "not json"])
def test_empty_or_odd_replies_count_as_failed_calls(monkeypatch, content):
    """A model that runs out of room while thinking returns no text at all."""
    reply = types.SimpleNamespace(
        status_code=200,
        text="",
        raise_for_status=lambda: None,
        json=lambda: {"choices": [{"message": {"content": content}}]},
    )
    for module in (_load("investigation-engine"), _load("agent-orchestrator")):
        monkeypatch.setattr(module.requests, "post", lambda *_a, **_k: reply)
        settings = {"provider": "openai", "api_key": "test"}  # gitleaks:allow
        if hasattr(module, "ConsensusEngine"):
            settings = {"llm_settings": settings}
        with pytest.raises(ValueError):
            module.call_llm(prompt="x", **settings)
    if content != "[]":
        settings = {"provider": "openai", "api_key": "test"}  # gitleaks:allow
        assert not isinstance(gpcs.call_llm("x", llm_settings=settings), dict)


def test_the_single_llm_must_also_give_a_diagnosis(monkeypatch):
    """Both arms are scored in the same way."""
    replies = [{**ANSWER, "root_causes": []}, ANSWER]
    monkeypatch.setattr(
        self_consistency,
        "call_llm",
        lambda *_a, **_k: json.loads(json.dumps(replies.pop(0))),
    )
    monkeypatch.setattr(self_consistency, "RETRY_BACKOFF_SECONDS", 0)
    # pylint: disable-next=protected-access
    result = self_consistency._generate_one_llm_only_sample(SCENARIO, 0.8, {}, CALL)
    assert result["diagnosis"]["root_causes"] == ANSWER["root_causes"]
    assert not replies
