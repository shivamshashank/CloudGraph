# CloudGraph: the path to a published paper

Written 23 December 2026. This file is the plan from here to submission. Details of
what was broken and fixed are in [checklist.md](checklist.md). The design of the new
experiment is in [experiment 4](experiment-4-agents-openrca/README.md).

**Where we are, 27 December 2026:** steps 0 to 4 are done, and so are the practice rounds of
step 5: 27 incidents on DeepSeek Flash for $0.95. Hybrid was close to raw (83% against 91%)
at about half the cost, and the graph showed no clear benefit over plain search. See
[ITERATIONS.md](experiment-4-agents-openrca/ITERATIONS.md). Next: fix the size, freeze, run once.

---

## 1. Is this the right path?

**Yes, for a publishable paper. No, if the only acceptable outcome is "CloudGraph wins".**

| Question | Honest answer |
|---|---|
| Is the project useful? | Yes. Checking what LLM agents claim about failures is an open problem |
| Will the result be positive? | Unknown. Both earlier studies (36 and 18 scenarios) found no benefit from graph retrieval, but both had serious problems |
| Is there a fair reason it could be better now? | Yes. The old task named the faulty service and the graph had almost no links. Now the agents must find the service, and the graph has real links to follow |
| Can a negative result be published? | Yes, if the experiment is sound and explains why. It is harder to sell than a positive one |
| Will it be accepted? | Nobody can promise that. The steps below remove the most likely reasons for rejection |
| Is using Neo4j, Qdrant and five agents enough? | No. Those are tools. The paper needs a question, a fair test and a finding |

**We do not tune until it wins.** We may improve the system as much as we like before
the freeze in step 5. After that, the result stands.

---

## 2. What the paper says

**Question:** when LLM agents diagnose a cloud failure, does evidence from a service
graph help them find the real cause, and can their claims be checked automatically?

**What it can offer, whichever way the result goes:**

1. A test of graph evidence on 60 public incidents with known causes.
2. A finding that being connected says nothing about whether a failure spread (0.500,
   the same as guessing, in [experiment 3](experiment-3-propagation-pilot/README.md)).
3. A claim checker that rejects misquoted values, with its limits stated: it cannot
   confirm root causes.
4. A comparison of five agents against one LLM.
5. Open code, data and logs, so others can repeat it.

**Possible results, and the paper each one gives:**

| Result | Paper |
|---|---|
| Hybrid finds the cause more often | Graph evidence helps, and by how much |
| Hybrid is level with raw but uses far fewer tokens | Similar accuracy at lower cost. In experiment 1, hybrid used about half the input tokens of raw |
| No benefit | Why graph evidence does not help, and what simple checks achieve |
| One LLM matches five agents | Extra agents are not worth their cost here |

"Level with" needs care: 60 incidents can fail to show a difference that does exist.

---

## 3. What each part of CloudGraph does

| Part | Its job in the study | What we show in the paper |
|---|---|---|
| Neo4j | Holds services, their links, logs and metrics | A picture of one incident's graph, with the real failure path marked |
| Qdrant and embeddings | Finds evidence with a similar meaning | Search only against hybrid, to show what the graph adds |
| Five specialist agents | Read metrics, logs, deployments, service links and security | What each one found in one worked example |
| Main agent | Combines the findings into one diagnosis | Diagnosis scores per condition |
| GPCS | Checks each claim: supported, contradicted, not enough evidence | How many claims get each verdict, per condition |
| Self-consistency | Asks three times and compares the answers | Whether agreement is higher when the diagnosis is right |

---

## 4. The steps

### Step 0. Save the work

- [x] Commit the changes on `fix/experiment-validity`. Merged into `main` on 23 December 2026.
- [x] Keep `.DS_Store` and cache folders out of git. None are tracked.

### Step 1. Load the new incidents

- [x] Write a loader that turns one OpenRCA 2.0 incident into the project's scenario format (`services/api/scripts/build_openrca_scenarios.py`).
- [x] Store every service, and the real calls between services, in Neo4j (`services/api/app/demo/system_seeding.py`).
- [x] Store real log lines with their real times, including lines from after the fault.
- [x] Store the main metrics before and during the fault, for all services.
- [x] Choose the visible symptom with a fixed rule that never looks at the answer.
- [x] Test that the known cause, fault type and path never reach a scenario or the request sent to the agents.

**Result.** 439 of 455 incidents can be used. In the others users would notice nothing
(14) or there are no metrics (2). The cause is on a different service from the symptom
in 171 TrainTicket (without the tuning ones), 135 Hotel Reservation and 25 OpenTelemetry
Demo incidents, so 20 per system plus a trial is possible. (It was 26 before step 5 found
one whose faulty service left no evidence.) About 10 of those 25 lack logs from one window.

