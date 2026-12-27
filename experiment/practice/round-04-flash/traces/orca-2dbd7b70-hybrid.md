# orca-2dbd7b70, hybrid

- System: hs
- True cause: reservation (service_down)
- Cost: $0.0063 for 21 calls, 24.5 s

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
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00789 s before, 0.00832 s after
metric user_workload: mean 0.8596 in the 5min before 1777722588, 1.274 in the 5min after
metric search_workload: mean 1.826 in the 5min before 1777722588, 3.035 in the 5min after
metric search_cpu: mean 0.006737 in the 5min before 1777722588, 3.27 in the 5min after
log [frontend] ERROR Reservation check availability failed (similar lines: 0 before, 768 after) (at 1777722588)
log [frontend] ERROR Reservation failed (similar lines: 0 before, 4 after) (at 1777722591)
metric reservation_workload: mean 2.239 in the 5min before 1777722588, 0 in the 5min after
metric attractions_workload: mean 0.6231 in the 5min before 1777722588, 1.127 in the 5min after
metric rate_workload: mean 1.749 in the 5min before 1777722588, 2.578 in the 5min after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00699 s before, 0.00724 s after
metric geo_workload: mean 2.249 in the 5min before 1777722588, 2.961 in the 5min after
metric recommendation_workload: mean 1.286 in the 5min before 1777722588, 1.691 in the 5min after
metric frontend_cpu: mean 0.0109 in the 5min before 1777722588, 0.00938 in the 5min after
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

**security agent** at 03:22:36: 1.34 s, 1932 tokens in (640 cached), 196 out, $0.00031, status 200, stop

```json
{"finding": "No evidence of an authentication, permission, or credential problem. Frontend logs show a normal user authentication request (username=Cornell_73) with 4 similar lines before and 10 after, and no auth-related errors. The actual failure is in the reservation path: calls [frontend -> reservation] went from 0.0% failing before to 100.0% failing after, reservation_workload dropped from 2.239 to 0, and reservation shows 'no CPU or memory readings after 1777722588' (service appears dead/unavailable). Frontend logged 768 'Reservation check availability failed' errors starting at 1777722588. Separately, search_cpu rose from 0.006737 to 3.27, which is a resource anomaly, not an access-control issue. Nothing in the evidence indicates compromised credentials, permission changes, or authentication failures.", "confidence": 0.9}
```

**monitoring agent** at 03:22:36: 1.66 s, 1938 tokens in (640 cached), 297 out, $0.00037, status 200, stop

```json
{"finding": "The reservation service appears to have stopped responding at 1777722588: frontend -> reservation calls went from 0.0% failing to 100.0% failing, and reservation_workload dropped from mean 2.239 to 0 in the 5min after, with no CPU or memory readings from reservation after 1777722588. Frontend logged 768 'Reservation check availability failed' errors starting at 1777722588 and 4 'Reservation failed' errors at 1777722591. Other frontend dependencies stayed healthy (attractions, recommendation, profile, user, search all 0.0% failing), and reservation's own metrics are absent rather than showing elevated latency. Frontend latency actually decreased (latency-90 0.01401 -> 0.007296) while frontend_error rose from 0 to 0.5114, consistent with fast failures rather than slowness. Note search_cpu rose sharply (0.006737 -> 3.27) and otel-collector_cpu rose (0.002356 -> 0.03286), but search calls remained 0.0% failing and search latency-50 was stable (0.003748 -> 0.003235), so those are not the failing path. Primary finding: reservation service outage/unavailability starting at 1777722588.", "confidence": 0.93}
```

**logs agent** at 03:22:36: 1.66 s, 1937 tokens in (640 cached), 257 out, $0.00035, status 200, stop

