# Q105 — Proofs, counterexamples, and scope resolution

This file consolidates the proofs, counterexamples, native-domain arguments, and complexity boundaries for the accompanying executable. Part I states exactly which claims replace the stronger claims in the request. The original unrestricted optimal-discovery contract is not asserted.

## Part I — Scope and complexity


### 0. What has and has not been established

Q105 combines valid constructive theorems with stronger claims that do not follow from them. This resolution supplies the constructive theorems, counterexamples to the false implications, four polynomial structural synthesis routes, a compiler, and an independent checker. It does **not** certify the unrestricted optimal-discovery contract in the request.

The distinction is mathematical. Listing every meet-irreducible congruence can require exponentially many records. A universal affine quotient need not have minimum faithful dimension. An arbitrary finite poset does not inherit the polynomial lattice-embedding algorithm. General rational incidence feasibility is a rational Diophantine feasibility problem. A successful structural group action does not prove that every smaller action is impossible.

The executable distinguishes the following statements:

1. **Construction:** an explicit injective encoding, native expressions, and proofs of every requested equation on the full declared native domain.
2. **Obstruction:** a checked mathematical reason that excludes the explicitly named family or a particular factorwise lift.
3. **Unsupported:** the implemented structural pass does not decide the remaining question. This is never promoted to an obstruction.

The word “frontier” means the nondominated vectors among the emitted constructions, under the two objectives in `SCHEMA.md`. No statement of global completeness over all affine subspaces, group actions, rational projective configurations, or native programs is attached to that list.

#### Obligation-by-obligation disposition

| Requested conclusion | Exact disposition |
|---|---|
| All congruences or all meet-irreducibles, uniformly fast | Explicit exhaustive output has an exponential lower bound. A polynomial algorithm instead constructs at most n−1 separating SI quotients. |
| SI factors always give a compressed product | Injectivity and operations lift. Compression additionally requires the sum of actual scalar-port counts to be less than n; native program restrictions must survive the product construction. |
| Arbitrary relations lift factorwise | Exactly the projected-relation intersection criterion is necessary and sufficient. A four-state counterexample is supplied and checked. |
| Universal affine quotient by linear algebra | Proved and implemented over Q, F₂, F₃, F₅, F₇ for every accepted source. |
| Minimum faithful invariant quotient by the same rank calculation | False identification. The exact invariant-kernel optimization is characterized. Complete polynomial positive algorithms are supplied for the scalar subclasses specified below. |
| Minimum min/max coordinates for finite lattices | Fully decided: width(J(L)) for distributive lattices, otherwise an M₃/N₅ sublattice witness. Extra signature symbols still require native interpretations. |
| All bounded-width orders follow from the lattice construction | No such inference is valid. General order dimension is a distinct problem; dimension at most three is NP-complete. |
| Minimum group action degree for every finite group | Not claimed. Polynomial structural candidates and independently checked lower bounds are supplied; S₄ reaches the exact minimum four. |
| Low-rank orthogonal group actions | Exact rational bilinear-form actions are constructed from reduced permutation modules, with actual scalar storage counted separately from action rank. |
| Prime-order Desarguesian projective planes | Coordinatized by joins and intersections, with no assignment search over coordinate pools. Determinants handle characteristics two and three; a synthetic addition cycle gives a characteristic obstruction for every larger prime. |
| Arbitrary incidence over Q by the same method | Not claimed. Rational matroid realizability is decision-equivalent to rational polynomial feasibility, as stated precisely below. |
| Full automorphism structure of an arbitrary relation table | Not claimed. Group reports certify inner-automorphism orbits; the general orbit problem includes graph isomorphism. |
| Anti-one-hot and Tier-A absorption | Verified for the explicit grammar and complete distinct-port bank definition. Neither is advertised as a syntax-free test of whether a formula conceals a table. |
| Subsecond timings for every source | No mathematical wall-clock guarantee. Actual integer-nanosecond measurements accompany all probes, including 64-state controls. |

### 1. Exact meaning of an encoding

A source is a finite set A with total operation tables and relation tables. A target has a specified domain D, total native operations on D, and native predicates. An encoding e:A→D is **faithful** when it is injective, satisfies

\[
e(f^A(a_1,\ldots,a_k))=F_f(e(a_1),\ldots,e(a_k)),
\]

and satisfies, for every source relation R and every source tuple a,

\[
R^A(a)\iff P_R(e(a)).
\]

Thus relation preservation includes both true and false tuples. Source identities are universally quantified equations in the supplied operation symbols. Tier-A absorption means that the translated identity holds for **every assignment in D**, including assignments absent from e(A).

The input labels have no mathematical role beyond identifying table records and term symbols. Discovery recognizes algebraic laws and incidence conditions. A family parameter such as a prime p, subgroup index, chain length, or matrix order is derived from those conditions; it is not read from an input domain tag.

“Dimension” in the certificates is the number of stored scalar ports. A permutation of m letters uses m integer entries. A projective point in a plane uses three normalized homogeneous field entries. A block orthogonal action of ranks r₁,…,r_t uses Σr_i² rational matrix entries; its action rank is Σr_i. These quantities are not interchangeable.

The operation table and the encoding list are compilation data. Evaluating a native operation uses only its arguments and its declared fixed geometric parameters. It does not address the source table, branch on source labels, or retrieve a source-state-indexed output.

### 2. Four polynomial synthesis families, with exact hypotheses

The existence of polynomial algorithms on these families does not decide the union of all mathematical notions listed in Q105. Each row states the actual promise and conclusion.

| Promise on the operation/relation structure | Construction | Exact optimality or exclusion statement |
|---|---|---|
| The universal matrix-affine quotient is faithful and all its input coefficient operators are scalar | Exact universal quotient, then a separating scalar projection over Q; finite-field digit projection for a free quotient | Q minimum is 1. In the free Fₚ case the minimum is the least d with pᵈ≥n. For elementary abelian p-groups, the quotient has exactly logₚn dimensions and is minimum. |
| A finite distributive lattice with the supported additional signature | Minimum chain partition of J(L); initial-segment-length coordinates | Minimum d=width(J(L)); 2ᵈ≤n. A nondistributive lattice has no meet/join embedding into any product of chains. |
| A multiplication table whose structural subgroup list has a faithful action in the declared bounded orbit class | Coset actions, exact kernel intersection, and reduced rational permutation modules | Every emitted action is faithful. A matching factorial lower bound proves minimum permutation degree; this proves S₄’s degree four. No general minimum-degree claim is made. |
| Full collinearity of PG(2,p), p prime, and only supported additional symbols | An incidence frame, synthetic field addition/multiplication, and exact verification of the resulting coordinates | Three homogeneous coordinates are necessary and sufficient. Characteristic obstructions concern incidence over a field, independently of the coordinate algorithm’s success or failure. |

The operation/relational input is dense and has bounded arity. Arithmetic counts are polynomial in its table size. Rational arithmetic also requires polynomial bit lengths; the affine construction supplies such bounds, and the group matrices use entries 0, 1, and −1. The implementation accepts 2≤n≤64. The mathematical constructions themselves are uniform; the field list used by the affine executable and the three-orbit cap used by the group executable are explicit implementation policies.

#### 2.1 A uniform symmetric-group promise

For S_k, k≥3, the stabilizer of one letter is S_(k−1). It is generated by a cycle on the other letters and a transposition: conjugating that transposition by the cycle supplies adjacent transpositions, which generate the full symmetric group. Therefore enumeration of all ordered pairs of **group generators**, followed by subgroup closure, reaches a point stabilizer. This is polynomial in the multiplication-table size |S_k|²; it does not enumerate assignments A→{0,…,k−1}.

The coset action has k letters and trivial kernel. Any faithful action on m letters gives k!≤m!, so m≥k. Thus this promised family has a polynomial structural route to exact minimum degree. For k=4 the certificate explicitly exhibits degree four and the lower bound 24>3!. For k=2 strict permutation-degree compression is impossible.

This statement is about explicit multiplication tables. “Polynomial in k” for a succinct description of S_k would be a different input model.

#### 2.2 Why SI decomposition alone does not give S₄’s action

The normal subgroups of S₄ are 1, V₄, A₄, S₄. One can verify this list directly from the supplied multiplication table; mathematically, a normal subgroup containing a transposition contains all transpositions, one containing a 3-cycle contains A₄, and one containing a 4-cycle contains its square and, by conjugation and multiplication, A₄ and an odd permutation. The three double transpositions form V₄.

Consequently every nontrivial normal subgroup contains V₄. S₄ is already subdirectly irreducible. Its proper quotients cannot jointly separate the elements of V₄. Its four-letter action is obtained from a **nonnormal** point stabilizer and its core, not from a family of smaller normal quotients. This is an explicit limit of a congruence-only discovery strategy.

#### 2.3 Exact prime-power permutation obstruction

Let G be cyclic of order pᵏ. In a faithful permutation action its generator has order pᵏ. The order of a permutation is the least common multiple of its cycle lengths. To have p-adic valuation k, at least one cycle length must be divisible by pᵏ, so the degree is at least pᵏ=|G|. A regular action attains that degree, but the strict compression policy forbids it. The emitted element-order certificate therefore excludes **every** compressed permutation action in this case. It says nothing against affine-field encodings when the field and group allow them.

### 3. The correct complexity separations

