# orca-49151f24, search

- System: hs
- True cause: search (network_delay)
- Cost: $0.0064 for 21 calls, 24.9 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | rate (request_delay) | no | no |
| 2 | rate (request_delay) | no | no |
| 3 | rate (request_delay) | no | no |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 0.0% after; 90% finished within 0.00656 s before, 1.52 s after

## Evidence shown (20 lines)

```text
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00213 s before, 1.52 s after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00119 s before, 1.52 s after
metric frontend_latency-50: mean 0.001749 in the 5min before 1777667943, 1.307 in the 5min after
metric frontend_latency-90: mean 0.00554 in the 5min before 1777667943, 1.508 in the 5min after
metric search_latency-50: mean 0.001338 in the 5min before 1777667943, 1.489 in the 5min after
metric search_latency-90: mean 0.001827 in the 5min before 1777667943, 1.522 in the 5min after
metric rate_workload: mean 1.38 in the 5min before 1777667943, 0.1901 in the 5min after
metric frontend_workload: mean 2.11 in the 5min before 1777667943, 0.7637 in the 5min after
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.000678 s before, 0.000848 s after
metric user_workload: mean 0.6499 in the 5min before 1777667943, 0.1701 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000532 s before, 0.000575 s after
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00355 s before, 0.00374 s after
metric frontend_cpu: mean 0.01189 in the 5min before 1777667943, 0.00445 in the 5min after
metric search_workload: mean 1.343 in the 5min before 1777667943, 0.2535 in the 5min after
metric recommendation_workload: mean 1.066 in the 5min before 1777667943, 0.1234 in the 5min after
metric profile_workload: mean 2.413 in the 5min before 1777667943, 0.5436 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000409 s before, 0.000455 s after
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.00139 s before, 0.00136 s after
log [frontend] INFO Processing recommendation request: lat=38, lon=-122.228, require_type=rate (similar lines: 0 before, 1 after) (at 1777668214)
metric geo_workload: mean 1.493 in the 5min before 1777667943, 0.2134 in the 5min after
```

## Try 1

**security agent** at 03:09:13: 1.06 s, 1070 tokens in (0 cached), 128 out, $0.00024, status 200, stop

```json
{"finding": "No evidence of authentication, permission, or credential issues was found. All observed calls show 0.0% failing before and after, including [frontend -> search], [search -> rate], [frontend -> profile], [frontend -> user], [frontend -> reservation], [frontend -> recommendation], and [frontend -> attractions]. The only log line is an INFO-level request processing message from frontend with no auth or permission error indicators. The latency increase on frontend and search is therefore not attributable to access-control or credential failures based on the provided evidence.", "confidence": 0.72}
```

**deployments agent** at 03:09:13: 1.23 s, 1076 tokens in (0 cached), 136 out, $0.00024, status 200, stop

```json
{
  "finding": "No restarts, readiness issues, or missing readings were reported in the evidence. The latency degradation is isolated to the frontend -> search -> rate call path, where 90th percentile latency increased from ~0.002 s to 1.52 s, while other frontend dependencies (profile, user, reservation, recommendation, attractions) remained stable. Workload metrics for rate, search, frontend, and others dropped sharply after 1777667943, suggesting a traffic reduction concurrent with the latency spike. No deployment-related anomalies (restarts, readiness failures, missing metrics) are evident.",
  "confidence": 0.7
}
```

**logs agent** at 03:09:13: 1.46 s, 1075 tokens in (0 cached), 254 out, $0.00031, status 200, stop

```json
{"finding": "The only log line in evidence is from frontend: 'INFO Processing recommendation request: lat=38, lon=-122.228, require_type=rate' at 1777668214, with 0 similar lines before 1777667943 and only 1 after — no error, warning, or exception logs appear anywhere in the evidence. So logs show nothing of note: no failures, retries, timeouts, or error messages were logged during the incident window. The latency degradation (search -> rate call 90th percentile 0.00119 s to 1.52 s, search_latency-90 0.001827 to 1.522, frontend_latency-90 0.00554 to 1.508) is visible only in metrics and call traces, not in logs. Workload metrics dropped across services after 1777667943 (rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637), suggesting reduced throughput consistent with requests stalling rather than errors being logged.", "confidence": 0.6}
```

