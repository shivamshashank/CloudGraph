"""Tests for claims that a service stopped reporting CPU and memory."""

import pytest

from app.research.claim_verifier import (
    CONTRADICTED,
    NOT_ENOUGH,
    SUPPORTED,
    EvidenceIndex,
    verify_claim,
)

LINES = {
    "service geo: no CPU or memory readings after 1777686933": "geo",
    "service mongodb-geo: no CPU or memory readings after 1777686933": "mongodb-geo",
    "service quote: no CPU or memory readings before 1777686933": "quote",
    "metric rate_cpu: mean 0.2 in the 5min before 1777686933, "
    "0.21 in the 5min after": "rate",
    "metric rate_mem: mean 3e+07 in the 5min before 1777686933, "
    "3e+07 in the 5min after": "rate",
    "metric geo_workload: mean 3.8 in the 5min before 1777686933, "
    "0 in the 5min after": "geo",
}


@pytest.fixture(name="evidence")
def _evidence():
    index = EvidenceIndex()
    for name in ("geo", "mongodb-geo", "quote", "rate", "consul"):
        index.add_name(name)
    for line, owner in LINES.items():
        index.add_text(line, {"text": line}, owner)
    return index


@pytest.mark.parametrize(
    ("claim", "expected"),
    [
        # The wordings the models used in the practice rounds.
        ("The geo service has no CPU or memory readings after 1777686933", SUPPORTED),
        ("After 1777686933, the geo service had no CPU or memory readings", SUPPORTED),
        ("There are no geo CPU or memory readings after 1777686933", SUPPORTED),
        ("There are no CPU or memory readings for geo after 1777686933", SUPPORTED),
        ("Geo stopped producing CPU and memory readings after 1777686933", SUPPORTED),
        (
            "After 1777686933, all CPU and memory readings for the geo service stopped",
            SUPPORTED,
        ),
        (
            "The geo service stopped producing CPU/memory readings at the incident "
            "start",
            SUPPORTED,
        ),
        (
            "No CPU or memory readings were reported for the geo service after the "
            "timestamp",
            SUPPORTED,
        ),
        ("geo and mongodb-geo had no CPU or memory readings after onset", SUPPORTED),
        ("quote had no CPU or memory readings before 1777686933", SUPPORTED),
        ("rate still had CPU and memory readings", SUPPORTED),
        ("The CPU and memory readings of rate remained present", SUPPORTED),
        # The record says otherwise.
        ("rate had no CPU or memory readings after 1777686933", CONTRADICTED),
        ("rate stopped producing CPU readings", CONTRADICTED),
        ("geo and rate had no CPU or memory readings after onset", CONTRADICTED),
        ("geo still had CPU and memory readings", CONTRADICTED),
        # Not recorded, or it says more than the record does.
        ("geo had no CPU or memory readings before 1777686933", NOT_ENOUGH),
        ("quote had no CPU or memory readings after 1777686933", NOT_ENOUGH),
        ("quote still had CPU and memory readings", NOT_ENOUGH),
        ("geo had no CPU or memory readings after 1777680000", NOT_ENOUGH),
        ("consul had no CPU or memory readings after 1777686933", NOT_ENOUGH),
        ("No service lost CPU or memory readings after the onset", NOT_ENOUGH),
        ("geo did not stop producing CPU readings", NOT_ENOUGH),
        ("Only geo had no CPU or memory readings after 1777686933", NOT_ENOUGH),
        (
            "geo had no CPU or memory readings after 1777686933 because it crashed",
            NOT_ENOUGH,
        ),
        ("The geo service stopped producing telemetry at 1777686933", NOT_ENOUGH),
        ("The geo service disappeared at 1777686933", NOT_ENOUGH),
        ("No CPU or memory saturation was observed in geo", NOT_ENOUGH),
        ("rate's own readings stayed normal", NOT_ENOUGH),
    ],
)
def test_claims_about_missing_readings(evidence, claim, expected):
    """Supported only if the record says so about every service named."""
    result = verify_claim(claim, evidence)
    assert result.verdict == expected, result.reason


def test_the_verdict_points_to_the_record(evidence):
    """The line that proves the claim is given as its source."""
    result = verify_claim("geo had no CPU or memory readings after onset", evidence)
    assert [evidence.records[i]["text"] for i in result.sources] == [
        "service geo: no CPU or memory readings after 1777686933"
    ]


@pytest.mark.parametrize(
    ("claim", "expected"),
    [
        ("ad_cpu rose from 0.1 to 0.9", SUPPORTED),
        ("The ad service CPU rose from 0.1 to 0.4", CONTRADICTED),
        ("frontend -> ad went from 0.0% failing to 50.0%", SUPPORTED),
        ("frontend -> ad went from 0.0% failing to 9.0%", CONTRADICTED),
        ("The ad service had no CPU or memory readings after onset", CONTRADICTED),
    ],
)
def test_a_service_with_a_two_letter_name_is_recognised(claim, expected):
    """The OpenTelemetry Demo has a service called "ad"."""
    index = EvidenceIndex()
    index.add_name("ad")
    for line in (
        "metric ad_cpu: mean 0.1 in the 5min before 1777686933, 0.9 in the 5min after",
        "call [frontend -> ad] 0.0% failing before, 50.0% after; "
        "90% finished within 0.1 s before, 0.2 s after",
    ):
        index.add_text(line, {"text": line})
    result = verify_claim(claim, index)
    assert result.verdict == expected, result.reason
