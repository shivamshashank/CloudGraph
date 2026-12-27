# The experiment: five agents on public incidents

**Status, 27 December 2026: the practice rounds with a real LLM (DeepSeek Flash) are done.
The final study has not started.** What the rounds found, what was fixed and what it cost
is in [practice/README.md](practice/README.md).

This is the only experiment in the repository. The next steps are in
[EXPERIMENT_CHECKLIST.md](../EXPERIMENT_CHECKLIST.md). Earlier ones are in the Git tag
`before-single-experiment`.

## Question

Does evidence found through the service graph (hybrid) help the agents name the right
root cause more often than the raw evidence does? Do the claim checks give higher
scores to correct diagnoses?

## Data

[OpenRCA 2.0](https://huggingface.co/datasets/anon-ops/ops-lite), a public dataset.
Each incident has a
known root cause, fault type and path.

- **Trial:** 3 incidents, one per system. Used to find problems, never in the results.
- **Main study:** 100 other incidents, spread over fault types: 40 from Hotel Reservation,
  40 from TrainTicket and 20 from OpenTelemetry Demo, which has no more. The first 60 are
  picked. The other 40 follow by the same rule.
- Only incidents where the visible symptom is on a different service from the cause.
- Incidents are picked by a fixed script before any LLM sees them. The lists are
  [trial.txt](practice/incidents/trial.txt) and [study.txt](incidents/study.txt).

The rule: within a system the fault types take turns, so rare ones are not lost. Within a
type, the services picked least go first, then a fixed random order decides. A larger
study only adds incidents to the end of the list. The rule reads the answers to do this,
but no LLM result plays any part.

| System | Can be used | Trial | Study | Left over |
|---|---|---|---|---|
| Hotel Reservation | 135 | 1 | 20 | 114 |
| OpenTelemetry Demo | 25 | 1 | 20 | 4 |
| TrainTicket, without the tuning incidents | 171 | 1 | 20 | 150 |

Because the types take turns, the study has more rare faults than the dataset has. The
results describe this mix, not how often faults happen in real life.

Build the scenarios with pyarrow installed. The output is not in git.

```bash
python services/api/scripts/build_openrca_scenarios.py <dataset snapshot folder> experiment/data
python services/api/scripts/pick_incidents.py --data experiment/data --split experiment/incidents/split.json --out experiment/incidents
```

Scenarios and answers are written to separate files. Every condition uses the same
evidence, and differs only in what it picks from it.

## One run

1. The system gets the symptom, not the faulty service, and the list of service names.
2. Five specialist agents each call the LLM on the same evidence, each with its own focus. Without evidence they make no call.
3. The main agent calls the LLM to combine them into one diagnosis.
4. Steps 2 and 3 are done three times.
5. GPCS and self-consistency check the claims.
6. A script scores the diagnosis against the known answer. No LLM does the scoring.

| Condition | What the agents get |
|---|---|
| None | Only the symptom |
| Raw | The raw evidence |
| Search only | 40 lines picked by meaning and size of change, without the graph |
| Hybrid | 40 lines picked in the same way, joined to the symptom through the graph, with the readings that clear or blame the target of each call that got worse |
| One LLM | The hybrid evidence, but a single LLM instead of six agents |

## Scores

- **Right service** (main score): the first service named is a true root cause. The
  dataset marks some faults as optional, because they reached no other service. Naming one
  is neither right nor wrong, so it is skipped and the next service named counts.
- **Right fault type:** the first fault named is a true one, both service and type.
- **Right path:** share of the true links named, and share of named links that are true.
- **Claims:** supported, contradicted or not enough evidence.

Each incident is diagnosed three times per condition. Its score is the share that is
right, so an incident counts once.

**Main comparison, fixed now:** hybrid against raw on "right service", over the 100
incidents, with a 95% interval for the difference. Hybrid against search only comes
second, and shows whether the graph itself matters. Everything else is secondary.
The scoring code and prompts are frozen after the practice rounds.

## Size and cost

Measured in the practice rounds, with DeepSeek Flash, thinking off, outside peak hours.

| | Runs | LLM calls | Cost |
|---|---|---|---|
| Practice, 11 rounds | 125 | 2,104 | $0.95 |
| Main study | 500 (100 incidents, 5 conditions) | 7,500 | about $3.24 |

Peak hours cost double, so the runner waits for them to pass. Thinking would cost several
times more. The spending cap is checked before every call.

## Run it

Only Docker is needed. Put `DEEPSEEK_API_KEY=...` in the `.env` file at the top of the
repository, which is not in git. The incident list has one id per line.

```bash
experiment/run.sh rehearsal incidents/pilot-10.txt 1 --stand-in
```

This is the free test with the stand-in LLM. Without `--stand-in` it uses the real one,
and the number is the most it may spend, in dollars. The same command carries on after a
stop.

## What a results folder holds

| File | Contents |
|---|---|
| `traces/README.md` | One row per incident: true cause and how many tries were right, per method |
| `traces/<incident>.md` | The full trace: what each method was shown, the scores, the checked claims, and every LLM request and answer in order |
| `scores.csv`, `summary.json` | Scores per incident and method, and the comparisons |
| `settings.json` | Model, prompts, versions, incidents and the state of the code |
| `calls.jsonl.xz`, `runs.jsonl.xz` | The raw logs, compressed without loss. `xz -dc calls.jsonl.xz` shows them |

In a trace, text that several requests share is written once and linked. Nothing is cut: after
writing a page, the script reads it back and stops if any request or answer differs from the log.

`testing/verify/run_verification.sh` calculates all scores and traces again from the raw logs and
compares them. `services/api/scripts/publish_results.py` puts the finished study on the results
page of the UI. It refuses practice rounds and rehearsals.

## Steps

- [x] Load the new incidents, with real service links and real log times, using log
      lines from after the fault.
- [x] Remove hints from the prompts.
- [x] Add DeepSeek as a provider, with a longer timeout, a spending cap and resume.
- [x] Write the scoring, with tests.
- [x] Check, without an LLM, that the hybrid evidence contains the true cause. With 20
      lines it did in 84 of 98 tuning incidents, and search only did in 85.
- [x] Run everything with the stand-in LLM.
- [x] Pick the trial and study incidents.
- [x] Practice: 27 incidents with the real LLM, fixing problems between rounds.
- [x] Decide the size of the main study: 100 incidents, all five conditions.
- [ ] Pick the 40 extra incidents, then freeze the code in one commit.
- [ ] Main study: 100 incidents, once.
- [ ] Write up the results, whichever way they go.
