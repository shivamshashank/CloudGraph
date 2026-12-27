# CloudGraph checklist

Tested: 21 and 23 December 2026. Code: `main` at `a0f595d`.

**How it was tested.** Your real modules ran in Docker against real Neo4j and Qdrant, with all 18 scenarios. The LLM was a local stand-in with fixed answers, so no paid model was called. This tests the code. It says nothing about how good a real model's answers are.

**Progress, 23 December 2026:** sections 2 and 7 are fixed on the branch `fix/experiment-validity`, and section 4 except one item. Several items from sections 3 and 5 are fixed too. Ticked items were tested. The summary table and line numbers describe `main` before the fixes. The published numbers still come from the old code.

**Status words**

- **Works**: I ran it and it passed.
- **Broken**: I ran it and it failed.
- **Read only**: found by reading the code or the saved results, not by running it.
- **Not tested**: nobody should assume it works.

---

## 1. Summary

| Part | Status | Main result |
|---|---|---|
| Embeddings | Works | Real 384-number vectors, stored correctly for all 18 scenarios |
| Qdrant from `docker-compose.yml` | **Broken** | Every search is rejected (404) and the code silently uses a local file |
| Qdrant 1.18.2 (the Helm version) | Works | Real vector search, no errors, all 18 scenarios |
| Graph seeding | Works, with false facts | 26 logs per scenario stored, but statuses and a commit are invented |
| Hybrid search | Works | Metrics from the faulty service reach the top 5 in all 18 scenarios |
| Scenario isolation | **Broken** | The check passes with foreign data present |
| "None" context condition | **Broken** | Still receives all 26 symptoms |
| Five agents and consensus | Partly broken | They run, but failures and missing data look like normal answers |
| Claim extraction | Works, fails silently | Falls back to splitting sentences without saying so |
| GPCS | **Broken** | Accepts false claims, rejects true evidence |
| Self-consistency | **Broken** | Treats opposite claims as the same claim |
| Python tests | Works, very slow | All 135 pass on `main`, but they miss every bug below |
| Go CLI tests | Works | Pass in a container. Do not run them on your Mac (see 5.1) |
| Helm chart | Lint and render only | Not deployed |
| UI in a browser | Not tested | |

---

## 2. Fix first: these make the experiment invalid

### 2.1 Qdrant

- [x] Change `qdrant/qdrant:v1.8.4` to `v1.18.2` in `deployments/docker-compose.yml:25`. The client is 1.18.0 (`services/api/requirements.txt:11`) and the old server rejects its search calls. Every search worked on 1.18.2.
- [x] Replace the `curl` healthcheck at `deployments/docker-compose.yml:33`. The Qdrant image has no `curl`, so it can never pass.
- [x] Make a failed search stop an experiment run. Today it logs a warning and returns nothing (`services/api/app/database/qdrant.py:137`), then a local file answers instead (`services/api/app/services/semantic_store.py:164-192`).
- [x] Do the same if the embedding model cannot load. Today it silently switches to hashed vectors (`semantic_store.py:88-92`).

### 2.2 Isolation between scenarios

- [x] Check the collection that is actually used. `scripts/trace_scenario.py` (which made the published runs) and the benchmark page wrote to `evidence` (`semantic_store.py:54`), but the check looks in `evidence_eval`. `cloudgraph report` did use `evidence_eval`, but never switched the live app back. The check now reads the collection in use, and fails if it cannot look (`services/api/app/demo/seeding.py`).
- [x] Add a `scenario_id` filter to the keyword query (`services/api/app/services/graphrag_search.py:226-250`). A foreign pod I planted came back in a scenario's search.
- [x] Pass `scenario_id` into the GPCS graph lookup (`services/api/app/research/gpcs.py:399`).
- [x] Make seeding errors fatal in evaluation runs. They were only logged (`seeding.py:286`, `:350`).
- [ ] Do not use the live app while a report or benchmark runs in the same API process. For that time, its evidence also goes to the evaluation collection.

### 2.3 A real "no context" condition

- [x] Stop sending `observed_symptoms` when the condition is "none" (`services/api/app/research/self_consistency.py:121`). All 26 symptoms were in that prompt.
- [x] Stop agents reading Neo4j directly. **Design choice to confirm:** in all three conditions, agents now get only the service name plus what retrieval returned. In "none" they get no evidence at all.
- [x] Remove `is_benchmark` and `rcaeval-NN` from prompts. One RAW sample contained them 236 and 576 times.

### 2.4 Invented facts

