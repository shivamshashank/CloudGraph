"""Write one readable page per run of experiment 4.

    trace_openrca.py --data D --out R

Reads what run_openrca.py saved in R and writes R/traces: what the agents were
shown, what each of them answered, the final diagnosis, and whether it was right.
It calls no model and changes no result.
"""

import argparse
import collections
import json
from pathlib import Path

import _bootstrap  # noqa: F401  pylint: disable=unused-import

from app.research.llm_gateway import read_lines
from app.research.openrca_scoring import score_diagnosis, true_faults


def role_of(call: dict) -> str:
    """Which part of the system made a call."""
    system, prompt = (m["content"] for m in call["request"]["messages"])
    if "atomic factual claims" in prompt:
        return "claim extractor"
    if "specialist" in system:
        return system.split("You are a ")[1].split(" specialist")[0] + " agent"
    return "single LLM" if call["condition"] == "single" else "main agent"


def _causes(diagnosis: dict) -> str:
    return ", ".join(
        f"{cause['service']} ({cause['fault_type']})"
        for cause in diagnosis["root_causes"]
    )


def _call_lines(call: dict) -> list[str]:
    usage = call["usage"] or {}
    answer = (call["answer"] or {}).get("content") or f"no answer: {call['error']}"
    return [
        f"**{role_of(call)}** at {call['time'][11:19]}: {call['seconds']} s, "
        f"{usage.get('prompt_tokens', 0)} tokens in "
        f"({usage.get('prompt_cache_hit_tokens', 0)} cached), "
        f"{usage.get('completion_tokens', 0)} out, ${call['cost']:.5f}, "
        f"status {call['status']}, {call['finish_reason']}",
        "",
        "```json",
        answer.strip(),
        "```",
        "",
    ]


def _table(run: dict, answer: dict) -> list[str]:
    lines = ["| Try | Said | Right service | Right fault type |", "|---|---|---|---|"]
    for number, tried in enumerate(run["diagnoses"], start=1):
        said = tried["diagnosis"]
        scores = score_diagnosis(said, answer)
        service, kind = (
            "yes" if scores[name] else "no"
            for name in ("right_service", "right_fault_type")
        )
        lines.append(f"| {number} | {_causes(said)} | {service} | {kind} |")
    return lines


def page(run: dict, calls: list[dict], scenario: dict, answer: dict) -> str:
    """The trace of one run."""
    truth = ", ".join(f"{s} ({k})" for s, k in sorted(true_faults(answer)))
    lines = [
        f"# {run['incident']}, {run['condition']}",
        "",
        f"- System: {answer['system']}",
        f"- True cause: {truth}",
        f"- Cost: ${sum(call['cost'] for call in calls):.4f} for {len(calls)} calls, "
        f"{run['seconds']} s",
        "",
        *_table(run, answer),
    ]
    lines += ["", "## What users noticed", "", scenario["query"], ""]
    lines += [f"## Evidence shown ({len(run['evidence'])} lines)", "", "```text"]
    lines += [*(run["evidence"] or ["none"]), "```", ""]
    tries = 1
    lines += ["## Try 1", ""]
    diagnosing = [call for call in calls if role_of(call) != "claim extractor"]
    for place, call in enumerate(diagnosing):
        lines += _call_lines(call)
        last = role_of(call) in ("main agent", "single LLM")
        if last and place < len(diagnosing) - 1:
            tries += 1
            lines += [f"## Try {tries}", ""]
    lines += [
        "## Claims of the first try",
        "",
        "| Verdict | Claim | Why |",
        "|---|---|---|",
    ]
    for claim in run["claims"]:
        cells = (claim["verdict"], claim["text"], claim["reason"])
        lines.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    """Write a page per run and an index."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    answers = json.loads((args.data / "answers.json").read_text(encoding="utf-8"))
    calls = collections.defaultdict(list)
    for call in read_lines(args.out / "calls.jsonl"):
        calls[call["incident"], call["condition"]].append(call)
    folder = args.out / "traces"
    folder.mkdir(exist_ok=True)
    index = ["# Traces", "", "| Incident | System | Condition | Right service | True |"]
    index.append("|---|---|---|---|---|")
    for run in read_lines(args.out / "runs.jsonl"):
        name, answer = run["incident"], answers[run["incident"]]
        path = args.data / "scenarios" / f"{name}.json"
        scenario = json.loads(path.read_text(encoding="utf-8"))
        file = f"{name}-{run['condition']}.md"
        text = page(run, calls[name, run["condition"]], scenario, answer)
        (folder / file).write_text(text, encoding="utf-8")
        right = [
            score_diagnosis(d["diagnosis"], answer)["right_service"]
            for d in run["diagnoses"]
        ]
        index.append(
            f"| {name} | {answer['system']} | [{run['condition']}]({file}) "
            f"| {sum(right):.0f} of {len(right)} "
            f"| {', '.join(sorted(s for s, _ in true_faults(answer)))} |"
        )
    (folder / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(index) - 4} traces in {folder}")


if __name__ == "__main__":
    main()
