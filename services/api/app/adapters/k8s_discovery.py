"""Adapter for discovering Kubernetes cluster topology and syncing it with Neo4j."""

import logging
import hashlib
from datetime import datetime
import time

from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException
from kubernetes.client.exceptions import ApiException

from app.adapters.graph_constructor import (
    build_service_dependency_map,
    run_entity_linking,
)
from app.dependencies import semantic_store
from app.database.neo4j_client import neo4j_client

logger = logging.getLogger(__name__)

# Specific exception tuple covering expected API/config/system issues
K8S_ERRORS = (
    ConfigException,
    ApiException,
    OSError,
    ConnectionError,
    RuntimeError,
    KeyError,
    AttributeError,
    TypeError,
    ValueError,
)


def get_k8s_client():
    """Loads Kubernetes config and returns clients for CoreV1 and AppsV1 APIs."""
    try:
        config.load_incluster_config()
        logger.info("Loaded in-cluster Kubernetes config")
    except K8S_ERRORS as e:
        logger.warning("Failed to load in-cluster config: %s", e)
        try:
            config.load_kube_config()
            logger.info("Loaded local kubeconfig")
        except K8S_ERRORS as ex:
            logger.warning("Could not load Kubernetes configuration: %s", ex)
            return None
    return client.CoreV1Api(), client.AppsV1Api()


def _discover_nodes(v1) -> list:
    nodes_discovered = []
    try:
        node_list = v1.list_node()
        for node in node_list.items:
            node_name = node.metadata.name
            status = (
                "Ready"
                if any(
                    c.type == "Ready" and c.status == "True"
                    for c in node.status.conditions
                )
                else "NotReady"
            )

            query = """
            MERGE (n:Node {name: $name})
            SET n.status = $status,
                n.cpu = $cpu,
                n.memory = $memory
            RETURN n.name as name
            """
            neo4j_client.execute_query(
                query,
                {
                    "name": node_name,
                    "status": status,
                    "cpu": (
                        node.status.allocatable.get("cpu", "unknown")
                        if node.status.allocatable
                        else "unknown"
                    ),
                    "memory": (
                        node.status.allocatable.get("memory", "unknown")
                        if node.status.allocatable
                        else "unknown"
                    ),
                },
            )
            nodes_discovered.append(node_name)
    except K8S_ERRORS as e:
        logger.error("Error discovering nodes: %s", e)
    return nodes_discovered


def _discover_deployments(apps_v1, namespace) -> list:
    deployments_discovered = []
    try:
        if namespace:
            deploy_list = apps_v1.list_namespaced_deployment(namespace)
        else:
            deploy_list = apps_v1.list_deployment_for_all_namespaces()

        for deploy in deploy_list.items:
            deploy_name = deploy.metadata.name
            ns = deploy.metadata.namespace
            status = (
                "Available"
                if any(
                    c.type == "Available" and c.status == "True"
                    for c in deploy.status.conditions
                )
                else "Progressing"
            )

            query = """
            MERGE (d:Deployment {name: $name})
            SET d.namespace = $namespace,
                d.status = $status,
                d.replicas = $replicas
            RETURN d.name as name
            """
            neo4j_client.execute_query(
                query,
                {
                    "name": deploy_name,
                    "namespace": ns,
                    "status": status,
                    "replicas": deploy.spec.replicas if deploy.spec else 1,
                },
            )
            deployments_discovered.append(deploy_name)
    except K8S_ERRORS as e:
        logger.error("Error discovering deployments: %s", e)
    return deployments_discovered