**monitoring agent** at 03:09:13: 1.79 s, 1076 tokens in (0 cached), 311 out, $0.00035, status 200, stop

```json
{"finding": "The evidence shows a sharp latency increase starting at 1777667943 on the frontend request path through search and rate: call [frontend -> search] 90th percentile rose from 0.00213 s to 1.52 s, call [search -> rate] rose from 0.00119 s to 1.52 s, frontend_latency-90 rose from 0.00554 to 1.508, and search_latency-90 rose from 0.001827 to 1.522. No failing requests were reported on these calls (0.0% before and after). Other frontend dependencies (profile, user, reservation, recommendation, attractions) remained fast, with 90th percentiles under 0.004 s after the change. Workload metrics fell across the system after 1777667943 (for example, rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637), and frontend_cpu fell from 0.01189 to 0.00445, so the slowdown is not explained by increased traffic or frontend CPU. The localized latency on the search -> rate path points to the search/rate portion of the request chain as the area of interest; the evidence does not identify whether search or rate is the originating cause.", "confidence": 0.82}
```

**topology agent** at 03:09:13: 2.02 s, 1118 tokens in (0 cached), 394 out, $0.00040, status 200, stop

```json
{"finding": "The dependency chain implicated by the evidence is frontend -> search -> rate. Both hops show a large latency jump after 1777667943: call frontend -> search went from 90th percentile 0.00213 s before to 1.52 s after, and call search -> rate went from 0.00119 s before to 1.52 s after, with 0.0% failures on both before and after. Corresponding service latency metrics confirm this: search_latency-50 rose from 0.001338 to 1.489 and search_latency-90 from 0.001827 to 1.522, while frontend_latency-50 rose from 0.001749 to 1.307 and frontend_latency-90 from 0.00554 to 1.508. Other frontend dependencies (profile, user, reservation, recommendation, attractions) show essentially unchanged call latency (e.g., frontend -> profile 0.000678 s before vs 0.000848 s after; frontend -> attractions 0.00139 vs 0.00136). Workload metrics dropped broadly after the incident (rate_workload 1.38 -> 0.1901, search_workload 1.343 -> 0.2535, frontend_workload 2.11 -> 0.7637), consistent with requests being slowed rather than a traffic surge. Topologically, the slow path is confined to the frontend -> search -> rate branch, and the evidence points to rate (or the search -> rate interaction) as the likely origin of the latency, with search and frontend inheriting it. Note the evidence does not include rate's own latency metric or calls out of rate, so the root cause within rate cannot be confirmed from this topology view alone.", "confidence": 0.78}
```

**main agent** at 03:09:15: 2.13 s, 1797 tokens in (0 cached), 434 out, $0.00053, status 200, stop

```json
{
  "title": "Latency spike on frontend -> search -> rate path",
  "summary": "Starting at 1777667943, requests through frontend to search and then to rate experienced a sharp latency increase from ~2 ms to ~1.52 s at the 90th percentile, with no failures. Other frontend dependencies remained fast, and workload metrics dropped across services, indicating requests were being held rather than failing. The evidence localizes the slowdown to the search -> rate hop.",
  "cause": "The root cause is most likely in the rate service, where requests to or from rate were held back (request_delay), causing the search -> rate call 90th percentile to rise from 0.00119 s to 1.52 s. This propagated to search (search_latency-90 rose from 0.001827 to 1.522) and frontend (frontend_latency-90 rose from 0.00554 to 1.508). The frontend -> search call rose from 0.00213 s to 1.52 s, while other frontend dependencies (profile, user, reservation, recommendation, attractions) remained under 0.004 s. Workload metrics fell (rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637) and frontend_cpu fell from 0.01189 to 0.00445, ruling out traffic surge or frontend CPU as the cause. No error logs, failures (0.0% before and after), restarts, or readiness issues were observed.",
  "root_causes": [
    {
      "service": "rate",
      "fault_type": "request_delay"
    }
  ],
  "propagation": [
    {
      "from": "rate",
      "to": "search"
    },
    {
      "from": "search",
      "to": "frontend"
    }
  ]
}
```

