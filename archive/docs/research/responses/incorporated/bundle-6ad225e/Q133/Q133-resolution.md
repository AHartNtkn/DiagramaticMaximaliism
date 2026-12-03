# Q133 — Deriving a graphical construction language from conservation equations

**Status: resolved for the effective, unbounded class specified in §2.**

The construction takes integer equations and coordinate bounds as its source. It derives the graphical junctions, directed channels, partial-state records, commitment operations, and device bindings. It does not take a supplied graphical language or a supplied set of permissible pins as input.

The substantive choice is to let the author restrict quantities while leaving a feasible realization provisional. Conservation determines how the provisional realization may change. A single residual-graph computation gives the exact menu of all primitive commitments. Every accepted commitment preserves at least one completion, and every completion consistent with the visible commitments remains constructible, regardless of the provisional realization.

The menu algorithm uses established matching and flow methods; it is not claimed as a new flow algorithm. The result here is a complete derivation and correctness contract for authoring, including what is visible, what is provisional, what a refusal proves, what retraction means, and what the computational guarantees cost. Régin's matching and cardinality filtering papers supply the relevant algorithmic precedent [R1, R2]. The proofs below establish the particular claims made here.

## 1. The result

For a source with `n` equations and `m` quantities, the compiler produces:

1. A junction for each equation and a directed channel for each quantity, with directions inferred from equation coefficients.
2. Visible, individually retractable assertions about quantity bounds.
3. Two primitive commitments for each quantity whose current interval has positive width: raise its lower bound by one, or lower its upper bound by one.
4. An exact simultaneous menu for these commitments, calculated in `O(n+m)` graph operations once a feasible realization is available.
5. A feasible realization after every accepted operation, maintained without committing the author to that realization.
6. Independently checkable cut inequalities for rejected operations.
7. A decoder for finished drawings and a proof that the attainable finished values from every feasible partial drawing are exactly its source-compatible completions.

The linear bound counts graph operations and bounded-word integer operations. Integer bit costs, initial feasibility, history, larger gestures, evidence output, and rendering are charged separately in §10. The construction does not enumerate completed values.

## 2. Input: equations, bounds, and equality

### 2.1 The effective source class

An input is

\[
I=(R,E,A,c,\ell,u),
\]

where `R` is a finite ordered set of equation identifiers, `E` a finite ordered set of quantity identifiers, and

\[
A\in\{-1,0,1\}^{R\times E},\qquad
c\in\mathbb Z^R,\qquad
\ell,u\in\mathbb Z^E,\quad \ell\le u.
\]

The matrix is supplied sparsely: every column has exactly two nonzero coefficients, at distinct rows. Its rows must admit signs \(\sigma_r\in\{-1,1\}\) such that every column of

\[
B=\operatorname{diag}(\sigma)A
\]

has one coefficient `−1` and one coefficient `+1`. This condition is decidable by the procedure below. Set \(b=\operatorname{diag}(\sigma)c\).

The finished values are precisely

\[
\mathcal F_I=\{x\in\mathbb Z^E:Ax=c,\ \ell\le x\le u\}
             =\{x\in\mathbb Z^E:Bx=b,\ \ell\le x\le u\}.
\tag{1}
\]

Equality means equality of every named coordinate. It is not equality up to permutation of workers, resources, vertices, or channels. Those names are source data. Geometric positions and the provisional realization do not affect this equality.

This is an effective class with arbitrarily large instances: square assignment matrices of every order and arbitrarily large capacitated transportation matrices belong to it. An instance has finitely many completions because all bounds are finite. The class of instances has no fixed bound on size or on the integer bounds.

Signed bounds are permitted. A channel's arrow denotes the direction of a *positive change* in its quantity; a negative value is meaningful if the source permits it. The allocation examples use only nonnegative quantities.

### 2.2 Deriving the directions

Suppose column `e` has coefficients \(a_{re},a_{se}\) at rows `r,s`. The required row signs satisfy

\[
\sigma_s=-\sigma_r a_{re}a_{se}.
\tag{2}
\]

Construct the undirected row-incidence graph directly from these pairs. In each set of mutually reachable rows, choose the first row in the supplied order, assign it sign `−1`, and propagate (2) by breadth-first search. A contradiction reports **outside this compiler's class**. Otherwise the search produces all signs in `O(n+m)` operations.

For each column, its `−1` row becomes its tail and its `+1` row its head. Thus, with the convention used throughout,

\[
(Bx)_v=\text{inflow at }v-\text{outflow at }v=b_v.
\tag{3}
\]

Multiplying rows by signs is invertible, so it preserves and reflects (1). The direction of every generated channel therefore has a proved source interpretation.

Failure of (2) is not a proof of mathematical inconsistency. For example,

\[
x_1+x_2=0,\quad x_2+x_3=0,\quad x_3+x_1=0,
\qquad 0\le x_i\le1
\]

has the solution zero but its three positive row incidences cannot all be oriented by row signs. The compiler reports the unsupported structure, not “no solution.” Conversely, a signable system with inconsistent right-hand sides compiles successfully and then receives a mathematical infeasibility certificate.

Repeated columns are distinct quantities with distinct identifiers. Their channels may have the same endpoints. The main source class excludes zero columns and self-loops; a free coordinate can be added as an independent interval control, but is unnecessary for the result.

### 2.3 What has not been supplied

The input supplies equations, quantities, integer order, bounds, and equality. It supplies no junction or channel types, no partial diagram, no pins or other commitments, no exchange moves, and no gesture dictionary. The compiler is specific to the stated algebraic class; it is not a procedure for recovering this form from arbitrary programs or prose.

## 3. Fixed device policy and explicit design choices

