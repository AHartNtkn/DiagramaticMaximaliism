# Direct invocation: four concave feasibility regions

## Finished result and recorded selection

The single submitted scene is `submissions/candidate1_v0.json`; its exact checked drawing is `submissions/candidate1_v0.svg`. `candidate1.png` is the presentation rendering of that SVG. The frozen service accepted candidate 1, revision 0 and selected it. There were no revisions or rejected submissions. The scene has four polygons, one per native owner, with 24 declared vertices and a five-node reader. The receipt records all 15 nonempty native subset queries, all 64 orderings, SVG reconstruction, and a consequential geometric ablation. `selection.json` records the mechanical selection, and `effort.json` separates that measured record from conceptual design considerations.

The prose preference is the same scene. I prefer its positive-area triple intersections and its single common-intersection rule. This is a preference, not a measured claim about human comprehension.

## Scope and source account

This was the direct control. No donor packet, source observations, donor law, reference depiction, other runtime result, prepared control, `source.py`, or `verify.py` was read. There are zero source correspondences considered and no source-to-target warrant claimed. Construction used the supplied native equations, the admitted generic geometry and reader language, and elementary mathematical knowledge.

The alternatives below are target-side conceptual reasoning, not source accounts and not measured candidate trials:

- A reader based only on pairwise agreement loses the decisive inference: every pair is satisfiable although the four equations are inconsistent.
- Closed intervals with nonempty common intersection cannot exhibit this pattern. For a finite interval family `[l_i,r_i]`, pairwise intersection implies `max_i l_i <= min_i r_i`: select an interval attaining each extremum and use their pairwise intersection. Therefore their total intersection is nonempty. This rejects that proposed target correspondence without running a candidate.
- I considered using selected points and a convex-hull area threshold, or detecting a closed contact cycle among selected segments. Neither was constructed or submitted. The selected common-intersection construction gives an explicit native witness interpretation without an area threshold or a graph traversal.
- Boundary paths, concave quadrilaterals and filled L-shaped regions were conceptual realizations of the intersection idea. Only the filled L-shaped realization was constructed. This preserves unit-area triple intersections rather than relying on point contact.

These considerations are not an exhaustive search, and their number is not a measured search count. The only measured candidate count is one.

## Native proof

Use addition in `F_2`. The supplied predicates are

`C0: x0+x1=0`, `C1: x1+x2=0`, `C2: x2+x3=0`, `C3: x3+x0=1`.

Adding all four equations makes every variable appear twice. Their left sides sum to zero, while their right sides sum to one. Thus no assignment satisfies all four.

For each `j` in `{0,1,2,3}`, define a native assignment

`w_j(x_k) = 1 if k > j, and 0 otherwise`.

Explicitly:

| j | `(x0,x1,x2,x3)` | Only violated predicate |
|---|---|---|
| 0 | `(0,1,1,1)` | C0 |
| 1 | `(0,0,1,1)` | C1 |
| 2 | `(0,0,0,1)` | C2 |
| 3 | `(0,0,0,0)` | C3 |

For `i=0,1,2`, adjacent bits in `w_j` differ exactly when `i=j`. The equation `C3` holds exactly when `j<3`. Hence `w_j` satisfies precisely the three predicates other than `Cj`. Every proper selected set omits some `Cj`, so `w_j` satisfies it. This proves the native answer for every admitted query without relying on an empirical answer table.

The global bit complement of any assignment satisfies exactly the same predicates. The four displayed assignments are a sufficient witness family for these existential conjunction questions. The figure does not claim a bijection with all 16 native assignments or preservation of witness counts.

## Geometry chosen in this invocation

Let `D=[0,4] x [0,4]`. Within D define the four closed bands

`L={x<=1}`, `R={x>=3}`, `B={y<=1}`, `T={y>=3}`.

The owned regions are

| Visible owner | Exact geometric set |
|---|---|
| C0 | `G0 = R union T` |
| C1 | `G1 = L union T` |
| C2 | `G2 = L union B` |
| C3 | `G3 = R union B` |

Each union is drawn as one six-vertex simple concave polygon. The scene uses no witness decorations, variable-state labels, query-specific marks, arrows, or printed native Boolean answer. The four owned regions are fixed across all queries.

Define four corner squares by their positions:

`K0=L intersect B`, `K1=R intersect B`, `K2=R intersect T`, `K3=L intersect T`.

Each has side length one. Their indices follow southwest, southeast, northeast, northwest. Inspection of the band definitions gives the exact incidence

`Kj subset Gi if and only if i != j`,

and when `i=j`, `Kj intersect Gi` is empty. The corner positions are part of the polygon geometry; these K names and indices are explanatory notation and are not extra marks in the primary scene.

The four triple intersections are exactly

`G1 intersect G2 intersect G3 = K0`,

`G0 intersect G2 intersect G3 = K1`,