## Try 2

**deployments agent** at 03:09:19: 1.64 s, 1076 tokens in (896 cached), 116 out, $0.00010, status 200, stop

```json
{"finding": "No deployment-state evidence is present: the evidence contains no restart counts, readiness status, or missing metric readings for any service. The only log entry is a frontend INFO line processing a recommendation request. The latency increase is on the frontend -> search -> rate path (search_latency-90 0.001827 s before, 1.522 s after; rate_workload 1.38 before, 0.1901 after), so deployment/restart state alone shows nothing causal here.", "confidence": 0.55}
```

**security agent** at 03:09:19: 1.91 s, 1070 tokens in (896 cached), 228 out, $0.00017, status 200, stop

```json
{"finding": "Nothing of note in access control (authentication, permissions, credentials). No evidence shows a change in auth, permissions, or credential use around 1777667943; all observed calls remain 0.0% failing before and after, and the anomaly is a latency increase isolated to frontend -> search -> rate (90% 0.00213 s -> 1.52 s for frontend -> search, 0.00119 s -> 1.52 s for search -> rate, with search_latency-90 0.001827 -> 1.522), while other frontend calls (profile, user, reservation, recommendation, attractions) show only minor latency changes and 0.0% failures. Workload metrics dropped across services (e.g., rate_workload 1.38 -> 0.1901, search_workload 1.343 -> 0.2535, frontend_workload 2.11 -> 0.7637), consistent with slower throughput rather than an access or credential issue.", "confidence": 0.85}
```

**monitoring agent** at 03:09:19: 1.97 s, 1076 tokens in (896 cached), 394 out, $0.00027, status 200, stop

```json
{"finding": "Clear latency regression isolated to the frontend -> search -> rate path. Call latencies: frontend->search 90th percentile rose from 0.00213 s to 1.52 s, and search->rate from 0.00119 s to 1.52 s, with 0.0% failing before and after. Metrics agree: frontend_latency-90 mean 0.00554 -> 1.508, search_latency-90 mean 0.001827 -> 1.522, search_latency-50 mean 0.001338 -> 1.489, frontend_latency-50 mean 0.001749 -> 1.307. Traffic dropped sharply after 1777667943 (e.g. rate_workload 1.38 -> 0.1901, search_workload 1.343 -> 0.2535, frontend_workload 2.11 -> 0.7637), consistent with slowed requests reducing throughput rather than a load spike. CPU is low (frontend_cpu 0.01189 -> 0.00445), and other paths are unaffected: frontend->profile 0.000678 -> 0.000848 s, frontend->user 0.000532 -> 0.000575 s, frontend->reservation 0.00355 -> 0.00374 s, frontend->recommendation 0.000409 -> 0.000455 s, frontend->attractions 0.00139 -> 0.00136 s. The single frontend log at 1777668214 is an INFO processing line, not an error. No memory or error-rate anomaly is shown; the fault lies in the search/rate dependency chain, with rate as the deepest implicated service.", "confidence": 0.82}
```

**logs agent** at 03:09:19: 2.11 s, 1075 tokens in (896 cached), 274 out, $0.00019, status 200, stop

```json
{"finding": "The only log evidence is a single new frontend INFO line after the incident onset: 'Processing recommendation request: lat=38, lon=-122.228, require_type=rate' at 1777668214 (0 before, 1 after). This is a normal processing message, not an error, and its appearance alone does not indicate a fault. The latency degradation is instead visible in call and metric data: call [frontend -> search] rose from 0.00213 s to 1.52 s and call [search -> rate] from 0.00119 s to 1.52 s, with search_latency-90 rising from 0.001827 to 1.522 and frontend_latency-90 from 0.00554 to 1.508, while failure rates stayed 0.0%. Workload metrics dropped sharply across services (e.g., rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637). Other frontend calls (profile, user, reservation, recommendation, attractions) remained fast. Logs show nothing of note beyond the single new INFO line.", "confidence": 0.6}
```

