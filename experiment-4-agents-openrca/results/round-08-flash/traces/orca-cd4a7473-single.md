# orca-cd4a7473, single

- System: ts
- True cause: ts-preserve-service (request_altered), ts-security-service (request_altered)
- Cost: $0.0023 for 6 calls, 18.4 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | ts-preserve-service (code_error) | yes | no |
| 2 | ts-preserve-service (code_error) | yes | no |
| 3 | ts-preserve-service (code_error) | yes | no |

## What users noticed

Users report slow or failing requests on ts-ui-dashboard. Page 1: 0.0% failing before, 80.2% after; 90% finished within 0.584 s before, 4.37 s after. Page 2: 5 requests before, none after. Page 3: 5 requests before, none after

## Evidence shown (40 lines)

```text
call [ts-ui-dashboard -> ts-preserve-service] 0.0% failing before, 80.2% after; 90% finished within 0.584 s before, 4.37 s after
metric ts-preserve-service_latency-90: mean 0.5821 in the 4min before 1757180556, 0.01701 in the 4min after
metric ts-preserve-service_error: mean 0 in the 4min before 1757180556, 1 in the 4min after
metric ts-preserve-service_cpu: mean 0.09363 in the 4min before 1757180556, 0.4472 in the 4min after
log [ts-preserve-service] SEVERE Servlet.service() for servlet [dispatcherServlet] in context with path [] threw exception [Request processing failed; nested exception is org.springframework.web.client.HttpClientErrorException$NotFound: 404 Not Found: [{"timestamp":"2025-09-06T17:42:39.347+00:00","status":404,"error":"Not Found","m (similar lines: 0 before, 1603 after) (at 1757180559)
call [ts-ui-dashboard -> ts-inside-payment-service] 38 requests before, none after
metric ts-inside-payment-service_cpu: mean 0.03601 in the 4min before 1757180556, 0.006374 in the 4min after
call [ts-cancel-service -> ts-inside-payment-service] 5 requests before, none after
call [ts-ui-dashboard -> ts-cancel-service] 10 requests before, none after
metric ts-cancel-service_cpu: mean 0.007041 in the 4min before 1757180556, 0.006308 in the 4min after
call [ts-preserve-service -> ts-security-service] 0.0% failing before, 100.0% after; 90% finished within 0.0673 s before, 0.00859 s after
metric ts-security-service_latency-90: mean 0.06211 in the 4min before 1757180556, 0.004235 in the 4min after
metric ts-security-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-security-service_cpu: mean 0.08053 in the 4min before 1757180556, 0.1468 in the 4min after
call [ts-preserve-service -> ts-basic-service] 133 requests before, none after
metric ts-basic-service_latency-90: mean 0.04965 in the 4min before 1757180556, 0.06903 in the 4min after
metric ts-basic-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-basic-service_cpu: mean 0.2399 in the 4min before 1757180556, 0.07717 in the 4min after
call [ts-travel-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0695 s before, 0.0686 s after
call [ts-preserve-service -> ts-user-service] 39 requests before, none after
metric ts-user-service_latency-90: mean 0.005277 in the 4min before 1757180556, 0.005393 in the 4min after
metric ts-user-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-user-service_cpu: mean 0.06371 in the 4min before 1757180556, 0.05834 in the 4min after
call [ts-ui-dashboard -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.00788 s before, 0.0088 s after
metric ts-ui-dashboard_latency-90: mean 0.09959 in the 4min before 1757180556, 0.7908 in the 4min after
call [ts-preserve-service -> ts-travel-service] 133 requests before, none after
metric ts-travel-service_latency-90: mean 0.2171 in the 4min before 1757180556, 0.1848 in the 4min after
metric ts-travel-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-travel-service_cpu: mean 0.2956 in the 4min before 1757180556, 0.03933 in the 4min after
call [ts-route-plan-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.179 s before, 0.172 s after
call [ts-preserve-service -> ts-contacts-service] 133 requests before, none after
metric ts-contacts-service_latency-90: mean 0.008131 in the 4min before 1757180556, 0.006523 in the 4min after
metric ts-contacts-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-contacts-service_cpu: mean 0.06278 in the 4min before 1757180556, 0.00882 in the 4min after
call [ts-ui-dashboard -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.00996 s before, 0.00993 s after
call [ts-security-service -> ts-order-other-service] 133 requests before, none after
metric ts-order-other-service_latency-90: mean 0.005396 in the 4min before 1757180556, 0.005302 in the 4min after
metric ts-order-other-service_error: mean 0 in the 4min before 1757180556, 0 in the 4min after
metric ts-order-other-service_cpu: mean 0.07873 in the 4min before 1757180556, 0.02412 in the 4min after
call [ts-seat-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00848 s before, 0.0108 s after
```

## Try 1

**single LLM** at 03:41:14: 1.86 s, 2375 tokens in (0 cached), 287 out, $0.00053, status 200, stop

