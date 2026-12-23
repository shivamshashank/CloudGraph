# Testing

**Full Linux-server-to-report walkthrough, every command, exact paths:**
[`END_TO_END_RUNBOOK.md`](./END_TO_END_RUNBOOK.md).

Three kinds of testing this project needs, kept separate because they
answer different questions and run on different timescales:

- **`intensive/`** — manual/exploratory testing against a live cluster.
  Numbered scripts, each doing one thing:
  - `00_check_prereqs.sh` — cluster reachable, API healthy, LLM provider
    connected. Run this first; everything else assumes it passed.
  - `01_apply_incidents.sh` — deploys real broken pods (5 distinct failure
    modes — ImagePullBackOff, CrashLoopBackOff, OOMKilled,
    CreateContainerConfigError, a failing liveness probe) so there's
    something genuine for "Run AI Diagnosis" or the discovery pipeline to
    actually investigate.
  - `02_verify_incidents.sh` — confirms the incidents are actually visible
    to CloudGraph (triggers discovery, checks the graph), not just that
    `kubectl apply` succeeded, then prints exactly what to click in the UI.
  - `03_teardown_incidents.sh` — deletes them.

- **`report/`** — generating CloudGraph's core research report: the
  GPCS-vs-self-consistency comparison, context-condition ablation, and
  neuro-symbolic retrieval detail (`research/NOVEL_CONTRIBUTIONS.md`
  Contributions 2-3; see
  narrative account) — the actual result
  this is all for, now real data in `experiment-1-benchmark/`. How to run it:
  - **`cloudgraph report`** — works from any machine that can reach the
    CloudGraph API, including an `install.sh`-only install with no local
    source checkout. Drives the API's background-job endpoints over HTTP,
    saves each run to `~/.cloudgraph/reports/report-<timestamp>/`.
  - Run it in batches with `--limit` and `--offset`. The report job's state is
    in memory only, so a crash loses the current batch. There is no merge script
    in this repository: combine the saved batches yourself.

- **`verify/`** — confirms the *analysis* layer over already-collected
  data is reproducible, not just that it ran once:
  - `run_verification.sh` — runs the research module test suite, rebuilds
    `claims.csv` from the raw run logs with
    `services/api/scripts/build_claims_csv.py`, regenerates the figures with
    `experiment-1-benchmark/scripts/make_figures.py`, and diffs both against
    the committed copies. Any difference is a hard failure: it means a
    published artefact no longer follows from the evidence it rests on. This
    is the project's honesty guardrail — that every figure and table must be
    regenerable by re-running a script — made concrete and checkable.

`intensive/`, `cloudgraph report` and `verify/` all expect
the full stack (Neo4j, Qdrant, investigation-engine, agent-orchestrator,
api) already running and reachable — none of them starts it for you.

## Quick reference

```bash
# --- intensive/ ---
testing/intensive/00_check_prereqs.sh                  # cluster + API + LLM provider reachable
testing/intensive/01_apply_incidents.sh --list          # see available demo incidents
testing/intensive/01_apply_incidents.sh                 # apply all of them (or one by name, e.g. crashloop)
testing/intensive/02_verify_incidents.sh                # confirm visible to CloudGraph, print UI instructions
testing/intensive/03_teardown_incidents.sh              # tear them down

# --- report/ ---
cloudgraph report --limit 3          # pilot, verifies the pipeline works
cloudgraph report --limit 5 --offset 0   # batch 1 of 5, primary path (no local checkout needed)
# results saved to ~/.cloudgraph/reports/report-<timestamp>/ per run


# --- verify/ ---
testing/verify/run_verification.sh   # tests pass + claims.csv/figures regenerate from the raw logs
```
