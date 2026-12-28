# Result so far: 48 of 120 incidents

**This is a preview.** Only the table with 120 incidents is the result. With few incidents, one answer changes a lot.

Model: deepseek-flash. Cost so far: $1.59. Failed runs that were repeated: 0.

[Every incident with its full trace](traces/README.md) · [all scores](scores.csv) · [how it works](../README.md)

## All incidents so far

| Method | Right service | Right service and fault | Cost per incident |
| --- | --- | --- | --- |
| None | 0% | 0% | $0.0016 |
| Raw | 86% | 46% | $0.0132 |
| Search | 83% | 37% | $0.0080 |
| Hybrid | 88% | 38% | $0.0080 |
| One LLM | 83% | 35% | $0.0023 |
| Simple rule, no LLM | 46% |  | $0 |

## How it changed

Share with the right service.

| Phase | Incidents | None | Raw | Search | Hybrid | One LLM | Hybrid minus raw (95% interval) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 0% | 89% | 56% | 89% | 67% | +0 points (+0 to +0) |
| 2 | 12 | 0% | 89% | 86% | 97% | 89% | +8 points (+0 to +25) |
| 3 | 24 | 0% | 85% | 83% | 93% | 86% | +8 points (-3 to +22) |
| 4 | 48 | 0% | 86% | 83% | 88% | 83% | +2 points (-7 to +11) |
| 5 | 84 |  |  |  |  |  |  |
| 6 | 120 |  |  |  |  |  |  |

## The three planned comparisons

On the right service.

| Comparison | Difference (95% interval) |
| --- | --- |
| Main: hybrid against raw | +2 points (-7 to +11) |
| The graph: hybrid against search | +6 points (-6 to +17) |
| The team: hybrid against one LLM | +6 points (-2 to +14) |

## By system

Share with the right service.

| System | Incidents | None | Raw | Search | Hybrid | One LLM |
| --- | --- | --- | --- | --- | --- | --- |
| Hotel Reservation | 16 | 0% | 81% | 85% | 92% | 81% |
| OpenTelemetry Demo | 16 | 0% | 94% | 83% | 85% | 88% |
| TrainTicket | 16 | 0% | 83% | 79% | 88% | 79% |
