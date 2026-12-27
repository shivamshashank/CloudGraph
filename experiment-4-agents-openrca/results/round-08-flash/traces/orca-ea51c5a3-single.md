# orca-ea51c5a3, single

- System: hs
- True cause: geo (service_down)
- Cost: $0.0020 for 6 calls, 15.9 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | geo (service_down) | yes | yes |
| 2 | search (cpu_stress) | no | no |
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

**single LLM** at 03:39:02: 1.49 s, 2144 tokens in (0 cached), 314 out, $0.00051, status 200, stop

```json
{
  "title": "Geo service down causes search and frontend failures",
  "summary": "The geo service went down at 1777686933, causing search calls to geo to fail and search itself to return errors. Frontend then experienced 99.6% failing requests and slow responses for users, while other dependencies remained healthy.",
  "cause": "geo stopped producing CPU and memory readings after 1777686933 ('service geo: no CPU or memory readings after 1777686933'), and its workload dropped to 0 ('metric geo_workload: mean 0.9503 in the 5min before 1777686933, 0 in the 5min after'), indicating service_down. Calls [search -> geo] failed 99.6% after the outage and search's own error rate rose to 0.9955, with search_cpu also increasing to 2.712, consistent with search failing while trying to reach geo. Frontend calls to search failed 99.6% after, while frontend's other dependencies (reservation, profile, user, attractions, recommendation) stayed at 0% failing.",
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

## Try 2

**single LLM** at 03:39:06: 2.14 s, 2144 tokens in (1920 cached), 298 out, $0.00022, status 200, stop

```json
{"title": "Search CPU stress caused frontend request failures", "summary": "The search service became CPU-saturated at the incident onset, causing its calls from frontend to fail and frontend error rates to rise. The geo dependency also disappeared at the same time, likely because search could no longer run its downstream calls. The frontend remained healthy in its own CPU and memory, so the failures propagated from search to users.", "cause": "search was the root cause. Its CPU rose from mean 0.006838 to 2.712 after 1777686933, while search_error rose from 0 to 0.9955 and search_latency-90 dropped from 0.007854 to 0.0001444, consistent with requests failing immediately under CPU stress. Calls from frontend to search became 99.6% failing after the event, and frontend_error rose from 0 to 0.5122. geo had no CPU or memory readings after 1777686933, but its workload fell to 0; this is consistent with geo becoming unreachable or unused once search stopped making downstream calls, rather than geo being the primary cause.", "root_causes": [{"service": "search", "fault_type": "cpu_stress"}], "propagation": [{"from": "search", "to": "frontend"}, {"from": "frontend", "to": "users"}]}
```

## Try 3

**single LLM** at 03:39:10: 1.53 s, 2144 tokens in (1920 cached), 251 out, $0.00019, status 200, stop

```json
{"title": "Geo service went down, causing search failures and frontend errors", "summary": "The geo service stopped at about 1777686933, removing its CPU and memory readings and dropping its workload to zero. Search calls to geo then failed almost entirely (99.6% failing), and search itself reported 99.6% errors, which propagated to frontend requests and users.", "cause": "geo appears to have gone down: 'service geo: no CPU or memory readings after 1777686933' and geo_workload fell from 0.9503 to 0. Search's calls to geo had 0.0% failing before and 99.6% after, while search_error rose from 0 to 0.9955. The timing and the loss of geo's own readings point to geo being the failing dependency rather than search itself; search_cpu rose to 2.712, likely from handling the failures.", "root_causes": [{"service": "geo", "fault_type": "service_down"}], "propagation": [{"from": "geo", "to": "search"}, {"from": "search", "to": "frontend"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | The geo service went down at 1777686933 | it makes no statement the records cover |
| not_enough_evidence | The geo service outage caused search calls to geo to fail | search -> geo: it states no change or value to check |
| not_enough_evidence | The geo service outage caused search itself to return errors | it blames something the records do not measure |
| not_enough_evidence | Frontend experienced 99.6% failing requests and slow responses for users | it makes no statement the records cover |
| not_enough_evidence | Other frontend dependencies remained healthy | it makes no statement the records cover |
| not_enough_evidence | Geo stopped producing CPU and memory readings after 1777686933 | it states no change or value to check |
| not_enough_evidence | Geo's workload dropped to 0 after 1777686933 | geo workload went from 0.9503 to 0; not checked: s |
| not_enough_evidence | Geo's workload mean was 0.9503 in the 5 minutes before 1777686933 and 0 in the 5 minutes after | it states no change or value to check |
| not_enough_evidence | The geo service state was service_down | it makes no statement the records cover |
| not_enough_evidence | Calls from search to geo failed 99.6% after the outage | search -> geo: share went from 0 to 99.6; not checked: outage |
| not_enough_evidence | Search's own error rate rose to 0.9955 | search error went from 0 to 0.9955; not checked: s |
| supported | Search_cpu increased to 2.712 | search cpu went from 0.006838 to 2.712 |
| not_enough_evidence | Search was failing while trying to reach geo | it makes no statement the records cover |
| not_enough_evidence | Frontend calls to search failed 99.6% after the outage | frontend -> search: share went from 0 to 99.6; not checked: outage |
| not_enough_evidence | Frontend's other dependencies (reservation, profile, user, attractions, recommendation) stayed at 0% failing | it makes no statement the records cover |
