"""Tests for picking the evidence of a whole-system incident.

Users complain about web, which calls cart and ads. Cart calls stock, the cause.
"""

import pytest

from app.research import evaluation, report_runner
from app.retrieval import incident_evidence
from app.retrieval.incident_evidence import (
    add_from_graph,
    checks_of_calls,
    hybrid_evidence,
    paths_from_symptom,
    rank_evidence,
    search_evidence,
)
from app.services.semantic_store import EvidenceUnavailableError


def _hit(name, service, score, change):
    return {
        "id": name,
        "text": f"line {name}",
        "score": score,
        "metadata": {"name": service, "change": change},
    }


def _link(name, caller, callee, change=0.0):
    return {
        "symptom": "web",
        "caller": caller,
        "callee": callee,
        "id": name,
        "change": change,
    }


HITS = [
    _hit("web-cart", "web", 0.1, 1.0),
    _hit("web-ads", "web", 0.6, 0.0),
    _hit("cart-stock", "cart", 0.2, 2.0),
    _hit("stock-cpu", "stock", 0.9, 4.0),
    _hit("ads-log", "ads", 0.5, 0.1),
]
LINKS = [
    _link("web-cart", "web", "cart", 1.0),
    _link("web-ads", "web", "ads"),
    _link("cart-stock", "cart", "stock", 2.0),
]
SCENARIO = {
    "id": "orca-1",
    "query": "Users report slow requests on web",
    "calls": [{}] * 3,
    "evidence": [{}] * 5,
}


@pytest.fixture(name="stores")
def _stores(monkeypatch):
    """Both stores, answering with the lines and links above."""
    answers = {"hits": HITS, "links": LINKS}
    monkeypatch.setattr(
        incident_evidence.semantic_store,
        "search",
        lambda _query, limit, scenario_id: answers["hits"][:limit],
    )
    monkeypatch.setattr(
        incident_evidence.neo4j_client,
        "execute_query",
        lambda _query, _params: answers["links"],
    )
    return answers


def _ids(hits):
    return [hit["id"] for hit in hits]


def test_meaning_and_change_count_the_same():
    """A line must not win only because its wording resembles the symptom."""
    ranked = _ids(rank_evidence(HITS))
    assert ranked[0] == "stock-cpu"
    assert set(ranked) == set(_ids(HITS))
    swapped = [_hit("b", "x", 0.9, 0.0), _hit("a", "x", 0.1, 3.0)]
    assert _ids(rank_evidence(swapped)) == ["a", "b"]  # equal, so by id


def test_hybrid_differs_from_search_only_in_the_graph(stores):
    """Same lines, same size, same first pick. Only the graph is added."""
    del stores
    search, hybrid = search_evidence(SCENARIO, 3), hybrid_evidence(SCENARIO, 3)
    assert len(search) == len(hybrid) == 3
    assert search[0] == hybrid[0]
    assert _ids(hybrid) == ["stock-cpu", "web-cart", "cart-stock"]
    assert _ids(search) != _ids(hybrid)


def test_paths_follow_the_calls_that_got_worse():
    """Two ways lead to stock. The one that got worse is the one to show."""
    links = [*LINKS, _link("ads-stock", "ads", "stock"), _link("back", "stock", "web")]
    paths = paths_from_symptom(links)
    assert paths["stock"] == ["web-cart", "cart-stock"]
    assert paths["web"] == []
    assert not paths_from_symptom([])


def test_a_service_without_a_path_is_still_shown():
    """The graph adds lines. It never hides one the search found."""
    ranked = [_hit("alone-cpu", "alone", 0.9, 5.0), *HITS]
    paths = paths_from_symptom(LINKS)
    assert add_from_graph(ranked, paths, {}, 1) == ranked[:1]


def _line(name, service, text, change=0.0):
    return {**_hit(name, service, 0.1, change), "text": text}


