# Q101 — Multi-point discovery: exact theorems and boundaries

## 0. Meaning of the result

The executable result is complete for the finite admission policy defined in `SCHEMA.md`. That policy includes rational affine spaces, rational Euclidean isometries, multi-level chains, finite permutation groups, rational normal lines, rational and prime-field projective incidence, and a controlled affine/order mixture. Its image-coordinate pools, dimensions, coefficient heights, words, and relation atoms are fixed independently of the source tables. A rejected profile means **no realization under that profile's stated bounds**. It does not mean no realization in arbitrary dimension or with arbitrary rational coefficients.

Separate theorems below establish unbounded results where the proof supports them. In particular, the universal rational matrix-affine construction decides existence with arbitrary affine-subspace relations or arbitrary rational-polyhedral relations, but its dimension is not generally the least faithful dimension. The Householder theorem is an exact finite system of rational Gram conditions; it is not an asserted decision procedure for arbitrary rational polynomial feasibility. These distinctions are part of the answer.

All finite examples are mathematical explanations of the opaque test inputs. Their names play no role in the compiler. The source signature consists of finite sets, operation tables, relation tables, and explicitly supplied equations. An equation is a universally quantified term equality; it is not the complete set of all identities true in the finite source.

### Conventions

An embedding `e:A→B` is injective, preserves every operation, and satisfies `R_A(a) iff R_B(e(a))` for every relation tuple, including source-negative tuples. A raw domain is the entire domain declared by a native geometric descriptor. Tier-A absorption means that each supplied translated equation holds on that raw domain, independently of the finite image `e(A)`.

For a vector of points, affine dimension means the rank of their difference span. For a rational Euclidean realization, standard-coordinate dimension means the number of columns in a rational matrix `X` whose Gram matrix is `XXᵀ`. These two numbers can differ. A coordinate alphabet's cardinality and the bit complexity of its rational parameters are separate resources.

The proofs use exact finite sums, rational linear algebra, polynomial identities, and finite enumeration. The [mathematical report](../../../archive/docs/research/responses/incorporated/bundle-689f8fe/Q101-resolution.md) gives the executable evidence. The [schema](SCHEMA.md) specifies the certificate language. No numerical tolerance enters any theorem or certificate.

## 1. What an invariant anti-table rule can certify

### Definition 1.1 — An admission policy

A policy fixes, before inspecting the source:

1. Raw domains and their equality relations, including quotient equality for projective points.
2. Native operation and relation programs, with type, dimension, coefficient-height, word-length, formula-size, and routing bounds.
3. A finite pool of permitted images for each bounded discovery descriptor.
4. The permitted parameters and their complete resource accounting.
5. A decision procedure for equality of translated terms on each raw domain.
6. A resource vector and its partial order.

A native program can address an argument position or a geometric coordinate position. It cannot address a source-state label, a source-table row, or a list of accepted source tuples. Source-indexed matrices, indicators, constants, or branches do not become free parameters by changing their names. The embedding itself necessarily assigns one coordinate value to each source state; its role is distinct from a source-state-addressed operation program.

Admissibility is existence of a bounded native program with the required denotation. It is therefore independent of redundant spellings of the same admitted denotation. This does not claim invariance under enlarging the grammar, adding a new primitive, changing the dimension convention, or supplying a new relation language.

The executable numeric admission rule additionally rejects a complete bank of distinct scalar coordinate ports, one per source state, where each port can be affinely rescaled to that state's indicator on the finite image. It is invariant under permutations of states and coordinates and invertible affine rescaling of individual ports. It is not invariant under adding arbitrary new linear combinations as extra ports, since doing so changes the admitted resources. Projective and permutation values have their own typed operations; they are not silently converted to numeric ports accepted by the mixed grammar.

### Theorem 1.2 — Source-renaming invariance

Any bijective relabeling of states and operation, relation, and equation symbols preserves the feasible resource vectors.

**Proof.** Transport the embedding along the inverse state bijection and assign the same native programs to the renamed symbols. Every preservation, reflection, and law condition is unchanged. The inverse relabeling gives the inverse construction. Costs refer to geometric descriptors and programs, not source spellings. ∎

### Proposition 1.3 — An absolute indicator prohibition is inconsistent

The requested positive two-state NAND realization already uses `e(0)=0`, `e(1)=1`. Its coordinate is the characteristic function of state `1`, and `1−x` is the characteristic function of state `0`. Consequently “no function equal to a source-element indicator may exist” cannot coexist with this positive example. Two states are the least nontrivial counterexample.

More generally, for any injection `e:A→Q^d`, define

\[
\delta_a(x)=\prod_{b\ne a}
 \frac{\sum_j(x_j-e(b)_j)^2}
      {\sum_j(e(a)_j-e(b)_j)^2}.
\]

Every denominator is a nonzero rational number. At an encoded state `e(c)`, the product equals `1` for `c=a` and `0` otherwise. Thus one-dimensional compression alone does not prohibit source-table interpolation: sums of products of these polynomials implement every finite operation and relation.

The corrected restriction concerns **admitted program resources and source-state addressing**, including any explicitly prohibited indicator bank. It cannot concern the existence of an unbounded polynomial outside the admitted language. Nor can a denotation-invariant test decide whether the author first consulted a table: the same denotation can have both a long table-derived expression and a short admitted expression.

The distinction is concrete even in the small executable affine profile. Three states can be assigned `(0,0)`, `(1,0)`, and `(0,1)`. Every unary table on these three states has an affine extension whose offset and matrix entries lie in `{-1,0,1}`: the offset is the image of the first state and the columns are the differences between the other output images and that offset. The two-coordinate profile admits these maps. The expression `(1−x−y,x,y)` would recover three indicator values on this triangle, but it is an extra program with an extra output coordinate, not a stored three-port bank. The anti-table theorem therefore means exactly the declared admission test plus the uniform non-collapse theorem below; it does not mean that every admitted small program lacks a possible lookup-table interpretation. For three affinely independent states, indicators are always affine functions, including in the rational order-three affine witness of §8. A rule forbidding even the existence of those affine indicators would exclude that witness.

