# orca-ea51c5a3, hybrid

- System: hs
- True cause: geo (service_down)
- Cost: $0.0067 for 21 calls, 28.1 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | geo (service_down) | yes | yes |
| 2 | geo (service_down) | yes | yes |
| 3 | geo (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 99.6% after; 90% finished within 0.0126 s before, 0.000614 s after

## Evidence shown (40 lines)

```text
call [frontend -> search] 0.0% failing before, 99.6% after; 90% finished within 0.00817 s before, 0.000475 s after
metric search_latency-90: mean 0.007854 in the 5min before 1777686933, 0.0001444 in the 5min after
metric search_error: mean 0 in the 5min before 1777686933, 0.9955 in the 5min after
metric search_cpu: mean 0.006838 in the 5min before 1777686933, 2.712 in the 5min after
call [search -> geo] 0.0% failing before, 99.6% after; 90% finished within 0.000515 s before, 2.08e-05 s after
service geo: no CPU or memory readings after 1777686933
metric frontend_error: mean 0 in the 5min before 1777686933, 0.5122 in the 5min after
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00321 s before, 0.00298 s after
metric reservation_latency-90: mean 0.002939 in the 5min before 1777686933, 0.002004 in the 5min after
metric reservation_error: mean 0 in the 5min before 1777686933, 0 in the 5min after
metric reservation_cpu: mean 0.008292 in the 5min before 1777686933, 0.001202 in the 5min after
metric frontend_latency-90: mean 0.0114 in the 5min before 1777686933, 0.001517 in the 5min after
metric frontend_latency-50: mean 0.001662 in the 5min before 1777686933, 0.000678 in the 5min after
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.00166 s before, 0.0007 s after
metric frontend_workload: mean 2.261 in the 5min before 1777686933, 3.004 in the 5min after
metric geo_workload: mean 0.9503 in the 5min before 1777686933, 0 in the 5min after
metric profile_workload: mean 1.74 in the 5min before 1777686933, 0.8543 in the 5min after
metric rate_workload: mean 0.8802 in the 5min before 1777686933, 0 in the 5min after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00736 s before, 0.000263 s after
metric search_latency-50: mean 0.002685 in the 5min before 1777686933, 0.0001207 in the 5min after
metric frontend_cpu: mean 0.01115 in the 5min before 1777686933, 0.008671 in the 5min after
metric profile_latency-90: mean 0.001372 in the 5min before 1777686933, 0.0003901 in the 5min after
metric user_workload: mean 0.4168 in the 5min before 1777686933, 0.5273 in the 5min after
call [frontend -> user] no requests before, 60 after with 0.0% failing
metric search_workload: mean 1.017 in the 5min before 1777686933, 1.498 in the 5min after
metric reservation_workload: mean 0.8902 in the 5min before 1777686933, 0.006675 in the 5min after
metric attractions_workload: mean 0.3968 in the 5min before 1777686933, 0.4505 in the 5min after
call [frontend -> attractions] no requests before, 58 after with 0.0% failing
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.00052 s before, 0.000496 s after
metric user_latency-50: mean 0.0001126 in the 5min before 1777686933, 0.0001086 in the 5min after
metric memcached-rate-1_cpu: mean 0.0003392 in the 5min before 1777686933, 8.324e-05 in the 5min after
metric user_latency-90: mean 0.0001309 in the 5min before 1777686933, 0.0001289 in the 5min after
metric profile_cpu: mean 0.006295 in the 5min before 1777686933, 0.002991 in the 5min after
metric reservation_latency-50: mean 0.0006862 in the 5min before 1777686933, 0.002004 in the 5min after
metric rate_cpu: mean 0.006299 in the 5min before 1777686933, 0.0008826 in the 5min after
metric frontend_mem: mean 3.081e+07 in the 5min before 1777686933, 3.134e+07 in the 5min after
metric memcached-profile-1_cpu: mean 0.0005962 in the 5min before 1777686933, 0.0003208 in the 5min after
metric recommendation_workload: mean 0.7202 in the 5min before 1777686933, 0.7342 in the 5min after
metric profile_latency-50: mean 0.0003152 in the 5min before 1777686933, 0.0003424 in the 5min after
metric user_cpu: mean 0.002016 in the 5min before 1777686933, 0.001813 in the 5min after
```

## Try 1

**deployments agent** at 03:38:34: 1.37 s, 1870 tokens in (256 cached), 182 out, $0.00035, status 200, stop

```json
{"finding": "The geo service disappeared at the incident onset: 'service geo: no CPU or memory readings after 1777686933', and geo_workload dropped from 0.9503 to 0. search's own metrics show it alive but badly degraded (search_cpu 0.006838 -> 2.712, search_error 0 -> 0.9955, search_latency-90 0.007854 -> 0.0001444), and its calls to geo fail 99.6% after versus 0.0% before, while search -> rate stayed at 0.0% failing. So geo is gone (not merely restarted — no readings at all), and search is stuck failing on geo calls after the outage. No other service shows missing readings or restart evidence in the supplied data.", "confidence": 0.78}
```

**security agent** at 03:38:34: 1.38 s, 1864 tokens in (256 cached), 146 out, $0.00033, status 200, stop

```json
{"finding": "No access-control, authentication, permission or credential evidence is present. The evidence contains only latency, error, CPU, memory and workload metrics plus call results; there are no authentication failures, permission denials, credential errors, or access-log entries to assess. The notable anomaly is elsewhere: geo has no CPU or memory readings after 1777686933, and search shows 99.6% failing calls to geo after that time with search_error rising from 0 to 0.9955 and search_cpu rising from 0.006838 to 2.712. That is a service-availability/geolocation fault, not an access-control finding.", "confidence": 0.9}
```

**monitoring agent** at 03:38:34: 1.44 s, 1870 tokens in (256 cached), 206 out, $0.00037, status 200, stop

```json
{"finding": "The failure originates in the search service and its dependency on geo. search_error rose from 0 to 0.9955 and search_cpu from 0.006838 to 2.712 after 1777686933, while search_latency-90 fell from 0.007854 to 0.0001444; frontend -> search failures rose to 99.6% and frontend_error to 0.5122. search -> geo also failed 99.6%, and geo has no CPU or memory readings after 1777686933, with geo_workload dropping from 0.9503 to 0. That indicates geo disappeared at the onset, causing search calls to geo to fail and frontend requests through search to fail. Other frontend dependencies (reservation, profile, user, attractions, recommendation) and their own metrics stayed healthy, so the fault is in the geo path rather than the frontend.", "confidence": 0.9}
```

**topology agent** at 03:38:34: 2.57 s, 1916 tokens in (256 cached), 398 out, $0.00049, status 200, stop

```json
{"finding": "The failure path is frontend -> search -> geo. frontend's calls to search went from 0.0% failing to 99.6% failing at 1777686933, and search's own metrics confirm a fault inside search: search_error rose from 0 to 0.9955 and search_cpu from 0.006838 to 2.712 (a ~400x CPU spike), while search_latency-90 dropped from 0.007854 to 0.0001444 — consistent with search failing fast rather than being slow. search's downstream call to geo also went to 99.6% failing, and geo has no CPU or memory readings after 1777686933, so geo was gone from that time onward (geo_workload fell from 0.9503 to 0). search's other downstream call, to rate, stayed at 0.0% failing, so search was still running and capable of issuing calls. frontend itself shows frontend_error rising from 0 to 0.5122 and frontend_workload rising from 2.261 to 3.004, i.e. frontend is the victim propagating failures upward, not the origin. All other dependencies (reservation, profile, recommendation, user, attractions) show 0.0% failing and normal or improved latency, so they are not implicated. Note the apparent latency improvement (frontend_latency-90 0.0114 -> 0.001517) is an artifact of fast-failing 99.6% of requests. Conclusion: geo became unavailable at 1777686933, breaking search's calls to geo; search then failed ~99.6% of requests with a CPU spike, and frontend's calls to search failed accordingly. The proximate cause is the loss of geo, with search as the failing intermediary.", "confidence": 0.9}
```

**logs agent** at 03:38:34: 2.68 s, 1869 tokens in (256 cached), 315 out, $0.00043, status 200, stop

```json
{"finding": "The failure is downstream of search: frontend -> search calls went from 0.0% failing to 99.6% failing with latency-90 dropping from 0.00817 s to 0.000475 s, and search's own metrics confirm the fault (search_error 0 -> 0.9955, search_cpu 0.006838 -> 2.712, search_latency-90 0.007854 -> 0.0001444). The direct cause is the disappearance of geo: 'service geo: no CPU or memory readings after 1777686933' and geo_workload 0.9503 -> 0, while call [search -> geo] went to 99.6% failing (0.000515 s -> 2.08e-05 s). Search CPU spike and errors are consistent with it failing fast on geo being unavailable. Other dependencies show no failures: frontend -> reservation 0.0%, frontend -> profile 0.0%, frontend -> recommendation 0.0%, search -> rate 0.0%, and new frontend -> user (60 requests, 0.0% failing) and frontend -> attractions (58 requests, 0.0% failing) are healthy. frontend_error rose 0 -> 0.5122 and frontend_latency-90 fell 0.0114 -> 0.001517, reflecting fast failures propagated from search.", "confidence": 0.93}
```

**main agent** at 03:38:37: 2.57 s, 1944 tokens in (128 cached), 400 out, $0.00051, status 200, stop

```json
{"title": "Geo service outage broke search, causing frontend failures", "summary": "The geo service disappeared at 1777686933, with no CPU or memory readings afterward and geo_workload dropping from 0.9503 to 0. search's calls to geo then failed 99.6%, and search itself failed requests with search_error rising from 0 to 0.9955 and search_cpu from 0.006838 to 2.712. frontend -> search failures reached 99.6%, producing the user-visible slow/failing requests.", "cause": "The root cause is the geo service going down at 1777686933: 'service geo: no CPU or memory readings after 1777686933' and geo_workload fell from 0.9503 to 0. search remained alive but its call [search -> geo] went to 99.6% failing (0.000515 s -> 2.08e-05 s), while search -> rate stayed at 0.0% failing. search's own metrics show the resulting fast-failure behavior: search_error 0 -> 0.9955, search_cpu 0.006838 -> 2.712, and search_latency-90 0.007854 -> 0.0001444. frontend -> search then failed 99.6%, with frontend_error 0 -> 0.5122 and frontend_latency-90 0.0114 -> 0.001517 (fast failures). Other dependencies (reservation, profile, recommendation, user, attractions) stayed at 0.0% failing.", "root_causes": [{"service": "geo", "fault_type": "service_down"}], "propagation": [{"from": "geo", "to": "search"}, {"from": "search", "to": "frontend"}]}
```

## Try 2

**security agent** at 03:38:42: 1.33 s, 1864 tokens in (1664 cached), 209 out, $0.00016, status 200, stop

```json
{"finding": "In the access/authentication/permissions/credentials area the evidence shows nothing of note: no authentication, authorization, permission, or credential error signatures appear in the data. The only directly relevant access signal is the disappearance of geo from telemetry — 'service geo: no CPU or memory readings after 1777686933' — while calls [search -> geo] failed 99.6% after (vs 0.0% before) and geo_workload dropped from 0.9503 to 0. This is consistent with geo being unreachable/stopped rather than an access-control denial; no credential or permission evidence is present. Separately, search itself shows metric search_error 0 -> 0.9955, search_cpu 0.006838 -> 2.712, and search_latency-90 0.007854 -> 0.0001444, which is a reachability/failure symptom rather than an access finding.", "confidence": 0.6}
```

**logs agent** at 03:38:42: 1.61 s, 1869 tokens in (1664 cached), 286 out, $0.00021, status 200, stop

```json
{"finding": "The evidence shows that geo stopped running at 1777686933: 'service geo: no CPU or memory readings after 1777686933' and geo_workload dropped from 0.9503 to 0. The search service's own metrics degraded sharply at the same time: search_error rose from 0 to 0.9955, search_cpu rose from 0.006838 to 2.712, and search_latency-90 fell from 0.007854 to 0.0001444 (consistent with fast failures). Calls from search to geo show 0.0% failing before, 99.6% after, and 90% finished within 0.000515 s before vs 2.08e-05 s after. This propagates to the frontend: call [frontend -> search] 0.0% failing before, 99.6% after; frontend_error rose from 0 to 0.5122; frontend_latency-90 fell from 0.0114 to 0.001517. Other frontend dependencies (reservation, profile, recommendation, user, attractions) show 0.0% failing, so the fault is at geo (which disappeared) and its direct caller search, not at the frontend or other services.", "confidence": 0.9}
```

**topology agent** at 03:38:42: 1.9 s, 1916 tokens in (1664 cached), 351 out, $0.00025, status 200, stop

```json
{"finding": "Dependency chain: frontend -> search -> geo. The only call path that changed to failing is frontend -> search (0.0% failing before, 99.6% after) and search -> geo (0.0% failing before, 99.6% after). search's own metrics corroborate a fault at search: search_error rose from 0 to 0.9955 and search_cpu jumped from 0.006838 to 2.712 in the 5min after 1777686933. geo is gone: 'service geo: no CPU or memory readings after 1777686933', and geo_workload fell from 0.9503 to 0. Search's other downstream, rate, showed 0.0% failing (search -> rate) with rate_workload dropping to 0 and rate_cpu falling to 0.0008826, so rate was not the failing dependency. frontend's other calls (reservation, profile, recommendation, user, attractions) all had 0.0% failing, and frontend_error rose only to 0.5122 as a consequence of the search failure. Other services (reservation, profile, user, recommendation) kept normal error/latency readings. So the failing edge is frontend -> search, with search itself erroring and consuming high CPU, and its downstream geo having disappeared at 1777686933; search -> geo failure is consistent with geo being down rather than search misbehaving toward geo, but search's own error and CPU spike indicate the fault is at search (or the geo dependency failure is surfacing through search).", "confidence": 0.85}
```

**deployments agent** at 03:38:42: 1.92 s, 1870 tokens in (1664 cached), 367 out, $0.00026, status 200, stop

```json
{"finding": "The geo service is gone: there are no CPU or memory readings for geo after 1777686933, and geo_workload drops from 0.9503 to 0. The search service shows a sharp degradation starting at that same time: search_error rises from 0 to 0.9955, search_cpu jumps from 0.006838 to 2.712, and search_latency-90 falls from 0.007854 to 0.0001444 while search_latency-50 falls from 0.002685 to 0.0001207. The call [search -> geo] shows 99.6% failing after versus 0.0% before, consistent with search failing fast because geo is unavailable. This propagates to frontend: call [frontend -> search] is 99.6% failing after, frontend_error rises from 0 to 0.5122, and frontend_latency-90 drops from 0.0114 to 0.001517 (fast failures). Other dependencies of frontend and search behaved normally: frontend -> reservation, frontend -> profile, frontend -> recommendation, and search -> rate all show 0.0% failing after, with reservation_error and rate_cpu unchanged or lower. Frontend itself still has CPU and memory readings (frontend_cpu 0.01115 to 0.008671, frontend_mem 3.081e+07 to 3.134e+07), so frontend did not disappear. The evidence points to the disappearance of geo at 1777686933 as the trigger, with search surfacing the failures and frontend reporting the user-visible symptom.", "confidence": 0.85}
```

**monitoring agent** at 03:38:42: 2.13 s, 1870 tokens in (1664 cached), 333 out, $0.00024, status 200, stop

```json
{"finding": "The failure path is frontend -> search, not search -> geo's own health: call [frontend -> search] went from 0.0% failing to 99.6% failing, and search_error rose from 0 to 0.9955. But search itself shows high CPU (search_cpu mean 0.006838 before, 2.712 after) while its latency-90 dropped (0.007854 -> 0.0001444) and search_latency-50 dropped (0.002685 -> 0.0001207), with search_workload rising (1.017 -> 1.498). That pattern is consistent with search failing fast rather than being slow. Downstream, geo has no CPU or memory readings after 1777686933, and geo_workload fell from 0.9503 to 0; call [search -> geo] shows 99.6% failing. So geo disappeared at the incident time, and search's calls to geo fail. However, frontend -> reservation, frontend -> profile, frontend -> recommendation and frontend -> user all stayed at 0.0% failing, and frontend_error rose only to 0.5122 while frontend_latency-90 fell (0.0114 -> 0.001517). The immediate cause of the frontend failures is search returning errors at 99.6%, with geo unavailable after 1777686933 as the upstream trigger; search's elevated CPU (2.712) is a notable secondary anomaly.", "confidence": 0.82}
```

**main agent** at 03:38:44: 1.61 s, 2241 tokens in (128 cached), 297 out, $0.00050, status 200, stop

```json
{
  "title": "Geo service outage causes search and frontend failures",
  "summary": "The geo service stopped running at 1777686933, causing all search calls to geo to fail. This propagated through search to the frontend, where requests slowed or failed for users. Other frontend dependencies remained healthy.",
  "cause": "The root cause is geo being down: there are no CPU or memory readings for geo after 1777686933, and geo_workload dropped from 0.9503 to 0. Call [search -> geo] went from 0.0% failing to 99.6% failing. Search surfaced the failure: search_error rose from 0 to 0.9955 and call [frontend -> search] went from 0.0% failing to 99.6% failing, which raised frontend_error to 0.5122. Search's high CPU (search_cpu 0.006838 -> 2.712) and lower latency are consistent with fast failure handling rather than search being the origin.",
  "root_causes": [
    {
      "service": "geo",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "geo",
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

**logs agent** at 03:38:47: 1.61 s, 1869 tokens in (1664 cached), 303 out, $0.00022, status 200, stop

```json
{"finding": "The log evidence points to geo as the root cause. service geo has no CPU or memory readings after 1777686933, and metric geo_workload dropped from 0.9503 before to 0 after, indicating geo went down at that time. Consequently, search (which calls geo) shows search_cpu rising from 0.006838 to 2.712, search_error from 0 to 0.9955, and search_latency-90 falling from 0.007854 to 0.0001444 as calls fail fast; call [search -> geo] went from 0.0% failing to 99.6% failing. This propagates to call [frontend -> search] (0.0% to 99.6% failing) and frontend_error (0 to 0.5122). frontend_latency-90 dropped from 0.0114 to 0.001517 and frontend_latency-50 from 0.001662 to 0.000678, consistent with fast failures rather than slowness. Other dependencies (reservation, profile, recommendation, user, attractions) show 0.0% failures and normal or improved latency, and rate_workload also dropped from 0.8802 to 0, so the failure is specifically geo's disappearance, with search erroring at high CPU as a secondary effect.", "confidence": 0.9}
```

**security agent** at 03:38:47: 1.75 s, 1864 tokens in (1664 cached), 177 out, $0.00014, status 200, stop

```json
{"finding": "No evidence of an authentication, permission, or credential problem. All observed calls have 0.0% failures except frontend -> search (99.6% failing after 1777686933) and search -> geo (99.6% failing after 1777686933). Other calls, including frontend -> reservation, frontend -> profile, frontend -> recommendation, frontend -> user, frontend -> attractions, and search -> rate, show 0.0% failing, and new frontend -> user and frontend -> attractions calls after the incident have 0.0% failing. No access-control or credential-related metrics or events are present. The failure pattern instead points to search and the disappearance of geo (no CPU or memory readings after 1777686933), not to authentication or authorization.", "confidence": 0.95}
```

**topology agent** at 03:38:47: 1.89 s, 1916 tokens in (1664 cached), 185 out, $0.00015, status 200, stop

```json
{
  "finding": "The evidence shows that the geo service disappeared at 1777686933: it has no CPU or memory readings after that time and its workload dropped to 0. Calls from search to geo began failing at 99.6% and became extremely fast for the successful ones. Simultaneously, search itself showed a spike in CPU (mean 2.712 vs 0.006838), error rate (0.9955 vs 0), and a drop in latency-90 from 0.007854 to 0.0001444, consistent with failing fast. Other services and calls (e.g., frontend to reservation, profile, recommendation, user, attractions) remained healthy or showed no failures. Thus the topology indicates that search depends on geo, and the failure of geo caused search to fail, propagating errors to frontend.",
  "confidence": 0.95
}
```

**monitoring agent** at 03:38:47: 2.19 s, 1870 tokens in (1664 cached), 427 out, $0.00029, status 200, stop

```json
{"finding": "The failure centers on search and its dependency geo. call [frontend -> search] went from 0.0% failing before to 99.6% after, and metric search_error rose from 0 to 0.9955 while search_latency-90 fell from 0.007854 to 0.0001444 — fast failures, not slow ones. search_cpu jumped from 0.006838 to 2.712 (roughly 400x), the only large CPU spike in the evidence, and search_workload rose from 1.017 to 1.498. call [search -> geo] also went to 99.6% failing, and service geo has no CPU or memory readings after 1777686933 with geo_workload dropping from 0.9503 to 0, so geo appears to have gone away at the onset. Notably, call [search -> rate] stayed at 0.0% failing (latency 0.00736 -> 0.000263), so search itself was still responding to some dependencies while failing on geo. Other frontend dependencies were healthy: call [frontend -> reservation] 0.0% failing, [frontend -> profile] 0.0% failing, [frontend -> recommendation] 0.0% failing, and new calls [frontend -> user] and [frontend -> attractions] at 0.0% failing. frontend_error rose from 0 to 0.5122 and frontend_latency-90 fell from 0.0114 to 0.001517 (consistent with fast failures propagating from search); frontend_cpu, frontend_mem, reservation, profile, rate and user metrics stayed normal or lower. Conclusion: the fault is at geo (gone after 1777686933) and/or in search's handling of geo, with search's CPU spike and 99.6% error rate as the main anomaly; frontend is only the victim.", "confidence": 0.85}
```

**deployments agent** at 03:38:47: 2.6 s, 1870 tokens in (1664 cached), 221 out, $0.00017, status 200, stop

```json
{"finding": "The geo service has no CPU or memory readings after 1777686933, indicating it disappeared at the onset. Search shows a massive CPU spike (mean 0.006838 before to 2.712 after), search_error mean 0 to 0.9955, and search_latency-90 dropping from 0.007854 to 0.0001444; call [search -> geo] fails 99.6% after with latency dropping from 0.000515 s to 2.08e-05 s, and geo_workload drops from 0.9503 to 0. This is consistent with geo being gone and search failing fast on calls to it. Frontend errors rise (0 to 0.5122) and call [frontend -> search] fails 99.6%. Other services (reservation, profile, user, rate, recommendation) show no failures and reduced latency/workload, so the fault is localized to geo's disappearance and search's handling of it.", "confidence": 0.9}
```

**main agent** at 03:38:50: 2.01 s, 2006 tokens in (128 cached), 350 out, $0.00049, status 200, stop

```json
{
  "title": "geo service disappeared, causing search and frontend failures",
  "summary": "At 1777686933 the geo service vanished from monitoring, with no CPU or memory readings afterwards and workload dropping to zero. Search, which depends on geo, began failing nearly all calls to geo (99.6%) and then failed its own requests at 99.6% while its CPU spiked roughly 400x, which propagated as fast failures to the frontend.",
  "cause": "The root cause is geo going down. geo has no CPU or memory readings after 1777686933, and geo_workload dropped from 0.9503 to 0. Search's calls to geo went from 0.0% failing to 99.6% failing, and search itself showed search_error rising from 0 to 0.9955, search_latency-90 falling from 0.007854 to 0.0001444 (fast failures), and search_cpu jumping from 0.006838 to 2.712 — consistent with search failing fast on calls to the missing geo. All other dependencies (reservation, profile, recommendation, user, attractions, rate) showed 0.0% failures, and frontend's other calls stayed healthy, confirming geo as the localized fault.",
  "root_causes": [
    {
      "service": "geo",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "geo",
      "to": "search"
    },
    {
      "from": "search",
      "to": "frontend"
    }
  ]
}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | The geo service disappeared at 1777686933 | it makes no statement the records cover |
| not_enough_evidence | After 1777686933, the geo service had no CPU or memory readings | it states no change or value to check |
| not_enough_evidence | geo_workload dropped from 0.9503 to 0 after the geo service disappeared | geo workload went from 0.9503 to 0; not checked: disappeared |
| not_enough_evidence | search's calls to geo failed 99.6% after the geo service disappeared | search -> geo: share went from 0 to 99.6; not checked: geo disappeared |
| not_enough_evidence | search failed requests, with search_error rising from 0 to 0.9955 | search error went from 0 to 0.9955; not checked: failed requests |
| supported | search_cpu rose from 0.006838 to 2.712 | search cpu went from 0.006838 to 2.712 |
| not_enough_evidence | frontend -> search failures reached 99.6% | frontend -> search: share went from 0 to 99.6; not checked: reached |
| not_enough_evidence | frontend -> search failures produced the user-visible slow/failing requests | frontend -> search: share went from 0 to 99.6; not checked: produced user-visible slow |
| not_enough_evidence | The root cause is the geo service going down at 1777686933 | it makes no statement the records cover |
| not_enough_evidence | search remained alive while its call [search -> geo] went to 99.6% failing | search -> geo: share went from 0 to 99.6; not checked: search alive |
| supported | The search -> geo call latency changed from 0.000515 s to 2.08e-05 s | search -> geo: time went from 0.000515 to 2.08e-05 |
| supported | search -> rate stayed at 0.0% failing | search -> rate: share went from 0 to 0 |
| supported | search_latency-90 changed from 0.007854 to 0.0001444 | search latency-90 went from 0.007854 to 0.0001444 |
| supported | frontend_error rose from 0 to 0.5122 | frontend error went from 0 to 0.5122 |
| not_enough_evidence | frontend_latency-90 changed from 0.0114 to 0.001517, indicating fast failures | frontend latency-90 went from 0.0114 to 0.001517; not checked: indicating fast failures |
| not_enough_evidence | Other dependencies (reservation, profile, recommendation, user, attractions) stayed at 0.0% failing | it makes no statement the records cover |
