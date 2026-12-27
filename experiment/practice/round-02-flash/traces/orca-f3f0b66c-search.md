# orca-f3f0b66c, search

- System: otel-demo
- True cause: product-catalog (service_down)
- Cost: $0.0066 for 21 calls, 24.5 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | product-catalog (code_slow) | yes | no |
| 2 | product-catalog (code_slow) | yes | no |
| 3 | product-catalog (code_slow) | yes | no |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 27.8% after; 90% finished within 0.00362 s before, 84.5 s after. Page 2: 0.0% failing before, 40.0% after; 90% finished within 0.0319 s before, 83.6 s after. Page 3: 0.0% failing before, 14.3% after; 90% finished within 0.015 s before, 14.6 s after

## Evidence shown (20 lines)

```text
call [frontend-proxy -> frontend] 8.7% failing before, 10.6% after; 90% finished within 0.0147 s before, 15 s after
call [frontend -> product-catalog] 0.0% failing before, 20.6% after; 90% finished within 0.00731 s before, 41.3 s after
metric frontend_latency-90: mean 0.0142 in the 5min before 1777721804, 15 in the 5min after
metric frontend-proxy_latency-90: mean 0.01483 in the 5min before 1777721804, 15 in the 5min after
metric frontend_error: mean 0.09062 in the 5min before 1777721804, 0.167 in the 5min after
metric frontend_workload: mean 2.142 in the 5min before 1777721804, 1.46 in the 5min after
metric frontend-proxy_error: mean 0.08683 in the 5min before 1777721804, 0.2168 in the 5min after
metric frontend-proxy_workload: mean 1.118 in the 5min before 1777721804, 0.7548 in the 5min after
call [frontend -> cart] 0.0% failing before, 0.0% after; 90% finished within 0.00176 s before, 0.00194 s after
service frontend-proxy: no CPU or memory readings before 1777721804
log [frontend-proxy] [2026-05-02T11:36:54.061Z] "GET /api/products/9SIQT8TOJO HTTP/1.1" 504 UT response_timeout - "-" 0 24 14997 - "-" "python-requests/2.32.5" "<ID>" "frontend-proxy:8080" "192.168.149.248:8080" frontend 10.125.239.178:48778 10.125.239.178:8080 10.125.239.114:40288 - - (similar lines: 0 before, 13 after) (at 1777721814)
call [checkout -> payment] 0.0% failing before, 0.0% after; 90% finished within 0.00184 s before, 0.00216 s after
metric fraud-detection_latency-90: mean 0.05008 in the 5min before 1777721804, 0.08234 in the 5min after
metric ad_workload: mean 0.09372 in the 5min before 1777721804, 0.0501 in the 5min after
call [checkout -> email] 0.0% failing before, 0.0% after; 90% finished within 0.0043 s before, 0.00518 s after
metric product-catalog_workload: mean 1.064 in the 5min before 1777721804, 0.678 in the 5min after
metric frontend_cpu: mean 0.006188 in the 5min before 1777721804, 0.004543 in the 5min after
call [cart -> flagd] 0.0% failing before, 0.0% after; 90% finished within 0.00073 s before, 0.000776 s after
call [frontend -> checkout] 0.0% failing before, 0.0% after; 90% finished within 0.0232 s before, 0.021 s after
call [checkout -> cart] 0.0% failing before, 0.0% after; 90% finished within 0.00158 s before, 0.00163 s after
```

## Try 1

**security agent** at 03:11:08: 1.19 s, 1242 tokens in (128 cached), 143 out, $0.00025, status 200, stop

```json
{"finding": "No evidence of authentication, permission, or credential problems. All observed inter-service calls show 0.0% failing before and after (frontend->cart, checkout->payment, checkout->email, cart->flagd, frontend->checkout, checkout->cart), and error/latency changes are concentrated in frontend->product-catalog (0.0% to 20.6% failing, 0.00731 s to 41.3 s) and frontend-proxy 504 response_timeout logs (0 before, 13 after). Nothing in the evidence indicates auth failures, permission denials, or credential issues.", "confidence": 0.7}
```

