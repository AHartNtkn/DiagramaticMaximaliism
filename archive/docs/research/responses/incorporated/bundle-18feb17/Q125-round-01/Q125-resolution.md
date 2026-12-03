# Q125 resolved: deriving a drawing and its directly movable marks

## 1. Result and scope

There is a complete construction for the following unbounded family: finitely many named real quantities, rational linear observations that must remain fixed, and coordinate bounds that must hold throughout a change. The input gives the quantities and preservation requirements. It gives no drawing, handle coordinates, control projection, or gesture decoder.

The construction derives both:

1. the support-minimal legal directions, called **circuits** below;
2. invertible coordinate drawings in which a selected original quantity moves as one visible mark and every other displayed coordinate remains fixed.

Every offered motion has a unique semantic interpretation and preserves the specified observations. Every permitted endpoint can be reached in at most

\[
d=n-\operatorname{rank}A
\]

gestures. Each original quantity stays between its initial and final values throughout the constructed path. The bound is a worst-case optimum under the declared finite catalog of straight, one-parameter motions, when the feasible set has affine dimension \(d\).

The construction supplies an exact local support criterion, an exact choice of pivot minimizing displacement amplification, and an explicit comparison with commands and other spatial readings. It is tested on a separately prepared seven-quantity specification whose visual interpretation was withheld. An independently written checker verifies the original change relation, the full direction catalog, all coordinate inverses, and the recorded actions.

The quadratic control is resolved separately and constructively. Its factor-preservation relation derives root marks and their coefficient updates. The required complex loop returns the coefficients while exchanging the transported root labels. The obstruction concerns retaining a selection, not drawing the unordered root set.

These are complete results for the declared families and motion policies. They do not assert that an arbitrary effective mathematical theory has a canonical drawing or that every continuous control map permits continuation from every initial selection. Sections 8–10 give precise counterexamples to those stronger assertions.

The complete executable companion is `Q125-replay.zip`. The mathematical arguments below do not depend on treating finite tests as proofs of the infinite-family claims.

## 2. The input must distinguish state, preservation, and selection

### 2.1 The effective affine family

Fix \(n\ge1\) distinct immutable keys \(1,\ldots,n\). A state is a function assigning a real number \(x_i\) to each key. Equality is coordinatewise equality with the keys fixed. Equal values at different keys do not identify those keys.

Supply rational linear observation rows as a matrix \(A\), bounds

\[
\ell_i\leq x_i\leq u_i,
\]

where either endpoint may be infinite, and an initial state \(x\). The requested endpoint relation is

\[
R(x,y)\iff Ay=Ax\quad\text{and}\quad
\ell\leq x,y\leq u. \tag{1}
\]

Every intermediate state must satisfy the same observations and bounds. If a selected quantity at key \(j\) must remain fixed, append the row \(e_j^T\) to \(A\). If a key is selected for manipulation instead, retain its key as the actual selection; do not replace it by a different key having a convenient value.

Affine observations \(Rx+t\) reduce to the same condition \(Ry=Rx\). Parameters, matrices, bounds, and recorded endpoints are rationally described in the executable version. The continuous state space is real: a recorded segment denotes its affine interpolation at **every real** parameter value, not merely at sampled times. The mathematical construction also applies to real endpoints; the executable claims concern finitely described exact inputs.

For a fixed observation value \(b\), write

\[
X_b=\{x\in\mathbb R^n:Ax=b,\ \ell\leq x\leq u\},
\qquad K=\ker A.
\]

Optional requests with their own starting states are separate scenarios in the same family. They need not belong to the initial state's particular \(X_b\). In the fresh example all recorded scenarios do belong to the same \(X_b\).

### 2.2 Preserving an actual choice is stronger than finding a compatible one

For a polynomial, “the target has some factor in common with the source” does not preserve a factor the user actually selected. For example, let

\[
P(z)=z^2-1,
\qquad Q(z)=(z+1)(z-2).
\]

They have the factor \(z+1\) in common. If the user selected \(z-1\) to remain fixed, the change is invalid because \(Q(1)=-2\).

Thus

\[
\exists a\,[P(a)=Q(a)=0]
\]

and

\[
P(a_0)=Q(a_0)=0\quad\text{for the actual selected }a_0
\]

are different specifications. This distinction applies equally to geometric continuations. A solver may not silently discard a selected witness and solve a fresh existential problem at the next frame.

## 3. Reusable devices and the restriction that gives motion its meaning

### 3.1 Calibrated coordinate drawings

The device library permits ordered calibrated rails. Each rail has a point whose coordinate denotes a printed rational linear functional of the state. A drawing uses a nonsingular rational matrix \(T\):

\[
q=Tx.
\]

The rail labels specify the rows of \(T\). The complete list of positions determines \(x=T^{-1}q\). Stable key labels, fixed rail positions, and the formulas distinguish the quantities even when numerical values coincide.

The primitive direct gesture is:

> Select one eligible rail point, move its coordinate continuously, and keep every other displayed coordinate fixed. Decode every intermediate state by the inverse of the displayed chart.

For an active rail \(j\) and pointer displacement \(\tau\), this rule forces

\[
x(\tau)=x+\tau T^{-1}e_j. \tag{2}
\]

There is no independent callback allowed to reinterpret the pointer coordinate as an unrelated command. The moved point must occupy its denoted value after decoding. All nondragged positions remain fixed. The active point in the construction below denotes an **original quantity** \(x_j\), not a numerical name for a command.

This is a substantive device constraint. In the raw drawing \(T=I\), a single point can move while preserving the observations exactly when

\[
Ae_j=0. \tag{3}
\]

If every column of \(A\) is nonzero, no raw single-point motion is legal, although a command can still change several quantities simultaneously. Changing the coordinate drawing can turn such a legal simultaneous update into a one-point motion.

### 3.2 Alternative primitives and explicit choices

The procedure retains a competing raw-coordinate drawing. It may display a **linked motion**: dragging a chosen raw quantity moves a specified set of other raw points by derived ratios. Every changed point is charged. A two-quantity conservation law also permits an adjacent-interval drawing: the two quantities are interval lengths and their common boundary is the handle. Section 7 derives that drawing.

If several legal directions change the selected key, selecting that key alone does not specify the intended direction. The interface exposes the eligible directions, their changed keys, and their ratios, or displays separate panes for them. Choosing a pane changes the displayed coordinates without changing the semantic state. It is charged separately from the subsequent drag.

There are consequently three distinct selections:

- a persistent semantic key or factor already selected by the user;
- a legal direction compatible with that selection;
- a visible point in the chosen coordinate drawing.

The procedure does not infer the second from the first when several choices remain. Once both are fixed, formula (2) determines the continuation uniquely.

