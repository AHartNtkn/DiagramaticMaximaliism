# Q59 resolution — compositional substrate synthesis

**Question:** Q59  
**Dispatch:** Q59-request-01  
**Status:** Closed within the explicit mathematical and executable scope below.  
**Pinned baseline:** `b228ca4f72f51c7c00e1a5df3b0aaa6cd00b42d3`  
**Completion evidence:** [independent full replay](reproduced/replay.json), [verification reports](reproduced/validation.json), and [independent audit](reproduced/independent-final-audit.md).

## 1. Result

The two original failure boundaries are resolved by composition of disclosed primitives. The split-retraction category has three qualifying native views, culminating in a finite-function closure that absorbs composability, endpoint typing, identities, and associativity. The tetrahedral quandle has fifteen native views; an overlay absorbs row bijectivity, column bijectivity, idempotence, and both self-distributive identities simultaneously. These A classifications follow from the syntax of the complete native term, independently of whether the source table satisfies the corresponding predicate. See [PROOFS.md, Theorems 5 and 7–10](PROOFS.md) and the checked [category](reproduced/transfer_05/verification.json) and [quandle](reproduced/transfer_06/verification.json) bundles.

The delivered framework has 32 primitive constructors, three address constructors, 22 disclosed inference rules, and eleven geometric predicates. Fifteen constructors supply the new matching, conjugation, endpoint, overlay, and finite-function compositions. Seventeen transparently expand the retained Q55 grammars. Every retained Q55 table, geometric realization, task cost, and comparison vector is preserved on the seven pinned regression subjects. The old authored layouts remain explicit compatibility candidates; they are no longer opaque primitive operations. See [VOCABULARY.md](VOCABULARY.md), [vocabulary.json](vocabulary.json), and [regressions.json](reproduced/regressions.json).

The independent final replay passed 126 baseline tests, 69 Q59 tests, every development control, the prospective transfer, all 32 primitive ablations, and all 32 certificate forgeries. It checked all 646 E entries against complete counterconfigurations. The final gallery presents 137 views of 25 inputs: 58 new native views and 79 compiled compatibility views. The frozen source is unchanged. These are measured results of this package, not claims about arbitrary synthesis problems. [Replay evidence](reproduced/replay.json); [law-entry counts](reproduced/external_laws.json); [input checks](reproduced/controls.json).

The synthesis search is exhaustive for its disclosed finite productions. It does not enumerate every expression accepted by the primitive interpreter. The universal proof scope, finite search scope, and computational resource limits are stated separately in §9.

## 2. Input semantics and the pinned comparison

The original schema already permits partial and heterogeneous operations, so no new input tags are required. An input has exactly `sorts`, `relations`, `operations`, and `tasks`. A missing operation row denotes undefinedness. Sort, element, operation, relation, and task identifiers are opaque. An equality of two undefined values is true under the inherited task semantics; an undefined value is unequal to a defined element. The blind transfer explicitly tests this distinction. [SCHEMA.md](SCHEMA.md); [CONTRACT.md](CONTRACT.md); [blind answer definitions](blind/selection.md).

Canonicalization exhausts within-sort renumberings and permutations of equal-cardinality sorts. It chooses the least anonymous mathematical data and applies the disclosed task-reference tie rule. Renaming acts by a bijection on the set of trials, which proves invariance of the selected canonical data. The standalone checker verifies the supplied normalization isomorphism; it does not repeat the lexicographic minimization. The invariance suite checks normalized data, primitive terms, geometry, law ledgers and countercodes, production records, quality vectors, and frontiers. [PROOFS.md §9.1](PROOFS.md); [invariance.json](reproduced/invariance.json).

Two differences between the request's prose and the pinned executable are recorded rather than silently normalized:

- The pinned grammar identifiers are `fiber_bundle` and `cut_panel`, corresponding to the request's quotient-fibre and cut-cube descriptions.
- The pinned tetrahedral transfer explicitly asks about right self-distributivity. The request writes the left self-distributive identity. Both identities are tracked separately here.

The original 70 fetched files retain their pinned bytes and individual provenance in [UPSTREAM_MANIFEST.json](baseline/UPSTREAM_MANIFEST.json). The original Q55 source freeze is checked during the final replay. The copied request remains an unchanged historical input; this resolution supplies its closure.

## 3. The disclosed algebra

### 3.1 Constructors and exact typing

