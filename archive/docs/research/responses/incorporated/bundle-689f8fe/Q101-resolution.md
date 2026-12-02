# Q101 resolution — Multi-point discovery with an explicit anti-table boundary

**Question:** Q101. **Request:** Q101-request-01.

**Result:** a unified finite compiler and standalone verifier for 31 declared geometric profiles, together with unbounded forcing theorems, exact counterexamples to the overbroad premises, a uniform three-state obstruction, non-scalarized frontier certificates, and independently constructed post-freeze holdouts.

**Completeness claim:** the compiler is complete for `q101.frozen-grammar/1`, defined in [SCHEMA.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/multipoint_carrier_discovery/SCHEMA.md). Every bounded exclusion exhausts that policy. The unbounded affine and geometric conclusions are stated and proved separately in [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/multipoint_carrier_discovery/PROOFS.md). Universal quotient dimension, Gram rank, bounded storage width, and globally least rational coordinate dimension are distinguished throughout.

## 1. What has been built

The source language consists only of opaque finite states, operation tables, relation tables, and equations. The compiler does not receive a domain name, geometric coordinates, a preferred substrate, a supplied program, or an intended answer. State indices and symbols are scrambled in every initial probe and scrambled again in a separate invariance test.

The same search handles rational matrix-affine maps, rational Euclidean isometries, multi-level chain products, finite permutation composition/actions, rational normal-line reflections, rational and prime-field incidence, and the controlled affine/order mixture. Its source-dependent reasoning uses only finite tables, argument dependencies, universal affine constraints, exact preservation/reflection obligations, and full-domain equation checks.

There are two distinct proof layers:

1. **Unbounded forcing ledger.** The universal rational matrix-affine quotient, including affine/convex relation witnesses, proves conclusions with arbitrary rational coefficients and dimension. Its construction is independently verified. A successful ledger is not automatically an admitted table-free realization.
2. **Bounded native discovery.** The 31-profile compiler searches exactly the fixed coordinate pools, program forms, parameter bounds, and admission restrictions. It returns one minimum-cost witness per feasible profile or an independently replayable exclusion. The verifier reconstructs the search space and the exact frontier.

The implementation is pure Python standard library. `checker.py` has no sibling imports, no floating-point arithmetic, and no `assert` statements. Its behavior does not depend on optimization flags. It verifies every positive and negative relation tuple, every supplied equation on the declared raw domain, every native descriptor, every claimed minimum, every eliminated profile, and the whole Pareto frontier.

The full code, exact schema, proofs, initial specifications, saved certificates, freeze manifest, holdouts, and replay commands are included in this bundle.

## 2. Premises that require correction

### 2.1 An absolute prohibition on indicators contradicts NAND

For the requested encoding of Boolean NAND, `e(0)=0` and `e(1)=1`, the coordinate x is already the indicator of source state 1, and `1−x` is the indicator of source state 0. Thus a prohibition on every function extensionally equal to a source-state indicator excludes the requested positive example. Two states give the least nontrivial counterexample.

More generally, every finite injection `e:A→Q^d` admits polynomial indicators

\[
\delta_a(x)=\prod_{b\ne a}
\frac{\sum_j(x_j-e(b)_j)^2}
     {\sum_j(e(a)_j-e(b)_j)^2}.
\]

The denominators are nonzero. Evaluation at `e(a)` gives 1; evaluation at any other encoded state supplies a zero factor. Unbounded sums and products of these indicators recover arbitrary finite tables even in a compressed coordinate space.

The corrected policy restricts admitted native programs, parameter payloads, routing, and source-state addressing. It also rejects a complete bank of distinct stored scalar ports isolating all source states. It does not assert that no longer expression could compute an indicator or that a short function has no possible table-derived description.

The distinction matters at three states. The triangle `{(0,0),(1,0),(0,1)}` admits every unary table by an affine map with coefficients in `{−1,0,1}`. The expression `(1−x−y,x,y)` recovers indicators, but creating that third output port is an extra resource. This small extensional fact is stated explicitly rather than hidden behind a claim of absolute geometric purity.

### 2.2 Compression and absence of a stored bank do not suffice

There is a stronger finite counterexample. Encode the three cyclic-selector states by `00`, `01`, and `10`; make `11` absorbing. The operation on the entire four-point Boolean domain has table

| w | 00 | 01 | 10 | 11 |
|---|---|---|---|---|
| 00 | 00 | 00 | 10 | 11 |
| 01 | 00 | 01 | 01 | 11 |
| 10 | 10 | 01 | 10 | 11 |
| 11 | 11 | 11 | 11 | 11 |