```json
{"type": "json_object", "finding": "Frontend logs show a sharp new error burst starting exactly at 1777722588: 'log [frontend] ERROR Reservation check availability failed' goes from 0 before to 768 after, and 'log [frontend] ERROR Reservation failed' goes from 0 before to 4 after (at 1777722591). These align with call [frontend -> reservation] 0.0% failing before, 100.0% after, and reservation_workload dropping to 0 after 1777722588 with no CPU or memory readings from reservation after that time, indicating reservation stopped serving. Other frontend log lines changed only slightly and benignly: 'INFO User authentication request: username=Cornell_73' 4 before to 10 after (at 1777722588), and search's 'INFO Searching nearby hotels: lat=38, lon=-122.117, in_date=2015-04-10, out_date=2015-04-22' 0 before to 1 after (at 1777722601). So the log evidence points to reservation unavailability as the source of the frontend reservation failures.", "confidence": 0.92}
```

**deployments agent** at 03:22:36: 1.92 s, 1938 tokens in (640 cached), 248 out, $0.00035, status 200, stop

```json
{"finding": "The reservation service appears to have stopped or become unavailable at 1777722588: its workload drops to 0 after that time, it has no CPU or memory readings after 1777722588, and frontend calls to reservation show 100.0% failing after versus 0.0% before, with frontend errors 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after). No restart or readiness evidence is shown for reservation, but the combination of missing readings and zero workload indicates the fault is at or in reservation rather than in frontend, whose own CPU and memory stayed normal. Other downstream calls (attractions, recommendation, profile, user, search) show 0.0% failing after, so they are not the failing dependency. Note that search_cpu rose sharply (mean 0.006737 before to 3.27 after) and otel-collector_cpu rose (0.002356 to 0.03286), but search calls from frontend stayed at 0.0% failing, so these do not explain the reservation failures.", "confidence": 0.9}
```

**topology agent** at 03:22:36: 2.12 s, 1984 tokens in (640 cached), 268 out, $0.00036, status 200, stop

```json
{"finding": "The frontend's calls to reservation are the only changed dependency edge: call [frontend -> reservation] went from 0.0% failing to 100.0% failing right at 1777722588, and its 90th-percentile duration collapsed from 0.00182 s to 2.15e-05 s (i.e. it fails immediately rather than timing out). All other frontend downstream calls (attractions, recommendation, profile, user, search) and search's calls (geo, rate) stayed at 0.0% failing with normal latencies. On the callee side, reservation itself shows no CPU or memory readings after 1777722588 and reservation_workload dropped from 2.239 to 0, which is consistent with the reservation service being down/unreachable rather than slow. Frontend logs corroborate this: 'Reservation check availability failed' 0 before / 768 after and 'Reservation failed' 0 before / 4 after, both starting at 1777722588. So the topology points to the reservation dependency (reservation service or the frontend->reservation path) as the failing element, while frontend's other dependencies and search's dependencies are unaffected.", "confidence": 0.9}
```

**main agent** at 03:22:38: 1.9 s, 1964 tokens in (128 cached), 368 out, $0.00050, status 200, stop

```json
{"title": "Reservation service outage caused frontend failures", "summary": "Starting at 1777722588, the reservation service stopped serving: its workload dropped from 2.239 to 0 and it emitted no CPU or memory readings afterward. All frontend calls to reservation failed immediately, producing 768 'Reservation check availability failed' and 4 'Reservation failed' errors, while other frontend dependencies stayed healthy.", "cause": "The reservation service went down at 1777722588. Evidence: call [frontend -> reservation] went from 0.0% failing to 100.0% failing, with 90th-percentile duration collapsing from 0.00182 s to 2.15e-05 s (immediate failure, not timeout); reservation_workload dropped from mean 2.239 to 0; reservation had no CPU or memory readings after 1777722588. Frontend logged 768 'Reservation check availability failed' errors starting at 1777722588 and 4 'Reservation failed' errors at 1777722591. Other frontend dependencies (attractions, recommendation, profile, user, search) remained at 0.0% failing, and frontend's own CPU and memory stayed normal. The search_cpu rise (0.006737 -> 3.27) and otel-collector_cpu rise (0.002356 -> 0.03286) did not affect search calls, which stayed at 0.0% failing, so they are not the cause.", "root_causes": [{"service": "reservation", "fault_type": "service_down"}], "propagation": [{"from": "reservation", "to": "frontend"}]}
```

