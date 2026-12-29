# Graph Confidence Propagation (GCP)

GCP gives the live app the confidence it shows next to a diagnosis. It starts from what the graph
nodes near a pod say, and passes that on along the links. Code:
[`gcp.py`](../../services/api/app/research/gcp.py).

**The result is not a probability.** All values below were set by hand and never compared with how
often a diagnosis is right. GCP is not part of the experiment.

## Starting values

| Node | Condition | Value |
|---|---|---|
| Log | Mentions out of memory or killed | 0.95 |
| Log | Mentions an error, failure, refusal or timeout | 0.85 |
| Log | Anything else | 0.50 |
| Metric | Memory above 90 | 0.90 |
| Metric | CPU above 80 | 0.85 |
| Metric | Anything else | 0.40 |
| Deployment | Failed, progressing or degraded | 0.80 |
| Deployment | Anything else | 0.60 |
| Commit | Always | 0.70 |
| Other nodes | | 0 |

A node that already has a `confidence` keeps that as its starting value.

## Passing it on

```text
passed on = confidence * weight of the link * 0.85
```

| Link | Weight |
|---|---|
| `GENERATES` | 0.95 |
| `UPDATED_BY`, `TRIGGERED_BY` | 0.90 |
| `MANAGES` | 0.85 |
| `BELONGS_TO` | 0.80 |
| `CALLS` | 0.75 |
| `RUNS_ON` | 0.60 |
| Any other | 0.50 |

It works in both directions and stops after three steps, or when a value is 0.01 or less.

## Joining several values

```text
confidence(u) = 1 - (1 - start(u)) * product of (1 - each value that reaches u)
```

This is a noisy-OR: several weak hints add up to a stronger one. It assumes that the hints are
independent, which log lines of the same failure are not. A node passes its value on again only if
it grew by more than 0.05.

## Known problem

The result is written to the nodes and becomes their starting value in the next run. Investigating
the same pod again therefore raises the confidence without any new evidence.
