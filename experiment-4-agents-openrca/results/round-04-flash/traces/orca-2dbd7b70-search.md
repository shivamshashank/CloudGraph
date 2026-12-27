# orca-2dbd7b70, search

- System: hs
- True cause: reservation (service_down)
- Cost: $0.0068 for 21 calls, 23.0 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | reservation (service_down) | yes | yes |
| 2 | reservation (service_down) | yes | yes |
| 3 | reservation (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.016 s before, 0.0085 s after. Page 2: 0.0% failing before, 100.0% after; 90% finished within 0.00362 s before, 0.000774 s after

## Evidence shown (40 lines)

```text
call [frontend -> reservation] 0.0% failing before, 100.0% after; 90% finished within 0.00182 s before, 2.15e-05 s after
metric frontend_error: mean 0 in the 5min before 1777722588, 0.5114 in the 5min after
metric frontend_latency-90: mean 0.01401 in the 5min before 1777722588, 0.007296 in the 5min after
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.000995 s before, 0.00128 s after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000395 s before, 0.000516 s after
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.00573 s before, 0.000801 s after
metric frontend_workload: mean 4.381 in the 5min before 1777722588, 5.713 in the 5min after
metric profile_workload: mean 3.715 in the 5min before 1777722588, 1.701 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000516 s before, 0.000555 s after
metric profile_latency-90: mean 0.001736 in the 5min before 1777722588, 0.0004078 in the 5min after
call [search -> geo] 0.0% failing before, 0.0% after; 90% finished within 0.00045 s before, 0.000601 s after
metric user_workload: mean 0.8596 in the 5min before 1777722588, 1.274 in the 5min after
metric search_workload: mean 1.826 in the 5min before 1777722588, 3.035 in the 5min after
metric search_cpu: mean 0.006737 in the 5min before 1777722588, 3.27 in the 5min after
log [frontend] ERROR Reservation check availability failed (similar lines: 0 before, 768 after) (at 1777722588)
log [frontend] ERROR Reservation failed (similar lines: 0 before, 4 after) (at 1777722591)
metric reservation_workload: mean 2.239 in the 5min before 1777722588, 0 in the 5min after
metric attractions_workload: mean 0.6231 in the 5min before 1777722588, 1.127 in the 5min after
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00789 s before, 0.00832 s after
metric rate_workload: mean 1.749 in the 5min before 1777722588, 2.578 in the 5min after
metric geo_workload: mean 2.249 in the 5min before 1777722588, 2.961 in the 5min after
metric recommendation_workload: mean 1.286 in the 5min before 1777722588, 1.691 in the 5min after
metric frontend_cpu: mean 0.0109 in the 5min before 1777722588, 0.00938 in the 5min after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00699 s before, 0.00724 s after
log [frontend] INFO User authentication request: username=Cornell_73 (similar lines: 4 before, 10 after) (at 1777722588)
service reservation: no CPU or memory readings after 1777722588
metric recommendation_latency-90: mean 9.292e-05 in the 5min before 1777722588, 0.0001176 in the 5min after
metric attractions_latency-90: mean 0.0007043 in the 5min before 1777722588, 0.0008597 in the 5min after
metric frontend_mem: mean 2.199e+07 in the 5min before 1777722588, 2.281e+07 in the 5min after
metric frontend_latency-50: mean 0.001566 in the 5min before 1777722588, 0.001547 in the 5min after
metric profile_latency-50: mean 0.0002632 in the 5min before 1777722588, 0.0003102 in the 5min after
metric otel-collector_cpu: mean 0.002356 in the 5min before 1777722588, 0.03286 in the 5min after
metric profile_cpu: mean 0.006073 in the 5min before 1777722588, 0.002946 in the 5min after
metric geo_latency-50: mean 9.598e-05 in the 5min before 1777722588, 0.0001232 in the 5min after
metric search_mem: mean 1.839e+07 in the 5min before 1777722588, 3.144e+07 in the 5min after
metric user_latency-90: mean 0.0001265 in the 5min before 1777722588, 0.0001299 in the 5min after
metric search_latency-50: mean 0.003748 in the 5min before 1777722588, 0.003235 in the 5min after
metric geo_latency-90: mean 0.0001535 in the 5min before 1777722588, 0.0001865 in the 5min after
metric attractions_latency-50: mean 0.0005869 in the 5min before 1777722588, 0.0006787 in the 5min after
log [search] INFO Searching nearby hotels: lat=38, lon=-122.117, in_date=2015-04-10, out_date=2015-04-22 (similar lines: 0 before, 1 after) (at 1777722601)
```

## Try 1

**security agent** at 03:22:13: 1.12 s, 1932 tokens in (128 cached), 99 out, $0.00033, status 200, stop

```json
{
  "finding": "No evidence of authentication, permission, or credential issues. The logs show normal user authentication requests (e.g., username=Cornell_73). Failures are due to the reservation service becoming unavailable (reservation_workload drops to 0, no CPU/memory readings after 1777722588), causing 100% failure on calls from frontend to reservation. Other services show no auth-related errors.",
  "confidence": 0.9
}
```

**topology agent** at 03:22:13: 1.42 s, 1984 tokens in (128 cached), 231 out, $0.00042, status 200, stop

```json
{"finding": "The only dependency whose calls changed is frontend -> reservation: 0.0% failing before vs 100.0% after, with latency-90 dropping from 0.00182 s to 2.15e-05 s (i.e. calls fail immediately rather than hanging). All other frontend outbound calls (attractions, recommendation, profile, user, search) stayed at 0.0% failing, and search -> geo and search -> rate also stayed at 0.0% failing. Corroborating this, reservation_workload fell from mean 2.239 before to 0 in the 5min after, the service reservation has no CPU or memory readings after 1777722588, and frontend logged 768 'Reservation check availability failed' errors plus 4 'Reservation failed' errors starting at 1777722588. So reservation appears to be down/unreachable from frontend, and the failure originates at the reservation end of the frontend -> reservation link, not in frontend or the other callees.", "confidence": 0.93}
```

**logs agent** at 03:22:13: 1.57 s, 1937 tokens in (128 cached), 188 out, $0.00038, status 200, stop

```json
{"finding": "Frontend logs show a new failure mode starting at 1777722588: 'Reservation check availability failed' appears 768 times after (0 before), and 'Reservation failed' appears 4 times after (0 before). These coincide with call [frontend -> reservation] going from 0.0% failing before to 100.0% after, and reservation_workload dropping from mean 2.239 before to 0 after with no CPU or memory readings from reservation after 1777722588. Frontend_error rose from mean 0 to 0.5114 after. Other frontend calls (attractions, recommendation, profile, user, search) stayed at 0.0% failing. Log volume elsewhere is unremarkable (frontend INFO auth 4 before/10 after; search INFO 0 before/1 after).", "confidence": 0.86}
```

**deployments agent** at 03:22:13: 2.19 s, 1938 tokens in (128 cached), 296 out, $0.00045, status 200, stop

```json
{"finding": "The reservation service appears to be down after 1777722588: metric reservation_workload drops from mean 2.239 before to 0 in the 5min after, and there are no CPU or memory readings for reservation after 1777722588, indicating the service stopped or restarted and stopped reporting. This matches the frontend symptom: call [frontend -> reservation] is 0.0% failing before and 100.0% failing after, with 90th percentile latency collapsing from 0.00182 s to 2.15e-05 s (fast failure), and frontend_error rises from mean 0 to 0.5114. Frontend logs show 'Reservation check availability failed' (0 before, 768 after, starting at 1777722588) and 'Reservation failed' (0 before, 4 after). Other frontend dependencies (attractions, recommendation, profile, user, search) show 0.0% failing after, so the fault is localized to reservation rather than frontend itself. Note search_cpu rises from mean 0.006737 to 3.27 and search_mem from 1.839e+07 to 3.144e+07 after, but search calls remain 0.0% failing with latency essentially unchanged, so this is not the cause of the frontend failures.", "confidence": 0.9}
```

**monitoring agent** at 03:22:13: 2.45 s, 1938 tokens in (128 cached), 368 out, $0.00049, status 200, stop

```json
{"finding":"The reservation service appears to be the fault: call [frontend -> reservation] went from 0.0% failing to 100.0% failing after 1777722588, while its measured latency dropped to 2.15e-05 s (consistent with immediate failure rather than slow execution). Corroborating signals: metric reservation_workload fell from mean 2.239 before to 0 in the 5min after, and 'service reservation: no CPU or memory readings after 1777722588' indicates the service stopped reporting entirely. Frontend logged 'ERROR Reservation check availability failed' (0 before, 768 after) and 'ERROR Reservation failed' (0 before, 4 after), and frontend_error rose from 0 to 0.5114. Other frontend dependencies stayed healthy: call [frontend -> attractions], [frontend -> recommendation], [frontend -> profile], [frontend -> user] and [frontend -> search] all remained 0.0% failing, and their latencies were normal or lower. No other service shows a failure signature (search_cpu rose 0.006737 -> 3.27 and search_workload 1.826 -> 3.035, but call [frontend -> search] stayed 0.0% failing with 90% within 0.00832 s, and call [search -> geo]/[search -> rate] were clean), so the search CPU increase looks like extra load rather than the cause. Frontend CPU (0.0109 -> 0.00938) and memory (2.199e+07 -> 2.281e+07) were stable, so frontend itself is not the root cause.","confidence":0.9}
```

**main agent** at 03:22:15: 1.39 s, 1884 tokens in (128 cached), 282 out, $0.00043, status 200, stop

```json
{
  "title": "Reservation service down, causing frontend failures",
  "summary": "The reservation service stopped running at 1777722588. Frontend calls to reservation began failing 100% of the time, and users experienced failing requests across the frontend.",
  "cause": "The reservation service went down: metric reservation_workload fell from mean 2.239 before to 0 after, and the service had no CPU or memory readings after 1777722588. Call [frontend -> reservation] went from 0.0% failing to 100.0% failing, with 90th percentile latency dropping from 0.00182 s to 2.15e-05 s (immediate failure). Frontend logged 'Reservation check availability failed' 768 times and 'Reservation failed' 4 times after 1777722588, and frontend_error rose from 0 to 0.5114. Other frontend dependencies (attractions, recommendation, profile, user, search) remained at 0.0% failing.",
  "root_causes": [
    {
      "service": "reservation",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "reservation",
      "to": "frontend"
    }
  ]
}
```

## Try 2

**topology agent** at 03:22:19: 1.38 s, 1984 tokens in (1792 cached), 184 out, $0.00014, status 200, stop

```json
{
  "finding": "The call from frontend to reservation shows a complete failure (100% failing after vs 0% before) and a drop in latency (90th percentile from 0.00182s to 2.15e-05s), indicating immediate failures. Concurrently, reservation_workload dropped to 0 after the incident, and reservation has no CPU or memory readings after 1777722588, suggesting the reservation service is down or unreachable. Frontend logs show 'Reservation check availability failed' errors (0 before, 768 after) and 'Reservation failed' errors (0 before, 4 after). Other calls from frontend (to attractions, recommendation, profile, user, search) show no failures and stable or improved latencies, so the fault is isolated to the frontend->reservation dependency.",
  "confidence": 0.95
}
```

**security agent** at 03:22:19: 1.62 s, 1932 tokens in (1792 cached), 215 out, $0.00016, status 200, stop

```json
{"finding": "Access-control evidence is limited and shows no clear authentication, permission, or credential fault. The only access-related log is an INFO entry in frontend: 'User authentication request: username=Cornell_73' (4 before, 10 after), which does not indicate an auth failure. The failure is concentrated on calls from frontend to reservation: 0.0% failing before, 100.0% after, with frontend logs 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after). At the same time reservation_workload drops from 2.239 to 0 and reservation has no CPU or memory readings after 1777722588, indicating reservation stopped handling/emitting rather than an observed credential or permission rejection. Other frontend calls (attractions, recommendation, profile, user, search) remained 0.0% failing, so there is no evidence of a broader authentication or permission problem.", "confidence": 0.62}
```

**logs agent** at 03:22:19: 1.95 s, 1937 tokens in (1792 cached), 342 out, $0.00023, status 200, stop

```json
{"finding": "Frontend logs show a clear failure onset at 1777722588: 'Reservation check availability failed' went from 0 before to 768 after, and 'Reservation failed' from 0 before to 4 after. This matches call [frontend -> reservation] going from 0.0% failing before to 100.0% after (90th percentile 0.00182 s before vs 2.15e-05 s after), while metric reservation_workload dropped from mean 2.239 before to 0 after and reservation has no CPU or memory readings after 1777722588 — i.e. reservation stopped serving/recording entirely. frontend_error rose from 0 to 0.5114 and frontend_latency-90 fell from 0.01401 to 0.007296 (fast failures), consistent with immediate call rejections rather than slowness. Other frontend calls (attractions, recommendation, profile, user, search) stayed at 0.0% failing. Separately, search_cpu rose from 0.006737 to 3.27 and search_mem from 1.839e+07 to 3.144e+07 with search_workload 1.826 -> 3.035, but search's calls (search -> geo, search -> rate, frontend -> search) showed 0.0% failing and stable latency; only one INFO 'Searching nearby hotels' log appeared after. Log volume note: frontend INFO 'User authentication request' lines went 4 before -> 10 after.", "confidence": 0.9}
```

**monitoring agent** at 03:22:19: 1.99 s, 1938 tokens in (1792 cached), 350 out, $0.00024, status 200, stop

```json
{"finding": "The failure is concentrated on the frontend -> reservation path: calls [frontend -> reservation] went from 0.0% failing before to 100.0% failing after 1777722588 (p90 latency 0.00182 s before, 2.15e-05 s after), matching frontend_error rising from 0 to 0.5114 and frontend logs 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after). Reservation itself shows metric reservation_workload dropping from 2.239 to 0 after 1777722588 and 'service reservation: no CPU or memory readings after 1777722588', indicating the reservation service stopped serving/responding entirely. Other frontend dependencies remained healthy: frontend -> attractions, recommendation, profile, user, search all 0.0% failing with normal latencies, and their own metrics (attractions, recommendation, geo, rate, user, profile) show no error or latency degradation. Note search_cpu rose from 0.006737 to 3.27 and search_mem from 1.839e+07 to 3.144e+07 with search_workload 1.826 -> 3.035, and otel-collector_cpu 0.002356 -> 0.03286, but these are not on the failing path and search calls stayed 0.0% failing. The root cause is the reservation service becoming unavailable (no workload, no CPU/memory readings after 1777722588), not frontend or the network.", "confidence": 0.93}
```

**deployments agent** at 03:22:19: 2.21 s, 1938 tokens in (1792 cached), 384 out, $0.00026, status 200, stop

```json
{"finding": "Deployment-state evidence points to the reservation service as the failed component: metric reservation_workload drops from 2.239 in the 5min before 1777722588 to 0 in the 5min after, and the evidence states 'service reservation: no CPU or memory readings after 1777722588' — i.e. reservation stopped emitting its own telemetry/readiness at the incident start. Correspondingly, calls measured by the caller show call [frontend -> reservation] 0.0% failing before, 100.0% after (90% within 0.00182 s before, 2.15e-05 s after, consistent with immediate failure rather than slow work), frontend logs 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after) starting at 1777722588, and metric frontend_error goes from 0 to 0.5114. No other service shows a comparable loss of readings or failing calls: frontend->attractions, frontend->recommendation, frontend->profile, frontend->user, frontend->search, search->geo and search->rate all remain 0.0% failing, and their own latency metrics stay normal or improve. Note a correlated but likely secondary anomaly: metric search_cpu rises from 0.006737 to 3.27 and search_workload from 1.826 to 3.035 after 1777722588, while frontend->search stays 0.0% failing with latency 0.00789 s before vs 0.00832 s after, so search is not the source of the user-visible failures. No restart or readiness events for other services are shown in the evidence.", "confidence": 0.85}
```

**main agent** at 03:22:21: 2.36 s, 2175 tokens in (128 cached), 404 out, $0.00055, status 200, stop

```json
{"title": "Reservation service went down, breaking all frontend reservation calls", "summary": "At 1777722588 the reservation service stopped serving and emitting telemetry: reservation_workload fell from 2.239 to 0 and no CPU or memory readings appeared afterward. Frontend calls to reservation went from 0.0% failing to 100.0% failing within milliseconds, and frontend logged 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after), producing the user-visible 100% page failures.", "cause": "The reservation service went down. Evidence: metric reservation_workload dropped from 2.239 before to 0 after 1777722588, and the evidence states 'service reservation: no CPU or memory readings after 1777722588', meaning reservation stopped serving and emitting its own telemetry at the incident start. Calls [frontend -> reservation] measured by the caller went from 0.0% failing to 100.0% failing, with 90th percentile latency falling from 0.00182 s to 2.15e-05 s, consistent with immediate connection failures rather than slow work. Frontend logs show 'Reservation check availability failed' 0 before / 768 after and 'Reservation failed' 0 before / 4 after, and frontend_error rose from 0 to 0.5114. All other frontend dependencies (attractions, recommendation, profile, user, search) stayed at 0.0% failing with normal latencies, and their own metrics showed no degradation; the search_cpu/search_workload rise is a secondary anomaly not on the failing path.", "root_causes": [{"service": "reservation", "fault_type": "service_down"}], "propagation": [{"from": "reservation", "to": "frontend"}]}
```

## Try 3

**security agent** at 03:22:25: 1.5 s, 1932 tokens in (1792 cached), 171 out, $0.00013, status 200, stop

```json
{"finding": "Access-control evidence: the frontend logs show user authentication activity (INFO User authentication request: username=Cornell_73, 4 before vs 10 after) but no authentication failures, permission denials, or credential errors. The only errors are 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after) at frontend, which follow the 100.0% failing calls from frontend to reservation and reservation_workload dropping from 2.239 to 0 after 1777722588 with no CPU/memory readings for reservation after that time. This points to the reservation service becoming unavailable rather than an authentication, permission, or credential problem. Nothing of note in the access/credentials area.", "confidence": 0.6}
```

**logs agent** at 03:22:25: 1.53 s, 1937 tokens in (1792 cached), 234 out, $0.00017, status 200, stop

```json
{"type": "json_object", "finding": "Log evidence points at reservation, not frontend. At 1777722588 the frontend logged 'ERROR Reservation check availability failed' 0 times before and 768 times after, plus 'ERROR Reservation failed' 0 before and 4 after (at 1777722591). This matches the call [frontend -> reservation] going from 0.0% failing before to 100.0% after, and metric reservation_workload dropping from mean 2.239 in the 5min before 1777722588 to 0 in the 5min after, with 'service reservation: no CPU or memory readings after 1777722588' — i.e. reservation appears to have stopped serving/emitting after that time. Other frontend logs show no error lines of note (only INFO User authentication request: 4 before, 10 after), and search logged only a routine INFO 'Searching nearby hotels' line (0 before, 1 after). So the logs show reservation as the failing dependency behind the frontend errors.", "confidence": 0.9}
```

**monitoring agent** at 03:22:25: 1.86 s, 1938 tokens in (1792 cached), 370 out, $0.00025, status 200, stop

```json
{"finding": "The reservation service is the clear failure point: call [frontend -> reservation] went from 0.0% failing before to 100.0% failing after 1777722588, and reservation_workload dropped from mean 2.239 to 0 in the 5min after, with 'service reservation: no CPU or memory readings after 1777722588' — i.e. reservation stopped serving entirely. Frontend logged 768 'Reservation check availability failed' errors and 4 'Reservation failed' errors starting exactly at 1777722588, and frontend_error rose from 0 to 0.5114. Frontend's own resources are fine (frontend_cpu 0.0109 -> 0.00938, frontend_mem 2.199e+07 -> 2.281e+07, frontend_latency-50 0.001566 -> 0.001547), and its other downstream calls (attractions, recommendation, profile, user, search) all stayed at 0.0% failing with normal latency, so the fault is isolated to reservation, not frontend or the network. Other services show no errors: search_cpu rose 0.006737 -> 3.27 and search_workload 1.826 -> 3.035, and otel-collector_cpu 0.002356 -> 0.03286, but these are load/telemetry increases without failures or latency impact and are not the cause of the user-facing failures. Note the reported latency decrease (frontend_latency-90 0.01401 -> 0.007296) is an artifact of reservation calls failing fast rather than any improvement.", "confidence": 0.92}
```

**topology agent** at 03:22:25: 2.09 s, 1984 tokens in (1792 cached), 373 out, $0.00026, status 200, stop

```json
{"finding": "The only failing dependency is frontend -> reservation: 0.0% failing before, 100.0% after, with latency dropping to 2.15e-05 s (i.e. calls failing immediately rather than hanging). All other frontend calls (attractions, recommendation, profile, user, search) stayed at 0.0% failing, and downstream calls search -> geo and search -> rate also stayed at 0.0% failing. Corroborating: reservation_workload drops from 2.239 to 0 after 1777722588, and the evidence notes 'service reservation: no CPU or memory readings after 1777722588' (reservation stopped reporting metrics entirely), while frontend logs show 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after) at 1777722588. Frontend_error rose from 0 to 0.5114 and frontend_workload rose from 4.381 to 5.713. Notably, the fault is localized to reservation itself (it stopped reporting and serving) rather than to the frontend->reservation network path, and other frontend dependencies are unaffected. Separately, search_cpu rose from 0.006737 to 3.27 and search_mem from 1.839e+07 to 3.144e+07, but search's own latency-50 (0.003748 -> 0.003235) and its callers' call [frontend -> search] (0.0% failing, 0.00789 -> 0.00832 s) stayed normal, so that is not the cause of the user-visible failures.", "confidence": 0.85}
```

**deployments agent** at 03:22:25: 2.09 s, 1938 tokens in (1792 cached), 298 out, $0.00021, status 200, stop

```json
{"finding": "Reservation shows clear failure signatures at the incident time: call [frontend -> reservation] went from 0.0% failing to 100.0% failing (90th percentile 0.00182 s before to 2.15e-05 s after, consistent with immediate connection refusal), and metric reservation_workload dropped from mean 2.239 before 1777722588 to 0 after. The service reservation also reports 'no CPU or memory readings after 1777722588', i.e. its own metrics stop entirely at the incident start, indicating the reservation service is down/restarted or otherwise unavailable rather than slow. Supporting frontend-side evidence: frontend_error rose from 0 to 0.5114, and logs show 768 'Reservation check availability failed' errors starting at 1777722588 plus 4 'Reservation failed' at 1777722591. Other frontend dependencies (attractions, recommendation, profile, user, search) remained at 0.0% failing with normal latencies. Note: search_cpu rose sharply (0.006737 to 3.27) and otel-collector_cpu rose (0.002356 to 0.03286), but search calls stayed healthy, so these do not explain the failing page requests. No explicit restart/readiness events are present beyond the missing reservation readings.", "confidence": 0.9}
```

**main agent** at 03:22:28: 1.67 s, 2143 tokens in (128 cached), 327 out, $0.00050, status 200, stop

```json
{"title": "Reservation service down, causing frontend failures", "summary": "At 1777722588 the reservation service stopped serving and stopped emitting CPU/memory metrics. All frontend calls to reservation began failing (0.0% to 100.0%), producing 768 'Reservation check availability failed' and 4 'Reservation failed' errors and a 0.0% to 100.0% failure rate on the affected pages. Other frontend dependencies stayed healthy, so the failure was isolated to reservation.", "cause": "The reservation service went down at 1777722588. Evidence: call [frontend -> reservation] went from 0.0% failing before to 100.0% failing after, with latency dropping to 2.15e-05 s, consistent with immediate connection refusal; reservation_workload dropped from mean 2.239 to 0 in the 5min after; and 'service reservation: no CPU or memory readings after 1777722588' shows the service itself stopped reporting entirely. Frontend errors rose from 0 to 0.5114 with 768 'Reservation check availability failed' and 4 'Reservation failed' log lines starting at 1777722588, while calls to attractions, recommendation, profile, user and search stayed at 0.0% failing with normal latency.", "root_causes": [{"service": "reservation", "fault_type": "service_down"}], "propagation": [{"from": "reservation", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | The reservation service stopped running at 1777722588 | it makes no statement the records cover |
| supported | Frontend calls to the reservation service began failing 100% of the time | frontend -> reservation: share went from 0 to 100 |
| not_enough_evidence | Users experienced failing requests across the frontend | it makes no statement the records cover |
| not_enough_evidence | The reservation service going down caused frontend failures | it makes no statement the records cover |
| not_enough_evidence | The reservation_workload metric fell from a mean of 2.239 before the incident to 0 after | it is about something the records do not cover |
| not_enough_evidence | The reservation service had no CPU or memory readings after 1777722588 | it states no change or value to check |
| supported | The call [frontend -> reservation] went from 0.0% failing to 100.0% failing | frontend -> reservation: share went from 0 to 100 |
| not_enough_evidence | The 90th percentile latency for [frontend -> reservation] dropped from 0.00182 s to 2.15e-05 s, indicating immediate failure | frontend -> reservation: time went from 0.00182 to 2.15e-05; not checked: indicating immediate |
| supported | Frontend logged 'Reservation check availability failed' 768 times after 1777722588 | quotes a recorded log line |
| supported | Frontend logged 'Reservation failed' 4 times after 1777722588 | quotes a recorded log line |
| supported | The frontend_error metric rose from 0 to 0.5114 | frontend error went from 0 to 0.5114 |
| not_enough_evidence | Other frontend dependencies (attractions, recommendation, profile, user, search) remained at 0.0% failing | it makes no statement the records cover |
