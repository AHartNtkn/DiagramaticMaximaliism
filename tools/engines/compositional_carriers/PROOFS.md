# Exact compositional discovery: theorems and declared scope

This document separates three questions that have different answers:

1. Does a finite algebra or relational specification embed faithfully through the proposed quotient maps?
2. Do the resulting finite maps and predicates admit the declared geometric formulas?
3. Is a candidate optimal within the explicitly declared construction catalogue?

The first question has exact structural criteria independent of any geometric family. The second depends on a typed grammar. The third depends both on that grammar and on which embeddings the construction catalogue permits. A negative answer to the third question is not a nonexistence theorem about every possible embedding into a medium bearing the same family name.

## 1. Specification and interpretation conventions

Let the finite nonempty sort sets be \(A_s\). Every operation symbol has a specified list of input sorts and one output sort; its table denotes a total function. A relation symbol denotes a subset of a specified Cartesian product. Symbols and element identifiers have no mathematical interpretation beyond those tables.

For each sort \(s\), a carrier is an injective map

\[
\phi_s:A_s\longrightarrow M_s.
\]

A native interpretation of \(f:\prod_i A_{s_i}\to A_t\) is an admitted term \(F:\prod_i M_{s_i}\to M_t\) satisfying

\[
F(\phi_{s_1}(a_1),\ldots,\phi_{s_r}(a_r))
=\phi_t(f(a_1,\ldots,a_r))
\tag{1}
\]

on every input tuple. A native interpretation of a relation \(R\) is an admitted predicate \(P\) satisfying

\[
R(\mathbf a)\quad\Longleftrightarrow\quad
P(\phi_{s_1}(a_1),\ldots,\phi_{s_r}(a_r))
\tag{2}
\]

on every input tuple, including tuples outside \(R\). Preservation in only the forward direction does not establish (2).

These assertions concern the embedded finite sets. They do not assert that an ambient formula has the intended semantics on every ambient point. If the embedding is subdirect, its image condition must be retained when ambient tuples are manipulated.

An unabsorbed law remains an explicitly recorded finite table or relation. Faithfulness of the complete specification can therefore coexist with a failed native interpretation. The number of absorbed laws counts signature-level equations (1) and equivalences (2), not individual table cells.

## 2. Algebraic quotients and separating families

A many-sorted congruence is a tuple of equivalence relations \(\theta=(\theta_s)_s\) such that every operation \(f:\prod_i A_{s_i}\to A_t\) satisfies

\[
\bigwedge_i a_i\mathrel{\theta_{s_i}}b_i
\quad\Longrightarrow\quad
f(\mathbf a)\mathrel{\theta_t}f(\mathbf b).
\tag{3}
\]

When congruences are computed using only within-sort operations, (3) has not yet been checked for cross-sort operations. These are local congruences, and cross-sort compatibility remains a separate obligation.

For a congruence \(\theta^j\), let \(q_{s,j}:A_s\to A_s/\theta^j_s\) be the quotient map. A family is separating on sort \(s\) when

\[
\bigcap_j\theta^j_s=\Delta_{A_s}.
\tag{4}
\]

### Theorem 1: heterogeneous subdirect lifting

Suppose (3) holds for every operation and every selected quotient, and (4) holds on every sort. Suppose each quotient admits an injective carrier

\[
\psi_{s,j}:A_s/\theta^j_s\hookrightarrow M_{s,j}
\]

with native interpretations of its quotient operations. Then

\[
\Phi_s(a)=(\psi_{s,j}(q_{s,j}(a)))_j
\tag{5}
\]

is injective, and coordinatewise application of the quotient operation interpretations satisfies (1).

Conversely, if every \(\psi_{s,j}\) is injective, injectivity of (5) implies (4). Existence of an operation on the quotient sets making the quotient diagrams commute implies (3).

**Proof.** Equality of the two vectors in (5), together with injectivity of each \(\psi_{s,j}\), is equivalent to \(a\mathrel{\theta^j_s}b\) for every \(j\). By (4), this is equivalent to \(a=b\). Equation (3) makes each quotient operation well-defined. Applying the quotient operation and then its native interpretation establishes (1) in every coordinate. For the converses, reverse the equality argument, and apply quotient commutation to equivalent input tuples. ∎

No step requires the media \(M_{s,j}\) to belong to the same family. The heterogeneity issue arises when choosing the native interpretations and cross-family formulas, not in this embedding proof.

### Corollary 1.1: directness

For one sort, the map \(q:A\to\prod_j A/\theta_j\) is an isomorphism onto the full product exactly when it is separating and surjective. For finite sets, under separation, surjectivity is equivalent to

\[
|A|=\prod_j|A/\theta_j|.
\]

Without this equality, the construction is a subdirect embedding: each individual coordinate projection is onto, while the joint image is a proper subset of the product. This distinction cannot be inferred from separation alone.

### Corollary 1.2: exact fiber products

For two congruences \(\theta,\eta\), set \(\zeta=\theta\vee\eta\). The quotient maps from \(A/\theta\) and \(A/\eta\) to \(A/\zeta\) define the fiber product

\[
P=\{([a]_\theta,[b]_\eta):[a]_\zeta=[b]_\zeta\}.
\]

If \(\theta\cap\eta=\Delta\), the natural map \(A\to P\) is an isomorphism precisely when

\[
\theta\circ\eta=\theta\vee\eta.
\tag{6}
\]

Indeed, a compatible pair \(([a]_\theta,[b]_\eta)\) has a preimage exactly when some \(c\) satisfies \(a\mathrel\theta c\mathrel\eta b\). Since the right-hand side of (6) is symmetric, (6) also implies \(\eta\circ\theta=\theta\vee\eta\). Thus the two congruences permute. This is the precise additional condition for the binary quotient fiber product; a separating pair by itself is insufficient.

## 3. Exact congruence and SI analysis

For a finite algebra, the principal congruence \(\operatorname{Cg}(a,b)\) is the least operation-compatible equivalence relation identifying \(a\) and \(b\). It can be computed by starting with that identification, taking equivalence closure, and repeatedly adding output identifications forced by the operation tables. Termination follows because each nontrivial iteration strictly coarsens a partition of a finite set. The final relation is compatible by the stopping condition and is contained in every congruence identifying \(a,b\), by induction over the additions.

### Proposition 2: complete congruence enumeration by joins

Every congruence \(\theta\) satisfies

\[
\theta=\bigvee_{(a,b)\in\theta}\operatorname{Cg}(a,b).
\tag{7}
\]

The right side is contained in \(\theta\) by minimality of each principal congruence. It identifies every pair already identified by \(\theta\), establishing the reverse inclusion. Consequently closure of the finite set of principal congruences under joins enumerates the entire congruence lattice. The number of congruences can itself be large; this argument is not a polynomial bound on complete enumeration.

A finite nontrivial algebra is subdirect-irreducible (SI) when its nonzero congruences have a nonzero intersection, equivalently when it has a unique least nonzero congruence. Quotient congruences of \(A/\theta\) correspond exactly to congruences of \(A\) above \(\theta\), by inverse image and quotient. Thus \(A/\theta\) is SI precisely when the interval \([\theta,\nabla]\) has a unique least member strictly above \(\theta\).