**topology agent** at 03:09:19: 2.36 s, 1118 tokens in (896 cached), 471 out, $0.00032, status 200, stop

```json
{"finding": "Topology from the evidence: frontend fans out to attractions, profile, recommendation, reservation, search, and user; search depends on rate (search -> rate). Only the frontend -> search -> rate path shows changed latency: call frontend -> search is 90% within 0.00213 s before vs 1.52 s after, and call search -> rate is 0.00119 s before vs 1.52 s after, with no failures (0.0% both periods). All other frontend calls (attractions, profile, recommendation, reservation, user) are essentially unchanged (e.g., frontend -> profile 0.000678 s before vs 0.000848 s after; frontend -> user 0.000532 s vs 0.000575 s; frontend -> reservation 0.00355 s vs 0.00374 s; frontend -> attractions 0.00139 s vs 0.00136 s; frontend -> recommendation 0.000409 s vs 0.000455 s). Metrics corroborate the slowdown localized to this path: search_latency-90 0.001827 before vs 1.522 after, search_latency-50 0.001338 vs 1.489, frontend_latency-90 0.00554 vs 1.508. Workload dropped across the board after 1777667943 (search_workload 1.343 -> 0.2535, rate_workload 1.38 -> 0.1901, frontend_workload 2.11 -> 0.7637, profile 2.413 -> 0.5436, user 0.6499 -> 0.1701, recommendation 1.066 -> 0.1234, geo 1.493 -> 0.2134), consistent with fewer requests completing during the slowdown rather than a load increase. No downstream dependency of rate (e.g., a database or cache) appears in the provided links, so the evidence localizes the delay to the frontend -> search -> rate chain but cannot isolate whether the added ~1.52 s originates in search or in rate.", "confidence": 0.75}
```

**main agent** at 03:09:22: 2.35 s, 2061 tokens in (0 cached), 498 out, $0.00061, status 200, stop

```json
{
  "title": "Latency regression in the frontend -> search -> rate path",
  "summary": "Requests along the frontend -> search -> rate chain slowed from roughly 1–2 ms to about 1.52 s starting at 1777667943, while all other frontend dependencies remained fast and no failures occurred. The added latency at the deepest implicated hop, search -> rate, points to the rate service as the origin, which propagated upstream through search to the frontend.",
  "cause": "The rate service experienced a latency fault (request_delay) that added approximately 1.52 s to calls reaching it. Evidence: call search -> rate rose from 0.00119 s to 1.52 s (90th percentile) with 0.0% failures, while rate_workload dropped from 1.38 to 0.1901, consistent with requests being held and throughput falling rather than a load spike or error. The delay propagated one hop upstream: call frontend -> search rose from 0.00213 s to 1.52 s, search_latency-90 rose from 0.001827 s to 1.522 s, and frontend_latency-90 rose from 0.00554 s to 1.508 s. Other frontend dependencies were unaffected (e.g., frontend -> profile 0.000678 -> 0.000848 s, frontend -> user 0.000532 -> 0.000575 s, frontend -> reservation 0.00355 -> 0.00374 s, frontend -> attractions 0.00139 -> 0.00136 s, frontend -> recommendation 0.000409 -> 0.000455 s), and CPU was low (frontend_cpu 0.01189 -> 0.00445), ruling out CPU stress and broad infrastructure issues. No downstream dependency of rate is shown, and the single frontend INFO log at 1777668214 is not an error.",
  "root_causes": [
    {
      "service": "rate",
      "fault_type": "request_delay"
    }
  ],
  "propagation": [
    {
      "from": "rate",
      "to": "search"
    },
    {
      "from": "search",
      "to": "frontend"
    }
  ]
}
```

## Try 3

**security agent** at 03:09:26: 1.46 s, 1070 tokens in (896 cached), 106 out, $0.00009, status 200, stop