- [x] Remove the hardcoded pod status `Failed` (`seeding.py:174`, `self_consistency.py:119`), deployment status `Degraded` (`seeding.py:189`), log level `ERROR` (`seeding.py:244`) and the made-up commit (`seeding.py:214`). None come from the dataset. The invented host node and deployment are gone too.
- [x] The benchmark graph now holds only a pod, a service, logs and one metric, so there is almost no real topology for graph retrieval to use. Add service-to-service links if the dataset has them. Done for the OpenRCA 2.0 incidents. The old RCAEval scenarios are unchanged.
- [x] Log timestamps are still made up (60 seconds apart). Use the real ones. Done for the OpenRCA 2.0 incidents only.

### 2.5 Failures that look like results

- [x] Return an error when the engine crashes. All five specialists were lost and the answer was still labelled `llm` (`services/agent-orchestrator/main.py:482-538`). The two services now answer 500 and 502.
- [x] Reply when the engine returns anything but 200. That case sends no response (`services/agent-orchestrator/main.py:456`). *Read only.*
- [x] Flag each specialist that fell back to rules (`services/investigation-engine/main.py:219`).
- [x] Flag claim extraction that fell back to sentence splitting (`gpcs.py:179`, `:266`).
- [x] Do not report 0% unsupported when scoring crashes (`services/api/app/main.py:364-365`). *Read only.*

### 2.6 GPCS never searched in the published runs (found while fixing)

- [x] `scripts/trace_scenario.py` passed GPCS the search *module*, not the search *function*. Every search failed and the error was hidden. In all 54 logs, all 404 claims that scored above zero have the fixed graph value 0.7500.

I rescored the same 1,950 claims with search working. This needed no LLM:

| | Claims supported | Correct claims accepted | Wrong claims accepted |
|---|---|---|---|
| Published | 404 | 5 of 36 | 5 of 57 |
| Search working | 408 | 6 of 36 | 9 of 57 |

**So this bug does not explain the negative result.** GPCS needed the redesign in section 4.

---

## 3. The five agents

- [x] **No data reported as "normal".** Monitoring says metrics are "within normal operational limits" at 0.8 confidence for a pod that does not exist (`services/investigation-engine/main.py:432`). It should say "no data".
- [x] **Security agent fires on a name.** The keyword `auth` matches `ts-auth-service` (`:799`). It fired in 6 scenarios, but only 2 had real credential words.
- [x] **A pod is its own noisy neighbour.** The query does not exclude the pod itself (`:709-714`), which pushes answers towards "noisy neighbour".
- [x] **Leading prompts.** The topology prompt asks for noisy neighbours (`:736`), and similar hints appear in the security and consensus prompts. *Read only.*
- [x] **Temperature.** The five specialists always used 0.1. They now use the temperature of the run. Before, only the consensus step used 0.8, so self-consistency samples varied less than the write-up implies.

**What works:** specialist findings reach the consensus step, the three context conditions send different prompts, and the correct answer does not leak into them. When the LLM fails completely, a self-consistency run retries three times and then stops with an error.

---

## 4. The two scoring methods

### 4.1 GPCS

Results for `rcaeval-03`, a CPU fault on `ts-order-service`:

| Claim | True? | Old GPCS | New GPCS |
|---|---|---|---|
| ts-order-service CPU mean jumped from 5.289 to 37.52 | Yes | Supported | Supported |
| CPU mean jumped from 5.289 to 37.52 | Yes | **Unsupported** | Supported |
| The CPU metric line, copied word for word | Yes | **Unsupported** | Supported |
| CPU saturation is the root cause | Yes | **Unsupported** | Not enough evidence (by design, see 4.3) |
| ts-order-service CPU dropped to zero | No | **Supported** | Contradicted |
| ts-order-service was destroyed by a meteor | No | **Supported** | Not enough evidence |
| Pod ts-order-service is healthy and has no problems | No | **Supported** | Not enough evidence |
| node-worker-01 ran out of disk | No | **Supported** | Not enough evidence |
| The moon is made of cheese | No | Unsupported | Not enough evidence |

**Why the old one failed:** a claim that named a known service got a fixed 0.75 from the graph lookup. Nothing checked what the claim *said*.

- [x] Compare each claim with the evidence: supported, contradicted or not enough evidence, with explicit number and direction checks (`claim_verifier.py`).
- [x] Describe the published GPCS as an entity-match score. The docs now separate the old formula from the new check.
- [x] Recognise names such as `carts` and `catalogue`. Names now come from the evidence.
- [x] Ignore upper and lower case when matching names.
- [x] The 0.30 cut-off, the weights adding up to 1.05 and evidence age no longer apply: GPCS does not use them. The benchmark's hybrid retrieval already measures age from the incident time.
- [x] Stop swallowing search errors.
- [x] **Never mark a root-cause claim as supported.** It can still be contradicted if the blamed resource did not rise. See 4.3.
- [ ] Fix two misread phrases, "more than doubled (~2.35x)" and "I/O starvation". Both give a wrong "contradicted". Not fixed yet, because they were found in the held-out half.

