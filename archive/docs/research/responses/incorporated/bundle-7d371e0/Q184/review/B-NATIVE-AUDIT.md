# Independent audit of the two completed B encounters

## Decision and scope

**The B native mathematics, acquisition accounting, retained figure states, and pre-question delivery pass the checks described below.** The record supports a distinct reader choosing and completing an inquiry with comparison and tracing actions supplied by the author before question selection. The contribution is operational: the author supplied the two argument-position views, juxtaposition, complete-record copies, identity traces, and acquisition through those traces. The reader supplied the inverse-semigroup recognition, factorization question, coordinates, algebra, ideal/congruence proofs, and verification code. The reader did not create a replacement renderer or a new decisive graphical convention. [Delivered instructions](../instrument-b/README.md); [frozen rationale](../instrument-b/DESIGN-RATIONALE.md); [reader result](../reader-b/RESULT.md); [action log](../instrument-b/session/actions.jsonl).

**The structural predictions were not logically underdetermined.** The initial 36 cells and public laws already imply the ten-element matrix-unit semigroup, unique factorization, and the ideal/congruence classifications. They leave exactly 48 distinct *labeled* multiplication tables. The first acquired cell, `b2*b4`, selects one of two inverse pairings. This is a genuine distinction between compatible labeled tables and contributes to the exact native-name coordinate construction. Subsequent observations determine unresolved factor labels; they do not distinguish matrix-unit structure from a law-satisfying alternative structure. The reader explicitly avoids asserting such structural alternatives, and the comparison supplies a valid completeness proof. [Reader chronology §§2–4](../reader-b/chronology.md); [comparison pre-followup proof](../comparison-b/02-structural-proof-before-followup.md); [independent results](b-independent-results.json).

This audit does not establish a speed advantage, a discovery probability, causal necessity of the figure, or an advantage over an ordinary table. The independently completed comparison obtains the whole table with 40 requests against the reader's 44. Both had identical initial evidence and unrestricted ordinary algebra. The two inquiries have different additional targets. Source-choice and cross-source transfer conclusions require the separate provenance and A audits. [Comparison contract](../COMPARISON-CONTRACT.md); [comparison result](../comparison-b/README.md).

No historical artifact was changed and no native evaluator was called. The main independent checker reads the released B table directly and imports neither investigator's code. Its congruence check enumerates every equivalence relation on the ten-element set, rather than repeating the reader's generated-pair algorithm. The audit initially excluded all A reader/comparison artifacts and the private A table; subsequent A release is handled separately.

## Reproduction and independently checked facts

