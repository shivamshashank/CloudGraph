"""Tests for turning OpenRCA 2.0 incidents into scenarios, and storing them.

The telemetry here is made up: users call web, web calls cart, cart calls stock.
Stock is the faulty service. During the fault its calls get no answer.
"""

import json

import pytest

from app.demo import datasets, seeding, system_seeding
from app.research import self_consistency
from app.research.claim_verifier import EvidenceIndex
from app.services.semantic_store import EvidenceUnavailableError
from scripts import build_openrca_scenarios as build

CASE = "shop1-stock-pod-failure-x7k2"
FAULT = 1_700_000_300
SECOND = 10**9


def _request(number, start, broken):
    """Spans of one user request, as rows of the traces file."""
    time = (start + number) * SECOND
    slow = 2 * SECOND if broken else SECOND // 10
    status = "Error" if broken else "Unset"

    def span(name, parent, service, operation, kind):
        return (
            time,
            f"{start}-{number}-{name}",
            f"{start}-{number}-{parent}" if parent else "",
            service,
            operation,
            kind,
            slow,
            status,
            500 if broken else 200,
        )

    rows = [
        span("a", "", "users", "GET http://web/cart", "Client"),
        span("b", "a", "web", "GET /cart", "Server"),
        span("c", "b", "web", "GET", "Client"),
        span("d", "c", "cart", "GET /items", "Server"),
        span("e", "d", "cart", "GET", "Client"),
    ]
    if not broken:
        rows.append(span("f", "e", "stock", "GET /stock", "Server"))
    return rows


def _window(start, broken=False):
    """Telemetry of one five-minute window."""
    traces = [row for n in range(0, 300, 10) for row in _request(n, start, broken)]
    metrics = [
        ((start + n) * SECOND, service, metric, value)
        for n in (0, 299)
        for service in ("users", "web", "cart", "stock", "idle")
        for metric, value in (
            ("k8s.pod.cpu.usage", 0.2),
            ("k8s.pod.memory.working_set", 1e8),
            ("k8s.container.ready", 0.0 if broken and service == "stock" else 1.0),
        )
    ]
    message = "[get][Lookup error: connection refused][id: 77]" if broken else "ok"
    logs = [
        ((start + 7) * SECOND, "cart", "ERROR" if broken else "INFO", message),
        ((start + 9) * SECOND, "cart", "INFO", f"[get][Name: {start} Ann]"),
        ((start + 9) * SECOND, "users", "INFO", "simulated user started"),
    ]
    return {"traces": traces, "metrics": metrics, "logs": logs}


@pytest.fixture(name="telemetry")
def _telemetry():
    return _window(FAULT - 300), _window(FAULT, broken=True)


@pytest.fixture(name="scenario")
def _scenario(telemetry):
    return build.build_scenario("orca-test", *telemetry)


def _texts(scenario, kind):
    return [item["text"] for item in scenario["evidence"] if item["kind"] == kind]


# --- the answer stays out -------------------------------------------------


def test_answer_files_are_never_needed_and_the_name_is_dropped(
    telemetry, tmp_path, monkeypatch
):
    """The incident's own name often contains the answer."""
    opened = []

    def _read(path, columns):
        opened.append(path.name)
        window, kind = path.stem.split("_")
        rows = telemetry[window == "abnormal"][kind]
        assert not rows or len(rows[0]) == len(columns)
        return rows

    # read_window binds its reader when defined, so replace the whole function.
    real = build.read_window
    monkeypatch.setattr(build, "read_window", lambda f, w: real(f, w, read=_read))
    (tmp_path / "scenarios").mkdir()
    identifier, problem = build.convert(tmp_path / CASE, tmp_path)

    assert problem is None
    assert sorted(opened) == sorted(
        f"{window}_{kind}.parquet"
        for window in ("normal", "abnormal")
        for kind in ("logs", "metrics", "traces")
    )
    text = (tmp_path / "scenarios" / f"{identifier}.json").read_text(encoding="utf-8")
    assert CASE not in text
    assert "pod-failure" not in text


