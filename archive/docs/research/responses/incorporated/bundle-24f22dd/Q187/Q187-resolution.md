# Q187 — Inventing a diagram from the native question

## Result and reading order

There is a constructive partial answer: **derive a complete residual test for the requested capability, and give its equality, arithmetic, order or continuation laws a spatial realization.** The native domain and the question select the test; the designer does not supply a quotient, graph, separating functional, covering space or preferred picture.

The theorem below covers four infinite native classes: integer and rational linear movement, nonnegative rational linear movement, positive integer scalar movement, and continuous finite choices described by semialgebraic equations over a compact base of dimension at most one. Its output is a diagram, an explicit interpretation of its marks, a reading procedure, and a certificate connecting that procedure to the original mathematics. The construction can report that its drawing exceeds a fixed physical budget. That report concerns the construction, not every possible diagram.

This is a theorem about choosing an interpretation within a declared mathematical scope. It is more than layout under an already supplied interpretation. It is not a universal characterization of mathematical visualization, an optimality theorem over all visual languages, or an empirical claim about human comprehension. The standard algebraic and topological algorithms used below are credited in the references. The contribution here is their explicit composition into a native-to-diagram procedure with an independently usable handoff and a tested interpretation choice.

**Read the following plates and instructions before §7, which gives the native answers.** The separate `Q187-reader.html` presents the same plates with answers initially hidden. Its mathematical legends and evidence are visible before any verdict.

### Reader plate A: arithmetic

The left position denotes a residue, not a Euclidean coordinate. Check the changes made by every move. In the right panel rational intermediate states are permitted; follow the exact signed steps.

![The integer quotient and the rational path](figures/01-arithmetic.png)

### Reader plate B: continuous signed choices

Choose either starting row. Follow one circuit and its endpoint pairing. Decide whether the resulting signed vector equals the one with which you started. Vertical lane position is a choice identifier, not the vertical coordinate of a vector.

![Two native families and their derived endpoint matchings](figures/02-continuation.png)

### Reader plate C: a separately sourced native question

Only whole nonnegative numbers of packets of sizes 6, 9 and 20 are permitted. Place a requested total in its residue lane, then compare it with that lane's first attained value. The side calculations certify the first values; the rays use the legal addition of 6. This native problem is drawn from Chapman and O'Neill's *Factoring in the Chicken McNugget monoid* [4].

![Attainability by discrete thresholds](figures/03-thresholds.png)

### Reader plate D: the same equation with different laws

Read each coefficient domain. Determine whether the depicted residue, order or signed displacement is preserved by that domain's legal combinations.

![A residue, an ordered separator and a signed path for one native equation](figures/04-law-choice.png)

## 1. What is promised before the designer chooses a case

### 1.1 Native scope

Let \(A\in\mathbb Q^{n\times m}\), with \(n\ge1\) and \(m\ge0\), and let \(b\in\mathbb Q^n\) be a rational displacement. The first three forms ask for a witness or an obstruction:

\[
\exists c\in D^m:\quad Ac=b,
\qquad D\in\{\mathbb Z,\mathbb Q,\mathbb Q_{\ge0}\}.
\tag{1}
\]

The fourth form asks

\[
b=\sum_{j=1}^m n_j a_j,
\qquad n_j\in\mathbb N,\quad a_j\in\mathbb Z_{>0},\quad b\in\mathbb Z,
\tag{2}
\]

where \(\mathbb N=\{0,1,2,\ldots\}\) and the increment list is nonempty.

The continuous form gives rational polynomial formulas defining compact sets

\[
B\subseteq\mathbb R^p,
\qquad W\subseteq B\times\mathbb R^q,
\qquad \dim B\le1.
\tag{3}
\]

Here \((b,z)\in W\) means exactly that \(z\) is a permitted native choice at setting \(b\). The question is whether a continuous function \(s:B\to\mathbb R^q\) satisfies \((b,s(b))\in W\) everywhere. The class requires projection \(W\to B\) to be a surjective local homeomorphism. Section 6 gives a decidable test on the equations; the designer need not recognize or assert a covering-space interpretation.

An empty base has the empty section. An empty move list in (1) permits only the zero displacement. These cases are resolved directly. Disconnected bases are handled separately on each connected subset. Finite lists of independent questions are also in scope. Arbitrary coupling between such questions, arbitrary nonlinear integer equations, and singular continuous-choice relations are not claimed.

These conditions can be tested without choosing a visual medium. Matrix entries, coefficient domains, positivity of the scalar increments, compactness, dimension and the local condition in §6 are native properties.

The designer supplies the exact law and intended output. Extracting a formula from ordinary language is recorded mathematical work. For additive moves, no invention is hidden in that extraction: a finite legal sequence has a sum, and grouping repeated moves gives its coefficients. If inverses are legal, coefficients may be negative; if only additions are legal, they may not. For a continuous choice, write all original witness equations and preserve the distinctions in the requested answer, including a sign when a signed vector is requested.

### 1.2 Available resources and what each contributes

| Resource | Contribution | What it does not supply |
|---|---|---|
| Exact native brief | Domains, legal operations, equations, quantifiers and requested recovery | A visual interpretation |
| Mathematical library | Smith and Gaussian elimination; rational feasibility; shortest paths; real quantifier elimination and semialgebraic decomposition | An instance's invariant, threshold, separating row or continuation matching |
| Construction language | Labels, separated ports, rails, ticks, polygonal paths, endpoint identification, explicit nonjunction crossings | Native meanings for these features |
| Reader contract | Permitted comparisons, exact arithmetic, path tracing and reusable inference rules | A free answer decoder or unlimited precision |
| Physical budget | Width, height, resolution, label size and allowed pages | An assurance that every instance fits |
| Human judgment | Faithful formulation of the question and choice of output/reader costs | A required subject-specific graphical idea within the promised class |

In the semialgebraic branch, an exact algebraic coordinate is named by rational polynomial data and rational isolating intervals or sign conditions selecting its root. Branches are specified by finite semialgebraic formulas. The reader may check the resulting finite rational/sign certificates, directly or with the stated exact mathematical library. Equality is never inferred from two approximate decimal values. The encoded lengths and the integer/rational/sign-check work belong to the dictionary and verification costs.

The native input does not have a field saying “use residues,” “draw a cone,” “make a cover,” or “use these coordinates.” The arithmetic program takes move vectors, a start, a target and a coefficient domain. The polynomial matrix program takes the four polynomial matrix entries. Both derive their interpretation data.

