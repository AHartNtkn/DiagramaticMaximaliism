# Q58 — Parallel spatial reading and manipulative invariant exposure

## Result and scope

This resolution supplies an exact reader model, a warrant test with explicit counterexamples, an invariant and singularity model, three parameterized ranking inversions, matching complexity results for specified encodings, and a runnable analyzer with a separate checker.

Several statements in the request require correction. A fixed finite number of Boolean observations cannot have an unbounded reading cost. A cue can be useful for answering a task and removable by another layout. Universality under one layout policy does not establish a mathematical inference. A nonuniversal cue need not be an equality or lie on a singularity. A one-parameter sample partition does not preserve the information supplied by an exact real-coordinate lookup. The definitions and proofs below resolve these issues explicitly.

The implementation has three exact base fragments and an independent-layout composition:

1. Explicit finite families of rational planar scenes, with finite edits.
2. Rational polynomial planar scenes depending on one real parameter over a closed rational interval, including algebraic event parameters and continuous interval drags.
3. Multivariate affine scenes over open rational products of intervals, with exact real-valued scalar readings and a geometrically certified reflection predicate. This fragment verifies the continuous ranking inversion over an entire four-dimensional domain.
4. Cartesian products of a nonconstant affine task and an independent polynomial layout family. This verifies the same-input reading and burden comparison in §3.6, including locked and movable layouts.

The general rational semialgebraic results are proved using effective real algebraic geometry. The supplied implementation does not purport to implement unrestricted multivariate quantifier elimination or arbitrary continuous control systems. Unsupported input kinds are rejected. Its continuous results are exact, not finite sampling approximations.

All novel statements below are established by the accompanying proofs. External results are identified in the references. Unit spatial costs are formal reader assumptions; no theorem below asserts a human perceptual latency.

## 1. Instances, layouts, observations, and tasks

Let \(\mathcal I\) be the legal instance set. For each \(I\), let \(\Lambda_I\) be its legal layouts, including the conditions preserving the promised mathematical readings. Write

\[
\Omega=\{(I,\lambda):I\in\mathcal I,\lambda\in\Lambda_I\},\qquad
S:\Omega\longrightarrow\operatorname{Scene}.
\]

A scene specifies point records with coordinates, segment records referring to endpoint records, polygon cycles referring to vertex records, and named finite selections of those records. Distinct records may have equal coordinates; coordinate equality, reference identity, and mathematical-instance identity are different relations. A fixed display policy is a section \(D(I)=(I,\lambda(I))\). Analyze either its image or the full relation \(\Omega\), and declare which is the reader's promise.

A Boolean task is \(Q:\mathcal I\to\{0,1\}\). A justification task instead supplies \(W(I,w)\), saying that the explicit witness \(w\) is accepted. Observations certify a witness only if **one** witness works for every still-compatible instance:

\[
\exists w\;\forall (I',\lambda')\text{ compatible with the observations},\quad W(I',w).
\]

The reversed quantifier order is insufficient. If the task additionally requires pointing to specified visible premises, include those sites as mandatory witness support. Otherwise a promised identity true on every legal input has Boolean reading cost zero. This applies to the bare question whether the square-dissection identity holds.

### 1.1 Two finite catalogues, not one hidden oracle

Declare a finite library of **operation types**, and for each input size a finite catalogue of allowed calls with fixed selectors. Its size \(m=m(n)\) may grow. Selectors name records or groups independently of the unknown instance; evaluating an arbitrary newly chosen union is not free. A literally fixed catalogue of \(m\) Boolean calls would give \(C\le m\) whenever the task is readable.

The implemented geometric types are:

| Type | Exact predicate |
|---|---|
| Enclosure | Every selected point belongs to a specified simple polygon, with boundary inclusion declared |
| Convexity | A specified simple polygon bounds a convex region; weak or strict convention declared |
| Collinearity | Every selected point lies on one affine line; sets of at most two distinct points satisfy it |
| Parallelism | Two nonzero segment directions have zero determinant |
| Reflection/rotation symmetry | A selected finite point set equals its image under a specified rational isometry |
| Connectivity | The nonempty union of selected closed segments is path connected |
| Proper crossings | A declared comparison with the number of unordered segment-record pairs meeting transversely in both relative interiors |

Connectivity uses actual geometric intersections, including endpoint contacts and overlaps. Proper crossings exclude those contacts and overlaps. Three transverse segments meeting at one position contribute three intersecting pairs. Nonsimple or zero-area polygon cycles fail the implemented enclosure and convexity tests. These conventions prevent a singular input from being silently treated as generic.

All predicates inspect scene geometry. None takes \(Q\), an answer bit, or a supplied truth table as an argument. For example, segment intersection is determined from orientation determinants and endpoint order; connectivity follows by computing the resulting finite intersection graph. Finite point-set symmetry is tested by coordinate equality after applying the given isometry.

A tolerance specifies a different predicate. For example, distance to a nonzero line can be compared with rational \(\varepsilon\) by a squared determinant inequality. The executable uses exact equality; the semialgebraic theorems also cover specified rational tolerances. An equality separation cannot simply be reused for a tolerance test without a suitable separation promise.

The sequential catalogue \(\mathcal S\) consists of indexed raw symbol or scalar-coordinate readings. One scalar is one site. The spatial reader has \(\mathcal S\cup\mathcal P\), so

\[
C_{\mathcal P}(D,Q)\le C_{\rm seq}(D,Q).
\tag{1}
\]

In particular, the same display cannot have sequential cost \(O(1)\) and spatial cost \(\Omega(n)\) under this convention. Ranking inversion compares two displays. Each spatial call costs one unless a positive weight is explicitly supplied. The cost counts calls, not unlimited simultaneous calls in one clock round. Otherwise reading the entire finite catalogue in one round would trivialize that metric.

Numeric text is a semantic symbol layer. A raw lookup reads its value. Geometric predicates act on the declared geometric layer, not on an implicit font renderer. The separation theorems declare this restriction; they do not assert that every drawing of numeric glyphs hides all global geometric structure.

### 1.2 Optimal adaptive reading

For a finite family \(X\subseteq\Omega\), let \(h_j:X\to A_j\) be each allowed observation and let \(w_j>0\). A decision tree chooses an observation at each internal node and branches on its result; every leaf must have a constant task answer. Put \(X_{j,a}=\{x\in X:h_j(x)=a\}\). Then

\[
V(X)=
\begin{cases}
0,&Q\text{ is constant on }X,\\
\displaystyle\min_{j\text{ splitting }X}\left(w_j+\max_{a:X_{j,a}\ne\varnothing}V(X_{j,a})\right),&\text{otherwise}.
\end{cases}
\tag{2}
\]

An empty minimum is \(+\infty\). Every split strictly reduces the number of cases, so the recurrence terminates. Every correct nonleaf tree has some first observation and correct subtrees; this proves the lower bound in (2). Attaching minimizing subtrees proves the upper bound. The selected choices give an optimal tree, while the complete list of alternatives gives a checkable optimality certificate.

Opposite-answer cases with identical complete observation vectors make reading impossible. Conversely, if none exist, reading all observations suffices. Use \(\mathcal S\) in (2) for \(C_{\rm seq}\) and \(\mathcal S\cup\mathcal P\) for \(C_{\mathcal P}\). Nonadaptive cost minimizes a single separating set of observations; it is a different optimization problem.

### 1.3 Certificates and warrant

At \(x\), a set \(C\) of observations is a certificate if every legal \(y\) agreeing with \(x\) on \(C\) has \(Q(y)=Q(x)\). It is inclusion-minimal if no proper subset certifies. This differs from minimum cardinality.

For a true geometric cue \(p_j(x)\), report:

* **Universal:** \(p_j(y)\) is true for every \(y\) in the declared warrant universe.
* **Discriminative:** the cue is nonuniversal and belongs to an inclusion-minimal certificate at \(x\).
* **Incidental:** it is nonuniversal and belongs to no inclusion-minimal certificate at \(x\).

In addition, report two separate eliminability flags, each with an explicit false scene:

\[
L_j(x)\iff\exists\lambda'\in\Lambda_I:\neg p_j(I,\lambda'),
\qquad
A_j(x)\iff\exists(I',\lambda'),\ I'\ne I:\neg p_j(I',\lambda').
\tag{3}
\]

