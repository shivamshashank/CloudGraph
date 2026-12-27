# Practice rounds on DeepSeek Flash, 27 December 2026

Three incidents per round, a fix between rounds, then new incidents. None of them is in
the final study ([study.txt](../incidents/study.txt)). Everything here is practice: it was
used to find problems, so it is **not a result to publish**.

**Total: $0.95** (2,104 calls to `deepseek-flash`, none failed, plus one V4 Pro test call
for $0.0014). 27 different incidents, 5 of them tested twice.

## Conclusion

1. **The system now works on real incidents.** It names the right service in most of them,
   from the symptom alone. A simple rule (blame the service that got worst) is right in
   44% of the same incidents.
2. **Hybrid is close to raw, not better.** 83% against 91% on 18 new incidents. The
   95% interval for the difference is -26 to +6 points, so it could be equal or worse.
3. **Hybrid is much cheaper.** It reads 75% fewer input tokens and costs 46% less.
4. **The graph itself has not shown a clear benefit.** Hybrid and search without the graph
   were almost equal: 80% and 82% on the 15 incidents where both ran.
5. **Five agents are a little better than one LLM so far:** 80% against 73% on the same 15,
   at 3.5 times the cost. Too few incidents to be sure.
6. **The claim checks do not tell right from wrong diagnoses.** Right ones had 26% of
   their claims supported, wrong ones 31%. A wrong diagnosis usually quotes true numbers
   and draws the wrong conclusion.

**Is it the right project?** Yes, as an honest study of what helps LLM agents find root
causes, and of what claim checking can and cannot tell. Not as "CloudGraph beats the
alternatives". Nothing here supports that.

## Rounds

Each cell is the share of tries with the right service / the right fault type.

| Round | Incidents | Lines | Raw | Search | Hybrid | One LLM | Cost |
|---|---|---|---|---|---|---|---|
| [1](trial-1-flash/traces/README.md) | trial | 20 | 1.00 / 0.78 | 0.56 / 0.56 | 0.67 / 0.44 | 0.67 / 0.33 | $0.089 |
| [2](round-02-flash/traces/README.md) | practice-02 | 20 | 1.00 / 0.78 | 0.67 / 0.22 | 0.67 / 0.22 | 0.67 / 0.00 | $0.089 |
| [3](round-03-flash/traces/README.md) | practice-03 | 20 | 0.67 / 0.33 | 0.67 / 0.00 | 0.44 / 0.22 | 0.67 / 0.33 | $0.092 |
| [4](round-04-flash/traces/README.md) | practice-04 | 40 | 1.00 / 0.67 | 1.00 / 0.56 | 1.00 / 0.67 | 1.00 / 0.67 | $0.094 |
| [5](round-05-retest-flash/traces/README.md) | the 3 misses again | 40 | 1.00 / 0.44 | 0.44 / 0.44 | 0.78 / 0.22 | 1.00 / 0.56 | $0.080 |
| [6](round-06-flash/traces/README.md) | practice-05 | 40 | 0.89 / 0.56 | 0.89 / 0.67 | 0.67 / 0.56 | 0.78 / 0.56 | $0.094 |
| [7](round-07-flash/traces/README.md) | practice-06 | 40 | 0.56 / 0.00 | 0.33 / 0.00 | 0.67 / 0.00 | 0.67 / 0.22 | $0.112 |
| [8](round-08-flash/traces/README.md) | practice-07 | 40 | 1.00 / 1.00 | 1.00 / 0.67 | 1.00 / 0.56 | 0.89 / 0.56 | $0.099 |
| [9](round-09-flash/traces/README.md) | practice-08 | 40 | 1.00 / 0.67 | 0.89 / 0.11 | 0.67 / 0.67 | 0.33 / 0.22 | $0.109 |
| [10](round-10-retest-flash/traces/README.md) | 2 misses again | 40 | | | 0.50 / 0.00 | | $0.018 |
| [11](round-11-flash/traces/README.md) | practice-09 | 40 | 1.00 / 0.67 | | 1.00 / 0.67 | | $0.071 |