### A compressed circuit cheat excluded by the stage budget

Dimension compression and the stored-port rule alone also do not suffice. Encode the three cyclic-selector states as `00`, `01`, and `10` in a two-coordinate Boolean grid, and extend the operation to all four grid points by making `11` absorbing. In integer code order `00,01,10,11`, its full table is

```
[[0,0,2,3],
 [0,1,1,3],
 [2,1,2,3],
 [3,3,3,3]].
```

The operation is commutative and idempotent on the **entire** four-point raw domain, and the three-state restriction is `T_hard`. Each of the two output bits has a Boolean disjunctive-normal-form expression: for every input pair making that bit 1, take the conjunction of its four positive/negative input literals, then disjoin those conjunctions. Conjunction/disjunction/complement are min/max/affine complement. Thus unbounded mixed circuits admit this explicit cheat although two stored coordinates are fewer than three source states and cannot form a three-port indicator bank. The one-min/max-stage policy excludes these programs. This example proves the need for the program restriction in addition to coordinate compression; it does not claim that every equational theory embeds in a raw domain of power-of-two cardinality. `theory_checks.py` verifies the full table, full-domain laws, and the DNF realization exactly.

### Class-inclusion correction

“Beyond Boolean coordinates” must not be read as a claim that the affine family includes every Boolean-product algebra. The two-state meet table is a minimal counterexample: it belongs to a single Boolean coordinate, but the affine parallelogram identity applied to its two distinct states would give `e(0)+e(1)=2e(0)`. Conversely, a three-state unary cycle has no separating observation into a two-state algebra: its image is an orbit whose cardinality divides three, so any image of cardinality at most two is a singleton. The rational order-three affine witness is therefore outside every direct product of two-state algebras. The two classes are incomparable. Their union is a proper extension of the Boolean class, and the uniform obstruction below survives that union for the earlier single-family Boolean grammars. A fixed finite pool suite also cannot include Boolean products of unbounded capacity. No such inclusion is claimed by this compiler.

### Theorem 1.4 — Bounded complete discovery and independent verification

Fix a finite set of image-coordinate descriptors and admitted native program denotations. Assume raw-domain term equality is decidable for every descriptor. For a finite explicit source, the following procedure is terminating and exact:

1. Enumerate every injection into every image-coordinate pool.
2. Enumerate every type-correct assignment of admitted programs to source symbols.
3. Check all operation tuples, all positive and negative relation tuples, and every supplied equation on the entire raw domain.
4. Retain the exact feasible cost vectors and their nondominated subset.

**Proof.** Each enumeration is finite. A retained candidate is a realization by the conditions checked in step 3. Every admitted realization has an enumerated injection and native-program assignment, so it is retained. Componentwise comparison computes exactly the nondominated vectors. A standalone verifier can reconstruct this finite universe instead of trusting a compiler's exclusions. ∎

This is a general theorem about finite native languages, not a domain-dispatched catalog. A profile interpreter branches on a native opcode with mathematical semantics; it never branches on a source symbol or probe name. Source-independent height bounds make rational pools finite. The raw domain can still be infinite, which is why the separate ambient-law procedure is necessary.

A relation-program search may identify two predicates that agree on every tuple of the descriptor's image pool, even if their values differ elsewhere in an infinite raw domain. This loses no feasible embedding or cost when relations appear only in the source tuple checks and carry the same declared cost. It is **observational equality on the image pool**, not an asserted identity of ambient predicates. The executable schema makes this distinction. Equations in this schema use operation terms, so this relation reduction cannot change their absorption.

### Product extension

If the policy also admits products, let an admissible observation preserve source operations and positive relation facts. A finite product strongly embeds the source exactly when observations separate every distinct state pair and reject every source-negative relation tuple. Necessity follows by projection to a separating coordinate. Sufficiency follows by selecting one observation per obligation. At most

\[
\binom{|A|}{2}+\sum_R(|A|^{\operatorname{arity}(R)}-|R_A|)
\]

observations suffice. This theorem applies to products with coordinatewise operations and conjunctive relations. It does not turn such products into a language that mixes coordinates.

## 2. A uniform three-state obstruction

Let `A={a,b,c}` and give it the binary operation

| w | a | b | c |
|---|---|---|---|
| a | a | a | c |
| b | a | b | b |
| c | c | b | c |

The supplied equations are commutativity and idempotence:

\[
w(x,y)=w(y,x),\qquad w(x,x)=x.
\]

Associativity fails:

\[
w(w(a,b),c)=c\ne a=w(a,w(b,c)).
\]

Call this finite theory `T_hard`. The name is explanatory only.

### Theorem 2.1 — Uniform obstruction for the declared primitive kinds

`T_hard` has no faithful Tier-A realization in any of the following classes:

* arbitrary matrix-affine binary maps over any field;
* literal coordinatewise min/max on products of chains;
* one coordinatewise min/max stage followed by one affine output map, when idempotence is required on an affinely spanning raw domain;
* normal-line Householder reflection with either argument convention;
* constant-free binary group words on the whole symmetric group `S_m`, `m≥2`;
* constants, projections, or a unary bijection applied to one selected argument.

These classes cover the executable operation primitives. The precise finite descriptors and extra admission restrictions are defined in `SCHEMA.md`.

**Matrix-affine proof.** If `F(x,y)=Mx+Ny+t`, then

\[
F(u,u)+F(v,v)=F(u,v)+F(v,u).
\]

Apply preservation with `u=e(a)`, `v=e(b)`. The hard table gives `e(a)+e(b)=2e(a)`, hence `e(a)=e(b)`, contradicting injectivity. No dimension bound, coefficient bound, or ambient-law argument is needed.

**Order proof.** Every fixed coordinate operation min or max is associative. Coordinatewise products and their induced subalgebras inherit associativity, contradicting the displayed source witness.

**Controlled-mixture proof.** Write `F(x,y)=B h(x,y)+t`, where each `h_j` is min or max of the matching input coordinates. Then `h(x,x)=x`. Ambient idempotence gives `Bx+t=x` on the raw domain. If that domain affinely spans `Q^d`, the equality of affine maps gives `B=I` and `t=0`. Therefore `F=h`, which is associative. The full grids used in the finite mixed profiles affinely span their coordinate spaces, so the same proof applies there. The argument also applies to a signed coordinate permutation after the min/max stage.

