# Experiment 3: can evidence verify how a failure spread?

A pilot on public labels. No LLM is called and nothing is labelled by hand.

## Design (written on 23 December 2026, before any result was seen)

**Data.** [OpenRCA 2.0](https://huggingface.co/datasets/anon-ops/ops-lite),
revision `581eba39d0bf`, 455 incidents. The dataset is not copied into this
repository.

**Question.** A diagnosis says "the failure of A spread to B". Given only the
telemetry, can a checker tell the true links from the false ones?

**Claims.** For each incident, every pair of services where B calls A gives one
claim, "A affected B". It is true if the answer key lists the link A to B, and
false otherwise. False claims are therefore real service links that the failure
did not follow. Reversed links are left out, because a call graph alone rejects
almost all of them.

**Split.** `split.json`: 100 TrainTicket incidents for tuning. The test set is the
other 175 TrainTicket incidents and all incidents of two systems that are never
used for tuning, Hotel Reservation (148) and OpenTelemetry Demo (32).

**Checkers.** Each gives a score per claim.

| Checker | Looks at |
|---|---|
| Call graph | Whether B calls A. Always true here, like the published GPCS |
| Traffic | How often B calls A in normal operation |
| B unhealthy | Change in B only |
| A unhealthy | Change in A only |
| Both unhealthy | The smaller of the two changes |
| A plus B | The sum of the two changes |
| Link check (new) | Change in A, plus whether B's own calls to A got worse along with the B requests that make them |

**Measure.** Area under the ROC curve (AUROC): the chance that a true claim scores
above a false one. 0.5 is guessing. Intervals come from resampling incidents.

**Decision rule.** Go on to LLM runs only if the link check beats the best simple
checker by at least 0.05 AUROC, with a 95% interval above zero, on both the
TrainTicket and the Hotel Reservation test incidents. OpenTelemetry Demo is
reported but does not decide, because it has only 32 incidents.

**Changes made after tuning and before the test set was scored.** The tuning
incidents showed that "A unhealthy" is a strong simple checker that the first list
had missed, so it and "A plus B" were added. The link check gained the change in A.
Every checker except the first two now scores 0 when no calls can be compared.
Average precision is reported as well, because only about 8% of claims are true. The
decision rule was not changed.

**Known weakness.** The answer key was partly built from rules on service links,
abnormal behaviour and timing. "Both unhealthy" is close to those rules, so it
may score better here than it deserves.

## Result (23 December 2026)

**The decision rule was not met, so the paid LLM runs should not go ahead on this
basis.** The link check led the best simple checker by 0.077 on Hotel Reservation,
but only by 0.026 on TrainTicket. The rule asked for 0.05 on both. The test set was
scored once, after the code was frozen.

AUROC, with average precision in brackets:

| Checker | TrainTicket (175) | Hotel Reservation (148) | OpenTelemetry Demo (32) |
|---|---|---|---|
| Call graph | 0.500 (0.045) | 0.500 (0.160) | 0.500 (0.163) |
| Traffic | 0.526 (0.065) | 0.577 (0.208) | 0.551 (0.252) |
| B unhealthy | 0.781 (0.256) | 0.691 (0.339) | 0.692 (0.303) |
| A unhealthy | 0.888 (0.635) | 0.895 (0.840) | 0.749 (0.553) |
| Both unhealthy | 0.817 (0.566) | 0.898 (0.838) | 0.757 (0.609) |
| A plus B | 0.899 (0.603) | 0.891 (0.780) | 0.751 (0.547) |
| Link check (new) | **0.925 (0.789)** | **0.975 (0.969)** | **0.819 (0.651)** |
| Lead over the best simple checker, 95% interval | +0.026 (+0.018 to +0.035) | +0.077 (+0.055 to +0.101) | +0.063 (+0.010 to +0.110) |

What it shows:

- Whether two services are connected says nothing about whether a failure spread
  between them. The published GPCS formula rested mostly on that.
- Asking "does A look unhealthy?" already gets most of the way.
- Looking at the calls themselves adds a small but consistent gain on all three
  systems. The gain in average precision is larger, but that was not the deciding
  measure.

Limits:

- The answer key was partly built from the same traces with rules about abnormal
  behaviour and timing. All the scores that use health may be too high.
- The claims are real service links, not sentences written by an LLM. This says
  nothing yet about how checkers do on real LLM mistakes.
- A link missing from the answer key is counted as false, which may not always be
  right. The dataset's authors report 94% agreement in a check of 100 cases.
- The TrainTicket test incidents share services and fault types with the tuning
  incidents. Hotel Reservation has only 8 different links.
- Known bug: OpenTelemetry Demo names its traffic generator `load-generator`, which
  the filter missed, so 63 extra false claims were scored there. Without them the link
  check scores 0.839 and "A unhealthy" 0.766. The table keeps the original run, and
  this system does not affect the decision.
- All 455 incidents have now been used. A new rule would need new data to be tested
  fairly.

## Reproduce

```bash
hf download anon-ops/ops-lite --repo-type dataset \
  --revision 581eba39d0bfd2d397eded6cd7cbe3303255521a
python pilot.py extract <snapshot folder> features.json
python pilot.py score features.json --split test
```

The download is 2.9 GB. Extraction needs `pyarrow` (27.0.0 was used).
