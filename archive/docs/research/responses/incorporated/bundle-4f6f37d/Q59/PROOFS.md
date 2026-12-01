# Q59: compositional soundness and exact scope

## 1. Mathematical contract

This document proves laws of the declared native types, not laws inferred from one input table. The reference semantics are [Q56, §§1–2](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/responses/incorporated/bundle-a91129d/Q56-resolution.md). Spatial measurements use the declared-observation distinction in [Q58, §1](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/responses/incorporated/bundle-a91129d/Q58-resolution.md). The retained compatibility layer is pinned by [the upstream proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/PROOFS.md) and `baseline/UPSTREAM_MANIFEST.json`.

A typed expression `tau` specifies native configurations `W_tau`, an exact decoder `D_tau`, native equality, and fixed exported operations. A structural law `ell` is ambiently absorbed precisely when

\[
\forall c\in W_\tau,\qquad D_\tau(c)\models\ell.
\tag{1}
\]

The universal proof and the source-fidelity equation

\[
D_\tau(c)\cong M|_{\text{retained signature}}
\tag{2}
\]

are different obligations. Native configurations are generated without calling a source associativity, distributivity, or category validator. Equation (2) is checked separately against every retained input operation or relation. Preparation and source binding are external computations; the ambient exclusion claims concern the correctly typed native configurations. This is not a claim that the entire input-to-display computation is native.

The decoded operations and raw exports are fixed. Consequently a valid configuration violating a law rules out an ambient interpretation of that *fixed export*: the interpreter cannot substitute another operation to avoid the witness. This explicitly supplies the binding condition needed to apply Q56's presentation-relative classification.

`A` denotes the universal property (1). `E` denotes an applicable predicate checked externally and accompanied by a valid countercode to universal absorption. Its separate `holds` field records its truth on the supplied input. In particular, `E` with `holds=false` reports a failed predicate; it does not assert that external checking makes that false law true. No local enforcement repertoire is supplied, so `L=[]`. An offline proof calculation is not a local normalizer of configurations: proving that a law already holds on every raw configuration does not move it to class L.

The type schemas are parametric over finite cardinalities. Their countercodes may have a different size from the source input; every ledger states this scope. They must have the same complete compositional schema. A four-element source and a fifteen-element countercode establish a uniform type boundary, not a fixed-four-element boundary. The input parser's eight-element limit, canonicalization trial bound, expression-depth limit, and closure limit are disclosed computational admission limits. They are not new mathematical axioms, and exceeding them supplies no negative mathematical verdict.

### 1.1 Registered predicates

For a homogeneous total binary operation \(f:X^2\to X\), the registry is:

| Identifier | Exact predicate |
|---|---|
| `row_bijective` | For each \(a\), \(b\mapsto f(a,b)\) is a bijection \(X\to X\). |
| `column_bijective` | For each \(b\), \(a\mapsto f(a,b)\) is a bijection \(X\to X\). |
| `idempotent` | \(f(a,a)=a\). |
| `commutative` | \(f(a,b)=f(b,a)\). |
| `associative` | \(f(f(a,b),c)=f(a,f(b,c))\). |
| `left_self_distributive` | \(f(a,f(b,c))=f(f(a,b),f(a,c))\). |
| `right_self_distributive` | \(f(f(a,b),c)=f(f(a,c),f(b,c))\). |
| `two_sided_identity` | \(\exists e\ \forall a:\ f(e,a)=f(a,e)=a\). |

Universal quantifiers over the displayed variables are implicit. The last property is not an equational or universal Horn sentence; it is nevertheless an exact finite predicate in the registry. For a heterogeneous pairing \(A\times B\to C\), only the two translation-bijection predicates are applicable. Equal cardinalities do not identify distinct sorts and do not license diagonal or distributivity expressions across those sorts.

For a typed partial composition \(\mu(f,g)=g\circ f\), the registry is `composable_domain`, `endpoint_output`, `associative`, and, when identity arrows are designated, `identities`. `composable_domain` means definedness **iff** \(t(f)=s(g)\). Associativity is quantified over composable triples. Undefinedness is not an arrow value.

## 2. Matching, fixed-point, and opposite rules

### Theorem 1: deletion digits define exactly a permutation

Start with the list of `n` unused boundary tokens. Digit `d_j` has range `0 <= d_j < n-j` and removes precisely that indexed token. After `j` steps exactly `n-j` distinct tokens remain. Induction proves every token is selected once, so the decoded map is bijective. Conversely, deleting the successive values of any permutation gives its unique digit sequence.

An indexed family of such matchings defines \(f(a,b)=P_a(b)\). It therefore absorbs row bijectivity. The number of row indices may differ from the matching degree, so this constructor also represents heterogeneous families of bijections.

