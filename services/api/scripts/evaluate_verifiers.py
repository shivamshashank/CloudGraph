"""Re-scores the published claims with the current GPCS and self-consistency.

No LLM is called. The claims and the three generations per run come from the
saved logs in experiment-1-benchmark/logs, and the evidence from the dataset.

Two tests, both reported on the nine scenarios that were NOT used to write the
rules in claim_verifier.py (see DEVELOPMENT_SCENARIOS):

  1. Quoted values. A claim that repeats a recorded before/after pair is true.
     Copies with one fact corrupted are false. A good verifier accepts the
     first and rejects the second. The claims are real; the corruption is not.
  2. Causes. The claims that label_claim_correctness.py could label against the
     injected fault. There are few of them.

Usage (from services/api):
    python scripts/evaluate_verifiers.py [--json out.json]
"""

import argparse
import collections
import gzip
import json
import re
from typing import Any, Callable

import _bootstrap
from build_claims_csv import parse_log

from app.demo.datasets import load_scenarios
from app.research.claim_verifier import (
    CONTRADICTED,
    SUPPORTED,
    EvidenceIndex,
    names_in,
    verify_claim,
)
from app.research.self_consistency import (
    RECURRENCE_SIMILARITY_THRESHOLD,
    _score_claim_recurrence,
)
from app.services.embeddings import SentenceTransformerEmbedder

LOGS = _bootstrap.REPO_ROOT / "experiment-1-benchmark" / "logs"

# The first nine scenarios in the dataset file. The rules were adjusted while
# reading claims from these, so results on them are optimistic.
DEVELOPMENT_SCENARIOS = frozenset(
    f"rcaeval-{number}"
    for number in ("03", "14", "07", "04", "29", "18", "01", "13", "10")
)

_FULL_TEXT = re.compile(r"claim\s+(\d+): recurrence=\S+\s+-> \w+\n\s+(.+)")
_RESPONSE = re.compile(r"--- RESPONSE -+\n(.*?)\n\s*-{20,}\n", re.DOTALL)
_METRIC = re.compile(
    r"^metric (\S+)_(\S+): mean (\S+) in the 12min before \d+, (\S+) in"
)
_OPPOSITE = {
    "increased": "decreased",
    "decreased": "increased",
    "rose": "fell",
    "fell": "rose",
    "spiked": "collapsed",
    "collapsed": "spiked",
    "jumped": "dropped",
    "dropped": "jumped",
    "surged": "plummeted",
    "improved": "degraded",
    "degraded": "improved",
}


class CachedEmbedder:
    """The real model, remembering texts it has already embedded."""

    def __init__(self) -> None:
        self._model = SentenceTransformerEmbedder()
        self._cache: dict[str, list[float]] = {}

    def embed(self, text: str) -> list[float]:
        """Embed one text."""
        if text not in self._cache:
            self._cache[text] = self._model.embed(text)
        return self._cache[text]

    def similarity(self, first: str, second: str) -> float:
        """Cosine similarity of two texts."""
        return sum(a * b for a, b in zip(self.embed(first), self.embed(second)))


def _load_run(path, scenarios) -> dict[str, Any] | None:
    """One saved run: its claims with full text, and the other generations."""
    scenario_id, rows = parse_log(path)
    text = gzip.open(path, "rt", errors="replace").read()
    full = {int(n): " ".join(line.split()) for n, line in _FULL_TEXT.findall(text)}
    generations = []
    for block in _RESPONSE.findall(text):
        try:
            items = json.loads(block)
        except ValueError:
            continue
        if isinstance(items, list) and items and "text" in items[0]:
            generations.append(
                [{"text": " ".join(i["text"].split()).rstrip(".?")} for i in items]
            )
    for row in rows:
        row["claim_text"] = full[int(row["claim_id"].split("-")[1])]
    return {
        "scenario": scenarios[scenario_id],
        "condition": rows[0]["context_condition"],
        "rows": rows,
        "others": generations[1:],
        "complete": len(generations) == 3,
    }


