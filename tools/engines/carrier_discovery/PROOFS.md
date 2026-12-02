# Q97 — Canonical geometric derivation: exact theorems and impossibility boundaries

## 0. Verdict and conventions

The unrestricted request cannot hold as written. Three distinct obstacles are proved below:

1. Membership in an intrinsic operation clone does not exclude a lookup encoding. With coordinate routing and min/max, every finite algebra has such an encoding (§2).
2. A terminating discovery algorithm for arbitrary finite presentations would decide an undecidable group property (§3).
3. A realization is not a preferred realization until admissible comparison maps and a resource order have been specified (§6).

These are refutations of quantified requirements, not failures of a search. The corrected general result is the **residual separation theorem**: derive every admissible observable, then test separation of distinct states and reflection of every relation (§4). It gives a canonical evaluation construction, an initial quotient for algebras, exact finite obstruction clauses, a dimension bound, and a complete finite algorithm whenever the observable class can be exhausted effectively. It handles products exactly. It does not silently replace products by an operation language that mixes their coordinates.

The executable bundle proves and implements this mechanism for the four profiles in `SCHEMA.md`. The executable input is a finite, one-sorted, explicitly given structure with at least two states; it is not a finite presentation of a possibly infinite structure. The complete mathematical theorem is many-sorted. Broader affine, Euclidean, order, metric, incidence and wiring theorems are proved separately. A negative result from the executable profiles is never asserted for one of those broader classes without a separate proof.

An equation is a universally quantified equality of well-typed terms. A marked state in a term is a parameter, interpreted by its image under the encoding. A relation is interpreted by membership in a specified set of tuples. An embedding is injective on each sort, preserves every operation, and both preserves and reflects every relation. The word *ambient* means that a law holds on **every raw state permitted by the declared geometric domain**, not merely on encoded source states.

The symbols used to identify source operations, relations, states and laws are opaque. No theorem or algorithm branches on those symbols. Numerical state indices in JSON identify entries in a finite input; they have no geometric meaning.

## 1. The data a geometric discovery problem actually needs

### Definition 1.1 — Intrinsic semantics and admission policy

A typed geometric basis consists of:

- a family of raw state domains, indexed by explicit types and dimensions;
- typed native operations and relations with exact semantics;
- a term grammar closed under the compositions that are actually admitted;
- a declared equality or equivalence on raw states;
- admissible comparison maps between realizations.

An admission policy adds restrictions on primitive parameters, coordinate routing, formula size, and provenance. These restrictions are mathematical input to the synthesis problem. They cannot be reconstructed from the adjective “geometric.” For example, arbitrary matrices, diagonal matrices, permutation matrices, and single Householder matrices define different native classes even though all are matrices.

The four requested geometric families fit this definition without referring to a mathematical subject:

| Native family | Operations and relations | Restrictions that must be explicit |
|---|---|---|
| Affine/convex | affine maps, fixed barycentric combinations, affine inequalities, polyhedral membership | scalar versus matrix coefficients; real versus rational coefficients; total versus partial operations; convexity of raw state domain |
| Euclidean | inner products, squared distances, orthogonal projections, reflections, isometries | linear versus affine projections; single reflection versus a product; fixed normal versus normal supplied as an operand |
| Order/cone | coordinate order, min/max terms, order-defined closure maps | coordinatewise versus coordinate-mixing operations; fixed points versus the whole ordered domain |
| Incidence/wiring | rank/incidence predicates, typed joins and intersections, matching composition and inversion | field and dimension; degeneracy rules; crossings; boundary identifications; word length and coordinate routing |

The families overlap. An affine reflection is both affine and Euclidean; a coordinate projection belongs to several families. “Orthogonal families” therefore cannot mean disjoint mathematical classes.

### Definition 1.2 — Realization and absorption

For a source structure A and a basis with admission policy G, a realization consists of an injective typed map ρ and admitted native programs F_f and predicates P_R satisfying

\[
\rho(f^A(a_1,\ldots,a_k))=F_f(\rho(a_1),\ldots,\rho(a_k)),
\]

\[
R^A(\boldsymbol a)\quad\Longleftrightarrow\quad
P_R(\rho(\boldsymbol a)).
\]

For a supplied equation e, Tier-A absorption additionally requires its translated equality on the entire raw domain. Faithfulness on the image alone does not establish that requirement. Local rewriting and external evaluation require their own specified interfaces; the absence of a Tier-A realization does not by itself construct either one.

### Proposition 1.3 — Invariance and its limit

Bijective renaming of symbols and isomorphism of the finite source preserve feasibility, separating observables and resource vectors. This follows by transporting every observable along the source isomorphism. If operation languages are clones, algebraic term-definitional extensions also preserve the corresponding operation-only realizability condition: a new derived operation is interpreted by the same native term.

This does not prove invariance under an arbitrary change of sorts, an arbitrary presentation equivalence, or arbitrary relational definitions. Such a claim requires a specified translation and an admission policy stable under it. The executable relational language is the atom language in `SCHEMA.md`, not every definable relation.

## 2. Why clone membership cannot be the entire anti-table criterion

### Theorem 2.1 — Finite-table interpolation within the mixed min/max clone

Let A be any nonempty finite set with n states and finitely many finitary operations and relations. Encode state a by the standard vector e_a in Q^n. For an operation f of positive arity k define, for every b in A,

\[
F_b(x_1,\ldots,x_k)
=\max_{f(a_1,\ldots,a_k)=b}\min_{1\le i\le k}(x_i)_{a_i},
\tag{2.1}
\]

where an empty maximum is 0 and an empty minimum is 1. A nullary operation is the corresponding fixed standard vector. For a relation R define

\[
r_R(x_1,\ldots,x_k)
=\max_{(a_1,\ldots,a_k)\in R}\min_i(x_i)_{a_i}.
\tag{2.2}
\]

On the raw domain V_n={e_a:a∈A}, these programs satisfy