**Householder proof.** For a nonzero normal `x`, the map `[y]↦[H_x y]` is a bijection of rational lines and fixes `[x]`. Hence `H_x[y]=[x]` implies `[y]=[x]`. The hard table has an off-diagonal output equal to the reflecting input, which injectivity forbids. Commutativity supplies the same witness for the reversed argument convention.

**Group-word proof.** Fix a transposition `t∈S_m` and restrict both arguments to `{1,t}`. A constant-free group word, allowing inverses and repeated variables, becomes `x^r y^s` with exponents modulo two. Commutativity on this two-element subgroup forces `r=s`; idempotence forces `r+s=1`. These equations are inconsistent modulo two. Word-length restrictions only make the class smaller. This proof does not admit arbitrary noncentral group constants.

**Routed-unary proof.** Idempotence forces the selected unary map to be identity. Commutativity would then force the two independent arguments equal. Constants fail idempotence on a domain with more than one state. Projections are included in the same argument. ∎

### Minimality and exact scope

Three states are minimal for a commutative idempotent binary algebra that fails associativity: on two states, the sole off-diagonal value must be one of those states, giving one of the two chain semilattice operations. These are admitted order operations. This proves minimality of the displayed **uniform obstruction pattern**. It does not claim a classification of all other signatures with fewer states.

The theorem excludes every program in the stated mixed language, not just the programs tried for the positive probes. It therefore proves non-collapse independently of a finite search. It does not exclude additional mixed stages, arbitrary closure operations, arbitrary group constants in binary words, or arbitrary straightedge constructions. Such extensions require a new obstruction proof.

## 3. Universal rational matrix-affine forcing with relations

Let `A={0,…,n−1}`, put `V=Q^(n−1)`, and let `v_0=0`, `v_a=e_a` for `a≠0`. For an operation `f` of arity `k`, define

\[
c_f=v_{f(0,\ldots,0)},\qquad
T_{fi}v_a=v_{f(0,\ldots,a,\ldots,0)}-c_f.
\]

For every input tuple, form the residual

\[
r_{f,\mathbf a}=v_{f(\mathbf a)}-c_f-\sum_iT_{fi}v_{a_i}.
\]

Let `W` be the smallest subspace that contains all residuals and is invariant under every `T_fi`. Compute it by taking a rational row basis, adjoining the images of that basis under every `T_fi`, and repeating until rank stabilizes. There are at most `n−1` strict rank increases. Write `Q_A=V/W`, `z_a=v_a+W`, and use bars for the induced maps.

### Theorem 3.1 — Universal affine factorization and existence

The operations

\[
F_f(x_1,\ldots,x_k)=\bar c_f+\sum_i\bar T_{fi}x_i
\]

preserve the encoded state tables. Every rational matrix-affine realization factors on its affine span through the state assignment `a↦z_a`. Consequently a faithful rational matrix-affine realization exists in some finite dimension iff the `z_a` are pairwise distinct.

**Proof.** Invariance of `W` makes the induced matrices well-defined; the residual equations prove preservation. Given another realization `ρ`, translate by `ρ(0)` and define `L(v_a)=ρ(a)−ρ(0)`. Comparing one-variable slices gives `L T_fi=A_fi L`. Each residual is killed by `L`, and invariance then shows `W⊆ker L`. Thus `L` factors through `Q_A`. A pair already collapsed there cannot be separated by any realization. If no pair collapses, the displayed quotient realizes the source faithfully. ∎

### Theorem 3.2 — Relations by affine subspaces or rational polyhedra

For a relation `R` of arity `k`, define

\[
Z_R=\{(z_{a_1},\ldots,z_{a_k}):\mathbf a\in R_A\}
\subseteq Q_A^k.
\]

In addition to pairwise distinctness of the `z_a`, the exact conditions are:

1. **Affine-subspace relations:** for each source-negative tuple with vector `y`, require `y∉aff(Z_R)`.
2. **Arbitrary conjunctions of rational halfspaces:** require `y∉conv(Z_R)` for each such tuple.

An empty positive relation is interpreted by the false predicate. These tests are necessary and sufficient for some rational matrix-affine realization with those relation languages, with no dimension or coefficient bound.

**Necessity.** Every realization factors through an affine map from `Q_A`. Affine maps preserve affine combinations and convex combinations. An affine subspace containing all positive images also contains their affine hull; a convex set containing them contains their convex hull. Thus a negative tuple in the respective universal hull cannot be excluded by any realization.

**Affine sufficiency.** Interpret `R` by `aff(Z_R)` itself. A rational basis of its differences gives rational linear equations. The assumed negative-tuple tests prove reflection of `R`.

**Polyhedral sufficiency.** A finite rational convex hull admits rational separating halfspaces from each rational point outside it. Here is a direct construction. Choose a nearest point `q` in the compact convex hull to an excluded point `y`. Let `F` be the least face whose relative interior includes `q`. Then `q` is the orthogonal projection of `y` onto `aff(F)`: small movements in either direction along that affine span remain in the face, so the directional derivative of squared distance is zero. The face has rational vertices, so solving the rational normal equations shows `q` is rational. Minimality gives

\[
\langle q-y,z-q\rangle\ge0
\quad(z\in\operatorname{conv}(Z_R)),
\]

whereas the value at `z=y` is `−||q−y||²<0`. One such rational halfspace per excluded tuple yields the required conjunction. All finite source tuples are now classified exactly. ∎

These conditions have finite exact certificates. Affine-hull membership is witnessed by rational coefficients with sum one. Convex-hull membership uses the same coefficients with all coefficients nonnegative. A successful separator is witnessed by its rational normal and offset, checked against every positive tuple and the excluded tuple. A convex-membership witness may be restricted to at most `k dim(Q_A)+1` positive tuples: if more weights are nonzero, an affine dependence allows one to vary the weights while preserving their sum and weighted point until one weight vanishes; repeat.

