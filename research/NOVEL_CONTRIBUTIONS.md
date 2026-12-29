# What the paper can contribute

Each point says what would have to be true. The conditions were written before the final study.

| | Contribution | Needs | Today |
|---|---|---|---|
| 1 | A fair test of graph evidence for LLM diagnosis, with the graph as the only difference | Hybrid and search differ in nothing else. All 120 incidents run once | Built, not run |
| 2 | How much evidence agents need | Accuracy and cost of raw, search and hybrid side by side | Built, not run |
| 3 | Whether a team of agents is worth its cost | Same evidence for the team and for one LLM, cost reported | Built, not run |
| 4 | What checking claims can and cannot do | False copies rejected, and verdicts compared between right and wrong diagnoses | First half done on practice data |
| 5 | Open logs: every request and answer | One full trace per incident, scores repeatable from the logs | Done for practice |

## A negative result also counts

Points 1 to 4 hold in either direction. If the graph adds nothing over search, that is a finding,
provided the test was fair. Practice points that way: hybrid and search were almost level.

## What is not claimed

- That CloudGraph beats other systems. None was run on the same incidents.
- That graphs are useless or useful in general. This is one way of using one kind of graph.
- That the parts are new. Vector search, rank fusion, specialist agents and self-consistency are
  known methods. The test and the claim check are the contribution.
- That the confidence in the live app is calibrated. It was never tested.

## Ideas for later work

- Let agents answer each other, and compare that with the same number of independent calls.
- Fit the weights of the live app to known incidents, and check if its confidence means anything.
- Let the agents choose what to look up, instead of handing them a fixed set of lines.
