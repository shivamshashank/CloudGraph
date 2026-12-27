"""Contract tests for the OTLP/HTTP JSON endpoints used by the Helm Collector."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import otlp
from app.dependencies import semantic_store
from app.adapters import loki, prometheus, tempo
from app.database.neo4j_client import neo4j_client

client = TestClient(app)


@pytest.fixture(name="linked", autouse=True)
def _linked(monkeypatch):
    """Service links are built after spans arrive. No database is needed here."""
    calls = []
    monkeypatch.setattr(otlp, "build_service_dependency_map", lambda: calls.append(1))
    return calls


def test_otlp_metric_points_reach_graph_adapter_and_semantic_index(monkeypatch):
    """OTLP metric points map into the Neo4j and Qdrant adapter path."""
    adapter_calls = []
    index_calls = []
    monkeypatch.setattr(
        otlp,
        "ingest_prometheus_metric",
        lambda *args: adapter_calls.append(args) or [{"metric_id": "metric-1"}],
    )
    monkeypatch.setattr(
        semantic_store,
        "index_document",
        lambda *args: index_calls.append(args),
    )
    payload = {
        "resourceMetrics": [
            {
                "resource": {
                    "attributes": [
                        {"key": "service.name", "value": {"stringValue": "checkout"}},
                        {"key": "k8s.pod.name", "value": {"stringValue": "checkout-0"}},
                        {"key": "k8s.namespace.name", "value": {"stringValue": "shop"}},
                    ]
                },
                "scopeMetrics": [
                    {
                        "metrics": [
                            {
                                "name": "http.server.errors",
                                "sum": {
                                    "dataPoints": [
                                        {
                                            "timeUnixNano": "1797156672000000000",
                                            "asInt": "3",
                                            "attributes": [],
                                        }
                                    ]
                                },
                            }
                        ]
                    }
                ],
            }
        ]
    }

    response = client.post("/v1/metrics", json=payload)

    assert response.status_code == 200
    assert adapter_calls[0][0:4] == (
        "shop/checkout-0",
        "checkout-0",
        "http.server.errors",
        3,
    )
    assert adapter_calls[0][4] == 1797156672
    assert index_calls[0][0] == "metric-1"


def test_otlp_log_records_reach_graph_adapter_and_semantic_index(monkeypatch):
    """OTLP log records map into the Neo4j and Qdrant adapter path."""
    adapter_calls = []
    index_calls = []
    monkeypatch.setattr(
        otlp,
        "ingest_loki_log",
        lambda *args: adapter_calls.append(args) or [{"log_id": "log-1"}],
    )
    monkeypatch.setattr(
        semantic_store,
        "index_document",
        lambda *args: index_calls.append(args),
    )
    payload = {
        "resourceLogs": [
            {
                "resource": {
                    "attributes": [
                        {"key": "k8s.pod.uid", "value": {"stringValue": "uid-1"}},
                        {"key": "k8s.pod.name", "value": {"stringValue": "checkout-0"}},
                    ]
                },
                "scopeLogs": [
                    {
                        "logRecords": [
                            {
                                "timeUnixNano": "1797156672000000000",
                                "severityText": "ERROR",
                                "body": {"stringValue": "charge rejected"},
                            }
                        ]
                    }
                ],
            }
        ]
    }

    response = client.post("/v1/logs", json=payload)

    assert response.status_code == 200
    assert adapter_calls[0] == (
        "uid-1",
        "checkout-0",
        "charge rejected",
        "ERROR",
        1797156672,
        "unknown",
    )
    assert index_calls[0][0:2] == ("log-1", "charge rejected")


def test_otlp_trace_spans_reach_graph_adapter_and_semantic_index(monkeypatch):
    """OTLP spans retain trace identity and map into the graph/vector path."""
    adapter_calls = []
    index_calls = []
    monkeypatch.setattr(
        otlp,
        "ingest_tempo_trace",
        lambda *args: adapter_calls.append(args)
        or [{"trace_id": "trace-1", "trace_span_id": "trace-1:span-1"}],
    )
    monkeypatch.setattr(
        semantic_store,
        "index_document",
        lambda *args: index_calls.append(args),
    )
    payload = {
        "resourceSpans": [
            {
                "resource": {
                    "attributes": [
                        {"key": "service.name", "value": {"stringValue": "checkout"}},
                        {"key": "k8s.pod.name", "value": {"stringValue": "checkout-0"}},
                    ]
                },
                "scopeSpans": [
                    {
                        "spans": [
                            {
                                "traceId": "trace-1",
                                "spanId": "span-1",
                                "parentSpanId": "",
                                "startTimeUnixNano": "1797156672000000000",
                                "endTimeUnixNano": "1797156672005000000",
                                "status": {"code": 2},
                            }
                        ]
                    }
                ],
            }
        ]
    }

    response = client.post("/v1/traces", json=payload)

    assert response.status_code == 200
    assert adapter_calls[0][2:9] == (
        "span-1",
        "trace-1",
        "",
        "checkout",
        5.0,
        1797156672,
        "error",
    )
    assert index_calls[0][0] == "trace-1:span-1"


def test_histograms_are_kept_and_unknown_kinds_are_reported(monkeypatch):
    """They were dropped, and the sender was told that all went well."""
    stored = []
    monkeypatch.setattr(
        otlp,
        "ingest_prometheus_metric",
        lambda *args: stored.append(args[2:5]) or [{"metric_id": "metric-1"}],
    )
    monkeypatch.setattr(semantic_store, "index_document", lambda *_args: None)
    point = {"timeUnixNano": "1797156672000000000", "count": "4", "sum": 2.0}
    metrics = [
        {"name": "latency", "histogram": {"dataPoints": [point]}},
        {"name": "empty", "summary": {"dataPoints": [{**point, "count": 0}]}},
    ]
    body = {"resourceMetrics": [{"scopeMetrics": [{"metrics": metrics}]}]}
    assert client.post("/v1/metrics", json=body).json() == {}
    assert stored == [
        ("latency_count", 4, 1797156672),
        ("latency_mean", 0.5, 1797156672),
        ("empty_count", 0, 1797156672),
    ]
    metrics.append({"name": "new", "somethingNew": {"dataPoints": [{}, {}]}})
    answer = client.post("/v1/metrics", json=body).json()
    assert answer["partialSuccess"]["rejectedDataPoints"] == "2"


def test_otlp_rejects_non_json_encoding():
    """Reject unsupported protobuf bodies instead of silently dropping them."""
    response = client.post("/v1/traces", content=b"binary")

    assert response.status_code == 415


def test_graph_adapters_use_retry_stable_ids_and_trace_roots_return_rows(monkeypatch):
    """Retries deduplicate samples, and root spans still return a result row."""
    writes = []

    def capture(query, params):
        writes.append((query, params))
        if "Metric" in query:
            return [{"metric_id": params["metric_id"]}]
        if "TraceSpan" in query:
            return [
                {"trace_id": params["trace_id"], "trace_span_id": params["span_key"]}
            ]
        return [{"log_id": params["log_uuid"]}]

    monkeypatch.setattr(neo4j_client, "execute_query", capture)
    metric_1 = prometheus.ingest_prometheus_metric(
        "pod-1", "checkout-0", "requests", 2, 100, {"route": "/charge"}
    )
    metric_2 = prometheus.ingest_prometheus_metric(
        "pod-1", "checkout-0", "requests", 2, 100, {"route": "/charge"}
    )
    log_1 = loki.ingest_loki_log("pod-1", "checkout-0", "failed", "ERROR", 100, "app")
    log_2 = loki.ingest_loki_log("pod-1", "checkout-0", "failed", "ERROR", 100, "app")
    root_span = tempo.ingest_tempo_trace(
        "pod-1", "checkout-0", "span-1", "trace-1", "", "checkout", 1.0, 100, "ok"
    )

    assert metric_1[0]["metric_id"] == metric_2[0]["metric_id"]
    assert log_1[0]["log_id"] == log_2[0]["log_id"]
    assert root_span[0]["trace_span_id"] == "trace-1:span-1"
    trace_query = writes[-1][0]
    assert "FOREACH (_ IN CASE" in trace_query
    assert "WITH ts\n    WHERE" not in trace_query