**logs agent** at 03:11:08: 1.3 s, 1247 tokens in (128 cached), 182 out, $0.00028, status 200, stop

```json
{"finding": "Log evidence shows a clear change in frontend-proxy logs: 0 matching lines before 1777721804 vs 13 similar lines after, beginning at 1777721814. The lines are 504 UT response_timeout errors for GET /api/products/9SIQT8TOJO, with response_time 14997 and client python-requests/2.32.5, recorded on frontend-proxy:8080. This aligns with the frontend -> product-catalog call degrading to 20.6% failing after and 90th percentile 41.3 s, and with frontend-proxy latency-90 rising from 0.01483 to 15 and frontend-proxy_error from 0.08683 to 0.2168. No notable log evidence of errors in other services was provided.", "confidence": 0.78}
```

**topology agent** at 03:11:08: 1.99 s, 1301 tokens in (128 cached), 466 out, $0.00046, status 200, stop

```json
{"finding": "Topology shows frontend-proxy -> frontend -> product-catalog as the affected dependency path. The only calls with a marked degradation are frontend -> product-catalog (0.0% failing before to 20.6% after; p90 0.00731 s to 41.3 s) and frontend-proxy -> frontend (8.7% to 10.6% failing; p90 0.0147 s to 15 s). All other observed calls are essentially unchanged: frontend -> cart (0.0% failing; 0.00176 s to 0.00194 s), frontend -> checkout (0.0%; 0.0232 s to 0.021 s), checkout -> payment (0.0%; 0.00184 s to 0.00216 s), checkout -> email (0.0%; 0.0043 s to 0.00518 s), checkout -> cart (0.0%; 0.00158 s to 0.00163 s), and cart -> flagd (0.0%; 0.00073 s to 0.000776 s). This localizes the fault to the frontend's product-catalog dependency (or product-catalog itself), with frontend-proxy -> frontend degradation as the downstream symptom; unrelated branches (cart, checkout, payment, email, flagd) are not implicated. Supporting signals: frontend-proxy 504 response_timeout logs (0 before, 13 after, e.g. at 1777721814), frontend_latency-90 0.0142 -> 15, frontend-proxy_latency-90 0.01483 -> 15, frontend_error 0.09062 -> 0.167, frontend-proxy_error 0.08683 -> 0.2168, and lower workload on frontend (2.142 -> 1.46), frontend-proxy (1.118 -> 0.7548) and product-catalog (1.064 -> 0.678). frontend-proxy has no CPU/memory readings before 1777721804.", "confidence": 0.82}
```

**deployments agent** at 03:11:08: 2.14 s, 1248 tokens in (128 cached), 334 out, $0.00037, status 200, stop

```json
{"finding": "Deployment/state signals: frontend-proxy has no CPU or memory readings before 1777721804, i.e. no resource telemetry for it prior to the onset; this could reflect a restart, a new pod/instance, or missing metrics collection, but the evidence cannot distinguish among these. frontend-proxy_workload dropped from mean 1.118 to 0.7548 and frontend_workload from 2.142 to 1.46 after 1777721804, while frontend-proxy_error rose from 0.08683 to 0.2168 and frontend_error from 0.09062 to 0.167; frontend_latency-90 went from 0.0142 to 15 and frontend-proxy_latency-90 from 0.01483 to 15. A frontend-proxy log at 1777721814 shows a 504 UT response_timeout for GET /api/products/9SIQT8TOJO with response_time 14997 ms (13 similar lines after, 0 before). Other services show no restart or readiness anomalies in the provided evidence: cart, checkout, payment, email, and flagd calls are 0.0% failing both before and after with comparable latencies, and product-catalog_workload fell from 1.064 to 0.678. No explicit restart counts or readiness-probe results are present in the evidence, so the only state-of-service observation of note is the missing pre-onset readings for frontend-proxy.", "confidence": 0.55}
```