### 4.2 Self-consistency

| Pair | Similarity | Old rule | New rule |
|---|---|---|---|
| "CPU saturation caused the failure" / "did **not** cause the failure" | 0.959 | Same | Conflict |
| "CPU rose sharply on carts" / "CPU **dropped** sharply on carts" | 0.839 | Same | Conflict |
| "CPU rose from 5.289 to 37.52" / "5.289 to 6.1" | 0.772 | Different | Different |

- [x] A repeated claim must now also agree on service, metric, direction, numbers and negation.

### 4.3 Did it help?

Rescored on the published claims, with no LLM calls. The rules were adjusted on nine scenarios; these numbers are from the other nine. Two of the 54 runs are left out because their logs do not hold three LLM claim lists.

| Accepted | True quoted values | False copies of them | Correct causes | Wrong causes |
|---|---|---|---|---|
| GPCS, new | 85/101 | 0/353 | 0/13 | 0/43 |
| GPCS, first version of the new check | 85/101 | 0/353 | 1/13 | 9/43 |
| Self-consistency, new | 69/101 | 8/353 | 5/13 | 18/43 |
| Self-consistency, old rule | 72/101 | 209/353 | 5/13 | 19/43 |
| Baseline: similar to a record | 90/101 | 310/353 | 3/13 | 8/43 |
| Baseline: names the service | 56/101 | 158/353 | 4/13 | 14/43 |

- **Measurements: yes.** Both methods now reject almost all misquoted values.
- **Root causes: no.** Neither method tells correct causes from wrong ones, and neither beats the baselines. The first version of the new GPCS accepted 9 of 43 wrong causes, because the resource with the largest rise is often not the injected fault. It now accepts none, right or wrong. That is a design decision made after seeing this result, not evidence of accuracy.
- **Coverage is low.** About 85% of held-out claims get "not enough evidence".
- **The false copies are made by a script**, and the true claims were picked because they quote a record. This test suits GPCS. The public benchmark in section 8 step 5 is the fairer test.

---

## 5. Safety and product problems

- [ ] **5.1 Dangerous test.** `cmd/cloudgraph/uninstall_test.go` runs the real `helm uninstall` and `kubectl delete namespace`. Do not run `go test ./...` on your Mac until those commands are faked.
- [ ] **5.2 API key exposed.** `GET /api/v1/settings` returns the saved LLM key in plain text with no login (`services/api/app/routers/settings.py:11-29`). Confirmed with a dummy key.
- [ ] **5.3 Open reset.** `POST /api/v1/demo/reset` deletes the whole graph, including saved settings, with no login (`services/api/app/main.py:653`). Any website may call the API (`:80`). Both confirmed.
- [ ] **5.4 Made-up accuracy numbers.** The page no longer shows them before a run, but "Export" still hands out hardcoded scores such as 0.83 (`services/api/app/routers/benchmark.py:24-80`, `:419`). Remove them.
- [ ] **5.5 Default confidence.** The UI shows 80% and 75% when no confidence exists (`services/ui/static/diagnosis.js:184-189`). *Read only.*
- [ ] **5.6 Unescaped HTML** in the same page (`diagnosis.js:191` onward). *Read only.*
- [x] **5.7 Tests that look frozen.** Six Python tests each run the full benchmark. With no agent service running, retry waits alone take about 11 minutes per test (`services/api/app/research/evaluation.py:310-311`). Set the wait to 0 in tests: both files then finish in about a minute. I did this in a copy and changed no assertions.
- [ ] **5.8 Add tests for the bugs in sections 2 to 4.** Done for section 2 (`services/api/tests/test_experiment_validity.py`) and section 4 (`test_claim_verifier.py`, `test_gpcs.py`, `test_self_consistency.py`). All 135 tests pass today while those bugs exist.

**Found on 25 December by running the whole system on fresh databases with a stand-in LLM.** None of these touch experiment 4: it builds its own service links and checks claims only against the incident's own records.

