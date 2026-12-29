"""OTLP/HTTP JSON ingestion endpoints used by the bundled Collector."""

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from app.adapters.graph_constructor import build_service_dependency_map
from app.adapters.loki import ingest_loki_log
from app.adapters.prometheus import ingest_prometheus_metric
from app.adapters.tempo import ingest_tempo_trace
from app.dependencies import semantic_store

router = APIRouter()


def _attribute_map(attributes: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Convert OTLP KeyValue attributes to ordinary Python values."""
    result = {}
    for item in attributes or []:
        value = item.get("value", {})
        for key in (
            "stringValue",
            "boolValue",
            "intValue",
            "doubleValue",
            "bytesValue",
        ):
            if key in value:
                result[item.get("key", "")] = value[key]
                break
        else:
            if "arrayValue" in value:
                result[item.get("key", "")] = [
                    _attribute_map([{"key": "value", "value": member}])["value"]
                    for member in value["arrayValue"].get("values", [])
                ]
            elif "kvlistValue" in value:
                result[item.get("key", "")] = _attribute_map(
                    value["kvlistValue"].get("values", [])
                )
    return result


def _unix_seconds(value: Any) -> int:
    """Convert OTLP nanoseconds (decimal strings) to epoch seconds."""
    try:
        return int(value or 0) // 1_000_000_000
    except (TypeError, ValueError):
        return 0


def _resource_identity(attributes: dict[str, Any]) -> tuple[str, str, str, str]:
    namespace = str(attributes.get("k8s.namespace.name", "default"))
    pod_name = str(
        attributes.get("k8s.pod.name", attributes.get("pod.name", "unknown"))
    )
    service_name = str(attributes.get("service.name", pod_name))
    pod_id = str(attributes.get("k8s.pod.uid", f"{namespace}/{pod_name}"))
    return pod_id, pod_name, service_name, namespace


def _all_payloads(batch: dict[str, Any], resource_key: str, signal_key: str):
    for resource_group in batch.get(resource_key, []):
        resource = _attribute_map(resource_group.get("resource", {}).get("attributes"))
        pod_id, pod_name, service_name, namespace = _resource_identity(resource)
        for scope_group in resource_group.get(signal_key, []):
            scope = scope_group.get("scope", {})
            yield (
                resource,
                pod_id,
                pod_name,
                service_name,
                namespace,
                scope,
                scope_group,
            )


def _number(point: dict[str, Any], metric: str) -> int | float:
    value = point.get("asDouble", point.get("asInt", 0))
    try:
        return float(value) if "asDouble" in point else int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric point for metric {metric}") from exc


def _readings(metric: dict[str, Any]) -> tuple[list[tuple[str, float, dict]], int]:
    """(name, value, point) for each value to store, and how many points are left out.

    A histogram is stored as its count and its mean. Its buckets are not.
    """
    name = metric.get("name", "unknown")
    for kind in ("gauge", "sum"):
        if kind in metric:
            points = metric[kind].get("dataPoints", [])
            return [(name, _number(point, name), point) for point in points], 0
    for kind in ("histogram", "exponentialHistogram", "summary"):
        if kind in metric:
            readings: list[tuple[str, float, dict]] = []
            points = metric[kind].get("dataPoints", [])
            for point in points:
                count = int(point.get("count") or 0)
                readings.append((f"{name}_count", count, point))
                if count and "sum" in point:
                    mean = float(point["sum"]) / count
                    readings.append((f"{name}_mean", mean, point))
            return readings, 0
    others = [v for v in metric.values() if isinstance(v, dict) and "dataPoints" in v]
    return [], sum(len(other["dataPoints"]) for other in others)


async def _read_batch(request: Request) -> dict[str, Any]:
    if "json" not in request.headers.get("content-type", "").lower():
        raise HTTPException(
            status_code=415,
            detail="CloudGraph OTLP endpoints currently accept OTLP JSON encoding",
        )
    try:
        payload = await request.json()
    except ValueError as exc:
        raise HTTPException(
            status_code=400, detail="Invalid OTLP JSON payload"
        ) from exc
    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=400, detail="OTLP export request must be an object"
        )
    return payload


@router.post("/v1/metrics")
# The explicit OTLP mapping keeps each signal's field conversion auditable.
# pylint: disable=too-many-locals
async def ingest_otlp_metrics(request: Request):
    """Ingest OTLP points into Neo4j and the semantic index.

    Points of an unknown kind are reported back, as OTLP asks.
    """
    batch = await _read_batch(request)
    left_out = 0
    try:
        for (
            resource,
            pod_id,
            pod_name,
            _service,
            _namespace,
            _scope,
            group,
        ) in _all_payloads(batch, "resourceMetrics", "scopeMetrics"):
            for metric in group.get("metrics", []):
                readings, unknown = _readings(metric)
                left_out += unknown
                for name, value, point in readings:
                    labels = {**resource, **_attribute_map(point.get("attributes"))}
                    timestamp = _unix_seconds(
                        point.get("timeUnixNano") or point.get("startTimeUnixNano")
                    )
                    result = ingest_prometheus_metric(
                        pod_id,
                        pod_name,
                        name,
                        value,
                        timestamp,
                        labels,
                    )
                    if not result:
                        raise RuntimeError("Neo4j did not confirm metric persistence")
                    metric_id = result[0]["metric_id"]
                    semantic_store.index_document(
                        metric_id,
                        (
                            f"metric {name} for pod {pod_name} "
                            f"value {value} timestamp {timestamp}"
                        ),
                        {
                            "type": "metrics-summary",
                            "label": "Metric",
                            "name": name,
                            "pod_name": pod_name,
                            "timestamp": timestamp,
                        },
                    )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if left_out:
        return {
            "partialSuccess": {
                "rejectedDataPoints": str(left_out),
                "errorMessage": "only gauges, sums, histograms and summaries are kept",
            }
        }
    return {}


@router.post("/v1/logs")
# pylint: disable=too-many-locals
async def ingest_otlp_logs(request: Request):
    """Ingest OTLP log records into Neo4j and the semantic index."""
    batch = await _read_batch(request)
    try:
        for (
            _resource,
            pod_id,
            pod_name,
            _service,
            _namespace,
            _scope,
            group,
        ) in _all_payloads(batch, "resourceLogs", "scopeLogs"):
            for record in group.get("logRecords", []):
                body = record.get("body", {})
                message = (
                    body.get("stringValue", str(body))
                    if isinstance(body, dict)
                    else str(body)
                )
                level = record.get("severityText") or "INFO"
                timestamp = _unix_seconds(
                    record.get("timeUnixNano") or record.get("observedTimeUnixNano")
                )
                attributes = _attribute_map(record.get("attributes"))
                container_name = str(attributes.get("container.name", "unknown"))
                result = ingest_loki_log(
                    pod_id, pod_name, message, level, timestamp, container_name
                )
                if not result:
                    raise RuntimeError("Neo4j did not confirm log persistence")
                log_id = result[0]["log_id"]
                semantic_store.index_document(
                    log_id,
                    message,
                    {
                        "type": "log",
                        "label": "Log",
                        "name": pod_name,
                        "pod_name": pod_name,
                        "level": level.upper(),
                        "container_name": container_name,
                        "timestamp": timestamp,
                    },
                )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {}


@router.post("/v1/traces")
# pylint: disable=too-many-locals
async def ingest_otlp_traces(request: Request):
    """Ingest OTLP spans into Neo4j and the semantic index."""
    batch = await _read_batch(request)
    try:
        for (
            _resource,
            pod_id,
            pod_name,
            service_name,
            namespace,
            _scope,
            group,
        ) in _all_payloads(batch, "resourceSpans", "scopeSpans"):
            for span in group.get("spans", []):
                start_ns = int(span.get("startTimeUnixNano") or 0)
                end_ns = int(span.get("endTimeUnixNano") or start_ns)
                status_code = span.get("status", {}).get("code", 0)
                status = "error" if status_code == 2 else "success"
                trace_id = str(span.get("traceId", ""))
                span_id = str(span.get("spanId", ""))
                result = ingest_tempo_trace(
                    pod_id,
                    pod_name,
                    span_id,
                    trace_id,
                    span.get("parentSpanId", ""),
                    service_name,
                    max(0, end_ns - start_ns) / 1_000_000,
                    start_ns // 1_000_000_000,
                    status,
                    namespace,
                )
                if not result or not result[0].get("trace_span_id"):
                    raise RuntimeError("Neo4j did not confirm trace span persistence")
                span_key = result[0]["trace_span_id"]
                semantic_store.index_document(
                    span_key,
                    (
                        f"Trace span {span_id} from trace {trace_id} "
                        f"service {service_name} status {status}"
                    ),
                    {
                        "type": "trace",
                        "label": "Trace",
                        "name": service_name,
                        "pod_name": pod_name,
                        "timestamp": start_ns // 1_000_000_000,
                    },
                )
        build_service_dependency_map()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {}
