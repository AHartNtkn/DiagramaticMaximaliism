# Q191-request-03 — Discovery, reusable geometry, and exact limits

## 1. Decision and delivered result

The request is resolved by a constructive discovery method, a recorded second-designer trial, two working geometric apparatuses, exact native readback, and a precise boundary on general discovery. The three completion claims have different scopes:

| Claim | Result | Warrant |
|---|---|---|
| The delivered apparatus supports its promised later work | Complete: every finite command history, composition, transformation comparison, application to later native arguments, and construction or obstruction for every target in the stated syntax | The all-degree signed-column theorem, exact source bridges, explicit integer-lattice construction, and independent native audits |
| Discovery is complete within a declared structural/resource class | Complete for polynomial-observable linear lifts with linear native-coordinate readback and a fixed feature budget R; also constructive under the checked translation/shear hypotheses | A terminating least-invariant-span algorithm with positive and negative certificates; a coefficient/rank/gcd procedure that recovers the shear chart rather than receiving it |
| Discovery is complete across arbitrary compact descriptions and resources | **Not complete across the original remit.** No total discovery/fit method can handle all of its finite-state resource contracts: impossibility holds even when every native query terminates and every source individually has a finite model. Conditional proofs and growing execution remain available | The total-query halting reduction in Section 8; explicit growing alternatives and the effective-protocol equivalence |

Every concrete failure used here has a proved interpretation and an implemented attainable alternative. The distinction between operational coverage and discovery completeness is maintained throughout. Extending one source grammar to unbounded parameters is not used as evidence of universal discovery.

The principal deliverables are `Q191-request-03-models.html`, the source-free Python reader, the complete discovery log, the original native laws, exact symbolic verifiers, and the runnable comparison solvers. The HTML is a reusable apparatus: the user supplies histories, native inputs and target polynomials after opening it. Its marks show paths, signed strips, normalized columns, calibration rows, divisibility obstructions and native boundary histories. It does not contain the later operator's questions or answers.

The earlier cyclic-tile compiler is retained as an operational control. The new discovery evidence comes from raw register maps, operators on a different native state set, and an actual change of the geometric measurements after a new law is supplied.

## 2. The method: propose distinctions, test them, prove a bridge

### 2.1 Start from capabilities and contexts

First specify native inputs, legal operations, requested observations and acceptable evidence. For a native state s, a later context c is a finite legal continuation followed by a requested observation. An identification of s and t is permitted only if every admitted context has the same legality and observable result from both. Transformation histories can be identified only when their actions agree on every admitted native argument.

This is a criterion for choosing a quotient, not an algorithm for deciding all such equivalences. It says exactly what a discarded distinction must not affect. A native counterexample consists of two identified cases and a continuation or argument that distinguishes them.

A proposed map from native cases to geometric marks must establish:

1. Effective query injection, including any coordinate recovery or normalization.
2. Factorization of the promised observations and legality through the marks.
3. Correct transport of every native operation to an available geometric act.
4. Lifting of every allowed geometric act from **each** native state related to its starting marks. Existential edges from unrelated states cannot be spliced into a false native history.
5. Effective native readback, including the actual history or obstruction.
6. Coverage of every promised native construction, not merely successful examples.

For a static constraint presentation without a supplied operation, the designer must first propose a partial-construction scheme. A partial assignment or partial proof has a residual set of valid completions. An interface identification is licensed only when the admitted future assemblies preserve these residual constraints and their evidence. Choosing that scheme and proving its coverage are design work. This answer does not assume that a useful cut, generator, quotient or coordinate system is supplied for arbitrary mathematics.

The practical loop is: record an inexpensive candidate; calculate commutators, observable closure, invariants, residual constraints or finite differences; exhibit an actual native distinguishing example when the candidate fails; refine the retained measurements or change the arrangement; prove the resulting bridge. A finite diagnostic identifies a failure. Universal identities or an induction prove acceptance.

### 2.2 A complete mechanical discovery subroutine

Suppose a semantic adapter has established that the native commands are exact integer-polynomial maps

\[
g_1,\ldots,g_s:\mathbb Z^d\longrightarrow\mathbb Z^d.
\]

The domain here is the full integer lattice. Claimed polynomial inverse commands are checked in both orders. A constrained domain would require its own equality criterion; coefficient rank on all polynomials must not be silently used modulo unstated relations.

Fix R, counting the constant feature 1. The target class consists of polynomial feature maps \(\Phi=(p_1,\ldots,p_r)\), \(r\le R\), for which 1 and all original coordinates are rational linear combinations of the features, and every native action satisfies

\[
\Phi(g_i(x))=A_i\Phi(x)
\]

for a rational matrix \(A_i\). Nonpolynomial features, nonlinear feature updates, nonlinear native readback and larger feature families are outside this decision problem.

Start

\[
W_0=\operatorname{span}_{\mathbb Q}\{1,x_1,\ldots,x_d\},\qquad
W_{k+1}=W_k+\sum_i g_i^*W_k,
\quad g_i^*p=p\circ g_i.
\]

Retain each newly independent **whole pulled-back polynomial**. A polynomial such as \((2u-v)^2\) does not license adjoining \(u^2,uv,v^2\) as three independent required features. Exact coefficient elimination tests membership and computes the matrices.

If a round adds no feature, return the closed space, exact action matrices and original-coordinate decoder. If its dimension exceeds R, return R+1 explicitly derived independent pullbacks and a nonzero coefficient minor. If R is smaller than d+1, the initial coordinate features already give the obstruction.

**Termination and completeness.** Every nonfinal round increases dimension. For \(R\ge d+1\), at most R−d rounds are needed, including the final stable or overflowing round. Every admissible feature space V contains \(W_0\). Invariance gives \(W_k\subseteq V\) by induction. Thus a stable result is the least admissible invariant space, and an overflowing result excludes every feature space of dimension at most R in the declared class. This is a complete discovery test across the entire stated polynomial-map input class, not a test of a guessed basis.

The positive certificate checks all basis-pullback identities and the native decoder coefficientwise. The negative certificate checks feature provenance and the nonzero determinant. Each stored feature is 1 or an original coordinate pulled back along a finite native word. `feature_closure.py` implements discovery and a separate certificate checker.

The legitimate feature states are exactly \(\Phi(\mathbb Z^d)\), which need not equal all rational tuples. Nonetheless, independent polynomial features imply that their evaluation vectors span \(\mathbb Q^r\): an annihilating nonzero rational row would be a nonzero polynomial vanishing on the full integer lattice. Consequently two induced matrices agree on all native states exactly when they agree as matrices. The decoder then gives equality of native transformations.

This output covers supplied-word execution and transformation equality. It does not by itself decide arbitrary orbit membership, construct a word for an arbitrary matrix, or enumerate witnesses. The column geometry below supplies its own complete construction theorem.

