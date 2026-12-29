# Checklist: one study of 120 incidents, in 6 phases

Written 27 December 2026. **Parts A and B and phases 1 to 4 are done.**
The result so far is in [results/README.md](results/README.md).

The study grows in one place. Phase 1 runs 3 incidents, phase 2 adds new ones until there are
12, and so on until 120. After every phase you get the updated result, and nothing goes on until
you say so.

## The 6 phases

| Phase | New incidents | Total | Hotel / Train / OpenTelemetry | LLM calls in total | Cost of the phase | Cost in total | Spending limit in total | Time, roughly |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 | **3** | 1 / 1 / 1 | 225 | $0.10 | $0.10 | $0.30 | 10 min |
| 2 | 9 | **12** | 4 / 4 / 4 | 900 | $0.29 | $0.39 | $0.65 | 25 min |
| 3 | 12 | **24** | 8 / 8 / 8 | 1,800 | $0.39 | $0.78 | $1.05 | 35 min |
| 4 | 24 | **48** | 16 / 16 / 16 | 3,600 | $0.78 | $1.56 | $1.90 | 1 to 1.5 h |
| 5 | 36 | **84** | 32 / 32 / 20 | 6,300 | $1.20 | $2.75 | $3.10 | 1.5 to 2 h |
| 6 | 36 | **120** | 50 / 50 / 20 | 9,000 | $1.22 | $3.97 | $4.20 | 1.5 to 2 h |

- Every incident is diagnosed with all five methods, three times each. That is 75 LLM calls.
- With the $0.95 already spent on practice, the total is about **$4.92**. That is an estimate, so
  phase 6 may need a little more credit than $5 in total. So does repeating a phase.
- The runner sets money aside for calls in progress and stops about $0.20 below its limit.
- All on DeepSeek Flash, outside its peak hours, when it costs double.
- OpenTelemetry Demo stops at 20, because it has no more unused incidents.

---

## Part A. Tidy up the folder (free)

When this is done, `experiment/` holds only this:

```text
experiment/
  README.md         what the experiment is and how to repeat it
  checklist.md      this list
  run.sh            the command that runs it
  incidents.txt     the 120 incidents, in order
  split.json        which incidents were used for tuning, needed to repeat the picking
  used_in_practice.txt   70 incidents that were used or set aside before, and must not be picked
  results/
    README.md       the result: one table, updated after every phase
    traces/         one page per incident, 120 at the end
    scores.csv, summary.json, settings.json
    calls.jsonl.xz, runs.jsonl.xz      every LLM call, compressed
  data/             the public incidents, only on this Mac and not in git
```

- [x] **1. Mark the practice rounds with a Git tag,** so they can always be found.
- [x] **2. Write a short practice note in `README.md`:** 27 incidents, what was fixed, the
  numbers, the $0.95 and the tag. A reviewer must be able to see that practice took place.
- [x] **3. Remove what is not needed any more:** `practice/` (11 rounds, 9.3 MB),
  `incidents/pilot-10.txt` and `incidents/study.txt`. Move `split.json` up one level.
- [x] **4. Remove `EXPERIMENT_CHECKLIST.md`** from the top of the repository. What was still open
  in it is in Part E.
- [x] **5. Correct every page and script that points to the removed files:** the main README, the
  docs, the research notes, the verification script and the picking script.
  *Done when:* no link is broken and all tests pass.

## Part B. Get ready to grow (free)

- [x] **6. Pick the 120 incidents** with the same fixed rule as before: 50 Hotel Reservation,
  50 TrainTicket and 20 OpenTelemetry Demo, with the fault types taking turns.
  *Done when:* the first 60 are the ones already picked, and a test shows that no incident is in
  the list twice or was used for tuning or practice.
- [x] **7. Let one results folder grow.** Today the runner refuses a longer list. It should accept
  new incidents at the end, and still refuse changed code, prompts, model or earlier incidents.
- [x] **8. Write the result page by script,** `results/README.md`, with the tables shown in Part D.
  Nothing is typed in by hand.