| Group | Constructors | Exact role |
|---|---|---|
| Finite bijections | `matching`, `fix`, `family`, `transpose` | Decode bijections from finite syntax; optionally insert a fixed diagonal; index bijections; exchange the two argument roles. |
| Conjugation | `saturate`, `conjugate` | Close a finite set of distinct permutations under conjugation and interpret the induced binary operation. |
| Exact overlays | `overlay` | Require equality of both decoded operations and retain both complete native expressions. |
| Typed endpoints | `quiver`, `pullback`, `mark_units`, `erase_units`, `choose` | Declare arrow endpoints; derive the domain of composable pairs; designate loops; force unit products; choose remaining correctly typed outputs. |
| Finite functions | `functions`, `closure`, `reindex` | Declare typed finite functions, generate their compositional closure and identities, then transport anonymous arrow indices. |
| Compatibility expansion | `cells`, `unordered`, `tensor`, `transport`, `partition`, `fibre`, `ranked_edges`, `reach`, `distinct_masks`, `inclusion`, `upper`, `preimage`, `mirror`, `bit_injection`, `hamming`, `equal_value`, `diagnostic` | Derive the retained table, product, quotient, order, incidence, graph, cut, distance, and diagnostic candidates from disclosed finite operations. |

The three address constructors are `power`, `rectangle`, and `pairs`. Their syntax, typed outputs, interpretation equations, proof effects, countercode strategies, and ablation dependencies are enumerated in [VOCABULARY.md](VOCABULARY.md) and [vocabulary.json](vocabulary.json). Unknown constructor names, unknown fields, and Boolean values in integer positions are rejected.

No source family name or input filename chooses a production. The engine enumerates typed operation and endpoint-role bindings, attempts the declared constructions, and checks exact decoded equality with the bound source data. Homogeneous diagonal laws are excluded for genuinely heterogeneous bindings, even when the sort cardinalities happen to agree. Partial source tables are not silently totalized. An isolated declared endpoint vertex cannot disappear during encoding. [Engine](engine.py); [independent checker implementation](checker_extension.py); [typed edge cases](reproduced/typed_edge_cases.json).

### 3.2 Universal law propagation

For an expression type C, an A entry asserts that every well-formed finite term of type C decodes to a structure satisfying the named law. An E entry supplies another well-formed term of that same parametric type whose decoded structure violates the law. A source predicate's truth value is a separate field. No local rewrite rules are declared, so L is empty.

The essential proofs are these:

1. **Matching families.** A matching decodes to a bijection by construction. If each row of a binary operation is such a matching, the operation absorbs row bijectivity. Inserting the row's own index as a fixed point absorbs idempotence in the homogeneous case. Transposition exchanges the corresponding row and column laws.
2. **Conjugation.** Let S be a finite set of distinct permutations closed under `p q p⁻¹`. Define `p ▷ q = p q p⁻¹`. Conjugation is injective, and an injective self-map of finite S is bijective. The equations `p ▷ p = p` and `p ▷ (q ▷ r) = (p ▷ q) ▷ (p ▷ r)` follow by multiplication and cancellation of permutations. Thus three laws are universal. The permutations generate a finite group; S itself need not be closed under group multiplication.
3. **Endpoint pullback.** The native convention is `C(f,g)=g∘f`: the row arrow is followed by the column arrow. Its domain is exactly the pairs `(f,g)` with `target(f) = source(g)`. A native application address exists only for such a pair. Its chosen result is indexed by the fibre of arrows from `source(f)` to `target(g)`. Composability and endpoint output typing therefore follow from syntax.
4. **Units.** Merely marking a loop as an identity does not force its multiplication laws. `erase_units` instead removes independent choices for unit products and reconstructs their forced outputs. This absorbs identities while leaving associativity external.
5. **Finite-function closure.** Native composition is actual composition of typed functions. Undefined endpoint pairs have no application address. Identity functions and associative composition give all four registered category laws without a category-axiom validator.
6. **Overlay.** Two native expressions may be overlaid only when they decode to the same operation. Every A law proved by either expression then holds. An E witness must satisfy both complete expressions at once. Two unrelated child witnesses do not establish an overlay obstruction.

Theorems 1–10 in [PROOFS.md](PROOFS.md) give the full arguments. The independent checker reimplements decoding, rule application, full countercode validation, geometry, reading, and candidate enumeration rather than importing the producer.