For the four main plates the declared canvas allowance is at most 1400 by 900 pixels, with a minimum meaningful port/gap resolution of 4 pixels and text at least 11 points in the 100-dpi rendering. This is a stated design allowance, not a perceptual measurement. The cold application states its own A4 allowance before its calculations; that allowance was not separately preregistered before the agent considered a case.

### 1.3 Constructive guarantee

**Theorem 1 — Native interpretation construction.** For every input in (1), (2) or (3), the procedure in §§2–6 terminates and constructs:

1. an exact finite certificate for a witness or obstruction;
2. a finite set of native quantities and relations sufficient for the requested recovery;
3. a finite diagram and a dictionary assigning each meaningful mark and spatial relation its native denotation;
4. a reading procedure whose result is valid in the original input;
5. a computable physical-size and reading-work bound.

If the literal construction fits the specified budget, it produces a permitted figure. Otherwise it reports the required resources and, when allowed, constructs the paginated or order-compressed alternative described below. A rejected fit is not a proof that no other adequate figure fits.

**Proof.** Sections 3–6 construct exact residual tests by terminating native algorithms. Each residual relation has an explicit spatial realization and decoding rule. Section 9 constructs any required finite incidence diagram at positive resolution and accounts for exact labels. Composition preserves the native witness or obstruction. All choices are deterministic after source order and the declared fit policy are fixed; no unprovided interpretation is needed. The per-branch proofs establish both existence and nonexistence results, rather than merely checking a supplied positive certificate. ∎

This claim is partial but not confined to one interpreted device. In plate D, the same vectors and the same computed linear form require either a residue comparison or an ordinary order comparison. In plate C, neither a group quotient nor a rational cone retains the required distinction. In plate B, the relevant spatial relation is continuation between distinct native witnesses. Those changes follow from the native laws.

## 2. The common discovery rule

The shared procedure is to **eliminate witness choices until the remaining compatibility can be checked, then realize exactly the laws of that compatibility.** The statement alone is a heuristic; the following table makes it a complete rule on the declared scope.

| Native witness law | Computed residual data | Spatial relation and why it is valid |
|---|---|---|
| Integer coefficients | A cokernel coordinate from \(UAV=D\) | Equal residue positions mean equal classes modulo a computed integer; every legal translation fixes the class |
| Rational coefficients | Left-nullspace evaluations, or a solution vector | Equal affine levels express the surviving equations; end-to-end signed displacements express addition |
| Nonnegative rational coefficients | A nonnegative solution, or a separating row \(y\) | Ordinary order of \(yA\) and \(yb\) expresses the inequality preserved by nonnegative combinations |
| Nonnegative integer scalar coefficients | A least reachable value in every residue class | Lane identity expresses congruence; position above the first value expresses the separate nonnegativity condition |
| Continuous finite choices | Exact continuation bijections and loop permutations | Joined endpoints express equality of limiting native witnesses; uninterrupted strands express unique continuation |

For every branch retain these five records: the native formula, the derived test, the meaning map, the native verification, and the cost ledger. A path used as a vector sum and a path used as continuous continuation are not given the same semantic interpretation just because both use a stroke.

The question also determines which marks deserve space. A single failed invariant suffices for one negative reachability query; a depiction classifying every target retains all nontrivial invariants. A positive cone witness needs at most \(\operatorname{rank}A\) selected generators. A threshold depiction needs the minima and their legal extension rule. A section query can discard the interior geometry of the base after retaining the exact continuation along each required loop. None of these reductions asserts faithful recovery of native information that the query does not ask for.

There is no unpriced “most insightful” optimization. The default rule uses the exact applicable construction, discards tests irrelevant to the specified output, and uses source order to resolve ties. If the designer requests a different tradeoff between legend length, arithmetic, trace distance and area, compare the constructions under that explicit tariff.

## 3. Integer and rational movement: derive classes or displacements

### 3.1 Integer coefficients

Clear the denominators of \(A,b\) by one positive integer \(h\). This preserves (1). Compute unimodular integer matrices \(U,V\) and a diagonal matrix

\[
D=U(hA)V=\operatorname{diag}(d_1,\ldots,d_r,0),
\qquad d_i>0.
\tag{4}
\]

Unimodular means integer entries and determinant \(\pm1\). Smith decomposition is a standard constructive integer algorithm [1]. Its certificate is independently checkable by multiplying the matrices and checking the determinants. Put \(c=U(hb)\). Since \(V^{-1}\) preserves \(\mathbb Z^m\),

\[
\exists n\in\mathbb Z^m:An=b
\iff
\bigwedge_{i\le r}d_i\mid c_i
\quad\land\quad
\bigwedge_{i>r}c_i=0.
\tag{5}
\]

This proves the interpretation: the coordinates

\[
\Phi(z)=
\left((Uh z)_i\bmod d_i\right)_{i\le r, d_i>1}
\oplus
\left((Uh z)_i\right)_{i>r}
\tag{6}
\]

on the scaled integral ambient states are invariant under every legal addition. For rational ambient states with a fixed start, apply this map to the scaled displacements for which it is integral; the query itself has that property. The full quotient characterization is a statement about \(\mathbb Z^n/(hA)\mathbb Z^m\), not all of \(\mathbb Q^n\).

Draw a cyclic sequence of \(d_i\) separated positions for a torsion coordinate. Its cyclic successor denotes adding one in \(\mathbb Z/d_i\), not adding a native legal move. Draw separate equality registers or ordered ticks for the free coordinates. Place the start at zero and the target at its computed values. Legal moves preserve every depicted quotient coordinate. Thus different target and start positions certify the obstruction. The diagram is a quotient of the task-relevant native states, not an injective drawing of their original coordinates.

If (5) holds, choose \(z_i=c_i/d_i\) for \(i\le r\), with all unused entries zero, and return \(n=Vz\). Draw the native vector displacements with these signed multiplicities. Expanding a word costs \(\sum|n_j|\) steps; an exact multiplicity label is a shorter certificate only when the reader is permitted the corresponding integer arithmetic.

### 3.2 Rational coefficients

Gaussian elimination gives a basis of left-nullspace rows \(L\). Then

\[
\exists q\in\mathbb Q^m:Aq=b\iff Lb=0.
\tag{7}
\]

To see completeness, row reduction turns \(Aq=b\) into pivot equations together with precisely its zero-row consistency conditions. The latter span the left-nullspace conditions. If they vanish, set free variables to zero and solve the pivot equations. All arithmetic stays rational.

A failed row produces two distinct affine levels: every move evaluates to zero, while the target does not. A successful solution produces a signed vector path. In more than two dimensions, use one coordinate rail per native coordinate; concatenate the exact positive and negative contributions separately and compare their totals with the target coordinate. This proves coordinate equality without pretending to embed an arbitrary-dimensional vector space injectively in the plane.