### Proposition 3: existence of a separating SI family

For every distinct \(a,b\), choose a congruence \(\theta\) maximal among those that do not identify \(a,b\). Such a choice exists because the congruence lattice is finite and includes \(\Delta\). If \(\theta=\alpha\cap\beta\) with \(\alpha,\beta>\theta\), maximality forces both \(\alpha\) and \(\beta\) to identify \(a,b\), a contradiction. Hence \(\theta\) is meet-irreducible. In a finite lattice, a proper meet-irreducible element has one cover: two distinct covers would have meet equal to the original element; conversely, a unique cover lies below every strictly larger element. The quotient is therefore SI. Taking these choices over all distinct pairs yields a separating SI family. ∎

This theorem concerns operations. It asserts neither that relations reconstruct from their quotient projections nor that cross-sort maps respect congruences computed without those maps.

## 4. Exact relational lifting boundary

Let \(R\subseteq X=\prod_{i=1}^r A_{s_i}\). Let \(Q_j:X\to X_j\) be any declared tuple projection, including products of sort quotient maps. Define the projected relation \(R_j=Q_j[R]\), and define its factorwise reconstruction by

\[
\operatorname{cl}_{Q}(R)=\bigcap_jQ_j^{-1}(R_j).
\tag{8}
\]

### Theorem 4: necessary and sufficient relational criterion

The following statements are equivalent:

1. Membership in \(R\) is exactly the conjunction of membership in the projected relations \(R_j\).
2. \(R=\operatorname{cl}_Q(R)\).
3. For every \(x\notin R\), some \(j\) satisfies \(Q_j(x)\notin Q_j[R]\).

**Proof.** By construction, \(R\subseteq Q_j^{-1}(Q_j[R])\) for every \(j\), so the only possible error is a false positive. Such a false positive is exactly an \(x\notin R\) whose projection belongs to every \(Q_j[R]\). Negating that statement gives item 3 and proves all equivalences. ∎

A counterexample certificate is a tuple \(x\notin R\), together with, for every \(j\), a tuple \(r_j\in R\) satisfying \(Q_j(r_j)=Q_j(x)\). The witnesses \(r_j\) may be different tuples. Treating them as one tuple is the invalid inference that creates the lifting error.

Injectivity of the joint map \(Q=(Q_j)_j\) does imply

\[
x\in R\quad\Longleftrightarrow\quad Q(x)\in Q[R].
\tag{9}
\]

Equation (9) is faithful joint transport. It does not imply (8): the single relation \(Q[R]\) retains the correlation among coordinates, whereas the separate relations \(Q_j[R]\) need not do so.

If a projection is refined, the closure in (8) can only shrink. Adding the identity projection makes (8) exact. These facts guarantee a structural repair, but they do not guarantee a compact native predicate after repair.

### Minimal counterexample

Take the three-element chain

\[
A=\{0<1<2\},\qquad m=\min,\quad j=\max.
\]

The equivalence relations

\[
\theta=\{\{0,1\},\{2\}\},\qquad
\eta=\{\{0\},\{1,2\}\}
\]

are congruences: identifying consecutive values in a chain preserves both minimum and maximum. Their intersection is diagonal. Each quotient is the two-element chain and hence SI, because its only congruences are diagonal and universal.

Let the unary relation be \(R=\{0,2\}\). Both projected relations equal the entire two-element quotient. Consequently

\[
\operatorname{cl}_{\{q_\theta,q_\eta\}}(R)=A\ne R.
\]

The false positive is \(1\). In the first quotient it agrees with \(0\in R\); in the second it agrees with \(2\in R\). The joint quotient map is nevertheless injective, with image \(\{(0,0),(0,1),(1,1)\}\).

This is minimal in source cardinality among examples with only proper quotients and a separating family. On a two-element set every proper quotient is a singleton, so any family of proper quotients fails to separate. The minimality assertion does not concern arbitrary projections of variables in a higher-arity relation; it concerns quotient projections of this one finite algebra.

## 5. Exact cross-sort descent boundary

Let \(f:X\to Y\), let \(p:X\to U\) be a selected input projection, and let \(q:Y\to V\) be a selected output projection. The sets \(U,V\) can be replaced by their images, so no surjectivity assumption is needed.

### Theorem 5: kernel inclusion

There exists a function \(\bar f:p[X]\to V\) satisfying

\[
\bar f\circ p=q\circ f
\tag{10}
\]

if and only if

\[
\ker p\subseteq\ker(q\circ f).
\tag{11}
\]

When it exists, \(\bar f\) is unique on \(p[X]\).

**Proof.** Equation (10) implies that equal projected inputs have equal projected outputs, which is (11). Conversely, define \(\bar f(p(x))=q(f(x))\). Condition (11) makes this definition independent of the representative \(x\); equation (10) and uniqueness follow immediately. ∎