### 3.1 Reusable low-level policy

Fix a renderer that can display identified marks, text, polylines, and integer-valued attributes. It supports selection, pointer dragging, two distinguished button or key events, activation, deletion of a selected annotation, zoom, and a list view. This policy has no subject-specific meaning.

A polyline is incident with its identified endpoints only. A crossing of routes does not identify endpoints. Every selectable mark also has a keyboard-accessible entry. Positions may change without changing incidence or numeric attributes. All status distinctions have text labels, so color is supplementary.

### 3.2 Additional design requirements

The following are design choices, not theorems forced by a set of finished values:

* A primitive commitment concerns one named quantity.
* Numeric uncertainty is order-convex: if two values have not been excluded by that quantity's annotation, intermediate values are not excluded by the annotation either.
* A primitive commitment makes the smallest strict refinement of that annotation.
* No feasible value is excluded by a private choice of realization.
* Every assertion entered by the author can be retracted by its own identifier.

These requirements determine a useful language. They do not assert a uniquely best interface for all subjects. For example, a single control choosing an entire vector and separate controls choosing its coordinates can denote the same family while supporting different interactions.

### 3.3 Deriving the annotation and the primitive operations

A nonempty order-convex subset of a finite integer interval has the form `[L,U]`. Hence the visible numeric annotation is a pair of bounds. The maximal proper subintervals of `[L,U]`, when `L<U`, are exactly

\[
[L+1,U]\quad\text{and}\quad[L,U-1].
\tag{4}
\]

Indeed, a proper subinterval must remove an endpoint. If it removes more than one endpoint value, an intermediate proper subinterval exists, so it is not a smallest refinement. This derives the primitive commitment vocabulary from the declared design requirements.

The refinement is strict as an annotation. Its source meaning can remain unchanged: the removed value may already be impossible because of the other equations. The interface must distinguish an author assertion from an inferred fact.

Allowing arbitrary subsets instead of order-convex uncertainty admits holes and disjunctions, changes the partial-state data, and invalidates the stated two-operation menu theorem. Requiring every gesture to remove an actual source-compatible completion requires an additional feasibility test for the values being removed. Allowing larger integer thresholds shortens authoring sequences at the cost described in §11. A gesture asserting several bounds must check their conjunction, either by one new bounded-flow calculation or by transactional unit steps with rollback on failure; the separate single-action statuses do not authorize their simultaneous conjunction.

## 4. The generated workspace and formation rules

The compiler emits the following schema, not a catalogue of finished examples.

| Generated mark or action | Derived from | Source meaning |
|---|---|---|
| Junction labelled `r,b_r` | Equation row `r` and its inferred sign | Net inflow must equal `b_r` |
| Channel labelled `e` | Column `e` and its inferred negative/positive rows | The named quantity `x_e` |
| Annotation `[L_e,U_e]` | Order-convex uncertainty and active assertions | `L_e≤x_e≤U_e` |
| Lower-bound action | First subinterval in (4) | Add `x_e≥L_e+1` |
| Upper-bound action | Second subinterval in (4) | Add `x_e≤U_e−1` |
| Retractable assertion label | The absolute predicate actually entered | Delete only that assertion |
| Provisional value, if requested | A feasible vector `f` | An example consistent with the assertions, not an extra assertion |

Formation requires the source identifiers and incidence derived in §2; arbitrary user-drawn connections are not accepted as new source quantities. Any source quantity can be selected through its channel or its list entry. Routing, zooming, and moving labels have no source effect.

Initially the source scaffold is displayed, but there are no author assertions. This is the **empty construction**. It is not a claim that the source data themselves are absent. Uncommitted channels are labelled as possibilities, not drawn as already selected allocations.

The generated gesture dictionary is:

| Device event | Operation |
|---|---|
| Select channel `e`, activate the lower action | Propose the absolute assertion `x_e≥L_e+1` |
| Select channel `e`, activate the upper action | Propose the absolute assertion `x_e≤U_e−1` |
| Drag from a junction to another junction | Select a generated channel with those endpoints, then propose its lower action; if several exist, select its source identifier before applying |
| Select an assertion and delete it | Retract exactly that assertion |
| Select a rejected action | Display its bound contradiction or cut certificate |
| Move a junction or reroute a channel | Change layout only |

For a binary assignment quantity, the lower action is “choose this pair” and the upper action is “exclude this pair.” For a capacity greater than one, the same derived actions mean “require at least one more” and “allow at most one fewer.” These readings are generated from the numeric domain, not supplied separately for the examples.

Display every current primitive action as **available**, **impossible with certificate**, or **not yet evaluated**. Do not label the third category impossible. Finite viewports may paginate the channel list; every source quantity and its status remain discoverable by identifier.

## 5. Partial-state meaning, provenance, and retraction

Let `K` be the finite set of active assertion records. Each record has its own identifier and an absolute predicate `x_e≥k` or `x_e≤k`. Define

\[
L_e=\max(\{\ell_e\}\cup\{k:(x_e\ge k)\in K\}),\qquad
U_e=\min(\{u_e\}\cup\{k:(x_e\le k)\in K\}).
\tag{5}
\]

The public partial drawing denotes exactly

\[
\Gamma_I(K)=\{x\in\mathbb Z^E:Bx=b,\ L\le x\le U\}.
\tag{6}
\]

The implementation also stores some `f∈Γ_I(K)`. This is private auxiliary state. Layout, cached residual data, and `f` do not occur on the right side of (6).

A lower commitment changes the meaning by

\[
\Gamma' = \Gamma\cap\{x:x_e\ge L_e+1\}.
\tag{7}
\]