On the 98 usable tuning incidents, the true cause always has evidence, all 641 true
failure links are in the graph, and the symptom is on a page that really was affected
in 90. An incident has about 2,000 to 12,000 tokens of evidence.

### Step 2. Fix the agents

- [x] Give them the symptom, not the faulty service (`services/api/app/research/diagnosis.py`).
- [x] Remove hints such as "noisy neighbour" from the prompts.
- [x] Make the main agent return a named service, a fault type and a path.
- [x] Make the topology agent use the real service links. It gets only the links in its own evidence, because the full map would hand the graph to every condition.
- [x] Repeat the leak test on the finished prompts.
- [x] Keep failures visible: a failed agent or missing data must never look like a normal answer.

**Result.** The leak test covered all 588 prompts of the 98 tuning incidents. None
contains a fault name, case name or answer. It did find a hint in the symptom from step
1: in 44 incidents a page address, such as `/api/v1/routeservice/routes`, named a faulty
service. The symptom now says "Page 1" instead.

The agents and the single LLM get the same task, and evidence reads the same whichever
method found it. The specialists now use the temperature of the run. With no evidence
the specialists make no LLM call, so that condition is one call by the main agent. All
of this was tested with a stand-in LLM. No real model has been called.

### Step 3. Free check of the evidence, before paying

- [x] Make the graph change what is retrieved. It now changes the evidence in 89 of 98 tuning incidents (`services/api/app/retrieval/incident_evidence.py`).
- [x] Remove duplicates from the raw evidence.
- [x] Check what the search is asked. The symptom text alone is a poor question: from 20 lines on it finds the cause no more often than picking lines at random. Search now also ranks lines by how much they changed.
- [x] On the tuning incidents, check how often each method's evidence includes the true cause.
- [x] Compare hybrid with search only, at the same evidence size.
- [x] **Stop point:** if hybrid does not find the true cause more often, improve the retrieval first. The agents cannot use evidence they never receive.

**Result.** 98 tuning incidents, 20 lines each (about 600 tokens, against 9,700 for raw):

| Evidence | Includes the cause | Shows the cause joined to the symptom | True links shown |
|---|---|---|---|
| Search by meaning only (the old way) | 66 | 50 | 45% |
| Largest changes only | 95 | 45 | 54% |
| **Search only** (meaning and change) | 85 | 79 | 80% |
| **Hybrid** (the same, plus graph paths) | 84 | 81 | 82% |
| Raw (all lines) | 98 | 95 | 98% |

**The graph does not find the cause more often.** Ranking by change is what improved the
evidence, and it needs no graph. The graph only joins the picked services to the symptom:
2 more incidents, with a 95% interval of -2 to +6 points, so it may be nothing. Other ways
of using the graph, such as random walks and growing outwards from the symptom, did no
better on finding the cause. So:

- Hybrid and search only now rank in the same way, so a difference comes from the graph alone. Expect that difference to be small or zero.
- Hybrid against raw is still an open question: does a short, joined-up selection help the agents more than everything at once?
- Naming the service that changed most is right in about 60 of 98 incidents. The agents must beat that to be worth their cost.
- All tuning incidents are from TrainTicket. The other two systems were not checked, because their answers are kept for the main study.

### Step 4. Scoring and safety

- [x] Write the scoring script for right service, fault type, path and claims (`services/api/app/research/openrca_scoring.py`).
- [x] Add simple baselines: always name the service that got worse most, and name the symptom service.
- [x] Add DeepSeek V4 Pro (`deepseek-v4-pro`, now version 0813), with a longer timeout.
- [x] Add a spending cap, saved progress and resume.
- [x] Record the model version, settings, tokens and cost of every call.
- [x] Run the whole flow with the stand-in LLM. All tests pass.

**Result.** One command runs and scores the experiment with its own databases:
`experiment-4-agents-openrca/run.sh`. Every model call goes through a local gateway
(`llm_gateway.py`). It alone holds the key, writes down each call, and refuses a call
that could pass the cap. It was tested by hitting the cap in the middle of a run and
carrying on: the results were the same as without a stop. The code, prompts, incidents
and settings are locked for each results folder.

- **Two problems found before they cost money.** DeepSeek ignores the temperature when it thinks, and it thinks by default. It also cannot return the bare list that the claim extractor asked for, so every run would have failed after the diagnoses were paid for. Both are fixed.
- **The baseline to beat:** naming the service whose response time or errors rose most is right in 60 of 98 tuning incidents.
- **Three diagnoses per incident:** the score of an incident is the share that is right, so it counts once.
- **Raw is the expensive condition.** It uses about two thirds of all input tokens.

### Step 5. Trial with the real LLM, then freeze

