# Q67 resolution — Inverse law absorption and universal geometric substrates

**Question:** Q67-request-01  
**Context:** DiagramaticMaximaliism, commit b228ca4.  
**Deliverables:** this resolution, PROOFS.md, the standalone Q67-verifier.py, formal JSON specifications and certificates, and the unit/mutation suite.

**Second-pass corrections and completions.** This revision adds three inverse results beyond verification of supplied witnesses: an Alexander construction recovered from a finite Latin operation table (D7a), a polytope-to-submodular-function construction with an independent edge criterion (P4a), and an intrinsic criterion for global smooth leaf quotients (C3a). It also supplies the Möbius-band obstruction (C3b), corrects singleton order-coordinate minima to zero, states the semantic definability hypothesis needed for real quantifier elimination, and fixes strict certificate validation. The proofs and executable below include these changes.

## 1. Mathematical answer

There is no general theorem identifying “initial”, “minimum-dimensional”, and “canonical” absorbing substrates. They are different properties. An initial realization can require strictly more dimension than every minimum-dimensional realization, and distinct minimum-dimensional realizations can have no native comparison in either direction. Concrete examples below prove this within ordinary coordinate min/max geometry and finite XOR coordinates.

There are nevertheless exact inverse theorems once the native interface is part of the input:

- separating homomorphisms and congruences characterize fixed-factor coordinate embeddings;
- cardinality and fiber intersections distinguish a full Cartesian product from an embedded subalgebra;
- convex semicube cuts characterize partial cubes, with a sharp Hamming dimension;
- order dimension is the sharp threshold for coordinate-order embeddings;
- the pointed principal isotope gives a complete table-only inverse for finite Latin Alexander realizations;
- positive slack rank characterizes exposed-face incidence dimension;
- affine rank characterizes faithful convex-mixture dimension;
- prefix-compatible support faces, equivalently root edge directions, characterize submodular base polytopes;
- regular first integrals and Frobenius give the exact local level-set criteria;
- a closed embedded leaf relation with submersive projections gives the exact global quotient criterion; projectability gives the symmetry-reduced field criterion;
- synchronized covers have an exact transversal/chromatic characterization;
- finite searches and bounded semialgebraic templates are decidable, whereas allowing unbounded PL subdivision yields a geometric undecidability boundary.

The proposed examples need several corrections. CRT coordinates on Z/6Z preserve both ring operations in one pane. Z/4Z is obstructed only in reduced-factor media, not in every coordinate medium. A nonassociative loop cannot become associative by using additional panes. Damping cannot become energy conservation by using additional panes. A symmetry quotient cannot be called an exact encoding of individual phase states. The Shannon cone cannot be called the exact entropy range.

These corrections are mathematical conclusions, not omitted obligations.

**Scope of resolution.** PROOFS.md proves the results for the explicit interfaces stated below and gives counterexamples to the unrestricted conclusions. The informal class names in the request do not specify all native grammars or geometric morphisms; this document does not claim an exhaustive classifier over every possible grammar bearing those names. In particular, it does not claim to have solved arbitrary smooth global integrability, or to supply a total synthesis algorithm for the undecidable PL extension. Those claims would exceed, or contradict, the proved results.

## 2. One inverse contract across all domains

A theory alone does not determine an absorption problem. Fix a semantic model or indexed family; candidate and legal states; required laws; native raw domains, equality, operations and predicates; preparation and readout templates; admissible geometric maps; and a dimension or resource cost. PROOFS.md F0–F1 retains Q56's distinction between candidate and legal states.

For every proposed realization apply the same five tests:

1. **Native admissibility.** Its raw state domain and operations are permitted by the declared grammar. Restricting to an externally enumerated list of legal states is not silently free.
2. **Semantic adequacy.** Preparation ρ and readout d satisfy dρ=id on legal semantic states, and the required operation/domain/relation diagrams commute.
3. **Uniform law absorption.** A Tier-A law follows on every well-formed native configuration from that interface's rules and ambient theorems. Testing an identity on one source table is not a proof of this universal claim.
4. **Exactness when claimed.** Every raw state decodes legally and d is injective. Together with dρ=id, this is exactly Q56's coverage condition.
5. **Declared universality and cost.** Specify which geometric maps count as arrows and which dimension is minimized. Coordinate count, affine dimension, manifold dimension and number of underlying function arguments are different costs.