def test_a_worse_call_brings_what_clears_or_blames_the_callee():
    """cart -> stock is slow, but stock is fine for itself and for ads."""
    ranked = [
        _line("call", "cart", "call [cart -> stock] slow", 5.0),
        _line("time", "stock", "metric stock_latency-90: mean 1 before, 1 after"),
        _line("errors", "stock", "metric stock_error: mean 0 before, 0 after"),
        _line("cpu", "stock", "metric stock_cpu: mean 1 before, 1 after"),
        _line("old", "stock", "log [stock] INFO as always", 0.2),
        _line("new", "stock", "log [stock] ERROR refused", 3.0),
        _line("newest", "stock", "log [stock] ERROR no memory", 4.0),
        _line("fine", "ads", "call [ads -> stock] as before"),
        _line("so-so", "web", "call [web -> stock] a bit slower", 0.3),
    ]
    links = [
        _link("call", "cart", "stock", 5.0),
        _link("fine", "ads", "stock"),
        _link("so-so", "web", "stock", 0.3),
    ]
    checks = checks_of_calls(links, ranked)
    assert checks == {"call": ["time", "errors", "cpu", "fine", "newest"]}
    picked = add_from_graph(ranked, {}, checks, 5)
    assert _ids(picked) == ["call", "time", "errors", "cpu", "fine"]


def test_a_callee_that_is_gone_is_shown_as_gone():
    """This line tells a stopped service from one that cannot be reached."""
    ranked = [
        _line("gone", "stock", "service stock: no CPU or memory readings after 1")
    ]
    links = [_link("call", "cart", "stock", 5.0)]
    assert checks_of_calls(links, ranked) == {"call": ["gone"]}


def test_a_call_that_only_went_quiet_is_not_checked():
    """Users who gave up made healthy services fill the whole list."""
    ranked = [
        _line(
            "quiet", "web", "call [web -> stock] 87 requests before, none after", 5.0
        ),
        _line("time", "stock", "metric stock_latency-90: mean 1 before, 1 after"),
    ]
    assert not checks_of_calls([_link("quiet", "web", "stock", 5.0)], ranked)


def test_nothing_is_invented_when_the_callee_left_no_readings():
    """A database without metrics or logs just has no checks."""
    assert checks_of_calls([_link("call", "cart", "db", 5.0)], []) == {"call": []}


def test_missing_lines_or_links_stop_the_run(stores):
    """Partial evidence must never look like a normal answer."""
    stores["links"] = []
    with pytest.raises(EvidenceUnavailableError, match="no links"):
        hybrid_evidence(SCENARIO)
    stores["hits"] = HITS[:4]
    with pytest.raises(EvidenceUnavailableError, match="4 of 5 lines"):
        search_evidence(SCENARIO)


def test_the_runner_uses_these_for_whole_system_incidents(stores):
    """The older search looks for pods, which these incidents do not have."""
    del stores
    pick = report_runner._retrieval_results_for_condition  # pylint: disable=W0212
    assert pick("search", SCENARIO) == search_evidence(SCENARIO)
    assert pick("hybrid", SCENARIO) == hybrid_evidence(SCENARIO)
    assert pick("none", SCENARIO) is None


def test_raw_evidence_has_no_repeats(monkeypatch):
    """Lines found in both stores used to be returned twice."""
    row = {"id": "1", "labels": ["Log"], "properties": {"message": "line a"}}
    hits = [{"id": "x", "text": "line a"}, {"id": "y", "text": "line b"}]
    monkeypatch.setattr(evaluation.neo4j_client, "driver", object())
    monkeypatch.setattr(
        evaluation.neo4j_client, "execute_query", lambda *_args: [dict(row)]
    )
    monkeypatch.setattr(evaluation.semantic_store, "search", lambda *_a, **_k: hits)
    found = evaluation.run_raw_context_search("x", scenario_id="orca-1")
    texts = [hit.get("text") or hit["properties"]["message"] for hit in found]
    assert texts == ["line a", "line b"]
