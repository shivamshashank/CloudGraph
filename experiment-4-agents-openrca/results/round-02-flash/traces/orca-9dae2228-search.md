# orca-9dae2228, search

- System: hs
- True cause: profile (service_down), search (network_cut)
- Cost: $0.0063 for 21 calls, 24.5 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | rate (service_down), profile (service_down) | no | no |
| 2 | rate (service_down), profile (service_down) | no | no |
| 3 | rate (service_down), profile (service_down) | no | no |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.0117 s before, 0.00121 s after. Page 2: 0.0% failing before, 100.0% after; 90% finished within 0.00126 s before, 0.00068 s after

## Evidence shown (20 lines)

```text
call [frontend -> search] 0.0% failing before, 100.0% after; 90% finished within 0.00784 s before, 0.00104 s after
call [frontend -> profile] 0.0% failing before, 100.0% after; 90% finished within 0.000615 s before, 1.98e-05 s after
call [search -> rate] 0.0% failing before, 100.0% after; 90% finished within 0.00685 s before, 1.99e-05 s after
metric frontend_error: mean 0 in the 5min before 1777701124, 0.8006 in the 5min after
log [frontend] ERROR Get profiles failed (similar lines: 1 before, 862 after) (at 1777701129)
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00406 s before, 0.00396 s after
metric frontend_latency-90: mean 0.01032 in the 5min before 1777701124, 0.001558 in the 5min after
log [frontend] ERROR Search service failed (similar lines: 0 before, 1443 after) (at 1777701129)
metric profile_workload: mean 5.77 in the 5min before 1777701124, 0 in the 5min after
metric reservation_workload: mean 3.97 in the 5min before 1777701124, 0.02688 in the 5min after
metric frontend_latency-50: mean 0.001623 in the 5min before 1777701124, 0.0009393 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000492 s before, 0.000509 s after
metric rate_workload: mean 2.85 in the 5min before 1777701124, 0 in the 5min after
metric frontend_workload: mean 6.097 in the 5min before 1777701124, 7.534 in the 5min after
log [search] ERROR Failed to get rates from rate service (similar lines: 0 before, 1442 after) (at 1777701129)
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.00114 s before, 0.00117 s after
metric search_latency-90: mean 0.007424 in the 5min before 1777701124, 0.0007107 in the 5min after
metric search_latency-50: mean 0.00169 in the 5min before 1777701124, 0.0005963 in the 5min after
metric frontend_cpu: mean 0.01121 in the 5min before 1777701124, 0.009233 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000473 s before, 0.000483 s after
```

## Try 1

**monitoring agent** at 03:09:12: 1.66 s, 1097 tokens in (128 cached), 241 out, $0.00029, status 200, stop

```json
{
  "finding": "The evidence shows a sharp increase in errors and a drop in latency starting around 1777701124. Frontend error rate rose from 0 to 0.8006, and frontend logs show 862 new 'Get profiles failed' errors and 1443 new 'Search service failed' errors at 1777701129. Calls frontend->search, frontend->profile, and search->rate all went from 0% to 100% failing, with search logs showing 1442 new 'Failed to get rates from rate service' errors. Workload for profile, rate, and reservation dropped to near zero, while frontend workload increased from 6.097 to 7.534. Latency metrics (frontend_latency-90, search_latency-90, etc.) decreased, consistent with fast failures. CPU and memory metrics show no notable change; frontend_cpu decreased slightly from 0.01121 to 0.009233. The failing path appears to be frontend->search->rate, with rate service not processing requests, causing cascading failures.",
  "confidence": 0.95
}
```

**deployments agent** at 03:09:12: 2.03 s, 1097 tokens in (128 cached), 308 out, $0.00033, status 200, stop

```json
{"finding": "Deployment-state evidence points to services disappearing or becoming unavailable at the incident start rather than to a new code rollout. profile_workload drops from 5.77 to 0 and rate_workload from 2.85 to 0 in the 5min after 1777701124, and search_latency-90 falls from 0.007424 to 0.0007107 while frontend->profile and search->rate calls go to 100% failing with near-zero durations (1.98e-05 s and 1.99e-05 s), consistent with immediate connection failures to absent/unready backends. Logs corroborate: frontend 'Get profiles failed' 1 before vs 862 after, frontend 'Search service failed' 0 vs 1443, and search 'Failed to get rates from rate service' 0 vs 1442, all starting at 1777701129. reservation_workload also collapses (3.97 to 0.02688) though frontend->reservation calls stay 0.0% failing, and no workload reading exists for the other services after the change. No restart or readiness events are present in the supplied evidence, so I cannot confirm whether profile, rate, and reservation were stopped, restarted, or failed readiness; the missing post-incident workload readings and zeroed workload metrics indicate those services were not serving after 1777701124.", "confidence": 0.72}
```

