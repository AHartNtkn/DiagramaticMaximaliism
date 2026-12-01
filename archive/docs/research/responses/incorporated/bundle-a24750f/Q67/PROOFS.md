# Q67 — Complete proofs and certificate scopes

This proof collection accompanies Q67-resolution.md and Q67-verifier.py. Each theorem specifies its semantic state sort, native operations, geometric morphisms and resource where relevant. Universal proofs and finite certificate checks are separate. Published general results used as premises are explicitly cited. No claim of a universal minimum-dimensional substrate or a total algorithm for unrestricted geometry is made.

## Contents

- Part F: categories, universal constructions, products, pane splitting and computational boundaries.
- Part D: discrete realizations, exact dimensions, finite topology, categories and the quandle.
- Part P: affine/convex realizations, face signatures and rank, submodular polytopes, entropy and rational infeasibility.
- Part C: regular integrals, local/global foliations, symmetry quotients, quartic and Hopf systems.

The names foundations_code.py, discrete_code.py, convex_code.py and continuous_code.py in development notes refer to the corresponding f_, d_, p_ and c_ sections concatenated into the standalone Q67-verifier.py. No sibling implementation files are needed.

# Q67 foundations: precise scope, universality, products, splitting, and algorithms

## F0. The input that an inverse problem actually needs

A list of equations together with the words “Euclidean”, “fibered”, or “smooth” does not determine an inverse problem. Fix all of the following before asserting existence, dimension, or universality:

1. A many-sorted signature `Sigma`, a semantic model `A` (or an explicitly indexed family `A_b`), and the required equation/relation packages `L`. For partial operations their domains are part of the signature data.
2. A native grammar `Gamma`: permitted raw state domains, quotient/equality, primitive operations and predicates, admissible parameter families, preparation/readout templates, and permitted compositions of primitives. A source-dependent lookup table is not a native primitive unless the medium explicitly admits one. Constants that encode an arbitrary input table do not become geometric merely by being real numbers.
3. A category `G_Gamma` of the permitted geometric presentations and **specified geometric maps**. Its state functor `U` records the native reduct, including its partial-operation domains and predicates. Morphisms preserve that reduct; additional restrictions, such as affine maps or coordinate projections, remain part of the category.
4. The cost `delta`: number of coordinates, affine dimension, manifold dimension, number of simplexes, or pane count. These are different functions.

The inverse statements below are conditional on this data. A proof that an algebra embeds in a product does not by itself establish that membership in its image is an admissible raw-state domain under `Gamma`. Likewise, a semantic decoder is not a free native operation. These are genuine hypotheses, not implementation details.

## F1. An absorption category with decoding and preparation

First retain Q56's distinction between the candidate state set `A_candidate` and the fully legal state set `M subseteq A_candidate`. Fix a package `L`, which may be weaker than the complete legality specification. A general realization is

\[
R=(S,Q_S,d_S,\rho_S),\qquad d_S:Q_S\to A_{\rm candidate},
\quad \rho_S:M\to Q_S,\quad d_S\rho_S=\iota_M.
\]

Here `iota_M` is inclusion and `Q_S` is the quotient of raw configurations by the declared native equality. Preparation/readout use the allowed templates. Each required semantic operation has a native implementation on `Q_S`, with the specified domain, and its interpretation commutes with preparation on legal inputs and with readout on native inputs. For a required relation, require the stated preservation/reflection contract. For Tier A, every required equation is an equality of native results, modulo the declared native equality, on **all** well-formed inputs; it cannot be repaired by a source-specific evaluator after execution. The grammar and its ambient theorem supply this fact. Other packages may fail and `d_S(Q_S)` need not be a subset of `M`. Merely having legal decoded outputs is also insufficient to prove native equality of results.

Define `Abs_Gamma(T,L)` to have these realizations and native geometric maps `f:S -> S'` such that their induced state maps `Uf` satisfy the requested decoding condition