- [x] **9. Rehearse with the stand-in LLM:** grow from 3 to 12, then run all 120.
  *Done:* 600 of 600 runs, 9,000 pretend calls, 120 traces, and earlier pages unchanged. It
  found three faults, now fixed: the wrong default model (V4 Pro), an endless wait when the
  database does not start, and storage left behind after each run.
- [x] **10. Run all checks:** 382 API tests, linters, and a search for the key and for leaked
  answers in the prompts of all 120. The Go code and the live app did not change, so their
  checks from the previous commit still count.
- [x] **11. Freeze:** commit code, prompts, the 120 incidents and the planned comparisons, with the
  tag `study-frozen`. From here on nothing changes until phase 6 is finished.

## Part C. The phases (paid)

### The same steps after every phase

1. All runs are finished: 5 per incident.
2. Every new trace page is complete: 75 calls each, and nothing cut.
3. The scores come out the same when calculated again from the raw logs.
4. The pages of earlier incidents have not changed.
5. The wrong answers are read, to look for bugs. A wrong answer alone is not a bug.
6. The result table is updated, and one commit is made. You push it.
7. **You get the result, and we wait for your yes.**

### Phases

- [x] **12. You say yes to phase 1.**
- [x] **13. Phase 1: 3 incidents.** Done on 28 December 2026: 15 of 15 runs, 227 calls, $0.10, no
  failed call. All final answers and the specialists' findings were read, and no bug was found. Notes:
  - 227 calls and not 225: two answers of "none" named no service, so they were asked again. That
    is the normal rule.
  - The fault type is almost never right (1 of 36 tries with evidence). Lost or slow network
    traffic was mostly called a slow or delayed service.
  - In `orca-da466dc0`, hybrid left out the 6,851 error lines about `ts-basic-service`. Search
    showed them and blamed that service. Hybrid was right on the service, but without the
    clearest evidence.
  - In `orca-367a4960`, the dataset also has a harmless CPU fault in `geo`. It misled one LLM in
    all 3 tries, and raw and hybrid in 1 of 3.
- [x] **14. You get result 1** and say yes to phase 2.
- [x] **15. Phase 2: 9 more, 12 in total.** Done on 28 December 2026: 60 of 60 runs, 904 calls,
  $0.40 in total, no failed call. The first 3 pages did not change. The wrong answers were read,
  and no bug was found. Notes:
  - Hybrid is 3 tries ahead of raw, and all 3 are one incident, `orca-6fb90097`. There the network
    around `search` was cut. Raw showed the line "Failed to get nearby hotels from geo service"
    and blamed `geo`. Search and hybrid did not show that line and were right.
  - So a part of hybrid's score comes from error lines it does not show: 12 of the 52 that raw
    has. Search shows 13. That can help or hurt. To be checked again on all 120.
  - The fault type is right in 48 of 144 tries with evidence, and 36 of these are stopped
    services. Network faults are mostly called slow code, code errors or delayed requests.
- [x] **16. You get result 2** and say yes to phase 3.
- [x] **17. Phase 3: 12 more, 24 in total.** Done on 28 December 2026: 120 of 120 runs, 1,809
  calls, $0.80 in total, no failed call. The first 12 pages did not change. The wrong answers were
  read, and no bug was found. Notes:
  - Most wrong answers name the other end of the broken connection: 9 of raw's 11 and 4 of
    hybrid's 5. When A cannot reach B, the records often fit a fault at A as well as at B. The
    answer key counts only the service where the fault was put in. This is a limit to report.
  - Hybrid is ahead of raw in 3 incidents and behind in 2 (`orca-3cce322e`, `orca-58995fc9`).
  - One LLM was wrong 3 of 3 times on `orca-240a08a4`, where hybrid was right 3 of 3 times with
    the same evidence. It is the clearest case for the team so far.
  - Without stopped services, the fault type is right in 31% of the tries for raw, 17% for hybrid,
    7% for one LLM and 6% for search.
  - Hybrid shows 23 of the 90 error lines that raw has, and search shows 18.
