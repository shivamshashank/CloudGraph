# The mechanisms

How evidence is picked, how agents answer and how claims are checked. The formulas are in
[Formulas](FORMULAS.md).

| Part | Code | Used in |
|---|---|---|
| Evidence of an incident | `services/api/app/retrieval/incident_evidence.py` | Experiment |
| Diagnosis format and prompts | `services/api/app/research/diagnosis.py` | Experiment |
| Claim check (GPCS) | `services/api/app/research/gpcs.py`, `claim_verifier.py`, `call_claims.py` | Both |
| Self-consistency | `services/api/app/research/self_consistency.py` | Experiment |
| Hybrid ranker | `services/api/app/retrieval/hybrid_ranker.py` | Live app |
| Confidence propagation (GCP) | `services/api/app/research/gcp.py` | Live app |

**The experiment does not test the last two.** Nothing it reports is evidence for them.

## 1. Picking evidence in the experiment

An incident has up to a few hundred lines: response times, errors, CPU and memory of each
service, the calls between services, and log lines. Each compares the time before the fault with
the time after it.

**Raw** hands over all of them.

**Search** ranks them twice: by closeness in meaning to the symptom, and by how much they
changed. The two rankings count the same. The first 40 lines are used.

**Hybrid** ranks in exactly the same way and also gives 40 lines, but uses the graph:

1. For each picked line, it adds the calls that lead from the symptom to that service. Calls
   that got worse count as shorter, so the path follows the trouble.
2. For each call on the way that got worse, it adds the readings that clear or blame the called
   service: its own response time, errors and CPU, the healthiest call it got from someone else,
   and its newest kind of log line.

Step 2 matters because nothing changed in a healthy service, so a ranking by change never shows
its readings. Without them the agents blamed whoever was called slowly.

```mermaid
flowchart LR
    A["All lines"] --> B["Rank by meaning<br/>and by change"]
    B --> C["Search<br/>first 40"]
    B --> D["Add the path<br/>from the symptom"]
    D --> E["Add readings of<br/>the called service"]
    E --> F["Hybrid<br/>first 40"]
```

## 2. The agents

The specialists get the same evidence and task, and differ in their focus. The topology agent
also gets the calls named in its own evidence as a list. It does not get the full map, because
that would hand the graph to every method. Without evidence, the specialists make no call.

The main agent must answer in a fixed form: the root causes in order, each with a service and a
type of fault, and the steps by which the problem spread. An answer in the wrong form is asked
for again. A service that does not exist counts as a wrong answer.

In the live app the prompt is less strict, and there the main agent falls back to fixed rules if
the LLM fails. The experiment stops instead, so a failure never looks like an answer.

## 3. Checking claims

```mermaid
flowchart TD
    A["Diagnosis"] --> B["Split into single claims"]
    B --> C["GPCS<br/>compare with the records"]
    B --> D["Self-consistency<br/>look in the other two tries"]
    C --> E["supported, contradicted<br/>or not enough evidence"]
    D --> F["comes back or not"]
```

Both check the same claims, so they can be compared.

### GPCS: do the records say so?

It calls no LLM. It reads the service, metric, direction, numbers and negation out of a claim
and compares them with each record.

| Claim | Records | Verdict |
|---|---|---|
| "CPU of A rose from 5.3 to 37.5" | 5.289 before, 37.52 after | Supported |
| "CPU of A dropped" | The same | Contradicted |
| "Calls from A to B took 2 s" | 1.98 s after the fault | Supported |
| "The CPU of A caused the outage" | A rise is recorded | Not enough evidence |

It never supports a cause, because records show what changed and not why. The full rules are in
the [GPCS design](design/GPCS_DESIGN.md).

### Self-consistency: does the LLM say it again?

A claim passes if at least one of the other two tries has a claim that is worded alike
(similarity 0.8 or more) and agrees on service, metric, direction, numbers and negation. This
measures how stable an answer is, not whether it is true. An LLM can be wrong three times. It
needs two more full diagnoses, but the experiment makes those anyway to score them.

## 4. Live app only

**Hybrid ranker.** Mixes meaning, distance in the graph and age with fixed weights. The UI shows
each part of the score.

**Confidence propagation (GCP).** Gives each graph node a starting value from what it says, for
example 0.95 for a log line about running out of memory. It passes this on along the edges, with
a loss at each step. The result is the confidence shown next to a diagnosis. Two warnings:

- The values and weights are set by hand and were never tested. It is not a probability.
- The result is saved on the graph and used as the starting value next time, so repeated runs on
  the same pod push it up.

Details are in the [GCP design](design/GCP_DESIGN.md).
