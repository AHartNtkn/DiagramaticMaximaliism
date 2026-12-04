# Q140 resolved — show exact transfers and preserve the handoff setting

## 1. Design decision and results

Use a **finite diagram of local path relations with exact budget guards**. A visible port denotes an actual setting, or an explicitly specified connected subset of legal settings. A visible transfer denotes a checked continuous motion between its ports. Identify two ports only when the source equations prove equality of their settings. Keep a curved guard when the source gives a curved trade-off.

This construction handles both controls and their composition. It improves expressiveness over finite graphs with one fixed threshold pair per edge and prevents false handoffs caused by identifying equal readings with equal settings. An exact symbolic planner allowed the same preprocessing and retained relations can execute the same algorithms and ties the construction. No speed advantage over that baseline is claimed.

For the requested examples, with nonnegative limits:

| Native model and selected endpoints | Exact condition for a path |
|---|---|
| Unit arm, opposite assemblies at tool `(1,0)` | `(1+s)^2+t^2 >= 4` |
| Separate two-stage routes, `L` to `R` | `s >= 1 OR t >= 1` |
| Routes joined by the zero-reading middle stage | `s >= 1 OR t >= 1 OR (s >= 1/2 AND t >= 1/2)` |
| Changed arm lengths `3/2,1`, reselected opposite assemblies | `s >= 1/2 OR (1+s)^2+t^2 >= 25/4` |
| Composed example with opposite arm attachments and reading scales `1,1/3` | `t >= 1 OR [s >= 1/2 AND (1+s)^2+9*t^2 >= 4]` |

The following sections prove these statements. `reproduce.py` regenerates the native inputs, designs, positive and negative certificates, source-level checks, figures and operation transcripts. The executable producer has an explicit, checked source class. The general compact-semialgebraic construction is a theorem, not a claim that these Python files implement an unrestricted CAD backend.

## 2. Exact question and certificate meanings

The input is a compact semialgebraic set `X ⊆ R^n`, two continuous semialgebraic functions `f,g : X → R`, and finitely many algebraic selectable settings. Their descriptions use rational polynomials; algebraic settings are specified exactly. Define

\[
X_{s,t}=\{x\in X:f(x)\le s,\ g(x)\le t\}.
\]

A query has exactly three mathematical outcomes:

1. **Endpoint violation.** At least one chosen setting does not belong to `X_{s,t}`. Report the setting, its readings and the exceeded inequality.
2. **Path.** Both endpoints are legal and a continuous map `γ:[0,1]→X_{s,t}` joins them. Return formulas for the map, including an exact concatenation rule.
3. **Separation.** Both endpoints are legal and formulas specify disjoint relatively closed sets `A,B` with `A ∪ B = X_{s,t}`, source in `A` and destination in `B`.

For a separation, `A` and `B` are also relatively open: each is the complement of the other. A continuous interval cannot meet both. This is evidence against every possible source path, not only against routes drawn on the page.

Executable limits are rationals or real algebraic numbers. The public command accepts radicals or a rational defining polynomial and a rational isolating interval. Decimal floating-point inputs are rejected. The mathematical regions below apply to real limits without that computational encoding restriction.

There are two additional implementation outcomes: `unsupported` and invalid input/certificate. Neither means that a path is impossible. In particular, a recognizer may reject an equivalent polynomial presentation that it has not proved equivalent.

## 3. Structural theorem: what may be assembled

### 3.1 Closed-cover theorem

Let `X=P_1∪…∪P_m` be a finite cover by closed semialgebraic subsets. For a fixed budget `u=(s,t)`, split each `P_i∩X_u` into its connected subsets that are maximal under inclusion; write them as `K_{iα}(u)`. These are compact and semialgebraically path connected. Construct an undirected graph with one vertex for every nonempty `K_{iα}(u)`, and an edge precisely when two such sets intersect. Attach a legal selectable setting to all vertices whose sets include it.

**Theorem 1.** Two legal selectable settings are joined in `X_u` if and only if their attached vertices are connected in this graph.

**Proof.** An intersecting sequence of local sets supplies a path: choose a setting in each intersection, join successive chosen settings within the corresponding path-connected set, and concatenate. At every handoff, the arrival and departure settings are identical.

For the converse, group the local sets by graph-connected class. Each group has a compact union. Distinct groups have disjoint unions, and there are finitely many groups. Thus each union is relatively closed and relatively open in `X_u`. A continuous source path cannot go from one union to another. This argument does not assume that an arbitrary source path crosses piece boundaries only finitely many times. ∎

A refusal certificate is obtained by taking `A` to be the union of the local sets in the source's graph class and `B` to be the union of all the others. The formulas for those local sets are part of the certificate.

The theorem does not require convexity, contractibility, a one-dimensional source, or affine readings. What matters for route decisions is exact local path connectivity and exact intersection of the corresponding source sets.

### 3.2 One finite construction before choosing the query

Form the semialgebraic family

\[
E=\{(x,s,t):x\in X_{s,t}\},\qquad \pi:E\to\mathbb R^2.
\]

Compatible semialgebraic triviality gives a finite semialgebraic partition `R²=⊔ C` and fiber-preserving semialgebraic homeomorphisms

\[
h_C:F_C\times C\longrightarrow E\vert_C.
\]

They may be required to preserve every chosen `P_i` and each marked section `q_j×{u:q_j∈X_u}`. This is the standard compatible form of Hardt's theorem [2,3].

The general producer can therefore do the following, entirely before an endpoint/budget query:

1. Obtain a finite closed semialgebraic cover from the equations. For example, triangulate `X` compatibly with the marked settings and use images of closed simplices. This does **not** presume that both readings become affine on the triangulation.
2. Compute a compatible trivialization of `E` over a finite partition of the budget plane, including its one- and zero-dimensional strata.
3. Choose an algebraic sample in each nonempty budget stratum. At that sample, compute the local path-connected sets and their intersections.
4. Choose a local hub and an exact intersection setting for each relevant adjacency. Compute semialgebraic paths from hubs to intersection settings and marked settings.
5. Transport these finite paths and local sets by `h_C`. Because marked sections have singleton fibers, their preimages in `F_C` are fixed points. The transported paths have the required marked endpoints for every budget in `C`.
6. Retain the formulas, exact local adjacency, witness families and inverse-coordinate maps. A query locates its budget stratum and traverses the retained adjacency.