It is globally commutative and idempotent. Each output bit has a disjunctive-normal-form circuit using min, max, and affine complement. Therefore unrestricted mixed circuits can realize this table with only two stored coordinates and no three-port indicator bank.

The delivered grammar excludes those circuits by its one-min/max-stage and one-signed-output-stage rule. `theory_checks.py` verifies the full-domain table, its laws, the absence of a stored three-port bank, and the deeper circuit realization. This demonstrates why the stage restriction is a mathematical part of the boundary.

### 2.3 “Beyond Boolean products” does not mean class inclusion

A rational affine family does not include every Boolean-product algebra. Two-state meet is a minimal counterexample: it is native in one Boolean coordinate, while any rational matrix-affine realization would satisfy

\[
F(u,u)+F(v,v)=F(u,v)+F(v,u),
\]

which its table turns into `e(0)+e(1)=2e(0)`, contradicting injectivity.

Conversely, a three-state unary cycle has no separating observation into a two-state algebra. Its image is an orbit of cardinality dividing three, so an image with at most two states has cardinality one. The rational affine and permutation witnesses therefore realize structures outside every product of two-state algebras.

The classes are incomparable. Adjoining the new grammars to the previous Boolean-product policy gives a proper extension. The fixed finite suite alone does not subsume Boolean products of unbounded dimension.

### 2.4 Universal affine dimension is not least faithful dimension

Three states with the identity unary map have universal affine quotient `Q²`: there are no mixed-difference relations. They nevertheless embed faithfully as `{0,1,2}⊂Q`. The same gap occurs for a three-state involution with one fixed state, realized on `{-1,0,1}` by `x↦−x`.

Three states are minimal for this discrepancy. A faithful two-state affine realization needs dimension at least one and the universal quotient has dimension at most one.

The corrected minimum is an optimization over invariant rational kernels that preserve pair and relation separation. The exact formula is given in §4 below. The compiler reports universal dimension honestly and computes exact minima under the finite admission policy; it does not relabel the universal rank as a global minimum.

### 2.5 Rational PSD rank is not least standard rational Euclidean dimension

For the prescribed rational Gram matrix `G=[2]`, rank is one and G is positive definite. A rational one-coordinate factor would require `x²=2`, which is impossible. The rational factor `(1,1)` has two coordinates.

Likewise,

\[
G=\begin{pmatrix}2&1\\1&2\end{pmatrix}
\]

has rank two, but a square rational factor would give `(det X)²=det G=3`. It has a three-coordinate factor with rows `(1,1,0)` and `(1,0,1)`.

The corrected fixed-dimension condition is the existence of an exact rational factor `XXᵀ=G` with at most d columns. The verifier derives such factors from the admitted coordinates and checks their products exactly. It never replaces that requirement with a floating-point PSD or Cholesky test.

## 3. The exact non-collapse theorem

Let `T_hard` have three states a,b,c, the operation

| w | a | b | c |
|---|---|---|---|
| a | a | a | c |
| b | a | b | b |
| c | c | b | c |

and the supplied equations `w(x,y)=w(y,x)` and `w(x,x)=x`.

It is not associative:

\[
w(w(a,b),c)=c\ne a=w(a,w(b,c)).
\]

**Theorem.** `T_hard` has no faithful Tier-A realization in any admitted profile. The proof covers every primitive program, not just the descriptors used in the positive examples.

For matrix-affine maps over any field, the parallelogram identity applied to a winning pair forces its two encoded states equal. The Euclidean binary grammar is a subcase, using constants and projections.

For coordinatewise min/max, associativity is ambient and passes to subalgebras, contradicting the displayed source computation.

For the controlled mixture, write `F(x,y)=B h(x,y)+t`, where h chooses coordinatewise min or max. Since `h(x,x)=x`, full-domain idempotence forces `Bx+t=x`. The complete raw grid affinely spans the coordinate space, so `B=I` and `t=0`. F is therefore coordinatewise min/max and is associative. This argument requires the full raw domain, which the verifier checks.

For normal-line reflection, fixing the reflecting line makes reflection a bijection of all rational lines. It fixes the reflecting line, so it cannot send a different line to that line. The cyclic selector has such an off-diagonal output. Commutativity supplies the same contradiction for the reversed argument convention.