**monitoring agent** at 03:11:08: 2.2 s, 1248 tokens in (128 cached), 372 out, $0.00039, status 200, stop

```json
{"finding": "The strongest signal is the frontend -> product-catalog call: 0.0% failing before vs 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s. This is consistent with the frontend symptoms (Page 1/2/3 p90 rising to 84.5 s, 83.6 s, and 14.6 s, with 27.8%/40.0%/14.3% failing after) and with frontend-proxy returning 504 response_timeout logs (13 similar lines after 1777721804, 0 before). frontend and frontend-proxy latency-90 metrics also rose (frontend: 0.0142 -> 15; frontend-proxy: 0.01483 -> 15), and frontend-proxy error rose from 0.08683 to 0.2168. product-catalog workload dropped from 1.064 to 0.678, while frontend workload dropped from 2.142 to 1.46; frontend CPU fell from 0.006188 to 0.004543. Other calls remained healthy (frontend -> cart 0.0% failing, 0.00176 s -> 0.00194 s; frontend -> checkout 0.0% failing, 0.0232 s -> 0.021 s; checkout -> payment/email/cart all 0.0% failing). No CPU or memory readings exist for frontend-proxy before 1777721804, so resource evidence there is absent. The evidence points to product-catalog as the likely cause or bottleneck, with frontend/frontend-proxy as downstream symptoms.", "confidence": 0.86}
```

**main agent** at 03:11:11: 2.44 s, 2140 tokens in (128 cached), 486 out, $0.00059, status 200, stop

```json
{"title": "Product-catalog slowdown caused frontend request failures", "summary": "Starting around 1777721804, the frontend's calls to product-catalog began failing and taking tens of seconds, which propagated through frontend to frontend-proxy as 504 response timeouts. Users saw slow or failing requests across all three frontend pages, with failure rates rising from 0.0% to 27.8%/40.0%/14.3% and p90 latency rising to 84.5 s, 83.6 s, and 14.6 s.", "cause": "The root cause is product-catalog. The frontend -> product-catalog call degraded from 0.0% failing before 1777721804 to 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s. product-catalog workload fell from 1.064 to 0.678, consistent with requests being held up. All other calls stayed healthy (frontend -> cart 0.0% failing, 0.00176 s -> 0.00194 s; frontend -> checkout 0.0% failing, 0.0232 s -> 0.021 s; checkout -> payment/email/cart all 0.0% failing), localizing the fault to product-catalog rather than the frontend or unrelated branches. frontend-proxy logged 13 504 response_timeout errors after 1777721804 (0 before), e.g. at 1777721814 for GET /api/products/9SIQT8TOJO with response_time 14997 ms, and frontend-proxy_latency-90 rose from 0.01483 s to 15 s while frontend_latency-90 rose from 0.0142 s to 15 s. The fault type is code_slow: product-catalog's own request handling became slow, holding requests long enough to time out, rather than failing outright or losing network connectivity.", "root_causes": [{"service": "product-catalog", "fault_type": "code_slow"}], "propagation": [{"from": "product-catalog", "to": "frontend"}, {"from": "frontend", "to": "frontend-proxy"}]}
```

## Try 2

**security agent** at 03:11:15: 1.35 s, 1242 tokens in (1024 cached), 173 out, $0.00014, status 200, stop

```json
{"finding": "No evidence of an authentication, permission, or credential problem in the supplied data. The failing call path [frontend -> product-catalog] shows 0.0% failing before and 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s, and [frontend-proxy -> frontend] shows 8.7% failing before and 10.6% after (p90 0.0147 s to 15 s). frontend-proxy logs show 504 UT response_timeout entries (0 before, 13 after), which indicates upstream request timeouts rather than 401/403 authorization or credential failures. No authentication, permission, or credential-related errors, denials, or token issues appear in the evidence.", "confidence": 0.8}
```

**logs agent** at 03:11:15: 1.38 s, 1247 tokens in (1024 cached), 229 out, $0.00017, status 200, stop

