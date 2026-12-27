# orca-9dae2228, single

- System: hs
- True cause: profile (service_down), search (network_cut)
- Cost: $0.0023 for 6 calls, 21.2 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | profile (service_down), rate (service_down) | yes | yes |
| 2 | profile (service_down) | yes | yes |
| 3 | profile (service_down) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 100.0% after; 90% finished within 0.0117 s before, 0.00121 s after. Page 2: 0.0% failing before, 100.0% after; 90% finished within 0.00126 s before, 0.00068 s after

## Evidence shown (40 lines)

```text
call [frontend -> search] 0.0% failing before, 100.0% after; 90% finished within 0.00784 s before, 0.00104 s after
metric search_latency-90: mean 0.007424 in the 5min before 1777701124, 0.0007107 in the 5min after
metric search_error: mean 0 in the 5min before 1777701124, 1 in the 5min after
log [search] ERROR Failed to get rates from rate service (similar lines: 0 before, 1442 after) (at 1777701129)
call [frontend -> profile] 0.0% failing before, 100.0% after; 90% finished within 0.000615 s before, 1.98e-05 s after
call [search -> rate] 0.0% failing before, 100.0% after; 90% finished within 0.00685 s before, 1.99e-05 s after
metric frontend_error: mean 0 in the 5min before 1777701124, 0.8006 in the 5min after
log [frontend] ERROR Get profiles failed (similar lines: 1 before, 862 after) (at 1777701129)
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00406 s before, 0.00396 s after
metric reservation_latency-90: mean 0.003948 in the 5min before 1777701124, 0.003643 in the 5min after
metric reservation_error: mean 0 in the 5min before 1777701124, 0 in the 5min after
metric frontend_latency-90: mean 0.01032 in the 5min before 1777701124, 0.001558 in the 5min after
log [frontend] ERROR Search service failed (similar lines: 0 before, 1443 after) (at 1777701129)
metric profile_workload: mean 5.77 in the 5min before 1777701124, 0 in the 5min after
metric reservation_workload: mean 3.97 in the 5min before 1777701124, 0.02688 in the 5min after
metric frontend_latency-50: mean 0.001623 in the 5min before 1777701124, 0.0009393 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000492 s before, 0.000509 s after
metric rate_workload: mean 2.85 in the 5min before 1777701124, 0 in the 5min after
metric frontend_workload: mean 6.097 in the 5min before 1777701124, 7.534 in the 5min after
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.00114 s before, 0.00117 s after
metric search_latency-50: mean 0.00169 in the 5min before 1777701124, 0.0005963 in the 5min after
metric frontend_cpu: mean 0.01121 in the 5min before 1777701124, 0.009233 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000473 s before, 0.000483 s after
metric geo_workload: mean 2.85 in the 5min before 1777701124, 3.505 in the 5min after
call [search -> geo] 0.0% failing before, 0.0% after; 90% finished within 0.000528 s before, 0.000546 s after
metric search_workload: mean 3.634 in the 5min before 1777701124, 3.152 in the 5min after
service profile: no CPU or memory readings after 1777701124
metric user_workload: mean 1.387 in the 5min before 1777701124, 1.344 in the 5min after
log [frontend] INFO Processing recommendation request: lat=38, lon=-122.163, require_type=dis (similar lines: 0 before, 2 after) (at 1777701159)
metric attractions_workload: mean 1.3 in the 5min before 1777701124, 1.384 in the 5min after
metric frontend_mem: mean 3.626e+07 in the 5min before 1777701124, 3.691e+07 in the 5min after
metric user_latency-90: mean 0.000124 in the 5min before 1777701124, 0.0001253 in the 5min after
metric user_latency-50: mean 0.0001044 in the 5min before 1777701124, 0.0001072 in the 5min after
metric reservation_latency-50: mean 0.0008841 in the 5min before 1777701124, 0.00139 in the 5min after
metric rate_cpu: mean 0.006443 in the 5min before 1777701124, 0.001157 in the 5min after
metric memcached-profile-1_cpu: mean 0.0003909 in the 5min before 1777701124, 0.000104 in the 5min after
metric memcached-rate-1_cpu: mean 0.0003418 in the 5min before 1777701124, 0.0001039 in the 5min after
metric reservation_cpu: mean 0.01021 in the 5min before 1777701124, 0.0009574 in the 5min after
metric search_cpu: mean 0.006667 in the 5min before 1777701124, 0.005159 in the 5min after
metric recommendation_workload: mean 2.237 in the 5min before 1777701124, 2.224 in the 5min after
```

## Try 1

**single LLM** at 03:24:45: 3.92 s, 2164 tokens in (0 cached), 472 out, $0.00061, status 200, stop