For a cross-sort operation, take \(X\) to be its Cartesian product of input sorts. The map \(p\) can retain a specified collection of quotient coordinates from each input sort. A failure certificate is a pair \(x,x'\) with \(p(x)=p(x')\) but \(q(f(x))\ne q(f(x'))\).

If all input quotient coordinates jointly separate, some joint finite function always transports \(f\). Coordinatewise descent can still fail. Furthermore, (11) only guarantees a function; existence of a term in the coupling grammar is an additional condition.

For a group action \(\alpha:G\times X\to X\) and a group homomorphism \(\rho:G\to H\), descent through the group coordinate is equivalent to

\[
\ker\rho\subseteq\ker\alpha,
\qquad
\ker\alpha=\{g:\alpha(g,x)=x\text{ for every }x\}.
\tag{12}
\]

If the group carrier is itself injective, its kernel is trivial; (12) is informative for quotient group carriers or nonfaithful action representations, not for an already injective group embedding.

## 6. A typed coupling grammar

“Table-free” is a syntactic condition, not an invariant of an arbitrary formula. An interpolating polynomial can encode any finite table. Arbitrary Boolean circuits can do the same after binary encoding of the elements. Therefore statements about table-free expressibility require a declared grammar and a declared cost convention.

The implemented grammar has the following constructors. A formula may produce one factor's output, and a joint plan takes their Cartesian product. It has no unrestricted recursive composition or source-state lookup constructor.

| Primitive | Types and exact restriction | Evaluation |
| --- | --- | --- |
| Structural constant/projection | Any constant output; a projection must use the same selected view of the same output sort | Fixed coordinates, or that input vector |
| Fixed affine morphism | Output over a declared field; inputs are compatible affine coordinates, integer chain coordinates, or rational orthogonal-matrix entries as specified in the schema | \(b+\sum_iM_ix_i\) with exact fixed coefficients |
| Coordinate action | A permutation view and an equal-length chain-product view of the output sort | \(y_{\sigma(\pi(i))}=x_{\sigma(i)}\), testing every fixed coordinate bijection \(\sigma\) |
| Simplex action | A degree-\(d\) permutation view and an affine target view of dimension \(d-1\), using the same selected target view on both sides | Barycentric coordinates in an enumerated ordered target-point frame, permuted by the group input |
| Matrix action | Rational orthogonal blocks and a rational affine view of the output sort, using the same target view on both sides | \(o+UMU^{-1}(x-o)\); \(o\) is the target mean and \(U\) ranges over the declared block point-difference frames |
| Lattice morphism | Products of finite chains | One constant, selector, binary minimum or binary maximum per output coordinate, with the ambient chain-length bounds checked |
| Projective morphism | One selected full prime-plane view and a full prime-plane output of the same characteristic | \([v]\mapsto[Mv]\), for a fixed invertible matrix; other operation arguments may be ignored |

Permutation strand numbers are not numeric affine features. Direct coordinate actions are not applied to arbitrary canonical affine bases. Those restrictions make the grammar invariant under the coordinate changes proved in Section 15. Signed actions, arbitrary monotone maps and arbitrary rational intertwining matrices are not silently included. The orthogonal constructor does realize exact rational reflections on its affine target.

The primitive implementations may store constant matrices, coordinate selectors and geometric frames. They do not branch on original element identifiers or consult a table indexed by the original input tuple. The embedding itself assigns a coordinate row to each original element. Its stored dimension is charged, and formula parameter sizes are disclosed separately from that dimension convention. A regular permutation action of degree \(|X|\) is valid but does not establish a dimension saving.

Every parameter choice is either finitely enumerated by the declared template or decided by an exact finite-dimensional calculation. Fixed-label affine maps reduce to linear equations. Fixed prime-plane collineations are determined by a projective frame and then checked on every point. Thus the apparent infinitude of rational affine coefficients is not replaced by a coefficient cutoff. A finite list of primitive names alone would not suffice for unrestricted nonlinear parameter synthesis.

`SCHEMA.md` is the complete executable grammar and cost contract. The order-theoretic ideal-inverse-image characterization in Section 7.2 is an additional exact theorem illustrating the obstruction boundary; it is not an unlisted executable constructor.

## 7. Exact coupling obstructions

### 7.0 The universal matrix-affine quotient

The implemented affine construction has a stronger existence theorem than merely testing a list of coordinate guesses. Fix an exact field \(K\), a base element \(a_0\), and a vector space \(V\) with basis \(e_a\) for \(a\ne a_0\); put \(e_{a_0}=0\). For every operation \(f\), define

\[
b_f=e_{f(a_0,\ldots,a_0)},\qquad
L_{f,i}e_a=e_{f(a_0,\ldots,a,\ldots,a_0)}-b_f.
\]

For each input tuple define its additive defect

\[
\delta_f(\mathbf a)=e_{f(\mathbf a)}-b_f-\sum_iL_{f,i}e_{a_i}.
\]

Let \(D\) be the least linear subspace that contains all defects and is invariant under every \(L_{f,i}\). Set \(W=V/D\). The linear maps descend to \(W\), and the labels \(a\mapsto[e_a]\) satisfy every operation table by the affine formula \([b_f]+\sum_i\overline L_{f,i}x_i\), because each defect belongs to \(D\).

Every matrix-affine realization \(\psi:A\to U\), in any dimension over \(K\), factors through this one after translating \(\psi(a_0)\) to zero. Indeed, define \(T:V\to U\) by \(Te_a=\psi(a)-\psi(a_0)\). Evaluating the realization with one non-base input gives \(TL_{f,i}=A_{f,i}T\), where \(A_{f,i}\) is that realization's linear part. The same operation equations give \(T\delta_f=0\). Thus \(\ker T\) is invariant under every \(L_{f,i}\) and contains all defects, so \(D\subseteq\ker T\). The unique induced map \(W\to U\) establishes the factorization.

Consequently an injective matrix-affine realization exists in some dimension over \(K\) **if and only if** the universal labels \([e_a]\) are pairwise distinct. A collision \([e_a]=[e_b]\) excludes every such faithful realization, without a dimension bound. Computing \(D\) requires repeated exact span enlargement and operator application; at most \(|A|-1\) independent vectors can be inserted.

This is not a minimum-dimension theorem. A further invariant quotient of \(W\) can preserve all finitely many label inequalities while reducing dimension. The implemented catalogue retains the universal quotient and the separately declared rank-label constructions; it does not enumerate every faithful invariant quotient of \(W\).

### 7.1 Affine dependence

Fix source labels and append a constant coordinate to obtain row vectors \(z_a\). Let \(Z\) be the matrix of these rows, and let \(Y\) be the matrix of prescribed output labels. An affine interpretation exists exactly when

\[
ZC=Y
\tag{13}
\]

has a solution over the declared field. Over \(\mathbb Q\), Gaussian elimination is exact. Failure is certified by a rational row vector \(w\) such that

\[
w^\mathsf{T}Z=0,\qquad w^\mathsf{T}Y\ne0.
\tag{14}
\]

Thus affine maps preserve every affine dependency among the source labels. This is necessary and sufficient for the fixed label maps, not for every possible relabeling of the finite source.

For a binary affine operation \(F(x,y)=Ax+By+c\), the parallelogram identity

\[
F(x,x)+F(y,y)=F(x,y)+F(y,x)
\tag{15}
\]

holds in every characteristic. A two-element meet table violates (15) under any injective labeling: with \(u<v\), the equation would give \(\phi(u)+\phi(v)=2\phi(u)\), hence \(\phi(u)=\phi(v)\). No dimension increase can repair this failure within binary affine interpretations.

### 7.2 Order

A required order-preserving map fails as soon as a pair satisfies \(x\le y\) but \(f(x)\not\le f(y)\). That pair is an exact obstruction. Passing every such comparison establishes monotonicity, but need not establish expressibility by a bounded selector/minimum/maximum grammar.

There is an exact characterization for the ideal-inverse-image primitive. A map

\[
F:\operatorname{Id}(P)\to\operatorname{Id}(Q)
\]

equals \(h^{-1}\) for a monotone \(h:Q\to P\) if and only if it preserves binary intersection, binary union, the empty ideal, and the full ideal.

For the nontrivial direction, fix \(q\in Q\). The function \(I\mapsto1[q\in F(I)]\) is a bounded lattice homomorphism into \(\{0,1\}\). Its true ideals form a nonempty upward-closed family closed under intersection. Let \(I_0\) be their least member. Since \(I_0\) is a finite union of principal ideals and the homomorphism preserves unions, some principal ideal \(\downarrow p\) is already true. Minimality gives \(I_0=\downarrow p\). Therefore \(q\in F(I)\) exactly when \(p\in I\). Set \(h(q)=p\). Distinct elements of \(P\) have distinct ideal-membership patterns, so \(p\) is unique. Downward closure of every \(F(I)\) gives monotonicity of \(h\). ∎

### 7.3 Permutation actions and stabilizers

For transitive \(G\)-sets \(G/H\) and \(G/K\), an equivariant map exists exactly when

\[
H\subseteq aKa^{-1}
\]

for some \(a\in G\). Indeed, the image of the coset \(H\) must be an \(H\)-fixed coset \(aK\), and that fixed-point condition is exactly the displayed inclusion. Given that inclusion, the formula \(gH\mapsto gaK\) is well-defined and equivariant. An equivariant bijection exists exactly when the stabilizers are conjugate.

Every finite \(G\)-set is the disjoint union of its orbits. Thus two finite actions are equivariantly isomorphic exactly when their multisets of stabilizer conjugacy classes agree. An equivariant injection into a finite target action exists exactly when each source orbit can be assigned to a distinct target orbit with the same stabilizer conjugacy class. These are exact obstructions for the declared permutation action, independent of point identifiers.

For a coset action on \(G/H\), the kernel is

\[
\operatorname{core}_G(H)=\bigcap_{g\in G}gHg^{-1}.
\]

For a disjoint union of coset actions, the kernel is the intersection of these cores. Consequently subgroup enumeration and core intersection give a complete test for faithful actions within the declared degree and orbit-count bounds. No enumeration outside those bounds is justified by that completeness assertion.

### 7.4 Metric and incidence invariants

For fixed Euclidean labels, an orthogonal action preserves every pairwise inner product, hence every squared distance. One changed inner product is a rational obstruction certificate when the labels are rational.

If two finite metric spaces are to be identified along the same named set \(C\) by isometries, equality of their distances on \(C\) is necessary. It is also sufficient for an abstract metric amalgam: retain the original distances within each space and define a cross distance by

\[
d(x,y)=\min_{c\in C}\bigl(d_1(x,c)+d_2(c,y)\bigr).
\]

When \(C\) is nonempty, the triangle inequalities follow by replacing a path that crosses the other space between two points of \(C\) by the equal distance in the first space. Distinct points have positive distance because the sets are finite and the original metrics are positive away from equality. This constructs a metric amalgam; it does not assert an embedding into a fixed low-dimensional Euclidean medium. If the two prescribed distances disagree on \(C\), exact isometric gluing is impossible.

An invertible projective matrix preserves incidence because \(a^\mathsf{T}v=0\) is equivalent to \((M^{-\mathsf{T}}a)^\mathsf{T}(Mv)=0\). For fixed labels over a finite prime field, testing all declared invertible matrices is a complete collineation-template decision procedure. An incidence violation rejects a candidate matrix; failure of every bounded candidate proves nonexistence in that declared template class. No appeal to an unrestricted projective classification is needed.

## 8. Sharp factor-local versus coupling tradeoff

Fix a faithful permutation carrier of the cyclic group \(C_3=\langle g\rangle\), and let \(X=\{x_0,x_1,x_2\}\) with action \(g x_i=x_{i+1\bmod3}\). Assume that the target carrier is rational affine, and that every admitted action primitive, after fixing its group argument, is affine in the target vector. This includes matrix, coordinate permutation, signed permutation, and simplex actions. It excludes arbitrary quadratic interpolation and characteristic-three translations.

### Theorem 6: minimal sharp conflict

The factor-local minimum dimension of an injective rational affine carrier of the bare set \(X\) is one. No such one-dimensional carrier admits the specified action in the declared affine-in-target grammar. A two-dimensional carrier admits it. Thus the target dimension lower bound for complete native coupling is exactly two.

**Proof.** Three distinct rational labels give dimension one, and dimension zero has only one point. Suppose \(T(x)=ax+b\) induces the three-cycle on three distinct labels. Then \(T^3\) fixes at least two distinct points, so it is the identity affine map. Hence \(a^3=1\). Since \(a\in\mathbb Q\subseteq\mathbb R\), \(a=1\), and then \(T^3(x)=x+3b\) gives \(b=0\). This contradicts the nontrivial three-cycle.

For dimension two, use

\[
\phi(x_0)=\binom10,\quad
\phi(x_1)=\binom01,\quad
\phi(x_2)=\binom{-1}{-1},\qquad
M=\begin{pmatrix}0&-1\\1&-1\end{pmatrix}.
\]

Direct multiplication gives \(M^3=I\), and \(M\) cycles the three displayed vectors. Define the action of \(g^k\) by \(M^k\). All entries and operations are integers. Equivalently, a degree-three permutation acts on the two-dimensional affine simplex by barycentric coordinate permutation. ∎

The group carrier and all its costs can be held fixed. A scalar target candidate then has lower dimension and zero absorbed action laws; the two-dimensional target has higher dimension and one absorbed action law. With dimension minimized and absorbed laws maximized, neither profile dominates the other. Among fully coupled candidates in this grammar, no lower-dimensional target exists. If primitive-set inclusion is another objective, a candidate using no action primitive and a candidate using the simplex action remain incomparable for the same reason.

For this fixed \(C_3\) group sort, three target points are minimal: an action on at most two points is trivial, since a permutation of order dividing three on such a set is the identity. The structural-projection primitive realizes that trivial action. More generally, every permutation of a set of size at most two acts affinely on centered rational labels: identity acts by \(x\mapsto x\), and a transposition by \(x\mapsto-x\).

The emitted `rational_line_cycle` obstruction also permits a cycle of any length \(k\ge3\). Its validity follows by the same argument: \(T^k\) fixes two distinct labels, so \(T^k\) is the identity and \(a^k=1\). The only real possibilities are \(a=1\), which forces the periodic translation to be the identity, or \(a=-1\), for which \(T^2\) is the identity. Neither permits a cycle of length at least three.

The field restriction is essential. Over \(\mathbb F_3\), \(x\mapsto x+1\) is already a scalar three-cycle. The theorem must not be cited as a field-independent dimension lower bound.

### Optional extension: prime cycles

For a prime \(p\), the same example with a \(p\)-cycle has target dimension exactly \(p-1\) over \(\mathbb Q\), while the bare set still admits a scalar injection. To prove the lower bound, restrict to the affine span of the orbit and translate its rational centroid to zero. The action becomes a nonidentity rational linear map \(L\) with \(L^p=I\). Its minimal polynomial must have the factor

\[
\Phi_p(t)=1+t+\cdots+t^{p-1},
\]

which is irreducible over \(\mathbb Q\): replacing \(t\) by \(u+1\) gives leading coefficient one, every other coefficient divisible by \(p\), and constant coefficient \(p\). A factorization into positive-degree primitive integer polynomials would reduce modulo \(p\) to a factorization of a monomial. Both factors would then have constant coefficients divisible by \(p\), contrary to their product's constant coefficient being \(p\). Clearing denominators reduces rational factorization to this integer case. Therefore the minimal polynomial has degree at least \(p-1\), which is at most the ambient dimension. The zero-sum subspace of the rational permutation module \(\mathbb Q^p\) has dimension \(p-1\) and realizes the cycle, giving equality.

## 9. A quantitative heterogeneous separation

A universal separation from a family called “Boolean” is false if that family admits arbitrary coordinate-mixing Boolean circuits. The following theorem states the interpretation signatures that make the separation precise.

For \(m\ge1\), let

\[
A_m=\{0,1\}^m\times S_3,
\qquad N=6\cdot2^m.
\]

Use the following operation tables, where \(e\) is the identity permutation and \(0\) is the zero Boolean vector:

\[
\begin{aligned}
u((a,g),(b,h))&=(a\wedge b,g),\\
v((a,g),(b,h))&=(a\vee b,g),\\
p((a,g),(b,h))&=(a,gh),\\
i(a,g)&=(a,g^{-1}),\\
r(a,g)&=(a,e),\\
t(a,g)&=(0,g).
\end{aligned}
\tag{16}
\]

All names in (16) are explanatory notation only. A discovery algorithm receives anonymous tables and can test these structural properties without interpreting names.

### Theorem 7: exact decomposition and logarithmic dimension

The kernels of \(r\) and \(t\) are operation congruences, intersect diagonally, and have quotients of sizes \(2^m\) and \(6\). They give a direct-product decomposition. The Boolean quotient has its standard dimension-\(m\) embedding, and the group quotient has its faithful permutation action on three coordinates. Their joint coordinate count is

\[
m+3=\log_2(N/6)+3.
\tag{17}
\]

All operations in (16) have native componentwise interpretations: meet and join or a projection; a projection or permutation composition; identity or inversion; and identity or a constant.

**Proof.** The maps \((a,g)\mapsto a\) and \((a,g)\mapsto g\) commute with every operation in (16), using the displayed induced operations on each factor. Their kernels are exactly the kernels of \(r,t\). Their intersection is diagonal, and the quotient cardinalities multiply to \(N\), proving directness. The Boolean coordinates are the \(m\) atom-membership bits. The natural permutation realization of \(S_3\) on three points is faithful. The listed operations then evaluate coordinatewise as claimed. ∎

For \(m=3\), this is a 48-element probe with joint coordinate count six. This dimension counts a permutation as its list of three images; if a different convention stores the entire permutation matrix, replace the constant three by nine. The asymptotic bound is unchanged, but the convention must be explicit.

### Theorem 8: single-family obstructions for explicit signatures

For every \(m\ge1\), no faithful full native interpretation of (16) exists in any of the following single-family signatures:

1. Boolean vectors whose binary operations act independently on each coordinate, even when each coordinate is allowed an arbitrary Boolean binary truth function.
2. Birkhoff ideal coordinates or products of finite chains whose admitted binary templates are coordinatewise meet/join/projections/constants.
3. Affine or matrix-affine coordinates over any field, with binary operations affine in the concatenated arguments.
4. A group medium, including permutation groups and rational orthogonal matrix groups, whose binary templates are multiplication (in either order), projections, or constants.
5. A projective/incidence medium whose only binary operation templates are projections or constants and whose nontrivial geometric operators are unary collineations.

**Proof.** For item 1, restrict \(p\) to the six elements \(\{a\}\times S_3\), with any fixed \(a\). Each Boolean coordinate is a homomorphism from \(S_3\) into its image under the coordinatewise binary operation. That image is a group: associativity, identity and inverses follow from the source group and surjectivity onto the image. Its cardinality is at most two, so it is commutative. Thus every coordinate gives the same value on \(gh\) and \(hg\). Injectivity would make \(S_3\) commutative, a contradiction. For item 2, each coordinate image of the group fiber must itself be a group. A minimum or maximum operation is idempotent and therefore can be a group operation only on a singleton. A left or right projection, or a constant operation, also satisfies both group identity laws only on a singleton. Every such coordinate is constant on the group fiber, contradicting injectivity.

For item 3, restrict \(u\) to the two elements \((0,e)\) and \((a,e)\), where \(a\) is a Boolean atom. Their meet table contradicts (15) under every faithful affine labeling.

For item 4, \(u(x,x)=x\) for every \(x\). If \(u\) were group multiplication, every label would satisfy \(z^2=z\), hence be the identity. The map \(u\) is neither projection nor constant: varying the second Boolean coordinate can change its value, and choosing different group coordinates distinguishes it from the second projection. Item 5 is excluded by the same nonprojection and nonconstant witnesses. ∎

Thus every single family in this explicit menu fails to absorb the complete operation signature, while the heterogeneous carrier has logarithmic dimension. If the declared fallback is a one-hot carrier with extensional tables, that fallback uses dimension \(N\), giving the explicit comparison \(N\) versus (17). This does not assert that one-hot dimension is necessary for every conceivable lookup encoding.

The qualifier on Boolean signatures cannot be removed. Encode \(g\in S_3\) by its nine permutation-matrix bits, and encode \(a\) by \(m\) Boolean bits. Boolean matrix multiplication realizes group composition using coordinate-mixing AND and OR formulas of constant size. Consequently a broader Boolean-circuit family realizes all of (16) in \(m+9\) Boolean coordinates. This is a concrete counterexample to an unqualified “every Boolean carrier needs linear dimension” claim.

### Polynomial discovery on this displayed family

Scanning unary operation tables finds the kernels of every unary operation, including \(r\) and \(t\), without recognizing their symbols. Compatibility, separation and cardinality can be checked by finite table scans. The quotient lattice can be recognized by trying pairs of binary operation tables and verifying the lattice identities. In a finite distributive lattice, its join-irreducibles yield the embedding

\[
x\longmapsto\{j:j\text{ join-irreducible and }j\le x\}.
\tag{18}
\]

For \(\{0,1\}^m\), the join-irreducibles are its \(m\) atoms. Injectivity of (18) follows because every element is the join of the join-irreducibles below it, proved by induction on the finite order. Distributivity makes each join-irreducible join-prime: if \(j\le a\vee b\), then \(j=(j\wedge a)\vee(j\wedge b)\), so one meet equals \(j\). This proves that (18) preserves joins as union and meets as intersection. Conversely every ideal of join-irreducibles is attained by taking its join. These are table-based polynomial computations.

The group quotient has constant size six. Enumerating its subgroups and coset actions is therefore constant-size work for this family. A subgroup of order two has index three and trivial core, yielding the faithful degree-three action without identifying the group by name.

Even complete congruence enumeration is polynomial for this particular sequence. Every congruence is a product of one on the Boolean factor and one on the group factor. To see this, apply the term retractions \(r,t\) to a congruent pair; conversely combine congruent projected pairs with the term

\[
\delta(x,y)=p(r(x),t(y)).
\]

This term selects the Boolean coordinate of \(x\) and the group coordinate of \(y\). Boolean-factor congruences correspond to subsets of the \(m\) coordinates that may be ignored, hence number \(2^m\). For a proof, a congruence identifying vectors that disagree in coordinate \(j\) also identifies \(0\) with the \(j\)-th atom after meeting with that atom; joining then permits that coordinate to change arbitrarily. The remaining coordinates must agree. The normal subgroups of \(S_3\) are precisely \(\{e\},A_3,S_3\): a normal subgroup with a transposition has all transpositions and generates \(S_3\); a nontrivial subgroup without one has a three-cycle and equals \(A_3\). Thus

\[
|\operatorname{Con}(A_m)|=3\cdot2^m=N/2.
\]

For a fixed bound on factor count, enumerating all quotient multisets takes polynomial time in \(N\) on this family, including repeated and algebraically redundant factors. The finite field policy and bounds on rank-label enumeration, permutation degree and orbit count must also be fixed for this complexity claim. The implemented coupling templates have no unbounded term-depth parameter. The theorem gives a polynomial route and a polynomial catalogue on this sequence; it does not convert unrestricted congruence or representation enumeration into a polynomial-time algorithm.

## 10. Why algebraic redundancy is not Pareto redundancy

If a selected quotient coordinate can be deleted while the intersection of the remaining congruences stays diagonal, it is redundant for injectivity. It may still be useful for a relation predicate or a coupling formula. In particular, equality of geometric information does not imply availability of the same grammar terms at the same cost.

Therefore the search must not discard all meet-redundant decompositions on the strength of separation alone. Pruning is sound only when the retained candidate simulates every native law available to the deleted candidate with no worse dimension, absorbed-law counts, seam count, and grammar expressivity. The same issue applies to an identity quotient accompanied by a proper quotient, and to two embeddings of the same quotient into different families.

A finite catalogue may explicitly forbid repeated congruences or impose a maximum number of factors. Its Pareto theorem is then relative to those restrictions. It must not be described as a theorem that redundant factors or repeated quotient embeddings never help.

## 11. Exact Pareto completeness and renaming

Let \(\mathscr C(P,\mathcal S)\) be the finite candidate catalogue defined by policy \(P\) and the raw specification. The definition must precede the discovery result. It includes the permitted quotient selections, permitted carrier constructions, and permitted choices of native law subsets. Infinitely many affine parameter matrices that agree on the finite embedded inputs can be represented by one exact solution when the objectives do not distinguish their off-image extensions.

A candidate has an objective profile such as

\[
(d,-n_{\rm within},-n_{\rm cross},f,s,E),
\]

where \(d\) is coordinate count, \(f\) factor count, \(s\) seam count, and \(E\) the set of primitive kinds used. The first five entries use the ordinary integer order; the last uses set inclusion. Candidate \(c\) dominates \(c'\) when every coordinate is no worse and at least one is strictly better. A numeric weight sum is not equivalent to this order.

### Theorem 9: catalogue-relative Pareto exactness

If every element of \(\mathscr C(P,\mathcal S)\) is enumerated or covered by a proved objective-and-semantics-preserving equivalence, every native law is checked exactly, and precisely the dominated profiles are deleted, the result is exactly the Pareto frontier of \(\mathscr C(P,\mathcal S)\).

**Proof.** A retained candidate has no dominating catalogue candidate by the deletion test. A deleted candidate has a dominator; following dominators terminates because the finite strict dominance relation is acyclic. Thus every deleted candidate is dominated by a retained one. These two statements are the definition of the frontier. ∎

Checking that the emitted candidates do not dominate one another proves only non-dominance among emitted candidates. It does not prove completeness. The independent checker must reconstruct the permitted catalogue, or verify a covering proof for all omitted alternatives.

### Theorem 10: invariance under renaming

Suppose the catalogue and grammar depend only on typed tables, and the permitted embedding alternatives are closed under transport by bijections of the source sorts. Then consistent bijections of element identifiers, sort names and operation symbols induce a bijection of candidate interpretations preserving all objectives and native-law verdicts. Consequently the Pareto profiles are invariant, and the witnesses correspond up to isomorphism.

**Proof.** Transport an equivalence relation by the element bijection and transport a carrier map by precomposing with its inverse. Quotient compatibility, separation, relation equality and the native equations are preserved because the renamed raw tables commute with those bijections. Transport the symbol references in law descriptors and retain the same ambient formulas. The inverse renaming reverses this construction. Dimensions, counts and primitive sets do not change. Apply the same bijection to the dominance relation. ∎

Testing all integer-rank assignments below a declared size bound is invariant in this sense. Testing only the rank assignment obtained from the current element ordering need not be invariant. Likewise, a choice of one coordinate normal form is sound only when the coupling grammar is closed under the corresponding ambient change of coordinates, or all inequivalent alternatives are retained.

## 12. Complexity boundaries

The input size includes the lengths of the explicit operation and relation tables. A binary table on \(n\) elements already has \(n^2\) cells.

The following tasks are polynomial in the explicit tables and the supplied witness sizes: checking a proposed congruence; checking a proposed separating family and product cardinality; computing projected relations and checking (8) by scanning the finite tuple universe; checking (11); evaluating a fixed primitive on every tuple; rational Gaussian elimination for fixed-label affine interpretations; and verifying Pareto non-dominance among an explicitly listed finite collection. Arithmetic bit costs must include the lengths of integer and rational coefficients.

Complete enumeration of congruences, quotient selections, subgroup actions and permitted embeddings can be exponential. An exact finite-catalogue engine is decidable and complete within its declared bounds; these facts alone do not give a polynomial-time guarantee.

### 12.1 An explicit NP-hard extension

Even a modest extension allowing finite coordinate-label choices can encode graph three-colorability while retaining exact relation equivalence. Given a simple graph \(H=(V,E)\), first adjoin a disjoint single edge; this preserves three-colorability and makes both vertex and edge sets nonempty. Use a sort \(V\), a sort with one record for each oriented edge, and the two endpoint maps. Permit a vertex label

\[
(e_v,c_v),\qquad c_v\in\{1,2,3\},
\]

where \(e_v\) is a one-hot identifier coordinate. Permit an edge label to be the ordered pair of its endpoint labels. Endpoint operations are coordinate projections. The only relation on the edge sort is the full edge set, and its required primitive predicate is inequality of the two color coordinates. Its exact interpretation holds precisely when every edge joins different colors. One-hot coordinates ensure injectivity regardless of color repetitions, and simple edges have distinct ordered endpoint pairs. Thus an interpretation exists exactly when \(H\) is three-colorable. The construction is polynomial, and a chosen coloring is checked in polynomial time. This extended finite-coordinate synthesis problem is NP-complete by the NP-completeness of graph three-colorability.[1]

This reduction concerns that explicitly described extension. It is not a claim that every fixed primitive subgrammar in the implementation is NP-hard.

### 12.2 Real polynomial parameters

If the grammar is extended to permit arbitrary existentially selected real parameters and arbitrary polynomial equalities and inequalities among those parameters, synthesis includes real polynomial feasibility directly. Given such a feasibility instance, make the parameter vector the label of a singleton auxiliary sort and require its polynomial predicate to be true. A singleton source is automatically embedded injectively. A successful interpretation exists exactly when the polynomial system has a solution. Hence the extension is at least as hard as the existential theory of the reals, by this direct reduction. Conversely a bounded finite expression with polynomial constraints translates to such an existential formula. This statement does not apply to rational Gaussian elimination for fixed-label affine templates.

### 12.3 Unbounded integer parameters

If arbitrary integer parameters and arbitrary polynomial equality predicates are permitted, the same singleton construction turns a Diophantine equation \(p(z_1,\ldots,z_k)=0\) into a synthesis instance. A general decision procedure would decide whether arbitrary integer polynomial equations have solutions, contradicting the negative solution of Hilbert's tenth problem.[2] The bounded exact engine has no such constructor and is not claimed to be undecidable.

No undecidability assertion follows for arbitrary polynomial feasibility over \(\mathbb Q\) from this integer reduction. Nor is the general rational case needed for the implemented finite catalogue.

## 13. Independent mathematical checking obligations

A checker establishing the advertised result must verify, from the raw tables:

1. Each supplied relation on elements is an equivalence relation, each declared quotient is operation-compatible, and each proposed SI quotient has the stated congruence-lattice property.
2. Every selected quotient family separates; claimed directness follows from exact image coverage or the finite cardinality criterion.
3. Each claimed rectangular relation satisfies (8); each failed instance has a genuine tuple witness. A retained joint relation is not reclassified as factorwise lifted.
4. Every carrier map is injective, and every native within-sort descriptor satisfies (1) on every input tuple.
5. Every cross-sort descriptor has the correct types and satisfies (1) or (2) on every tuple. Descent witnesses satisfy the exact equality and inequality in Theorem 5.
6. Every obstruction names its quantified grammar or family, and its mathematical witness establishes that particular statement. Exhaustive absence under a bound is not reported as unbounded nonexistence.
7. Objective values are recomputed, strict dominance is checked using the declared partial order, and catalogue completeness is established independently of the list emitted by discovery.

These requirements distinguish an exact mathematical certificate from an unchecked collection of successful examples. No hashes, byte identity checks or provenance machinery are relevant to these obligations.

## 14. Correctness of the implemented finite catalogue

The abstract completeness and invariance theorems above apply to the concrete catalogue in `SCHEMA.md`. This section supplies the implementation-specific arguments. All source sorts are nonempty. Policy lists and numerical bounds are finite. Completeness below concerns the stated catalogue, not all embeddings in media bearing the same family names.

### 14.1 Exhaustive structural and local choices

Principal congruence closure terminates after finitely many identifications. By equation (7), closure under joins yields every local operation congruence. The SI test examines all strict coarsenings of each congruence, so a reported monolith pair is identified by every nonzero quotient congruence, and the absence of such a pair is exactly failure of finite SI. The decomposition loop examines every multiset of non-universal congruences of every length from one through `max_factors` and retains exactly those whose meet is equality. The singleton case has its unique dimension-zero interpretation.

For each quotient, lattice discovery examines every ordered pair of named binary operations, verifies the lattice and distributivity identities, and constructs all catalogue alternatives for that reduct. Birkhoff coordinates use every join-irreducible. Total orders also receive their rank coordinates. Every remaining source operation must match a permitted native descriptor on every tuple. Thus the search is complete for the catalogue's operation-anchored lattice constructions; it does not claim that every bare set has a lattice reduct named in its input signature.

Affine discovery computes the least invariant defect subspace of Section 7.0, so its universal interpretation and collision obstruction are exact. For the separately admitted small-sort rational construction, every bijection to `0,...,n−1` is tested. The two scalar input values zero and one determine each candidate affine coefficient; checking the remaining tuples is necessary and sufficient. These are all the affine constructions admitted by the catalogue. Arbitrary further invariant quotients of the universal interpretation are not silently included.

For each recognized group operation, the subgroup search starts with the identity subgroup and closes each discovered subgroup after adjoining every source element. If a subgroup `H` had not been found, adjoining a finite generating list of `H` one element at a time would produce it, a contradiction. Every subgroup is therefore found. Every finite group action is a disjoint union of transitive coset actions. Enumerating all subgroup multisets within the orbit and degree bounds and retaining exactly those with trivial kernel intersection therefore gives all the admitted permutation actions, up to strand renumbering.

For a coset orbit with `d` strands, let `b_i=e_i−e_d`, `1≤i<d`. Its Gram matrix is `G_ij=δ_ij+1`, which is positive definite because

\[
z^{\mathsf T}Gz=\sum_i z_i^2+\left(\sum_i z_i\right)^2>0
\]

for every nonzero rational vector `z`. The permutation action restricts to this zero-sum space and preserves `G`. Its kernel equals the kernel on the original orbit: a permutation fixing every difference `e_i−e_j` fixes every strand. Removing one-strand orbits therefore loses no information. The block construction is faithful exactly when the permutation action was faithful. The catalogue includes exactly these standard rational orthogonal interpretations, without claiming to enumerate all rational group representations.

A projective candidate must provide all points of a full plane of order a declared prime. The synthetic frame construction is accepted only after every original incidence tuple and operation tuple agrees with the resulting coordinates. On `PG(2,p)`, fixing a projective frame determines its prime-field coordinatization up to a projective change of coordinates; the elementary frame argument is given in Section 15. The independent checker uses a different construction, closing the frame under joins and intersections, before checking every tuple. Failure of the catalogue construction on an arbitrary incidence structure is a catalogue exclusion, not an unbounded rational-realizability theorem.

### 14.2 Complete existence tests for the implemented coupling templates

For a fixed carrier configuration and one output factor, each admitted primitive has an exact existence test.

- A constant is possible exactly when the prescribed output coordinates are constant. A structural projection is possible exactly when the referenced input is the same selected view of the same output sort and its coordinates agree on every tuple.
- A fixed affine formula uses all type-compatible numeric input views. Setting unused coefficients to zero covers every subset of those views. Exact Gaussian elimination decides the full coefficient system and chooses one solution. Other solutions agree on the finite prescribed inputs and have the same objective cost.
- Each lattice output coordinate ranges over its complete finite menu of constants, selectors, and two-input minimum/maximum formulas. Bounds on input and output chain lengths enforce ambient typing. Rows can be chosen independently because each prescribed row is checked on the full tuple set.
- A coordinate action tests every strand-to-coordinate bijection. Its target is a chain-product view of the output sort, and all chain lengths agree, so the full permutation domain acts on the ambient product.
- A simplex action tests every ordered tuple of the required number of target points. Singular affine frames are rejected. Barycentric coordinates are unique for every remaining frame, so evaluation and tuple comparison decide that frame completely.
- A matrix action tests every permitted point-difference frame for each orthogonal block. The concatenated change matrix must be invertible; its center is the rational mean of the target points. This is complete for the finite point-frame template. Failure does not exclude every rational intertwining matrix.
- A projective morphism on a selected projective input view is completely determined by the images of the standard frame `e_1,e_2,e_3,(1,1,1)`. First check that the requested output is a function of that selected input view. Let `C` have the first three target images as columns. If `C` is singular, no collineation exists. Otherwise solve `Cλ=y_4`. Every entry of `λ` must be nonzero. Then `M=C diag(λ)` is the unique projective candidate, up to a scalar; it is accepted exactly when it agrees on every tuple. This procedure is equivalent to exhaustive testing of invertible matrices modulo scalar multiplication.

The last test also permits a binary operation to ignore one argument and apply the fixed projective map to the other. It does not infer a projective map merely from four successful tuples: the remaining tuples are all checked.

All action templates use the same selected target view in the input and output. Fixed affine, lattice, and projective morphisms may map between different sorts. These are substantive typing restrictions, not search heuristics.

### 14.3 Composition and sound pruning

For a fixed carrier configuration, a native plan for a cross-sort operation chooses one valid primitive for every output factor. Every chosen primitive equals that factor's prescribed quotient output on every source tuple. Consequently their product is exactly the joint encoding of the original output element. It belongs to the legal subdirect image automatically on encoded inputs. No additional compatibility between independently chosen formulas is required on those inputs.

Two formulas for one output factor with the same primitive name have the same prescribed finite behavior and the same charged resources. Keeping one such witness preserves the catalogue equivalence classes relevant to the objective. For a complete plan, a strictly larger primitive-support set can be discarded when a smaller one realizes the same cross-sort operation: after union with the support of any other plans, set inclusion is preserved, while all dimensions, factor counts, seams, and absorbed-law counts remain equal.

Across several cross-sort operations, the algorithm enumerates external realization and every remaining native-support alternative for each operation. It retains different subsets of absorbed operation symbols even when their cardinalities agree. It identifies only alternatives with the same carrier configuration, the same absorbed operation subset, and the same total grammar support. Their prescribed finite semantics and objective values agree.

Native predicates add no grammar capability beyond those already declared by the selected families. Therefore an available native predicate is always retained: omitting it would reduce the corresponding absorbed-law count without improving any other objective. A factorwise predicate is admitted only after the exact relational-lifting equation passes and every factor predicate is available. Otherwise the relation stays joint, unless another admitted exact predicate applies. Nonconstant cross-sort relations have no primitive in this particular predicate catalogue and remain explicit joint predicates.

It follows that the emitted list covers every catalogue alternative up to the declared finite-semantics equivalence and proved dominance pruning. Taking its exact nondominated entries therefore computes the complete catalogue frontier. The independent checker reconstructs these choices from the raw tables and the verified local interpretations; non-dominance among submitted candidates alone is insufficient.

## 15. Renaming invariance for the actual constructors

Consistent renaming transports equivalence relations, quotient tables, SI intervals, separating multisets, and relation images bijectively. Sorting canonical partition arrays can reorder indices, but all choices are retained and every reference is transported with its quotient. The remaining issue is covariance of canonical geometric coordinates.

**Lattices.** Reindexing the source permutes the join-irreducibles of the corresponding named lattice reduct. Its coordinates therefore change by a coordinate permutation. Scalar ranks of a corresponding total order do not change their numerical meaning. Constants, selectors, coordinatewise minimum/maximum, coordinate order, and all enumerated strand bijections are closed under these coordinate permutations. Both named meet/join orientations are searched; no first orientation is privileged.

**Affine coordinates.** The universal quotient is characterized by its factorization property, independently of the selected base element and quotient basis. Any two faithful coordinate descriptions of that same quotient differ by an invertible affine change of coordinates. Fixed affine morphisms are closed under independent affine changes in every input and output. Scalar rank assignments are all enumerated, so source reindexing permutes that finite list. Permutation strand numbers are excluded from affine numeric inputs: relabeling those integers need not be an affine transformation.

**Permutation and simplex actions.** Renumbering cosets conjugates each permutation by a fixed strand bijection. All permitted strand-to-lattice-coordinate bijections are tested, so this conjugation changes which witness is selected, not existence. In the simplex case, reorder the vertex list by the inverse strand bijection and apply the target affine coordinate change to every vertex. Barycentric evaluation then gives exactly the transported action. Every such ordered vertex list is included in the search.

**Orthogonal block actions.** A strand renumbering acts on each standard zero-sum module by an invertible rational matrix `S`, and changes the stored group matrices by `M↦SMS⁻¹`. Flattening this conjugation is a linear coordinate transformation, so it preserves existence of fixed affine formulas using those matrix entries.

For matrix actions, write an admitted block frame as

\[
U=(v_1-v_d,\ldots,v_{d-1}-v_d).
\]

Right multiplication by the inverse standard matrix of a strand permutation changes `U` into the point-difference frame obtained by reordering the same `d` points and choosing the newly last point as the base. Thus it remains in the enumerated frame list. Different blocks choose their base points independently, which is essential here. Reordering blocks merely reorders the corresponding column groups.

If the target affine coordinates change by `x↦Tx+b`, its mean changes by `o↦To+b`, and each difference frame changes by left multiplication by `T`. Hence an action

\[
x\longmapsto o+UMU^{-1}(x-o)
\]

transports to the admitted formula with center `To+b`, group matrix `SMS⁻¹`, and frame `TUS⁻¹`. Invertibility and all finite tuple equations are preserved. This proves covariance of the finite point-frame catalogue, rather than assuming completeness for arbitrary intertwiners.

**Prime projective planes.** A collineation of `PG(2,p)` fixing a projective frame is the identity. To see this, use the frame to choose an affine chart whose origin, horizontal and vertical directions, and unit point are fixed. Vertical and horizontal line preservation makes the map `(x,y)↦(f(x),g(y))`. The fixed diagonal gives `f=g`, and the unit construction gives `f(1)=1`. The point at infinity of the diagonal is fixed. Thus the line `y=x+b` maps to the line `y=x+f(b)`; applying this to `(a,a+b)` gives `f(a+b)=f(a)+f(b)`. The line through `(0,0)` and `(1,a)` maps to the line through `(0,0)` and `(1,f(a))`; applying this to `(t,at)` gives `f(at)=f(a)f(t)`. Thus `f` is a field automorphism. A field automorphism of the prime field fixes every sum of copies of `1`, hence every field element. Affine points and then their lines and points at infinity are fixed. Consequently two frame coordinatizations differ by `PGL(3,p)`. Fixed projective morphisms are closed under independent such changes in input and output, and determinant-zero predicates are invariant.

**Predicates and projections.** Exact equality of two elements of one sort is invariant under its injective embedding, as are the family predicates just described. Constants are invariant across sorts. A structural projection uses the identical selected view on both sides, so it does not identify independently chosen bases. Nonconstant predicates on different sorts remain explicit joint predicates in this catalogue. Direct coordinate permutation actions on arbitrary canonical affine bases are excluded; the simplex and matrix-action constructors supply explicit frames instead.

These transformations preserve coordinate counts, native-law identities and counts, factor multiplicities, seam counts, and the grammar-support set. They establish the hypotheses of Theorem 10 for the implemented catalogue. The frontier is therefore invariant up to these stated ambient coordinate isomorphisms and finite-semantics equivalences. Randomized renaming tests are checks of this theorem's implementation, not substitutes for its proof.

### 15.1 Congruences of the group factor in the scaling theorem

For completeness, the congruence/normal-subgroup correspondence used in the count is elementary. If `θ` is a group congruence, its identity class `N` is closed under multiplication and inverses. For `n∈N`, compatibility of left and right multiplication gives `gng⁻¹ θ e`, so `N` is normal. Moreover `a θ b` if and only if `a⁻¹b∈N`: apply left multiplication by `a⁻¹` in one direction and by `a` in the other. Conversely this relation for a normal subgroup is an equivalence relation compatible with multiplication and inverses. Thus it gives every group congruence exactly once.

The polynomial claim for `A_m` fixes the finite field policy as well as factor, scalar-enumeration, permutation-degree, and orbit bounds. Validation uses trial division for primality; no polynomial bound in the bit length of an arbitrarily large user-supplied prime is asserted.


## References

[1] M. R. Garey, D. S. Johnson and L. Stockmeyer, “Some simplified NP-complete graph problems,” *Theoretical Computer Science* 1(3), 237–267 (1976). Primary paper: <https://doi.org/10.1016/0304-3975(76)90059-1>. The reduction above uses only its graph-three-colorability NP-completeness result.

[2] Yu. V. Matiyasevich, “The Diophantineness of enumerable sets,” *Doklady Akademii Nauk SSSR* 191(2), 279–282 (1970). Primary publication record and paper: <https://www.mathnet.ru/php/archive.phtml?jrnid=dan&option_lang=eng&paperid=35274&wshow=paper>.

The structural, lifting, coupling-conflict and scaling statements above are proved in this document and require no external classification theorem. The exact construction catalogue and parameter bounds of the implementation are specified in `SCHEMA.md`; Sections 14–15 prove completeness and renaming invariance for those constructions.