For **one** halfspace, rather than an arbitrary conjunction, separate all positives from all negatives jointly. This is exactly feasibility of rational coefficients satisfying `ℓ(z)≥0` on positives and `ℓ(y)≤−1` on negatives. Any strict finite separation can be scaled to this normalization. The individual convex-hull tests alone are insufficient: `{0}` can be separated separately from `−1` and from `1`, but not from both by a single closed halfspace in a line.

For linear subspaces through a fixed origin, replace the affine hull by the linear span only when that origin is explicitly anchored. Arbitrary translations do not preserve the distinction between linear and affine subspaces. The affine theorem must not be silently reported as a theorem about a fixed origin.

If a relation is additionally required to be invariant under the operations, first check that its positive source tuples are closed under those operations. Their affine or convex hull is then invariant as well: the coordinatewise operation is jointly affine, and the Cartesian product of finite convex hulls is the convex hull of the Cartesian product of their vertex sets. No extra domain tag is required.

### Theorem 3.3 — Exact dimension formula

Let `N=dim(Q_A)`. The least rational affine dimension for affine-subspace relations is

\[
\min_U(N-\dim U),
\]

where `U` ranges over rational subspaces satisfying

\[
\bar T_{fi}U\subseteq U,\qquad z_a-z_b\notin U\ (a\ne b),
\]

and, for every negative relation tuple `y`,

\[
y\notin\operatorname{aff}(Z_R)+U^k.
\]

For rational-polyhedral relations replace `aff` by `conv`.

**Proof.** An affine realization on its affine span has a linear quotient map from `Q_A`; its kernel is invariant, avoids every state difference, and satisfies the displayed relation conditions by Theorem 3.2 applied after projection. Conversely, every such kernel gives a quotient realization and relation predicates by the same theorem. The affine dimension of that quotient is its codimension. ∎

This exact characterization does not assert a general finite-height bound on the optimizing rational subspace. The bounded compiler certifies minima under its enumerated policy, not an unproved unrestricted optimizer.

The source-basis quotient is also not automatically an admitted table-free profile. It is an independently verified unbounded forcing construction. The bounded carrier search must separately satisfy its coordinate-pool, program, dimension, and indicator-bank rules. A successful unbounded affine-existence ledger can therefore coexist with rejection by every bounded affine profile.

### Minimal counterexample to “universal rank is minimum”

Three states with the identity unary map have `W=0`, so universal dimension is two. They embed faithfully in the rational line as `{0,1,2}` with identity. The three-state involution with one fixed state also has a two-dimensional universal quotient but the one-dimensional realization `{-1,0,1}`. Two states cannot give such a gap: a faithful realization needs dimension at least one and the universal quotient has dimension at most one.

Relations can prevent dimensional compression. With three distinct states and a unary affine-subspace relation true on exactly two of them, a line is impossible: those two points affinely span the entire line. Three noncollinear rational points in a plane suffice. Thus the relation part cannot be omitted from minimum-dimension reasoning.

### Theorem 3.4 — Ambient affine absorption

Every source-valid supplied equation holds on all of `Q_A`, and on each invariant quotient used above.

**Proof.** A term in matrix-affine operations is jointly affine in its independent variables, even when a variable is repeated. The encoded states affinely span `Q_A`; their Cartesian powers affinely span the corresponding product. The difference of the two translated terms vanishes on every source tuple and is affine, so it vanishes everywhere. The same argument applies after quotienting. ∎

## 4. Scalar and matrix-affine separation

### Theorem 4.1 — Exact finite scalar-affine classification

Let a finite set `S⊂Q^d` have at least two points. If

\[
F(x_1,\ldots,x_k)=c+\sum_i\alpha_i x_i
\]

maps `S^k` into `S`, then it is constant, a projection, or the centroid reflection of one selected argument. All nontrivial reflected operations on the same `S` use the same involution. That involution has at most one fixed state. Conversely, any finite operation-only algebra satisfying this table condition has a faithful rational line realization.

**Proof.** If `α_i≠0`, each one-variable slice is injective on finite `S`, hence bijective. For `K=conv(S)`, that slice has `α_i K+t=K`. A linear functional of nonzero width on `K` gives `|α_i|=1`. If any coefficient is nonzero, a slice is onto, so `F(S^k)=S` and

\[
K=c+\sum_i\alpha_i K.
\]

Widths add under Minkowski sum; at most one coefficient is therefore nonzero. A translation preserving a finite set is zero, by averaging its elements. A map `x↦c−x` preserving `S` has `c=2m`, where `m` is the centroid, again by averaging. Its only possible fixed point is `m`. Conversely, assign distinct positive integers to one member of each two-cycle, their negatives to the other members, and zero to the possible fixed state. Constants and selected arguments then realize all tables. ∎

### Positive probe 1 — Three-state reflection

On `{-1,0,1}`, `u(x)=−x` absorbs `u(u(x))=x` on all `Q`. It cannot embed in a product of Boolean coordinates whose induced unary maps are identity or complement. A complement coordinate cannot receive the fixed state, and an identity coordinate identifies the swapped pair. Therefore every such product fails injectivity.

### Positive probe 2 — A minimal non-medial finite matrix-affine algebra

On `{0,1}²`, let

\[
F(x,y)=(x_2,y_1),\quad
M=\begin{pmatrix}0&1\\0&0\end{pmatrix},\quad
N=\begin{pmatrix}0&0\\1&0\end{pmatrix}.
\]

It is matrix-affine. Its medial expansions are `(b_1,c_2)` and `(c_1,b_2)`, so choose `a=c=d=(0,0)`, `b=(1,0)` to obtain unequal outputs. Any one-dimensional rational affine realization would be scalar-affine and hence medial by Theorem 4.1; two dimensions are sufficient and necessary.

Four states are minimal for a finite non-medial matrix-affine binary algebra. At most three points either lie on a line, where Theorem 4.1 applies, or are three affinely independent points. In the latter case two essential arguments would produce four outputs `p,p+u,p+v,p+u+v` with `u,v≠0`. If there are fewer than four distinct outputs, three are collinear; otherwise there are four. Neither fits three affinely independent points. Thus at most one argument is essential, and such a binary operation is medial.