Path construction and descriptions of semialgebraic connected sets are exact symbolic tasks [4]. All use of trivialization, triangulation, algebraic sampling, elimination and roadmaps belongs to preprocessing and is charged. There is no asserted small upper bound for the complete retained atlas in terms of the compact source description.

This gives reusable local evidence across all selected pairs and across entire budget strata. It is not a list of final frontier curves indexed by endpoint pair.

### 3.3 Why exact checking is possible in the general class

A proposed semialgebraic graph of a path can be checked for totality and uniqueness on `[0,1]`, the required endpoint values, source membership, both reading inequalities and continuity. Continuity is a first-order real formula: for every parameter `u` and every `ε>0`, there is `δ>0` such that every `v∈[0,1]` with `|u−v|<δ` has squared image distance below `ε²`. Quantifier elimination can check it.

Likewise, a negative checker verifies `A∩B=∅`, `A∪B=X_u`, the endpoint memberships and relative closedness. Relative closure can be expressed using arbitrarily small positive radii and an existential nearby point. These are finite first-order formulas over the reals [4].

The delivered restricted checkers replace this expensive general procedure with exact affine convexity, the arm identities below and equality tests at every handoff. They never use a finite collection of sampled path positions as a proof of a continuous bound.

### 3.4 Finite attachments and the exact criterion for a useful simplification

Suppose distinct closed pieces meet at only finitely many settings. Derive those settings from intersections of the source equations; add the selectable settings. These are the ports. For piece `P_i`, retain:

\[
L_i(u,p)=[p\in P_i\cap X_u],\qquad
R_i(u,p,q)=[p\text{ and }q\text{ are joined in }P_i\cap X_u].
\]

Each true relation has a local path witness. A false relation comes with sufficient local separation information to partition the entire legal part of the piece. At global assembly, identify ports at equal source settings and take the transitive closure of the local relations.

**Theorem 2.** This computes all selected-pair decisions exactly. Two local designs with the same interface settings and readings are interchangeable in every finite context attached at those interfaces exactly when they preserve the legal-port predicates and the budget-dependent path relation.

**Proof.** Sufficiency follows from Theorem 1 and relational composition. For necessity, if a legal pair has different local connectivity, attach two separate terminal intervals at that pair, with constant readings equal to their attachment readings. At that budget the terminal-to-terminal query distinguishes the two local designs. A disagreement on legality is already observed by selecting the port as an endpoint. ∎

For a global refusal, all ports of a given local path-connected set must receive one side label. Assign any legal sets meeting no port to either side and retain their formulas as well. Such sets cannot be omitted: an omitted legal interval would make a purported partition incomplete.

This is the actionable criterion shared with the symbolic planner: **retain exactly the interface legality and path relation needed by the contexts, together with checkable lifts and full source partitions**. Equality of readings or tool position is insufficient grounds for identifying ports.

### 3.5 Geometry of the budget regions

For fixed selectable `p,q`, the set

\[
\mathcal B_{pq}=\{(s,t):p\leadsto q\text{ in }X_{s,t}\}
\]

is semialgebraic by the finite budget atlas and is upward closed by inclusion of sublevel sets. It is also closed.

To prove closedness, let feasible budgets converge to `u`. For every positive integer `n`, a sufficiently close feasible budget is coordinatewise at most `u+(1/n,1/n)`, so `p,q` belong to the same compact connected set maximal in that enlarged sublevel. Those sets are nested as `n` increases. Their intersection is connected, includes `p,q`, and lies in `X_u`. The semialgebraic connected set of `X_u` that includes this intersection is path connected. Thus `u` is feasible. Equality cases must therefore be retained, not rounded to a neighboring failing region.

## 4. Arm control: infer the branch change from the equations

![Arm source, exact budget boundary and assembly ports](figures/arm.png)

### 4.1 Native source and selectable settings

The task supplies

\[
X=\{(a,b,c,d):a^2+b^2=c^2+d^2=1\},
\quad p=(a+c,b+d),
\quad f=|a+c-1|,\quad g=|b+d|.
\]

This is a compact torus in direction coordinates. No joint stops or collision constraints are added. The usual 2R equations are the source convention [1]. The two prescribed selectable settings are

\[
P_+=(1/2,\sqrt3/2,1/2,-\sqrt3/2),\qquad
P_-=(1/2,-\sqrt3/2,1/2,\sqrt3/2).
\]

The additional nonsingular setting chosen here is

\[
C=(3/4,\sqrt7/4,3/4,-\sqrt7/4).
\]

Its tool position is `(3/2,0)`, and its readings are `(1/2,0)`. Every mark is algebraic and can be checked directly in the two norm equations.

### 4.2 Derived singular contacts

Set

\[
\Delta=ad-bc,\qquad r^2=(a+c)^2+(b+d)^2.
\]

Using the norm equations gives

\[
(ac+bd)^2+\Delta^2=1,
\qquad ac+bd=(r^2-2)/2,
\qquad
\boxed{4\Delta^2=r^2(4-r^2).}
\]

At `P+`, `Δ<0`; at `P−`, `Δ>0`. Every branch-changing path must pass through `Δ=0`, and hence through tool radius `0` or `2`. These contacts are derived from the source, not supplied as milestones.

For `s,t≥0`, the legal tool positions lie in

\[
Q_{s,t}=[1-s,1+s]\times[-t,t].
\]

If `(1+s)²+t²<4`, then `s<1`, so this rectangle excludes radius `0`; every point in it has radius strictly below `2`. Consequently `Δ` never vanishes anywhere in the legal source set. The formulas