def _evidence(scenario: dict[str, Any]) -> EvidenceIndex:
    """The records GPCS finds by walking the seeded graph from the pod."""
    index = EvidenceIndex(subject=scenario["target_entity"].lower())
    index.add_name(scenario["target_entity"])
    for line in scenario["observed_symptoms"]:
        index.add_text(line, {"text": line})
    return index


def _corrupt(claim: str, pair: tuple[str, str], services: list[str]) -> dict[str, str]:
    """False copies of a true claim, each with one fact changed."""
    before, after = pair

    def swap(match: re.Match[str]) -> str:
        return after if match[0] == before else before

    number = r"(?<![\d.]){}(?!\.?\d)"
    first, second = (number.format(re.escape(value)) for value in pair)
    changed = f"{float(after) * 1.5:.4g}"
    copies = {"values swapped": re.sub(f"{first}|{second}", swap, claim)}
    if float(after):
        copies["wrong number"] = re.sub(second, changed, claim)
    for word, opposite in _OPPOSITE.items():
        if re.search(rf"\b{word}\b", claim, re.IGNORECASE):
            copies["opposite direction"] = re.sub(
                rf"\b{word}\b", opposite, claim, flags=re.IGNORECASE
            )
            break
    for service in services:
        if service in claim.lower():
            other = next(name for name in services if name != service)
            copies["wrong service"] = re.sub(
                re.escape(service), other, claim, flags=re.IGNORECASE
            )
            break
    return {kind: text for kind, text in copies.items() if text != claim}


def _quoted_value_cases(run: dict[str, Any]) -> list[tuple[str, str, int]]:
    """(kind, claim, row number) for claims quoting a recorded pair."""
    lines = run["scenario"]["observed_symptoms"]
    metrics = [m.groups() for m in map(_METRIC.match, lines) if m]
    # Longest first, so "carts-db" is found before "carts"; then by name, so
    # every run makes the same copies.
    services = sorted({m[0] for m in metrics}, key=lambda name: (-len(name), name))
    cases = []
    for number, row in enumerate(run["rows"]):
        claim = row["claim_text"]
        for _, _, before, after in metrics:
            # Both values, in order, and no wording that could make it untrue.
            if re.search(
                rf"(?<![\d.]){re.escape(before)}(?![\d.]).*"
                rf"(?<![\d.]){re.escape(after)}(?!\.?\d)",
                claim,
            ) and not re.search(r"\b(?:not|no|only|other)\b", claim, re.IGNORECASE):
                cases.append(("true", claim, number))
                cases.extend(
                    (kind, text, number)
                    for kind, text in _corrupt(claim, (before, after), services).items()
                )
                break
    return cases


def _verifiers(
    run: dict[str, Any], embedder: CachedEmbedder
) -> dict[str, Callable[[str, dict[str, str]], bool]]:
    """Name -> function(claim, published row) -> accepted?"""
    scenario = run["scenario"]
    index = _evidence(scenario)
    names = names_in(scenario["observed_symptoms"]) | {scenario["target_entity"]}
    target = scenario["target_service"].lower()

    def recurs(claim: str) -> bool:
        scored, _ = _score_claim_recurrence(
            [{"id": "", "text": claim, "type": ""}], run["others"], embedder, names
        )
        return not scored[0]["unsupported"]

    def recurs_by_wording(claim: str) -> bool:
        hits = sum(
            any(
                embedder.similarity(claim, other["text"])
                >= RECURRENCE_SIMILARITY_THRESHOLD
                for other in generation
            )
            for generation in run["others"]
        )
        return hits / len(run["others"]) >= 0.5

    return {
        "GPCS (new)": lambda c, _: verify_claim(c, index).verdict == SUPPORTED,
        "Self-consistency (new)": lambda c, _: recurs(c),
        "Self-consistency (old rule)": lambda c, _: recurs_by_wording(c),
        "Baseline: accept everything": lambda c, _: True,
        "Baseline: names the service": lambda c, _: target in c.lower(),
        "Baseline: similar to a record": lambda c, _: any(
            embedder.similarity(c, line) >= 0.5
            for line in scenario["observed_symptoms"]
        ),
    }