These tests apply to discrete tables, convex polytopes, smooth flows and pane links without changing the meaning of exactness. In the executable, the input tag selects a documented interface; it does not infer native status from a subject's name.

## 3. Universal realizations: exact conclusions

### 3.1 The realization category

PROOFS.md F1 defines the category with native operation-preserving arrows satisfying d' f=d. It also defines the optional preparation-preserving marked category. These agree on exact realizations. On that exact subcategory any arrow has the forced state action

\[
f=\rho' d.
\]

Consequently, when arrows are identified by state action, an exact realization is initial exactly when all of its forced comparisons are admissible geometric maps. Merely choosing semantic homomorphisms as arrows erases the geometric distinction: every exact realization then compares isomorphically with every other.

For an indexed theory, F1.4 defines native realizations as functors with natural preparation and decoding, and comparisons as decoding-preserving natural transformations. Initial realizations in the individual fibers transport uniquely and compatibly under semantic renamings, provided the native grammar permits that transport. This establishes canonical transport up to unique geometric isomorphism. It does not supply transport under arbitrary noninvertible semantic maps or an effective uniform synthesis protocol; those require additional hypotheses.

For a locally small complete realization category, an initial realization exists if and only if it has a weakly initial set. F1.2 proves this by a product and an equalizer of endomorphisms. Completeness and the solution-set condition must hold in the actual native category; bounded dimension does not imply them.

Initial objects of the ordinary comma categories (A↓U), for every A, are equivalent to a left adjoint to U. Exact absorption is a stricter problem. An invertible adjunction unit gives an exact universal realization, but a free construction with a noninvertible unit can add semantic states. F2 proves both the adjunction statement and this distinction.

### 3.2 Initial dimension can exceed minimum dimension

Let C_n be the n-element chain, n≥3. Admit finite coordinatewise increasing point sequences, native coordinate min/max on those points, and label-preserving affine maps between their affine hulls.

The minimum affine dimension is 1. The initial dimension is n−1: the staircase points

\[
0,\ e_1,\ e_1+e_2,\ldots,e_1+\cdots+e_{n-1}
\]

are affinely independent, and therefore admit a unique affine map to every target point sequence. Conversely, any initial realization must map to this staircase and therefore have dimension at least n−1.

For n=3, (0,1,2) and (0,1,3) are incomparable one-dimensional minima. A comparison fixing the first two points must be the identity, which cannot send the third point correctly. The initial staircase triangle has dimension 2. Thus there is no realization that is both initial and minimum-dimensional in this example.

The verifier checks all nine comparison questions among these three realizations, their affine-map certificates, their ranks, and all native lattice identities used in the control.

### 3.3 A finite coordinate version

For A=F_2² and onto native coordinates A→F_2, the three coordinate homomorphisms are x, y and x⊕y. Any two give an exact two-coordinate realization. Different pairs are incomparable when native arrows may only select coordinates. The evaluation into all three coordinates is initial, and three is the minimum initial coordinate count.

Its four-state image is the XOR graph, not the full eight-state cube. Its vector-space dimension over F_2 is 2; its Euclidean affine dimension is 3. The program enumerates all sixteen functions A→F_2, extracts the homomorphisms, checks all minimum families, and exhausts every coordinate-selection comparison.

Neither this evaluation construction nor the free simplex establishes an initial property for a permutohedron, order realizer, exposed-face hull or foliation in an unspecified category.

## 4. Exact inverse theorems by medium

### 4.1 Discrete coordinate and fiber media

For fixed finite native factors B_i, a finite algebra A embeds in a product of them exactly when native homomorphisms h_i:A→B_i separate every unequal pair:

\[
\bigcap_i\ker h_i=\Delta_A.
\]

Equivalently, A has a family of congruences with diagonal intersection whose quotients embed in allowed factors. Minimum coordinate count is an exact finite set-cover problem on unequal pairs. An unseparated pair certifies impossibility for every finite product over those factors.

If every raw tuple is to be legal, injectivity is insufficient. For finite sets one must also have |A|=∏|B_i|; equivalently every tuple of target fibers h_i^−1(b_i), with b_i∈B_i, must have nonempty intersection. The checker reports embeddings and full products separately.

Equations and cancellation quasiidentities valid in the factors hold in their products and closed subalgebras. Thus associativity, commutativity, idempotence and self-distributivity are absorbed when the specified factors force them. Arbitrary Cartesian or fibered operations impose no common list of those laws. PROOFS.md D1–D2 and F3 give the exact hypotheses.

For a finite commutative unital ring, existence in some product of fields is equivalent to being reduced. In that case the ring is itself the product of its field quotients, and the number of those quotients is the minimum number of field coordinates. D2a proves this using periodic powers, orthogonal idempotents and CRT; the verifier computes the canonical quotient map and checks both its injectivity and its coverage. If the input also declares extra operations, this theorem and computation apply explicitly to the ring reduct.

Other sharp native interfaces are:

| Interface | Necessary and sufficient criterion | Sharp resource |
| --- | --- | --- |
| Binary Hamming coordinates | Connected bipartite graph; every edge semicube graph-convex | Number of distinct semicube splits |
| Coordinate order | A realizer by d linear extensions | Order dimension |
| Permutations with native composition | A finite loop is associative | Minimum faithful permutation degree, computed from subgroup coset actions |
| Typed functions with substitution | Every finite category admits a faithful finite functor | Minimum total size of the typed argument sets, by bounded enumeration below the Yoneda bound |
| Alexander module operations x*y=T x+(I−T)y | Additive abelian group and invertible additive T | Field/vector dimensions are stated separately; I−T invertible additionally gives the other cancellation direction |

A raw row-permutation grammar forces one cancellation direction but does not force associativity or self-distributivity. A valid two-row countercode disproves those uniform claims. The tetrahedral quandle is realized by the stronger Alexander interface, where its identities follow algebraically from the native formula.

The finite Latin case has a complete inverse without a supplied module. Given an idempotent Latin table and origin e, define f(x)=x*e, g(y)=e*y, and x+_e y=f^−1(x)*g^−1(y). An embedding into any abelian Alexander operation exists exactly when +_e is associative and commutative and f preserves it. On success the recovered group and automorphism are unique for the chosen origin, g=I−f, and the original table is reconstructed exactly. On failure the violated equation obstructs every such embedding, including into a larger group. D7a proves this and computes the exact prime-field dimension when the recovered group has prime exponent. The tetrahedral structure is recovered from its table; a contrasting idempotent Latin table fails recovered commutativity.

The recovered addition table is an intermediate calculation. The positive output constructs a bijection onto a full product of cyclic residue groups and transports T and I−T to integer matrices that respect each coordinate's modulus. Native execution uses modular addition and those matrices. An elementary maximal-order retraction argument proves that the cyclic decomposition terminates. Its factor count is minimum: for a prime dividing the smallest invariant factor, the source has p^r elements annihilated by p, whereas d cyclic coordinates have at most p^d. The verifier computes that lower-bound certificate. The modulo-9 control and a coupled 27-state control exercise non-elementary groups and unequal cyclic periods.

For coordinate orders, the conventional order dimension uses a nonempty realizer. The actual minimum over d≥0 is zero for a singleton, whose exact encoding is the empty tuple. It equals conventional order dimension for every poset with at least two states. Both conventions are reported explicitly.

For a fiber product, the fiber equalities must be native and the operations must preserve them. If two panes expose different operation signatures, missing synchronized updates must be supplied explicitly. This prevents treating an arbitrary legality filter as free geometry.