def _discover_services(v1, namespace) -> list:
    services_discovered = []
    try:
        if namespace:
            service_list = v1.list_namespaced_service(namespace)
        else:
            service_list = v1.list_service_for_all_namespaces()

        for svc in service_list.items:
            svc_name = svc.metadata.name
            ns = svc.metadata.namespace
            cluster_ip = svc.spec.cluster_ip if svc.spec else "unknown"
            svc_type = svc.spec.type if svc.spec else "ClusterIP"

            query = """
            MERGE (s:Service {name: $name})
            SET s.namespace = $namespace,
                s.type = $type,
                s.cluster_ip = $cluster_ip
            RETURN s.name as name
            """
            neo4j_client.execute_query(
                query,
                {
                    "name": svc_name,
                    "namespace": ns,
                    "type": svc_type,
                    "cluster_ip": cluster_ip,
                },
            )
            services_discovered.append(svc_name)
    except K8S_ERRORS as e:
        logger.error("Error discovering services: %s", e)
    return services_discovered


def _parse_pod_log_line(line: str) -> tuple[str, str, int]:
    """Extract message, severity, and source timestamp from one kube log line."""
    line_str = line.strip()
    timestamp = int(time.time())
    message = line_str
    timestamp_text, separator, remainder = line_str.partition(" ")
    if separator:
        try:
            timestamp = int(
                datetime.fromisoformat(
                    timestamp_text.replace("Z", "+00:00")
                ).timestamp()
            )
            message = remainder
        except ValueError:
            pass

    message_lower = message.lower()
    if any(word in message_lower for word in ("error", "fail", "exception")):
        level = "ERROR"
    elif "warn" in message_lower:
        level = "WARN"
    else:
        level = "INFO"
    return message, level, timestamp


def _store_pod_log(pod_uid: str, pod_name: str, container_name: str, line: str):
    """Idempotently persist a Kubernetes log line and index it for retrieval."""
    message, level, timestamp = _parse_pod_log_line(line)
    log_id = hashlib.sha256(
        f"{pod_uid}\0{container_name}\0{line.strip()}".encode()
    ).hexdigest()
    query = """
    MERGE (p:Pod {id: $pod_uid})
    MERGE (l:Log {id: $log_id})
    SET l.message = $message,
        l.level = $level,
        l.timestamp = $timestamp,
        l.containerName = $container_name
    MERGE (p)-[:GENERATES]->(l)
    RETURN l.id as log_id
    """
    written = neo4j_client.execute_query(
        query,
        {
            "pod_uid": pod_uid,
            "log_id": log_id,
            "message": message,
            "level": level,
            "timestamp": timestamp,
            "container_name": container_name,
        },
    )
    if written:
        semantic_store.index_document(
            written[0]["log_id"],
            message,
            {
                "type": "log",
                "label": "Log",
                "name": pod_name,
                "pod_name": pod_name,
                "level": level,
                "container_name": container_name,
                "timestamp": timestamp,
            },
        )


def _ingest_pod_logs(v1, pod, ns, status):
    pod_name = pod.metadata.name
    try:
        if pod.spec and pod.spec.containers and status == "Running":
            container_name = pod.spec.containers[0].name
            logs = v1.read_namespaced_pod_log(
                name=pod_name,
                namespace=ns,
                container=container_name,
                tail_lines=30,
                timestamps=True,
            )
            for line in logs.splitlines():
                if line.strip():
                    _store_pod_log(pod.metadata.uid, pod_name, container_name, line)
    except K8S_ERRORS as log_ex:
        # A 403 means the ServiceAccount lacks pods/log, which silently empties
        # the log corpus. Invisible at debug for months, so it is warned.
        if getattr(log_ex, "status", None) == 403:
            logger.warning(
                "Not permitted to read logs for pod %s: %s. The ServiceAccount "
                "needs the 'pods/log' subresource; no log evidence will be "
                "ingested until it is granted.",
                pod_name,
                log_ex.reason if hasattr(log_ex, "reason") else log_ex,
            )
        else:
            logger.debug("Could not read logs for pod %s: %s", pod_name, log_ex)


def _get_pod_env_vars(pod) -> list:
    """Helper to extract environment variables from pod containers spec."""
    env_vars = []
    if pod.spec and pod.spec.containers:
        for container in pod.spec.containers:
            if container.env:
                for env in container.env:
                    if env.name and env.value:
                        env_vars.append(f"{env.name}={env.value}")
    return env_vars


