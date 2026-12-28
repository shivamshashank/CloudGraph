# Result so far: 12 of 120 incidents

**This is a preview.** Only the table with 120 incidents is the result. With few incidents, one answer changes a lot.

Model: deepseek-flash. Cost so far: $0.40. Failed runs that were repeated: 0.

[Every incident with its full trace](traces/README.md) · [all scores](scores.csv) · [how it works](../README.md)

## All incidents so far

| Method | Right service | Right service and fault | Cost per incident |
| --- | --- | --- | --- |
| None | 0% | 0% | $0.0017 |
| Raw | 89% | 50% | $0.0134 |
| Search | 86% | 25% | $0.0081 |
| Hybrid | 97% | 31% | $0.0078 |
| One LLM | 89% | 28% | $0.0023 |
| Simple rule, no LLM | 50% |  | $0 |

## How it changed

Share with the right service.

| Phase | Incidents | None | Raw | Search | Hybrid | One LLM | Hybrid minus raw (95% interval) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 0% | 89% | 56% | 89% | 67% | +0 points (+0 to +0) |
| 2 | 12 | 0% | 89% | 86% | 97% | 89% | +8 points (+0 to +25) |
| 3 | 24 |  |  |  |  |  |  |
| 4 | 48 |  |  |  |  |  |  |
| 5 | 84 |  |  |  |  |  |  |
| 6 | 120 |  |  |  |  |  |  |

## The three planned comparisons

On the right service.

| Comparison | Difference (95% interval) |
| --- | --- |
| Main: hybrid against raw | +8 points (+0 to +25) |
| The graph: hybrid against search | +11 points (+0 to +31) |
| The team: hybrid against one LLM | +8 points (+0 to +22) |

## By system

Share with the right service.

| System | Incidents | None | Raw | Search | Hybrid | One LLM |
| --- | --- | --- | --- | --- | --- | --- |
| Hotel Reservation | 4 | 0% | 67% | 92% | 92% | 75% |
| OpenTelemetry Demo | 4 | 0% | 100% | 100% | 100% | 92% |
| TrainTicket | 4 | 0% | 100% | 67% | 100% | 100% |
