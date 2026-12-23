"""Regression tests for defects that made the published evaluation unreliable.

Each test names the behaviour that must not come back: evidence leaking between
scenarios, a "no context" condition that had context, invented facts, and
failures that were reported as ordinary results.
"""

import importlib.util
import json
import threading
import types
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest
import requests
from fastapi import HTTPException

from app.demo import seeding
from app.demo.datasets import load_scenarios
from app.research import evaluation, gpcs, self_consistency
from app.research.gpcs import ClaimScoringError, GraphProvenanceClaimScorer
from app.routers import benchmark
from app.schemas import GraphRAGSearchPayload
from app.services import graphrag_search as search_module
from app.services.embeddings import EmbeddingUnavailable
from app.services.semantic_store import EvidenceUnavailableError, SemanticVectorStore

SCENARIO = load_scenarios()[0]
SERVICES = Path(__file__).resolve().parents[2]


def _load_service(folder: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(
        folder.replace("-", "_") + "_validity", SERVICES / folder / "main.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(name="engine")
def _engine(monkeypatch):
    module = _load_service("investigation-engine")

    def _no_database(*_args, **_kwargs):
        raise AssertionError("the agents must not read the database here")

    monkeypatch.setattr(module.neo4j_client, "execute_query", _no_database)
    return module


# --- evidence store -------------------------------------------------------


def _strict_store(tmp_path, embed=lambda _text: [1.0, 0.0], **client):
    store = SemanticVectorStore(
        storage_path=str(tmp_path / "store.json"),
        embedder=types.SimpleNamespace(embed=embed),
        vector_client=types.SimpleNamespace(**client),
    )
    store.strict = True
    return store


def test_strict_store_raises_when_search_fails(tmp_path):
    """A failed search must not be answered from the local file."""

    def _fail(*_args, **_kwargs):
        raise ConnectionError("404 Not Found")

    store = _strict_store(tmp_path, search=_fail)
    store.documents = [{"id": "a", "text": "x", "embedding": [1.0, 0.0]}]
    with pytest.raises(EvidenceUnavailableError, match="vector search failed"):
        store.search("x")


def test_strict_store_raises_when_a_vector_is_not_stored(tmp_path):
    """The client reports a failed write by returning False."""
    store = _strict_store(tmp_path, upsert=lambda *_a, **_k: False)
    with pytest.raises(EvidenceUnavailableError, match="could not store"):
        store.index_document("a", "some text", {"label": "Log"})


def test_strict_store_raises_when_the_model_is_missing(tmp_path):
    """Hashed vectors must not stand in for the embedding model."""

    def _missing(_text):
        raise EmbeddingUnavailable("no model")

    with pytest.raises(EvidenceUnavailableError, match="embedding model"):
        _strict_store(tmp_path, embed=_missing).search("x")


def test_evaluation_store_restores_the_live_settings(monkeypatch):
    """A run must not leave the application on the evaluation collection."""
    store = seeding.semantic_store
    monkeypatch.setattr(seeding, "_require_graph", lambda: None)
    monkeypatch.setattr(seeding, "purge_semantic_store", lambda: 0)
    monkeypatch.setattr(seeding.qdrant_client, "ensure_collections", lambda: True)
    before = (store.collection_name, store.strict, store.storage_path, store.documents)

    with pytest.raises(ValueError), seeding.evaluation_store():
        assert store.collection_name == seeding.qdrant_client.eval_collection_name
        assert store.strict and not store.documents
        raise ValueError("run failed")

    after = (store.collection_name, store.strict, store.storage_path, store.documents)
    assert after == before


def test_isolation_check_reads_the_collection_in_use(monkeypatch):
    """It used to inspect an empty collection and always pass."""
    checked = []

    def _scroll(collection_name, **_kwargs):
        checked.append(collection_name)
        return [{"id": "foreign"}], None

    monkeypatch.setattr(seeding.semantic_store, "collection_name", "in_use")
    monkeypatch.setattr(seeding.qdrant_client, "connect", lambda: True)
    monkeypatch.setattr(
        seeding.qdrant_client, "client", types.SimpleNamespace(scroll=_scroll)
    )
    with pytest.raises(seeding.SemanticStoreNotIsolatedError):
        seeding.assert_semantic_store_isolated("rcaeval-03")
    assert checked == ["in_use"]


def test_isolation_check_fails_when_it_cannot_check(monkeypatch):
    """Not being able to look is not a pass."""
    monkeypatch.setattr(seeding.qdrant_client, "connect", lambda: False)
    with pytest.raises(seeding.SemanticStoreNotIsolatedError, match="unavailable"):
        seeding.assert_semantic_store_isolated("rcaeval-03")


# --- scenario scoping -----------------------------------------------------


def test_graphrag_search_is_scoped_to_the_scenario(monkeypatch):
    """Every graph read behind GPCS's search must carry the scenario id."""
    calls = []

    def _query(query, params=None):
        calls.append((query, params))
        if "split(toLower($query)" in query:
            return [{"labels": ["Service"], "name": "carts", "id": "1"}]
        return []

    monkeypatch.setattr(search_module.neo4j_client, "execute_query", _query)
    monkeypatch.setattr(search_module.semantic_store, "search", lambda *_a, **_k: [])
    search_module.graphrag_search(
        GraphRAGSearchPayload(query="carts", scenario_id="rcaeval-03")
    )
    assert len(calls) == 2
    for query, params in calls:
        assert "scenario_id = $scenario_id" in query
        assert params["scenario_id"] == "rcaeval-03"


def test_gpcs_graph_lookup_is_scoped_to_the_scenario(monkeypatch):
    """GPCS's own traversal must not match another incident's nodes."""
    seen = []
    monkeypatch.setattr(
        gpcs.graph_traversal_retriever,
        "retrieve",
        lambda _entity, **kwargs: seen.append(kwargs["scenario_id"]) or [],
    )
    scorer = GraphProvenanceClaimScorer(scenario_id="rcaeval-03")
    scorer.score_claims(
        {},
        lambda *_a, **_k: {"results": []},
        claims=[{"id": "1", "text": "ts-order-service failed", "type": "state"}],
    )
    assert seen == ["rcaeval-03"]


# --- context conditions ---------------------------------------------------


def test_no_context_request_carries_no_evidence():
    """The floor condition gets a service name and nothing else."""
    request = self_consistency.build_incident_request(SCENARIO, None)
    text = json.dumps(request)
    assert not any(symptom in text for symptom in SCENARIO["observed_symptoms"])
    assert request["direct_telemetry"] is False
    assert request["pod_status"] == "Unknown"
    assert not request["retrieval_context"]["results"]


def test_prompts_do_not_reveal_the_benchmark():
    """Internal ids and flags must not reach a model."""
    evidence = [
        {
            "id": "log-rcaeval-03-1",
            "text": "cpu rose",
            "metadata": {"is_benchmark": True, "scenario_id": "rcaeval-03", "label": 1},
            "path": [{"name": "log-rcaeval-03-1", "labels": ["Log"]}],
        }
    ]
    text = json.dumps(self_consistency.build_incident_request(SCENARIO, evidence))
    assert "cpu rose" in text
    assert "rcaeval" not in text and "is_benchmark" not in text


def test_agents_without_evidence_report_no_data(engine, monkeypatch):
    """No evidence means no LLM call, no database read and no confidence."""

    def _no_llm(*_args, **_kwargs):
        raise AssertionError("nothing to analyse, so no LLM call is expected")

    monkeypatch.setattr(engine, "call_llm", _no_llm)
    request = self_consistency.build_incident_request(SCENARIO, None)
    agents = engine.InvestigationHandler._analyze(  # pylint: disable=protected-access
        request
    )["agents"]
    assert [a["source"] for a in agents] == ["no_data"] * 5
    assert [a["confidence"] for a in agents] == [0.0] * 5


def test_retrieved_evidence_reaches_the_agents(engine, monkeypatch):
    """With no direct telemetry, retrieval is what the agents reason from."""
    prompts = []

    def _llm(prompt, **_kwargs):
        prompts.append(prompt)
        return {"finding": "f", "confidence": 0.5}

    monkeypatch.setattr(engine, "call_llm", _llm)
    request = self_consistency.build_incident_request(SCENARIO, [{"text": "cpu rose"}])
    engine.InvestigationHandler._analyze(request)  # pylint: disable=protected-access
    assert len(prompts) == 4  # security needs credential-related evidence
    assert all("cpu rose" in prompt for prompt in prompts)


@pytest.mark.parametrize(
    ("log", "expected"),
    [
        ("metric ts-auth-service_cpu: mean 1", "rules"),
        ("mongo: auth failed for user root", "llm"),
        ("Unauthorized request", "llm"),
    ],
)
def test_security_agent_ignores_service_names(engine, monkeypatch, log, expected):
    """ts-auth-service in a log line is not a credential problem."""
    monkeypatch.setattr(
        engine, "call_llm", lambda **_k: {"finding": "f", "confidence": 0.5}
    )
    assert engine.run_security_agent("p", [log])["source"] == expected


# --- invented facts -------------------------------------------------------


def test_seeding_writes_only_facts_from_the_dataset(monkeypatch):
    """No status, log level, commit, host node or deployment is recorded."""
    queries, documents = [], []
    monkeypatch.setattr(seeding.neo4j_client, "driver", object())
    monkeypatch.setattr(
        seeding.neo4j_client,
        "execute_query",
        lambda query, _params=None: queries.append(query) or [],
    )
    monkeypatch.setattr(
        seeding.semantic_store,
        "index_document",
        lambda **kwargs: documents.append(kwargs["text"]),
    )
    seeding.seed_scenario_data(SCENARIO)
    text = " ".join(queries)
    for invented in ("Failed", "Degraded", "Ready", "ERROR", "Commit", "Deployment"):
        assert invented not in text
    assert documents == SCENARIO["observed_symptoms"]


def test_raw_context_does_not_invent_a_status(monkeypatch):
    """Nodes without a status used to be reported as "Active"."""
    node = {"labels": ["Pod"], "name": "carts", "properties": {"name": "carts"}}
    monkeypatch.setattr(evaluation.neo4j_client, "driver", object())
    monkeypatch.setattr(evaluation.neo4j_client, "execute_query", lambda *_a: [node])
    monkeypatch.setattr(evaluation.semantic_store, "search", lambda *_a, **_k: [])
    assert "Active" not in json.dumps(evaluation.run_raw_context_search("carts"))


# --- failures reported as failures ----------------------------------------


def _failing_search(*_args, **_kwargs):
    raise HTTPException(status_code=500, detail="database down")


def test_gpcs_reports_failed_lookups():
    """A failed search is recorded, and stops an evaluation run."""
    claims = [{"id": "1", "text": "the moon is cheese", "type": "state"}]
    result = GraphProvenanceClaimScorer().score_claims({}, _failing_search, claims)
    assert result["errors"]
    with pytest.raises(ClaimScoringError):
        GraphProvenanceClaimScorer(strict=True).score_claims(
            {}, _failing_search, claims
        )


def test_gpcs_rejects_a_search_function_that_cannot_be_called():
    """The published runs passed a module here and scored without any search."""
    with pytest.raises(TypeError, match="not callable"):
        GraphProvenanceClaimScorer().score_claims(
            {}, search_module, [{"id": "1", "text": "x", "type": "state"}]
        )


def test_failed_claim_extraction_excludes_the_run(monkeypatch):
    """Sentence splitting must not stand in for the LLM extractor."""
    monkeypatch.setattr(gpcs, "call_llm", lambda *_a, **_k: None)
    monkeypatch.setattr(self_consistency, "RETRY_BACKOFF_SECONDS", 0)
    monkeypatch.setattr(self_consistency, "INTER_SAMPLE_DELAY_SECONDS", 0)
    sample = {"summary": "The pod used far too much memory today."}
    monkeypatch.setattr(
        self_consistency, "_generate_one_sample", lambda *_a, **_k: sample
    )
    with pytest.raises(
        self_consistency.SelfConsistencyUnavailableError, match="extraction failed"
    ):
        self_consistency.generate_and_score(SCENARIO, n_samples=2)


def test_specialist_llm_failure_is_flagged(engine, monkeypatch):
    """A rule-based answer after a failed call must be recognisable."""

    def _fail(**_kwargs):
        raise requests.RequestException("down")

    monkeypatch.setattr(engine, "call_llm", _fail)
    agent = engine.run_log_agent("p", ["disk is full"])
    assert agent["source"] == "rules"
    assert self_consistency.failed_specialists({"agents": [agent]}) == ["logs"]


def test_benchmark_page_stops_when_storage_is_down(monkeypatch):
    """The page must not score a run whose evidence could not be stored."""

    def _unavailable():
        raise EvidenceUnavailableError("Qdrant is unavailable")

    monkeypatch.setattr(benchmark, "evaluation_store", _unavailable)
    monkeypatch.setattr(benchmark, "teardown_benchmark_data", lambda: None)
    monkeypatch.setattr(benchmark.neo4j_client, "execute_query", lambda *_a: [])
    with pytest.raises(HTTPException) as error:
        benchmark.run_benchmark()
    assert error.value.status_code == 503


def _post(server, path, body):
    request = urllib.request.Request(
        f"http://127.0.0.1:{server.server_address[1]}{path}", data=body
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as reply:
            return reply.status, json.loads(reply.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_engine_crash_is_reported_by_both_services(engine, monkeypatch):
    """An engine error used to come back as a normal "llm" diagnosis."""
    orchestrator = _load_service("agent-orchestrator")

    def _no_llm(*_args, **_kwargs):
        raise AssertionError("no consensus call without specialist findings")

    monkeypatch.setattr(orchestrator, "call_llm", _no_llm)
    engine_server = _serve(engine.InvestigationHandler)
    orch_server = _serve(orchestrator.OrchestratorHandler)
    monkeypatch.setattr(
        orchestrator,
        "INVESTIGATION_ENGINE_URL",
        f"http://127.0.0.1:{engine_server.server_address[1]}",
    )
    monkeypatch.setattr(engine, "call_llm", lambda **_k: None)
    body = json.dumps(
        {"pod_name": "p", "error_logs": [123], "direct_telemetry": False}
    ).encode()
    try:
        status, reply = _post(engine_server, "/analyze", body)
        assert status == 500 and "TypeError" in reply["error"]
        status, reply = _post(orch_server, "/orchestrate", body)
        assert status == 502 and "consensus" not in reply
        status, _ = _post(orch_server, "/orchestrate", b"{not json")
        assert status == 400
    finally:
        engine_server.shutdown()
        orch_server.shutdown()
