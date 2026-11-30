# Prospective blind transfer 06: tetrahedral quandle

## Result

The unchanged engine produced four views, of which two qualify under its existing criterion. The isolated checker accepted the result. All 549 precommitted assignments agree exactly in each of the three operation-preserving views: 1,647 checked scene answers. The fourth view supports none of the 12 tasks.

The transfer is partial. The two qualifying views enforce bijectivity of the maps L_x(y) = x ▷ y. The defining quandle axiom concerns the maps R_y(x) = x ▷ y; that property is detected but remains external. Idempotence also remains external. Right self-distributivity is evaluated correctly as a task but has no structural detector or law-ledger entry. Consequently neither qualifying grammar forces the three defining quandle axioms.

## Prospective protocol

- Frozen aggregate SHA-256: `901958988d91dc07bc59ae76377dbb9f8aa163dfe72dceea6d72fe00769154ca`.
- Freeze created: `2026-11-30T21:22:45.459594+00:00`; 38 files.
- Subject selection saved: `2026-11-30T21:28:39.232527+00:00`, in `transfer_selection_06.md`.
- Input and exact answers committed: `2026-11-30T21:30:07.582366+00:00`, in `transfer_06_artifacts/precommit.json`.
- Independent raw-AST validation completed: `2026-11-30T21:30:52.604489+00:00`.
- First and only synthesis started: `2026-11-30T21:30:52.832088+00:00`.
- Isolated checker completed successfully: `2026-11-30T21:30:53.136083+00:00`.
- Freeze verification after execution completed: `2026-11-30T21:30:53.182420+00:00`, unchanged.

Only `SCHEMA.md` and `freeze.json` were read before subject selection. No implementation or output was inspected before the subject, input, and exact expected answers were fixed. Source inspection followed the recorded run. The other blind trial was neither read nor communicated to this agent; only its category family was excluded in advance. No subject switch, input revision, policy edit, source edit, failed synthesis attempt, or failed checker attempt occurred.

Input SHA-256: `7607b801753a39ebb5139fd1a869c2123c5136418e6bdc001a176aa34397f8c3`.
Expected-answer SHA-256: `8efea8973d8bc7e3c2a39fbe2b067ac668f19ad38c6f4476148b8f49e1c9b3a7`.

## Fixed mathematical subject and raw encoding

Let C be the conjugacy class of (0 1 2) in the even permutations of {0,1,2,3}. Define x ▷ y = y⁻¹xy, with composition applied right to left. The supplied algebra has the four elements of C and this binary operation. The defining group and its multiplication table are not supplied. The complete permutation construction and all exact oracle answers are in `transfer_06_artifacts/encode.py` and `expected_answers.json`.

The raw JSON has exactly the four permitted keys. It supplies one four-element sort, no relations, one total binary operation with 16 entries, and 12 formal typed tasks. All identifiers are opaque. There are no theory tags, layout selectors, coordinates, proof hints, or subject descriptions in that JSON. The canonicalization bound is 4! = 24 candidates. This subject is a quandle; it has no two-sided identity and is not the supplied group or a loop.

The resulting canonical element order maps 0,1,2,3 to the original labels `w8,q2,b5,n7`. The full operation is:

| ▷ | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 0 | 0 | 2 | 3 | 1 |
| 1 | 3 | 1 | 0 | 2 |
| 2 | 1 | 3 | 2 | 0 |
| 3 | 2 | 0 | 1 | 3 |

## Every precommitted task and its measured observation cost

All results below were fixed before engine execution. The two table views have identical costs. Each translation-matching cost is twice its table cost. The fixed observation model charges one table-cell observation versus two matching observations per operation application, does not cache repeated probes, and evaluates every quantified assignment even after a decisive witness. These are model costs, not measured human performance.

| Task | Exact predicate or output | Cases | True / false | Table total / worst probes | Matching total / worst probes |
|---|---|---:|---:|---:|---:|
| `s0` | Binary quandle operation. | 16 | 16 element outputs | 16 / 1 | 32 / 2 |
| `s1` | Idempotence. | 4 | 4 / 0 | 4 / 1 | 8 / 2 |
| `s2` | For every right argument and target there is exactly one left preimage. | 16 | 16 / 0 | 320 / 20 | 640 / 40 |
| `s3` | Right self-distributivity: (x ▷ y) ▷ z = (x ▷ z) ▷ (y ▷ z). | 64 | 64 / 0 | 320 / 5 | 640 / 10 |
| `s4` | Associativity comparison. | 64 | 16 / 48 | 256 / 4 | 512 / 8 |
| `s5` | Commutativity comparison. | 16 | 4 / 12 | 32 / 2 | 64 / 4 |
| `s6` | Involutivity comparison: R_y squared fixes x. | 16 | 4 / 12 | 32 / 2 | 64 / 4 |
| `s7` | Every right translation has order dividing three. | 16 | 16 / 0 | 48 / 3 | 96 / 6 |
| `s8` | Existence of a two-sided identity. | 1 | 0 / 1 | 32 / 32 | 64 / 64 |
| `s9` | Cyclic crossing equations x ▷ y = z, y ▷ z = x, z ▷ x = y. | 64 | 16 / 48 | 192 / 3 | 384 / 6 |
| `s10` | Mediality: (x ▷ y) ▷ (z ▷ w) = (x ▷ z) ▷ (y ▷ w). | 256 | 256 / 0 | 1536 / 6 | 3072 / 12 |
| `s11` | The right translation R_y fixes exactly y. | 16 | 16 / 0 | 16 / 1 | 32 / 2 |

