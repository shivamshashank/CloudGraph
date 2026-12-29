# Research notes

| Page | Contents |
|---|---|
| [Research gaps](RESEARCH_GAPS.md) | Where this work sits in the literature |
| [Contributions](NOVEL_CONTRIBUTIONS.md) | What the paper can claim, and what each claim needs |
| [The experiment](../experiment/README.md) | Data, methods, scores and rules |

## Questions

| | Question | Comparison |
|---|---|---|
| **1 (main)** | Is evidence joined up through the graph as good as all the evidence? | Hybrid against raw |
| **2** | Does the graph itself add anything? | Hybrid against search |
| **3** | Are six agents better than one LLM? | Hybrid against one LLM |
| **4** | Do claim checks give higher scores to right diagnoses? | Verdicts of right and wrong diagnoses |

The first three comparisons are fixed in
[`scoring.py`](../services/api/app/research/scoring.py). **None has an answer yet:** the final study
has not been run.

## How an answer is judged

By a script, against the dataset's answer key. The first service named must have a true fault.
Faults that reached no other service are marked as optional in the dataset. Naming one is neither
right nor wrong, so the next service named counts. No person and no LLM labels anything.

## Earlier versions

They used RCAEval, where a person's rules decided if a claim was right, and only 93 of 1,950
claims could be decided. That is why the project moved to a dataset with an answer for every
incident. The old notes are under the Git tag `before-single-experiment`.
