"""Unit tests for the Graph-Provenance Claim Scoring module."""

from unittest.mock import MagicMock


from app.research.gpcs import GraphProvenanceClaimScorer
from app.schemas import GraphRAGSearchPayload


def test_extract_claims_uses_llm_when_available(monkeypatch):
    """Verify claim extraction uses LLM when available."""
    mocked_response = [
        {
            "claim_id": "claim-1",
            "text": "The checkout pod failed due to a database timeout.",
            "claim_type": "state",
        },
        {
            "claim_id": "claim-2",
            "text": "The checkout service depends on payment-service.",
            "claim_type": "entity_relationship",
        },
    ]
    monkeypatch.setattr(
        "app.research.gpcs.call_llm",
        lambda prompt, system_prompt, **_kwargs: mocked_response,
    )

    scorer = GraphProvenanceClaimScorer()
    analysis = {
        "title": "Checkout pipeline failure",
        "summary": "The checkout pod repeatedly failed because the database timed out.",
        "cause": "Service dependency payment-service was unreachable.",
    }

    claims = scorer.extract_claims(analysis)

    assert len(claims) == 2
    assert claims[0]["id"] == "claim-1"
    assert "database timeout" in claims[0]["text"].lower()
    assert claims[1]["type"] == "entity_relationship"


def test_extract_claims_falls_back_to_sentence_splitting(monkeypatch):
    """Verify claim extraction falls back to sentence splitting on LLM failure."""
    monkeypatch.setattr(
        "app.research.gpcs.call_llm", lambda prompt, system_prompt, **_kwargs: None
    )

    scorer = GraphProvenanceClaimScorer()
    analysis = {
        "title": "Checkout pipeline failure",
        "summary": (
            "The checkout pod failed. "
            "The payment-service dependency was unavailable."
        ),
        "cause": "Timeout errors were thrown in the database layer.",
    }

    claims = scorer.extract_claims(analysis)

    assert len(claims) >= 2
    assert any("checkout pod failed" in claim["text"].lower() for claim in claims)
    assert any(
        "payment-service dependency" in claim["text"].lower() for claim in claims
    )


def test_extract_entities_keeps_full_identifier_suffix():
    """Verify entity extraction captures the full resource name, not just
    up through "pod"/"service"/"deployment" — a truncated name (dropping
    e.g. "-7f" or "-deploy") silently fails graph_traversal_retriever's
    exact-match lookup, which was the real cause of GPCS's trust_score
    being hard-zero for ~98% of claims in a real report run."""
    scorer = GraphProvenanceClaimScorer()

    assert scorer.extract_entities("Pod payment-service-pod-7f is in Failed state") == [
        "payment-service-pod-7f"
    ]
    assert scorer.extract_entities(
        "Deployment payment-service-deploy is in Degraded status"
    ) == ["payment-service-deploy"]
    assert scorer.extract_entities("Pod 'api-gateway-service' is in Failed state") == [
        "api-gateway-service"
    ]


def test_extract_entities_matches_node_identifiers():
    """A Node identifier like "node-worker-01" starts with the keyword
    itself, so a leading class requiring at least one prefix char never
    matched it — this silently dropped every claim about a worker node
    (noisy-neighbor, node-level contention, topology) from ever
    attempting evidence retrieval at all. Also verify bare "node"/"pod"
    with no identifier suffix isn't returned as a candidate entity."""
    scorer = GraphProvenanceClaimScorer()

    assert scorer.extract_entities(
        "payment-service-pod-7f is co-located on node-worker-01 with payment-ingress"
    ) == ["payment-service-pod-7f", "node-worker-01"]
    assert scorer.extract_entities(
        "TOPOLOGY Agent confirms the pod is isolated on node 'node-worker-01'"
    ) == ["node-worker-01"]