\[
F(e_{a_1},\ldots,e_{a_k})=e_{f(a_1,\ldots,a_k)},
\qquad r_R(e_{a_1},\ldots,e_{a_k})=1\iff R(\boldsymbol a).
\]

**Proof.** For a fixed tuple of standard vectors, exactly one source tuple makes every selected coordinate in the minimum equal to 1. Every other source tuple selects a zero in at least one position. Thus exactly the output coordinate selected by f equals 1. The relation argument is identical. All programs use only coordinate routing, min, max and constants. ∎

The raw domain itself has a uniform geometric definition independent of the operation tables:

\[
V_n=\{x\in\mathbb R^n:x_i\ge0, \sum_i x_i=1, \langle x,x\rangle=1\}.
\]

Indeed, expanding the square of the sum gives Σ_{i<j}x_ix_j=0; nonnegativity forces at most one nonzero coordinate, which must equal 1. Thus the declared mixed affine/Euclidean/order relation language can define the raw state domain as well. Every source equation true in A then holds on **every raw state in V_n**, although the program still explicitly encodes a table.

**Consequence.** Under this mixed clone, no finite T_none exists. Therefore the three demands “admit the whole mixed clone,” “clone membership alone excludes table encodings,” and “exhibit a finite total obstruction” are inconsistent.

This is not a recommendation to use (2.1). It is the exact counterexample showing why the requested anti-table premise is insufficient.

### Proposition 2.2 — The minimal mixed-operation warning

On two endpoints define f(x,y)=NAND(x,y). Neither NAND nor its relabeling NOR is a constant, a literal, a monotone Boolean function, or an affine Boolean function. Nevertheless

\[
f(x,y)=1-\min(x,y),\qquad x,y\in\{0,1\},
\tag{2.3}
\]

is a composition of an order primitive with an affine reflection. Two states are the smallest nontrivial size. Equation (2.3) is a short geometric expression, so even a valid negative certificate for each separate profile cannot be promoted to a negative certificate for the mixed language.

### Proposition 2.3 — Naturality alone does not remove the problem

The construction A↦Q^A with u(e_a)=e_{u(a)} is natural under relabeling, yet the matrix of an arbitrary unary u is its finite table written as columns. Thus equivariance or functoriality alone does not distinguish a lookup extension from a structurally constrained linear map.

The corrected criterion is **grammar-relative admission plus explicit resource accounting**. The executable policy admits only same-coordinate programs of size bounded by a function of operation arity, with no source-state-addressed branches or parameter arrays. It certifies that policy. It makes no claim to decide whether every extensionally equivalent formula was “really inspired” by a table.

## 3. Why the unrestricted terminating compiler does not exist

### Theorem 3.1 — Undecidability already in finite-strand wiring

There is no algorithm which, for every finite group presentation, always decides whether its presented group has a faithful realization by permutations of finitely many strands.

**Proof.** A group G embeds into a finite symmetric group if and only if G is finite. One direction follows because the target group is finite. For the converse, its left regular action g↦(x↦gx) is faithful and uses |G| strands: evaluating the permutation at the identity recovers g. A decision procedure for the proposed geometric realization problem would therefore decide finiteness from a finite group presentation. The Adian–Rabin theorem rules this out. Finiteness satisfies its Markov-property hypotheses: the trivial group has the property, while the infinite cyclic group embeds in no finite group. ∎

Primary source: S. I. Adian's original papers, translated in C.-F. Nyberg-Brodda, *The Adian–Rabin Theorem*, [arXiv:2208.08560](https://arxiv.org/pdf/2208.08560), preface p. 3 and the translated papers. Only this classical undecidability theorem is imported; the reduction above is explicit.

The theorem concerns finite **presentations**, not finite **tables**. On a finite table, finiteness is already given. It is invalid to use this theorem as an excuse for failing to implement a decidable finite fragment. Conversely, success on finite tables does not resolve arbitrary presentations.

### Proposition 3.2 — “Every realization” requires a quotient or a parameter space

Even three points embedded in a line give continuously many coordinate assignments. Up to affine changes of coordinate and a fixed ordering, the ratio

\[
(x_2-x_0)/(x_1-x_0)
\]

is an invariant and can take infinitely many values. A terminating finite JSON list cannot enumerate all these assignments individually. A legitimate exhaustive output must specify an equivalence relation, a parameterized family, or a finite decision summary. The executable output supplies all admitted Boolean observables and the complete frontier of their resource vectors. It does not claim to enumerate every real coordinate placement.

## 4. The general structural-to-geometric theorem

### Definition 4.1 — Admissible observables

Fix a finite many-sorted signature Σ and a set K of admissible Σ-structures. Each member of K uses declared native operations and relations. Assigning native programs to opaque operation names is part of choosing a member of K; a domain tag is unnecessary. For a Tier-A application, K must be restricted to raw structures satisfying the requested laws globally, or a separate transfer theorem must establish that condition, as Lemma 11.4 does. The embedding theorem alone does not promote image truth to ambient truth.

For a finite structure A define

\[
H_K(A)=\{(B,h): B\in K,\ h:A\to B\text{ preserves operations and positive relations}\}.
\]

Products interpret operations coordinatewise and relations by conjunction across coordinates. Empty products are admitted: they have one state at each sort and every relation is full. This is the terminal structure for positive homomorphisms. For each sort define the evaluation map

\[
\eta_A(a)=(h(a))_{(B,h)\in H_K(A)}.
\tag{4.1}
\]

### Theorem 4.2 — Exact residual separation

For finite A, the following are equivalent:

1. A strongly embeds in a finite product of members of K.
2. Every distinct same-sort pair a,b is separated by an admissible observable; and every tuple outside a source relation R is sent outside the corresponding target relation by an admissible observable.
3. The evaluation map (4.1) is a strong embedding in the full evaluation product.

If these conditions hold, at most

\[
N(A)=\sum_s\binom{|A_s|}{2}
+\sum_R\left(\prod_{i=1}^{\operatorname{arity}R}|A_{s_i}|-|R^A|\right)
\tag{4.2}
\]

coordinates are needed.

