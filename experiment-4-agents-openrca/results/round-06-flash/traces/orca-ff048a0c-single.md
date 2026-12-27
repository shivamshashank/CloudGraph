# orca-ff048a0c, single

- System: hs
- True cause: recommendation (service_down), search (network_delay)
- Cost: $0.0019 for 6 calls, 15.5 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | search (request_delay) | yes | no |
| 2 | recommendation (service_down) | yes | yes |
| 3 | recommendation (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.00131 s before, 0.000116 s after. Page 2: 0.0% failing before, 0.0% after; 90% finished within 0.0157 s before, 1.96 s after

## Evidence shown (40 lines)

```text
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00994 s before, 1.96 s after
metric search_latency-90: mean 0.00976 in the 5min before 1777649194, 2.157 in the 5min after
metric search_error: mean 0 in the 5min before 1777649194, 0 in the 5min after
metric search_cpu: mean 0.006973 in the 5min before 1777649194, 0.002318 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 100.0% after; 90% finished within 0.0004 s before, 1.66e-05 s after
service recommendation: no CPU or memory readings after 1777649194
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00918 s before, 2.16 s after
metric rate_latency-90: mean 0.001438 in the 5min before 1777649194, 0.001294 in the 5min after
metric rate_error: mean 0 in the 5min before 1777649194, 0 in the 5min after
metric rate_cpu: mean 0.00753 in the 5min before 1777649194, 0.00285 in the 5min after
metric frontend_latency-90: mean 0.01333 in the 5min before 1777649194, 1.919 in the 5min after
metric frontend_workload: mean 7.027 in the 5min before 1777649194, 0.8543 in the 5min after
metric search_latency-50: mean 0.002537 in the 5min before 1777649194, 1.815 in the 5min after
log [frontend] ERROR Recommendation service failed (similar lines: 0 before, 155 after) (at 1777649194)
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.000753 s before, 0.000863 s after
metric frontend_error: mean 0 in the 5min before 1777649194, 0.2773 in the 5min after
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00601 s before, 0.00702 s after
metric rate_workload: mean 4.247 in the 5min before 1777649194, 0.4772 in the 5min after
metric user_workload: mean 1.363 in the 5min before 1777649194, 0.257 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.00051 s before, 0.000485 s after
metric search_workload: mean 3.857 in the 5min before 1777649194, 0.4772 in the 5min after
metric profile_workload: mean 6.837 in the 5min before 1777649194, 0.5773 in the 5min after
metric frontend_cpu: mean 0.0112 in the 5min before 1777649194, 0.003158 in the 5min after
metric recommendation_workload: mean 2.323 in the 5min before 1777649194, 0 in the 5min after
metric geo_workload: mean 3.957 in the 5min before 1777649194, 0.4605 in the 5min after
call [search -> geo] 0.0% failing before, 0.0% after; 90% finished within 0.000528 s before, 0.000575 s after
metric attractions_workload: mean 1.283 in the 5min before 1777649194, 0.2369 in the 5min after
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.00112 s before, 0.00112 s after
metric frontend_latency-50: mean 0.001666 in the 5min before 1777649194, 0.001713 in the 5min after
metric reservation_workload: mean 4.287 in the 5min before 1777649194, 0.5607 in the 5min after
service mongodb-user: no CPU or memory readings after 1777649194
service user: no CPU or memory readings after 1777649194
service profile: no CPU or memory readings after 1777649194
metric frontend_mem: mean 3.053e+07 in the 5min before 1777649194, 3.222e+07 in the 5min after
metric profile_latency-50: mean 0.0002623 in the 5min before 1777649194, 0.000129 in the 5min after
metric user_latency-90: mean 0.0001243 in the 5min before 1777649194, 0.0001284 in the 5min after
metric profile_latency-90: mean 0.0003855 in the 5min before 1777649194, 0.0004298 in the 5min after
metric user_latency-50: mean 0.0001069 in the 5min before 1777649194, 0.0001099 in the 5min after
metric geo_cpu: mean 0.003485 in the 5min before 1777649194, 0.001542 in the 5min after
metric rate_latency-50: mean 0.0009788 in the 5min before 1777649194, 0.001078 in the 5min after
```

## Try 1

**single LLM** at 03:30:14: 1.67 s, 2134 tokens in (0 cached), 280 out, $0.00049, status 200, stop

```json
{
  "title": "Search service slowdown caused by request delay",
  "summary": "The search service's own latency increased from ~10ms to ~2s while its CPU usage and error rate remained low, indicating artificially delayed requests rather than resource exhaustion or failure. This caused frontend requests to slow down to ~1.9s and triggered recommendation service errors, leading to user-facing failures and latency.",
  "cause": "The search service experienced request delay: call [frontend -> search] latency jumped from 0.00994s to 1.96s (90th percentile), and metric search_latency-90 rose from 0.00976 to 2.157. Meanwhile, search_cpu decreased from 0.006973 to 0.002318 and search_error stayed at 0, ruling out CPU stress or crashes. Calls from search to downstream services (rate, geo) also became slow, consistent with requests being held back within search.",
  "root_causes": [
    {
      "service": "search",
      "fault_type": "request_delay"
    }
  ],
  "propagation": [
    {
      "from": "search",
      "to": "frontend"
    },
    {
      "from": "frontend",
      "to": "recommendation"
    }
  ]
}
```

## Try 2

**single LLM** at 03:30:18: 1.73 s, 2134 tokens in (1920 cached), 283 out, $0.00021, status 200, stop

```json
{"title": "Recommendation service went down, causing frontend failures and delays in search", "summary": "The recommendation service stopped running at 1777649194, causing all frontend calls to recommendation to fail and producing 155 ERROR log lines in frontend. The frontend also became slow (p90 1.919 s) and its error rate rose to 0.2773, while search latency p90 rose to 2.157 s due to slow calls from the frontend to search/rate.", "cause": "Service recommendation has no CPU or memory readings after 1777649194, and its workload dropped from 2.323 to 0, while call [frontend -> recommendation] went from 0.0% failing to 100.0% failing. The frontend logged 155 'ERROR Recommendation service failed' lines after 1777649194. Other services (rate, user, profile, geo, attractions) still had readings after the incident, so the primary fault is recommendation being down.", "root_causes": [{"service": "recommendation", "fault_type": "service_down"}], "propagation": [{"from": "recommendation", "to": "frontend"}, {"from": "frontend", "to": "search"}, {"from": "search", "to": "rate"}]}
```

## Try 3

**single LLM** at 03:30:21: 1.64 s, 2134 tokens in (1920 cached), 272 out, $0.00020, status 200, stop

```json
{"title": "Recommendation service down, causing search latency and frontend failures", "summary": "The recommendation service stopped at 1777649194, producing 155 frontend error logs and 100% failed calls from frontend to recommendation. The frontend's search calls then became slow, with search latency rising from about 0.00976 s to 2.157 s, while search's own downstream calls remained normal.", "cause": "The recommendation service went down at 1777649194: it had no CPU or memory readings after that time, its workload fell from 2.323 to 0, and frontend calls to recommendation failed 100% of the time. The frontend logged 155 'Recommendation service failed' errors. This failure coincided with frontend-to-search calls slowing to 1.96 s and search_latency-90 rising from 0.00976 to 2.157 s, even though search's downstream calls to rate and geo stayed fast and rate's own latency was normal.", "root_causes": [{"service": "recommendation", "fault_type": "service_down"}], "propagation": [{"from": "recommendation", "to": "frontend"}, {"from": "frontend", "to": "search"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| supported | The search service's own latency increased from ~10ms to ~2s | search latency-90 went from 0.00976 to 2.157 |
| not_enough_evidence | The search service's CPU usage and error rate remained low during the latency increase | rate cpu went from 0.00753 to 0.00285: the direction is opposite; not checked: remained low |
| not_enough_evidence | The low CPU usage and error rate indicate artificially delayed requests rather than resource exhaustion or failure | rate cpu changed 0.378x, so it did not rise; not checked: low indicate artificially delayed requests or |
| not_enough_evidence | The search service slowdown caused frontend requests to slow down to ~1.9s | it makes no statement the records cover |
| not_enough_evidence | The search service slowdown triggered recommendation service errors | it blames something the records do not measure |
| not_enough_evidence | The recommendation service errors led to user-facing failures and latency | it blames something the records do not measure |
| not_enough_evidence | The search service experienced request delay | it makes no statement the records cover |
| supported | Call [frontend -> search] latency jumped from 0.00994s to 1.96s at the 90th percentile | frontend -> search: time went from 0.00994 to 1.96 |
| supported | Metric search_latency-90 rose from 0.00976 to 2.157 | search latency-90 went from 0.00976 to 2.157 |
| supported | Metric search_cpu decreased from 0.006973 to 0.002318 | search cpu went from 0.006973 to 0.002318 |
| not_enough_evidence | Metric search_error stayed at 0 | search error went from 0 to 0; not checked: stayed |
| not_enough_evidence | The low CPU and zero error metrics rule out CPU stress or crashes | a negated number cannot be checked |
| not_enough_evidence | Calls from search to downstream services (rate, geo) also became slow | it makes no statement the records cover |
| not_enough_evidence | The slowness of calls from search to downstream services is consistent with requests being held back within search | it makes no statement the records cover |