### 4.2 Convex and affine media

For means of marked points V, the minimum affine dimension is affdim(V). For exact distributions on m labels it is m−1. These coincide only when the marked points are affinely independent. Convex mixtures cannot exactly realize a nonconvex semantic subset by an affine injection.

For marked exposed-face incidences b, allowing coincident marked points as Q56 does,

\[
d_{\rm face}(b)=
\min_{S_{ij}=0\iff b_{ij}=1,\ S_{ij}>0\text{ otherwise}}
\bigl(\operatorname{rank}[{\bf1}\ S]-1\bigr).
\]

This is a real-algebraic decision condition, with polynomial minor equations. In the supplied controls the exact dimensions follow from rational slack matrices and independent lower bounds: four complement faces require dimension 3, while four singleton faces require dimension 2.

The signature of a convex mixture is the intersection of the signatures of its positively weighted points. Thus its exact signature family is the nonempty-intersection closure of the input signatures, equivalently the models of the input-valid positive Horn implications and denials. Multivalued predicates are handled by one predicate for each coordinate/value pair. Mixing two distinct total assignments creates a partial agreement signature, so total multivalued assignments are not automatically exact face signatures.

For normalized submodular f, the canonical base polytope is

\[
B(f)=\operatorname{conv}\{g_\pi:\pi\in S_n\},
\qquad
(g_\pi)_{\pi(k)}=f(A_k)-f(A_{k-1}).
\]

A compact convex set with constant total coordinate sum yields such an f exactly when its support faces permit simultaneous maxima for every permutation's nested prefixes. This geometric criterion gives the converse as well as the greedy construction. P4 proves the theorem, uniqueness in fixed labelled coordinates, and the rank formula for its affine dimension.

P4a gives an intrinsic equivalent condition for polytopes: every edge is parallel to some e_i−e_j. From rational marked points the verifier recovers the support function, checks all prefix intersections, and independently enumerates exposed edges using exact supporting normals or Farkas certificates. It therefore decides whether the supplied hull is the canonical submodular base. Submodularity of its support values alone is insufficient: the segment from (0,0,4) to (1,1,2) has submodular support values but omits two canonical greedy vertices. Its edge direction (1,1,−2) supplies the geometric obstruction.

The probability and entropy conclusions are sharper than “use a polymatroid cone”:

- The full probability simplex for three binary variables has dimension 7 and absorbs probability mixtures and affine marginalization.
- XOR's Venn triple atom equals −1, ruling out every nonnegative measured-set realization of all seven entropy unions.
- The three-variable Shannon cone has an explicit eight-ray description and dimension 7. It equals the closure of the finite-valued entropy region.
- Half the XOR entropy vector belongs to that cone but is not entropic. More generally, the XOR ray t(1,1,2,1,2,2,2) is finite-valued entropic exactly when t=log_2 m for an integer m≥1; it is binary-entropic only for t=0 or 1.
- Hence the exact binary entropy range is nonconvex. It cannot be made a convex native domain by an affine injection.
- For four or more variables, the established nonpolyhedrality of the closed entropic cone rules out any finite linear polyhedral extended formulation. This external theorem is cited explicitly, not inferred from three-variable tests.

P1–P7 give the proofs. The distinction between entropy values derived from a probability state and independently supplied entropy coordinates is retained throughout.

### 4.3 Smooth level sets and symmetry reduction

For a vector field X and H=(H_1,...,H_k),

\[
H(\phi_t(x))=H(x)\text{ for all defined }(t,x)
\quad\Longleftrightarrow\quad
dH_i(X)=0\text{ everywhere for every }i.
\]

On the regular locus rank(dH)=k, joint fibers have dimension n−k. Level traces absorb these invariants but not their timed ODE. A tangency test on a single singular level is insufficient; H(q)=q², X=1, E=0 is the exact counterexample.