def test_scenario_has_no_field_for_the_answer(scenario):
    """A new field must be a deliberate choice, checked for leaks first."""
    assert set(scenario) == {
        "id",
        "query",
        "target_service",
        "target_entity",
        "started_at",
        "investigated_at",
        "missing_logs",
        "services",
        "calls",
        "evidence",
        "observed_symptoms",
    }


def test_agents_are_told_the_symptom_service_not_the_cause(scenario):
    """Without retrieved evidence, nothing points at the faulty service."""
    assert scenario["target_entity"] == "web"
    assert "on web. Page 1: " in scenario["query"]
    # A page address often names the service behind the page.
    assert "cart" not in scenario["query"] and "/" not in scenario["query"]
    request = json.dumps(self_consistency.build_incident_request(scenario, None))
    services = ", ".join(scenario["services"])
    assert services in request and "stock" in services
    assert "stock" not in request.replace(services, "")


def test_every_service_is_described_by_the_same_rules(scenario):
    """Showing only the services that look unhealthy would hint at the cause."""
    for service in ("web", "cart", "stock", "idle"):
        assert any(f"metric {service}_cpu:" in t for t in _texts(scenario, "metric"))
    assert scenario["services"] == ["cart", "idle", "stock", "web"]


# --- the facts are right --------------------------------------------------


def test_unanswered_calls_go_to_the_service_that_usually_answers(scenario):
    """These calls have no span on the other side, but they matter most."""
    links = {(c["caller"], c["callee"]): c for c in scenario["calls"]}
    assert set(links) == {("web", "cart"), ("cart", "stock")}
    assert links["cart", "stock"]["requests_after"] == 30
    (call,) = [t for t in _texts(scenario, "call") if "cart -> stock" in t]
    assert "0.0% failing before, 100.0% after" in call


def test_every_line_says_how_much_it_changed(scenario):
    """One scale for all kinds, taken from the telemetry and never the answer."""
    size = {item["text"].split(":")[0]: item["change"] for item in scenario["evidence"]}
    assert size["metric idle_cpu"] == 0
    assert size["metric web_latency-90"] > 4  # 0.1 s became 2 s
    calls = [item for item in scenario["evidence"] if item["kind"] == "call"]
    assert [call["callee"] for call in calls] == ["stock", "cart"]
    assert all(call["change"] == build.MOST_CHANGE for call in calls)
    assert all(0 <= item["change"] <= 5 for item in scenario["evidence"])


def test_log_lines_keep_their_real_times_after_the_fault(scenario):
    """Older scenarios used lines from the start of the fault, evenly spaced."""
    logs = [item for item in scenario["evidence"] if item["kind"] == "log"]
    (error,) = [item for item in logs if "connection refused" in item["text"]]
    assert error["timestamp"] == FAULT + 7
    assert "(similar lines: 0 before, 1 after)" in error["text"]
    (greeting,) = [item for item in logs if "[Name:" in item["text"]]
    assert "(similar lines: 1 before, 1 after)" in greeting["text"]


def test_missing_logs_are_not_counted_as_zero(telemetry):
    """Some incidents have no logs from before the fault."""
    normal, abnormal = telemetry
    scenario = build.build_scenario("x", {**normal, "logs": []}, abnormal)
    assert scenario["missing_logs"] == ["before"]
    assert all("unknown before" in text for text in _texts(scenario, "log"))


def test_a_service_without_readings_is_reported(telemetry):
    """A gap in the readings must not look like a normal reading."""
    normal, abnormal = telemetry
    abnormal["metrics"] = [row for row in abnormal["metrics"] if row[1] != "idle"]
    texts = _texts(build.build_scenario("x", normal, abnormal), "metric")
    assert f"service idle: no CPU or memory readings after {FAULT}" in texts


def test_the_claim_checker_can_read_the_metric_lines(scenario):
    """Otherwise every claim about them would be "not enough evidence"."""
    index = EvidenceIndex()
    for text in _texts(scenario, "metric"):
        index.add_text(text, {})
    facts = {(fact.service, fact.metric): fact for fact in index.metrics}
    assert facts["web", "error"].before == 0 and facts["web", "error"].after == 1
    assert facts["web", "latency-90"].after == 2
    assert facts["stock", "workload"].after == 0


