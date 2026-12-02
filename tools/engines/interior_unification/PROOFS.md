# Q98 — Interior structure, exact separation, and the limits of collapse

## 0. Verdict and logical scope

There is a common mathematical interior: native-operation closure, coherent normalization, realization sections, satisfaction polarities, and satisfaction-preserving change of substrate. Their interaction admits general theorems. There is no implication from the existence of that interior to a universal effective finite-dual theorem, or to completeness of one chosen additive relaxation.

The proposed dichotomy is false. Failure of a particular additive, convex, or commuting tensor interpretation does not imply that the regimes can interact only through external receipts. Structured limits, combined signatures, and noncommuting operations provide genuine interior combinations. Conversely, placing all regimes in a sufficiently expressive category does not supply their separation, effectiveness, or geometric completeness theorems.

We give seven general theorems, four contrasting instantiations, and exact impossibility results. All general proofs use only their stated abstract hypotheses. A bridge ledger identifies the additional mathematical fact needed in each instantiation. In particular, a cone-separation theorem is not obtained from an incidence matrix without a separation hypothesis. The executable fragment checks finite structures and exact rational expressions. Its acceptance is not a theorem about an unspecified infinite substrate.

The terms “same theory” and “interior unification” are not invariant mathematical predicates until the allowed structure and morphisms are specified. Here an interior combination means a construction on the native structures themselves, with their operations and predicates, before recording a verdict. A boundary combination means a construction only on recorded observations or receipts. These definitions distinguish the two constructions without asserting that every possible calculus has been characterized.

### Source and proof convention

Statements numbered below are proved here. Sources [1]–[8] identify the established mathematical results used at the instantiation bridges; no novelty priority is claimed for the underlying classical results. The project context is commit-pinned at `8ac6da0`; the retrieved texts are in `references/`. All categorical terminology used in a proof is explicitly defined below.

## 1. One architecture: structured satisfaction and allowed lifts

### 1.1 Native structures and subjects

Fix a many-sorted signature Σ. It specifies sets of sort symbols, operation symbols of finite arity, and relation symbols of finite arity. A Σ-structure C assigns a set C_s to every sort, a total function to every operation, and a relation to every relation symbol. Partial native operations can be expressed with a domain relation and a graph relation; preservation of their domains is then part of the morphism contract.

A homomorphism h:C→D is a family of functions h_s preserving every operation and every declared relation. A strong homomorphism also reflects every relation. An embedding is an injective strong homomorphism. These are distinct conditions: an injective order-preserving map need not reflect the order.

Native operations are declared in advance. Their closure is closure under their finite terms, including the declared constants. Adding a lookup operation changes the signature and therefore changes the question. No theorem below identifies an arbitrary operation table with an intrinsic geometric primitive. A geometric grammar, such as coordinate minimum, affine combination, or path concatenation, is an additional restriction on allowable interpretations of Σ.

A subject presentation T specifies sorts, operations, relations, and equations. Its semantic data distinguish a set A of candidate states from a subset M of legal states. When operations are discussed, M has the specified subject structure. A realization uses a term interpretation of the subject operations in the native signature and a homomorphism

\[
\rho:M\longrightarrow Q.
\]

A reading is a function d:Q→A with

\[
d\rho=j:M\hookrightarrow A. \tag{1.1}
\]

Thus ρ is injective. Equation (1.1) is the section condition; it does not say that every q∈Q is an encoded legal state.

An observation functor O sends native structures and admissible morphisms to task observations and maps between them. For a fixed-substrate statement, only its observation function o on states is needed. A transport statement additionally requires the compatible action on observation maps; a state function alone does not define a functor. Observational equality is equality of these outputs. It must not be substituted for equality of states unless o is injective on the relevant states.

### 1.2 Normalization and resource levels

A normalizer is a sort-preserving map e:C→C. Its accepted states are N=Fix(e). We require idempotence and operation coherence:

\[
e^2=e,\qquad e f(e x_1,\ldots,e x_k)=e f(x_1,\ldots,x_k). \tag{1.2}
\]

In an enforcement package take Q=N with these normalized operations, or explicitly specify Q as a normalized subalgebra of N and verify its closure. On N define the normalized operation

\[
f_e(n_1,\ldots,n_k)=e f(n_1,\ldots,n_k). \tag{1.3}
\]

For relational signatures, the quotient relation on N and its preservation/reflection requirements must also be specified; equation (1.2) alone transfers equations, not arbitrary relations. Equation (1.2) is weaker than e being an endomorphism of the raw algebra. In particular, the inclusion N→C need not preserve raw operations. This distinction is necessary for active repair.

If designated observations must survive repair, additionally require oe=o. This requirement is imposed only on those observations: repairing an illegal semantic state cannot generally preserve its entire illegal reading.

An admissible enforcement package supplies the interpretation, e, ρ, d, and the observations together. Let P_0⊆P_1⊆P_2 be the allowed packages. Level 0 permits native operations and identities only; level 1 also permits the declared local rewrite/repair protocols; level 2 also permits declared external evaluators. The provenance of a protocol is part of the contract. Merely naming a map “local” does not prove locality.

For a specified law bundle B, define Real_j(B) to mean that one package in P_j satisfies all of B and the section, observation, and preservation requirements. Its tier is the least successful j: A for 0, L for 1, E for 2, and U if none succeeds. This is a priority partition. Separate successful packages for separate laws need not jointly realize their union; Real_j is applied to the whole required bundle whenever simultaneous enforcement matters. An executable finite catalogue establishes U only relative to that catalogue.

A terminating, confluent, observation-preserving local rewrite system induces an admissible e by its normal form, provided operation coherence is established. In the finite executable fragment termination is certified by a strictly decreasing rank, reachability of the declared normal form is checked, and coherence is checked directly. Such finite evidence does not establish termination of an unbounded word system.

### 1.3 Satisfaction polarities

A polarity is a triple P=(X,Y,I), where I⊆X×Y. Write x⊨y for (x,y)∈I. The roles of X and Y are specified in every use: they may be states and invariant tests, operations and preserved relations, models and laws, or candidate lifts and constraints. They are not implicitly identified with one another.

For A⊆X and B⊆Y set

\[
A^\perp=\{y:\forall x\in A,\ x\models y\},\qquad
B^\perp=\{x:\forall y\in B,\ x\models y\}.
\]

The repeated symbol is typed by its argument. The induced state closure is c_P(A)=A^{\perp\perp}. A morphism of polarities is a pair

\[
(u,v):(X_1,Y_1,I_1)\longrightarrow(X_2,Y_2,I_2),
\quad u:X_1\to X_2,\quad v:Y_2\to Y_1,
\]

satisfying

\[
u(x)\models_2 y\quad\Longleftrightarrow\quad x\models_1 v(y). \tag{1.4}
\]

These are Chu morphisms over {0,1}; compare [1]. They compose by (u₂,v₂)∘(u₁,v₁)=(u₂u₁,v₁v₂). Equation (1.4) proves that the composite again satisfies the condition; identities do as well.

A structured polarity additionally specifies native operations on X for which each test extent {x:x⊨y} is closed. Its native closure n(A) is the least subset closed under those operations and containing A. A change of substrate must preserve the declared native operations as well as satisfy (1.4). Resource-respecting changes must also transport admissible packages at the stated level. These requirements, rather than a domain name, govern all transport results. Ordinary polarities of candidate lifts are also admitted. Their constraint extents are not automatically closed under pointwise substrate operations; the native-closure clauses of Theorem 4.1 apply only after that invariance is proved. In particular, pointwise operations need not preserve homomorphisms: demanding this for two operation families introduces the interchange condition analyzed in §11.3.