## Try 2

**monitoring agent** at 03:22:42: 1.16 s, 1938 tokens in (1792 cached), 156 out, $0.00012, status 200, stop

```json
{
  "finding": "The reservation service is down: its workload dropped to 0 after 1777722588, and no CPU or memory readings are available. All calls from frontend to reservation fail 100% after the incident, while calls to other services remain successful. Frontend error logs show 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after). Frontend latency-90 actually decreased (0.01401s to 0.007296s), likely because failing calls return quickly. No other service shows significant degradation; search CPU increased (0.006737 to 3.27) but its latency remained normal.",
  "confidence": 0.95
}
```

**logs agent** at 03:22:42: 1.4 s, 1937 tokens in (1792 cached), 196 out, $0.00014, status 200, stop

```json
{"finding": "Frontend logs show the failure onset: 'Reservation check availability failed' went from 0 to 768 similar lines at 1777722588, and 'Reservation failed' went from 0 to 4 at 1777722591. These align with call [frontend -> reservation] going from 0.0% failing to 100.0% after, and reservation_workload dropping from 2.239 to 0 in the 5min after 1777722588, with no reservation CPU/memory readings after that time — indicating the reservation service stopped responding, not a frontend-side logging artifact. Other frontend logs (INFO authentication, 4 before/10 after) and search INFO log (0 before/1 after at 1777722601) show no errors. Frontend_error rose 0 -> 0.5114, consistent with the reservation failures.", "confidence": 0.85}
```

**deployments agent** at 03:22:42: 1.74 s, 1938 tokens in (1792 cached), 268 out, $0.00019, status 200, stop

```json
{"finding": "The service state shows a clear failure at reservation: metric reservation_workload drops from 2.239 in the 5min before 1777722588 to 0 in the 5min after, and 'service reservation: no CPU or memory readings after 1777722588' indicates the reservation service stopped emitting its own readings (or is down/unready) at the incident onset. Consistently, call [frontend -> reservation] goes from 0.0% failing to 100.0% failing after 1777722588, and frontend logs show 'Reservation check availability failed' (0 before, 768 after) at 1777722588 plus 'Reservation failed' (0 before, 4 after) at 1777722591. This is measured by the frontend caller while reservation's own workload reading vanished, pointing to reservation itself being unavailable rather than a frontend-side issue. Other services show no missing readings or restarts; search_cpu rises (0.006737 to 3.27) and otel-collector_cpu rises (0.002356 to 0.03286) but with normal latencies and 0% call failures, so they are not the failing dependency.", "confidence": 0.9}
```

**security agent** at 03:22:42: 1.95 s, 1932 tokens in (1792 cached), 241 out, $0.00017, status 200, stop

```json
{"finding": "No evidence of an authentication, permission, or credential problem. The only auth-related log lines are normal INFO entries: log [frontend] INFO User authentication request: username=Cornell_73 (similar lines: 4 before, 10 after) at 1777722588 — a small volume change consistent with the frontend_workload rise (mean 4.381 before, 5.713 after), not an auth failure pattern. There are no 401/403, invalid-credential, permission-denied, or token errors in the evidence. The actual failure signature is elsewhere: call [frontend -> reservation] went 0.0% failing before to 100.0% after, with frontend errors 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after), metric reservation_workload mean 2.239 before to 0 after, and 'service reservation: no CPU or memory readings after 1777722588' — indicating the reservation service became unavailable, not an access-control issue at the frontend.", "confidence": 0.82}
```

**topology agent** at 03:22:42: 2.01 s, 1984 tokens in (1792 cached), 375 out, $0.00026, status 200, stop