```json
{
  "title": "Profile service outage breaks frontend profile and search requests",
  "summary": "The profile service stopped producing CPU/memory readings and its workload dropped to zero at the incident start, with frontend profile calls failing 100% and logging 'Get profiles failed'. Search also failed to get rates from the rate service and frontend logged 'Search service failed', so frontend requests to profile and search failed while other frontend calls stayed healthy.",
  "cause": "The profile service went down at about 1777701124: 'service profile: no CPU or memory readings after 1777701124', 'metric profile_workload: mean 5.77 in the 5min before 1777701124, 0 in the 5min after', and 'call [frontend -> profile] 0.0% failing before, 100.0% after' with frontend logging 'Get profiles failed' (1 before, 862 after). Search's own metrics stayed low-latency but it logged 'Failed to get rates from rate service' (0 before, 1442 after) and 'call [search -> rate] 0.0% failing before, 100.0% after'; rate_workload also fell from 2.85 to 0 and rate_cpu from 0.006443 to 0.001157, consistent with rate being unreachable or down as well. Frontend then logged 'Search service failed' (0 before, 1443 after), and frontend_error rose from 0 to 0.8006 while frontend_latency-90 fell from 0.01032 to 0.001558 because failing calls returned quickly.",
  "root_causes": [
    {
      "service": "profile",
      "fault_type": "service_down"
    },
    {
      "service": "rate",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "profile",
      "to": "frontend"
    },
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

**single LLM** at 03:24:51: 1.7 s, 2164 tokens in (1920 cached), 215 out, $0.00017, status 200, stop

```json
{
  "title": "Profile service down causes frontend failures",
  "summary": "The profile service stopped responding at the incident start, causing frontend requests to profile to fail. This propagated to frontend as 100% failing requests and user-visible errors.",
  "cause": "The profile service went down, evidenced by profile_workload dropping from mean 5.77 to 0 and no CPU or memory readings after 1777701124. The frontend call to profile had 0.0% failing before and 100.0% after, with frontend logging 'Get profiles failed' (862 lines after). Other dependencies (search, geo, reservation, user, attractions, recommendation) remained healthy, so the fault is isolated to profile.",
  "root_causes": [
    {
      "service": "profile",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "profile",
      "to": "frontend"
    }
  ]
}
```

## Try 3

**single LLM** at 03:24:55: 2.44 s, 2164 tokens in (1920 cached), 358 out, $0.00026, status 200, stop

```json
{
  "title": "Profile service down breaks frontend search and profile requests",
  "summary": "The profile service stopped responding at 1777701124, with its workload dropping to zero and CPU/memory telemetry disappearing. Frontend calls to profile and search began failing 100%, and search logged 1442 errors failing to get rates from the rate service. Frontend users experienced 100% failing requests on page 1 and page 2.",
  "cause": "The profile service appears to have stopped or crashed: metric profile_workload mean 5.77 in the 5min before 1777701124, 0 in the 5min after, and 'service profile: no CPU or memory readings after 1777701124'. Frontend's calls to profile went from 0.0% failing to 100.0% failing, and frontend logged 862 'Get profiles failed' errors after the incident versus 1 before. Search also failed after that point, logging 1442 'Failed to get rates from rate service' errors and showing search_error mean 0 before, 1 after, while its own workload remained roughly normal (3.634 before, 3.152 after), indicating the fault originated upstream of search's own capacity.",
  "root_causes": [
    {
      "service": "profile",
      "fault_type": "service_down"
    }
  ],
  "propagation": [
    {
      "from": "profile",
      "to": "frontend"
    },
    {
      "from": "frontend",
      "to": "search"
    },
    {
      "from": "search",
      "to": "rate"
    }
  ]
}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | The profile service stopped producing CPU/memory readings at the incident start | it states no change or value to check |
| not_enough_evidence | The profile service workload dropped to zero at the incident start | profile workload went from 5.77 to 0; not checked: start |
| not_enough_evidence | Frontend profile calls failed 100% at the incident start | it is unclear what it says about the call |
| supported | Frontend logged 'Get profiles failed' at the incident start | quotes a recorded log line |
| not_enough_evidence | Search failed to get rates from the rate service | it makes no statement the records cover |
| supported | Frontend logged 'Search service failed' | quotes a recorded log line |
| not_enough_evidence | Frontend requests to profile and search failed while other frontend calls stayed healthy | frontend -> profile: share went from 0 to 100; not checked: search other frontend healthy |
| not_enough_evidence | The profile service went down at about 1777701124 | it makes no statement the records cover |
| not_enough_evidence | The profile service had no CPU or memory readings after 1777701124 | it states no change or value to check |
| not_enough_evidence | The metric profile_workload had a mean of 5.77 in the 5 minutes before 1777701124 and 0 in the 5 minutes after | it states no change or value to check |
| supported | The call [frontend -> profile] was 0.0% failing before 1777701124 and 100.0% failing after | frontend -> profile: share went from 0 to 100 |
| supported | Frontend logged 'Get profiles failed' 1 time before and 862 times after 1777701124 | quotes a recorded log line |
| not_enough_evidence | Search's own metrics stayed low-latency | it states no change or value to check |
| supported | Search logged 'Failed to get rates from rate service' 0 times before and 1442 times after | quotes a recorded log line |
| supported | The call [search -> rate] was 0.0% failing before and 100.0% failing after | search -> rate: share went from 0 to 100 |
| supported | rate_workload fell from 2.85 to 0 | rate workload went from 2.85 to 0 |
| supported | rate_cpu fell from 0.006443 to 0.001157 | rate cpu went from 0.006443 to 0.001157 |
| not_enough_evidence | The rate service was unreachable or down | it makes no statement the records cover |
| supported | Frontend logged 'Search service failed' 0 times before and 1443 times after | quotes a recorded log line |
| supported | frontend_error rose from 0 to 0.8006 | frontend error went from 0 to 0.8006 |
| supported | frontend_latency-90 fell from 0.01032 to 0.001558 | frontend latency-90 went from 0.01032 to 0.001558 |
| not_enough_evidence | frontend_latency-90 fell because failing calls returned quickly | it blames something the records do not measure |