```json
{
  "title": "ts-preserve-service 404 code error cascading to ts-ui-dashboard",
  "summary": "ts-preserve-service began returning 404 NotFound errors and high latency, with CPU increasing. Its calls to ts-security-service failed 100%, and callers such as ts-ui-dashboard saw 80.2% failing requests and much slower responses.",
  "cause": "ts-preserve-service had a code_error: after 1757180556, its metric error mean rose from 0 to 1, latency-90 jumped from 0.5821 to 4.37 s in the dashboard call, and it logged 1603 SEVERE 404 NotFound dispatcherServlet exceptions (0 before). Its CPU rose from 0.09363 to 0.4472. Calls from ts-preserve-service to ts-security-service went from 0.0% to 100.0% failing, while ts-security-service itself had error mean 0 and normal latency, indicating the fault originated in ts-preserve-service rather than the downstream service.",
  "root_causes": [
    {
      "service": "ts-preserve-service",
      "fault_type": "code_error"
    }
  ],
  "propagation": [
    {
      "from": "ts-preserve-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Try 2

**single LLM** at 03:41:18: 1.93 s, 2375 tokens in (2176 cached), 351 out, $0.00025, status 200, stop

```json
{
  "title": "ts-preserve-service returned 404s for downstream calls",
  "summary": "ts-preserve-service began failing nearly all calls after 1757180556 with 80.2% failures and 4.37 s p90 latency, while its downstream services had normal own metrics. Its logs show 1603 '404 Not Found' dispatcherServlet exceptions. This propagated to ts-ui-dashboard, whose latency rose from 0.09959 s to 0.7908 s.",
  "cause": "ts-preserve-service was the root cause. Its calls to ts-security-service failed 100.0% after 1757180556 versus 0.0% before, while ts-security-service itself had 0 errors and low 0.004235 s p90 latency. ts-preserve-service logged 1603 SEVERE 404 Not Found exceptions after the incident time versus 0 before. Its CPU rose from 0.09363 to 0.4472, and many of its downstream calls stopped entirely: ts-basic-service 133 requests before and none after, ts-travel-service 133 before and none after, ts-contacts-service 133 before and none after, and ts-user-service 39 before and none after. The fault type is code_error because ts-preserve-service's own request handling threw errors or returned wrong statuses.",
  "root_causes": [
    {
      "service": "ts-preserve-service",
      "fault_type": "code_error"
    }
  ],
  "propagation": [
    {
      "from": "ts-preserve-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Try 3

**single LLM** at 03:41:22: 1.9 s, 2375 tokens in (2176 cached), 351 out, $0.00025, status 200, stop

```json
{
  "title": "ts-preserve-service 404 fault overwhelms dashboard",
  "summary": "ts-preserve-service began throwing 404 errors on all calls to ts-security-service around 1757180556, causing 100% failures for that dependency and 80.2% failing requests at ts-ui-dashboard with latency increasing from 0.584 s to 4.37 s. Other dependencies of ts-preserve-service had no requests after the onset, indicating the call path was halted at the failing security call.",
  "cause": "ts-preserve-service had a code_error: its own log shows SEVERE dispatcherServlet exceptions with HttpClientErrorException$NotFound 404 Not Found (1603 similar lines after, 0 before), and its error metric rose from 0 to 1 while latency-90 dropped from 0.5821 to 0.01701 because calls failed fast. Its calls to ts-security-service went from 0.0% failing before to 100.0% after, while ts-security-service own error metric stayed 0, showing the fault is in ts-preserve-service's handling or request to security rather than ts-security-service itself. Calls from ts-preserve-service to ts-basic-service, ts-travel-service, ts-contacts-service, and ts-user-service all dropped to zero after onset, consistent with the failure occurring before those calls.",
  "root_causes": [
    {
      "service": "ts-preserve-service",
      "fault_type": "code_error"
    }
  ],
  "propagation": [
    {
      "from": "ts-preserve-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | ts-preserve-service began returning 404 NotFound errors and high latency, with CPU increasing | it is unclear which metric the numbers describe |
| supported | ts-preserve-service's calls to ts-security-service failed 100% | ts-preserve-service -> ts-security-service: share went from 0 to 100 |
| not_enough_evidence | Callers such as ts-ui-dashboard saw 80.2% failing requests and much slower responses | it makes no statement the records cover |
| not_enough_evidence | ts-preserve-service had a code_error | it states no change or value to check |
| not_enough_evidence | After 1757180556, ts-preserve-service's metric error mean rose from 0 to 1 | ts-preserve-service error went from 0 to 1; not checked: s |
| not_enough_evidence | After 1757180556, latency-90 in the dashboard call jumped from 0.5821 to 4.37 s | ts-assurance-service latency-90 went from 0.01214 to 0.005891: the direction is opposite, the values differ; not checked: dashboard call |
| not_enough_evidence | ts-preserve-service logged 1603 SEVERE 404 NotFound dispatcherServlet exceptions, compared to 0 before | it makes no statement the records cover |
| not_enough_evidence | ts-preserve-service's CPU rose from 0.09363 to 0.4472 | ts-preserve-service cpu went from 0.09363 to 0.4472; not checked: s |
| supported | Calls from ts-preserve-service to ts-security-service went from 0.0% to 100.0% failing | ts-preserve-service -> ts-security-service: share went from 0 to 100 |
| not_enough_evidence | ts-security-service itself had error mean 0 and normal latency | it is unclear which metric the numbers describe |
| not_enough_evidence | The fault originated in ts-preserve-service rather than the downstream service | it makes no statement the records cover |
