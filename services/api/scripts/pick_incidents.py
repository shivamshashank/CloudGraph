"""Pick the incidents of the experiment by a fixed rule.

    pick_incidents.py --data D --split split.json --used used_in_practice.txt \\
        --out incidents.txt

No LLM result plays any part, and the same data always gives the same list. The rule
reads the answers, to spread the incidents over fault types, but prints only totals.
"""

import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path

import _bootstrap  # noqa: F401  pylint: disable=unused-import

from app.research.scoring import true_faults

# Fixed before the first pick. The old name stays: another one would change every list.
SEED = "cloudgraph-experiment-4"
# OpenTelemetry Demo has no more that were never used.
SIZES = {"hs": 50, "otel-demo": 20, "ts": 50}


def why_not(scenario: dict, answer: dict) -> str | None:
    """Why an incident cannot be used, or None if it can."""
    causes = {service for service, _ in true_faults(answer)}
    if scenario["target_service"] in causes:
        return "the symptom is on the faulty service"
    if not causes <= set(scenario["services"]):
        return "the faulty service left no evidence"
    if not answer["service_edges"]:
        return "the answer has no path"
    return None


def _draw(*parts: str) -> str:
    """A fixed random number for these parts."""
    return hashlib.sha256("/".join((SEED, *parts)).encode()).hexdigest()


def in_order(answers: dict[str, dict]) -> list[str]:
    """All incidents of one system, in the order they are to be used.

    The fault types take turns, so rare ones are not lost among the common ones.
    Within a type, services that were picked least go first, then chance decides.
    Asking for more incidents only adds to the end of the list.
    """
    groups = collections.defaultdict(list)
    for name, answer in answers.items():
        kinds = {kind for _, kind in true_faults(answer)}
        groups[kinds.pop() if len(kinds) == 1 else "several"].append(name)
    used = collections.Counter()
    order = []
    while groups:
        for kind in sorted(groups, key=_draw):
            name = min(
                groups[kind],
                key=lambda n: (
                    sum(used[service] for service, _ in true_faults(answers[n])),
                    _draw(n),
                ),
            )
            groups[kind].remove(name)
            if not groups[kind]:
                del groups[kind]
            used.update(service for service, _ in true_faults(answers[name]))
            order.append(name)
    return order


def pick(answers: dict[str, dict], sizes: dict[str, int], used: set[str]) -> list[str]:
    """The study, without the incidents that were used in practice.

    The systems take turns, so every phase of the study is as balanced as it can be.
    """
    systems = collections.defaultdict(dict)
    for name, answer in answers.items():
        systems[answer["system"]][name] = answer
    chosen = []
    for system, size in sorted(sizes.items()):
        unseen = [name for name in in_order(systems[system]) if name not in used]
        if len(unseen) < size:
            raise SystemExit(f"{system} has only {len(unseen)} unused incidents")
        chosen.append(unseen[:size])
    return [name for row in itertools.zip_longest(*chosen) for name in row if name]


def read_usable(data: Path, split: dict[str, str]) -> tuple[dict, collections.Counter]:
    """The answers of the incidents that can be used, and why the others cannot."""
    answers = json.loads((data / "answers.json").read_text(encoding="utf-8"))
    usable, refused = {}, collections.Counter()
    for name, answer in answers.items():
        path = data / "scenarios" / f"{name}.json"
        if split[answer["case"]] == "dev":
            reason = "used for tuning"
        elif not path.exists():
            reason = "no usable scenario"
        else:
            reason = why_not(json.loads(path.read_text(encoding="utf-8")), answer)
        if reason:
            refused[answer["system"], reason] += 1
        else:
            usable[name] = answer
    return usable, refused


def main() -> None:
    """Read the incidents, pick, and write the list."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--used", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    split = json.loads(args.split.read_text(encoding="utf-8"))
    usable, refused = read_usable(args.data, split)
    used = set(args.used.read_text(encoding="utf-8").split())
    study = pick(usable, SIZES, used)
    args.out.write_text("\n".join(study) + "\n", encoding="utf-8")
    print(f"{len(study)} incidents")
    count = collections.Counter(
        (
            usable[n]["system"],
            " and ".join(sorted({k for _, k in true_faults(usable[n])})),
        )
        for n in study
    )
    for (system, kinds), number in sorted(count.items()):
        print(f"  {system:10} {number:3}  {kinds}")
    for (system, reason), number in sorted(refused.items()):
        print(f"not used: {system:10} {number:3}  {reason}")


if __name__ == "__main__":
    main()