Its excluded set is exactly `Γ∩{x:x_e=L_e}`. An upper commitment analogously excludes `Γ∩{x:x_e=U_e}`. The preview shows the old bound, new bound, and this excluded predicate. The excluded set may be empty. This is an exact description of what the choice costs; no claim is made to count its elements cheaply.

Every accepted assertion remains retractable. Deleting a record weakens (5), so the previous feasible `f` remains feasible. A deleted nonextremal assertion may leave the effective bounds unchanged. For example, removing `x≥1` while `x≥2` remains does not allow zero again. Assertions store absolute thresholds, not relative “+1” commands that could change meaning after retraction.

Two histories can denote the same set (6) while having different retraction operations. The history identifiers are therefore retained. There is no permanent exclusion during editing. If an external publication or an explicit lock is introduced, its stated effect must be to retain the displayed predicates; it must not silently freeze `f`.

## 6. Deriving the revision moves and the exact menu

### 6.1 Residual directions come from the source equations

For the current feasible `f`, create an auxiliary directed multigraph `R_f`. For each source channel `e:a→h`, create:

* a forward residual arc `a→h`, labelled `(e,+)`, of capacity `U_e−f_e` when this is positive;
* a backward residual arc `h→a`, labelled `(e,−)`, of capacity `f_e−L_e` when this is positive.

A residual arc describes an allowed signed change of a source quantity. Residual arc labels retain source quantity identity, including for parallel channels.

If `g` is another compatible completion, then `B(g−f)=0`. Put `g_e−f_e` units on the forward residual arc when this difference is positive and `f_e−g_e` units on the backward arc when it is negative. The result is a nonnegative integral circulation bounded by the residual capacities.

Every nonzero finite integral circulation decomposes into directed cycles: follow positive arcs until a vertex repeats, subtract the least positive amount on that cycle, and repeat. At least one positive arc is removed on each subtraction. Consequently the revisions needed to move between compatible realizations are generated by conservation cycles. They are derived from the source equations, not an independently supplied rewrite vocabulary.

A cycle used for an actual change must have nonzero signed change in the source coordinates. Traversing the forward and backward residual copies of the *same* channel makes zero change. The endpoint condition in the next theorem excludes this trap.

### 6.2 Exact simultaneous-menu theorem

Let `s(v)` identify the equivalence class of `v` under mutual directed reachability in `R_f`—its strongly connected component. For `L_e<U_e`, define

\[
\begin{aligned}
\operatorname{LowerOK}(e)
&\iff f_e>L_e\ \lor\ s(a)=s(h),\\
\operatorname{UpperOK}(e)
&\iff f_e<U_e\ \lor\ s(a)=s(h).
\end{aligned}
\tag{8}
\]

If `L_e=U_e`, neither strict bound refinement is available.

**Theorem 1.** The lower action is available exactly when some member of (6) satisfies `x_e≥L_e+1`. The upper action is available exactly when some member satisfies `x_e≤U_e−1`. Thus (8) gives the complete exact menu, simultaneously for all coordinates, independently of which feasible `f` was stored.

**Proof for a lower action.** If `f_e>L_e`, integrality gives `f_e≥L_e+1`, so `f` itself is evidence.

Otherwise `f_e=L_e<U_e`. The forward residual arc exists and the backward residual copy of this channel does not. If `s(a)=s(h)`, choose a simple residual path from `h` to `a`. Adding the forward arc of `e` gives a nonzero cycle. Every arc on it has integral residual capacity at least one. Increase or decrease the corresponding source quantities by one according to the residual arc labels. Conservation is preserved, no bound is violated, and `e` increases to `L_e+1`.

Conversely, suppose a compatible `g` has `g_e≥L_e+1`. The difference circulation constructed above uses the forward arc of `e` positively. In its cycle decomposition that arc belongs to a directed cycle, so a path from `h` to `a` exists. Since `a→h` also exists, the endpoints are mutually reachable. This proves both directions. The upper case reverses the directions. ∎

The theorem applies to the entire system (1), not to separate local constraints followed by an assumption that their individually supported choices combine.

### 6.3 Executing a chosen action

When `f` already satisfies the proposed assertion, retain it. Otherwise find the return path used in the proof and augment by one along the cycle. Then add the absolute assertion record, rebuild the residual graph, and recalculate the menu.

The private revision may change many coordinates. None of those changed values becomes an author commitment. Their visible bounds stay unchanged unless the author chose the corresponding bound action.

### 6.4 Why arbitrary residual cycles cannot be used indiscriminately

Take one channel `a→h`, bounds `[0,2]`, and balances forcing its value to be one. At `f_e=1`, both residual directions exist, so the endpoints are mutually reachable. Nevertheless the value cannot increase or decrease: the only two-arc cycle cancels its own change.

Formula (8) is still correct: requiring `x_e≥1` or `x_e≤1` is feasible. It never claims that this interior witness can be changed to two or zero. Larger-value tests must remove both residual copies of the selected source channel, as in §11.

Integrality also matters. Two oppositely directed channels with capacities one and one-half form a residual cycle at zero, but that cycle cannot support a unit increase. Integer capacities exclude this example.

## 7. Refusal means a proved impossibility

For a vertex set `S`, write `δ⁻S` for source channels entering it and `δ⁺S` for source channels leaving it. Every completion satisfies

\[
b(S)=x(\delta^-S)-x(\delta^+S)
\ \ge\ L(\delta^-S)-U(\delta^+S).
\tag{9}
\]

Here each notation denotes the sum over the specified rows or channel identifiers.

Suppose a lower action is refused with `L_e<U_e`. Then `f_e=L_e`, and `a` is not reachable from `h`. Let `S` be all residual vertices reachable from `h`. No residual arc leaves `S`. Therefore every source channel entering `S` has `f=L`, and every source channel leaving `S` has `f=U`. Equation (9) is consequently tight at `f`:

\[
b(S)=L(\delta^-S)-U(\delta^+S).
\tag{10}
\]

The proposed increase of `L_e` raises the right side by one because `e` enters `S`. The proposed bounds would require `b(S)≥b(S)+1`, which is impossible.

For a refused upper action take `S` reachable from `a`. Now `e` leaves `S`; decreasing `U_e` again raises the lower-cut expression by one. If `L_e=U_e`, the certificate is the direct contradiction between the proposed bounds.

**The certificate is checked against the source and the visible assertions.** It does not require trusting the private completion or the path-finding program: sum `b` on `S`, sum the proposed lower bounds on entering channels, and subtract the proposed upper bounds on leaving channels. The strict inequality proves infeasibility.

One requested cut takes `O(n+m)` time to construct, print in full, and verify. It need not be a smallest set of conflicting author assertions.

For a compact certificate covering many refusals, topologically order the residual SCCs, with every residual arc nondecreasing in rank. Each refusal can refer to a suffix of this order: use the suffix beginning at the head rank for a lower refusal and at the tail rank for an upper refusal. No residual arc leaves such a suffix, so the same proof applies. The rank assignment has linear size. If an independent checker is also to verify the SCC claims, provide an inward and outward directed spanning tree for each SCC and check all inter-SCC arcs against the order; these data also have linear size. Expanding a distinct vertex list for every refusal may instead require `Θ(mn)` output.

### Three distinct outcomes

| Outcome | Meaning |
|---|---|
| Refused, with a bound contradiction or cut | The proposed assertions have no source-compatible completion |
| Not yet evaluated | The implementation has not completed the computation; no impossibility claim |
| Source outside the compiler class | The structural recognizer failed; no assertion about whether the source has solutions |

Within the stated class, the exact algorithms terminate with sufficient resources. “Not yet evaluated” is a resource or scheduling status, not a mathematical ambiguity. Rejected proposals leave the current accepted state unchanged. A user can retract active assertions to make previously impossible proposals available.

## 8. Soundness, coverage, and absence of hidden restrictions

A drawing is **fully specified** when `L=U`. Decode it as the vector `x=L`, with source identifiers preserved. The feasible-witness invariant gives `Bx=b`, hence `Ax=c`, so the decoder is sound. Layout and auxiliary state are discarded. Two fully specified drawings denote the same finished value exactly when their corresponding coordinate labels are equal. With this declared equality on completed drawings, the decoder is a bijection onto the source family by the coverage theorem below.

**Theorem 2 (exact attainability).** For every reachable feasible state `K`,

\[
\{\text{decoded finished values reachable without retracting }K\}
=\Gamma_I(K).
\tag{11}
\]

**Proof.** Any subsequent commitment intersects (6) with another predicate, so every finished value on the left satisfies all assertions of `K`. This proves one inclusion.

For the reverse inclusion, fix any target `g∈Γ_I(K)`. Whenever `L_e<g_e`, take the lower action on `e`; whenever `U_e>g_e`, take the upper action on `e`. The target `g` satisfies every proposed assertion, so Theorem 1 permits every step, regardless of the current private `f`. Each step reduces

\[
W=\sum_e(U_e-L_e)
\tag{12}
\]

by exactly one. After exactly the initial value of `W` such steps, all intervals equal `[g_e,g_e]`. The decoded value is `g`. ∎

At the empty construction, `K=∅`, so (11) gives coverage of every member of the source family up to the declared equality. The theorem also handles an imported extendible partial construction after initialization.

There are no feasible dead ends in the primitive language. If some interval has positive width, at least one of its two actions preserves `f`: if `f_e=L_e`, lowering the upper bound preserves it; otherwise raising the lower bound preserves it. Every maximal sequence of accepted primitive commitments without retraction therefore ends after `W` steps in a valid fully specified drawing.

The exact semantic completion set can become a singleton before all displayed bounds collapse. Tightening already implied bounds remains valid. Alternatively, an explicitly priced “record forced values” operation may first establish every coordinate's exact attainable range by §11 and collapse only singleton ranges. That operation makes no choice among completions.

Theorem 2 proves the required private-realization guarantee. Replacing one feasible `f` by another changes neither (6), the exact menu, nor the set of attainable finished values. Only the displayed assertion predicates remove completions. Freezing `f`, or displaying only channels used by `f`, would violate this guarantee.

## 9. Initial feasibility and an empty source family

Initialization first checks whether some proposed lower bound exceeds its upper bound and, if so, returns that direct contradiction. Otherwise it uses one bounded-flow feasibility computation, not an enumeration of completions. Put

\[
x=L+y,\qquad 0\le y\le U-L,\qquad By=d=b-BL.
\tag{13}
\]

If `Σ_v b_v≠0`, equation (3) immediately certifies inconsistency. Otherwise `Σ_v d_v=0`. Add a super-source `s` and super-sink `t`:

* for `d_v<0`, add `s→v` of capacity `−d_v`;
* for `d_v>0`, add `v→t` of capacity `d_v`;
* give each original channel capacity `U_e−L_e`.

An integral maximum flow saturating all arcs leaving `s` gives `y` and hence a feasible `f=L+y`. Conversely, every solution of (13) extends to such a saturated flow. Integer augmentations preserve integrality.

If saturation fails, let `T` be the original vertices reachable from `s` in the final residual graph and set `S=T`. The deficient source-sink cut gives

\[
\sum_{v\in T}d_v+\sum_{e\in\delta^+T}(U_e-L_e)<0,
\]

which, using total balance zero, is precisely