- [x] **18. You get result 3** and say yes to phase 4.
- [x] **19. Phase 4: 24 more, 48 in total.** Done on 28 December 2026: 240 of 240 runs, 3,618
  calls, $1.59 in total, no failed call. The first 24 pages did not change. The wrong answers were
  read, and no bug was found. Notes:
  - Hybrid's lead over raw fell from 8 to 2 points. It is better in 5 incidents, worse in 5 and
    equal in 38.
  - Where the graph helped: `orca-8930b20a` and `orca-5cd05f32`. Hybrid also showed the normal
    readings of `quote`, so it did not blame it. Search did not show them and was wrong 6 of 6 times.
  - Where hybrid hurt: `orca-e2e42bfa`. It left out the errors of `ts-basic-service` about the
    stopped `ts-train-service`, two calls further on. Raw and search showed them and were right.
  - `orca-011bdf7d` was wrong for almost everyone. The records show that `ts-train-service` could
    not reach `mysql`, and the answer key says `mysql`.
  - Most wrong tries name a service directly connected to the true one: 18 of raw's 20 and 14 of
    hybrid's 17.
  - Hybrid shows 56 of the 178 error lines that raw has, and search shows 41.
- [ ] **20. You get result 4** and say yes to phase 5.
- [ ] **21. Phase 5: 36 more, 84 in total.**
- [ ] **22. You get result 5** and say yes to phase 6.
- [ ] **23. Phase 6: 36 more, 120 in total.**
- [ ] **24. You get the final result.**

## Part D. What you see after every phase

This is the layout. The numbers are filled in by the script.

**The result so far**

| Method | Right service | Right service and fault | Cost per incident |
|---|---|---|---|
| None | | | |
| Raw | | | |
| Search | | | |
| Hybrid | | | |
| One LLM | | | |
| Simple rule, no LLM | | | $0 |

**How it changed:** the share with the right service, over all incidents so far

| Phase | Incidents | None | Raw | Search | Hybrid | One LLM | Hybrid minus raw, with 95% interval |
|---|---|---|---|---|---|---|---|
| 1 | 3 | | | | | | |
| 2 | 12 | | | | | | |
| 3 | 24 | | | | | | |
| 4 | 48 | | | | | | |
| 5 | 84 | | | | | | |
| 6 | 120 | | | | | | |

There is also a table per system, and a list of all incidents with a link to each trace.

## Part E. After phase 6

- [ ] **25. Report the three planned comparisons** with 95% intervals: hybrid against raw (the main
  one), hybrid against search, and five agents against one LLM.
- [ ] **26. Read at least 20 wrong answers** and group the reasons.
- [ ] **27. Test the claim checker on the 120 incidents,** which it has never seen.
- [ ] **28. Put the result everywhere:** README, `docs/`, `research/` and the results page of the UI.
- [ ] **29. State the limits:** one LLM, three demo systems, only 20 OpenTelemetry Demo incidents,
  and an answer key partly built from the same call data.
- [ ] **30. Correct the dissertation and preprint PDFs,** or take them out. Only you can decide this.
- [ ] **31. Write the paper.** Say openly that earlier versions had errors, and how AI was used. Ask
  your former supervisor to read it, and whether they can endorse you for arXiv.
- [ ] **32. Publish:** code, logs and paper on Zenodo as a new version, then submit to Empirical
  Software Engineering without a fee.
- [ ] **33. Merge to `main`** once, when you say so. Every push to `main` publishes a release.
- [ ] **34. Remove the Claude co-author lines** from the GitHub history (`6be53d8`, `5d89c81`,
  `539f307`). Make a backup and pause releases first, and only after a last yes from you.
- [ ] **35. Try what was never tested:** the Helm chart on a real cluster, and live Prometheus, Loki
  and Tempo data.

---

## Rules that keep it publishable

1. **The final number is 120.** We do not stop early because the result looks good, and do not add
   more because it looks bad. We only stop for a bug or for money, and then say so.
2. **Tables before phase 6 are a preview.** With 3 or 12 incidents one answer changes a lot. Only
   the table with 120 is the result.
3. **If we find a real bug,** it is fixed and we start again at phase 1. The incidents already run
   then count as practice and are replaced by unused ones. OpenTelemetry Demo has none left, so it
   would end with fewer than 20.
4. **Failed calls** are repeated only for technical reasons, and the number is reported.
5. **The true answers** are used only for picking and scoring, never in a prompt.
6. **The result is reported either way.**