A residue test cannot simply be retained after permitting rational coefficients. For example, any homomorphism from a divisible additive group to a finite group has trivial image: if the target group has exponent \(d\), write \(x=dy\), so \(f(x)=d f(y)=0\). The changed arithmetic removes the specific finite-group obstruction.

### 3.3 State-domain restrictions are part of the native law

Suppose the state must remain in \(\mathbb Z^n\), but a step may be a rational multiple of one integer vector \(a\ne0\). Put \(g=\gcd(|a_1|,\ldots,|a_n|)\). Then

\[
\{qa:q\in\mathbb Q,\ qa\in\mathbb Z^n\}
=\mathbb Z\,(a/g).
\tag{8}
\]

One inclusion is immediate. For the other, Bézout coefficients \(u_i\) with \(\sum u_i a_i=g\) give \(qg=\sum u_i(qa_i)\in\mathbb Z\). Thus the correct move matrix uses the primitive integer columns \(a/g\). A zero column contributes no movement. This preprocessing can differ from allowing rational intermediate states, which uses (7). It also differs from allowing a rational combination of several moves in a single step.

The supplied probe has primitive columns, so (8) leaves its integer move law unchanged. This is a substantive ambiguity in that probe's rational variant, resolved explicitly in §7 rather than by changing the state space without notice.

## 4. Nonnegative rational movement: derive an order test

For \(Ac=b\), \(c\ge0\), enumerate linearly independent column subsets of size at most \(r=\operatorname{rank}A\); solve their exact equations and test nonnegativity. Include the empty support when \(b=0\).

**Completeness of this finite search.** If a positive-support solution uses dependent columns, choose a nonzero dependence \(v\) with at least one positive entry. Replace its coefficients \(c\) by \(c-tv\), where \(t\) is the least ratio \(c_i/v_i\) among \(v_i>0\). No coefficient becomes negative, at least one becomes zero, and the sum is unchanged. Repetition yields independent support. Independent rational columns determine rational coefficients for a rational target. There are at most \(\sum_{j=0}^{r}\binom mj\) subsets to test.

If that search fails, construct a rational row \(y\) satisfying

\[
yA\ge0,\qquad yb=-1.
\tag{9}
\]

This is the theorem-of-alternatives certificate [2]. A self-contained existence argument is useful here. The cone generated by \(A\) is a finite union of cones on independent column subsets by the preceding elimination, and each such cone is closed; hence the cone is closed. Let \(u\) be its closest point to \(b\). With \(y=u-b\), the nearest-point inequality and the cone property give \(yu=0\), \(yA\ge0\), and \(yb=-\|u-b\|^2<0\). Scale the row to make its last value \(-1\). The constraints in (9) have rational coefficients. Fourier–Motzkin elimination and rational back substitution produce a rational solution whenever they have a real solution, so the certificate can be computed exactly.

The figure now uses **ordinary order**. Position each \(ya_j\) on a rail relative to zero, and position \(yb\) on the same rail. All allowed nonnegative contributions remain on the nonnegative side under addition. The target is on the other side. The reason is visible once the exact native pairings have been checked.

If rank-spaced labelled positions replace metric positions, the drawing communicates order only. Concatenation of those compressed gaps does not compute addition. Alternatively, clear denominators and use a metric scale for the exact sums, charging the resulting extent. For a positive certificate, draw the selected nonnegative scaled vectors or their coordinate rails; a negative coefficient must not be depicted as an allowed forward move.

## 5. Positive integer increments: derive residue and threshold together

Let \(a=\min_j a_j\). Adding this legal increment preserves residue modulo \(a\) and increases the total. This native closure property derives the correct addresses; they are not supplied by the input.

Create vertices \(r\in\mathbb Z/a\), and for every increment draw the derived weighted relation

\[
r\longrightarrow(r+a_j)\bmod a,
\qquad\text{weight }a_j.
\tag{10}
\]

Compute distances \(w_r\) from zero; use \(\infty\) for an unreachable residue. Retain shortest-path predecessors. The construction is established in the Frobenius/Apéry literature [3,5]; it is used here as one exact interpretation branch, without a novelty claim for its mathematics.

**Theorem 2 — Exact threshold realization.**

\[
\sum_j\mathbb N a_j
=
\bigcup_{r:w_r<\infty}\{w_r+qa:q\in\mathbb N\}.
\tag{11}
\]

**Proof.** Every legal sum determines a path from zero with that sum as its weight and its residue as its endpoint. Thus it cannot be smaller than the shortest distance to that residue. Conversely, a shortest path realizes \(w_r\). Every larger integer in the same residue differs from it by a nonnegative multiple of the legal increment \(a\). ∎

The diagram has one lane per residue, and an upward discrete ray starting at \(w_r\) when finite. Lane identity denotes congruence. Vertical order denotes the independent order relation on integers. A target \(b\) is legal exactly when its position in lane \(b\bmod a\) is at or above the first allowed position. Recover a witness by taking the predecessor word for \(w_r\) and adding \((b-w_r)/a\) copies of \(a\).

### 5.1 The minima are verifiable locally

A certificate consists of:

\[
w_0=0,
\quad\text{a legal predecessor path attaining each finite }w_r,
\quad
w_{(r+a_j)\bmod a}\le w_r+a_j.
\tag{12}
\]

The last inequalities are required for every finite \(w_r\) and every generator; an edge from a finite residue to an infinite one is forbidden. Starting with zero and applying the inequalities inductively shows that every legal sum is at least its declared threshold. The predecessor paths prove the reverse bound. This verifies the whole infinite reachability set with finite evidence.

### 5.2 Resources and compression

There are \(a\) addresses and at most \(am\) weighted edges. Because all weights are positive, a shortest path can be chosen without a repeated vertex. Hence

\[
w_r\le(a-1)\max_j a_j
\tag{13}
\]

for every finite distance. Dijkstra with a binary heap takes \(O(am\log a)\) heap work, in addition to exact integer arithmetic. This is a bound in the numeric value of \(a\), not a polynomial bound in its binary length.

For a literal plot, choose an integer range extending over the thresholds, target values and desired steps. If a unit must occupy pitch \(\delta\), charge that range times \(\delta\). For an order-only plot, sort the finite list of thresholds, targets and values \(w_r+a_j\), and give distinct values successive rows. There are at most \(a(m+1)+q+1\) such rows for \(q\) targets. Put exact numerals on them. This guarantees positive separation while preserving precisely the comparisons in (12). The infinite ray is a quantified rule, not infinitely many printed dots, and its \(+a\) label is justified by the native law.