\[
b(S)<L(\delta^-S)-U(\delta^+S).
\tag{14}
\]

Thus initialization also returns an independently checkable cut. This proves sufficiency, as well as necessity, of total balance zero and all inequalities (9).

For an infeasible source, the empty construction denotes the empty set; there is no intended finished value to obtain. The interface displays the source conflict. It does not fabricate a feasible partial state. A general imported set of assertions uses the same initialization procedure, with its effective bounds.

## 10. Computational and display costs

Let `H` be the number of active assertion records. Let `F(n,m)` bound an exact integral maximum-flow computation on the augmented graph. A standard shortest-augmenting-path implementation gives a safe bound `O((n+2)(m+n)^2)` arithmetic operations; its number of augmentations is polynomial in graph size rather than in the numeric capacity [R3]. This is an implementation option, not a required fastest algorithm.

| Task | Charged cost |
|---|---|
| Read and recognize sparse source; derive directions | `O(n+m)` plus input integer bits |
| Initial witness or infeasibility proof | One maximum-flow computation, `F(n,m)` |
| Import `H` independent assertions | Read and aggregate them, then at most `O(H log(H+1)+n+m)` to build indexed history data, plus the feasibility computation |
| Rebuild all primitive statuses | `O(n+m)` |
| Find a particular available status after rebuild | `O(1)` indexed lookup |
| Find some available action by scanning | `O(m)`; a maintained nonempty-interval index can avoid this scan |
| Accept one unit action | `O(n+m)` for return-path search, update, and menu rebuild, plus assertion maintenance |
| Retract one assertion | Ordered-multiset maintenance `O(log(H+1))`, then `O(n+m)` menu rebuild; no new feasibility solve |
| Produce and verify one expanded cut | `O(n+m)` |
| Display all separate expanded cuts | Up to `Θ(mn)` output; use the common rank certificate to avoid duplication |
| Store source, bounds, witness, residual graph | `O(n+m)` records |
| Preserve individual retraction semantics | Additional `O(H)` records |
| Reference Python identifier index allocation | `O(H_peak)` allocated table space, where `H_peak` is the maximum simultaneous active history size |
| Decode and independently verify a finished drawing | `O(n+m)` |
| Render all junction/channel/annotation data | `O(n+m+H)` data items, plus route and text size |

Bounds and balances are binary integers. If their required arithmetic width, including sums, is `w` bits, replacing each scalar comparison, addition, or subtraction by bit arithmetic costs `O(w)`; vertex and record identifiers also require logarithmic bit space. Reading source names costs their encoded length. The claimed linear graph bounds do not mean constant time for arbitrarily long integer labels or identifiers. A dense matrix adapter must scan its `nm` coefficients; the linear recognition bound applies after, or directly to, the sparse two-entry-per-column input.

The executable uses indexed binary heaps for bound extrema and a Python dictionary for active assertion identifiers. Its heap bounds are logarithmic; its dictionary lookup bound is expected. A balanced search tree gives deterministic logarithmic identifier lookup and preserves the stated `O(log(H+1))` assertion-maintenance bound. The history record count concerns live assertions; deleted assertions are not retained for lazy removal. Python's dictionary allocation can retain capacity from the largest simultaneous history even after deletion, so its actual identifier-index allocation is charged by `H_peak` in the table. A shrinking balanced-tree implementation realizes the abstract current-history space bound.

The primitive completion length is `W` from (12). If an interval has width `2^k`, `W` can be exponential in the input bit length. This is a real cost of the chosen primitive vocabulary. It is removed by the explicitly stronger threshold actions in §11, not hidden in “one gesture.”

Simple layout is enough for correctness. A grid with identifier-labelled routes or a channel list can be generated directly. No planarity, minimum-crossing, fixed-screen-area, or human visual-search bound is claimed. Route crossings do not create incidence. Aesthetic layout optimization, if desired, has its own cost.

## 11. Larger gestures and exact attainable value ranges

For a selected channel `e:a→h`, delete **both** residual arcs labelled by `e`. Let the remaining capacitated residual graph be `R_f^{-e}`. Then

\[
\begin{aligned}
\max_{x\in\Gamma}x_e
 &= f_e+\min\bigl(U_e-f_e,\operatorname{maxflow}_{R_f^{-e}}(h,a)\bigr),\\
\min_{x\in\Gamma}x_e
 &= f_e-\min\bigl(f_e-L_e,\operatorname{maxflow}_{R_f^{-e}}(a,h)\bigr).
\end{aligned}
\tag{15}
\]

To prove the first identity, combine any integral `h→a` residual flow with the same amount of positive change on `e`. After cancelling oppositely directed uses of each other source channel, this preserves conservation and all bounds. Conversely, the difference from `f` to a completion with larger `e` yields an `h→a` residual flow after removing `e`, with possible circulations discarded. The second identity reverses directions. Integral path decomposition also realizes every integer between the minimum and maximum, so the projection is exactly that integer interval.

Consequently a proposed threshold `x_e≥k` can be checked and realized with at most one appropriate residual maximum flow if the current witness does not already satisfy it. The same applies to `x_e≤k`. A failed attempt returns a maximum-flow cut, or the generic initialization cut under the proposed bounds. Deleting both residual copies prevents the false cancellation in §6.4.

With threshold entry, any chosen target can be specified in at most `2m` commitments—one lower and one upper threshold per coordinate—with polynomial computation per gesture. Reading and entering the threshold's bits is charged. Computing every coordinate's exact range costs at most `2m` maximum-flow computations by this direct method. The result does not claim that all such numeric ranges come from one SCC computation.

Changing the design requirement from unit refinement to threshold entry therefore exchanges shorter authoring sequences for more expensive individual feasibility and revision steps. Changing it to explicit sets of all completions has a different, exponential cost in §14.

