# CloudGraph: one experiment, from clean-up to the final 100

Written 27 December 2026. This is the working list from here on. Tick a point only when its
"Done when" is true.

**Goal:** the repository contains one experiment, on the public OpenRCA 2.0 dataset. Every
incident is diagnosed with all five methods, and has one trace that shows every LLM request
and response.

**Order:** clean up, build the traces, run 3 incidents, run 10, freeze, run 100, write up.
The clean-up comes first because the final code must be the code that made the results.

## The three stages

| Stage | Incidents | Runs (5 methods) | LLM calls | Cost | Purpose |
|---|---|---|---|---|---|
| 1 | 3 | 15 | 225 | about $0.09 | Does the cleaned-up code work with the real LLM? |
| 2 | 10 | 50 | 750 | about $0.37 | Does it work on many fault types? |
| 3 | 100 | 500 | 7,500 | about $3.24 | The result |

With the $0.95 already spent on practice, the total is about **$4.65**. All on DeepSeek
Flash, outside its peak hours.

**No incident is used in two stages.** None of the 100 has ever been shown to an LLM.
OpenTelemetry Demo has only 25 usable incidents, and 20 of them are in the final 100. So
stages 1 and 2 each use one OpenTelemetry Demo incident from the practice rounds.

| System | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| Hotel Reservation | 1 | 2 | 40 |
| TrainTicket | 1 | 7 | 40 |
| OpenTelemetry Demo | 1 (seen in practice) | 1 (seen in practice) | 20 |

## Four commits

| Commit | Points | Paid? |
|---|---|---|
| 1. Clean up | Parts A, B and C (1 to 17) | No |
| 2. Text, results page and traces | Parts D and E (18 to 31), and the safety fixes (49) | No |
| 3. Stages 1 and 2, then freeze | Points 32 to 41 | About $0.46 |
| 4. The result | Points 42 to 48 | About $3.24 |

The safety fixes go into commit 2 because no code may change after the freeze. Points 50 to
54 need your decision or come after the four commits.

**Now, 27 December 2026:** commits 1 and 2 are done, and nothing in them called a paid LLM. Work
stops here until you say that stage 1 may start.

---

## Part A. Make it safe to remove things

- [x] **1. Mark the old state.** Tag the last commit that has experiments 1, 2 and 3.
  *Done when:* `git show` on the tag lists all three folders.
- [x] **2. Save the split file.** The picking script needs
  `experiment-3-propagation-pilot/split.json`, which says which incidents were used for
  tuning. Move it next to the incident lists.
  *Done when:* the script gives exactly the same 60 incidents as before.
- [x] **3. Replace the claim checker's test data.** `evaluate_verifiers.py` reads the logs of
  experiment 1. Build the same kind of test from OpenRCA records: true claims, and copies
  with one fact changed.
  *Done when:* it reports how many true and false claims are accepted, without an LLM.
- [x] **4. Carry over what is still open.** Copy the unfinished points of `checklist.md` and
  `path.md` into Part H, so nothing is lost when those files go.
  *Done when:* every open point there is here, or is struck out with a reason.

## Part B. Remove the old experiments

- [x] **5. Remove `experiment-1-benchmark/`** (RCAEval, 54 logs, results, traces).
- [x] **6. Remove `experiment-2-live-demo/`** (one fault in a live cluster).
- [x] **7. Remove `experiment-3-propagation-pilot/`**, after point 2.
- [x] **8. Rename `experiment-4-agents-openrca/` to `experiment/`.** No number is needed when
  there is only one. Update `.gitignore`, `.pre-commit-config.yaml` and `run.sh`.
- [x] **9. Sort the inside of `experiment/`:** `incidents/`, `practice/` (the 11 rounds done
  so far), `stage-1/`, `stage-2/` and `final/`.
  *Done when (5 to 9):* only `experiment/` is left, and a free run with the stand-in LLM works.

## Part C. Clean up the code

- [x] **10. Remove the RCAEval data and loaders:** `rcaeval_dataset.py`,
  `rcaeval_dataset_generated.json`, `datasets.py`, and the single-service part of `seeding.py`.
- [x] **11. Remove the old experiment scripts:** `build_rcaeval_dataset.py`,
  `build_claims_csv.py`, `label_claim_correctness.py` and `scripts/trace_scenario.py`.
- [x] **12. Remove the old benchmark code:** the parts of `evaluation.py`, `report_runner.py`,
  `routers/benchmark.py` and `routers/report.py` that only served experiment 1, with its
  made-up export scores. Keep what the live app and the new experiment use.
- [x] **13. Update the CLI.** `cloudgraph report` starts the old benchmark
  (`cmd/cloudgraph/report.go`). Remove it or point it to the new results.
- [x] **14. Rename files that say "openrca" only to tell them apart from the old ones,** where
  a plain name is clearer. Keep the dataset's name where it is about the dataset.
- [x] **15. Update the tests.** Remove tests of removed code. Move tests that still matter,
  such as isolation between incidents, to OpenRCA incidents.