For a constant-rank smooth distribution D of rank r, local realization as the common kernel of n−r independent differential coordinates exists exactly when D is involutive. C2 gives a constructive Frobenius proof. The contact distribution ker(dz−x dy) fails because its spanning fields have bracket ∂_z, which the defining one-form evaluates to 1.

Global leaf coordinates have the intrinsic criterion proved in C3a. For a rank-r regular foliation on M^n, let R_D⊂M×M relate points on the same leaf. Its leaves admit an exact Hausdorff smooth quotient submersion if and only if R_D is a closed embedded submanifold of dimension n+r, its projections are submersive, and its vertical tangent equals the supplied leaf distribution. The proof constructs quotient charts from transversals and proves their compatibility; no smooth structure on the quotient is assumed in this test. Independent real-valued global coordinates additionally require that quotient to be diffeomorphic to an open Euclidean subset.

The obstructions distinguish these hypotheses. The irrational torus has a nonclosed leaf relation and no nonconstant continuous first integral. The rational torus has a smooth circle quotient but no global real submersion integral. The open Möbius band with its horizontal-circle foliation has closed leaves and a Hausdorff quotient [0,1), yet its leaf relation has crossing transverse branches. Return holonomy forces f(s)=f(−s), so every first integral has zero differential on the central leaf. C3b proves the obstruction, and the untwisted cylinder supplies the positive contrast. Near the attracting Hopf cycle, a convergent sequence of same-leaf pairs has a limit on two distinct leaves, directly violating closedness.

For proper free Lie actions, the quotient is a smooth manifold of dimension n−dim(G), universal for invariant smooth maps. A field descends exactly when dq(X) is constant along each orbit. Equivariance is sufficient but not necessary. A quotient is an exact encoding of the orbit class, not the original phase state.

The quartic and Hopf controls are analyzed in all parameter regimes needed by the request. Hopf additionally has a complete native timed-flow construction using fixed arithmetic, exponential, positive square root and rotation primitives. Its rational logistic part has exactly checked denominator-cleared initial, ODE and semigroup identities. This positive construction does not assert that arbitrary smooth ODEs have such a protocol.

## 5. Minimum-pane splitting

For a finite package set L, let α(P) be the packages absorbed by an admissible pane. Require exact decoders to the same semantic state set and explicitly permitted synchronization. For one or more selected panes the synchronized domain is

\[
Q_{\rm sync}
=\{(q_1,\ldots,q_k):d_i(q_i)=d_j(q_j)\text{ for all }i,j\}.
\]

It has the exact common-state decoder and preparation
a↦(ρ_1(a),...,ρ_k(a)).

The minimum pane count is the minimum cover of L by realizable profiles. Equivalently, it is the minimum transversal of the requirement hypergraph. It is also the chromatic number of the hypergraph of inclusion-minimal law subsets that cannot fit one pane. A three-law obstruction can require two panes even when every pair fits one. The verifier checks such a case and a five-cycle case requiring three panes, and independently checks the exact synchronization states.

The empty-law cost convention κ(∅)=0 is not a claim that an empty product encodes a nontrivial semantic state.

If the class admits the synchronized domain, its projections and every needed operation lift as one native substrate, every finite cover collapses to one substrate. Therefore a pane lower bound is necessarily relative to the native interface and link resources.

### A sharp two-pane theorem with two true law packages

On positive real states distinguish arithmetic and geometric means:

\[
M(x,y)=\frac{x+y}{2},
\qquad
N(x,y)=\sqrt{xy}.
\]

Admit convex affine state domains and jointly affine native binary operations. Every commutative idempotent affine binary operation is midpoint: writing F(u,v)=Lu+Mv+c, the two identities force c=0 and L=M=I/2 on the affine span.

Thus one faithful pane implementing both M and N would identify them. At (1,4) it would identify 5/2 with 2, which is impossible in every finite dimension.

Two panes suffice:

\[
\rho_M(x)=x,\qquad
\rho_N(x)=\log_2x,\qquad
u=2^t.
\]

