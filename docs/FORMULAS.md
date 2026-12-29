# Formulas

What each formula does is explained in [Mechanisms](MECHANISMS.md).

## 1. Order of the evidence (experiment)

Each line has two places: one in the ranking by meaning, one in the ranking by size of change.

```text
score = 1 / (60 + place by meaning) + 1 / (60 + place by change)
```

This is reciprocal rank fusion (Cormack et al., 2009) with its usual constant of 60. A line that
is 1st by meaning and 20th by change scores 1/61 + 1/80 = 0.0289. One that is 5th in both scores
1/65 + 1/65 = 0.0308, so it comes first. Search and hybrid use the same order.

## 2. Path from the symptom (hybrid)

```text
length of a call = 1 / (1 + change of the call)
```

The path from the symptom to a service is the shortest one by this length. A call that did not
change has length 1, and one with a change of 3 has 0.25.

## 3. Claim check (GPCS)

There is no score and no weight. The verdict follows from rules:

| Part of the claim | Matches if |
|---|---|
| Number | It equals the recorded one, at the precision the claim uses |
| Direction | The value rose or fell by at least 10% |
| A clear rise ("spiked", or strain such as "CPU exhaustion") | It rose by at least half |

The live app shows `trust_score`: 1.0 for supported, 0.5 for not enough evidence and 0.0 for
contradicted. It repeats the verdict and is not a probability.

## 4. Self-consistency

```text
recurrence = other tries that contain the same claim / 2
```

Two claims are the same if their similarity is at least 0.8 (cosine of their embeddings) and
they agree in meaning. With three tries, recurrence is 0, 0.5 or 1. A claim passes from 0.5.

## 5. Scores of the experiment

For one incident and method, over its three tries:

```text
right service    = tries in which the first service named is a true cause / 3
right fault type = tries in which that service and its type of fault are both right / 3
path found       = true links that were named / all true links
path correct     = named links that are true / all named links
```

A method's score is the mean over all incidents. For two methods, the difference is taken per
incident. Its 95% interval comes from drawing the incidents again 10,000 times (bootstrap).

## 6. Live app only: hybrid ranker

```text
score     = 0.50 * similarity + 0.30 * closeness + 0.20 * recency
closeness = 1 / (1 + steps in the graph)
recency   = 0.5 ^ (age in seconds / 3600)
```

Similarity 0.80, one step away and just now gives 0.40 + 0.15 + 0.20 = 0.75. The weights are set
by hand.

## 7. Live app only: confidence propagation (GCP)

```text
passed on      = confidence * weight of the link * 0.85
confidence(u)  = 1 - (1 - start(u)) * product of (1 - each value that reaches u)
```

A log line about an error starts at 0.85. Its pod is reached over a link of weight 0.95:
0.85 *0.95* 0.85 = 0.69. The starting values are in the [GCP design](design/GCP_DESIGN.md).

## References

1. Cormack, G. et al. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* SIGIR 2009.
2. Reimers, N. and Gurevych, I. (2019). *Sentence-BERT.* EMNLP 2019.
3. Wang, X. et al. (2022). *Self-Consistency Improves Chain of Thought Reasoning in Language Models.* ICLR 2023.
4. Manakul, P. et al. (2023). *SelfCheckGPT.* EMNLP 2023.