def test_score_claims_returns_expected_structure(monkeypatch):
    """Verify claim scoring returns expected schema and results."""
    fake_search_results = {
        "results": [
            {
                "id": "pod-1",
                "label": "pod",
                "type": "pod",
                "name": "checkout-pod",
                "score": 0.85,
                "hop_distance": 1,
                "sources": ["graph"],
            }
        ]
    }

    def fake_search(_payload: GraphRAGSearchPayload, method: str | None = None):
        # Asserted, not ignored: underscoring this parameter to silence the
        # unused-argument warning is what made these fakes reject the real
        # search_func(payload, method="vector") call and pass with no evidence.
        assert method == "vector"
        return fake_search_results

    monkeypatch.setattr(
        "app.research.gpcs.graph_traversal_retriever",
        MagicMock(retrieve=MagicMock(return_value=[])),
    )
    monkeypatch.setattr(
        "app.research.gpcs.call_llm", lambda prompt, system_prompt, **_kwargs: None
    )

    scorer = GraphProvenanceClaimScorer()
    analysis = {
        "title": "Payment timeout",
        "summary": "The payment pod failed with a database timeout error.",
        "cause": "The service could not reach the backend database in time.",
    }

    result = scorer.score_claims(analysis, fake_search)

    assert result["claim_count"] >= 1
    assert 0.0 <= result["unsupported_claim_rate"] <= 1.0
    assert isinstance(result["claims"], list)
    for claim in result["claims"]:
        assert "trust_score" in claim
        assert "supporting_evidence" in claim
        assert isinstance(claim["unsupported"], bool)


def test_score_claims_uses_supplied_segmentation_without_re_extracting(monkeypatch):
    """Passing `claims` must bypass extract_claims entirely.

    This is what keeps GPCS and self-consistency comparable claim-for-claim:
    extraction is a non-deterministic LLM call, so re-running it on the same
    text yields a different segmentation, and report_runner's claim_id join
    across the two would then pair unrelated claims."""

    def fake_search(_payload: GraphRAGSearchPayload, method: str | None = None):
        assert method == "vector"
        return {"results": []}

    monkeypatch.setattr(
        "app.research.gpcs.graph_traversal_retriever",
        MagicMock(retrieve=MagicMock(return_value=[])),
    )

    def _fail_if_called(*_args, **_kwargs):
        raise AssertionError("extract_claims must not run when claims= is supplied")

    scorer = GraphProvenanceClaimScorer()
    monkeypatch.setattr(scorer, "extract_claims", _fail_if_called)

    supplied = [
        {"id": "claim-1", "text": "Pod checkout is on node-worker-01", "type": "state"},
        {"id": "claim-2", "text": "Checkout pod was OOMKilled", "type": "state"},
    ]
    result = scorer.score_claims({"summary": "ignored"}, fake_search, claims=supplied)

    assert result["claim_count"] == 2
    assert [c["claim_id"] for c in result["claims"]] == ["claim-1", "claim-2"]
    assert [c["text"] for c in result["claims"]] == [c["text"] for c in supplied]


def test_naming_a_known_service_is_not_enough(monkeypatch):
    """The old score gave any claim about a connected service 0.705, whatever
    it said. The claim itself must now match a record."""
    line = (
        "metric carts_cpu: mean 5.289 in the 12min before 1705935125, "
        "37.52 in the 12min after"
    )
    node = {
        "id": "4:abc:1",
        "type": "log",
        "name": line,
        "properties": {"id": "log-1", "message": line},
        "hop_distance": 1,
        "relationships": ["GENERATES"],
        "path": [
            {"labels": ["Pod"], "name": "carts"},
            {"labels": ["Log"], "name": line},
        ],
    }
    monkeypatch.setattr(
        "app.research.gpcs.graph_traversal_retriever",
        MagicMock(retrieve=MagicMock(return_value=[node])),
    )
    claims = [
        {"id": str(index), "text": text, "type": "state"}
        for index, text in enumerate(
            (
                "CPU mean jumped from 5.289 to 37.52",
                "carts CPU dropped sharply",
                "carts was destroyed by a meteor",
            )
        )
    ]
    result = GraphProvenanceClaimScorer(subject="carts").score_claims(
        {}, lambda *_args, **_kwargs: {"results": []}, claims
    )
    assert [claim["verdict"] for claim in result["claims"]] == [
        "supported",
        "contradicted",
        "not_enough_evidence",
    ]
    assert [claim["trust_score"] for claim in result["claims"]] == [1.0, 0.0, 0.5]
    assert result["unsupported_claim_rate"] == 0.667
    assert result["contradicted_claim_rate"] == 0.333
    record = result["claims"][0]["supporting_evidence"][0]
    assert (record["id"], record["hop_distance"]) == ("log-1", 1)
