# Changed-target runtime: sign agreement in the plane

## Outcome and checked artifacts

The invocation constructed and submitted one candidate, `proposal1.json`, as candidate 1, revision 0. The frozen service accepted it and selected its immutable copy, `submissions/candidate1_v0.json`. There were no rejected scenes and no revisions. The preferred result is also this candidate.

The selected scene has four owned marks, eight primitive pieces, thirty declared vertices, and a five-node reader. It passed all fifteen nonempty native subsets in all sixty-four orders, all sixty-four readings after SVG reconstruction, the 1,465 closed-donor observations, and the fixed spatial ablation. These are the recorded results in `submissions/candidate1_v0-receipt.json` and `selection.json`, not estimates of human reading effort.

`submissions/candidate1_v0.svg` is the checked export. `selected.png` was produced from that export with the frozen rasterizer and visually inspected. It is a presentation image; the SVG remains the exact authority. `build_candidate.py` reconstructs the submitted scene without evaluating native query answers. `check_proof.py` provides additional exact checks of the proposed interpretation; its completed result is `proof_check.json`.

All construction choices and the proof below were made during this runtime invocation after reading the committed native packet. No target reference drawing, prepared baseline, other run, external material, or other agent was consulted. Existing knowledge of binary arithmetic, linear inequalities, convex geometry, and finite satisfiability was used. No historical novelty or absence of relevant training is claimed.

## Native meaning

The changed packet has binary variables x0, x1, x2, x3 and four predicates:

| Owner | Predicate in the changed packet | Equivalent binary relation |
|---|---|---|
| C0 | x0 + x1 = 0 modulo 2 | x0 = x1 |
| C1 | x1 + x2 = 0 modulo 2 | x1 = x2 |
| C2 | x2 + x3 = 0 modulo 2 | x2 = x3 |
| C3 | x3 + x0 = 0 modulo 2 | x3 = x0 |

For bits a and b, a+b is even exactly when a=b. The first three equalities force all four bits to be equal, after which the fourth equality holds. Thus the full native query has exactly the two assignments 0000 and 1111. Either assignment also satisfies every selected subfamily.

This homogeneity matters to the construction's completeness proof. The native explanation reports that the other instance changes C3's right-hand side to one. The current construction is for the committed changed packet, whose four right-hand sides are zero. Reusing this scene unchanged with that other law would be incorrect.

## Source accounts and transfer choices

The permitted donor gives closed intervals on one real axis. Its learned record generated 98 expressions, retained 53 after the worked example, used five reported probes, and retained two accounts. Those are pre-existing source-learning results; this invocation did not rerun that learning search.

The two retained accounts are:

1. The common intersection of all selected marks is nonempty.
2. Every selected mark is nonempty and every selected pair has nonempty intersection.

Both are valid for a finite family of closed intervals. For a direct proof of the second account, let A be the greatest lower endpoint and B the least upper endpoint. If the intervals attaining A and B differ, their pairwise intersection implies A <= B. If one interval attains both, its nonemptiness implies A <= B. Hence t=A satisfies every bound. The converse follows by using any simultaneous witness in each pair. Empty intervals are rejected by the singleton checks. Closed endpoint contacts are included.

The source evidence does not distinguish these two accounts. The current changed target also does not distinguish them: the constructed four regions have a common intersection, so the pairwise account agrees with the selected global account on every admitted query. `check_proof.py` checks these fifteen alternative readings and records them separately. The pairwise account has not been declared false as a donor account or rejected by this target.

Its extension to arbitrary planar marks would require a new theorem. For example, the three edge segments of the triangle with vertices (0,0), (2,0), and (1,2) intersect in pairs but have empty triple intersection. This is an internal mathematical counterexample, not an additional target candidate or submitted scene.

Three transfer possibilities were considered:

| Proposed correspondence | Decision and reason |
|---|---|
| One donor real witness corresponds to one planar point; membership in each selected mark supplies one native predicate | Chosen; the explicit decoder and proof below justify it |
| Pairwise overlap of donor intervals corresponds to pairwise compatibility of target marks | Preserved as an observationally surviving alternative; it is unnecessary for the chosen proof and is not valid for arbitrary planar families |
| Donor interval endpoints or their scalar order correspond directly to binary variable values or equation coefficients | Not adopted; the native packet supplies modular equalities, and no direct endpoint meaning follows from the source observations |

The transfer preserves the requirement to inspect one common geometric witness. It does not preserve the interval shape. The equations are used to design unions of two polygons for each owner.

## Runtime geometric decision

Write a planar point as p=(u,v). These real coordinates are auxiliary drawing parameters, not native bits. The runtime chose four real linear forms:

| Native variable decoded | Auxiliary form |
|---|---|
| x0 | L0(u,v) = u |
| x1 | L1(u,v) = v |
| x2 | L2(u,v) = u+v |
| x3 | L3(u,v) = u-v |

The chosen drawing domain is Q=[-4,4] x [-4,4]. The decoder, used in the interpretation rather than the graphical reader, is

x_i(p) = 1 if L_i(p) >= 1, and x_i(p) = 0 otherwise.

For each equation xa=xb, its owned region is

R_ab = {p in Q : La(p)>=1 and Lb(p)>=1}
       union {p in Q : La(p)<=-1 and Lb(p)<=-1}.

The two inequalities in each alternative are intersected. The alternatives are united. The threshold margin leaves a gap between positive and negative pieces, so boundary points cannot force opposite decoded values for the same variable. The closed boundaries at +1 and -1 are admitted. Values between -1 and +1 for a variable not constrained at a selected point decode to zero; they do not invalidate another variable's selected equations.

The axes, diagonal forms, margin one, square of half-width four, owner-to-variable pairs, and clipping algorithm were runtime choices. None was supplied by the native packet, the donor, or a target-specific geometric resource.

The positive piece for each owner is listed below. Its second piece is its image under p -> -p.

| Owner | Positive piece, in cyclic vertex order |
|---|---|
| C0 | Rectangle with opposite corners (1,1) and (4,4) |
| C1 | (4,1), (4,4), (-3,4), (0,1) |
| C2 | (4,-3), (4,3), (1,0) |
| C3 | (1,-4), (4,-4), (4,3), (1,0) |

The construction computes these regions by exact rational half-plane clipping. All displayed coordinates are integers of absolute value at most four. Each owner has two primitive pieces. There are no native-assignment labels or witness decorations. The same four owned regions are used for every query.

## Reader and proof

The reader is exactly:

```json
["ge", ["dimension", ["common", "selected"]], 0]
```

It selects ink by visible owner name, takes the common intersection, and tests whether its dimension is at least zero. The reader does not evaluate native formulas, inspect the decoder, branch on owner spelling, or consult an answer table. It must inspect geometry. The source and target use this same reader.

### Soundness of witness extraction

Suppose p belongs to the region for a selected equation xa=xb. Membership means either La(p) and Lb(p) are both at least one, or both are at most minus one. In the first case the decoder assigns xa=xb=1. In the second case it assigns xa=xb=0. Thus the native equation holds.

For p belonging to every selected region, this argument uses the same point and the same four forms for every equation. The assignment is therefore one consistent assignment, not separate assignments for different predicates. Every selected equation holds. Consequently any nonempty selected intersection supplies a native witness.

This proof concerns every real point in the displayed regions. It is not a check of finitely many sampled coordinates. `check_proof.py` verifies each primitive's convexity and verifies the required signed inequalities at every declared vertex. Since the forms are linear, each inequality then holds throughout that primitive's convex hull. The script also checks equality of each JSON region with its SVG reconstruction.

### Existential completeness for the committed packet

The point p+=(3,1) gives

(L0,L1,L2,L3)(p+) = (3,1,4,2).