For a constant-free group word on the whole `S_m`, restrict the arguments to `{1,t}` for a transposition t. The word becomes `x^r y^s` modulo two. Commutativity forces `r=s`, while idempotence forces `r+s=1`, a contradiction. The fixed word-length budget only makes this class smaller.

Constants fail idempotence on a nontrivial raw domain. A projection, or a unary bijection of one selected argument, cannot be both commutative and idempotent. This covers the remaining projective and routing programs.

Three states are minimal for this obstruction pattern: every two-state commutative idempotent binary operation is one of the two semilattice operations and is associative. No claim is made that this is the least obstruction in every different signature.

The proof is independent of a source-size cap or a coordinate-pool capacity argument. The executable finite search independently confirms the exclusion across all 31 profiles.

## 4. General forcing and dimension results

### Universal rational matrix-affine quotient

Choose a source state as origin and let `V=Q^(n−1)`. Each source operation determines its constant vector and its one-argument slice maps on the source basis. Impose every mixed-difference residual, then close their rational span W under every slice map. Rank can strictly increase at most n−1 times. The quotient `Q_A=V/W` carries the induced affine operations and the state vectors `z_a`.

Every rational matrix-affine realization factors through these state vectors on its affine span. Consequently two states coincide in every such realization exactly when their universal vectors coincide. Pairwise distinct universal vectors give an unrestricted affine realization; a collapsed pair gives a genuine all-dimension obstruction.

For a k-ary relation, let `Z_R` be the universal tuple vectors of its positive tuples. A negative tuple with vector y is obstructed in every affine-subspace realization exactly when

\[
y\in\operatorname{aff}(Z_R).
\]

For arbitrary finite conjunctions of rational halfspaces, replace affine hull by convex hull. Necessity follows because affine maps preserve the respective combinations; sufficiency follows by choosing the affine hull or by separating each excluded tuple with a rational halfspace.

The certificates use rational weights summing to one, nonnegative in the convex case, or an exact rational separator. All false tuples receive a witness. The standalone verifier checks the arithmetic directly and does not trust the synthesis algorithm's answer. A single halfspace is a different problem: it must jointly separate every positive tuple from every negative tuple.

If `N=dim Q_A`, the exact least affine dimension is

\[
\min_U\{N-\dim U\},
\]

where U is a rational slice-invariant subspace, no state difference belongs to U, and every negative tuple satisfies

\[
y\notin\operatorname{aff}(Z_R)+U^k
\]

or the analogous convex condition. Every realization supplies such a kernel, and every such kernel supplies a realization. This proves the sharp minimum characterization without asserting an unproved finite height bound for the optimizing rational subspace.

### Rational Euclidean and normal-line geometry

For prescribed Gram data, a rational standard-coordinate realization in dimension d is exactly a rational factor with at most d columns. Unary isometries must preserve the centered Gram matrix. Nonbijectivity excludes an isometry role; a constant primitive is a different descriptor and is not called an isometry.

For a normal-line reflection table `c=f(a,b)`, an exact Gram criterion requires symmetry, PSD, positive diagonal, pairwise nonparallelity, a rational factor, and

\[
G_{aa}^{\,2}G_{bb}G_{cc}
=\bigl(G_{aa}G_{bc}-2G_{ab}G_{ac}\bigr)^2.
\]

Equality is the Cauchy equality condition saying the reflected vector is proportional to the required output normal. The rational factor supplies actual standard coordinates.

Ambient reflection equations are verified by translating terms to the polynomial vector

\[
R(x,y)=(x\cdot x)y-2(x\cdot y)x
\]

and comparing all cross minors of the two resulting vectors. This proves equality of rational lines over the full raw domain. It does not infer an ambient law from the finite source table.

The three normal lines with vectors `(1,−1,0)`, `(0,1,−1)`, and `(1,0,−1)` realize the three-state dihedral quandle. The least standard rational Euclidean dimension is three: a hypothetical plane realization would give a rational rotation of projective order three, forcing a matrix entry b with `b²=3/4`. Its vector span nevertheless has rank two.

### Order, lattices, permutations, and incidence

A finite poset embeds in a product of d arbitrary finite chains exactly when its order is the intersection of d linear extensions. With bounded coordinate alphabets, exact isotone-map separation gives the corresponding finite optimization.

Literal meet/join embeds into chain products exactly for distributive lattices. The five-state diamond supplies a specific distributive-law failure, so its exclusion does not rely on a label saying it is non-distributive. An arbitrary closure after union would be a richer grammar and is not silently included.

