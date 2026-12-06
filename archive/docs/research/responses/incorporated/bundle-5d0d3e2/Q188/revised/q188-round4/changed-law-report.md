# Native law amendment: reinterpreting the retained assertion

The disclosed amendment changes the compatible family from six native ordered pairs to ten while preserving the same retained assertion input, parsed AST, and assertion-record position. The previously forced formula `not E(r,x)` becomes undetermined: it is true on six compatible pairs and false on four. The delivered `changed-figure.html` opens with the original assertion actually retained through its bound preview/commit controls; it does not leave that restoration for the reader to perform. These results are recorded in `changed-law-results.json` and reproduced by `node changed-law-check.js`.

## Original and amended sources

The original source is the rooted six-cycle from `briefs/native-source.json`. The native domain IDs `v0` through `v5` remain exactly the same records in the amended source, and the genuine constant `r` continues to denote `v0`. These IDs are display/record keys, not additional formula constants. The ordered roles `x` and `y` remain distinct.

The retained assertion is

\[
\theta(x,y)=(x\ne r)\land\exists z\,(E(r,z)\land E(z,x)).
\]

Its actual readable input is preserved exactly in both histories:

```text
(x != r) and (exists z. E(r,z) and E(z,x))
```

The amendment is the native relation definition

\[
E^+(u,v)\iff E(u,v)\lor(u\ne v\land E(r,u)\land E(r,v)),
\]

where every expression on the right is evaluated in the original source. `changed-law-build.py` parses this formula with the frozen first-order evaluator and evaluates it on all 36 ordered native domain pairs. It does not insert a handwritten list of new compatible pairs. The exhaustive evaluation is saved in `changed-law-transfer-seed.json` and copied into the exported transfer witness.

The derived amendment adds exactly the directed adjacency facts `E(v1,v5)` and `E(v5,v1)` and removes no fact. Together those facts express the required undirected edge. The original demand that the graph be exactly a six-cycle is replaced by this amended relation. The syntactic realization law

\[
L(x,y)=(x\ne y)\land\neg E(x,y)
\]

is unchanged and is interpreted using the amended adjacency. The resulting exact source is `briefs/changed-source.json`.

| Derived quantity | Original source | Amended source |
|---|---:|---:|
| Domain records | 6 | 6 |
| Positive directed adjacency facts | 12 | 14 |
| Lawful ordered pairs | 18 | 16 |
| Automorphisms fixing the genuine root | 2 | 2 |
| Orbits of lawful ordered pairs | 10 | 9 |
| Distinct native first-order truth sets on lawful pairs | 1,024 | 512 |
| Pairs satisfying the retained assertion | 6 | 10 |

The frozen generator computes these values from each source. Its exact orbit-formula and union checks pass for the amended source with `python3 finite_native.py verify changed-compiled.json`.

## Exact compatible families and consequence

All six original compatible pairs remain compatible. Four additional pairs satisfy the same retained syntax after its relation symbols are reinterpreted.

| Exact native ordered pair | Original compatible family | Amended compatible family | `not E(r,x)` in amended source |
|---|---|---|---|
| `(v2,v0)` | Retained | Retained | True |
| `(v2,v4)` | Retained | Retained | True |
| `(v2,v5)` | Retained | Retained | True |
| `(v4,v0)` | Retained | Retained | True |
| `(v4,v1)` | Retained | Retained | True |
| `(v4,v2)` | Retained | Retained | True |
| `(v1,v3)` | Excluded | Newly retained | False |
| `(v1,v4)` | Excluded | Newly retained | False |
| `(v5,v2)` | Excluded | Newly retained | False |
| `(v5,v3)` | Excluded | Newly retained | False |

This complete family and the exact truth evaluations are exported in `changed-law-transfer.json`. They are checked against the actual original and amended bound-control witnesses in `original-theta-witness.json` and `changed-theta-witness.json`.

The reason for expansion is native. In the original source, the nonroot vertices reachable from the root in two adjacency steps are `v2` and `v4`. The added edge supplies two-step paths from the root to `v1` and `v5` as well. Their lawful second-role choices supply the four newly compatible pairs. The added edge makes `(v1,v5)` and `(v5,v1)` unlawful, but neither belonged to the original compatible family. Hence no old compatible pair is lost. These statements can be checked directly against the 36 native amendment evaluations and the complete formula truth vectors in the exported evidence.

Before amendment, all six compatible tuples satisfy `not E(r,x)`. After amendment, the same formula is true on the six old tuples and false on the four new tuples. Consequently neither it nor its negation is forced in the amended investigation. The query is previewed and cancelled in both actual control histories; it is never added to the retained assertion list.

## Two policies that agree for a fixed source

Let \(H\) be the ordered implementation records, preserving each assertion's actual input, AST, and record position. Let \(\Gamma(H)\) be their native finite set of asserted formulas; write \(\Gamma=\Gamma(H)\). Both compared policies retain the same \(H\), so they also retain the same \(\Gamma\). Duplicate formula records can remain distinct in \(H\) while denoting the same member of \(\Gamma\). Both policies update an assertion at a fixed source by the exact intersection

\[
C\leftarrow C\cap\llbracket\varphi\rrbracket_M.
\]

Both therefore satisfy every original fixed-source requirement, including complete compatible families and ordinary vacuous consequence for an empty family. The comparison does not give one policy a deliberately missing assertion record.

