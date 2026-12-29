"""Run and score the experiment (see experiment/README.md).

    run_experiment.py run   --data D --out R --incidents list.txt --cap 5
    run_experiment.py score --data D --out R

run needs Neo4j and Qdrant, and DEEPSEEK_API_KEY unless --stand-in is given. It
never opens the answers. score reads the saved runs and the answers, and calls no
model.
"""

import argparse
import collections
import csv
import hashlib
import importlib.metadata
import json
import logging
import os
import sys
from pathlib import Path

import _bootstrap  # noqa: F401  pylint: disable=unused-import

from app.research import scoring
from app.research.llm_gateway import (
    PRICES,
    Gateway,
    ModelSettings,
    deepseek,
    pack,
    read_lines,
    stand_in,
)
from app.research.experiment_runner import (
    CONDITIONS,
    ExperimentStopped,
    check_settings,
    code_fingerprint,
    run_experiment,
)
from app.services.semantic_store import EvidenceUnavailableError


def load_incidents(data: Path, wanted: list[str]) -> list[dict]:
    """The scenarios with these ids, in this order."""
    if len(set(wanted)) != len(wanted):
        raise SystemExit("the list of incidents has repeats")
    return [
        json.loads((data / "scenarios" / f"{name}.json").read_text(encoding="utf-8"))
        for name in wanted
    ]


def _hash(scenario: dict) -> str:
    return hashlib.sha256(json.dumps(scenario, sort_keys=True).encode()).hexdigest()


def run(args) -> int:
    """Run what is missing."""
    names = args.incidents.read_text(encoding="utf-8").split()
    if args.first:
        if args.first > len(names):
            raise SystemExit(f"the list has only {len(names)} incidents")
        names = names[: args.first]
    scenarios = load_incidents(args.data, names)
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not args.stand_in and not key:
        raise SystemExit("DEEPSEEK_API_KEY is not set")
    model = ModelSettings(args.model, args.thinking, args.max_tokens)
    args.out.mkdir(parents=True, exist_ok=True)
    options = {
        "samples": args.samples,
        "temperature": args.temperature,
        "conditions": args.conditions,
    }
    try:
        check_settings(
            args.out,
            {
                **vars(model),
                **options,
                "stand_in": args.stand_in,
                "incidents": names,
                "evidence_sha256": {s["id"]: _hash(s) for s in scenarios},
                "versions": {p: importlib.metadata.version(p) for p in _PACKAGES},
                "code_sha256": code_fingerprint(),
                "git_commit": os.environ.get("CLOUDGRAPH_GIT_COMMIT", "unknown"),
                "prices": PRICES[args.model],
            },
        )
        upstream = stand_in if args.stand_in else deepseek(key)
        gateway = Gateway(upstream, model, args.cap, args.out / "calls.jsonl")
        options["allow_peak"] = args.allow_peak or args.stand_in
        missing = run_experiment(args.out, scenarios, gateway, options)
    except (ExperimentStopped, EvidenceUnavailableError) as exc:
        print(f"STOPPED: {exc}\nRun the same command again to carry on.")
        return 1
    print(f"{missing} runs missing. ${gateway.spent:.4f} spent in total.")
    return 1 if missing else 0


def add_up(calls: list[dict]) -> dict:
    """(incident, condition) -> what its calls used, failed attempts included."""
    used = collections.defaultdict(lambda: {"cost": 0.0, "tokens": 0, "calls": 0})
    for call in calls:
        total = used[call["incident"], call["condition"]]
        usage = call["usage"] or {}
        total["cost"] += call["cost"]
        total["calls"] += 1
        for name in ("prompt_tokens", "completion_tokens"):
            total["tokens"] += usage.get(name) or 0
    return used


def score(args) -> int:  # pylint: disable=too-many-locals
    """Write scores.csv and summary.json, and print the summary."""
    answers = json.loads((args.data / "answers.json").read_text(encoding="utf-8"))
    settings = json.loads((args.out / "settings.json").read_text(encoding="utf-8"))
    calls = read_lines(args.out / "calls.jsonl")
    used = add_up(calls)
    rows, table = [], []
    for item in read_lines(args.out / "runs.jsonl"):
        answer = answers[item["incident"]]
        scores = scoring.score_run(item, answer)
        first = scoring.score_diagnosis(item["diagnoses"][0]["diagnosis"], answer)
        right = bool(first["right_service"])
        spent = used[item["incident"], item["condition"]]
        rows.append({**item, **spent, "scores": scores, "first_is_right": right})
        table.append(
            {
                "incident": item["incident"],
                "system": answer["system"],
                "faults": " ".join(sorted({t for _, t in scoring.true_faults(answer)})),
                "condition": item["condition"],
                **scores,
                **spent,
            }
        )
    if not rows:
        raise SystemExit("there are no finished runs to score")
    baselines = {
        scenario["id"]: scoring.baseline_scores(scenario, answers[scenario["id"]])
        for scenario in load_incidents(args.data, settings["incidents"])
    }
    summary = {
        "stand_in": settings["stand_in"],
        "runs_missing": len(settings["incidents"]) * len(settings["conditions"])
        - len(rows),
        "failed_attempts": len(read_lines(args.out / "failures.jsonl")),
        "models_seen": sorted({str(call["model"]) for call in calls}),
        "fingerprints_seen": sorted({str(call["fingerprint"]) for call in calls}),
        "total_cost": round(sum(call["cost"] for call in calls), 4),
        **scoring.summarise(rows, baselines),
    }
    with (args.out / "scores.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    text = json.dumps(summary, indent=2)
    (args.out / "summary.json").write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


def pack_logs(args) -> int:
    """Compress the raw logs. Reading them and carrying on still work."""
    for name in ("calls", "runs"):
        pack(args.out / f"{name}.jsonl")
    return 0


def main() -> int:
    """Read the arguments and do it."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    parts = {"run": run, "score": score, "pack": pack_logs}
    for name, function in parts.items():
        command = commands.add_parser(name)
        command.set_defaults(function=function)
        command.add_argument("--data", type=Path, required=True)
        command.add_argument("--out", type=Path, required=True)
        if name != "run":
            continue
        command.add_argument("--incidents", type=Path, required=True)
        command.add_argument("--first", type=int, help="only this many of the list")
        command.add_argument("--cap", type=float, required=True, help="dollars")
        command.add_argument("--stand-in", action="store_true", help="no real LLM")
        command.add_argument("--allow-peak", action="store_true")
        command.add_argument("--model", choices=sorted(PRICES), default=_MODEL.model)
        command.add_argument(
            "--thinking", choices=("off", "low", "high", "max"), default="off"
        )
        command.add_argument("--max-tokens", type=int, default=_MODEL.max_tokens)
        command.add_argument("--samples", type=int, default=3)
        command.add_argument("--temperature", type=float, default=0.8)
        command.add_argument(
            "--conditions", nargs="+", choices=CONDITIONS, default=list(CONDITIONS)
        )
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s")
    # Neo4j warns on every query about properties that no node has.
    logging.getLogger("neo4j.notifications").setLevel(logging.ERROR)
    return args.function(args)


_MODEL = ModelSettings()
# They decide which evidence is found. The image does not pin all of them.
_PACKAGES = ("sentence-transformers", "tokenizers", "torch", "transformers", "numpy")

if __name__ == "__main__":
    sys.exit(main())