A finite algebra with literal multiplication, identity, and inverse embeds in permutation composition exactly when it is a group. Its least faithful degree is

\[
\mu(G)=\min\left\{\sum_i[G:H_i]:
\bigcap_i\operatorname{core}_G(H_i)=\{1\}\right\}.
\]

This follows by decomposing an action into coset orbits. It gives a finite-table characterization independent of a group name. Three-cycles and `S_3` need degree three; products of `S_2` cannot supply an element of order three.

Projective incidence is expressed by nonzero homogeneous vectors, distinctness minors, and vanishing/nonvanishing collinearity minors. Finite prime-field search is exact over the complete finite projective space. Rational discovery is exact under the stated coordinate-height bound. The seven-point incidence probe has a separate unrestricted characteristic obstruction: its prescribed incidences force a determinant equal to −2, so characteristic two is necessary.

Full derivations, degenerate-case conventions, and exact scope statements appear in [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/multipoint_carrier_discovery/PROOFS.md).

## 5. What the compiler discovers

The following table summarizes the eleven initial opaque probes. Human-readable names occur only in this explanation and the test metadata; the source JSON supplies scrambled labels and finite tables.

| Probe | Distinguishing result |
|---|---|
| Three-state reflection | A scalar rational/Euclidean witness with three levels; a two-dimensional binary-coordinate affine witness is also discovered. |
| Four-state non-medial operation `(x,y)↦(x₂,y₁)` | A genuine matrix-affine witness. The test checks an explicit failure of mediality. |
| Three-state normal-line quandle | A rational Householder witness in three standard coordinates; the universal rational affine quotient collapses the states. |
| Unary three-cycle | Affine, Euclidean, and permutation alternatives with genuinely incomparable resource vectors. |
| Six-state permutation group | Permutation composition, inverse, and unit on `S_3`; no faithful rational matrix-affine multiplication. |
| Three-level chain with meet/join/order | One three-level coordinate and two Boolean chain coordinates, with exact positive/negative order reflection. |
| Five-state diamond lattice | Excluded from every declared profile; in particular, literal order and the controlled mixed grammar fail. |
| NAND | Realized only by the controlled mixed family; every declared single-family profile is excluded. |
| Three-state cyclic selector | Excluded across all 31 profiles, with the uniform theorem above. |
| Seven-point incidence | Realized in `P²(F_2)`; the rational projective profiles fail. |
| Four-point incidence, three collinear | Rational and finite-field projective realizations, plus alternatives admitted by the Cartesian observation grammar. |

The saved six-state group witness uses the binary word `y ∘ x`. Replacing every encoded permutation by its inverse gives an equally costly witness using literal `x ∘ y`, with identity and inversion preserved.

### Exact Pareto comparisons

The executable cost vector is

`[storage width, point-pool entry alphabet, charged arithmetic, declared operation-family budget]`.

These are explicitly declared resources, not interchangeable notions of intrinsic dimension. Projective storage width is the number of homogeneous coordinates. Rational raw domains are infinite even when their permitted image pools use a finite alphabet.

For the three-level chain the exact frontier includes

- one chain coordinate: `[1,3,0,1]`;
- two Boolean chain coordinates: `[2,2,0,1]`.

Neither dominates the other.

For the three-cycle, the verified frontier is

| Profile | Exact cost |
|---|---|
| Two-dimensional affine, binary image pool | `[2,2,4,1]` |
| Two-dimensional affine, three-level image pool | `[2,3,3,1]` |
| Three-dimensional rational Euclidean routing | `[3,3,0,1]` |
| Three-wire permutation action | `[3,3,0,1]` |

The affine dimension/arithmetic trade-off is structural: a rational one-dimensional affine map cannot have a three-cycle, while a rational standard Euclidean plane has no order-three rotation. Three-dimensional coordinate routing removes charged scalar arithmetic at the cost of another coordinate. Equal-cost alternatives from different profiles are both retained.

Within a fixed profile, only arithmetic count varies. Its minimum therefore dominates every higher-count witness in that profile. Across profiles, all four axes are compared componentwise, with no weighted score. Every required equation is mandatory, so the accepted absorbed-law set is fixed; the general theorem also describes variable law sets, but the executable does not manufacture a trade-off by dropping a requested equation.

## 6. Verification and reproducibility

The initial independent audit replayed the eleven opaque specifications and eleven new relabelings: **22 compiler runs and 44 standalone checker runs**. Every one passed. The verifier was copied alone into an empty temporary directory and run with both `-I` and `-I -O`; the bundle remained unchanged.