Without any evidence (rounds 1 to 3) the agents were right in 4% of tries.

**All 18 new incidents after the first fix** (rounds 4, 6, 7, 8, 9 and 11). The code still
changed between these rounds, so they are not one clean test.

| | Incidents | Right service | Right fault type | Input tokens | Cost per incident |
|---|---|---|---|---|---|
| Raw | 18 | 0.91 | 0.59 | 164,800 | $0.0151 |
| Search only | 15 | 0.82 | 0.40 | 43,300 | $0.0084 |
| Hybrid | 18 | 0.83 | 0.52 | 41,400 | $0.0081 |
| One LLM | 15 | 0.73 | 0.44 | 8,400 | $0.0023 |

Hybrid was right in all tries for Hotel Reservation (6 incidents) and OpenTelemetry Demo
(2). Its misses are all in TrainTicket (10 incidents, 70%), the largest system.

Each round has one full trace per incident, with every LLM request and answer. The pages were
written again on 27 December 2026 in a new layout, from the same logs. The logs are compressed.

## What was found and fixed

| After round | Problem | Fix |
|---|---|---|
| 1 | A claim about a call was "supported" only because the two services call each other, even with wrong numbers | The numbers and the direction must match the recorded call |
| 3 | The lines that clear a suspect were never shown, because nothing changed in them. Agents blamed the slow call's target | 40 lines instead of 20, for search and hybrid. Hybrid also adds the target's own readings for every call that got worse. The prompt explains who measured what, for all conditions |
| 5 | A service that could not be reached was called "down" while it was still running | Hybrid also shows its CPU readings, or that they stopped. The prompt explains this line |
| 7 | "90% within 1.52 s" was read as a 90% failure rate. 11 of 13 "contradicted" verdicts were wrong | Read as a response time. All saved claims were checked again: 2 contradictions are left, and the record backs both |
| 9 | Services that users had only stopped calling filled hybrid's 40 lines and pushed out the cause | No extra lines for calls that only went quiet. In a free check on 50 practice incidents, the cause's own log line is now shown in 20 of 21 cases, and in 7 with search only |

After the rounds, three gaps in the claim checker were closed. No LLM was called:

- Claims that a service had no CPU or memory readings any more were never checked. They
  now are, in both directions. Every one of 282 true claims built from the records is
  supported, and none of 846 copies with the wrong service, time or period.
- Names shorter than three letters were ignored, so claims about the service `ad` in the
  OpenTelemetry Demo stayed unchecked. It is in 20 of the 60 study incidents.
- A claim that something "more than doubled" is now read as a lower limit. A rise of 2.35 times
  used to contradict it.

In the saved runs, the first two changed 24 of 1,972 claims, all from unchecked to supported.

The verdicts inside the saved runs are those of the code at the time.

## Still weak

- **TrainTicket.** It has about 320 lines per incident and hybrid shows 40.
- **orca-03ab8dcf** is still wrong. One log line names a healthy service, and the agents
  believe it.
- **Fault types** are right only about half the time, in every condition.
- **About 3 in 4 claims cannot be checked.** Half of those are judgements. The other half
  contain a number, but the wording is too loose or mixes several facts.

## Before the final run

- **60 incidents may be too few.** With the spread seen here, the interval would be about
  9 points either way. With 120 it would be about 6.
- **Size, decided on 27 December 2026:** 100 incidents, all five conditions on every one,
  about $3.24. The interval would be about 7 points either way. The 40 extra incidents
  are still to be picked, by the same rule.
- **Freeze** code, prompts and lists in one commit first. Then run once and report the
  result either way.

## Repeat a round

```bash
experiment/run.sh practice/my-round practice/incidents/practice-10.txt 0.25 --model deepseek-flash
```

`practice-10.txt` has not been used yet. Set the limit to at least $0.20: the runner sets
money aside for several calls at once and stops early below that.