This is one architecture, not one assertion that all its predicates are decidable. Closure, normalization, image, and limit constructions below act on the declared native structure before any answer is exported.

## 2. Master theorem I — Coherent normalization and law transfer

**Theorem 2.1.** Let C be a many-sorted algebra and let e be an idempotent sort-preserving map. The following are equivalent:

1. Equation (1.2) holds for every native operation.
2. The relation x∼y iff e(x)=e(y), in each sort, is an algebra congruence.
3. With operations (1.3), e:C→N is a surjective homomorphism.

Under these conditions, for every term t and valuation a in C,

\[
t_N(ea)=e(t_C(a)). \tag{2.1}
\]

Consequently an equation t=u holds for all valuations in N iff

\[
e(t_C(a))=e(u_C(a))\quad\hbox{for every valuation }a\hbox{ in }C. \tag{2.2}
\]

**Proof.** Suppose (1). If e(x_i)=e(y_i) for all i, then

e f(x)=e f(ex)=e f(ey)=e f(y),

so ∼ is a congruence. Conversely x_i∼e(x_i) follows from idempotence; congruence preservation gives (1.2). The homomorphism equation in (3) is

e f(x)=f_e(ex)=e f(ex),

which is exactly (1.2); e is onto Fix(e) by idempotence. Equation (2.1) follows by structural induction on terms: variables use idempotence, constants use the nullary homomorphism equation, and an operation application uses the homomorphism equation after the inductive hypotheses. Surjectivity lets every valuation in N be written ea, proving (2.2). ∎

The theorem covers passive absorption with e=id and active enforcement with nonidentity e. It proves that the same algebraic condition governs truth on exported states. It does not identify the costs or provenance of the two cases.

**Theorem 2.2 (normalization under change of substrate).** If F:C₁→C₂ preserves raw operations and Fe₁=e₂F, it restricts to a homomorphism F_N:N₁→N₂ for the normalized operations. If F_N is surjective, every equation true in N₁ is true in N₂. If F_N is injective, every equation true in N₂ is true in N₁.

**Proof.** For n∈N₁, e₂F(n)=Fe₁(n)=F(n). For a native f,

F(f_{e₁}(n))=Fe₁f₁(n)=e₂Ff₁(n)=e₂f₂(Fn)=f_{e₂}(Fn).

Term preservation follows by induction. Surjectivity lifts every target valuation; injectivity reflects equality of the two source term values. ∎

Thus preservation of a commutative square alone is not enough to transfer every target law: the relevant surjectivity or injectivity requirement must be supplied. Likewise a functor preserving a local protocol does not turn that protocol into passive absorption.

**Theorem 2.3 (finite local normalization certificate).** Suppose a directed step relation on a finite sorted set has a nonnegative integer rank that strictly decreases along every edge. Let e be idempotent, constant along every edge, and reachable from every input: x→*e(x). Then every maximal reduction terminates at e(x), and any two reductions from x can be continued to the same endpoint. If operation coherence (1.2) also holds, these endpoints have the normalized algebra and law-transfer properties of Theorem 2.1.

**Proof.** Strict rank decrease forbids infinite reduction. If z is terminal, reachability z→*e(z) forces e(z)=z. Along a path from x to z, edge invariance gives e(x)=e(z)=z. For any intermediate descendant y, edge invariance gives e(y)=e(x), and the specified path from y to e(y) joins it to that same endpoint. Hence all branches join and all terminal values are the declared normal form. Operation coherence supplies the last assertion by Theorem 2.1. ∎

## 3. Master theorem II — Illegal-state exclusion and exact coverage

**Theorem 3.1.** Assume (1.1). Then

\[
\rho(M)=Q\quad\Longleftrightarrow\quad d(Q)\subseteq M\ \hbox{and}\ d\hbox{ is injective}. \tag{3.1}
\]

Here M is identified with its specified subset j(M) of A only in the expression d(Q)⊆M.

**Proof.** If Q=ρ(M), every q=ρ(m) reads as m. If d(q)=d(q′), write q=ρ(m), q′=ρ(m′); (1.1) gives m=m′ and hence q=q′. Conversely, suppose every reading is legal and d is injective. For q∈Q, let m=d(q)∈M. Then dρ(m)=m=d(q), so injectivity gives ρ(m)=q. ∎

In particular, legal readout alone does not exclude duplicate encodings. A two-point set mapping to one legal state is a minimal counterexample. The quotient Q/ker(d) removes duplicates, but choosing that quotient changes the equality relation on diagrams and must be declared.

**Theorem 3.2 (exact transport).** Suppose Q₁ has exact coverage, h:Q₁→Q₂, d₂h=d₁, and ρ₂=hρ₁, with the same legal-state set M. Then h is injective and Q₂ has exact coverage iff h is surjective.

**Proof.** Since d₁ is injective, h(q)=h(q′) implies d₁(q)=d₁(q′), hence q=q′. Also ρ₂(M)=hρ₁(M)=h(Q₁), proving the equivalence. ∎

An exact realization is a bijection of sets and, when ρ preserves all operations, an isomorphism of the operation algebras. For structures with relations, it is a structured isomorphism only if ρ also reflects those relations, equivalently if its inverse reading preserves them. Under that extra condition any functor preserves the structured isomorphism. This does not imply surjectivity onto a larger chosen substrate. The precise defect of the latter claim is Q₂\h(Q₁).

## 4. Master theorem III — Native generation, polarity, and certificates

**Theorem 4.1 (separating-invariant theorem).** For a structured polarity:

1. A⊆B^⊥ iff B⊆A^⊥. Both double-perpendicular maps are extensive, monotone, and idempotent.
2. Native generation satisfies n(A)⊆c_P(A).
3. The equality n=c_P on all subsets holds iff every native-closed set is an intersection of test extents.
4. For any particular A for which n(A)=c_P(A), precisely one of the following holds for x:
   - x∈n(A);
   - there exists y∈A^⊥ with x⊭y.

If native operations are finitary, membership in n(A) has a finite term derivation using finitely many members of A.

**Proof.** The first equivalence expands to the same statement ∀a∈A ∀b∈B, a⊨b. Inclusion reversal follows immediately. Extensivity follows by instantiating the universal statement; monotonicity follows by applying reversal twice. The identity A^{⊥⊥⊥}=A^⊥ follows by the two inclusions supplied by extensivity, proving idempotence.

Each test extent is native-closed. If it includes A, it includes n(A). Intersecting all these extents proves (2). If every native-closed K is an intersection of test extents, c_P(K)=K; applying this to K=n(A), extensivity and monotonicity give c_P(A)⊆n(A), proving equality. Conversely, equality applied to a native-closed K expresses K=c_P(K) as the required intersection.

By definition x∉c_P(A) means that some y true on all of A is false at x. This proves (4), including mutual exclusion. Finally, the union of all values of finite native terms in generators from A is native-closed, includes A, and is included in every native-closed superset of A; it therefore equals n(A). ∎

This theorem supplies the shared interior implication. Its separation condition is substantive and cannot be deleted. The smallest warning uses X={0,1}, only identity native operations, and one test true at both points. Then n({0})={0} but c_P({0})=X. State 1 is not generated, yet no test refutes it. This is a finite counterexample, so a finiteness assumption alone does not make an arbitrary chosen test family complete.

There are three different assertions:

- **Semantic separation:** some mathematical y separates x.
- **Finite description:** y and a proof of its validity have finite encodings.
- **Effective verification:** a total algorithm checks those encodings against the original instance.

The first does not imply the other two. In particular, a finite description of a linear functional does not by itself make its universal validity on an arbitrary set decidable.

**Theorem 4.2 (finite assignment alternative).** Let V be a finite set of candidate assignments and let R₁,…,R_m be decidable predicates on V. Exactly one of the following holds:

1. Some v∈V satisfies every R_i.
2. There is a finite list of predicate indices J such that every v∈V violates at least one R_j with j∈J.

A certificate for (2) may give one violated index for each v. It is independently checkable when a complete enumeration of V or a certified finite enumeration bound is supplied. Abstract finiteness without effective access is insufficient. The empty candidate set has the empty refutation certificate.

**Proof.** If no assignment satisfies all predicates, choose for each member of the finite V one predicate it violates. These choices give a finite cover by failure sets. Conversely, a cover by failure sets rules out a satisfying assignment. The two outcomes cannot both hold. ∎

This is the exact completeness theorem of the executable finite kernel. It proves neither a small certificate bound in the input bit length nor a specialized Farkas/clone/crown normal form. Those require the corresponding bridge. A failure of a listed predicate is a checked dual clause; its use as a global refutation requires coverage of every candidate, not just one failed candidate.

**Theorem 4.3 (finite-obstruction compactness).** Let Z be a compact topological space of candidate assignments and let {C_i} be closed satisfaction sets. If their total intersection is empty, some finite subfamily already has empty intersection.

**Proof.** Their open complements cover Z; compactness gives a finite subcover. ∎

The theorem is semantic. Effective checking of emptiness for that finite subfamily is an additional requirement. Also, the discrete candidate space of unrestricted integers is not compact: the conditions x≥n for every positive integer n are finitely satisfiable in Z but have no simultaneous solution.

## 5. Master theorem IV — Evaluation embeddings and obstruction capacity

**Theorem 5.1.** Let M and S_i be structures in the same signature, with homomorphisms h_i:M→S_i. The map

\[
H:M\to\prod_i S_i,\qquad H(x)=(h_i(x))_i
\]

is a homomorphism. It is injective iff the h_i jointly separate unequal elements. It reflects a relation R iff, for every tuple a not satisfying R in M, some i has h_i(a) not satisfying R in S_i. Thus it is an embedding iff both separation requirements hold.

**Proof.** Product operations are coordinatewise, so preservation follows from preservation by every h_i. Equality in the product is equality in every coordinate, giving the injectivity equivalence. Product relations hold exactly when they hold in every coordinate; taking the contrapositive gives the reflection equivalence. ∎

**Corollary 5.2 (capacity bound).** Suppose a specified finite set W of nonrelations must be reflected and each allowed observation h can refute at most r of them. Any embedding using k such observations satisfies kr≥|W|.

**Proof.** Every member of W must be refuted by one coordinate by Theorem 5.1. The union of k sets of size at most r has size at most kr. ∎

This produces a cardinal obstruction from the same evaluation theorem used to construct the embedding. It is not a claim that every obstruction in a given domain has that form.

## 6. Master theorem V — Transport, reflection, and exact loss

**Theorem 6.1.** For a Chu morphism (u,v):P₁→P₂ and A⊆X₁,

\[
(uA)^{\perp_2}=v^{-1}(A^{\perp_1}), \tag{6.1}
\]

\[
u(c_1A)\subseteq c_2(uA). \tag{6.2}
\]

A target test separating u(x) from u(A) pulls back to a source test separating x from A. Moreover,

\[
u^{-1}(c_2(uA))=c_1(A) \tag{6.3}
\]

iff every x∉c₁(A) is refuted by at least one test in im(v)∩A^{⊥₁}. Surjectivity of v is sufficient. If both u and v are surjective, then u(c₁A)=c₂(uA).

**Proof.** A test y is true on u(A) iff v(y) is true on A, proving (6.1). If x satisfies every test true on A, it satisfies v(y) whenever y is true on u(A); adjointness gives (6.2). The same equivalence with one false test proves pullback of an obstruction.

Expanding the left side of (6.3), x belongs to it iff x satisfies every v(y)∈A^{⊥₁}. Thus (6.3) says exactly that the tests available in im(v) still separate every point outside c₁(A). If v is onto, all source tests are available. If u is also onto, every z∈c₂(uA) has a preimage x, and (6.3) places x in c₁(A), proving equality. ∎

Define the lost-obstruction set

\[
\Delta_{u,v}(A)=u^{-1}(c_2(uA))\setminus c_1(A). \tag{6.4}
\]

It is empty exactly when obstruction reflection (6.3) holds. An element of this set is a strict loss witness: it is refutable before transport and passes all transported tests afterward. Distinct target states outside u(X₁) are a separate coverage defect; they are not elements of (6.4).

**Theorem 6.2 (native closure transport).** If u is a homomorphism for the same full native signature, then

\[
u(n_1A)=n_2(uA).
\]

**Proof.** Both sets consist of values of the same finite terms with corresponding generator values, and homomorphisms preserve term evaluation. ∎

If the target has additional native operations without source term translations, only the inclusion induced by the source operations is automatic. Combining Theorems 2.2, 3.2, 4.1, and 6.1 gives a precise package transport theorem: coherent normalizers transport along commuting operation homomorphisms; exact coverage onto a specified target requires the relevant surjectivity; complete obstructions transport back along the test map; reflection of all source obstructions requires the separator condition in (6.3). None of these requirements can be replaced by the statement “F is a functor.”

## 7. Master theorem VI — Interior gluing and effective descent

**Theorem 7.1.** Let D be a small diagram of algebras with homomorphisms as transition maps. Its set-theoretic limit is

\[
L=\{(x_j)_j:\ D(\alpha)(x_j)=x_k\text{ for every }\alpha:j\to k\}.
\]

It is closed under coordinatewise native operations. If each algebra has a coherent normalizer e_j and every transition satisfies D(α)e_j=e_kD(α), then coordinatewise normalization E preserves L, is idempotent and coherent, and

\[
\operatorname{Fix}(E|_L)\cong\lim_j\operatorname{Fix}(e_j)
\]

as algebras with normalized operations.

**Proof.** Apply a transition to a coordinatewise operation; its homomorphism equation turns the result into that operation on the transitioned coordinates. The defining equalities for L therefore remain true. The commutation equations similarly show that E maps L to L. Idempotence and coherence are checked in each coordinate. A tuple is fixed by E exactly when all its coordinates are fixed by the e_j, giving the displayed bijection; both algebra structures use the same coordinatewise normalized operations. ∎

This is an interior combination: native operations and repair commute with gluing, before feasibility is reported. The operation data can come from different original mathematical presentations after explicit translations into a common signature; the translations, rather than labels, determine whether the theorem applies.

For an intended global substrate G, let Θ:G→L be its comparison with compatible local data. Every specified relevant local datum has a global preimage exactly when the relevant subset of L is included in im(Θ). Unique reconstruction of each datum also requires injectivity on its preimage. Mere equivalence of nonemptiness of G and L is weaker than this per-datum lifting property. These are effectiveness and uniqueness of descent. A limit construction alone does not establish that a chosen geometric substrate has those properties. For geometric data identified up to isomorphism, replace the strict set limit by the category of descent data; effectiveness is then equivalence of that category with the global category, not equality of coordinate tuples.

