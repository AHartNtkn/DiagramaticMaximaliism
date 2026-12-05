# Independent source provenance and cost audit

## Conclusion and scope

**The retained record supports a limited pass for prospective source selection and retention.** The method and source contract were frozen before the source choices were recorded. The constructor then instantiated exactly the two recorded sources in one generation event. Their committed bytes still match independently reconstructed defining formulas. No recorded replacement, diagram-based scoring, or response-dependent source selection occurred. This is a claim about the preserved procedure, not a proof that unlogged actions were impossible. The program and filesystem were not a security boundary. [P1–P5]

**One source-triage statement is inaccurate.** The selection record rejects the “affine transformation monoid of the three-element field” on the ground that it has six elements. All maps `x ↦ ax+b` with `a,b ∈ {0,1,2}` give **nine** distinct functions; the **six** with nonzero `a` are the bijective affine group. If the intended candidate was the group, “monoid” was the wrong description. If the intended candidate was the full affine monoid, it satisfied the numerical size requirement. This candidate was not instantiated, so the error does not change either retained source or their verified tables. The original record is preserved. Runnable enumeration is in `verify_source_provenance.py`, and its exact maps and counts are in `source-provenance-results.json`. [P3, P9]

This audit covers source selection, construction, enumeration, commitments, declared costs and the source-side isolation record. It does not independently certify reader agency, historical image inspection, or the mathematical completeness of the reader investigations; those are separate audits. No native evaluator, constructor, or transport-validator call was made. No historical file was changed. [P9]

## Recorded ordering of decisions

All times are UTC on 2026-12-05. The verifier checks their strict order and verifies the hashes attached to the freezes and commitments. [P1–P5, P9]

| Event | Recorded time |
|---|---|
| Method, request and source-contract freeze | 18:09:33.158670 |
| Candidate considerations, selected definitions, natural enumerations and anticipated mathematics recorded | 18:14:50.765682 |
| Construction/interface planning recorded, still zero instantiated tables | 18:17:52.559915 |
| Native generation begins | 18:18:00.683196 |
| Native generation ends | 18:18:00.691021 |
| Source commitment begins | 18:20:38.802898 |
| Source work marked complete | 18:21:46.779488 |

The actual first native request of each of `reader_a`, `reader_b`, `comparison_a` and `comparison_b` is later than source completion. The committed construction snapshot is an exact prefix of the later construction log. All 13 files in `sources/COMMITMENTS.json` match their committed sizes and SHA-256 hashes; the manifest's own hash, the pre-source freeze, and the later `READY.json` hashes also match. [P1–P5, P9]

These timestamps and hashes provide a coherent retrospective audit trail. They are not independent timestamp signatures, and they do not log every file read or every possible action outside the supplied programs. “First two sources retained” is supported by the selection attestation, the single recorded generation event, the constructor's refusal to replace existing outputs, and the surviving commitments. It should not be restated as forensic proof that no unrecorded candidate was ever calculated. [P3–P5, P9]

## What was selected, considered and anticipated

The source chooser selected `F_3[t]/(t²+1)` with addition and multiplication for A, and the nine `3 × 3` matrix units with an absorbing zero and multiplication for B. The independent verifier reconstructs all **262** stored operation cells directly from these formulas: **81** A sums, **81** A products and **100** B products. The rebuilt values match every committed cell and the disclosed label maps. [P3–P5, P9]

The record also preserves symbolic consideration of an affine quasigroup on twelve residues, dihedral groups of orders ten and twelve, a nine-element rectangular band, an affine transformation candidate on the three-element field, a nine-element dihedral quandle and the twelve-element divisor lattice of 72. None is recorded as instantiated. The affine-quasigroup note records a failed contemplated idempotence condition: its proposed coefficients sum to zero modulo twelve, not one. The separate affine-monoid count error is identified above. [P3]

The source chooser was **not blind to the source families or their elementary mathematics**. Before table generation it explicitly anticipated:

- A's field structure, characteristic three, multiplicative inverses, and coefficient formula using `t²=2`.
- B's associativity, absorbing zero, diagonal idempotents, off-diagonal square-zero elements, middle-index composability, and unique inverse obtained by transposing indices.

These are documented symbolic consequences of the chosen definitions. The recorded zero count for “property searches” describes the absence of an empirical table search or scoring operation; it does not mean zero prior mathematical recognition. A claim of “no source-family anticipation” would contradict the source record. The source contract prohibited selecting a target reader theorem or scoring sources by a desired outcome; it did not prohibit knowing the mathematics of a definition one selects. [P2–P4]

The coordinator's access checkpoint separately discloses recognition of A's field axioms and speculation that B might be a small matrix-unit semigroup. It states that the B speculation was not relayed to B's author or investigators. That non-transfer statement remains a procedural attestation; the source files alone cannot establish absence of an unlogged communication. [P7]

## Native order is a substantive disclosed condition

Neither source used random labels or a random identifier permutation. A uses `a_(3b+a)` for `a+bt`. B places zero first and then uses row-major matrix-unit indices. These maps are fixed before generation and reproduced by the independent script. Claims of randomized labels, arbitrary enumeration, or robustness under all identifier permutations would be unsupported. [P3–P5, P9]

The actual initial allocations meet these natural orders in consequential ways:

| Source | Frozen author rule | Actual native effect of that order |
|---|---|---|
| A | Fix the first and middle labels, `a0` and `a4`, for each binary operation | `a0` is zero; `a4=1+t` has eight distinct nonzero powers. Its complete multiplication slice therefore exposes every nonzero name in one orbit. |
| B | Fix each of the first two labels, `b0` and `b1`, with both argument positions varying | `b0` is absorbing; `b1=E_11` is a nonzero idempotent. Its row and column provide the two three-element principal image sets used later. |

The A anchor orbit and both actual request allocations are checked directly against the committed data in the independent script. The authors describe their allocation rules as input-only and fixed before values; the data are consistent with that account. The source chooser's natural enumeration nevertheless helped determine the opportunities delivered. The result is evidence for these two naturally enumerated applications, not a test averaged over permutations or arbitrary anchor choices. The source record's statement that no “downstream ... ordering” was selected must be read with its explicit native-enumeration choices; an unqualified statement that no order was chosen would be false. [P3–P6, P9]

## Cost accounting

The retained cost report distinguishes table generation, interface testing, source preparation and unmeasured model work. Its numeric fields agree with the corresponding committed files, construction events and custodian transport ledger. [P4–P5, P8–P9]

| Measure | Audited value | Scope |
|---|---:|---|
| Native operation cells generated | 262 | Complete A and B formulas evaluated by the constructor |
| Recorded generation wall interval | 7,900,283 ns | Instrumented Python construction interval |
| Recorded generation CPU interval | 3,358,377 ns | Instrumented process CPU interval |
| Peak traced Python allocation | 31,471 bytes | `tracemalloc` result, not total process or system memory |
| Interval from first persisted selection record to completion | 416.013806 s | Source-side recorded interval; earlier reasoning is excluded |
| Custodian transport invocations | 5 | Separate construction-time role |
| Custodian transport attempts | 258 | Includes rejected and denied submissions |
| Custodian transport charged submissions | 256 | Combined across A and B for that role |
| Successful transport records | 3 | Two distinct cells; one repeated successful cell |
| Post-limit denials | 2 | No value returned |

The transport ledger has 252 `unknown_operation` results and one `invalid_batch` result in addition to the three successes and two denials. Its entry hashes, previous-entry chain, quota sequence and final hash verify. The five recorded invocation intervals sum to **27,028,671 ns**; the surrounding transport-validator interval is **202,498,298 ns**. These are different measured intervals and should not be equated. [P8–P9]

“No native requests before the investigations” would be false: the custodian made the separately charged transport calls after committing the sources. The narrower statement that the custodian supplied zero native values to investigative roles before their recorded starting acquisitions is consistent with the preserved ledgers and `READY.json`. Constructor cell generation, custodian transport calls, reader acquisitions, cached operations, rendering and later audits must remain separate cost categories. [P4–P5, P8–P9]

The report expressly excludes model reasoning before the first persisted record, model tokens and inference compute, and transport overhead outside its measured process intervals. Neither the millisecond constructor interval nor the approximately seven-minute recorded preparation interval is a bound on total intellectual effort, total elapsed project work, or reader discovery time. [P8]

## Permitted final claim

The source-side evidence supports: **two definitions selected by the separate source custodian within the frozen scope were retained without a recorded post-generation replacement, with input-only author allocations and explicit natural-order and prior-recognition disclosures.** This is procedural separation, not statistical independence of source draws. The record does not support blind source-family selection, randomized identifiers, an exhaustive account of unobservable effort, an empirical speed advantage, or a security-enforced separation of participants. The affine-candidate rationale should remain disclosed as a nonfatal historical error. [P1–P9]

## Evidence and reproduction

- **P1:** [Pre-source freeze](../evidence/pre-source-freeze.json), [request](../REQUEST.md), [method](../DESIGN-METHOD.md).
- **P2:** [Source contract](../SOURCE-CONTRACT.md).
- **P3:** [Selection chronology](../custodian/selection-chronology.jsonl), [construction notes](../custodian/construction-notes.md).
- **P4:** [Constructor](../custodian/build_sources.py), [label mappings](../custodian/mappings.json), [construction events](../custodian/construction-events.jsonl), [committed construction snapshot](../custodian/construction-events.initial.jsonl).
- **P5:** [Commitments](../sources/COMMITMENTS.json), [commitment anchor](../sources/COMMITMENTS.sha256), [ready record](../sources/READY.json), [sealing program](../custodian/seal_sources.py).
- **P6:** [A design rationale](../instrument-a/DESIGN.md), [A initial requests](../instrument-a/initial-requests.json), [B design rationale](../instrument-b/DESIGN-RATIONALE.md), [B initial requests](../instrument-b/session/initial-requests.json).
- **P7:** [Coordinator access checkpoint](../evidence/COORDINATOR-ACCESS.md).
- **P8:** [Costs and completion](../custodian/costs-and-completion.json), [transport report](../custodian/transport-validation/report.json), [transport program](../custodian/verify_interface.py), [invocation records](../custodian/interface-events.jsonl).
- **P9:** [Independent verifier](verify_source_provenance.py), [machine results](source-provenance-results.json). The machine results give the exact custodian ledger counts and first investigative request times.

Run from any directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/review/verify_source_provenance.py
```

This invocation reads committed and retained data, independently rebuilds the formulas, verifies the source-side hashes and accounting, enumerates the rejected affine candidate, and writes only the review result file. It performs no native query. [P9]