The apparent difficulty “a target is missing” therefore has different repairs. For unrestricted integer increments, a gcd or higher-dimensional quotient suffices. For nonnegative rational increments, a cone suffices. For nonnegative integer increments, both can admit a forbidden target: \(1\) lies in the integer group and the rational nonnegative cone generated by \(2,3\), but no nonnegative integer sum of \(2,3\) equals \(1\). The missing information is an initial gap, not another conserved residue.

## 6. Continuous choices: derive the continuation structure

### 6.1 Recognize the native domain from equations

Let \(p:W\to B\) be the projection in (3). Compactness, surjectivity and dimension are decidable by real algebraic algorithms [6,7]. Local homeomorphism also has an explicit first-order test here. Require

\[
\begin{aligned}
\forall w\in W\;\exists\varepsilon,\eta>0\;\forall b'\in B:\quad
&\|b'-p(w)\|^2<\eta^2\ \Longrightarrow\\
&\exists w'\in W:\ p(w')=b',\quad
\|w'-w\|^2<\varepsilon^2/4,\\
&\hspace{10mm}\forall w''\in W:\
\bigl(p(w'')=b'\land\|w''-w\|^2\le\varepsilon^2\bigr)
\Longrightarrow w''=w'.
\end{aligned}
\tag{14}
\]

All variables are real and every relation is polynomial after squared norms are expanded. Quantifier elimination decides (14). This is a native precondition; no drawing of sheets is an input.

**Why the test is exact.** Fix its two radii. Each nearby base value has one inverse in the closed outer ball, and that inverse lies in the inner half-ball. For a convergent sequence of base values, compactness gives convergent subsequences of the chosen inverses; uniqueness forces every limit to be the chosen inverse of the limiting base value. The inverse is continuous. Its image is the open subset \(W\cap p^{-1}(B_\eta(p(w)))\cap B_\varepsilon(w)\), so projection is a local homeomorphism. Conversely, take a closed ball within an injective inverse chart and shrink the base neighborhood until its inverses lie in the half-ball; this gives (14).

A compact surjective local homeomorphism has finite fibers: a fiber is compact and discrete. Around the finitely many inverse images of one base value choose disjoint inverse charts. Shrink the base neighborhood to avoid the image of their compact complement. This produces an evenly covered neighborhood, proving that projection is a finite covering.

### 6.2 Extract the spatial meaning

Compute a semialgebraic triangulation \(h:|G|\to B\). Dimension at most one makes \(G\) a finite graph, with isolated vertices permitted. Effective triangulation and connected-set descriptions are mathematical library operations, not free primitive insights [6,7]. Their cost is charged to native normalization.

Pull back the witness relation along \(h\). For each open edge \(e:u\to v\), compute the maximal connected subsets of its inverse image. Each is a continuous branch projecting homeomorphically to that interval. Fiber points at the algebraic triangulation vertices are named by exact root-isolation data; the branch descriptions are semialgebraic formulas, not sampled curves. Compute their limits at the endpoint fibers by closure membership:

\[
z\in\overline C
\iff
\forall\rho>0\;\exists c\in C:\|z-c\|^2<\rho^2.
\tag{15}
\]

Each branch has one endpoint over \(u\) and one over \(v\). Thus the equations determine a bijection

\[
\tau_e:F_u\longrightarrow F_v.
\tag{16}
\]

The resulting drawing has a distinct port for each native witness in an endpoint fiber, and a path for each computed branch. A joined endpoint denotes identity of the native solution at the same setting. A crossing with a bridge denotes no identification. This construction discovers both the addresses and the continuation relations from the original witness equations. It does not receive a graph encoding of those witnesses as input.

### 6.3 Eliminate the tree choices; retain the global condition

On each connected graph choose a root \(r\) and a spanning tree \(T\). Tree continuation gives bijections \(P_v:F_r\to F_v\). Every non-tree edge \(e:u\to v\) yields a permutation

\[
h_e=P_v^{-1}\tau_eP_u:F_r\to F_r.
\tag{17}
\]

**Theorem 3 — Exact finite section test.**

\[
\text{A continuous section exists}
\iff
\bigcap_{e\notin T}\operatorname{Fix}(h_e)\ne\varnothing.
\tag{18}
\]

**Proof.** A section's root value determines its continuation along every tree edge. Compatibility on edge \(e\) is exactly \(\tau_eP_u(a)=P_v(a)\), or \(h_e(a)=a\). A common fixed point therefore extends to compatible branches on all edges, and any section supplies such a point. Continuity follows on each edge and at every vertex from the covering charts. ∎ The covering-space background is standard [8]; (18) is also proved directly above.

Draw separate loop panels with the same root-choice rows. A reader fixes one row and traces every required loop: every return must be to that same row. Do **not** multiply all the permutations and check only their product. Two swaps can multiply to the identity although neither admits a fixed signed choice. With \(k\) root choices, a negative certificate needs at most \(k\) selected loop tests: repeatedly choose a test excluding one still possible choice. For a positive certificate, verify all non-tree edges.

This reduction preserves the section question, not the full topology of \(W\). The full lifted graph is available when the requested task is inspection of its incidences rather than only section existence.

### 6.4 A complete direct algorithm for the polynomial matrix subclass

The executable matrix branch accepts four rational polynomials, checks on \(x^2+y^2=1\) that

\[
A(x,y)=\begin{pmatrix}a&b\\b&-a\end{pmatrix},
\qquad a^2+b^2=1,
\tag{19}
\]

and derives the witness equation

\[
(u+iv)^2=a(x,y)+ib(x,y),\qquad u^2+v^2=1.
\tag{20}
\]

Write \(z=x+iy\) and substitute \(x=(z+z^{-1})/2\), \(y=(z-z^{-1})/(2i)\). Collect the Laurent polynomial \(f(z)=a+ib\).

**Lemma.** A Laurent polynomial of unit modulus on the unit circle is \(c z^d\) with \(|c|=1\) and \(d\in\mathbb Z\).

**Proof.** Suppose its least and greatest nonzero exponents are \(p<q\). In \(f(z)\overline{f(1/\bar z)}\), the coefficient of \(z^{q-p}\) is the single nonzero product \(c_q\bar c_p\). But this product Laurent polynomial equals one on the circle, hence identically: after multiplying by a power of \(z\), a polynomial vanishing at infinitely many points is zero. Contradiction. ∎

Choose an exact unit square root \(w_0\) of \(c\). On the cut setting interval the native branches are

\[
w(\theta)=\pm R(d\theta/2)w_0.
\tag{21}
\]

