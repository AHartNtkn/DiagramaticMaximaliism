# Frozen prospective transfer 05: split retraction category

## Outcome

**Valid blind input; unsuccessful structural transfer.** The frozen synthesizer emitted one empty sign_rail scene, no qualifying scene, and no scene-supported answers for any of the 14 tasks or 239 assignments. The independent checker accepted this accurately reported failure. Acceptance is certificate consistency, not successful synthesis.

An independent standard-library interpreter checked all 239 precommitted expected answers against the raw formal tasks and the canonically renumbered tasks. Both comparisons matched 239/239. There was no encoding correction, subject change, source change, or policy change.

## Chronology and freeze identity

- Freeze creation: 2026-11-30T21:22:45.459594+00:00; 38 files.
- Subject selected: 2026-11-30T21:24:34.707738+00:00, after verification and reading only SCHEMA.md and freeze.json.
- Input, encoder, definition and exact expected answers committed: 2026-11-30T21:27:21.940460+00:00.
- Synthesis and isolated checking ran after that commitment; the freeze then verified unchanged.
- Report written: 2026-11-30T21:30:34.194134+00:00.

Frozen aggregate SHA256: `901958988d91dc07bc59ae76377dbb9f8aa163dfe72dceea6d72fe00769154ca`.

Frozen manifest SHA256: `dc9b1b5ed84a92d263a45d678b556a1bd13edc79554246f1a6519ff318aaf724`.

Input SHA256: `a116dbb3c9375e296c4628cdf81155995458add4d474754a2f620a571e36eb55`.

Expected-answer SHA256: `5887f91f38cb79d28e634ea33f7a5cb0886150cf8f6357c9ba47702b79c6cf88`.

## Subject and input

The category has objects A,B, arrows 1_A,1_B,i:B->A,r:A->B,e:A->A, and equations r after i=1_B and i after r=e, where e differs from 1_A. The encoder calculates composition using functions between A={0,1} and B={0}, with i selecting 0 and r the unique function to B. That realization is provenance only.

The submitted input has two opaque sorts of sizes 2 and 5, no relations, and four opaque operations: source, target, identity, and partial composition. There are 25 defined table rows and 12 undefined composition arguments, giving 37 operation argument slots. The canonical renumbering budget is 2! * 5! = 240. No mathematical subject name, decomposition hint, coordinate, or drawing instruction is supplied to the engine.

The exact abstract definition, opaque label mapping, independent semantic assertions, and task meanings are in provenance.md, independent_definition.json, and encoder.py. The pre-synthesis commitments prove which input and expected answers were fixed before the run.

## All generated families, qualifications, and ledgers

Only the following family was emitted. The bundle records no other scenes.

| Scene | Family | Marks | Qualifies | Absorbed obligations | External obligations | Input obligations | Input enforcement |
|---:|---|---:|---|---:|---:|---:|---|
| 0 | sign_rail | 0 | false | 0 | 0 | 4 | all 4 omitted |

The scene has empty focus lists, no encoded values, and no geometric nodes, cells, edges, or regions. Its single rail pane has no nodes or cells. The illegal-state ledger records zero excluded and zero admitted examples; these zeros are not claims that category axioms were enforced.

| Input obligation | Reported truth | Enforcement |
|---|---|---|
| congruence_catalogue_complete, arrow sort | true | omitted |
| congruence_compatible, proper congruence 0 | true | omitted |
| nontrivial_product_exists, arrow sort | false | omitted |
| product_catalogue_complete, arrow sort | true | omitted |

Thus there are 3 true obligations and 1 false obligation, all omitted, and no absorbed proof rules. The scene's loss vector reports 11 collapsed element pairs and 37 omitted operation entries. The 11 pairs equal the one pair from the two-element sort plus the ten pairs from the five-element sort. The 37 omitted entries include the 12 undefined composition arguments, which are meaningful entries of the partial-table semantics.

## Structural analysis that did succeed

The emitted structural analysis identifies one partial algebra on the five-arrow sort using the partial composition operation. It reports examining all 52 partitions and retaining two congruences: the discrete partition and the proper partition merging 1_A with e while retaining 1_B, i, and r as distinct classes. It emits quotient-operation tables for those congruences. It reports no nontrivial product decomposition.

The structural-count record is exactly: algebras=1, incidences=0, graphs=0, operation_laws=0. The congruence result is an algebraic fact about the partial composition table. It did not yield a qualifying geometric encoding. This report does not reinterpret that fact as successful category-theoretic synthesis.

## Precommitted tasks and actual support

All values listed in expected_tasks.json were derived from finite-function composition before synthesis. The table below gives their independent expected totals. Every emitted-scene task was unsupported, including direct source, target, identity, and composition queries.