The policies differ when the native source changes:

| Source-amendment policy | Definition | Result here |
|---|---|---|
| Prune the old family | Keep \(H\) and therefore \(\Gamma\); remove old compatible tuples that violate the amended legality law | Six tuples; four compatible tuples omitted |
| Reinterpret retained assertions | Keep \(H\) and therefore \(\Gamma\); enumerate all tuples lawful in the amended source and reevaluate every retained formula there | All ten compatible tuples |

Even if the first policy reevaluates the retained assertions only on its old family, it still cannot recover the four missing tuples. Every sequence of intersections beginning with \(C_{M,\Gamma}\) remains a subset of \(C_{M,\Gamma}\). The required family strictly includes it. This is a precise obstruction to using only the old family as the update domain.

The working update is

\[
C_{M^+,\Gamma}
=\{\bar a\in V^2:
M^+\models L(\bar a)\land\bigwedge_{\varphi\in\Gamma}\varphi(\bar a)\}.
\]

It withdraws no retained formula. It reinterprets the same syntax in a changed relational source. The transfer witness records both policies with the identical retained assertion records, the six-tuple prune-only result, its four missing tuples, and the required ten-tuple result.

## Executed source-to-source continuation

The source change is a separate, explicitly disclosed operation. It is not a claim that any pair moves continuously or that a selected native realization follows a trajectory. No single completion is selected before or after the amendment.

`changed-law-check.js --prepare` loads the frozen original `figure.html`, enters \(\theta\), previews it, and commits it through the actual bound controls. It then previews `not E(r,x)`, records its forced answer, and cancels that query. The original source and one-assertion context are exported and exactly replayed.

`changed-law-build.py` verifies the frozen artifact hashes, derives the amended source from the native formula, and invokes the unchanged generic generator. This produces `changed-raw-figure.html`, a complete figure for the new source before restoration of any retained context.

The separate `changed-law-adapter.js` is post-disclosure code. It is appended to that generated output to produce `changed-figure.html`. On opening, the adapter takes the actual assertion input from the original witness, enters it into the changed figure, and activates its bound preview/commit controls. It verifies equality of the original and restored input/AST/text and the compatible family recomputed by the frozen Python engine. That engine-based recomputation is distinct from the independent auditor's native reconstruction. The delivered investigation therefore opens at revision 1 with precisely one retained assertion and ten compatible tuples.

The added panel shows both complete source contexts, all original and amended positive adjacency facts, all six original compatible pairs, all ten amended compatible pairs, the four newly compatible pairs, and the forced-to-undetermined consequence. The main generated figure continues to show every lawful amended tuple distinctly with its retained/excluded status. Its ordinary formula entry, previews, commitments, native inverse readback, and generated native question family remain available.

The source-amendment export binds:

- Both full native sources and their normalized source hashes.
- The exact original-to-amended identity map and unchanged genuine constant denotations.
- The native amendment text/AST and its evaluation on every ordered domain pair.
- Every added and removed relation fact.
- The actual original assertion input, AST, normalized text, and record position, compared with the restored assertion records.
- The original source-bound witness and the changed source-bound witness.
- The exact compatible family in each source, gained/lost native tuples, and the competing prune-only result.
- The before/after consequence truth at every compatible native tuple.

The source-local display IDs `tN` and orbit IDs may change because lawful tuple enumeration changes. Native tuple identity across the amendment is the exact ordered list of unchanged domain IDs, not equality of those derived display indices. Both exported tuple families retain their distinct records.

## Reproduction and evidence

Run these commands from the artifact directory:

```sh
node changed-law-check.js --prepare
python3 changed-law-build.py
node changed-law-check.js
python3 finite_native.py verify changed-compiled.json
python3 finite_native.py replay original-theta-witness.json --verify-orbits
python3 finite_native.py replay changed-theta-witness.json --verify-orbits
```

The named check script uses the actual standalone HTML scripts and their bound controls in the documented DOM test double. It makes no browser pixel-rendering claim. `changed-native-diagram.svg` is extracted from the actual bound amended figure for visual inspection.

Primary deliverables are `changed-figure.html`, `briefs/changed-source.json`, `changed-compiled.json`, `changed-law-results.json`, and `changed-law-transfer.json`. The raw generated figure, build program, adapter, check program, preparation record, source-bound witnesses, and exhaustive amendment evaluations are supplied as reproducible supporting evidence. The standalone delivered figure needs no network or external scripts.

## Scope and chronology

The frozen original interface was for assertions over a fixed native source. It did not expose a general native-source-amendment control. Its implementation, original generated figure, and prospective fresh-reader evidence remain unchanged.

The withheld instruction was disclosed after the successful original fresh-reader exercise, as recorded by `withheld-disclosure.json` at `2026-12-05T21:53:36.679296+00:00`. The generic generator, evaluator, orbit derivation, and native formula definitions were reused unchanged. The source-transfer adapter and its bridge witness were written after that disclosure and are a new working alternative for the now-specified amendment. The builder verifies both the original freeze and the disclosure-bound original evidence before generation.

The test establishes that the finite native construction can rederive its questions for this changed law and that retaining/reinterpreting the actual formula repairs the old-family update obstruction. It does not establish that the frozen interface had already discovered source amendment as an act, that arbitrary native purposes have assertion semantics, or that unrestricted Q188 is closed.
