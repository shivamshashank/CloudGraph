# orca-49151f24, single

- System: hs
- True cause: search (network_delay)
- Cost: $0.0020 for 6 calls, 15.6 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | search (code_slow) | yes | no |
| 2 | search (network_delay) | yes | yes |
| 3 | search (network_delay) | yes | yes |

## What users noticed

Users report slow or failing requests on frontend. Page 1: 0.0% failing before, 0.0% after; 90% finished within 0.00656 s before, 1.52 s after

## Evidence shown (40 lines)

```text
call [frontend -> search] 0.0% failing before, 0.0% after; 90% finished within 0.00213 s before, 1.52 s after
metric search_latency-90: mean 0.001827 in the 5min before 1777667943, 1.522 in the 5min after
metric search_error: mean 0 in the 5min before 1777667943, 0 in the 5min after
call [search -> rate] 0.0% failing before, 0.0% after; 90% finished within 0.00119 s before, 1.52 s after
metric rate_latency-90: mean 0.0008018 in the 5min before 1777667943, 0.0008589 in the 5min after
metric rate_error: mean 0 in the 5min before 1777667943, 0 in the 5min after
metric frontend_latency-50: mean 0.001749 in the 5min before 1777667943, 1.307 in the 5min after
metric frontend_latency-90: mean 0.00554 in the 5min before 1777667943, 1.508 in the 5min after
metric search_latency-50: mean 0.001338 in the 5min before 1777667943, 1.489 in the 5min after
metric rate_workload: mean 1.38 in the 5min before 1777667943, 0.1901 in the 5min after
metric frontend_workload: mean 2.11 in the 5min before 1777667943, 0.7637 in the 5min after
call [frontend -> profile] 0.0% failing before, 0.0% after; 90% finished within 0.000678 s before, 0.000848 s after
metric user_workload: mean 0.6499 in the 5min before 1777667943, 0.1701 in the 5min after
call [frontend -> user] 0.0% failing before, 0.0% after; 90% finished within 0.000532 s before, 0.000575 s after
call [frontend -> reservation] 0.0% failing before, 0.0% after; 90% finished within 0.00355 s before, 0.00374 s after
metric frontend_cpu: mean 0.01189 in the 5min before 1777667943, 0.00445 in the 5min after
metric search_workload: mean 1.343 in the 5min before 1777667943, 0.2535 in the 5min after
metric recommendation_workload: mean 1.066 in the 5min before 1777667943, 0.1234 in the 5min after
call [frontend -> recommendation] 0.0% failing before, 0.0% after; 90% finished within 0.000409 s before, 0.000455 s after
metric profile_workload: mean 2.413 in the 5min before 1777667943, 0.5436 in the 5min after
call [frontend -> attractions] 0.0% failing before, 0.0% after; 90% finished within 0.00139 s before, 0.00136 s after
log [frontend] INFO Processing recommendation request: lat=38, lon=-122.228, require_type=rate (similar lines: 0 before, 1 after) (at 1777668214)
metric geo_workload: mean 1.493 in the 5min before 1777667943, 0.2134 in the 5min after
call [search -> geo] 0.0% failing before, 0.0% after; 90% finished within 0.000563 s before, 0.000613 s after
metric attractions_workload: mean 0.6199 in the 5min before 1777667943, 0.1834 in the 5min after
metric reservation_workload: mean 1.513 in the 5min before 1777667943, 0.2168 in the 5min after
service mongodb-user: no CPU or memory readings after 1777667943
service mongodb-attractions: no CPU or memory readings after 1777667943
service mongodb-profile: no CPU or memory readings after 1777667943
service mongodb-geo: no CPU or memory readings after 1777667943
metric profile_mem: mean 2.306e+07 in the 5min before 1777667943, 7.378e+08 in the 5min after
metric frontend_mem: mean 3.43e+07 in the 5min before 1777667943, 3.59e+07 in the 5min after
metric user_latency-90: mean 0.0001277 in the 5min before 1777667943, 0.0001322 in the 5min after
metric profile_latency-50: mean 0.0002543 in the 5min before 1777667943, 0.0002124 in the 5min after
metric user_cpu: mean 0.002465 in the 5min before 1777667943, 0.001465 in the 5min after
metric user_latency-50: mean 0.000117 in the 5min before 1777667943, 0.0001189 in the 5min after
metric search_cpu: mean 0.005888 in the 5min before 1777667943, 0.002384 in the 5min after
metric frontend_error: mean 0 in the 5min before 1777667943, 0 in the 5min after
metric profile_latency-90: mean 0.0003551 in the 5min before 1777667943, 0.0004107 in the 5min after
metric profile_cpu: mean 0.005802 in the 5min before 1777667943, 0.002344 in the 5min after
```

## Try 1

**single LLM** at 03:26:36: 1.68 s, 2082 tokens in (0 cached), 341 out, $0.00052, status 200, stop