**topology agent** at 03:09:12: 2.03 s, 1139 tokens in (128 cached), 369 out, $0.00037, status 200, stop

```json
{"finding": "Dependency topology from evidence: frontend fans out to attractions, profile, recommendation, reservation, search, and user; search calls rate. Calls that changed: frontend -> search went 0.0% failing to 100.0% after (latency-90 fell 0.00784 s -> 0.00104 s), frontend -> profile went 0.0% -> 100.0% failing (0.000615 s -> 1.98e-05 s), and search -> rate went 0.0% -> 100.0% failing (0.00685 s -> 1.99e-05 s). Unchanged calls: frontend -> reservation (0.0% both), frontend -> user (0.0% both), frontend -> attractions (0.0% both), frontend -> recommendation (0.0% both). The failing edges form a chain frontend -> search -> rate plus the separate frontend -> profile edge, with extremely short latencies indicating fast failures rather than slow timeouts; logs corroborate: frontend 'Search service failed' (0 before, 1443 after) and 'Get profiles failed' (1 before, 862 after), search 'Failed to get rates from rate service' (0 before, 1442 after). Workload metrics for profile (5.77 -> 0) and rate (2.85 -> 0) dropped to zero while frontend_workload rose (6.097 -> 7.534), consistent with frontend still receiving traffic but downstream profile and rate no longer serving. No evidence of any changed edge involving reservation, user, attractions, or recommendation, and no upstream dependency of frontend is implicated.", "confidence": 0.86}
```

**logs agent** at 03:09:12: 2.06 s, 1096 tokens in (128 cached), 228 out, $0.00028, status 200, stop

```json
{"finding": "Log evidence shows a sharp onset of errors at 1777701129, ~5s after the incident start. frontend logs show 'ERROR Search service failed' (0 before, 1443 after) and 'ERROR Get profiles failed' (1 before, 862 after). search logs show 'ERROR Failed to get rates from rate service' (0 before, 1442 after), matching the 100% failure on call [search -> rate] (0.0% before, 100.0% after). rate_workload dropped from mean 2.85 to 0, and profile_workload dropped from 5.77 to 0, so the rate and profile services appear to stop serving while errors propagate up through search to frontend. Calls [frontend -> reservation], [frontend -> user], and [frontend -> attractions] show 0.0% failing after, so they are unaffected. The log pattern points to rate (and profile) as the failing downstream dependency, with search and frontend reporting the propagated failures.", "confidence": 0.85}
```

**security agent** at 03:09:12: 2.1 s, 1091 tokens in (128 cached), 270 out, $0.00031, status 200, stop

```json
{"finding": "No evidence in the provided data points to an authentication, permissions, or credentials problem. The failures are consistent with downstream service unavailability rather than access denial: frontend -> search and frontend -> profile calls go from 0.0% failing to 100.0% failing, and search -> rate goes from 0.0% to 100.0% failing, while rate_workload drops from mean 2.85 to 0, profile_workload from 5.77 to 0, and reservation_workload from 3.97 to 0.02688. Logs show frontend 'ERROR Get profiles failed' (1 before, 862 after), frontend 'ERROR Search service failed' (0 before, 1443 after), and search 'ERROR Failed to get rates from rate service' (0 before, 1442 after). The fast failure times (e.g., search -> rate 90th percentile 1.99e-05 s after vs 0.00685 s before) and frontend_error rising from 0 to 0.8006 suggest immediate connection/availability failures, not authentication rejections or permission errors. No auth, permission, or credential log lines or metrics are present in the evidence.", "confidence": 0.6}
```

**main agent** at 03:09:15: 1.94 s, 2029 tokens in (128 cached), 353 out, $0.00050, status 200, stop

