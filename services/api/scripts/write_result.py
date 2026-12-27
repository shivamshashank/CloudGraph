"""Write the result page of the experiment: README.md in the results folder.

    write_result.py --out experiment/results

Reads settings.json, summary.json and scores.csv. The page shows the result so far and
how it changed from phase to phase. Nothing on it is typed in by hand.
"""

import argparse
import csv
import json
from pathlib import Path
from statistics import fmean
from typing import Iterable

import _bootstrap  # noqa: F401  pylint: disable=unused-import

from app.research.scoring import COMPARISONS, difference

# Incidents in total after each phase. Fixed before the first one.
PHASES = (3, 12, 24, 48, 84, 120)
METHODS = {
    "none": "None",
    "raw": "Raw",
    "search": "Search",
    "hybrid": "Hybrid",
    "single": "One LLM",
}
SYSTEMS = {
    "hs": "Hotel Reservation",
    "otel-demo": "OpenTelemetry Demo",
    "ts": "TrainTicket",
}


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    lines = [head, ["---"] * len(head), *rows]
    return ["| " + " | ".join(line) + " |" for line in lines] + [""]


def _share(values: list[float]) -> str:
    return f"{100 * fmean(values):.0f}%" if values else ""


def _gap(result: dict) -> str:
    low, high = (100 * value for value in result["interval_95"])
    return f"{100 * result['difference']:+.0f} points ({low:+.0f} to {high:+.0f})"


def _right(rows: list[dict], names: Iterable[str]) -> dict[str, dict[str, float]]:
    """method -> incident -> share of its tries with the right service."""
    found: dict[str, dict[str, float]] = {method: {} for method in METHODS}
    for row in rows:
        if row["incident"] in names:
            found[row["condition"]][row["incident"]] = float(row["right_service"])
    return found


def _intro(settings: dict, summary: dict) -> list[str]:
    size, final = len(settings["incidents"]), PHASES[-1]
    if size == final:
        lines = [f"# Result: {size} incidents", ""]
    else:
        lines = [
            f"# Result so far: {size} of {final} incidents",
            "",
            f"**This is a preview.** Only the table with {final} incidents is the "
            "result. With few incidents, one answer changes a lot.",
            "",
        ]
    if settings["stand_in"]:
        lines += ["**A rehearsal without a real LLM. The numbers mean nothing.**", ""]
    if summary["runs_missing"]:
        lines += [f"**{summary['runs_missing']} runs are missing.**", ""]
    return lines + [
        f"Model: {settings['model']}. Cost so far: ${summary['total_cost']:.2f}. "
        f"Failed runs that were repeated: {summary['failed_attempts']}.",
        "",
        "[Every incident with its full trace](traces/README.md) · "
        "[all scores](scores.csv) · [how it works](../README.md)",
        "",
    ]


def _methods(summary: dict) -> list[str]:
    table = [
        [
            METHODS[method],
            _share([found["right_service"]]),
            _share([found["right_fault_type"]]),
            f"${found['cost_per_incident']:.4f}",
        ]
        for method, found in sorted(
            summary["conditions"].items(), key=lambda item: list(METHODS).index(item[0])
        )
    ]
    rule = summary["baselines_right_service"]["most worsened service"]
    table.append(["Simple rule, no LLM", _share([rule]), "", "$0"])
    head = ["Method", "Right service", "Right service and fault", "Cost per incident"]
    return ["## All incidents so far", "", *_table(head, table)]


def _phases(names: list[str], rows: list[dict]) -> list[str]:
    table = []
    for number, size in enumerate(PHASES, start=1):
        right = _right(rows, names[:size])
        cells = [""] * (len(METHODS) + 1)
        if all(len(found) == size for found in right.values()):
            cells = [_share(list(found.values())) for found in right.values()]
            cells.append(_gap(difference(right["hybrid"], right["raw"])))
        table.append([str(number), str(size), *cells])
    head = ["Phase", "Incidents", *METHODS.values(), "Hybrid minus raw (95% interval)"]
    text = ["## How it changed", "", "Share with the right service.", ""]
    return text + _table(head, table)


def _comparisons(found: dict) -> list[str]:
    table = [
        [title[0].upper() + title[1:], _gap(found[title])]
        for title, _, _ in COMPARISONS
        if title in found
    ]
    text = ["## The three planned comparisons", "", "On the right service.", ""]
    return text + _table(["Comparison", "Difference (95% interval)"], table)


def _by_system(rows: list[dict]) -> list[str]:
    table = []
    for system, title in SYSTEMS.items():
        inside = {row["incident"] for row in rows if row["system"] == system}
        if inside:
            right = _right(rows, inside)
            shares = [_share(list(found.values())) for found in right.values()]
            table.append([title, str(len(inside)), *shares])
    text = ["## By system", "", "Share with the right service.", ""]
    return text + _table(["System", "Incidents", *METHODS.values()], table)


def page(settings: dict, summary: dict, rows: list[dict]) -> str:
    """The whole page."""
    lines = [
        *_intro(settings, summary),
        *_methods(summary),
        *_phases(settings["incidents"], rows),
        *_comparisons(summary["right_service_comparisons"]),
        *_by_system(rows),
    ]
    return "\n".join(lines)


def main() -> None:
    """Write the page."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    folder = parser.parse_args().out
    settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    with (folder / "scores.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    text = page(settings, summary, rows)
    (folder / "README.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {folder / 'README.md'}")


if __name__ == "__main__":
    main()
