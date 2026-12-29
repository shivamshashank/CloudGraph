"""Tests for the claim checker behind GPCS and self-consistency."""

import pytest

from app.research.claim_verifier import (
    CONFLICT,
    CONTRADICTED,
    DIFFERENT,
    NOT_ENOUGH,
    SAME,
    SUPPORTED,
    EvidenceIndex,
    compare_claims,
    verify_claim,
)


def _line(name, before, after):
    return (
        f"metric {name}: mean {before} in the 12min before 1705935125, "
        f"{after} in the 12min after"
    )


LINES = [
    _line("ts-order-service_cpu", 5.289, 37.52),
    _line("ts-order-service_mem", "1.137e+07", "1.5e+07"),
    _line("ts-order-service_diskio", "1.216e+06", "5.201e+04"),
    _line("ts-order-service_latency-50", 0.01019, 0.03552),
    _line("ts-order-service_workload", 0.92, 0.91),
    _line("carts_cpu", 2.0, 1.0),
    "log [carts] conversion request successful",
]


@pytest.fixture(name="evidence")
def _evidence():
    index = EvidenceIndex(subject="ts-order-service")
    index.add_name("ts-order-service")
    for line in LINES:
        index.add_text(line, {"text": line})
    pod = {"labels": ["Pod"], "name": "carts"}
    index.add_node(
        {
            "type": "node",
            "name": "node-1",
            "properties": {"status": "Ready"},
            "relationships": ["RUNS_ON"],
            "path": [pod, {"labels": ["Node"], "name": "node-1"}],
        },
        {"text": "node-1"},
    )
    index.add_name("node-2")
    return index


@pytest.mark.parametrize(
    ("claim", "expected"),
    [
        # The table in checklist section 4.1.
        ("ts-order-service CPU mean jumped from 5.289 to 37.52", SUPPORTED),
        ("CPU mean jumped from 5.289 to 37.52", SUPPORTED),
        (LINES[0], SUPPORTED),
        ("CPU saturation is the root cause", NOT_ENOUGH),
        ("ts-order-service CPU dropped to zero", CONTRADICTED),
        ("ts-order-service was destroyed by a meteor", NOT_ENOUGH),
        ("Pod ts-order-service is healthy and has no problems", NOT_ENOUGH),
        ("node-worker-01 ran out of disk", NOT_ENOUGH),
        ("The moon is made of cheese", NOT_ENOUGH),
        # Numbers.
        ("CPU rose from 5.29 to 37.5", SUPPORTED),
        ("CPU rose from 5.289 to 73.52", CONTRADICTED),
        ("CPU rose from 37.52 to 5.289", CONTRADICTED),
        ("CPU rose to 5.289", CONTRADICTED),
        ("CPU spiked 7.1x", SUPPORTED),
        ("CPU spiked ~7x", SUPPORTED),
        ("CPU spiked 12x", CONTRADICTED),
        ("CPU more than doubled (~7.1x)", SUPPORTED),
        ("CPU more than tripled", SUPPORTED),
        ("CPU doubled", CONTRADICTED),
        ("Disk I/O more than doubled", CONTRADICTED),
        ("CPU increased by 609%", SUPPORTED),
        ("CPU increased by 60%", CONTRADICTED),
        ("p50 latency rose from 10.19ms to 35.52ms", SUPPORTED),
        ("Memory rose from 11.37MB to 15MB", SUPPORTED),
        ("Disk I/O collapsed by 95.7%", SUPPORTED),
        ("CPU rose from 5.289 to 37.52 at 1705935125", SUPPORTED),
        ("CPU rose from 5.289 to 37.52 at 1705930000", NOT_ENOUGH),
        # Direction, and which service.
        ("CPU rose sharply", SUPPORTED),
        ("CPU did not rise", CONTRADICTED),
        ("CARTS CPU dropped", SUPPORTED),
        ("carts CPU rose", CONTRADICTED),
        ("Workload was stable", SUPPORTED),
        ("Latency degraded", SUPPORTED),
        ("Latency improved", CONTRADICTED),
        ("CPU rose and disk I/O collapsed", SUPPORTED),
        ("CPU rose and disk I/O rose", CONTRADICTED),
        # Causes: never confirmed, but ruled out if the resource did not rise.
        ("CPU saturation caused the failure", NOT_ENOUGH),
        ("CPU saturation is the primary issue", NOT_ENOUGH),
        ("CPU bottleneck", NOT_ENOUGH),
        ("ts-order-service experienced CPU saturation", SUPPORTED),
        ("The failure was not caused by CPU saturation", NOT_ENOUGH),
        ("The failure was not caused by disk saturation", SUPPORTED),
        ("Disk saturation caused the failure", CONTRADICTED),
        ("Memory pressure caused the failure", NOT_ENOUGH),
        ("Root cause is a non-CPU bottleneck", NOT_ENOUGH),
        ("Network latency caused the failure", NOT_ENOUGH),
        # Part of the claim is not covered by any record.
        ("CPU rose because of a meteor", NOT_ENOUGH),
        ("A memory leak raised CPU from 5.289 to 37.52", NOT_ENOUGH),
        ("CPU of other services rose", NOT_ENOUGH),
        # Graph facts and logs.
        ("Pod carts runs on node-1", SUPPORTED),
        ("Pod carts runs on node-2", CONTRADICTED),
        ("ts-order-service runs on node-1", NOT_ENOUGH),
        ("node-1 is Ready", SUPPORTED),
        ("node-1 has status Failed", CONTRADICTED),
        ("ts-order-service has Failed", NOT_ENOUGH),
        ("The carts log says 'conversion request successful'", SUPPORTED),
    ],
)
def test_verify_claim(evidence, claim, expected):
    """Each claim gets the verdict a careful reader would give it."""
    result = verify_claim(claim, evidence)
    assert result.verdict == expected, result.reason


def test_simulated_live_metrics_are_not_evidence():
    """Live discovery writes random values under this name."""
    index = EvidenceIndex(subject="carts")
    path = [{"labels": ["Pod"], "name": "carts"}, {"labels": ["Metric"], "name": "m"}]
    for name, value in (
        ("pod_cpu_utilization_ratio", 61.5),
        ("container_memory_usage_bytes", 5000.0),
    ):
        properties = {"name": name, "value": value}
        index.add_node({"type": "metric", "properties": properties, "path": path}, {})
    assert [fact.metric for fact in index.metrics] == ["mem"]
    assert verify_claim("CPU was 61.5", index).verdict == NOT_ENOUGH
    assert verify_claim("carts memory was 5000", index).verdict == SUPPORTED


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ("CPU caused the failure", "CPU did not cause the failure", CONFLICT),
        ("CPU rose on carts", "CPU dropped on carts", CONFLICT),
        ("CPU rose on carts", "CPU rose on orders", DIFFERENT),
        ("CPU rose on carts", "Memory rose on carts", DIFFERENT),
        ("CPU rose from 5.289 to 37.52", "CPU rose from 5.289 to 6.1", CONFLICT),
        ("CPU spiked 7.1x", "CPU spiked 7x", SAME),
        ("CPU spiked 7.1x", "CPU spiked 70x", CONFLICT),
        ("CPU jumped sharply on carts", "carts CPU rose", SAME),
    ],
)
def test_compare_claims(first, second, expected):
    """Close wording is not the same as agreement."""
    assert compare_claims(first, second, ["carts", "orders"]) == expected
