# Q69 independent frozen-bundle reproduction

## Verdict and scope

**The prescribed frozen-bundle replay passed. No correctness defect was identified in the reviewed mathematical statements under their stated premises.** This review independently read the supplied request, `PROOFS.md`, `SCHEMA.md`, `VOCABULARY.md`, the pre-freeze review, and the holdout definition, encoder, receipt, and results. The reviewer did not author the frozen core or select the holdout. Mathematical review preceded reading any final resolution narrative.

The executable evidence is [independent-replay.json](independent-replay.json). Additional independently computed holdout results are in [independent-domain-audit.json](independent-domain-audit.json); byte-identical regeneration evidence is in [independent-encoder-reproduction.json](independent-encoder-reproduction.json). No frozen source, formal document, input data file, or receipt was changed by this reproduction.

## Fresh-directory replay

After the original `verification.json` reported `status: ok`, the complete bundle was copied to:

```text
/tmp/q69-independent-u8l68bll/bundle
```

Only caches, `.pyc` files, and optional `ui-previews` were excluded. The copied sources, data, reports, compiler output, manifest, and receipt were retained. The command executed from that directory was:

```sh
python3 run_all.py --require-holdout --log independent-replay.json
```

It ran from `2026-12-01T04:03:54.956242+00:00` to `2026-12-01T04:06:07.591486+00:00`, exited with code zero, and recorded `status: ok`. It did **not** use `--rebuild`: each saved report had to equal recomputation, and the saved HTML had to equal a fresh deterministic compilation byte for byte. Afterward, the manifest, receipt, all 17 inputs, all 17 reports, and the HTML were compared between the original and copied bundle: all 37 file comparisons were byte-identical.

| Gate | Independently observed result |
|---|---|
| Python unit and adversarial suite | 58 tests; zero failures; `OK` |
| Saved certificate reproduction | All 17 producer recomputations matched their saved reports |
| Isolated checker | All 17 reports accepted by `python3 -I checker.py`, each launched from a separate temporary working directory |
| Node runtime handlers | 687 event invocations; 686 independent finite-pointer checker calls; 60 continuous-query checker calls |
| Deterministic offline HTML | 2,649,274 bytes; zero external resources; byte-identical fresh compilation |
| Compiled-page DOM routing | 17 systems, 89 renderings, 17 routed gestures, 69 independent finite decisions, 49 continuous-event decisions |
| Query controls | 21 lift-query clicks and 37 continuous-query clicks |
| Source freeze | Complete 20-file coverage and all hashes verified before and after replay |
| Holdout binding | Receipt, encoder bytes, data bytes, and manifest binding verified |

The resulting HTML SHA-256 is:

```text
2e252099e1d63a42edd1bc594b94447d8e83b3a67c0963f2334e77c5af7b48c7
```

The frozen-manifest SHA-256 remains:

```text
0a4e5b1b4a3bc6bc0aae0764161bb8e1fd207a465db3b9b01d627f26b8269eba
```

An independent AST inspection found only these imports in `checker.py`: `json`, `sys`, `fractions`, `hashlib`, and `math`. There are no sibling-module imports.

## Independent holdout reproduction

For a separate regeneration, a new directory, `/tmp/q69-encoder-reproduction-tmda3ygt`, initially received only the frozen manifest and the unchanged `holdout/encode.py`. From that directory, this command exited with code zero:

```sh
python3 holdout/encode.py
```

All three generated outputs were compared byte for byte with the supplied files: `data/holdout_chip_firing.json`, `holdout-receipt.json`, and `holdout/encoder_checks.json`. All matched. The data-file SHA-256 is `b45792013d77f5b453e538fa1c68270f8fb49f13c91e3c733ebf8842f17f0f57`; the receipt SHA-256 is `71f60ea0b45383fc3cba0080b86a91608d6b32ad5eb4132e9e9b4c63218ed7f1`.

A separate read-only calculation imported no Q69 core module. It generated the state set by assigning each of four chips to one of three vertices, then comparing the distinct count triples with the supplied states. It reconstructed every legal firing, checked every source/handle target set, computed every anchor distance with `fractions.Fraction`, recomputed endpoint rectangle-union areas, checked the reader predicates and view functions, and performed its own dominance comparisons.

This audit found exactly 15 nonnegative triples summing to four; 45 source/handle contexts; 45 self-target transition records; and 18 nonself firings. There are 27 singleton contexts and 18 two-target contexts. Every nonself firing lacks a legal one-step reverse, even when a different handle is allowed. This is a statement about single-step transitions, not arbitrary return paths.

| Layout | Separated contexts | Minimum squared separation | Squared margin | Worst endpoint union area | Worst changed records | Scalar/spatial reader depths | Reachable target incidences under the declared tie rule |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed-graph | 27/45 | 0 | 0 | 960 | 3 | 2/2 | 45/63 |
| count-heights | 45/45 | 576 | 144 | 4346 | 9 | 2/1 | 63/63 |
| barycentric-simplex | 45/45 | 4608 | 1152 | 5388 | 7 | 2/2 | 63/63 |

For every legal firing, the per-handle squared distances are exactly `0,0,0` in the fixed graph, `576,576,576` in the height layout, and `4608,11520,11520` for A, B, C in the simplex layout. The latter follows independently from displacement vectors `(48,-48)`, `(-96,-48)`, and `(48,96)`.

All three candidates are Pareto-nondominated under the declared objectives. Every observed-law and ambient-law set is empty. No continuous reach claim or independent-region square is asserted for this finite holdout.