### 3.3 Faithful realization of every admitted finite category

For a finite category with a nonempty vertex sort, and each vertex A, let H_A be the finite set of all arrows whose target is A. For an arrow `f:A→B`, define the function `F_f:H_A→H_B` by `F_f(h)=f∘h`. Every H_A is nonempty because it includes `id_A`. If parallel arrows f and g have equal functions, evaluating them at `id_A` gives `f=g`. Arrows with different endpoint pairs have different function types. This proves faithfulness. The nonempty-vertex convention matches the declared input/native types; an empty category is outside those admission rules.

Moreover, `F_g ∘ F_f = F_(g∘f)` and `F_(id_A)` is the identity function on H_A. Consequently the generated finite-function subcategory is isomorphic to the source category. This is an exact finite construction, not an assumption that a tested source table must obey the category laws. A source table with a broken identity or associativity equation cannot match the stronger native function closure. [PROOFS.md, Theorems 8–9](PROOFS.md).

### 3.4 Exact equational and Horn scope

The package supplies more than a finite list of tested identities, while keeping the logical fragments precise:

| Native fragment | Exact characterization |
|---|---|
| Unrestricted matching families | Equality-Horn validity is decided by finite congruence closure of subterms, functionality, and row injectivity. Failure yields partial row injections, completed to finite permutations. |
| Pointed matching families | The same complete Horn construction adds the diagonal equations. Its premise-free equational theory is generated exactly by idempotence. |
| Unbounded finite conjugation | Translate terms to group words. An equation is universal exactly when its translated difference freely reduces to the empty word. Otherwise a finite permutation path separates the word, and conjugacy saturation yields a native countercode. |
| Ordinary typed category equations | Exactly the equations given by equality of the flattened typed path after deleting units. A finite truncated path construction separates unequal path words. |
| Equality/order Horn clauses on variables | Quotient premise equalities, take reflexive transitive closure, and quotient mutual reachability. Any unforced conclusion fails in the resulting finite poset. |

`horn.py` and `conjugation_equations.py` implement the first three rows with replayable proofs or finite countercodes. The typed-category and order statements are mathematical scope theorems, not additional general-purpose CLI solvers. [PROOFS.md §§3–6](PROOFS.md); [Horn tests](tests/test_horn.py); [equation tests](tests/test_conjugation_equations.py).

Products, bijective transport, and nonempty algebraic pullbacks preserve universal Horn statements under the stated hypotheses. Homomorphic quotients preserve equations, but do not preserve arbitrary Horn implications. The proof file supplies a finite quotient counterexample. Arbitrary Horn statements about finite conjugation reduce exactly to the corresponding implications in finite groups; arbitrary Horn statements about finite-function categories have validity in all finite categories as their exact semantic scope. No unsupported general decision procedure is claimed for either problem.

## 4. Mandatory boundary and regression controls

### 4.1 Partial heterogeneous composition

The exact pinned two-vertex, five-arrow split retraction passes through the same `synth.py` and standalone `checker.py` entry points as every other input.

| Native type | Composable domain | Endpoint output | Identities | Associativity |
|---|---|---|---|---|
| Endpoint choices with marked loops | A | A | E | E |
| Endpoint choices with forced units | A | A | A | E |
| Finite-function closure | A | A | A | A |

The E entries have valid counterconfigurations of the complete corresponding type. No noncomposable pair is represented by an application address. All three views qualify; the first two make the identity/associativity distinction directly inspectable. [Checked bundle](reproduced/transfer_05/bundle.json).

Composition order is explicit. The pinned raw operation uses `p2(g,f)=g∘f`, whereas the native table uses first-arrow-then-second-arrow order. Its successful binding assigns native source to raw `m6` and native target to raw `d8`, displaying the opposite arrow orientation. The `p2` table and all raw endpoint-task answers are retained exactly. Opaque symbol names do not supply an additional preferred orientation; the binding records the chosen one.

The three-vertex control has seven arrows: three identities, `f:A→B`, `g:B→C`, and distinct `h,k:A→C`. Set `g∘f=h`. The triangle through h commutes and the triangle through k does not. Changing this one composite to k reverses those two answers while preserving the category laws. A thin three-vertex category supplies a second comparison. All three inputs derive the same three-level A/E distinction above. [Controls](controls.py); [sensitivity report](reproduced/sensitivity.json).