\[
A=X_{s,t}\cap\{\Delta<0\},\qquad
B=X_{s,t}\cap\{\Delta>0\}
\]

are a complete relatively clopen separation. They distinguish `P+` and `P−`. The strict signs define closed subsets relative to this legal set because determinant zero has been excluded throughout it.

Conversely, assume `(1+s)²+t²≥4`. Put

\[
x_*=1+\min(s,1),\qquad y_*=\sqrt{4-x_*^2},\qquad
p_\lambda=(1+\lambda(x_*-1),\lambda y_*),\quad 0\le\lambda\le1.
\]

Then `y_*≤t`, every `p_λ` lies in the legal rectangle, and `1≤‖p_λ‖≤2`. For any nonzero tool point of radius at most `2`, define

\[
\kappa(p)=\sqrt{1/\|p\|^2-1/4},\qquad
J(x,y)=(-y,x),
\]
\[
F_\sigma(p)=\bigl(p/2+\sigma\kappa(p)Jp,\ p/2-\sigma\kappa(p)Jp\bigr),
\qquad\sigma\in\{+1,-1\}.
\]

Each parenthesized pair consists of two unit direction vectors whose sum is `p`. Follow `F_+(p_λ)` from `λ=0` to `1`, then `F_-(p_λ)` from `1` to `0`. At the contact `‖p_*‖=2`, `κ=0`, so both formulas give precisely `(p_*/2,p_*/2)`. The consecutive motions agree as settings, not merely as tool coordinates. This proves

\[
\boxed{P_+\leadsto P_-\iff s\ge0,\ t\ge0,\ (1+s)^2+t^2\ge4.}
\]

It also supplies a continuous semialgebraic family of paths; split the parameter range at `s=1` if a single displayed expression is desired on each budget region.

### 4.3 Required tests, first contact and reusable evidence

| Limits | Exact calculation | Result and certificate |
|---|---|---|
| `(1/2,1)` | `9/4+1=13/4<4` | `Δ<0` versus `Δ>0` separation |
| `(1/2,3/2)` | `9/4+9/4=9/2>4` | The two inverse lifts meet at `(3/2,√7/2)` |
| `(1/2,√7/2)` | `9/4+7/4=4` | First contact; the same path is legal |

For the third mark, the positive branch over the radial interval from tool `(1,0)` to `(3/2,0)` supplies `P+→C` whenever `C` is legal. It needs no new budget solver. Thus over the entire region

\[
1/2\le s<1,\qquad 0\le t<\sqrt{4-(1+s)^2},
\]

the same retained evidence proves `P+↔C`, refuses `P−↔P+`, and refuses `P−↔C`. At `(1/4,1)`, a query involving `C` instead reports the horizontal endpoint violation `1/2>1/4`.

At a quarter of the concatenated first-contact motion, the tool is

\[
p=(5/4,\sqrt7/4),\qquad\|p\|^2=2,
\]

and the upper-branch setting is

\[
\left((5-\sqrt7)/8,(5+\sqrt7)/8,(5+\sqrt7)/8,(\sqrt7-5)/8\right).
\]

Both squared direction norms are exactly `1`; adding the directions gives the stated tool point. At the contact itself, both directions equal `(3/4,√7/4)`. These substitutions and the source equations are recorded in `transcripts/kinematics.json`.

### 4.4 Equivalent relative-joint presentation and actual angular motion

Use relative direction coordinates `(u,v)` for the second joint. The exact coordinate change and its inverse are

\[
u=ac+bd,\quad v=ad-bc;
\qquad c=au-bv,\quad d=bu+av.
\]

Both maps are polynomial of degree two on the two unit circles and are inverse there. The relative source is

\[
a^2+b^2=u^2+v^2=1,
\quad p=(a+au-bv,\ b+av+bu),
\]
\[
f=|a+au-bv-1|,\qquad g=|b+av+bu|.
\]

The producer receives those equations and readings, detects the polynomial form, and derives the same guard. Its determinant is now simply `v`. The relative mark for `P+` is `(1/2,√3/2,-1/2,-√3/2)`; for `P−` the sine signs reverse; for `C` the relative direction is `(1/8,-3√7/8)`. At the quarter-motion setting above it is exactly `(0,-1)`.

The usual angular equations [1] are

\[
p=(L_1\cos\theta_1+L_2\cos(\theta_1+\theta_2),\
L_1\sin\theta_1+L_2\sin(\theta_1+\theta_2)),
\]
\[
\cos\theta_2=\frac{\|p\|^2-L_1^2-L_2^2}{2L_1L_2},
\quad
\theta_1=\operatorname{atan2}(p_y,p_x)
-\operatorname{atan2}(L_2\sin\theta_2,L_1+L_2\cos\theta_2).
\]

For the unit first-contact motion, the start angles can be taken as `(π/3,-2π/3)`, the contact angles as `(atan2(√7,3),0)`, and the final angles as `(-π/3,2π/3)`. Continuous angle lifts are recovered from the certified direction path by choosing the initial angles and unwrapping subsequent `atan2` values continuously. A fixed principal-value chart without its periodic identifications is not substituted for the torus.

`kinematics_audit.py` checks the exact direction and relative-coordinate identities and separately evaluates these conventional trigonometric formulas numerically. The numerical values are a comparison transcript, not the proof. Pointwise forward evaluation or two inverse solutions at one tool position do not establish branch-to-branch connectivity; the determinant/contact argument supplies that missing global statement.

Translation and recovery are charged. With the unit direct directions already supplied, forward readings need two coordinate additions, one subtraction and two absolute values. Direct/relative conversion uses four multiplications and two additions/subtractions each way. Using angles introduces trigonometric or inverse-trigonometric evaluation and continuous chart selection. Returned paths use exact algebraic direction formulas; angle evaluation is additional work for an angular device interface.

### 4.5 A physical change

Change the link lengths to `L1=3/2,L2=1` and reselect the two assemblies at tool `(1,0)`:

\[
P'_\pm=((3/4,\ \pm\sqrt7/4),\ (-1/8,\ \mp3\sqrt7/8)).
\]

The readings remain the task's horizontal and vertical tool excursions, now computed by the changed forward equations. For general positive rational lengths put `ρ=|L1−L2|`, `R=L1+L2`. With scaled readings `α|p_x−1|,β|p_y|`, write `S=s/α,T=t/β`. The source gives

\[
4L_1^2L_2^2\Delta^2=(R^2-\|p\|^2)(\|p\|^2-\rho^2).
\]

For the supported nonsingular radial marks `1≤p_x<R`, `ρ<1<R`, opposite branches connect exactly when their endpoints are legal and

\[
\boxed{S\ge1-\rho\quad\text{or}\quad(1+S)^2+T^2\ge R^2.}
\]

Necessity follows from the determinant identity and exclusion of both singular radii when the two inequalities fail. For sufficiency, reach `(ρ,0)` radially when `ρ>0` and the first inequality holds. Otherwise use the outer contact and inverse lifts. When `ρ=0` and only the folded contact is available, the two radial inverse lifts need not agree as settings at tool zero. The implementation inserts a rationally parametrized half-circle of folded configurations `(u,-u)` to connect them. This prevents a second false handoff.

For the changed lengths, `ρ=1/2,R=5/2`. At `(s,t)=(1/2,0)`, travel along tool positions `x:1→1/2` and return on the other branch. At the contact the directions are `(1,0),(-1,0)`. The original unit arm fails at `(1/2,1)`, while the changed arm passes already at `(1/2,0)`. The compiler infers the new lengths and radii from the supplied coefficients.

## 5. Two operating routes: same readings, different legal movement

![Separate and joined routes, clipped source intervals and budget regions](figures/routes.png)

### 5.1 Rational native models

Choose source settings

\[
L=(0,0),\quad U=(1,1),\quad D=(1,-1),\quad R=(2,0).
\]

For each stage from `A` to `B`, write `q(λ)=(1−λ)A+λB`, `0≤λ≤1`. If its prescribed peak pair is `(h,k)`, set

\[
(f,g)=2\min(\lambda,1-\lambda)(h,k).
\]

Use stages `LU,UR,LD,DR` with the task's peaks `(1/2,0),(1,0),(0,1),(0,1/2)`. Split at `λ=1/2` only to specify the native affine law: the joint reading graph is a union of eight closed rational line segments in `(q_x,q_y,f,g)`. The second model adds the segment `UD` with both readings zero. All four rest/intermediate settings are selectable.

A line-segment record is a compact syntax for rational polynomial equations and inequalities. For endpoints `A,B` in the joint reading graph, choose any changing source coordinate `j`, set `λ=(q_j−A_j)/(B_j−A_j)`, impose every remaining coordinate equation `z_i=A_i+λ(B_i−A_i)`, and impose `0≤λ≤1`. `pl.formula_text` emits that formula. These records specify affine laws, not route answers or diagram adjacency.

The producer derives intersections after projection to the setting coordinates, checks agreement of readings at them, splits the affine intervals there and at selected settings, and constructs the exact local adjacency. It also handles overlaps. If two affine laws give different readings at one setting, it rejects the claimed function.

Both models have precisely the same attained reading pairs:

\[
([0,1]\times\{0\})\ \cup\ (\{0\}\times[0,1]).
\]

The lower route has horizontal peak `0` and the upper route has vertical peak `0`, proving the two separate zero-optimum statements. Neither statement supplies one route respecting the pair `(0,0)`.

A one-reading merge tree can report either individual bottleneck. Its rest-to-rest bottleneck entry is zero for each reading in both models. Those two entries do not decide whether a single path respects a joint budget; the joint local relations do.

### 5.2 Derived local transfers and the two answers

A full stage with peak `(h,k)` passes exactly when `s≥h,t≥k`: necessity follows by evaluating its midpoint and sufficiency by its affine halves. For the four stages define

\[
a=[s\ge1/2],\quad b=[s\ge1],\quad c=[t\ge1],\quad d=[t\ge1/2].
\]

The producer may show a complete stage as a line carrying its guard, while retaining its two affine lifts. The separated `L→R` condition is `a∧b OR c∧d`, hence `b OR c`. Adding `UD` adds the mixed route `LU,UD,DR`, giving `b OR c OR(a∧d)`.

At `(1/2,1/2)`, the joined model returns the exact source path through

\[
(0,0),\ (1/2,1/2),\ (1,1),\ (1,-1),\ (3/2,-1/2),\ (2,0).
\]

Linear interpolation between consecutive points follows one native affine law. Successive vertices are identical settings, so the five legs concatenate. Its largest readings are exactly `(1/2,1/2)`.

For the separated model, parametrizing each complete stage from its first named endpoint gives the following full separation at the same budget:

\[
A=LU\ \cup\ UR([0,1/4])\ \cup\ LD([0,1/4]),
\]
\[
B=DR\ \cup\ UR([3/4,1])\ \cup\ LD([3/4,1]).
\]

The two omitted middle intervals are illegal because their respective active reading exceeds `1/2`. The displayed `A,B` are disjoint compact sets and cover every legal setting. They include `L` and `R`, respectively. The executable certificate states the corresponding exact clipping intervals for all eight native affine segments.

### 5.3 All four selectable points use the same retained evidence

The following table is a derivation from the four stage guards and optional zero stage. It is not stored as the producer's data structure. All rows presume `s,t≥0`.

| Pair | Separated model | Joined model |
|---|---|---|
| `L,U` | `a` | `a OR c` |
| `D,R` | `d` | `b OR d` |
| `U,R` | `b OR(a AND c)` | `b OR d` |
| `L,D` | `c OR(b AND d)` | `a OR c` |
| `U,D` | `(a AND c) OR(b AND d)` | true |
| `L,R` | `b OR c` | `b OR c OR(a AND d)` |

For example, the same verified `LU` stage and its inequality `s≥1/2` support the direct `L→U` query and longer mixed routes whenever the other local transfers pass. One reads the stage evidence once; a fresh endpoint pair does not require a fresh geometric solver.

