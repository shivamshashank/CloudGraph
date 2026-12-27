"""Pick the incidents of the experiment by a fixed rule.

    pick_incidents.py --data D --split split.json --out incidents

Writes trial.txt (one per system), study.txt and, if asked, practice-02.txt and on.
No LLM result plays any part, and
the same data always gives the same lists. The rule reads the answers, to spread the
incidents over fault types, but prints only totals.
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


def pick(
    answers: dict[str, dict], per_system: int
) -> tuple[list[str], list[str], dict[str, int]]:
    """The trial, the study, and how many incidents each system has left over.

    The systems take turns in the study, so a study that stops early is balanced.
    """
    systems = collections.defaultdict(dict)
    for name, answer in answers.items():
        systems[answer["system"]][name] = answer
    orders = {system: in_order(group) for system, group in sorted(systems.items())}
    trial = [order[0] for order in orders.values()]
    rows = itertools.zip_longest(*(o[1 : per_system + 1] for o in orders.values()))
    study = [name for row in rows for name in row if name]
    left = {s: max(0, len(order) - 1 - per_system) for s, order in orders.items()}
    return trial, study, left


def practice(
    answers: dict[str, dict], per_system: int, rounds: int, size: int = 3
) -> list[list[str]]:
    """Rounds of incidents that are in neither the trial nor the study.

    One per system while they last, then from the system with the most left.
    """
    systems = collections.defaultdict(dict)
    for name, answer in answers.items():
        systems[answer["system"]][name] = answer
    left = {
        s: in_order(group)[1 + per_system :] for s, group in sorted(systems.items())
    }
    lists = []
    for _ in range(rounds):
        chosen = [names.pop(0) for names in left.values() if names][:size]
        while len(chosen) < size and any(left.values()):
            chosen.append(max(left.values(), key=len).pop(0))
        lists.append(chosen)
    return lists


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


def show(title: str, answers: list[dict]) -> None:
    """Print how many incidents there are per system and fault type."""
    print(f"{title}: {len(answers)} incidents")
    count = collections.Counter(
        (answer["system"], " and ".join(sorted({k for _, k in true_faults(answer)})))
        for answer in answers
    )
    for (system, kinds), number in sorted(count.items()):
        print(f"  {system:10} {number:3}  {kinds}")


def main() -> None:
    """Read the incidents, pick, and write the lists."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--per-system", type=int, default=20)
    parser.add_argument("--practice-rounds", type=int, default=0)
    args = parser.parse_args()

    split = json.loads(args.split.read_text(encoding="utf-8"))
    usable, refused = read_usable(args.data, split)
    trial, study, left = pick(usable, args.per_system)
    args.out.mkdir(parents=True, exist_ok=True)
    for title, names in (("trial", trial), ("study", study)):
        (args.out / f"{title}.txt").write_text("\n".join(names) + "\n", "utf-8")
        show(title, [usable[name] for name in names])
    print(f"left over: {left}")
    # The trial is round 1.
    lists = practice(usable, args.per_system, args.practice_rounds)
    for number, names in enumerate(lists, start=2):
        (args.out / f"practice-{number:02}.txt").write_text(
            "\n".join(names) + "\n", "utf-8"
        )
    for (system, reason), number in sorted(refused.items()):
        print(f"not used: {system:10} {number:3}  {reason}")


if __name__ == "__main__":
    main()
