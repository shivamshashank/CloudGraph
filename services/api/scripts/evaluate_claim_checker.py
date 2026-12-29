"""Test the claim checker on claims whose truth is known. Calls no LLM.

    evaluate_claim_checker.py --data D --runs R [R ...] [--json out.json]

R is a folder that run_experiment.py wrote. A claim of the first try that names a
service and copies a recorded pair of values, before and after, is true. Copies of
it with one fact changed are false. A good checker accepts the first and rejects the
others. The claims are real; the changes are made here.

What the checker accepts is compared with three simpler rules: accept everything,
accept what names the service users complained about, and accept what came back in
the other two tries (self-consistency).

The checker's rules were written while reading the practice claims, so its result on
the practice rounds is optimistic. The result on the final incidents counts.
"""

import argparse
import collections
import json
import re
from pathlib import Path
from typing import Iterator

import _bootstrap  # noqa: F401  pylint: disable=unused-import
from sentence_transformers import SentenceTransformer

from app.research.experiment_runner import check_claims
from app.research.llm_gateway import read_lines
from app.research.self_consistency import _score_claim_recurrence
from app.services.embeddings import SentenceTransformerEmbedder

CHECKER, REPEATED = "claim checker", "self-consistency"
EVERYTHING, SYMPTOM = "accept everything", "names the symptom service"

_METRIC = re.compile(r"^metric (\S+)_[a-z]+(?:-\d+)?: mean (\S+) in .*?, (\S+) in the")
_CALL = re.compile(r"^call \[(\S+) -> (\S+)\]")
_CALL_PAIRS = (
    re.compile(r"([\d.]+)% failing before, ([\d.]+)% after"),
    re.compile(r"within (\S+) s before, (\S+) s after"),
)
_OPPOSITE = {
    "increased": "decreased",
    "rose": "fell",
    "jumped": "dropped",
    "spiked": "collapsed",
    "surged": "plummeted",
    "slowed": "sped up",
}
_OPPOSITE |= {new: old for old, new in _OPPOSITE.items()}


class KnownTexts:  # pylint: disable=too-few-public-methods
    """Embeds many texts at once, with the same model as the experiment."""

    def __init__(self, texts: set[str]) -> None:
        name = SentenceTransformerEmbedder().model_name
        ordered = sorted(texts)
        vectors = SentenceTransformer(name).encode(ordered, normalize_embeddings=True)
        self._known = {t: v.tolist() for t, v in zip(ordered, vectors)}

    def embed(self, text: str) -> list[float]:
        """The vector of one of the texts."""
        return self._known[text]


def recorded_pairs(scenario: dict) -> Iterator[tuple[tuple[str, ...], str, str]]:
    """(services, value before, value after) of every reading that changed."""
    for item in scenario["evidence"]:
        metric, call = _METRIC.match(item["text"]), _CALL.match(item["text"])
        found = []
        if metric:
            found = [((metric[1],), metric[2], metric[3])]
        elif call:
            pairs = [pattern.search(item["text"]) for pattern in _CALL_PAIRS]
            found = [(call.groups(), *pair.groups()) for pair in pairs if pair]
        for services, before, after in found:
            # A pair such as 0 and 1 could stand in a claim by accident.
            digits = max(len(re.sub(r"e.*|[.0]", "", v)) for v in (before, after))
            if before != after and digits >= 2:
                yield services, before, after


def _number(value: str) -> str:
    return rf"(?<![\d.]){re.escape(value)}(?!\.?\d)"


def _name(service: str) -> str:
    return rf"(?<![\w-]){re.escape(service)}(?![\w-])"


def false_copies(
    claim: str, services: tuple[str, ...], pair: tuple[str, str], others: list[str]
) -> dict[str, str]:
    """Copies of a true claim, each with one fact changed."""
    before, after = pair

    def swap(match: re.Match[str]) -> str:
        return after if match[0] == before else before

    copies = {
        "values swapped": re.sub(f"{_number(before)}|{_number(after)}", swap, claim)
    }
    if float(after):
        copies["wrong number"] = re.sub(
            _number(after), f"{float(after) * 1.5:.4g}", claim
        )
    for word, opposite in _OPPOSITE.items():
        if re.search(rf"\b{word}\b", claim):
            copies["opposite direction"] = re.sub(rf"\b{word}\b", opposite, claim)
            break
    free = [name for name in others if not re.search(_name(name), claim)]
    if free:
        copies["wrong service"] = re.sub(_name(services[-1]), free[0], claim)
    return {kind: text for kind, text in copies.items() if text != claim}