**Proof.** Given an embedding into a product, compose with every coordinate projection. Injectivity means that a distinct pair differs in some coordinate. If R is false on an encoded tuple, the product definition of R implies that it is false in at least one coordinate. These observations prove 1⇒2.

Every coordinate of (4.1) preserves operations and positive relations. The two separation conditions make it injective and make it reflect relations, proving 2⇒3. There are only N(A) obligations. Choose one witnessing coordinate for each. Their finite product remains a strong embedding, proving 3⇒1 and the bound. ∎

This is a dimension theorem, not a finite-dimension search heuristic. Once all coordinate observables are known, a failure cannot be repaired by adding arbitrarily many copies of them.

### Theorem 4.3 — Complete finite obstruction clauses

Associate a variable x_a to each state a, with the same sort. Let Γ_A be the conjunction of all source operation equations

\[
f(x_{a_1},\ldots,x_{a_k})=x_{f^A(\boldsymbol a)}
\]

and all positive source relation atoms. An assignment satisfying Γ_A in B is exactly a homomorphism A→B.

If no observable separates distinct a,b, the universal Horn sentence

\[
\Gamma_A\Longrightarrow x_a=x_b
\tag{4.3}
\]

holds in every B∈K but fails in A. If no observable rejects a false R-tuple t, use

\[
\Gamma_A\Longrightarrow R(x_t).
\tag{4.4}
\]

These clauses obstruct every product embedding. Conversely, when there is no product embedding, one of these clauses exists.

**Proof.** The first statements follow from the characterization of satisfying assignments. A universal Horn clause with atomic conclusion is preserved under products and induced substructures: if its conjunction of premises holds, it holds in every coordinate, so the conclusion does too. The original structure falsifies the clause at x_a=a. Completeness is the contrapositive of Theorem 4.2. ∎

The complete structural invariants are therefore the intersection of observable kernels and the observable closures of relations. Idempotence, mediality, Mal'tsev terms, majority terms, distributivity and orbit properties can yield shorter witnesses. They do not replace these complete invariants. The obstruction proof may be large; no polynomial-size bound is claimed.

### Proposition 4.4 — Why relations need an extra test

Injectivity of the evaluation map alone is insufficient. A two-state source with an empty unary relation can inject into a two-state target whose unary relation is full. This preserves positive relation facts vacuously but reflects none of the two negative facts. The nonrelation obligations in (4.2) are essential, not an implementation detail.

### Theorem 4.5 — Algebraic quotient and initiality

For operation-only structures let

\[
\theta_K(A)=\bigcap_{(B,h)\in H_K(A)}\ker h.
\tag{4.5}
\]

Then θ_K(A) is a congruence and A/θ_K(A) embeds in the evaluation product. The quotient map q:A→A/θ_K(A) is initial among homomorphisms from A into SP(K), the class of subalgebras of products of K. It is faithful precisely when θ_K(A) is equality.

**Proof.** Each kernel is a congruence and intersections preserve the congruence conditions. The evaluation map identifies exactly θ_K(A), so the induced quotient map is injective. Let g:A→C with C∈SP(K), and choose an embedding C→∏B_i. Every coordinate of its composite with g is an admissible observable. A pair in θ_K(A) is identified by all those coordinates, hence by g. Therefore g factors through q. The factor is unique because q is surjective. ∎

This gives an actual universal construction. The **whole ambient evaluation product** need not be initial: a map out of it can vary away from the evaluation image. The theorem's universal property belongs to the quotient/evaluation image.

For relational structures use the evaluation image with the relations induced from the target product. It can add source-false relation tuples. It is strongly isomorphic to A precisely when both conditions of Theorem 4.2 hold. Tracking only θ loses this distinction.

### Proposition 4.6 — Naturality

For a homomorphism u:A→A′, each observable h:A′→B pulls back to h∘u:A→B. The corresponding coordinate-selection map E(u):E(A)→E(A′) satisfies E(u)η_A=η_A′u. This proves that the all-observables construction is canonical under relabeling and, with the specified maps, functorial. A coordinate number chosen by a serializer has no such intrinsic significance.