**Corollary 7.2 (graph holonomy).** On a connected graph, assign sets D_v and bijections t_e:D_u→D_v to oriented edges, with reverse edges assigned inverse maps. Choose a root r and a spanning tree, and let p_v:D_r→D_v be tree transport. Compatible assignments correspond bijectively to

\[
\{a\in D_r:\ p_v^{-1}t_ep_u(a)=a\text{ for every edge }e:u\to v\}. \tag{7.1}
\]

**Proof.** Tree compatibility forces x_v=p_v(a). Substitution in the remaining edge equations gives precisely (7.1); conversely these equations make the forced tuple compatible on all edges. ∎

A nonidentity permutation may have fixed points, so nontrivial holonomy does not by itself imply absence of a section. In a regular group action, left translation by g has a fixed point iff g is the identity, since ga=a implies g=1 after multiplication by a⁻¹. In that special case triviality of all loop transports is necessary and sufficient.

If D_r is finite and there is no section, a dual certificate selects, for each a∈D_r, an edge whose loop transport moves a. This is exactly Theorem 4.2. One need not assume that a single loop moves every point.

Pairwise feasibility is insufficient. On {0,1}, the constraints x=y, y=z, and z=1−x have solutions for each pair of constraints but none for all three. Substitution gives x=1−x, impossible in {0,1}. This is a three-equation finite interior gluing obstruction.

## 8. Master theorem VII — Exact criterion for information-loss impossibility

**Theorem 8.1.** Let D be any class of instances, let r:D→R be an observation or relaxation, and let χ:D→{0,1} be exact feasibility. There exists a function ψ:r(D)→{0,1} with χ=ψr iff

\[
r(a)=r(b)\ \Longrightarrow\ \chi(a)=\chi(b). \tag{8.1}
\]

Equivalently, every fiber of r is homogeneous for feasibility.

**Proof.** A factorization makes (8.1) immediate. Conversely, if (8.1) holds, assign ψ(y) the unique feasibility value of the instances mapping to y; existence of one such instance follows from y∈r(D), and uniqueness is (8.1). ∎

This is a necessary and sufficient semantic criterion. Computability of ψ is an additional condition. A pair of instances in one r-fiber with different feasibility proves impossibility for every method factoring through r. A point admitted by a relaxation but not by the exact problem proves failure of that particular relaxation test; a no-factorization claim additionally specifies the equal-observation pair. When observations are isomorphism classes of diagrams, methods are required to be invariant under those isomorphisms.

No broader impossibility follows without specifying r. For example, arbitrary finite relations can be embedded by one-hot coordinates into rational vector spaces while retaining their relation data. Every finite group acts faithfully on its elements by permutation matrices over Q. Neither construction turns the exact predicate into an ordinary additive or convex feasibility predicate. They do refute an unrestricted claim that the data cannot be retained over Q at all.

## 9. Four contrasting instantiations

### 9.1 Equational operations and finite clones

Let A be a nonempty finite set. A clone C assigns a collection C_n of operations Aⁿ→A for every positive arity n, includes all projections, and is closed under composition. A relation R⊆A^m is invariant under C if coordinatewise application of every operation in C preserves membership in R. Use operations as the first side of the polarity and relations as tests, with incidence meaning preservation.

The native operations on operation data are composition and projections. Preservation of any fixed relation is invariant under them: composing relation-preserving functions again preserves the relation, by applying the inner functions and then the outer function. Thus the native-invariant hypothesis of Theorem 4.1 holds.

**Bridge.** For finite A, invariant relations separate every operation outside C. Here is the finite evaluation proof, which also identifies a finite certificate. If f:Aⁿ→A is not in C_n, index all tuples a¹,…,aᴺ of Aⁿ, where N=|A|ⁿ. Let

\[
R=\{(g(a^1),\ldots,g(a^N)):g\in C_n\}\subseteq A^N.
\]

R includes the n projection vectors and is closed under coordinatewise C-operations by composition. Coordinatewise f applied to those projection vectors is its full evaluation vector, which is not in R. Hence R is invariant under C and is not preserved by f. Conversely a member of C preserves every C-invariant relation by definition. This is the finite Pol–Inv bridge; [2] gives the classical correspondence.

Theorem 4.1 therefore gives the exact alternative: an operation belongs to the clone generated by native primitives, or a finite invariant relation refutes that membership. If the native generator list is finite, closure of R need only be checked against those generators; composition induction supplies closure under all terms. Neither a uniform small relation arity nor a polynomial-time solver is implied. The explicit bound N=|A|ⁿ is already exponential in n.

For a compact probe, coordinatewise meet on {0,1} preserves the unary relation {0}, while Boolean negation does not. This is a genuine operation-preservation obstruction, not a false assertion about whether the negation truth table can be stored.

For algebra embeddings into products of selected substrates, apply Theorem 5.1 to their homomorphisms. Joint separation of unequal elements is exactly what permits a faithful product embedding. Equations holding throughout the target algebras then transfer to the source by injectivity and term preservation. These consequences require no second clone-specific proof.

**What is free:** term closure, law transfer, dual soundness, and evaluation embedding. **What is a bridge:** finite evaluation separates non-clone operations; the declared primitives really are the intended spatial operations. A finite operation table proves facts about that table, not the latter geometric identification.

### 9.2 Orders, coordinate tests, and the six-crown

For a finite poset P, choose isotone maps h_i:P→C_i to chains. Take ≤ as the declared relation. Theorem 5.1 says exactly that the product map is an order embedding iff each ordered pair x≰y is reversed strictly by some coordinate: h_i(x)>h_i(y).

For finite P, this gives the familiar equivalence between a product-of-k-chains embedding and a realizer of k linear extensions. An extension supplies its rank coordinate. Conversely, refine each coordinate's equality fibers by a linear extension of the induced finite poset, ordering unequal fibers by their coordinate values. This produces a linear extension of P, and any strict coordinate reversal survives refinement. A finite poset has a linear extension by repeatedly removing a minimal element; adding y<x when x≰y cannot create a cycle, because a cycle would require x≤y. Thus all needed reversing extensions exist. These elementary structural facts establish the bridge; the classical dimension terminology is documented in [3].

Let S_n, n≥2, have distinct elements a₁,…,a_n,b₁,…,b_n and precisely the strict comparisons a_i<b_j for i≠j. For one chain coordinate h, at most one pair (a_i,b_i) can satisfy h(a_i)>h(b_i). Otherwise, for i≠j,

\[
h(a_i)\le h(b_j)<h(a_j)\le h(b_i)<h(a_i),
\]

a contradiction. Corollary 5.2 gives k≥n. The explicit n-coordinate map

\[
a_i\mapsto e_i,\qquad b_i\mapsto2(\mathbf1-e_i)
\]

is an order embedding into {0,1,2}ⁿ: its coordinate comparisons are exactly those defining S_n. Hence dim(S_n)=n. S₃ is the usual six-crown. For n>3, “standard example S_n” is the precise name; no claim is made that the cyclic crown of every size has dimension n.

This yields an exact compact obstruction: S₃ cannot embed in two chains. The same general evaluation theorem supplies its three-coordinate realization. A crown certificate is sufficient for this dimension obstruction; it is not claimed to be a complete obstruction catalogue for every poset and every dimension bound.

Order embeddings and lattice embeddings remain different tasks. Coordinatewise min and max satisfy distributivity, so any sublattice inherits it by Theorem 2.2. The five-element diamond M₃, with distinct atoms a,b,c, has

\[
a\wedge(b\vee c)=a\ne0=(a\wedge b)\vee(a\wedge c).
\]