The 16 solutions to `s9` consist of four constant triples and 12 nonconstant triples. The complete ordered answer arrays, including all false assignments and every operation result, are retained in `expected_answers.json`; the independent comparison maps the canonical element IDs back to the precommitted labels before comparison.

## Every generated view

| ID | View | Qualifies | Retained answers | Absorbed law | Collapsed pairs | Omitted entries | Marks | Proper crossings | Node-edge hits |
|---:|---|---|---|---|---:|---:|---:|---:|---:|
| 0 | `raw_table` | false | 549 / 549 | none | 0 | 0 | 16 | 0 | 0 |
| 1 | `latin_table` | true | 549 / 549 | row_bijective | 0 | 0 | 16 | 0 | 0 |
| 2 | `translation_matching` | true | 549 / 549 | row_bijective | 0 | 0 | 432 | 284 | 32 |
| 3 | `sign_rail` | false | 0 / 549; all unsupported | none | 6 | 16 | 1 | 0 | 0 |

- `raw_table`: exact table, no enforced operation law, no information loss. Total probes over the precommitted workload: 2,804.
- `latin_table`: each row is generated by a deletion-permutation/Lehmer code. Its grammar enforces row bijectivity. Its label does not imply that its grammar enforces column bijectivity. Total probes: 2,804.
- `translation_matching`: the same row-permutation code rendered as left-translation matchings. It enforces the same row law and has the same exact algebra, with 5,608 total probes.
- `sign_rail`: one false associativity flag. Its focus omits the sort and operation, collapsing six distinct element pairs and omitting all 16 operation entries. Every requested task is unsupported. The null task costs are not measured zero costs; comparisons substitute zero lower bounds on the probe axes while charging unsupported cases.

Additional geometric quantities are:

| ID | Grid alignment pairs | Reflection matches | Translation matches | Crossing-free reach pairs | Coincidences | Enclosure pairs | Convex regions | Compactness sum | Forced-crossing lower bound |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 0 | 48 | 4 | 4 | 0 | 0 | 0 | 0 | [0, 1] | 0 |
| 1 | 48 | 4 | 4 | 0 | 0 | 0 | 0 | [0, 1] | 0 |
| 2 | 544 | 224 | 168 | 20 | 0 | 0 | 0 | [0, 1] | 0 |
| 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | [0, 1] | 0 |

For these non-graph views the forced-crossing value is the policy’s universal zero lower bound; it is not a computed minimum crossing count for the matching drawing. The complete SVG and scene JSON for each view are in `results/transfer_06`.

## Complete detected-law ledger

The detector examined all 15 partitions of the four-element set. Exactly the universal and equality equivalence relations are operation congruences; there is no nontrivial product decomposition in the catalogue. A separate partition enumerator in `validate_results.py` confirmed these findings. The operation detector also reports totality and both translation tables.

`E` means external, `A` means absorbed by the deletion-permutation proof rule, and `O` means omitted. These are all 12 input-obligation entries emitted for each view:

| Ledger entry | Holds on input | Raw table | Latin table | Translation matching | Sign rail |
|---|---|---|---|---|---|
| `associative` | false | E | E | E | O |
| `column_bijective` | true | E | E | E | O |
| `commutative` | false | E | E | E | O |
| `congruence_catalogue_complete` | true | E | E | E | O |
| `idempotent` | true | E | E | E | O |
| `nontrivial_product_exists` | false | E | E | E | O |
| `operation_translation_compositions_exact` | true | E | E | E | O |
| `operation_translation_tables_exact` | true | E | E | E | O |
| `product_catalogue_complete` | true | E | E | E | O |
| `row_bijective` | true | E | A | A | O |
| `translation_closure` | false | E | E | E | O |
| `two_sided_identity` | false | E | E | E | O |