- [x] Buy about $5 of credit. Put the key in the private `.env` file, never in chat or git.
- [x] Pick the 3 trial and 60 study incidents with a fixed script (`services/api/scripts/pick_openrca_incidents.py`). The lists are in `experiment-4-agents-openrca/incidents/`.
- [x] Dry run all 63 with the stand-in LLM, because the code cannot change once the study has started. All 315 runs finished without a failure.
- [x] Practice on 27 incidents outside the study with DeepSeek Flash, thinking off. Thinking was not tried: it costs several times more and ignores the temperature.
- [x] Read the wrong answers and fix what is broken.
- [x] Work out the real cost: about $2.00 for 60 incidents in all five conditions.
- [x] Decide the final number of incidents: 100, all five conditions on every one (decided 27 December 2026, before any of them was run). About $3.24. This cannot change after the main study starts.
- [ ] Add 40 incidents to the 60 by the same fixed rule, 20 from Hotel Reservation and 20 from TrainTicket. OpenTelemetry Demo has no more.
- [ ] Technical pilot on 10 incidents outside the study (`incidents/pilot-10.txt`, about $0.37).
- [ ] **Freeze** the code, prompts, incident list and scoring in one commit with a tag.

### Step 6. Main study

- [ ] Run the 100 incidents, once, outside DeepSeek's peak hours.
- [ ] Do not change anything while it runs. Rerun only technical failures, and report how many.
- [ ] Keep every log.

| Condition | What the agents get |
|---|---|
| None | Only the symptom |
| Raw | All the raw evidence |
| Search only | 40 lines picked by meaning and size of change, without the graph |
| Hybrid | 40 lines picked in the same way, joined to the symptom through the graph |
| One LLM | The hybrid evidence, but one LLM instead of six agents |

### Step 7. Analysis

- [ ] Main result: hybrid against raw on "right service", with a 95% interval.
- [ ] Second result: hybrid against search only. This is what shows whether the graph matters.
- [ ] Then: five agents against one LLM, tokens and cost, and claim verdicts.
- [ ] Break the results down by system and fault type, as description only.
- [ ] Study the failures: read at least 20 wrong diagnoses and group the reasons.

### Step 8. Write the paper

- [ ] Introduction: the problem and the question.
- [ ] Related work: OpenRCA 2.0, RCAEval, and recent work on wrong reasoning by RCA agents.
- [ ] System: a short description of CloudGraph with one diagram.
- [ ] Method: data, conditions, scores and what was fixed in advance.
- [ ] Results: one table for the main result, one worked example with its Neo4j graph.
- [ ] Discussion: why it worked or did not.
- [ ] Limits: one LLM, three systems, and an answer key partly built from traces.
- [ ] State openly that the earlier results had errors, and what changed.
- [ ] Describe any AI help with code or writing, as the journal asks.
- [ ] Ask your former Birmingham supervisor to read it. It is free and catches a lot.

### Step 9. Turn it into the final project

The goal is a positive result. If we get one, the new experiment becomes the main one
and the whole repository becomes the final project. See section 5 for the full flow.

- [ ] Tag the repository as it is now, so the old experiments can always be found.
- [ ] Make the new experiment (now folder 4) the main experiment.
- [ ] Keep the pilot (now folder 3) as the supporting study.
- [ ] Remove experiments 1 and 2 from the final version.
- [ ] Update everything that points to them: about 20 files, including the README, the docs, the test runbook and four scripts.
- [ ] Rewrite the README around the new result, with its figures and numbers.
- [ ] Run all tests and the reproduction script again after the clean-up.
- [ ] Remove the Claude co-author lines from the GitHub history (see below).
- [ ] Release it as the final version.

**Removing the Claude co-author lines.** Three commits on `main` carry a
"Co-Authored-By: Claude" line: `6be53d8`, `5d89c81` and `539f307`, all from August 2026.
Do this once, after all other work is committed and merged:

- [ ] Make a full backup of the repository.
- [ ] Pause the release workflow, because every push to `main` builds a new release.
- [ ] In a separate copy, delete only those three lines. Keep files, dates and author names.
- [ ] Check that the final code is identical to before.
- [ ] Force-push the cleaned `main` to GitHub, after a last confirmation.
- [ ] Move any open work onto the new `main`, and turn the release workflow back on.
- [ ] Do not merge the old branches again, or the lines come back.
- [ ] Check GitHub's contributor list after a day or two.

What to expect:

- Commit IDs change from `6be53d8` onwards, so old links to those commits will not match the new history.
- One merge commit loses its "Verified" badge.
- The originals stay reachable through old pull requests, up to 14 release tags and three old branches.
- Leave the university GitLab alone. It may be part of the assessed MSc work.
- This does not replace saying in the paper how AI was used (step 8).

### Step 10. Publish