```json
{
  "title": "Rate and profile services down, cascading failures to frontend",
  "summary": "At 1777701124, the rate and profile services stopped serving requests, causing search to fail when fetching rates and frontend to fail when fetching profiles. Frontend users saw 100% request failures on the affected pages, with fast connection failures propagating up the call chain.",
  "cause": "The rate and profile services became unavailable, evidenced by rate_workload dropping from 2.85 to 0 and profile_workload dropping from 5.77 to 0 immediately after 1777701124. Calls search -> rate and frontend -> profile went from 0.0% to 100.0% failing with near-zero latencies (1.99e-05 s and 1.98e-05 s), indicating immediate connection failures rather than timeouts. Logs corroborate: search logged 1442 new 'Failed to get rates from rate service' errors and frontend logged 862 new 'Get profiles failed' errors starting at 1777701129. No CPU, memory, or deployment changes were observed, and unaffected edges (frontend -> reservation, user, attractions, recommendation) remained at 0.0% failing.",
  "root_causes": [
    {"service": "rate", "fault_type": "service_down"},
    {"service": "profile", "fault_type": "service_down"}
  ],
  "propagation": [
    {"from": "rate", "to": "search"},
    {"from": "search", "to": "frontend"},
    {"from": "profile", "to": "frontend"}
  ]
}
```

## Try 2

**logs agent** at 03:09:19: 1.56 s, 1096 tokens in (896 cached), 185 out, $0.00014, status 200, stop

```json
{"finding": "Frontend ERROR logs spike immediately at 1777701129: 'Get profiles failed' goes from 1 before to 862 after, and 'Search service failed' goes from 0 before to 1443 after. Search logs also show 'Failed to get rates from rate service' going from 0 before to 1442 after, matching the 100% failure of call [search -> rate] and [frontend -> profile]/[frontend -> search]. Meanwhile profile_workload drops from 5.77 to 0 and rate_workload from 2.85 to 0, and frontend -> reservation, frontend -> user, and frontend -> attractions remain 0.0% failing. So the log evidence points to failures in the profile and rate paths (rate called via search), not reservation/user/attractions.", "confidence": 0.9}
```

**security agent** at 03:09:19: 1.96 s, 1091 tokens in (896 cached), 339 out, $0.00024, status 200, stop

```json
{"finding": "No access-control signal appears in the evidence. Authentication, permissions, and credentials are not implicated: the failing calls are frontend -> search (0.0% failing before, 100.0% after), frontend -> profile (0.0% before, 100.0% after), and search -> rate (0.0% before, 100.0% after), all with sharply lower latency after the change (e.g. search -> rate 90% within 0.00685 s before vs 1.99e-05 s after), which is consistent with immediate rejection rather than an auth handshake or credential failure. Calls to frontend -> reservation, frontend -> user, frontend -> attractions, and frontend -> recommendation remain 0.0% failing after, so no broad permission outage is present. No authentication or authorization error logs are provided; the only error logs are functional: frontend 'ERROR Get profiles failed' (1 before, 862 after), frontend 'ERROR Search service failed' (0 before, 1443 after), and search 'ERROR Failed to get rates from rate service' (0 before, 1442 after). Workload metrics for profile (5.77 before, 0 after), rate (2.85 before, 0 after), and reservation (3.97 before, 0.02688 after) drop to near zero while frontend_workload rises (6.097 before, 7.534 after), pointing to a dependency/availability fault rather than a credentials or permissions issue. Nothing of note in the access area.", "confidence": 0.6}
```

**deployments agent** at 03:09:19: 2.08 s, 1097 tokens in (896 cached), 283 out, $0.00020, status 200, stop

```json
{"finding": "Deployment/state evidence shows no restarts, readiness failures, or missing readings for any service; the only state-adjacent signals are workload drops rather than deployment changes: profile_workload fell from 5.77 to 0, rate_workload from 2.85 to 0, and reservation_workload from 3.97 to 0.02688 after 1777701124, while frontend_workload rose from 6.097 to 7.534. The failure pattern is consistent with call-path errors, not service restarts: frontend -> search and frontend -> profile went from 0.0% failing to 100.0% failing, search -> rate went from 0.0% failing to 100.0% failing, and logs at 1777701129 show frontend 'ERROR Get profiles failed' (1 before, 862 after), frontend 'ERROR Search service failed' (0 before, 1443 after), and search 'ERROR Failed to get rates from rate service' (0 before, 1442 after). Calls frontend -> reservation, frontend -> user, frontend -> attractions, and frontend -> recommendation remained 0.0% failing. Nothing in the deployment state area points to a restart or readiness event as the cause.", "confidence": 0.78}
```