### 5.4 Re-encoding and growing arrangements

Re-encode the entire feasible set by the rational affine bijection

\[
(X,Y)=(2x+y+3,x+y-2),\qquad
(x,y)=(X-Y-5,2Y-X+7).
\]

Transform every native affine law and marked setting, then run the producer anew. It receives no original adjacency or inverse map as a connectivity hint. At `(1/2,1/2)` the joined model's returned path is

\[
(3,-2),\ (9/2,-1),\ (6,0),\ (4,-2),\ (11/2,-1),\ (7,0).
\]

The separated model again produces a full sublevel separation, now in `(X,Y)` coordinates. Applying the displayed inverse recovers exactly the earlier path or separating sets. The translation work is the affine substitution in every source record and each returned vertex, and is charged.

For `n` concatenated joined choices, identify the actual setting `R_i=L_{i+1}`. The producer derives this identity from coordinates. There are `9n` affine source segments, `7n+1` retained geometric vertices, `9n` edges, and `3n+1` distinct selectable rest/intermediate settings. The native coordinates have bit size `O(log n)`. At `(1/2,1/2)`, the end-to-end path has `5n` affine legs. Source files and verified queries for `n=4,16` include both long routes and local endpoint queries using the same design.

An explicit answer record for every unordered selectable pair would have quadratic record count. The local design has linear record count for this family. A symbolic planner using the same local relations receives the same saving; this is a comparison with explicit pair enumeration, not a lower bound against compressed symbolic answers.

## 6. Compose the two effects and expose the incompatible handoff

![Composed source transfers and exact joint budget region](figures/hybrid.png)

### 6.1 Rational equations, without supplied branch or junction annotations

The hybrid source uses seven setting coordinates `(z,w,a,b,c,d,k)` and always imposes

\[
k^2=3,\qquad k\ge0.
\]

This encodes the algebraic constant with rational polynomials. The arm clause fixes `z=w=0`, imposes the two unit-circle equations, and uses readings

\[
f=|a+c-1|,\qquad g=|b+d|/3.
\]

Its two zero-reading attachment settings are

\[
P_\pm=(0,0,1/2,\pm k/2,1/2,\mp k/2,k).
\]

Choose external settings

\[
L=(-3,0,0,0,0,0,k),\quad R=(3,0,0,0,0,0,k),\quad
D=(0,-2,0,0,0,0,k).
\]

Attach a triangular stage `L→P+` with peak `(1/2,0)`, a stage `P−→R` with peak `(1/2,0)`, and lower stages `L→D,D→R` with peaks `(0,1),(0,1/2)`. Every stage is split into two affine-law clauses. Its endpoints are affine in `k`, so eliminating the interval parameter produces rational polynomial equations of degree at most two.

For example, along the first half of `L→P+`, `−3≤z≤−3/2`, the equations include

\[
w=0,\quad 6a=z+3,\quad6c=z+3,\quad
6b=k(z+3),\quad6d=-k(z+3),
\]

and the readings are `f=(z+3)/3,g=0`. Its second half uses the same setting equations, `−3/2≤z≤0`, and `f=−z/3,g=0`. Thus no irrational affine coefficient is silently treated as rational.

`hybrid_opposite.source.json` consists only of those polynomial clauses, piecewise reading expressions and five marked settings. A clause does not state that it is an arm, a stage, a branch, a cut or a junction. The compiler substitutes the isolated algebraic constant, detects affine rank-one laws or the pair of circle equations, derives intersections, checks reading agreement and obtains the port identities. The polynomial embedding is part of the native feasible set; the diagram is generated from it.

### 6.2 Refusal and repair on the same move

At `(s,t)=(1/2,0)`, the incoming stage reaches `P+`, and the outgoing stage from `P−` reaches `R`. Both local steps are individually feasible. Their handoff settings differ in the two sine coordinates. A single visual junction labelled only “tool `(1,0)`, readings `(0,0)`” falsely concatenates them.

The repaired diagram keeps both ports. Their exact transfer guard is

\[
(1+s)^2+9t^2\ge4.
\]

At `(1/2,0)` the guard is false and the lower route also fails. A complete source separation assigns the incoming stage and the legal negative-determinant arm subset to one side; it assigns the outgoing stage, the positive-determinant arm subset and any unattached legal lower-route settings to the other. The certificate explicitly labels all clipped source clauses, including singleton legal intervals.

At `(1/2,√7/6)` the guard becomes equality. The inserted arm motion follows the very same tool segment used in the unit control; its vertical reading is scaled by `1/3`. The whole route has four affine legs and one arm transfer, with two continuous inverse-kinematics pieces. Every full seven-coordinate handoff is checked for equality.

The complete `L→R` condition is

\[
\boxed{t\ge1\quad\text{or}\quad
\bigl(s\ge1/2\ \text{and}\ (1+s)^2+9t^2\ge4\bigr),}
\]

with `s,t≥0`. In particular, `(1/2,1/2)` passes and `(1/2,0)` fails.

The companion source `hybrid_same.source.json` changes only the outgoing attachment to `P+`. At `(1/2,0)`, its `L→R` query passes through that identical assembly. Its distinct `P−` mark still cannot reach `P+` at the same budget. This verifies that the repair preserves source identity rather than simply drawing a convenient extra connection.

### 6.3 A checkable source condition on fresh members

The implemented hybrid recognizer warrants its result only after checking all of the following from the input:

1. Each clause states the positive algebraic constant and normalizes either to a bounded closed affine interval with affine nonnegative readings, or to a unit-arm law with fixed layout coordinates and positive rational reading scales.
2. Different arm clauses have different fixed layout coordinates and hence are disjoint.
3. A stage/arm intersection is finite and transverse in at least one layout coordinate. Its exact setting satisfies the arm equations.
4. Every attachment or selectable setting on an arm is one of its two nonsingular assemblies at tool `(1,0)`.
5. Readings agree at every inferred intersection. Stage-stage crossings and overlaps are checked exactly.

