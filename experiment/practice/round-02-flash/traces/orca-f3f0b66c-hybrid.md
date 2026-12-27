# orca-f3f0b66c, hybrid

- System: otel-demo
- True cause: product-catalog (service_down)
- Cost: $0.0061 for 21 calls, 23.9 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | product-catalog (code_slow) | yes | no |
| 2 | product-catalog (request_delay) | yes | no |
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
call [frontend -> checkout] 0.0% failing before, 0.0% after; 90% finished within 0.0232 s before, 0.021 s after
metric fraud-detection_latency-90: mean 0.05008 in the 5min before 1777721804, 0.08234 in the 5min after
metric ad_workload: mean 0.09372 in the 5min before 1777721804, 0.0501 in the 5min after
call [frontend -> ad] 0.0% failing before, 0.0% after; 90% finished within 0.0019 s before, 0.00188 s after
call [checkout -> email] 0.0% failing before, 0.0% after; 90% finished within 0.0043 s before, 0.00518 s after
metric product-catalog_workload: mean 1.064 in the 5min before 1777721804, 0.678 in the 5min after
metric frontend_cpu: mean 0.006188 in the 5min before 1777721804, 0.004543 in the 5min after
call [cart -> flagd] 0.0% failing before, 0.0% after; 90% finished within 0.00073 s before, 0.000776 s after
```

## Try 1

**deployments agent** at 03:11:33: 1.46 s, 1248 tokens in (640 cached), 211 out, $0.00022, status 200, stop

```json
{"finding": "No service restarts, readiness failures, or missing readings are reported in the supplied evidence. The only missing-reading note is for frontend-proxy: 'no CPU or memory readings before 1777721804', so its resource state before the incident cannot be assessed. Otherwise the evidence shows elevated latency and failures on frontend (frontend_latency-90: mean 0.0142 before, 15 after; frontend_error: mean 0.09062 before, 0.167 after) and frontend-proxy (frontend-proxy_latency-90: mean 0.01483 before, 15 after; frontend-proxy_error: mean 0.08683 before, 0.2168 after), plus a frontend-proxy 504 'response_timeout' log at 1777721814 (13 similar lines after, 0 before). No restart, readiness, or missing-reading evidence points to a service-state cause.", "confidence": 0.6}
```

**security agent** at 03:11:33: 1.64 s, 1242 tokens in (640 cached), 173 out, $0.00020, status 200, stop

```json
{"finding": "No evidence of an authentication, permission, or credential problem. All failing or slow calls are latency/timeout symptoms rather than 401/403 or auth errors: frontend -> product-catalog rises from 0.0% failing to 20.6% with p90 from 0.00731 s to 41.3 s, and frontend-proxy logs show 504 UT response_timeout (13 after vs 0 before) on GET /api/products/9SIQT8TOJO. Other calls remain at 0.0% failing (frontend -> cart, frontend -> checkout, frontend -> ad, checkout -> payment, checkout -> email, cart -> flagd). No access-control or credential-related log lines, metrics, or failures are present in the evidence.", "confidence": 0.86}
```

**logs agent** at 03:11:33: 1.86 s, 1247 tokens in (640 cached), 236 out, $0.00023, status 200, stop

```json
{"finding": "Only frontend-proxy logs are shown, and they show a clear change: the line at 2026-05-02T11:36:54.061Z (1777721814) is a \"GET /api/products/9SIQT8TOJO HTTP/1.1\" 504 UT response_timeout from frontend-proxy:8080 to frontend, with response_time 14997 and 0 bytes, and similar lines went from 0 before to 13 after. This aligns with frontend-proxy failing at 8.7% before vs 10.6% after and latency-90 rising from mean 0.01483 to 15 s, while the upstream call [frontend -> product-catalog] went from 0.0% to 20.6% failing and 0.00731 s to 41.3 s p90. The logs therefore show frontend-proxy timing out on product requests after 1777721804, consistent with a slow/failing product-catalog dependency rather than a frontend-proxy-only fault.", "confidence": 0.82}
```

**topology agent** at 03:11:33: 2.46 s, 1301 tokens in (640 cached), 406 out, $0.00034, status 200, stop

```json
{"finding": "The service-dependency edges in evidence are: frontend-proxy -> frontend -> {product-catalog, cart, checkout, ad}; cart -> flagd; checkout -> {payment, email}. Only one edge shows a material change after 1777721804: call [frontend -> product-catalog] went from 0.0% failing to 20.6% failing, with p90 rising from 0.00731 s to 41.3 s, and product-catalog_workload fell from 1.064 to 0.678. All other listed calls stayed at 0.0% failing with essentially unchanged latency (frontend -> cart 0.00176 s to 0.00194 s; frontend -> checkout 0.0232 s to 0.021 s; frontend -> ad 0.0019 s to 0.00188 s; checkout -> payment 0.00184 s to 0.00216 s; checkout -> email 0.0043 s to 0.00518 s; cart -> flagd 0.00073 s to 0.000776 s). The upstream edge frontend-proxy -> frontend degraded only mildly (8.7% to 10.6% failing, p90 0.0147 s to 15 s), consistent with propagation from frontend's product-catalog dependency rather than an independent frontend-proxy fault; the 504 response_timeout log lines at frontend-proxy (0 before, 13 after, first at 1777721814) are on GET /api/products/ paths, i.e. the product-catalog branch. Topology therefore points to product-catalog as the originating node, with frontend and frontend-proxy as downstream victims; the remaining dependency branches (cart, checkout, ad, payment, email, flagd) show no call-level change.", "confidence": 0.82}
```

**monitoring agent** at 03:11:33: 2.46 s, 1248 tokens in (640 cached), 419 out, $0.00034, status 200, stop

```json
{"finding": "The evidence points to a degradation centered on the frontend -> product-catalog path. Call [frontend -> product-catalog] went from 0.0% failing before to 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s. This aligns with the user-visible frontend symptoms: frontend_latency-90 mean rose from 0.0142 to 15, frontend_error mean from 0.09062 to 0.167, and frontend-proxy_latency-90 from 0.01483 to 15. A frontend-proxy 504 response_timeout log line appears at 1777721814 (13 similar lines after, 0 before), with response_time of 14997 ms. Other frontend dependencies show no failure/latency change: [frontend -> cart] 0.0% failing and p90 0.00176 s -> 0.00194 s; [frontend -> checkout] 0.0% failing and p90 0.0232 s -> 0.021 s; [frontend -> ad] 0.0% failing and p90 0.0019 s -> 0.00188 s. CPU readings are low and down slightly (frontend_cpu 0.006188 -> 0.004543); frontend_workload fell 2.142 -> 1.46 and frontend-proxy_workload fell 1.118 -> 0.7548, consistent with requests stalling rather than a CPU saturation. product-catalog_workload fell 1.064 -> 0.678. No CPU or memory readings exist for frontend-proxy before 1777721804, so memory/CPU cannot be assessed there. Overall, the strongest evidence is a slowdown/failure in product-catalog as called by frontend, not in frontend's other downstream calls.", "confidence": 0.82}
```

**main agent** at 03:11:35: 1.94 s, 2089 tokens in (128 cached), 347 out, $0.00050, status 200, stop

```json
{
  "title": "Product-catalog slowdown causes frontend timeouts",
  "summary": "Users experienced slow or failing frontend requests starting at 1777721804. The frontend's calls to product-catalog became slow and failed, causing frontend-proxy to return 504 timeouts. Other frontend dependencies were unaffected.",
  "cause": "The root cause is a slowdown in product-catalog. Evidence: the call [frontend -> product-catalog] went from 0.0% failing before to 20.6% after, with p90 latency rising from 0.00731 s to 41.3 s, and product-catalog_workload fell from 1.064 to 0.678. Frontend-proxy logged 504 response_timeout errors (13 after vs 0 before) on GET /api/products/ paths, with response_time 14997 ms. Other calls from frontend to cart, checkout, and ad remained at 0.0% failing with unchanged latency. No CPU or memory saturation was observed; frontend CPU was low (0.006188 -> 0.004543). The fault type is code_slow because the service's own code was slow, not due to resource stress or network issues.",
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

## Try 2

**logs agent** at 03:11:39: 1.49 s, 1247 tokens in (1024 cached), 238 out, $0.00018, status 200, stop

```json
{"type": "json_object", "finding": "The frontend-proxy log evidence shows a clear timeout symptom: 13 lines after 1777721804 (0 before) matching \"GET /api/products/9SIQT8TOJO HTTP/1.1\" 504 UT response_timeout, with response_time 14997 ms, e.g. at 2026-05-02T11:36:54.061Z (1777721814). These 504 response_timeout entries align with the failing/slow frontend requests and the frontend-proxy error rise (0.08683 before to 0.2168 after) and latency-90 (0.01483 s to 15 s). The timeout target is the frontend upstream, and the slow/failing downstream call is frontend -> product-catalog (0.0% failing before, 20.6% after; 90% 0.00731 s to 41.3 s), suggesting product-catalog is the source of the proxy 504s. No other log lines of note are present in the evidence.", "confidence": 0.78}
```

**deployments agent** at 03:11:39: 1.87 s, 1248 tokens in (1024 cached), 232 out, $0.00018, status 200, stop

```json
{"finding": "In my area (deployment/service state: restarts, readiness, missing readings) the only concrete signal is that service frontend-proxy has no CPU or memory readings before 1777721804, i.e. no resource telemetry was being reported for it in the 5 minutes prior to onset. No restart counts, readiness/liveness status changes, or other missing-reading gaps are present in the evidence for any other service. The frontend-proxy pod is nevertheless actively serving traffic after the onset (log at 1777721814 shows a 504 UT response_timeout after 14997 ms, with 0 similar lines before and 13 after), so this looks like a telemetry-collection gap rather than a crash-loop or unready pod, and it coincides with the degraded frontend-proxy/frontend path (frontend-proxy_error mean 0.08683 -> 0.2168; frontend-proxy_latency-90 0.01483 -> 15 s). I cannot confirm a deployment/rollout event from the given evidence.", "confidence": 0.55}
```

**monitoring agent** at 03:11:39: 1.95 s, 1248 tokens in (1024 cached), 419 out, $0.00029, status 200, stop

```json
{"finding": "The strongest signal is in frontend -> product-catalog: failures rose from 0.0% to 20.6%, and p90 latency rose from 0.00731 s to 41.3 s. This aligns with the user symptom: frontend page failures increased (27.8%, 40.0%, 14.3%) and p90 latency rose to 84.5 s, 83.6 s, and 14.6 s. frontend-proxy -> frontend also degraded (8.7% to 10.6% failing; p90 0.0147 s to 15 s), and frontend-proxy logs show 13 504 response_timeout lines after the incident versus 0 before. frontend_latency-90 rose from 0.0142 to 15, frontend_error from 0.09062 to 0.167, frontend-proxy_latency-90 from 0.01483 to 15, and frontend-proxy_error from 0.08683 to 0.2168. Workload and CPU readings for frontend, frontend-proxy, and product-catalog fell rather than rose (frontend_workload 2.142 to 1.46; frontend-proxy_workload 1.118 to 0.7548; product-catalog_workload 1.064 to 0.678; frontend_cpu 0.006188 to 0.004543), so the evidence does not indicate CPU saturation or increased traffic as the cause. Other calls remained healthy, including frontend -> cart, frontend -> checkout, frontend -> ad, checkout -> payment, checkout -> email, and cart -> flagd. No memory readings were available for frontend-proxy. The monitoring evidence points to product-catalog as the likely source of the frontend latency and errors, with frontend-proxy timeouts as a downstream symptom.", "confidence": 0.8}
```

**security agent** at 03:11:39: 1.98 s, 1242 tokens in (1024 cached), 253 out, $0.00019, status 200, stop

```json
{"finding": "Nothing in the evidence points to an authentication, permission, or credential problem. The failing path is frontend -> product-catalog (0.0% failing before, 20.6% after; 90% latency 0.00731 s before, 41.3 s after), with frontend-proxy returning 504 UT response_timeout (13 similar lines after 1777721804) and frontend-proxy latency rising from 0.01483 s to 15 s. All other examined calls show 0.0% failing after the incident, including frontend -> cart, frontend -> checkout, checkout -> payment, frontend -> ad, cart -> flagd, and checkout -> email. There are no authentication failures, permission denials, credential errors, or 401/403 responses in the logs, and no evidence of credential or token issues in any service. The frontend and frontend-proxy error increases (frontend_error 0.09062 to 0.167; frontend-proxy_error 0.08683 to 0.2168) are consistent with upstream timeouts on the product-catalog path rather than access-control failures.", "confidence": 0.8}
```

**topology agent** at 03:11:39: 2.06 s, 1301 tokens in (1152 cached), 451 out, $0.00030, status 200, stop

```json
{"finding": "Dependency topology from the evidence: frontend-proxy -> frontend -> {ad, cart, checkout, product-catalog}; cart -> flagd; checkout -> {email, payment}. The only call with a large degradation is frontend -> product-catalog: 0.0% failing before vs 20.6% after, p90 0.00731 s before vs 41.3 s after. This propagates upstream: frontend-proxy -> frontend failing 8.7% before vs 10.6% after with p90 0.0147 s before vs 15 s after, and frontend_latency-90 mean 0.0142 before vs 15 after; frontend_error 0.09062 before vs 0.167 after. Other frontend fan-out calls are unchanged: frontend -> cart 0.0% failing both, p90 0.00176 s vs 0.00194 s; frontend -> checkout 0.0% failing both, p90 0.0232 s vs 0.021 s; frontend -> ad 0.0% failing both, p90 0.0019 s vs 0.00188 s. Downstream of checkout, checkout -> payment and checkout -> email show 0.0% failing both with small latency changes (0.00184 s vs 0.00216 s; 0.0043 s vs 0.00518 s), and cart -> flagd is unchanged (0.00073 s vs 0.000776 s). A frontend-proxy log shows a 504 upstream timeout on GET /api/products/9SIQT8TOJO with response_time at 14997 and 13 similar lines after vs 0 before. So the topology points to product-catalog, reached via frontend -> product-catalog, as the locus of the failing/slow dependency; the frontend and frontend-proxy symptoms are consistent with downstream propagation rather than a local fault. No evidence in the links implicates ad, cart, checkout, email, payment, or flagd.", "confidence": 0.85}
```

**main agent** at 03:11:41: 2.16 s, 2229 tokens in (128 cached), 385 out, $0.00055, status 200, stop

```json
{
  "title": "Product-catalog slowdown causes frontend timeouts and errors",
  "summary": "A fault in product-catalog made frontend->product-catalog calls slow and unreliable, causing frontend pages to load slowly or fail. The frontend-proxy returned 504 upstream timeouts to users, while other frontend dependencies remained healthy.",
  "cause": "The root cause is in product-catalog. Monitoring and topology evidence show frontend -> product-catalog failures rose from 0.0% to 20.6% and p90 latency rose from 0.00731 s to 41.3 s, while all other examined calls remained at 0.0% failing. This propagated to frontend (frontend_error 0.09062 to 0.167; frontend_latency-90 0.0142 to 15) and frontend-proxy (frontend-proxy_error 0.08683 to 0.2168; frontend-proxy_latency-90 0.01483 s to 15 s; 13 response_timeout log lines after 1777721804 versus 0 before). The workload and CPU readings for product-catalog and frontend fell rather than rose, so CPU saturation or increased traffic is not indicated. No authentication or credential issues were found. The evidence supports a request-level delay or code-level slowness in product-catalog rather than a service crash.",
  "root_causes": [
    {
      "service": "product-catalog",
      "fault_type": "request_delay"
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

**security agent** at 03:11:46: 1.57 s, 1242 tokens in (1024 cached), 133 out, $0.00012, status 200, stop

```json
{"finding": "No evidence in the provided data points to an authentication, permissions, or credentials problem. The failing call is frontend -> product-catalog (0.0% failing before, 20.6% after; 90% latency 0.00731 s before, 41.3 s after), and the frontend-proxy logs show 504 UT response_timeout entries (13 after vs 0 before), which indicate upstream timeouts rather than authentication or authorization failures. No 401/403 responses, credential errors, token failures, or permission denials are shown in any log or metric.","confidence": 0.8}
```

**deployments agent** at 03:11:46: 1.8 s, 1248 tokens in (1024 cached), 299 out, $0.00022, status 200, stop

```json
{"finding": "No service restarts, readiness failures, or missing readings are evident in the provided evidence except that service frontend-proxy has no CPU or memory readings before 1777721804, which is a missing-reading signal for that service. The symptom is concentrated on the frontend -> product-catalog call (0.0% failing before, 20.6% after; 90% within 0.00731 s before vs 41.3 s after), with frontend-proxy logging 13 similar 504 response_timeout lines after 1777721804 (0 before), e.g. at 1777721814. frontend-proxy latency-90 rose from mean 0.01483 to 15, frontend latency-90 from 0.0142 to 15, frontend_error from 0.09062 to 0.167, frontend-proxy_error from 0.08683 to 0.2168, while frontend_workload fell from 2.142 to 1.46 and frontend-proxy_workload from 1.118 to 0.7548. Calls frontend -> cart, frontend -> checkout, frontend -> ad, checkout -> payment, checkout -> email, and cart -> flagd show no failure or latency change. product-catalog_workload fell from 1.064 to 0.678.", "confidence": 0.6}
```

**topology agent** at 03:11:46: 1.92 s, 1301 tokens in (1152 cached), 331 out, $0.00022, status 200, stop

```json
{"finding": "Topology shows frontend-proxy -> frontend -> product-catalog as the affected path. The only call with a sharp degradation is frontend -> product-catalog: 0.0% failing before vs 20.6% after, and 90% latency 0.00731 s before vs 41.3 s after; product-catalog_workload also dropped from mean 1.064 to 0.678. frontend-proxy -> frontend degraded secondarily (8.7% -> 10.6% failing, 0.0147 s -> 15 s), consistent with downstream impact through frontend. All other observed calls were unchanged: frontend -> cart (0.0% failing, 0.00176 s -> 0.00194 s), frontend -> checkout (0.0% failing, 0.0232 s -> 0.021 s), frontend -> ad (0.0% failing, 0.0019 s -> 0.00188 s), checkout -> payment (0.0% failing), checkout -> email (0.0% failing), cart -> flagd (0.0% failing). A frontend-proxy log at 1777721814 shows a 504 upstream timeout to frontend with response_time=14997 ms (13 similar lines after, 0 before), matching the frontend latency jump. Topology evidence therefore points to product-catalog as the dependency whose call from frontend changed, with frontend and frontend-proxy showing propagated symptoms.", "confidence": 0.85}
```

**logs agent** at 03:11:46: 2.02 s, 1247 tokens in (1024 cached), 220 out, $0.00017, status 200, stop

```json
{"type":"json_object","finding":"Log evidence points to frontend-proxy reporting upstream timeouts on product requests: the log line from frontend-proxy at 2026-05-02T11:36:54.061Z shows \"GET /api/products/9SIQT8TOJO HTTP/1.1\" returning 504 UT response_timeout with response_time 14997 (ms), and similar lines increased from 0 before to 13 after 1777721804. This matches the observed call degradation on frontend -> product-catalog (0.0% failing before, 20.6% after; 90th percentile 0.00731 s before, 41.3 s after) and the frontend-proxy 504s, indicating slow/failing product-catalog responses propagating through frontend-proxy to users. Other calls shown (frontend -> cart, checkout, ad, checkout -> payment/email, cart -> flagd) stayed at 0.0% failing with latency essentially unchanged.","confidence":0.85}
```

**monitoring agent** at 03:11:46: 2.28 s, 1248 tokens in (1024 cached), 337 out, $0.00024, status 200, stop

```json
{"finding": "The evidence points to product-catalog as the likely source of the frontend slowdown. The call frontend -> product-catalog went from 0.0% failing before to 20.6% failing after, with p90 latency rising from 0.00731 s to 41.3 s. This aligns with the user-facing symptoms: frontend latency p90 rose from 0.0142 s to 15 s, frontend error from 0.09062 to 0.167, and frontend-proxy latency p90 from 0.01483 s to 15 s with errors from 0.08683 to 0.2168. A frontend-proxy log at 1777721814 shows a 504 UT response_timeout for GET /api/products/9SIQT8TOJO with response_time 14997, and 13 similar lines after versus 0 before. Other upstream calls from frontend (cart, checkout, ad) remained at 0.0% failing with stable latency, and checkout -> payment, checkout -> email, and cart -> flagd also show no failures. product-catalog_workload dropped from 1.064 to 0.678, and frontend_workload from 2.142 to 1.46, consistent with requests backing up or failing. No CPU or memory readings are available for frontend-proxy before 1777721804, and frontend_cpu actually decreased from 0.006188 to 0.004543, so there is no CPU saturation signal in the reported metrics.", "confidence": 0.82}
```

**main agent** at 03:11:48: 1.99 s, 1961 tokens in (128 cached), 303 out, $0.00046, status 200, stop

```json
{
  "title": "product-catalog slowdown causing frontend timeouts",
  "summary": "The product-catalog service became slow, causing frontend calls to product-catalog to fail and take tens of seconds. This propagated through frontend to frontend-proxy, which returned 504 upstream timeouts to users.",
  "cause": "The root cause is a slowdown in product-catalog. The call frontend -> product-catalog went from 0.0% failing before to 20.6% failing after, with p90 latency rising from 0.00731 s to 41.3 s. product-catalog_workload dropped from 1.064 to 0.678, and frontend-proxy logged 13 504 response_timeout lines after 1777721804 (0 before), e.g. at 1777721814 with response_time 14997 ms for GET /api/products/9SIQT8TOJO. Other upstream calls (cart, checkout, ad, payment, email, flagd) remained healthy.",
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

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Users experienced slow or failing frontend requests starting at 1777721804 | it makes no statement the records cover |
| not_enough_evidence | The frontend's calls to product-catalog became slow and failed | frontend -> product-catalog: share went from 0 to 20.6; not checked: slow |
| not_enough_evidence | The frontend's slow and failing calls to product-catalog caused frontend-proxy to return 504 timeouts | it makes no statement the records cover |
| not_enough_evidence | Other frontend dependencies were unaffected | it makes no statement the records cover |
| not_enough_evidence | The root cause is a slowdown in product-catalog | it makes no statement the records cover |
| supported | The call [frontend -> product-catalog] went from 0.0% failing before to 20.6% failing after | frontend -> product-catalog: share went from 0 to 20.6 |
| supported | The p90 latency of the call [frontend -> product-catalog] rose from 0.00731 s to 41.3 s | frontend -> product-catalog: time went from 0.00731 to 41.3 |
| supported | product-catalog_workload fell from 1.064 to 0.678 | product-catalog workload went from 1.064 to 0.678 |
| not_enough_evidence | Frontend-proxy logged 504 response_timeout errors on GET /api/products/ paths, with 13 after versus 0 before | it is about something the records do not cover |
| not_enough_evidence | The frontend-proxy 504 response_timeout errors had a response_time of 14997 ms | it states no change or value to check |
| not_enough_evidence | Other calls from frontend to cart, checkout, and ad remained at 0.0% failing with unchanged latency | frontend -> cart: share went from 0 to 0; not checked: other checkout ad unchanged |
| not_enough_evidence | No CPU or memory saturation was observed | no cpu measurement for one named service |
| not_enough_evidence | Frontend CPU was low, changing from 0.006188 to 0.004543 | frontend cpu went from 0.006188 to 0.004543; not checked: low |
| not_enough_evidence | The fault type is code_slow because the service's own code was slow, not due to resource stress or network issues | it makes no statement the records cover |
