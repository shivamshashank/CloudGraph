"""Tests for claims about calls between services."""

import pytest

from app.research.claim_verifier import (
    CONTRADICTED,
    NOT_ENOUGH,
    SUPPORTED,
    EvidenceIndex,
    verify_claim,
)

LINES = [
    "call [frontend -> user] 0.0% failing before, 99.4% after; "
    "90% finished within 0.000431 s before, 2.28e-05 s after",
    "call [checkout -> shipping] 0.0% failing before, 0.0% after; "
    "90% finished within 0.00366 s before, 1.69 s after",
    "call [cart -> stock] 644 requests before, none after",
    "call [cart -> ads] 0.0% failing before, 0.0% after; "
    "90% finished within 0.0022 s before, 0.00218 s after",
    "call [cart -> mail] 0.0% failing before, 0.0% after; "
    "90% finished within 0.000753 s before, 0.000863 s after",
    "metric shipping_latency-90: mean 1.094 in the 5min before 1777693593, "
    "0.004581 in the 5min after",
]


@pytest.fixture(name="evidence")
def _evidence():
    index = EvidenceIndex()
    for line in LINES:
        index.add_text(line, {"text": line}, "frontend")
    index.links[("CALLS", "frontend", "user")] = 0
    return index


@pytest.mark.parametrize(
    ("claim", "expected"),
    [
        # Before this check, all of these were supported: the two do call each other.
        ("The call frontend -> user went from 0.0% failing to 99.4%", SUPPORTED),
        ("The call frontend -> user went from 0.0% failing to 12.0%", CONTRADICTED),
        ("The call frontend -> user went from 99.4% failing to 0.0%", CONTRADICTED),
        ("Frontend calls to user failed", SUPPORTED),
        ("Frontend calls to user stopped", CONTRADICTED),
        ("Calls from frontend to user slowed down", CONTRADICTED),
        ("Checkout calls to shipping failed", CONTRADICTED),
        ("Checkout calls to shipping slowed down", SUPPORTED),
        # This one was contradicted: shipping's own latency went the other way.
        ("The p90 latency of checkout -> shipping rose to 1.69 s", SUPPORTED),
        ("The p90 latency of checkout -> shipping rose to 9.99 s", CONTRADICTED),
        ("The p90 latency of checkout -> shipping fell to 1.69 s", CONTRADICTED),
        ("checkout -> shipping latency rose from 3.66 ms to 1.69 s", SUPPORTED),
        ("checkout -> shipping latency rose to 1.69 s from 0.00366 s", SUPPORTED),
        ("checkout -> shipping stayed at 0.0% failing", SUPPORTED),
        ("frontend -> user stayed at 0.0% failing", CONTRADICTED),
        ("cart -> stock went from 644 requests to none", SUPPORTED),
        ("Calls from cart to stock stopped, with 644 before, none after", SUPPORTED),
        ("cart -> stock went from 100 requests to none", CONTRADICTED),
        ("The frontend service calls user", SUPPORTED),
        # The 90% was read as a failure rate, so true claims were contradicted.
        ("checkout -> shipping rose from 90% within 0.00366 s to 1.69 s", SUPPORTED),
        ("checkout -> shipping rose from 90% within 0.00366 s to 9.9 s", CONTRADICTED),
        ("For checkout -> shipping, 90% latency rose to 1.69 s", SUPPORTED),
        (
            "After, checkout -> shipping was 0.0% failing and 90% within 1.69 s",
            SUPPORTED,
        ),
        ("After, checkout -> shipping was 90% failing", CONTRADICTED),
        # Response times always move a little.
        ("cart -> ads stayed at 0.00218 s", SUPPORTED),
        ("cart -> mail stayed 0.0% failing at 0.000863 s", NOT_ENOUGH),
        ("checkout -> shipping stayed at 1.69 s", CONTRADICTED),
        # The callers saw this, but shipping's own reading says otherwise.
        ("The latency of shipping rose from 0.00366 s to 1.69 s", NOT_ENOUGH),
        ("The latency of shipping rose from 0.00366 s to 9.99 s", CONTRADICTED),
        # The numbers are right, but the word next to them is not.
        (
            "checkout -> shipping fell from 0.00366 s to 1.69 s with 0.0% failing",
            CONTRADICTED,
        ),
        (
            "checkout -> shipping rose from 0.00366 s to 1.69 s with 0.0% failing",
            SUPPORTED,
        ),
        (
            "frontend -> user failures fell from 0.0% before to 99.4% after, with p90 "
            "latency falling from 0.000431 s to 0.0000228 s",
            CONTRADICTED,
        ),
        (
            "frontend -> user failures rose from 0.0% before to 99.4% after, with p90 "
            "latency falling from 0.431 ms to 0.0000228 s",
            SUPPORTED,
        ),
        # Nothing recorded, or a part that cannot be checked.
        ("user -> frontend went from 0.0% failing to 99.4%", NOT_ENOUGH),
        ("cart -> stock went from 0.0% failing to 99.4%", NOT_ENOUGH),
        ("A user outage caused 99.4% of frontend calls to user to fail", NOT_ENOUGH),
        ("frontend -> user was 99.4% failing due to DNS", NOT_ENOUGH),
        ("checkout -> shipping and frontend -> user slowed down", NOT_ENOUGH),
        ("The path frontend -> checkout -> shipping slowed to 1.69 s", NOT_ENOUGH),
        ("Frontend calls to user did not fail", NOT_ENOUGH),
    ],
)
def test_claims_about_calls(evidence, claim, expected):
    """A claim about a call holds only if its own numbers do."""
    verdict = verify_claim(claim, evidence)
    assert verdict.verdict == expected, verdict.reason