```json
{"finding": "Log evidence points to frontend-proxy timing out on requests to frontend: 13 log lines after 1777721804 (0 before) show \"GET /api/products/9SIQT8TOJO HTTP/1.1\" returning 504 UT response_timeout with response_time ~14997 ms, first seen at 1777721814. This matches the call [frontend-proxy -> frontend] degradation (8.7% failing before, 10.6% after; 90% latency 0.0147 s before, 15 s after) and the downstream call [frontend -> product-catalog] (0.0% failing before, 20.6% after; 90% 0.00731 s before, 41.3 s after), suggesting frontend-proxy's 504s are a symptom of frontend being blocked on product-catalog. Note frontend-proxy shows no CPU or memory readings before 1777721804, so resource metrics cannot confirm a local frontend-proxy cause.", "confidence": 0.8}
```

**deployments agent** at 03:11:15: 1.69 s, 1248 tokens in (1024 cached), 258 out, $0.00019, status 200, stop

```json
{"finding": "No restarts, readiness issues, or missing readings of note in my area. The only deployment-relevant observation is that service frontend-proxy has no CPU or memory readings before 1777721804, which coincides with the onset of the incident; there is no evidence of restarts or readiness failures for any service. The evidence is dominated by latency/error symptoms (frontend_latency-90 0.0142 -> 15, frontend-proxy_latency-90 0.01483 -> 15, frontend_error 0.09062 -> 0.167, frontend-proxy_error 0.08683 -> 0.2168), with frontend -> product-catalog 0.0% failing before vs 20.6% after and 90% within 0.00731 s before vs 41.3 s after, plus a frontend-proxy 504 response_timeout log line at 1777721814. workload metrics fell (frontend_workload 2.142 -> 1.46, product-catalog_workload 1.064 -> 0.678), consistent with downstream blocking rather than a deployment event.", "confidence": 0.6}
```

**topology agent** at 03:11:15: 1.77 s, 1301 tokens in (1152 cached), 284 out, $0.00020, status 200, stop

```json
{"finding": "Topology view: the only dependency edge with a clear degradation is frontend -> product-catalog (0.0% failing before, 20.6% after; p90 0.00731 s before vs 41.3 s after), which matches the user-facing symptom propagated upstream through frontend-proxy -> frontend (8.7% -> 10.6% failing; p90 0.0147 s -> 15 s; 504 response_timeout logs appear only after 1777721804, 13 vs 0). Other downstream edges from frontend are unchanged: frontend -> cart (0.0% failing, p90 0.00176 s -> 0.00194 s) and frontend -> checkout (0.0% failing, p90 0.0232 s -> 0.021 s); checkout -> cart, checkout -> payment, checkout -> email, and cart -> flagd all show 0.0% failing and negligible latency change. So among the observed call graph, product-catalog is the only downstream service whose calls changed, making it the likely origin; frontend and frontend-proxy show the propagated symptom. Note the evidence contains no call-level metrics for product-catalog's own downstream dependencies, so the fault could still originate below product-catalog.", "confidence": 0.72}
```

**monitoring agent** at 03:11:15: 1.82 s, 1248 tokens in (1024 cached), 273 out, $0.00020, status 200, stop

```json
{
  "finding": "The evidence points to product-catalog as the likely root cause. The call frontend -> product-catalog shows 0.0% failing before and 20.6% after, with 90th percentile latency increasing from 0.00731 s to 41.3 s. This aligns with the user-reported frontend failures (27.8% on Page 1, 40.0% on Page 2, 14.3% on Page 3) and the frontend-proxy logs showing 504 response_timeout errors (13 similar lines after). Other calls (frontend -> cart, frontend -> checkout, checkout -> payment, checkout -> email, checkout -> cart, cart -> flagd) show no failures and minimal latency changes. Metrics for frontend and frontend-proxy show increased latency and error rates, but these are downstream symptoms. Product-catalog_workload decreased from 1.064 to 0.678, consistent with requests hanging or failing. No CPU or memory readings are available for frontend-proxy before the incident, but frontend_cpu decreased slightly (0.006188 to 0.004543). Overall, the evidence strongly indicates a degradation in product-catalog causing the frontend slowdown and failures.",
  "confidence": 0.9
}
```