#### 3.1 Lattice embeddings versus order embeddings

An order embedding into a product of d chains is equivalent to a realizer by d linear extensions. For one direction, give an element its positions in the extensions. For the other, sort by each product coordinate and break ties by a fixed linear extension of the source poset. Every source comparison survives, while a noncomparison has a coordinate that prevents the unwanted comparison. Thus minimizing the number of order coordinates is exactly the order-dimension problem.

Yannakakis proves that deciding whether an input partial order has dimension at most three is NP-complete [R1]. In contrast, requiring the preservation of both lattice operations on a distributive lattice yields the polynomial width(J(L)) theorem proved in the lattice section. The distinction concerns the mathematical input and required homomorphism laws, not merely the implementation technique.

#### 3.2 General real incidence

For a fixed rank-three incidence specification, introduce homogeneous coordinates (x_a,y_a,z_a) for each point a. Nonzero coordinates and pairwise projective distinction are polynomial nonvanishing conditions. Every required collinear triple imposes a zero determinant; every required noncollinear triple imposes a nonzero determinant. A nonvanishing condition f≠0 can be written existentially as fs=1 over a field. This places real realization in the existential theory of the reals.

Kim, de Mesmay, and Miltzow prove existential-real completeness already for rank-three matroid realization [R2]. Loops and parallel classes can be removed to obtain the simplification, which is realizable over a field exactly when the original matroid is realizable: duplicate nonzero vectors and zero vectors restore the removed elements. At rank three, an explicit independence description is polynomially convertible to its point distinction and collinearity data. This supplies the required hardness separation from full prime-field projective-plane coordinatization.

The lower bound does not imply that every negative input has a short certificate. It also does not prove that bounded enumeration is the only possible algorithmic method. Real algebraic decision procedures, structural obstructions, and searches are different methods; a complexity lower bound is not a mandate to use one of them.

#### 3.3 Rational incidence is a separate decision problem

Sturmfels proves that deciding rational realizability of arbitrary matroids is equivalent to deciding whether an arbitrary integer polynomial has a rational zero [R3]. His construction uses projective arithmetic; rational coordinates yield rational arithmetic values, and the incidences enforce the input equations.

Therefore a terminating decision procedure for arbitrary rational projective incidence would also decide rational Diophantine feasibility. The finite-plane coordinatization algorithm in this bundle does not supply such a procedure. This statement uses the proved reduction. It makes no assertion about the present status of Hilbert’s tenth problem over Q and does not conflate the rational problem with existential-real completeness.

Over a fixed finite field, unrestricted feasibility is decidable by finite search, but the complexity depends on the input description. A rank oracle, an explicit list of all bases, a rational matrix, and a dense rank-three collinearity table are different input models. No blanket finite-field NP-hardness statement is used here.

#### 3.4 Complete distance tables are not the asserted hardness example

Let D=(δ_ij) be a complete rational table of **squared** distances, with δ_ii=0 and δ_ij=δ_ji. This paragraph permits coincident points; a faithful encoding additionally requires δ_ij>0 for i≠j. Translate the first point to zero and define

\[
B_{ij}=\frac{\delta_{0i}+\delta_{0j}-\delta_{ij}}2,
\qquad 1\le i,j<n.
\]

If points exist, B is their Gram matrix. Conversely, a real positive semidefinite factorization B=XXᵀ gives the distances in D, since the displayed formula rearranges to δ_ij=B_ii+B_jj−2B_ij. Every factorization needs at least rank(B) columns, and a spectral or exact algebraic factorization uses that many. Hence the minimum **real** Euclidean dimension is rank(B), provided B is positive semidefinite.

Positive semidefiniteness and rank can be tested by exact rational symmetric elimination. At a positive diagonal pivot, take its Schur complement. A negative diagonal entry excludes positive semidefiniteness. If every remaining diagonal entry is zero, positive semidefiniteness requires every remaining entry to be zero: a nonzero off-diagonal entry gives a vector supported on its two indices with negative quadratic value. `theory_checks.euclidean_dimension` implements precisely this procedure.

The result is polynomial in the complete table’s size and bit length. Hardness claims about missing distances or a separate rational-factorization requirement must not be presented as hardness of this complete real-table problem. Schoenberg’s classical metric criterion is a primary reference [R4]; the explicit argument above is sufficient for the finite complete-table statement used here.

#### 3.5 Rational standard-Euclidean dimension can exceed Gram rank

Three pairwise unit-distance points have real minimum dimension two, but rational standard-Euclidean minimum dimension four.

A rational four-dimensional witness is

\[
(0,0,0,0),\quad(1,0,0,0),\quad(1/2,1/2,1/2,1/2).
\]

All three squared distances are one. Suppose a rational three-dimensional witness existed. Translate one point to zero, obtaining unit vectors u,v with u·v=1/2. A rational Householder reflection maps u to e₁: if u≠e₁, use normal u−e₁; otherwise use the identity. Therefore v can be assumed to be (1/2,a,b), with a,b rational. Its norm forces

\[
(2a)^2+(2b)^2=3.
\]

Clearing denominators gives integers r,s,t with t≠0 and r²+s²=3t². Reducing modulo three forces 3|r and 3|s, and the equation then forces 3|t. Repeating gives an infinite descent, impossible for nonzero integers. No rational three-dimensional witness exists, and smaller dimensions embed into three dimensions. The minimum is therefore four.

Allowing a positive rational bilinear form G as part of the target, instead of requiring the identity metric, changes the problem. The group module explicitly uses such G and gives a rational factor G=XXᵀ. It never claims that G has a square rational factor in its rank.

#### 3.6 General minimum group degree is not decided by the subgroup formula

For any finite group,

\[
\mu(G)=\min\left\{\sum_i[G:H_i]:\bigcap_i\operatorname{core}_G(H_i)=\{1\}\right\}.
\]

This follows by decomposing an action into orbits and identifying each transitive orbit with cosets of a stabilizer. It is an exact characterization, not by itself a polynomial algorithm for the minimum. The structural list and fixed orbit bound used here deliberately form a smaller algorithmic class. Current primary treatments give polynomial algorithms for specified classes such as groups with trivial Fitting subgroup and distinguish those results from the general Cayley-table problem [R5]. No unsupported generic NP-hardness assertion is substituted for a proof.

### 4. Anti-one-hot statements that the checker actually proves

The inherited complete-bank prohibition asks whether n **distinct scalar ports** can be assigned to n distinct source states so that each selected coordinate, after nonconstant affine rescaling, is the singleton indicator of its assigned state. An encoding with d<n ports cannot admit such an assignment. This proves the stated bank exclusion for every admitted candidate.

This criterion does not forbid every individual Boolean coordinate. It also does not forbid every truncated simplex: {0,e₁,…,e_(n−1)} has n−1 ports. The pinned predecessor schema explicitly recognizes this limitation. Bounded native expressions and full-domain laws are additional independent conditions; strict compression alone is not a universal test against lookup encodings.

The executable native programs have no source-state addresses, source-table lookups, conditional equality branches, or predicate-to-coordinate conversions. They are scalar-affine expressions, coordinatewise min/max, permutation composition and inversion, fixed rational block-matrix expressions, or projective determinant predicates. All emitted constants are typed geometric parameters. Matrix multiplication has a different grammar from a fixed jointly affine map of two matrix arguments.

The matrix-affine envelope is **proof data**, even when its canonical basis resembles a truncated indicator basis. It is not admitted as a geometric encoding merely because it was computed by linear algebra. Positive affine synthesis is restricted to the scalar-operator theorem, which is invariant under change of quotient basis. This resolves an actual reindexing defect: admitting arbitrary sparse matrices only when one arbitrary quotient basis happens to be sparse can change the answer after a source reindexing.

The policies here remain grammar-relative. A stronger prohibition against all definable singleton predicates would conflict with ordinary finite geometric examples and would require another formal definition. It is not silently substituted for the complete-bank policy.

### 5. A nonlinear rational reflection witness for R₈

The affine section proves that no field supports a faithful fixed-matrix-affine encoding of the dihedral quandle R₈. This does not exclude a rational reflection encoding.

Let the eight vectors be

\[
v_0=(1,0),\ v_1=(1,1),\ v_2=(0,1),\ v_3=(-1,1),
\]
\[
v_4=(-1,0),\ v_5=(-1,-1),\ v_6=(0,-1),\ v_7=(1,-1).
\]

On D=Q²∖{0}, define

\[
x\triangleright y=2\frac{x\cdot y}{y\cdot y}\,y-x.
\]

This is reflection of the vector x in the line spanned by y. It preserves nonzero vectors, so it is total on D. Direct exact evaluation gives v_a▷v_b=v_(2b−a mod 8); `theory_checks.py` checks all 64 source tuples with `Fraction` arithmetic. Different radii for even and odd indices avoid irrational coordinates.

The full-domain involutory quandle laws follow as follows. Let H_y denote this reflection. Then H_y y=y and H_y²=I. For every orthogonal Q, H_(Qy)=QH_yQ⁻¹, by substituting into the dot-product formula. Taking Q=H_z gives

\[
(x\triangleright y)\triangleright z
=H_zH_yx
=H_{H_zy}H_zx
=(x\triangleright z)\triangleright(y\triangleright z).
\]