The fixed graph has 18 contexts without unique target selection. Its deterministic state-ID tie rule additionally makes exactly six **self-targets** unreachable: handle A at states `c_2_0_2`, `c_2_1_1`, `c_2_2_0`, `c_3_0_1`, `c_3_1_0`, and `c_4_0_0`. The other 12 nontrivial contexts make their nonself target unreachable. The two separated layouts have no unreachable self-targets. These deterministic reachability counts are distinct from strict, tie-independent uniqueness.

Every supplied view value was independently checked against its count-triple function. Nonempty fibre sizes are fifteen singletons for counts; `3,3,3,6` for sorted counts; `1,2,3,4,5` for A-count; `5,5,5` for firing residues; and `3,12` for A-equals-B.

## Mathematical review conclusions

The following conclusions refer to the proofs and premises in [PROOFS.md](PROOFS.md), rather than to a claim that passing finite tests proves unrestricted mathematical statements.

1. **Finite separation and margin (§2).** For a finite nonempty target set in the full Euclidean pointer plane, injective anchors are equivalent to unique reachability of every target. The triangle inequality proves the safe open radius; a closest-anchor midpoint proves sharpness at half the nearest competing distance. Thus the squared uniform margin is exactly `delta2/4`. Ordinary unweighted Voronoi minimizer cells are intersections of affine halfspaces and are convex. The zero-margin controls answer the request without asserting impossible non-convex ordinary Voronoi cells.

2. **Projection and the full parabola (§§3–4).** Nonempty closed images ensure existence, and uniqueness gives relative continuity. For `(t,t²)`, the quartic distance and its signed stationary root establish global minimization, not just stationarity. On the axis, the minima are `t=0` for `y<=1/2` and `t=±sqrt(y-1/2)` for `y>1/2`; off-axis, exactly one stationary root has the required sign and is the global minimum. This gives medial set `x=0, y>1/2`, its closure with endpoint included, and reach `1/2`. The endpoint itself has unique continuous projection, with the cube-root failure of local Lipschitz continuity. The jump assertion applies above the endpoint.

3. **Monotonicity and reversal (§§5–6).** Positive reach does not impose a pointer direction. The derivative formula requires an interior continuous parameter lift and positive denominator; a nonnegative tangent component then gives the asserted sufficient monotonicity condition. Fixed-context reversal follows from applying the same deterministic selector to the reversed pointer path. A newly committed gesture additionally requires a legal reverse target and unique return selection. The holdout confirms that improved separation alone does not supply that reverse transition.

4. **Covering memory and synchronized views (§§7–8).** The argument-lift proof rules out a continuous memoryless section of `z↦z^k` for `k>1`. A specified initial lift and continuous path determine one continuation. At a fixed base observation, recovering every lift requires at least `k` distinguishable memory values, and a chart-dependent modulo-`k` sheet index suffices. This is separate from image reach. The sampled tracker needs the stated strict intersample angular bound; endpoint samples cannot rule out unobserved loops. Finite state recovery from a pane is exactly the singleton-fibre/bijection criterion, with an additional inverse-continuity premise for continuous synchronization.

5. **Locality and rewrite squares (§10).** The product factorization follows from a declared semantic square, a common mathematical join, and disjoint record-change supports. The explicit homotopy is valid when the two fixed interpolants define admissible displays across the whole parameter square. Disjoint screen regions and handle-region membership are additional premises. A common descendant of overlapping rewrites alone does not prove this geometric claim; the punctured-plane counterexample correctly demonstrates the obstruction.

6. **Law absorption, readers, and Pareto synthesis (§§9,11–12).** The quotient obstruction requires anchor invariance through the quotient. Native matching laws concern the declared graph protocol modulo subdivision; auxiliary screen coordinates do not inherit whole-render equality from those laws. The permutation-reader proof states the inverse-permutation convention and establishes the exact scalar lower bound and geometric warrants. Pareto comparison uses inclusion of both law-ID sets, not their cardinalities, and preserves equal or incomparable vectors. The finite-family maximality proof is valid under that product order.

7. **Generalization boundaries (§§13–14).** The semialgebraic formulas quantify global nearest points and preserve the strict-tube convention. Their decision-procedure conclusion is explicitly separate from the implemented descriptor backend. The computable-real construction establishes the claimed obstruction to deciding arbitrary renderer collisions. No claim of a general implemented CAD solver is made.

## Limits of this reproduction

The proof review is a manual mathematical audit, not a proof-assistant formalization. The executable checker certifies the supplied finite tables and supported analytic descriptors; mathematical interpretation of adapters requires the additional domain checks described above.

Node tests invoke the real runtime handlers with synthetic event-shaped inputs. Compiled-page tests use a minimal DOM test double and synthetic SVG transforms. **No native-browser paint, device input, or native SVG transformation replay is claimed.** The demonstrator redraws selected endpoint states; it does not animate the proof's regional homotopy. Screen values used for drawing are distinct from exact rational/algebraic certification.

Pareto optimality is relative to the disclosed candidates and objectives. Repaint areas use declared endpoint extents, and reader depth uses the declared unit-cost observations. Neither is a measured human-perception or browser-performance result.

The manifest records creation at `2026-12-01T03:50:20.008753+00:00`; the receipt records domain selection at `2026-12-01T03:51:44Z`. The byte binding and this local chronology were verified. They are not an external timestamp authority or a proof of prior human ignorance.