**main agent** at 03:11:17: 1.67 s, 1857 tokens in (128 cached), 363 out, $0.00048, status 200, stop

```json
{
  "title": "Product-catalog degradation causes frontend slowdown and 504 errors",
  "summary": "The product-catalog service experienced a severe degradation, causing requests from frontend to hang and fail. This led to increased latency and 504 response_timeout errors at frontend-proxy, which propagated to users as slow or failing page loads.",
  "cause": "The root cause is a fault in product-catalog. The call frontend -> product-catalog shows 0.0% failing before and 20.6% after, with 90th percentile latency increasing from 0.00731 s to 41.3 s. This aligns with the user-reported frontend failures (27.8% on Page 1, 40.0% on Page 2, 14.3% on Page 3) and the frontend-proxy logs showing 504 response_timeout errors (13 similar lines after). Other calls (frontend -> cart, frontend -> checkout, checkout -> payment, checkout -> email, checkout -> cart, cart -> flagd) show no failures and minimal latency changes. Metrics for frontend and frontend-proxy show increased latency and error rates, but these are downstream symptoms. Product-catalog_workload decreased from 1.064 to 0.678, consistent with requests hanging or failing.",
  "root_causes": [
    {
      "service": "product-catalog",
      "fault_type": "code_slow"
    }
  ],
  "propagation": [
    {
      "from": "product-catalog",
      "to": "frontend"
    },
    {
      "from": "frontend",
      "to": "frontend-proxy"
    }
  ]
}
```

## Try 3

**logs agent** at 03:11:21: 1.23 s, 1247 tokens in (1024 cached), 186 out, $0.00015, status 200, stop

```json
{"finding": "Log evidence shows frontend-proxy returning 504 gateway timeouts with response_timeout on GET /api/products/9SIQT8TOJO: 0 similar lines before 1777721804 and 13 after, first seen at 1777721814, with response_time 14997 ms and 24-byte body. This aligns with the frontend-proxy call failure rate rising from 8.7% to 10.6% and p90 latency rising from 0.0147 s to 15 s, and with frontend -> product-catalog failures rising from 0.0% to 20.6% (p90 0.00731 s -> 41.3 s). The logs indicate frontend-proxy is timing out while waiting on the frontend/product-catalog path rather than an error generated locally.", "confidence": 0.75}
```

**security agent** at 03:11:21: 1.77 s, 1242 tokens in (1024 cached), 192 out, $0.00015, status 200, stop

```json
{"finding": "No access-control signal is present in the evidence: there are no authentication failures, permission denials, credential errors, or unauthorized-access logs for any service. The only error logs shown are frontend-proxy 504 upstream response_timeout entries on GET /api/products/9SIQT8TOJO (0 before, 13 after, first at 1777721814), and the failures are concentrated on the frontend -> product-catalog call (0.0% failing before, 20.6% after; 90th percentile 0.00731 s before, 41.3 s after), which points to a latency/timeout issue rather than an authentication, permission, or credential problem. Services with no notable access findings include frontend, frontend-proxy, product-catalog, cart, checkout, payment, email, flagd, fraud-detection, and ad.", "confidence": 0.72}
```

**deployments agent** at 03:11:21: 2.08 s, 1248 tokens in (1024 cached), 255 out, $0.00019, status 200, stop

```json
{"finding": "No deployment-side signal of note: the evidence contains no restart, readiness, or rollout information for any service. The only state-related observation is that service frontend-proxy has no CPU or memory readings before 1777721804 (missing readings), and its workload dropped from mean 1.118 to 0.7548 while frontend_workload dropped from 2.142 to 1.46; frontend_cpu is also low and slightly lower after (0.006188 to 0.004543). Missing pre-incident CPU/memory readings for frontend-proxy could mean the pod was recently (re)started or not yet reporting metrics at 1777721804, but nothing in the evidence confirms a restart or readiness failure. The dominant symptom is instead downstream: call [frontend -> product-catalog] went from 0.0% failing to 20.6% failing with p90 from 0.00731 s to 41.3 s, and frontend-proxy logged 13 '504 UT response_timeout' lines after (0 before), pointing at product-catalog rather than a deployment change in frontend or frontend-proxy.", "confidence": 0.55}
```

