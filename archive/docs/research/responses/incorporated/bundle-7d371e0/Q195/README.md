# Q195-02 · Complete joint-reading construction

Read `Q195-joint-resolution.md` for the source contract, derivation, proofs, exact worked answers, physical limits, baseline comparison, and requirement-by-requirement closure. Open `index.html` for the offline interactive figures.

## What is delivered

- A source-derived signed-square plane where both main quadratic readings have straight contours in four regions, with exact native identity retained.
- A post-construction joint threshold witness, the complete equal-value native fibre, a false straight-midpoint interpretation, and its correct native-blend curve.
- A different source whose two laws become ordinary distances from two derived anchors, with an exact two-state answer, an added source observation selecting one, and a jointly impossible candidate pair.
- A third source and use independently selected within the quadratic class: the native conic overlay preserves a straight path whose complete feasible set is a singleton plus an interval. An exact symbolic certificate retains the singleton that pixels alone cannot certify.
- Strong baselines: native conic overlays, first-metric faithful overlays with both conics, and ordinary views linked by source identity.
- Complete source, compiler, renderer, offline viewer, independent selection procedure, and independent verification. No network connection is used by the generated HTML.

## Open the figures

| File | Initial question |
|---|---|
| `figures/joint-main.html` | Select native P; require q1 ≥ 9 and q2 ≤ 30 |
| `figures/joint-blend.html` | Select the native J–K midpoint; require q1 ≥ 3/2 and q2 ≤ 11 |
| `figures/joint-blend-detail.html` | The same query at an explicitly charged 10× detail scale |
| `figures/joint-fresh.html` | Find every native state with readings 21/2 and 19/2 |
| `figures/joint-fresh-refined.html` | The same pair with an additional actual native observation; toggle it to restore ambiguity |
| `figures/joint-fresh-empty.html` | Test hypothetical reports 1 and 1 for common-state consistency |
| `figures/independent-third.html` | Select exact native path parameter 1/3; the complete feasible set is {1/3} ∪ [2/3, 1] |

Each viewer supplies derived, native, and linked modes and retains the current source selection across them. An active native blend remains that blend in every mode. Inputs accept exact integer, decimal, or fraction values. Exact source values and branch decisions are separate from numeric drawing coordinates.

Each prefix also has an SVG, a query JSON record, a `-native.svg`, a `-linked.svg`, and a `-first-metric.svg`. The last baseline places q1 circles and q2 conics in one faithful affine metric plane. The image assets referenced by the report are included in `figures/`.

The plot is 600 × 600 CSS pixels at 100% browser zoom. The controls and exact textual readout occupy additional space. A narrow screen scrolls the plot instead of shrinking it. Physical claims are conditional on the declared one-pixel positional error per feature; they are not measurements of human performance.

## Reproduce everything

The supplied results were produced with Python 3.12 and SymPy 1.14.0. The mathematical scripts support Python 3.10 or later. Node.js is needed for the offline viewer checks. Inkscape is needed only to regenerate the PNG previews; the PNGs are already supplied.

```sh
python3 -m pip install -r requirements.txt
python3 build.py
```

To also regenerate PNGs with an installed Inkscape:

```sh
python3 build.py --png
```

The build recompiles the sources, reproduces the recorded post-construction selection, renders all released figures and viewer fixtures, runs the independent mathematical/SVG verifier, and exercises the offline JavaScript. It stops with the failing operation and its output if any step fails.

## Use a new exact source

`main-source.json` and `fresh-source.json` are complete examples. The source schema requires two rational symmetric positive-definite 2 × 2 matrices, a first-reading domain bound, and any desired named rational probes. Rational numbers should be JSON integers or strings such as `"3/2"`; floating-point JSON numbers are rejected by the compiler. The optional linear vector `b` and scalar `c` default to zero, and reading names have deterministic defaults.

```sh
python3 compile.py main-source.json --output main-compiled.json
python3 render.py main-compiled.json --output figures --name joint-main --thresholds 9 30 --select P
python3 render.py main-compiled.json --output figures --name joint-blend-detail --thresholds 3/2 11 --blend J K --blend-parameter 1/2 --zoom 10
python3 render.py fresh-compiled.json --output figures --name joint-fresh --values 21/2 19/2
python3 render.py fresh-compiled.json --output figures --name joint-fresh-refined --values 21/2 19/2 --halfplane -2 -3 1/2
```

Compilation does not receive a threshold query or selected probe. The renderer does. A query record identifies its source and compiled-coordinate digest. The compiler also records its own digest and the source digest. The independent source/selection record and procedure reproduce the transfer case against its frozen certificate; use the pinned SymPy version to reproduce those exact bytes.

The mathematical construction covers all rational positive-definite planar quadratic pairs. The implementation rejects a source when required numeric display coordinates are not finite. Three branches are derived from the source:

| Condition | Coordinate construction | Executable query support |
|---|---|---|
| Proportional Hessians | One common metric and source-derived anchors | Thresholds, native blends, anonymous exact reading pairs, and an explicitly added native half-plane observation |
| Common center, nonproportional Hessians | Generalized modes and signed squaring | Thresholds and exact native blends, including mode-zero crossings |
| Different centers, nonproportional Hessians | Faithful native conic overlay | Thresholds and native blends |

Anonymous `--values` queries outside the proportional-Hessian branch are explicitly rejected. `--halfplane A B C` is additional supplied source evidence that A*x + B*y < C; the program never pretends to infer this observation from the original two readings. This filter accepts finite candidate sets and rejects a full-ellipse ambiguity instead of silently substituting an incorrect finite answer. A coincident-anchor consistent positive pair without that filter returns a complete native ellipse, not a selected point. Generic conic anonymous solving and arbitrary exact recovery from pixels are not claimed.

The compiled proportional branch records its common-metric coordinates. For its threshold/blend viewer, the supplied native-conic presentation is an explicit faithful alternative. Its anonymous-value viewer uses the common-metric circle presentation. This display choice does not change the native answer or the compiled inverse.

## Verify independently

```sh
python3 verify.py --output verification.json
node verify_viewer.js
python3 independent_select.py
python3 independent-third-verify.py
```

`verify.py` imports neither the compiler nor the renderer. It independently derives source identities and answers, then exercises additional cases through the public CLIs. It checks exact identities, all named native inverse formulas, all 45 main-source endpoint pairs, the maximum three-piece native-blend rule, SVG positions and Bézier controls, circle intersections and exclusions, physical margins, and supported boundary branches. Its exact algebra uses radical denesting where needed; numerical tolerance does not substitute for an algebraic identity.

`verify_viewer.js` runs the generated scripts under Node with a minimal DOM adapter. Its 182 checks cover source selection, blend binding across views, exact rational comparisons, anonymous empty/one/two answers, added-observation toggling, rejected nonrational UI input, optional source defaults, affine-branch blends, and the independently chosen third path's equality and interior queries. This is a logic/markup check, not a browser-layout or human-performance study. Static SVGs were also exported and visually inspected.

`verification.json` and `viewer-verification.json` record the released checks. `SHA256SUMS` records packaged bytes; recomputing outputs changes the manifest only if file bytes change. The full report supplies the mathematical proofs and the limits of each claim.

`independent-third-verify.py` separately derives the full feasible path set from the third source, verifies both factorizations, proves the selected state is isolated, checks independent necessity of the two predicates, and checks the robust interior witness. It prints the exact record captured in `independent-third-verification.json`. The interactive viewer answers the selected parameter query; the full-set certificate comes from this disclosed symbolic calculation and the report. This distinction is part of the comparison with direct symbolic work.