The final replay added both blind holdouts and fresh relabelings of them: **26 compiler runs and 52 standalone checker runs**, all passing, with the bundle unchanged during execution. It also matched every saved initial and holdout certificate against deterministic recompilation. The measured results and complete final command logs are recorded in `VALIDATION.json` and `validation/`.

The final adversarial suite has **49 distinct attacks**, checked in both isolated modes, plus 12 valid controls. Its attacks include invalid quotient kernels/matrices, nonorthogonal isometries, false/non-PSD Gram matrices, omitted relations/equations, false impossibility certificates with correct candidate counts, coordinate collisions, supplied delta/lookup programs, a mathematically valid isometric one-hot embedding, tampered costs/frontiers, Boolean substitutions for integers, invalid Unicode scalar labels, duplicate JSON keys, floating-point numbers, NaN, and infinity.

Two attacks specifically distinguish mathematical checks from superficial hash failure. The one-hot forgery has an exact isometry, exact Gram factor, correct source operation preservation, and correct costs; it fails the admission barrier. The reflection forgery asks for a medial equation that is true in the three-state source; its substituted normal-line witness fails the full ambient equation check.

There are **16 exact theory/regression tests**, including the dimension counterexamples, invariant-kernel closure, relational hull witnesses, rational reflection compositions of order three, the ambient quandle laws, non-mediality, Unicode typing, and the compressed deeper-circuit cheat. All sixteen passed under each of `-I` and `-I -O`, for 32 test executions.

The core uses exact rational arithmetic. The convex-membership constructor uses finite phase-I simplex with Bland's pivot rule; the verifier validates the resulting combinations or separators directly. The algorithmic reference is [Bland, 1977](https://doi.org/10.1287/moor.2.2.103), with the full proof and termination discussion linked in `PROOFS.md`.

## 7. Replay commands

From the extracted bundle directory:

```sh
python3 -I verify_freeze.py --require-holdout
python3 -I test_suite.py --require-holdout
python3 -I forgery_suite.py
python3 -I theory_checks.py
python3 -I -O theory_checks.py
```

To verify a saved complete certificate without running the compiler:

```sh
python3 -I checker.py probes/p003.json certificates/p003.certificate.json
python3 -I -O checker.py probes/p003.json certificates/p003.certificate.json
```

To synthesize another certificate:

```sh
python3 -I engine.py probes/p008.json
```

The engine writes its certificate to standard output. The verifier has no sibling Python imports. `python3 -I checker.py` runs its embedded exact control even from an empty working directory. The test/forgery commands perform all temporary writes outside the bundle and verify its hashes before and after.

## 8. Exact completion boundary

The executable grammar fixes one finite sort; operation arities at most two; relation arities at most three; equations with at most four variables and bounded term size; the 31 dimensions/alphabets/fields; exact small integer coefficients; the stated group words; the one-stage mixed programs; and the fixed coordinate pools. Every exclusion names its scope. No timeout or failed heuristic is reported as impossibility.

The standalone verifier certifies the universal quotient, exact affine/convex relation alternatives, admitted rational Gram factors, full-domain equations, exact finite-policy minima, and exact finite-policy frontiers. The unrestricted least affine dimension is characterized by invariant-kernel optimization; unrestricted rational Householder/projective feasibility is characterized by exact rational polynomial conditions. Those theorems do not assert an executable unbounded rational optimizer or a decision procedure for arbitrary rational polynomial feasibility.

The anti-table result is an explicit admission theorem with a uniform obstruction. It includes an exact prohibition on stored scalar-port indicator banks and bounded programs; it also states why an absolute semantic prohibition on every indicator or every possible table-derived interpretation is inconsistent with the requested positive examples.

These distinctions are necessary parts of resolving the request. They prevent a finite bounded compiler, an initial quotient, or a real PSD calculation from being presented as a stronger theorem than it proves.

## 9. Post-freeze blind holdouts

`FREEZE.json` fixes **35 files**, including the four required core files, the initial specifications/certificates, and the replay programs. Its SHA-256 is

`03d8f77fa2797802b8a9ba291c302c3f08a6bf1fa39e89133d14b531b6021f5f`.

A separate input author then read the frozen schema and initial-probe descriptions, without inspecting the compiler or verifier source. The author constructed two new specifications, scrambled their states and symbols, and recorded both exact byte hashes and predicted results in `holdout/pre-execution.json` before either first compiler invocation. Neither specification is a renamed initial probe.

