# orca-1424f1a7, hybrid

- System: hs
- True cause: attractions (service_down)
- Cost: $0.0067 for 21 calls, 22.8 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | attractions (service_down) | yes | yes |
| 2 | attractions (service_down) | yes | yes |
| 3 | attractions (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.00185 s before, 0.000604 s after. Page 2: 0.0% failing before, 100.0% after; 90% finished within 0.00186 s before, 0.000609 s after. Page 3: 0.0% failing before, 96.4% after; 90% finished within 0.00177 s before, 0.000601 s after

## Evidence shown (40 lines)

```text
call [frontend -> attractions] 0.0% failing before, 98.9% after; 90% finished within 0.00129 s before, 1.9e-05 s after
service attractions: no CPU or memory readings after 1777686943
metric frontend_error: mean 0 in the 5min before 1777686943, 0.1933 in the 5min after
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.00113 s before, 0.00141 s after
metric frontend_workload: mean 7.991 in the 5min before 1777686943, 2.972 in the 5min after
metric frontend_latency-50: mean 0.001751 in the 5min before 1777686943, 0.001626 in the 5min after
metric search_workload: mean 3.632 in the 5min before 1777686943, 1.409 in the 5min after
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00776 s before, 0.00765 s after
metric rate_workload: mean 3.829 in the 5min before 1777686943, 1.366 in the 5min after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00687 s before, 0.00689 s after
metric attractions_workload: mean 1.466 in the 5min before 1777686943, 0 in the 5min after
metric user_workload: mean 1.46 in the 5min before 1777686943, 0.5276 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000526 s before, 0.000502 s after
metric recommendation_cpu: mean 0.002674 in the 5min before 1777686943, 3.403 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000508 s before, 0.000502 s after
metric geo_workload: mean 3.882 in the 5min before 1777686943, 1.362 in the 5min after
call [search -> geo] 0.0% failing before, 0.0% after; 90% finished within 0.000494 s before, 0.00049 s after
metric profile_workload: mean 6.115 in the 5min before 1777686943, 2.828 in the 5min after
metric recommendation_workload: mean 2.323 in the 5min before 1777686943, 0.8815 in the 5min after
metric user_latency-90: mean 0.0001311 in the 5min before 1777686943, 0.0001238 in the 5min after
metric profile_latency-90: mean 0.0008898 in the 5min before 1777686943, 0.001168 in the 5min after
metric reservation_workload: mean 3.819 in the 5min before 1777686943, 1.429 in the 5min after
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00303 s before, 0.00284 s after
metric attractions_restarts: mean 0 in the 5min before 1777686943, 5.188 in the 5min after
metric search_latency-50: mean 0.004149 in the 5min before 1777686943, 0.002618 in the 5min after
metric frontend_latency-90: mean 0.01067 in the 5min before 1777686943, 0.01076 in the 5min after
metric user_latency-50: mean 0.0001081 in the 5min before 1777686943, 0.0001042 in the 5min after
metric profile_latency-50: mean 0.000324 in the 5min before 1777686943, 0.0003058 in the 5min after
metric rate_latency-50: mean 0.0006465 in the 5min before 1777686943, 0.0006084 in the 5min after
metric memcached-profile-1_mem: mean 7.403e+06 in the 5min before 1777686943, 8.42e+06 in the 5min after
metric frontend_cpu: mean 0.01138 in the 5min before 1777686943, 0.01126 in the 5min after
metric rate_latency-90: mean 0.000802 in the 5min before 1777686943, 0.0007785 in the 5min after
metric attractions_ready: mean 1 in the 5min before 1777686943, 0 in the 5min after
metric memcached-reserve-1_mem: mean 1.164e+07 in the 5min before 1777686943, 1.316e+07 in the 5min after
metric user_cpu: mean 0.001816 in the 5min before 1777686943, 0.001896 in the 5min after
metric geo_latency-90: mean 0.0001842 in the 5min before 1777686943, 0.0001802 in the 5min after
metric frontend_mem: mean 3.492e+07 in the 5min before 1777686943, 3.492e+07 in the 5min after
metric mongodb-attractions_cpu: mean 0.003313 in the 5min before 1777686943, 0.002688 in the 5min after
metric recommendation_mem: mean 2.978e+07 in the 5min before 1777686943, 4.285e+07 in the 5min after
metric search_cpu: mean 0.006129 in the 5min before 1777686943, 0.006302 in the 5min after
```

## Try 1

**security agent** at 03:49:09: 1.36 s, 1992 tokens in (256 cached), 136 out, $0.00034, status 200, stop

```json
{"finding": "No authentication, permission, or credential evidence is present. The incident evidence instead shows attractions becoming unavailable: no CPU or memory readings after 1777686943, attractions_ready drops from 1 to 0, attractions_restarts rises from 0 to 5.188, and frontend -> attractions calls go from 0.0% failing to 98.9% failing. Other frontend dependencies (profile, search, user, recommendation, reservation) show 0.0% failing after. This points to the attractions service being down or restarting, not to an access-control or credential problem.", "confidence": 0.9}
```

**deployments agent** at 03:49:09: 1.62 s, 1998 tokens in (256 cached), 218 out, $0.00039, status 200, stop

```json
{"finding": "The attractions service stopped running at the incident onset: metric attractions_ready dropped from 1 before 1777686943 to 0 after, attractions_workload fell from 1.466 to 0, and there are no CPU or memory readings for attractions after 1777686943. At the same time attractions_restarts rose from 0 to 5.188 (mean in the 5min after), indicating repeated restarts/crash-looping. This matches the user-facing symptom: calls [frontend -> attractions] went from 0.0% failing to 98.9% failing, and frontend_error rose from 0 to 0.1933. All other services (profile, search, rate, user, geo, reservation, recommendation, frontend itself) show stable readiness/latency and no missing readings; frontend_workload dropped (7.991 to 2.972) as a consequence of failing attraction calls. Root cause is at attractions, not elsewhere.", "confidence": 0.95}
```

**topology agent** at 03:49:09: 1.86 s, 2044 tokens in (256 cached), 389 out, $0.00050, status 200, stop

```json
{"finding": "The frontend depends on attractions, profile, recommendation, reservation, search, and user; search depends on geo and rate. Only the frontend -> attractions call changed: 0.0% failing before to 98.9% after, with p90 latency dropping from 0.00129 s to 1.9e-05 s (fast failures). The attractions service itself disappeared at the incident start: no CPU or memory readings after 1777686943, attractions_ready went from mean 1 before to 0 after, attractions_workload went from 1.466 to 0, and attractions_restarts rose from 0 to 5.188 after. All other calls stayed normal: frontend -> profile 0.0% failing both periods (p90 0.00113 s to 0.00141 s), frontend -> search 0.0% failing (0.00776 s to 0.00765 s), search -> rate 0.0% failing (0.00687 s to 0.00689 s), search -> geo 0.0% failing (0.000494 s to 0.00049 s), frontend -> user 0.0% failing (0.000526 s to 0.000502 s), frontend -> recommendation 0.0% failing (0.000508 s to 0.000502 s), frontend -> reservation 0.0% failing (0.00303 s to 0.00284 s). The topology evidence points to attractions being down/restarting as the cause of the frontend failures, not to any downstream dependency of search or other frontend callees. Note recommendation_cpu rose from 0.002674 to 3.403 after, but no calls to recommendation changed.", "confidence": 0.9}
```

**logs agent** at 03:49:09: 2.06 s, 1997 tokens in (256 cached), 435 out, $0.00052, status 200, stop

```json
{"finding": "The attractions service is the clear failure point. At 1777686943, metric attractions_ready drops from mean 1 before to 0 after, attractions_workload drops from 1.466 to 0, and there are no CPU or memory readings for attractions after 1777686943, meaning the service was gone from then on. attractions_restarts rises from mean 0 before to 5.188 after. Correspondingly, call [frontend -> attractions] goes from 0.0% failing before to 98.9% after, while its measured 90th-percentile time collapses from 0.00129 s to 1.9e-05 s (fast failures). Other frontend dependencies stayed healthy: frontend -> profile 0.0% failing (0.00113 s -> 0.00141 s), frontend -> search 0.0% failing (0.00776 s -> 0.00765 s), frontend -> user 0.0% failing, frontend -> recommendation 0.0% failing, frontend -> reservation 0.0% failing. Downstream metrics for search, rate, geo, user, profile, reservation, recommendation and mongodb-attractions show no latency or error degradation; mongodb-attractions_cpu even fell slightly (0.003313 -> 0.002688). frontend_error rose from mean 0 to 0.1933 after, consistent with the failed attractions calls, while frontend_cpu (0.01138 -> 0.01126) and frontend_mem (3.492e+07 unchanged) are normal. Note recommendation_cpu jumps from 0.002674 to 3.403 after, but recommendation calls and workload (2.323 -> 0.8815) show no failures or slowdown, so it is likely a side effect of reduced/scaled load rather than the cause. Overall the logs point to attractions being down/restarting from 1777686943, causing the frontend failures.", "confidence": 0.93}
```

**monitoring agent** at 03:49:09: 2.14 s, 1998 tokens in (256 cached), 288 out, $0.00043, status 200, stop

```json
{"finding": "The evidence points to the attractions service as the failure source. At 1777686943, attractions stopped producing CPU/memory readings ('no CPU or memory readings after 1777686943'), its ready metric dropped from mean 1 to 0, and its restart metric rose from 0 to 5.188 in the 5min after. Correspondingly, frontend's calls to attractions went from 0.0% failing to 98.9% failing, and frontend_error rose from 0 to 0.1933. Other frontend dependencies stayed healthy: calls to profile, search, user, recommendation and reservation all remained 0.0% failing with similar latency, and those services' own latency/workload readings are normal. The frontend itself shows normal CPU (0.01138 -> 0.01126) and memory (3.492e+07 -> 3.492e+07); its reduced workload (7.991 -> 2.972) is consistent with requests failing fast rather than with a frontend fault. Recommendation_cpu rose sharply (0.002674 -> 3.403) but recommendation calls from frontend stayed 0.0% failing and fast, so that is not the cause of the user-visible failures. The symptom is therefore explained by attractions being down/restarting.", "confidence": 0.9}
```

**main agent** at 03:49:11: 1.72 s, 2243 tokens in (256 cached), 312 out, $0.00049, status 200, stop

```json
{
  "title": "Attractions service down/restarting caused frontend failures",
  "summary": "At 1777686943 the attractions service stopped running and began restarting repeatedly, causing frontend calls to attractions to fail almost completely. Frontend requests that depend on attractions failed, producing the user-visible 100% failure rate, while all other frontend dependencies remained healthy.",
  "cause": "The root cause is the attractions service being down/crash-looping. Evidence: attractions_ready dropped from mean 1 to 0; attractions_workload fell from 1.466 to 0; attractions_restarts rose from mean 0 to 5.188 after 1777686943; and there are no CPU or memory readings for attractions after 1777686943. Correspondingly, call [frontend -> attractions] went from 0.0% failing to 98.9% failing with p90 latency collapsing from 0.00129 s to 1.9e-05 s, indicating fast failures. All other frontend dependencies (profile, search, user, recommendation, reservation) stayed at 0.0% failing, and their downstream services showed normal latency and workload.",
  "root_causes": [
    {
      "service": "attractions",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "attractions",
      "to": "frontend"
    }
  ]
}
```

## Try 2

**deployments agent** at 03:49:15: 1.59 s, 1998 tokens in (1792 cached), 174 out, $0.00014, status 200, stop

```json
{"finding": "The attractions service is the clear deployment/state anomaly: metric attractions_ready went from mean 1 before 1777686943 to 0 after, metric attractions_restarts rose from 0 to 5.188 in the 5min after, and there are no CPU or memory readings for attractions after 1777686943, meaning the service was gone from then on. attractions_workload dropped from 1.466 to 0. Consistent with this, call [frontend -> attractions] went from 0.0% failing before to 98.9% after, while other frontend calls (profile, search, user, recommendation, reservation) remained at 0.0% failing. No other service shows missing readings or restart/readiness anomalies in the evidence provided.", "confidence": 0.95}
```

**security agent** at 03:49:15: 1.59 s, 1992 tokens in (1792 cached), 147 out, $0.00012, status 200, stop

```json
{"finding": "No authentication, permission, or credential evidence is present in the supplied telemetry. The evidence shows attractions became unavailable at 1777686943: 'service attractions: no CPU or memory readings after 1777686943', attractions_ready changed from 1 to 0, and attractions_restarts rose from 0 to 5.188, while call [frontend -> attractions] went from 0.0% failing to 98.9% failing. Other frontend dependencies remained at 0.0% failing. These are availability and restart signals, not access-control findings; no evidence of unauthorized access, permission changes, or credential misuse is shown.", "confidence": 0.9}
```

**logs agent** at 03:49:15: 1.71 s, 1997 tokens in (1792 cached), 207 out, $0.00016, status 200, stop

```json
{"finding": "The logs/metrics point to the attractions service failing at 1777686943: attractions shows no CPU or memory readings after that time, attractions_ready drops from 1 to 0, attractions_restarts rise from 0 to 5.188 per 5min after, and attractions_workload falls from 1.466 to 0. Correspondingly, calls [frontend -> attractions] go from 0.0% failing before to 98.9% after (and latency collapses from 0.00129 s to 1.9e-05 s, consistent with immediate failure), while frontend_error rises from 0 to 0.1933. Other frontend dependencies (profile, search, user, recommendation, reservation) remain at 0.0% failing with normal latencies, and their backend services' own metrics are normal, so the fault is isolated to attractions rather than frontend or the other backends.", "confidence": 0.93}
```

**topology agent** at 03:49:15: 2.0 s, 2044 tokens in (1792 cached), 284 out, $0.00021, status 200, stop

```json
{"finding": "The only call path that changed is frontend -> attractions: 0.0% failing before vs 98.9% after, and its 90th-percentile duration collapsed from 0.00129 s to 1.9e-05 s (i.e. calls return/fail almost instantly rather than hanging). This coincides exactly with attractions itself disappearing: metric attractions: no CPU or memory readings after 1777686943, attractions_ready drops from mean 1 before to 0 after, attractions_workload drops from 1.466 to 0, and attractions_restarts rises from 0 to 5.188 in the 5min after. All other frontend dependencies (profile, search, user, recommendation, reservation) show 0.0% failing before and after with unchanged latency, and downstream calls search -> geo and search -> rate are also 0.0% failing and unchanged. So the topology points to attractions as the failed dependency of frontend, not to frontend or to the other callees. Note also recommendation_cpu jumps from 0.002674 to 3.403 and recommendation_mem from 2.978e+07 to 4.285e+07 after the same time, which is an anomaly outside the changed call path and may warrant separate investigation.", "confidence": 0.9}
```

**monitoring agent** at 03:49:15: 2.94 s, 1998 tokens in (1792 cached), 588 out, $0.00039, status 200, stop

```json
{"finding": "The attractions service is the clear fault point. At 1777686943 its own CPU/memory readings stop ('no CPU or memory readings after 1777686943'), its readiness drops from mean 1 before to 0 after, and attractions_restarts jump from 0 to 5.188 per 5min after, with attractions_workload falling from 1.466 to 0. Correspondingly, frontend's calls to attractions go from 0.0% failing to 98.9% failing and their 90th-percentile duration collapses from 0.00129 s to 1.9e-05 s (immediate connection failures), while frontend_error rises from 0 to 0.1933. All other frontend dependencies stayed healthy: frontend -> profile 0.0% failing (0.00113 s -> 0.00141 s), frontend -> search 0.0% failing (0.00776 s -> 0.00765 s), frontend -> user 0.0% failing, frontend -> recommendation 0.0% failing, frontend -> reservation 0.0% failing; search -> rate and search -> geo also 0.0% failing with unchanged latency. The downstream services themselves show normal latency (e.g. rate_latency-90 0.000802 -> 0.0007785, geo_latency-90 0.0001842 -> 0.0001802, profile_latency-90 0.0008898 -> 0.001168, user_latency-90 0.0001311 -> 0.0001238), and mongodb-attractions_cpu is normal (0.003313 -> 0.002688), so the database is not implicated. The frontend's own CPU (0.01138 -> 0.01126) and memory (3.492e+07 -> 3.492e+07) are unchanged, and the reduced frontend_workload (7.991 -> 2.972) is a consequence of the failing attractions calls, not a cause. One unrelated anomaly worth noting: recommendation_cpu rises sharply from 0.002674 to 3.403 with recommendation_mem 2.978e+07 -> 4.285e+07, but frontend -> recommendation calls show 0.0% failing and unchanged latency (0.000508 s -> 0.000502 s), so this is not causing the user-visible symptom. Overall, the evidence points to attractions crashing/restarting (readiness 0, restarts 5.188, metrics gone) as the cause of the 100%/96.4% frontend page failures.", "confidence": 0.9}
```

**main agent** at 03:49:18: 1.44 s, 2177 tokens in (256 cached), 315 out, $0.00048, status 200, stop

```json
{"title": "Attractions service down causing frontend request failures", "summary": "The attractions service stopped running at 1777686943, with its CPU/memory readings disappearing, readiness dropping from 1 to 0, and restarts jumping to 5.188 per 5 minutes. Frontend's calls to attractions then failed 98.9% of the time, causing the reported 100%/96.4% page failures; all other frontend dependencies remained healthy.", "cause": "The attractions service went down. Evidence: no CPU or memory readings after 1777686943, attractions_ready dropped from mean 1 to 0, attractions_restarts rose from 0 to 5.188 per 5min, and attractions_workload fell from 1.466 to 0. Correspondingly, call [frontend -> attractions] went from 0.0% failing to 98.9% failing and its 90th-percentile duration collapsed from 0.00129 s to 1.9e-05 s, indicating immediate connection failures. Other frontend calls (profile, search, user, recommendation, reservation) stayed at 0.0% failing, and mongodb-attractions_cpu remained normal (0.003313 -> 0.002688).", "root_causes": [{"service": "attractions", "fault_type": "service_down"}], "propagation": [{"from": "attractions", "to": "frontend"}]}
```

## Try 3

**security agent** at 03:49:21: 1.8 s, 1992 tokens in (1792 cached), 169 out, $0.00014, status 200, stop

```json
{"finding": "Access-control evidence shows no authentication, permission, or credential anomaly. There are no authorization-failure or credential-error metrics, and all inter-service calls from frontend to profile, search, user, recommendation, and reservation remained at 0.0% failing with normal latency. The only failing path is frontend -> attractions (0.0% before, 98.9% after), which coincides with attractions' own readings disappearing: attractions_workload drops from 1.466 to 0, attractions_ready from 1 to 0, and attractions_restarts rises from 0 to 5.188, with no CPU or memory readings after 1777686943. This points to attractions being down/restarting rather than an access or credential problem.", "confidence": 0.68}
```

**deployments agent** at 03:49:21: 2.04 s, 1998 tokens in (1792 cached), 243 out, $0.00018, status 200, stop

```json
{"finding": "The attractions service disappeared at the incident start: metric attractions shows no CPU or memory readings after 1777686943, attractions_ready fell from mean 1 before to 0 after, and attractions_restarts rose from mean 0 to 5.188 in the 5min after. Its workload dropped from mean 1.466 before to 0 after. This matches the frontend's failing calls to attractions: call [frontend -> attractions] 0.0% failing before, 98.9% after (90% finished within 0.00129 s before, 1.9e-05 s after), while other frontend dependencies (profile, search, user, recommendation, reservation) show 0.0% failing. No other service shows missing readings, readiness drop, or restart spike; recommendation_cpu rose sharply (0.002674 to 3.403) but the recommendation service remained running and its calls from frontend stayed at 0.0% failing. Conclusion: the deployment/availability failure is at attractions, which is gone/restarting from 1777686943 onwards.", "confidence": 0.95}
```

**topology agent** at 03:49:21: 2.05 s, 2044 tokens in (1792 cached), 259 out, $0.00020, status 200, stop

```json
{"finding": "The only dependency call that changed is frontend -> attractions: 0.0% failing before vs 98.9% after, with p90 latency collapsing from 0.00129 s to 1.9e-05 s (fast failures). All other frontend calls (profile, recommendation, reservation, search, user) and downstream calls (search -> geo, search -> rate) remain at 0.0% failing with essentially unchanged latency. In attractions itself, CPU/memory readings stop after 1777686943, attractions_ready goes from 1 to 0, attractions_workload drops from 1.466 to 0, and attractions_restarts rises from 0 to 5.188. mongodb-attractions_cpu remains present and normal (0.003313 -> 0.002688). This indicates the fault is at attractions (the dependency of frontend), which became unavailable/restarting at the incident start, not at frontend or between the two. recommendation_cpu spikes from 0.002674 to 3.403 but its calls from frontend stayed at 0.0% failing and unchanged latency, so it is not the failing dependency.", "confidence": 0.93}
```

**monitoring agent** at 03:49:21: 2.12 s, 1998 tokens in (1792 cached), 296 out, $0.00021, status 200, stop

```json
{"finding": "The attractions service is the clear fault point: its CPU/memory readings stop after 1777686943, attractions_ready drops from 1 to 0, attractions_restarts rises from 0 to 5.188, and attractions_workload falls from 1.466 to 0. Correspondingly, frontend calls to attractions go from 0.0% failing to 98.9% failing and their 90th-percentile latency collapses from 0.00129 s to 1.9e-05 s, while frontend_error rises from 0 to 0.1933. Other downstream calls from frontend (profile, search, user, recommendation, reservation) remain at 0.0% failing with normal latency, and other services' CPU/memory remain present. The one notable secondary anomaly is recommendation_cpu rising from 0.002674 to 3.403 and recommendation_mem from 2.978e+07 to 4.285e+07, but recommendation calls remain 0.0% failing with 0.000502 s latency, and its workload drops from 2.323 to 0.8815; this looks like a side effect of reduced/failed frontend traffic rather than the cause. Overall traffic and workload across services decrease after the incident time, consistent with frontend requests failing at the attractions dependency.", "confidence": 0.95}
```

**logs agent** at 03:49:21: 2.17 s, 1997 tokens in (1792 cached), 312 out, $0.00022, status 200, stop

```json
{"type": "json_object", "finding": "The logs/evidence point to attractions as the failing component, not frontend. frontend's calls to attractions went from 0.0% failing to 98.9% failing after 1777686943 (90th percentile time dropped from 0.00129 s to 1.9e-05 s, consistent with immediate failure), while frontend's other downstream calls (profile, search, user, recommendation, reservation) stayed at 0.0% failing with normal latencies. In attractions itself, attractions_ready fell from mean 1 before to 0 after 1777686943, attractions_workload fell from 1.466 to 0, attractions_restarts rose from 0 to 5.188 in the 5min after, and there are no CPU or memory readings for attractions after 1777686943. That is, attractions crashed/restarted and became unavailable exactly at the onset time. The only other elevated service is recommendation_cpu (0.002674 before -> 3.403 after), which may be a secondary effect; frontend_error rose 0 -> 0.1933 and frontend_workload dropped 7.991 -> 2.972 as a consequence of the failed attractions calls. No log/metric evidence indicates a fault in frontend, search, rate, geo, user, profile, reservation, or the memcached/mongodb backends.", "confidence": 0.93}
```

**main agent** at 03:49:24: 1.9 s, 2049 tokens in (256 cached), 296 out, $0.00045, status 200, stop

```json
{"title": "Attractions service down caused frontend request failures", "summary": "At 1777686943 the attractions service crashed or restarted, becoming unavailable. Frontend calls to attractions began failing at 98.9%, causing 100% of user-facing requests on pages 1, 2 and 3 to fail. Other frontend dependencies remained healthy, so the fault was isolated to attractions.", "cause": "The attractions service went down: its CPU and memory readings stop after 1777686943, attractions_ready fell from 1 to 0, attractions_workload fell from 1.466 to 0, and attractions_restarts rose from 0 to 5.188. Correspondingly, call [frontend -> attractions] went from 0.0% failing to 98.9% failing and its 90th-percentile latency collapsed from 0.00129 s to 1.9e-05 s (immediate failures), while all other frontend calls (profile, search, user, recommendation, reservation) stayed at 0.0% failing. mongodb-attractions remained running (0.003313 -> 0.002688), ruling out the database.", "root_causes": [{"service": "attractions", "fault_type": "service_down"}], "propagation": [{"from": "attractions", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | At 1777686943 the attractions service stopped running and began restarting repeatedly | it makes no statement the records cover |
| not_enough_evidence | The attractions service stopping and restarting repeatedly caused frontend calls to attractions to fail almost completely | frontend -> attractions: it states no change or value to check |
| not_enough_evidence | Frontend requests that depend on attractions failed, producing a user-visible 100% failure rate | it makes no statement the records cover |
| not_enough_evidence | All other frontend dependencies remained healthy | it makes no statement the records cover |
| not_enough_evidence | The root cause is the attractions service being down or crash-looping | it makes no statement the records cover |
| not_enough_evidence | attractions_ready dropped from a mean of 1 to 0 | it makes no statement the records cover |
| supported | attractions_workload fell from 1.466 to 0 | attractions workload went from 1.466 to 0 |
| not_enough_evidence | attractions_restarts rose from a mean of 0 to 5.188 after 1777686943 | it makes no statement the records cover |
| not_enough_evidence | There are no CPU or memory readings for attractions after 1777686943 | it states no change or value to check |
| supported | The call [frontend -> attractions] went from 0.0% failing to 98.9% failing | frontend -> attractions: share went from 0 to 98.9 |
| not_enough_evidence | The p90 latency for [frontend -> attractions] collapsed from 0.00129 s to 1.9e-05 s, indicating fast failures | frontend -> attractions: time went from 0.00129 to 1.9e-05; not checked: indicating fast |
| not_enough_evidence | All other frontend dependencies (profile, search, user, recommendation, reservation) stayed at 0.0% failing | it makes no statement the records cover |
| not_enough_evidence | The downstream services of the other frontend dependencies showed normal latency and workload | it is about something the records do not cover |