def cases(claims: list[str], scenario: dict) -> Iterator[tuple[str, str]]:
    """(kind, claim) for every claim that copies a recorded pair."""
    recorded = list(recorded_pairs(scenario))
    for claim in claims:
        if re.search(r"\b(?:not|no|only|other)\b", claim, re.IGNORECASE):
            continue  # wording that could make a correct pair untrue
        for services, before, after in recorded:
            if re.search(f"{_number(before)}.*{_number(after)}", claim) and all(
                re.search(_name(name), claim) for name in services
            ):
                # Not a service for which the same pair is recorded.
                same = {
                    n for s, b, a in recorded if (b, a) == (before, after) for n in s
                }
                others = [name for name in scenario["services"] if name not in same]
                yield "true", claim
                yield from false_copies(
                    claim, services, (before, after), others
                ).items()
                break


def claim_lists(folder: Path) -> dict[tuple[str, str], list[list[dict]]]:
    """(incident, condition) -> the claims of each try, from the saved calls."""
    found = collections.defaultdict(list)
    for call in read_lines(folder / "calls.jsonl"):
        prompt = call["request"]["messages"][-1]["content"]
        if "atomic factual claims" not in prompt or not call["answer"]:
            continue
        try:
            claims = json.loads(call["answer"]["content"])["claims"]
            texts = [{"text": " ".join(c["text"].split())} for c in claims]
        except (ValueError, KeyError, TypeError):
            continue
        found[call["incident"], call["condition"]].append(texts)
    return found


Work = tuple[dict, list[tuple[str, str]], list[list[dict]]]


def collect(data: Path, folders: list[Path]) -> list[Work]:
    """For each run with usable claims: its scenario, cases and other tries."""
    work = []
    for folder in folders:
        tries = claim_lists(folder)
        for run in read_lines(folder / "runs.jsonl"):
            path = data / "scenarios" / f"{run['incident']}.json"
            scenario = json.loads(path.read_text(encoding="utf-8"))
            found = list(cases([claim["text"] for claim in run["claims"]], scenario))
            if found:
                others = tries[run["incident"], run["condition"]][1:]
                work.append((scenario, found, others))
    return work


def evaluate(data: Path, folders: list[Path]) -> dict[str, dict[str, int]]:
    """Rule -> kind of claim -> how many it accepted. "total" has the totals."""
    work = collect(data, folders)
    texts = {text for _, found, _ in work for _, text in found}
    texts |= {c["text"] for _, _, others in work for claims in others for c in claims}
    embedder = KnownTexts(texts)
    accepted: dict = collections.defaultdict(collections.Counter)
    for scenario, found, others in work:
        claims = [{"id": "", "type": "", "text": text} for _, text in found]
        repeats, _ = _score_claim_recurrence(
            claims, others, embedder, scenario["services"]
        )
        symptom = re.compile(_name(scenario["target_service"]))
        for (kind, text), claim in zip(found, check_claims(repeats, scenario)):
            accepted["total"][kind] += 1
            accepted[CHECKER][kind] += claim["verdict"] == "supported"
            accepted[REPEATED][kind] += not claim["not_repeated"]
            accepted[EVERYTHING][kind] += 1
            accepted[SYMPTOM][kind] += bool(symptom.search(text))
    return {rule: dict(counts) for rule, counts in accepted.items()}


def main() -> None:
    """Print the table, and save it if asked."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    accepted = evaluate(args.data, args.runs)
    total = accepted.pop("total", {})
    if not total:
        raise SystemExit("no claim copies a recorded pair of values")
    print("Accepted, of all claims of that kind. Only the first column should be.")
    print(" | ".join(["rule".ljust(26), *total]))
    for rule, counts in accepted.items():
        cells = [
            f"{counts[kind]}/{number}".ljust(len(kind))
            for kind, number in total.items()
        ]
        print(" | ".join([rule.ljust(26), *cells]))
    if args.json:
        text = json.dumps({"total": total, "accepted": accepted}, indent=2)
        args.json.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
