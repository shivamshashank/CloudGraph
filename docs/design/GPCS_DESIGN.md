# Graph-Provenance Claim Scoring (GPCS)

GPCS checks each claim of a diagnosis against the evidence recorded for the incident. It calls
no LLM and has no weights.

Code: [`claim_verifier.py`](../../services/api/app/research/claim_verifier.py) for readings of a
service, [`call_claims.py`](../../services/api/app/research/call_claims.py) for calls between
services, [`reading_claims.py`](../../services/api/app/research/reading_claims.py) for missing
readings. [`gpcs.py`](../../services/api/app/research/gpcs.py) splits the text and collects the
records.

It answers **"do the records say this?"** and not "is this true?".

## Verdicts

| Verdict | Meaning |
|---|---|
| Supported | Every part of the claim matches a record |
| Contradicted | Every part was understood, and a record about the same thing says otherwise |
| Not enough evidence | No record covers it, or some of the wording was not understood |

If any word that could carry a fact is not understood, the claim is not supported. The check
would rather leave a claim open than guess.

## Rules

- **Numbers** match if they agree at the precision the claim uses.
- **Direction** means a rise or fall of at least 10%.
- **Calls:** the claim must name one recorded call, and its numbers and direction must match that
  call. It is not enough that the two services call each other.
- **Strain without a cause** ("A had CPU exhaustion") is supported if that resource rose by at
  least half and more than the other resources of the same service.
- **Missing readings** ("A had no CPU readings after 1777686933") are supported if the record says
  so for every service named, and contradicted if one of them has readings. "A crashed" says more
  than that and stays open.
- **Causes** ("CPU saturation caused the outage") are never supported, because records show what
  changed and not why. They are contradicted if the blamed resource did not rise. An earlier
  version did support the resource that rose most, and accepted more wrong causes than right ones.

## How well it does on claims whose truth is known

True claims were taken from the practice rounds: they name a service and copy a recorded pair of
values. False ones are copies with one fact changed by a script. A good check accepts the first
column only.

| Accepted | True | Values swapped | Wrong number | Opposite direction | Wrong service |
|---|---|---|---|---|---|
| GPCS | 163 of 344 | 0 of 344 | 0 of 338 | 0 of 344 | 0 of 184 |
| Self-consistency | 182 of 344 | 57 | 64 | 21 | 1 |
| Names the symptom service | 104 of 344 | 104 | 104 | 92 | 48 |

Repeat it with `services/api/scripts/evaluate_claim_checker.py`. It calls no LLM.

**Read this with care:**

- The rules were written while reading the practice claims, so the result is optimistic. The final
  incidents will give the fair one.
- It accepts fewer than half of the true claims. The rest are worded too loosely or mix several
  facts.
- The false copies come from a script. Real mistakes of an LLM look different.

## What it cannot do

- It cannot confirm a root cause.
- In practice about 3 in 4 claims of a diagnosis get "not enough evidence".
- In practice the share of supported claims was no higher for right diagnoses than for wrong ones.
  A wrong diagnosis usually quotes true numbers and draws the wrong conclusion.

## Earlier version

Until December 2026, GPCS was a weighted score of similarity, distance in the graph and type of
source. It never compared the claim with the evidence, so "CPU rose to 37.52" and "destroyed by a
meteor" could get the same score. It is under the Git tag `before-single-experiment`.