The endpoint matching is identity for even \(d\) and a swap for odd \(d\). The algorithm computes \(c,d\) from the four input polynomials; neither degree nor a topological convention is an input. This direct extractor implements the entire stated polynomial subclass. The broader algorithm in §§6.1–6.3 is a paper construction using the specified real-algebraic library; the delivered code does not purport to implement general semialgebraic triangulation.

## 7. Native checks of the reader plates

### 7.1 Integer moves and the two rational readings

Let

\[
B=\begin{pmatrix}-2&1&1\\1&-2&1\\1&1&-2\end{pmatrix},
\quad t=(1,-1,0)^T.
\]

An explicit exact certificate is

\[
U=\begin{pmatrix}1&0&0\\1&-1&0\\1&1&1\end{pmatrix},
\quad
V=\begin{pmatrix}0&0&1\\0&1&1\\1&-1&1\end{pmatrix},
\quad UBV=\operatorname{diag}(1,3,0),
\quad\det U=\det V=-1.
\tag{22}
\]

The derived coordinates are \((x,x-y,x+y+z)\). Thus

\[
B\mathbb Z^3=
\{(x,y,z)\in\mathbb Z^3:x+y+z=0,\ x-y\equiv0\pmod3\}.
\tag{23}
\]

The target has \(x-y=2\), so the integer answer is **no**. The start and target occupy different slots in plate A, while every move changes \(x-y\) by \(-3,3,0\) and preserves the sum. The diagram displays the exact obstruction computed by the procedure.

The library's particular Smith execution returns the equivalent residue row \((-1,-2,0)\). The renderer uses a uniform label simplification: reduce each coefficient to a balanced representative modulo the computed modulus, then choose the overall sign with positive first nonzero coefficient. Here that gives \((-1,1,0)\), then \((1,-1,0)\). Changing coefficients by multiples of three and multiplying by \(-1\) preserves the zero-residue test. Equation (22) supplies a second directly checked certificate for the displayed coordinates; no invariant is an input to the code.

For a direct converse check of (23), let

\[
\alpha=-(2x+y)/3,\qquad\beta=-(x+2y)/3.
\]

The congruence makes both integers, and \(\alpha m_1+\beta m_2=(x,y,-x-y)\).

If rational intermediate states are allowed, the answer is **yes**:

\[
0\xrightarrow{-m_1/3}(2/3,-1/3,-1/3)
\xrightarrow{m_2/3}(1,-1,0).
\tag{24}
\]

If states must remain integer triples after every step, the answer is still **no**: each primitive move has a coordinate equal to one, so an integral rational multiple has an integer multiplier. If a single step may instead be an arbitrary rational linear combination with an integral endpoint, (24)'s combined displacement is permitted in one step and the answer is yes. These are different laws and receive different drawings.

A plain span plane locates the target correctly but cannot justify integer reachability. It suffices for rational-span membership. Adding \((1,-1,0)\) and its cyclic permutations to the integer move list generates the full integer zero-sum plane; then that new move list removes the modulo-three obstruction. The method recomputes the invariant instead of preserving a now-irrelevant graphic.

### 7.2 Signed eigenvectors

For the first family, the unit eigenvector equations give

\[
x=u^2-v^2,\qquad y=2uv.
\tag{25}
\]

Indeed the two linear equations for \(x,y\) have coefficient matrix \(\begin{pmatrix}u&v\\-v&u\end{pmatrix}\) with determinant one; inversion gives (25). On \((x,y)=(\cos\theta,\sin\theta)\), the branches are \(\pm(\cos(\theta/2),\sin(\theta/2))\). Any continuous choice on the interval has a constant sign relative to this branch, since a continuous map from an interval to \(\{+1,-1\}\) is constant. It returns with the opposite sign. Therefore the answer for the real signed vector is **no**.

For the squared family, equation (25) becomes

\[
(u^2-v^2,2uv)=(x^2-y^2,2xy).
\]

Its two choices are \((u,v)=\pm(x,y)\). The answer is **yes**, with the continuous witness \(w(x,y)=(x,y)\); direct multiplication gives \(A_2(x,y)w=w\). These are precisely the swap and identity pairings in plate B.

The drawing's global warrant is (25) and the constant-sign argument, not the number of plotted samples. Removing the pairing would leave two disconnected open-interval branches, which cannot settle descent to a circle. Replacing signed arrows by undirected eigenlines would identify \(w\) with \(-w\), deleting exactly the requested distinction. That line depiction is adequate for the different question about a continuous eigenspace: the first family's eigenline already varies continuously.

The negative result here is native, not a defect of the drawing grammar. With the extra premise that \((-1,0)\) is removed from the setting circle, an ordinary continuous real arrow field is available:

\[
w(x,y)=\left(\sqrt{(1+x)/2},\;y/\sqrt{2(1+x)}\right).
\tag{26}
\]

The denominator is then nonzero, and substitution checks the native equations. Another explicit change is to permit complex unit eigenvectors: the original full circle admits

\[
w_{\mathbb C}(x,y)=
\left((1+x+iy)/2,\;(y+i(1-x))/2\right).
\tag{27}
\]

Its Hermitian norm is one, and \(Aw_{\mathbb C}=w_{\mathbb C}\). Neither change is a graphical rescue of the original real signed-vector demand; each supplies a changed mathematical premise.

### 7.3 Whole packets

The native source asks which totals can be formed from sizes 6, 9 and 20 [4]. The algorithm derives

\[
(w_0,w_1,w_2,w_3,w_4,w_5)=(0,49,20,9,40,29).
\tag{28}
\]

The paths printed in plate C attain these values. Its 18 nonnegative slacks verify (12). The requested total 43 has residue one and lies below 49; **43 is not attainable**. The total 44 has residue two and satisfies \(44=20+4\cdot6\); **44 is attainable**.

The gcd is one, so the reversible integer relaxation admits every integer. The nonnegative rational relaxation admits every nonnegative rational. Both admit 43 and therefore cannot be used as exact portrayals of the native whole-packet law. The threshold relation supplies the missing capability. If the law is changed to allow rational packet quantities, the positive ray suffices; if subtraction is allowed with whole packets, the integer line suffices.

The shortest-path interpretation and this numerical example have a strong authored precedent in Beihoffer et al. [3]. They are credited rather than presented as a new discovery in numerical semigroup theory. Their role is to test transfer beyond the two disclosed controls and to establish what the procedure must select from the arithmetic.

### 7.4 One matrix, three interpretations

For

\[
a=(2,1),\quad b=(1,2),\quad t=(1,0),
\quad\ell(x,y)=-x+2y,
\]

