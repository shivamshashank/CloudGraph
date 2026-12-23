# Experiment 4: the five agents on new incidents

**Status, 23 December 2026: plan only. Nothing is built or run yet.**

The same experiment as [experiment 1](../experiment-1-benchmark/README.md), with the
fixed code, new public incidents and a score for every diagnosis. The full path to a
paper is in [path.md](../path.md).

## Question

Does evidence found through the service graph (hybrid) help the agents name the right
root cause more often than the raw evidence does? Do the claim checks give higher
scores to correct diagnoses?

## Data

[OpenRCA 2.0](https://huggingface.co/datasets/anon-ops/ops-lite), already downloaded
for [experiment 3](../experiment-3-propagation-pilot/README.md). Each incident has a
known root cause, fault type and path.

- **Trial:** 3 incidents, one per system. Used to find problems, never in the results.
- **Main study:** 60 other incidents, 20 per system, spread over fault types.
- Only incidents where the visible symptom is on a different service from the cause.
- Incidents are picked by a fixed script before any LLM sees them.

## One run

1. The system gets the symptom, not the faulty service, and the list of service names.
2. Five specialist agents each call the LLM on their part of the evidence.
3. The main agent calls the LLM to combine them into one diagnosis.
4. Steps 2 and 3 are done three times.
5. GPCS and self-consistency check the claims.
6. A script scores the diagnosis against the known answer. No LLM does the scoring.

| Condition | What the agents get |
|---|---|
| None | Only the symptom |
| Raw | The raw evidence |
| Search only | Evidence found by meaning, without the graph |
| Hybrid | Evidence found through the graph and search |
| One LLM | The hybrid evidence, but a single LLM instead of six agents |

## Scores

- **Right service** (main score): the first service named is a true root cause.
- **Right fault type.**
- **Right path:** share of the true links named, and share of named links that are true.
- **Claims:** supported, contradicted or not enough evidence.

**Main comparison, fixed now:** hybrid against raw on "right service", over the 60
incidents, with a 95% interval for the difference. Hybrid against search only comes
second, and shows whether the graph itself matters. Everything else is secondary.
The scoring code and prompts are frozen after the trial.

## Size and cost

Estimated from token use in experiment 1, about 88,000 input and 28,000 output tokens
per run. New incidents may need more.

| | Runs | LLM calls | Cost with DeepSeek V4 Pro |
|---|---|---|---|
| Trial | 12, plus 3 with one LLM | about 250 | about $2 to $3 |
| Main study | 240, plus 60 with one LLM | about 5,000 | about $30 off-peak, $60 at peak |

## Steps

- [ ] Load the new incidents, with real service links and real log times.
- [ ] Use log lines from after the fault, and remove hints from the prompts.
- [ ] Add DeepSeek as a provider, with a longer timeout, a spending cap and resume.
- [ ] Write the scoring, with tests.
- [ ] Check, without an LLM, that the hybrid evidence contains the true cause.
- [ ] Run everything with the stand-in LLM.
- [ ] Trial: 3 incidents with the real LLM. Fix problems, then freeze.
- [ ] Main study: 60 incidents, once.
- [ ] Write up the results, whichever way they go.