Thus the obstruction is specific to **fixed jointly affine coefficients**. It must not be advertised as a reflection or Euclidean obstruction. The generic compiler’s requested cross-family probe is D₆×C₂; this R₈ construction is an additional exact mathematical witness, not an unimplemented generic quandle recognizer.

### 6. What the independent checker establishes

The checker imports only independently written verifier modules and Python’s standard library. It never imports `engine.py`, `affine.py`, `groups.py`, `lattice.py`, `projective.py`, `structure.py`, or the probe constructors.

It verifies source-table well-formedness and every supplied source equation. It checks every quotient’s operations, separation and SI claim; both directions of relation semantics; exact native evaluation on every source tuple; every claimed full-domain law proof; every collision, forbidden-sublattice, group-order, or characteristic obstruction; scalar-port compression; and the finite nondominance calculation.

For affine obstructions it recomputes the **least** invariant kernel with a homogeneous point-space construction. Checking an arbitrary invariant kernel would be unsound, since the full vector space always satisfies invariance and would manufacture false collisions. For lattice optimality it checks an explicit chain partition and an equally large antichain. For projective obstruction certificates it checks the source incidences and the forced arithmetic in characteristic zero, rather than inferring impossibility over Q merely from coordinates over Fₚ.

The checker does not verify a global absence of undiscovered encodings. It does not prove that reported elapsed times will recur. It does not treat a missing construction or a failed recognition pass as a mathematical impossibility. The second resource axis counts operation arithmetic only; it excludes relation evaluation, encoding size in bits, and compilation time.

### 7. Primary references and inspected repository context

The primary literature is used for the named external complexity results and classical context. The algorithms, displayed counterexamples, and certificate implications are proved explicitly in this document and the consolidated sections that follow.