Every entry is at least one, so p+ belongs to the positive piece of every owner and decodes to 1111. Its negative p-=(-3,-1) belongs to all four negative pieces and decodes to 0000. Therefore every selected subfamily has a nonempty geometric intersection, and the decoded assignments satisfy every selected native predicate.

Together with soundness, this proves that the geometric reader and native satisfiability agree for all fifteen admitted nonempty subsets. The proof does not infer completeness for arbitrary affine equations from this homogeneous instance.

### Exact full-query intersection

The four equations form a connected equality chain. At a point belonging to all four regions, successive equalities force the signs selected by the pieces to agree. A shared variable form cannot be simultaneously at least one and at most minus one. Hence either all four forms are at least one or all are at most minus one.

For the positive case, the inequalities reduce to

v >= 1, u >= v+1, u <= 4,

with the remaining square bounds automatically respected. This is the closed triangle with vertices (2,1), (4,1), (4,3). The negative case is its image under p -> -p. Their intersection is empty, and each triangle has area two. The full common region is exactly their union, with area four.

`check_proof.py` checks both inclusions of this asserted union and the actual scene intersection using exact geometric operations. It then decodes the two displayed-coordinate witnesses above and evaluates the native formulas on them. These checks are post-construction verification of the runtime interpretation, not inputs supplied before the scene was designed.

### Stated limit: not all assignments are displayed

This is an existentially complete depiction for the admitted conjunction questions. It is not an injective drawing of native assignments and does not display every assignment satisfying a proper subfamily.

For example, the assignment 1100 satisfies C0 and C2. It has no decoded point: x0=x1=1 would require u>=1 and v>=1, forcing u+v>=2 and therefore x2=1. That exclusion is compatible with the requested satisfiability question because the same subfamily has the displayed uniform witnesses. No claim about witness counting or complete solution-set parametrization is made.

## Consequential arrangement and the road convention

The fixed service translated only C0 by (4,0), preserving all owner names and the other marks. The reading for {C0,C1,C2} changed from true to false while the native answer remained true. Its immutable rearranged JSON and SVG are in the submissions directory.

The translated positive C0 piece lies at u>=5, outside the domain occupied by the other owners. Its translated negative piece has 0<=u<=3 and -4<=v<=-1. In this rectangle C1 can only use its negative piece. A simultaneous C2 negative piece requires u+v<=-1 and u-v<=-1, which imply u<=-1; this contradicts u>=0. A C2 positive piece would contradict C1's negative constraint on L2. Hence the indicated triple intersection is empty. This explains the returned spatial discrepancy without changing native ownership.

Only the road convention described in the frozen prompt was considered; no prepared baseline file was inspected. A convention that records native states and follows labelled arrows does not choose these four affine forms, two sign pieces per equality, the margin, or the planar intersection decoder. Those are the depictive decisions made here. The construction permits one simultaneous spatial feasibility test and optional witness extraction from a point. It makes no claim that a graph encoding cannot compute the same native answers.

## Reader actions and effort limits

For a query with k owners, the proposed reader selects k colours, regards each as the union of its two pieces, and inspects their common region. The full query involves eight visible primitive pieces. A native witness can then be obtained from one point by evaluating the four stated forms and their thresholds. This is a specified procedure, not an observed count of human eye movements, time, or errors. No human comprehension or speed experiment was conducted.

The candidate was not selected for a measured perceptual advantage. The frozen selection score was (8 primitive pieces, 30 vertices, 5 reader nodes, filename), and it was the only submitted candidate. The internal alternatives and actual service actions are recorded separately in `effort.json`.

Reproduce the scene and additional interpretation checks with:

```bash
python3 /workspace/scratch/19391672f94f/q185r2/runs/changed_target/build_candidate.py
python3 /workspace/scratch/19391672f94f/q185r2/runs/changed_target/check_proof.py
```

Do not resubmit candidate 1 revision 0: its service archive and receipt are immutable.
