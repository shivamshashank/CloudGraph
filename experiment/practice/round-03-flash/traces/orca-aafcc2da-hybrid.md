# orca-aafcc2da, hybrid

- System: otel-demo
- True cause: payment (service_down)
- Cost: $0.0062 for 21 calls, 25.0 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | payment (code_error) | yes | no |
| 2 | payment (service_down) | yes | yes |
| 3 | payment (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.0211 s before, 0.015 s after

## Evidence shown (20 lines)

```text
call [frontend -> checkout] 0.0% failing before, 100.0% after; 90% finished within 0.019 s before, 0.014 s after
call [checkout -> payment] 0.0% failing before, 100.0% after; 90% finished within 0.00137 s before, 3.39e-05 s after
call [frontend-proxy -> frontend] 8.2% failing before, 12.2% after; 90% finished within 0.0142 s before, 0.00583 s after
metric frontend_error: mean 0.08463 in the 5min before 1777780461, 0.1376 in the 5min after
metric frontend-proxy_latency-90: mean 0.01501 in the 5min before 1777780461, 0.01033 in the 5min after
metric frontend_latency-90: mean 0.01371 in the 5min before 1777780461, 0.01024 in the 5min after
call [frontend -> product-catalog] 0.0% failing before, 0.0% after; 90% finished within 0.00632 s before, 0.007 s after
call [checkout -> shipping] 0.0% failing before, 0.0% after; 90% finished within 0.0032 s before, 0.00325 s after
metric frontend-proxy_error: mean 0.07983 in the 5min before 1777780461, 0.1284 in the 5min after
call [frontend -> ad] 0.0% failing before, 0.0% after; 90% finished within 0.00159 s before, 0.00152 s after
metric fraud-detection_workload: mean 0.1067 in the 5min before 1777780461, 0 in the 5min after
metric product-catalog_latency-90: mean 0.001843 in the 5min before 1777780461, 0.006003 in the 5min after
metric shipping_latency-50: mean 4.078e-05 in the 5min before 1777780461, 0.001556 in the 5min after
metric checkout_latency-90: mean 0.02395 in the 5min before 1777780461, 0.01317 in the 5min after
metric frontend_workload: mean 1.497 in the 5min before 1777780461, 1.358 in the 5min after
metric flagd_workload: mean 0.3033 in the 5min before 1777780461, 0.1535 in the 5min after
call [frontend -> cart] 0.0% failing before, 0.0% after; 90% finished within 0.00179 s before, 0.00159 s after
call [cart -> flagd] 0.0% failing before, 0.0% after; 90% finished within 0.00078 s before, 0.00101 s after
metric checkout_error: mean 0 in the 5min before 1777780461, 1 in the 5min after
metric checkout_latency-50: mean 0.01674 in the 5min before 1777780461, 0.008483 in the 5min after
```

## Try 1

**deployments agent** at 03:11:29: 1.29 s, 1081 tokens in (768 cached), 158 out, $0.00014, status 200, stop

```json
{"finding": "Deployment-state evidence shows no service restarts, readiness failures, or missing readings in the supplied data. The evidence does show a sharp functional break at 1777780461: call [frontend -> checkout] went from 0.0% failing to 100.0% failing, and call [checkout -> payment] went from 0.0% failing to 100.0% failing, while checkout_error rose from 0 to 1 and checkout_latency-90 fell from 0.02395 to 0.01317. This points to checkout/payment becoming unavailable or immediately erroring, but the supplied state information contains no restart/readiness/missing-reading signal to explain it.", "confidence": 0.72}
```

**security agent** at 03:11:29: 1.37 s, 1075 tokens in (768 cached), 187 out, $0.00016, status 200, stop

```json
{"finding": "No access-control signal is present in the evidence. There are no authentication, permission, or credential metrics or logs, and no 401/403 or identity-related failures are reported. The observed failures are on call [checkout -> payment] (0.0% failing before, 100.0% after) and [frontend -> checkout] (0.0% failing before, 100.0% after), with checkout_error rising from mean 0 to 1 and checkout_latency-90 dropping from 0.02395 to 0.01317, which is consistent with fast-failing downstream calls rather than an auth/permission/credential problem. Note that payment-side internal errors are not visible here, so a credential issue inside payment cannot be fully excluded from this evidence alone, but nothing in the data points to access as the cause.", "confidence": 0.6}
```

**logs agent** at 03:11:29: 1.65 s, 1080 tokens in (768 cached), 274 out, $0.00021, status 200, stop

```json
{"finding": "No log lines were provided in the evidence, so log volume and content changes cannot be assessed. From the metrics and call evidence: call [frontend -> checkout] went from 0.0% failing before to 100.0% after, and call [checkout -> payment] went from 0.0% failing before to 100.0% after, while checkout_error rose from mean 0 in the 5min before 1777780461 to 1 in the 5min after. The payment call's 90th-percentile duration dropped from 0.00137 s to 3.39e-05 s, consistent with immediate failures rather than slow responses. Unrelated calls remained at 0.0% failing (frontend -> product-catalog, frontend -> ad, frontend -> cart, checkout -> shipping, cart -> flagd). frontend_error rose from 0.08463 to 0.1376 and frontend-proxy_error from 0.07983 to 0.1284. fraud-detection_workload fell from 0.1067 to 0, and flagd_workload fell from 0.3033 to 0.1535. The failing path localizes to checkout -> payment.", "confidence": 0.7}
```

**topology agent** at 03:11:29: 1.96 s, 1134 tokens in (768 cached), 286 out, $0.00023, status 200, stop

```json
{"finding": "The failing path is frontend -> checkout -> payment. frontend -> checkout went from 0.0% failing before to 100.0% after, and checkout -> payment went from 0.0% failing to 100.0% after. checkout_error rose from mean 0 to 1, and frontend_error rose from 0.08463 to 0.1376, with frontend-proxy_error rising from 0.07983 to 0.1284. Calls that did not change: frontend -> product-catalog (0.0% failing, 0.00632 s to 0.007 s), checkout -> shipping (0.0% failing, 0.0032 s to 0.00325 s), frontend -> ad (0.0% failing), frontend -> cart (0.0% failing), and cart -> flagd (0.0% failing). frontend-proxy -> frontend had pre-existing failures (8.2% before, 12.2% after). The evidence points to payment as the failing dependency of checkout, with checkout propagating the failure to frontend; latency on the failing calls dropped (checkout -> payment 0.00137 s to 3.39e-05 s), consistent with fast failures rather than slowness.", "confidence": 0.7}
```

**monitoring agent** at 03:11:29: 2.25 s, 1081 tokens in (768 cached), 444 out, $0.00032, status 200, stop

```json
{"finding": "Clear failure onset at 1777780461 along the checkout -> payment path: call [checkout -> payment] went from 0.0% failing to 100.0% failing, while its 90th-percentile latency collapsed from 0.00137 s to 3.39e-05 s (fast failures, consistent with immediate rejection rather than timeout). The same pattern appears one hop up: call [frontend -> checkout] went from 0.0% to 100.0% failing, with p90 0.019 s before vs 0.014 s after. checkout_error rose from mean 0 to 1 in the 5min after, while checkout_latency-90 fell from 0.02395 to 0.01317 and checkout_latency-50 from 0.01674 to 0.008483. frontend_error rose from 0.08463 to 0.1376 and frontend-proxy_error from 0.07983 to 0.1284; frontend-proxy -> frontend failures were already 8.2% before and 12.2% after, so that is not the new fault. Other frontend calls (product-catalog, ad, cart) and checkout -> shipping remained at 0.0% failing, so the failure is localized to payment, not a broad frontend or checkout outage. Related shifts: fraud-detection_workload dropped from 0.1067 to 0, flagd_workload from 0.3033 to 0.1535, product-catalog_latency-90 rose from 0.001843 to 0.006003, shipping_latency-50 rose from 4.078e-05 to 0.001556, and frontend_workload fell from 1.497 to 1.358 — these look like secondary effects of failed sessions rather than the origin. No CPU or memory evidence is present in the provided readings, so resource saturation cannot be assessed; the evidence points to payment as the cause.", "confidence": 0.82}
```

**main agent** at 03:11:32: 1.81 s, 1915 tokens in (0 cached), 353 out, $0.00050, status 200, stop

```json
{"title": "Payment failures break checkout and frontend requests", "summary": "Starting at 1777780461, requests on the checkout -> payment path began failing 100% of the time, and the failure propagated one hop up to frontend -> checkout. The payment calls failed immediately rather than timing out, and other checkout and frontend dependencies remained healthy, localizing the incident to payment.", "cause": "The payment service is the root cause. Call [checkout -> payment] went from 0.0% failing to 100.0% failing at 1777780461, while its p90 latency collapsed from 0.00137 s to 3.39e-05 s, indicating fast failures consistent with immediate rejection rather than timeout or network slowness. checkout_error rose from mean 0 to 1, and the failure propagated to call [frontend -> checkout], which also went from 0.0% failing to 100.0% failing; frontend_error rose from 0.08463 to 0.1376. Unrelated calls such as frontend -> product-catalog, frontend -> ad, frontend -> cart, and checkout -> shipping remained at 0.0% failing, so the fault is localized to payment rather than a broad frontend or checkout outage. The absence of restart, readiness, or resource evidence in the supplied data makes an internal payment code failure the best-supported fault type.", "root_causes": [{"service": "payment", "fault_type": "code_error"}], "propagation": [{"from": "payment", "to": "checkout"}, {"from": "checkout", "to": "frontend"}]}
```

## Try 2

**security agent** at 03:11:35: 1.63 s, 1075 tokens in (896 cached), 193 out, $0.00015, status 200, stop

```json
{"finding": "No evidence of an authentication, permissions, or credentials problem. The failing path is frontend -> checkout -> payment: both calls go from 0.0% failing to 100.0% failing after 1777780461, while checkout_error goes from 0 to 1 and checkout_latency-90 drops from 0.02395 to 0.01317 (fast failures). Calls to product-catalog, shipping, ad, and cart show 0.0% failing before and after. The only other elevated error signal is frontend-proxy_error (0.07983 to 0.1284) and frontend_error (0.08463 to 0.1376), which is consistent with propagating the downstream checkout/payment failure rather than with an auth or permission change. No access-control, token, or credential metrics or events are present in the evidence.", "confidence": 0.62}
```

**topology agent** at 03:11:35: 1.7 s, 1134 tokens in (896 cached), 274 out, $0.00020, status 200, stop

```json
{"finding": "The failing path is frontend -> checkout -> payment. call [frontend -> checkout] went from 0.0% failing to 100.0% failing, and call [checkout -> payment] went from 0.0% to 100.0% failing, with payment latency collapsing from 0.00137 s to 3.39e-05 s (consistent with immediate failure rather than slow execution). Upstream, frontend-proxy -> frontend also degraded (8.2% to 12.2% failing), and frontend_error rose from 0.08463 to 0.1376, while checkout_error went from 0 to 1. Other frontend calls (product-catalog, ad, cart), checkout -> shipping, and cart -> flagd stayed at 0.0% failing, so the topology points to checkout's dependency on payment as the failing edge. Note that checkout latency-90 decreased (0.02395 to 0.01317 s) and payment latency dropped sharply, indicating fast failures at the payment call. Also notable but likely unrelated: fraud-detection_workload dropped from 0.1067 to 0 and flagd_workload from 0.3033 to 0.1535.", "confidence": 0.85}
```

**deployments agent** at 03:11:35: 1.82 s, 1081 tokens in (896 cached), 311 out, $0.00022, status 200, stop

```json
{"finding": "Clear deployment-related failure at checkout -> payment: call [checkout -> payment] went from 0.0% failing before to 100.0% after, with latency-90 dropping from 0.00137 s to 3.39e-05 s, consistent with immediate errors rather than slow responses. This propagates to call [frontend -> checkout] (0.0% -> 100.0% failing) and frontend_error rising from mean 0.08463 to 0.1376 (frontend-proxy_error 0.07983 -> 0.1284). checkout_error went from mean 0 to 1 in the 5min after 1777780461. Other checkout dependencies are healthy: checkout -> shipping 0.0% failing and checkout -> shipping latency 0.0032 s -> 0.00325 s; frontend -> product-catalog, frontend -> ad, frontend -> cart, and cart -> flagd all remain 0.0% failing. Notably payment has no listed call or metric readings in the evidence, so its own state (restarts/readiness) is not directly observable here; the failure signature points to payment as the source. Secondary note: fraud-detection_workload dropped from 0.1067 to 0 and flagd_workload from 0.3033 to 0.1535, but these are not on the failing checkout path.", "confidence": 0.85}
```

**monitoring agent** at 03:11:35: 2.14 s, 1081 tokens in (896 cached), 458 out, $0.00031, status 200, stop

```json
{"finding": "The failure is concentrated on the checkout -> payment call: 0.0% failing before vs 100.0% after 1777780461, with p90 response time dropping from 0.00137 s to 3.39e-05 s (fast failures). checkout_error moves from mean 0 before to 1 after, while checkout_latency-90 falls from 0.02395 s to 0.01317 s and checkout_latency-50 from 0.01674 s to 0.008483 s, consistent with checkout aborting quickly on payment failure. frontend -> checkout also shows 0.0% to 100.0% failing, and frontend_error rises from 0.08463 to 0.1376 with frontend-proxy_error from 0.07983 to 0.1284; frontend-proxy -> frontend failure is 8.2% before vs 12.2% after, and latency-90 decreases (frontend-proxy 0.01501 to 0.01033, frontend 0.01371 to 0.01024). Other calls remain healthy: frontend -> product-catalog 0.0% to 0.0%, checkout -> shipping 0.0% to 0.0%, frontend -> ad 0.0% to 0.0%, frontend -> cart 0.0% to 0.0%, cart -> flagd 0.0% to 0.0%. Noted changes elsewhere: fraud-detection_workload drops from 0.1067 to 0, flagd_workload from 0.3033 to 0.1535, product-catalog_latency-90 rises from 0.001843 s to 0.006003 s, shipping_latency-50 from 4.078e-05 s to 0.001556 s, and frontend_workload from 1.497 to 1.358. No CPU or memory readings were provided. Evidence points to payment as the failing dependency causing checkout and frontend errors.", "confidence": 0.86}
```

**logs agent** at 03:11:35: 2.22 s, 1080 tokens in (896 cached), 255 out, $0.00018, status 200, stop

```json
{"finding": "No log lines were included in the evidence, so the logs themselves show nothing of note. The surrounding evidence points to checkout as the failing service: call [frontend -> checkout] went from 0.0% failing to 100.0% failing, and call [checkout -> payment] also went from 0.0% failing to 100.0% failing, with checkout_error rising from mean 0 to 1 in the 5min after 1777780461. Latency did not increase (checkout_latency-90 fell from 0.02395 to 0.01317; checkout_latency-50 from 0.01674 to 0.008483), consistent with fast failures rather than slowness. frontend_error (0.08463 to 0.1376) and frontend-proxy_error (0.07983 to 0.1284) rose modestly. A notable but likely unrelated change is fraud-detection_workload dropping from 0.1067 to 0. Calls to shipping, product-catalog, cart, ad, and cart -> flagd stayed at 0.0% failing.", "confidence": 0.6}
```

**main agent** at 03:11:38: 2.48 s, 2058 tokens in (0 cached), 472 out, $0.00059, status 200, stop

```json
{"title": "Payment failures break checkout and frontend", "summary": "Starting at 1777780461, checkout -> payment calls went from 0.0% failing to 100.0% failing, and the failures were immediate (p90 latency dropped from 0.00137 s to 3.39e-05 s). checkout_error rose from mean 0 to 1, and the failure propagated upstream: frontend -> checkout went from 0.0% to 100.0% failing, raising frontend_error (0.08463 to 0.1376) and frontend-proxy_error (0.07983 to 0.1284). All other checkout and frontend dependencies stayed healthy.", "cause": "Payment is the root cause. The edge checkout -> payment changed from 0.0% failing before to 100.0% after 1777780461, while its p90 response time collapsed from 0.00137 s to 3.39e-05 s, a signature of immediate refusal rather than slow execution. checkout_error moved from mean 0 to 1 and checkout_latency-90 fell (0.02395 s to 0.01317 s), consistent with checkout aborting quickly when payment rejected the call. Payment has no listed call or metric readings of its own, so its state is inferred from its failing inbound edge; the abrupt 100% failure and immediate rejection indicate the service stopped or was restarted. Other dependencies remained at 0.0% failing (checkout -> shipping, frontend -> product-catalog, frontend -> ad, frontend -> cart, cart -> flagd), ruling out a broader network or checkout-code fault. The fraud-detection_workload drop (0.1067 to 0) and flagd_workload drop (0.3033 to 0.1535) are off the failing path and likely unrelated.", "root_causes": [{"service": "payment", "fault_type": "service_down"}], "propagation": [{"from": "payment", "to": "checkout"}, {"from": "checkout", "to": "frontend"}, {"from": "frontend", "to": "frontend-proxy"}]}
```

## Try 3

**security agent** at 03:11:42: 1.52 s, 1075 tokens in (896 cached), 145 out, $0.00012, status 200, stop

```json
{"finding": "No access-related evidence of note: the provided metrics and call data contain no authentication, permission, or credential signals (no 401/403 errors, auth failures, or credential-related events). The failure chain is functional: call [frontend -> checkout] goes 0.0% to 100.0% failing and call [checkout -> payment] goes 0.0% to 100.0% failing, with checkout_error rising from 0 to 1, while calls to product-catalog, shipping, ad, cart, and cart -> flagd remain at 0.0% failing. Nothing in the access area explains the incident.", "confidence": 0.6}
```

**topology agent** at 03:11:42: 1.91 s, 1134 tokens in (896 cached), 260 out, $0.00019, status 200, stop

```json
{"finding": "The call graph shows frontend depends on checkout, which depends on payment and shipping; frontend also calls ad, cart, and product-catalog, and frontend-proxy calls frontend. The only calls that changed from 0.0% failing to 100.0% failing are frontend -> checkout and checkout -> payment. Both became faster rather than slower (checkout latency-90 dropped from 0.02395 s to 0.01317 s; checkout -> payment 90th percentile from 0.00137 s to 3.39e-05 s), consistent with requests failing immediately rather than timing out. Other frontend dependencies (product-catalog, ad, cart) and checkout's call to shipping show no failure change. checkout_error went from 0 to 1 after 1777780461, and frontend_error rose from 0.08463 to 0.1376. The frontend-proxy -> frontend call had pre-existing failures (8.2% to 12.2%), so it is not the new break. This localizes the new failure to the checkout -> payment dependency, with checkout as the affected caller and frontend as the user-facing symptom.", "confidence": 0.86}
```

**deployments agent** at 03:11:42: 2.37 s, 1081 tokens in (896 cached), 379 out, $0.00026, status 200, stop

```json
{"finding": "The evidence points to checkout -> payment as the failure locus: call [checkout -> payment] goes from 0.0% failing to 100.0% failing after 1777780461, while call [frontend -> checkout] also goes 0.0% to 100.0% failing and metric checkout_error moves from mean 0 to 1 in the 5min after. Payment-side calls are not shown as healthy; the only downstream calls with 0.0% failing after are checkout -> shipping (0.0%) and frontend -> product-catalog/ad/cart (0.0%), so payment is the first broken hop. Latency actually dropped (checkout -> payment p90 0.00137 s before vs 3.39e-05 s after; checkout_latency-90 0.02395 vs 0.01317), consistent with fast failures rather than saturation. Related observations: metric fraud-detection_workload drops from mean 0.1067 to 0 in the 5min after, and flagd_workload falls from 0.3033 to 0.1535, which may indicate a dependency/config or workload change around the same time. frontend_error (0.08463 -> 0.1376) and frontend-proxy_error (0.07983 -> 0.1284) rise modestly, but frontend-proxy -> frontend failure was already 8.2% before and is 12.2% after, so that hop is not the new break. No restart, readiness, or missing-reading evidence was provided in this data set, so I cannot confirm or rule out pod restarts or unready instances for payment, checkout, fraud-detection, or flagd.", "confidence": 0.72}
```

**logs agent** at 03:11:42: 2.38 s, 1080 tokens in (896 cached), 321 out, $0.00022, status 200, stop

```json
{"finding": "Log evidence shows a sharp failure onset at 1777780461 in the checkout/payment path: call [frontend -> checkout] went from 0.0% failing to 100.0% failing, and call [checkout -> payment] went from 0.0% failing to 100.0% failing. metric checkout_error rose from mean 0 before to mean 1 after, while payment-side latency collapsed (checkout -> payment 90th percentile 0.00137 s before vs 3.39e-05 s after), consistent with payment failing immediately rather than degrading. Other checkout dependencies were unaffected: checkout -> shipping and frontend -> product-catalog, frontend -> ad, frontend -> cart remained 0.0% failing. Related metrics: frontend_error 0.08463 -> 0.1376, frontend-proxy_error 0.07983 -> 0.1284, fraud-detection_workload 0.1067 -> 0. The failing frontend requests (Page 1: 0.0% before, 100.0% after) are consistent with checkout failures propagating to frontend. Note frontend-proxy -> frontend was already 8.2% failing before and only rose to 12.2% after, so that is a pre-existing condition, not the trigger. No log lines for payment itself are present in my area beyond the call metrics, so the immediate root cause inside payment is not directly shown.", "confidence": 0.82}
```

**monitoring agent** at 03:11:42: 2.55 s, 1081 tokens in (896 cached), 358 out, $0.00025, status 200, stop

```json
{"finding": "The clearest signal is a hard failure propagating from checkout to payment: call [checkout -> payment] went from 0.0% failing to 100.0% failing after 1777780461, while its p90 time dropped from 0.00137 s to 3.39e-05 s, indicating fast-fail rather than latency. This is consistent with checkout_error rising from mean 0 to 1 in the 5min after, and with [frontend -> checkout] going 0.0% to 100.0% failing. checkout_latency-90 and -50 actually fell (0.02395 to 0.01317 s; 0.01674 to 0.008483 s), again consistent with immediate rejection. No CPU/memory readings were provided. Other dependencies stayed healthy: [frontend -> product-catalog], [frontend -> ad], [frontend -> cart], [checkout -> shipping] and [cart -> flagd] all remained 0.0% failing. The frontend-proxy/frontend error increase (frontend_error 0.08463 to 0.1376; frontend-proxy_error 0.07983 to 0.1284) is a downstream symptom of the checkout failure, not an independent fault. Notably, metric fraud-detection_workload dropped from mean 0.1067 to 0 after the incident time and flagd_workload fell from 0.3033 to 0.1535, which may indicate reduced downstream traffic rather than the root cause. Overall the evidence points to payment as the failing dependency causing the checkout and frontend failures.", "confidence": 0.82}
```

**main agent** at 03:11:45: 1.66 s, 2030 tokens in (0 cached), 335 out, $0.00051, status 200, stop

```json
{
  "title": "Payment dependency failure causes checkout and frontend outages",
  "summary": "Starting at 1777780461, calls from checkout to payment began failing at 100.0%, causing checkout requests and the frontend's checkout path to fail immediately rather than slowly. The frontend's page request failures rose from 0.0% to 100.0% and frontend_error increased, propagating the impact to users.",
  "cause": "The checkout -> payment call changed from 0.0% failing to 100.0% failing after 1777780461, while its p90 latency dropped from 0.00137 s to 3.39e-05 s, indicating fast-fail rather than saturation. checkout_error rose from mean 0 to 1, and checkout_latency-90 and -50 fell (0.02395 to 0.01317 s; 0.01674 to 0.008483 s), confirming immediate rejection. Other dependencies stayed healthy: frontend -> product-catalog, frontend -> ad, frontend -> cart, checkout -> shipping, and cart -> flagd remained 0.0% failing. This localizes the fault to payment as the failing dependency.",
  "root_causes": [
    {
      "service": "payment",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "payment",
      "to": "checkout"
    },
    {
      "from": "checkout",
      "to": "frontend"
    }
  ]
}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| supported | Starting at 1777780461, requests on the checkout -> payment path began failing 100% of the time | checkout -> payment: share went from 0 to 100 |
| not_enough_evidence | The checkout -> payment failure propagated one hop up to frontend -> checkout | it names several calls |
| not_enough_evidence | Payment calls failed immediately rather than timing out | it makes no statement the records cover |
| not_enough_evidence | Other checkout and frontend dependencies remained healthy | it makes no statement the records cover |
| not_enough_evidence | The incident was localized to payment | it makes no statement the records cover |
| not_enough_evidence | The payment service is the root cause | it makes no statement the records cover |
| supported | Call [checkout -> payment] went from 0.0% failing to 100.0% failing at 1777780461 | checkout -> payment: share went from 0 to 100 |
| supported | The p90 latency of call [checkout -> payment] collapsed from 0.00137 s to 3.39e-05 s | checkout -> payment: time went from 0.00137 to 3.39e-05 |
| not_enough_evidence | The latency collapse indicates fast failures consistent with immediate rejection rather than timeout or network slowness | services differ and the claim does not say which |
| supported | checkout_error rose from mean 0 to 1 | checkout error went from 0 to 1 |
| not_enough_evidence | The failure propagated to call [frontend -> checkout] | frontend -> checkout: it states no change or value to check |
| supported | Call [frontend -> checkout] went from 0.0% failing to 100.0% failing | frontend -> checkout: share went from 0 to 100 |
| supported | frontend_error rose from 0.08463 to 0.1376 | frontend error went from 0.08463 to 0.1376 |
| not_enough_evidence | Unrelated calls such as frontend -> product-catalog, frontend -> ad, frontend -> cart, and checkout -> shipping remained at 0.0% failing | it names several calls |
| not_enough_evidence | The fault is localized to payment rather than a broad frontend or checkout outage | it makes no statement the records cover |
| not_enough_evidence | The supplied data contains no restart, readiness, or resource evidence | it makes no statement the records cover |
| not_enough_evidence | An internal payment code failure is the best-supported fault type | it makes no statement the records cover |