### 4.2 The tetrahedral operation and minimal perturbations

In the pinned order, the tetrahedral table is:

| ▷ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 0 | 3 | 1 | 2 |
| 1 | 2 | 1 | 3 | 0 |
| 2 | 3 | 0 | 2 | 1 |
| 3 | 1 | 2 | 0 | 3 |

The six basic oriented productions are matching, pointed matching, and conjugation, with their transposes. Nine pairs have incomparable absorbed-law sets and admit overlays, giving fifteen native views.

| Construction | Absorbed laws |
|---|---|
| Row matching | Row bijectivity |
| Pointed row matching | Row bijectivity; idempotence |
| Conjugation | Row bijectivity; idempotence; left self-distributivity |
| Transposed conjugation | Column bijectivity; idempotence; right self-distributivity |
| Overlay of both conjugation orientations | Both bijectivities; idempotence; both self-distributive identities |

For the strongest overlay, associativity, commutativity, and existence of a two-sided identity are E. The tetrahedral table itself supplies counterexamples valid in both conjugation projections. Other overlay boundaries require witnesses valid in the whole combined syntax. The largest supplied native witness has fifteen elements, obtained from the checked Galkin construction on `Z3 × Z5`; [overlay_witness.py](research/overlay_witness.py) independently recomputes its translation embeddings and failures. The formula is attributed in [overlay_witness.md](research/overlay_witness.md) to Clark et al., *Connected quandles associated with pointed abelian groups*, Proposition 3.1.

The minimal-edit requirement needs care. Exhaustive enumeration of all `24^4 = 331,776` row-permutation tables on four labels gives 114 left racks, of which 36 are quandles and 78 are not. The minimum table Hamming distance from the pinned tetrahedral operation to a non-quandle left rack is **9**, with four minimizers. The right-rack result is also distance 9 with four minimizers. A selected left-rack minimizer is:

| ▷ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 0 | 3 | 1 | 2 |
| 1 | 0 | 2 | 3 | 1 |
| 2 | 0 | 2 | 3 | 1 |
| 3 | 0 | 2 | 3 | 1 |

It retains the qualifying row-matching view. Its left self-distributivity is true on the source but external to that view. Conjugation cannot encode this operation faithfully because every conjugation term is idempotent and this operation is not. This is a proved obstruction, not a failed search mislabeled as a theorem. [Minimum-edit evidence](reproduced/minimum_edits.json); [PROOFS.md §§4 and 9.4](PROOFS.md).

There are exactly two labelled idempotent Latin squares of order four, and both satisfy both distributive identities. Thus the four-element non-self-distributive idempotent Latin alternative does not exist. The package uses the permitted nearest non-quandle rack alternative and adds an order-five idempotent Latin non-distributive control. All 48 nontrivial single-cell edits of the tetrahedral table break both cancellation directions and both distributive identities; the twelve diagonal edits also break idempotence. The sensitivity report records these collateral failures explicitly.

### 4.3 Compatibility and spatial selection

The pinned controls are Z6, Z4, the four-point circle incidence structure, the nonassociative order-five loop, C5, and both original transfers. Every original bundle and every original sequential/joint vector is preserved exactly. Transparent compilation adds full countercodes to all inherited E entries. The final selector considers the union of these compatibility points and the new native points. Therefore the attainable old points persist; an old frontier point can leave the union frontier only if another point dominates it under the same comparison. Strict improvement of every spatial axis is neither required nor claimed. [Regressions](reproduced/regressions.json); [PROOFS.md §8](PROOFS.md).

The separate law-and-space order compares exact source-scoped A sets by inclusion, task feasibility, costs coordinatewise downward, and benefits coordinatewise upward, with at least one strict improvement. A law count never substitutes for set inclusion, and no weighted scalar combines the axes. Marks, crossings, node-edge contacts, coincidences, enclosure, alignment, compactness, reachability, loss, and reading costs remain separately inspectable. A zero generic lower bound on crossings is not reported as a proved planar realization. [Selection algorithm](selection.py); [independent selection checker](checker_selection.py); [observations.json](observations.json).

### 4.4 Edits, ablations, and certificate rejection

Single-entry endpoint/domain edits eliminate the corresponding category constructions. The identity edit leaves only the bare endpoint-choice view. The associativity edit retains forced-unit choices but removes finite-function closure. The three tetrahedral single-cell controls remove the native matching/conjugation constructions; a two-cell row swap gives a separate control preserving row permutations while losing the stronger laws. Every change has its exact edited row and collateral predicate values recorded in [control_report.json](inputs/evidence/control_report.json).

