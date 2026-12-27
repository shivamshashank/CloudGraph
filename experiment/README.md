# The experiment: five agents on public incidents

**Status, 27 December 2026: ready, not started.** The study has 120 incidents and grows in six
phases: 3, 12, 24, 48, 84 and 120. After each one the result is updated in `results/`, which
appears with the first phase. The steps are in [checklist.md](checklist.md).

This is the only experiment in the repository. Earlier ones are in the Git tag
`before-single-experiment`.

## Question

Does evidence found through the service graph (hybrid) help the agents name the right
root cause more often than the raw evidence does? Do the claim checks give higher
scores to correct diagnoses?

## Data

[OpenRCA 2.0](https://huggingface.co/datasets/anon-ops/ops-lite), a public dataset.
Each incident has a
known root cause, fault type and path.

- **The study:** 120 incidents in [incidents.txt](incidents.txt): 50 from Hotel Reservation, 50
  from TrainTicket and 20 from OpenTelemetry Demo, which has no more unused ones.
- Only incidents where the visible symptom is on a different service from the cause.
- Picked by a fixed script before any LLM saw them.
- None was used before. [used_in_practice.txt](used_in_practice.txt) lists the 70 that were
  used or set aside while the system was being built. [split.json](split.json) lists the ones
  used for tuning.

The rule: within a system the fault types take turns, so rare ones are not lost. Within a
type, the services picked least go first, then a fixed random order decides. The systems take
turns too, so the first 60 incidents are split equally. The rule reads the answers to do this,
but no LLM result plays any part.

| System | Can be used | Used in practice | Study | Left over |
|---|---|---|---|---|
| Hotel Reservation | 135 | 25 | 50 | 60 |
| OpenTelemetry Demo | 25 | 5 | 20 | 0 |
| TrainTicket, without the tuning incidents | 171 | 40 | 50 | 81 |

Because the types take turns, the study has more rare faults than the dataset has. The
results describe this mix, not how often faults happen in real life.

Build the scenarios with pyarrow installed. The output is not in git.

```bash
python services/api/scripts/build_openrca_scenarios.py <dataset snapshot folder> experiment/data
python services/api/scripts/pick_incidents.py --data experiment/data --split experiment/split.json --used experiment/used_in_practice.txt --out experiment/incidents.txt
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

**Main comparison, fixed now:** hybrid against raw on "right service", over all 120
incidents, with a 95% interval for the difference. Hybrid against search only comes
second, and shows whether the graph itself matters. Everything else is secondary.
The scoring code and prompts are frozen before phase 1.

**Looking at the result after every phase** must not change the study. The size was fixed at 120
beforehand, no phase is skipped because of what a table shows, and tables before phase 6 are
marked as a preview.

## Size and cost

Estimated from the practice rounds, with DeepSeek Flash, thinking off, outside peak hours.

| | Runs | LLM calls | Cost |
|---|---|---|---|
| Practice, finished | 125 | 2,104 | $0.95 |
| The study | 600 (120 incidents, 5 conditions) | 9,000 | about $3.97 |

Peak hours cost double, so the runner waits for them to pass. Thinking would cost several
times more. The spending cap is checked before every call.

## Run it

Only Docker is needed. Put `DEEPSEEK_API_KEY=...` in the `.env` file at the top of the
repository, which is not in git. The incident list has one id per line.

```bash
experiment/run.sh rehearsal incidents.txt 1 --first 3 --stand-in
```

This is the free test with the stand-in LLM. Without `--stand-in` it uses the real one. The
number after the list is the most that may be spent on the whole folder, in dollars.
`--first` says how many incidents of the list to do.

- **After a stop,** the same command carries on.
- **With a larger `--first`,** new incidents are added to the same folder. The runner refuses if
  the code, prompts, model, package versions or an earlier incident changed.

## What a results folder holds

| File | Contents |
|---|---|
| `README.md` | The result: all methods, how it changed from phase to phase, and each system |
| `traces/README.md` | One row per incident: true cause and how many tries were right, per method |
| `traces/<incident>.md` | The full trace: what each method was shown, the scores, the checked claims, and every LLM request and answer in order |
| `scores.csv`, `summary.json` | Scores per incident and method, and the comparisons |
| `settings.json` | Model, package versions, incidents, the state of the code, and when each phase started |
| `calls.jsonl.xz`, `runs.jsonl.xz` | The raw logs, compressed without loss. `xz -dc calls.jsonl.xz` shows them |

In a trace, text that several requests share is written once and linked. Nothing is cut: after
writing a page, the script reads it back and stops if any request or answer differs from the log.

`testing/verify/run_verification.sh` calculates all scores, the result page and the traces again
from the raw logs and compares them. `services/api/scripts/publish_results.py` puts the finished
study on the results page of the UI. It refuses anything with fewer than 120 incidents.

## What happened before the study

Practice, on 27 December 2026: 11 rounds of two or three incidents with the real LLM, with fixes
in between. 27 incidents, $0.95, no failed call. The code changed along the way, so **these numbers
are not a result**. None of the 27 is in the study. All traces and notes are in the Git tag
[`practice-rounds`](https://github.com/shivamshashank/CloudGraph/tree/practice-rounds/experiment/practice).

| Right service | Incidents | Share | Cost per incident |
|---|---|---|---|
| Raw | 18 | 91% | $0.0151 |
| Hybrid | 18 | 83% | $0.0081 |
| Search only | 15 | 82% | $0.0084 |
| One LLM | 15 | 73% | $0.0023 |

What the rounds led to:

- **40 lines of evidence instead of 20,** for search and hybrid. Hybrid also shows the called
  service's own readings for every call that got worse.
- **The prompt explains who measured what,** and what missing CPU readings mean.
- **The claim checker** compares numbers and direction with the recorded call, reads response
  times correctly, and checks claims about missing readings.
- **A warning:** right diagnoses had 26% of their claims supported, wrong ones 31%. So the
  checks did not tell right from wrong.