Run from any working directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/review/verify_b_independently.py
python /workspace/scratch/9c08d122ac26/q184v4/review/replay_b_selected_frames.py
```

The complete code is [verify_b_independently.py](verify_b_independently.py), with [machine results](b-independent-results.json). The independent checks establish:

| Check | Result |
|---|---|
| B encounter seal | All 196 recorded artifact hashes agree. |
| Native commitment | `custodian/native-B.json` matches committed SHA-256 `ea0ecdcc7db288f17e8559fc592b1d921ddc82e219618bea7378e484e3834459`. |
| Literal evidence | Every acquired reader and comparison value agrees with that committed table. |
| Native laws | All 1,000 associativity triples, absorption, ten inverse existence/uniqueness conditions, and ten cubic-law conditions pass. |
| Whole-table conclusions | Both independently produced 100-cell tables equal the committed table exactly. |
| Reader derivation certificates | All 100 products have valid certificates using acquired equalities and associativity; no certificate silently reads an unacquired equality. |
| Ideals | All 1,023 nonempty subsets checked; exactly `{b0}` and the full set qualify. |
| Congruences | All 115,975 equivalence relations checked; exactly equality and the universal relation qualify. |
| Faithful partial-bijection realization | All 100 products preserved by the ten distinct maps on three states. State sets of sizes 0, 1, 2 admit respectively 1, 2, 7 partial bijections, so fewer than three states cannot suffice. |
| Model witnesses | All 48 constructed tables satisfy every public law and initial equality; they are distinct and equal the comparison's recorded family. |
| Historical display semantics | All 26 frames agree with reconstructed action states, snapshot hashes, printed ordered records, known-result endpoints, and unknown-cell stubs. |
| Selected exact pixel reproduction | Frames 0001, 0008, 0009, 0022, 0024, 0026 replay to byte-identical SVG and PNG files. |

Pixel reproduction results and commands are retained in [b-offline-replay-results.json](b-offline-replay-results.json). Replayed files are separate review outputs. All mathematical counts in this report are reproduced by the independent checker.

## Native mathematical result

Write `xy=compose(x,y)`, with the first argument as table row. The checked coordinate array is

| | Column 1 | Column 2 | Column 3 |
|---|---|---|---|
| Row 1 | b1 | b2 | b3 |
| Row 2 | b4 | b5 | b6 |
| Row 3 | b7 | b8 | b9 |

If `E(i,j)` denotes the native name in that array, then `E(i,j)E(k,l)=E(i,l)` when `j=k`, and `b0` otherwise; `b0` is absorbing. The idempotents are `b0,b1,b5,b9`. The inverse pairs are `b2↔b4`, `b3↔b7`, `b6↔b8`, with the idempotents self-inverse. There is no identity. The reader's unacquired product predictions are correct: `b6*b8=b5`, `b8*b6=b9`, `b6*b6=b0`. [Independent native results](b-independent-results.json).

The reader's elementary proofs of the two ideal and two congruence classifications are valid. A nonzero ideal element `E(i,j)` yields every `E(p,q)` by multiplication on the left by `E(p,i)` and on the right by `E(j,q)`. A congruence relating a nonzero element to zero therefore relates every element to zero. If it relates distinct `E(i,j)` and `E(k,l)`, multiplying by `E(i,i)` and `E(j,j)` preserves the first and annihilates the second. This reduces to the previous case. These arguments use the proved product rule; the exhaustive native checks independently agree. [Reader proof](../reader-b/RESULT.md); [independent checker](verify_b_independently.py).

## Completeness of the 48-model claim

The program checks the 48 explicit constructions. **The upper bound of 48 is supplied by the following algebraic argument, not by an unrestricted search through all possible 100-cell tables.** This distinction is correctly stated by the comparison investigator. [Structural proof](../comparison-b/02-structural-proof-before-followup.md); [initial check scope](../comparison-b/initial-check-results.json).

The complete initial zero row/column prove that `0=b0` absorbs. Put `e=b1`, `R=eS\{0}={e,b2,b3}`, and `L=Se\{0}={e,b4,b7}`. The initial records also calculate `eSe={0,e}`. Let `x†` be the unique element satisfying `xx†x=x` and `x†xx†=x†`; uniqueness makes inversion involutive.

For `r∈R`, `er=r`. If `y=r†`, then `ye` satisfies both inverse equations for `r`, so uniqueness gives `y=ye`; thus `y∈L`. The nonzero product `ry` is fixed by multiplication by `e` on both sides, so `ry=e`. Inversion injects the three-element set `R` into the three-element set `L`, hence bijects them. It fixes `e`, leaving exactly two pairings of `b2,b3` with `b4,b7`.

Index `R` as `r0=e,r1=b2,r2=b3`, and put `li=ri†`. Each `ri lj` belongs to `{0,e}`. If it is `e`, the two inverse equations show that `ri` is the inverse of `lj`; uniqueness forces `i=j`. Thus `ri lj=e` exactly for `i=j`, and is zero otherwise.

Set `aij=li rj`. Multiplying `aij` on the left by `ri` and on the right by `lj` yields `e`, so `aij≠0`. Applying those same multipliers to an equality `aij=akl` forces `i=k` and `j=l`. Consequently the nine `aij` are distinct and exhaust the nonzero native names. Associativity yields the matrix-unit rule. Only the two inverse pairings and the `4!` assignments of the four remaining native names remain free.

Conversely each such assignment satisfies all initial records and laws, as checked independently. The pairing is recoverable from inversion and each remaining label is recoverable as a factor product; distinct assignments therefore define distinct labeled tables. This proves exactly `2·4!=48`. The cubic law is not needed for the upper-bound proof, although every constructed model satisfies it. There is no missing extra-semigroup-structure case in this argument.

## What the reader's predictions actually test

| Prediction or test | Correct logical status at that point |
|---|---|
| Nine distinct nonzero `U*V` results and a bijective `V*U` matching | Already follows from the initial laws and 36 cells by the preceding proof; the reader had not completed that proof. |
| First `b2*b4` lies in `{b0,b1}` | Already follows even from the initial slices and associativity, as the reader records. |
| Actual first response `b2*b4=b1` | Selects 24 of the 48 compatible labeled tables. The alternative value `b0` has 24 explicit witnesses. No asymmetric guess was claimed. |
| After that response: `b3*b7=b1`, `b2*b7=b0`, `b3*b4=b0` | Holds in all 24 remaining compatible tables. The three requests corroborate an implication. |
| Four factor results exhaust `b5,b6,b8,b9` without repetition | Holds in all 24 remaining tables. Their assignment to particular products still varies. |
| First three acquired factor labels `b5,b6,b8` | Reduce the remaining tables successively from 24 to 6 to 2 to 1. |
| Last factor result `b7*b3=b9` | Already follows after those three labels are acquired. |
| Final complete table and ideal/congruence predictions before the offline check | A proof/computation obligation, not a test between law-satisfying opposed structural possibilities. |

The actual reader query sequence gives survivor counts `48,24,24,24,24,6,2,1,1`. The comparison's four follow-up requests give `48,24,6,2,1`. These counts are independently recalculated from all 48 witnesses. None of the original reports claims query optimality. [Independent results](b-independent-results.json); [reader chronology](../reader-b/chronology.md); [comparison result](../comparison-b/README.md).

The first matching distinction is consequential because it determines the inverse pairing needed for an exact coordinate bijection. The figure action that selects and queries that unresolved composition was already delivered. The mathematical structural classification remains the reader's work; the graphical trace does not apply associativity or prove an inverse equation.

## Handoff, initial pixels, and actions actually performed

The retained times have the following order. Hashes bind the referenced bytes; these timestamps are local procedural evidence, not independent time signatures. [Machine chronology](b-independent-results.json).

| UTC on 2026-12-05 | Event |
|---|---|
| 18:09:33 | Method and source contract frozen. |
| 18:20:38 | Native commitments created. |
| 18:23:11 | B author code, instructions, rationale, initial state and input list frozen. |
| 18:23:19 | Initial 36 cells acquired, initial frame rendered and sealed. |
| 18:24:13 | Author handoff, after layout-only inspection. |
| 18:27:03 | Reader handoff sealed with initial PNG and invitation hashes. |
| 18:28:16 | Reader records initial fixed-set observation and specialist recognition. |
| 18:29:33–34 | Reader records question and first prediction. |
| 18:29:35–36 | Frames 0007–0008 copy `b1*b2=b2` and follow its result into unknown `b2*b4`. |
| 18:29:43 | `observe-follow` acquires `b2*b4=b1`. |
| 18:30:33 | Seven-cell prediction recorded before acquisition. |
| 18:30:37 | Seven cells acquired with `observe-file`; frame 0022 displays them. |
| 18:31:38 | Complete-table/ideal/congruence prediction recorded. |
| 18:34:11 | Completed proof-check conclusion recorded. |
| 18:36:58 | Both B encounters sealed for audit. |

I inspected the historical initial PNG and frames 0008 and 0022. The initial frame prints all four complete slices with ordered arguments and visible result names. The different three-name fixed sets are visible without a later coordinate convention. Frame 0008 preserves the copied source and unknown destination with exact result-to-argument identity. Frame 0022 displays the matching columns and factor rows, with the selected inputs emphasized. The independent semantic checker confirms every historical frame's records and endpoints; six pixel replays are byte-identical. [Initial frame](../instrument-b/session/frames/frame-0001.png); [before first test](../instrument-b/session/frames/frame-0008.png); [factor test](../instrument-b/session/frames/frame-0022.png).

The reader reports seeing the initial PNG before raw values and no external lookups or private-table access. The supplied invitation requires that order. The retained artifacts attest it; they are not a file-access monitor. The final `chronology.md` is a later narrative, while the question, observations, recognition, predictions, and conclusions also exist as earlier timestamped action annotations and immutable-frame snapshots. Do not describe the final prose file itself as an independently timestamped live transcript. [Invitation](../reader-b/INVITATION.md); [chronology](../reader-b/chronology.md); [action log](../instrument-b/session/actions.jsonl).

For the comparison, local mtimes place the initial table at 18:27:48, frozen inquiry at 18:29:32, proof at 18:31:13, witness models at 18:32:04, and follow-up requests at 18:32:11. The native ledger records the four follow-ups at 18:32:11. These agree with the reported order. The proof and witness files were sealed at encounter completion, not by a separate externally authenticated pre-query timestamp. That is an evidential limit, not a detected chronology contradiction.

## Accounting and discrepancies

The actual authoritative ledgers are:

- Reader: [fdb1acd08f01d972bebf67145a1cdce6a0f236266d456deba7b4e344d1930707.jsonl](../custodian/ledgers/fdb1acd08f01d972bebf67145a1cdce6a0f236266d456deba7b4e344d1930707.jsonl).
- Comparison: [9c3f46eac812d89a6ad81cbb9a0b7a425cf0e26502cac1f5fd9a8b57b518a36e.jsonl](../custodian/ledgers/9c3f46eac812d89a6ad81cbb9a0b7a425cf0e26502cac1f5fd9a8b57b518a36e.jsonl).

Every entry hash, previous-entry hash, attempt index, source-table hash, request, response hash, invocation identifier, and returned accounting total agrees. Reader batches are `36+1+7=44`, leaving 212; comparison batches are `36+4=40`, leaving 216. All submissions are successful and distinct. Neither complete role ledger records A submissions, repeats, or errors. Reader observation commands have no logged cache-served acquisitions. [Independent ledger results](b-independent-results.json).

Three concrete discrepancies must remain visible:

1. **Wrong ledger basenames in the release note.** `evidence/b-encounters-sealed.json` names `custodian/ledgers/reader_b.jsonl` and `comparison_b.jsonl`; those files do not exist. The CLI records role ledgers under SHA-256(role) filenames. The metadata identifies the correct paths above, and their chains verify. This is a documentation/path error, not missing acquisition evidence. The later [ledger index](../evidence/ledger-index.json) supplies the correction while preserving the historical release note; the combined verifier checks its paths, counts and hashes.
2. **`export-copies` does not render.** The README broadly promises a new SVG/PNG for every material action. Frozen code returns after writing and logging exported JSONL; historical action 57 has no new frame. The copies displayed in the existing figure do not change. A subsequent explicit render preserves the final figure. This is a nonessential documentation mismatch, already disclosed by the reader, with no code repair during the trial. A corrected guide must be identified as later documentation.
3. **Comparison read beyond the stated public-schema subsection.** The comparison reports initially printing the whole public schema, including source A's public section, despite the B-only instruction. Its complete native ledger records no A request, and the B proof uses only B information. The overread is a retained procedural deviation; it should not disappear from an isolation claim. The same record retains a failed initial attempt to read nonexistent `comparison-b/COMPARISON-CONTRACT.md`, followed by the correct parent-path read. This path error did not submit a native request. [Frozen comparison inquiry](../comparison-b/01-frozen-inquiry.md).

No failed native action, discarded false prediction, mathematical contradiction, or unrecorded native request is evidenced in the audited B artifacts. Absence of private reads or external consultation remains a procedural attestation. The justified positive claim is delivery of usable comparison and trace operations that a distinct reader used in an independently chosen completed native inquiry. Any stronger claim of structurally open alternatives, diagram superiority, or enforced information isolation would exceed this record.