It therefore cannot embed as a sublattice of a product of chains, although its finite order admits an order embedding into a sufficiently large product. Omitting meet/join preservation would change the problem.

**What is free:** joint-reflection embedding, capacity lower bound, transfer of equational laws. **What is a bridge:** chain-coordinate interpretations, finite linear extension construction, and the checked cross-comparisons of the chosen crown. Full dimension classification is not obtained merely by naming a polarity.

### 9.3 Rational polyhedral feasibility and Farkas certificates

Let v₁,…,v_n∈Q^m. On R^m choose addition and multiplication by nonnegative real scalars as native operations, with zero as a constant. The native closure of the generators is their conic hull K. For each y∈R^m use the test y·x≥0. Its extent is closed under all those operations, so Theorem 4.1 gives native-to-dual soundness immediately.

**Bridge.** A finitely generated cone in finite-dimensional real space is closed, and a point outside a closed convex cone admits a linear functional nonnegative on the cone and strictly negative at that point. These are the finite-dimensional cone-separation facts needed for equality n({v₁,…,v_n})=c_P({v₁,…,v_n}) at each finite generator set; [4] states and proves this bridge. It is a substantive analytic theorem, not a consequence of the Galois identities alone.

Applying Theorem 4.1, for the matrix A with columns v_i and b∈Q^m, precisely one of

\[
Ax=b,\ x\ge0,\qquad\text{or}\qquad A^Ty\ge0,\ b^Ty<0 \tag{9.1}
\]

is feasible. The second alternative can be checked against the finite generator list because native closure preserves every test. This is the Farkas certificate form.

Both alternatives admit rational witnesses for rational input. One elementary way to verify this final bridge is Fourier–Motzkin elimination: project a finite rational system of non-strict linear inequalities by combining rational lower and upper bounds. If the projected system has a rational solution, substitute it back; every remaining endpoint is rational, and a nonempty interval with rational endpoints, including unbounded cases, has a rational member. Induction gives a rational solution of any nonempty rational polyhedron. Equalities are pairs of inequalities. For the dual, scale a real separator so that bᵀy≤−1, then apply this argument to the resulting rational system. This argument verifies finite encodability; the shared soundness/alternative argument is not repeated.

For example, A=I₂, b=(−1,1), and y=(1,0) satisfy Aᵀy≥0 and bᵀy=−1. Exact rational arithmetic verifies this certificate, and Theorem 4.1 proves that no nonnegative coefficient vector realizes b.

**What is free:** validity on generators extends to their native closure; mutual exclusion; Chu pullback of a separator; behavior under native-operation-preserving maps. **What is a bridge:** closedness and separation of the finitely generated cone, and rational-witness existence. A finite sign matrix alone proves none of these bridge facts.

#### Why the same claim cannot be asserted for every spectrahedral projection

For a symmetric 2×2 positive semidefinite matrix, let

\[
L\begin{pmatrix}a&b\\b&c\end{pmatrix}=(a,b).
\]

Its image is

\[
K=\{(a,b):a>0\}\cup\{(0,0)\}.
\]

Indeed a>0 permits c=b²/a, while positive semidefiniteness with a=0 forces b=0, since otherwise the quadratic form at (t,1) takes negative values for one sign of sufficiently large t. Thus (0,1)∉K, but (1/n,1)∈K using c=n. Every linear functional nonnegative on K has the form (a,b)↦ua with u≥0: arbitrary b at any fixed a>0 forces the b coefficient to vanish. It evaluates to zero at (0,1), so no strict ordinary linear separator exists. The closed cone of positive semidefinite matrices has a nonclosed linear image. The missing hypothesis is closedness of that image. This is an explicit weak-infeasibility phenomenon; [5] studies the general situation.

### 9.4 Gluing, holonomy, and integral boundary annihilators

Finite local systems with bijective edge transports instantiate Theorem 7.1 directly. The only structural checks are invertibility of reverse-edge transports and preservation of any declared native operations. The tree argument in Corollary 7.2 then gives the global solution set as a common fixed-point set. No separate topological solver is hidden in that proof. Interpreting an actual covering space by such data requires the usual covering-space/local-system bridge; [6] gives its path-lifting construction. For a graph specified by finite transports, no such external bridge is needed.

There is also an additive instantiation with integral coefficients. For B:Z^n→Z^m, use native addition, negation, and zero; the native closure of its columns is im(B). Use as tests homomorphisms χ:Z^m→Q/Z, with incidence χ(x)=0. Test extents are subgroups.

**Bridge.** Every nonzero element b of a finitely generated abelian group G has a homomorphism to Q/Z that does not annihilate it. Start on the cyclic subgroup generated by b. If b has finite order d>1, send b to 1/d modulo Z; if it has infinite order, send it to 1/2 modulo Z. Both are well-defined and nonzero.

Extend a character χ:H→Q/Z across one further generator a. If no positive multiple of a belongs to H, assign a any value, say zero, and extend additively. Otherwise let n be the least positive integer with na∈H. Choose t∈Q/Z satisfying nt=χ(na); such t exists by dividing a rational representative by n. Define χ′(h+ka)=χ(h)+kt. This is well-defined: any difference between two expressions has k−k′ divisible by n, and the required equality follows from nt=χ(na). Extend across the finite list of generators of G. The resulting character retains its nonzero value at b. This proves the needed quotient-separation bridge directly, without assuming a decomposition algorithm.

Apply the bridge to Z^m/im(B) and compose with the quotient map. Theorem 4.1 now gives the exact alternative

\[
Bx=b\text{ for some }x\in Z^n,
\quad\text{or}\quad
\exists q\ge2,\ y\in Z^m:
\ y^TB\equiv0\pmod q,\quad y^Tb\not\equiv0\pmod q. \tag{9.2}
\]

A character on the finitely generated source has finitely many rational values modulo Z on its basis; clearing their denominators produces q and y. Conversely the displayed congruences define such a character and preclude an integral solution. The test codomain is Q/Z, not the additive vector space Q. Calling the numerators and denominators “rational” does not turn this modular duality into rational linear annihilation.

For the chain complex C₂=Z, C₁=Z, C₀=0 with boundary ∂₂=2, the cycle b=1 is not a boundary; q=2 and y=1 certify it. Rationalizing the chain complex makes it a boundary. Composite moduli are needed for full completeness: 4x=2 fails integrally and has q=4 as a certificate, whereas prime moduli cannot witness the failure. Modulo 2 the target vanishes; modulo any other prime 4 is invertible.

A cohomology class is asserted only after the cochain is a cocycle. For an abelian gluing equation δa=b, the obstruction is [b] only when δb=0 has been checked; otherwise b does not define that cohomology class. For nonabelian local systems the fixed-point condition (7.1) is the general statement. Replacing it by abelian cohomology can erase essential information.

**What is free:** native closure soundness, the primal/dual alternative once quotient separation is verified, compatible normalization under limits, and exact holonomy fixed-point descent. **What is a bridge:** the finite-generated abelian quotient separation for (9.2), or the correspondence between a geometric cover and the specified local system. Neither bridge follows solely from a common JSON schema.

### 9.5 Instantiation ledger