```json
{"finding": "The only call that changed is frontend -> reservation: 0.0% failing before, 100.0% after, with the reported 90th-percentile time dropping from 0.00182 s to 2.15e-05 s (consistent with immediate failure rather than work being done). All other frontend calls (attractions, profile, recommendation, search, user) show 0.0% failing both before and after, and their latencies are stable or faster, so the fault is localized to the frontend -> reservation edge, not to the other dependencies. Corroborating signals: metric reservation_workload drops from mean 2.239 before 1777722588 to 0 after, and 'service reservation: no CPU or memory readings after 1777722588' — reservation stopped serving/emitting entirely at the incident onset. frontend_error rises from mean 0 to 0.5114 in the 5min after, with new frontend log lines 'ERROR Reservation check availability failed' (0 before, 768 after) at 1777722588 and 'ERROR Reservation failed' (0 before, 4 after) at 1777722591. Search shows elevated search_cpu (0.006737 before -> 3.27 after) and search_workload (1.826 -> 3.035), but search -> geo and search -> rate calls remain 0.0% failing with unchanged latency, so that is not on the failing path. Conclusion: reservation is the failing dependency; it appears down/unreachable (no workload, no CPU/memory readings, 100% call failures) starting at 1777722588, and frontend's failures and error logs are downstream of that.", "confidence": 0.9}
```

**main agent** at 03:22:44: 2.22 s, 1937 tokens in (128 cached), 301 out, $0.00045, status 200, stop