This use of invariant observable spaces is related to the operator-theoretic approach described by Brunton et al.; the exact bounded-closure decision, its certificate contract and its proof are given above, rather than inferred from that paper. [Brunton et al., 2016](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0150171).

### 2.3 A recoverable opportunity, without supplied coordinates

The following conditional bridge is directly recognizable from two-register polynomial laws and their designated inverse pairs:

- A minus the identity is a nonzero constant vector t.
- All coefficient vectors of B minus the identity span one rational direction. Integer gcd arithmetic gives a primitive integral direction d.
- The matrix P=[t d] has determinant ±1.
- Exact substitution in the recovered coordinates \((\xi,y)=P^{-1}(u,v)\) gives A:(ξ,y)↦(ξ+1,y) and B:(ξ,y)↦(ξ,y+f(ξ)), for a nonzero integer polynomial f.

Coefficient comparison, rank, gcd, one determinant and exact substitution either establish these conditions or reject this bridge. They do not receive P, f, an area scale or a renderer as input. `design_recognizer.py`, written during the trial, implements the recovery. Choosing which offered command to investigate as a translation was an explicit designer judgment. Other pairs can be tested by the same finite checks; rejection of a pair is not a proof that no other geometry works.

Once the identities hold, a vertical command performed at horizontal count k adds f(ξ+k). Expanding this polynomial in k determines which column measurements matter. A linear f needs signed area; a quadratic f needs the next column moment. The all-degree construction in Section 5 proves the needed units, assembly law, integer constraints and native histories. Several exact models remain possible. The area choice is warranted by the commutator and its rectangle witness; it is not claimed to be the unique geometry implied by the laws.

## 3. What was actually supplied, withheld and discovered

### 3.1 Prospective protocol and separation

`DISCOVERY_PROTOCOL.md` was frozen at **2026-12-05 20:36:06 UTC**, SHA-256
`8b97c1787b27c609148cbf17a33acc628e5925f6991618692402cac6950742d6`.
The new source was authored afterward, at **20:40:11 UTC**. The second designer recorded its first candidate at **20:41:44 UTC**, before diagnostic computation. Its primary interpretation was frozen at **20:51:21 UTC**; the alternate presentation was then released. The transfer was frozen at **20:57:27 UTC**; the changed raw law was released afterward. The receipts and hash-chained log give the subsequent freezes and operator selection order.

The frozen domain admitted exact polynomial register laws, matrices, recurrences and operators on integer polynomials. It did not promise commutation, nilpotence, a boundary cut, a spatial dimension or a selected graphical family. The requested later capabilities were all finite histories, composition, transformation equality, application to later native arguments, and target-transformation construction or obstruction. Shortest-history and all-history enumeration were excluded in advance.

The designer was allowed general arithmetic, polynomial normalization and substitution, Gaussian elimination, gcd/Bezout arithmetic, finite counterexample search and ordinary mathematics. The display primitives were points, labelled oriented segments, integer grids, signed marks, translated copies and polygons. Standard area and moment formulas were allowed mathematical knowledge; their native interpretation, necessary number, units and assembly rule were not supplied. SymPy supplied exact algebra, not a subject-specific model recognizer or renderer. The feature budget R=6 was recorded before the diagnostic closure computation.

The source author deliberately constructed a tractable example and knew its hidden derivation. The author-side discussion had considered polynomial substitutions, noncommutation, area and higher moments. The precise matrix, coefficients, raw laws and later questions were selected only after the protocol freeze. This is a **guided recovery trial**, not random sampling, an unguided invention claim or evidence about novice human performance. Before primary recovery the second designer had the original Q191/v2 critique, the frozen protocol, the released source and a format clarification about simultaneous polynomial assignment. It did not receive the hidden coordinate matrix or successful source-specific interpretation.

After the designer independently recovered the primary chart, but before alternate-presentation transfer, root supplied the reader's convention `x_reader = -x_designer` and the complementary-strip relation `M_k=b*binomial(a,k)-nu_(k-1)`. This was additional mathematical guidance, and the transfer is not counted as blind rediscovery. The designer still proved the graph action, faithfulness, state-set distinction and changed-law obstruction. The full disclosure appears in the frozen designer notes.

The **prospectively frozen** algorithm was the whole-polynomial closure test and the capability-first discovery protocol. The translation/shear recognizer, its specific applicability theorem and the successful area interpretation were developed during primary design. They were then frozen before the changed source. Their later success is evidence of transfer of that newly derived method, not a claim that the successful geometry had been preregistered or that every compact source satisfies its hypotheses.

Separate agents used one filesystem. Access restrictions were procedural, not cryptographic. The original source-choice record, private author derivation, successive releases, immutable log snapshots and final audit are all included. The concrete question answers were selected only after the delivered apparatus was frozen.

### 3.2 First native presentation

The source describes all integer pairs (u,v), with simultaneous commands

\[
\begin{aligned}
A(u,v)&=(u-2,v-3),\\
a(u,v)&=(u+2,v+3),\\
B(u,v)&=(-44u+27v+6,\ -75u+46v+10),\\
b(u,v)&=(46u-27v-6,\ 75u-44v-10).
\end{aligned}
\]

It supplies the pairs (A,a) and (B,b) as inverse claims. The designer verifies them. No diagram, group presentation, coordinate basis, area measure, target or native witness accompanies these formulas. `sources/primary.json` is 2,165 bytes and has 20 polynomial term records. Its SHA-256 is
`fd80e3725233831ef621eb4b8a342caed97d906899f140aa92a04ce4e3384bcb`.

Command words execute left to right: AB means first A, then B, hence B∘A in ordinary function-composition notation. Lowercase `a` and `b` in command words name inverse commands; italic a,b in subsequent formulas denote signed endpoint counts.

The first proposed geometry retained only net A and B counts. It would identify AB and BA. Native substitution at (0,0) gives

\[
AB(0,0)=(13,22),\qquad BA(0,0)=(4,7).
\]

The difference is the constant vector (9,15) on every input. The actual commutator ABab translates by that vector and commutes with all four commands. This rejects the count-only quotient and supplies a concrete unit-square native effect.

The designer recovers the primitive direction d=(3,5) and the translation t=(−2,−3). Their determinant is −1. Therefore

\[
\xi=-5u+3v,\qquad y=-3u+2v,
\]

is an integer bijection, with inverse (u,v)=(−2ξ+3y,−3ξ+5y). Exact substitution yields

\[
A:(\xi,y)\mapsto(\xi+1,y),\qquad
B:(\xi,y)\mapsto(\xi,y+3\xi+2).
\]

For a command path let a,b be its endpoint and let
\(R=\sum k\,\Delta v\), summing each signed vertical step at its horizontal count k. Induction gives the complete native map

\[
(\xi,y)\mapsto(\xi+a,\ y+3b\xi+2b+3R).
\]

The path gluing law is