| Probe | Native structure and tests | General result used | Necessary bridge |
|---|---|---|---|
| Finite algebra/clone | Term composition; relations preserved by operations | Theorems 2.1, 4.1, 5.1 | Finite evaluation relation separates a missing clone operation; geometric primitives must be declared |
| Order/lattice | Isotone coordinates; reversed noncomparisons; min/max when required | Theorem 5.1 and Corollary 5.2; law transfer | Chain order and the finite extension/crown checks |
| Polyhedral | Nonnegative linear generation; linear inequality tests | Theorems 4.1 and 6.1 | Closed-cone separation and rational-witness bridge |
| Gluing/boundaries | Compatible edge states or integer subgroup generation; fixed-point failures or characters | Theorems 7.1, 4.2, 4.1 | Effective geometric descent where intended; quotient separation for integral boundaries |

The bridge column cannot honestly be replaced by “none.” The abstract results are proved once. Verification that a specific geometry satisfies their hypotheses remains real mathematics. Assuming that equality n=c holds and then announcing its domain-specific name as a new theorem would be circular; the bridge must be supplied independently as above.

## 10. Sharp non-collapse theorems

### 10.1 Rationalization: exactness iff the integer image is saturated

**Theorem 10.1.** Let A:Z^n→Z^m, L=im(A), and b∈Z^m. Then

\[
b\in\operatorname{im}(A\otimes Q)
\quad\Longleftrightarrow\quad
[b]\in Z^m/L\text{ is torsion}. \tag{10.1}
\]

Here zero counts as a torsion element. Rational relaxation is exact for every integral target iff L is saturated, equivalently iff Z^m/L is torsion-free.

**Proof.** A rational solution x has a common positive denominator d; multiplying Ax=b by d gives db∈L. Conversely, if db∈L for d>0, choose an integer z with Az=db, and z/d is a rational solution. Exactness for all b means that every class annihilated by some positive d is zero, precisely torsion-freeness. ∎

The minimal one-equation witness is 2x=1: rational solution 1/2; no integer solution; modular separator modulo 2. A rational annihilator y with 2y=0 must be zero and cannot separate the target.

For a literal equal-observation pair, compare the marked maps 0→Z/2 at target 1 and 0→0 at target 0. The former target has no preimage; the latter does. Rationalizing both gives the same marked map 0→0 at 0. Theorem 8.1 forbids a sound and complete classifier that factors through this rationalized diagram. Alternatively, the rational marked diagrams Q→Q given by multiplication by 2 and 1 are isomorphic by scaling the source; invariance under that isomorphism loses the integral distinction.

Storing the integer entries of A in a rational data type need not forget the lattice: a specified integral basis can preserve it. The impossibility requires actual loss of the integral structure or restriction to the ordinary linear dual of the relaxed problem.

### 10.2 Convexification: exactness iff the allowed set already equals its hull

For S⊆Q^d, any rational affine functional nonnegative on S is nonnegative on conv_Q(S). Indeed, if b=Σ_i t_i s_i with t_i≥0 and Σ_i t_i=1, affinity gives f(b)=Σ_i t_i f(s_i)≥0.

Thus every b∈conv_Q(S)\S is beyond the separating power of these tests. The smallest positive-dimensional example is S={0,2}, b=1. The sets {0,2} and {0,1,2} have the same rational convex hull but disagree on membership of 1. This is an equal-observation pair for the convex-hull map, so Theorem 8.1 applies. Dimension zero or a single allowed point cannot give this gap.

Exactness of the convex-hull membership relaxation for all targets is precisely S=conv_Q(S). For a finite nonempty S this holds only for a singleton: two distinct points give infinitely many rational points on their connecting segment. Extra integrality predicates, disjunctions, or support labels can restore exactness, but are extra structure absent from plain convexification.

### 10.3 Rational abelianization: exactness for regular holonomy iff the group is torsion-free abelian

Let q:G→G_ab⊗Q be rational abelianization. A one-loop regular G-system with monodromy h has a section iff h=1. The transported additive system has a section iff q(h)=0. Hence this transport reflects section existence for every h iff q is injective.

**Theorem 10.2.** The map q is injective iff G is torsion-free abelian.

**Proof.** If q is injective, every commutator is the identity because it maps to zero; so G is abelian. Every finite-order element also maps to zero in a rational vector space, so G is torsion-free. Conversely, in an abelian group the kernel of G→G⊗Q is exactly its torsion subgroup: localization identifies g/1 with zero iff ng=0 for some positive integer n. A torsion-free abelian group therefore injects. ∎

A finite explicit nonabelian witness is S₃. With s=(12), t=(23), the commutator sts⁻¹t⁻¹ is a nonidentity 3-cycle. Its regular action has no fixed point, but its image in the abelianization is the identity. The identity and this commutator give equal additive observations with different section existence.

To separate noncommutativity from torsion, use integer Heisenberg triples with