Both operations become midpoint in their respective pane; logarithm/exponential synchronize the state. The exact minimum is two. The synchronized graph is not convex: the midpoint of (0,1) and (2,4) is (1,5/2), which violates u=2^t. F4.2 proves the whole statement and supplies explicit updates. F4.3 gives an independent translation-versus-metric split.

This theorem does not use the invalid claim that Z/6Z addition conflicts with CRT multiplication. Nor does it turn a false conservation or associativity law into a true one.

## 6. Unified benchmark ledger

The same five tests from §2 apply to every row. Each dimension belongs to the named interface.

| Required benchmark group | Native realization and Tier-A laws | Exactness, minimum, or obstruction | Executable controls |
| --- | --- | --- | --- |
| Z/6Z versus Z/4Z | Componentwise native ring operations; congruence projections | Z/6Z has full two-factor CRT coverage. Z/4Z's nonzero nilpotent forbids reduced-factor products; one native Z/4Z coordinate is accepted. | Z6_CRT; Z4_reduced_factor_obstruction; Z4_native_factor |
| C5 versus nonassociative loop of order five | Five pentagon rotations / matching composition for C5; Latin 3-net incidence for the loop | C5's minimum faithful permutation degree is 5. The loop has (1*1)*2=2 but 1*(1*2)=4, excluding faithful native composition. Latin incidence still holds. Generic Sym(5) is not exact C5 coverage. | cyclic_loop_5; nonassociative_loop_5 |
| Four-point finite circle | Hasse reachability, Alexandrov upper sets, or coordinate-order reading | Order dimension 2; its Hasse graph has Hamming dimension 2. Its seven-open-set topology is non-Hausdorff and cannot be a Euclidean subspace topology. | finite_circle_order; circle_hasse_metric |
| Two-type split retraction | Typed function composition; inclusion and a retraction constructed from a disjoint union | Minimum total argument-set cardinality 3, with |A|=2, |B|=1. The two generators produce exactly five typed function states and 13 defined composites. | split_retraction |
| Tetrahedral quandle | The additive group and automorphism are recovered directly from its Latin table; x*y=ωx+(1−ω)y on F4 | One F4 affine coordinate; two F2 coordinates with an admitted coupled linear automorphism. A failed recovered-law equation obstructs every Alexander embedding. | tetrahedral_alexander; tetrahedral_table_inverse; nonaffine_idempotent_latin; permutation_row_countercode |
| Three-variable binary probability/entropy | Δ7 with mixtures and marginal maps; exposed-face supports; submodular base polytopes | Full probability dimension 7. XOR needs a Venn atom −1. Half-XOR is Shannon but non-entropic. Canonical XOR/Copy base polytopes have dimension 2. | binary-probability-simplex; xor-probability; copy-probability; half-xor-nonentropic; half-xor-shannon-decomposition |
| Conservative versus damped quartic | Joint-level traces for conservation; sublevel order for Lyapunov monotonicity | XH=−γp². Conservation holds exactly for γ=0; all energy sublevels are forward invariant exactly for γ≥0. Faithful phase dimension 2. More panes cannot change conservation truth. | quartic_conservative; quartic_damped; quartic_antidamped; quartic_parameter_identity |
| Supercritical Hopf normal form | Native radial logistic evolution plus unit rotation; SO(2) quotient | Rdot=2R(μ−R), unique equilibrium at origin, stable circle R=μ for μ>0. Faithful phase dimension 2; radial quotient dimension 1. R is rotation-invariant, not a first integral. | hopf_positive; hopf_zero; hopf_negative; hopf_parameter_identity |

Additional controls cover initial factorizations, minimum-realization incomparability, convex face dimensions, geometric recovery of submodular bases, submodularity failure, affine dependence, Farkas infeasibility, contact nonintegrability, dense torus leaves, Möbius return holonomy, singular-level failure, and projectable but nonequivariant fields.

## 7. Constructive and hardness boundaries