**topology agent** at 03:09:19: 2.32 s, 1139 tokens in (896 cached), 242 out, $0.00018, status 200, stop

```json
{"finding": "Dependency topology: frontend fans out to attractions, profile, recommendation, reservation, search, and user; search depends on rate. Changed edges: frontend->search (0.0% -> 100.0% failing), frontend->profile (0.0% -> 100.0% failing), and search->rate (0.0% -> 100.0% failing). Unchanged edges: frontend->attractions, frontend->recommendation, frontend->reservation, and frontend->user all remain 0.0% failing. The failure pattern is consistent with a fault at the rate service propagating up through search to frontend (search logs 'Failed to get rates from rate service' and rate_workload drops from 2.85 to 0), while the separate frontend->profile failure (profile_workload 5.77 -> 0, frontend log 'Get profiles failed') points to an additional break at profile; frontend is the common dependent of both failing paths. Note the reported latencies shrink rather than grow, indicating fast failures rather than slow responses.", "confidence": 0.72}
```

**monitoring agent** at 03:09:19: 2.65 s, 1097 tokens in (896 cached), 460 out, $0.00031, status 200, stop

```json
{"finding": "Frontend is the service users complained about and shows the symptom: frontend_error rose from 0 before 1777701124 to 0.8006 after, while frontend_latency-90 dropped from 0.01032 s to 0.001558 s and frontend_latency-50 from 0.001623 s to 0.0009393 s. These fast 'failures' indicate requests are erroring out quickly rather than timing out. The failing call chain is frontend -> search -> rate: call [frontend -> search] and call [search -> rate] both went from 0.0% failing to 100.0% after, with 90th percentile times collapsing (frontend->search 0.00784 s to 0.00104 s; search->rate 0.00685 s to 1.99e-05 s). Logs corroborate: frontend 'ERROR Search service failed' (0 before, 1443 after) and 'ERROR Get profiles failed' (1 before, 862 after), and search 'ERROR Failed to get rates from rate service' (0 before, 1442 after), all starting at 1777701129. Rate-related workloads dropped to zero after the incident (rate_workload 2.85 to 0; profile_workload 5.77 to 0; reservation_workload 3.97 to 0.02688), consistent with rate (and downstream profile) being unavailable or unreachable. Calls not involving search/rate remain healthy: frontend -> reservation, frontend -> user, frontend -> attractions, frontend -> recommendation all stayed at 0.0% failing with stable latency. CPU, memory and traffic metrics show no resource saturation: frontend_cpu fell slightly (0.01121 to 0.009233) and frontend_workload rose modestly (6.097 to 7.534). The evidence points to the rate service (or its reachability) as the root cause, propagating failures through search to frontend; profile also appears affected, while reservation, user, attractions and recommendation are healthy.", "confidence": 0.82}
```

**main agent** at 03:09:21: 2.16 s, 2126 tokens in (128 cached), 395 out, $0.00054, status 200, stop

```json
{
  "title": "Rate and profile services fail, breaking frontend search and profile calls",
  "summary": "Starting at 1777701124, frontend requests began failing 100% on the search and profile paths. The rate service (called by search) and the profile service became unavailable, causing immediate errors that propagated through search to the frontend. Other frontend dependencies (reservation, user, attractions, recommendation) remained healthy.",
  "cause": "The rate service and the profile service stopped serving requests. Evidence: search logs show 'ERROR Failed to get rates from rate service' (0 before, 1442 after) and rate_workload dropped from 2.85 to 0; frontend logs show 'ERROR Get profiles failed' (1 before, 862 after) and profile_workload dropped from 5.77 to 0. The calls search -> rate and frontend -> profile went from 0.0% failing to 100.0% failing with collapsed latency (search -> rate 90th percentile 0.00685 s to 1.99e-05 s), indicating fast failures rather than slowness. No CPU, memory, or deployment/restart signals were present, and unaffected dependencies (frontend -> reservation, user, attractions, recommendation) stayed at 0.0% failing.",
  "root_causes": [
    {
      "service": "rate",
      "fault_type": "service_down"
    },
    {
      "service": "profile",
      "fault_type": "service_down"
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
    },
    {
      "from": "profile",
      "to": "frontend"
    }
  ]
}
```