**topology agent** at 03:11:21: 2.2 s, 1301 tokens in (1152 cached), 321 out, $0.00022, status 200, stop

```json
{"finding": "The only dependency edge that degraded is frontend -> product-catalog: 0.0% failing before vs 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s. The upstream edge frontend-proxy -> frontend also degraded (8.7% to 10.6% failing; p90 0.0147 s to 15 s), consistent with frontend blocking on product-catalog; frontend-proxy logs show 504 response_timeout on GET /api/products/... (13 similar lines after, 0 before, first at 1777721814). All other listed calls are unchanged: frontend -> cart (0.0% failing, p90 0.00176 s to 0.00194 s), frontend -> checkout (0.0% failing, p90 0.0232 s to 0.021 s), checkout -> payment, checkout -> email, checkout -> cart, and cart -> flagd. So the topology points to product-catalog as the degraded dependency behind frontend (and thus frontend-proxy) symptoms; frontend, cart, checkout, payment, email and flagd show no failing-call signal of their own. Note product-catalog_workload fell from 1.064 to 0.678, which is consistent with requests stalling there rather than with load growth. No evidence in this set implicates services outside the frontend -> product-catalog path.", "confidence": 0.78}
```

**monitoring agent** at 03:11:21: 2.41 s, 1248 tokens in (1024 cached), 434 out, $0.00030, status 200, stop

```json
{"finding": "The evidence points to the frontend -> product-catalog call as the primary degraded path: it went from 0.0% failing before 1777721804 to 20.6% failing after, with p90 latency rising from 0.00731 s to 41.3 s. This aligns with the frontend symptoms (frontend_latency-90 mean 0.0142 -> 15 s; frontend_error 0.09062 -> 0.167) and frontend-proxy latency (0.01483 -> 15 s; frontend-proxy_error 0.08683 -> 0.2168), plus 13 frontend-proxy 504 response_timeout log lines after the change. Other downstream calls stayed healthy (frontend -> cart 0.0% failing, p90 0.00176 -> 0.00194 s; frontend -> checkout 0.0% failing, p90 0.0232 -> 0.021 s; checkout -> payment, checkout -> email, checkout -> cart, cart -> flagd all 0.0% failing with negligible latency change). product-catalog_workload fell from 1.064 to 0.678, while frontend_workload fell 2.142 -> 1.46 and frontend-proxy_workload fell 1.118 -> 0.7548, consistent with requests stalling on the product-catalog path. frontend_cpu declined (0.006188 -> 0.004543), so CPU saturation is not indicated; no CPU/memory readings exist for frontend-proxy before 1777721804. fraud-detection_latency-90 rose modestly (0.05008 -> 0.08234) and ad_workload halved (0.09372 -> 0.0501), but neither is on the failing path. The failure is concentrated in product-catalog or its callers, not in cart, checkout, payment, email, or flagd.", "confidence": 0.82}
```

**main agent** at 03:11:23: 2.21 s, 2032 tokens in (128 cached), 416 out, $0.00054, status 200, stop

