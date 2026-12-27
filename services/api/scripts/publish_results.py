"""Put the result of the final study on the results page of the UI.

    publish_results.py --out experiment/results [--page services/ui/static/results.json]

Copies numbers from summary.json and scores.csv and calculates nothing. It refuses a
practice round, a rehearsal and an unfinished study, so the page can only ever show
the real result.
"""

import argparse
import csv
import json
from pathlib import Path

from _bootstrap import REPO_ROOT

from app.research.experiment_runner import CONDITIONS

FINAL_SIZE = 120
TRACES = (
    "https://github.com/shivamshashank/CloudGraph/blob/main/experiment/results/traces/"
)


def collect(out: Path) -> dict:
    """What the page shows."""
    settings = json.loads((out / "settings.json").read_text(encoding="utf-8"))
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    if settings["stand_in"] or summary["stand_in"]:
        raise SystemExit("this is a rehearsal without a real LLM")
    if summary["runs_missing"]:
        raise SystemExit(f"{summary['runs_missing']} runs are missing")
    size = len(settings["incidents"])
    if size != FINAL_SIZE or set(settings["conditions"]) != set(CONDITIONS):
        raise SystemExit(
            f"this is not the final study: {FINAL_SIZE} incidents, all methods"
        )
    incidents: dict[str, dict] = {}
    with (out / "scores.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            incident = incidents.setdefault(
                row["incident"],
                {
                    "id": row["incident"],
                    "system": row["system"],
                    "faults": row["faults"],
                    "right_service": {},
                },
            )
            incident["right_service"][row["condition"]] = float(row["right_service"])
    return {
        "model": settings["model"],
        "started": settings["phases"][0]["started"],
        "total_cost": summary["total_cost"],
        "methods": {name: summary["conditions"][name] for name in CONDITIONS},
        "comparisons": summary["right_service_comparisons"],
        "simple_rules": summary["baselines_right_service"],
        "traces": TRACES,
        "incidents": list(incidents.values()),
    }


def main() -> None:
    """Write the file the page reads."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    page = REPO_ROOT / "services" / "ui" / "static" / "results.json"
    parser.add_argument("--page", type=Path, default=page)
    args = parser.parse_args()
    text = json.dumps(collect(args.out), indent=1)
    args.page.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {args.page}")


if __name__ == "__main__":
    main()