`G0 intersect G1 intersect G3 = K2`,

`G0 intersect G1 intersect G2 = K3`.

For example, `G1 intersect G2=L`, because `T intersect B` is empty, and intersecting that result with `G3=R union B` leaves `L intersect B=K0`. The other identities follow by substituting the displayed band expressions.

The full intersection is empty: `G0 intersect G1=T`, while `G2 intersect G3=B`, and `T intersect B` is empty. Thus every proper selected set has a nonempty common intersection, since some omitted index j supplies a whole `Kj`; all four regions have no common point.

As a further exact check on visible overlaps, a single region has area 7; intersections of adjacent entries in the cyclic sequence `(G0,G1,G2,G3)` have area 4; the two opposite-pair intersections have area 2; every triple intersection has area 1; and the four-way intersection has area 0. These are consequences of disjoint unit-width bands, and `proof_checks.json` verifies the areas from the exported SVG. The Boolean reader does not use these areas.

## Native meaning, reader and witness extraction

For any nonempty selected set Q, the proposed meaning is the equivalence

`there exists a native assignment satisfying every Ci in Q`

`if and only if`

`the intersection of the regions Gi selected by Q is nonempty`.

The native proof and geometric proof above establish both directions for every Q. This is preservation of existential conjunction answers. It is not equality between a polygon and a native truth set.

The exact reader is

```json
["ge",["dimension",["common","selected"]],0]
```

The generic reader retrieves the visible regions by their owner labels, intersects them, computes the geometric dimension, and tests whether it is at least zero. Empty intersections have dimension -1. On this scene every successful intersection has dimension 2. No part of the reader uses the spelling of an owner, a native formula, a table of answers, or the number of selected owners as a substitute for inspecting the geometry.

For a native witness, first inspect the common intersection and find a surviving corner square. Such a square exists whenever the intersection is nonempty, by the preceding proof. Its position determines j. Decode it to `w_j(x_k)=[k>j]`. Every selected region includes that square, so its owner index differs from j; the native proof establishes that `w_j` satisfies every selected equation. This is a derived decoding procedure, not a binding preinstalled in the method. `check_solution.py` verifies all 16 owner/corner incidences, all 16 corresponding native predicate/witness incidences, and the decoding for every selected query.

For the principal four-owner query the common intersection is empty, so the reader returns false and no witness is decoded. Pairwise overlap cannot establish this conclusion; the triple and four-way spatial relations are consequential.

## Consequential arrangement and comparison with the stated road convention

The frozen service translated C0's polygon by `(4,0)`, while preserving labels and ownership. The original regions for `{C0,C2}` intersect in two unit corner squares. After the translation their intersection is empty. The native pair remains satisfiable. The receipt therefore records a changed reading caused by arrangement alone, and `check_solution.py` reproduces it using the exported rearranged SVG.

The depictive decision is to realize the four maximal jointly satisfiable subfamilies as four corner intersections of concave planar regions. The generic availability of polygons does not determine those regions, their coordinates, their ownership, the corner-to-assignment decoding, or the common-intersection reader. These decisions were made during this invocation.

The prompt describes a prepared road convention that records native states and follows labelled arrows. This scene requires no native state nodes or transitions. Its additional decision is the simultaneous spatial incidence of owned feasible regions: selecting equations is selecting regions, and conjunction is literal common membership. I did not inspect the prepared control and make no claim that arbitrary graph encodings cannot compute the same answer.

## Target dependence and limits

The proof is for the committed primary packet. The public native brief also describes replacing the right side of C3 by zero. Under that change, `(0,0,0,0)` satisfies all four predicates, whereas the unmodified geometric four-way intersection is still empty. Consequently this unchanged scene would fail that changed native law. No changed-target packet or run was read or tested here.

The construction relies on a sufficient family of four witnesses, each violating exactly one equation, and on inconsistency of all four. Native cases lacking either property require another construction or proof. No universal success, time advantage, human-comprehension advantage, or historical novelty is claimed. Elementary parity reasoning, finite conjunction semantics, and set-intersection geometry may derive from prior mathematical training.

## Per-target work and reproducibility

The target-specific work comprised interpreting the affine equations, proving the one-omission witness pattern, rejecting interval and pairwise-only readings, choosing four positive-area corner regions and four concave owned polygons, deriving witness extraction, constructing the scene, and checking the exact exported geometry. The mechanical ledger records one submission and no revisions. Internal conceptual reasoning was not instrumented or timed and is not reported as a measured search.

Run the complete output verification with:

```sh
python3 -B /workspace/scratch/19391672f94f/q185r2/runs/direct/check_solution.py
```

This reads only the invocation, its admitted native packet and generic modules, and this run's own artifacts. Its recorded result is `proof_checks.json`. The frozen service receipt remains the authority for acceptance and selection; these additional checks verify the proposed mathematical meaning and exported witness incidences.