| Task | Query | Assignments | Expected true | Expected false | Expected undefined | Scene outcome |
|---|---|---:|---:|---:|---:|---|
| t68 | source of each arrow | 5 | 0 | 0 | 0 | unsupported |
| t23 | target of each arrow | 5 | 0 | 0 | 0 | unsupported |
| t91 | identity of each object | 2 | 0 | 0 | 0 | unsupported |
| t46 | all ordered partial compositions | 25 | 0 | 0 | 12 | unsupported |
| t15 | left identity law | 5 | 5 | 0 | 0 | unsupported |
| t72 | right identity law | 5 | 5 | 0 | 0 | unsupported |
| t34 | composition is defined exactly for matching endpoints | 25 | 25 | 0 | 0 | unsupported |
| t87 | associativity with the declared propagation of undefined results | 125 | 125 | 0 | 0 | unsupported |
| t52 | idempotent arrows | 5 | 3 | 2 | 0 | unsupported |
| t06 | isomorphisms | 5 | 2 | 3 | 0 | unsupported |
| t79 | strict one-sided inverse pairs | 25 | 1 | 24 | 0 | unsupported |
| t41 | nonidentity idempotent arrows | 5 | 1 | 4 | 0 | unsupported |
| t97 | every idempotent splits | 1 | 1 | 0 | 0 | unsupported |
| t28 | every arrow is an isomorphism | 1 | 0 | 1 | 0 | unsupported |

The four direct operation tasks return 25 defined element values and 12 undefined values across their 37 assignments. Every raw-schema and canonical-schema answer matches the precommitted expectation. Those interpreter results are separate from scene execution: the scene returned zero answers.

## Pareto fronts

For each of all 14 tasks, both the sequential and joint comparisons have the same frontier pattern:

| Comparison | Raw frontier | Feasible frontier | Structural frontier | Dominance pairs | All-strict pairs |
|---|---|---|---|---:|---:|
| Sequential | [0] | [] | [] | 0 | 0 |
| Joint | [0] | [] | [] | 0 | 0 |

The raw singleton frontier follows from comparing the sole emitted scene with itself. It does not supply a feasible choice. Each sequential cost vector is `[11,37,N,0,0]`, where N is that task's assignment count. The coordinates mean collapsed pairs, omitted entries, unsupported cases, total probes, and worst probes. The zero probe totals encode absence of supported execution; they are not successful zero-cost answers. Joint cost vectors append five zeros for the geometric cost coordinates; all benefit coordinates are zero, with compactness represented by the exact rational [0,1]. Full per-task vectors are preserved in checker_result.json and bundle.json.

## Domain facts and axioms not detected or enforced

No emitted operation-law record or scene ledger establishes the category laws: identity arrows have the required sources and targets; composition is defined exactly at matching endpoints; the source and target of a composite follow those of its factors; left and right identity equations hold; and composition is associative on composable triples. The partial associativity task independently confirms all 125 triples under the schema's undefined-result semantics, but the emitted scene cannot answer that task.

The output also does not detect or enforce the category-specific structure r after i=1_B, i after r=e != 1_A, the three idempotents, the two isomorphisms, the single strict one-sided inverse pair (r,i), or splitting of every idempotent. These facts hold in the fixed independent model and were specified in the formal tasks where expressible; none receives scene support. The syntactic preservation of those tasks through normalization is not a structural recognition result.

## Evidence and reproduction

- transfer_selection.md: prospective subject choice and selection procedure.
- pre_synthesis_commitment.json: timestamps and input/encoder/expectation hashes.
- encoder.py: complete raw-table encoder and native finite-function assertions.
- expected_tasks.json: all 239 independently expected assignment results.
- checker_result.json: unmodified stdout of the isolated checker command.
- expected_task_validation.json: exact independent comparison, counts, and Pareto-front audit.
- validate_expected.py: complete independent interpreter and audit implementation.
- post_synthesis_freeze_verification.json: unchanged frozen hashes.
- results/transfer_05/bundle.json and 00-sign_rail.json/.svg: complete emitted result.

```sh
python transfer_artifacts/encoder.py
python synth.py inputs/transfer_05.json results/transfer_05
python -I checker.py inputs/transfer_05.json results/transfer_05/bundle.json observations.json
python transfer_artifacts/validate_expected.py
python freeze.py verify freeze.json
```

This prospective trial falsifies an unrestricted claim that the frozen machinery already synthesizes a qualifying structural scene for every valid finite-table subject admitted by its schema. It does not diagnose all possible finite-category encodings, and the input was not altered after this negative result.
