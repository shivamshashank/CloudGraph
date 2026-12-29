#!/usr/bin/env bash
#
# Shows that the saved results follow from the saved LLM calls. No LLM is called.
#
# It takes only the raw logs, calculates the scores, writes the result page and the traces
# again, and compares them with the files in the repository. Only Docker is needed, and
# experiment/data (see experiment/README.md for how to build it).
#
# Usage:  testing/verify/run_verification.sh [results folder ...]
#         Without a folder it checks experiment/results.
# Exit:   0 = everything is the same, 1 = something differs

set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
image=cloudgraph-experiment

folders=("$@")
if [[ $# -eq 0 ]]; then
  if [[ ! -f "$repo/experiment/results/settings.json" ]]; then
    echo "There are no results yet: experiment/results is empty."
    exit 0
  fi
  folders=(experiment/results)
fi
if [[ ! -f "$repo/experiment/data/answers.json" ]]; then
  echo "experiment/data is missing. Build it first, see experiment/README.md." >&2
  exit 1
fi

docker build -q -t "$image" "$repo/services/api" >/dev/null
docker run --rm --network none -e HF_HUB_OFFLINE=1 -v "$repo:/repo:ro" -w /repo \
  "$image" bash -c '
    failed=0
    check() {
      new=$(mktemp -d)
      cp "$1"/settings.json "$1"/*.jsonl* "$new"
      if python services/api/scripts/run_experiment.py score \
           --data experiment/data --out "$new" >"$new/log" 2>&1 &&
         python services/api/scripts/write_traces.py \
           --data experiment/data --out "$new" >>"$new/log" 2>&1 &&
         python services/api/scripts/write_result.py --out "$new" >>"$new/log" 2>&1 &&
         diff "$1/README.md" "$new/README.md" &&
         diff "$1/scores.csv" "$new/scores.csv" &&
         diff "$1/summary.json" "$new/summary.json" &&
         diff -r "$1/traces" "$new/traces" >"$new/diff"; then
        echo "same     $1"
      else
        echo "DIFFERS  $1"
        tail -n 5 "$new/log"
        [ ! -s "$new/diff" ] || head -n 10 "$new/diff"
        return 1
      fi
    }
    for folder in "$@"; do
      check "$folder" & jobs+=($!)
      # Four at a time.
      [ $((${#jobs[@]} % 4)) -ne 0 ] || wait -n || true
    done
    for job in "${jobs[@]}"; do wait "$job" || failed=1; done
    exit $failed
  ' verify "${folders[@]}"