## 12. The requested bijection calibration

Write `x_ij∈{0,1}` for allowed pairs. The source specification is the six row and column sum equations, all equal to one, with allowed quantities

\[
A1,A2,B2,B3,C3,C1.
\]

These equations are unsigned and supplied in row order `A,B,C,1,2,3`. The sign-inference procedure turns the three letter equations into supply junctions `b=−1` and the three number equations into demand junctions `b=+1`. It generates all six channels.

Exactly two bijections satisfy the specification:

\[
M_0=\{A1,B2,C3\},\qquad M_1=\{A2,B3,C1\}.
\tag{16}
\]

To verify this without relying on the implementation: choosing `A1` excludes `C1`, forcing `C3` and then `B2`; choosing `A2` excludes `B2`, forcing `B3` and then `C1`. These exhaust the two possible choices for `A`.

Thus every allowed pair is individually supported. The empty menu offers all six lower actions, whether the private witness is `M_0` or `M_1`. With private `M_0`, choosing `A2` uses the residual cycle

\[
A\to2\to B\to3\to C\to1\to A
\]

and changes the witness to `M_1`. Only `A2` is committed by that gesture.

After the author chooses `A1`, the completion set is `{M_0}`. Choosing `B3` must be refused even though those two pairs have disjoint endpoints. An explicit certificate takes

\[
S=\{C,1,3\},\qquad b(S)=1.
\]

Under the proposed pins, the entering channels `A1` and `B3` have total lower bound two, and no allowed channel leaves `S`. Inequality (9) would require `1≥2`.

Now change the **source specification** by allowing `C2`. The old completion set embeds by setting the new coordinate to zero. There is one new bijection,

\[
M_2=\{A1,B3,C2\}.
\tag{17}
\]

The same two commitments now extend. In the previous cut, the new channel `C2` leaves `S` with upper bound one, changing the right side from two to one. The conflict is removed exactly as the prompt requires.

Adding `C2` is not silently treated as a legal construction step under the old source. It changes eligibility. If source editing is enabled, this extension has a declared transport: append zero to every old completion and retain all old author assertions. Reducing eligibility or changing equations requires renewed feasibility checking.

A drawing of only `M_0` would conceal `A2,B3,C1`. The generated empty drawing displays every source channel and its support status, so it does not make this error. Nor does it infer that all individually available actions can be combined: statuses are recomputed after every accepted commitment.

## 13. A fresh specification and its generated construction

### 13.1 Source supplied without drawing or move vocabulary

Allocate six indistinguishable units from three labelled suppliers `A,B,C` to labelled destinations `P,Q,R`. Let the finished value be an integer matrix `X`, with equality entry by entry. Require

\[
X\mathbf1=(2,2,2)^\mathsf T,\qquad
\mathbf1^\mathsf TX=(3,2,1),\qquad
0\le X\le
\begin{pmatrix}
2&2&0\\
2&1&1\\
1&2&1
\end{pmatrix}.
\tag{18}
\]

The coordinate `AR` is fixed to zero and is eliminated before compiling, with zero inserted by the decoder. Each of the other eight coordinates appears in exactly two unsigned equations. The compiler infers the two sets of row signs, six junctions, eight channels, and the bound actions. No graphical arrangement, pins, partial assignment, or proposed exchanges are in (18).

The generated empty drawing has the following incidence and annotations. Each bracket is a permitted numeric interval, not the provisional value of that channel.

```mermaid
flowchart TB
  A["A: supply 2"]
  B["B: supply 2"]
  C["C: supply 2"]
  P["P: demand 3"]
  Q["Q: demand 2"]
  R["R: demand 1"]
  A -->|"AP [0,2]"| P
  A -->|"AQ [0,2]"| Q
  B -->|"BP [0,2]"| P
  B -->|"BQ [0,1]"| Q
  B -->|"BR [0,1]"| R
  C -->|"CP [0,1]"| P
  C -->|"CQ [0,2]"| Q
  C -->|"CR [0,1]"| R
```

### 13.2 The author's decisions

There are exactly seven completions. They are listed here to make this small demonstration independently inspectable; the workspace algorithm does not enumerate them.

| Completion | Row A `(P,Q,R)` | Row B | Row C |
|---|---|---|---|
| 1 | `(0,2,0)` | `(2,0,0)` | `(1,0,1)` |
| 2 | `(1,1,0)` | `(1,0,1)` | `(1,1,0)` |
| 3 | `(1,1,0)` | `(1,1,0)` | `(1,0,1)` |
| 4 | `(1,1,0)` | `(2,0,0)` | `(0,1,1)` |
| 5 | `(2,0,0)` | `(0,1,1)` | `(1,1,0)` |
| 6 | `(2,0,0)` | `(1,0,1)` | `(0,2,0)` |
| 7 | `(2,0,0)` | `(1,1,0)` | `(0,1,1)` |

The following four native gestures make substantive author choices:

| Step | Absolute assertion entered | Remaining completions |
|---|---|---|
| Empty | None | `1–7` |
| Raise AP lower bound | `AP≥1` | `2–7` |
| Raise AP lower bound again | `AP≥2` | `5,6,7` |
| Raise BR lower bound | `BR≥1` | `5,6` |
| Lower CP upper bound | `CP≤0` | `6` |

Immediately before the last step, the generated menu offers both `CP≥1` and `CP≤0`, which select the two different remaining allocations. It refuses `AQ≥1` and `CR≥1`, although their displayed annotation intervals still have positive width. It also permits the already entailed `CQ≥1`. Thus a displayed interval states the entered bounds, while the adjacent action statuses state exact availability under the entire source; an interval is not a promise that every value in it is attainable. Exact attainable ranges can be requested at the cost in §11.

