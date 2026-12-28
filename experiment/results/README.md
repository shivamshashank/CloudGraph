# Result so far: 24 of 120 incidents

**This is a preview.** Only the table with 120 incidents is the result. With few incidents, one answer changes a lot.

Model: deepseek-flash. Cost so far: $0.80. Failed runs that were repeated: 0.

[Every incident with its full trace](traces/README.md) · [all scores](scores.csv) · [how it works](../README.md)

## All incidents so far

| Method | Right service | Right service and fault | Cost per incident |
| --- | --- | --- | --- |
| None | 0% | 0% | $0.0017 |
| Raw | 85% | 49% | $0.0134 |
| Search | 83% | 28% | $0.0079 |
| Hybrid | 93% | 38% | $0.0080 |
| One LLM | 86% | 26% | $0.0023 |
| Simple rule, no LLM | 54% |  | $0 |

## How it changed

Share with the right service.

| Phase | Incidents | None | Raw | Search | Hybrid | One LLM | Hybrid minus raw (95% interval) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 0% | 89% | 56% | 89% | 67% | +0 points (+0 to +0) |
| 2 | 12 | 0% | 89% | 86% | 97% | 89% | +8 points (+0 to +25) |
| 3 | 24 | 0% | 85% | 83% | 93% | 86% | +8 points (-3 to +22) |
| 4 | 48 |  |  |  |  |  |  |
| 5 | 84 |  |  |  |  |  |  |
| 6 | 120 |  |  |  |  |  |  |

## The three planned comparisons

On the right service.

| Comparison | Difference (95% interval) |
| --- | --- |
| Main: hybrid against raw | +8 points (-3 to +22) |
| The graph: hybrid against search | +10 points (-6 to +26) |
| The team: hybrid against one LLM | +7 points (-4 to +19) |

## By system

Share with the right service.

| System | Incidents | None | Raw | Search | Hybrid | One LLM |
| --- | --- | --- | --- | --- | --- | --- |
| Hotel Reservation | 8 | 0% | 75% | 83% | 96% | 83% |
| OpenTelemetry Demo | 8 | 0% | 92% | 96% | 83% | 79% |
| TrainTicket | 8 | 0% | 88% | 71% | 100% | 96% |
