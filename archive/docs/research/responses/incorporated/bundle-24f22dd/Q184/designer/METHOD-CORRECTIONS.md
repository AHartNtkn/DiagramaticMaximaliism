# Methodology corrections after independent review

This addendum qualifies the already frozen `PROPOSAL.md` without changing its proposed mathematics, native questions, reader HTML, SVGs, or answers. Read it with the proposal. The original full mathematical proposal and answer hashes remain bound by `MATH-PROPOSAL-SEAL.json`. The author interpretation has not been read by the applying designer during these repairs.

## 1. The first independent reader saw a stale PNG

The first A fan layout placed every left endpoint at vertical coordinate 325; its reading compared native labels. Before the early artifact seal, the designer changed the layout so the left p,q,r endpoints occupy 225,325,425, and changed the reading to compare endpoint heights. The SVG and embedded reader HTML were both updated, and their exact bytes were bound by `ARTIFACT-SEAL.json`.

The existing PNG preview still showed the earlier layout. PNGs were not included in that early seal. An independent reader saw that stale PNG while reading the aligned-height HTML, and correctly identified a rule/image mismatch. Label comparison gave one set of results; literal height comparison against that stale image gave another. This first reader exposure is a real handoff failure. It is not rewritten as a successful first reading.

The final broad replay's `--render` had refreshed the PNG when root checked the discrepancy. Exact checks establish that the currently supplied SVG and HTML still match the early artifact seal; their left endpoint heights are 225,325,425. No native answer, reader HTML, or SVG repair was required at this review point. The correction is to preview provenance and sealing.

The recorded earlier drawing recipe is reconstructed in `drafts/A-centered-endpoints-original-preview.svg` and its PNG. `reconstruct_early_preview.py` repeats that reconstruction without modifying any sealed reader file. It is labelled a reconstruction: byte identity with the original first-exposure PNG is not asserted without a retained original hash. `PREVIEW-PROVENANCE.json` records the chronology, old/new heights, hashes, and corrected PNG export time. `PREVIEW-SEAL.json` binds all six corrected PNGs to that provenance and the unchanged artifact seal.

The lesson supported by this event is narrow: a correct SVG and legend do not protect an independently cached or stale raster preview. The first reader trial failed at this artifact boundary; the corrected rendering is a later version.

## 2. The first symbolic comparator had an uncharged graphical dependency

The original `read_and_compare.py` prepared its purported symbolic comparison from A pair/action data parsed from SVGs. It also reused the graphical B cut and q0 results, and called the graphical action-reading function for arbitrary A words. Consequently the original code did **not** support a claim that the symbolic route avoided graphical preparation. Calling its output a separately prepared symbolic replay was too strong.

The exact original program and comparison output are retained under `revisions/01-before-method-review/`. The mathematics and native answers were correct, but the comparator dependency and cost claim required repair.

The replacement `symbolic_comparator.py` reads only `probes/A-literal.jsonl` and `probes/B-literal.jsonl`. It independently constructs the disclosed pair action from native entry projections, classifies the nine maps, composes arbitrary actions, assembles the response map and pair weights, derives the local-current coefficients from the six measured basis responses, and computes all selected symbolic answers. It never reads an SVG, `geometry.json`, `constructions.json`, `reader-results.json`, or an answer certificate. No native evaluator is invoked: all numerical inputs are the already fixed common probe records.

A concrete isolation test ran that program in `revisions/02-symbolic-isolation/` with only the program and those two probe files present. Its output hash exactly matches the main symbolic output. `symbolic-isolation-test.json` records the initial files and matching hash. This establishes the absence of a graphic-preparation dependency for this replay. It does not establish independent invention of the common mathematical ideas.

The corrected `read_and_compare.py` recovers its graphical results from actual marks as before and then compares them with the independently prepared `symbolic-results.json`. It separately checks the graphical results against the fixed native certificates. The early-sealed `reader-results.json` is unchanged.

## 3. The staged alternative is a complete constructive route

The original staged result reused the symbolic output and should not be described as a third independently executed competitor. The revised comparison labels it **a complete constructive staged route**.

That route has concrete stages: choose the same native tasks after the same evidence; freeze the domain, required distinctions, arithmetic, and precision contract; then use the supplied exact drawing recipes. For A1 the contract is the nine-map domain and endpoint equality; for A2 it is all 16 actions and two traces; for B1 it is the 15 pair weights, membership test, and rational addition; for B2 it is the two affine loci and the precision obligation. The supplied overview fails the P precision obligation, while the supplied detail panel satisfies it. A staged method can retain the P question by budgeting that panel before final rendering.

The exact figures, legends, native consequences, and feasibility calculations make this route constructive and reviewable. It is not reported as an additional blind discovery run or a separate program with independent outputs. The tested programs are the separately prepared symbolic replay and the graphical reader; their shared mathematical premises and invention costs remain explicit.

This correction supersedes wording in §6 and §8 of the frozen proposal that might be read as claiming three separately executed methods. It leaves the conditional conclusion unchanged: separate decisions work when the reading contract already covers the needed domain, distinctions, precision, and resources.

## 4. Global resource accounting exceeds the protocol cap

The applying designer's first work and its independent checker used 4,293 complete top-level native calls. The archived broad replay used another 4,293. These local counts remain correct. After the mathematical proposal was sealed, root first reported 93,597 author evaluations, then corrected the author account to include public generation and standalone calls. The preliminary report and this addendum's earlier version are archived under `revisions/03-preliminary-author-accounting/`.

The corrected author accounting has three layers: 94,173 binary-operation/model evaluations, 48 standalone A constructor/projection calls, and 64 standalone B boundary-assignment calls, giving 94,285 top-level native calls. The author also reports 871 cached native queries; these are recorded separately, not silently assigned zero and not conflated with new native evaluations.

| Phase | Top-level native calls |
|---|---:|
| Source author preparation, including standalone calls | 94,285 |
| First applying-designer work and its checker | 4,293 |
| Separate reviewer reported by root | 544 |
| Known subtotal before archival replay | 99,122 |
| Archival integrated replay | 4,293 |
| Known total including archival replay | 103,415 |

Thus the known comprehensive record exceeds 100,000 by at least 3,415 top-level native calls, before adding any further root audits or separately counted cached queries. The source-author and separate-reviewer counts are root-reported; the applying designer did not independently rerun them. The local caps were met, but the expanded record cannot be claimed to satisfy the protocol's global 100,000-call bound. This is a resource limitation of the trial, not a failed mathematical identity. Root's final account must add its further audits separately.

No further broad native checks were run for the comparator or PNG repair. The corrected symbolic program reads fixed probe records, and the graphical check uses fixed native certificates. The targeted method check reports **zero new native evaluations**. The cost of its derived arithmetic and code remains explicit; “zero new native evaluations” does not mean no work occurred.

## 5. Current executable status

The original mathematical proposal, questions, answers, native certificates, reader HTML, and SVGs remain sealed. The current package adds corrected preview provenance, a genuinely independent symbolic preparation path, honest staged-route labelling, and the disclosed global budget overrun.

Run the targeted repaired comparison without a new native solve:

```text
python run_all.py --check-methods-only
```

A full `python run_all.py` remains available for reproducibility and costs 4,293 additional complete native calls per run. It should not be confused with a zero-cost audit or used to claim the historical global bound was met.