| Precisely specified input/interface | Proven result | Constructive or obstruction evidence |
| --- | --- | --- |
| Finite effective candidate domain with cardinality bounds and decidable native maps | Decidable existence, minimum cost, and initiality in the resulting finite category | Exhaustive candidate and hom-set checking |
| Fixed finite factor list, arbitrary finite coordinate count | Decidable existence and exact minimum | Enumerate homomorphisms; solve pair-separation cover; return an inseparable pair on failure |
| Finite idempotent Latin operation table | Decidable Alexander-group existence; exact pointed construction or obstruction | Recover the principal isotope; check its abelian laws and the derived automorphism |
| Finite poset in coordinate R³ | NP-complete | Exact equivalence with dimension≤3; polynomial-size rank-coordinate witness; Yannakakis's theorem |
| Rational affine inequalities | Decidable feasibility | Rational point or checked nonnegative Farkas multipliers, implemented by Fourier–Motzkin |
| Finite real-closed-field definitions of semantic data and required laws, with bounded native and morphism templates | Decidable existence and first-order universal factoring/uniqueness properties | Real quantifier elimination; real-algebraic parameter extraction |
| Arbitrary exposed-face incidence at fixed dimension | Decidable | Existential real positive-slack/minor formula; the executable checks rational upper certificates and specified sharp lower certificates |
| Rational point list with convex-hull semantics | Decidable submodular-base recognition and exact support recovery | Prefix-face intersections and independently certified root edge directions |
| Supplied rational-polynomial flow, integrals, annihilators and witness points | Exact finite certificate checks | Coefficient identities, Jacobian minors, brackets, sum-of-squares identities |
| Finite PL complex of dimension≤4 in R⁵, allowing arbitrary finite subdivision | Undecidable | Exact reduction to PL embeddability; no computable subdivision bound |

For the last row, a geometric realization with exact PL readout exists exactly when the supplied PL space embeds in R⁵. The inclusion composed with preparation proves one direction; linearity on a subdivision gives the geometric complex and inverse decoder for the other. This is a genuine geometric extension of the polyhedral setting. It does not imply undecidability for a single convex polytope or a fixed triangulation.

For a supplied finite pane-profile incidence matrix, pane minimization is exactly set cover. That alone does not prove hardness for every independently fixed geometric pane class; one would additionally need to realize arbitrary incidence matrices in that class.

Bounded dimension alone is not a finite template bound. It leaves description size, degree and subdivision complexity unbounded. The semantic sorts, operations, predicates and complete required law package must also be given by finite real-closed-field formulas for the quantifier-elimination theorem to apply. The polynomial decision statements do not automatically apply to arbitrary logarithmic/exponential formulas, infinite axiom schemes, or arbitrary smooth functions.

## 8. Executable deliverables and replay

Q67-verifier.py is a standalone Python-standard-library program. It needs no installation, source repository, network connection or sibling module.

Run from the extracted bundle:

    python3 -I Q67-verifier.py
    python3 -m unittest discover -s tests -v
    python3 -I Q67-verifier.py analyze examples/specifications.json > replay.json
    python3 -I Q67-verifier.py verify replay.json --specifications examples/specifications.json

The first command runs all formal controls and deliberately corrupted certificates. The second runs the independently specified unit/mutation tests. The final command binds every claimed result to the supplied original specification as well as checking its exact recomputation.

The certificate protocol rejects unknown native-interface fields, unknown claim paths, mismatched numeric types, duplicate JSON keys, floating-point inputs, altered results, and wrong source-specification hashes. Rational inputs are integers or exact fraction strings. Polynomial inputs are lists of coefficient/exponent-vector pairs. Rational-distribution entropies use exact rational combinations of logarithms of primes, with signs decided by integer products after clearing denominators.

The saved formal inputs include all eight mandatory benchmark groups. The detailed certificate JSON reports dimensions, maps, kernels, cut coordinates, affine dependencies, slacks, exact derivatives, bracket witnesses, and synchronization invariants. The final run record is verification-report.json; verification.log records the suite.

The delivered replay passes all 62 formal cases and 125 independently specified expected-result assertions, rejects all 62 deliberately altered certificates, and passes all 132 unit tests. The suite includes execution of a copy of the verifier in an isolated directory with no sibling implementation files.