### Two useful unbounded affine obstructions

Literal multiplication of a nontrivial finite group is never a rational matrix-affine binary operation. Encode the identity by zero. The two identity laws force `c=0` and both coefficient maps to be identity on the difference span, so multiplication would be addition in `Q^d`. A finite additive subgroup is trivial because a nonzero vector has infinitely many distinct integer multiples.

The three-state dihedral quandle `f(a,b)=2a−b mod 3` is also impossible over rational matrix-affine coordinates. With `z_0=0`, the one-variable slices give `Pz_1=Qz_1=z_2` and `Pz_2=Qz_2=z_1`. Diagonal table entries give `z_1=2z_2` and `z_2=2z_1`, hence both vectors vanish. This is an exact universal-quotient collapse, although the normal-line realization below exists.

## 5. Rational Euclidean and normal-line forcing

### Theorem 5.1 — Exact rational Gram criterion

A proposed Gram matrix for rational vectors in standard `Q^d` is valid exactly when it is symmetric and has a rational factor `X` with at most `d` columns such that `G=XXᵀ`. Positive semidefiniteness is necessary. For real vectors, it is also sufficient with least dimension `rank G`. For rational standard-coordinate dimension it is not sufficient at that rank.

**Proof.** A vector matrix gives the factor directly. Conversely the rows of the factor realize the Gram entries. Over the reals, diagonalization or exact `LDLᵀ` with square roots constructs a rank-sized factor. Over the rationals, the extra factorization requirement cannot be discarded. For example `G=[2]` has rank one but no one-column rational factor, because a reduced fraction squaring to two would have both numerator and denominator even. It has a two-column factor `(1,1)`. Likewise `[[2,1],[1,2]]` has determinant three, so a two-column rational factor would have rational determinant whose square is three; a three-column factor is given by rows `(1,1,0)` and `(1,0,1)`. ∎

Every rational positive semidefinite matrix has a rational factor in some finite standard-coordinate dimension. Rational elimination gives positive diagonal entries `a/b` in an `LDLᵀ` factor, with positive integers `a,b`. The number `a/b` is a sum of `ab` copies of `(1/b)²`. Use those rational coordinates separately for each positive diagonal entry and apply the rational `L` factor. This construction gives a finite bound from the diagonal entries and does not require square roots.

A rational vector `v` with `vᵀGv<0` is an exact non-PSD obstruction. Exact elimination either constructs a rational `LDLᵀ` factor or yields such a witness: a negative diagonal is immediate; a zero diagonal with a nonzero off-diagonal entry gives a negative value on a suitable rational combination of the two coordinate vectors; a negative witness for a Schur complement lifts by the rational block-elimination change of coordinates.

### Theorem 5.2 — Unary isometries and prescribed Gram data

For a finite source with unary operations only, some faithful rational Euclidean isometry realization exists iff every unary table is bijective. For prescribed centered rational Gram data `G`, the exact additional requirements are PSD, strictly positive squared distances between distinct states, and `P G Pᵀ=G` for every unary permutation matrix `P`, together with a rational factor in the required standard-coordinate dimension.

**Proof.** An isometry is injective, so its restriction to a finite invariant set is a permutation. Conversely, assign distinct standard vectors to source states and apply the source permutations by coordinate routing. This proves unrestricted existence; that construction need not satisfy the anti-indicator admission policy. For prescribed Gram data, invariance is necessary. It is sufficient because the state permutation induces an inner-product-preserving rational linear map on the span of the rows of a rational factor. Relations among those rows are preserved: a vector relation has zero norm, which Gram invariance preserves. Extend the map by identity on the orthogonal complement, using rational orthogonal projection onto the rational span. ∎

For a nonidentity unary involution to act as one hyperplane reflection on that span, additionally require

\[
\operatorname{rank}((P-I)G(P-I)^T)=1.
\]

An orthogonal involution splits into its `+1` and `−1` eigenspaces; this rank is the dimension of the latter. Rank one therefore gives exactly a hyperplane reflection, with a rational normal chosen as any nonzero moved state difference. Rank zero means identity on the state span; a genuine ambient reflection can then be obtained only by adding an unused orthogonal direction. Point reflections, single hyperplane reflections, and products of reflections are distinct primitive roles.

### Theorem 5.3 — Exact normal-line Householder conditions

Use the convention

\[
[x]\triangleright[y]=[H_x y],\qquad
H_x=I-2xx^T/(x^Tx),
\]

on nonzero rational vectors modulo nonzero rational scaling. An opaque binary table `f` admits a faithful realization by these normal lines in standard `Q^d` iff there is a rational matrix `G` and a rational factor with at most `d` columns satisfying:

\[
G=G^T=XX^T,\qquad G_{aa}>0,
\]

\[
G_{aa}G_{bb}-G_{ab}^2>0\quad(a\ne b),
\]

and, for `c=f(a,b)`,

\[
G_{aa}^2G_{bb}G_{cc}
 =(G_{aa}G_{bc}-2G_{ab}G_{ac})^2.
\]

**Proof.** The first two lines say that vectors are nonzero and no two determine the same line. The last equation is equality in the squared Cauchy inequality for `H_x y` and the proposed output vector. Since the former has squared norm `G_bb`, equality says precisely that the two nonzero vectors are proportional. The proportionality factor is

\[
\frac{G_{aa}G_{bc}-2G_{ab}G_{ac}}{G_{aa}G_{cc}},
\]

which is rational and nonzero. Thus equality of real lines here is equality of rational projective points. Conversely every realization gives exactly these equations by expanding inner products. ∎

If arbitrary finite rational standard-coordinate dimension is allowed, replace the supplied factor by rational PSD using Theorem 5.1's finite construction. A finite polynomial/PSD characterization is not a claim of general rational quantifier elimination. The executable height and dimension bounds make its actual search finite.

### Ambient reflection laws and their verification

On rational lines, `x▷x=x`, `x▷(x▷y)=y`, and

\[
x\triangleright(y\triangleright z)
 =(x\triangleright y)\triangleright(x\triangleright z)
\]