### Positive holdout: quarter-turn plus ternary metric relation

`h001.spec.json` combines a four-cycle with the relation saying that the first and third arguments are equidistant from the middle argument. The raw equation is the fourth-iterate identity. The predicted successful profiles were exactly the four Euclidean profiles with width two or three and alphabet two or three.

That prediction matched on attempt one. The sole frontier member is `euclidean:2:2`, cost `[2,2,0,1]`. The cheapest native operation is a rational square isometry; its equation holds on the whole rational plane. The relation depends on all three arguments and cannot be replaced by a two-support linear atom or by collinearity. A four-cycle also excludes independent two-state coordinate actions, whose periodic coordinate lengths divide two.

### Boundary holdout: one operation with a two-cycle and a three-cycle

`h002.spec.json` has five states in two coprime orbits and a cross-orbit orthogonality relation. It requests the sixth-iterate identity. The recorded prediction was exclusion from all 31 profiles.

That prediction matched on attempt one. The saved certificate also reports universal affine dimension four and no collapsed pair. Its bounded exclusions are supported by exact arithmetic constraints: affine width at least three is needed to accommodate both a −1 eigenspace and a two-dimensional rational third-root subspace; signed coordinate permutations in width three cannot supply both kinds of orbit; the other unary program grammars fail their respective period constraints.

This is a particularly useful boundary check because the source has a small rational Euclidean realization just outside the declared primitive budget. If P cyclically permutes three coordinates and J is the all-ones matrix, then

\[
A=P-\frac23J
\]

is rational orthogonal. It acts by negation on the diagonal line and by a three-cycle on the sum-zero plane. The two vectors `±(1,1,1)` and the three cyclic permutations of `(1,−1,0)` give exactly the required five states and orthogonality relation. The points already belong to the frozen pool; the matrix is excluded by the signed-permutation operation restriction. Thus the checker correctly reports a policy exclusion without falsely asserting unrestricted Euclidean impossibility.

Both first engine invocations exited zero. All four standalone normal/optimized verifier invocations exited zero. Every frozen digest and both pre-execution input hashes still matched afterwards. The unchanged source/certificate files, detailed mathematical arguments, process outcomes, and hashes are in [holdout/README.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/multipoint_carrier_discovery/holdout/README.md) and [holdout/results.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/multipoint_carrier_discovery/holdout/results.json).

The manifest and records establish the local freeze/construction/execution sequence. Hashes are not an externally authenticated timestamp, and two holdouts do not establish a statistical generalization rate.

## 10. Requirement-to-deliverable map

| Requested issue | Deliverable and exact status |
|---|---|
| Multi-point and controlled mixed admission | 31-profile opaque compiler; exact policy in `SCHEMA.md`. |
| Syntax/source-permutation invariant boundary | Fixed denotations and bounds, exact stored-port bank rejection, source-renaming theorem, hostile-renaming replays. |
| Anti-table non-collapse | Uniform three-state theorem covering every admitted primitive kind; all-profile exclusion certificate. |
| Positive richness beyond Boolean coordinates | Initial probes for every listed family, plus a hybrid post-freeze operation/relation discovery. Class-inclusion overstatement explicitly corrected. |
| Universal affine operations and relations | Least stable kernel, affine/convex relation alternatives, independent exact witness verification. |
| Least affine dimension | Exact invariant-kernel characterization; minimal counterexample to universal-rank shortcut; exact finite-policy minima. No unbounded rational optimizer is claimed. |
| Rational Gram/Householder forcing | Rational-factor criterion, polynomial Gram conditions, explicit least-width three-line example, full ambient equation checking. |
| Order/permutation forcing | Exact order-dimension, distributivity, and subgroup-core degree theorems; opaque synthesis and exclusions in the finite suite. |
| Mixed-only discovery | NAND succeeds in the mixed grammar and fails every declared single-family profile. |
| Multi-point non-uniqueness | Certified chain and three-cycle frontiers with no weighted scalarization. Mandatory law sets are retained unchanged. |
| Standalone verifier | One standard-library `checker.py`; independent exclusion search; isolated normal/optimized replays. |
| Blind holdouts | Two independently constructed post-freeze specifications; pre-execution commitments; both predictions matched on attempt one. |
| Adversarial rejection | 49 distinct attacks in both isolated modes, including genuine one-hot and finite-only-law forgeries. |
| Reproducible delivery | Complete source/proof/schema/test bundle, saved certificates, freeze manifest, holdout evidence, and read-only commands. |