- [ ] **5.9 The app treats its own answers as evidence.** Each diagnosis is saved and made searchable (`services/api/app/main.py`, `_investigate_pod`). The next one then marks a claim as "Supported" by quoting the earlier AI answer. After a few runs the real log line dropped out of the top 5 search results. Leave saved incidents out of the evidence.
- [ ] **5.10 Service links from traces are wrong.** Only one span is kept per trace (`services/api/app/adapters/tempo.py`), so real links are missed. The code then guesses from names and added a false link, frontend to payment (`graph_constructor.py:83-105`). The real calls were frontend to cart to payment. The OTLP route also builds no links by itself.
- [ ] **5.11 Pod status updates fail without the APOC plugin.** `POST /api/v1/telemetry/pods/status` returns error 500 (`graph_constructor.py:118`). Docker Compose turns APOC on; the Helm chart does not. Use Neo4j's own `randomUUID()`.
- [ ] **5.12 OTLP histograms are dropped silently.** The sender gets "success" but nothing is stored. Latency is usually sent this way.

---

## 6. Data and experiment

All from the saved results, not rerun.

- [x] Select log lines from **after** the fault (done for the OpenRCA 2.0 incidents). The first 12 chosen are from about 60 seconds before it (`N_LOG_OBSERVATIONS`, `services/api/scripts/build_rcaeval_dataset.py:83`).
- [ ] Fix or drop scenarios whose key metric is missing: `rcaeval-07` (disk), `rcaeval-15` (memory) and `rcaeval-08` (disk is 0).
- [ ] Get reliable labels. Only 93 of 1,950 claims have one, set by text patterns. Plan: use OpenRCA 2.0, which has labels already (section 8 step 5).
- [ ] Run each case several times. There is one run per case now, with no statistics.
- [ ] Add simple baselines, including "does the claim name the right service?". That rule alone predicts 98.6% of GPCS verdicts.
- [ ] Report diagnosis accuracy: 12 of 54 were strictly correct, 4 of 18 in every condition.

---

## 7. Correct these statements before anyone reads them

- [x] "Stricter in 54/54 runs" is really **51/54** (`README.md:197`, `README.md:400`, `docs/PROJECT_EXPLAINED.md:712`).
- [x] "Zero fallbacks or timeouts" is false: the logs show at least 2 (`README.md:198`, `:222`, `experiment-1-benchmark/README.md:8`, `experiment-1-benchmark/results/MANIFEST.json:126`, and the dissertation).
- [x] The commit "was rejected as the root cause in every scenario" is false: it was blamed in 7 of 18 RAW runs (`research/README.md:22`).
- [x] Disclose the 36-scenario study on the branch `research/corrected-36-scenario-evaluation` (done in the README and results files).
- [ ] **Only you can do this:** correct the dissertation and preprint PDFs. They still say 54/54, zero fallbacks, and that the 18 scenarios were not picked from a larger pool. Also disclose 2.6.
- [x] "No host-cluster data reaches any prompt" (`experiment-1-benchmark/results/MANIFEST.json:151`) cannot be promised while 2.2 is broken.
- [x] The runbook and README refer to four scripts that are not in the repo: `run_report_batched.sh`, `merge_reports.py`, `run_matched_compute_control.py` and `generate_research_report.py`.

---

## 8. Order of work

1. Section 7: correct the false statements. Quick, and it protects you whatever happens next.
2. Section 2: make the experiment valid, with a test for each fix.
3. Section 3: fix the agents.
4. Section 4: redesign both scoring methods. **Done, except the open item in 4.1.**
5. Pilot on public labels instead of hand-labelling: can telemetry tell true failure-spread links from false ones? No LLM. **Done, and it did not meet its own pass rule**: the new check led the best simple checker by 0.026 on TrainTicket and 0.077 on Hotel Reservation, and needed 0.05 on both ([experiment 3](experiment-3-propagation-pilot/README.md)).
6. Run the fixed five-agent system on new incidents: 3 as a trial, then 60 ([plan](experiment-4-agents-openrca/README.md)). The pilot does not justify a study of the link check itself, so this tests the agents, not that check.
7. Section 5: before showing the live demo to anyone. Do 5.1 before running Go tests.

**Be ready for this:** fixing the code may still give a negative result. That would then be a trustworthy one.

---

## 9. Not tested yet

- Real LLM answers, and a full 54-run evaluation.
- Deploying the Helm chart to a cluster.
- The Discover Cluster, Reset Topology and Run Benchmark buttons. The pages themselves, diagnosis and search were tried in a browser on 25 December and work.
- Live Prometheus, Loki and Tempo data. Those three Go checks skip outside a cluster, yet the test still reports a pass.
- The extra commit on `fix/ingestion-pipeline` (`b2f2cc0`), which is not on `main`. It also creates Qdrant collections if Qdrant starts late, so consider merging it.