```json
{
  "title": "Search service slowdown propagated to frontend",
  "summary": "Search became slow at around 1777667943, causing frontend requests to slow. Frontend's calls to search took 1.52 s at the 90th percentile after the incident versus 0.00213 s before, while search's own latency rose from 0.001827 s to 1.522 s. Other frontend dependencies remained fast, and there were no errors.",
  "cause": "The search service had a code-level slowdown. Its own metric search_latency-90 rose from mean 0.001827 s in the 5 minutes before 1777667943 to 1.522 s after, and search_latency-50 rose from 0.001338 s to 1.489 s, while search_error stayed at 0 and search_cpu fell from 0.005888 to 0.002384. The slowdown was isolated to search: frontend's calls to profile, user, reservation, recommendation, and attractions stayed below 0.004 s at the 90th percentile, and rate_latency-90 stayed at 0.0008589 s. Frontend's own latency rose from 0.00554 s to 1.508 s at the 90th percentile because it waits on search.",
  "root_causes": [
    {
      "service": "search",
      "fault_type": "code_slow"
    }
  ],
  "propagation": [
    {
      "from": "search",
      "to": "frontend"
    }
  ]
}
```

## Try 2

**single LLM** at 03:26:40: 1.98 s, 2082 tokens in (1920 cached), 356 out, $0.00024, status 200, stop

```json
{"title": "Network delay between frontend and search", "summary": "The frontend became slow (90th percentile latency rose from 0.00554 s to 1.508 s, with no failures) starting around 1777667943. The slowdown is concentrated in the frontend->search call path and in search's own latency, while search's downstream dependency rate stayed normal. This indicates a network delay affecting traffic between frontend and search.", "cause": "search shows a latency jump measured both by its caller and internally: call [frontend -> search] went from 0.00213 s to 1.52 s (90th percentile) and metric search_latency-90 went from mean 0.001827 to 1.522, while search_error stayed 0. The downstream dependency was unaffected: call [search -> rate] rose only from 0.00119 s to 1.52 s in the caller's view, but rate_latency-90 stayed normal at mean 0.0008018 before and 0.0008589 after, and rate_error stayed 0. Other frontend paths (profile, user, reservation, recommendation, attractions) stayed in the sub-5 ms range, and search_cpu actually fell (0.005888 to 0.002384), ruling out CPU stress. The uniform ~1.5 s delay affecting search traffic while search's own processing and rate remain healthy points to network delay on the frontend<->search path.", "root_causes": [{"service": "search", "fault_type": "network_delay"}], "propagation": [{"from": "search", "to": "frontend"}]}
```

## Try 3

**single LLM** at 03:26:44: 1.43 s, 2082 tokens in (1920 cached), 229 out, $0.00017, status 200, stop

```json
{"title": "Search service slowdown caused by network delay", "summary": "Requests to the search service became slow, causing frontend requests to slow as well. The search service's own metrics show increased latency while its downstream calls to rate and geo remained normal, indicating the fault is at the search service or its network path.", "cause": "The search service experienced network delay. Evidence: call [frontend -> search] 90% latency went from 0.00213 s before to 1.52 s after, and search_latency-90 rose from 0.001827 to 1.522. Meanwhile search_error remained 0, and downstream calls [search -> rate] and [search -> geo] stayed fast (rate_latency-90 0.0008589, geo 0.000613 s), showing the slowdown is isolated to traffic involving search rather than its dependencies.", "root_causes": [{"service": "search", "fault_type": "network_delay"}], "propagation": [{"from": "search", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | Search service slowdown propagated to the frontend | it makes no statement the records cover |
| not_enough_evidence | Search became slow at around 1777667943 | it makes no statement the records cover |
| not_enough_evidence | The search slowdown caused frontend requests to slow | it makes no statement the records cover |
| not_enough_evidence | Frontend's calls to search took 1.52 s at the 90th percentile after the incident versus 0.00213 s before | frontend -> search: time went from 0.00213 to 1.52; not checked: versus |
| not_enough_evidence | Search's own latency rose from 0.001827 s to 1.522 s | search latency-90 went from 0.001827 to 1.522; not checked: s |
| not_enough_evidence | Other frontend dependencies remained fast | it makes no statement the records cover |
| not_enough_evidence | There were no errors | it states no change or value to check |
| not_enough_evidence | The search service had a code-level slowdown | it makes no statement the records cover |
| not_enough_evidence | The search_latency-90 metric rose from a mean of 0.001827 s in the 5 minutes before 1777667943 to 1.522 s after | search latency-90 went from 0.001827 to 1.522; not checked: 0 001827 s 1 522 s |
| supported | The search_latency-50 metric rose from 0.001338 s to 1.489 s | search latency-50 went from 0.001338 to 1.489 |
| not_enough_evidence | The search_error metric stayed at 0 | search error went from 0 to 0; not checked: stayed |
| supported | The search_cpu metric fell from 0.005888 to 0.002384 | search cpu went from 0.005888 to 0.002384 |
| not_enough_evidence | The slowdown was isolated to search | it makes no statement the records cover |
| not_enough_evidence | Frontend's calls to profile, user, reservation, recommendation, and attractions stayed below 0.004 s at the 90th percentile | frontend -> profile: time went from 0.000678 to 0.000848; not checked: user reservation recommendation attractions below |
| not_enough_evidence | The rate_latency-90 metric stayed at 0.0008589 s | rate latency-90 went from 0.0008018 to 0.0008589; not checked: stayed |
| not_enough_evidence | Frontend's own latency rose from 0.00554 s to 1.508 s at the 90th percentile | frontend latency-90 went from 0.00554 to 1.508; not checked: s 90th percentile |
| not_enough_evidence | Frontend's latency rose because it waits on search | it blames something the records do not measure |