- **[R1]** M. Yannakakis, *The Complexity of the Partial Order Dimension Problem*, SIAM Journal on Algebraic and Discrete Methods 3(3), 1982, 351–358. [DOI](https://epubs.siam.org/doi/10.1137/0603036).
- **[R2]** E. J. Kim, A. de Mesmay, T. Miltzow, *Representing Matroids over the Reals is ∃R-complete*, DMTCS 26:2, 2024. [Published article](https://dmtcs.episciences.org/en/articles/10810), [full author version](https://arxiv.org/html/2301.03221v4).
- **[R3]** B. Sturmfels, *On the decidability of Diophantine problems in combinatorial geometry*, Bulletin of the AMS 17(1), 1987, 121–124. [DOI](https://doi.org/10.1090/S0273-0979-1987-15532-7), [author-uploaded full text](https://www.researchgate.net/publication/239811628_On_the_decidability_of_Diophantine_problems_in_combinatorial_geometry).
- **[R4]** I. J. Schoenberg, *Remarks to Maurice Fréchet’s article “Sur la définition axiomatique d’une classe d’espaces vectoriels distanciés applicables vectoriellement sur l’espace de Hilbert”*, Annals of Mathematics 36(3), 1935, 724–732. [Paper](https://www.math.ucdavis.edu/~saito/data/high-dimensions/schoenberg-frechet.pdf).
- **[R5]** M. Levet, P. Srivastava, D. Thakkar, *Complexity of Minimal Faithful Permutation Degree for Fitting-free Groups*, 2025. [Full paper](https://arxiv.org/html/2501.16039v2). See also B. Das and D. Thakkar, [published SIAM article](https://epubs.siam.org/doi/10.1137/24M1685353).
- **[R6]** S. Burris and H. P. Sankappanavar, *A Course in Universal Algebra*, Chapter I §3 and Chapter II §8. [Author-hosted text](https://math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra.pdf).
- **[R7]** M. Siggers, *On the representation of finite distributive lattices*. [Author paper](https://arxiv.org/abs/1412.0011).
- **[R8]** Pinned predecessor [`carrier_discovery/PROOFS.md`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/engines/carrier_discovery/PROOFS.md), [`theory_checks.py`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/engines/carrier_discovery/theory_checks.py), and [`multipoint_carrier_discovery/SCHEMA.md`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/engines/multipoint_carrier_discovery/SCHEMA.md). These were inspected at the pinned commit. They explicitly distinguish universal affine dimension from minimum faithful dimension and define the complete distinct-port bank policy used above.

No benchmark result in this bundle is inferred from the predecessor’s elapsed times. All reported timings come from the supplied executable run.

## Part II — SI quotients, relational lifting, and lattice optimality


These notes specify the claims proved by `structure.py`, `verify_structure.py`,
`lattice.py`, and `verify_lattice.py`. All universes in these modules have at
least two elements. Operation arities are at most two; relation arities are at
most three. Identifiers are labels only.

### 1. A polynomial separating SI family

An **operation-congruence** on an algebra A is an equivalence relation θ such
that, for every basic operation f, coordinatewise θ-equivalent inputs have
θ-equivalent outputs. Write Δ for equality and ∇ for the universal equivalence.
Write Cg(a,b) for the least operation-congruence identifying a and b.

The underlying subdirect theorem and the characterization of subdirectly
irreducible (SI) algebras by a least nonzero congruence are classical; see
[Burris–Sankappanavar, Chapter II, §8, Lemma 8.2 and Theorems 8.4 and 8.6](https://math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra.pdf).
The following algorithm produces a small separating family without listing the
congruence lattice.

#### 1.1 Principal congruences

For each unary basic operation, retain its table as a unary transformation.
For each binary operation f and each c∈A, retain the transformations
x↦f(x,c) and x↦f(c,x). Start an equivalence closure with a=b. Whenever two
previously distinct equivalence classes are merged using an edge x=y, enqueue
every edge t(x)=t(y) from these transformations. Stop when no edge merges
classes.

Every enqueued edge follows from operation compatibility and previously
established equalities, so the final equivalence is a subset of Cg(a,b).
Conversely, invariance under every elementary unary transformation implies
compatibility with each basic operation: change the arguments one at a time.
Thus the final equivalence is exactly Cg(a,b). At most n−1 class merges occur.
Nullary operations impose no additional congruence condition.

The join θ∨φ of two operation-congruences is the equivalence closure of their
union. To prove compatibility, apply an elementary unary transformation to an
edge path whose edges belong to θ or φ. Each transformed edge belongs to the
same congruence as its original edge.

#### 1.2 Maximization while avoiding a pair

Fix a≠b. Initialize θ=Δ. Scan every unordered pair x≠y once. Replace θ with
θ∨Cg(x,y) exactly when the new equivalence still separates a and b.

The result is maximal among congruences separating a,b. Suppose a larger
congruence ψ also separates them. Choose x,y identified by ψ but not by the
final θ. When this pair was scanned, its proposed merge was rejected, so
θ_old∨Cg(x,y) identified a,b. Yet θ_old⊆ψ and Cg(x,y)⊆ψ, a contradiction.
Previously rejected pairs never need reconsideration because θ only increases.

Every congruence strictly above this θ identifies a,b. In A/θ, every nonzero
congruence therefore identifies the distinct quotient elements [a],[b]. The
intersection of all nonzero quotient congruences is nonzero and is itself a
congruence. It is the least nonzero congruence, proving that A/θ is SI. This
also proves that θ is meet-irreducible in Con(A).

#### 1.3 At most n−1 factors

Start with an empty selected family and meet ∇. If the current meet is not Δ,
choose a≠b that it identifies; construct a maximal pair-avoiding θ as above
and append θ. The new meet separates a,b, so its number of equivalence classes
strictly increases. There are initially one and finally n classes. At most
n−1 factors are selected.

The map

\[
e:A\longrightarrow\prod_i A/\theta_i,
\qquad e(a)=([a]_{\theta_i})_i
\]

is injective because the selected congruences intersect in Δ. Every coordinate
map is a surjective homomorphism. Thus e is a subdirect embedding into SI
quotients. An SI quotient is a homomorphic image; it need not be a direct
factor of A.

The verifier independently checks compatibility and every quotient operation
table. For each quotient and every distinct quotient pair x,y, it computes
Cg(x,y) and confirms that it identifies the reported distinct monolith pair.
Every nonzero congruence includes some such principal congruence, so this
finite test proves SI. The verifier separately checks separation of every
pair of source elements.

#### 1.4 Size and running-time bounds

Let b,u be the counts of binary and unary operations and let
T=b n²+u n+number_of_constants be the operation-table length. Elementary
translation closure uses O((b n²+u n)α(n)) union-find work per principal
congruence. There are at most n(n−1)/2 distinct generating pairs. Greedy
maximization uses at most O(n³) partition joins, each of size n. An upper bound
for discovery is therefore O(n²Tα(n)+n⁴α(n)); storage for all computed principal
partitions is O(n³+T). This bound describes arbitrary tables, not an elapsed
time guarantee.

`principal_congruence_count` counts distinct nonzero principal congruences.
The output explicitly sets both `complete_congruence_lattice` and
`all_meet_irreducibles` to false. The independent verifier uses explicit class
sets and source operation tables, not discovery's cached translations or
union-find implementation.

#### 1.5 Why exhaustive congruence output is impossible in polynomial size

Take an n-element algebra whose sole operation is the identity. Every
equivalence relation is an operation-congruence. Each partition into exactly
two nonempty classes is a coatom of the equivalence lattice and hence a
meet-irreducible. Conversely, an equivalence with at least three classes is
the intersection of two strictly larger equivalences: merge its first and
second classes in one and its first and third classes in the other.

There are (2ⁿ−2)/2=2ⁿ⁻¹−1 two-class equivalences. Therefore an explicit list of
all meet-irreducibles already has exponential length. At n=64 it has
9,223,372,036,854,775,807 records. A requirement to emit that list in polynomial
time fails from output size alone. The selected-family construction avoids
that requirement.

### 2. Exactly when product synthesis lifts

Suppose h_i:A/θ_i→D_i is an injective operation-preserving encoding into a
declared native algebra D_i. Then a↦(h_i([a]))_i is injective and reproduces
every source operation coordinatewise. If every D_i satisfies a source
equation on its full declared domain, their product satisfies it: evaluation
of every term commutes with each product projection, by induction on the
term. These conclusions require neither direct-product surjectivity nor a
list of source subsets.

Compression requires the additional inequality Σ_i d_i<n, measured in the
declared scalar ports. It is not implied by subdirect irreducibility or by
compression relative to the quotient sizes. Native program budgets and the
anti-indicator policy must also be checked after composition.

#### 2.1 Relations: weak images versus strong quotients

For a source r-ary relation R⊆Aʳ and a quotient map q_i, define its weak
quotient image R_i=q_iʳ[R]. Every member of R passes all projected tests. The
converse holds exactly when

\[
R=\bigcap_i(q_i^r)^{-1}(R_i)
\quad\text{as subsets of }A^r.
\]

This is equality relative to source tuples; it is not a claim that e(A) is
the full product. The criterion is necessary and sufficient because the
right-hand side is precisely the result of conjoining the quotient tests.
`relational_lifting` checks this equality exactly. Failure is certified by a
source tuple outside R whose projection belongs to every R_i.

A **strong** relational quotient requires the separate saturation condition
R=(q_iʳ)⁻¹(q_iʳ[R]). The implementation records this property for each selected
operation-congruence under `strong_quotients`; it does not presume it. In
particular, the operation-congruence SI theorem is not relabeled a theorem
about arbitrary relational structures.

For an explicit failure, let A=F₂×F₂ with coordinatewise addition and let
R={(0,0),(1,1)} be unary. The two coordinate kernels intersect in Δ. Both
projected unary relations are F₂. Their conjunction accepts (0,1), although
(0,1)∉R. Both coordinate kernels fail strong saturation. The executable
integration probe uses a three-element unary subset of A, whose projection
is full under every two-element quotient; this makes the lifting failure
independent of which separating pair of quotient kernels is selected.

For r≤3 the diagnostic scans the explicit relation table and its quotient
images. With t factors this takes O(t r nʳ) elementary indexing operations.

### 3. Minimum-dimensional distributive lattice synthesis

The module first tests the semilattice identities and mutual absorption of
binary operation tables. For each resulting lattice signature, it tests
distributivity. Table order determines a choice between a lattice and its
dual; no mathematical meaning is inferred from symbol names.

For a finite distributive lattice L, define

\[
J(L)=\{j\ne0 : j=x\vee y\Rightarrow j=x\text{ or }j=y\}.
\]

Discovery computes J(L) from unique lower covers. The verifier uses the
displayed join definition. Both are equivalent in a finite lattice: the join
of all strict lower elements is a unique lower cover exactly when it is
strictly below j.

The classical relation between chain decompositions of J(L) and product
embeddings is discussed in
[Trotter, *A Note on Dilworth's Embedding Theorem*, Theorems 1–2](https://workshop.tcs.uj.edu.pl/posets2011/archive/attachements/Papers/8-ProcAMS-DilworthEmbed.pdf)
and
[Siggers, *On the representation of finite distributive lattices*](https://arxiv.org/abs/1412.0011).
Here is the specific formula, certificate, and minimality proof used by the
implementation.

#### 3.1 Chain partition and coordinates

Form a bipartite graph with two indexed copies of J(L), with an edge from
j on the left to k on the right exactly when j<k. A maximum matching produces
disjoint increasing paths, hence a minimum chain partition
J(L)=C₁⊔⋯⊔C_d. Alternating reachability also produces an antichain of size d.
The checker needs no trust in the matching algorithm: it confirms that the
chains partition J(L), that each chain is increasing, and that the antichain
has d pairwise incomparable elements. The chain cover gives width≤d; the
antichain gives width≥d.

For x∈L set

\[
e_i(x)=|\{j\in C_i:j\le x\}|,
\qquad
D=\prod_i\{0,1,\ldots,|C_i|\}.
\]

Every nonzero lattice element is a join of join-irreducibles below it: if it
is not join-irreducible, decompose it into two strictly smaller elements and
induct. Therefore the set of join-irreducibles below x determines x.

For distributive L, each j∈J(L) is join-prime. Indeed, if j≤x∨y, then
j=(j∧x)∨(j∧y), so irreducibility gives j≤x or j≤y. Consequently the
join-irreducibles below x∨y form the union of those below x and y; those
below x∧y form their intersection. Their intersections with a chain C_i are
initial segments. Initial-segment intersection and union have lengths min
and max. Thus

\[
e(x\wedge y)=\min(e(x),e(y)),\qquad
e(x\vee y)=\max(e(x),e(y)),
\]

coordinatewise. Equality e(x)=e(y) gives the same initial segments in every
chain and therefore x=y. This proves faithful exact synthesis.

#### 3.2 Optimality and quantitative compression

Let p₁,…,p_w be an antichain in J(L), and suppose f embeds L into a product of
k chains preserving meet and join. If w=1, then k≥1 follows from faithfulness
and |L|≥2. For w≥2 and each i,
p_i≰∨_{j≠i}p_j by join-primality and incomparability. Thus in some coordinate
c_i, f(p_i) is strictly greater than every f(p_j), j≠i. The coordinates c_i
are distinct, since two entries cannot both be strict maxima in the same
coordinate. Hence k≥w. With w=d from the certificate, the constructed
dimension is minimum.

The 2ᵈ joins of subsets of a d-element antichain of J(L) are distinct:
join-primality detects membership of each antichain element. Hence

\[
2^d\le |L|=n,\qquad 1\le d\le\lfloor\log_2n\rfloor<n.
\]

Thus C₃×C₄ has dimension two and the Boolean lattice 2⁴ has dimension four.
This is stronger than merely saving one scalar port. The implementation
does not calculate logarithms or use floating-point arithmetic.

#### 3.3 Full-domain native semantics and equations

Native operations are coordinatewise min/max, argument projections, or
constant vectors. Every source operation must match one of these expressions;
unrecognized extra operations are reported as unsupported. Relations must
match truth, false, equality, coordinatewise ≤, or coordinatewise ≥. Every
source relation tuple is checked for both preservation and reflection.

For chain coordinate i and threshold h=1,…,|C_i|, the map
v↦[v≥h] preserves min/max and sends each constant to a Boolean constant.
Two chain values are equal iff all these threshold bits agree. A term
equation therefore holds on D exactly when its threshold translation holds
for every Boolean assignment, every i and every h. Every Boolean assignment
is realizable by assigning coordinate values 0 or h, which proves the
converse rather than only a sufficient condition.

Input equations have at most four variables. Discovery checks at most
2⁴ assignments per threshold; the verifier independently evaluates all
assignments at once using integer bitmasks. No enumeration of D or of D to
the number of variables is performed. With total equation term length s,
this costs O(16sΣ_i|C_i|). The bounded variable count is part of the schema,
not an unmentioned complexity assumption.

#### 3.4 Exact nondistributivity witnesses

The forbidden-sublattice theorem is
[Burris–Sankappanavar, Chapter I, Theorem 3.6](https://math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra.pdf).
That text calls the five-element diamond M₅; this project uses the customary
notation M₃ for its three incomparable middle elements.

The executable finds witnesses in O(n³) table work. For M₃ it searches three
distinct elements a,b,c with all pairwise meets equal to m and all pairwise
joins equal to t, with m,a,b,c,t distinct. For N₅ it searches a<b and c with
a∧c=b∧c=m and a∨c=b∨c=t, again requiring five distinct elements. Every
five-element witness is checked against all 25 meet entries and all 25 join
entries of the appropriate lattice. It is a closed sublattice, not merely a
similar order diagram.

For M₃, a∧(b∨c)=a whereas (a∧b)∨(a∧c)=m. For N₅, b∧(a∨c)=b whereas
(b∧a)∨(b∧c)=a. Products of chains satisfy distributivity on their entire
domains, so an injective meet/join-preserving map would preserve these
unequal evaluations and also identify them, a contradiction.

### 4. Boundaries that these algorithms do not remove

#### 4.1 Arbitrary order embeddings

An embedding that only preserves and reflects ≤ is a different problem from
a map required to preserve both lattice operations. For an arbitrary finite
poset, the minimum number of chain coordinates is its order dimension;
testing whether that dimension is at most three is NP-complete
([Yannakakis, 1982](https://epubs.siam.org/doi/10.1137/0603036)).
The J(L) algorithm does not solve this general minimization problem.

#### 4.2 Dedekind–MacNeille and FCA completion

Completion does not force distributivity. A finite nondistributive lattice
already is complete, so its Dedekind–MacNeille completion is isomorphic to it
and retains the obstruction above.

Completion can also have exponential output. In the formal context with
both index sets {1,…,k} and incidence i≠j, a subset S of the first set has
derived attribute set Sᶜ, and deriving again gives S. Every subset is
therefore a distinct concept extent, giving exactly 2ᵏ concepts from a k²
entry incidence table. A polynomial-time procedure cannot explicitly list
all concepts in this family in time polynomial in k.

#### 4.3 Arbitrary automorphism orbits

Listing every automorphism can require n! permutations, already for an
identity-only algebra. Output generators instead avoids that size problem,
but computing exact orbits of arbitrary relational structures includes graph
isomorphism: use the disjoint union of two connected input graphs and test
whether an automorphism orbit crosses between them. To reduce unrestricted
graphs, first add a distinguished universal vertex to each, using a unary
predicate to distinguish the added vertices. A crossing orbit exists iff
the original graphs are isomorphic.

Thus a general polynomial automorphism-orbit algorithm would give a general
polynomial graph-isomorphism algorithm. This is a reduction, not an NP-hardness
claim. For context, Babai gives a quasipolynomial algorithm for general graph
isomorphism ([primary paper](https://arxiv.org/abs/1512.03547)). No complete
automorphism computation is claimed by these four modules.

#### 4.4 Exact anti-indicator policy

The executable policy forbids a complete n-state indicator bank assigned to
n distinct scalar ports and requires d<n. Since the chain encoding has d
actual integer scalar coordinates, its dimension bound proves that a complete
bank is absent. Individual Boolean coordinates remain permitted; otherwise
the requested Boolean-lattice examples and the two-element case would need
a different policy. This statement does not claim that all imaginable
indicator-based grammars are excluded by a dimension inequality alone.

## Part III — Universal affine quotients and exact affine subclasses


This module computes the universal fixed-matrix-affine quotient over
`Q`, `F2`, `F3`, `F5`, and `F7`. It decides unrestricted matrix-affine
faithfulness over each of those fields. Positive native synthesis is restricted
to the invariant subclass in which **every descended input coefficient matrix
is scalar**. General optimization over invariant kernels is not implemented.

All arithmetic uses Python integers, `fractions.Fraction`, and modular
arithmetic. The executable tests are `python -m unittest test_affine -v`.

### 1. Precise affine grammar

For an operation of arity `k`, the mathematical family is

\[
F(x_1,\ldots,x_k)=c+\sum_{i=1}^k T_i x_i,
\]

where each `T_i` is a fixed matrix. Matrix multiplication between two variable
arguments, a reflection whose matrix depends on another argument, and a
piecewise operation are outside this family.

The emitted native subclass requires `T_i = lambda_i I`. Each output
coordinate has at most two nonzero scalar terms across all arguments. Over
`Q`, nonzero coefficients must be integers in `[-2,2]`; offsets are arbitrary
exact rational geometric constants. Over `Fp`, coefficients and offsets are
arbitrary residues. Input arities are `0`, `1`, and `2`, so the scalar
coefficient condition implies the two-term bound. The verifier checks both
conditions independently.

The permitted predicates are constant truth, constant falsehood, and binary
equality. An additional unsupported relation suppresses positive candidates;
it does not produce a claim that the algebra itself lacks an affine embedding.

### 2. Universal quotient construction

Let `A` have `n >= 2` elements, let `o` be source index `0`, and let `K` be the
field. Put

\[
V=K^{A\setminus\{o\}},\qquad v_o=0,
\]

with the other `v_a` as the standard basis. For every source operation `f` of
arity `k`, define

\[
c_f=v_{f(o,\ldots,o)},\qquad
T_{f,i}v_a=v_{f(o,\ldots,a,\ldots,o)}-c_f.
\]

These formulas define linear maps on `V`. For every source tuple, form the
defect

\[
r_{f,\mathbf a}
=v_{f(\mathbf a)}-c_f-\sum_i T_{f,i}v_{a_i}.
\]

Nullary and unary defects are zero by construction. Let `W` be the **least**
linear subspace that includes every defect and is invariant under every
`T_{f,i}`. Compute its span by exact elimination, adding images of new basis
vectors under every coefficient map until the span stops increasing. Define

\[
U=V/W,\quad u_a=v_a+W,\quad
F_f(x_1,\ldots,x_k)=c_f+W+\sum_i\overline T_{f,i}x_i.
\]

Invariance makes each `overline T` well defined, and the defect equations give
`u_{f(a_1,...,a_k)} = F_f(u_{a_1},...,u_{a_k})`.

#### Universal property

Suppose `h:A -> E` preserves every operation into an affine `K`-space with
fixed-matrix-affine operations. Translate the target so that `h(o)=0` and
restrict to the affine span of `h(A)`. The unique linear map
`L:V -> E` satisfying `L(v_a)=h(a)` obeys

\[
L(c_f)=c'_f,\qquad L T_{f,i}=T'_{f,i}L.
\]

The second equation follows by evaluating both sides on each basis vector.
Consequently `L` kills all defects, and `ker L` is invariant under every
`T_{f,i}`. Thus `W <= ker L`, so `L` factors uniquely through `U`. Conversely,
the descended operations above give an affine realization of the source map
`a -> u_a`. This proves the universal property.

#### Exact faithfulness criterion

A faithful fixed-matrix-affine realization exists over `K` if and only if the
vectors `u_a` are pairwise distinct. If `u_a=u_b` for distinct source indices,
the universal property forces `h(a)=h(b)` for every realization. If the vectors
are distinct, `U` itself is faithful and has dimension at most `n-1`.

Full collapse is the special case `dim U=0`. A positive-dimensional quotient
can still identify source elements. The implementation reports all collision
classes and one explicit pair for each field with a collision.

#### Polynomial arithmetic and bit complexity

Write `m=n-1`. The chain

\[
W_0=\operatorname{span}\{r_{f,\mathbf a}\},\qquad
W_{j+1}=W_j+\sum_{f,i}T_{f,i}W_j
\]

stabilizes after at most `m` strict dimension increases. Hence `W` is spanned
by words of length at most `m` in the coefficient maps applied to defects.
For the supported arities, each integral defect has sum of absolute
coordinates at most `4`, and every coefficient-map column has sum of
absolute coordinates at most `2`. A generating word therefore has integral
coordinate magnitude at most `4*2^m`. Exact elimination has polynomial bit
cost: determinants of these bounded matrices give polynomial bounds on the
numerator and denominator bit lengths of their reduced row echelon forms.
The number of inspected tuples is bounded by the input table size. Fixed
finite fields have the same polynomial arithmetic bound.

This proves a polynomial algorithm for the universal quotient and its
faithfulness obstruction. It does not establish a uniform wall-clock bound
for every 64-element input with arbitrarily many operations or relations.

### 3. Full ambient equational absorption

Every term over fixed-matrix-affine operations is jointly affine in its
variables, even when a variable is repeated. Thus the difference of two
terms has the form

\[
c+\sum_{j=1}^s B_j x_j.
\]

Assume the equation holds for every source assignment. Set every variable to
`u_o=0`; this gives `c=0`. Vary one variable over the `u_a` while keeping the
others at zero. Each `B_j` kills every `u_a`. Those vectors linearly span `U`,
so every `B_j=0`. The equation consequently holds on all of `U^s`.

Every emitted projection is onto its declared target affine space and
preserves the source operations. The same argument applies to its target.
The verifier nevertheless computes every term's affine coefficients
independently and compares them symbolically. Checking only finitely many
source assignments is not its proof of full-domain absorption.

### 4. Universal dimension versus minimum faithful dimension

Let `D={u_a-u_b:a != b}`. Every further affine quotient has the form `U/N`
for a subspace `N` invariant under every descended coefficient map. Its
source map is faithful exactly when `N` misses `D`. Therefore

\[
d_{\min}=\min\{\operatorname{codim}N:
\overline T_{f,i}N\subseteq N\text{ for all }f,i,
\quad N\cap D=\varnothing\}.
\]

An arbitrary invariant subspace is not itself a projection: it is the
**kernel** that must be invariant. A chosen complementary subspace need not
be invariant, particularly in positive characteristic.

The quotient dimension does not solve this minimization problem. For `n`
states with no operations, or with projection operations alone, the universal
dimension is `n-1`. The minimum faithful dimension over `Q` is `1`.

#### Rational scalar-coefficient subclass

If every descended coefficient is scalar, every subspace is invariant. For
distinct vectors `u_a` in `Q^r`, consider

\[
\ell_t(x)=\sum_{j=0}^{r-1}t^j x_j.
\]

For each distinct pair `a,b`, the polynomial `ell_t(u_a-u_b)` is nonzero and
has degree at most `r-1`, so it has at most `r-1` integer roots. Among the
integers

\[
0,1,\ldots,(r-1){n\choose2},
\]

at least one separates every pair. Testing these explicitly bounded values
constructs a separating linear functional in polynomial time; this is a
root-bound construction, not an unbounded coordinate-pool search. Its
kernel is invariant, so the projected operations remain scalar-affine.
Their offsets may be large rational constants, which the declared grammar
permits. If their scalar coefficients satisfy the grammar, this gives an
exact minimum-dimensional native realization: dimension `0` cannot separate
two source elements, and dimension `1` succeeds.

#### Free scalar-coefficient finite-field subclass

If `W=0` and every coefficient is scalar, put `d=ceil(log_p n)` and assign
source index `a` its `d` base-`p` digits. Define `P` by sending the free basis
vector `v_a` to that digit vector. These `n` vectors are pairwise distinct.
For each digit position `j`, index `p^j<n` supplies a standard basis vector,
so `P` is onto. Since scalar matrices commute with `P`, the operations
descend. Cardinality proves minimality: `Fp^(d-1)` has fewer than `n`
elements. The implementation uses integer multiplication rather than
logarithms to compute `d`.

For other faithful scalar finite-field quotients, the implementation emits
the universal realization. It claims minimality only when
`p^(r-1)<n`, which proves that no lower-dimensional vector space has enough
elements. It does not search all invariant kernels.

For a fixed supplied point set, cardinality alone need not make a linear
projection possible. In `F2^4`, the six vectors
`0,e1,e2,e3,e4,e1+e2+e3+e4` have every nonzero vector as a pair difference:
the differences have weights `1`, `2`, `3`, and `4`. Any nonzero kernel
therefore identifies a pair, although six abstract states fit in `F2^3`.
This example concerns projections of that fixed point set; its four-dimensional
span is not the universal envelope of a six-element structure without
operations.

#### Why strong compression cannot be promised for every rational action

Let a unary operation cyclically permute `p` elements, where `p` is prime.
In a rational affine realization, subtract the centroid of the finite orbit.
The operation then acts linearly and has order `p` on the span. Faithfulness
requires a nontrivial `p`-th root of unity in its minimal polynomial. The
cyclotomic polynomial
`Phi_p(t)=1+t+...+t^(p-1)` is irreducible over `Q`: after substituting `t+1`,
Eisenstein's criterion applies at the prime `p`. Its degree is `p-1`, so the
dimension is at least `p-1`. The augmentation quotient of the permutation
action attains that bound. Thus strict `d<n` does not imply `d` is much
smaller than `n`.

### 5. Reindexing and the positive admission rule

Relabeling or reindexing the source induces an affine isomorphism between
the two universal quotients. It preserves dimension, the induced collision
equivalence relation, and whether each coefficient map is scalar. It also
preserves those scalar coefficients. Nullary offsets may change with the
chosen origin; allowing arbitrary exact offsets prevents this origin choice
from changing admission.

The positive admission rule is deliberately restricted to scalar universal
coefficients. Sparse matrices in one arbitrarily chosen quotient basis do
not define an invariant admission test. For example, the isomorphic unary
tables `[0,2,3,1]` and `[2,1,3,0]` describe a three-cycle and a fixed point.
In one coordinate basis the universal operation has one nonzero coefficient
per row; in the other a row has three. Neither is admitted by this compiler,
because its universal coefficient is nonscalar. Both receive
`unsupported_basis_optimization`, and both retain their exact faithful
three-dimensional universal summaries. `test_affine.py` includes this
regression.

For admitted structures, fields, output dimensions, supported predicates,
and obstruction status are invariant under identifier renaming and source
reindexing. The literal output coordinate values are not asserted to be
canonical under isomorphism.

### 6. Two exact obstruction calculations

#### Finite groups represented by an affine binary multiplication

Translate the group identity to `0`. The left and right unit laws force
`c=0`, `M=I`, and `N=I` on the span. Therefore

\[
h(ab)=h(a)+h(b).
\]

Over `Q`, every finite-order image vector is zero, so every finite group
collapses. Over `Fp`, a faithful realization is possible exactly for an
elementary abelian `p`-group. For such a group of order `p^r`, the additive
vector realization has dimension `r`, and cardinality proves minimality.
Permutation multiplication and orthogonal matrix multiplication are different
native operation grammars; this obstruction does not apply to them.

#### Dihedral quandle R8

Suppose `x_(2b-a)=P x_a+Q x_b`, with indices modulo `8` and `x_0=0`.
Putting `u=x_1` and `v=x_2`, the case `a=0,b=1` gives `Qu=v`.
The case `b=0` gives `x_(-a)=P x_a`. Then `b=1,a=-t` gives
`x_(t+2)=P x_(-t)+Qu=x_t+v`. Thus

\[
x_{2k}=kv,\quad x_{2k+1}=u+kv,\quad 4v=0.
\]

Over `Q` or odd characteristic, `v=0`: the universal quotient has dimension
`1` and identifies the even states, and separately the odd states. In
characteristic `2`, the universal quotient has basis `u,v` with

\[
Pu=u+v,\quad Pv=v,\quad Qu=v,\quad Qv=0.
\]

Its four images `0,u,v,u+v` repeat modulo `4`; its dimension is `2`.
These formulas themselves realize the stated quotients, proving both the
upper and lower dimension bounds. Consequently no field admits a faithful
fixed-matrix-affine vector realization of `R8`. A nonlinear reflection
formula is outside this statement.

### 7. What the independent checker proves

`verify_affine.py` does not import `affine.py`. It works in the mass-zero
subspace of the homogeneous free vector space `K^A`. Its initial relations
are

\[
e_{f(a,b)}-e_{f(a,o)}-e_{f(o,b)}+e_{f(o,o)}.
\]

It closes their span under the linear maps `e_a -> e_{f(a,o)}` and
`e_a -> e_{f(o,a)}`, and under source unary maps. On mass-zero vectors these
are the same coefficient maps as in the centered construction. The checker
independently computes the least span and its canonical row echelon basis.

Merely checking that a proposed `W` includes the defects and is invariant
would be unsound: `W=V` always satisfies those tests and can falsely claim
collapse. Independent least-span reconstruction prevents this error.

For every candidate the verifier checks the field, canonical scalar
serialization, `0<d<n`, injectivity, the stated onto projection, scalar
universal coefficients, native coefficient bounds, every source operation
tuple, every source relation tuple, every asserted minimum-dimension bound,
and full-domain symbolic equality of every requested equation. For every
obstruction it verifies a distinct source pair whose difference vanishes
in the independently reconstructed universal quotient.

The inherited anti-one-hot condition forbids a **complete** `n`-state bank
using `n` distinct scalar ports. A candidate has only `d<n` scalar ports, so
it cannot be such a bank. This condition does not forbid every truncated
indicator embedding, and it is not a claim about the provenance of a basis.
No emitted operation or predicate performs a source-table lookup.

### 8. API and report fields

`affine.discover(spec)` returns
`{"summary": ..., "candidates": [...], "obstructions": [...], "notes": [...]}`.
`verify_affine.verify(spec, report)` returns `True` for a valid report and
rejects invalid mathematical claims with `ValueError`.

The source schema is `q105.spec/1`. Operations have `symbol`, `arity`, and a
flat table of output indices. The address of `(a,b)` is `a*n+b`; a constant
table is a singleton list. Relations have the same flat convention and
integer `0/1` values. Equations use an integer variable count and terms
`["v", i]` or `["op", symbol, ...arguments]`.

`summary.affine_quotients` has one record per declared field:

- `domain`, `base_index`, `dimension`, and `kernel_rank`;
- `kernel_basis`, in reduced row echelon form in `K^(n-1)`;
- canonical `coordinates`, `collisions`, and `faithful`.

A candidate has `family="matrix_affine"`, `domain`, `dimension`, coordinates,
native operation and relation descriptors, `absorbed` equation indices, and
`proof`. Operation descriptors use `kind="matrix_affine"`, `offset`, and one
square `matrices` entry per argument. Predicate kinds are `equal`, `true`,
and `false`. Projection proofs are `universal_quotient`, `scalar_projection`,
or `free_scalar_projection`; they give an explicit projection matrix and the
universal dimension. Minimum-dimension claims are included only in the proved
subclasses above.

An obstruction has `kind="forced_collision"`, its field, a distinct source
`pair`, the universal dimension, a `full_collapse` flag, and the independently
checkable least-kernel basis. Unsupported predicates, nonscalar basis
optimization, and native grammar failures are notes, not impossibility
certificates.

### 9. Scope corrections for the broader complexity request

These facts distinguish questions that must not be conflated in the main
report:

1. **Complete real Euclidean distance data.** For squared distances `D`, fix
   an anchor `0` and form `B_ij=(D_i0+D_j0-D_ij)/2`. A real Euclidean
   realization exists exactly when `B` is positive semidefinite, and its
   minimum dimension is `rank B`: any realization gives this Gram matrix,
   and a positive semidefinite Gram factor gives a realization. Exact rational
   elimination decides positivity and rank for rational `D`. This is the
   complete-table problem, not the missing-distance completion problem.
   Primary historical source: [Schoenberg (1935)](https://www.math.ucdavis.edu/~saito/data/high-dimensions/schoenberg-frechet.pdf).

2. **Rational coordinates with the standard Euclidean dot product.** Gram
   rank need not give the minimum rational coordinate count. Three mutually
   unit-distance points have real dimension `2` but rational minimum `4`.
   A rational realization in dimension `4` is
   `0,(1,0,0,0),(1/2,1/2,1/2,1/2)`. If a rational realization in dimension
   `3` existed, a rational Householder transformation could send a unit edge
   to the first standard basis vector. The other edge would be
   `(1/2,a,b)`, giving `(2a)^2+(2b)^2=3`. Clearing denominators gives
   `r^2+s^2=3t^2`, which has no nonzero integral solution: reduction modulo
   `3` forces `3|r,s`, then `3|t`, contradicting a primitive choice.
   A rational Householder transformation exists because, for rational unit
   `u != e1`, the matrix `I-2ww^T/(w^Tw)` with `w=u-e1` is rational and maps
   `u` to `e1`. Thus this argument includes its needed rational-change-of-basis
   justification. Allowing a variable positive rational Gram form changes
   the target grammar.

3. **Real projective/matroid realizability.** Rank-three real matroid
   representability is existential-real complete; see
   [Kim, de Mesmay, and Miltzow (2024), Theorem 1](https://arxiv.org/html/2301.03221v4).
   The paper states its explicit independence-set input convention. Its
   finite-field discussion also distinguishes that convention from rank
   oracles and input matrices, so a blanket finite-field hardness statement
   without an encoding is inappropriate.

4. **Rational projective/matroid realizability.** A total decision procedure
   would decide Hilbert's tenth problem over `Q`, by
   [Sturmfels (1987), Theorem, pp. 121–122](https://www.researchgate.net/publication/239811628_On_the_decidability_of_Diophantine_problems_in_combinatorial_geometry).
   The primary paper gives the reduction through finite sets of rank-three
   matroids. This note uses that equivalence and makes no claim about the
   current status of Hilbert's tenth problem over `Q`. Real realizability
   results do not by themselves establish the corresponding rational result.

The affine module does not implement arbitrary metric or projective
realizability and does not use these hardness statements as substitutes for
its explicit collision certificates.

## Part IV — Group actions and projective coordinatization


### Scope and interfaces

`groups.discover(spec)` and `projective.discover(spec)` return dictionaries with
`summary`, `candidates`, `obstructions`, and `notes`.  They receive the common
`q105.spec/1` schema.  Element and symbol strings are never interpreted.  Native
operation descriptors follow source operation order; native relation descriptors
follow source relation order.  Runtime is an integer number of nanoseconds.

`verify_groups.verify(spec, report)` and
`verify_projective.verify(spec, report)` return `True` or raise `ValueError`.
Neither verifier imports its discovery module.  They independently evaluate all
source operation and relation tuples and check the stated ambient-law proofs.

The modules synthesize the precise families below.  Failure to synthesize is
not, by itself, an impossibility certificate for a larger grammar.  In
particular, subgroup candidates with at most three coset orbits do not solve
the unrestricted minimum faithful permutation-degree problem.

### 1. Group recognition and structural action discovery

For each binary operation, recognition tests associativity, a two-sided unit,
and a two-sided inverse for every element.  Additional operations must be the
recognized product, its opposite, inverse, a projection, or a constant.  The
native relations supported here are truth, falsity, equality of two arguments,
and equality of all arguments.  Additional source data cannot silently disappear.

Let the recognized group have order `n`.  The candidate subgroup family is

\[
\mathcal H(G)=\{\langle g\rangle,\langle g,h\rangle,
 N_G(\langle g\rangle),C_G(g):g,h\in G\}.
\]

Each generated subgroup is computed by closure under its one or two generators
and their inverses.  This enumerates at most quadratically many specified
generating tuples.  It does not enumerate the power set of `G` or maps into a
coordinate pool.  There are at most `O(n²)` candidate subgroup records.

For `H` in this family, left multiplication on `G/H` gives

\[
 \rho_H(g)(aH)=gaH,
 \qquad\ker\rho_H=\operatorname{Core}_G(H)
 =\bigcap_{g\in G}gHg^{-1}.
\]

The implementation computes the actual cosets and every action permutation.
It records the kernel by testing which elements fix every coset.  Several such
actions are jointly faithful exactly when the intersection of their kernels is
`{e}`.  The subgroup/coset characterization of faithful actions is also recorded
as Proposition 1.1 of [Levet, Srivastava and Thakkar,
2025](https://arxiv.org/html/2501.16039v2).

The declared combination bound is three orbits.  Discovery examines single
actions, pairs, and the possible separating third actions.  It memoizes each
already-computed pair intersection.  Integer masks encode these computed normal
subgroups; they are not iterated over arbitrary subsets.  One witness is kept
for each feasible sorted orbit-degree pattern.  A pair that is already faithful
needs no third action: adding a positive-size orbit raises both native costs.
Actions with the same kernel are reduced to the least orbit degree, which also
weakly improves both storage and the declared matrix evaluation cost.

The operation count is polynomial: group recognition is `O(n³)`, the subgroup
family has size `k=O(n²)`, coset-action construction is `O(kn²)`, and the fixed
three-orbit combination procedure is at most `O(k³)` integer-mask operations.
These bounds make no claim about listing the entire subgroup lattice.

#### Reindexing statement

The subgroup family, action kernels, feasible degree patterns, and their costs
are invariant under group isomorphism.  Choosing a representative action or
coset ordering changes coordinates, not these data.  Permutation degree
minima and the retained orthogonal cost pairs are therefore unchanged by source
reindexing within the declared family and law fragment.  The finite ambient
law fallback is restricted to reduced words without nonidentity constants:
otherwise ambient truth could depend on the chosen embedding of those
constants.  Such a law is left unsupported rather than used to select a
label-dependent witness.

The summary reports conjugacy classes, which are inner-automorphism orbits of
the recognized group reduct. Extra named constants can prevent those maps from
being automorphisms of the full source signature. The report explicitly names
that reduct and does not claim the full source automorphism group.

#### The order-24 probes

For `S4`, the four cyclic subgroups of order three form a conjugation orbit.
The normalizer of any one has order six and its coset action has degree four.
Its core is trivial, so the action is faithful.  Any faithful degree-three
action would inject a group of order 24 into a group of order `3!=6`, which is
impossible.  The four-strand result is consequently globally minimum, although
the general discovery procedure is not a global optimizer.

`S4` is itself subdirectly irreducible: its normal subgroups are
`1 < V4 < A4 < S4`, with unique minimum nontrivial normal subgroup `V4`.
Every proper quotient kills `V4`.  Thus proper quotients cannot jointly separate
all elements, and subdirect decomposition alone does not supply this action.

For the second group probe the carrier is `S3 × C2 × C2`, of order 24.
The symmetry group of a hexagon is `S3 × C2`, so this is also its direct product
with `C2`.  One action of degree three and two actions of degree two separate
the three direct factors.  The disjoint action has degree `3+2+2=7`.
The selected subgroup family discovers this pattern and also can discover a
degree-seven pattern `(3,4)`.  These are distinct structural witnesses with the
same permutation storage cost; no global minimality of seven is claimed by the
factorial certificate.

### 2. Exact reduced orthogonal modules

For an orbit of size `k`, use the basis

\[
 b_i=e_i-e_{k-1}\quad(0\le i<k-1)
\]

of the sum-zero subspace of `Q^k`.  Its Gram matrix is

\[
 G=I+J=XX^T,\qquad X=[I\mid-\mathbf1].
\]

`G` is positive definite: `u^TGu=Σu_i²+(Σu_i)²>0` for `u≠0`.
For a permutation `p`, the induced matrix has integer entries

\[
 M(p)_{ij}=[i=p(j)]-[i=p(k-1)].
\]

This follows by writing `p(b_j)=e_{p(j)}-e_{p(k-1)}` in the stated basis.
Therefore `M(pq)=M(p)M(q)` and `M(p)^T G M(p)=G`.  A permutation acting
trivially on this sum-zero subspace fixes every difference `e_i-e_j`, and hence
fixes every index when `k≥2`.  The reduced module is faithful on each orbit's
permutation image; taking a product of these modules preserves the joint kernel.

The native domain is the product of the rational isometry groups `O(G)`.
Multiplication, inverse, and identity are ordinary block matrix operations.
The verifier checks Gram preservation and computes inverses independently by
exact Gauss-Jordan elimination.  All rational scalars are normalized pairs
`[numerator, positive_denominator]`.

**Storage dimension differs from action rank.**  A degree-`k` orbit contributes
`(k−1)²` stored scalar entries, with action rank `k−1`.  Blocks are stored
separately; unused off-block entries are not stored.  Thus:

| Action pattern | Permutation slots | Orthogonal scalar slots | Orthogonal action rank |
|---|---:|---:|---:|
| `(4)` | 4 | 9 | 3 |
| `(3,2,2)` | 7 | 6 | 4 |

Only records with strictly fewer scalar slots than source elements are emitted.
No regular permutation action of degree `n` is emitted.  The group native
programs manipulate permutations or matrices directly; they have no branch
over source-element indices and call no source table.

The `structural_cost` dictionary records scalar slots, scalar multiplication
counts for one product, and action rank.  For a matrix block of rank `r`, a
direct product uses `r³` multiplications and `r²(r−1)` additions, hence
`r²(2r−1)` scalar arithmetic operations.  The root compiler's common cost model
may additionally count the inverse and the number of source symbols.

### 3. Ambient equational laws

Every candidate must certify every requested equation.  Group expressions are
normalized as words in variables and source-group constants.  Adjacent source
constants multiply using the source group, adjacent inverse variable letters
cancel, and the identity disappears.  Equal resulting words prove an identity
in every group receiving the already-verified source-group embedding.  This
establishes validity on the full native permutation or orthogonal domain,
including all assignments absent from the encoded finite source.

For unequal reduced words without nonidentity constants, a permutation
candidate can instead enumerate all assignments in the full symmetric group,
provided there are at most 200,000 assignments.  The checker repeats that
enumeration.  It is never replaced by checking only source-group assignments.
There is no corresponding finite fallback for the infinite orthogonal domain.
Unsupported equations suppress that candidate; they are not silently absorbed.

For example, `x^12=e` holds on all of `S4`, and the finite fallback certifies it
on the four-strand permutation domain.  It is not a group-word identity, so the
orthogonal output is withheld for that specification.

### 4. Exact permutation obstruction and theoretical limit

If an element has order `p^a=n`, where `p` is prime and `n=|G|`, then the source
group is cyclic of prime-power order.  In any faithful permutation action its
image has order `p^a`.  A permutation's order is the least common multiple of
its cycle lengths.  At least one cycle length must therefore be divisible by
`p^a`, so the degree is at least `n`.  The regular degree-`n` action supplies
the matching upper bound.  Hence strict permutation compression is impossible.
The certificate records the generator, its order, `p`, and `a`; the checker
recomputes the complete sequence of powers.

This obstruction is specific to permutation storage.  It does not forbid a
compressed realization in another declared family.

No generic polynomial minimum-permutation-degree theorem is claimed.  The
primary complexity paper [Levet, Srivastava and Thakkar,
2025](https://arxiv.org/html/2501.16039v2) describes a general Cayley-table upper
bound in `NP ∩ DSPACE(log³ |G|)` and polynomial/parallel algorithms under the
Fitting-free hypothesis.  Its introduction distinguishes these results from
the general optimization problem.  A subgroup-lattice enumeration cannot be
substituted for a polynomial-time proof.

### 5. Prime-order projective coordination

The accepted relation is full ternary collinearity, including repeated points.
For distinct `a,b`, reconstruct

\[
 L(a,b)=\{c:R(a,b,c)\}.
\]

Recognition verifies `n=p²+p+1` for prime `p`, exactly `n` distinct lines of
size `p+1`, unique lines through point pairs, unique intersections of distinct
lines, and all ternary table entries.  No point names or relation names enter
these tests.

Choose a quadrangle `(O,X∞,Y∞,I)`, with no three collinear.  Declare `X∞Y∞`
the line at infinity, `OX∞` the horizontal axis, `OY∞` the vertical axis,
`O=(0,0)`, and `I=(1,1)`.  The horizontal-axis points except `X∞` form an
abstract set `K` of size `p`.  Let `U=(1,0)` be the vertical projection of `I`.

The following constructions use only joins and meets:

1. Transfer `t∈K` to `(0,t)` by meeting its vertical line with `OI` and then
   projecting horizontally to the vertical axis.
2. Construct `(1,m)` from `U` and `(0,m)`; the line `O(1,m)` meets infinity in
   the slope point `d(m)`.
3. Intersect the vertical line through `x∈K` with the line through `(0,b)` and
   `d(m)`.  Transfer its vertical coordinate back to `K`; call it `T(x,m,b)`.

These are the standard planar-ternary-ring constructions; a primary account is
[Coulter, *On coordinatising planes of prime power order using finite fields*,
Section 2](https://arxiv.org/pdf/1609.01337).

Starting from zero, repeatedly apply `x ↦ T(x,U,U)`.  Require exactly `p`
distinct points before returning to zero.  Label them `0,…,p−1` and verify
every equation `T(x,m,b)=xm+b mod p`.  Each affine point is now `(x,y,1)`;
each nonvertical point at infinity is `(1,m,0)`, and `Y∞=(0,1,0)`.
Normalize by scaling the first nonzero coordinate to one.

For `PG(2,p)`, every chosen quadrangle can be sent to this frame by an invertible
linear change of homogeneous coordinates.  Under that change the synthetic
constructions calculate ordinary field addition and multiplication.  Thus the
test necessarily succeeds, independently of all source labels.  Conversely,
success plus verification of every source tuple gives an exact incidence
isomorphism to `PG(2,p)`.

Pair-line and line-intersection tables need polynomial work.  The synthetic
ternary table uses `p³` field-label checks; direct verification of collinearity
uses `n³` exact determinant evaluations.  Arithmetic is modulo the prime `p`.
There is no exponential coordinate-map or finite-pool search.

The native domain is `P²(Fp)` with normalized homogeneous triples.  Storage is
three field scalars; the projective dimension is two.  Since `p²<n`, an
injective encoding into two raw `Fp` scalar slots is impossible by cardinality.
The supported native predicate is determinant zero.  Additional operation
symbols must be projections or constants, whose equations are checked by
normalizing every term to a variable or constant.

### 6. Characteristic certificates for prime-order planes

The exclusions hold even if a larger projective dimension is proposed. Choose
three noncollinear source points A,B,C. For any other point D, the source line
AD meets BC in a point E. In any faithful incidence encoding, E belongs to
the projective span of B,C, and D belongs to the line through A,E. Thus every
encoded point belongs to the projective plane spanned by A,B,C. The following
normalization therefore applies in every proposed ambient dimension.

Normalize a source quadrangle to

\[
 A=(1,0,0),\quad B=(0,1,0),\quad C=(0,0,1),\quad D=(1,1,1).
\]

Incidence forces

\[
 E=AB\cap CD=(1,1,0),\quad
 F=AC\cap BD=(1,0,1),\quad
 G=BC\cap AD=(0,1,1).
\]

In the order-two plane, `E,F,G` are collinear, while their determinant over the
integers is `−2`.  Every field realization must therefore have characteristic
two, excluding the rationals.

For the order-three plane, construct further

\[
 H=AB\cap FG=(1,-1,0),\quad
 J=AC\cap EG=(1,0,-1),\quad
 N=CH\cap BJ=(1,-1,-1).
\]

The source relation asserts that `E,F,N` are collinear, but their determinant
is `3`.  Every field realization must have characteristic three.  This also
excludes the rationals.  This is a derived certificate, not a declaration made
by inspecting the number of points: the verifier checks the quadrangle, every
unique join/meet intersection, the final source collinearity, and the exact
integer determinant.

For larger prime `p`, a synthetic addition cycle supplies a uniform certificate.
In the coordination frame set

\[
 U=IY_\infty\cap OX_\infty=(1,0,1),\qquad
 V=IX_\infty\cap OY_\infty=(0,1,1),\qquad
 D_\infty=UV\cap X_\infty Y_\infty=(1,-1,0).
\]

Beginning with `P_0=O`, construct

\[
 W_t=P_tY_\infty\cap VX_\infty=(t,1,1),\qquad
 P_{t+1}=W_tD_\infty\cap OX_\infty=(t+1,0,1).
\]

The source incidence table returns to `O` after exactly `p` such increments.
Any field realization therefore makes `(p,0,1)` projectively equal to `(0,0,1)`;
their nonzero integer cross-product entry has absolute value `p`.  Thus `p=0`
in that field, forcing characteristic `p`.  The verifier reconstructs all joins
and unique meets, checks the absence of an earlier return, recomputes every
integer coordinate, and checks the final cross-product gcd.  This construction
uses `p` steps and integers with `O(log p)` bits.

The positive finite-field coordinates prove realizability in the forced
characteristic.  Every recognized `PG(2,p)` therefore receives an exact
rational obstruction, including the 31-point and 57-point probes.  Failure of a
chosen coordination test is still reported as unsupported; this result is not
an arbitrary-matroid nonrealizability theorem.

### 7. Reflection-quandle boundary relevant to the assignment

This implementation uses the permitted order-24 group alternative for the
cross-family probe.  It does not claim a general quandle synthesis algorithm.
The following exact facts delimit the alternative `R8` request.

The right translation of `R8`, `r_y(x)=2y−x mod 8`, identifies `y` and `y+4`,
so that particular action is not a faithful encoding of the eight elements.
Nevertheless, a rational planar reflection realization exists.  In cyclic
order use

\[
 (1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1).
\]

For nonzero rational vectors define

\[
 u\triangleright v=2\frac{u\cdot v}{v\cdot v}v-u.
\]

Reflection across the line generated by `v` sends the vector at index `x` to
the vector at index `2y−x mod 8`.  It preserves the two possible squared norms,
which are indexed by parity.  Thus no irrational coordinate is needed for this
nonunit-vector grammar.  Restricting instead to a unit-circle encoding requires
the square root appearing at diagonal vertices.

An affine involutory quandle on a field vector space has
`x▷y=Ax+(I−A)y` with `A²=I`.  Products of right translations are translations.
In positive characteristic `p`, every nonidentity translation has order `p`;
in characteristic zero it has infinite order.  The displacement `r_1r_0` of
`R8` has order four.  It therefore cannot inject into such an affine-field
quandle.  In particular, a request for both a faithful field-affine and a
reflection output on `R8` would be inconsistent with this grammar.

The unit-sphere reflection-quandle identities have a primary exposition in
[Eisermann, *Quandle coverings and their Galois correspondence*, Section
3.6](https://pnp.mathematik.uni-stuttgart.de/igt/eiserm/publications/qcovering.pdf).
The nonunit formula above follows by normalizing only the reflecting direction;
orthogonal conjugation proves self-distributivity, and direct reflection proves
idempotence and involutivity.

### Reproducible verification

Run `python -m unittest test_geometry -v`.  Tests cover the four-strand action,
the seven-strand/six-scalar pair, prime planes through `PG(2,7)` with 57 points,
multiple opaque renamings, unsupported additional relations, full ambient laws,
prime-power obstructions, and rejection of incorrect mathematical coordinates
or certificates.  Reports use integers and rational pairs throughout.
