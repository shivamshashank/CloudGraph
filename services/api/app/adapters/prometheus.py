"""Adapter for ingesting metrics into Neo4j from Prometheus."""

import json

from app.adapters._common import get_arg, stable_id
from app.database.neo4j_client import neo4j_client


def ingest_prometheus_metric(*args, **kwargs):
    """
    Ingests a timeseries metric point and links it to its generating Pod in Neo4j.
    """

    pod_id = get_arg(args, kwargs, 0, "pod_id")
    pod_name = get_arg(args, kwargs, 1, "pod_name")
    metric_name = get_arg(args, kwargs, 2, "metric_name")
    value = get_arg(args, kwargs, 3, "value")
    timestamp = get_arg(args, kwargs, 4, "timestamp")
    labels = get_arg(args, kwargs, 5, "labels", {})

    query = """
    MERGE (p:Pod {id: $pod_id})
    ON CREATE SET p.name = $pod_name
    MERGE (m:Metric {id: $metric_id})
    SET m.name = $metric_name,
        m.value = $value,
        m.timestamp = $timestamp,
        m.labels = $labels
    MERGE (p)-[:GENERATES]->(m)
    RETURN m.id as metric_id
    """
    labels_json = json.dumps(labels or {}, sort_keys=True, separators=(",", ":"))
    metric_value = float(value) if value is not None else 0.0
    metric_timestamp = int(timestamp) if timestamp else 0
    # Identical retries update the same sample; different samples remain distinct.
    metric_id = stable_id(
        pod_id, metric_name, metric_timestamp, labels_json, metric_value
    )
    params = {
        "pod_id": pod_id,
        "pod_name": pod_name,
        "metric_id": metric_id,
        "metric_name": metric_name,
        "value": metric_value,
        "timestamp": metric_timestamp,
        "labels": labels_json,
    }
    return neo4j_client.execute_query(query, params)