hold on the whole raw domain. The first two follow from `H_x x=−x` and `H_x²=I`. The third follows from

\[
H_{H_x y}=H_x H_y H_x^{-1}.
\]

For arbitrary supplied equations use the polynomial vector operation

\[
\mathcal R(X,Y)=\langle X,X\rangle Y-2\langle X,Y\rangle X.
\]

It never yields zero from nonzero real vectors, since its squared norm is `||X||⁴||Y||²`. Substitute it recursively into terms. Two line-valued terms agree globally exactly when every `2×2` cross-minor of their polynomial coordinate vectors is the zero polynomial. The converse uses density of rational assignments: a nonzero rational polynomial cannot vanish on every rational grid. More explicitly, if its degree in each scalar variable is at most `D`, the grid `{1,…,D+1}` in each variable includes a nonzero evaluation, by repeated univariate interpolation. All input vectors on that grid are nonzero.

Checking only the finite image would be unsound. The three-state dihedral quandle is medial, but the full rational normal-line space in dimension three is not. Take

\[
a=(0,0,1),\ b=(0,1,0),\ c=(1,0,1),\ d=(0,1,1).
\]

The two medial sides are `[1,1,0]` and `[1,−1,0]`. These are distinct rational lines. A supplied medial law must therefore eliminate this full ambient descriptor, even if every source-table tuple satisfies it.

### Positive probe 3 — A genuinely three-dimensional rational normal-line realization

The lines generated by

\[
(1,-1,0),\quad(0,1,-1),\quad(1,0,-1)
\]

are closed under normal-line reflection. Reflection at one fixes it and interchanges the other two. Distinct such permutations compose to order three. No state-indexed branch occurs in the formula.

The least standard rational Euclidean dimension for this three-line quandle is three. Dimension one supplies only one line. In dimension two, the product of the reflections at two distinct encoded lines would be a rational rotation with nontrivial projective order three. Write it as `[[a,−b],[b,a]]`, where `a²+b²=1`. Its third power is scalar, so its nontrivial projective order forces eigenvalues with quadratic polynomial `t²+t+1` or `t²−t+1`. Thus `2a=±1`, giving `b²=3/4`, impossible for rational `b`. The displayed rational three-dimensional realization attains the bound. Its vector span has rank two; the arithmetic distinction between rank and standard rational coordinates is essential.

## 6. Multi-level order, lattice, permutation, and incidence forcing

### Theorem 6.1 — Exact order dimension

A finite poset embeds with its order interpreted by coordinatewise chain order in `d` coordinates iff its order is the intersection of `d` linear extensions. Consequently its least number of arbitrary finite chain coordinates is its order dimension.

**Proof.** Assign each state its rank in each of the linear extensions. Conversely, start with an order embedding and sort states by each coordinate, resolving ties with one fixed linear extension of the source order. Each resulting order extends the source. If `x` is not below `y`, some coordinate has `h(x)>h(y)`, so that linear extension excludes the proposed comparison. Their intersection is therefore exactly the source order. ∎

This is a finite exact optimization: enumerate linear extensions and choose a smallest family reversing every ordered incomparable pair. With cardinality bounds on the coordinate chains, enumerate isotone maps to those bounded chains instead. The same separation obligations give an exact Pareto optimization over coordinate counts and alphabet cardinalities.

### Theorem 6.2 — Exact literal meet/join criterion

A finite lattice embeds with its meet and join interpreted by coordinatewise min and max on chains iff it is distributive.

**Proof.** The two distributive identities hold in every chain, hence in every product and sublattice. Conversely, in a finite distributive lattice every state is the join of the nonzero join-irreducibles below it, by induction down the finite order. A join-irreducible `j` is join-prime: if `j≤x∨y`, distributivity gives `j=(j∧x)∨(j∧y)`, so `j≤x` or `j≤y`. Therefore the coordinates `1[j≤x]` preserve meet and join and separate states. This proves unrestricted existence, while admission of these source-indexed coordinates remains a separate budget question. ∎

The five-state diamond with three distinct atoms gives an explicit obstruction: for distinct atoms `a,b,c`, `a∧(b∨c)=a`, whereas `(a∧b)∨(a∧c)=0`. This does not obstruct a realization using an arbitrary closure map after union, because that is a richer operation grammar.

For the chain with `m` states, one `m`-valued coordinate suffices, whereas a literal Boolean product needs exactly `m−1` coordinates. A strict chain in `{0,1}^d` can increase each coordinate at most once, so its length is at most `d+1`; the cumulative-bit embedding attains the bound.

### Theorem 6.3 — Literal permutation groups and their least degree

A finite algebra with binary multiplication, identity, and inverse embeds by literal permutation composition, identity permutation, and inversion iff it is a group. If its group is `G`, its least faithful permutation degree is

\[
\mu(G)=\min\left\{\sum_i[G:H_i]:
 \bigcap_i\operatorname{core}_G(H_i)=\{1\}\right\}.
\]

**Proof.** Necessity is inheritance of the group axioms. The regular action `g:x↦gx` proves sufficiency. Every finite action decomposes into orbits, and an orbit with chosen point is isomorphic to the coset action `G/H` for its stabilizer `H`. The kernel of that coset action is `⋂_{g∈G}gHg⁻¹=core_G(H)`. The disjoint union is faithful exactly when those kernels intersect trivially. Conversely, every such family of subgroups supplies a faithful action of the displayed degree. ∎

This formula is finite-table decidable by enumerating subgroups; it does not rely on recognizing a group name. A nonbijective unary table excludes every permutation action with that operand role. A three-cycle cannot act through any product of `S_2` because every element of that product squares to identity. `C_3` and `S_3` both have faithful degree three: a three-cycle and a transposition on three points generate the required actions, while `S_2` has only two elements and no element of order three.

Additional source equations require an ambient check. A cyclic subgroup of `S_3` is abelian, but the whole raw domain `S_3` is not. For the unary primitive `u(x)=g x` with `g` of order three, `u³(x)=x` does hold on all `S_3`. A law about literal binary multiplication must instead be checked on its declared raw group.

### Theorem 6.4 — Projective incidence conditions