These flags can both hold. A discriminative cue can also satisfy \(L_j\): a redundant alternative reading may preserve the task after that cue disappears. Universality under one policy can coexist with \(L_j\) in the larger legal-layout relation. The request's prose definitions therefore do not themselves form a disjoint partition. The executable retains the epistemic class and both witness flags. If a single artifact subtype is required, apply it only to incidental cues and give layout elimination precedence; if no same-instance counterexample exists, any nonuniversality witness necessarily changes the instance.

A scene predicate licenses a mathematical assertion \(F(I)\) only after proving

\[
\forall(I,\lambda)\in\Omega,\quad p_j(S(I,\lambda))\Rightarrow F(I).
\tag{4}
\]

Putting every graph's vertices on a line makes collinearity policy-universal; it proves no order relation on the graph's vertices. Equation (4) is the missing semantic bridge.

For declared salient calls \(H\), define

\[
B_{\mathcal P}(x,Q)=\#\{j\in H:p_j(x)\text{ and }j\text{ is incidental}\}.
\tag{5}
\]

Also retain the count of universal cues without a task certificate if that burden matters. Equation (5) exempts mathematical warrant; Q52's task-credit burden does not. This is a declared change of metric, not an equivalence with Q52.

The program computes primitive truth from coordinates, enumerates all inclusion-minimal certificates, and attaches a false legal case to every incidental true cue. A certificate may use both raw sites and geometric calls; the program does not silently count a raw scalar as a Boolean geometric cue.

## 2. Gestures, invariants, and singularities

Let \(M\) be a legal configuration space with a map to \(\Omega\). Specify continuous trajectories or discrete transitions; arbitrary changes of parameters are not automatically legal gestures. Write \(\operatorname{Reach}_{\mathcal G}(x)\) for directed reachability, including the empty trajectory.

An invariant function satisfies \(f(\gamma(t))=f(\gamma(0))\) for every legal trajectory and parameter time. The invariant functions form the subalgebra

\[
\operatorname{Inv}_{\mathcal G}(M)
=\{f:M\to\mathbb R: f\circ\gamma\text{ is constant for every legal }\gamma\}.
\tag{6}
\]

Restrict (6) to polynomial or semialgebraic functions when that is the requested function language. Invariant predicates form a Boolean algebra. Both factor through the equivalence relation generated by legal transition endpoints. For directed edits this equivalence relation can be larger than directed reachability; exposure still uses directed reachability.

For reversible continuous motion with a supplied semialgebraic accessibility leaf \(L_x\), the degrees of freedom at a generic configuration are \(\dim L_x\). At a regular equality-constraint point this is the number of parameters minus constraint-Jacobian rank. This formula is not asserted at singular points or for unspecified nonholonomic controls. A finite discrete edit family has no continuous degrees of freedom.

### 2.1 The exact qualitative jump set

For full continuous motion on a pure-dimensional semialgebraic leaf \(L\), define

\[
\Sigma_{\mathcal G}\cap L
=\bigcup_{j=1}^m\partial_L\{x\in L:p_j(x)\}.
\tag{7}
\]

This is exactly where the finite Boolean observation vector is not locally constant in the leaf. It includes an equality true only at one parameter even when the two adjacent open intervals have the same false value. It excludes a root of an auxiliary polynomial that does not change any declared predicate.

Semialgebraic cell decomposition shows that (7) has dimension less than \(\dim L\): every full-dimensional truth-invariant cell is relatively open and avoids the boundary, and the remaining cells have smaller dimension. Thus the codimension claim is relative to a pure-dimensional move leaf. Under vertical-only drags in \(\mathbb R^2\), the predicate \(x=0\) is constant on every leaf, so its gesture jump set is empty, even though its boundary in the unrestricted plane is nonempty.

The executable computes both a conservative algebraic event list and the exact Boolean-change list. It also recomputes the latter separately in every declared gesture interval. A gesture locked at an ambient event has no relative jump; a one-sided interval retains an endpoint jump if its point value differs from its adjacent permitted interval.

### 2.2 Exact exposure criterion

A true incidental cue \(p\) at \(x\) is exposed as nonuniversal precisely when

\[
\operatorname{Reach}_{\mathcal G}(x)\cap\{y:\neg p(y)\}\ne\varnothing.
\tag{8}
\]

This equivalence is a definition with a constructive content: a trajectory to a false state is a counterexample demonstration, and any successful demonstration ends at such a state. Let \(U(x)\) be the incidental cues that have a differing-instance counterexample. Report the pair