- [ ] Correct the dissertation and preprint PDFs (checklist section 7).
- [ ] Zenodo, project: upload the final code, data and logs as a **new version** of the existing record (10.5281/zenodo.22142635).
- [ ] Zenodo, paper: upload it as a preprint. It gets a DOI and needs no endorsement.
- [ ] arXiv: ask your former supervisor whether they can endorse you. If not, Zenodo is enough.
- [ ] Submit to Empirical Software Engineering. Choose the subscription route, which has no fee.
- [ ] Answer the reviewers. A request for major changes is normal, not a rejection.

---

## 5. The flow to the final project

```mermaid
flowchart TD
    A["Build and fix the system"] --> B["Free check: does the evidence<br/>contain the true cause?"]
    B -->|No| A
    B -->|Yes| C["Trial: 3 incidents"]
    C -->|Problems found| A
    C -->|Works| D["Freeze code, prompts and rules"]
    D --> E["Main study: 60 new incidents, once"]
    E --> F{"Result?"}
    F -->|Positive| G["New experiment becomes the main one"]
    G --> H["Remove experiments 1 and 2,<br/>keep the pilot as support"]
    H --> I["Final project release"]
    I --> J["Zenodo, journal, and arXiv if endorsed"]
    F -->|Not positive| K["Study why it failed"]
    K --> L["Publish it as a negative result"]
    K --> M["Or improve it and test again<br/>on incidents never used before"]
    M --> D
```

**How we make the result better.** All improvement happens before the freeze: better
retrieval, better prompts, real service links and fewer agent mistakes. The loop at the
top of the chart can run as many times as needed.

**What the final project contains if the result is positive:**

| Now | In the final project |
|---|---|
| Experiment 1, the 18 old scenarios | Removed. Kept under the old git tag and the first Zenodo version |
| Experiment 2, the live demo | Removed. Kept under the old git tag |
| Experiment 3, the pilot | Supporting study |
| Experiment 4, five agents on new incidents | **Main experiment** |

**Removing is fine. Hiding is not.** The old results are already public on Zenodo and in
the dissertation, and a published Zenodo record stays online. So the paper and README
say in two or three sentences that earlier versions found no benefit from the graph,
that the setup had errors, and what was changed. This protects you if a reviewer or PhD
interviewer finds them.

If the main study is not positive and we test again, the paper reports both rounds.

---

## 6. What 60 incidents can show

Estimated by simulation, for hybrid against raw:

| Real improvement in "right service" | Chance 60 incidents show it | Chance 120 show it |
|---|---|---|
| 10 points | 25% | 51% |
| 15 points | 48% | 83% |
| 20 points | 70% | 96% |
| 25 points | 85% | 99% |

So 60 is enough for a large improvement, not a small one. If the trial shows the cost
is low, 120 is the stronger choice. Decide in step 5, before the main study.

---

## 7. Cost

Measured in a full dry run of the 63 chosen incidents with the stand-in LLM: 4,725 calls
and 10.5 million input tokens. The length of real answers is still a guess (500 to 1,000
tokens per call), so the trial has to confirm it. Thinking is off. With thinking on, it
costs several times more.

| | Off-peak | Peak |
|---|---|---|
| Trial, 3 incidents | under $1 | under $2 |
| Main study, 60 incidents | about $11 to $16 | about $22 to $31 |
| Main study, 120 incidents | about twice that | about twice that |
| Journal, Zenodo | $0 | $0 |

At the old speed, 60 incidents take roughly 24 hours of running, spread over several
sessions.

---

## 8. Target dates

These are targets, not promises. The startup and job plan runs until 31 January 2027.

| When | Goal |
|---|---|
| Early January | Steps 0 to 4 |
| Mid January | Step 5, trial and freeze |
| Late January | Step 6, main study |
| February | Steps 7 to 9 |
| March 2027 | Step 10: preprint on Zenodo, paper submitted |
| About June 2027 | First decision (the journal says most take under three months) |
| December 2027 | PhD applications, with the preprint and perhaps an accepted paper |

---

## 9. What reviewers will ask

| Likely question | Our answer |
|---|---|
| Did you choose the rules after seeing the results? | No. They were frozen and tagged first |
| Is the gain from the graph or just from search? | The "search only" condition separates them |
| Why five agents? | The "one LLM" condition tests that |
| Did the answer leak into the prompts? | An automatic test checks it |
| Is it better than a trivial rule? | Simple baselines are reported beside it |
| Does it work with other LLMs? | Not shown with one model. A second, cheaper model on some incidents would help |
| Can we repeat it? | Open data, open weights, code and logs |

---

## 10. Rules we keep

1. No result is hidden, including bad ones. Old experiments may leave the final version, but the paper mentions them.
2. No invented numbers, labels or evidence.
3. Trial and tuning incidents never count in the results.
4. The main study runs once per set of incidents.
5. The answer key never reaches a prompt.
6. Keys and passwords never go into git or chat.