\[
(a,b,c)(a',b',c')=(a+a',b+b',c+c'+ab').
\]

The identity is (0,0,0), and the inverse is (−a,−b,−c+ab). Associativity follows because the third coordinate of either triple product is c+c′+c″+ab′+ab″+a′b″. For u=(1,0,0) and v=(0,1,0), their commutator is z=(0,0,1), with z^n=(0,0,n). The group is torsion-free: a finite-order triple must have a=b=0 from its first two coordinates and then c=0. Its abelianization forgets c, since commutators are (0,0,ab′−a′b) and these generate every central triple (0,0,c). Thus z gives a torsion-free failure of additive holonomy. One loop is necessary here: a tree with bijective transports and a nonempty root set always has a compatible assignment by tree transport.

No claim is made against noncommutative rational matrix actions. Those do not factor through additive abelianization.

### 10.4 Finite catalogues and ambient consequence: the exact criterion

Let K⊆A be classes of models and Λ a set of laws. Define

\[
\operatorname{cl}_B(\Gamma)=\{\lambda\in\Lambda:
\forall M\in B,\ M\models\Gamma\Rightarrow M\models\lambda\},
\quad B=K,A.
\]

Always cl_A(Γ)⊆cl_K(Γ). The finite-catalog Galois closure can assert more laws because it tests fewer models.

**Theorem 10.3.** The following are equivalent:

1. cl_K(Γ)=cl_A(Γ) for every Γ⊆Λ.
2. Whenever M∈A satisfies Γ and fails λ, some N∈K satisfies Γ and fails λ.
3. For every M∈A and λ∉Th_Λ(M), some N∈K satisfies Th_Λ(M)⊆Th_Λ(N) and λ∉Th_Λ(N).

**Proof.** Negating membership in either consequence set gives (2), proving its equivalence with (1). Apply (2) with Γ=Th_Λ(M) to obtain (3). Conversely an ambient countermodel of Γ has Γ⊆Th_Λ(M), so the N from (3) is the countermodel required by (2). ∎

Condition (2) is the exact extra hypothesis, not merely a sufficient slogan about compactness. For a fixed Γ it only needs to hold at that Γ.

Three finiteness statements specify when verification can be reduced:

1. If Λ is finite, choose one model for each realized truth profile, or one countermodel for each realized pattern Γ∪{¬λ}. There are finitely many patterns, so the resulting finite catalogue is complete for Λ. Its representatives are finite models only if the relevant patterns admit finite models.
2. If K is finite, its consequence is finitary even for infinite Λ. If λ∈cl_K(Γ), select for each N∈K failing λ one premise in Γ it fails. The finitely many selected premises already entail λ over K. Consequently equality with ambient consequence on all finite premise sets implies equality on all premise sets for finite K.
3. A finite-countermodel property for finite queries justifies using the class of all finite models for those queries. It does not supply a single finite catalogue. Ambient compactness reduces entailments to finite premises; it does not insert absent countermodels into K.

A uniform finite-catalog obstruction uses groups. For any nonempty finite catalogue of finite groups, let N be the least common multiple of all their element orders. Every catalogue group satisfies x^N=1. The cyclic group C_{N+1} fails that identity at a generator. Hence no finite catalogue of finite groups has the full equational consequence of all finite groups, or of all groups. The empty catalogue makes every law vacuously true and is likewise incomplete.

Even agreement on unconditional laws is insufficient for premise-relative consequence. Let K={C₆} and let A be all groups satisfying every identity of C₆. They agree on unconditional identities by definition. The subgroup C₂ belongs to A by term preservation. For Γ={x²=1}, no member of K satisfies Γ, so K entails x=1 vacuously. C₂ satisfies Γ and fails x=1. The exact countermodel criterion captures this failure.

## 11. Exact coupling criteria, and why “only boundary” does not follow

### 11.1 Cartesian independence is rectangularity

Let C⊆X×Y be the joint feasible-pair relation. Its two projections describe locally extendible states.

**Theorem 11.1.** The equality C=π_X(C)×π_Y(C) holds iff

\[
(x,y),(x',y')\in C\quad\Longrightarrow\quad(x,y')\in C. \tag{11.1}
\]

**Proof.** A product satisfies the implication. Conversely, if x and y lie in the respective projections, choose (x,a)∈C and (b,y)∈C; (11.1) gives (x,y)∈C. If C is empty, both sides of the desired equality are empty. ∎

For predetermined local solution sets R₁ and R₂, full independence requires C=R₁×R₂, including that all locally feasible states remain extendible. Equality only of nonemptiness is weaker than equality of solution sets.

For deterministic interface maps p:X→I and q:Y→I, equality coupling is X×_I Y. It is feasible iff im(p)∩im(q) is nonempty. If X,Y are nonempty, this pullback is the full Cartesian product iff both maps are constant at the same value. To prove the latter, fix any y and use p(x)=q(y) for every x, then fix any x for the analogous statement about q. Two singleton local solution sets assigned different interface values give the smallest mismatch example.

### 11.2 A deterministic equality cospan has an exact expressibility condition

**Theorem 11.2.** A relation C⊆X×Y can be written

\[
xCy\iff p(x)=q(y)
\]

for some set I and functions p:X→I, q:Y→I iff C is difunctional:

\[
xCy,\quad x'Cy,\quad x'Cy'\quad\Longrightarrow\quad xCy'. \tag{11.2}
\]

**Proof.** Equality of interface values gives (11.2) by transitivity. Conversely form the bipartite graph with vertex sets X and Y and edges C. By (11.2), every alternating path from an X-vertex to a Y-vertex can be shortened by two edges until it becomes an edge. Thus each connected component having an edge is a complete bipartite graph. Assign it one interface value. Assign every isolated vertex its own distinct private value, different from every value on the other side. Two vertices from opposite sides have the same value exactly when they form an edge of C. ∎

For C={(0,0),(1,0),(1,1)}, the three premises of (11.2) hold with x=0,x′=1,y=0,y′=1, but (0,1)∉C. Therefore no deterministic equality cospan on these unchanged local state sets expresses this coupling. A relational interface, an additional witness state, or a richer joint theory is required. Calling every arbitrary relation a boundary pullback without such changes would also overclaim unification.

When interface maps preserve native operations, their pullback is itself the interior algebraic limit of Theorem 7.1. A pullback is therefore not intrinsically “boundary only.” What matters is whether it is performed on native states and operations or only on external receipts.

### 11.3 Commuting tensor extension is a different question

Let T and U be finitary algebraic theories, and give one set X both a T-structure and a U-structure. Their tensor is presented by the two signatures and their equations, together with every interchange equation

\[
f(g(x_{11},\ldots,x_{1n}),\ldots,g(x_{m1},\ldots,x_{mn}))
=
g(f(x_{11},\ldots,x_{m1}),\ldots,f(x_{1n},\ldots,x_{mn})). \tag{11.3}
\]

Here f is m-ary from T, g is n-ary from U, and nullary operations are included. This is the tensor convention in [7].

**Theorem 11.3.** The specified pair of structures extends to a model of T⊗U iff (11.3) holds for all basic-operation pairs. Checking those pairs suffices for all term-operation pairs.

**Proof.** Necessity follows from the defining equations. For sufficiency, extend the two interpretations to their union signature. Their individual equations already hold. To prove interchange for terms, induct on a term built by a basic operation from smaller terms: move the operation of the other theory through each smaller term using the induction hypotheses, then through the outer basic operation using its interchange equation. Projections commute with every operation; constants use the nullary case. Repeating the induction in the second theory proves all term interchanges. The union interpretation therefore satisfies the tensor presentation. ∎

The tensor as an algebraic theory exists; the obstruction is to extension of a specified pair, or to a conservative embedding preserving the intended structures. It is not nonexistence of the formal tensor.

**Eckmann–Hilton witness.** If two monoid multiplications * and ∘ with respective units e,u satisfy interchange, substituting (a,b,c,d)=(e,u,u,e) into

\[
(a*b)\circ(c*d)=(a\circ c)*(b\circ d)
\]

gives u=e. Then

\[
a\circ b=(a*e)\circ(e*b)=(a\circ e)*(e\circ b)=a*b,
\]

and

\[
a\circ b=(e*a)\circ(b*e)=(e\circ b)*(a\circ e)=b*a.
\]

Thus the two operations agree and are commutative. Conversely one commutative monoid operation used twice satisfies interchange.

A minimal finite noncommutative unital monoid is {e,a,b}, with e the two-sided identity and xy=x for x,y∈{a,b}. Associativity follows because a product is its first nonidentity factor, or e if there is none. Yet ab=a and ba=b. Using this multiplication for both structures satisfies the two monoid theories and fails their tensor equations. No two-element unital monoid can be noncommutative: the only product not forced by the identity is the square of the sole nonidentity element. This is a minimal finite witness to nonconservative commuting unification.

Cartesian structure alone imposes no such collapse: groups, including nonabelian groups, admit Cartesian products with coordinatewise multiplication. Interchange between two multiplications on one set is the additional hypothesis.

### 11.4 Interior combinations remain available beyond a tensor

Take two signatures agreeing on an explicitly specified common signature I. A model of their union equations is exactly a pair of models with literally equal I-reducts; homomorphisms are exactly the compatible pairs of homomorphisms. Restriction gives one direction, and interpreting each symbol by its specified interpretation gives the inverse. Agreement on I makes this well-defined. Thus the model category is the strict pullback over the common-reduct category. If reducts are identified only up to isomorphism, record that isomorphism in the corresponding descent category.

This construction supplies a joint interior theory without imposing every interchange equation. Mixed laws can then be added explicitly and checked by the same realization machinery. Theorems 11.1, 11.2, and 11.3 are exact criteria for three specified constructions; they do not support a universal dichotomy between a commuting tensor and an external boundary wrapper.

## 12. Why a universal effective finite-dual principle is impossible

**Theorem 12.1.** Let D be a decidable set of finite instance encodings (or all finite strings), with invalid encodings rejected. For exact feasibility χ on D, a sound and complete finite-string negative-certificate relation V(i,c), with V total and computable, exists iff the infeasible instances form a recursively enumerable set. If feasible instances are also recursively enumerable, such a verifier exists iff feasibility is decidable.

**Proof.** Given V, enumerate finite strings and test them; acceptance semidecides infeasibility. Conversely, if a machine semidecides infeasibility, let c encode a step bound and accept precisely when simulation for that many steps accepts. This is total and supplies a certificate for every infeasible instance. If both sides are semidecidable, dovetail their machines: precisely one eventually accepts, deciding feasibility. A decidable problem plainly has verifiers for both outcomes. ∎

There is no size or complexity restriction in this theorem. Allowing very long certificates does not remove it.

For a direct counterexample, encode a program P and let its realizations be natural numbers t for which P halts within t steps. Validity of a proposed t is decidable. Realizability is halting. If every failure had a finite, uniformly checkable negative certificate, Theorem 12.1 would decide halting.

For completeness, suppose H(p,x) decides whether p halts on x. Construct D(n) to loop if H(n,n) answers “halts” and to halt otherwise. At its own code d, either answer of H(d,d) contradicts D's behavior. Therefore H cannot exist. This is the effective diagonal obstruction; [8] is Turing's original source.

The counterexample fits finite descriptions with computable infinite candidate sets. It does not forbid complete finite certificates for the four decidable restricted regimes, for explicitly enumerated finite structures, or for another class whose complement is recursively enumerable. The precise restriction concerns effectiveness and admitted semantics, not infinity alone.

A universally expressive proof language can move the burden to an axiomatized background theory, but cannot evade this statement while retaining a sound, total computable verifier and completeness for every negative instance of the halting encoding. An unrestricted semantic predicate is not an executable certificate system.

## 13. What the executable fragment proves

The schema specifies finite sorted structures, explicit relations, exact rational expressions, finite candidate maps, coherent normalizers, polarities, Chu maps, and observation quotients. One mechanism generates every homomorphism constraint and enumerates its finite assignment set. The independent checker re-establishes the same mathematical claims without importing the engine.

The finite assignment alternative is Theorem 4.2. Operation preservation and section equations establish concrete realization lifts; Theorem 3.1 explains their exact-image contract. Normalizer checks instantiate Theorem 2.1. Galois computations and Chu equations instantiate Theorems 4.1 and 6.1. Equality of observations with different computed feasibility values instantiates Theorem 8.1. Compatibility equations are ordinary constraints on the native state variables, so gluing is executed before the verdict.

An input axiom is checked on its entire declared finite variable domain. A closed arithmetic certificate is checked exactly. Neither is treated as a free declaration of truth. By contrast, an explicit primitive relation table specifies that finite relation; proving that it equals an intended infinite geometric predicate is an external instantiation bridge, documented in §9. Renaming a primitive table to “convexity” or “holonomy” has no effect on the kernel and supplies no geometric theorem.

The code is complete for the admitted finite bounds; those bounds and the exact syntax are in SCHEMA.md. It is not a universal optimizer, a solver for arbitrary real or integer formulas, or a decision procedure for intrinsic spatial realizability. The generic finite core supplies reproducible evidence for the architecture and its failure modes. The proofs supply the infinite statements under their explicit hypotheses.

The freeze-and-holdout procedure verifies that the committed interpreter and theorem/schema text are unchanged when a subsequently authored input is processed. A SHA-256 manifest alone proves byte identity relative to a trusted digest, not an externally authenticated timestamp or a proof of the author's mental ignorance. The process record must distinguish first-run success from a rerun after changes; no post-freeze repair may be disguised as attempt one.

## 14. Requirement disposition

| Requested assertion | Exact disposition |
|---|---|
| One domain-independent interior | Supplied by structured satisfaction, native-operation preservation, coherent normalization, and realization lifts; §§1–8 |
| A/L/E/U and active repair | One normalization/lifting predicate plus explicit resource filtration; §1.2 and §2. Infinite admissibility is not inferred from finite reachability |
| Illegal-state exclusion versus exact coverage | Exact if-and-only-if theorem, with relation-reflection condition separated; §3 |
| Four general master theorems | Seven general theorem families, with full proofs; §§2–8 |
| Four contrasting specializations | Exact bridge ledger and corollaries; §9 |
| Finite dual certificates from a bare polarity | False, even for a finite two-state example; §4. Completeness and effective verification must be additional hypotheses |
| Universal effective finite negative certificates | Exact recursive-enumerability criterion and impossibility witness; §12 |
| One additive/convex doctrine loses no integral or nonabelian information | False for specified rationalization/abelianization/convexification; exact criteria and minimal witnesses in §10 |
| Every rational encoding is impossible | False; faithful finite encodings and noncommutative rational matrix actions are counterexamples; §§8 and 10 |
| Finite model catalogue equals ambient consequence | Exactly the countermodel-completeness condition; §10.4. Compactness alone is insufficient |
| Product/tensor or only boundary coupling | False dichotomy. Rectangularity, difunctionality, tensor interchange, and interior signature amalgamation give exact alternatives; §11 |
| Domain-independent executable evidence | Complete finite interpreter and independent checker, with their precise trust boundary; §13 and SCHEMA.md |

No assertion of an unconditional geometric completeness theorem is left implicit. The decisive result is a shared interior calculus with provable transport and combination laws, together with specific closure, information-loss, and effective-completeness boundaries. An all-inclusive claim that those boundaries disappear is refuted, rather than deferred as an open implementation task.

## References

[1] Vaughan Pratt, *Chu Spaces*, Coimbra lecture notes, 1999, Chapter 1, definitions of Chu spaces and Chu transforms. [Author's notes](https://ncatlab.org/nlab/files/Pratt-ChuSpaces.pdf).

[2] David Geiger, *Closed systems of functions and predicates*, Pacific Journal of Mathematics 27 (1968), 95–100. [Original paper](https://msp.org/pjm/1968/27-1/pjm-v27-n1-p08-s.pdf). Used only for the established finite operations/relations correspondence; the needed evaluation proof is supplied in §9.1.

[3] George M. Bergman, *Some frustrating questions on dimensions of products of posets*, §1, definitions and standard examples. [Author's preprint](https://math.berkeley.edu/~gbergman/papers/poset_dim.pdf). The finite construction and lower bound used here are proved in §9.2.

[4] Paul Delatte, *Lecture 6: Farkas' lemma*, Theorem 1 and Lemma 2, 2022. [Author's lecture](https://pauldelatte.github.io/files/L6.pdf). Supplies finite generated cone closedness and the cone separation bridge.

[5] Gábor Pataki and Aleksandr Touzov, *An echelon form of weakly infeasible semidefinite programs and bad projections of the psd cone*, arXiv:2110.11437. [Paper](https://arxiv.org/abs/2110.11437). The 2×2 counterexample used here is proved explicitly in §9.3.

[6] Allen Hatcher, *Algebraic Topology*, §1.3, covering spaces and the action of path lifting on a fiber. [Author's chapter](https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf). The finite graph fixed-point statement is proved directly in §7.

[7] John Power, *Indexed Lawvere theories for local state*, 2011, Definition 3.1 and Theorem 3.2. [Author's institutional copy](https://purehost.bath.ac.uk/ws/portalfiles/portal/267945/Power_CRM-Proc_2011.pdf). Used for the tensor convention; its extension criterion is proved directly in §11.

[8] Alan M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, 1936, §8. [Original paper](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf). The exact verifier criterion and modern halting diagonal used here are proved in §12.

[9] Anthony Hart, *DiagramaticMaximaliism*, commit `8ac6da0`: [framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md), [Q56](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q56.md), [Q83](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q83.md), [Q87](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q87.md), [Q91](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q91.md), [Q92](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q92.md). These sources fix the meanings of absorption, finite-table versus geometric primitives, and prior boundary coupling; copies retrieved through the GitHub connector are included in references/.