For a fixed field and dimension, assign each state a nonzero vector modulo nonzero scaling. Distinctness is nonvanishing of some `2×2` minor for each pair. Collinearity of a triple is vanishing of all `3×3` minors; noncollinearity requires at least one nonzero minor. These conditions exactly characterize the specified incidence relation, including repeated-point tuples.

Over a fixed finite prime field the whole projective domain is finite, so assignment search is exact without a coordinate-height bound. Over `Q`, these are exact rational polynomial conditions; a fixed height bound yields a finite complete search. No negative result from that search is an unrestricted non-realizability theorem over `Q`.

As an explicit field-sensitive obstruction, prescribe seven distinct points and the triples `ABD`, `ACE`, `BCF`, `CDG`, `BEG`, `AFG`, and `DEF` as collinear, with `ABC` noncollinear and the other source incidences reflected exactly. Normalize the first two incidences to `D=A+B` and `E=A+C` by rescaling the basis vectors; their coefficients are nonzero because the points are distinct. The two incidences `CDG` and `BEG` force `G=A+B+C`: in the basis `A,B,C`, their coordinate patterns are `(u,u,v)` and `(t,s,t)`, so all three coordinates agree and are nonzero. Then `BCF` and `AFG` force `F=B+C`. The remaining incidence among `D,E,F` forces

\[
\det\begin{pmatrix}1&1&0\\1&0&1\\0&1&1\end{pmatrix}=-2=0.
\]

Thus it fails over `Q` and every field of characteristic different from two, and the seven nonzero vectors in `F_2³` realize it. Both positive and negative incidences are needed: positive collinearities alone allow all points on one projective line.

## 7. Controlled mixtures and exact single-family separation

On the full native finite chain `C_2={0,1}`,

\[
\operatorname{NAND}(x,y)=1-\min(x,y).
\]

This program uses one order stage and one affine complement. It has no source-row tests, and it satisfies every supplied equation that is true on that complete native two-point domain.

NAND cannot be any rational matrix-affine binary map on distinct encoded states: the parallelogram identity compares table outputs and collapses the two states. It cannot be a coordinatewise monotone chain polynomial on a two-state quotient, because both NAND and the relabeled NOR decrease from equal lower to equal upper arguments. It cannot be a bijective unary routing of one argument, since it depends on both. Under literal group multiplication it fails associativity. The exact word and permutation profiles are determined by their admitted programs, and a finite exhaustive exclusion is the relevant certificate for any additional permitted words.

For a finite policy, define `F_single(A)` as the union of the admitted single-family realization sets, and `F_mixed(A)` as the admitted mixed set. The exact mixed-only criterion is

\[
F_{\mathrm{single}}(A)=\varnothing,
\qquad F_{\mathrm{mixed}}(A)\ne\varnothing.
\]

The bounded completeness theorem makes both sides decidable and independently checkable. This criterion remains valid when the individual families overlap; it makes no false assertion that geometric families are disjoint. The uniform obstruction `T_hard` proves that the controlled mixture has not collapsed to all finite tables.

If NAND is instead interpreted on `[0,1]` or all `Q`, an arbitrary Boolean identity need not be absorbed. In particular `max(x,1−x)=1` fails at `x=1/2`. Every certificate must name the raw domain used for its law claim.

## 8. Non-scalarized costs and genuine trade-offs

### Theorem 8.1 — Finite Pareto completeness

Let each admitted realization have a vector of nonnegative resource costs, a primitive-family set, and an absorbed-law set. Use componentwise comparison for numeric costs, inclusion for required primitive families, and reverse inclusion for absorbed laws. A realization dominates another only when it is no worse on every declared axis and strictly better on at least one.

For a finite admission policy, the complete frontier consists exactly of feasible vectors with no feasible strict dominator. It can be checked by finite enumeration independently of the search order. If only a profile minimum is emitted, that is complete only for an explicitly ordered within-profile cost, or after all within-profile incomparable minima have been retained. A single scalar score cannot replace a requested partial order without changing the question.

**Proof.** The definition gives a finite strict partial order after equal vectors are identified. Every dominated vector has a chain of strict improvements ending at a nondominated vector. Testing all feasible vectors against all others is therefore exact. The same argument applies to antichains accumulated during finite search. ∎

Required equations are absorbed by every admitted candidate. Their law-set coordinate is therefore constant unless the schema also distinguishes optional source-valid equations whose ambient absorption is reported separately. An implementation must not manufacture trade-offs by silently dropping required laws.

The executable cost is the four-vector

\[
(\text{storage width},\ \text{image-coordinate alphabet bound},\
 \text{charged arithmetic},\ \text{grammar-family count}).
\]

The final coordinate is two for the controlled mixed profile and one for a single profile family. Storage width means scalar-coordinate count for numeric spaces, homogeneous-coordinate count for projective values, and strand count for permutation values. It is not asserted to be topological dimension, projective dimension, or affine rank of the finite encoded points. The second coordinate is the fixed permitted scalar-entry alphabet of the image pool, not the cardinality of an infinite raw domain and not the number of levels actually used by one chosen embedding. Arithmetic charges are specified by the schema's primitive descriptors. Every requested law is mandatory, so the absorbed-law set is fixed in this executable optimization. The general partial-order framework above explains how further axes could be added; the implementation does not claim that it has optimized unimplemented axes.

For each fixed executable profile, storage width, alphabet bound, and grammar-family count are constant. Only arithmetic varies. Its least-arithmetic realization therefore dominates every higher-arithmetic realization in that same profile. Retaining one verified witness of the least arithmetic per feasible profile and comparing those profile vectors gives the exact frontier for this declared cost. It need not enumerate every coordinate assignment or every program with the same cost.

### Chain witness

For a three-element chain with meet, join, and order, the resource pairs `(coordinate count, largest coordinate alphabet)` are `(1,3)` and `(2,2)` for the native chain and its least Boolean product. These are incomparable. If the chosen resources instead include coordinate count and total binary storage, the comparison changes; no resource order is canonical before it is stated.

### Cross-family witness

The rational matrix

\[
A=\begin{pmatrix}0&-1\\1&-1\end{pmatrix}
\]