The last commitment can require changing a private realization of completion 5 into completion 6. Conservation derives the change

\[
BP\mathrel{+}=1,\quad BQ\mathrel{-}=1,\quad
CP\mathrel{-}=1,\quad CQ\mathrel{+}=1.
\]

This changes four provisional quantities while committing only `CP≤0`. The already entered requirements `AP≥2` and `BR≥1` are preserved.

The remaining primitive steps to collapse every interval are, in order,

\[
AQ\le1,\ AQ\le0,\ BP\ge1,\ BP\le1,\ BQ\le0,
\ CQ\ge1,\ CQ\ge2,\ CR\le0.
\tag{19}
\]

All eight are already entailed after the fourth substantive choice. The primitive path has twelve steps, equal to the initial total interval width. Its fully specified drawing decodes to

\[
X=\begin{pmatrix}
2&0&0\\
1&0&1\\
0&2&0
\end{pmatrix},
\]

which directly satisfies (18). An optional forced-values operation can replace the eight entailed steps after paying for exact range calculations; it does not choose a different allocation.

This example exercises nonbinary quantities, the derived directions, partially specified quantities, negative commitments, private nonlocal revisions, source decoding, and independent retraction. It is not another permutation presented under new labels.

## 14. Transferable gains and sharp limits

### 14.1 Compared with copying source syntax

An equation or matrix editor can expose the same input, but syntax editing by itself supplies neither partial-construction semantics nor an exact next-action menu. The derived workspace has equation-to-junction and quantity-to-channel incidence, explicit absolute assertions, and automatically generated conservation revisions.

There is no claim that drawing alone improves computational complexity. A textual interface implementing exactly the same derived operations obtains the same guarantees. The gain comes from the construction language and its algorithms, and transfers across every source in the recognized class.

### 14.2 Compared with enumerating all completions

Take `k` independent `2×2` unrestricted bijection instances. There are exactly `2^k` completions, while the combined source has `4k` junctions and `4k` channels. An explicit list of completions is exponential. The present workspace retains one feasible vector, the bounds, and residual graph data of linear size, and exposes all primitive possibilities by one linear graph pass. This is a genuine separation from explicit completion enumeration.

### 14.3 Compared with checking each proposed move

A direct baseline asks a fresh feasibility solver about each of up to `2m` candidate bound changes. That costs up to `2m` feasibility computations per complete menu. The residual method gives all statuses together in `O(n+m)` after initialization and repairs the chosen unit action by one path search.

This comparison is against that specified baseline, not a lower bound on every possible incremental solver. A solver reusing the same residual structure can achieve the same gain. Larger threshold gestures still need the stronger work in §11.

### 14.4 Unary support is not joint permission

The calibration proves that supported disjoint pairs need not combine. There is also no fixed bound on the number of author pins needed to explain every conflict, even in these polynomially manageable matching instances.

For `k≥2`, take left names `A_1,…,A_k,C` and right names `1,…,k,t`. Allow `A_i` to choose `i` or `t`; allow `C` to choose any of `1,…,k`. Every finished bijection chooses a unique `j` with `A_j→t`, `C→j`, and every other `A_i→i`. There are exactly `k` completions and every allowed pair is supported.

The `k` pins `A_i→i` together are impossible. Any proper subset extends: choose an unpinned `j` and the completion just described. Thus these pin sets are minimally infeasible with unbounded cardinality. Efficient refusal recognition does not imply a bounded number of conflicting author decisions. A cut can still explain them using an aggregate inequality.

### 14.5 A local gesture may require nonlocal maintenance

Use a directed cycle of `k` channels, zero balance at every vertex, and bounds `[0,1]`. Its only completions are all zero and all one. Starting with private all-zero, requiring any one channel to be one forces all `k` private values to change.

Hence maintaining an explicit coordinate-by-coordinate witness can require `Ω(k)` writes for one author gesture. A full eager menu also changes `Θ(k)` statuses. Compressed witnesses or deferred displays may reduce those writes on special families, but they change the storage or display contract. The construction's linear update bound accounts for this nonlocal work.

### 14.6 Why the recognized class matters

Exact graphical authoring does not make arbitrary extension problems easy. Given a Boolean formula `φ(z)`, take finished Boolean assignments satisfying

\[
\neg s\lor\varphi(z).
\tag{20}
\]

The source always has the known completion `s=0,z=0`. The first coordinate commitment `s=1` is available exactly when `φ` is satisfiable. Therefore a uniform polynomial-time exact menu method for this more general source class would provide a polynomial-time Boolean satisfiability algorithm. The known private completion does not remove the difficulty. This is a direct reduction, independent of the matching construction.

The obstruction is stronger for arbitrary effective families over unbounded string domains. For a machine `M`, let finished values be the distinguished value `skip` and all finite strings encoding valid halting computations of `M` after a `run` tag. Equality is string equality and finished-value validity is decidable by checking a finite trace. The empty state always has completion `skip`, but the partial commitment `run` extends exactly when `M` halts. A total exact refusal/acceptance procedure for every such effective source would decide halting. The usual diagonal program that halts exactly when the alleged decider predicts nonhalting rules this out.

These reductions do not limit the theorem for the chosen class. They identify what a broader compiler must change: restrict the source family or commitment language, allow more expensive computation, expose a not-yet-decided status, or allow speculative states with retraction. Concealing alternatives by freezing a private completion is a further restriction and must be declared as such.

## 15. Relationship to the supplied project links

The three linked project results are used as distinctions, not as unverified premises of the construction:

* **Partial-proof editing [P1]** begins with a supplied partial-link language and studies exact extendibility even with a reference proof. Here the partial-state language and primitive moves are generated from equations plus the stated design requirements. Equation (20) independently explains why a reference completion alone cannot solve arbitrary extension problems.
* **Q24 [P2]** studies bounds on the number of pins needed for conflict explanations in a specified language. The family in §14.4 separates that question from the linear-time menu theorem: minimal conflicts can be arbitrarily large.
* **Formula edits [P3]** derives alternative controls for revising a completed polynomial from formulas for its family. Here the author starts with no assertions, and the semantic invariant is the entire set of compatible completions. A private realization serves revision and feasibility only.

No theorem in this document depends on importing a claimed proof from those files. The links were read to establish the requested distinction from prior work.

## 16. Executable verification and scope of the evidence

The accompanying evidence supplies a complete standard-library Python implementation and independent checks. The algorithmic path uses row-sign inference, integral maximum flow, residual strongly connected components, residual-cycle repair, absolute assertion records, and cut certificates. Exhaustive enumeration is confined to the testing oracle and to checking the displayed small examples.

Run:

```sh
python3 q133_verify.py
python3 q133_flow_audit.py
```

The delivered primary suite completed successfully with these counts:

| Primary check | Count |
|---|---:|
| Exact unit-move comparisons against enumerated completions | 251,844 |
| Feasible bound states | 25,322 |
| Private-witness states | 28,600 |
| Residual-cycle repairs | 14,950 |
| Cut refusals | 52,713 |
| Constructive paths to compatible targets | 37,426 |
| Equation systems checked against an independent row-sign oracle | 1,971 |
| Deletions by assertion identifier | 23,555 |
| Direct checks of active-assertion denotations | 31,605 |
| Malformed or substituted refusal certificates rejected | 10 |

The history checks specifically confirm that deleting `AP≥1` while `AP≥2` remains preserves the three completions satisfying the stronger assertion. Deleting both restores all seven allocations; deleting the stronger assertion first leaves the six satisfying `AP≥1`.

The second audit independently checks signed bounds, parallel channels, self-loop robustness of the flow engine, exact menus, repairs, cut certificates, and threshold extrema. With deterministic seed 133 it checks 4,000 feasible instances and 1,500 arbitrary instances, including 28,560 menu entries, 15,949 accepted repairs, 3,011 cut refusals, and 28,560 threshold extrema. Its extra low-level cases do not enlarge the declared algebraic source class. The complete machine-readable outputs accompany the code.

The proof establishes all-size coverage and correctness. Finite testing supplies implementation evidence; it is not asserted to establish the quantified theorem by itself.

## 17. Requirement closure

| Requirement in Q133 | Resolution |
|---|---|
| Effective family with arbitrarily large instances; equality and source data | §2, equation (1) |
| Fixed low-level display/device policy | §3.1 |
| Withheld graphical parts, partial states, commitments, and device bindings are generated | §§2.2–5 |
| Additional design requirements and consequences of changing them | §§3.2–3.3, 11, 14 |
| Meaning of every reachable partial drawing | Equation (6) |
| Exact effect of a native commitment and retraction | Equations (5)–(7) |
| Refusal versus undecided versus unsupported input | §7 |
| Coverage from empty and arbitrary feasible partial states | Theorem 2 |
| No hidden commitment to a private realization | §§5, 6.3, 8 |
| Exclusions disclosed | Exact excluded predicates in §5 |
| No feasible dead ends; extra state and nonlocal costs identified | §§8, 10, 14.5 |
| Finding moves, maintaining data, and evidencing refusals priced | §§7, 9–11 |
| Required bijection calibration, including added C–2 | §12 |
| Fresh specification and substantive construction decisions | §13 |
| Comparison with syntax, enumeration, and repeated completion checks | §§14.1–14.3 |
| Transferable gain and limits rather than a catalogue or solver button | Theorems 1–2 and §14 |

There is no remaining existence, coverage, refusal, or hidden-choice obligation for the class and policy stated here. A universal compiler for arbitrary effective subjects is not claimed; §14.6 supplies the obstruction rather than leaving that extension as an implicit promise.

## References

**[R1]** Jean-Charles Régin. “A Filtering Algorithm for Constraints of Difference in CSPs.” AAAI 1994. [Primary paper](https://cdn.aaai.org/AAAI/1994/AAAI94-055.pdf). Relevant precedent: matching support filtering via alternating paths, cycles, and strongly connected components.

**[R2]** Jean-Charles Régin. “Generalized Arc Consistency for Global Cardinality Constraint.” AAAI 1996. [Primary paper](https://cdn.aaai.org/AAAI/1996/AAAI96-031.pdf). Relevant precedent: feasible-flow residual graphs, support filtering, and reuse after domain changes.

**[R3]** Jack Edmonds and Richard M. Karp. “Theoretical Improvements in Algorithmic Efficiency for Network Flow Problems.” *Journal of the ACM* 19(2), 1972, pp. 248–264. [Primary paper](https://web.eecs.umich.edu/~pettie/matching/Edmonds-Karp-network-flow.pdf). Used for shortest-augmenting-path polynomial initialization; the authoring theorems are proved above.

**[P1]** Project reference at commit `6688cc4`: [Completing freely chosen axiom links in a puzzle with a known proof](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/archive/docs/research/addressed/partial-proof-editing.md).

**[P2]** Project reference at commit `6688cc4`: [Q24 — The sharp bound on terminal pins needed to explain a conflict](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/archive/docs/research/addressed/Q24.md).

**[P3]** Project reference at commit `6688cc4`: [Discover competing ways to change a polynomial](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/tools/engines/formula_edits/README.md).