The ideal device accepts exact scalar coordinates. The replay uses rational values. Pixel rounding is used only for the illustrative SVG; printed values and certificates remain exact. A finite-resolution implementation must charge numerical entry, zoom, or precision as needed. No claim below treats an arbitrary real number as a constant-size physical input.

## 4. Derive directions, then derive the drawing

### 4.1 Compute all support-minimal directions

For \(c\in K\), put

\[
\operatorname{supp}c=\{i:c_i\ne0\}.
\]

A **circuit direction** is a nonzero \(c\in K\) for which no nonzero \(v\in K\) satisfies \(\operatorname{supp}v\subsetneq\operatorname{supp}c\). This is minimality by set inclusion, not minimum cardinality among all nonzero directions. Directions differing by a nonzero scalar describe the same line. Normalize each rational line to a primitive integer vector whose first nonzero entry is positive.

The following finite algorithm derives the complete list.

1. Compute \(r=\operatorname{rank}A\).
2. Enumerate subsets \(S\subseteq\{1,\ldots,n\}\) of size at most \(r+1\).
3. Compute \(\ker A_S\), where \(A_S\) uses precisely the columns indexed by \(S\).
4. Retain \(S\) exactly when that kernel is one-dimensional and its generator has no zero coordinate.
5. Extend the generator by zeros and normalize it.

**Why this is exact.** A minimal dependent set of columns has one-dimensional dependency space and all coefficients nonzero. Conversely, a one-dimensional dependency space with all coefficients nonzero cannot admit a dependency on a proper subset. A minimal dependent set has at most \(r+1\) columns: deleting any one column gives an independent set of size \(|S|-1\le r\).

This step computes directions from preservation equations. It does not select directions from a supplied list of drags. Circuits and their conformal decomposition are established linear-algebraic notions; the published background is Rockafellar's elementary-vector theorem and later circuit algorithms [R1, R2]. The drawing construction and its device interpretation are specified explicitly next.

### 4.2 Derive an invertible chart for each direction and eligible key

For every circuit \(c\) and every \(j\in\operatorname{supp}c\), construct

\[
\boxed{
q_j=x_j,\qquad
q_i=x_i-\frac{c_i}{c_j}x_j\quad(i\ne j).
} \tag{4}
\]

Its inverse is

\[
\boxed{
x_j=q_j,\qquad
x_i=q_i+\frac{c_i}{c_j}q_j\quad(i\ne j).
} \tag{5}
\]

The chart has determinant one, as is also immediate from the two inverse formulas. The selected point denotes the original quantity at key \(j\). Each other point denotes the exact linear expression printed on its rail. For \(i\notin\operatorname{supp}c\), it still denotes \(x_i\).

If the selected point moves from \(x_j\) to \(x_j+\tau\), keeping the other coordinates fixed forces