## Try 3

**logs agent** at 03:09:25: 1.26 s, 1096 tokens in (896 cached), 186 out, $0.00014, status 200, stop

```json
{"finding": "Frontend and search logs show a sharp error onset at 1777701129: frontend 'Get profiles failed' rose from 1 before to 862 after, and frontend 'Search service failed' rose from 0 before to 1443 after. Search logged 'Failed to get rates from rate service' 0 before to 1442 after. This aligns with 100.0% failing calls frontend -> search, frontend -> profile, and search -> rate after 1777701124, while frontend -> reservation, frontend -> user, frontend -> attractions, and frontend -> recommendation stayed at 0.0% failing. The logs therefore point to failures propagating from rate through search to frontend, and from profile to frontend; no error-log evidence of note was shown for reservation, user, attractions, or recommendation.", "confidence": 0.9}
```

**topology agent** at 03:09:25: 1.37 s, 1139 tokens in (896 cached), 274 out, $0.00020, status 200, stop

```json
{"finding": "Dependency topology from evidence: frontend calls attractions, profile, recommendation, reservation, search, and user; search calls rate. Changed calls: frontend -> search (0.0% failing before, 100.0% after), frontend -> profile (0.0% failing before, 100.0% after), and search -> rate (0.0% failing before, 100.0% after). Unchanged calls: frontend -> reservation, frontend -> user, frontend -> attractions, and frontend -> recommendation all remain 0.0% failing after. The failing chain is frontend -> search -> rate plus the direct frontend -> profile call; search logs 'Failed to get rates from rate service' (0 before, 1442 after) and frontend logs 'Get profiles failed' (1 before, 862 after) and 'Search service failed' (0 before, 1443 after). Workload on profile and rate dropped to 0 after 1777701124 (profile_workload 5.77 -> 0, rate_workload 2.85 -> 0), consistent with those dependencies failing. No topology change is shown, only call failures along the frontend -> search -> rate path and frontend -> profile.", "confidence": 0.85}
```

**monitoring agent** at 03:09:25: 1.48 s, 1097 tokens in (896 cached), 232 out, $0.00017, status 200, stop

```json
{
  "finding": "The frontend shows 100% failing requests after 1777701124, with errors in logs for 'Get profiles failed' (862 lines after) and 'Search service failed' (1443 lines after). Calls from frontend to search and profile have 100% failure after, while other calls (reservation, user, attractions, recommendation) remain at 0% failure. Search logs show 'Failed to get rates from rate service' (1442 lines after), and the call search->rate has 100% failure after. Workload metrics for profile, rate, and reservation dropped to near zero after the onset, suggesting these services stopped receiving traffic, possibly due to failures upstream. Frontend latency-90 decreased from 0.01032 s to 0.001558 s, consistent with fast failures. CPU and memory metrics are not provided, but frontend_cpu decreased slightly. The evidence points to a failure originating in the rate service or its communication with search, causing search and profile calls to fail, which then propagates to frontend errors.",
  "confidence": 0.9
}
```

**security agent** at 03:09:25: 1.57 s, 1091 tokens in (896 cached), 283 out, $0.00020, status 200, stop

```json
{"finding": "No evidence in the provided data points to an authentication, permission, or credential problem. The failures are not 401/403-style selective rejections: calls frontend->search, frontend->profile, and search->rate go from 0.0% failing to 100.0% failing, while frontend->reservation, frontend->user, frontend->attractions, and frontend->recommendation remain at 0.0% failing. Logs show 'ERROR Get profiles failed' (862 after), 'ERROR Search service failed' (1443 after), and '[search] ERROR Failed to get rates from rate service' (1442 after), with no mention of auth, tokens, or credentials. Workload metrics for profile (5.77 to 0), rate (2.85 to 0), and reservation (3.97 to 0.02688) drop to near zero, consistent with requests aborting quickly rather than being denied access. frontend_error rises from 0 to 0.8006 and frontend_workload rises from 6.097 to 7.534, while latencies fall (frontend_latency-90 0.01032 to 0.001558), indicating fast failures. Nothing of note in the authentication/permissions/credentials area.", "confidence": 0.75}
```

**deployments agent** at 03:09:25: 1.75 s, 1097 tokens in (896 cached), 279 out, $0.00020, status 200, stop