has order three and cycles `(1,0)`, `(0,1)`, and `(-1,-1)`. No nontrivial finite order-three affine action exists in rational dimension one: its scalar coefficient would satisfy `a³=1`, hence `a=1`, and a nonzero translation has infinite order. Thus rational affine dimension two is least.

A standard rational Euclidean realization uses cyclic coordinate routing in dimension three, for example on the orbit of `(1,0,−1)`. This encoding is not a source-element indicator bank. No nonidentity order-three element exists in `O(2,Q)`: write a plane rotation as `[[a,−b],[b,a]]`, obtain `2a=−1` from `t²+t+1`, and then `b²=3/4`. Hence standard rational Euclidean dimension three is least.

The affine program uses scalar addition; the Euclidean program only routes coordinates. With independent axes for standard-coordinate dimension and arithmetic, the witnesses have costs `(2,positive)` and `(3,0)` and are incomparable; both use the same ternary image alphabet and a single family in the executable policy. A two-dimensional zero-addition signed routing cannot have order three, since its underlying permutation has order at most two and its sign factors have order at most two. This proves that the displayed trade-off is structural, not a change in notation. The executable affine charge additionally counts the sign and offset operations stated in its schema; that preserves the strict positive-versus-zero comparison. Allowing a general rational Gram form changes the coordinate convention and removes the standard-metric lower bound; that policy is a different cost problem.

The same source also has a permutation realization by left multiplication by a three-cycle. The permutation and Euclidean witnesses have storage width three, ternary scalar entries, and zero charged arithmetic. Both can therefore survive as distinct profile witnesses of the same nondominated cost. A different theoretical cost could compare finite raw-group cardinality with an infinite rational raw domain, but that is not the executable image-alphabet axis.

## 9. Certificate soundness and trust boundary

The executable grammar, exact JSON types, relation atoms, canonicalization, and profile costs are specified in `SCHEMA.md`. They are part of the finite mathematical policy, not inferred from a probe name. `engine.py` discovers candidates; the standalone `checker.py` reconstructs the admitted candidates and checks every claimed exclusion and frontier entry against that policy.

The verifier must independently establish the following semantic facts:

1. The source is the intended finite specification, including every relation and supplied equation.
2. Encoded states are distinct under the descriptor's equality, including projective normalization.
3. Every program satisfies the declared resource and opcode restrictions.
4. Every operation tuple is preserved and every relation tuple is reflected as well as preserved.
5. Every Tier-A claim is proved on the whole raw domain by its stated procedure.
6. Every bounded exclusion exhausts the actual admissible search space.
7. The frontier is exactly the nondominated set under the schema's resource order.

A certificate that includes its own source proves facts about that source; it does not authenticate which source the user intended. Verification against a separately supplied original specification establishes that binding. A source hash only binds the bytes or canonical semantic data specified by the hash convention.

Rational matrices and Gram factors permit direct exact verification. A negative quadratic value, affine dependence, barycentric dependence, source identity witness, or exhaustive bounded obstruction is a finite checkable reason for exclusion. “No candidate found before a timeout” is not such a reason. Resource exhaustion must not be converted to impossibility.

The freeze manifest establishes equality of specified file bytes. Construction of two holdouts after that freeze and replay on attempt one establish the documented test chronology. Hashes alone are not an external timestamp or a cryptographic proof that no person knew the held-out mathematical structures.

## 10. Resolution ledger

| Issue | Exact resolution |
|---|---|
| Two-state Boolean coordinate ceiling | Broken by native three-state reflection, non-medial four-state matrix-affine geometry, rational three-line Householder geometry, higher-order actions, multi-level chains, and projective incidence. |
| Absolute semantic ban on all indicators | Refuted at two states; corrected to an explicit bounded-program and addressing policy. |
| Dimension compression alone as an anti-table proof | Refuted by rational polynomial indicators in any injective finite encoding. |
| Non-collapse across the declared single and mixed primitives | Three-state `T_hard`, with a proof for every primitive kind. |
| Universal affine quotient with operations and relations | Exact factorization plus affine/convex hull separation. |
| Universal quotient rank equals least dimension | False at three states; corrected invariant-kernel optimization. |
| Rational PSD rank equals standard rational Euclidean dimension | False already for `G=[2]`; exact rational factor condition supplied. |
| Reflection-quandle feasibility | Exact rational Gram conditions, projective equality, and independent ambient polynomial law checking. |
| Order/lattice and permutation forcing | Exact order dimension, distributive min/max criterion, and subgroup-core formula for faithful degree. |
| Controlled mixed success versus single-family failures | Exact set-theoretic criterion with complete bounded enumeration; NAND supplies the small positive mixture. |
| Unique best multi-point geometry | Replaced by the declared Pareto partial order, with chain and order-three action trade-offs. |
| Unrestricted rational completeness from bounded search | Explicitly not inferred; every negative certificate names its bound. |

The resulting claims are complete at their stated quantifiers. The finite compiler's correctness is a claim about the full declared grammar, while the unbounded forcing theorems and counterexamples specify exactly which stronger conclusions follow independently.

## 11. Provenance and algorithmic reference

The commit-pinned project context is [the framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/docs/framework.md), [Q97](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q97.md), [Q98](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q98.md), and [the earlier Boolean schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/tools/engines/carrier_discovery/SCHEMA.md). Q97 supplies the starting universal-operation quotient and the grammar-relative distinction; the proofs above state the extensions and corrections independently.

The exact phase-I convex-membership solver uses the least-index entering variable and, among minimum-ratio ties, the least-index leaving basic variable. Finiteness is Bland's rule: Robert G. Bland, [“New Finite Pivoting Rules for the Simplex Method”](https://doi.org/10.1287/moor.2.2.103), *Mathematics of Operations Research* **2**(2), 103–107 (1977). The [original paper](https://people.ohio.edu/melkonia/math4620/bland.pdf) gives the finite-pivot theorem. With m true homogenized columns and d artificial columns, there are at most `binomial(m+d,d)` distinct bases. The standalone verifier does not rely on trusting the simplex execution: it checks every returned convex combination or separating affine form by rational arithmetic.