- [x] **16. Search for leftovers.** Look for `rcaeval`, `experiment-1`, `experiment-2`,
  `experiment-3` and `experiment 4` in code, tests, docs and the UI.
  *Done when:* the only hits are this list, notes on the history and the practice logs.
- [x] **17. Run every check:** API tests, Go tests that are safe to run, linters, and the
  image build. Do not run `go test ./...` on the Mac: one test really uninstalls things.
  *Done when:* all pass, and the live app still starts and investigates.

## Part D. Update the text and the UI

- [x] **18. Rewrite `README.md`** around the one experiment: the question, the five methods,
  the dataset, how to repeat it. Leave the result table empty until stage 3.
- [x] **19. Update `docs/`:** `PROJECT_EXPLAINED.md`, `MECHANISMS.md`, `FORMULAS.md`,
  `docs/README.md`, the UI guide and the architecture figure. `VERIFICATION_FLOW.md` is now part
  of `MECHANISMS.md`.
- [x] **20. Update `research/` and `testing/`:** research questions, contributions, gaps, the
  runbook and `run_verification.sh`. The labelling policy is gone: nothing is labelled by hand any more.
- [x] **21. Write a short history note** (two or three sentences) in the README: earlier
  versions used RCAEval and found no benefit from the graph, the setup had errors, and
  where to find them (the tag and Zenodo). They are already public, so hiding them would
  look bad to a reviewer.
- [x] **22. Replace the benchmark page in the UI** with a page that shows the saved OpenRCA
  results. It must not start paid runs or show invented numbers.
- [x] **23. Remove `checklist.md` and `path.md`** once point 4 is done and the rest of their
  content is in this file or in `docs/`.

## Part E. One full trace per incident

- [x] **24. One file per incident,** such as `traces/orca-1424f1a7.md`, with all five methods
  in it. So 3, 10 and 100 incidents give 3, 10 and 100 traces.
- [x] **25. Start each trace with a summary:** system, what users noticed, true cause, and one
  table with the answer, score, calls, tokens and cost of each method.
- [x] **26. Show how the evidence was chosen:** the service graph of the incident, and the
  lines each method received.
- [x] **27. Show every LLM call in order,** by method and try: which agent, the full request,
  the full response, settings, time, tokens, cost and status. That is 75 calls per incident.
- [x] **28. Write repeated text once.** The five agents get the same evidence, so it is shown
  once per method and each request points to it. Nothing may be cut.
  *Done when:* a test rebuilds every request from the trace and it equals the logged one.
- [x] **29. Show the scoring and the claim checks:** the true answer next to each given
  answer, and every checked claim with its verdict and reason.
- [x] **30. Add an index page** with one row per incident: system, fault type, right or wrong
  per method, and a link to its trace.
- [x] **31. Store the raw logs compressed.** For 100 incidents they would be about 80 MB, and
  GitHub refuses files over 100 MB. Compressed, they are about 10 MB.
  *Done when (24 to 31):* the traces of a practice round are rebuilt in the new form and
  open well on GitHub, and no key or token is in them.

## Part F. The runs

### Stage 1: 3 incidents

- [ ] **32. Write the list:** `orca-2f93bcb0` (Hotel Reservation), `orca-d19c44e5`
  (TrainTicket) and `orca-aafcc2da` (OpenTelemetry Demo, seen in practice).
- [ ] **33. Add a test that no incident is in two stages,** and that none of the 100 is in any
  practice list.
- [ ] **34. Rehearse with the stand-in LLM** (free), then run with DeepSeek Flash. Limit: $0.30.
- [ ] **35. Check all 3 traces by hand:** 75 calls each, right scores, nothing missing.
  *Go on when:* 15 of 15 runs finished and no problem is open.

### Stage 2: 10 incidents

- [ ] **36. Run the 10 incidents of `pilot-10.txt`:** nine new ones with nine fault types, and
  one from practice. Limit: $0.60.
- [ ] **37. Read every wrong answer** and look for bugs. A wrong answer alone is not a bug.
- [ ] **38. If code has to change,** fix it, run all tests, and repeat the stage that showed
  the problem. Never use one of the 100 for this.
  *Go on when:* 50 of 50 runs finished, 10 traces are complete and no problem is open.

### Stage 3: 100 incidents

- [ ] **39. Pick the 40 extra incidents** with the same fixed rule: 20 from Hotel Reservation
  and 20 from TrainTicket. The 60 already picked stay the same.
- [ ] **40. Rehearse all 100 with the stand-in LLM** (free).
- [ ] **41. Freeze:** code, prompts, lists, scoring and the planned comparisons in one commit
  with a tag. After this, nothing changes until the run is finished.
- [ ] **42. Run the 100 incidents once.** Limit: $4.00. It should take about 4 to 5 hours. It
  waits during peak hours and carries on after a stop. Repeat only technical failures,
  and report how many there were.
- [ ] **43. Check the result:** 500 of 500 runs, 100 traces, and scores that come out the same
  when calculated again.