The standard background for products, congruences and free constructions is Burris–Sankappanavar, [*A Course in Universal Algebra*](https://math.uwaterloo.ca/~snburris/htdocs/ualg.html). All specific residual and relational arguments used here are proved above.

## 5. Products, mixed languages and exact finite synthesis

### Proposition 5.1 — Separate failures do not imply product failure

For several families,

\[
\theta_{\bigcup_iK_i}(A)=\bigcap_i\theta_{K_i}(A).
\]

Every individual kernel can be nontrivial while their intersection is equality. For example C_6 embeds neither in a power of C_2 nor in a power of C_3, because those targets have exponent 2 or 3. The map a↦(a mod 2,a mod 3) embeds C_6 in C_2×C_3. Its injectivity follows because a difference divisible by both 2 and 3 is divisible by 6.

For relations, combine the coordinates covering the negative tuples as well. Mixed-language synthesis is a different problem: a mixed native expression can use one coordinate to compute another. Theorems 4.2–4.5 apply to the stated product interpretation, not to that extension.

### Theorem 5.2 — Effective finite observable synthesis

Suppose the finite source is explicit and all admissible observables, including their native program witnesses and strongest admitted relations, can be enumerated in a finite effective search. Then there is a terminating, domain-agnostic procedure that constructs the evaluation realization or emits a complete obstruction from Theorem 4.3.

**Proof.** Enumerate the observables; enumerate the N(A) obligations; record which observable covers which obligation. Full coverage yields an embedding by Theorem 4.2. An uncovered obligation yields (4.3) or (4.4). Every test is finite and the search exhausts its declared universe. ∎

The executable fragment realizes this theorem by enumerating **all surjections A→{0,1}**, not by trying a list of named shapes. For each map it derives the operation on bits from the source semantics. A quotient operation is admitted if and only if it belongs to the declared native function class. The program is then obtained from its normal form. No source symbol supplies a clue about its interpretation.

### Theorem 5.3 — Complete Pareto frontier for the declared coordinate resources

Let H be the finite admissible-observable set. Give each h a nonnegative additive resource vector c(h). A subset S⊆H is feasible precisely when it covers all obligations. For each feasible subset sum the resource vectors and intersect its absorbed-law sets. Componentwise cost and law-set inclusion define dominance. Exhaustive subset enumeration, or exact dynamic programming with valid dominance pruning, computes the complete finite frontier.

**Proof.** Duplicate copies of a coordinate add no covered obligation or absorbed law. Removing a duplicate cannot increase cost. Thus it suffices to consider subsets of H. The number of subsets is finite. The coverage theorem characterizes feasibility, and the stated comparison is exactly the definition of dominance. For the implemented subset-prefix algorithm, states with the same covered obligations admit the same remaining subsets; a dominated cost stays dominated after adding any such subset. Equal costs retain the least sorted witness. All implemented coordinates have positive cost in one axis, so a Pareto cover is inclusion-minimal. For the checker, choose an uncovered obligation and branch over every coordinate covering it; every inclusion-minimal cover has such a coordinate, and removing its covered obligations strictly decreases the residual set. Recursing therefore enumerates every possible Pareto cover. A previously chosen coordinate covers no residual obligation and cannot be chosen twice. Equal residual transitions with equal costs may retain the least coordinate ID. These arguments prove the pruning used by both programs. ∎

In the implemented profiles every admitted observation absorbs all supplied equations (§11), so the law-set coordinate of this order is equal for all feasible realizations. The frontier uses no weighted sum. It returns each nondominated resource vector once, with one deterministic witness. It is not the set of all minimum embeddings up to geometric isomorphism.

## 6. Canonicality, symmetry and non-uniqueness

### Theorem 6.1 — Canonical evaluation and minimum dimension can disagree

An opaque n-state set, n≥3, admits a faithful embedding in a real line. If every source permutation must extend to a Euclidean isometry of the embedded set, any faithful realization has dimension at least n−1. A regular simplex attains n−1.

**Proof.** A permutation sends any unordered pair of distinct states to any other. Thus all pairwise distances must have one common positive value d. After centering, the Gram matrix is

\[
G=(d^2/2)(I-\tfrac1n\mathbf1\mathbf1^T),
\]

whose kernel is the span of the all-ones vector and whose rank is n−1. Gram rank is the affine dimension. The centered standard vectors realize the matrix. A line can hold n distinct points without the full permutation symmetry, proving the contrast. ∎

Three states are minimal for this conflict: two points in a line admit their swap as a reflection. This is an exact obstruction to a symmetry-respecting minimum-dimensional selection, not an obstruction to canonical constructions in general.

### Theorem 6.2 — Cross-family Pareto split

Let T_split have two states and one unary operation u swapping them, with u(u(x))=x. There are faithful native realizations in:

1. the interval [0,1], by u(x)=1−x;
2. the two endpoints {0,1} with their Euclidean metric, by the same reflection;
3. the two perfect matchings on two strands, by composition with the crossed matching.

The involution law holds on every raw state of each domain. In the executable resource units their costs are respectively

\[
(1,0,0),\qquad(0,1,0),\qquad(0,0,4).
\]

No vector dominates another. The interval and the matching domain are nonisomorphic even as sets, since one is infinite and the other finite. This proves the requested cross-family incomparability after the resources are declared.

The endpoint and matching interpretations have isomorphic two-state unary reducts. Their distinction is the added metric/wiring structure and resource type, not a false claim that those reducts are nonisomorphic.

Two nonisomorphic realizations do **not** disprove the existence of a canonical or initial one. Theorem 4.5 already provides a counterexample to that inference. Initiality, symmetry equivariance, minimum dimension and Pareto optimality are different predicates.

## 7. Exact affine forcing and elimination

### Theorem 7.1 — Finite scalar-affine closure

Let S⊂R^d be finite with at least two points. If

\[
F(x_1,\ldots,x_k)=c+\sum_i\alpha_i x_i
\]

maps S^k into S, then it is either constant or has exactly one nonzero coefficient, equal to 1 or −1. A coefficient 1 gives the corresponding projection. A coefficient −1 gives reflection in the centroid of S.

**Proof.** A nonzero coefficient makes every one-variable slice injective on S, hence bijective. If K=conv(S), a slice therefore satisfies α_iK+t=K. Choose a linear functional with nonzero width on K. Width scales by |α_i| and is translation invariant, so |α_i|=1. On the other hand,

\[
K=\operatorname{conv}F(S^k)=c+\sum_i\alpha_iK.
\]

Widths add under Minkowski sum; therefore at most one coefficient is nonzero. A translation preserving a finite set is zero, proving the +1 case. In the −1 case, averaging the bijection of S gives c=2m, where m is its centroid. ∎

For a finite algebra whose operations must each be scalar-affine on the same space, all nontrivial negative operations therefore use one common involution r. Every operation must be a constant, a selected argument, or r of a selected argument. If r is used nontrivially, it can have at most one fixed state, since a point reflection fixes one point. Conversely, an involution with at most one fixed state admits an injective centrally symmetric line realization: assign distinct positive numbers to its two-cycles, their negatives to the paired states, and 0 to its possible fixed state. These conditions give a complete finite scalar-affine existence test, with no domain names.

The executable affine profile imposes the additional endpoint-observable restriction. For example the three-state involution exchanging −1 and 1 and fixing 0 has a scalar-affine realization, but no separating family of same-coordinate two-state quotients. A quotient on which the involution is a swap cannot receive its fixed state; a quotient on which it is identity identifies the exchanged pair. This explicit counterexample prevents overstating the executable scope.

### Theorem 7.2 — Universal matrix-affine quotient

For a finite algebra A={0,…,n−1} over a field K, let V=K^(n−1), v_0=0, and v_a=e_a for a≠0. For every operation f of arity k put

\[
c_f=v_{f(0,\ldots,0)},\quad
T_{fi}v_a=v_{f(0,\ldots,a,\ldots,0)}-c_f.
\]

Let W be the smallest linear subspace invariant under all T_fi and containing every residual

\[
v_{f(\boldsymbol a)}-c_f-\sum_iT_{fi}v_{a_i}.
\tag{7.1}
\]

Then the induced operations on V/W are matrix-affine, and A has a faithful finite-dimensional matrix-affine realization if and only if the quotient vectors q(v_a) are pairwise distinct. Dimension n−1 is an upper bound. Over Q this is an exact rational linear-algebra algorithm.

**Proof.** Invariance makes the induced linear maps well-defined. Relation (7.1) makes the state map a homomorphism. Conversely, let ρ be any matrix-affine realization. Define L(v_a)=ρ(a)−ρ(0). The one-variable slices imply L T_fi=A_fi L, and every residual is killed by L. Every subsequent image of a residual under the T_fi is also killed. Hence W⊆ker L. Every realization factors uniquely through the quotient on its affine span. A collapsed pair cannot be separated by any realization, and an uncollapsed quotient is itself a realization. ∎

This is a structural derivation from equations, not a menu of coordinate templates. Its admission policy permits global matrices. As Proposition 2.3 explains, that policy by itself does not prove that every matrix encoding is perceptually informative.

All source equations hold on the whole quotient: a term in matrix-affine operations is jointly affine in its variables. The encoded states affinely span V/W. Equality on every tuple of these spanning states implies equality of the two affine maps on the whole Cartesian power. This establishes ambient absorption, not just correctness at stored states.

The companion `theory_checks.py --linear SPEC.json` implements the rational construction independently of the Boolean-profile engine.

### Proposition 7.3 — Mediality has a precise scope

A single scalar-affine binary operation is medial. For F(x,y)=Px+Qy+c, the two medial expansions differ by (PQ−QP)(y−z). Thus a matrix-affine operation is medial on a spanning state domain exactly when P and Q commute on its difference span.

The finite set {0,1}² with F(x,y)=(x₂,y₁) supplies a counterexample to “nonmedial ⇒ no affine geometry”: it is matrix-affine and nonmedial. Conversely, the two-state meet operation is idempotent, associative, commutative and medial, yet cannot be scalar-affine: commutativity and idempotence force midpoint on a nontrivial affine span, and midpoint is not associative.

For different scalar-affine operations f=Σα_i x_i+b and g=Σβ_j x_j+c, their interchange equation additionally requires

\[
(\sum_i\alpha_i-1)c=(\sum_j\beta_j-1)b.
\]

Commuting scalar coefficients alone do not imply that an entire multi-operation affine signature is entropic. Nullary operations are included in this test by the executable invariant extractor.

### Proposition 7.4 — Finite strict convex closure

A finite subset of a real vector space closed under one fixed strict barycentric combination λx+(1−λ)y, 0<λ<1, has at most one point. If a≠b, iteration with one argument fixed gives infinitely many distinct points a+λ^m(b−a). A positive finite convex example must therefore use partial operations, finitely many ground affine constraints, or an infinite source algebra described finitely. An infinite ambient domain alone does not remove the finite-image closure obstruction; a nontrivial total finite midpoint table over a finite field is a negative real-affine probe.

## 8. Euclidean forcing and metric obstructions

### Theorem 8.1 — Finite families of linear orthogonal projections

A finite set with unary maps p_1,…,p_r admits an injective realization in a finite-dimensional real inner-product space in which each p_i is a **linear orthogonal projection** if and only if all p_i are idempotent and commute pairwise.

**Necessity.** Restrict the proposed operators to W=span(ρ(A)), which they preserve. For two projections P,Q, the operator T=PQP maps the finite set ρ(A) to itself. Its powers are eventually periodic on that set and hence on W: T^m=T^(m+s) for some m,s>0. But T is self-adjoint with spectrum in [0,1]. Its eigenvalues therefore belong to {0,1}, so T is a projection.

For v∈im P, if Tv=v then ||Qv||²=〈Tv,v〉=||v||² and hence Qv=v. If Tv=0, the same identity gives Qv=0. Decomposing im P into these eigenspaces shows that Q preserves im P; self-adjointness then makes Q preserve ker P. Thus PQ=QP.

**Sufficiency.** On Q^A define E_i(e_a)=e_{p_i(a)}. These are commuting idempotents. Their joint eigenspace projections are

\[
C_\epsilon=\prod_{i:\epsilon_i=1}E_i\prod_{i:\epsilon_i=0}(I-E_i).
\]

They sum to the identity, have pairwise zero products, and have rational entries. Choose a rational basis in each nonzero image. In the concatenated basis every E_i is diagonal with entries 0 or 1, hence orthogonal for the standard inner product. Distinct basis vectors e_a remain distinct after this invertible coordinate change. If r>0, the composite p_1⋯p_r fixes some a_0 under every p_i; use the invariant span of e_a−e_a0 to obtain dimension at most |A|−1. With no maps, any marked a_0 gives the same bound. ∎

A finite witness p_i(p_j(a))≠p_j(p_i(a)) rules out every finite dimension. The qualification “linear” is essential: the two affine constant projections to distinct points are idempotent but do not commute and are geometrically valid.

### Proposition 8.2 — Reflections and their generated clone differ

A single reflection is involutive. A product need not be. On a rational three-dimensional Euclidean space, swapping coordinates 1↔2 and 2↔3 gives two hyperplane reflections whose composition is a three-cycle of order 3. More generally, any finite permutation acts orthogonally on its standard basis, so finite torsion is not an obstruction to an orthogonal action.

The three unoriented normal lines generated by (1,−1,0), (0,1,−1), and (1,0,−1) are closed under Householder reflection. On their line labels the operation is the three-state dihedral quandle. This is a table-free geometric realization even though the executable endpoint profile rejects that source. The companion checks the reflections using exact fractions.

Non-involutivity obstructs assigning a source operation to **one** reflection with the specified operand roles. It does not obstruct the whole reflection-generated clone. Projections, normal-line reflections, point reflections and reflections of vectors have different identities; they are not interchangeable.

### Theorem 8.3 — Exact Euclidean metric criterion

Let n≥1 and let D be a symmetric rational n-by-n matrix of proposed squared distances, with diagonal zero. Put J=I−11^T/n and G=−JDJ/2. The distances are realized by points in real Euclidean space if and only if G is positive semidefinite. They are realized injectively when additionally D_ij>0 for i≠j. The least affine dimension is rank G.

**Proof.** Center any realization and place its coordinate vectors in rows of X. Expanding squared distances and multiplying by J gives G=XX^T, which is positive semidefinite with rank equal to the affine dimension. Conversely a positive semidefinite G factors as XX^T. Since G1=0, the rows may be taken centered. Expanding their squared distances recovers D: double-centering loses only terms of the form u1^T+1u^T, and the zero diagonal fixes those terms uniquely. Positive off-diagonal D makes the points distinct. ∎

For rational input, elimination gives an exact LDL^T certificate. Positive rational diagonal entries may be represented by algebraic square roots, or by rational coordinates with a rational positive definite inner product. A negative rational quadratic value v^TGv<0 is an exact obstruction at every dimension. The four-cycle metric with edge distances 1 and opposite distances 2 has such a witness v=(1,−1,1,−1), with v^TGv=−4.

Historical source: I. J. Schoenberg, [*Remarks to Maurice Fréchet's article…*](https://www.math.ucdavis.edu/~saito/data/high-dimensions/schoenberg-frechet.pdf), Annals of Mathematics 36 (1935), Theorem 1. The proof needed here is given above.

## 9. Order, lattice, incidence and wiring consequences

### Theorem 9.1 — Finite lattices and literal min/max

A finite lattice L embeds with its meet and join interpreted by coordinatewise min and max on real chains if and only if L is distributive.

**Necessity.** Min and max on a chain satisfy both distributive identities; products and sublattices inherit them.

**Sufficiency.** Let J(L) be the nonzero join-irreducible elements. Every x is the join of the join-irreducibles below it, by induction down the finite order: a nonzero element that is not join-irreducible is a join of two strictly smaller elements. In a distributive lattice, a join-irreducible j is join-prime: if j≤x∨y, then j=(j∧x)∨(j∧y), so j≤x or j≤y. Consequently

\[
\rho(x)_j=\mathbf1[j\le x]
\]

preserves both meet and join. It is injective because x is recovered as the join of the indicated j's. Its image is exactly the downsets of J(L): for a downset D, join-primality implies that the join-irreducibles below ⋁D are exactly D. ∎

A failed distributive identity on a triple is a finite, dimension-independent obstruction. In M_3 choose three distinct atoms a,b,c: a∧(b∨c)=a while (a∧b)∨(a∧c)=0. In N_5 take 0<a<b<1 and 0<c<1 with c incomparable with a,b: b∧(a∨c)=b whereas (b∧a)∨(b∧c)=a.

This proves the theorem without relying on a named lattice detector. The engine receives only the opaque operations and derives all admissible quotient coordinates. A formalized version of the classical result is [Matthew Doty, *Birkhoff's Representation Theorem for Finite Distributive Lattices*](https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html), including links to the proof document.

### Theorem 9.2 — Complete order existence beyond literal meet and join

For operation-only finite structures, existence of an embedding by **coordinatewise real min/max polynomials with arbitrary fixed scalar constants** is equivalent to existence of an embedding by the executable Boolean order observations.

**Proof.** Given a real coordinate h, compose it with thresholds b_t(a)=1[h(a)≥t]. A threshold commutes with min and max and sends each polynomial constant to 0 or 1. Hence every nonconstant b_t is a homomorphism into a Boolean lattice-polynomial algebra. Every pair separated by h is separated by a threshold. Take finitely many thresholds and apply Theorem 4.2. Conversely, a Boolean lattice polynomial is a min/max polynomial on [0,1], and its values on encoded endpoints are unchanged. ∎

This is an all-finite-dimension **existence** theorem. It is not a theorem about minimum real-chain dimension: a three-state chain needs one real chain coordinate but two Boolean coordinates. It does not cover coordinate mixing, arbitrary monotone maps, or arbitrary relation formulas. Relational completeness remains exactly that of the declared atom language.

### Proposition 9.3 — Coordinate order and order dimension

For a finite poset P with at least two states, its minimum number of real-chain coordinates equals the minimum number of linear extensions whose intersection is its order.

**Proof.** A family of linear extensions gives coordinates equal to the rank in each extension. Conversely, for every coordinate of an order embedding, sort by that coordinate and break ties using a fixed linear extension of P. These are linear extensions. If x is not below y, some coordinate has x>y, so the corresponding extension reverses the proposed comparison. Thus their intersection is exactly P. ∎

For the standard example S_m, with a_i<b_j exactly when i≠j, each linear extension can reverse at most one pair (a_i,b_i): reversing two would contradict a_i<b_j and a_j<b_i. Hence at least m coordinates are required. The coordinates a_i↦e_i and b_j↦1−e_j give an embedding in m coordinates for m≥3. The six-state probe realizes m=3 and certifies the lower bound through complete obligation coverage.

### Proposition 9.4 — General Galois closure is broader than distributive min/max

Every finite lattice is isomorphic to the fixed-point lattice of a closure operator on a finite powerset. Define c(X)={a∈L:a≤⋁X}. It is extensive, monotone and idempotent. Its fixed sets are exactly principal ideals ↓x, their meet is intersection, and their join is c of union. This proves the claim.

Thus a non-distributive lattice obstruction for literal min/max cannot be transferred to an arbitrary native Galois-closure basis. If the closure map is supplied by an arbitrary source-indexed table, its admission must be justified separately. The executable order profile does not include arbitrary closure maps.

### Theorem 9.5 — Real incidence has an exact polynomial formulation

For n labeled projective points with specified pair distinctness and collinearity/noncollinearity triples, existence in some finite real projective dimension is equivalent to feasibility of an explicit finite polynomial system in n vectors of length at most n.

Use nonzero vectors v_i. Require Σ_jv_ij²>0. Distinct projective points are enforced by a positive sum of squares of their 2×2 minors. A collinear triple has all its 3×3 minors zero; a noncollinear triple has the sum of their squares positive. Every realization spans a vector space of dimension at most n, giving the bound. Conversely a solution gives exactly the required projective incidences.

Over real algebraic numbers this is a decidable real-closed-field problem. A real solution exists if and only if a real-algebraic solution exists, by elementary equivalence/quantifier elimination. This does **not** assert the same result over Q. Nor does a search through rational coordinates establish a negative certificate over the reals.

Source for the decision theorem: Alfred Tarski, [*A Decision Method for Elementary Algebra and Geometry*](https://www.jstor.org/stable/jj.8501420), especially §2. This bundle does not implement general real quantifier elimination. The polynomial formulation is a mathematical characterization, not a claim that `engine.py` is a general incidence solver.

### Proposition 9.6 — A field-sensitive incidence obstruction

The Fano incidence structure, with seven pairwise distinct points and with its specified collinear and noncollinear triples both respected, has no projective realization over a field of characteristic different from 2, but has one over F_2. The seven positive collinearities alone would not suffice: they could all hold on one projective line.

**Proof.** Label three required noncollinear points A,B,C and use their nonzero vectors as a basis of their three-dimensional span. All the other points are forced into that span by the listed incidences, even if the initial ambient dimension is larger. Normalize D∈AB and E∈AC to D=A+B and E=A+C; all needed coefficients are nonzero because points are distinct. Let G lie on CD and BE. Its three basis coefficients must be equal and nonzero, so G=A+B+C. If G also lies on AF with F∈BC, then F=B+C. The final required collinearity D,E,F would force

\[
\det\begin{pmatrix}1&1&0\\1&0&1\\0&1&1\end{pmatrix}=-2=0,
\]

which is impossible unless the characteristic is 2. Over F_2 the seven nonzero vectors supply the realization and all claimed incidences can be checked by determinants. ∎

### Proposition 9.7 — Literal permutation composition

A finite algebra with a designated binary product, identity and unary inverse has a faithful realization by finite perfect-matchings, interpreting those operations respectively as literal matching composition, the identity matching and matching inversion, if and only if those operations form a group. Necessity follows from the group laws of bijections. Sufficiency is the left regular action, whose injectivity and homomorphism law were proved in §3.

This statement proves a faithful operation embedding and automatically absorbs the group axioms. Additional source identities need not hold on the whole symmetric group: an abelian subgroup does not make all ambient permutations commute. Those identities require a restricted raw domain or the law condition on K from §4.1. The statement fixes the operand roles and the operation as **literal composition**. A nonassociative operation might still be a different group word, such as conjugation. A single-reflection obstruction, a literal-composition obstruction and an obstruction to their whole term clones are different claims. One-copy planar wiring with no crossings is narrower again; no unqualified planar-wiring classification is asserted here.

## 10. The minimal total obstruction for the executable suite

### Theorem 10.1 — T_none

Let T_none be the two-state NAND algebra. It has no faithful realization in any finite direct product of the four profiles of `SCHEMA.md`.

**Proof.** The only surjective Boolean observations are identity and bit reversal. They induce NAND and NOR, respectively. Each depends on both arguments, excluding constants and literals. Each sends (0,0) to 1 and (1,1) to 0, excluding monotone lattice polynomials. Each has odd XOR-sum over its four values, whereas every parity function c⊕ax⊕by has XOR-sum zero. Thus no observation is admitted in any profile. The distinct-state obligation remains uncovered even in the union of the four families. Apply Theorem 4.2. ∎

Two states are minimal among nontrivial inputs. This proves a total obstruction to **the declared product suite**. Formula (2.3) proves that it is not a total obstruction to arbitrary combinations of the broader primitives. No claim to the latter survives the counterexample.

The same algebra is also obstructed in every dimension for general matrix-affine binary maps, by its mixed-difference relation v_1+v_0=2v_1; for one normal-line reflection by left involutivity; for coordinatewise min/max by monotonicity; and for literal permutation composition by associativity. Those separate atomic-role statements still do not exclude mixed terms.

## 11. Proof of the executable certificate calculus

### Lemma 11.1 — Quotient operations are derived uniquely

For a surjection h:A→{0,1}, an operation f descends through h if and only if any two input tuples with the same h-values have the same output h-value. When it descends, its Boolean truth function is unique, since every Boolean tuple has a lift. The engine computes this function; it does not accept one from the user.

Native membership is exact:

- affine/Euclidean endpoint programs: the function is a constant or a selected variable, possibly complemented;
- order: the function is monotone; its minimal true subsets form its unique antichain normal form;
- wiring: f(x)=f(0)⊕Σ_i(f(e_i)⊕f(0))x_i over F_2, checked on every Boolean tuple.

The nullary case is a constant. Each program uses only argument indices and fixed endpoint values. There is no source-state index in a program.

### Lemma 11.2 — Strongest native relation

For each h and source relation R, let P_hR be the conjunction of every admitted atom true on every tuple in h(R). It preserves every positive source fact. Any admitted conjunction preserving those facts has a subset of these atoms, so P_hR implies it. Therefore if a coordinate with any admitted conjunction can reject a negative source tuple, its strongest conjunction does too. Replacing every coordinate relation by P_hR loses no possible embedding.

When R is empty, the false atom belongs to the conjunction and rejects every tuple. The empty conjunction denotes true. The program enumerates the full fixed atom language, including all nonempty parity subsets for wiring. Relation atoms are sorted canonically; duplicate or omitted atoms invalidate a certificate.

### Lemma 11.3 — Constant observations are unnecessary here

For |A|≥2 a constant Boolean observation separates no pair. If R is nonempty, preservation of a positive tuple forces its predicate true on the only tuple of bits that this observation can produce, so it rejects no negative tuple. If R is empty, every nonconstant observation uses the false atom and already rejects all its tuples. Every faithful product for a nontrivial source needs nonconstant observations to separate states. Therefore constant observations can be discarded without changing feasibility for the declared profiles.

This justifies searching all 2^|A|−2 surjections. It does not justify excluding constants in an arbitrary other basis.

### Lemma 11.4 — Source equations become ambient equations

Every assignment of Boolean values to the variables of an equation lifts, variable by variable, to a source assignment. Operation preservation and interpretation of marked parameters show that a source-valid equation holds on every Boolean assignment in every admitted observation.

In the affine profile, every term reduces to a constant, a variable or a complemented variable. Agreement on all Boolean assignments is agreement on the full interval. In the order profile, every term has a unique monotone antichain normal form. Agreement on Boolean assignments implies equality of these forms and therefore equality on every bounded distributive lattice, including [0,1]. The Euclidean endpoint and wiring raw domains already have exactly two states. Thus all supplied equations are Tier-A in every admitted observation and every product of them.

The checker independently verifies native equations by normal forms. It does not equate a finite source-table check with a proof of a continuous identity.

### Theorem 11.5 — Soundness, completeness and termination

For every source accepted by `SCHEMA.md`, `engine.py` terminates mathematically and emits exactly all admitted observations, the correct profile and combined realizability verdicts, and the complete Pareto resource-vector frontier. `checker.py` accepts that certificate. If a certificate is accepted, all its claims hold in the declared profiles, and its observation universe and frontier are complete.

**Proof.** Source validation is finite. There are finitely many surjections, source tuples, native atoms and Boolean functions for each source arity. Lemmas 11.1–11.3 characterize exactly the admitted coordinates and predicates. Coverage is therefore exactly the hypothesis of Theorem 4.2. Lemma 11.4 proves the absorption ledger. Theorem 5.3 proves the frontier calculation. The checker reconstructs the source semantics, the complete observable universe and coverage, and computes the same frontier with a separate residual-obligation recursion. It also independently reduces equation terms. Exact comparison rejects omission, addition or mutation of any semantic claim. ∎

Termination is a mathematical statement for each finite accepted input, not a promise of a useful running time on arbitrarily large tables. The search is exponential and can exhaust machine resources. Resource exhaustion is not an impossibility proof. Neither program converts it into one.

### Proposition 11.6 — The trust boundary of a self-contained certificate

A certificate including its own source can prove facts about that source, but cannot authenticate which source the user intended. An attacker can replace both the source and all corresponding proofs. Hence `--spec ORIGINAL.spec.json` binds verification to the requested input. The digest prevents unnoticed byte-semantic changes within the claimed canonical JSON input; the separately supplied source establishes the external binding. The forgery suite tests both directions: a valid substituted-source certificate can pass without an external source and must fail against the original.

### Singleton and many-sorted boundary

The general theorem covers singleton sorts and multiple sorts. A singleton geometric domain has unique operations of each type and may assign each relation either full or empty as required; all equations then hold. An empty product alone gives only the full relations, so empty relations need that explicit native false predicate. This case is mathematically trivial but is not silently accepted by the version-1 executable schema, which requires one sort and at least two states. Cross-sort operations likewise require typed enumeration of all sort maps, not ad hoc source-name recognition.

## 12. Freeze, holdout and what verification establishes

Before the holdout is constructed, `FREEZE.json` records hashes of the engine, checker, schema, this proof file, and the training/protocol files. A separate agent then creates an opaque hybrid source not present in the training set. Its first engine invocation and first checker invocation are recorded verbatim with exit status and program/source hashes. No frozen file is modified to make that result pass.

Hashes establish identity of the frozen bytes and the recorded source. They are not an independent timestamp or a proof that every possible observer was ignorant of the holdout. The task transcript and separate-agent construction provide the chronology; the receipt does not claim external cryptographic attestation of blindness.

The adversarial suite rejects forbidden table payloads and opcodes, false exclusions, missing observations, collisions, wrong relation reflection, dropped equations, source substitution, malformed numeric data and altered frontiers. These tests verify concrete admission and soundness boundaries. They do not establish a semantic classifier for all possible table encodings, which §2 disproves as a consequence of clone membership alone.

## 13. Exact coverage of the request

| Requested claim | Resolution |
|---|---|
| One framework for the four native families | Typed native semantics plus explicit admission policy (§1) |
| Clone membership itself rules out table cheats | False; exact universal interpolation counterexample (§2) |
| Structural forcing without domain tags | Residual equality/relational separation, evaluation construction and Horn obstructions (§4) |
| Canonical carrier versus initial/minimal carrier | Quotient universal property and naturality, with symmetry and Pareto counterexamples (§§4–6) |
| Non-entropic blocks all affine geometry | False for general matrices and for multi-operation affine constants; exact corrections (§7) |
| Torsion/non-involutivity blocks a reflection clone | False; single-reflection scope and finite orthogonal construction (§8) |
| Non-distributivity blocks all order/closure geometry | False for arbitrary closure maps; exact min/max theorem (§9) |
| Every separate basis fails, so every combination fails | False for both products and mixed terms; distinct counterexamples (§§2,5) |
| T_split | Two-state involution with explicit nonisomorphic interval/wiring domains and Pareto vectors (§6) |
| Finite T_none under all unrestricted combinations | Inconsistent with the clone-only premise (§2); minimal relative T_none supplied (§10) |
| Unrestricted total compiler from arbitrary presentations | Impossible by a direct undecidability reduction (§3) |
| Exact standalone compiler and independent checker | Complete for the specified finite observable profiles (§11), with broader rational affine derivation in the companion |
| Universal full-family completeness demonstrated by probes | Not asserted; probes validate claims and expose scope failures, not universality |

The corrected theory is complete at the quantified level stated in each theorem. The bundle does not claim a solver for arbitrary rational incidence, all normal-line reflection configurations, all finite permutation-word algebras, arbitrary Galois closures, or all semantic equivalences of presentations. Those problems cannot be marked solved by the finite profile experiment.