All 32 constructors are ablated. Twenty-one ablations lose a scoped absorbed law, one loses simultaneous absorption, and nine lose an attainable structural budget. The diagnostic constructor is the explicit negative control: removing it has no structural effect because its view is non-qualifying. Suppressed compatibility terms cannot re-enter through the retained upstream reference. Every ablated bundle passes the same isolated checker. [Ablations](reproduced/ablations.json).

All 32 forged certificates are rejected both in-process and in fresh `python3 -I` processes. The mutations cover false A claims, false rules and source truth values, missing or invalid E witnesses, invented L entries, wrong types/bindings, altered geometry, task answers/probe costs, omitted candidates, suppression masks, and incorrect frontiers. [Tampering report](reproduced/tampering.json).

## 5. Prospective blind transfer

### 5.1 Recorded order and immutable commitments

The source freeze preceded selection of the fresh subject. A newly started independent selector received the schema, the exclusion inventory, and the frozen hash. It did not inspect the implementation, proofs, tests, vocabulary, development tables, or outputs. It wrote the mathematical selection and every expected answer, then stopped. Root recorded their hashes while `blind/input.json` did not exist. Only then was input encoding authorized.

All timestamps below are UTC, preserving the experimental records exactly:

| Event | Recorded time |
|---|---|
| Freeze created | `2026-12-01T00:00:22.460705+00:00` |
| Fresh subject selected | `2026-12-01T00:03:39.421269+00:00` |
| Selection and answers committed; input absent | `2026-12-01T00:04:16.579420+00:00` |
| Input encoded | `2026-12-01T00:05:47.206339+00:00` |

| Artifact | SHA-256 |
|---|---|
| Frozen manifest | `bebb61670dcbcc8200a7af5903f21834decc7e7b84159df87bbcf3ef8c63e2d7` |
| Aggregate frozen source digest | `47a793a7c3dad0c5bea7fc408483fea7ce26aadc2d74869053baf8a0638251c8` |
| Selection | `fdcc01aa08eef275718f8442a5ddcf5319f3606edc64eaa7cf5833fcbc3ecc14` |
| Expected answers | `119c2ed0d2c589b92e13253e60a8f7354d227e916dbb3381bd06978be4e3d97b` |
| Commitment receipt | `4501e49bca8d13815c829052609a7c8f9f86a84717183b4a7ed1674a569436bd` |
| Encoded input | `6987ee9ac718877a9bd2f337e57aa439a8fc6fb91d7a0b2a3552be443cb2008a` |
| Standalone checker | `938ee7ddcf81115bd422c63c456f226499dc1b829a80024da2a951b36557d7e3` |

The 154 frozen files cover the engine, primitive library, all proof rules and policies, checker sources and assembly, development controls, tests, proofs, pinned upstream files, and golden regression bundles. Both full-replay manifest checks return the same digest. Hashes and the recorded interaction establish this run's ordering; no external timestamp authority or human blinding is claimed. [Freeze](freeze.json); [selection](blind/selection.md); [commitment](blind/commitment.json); [encoding receipt](blind/encoding.md).

### 5.2 Independent mathematical subject

Let G be `C2 × C2`, and let X be a distinct four-element sort whose elements are pairs `(i,t)` of bits. Define

`A((g0,g1),(i,t)) = (i, t xor gi)`.

The two values of i identify two two-point orbits. Define a partial transporter `D:X×X ⇀ G`: it is undefined between different orbits; within orbit i, its ith coordinate is `s xor t` and its other coordinate is zero. A relation `F(g,x)` records that g fixes x. The encoded input has two sorts, three operations, one relation, and twelve tasks, without domain tags. There are `4! × 4! × 2! = 1,152` canonical renumbering trials, including equal-size-sort interchange. The selection document proves faithfulness, describes every task, and derives every answer directly from these bit formulas.

All 198 expected task assignments were committed: 114 true, 36 false, 32 element answers, and 16 undefined answers. The frozen `blind_check.py` independently interprets the raw task ASTs in their original identifiers and verifies complete assignment coverage. It imports no synthesizer or canonicalizer. The final replay agrees on every committed answer. The selector's original complete derivation scripts are preserved without byte changes under [delivery/independent-blind](delivery/independent-blind/README.md).