\[
(a,b,R)(a',b',R')=(a+a',b+b',R+R'+ab').
\]

A translated unit square changes R by one and changes native y by three. This establishes the physical part, its native unit, and the arrangement rule. The proof and native counterexample are recorded before the alternate source is read.

### 3.3 A genuinely different native state space

The second source has native states **all integer-coefficient polynomials**, of no fixed degree, and commands

\[
A f(X)=f(X+1),\qquad B f(X)=f(X)-3X+2,
\]

with their explicit inverses. This source is not a two-register polynomial map.

The designer derives a relation through graph point sets. Put X=−ξ and Y=y. The plane action corresponding to the history above is

\[
(X,Y)\mapsto(X-a,\ Y+q(X-a)),
\quad q(X)=-3bX+2b+3R-3ab.
\]

It sends the graph of f to the graph of \(f(X+a)+q(X)\). The map respects chronological composition. Equality of the function operators can be checked on 0 and X: the first determines q and the second determines a. Hence the generated operator groups are faithfully identified and histories transfer letter for letter.

The native state sets are **not** equivariantly identified. A fixes every constant polynomial, whereas A fixes no register pair. A polynomial denotes its entire graph, not one graph point. Application to a later polynomial uses its finite coefficient list, or a known degree bound plus enough exact samples and interpolation; the input and interpolation work are charged. The implemented reader uses coefficient translation and addition after the geometric q has been read. `design/operator_transfer.py` checks the symbolic induction and all eight raw-coordinate graph identities.

### 3.4 Changed law: an actual replacement of the geometry

The changed source preserves A and a, and replaces the other raw laws by

\[
\begin{aligned}
B(u,v)=(&75u^2-90uv-44u+27v^2+27v+6,\\
        &125u^2-150uv-75u+45v^2+46v+10),\\
b(u,v)=(&-75u^2+90uv+46u-27v^2-27v-6,\\
        &-125u^2+150uv+75u-45v^2-44v-10).
\end{aligned}
\]

The 3,232-byte source has 32 term records. Its SHA-256 is
`62a8a9808c0cb3eb482995e8dda2e9248d987e3ad7435ec6d2538ce077c07706`.
The unchanged recognizer recovers the same integer chart and

\[
B:(\xi,y)\mapsto(\xi,y+\xi^2+3\xi+2).
\]

The designer records reuse of endpoint and area as a candidate **before** reading the new source. That candidate fails:

| History | Endpoint | R | T=Σk²Δv | Native result at (0,0) |
|---|---|---:|---:|---|
| ABab | (0,0) | 1 | 1 | (12,20) |
| AABaba | (0,0) | 1 | 3 | (18,30) |
| BAbbABaa | (0,0) | 0 | 2 | (6,10) |

The last history translates **every** register pair by (6,10), although its endpoint and area vanish. The extra distinction is forced by native behavior, not by a preference for a more elaborate picture.

For every history the changed native action is

\[
(\xi,y)\mapsto
(\xi+a,\ y+b\xi^2+(3b+2R)\xi+2b+3R+T).
\]

The attainable integer measurements obey T≡R modulo 2, since k²≡k modulo 2 for every integer k. Conversely, vertical rail weights at columns 0,1,2 reconstruct any tuple satisfying that constraint:

\[
n_2=(T-R)/2,\quad n_1=2R-T,\quad n_0=b-n_1-n_2.
\]

Tracing those vertical runs with intervening horizontal segments gives an actual history. Therefore a target map in the recovered chart,
\((\xi,y)\mapsto(\xi+a,y+\alpha\xi^2+\beta\xi+\gamma)\), is generated exactly when β−α and γ are even. A rational solution without integral rail heights is not enough. The changed-law proof establishes all-history semantics, the assembly and inverse laws, this exact lattice, and native construction.

The second designer supplied consequential mathematical judgment: trying the count quotient; testing commutators; investigating a primitive displacement direction; interpreting the recovered shear by signed paths; relating the unlike state spaces by graphs; and adding the higher moment after a native failure. The practical recovery and all algebra costs are recorded. The new recognizer, proofs and constructor were written during discovery and count as work, rather than pre-existing subject-specific infrastructure.

## 4. What the delivered geometric marks mean

The display uses the designer's command plane with two reversible changes of notation. Set x=−ξ, so

\[
C=\begin{pmatrix}2&3\\3&5\end{pmatrix},\quad
(u,v)=C(x,y),\quad
C^{-1}=\begin{pmatrix}5&-3\\-3&2\end{pmatrix}.
\]

Then A sends x to x−1, while its command-plane edge still points right because that axis counts A commands. The primary calibration is p(X)=−3X+2 and the changed calibration is p(X)=X²−3X+2. The generator verifies the raw laws coefficientwise, including the delivered inverse chart.

Retain the endpoint (a,b). Each rightward horizontal crossing of column j at height h adds h signed cells to c_j; a leftward crossing subtracts h. Negative heights and self-intersections are allowed. Define

\[
\nu_k=\sum_jc_j{j\choose k},\qquad 0\le k<D=\deg p.
\]

The binomial coefficients use their integer-valued extension to negative j. The first measure S=ν₀ is signed strip area. In degree two, J=S+2ν₁ is twice the horizontal first moment of these signed strips. The designer's measures satisfy

\[
R=ab-S,\qquad T=a^2b-S-2\nu_1.
\]

Thus changing from R,T to S,ν₁ is an exact integer coordinate change on the attainable measurements. In the displayed convention the moment tuple ranges freely over integers; the parity constraint in R,T is built into \(T=a^2b-S-2\nu_1\).

The figure and HTML show the signed cells, not only a tuple name. A long run is displayed as a strip with an exact signed height. Its geometric measurement is calculated explicitly; large labels require more bits. Pixel dimensions are schematic and never supply arithmetic precision.

The model ships with a fixed rule for every integer column, not a table of native states or later outcomes. The Python and JavaScript readers process only command segments, moment weights, printed calibration polynomials, exact arithmetic and the certified chart. Neither imports the native evaluator or prepared solver. Target injection and calibration-row elimination are visible, substantive computations and are counted as such.

## 5. Complete conditional theorem for the working geometry

The theorem applies to every nonzero p∈Z[X] of any finite degree D, with native commands
\(Af(X)=f(X+1)\) and \(Bf(X)=f(X)+p(X)\), their inverses, and the proved equivalent register action. Histories execute left to right.

### 5.1 Exact readback for every finite history

Every history acts as

\[
F_{a,q}(f)(X)=f(X+a)+q(X).
\]

Appending A shifts q to q(X+1); appending B adds p. The signed-column reading is

\[
q(X)=b\,p(X)+\sum_jc_j
\left[p(X+a-j)-p(X+a-j-1)\right]. \tag{1}
\]

This identity follows by induction on the four local actions. B and b change b by ±1 and add ±p. A changes a to a+1 and adds b to c_a. The extra term b[p(X+1)−p(X)] combines with bp(X) to give bp(X+1), while all previous column scales shift by one. The inverse horizontal step subtracts b at column a−1 and gives the reverse identity. No simplicity, orientation or sign restriction on a path is used.

The bracket in (1) is a polynomial in j of degree at most D−1. Therefore its sum depends only on ν₀,…,ν_(D−1). To state the native units explicitly, write τr(X)=r(X+1), Δ=τ−I and \(g_k=\Delta^kp\). Newton expansion in j gives

\[
q=bp+\sum_{k=0}^{D-1}\nu_kH_{a,k},\qquad
H_{a,k}=(-1)^k\tau^{a-k-1}\Delta^{k+1}p. \tag{2}
\]

Thus the native unit of each geometric measure is derived from successive finite differences of the actual law.

### 5.2 Why the measurements are complete and integral

The reachable translation lattice is exactly

\[
\mathcal L_p=\sum_{n\in\mathbb Z}\mathbb Z\,\tau^np
=\bigoplus_{k=0}^D\mathbb Z\,\Delta^kp. \tag{3}
\]

For every signed integer n,
\(\tau^np=\sum_{k=0}^D{n\choose k}\Delta^kp\).
This follows from the finite binomial expansion of (I+Δ)^n on the nilpotent difference chain; Δ^(D+1)p=0. Conversely, each difference is an integer combination of translates. The degrees D,D−1,…,0 of the nonzero differences are distinct, so the expansion is unique. The leading coefficient of Δ^kp is the leading coefficient of p times D!/(D−k)!.

For a fixed a, \(p,H_{a,0},\ldots,H_{a,D-1}\) is another integer basis of this lattice. Relative to the difference basis, its integer transition matrix is triangular with diagonal entries ±1. Equations (2) and (3) prove that (a,b,ν₀,…,ν_(D−1)) is in bijection with the generated native transformations.

Function-operator faithfulness also follows directly by testing the zero polynomial and X. Register-map faithfulness follows from the first displacement and equality of the second polynomial on all integer inputs. These assertions concern native transformations, not a bijection between function states, register states and feature tuples.

### 5.3 Geometry constructs every admitted target

There is a unique integer height list h₀,…,h_(D−1) in columns 0,…,D−1 with the prescribed moments:

\[
\nu_k=\sum_{j=0}^{D-1}{j\choose k}h_j,
\qquad h_k=\nu_k-\sum_{j>k}{j\choose k}h_j. \tag{4}
\]

The triangular binomial matrix has diagonal one. The contour

`A^j ; B^h_j ; A ; B^(−h_j) ; A^(−j−1)`

returns to the origin and adds exactly h_j signed cells to column j. Concatenate these contours and then `A^a ; B^b`. Every integer tuple is therefore realized by a legal native history.

Given a later target F_(a,q), reject a nonzero coefficient above degree D. Otherwise balance the coefficient marks of q against the D+1 printed scales

\[
p(X),\quad K_{a,j}(X)=p(X+a-j)-p(X+a-j-1),\quad 0\le j<D.
\]

They are a rational basis and, by the preceding integer changes of basis, an integer basis of \(\mathcal L_p\). Exact row operations give the unique rational readings (b,h₀,…,h_(D−1)). All integral readings yield the contour construction. A fractional reading proves impossibility: clear the denominators of that inverse-matrix row to obtain an integer row r and modulus m with rM=m e_iᵀ. Every generated target obeys rq≡0 mod m. The requested nonzero residue is a checkable native obstruction.

This is not a test of a stored list of target answers. The operator balances an arbitrary requested polynomial against the fixed native units of reusable geometric parts, then obtains the history by reading their boundaries.

An arbitrary integer-polynomial **register map** is also an admissible target syntax. `query_adapter.py` conjugates it by C⁻¹ and C. Its first displacement must be the constant −a; its second must be independent of y. A violating nonzero coefficient is an obstruction. Otherwise its second displacement r(x) gives q(X)=r(X+a), and the same integer balance decides and constructs the target. A global-transformation obstruction is not asserted to prohibit reaching a particular value from one special initial state; these are different questions.

### 5.4 Assembly, comparison and use on later inputs

Translate path Q to the endpoint of P, then concatenate. Endpoints add and

\[
\nu_k(PQ)=\nu_k(P)+
\sum_{i=0}^k{a_P\choose k-i}\nu_i(Q)+
b_P\left[{a_P+a_Q\choose k+1}-{a_P\choose k+1}\right]. \tag{5}
\]

Vandermonde's identity gives the translated weights; Pascal telescoping gives the baseline strip. Both hold for signed integer positions. Two paths have the same native transformation exactly when their endpoints and retained measures agree. Reversing oriented edges gives an inverse. All geometric command moves lift from every native input because the source inverses were verified globally.

A later register input z is decoded by

\[
(x,y)=C^{-1}z,\qquad z'=C\bigl(x-a,\ y+q(x-a)\bigr). \tag{6}
\]

A later polynomial f is decoded as f(X+a)+q(X). Its degree can exceed D: D controls the command law and apparatus, not the degree of the later polynomial argument.

For the concrete laws, (1) simplifies to

\[
\begin{array}{ll}
p=-3X+2:&q=-3bX+2b-3S,\\[2mm]
p=X^2-3X+2:&q=bX^2+(-3b+2S)X+2b+(2a-4)S-2\nu_1.
\end{array} \tag{7}
\]

The changed target q=c₀+c₁X+c₂X² is possible exactly when c₀ is even and c₁≡c₂ modulo 2, for any integer a. This follows either from (7) with integral b,S,ν₁ or from the integer basis p,2X−2,2. The primary target has c₁=−3b and c₀=2b−3S with integer b,S.

### 5.5 Precise scope and size

The complete range is: every nonzero integer p of finite degree; all signed finite histories and their compositions; all integer native register inputs; all finite-degree integer polynomial inputs; and every target map in the disclosed polynomial syntax. The delivered primary and changed apparatuses fix their particular p and chart before use. The general theorem does not convert extra calibration degrees into extra independent discovery trials.

For D=0 and p≠0, no moment is needed: q=bp, and constant-target membership is divisibility by p. The implementation rejects p=0; that case has the simpler one-count quotient because B is the identity. A proposed nonintegral or nonunimodular chart is rejected by this constructor; it would require its actual image lattice and corresponding target constraints to be treated separately.

There are D+2 retained integer counters and D normalized columns. For literal history length L, |a|,|b|≤L, \(\sum_j|c_j|\le L^2\), and

\[
|\nu_k|\le L^2{L+k\choose k}.
\]

Thus retained label storage is bounded by the sum of the bit lengths of these integers, not a constant independent of L. Explicitly filling unit squares can require O(L²) cells; labelled strips reduce repetition by using exact integers. Storing the complete path or every intermediate trace has its own cost.

The supplied direct-binomial **moment updates** use O(K(D+1)²) integer arithmetic operations on K labelled runs; the +1 accounts for constant laws and endpoint work. Column normalization and gluing use at most O((D+1)³) integer operations; normalization of the input run list also depends on K. These are component costs: `read_history` also computes a final calibration and native readback, even for K=0.

Calibration generation evaluates O((D+1)³) coefficient summands. Each summand can invoke a binomial coefficient and an integer power, in addition to multiplication/addition. Those library operations and their intermediate bit lengths are not constant-cost arithmetic primitives. After calibration, target row elimination uses O((D+1)³) rational arithmetic operations. Thus the complete reader cost is the strip-update cost **plus** calibration, exact arithmetic and readback. Polynomial-input translation similarly uses O((E+1)²) coefficient summands, with binomial/power costs additional. Chart substitution for an arbitrary raw target depends on its degree, term count and coefficient bits.

The geometric summary needs D+2 integer values, while the trace-returning implementation stores O(K(D+1)) intermediate integer records and O((D+1)²) calibration coefficients. Recording every target-elimination row uses O((D+1)³) rational records. Assign the zero polynomial input the degree bound E=0. The compact O(KD²) estimate in the frozen trial guide describes strip updates for its two nonconstant laws; this full accounting adds final calibration/readback, trace storage and the degree-zero case. `RESOURCE_ACCOUNTING.md` states the corrected complete-call contract explicitly.

The rectangle witness has literal length at most

\[
|a|+|b|+2\sum_{j=0}^{D-1}|h_j|+D(D+1).
\]

The exact shorter length after adjacent-run cancellation is reported. Binary run labels do not make native emission of that many unit commands free. The model does not promise shortest histories or all equivalent histories.

There is a corresponding measurement lower bound. Among **rational linear additive summaries of signed columns**, fewer than D independent measures cannot preserve every native effect at fixed endpoint. Restrict to columns 0,…,D−1. A measurement matrix with fewer than D rows has a nonzero rational kernel vector, which can be scaled to an integer height vector. Its signed rectangles give the same recorded measures but a nonzero native polynomial because the D column response scales are independent. This lower bound does not apply to arbitrary nonlinear encodings or an exact real number used to encode an unbounded tuple.

## 6. Discovery costs and comparison with nongeometric work

The second designer's recorded recognition work is:

| Charged operation | Primary law | Changed law |
|---|---:|---:|
| Source term records | 20 | 32 |
| Maximum source coefficient bits | 7 | 8 |
| Polynomial normalizations | 49 | 69 |
| Scalar simultaneous substitutions | 40 | 60 |
| Feature pullbacks / exact rank tests | 12 / 12 | 28 / 28 |
| Exact span solves | 12 | 16 |
| Recovered feature dimension, R=6 | 3 | 4 |
| Integer gcd reductions | 1 | 1 |
| Direction determinants | 3 | 6 |
| Chart determinant / inversion | 1 / 1 | 1 / 1 |

These are instrumented operations in `design/primary-recognition.json` and `design/changed-recognition.json`, not hardware-independent bit-time claims. Counterexample calculations, the new recognizer, mathematical interpretation, proof writing, transfer proof and changed-law proof are additional work. Source expansion and coefficient growth are charged. The changed-source recognizer is byte-identical to the version frozen after primary discovery.

The following three comparisons are implemented separately:

| Route | Supplied knowledge | Work and result |
|---|---|---|
| Direct compact-law route | Raw simultaneous register polynomials and verified inverse names | `prepared_solver.py native` composes the native maps, using binary powering for signed runs. It directly obtains native polynomial outputs and applications. It is a baseline for supplied-word work; it does not claim a general target factorization procedure. |
| Strong prepared symbolic solver | The successful normal form F_(a,q) and polynomial p | It updates q by polynomial shifts/additions, uses the exact difference basis p,Δp,…,Δ^Dp for target membership, and emits a native command history. This supplies the same global construction/obstruction coverage as the geometric apparatus. |
| Generator given the winning interpretation | p and the recovered integral chart | `compile_geometry.py` builds the calibration and verifies eight raw coordinate identities. The `generate` entry point constructs from those data. It does not rediscover the chart or justify choosing area/moments. |

The prepared solver is a serious comparator: its triangular difference-lattice calculation can be less work than the geometric reader's general rational elimination, and its difference-based witness can be shorter than independent rectangle contours. No speed advantage over that solver is claimed. The geometric gain demonstrated here is an inspectable decomposition of native behavior into reusable signed pieces, a composition rule in those pieces, an exact obstruction on their integer heights, and a native history read directly from their boundaries.

The distinction matters experimentally. Giving the successful interpretation to a generator validates construction after interpretation. The recorded designer's failed proposals, recovered chart, measured commutator, semantic transfer and changed-law correction are separate evidence about reaching that interpretation. They establish guided recoverability on these sources. The bounded closure theorem, not repeated examples, supplies the stated general completeness result for its model class.

## 7. Resource failure in the same polynomial input grammar

Consider

\[
H(x,y)=(y,y^2-x),\qquad H^{-1}(x,y)=(x^2-y,x).
\]

These exact inverse polynomial laws fit the same broad input schema. They do not imply the discovered translation/shear geometry. The second coordinate of H^n has degree 2^n: each step squares the newest coordinate and subtracts the preceding coordinate, whose degree is smaller, so the leading term cannot cancel. The coordinate pullbacks of degrees 1,2,4,8,… are linearly independent. Therefore **no finite-dimensional invariant polynomial feature space with linear original-coordinate readback exists**, for any feature bound R.

At R=4, `feature_closure.py` already returns five independent pullbacks, with a coefficient minor of determinant −1. Its checker verifies the provenance and rank. This is a resource obstruction for the stated linear-feature class, not an assertion that H has no geometric working model.

Two alternatives are constructed:

1. **Nonlinear signed-area board.** `polynomial_board.py` compiles the native coefficient records to input marks, constants, oriented-segment sums and signed-rectangle multiplication gates. The source-free reader updates the two original integer coordinates by these visible local arithmetic operations. It supports every finite history and all integer inputs. The extra resource is nonlinear multiplication and unbounded exact integer magnitude. For H³(1,2), its successive native outputs are (2,3), (3,7), (7,46), with every gate recorded. No future-word outcomes are stored. Four universal polynomial output identities and 775 supplemental native replays verify this implementation.
2. **A finite horizon for linear features.** The supplied horizon-three model has feature dimensions 3,5,7,9. Each command moves from a richer layer to the next smaller layer, and all words of length at most three are covered for every native input. The certificate checks 57 universal polynomial identities. Input injection evaluates the degree-at-most-eight pullbacks: it front-loads future observable computation and is fully charged. For the recorded H³(1,2) example, injection uses nine polynomials with 33 terms, 33 additions and 114 multiplications; subsequent updates use 15 additions and 15 multiplications. This is a changed-horizon/preprocessing alternative, with no claimed discovery or computational advantage.

For general degree bound δ and horizon L, coordinate pullbacks have degree at most δ^L, and the unreduced candidate count is at most \(1+d\sum_{k=0}^L s^k\). Monomial and coefficient growth remain additional costs. An attempted command beyond the compiled horizon is rejected; silently continuing would invalidate the model.

## 8. General discovery: a precise negative result and an attainable fallback

### 8.1 Finite-model discovery can be impossible when all individual queries are easy

Fix a compact deterministic machine M, with a dummy initial transition, and define the native observation

\[
f_M(n)=1\quad\text{iff M halts within its first n transitions}.
\]

Every native query terminates: simulate exactly the finite requested horizon. The required model is a finite deterministic Moore graph with an initial vertex, a single Tick transition and a 0/1 vertex label. The input is delivered as n identical ticks followed by Stop. The readout gets no external numerical n. All counters, token positions, retained phases, reader bookkeeping and offscreen storage that influence the result count as model state. Thus an unbounded integer label is an additional resource, even if drawn on one card.

Every individual source has an exact finite model. If M never halts, use one zero-labelled self-loop. If its first halt is at h, use h zero-labelled vertices followed by one absorbing one-labelled vertex.

The latter graph is minimal. For 0≤i<j≤h, append h−j ticks. The prefix j now gives one, while prefix i gives zero. Thus the h+1 prefixes must reach distinct vertices. This is the exact native distinction any smaller graph would discard.

Nevertheless, no total effective constructor can return a correct finite graph for every M. Given its output, follow Tick until a vertex repeats and inspect whether a one-labelled vertex is reachable. This decides whether M ever halts. Halting is undecidable; the usual diagonal contradiction assumes a halting decider and defines a program that loops exactly when that decider predicts it will halt on its own code. The finite-graph constructor would supply precisely such a forbidden decision. Turing's foundational computability argument is the background result; this reduction uses total finite-horizon native queries and model extraction. [Turing, 1936](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).

A total fit/no-fit classifier for any fixed B≥1 is likewise impossible. Prepend more than B dummy transitions to M. A nonhalting source fits one vertex; a halting source needs more than B. The classifier would decide halting. Every source in this reduction still has some exact finite graph.

This is a discovery-specific obstruction. The user's native question is not “will M ever halt?” and no individual requested query is undecidable. The impossible task is uniformly finding, or deciding the resource fit of, an exact reusable finite compression.

### 8.2 A constructed growing model

The broader request permits changing displays and growing resources. `growing_machine.py` constructs the corresponding alternative. The finite native transition table becomes displayed rule rows and control nodes. Tape symbols occupy ordered unit cells; a head marker selects one cell. A Tick consists of reading that symbol, selecting the matching printed rule, writing one symbol, moving the head by at most one cell, moving the control token and reading the halt label. Halting states have explicit absorbing rows.

The reader uses only these local marks and rules. After n ticks at most n+1 cells have been visited from a blank tape. Keeping every full snapshot uses at most (n+1)(n+2)/2 tape-cell records; current-state-only storage uses O(n) cells. Address labels and bookkeeping bits are counted separately. The implementation deliberately retains every decisive act and snapshot. A finite viewport does not erase those memory costs.

This model answers every finite-horizon question, and its work is the disclosed native computation. It claims no structural compression. The fixtures include a first halt at tick three, a nonhalting toggle cycle, and a right-moving execution that exceeds a proposed two-cell bound. The last case is a concrete rejection of that bound, with the growing reader still available for all finite questions.

If a verified native premise confines the head and tape to a fixed named interval of s positions, with q control states and a symbols, there are at most C=q s a^s complete configurations. Simulate until halt or a repeated complete configuration. A halt licenses its exact threshold graph; a nonhalting repeat licenses the zero self-loop by determinism. The supplied extractor and checker implement this alternative. If a proposed interval is actually escaped, the extractor reports `UNKNOWN_BOUND_ESCAPE` and returns no invented finite graph. This status concerns the failed premise, not the validity of the growing apparatus.

### 8.3 The decision across the original compact-source remit

For an effectively encoded subject and capabilities, there is an exact equivalence under the following access contract:

- A working geometric protocol has a finite effective description, effective input/output encoding, effective local acts, and a **uniform effective controller** that chooses acts, branches and terminates for every promised query; growing discrete marks are permitted and counted.
- One uniform native algorithm, or a fixed finite family indexed by a capability tag, terminates correctly on every promised input. Per-input existence of a different answer program is insufficient.

The forward implication simulates that effective controller and its local acts, then decodes its result. For the reverse implication, encode the query and capability tag as a finite tape word, display a machine implementing the uniform native algorithm, apply its deterministic printed transition rule until its halting state is reached, then decode its finite output. The native termination premise warrants this run-until-halt reader. Input encoding, branching, every transition and output decoding are effective and charged. This proves a complete **literal execution fallback** whenever the capability algorithms and their termination contract are supplied or proved. It does not assert that an arbitrary compact axiom presentation supplies those algorithms, or that deciding their existence or termination is effective.

The executable `read_until_halt` interface implements finite tape/head/control injection, deterministic displayed-rule selection and exact final-configuration output. Its optional transition cap returns an unfinished status, without a termination or nontermination claim. A fixed binary-increment apparatus, encoder and separate decoder exercise the general interface on later inputs: the audit checks 13 integers, including 2^130−1, 176 local transitions, 189 complete native-prefix comparisons and 13 decoded-output comparisons. The uniform termination proof consumes a finite initial run of low-order ones and halts at its first zero or following blank. These are additional tests of the general execution interface, separate from the blank-tape finite-horizon family used in the impossibility theorem.

Useful structural compression requires more: the semantic bridge, resource bounds and native evidence listed in Section 2. For the polynomial class, the bounded closure test supplies a complete structural decision. For the recovered shear class, coefficient checks and the moment theorem supply complete constructive coverage. For a different presentation, the adapter must be proved, as the graph-action trial demonstrates. For a static relation, a chosen partial-construction scheme and its residual-completion proof are required. No unproved translation is accepted merely because a picture can be drawn.

A broader certificate search can be specified precisely: fix an effective grammar of visible geometric protocols, a sound effective proof calculus and explicit formulas for injection, action transport, legality, lifting, readback, coverage and resources. Fair enumeration of finite protocol/proof pairs finds every bridge with a finite certificate in that fixed calculus. Bounds on description and proof length make this a finite decision; failure excludes only that certificate budget. Without bounds it may not terminate. The finite-graph reduction proves why a sound effective concrete-bridge certificate scheme cannot furnish an extractable finite model for every promised source in that family, even though classical case analysis proves one exists for each source.

The general result is therefore a proved conditional construction method, complete decision procedures for specified structural classes, a fully disclosed execution alternative, and a precise impossibility boundary for total resource-sensitive compression discovery. The remaining mathematical judgment is explicitly identified; it is not hidden in a “recognize structure” step or declared solved by repeated instances of one compiler.

## 9. Independent operation after the apparatus freeze

### 9.1 Prospective order and disclosures

The delivered apparatus, its readers, diagram, guide, models and three designer freezes were hashed at **21:12:11 UTC**, before the independent operator was assigned. The apparatus-freeze SHA-256 is
`1d69fe2a523a53a149f1b046274383fe67405a7184a8dff6c2f4cb6c3ef5d3c2`.

The operator had only eight explicitly authorized apparatus files. It visually inspected the PNG, read the guide/calibrations and operated the geometric Python protocol. The HTML/JavaScript were checksum-checked but not manually operated. This is a procedural agent trial, not a human-user or manual-browser study. The operator did not read the original native sources, author-private derivations, designer proofs, prepared symbolic solver or native audit files.

The operator disclosed one preliminary target, a=−17 and q=74−84X, that it mentally balanced before the first question freeze. That pilot and its calculations are preserved and **excluded** from the trial count. Ten actual questions were frozen at **21:15:38 UTC**. After the first frozen constructive target gave a zero rectangle height, an append-only nonzero-rectangle question was selected and frozen at **21:17:28 UTC**, before its balance. Every original question remains in the record. There are eleven frozen trial questions and one excluded pilot, not eleven blinded random samples.

Answers were frozen at **21:20:54 UTC**, SHA-256
`efc957a0dcac859f366469ce5be5caaa0bffa6ba88e3106f49cf69780c814822`.
All eight accessible apparatus files remained byte-identical. Only then did the native audit begin. `check_evidence.py` checks 70 hash records, all ten hash-chained designer events, three immutable log prefixes and the prospective order. The timestamp/hash record supports procedural accounting; it does not provide independent cryptographic isolation.

### 9.2 Every chosen question and its native outcome

The full native questions, every intermediate strip, calibration row, coordinate substitution, rational reading and literal history are in `operator/questions.json`, its supplement and `operator/readings.json`. The latter is 379,203 bytes. The following table reports all eleven outcomes after native verification.

| ID | Question/work | Verified result |
|---|---|---|
| P-H | Ten signed runs; later input (127,−83); degree-five polynomial argument | (a,b,S)=(6,5,256), q=−15X−758; native output (−41669,−69741); polynomial output coefficients [21027,18230,6138,1037,88,3] |
| C-H | Ten signed runs; later input (−211,137); degree-seven polynomial argument | (a,b,S,ν₁)=(3,−5,610,−3327), q=−5X²+1235X+7864; native output (−37788685,−62980652); polynomial coefficients [11691,10356,9331,5328,1824,373,42,2] |
| P-G | Glue two new histories, reverse their order, construct the inverse of the first, then apply to (41,−67) | Gluing equals native concatenation; reversing order changes the transformation; inverse works in both orders; native output (3435,5590) |
| C-G | Same geometric operations under the changed law | Both moment layers agree with native concatenation; reversed order differs; inverse works in both orders; native output (−430701,−717970) |
| P-TC | Target a=−19, q=108−162X | Integer readings (b,h₀)=(54,0); 73-command history; input (−59,101) gives (281697,469688) |
| P-TO | Target a=23, q=109−162X | Impossible: integer row [−3,−2] gives −3≡6 modulo 9, required 0 |
| C-TC | Target a=14, q=246−158X+36X² | Integer readings (36,362,−387); 1,548-command history; input (73,−109) gives (49325283,82208579) |
| C-TO | Target a=−11, q=247−158X+36X² | Impossible: row [1,14,40] gives −525≡1 modulo 2, required 0 |
| P-RAW | Freely selected raw quadratic register map | Impossible shape: the first displacement after the certified chart has nonzero x² coefficient −351; every generated first displacement is constant |
| C-RAW | Direct expanded raw quadratic register target | Adapter yields a=17, q=2100+258X+8X²; integer readings (8,−932,1073); 4,035-command history; input (−37,61) gives (3265639,5442860) |
| P-RECT | Supplement: a=31, q=−246+126X | Integer readings (−42,54); 181-command boundary history; input (−71,113) gives (−274921,−457960) |

Polynomial coefficient lists are in ascending powers. No native result is supplied by the reader's audit code: the recorded geometry determines it, then the separate audit compares it with the original semantics.

### 9.3 A complete constructive reading

For P-RECT, the requested operator is

\[
f(X)\longmapsto f(X+31)+126X-246.
\]

The printed scales are p=2−3X and K₀=−3. The X coefficient forces −3b=126, hence b=−42. The constant coefficient forces 2b−3h₀=−246, hence h₀=54. Trace the signed column-0 rectangle of height 54, then the endpoint segments. Cancelling adjacent opposite edges gives the native history

`B^54 ; A ; b^54 ; A^30 ; b^42`.

It has 181 literal commands. The retained reading is a=31, b=−42, S=54, so q=126X−246 by equation (7).

For the later native input (−71,113), the displayed chart gives (x,y)=(−694,439). Then x−a=−725 and q(−725)=−91596. The chart output is (−725,−91157), and C maps it to (−274921,−457960). The audit separately composes the original raw command polynomials and executes every literal command at that input; both agree.

For the quadratic target C-TC, the scales at a=14 are p=X²−3X+2, K₀=2X+24 and K₁=2X+22. The coefficient balance is

\[
b=36,\quad -3b+2h_0+2h_1=-158,\quad
2b+24h_0+22h_1=246.
\]

It gives h₀=362, h₁=−387. The two signed rectangle boundaries and endpoint segments combine to

`B^362 ; A ; b^749 ; A ; B^387 ; A^12 ; B^36`.

This is the actual 1,548-command native construction, not just a coordinate vector or existence proof.

### 9.4 A complete obstruction reading and raw target injection

For C-TO, a=−11 gives K₀=2X−26 and K₁=2X−28. The requested polynomial is 36X²−158X+247. Its coefficients force

\[
b=36,\qquad h_0+h_1=-25,\qquad
-26h_0-28h_1=175,
\]

so 2h₀=−525. The native coefficient row [1,14,40] is even on each integer lattice generator p,Δp,Δ²p but has odd dot product with this requested target. This proves that no finite history realizes the global transformation. The reader retains the rational heights and modulus; the native audit independently checks the invariant against the finite-difference basis.

The C-RAW question starts before the chart, with the requested native map

\[
\begin{aligned}
u'&=600u^2-720uv+216v^2-209u+126v+44,\\
v'&=1000u^2-1200uv+360v^2-350u+211v+79.
\end{aligned}
\]

Disclosed substitution by C and C⁻¹ gives
\((x,y)\mapsto(x-17,y+8x^2-14x+26)\).
Thus q(X)=8X²+258X+2100. Balancing gives (b,h₀,h₁)=(8,−932,1073), and the native history is

`b^932 ; A ; B^2005 ; A ; b^1073 ; A^15 ; B^8`.

The 4,035 literal commands reproduce the requested raw polynomial map coefficientwise for **all** integer inputs. This example charges the hidden-coordinate recovery at design time and explicit query conjugation at use time; neither is omitted from the bridge.

### 9.5 What the strong prepared comparator actually did

The same fresh constructive targets were given to the independent finite-difference solver after the answer freeze. Both routes construct correct global native maps. Their literal witness lengths differ:

| Frozen target | Geometric rectangle history | Prepared difference history |
|---|---:|---:|
| P-TC | 73 | 73 |
| P-RECT | 181 | 183 |
| C-TC | 1,548 | 352 |
| C-RAW | 4,035 | 4,479 |

The geometric route is not uniformly shorter; neither route claims optimality. Both impossible polynomial targets are also rejected by the prepared solver. The direct raw-law audit uses binary map composition to establish exact global equality and literal native replay to check the emitted command strings and values.

## 10. Verification, reproducibility and issue closure

### 10.1 Verification evidence

`audit_independent.py` runs only after checking the answer freeze. It computes expected results from the original native polynomials; it does not call the geometric reader or query adapter to obtain them. Its final result is **PASS**:

- All 11 frozen trial questions checked; one excluded pilot accounted for.
- 29 native polynomial-map equalities and 76 scalar polynomial identities, including source-chart checks and polynomial-argument results.
- 950 native binary map compositions and 6,264 literal native commands replayed.
- Eight native point results and two native polynomial results checked.
- Six prepared target classifications compared; both obstruction rows checked against all five relevant native difference-basis polynomials.
- All 70 provenance hash records checked; the apparatus predates all trial questions and all answers predate native auditing.

The broader implementation audits supplement the all-parameter proofs:

| Evidence | Checked scope/result |
|---|---|
| `geometry-audit.json` | All 341 words of length at most four for each delivered law, with coefficientwise native-map identities; 1,364 point applications; 392 target classifications; 144 signed-run histories across degrees 0–5 |
| `reader-review-audit.json` | Independent synthetic review: 252 signed histories, 252 compositions, 504 inverse checks, 107 congruence certificates, and 267 JavaScript/Python comparisons; five discovered implementation defects fixed before the apparatus freeze |
| `viewer-audit.json` | 187 exact engine fixtures, UI control/DOM wiring, values beyond 2^53 and unsafe-number rejection; no browser-layout or human-usability claim |
| `closure-audit.json` | Exact positive and negative feature certificates, 19 positive and 57 horizon universal identities, rank-five Hénon obstruction, and corrupt-certificate rejection |
| `henon-area-board-audit.json` | Four universal output identities and 775 native replays for the nonlinear arithmetic alternative |
| `growing-machine-audit.json` | 39 blank-tape and 66 finite-graph comparisons; additionally 13 later binary inputs, 176 local acts, 189 native-prefix checks and 13 decoded outputs for uniform run-until-halt execution |

Finite test counts are not substituted for induction or the all-degree lattice proof. The five corrected implementation defects were unsafe JSON-number conversion to BigInt, degree-zero area display, acceptance/truncation of invalid calibration data, failure to check the printed inverse chart, and direct JavaScript inverse-alias handling. Exact semantic integers enter the browser as decimal strings when necessary. Pixel ratios are used only for drawing.

Two further reviews check the mathematical scope and every request obligation. Resource wording was tightened to distinguish update work from calibration/readback and to state uniform control and a fixed tape interval. The apparatus used by the operator was preserved throughout; the complete resource note supplies the explicit full-call accounting.

### 10.2 Run the complete deliverable

The portable HTML needs no server or network. For exact command-line reading, Python's standard library suffices for `geometry_reader.py`, `query_adapter.py` and `operator/operate.py`. Exact discovery/native audits additionally use SymPy 1.14.0. Rebuilding the static figure uses Matplotlib 3.10.8. The recorded environment is Python 3.12.16 and Node 24.22.3.

From the extracted package directory:

```sh
python check_evidence.py
python audit_independent.py
python operator/operate.py --output-dir /tmp/q191-operator-rerun
node test_viewer.js
python evidence/reader-review-check.py
python feature_closure.py audit --output-dir /tmp/q191-closure-rerun
python growing_machine.py audit --output-dir /tmp/q191-machine-rerun
```

The original question, answer, apparatus and design freezes remain available for checking. Reproduction output goes to separate directories where offered. The complete bundle includes all source laws, discovery code, proofs, readers, native comparators, checkers, figures and evidence; it does not require the previous Q191 pulse package.

`python reproduce.py` verifies the package manifest and runs the core checks in a separate copied directory, leaving historical evidence intact. That portability check passed all nine stages. All 24 current Python/JavaScript source files match the tested copy. The three supplied `examples/` requests were also executed successfully through their documented command-line interfaces. `evidence/reproduction-audit.json` records this verification. `--full` additionally reruns the broader development diagnostics; reproduction is not a new prospective designer experiment.

### 10.3 Every requested issue and its disposition

| Request obligation | Disposition |
|---|---|
| Begin with compact native laws and later capabilities | Exact raw register laws; all integer states; prospective capability/resource protocol |
| Withhold eventual question, witness, interface, units and renderer | Native source precedes design; apparatus precedes question selection; hashes and chronology checked |
| Discover usable structure when the source is not already the compiler's preferred format | Coordinate recovery by coefficient/rank/gcd checks; actual graph-action transfer from a different native state space |
| Explain why geometric parts and arrangement follow | Native commutator calibrates area; changed polynomial law forces the next moment; equations (1)–(5) prove units and gluing |
| Let a second designer make a consequential choice and disclose guidance | Logged count-plane failure, recovered integer chart, alternate-state distinction, changed-law failure, added measure and exact lattice; prior guidance and author selection fully disclosed |
| Use genuinely different presentations | Raw register states and all-degree polynomial-function states; faithful operator relation with proof that no equivariant state bijection exists |
| Deliver before later operation/target selection | 21:12 apparatus freeze; 21:15/21:17 question freezes; 21:20 answer freeze |
| Make marks and reader acts do decisive work | Signed strip accumulation, translated calibration rows, integer-height tests, boundary histories; no native solver used during operation |
| Recover actual native values, histories and obstructions | Eleven retained questions, explicit 181/1,548/4,035-command constructions, global coefficient identities, native values and congruence/shape obstructions |
| Prove coverage and charge physical/computational resources | All-degree theorem, exact integer lattice, arbitrary signed histories and target syntax; counter/label/trace/word/calibration costs stated |
| Compare with compact reasoning, strong symbolic preparation and given-interpretation generation | Three separate implementations and actual fresh-target witness comparisons |
| Show resource failure and build an attainable alternative | Too-few-measurement lower bound; Hénon finite-feature obstruction plus nonlinear board/horizon models; finite-state discovery impossibility plus growing local execution |
| State whether discovery itself is complete | Complete in the declared bounded polynomial-feature class; constructive under recovered shear hypotheses; explicitly not complete across the original remit, with a proved obstruction to total finite-state resource-sensitive discovery |

The positive construction, the discovery evidence, the complete conditional decision, and the general impossibility boundary answer different parts of the request. None is used as a substitute for another.