```json
{"finding": "Deployment-state evidence shows no restarts, readiness failures, or missing readings for any service — nothing of note in my area. The failure pattern is instead consistent with a sharp drop in downstream workload/traffic rather than a deployment event: profile_workload fell from 5.77 to 0, rate_workload from 2.85 to 0, reservation_workload from 3.97 to 0.02688 in the 5min after 1777701124, while frontend_workload rose from 6.097 to 7.534. Calls frontend->profile, frontend->search, and search->rate went 0.0% failing to 100.0% failing with latencies collapsing (e.g. search->rate 90th percentile 0.00685 s to 1.99e-05 s), and logs show 'Get profiles failed' (1 before, 862 after), 'Search service failed' (0 before, 1443 after) at 1777701129 and search 'Failed to get rates from rate service' (0 before, 1442 after). Calls to reservation, user, attractions and recommendation remained 0.0% failing. No restart/readiness/missing-reading signal indicates a deployment cause.", "confidence": 0.6}
```

**main agent** at 03:09:27: 2.04 s, 1867 tokens in (128 cached), 389 out, $0.00049, status 200, stop

```json
{"title": "Rate service failure breaks search and profile, causing frontend errors", "summary": "Starting at 1777701124, the rate service stopped serving requests, causing search's calls to rate to fail 100% and frontend's calls to search to fail 100%. Frontend also lost profile calls, and its logs show 862 'Get profiles failed' and 1443 'Search service failed' errors after the onset. All other frontend dependencies (reservation, user, attractions, recommendation) remained healthy.", "cause": "The rate service appears to have gone down or become unreachable. Evidence: search->rate calls went from 0.0% to 100.0% failing after 1777701124, with search logging 'Failed to get rates from rate service' 1442 times after (0 before); rate_workload dropped from 2.85 to 0 and search->rate latency collapsed from 0.00685 s to 1.99e-05 s, consistent with immediate connection failures rather than slowness. The profile service shows the same signature (profile_workload 5.77 -> 0, frontend->profile 0.0% -> 100.0% failing, 'Get profiles failed' 1 -> 862), indicating profile also stopped accepting requests. No restarts, readiness failures, or auth errors were observed, so the fault is a service availability failure (service_down) rather than deployment or security.", "root_causes": [{"service": "rate", "fault_type": "service_down"}, {"service": "profile", "fault_type": "service_down"}], "propagation": [{"from": "rate", "to": "search"}, {"from": "search", "to": "frontend"}, {"from": "profile", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | At 1777701124, the rate and profile services stopped serving requests | it makes no statement the records cover |
| not_enough_evidence | The rate and profile services stopping caused search to fail when fetching rates and frontend to fail when fetching profiles | it makes no statement the records cover |
| not_enough_evidence | Frontend users saw 100% request failures on the affected pages | it makes no statement the records cover |
| not_enough_evidence | Fast connection failures propagated up the call chain | it makes no statement the records cover |
| not_enough_evidence | The rate and profile services became unavailable | it makes no statement the records cover |
| not_enough_evidence | Rate_workload dropped from 2.85 to 0 immediately after 1777701124 | rate workload went from 2.85 to 0; not checked: immediately |
| not_enough_evidence | Profile_workload dropped from 5.77 to 0 immediately after 1777701124 | profile workload went from 5.77 to 0; not checked: immediately |
| supported | Calls from search to rate went from 0.0% to 100.0% failing | search -> rate: share went from 0 to 100 |
| supported | Calls from frontend to profile went from 0.0% to 100.0% failing | frontend -> profile: share went from 0 to 100 |
| not_enough_evidence | The failing search-to-rate and frontend-to-profile calls had near-zero latencies of 1.99e-05 s and 1.98e-05 s, respectively | it states no change or value to check |
| not_enough_evidence | The near-zero latencies indicate immediate connection failures rather than timeouts | it states no change or value to check |
| supported | Search logged 1442 new 'Failed to get rates from rate service' errors starting at 1777701129 | quotes a recorded log line |
| supported | Frontend logged 862 new 'Get profiles failed' errors starting at 1777701129 | quotes a recorded log line |
| not_enough_evidence | No CPU, memory, or deployment changes were observed | it states no change or value to check |
| not_enough_evidence | Unaffected edges from frontend to reservation, user, attractions, and recommendation remained at 0.0% failing | it makes no statement the records cover |