# Normal start-up waits. Anything else (ImagePullBackOff, CrashLoopBackOff, ...)
# is a real fault worth surfacing.
_BENIGN_WAITING_REASONS = frozenset(
    {
        "ContainerCreating",
        "PodInitializing",
    }
)


def _is_container_fault(state) -> str | None:
    """Return a failure reason for this container state, or None if healthy.

    A container that terminated with exit code 0 succeeded. That is the normal
    end state for every init container, and for the main container of a Job or
    a Completed pod — it is not a fault and must not be reported as the pod's
    status.
    """
    if not state:
        return None
    if state.waiting and state.waiting.reason not in _BENIGN_WAITING_REASONS:
        return state.waiting.reason or "Waiting"
    if state.terminated and state.terminated.exit_code:
        return state.terminated.reason or "Error"
    return None


def _resolve_pod_status(pod) -> str:
    """Resolve the pod's effective status, surfacing container-level failures.

    The phase alone hides problems: a pod sits in `Running` while one of its
    containers is stuck in `ImagePullBackOff`. But the converse matters just as
    much — not every non-running container state is a fault.

    This previously returned the first terminated reason across both the main
    and init container lists without checking the exit code, so a pod whose
    init container had finished successfully reported `Completed` instead of
    `Running`. Healthy pods were drawn red in the topology, and the log view
    (which keys off this status) invented crash and OOM lines for them.
    """
    if not pod.status:
        return "Unknown"

    for cs in (pod.status.init_container_statuses or []) + (
        pod.status.container_statuses or []
    ):
        fault = _is_container_fault(cs.state)
        if fault:
            return fault

    return pod.status.phase or "Unknown"


def _discover_pods(v1, namespace) -> list:
    pods_discovered = []
    try:
        if namespace:
            pod_list = v1.list_namespaced_pod(namespace)
        else:
            pod_list = v1.list_pod_for_all_namespaces()

        for pod in pod_list.items:
            pod_name = pod.metadata.name
            pod_uid = pod.metadata.uid
            ns = pod.metadata.namespace
            node_name = pod.spec.node_name if pod.spec else "unknown"
            status = _resolve_pod_status(pod)
            pod_ip = pod.status.pod_ip if pod.status else "unknown"

            env_vars = _get_pod_env_vars(pod)

            query = """
            MERGE (p:Pod {id: $pod_uid})
            SET p.name = $name,
                p.namespace = $namespace,
                p.nodeName = $node_name,
                p.status = $status,
                p.ip = $ip,
                p.env = $env
            RETURN p.name as name
            """
            neo4j_client.execute_query(
                query,
                {
                    "pod_uid": pod_uid,
                    "name": pod_name,
                    "namespace": ns,
                    "node_name": node_name,
                    "status": status,
                    "ip": pod_ip or "unknown",
                    "env": env_vars,
                },
            )
            pods_discovered.append(pod_name)

            _ingest_pod_logs(v1, pod, ns, status)
    except K8S_ERRORS as e:
        logger.error("Failed to run cluster discovery: %s", e)
    return pods_discovered


def discover_cluster_topology(namespace="cloudgraph-system"):
    """Scrape Kubernetes metadata and pod logs, map them to Neo4j, and link entities."""
    apis = get_k8s_client()
    if not apis:
        return {"status": "skipped", "reason": "Kubernetes client not initialized"}

    v1, apps_v1 = apis

    nodes_discovered = _discover_nodes(v1)
    deployments_discovered = _discover_deployments(apps_v1, namespace)
    services_discovered = _discover_services(v1, namespace)
    pods_discovered = _discover_pods(v1, namespace)

    # 5. Run Entity Linking
    linking_results = {}
    try:
        linking_results = run_entity_linking()
        build_service_dependency_map()
    except K8S_ERRORS as e:
        logger.error("Failed to link node dependencies: %s", e)

    return {
        "status": "success",
        "discovered": {
            "nodes": len(nodes_discovered),
            "deployments": len(deployments_discovered),
            "services": len(services_discovered),
            "pods": len(pods_discovered),
        },
        "linking": linking_results,
    }