def test_credentials_are_removed_from_log_lines():
    """The logs carry login tokens."""
    token = "eyJhbGciOiJIUzI1.eyJzdWIiOiJhZG1p.c2lnbmF0dXJl"  # gitleaks:allow
    cleaned = build.clean(f"token={token} user=0f83c6f0-45aa-11f1-b370-00163e4c2a95")
    assert cleaned == "token=<TOKEN> user=<ID>"


def test_a_proxy_is_replaced_by_the_service_behind_it(telemetry):
    """OpenTelemetry Demo's proxy calls every request "ingress"."""
    for window in telemetry:
        window["traces"] = [
            (*row[:3], "proxy", "ingress", *row[5:]) if row[3] == "users" else row
            for row in window["traces"]
        ]
        # The renamed span now handles requests instead of sending them.
        window["traces"] = [
            (*row[:5], "Server", *row[6:]) if row[3] == "proxy" else row
            for row in window["traces"]
        ]
    assert build.build_scenario("x", *telemetry)["target_service"] == "web"


def test_incidents_that_cannot_be_used_say_why(telemetry):
    """They are left out by name, not turned into an empty scenario."""
    normal, abnormal = telemetry
    with pytest.raises(build.UnusableIncident, match="notice nothing"):
        build.build_scenario("x", normal, _window(FAULT))
    with pytest.raises(build.UnusableIncident, match="no metrics during"):
        build.build_scenario("x", normal, {**abnormal, "metrics": []})


# --- storage --------------------------------------------------------------


@pytest.fixture(name="stored")
def _stored(monkeypatch):
    """Record what would be written to Neo4j and Qdrant."""
    queries, documents = [], []
    monkeypatch.setattr(
        system_seeding.neo4j_client,
        "execute_query",
        lambda query, params=None: queries.append((query, params)) or [],
    )
    monkeypatch.setattr(
        system_seeding.semantic_store,
        "index_document",
        lambda **document: documents.append(document),
    )
    monkeypatch.setattr(system_seeding.semantic_store, "persist", lambda: None)
    return queries, documents


def test_graph_and_vector_store_hold_the_same_evidence(scenario, stored):
    """Retrieval methods may differ only in what they pick from it."""
    queries, documents = stored
    seeding.seed_scenario_data(scenario)
    in_graph = {
        item["id"]: item["text"]
        for _, params in queries
        for item in params.get("items", [])
    }
    in_vectors = {document["doc_id"]: document["text"] for document in documents}
    assert in_graph == in_vectors
    assert sorted(in_graph.values()) == sorted(scenario["observed_symptoms"])
    assert all(params["scenario_id"] == "orca-test" for _, params in queries)


def test_real_calls_are_stored_as_links(scenario, stored):
    """The older scenarios had one service and no links to follow."""
    queries, _ = stored
    seeding.seed_scenario_data(scenario)
    (calls,) = [params["calls"] for query, params in queries if ":CALLS]" in query]
    assert {(c["caller"], c["callee"]) for c in calls} == {
        ("web", "cart"),
        ("cart", "stock"),
    }


def test_a_storage_failure_stops_an_evaluation(scenario, stored, monkeypatch):
    """Missing evidence must never look like a normal run."""

    def _down(*_args):
        raise ConnectionError("down")

    monkeypatch.setattr(system_seeding.neo4j_client, "execute_query", _down)
    monkeypatch.setattr(system_seeding.semantic_store, "strict", True)
    with pytest.raises(EvidenceUnavailableError, match="could not seed the graph"):
        seeding.seed_scenario_data(scenario)
    assert not stored[1]


def test_incidents_are_dated_to_the_end_of_the_fault(scenario):
    """Otherwise all evidence from after the fault would count as new."""
    assert datasets.scenario_incident_time(scenario) == FAULT + 299