\[
\boxed{x'=x+\frac{\tau}{c_j}c.} \tag{6}
\]

Thus the inverse drawing determines the update. Formula (6) is not an additional dictionary supplied by the problem author.

The output for an instance consists of its raw drawing, the derived direction/pivot panes, exact labels, inverse formulas, eligible active points, and allowed displacement intervals. The direction/pivot panes are a finite generated design family. A zero kernel produces the raw drawing with no nontrivial manipulation handles; it does not manufacture an edit.

### 4.3 Determine the entire allowed motion interval

It is convenient to parameterize a direction by \(x+\alpha c\). Intersect all constraints

\[
\ell_i\le x_i+\alpha c_i\le u_i. \tag{7}
\]

For \(c_i>0\), this contributes

\[
\frac{\ell_i-x_i}{c_i}\le\alpha\le
\frac{u_i-x_i}{c_i};
\]

for \(c_i<0\), reverse the two endpoint inequalities. Zero coordinates of \(c\) contribute no bound after validating the current state. The intersection is an interval containing zero, possibly unbounded or reduced to \(\{0\}\).

The active handle displacement is \(\tau=c_j\alpha\), and its absolute coordinate is \(q_j=x_j+c_j\alpha\). Reverse the displayed interval endpoints when \(c_j<0\). The executable field `parameter_interval` refers to \(\alpha\), not to the pixel coordinate or to \(q_j\).

Only motions in this interval are offered. A proposed motion outside it is rejected or stopped at its endpoint. A point at a zero-length interval is not presented as permitting a nonzero drag.

### 4.4 Correctness of every offered action

For all allowed \(\alpha\),

\[
A(x+\alpha c)=Ax
\]

because \(Ac=0\). Equation (7) proves the bounds. For \(i\ne j\), direct substitution into (4) gives

\[
x_i+\alpha c_i-\frac{c_i}{c_j}(x_j+\alpha c_j)
=x_i-\frac{c_i}{c_j}x_j.
\]

Therefore every inactive displayed coordinate remains fixed. The active coordinate equals the actual \(x_j\) throughout. The forward and inverse identities prove that the full drawing determines the exact state before, during, and after the motion.

A protected key has zero coefficient in every circuit, so its value and its key remain fixed. A moving selected key retains its identity while its value changes. Changing the active key for the next gesture is an explicit new selection. A contrast at rail \(i\) is not silently identified with the original quantity \(x_i\) when its formula differs from \(x_i\).

For a displayed implementation, simultaneous updates mean that each published frame is the decoded state. Internal sequential writes must be buffered before publishing the next frame if intermediate writes would violate an invariant. Buffering does not remove the charge for those writes.

## 5. Every promised endpoint is reachable

### 5.1 A conformal circuit exists

A vector \(v\) is **conformal** to \(d\) when every nonzero \(v_i\) has the same sign as \(d_i\). In particular, \(v_i=0\) wherever \(d_i=0\).

Let \(0\ne d\in K\), put \(S=\operatorname{supp}d\), and write \(s_i=\operatorname{sign}d_i\) on \(S\). Consider the nonempty compact polytope

\[
P_d=\left\{v\in K:
v_i=0\ (i\notin S),\quad s_i v_i\ge0,
\quad\sum_{i\in S}s_i v_i=1\right\}.
\]

It is nonempty because a positive normalization of \(d\) belongs to it. It is bounded because all \(s_i v_i\) are nonnegative and sum to one. Choose a vertex \(v\), and let \(T=\operatorname{supp}v\).

If the restricted kernel

\[
K_T=\{w\in K:\operatorname{supp}w\subseteq T\}
\]

had dimension at least two, there would be a nonzero \(h\in K_T\) with \(\sum s_i h_i=0\). For sufficiently small \(\epsilon>0\), both \(v+\epsilon h\) and \(v-\epsilon h\) would belong to \(P_d\), contradicting that \(v\) is a vertex. Thus \(K_T\) is one-dimensional. A dependency on a proper subset of \(T\) would be independent of \(v\) in \(K_T\), so no such dependency exists. Therefore \(v\) lies on a circuit line and is conformal to \(d\).

For rational \(A\), that circuit line has a rational generator. Its sign can be chosen conformal to \(d\).

### 5.2 Construct a path and bound its number of gestures

Given \(x,y\in X_b\), start with residual \(d=y-x\). If it is nonzero, choose a signed circuit \(c\) conformal to it, and set

\[
\alpha=\min_{i:c_i\ne0}\frac{d_i}{c_i}>0. \tag{8}
\]

Use the derived chart to make the gesture

\[
x\leftarrow x+\alpha c,
\qquad d\leftarrow d-\alpha c.
\]

Each residual coordinate retains its sign or becomes zero. At least one becomes zero. Consequently the entire affine segment lies coordinatewise between its start and \(y\), and all segments lie between the original \(x\) and \(y\). All specified bounds and observations hold throughout.

There is a stronger termination measure than the number of nonzero coordinates. If a coordinate \(j\) is eliminated from the residual, then \(c_j\ne0\), so the coordinate functional \(v\mapsto v_j\) is nonzero on the old restricted kernel \(K_S\). The new restricted kernel satisfies

\[
K_{S'}\subseteq\{v\in K_S:v_j=0\}.
\]

Its dimension drops by at least one. The process therefore finishes in at most

\[
\dim K_{\operatorname{supp}(y-x)}\le n-r \tag{9}
\]

gestures. For rational endpoints, every recorded intermediate state and displacement is rational.

This proves completeness against the original relation (1), including boundary states with zero quantities. It also proves the stronger promise that quantities equal at the two endpoints never change during the constructed path.

The step is maximal within the interval between the current state and the requested endpoint, not necessarily maximal within the whole feasible set. These are different motion policies. A device requiring every gesture to continue to the boundary of \(X_b\) is not the device proved complete here.

### 5.3 Why merely choosing a basis is insufficient

A basis of \(K\) spans all endpoint differences but may provide no feasible motion at a boundary. For example, for \(A=(1,1,1)\), the vectors

\[
b_1=(0,1,-1),\qquad b_2=(1,1,-2)
\]

span \(K\). At the nonnegative state \((1,0,0)\), every nonzero positive or negative move along either vector creates a negative coordinate. Nevertheless \((0,1,0)\) is a permitted endpoint, reached by the circuit direction \((-1,1,0)\).

The fresh example in Section 11 supplies another failure, this time for the basis returned by ordinary lexicographic row reduction. The completeness theorem uses the circuit catalog, not only a spanning set.

### 5.4 The gesture bound is optimal for the declared device

Suppose \(X_b\) has affine dimension \(d\), and the device has finitely many fixed straight directions, with one scalar amount per gesture. After at most \(k\) gestures from \(x\), every endpoint lies in a span of at most \(k\) catalog directions translated by \(x\). There are finitely many such spans.

If \(k<d\), each is a proper linear subspace of the \(d\)-dimensional affine hull. Their finite union cannot include a relatively open subset: for each subspace choose a nonzero linear functional vanishing on it; the product is a nonzero polynomial, which cannot vanish on an open set. Since \(X_b\) has nonempty relative interior, some permitted target requires at least \(d\) gestures.

After using the actual affine hull when additional bounds force equalities, the upper bound (9) and this lower bound agree. The supplied implementation reports \(n-r\), which remains valid when bounds reduce the affine dimension but need not then be tight. No claim is made that an endpoint command must use \(d\) invocations.

## 6. Obstructions and selection criteria

### 6.1 Source locality and display locality are different resources

For a nonzero gesture along \(c\), exactly \(|\operatorname{supp}c|\) original quantities change. In the raw drawing, that many quantity points move. In chart (4), one point moves. The source update still has \(|\operatorname{supp}c|\) writes if the source quantities are stored explicitly.

A budget permitting at most \(k\) changed raw quantities admits a nonzero legal displacement only if

\[
\exists c\in K\setminus\{0\}:|\operatorname{supp}c|\le k. \tag{10}
\]

The smallest possible support is a circuit support. For an actual selected movable key \(j\), restrict to circuits with \(c_j\ne0\), and also test their feasible intervals at the current state. Independence of every relevant smaller column subset certifies an obstruction. At a boundary, direction existence alone is insufficient; the interval test may give only zero.

For a whole fixed feasible set, call a circuit line **feasible** if two distinct feasible states differ along it. Under the policy requiring coordinatewise monotone paths for every endpoint pair, a source-write budget \(k\) is sufficient and necessary exactly when every feasible circuit has support size at most \(k\).

Sufficiency follows from Section 5. For necessity, take endpoints differing along a feasible circuit \(c\). Monotonicity fixes every coordinate outside its support. The restricted kernel on that support is one-dimensional. Every nonzero step must therefore be proportional to \(c\) and change its full support. More gestures cannot repair a budget smaller than that support.

Feasibility of a circuit can itself be checked by rational linear feasibility for

\[
Ax=b,\quad \ell\le x\le u,\quad
\ell\le x+t c\le u,\quad 0<t\le1.
\]

The circuit catalog in the executable is unpruned; its intervals disable infeasible motions at the current state. The sharp all-pairs budget assertion refers to feasible circuits, not to disabled directions.

For completeness, the linear feasibility test above has a finite rational elimination procedure. Replace each equality by two inequalities. For a variable being eliminated, rewrite its nonzero-coefficient inequalities as lower or upper bounds. Require every lower bound to be at most every upper bound, using a strict comparison when either bound is strict; retain inequalities independent of that variable. If one kind of bound is absent, the variable can be chosen sufficiently large or small. Repeating this operation leaves only rational comparisons. This handles the strict inequality \(t>0\) and gives a checkable elimination certificate.

### 6.2 Choose a pivot by a stated metric

For a unit displacement of the selected quantity in chart (4), the source displacement is \(c/c_j\). Define its amplification by

\[
G_\infty(c,j)=\max_i\left|\frac{c_i}{c_j}\right|.
\]

Among eligible actual-coordinate pivots, this is minimized precisely by maximizing \(|c_j|\). The same choice minimizes \(\|c/c_j\|_2\), because its numerator is independent of \(j\). The implementation chooses a maximum-magnitude coefficient and breaks ties by key order. If the user has already selected the moving key, that selection is retained instead; the compiler does not substitute a better-conditioned key.

For positive per-key source-write costs, a minimum-support sufficiently small legal motion changing a selected key can be chosen on a circuit. Indeed, a conformal decomposition of any such displacement has a circuit changing that key with support no larger than the original support. A prescribed large one-step change still requires its own interval check.

### 6.3 Enumerating the design family may be expensive

The catalog has one line per circuit and one chart per eligible pivot. It is finite for every finite input. It is not uniformly polynomial in \(n\).

For an \(r\times n\) rational Vandermonde matrix on distinct parameters, every \(r\) columns are independent. Every \((r+1)\)-subset is therefore a circuit support, giving exactly \(\binom n{r+1}\) directions. Choosing \(r+1=\lfloor n/2\rfloor\) gives at least \(2^n/(n+1)\) directions, since the largest of the \(n+1\) binomial coefficients is at least their average.

An explicit complete catalog must pay for that output. A parameterized or on-demand interface can avoid storing every pane simultaneously. The construction does not equate catalog size with unavoidable physical memory. It does require charging the work to choose, generate, and display a requested pane.

Semantics alone does not select a unique drawing: a linear space admits many invertible coordinate charts. Here the named quantities, one-point device rule, support costs, and amplification metric specify what is being optimized. Nonsingular row operations on \(A\) leave the circuit lines and resulting design family unchanged. Renaming keys transports the construction with those keys. An arbitrary change in which scalar distinctions count as named constituents changes the task.

## 7. An unbounded family with three spatial readings and a command baseline

Let

\[
X_M=\{x\in\mathbb R_{\ge0}^n:\sum_i x_i=M\},\qquad M>0.
\]

The state has named quantities, with no drawing specified. All changes preserving the total are requested.

### 7.1 Derive a movable interval boundary

Here \(A=(1,\ldots,1)\). Every two columns are minimally dependent, and every nonzero legal direction has at least two nonzero coordinates. The circuit lines are exactly

\[
c^{ij}=e_i-e_j,\qquad i<j.
\]

There are \(\binom n2\) lines. For active key \(i\), formula (4) becomes

\[
q_i=x_i,\qquad q_j=x_i+x_j,\qquad q_k=x_k\ (k\ne i,j).
\]

This algebra derives an interval drawing: draw an interval of length \(q_j\), put its internal boundary at \(q_i\), and label the left and right lengths by keys \(i,j\). Display the other quantities on their ordinary rails. The two lengths are exactly \(x_i\) and \(x_j=q_j-q_i\), so this picture determines the original state.

Dragging the boundary by \(\delta\) forces

\[
x_i'=x_i+\delta,\qquad x_j'=x_j-\delta,
\qquad -x_i\le\delta\le x_j. \tag{11}
\]

No target drawing or transfer dictionary was supplied. The direction was derived from total preservation, the conserved pair sum from the chart, and the boundary interpretation from the reusable interval primitive.

If either length is zero, the key is retained and the permitted direction is one-sided. The selectable boundary must be distinguished from the static outer endpoint even when their screen positions coincide. If both are zero, its allowed interval is a singleton.

### 7.2 Compare with raw quantities and a fixed cumulative strip

In a raw bar drawing, the same transfer moves two quantity endpoints. A raw one-point-only policy cannot implement it. A linked two-point policy can, with two changed point positions.

In a fixed-order strip, use cumulative boundaries

\[
s_k=\sum_{h=1}^k x_h,\qquad k=1,\ldots,n-1,
\]

with outer endpoints \(0,M\). Moving only \(s_k\) transfers quantity between adjacent keys \(k,k+1\). For a transfer between keys \(i<j\), all and only

\[
s_i,s_{i+1},\ldots,s_{j-1}
\]

change, each by the same amount. Therefore a one-stroke linked transfer changes exactly \(j-i\) strip boundaries.

If only one boundary may move per gesture, routing the quantity through the adjacent keys uses \(j-i\) gestures; the keys between the endpoints temporarily gain and lose quantity. This is legal when only the total and nonnegativity must hold. It is invalid when every intermediate key is required to keep its endpoint value throughout. Under that stronger promise, the strip must permit the linked movement of all \(j-i\) boundaries or change its spatial reading.

For uniformly weighted unordered pairs, the exact mean number of changed strip boundaries is

\[
\frac{\sum_{d=1}^{n-1}d(n-d)}{\binom n2}
=\frac{n+1}{3},
\]

and the maximum is \(n-1\). The derived pair-interval drawing moves one boundary for every pair, with two source writes. The pair must first be selected and the drawing updated.

| Design or operation | Quantity writes for one pair transfer | Changed geometric positions during the transfer | Additional work |
|---|---:|---:|---|
| Structured command `transfer(i,j,δ)` | 2 | Depends on the accompanying drawing | Identify two keys and specify an exact amount |
| Raw bars with linked motion | 2 | 2 | Select the partner and amount |
| Derived pair interval | 2 | 1 | Select the pair; create or switch its local chart |
| Fixed strip, linked nonadjacent transfer | 2 | \(\lvert i-j\rvert\) | Identify the endpoints and linked boundary range |
| Fixed strip, one adjacent transfer per gesture | \(2\lvert i-j\rvert\) writes over the route | \(\lvert i-j\rvert\) movements over the route | \(\lvert i-j\rvert\) gestures; intermediate keys vary |

The last row describes routing without batching its intermediate semantic states. The table counts point or boundary positions. If numerical labels for both changed quantities are also displayed, both labels must be updated in every design that shows them.

### 7.3 Charge location, specification, reads, and maintenance

Use separate counters:

\[
(L,S,G,W,P,H),
\]

where \(L\) is constituent-location work, \(S\) is change-specification work, \(G\) is gesture count or extent, \(W\) is source maintenance, \(P\) is drawing maintenance, and \(H\) is selection/mode state.

In an indexed interface, a known key identifies its stored coordinate and rail. In a scan interface, allow up to \(n\) label probes to find a key. Neither a pointer nor a typed key is granted free identification: selecting an arbitrary pair distinguishes \(\binom n2\) possibilities, requiring at least \(\lceil\log_2\binom n2\rceil\) binary distinctions if no pair was already selected. Exact numeric input has its own description length.

For a general circuit chart with support size \(s\):

- Updating an explicitly stored source state costs \(s\) coordinate writes per nonzero published frame.
- Creating the chart from raw quantities evaluates at most \(s-1\) nontrivial contrasts; other coordinates are unchanged. A sparse chart switch costs \(O(s+s')\) arithmetic and label/value maintenance between supports of sizes \(s,s'\), with fixed rail slots. A complete redraw costs \(O(n)\) if that is how the renderer is implemented.
- Reading a raw quantity from a contrast chart uses one displayed value for the pivot and unaffected keys, and at most two displayed values plus a multiply and add for another changed key, by (5).
- Reading the corresponding contrast from the raw drawing has the reverse extra arithmetic cost.
- The chosen direction/pivot is retained during the gesture. Keeping the semantic key and using its printed formula prevents value-based accidental reselection.

For the pair interval, \(s=2\), so sparse chart switching is constant work; an \(n^2\)-sized precomputed menu is unnecessary because a pair of keys generates the chart directly. If every pair pane is instead displayed simultaneously, its space and repaint costs must be charged.

The illustrative side-by-side SVG compares two alternatives. If both views are kept live, both incur maintenance: four raw positions plus one derived position move in the fresh example. It would be incorrect to report one position for that combined live display.

### 7.4 An explicit preference criterion

Suppose a batch has \(B\) transfers on the same selected pair. Let \(p\) be the cost of changing a geometric position; let \(C\) include the pair-chart entry/exit and extra reading costs, after charging source updates and key/amount selection equally. Then

\[
\operatorname{cost}_{\rm raw}=2Bp,
\qquad
\operatorname{cost}_{\rm pair}=Bp+C.
\]

The pair drawing is preferable by this criterion exactly when \(Bp>C\). Frequent changes of pair can reverse the comparison. A task emphasizing raw-quantity reads can favor raw bars; a task emphasizing repeated conservation-preserving motions can favor the pair boundary. The costs, not an asserted universal human preference, decide.

Commands are not artificially weakened. A structured command can use exactly the generated circuit and interval calculation, with the same source update. An endpoint command can specify an entire \(y\), validate (1), and use the straight interpolation \((1-t)x+ty\), reaching it in one invocation. It pays for specifying, validating, and updating the relevant coordinates. Direct one-parameter gestures have the bound (9), which can be larger than one. The proved benefit is a stated geometric locality and denotation property, not unconditional computational superiority over commands.

## 8. Derive the quadratic root drawing from factor preservation

### 8.1 Recover the branches from coefficients and the edit relation

Work over \(\mathbb C\), or a field in which the quadratic splits. Let

\[
P(z)=z^2+bz+c,
\qquad Q(z)=P(z)+uz+v.
\]

The existence of a common linear factor is equivalent to

\[
F_P(u,v)=v^2-buv+cu^2=0. \tag{12}
\]

If \(u\ne0\), the common root must be \(-v/u\); substituting it into \(P\) gives (12). If \(u=0\), (12) forces \(v=0\), which is the identical polynomial. Thus no special case is omitted.

For square-free \(P=(z-a)(z-r)\),

\[
F_P(u,v)=(v+au)(v+ru).
\]

Its distinct linear branches identify the fixed roots. On the branch fixing \(a\), the normalized change direction is \((-1,a)\). Polynomial division gives the moving root \(r=-b-a\). A root mark therefore comes from decomposing the legal edit relation; it is not a supplied coefficient-to-handle map.

The resulting picture places the two root values on the real line or complex plane. A mark at \(r\) denotes the monic factor \(z-r\). Its persistent token, when needed, records the continuation from an actually selected initial root; token identity is not equality of its changing factor values.

Moving that mark by \(\delta\), while the mark at \(a\) stays fixed, forces

\[
P'(z)=(z-a)(z-r-\delta),
\qquad
\boxed{b'=b-\delta,\quad c'=c+a\delta.} \tag{13}
\]

The multiplication identity certifies the interpretation at every intermediate value of \(\delta\).

### 8.2 Why a coefficient slider has a different meaning

For a simple root \(r\), implicit differentiation gives

\[
dr=-\frac{r\,db+dc}{2r+b}. \tag{14}
\]

A nonzero constant-coefficient change moves both simple roots. Changing only \(b\) moves each nonzero simple root; a root at zero is the explicit exceptional case. Preserving a specified root \(a\) requires \(dc=-a\,db\), which is exactly (13).

A competing coefficient-plane drawing can display the line \(c=-ab-a^2\) for a selected fixed root \(a\). Motion along that line also works, but changes both coefficient coordinates unless \(a=0\). It must retain the selected value \(a\); recovering some compatible line from the final coefficients is not the same selection policy.

### 8.3 Real square-free quadratics: names and reachability

For \(b,c\in\mathbb R\) and \(\Delta=b^2-4c>0\), the roots

\[
r_-=\frac{-b-\sqrt\Delta}{2},\qquad
r_+=\frac{-b+\sqrt\Delta}{2}
\]

are continuous and satisfy \(r_-<r_+\). Thus order gives a global continuous labeling. If the user selected one root, its rank still has to be retained; order removes history-dependent exchange of the ranks.

There is also an intermediate-state restriction. If \(a\) must remain fixed, the moving real root cannot pass from one side of \(a\) to the other without colliding with it. The operating regions are \(( -\infty,a)\) and \((a,\infty)\). The interface offers either interval according to the actual starting root. A requested endpoint across \(a\) receives a collision obstruction if every intermediate polynomial must remain real-rooted and square-free.

For example, replacing the moving root \(-1\) by \(2\) while fixing \(1\) gives square-free endpoints, but no allowed continuous real path with that fixed factor. An endpoint-only commit policy can accept it; that is a different policy.

### 8.4 Complex square-free quadratics: every noncolliding replacement is available

With \(a\) fixed, the moving root belongs to \(\mathbb C\setminus\{a\}\). Any two allowed values can be joined by a polygonal path avoiding \(a\). More generally, with finitely many fixed roots, choose a waypoint away from the finitely many lines through a fixed root and either endpoint. Both segments avoid every fixed root. Rational complex waypoints can be found by enumeration when the data are rationally described.

Therefore one factor replacement needs at most two straight segments. If a drag stroke may bend, they are two segments of one stroke; if every gesture must be straight, they are at most two gestures. This claim is about collision avoidance, not finite screen separation or root-isolation cost.

## 9. The required complex loop and what its endpoint forgets

Transport tokens \(A,B\) from roots \(-1,1\), respectively. Use local parameter \(t\in[0,1]\) on each segment.

| Segment | Token \(A\)'s root value | Token \(B\)'s root value | \(b\) | \(c\) |
|---|---|---|---|---|
| Move \(-1\to i\), fix \(1\) | \(-1+(1+i)t\) | \(1\) | \(-(1+i)t\) | \(-1+(1+i)t\) |
| Move \(1\to-1\), fix \(i\) | \(i\) | \(1-2t\) | \(2t-1-i\) | \(i(1-2t)\) |
| Move \(i\to1\), fix \(-1\) | \(i+(1-i)t\) | \(-1\) | \((1-i)(1-t)\) | \(-i-(1-i)t\) |

The coefficient vertices are

\[
\boxed{(0,-1)\to(-1-i,i)\to(1-i,-i)\to(0,-1).} \tag{15}
\]

The squared root separations are, respectively,

\[
2(t-1)^2+2,\qquad (2t-1)^2+1,\qquad 2t^2+2.
\]

They are at least one. Thus every intermediate polynomial is square-free, and every segment preserves its stated fixed factor. The fixed factor changes between segments; this loop does not keep one numerical factor fixed throughout all three moves.

At the end, token \(A\) denotes the factor \(z-1\), and token \(B\) denotes \(z+1\). The coefficient endpoint determines the polynomial and its unordered factor set. It does not determine the transported token assignment. The constant coefficient path and the three-segment loop have identical coefficient endpoints but different assignments of the same initial tokens.

Consequently an endpoint alone recovers:

- the current polynomial and its unordered root set;
- any symmetric function of the roots;
- a newly chosen root under an additional selection convention, if one is specified.

It does not recover which final root continues a specified initial token, the induced label permutation, or the traversed path. Retaining the current token-to-root assignment suffices for subsequent root-identity operations; storing the entire path is unnecessary for that particular requirement.

### 9.1 Unbounded polynomial family

For a monic square-free degree-\(n\) polynomial \(P\) over \(\mathbb C\), require one linear-factor replacement while all other factors remain fixed. For an effective exact version, take algebraic complex coefficients and algebraically specified polygonal gesture knots. The topological statements allow arbitrary complex coefficients. The coefficient differences lie on the lines

\[
\mathbb C\cdot\frac{P(z)}{z-r},\qquad P(r)=0.
\]

Derive each monic cofactor from the corresponding line and divide \(P\) by it. The quotient is \(z-r\), giving the mark's root value. Conversely, moving \(r\) to \(r+\delta\) forces

\[
P'=P-\delta\frac{P}{z-r}. \tag{16}
\]

This derives a one-root drawing and update law for every degree. For the specified algebraic coefficient domain, one may equivalently derive the factors by exact algebraic root isolation from the coefficients [R7]; that computation and its precision cost must be charged. Once the selected root is known, synthetic division and (16) take \(O(n)\) field operations. For nonzero \(\delta\), precisely the coefficient positions where \(P/(z-r)\) is nonzero change. If all its coefficients are nonzero, all \(n\) nonleading coefficients change while one root point moves. Explicit coefficient storage incurs those writes. Retaining roots as primary data can instead defer coefficient materialization until a coefficient query; commands can use the same storage policy.

For all-real distinct roots, a selected moving root is restricted to its interval between neighboring fixed roots. Over \(\mathbb C\), two segments suffice to avoid the finite set of other roots. Root points can be arbitrarily close, so a uniform finite-pixel picking guarantee additionally requires scale, separation, zoom, or an explicit selector.

To justify the permutation claim at an arbitrary configuration, choose a real linear projection of \(\mathbb C\) giving distinct values on the finitely many roots, and order the roots by those values. For two consecutive roots, their closed projection strip has no other root. Choose a noncollinear waypoint strictly between those projection values. The three-segment triangular exchange stays in that strip, avoids every other root, and exchanges just the two chosen tokens. The adjacent exchanges generate every permutation. At fixed coefficients the number of distinguishable retained alternatives is therefore at least

\[
n\quad\text{for one distinguished root},
\qquad n!\quad\text{for all persistent root labels}.
\]

The corresponding conditional information bounds are \(\lceil\log_2n\rceil\) and \(\lceil\log_2(n!)\rceil\) bits. They count alternatives conditional on exact coefficients; they exclude numerical-precision costs and do not assert a globally continuous product encoding using a fixed discrete label.

The replay implements the quadratic arithmetic case over \(\mathbb Q(i)\) when the discriminant has a square root in that field. It rejects unsupported algebraic extensions rather than approximating them. The general degree construction and its proofs do not claim that this small replay script implements arbitrary algebraic-number arithmetic.

## 10. When to retain memory, restrict the region, expose a choice, or reject

Let \(E\) be the set of semantic states together with the selection information that must persist, and let \(p:E\to B\) forget that selection. This relation is derived from the semantic selection requirement. For roots,

\[
E=\{(P,r):P(r)=0,\ P\text{ square-free}\},\qquad p(P,r)=P.
\]

There are three different tasks: find some point of a fiber; choose a section from current base state alone; or lift a path from an actually specified point of the starting fiber. These tasks must not be conflated.

For square-free roots, the nonzero derivative \(P'(r)\) gives a unique local root function near each root; disjoint root neighborhoods give an \(n\)-sheeted covering. Covering-space lifting supplies unique continuation from the actual initial selection [R3, Proposition 1.30].

On a path-connected, locally path-connected operating region \(U\), an endpoint-only continuous rule agreeing with a given initial selection exists exactly when every loop in \(U\) returns that selection to itself. This is the covering lifting criterion applied to the identity map [R3, Proposition 1.33]. Explicitly, define the selected value at an endpoint by lifting a path to it. It is independent of the chosen path exactly when every resulting loop fixes the initial selection. Local covering charts then give continuity.

For quadratics, a loop exchanges the roots exactly when the discriminant has odd winding around zero. This follows from \(r_\pm=(-b\pm\sqrt\Delta)/2\): one odd winding reverses the chosen square root. A simply connected operating region avoiding the discriminant suffices for a section, and branch cuts or local root neighborhoods provide concrete restrictions.

| Condition under the declared policy | Required response |
|---|---|
| Chart inverse gives one legal state for each allowed pointer position | Use that inverse; no additional branch choice is needed |
| A cover has nontrivial transport of the actual selection around an allowed loop | Retain the lifted selection, restrict loops, or expose an explicit reselection |
| Several continuations satisfy the equations from the same selected state | Specify an additional transport rule or expose the alternatives |
| The selected continuation terminates although other compatible states exist | Stop or restrict the operating region; another compatible state is a reselection |
| A requested change violates the device support or intermediate-state constraints | Supply the corresponding independence, collision, or interval obstruction |

The affine circuit chart has a global inverse and a fixed keyed selection; there is no root-like monodromy. It still retains its current key and chosen mode during a drag. The moment example's protected key \(e\) remains the same key even when another quantity equals its value or when some quantities vanish.

### 10.1 Endpoint existence does not prove continuation

Consider

\[
p(u)=u^3-u,\qquad \gamma(t)=-t,\quad0\le t\le1,
\]

with actual initial selection \(u(0)=1\). Every base value has a real preimage. Put

\[
a=1/\sqrt3,\qquad \beta=2/(3\sqrt3).
\]

The selected branch decreases to \(a\) as \(t\uparrow\beta\), where

\[
u^3-u+\beta=(u-a)^2(u+2a).
\]

For \(t>\beta\), the only real preimage lies on the negative branch and tends to \(-2a\) as \(t\downarrow\beta\). It cannot continuously extend the selected value \(a\). Smoothness, surjectivity, and existence of a compatible endpoint are insufficient. Replacing the vanished branch by the negative preimage changes the actual selection.

### 10.2 A second loop: transport rules can matter even on a contractible region

For a separate control, let a visible point have coordinates \((x,y)\), and let a retained scalar \(z\) obey the motion rule

\[
dz=x\,dy.
\]

Along a piecewise smooth pointer path and specified initial \(z_0\), the unique permitted continuation is

\[
z(t)=z_0+\int_0^t x(s)y'(s)\,ds.
\]

Following the rectangle

\[
(0,0)\to(a,0)\to(a,b)\to(0,b)\to(0,0)
\]

changes \(z\) by \(ab\): only the upward edge contributes. The visible point returns to its start, but the retained scalar need not. This region is contractible, and the projection \((x,y,z)\mapsto(x,y)\) even has the section \(z=0\). That section does not obey the stated transport rule along every motion.

This separates a rule-dependent transport effect from the discrete covering obstruction in the root example. The covering criterion is exact for coverings; it must not be promoted to a criterion for arbitrary motion rules. One can retain \(z\), show it as an extra coordinate, restrict the path policy, or explicitly reset it. Which response is correct depends on whether the specification permits resetting it.

## 11. Fresh specification, derived drawing, and independent checks

### 11.1 What was withheld

A separate analysis prepared a semantic specification for keyed nonnegative quantities. It supplied keys, rational weights, a selected immutable key, initial quantities, and endpoint requests. It supplied no drawing, handle projection, layout, or motion dictionary. The general circuit/chart procedure was fixed in `procedure-frozen.md` before opening that JSON input. The semantic family had been communicated; this is a reproducible withheld-visual test, not a statistical claim of out-of-distribution generalization.

The input is `blind-spec.json`, SHA-256

```text
9dc974370ba4a42b289dacbe99ad277449387e3467d6a12e9984befb67151a9d
```

The frozen procedure's SHA-256 is

```text
ea877b428f838ad93fd0db1b0e8cfddefe46402c0f3a550661f32c519d280b6e
```

### 11.2 Original semantic requirements

There are seven keys \(a,b,c,d,e,f,g\), with weights

\[
(-3,-2,-1,0,1,2,3).
\]

The initial quantities are

\[
x=(1,2,3,4,3,2,1).
\]

Preserve total quantity, weighted sum, weighted square sum, and the quantity at selected key \(e\). Their values are

\[
(16,0,40,3).
\]

Every quantity must stay nonnegative at every real intermediate time. Keys and their weight assignments remain distinguishable; equal or zero quantities do not merge records.

The coefficient matrix is derived directly from those requirements:

\[
A=\begin{pmatrix}
1&1&1&1&1&1&1\\
-3&-2&-1&0&1&2&3\\
9&4&1&0&1&4&9\\
0&0&0&0&1&0&0
\end{pmatrix}.
\]

It has rank four and nullity three. The compiler derives 15 circuit lines and 60 direction/pivot charts.

### 11.3 A concrete generated drawing

The first derived circuit is

\[
c=(1,-3,3,-1,0,0,0).
\]

Keys \(b,c\) both maximize coefficient magnitude. The fixed tie rule chooses key \(b\). Formula (4) derives the displayed coordinates

\[
q=(a+b/3,\ b,\ c+b,\ d-b/3,\ e,\ f,\ g).
\]

Initially,

\[
q=(5/3,2,5,10/3,3,2,1).
\]

Move only the point denoting \(b\) from \(2\) to \(1/2\). Every other displayed coordinate stays fixed. The inverse gives

\[
x'=(3/2,1/2,9/2,7/2,3,2,1).
\]

This is the first requested endpoint. Its four source changes are forced by the coordinate denotations. The protected key \(e\) still denotes the same keyed quantity with value three.

The entire feasible circuit interval from the initial state is \(-1\le\alpha\le2/3\); since \(b=2-3\alpha\), the absolute handle interval is \(0\le b\le5\). The first target uses \(\alpha=1/2\). The second target uses \(\alpha=2/3\), reaching the boundary \(b=0\), with no ambiguity about key identity.

The third request is

\[
(1/3,0,10,0,3,0,8/3).
\]

The same procedure reaches it in three gestures:

| Stage | a | b | c | d | e | f | g |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial | 1 | 2 | 3 | 4 | 3 | 2 | 1 |
| After 1 | 1/3 | 2 | 6 | 4/3 | 3 | 2 | 4/3 |
| After 2 | 1/3 | 6/5 | 8 | 0 | 3 | 2 | 22/15 |
| After 3 | 1/3 | 0 | 10 | 0 | 3 | 0 | 8/3 |

All entries move monotonically toward their final values. The required zero quantities remain identifiable records.

### 11.4 An independent unbounded calculation

For \(n\ge5\), use \(n\) distinct rational weights, nonnegative quantities, and one protected key. The observation rows are \(1,w,w^2,e_j\). Their rank is four. The first three are independent by the Vandermonde determinant. The fourth cannot be their combination: a quadratic polynomial would then vanish at at least four distinct unselected weights while taking value one at the selected weight.

Every nonzero legal displacement changes at least four unselected quantities. For four unselected indices \(T\), the values

\[
c_i^T=\frac{1}{\prod_{k\in T\setminus\{i\}}(w_i-w_k)}
\quad(i\in T),\qquad c_i^T=0\quad(i\notin T)
\]

give a circuit: comparing the cubic coefficient in Lagrange interpolation of \(1,z,z^2\) proves the three moment sums vanish. Three columns are independent, and every larger dependent support includes a four-element one. Thus these are exactly the circuit lines, numbering \(\binom{n-1}{4}\).

The construction consequently reaches every requested pair in at most \(n-4\) gestures. Four source writes per nonzero circuit gesture are necessary. One moving mark in a derived chart is achievable. This gives an additional unbounded-family result independent of the total-only example.

### 11.5 A boundary counterexample that the procedure handles

The legal state

\[
v=(23/9,0,0,80/9,3,0,14/9)
\]

has the same four observations. Ordinary row reduction with pivot keys \(a,b,c,e\) gives three free-coordinate directions. In each, coordinates \(b,c\) have opposite signs. Because both quantities are zero at \(v\), each direction has allowed interval \([0,0]\) there. That particular fixed-basis controller cannot leave \(v\), or reach it from another state by a finite nonzero last segment.

The circuit procedure reaches \(v\) from the initial state in three steps, and the independent checker verifies them. This is a counterexample to “a spanning basis proves reachability,” not a claim that every possible three-direction controller fails.

### 11.6 What was actually checked

`check.py` does not import the synthesizer. For the fresh input it reconstructs the original moments from the supplied weights and selected key; it does not trust the certificate's matrix. It then checks:

- the complete set of minimal dependent supports by independent column-subset ranks;
- each primitive direction and every direction/pivot chart and inverse;
- the full offered parameter interval at every recorded gesture start;
- the selected handle displacement and the other fixed displayed coordinates;
- the original observation values, immutable quantities, and coordinate bounds;
- local and global coordinatewise betweenness;
- strict decrease of the restricted kernel dimension, the gesture bound, and final equality;
- coverage of all supplied endpoint requests.

An additional semantic oracle uses the four-weight formula above, enumerates all eight vertices of the fresh fiber, and rechecks the compiler's state paths directly against the original relation.

| Replay result | Exact value |
|---|---:|
| Column subsets examined by the certificate checker | 119 |
| Circuit lines / charts | 15 / 60 |
| Gestures for the three supplied requests | 1, 1, 3 |
| Vertices of the fresh fiber | 8 |
| Ordered vertex-pair traces | 64 |
| Total recorded traces, including requests and basis counterexample | 68 |
| Total affine gestures in those traces | 104 |
| Maximum gestures in one recorded trace | 3 |
| Original quantity writes during those gestures | 416 |
| Changed chart-point positions during those gestures | 104 |
| Deliberately corrupted certificates rejected | 9 |
| Affine and polynomial behavioral tests passed | 16 |
| Independently audited rational matrices, seed 125 | 60 |

The repaint total excludes chart switches and numerical labels; Section 7 specifies those additional charges. Each real intermediate point is certified by affine identities and convex coordinate bounds, not by finite time sampling.

The nine corruption tests remove a circuit or chart, alter an inverse, substitute the observation matrix, change the protected quantity while preserving the three moments, introduce a negative quantity while preserving all four affine observations, change the handle displacement, broaden an advertised motion interval to include illegal values, and omit a requested endpoint. Each is rejected.

The polynomial replay derives roots from coefficient input and verifies coefficient identities as polynomials in the motion parameter. Euclidean polynomial gcd independently checks the actual held factor. An exact collision-parameter test rejects a segment with square-free endpoints that collides at \(t=2/3\). The required loop has minimum squared separation one, equal initial/final coefficients, and exchanged tracked root values.

Finite replay checks validate these implementations and examples. The all-pairs and all-dimensions claims are established by Sections 4–6 and the unbounded-family proofs above.

## 12. Replay files and relation to the linked work

From the extracted `q125-replay` directory, use:

```sh
python3 run_all.py
```

The core replay uses only the Python standard library. Its individual commands are:

```sh
python3 -m unittest discover -v
python3 replay_affine.py
python3 check.py blind-spec.json blind-certificate.json
python3 polynomial_controls.py polynomial-input.json --output polynomial-result.json
```

The bundle includes the fixed semantic inputs, frozen procedure, synthesizer, independent checker, semantic oracle, generated certificates, exact results, drawings, and negative checks. `audit_random.py` is an additional reproducible 60-case audit with seed 125; it explicitly requires the optional SymPy dependency. The main replay does not require it.

The uploaded links describe three relevant starting points. The dragology engine accepts supplied candidate encodings and compares them [R4]. The affine-observation note derives minimal edits while leaving projection, placement, and glyph choice open [R5]. The interaction note distinguishes sections, path lifting, and online continuation for supplied controls [R6].

The additional construction here is equation (4): legal semantic directions produce invertible coordinate drawings and actual-quantity handles. Their inverse determines the update, and their costs can be compared with raw and interval drawings. The polynomial construction additionally derives the root incidence relation from factor preservation before applying the selection analysis.

### Request coverage

| Requested issue | Resolution |
|---|---|
| Effective family, equality, changes, preservation, intermediates, selection | Sections 2 and 11 |
| No supplied drawing, handle projection, or gesture dictionary | Sections 3–4; semantic input files |
| Construct marks and check their denotation before, during, after motion | Equations (4)–(7), Section 11.3 |
| Every offered action is sound; every promised change is available | Sections 4.4–5 |
| Gesture bound and meaningful device/locality constraint | Sections 3, 5.4, and 6 |
| Actual selection versus fresh compatible choice | Sections 2.2 and 9–10 |
| Memory, restricted regions, exposed choices, obstructions | Sections 6 and 8–10 |
| Commands and competing spatial interpretations, with acquisition and maintenance | Section 7 |
| Construction and selection/tradeoff on an unbounded family | Sections 5–7 and 11.4 |
| Fresh semantic specification with visual interpretation withheld | Section 11 |
| Replayable inputs and independent checks against original relations | Sections 11.6–12 and executable bundle |
| Required real and complex quadratic controls | Sections 8–9 |
| Additional control separating local transport and endpoint recovery | Section 10.2 |

### References

- **[R1]** R. T. Rockafellar, *The Elementary Vectors of a Subspace of Rⁿ*, in *Combinatorial Mathematics and its Applications* (1969), pp. 104–127, especially Theorem 1. [Author-hosted paper](https://sites.math.washington.edu/~rtr/papers/rtr020-ElemVectors.pdf).
- **[R2]** Steffen Borgwardt and Charles Viss, *A Polyhedral Model for Enumeration and Optimization over the Set of Circuits*, arXiv:1811.00444, especially the conformal decomposition results and Section 4.2. [Paper](https://arxiv.org/pdf/1811.00444).
- **[R3]** Allen Hatcher, *Algebraic Topology*, Section 1.3, Propositions 1.30 and 1.33. [Author-hosted book](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf).
- **[R4]** DiagramaticMaximaliism, *Choose a drag representation*, pinned revision `90b430f`. [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/dragology/README.md).
- **[R5]** DiagramaticMaximaliism, *Derive local edits from the readings they must preserve*, pinned revision `90b430f`. [Note](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/docs/domain-problems/affine-observation-edits.md).
- **[R6]** DiagramaticMaximaliism, *Specify interactions and compare feasible designs*, pinned revision `90b430f`. [Note](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/docs/domain-problems/interaction.md).
- **[R7]** SageMath reference manual, *Isolate Complex Roots of Polynomials*: certified isolation for exact integer, rational, Gaussian rational, and algebraic coefficients, with algebraic-number output. [Primary implementation documentation](https://doc.sagemath.org/html/en/reference/polynomial_rings/sage/rings/polynomial/complex_roots.html). This is a reference for the effective algebraic extension, not a dependency of the supplied standard-library replay.