The raw table’s focused external-law list is associativity, column bijectivity, commutativity, idempotence, row bijectivity, translation closure, and existence of a two-sided identity. The two qualifying views remove only row bijectivity from that external list and record it as absorbed. The sign rail has no focused absorbed or external laws; all global obligations are omitted. The complete records, scopes, proof rules, and admitted-state witnesses are copied without filtering to `transfer_06_artifacts/law_ledgers.json`.

The `translation_closure` field tests the exact equation L_a ∘ L_b = L_(a▷b). It is false here. It does not test the quandle equation R_z(x▷y) = R_z(x)▷R_z(y). The associativity counterexample is `(a,b,c)=(0,0,1)`, with `(a▷b)▷c=2` and `a▷(b▷c)=3`; the translation-closure counterexample records the reversed sides, 3 and 2.

### Legal encodings that violate the selected theory

The raw-table ledger admits witnesses violating row bijectivity, column bijectivity, and idempotence. It excludes none of these violations. Each qualifying view excludes a row-bijectivity violation, but admits the listed column-bijectivity and idempotence violations. The sign rail lists no admitted or excluded focused illegal states.

The two qualifying views’ existing admitted mutation changes the first Lehmer row from `[0,1,1,0]` to `[1,1,1,0]`. It therefore decodes to first operation row `[1,2,3,0]`; the other rows stay as in the table above. This legal row-permutation encoding is not a quandle:

- Each row remains a permutation.
- The first column has repeated value 1, so a right translation is not bijective.
- `0▷0=1`, so idempotence fails.
- Right self-distributivity fails on 27 of 64 triples. At `(0,0,0)`, its left and right sides are 3 and 1.

These assertions were computed independently from the admitted Lehmer code, without importing the frozen implementation, and saved in `admitted_nonquandle_states.json`. They establish a failure of structural enforcement, despite correct answers on the supplied input.

## Every comparison front

The following front sets and dominance relations are identical for each of `s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11`. IDs refer to the four views above.

| Mode | Unrestricted front | Task-feasible front | Feasible qualifying front | Dominance pairs | Strict improvement on every axis |
|---|---|---|---|---|---|
| Sequential | {0,1,3} | {0,1} | {1} | 0 dominates 2; 1 dominates 2 | none |
| Joint geometry and probes | {0,1,2,3} | {0,1,2} | {1,2} | none | none |

The raw and Latin tables tie on every measured axis. The matching view uses twice as many probes, so both table views dominate it in the sequential comparison. It remains on the joint front because the existing policy maximizes its larger reflection, translation, alignment, and crossing-free-reach counts while minimizing its larger mark, crossing, and hit counts. No scalar preference chooses between those tradeoffs. The sign rail survives unrestricted fronts because its unsupported probe axes use zero lower bounds, but is absent from every feasible front.

All 24 per-task mode records, including their declared axes, are in `transfer_06_artifacts/all_fronts.json`; the full vectors remain in the bundle and checker result.

## Unsupported tasks and missed structure

No task is unsupported by scenes 0, 1, or 2. All 12 tasks and all 549 assignments are unsupported by scene 3.

The defining quandle structure is not absorbed: idempotence and right-translation bijectivity are external, and right self-distributivity is absent from the detector’s vocabulary and from every law ledger. The additional medial identity, order-three right translations, and unique fixed-point property are also present only as correctly evaluated tasks. Neither qualifying view supplies a crossing/rewrite calculus or a structural explanation for the 16 cyclic coloring solutions. These are limitations of this frozen system on this fixed subject, not task-answer errors.

The trial demonstrates transfer of a generic row-permutation encoding to a new finite algebra, together with exact formal task evaluation. It does not demonstrate discovery or enforcement of the quandle axioms. One independently selected four-element example is the scope of this trial.

## Reproduction and retained evidence

Run from the `q55r2` directory:

```sh
python freeze.py verify freeze.json
python transfer_06_artifacts/encode.py
python synth.py inputs/transfer_06.json results/transfer_06
python -I checker.py inputs/transfer_06.json results/transfer_06/bundle.json observations.json
python transfer_06_artifacts/validate_results.py
python freeze.py verify freeze.json
```

`encode.py` refuses to overwrite any different committed input or answer file. `validate_results.py` checks the commitment hashes, aligns canonical assignments with original labels, verifies every supported answer, confirms the isolated checker’s recomputation, independently enumerates the congruences, and validates the admitted nonquandle states.

Artifacts: `transfer_selection_06.md`; `inputs/transfer_06.json`; `transfer_06_artifacts/encode.py`; `expected_answers.json`; `expected_summary.json`; `precommit.json`; `validate_precommit.py`; `precommit_validation.json`; `execution.json`; `checker_result.json`; `validate_results.py`; `validation_results.json`; `law_ledgers.json`; `all_fronts.json`; `admitted_nonquandle_states.json`; and all four SVG/JSON view pairs plus `bundle.json` in `results/transfer_06`.