The number of arm clauses and affine intervals is not fixed. Finite concatenations and branching choices with disjoint arm layouts, rational scale choices and independently chosen attachment assemblies satisfy the same checks. The closed-cover theorem proves the assembly rule for every accepted member.

Cases needing another intersection law, arbitrary extra joint constraints, unsupported reading expressions or an unrecognized algebraic embedding produce `unsupported` with a reason. They are eligible for the general semialgebraic method, but this executable does not silently invoke or pretend to implement it. The exact equivalence of the requested relative-joint arm presentation and the affine stage re-encoding is demonstrated; no claim of recognition under every equivalent Boolean reformulation is made.

## 7. What the reader can infer, and what simpler drawings cannot express

### 7.1 Visible vocabulary and assembly rule

The diagrams use the following conventions, chosen by this design:

| Visible part | Exact interpretation | Inspection or computational cost |
|---|---|---|
| Named solid point | One selectable or derived source setting | Read its coordinate key; exact equality if a handoff is in question |
| Stage line with a peak guard | A local interval path and its affine source lift | Evaluate two threshold comparisons; inspect its two endpoint joins |
| Two arm branch ports | Distinct assemblies, labelled by determinant sign | One source identity and one sign distinction, reused across queries |
| Dashed arm transfer | A local path available under the printed curved guard | For unit scales: one addition, two squares, one addition, one comparison, after legality |
| Highlighted route | Sequence of local certified transfers | `k` transfers require `k` local lookups and `k−1` handoff checks |
| Highlighted cut/side labels | Formulas partitioning the entire legal source set | Inspect all local pieces incident to the cut; full audit checks source coverage as well |
| Budget shading and a boundary | Plot of an exact semialgebraic predicate | Visual guidance; exact decision requires the guard when the pixels are ambiguous |

A selected-pair route search costs graph traversal, not a glance of constant cost for arbitrary growing designs. A person can follow the highlighted route, or inspect the source side and the disabled transitions to the other side. A complete proof of refusal also requires the stored interpretation of that graph cut as a separation of all legal settings.

At a stage junction, handoff means equality of the source setting. At an arm branch transfer, a new legal continuous path through a singular setting is required. These are different meanings and are drawn differently.

### 7.2 Finite threshold graphs cannot be exact for the arm

Suppose a finite graph has fixed edge labels `(a_e,b_e)` and an edge passes just when `s≥a_e,t≥b_e`. A fixed path passes on the upper rectangle

\[
[\max_e a_e,\infty)\times[\max_e b_e,\infty).
\]

Any connecting walk has a simple connecting path. A finite graph has only finitely many simple paths, so the feasible region for a vertex pair is a finite union of such upper rectangles. Adding any finite number of auxiliary vertices preserves this conclusion.

The arm has the strictly decreasing Pareto arc

\[
\{(s,\sqrt{4-(1+s)^2}):0\le s\le1\}.
\]

Every point of this arc is a distinct minimal feasible pair. A finite union of upper rectangles has only finitely many minimal corner pairs. Thus no graph of the stipulated fixed-threshold kind can represent the arm exactly. This is an expressiveness obstruction, not a complexity estimate.

The stronger diagram replaces a fixed threshold pair by a retained exact semialgebraic guard and retains the local lift. The symbolic baseline can do exactly the same. The stage control itself needs only fixed threshold pairs after its junctions have been correctly derived.

### 7.3 Resolution and ambiguous limit readings

The PNG arm figure is 1950×645 pixels. Its budget panel has approximately 585 horizontal and 493 vertical pixels over `[0,1.15]×[0,2]`, or about `0.00196` and `0.00406` budget units per pixel. The exact measured dimensions and scales are in `figures/resolution.json`; SVG versions permit enlargement but do not turn a finite display into an exact real-number comparator.

At `s=1/2`, the two rational vertical limits

\[
t_-=1322875/10^6,\qquad t_+=1322876/10^6
\]

lie on opposite sides of `√7/2`. They differ by one millionth, far below one pixel at the stated scale. The plotted positions cannot distinguish their decisions. Direct substitution gives

\[
(3/2)^2+t_-^2-4<0,
\qquad (3/2)^2+t_+^2-4>0.
\]

The exact query/checker resolves them; the image alone is marked insufficient near its boundary. More generally, if a pixel uncertainty rectangle intersects both truth regions of a printed guard, its visual classification is ambiguous. A certified interval can resolve it only when the whole interval satisfies one decision; equality uses the exact algebraic encoding. No printed line thickness is interpreted as slack in the model.

## 8. Implementation, accounting and the symbolic comparison

### 8.1 Delivered producer and checker

Run `python reproduce.py` from this directory. For a single model:

```sh
python produce.py compile examples/arm_unit_direct.json arm.design.json
python produce.py query arm.design.json 'P+' 'P-' '1/2' 'sqrt(7)/2' contact.json
python produce.py check examples/arm_unit_direct.json contact.json
```

`produce.py` dispatches all three source grammars. It also records source provenance and artifact checksums. A checksum detects an edited artifact; it does not replace the mathematical source checker.

The reusable template programs are part of the loaded interpreter. In particular, an arm design stores its inferred lengths, scales, coordinate chart, marks and guard; `arm.py` stores the general lift and separation algorithms and instantiates their formulas at query time. The per-model byte table below excludes that shared program. `transcripts/engine_sizes.json` separately charges the complete producer/query/checker program files, loaded once, as well as recording their versions and hashes. Total retained material is the shared interpreter plus the per-model design, not the JSON alone.

The arm compiler matches polynomial coefficients under coordinate permutations, infers lengths and scales, reduces the determinant identity modulo the supplied norm equations, and checks all marks. Its query evaluates stored predicates and emits one to three exact motion primitives. Its checker verifies the actual formula endpoints, quadratic radius extrema, reading bounds and all consecutive coordinate equalities. The accepted inverse-line certificate chart uses nonnegative tool `x`; all emitted witnesses satisfy that condition.