```json
{"finding": "No authentication, permission, or credential evidence is present in the provided data. All listed calls show 0.0% failing both before and after 1777667943, and no access-denied, auth, or credential-related logs are included. The only service log is an INFO processing message from frontend with no access-control content. Therefore this area shows nothing of note; the latency increase in frontend -> search -> rate is not explained by access evidence here.", "confidence": 0.9}
```

**deployments agent** at 03:09:26: 1.57 s, 1076 tokens in (896 cached), 162 out, $0.00013, status 200, stop

```json
{"finding": "No deployment issues are evident in the provided evidence: there are no reported restarts, readiness failures, or missing readings for any service. The services show a coordinated latency increase along the frontend -> search -> rate path starting around 1777667943, with frontend_latency-90 rising from 0.00554 to 1.508 and search_latency-90 from 0.001827 to 1.522, while calls to profile, user, reservation, recommendation, and attractions remain fast. Workload metrics for rate, frontend, search, recommendation, profile, user, and geo all drop after 1777667943, indicating reduced traffic rather than a deployment/restart event in the observed data.", "confidence": 0.7}
```

**logs agent** at 03:09:26: 1.9 s, 1075 tokens in (896 cached), 252 out, $0.00018, status 200, stop

```json
{"finding": "Log evidence in my area is sparse: only one log line is present, a frontend INFO 'Processing recommendation request: lat=38, lon=-122.228, require_type=rate' at 1777668214, with 0 similar lines before and 1 after. This is a normal-looking request log and does not by itself indicate an error. It does show frontend still handling recommendation requests after the onset (1777667943), and the 'require_type=rate' parameter points toward the rate path, which is consistent with the latency spike seen on call [search -> rate] (90% 0.00119 s before to 1.52 s after) and search_latency-90 (0.001827 before to 1.522 after). Workload metrics dropped across services (e.g. rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637), which is consistent with requests being slowed rather than a traffic surge. The single log line alone does not establish a root cause.", "confidence": 0.45}
```

**monitoring agent** at 03:09:26: 1.98 s, 1076 tokens in (896 cached), 421 out, $0.00028, status 200, stop

```json
{"finding": "The symptom is a latency spike on the frontend -> search -> rate call path: call [frontend -> search] 90th percentile rose from 0.00213 s before to 1.52 s after, and call [search -> rate] from 0.00119 s to 1.52 s, with 0.0% failing both before and after. Metrics corroborate: frontend_latency-90 went from 0.00554 to 1.508, search_latency-90 from 0.001827 to 1.522, and search_latency-50 from 0.001338 to 1.489. Other frontend calls (profile, user, reservation, recommendation, attractions) stayed fast (e.g. frontend -> profile 0.000678 s before, 0.000848 s after). Workload dropped sharply after 1777667943 across services (search_workload 1.343 to 0.2535, rate_workload 1.38 to 0.1901, frontend_workload 2.11 to 0.7637, profile_workload 2.413 to 0.5436, geo_workload 1.493 to 0.2134, recommendation_workload 1.066 to 0.1234, user_workload 0.6499 to 0.1701), and frontend_cpu fell from 0.01189 to 0.00445, so this is not CPU saturation or increased traffic; throughput fell while latency rose ~1000x, consistent with a stall/blocking dependency on the search->rate path. No errors were recorded. Log evidence shows a frontend recommendation request (require_type=rate) at 1777668214. There is no direct evidence of memory or error anomalies in this area; the primary finding is the end-to-end slowdown isolated to search and rate.", "confidence": 0.75}
```

**topology agent** at 03:09:26: 1.98 s, 1118 tokens in (896 cached), 296 out, $0.00021, status 200, stop

```json
{"finding": "Topology from the evidence: frontend calls attractions, profile, recommendation, reservation, search, and user; search calls rate. Only the frontend -> search -> rate path degraded: call [frontend -> search] went from 0.00213 s to 1.52 s at p90 and call [search -> rate] from 0.00119 s to 1.52 s (0.0% failing both before and after), while all other frontend calls stayed sub-millisecond to ~3.7 ms with no failure change. Search latency metrics rose sharply (search_latency-50 0.001338 -> 1.489, search_latency-90 0.001827 -> 1.522), and frontend_latency rose correspondingly (90: 0.00554 -> 1.508). Note that workload dropped across the board after 1777667943 (rate_workload 1.38 -> 0.1901, search_workload 1.343 -> 0.2535, frontend_workload 2.11 -> 0.7637, etc.), consistent with requests slowing upstream and reducing throughput. The topology evidence localizes the added ~1.52 s latency to the search -> rate call (rate is the deepest service on the affected path); the other leaves are unaffected.", "confidence": 0.85}
```