### 5.3 Successes and actual boundary

The unchanged synthesizer derives fourteen compiled compatibility views and four new native views. Three native views describe the group operation's row/column permutation structure. The fourth describes the heterogeneous action as a family of bijections. This action view absorbs row bijectivity. Its column-bijectivity entry is external, with a complete countercode.

| Task group | Result |
|---|---|
| Action evaluation, reachability in an orbit, testing globally trivial action, and faithfulness | The new action view supports 37 assignments over four tasks. |
| Fixed-point incidence and existence of a globally fixed point | Two compiled qualifying incidence views support 17 further assignments over two tasks. |
| Partial transporter tasks and the group/action compatibility equation | No qualifying view supports these six tasks in the declared production fragment. |

Thus six of twelve tasks, accounting for 54 of 198 distinct assignments, have a qualifying view. No generated view supports the remaining 144 assignments. Their raw mathematical answers are verified independently, but they are not diagram-supported answers or structurally absorbed successes. The compatibility equation is true in the source; independent row matchings do not force it, and the engine does not relabel source truth as A. The transporter result is a search-fragment boundary, not a proof that no conceivable primitive extension could encode it. [Blind bundle](reproduced/blind_transfer/bundle.json); [isolated check](reproduced/blind_transfer/verification.json); [independent audit](reproduced/independent-final-audit.md).

## 6. Independent verification and offline gallery

The checker is a single standard-library Python file. The isolated tests copy exactly `checker.py`, `input.json`, and `bundle.json` into a new directory and execute `python3 -I checker.py input.json bundle.json`. No sibling implementation file is available there. Producer code is not imported. The checker validates raw typing and partiality, normalization isomorphism, source bindings, the complete candidate roster, A rules, every full E witness, exact native geometry and reading, task answers, observation costs, spatial values, suppression, and frontiers. [Checker contract](CONTRACT.md); [isolation report](reproduced/isolation.json).

| Completion check | Observed result |
|---|---:|
| Original baseline unit tests | 126 passed |
| Q59 unit tests | 69 passed |
| Development controls plus prospective transfer | 25 accepted |
| Isolated checks of those inputs | 25 accepted |
| Primitive ablations | 32 accepted in-process and isolated |
| Certificate forgeries | 32 rejected in-process and isolated |
| Development opaque relabellings | 72 invariant |
| Development task alpha renamings | 24 invariant |
| Explicit equal-size-sort fixture variants | 3 invariant |
| Additional blind-input variants | 5 invariant and accepted in isolation |
| Native A / E entries | 130 / 268 |
| Expanded compatibility A / E entries | 66 / 378 |
| Complete E countercodes checked | 646; none missing |
| Independent blind expected answers | 198 matched |
| Final gallery | 25 inputs, 137 views, 261 tasks |
| Frozen inventory before and after replay | 154 files, identical source digest |

The complete replay exited successfully in 178.318 seconds in this environment. This is one observed run, not a performance guarantee. Its phase logs and report hashes are in [replay.json](reproduced/replay.json). The five additional blind variants are three opaque relabellings, task/binder alpha-renaming, and explicit reversal of the two four-element sort declarations. All retain invariant digest `a40724d57fb9174ca939b88fa5e15933c6abd36ad82587034f2eb61761b64d3d`; each passes a fresh isolated checker process. The [supplement](reproduced/blind-invariance.md) gives the complete runnable command. Together with the development suite this is 75 opaque-renaming cases and 25 alpha-renaming cases. The separate independent review also compared 596 native terms across eighteen schemas between producer and checker, and found and reproduced the isolated-vertex and selection defects that were repaired before the freeze. [Review](research/final_review.md).

The [offline gallery](Q59-gallery.html) embeds all JSON, JavaScript, CSS, and SVG. It requires no network resources or third-party libraries. It exposes two simultaneous view selectors, zoom, complete A/E ledgers and countercodes, typed primitive terms, task/assignment selection, exact answers and probes, separate spatial measurements, and frontier membership. Every SVG parses; the exact shipped JavaScript passed a deterministic DOM-model check of all 137 view selections and all 261 task selections, including first/last assignments and both zoom handlers. The two primary native diagrams were also rasterized and visually inspected. This evidence does not claim a full browser-layout test. [Gallery QA](reproduced/gallery-dom-check.json).