def _published(row: dict[str, str]) -> dict[str, bool]:
    return {
        "GPCS (published)": row["gpcs_unsupported"] == "FALSE",
        "Self-consistency (published)": row["sc_unsupported"] == "FALSE",
    }


def _add_quoted_values(run: dict[str, Any], verifiers: dict, result: dict) -> None:
    for kind, claim, number in _quoted_value_cases(run):
        result["totals"]["quoted"][kind] += 1
        for name, accepts in verifiers.items():
            accepted = accepts(claim, run["rows"][number])
            result["quoted_values_accepted"][name][kind] += accepted


def _add_published_claims(run: dict[str, Any], verifiers: dict, result: dict) -> None:
    index = _evidence(run["scenario"])
    for row in run["rows"]:
        claim = row["claim_text"]
        verdict = verify_claim(claim, index).verdict
        result["gpcs_verdicts_by_condition"][run["condition"]][verdict] += 1
        accepted = {name: check(claim, row) for name, check in verifiers.items()}
        published = _published(row)
        reproduced = (
            accepted["Self-consistency (old rule)"]
            == published["Self-consistency (published)"]
        )
        result["old_rule_reproduces_published"][str(reproduced)] += 1
        label = row["correctness_label"]
        if label == "unverifiable":
            continue
        result["totals"]["causes"][label] += 1
        accepted["GPCS (new) says contradicted"] = verdict == CONTRADICTED
        for name, value in {**accepted, **published}.items():
            result["causes_accepted"][name][label] += value


def evaluate(runs: list[dict[str, Any]], embedder: CachedEmbedder) -> dict[str, Any]:
    """Score every run and count what each verifier accepts."""
    tables = ("quoted_values_accepted", "causes_accepted", "gpcs_verdicts_by_condition")
    result: dict[str, Any] = {
        name: collections.defaultdict(collections.Counter)
        for name in ("totals", *tables)
    }
    result["old_rule_reproduces_published"] = collections.Counter()
    for run in runs:
        verifiers = _verifiers(run, embedder)
        _add_quoted_values(run, verifiers, result)
        _add_published_claims(run, verifiers, result)
    return result


def _print(title: str, result: dict[str, Any]) -> None:
    print(f"\n=== {title}")
    for test, key in (
        ("quoted", "quoted_values_accepted"),
        ("causes", "causes_accepted"),
    ):
        total = result["totals"][test]
        print(f"\n{key} (accepted / total)")
        for name, counts in result[key].items():
            cells = "  ".join(f"{k} {counts[k]}/{n}" for k, n in total.items())
            print(f"  {name:32} {cells}")
    print("\nGPCS verdicts by context condition")
    for condition, counts in result["gpcs_verdicts_by_condition"].items():
        size = sum(counts.values())
        cells = "  ".join(f"{k} {v} ({v / size:.1%})" for k, v in counts.items())
        print(f"  {condition:8} {cells}")
    print(f"old rule = published: {dict(result['old_rule_reproduces_published'])}")


def main() -> None:
    """Run both splits and print the tables."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", help="also write the counts to this file")
    parser.add_argument("--split", choices=("development", "held-out"))
    args = parser.parse_args()

    scenarios = {scenario["id"]: scenario for scenario in load_scenarios()}
    runs = [_load_run(path, scenarios) for path in sorted(LOGS.glob("*.log.gz"))]
    incomplete = [run for run in runs if not run["complete"]]
    runs = [run for run in runs if run["complete"]]
    print(f"{len(runs)} runs used; {len(incomplete)} left out because the log does")
    print("not hold three LLM claim lists")
    embedder = CachedEmbedder()
    results = {}
    for split in ("development", "held-out"):
        if args.split in (None, split):
            chosen = [
                run
                for run in runs
                if (run["scenario"]["id"] in DEVELOPMENT_SCENARIOS)
                == (split == "development")
            ]
            results[split] = evaluate(chosen, embedder)
            _print(split, results[split])
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(results, handle, indent=2, default=dict)


if __name__ == "__main__":
    main()