\[
d_{S'}Uf=d_S.
\]

The optional **preparation-marked** version additionally requires `Uf rho_S = rho_{S'}`. These are different categories when readout has non-singleton fibers. Each set of requirements is preserved by identities and composition. The **exact legal** subcategory imposes `d_S(Q_S) subseteq M` and injectivity of `d_S`. The section equation then makes `d_S:Q_S -> M` a bijection with inverse `rho_S`; in particular `rho_S d_S=1_{Q_S}`. Conversely those inverse equations imply exact legal coverage. Decoding-preserving maps automatically preserve preparation in this subcategory.

For F1.1–F3 and the exact synchronization statements, abbreviate the legal semantic model `M` by `A` and restrict readout to that codomain. This restriction is stated explicitly: exact/legal realizations form a subclass of Q56's more general partial-exclusion presentations. A category with this fixed `A` is not automatically a category of all models of a theory, and a free model of the theory is not automatically an exact realization of this fixed `A`.

### F1.1. Forced-comparison lemma

For exact realizations `R,R'`, any comparison map has the forced state action

\[
Uf=\rho_{S'}d_S. \tag{F1}
\]

Indeed, apply `rho_{S'}` to `d_{S'}Uf=d_S` and use exactness. Conversely, a permitted geometric map inducing (F1) satisfies both commuting equations. If geometric maps are identified when their state actions agree, every hom-set has at most one member. Hence an exact realization `I` is initial precisely when every forced state map `rho_R d_I` is a permitted geometric map.

If every semantic homomorphism between the state reducts is admitted, exact decoding makes every forced comparison an isomorphism. Every realization is then both initial and terminal. No dimension conclusion follows. If distinct ambient maps inducing the same state map are retained as distinct arrows, the state functor need not be faithful and there can instead be several arrows with the same decoder equation; uniqueness must then be checked in the actual arrow category.

### F1.2. Initial existence criterion with explicit hypotheses

Call a set of realizations `W_i` weakly initial when every realization receives an arrow from at least one `W_i`. In a **locally small, complete** category `C`, an initial realization exists if and only if a weakly initial set exists.

Proof of the nontrivial direction: form `W = product_i W_i`. It is weakly initial: project to a suitable `W_i` and compose. The endomorphisms of `W` form a set. Let `e:E -> W` simultaneously equalize every endomorphism of `W` with `1_W`; completeness supplies this equalizer. Since `W` is weakly initial, choose `r:W -> E`. The endomorphism `er` is equalized by `e`, so `ere=e`, and monicity of `e` gives `re=1_E`. For any `h:E -> E`, the endomorphism `ehr` of `W` is also equalized, so `ehre=e`; thus `eh=e` and `h=1_E`. Also `E` is weakly initial by composing `e` with maps out of `W`. Given `u,v:E -> X`, take their equalizer `q:Y -> E` and use weak initiality to choose `t:E -> Y`. Then `qt` is an endomorphism of `E`, hence is `1_E`. Consequently `u=uqt=vqt=v`. Therefore `E` is initial. The converse uses the singleton consisting of an initial realization.

This criterion does **not** assert that a bounded-dimensional geometric class is complete. Products can leave its dimension bound, exact-substrate restrictions can exclude equalizers, and native operations can fail to extend to a proposed limit. Every one of these closure hypotheses must be proved before applying the criterion.

### F1.3. Initial and least-dimensional are distinct

For any nonempty class with a cost in `N`, a least cost exists by well-ordering. This says nothing about arrows or canonical choices. An initial realization is unique up to unique isomorphism; two least-cost realizations need not be isomorphic or comparable. If every arrow `S -> S'` satisfies `delta(S) <= delta(S')`, initiality implies least cost. That monotonicity is an additional hypothesis, and fails for affine maps that lower affine dimension.

Here is a concrete native example that proves all of these distinctions without using a source table.

Let `A=C_n={0<...<n-1}`, `n>=3`, with meet and join. A realization consists of distinct points

\[
q_0<q_1<\cdots<q_{n-1}\quad\text{in coordinate order on }\mathbb R^d,
\]

where the displayed strict inequalities mean coordinatewise inequality and distinctness, and `Q={q_i}`. The primitives are coordinatewise minimum and maximum restricted to `Q`; `rho(i)=q_i`, `d(q_i)=i`. These restrictions are closed on `Q`, and all distributive-lattice equations hold natively. An arrow is an affine map between the affine hulls carrying every `q_i` to the equally decoded point. Such maps preserve native meet/join on `Q`; no global lattice-homomorphism condition outside `Q` is asserted.

Take the staircase

\[
s_0=0,\quad s_i=e_1+\cdots+e_i\quad(1\le i<n)
\]

in `R^(n-1)`. These `n` points are affinely independent. Every labeled target configuration admits exactly one affine map from their affine hull, by affine interpolation. It is therefore initial. Conversely, any initial configuration maps to the staircase. An affine map cannot increase affine-hull dimension, so its dimension is at least `n-1`; no `n` points have larger affine-hull dimension. Thus the initial realizations are exactly the affinely independent ones, and all have dimension `n-1`.

The minimum dimension is instead `1`: the points `q_i=i` realize the chain, while dimension `0` cannot supply two distinct states. For `n=3`, the configurations `(0,1,2)` and `(0,1,3)` are incomparable. A label-preserving affine map in either direction must fix `0` and `1`, hence be the identity, and cannot send the third point to the required third point. Both have minimum dimension. In the full category the staircase triangle is initial of dimension `2`; in the subcategory of one-dimensional chain realizations there is no initial realization, since every three-point affine ratio differs from that of some other target.

### F1.4. The category for a uniform indexed law package

The fixed-model category is a fiber of a more general construction. Let `B` be a small category of semantic instances and the instance maps under consideration. For renaming invariance alone, take `B` to be the groupoid of instances and their permitted isomorphisms. Let `D` be the semantic category and let `U:G_Gamma -> D` retain the interpreted native structure. Specify functors `C,M:B -> D` of candidate and legal models and a natural inclusion `iota:M -> C`. Their laws and partial-operation domains must be preserved by the declared instance maps.

A **uniform realization** consists of a functor `S:B -> G_Gamma` and natural transformations

\[
\rho:M\Rightarrow US,\qquad d:US\Rightarrow C,
\qquad d\rho=\iota.
\]

The state domains, native operations, preparation and readout must use the declared uniform protocols in `Gamma`, and the required Tier-A package must hold in every fiber. This uniform-protocol requirement is additional to categorical naturality; an arbitrary assignment of independently authored layouts is not admitted merely because it can be described set-theoretically.

A comparison is a natural transformation `f:S -> S'` whose entries are permitted geometric maps and satisfy `d' Uf=d`. The optional preparation-marked version also requires `Uf rho=rho'`. Identity and composition are pointwise, so these data form the family category `Abs_Gamma((C,M,iota),L;B)`. In its exact/legal subcategory, `d` factors through `M`, and `d:US -> M` and `rho:M -> US` are inverse natural isomorphisms. As before, decoding preservation then implies preparation preservation. For a one-object category with only its identity, this reduces to the fixed-model construction.

Here is precisely what fiberwise initiality provides for renamings. Assume that `Gamma` is invariant under the permitted semantic isomorphisms and that each exact fiber has a chosen initial realization `I_b=(S_b,d_b,rho_b)`. A semantic isomorphism `a:A_b -> A_{b'}` transports a marked realization by keeping its native geometry and replacing its marking by

\[
d^a=a\,d_b,\qquad \rho^a=\rho_ba^{-1}.
\]

This is an isomorphism of realization categories, with inverse transport along `a^{-1}`. Therefore the transported `I_b` and `I_{b'}` are both initial in the latter fiber, and there is a unique geometric isomorphism `f_a:S_b -> S_{b'}` satisfying

\[
d_{b'}Uf_a=a\,d_b.
\]

For composable renamings `a,b`, both `f_b f_a` and `f_{ba}` satisfy that same decoder equation from the transported initial source to the target; initiality makes them equal. The identity comparison is the identity map by the same uniqueness. Thus `S(a)=f_a` defines a functor, and its preparation and decoding are natural. Any other choice of initial representatives yields a uniquely naturally isomorphic family. This proves canonical transport **up to unique geometric isomorphism**, conditional on the stated admissibility and initiality hypotheses.

This argument does not produce an effective uniform synthesis protocol from an abstract choice of initial realizations. It proves admissibility as a uniform realization only when the resulting functor and markings also belong to the declared protocol class. For a noninvertible semantic map, the re-marking formula cannot use `a^{-1}`; initiality in each separate exact fiber supplies no comparison across those fibers. Such comparisons need an additional lifting theorem, an explicit construction, or the full comma-category universal property in F2. Fiberwise existence or least cost alone supplies neither a functor for arbitrary semantic maps nor a uniform algorithm. A family cost must also be declared: pointwise dimension and the uniform bound `sup_b delta(S_b)` are different optimization questions.

## F2. What an adjunction does and does not supply

Let `U:G -> D` forget permitted geometry while retaining the subject structure. In the ordinary comma category `(A downarrow U)`, an object is a pair `(S,eta:A -> US)` with **no requirement that eta be invertible or have a specified retraction**. Initial objects in these comma categories for every `A` are equivalent to a left adjoint `F` to `U`.

Proof: the initial arrow `eta_A:A -> UF(A)` gives, for every `g:A -> US`, a unique `g^#:F(A) -> S` with `Ug^# eta_A=g`. Thus `Hom_G(F(A),S)` and `Hom_D(A,US)` are bijective. Given `v:A -> B`, define `Fv` by the universal factorization of `eta_B v`. Uniqueness proves the identity/composition laws and naturality. Conversely an adjunction supplies the unique factorizations and therefore the comma initial objects.

A useful sufficient condition is: `G` is complete and locally small, `U` preserves the needed limits, and every `(A downarrow U)` has a weakly initial set. Its limits are then computed in `G` and preserved by `U`; apply F1.2 in each comma category. This is only applicable to actual native limit constructions.

The absorption category with exact decoding is an **isomorphism-marked fiber**, not generally this comma category. If a left adjoint has invertible unit `eta_A` and its native presentation is admissible, then `(F(A),d=eta_A^{-1},rho=eta_A)` is initial in the exact category: apply the adjunction to `rho_S`. If its unit is not invertible, the free construction need not have exact coverage. Conversely, initial exact realizations for each fixed `A` alone do not provide factorization for arbitrary maps `A -> US` with varying semantic target and do not establish an adjunction. One must prove the full natural hom-set bijection above.

## F3. Fixed native products: the exact congruence criterion

Fix a finite algebra `A` and fixed native algebras `B_i` of the same finitary signature. Their products use componentwise operations. Suppose the grammar admits the subalgebra images under discussion as raw domains. Then an embedding

\[
e:A\hookrightarrow\prod_{i=1}^mB_i
\]

exists if and only if there are homomorphisms `h_i:A -> B_i` with

\[
\bigcap_{i=1}^m\ker h_i=\Delta_A. \tag{F2}
\]

Equivalently, there are congruences `theta_i` with intersection `Delta_A` and embeddings `A/theta_i -> B_i`. Here `ker h_i` is the equivalence relation `h_i(a)=h_i(b)`, not a numeric kernel except in an additive setting.

Proof: the coordinate maps of any embedding are homomorphisms, and equality of all coordinates is equivalent to equality in `A`. Conversely `(h_1,...,h_m)` is a homomorphism and (F2) makes it injective. Its readout is the inverse on its image. A homomorphism kernel is a congruence because applying any primitive to equivalent argument tuples gives equal images. The induced map `A/ker h_i -> B_i` is well-defined and injective, with image `h_i(A)`. Conversely quotient maps followed by the stated embeddings recover the desired homomorphisms.

If raw states must be the **whole Cartesian product**, (F2) is insufficient: the image must also equal the product. For finite sets this is equivalent to `|A|=product_i |B_i|` in addition to injectivity. More generally one needs every tuple of coordinate fibers to have nonempty intersection. No individual quotient and no pairwise factor count alone supplies that condition.

All equations and universal Horn implications valid in every `B_i` remain valid in subalgebras of their product. The proof is pointwise: terms evaluate coordinatewise; an equality conclusion follows coordinatewise from its coordinatewise premises; restriction to a closed domain does not change evaluations. This gives obstruction certificates for associativity, commutativity, idempotence, cancellation expressed as a quasiidentity, and self-distributivity **only relative to the declared factors and primitives**. The presence or absence of one of those named laws, by itself, does not classify realizability in an unspecified class of products or fibers.

### F3.1. The relative evaluation construction and its limits

Let `H` be the finite set of all admitted coordinate homomorphisms from `A` to the fixed finite factor types, with each factor type recorded. Define

\[
E_H(a)=(h(a))_{h\in H}.
\]

It is injective precisely when these homomorphisms separate every pair of distinct states. If it is injective and its image is an admissible native domain, then it is initial in the category of the corresponding marked product images whose geometric arrows are restrictions of coordinate-selection maps: any target tuple `(g_1,...,g_r)` factors by selecting those coordinates from `H`; exact decoding makes the state map unique. These images are subdirect products only when each admitted coordinate map is onto its factor. Repeated target coordinates cause no problem. This is a relative universal construction, not a universal geometric substrate independent of `H` or the arrow grammar.

For coordinate count, define

\[
\mathcal S_h=\{\{a,b\}:a\ne b,\ h(a)\ne h(b)\}.
\]

The minimum number of selected coordinates is exactly the smallest family of these sets covering all unordered distinct pairs. Necessity and sufficiency are exactly (F2). The full evaluation construction can use strictly more coordinates than this minimum. Nor is the minimum separating family unique.

### F3.2. Exhaustive four-state separating witness

Take `A=F_2^2`, native addition XOR, and informative factor coordinates in `F_2` (require each coordinate map to be onto). There are exactly three such homomorphisms:

\[
h_1(x,y)=x,\qquad h_2(x,y)=y,\qquad h_3(x,y)=x\mathbin\oplus y.
\]

A homomorphism is determined by the images of `(1,0)` and `(0,1)`; there are four choices, one of which is zero. Every pair of distinct nonzero maps has zero common kernel and yields a bijection onto `F_2^2`. One coordinate cannot inject four states into two. Thus the minimum is two coordinates, attained by each of the three pairs.

Under native comparison maps that select coordinates, the realizations `(h_1,h_2)` and `(h_1,h_3)` have no arrows in either direction: the needed missing coordinate is distinct from each available coordinate as a function on the four states. The three-coordinate evaluation is initial, and any initial presentation must expose all three functions, because each can occur in a target separating pair. Therefore the minimum initial coordinate count is three, while minimum realization coordinate count is two.

Its image is `{(x,y,z):z=x XOR y}`, a two-dimensional vector subspace **over `F_2`** with four states. Its Euclidean affine hull is three-dimensional. It is not the full eight-state cube. The native grammar here explicitly admits graphs of XOR; otherwise this evaluation-image construction would not establish an admissible realization. If all XOR-linear maps were admitted as geometric comparisons, the forced comparisons between the two-coordinate realizations would instead be allowed isomorphisms. If zero coordinates are admitted but comparisons cannot generate constants, the full evaluation needs that additional coordinate; the restriction to onto coordinates is substantive.

## F4. Synchronized covers and the precise splitting theorem

Let `L` be a finite set of required packages. For every admissible exact pane `P`, let `alpha(P) subseteq L` record packages with complete Tier-A native implementations in that pane. Quotient pane candidates by equality of this profile; there are at most `2^|L|` profiles, although computing the realizable profiles can itself be difficult.

Assume `k>=1` selected panes decode the same semantic state set `A`. Define the synchronized state set

\[
Q_{P_1\cdots P_k}=\{(q_1,\ldots,q_k):d_i(q_i)=d_j(q_j)\text{ for all }i,j\}.
\tag{F3}
\]

Its readout is any `d_i(q_i)`, and preparation is `a mapsto (rho_1(a),...,rho_k(a))`. These are inverse bijections: the equality condition gives a unique common `a`, and exactness forces `q_i=rho_i(a)`. This proves the synchronization invariant without assuming independent choices in different panes are legal joint states.

The minimum-pane count, when this equality synchronization is permitted, is

\[
\kappa(L)=\min\{|C|: C\text{ is a set of realizable pane profiles and }
\bigcup_{P\in C}\alpha(P)=L\}. \tag{F4}
\]

Use `kappa(empty)=0` as a cover-cost convention; this does not assert that the empty Cartesian product encodes a non-singleton state set `A`. Use infinity if some package is covered by no candidate. Construct the requirement hypergraph whose vertices are pane profiles and whose edge for a package `ell` is `H_ell={P:ell in alpha(P)}`. Then

\[
\kappa(L)=\tau(\{H_\ell:\ell\in L\}), \tag{F5}
\]

the minimum transversal number. Proof: selecting panes hits `H_ell` exactly when one selected pane absorbs `ell`. This proves both directions and preserves the cardinality.

There is a useful dual description. Let `K` consist of law subsets absorbed together by one pane, with the empty subset included. It is downward closed. Form the hypergraph on `L` consisting of the inclusion-minimal subsets not in `K`. A partition of `L` into `k` members of `K` is exactly a coloring with no monochromatic forbidden hyperedge. A cover yields such a partition by assigning each package to one of its covering panes; a partition yields a cover by choosing a witnessing pane per nonempty class. Thus `kappa` is also this hypergraph's chromatic number. A forbidden singleton makes finite coloring impossible and gives value infinity; an empty law set has value zero. Pairwise incompatibilities alone need not determine `kappa`: there can be minimal forbidden sets of size three or larger.

If synchronization has extra compatibility constraints, F4 must include them. The plain transversal theorem requires that common-state exact decoding makes all selected profiles compatible as above. The mathematical invariant does not by itself declare synchronization updates native. Readout/re-encoding, or an explicitly supplied geometric link, must be charged to the link interface; pane-local absorption and link implementation are separate assertions.

### F4.1. Native product closure eliminates an absolute pane obstruction

Suppose the class admits the synchronized domain (F3) as a **single** native substrate, admits its projections, and supplies synchronization-preserving native lifts of all selected pane operations. Then every finite synchronized cover combines to a one-substrate realization of the union. A law absorbed by a particular pane is implemented using its native lift and observed through its projection, with the same equality certificate. Consequently a positive lower bound greater than one is possible only relative to an interface or resource restriction preventing that combination.

For panes that are algebras of the **same full signature** and have homomorphic decoders, ordinary fiber products are closed under componentwise operations: equal decoded inputs give equal decoded outputs. If their readouts are exact, the fiber product is exact. For panes exposing different partial signatures, closure of the underlying sets under a fiber-product construction is not enough: the missing operation in another pane needs a native synchronized update. This is precisely the place where an illicit hidden evaluator could enter.

### F4.2. A split within affine convex media: arithmetic and geometric means

Let the semantic state set be `A=R_{>0}` and distinguish the two required binary operations

\[
M(x,y)=(x+y)/2,\qquad N(x,y)=\sqrt{xy}.
\]

The native class consists of nonempty convex state domains in finite-dimensional real affine spaces; a native binary operation must be a **jointly affine** map on the product of the two affine hulls, restricted to the two state inputs. Separate affineness in each argument is not sufficient and is not admitted. This permits arbitrary affine coefficients and constants, not merely a preselected midpoint primitive. Exact decoding is required.

**Affine rigidity lemma.** Every commutative idempotent affine binary operation on a full-span affine domain `Q` is midpoint. To prove it without requiring full dimension in an extraneous ambient space, work in `aff(Q)` and choose `o in Q` as origin. Write

\[
F(u,v)=Lu+Mv+c.
\]

Idempotence at the origin gives `c=0`. Commutativity gives `(L-M)(u-v)=0` for `u,v in Q`; the differences span the direction space of `aff(Q)`, so `L=M`. Idempotence gives `(L+M)u=u` on `Q`, hence on its linear span. Therefore `L=M=I/2`, proving the lemma. The same proof applies to an affine term in any affine primitive grammar, since its induced map is affine.

Suppose one exact realization implements both `M` and `N` by native affine maps. Both semantic operations are commutative and idempotent, so their native operations have those properties on every native state by exactness. The lemma makes both operations the same midpoint map. Thus

\[
\rho(M(x,y))=(\rho(x)+\rho(y))/2=\rho(N(x,y)).
\]

Injectivity of `rho` implies `M(x,y)=N(x,y)`, contradicted by `x=1,y=4`, for which `M=5/2` and `N=2`. No finite dimension removes this obstruction.

Two panes suffice. For `M`, take the positive half-line with `rho_M(x)=x` and native midpoint. For `N`, take the full line with `rho_N(x)=log_2 x` and native midpoint; its inverse is `d_N(t)=2^t`, and `log_2 sqrt(xy)=(log_2 x+log_2 y)/2`. The synchronization invariant is `u=2^t`. The arithmetic update sends `u,u'` to `(u+u')/2` and then sets `t=log_2((u+u')/2)`. The geometric update sends `t,t'` to `(t+t')/2` and then sets `u=2^((t+t')/2)`. Both coordinate changes are fixed smooth link primitives and are explicitly charged to the synchronizer.

The minimum number of these panes is exactly two: the displayed construction is an upper bound and affine rigidity excludes one. The raw synchronized graph is not a convex affine domain: the points `(t,u)=(0,1),(2,4)` belong to it, but their affine midpoint `(1,5/2)` does not, since `2^1=2`. Thus it does not secretly qualify as a single substrate of the stated class. If the ambient grammar is extended to admit the graph and the nonlinear updates as native, F4.1 correctly removes the lower bound.

### F4.3. Another non-catalogue split: multiplicative translations and Euclidean distances

The semantic state set is `A=R_{>0}`. Package `G` is the multiplicative group with identity `1`; its native interface must be addition of displacement vectors in an affine Euclidean space with an origin. Thus a simultaneous exact encoding would satisfy

\[
e(xy)=e(x)+e(y),\qquad e(1)=0.
\]

Package `D` requires the source distance `delta(x,y)=|x-y|` to be the **actual Euclidean distance** of state positions, permitting one fixed positive unit conversion `c`:

\[
\|e(x)-e(y)\|=c|x-y|\quad(c>0).
\]

These requirements are inconsistent in every finite Euclidean dimension. Put `v=e(2)`. The group interface gives `e(4)=2v`; the distance contract at `(1,2)` gives `||v||=c`, whereas the contract at `(1,4)` gives `||2v||=3c`. Norm homogeneity gives `2c=3c`, contradicting `c>0`. This is a three-state exact obstruction; it does not rely on regularity of `e`.

One pane absorbs `G`: the line with coordinate `t=log_2 x`, native displacement addition, identity `0`, and inverse `-t`. The other absorbs `D`: the positive half-line with coordinate `u=x` and its native Euclidean distance. Their exact synchronization invariant is

\[
u=2^t. \tag{F6}
\]

Preparation is `(t,u)=(log_2 x,x)` and readout is `x=u=2^t`. Multiplication in the group pane sends `t,t'` to `t+t'`; synchronization sends the metric coordinate to `2^(t+t')=uu'`. A metric-pane edit `u -> u'>0` synchronizes `t -> log_2 u'`. These fixed smooth maps are explicitly part of the link interface, not native affine operations of either individual pane. The two-pane cover is feasible, and the obstruction above proves its minimum is exactly two in this translation/metric interface.

This is a restriction on native protocols, not a claim that multiplication and distance cannot coexist on one drawn line. If semantic multiplication is admitted as a native dilation in the metric coordinate, one pane suffices. If the graph (F6), its nonlinear link, and the required update are admitted as one native substrate, the closure result also gives one composite pane. This example therefore survives the objection to arbitrary finite catalogues while stating precisely why its lower bound holds.

Clock addition and CRT multiplication on `Z/6Z` are **not** a splitting example when both componentwise ring operations are native: the CRT bijection preserves addition and multiplication simultaneously.

## F5. Constructive and complexity boundaries

### F5.1. Finite models with a finite effective search space

Suppose each candidate native domain and operation table can be generated from a finite list of permitted primitive parameters, all raw-domain cardinalities are bounded, and the permitted candidate maps can be enumerated and checked. Exhaustive search then decides realization: enumerate candidate presentations and preparations/readouts; check the section equations, native closure and domains, and every required equation/relation on every finite input tuple. It computes minimum cost over the specified search space. It computes an initial realization in a finite representative category by checking each hom-set has exactly one member. A failed exhaustive search is a certificate relative to the stated enumeration; it is not a proof against unenumerated geometries.

For the fixed finite-factor product problem, enumerate all functions `A -> B_i`, retain the homomorphisms, and solve the finite pair-separation cover in F3.1. An unseparated pair is a complete obstruction to every finite product over those factor types: no collection of coordinates can separate it. A minimum separating family gives a minimum-coordinate construction; its image must still pass the native-domain grammar.

### F5.2. Finite semialgebraic templates

Fix a dimension bound, a finite list of domain/operation/readout/section/morphism templates, and finite numbers of real parameters. The semantic state sorts, operations and predicates must also be given by finite first-order formulas over the ordered real field, with rational or explicitly algebraic coefficients. A finite semantic table can be given by a finite disjunction. Require a finite list of law/domain/relation contracts, or a finite first-order formula equivalent to the entire required package. Assume every native template, equality relation and well-formedness condition has such a definition as well. These hypotheses cover polynomial templates, rational templates with their denominator conditions, finite polynomial inequality descriptions, and rank conditions written by minors. A finite list of native templates alone does not make an arbitrary unencoded semantic structure or an infinite axiom scheme a real-closed-field decision problem.

Existence is the truth of a first-order sentence

\[
\exists\theta\,[W(\theta)\wedge
\text{closure, domain, legality, round-trip, operation and law conditions}].
\]

Each condition is first order: for example exact round trips are universal equalities over the declared domains; preserving a primitive is a universal polynomial/rational equality; relation reflection is a universally quantified equivalence. Quantifier elimination over real closed fields decides this sentence. If satisfiable, an algebraic parameter witness can be extracted, because the same rational/algebraic sentence holds in the field of real algebraic numbers. A deterministic witness choice is not automatically natural under semantic symmetries.

For a finite union of bounded templates with parameterized geometric morphisms, initiality is also first order: require that every admissible target parameter has exactly one admissible comparison. If arrows are state-map restrictions, express uniqueness by equality on the source state domain, not equality of redundant matrix parameters. Quantifying over unbounded dimensions or unbounded description lengths is outside this formula.

Running the decision for each dimension up to a supplied bound computes the minimum within that bound. Bounded ambient dimension alone does not bound polynomial degree, number of inequalities, number of simplexes, or the description of an arbitrary smooth function. It therefore does not supply a finite template family. No decidability or undecidability claim about arbitrary smooth media follows from this QE result.

Primary support for the decision theorem: Mahboubi and Cohen, *Formal proofs in real algebraic geometry: from ordered fields to quantifier elimination*, Logical Methods in Computer Science 8(1:2), 2012; author manuscript <https://arxiv.org/abs/1201.3731>, DOI <https://doi.org/10.2168/LMCS-8(1:2)2012>. The manuscript explicitly formalizes algebraic quantifier elimination in Coq. Tarski's original monograph is <https://www.jstor.org/stable/jj.8501420>.

### F5.3. Fixed-dimension native hardness: order coordinates

For a finite poset `P`, ask for an exact encoding into `R^3` satisfying

\[
x\le_P y\quad\Longleftrightarrow\quad e_i(x)\le e_i(y)\text{ for }i=1,2,3.
\]

This is a native coordinate-order inverse problem with a binary relation and fixed dimension. It is equivalent to order dimension at most three. From three linear extensions whose intersection is `P`, use the three rank coordinates. Conversely, sort each coordinate increasingly and break ties using one fixed linear extension of `P`. Every resulting order extends `P`. If `x` is not at most `y` in `P`, some coordinate is strictly larger for `x`, so that coordinate's order puts `y` before `x`. Their intersection is exactly `P`.

Thus the identity transformation on `P` reduces the dimension-three decision problem to the specified native realization problem and back. Rank coordinates in `{1,...,|P|}` provide a polynomial-size certificate verified by all pair comparisons. Yannakakis proves NP-completeness of the dimension-three problem, so this native synthesis decision is NP-complete. This is an on-axis hardness theorem; it is not a Turing-program simulation and does not contradict decidability.

When minimizing over `d>=0`, the singleton poset has geometric coordinate minimum zero: `R^0` has exactly one point, and its coordinate-order relation is the unique reflexive relation on that point. The conventional order dimension that requires a nonempty realizer is instead one. For every poset with at least two states, zero coordinates cannot be injective, so the two minima agree. The executable reports the actual geometric cost as `minimum_dimension` and the nonempty-realizer convention as `positive_coordinate_order_dimension`; for a singleton its geometric realizer is the empty list and its sole coordinate tuple is `[]`.

Source: M. Yannakakis, *The Complexity of the Partial Order Dimension Problem*, SIAM Journal on Algebraic Discrete Methods 3(3), 1982, 351–358, DOI <https://doi.org/10.1137/0603036>. The publisher abstract was retrieved and explicitly states the NP-completeness result. For the threshold phrasing and every fixed `k>=3`, Felsner, Mustaţă, Pergel, *The Complexity of the Partial Order Dimension Problem: Closing the Gap*, <https://doi.org/10.1137/15M1007720>, explicitly states the fixed-`k` threshold result.

For an explicitly supplied finite pane-profile matrix, minimum-pane selection is exactly set cover by F5, with the identity incidence transformation. This does not prove NP-hardness for an independently fixed geometric pane class unless arbitrary input incidence matrices are realizable in that class. The order-dimension result above does prove hardness for a fixed native geometric class.

### F5.4. A genuine geometric undecidability boundary, explicitly beyond a single convex polytope

Extend the ambient class from single convex polytopes to **finite geometric simplicial complexes in `R^5`**, with arbitrary finite subdivisions allowed. The semantic subject of a finite abstract complex `K` is its PL space `|K|`, with its piecewise-linear topology. A realization is a geometric complex `Q` in `R^5` and exact mutually inverse PL maps

\[
\rho:|K|\longrightarrow |Q|,
\qquad d:|Q|\longrightarrow |K|.
\]

Native structure is the actual PL topology and geometric gluing of faces. A preservation requirement for the affine mixture operation of each *original* simplex is deliberately absent: that stronger requirement would force the distinct, decidable linear-embedding problem.

The identity input transformation `K -> (|K|, this native class)` is a reduction from PL embeddability. If a realization exists, inclusion `|Q| -> R^5` composed with `rho` is a PL embedding. Conversely, a PL embedding is linear on some finite subdivision `K'`; its simplex images form a geometric complex `Q`, and the embedding and its inverse give the stated exact maps. Hence realization exists if and only if `K` PL-embeds in `R^5`.

Matoušek–Tancer–Wagner prove that this is undecidable already for input complexes of dimension at most four. Thus even fixed ambient dimension five and input simplex arity at most five do not decide this inverse problem when subdivision complexity is unbounded. Their Corollary 1.2 states the sharper absence of any computable bound on the subdivision size needed by positive instances. The obstruction is geometric complexity, with no arbitrary program accepted as a native primitive.

This does **not** establish undecidability for a single convex-polytope medium, a fixed triangulation with simplexwise affine maps, or the bounded semialgebraic templates of F5.2. With a fixed triangulation, linear embeddability is decidable by polynomial constraints. The precise boundary here is allowing an unbounded number of affine pieces in a PL embedding.

Primary source: J. Matoušek, M. Tancer, U. Wagner, *Hardness of embedding simplicial complexes in R^d*, JEMS 13 (2011), 259–295, DOI <https://doi.org/10.4171/JEMS/252>; full publisher PDF <https://ems.press/content/serial-article-files/31764>. Theorem 1.1 on PDF page 3 gives undecidability of `EMBED_(d-1 -> d)` for every `d>=5`; Corollary 1.2 gives the unbounded subdivision conclusion; Section 2, PDF pages 6–7, distinguishes PL and linear embeddings and states decidability of the latter. The undecidability theorem is used as an explicitly cited external theorem; the reduction to this absorption problem is the two-direction construction above.

## F6. Exact controls supplied in `foundations_code.py`

The module uses only the standard library. All definitions start with `f_`; `f_cases()` returns JSON specifications and `f_analyze(spec)` computes JSON results from them. It does not consult an expected-answer field.

* `affine_chain`: rational Gaussian elimination checks every affine comparison between the supplied chain placements and every native min/max identity; it computes affine dimensions, least possible dimension, and the exact initial-dimension formula proved in F1.3.
* `xor_coordinates`: exhaustive enumeration of **all functions** from the source Boolean vector group to the two-state factor independently extracts the homomorphisms, all minimum separating families, every coordinate-selection arrow among those families and the full evaluation, and factor uniqueness. It distinguishes the image's state count from the full product count.
* `pane_cover`: exhaustive profile covers and independent forbidden-hyperedge colorings compute the same minimum; explicit decoder permutations check synchronized exact coverage.
* `affine_mean_split`: exact linear algebra solves all coefficient constraints of a commutative idempotent affine binary operation; the rational mean witness and nonconvex synchronized-graph midpoint are checked independently. The field `supplied_pair_is_obstruction` concerns only the selected input pair. Equal supplied inputs do not witness the obstruction; the fixed full positive-real subject still has global minimum two panes, as the pair `(1,4)` proves.
* `translation_metric_split`: exact rational group and metric witnesses check the three-state norm contradiction and a finite set of exact power-of-two synchronization identities. The global exponential identity and impossibility in every dimension are established in F4.3, not inferred from finite samples.
* `order_dimension`: enumerates all linear extensions of a supplied nonempty poset of at most six states, searches for a minimum coordinate realizer, and verifies its coordinate embedding. It permits the zero-coordinate singleton realization and reports the positive-realizer convention separately. Standard-example `S_3` is an exact dimension-three control. This finite implementation is not a general-purpose QE engine and does not decide the PL extension.

The infinite categorical, smooth-link, and external complexity theorems have the proofs and explicit scope above. Finite replay corroborates their advertised controls; it is not a proof by testing of their universal quantifiers.

# Discrete inverse theorems and exact controls

This section fixes the native interface before stating a realization theorem. The word *coordinate* by itself imposes no algebraic restriction. Coordinates with arbitrary transported operations can realize every finite algebra in one coordinate; that observation supplies no absorption theorem. The results below concern specified factor operations, Hamming distance, coordinate order, permutation composition, typed function composition, and affine module operations. Their hypotheses are part of each theorem.

An operation-preserving embedding and uniform ambient law absorption are distinct conclusions. A source identity is absorbed only when it follows from the declared native grammar for every admitted configuration. An externally selected subalgebra is not a proof that arbitrary raw product configurations decode to source states. For a full product of finite state sets, exact coverage additionally requires surjectivity. The executable reports these conclusions separately.

## D1. Fixed-factor coordinate realization

Let \(A\) be a finite nonempty algebra of a fixed finitary signature \(\Sigma\), including any declared nullary operations. Let \(\mathcal K=(B_1,\ldots,B_s)\) be a finite list of finite nonempty \(\Sigma\)-algebras whose operations are declared native. Arbitrarily many coordinates may use these factors. A permitted coordinate realization is an injective homomorphism

\[
\rho:A\longrightarrow\prod_{j=1}^d B_{i_j}
\]

where every native operation on the product is evaluated coordinatewise. Empty products are allowed and have one element.

**Theorem D1.** The following are equivalent.

1. A permitted coordinate realization exists.
2. The homomorphisms from \(A\) into the permitted factors separate every distinct pair of elements of \(A\).
3. There are congruences \(\theta_1,\ldots,\theta_d\) of \(A\), each quotient \(A/\theta_j\) embeds into a permitted factor, and \(\bigcap_j\theta_j=\Delta_A\).

The minimum coordinate count equals the minimum number of these homomorphisms whose separated-pair sets cover \(\binom A2\).

**Proof.** Projecting an injective product homomorphism onto its coordinates gives homomorphisms \(h_j\). If all their values agree on \(x,y\), their product values agree, and injectivity gives \(x=y\). Conversely a separating family gives the injective homomorphism \(x\mapsto(h_1(x),\ldots,h_d(x))\). The kernel of each homomorphism is a congruence, and the induced map \(A/\ker h_j\to B_{i_j}\) is injective. Conversely compose the quotient maps with the given quotient embeddings. The kernel of the resulting product map is the intersection of the congruences. For a finite source, this intersection is the diagonal precisely when every distinct pair is separated. Repeated identical coordinate maps separate no additional pair, so an optimum is a subset of the finite list of all permitted homomorphisms. This proves the minimum formula. \(\square\)

The qualification “each quotient embeds into a permitted factor” is necessary. Merely knowing that a family of source congruences has diagonal intersection does not establish realizability in an independently fixed factor grammar. General congruence and subdirect-product terminology agrees with the author-hosted reference [D-S1]. The proof here supplies the entire result used by the verifier.

**Theorem D2: full products.** For any finite family of congruences \(\theta_i\), the quotient map

\[
q:A\longrightarrow\prod_i A/\theta_i
\]

is an isomorphism if and only if

\[
\bigcap_i\theta_i=\Delta_A,
\qquad
|A|=\prod_i|A/\theta_i|.
\]

Equivalently, it is injective and every choice of one block from each quotient has nonempty intersection. For specified homomorphisms \(h_i:A\to B_i\), replace the quotient cardinalities by \(|B_i|\); injectivity plus that cardinal equality is again necessary and sufficient for an isomorphism onto the full target product.

**Proof.** The first condition is precisely injectivity, by D1. The second says that the finite domain and codomain have equal cardinality. Together they imply bijectivity. A bijective homomorphism of algebras has a homomorphic inverse: for arbitrary target arguments take their unique preimages and use preservation of the operation. The block-intersection formulation states directly that each tuple of quotient blocks is in the image. \(\square\)

Surjective individual coordinates do not imply full product coverage. On the three-element algebra with empty signature, take partitions \(01\mid2\) and \(02\mid1\). Their intersection is diagonal, each projection is onto a two-element quotient, but their product has four elements. This is a subdirect embedding with one missing product state. The exact analyzer searches both minimum separating families and full permitted product realizations, and reports nontrivial product decompositions into proper quotients separately.

**Absorbed identities.** An equation holds in a nonempty product with coordinatewise operations if it holds in every factor; the converse follows by filling the other coordinates arbitrarily. Therefore commutativity, associativity, and idempotence transfer when they are identities of every permitted factor. Cancellation transfers by applying cancellation in each coordinate and then equality of tuples. Self-distributivity transfers in the same way as any other equation. A family of arbitrary factors does not force any of these laws merely by being Cartesian. These are exact grammar-dependent statements, not a classification of unrestricted Cartesian operations.

The evaluation map into the product indexed by all pairs \((B_i,h:A\to B_i)\) is a canonical separating family when D1 holds. Every coordinate realization uses projections of that family. This is not, by itself, an initial-object theorem for an unrestricted category of decoded realizations: its full product need not have exact source coverage, and arbitrary realization morphisms need not be uniquely selected coordinate projections.

### D1a. Complete finite commutative ring classification

Here all rings are finite, commutative, and unital; homomorphisms preserve the unit. The zero ring is admitted, and the product of an empty family of fields is the zero ring.

**Theorem D2a.** For such a ring \(R\), the following are equivalent:

1. \(R\) embeds into some product of fields.
2. \(R\) is reduced: it has no nonzero nilpotent element.
3. \(R\) is isomorphic to a finite product of fields.

When these conditions hold, let \(k\) be the number of distinct maximal ideals of \(R\). The canonical diagonal map

\[
R\longrightarrow\prod_{I\text{ maximal}}R/I
\]

is an isomorphism, and the minimum number of field coordinates in any injective ring representation is exactly \(k\). For the zero ring, \(k=0\). For a nonreduced ring, no number of field coordinates gives an injection. For every finite commutative ring, including nonreduced rings, the canonical diagonal map is surjective and its kernel is precisely the set of nilpotent elements.

**Proof of the classification.** A nilpotent maps to zero in every field, so an injective map into a product of fields implies reducedness. We prove the converse without invoking a structure theorem. Finiteness makes the positive powers of any \(a\in R\) eventually periodic: for some \(i\ge1,p\ge1\), \(a^{i+p}=a^i\), and multiplication by additional powers gives periodicity at all exponents at least \(i\). Choose a positive multiple \(N\) of \(p\) with \(N\ge i\). Then \(a^{2N}=a^N\), so \(e=a^N\) is idempotent. If \(a\) is not nilpotent, then \(e\ne0\). If \(a\) is not a unit, then \(e\ne1\), since \(a^N=1\) would supply the inverse \(a^{N-1}\).

Now suppose \(R\) is nonzero and reduced. If every nonzero element is a unit, \(R\) is a field. Otherwise choose a nonzero nonunit \(a\). Reducedness and the previous paragraph give an idempotent \(e\notin\{0,1\}\). The maps

\[
R\longrightarrow eR\times(1-e)R,\quad x\longmapsto(ex,(1-e)x),
\qquad (u,v)\longmapsto u+v
\]

are inverse ring homomorphisms; the two factors have respective units \(e\) and \(1-e\). The cross products vanish because \(e(1-e)=0\). Both factors are reduced, since their powers are computed in \(R\), and both have strictly smaller cardinality: they are nonzero proper ideals, as \(e\) and \(1-e\) are nontrivial idempotents. Induction on \(|R|\) expresses each factor, and therefore \(R\), as a product of fields. The zero ring supplies the empty-product base case. This proves all three equivalences.

**Proof of the canonical factors and minimum.** Write the resulting decomposition as \(R\cong\prod_{i=1}^kF_i\), and let \(e_i\) be the element with coordinate 1 in factor \(i\) and 0 in every other factor. These are nonzero pairwise orthogonal idempotents and \(\sum_i e_i=1\). For any unital homomorphism \(h:R\to K\) into a field, each \(h(e_i)\) is 0 or 1. Orthogonality permits at most one value 1, and their sum is 1, so precisely one is 1. Therefore one field coordinate can distinguish at most one \(e_i\) from zero. An injective family must distinguish all \(k\) of them, giving the lower bound \(k\); the \(k\) projections attain it.

A quotient \(R/I\) is a field exactly when \(I\) is maximal proper. Indeed, if \(I\) is maximal and \(a\notin I\), then \(I+(a)=R\), so \(1=i+ba\) for some \(i\in I,b\in R\), giving an inverse to \(a+I\). Conversely, in a field quotient, any ideal strictly larger than \(I\) includes an element with an invertible image, forcing that larger ideal to be all of \(R\). A surjective homomorphism from the displayed product to a field selects exactly one \(e_i\), as above. Its restriction to \(e_iR\cong F_i\) is injective: a nonzero kernel element would have an inverse and force the unit into the kernel. It is surjective because the other factors map to zero. Thus every maximal ideal is precisely the kernel of one factor projection, and the \(k\) projection kernels are distinct. This identifies the canonical field quotients with those factors and proves the minimum formula in terms of the intrinsic number of maximal ideals. Isomorphic field factors still have distinct projection kernels and count separately.

**Proof of the final statement for nonreduced rings.** Any two distinct maximal ideals \(I_i,I_j\) satisfy \(I_i+I_j=R\), since otherwise maximality would force one to include the other. Choose \(b_{ij}\in I_j\) congruent to 1 modulo \(I_i\). Then \(t_i=\prod_{j\ne i}b_{ij}\) is 1 modulo \(I_i\) and 0 modulo every other maximal ideal. For arbitrary residue representatives \(a_i\), the element \(\sum_i a_i t_i\) attains those residues, proving surjectivity. Every nilpotent belongs to every maximal ideal because a field has no nonzero nilpotent. Conversely, if \(a\) is not nilpotent, its eventual idempotent power \(e=a^N\) is nonzero. The ideal \((1-e)R\) is proper: multiplying an equation \(1=(1-e)r\) by \(e\) would give \(e=0\). Since the ring is finite, this proper ideal extends to a maximal ideal \(I\). That ideal cannot include \(e\), because it already includes \(1-e\). Hence it cannot include \(a\), whose power is \(e\). Thus the intersection of all maximal ideals is exactly the set of nilpotents. The zero ring satisfies the statement directly by the empty-product convention. \(\square\)

The executable discovers these factors from congruences, without a supplied list of field targets. A ring congruence is determined by its zero class \(I\): compatibility with subtraction gives \(x\equiv y\) exactly when \(x-y\in I\), and compatibility with addition and multiplication makes \(I\) an ideal. Conversely any ideal defines this congruence. Therefore enumerating congruences and retaining exactly those whose quotient tables are fields enumerates all maximal ideals once. The report `field_product_classification` gives the field quotients, canonical coordinate map, injectivity and surjectivity separately, its nilpotent zero fiber, and `minimum_field_coordinates`. When reduced, it also reconstructs the primitive orthogonal idempotents and checks their squares, cross products, sum, and factor cardinalities. For a nonreduced ring such as \(\mathbb Z/4\mathbb Z\), the quotient map can be surjective while failing injectivity.

This classification concerns the declared ring reduct. If a source signature has extra operations, maximal ring ideals need not be congruences for those operations. The verifier recomputes ring-reduct congruences when necessary and explicitly lists the extra operations for which no preservation claim is made. For example, adding a coordinate-swapping unary operation to \(\mathbb F_2\times\mathbb F_2\) exchanges its two maximal ideals; the expanded algebra has only the diagonal and total congruences, while its ring reduct still has two field quotients. The fixed-factor theorem D1 continues to use the whole supplied signature.

### D1b. The two ring controls

For \(\mathbb Z/6\mathbb Z\), permit native factors \(\mathbb F_2\) and \(\mathbb F_3\), with native field addition and multiplication. The map

\[
x\longmapsto(x\bmod2,x\bmod3)
\]

is a homomorphism for addition, multiplication, negation, zero, and one. Its inverse is

\[
(a,b)\longmapsto3a+4b\pmod6.
\]

The two composites are identities by direct reduction modulo 2 and 3 and direct enumeration modulo 6, respectively. Thus **one CRT pane absorbs both ring operations together**. Minimum coordinate count in this permitted factor list is two: neither a two-element nor a three-element factor admits an injection from six elements. The code independently enumerates all homomorphisms and congruences, finds this two-coordinate solution, verifies its full coverage, and reproduces the inverse.

For \(\mathbb Z/4\mathbb Z\), \(2\ne0\) but \(2^2=0\). If \(h\) is a ring homomorphism into a reduced ring, then \(h(2)^2=0\), so \(h(2)=0=h(0)\). Products of reduced rings are reduced, since nilpotence and equality to zero are tested coordinatewise. Consequently no injective ring homomorphism from \(\mathbb Z/4\mathbb Z\) to any product of fields or other reduced rings exists. Any number of reduced-ring homomorphism panes still fails to distinguish 0 and 2.

This does **not** forbid a coordinate realization using a native \(\mathbb Z/4\mathbb Z\) factor. One such coordinate gives an isomorphism, and the verifier explicitly accepts it. Modular addition and modular multiplication can be declared by their uniform arithmetic formulas, without copying a source multiplication table into a special native primitive.

There is also a distinct nontrivial-product obstruction: \(\mathbb Z/4\mathbb Z\) has only idempotents 0 and 1, as the four square calculations show. A product of two nontrivial unital rings has the additional idempotent \((1,0)\). Hence \(\mathbb Z/4\mathbb Z\) has no decomposition into two or more nontrivial unital ring factors. This statement is weaker than “no coordinate realization” and stronger than a failure of one chosen decomposition. The analyzer finds its three congruences and no nontrivial quotient-product decomposition.

## D2. Partial-cube cuts and the exact dimension

Let \(G=(V,E)\) be a finite connected simple graph, with shortest-path distance \(d_G\). For an oriented edge \(ab\), write

\[
W_{ab}=\{x:d_G(x,a)<d_G(x,b)\}.
\]

A set \(W\subseteq V\) is graph-convex when

\[
x,y\in W,\quad d_G(x,z)+d_G(z,y)=d_G(x,y)
\quad\Longrightarrow\quad z\in W.
\]

**Theorem D3.** The graph embeds isometrically in a binary Hamming cube if and only if it is bipartite and every \(W_{ab}\) is graph-convex. In that case its minimum Hamming-cube dimension is the number of distinct unoriented splits \(\{W_{ab},W_{ba}\}\). Assigning one bit per distinct split constructs a minimum-dimensional embedding. The zero-dimensional cube is admitted for a one-vertex graph.

**Proof.** Suppose \(G\) embeds isometrically in a cube. Every edge flips exactly one cube coordinate; bipartiteness follows from parity of the bit sum. For an edge flipping coordinate \(i\), comparison of Hamming distances to its endpoints shows that \(W_{ab}\) is exactly the vertices with the coordinate value of \(a\). A shortest graph path maps to a cube geodesic. Such a path never flips a coordinate twice, so every coordinate halfspace is graph-convex.

Conversely assume bipartiteness and convexity. The two semicubes of an edge partition \(V\), because distances to adjacent vertices differ by exactly one in a bipartite graph. If any edge \(uv\) crosses a convex split \(W,W^c\), with \(u\in W\), then \(W=W_{uv}\). Indeed if \(x\in W\) were closer to \(v\), a shortest path from \(x\) to \(v\), followed by the edge to \(u\), would be a shortest path between vertices of \(W\) passing through \(v\notin W\), a contradiction. Thus \(x\) is closer to \(u\); the same argument in \(W^c\) proves equality of the split. Every edge therefore crosses exactly its own distinct semicube split. A geodesic crosses each convex split at most once. Consequently its length equals the number of splits separating its endpoints, which is their Hamming distance in the bit assignment.

In any cube embedding each used coordinate equals one of these semicube splits, by the first paragraph, and distinct splits cannot use the same coordinate. Thus every embedding uses at least as many coordinates as the construction. \(\square\)

These are the Djoković cuts; equality of their unoriented splits is also the Djoković–Winkler edge equivalence in a partial cube. The historical primary source is [D-S2]. No assertion is made that a graph is a partial cube merely because it has a binary vertex labeling.

The verifier returns all distances, all canonical splits, all bit coordinates, and the minimum dimension. It verifies Hamming distance against every graph distance. On failure it supplies either a bipartiteness obstruction or a nonconvex-semicube witness \((x,z,y)\), together with the exact distance equality. The undirected Hasse graph of the finite circle is \(C_4\), with dimension two. \(C_6\) has dimension three. \(K_{2,3}\) is bipartite but fails convexity; a triangle fails bipartiteness.

## D3. Coordinate order and the four-point finite circle

For a nonempty finite poset \(P\), use the conventional positive order dimension: the minimum number of linear extensions whose intersection equals the given order. Thus a singleton and a chain have dimension one. This convention differs from the optional zero-coordinate convention for the singleton set.

When the geometric optimization permits \(\mathbb R^0\), the actual minimum coordinate dimension is zero for a singleton and equals the positive order dimension for every poset with at least two elements. The empty tuple provides the singleton embedding, whereas \(\mathbb R^0\) has only one point and cannot admit an injection from two distinct states. The verifier reports both `dimension` (the positive order-dimension convention) and `minimum_coordinate_dimension`, with a separate `minimum_coordinate_embedding`. These coincide for the four-point circle.

**Theorem D4.** A finite poset has an order embedding into coordinatewise order on \(\mathbb R^d\), for \(d\ge1\), if and only if its order dimension is at most \(d\).

**Proof.** For a realizer \(L_1,\ldots,L_d\), map each element to its ranks in those orders. Coordinatewise comparison then holds precisely when every extension compares the pair in the prescribed direction, which is precisely the source order. Conversely, given a coordinate-order embedding, sort by each coordinate and resolve coordinate ties by one fixed linear extension of \(P\). These sorts are linear extensions. If \(x\not\le_Py\), order reflection supplies a coordinate with \(f_i(x)>f_i(y)\), so the corresponding extension reverses that pair. Their intersection is therefore \(P\). \(\square\)

The order-dimension concept originates in [D-S3]. The finite algorithm here enumerates every linear extension and solves an exact cover problem: for each ordered incomparable pair \((x,y)\), choose an extension putting \(y\) before \(x\). The minimum cover is a minimum realizer, so both existence and minimality are computed rather than inferred from one successful layout.

For the four-point finite circle, take minimal elements \(a,b\), maximal elements \(c,d\), and all four strict relations \(a<c,a<d,b<c,b<d\). Its two linear extensions

\[
a<b<c<d,\qquad b<a<d<c
\]

give coordinates

\[
a=(0,1),\quad b=(1,0),\quad c=(2,3),\quad d=(3,2).
\]

One coordinate would make the poset a chain, so the minimum is two. Its upper-set Alexandrov topology has the seven open sets

\[
\varnothing,\{c\},\{d\},\{c,d\},\{a,c,d\},\{b,c,d\},\{a,b,c,d\}.
\]

This topology is not the Euclidean subspace topology of the four coordinate points. Every open neighborhood of \(a\) includes \(c\); hence \(a,c\) have no disjoint neighborhoods. Every subspace of a Euclidean space is Hausdorff, and every finite Euclidean subspace is discrete, so no homeomorphic Euclidean embedding exists. The four-point order embedding and the two-dimensional Hamming embedding of its Hasse graph are separate representations with separate semantics. The order complex has four vertices and four edges in one cycle; any claim about its geometric realization concerns that simplicial complex, not equality of its topology with the finite Alexandrov topology.

## D4. Matching composition, loops, and Latin 3-nets

A matching on a finite boundary set \(S\) denotes a permutation of \(S\); native boundary gluing and path tracing denote ordinary function composition. Fix this multiplication interpretation. A composition-matching representation of a finite loop \((L,*)\) is an injective map

\[
\lambda:L\longrightarrow\operatorname{Sym}(S),\qquad
\lambda(a*b)=\lambda(a)\circ\lambda(b).
\]

**Theorem D5.** A finite loop has such a faithful representation if and only if it is associative, equivalently a group.

**Proof.** Composition gives

\[
\lambda((a*b)*c)
=(\lambda(a)\circ\lambda(b))\circ\lambda(c)
=\lambda(a)\circ(\lambda(b)\circ\lambda(c))
=\lambda(a*(b*c)).
\]

Injectivity yields associativity. An associative loop is a group: its left and right inverses agree because \(l=l*(a*r)=(l*a)*r=r\). Conversely, for a group define \(\lambda(a)(x)=a*x\). Every left translation is bijective, associativity proves composition preservation, and evaluating at the identity proves injectivity. \(\square\)

The theorem does not obstruct assigning a permutation to each row of a nonassociative loop table. Those row permutations exist, but their product is not the permutation of the loop product. It also does not obstruct an independently declared loop operation implemented by selecting a row and applying it. The operation protocol is essential.

**Exact minimum matching degree.** For a finite group \(G\), every orbit of an action is equivariantly isomorphic to a coset action \(G/H\): choose an orbit point \(s\), let \(H\) be its stabilizer, and send \(gH\) to \(gs\). Equality of the two orbit points is equivalent to equality of their cosets. The action kernel on \(G/H\) is the intersection of the conjugates of \(H\). An action is faithful exactly when the kernels of its orbit actions have intersection \(\{e\}\). Therefore the minimum permutation degree is the minimum sum of indices \([G:H_i]\) for a family of subgroups whose coset-action kernels intersect trivially. Repeating the same orbit type cannot help faithfulness. Enumerating all subgroups and solving a weighted cover problem on the nonidentity elements computes the exact minimum. The code constructs all coset permutations and verifies both faithfulness and all composition equations.

For \(C_5\), the five-point regular action is minimum: a permutation of order five must have a cycle of length divisible by five, since its order is the least common multiple of its cycle lengths. The exact algorithm returns degree five. Extra tests return degree five for \(C_6\), degree four for \(C_2\times C_2\), and degree three for \(S_3\), confirming that the algorithm is not merely returning the regular action size.

For exact \(C_5\) state coverage, one native subgrammar is the orientation-preserving Euclidean symmetries of a fixed regular pentagon. These are precisely its five rotations: an isometry preserving the vertex set fixes its centroid, and an orientation-preserving isometry fixing that point is a rotation through a multiple of \(2\pi/5\). Decode that multiple modulo five. Rotation composition is addition modulo five, and every admitted rotation has one source state. By contrast, the unrestricted five-wire matching grammar admits all \(5!=120\) permutations; the five rotations give an embedded subgroup, not exact coverage of that larger raw domain. Generic permutation composition does not force commutativity; this fixed-center rotation grammar does.

The pinned Q55 nonassociative loop, indexed in the source order \(\mathtt{aa10},\ldots,\mathtt{aa14}\), is [D-S4]:

| \(*\) | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 2 | 3 | 4 |
| 1 | 1 | 0 | 3 | 4 | 2 |
| 2 | 2 | 3 | 4 | 0 | 1 |
| 3 | 3 | 4 | 1 | 2 | 0 |
| 4 | 4 | 2 | 0 | 1 | 3 |

Every row and column is a permutation and 0 is the identity. However,

\[
(1*1)*2=0*2=2,\qquad1*(1*2)=1*3=4.
\]

Both this table and the \(C_5\) table define a **combinatorial Latin 3-net**. Its points are ordered pairs \((x,y)\). The three line classes are rows \(R_x\), columns \(C_y\), and symbol lines \(S_z=\{(x,y):x*y=z\}\). Any two lines from distinct classes meet in exactly one point: row-column intersection is immediate, while row-symbol and column-symbol intersections follow from the Latin conditions. Lines in the same class are disjoint. Thus Latin incidence alone does not imply associativity. Straight-line realizability in a Euclidean or projective plane is an additional problem and is not claimed here.

A false associativity equation for the nonassociative loop cannot become true by placing it in two synchronized panes. A pane split can preserve different true law packages; it cannot soundly absorb a law the source violates.

### Row-permutation grammar countercode

In the grammar \(x*y=\pi_x(y)\), with an independently chosen permutation \(\pi_x\) for each row, left cancellation follows from injectivity of \(\pi_x\). The two-row table

\[
\begin{pmatrix}1&0\\1&0\end{pmatrix},\qquad x*y=1-y,
\]

is a valid native code. It violates right cancellation, commutativity, associativity, existence of a two-sided unit, idempotence, and right self-distributivity. For example, \((x*y)*z=1-z\), while \(x*(y*z)=z\) and \((x*z)*(y*z)=z\). The executable returns concrete witnesses for each failed equation. These countercodes prove the listed laws are not uniform consequences of the generic row-permutation grammar; they do not forbid more structured finite permutation or affine grammars.

## D5. The split-retraction category in typed functions

Use the orientation of the pinned Q55 independent definition [D-S5]. There are two types \(A,B\), five arrows

\[
1_A,1_B,i:B\to A,r:A\to B,e:A\to A,
\]

and equations \(ri=1_B\), \(ir=e\ne1_A\). The full composition table, with row arrow applied after column arrow, is

| \(f\circ g\) | \(1_A\) | \(1_B\) | \(i\) | \(r\) | \(e\) |
|---|---|---|---|---|---|
| \(1_A\) | \(1_A\) | undefined | \(i\) | undefined | \(e\) |
| \(1_B\) | undefined | \(1_B\) | undefined | \(r\) | undefined |
| \(i\) | undefined | \(i\) | undefined | \(e\) | undefined |
| \(r\) | \(r\) | undefined | \(1_B\) | undefined | \(r\) |
| \(e\) | \(e\) | undefined | \(i\) | undefined | \(e\) |

There are 13 defined products and 12 undefined ordered pairs. Native typed functions absorb matching-endpoint composability, associativity, and units, since their composition is defined by substitution and the identity is the identity function. A faithful concrete realization is

\[
A=\{0,1\},\quad B=\{0\},\quad
i(0)=0,\quad r(0)=r(1)=0,\quad e(0)=e(1)=0.
\]

It has minimum total fiber cardinality three. The two distinct endomorphisms \(1_A,e\) require \(|A|\ge2\), because a set of size zero or one has only one endofunction. Since \(r:A\to B\) exists and \(A\ne\varnothing\), \(|B|\ge1\). The displayed construction attains both bounds.

There is also an explicit native generated arrow domain. Start with the two identity functions and the typed functions \(i,r\), and close under typed function composition, identifying functions exactly when their source type, target type, and value tuple agree. Composing \(i\) after \(r\) creates the constant endofunction \(e\); the remaining composites produce one of these same five functions. The resulting native category therefore has exactly the five source arrows. This domain is defined by function composition from two generators, without a source composition-table lookup or a whitelist of five arrow records. The underlying point-fiber cost is three; the resulting arrow-state count is five. These are different counts.

The formal category specification admits `native_generators`, a list of arrow indices. The split-retraction control supplies `[2,3]` for \(i,r\). After synthesizing a minimum faithful typed-function interpretation, the verifier computes this closure using only typed function values and substitution. It reports `generated_native_arrow_count: 5`, the generated function records, and `native_generator_exact_coverage: true`. With no supplied generators, the closure starts from identities alone; omitting either \(i\) or \(r\) prevents exact coverage. Malformed generator indices are rejected. Ground source-table verification remains a separate preparation check.

**Theorem D6: uniform finite typed-function realization.** Every finite category admits a faithful functor to finite sets. A witness with total fiber cardinality equal to its number of arrows is

\[
F(X)=\coprod_Y\operatorname{Hom}(Y,X),\qquad
F(f)(h)=f\circ h.
\]

**Proof.** Each arrow \(h\) retains its source tag \(Y\). Composition with \(f:X\to X'\) gives a well-typed arrow \(Y\to X'\), hence a function \(F(X)\to F(X')\). The source category's identity and associative laws give functoriality. If \(f,g:X\to X'\) induce the same function, evaluate them on \(1_X\in F(X)\): their values are respectively \(f,g\), so \(f=g\). Thus the functor is faithful. Every arrow belongs to exactly one incoming-arrow set, so the sum of their cardinalities is the number of arrows. \(\square\)

For this category, the construction has fiber sizes \((3,2)\), using five elements; the explicit \((2,1)\) realization is smaller. To compute a minimum for any finite input category, enumerate total fiber size from zero through the proved incoming-arrow bound, enumerate all size vectors and all typed arrow functions, and check identities, composition, and inequality of distinct parallel arrows. These finite searches are exhaustive, and the theorem guarantees a terminating upper bound. Empty fibers are permitted; faithfulness is required on each hom-set, while the source type tags remain distinct.

This conclusion must be kept separate from two other claims. First, particular named equations such as \(ri=1_B\) do not hold for every arbitrary independently editable pair of typed functions. They are checked for this prepared embedding, or follow by construction in a native split-retraction grammar: take \(A=B\sqcup C\), let \(i\) be inclusion, choose a function \(f:C\to B\), and define \(r=[1_B,f]\) and \(e=ir\). Then \(ri=1_B\) follows from restriction to the \(B\) summand. Defining \(e=ir\) alone would not force that equation. Second, typed indexed substitution is not Q01 one-copy gluing of opaque arrow colors. Q56's Q01 classification still excludes this nondiscrete category from that particular grammar. The current analyzer validates the finite category and reports that inherited Q01 predicate, while exhibiting a successful realization in the richer typed-function grammar. No earlier obstruction is silently generalized to all finite categories or all fibered media.

## D6. Tetrahedral quandle: an affine grammar that absorbs self-distributivity

Let \(M\) be an abelian group with automorphism \(T\). Declare the native binary operation

\[
x*y=Tx+(I-T)y.
\]

This is an Alexander quandle operation; the primary research reference for the finite family is [D-S6].

**Theorem D7.** Every operation of this form is idempotent, has bijective right translations, and satisfies right self-distributivity. It has bijective left translations if and only if \(I-T\) is bijective.

**Proof.** Idempotence is \(Tx+(I-T)x=x\). For fixed \(y\), the right translation is the automorphism \(T\) followed by addition of a constant, so it is bijective. For self-distributivity, expand using additivity:

\[
(x*y)*z=T^2x+T(I-T)y+(I-T)z.
\]

On the other side,

\[
(x*z)*(y*z)
=T^2x+(I-T)Ty+\bigl(T(I-T)+(I-T)^2\bigr)z.
\]

The endomorphisms \(T\) and \(I-T\) commute, and the coefficient of \(z\) in the last expression is \((T+I-T)(I-T)=I-T\), giving equality. For fixed \(x\), the left translation is \(I-T\) followed by a translation, giving the last equivalence. \(\square\)

For the tetrahedral quandle take

\[
\mathbb F_4=\mathbb F_2[\omega]/(\omega^2+\omega+1),\qquad T(x)=\omega x.
\]

The polynomial has no root in \(\mathbb F_2\), so this quotient is a field. Both \(\omega\) and \(1-\omega=1+\omega\) are nonzero. In the element order \((0,1,\omega,1+\omega)\), encode them as \((0,1,2,3)\); addition is bitwise xor. The resulting table is

\[
\begin{pmatrix}
0&3&1&2\\
2&1&3&0\\
3&0&2&1\\
1&2&0&3
\end{pmatrix}.
\]

This agrees entry-for-entry with the pinned Q55 tetrahedral input in its source order \((\mathtt{w8},\mathtt{q2},\mathtt{n7},\mathtt{b5})\) [D-S7]. Thus the equality is checked, not assumed from the name “tetrahedral.”

The native dimension is one affine coordinate over \(\mathbb F_4\), and this is minimum because a zero-dimensional vector space has one point. In an \(\mathbb F_2\)-linear interface, two coordinates are necessary by cardinality and sufficient via the basis \((1,\omega)\). In that basis

\[
T=\begin{pmatrix}0&1\\1&1\end{pmatrix}.
\]

The two \(\mathbb F_2\) coordinates permit this coupled linear map. This is not a decomposition into independent one-dimensional \(\mathbb F_2\) Alexander factors: the only invertible linear map on one \(\mathbb F_2\) coordinate is the identity, which gives the operation \(x*y=x\), and products of those operations remain projections.

The code validates the abelian group, the automorphism, the field multiplication, the scalar formula, the whole quandle table, the prime-field coordinates, and both dimension statements. Generic row permutations do not absorb self-distributivity, as the countercode above shows; this affine grammar does. Therefore the Q55 row-matching limitation is a limitation of that grammar, not a theorem against finite coordinates or fibers.

### D6a. A complete table-only inverse for Latin Alexander realizations

The preceding construction verifies a supplied additive operation and automorphism. An inverse construction must also recover those data from the subject operation itself. The following criterion does so without searching over source-specific additive tables.

Let \((Q,*)\) be a finite nonempty idempotent quasigroup: every row and column is a permutation and \(x*x=x\). Choose any state \(e\). Set

\[
f(x)=x*e,\qquad g(y)=e*y,\qquad
x\mathbin{+_e}y=f^{-1}(x)*g^{-1}(y).
\]

Both inverses exist by the quasigroup assumptions. The new operation is again a quasigroup, and \(e\) is its two-sided identity: idempotence gives \(f(e)=g(e)=e\), whence \(x+_e e=f^{-1}(x)*e=x\) and \(e+_e y=e*g^{-1}(y)=y\).

**Theorem D7a.** The following conditions are equivalent.

1. \((Q,*)\) embeds operation-preservingly into an Alexander operation \(u*v=Tu+(I-T)v\) on an abelian group with automorphism \(T\).
2. \(+_e\) is commutative and associative, and \(f\) preserves \(+_e\).
3. \((Q,+_e,e)\) is an abelian group, \(f\) and \(I-f\) are automorphisms, and
   \[
   x*y=f(x)+_e(I-f)(y)
   \]
   reproduces the original table exactly.

Here \((I-f)(y)=y+_e(-_e f(y))\). If these conditions hold, the abelian group operation and the automorphism are uniquely determined by the chosen origin \(e\). If one of the checks in condition 2 fails, no relabeling or increase in target dimension can repair an Alexander realization. Self-distributivity is a conclusion; it is not a premise silently imposed on the input table.

**Proof of necessity.** Suppose \(\rho:Q\to M\) is an injective operation-preserving map into an abelian Alexander group \(M\), and translate the target so that \(\rho(e)=0\). Translation preserves the operation formula because its coefficients sum to the identity. Then

\[
\rho(f(x))=T\rho(x),\qquad
\rho(g(y))=(I-T)\rho(y).
\]

Consequently, using the inverses of the two permutations of \(Q\),

\[
\rho(x+_e y)
=T\rho(f^{-1}(x))+(I-T)\rho(g^{-1}(y))
=\rho(x)+\rho(y).
\]

This calculation only requires \(g\) to be bijective on the finite source; it does not require \(I-T\) to be bijective on all of the target. Associativity and commutativity of target addition therefore transfer by injectivity to \(+_e\), and additivity of \(T\) transfers to \(f\). It also shows that any additive operation making the marked source into an exact Alexander group with zero \(e\) must equal the displayed \(+_e\); then \(f(x)=x*e\) forces its automorphism as well.

**Proof of sufficiency.** The operation \(+_e\) is a quasigroup with identity \(e\). If it is associative, its left and right inverses agree, so it is a group; the commutativity check makes it abelian. The permutation \(f\) is an automorphism precisely when its tested addition equations hold. From the definition,

\[
f(x)+_e g(y)=x*y.
\]

Putting \(y=x\) and using idempotence gives \(f(x)+_e g(x)=x\), hence \(g=I-f\). It is already a permutation, and the difference of two additive maps is additive in an abelian group, so it is an automorphism. Thus the original operation is exactly the stated native Alexander formula. The identity map is its preparation and decoder, with no additional states. D7 proves all the resulting quandle laws. This proves the equivalence and uniqueness. \(\square\)

The choice of origin does not affect existence. If the conditions hold at one origin, condition 1 holds, so necessity proves them at every origin. Changing origin from \(e\) to \(e'\) changes the recovered addition by translation: \(x+_{e'}y=x+_e y-_e e'\). The translation between the two pointed groups is an isomorphism and preserves the original quandle operation. Every source relabeling conjugates the recovered operations because the construction uses only the operation, permutation inverse, and the marked origin.

**Prime-field dimension.** The recovered nontrivial additive group admits additive coordinates over a prime field exactly when every nonzero element has the same prime order \(p\). Necessity follows from the additive orders in any \(\mathbb F_p\)-vector space. For sufficiency, define scalar multiplication by repeated addition; the abelian group axioms and \(px=0\) give all vector-space axioms. A basis can be constructed by repeatedly choosing an element outside the span already generated. If the basis has \(r\) elements, every state has a unique coefficient tuple in \(\mathbb F_p^r\), so \(|Q|=p^r\). The additive automorphism \(f\) is automatically \(\mathbb F_p\)-linear. Cardinality forces every faithful \(\mathbb F_p\)-coordinate encoding to have dimension at least \(r\), and the constructed coordinates attain it. The trivial source has dimension zero over any prime field; the verifier chooses \(\mathbb F_2\) as one witness. A composite additive order, or two different nonzero additive orders, is an explicit obstruction to coordinates preserving the recovered addition over every prime field.

For the tetrahedral table and \(e=0\), this procedure recovers bitwise XOR addition and \(f=(0,2,3,1)\) directly. Its two-dimensional prime-field coordinates reproduce the previously displayed matrix. No additive group table or automorphism is supplied to the inverse input. By contrast, the idempotent Latin table

\[
\begin{pmatrix}
0&2&1&4&3\\
3&1&4&2&0\\
4&3&2&0&1\\
1&4&0&3&2\\
2&0&3&1&4
\end{pmatrix}
\]

has recovered products \(1+_0 2=4\) and \(2+_0 1=3\). This is an obstruction to every Alexander-group embedding, not merely failure of one guessed module. The table also fails right self-distributivity; the algorithm checks that law separately and does not assume it. Another control \(x*y=2x-y\) modulo 9 does recover a valid abelian Alexander group, but its additive element of order 9 obstructs every prime-field additive coordinate system. This separates the abelian-group medium from the finite-field vector medium.

The `latin_affine` analyzer takes only `table` and optional `origin`. It computes the two inverse translations, the recovered addition, every group and additivity check, the reconstructed operation table, and the prime-field coordinates or their obstruction. It also constructs the native modular arithmetic realization proved next. A failed prerequisite such as idempotence or cancellation supplies its concrete source-table witness. These finite checks give a complete decision procedure for this native interface. They do not classify non-Latin Alexander quandles, which remain covered by the supplied-module verification interface rather than this inverse criterion.

### D6b. Native cyclic arithmetic for every successful finite inverse

Recovering an abelian operation table is an intermediate compilation step. The executable positive result uses a full product of cyclic residue groups, componentwise modular addition, and integer residue matrices. Its native operation never consults the source operation table. The following elementary decomposition proof justifies termination and exact coverage for every successful finite input.

**Lemma: maximal order is an exponent.** In a finite abelian group, if elements have respective orders \(a,b\), some element has order \(\operatorname{lcm}(a,b)\). For each prime \(p\) dividing that least common multiple, choose the larger \(p\)-power dividing \(a\) or \(b\), and obtain an element of precisely that order by multiplying the corresponding element by its order divided by that \(p\)-power. Sum these chosen prime-power elements. Their orders are pairwise coprime. The sum has order equal to their product: the product annihilates it, while multiplying any relation by the product of all the other prime powers isolates the selected prime-power summand with a coefficient coprime to its order. Thus each prime power divides the order of the sum. This proves the lemma. If \(m\) is the maximum element order, every element order divides \(m\), since otherwise the lemma would produce an order strictly larger than \(m\). Therefore \(mx=0\) for every group element \(x\).

**Lemma: a cyclic subgroup of maximum order splits.** Let \(g\) have maximum element order \(m\) in a nontrivial finite abelian group \(G\); by the preceding lemma, \(m\) annihilates all of \(G\). The homomorphism \(\phi:\langle g\rangle\to\mathbb Z/m\mathbb Z\), \(\phi(g)=1\), extends to all of \(G\). To prove this constructively, suppose it has been defined on a subgroup \(H\) and choose \(h\notin H\). Let \(k\) be the least positive integer with \(kh\in H\). Because \(mh=0\), division with remainder gives \(k\mid m\). Put \(z=\phi(kh)\). Then

\[
\frac{m}{k}z=\phi(mh)=0\pmod m.
\]

Hence an integer representative of \(z\) is divisible by \(k\), and there exists \(y\in\mathbb Z/m\mathbb Z\) with \(ky=z\). Define

\[
\phi'(u+th)=\phi(u)+ty,\qquad u\in H,\quad 0\le t<k.
\]

The residue \(t\) is unique, because two such expressions would place a nonzero multiple \(rh\), \(0<|r|<k\), in \(H\). Once \(t\) is fixed, \(u\) is unique as well. This proves well-definedness. To check additivity, reduce a sum \(t+t'=qk+r\): replacing \(qkh\) by its element of \(H\) changes the image by \(qz=qky\), exactly as the formula requires. Thus \(\phi'\) is an extension homomorphism. Its domain is the strictly larger subgroup \(H+\langle h\rangle\). Repeating finitely many times produces \(\phi:G\to\mathbb Z/m\mathbb Z\) with \(\phi(g)=1\).

The maps

\[
G\longrightarrow\mathbb Z/m\mathbb Z\times\ker\phi,
\quad x\longmapsto\bigl(\phi(x),x-\phi(x)g\bigr),
\qquad (j,u)\longmapsto jg+u
\]

are inverse homomorphisms. The second coordinate belongs to the kernel because \(\phi(g)=1\); both composites are identities by substitution. The product is full, with no admissibility filter on residue tuples. Since \(m\ge2\), the kernel has strictly smaller cardinality. Induction therefore gives an explicit isomorphism

\[
G\cong\prod_{i=1}^s\mathbb Z/m_i\mathbb Z.
\]

The trivial group is the empty product. The executable chooses the least-labelled element among those of maximum order, extends the retraction by least available states and least solving residues, and recursively decomposes its kernel. It checks each constructed retraction on every pair, and records the generators, modular congruences used in extension, kernels, coordinate map, and inverse decoding. Thus the proof does not assume an unimplemented finite abelian classification oracle.

**Transporting the native operation.** Let \(g_j\) be the source group element corresponding to the \(j\)-th cyclic generator. If the \(i\)-th coordinate of \(Tg_j\) is \(A_{ij}\), then in residue coordinates

\[
(Tv)_i=\sum_j A_{ij}v_j\pmod{m_i}.
\]

This is well-defined on cyclic residue classes precisely when

\[
m_i\mid m_jA_{ij}\qquad\text{for all }i,j.
\]

Necessity follows by changing the \(j\)-th representative by its period \(m_j\); sufficiency follows by adding such representative changes. The constructed matrix satisfies these divisibilities because \(m_jg_j=0\) and \(T\) is additive. Additivity also proves the matrix formula on every sum of cyclic generators. The code constructs matrices for \(T\), \(T^{-1}\), \(I-T\), and \((I-T)^{-1}\), verifies all period conditions and inverse composites, and verifies the native formula

\[
v*w=Av+(I-A)w
\]

using only integer sums, products, and reduction modulo the corresponding \(m_i\). It compares the result with the preparation of each source product, after independently verifying that preparation is bijective onto the entire residue product. The source table is used to establish that certificate, not as a primitive of native execution.

For \(x*y=2x-y\) modulo 9, the resulting native domain is \(\mathbb Z/9\mathbb Z\), with matrices \(T=(2)\), \(T^{-1}=(5)\), \(I-T=(8)\), and \((I-T)^{-1}=(8)\). A further test starts from a 27-state table on \(\mathbb Z/3\mathbb Z\times\mathbb Z/9\mathbb Z\) with coupled triangular automorphism. The recovered cyclic moduli are \((9,3)\) and its native matrix is

\[
\begin{pmatrix}2&0\\1&2\end{pmatrix},
\]

so the checks exercise unequal periods and a nonzero off-diagonal entry. These groups are not elementary abelian, but their modular native realizations are exact.

**Sharp minimum number of cyclic coordinates.** The maximal-order construction also certifies the minimum. Its moduli satisfy \(m_{i+1}\mid m_i\), because every element of the kernel at a stage has order dividing that stage's maximum order. If there are \(s>0\) factors, choose a prime \(p\mid m_s\). Then \(p\) divides every \(m_i\), and each cyclic factor has exactly \(p\) elements killed by \(p\). Consequently

\[
|G[p]|=p^s,\qquad G[p]=\{x\in G:px=0\}.
\]

In any finite cyclic group the number of elements killed by \(p\) is \(\gcd(p,m)\le p\); in an infinite cyclic group it is one. An additive injection from \(G\) into a product of \(d\) cyclic groups restricts to an injection of \(G[p]\) into a set of size at most \(p^d\). Therefore \(p^s\le p^d\), so \(d\ge s\). The constructed full product attains \(s\). For a Latin Alexander embedding, D7a reconstructs an additive injection after translation of the marked origin, so the same lower bound applies to coupled cyclic-coordinate Alexander media. For the singleton source the minimum is zero, attained by the empty product. The program checks the divisibility chain, enumerates the states killed by the chosen prime directly from addition, and verifies their cardinality \(p^s\); this is its `p_torsion_lower_bound` certificate. Thus `minimum_cyclic_coordinates` is exact. This cyclic-coordinate minimum and the separately proved prime-field minimum are different resource questions.

## D7. Executable contract, evidence, and limits

`d_cases()` returns sixteen JSON-serializable formal specifications. `d_analyze(spec)` dispatches only on the declared native interface kind; it never inspects the human-facing `id`. The kinds are `algebra`, `graph`, `poset`, `loop`, `permutation_rows`, `category`, `alexander`, and `latin_affine`. Every operation table, relation, endpoint map, or affine parameter is supplied as data. Nullary, unary, and arbitrary finite-arity operations are supported in the algebra branch; binary controls use square tables. Ring operation roles explicitly name which supplied symbols denote addition, multiplication, negation, zero, and one.

Reports compute actual congruences, actual homomorphisms, separated pairs, minimum coordinate covers, full-product witnesses, nonzero nilpotents, distance cuts, minimum realizers, associative-law counterexamples, minimum faithful group actions, typed function witnesses, and affine field witnesses. An optional claim has the form `{"path":["minimum_coordinates"],"equals":2}`. Unsupported paths, type changes such as boolean versus integer, and mismatching values are rejected through `claims_verified: false`; malformed formal structures raise `ValueError`. The combined command-line program can convert these verdicts to nonzero exit status. There are no input-name-dependent expected results in the analyzer.

Finite completeness follows from the following bounds.

| Interface | Exhaustive finite search or certificate |
|---|---|
| Fixed factor algebras | All functions \(A\to B_i\), operation checks, all source partitions, and exact separated-pair set cover |
| Full products | Diagonal kernel intersection and exact product cardinality; all relevant quotient families and permitted coordinate families |
| Partial cubes | All-pairs graph distances, all edge semicubes, convexity, and all-pairs Hamming equality |
| Product chains | Every linear extension and exact cover of ordered incomparable pairs |
| Permutation composition | Every subgroup, its coset action and kernel, and minimum weighted cover of nonidentity elements |
| Typed functions | Every total size from zero through the number of arrows, every size vector, and every typed arrow function |
| Alexander operations | Finite abelian-group and automorphism checks, field-table checks, explicit operation expansion and coordinates |
| Latin Alexander inverse | Two inverse translations, the uniquely forced pointed addition, its group laws, automorphism equations, cyclic retraction decomposition, native residue matrices and exact reconstruction |

The exhaustive methods are not claimed to be efficient on large inputs. Their finite specification bounds, rather than a benchmark name, ensure termination. For example, homomorphism enumeration considers at most \(|B_i|^{|A|}\) functions, congruence enumeration considers the Bell number of source partitions, and realizer search enumerates up to \(|P|!\) total orders. Partial-cube checking uses a polynomial distance-and-convexity algorithm. No claim is made that every arbitrary proposed fibered native grammar is decidable, that these interfaces exhaust possible media, or that finite executable checks constitute a machine-checked proof of the general theorems.

The independent discrete suite is `work/test_discrete.py`. It can target the assembled verifier by setting `Q67_VERIFIER_PATH` to that file. It passes **47 tests** with `python3 -B -m unittest discover -s work -p test_discrete.py -v`. Tests include all sixteen controls, renamed input identifiers, altered operation signatures, corrupted table entries, a subdirect/full-product distinction, the complete field-product classification on \(\mathbb F_2\times\mathbb F_2\) and \(\mathbb F_2[\varepsilon]/(\varepsilon^2)\), the zero-ring empty product, the distinction between a ring reduct and extra operations, wrong minima, a square with an added diagonal, a nontransitive order, the standard three-dimensional poset example, nonregular minimum group actions, the loop Latin-cell mutation, all row-permutation counterlaws, invalid category compositions, forged category functions, missing and malformed native category generators, incorrect Alexander operations, a false automorphism, and corrupted field multiplication. The second audit adds strict Boolean rejection for claimed Alexander tables, paired scalar/field parameters, strict internal claim paths, singleton coordinate dimension, and table-only affine synthesis, including all 24 tetrahedral relabelings at all four origins, native cyclic arithmetic modulo 9, a coupled 27-state example with unequal cyclic periods, and the empty product. Every quoted finite value above is either directly proved or reproduced by these tests.

## Primary and pinned sources

- **D-S1.** Stanley Burris and H. P. Sankappanavar, *A Course in Universal Algebra*, author-hosted text, especially Chapter II §§5–8: <https://math.uwaterloo.ca/~snburris/htdocs/ualg.html>.
- **D-S2.** D. Ž. Djoković, “Distance-preserving subgraphs of hypercubes,” *Journal of Combinatorial Theory, Series B* 14 (1973), 263–267: <https://doi.org/10.1016/0095-8956(73)90010-5>. Publisher record and paper were checked: <https://www.sciencedirect.com/science/article/pii/0095895673900105>.
- **D-S3.** Ben Dushnik and E. W. Miller, “Partially Ordered Sets,” *American Journal of Mathematics* 63 (1941), 600–610: <https://doi.org/10.2307/2371374>. Original-paper scan: <https://fa.ewi.tudelft.nl/~hart/set_theory/material/dushnik_miller-partially_ordered_sets.pdf>.
- **D-S4.** Commit-pinned Q55 loop data: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/inputs/loop5.json>, blob `3929af341dc6e23991bb39b1838d1c3200f2d17d`.
- **D-S5.** Commit-pinned independent split-retraction data: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/transfer_artifacts/independent_definition.json>, blob `07d86a3cb9228847e39e98fffe4da5998b7054a0`.
- **D-S6.** Sam Nelson, “Classification of Finite Alexander Quandles,” original research preprint and journal version: <https://arxiv.org/abs/math/0202281>, <https://topology.nipissingu.ca/tp/reprints/v27/tp27120.pdf>.
- **D-S7.** Commit-pinned tetrahedral table: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/inputs/transfer_06.json>, blob `e640b07bd1307fabb234db72455c6437bdf4ddd4`. Its conjugacy-class definition is fixed at <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/transfer_selection_06.md>.
- **D-S8.** Commit-pinned Q56 native-interface and Q01 classification review: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md>.

# Convex, affine, incidence and entropy proofs

These results use three distinct semantic sorts: points of a convex set, probability distributions on a finite set, and predicate signatures of points. Equality in one sort is never silently substituted for equality in another.

## P1. Affine mixtures: exact existence, dimension and the free simplex

Let V=(v_1,...,v_m) be a nonempty finite list in a real affine space. Put P=conv(V), let Δ_(m−1) be the probability simplex, and define μ(p)=Σ_i p_i v_i. Native operations are barycentric combinations with real nonnegative coefficients summing to one.

**Theorem P1.** The map μ is onto P and preserves every barycentric operation. It is injective exactly when the v_i are affinely independent. The least affine dimension for an affine injection of P into a convex domain is

\[
r=\operatorname{rank}\begin{bmatrix}1&v_1\\ \vdots&\vdots\\1&v_m\end{bmatrix}-1.
\]

If the semantic state is the entire distribution p, rather than its mean μ(p), the least dimension is m−1.

**Proof.** Surjectivity is the definition of convex hull. Expanding both sides of
μ(Σ_j λ_j p^j)=Σ_j λ_j μ(p^j)
proves preservation, including flattening of iterated mixtures. The difference of two distributions with the same mean lies in the kernel of the matrix whose columns are (1,v_i). Thus affine independence implies injectivity. Conversely a nonzero kernel vector a has Σa_i=0 and both positive and negative coefficients. With t=Σa_i^+>0, the two distinct distributions a^+/t and a^−/t have equal means. The augmented-matrix rank is one plus the dimension of the span of v_i−v_1. Affine injections preserve that span dimension; coordinates on it attain the lower bound. For the simplex, the m unit vectors are affinely independent, giving dimension m−1. ∎

More generally, an affine injection F:aff(K)→W maps K onto a convex domain if and only if K is convex. One implication follows by preservation of convex combinations. For the other, take a,b∈K and 0≤t≤1. Convexity of F(K) and injectivity imply (1−t)a+tb∈K.

The simplex has a precise universal property: for any convex set C and marked points c_1,...,c_m, there is exactly one affine map Δ_(m−1)→C sending e_i to c_i. It is p↦Σp_i c_i; uniqueness follows from p=Σp_i e_i. This does **not** give an exact encoding of only the original m discrete states: it adds probability mixtures. It is not a proof that a permutohedron or an incidence hull is initial in an unspecified category.

The verifier exhibits the dependence (1/2,0,1/2) and (0,1,0) for V=(0,1,2), and proves by rational rank that the full binary-triple probability simplex has affine dimension 7.

## P2. Marked exposed faces, Horn closure and multivalued totality

Let b∈{0,1}^{n×m}, n≥1. Write V_i={j:b_ij=1}. An exposed-face incidence realization consists of marked points p_i in a polytope P=conv{p_i} and marked exposed faces F_j, allowing F_j=P or F_j=∅, such that p_i∈F_j exactly when b_ij=1. Point labels may coincide; this is an incidence theorem, not a theorem of faithful encoding of distinct labels.

Choose affine slacks h_j≥0 on P with F_j={h_j=0}. For p∈P let s(p)={j:h_j(p)=0}.

**Theorem P2.** For every such realization,

\[
\{s(p):p\in P\}
=\left\{\bigcap_{i\in I}V_i:\varnothing\ne I\subseteq[n]\right\}.
\]

This is precisely the family of valuations satisfying every implication A⇒j and denial A⇒⊥ valid on the original rows. Thus no new signatures are introduced exactly when the row-signature family is closed under nonempty intersections.

**Proof.** For p=Σ_i λ_i p_i, each h_j(p)=Σ_i λ_i h_j(p_i) is a sum of nonnegative terms. It vanishes exactly when h_j(p_i)=0 for every i with λ_i>0. This gives the intersection formula. Every nonempty intersection is attained by the equally weighted mean of its selected points.

Intersections preserve positive implications and denials. Conversely, suppose t satisfies every valid implication and denial. Let I_t={i:t⊆V_i}. If I_t is empty, the valid denial t⇒⊥ excludes t. Otherwise, if j lies in ∩_(i∈I_t)V_i but not t, the valid implication t⇒j excludes t. Therefore t equals that intersection. ∎

There is an explicit right inverse for the signature reading: choose ρ(t) to be the mean of all labelled p_i with t⊆V_i. The preceding proof gives sρ=id. Unless P is a point, s is not injective: P has infinitely many points and finitely many signatures. Exact signature coverage is not exact point coverage.

For multivalued data x∈∏_j A_j, use predicates (j,a) meaning x_j=a. This turns any finite multivalued relation into the same incidence problem; the theorem requires no Boolean-specific change. A signature from a mixture records values on which all positively weighted assignments agree. In particular, two distinct total assignments disagree in at least one coordinate, and their intersection assigns no value in that coordinate. Therefore a convex exposed-face signature domain cannot have exactly a multivalued relation with two or more distinct **total** assignments as its full signature set. It realizes the partial assignments obtained by common agreement. Alternatively, the full probability simplex on those assignments realizes distributions exactly; that is a different semantic sort.

The two rows (1,0),(0,1) give the minimal witness: their midpoint has signature (0,0), violating total one-of-two choice. This is not a failure of conjunction or implication.

## P3. Exact exposed-face dimension and its scope

Define

\[
\mathcal S(b)=\{S\in\mathbb R^{n\times m}:S_{ij}=0\text{ when }b_{ij}=1,
\quad S_{ij}>0\text{ when }b_{ij}=0\}.
\]

**Theorem P3.**

\[
d_{\rm face}(b)=\min_{S\in\mathcal S(b)}
 \bigl(\operatorname{rank}[{\bf1}\ S]-1\bigr).
\]

**Proof.** Given a d-dimensional realization, evaluate the affine slacks at the marked points. Since every slack is affine, [1 S]=[1 P_coords]A for some A, so its rank is at most d+1. Conversely use the rows of any S∈S(b) as points, their convex hull as P, and coordinate-zero sets as faces. All coordinates are nonnegative on P and the marked incidences are correct. The affine dimension is the displayed augmented rank minus one. Its possible values form a nonempty finite subset of {0,...,min(n−1,m)}, so the minimum is attained. ∎

This is also a decision procedure in principle: d_face≤d is an existential formula over real numbers, with prescribed zeros, strict positivity and vanishing (d+2)-minors of [1 S]. Real quantifier elimination decides it and yields real-algebraic coordinates when satisfiable. Rational coordinates must not be assumed for every feasible incidence problem.

The program checks rational upper-bound matrices and these independent lower bounds:

1. Different row signatures force dimension at least 1.
2. At least three distinct nonempty proper marked faces force dimension at least 2: a segment has exactly two nonempty proper exposed faces.
3. A k×k positive diagonal slack submatrix forces rank at least k and dimension at least k−1.

When the bounds agree it reports a minimum; otherwise it reports bounds and **null**, not an invented minimum. The full real quantifier-elimination algorithm is a theoretical decidability result, not an implemented feature.

For b_ij=1 exactly when i≠j, every admissible S is a positive diagonal matrix and d_face=n−1. For b_ij=1 exactly when i=j, n≥3, take p_i=(i,i²) and h_j(p_i)=(i−j)². This gives rank at most 3 and dimension at most 2; the marked singleton faces give the matching lower bound. At n=4 the two tables therefore force dimensions 3 and 2.

If distinct semantic labels must have distinct points, extra inequalities are necessary. For example, two all-true rows have d_face=0 under the stated incidence convention but require dimension at least 1 for an injective point assignment. No claim of exact decoding is inferred from the incidence rank formula alone.

## P4. A native polytope criterion for submodularity

Let E=[n]. Let P⊂R^n be a nonempty compact convex polytope satisfying x(E)=c for every x∈P, and define f_P(A)=max_(x∈P)x(A). Here x(A)=Σ_(i∈A)x_i.

Call its geometry **prefix-compatible** when, for every permutation π of E, one point of P simultaneously maximizes x(A_k) for all prefixes A_k={π(1),...,π(k)}. This is a uniform geometric condition on support faces, independent of a source table.

**Theorem P4.** A normalized function f:2^E→R is submodular if and only if it is f_P for a prefix-compatible polytope P as above. In that case P is uniquely

\[
B(f)=\{x:x(E)=f(E),\ x(A)\le f(A)\text{ for all }A\subseteq E\}
     =\operatorname{conv}\{g_\pi:\pi\in S_n\},
\]
where
\[
(g_\pi)_{\pi(k)}=f(A_k)-f(A_{k-1}).
\]

Monotonicity of f is equivalent to B(f)⊂R^n_+. Its exact affine dimension is the rank of the differences of the finitely many g_π.

**Proof, necessity.** Given A,B, choose π listing A∩B first, then A\B, then B\A, then the rest. At a point x maximizing those prefixes,

\[
f_P(A\cup B)-f_P(A)+f_P(A\cap B)
=x(B)\le f_P(B),
\]

which is submodularity. Normalization is f_P(∅)=0.

**Sufficiency.** Submodularity implies diminishing returns: if U⊆V and i∉V, then
f(U∪{i})−f(U)≥f(V∪{i})−f(V),
by applying submodularity to U∪{i} and V. Fix π and a set S. Sum this inequality at each position π(k)∈S, using U=S∩A_(k−1), V=A_(k−1). It gives g_π(S)≤f(S). Also g_π(E)=f(E), so g_π∈B(f). If A is a prefix, its sum telescopes to f(A), proving support recovery and prefix compatibility.

It remains to prove that these points exhaust B(f) by convex hull. Given any weight vector w, reorder coordinates so w_π(1)≥...≥w_π(n). On B(f),

\[
w\cdot x=w_{\pi(n)}f(E)+
\sum_{k=1}^{n-1}(w_{\pi(k)}-w_{\pi(k+1)})x(A_k)
\le w\cdot g_\pi.
\]

Thus B(f) and the greedy convex hull have the same support maximum in every direction. If a point of B(f) were outside that compact hull, a separating affine hyperplane would contradict this. Conversely every greedy point lies in B(f). The same weight calculation proves uniqueness for any prefix-compatible P having support values f. Monotonicity makes every greedy increment nonnegative. Conversely, if B(f) is nonnegative, for A⊆B and an optimizer x for A, f(A)=x(A)≤x(B)≤f(B). The dimension statement is elementary affine rank. ∎

This gives a canonical polytope in labelled R^E and is equivariant under permutations of E. It is not a universal least-dimensional object among arbitrary geometric encodings. Native Minkowski sum and nonnegative scaling correspond to addition and scaling of support functions. They do **not** correspond to mixing probability distributions and then applying entropy.

For three independent fair bits the base polytope is the point (1,1,1); for three copies of one fair bit it is conv{e_1,e_2,e_3}; for XOR it is conv{(1,1,0),(1,0,1),(0,1,1)}. The corresponding affine dimensions are 0,2,2. All support equations and dimensions are checked exactly.

### P4a. An intrinsic edge criterion and inverse extraction from a polytope

The previous theorem can be tested directly from a supplied polytope, without supplying its set function. It also admits an intrinsic local geometric condition.

**Theorem P4a.** Let P be a nonempty finite-dimensional polytope in R^n with constant total coordinate sum. The following are equivalent:

1. Every edge of P is parallel to e_i−e_j for some distinct coordinates i,j.
2. P is prefix-compatible in the sense of P4.
3. With f(A)=max_(x∈P)x(A), the function f is submodular and P=B(f).

For a point, the edge condition is vacuous. For n=0, the only nonempty polytope is the point, and all three conditions hold. These are the generalized permutahedra; [P-REF3] supplies the surrounding terminology. The proof below establishes the equivalence used here.

**Proof that 1 implies 2.** Fix a strict coordinate ordering π and its open cone
C_π={w:w_π(1)>...>w_π(n)}. For w∈C_π, no permitted edge direction is orthogonal to w. Therefore the maximizing face of w on P is a single vertex: otherwise that positive-dimensional polytope face has an edge, which is also an edge of P, orthogonal to w. A positive-dimensional polytope has an edge by taking a maximal descending chain of its nonempty faces until dimension one; the face-of-a-face property follows by perturbing the exposing linear functional by a sufficiently small positive multiple of the second exposing functional.

The uniquely maximizing vertex is constant throughout C_π. Indeed, a strict gap between its value and those of the finitely many other vertices persists in a neighborhood of w. Thus the maximizing-vertex map is locally constant on the connected cone C_π, and hence constant. Every prefix indicator 1_(A_k) is a limit of weights in C_π. Taking that limit in all the maximizing inequalities proves that the same vertex maximizes every prefix sum. This is prefix compatibility.

The equivalence of 2 and 3 is P4, including its uniqueness proof.

**Proof that 2 implies 1.** For a strictly ordered w∈C_π, summation by parts as in P4 bounds its value by the positive weighted sum of the prefix support values. A prefix-compatible point attains the bound. Every maximizer must attain every proper-prefix support value, because all the corresponding coefficients are strictly positive; its total sum is already fixed. Differences of successive prefix sums then determine every coordinate. Hence a strictly ordered w has a unique maximizing point.

Now let [u,v] be an edge and put H={w:w·(v−u)=0}. The weights exposing exactly this edge form a nonempty relatively open subset O of H: equality holds on u,v and strict inequalities hold at every other vertex of P. Existence of an exposing weight is part of the definition of a polytope face, and the finitely many strict inequalities show relative openness. Every w∈O has multiple maximizers, so by the previous paragraph at least two of its coordinates are equal. Consequently O is covered by the finite union of hyperplanes {w_i=w_j}.

A nonempty relatively open subset of a real vector space cannot be covered by finitely many proper linear hyperplanes. For example, the product of their nonzero defining linear forms would be a nonzero polynomial vanishing on an open set; induction on the number of variables, using the elementary one-variable root bound, rules this out. Therefore H equals one of the hyperplanes {w_i=w_j}. Their normal vectors are proportional, so v−u is parallel to e_i−e_j. ∎

**Complete rational extraction.** Suppose P=conv(V) for a nonempty finite rational point list V. It is unnecessary to assume the input points are all vertices or distinct. Compute every f(A) by a finite maximum over V. For each permutation, intersect the sets of input indices maximizing its prefix sums. That intersection is nonempty exactly when the intersection of the corresponding faces of P is nonempty. One direction is immediate; for the other, any convex combination attaining each prefix maximum can use only input points that attain every such maximum. Thus all prefix tests are exact, and failure returns the specific permutation and the empty intersection of explicitly listed maximizing sets. Success reconstructs the unique f and B(f)=P. Its minimum faithful affine dimension as a convex-state domain is affdim(V), by P1.

The verifier independently enumerates the edges. For each line through two distinct input points u,v, gather every input point on that line. A linear functional w exposes precisely this segment if and only if

\[
w\cdot(v-u)=0,\qquad w\cdot(p-u)\le-1
\quad\text{for every input point }p\text{ off the line}.
\]

Strict inequalities can be scaled to margin 1 because there are finitely many off-line points. The segment's endpoints are the extreme input points on the line. Rational Fourier–Motzkin elimination in P7 returns either a supporting normal or a Farkas certificate proving that no such normal exists. Every edge is found because its endpoints are vertices of P, and every vertex belongs to the supplied finite point list. The algorithm therefore enumerates all edges, including the entire segment when P has dimension one, and excludes diagonals and lines through interior points. It checks each resulting direction against e_i−e_j and compares that answer with the independent prefix test. The implementation caps this exhaustive mode at six coordinates and twelve distinct input points; the finite procedure and theorem do not depend on those resource caps.

**Why support inequalities alone are insufficient.** Let

\[
P=\operatorname{conv}\{(0,0,4),(1,1,2)\}.
\]

Its support values in mask order 0,...,7 are (0,1,1,2,4,4,4,4), a submodular function. Nevertheless P is not that function's base polytope: the latter also has greedy vertices (0,1,3) and (1,0,3). For the coordinate order (1,3,2), maximizing coordinate 1 requires the second endpoint, whereas maximizing coordinates {1,3} requires the first. No point maximizes both. Its only edge has direction (1,1,−2), which fails the root-direction criterion. Thus a checker must distinguish submodularity of recovered support values from equality of the supplied hull with the canonical base. The `submodular_polytope` interface makes and verifies that distinction.

## P5. Nonnegative Venn geometry has an exact linear obstruction

Index nonempty subsets of {1,2,3} by masks 1,...,7. A nonnegative measure on the seven Venn regions has masses a_T≥0. Reading H(S) as measure of a union means

\[
H(S)=\sum_{T:T\cap S\ne\varnothing}a_T.
\]

Let M_ST be the incidence coefficient in that equation.

**Theorem P5.** Such a measured-set realization exists exactly when M^−1 H is componentwise nonnegative. If it exists, its region masses are unique.

**Proof.** The union equations are necessary. To see invertibility, write T_total=H(123), and recover every intersection measure using inclusion-exclusion from union measures; then recover each exact Venn region by another inclusion-exclusion on intersections. Hence the seven masses are uniquely determined. Equivalently, the verifier performs exact Gaussian inversion of M and checks M M^−1=I through its defining equations. If the recovered masses are nonnegative, take seven disjoint intervals of those lengths and define each of the three measurable sets by the appropriate unions. This realizes every required union measure. ∎

For independent uniform X,Y∈{0,1} and Z=X⊕Y, the entropy vector in mask order is

\[
(1,1,2,1,2,2,2),
\]

and the region vector is

\[
(0,0,1,0,1,1,-1).
\]

The triple-intersection mass is −1. Thus no shapes with a nonnegative measure can realize all these entropies as union areas. The obstruction is not specific to circles. For X=Y=Z a fair bit, the region vector is (0,0,0,0,0,0,1).

The probability simplex Δ_7 has no such obstruction because its coordinates are the eight probabilities, not Venn atoms. Marginalization is a native affine map. Entropy H(p)=−Σp log_2p is a nonlinear observable. A bare entropy cone does not verify that independently supplied entropy coordinates came from a particular p. Source consistency still requires the entropy map to be part of the declared native interface, or an external calculation.

## P6. Complete three-variable Shannon-cone geometry, and its strict limits

Write the seven Venn coordinates instead as singleton atoms a_1,a_2,a_3, pair-only atoms b_12,b_13,b_23, and triple atom c. The elemental Shannon inequalities are precisely

\[
a_i\ge0,\qquad b_{ij}\ge0,\qquad b_{ij}+c\ge0.
\]

They respectively express H(i|jk)≥0, I(i;j|k)≥0, and I(i;j)≥0. These imply all monotonicity and submodularity inequalities for three variables: conditional entropies and conditional mutual informations reduce to these expressions or sums of them. Conversely all displayed inequalities are particular monotonicity/submodularity inequalities.

**Theorem P6.** The three-variable Shannon cone Γ_3 is generated by eight entropy vectors: three unique-bit vectors, three pair-copy vectors, one three-copy vector, and the XOR vector. It has dimension 7. It equals the closure of the set of entropy vectors of finite-valued triples, but not that set itself and not the exact binary entropy range.

**Proof of the cone description.** If c≥0, the seven atom coordinates directly give a nonnegative combination of unique, pair-copy and three-copy generators. If c<0, put t=−c. The constraints b_ij+c≥0 imply b_ij≥t. Subtract t times the XOR atom vector (pair atoms all 1, triple atom −1). All remaining atom coordinates are nonnegative. This proves the asserted eight-generator description. The first seven generators form a basis after the invertible Venn transform, proving dimension 7.

**Proof of closure equality.** Every generator is realized by fair bits, and sums of entropy vectors are realized by taking independent triples and pairing corresponding variables. Entropy vectors satisfy Shannon inequalities: nonnegative conditional entropy follows from averaging nonnegative entropies; nonnegative conditional mutual information follows from nonnegative relative entropy. For completeness, log t≤t−1 implies
Σp log(q/p)≤Σ(q−p)=0
when p,q have the same support; zero terms and q=0 are handled by limits. Apply this to the joint distribution and the product of its marginals, conditionally on the third variable.

The closure is also closed under arbitrary nonnegative real scaling. To approximate t h, take m independent copies of a triple with entropy vector h, and an independent Bernoulli flag B with probability t/m of being active, where m>t. Each output variable reports B and reports its m original coordinates only when B=1. Every nonempty joint entropy equals h_2(t/m)+t h(S), which converges to t h(S). Combining independent constructions approximates every nonnegative combination of the eight generators. The reverse inclusion follows from closedness of the Shannon inequalities. ∎

This elementary proof is compatible with Zhang–Yeung's published closure distinction, but does not need to assume that distinction [P-REF1]. It uses unbounded finite alphabets when taking limits.

### P6a. An exact non-entropic vector on the XOR ray

Let u=(1,1,2,1,2,2,2) in mask order.

**Theorem P6a.** For real t≥0, t u is the entropy vector of a finite-valued triple if and only if t=log_2 m for an integer m≥1. It is the entropy vector of a binary triple exactly when t∈{0,1}. For rational t, finite-valued realizability is equivalent to t being a nonnegative integer.

**Proof.** The specified pair entropies make X,Y,Z pairwise independent. The specified triple entropy makes each variable a function of the other two. On any supported triple (x,y,z), write its joint probability in the three ways

\[
p(x,y,z)=p_X(x)p_Y(y)=p_X(x)p_Z(z)=p_Y(y)p_Z(z).
\]

All factors are positive, so the three marginal probabilities are equal. Every pair (x,y) of supported marginal values has positive joint probability. Fixing x and varying y proves that all p_Y(y) are equal; then varying x and using supported triples proves that every marginal is uniform on a set of the same size m. Thus t=log_2 m. Conversely choose independent uniform X,Y in Z/mZ and Z=X+Y. Each pair is independent, and each variable is determined by the other two, giving the required entropies. Binary alphabets force m≤2. Finally if t=a/b is reduced, a≥0,b≥1, and 2^(a/b)=m is integral, then 2^a=m^b; prime factorization forces b|a, hence b=1. ∎

Consequently (1/2)u satisfies all Shannon inequalities but is not entropic. Both 0 and u are binary-entropic, so their midpoint proves that the binary entropy range is nonconvex. By P1, no affine injection can make that exact range a convex native state domain. No finite test of ordinary Shannon inequalities repairs this failure.

For n≥4 there is a separate established obstruction: the closed entropic cone is nonpolyhedral [P-REF2]. Therefore it cannot be an affine image or coordinate projection of any finite-dimensional polyhedral cone, since linear images of polyhedral cones are polyhedral. This rules out finite linear extended formulations of the complete closed entropy cone. It does not rule out nonlinear readouts, and it does not turn into an undecidability claim.

## P7. Rational polyhedral specifications admit exact extraction or Farkas certificates

For rational A,b, consider Q={x∈R^d:Ax≤b}.

**Theorem P7.** Exactly one of the following exists:

- a rational x with Ax≤b;
- a rational λ≥0 with λ^T A=0 and λ^T b<0.

Fourier–Motzkin elimination computes one of them.

**Proof.** They cannot coexist, since λ^T Ax≤λ^T b would read 0<0. To eliminate the last variable, retain rows with zero last coefficient and combine every positive-coefficient row with every negative-coefficient row using positive multipliers that cancel the last coefficient. An assignment to the other coordinates extends to the last coordinate if and only if every induced lower bound is at most every induced upper bound. Those are exactly the combined inequalities. With no bound on one side, extension always exists.

Repeat until no variables remain. A negative constant inequality gives a nonnegative rational combination of original inequalities with zero left side; record the combinations during elimination. If none occurs, reconstruct variables in reverse order, choosing zero whenever allowed and otherwise a finite rational bound. This gives a rational solution. These arguments cover equality constraints represented by two opposite inequalities and zero-dimensional feasible sets. ∎

The verifier implements this elimination and independently checks the resulting point or multiplier equations. Its inconsistent interval example is x≤0 and −x≤−1, with multipliers (1,1) giving 0≤−1.

An empty inequality list denotes all of R^d and requires the input to state d explicitly; otherwise a zero-row matrix does not determine its number of columns. The executable returns the zero vector of that declared dimension, including the unique point of R^0. With nonempty rows, any separately declared dimension must equal the row width.

## P8. What the exact program proves

The executable checks actual rational matrices, finite probability distributions, marked incidences and set functions. It does not branch on subject names. For rational probabilities, it represents each entropy exactly as a rational linear combination of log_2(prime). A rational coefficient sum of these logarithms has the sign of an explicit rational product of prime powers after clearing denominators; unique factorization also decides equality. Thus the XOR, Copy and non-dyadic examples require no floating-point approximation.

The universal arguments P1–P7 are mathematical proofs. Their finite instances and certificates are executable checks. The program does not mechanically reprove real quantifier elimination, separation, or the cited nonpolyhedral entropy theorem. Unknown slack-rank minima are left as bounds rather than certified falsely.

## References for the convex section

- **[P-REF1]** Z. Zhang and R. W. Yeung, “A non-Shannon-type conditional inequality of information quantities,” IEEE Transactions on Information Theory 43(6), 1997, DOI [10.1109/18.641561](https://doi.org/10.1109/18.641561). The author-institution record explicitly distinguishes Γ_3^* from its closure.
- **[P-REF3]** A. Postnikov, “Permutohedra, associahedra, and beyond,” International Mathematics Research Notices 2009(6), 1026–1106, [author manuscript](https://arxiv.org/abs/math/0507163), DOI [10.1093/imrn/rnn153](https://doi.org/10.1093/imrn/rnn153). The exact edge/support equivalence used in this resolution is proved in P4a.
- **[P-REF2]** T. Chan and A. Grant, “Non-linear Information Inequalities,” Entropy 10(4), 2008, 765–775, DOI [10.3390/e10040765](https://doi.org/10.3390/e10040765). The paper proves nonpolyhedrality for n≥4 from Matúš's inequalities.
- **[P-REF3]** Q56, commit b228ca4, [complete incorporated resolution](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/responses/incorporated/bundle-a91129d/Q56-resolution.md), Theorems 10–13. P2–P3 retain its convention permitting coincident marked points and distinguish it from exact point decoding.

# Continuous realization and obstruction results

These results use smooth Hausdorff second-countable manifolds without boundary,
unless a boundary or a singular stratum is explicitly named. Flows are understood
on their maximal time domains. Forward invariance is asserted only while a
solution exists. The polynomial examples have complete forward flows in the
parameter regimes for which asymptotic conclusions are asserted.

Three tasks must be distinguished. A faithful state encoding retains each
original phase state. A foliation prescribes tangent directions and hence
unparameterized curves; its transverse labels need not retain position on a
fiber. A symmetry quotient identifies states in the same group orbit, so its
states denote equivalence classes rather than original phase states.

Background references for the standard differential topology are Will J. Merry,
[*Differential Geometry*, Lectures 6, 9, 13–15](https://www2.math.ethz.ch/will-merry/files/Merry%20-%20Differential%20Geometry%20(2021).pdf),
and John M. Lee,
[*Introduction to Smooth Manifolds*, second edition](https://sites.math.washington.edu/~lee/Books/ISM/).
The needed implications, including constructive Frobenius and quotient
arguments, are proved below. The benchmark identities are also executable.

## C1. Several first integrals and the regularity hypothesis

**Theorem C1.** Let \(X\) be a \(C^1\) vector field on an \(n\)-manifold \(M\),
with local flow \(\phi\), and let \(H=(H_1,\ldots,H_k):M\to\mathbb R^k\) be
\(C^1\). Then

\[
H(\phi_t(x))=H(x)\text{ for every defined }(t,x)
\quad\Longleftrightarrow\quad
dH_i(X)=0\text{ everywhere, for every }i.                     \tag{C1}
\]

If \(H\) is a submersion, its nonempty fibers are embedded \(C^1\) submanifolds
(smooth submanifolds when \(H\) is smooth), with

\[
\dim H^{-1}(a)=n-k,\qquad
T_xH^{-1}(H(x))=\ker dH_x.                                   \tag{C2}
\]

Consequently \(X\) is tangent to the fiber foliation exactly when every
\(\sum_jX^j\partial_jH_i\) vanishes. An interface whose native moves are curves
in one fiber absorbs conservation of all \(H_i\); it does not prescribe speed.

**Proof.** The chain rule gives

\[
\frac d{dt}H_i(\phi_t(x))
=dH_i|_{\phi_t(x)}(X_{\phi_t(x)}).
\]

Zero derivative gives constancy on the connected solution interval. Conversely,
differentiate constancy at \(t=0\). For the regular statement, the submersion
theorem supplies local coordinates \((u_1,\ldots,u_{n-k},h_1,\ldots,h_k)\) in
which \(H\), up to a target coordinate change, is the projection onto the last
\(k\) coordinates. This proves (C2) and the tangency statement. ∎

The all-level equivalence (C1) does not require regularity. Tangency tested only
on one level does require a regularity hypothesis to imply its invariance.
For \(H(q)=q^2\), \(X=\partial_q\), \(E=0\), one has \(dH(X)=2q=0\) on
\(H^{-1}(0)=\{0\}\), but the solution from zero is \(q(t)=t\), and \(H(q(1))=1\).
For a regular level, by contrast, the tangency condition restricts \(X\) to a
vector field on that submanifold; its integral curves solve the ambient ODE,
and uniqueness makes the ambient solution remain on the level.

For polynomial candidates the verifier computes every \(XH_i\) and the sum of
squared maximal Jacobian minors

\[
S_H=\sum_{\substack{J\subseteq\{1,\ldots,n\}\\|J|=k}}
\det\bigl((\partial_jH_i)_{1\le i\le k,\ j\in J}\bigr)^2.      \tag{C3}
\]

The exact regular locus is \(\{S_H>0\}\). The sum is \(1\) if \(k=0\), and \(0\)
if \(k>n\). A nonzero real polynomial takes a nonzero value somewhere: induct
on the number of variables, choose values where a nonzero coefficient is
nonzero, and avoid the finitely many roots in the last variable. Thus
\(S_H\not\equiv0\) certifies a nonempty regular locus. A nonzero constant \(S_H\)
certifies a global submersion. For other polynomials the verifier does not
infer global positivity: its global-submersion result is JSON null unless a
rational rank-drop point is supplied and verified. Dependent or zero candidate
integrals therefore cannot be certified as independent.

For example,

\[
X=(-y,x,0),\qquad H_1=x^2+y^2,\qquad H_2=z
\]

give \(XH_1=XH_2=0\) and \(S_H=4(x^2+y^2)\). Their independent-integral domain is
exactly \(x^2+y^2>0\), with one-dimensional joint fibers.

## C2. Local foliations: the exact Frobenius criterion

**Theorem C2.** Let \(D\subseteq TM\) be a smooth distribution of constant rank
\(0\le r\le n\). The following conditions are equivalent:

1. Every point has a neighborhood \(U\) and a smooth submersion
   \(H:U\to\mathbb R^{n-r}\) such that \(D|_U=\ker dH\).
2. For all local smooth sections \(Y,Z\) of \(D\), the bracket \([Y,Z]\) is a
   section of \(D\).

The local codimension is exactly \(n-r\).

**Proof.** If \(D=\ker dH\), then
\([Y,Z]H_i=Y(ZH_i)-Z(YH_i)=0\), proving necessity.

For sufficiency induct on \(r\). When \(r=0\), use a local coordinate chart as
\(H\). For \(r>0\), choose a local nonvanishing section \(X_1\) of \(D\) and a
local hypersurface \(S\) transverse to \(X_1\). The map
\((t,s)\mapsto\phi^{X_1}_t(s)\) has invertible differential at the initial point;
the inverse function theorem gives coordinates with \(X_1=\partial_t\).
Extend it to a frame of \(D\), then subtract its multiples from the other
frame fields to obtain \(Y_2,\ldots,Y_r\) with zero \(t\)-coordinate.
Involutivity gives

\[
\partial_tY_i=[\partial_t,Y_i]=\sum_{j=2}^r A_{ij}(t,s)Y_j.
\]

There is no \(\partial_t\) term because the bracket has zero \(t\)-coordinate.
Writing \(Y\) as a column, solve the matrix ODE

\[
\partial_tB=-BA,\qquad B(0,s)=I.
\]

Smooth dependence on \(s\) gives a smooth matrix; its determinant solves
\(\partial_t\det B=-\operatorname{tr}(A)\det B\), so it remains nonzero.
The frame \(Z=BY\) satisfies \(\partial_tZ=0\). Its restriction to \(S\) spans a
rank \(r-1\) involutive distribution: brackets belong to \(D\) and have zero
\(t\)-coordinate, hence belong to the span of \(Z\). Apply induction on \(S\).
Extend the resulting transverse functions independently of \(t\). There are
\((n-1)-(r-1)=n-r\) of them, their differentials are independent, and their
common kernel is precisely \(D\). For \(r=n\) the target is \(\mathbb R^0\). ∎

**Contact obstruction.** On \(\mathbb R^3\), set

\[
\alpha=dz-x\,dy,\qquad A=\partial_x,\qquad
B=\partial_y+x\partial_z.
\]

The first two coordinates of \(A,B\) form an identity matrix. Hence they have
rank two everywhere. They are annihilated by \(\alpha\), whose \(dz\) coefficient
is one, so \(D=\operatorname{span}(A,B)=\ker\alpha\). But

\[
[A,B]=\partial_z,\qquad \alpha([A,B])=1.                     \tag{C4}
\]

No neighborhood of any point admits a level-set foliation with tangent
distribution \(D\). The verifier recomputes the bracket, annihilator pairings,
and the constant rank minor. Replacing \(B\) by \(\partial_y\) and \(\alpha\) by
\(dz\) gives the contrasting integrable horizontal-plane control.
This obstructs the declared foliation interface; it does not obstruct a
different interface for displaying contact planes.

## C3. Global integrals and the leaf quotient

Let the leaves be the maximal connected integral manifolds furnished by C2.
Let \(B=M/{\sim}\), where \(x\sim y\) means membership in the same leaf, and
give \(B\) the quotient topology.

**Theorem C3.** The leaves are the exact fibers of a surjective smooth
submersion to a Hausdorff second-countable manifold of dimension \(n-r\) if and
only if \(B\) admits such a smooth manifold structure making the quotient
\(q:M\to B\) a submersion. This structure, when it exists, is unique. Every
smooth map constant on leaves factors uniquely and smoothly through \(q\).
If the exact leaf fibers must be labeled by a global submersion into
\(\mathbb R^{n-r}\), the additional exact condition is that \(B\) be diffeomorphic
to an open subset of that Euclidean space.

The manifold and submersion conditions are additional requirements;
Hausdorffness alone is not being asserted sufficient.

**Proof.** A submersion is locally a coordinate projection, so it is open and
has local smooth sections. A surjective submersion \(f:M\to B'\) with the leaf
fibers induces a bijection \(B\to B'\). It is a homeomorphism because \(f\) is
an open quotient map; transport the smooth structure. The converse is the
quotient map itself. If \(g:M\to N\) is constant on leaves, its only possible
factorization is \(\bar g([x])=g(x)\). For any local smooth section \(s\) of \(q\),
\(\bar g=g\circ s\); hence \(\bar g\) is smooth. Apply this fact to the identity
between two candidate smooth structures to obtain uniqueness.

Finally, a submersion \(H:M\to\mathbb R^{n-r}\) has open image. With the exact
leaf fibers, its induced map \(B\to H(M)\) is a bijective local diffeomorphism,
hence a diffeomorphism. Conversely compose \(q\) with such a diffeomorphism. ∎

If an \(H\)-fiber may comprise several leaves, the last condition changes:
\(H\) can identify distinct leaves. The theorem has specified exact fibers.

### C3a. An intrinsic test on the leaf relation

The preceding quotient formulation can be made into a condition on a subset
of the known product manifold \(M\times M\), without first postulating a
smooth structure on the quotient. Let

\[
\mathcal R_D=\{(x,y)\in M\times M:x,y\text{ belong to the same leaf of }D\}.
\]

**Theorem C3a.** Let \(D\) be a rank-\(r\) regular foliation on \(M^n\). Its
leaves are the exact fibers of a smooth submersion to a Hausdorff
second-countable \((n-r)\)-manifold if and only if:

1. \(\mathcal R_D\) is a closed embedded submanifold of \(M\times M\), of
   dimension \(n+r\);
2. the first projection \(p_1:\mathcal R_D\to M\) is a submersion;
3. at every \((x,y)\in\mathcal R_D\), its vertical tangent is the prescribed
   leaf direction:
   \[
   \{w\in T_yM:(0,w)\in T_{(x,y)}\mathcal R_D\}=D_y.
   \]

Symmetry of the relation then also makes \(p_2\) a submersion. The third
condition explicitly binds the quotient to the supplied distribution.
For an equivalence relation without a previously specified distribution,
the first two conditions are the closed-embedded form of Godement's
criterion; see Rui Loja Fernandes,
[*Differential Geometry*, Theorem 9.3](https://www.math.ist.utl.pt/~jpnunes/DG/notesDG_2021.pdf).
Here is a proof of the stated version.

**Necessity.** If \(q:M\to B^{n-r}\) is the required submersion, then
\(\mathcal R_D=(q\times q)^{-1}(\Delta_B)\). The diagonal is closed because
\(B\) is Hausdorff. In submersion coordinates the relation sets equal the
\(n-r\) transverse coordinates of the two arguments. Thus it is embedded,
has dimension \(2n-(n-r)=n+r\), and

\[
T_{(x,y)}\mathcal R_D
=\{(v,w):dq_xv=dq_yw\}.
\]

Both projections are submersive: given \(v\), lift \(dq_xv\) through the
surjective map \(dq_y\). The vertical tangent is \(\ker dq_y=D_y\).

**Sufficiency: local transversals without return identifications.**
Fix \(x\in M\), and take a small \((n-r)\)-dimensional submanifold \(S\)
through \(x\) transverse to \(D\). At a diagonal point, reflexivity and
condition 3 give the exact tangent formula

\[
T_{(x,x)}\mathcal R_D
=\{(v,v+w):v\in T_xM,\ w\in D_x\}.
\]

Indeed, the displayed subspace lies in the tangent space and has its full
dimension \(n+r\). Its intersection with \(T_xS\times T_xS\) is
\(\{(v,v):v\in T_xS\}\), and the two tangent spaces together span
\(T_xM\times T_xM\). The transverse intersection theorem therefore makes
\(\mathcal R_D\cap(S\times S)\), near \((x,x)\), an embedded submanifold of
dimension \(n-r\). It includes \(\Delta_S\), with the same tangent dimension.
The inclusion of \(\Delta_S\) into that intersection is a local
diffeomorphism. Shrinking \(S\) once more gives

\[
\mathcal R_D\cap(S\times S)=\Delta_S.                         \tag{C3a.1}
\]

Embeddedness matters here: the submanifold chart gives equality with the
intersection in an ambient neighborhood, so additional return branches
cannot accumulate at the diagonal.

**Sufficiency: the entire saturation.** Put
\(E=\mathcal R_D\cap(M\times S)=p_2^{-1}(S)\).
Since \(p_2\) is a submersion, \(E\) is an \(n\)-dimensional submanifold.
The differential of \(p_1|_E\) has zero kernel: a vector in its kernel is
\((0,w)\), where \(w\in D_s\cap T_sS=\{0\}\).
Thus \(p_1|_E\) is a local diffeomorphism at every point of \(E\).
It is also injective. If \((z,s)\) and \((z,s')\) lie in \(E\),
equivalence gives \(s\mathrel{\mathcal R_D}s'\), and (C3a.1) gives \(s=s'\).
Therefore

\[
p_1:E\xrightarrow{\;\cong\;}\mathcal R_D S
\]

is a diffeomorphism onto the open saturation \(\mathcal R_D S\).
Its inverse followed by \(p_2\) is a smooth submersion
\(r_S:\mathcal R_D S\to S\), with one representative for each leaf meeting
\(S\).

**Sufficiency: topology and smooth compatibility.** Let \(B=M/\mathcal R_D\)
have the quotient topology. Saturations of open subsets \(O\subseteq M\)
are open because they equal \(p_1(p_2^{-1}(O))\), and \(p_1\) is an open
submersion. Thus the quotient map is open. If \(x,y\) represent different
classes, closedness of \(\mathcal R_D\) supplies product neighborhoods
\(U\times V\) disjoint from it. The quotient images of \(U,V\) are disjoint
open neighborhoods, proving Hausdorffness. Images of a countable base for
\(M\) give a countable base for \(B\).

The restriction of the quotient map to \(S\) is a homeomorphism onto the
open set \(q(S)\): its inverse is induced by the continuous map \(r_S\).
For two such transversals \(S,T\), the chart transition is the restriction
of \(r_T\) to the open part of \(S\) meeting \(\mathcal R_D T\), hence is
smooth. These charts make \(B\) a smooth \((n-r)\)-manifold, and in them the
quotient map is \(r_S\), a submersion. Its fibers are precisely the original
leaves. Uniqueness and factorization follow from C3. \(\square\)

This is a structural existence criterion. Determining the full global leaf
relation from arbitrary smooth data is a separate problem; the theorem
does not assert a total algorithm for that task. For a particular native
grammar, its admitted raw domains and maps must also permit the quotient
construction. The relation criterion alone does not declare an arbitrary
membership test to be a native operation.

### C3b. Closed leaves and a Hausdorff quotient still do not suffice

For \(\sigma\in\{1,-1\}\), let

\[
M_\sigma=(\mathbb R\times(-1,1))/
           ((t,s)\sim(t+1,\sigma s)),
\qquad D=\operatorname{span}(\partial_t).
\]

The integer action is free and properly discontinuous: a compact interval
of \(t\)-coordinates meets only finitely many of its translates.
Intervals of \(t\)-length less than one give smooth quotient charts.
The vector field \(\partial_t\) is unchanged by the transition derivative,
so \(D\) is a globally defined rank-one regular foliation. Its leaves are
circles. The central leaf \(s=0\) has period one; a noncentral leaf has
period one for \(\sigma=1\) and period two for \(\sigma=-1\).
Each circle is compact and therefore closed in \(M_\sigma\).

For \(\sigma=1\), this is the open cylinder, and \(q([t,s])=s\) is a smooth
submersion onto \((-1,1)\) with the exact leaves as fibers.
For \(\sigma=-1\), it is the open Möbius band. Its exact leaf quotient is
homeomorphic to \([0,1)\), via \(q([t,s])=|s|\). This map is continuous,
open relative to \([0,1)\), and has exactly the leaf fibers, proving the
quotient-topology assertion. The quotient is Hausdorff, and the leaf
relation is closed as the inverse image of the diagonal under \(q\times q\).

Nevertheless there is no smooth quotient submersion, even if a
one-dimensional manifold with boundary is admitted as target.
Suppose a smooth map \(F\), defined near the central leaf and constant on
leaves, has a transverse coordinate expression \(f(s)=F([0,s])\) in a target
chart near \(F([0,0])\). The return after one circuit gives
\(f(s)=f(-s)\). Differentiating at zero yields \(f'(0)=-f'(0)\), hence
\(f'(0)=0\). Its derivative in the \(\partial_t\) direction is also zero.
Thus \(dF=0\) on the central leaf, excluding a positive-dimensional
submersion.

The failed hypothesis of C3a is visible directly. In a local transversal,
the relation is

\[
\{(a,b):b=a\}\ \cup\ \{(a,b):b=-a\}.
\]

The branch tangent vectors \((1,1)\) and \((1,-1)\) are linearly independent.
In local product coordinates \((t,a,u,b)\) on \(M_\sigma\times M_\sigma\),
the two relation branches have equations \(b=a\) and \(b=-a\).
Their tangent spaces at the central pair together span all four ambient
directions. Were the relation an embedded three-dimensional submanifold,
its tangent space would have to include both branch tangent spaces,
an impossibility. It is also not an embedded submanifold of a different
dimension, since every nearby noncentral relation point has local
dimension three.

The verifier checks the two possible return signs, the relation equations,
both branch substitutions, and the tangent determinant \(-2\) in the
Möbius case. The differentiated return identity has coefficient \(-2\),
forcing the transverse derivative to vanish. This is stronger than a
singular defining-equation test alone; a zero gradient by itself would not
prove that its zero set is not a submanifold.

**Irrational torus obstruction.** On

\[
\mathbb T^2=(\mathbb R/\mathbb Z)^2,\qquad
X=\partial_u+\alpha\partial_v,\qquad \alpha\notin\mathbb Q,
\]

the rank-one distribution is involutive because
\([fX,gX]=(fXg-gXf)X\). It has local integral submersions by C2, but every
continuous first integral is constant.

To prove this, first show that the subgroup
\(\{m\alpha\bmod1:m\in\mathbb Z\}\) is dense. Given \(\varepsilon>0\), apply the
pigeonhole principle to sufficiently many multiples in a partition of the
circle into intervals shorter than \(\varepsilon\). Subtraction, and sign
reversal if necessary, gives a group element with a representative
\(0<\beta<\varepsilon\); it is nonzero since \(\alpha\) is irrational.
The multiples \(0,\beta,\ldots,\lfloor1/\beta\rfloor\beta\) have every gap,
including the final gap to one, smaller than \(\varepsilon\). Thus the
subgroup is dense. For an orbit from \((u_0,v_0)\), the times
\(t=u-u_0+m\) give first coordinate exactly \(u\) and a dense set of second
coordinates. Every orbit is therefore dense in the torus. A continuous
invariant is constant on one orbit and hence on its closure, the whole torus.
Leaves are not closed, so points of the leaf quotient are not closed; that
quotient is not \(T_1\), hence not Hausdorff. ∎

The leaf relation itself is not closed: fix \(x\), choose \(y\) on another
leaf, and use density to choose orbit points \(y_j\to y\). Then
\((x,y_j)\in\mathcal R_D\), while \((x,y)\notin\mathcal R_D\).
This fails the first hypothesis of C3a.

The verifier takes \(\alpha=\sqrt d\), for a nonnegative integer \(d\), and uses
integer square-root arithmetic. If \(\sqrt d=a/b\) in lowest terms, the equation
\(a^2=db^2\) forces \(b=1\) by prime factorization. Thus being a nonsquare proves
irrationality. For the contrasting case \(d=k^2\), the smooth leaf quotient is
the circle via \((u,v)\mapsto v-ku\bmod1\), whose fibers are connected flow
circles. Composition with cosine gives a nonconstant real continuous invariant.
There is still no global real-valued submersion integral, because a real smooth
function on the compact torus has a maximum at which its differential vanishes.
Local integrability, a simple global foliation, and global real independent
integral coordinates are therefore distinct claims.

## C4. Proper free symmetry quotients and projectability

**Theorem C4.** If a Lie group \(G\), of dimension \(g\), acts smoothly, freely,
and properly on \(M\), the orbit quotient \(B=M/G\) has a unique Hausdorff
second-countable smooth structure making \(q:M\to B\) a surjective submersion.
Its dimension is \(n-g\), and

\[
\ker dq_x=T_x(G\cdot x).                                    \tag{C5}
\]

Every invariant smooth map \(f:M\to N\) has a unique smooth factorization

\[
f=\bar f\circ q.                                            \tag{C6}
\]

**Proof.** The orbit tangent map \(\mathfrak g\to T_xM\) is injective: if the
fundamental field of \(\xi\) vanishes at \(x\), ODE uniqueness makes
\(\exp(t\xi)x=x\). Freeness gives \(\exp(t\xi)=e\), whose derivative at zero is
\(\xi=0\).

Choose a local submanifold \(S\) complementary to the orbit tangent space at
\(x\). The map \(\Phi:G\times S\to M\), \((g,s)\mapsto gs\), has invertible
derivative at \((e,x)\). After shrinking it is injective and a local
diffeomorphism on \(U\times S_1\), where \(U\) is an identity neighborhood.
There is a smaller \(S_2\) such that

\[
gS_2\cap S_2\ne\varnothing\ \Longrightarrow\ g\in U.           \tag{C7}
\]

Otherwise choose \(s_j,s'_j\to x\) and \(g_j\notin U\) with \(g_js_j=s'_j\).
The pairs \((s'_j,s_j)\) and their limit form a compact set. Properness of
\((g,s)\mapsto(gs,s)\) gives a subsequence converging to \((g,x)\).
Then \(gx=x\), so \(g=e\in U\), a contradiction. By (C7) and local injectivity
of \(\Phi\), two points of \(S_2\) in the same orbit are identical and their
relating group element is \(e\). Therefore
\(G\times S_2\to GS_2\) is an injective local diffeomorphism, hence a
diffeomorphism onto an open set. These transverse submanifolds give quotient
charts with smooth transitions obtained from local inverses of \(\Phi\).
They make \(q\) a submersion with kernel (C5).

The map \(q\) is open because saturations of open sets are unions of translates.
The orbit relation is closed: it is the image of the proper action graph map,
and proper maps between locally compact Hausdorff manifolds are closed.
For distinct orbits choose product neighborhoods disjoint from this relation;
their images under \(q\) are disjoint open neighborhoods. Thus the quotient is
Hausdorff. Images of a countable base give a countable base. Local sections
prove (C6) and uniqueness of the smooth structure as in C3. ∎

This universality is for invariant maps. It does not make the quotient a
faithful encoding of \(M\). If \(x\ne y\) belong to one orbit, \(q(x)=q(y)\),
so no decoder can satisfy \(d\circ q=\operatorname{id}_M\). The source denoted
by reduced states is \(M/G\).

**Projectability criterion.** A smooth vector field \(X\) projects to a smooth
field \(\bar X\) on \(B\) if and only if

\[
dq_x(X_x)=dq_y(X_y)\quad\text{whenever }q(x)=q(y).             \tag{C8}
\]

Both sides are in the same tangent space \(T_{q(x)}B\). Necessity is immediate.
For sufficiency this defines \(\bar X\); local sections make it smooth.
Equivariance, \(X_{gx}=d(g)_xX_x\), implies (C8) because \(q\circ g=q\).
It is sufficient, not necessary.

For a counterexample let \(G=\mathbb R\) act on \(\mathbb R^2\) by
\(a\cdot(u,v)=(u,v+a)\), and put \(q(u,v)=u\) and
\(X=\partial_u+v\partial_v\). The action is free. Its graph map is a
homeomorphism onto the closed subset of pairs with equal \(u\)-coordinates,
which proves properness. The field projects to \(\partial_u\), but
\([\partial_v,X]=\partial_v\ne0\), so it is not equivariant. Explicitly the
translated field has vertical coefficient \(v\), whereas its value at
\((u,v+a)\) has coefficient \(v+a\). For any polynomial field in this model,
projectability is exactly \(\partial_vX^u=0\), and equivariance additionally
requires \(\partial_vX^v=0\); the verifier computes both derivatives.

This example also gives a complete positive relation certificate for C3a.
Its orbit relation in coordinates \((u,v,u',v')\) has equation \(u-u'=0\),
so it is closed. The map
\[
(u,v,w)\longmapsto(u,v,u,w)
\]
is a parametrization with inverse projection onto coordinates \(1,2,4\).
The embedding differential has a \(3\times3\) minor equal to one.
The two relation projections are \((u,v,w)\mapsto(u,v)\) and
\((u,v,w)\mapsto(u,w)\), each with a \(2\times2\) minor equal to one.
Their vertical tangent directions are precisely the translation directions.
The verifier checks the equation after substitution, both inverse
compositions on the relation, and all three minors.

For a projectable field, ODE uniqueness gives
\(q\circ\phi_t=\bar\phi_t\circ q\) where both sides are defined. Recovering a
phase state requires additional orbit information; this equation does not
provide it.

## C5. Conservative and damped quartic controls

Let

\[
H(q,p)=\frac12p^2+\frac14q^4-\frac12q^2,\qquad
X_\gamma=(p,q-q^3-\gamma p).
\]

The exact family identity is

\[
dH(X_\gamma)
=(q^3-q)p+p(q-q^3-\gamma p)=-\gamma p^2.                     \tag{C9}
\]

Thus all energy levels are invariant exactly when \(\gamma=0\).
For \(\gamma\ne0\), the derivative is nonzero at \((q,p)=(0,1)\).
Every constant-energy solution in this regime is an equilibrium: (C9) forces
\(p(t)=0\) at all times; then the ODE forces \(q(t)\) constant and \(q-q^3=0\).
The equilibria are precisely \((-1,0),(0,0),(1,0)\), with energies
\(-1/4,0,-1/4\). The gradient vanishes precisely there, since
\(dH=(q(q-1)(q+1),p)\). The level-set foliation is regular on their complement;
C1 nevertheless proves conservation at the critical levels when \(\gamma=0\).

**Theorem C5, sublevel criterion.** Let \(V:M\to\mathbb R\) be \(C^1\). Every
sublevel \(\{V\le a\}\) is forward invariant under \(X\) if and only if

\[
dV(X)\le0\quad\text{everywhere}.                             \tag{C10}
\]

**Proof.** The inequality makes \(V(\phi_t(x))\) nonincreasing, proving every
sublevel invariant. Conversely start at \(x\) in the sublevel with \(a=V(x)\).
Its invariance gives \(V(\phi_t(x))\le V(x)\) for small \(t\ge0\). The right
derivative at zero is therefore nonpositive. ∎

This is an equivalence for all sublevels. A boundary test at just one singular
level is insufficient, as C1 demonstrates. The native monotonicity interface
must apply the order \(x\succeq y\) defined by \(V(y)\le V(x)\) at every forward
step, or equivalently require invariance after restarting the flow at any
intermediate state. Merely staying below an initial value allows a later
increase and does not absorb monotonicity.

For the quartic, all energy sublevels are invariant exactly when \(\gamma\ge0\).
The identity

\[
H+\frac14=\frac12p^2+\frac14(q^2-1)^2                        \tag{C11}
\]

gives a lower bound and compact sublevels. With nonnegative damping, solutions
remain in one such compact set, so the smooth ODE extends for all forward
time. The energy derivative vanishes on the whole line \(p=0\), not just at
equilibria; no claim of strict decrease at every nonequilibrium point is made.

Conservation and the timed ODE are different packages. For \(\gamma=0\), the
curve \(t\mapsto\phi_{2t}(x)\) remains in the correct level but has derivative
\(2X_0\), rather than \(X_0\), at a nonequilibrium point. An interface of
arbitrary level traces therefore absorbs the energy equation, not the timed
ODE.

**Pane obstruction.** For \(\gamma>0\), no number of faithful synchronized
panes can make energy conservation true of the actual decoded flow. If a pane
requires \(E(t)\) constant and synchronization requires \(E(t)=H(q(t),p(t))\),
then (C9) forces \(p(t)=0\), contradicting any nonequilibrium trajectory.
Two useful panes can display the family of conservative level sets and the
actual dissipative trajectory, updating the displayed level by \(E=H(q,p)\).
The level value then changes. The graph equation is Tier A only if the admitted
construction derives \(E\) from \((q,p)\); independently stored values checked
afterward require an external consistency check. Pane count cannot repair a
law false of the decoded subject.

## C6. Hopf: symmetry reduction, phase, cycles, and non-Hamiltonian behavior

Let

\[
X_\mu=(\mu x-y-xR,\ x+\mu y-yR),\qquad R=x^2+y^2.
\]

The exact identities are

\[
\dot R=2R(\mu-R),\qquad
x\dot y-y\dot x=R,\qquad
\operatorname{div}X_\mu=2\mu-4R.                            \tag{C12}
\]

The second proves equilibrium completeness: at an equilibrium its left-hand
side is zero, forcing \(R=0\), hence \(x=y=0\). The origin is indeed an
equilibrium. This proof never divides by \(R\).

Let \(J(x,y)=(-y,x)\). Since \(X_\mu=(\mu-R)(x,y)+J(x,y)\), rotations preserve
\(R\) and commute with \(J\), proving \(SO(2)\)-equivariance. The verifier also
checks \([J,X_\mu]=0\). The action is proper and free on the punctured plane;
its quotient is \((0,\infty)\) with coordinate \(R\), and its reduced field is
\(\dot R=2R(\mu-R)\). Here \(R\) is invariant under the group action. It is not
a first integral of the flow, except on \(R=0\) and, when allowed, \(R=\mu\).

The precise global phase identification is

\[
\mathbb R^2\setminus\{0\}\cong(0,\infty)\times S^1,\qquad
(x,y)\longmapsto\left(R,\frac{(x,y)}{\sqrt R}\right),         \tag{C13}
\]

with inverse \((R,(c,s))\mapsto\sqrt R(c,s)\). The angular field is unit rotation
on \(S^1\), expressed as \(\dot\theta=1\) in local angular charts. There is no
global real angle: a continuous \(\Theta:S^1\to\mathbb R\) with
\(e^{i\Theta(z)}=z\) would make \(\Theta(e^{it})-t\) a continuous
\(2\pi\mathbb Z\)-valued function on \([0,2\pi]\), hence constant. Its endpoint
values contradict \(e^{i0}=e^{i2\pi}\). The origin is a separate fixed-point
stratum. The full orbit quotient is \([0,\infty)\), a manifold with boundary
in its ordinary topology, but \(dR=0\) at the origin. The free-action
submersion theorem does not apply at that point.

**Dynamics.** For \(\mu>0\), the circle \(R=\mu\) has period \(2\pi\).
For \(R_0>0\), the scalar solution is

\[
R(t)=\frac{\mu}{1+(\mu/R_0-1)e^{-2\mu t}}.                   \tag{C14}
\]

Its denominator is positive for \(t\ge0\), and \(R(t)\to\mu\). The sign in
(C12) makes \(R(t)\) move monotonically toward \(\mu\). The cycle is therefore
orbitally asymptotically stable and attracts every nonzero initial state.
Stability follows because a sufficiently thin radial annulus is forward
invariant. The origin is unstable: any \(0<R_0<\mu\) eventually leaves a
sufficiently small neighborhood of zero.

For \(\mu<0\), \(\dot R\le2\mu R\) gives exponential attraction to the origin.
For \(\mu=0\),

\[
R(t)=\frac{R_0}{1+2R_0t}
\]

gives algebraic attraction. In both cases the origin is asymptotically stable
and there is no nonzero periodic orbit because \(R\) strictly decreases on
each nonzero trajectory. For \(\mu>0\), monotonicity off \(R=\mu\) proves there
is no other nonzero periodic orbit. In every regime
\(R(t)\le\max(R_0,\max(\mu,0))\) for forward time, so boundedness gives forward
completeness.

A Lyapunov polynomial is

\[
V=(R-\mu)^2,\qquad \dot V=-4R(R-\mu)^2\le0.                  \tag{C15}
\]

Its nonpositivity has the exact sum-of-squares certificate

\[
-\dot V=4\bigl(x(R-\mu)\bigr)^2+4\bigl(y(R-\mu)\bigr)^2.
\]

The verifier expands and checks this identity, including zero and negative
\(\mu\).

**A positive timed-flow construction under an explicit native protocol.**
Admit exact real arithmetic, the exponential, positive square roots, and the
one-parameter unit rotations \(\operatorname{Rot}_t\), with their usual
addition and derivative laws. Given the phase vector \(z=(x,y)\), compute its
squared norm \(s=\|z\|^2\) as a derived value. For \(s>0\) and \(t\ge0\), define

\[
\mathcal R_\mu(t,s)=
\begin{cases}
\displaystyle\frac{\mu s}{s+(\mu-s)e^{-2\mu t}},&\mu\ne0,\\[6pt]
\displaystyle\frac{s}{1+2st},&\mu=0,
\end{cases}
\qquad
\Phi_t(z)=
\sqrt{\frac{\mathcal R_\mu(t,s)}s}\operatorname{Rot}_t z,
\qquad \Phi_t(0)=0.                                         \tag{C16}
\]

Every operation is specified; there is no ODE-solving oracle. The decoder is
the identity on the planar phase state, and phase information remains in \(z\).

The formulas are defined for all forward times. For \(\mu>0\), write
\(E=e^{-2\mu t}\in(0,1]\). The denominator is \(s(1-E)+\mu E>0\).
For \(\mu<0\), \(E\ge1\), and the same denominator is strictly negative;
the numerator \(\mu s\) is also negative. Thus the radial value and the square
root argument are positive. For \(\mu=0\), \(1+2st>0\).

Differentiate the formula. With \(N=\mu s\) and
\(D=s+(\mu-s)E\), one has \(E'=-2\mu E\), \(D'=-2\mu(\mu-s)E\), and

\[
-ND'=2N(\mu D-N).
\]

After division by \(D^2\) this is
\(\partial_t\mathcal R_\mu=2\mathcal R_\mu(\mu-\mathcal R_\mu)\).
The \(\mu=0\) formula gives
\(\partial_t\mathcal R_0=-2\mathcal R_0^2\) directly. Both formulas satisfy
\(\mathcal R_\mu(0,s)=s\).

Let \(a(t)=\sqrt{\mathcal R_\mu(t,s)/s}\). Then
\(a'/a=\mu-\mathcal R_\mu\), and the derivative of a unit rotation is \(J\)
times that rotation. Consequently

\[
\partial_t\Phi_t(z)
=(\mu-\|\Phi_t(z)\|^2)\Phi_t(z)+J\Phi_t(z)
=X_\mu(\Phi_t(z)),
\qquad \Phi_0(z)=z.
\]

At \(z=0\) the defined constant trajectory also solves the ODE. The formula
is smooth there: for \(\mu\ne0\), the square of its scalar multiplier is
\(\mu/[s+(\mu-s)E]\), which extends smoothly and positively to \(s=0\) with
value \(E^{-1}\); for \(\mu=0\) it is \(1/(1+2st)\). Composition with
\(s=x^2+y^2\) and the positive square root gives a smooth Cartesian map.

The semigroup law can be checked directly as well as by ODE uniqueness.
Let \(F=e^{-2\mu u}\), so the exponential at \(t+u\) is \(EF\). Applying the
radial formula twice gives

\[
\mathcal R_\mu(u,\mathcal R_\mu(t,s))
=\frac{\mu N}{N+(\mu D-N)F}.
\]

But

\[
N+(\mu D-N)F
=\mu\bigl[s+(\mu-s)EF\bigr],
\]

so this equals \(\mathcal R_\mu(t+u,s)\).
For \(\mu=0\), composition gives
\(s/(1+2st+2su)=\mathcal R_0(t+u,s)\).
The radial multipliers telescope and
\(\operatorname{Rot}_u\operatorname{Rot}_t=\operatorname{Rot}_{u+t}\);
hence \(\Phi_u\Phi_t=\Phi_{t+u}\), including the separately defined origin.

The verifier treats \(s,\mu,E,F\) as formal variables, expands the
denominator-cleared ODE and semigroup equations, and checks that their
residuals are zero polynomials. It separately checks the zero-parameter
equations. Denominator signs and the exponential/rotation laws are the
explicit mathematical hypotheses just proved or declared as native.
This supplies timed-flow absorption for this admitted protocol. It makes no
timing claim for the weaker interface of arbitrary level-set traces and no
closed-form timed-flow claim for the damped quartic.

**Standard-area Hamiltonian obstruction.** A \(C^2\) Hamiltonian field for
\(dx\wedge dy\) has the form \((\partial_yK,-\partial_xK)\), hence divergence
zero by equality of mixed partial derivatives. The divergence in (C12) is
not identically zero for any \(\mu\), and cannot vanish on any nonempty open
set. Thus the Hopf field is not Hamiltonian for standard area on any nonempty
open phase domain. This statement is not extended to arbitrary altered area
forms or enlarged systems.

**No integral submersion around the entire attracting cycle.** Fix \(\mu>0\).
Suppose \(F\) is continuous on a neighborhood \(U\) of the entire periodic
circle and constant along solution segments in \(U\). It is constant on the
circle because that circle is a single orbit. By compactness there is an
annulus \(\mu-\varepsilon<R<\mu+\varepsilon\) in \(U\), with
\(0<\varepsilon<\mu\). The annulus is forward invariant. For any initial point,
at times \(t_j=2\pi j\) its phase is unchanged and its radius tends to the
circle by (C14). Consequently

\[
F(x)=F(\phi_{t_j}(x))
\longrightarrow F(\text{point on the circle}),
\]

the same value for all initial points. Thus \(F\) is constant on the annulus.
A \(C^1\) such map to \(\mathbb R^k\) cannot be a submersion for \(k>0\).

This does not contradict a flowbox at an individual cycle point.
On the punctured plane \(X_\mu\ne0\) by the angular identity, so its rank-one
distribution is locally integrable. The obstruction is to one integral map
on a neighborhood of the whole closed orbit.

There is also a direct C3a obstruction. Choose a phase state \(z\) with
\(\|z\|^2\ne\mu\) in a forward-invariant annulus around the cycle. Then
\((z,\Phi_{2\pi j}(z))\) belongs to the flow-leaf relation for every integer
\(j\ge0\), and converges to \((z,p)\), where \(p\) lies on the periodic
circle at the same phase. Uniqueness, or formula (C14), shows that a
noncycle trajectory never reaches the periodic circle in finite time.
Hence \(z,p\) belong to different leaves and the relation is not closed.
For the executable witness \(\|z\|^2=2\mu\), the numerator of
\(\mathcal R_\mu(t,2\mu)-\mu\) is \(\mu^2e^{-2\mu t}>0\).
An annulus with the narrower outer radius uses the same formula with
initial squared radius between \(\mu\) and its outer boundary.

## C7. Faithful smooth dimensions versus quotient dimensions

**Theorem C7.** A smooth embedding of an \(n\)-manifold into \(\mathbb R^d\)
requires \(d\ge n\). The same bound holds for a smooth encoding with a smooth
local decoder defined near its image and satisfying \(d\circ e=\operatorname{id}\).
If the manifold is nonempty, compact, has no boundary, and \(n>0\), then
\(d\ge n+1\).

**Proof.** An embedding has injective differential. In the decoder formulation,
the chain rule also makes \(de_x\) injective. Either way rank-nullity gives
\(d\ge n\). If \(d=n\), the inverse function theorem makes the image open,
while compactness makes it compact and closed. A nonempty open-and-closed
subset of connected \(\mathbb R^n\) is the whole space, which is not compact
for \(n>0\). ∎

The following bounds are attained:

| Source denotation | Minimum Euclidean embedding dimension | Witness |
| --- | ---: | --- |
| Full quartic phase plane | 2 | Identity coordinates \((q,p)\) |
| Full Hopf phase plane or punctured plane | 2 | Identity coordinates \((x,y)\) |
| A regular periodic circle | 2 | Its planar embedding; compactness excludes 1 |
| Positive Hopf symmetry quotient | 1 | \(R\in(0,\infty)\) |
| Full Hopf orbit quotient, allowing boundary | 1 | \(R\in[0,\infty)\) |
| The torus itself | 3 | Explicit embedding below; compactness excludes 2 |

For the torus an embedding is

\[
(u,v)\longmapsto
\bigl((2+\cos2\pi v)\cos2\pi u,\
(2+\cos2\pi v)\sin2\pi u,\
\sin2\pi v\bigr).
\]

Its cylindrical radius is \(2+\cos2\pi v>0\); hence its image determines both
\((\cos2\pi u,\sin2\pi u)\) and \((\cos2\pi v,\sin2\pi v)\), proving
injectivity. The \(u\)-derivative is tangent to a horizontal circle, while the
\(v\)-derivative is a nonzero radial-vertical vector; they are independent.
Compactness makes the continuous bijection onto its image a homeomorphism.
It is therefore an embedding.

For a free proper \(G\)-quotient, intrinsic dimension \(n-g\) is exact, but a
Euclidean embedding of the quotient may require extra dimensions because of
its topology. This does not lower the faithful dimension of the original
phase manifold. Likewise \(k\) independent conserved labels discard the
\(n-k\) directions in their differential kernel. Calling them a faithful
\(k\)-dimensional encoding of the full phase state violates the decoding
requirement.

## C8. Exact executable scope and schema

The code in <code>continuous_code.py</code> can be concatenated into the
standalone verifier. All top-level functions and imported aliases have the
prefix <code>c_</code>. Its only imports are the standard-library modules
<code>fractions</code>, <code>itertools</code>, <code>math</code>, and <code>re</code>.

<code>c_cases()</code> returns 19 JSON specifications.
<code>c_analyze(spec)</code> returns deterministic JSON or raises
<code>ValueError</code>. A complete example is:

~~~json
{
  "kind": "continuous",
  "id": "quartic_damped",
  "model": "quartic",
  "variables": ["q", "p"],
  "gamma": "1",
  "hamiltonian": [["1/2", [0, 2]], ["1/4", [4, 0]], ["-1/2", [2, 0]]],
  "vector_field": [[["1", [0, 1]]], [["1", [1, 0]], ["-1", [3, 0]], ["-1", [0, 1]]]],
  "rank_drop_witness": ["0", "0"]
}
~~~

Polynomial terms are <code>[coefficient, exponents]</code>. Coefficients are
integers or exact integer/fraction strings. Exponents are nonnegative integers,
one per variable. Duplicate monomials are summed and zero coefficients
removed. Floats, booleans as integers, negative exponents, malformed
dimensions, and unknown fields are rejected. The zero polynomial is an empty
list.

| Model | Required data beyond common fields | Exact computation |
| --- | --- | --- |
| <code>polynomial_flow</code> | <code>variables, vector_field, integrals</code> | Every \(XH_i\), divergence, maximal-minor square sum |
| <code>quartic</code> | <code>variables, vector_field, hamiltonian, gamma</code> | Model equality; (C9), (C11), critical-point factorization and parameter stratum |
| <code>hopf</code> | <code>variables, vector_field, radius_squared, mu</code> | Model equality; (C12), rotation bracket, (C15), its sum of squares, and the rational identities for (C16) |
| <code>distribution</code> | Three <code>variables</code>, two-vector <code>frame</code>, <code>annihilator</code> | Annihilator pairings, rank witnesses, bracket and Frobenius witness |
| <code>torus_sqrt_flow</code> | Integer <code>radicand</code> | Exact square/nonsquare test supplying the hypotheses of C3 |
| <code>circle_bundle_foliation</code> | Integer <code>holonomy_sign</code> equal to \(1\) or \(-1\) | Cylinder/Möbius exact leaf quotients, return obstruction, and crossing branch tangent certificate |
| <code>translation_quotient</code> | Two <code>variables</code>, <code>vector_field, projection, generator</code> | Check \(q=u\), generator \(\partial_v\); compute projectability, equivariance, and the regular relation certificate |
| <code>singular_level</code> | One <code>variables</code>, <code>vector_field, level_map, level</code> | Verify \(H=q^2,X=1,E=0\); compute tangency and escaping solution value |

The first three models permit an optional exact rational
<code>rank_drop_witness</code> at which the maximal-minor square sum must
vanish. A noninvolutive distribution requires an
<code>obstruction_point</code> where its bracket pairing is nonzero.
This distribution certificate format requires a nonzero constant frame
minor and a nonzero constant annihilator coefficient. It makes no completeness
claim for arbitrary polynomial distributions.

Optional <code>claims</code> maps result keys to claimed exact values; each
must match recomputation. Optional <code>certificate</code> must equal the
whole recomputed result, with types checked so that 1 cannot impersonate true.
An optional positive integer <code>pane_count</code> is metadata and never
changes a law verdict. The root verifier can instead enforce its common
path-based claim protocol after removing those optional fields and computing
the same result.

Two family-identity cases add \(\gamma\) or \(\mu\) as a stationary third
coordinate. Their derivatives are identities in the parameter, not evidence
from three numerical samples. The additional coordinate is a formal
parameter for those cases; no fixed-system phase-dimension claim is inferred
from it.

There are 33 unit/mutation tests, including complete-certificate corruption
for every canonical case, false damped conservation with two panes, false
Hopf Hamiltonian/injectivity/angle claims, altered fields, false annihilators,
invalid rank witnesses, singular levels, dependent integrals, zero fields,
zero-dimensional states, rational parameters, malformed input, the
cylinder/Möbius distinction, regular relation parametrization, and the
nonclosed Hopf spiral relation.

~~~sh
python3 work/test_continuous.py
~~~

The same suite can target the final standalone file:

~~~sh
Q67_VERIFIER_PATH=Q67/Q67-verifier.py python3 work/test_continuous.py
~~~

The verifier certifies finite polynomial identities and exact hypotheses of
the proved controls. It does not decide global integrability of arbitrary
smooth fields, topology of arbitrary leaf spaces, or positivity of arbitrary
polynomials. The smooth theorems supply the stated implications; the
executable does not claim exhaustive smooth classification.
