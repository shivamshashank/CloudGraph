# CloudGraph: the path to a published paper

Written 23 December 2026. This file is the plan from here to submission. Details of
what was broken and fixed are in [checklist.md](checklist.md). The design of the new
experiment is in [experiment 4](experiment-4-agents-openrca/README.md).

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

- [ ] Review the changes on `fix/experiment-validity` and commit them.
- [ ] Remove `.DS_Store` and cache folders from anything that gets published.

### Step 1. Load the new incidents

- [ ] Write a loader that turns one OpenRCA 2.0 incident into the project's scenario format.
- [ ] Store every service, and the real calls between services, in Neo4j.
- [ ] Store real log lines with their real times, including lines from after the fault.
- [ ] Store the main metrics before and during the fault, for all services.
- [ ] Choose the visible symptom with a fixed rule that never looks at the answer.
- [ ] Test that the known cause, fault type and path never reach a prompt.

### Step 2. Fix the agents

- [ ] Give them the symptom, not the faulty service.
- [ ] Remove hints such as "noisy neighbour" from the prompts.
- [ ] Make the main agent return a named service, a fault type and a path.
- [ ] Make the topology agent use the real service links.
- [ ] Keep failures visible: a failed agent or missing data must never look like a normal answer.

### Step 3. Free check of the evidence, before paying

- [ ] On the 100 tuning incidents, check how often each method's evidence includes the true cause.
- [ ] Compare hybrid with search only, at the same evidence size.
- [ ] **Stop point:** if hybrid does not find the true cause more often, improve the retrieval first. The agents cannot use evidence they never receive.

### Step 4. Scoring and safety

- [ ] Write the scoring script for right service, fault type, path and claims.
- [ ] Add simple baselines: always name the service with the largest change, and name the symptom service.
- [ ] Add DeepSeek V4 Pro (`DeepSeek-V4-Pro-0813`), with a longer timeout.
- [ ] Add a spending cap, saved progress and resume.
- [ ] Record the model version, settings, tokens and cost of every call.
- [ ] Run the whole flow with the stand-in LLM. All tests must pass.

### Step 5. Trial with the real LLM, then freeze

- [ ] Buy about $10 of credit. Put the key in the private `.env` file, never in chat or git.
- [ ] Run 3 incidents, one per system.
- [ ] Read every answer by hand and fix what is broken.
- [ ] Work out the real cost per run.
- [ ] Decide the final number of incidents. This cannot change after the main study starts.
- [ ] **Freeze** the code, prompts, incident list and scoring in one commit with a tag.

### Step 6. Main study

- [ ] Run 60 new incidents, once, outside DeepSeek's peak hours.
- [ ] Do not change anything while it runs. Rerun only technical failures, and report how many.
- [ ] Keep every log.

| Condition | What the agents get |
|---|---|
| None | Only the symptom |
| Raw | All the raw evidence |
| Search only | Evidence found by meaning, without the graph |
| Hybrid | Evidence found through the graph and search |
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

Estimated from token use in experiment 1. New incidents may need more.

| | Off-peak | Peak |
|---|---|---|
| Trial, 3 incidents | about $2 | about $3 |
| Main study, 60 incidents | about $30 | about $60 |
| Main study, 120 incidents | about $60 | about $120 |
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