The affine compiler computes all source-segment intersections, validates single-valued readings and splits the intervals. Queries clip the stored laws exactly. Positive checking uses affine convexity; negative checking independently validates clipping, complete coverage and absence of intersections between oppositely labelled legal segments.

The hybrid compiler recognizes the rational clauses described above and assembles these same local rules. Its source checker validates each path leg and every handoff. For refusals it checks all clipped stage clauses, legal arm subsets and their attachments. A branch-split arm row is allowed only when the guard excludes determinant zero; an open guard requires a whole-set side label.

All exact arithmetic and root isolation occur in the local process through SymPy. No service call, sampled grid or numerical connectivity test is hidden behind the reported result. `unsupported` returns exit code 2. Invalid input or an invalid certificate returns exit code 1.

### 8.2 Separate costs

Let `N` be compact source size, `D` a polynomial degree bound, `B` coefficient/encoding bit size, `V,E` retained graph sizes, `G` the number of local guard instances evaluated and `k` the number of output transfers.

| Phase | Work charged |
|---|---|
| Native input | Boolean/formula or circuit description, coefficients, algebraic marked-point encodings, coordinate conventions |
| Source translation | Polynomial normalization, affine substitution or direct/relative coordinate conversion; expanded degree or circuit size is recorded |
| Preprocessing | Exact intersections, scalar sign/root work, polynomial identity checks, mark validation; any general solver would be charged here |
| Retained design | Local coordinate data, guards, port identity/adjacency, lift formulas and separation rules |
| Loaded query | Endpoint legality, evaluated guard instances, exact arithmetic, clipping and graph traversal |
| Route output | `k` local descriptors plus explicit vertices or formulas; flattened path length and output bytes are separate |
| Source audit | Reread native model, revalidate source identities and witness conditions; this is additional to the query |
| Rendering/inspection | Derived display chains/guards, curve sampling for pixels, layout and raster work, reading the highlighted transfers and equalities; samples never certify a path |

With a dictionary of canonical exact vertex keys, local guard evaluation takes `G` exact predicate evaluations and reachability takes `O(V+E)` graph operations. Equal expressions on different arm copies are not memoized by the prototype and count as separate guard instances. The supplied implementation also uses exact equality fallback scans when two algebraic expressions have different strings, so the generic algebraic worst case can be quadratic in generated vertices. Each sign/root operation has its actual algebraic degree and coefficient-bit cost; it is not counted as one bit operation.

The figure builds are offline producer work. They read and compile their source fixtures, contract unmarked degree-two chains of the retained adjacency, and compute each displayed peak by exact maxima along its chain. For the small stage-control frontier plots, the renderer enumerates simple displayed paths and removes dominated threshold pairs; this enumeration can be exponential on general graphs and is not used by the loaded query engine. `figures/figure_design_trace.json` records the source/design hashes and the primitive edge and source-segment IDs for every displayed chain. Display layout positions and colors remain chosen conventions.

The unified file CLI additionally parses and hashes its serialized designs and certificates, with work linear in their serialized byte lengths before mathematical checking. The core query counters in the table below exclude these optional provenance envelopes; the supplied envelope code and output bytes are charged separately. No hash operation is treated as a proof of source validity.

The affine producer uses pairwise intersection tests: `m(m−1)/2` for `m` source segments. Exact clipping is linear in retained edges before equality fallback. A refusal checker can perform quadratic cross-side intersection work. None of that work is described as free inspection.

For direct unit-arm inputs, the source norm and reading-graph equations have degree at most two. In relative coordinates, the setting equations still have degree two, while squaring a quadratic absolute-value argument yields degree four in the full reading graph. The hybrid rational equations have degree at most two. Rational affine source graphs have degree one. Algebraic marks in these fixtures use square roots; arbitrary accepted query roots carry their own defining degrees and isolating encodings.

For the general theorem, let `T_pre` denote the actual cost of the chosen constructive trivialization/triangulation/roadmap backend and `B_design` the full retained output size. Both must be reported if that backend is used. No elementary CAD bound is silently asserted to cover an entire atlas of explicit homeomorphisms.

### 8.3 Reproducible measurements

`metrics.py` records compact JSON bytes, producer/query/audit elapsed times and available exact operation counters separately. The following structural measurements are from that script; byte counts exclude pretty-print whitespace and provenance envelopes.

| Source | Source bytes | Retained bytes | `V` | `E` | Exact query sign tests at `(1/2,1/2)` | Path or refusal output |
|---|---:|---:|---:|---:|---:|---|
| Separated routes | 603 | 1,064 | 8 | 8 | 115 | 8 source partition rows |
| Joined routes | 641 | 1,138 | 8 | 9 | 72 | 5 affine legs |
| 4 joined copies | 2,035 | 3,877 | 29 | 36 | 270 | 20 affine legs |
| 16 joined copies | 7,714 | 15,117 | 113 | 144 | 1,062 | 80 affine legs |

The respective preprocessing pair-test counts are `28,36,630,10296`. The respective affine-coordinate evaluation counts for those loaded queries are `96,72,288,1152`. The difference between positive and negative query counters includes constructing the requested full witness, not only deciding reachability.

The direct and relative unit-arm native inputs take 271 and 291 compact JSON bytes; their retained designs take 791 and 789 bytes. They retain one branch-change guard and two branch labels, with three marks. The opposite-attachment hybrid takes 1752 source bytes and 3639 retained bytes, with nine affine-graph vertices and eight affine edges plus its arm relation. Its positive route has four affine legs and one arm transfer. The full ledger records witness sizes and source-check costs as well.

These sizes are properties of the supplied serialization and examples, not lower bounds on all symbolic encodings. Elapsed times are machine-specific. Fresh planning/QE calls after loading are zero for the delivered query engines. Exact arithmetic, parsing of algebraic limits, root isolation when needed and output construction are still charged.

### 8.4 The strengthened symbolic baseline