## 7. Completion checklist

| Request requirement | Resolution and evidence |
|---|---|
| Tag-free partial and heterogeneous inputs | Unchanged Q55 schema; typed endpoint controls; blind heterogeneous action and partial transporter. |
| Finite primitive algebra with all authored rules disclosed | 32 constructors, three address constructors, 22 rules, vocabulary JSON, typed decoders. |
| Universal A proofs | PROOFS.md Theorems 1–10; independent rule checking. |
| Full countercodes for every E | 646 checked entries, including inherited and whole-overlay entries. |
| Exact equational/Horn scope | Complete matching-family Horn and conjugation-equation procedures; category/order scope theorems; explicit preservation hypotheses and general-Horn limits. |
| Two- and three-vertex category boundaries | Three qualifying composition levels; commuting/noncommuting triangle tasks; identity and associativity edits. |
| Tetrahedral boundary and a minimal perturbation | Five simultaneous A laws; exhaustive nearest non-quandle racks at distance nine; impossibility of the proposed four-point Latin alternative. |
| Z6/Z4, circle, loop5/C5 regressions | Exact original bundles and comparison vectors retained; compiled primitive terms independently decoded. |
| Sensitivity, all primitive ablations, relabelling | Complete machine-readable reports; isolated ablation execution; canonical invariant comparisons. |
| Mutation rejection | All 32 tested forgeries rejected by the standalone checker. |
| Prospective post-freeze transfer | Fresh selector, committed selection/answers before input encoding, unchanged 154-file freeze, all 198 answers verified. |
| Offline gallery | All 25 inputs and 137 views in one self-contained HTML/SVG file. |
| Independent completion replay | Full reproduce.py run passed; logs, hashes, and final audit retained. |

## 8. Reproduction

From the extracted `q59` directory, Python 3.10 or newer and its standard library are sufficient for synthesis, checking, all supplied tests, and the complete replay:

```bash
python3 freeze.py verify freeze.json
python3 reproduce.py --results reproduced
```

To replay the fresh transfer directly:

```bash
python3 -I blind_check.py
python3 synth.py blind/input.json transfer-output
python3 -I checker.py blind/input.json transfer-output/bundle.json
```

To inspect the main ablation:

```bash
python3 synth.py inputs/transfer_06.json without-overlay --disable overlay
python3 -I checker.py inputs/transfer_06.json without-overlay/bundle.json
```

The following complete Horn query proves cancellation against a fixed diagonal:

```bash
python3 -I horn.py --pointed <<'JSON'
{"premises":[[["a","b"],"a"]],"conclusion":["b","a"]}
JSON
```

The following complete equation query proves left self-distributivity of native conjugation:

```bash
python3 -I conjugation_equations.py <<'JSON'
[["a",["b","c"]],[["a","b"],["a","c"]]]
JSON
```

The standard replay regenerates evidence from the frozen sources and retains the original blind commitments. It never reselects the subject or rewrites its expected answers.

## 9. Exact limits of the result

The input normalizer permits at most eight elements per sort and 250,000 renumbering trials. Core native decoding has depth 32 and closure-size 4,096 guards. These are computational limits. Exhausting them does not prove a mathematical impossibility.

Native law types are parametric in finite sizes. An E counterconfiguration may therefore have a different size from the displayed source input; the fifteen-element witness is explicit. A claim about all terms of a parametric type is distinct from a claim about one fixed four-element frame. The source-input cap of eight does not cap the independent countercode universe at eight.

The finite production roster enumerates matching, pointed matching, conjugation, their opposites, one incomparable-profile pair overlay, endpoint-choice variants, regular finite-function closure, and transparent compatibility expansions. It does not exhaust all depth-32 expressions, all finite embeddings, or all layouts. Rejected endpoint-role bindings are filtered before the retained production-count records are emitted. Zero constructed candidates is reported only as a boundary of this roster.

The registered-law classification is exact for every emitted native type: each registered law is either universally proved A or refuted by a complete same-type E term. The additional infinite-language classifications are precisely those in §3.4. Arbitrary Horn validity for the entire combined grammar is not claimed decidable. Mathematical soundness does not imply that the selected diagram is optimal for human reading; the metrics and probe protocols are explicit computational quantities.

These limits define the proved result. They do not conceal an unfinished test, an uncommitted transfer, a missing countercode, or an unverified source change.
