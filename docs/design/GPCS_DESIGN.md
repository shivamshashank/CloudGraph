# Graph-Provenance Claim Scoring (GPCS): Design Doc

**Purpose:** This is the design for CloudGraph's **RQ1/H3** contribution: the
mechanism that makes "we reduce hallucinations" a measured, named, citable
claim instead of an assertion.

> **Outcome (v1):** RQ1 is answered, and only half in this design's favour.
> GPCS does behave distinctly from self-consistency: it flags 79.3% of claims
> unsupported against 53.0%. But on the 4.8% of claims carrying correctness
> labels (93 claims, 36 correct and 57 incorrect), **neither verifier separates
> correct claims from incorrect ones** — self-consistency by −0.7 pp, GPCS by
> +5.1 pp, both at a precision indistinguishable from the 0.613 base rate. GPCS
> is *stricter, not sharper*. The
> weights and thresholds below remain **hand-set and uncalibrated**: fitting
> them is RQ6, deferred to v2. See
> [`research/README.md`](../../research/README.md). It reuses primitives that already exist in
the codebase (`hybrid_ranker.py`'s distance-decay scoring, `graph_traversal.py`'s
hop-distance retrieval, `semantic_store.py`'s embedding search) repurposed
for claim verification instead of evidence retrieval.
>
> **Replaced in December 2026.** The weighted formula below produced the
> published results, but it never compared a claim with the evidence. The code
> now uses the check described in the next section. The rest of this document is
> kept as the original design.

## 0. The current check

Code: [`claim_verifier.py`](../../services/api/app/research/claim_verifier.py),
used by [`gpcs.py`](../../services/api/app/research/gpcs.py). It calls no LLM and
has no weights.

GPCS gathers the records for the incident (a graph walk from the investigated
pod and from any resource the claim names, plus vector search). It then reads the
service, metric, direction, numbers and negation out of the claim and compares
them with each record.

| Verdict | Meaning | `trust_score` |
|---|---|---|
| `supported` | Every part of the claim matches a record | 1.0 |
| `contradicted` | A record about the same thing says otherwise | 0.0 |
| `not_enough_evidence` | No record covers it, or the wording was not understood | 0.5 |

`unsupported` is true for the last two. `trust_score` only restates the verdict;
it is not a probability.

- **Numbers** match if they agree at the precision the claim uses.
- **Direction** means a rise or fall of at least 10%.
- **Cause claims** ("CPU saturation caused the failure") are never supported. The
  records show what changed, not why. They are contradicted if the blamed resource
  did not rise, and otherwise get `not_enough_evidence`. The reason shows how much
  the resource changed.
- **Strain claims** that name no cause ("carts experienced CPU exhaustion") are
  supported if that resource rose at least 1.5 times and more than the pod's other
  recorded resources.
- **Missing readings** ("geo had no CPU or memory readings after 1777686933") are
  supported if the record says the same about every service named, and contradicted if
  one of them does have readings. "geo crashed" says more than that and stays unchecked.

### Results on the published claims

The rules were adjusted on nine scenarios and tested on the other nine. No LLM
was called. Reproduce with `services/api/scripts/evaluate_verifiers.py`.

**Quoted values, nine held-out scenarios.** A claim that repeats a recorded
before/after pair is true. The false copies have one fact changed.

| Accepted | True | Values swapped | Wrong number | Opposite direction | Wrong service |
|---|---|---|---|---|---|
| GPCS, new | 85/101 | 0/101 | 0/96 | 0/90 | 0/66 |
| Self-consistency, new | 69/101 | 0/101 | 2/96 | 5/90 | 1/66 |
| Self-consistency, old rule | 72/101 | 72/101 | 69/96 | 60/90 | 8/66 |
| Baseline: similar to a record | 90/101 | 89/101 | 82/96 | 77/90 | 62/66 |
| Baseline: names the service | 56/101 | 56/101 | 52/96 | 50/90 | 0/66 |

**Causes, same scenarios.** Claims labelled against the injected fault.

| Accepted | Correct causes | Wrong causes |
|---|---|---|
| GPCS, new | 0/13 | 0/43 |
| GPCS, first version of the new check | 1/13 | 9/43 |
| GPCS, published | 2/13 | 4/43 |
| Self-consistency, new | 5/13 | 18/43 |
| Self-consistency, published | 5/13 | 19/43 |
| Baseline: names the service | 4/13 | 14/43 |

### What this does and does not show

- The new check catches misquoted measurements. The old one could not.
- **It does not judge root causes.** The first version supported the resource that
  rose most, but that is often not the injected fault: a memory or socket fault can
  also drive CPU up. That rule was removed after seeing the held-out result above,
  so 0/43 is a design decision and not evidence of accuracy.
- Self-consistency does not tell correct causes from wrong ones either.
- About 85% of held-out claims get `not_enough_evidence`.
- The quoted-value test suits GPCS, because the claims were chosen for quoting a
  record, and the false copies are made by a script. It is not a measure of
  accuracy on real LLM errors.
- Only two held-out claims were `contradicted`, and both verdicts are wrong. One
  misreads "more than doubled (~2.35x)", the other misreads "I/O starvation". The
  rules for these were left alone, because fixing them would need new test data.
- About 70 claims from all 18 scenarios were read before the split was made, so
  the held-out half is not perfectly unseen.

**Name:** Graph-Provenance Claim Scoring (GPCS). Use this name consistently
in the dissertation, code, and docs: a named, specified mechanism is what
turns a feature into a citable artifact.

---

## 1. Problem framing

An LLM-generated RCA report is a block of natural-language text making
several factual assertions ("the deployment occurred 6 minutes before the
crash," "the secret was modified," "checkout depends on payment"). Some of
these are directly grounded in retrieved graph/vector evidence; others may be
plausible-sounding LLM fabrication not actually present in the evidence
CloudGraph retrieved. GPCS's job: for each claim, decide how well-grounded it
is in the actual evidence graph, and produce a report-level unsupported-claim
rate as the H3 metric.

This is deliberately narrower than general hallucination detection: it is
not asking "is this claim true," it is asking "is this claim supported by
the specific evidence CloudGraph retrieved for this incident." That framing
is both more tractable and more relevant to the dissertation's actual claim
(graph grounding reduces hallucination), so keep it framed this way
throughout — do not overclaim general factuality checking.

---

## 2. Pipeline

```text
Generated RCA text
      │
      ▼
Step A: Claim Extraction
      │  (LLM call: decompose RCA into atomic claims)
      ▼
List[Claim]
      │
      ▼
Step B: Evidence Alignment (per claim)
      │  (reuse graph_traversal_retriever + semantic_store.search)
      ▼
List[(Claim, [supporting_evidence_candidates])]
      │
      ▼
Step C: Graph-Provenance Trust Scoring (per claim)
      │  (new module — the core contribution)
      ▼
List[(Claim, trust_score, supporting_path)]
      │
      ▼
Step D: Report-Level Aggregation
      │
      ▼
unsupported_claim_rate, per-claim annotations for UI/evidence chain
```

### Step A — Claim extraction

- Input: the generated RCA text (title, cause, recommendation fields already
  produced by the agent/consensus layer).
- Method: one LLM call with a structured-output prompt asking for a JSON list
  of atomic factual claims, each claim being a single verifiable assertion
  (not an opinion or recommendation: recommendations are explicitly
  excluded from scoring, since they are prescriptive, not factual).
- Output schema per claim: `{claim_id, text, claim_type}` where
  `claim_type ∈ {temporal, causal, entity_relationship, state}`: typing
  claims lets you report hallucination rate broken down by claim type in
  the results chapter (e.g., "causal claims were more prone to
  unsupported assertions than entity-relationship claims"), which is
  exactly the kind of category-level finding that reads as real analysis.

### Step B — Evidence alignment

For each claim, retrieve the top-k candidate evidence items that could
support it:

- Embed the claim text using the existing `SentenceTransformerEmbedder`
  and run it through `semantic_store.search()`: reuses infrastructure
  as-is.
- Separately, extract any named entities in the claim (pod/service/
  deployment names) and run `graph_traversal_retriever.retrieve()` seeded
  from those entities if they exist as graph nodes.
- Merge both candidate sets, deduplicated by source ID: same pattern as
  `hybrid_ranker.py`'s candidate merging logic, reused directly.

### Step C — Graph-provenance trust scoring (the core contribution)

This is the part that needs to be genuinely designed, not just glued
together from existing pieces. Score formula:

```text
trust_score = w1 * semantic_alignment
            + w2 * graph_proximity
            + w3 * source_reliability
            - w4 * path_length_penalty
```

- **semantic_alignment**: cosine similarity between the claim embedding and
  the best-matching evidence document embedding (same primitive as
  `HybridRanker._unit_score`, reused).
- **graph_proximity**: `1 / (1 + hop_distance)` from the incident seed node
  to the evidence node supporting the claim: identical formula to
  `hybrid_ranker.py`'s existing `graph_proximity`, reused directly since it
  is already justified and documented.
- **source_reliability**: a fixed weight per evidence type reflecting how
  directly it constitutes ground truth (e.g., a Kubernetes event or metric
  reading is more reliable evidence than a free-text log line, which is
  more reliable than another LLM-generated artifact). This is new: define
  a small lookup table and justify each weight in the writeup; this is
  where genuine methodological judgment is visible to an examiner.
- **path_length_penalty**: unlike retrieval ranking (where a longer path is
  just "less relevant"), for claim *verification* a long inferential chain
  between claim and evidence is grounds for lower trust even if the final
  hop is a strong match: a claim resting on a 4-hop chain of weak
  intermediate relationships is less trustworthy than one directly backed
  by a 1-hop metric reading. This penalty is the one piece of GPCS that is
  not a repurposed existing formula: it is new, and it is the strongest
  candidate for the dissertation's "novel mechanism" framing.

Threshold: claims scoring below a cutoff are labeled unsupported.

**Status: not calibrated.** The shipped default is 0.50, hand-set, with the
semantic-evidence floor at 0.30 chosen by inspecting live query score
distributions. Neither was fitted on a held-out split. The requirement below
stands and is unmet — describe these as fixed defaults, never as calibrated,
in any write-up.

### Step D — Report-level aggregation

- `unsupported_claim_rate = unsupported_claims / total_claims` per RCA
  report — this is the primary H3 metric.
- Also report it broken down by `claim_type` (from Step A) and by
  incident category — this is what feeds the ablation study's
  per-category hallucination table.
- Surface per-claim trust scores and supporting paths in the API response
  and UI evidence chain (the UI already has the rendering surface for this
  — `evidence.js` / the evidence-chain components in the investigation UI (`services/ui/static/`) just
  need the new per-claim data instead of the current coarse evidence list).

---

## 3. The comparison baseline (do not skip this)

To make GPCS a contribution rather than a feature, implement one general-
purpose hallucination-detection baseline and report both side by side:

**Self-consistency baseline:** generate the same RCA twice (or three times)
at a higher temperature, extract claims from each generation the same way,
and flag as "unsupported" any claim that doesn't recur consistently across
generations. This requires no new infrastructure beyond an extra LLM call
and reuses the same claim extraction from Step A.

Report: does GPCS catch unsupported claims that self-consistency misses (and
vice versa)? Do they agree more on some claim types than others? This
comparison table is the single highest-value addition in the whole design —
it's what separates "we built a hallucination checker" from "we show
graph-grounded verification outperforms a generic method, and here's where
each one's blind spots are."

---

## 4. What to implement vs. what to design and discuss

Given time constraints, be deliberate about depth vs. breadth here too:

- [ ] **Must implement:** Steps A–D end to end, functioning on real
      generated RCA output, for the full incident dataset.
- [ ] **Must implement:** the self-consistency comparison baseline (Step 3)
      — this is not optional if GPCS is the centerpiece.
- [ ] **Must implement:** threshold calibration on a held-out split, not
      hand-tuned on the full set.
- [ ] **Can be simpler than production-grade:** the source-reliability
      lookup table does not need to be exhaustively researched: a
      justified, reasonable set of weights with the reasoning documented is
      sufficient for a dissertation; it does not need to be empirically
      optimized via grid search unless time allows.
- [ ] **Explicitly out of scope, and say so:** general factuality checking
      against external knowledge, multi-incident cross-referencing, and
      automatic threshold adaptation per incident category: name these as
      future work in the discussion chapter rather than attempting them.

---

## 5. Where this shows up in the dissertation

- **Methodology chapter:** the GPCS formula and its justification: mirror the
  style used for the hybrid ranker in
  `services/api/app/retrieval/hybrid_ranker.py`, which documents a weighted
  scoring formula component by component.
- **Evaluation chapter:** unsupported-claim rate per baseline (keyword /
  vector / GraphRAG / GraphRAG+agents), per claim type, per incident
  category, plus the GPCS-vs-self-consistency comparison table.
- **Discussion chapter:** where GPCS's graph-grounding advantage held vs.
  where it didn't (e.g., likely weaker on causal claims requiring
  multi-hop inference than on simple entity-relationship claims: state
  this as a hypothesis to test, not an assumption): this is exactly the
  kind of "one place where the result was weaker than expected" that the
  95+ checklist calls for.