we have \(\ell(a)=0\), \(\ell(b)=3\), \(\ell(t)=-1\). With integer coefficients, the residue modulo three is preserved and excludes the target. With nonnegative rational coefficients, ordinary nonnegativity of \(\ell\) is preserved and excludes the target. With unrestricted rationals,

\[
t=\tfrac23a-\tfrac13b.
\tag{29}
\]

Plate D displays these three distinct semantic choices. A slot at residue two is not an ordered point at \(-1\). No change of labels could make the same comparison valid in both laws. This example is an author-selected law-change control; it is not claimed to be independent evaluation.

### 7.5 Application selected after the handoff was fixed

The frozen handoff has SHA-256

`c3995a529610f1506932fd2d832edd9f318581a729eb4a7487968409a979e373`.

A fresh agent received only that document and an instruction to choose its own native case. It selected positive integer increments \(12,20,34\), with targets \(62,86,63\), under an A4 budget declared before its first instance-specific calculation. This was not an independently preregistered budget before candidate consideration. It derived modulo-12 addresses and

\[
w_0=0,\ w_2=74,\ w_4=40,\ w_6=54,\ w_8=20,\ w_{10}=34,
\quad w_r=\infty\text{ for odd }r.
\tag{30}
\]

The total 62 passes the gcd restriction but lies below its threshold 74. The total 86 is attained by \(20+20+34+12\). The total 63 fails the residue restriction. The independent worksheet, figure specification, local certificate and controls are delivered as `cold-audit.md`.

This is an independent **agent application**, not a human study and not evidence that every reader will find the diagram easy. The application was chosen after the rule was frozen and did not receive a quotient, threshold, graph or preferred picture. It exercises the arithmetic decision and the two-relation drawing, not the general semialgebraic extraction theorem.

## 8. Repair by the lost capability

Let \(E(M)\) denote the readings permitted by a portrayal of native case \(M\), and let \(Q(M)\) be the required output. A necessary and sufficient information condition for some decoder is

\[
E(M)=E(N)\Longrightarrow Q(M)=Q(N).
\tag{31}
\]

Necessity follows because a decoder has the same input. Sufficiency follows by assigning each attained evidence value the common required output. Sufficiency alone is not a constructive or inexpensive diagram theorem: computing that assignment may be the original mathematical problem. The constructive branches above supply the missing effective factorizations.

For witness recovery, use the full allowed output relation rather than a yes/no answer. The exact condition is that, for every attained evidence value \(e\),

\[
\bigcap_{M:E(M)=e}\operatorname{AllowedWitnesses}(M)\ne\varnothing.
\tag{31a}
\]

A constructive decoder also needs an effective selector from each intersection. Pairwise intersection is insufficient: the sets \(\{a,b\},\{b,c\},\{a,c\}\) have pairwise intersections but no common element. Evidence adequacy also does not imply access to the decisive relation within a stipulated reading cost.

| Failed or limited portrayal | Exact lost capability | Derived repair | Contrasting case |
|---|---|---|---|
| Real span alone for integer moves | Divisibility in the move lattice | Computed residue and free-coordinate tests | Rational coefficients remove divisibility |
| Group quotient for forward-only integer increments | Initial gaps in a reachable residue | Least values and ordered rays | Reversible integer moves need no thresholds |
| Nonnegative real cone for whole increments | Integral attainability | Discrete lanes plus thresholds | Nonnegative rational quantities need only the cone |
| Eigenvalues or undirected eigenlines | Signed continuation | Distinct signed ports and exact endpoint matching | Eigenvalue or eigenline questions need no sign refinement |
| Separate open-interval branches | Compatibility after a closed traversal | Gluing dictated by equal limiting native witnesses | An interval base needs no seam test |
| Metric lengths too close to resolve | Reliable order or equality reading | Exact labelled order rows, or more physical extent | A task requiring actual metric sums cannot use rank spacing alone |

The point is not to introduce the same extra device everywhere. The method keeps an old depiction when its retained observations already answer the exact query and the reading cost fits. It uses a different additional relation when the native loss is different.

### 8.1 What finite samples cannot establish

Consider unrestricted continuous circle families known only at finitely many settings. Choose an unsampled open arc. A continuous map to the unit circle can remain constant at every sampled point while making one extra full turn in that arc. Compare it with the constant map. Substitution into \(\begin{pmatrix}x&y\\y&-x\end{pmatrix}\) gives identical sampled matrices but opposite parity for the signed eigenvector question. By (31), no diagram computed only from those samples can answer both correctly.

This is an intrinsic limitation of those reader/designer data. Exact equations, a specified finite-dimensional polynomial or trigonometric family with enough unisolvent exact samples to reconstruct it, or certified continuation on every arc supplies sufficient extra information. A bound on winding number alone is not enough. The actual probe already supplies equations, so this result does not excuse leaving its global question unresolved.

### 8.2 What a planar-junction grammar cannot depict

A three-sheeted cover of a graph with two vertices and three parallel edges can have lifted incidence \(K_{3,3}\): index the lifts by \(i\in\mathbb Z/3\), and lift edge \(j\) from \(u_i\) to \(v_{i+j}\). Every base edge induces a bijection, so this is a covering.

A grammar requiring all incidences to be planar and every intersection to be a native junction cannot depict that full incidence graph. For completeness, a planar simple bipartite graph on \(V\ge3\) vertices has \(E\le2V-4\), by Euler's formula and face length at least four; \(K_{3,3}\) has six vertices and nine edges, exceeding eight. Permitting nonjunction bridges gives the construction in §9. This is a grammar limitation. It is not a proof that the section question itself needs a nonplanar picture: a smaller obstruction may settle that question.

## 9. Physical realization and the price of local checks

### 9.1 Exact numbers are not hidden in physical precision

For rational metric data, clear all denominators by a positive integer \(H\). Let \(R\) be the difference between the largest and smallest cumulative coordinates or totals used on one rail, including zero. Taking one scaled integer unit to occupy pitch \(\delta\) gives sufficient extent \(\delta H R\), plus margins and labels. If \(T\) bounds the absolute values instead, use the conservative bound \(2\delta HT\). Use separate rails where required. The value can be large. It must not be replaced by a fixed-size image whose nearly coincident endpoints are treated as an exact equality oracle.

When only order or equality of finitely many derived values is used, sorted ranks and exact numerals provide a different interpretation with positive gaps. Numeric addition is then a charged symbolic check. The method chooses this alternative only when the query and proof need the preserved relation. A metric-sum task may instead require more space or an additional arithmetic instrument.

A full cyclic display needs \(d\) distinct positions for a residue factor of order \(d\). For one comparison, two labelled quotient registers plus a checked remainder calculation may suffice, but that trades geometric cyclic inspection for exact arithmetic. It is not claimed to be the same reader capability at lower cost.

