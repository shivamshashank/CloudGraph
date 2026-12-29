#!/bin/bash
# Runs the experiment with its own Neo4j and Qdrant. Only Docker is needed.
#
#   ./run.sh <results folder> <incident list> <cap in dollars> [more options]
#   ./run.sh rehearsal incidents.txt 1 --first 3 --stand-in     (free, no real LLM)
#   ./run.sh results incidents.txt 0.30 --first 3               (phase 1)
#
# With a larger --first, new incidents are added to the same folder. The cap is for
# everything in the folder together, not for one phase.
#
# Run the same command again to carry on after a stop. The key is read from
# DEEPSEEK_API_KEY in the .env file at the top of the repository.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
out=${1:?results folder} list=${2:?incident list} cap=${3:?cap in dollars}
shift 3
# Set another name to run two at the same time.
name=${EXPERIMENT_NAME:-cg-experiment}
image=cloudgraph-experiment

if [ -f "$root/.env" ]; then
  DEEPSEEK_API_KEY=$(sed -n 's/^DEEPSEEK_API_KEY=//p' "$root/.env" | tr -d "\"'\r")
  export DEEPSEEK_API_KEY
fi
commit=$(git -C "$root" rev-parse HEAD)
[ -z "$(git -C "$root" status --porcelain)" ] || commit="$commit with changes"

cleanup() {
  # -v: without it, every run leaves 0.5 GB of database files behind.
  docker rm -f -v "$name-neo4j" "$name-qdrant" "$name-image" >/dev/null 2>&1 || true
  docker network rm "$name" >/dev/null 2>&1 || true
}
trap cleanup EXIT
cleanup

docker build -q -t "$image" "$root/services/api" >/dev/null
# A stopped container keeps the image. Docker or Kubernetes may clear unused ones
# when the disk is nearly full, also between two steps of this script.
docker create --name "$name-image" "$image" true >/dev/null
docker network create "$name" >/dev/null
docker run -d --name "$name-neo4j" --network "$name" -e NEO4J_AUTH=none \
  neo4j:5.18.0-community >/dev/null
docker run -d --name "$name-qdrant" --network "$name" qdrant/qdrant:v1.18.2 >/dev/null
tries=0
until docker exec "$name-neo4j" cypher-shell "RETURN 1" >/dev/null 2>&1; do
  tries=$((tries + 1))
  if [ "$tries" -gt 60 ]; then
    echo "STOPPED: Neo4j does not start. Is Docker's disk full? (docker system df)" >&2
    exit 1
  fi
  sleep 2
done

in_container() {
  docker run --rm --network "$name" -w /tmp \
    -e DEEPSEEK_API_KEY -e CLOUDGRAPH_GIT_COMMIT="$commit" -e HF_HUB_OFFLINE=1 \
    -e NEO4J_AUTH=none -e NEO4J_URI="bolt://$name-neo4j:7687" \
    -e QDRANT_HOST="$name-qdrant" \
    -v "$root/services:/repo/services:ro" -v "$here:/exp" \
    "$image" python "/repo/services/api/scripts/$script" "$@"
}
script=run_experiment.py
in_container run --data /exp/data --out "/exp/$out" --incidents "/exp/$list" \
  --cap "$cap" "$@"
in_container score --data /exp/data --out "/exp/$out"
script=write_traces.py
in_container --data /exp/data --out "/exp/$out"
script=write_result.py
in_container --out "/exp/$out"
script=run_experiment.py
in_container pack --data /exp/data --out "/exp/$out"