**Trust boundary.** Finite and symbolic certificates are mechanically checked. Universal claims have the mathematical proofs in PROOFS.md. The checker does not prove those universal theorems by sampling, is not a proof-assistant kernel, and does not decide the undecidable extension. The three externally invoked general results—real quantifier elimination, order-dimension hardness and PL-embedding undecidability—are identified and cited rather than represented as new machine-checked proofs. The nonpolyhedral entropy boundary is likewise explicitly sourced.

## 9. Request-to-result audit

| Request | Resolution |
| --- | --- |
| Formal absorption category and geometric morphisms | F0–F2; decode-only and preparation-marked variants; exact subcategory; indexed families and compatible renaming transport |
| Conditions for initiality and adjointness | Forced-comparison criterion; complete-category weak-initial-set theorem; comma-category adjunction theorem |
| Universal minimum dimension and canonical choice | Refuted in general by affine chains and XOR coordinates; positive minima proved per interface |
| Product/fibered identities and obstructions | D1–D2, D7a, F3; explicit factor operations, closure, exact coverage and table-derived Latin affine synthesis |
| Polyhedral, multivalued, polymatroid and entropy extensions | P1–P7; exact rank/closure and edge criteria; direct support recovery; full three-variable Shannon-cone proof and exact non-entropic ray |
| Multi-integral, Frobenius, symmetry and dissipative cases | C1–C7; intrinsic global leaf-relation criterion; singular, dense-leaf and return-holonomy obstructions |
| Minimum synchronized absorption cover | F4; transversal/coloring theorem, product-closure condition and sharp two-pane witness |
| Constructive extraction and hardness | F5 and P7; finite search, semialgebraic templates, native fixed-dimension hardness and geometric undecidability |
| All eight mandatory benchmark groups | §6; formal specification files and exact certificates |
| Independent verifier and unit/mutation tests | Standalone script, five test files, strict certificate protocol and saved replay |

The remaining informal phrase “all genuine geometric substrates, excluding disguised syntax” is not used as an undeclared oracle. Q56's native-interface relativity is retained: changing the primitive operations, raw-state domain or geometric morphisms changes the inverse problem. The proved criteria specify exactly which changes do so.

## 10. Sources and provenance

The pinned framework and four review files were read at commit b228ca4. The detailed Q56 resolution and the Q55 finite benchmark definitions were also read at that commit. The proofs identify the imported convention or input where used.

- [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md)
- [Q56 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md)
- [Q55 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q55.md)
- [Q57 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q57.md)
- [Q58 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md)
- M. Yannakakis, *The Complexity of the Partial Order Dimension Problem*, 1982, DOI [10.1137/0603036](https://doi.org/10.1137/0603036).
- A. Mahboubi and C. Cohen, *Formal proofs in real algebraic geometry: from ordered fields to quantifier elimination*, 2012, [author manuscript](https://arxiv.org/abs/1201.3731).
- J. Matoušek, M. Tancer and U. Wagner, *Hardness of embedding simplicial complexes in R^d*, 2011, DOI [10.4171/JEMS/252](https://doi.org/10.4171/JEMS/252), [publisher full text](https://ems.press/content/serial-article-files/31764).
- T. Chan and A. Grant, *Non-linear Information Inequalities*, 2008, DOI [10.3390/e10040765](https://doi.org/10.3390/e10040765).
- A. Postnikov, *Permutohedra, associahedra, and beyond*, 2009, DOI [10.1093/imrn/rnn153](https://doi.org/10.1093/imrn/rnn153), [author manuscript](https://arxiv.org/abs/math/0507163).
- R. Loja Fernandes, *Differential Geometry*, 2021, Theorem 9.3, [author lecture notes](https://www.math.ist.utl.pt/~jpnunes/DG/notesDG_2021.pdf).

Additional primary and author-hosted sources and exact benchmark paths appear in PROOFS.md.