### 9.2 A construction for arbitrary finite dependency or continuation incidence

Let \(H\) be a finite graph with \(N\) vertices and \(M\) edges, permitting loops and parallel edges. It may be a lifted witness graph, or a graph connecting local checks to the exact native values used by them. Let \(\sigma\) be a pitch sufficient for an identifier, one crossing glyph and the specified resolution. Charge the separate native dictionary by its actual printed length \(L\).

Allocate \(2M\) distinct vertical columns, one per edge incidence, grouped by vertex. Draw one disjoint labelled rectangle per vertex with its incidence ports along its lower edge. All ports of that rectangle refer to the same native datum. Give each edge a private horizontal row. Route it down one incidence column, across its row, and up its other incidence column. At every unrelated transverse crossing use a nonjunction bridge.

There are no coincident vertical routes, no coincident horizontal routes, and no ambiguous junctions. Contracting each vertex rectangle and respecting the bridge through-pairings recovers exactly \(H\). A sufficient bound is

\[
W\le(2M+2N+2)\sigma,
\qquad H_{\rm page}\le(M+2)\sigma,
\tag{32}
\]

with at most \(2M^2\) crossings. Every edge route has length at most

\[
(4M+2N+4)\sigma.
\tag{33}
\]

Including a scan of ports at visited vertices, following \(t\) edges costs at most \(t(6M+2N+6)\) tile transitions, plus identifier reads. The bounds follow by summing the two vertical distances and one horizontal distance within the assigned rectangle; the number of crossings is bounded by vertical incidences times horizontal routes.

For a \(k\)-sheeted cover of a graph with \(n\) vertices and \(m\) edges, take \(N=kn\), \(M=km\). This gives a finite positive-resolution construction after the native extraction. Reduced loop panels can be smaller; no optimality is inferred from this upper bound.

### 9.3 What the local-verification guarantee means

If two local tests use one native value, the routes terminate at the same labelled vertex rectangle. The reader can verify this by tracing. Copying a label beside each test would require a separate equality audit; identical typography is not a new native axiom. Conversely, a compact formula can still yield a large incidence drawing. The construction guarantees a bound, not constant-distance access to every dependency.

This directly addresses the proposed factorization route at its valid scope. A finite factorization with known exact interfaces has a finite routed realization and a charged local checking procedure. Extracting the interfaces and their interpretations remains a separate obligation; §§3–6 discharge it for the declared native classes. The routing theorem by itself would only be a theorem about an already interpreted medium.

The delivered compact plates use direct placements, not the general worst-case router. `figures/metrics.json` records their dimensions and conservative separations of the meaningful choice/coordinate positions. A one-pixel difference or the apparent equality of arbitrarily scaled real lengths is never used to decide a native result.

## 10. Comparison on equal resources

Keep separate costs for native mathematical discovery \(D\), certificate/meaning verification \(C\), construction and physical support \(S\), legend \(L\), and reader work \(R\). For repeated uses, a tariff might be \(D+C+S+L+qR\); for a one-use figure, \(q=1\). No result requires amortizing over a large audience.

An applicable authored convention receives the same exact source data and reader allowance. If a human already knows the correct quotient, separating row, Apéry data or monodromy strip, its drawing can match the constructed one. If those data are not supplied, their derivation must be counted for both methods. A symbolic solver is permitted indexed access and exact arithmetic; it is not artificially forced to scan labels.

| Brief | Ordinary symbolic work | Strong applicable authored convention | Added cost and actual contribution of this method |
|---|---|---|---|
| Integer probe | Check a modular invariant, or compute Smith form and evaluate target | Lattice-coset or quotient chart | Derives invariant coordinates from the move matrix; adds mark construction and legend |
| Rational probe | Solve the two-coefficient equation and multiply back | Vector polygon in a native coordinate chart | Derives legal signed scaling; same mathematics plus a visible path |
| Eigenvector families | Derive half-angle branches, prove sign constancy, compare endpoints | Two-sheeted covering/monodromy strip | Derives the witness cover and matching from matrix equations; adds path tracing |
| Whole packets | Apéry distances or direct integer reasoning | Weighted residue graph, shortest-path tree or threshold table [3] | Selects and derives residue-plus-order semantics; does not improve the cited number-theoretic algorithm |
| Nonnegative rational movement | Exact conic feasibility or a Farkas row | Half-space/cone plot or dual-value rail | Derives the scalar ordering and its proof; adds placement |

For the small delivered instances, a symbolic solution can be shorter to construct and read. No end-to-end speedup is claimed. Formal readback counts also are not measured human time. The concrete gain established is that the method supplies the native-to-spatial bridge and a valid use of it, so the designer can complete the figure without inventing that bridge separately.

Mackinlay's presentation work separates expressiveness and effectiveness and composes graphical languages [9]. Penrose permits a user-defined visual specification, then solves layout constraints [10]. These are relevant authored-system comparators. The present procedure can supply interpretation data to such a system; it does not attribute automatic discovery of its native quotient or continuation relation to the layout engine.

The earlier project artifacts distinguish related scopes. `subject-to-conventions.md` discovers predicates/actions on a specified aligned-site device [11]. Q181 explicitly conditions its general bounded synthesis result on supplied bridge languages and gives particular derivations [12]. Q186 derives contextual actions for finite monoids using an incidence medium [13]. The result here changes the advance native domain and makes the selection among residues, order, thresholds and continuation part of the theorem. It does not retrospectively enlarge those earlier results.

## 11. Handoff, runnable evidence and review

The final `designer-guide.md` states the native scope, recognizers, algorithms, spatial laws, exact-label rules, complete routing recipe, failure policy and application worksheet without worked answers. A reviewer may choose any new input within that scope and withhold the useful interpretation. No example name is needed by the arithmetic or matrix derivation program. The earlier `handoff.md` is retained byte-for-byte for the cold audit and its recorded hash. Review refinements in the final guide make explicit the algebraic-label contract, the general integral-state preprocessing, and the physical routing recipe; they do not change the arithmetic branch exercised by that audit.

The native input boundary remains substantive. A finite family supplied only as sampled vectors is outside the exact continuous scope. An arbitrary informal theorem is outside the automatic parser. When the native statement is ambiguous, list the distinct mathematical readings and run the applicable construction on each, as in §7.1. These limits do not leave a claimed in-scope case unresolved.

The code and figures are complete for their declared implementation scopes:

| File | Delivered role |
|---|---|
| `derive_arithmetic.py` | Exact derivation and independent certificate checks for all arithmetic branches |
| `derive_circle.py` | Exact interpretation extraction for every polynomial matrix in (19) |
| `build_figures.py` | Reusable drawing primitives and complete construction of the delivered reader plates |
| `verify_delivery.py` | Source identity checks, formal readback of exported figure data, mutation checks and reproducible evidence run |
| `inputs/` and `certificates/` | Native-only inputs and the derived certificates |
| `Q187-reader.html` | Self-contained reader packet; native answers initially hidden |
| `designer-guide.md` | Complete final rule for a new designer, without worked answers |
| `handoff.md`, `cold-audit.md` | Frozen earlier rule and its later independent agent application |

The executable gallery compositor is not claimed to implement every semialgebraic algorithm or every possible fit policy. The general mathematical construction is specified in §§6 and 9 and can be executed with the stated exact library, including by hand on a tractable case. No unimplemented placeholder is presented as working code.

The verification run and its exact counts are recorded in `verification.json`; the README gives the commands. It passed 3,417 deterministic arithmetic checks, exact checks for all 19 polynomial-circle degrees from −9 through 9, a nontrivial constant phase, rejection of an invalid matrix family, and certificate checks for all 18 delivered native fixtures. These counts describe checks, not 3,417 independently selected research cases. Eight formal figure readings agree with the native certificates. The independent application's complete verification program also passes, including its separate dynamic-programming comparison through 108.

The geometry data used by the formal reader do not include native verdicts. Their returned classifications are checked against independent native identities and the arithmetic certificates. Changing the first endpoint pairing changes the read result; changing a threshold without its attainment certificate is rejected. This checks the declared reader program, not human perception. The five reader figures and their initially hidden answer panels are checked for inclusion, and the four main raster dimensions satisfy the stated canvas allowance. The independent A4 figure was also rasterized and visually inspected after submission; this is a rendering inspection, not a human comprehension experiment.

`case-costs.json` records each implemented case's derivation counters, structural size bounds and exact numeric-label lengths. For example, the packet instance scans 18 residue edges, settles six residues and produces 18 local inequalities; its formal reader checks six threshold attainments, those 18 inequalities and two target comparisons. The rational triple derivation records 60 field operations, then the reader follows two vector steps. The three-law cone instance enumerates four supports and uses five Gaussian calls plus one generated Fourier–Motzkin pair; the final obstruction needs three order comparisons after its certificate is established. Smith elementary-operation counts are explicitly uninstrumented, rather than estimated from the number of library calls. The numeric-label ledger does not purport to count all prose or SVG bytes.

### Disposition of the request

| Obligation | Resolution |
|---|---|
| Start with a native brief, including no proposed picture | Explicit native input classes and normalization algorithms, §§1–6 |
| Discover what deserves a mark and what spatial relations mean | Residual tests, dictionaries and omission rules, §§2–6 |
| Give a constructive guarantee before the medium is chosen | Native recognizers and Theorem 1 |
| Make a real choice between interpretations | Same-matrix coefficient-law control; threshold branch; continuous-choice branch |
| Let local acts warrant a whole reason, with distance charged | Exact certificates, section theorem and positive-resolution routing, §§5–6, 9 |
| Derive repair from lost capability and give contrasts | Equation (31), repair table and law-change cases, §8 |
| Solve the disclosed probes without a preferred picture | Native derivations and all rational readings, §7.1–7.2 |
| Transfer beyond those probes | Public whole-packet brief and post-freeze independent application, §7.3–7.5 |
| Put a figure in the reader's hands before the answer | Opening plates and answer-hidden reader HTML |
| Compare construction, invention and use fairly | Cost ledger and strongest applicable conventions, §10 |
| Distinguish grammar limits from intrinsic evidence limits | Nonplanar incidence versus indistinguishable sampled families, §8 |
| State the strongest established scope | Total derivation on the declared union, computable fit bounds, no universal or empirical claim |

No universal representation theorem is being claimed on the strength of these families. The submitted general claim is the constructive theorem on the advance domain, which permits new inputs and genuinely different derived spatial meanings. The theorem's cases, repairs, physical assumptions and implementation limits are settled above rather than delegated to a future designer.

## References

1. William Stein, *Algebraic Number Theory, a Computational Approach*, finitely generated abelian groups and Smith normal form: <https://www.wstein.org/books/ant/ant/node10.html>. Also the official algorithm specification: <https://flintlib.org/doc/algorithms/linear-algebra/hermite-smith.html>. Smith identities used here are checked by the delivered code.
2. Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, §5.8.3, theorems of alternatives: <https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf>. Section 4 above provides the particular separation argument used here.
3. Dale Beihoffer, Jemimah Hendry, Albert Nijenhuis and Stan Wagon, *Faster Algorithms for Frobenius Numbers*, Electronic Journal of Combinatorics 12 (2005), R27, §2: <https://www.cis.upenn.edu/~cis5110/Frobenius-numbers-Nijenhuis-Wagon.pdf>.
4. Scott Chapman and Christopher O'Neill, *Factoring in the Chicken McNugget monoid*: <https://arxiv.org/abs/1709.01606>. This is the native source for plate C's packet sizes and attainability question; targets 43 and 44 are selected here for comparison.
5. GAP NumericalSgps manual, introduction and Apéry membership: <https://docs.gap-system.org/pkg/numericalsgps/doc/chap1_mj.html>.
6. Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey*, especially effective quantifier elimination and §3.5 on triangulation: <https://www.math.purdue.edu/~sbasu/raag_survey2011.pdf>.
7. Saugata Basu, Richard Pollack and Marie-Françoise Roy, *Computing the First Betti Number and Describing the Connected Components of Semi-algebraic Sets*: <https://arxiv.org/abs/math/0603248>.
8. Allen Hatcher, *Algebraic Topology*, §1.3, covering spaces and lifting: <https://pi.math.cornell.edu/~hatcher/AT/AT.pdf>.
9. Jock Mackinlay, *Automating the Design of Graphical Presentations of Relational Information* (1986): <https://doi.org/10.1145/22949.22950>.
10. Katherine Ye et al., *Penrose: from mathematical notation to beautiful diagrams* (SIGGRAPH 2020), authors' page and paper: <https://penrose.cs.cmu.edu/siggraph20>.
11. Project reference supplied in the request, *From a mathematical subject to a graphical convention*: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/docs/toolkit/subject-to-conventions.md>.
12. Project reference supplied in the request, *Q181 — Derive the contacts that perform the reasoning*: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/docs/research/responses/pending/Q181-complete.zip>.
13. Project reference supplied in the request, *Q186 — Deriving a drawing convention from failed native distinctions*: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/docs/research/responses/pending/Q186-evidence.zip>.