```json
{
  "title": "Reservation service outage causes frontend failures",
  "summary": "The reservation service became unavailable at 1777722588, causing all frontend calls to reservation to fail. Because frontend depends on reservation for availability checks and booking, users experienced 100% failing requests despite faster response times from immediate failures.",
  "cause": "The reservation service stopped serving entirely at 1777722588. Evidence: metric reservation_workload dropped from mean 2.239 before to 0 after 1777722588; 'service reservation: no CPU or memory readings after 1777722588' indicates the service stopped emitting its own metrics; call [frontend -> reservation] went from 0.0% failing to 100.0% failing; frontend error logs show 'Reservation check availability failed' (0 before, 768 after) at 1777722588 and 'Reservation failed' (0 before, 4 after) at 1777722591. All other frontend dependencies (attractions, profile, recommendation, search, user) remained at 0.0% failing, localizing the fault to reservation itself.",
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

## Try 3

**topology agent** at 03:22:48: 1.23 s, 1984 tokens in (1792 cached), 176 out, $0.00014, status 200, stop

```json
{
  "finding": "The only changed dependency is frontend -> reservation: failures went from 0.0% to 100.0% at 1777722588, while reservation_workload dropped from 2.239 to 0 and reservation has no CPU/memory readings after 1777722588. Frontend logs show 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after). All other frontend dependencies (attractions, profile, recommendation, search, user) remained at 0.0% failing, and search's calls to geo and rate also stayed at 0.0% failing. This isolates the fault to the reservation service or the frontend-reservation path, not to the other downstream services.",
  "confidence": 0.95
}
```

**security agent** at 03:22:48: 1.7 s, 1932 tokens in (1792 cached), 185 out, $0.00014, status 200, stop

```json
{"finding": "No access-control, authentication, permission, or credential evidence of a fault. The only auth-related line is a benign INFO log: 'User authentication request: username=Cornell_73' (4 similar before, 10 after) at 1777722588. The 100% failure and 0 workload for reservation (metric reservation_workload: 2.239 before, 0 after; 'service reservation: no CPU or memory readings after 1777722588') with frontend errors 'Reservation check availability failed' (0 before, 768 after) and 'Reservation failed' (0 before, 4 after) point to reservation being down/unreachable rather than an authentication or authorization failure; frontend's other calls (attractions, recommendation, profile, user, search) all remained 0.0% failing.", "confidence": 0.8}
```

**logs agent** at 03:22:48: 1.74 s, 1937 tokens in (1792 cached), 269 out, $0.00019, status 200, stop

```json
{"finding": "The logs point to reservation being unavailable from 1777722588 onward: frontend logged 'Reservation check availability failed' (0 before, 768 after, first at 1777722588) and 'Reservation failed' (0 before, 4 after, first at 1777722591). Simultaneously, metric reservation_workload dropped from mean 2.239 before to 0 after, and 'service reservation: no CPU or memory readings after 1777722588', consistent with the reservation service stopping or becoming unreachable. The direct call [frontend -> reservation] went from 0.0% failing to 100.0% failing after, while frontend calls to attractions, recommendation, profile, user, and search stayed at 0.0% failing. frontend_error rose from mean 0 to 0.5114 and frontend_workload rose from 4.381 to 5.713. Other logs (frontend INFO 'User authentication request: username=Cornell_73', 4 before/10 after; search INFO 'Searching nearby hotels', 0 before/1 after) show no error pattern. So the log evidence localizes the failure to the reservation dependency rather than frontend itself.", "confidence": 0.93}
```

**monitoring agent** at 03:22:48: 1.82 s, 1938 tokens in (1792 cached), 243 out, $0.00017, status 200, stop

```json
{
  "finding": "The reservation service appears to have failed at 1777722588. All calls from frontend to reservation went from 0.0% failing to 100.0% failing, and reservation_workload dropped from mean 2.239 to 0, with no CPU or memory readings after 1777722588. Frontend logged 768 'Reservation check availability failed' errors and 4 'Reservation failed' errors after that time. Other frontend calls (attractions, recommendation, profile, user, search) remained at 0.0% failing, and their latencies did not show a matching degradation. The search service shows a CPU increase (mean 0.006737 to 3.27) and memory increase (1.839e+07 to 3.144e+07), but search calls from frontend stayed at 0.0% failing and latency was stable (90% within 0.00789 s before, 0.00832 s after), so this is likely a secondary effect or unrelated. Overall, the evidence points to reservation as the failing service.",
  "confidence": 0.95
}
```

**deployments agent** at 03:22:48: 2.08 s, 1938 tokens in (1792 cached), 387 out, $0.00026, status 200, stop

```json
{"finding": "The reservation service is the clear point of failure: frontend's calls to reservation went from 0.0% failing to 100.0% failing after 1777722588, while reservation_workload dropped from mean 2.239 before to 0 after, and the evidence explicitly notes 'service reservation: no CPU or memory readings after 1777722588' — i.e. reservation stopped emitting its own telemetry entirely, consistent with the service being down, unready, or restarted/crashed at that timestamp. Frontend logged 'ERROR Reservation check availability failed' (0 before, 768 after) at 1777722588 and 'ERROR Reservation failed' (0 before, 4 after) at 1777722591, and frontend_error rose from 0 to 0.5114. All other frontend dependencies stayed at 0.0% failing (attractions, recommendation, profile, user, search), so the fault is localized to reservation rather than frontend's other downstreams. Note the reported latency drop (frontend_latency-90 0.01401 -> 0.007296) is because failing calls return fast, not because the system got faster. Secondary observation: search_cpu rose from 0.006737 to 3.27 and search_mem from 1.839e+07 to 3.144e+07 alongside search_workload 1.826 -> 3.035, and otel-collector_cpu rose 0.002356 -> 0.03286, but search's own calls (search -> geo, search -> rate) showed 0.0% failing with normal latency, so these look like load/collection effects rather than the cause. No other service shows missing readings or restarts in the evidence.", "confidence": 0.9}
```

**main agent** at 03:22:51: 2.0 s, 1957 tokens in (128 cached), 372 out, $0.00050, status 200, stop

```json
{"title": "Reservation service down, causing frontend failures", "summary": "At 1777722588 the reservation service stopped responding: all frontend calls to reservation went from 0.0% failing to 100.0% failing, and reservation emitted no workload, CPU, or memory readings afterward. Frontend logged 768 'Reservation check availability failed' and 4 'Reservation failed' errors, while all other frontend dependencies stayed at 0.0% failing, so the fault is isolated to reservation.", "cause": "The reservation service went down at 1777722588. Evidence: metric reservation_workload dropped from mean 2.239 to 0; 'service reservation: no CPU or memory readings after 1777722588'; call [frontend -> reservation] went from 0.0% failing to 100.0% failing; frontend logged 'Reservation check availability failed' (0 before, 768 after, first at 1777722588) and 'Reservation failed' (0 before, 4 after, first at 1777722591); frontend_error rose from mean 0 to 0.5114. All other frontend calls (attractions, recommendation, profile, user, search) remained at 0.0% failing, and search's calls to geo and rate stayed at 0.0% failing, ruling out those services. The reported latency drop (frontend_latency-90 0.01401 -> 0.007296) reflects fast-failing calls rather than improved performance.", "root_causes": [{"service": "reservation", "fault_type": "service_down"}], "propagation": [{"from": "reservation", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Starting at 1777722588, the reservation service stopped serving | it makes no statement the records cover |
| supported | The reservation service workload dropped from 2.239 to 0 | reservation workload went from 2.239 to 0 |
| not_enough_evidence | The reservation service emitted no CPU or memory readings after 1777722588 | it states no change or value to check |
| not_enough_evidence | All frontend calls to reservation failed immediately | frontend -> reservation: share went from 0 to 100; not checked: all immediately |
| not_enough_evidence | Frontend produced 768 'Reservation check availability failed' errors | frontend error went from 0 to 0.5114: the value differs; not checked: produced check availability failed' |
| not_enough_evidence | Frontend produced 4 'Reservation failed' errors | frontend error went from 0 to 0.5114: the value differs; not checked: produced failed' |
| not_enough_evidence | Other frontend dependencies stayed healthy | it makes no statement the records cover |
| not_enough_evidence | The reservation service went down at 1777722588 | it makes no statement the records cover |
| supported | The call from frontend to reservation went from 0.0% failing to 100.0% failing | frontend -> reservation: share went from 0 to 100 |
| supported | The 90th-percentile duration of calls from frontend to reservation collapsed from 0.00182 s to 2.15e-05 s | frontend -> reservation: time went from 0.00182 to 2.15e-05 |
| not_enough_evidence | The frontend-to-reservation failures were immediate failures, not timeouts | it makes no statement the records cover |
| supported | The reservation_workload metric dropped from a mean of 2.239 to 0 | reservation workload went from 2.239 to 0 |
| not_enough_evidence | The reservation service had no CPU or memory readings after 1777722588 | it states no change or value to check |
| supported | Frontend logged 768 'Reservation check availability failed' errors starting at 1777722588 | quotes a recorded log line |
| supported | Frontend logged 4 'Reservation failed' errors at 1777722591 | quotes a recorded log line |
| not_enough_evidence | Other frontend dependencies (attractions, recommendation, profile, user, search) remained at 0.0% failing | it makes no statement the records cover |
| not_enough_evidence | Frontend's own CPU and memory stayed normal | frontend cpu went from 0.0109 to 0.00938, which is neither stable nor a clear change |
| supported | search_cpu rose from 0.006737 to 3.27 | search cpu went from 0.006737 to 3.27 |
| supported | otel-collector_cpu rose from 0.002356 to 0.03286 | otel-collector cpu went from 0.002356 to 0.03286 |
| not_enough_evidence | Search calls stayed at 0.0% failing | it makes no statement the records cover |
| not_enough_evidence | The search_cpu and otel-collector_cpu rises did not affect search calls | otel-collector cpu went from 0.002356 to 0.03286; not checked: affect calls |
| not_enough_evidence | The search_cpu and otel-collector_cpu rises are not the cause of the incident | no cpu measurement for one named service |
| not_enough_evidence | The reservation service outage caused frontend failures | it makes no statement the records cover |