```json
{"title": "Frontend requests stalled on product-catalog calls", "summary": "Frontend users saw slow or failing requests starting around 1777721804. Requests to product-catalog became slow and partially failed, causing frontend to hang and frontend-proxy to return 504 gateway timeouts. Other downstream services remained healthy, indicating the fault originated in product-catalog.", "cause": "The root cause is product-catalog: the frontend -> product-catalog call went from 0.0% failing before 1777721804 to 20.6% failing after, with p90 latency rising from 0.00731 s to 41.3 s. product-catalog_workload fell from 1.064 to 0.678, consistent with requests stalling inside product-catalog rather than increased load. frontend-proxy logged 13 '504 UT response_timeout' lines after 1777721804 (0 before), first at 1777721814, with response_time 14997 ms on GET /api/products/9SIQT8TOJO. All other downstream calls stayed healthy: frontend -> cart (0.0% failing, p90 0.00176 -> 0.00194 s), frontend -> checkout (0.0% failing, p90 0.0232 -> 0.021 s), checkout -> payment, checkout -> email, checkout -> cart, and cart -> flagd. frontend_cpu declined (0.006188 -> 0.004543), so CPU saturation is not indicated, and no memory or security/access-control signal was found. The latency and timeout pattern points to product-catalog's own code being slow.", "root_causes": [{"service": "product-catalog", "fault_type": "code_slow"}], "propagation": [{"from": "product-catalog", "to": "frontend"}, {"from": "frontend", "to": "frontend-proxy"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Starting around 1777721804, the frontend's calls to product-catalog began failing and taking tens of seconds | frontend -> product-catalog: share went from 0 to 20.6; not checked: around tens seconds |
| not_enough_evidence | The product-catalog slowdown propagated through frontend to frontend-proxy as 504 response timeouts | it makes no statement the records cover |
| not_enough_evidence | Users saw slow or failing requests across all three frontend pages | it makes no statement the records cover |
| not_enough_evidence | Frontend failure rates rose from 0.0% to 27.8%/40.0%/14.3% | it makes no statement the records cover |
| not_enough_evidence | Frontend p90 latency rose to 84.5 s, 83.6 s, and 14.6 s | frontend latency-90 went from 0.0142 to 15; not checked: 84 5 s 83 6 s |
| not_enough_evidence | The root cause is product-catalog | it makes no statement the records cover |
| not_enough_evidence | The frontend -> product-catalog call degraded from 0.0% failing before 1777721804 to 20.6% after | frontend -> product-catalog: share went from 0 to 20.6; not checked: degraded |
| supported | The frontend -> product-catalog p90 latency rose from 0.00731 s to 41.3 s | frontend -> product-catalog: time went from 0.00731 to 41.3 |
| not_enough_evidence | product-catalog workload fell from 1.064 to 0.678, consistent with requests being held up | product-catalog workload went from 1.064 to 0.678; not checked: consistent requests being held up |
| not_enough_evidence | All other calls stayed healthy, including frontend -> cart at 0.0% failing with latency 0.00176 s -> 0.00194 s | frontend -> cart: share went from 0 to 0; time went from 0.00176 to 0.00194; not checked: all other healthy including |
| supported | frontend -> checkout stayed at 0.0% failing with latency 0.0232 s -> 0.021 s | frontend -> checkout: share went from 0 to 0; time went from 0.0232 to 0.021 |
| not_enough_evidence | checkout -> payment/email/cart all stayed at 0.0% failing | checkout -> payment: share went from 0 to 0; not checked: email cart all |
| not_enough_evidence | The fault is localized to product-catalog rather than the frontend or unrelated branches | it makes no statement the records cover |
| not_enough_evidence | frontend-proxy logged 13 504 response_timeout errors after 1777721804 and 0 before | it states no change or value to check |
| not_enough_evidence | frontend-proxy logged a 504 response_timeout at 1777721814 for GET /api/products/9SIQT8TOJO with response_time 14997 ms | it makes no statement the records cover |
| supported | frontend-proxy_latency-90 rose from 0.01483 s to 15 s | frontend-proxy latency-90 went from 0.01483 to 15 |
| supported | frontend_latency-90 rose from 0.0142 s to 15 s | frontend latency-90 went from 0.0142 to 15 |
| not_enough_evidence | The fault type is code_slow | it makes no statement the records cover |
| not_enough_evidence | product-catalog's own request handling became slow, holding requests long enough to time out rather than failing outright or losing network connectivity | it makes no statement the records cover |