\[
E_{\mathcal G}(x)=\bigl(\#U(x),\ \#\{p\in U(x):\text{(8) holds}\}\bigr)
\tag{9}
\]

and retain the remaining count \(B^{\rm unrefuted}=\#U-\#\text{exposed}\). Do not replace current visual burden by that remaining count: an exposed coincidence can still be visible at the initial position.

For a finite collection of equality-type artifacts whose truth sets are relatively closed with empty interior in a connected semialgebraic leaf, full path access is sufficient to falsify all of them at one configuration. Their finite union has smaller dimension and cannot exhaust the leaf. Select a point outside that union and join it to the initial point by a semialgebraic path. Every universally true predicate remains true because the path stays legal. With reversible paths, individual exposure witnesses can also be concatenated.

The hypotheses are necessary for this generic-position conclusion. A tolerance cue can be true on an open band; moving away from its boundary may preserve it. In \(\mathbb R\setminus\{0\}\), the cue \(x>0\) is nonuniversal but cannot be falsified continuously from \(x=1\). A gesture that preserves \(a=b\) cannot refute that equality. A gesture can move an entire half-split square while preserving all four equal areas. Mere motion and positive dimension do not imply exposure.

### 2.3 Square-dissection controls

For independent \(0<a,b<1\), the four areas are

\[
ab,\quad a(1-b),\quad (1-a)b,\quad(1-a)(1-b).
\]

Their sum is identically one. The off-diagonal difference is \(a-b\), so it is not invariant under independent split motion. On the classical diagonal family \(a=b=t\), the areas become

\[
t^2,\quad t(1-t),\quad t(1-t),\quad(1-t)^2.
\tag{10}
\]

The sum remains one, and the off-diagonal difference is identically zero. All four are equal, hence all four rectangular pieces congruent, exactly at \(t=1/2\). On \([1/4,3/4]\), a drag from \(1/2\) to \(1/4\) preserves the universal identities and falsifies the extra congruence. The locked protocol \(\{1/2\}\) fails. The program derives these area polynomials by the signed shoelace formula from the polygon vertices; it does not take their values on trust.

These controls use a constant identity task, so the Boolean reader correctly has zero cost. The nonconstant continuous task used for the ranking inversion is different and is stated next. Reusing a lower bound from independent parameters after restricting to a known one-parameter orbit would be invalid.

## 3. Three sharp ranking inversions

The three constructions use the same reader conventions. A table retains all input scalars and provides \(n\) explicitly computed row summaries. Its geometric frame is fixed. The geometric display retains the input in independently readable scalar coordinates, and one grounded spatial call decides the task. The mathematical query is nonconstant. For every \(n\ge2\), the exact base costs are

| Display | Sequential scalar/site cost | Spatial cost, including raw lookup |
|---|---:|---:|
| Table | \(n\) | \(n\) |
| Geometry | \(2n\) | \(1\) |

All input values remain recoverable in both displays. The table summaries are part of the trusted display rule; their computation is disclosed. No primitive inspects those summaries without a raw lookup.

### 3.1 Combinatorial world: path-subgraph connectivity

Choose independent \(u_i,v_i\in\{-1,1\}\). Define a graph on vertices \(0,\ldots,n\) whose possible edge \(i\) is present exactly when \(u_i=v_i\). The task is whether this graph is connected, equivalently \(\bigwedge_i[u_i=v_i]\).

The table stores every \(u_i,v_i\) and \(b_i=[u_i=v_i]\). For geometric tile \(i\), draw

\[
[(3i,0),(3i+1,u_i)],\qquad
[(3i+1,v_i),(3i+2,0)],
\]

with a fixed connector from \((3i+2,0)\) to \((3i+3,0)\) between consecutive tiles. This is a contact drawing: each graph vertex is denoted by its connector and incident half-strokes; neighboring vertex regions touch exactly when their two endpoint heights agree. Nonneighbors do not meet. Thus the union of strokes is connected exactly when the original graph is connected. The grounded call is ordinary stroke-union connectivity.

Reading the \(n\) table edge bits suffices. Fewer than \(n\) table reads leave some pair entirely unread, so change that pair from equal to unequal without changing the transcript. This proves both table lower bounds, since every table spatial call is constant. In the geometric display, on a positive input any unread one of the \(2n\) heights can be changed, breaking its contact while preserving all inspected coordinates. Therefore its sequential cost is exactly \(2n\). Connectivity decides the nonconstant task in one call, giving spatial cost exactly one.

### 3.2 Order world: inclusion in a Boolean lattice

Let \(u_i,v_i\in\{0,1\}\) denote membership in subsets \(U,V\subseteq\{1,\ldots,n\}\). The task is \(U\subseteq V\), equivalently \(\bigwedge_i[u_i\le v_i]\). The table stores both membership vectors and \(b_i=[u_i\le v_i]\).

Draw query points \(P_i=(i,1+u_i)\). Draw the simple polygon with lower edge from \((0,0)\) to \((n+1,0)\), side edges to height one, and upper boundary the polygonal roof through \((i,1+v_i)\). At \(x=i\), membership below the closed roof is exactly \(1+u_i\le1+v_i\). Hence one containment call on the selected \(P_i\) decides \(U\subseteq V\).

The table proof is the same untouched-pair adversary. For the geometric lower bound, answer the first queried coordinate of a pair with \(u_i=1\) or \(v_i=0\), respectively; answer its second coordinate by setting it equal to the first. Every completed pair is positive. Every unfinished pair has a positive completion and a completion \((1,0)\). Thus the transcript admits both task answers until all \(2n\) coordinates have been read. This proves the exact bound without claiming that one fixed positive assignment makes both coordinates individually sensitive.

### 3.3 Continuous geometry: equal off-diagonal areas

Let \(a_i,b_i\in(0,1)\) be independent. Square \(i\), translated by \((3i,3i)\), has a vertical cut at relative horizontal coordinate \(a_i\) and a horizontal cut at relative vertical coordinate \(b_i\). The task is whether the two off-diagonal rectangles have equal area in **every** square:

\[
Q\iff\bigwedge_i a_i(1-b_i)=(1-a_i)b_i
\iff\bigwedge_i a_i=b_i.
\tag{11}
\]

The table stores all \(a_i,b_i\) and \(d_i=a_i-b_i\). The geometric scene stores each square's four corners, the two vertical-cut endpoints and the two horizontal-cut endpoints. Every stored scalar coordinate depends on at most one input parameter. The visible intersection of the cuts need not be a stored point record.

The global reflection \(\rho(x,y)=(y,x)\) preserves each translated square. Since all split parameters lie strictly between zero and one, cut endpoints cannot coincide with corners or endpoints in other squares. The selected endpoint set is reflection-invariant exactly when every \(a_i=b_i\). Thus a domain-independent reflection test decides (11).

The table needs exactly \(n\) reads by the untouched-group adversary. At a diagonal input, any unread one of the \(2n\) independent parameters can be perturbed slightly while fixing the remaining coordinates, changing the answer. Therefore the geometric sequential cost is exactly \(2n\), while the spatial cost is one. This proof covers the entire open real domain; the executable additionally verifies it with linear-algebra witnesses.

### 3.4 Unbounded gaps in both directions

Replace each of the \(n\) groups by \(r\) independent pairs. Retain every raw input. The table gives one summary per group:

* Graph: conjunction of the \(r\) contact bits, or terminal connectivity of the path block.
* Order: inclusion of the two subsets restricted to that group.
* Geometry: \(d_i=\sum_{j=1}^r(a_{ij}-b_{ij})^2\), tested for zero.

The geometric display uses \(nr\) tiles and the same single global operation. Each group is independent, so fewer than \(n\) table reads leave an untouched group. The geometric adversaries still force both coordinates of every pair. Consequently,

\[
(C_{\rm seq},C_{\mathcal P})(D_{\rm table})=(n,n),\qquad
(C_{\rm seq},C_{\mathcal P})(D_{\rm geometric})=(2nr,1).
\tag{12}
\]

With \(r=n\), the sequential advantage is linear in the opposite direction to the spatial advantage. The summaries take \(O(nr)\) local arithmetic or comparison operations to construct. The theorem does not claim that an unprocessed adjacency matrix has these same costs. Arbitrary preprocessing could display \(Q\) itself as one bit and defeat every proposed sequential lower bound; display construction and permitted observations must therefore remain part of the theorem.

The full vector retains \(C_{\rm seq},C_{\mathcal P},B_{\mathcal P},B^{\rm unrefuted}\) separately. The two cost coordinates in (12) are incomparable by Pareto dominance; their projected rankings reverse. The same-input burden comparison in §3.6 additionally makes the geometric view preferable in spatial cost and post-drag burden while the table retains its sequential advantage.

### 3.5 Exact real-coordinate certificate theorem

For an open product of intervals centered at \(x_0\), let the task be \(A(x-x_0)=0\) and scalar site \(j\) return \(B_jx+c_j\). Then

\[
C_{\rm seq}=\min\{|J|:\operatorname{row}(A)\subseteq\operatorname{row}(B_J)\}.
\tag{13}
\]

If the rows span, subtract the known center readings and form linear combinations to reconstruct \(A(x-x_0)\). Conversely, follow any adaptive reader on \(x_0\). If its queried rows do not span \(A\), there is a rational \(v\in\ker B_J\setminus\ker A\). Scale \(v\) sufficiently to remain in the open domain. The perturbed point produces exactly the same complete real readings on that branch but the opposite answer. This proves (13), including for readers whose branching sets have infinitely many values.

For (11), the target rows are \(e_{a_i}-e_{b_i}\). Difference sites span them with \(n\) reads. If only separate coordinate sites are available, both axes of every target row are necessary, giving \(2n\). The program returns reconstruction coefficients and a rational adversarial point for every smaller selected-site set. Its checker uses a different elimination implementation and verifies each point directly.

### 3.6 Same-input reading and burden comparison with a legal layout drag

The undecorated continuous pair has zero incidental burden in both views. To establish the requested simultaneous spatial-cost and burden advantage, use the following explicit pair rather than attributing an incidental cue to every numeric table.

Keep the mathematical input \(I=(a_1,b_1,\ldots,a_n,b_n)\in(0,1)^{2n}\) and the nonconstant task (11). Add an auxiliary unit-square dissection showing the universally valid area decomposition (10). Its split \(t\in[1/4,3/4]\) is a **free layout/construction parameter**, not an additional mathematical input to \(Q\). The promised reading of this auxiliary construction is total area one and equality of the two off-diagonal areas. Both properties hold for every legal \(t\). Thus the warrant universe for **both** views is

\[
\Omega=(0,1)^{2n}\times[1/4,3/4].
\tag{18}
\]

Use separate primitive selectors for the main display and the auxiliary dissection. No primitive selects records from both selections. The static table starts at \(t=1/2\) and its gesture protocol locks that parameter. The geometric display starts at the same \(t=1/2\), but permits the straight layout drag to \(t=1/4\), fixing every \(a_i,b_i\). This preserves the exact mathematical input and every task answer.

**Independence lemma.** Adding observations depending only on \(t\) changes neither main reading optimum and puts none of those observations in an inclusion-minimal certificate for \(Q\). For the lower bound, fix any \(t=t_0\) in a purported product reader and replace each auxiliary observation by its known result; this produces a main reader with no greater cost. For the upper bound, ignore all auxiliary observations. For certificates, remove their auxiliary literals: if the remaining main literals admitted an opposite-answer input \(I'\), then \((I',t)\) would still satisfy every removed auxiliary literal, contradicting certification. This proves all three statements, including for exact real-valued observations.

The auxiliary central half-turn cue is true exactly at \(t=1/2\). It is nonuniversal over (18), and the independence lemma makes it incidental for the nonconstant main task. The false layout \((I,1/4)\) is a same-instance counterexample for **every** \(I\). The static protocol cannot reach it; the geometric protocol reaches it by its declared straight drag. At the common initial layout, both displays have current burden one. After the permitted action, and separately for remaining unrefuted cues, the exact vectors are

| View and permitted action | \(C_{\rm seq}\) | \(C_{\mathcal P}\) | Initial current burden | Final current burden | Initially true cues left unrefuted |
|---|---:|---:|---:|---:|---:|
| Table, locked at \(1/2\) | \(n\) | \(n\) | 1 | 1 | 1 |
| Geometry, drag \(1/2\to1/4\) | \(2n\) | 1 | 1 | 0 | 0 |

For \(n\ge2\), the table wins the sequential-cost comparison, while the geometric view wins spatial cost and the post-drag/unrefuted burden comparisons. These are actual declared layouts of the same inputs and task. The input is unchanged during the drag. Warrant is evaluated over (18), not over the locked protocol; otherwise a permanently locked accidental cue would be incorrectly promoted to universal mathematical warrant. The area invariants and every spatial truth are checked directly from the auxiliary scene coordinates.

This pair deliberately includes a static specialized proof thumbnail. It establishes an existence theorem for an explicit diagram design, not an intrinsic burden penalty for undecorated tables. The artifact preserves both initial and final burden values, so exposure is not reported as if it had erased the initial cue before the gesture.

## 4. Decidability and exact complexity boundaries

Complexity is measured in the stated input encoding. Let \(N\) be the number of explicitly listed cases, \(m\) the number of grounded observations, and \(L\) the bit length of a succinct description. Geometric evaluation cost is additional to the reader's abstract unit charge. For finite rational segment and polygon scenes, the specified predicates have polynomial-time exact evaluations by orientation tests, finite coordinate comparisons, and graph search.

| Decision problem | Arbitrary explicit finite case list | Circuit-specified Boolean family | Quantifier-free rational semialgebraic family, Boolean grounded calls |
|---|---|---|---|
| Universal truth of a cue | Polynomial time | coNP-complete | co-\(\exists\mathbb R\)-complete |
| Counterexample or legal alternative-layout existence | Polynomial time | NP-complete | \(\exists\mathbb R\)-complete |
| Adaptive unit-cost depth at most \(k\) | NP-complete | PSPACE-complete | PSPACE-complete |
| Minimum certificate size at most \(k\) | NP-complete | Decidable in PSPACE | Decidable in PSPACE |
| Membership in some inclusion-minimal certificate, no size budget | Polynomial time | \(\Sigma_2^P\)-complete | \(\mathrm{NP}^{\exists\mathbb R}\)-complete |
| Preservation on every declared one-step transition | Polynomial time | coNP-complete | co-\(\exists\mathbb R\)-complete |

For the last column, the legal-state formula, task, and grounded test formulas are supplied quantifier-free, or have already been compiled to that form. A finite segment/polygon test has such a finite Boolean/arithmetic circuit. An unrestricted quantified source formula or arbitrary semialgebraic-set connectivity is a different encoding; effective quantifier elimination or roadmap construction still establishes decidability, but the displayed bounds are not automatically bounds in the smaller source description.

### 4.1 Explicit finite families

**Depth threshold is NP-complete.** A correct finite tree can be pruned to at most \(N\) nonempty leaves and \(N-1\) internal nodes, giving a polynomial certificate. For hardness, take SET COVER with universe \(U\) and sets \(S_1,\ldots,S_m\). Introduce an all-zero observation row \(x_0\) with answer zero and, for each \(u\in U\), a row with answer one and observation \(j\) equal to \([u\in S_j]\). The tests on the all-zero branch of any correct tree cover \(U\). Conversely, query a minimum cover, answering one at the first positive result. Therefore the optimum is exactly the minimum cover cardinality.

The same construction makes the smallest certificate at \(x_0\) a minimum cover. It is geometric: observation \(j\) can be collinearity of a marked triple with its third height chosen as zero or one. The primitive is unchanged; the legal family supplies different scenes.

**Unrestricted certificate participation is polynomial.** For a fixed case \(x\), form the disagreement sets

\[
E_y=\{j:h_j(y)\ne h_j(x)\},\qquad Q(y)\ne Q(x).
\]

Certificates are exactly hitting sets for these sets. Cue \(j\) belongs to some inclusion-minimal certificate if and only if

\[
\exists E\ni j\quad\nexists F\subseteq E\setminus\{j\}.
\tag{14}
\]

If a minimal hitting set uses \(j\), some edge \(E\) is hit only by \(j\); an edge \(F\subseteq E\setminus\{j\}\) would then be missed. Conversely, if (14) holds, \(\{j\}\cup([m]\setminus E)\) hits every edge and leaves \(E\) hit only by \(j\). Delete redundant indices other than \(j\). This proves (14), which a pairwise subset scan decides. Equivalently, \(j\) belongs to an inclusion-minimal disagreement edge.

With a size budget \(k\) supplied as input, participation becomes NP-complete: append a forced index with singleton disagreement set to an arbitrary hitting-set problem. With fixed \(k\), exhaustive \(O(m^kN)\) checking is polynomial. Enumerating **all** inclusion-minimal certificates can require exponential output: \(r\) disjoint two-element disagreement sets have \(2^r\) minimal hitting sets. The executable enumerates them exactly and claims no polynomial enumeration bound.

For Boolean observations, (2) has at most \(3^m\) partial-observation states and at most \(2^N\) distinct row subsets. This is an exact exponential algorithm. If the input is instead the full \(2^m\)-row Boolean cube and observations are only its coordinates, \(3^m\) is polynomial in the table length. That special encoding must not be confused with an arbitrary explicitly listed family.

### 4.2 Succinct optimal reading

For a quantifier-free semialgebraic family, every Boolean pattern

\[
(p_1(x),\ldots,p_m(x),Q(x))\in\{0,1\}^{m+1}
\]

can be tested for realization by existential real feasibility. Retain each realized pattern and an algebraic sample. Equation (2) on those patterns is exact because every reader path depends only on the observed bits. This is a valid quotient for these Boolean observations; it is not a valid quotient for arbitrary real-valued scalar reads. The latter distinction is handled by (13) in the executable.

A polynomial-space algorithm need not materialize the pattern table. Store a partial assignment to the \(m\) tests. Test whether both task answers remain feasible, then recursively try each unread test and its two branches, to depth at most \(m\). Existential real feasibility is in PSPACE [Canny]. Depth-first recursion uses polynomial space. This proves the PSPACE upper bound.

For hardness, use the PSPACE-completeness of circuit decision-tree depth [Loff–Milovanov]. Constrain each input variable by \(x_i(x_i-1)=0\), encode Boolean gates by polynomial equations such as \(y=1-a\) and \(y=ab\), and take the circuit's output as \(Q\). Only the input bits are exposed through marked collinearity triples. Gate values are uniquely determined but are not allowed observations. The resulting trees coincide with those of the circuit problem. An independent unused real interval parameter makes the family positive-dimensional without changing its reading problem. This proves matching PSPACE hardness in the quantifier-free semialgebraic encoding.

### 4.3 Warrant, alternative layouts, and global preservation

Nonuniversality is the existential-real formula \(\exists x\,[F(x)\land\neg p(x)]\), so universality lies in co-\(\exists\mathbb R\). For hardness, given feasibility formula \(\Phi(z)\), use the nonempty legal domain

\[
F(t,z)\equiv(t=0\land z=0)\lor(t=1\land\Phi(z)).
\]

The three points \((0,0),(1,0),(0,t)\) are collinear at the known baseline. Their collinearity is universal exactly when \(\Phi\) is infeasible. Giving all states the same mathematical-instance identity proves the alternative-layout existence hardness too. The Boolean version gives NP/coNP completeness.

For a declared relation \(R(x,y)\), global invariant preservation is

\[
\forall x,y:\quad F(x)\land F(y)\land R(x,y)
\Rightarrow(p(x)\leftrightarrow p(y)).
\tag{15}
\]

Its negation is existential-real. Connecting the baseline above to every feasible state proves hardness. Preservation on each step is equivalent to preservation on every finite trajectory: use one-step trajectories in one direction and induction in the other.

A supplied polynomial drag map \(\gamma(x,u,t)\) has the same bound if its admissible parameter relation is supplied quantifier-free and already certifies the whole drag as legal. If admissibility itself means \(\forall s\,F(\gamma(x,u,s))\), the extra quantifier must be retained. Bounded-degree, finitely specified polynomial drags remain decidable by real quantifier elimination; the co-\(\exists\mathbb R\) claim cannot silently discard that legality quantifier.

### 4.4 Exact complexity of discriminative-cue membership

For succinct Boolean families, (14) has an existentially chosen disagreement row and a universal check excluding a smaller row, giving \(\Sigma_2^P\). Hardness follows by the dual-rail construction below with SAT as oracle.

For quantifier-free semialgebraic families, cue membership is \(\mathrm{NP}^{\exists\mathbb R}\)-complete, where the oracle class means a nondeterministic polynomial-time Turing machine with an existential-real feasibility oracle.

For membership, guess \(C\ni j\), ask the oracle whether an opposite-answer case agrees on all of \(C\), and whether an opposite-answer case agrees on \(C\setminus\{j\}\) but disagrees on \(j\). Accept when the first answer is no and the second yes. This makes \(C\) a certificate in which \(j\) is necessary; deletion of redundant other indices yields an inclusion-minimal one.

For hardness, let a polynomial-length Boolean word \(u\) describe an accepting nondeterministic computation and its claimed oracle answers. There are polynomial-size quantifier-free predicates \(P(u,w)\) and \(N(u,v)\) such that

\[
\exists w\,P(u,w)
\]

means that the ordinary computation is valid and every claimed yes-answer has real witnesses, while \(\exists v\,N(u,v)\) means that some claimed no-answer actually has a witness. Thus acceptance is exactly

\[
\exists u\in\{0,1\}^{\ell}:
(\exists w\,P(u,w))\land\neg(\exists v\,N(u,v)).
\tag{16}
\]

Here a uniform oracle verifier is explicit. Use feasibility of quadratic equations, an \(\exists\mathbb R\)-complete normal form [Schaefer–Štefankovič, Lemma 3.2]. Pad each query to a polynomial-length dense coefficient array. A signed binary coefficient is the polynomial \((1-2s)\sum_k2^kb_k\) in its bit variables. With \(w_0=1\), the conjunction \(\sum_{a\le b}c_{r,a,b}(u)w_aw_b=0\) verifies the padded query. A Boolean computation tableau verifies the ordinary transitions. This constructs \(P,N\) in polynomial space and size, with no semantic oracle in the resulting family.

Use observation indices \(j\) and \(i^0,i^1\) for each transcript bit. Let \(U_u=\{i^{u_i}\}\). Against one answer-zero baseline, admit answer-one disagreement patterns

\[
E_u=\{j\}\cup U_u\quad\text{when }\exists w\,P(u,w),\qquad
F_u=U_u\quad\text{when }\exists v\,N(u,v).
\]

The witnesses are additional quantified state coordinates; the legal-state formula itself remains quantifier-free. Dual rails imply \(F_v\subseteq E_u\setminus\{j\}\) precisely when \(v=u\). Patterns \(E_v\) all have equal cardinality. Therefore (14) holds for \(j\) exactly when (16) holds. Pad to \(\ell\ge1\), ensuring every opposite-answer pattern differs from the baseline. Each test is a collinearity triple whose third height is the corresponding disagreement bit. The cue is true at the baseline, and its disagreements are exactly the prescribed patterns. This completes the geometric reduction.

### 4.5 Computing and certifying singularity strata

For full local motion on rational semialgebraic \(M\), the boundary union is defined by

\[
\begin{split}
x\in M\ \land\ \forall\varepsilon>0\ \exists y,z\in M:\quad
&\|x-y\|^2<\varepsilon^2\ \land\ \|x-z\|^2<\varepsilon^2\\
&\land\bigvee_j\bigl(p_j(y)\mathbin{\mathrm{xor}}p_j(z)\bigr).
\end{split}
\tag{17}
\]

For finitely many cues, (17) equals the union of their boundaries: if none has a boundary at \(x\), intersect their finitely many constant neighborhoods. Real quantifier elimination computes it; a compatible semialgebraic cell decomposition certifies the result. Effective smooth stratification can refine that decomposition. A raw CAD is not, without refinement, a Whitney stratification [Basu; BPR]. For constrained motion, replace \(M\) in (17) by a supplied semialgebraic accessibility leaf. The arbitrary-control case cannot be inferred from the unrestricted-domain case.

For a quantifier-free input of bit length \(L\), a single CAD for (17) gives a safe \(2^{2^{\operatorname{poly}(L)}}\) bit-time upper bound for boundary membership cells. This is an algorithmic upper bound, not a matching hardness claim for this output problem. Explicit connected-cell output can require \(2^n\) entries: on \((-1,2)^n\), collinearity with third height \(\sum_i[x_i(x_i-1)]^2\) holds exactly on \(\{0,1\}^n\), which is also the singularity set. A short symbolic equation and an enumerated list of strata have different output costs.

In the implemented univariate fragment, let the sign tests use \(s\) nonzero polynomials of degree at most \(d\). There are at most \(sd\) distinct real roots. Add domain and gesture endpoints, isolate every root, and evaluate one exact sample in each point or open interval cell. Between consecutive roots, every polynomial sign is constant, so the geometry and every finite-alphabet task are constant. No root may be omitted, including even-multiplicity roots. Sturm root counts certify completeness. The number of event cells is linear in the total root count plus declared endpoints; \(sd\) distinct rational event positions show that this order of output growth is attained. Dense univariate rational polynomial root isolation and sign evaluation are effective exact algorithms [BPR]. Decision-tree optimization over the resulting finite observations remains the separate combinatorial problem above.

### 4.6 Reachability and undecidable extensions

If every continuous semialgebraic path in \(M\) is legal, exposure is decidable: compute the semialgebraically path-connected component of the initial point and test its intersection with \(\neg p\). Components and connecting paths are effectively constructible by real-algebraic algorithms [Basu; BPR]. General semialgebraic motion-planning decision problems already attain PSPACE-completeness [Canny]. This does not make globally quantified step preservation and fixed-start exposure the same problem.

Three explicit extensions cross an undecidability boundary:

1. **Unbounded discrete affine edits from a fixed start.** Encode a two-counter machine by a finite control state and two nonnegative real counters. Increment and decrement updates and zero/positive guards are rational affine. From the integer initial state, all reachable counters remain integers. Reaching the halting control is exactly the undecidable two-counter halting problem [Dudenhefner]. Therefore fixed-start avoidance of a bad cue is undecidable even though each step is quantifier-free semialgebraic. Equation (15), quantified over all legal states rather than just reachable ones, remains decidable.
2. **Unrestricted sine in legal-instance formulas.** Given an integer polynomial \(P\), impose \(3<\tau<4\), \(\sin\tau=0\), \(x_i\ge0\), \(\sin(\tau x_i)=0\), and \(P(x)=0\). These equations force \(\tau=\pi\) and \(x_i\in\mathbb N\). Feasibility is Hilbert's tenth problem [Matiyasevich]. Add the known collinear baseline of §4.3 to transfer undecidability to universal warrant. This proves the specified global-sine extension is undecidable; it makes no claim that every transcendental extension is undecidable.
3. **Null-homotopy as an unrestricted topological primitive.** From a finite group presentation, construct its finite presentation CW complex, and let a word describe a loop. The loop is null-homotopic precisely when the word denotes the identity. Deciding that primitive would solve the finitely presented group word problem [Boone]. This extension uses general finite complexes, not planar segment connectivity. The required connectivity primitive remains decidable.

### 4.7 Relation to Q52 and the cited min-plus result

Q52 asks for a synchronous regular policy that chooses optimal displays over an infinite regular family. Its reduction uses min-plus unambiguisability to decide existence of a uniform optimal selector. The cited Almagor–Arbel–Sheinvald paper does establish that unambiguisability decision; Q52's use of it is distinct from the finite-tree and semialgebraic decisions proved here. A separate undecidability result in that paper concerns cost-register minimization. Neither result supplies a geometric primitive or a human reading-cost theorem. See the exact Q52 source and the primary paper in the references.

## 5. Executable verification and interpretation

Run the complete artifact from its extracted directory:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python run_all.py
```

To check an existing report in the isolated verifier directory:

```bash
python checker/check.py examples/relational_geometry_n2.json reports/relational_geometry_n2.json
python checker/check.py examples/linear_geometry_n2.json reports/linear_geometry_n2.json
python checker/check.py examples/diagonal_dissection_motion.json reports/diagonal_dissection_motion.json
python verify_saved_reports.py
```

The implementation was run with Python 3.12.14 and SymPy 1.14.0. All 103 tests passed. All 15 generated reports passed independent verification, and the result file records five Pareto comparisons. `verify_saved_reports.py` additionally copies only the standalone checker to a temporary directory and checks every saved report in an isolated Python process with producer modules unavailable. The complete source, tests, specifications, witnesses, and verification logs are supplied. `README.md` documents the accepted grammars and `results.json` records the computed vectors and Pareto fronts.

### 5.1 Reproduced base results

| Formal family | Legal domain | Table \(C_{\rm seq},C_{\mathcal P}\) | Geometry \(C_{\rm seq},C_{\mathcal P}\) |
|---|---|---:|---:|
| Relational path contacts | All 16 sign assignments for two pairs | \((2,2)\) | \((4,1)\) |
| Boolean-lattice inclusion | All 16 membership assignments | \((2,2)\) | \((4,1)\) |
| Off-diagonal area equality | All 16 split assignments from \(\{1/3,2/3\}\) | \((2,2)\) | \((4,1)\) |
| Continuous off-diagonal area equality | Entire \((0,1)^4\) | \((2,2)\) | \((4,1)\) |

The finite cases use the same mathematical-instance list within each pair. Each finite family has explicit single-scalar edit transitions in both directions. The continuous pair uses exact scalar-reading certificates over the full open domain, not just the 16 rational inputs. The universal \(n,r\) bounds are proved in §3; the finite runs verify the specified concrete examples.

For affine reports, the declared configuration space \(M\) is the full legal parameter box and all its straight paths are allowed. The reported dimension explicitly identifies that space by `degrees_of_freedom_space: "legal_parameter_box"`; it does not assert that a fixed table frame moves in the plane. Polynomial-motion reports separately compute parameter and geometric image dimensions.

The order example also reports a true but incidental roof-convexity cue in some cases. Its maximum burden is one, while its containment call still answers the task in one step. This is why the program retains the burden coordinate rather than folding it into reading cost.

### 5.2 Continuous and negative controls

* The diagonal square family has one actual cue jump at \(t=1/2\). Diagonal symmetry, outer convexity, vertical alignment, total area one, and off-diagonal area difference zero are invariant. Central half-turn symmetry is a specialization cue. A full drag supplies the explicit false parameter \(1/4\); the locked protocol leaves it unrefuted and has no relative singularity.
* In the asymmetric family \(a=t,b=1/2\), the off-diagonal area difference is \(t-1/2\). Its reflection at \(1/2\) is not a global invariant.
* Translating the half-split square provides genuine one-dimensional geometric motion while preserving all four quarter areas. Congruence is warranted within that restricted family. That family alone cannot establish general warrant over independently varying split parameters.
* A polynomial parallelism example has an isolated failure at the algebraic parameter \(\sqrt2\), where one segment becomes zero length. The report provides its defining polynomial, root index, and rational isolator. A second conservative critical parameter is retained separately from the single actual primitive jump.
* The finite layout control gives two legal layouts of the identical mathematical input with identical required numeric readings. Proper crossing and another incidental relation can be removed. The checker validates the same-instance false-layout witnesses.
* The two product reports verify §3.6 on the same full nonconstant input family. The locked table has vector \((2,2,1,1)\), and the geometric drag has \((4,1,0,0)\), in the order sequential cost, spatial cost, final current burden, and unrefuted initial burden. Both initial burdens are one.
* A discriminative-cue regression separates nonuniversality from incidental burden: collinearity iff \(t=0\), queried by \(Q=(t=0)\), is useful evidence even when a lock at zero cannot falsify it. Its task-relative artifact count is zero.
* A constant-scene regression distinguishes a varying parameter from motion: the parameter interval has dimension one but the geometric image has dimension zero.

### 5.3 What the checker establishes

The finite checker evaluates geometry and task semantics independently from the report, verifies all Bellman alternatives, checks every listed certificate and the absence of omitted minimal certificates, and verifies cue counterexamples and edit reachability. Replaying only the reported optimal tree would establish an upper bound; checking every alternative also establishes the lower bound.

The continuous checker independently counts roots with Sturm methods and verifies the complete alternating sequence of point and open cells. It checks algebraic isolators, exact signs, geometry, global and gesture-relative boundaries, universally true predicates, invariant claims, and reachable false witnesses. The quantity checker independently derives the signed-area coefficient lists with rational polynomial arithmetic.

The affine checker uses exact matrix ranks and direct rational witness evaluation. It checks every site subset, every smaller-subset adversary, reconstruction coefficients, the open-domain inequalities, and the geometry-to-query row-space certificate. It also checks the stated singularity equations and their codimension.

The product checker verifies both subordinate reports, the nonconstant base task and constant auxiliary task, the full Cartesian-product semantics, the selected gesture and its endpoints, geometric truth at the initial and final layouts, same-instance counterexamples, and all separate burden/exposure counts. It applies the proved independence lemma to transfer the checked base reading optima.

The trusted base is Python, SymPy's exact arithmetic/algebraic operations, the explicit input semantics, and the shared coordinate-based geometric kernel. The checker is separate from the optimizers and report producers; it is not a Lean/Coq formalization. Isolation tests execute it with producer modules absent. Mutation tests require rejection of altered costs, missing alternatives, wrong leaf answers, fabricated geometry, missing certificates, unreachable counterexamples, omitted roots, forged isolators, missing strata, and false invariant claims.

### 5.4 Closure of the modeling issues

| Issue raised by the request | Resolution |
|---|---|
| A finite primitive library and unbounded costs | Finite operation types with a size-dependent, declared grounded-call catalogue |
| No answer-oracle primitives | All spatial calls evaluated from coordinates; task semantics are separate |
| Universal warrant versus layout artifacts | Explicit warrant universe, semantic implication, epistemic class, and independent eliminability flags |
| Minimum versus inclusion-minimal evidence | Separate definitions, algorithms, and complexity results |
| True identity with a claimed positive reading lower bound | Zero Boolean cost is acknowledged; nonconstant tasks provide the separations; witness tasks require their own support law |
| Parameter variation versus geometric motion | Separate dimensions, with exact constant-scene control |
| Moving off a degeneracy supposedly refutes every artifact | Exact reachability criterion; generic-position theorem has empty-interior and access hypotheses |
| Polynomial event roots versus actual jumps | Conservative root list and exact Boolean boundaries are separate; restricted gestures have relative boundaries |
| Continuous coordinate observations reduced to sampled signs | Forbidden; Boolean sign quotients and exact real-scalar rank certificates are separate fragments |
| Finite optimization versus uniform Q52 synthesis | Separate problems and separate external theorems |
| Unrestricted manipulation or topology | Explicit undecidability reductions rather than an overstated universal analyzer |
| Arbitrary quality weights | Distinct cost, burden, and exposure coordinates with Pareto comparisons |

## References

The arguments above are self-contained except for the identified standard algorithmic and hardness results.

1. **Q52 and project baseline.** [Q52 at commit 38de95d](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q52.md); [diagram-quality.md at the same commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/diagram-quality.md). The exact files were retrieved for this analysis. They distinguish finite reading trees, short-certificate burden, and uniform regular policies.
2. **Almagor–Arbel–Sheinvald.** [Unambiguisability and Register Minimisation of Min-Plus Models, ICALP 2026](https://doi.org/10.4230/LIPIcs.ICALP.2026.159). Corollary 9 supplies the unambiguisability decision used by Q52; the register-minimization problem has a different undecidability boundary.
3. **Karp.** [Reducibility Among Combinatorial Problems, 1972](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf). SET COVERING supplies the standard NP-complete source problem for §4.1.
4. **Loff–Milovanov.** [The Hardness of Decision Tree Complexity, STACS 2025](https://doi.org/10.4230/LIPIcs.STACS.2025.66). Supplies circuit-input PSPACE-completeness; its full-truth-table input convention differs from an arbitrary list of legal cases.
5. **Canny.** [Some Algebraic and Geometric Computations in PSPACE, 1988](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1988/6041.html). Supplies the existential-real PSPACE upper bound and the stated general motion-planning boundary.
6. **Schaefer–Štefankovič.** [Fixed Points, Nash Equilibria, and the Existential Theory of the Reals](https://www.cs.rochester.edu/u/stefanko/Publications-new/J35.pdf). Lemma 3.2 gives the polynomial equation normal form used to make the oracle-transcript reduction explicit.
7. **BPR.** Basu, Pollack and Roy, [Algorithms in Real Algebraic Geometry, second edition](https://doi.org/10.1007/3-540-33099-2). Supplies real-root isolation, quantifier elimination, roadmaps, and effective semialgebraic constructions.
8. **Basu.** [Algorithms in Real Algebraic Geometry: A Survey](https://www.math.purdue.edu/~sbasu/raag_survey2011.pdf). Supplies the cited CAD and topological-algorithm context; a CAD and a Whitney stratification are distinct outputs.
9. **Dudenhefner.** [Certified Decision Procedures for Two-Counter Machines, FSCD 2022](https://doi.org/10.4230/LIPIcs.FSCD.2022.16). Supplies undecidability for the stated increment/zero-test/decrement machine model.
10. **Matiyasevich.** [Hilbert's Tenth Problem, author-hosted preface](https://logic.pdmi.ras.ru/~yumat/H10Pbook/preface.htm). Supplies Diophantine undecidability used in the explicit global-sine reduction.
11. **Boone.** [The Word Problem, 1958](https://doi.org/10.1073/pnas.44.10.1061); [paper scan](https://aemea.org/math/Word_Problem.pdf). Supplies the finitely presented group word-problem undecidability used for null-homotopy.