Give the baseline the identical source model, coordinate conventions, selected settings, preprocessing, limits and requested witnesses. Let it retain the same local path relations, curved guards, inverse maps and separators. It can use the same producer, evaluate the same predicates, traverse the same adjacency and return the same certificates. It therefore ties on all the above measures, apart from presentation choices common to either system.

The established gains are precisely these:

* A finite exact semialgebraic guard handles the arm's continuum of Pareto-minimal budgets; no finite fixed-threshold-edge graph can do so.
* Exact interface identity prevents the exhibited false handoff; a drawing that identifies settings solely by tool/readings cannot pass that control.
* Local evidence can be retained once across the growing family and multiple endpoint queries, avoiding an explicit quadratic list of pair records.

No empirical claim about human speed, error rate or superiority over equally informative symbolic notation is made. The figures make the chosen local decomposition inspectable; Theorems 1 and 2 state its correctness criterion.

## 9. Provenance, manual work, validation and completion ledger

### 9.1 Who supplied what

| Item | Supplier or derivation |
|---|---|
| Both task readings in each control | The request |
| Unit link lengths, tool target and the two opposite arm assemblies | The request, with assemblies calculated from its equations |
| Usual 2R forward/inverse convention | Hauser's linked reference [1] |
| Third arm mark `C` | Chosen here, then validated algebraically |
| Changed lengths `3/2,1` and reselected marks | Chosen here, then derived by inverse kinematics |
| Four route peaks and optional zero middle stage | The request |
| Rational planar coordinates for stage settings | Chosen here as a native realization of those requirements |
| Hybrid embedding and rational reading scales | Chosen here; the input is their rational polynomial law |
| Branch labels, singular contacts, junctions and transfer guards | Derived by the producer's source identities/intersections |
| Colors, branch lanes, peak badges, dashed transfer convention and plotted ranges | Display conventions of this design |

The designer supplies a native model and selectable points, chooses the permitted example variations, and runs the producer. No route, cut, budget frontier, diagram adjacency or branch-switch location is entered by hand. The displayed layouts are chosen conventions and do not change source equality. The template recognition algorithms and their proved laws were implemented by hand once; they are reused on accepted fresh inputs. Unsupported input does not trigger an unreported manual topology repair.

### 9.2 Validation and exact limitations

The reproduction command checks required direct and relative arm cases, the physical change, the folded-circle case, exact algebraic first contact, both affine controls and their affine re-encodings, growing concatenations, the two hybrid attachment choices and multiple selectable pairs. The focused tests also check inferred junctions, overlaps, incompatible readings, legal intervals with illegal original endpoints, singleton clips, exact algebraic limits, discontinuous handoffs, false side labels and corrupted certificates.

The arm checker additionally rejects a discontinuous chart handoff that would result from treating two incompatible inverse formulas as equal at a negative horizontal tool position. The hybrid checker rejects a nontrivial jump justified by a stationary local certificate. These are source-equality checks, not numerical tolerances.

The runnable implementation is a complete implementation of the stated recognized class. It is partial on arbitrary compact semialgebraic formulas, and reports that boundary explicitly. The general closed-cover/finite-atlas theorem covers the full mathematical input class without an efficiency or automatic recognizability promise for the compact template compiler.

| Request obligation | Resolution |
|---|---|
| Design before selecting endpoints/limits | Retained local laws and adjacency; queries use no fresh geometric or semialgebraic connectivity backend, with graph reachability charged |
| Positive motion and negative full separation | Sections 2–6; source-level checkers |
| Endpoint violation distinct from separation | Separate certificate type in every engine |
| Consecutive steps agree in actual settings | Exact coordinate equality checks, including arm contacts |
| Range inference and multiple pairs | Shared determinant region in §4.3 and stage relations in §5.3 |
| Required arm tests and first contact | §4.3; exact certificates |
| Relative presentation and physical change | §§4.4–4.5; kinematics transcript |
| Same attained reading pairs but different movement | §5.1–5.2 |
| Re-encoding and growing family | §5.4; `n=4,16` sources |
| Composed effects and incompatible handoff | §6; both attachment variants |
| Fresh-input condition and unsupported cases | §6.3 and executable recognizers |
| Exact symbolic comparison | §8.4; tie stated explicitly |
| Simpler-drawing impossibility | §7.2; finite-upper-rectangle proof |
| Figures, producer, checker, transcripts and costs | Supplied bundle and `reproduce.py` |
| Display ambiguity | §7.3 and exact boundary predicates |

There is no remaining mathematical decision left to the reader for the supplied controls. Choosing a budget selects an exact guard outcome; a passing choice has a recoverable continuous source motion, and a refusal between legal endpoints has a checkable separation.

## References

1. Kris Hauser, *Robotic Systems*, “Inverse Kinematics,” 2R manipulator. [Forward and inverse equations](https://motion.cs.illinois.edu/RoboticSystems/InverseKinematics.html#2R-manipulator).
2. Robert M. Hardt, “Semi-Algebraic Local-Triviality in Semi-Algebraic Mappings,” *American Journal of Mathematics* 102(2), 291–302 (1980). [DOI](https://doi.org/10.2307/2374240).
3. Michel Coste, *An Introduction to Semialgebraic Geometry*, Theorem 4.1. [Author's notes](https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf). A compatible Hardt statement is also given as Theorem 2.18 in D. Drusvyatskiy, A. D. Ioffe and A. S. Lewis, *The dimension of semialgebraic subdifferential graphs*, [author paper](https://arxiv.org/pdf/1102.4050).
4. Saugata Basu, *Algorithmic Semi-algebraic Geometry and Topology — Recent Progress and Open Problems*, especially the discussion of connectivity, path output, component descriptions and quantifier elimination. [Author's survey](https://www.math.purdue.edu/~sbasu/ams_final_submission.pdf).

All control-specific budget predicates, separations, transfer criteria and implementation measurements in this report are proved above and reproduced by the supplied code. External sources are used for conventional kinematics and the general semialgebraic results.