## Part G. The result

- [ ] **44. Fill in the final table,** whatever it shows: right service, right fault type,
  spread, tokens and cost for all five methods, and the simple rule without an LLM.
- [ ] **45. Report the three planned comparisons** with 95% intervals: hybrid against raw,
  hybrid against search, and five agents against one LLM.
- [ ] **46. Read at least 20 wrong answers** and group the reasons.
- [ ] **47. Put the result everywhere:** README, `docs/`, `research/`, the UI page and figures.
- [ ] **48. State the limits:** one LLM, three systems, only 20 OpenTelemetry Demo incidents,
  and an answer key partly built from the same call data.

## Part H. Safety, paper and publishing

Carried over from the old `checklist.md` and `path.md`. Everything else there is done, or was
about experiments that are gone.

### Safety of the live app (commit 2)

- [x] **49. Fix the open safety problems:**
  - The settings address returned the saved LLM key. It now only says that a key exists.
  - Any website could call the API, also to reset the graph. Now only the UI can. A reset
    keeps the settings.
  - The app used its own earlier answers as evidence.
  - Links between services were guessed from names, and pod updates needed a plugin.
  - Response time histograms were dropped without a word.
  - The UI showed 80% and 75% when no confidence existed, and did not escape text from logs.
  - One Go test really uninstalled things. It now uses stand-ins.

### Your decisions, and work after the four commits

- [ ] **50. Correct the dissertation and preprint PDFs** in the repository, or take them out.
  Only you can decide this. They still say "54 of 54 runs" and "zero fallbacks", and that the
  18 scenarios were not picked from a larger pool. They also leave out that the vector search
  never worked in those runs.
- [ ] **51. Write the paper and publish it:**
  - [ ] Problem and question.
  - [ ] Related work: OpenRCA 2.0, RCAEval, and wrong reasoning by diagnosis agents. Check every
    reference in `research/RESEARCH_GAPS.md` again.
  - [ ] The system in one diagram, the method, and what was fixed in advance.
  - [ ] Results: one main table and one worked example with its graph.
  - [ ] Why it worked or not, and the limits.
  - [ ] Say openly that earlier results had errors, and what changed.
  - [ ] Describe AI help with code and writing, as the journal asks.
  - [ ] Ask your former supervisor to read it, and whether they can endorse you for arXiv.
  - [ ] Zenodo: code, logs and data as a **new version** of record 10.5281/zenodo.22142635, and
    the paper as a preprint. This needs no endorsement.
  - [ ] Submit to Empirical Software Engineering, on the subscription route without a fee.
- [ ] **52. Merge to `main`** when you say so. Every push to `main` publishes a new release,
  so merge once, at the end.
- [ ] **53. Remove the Claude co-author lines** from the GitHub history, once, after the merge.
  Three commits have one: `6be53d8`, `5d89c81` and `539f307`.
  - [ ] Make a full backup and pause the release workflow.
  - [ ] In a separate copy, delete only those lines. Check that the code is identical.
  - [ ] Force-push `main` after a last confirmation from you.
  - [ ] Move open work onto the new `main`, never merge the old branches, and turn releases on again.
  - Commit ids change from `6be53d8` on. The old ones stay reachable through old pull requests,
    release tags and branches. Leave the university GitLab alone.
- [ ] **54. Try what was never tested:** the Helm chart on a real cluster, Discover Cluster and
  Reset Topology in the browser, and live Prometheus, Loki and Tempo.

## The paper, whichever way it goes

| Result | What the paper says |
|---|---|
| Hybrid finds the cause more often than raw | The graph selection helps, and by how much |
| Hybrid is level with raw | Similar accuracy at about half the cost |
| Hybrid is level with search | Selection helps, the graph does not |
| One LLM is level with the team | More agents are not worth their cost here |

"Level" needs care: with 100 incidents, a difference below about 7 points can stay hidden.

| Reviewers will ask | Answer |
|---|---|
| Were the rules chosen after seeing the results? | No, they were frozen and tagged first |
| Is the gain from the graph or from search? | The search method separates them |
| Did the answer leak into a prompt? | A test checks every prompt |
| Is it better than a trivial rule? | Two simple rules are reported beside it |
| Does it hold for other LLMs? | Not shown |

| When | Goal |
|---|---|
| January 2027 | The 100 incidents and the result |
| February 2027 | Paper written |
| March 2027 | Preprint on Zenodo, paper submitted |
| December 2027 | PhD applications |

---

## Rules while working

1. Commit after each part, on the branch `feature/openrca-agents-experiment`. Push only when
   you say so.
2. Ask before each paid stage. The runner stops at its limit by itself.
3. The true answers are used only for picking and scoring, never in a prompt.
4. The 100 are run once, and the result is reported either way.

## What we lose by removing experiment 3

It showed that two services being connected says nothing about whether a failure spread
between them (0.500, the same as guessing). It is one of the findings planned for the paper.
After the removal it is only in the tag from point 1. If the paper should still use it, it
has to be cited from there.