**main agent** at 03:09:28: 1.67 s, 1815 tokens in (0 cached), 325 out, $0.00047, status 200, stop

```json
{"title": "Rate service request delay stalled search and frontend", "summary": "Starting around 1777667943, requests along the frontend -> search -> rate path began taking about 1.52 s instead of milliseconds, with no failures. The slowdown is localized to the search -> rate call, where rate is the deepest affected service, and reduced throughput across services is a consequence of requests being held up.", "cause": "The rate service most likely introduced a request delay: call [search -> rate] rose from 0.00119 s to 1.52 s at p90 while search_latency-90 rose from 0.001827 to 1.522 and frontend_latency-90 from 0.00554 to 1.508. All other frontend calls stayed fast (e.g. frontend -> profile 0.000678 s before, 0.000848 s after), and workload dropped across services (rate_workload 1.38 to 0.1901, search_workload 1.343 to 0.2535, frontend_workload 2.11 to 0.7637), consistent with blocking rather than CPU saturation or increased traffic. No failures, restarts, auth issues, or deployment events were observed.", "root_causes": [{"service": "rate", "fault_type": "request_delay"}], "propagation": [{"from": "rate", "to": "search"}, {"from": "search", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Starting at 1777667943, requests through frontend to search and then to rate experienced a sharp latency increase from ~2 ms to ~1.52 s at the 90th percentile | search latency-90 went from 0.001827 to 1.522; not checked: starting requests through 90th percentile |
| not_enough_evidence | There were no failures during the latency increase | services differ and the claim does not say which |
| not_enough_evidence | Other frontend dependencies remained fast | it makes no statement the records cover |
| not_enough_evidence | Workload metrics dropped across services, indicating requests were being held rather than failing | attractions workload went from 0.6199 to 0.1834; not checked: across indicating requests being held failing |
| not_enough_evidence | The evidence localizes the slowdown to the search -> rate hop | search -> rate: it states no change or value to check |
| not_enough_evidence | The root cause is most likely in the rate service, where requests to or from rate were held back (request_delay) | it makes no statement the records cover |
| supported | The search -> rate call 90th percentile rose from 0.00119 s to 1.52 s | search -> rate: time went from 0.00119 to 1.52 |
| not_enough_evidence | The latency increase propagated to search, with search_latency-90 rising from 0.001827 to 1.522 | search latency-50 went from 0.001338 to 1.489; not checked: propagated |
| not_enough_evidence | The latency increase propagated to frontend, with frontend_latency-90 rising from 0.00554 to 1.508 | frontend latency-50 went from 0.001749 to 1.307; not checked: propagated |
| supported | The frontend -> search call rose from 0.00213 s to 1.52 s | frontend -> search: time went from 0.00213 to 1.52 |
| not_enough_evidence | Other frontend dependencies (profile, user, reservation, recommendation, attractions) remained under 0.004 s | it makes no statement the records cover |
| supported | Workload metrics fell: rate_workload from 1.38 to 0.1901, search_workload from 1.343 to 0.2535, and frontend_workload from 2.11 to 0.7637 | rate workload went from 1.38 to 0.1901; search workload went from 1.343 to 0.2535; frontend workload went from 2.11 to 0.7637 |
| supported | frontend_cpu fell from 0.01189 to 0.00445 | frontend cpu went from 0.01189 to 0.00445 |
| supported | Traffic surge and frontend CPU are ruled out as causes | frontend cpu changed 0.374x, so it did not rise |
| not_enough_evidence | No error logs, failures (0.0% before and after), restarts, or readiness issues were observed | a negated number cannot be checked |