### Theorem 2: insertion of a fixed point

Choose a permutation of \(X\setminus\{a\}\), transport it to that complement, and set \(P_a(a)=a\). The two domain pieces have disjoint image sets. Thus the resulting map is a permutation fixing \(a\). A homogeneous family with this construction in row \(a\) absorbs row bijectivity and idempotence jointly. There is no independent writable diagonal entry.

### Theorem 3: opposite transport

For \(f^{\mathrm{op}}(a,b)=f(b,a)\), row and column bijectivity exchange, and left and right self-distributivity exchange. Idempotence, commutativity, associativity, and existence of a two-sided identity are invariant. Substitute the definition into each formula; for example, left self-distributivity of \(f^{\mathrm{op}}\) is right self-distributivity of \(f\) with the variable order reversed. This transports both proofs and countercodes.

### Exact base profiles

| Uniform type schema | Absorbed predicates | External predicates |
|---|---|---|
| `matching_family` | Row bijectivity | The other seven homogeneous predicates |
| `pointed_matching_family` | Row bijectivity, idempotence | The other six |
| `conjugation` | Row bijectivity, idempotence, left self-distributivity | The other five |
| `opposite:schema` | Opposite transport of the child's A set | Opposite transport of the child's E set |

The positive conjugation proof is in §4. The countercodes in §7 prove that these lists are exact for the registry. No extra registered law is silently treated as external without a witness.

## 3. A complete Horn decision theorem for matching families

The language has one homogeneous binary operation, variables, equality, and clauses

\[
\forall\vec x:\quad
\bigwedge_{i=1}^m s_i=t_i\ \Longrightarrow\ s=t.
\tag{3}
\]

This section gives a complete decision procedure, not just a sound finite search. It does not assert completeness for additional relation symbols, coupled operations, or stronger conjugation/overlay subtypes.

### 3.1 Finite derivation

Let \(U\) be the finite set of all syntactic subterms of (3). Each application subterm \(c=f(a,b)\) gives a triple \((a,b,c)\). Begin with the equivalence relation generated by the premises. Close it under the following rules:

\[
\begin{array}{ll}
\text{Functionality:}&a\sim a',\ b\sim b',\ (a,b,c),(a',b',c')
\ \Longrightarrow\ c\sim c',\\[2mm]
\text{Row injectivity:}&a\sim a',\ c\sim c',\ (a,b,c),(a',b',c')
\ \Longrightarrow\ b\sim b'.
\end{array}
\tag{4}
\]

For the pointed type, also add the diagonal triple \((u,u,u)\) for **every** \(u\in U\), including variables appearing only in the conclusion. These are consequences of idempotence. Since every successful closure step decreases the number of equivalence classes, saturation terminates after at most \(|U|-1\) merges.

### Theorem 4: complete finite-model alternative

Clause (3) holds in every finite matching family, respectively every finite pointed matching family, **iff** its conclusion subterms become equivalent under (4), respectively (4) with the diagonal triples.

**Soundness.** Under any assignment satisfying the premises, initially equivalent subterms have equal values. Functionality preserves this property. So does row injectivity, because each decoded row is a bijection. The added diagonal triples are correct in the pointed case. Induction on the merge derivation proves the conclusion whenever its terms merge.

**Completeness and countercode construction.** Suppose the conclusion terms remain distinct. Let \(X=U/{\sim}\). A triple prescribes

\[
P_{[a]}([b])=[c].
\]

Functionality closure makes each prescribed row single-valued. Row-injectivity closure makes it a partial injection. In the pointed case, the diagonal triples prescribe \(P_x(x)=x\) for every \(x\in X\). A finite partial injection \(D\to I\) on \(X\) has equal-size complements \(X\setminus D\) and \(X\setminus I\); pair those complements bijectively. This extends every row to a full permutation, retaining all specified values and all fixed points.

Assign each variable \(v\) the class \([v]\). Structural induction on the original terms gives value \([u]\) to each subterm \(u\). Every premise therefore holds, but the conclusion fails. The model has at most \(|U|\) elements and is encoded entirely by `family`, `matching`, and, where applicable, `fix`. ∎

`horn.py` implements this algorithm without importing the synthesizer. `verify(clause,result)` replays each premise/functionality/injectivity merge or independently decodes the returned matching countercode and evaluates the original terms. Its JSON term grammar is a variable string or `[left,right]`; a clause has exactly `premises` and `conclusion`.

### Corollary 4.1: exact equational fragments

For unrestricted matching families, an equation without premises holds universally exactly when its two binary trees are syntactically identical. A finite set of distinct subterms can be assigned distinct values; its prescribed rows are partial injections and can be completed as above.

For pointed families, the exact equational theory is generated by idempotence. Normalize recursively by replacing a node \(f(u,u)\) by \(u\) after normalizing its children. If the two normal forms differ, assign distinct values to their distinct subterms, prescribe \(P_a(a)=a\), and prescribe \(P_a(b)=f(a,b)\) for the remaining normal-form application nodes. These prescriptions are partial injections: different right arguments produce different application trees, and such a tree is not its proper left subtree. Completion gives a finite pointed countermodel. Equal normal forms are equal in every idempotent algebra by the defining reductions.

## 4. Conjugacy saturation and its complete equational theory

### 4.1 Constructor and saturation theorem

Let \(S\) be a nonempty finite set of distinct permutations of a nonempty finite token set. Write \(H=\langle S\rangle\). The constructor starts with \(S\) and repeatedly conjugates already obtained permutations by a seed or its inverse. Its result is exactly

\[
K=\{hsh^{-1}:h\in H,\ s\in S\}.
\tag{5}
\]

Every finite word in seeds and their inverses acts by a sequence of these conjugations, proving that the worklist reaches every member of (5). Conversely every worklist step preserves that form. Every member of \(K\) belongs to \(H\); conjugation by any member of \(K\), and by its inverse, preserves \(K\). Thus the native operation

\[
p\triangleright q=pqp^{-1}
\tag{6}
\]

is defined on every pair. Equality is equality of permutations at every token. No source binary-operation table is a constructor parameter.

### Theorem 5: three simultaneous universal laws

Every such configuration has bijective rows, is idempotent, and is left self-distributive.

**Proof.** Conjugation by \(p^{-1}\) is inverse to conjugation by \(p\), and both preserve \(K\). Also \(ppp^{-1}=p\). Finally both

\[
p\triangleright(q\triangleright r)
\quad\text{and}\quad
(p\triangleright q)\triangleright(p\triangleright r)
\]

evaluate to \(pqrq^{-1}p^{-1}\) by composition and inverse cancellation. All equalities are literal permutation equalities, so the proof applies to arbitrary seeds. ∎

The condition for a translation embedding is precise. If \(L_a(b)=f(a,b)\) are distinct permutations and

\[
L_{f(a,b)}=L_aL_bL_a^{-1},
\tag{7}
\]

then the translation map is injective and respects (6). The image is closed under conjugation by its members, and finiteness gives closure under inverse conjugation as well. Its seed saturation has no extra permutations. The encoder independently verifies these exact decoded values. The tetrahedral example satisfies this condition. Arbitrary racks can have equal translations; no faithful embedding of every rack is claimed.

### 4.2 Group-word translation

Translate each variable to a formal generator and each operation to conjugation:

\[
W(x)=x,\qquad W(t\triangleright u)=W(t)W(u)W(t)^{-1}.
\tag{8}
\]

Cancel adjacent inverse letters with a stack. A cancellation preserves evaluation under every permutation assignment.

### Theorem 6: complete equations of the unbounded finite constructor

An equation \(s=t\) holds in every finite conjugacy-saturated permutation algebra **iff** the word \(W(s)W(t)^{-1}\) reduces to the empty word. If it does not, a finite permutation countercode can be constructed.

**Positive direction.** Every cancellation is a group identity of permutations; an empty difference gives equal evaluated permutations.

**Constructive negative direction.** Let the reduced nonempty difference have length \(k\). Use vertices \(0,1,\ldots,k\). Read its letters from right to left because function products act rightmost first. At step \(i\), a positive letter \(x\) prescribes \(P_x(i)=i+1\); a negative letter \(x^{-1}\) prescribes \(P_x(i+1)=i\).

For a fixed generator, two different outputs at one prescribed input would require adjacent letters \(x^{-1},x\); two different inputs with the same prescribed output would require adjacent letters \(x,x^{-1}\). Both are excluded by reduction. Nonadjacent path vertices are distinct. Each generator's prescriptions therefore define a partial injection. Extend it to a permutation by pairing unused inputs and outputs.

Under these permutations the difference word sends \(0\) to \(k\), so it is not the identity. The evaluated sides are consequently distinct permutations. Deduplicate the variable permutations into seeds and take their conjugacy saturation. Variable values belong to this finite set, all term values remain in it, and the equation still fails. This supplies a native countercode. ∎

`conjugation_equations.py` implements (8), free reduction, the path construction, saturation, and independent result verification, using only the standard library. Before constructing a potentially large path witness, it tries all assignments to permutations of degree two and three when there are at most four variables. This finite optimization can shorten a countercode; the proof of completeness is the path construction. An optional saturation limit raises `ResourceLimitError`; the CLI reports `decision: null` and exits with status 2. It does not turn resource exhaustion into a validity or invalidity answer.

The theorem concerns the mathematical constructor at all finite sizes. A runtime limit such as 4096 saturated records does not redefine that theorem. If instead one deliberately restricted the mathematical model class to at most 4096 elements, it would have additional identities, for example a common finite exponent for every row permutation. Such a different model class is not silently substituted here.

### 4.3 Exact general Horn reduction, without an unsupported decision claim

Apply (8) to every term of a Horn clause. Validity in all finite conjugacy-saturated permutation algebras is equivalent to validity of the translated implication for every finite group and every assignment of its generators. One direction follows because the native permutations generate a finite group; the saturated set itself need not be closed under group multiplication. For the converse, represent any finite group by its left regular permutations and conjugacy-saturate the finitely many assigned values. The original Horn counterassignment is retained.

This is an exact semantic reduction. The implementation does not claim a complete decision procedure for unrestricted Horn implications over finite groups or for all composed native types. Finite counterexamples can be enumerated and checked; a finite unsuccessful search is not a proof of universal validity. The complete Horn algorithm promised and implemented here is Theorem 4's matching-family fragment.

## 5. Pullbacks, typed choices, and finite-function categories

### Theorem 7: endpoint pullback and dependent output typing

A quiver gives finite vertex and arrow sets with maps \(s,t:M\to O\). The input domain is constructed as

\[
M\times_O M=\{(a,b):t(a)=s(b)\}.
\]

For each such pair, the only output parameters are local indices into

\[
\operatorname{Hom}(s(a),t(b)).
\]

If that set is empty there is no well-formed selection. No parameter exists for a noncomposable pair. Thus every configuration has exact composable-domain definedness and correct output endpoints.

`mark_units` selects one loop at each vertex but imposes no identity equation. `erase_units` removes the output parameter for a pair having a designated identity as one argument and derives the other argument as its output. If both are designated identities, composability forces them to be the same selected loop, so the two derivations agree. Identities are therefore absorbed. This is an ambient missing-parameter construction, not a process repairing an independently writable invalid output.

Arbitrary remaining choices need not be associative; §7 supplies complete countercodes.

### Theorem 8: finite-function closure is a category

At vertex \(A\), choose a nonempty finite token set \(X_A\). A morphism is the record

\[
(A,B,f),\qquad f:X_A\to X_B.
\]

Different endpoint vertices distinguish records even when their value tuples agree. Begin with arbitrary typed total function records, insert every identity function, and saturate under literal function composition. A composition exists exactly when the intermediate vertex agrees. The maximum possible number of records is

\[
\sum_{A,B}|X_B|^{|X_A|},
\]

so saturation terminates. The worklist processes each newly obtained record with every already known record in both composable orders; every pair of final records is consequently processed once both are present.

Identity functions are units. For any composable \(f,g,h\), both associations send a source token \(x\) to \(h(g(f(x)))\). Their endpoint vertices also agree, hence the records are equal. This proves all four category predicates simultaneously for every configuration, independently of any source table.

### Theorem 9: every finite category has a faithful native encoding

For a finite category \(C\), put

\[
X_A=\{h\in\operatorname{Mor}(C):t(h)=A\},
\qquad J(f)(h)=f\circ h\quad(f:A\to B).
\]

Each set is nonempty because it has \(1_A\). Endpoint typing makes \(J(f):X_A\to X_B\) total. Identities give \(J(1_A)=\operatorname{id}\), and associativity gives \(J(g\circ f)=J(g)\circ J(f)\). For equal-endpoint arrows,

\[
J(f)=J(g)\Longrightarrow f=J(f)(1_A)=J(g)(1_A)=g.
\]

Other endpoint pairs are distinguished by their vertex fields. Thus the map on all arrows is injective. Its image already has identities and is closed under composition; seeding it with every source arrow makes the saturated result exactly that image. Reindexing provides an isomorphism to the given finite category. This does not claim that every function between the token sets is a source arrow; the target is the generated subcategory.

Constructing these maps reads source composition entries and is external preparation. Source binding checks the source map, target map, every partial composition entry, and any retained identity-map symbol. The native well-formedness predicate itself contains no category-law test.

### 5.1 Category equational boundary

For well-typed formal arrow expressions formed by composition and identity, normalization removes identity arrows and flattens parenthesization into a path word. Equal path words give equal arrows in every category. Conversely, two distinct path words are separated by a finite category: retain all paths of length at most \(N\), where \(N\) bounds the two word lengths, and add a distinct zero arrow for every ordered vertex pair. Compose paths by concatenation while length stays at most \(N\); every longer product, and every product with a zero arrow, is the appropriate zero. Total length shows associativity, and empty paths give identities. Both specified words retain their distinct nonzero paths. Theorem 9 then gives a finite-function countercode.

Hence the ordinary well-typed equational theory of finite-function category composition is exactly the path-word theory of the category axioms. Arbitrary additional Horn premises between paths are a different problem. Since every finite category is represented, the exact general semantic scope is validity in all finite categories, not a promise that the finite registry decides every such implication.

Path concatenation alone would not have encoded an arbitrary supplied category: its one-edge arrow \(g\circ f\) can differ from the path \([f,g]\). The regular function construction proves the missing faithful equality. Equal *endpoints* alone never establish equality of parallel arrows.

## 6. Composition rules

### 6.1 Overlay as a pullback of exact interpretations

For operation types \(C,D\) with the same finite input and output signature, define

\[
\operatorname{Overlay}(C,D)
=\{(c,d):D_C(c)=D_D(d)\}.
\tag{9}
\]

Equality in (9) is equality of the entire native finite operation, not equality of an answer bit or a source-law verdict. The decoder returns that single operation. A law absorbed by either projection is therefore absorbed by the overlay. Both projections use the same operation interpretation, which is the coherence condition required by Q56.

External status does not propagate by taking a union. A countercode must belong to (9), satisfy both complete projection syntaxes, and falsify the declared law. The executable builds each proposed witness in both child schemas, checks their decoded equality, then evaluates the failed law. It refuses an overlay ledger if a required witness is absent. It does not promote the law to A because a finite witness search failed.

The search overlays the six basic orientation/type productions in pairs only when their A sets are incomparable. For a tetrahedral operation all six exist and the nine cross-orientation pairs exist. The strongest overlay absorbs row bijectivity, column bijectivity, idempotence, and both self-distributive identities. Associativity, commutativity, and a two-sided identity remain external with witnesses valid in that entire overlay.

### 6.2 Products, transport, and algebraic pullbacks

For total algebras of the same signature, coordinatewise products satisfy

\[
t^{A\times B}((a_i,b_i)_i)=(t^A(a_i)_i,t^B(b_i)_i)
\]

by term induction. Thus equations and universal Horn implications are preserved when each factor satisfies them. A true Horn premise in the product is true in every coordinate, so each coordinate satisfies the conclusion. Transport through a bijection preserves every formula by transporting variable assignments.

For homomorphisms \(p:A\to C\), \(q:B\to C\), the equality set \(\{(a,b):p(a)=q(b)\}\) is closed under the operations. When it is nonempty in every required sort, it is a subalgebra of the product. Restricting to a subalgebra preserves universal Horn formulas; this proves the algebraic pullback rule. An empty equality set does not supply a realization of a required nonempty source sort. This rule is distinct from the endpoint pullback used merely as a partial-operation domain.

A product's projection kernels are congruences, and its paired coordinate projection is bijective onto the entire product. A product detector must prove surjectivity onto that entire product; injectivity into it is insufficient. An equational counterexample in one factor lifts through a product with any nonempty other factor. A Horn counterexample additionally needs an assignment satisfying all premises in every other factor.

Partial operations require an explicit definedness induction. Neither the total-algebra theorem nor equation-only reasoning silently proves strong definedness saturation.

### 6.3 Quotients and dependent fibers

Let \(\pi:A\to Q\) be a finite partition map. Selecting the source output only from

\[
\pi^{-1}(q(\pi(a_1),\ldots,\pi(a_k)))
\]

forces \(\pi(f(\vec a))=q(\pi(\vec a))\). There is no independently writable source output outside that fiber. This absorbs compatibility with the selected quotient, not arbitrary algebraic laws of the quotient lifted back to the source.

Genuine homomorphic quotients preserve equations by lifting assignments to representatives. They do not preserve arbitrary Horn implications. For example, on \(\{0,1,2\}\) let \(u=(0,2,1)\) and \(c=0\). The implication \(u(x)=x\Rightarrow x=c\) holds, but fails after quotienting by \(\{\{0\},\{1,2\}\}\), where both classes are fixed. Finite total row/column bijectivity is an exception: each induced translation is surjective, hence bijective on the finite quotient.

### 6.4 Orders, masks, and generated incidences

Edges strictly increasing an integer height cannot form a directed cycle. Reflexive reachability is reflexive by the empty path, transitive by concatenation, and antisymmetric by acyclicity. Inclusion is a partial order on finite sets; pairwise distinct masks transfer antisymmetry to their indices.

For generators \(G_U\), the definition \(R(x,U)\iff\exists g\in G_U:g\le x\) is upward closed by transitivity. Precomposition by a partition map retains each original point as an index and makes equal partition classes have equal incidence rows. It does not establish that the displayed columns form a topology or that the native order equals the incidence row-inclusion order; those are separate predicates.

For equality/order Horn clauses involving only variables, the partial-order fragment also has a finite countermodel construction: first quotient the variables by premise equalities; then take reflexive transitive closure of the induced premise order pairs; finally identify mutually reachable classes. The result is a finite quotient poset. A demanded order pair or equality not implied by this closure fails there. This statement concerns that precise relational fragment, not arbitrary logic over orders.

## 7. Explicit countercode theorems for the registry

All tables below use row-first application. Each complete table is converted to a native term and decoded again before it can certify an E entry.

### 7.1 Matching and pointed matching

The free matching type admits these tables:

\[
T_0=((0,1),(0,1)),\quad
T_1=((0,1),(1,0)),\quad
T_2=((1,0),(1,0)).
\]

`T0` fails column bijectivity, commutativity, and existence of a two-sided identity. `T1` fails idempotence and both self-distributive laws; for example left distributivity at \((1,0,0)\) compares 1 with 0. `T2` fails associativity: at \((0,0,0)\) its sides are 1 and 0. Thus every registered non-A predicate has a valid countercode.

The pointed type admits

\[
P=((0,1,2),(2,1,0),(1,0,2)).
\]

All rows are permutations and every diagonal entry is fixed. It fails all six remaining predicates. Associativity fails at \((1,0,0)\), with values 1 and 2; left distributivity at \((1,0,1)\), with 1 and 0; right distributivity at \((0,1,2)\), with 0 and 1. Column 1 repeats 1. The pair \((0,1)\) violates commutativity. The only identity row is row 0, but column 0 is not the identity map. Opposite transport supplies all corresponding opposite witnesses.

### 7.2 Conjugation

Use the seed permutations

\[
C=((0,1,2,3),(0,1,3,2),(0,3,2,1),(0,2,1,3)).
\]

Their saturation is exactly the identity and the three transpositions on \(\{1,2,3\}\). Their native conjugation table is `C` itself. Column 0 is constant. Commutativity fails at \((0,1)\). Associativity at \((1,1,2)\) gives 3 versus 2. Right distributivity at \((0,1,2)\) gives 3 versus 1. There is no two-sided identity.

More generally, a row-bijective idempotent operation on more than one element has no right identity: \(f(a,e)=a=f(a,a)\) and row injectivity force \(e=a\) for every \(a\). The E entry for positive identity existence therefore does not mean that its negation is unknown.

Within a conjugation algebra, associativity holds exactly when every two native permutations commute. Substituting \((p,p,q)\) into associativity gives \(C_p(q)=C_p^2(q)\); invertibility gives \(q=C_p(q)\). Conversely pairwise commuting permutations give the associative right-projection operation.

### 7.3 Endpoint choices

All arrows in these witnesses are loops at a single vertex. For marked choices designate arrow 0. The two-element constant-zero table violates identities. The table \(((0,0),(1,0))\) violates associativity at \((1,0,1)\), with values 0 and 1. It is valid for the marked and unmarked free-choice types.

For unit-erasing choices use

\[
U=((0,1,2),(1,1,0),(2,0,0)).
\]

Arrow 0 is a two-sided identity, but associativity at \((1,1,2)\) gives 0 versus 1. Hence the only extra unit-erasure law is the explicitly proved identity law. Finite-function closure has no E entry in the category registry because all four predicates are universally absorbed.

On the split-retraction frame itself, changing only \(e\circ e=e\) to \(e\circ e=1_A\) retains endpoints and units but breaks associativity at the composable sequence \((r,i,e)\). This is a countercode for the choice type, not for finite-function closure.

### 7.4 Whole-overlay witnesses

The input-independent pool in `finite_witness_tables` has:

1. The four-element tetrahedral table: Latin, idempotent, both self-distributive laws, but noncommutative, nonassociative, and without a two-sided identity.
2. The five-element idempotent Latin table
   \[
   ((0,2,1,4,3),(3,1,4,2,0),(4,3,2,0,1),(1,4,0,3,2),(2,0,3,1,4)),
   \]
   failing left distributivity at \((1,0,2)\), with 1 versus 2, and right distributivity at \((0,1,2)\), with 2 versus 0.
3. The fifteen-element operation on \((x,a)\in\mathbb Z/3\times\mathbb Z/5\), indexed by \(5x+a\),
   \[
   (x,a)*(y,b)=(2y-x,\ -a+\mu(x-y)b),\qquad
   \mu(0)=2,\quad\mu(1)=\mu(2)=-1.
   \]
   It is an idempotent Latin operation with right self-distributivity. Its left distributivity fails at indices \((0,1,5)\), giving 6 versus 8. The transpose supplies a left-distributive countercode to right distributivity; at \((0,5,1)\) the values are 9 and 7.
4. All row-permutation tables of sizes two and three, and their transposes.

These are finite configurations, not input-routing cases. Their complete tables and translation embeddings are recomputed, and an overlay witness is accepted only after both projection encoders succeed and the whole native term decodes to the same operation. In particular, the fifteen-element witness is not justified merely by testing its source table: successful conjugation encoding plus Theorem 5 establishes the positive law on its native projection, while the explicit unequal values refute the other law.

### Theorem 10: exact registered-law classification

For every emitted new native ledger, every A entry is true on every configuration of its complete schema, and every E entry has a configuration of that same complete schema violating it. Therefore its A set is exactly the universally true subset of the applicable registry; neither false positive nor false negative is left within that registry.

**Proof.** Theorems 1–9 and opposite/overlay rules prove every A entry by induction on the expression. Sections 7.1–7.4 supply complete E witnesses. The verifier independently checks every witness's full syntax, schema, and failed predicate. An unaccounted external entry makes the candidate uncertified; failure to find a witness cannot supply an A proof. ∎

This theorem is about the registry, not all possible sentences. Theorems 4 and 6 give the additional exact infinite-language fragments. Arbitrary further Horn claims retain their explicit finite-model meaning and are not automatically assigned a verdict.

## 8. Transparent compatibility expansion

The compiler in `expansion.py` lowers the pinned native types to the primitive expressions listed in `VOCABULARY.md`. Its interpreter has no legacy-template case. The raw template name is used only by the compatibility compiler that constructs the explicit expression.

Unordered addresses force commutativity because reversing the arguments selects the same stored parameter. Coordinate tensor and bijective transport force both coordinate-kernel congruences and factor independence. Dependent output fibers force the specified quotient compatibility. Ranked reachability and distinct-mask inclusion force partial orders; upper generation forces upward incidence. Mirrored strict pair addresses force symmetry and the chosen diagonal. Injective bit coordinates give Hamming distance, and Hamming-one adjacency is bipartite because every edge flips bit-sum parity. Arbitrary bit subsets need not be connected or isometric to their adjacency shortest-path metric; a full cube has both properties by flipping the differing bits successively.

Mirrored positive distances need not satisfy the triangle inequality: distances 1, 1, and 3 on three distinct points are a counterexample. A one-class dependent quotient permits every source binary operation, including nonassociative \(((1,0),(0,0))\); quotient compatibility does not lift associativity back to the source. Arbitrary upward-generator families may omit the empty or full column, so topology-family closure does not follow. The preserved external fields retain these exact scopes.

The semantic expansion reproduces each old retained operation/relation entry by direct substitution into its constructor equations. The old geometry and probe definitions remain unchanged for an active compatibility candidate. Consequently all previously attainable source-bound vectors of an active compatibility family remain attainable. Adding new candidates cannot worsen a finite Pareto attainable set: any old vector is either still nondominated or is weakly dominated by a new nondominated vector. This is a preservation argument under the *same* axes, feasibility filter, and qualification; it is not a claim of strict improvement on every axis.

Ablation applies to active primitive expressions. A disabled operator removes every active expression using it, including compiled compatibility candidates. The retained upstream bundle is a comparator and provenance artifact; it is not an active ablation escape route. Raw scalar cells and diagnostic bits absorb no registered structural law and remain nonqualifying.

## 9. Renaming, readings, metrics, and scope

### 9.1 Renaming invariance

The inherited canonicalizer enumerates all within-sort element permutations and equal-sized-sort permutations, then minimizes numeric mathematical tables and alpha-normalized tasks. Renaming opaque elements or symbols permutes the enumeration set, so its minimum is unchanged. Duplicate mathematical symbol definitions use task-reference order to resolve remaining ties; display maps back to user names need not themselves be identical.

Every new construction consumes the canonical numeric structure. Matching digits, fixed-point insertions, typed endpoint fibers, regular maps, orbit saturation, opposite transport, and overlay equality depend only on that structure. Induction on expressions therefore gives the same canonical expressions, decoded values, ledgers, and exact quality vectors under renaming. No law is inferred from a symbol spelling, domain name, or input filename.

### 9.2 Geometric reading

The display stores addressed ports, finite-function wires, typed quiver incidence, and explicit dependent-choice arrows. A matching application follows its unique wire. Conjugation is reconstructed from the displayed permutations and their inverses; the result is identified by extensional matching equality. Function-category composition traces the displayed functions and identifies the unique function record with the same endpoint types and value tuple. The reader does not consult an undisplayed source multiplication table.

Overlay displays keep separate projection-site records, verify that their native readings agree, and expose one common operation. Coordinate equality of different site records does not identify their mathematical values or arrow indices. Tasks are evaluated by structural induction from these bound primitive readings; omitted operations make a task unsupported.

Probe charges and the eleven geometric measurements are explicit formal quantities. They are not reaction-time measurements or an implicit cognitive score. The general Q58 optimal adaptive Bellman cost is not claimed merely by counting these geometry metrics. Each Pareto axis keeps its declared direction; no weighted scalar sum replaces it. Exact old fronts are compared with the same predicate and task conventions.

### 9.3 Source-scoped law and spatial selection

For a task, retain only candidates that qualify structurally and support every task assignment. Let \(A_s\) be the set of source-scoped absorbed law records of scene \(s\), \(c_s\) its exact joint cost vector, and \(b_s\) its exact joint benefit vector. Define

\[
s\succ t\quad\Longleftrightarrow\quad
A_s\supseteq A_t,\quad c_s\le c_t,\quad b_s\ge b_t,
\]

with at least one strict relation: a proper law-set inclusion or a strict numeric coordinate. Numeric inequalities are coordinatewise, with exact rational comparison for compactness. Different source operations, partitions, or category bindings remain different law scopes. The selector does not substitute cardinality of an A set for inclusion of its actual laws.

This is a strict partial order. Irreflexivity follows from the strictness requirement. Transitivity follows from transitivity of set inclusion and of each numeric order; a strict coordinate in either step stays strict in the composite. The selected per-task frontier consists exactly of eligible candidates with no dominator, and the final selected IDs are the union over tasks. In a finite candidate set, every discarded candidate has a dominating chain ending at a retained candidate. That retained candidate preserves every source-scoped absorbed law and is weakly better on every declared quality axis. Equal vectors with different law sets, and equal law sets with incomparable geometry, are retained as their comparison warrants.

`selection.py` computes both the law-only inclusion frontier and this joint frontier; the independent checker recomputes them. This selection theorem applies to the disclosed generated candidate set. It does not claim a Pareto optimum among all finite diagrams or all expressions allowed by the decoder. In particular, the generation rule considers one overlay of incomparable basic A profiles; it does not enumerate deeper overlays or comparable-profile pairs solely to seek layout variations.

### 9.4 Minimal-edit controls

A nontrivial single-cell edit of a Latin square repeats the new value elsewhere in both its row and its column. Thus it necessarily destroys both bijectivities. A two-cell swap can preserve one direction; it must not be called a Latin-preserving edit without checking the other direction.

On fixed labels of size four, exhaustive enumeration of the six fixed-point permutations available per row gives exactly two idempotent Latin tables, and both are self-distributive on both sides. Therefore a non-self-distributive idempotent Latin square on those same four elements does not exist. The permitted non-quandle rack alternative is used. Exhausting all \((4!)^4\) row-permutation tables gives 114 left racks, 78 non-idempotent, and minimum Hamming table distance nine from the tetrahedral table, achieved four times. The independent control construction records the actual minimizers and both orientation conventions. These are finite exhaustive results, not a claim that a single-cell Latin perturbation exists.

### 9.5 What is and is not complete

The implemented synthesis search is complete for its enumerated productions: basic matching/fixed/conjugation terms and opposites, one incomparable-profile pair overlay, endpoint-choice variants, and regular finite-function closure, together with the disclosed compatibility compilation. It does not enumerate every expression of depth 32, every finite embedding into every permutation group, or every possible geometric layout.

The exact mathematical classifications are: the complete registered-law profile with countercodes; the matching-family Horn theorem; the pointed-family Horn theorem; the unbounded finite conjugation equational theorem; the ordinary typed-category path-equation theorem; and the specified order Horn fragment. Product, transport, algebraic pullback, and quotient preservation rules have their stated hypotheses. No blanket quotient rule for all Horn formulas is used.

For any completely bounded primitive-parameter universe, literal enumeration of well-formed configurations and all variable assignments decides every finite formula over that universe. With unbounded finite parameters, enumerating finite configurations gives a refutation procedure for non-universal claims but does not justify termination on universally true claims outside the proved fragments. This is an explicit supported-scope distinction; no unproved general completeness or decidability claim is needed for the registered synthesis pipeline.

The independent checker verifies finite certificates, source bindings, every external witness, scene readings, and metrics. These proofs justify its mathematical rules; they are not a proof-assistant verification of the Python runtime or compiler. A freeze manifest certifies unchanged source bytes across the prospective transfer. It does not prove private lack of prior knowledge; the selection and independent answer commitment document that procedural boundary separately.
