# Result so far: 3 of 120 incidents

**This is a preview.** Only the table with 120 incidents is the result. With few incidents, one answer changes a lot.

Model: deepseek-flash. Cost so far: $0.10. Failed runs that were repeated: 0.

[Every incident with its full trace](traces/README.md) · [all scores](scores.csv) · [how it works](../README.md)

## All incidents so far

| Method | Right service | Right service and fault | Cost per incident |
| --- | --- | --- | --- |
| None | 0% | 0% | $0.0017 |
| Raw | 89% | 11% | $0.0136 |
| Search | 56% | 0% | $0.0080 |
| Hybrid | 89% | 0% | $0.0078 |
| One LLM | 67% | 0% | $0.0024 |
| Simple rule, no LLM | 67% |  | $0 |

## How it changed

Share with the right service.

| Phase | Incidents | None | Raw | Search | Hybrid | One LLM | Hybrid minus raw (95% interval) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 0% | 89% | 56% | 89% | 67% | +0 points (+0 to +0) |
| 2 | 12 |  |  |  |  |  |  |
| 3 | 24 |  |  |  |  |  |  |
| 4 | 48 |  |  |  |  |  |  |
| 5 | 84 |  |  |  |  |  |  |
| 6 | 120 |  |  |  |  |  |  |

## The three planned comparisons

On the right service.

| Comparison | Difference (95% interval) |
| --- | --- |
| Main: hybrid against raw | +0 points (+0 to +0) |
| The graph: hybrid against search | +33 points (+0 to +100) |
| The team: hybrid against one LLM | +22 points (+0 to +67) |

## By system

Share with the right service.

| System | Incidents | None | Raw | Search | Hybrid | One LLM |
| --- | --- | --- | --- | --- | --- | --- |
| Hotel Reservation | 1 | 0% | 67% | 67% | 67% | 0% |
| OpenTelemetry Demo | 1 | 0% | 100% | 100% | 100% | 100% |
| TrainTicket | 1 | 0% | 100% | 0% | 100% | 100% |
