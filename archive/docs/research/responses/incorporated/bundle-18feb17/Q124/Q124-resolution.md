# Q124 resolution — Discovering views before choosing a task

## 1. Result and scope

There is an exact, task-independent solution on finite algebras, provided the reader model distinguishes two kinds of view:

1. **An operation-preserving summary:** after a source value has been loaded, a bounded label supports the original operations and the source distinctions that survive the label map.
2. **An action index:** a precomputed relation or coordinate system answers questions about compositions of source operations. Such an index need not support all the source operations on its displayed states.

The construction below derives both from operation tables. It receives no selected questions, answer tables, target Boolean algebra, subject name, or collection of candidate drawings. Its output is an interpreted family of views, a source-language description of their supported questions, exact information comparisons, and charged resource bounds.

The main guarantees are:

- Every finite deterministic operation-preserving summary is a quotient by a congruence. The construction discovers all of them, up to renaming their labels.
- A quotient has a precise, reusable family of source equation-consequence questions that it evaluates exactly, including quantified formulas. The family is specified without referring to marks in a drawing.
- For a per-view state cap, at most $d-1$ selected quotient views jointly preserve every distinction available anywhere under that cap, where $d$ is the number of distinguishable source classes. This bound is sharp. It concerns joint information, with decoding charged separately.
- A polynomial bound on the number of alternatives holds for a fixed signature and state cap when the source has $O(\log n)$ generators; this includes all finite groups.
- A small menu of individually interchangeable views cannot be guaranteed in general, even after quotienting by source automorphisms. An explicit family requires $2^{\Omega(\sqrt n)}$ alternatives.
- The permutation control has an exact oracle separation: one successor query versus $n-1$ calls in the deterministic worst case for reachability between distinct names, reduced to constant-word query work after linear preprocessing.
- A frozen implementation was tested on a withheld eight-element algebra. It found four Boolean operation-preserving views and a different six-state reachability view. The latter distinguishes a pair that every proper operation-preserving quotient merges, but cannot itself support multiplication.

These are mathematical information and computation guarantees. They do not assign perceptual ease, relevance, or learning value. The request explicitly permits an effective class and a transferable fragment; no claim of completeness over all visual languages or all mathematical theories is needed or made.

All computational claims about the examples are reproducible with the accompanying complete Python programs. General claims are proved below. Established algebraic ingredients are identified in §14.

## 2. Source, reader, and questions fixed before discovery

### 2.1 Effective sources

A source is a nonempty finite algebra

\[
A=(A;(f^A)_{f\in\Sigma}),\qquad |A|=n,
\]

with a finite signature of total operations. An operation $f$ has specified arity $r_f$, including arity zero. Names $0,\ldots,n-1$ address the source elements. Their numeric order has no algebraic meaning.

The source can supply the tables directly or supply an oracle for each operation together with the finite list of names. Let

\[
L=\sum_{f\in\Sigma}n^{r_f}.
\]

Materializing all operation tables uses $L$ oracle evaluations. A supplied finite table determines the model; additional asserted laws can be checked on that model. The result is about this effective class, not about deciding whether an arbitrary presentation has a finite model.

The signature is part of the contract. Isomorphism invariance means invariance under bijections preserving that signature. Element parameters are transported by the isomorphism; permanently distinguishing an element is additional structure. Adding operations, removing operations, or replacing primitives by expensive derived operations can change the cost comparison. If two presentations are compared, their translations and their costs must be supplied and charged.

### 2.2 Reader operations and two access modes

Use exact finite data and a word RAM. A word holds a source name or an index into the finite tables under discussion. Reading or writing a word, comparing two words, and evaluating one supplied primitive-operation oracle each have unit cost. A primitive of arity $r_f$ also requires access to its arguments; fixed maximum arity makes this constant. Arithmetic on word-sized cycle positions is unit cost, including modular reduction. Unbounded integers are charged by their input length and arithmetic work.

Two access modes must not be conflated.

**Named-query mode.** A query supplies source names. A view may use an array indexed by those names. If the original names or source tables remain accessible, the reader can use them; those accesses are charged. In particular, comparing two supplied names for equality already costs $O(1)$.

**Summary-state mode.** A current source value is first loaded into a displayed state. The reader then retains only the stated summary label or tuple of labels. The original value's name is not also retained as an uncharged pointer. Loss-of-information results concern this mode, or the results of computed terms when only their summary labels are available.

The source's fixed tables and each view's label dictionary are global stored data. A cap of $B$ possible current summary values does not make those dictionaries free. Their storage is counted in §6.

A displayed cell is an addressable finite label. Reading a cell is one read, regardless of whether a graphical interface draws it as a token, a row label, or a position. Searching an unindexed drawing is not a unit-cost lookup. This is an explicit reader model, not a claim about human vision.

### 2.3 Reusable source language

Fix the following syntax before constructing any view.

**Terms.** Variables, names of source elements used as parameters, and applications of the original operation symbols. A term is supplied as a syntax tree, or as a DAG whose stored nodes and references are charged. No operation named “find the orbits” is available.

**Equation-consequence atoms.** For a finite list $R\subseteq A^2$ and two terms $t,s$, ask

\[
E_R(t,s):
\text{do the identifications in }R\text{ force }t=s
\text{ while preserving the source operations?}
\]

Formally, for evaluated elements $a,b$,

\[
E_R(a,b)\iff
\forall h:A\to C\text{ homomorphism},\quad
\bigl[\forall(u,v)\in R,\ h(u)=h(v)\bigr]\Rightarrow h(a)=h(b).
\tag{1}
\]

The target $C$ ranges over algebras of the same signature. Equivalently it suffices to consider homomorphic images of $A$. This is a source question about consequences of hypothesized identifications. It is not a question about the contents of a mark. Ordinary source equality is $E_{\varnothing}$.

Allow Boolean connectives and first-order quantifiers over source elements. Thus a single supported atom family generates infinitely many formulas and operation experiments; the input does not list those formulas.

**Action experiments.** An elementary command fixes all but one argument of a source operation:

\[
u(x)=f(a_1,\ldots,a_{i-1},x,a_{i+1},\ldots,a_{r_f}).
\]

A word of commands acts by composition. The language asks for the result of a word, whether some word over an allowed command set sends $x$ to $y$, the least number of repetitions of one command sending $x$ to $y$, and its eventual return behavior. The empty word is allowed. Command sets and repetition counts are parameters of this grammar, not supplied target questions.

The basic discovery pass analyses every singleton elementary command and, when nonempty, the set of all elementary commands. With no positive-arity operation, the empty action has only empty-word reachability, namely equality; the implementation leaves that trivial action implicit. Other command restrictions are handled by the same graph construction when requested. This is not a claim that every subset of commands has already been indexed.

The designer can restrict state counts, allowable command sets, formula size, description length, preprocessing, retained storage, number of cell reads, or edit work. These are resource and language restrictions; they are not task weights.

## 3. The uniform construction and its interpreted views

### 3.1 Derive all elementary translations

For every operation, argument position, and assignment to the remaining positions, form the unary command above. There are, before removing equal functions,

\[
T=\sum_{f:r_f>0}r_fn^{r_f-1}
\]

such commands. Their tables require $nT\le rL$ entries when maximum arity is $r$. Equal functions may use one stored table, with all their source expressions retained as interpretations.

### 3.2 Derive stable identifications

For every seed list $R$, compute its least operation-compatible equivalence relation, written $\operatorname{Cg}_A(R)$. Start with the seed equalities and repeatedly enforce equivalence and preservation by elementary translations.

To enumerate all resulting relations, begin with equality. For every discovered relation and every still-distinct pair $a,b$, add $a=b$ to its seeds and close again. Deduplicate the resulting relations. Since there are finitely many partitions, this terminates. Every congruence is reached: identify the elements of each of its classes along a spanning tree, closing after each identification. Every intermediate closure remains a subrelation of the intended congruence.

This is closure of source equations. It does not test a supplied task against a supplied drawing. The independent checker deliberately uses a different baseline: enumerate all set partitions and check compatibility directly on source operation tuples.

### 3.3 Realize quotient views

For every discovered congruence $\theta$, emit

\[
\pi_\theta:A\to A/\theta,qquad
f^{A/\theta}([a_1],\ldots,[a_{r_f}])=[f^A(a_1,\ldots,a_{r_f})].
\]

The generic display uses one row or region per equivalence class, a movable label for the current class, and the induced operation tables. Unary operations can instead be drawn as directed labelled edges. A source-name index supplies the class of a named element. The layout order is a nominal rendering convention.

Its interpretation is exact:

- Reading two class labels answers $E_R(x,y)$ when $\theta=\operatorname{Cg}_A(R)$.
- Applying a native table operation computes the class of the corresponding source result.
- A separation of labels proves that the corresponding source values are unequal.
- Equal labels certify equality under the declared identifications, not necessarily equality in the original algebra.
- Every merged pair is an explicit witness of information unavailable from that summary alone.

The output retains a seed list describing each view in source terms, its label map, induced operation tables, inferred finite identities, resource sizes, and its relation to other views. Binary tables are uniformly checked for associativity, commutativity, idempotence, argument dependence, and the relations $f(x,y)=x$ and $f(x,y)=y$. These are fixed algebraic tests, not subject-specific rules.

### 3.4 Realize action views

For an analysed command set $S$, construct edges $x\to u(x)$, $u\in S$. Compute reachability. Mutual reachability is an equivalence relation; its classes form a directed acyclic quotient graph. Reachability between two named states is exactly reachability between their class labels.

A display has one labelled region per mutual-reachability class and arrows for the induced reachability order. To support constant-word membership queries, store the class map and a reachability table. Drawing only the arrows does not supply that cost bound: searching the displayed graph has a separate cost.

If a singleton command is bijective, every mutual-reachability class is a directed cycle. Compile that certificate into a cyclic position array. This conditional step inspects a table property; it is not indexed by a subject name.

**Mutual reachability need not be a congruence of the original algebra.** The display certifies an action relation. It must pass the separate operation-compatibility test before its class labels can be manipulated as an algebra quotient. The withheld example makes this distinction necessary.

## 4. Completeness of operation-preserving summaries

### Theorem 1 — Normal form

Suppose a deterministic finite summary consists of a surjection $v:A\to S$ and operations $f^S$ satisfying

\[
v(f^A(\mathbf a))=f^S(v(\mathbf a))
\tag{2}
\]

for every source operation and tuple. Then $\ker v$ is a congruence and this summary is isomorphic, over $A$, to the discovered quotient $A/\ker v$. Conversely every discovered quotient supplies such a summary.

**Proof.** If $v(a_i)=v(b_i)$ in every position, (2) gives equal summary values for the two operation results. Thus the kernel is operation-compatible. The map $[a]\mapsto v(a)$ is well-defined, injective, surjective, and preserves operations. Conversely compatibility makes every quotient operation well-defined and establishes (2). ∎

No Boolean operation or target algebra was preselected. The target tables are derived. This normal-form fact is the standard homomorphism theorem [1]; the discovery and comparison guarantees use it as an ingredient.

### Lemma 2 — Elementary translations suffice

An equivalence relation is a congruence exactly when every elementary translation preserves it.

**Proof.** One direction follows by fixing arguments. For the converse, replace the arguments of $f(a_1,\ldots,a_m)$ one at a time by equivalent $b_i$. Each replacement uses an elementary translation; transitivity relates the first result to the last. ∎

### Lemma 3 — Closure and its cost

Maintain disjoint equivalence classes by union by size. Process a queue of seed pairs. Whenever processing $(a,b)$ merges two classes, enqueue $(u(a),u(b))$ for every elementary translation $u$. A redundant pair causes no further work.

This terminates at $\operatorname{Cg}_A(R)$. There are at most $n-1$ successful merges, so a conservative RAM bound is

\[
O\bigl((n(T+1)+|R|)\log(n+1)\bigr).
\tag{3}
\]

The extra $n$ accounts for initialization, including an empty positive-arity signature. Loading the source tables costs $L$ oracle calls once, not once per closure computation.

**Proof.** Every merge is forced by seeds, equivalence, or operation compatibility, so the result is contained in every congruence extending $R$. The successful merge pairs connect each final class. Their images under every elementary translation were processed and made equivalent; images of the connecting paths therefore show compatibility of the final equivalence relation. It is consequently a congruence extending $R$, proving leastness. Union by size has logarithmic tree depth even without path compression, giving (3). ∎

This elementary-translation reduction and efficient congruence algorithms are established [2]. The conservative bound is sufficient here.

If $C=|\operatorname{Con}A|$, the enumeration performs at most $C\binom n2$ closure attempts with seed lists of length at most $n-1$. It also writes the resulting tables, descriptors, and comparisons. These costs are finite but need not be polynomial in $n$. The fast action pass can run independently of this complete enumeration.

## 5. A source-defined family theorem, not a question invented from a mark

From definition (1),

\[
E_R(a,b)\iff (a,b)\in\operatorname{Cg}_A(R).
\tag{4}
\]

**Proof.** Every homomorphism satisfying $R$ has a congruence kernel extending $R$, so it identifies every pair in the least congruence. The quotient by that least congruence satisfies $R$ and separates every pair outside it, proving the converse. ∎

### Theorem 4 — Exact atom criterion and formula transport

The whole two-input atom $E_R(x,y)$ can be answered from two $\theta$-labels alone if and only if

\[
\theta\subseteq\operatorname{Cg}_A(R).
\tag{5}
\]

For any such atoms, every formula built from original operation terms, Boolean connectives, and first-order quantifiers is evaluated exactly on $A/\theta$. Interpret an atom by the induced relation $\operatorname{Cg}_A(R)/\theta$, and map each named parameter to its class.

**Proof.** Under (5), the induced relation is well-defined. If (5) fails, choose $a\mathrel\theta b$ with $(a,b)\notin\operatorname{Cg}(R)$. The source input pairs $(a,a)$ and $(b,a)$ have identical displayed input labels but opposite atom answers. No decoder can answer both correctly.

Terms commute with the quotient map by induction. The atom case now follows from (4) and (5). Boolean connectives preserve equivalent truth values. For a quantifier, every quotient class has a source preimage, and the induction hypothesis makes truth independent of the selected preimage. Thus source and quotient quantification agree. ∎

This gives the concise output descriptor

> All operation-and-equation formulas whose atom parameters $R$ satisfy $\theta\subseteq\operatorname{Cg}_A(R)$, interpreted by the specified quotient relations.

For the seed list $R_\theta$ generating the view itself, $E_{R_\theta}(t,s)$ is just equality of the evaluated quotient labels. No extra atom table is needed. For a coarser congruence, store a factor map from the $k$ quotient labels to the coarser labels, or charge its computation.

The necessity in (5) concerns the full primitive atom with arbitrary two inputs. A particular formula with special terms can simplify further. For example, some source equation $u(x)=c$ may depend only on one quotient even though the entire equality relation does not. The theorem does not assert a complete syntactic test for every such simplification.

For a formula of length $m$, with $q$ quantified variables and all required atom indexes loaded, the direct exhaustive quotient evaluator uses $O(mk^q)$ operations on a $k$-state quotient. Direct exhaustive source evaluation uses $O(mn^q)$. Reading the formula, its parameters, and its tables is additional work. This is a proved constructive reduction for an entire future formula family; it is not a lower bound against every source algorithm. The oracle lower bound in §10 supplies the stronger cost separation where it is available.

## 6. What is charged

For a quotient with $k$ states, put $w_k=\lceil\log_2 k\rceil$. The following are **payload sizes of the stated explicit layout**, before array headers, source-name dictionaries, allocation, and address alignment:

| Item | Cost |
|---|---:|
| One current quotient value | $w_k$ bits |
| Source-to-class dictionary | $nw_k$ bits |
| Induced operation tables | $w_k\sum_f k^{r_f}$ bits |
| A seed description with $s$ pairs | $2s$ source-name words, plus delimiters |
| One named-state load | One indexed dictionary read |
| One native $r_f$-ary operation | $r_f$ label reads, table addressing, one table read, one result write |
| $E_{R_\theta}(x,y)$ after labels are available | Two label reads and a comparison |
| $E_R$ for a supported coarser congruence | Two factor-map lookups and a comparison; store or construct that map |
| Rendering all class memberships | At least $n$ emitted names |

On a word-aligned RAM, allocating one word per table entry uses words rather than these packed bit counts. No comparison silently switches between those layouts.

A general $S$-action has at most $n|S|$ edges. Running a graph search from every source computes its reach relation in $O(n^2(1+|S|))$ work and stores $n^2$ Boolean entries. A mutual-class map plus a table on its $d$ classes uses $O(n\log d+d^2)$ bits before indexing. Label comparison alone answers reachability only when the computed reach relation is symmetric.

A static diagram describing a source and a current-state token are different storage obligations. The $B$-state limit below concerns the latter; all global tables remain charged.

Changing the source operation tables is a model edit. Existing quotient certificates and action indexes must be revalidated or rebuilt. No constant-time model-edit guarantee is asserted. Applying an existing operation to a current value is a different action and is supported by the quotient table.

## 7. Comparison before a task: exact information order

For any maps $v:X\to Y$ and $Q:X\to Z$, a decoder $d$ with $Q=d\circ v$ exists exactly when

\[
\ker v\subseteq\ker Q.
\tag{6}
\]

Equal view values force equal decoded answers, proving necessity. Conversely define $d(v(x))=Q(x)$; the kernel condition makes this independent of $x$.

For source quotients, $\pi_\phi$ factors through $\pi_\theta$ exactly when $\theta\subseteq\phi$. This implication is also an exact order on their full primitive equation families: every atom family supported by $\phi$ is supported by $\theta$ exactly when $\theta\subseteq\phi$. Necessity follows by taking a seed list generating $\phi$ in Theorem 4.

Thus discovery can establish, before a particular task is chosen:

- which distinctions one view can simulate from another;
- which views have incomparable information;
- which pairs witness each loss;
- which source operations remain directly manipulable;
- which resource caps exclude a view;
- whether joint readings restore distinctions absent from one view.

For incomparable $\theta,\phi$, choose pairs in $\theta\setminus\phi$ and $\phi\setminus\theta$. The associated equation-consequence atoms give independently checkable separating examples. This is stronger than declaring that the views “show different things.”

Under a cap $B$, the refinement-minimal congruences with at most $B$ classes maximize information **within that state cap**. Every feasible quotient factors through one of them. This is not a total cost dominance claim: a coarser quotient can use a smaller dictionary and operation tables. Full resource comparison retains those costs rather than deleting every coarser view.

There is no task-free scalar score implicit in this order. If two views exchange a distinction for storage, or preserve incomparable distinctions, selecting a favorite requires another condition. A task weight would suffice, but is unnecessary: a requirement to preserve a named distinction, a state budget, a limit on joint reads, or a model-edit budget can already change the admissible optimum.

## 8. When a compact menu exists, and what “compact” means

### 8.1 All alternatives under a generation bound

Suppose $A$ is generated by $g$ elements, with a term DAG witnessing generation of all source elements. Define

\[
L_\Sigma(k)=\sum_f k^{r_f}.
\]

### Theorem 5 — Bound on small operation-preserving views

The number of distinct quotient kernels with at most $B$ classes is at most

\[
\boxed{\sum_{k=1}^{B} k^{L_\Sigma(k)+g}.}
\tag{7}
\]

**Proof and uniform construction.** A labelled $k$-state algebra has $L_\Sigma(k)$ table entries, hence $k^{L_\Sigma(k)}$ possible tables. A homomorphism into one such algebra is determined by its values on the generators, with at most $k^g$ assignments. Evaluate each assignment along the source generation DAG, check all $L$ source-operation equations, retain surjections, and deduplicate their kernels. Every quotient appears after some labelling of its classes. This proves both completeness and the bound. ∎

No target operation or query was supplied. For fixed $\Sigma,B$ and $g=O(\log n)$, the bound and this construction are polynomial in $n$; the target-table constant is explicit and can be large. The generating-set search or certificate is charged. No approximation claim for minimum generators of arbitrary algebras is made.

For finite groups, repeatedly adjoining an element outside the generated subgroup at least doubles its size. For a multiplication-only signature, this gives $g\le\max(1,\lfloor\log_2 n\rfloor)$; the extra one covers the trivial group, which has no nullary identity term. With an identity constant, the trivial group requires no generator. Thus (7) gives a transferable positive fragment covering every finite group at fixed state cap, not only the two controls.

### 8.2 A compact collection with the same joint information

Let

\[
\mathcal C_B=\{\theta\in\operatorname{Con}A:|A/\theta|\le B\},\quad
\rho_B=\bigcap_{\theta\in\mathcal C_B}\theta,\quad
d_B=|A/\rho_B|.
\]

The universal equivalence belongs to this set for $B\ge1$.

### Theorem 6 — At most $d_B-1$ views preserve all available joint information

There are $\theta_1,\ldots,\theta_m\in\mathcal C_B$ such that

\[
m\le d_B-1,\qquad\bigcap_{i=1}^m\theta_i=\rho_B.
\tag{8}
\]

**Proof.** Start with the universal equivalence. If the current intersection is not $\rho_B$, some pair it identifies is separated by an available congruence. Intersect with that congruence. The number of equivalence classes strictly increases and cannot exceed $d_B$. At most $d_B-1$ selections suffice. ∎

The joint tuple of selected labels has kernel $\rho_B$. By (6), it can decode every feasible quotient and every query that factors through one, and it supports formulas combining such observations. Full state recovery is possible exactly when $\rho_B$ is equality.

This theorem does **not** preserve a one-view or one-read bound. If the selected quotients have widths $w_1,\ldots,w_m$, the separate current labels use $W=\sum_iw_i$ bits and reading them uses $m$ records. Their source dictionaries use $nW$ payload bits. A simple inverse dictionary for the $d_B$ attainable tuples stores $d_B(W+\lceil\log_2n\rceil)$ bits and takes $O(md_B)$ label comparisons by linear scanning. Faster indexed decoding requires its own data structure and cost. Storing every factor map to every other quotient is also additional work.

The joint image can be recoded in $\lceil\log_2d_B\rceil$ bits, but that is a new $d_B$-state view, not automatically an admissible single $B$-state view. Its decoder is not free.

The selection in (8) need not respect every source automorphism. The whole feasible family does. A source-name tie-break may produce one witness list, but is labelled as an external convention, not an intrinsic favorite.

For explicit costs, the accompanying audit also finds minimum joint menus by dynamic programming over intersections of discovered congruences. The state is the current joint kernel; adding a view intersects it and adds its record and bit costs. Retaining nondominated cost vectors gives a task-free resource frontier for preserving **all information available under the cap**. The supplied runner computes the two lexicographic endpoints: minimum records then bits, and minimum bits then records. This cost audit is separate from the frozen discovery engine's greedy witness.

### 8.3 Sharp lower bound even with arbitrary joint decoding

For the chain lattice

\[
L_n=(\{0,\ldots,n-1\},\min,\max),
\]

the congruences are exactly interval partitions. If $x<z<y$ and $x\mathrel\theta y$, applying $\min(z,-)$ shows $x\mathrel\theta z$. Conversely an interval partition gives a monotone map to a chain, which preserves minimum and maximum.

A $k$-class partition separates exactly $k-1$ adjacent gaps. A collection distinguishes every source value exactly when the union of its separated gaps is all $n-1$ gaps. Hence, for $B\ge2$,

\[
\boxed{m_{\min}(n,B)=\left\lceil\frac{n-1}{B-1}\right\rceil.}
\tag{9}
\]

Each view can cover at most $B-1$ gaps, proving necessity. Partition the gaps into groups of size at most $B-1$ and take the corresponding interval quotients, proving sufficiency. If any gap is absent, its two adjacent values have identical **entire** displayed tuples; unlimited or adaptive decoding cannot distinguish them.

At $B=2$, (9) attains the $n-1$ bound of (8). Arbitrary binary encodings of source names are outside this lower bound: their individual bits need not preserve both minimum and maximum.

### 8.4 A small list of individually sufficient alternatives can be impossible

Use one unary operation on disjoint directed paths $C_1,\ldots,C_g$, where $C_i$ has $i$ vertices, its first vertex is fixed, and each later vertex maps to its predecessor. There are $n=g(g+1)/2$ source elements. Every automorphism fixes every vertex: path size identifies the path and distance to its fixed point identifies the vertex.

Every nonconstant assignment of the paths to two labels is an operation-preserving summary whose induced unary operation is the identity. Up to swapping its label names, there are

\[
2^{g-1}-1=2^{\Omega(\sqrt n)}
\]

such kernels. Distinct two-class kernels cannot refine one another. By Theorem 4, a single at-most-two-state view supporting the whole equation family of one of these kernels must have that same kernel.

Therefore a list in which **one selected two-state view** must support each such family needs exponentially many concrete alternatives. Source symmetries do not reduce this example. A short generator, “all bipartitions of these paths,” is still possible, but its parameter choice, materialization, and decoding must be charged. Multiple combined views obey a different bound, namely §8.2. These are different menu contracts.

## 9. Symmetry control: $V_4$ and $C_4$

Supply the multiplication table alone. The same congruence procedure is used; it does not request homomorphisms to a predefined $C_2$.

For $V_4=\{e,a,b,c\}$, every nonidentity element squares to $e$, and the three nontrivial proper congruences are:

| Seed identification | Two equivalence classes | Source experiment whose answer is preserved |
|---|---|---|
| $e=a$ | $\{e,a\}\mid\{b,c\}$ | Is $y$ reachable from $x$ by repeatedly multiplying by $a$? |
| $e=b$ | $\{e,b\}\mid\{a,c\}$ | The same experiment using $b$ |
| $e=c$ | $\{e,c\}\mid\{a,b\}$ | The same experiment using $c$ |

For example, the first atom is $y=x$ or $y=ax$. It is also $E_{\{(e,a)\}}(x,y)$, by direct verification of the multiplication table. Each induced two-state multiplication table is the two-element group table. This is an output fact.

The first summary cannot distinguish $e$ from $a$; the second can. The second cannot distinguish $e$ from $b$; the first can. Two distinct views jointly identify all four source values. A single Boolean view cannot, by its two possible values.

Every permutation of $\{a,b,c\}$ preserves the group multiplication, so the three kernels form one automorphism orbit. An invariant nonempty subset of this orbit is the entire orbit. Consequently the group alone cannot select one of the three, or one specific pair of them. Return the three alternatives or a parameterized orbit description. Distinguishing a particular nonidentity element changes that choice.

For $C_4=\mathbb Z/4\mathbb Z$, the congruences are equality, the universal relation, and

\[
\{0,2\}\mid\{1,3\}.
\]

The unique proper nontrivial kernel is generated by $0=2$. The other nonzero seed differences generate the whole group. The two-state view is therefore intrinsic as a quotient, although its two display labels can still be renamed.

These four-element examples prove information and symmetry distinctions, not an asymptotic reading speedup. Their relevant source predicates can themselves be evaluated with constant-size computations. The tested counts are respectively five and three total congruences, with three and one two-state choices.

## 10. Successor-oracle control: the genuine cost separation

Let $p:A\to A$ be an unknown permutation, with only successor queries $p(x)$. The finite list of valid names is known; no promise says that the permutation has one cycle.

The permutation-specific branch of the uniform action construction takes the edges $x\to p(x)$, verifies bijectivity, and follows unvisited paths. Each path closes into a cycle. Store, for every name $x$, its cycle identifier $c(x)$, position $j(x)$, its cycle length $\ell(c(x))$, and an inverse array $v(c,j)$ giving the source name at a position. This uses $n$ source calls and $O(n)$ additional word operations and words of storage. The complete congruence enumeration is not needed for this construction.

The frozen diagnostic engine deliberately emits full reachability matrices and enumerates all congruences, so its total runtime and output size are not linear. The separate complete `cycle_index.py` implements the linear construction just described. It was added after the holdout to make this implementation distinction explicit; it is not part of the frozen discovery evidence. Its tests count oracle calls and verify that all later queries use only the index.

The defining identities are

\[
p(v(c,j))=v(c,j+1\bmod\ell(c)),
\]

\[
\exists k\ge0\ p^k(x)=y\iff c(x)=c(y),
\]

\[
p^k(x)=v\bigl(c(x),(j(x)+k)\bmod\ell(c(x))\bigr).
\tag{10}
\]

They certify the following source readings:

| Reading | Successor oracle without a retained index | Indexed view |
|---|---|---|
| Next element | One oracle call | $O(1)$ array/arithmetic work; no asymptotic improvement |
| Same cycle, $x\ne y$ | Exact deterministic worst case $n-1$ calls | Two identifier reads and comparison |
| Least nonnegative iteration sending $x$ to $y$ | Walk until reaching $y$ or returning | Check identifiers, subtract positions modulo length |
| Return period of $x$ | Follow its cycle | Read its stored cycle length |
| $p^k(x)$, word-sized $k$ | Repeated successor calls, stopping/reducing after a complete cycle if useful | Position arithmetic and inverse-array lookup |
| Is $x$ a member of a displayed cycle $c_0$? | Search/walk if no membership dictionary exists | Compare $c(x)$ with $c_0$ |
| Enumerate a cycle of length $\ell$ | $\Theta(\ell)$ output work | $\Theta(\ell)$ output work |

For a longer exponent, reading its bits and computing its residue is charged. A drawn circle without an inverse array does not give random access. A written-out path of length $k$ requires $\Omega(k)$ output regardless of the index.

### Exact lower bound for reachability

Fix distinct names $x,y$. An adversary maintains a partial permutation whose assigned edges are disjoint directed paths, with $x$ and $y$ on different paths. Any new successor query is at a path tail. While at least three paths remain, answer by connecting that tail to a different path's head, avoiding the join between the $x$-path and the $y$-path. A third path always supplies an allowed choice.

After $n-2$ distinct calls there are two open paths. Closing each separately yields a permutation in which $y$ is unreachable from $x$. Cross-connecting their tails and heads yields one cycle in which $y$ is reachable. Both permutations agree with every answer. Therefore a deterministic exact algorithm needs at least $n-1$ calls in the worst case, even when it can query arbitrary named vertices.

A walk from $x$ attains that bound: it reaches $y$ within $n-1$ steps, or closes an orbit excluding $y$, whose length is at most $n-1$. When $x=y$, allowing zero iterations makes the answer immediate. ∎

### What the views lose or make expensive

The cycle-identifier layer alone forgets successor order and displacement. The full phase index retains them. Source successor queries remain one-call operations; the index has not improved that family.

The comparison is preprocessing versus later indexed queries. A source algorithm allowed to preprocess and retain the same data can build the same index. There is no lower bound of $n-1$ on an already-indexed source, and no claim that repeated queries with unrestricted caching necessarily cost $Q(n-1)$.

A valid model edit is to swap $p(u)$ and $p(v)$, preserving bijectivity. The source table changes at two entries. Merging two roughly equal cycles forces $\Omega(n)$ writes in the chosen dense cycle-identifier array: at least one old cycle's labels must change. Rebuilding the stated index costs $O(n)$. This is a limitation of this explicit layout, not a lower bound against all dynamic data structures.

The designer can therefore change the choice without naming a particular future query: require immediate use without preprocessing, allow a long static lifetime, demand cheap model edits, require random access to large iterates, or permit only a cycle-membership label. These conditions alter the resource frontier.

## 11. Withheld-subject test

### 11.1 Protocol and what was actually withheld

A separate agent prepared a neutral file with eight names and one binary operation table. It withheld the mathematical interpretation, useful query families, and predicted views. The discovery implementation was written and checked on the controls before reading that fixture or its interpretation. Its SHA-256 was recorded, then the neutral fixture was run, then the interpretation was disclosed. No subject-specific change was made to the frozen engine.

- Engine SHA-256: `3635d3febb60043a6375ad3d55222d0d9d0b9e82b2df0151382ea7944be2da18`.
- Fixture SHA-256: `8d52ae9cc2c6bc201b7f28ab7d765d37daaf8b3d7f1d5d3ea340e74a14665be2`.

This is a constructed, agent-separated holdout, not an externally preregistered empirical study. The fixture's designer knew the declared broad method. The test establishes that these particular query families and views were not supplied to the discovery run; it does not establish performance on a distribution of future subjects.

### 11.2 Source revealed after the run

The algebra is the eight upper triangular $2\times2$ Boolean matrices. Write

\[
(a,b,c)=\begin{pmatrix}a&b\\0&c\end{pmatrix},
\]

with Boolean matrix multiplication

\[
(a,b,c)(d,e,f)=(a\land d,\ (a\land e)\lor(b\land f),\ c\land f).
\tag{11}
\]

Only multiplication was supplied; addition was not. Use names

\[
0=(0,0,0),\ N=(0,1,0),\ P=(1,0,0),\ Q=(0,0,1),
\]

\[
I=(1,0,1),\ U=(1,1,1),\ P+N=(1,1,0),\ Q+N=(0,1,1).
\]

The plus signs in these names describe entries, not an available source operation. The neutral labels are supplied in `heldout-reveal.md`.

### 11.3 Views discovered without those interpretations

The frozen run found 22 congruences. An independent enumeration of all 4,140 partitions verifies the distribution:

| Quotient states | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Distinct congruences | 1 | 4 | 5 | 5 | 3 | 2 | 1 | 1 |

The four nonconstant Boolean views, translated into matrix language after disclosure, are:

| Reading | Native multiplication on displayed bits | Source-level interpretation |
|---|---|---|
| $a(x)$ | AND | $xN=N$ |
| $c(x)$ | AND | $Nx=N$ |
| $a(x)\land c(x)$ | AND | Both preceding equations hold |
| $[x=I]$ | AND | The relation is exactly the identity |

The first three multiplication rules follow directly from (11). For the fourth, $xy=I$ forces both diagonal pairs to be $(1,1)$, after which the cross-entry equation forces both cross-entries to be zero. Hence $xy=I\iff x=y=I$.

Each view reports a one-bit multiplicative fact about every future product. The first two forget the cross-edge. Their joint value distinguishes four diagonal possibilities. The identity bit additionally separates $I$ from $U$. The conjunction bit can be calculated from the first two, but that uses two readings and an AND; its own displayed cell supplies a one-reading alternative.

These pure source equations were not a supplied task list. The engine emitted the partitions with generating source equations, quotient tables, and the whole family descriptor of §5. The matrix interpretation explains the recovered partitions; it was not used to construct them.

### 11.4 A sharp loss certificate for every proper quotient

For $x=(a,b,c)$,

\[
xN=aN,\qquad Nx=cN,\qquad PxQ=bN,
\tag{12}
\]

where $0N=0$ and $1N=N$ in this displayed notation.

If a congruence identifies distinct $x,y$, at least one coordinate differs. The corresponding source context in (12) identifies $0$ with $N$. Conversely the equivalence relation whose only nonsingleton class is $\{0,N\}$ is a congruence: multiplication on either side sends that pair into $\{0,N\}$.

Therefore it is the unique least nonidentity congruence. **Every proper multiplication-preserving quotient, and the joint values of all of them, identifies $0$ with $N$.**

Consequences are exact:

- The cross-edge predicate $b(x)$ has only two answers, yet a multiplication-preserving summary supporting it needs all eight states.
- The same holds for nonemptiness $x\ne0$.
- Combining additional proper quotient views does not repair that loss.

A standalone classifier for either predicate can still use two answer values if it need not support multiplication. That larger class of nonhomomorphic classifiers is outside Theorem 1. The distinction between answer count and operation-preserving summary size changes a design decision before any weighted workload is supplied.

### 11.5 The independently derived reachability view

The 16 elementary source contexts $x\mapsto ux$, $x\mapsto xv$ induce 14 distinct functions. Their combined reachability relation has six mutual-reachability classes. Its order is:

```mermaid
flowchart TD
  I["I"] --> U["U"]
  U --> P["P, P+N"]
  U --> Q["Q, Q+N"]
  P --> N["N"]
  Q --> N
  N --> Z["0"]
```

Edges point toward reachable classes. Each class also reaches itself. Thus this view answers every question “can successive left/right multiplication send $x$ to $y$?” from class labels and the small reachability table. Its six different outgoing reachability rows prove that six summary values are necessary for that whole query family when the target name is independently supplied.

This view distinguishes $N$ from $0$. It also makes nonemptiness directly readable: $x\ne0$ if and only if $N$ is reachable from $x$. The implication from nonzero $x$ follows from (12), and zero is absorbing.

However it is not a multiplication quotient. The states $P$ and $P+N$ are mutually reachable: $PU=P+N$ and $(P+N)P=P$. But

\[
PQ=0,\qquad(P+N)Q=N,
\]

and $0,N$ lie in different reachability classes. Therefore applying multiplication to a mutual-class label would be ambiguous.

The frozen rule has consequently discovered a substantive alternative: six states support the full reachability family; eight are necessary if the same state summary must also support arbitrary multiplication. Both six and eight states need three bits in a fixed-width label, so this is not a bit-width improvement. The difference is the admissible state partition and its supported operations and relations. This distinction was withheld along with the subject.

The rule did not separately output every possible two-answer classifier, nor every restricted command-set index. In particular, the cross-edge bit is not one of its proper quotient views. These are the declared completeness boundaries, not unverified residual claims.

### 11.6 Resource choices established before a particular task

The all-quotient computation determines the following information ceiling. The exact menu audit then minimizes records and separate label bits while retaining **all distinctions available under the indicated cap**:

| Per-view state cap $B$ | States distinguished by all permitted quotient views | Minimum number of selected records | Minimum separate state bits |
|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 |
| 2 | 5 | 3 | 3 |
| 3 | 5 | 2 | 3 |
| 4, 5, or 6 | 7 | 2 | 4 |
| 7 | 7 | 1 | 3 |
| 8 | 8 | 1 | 3 |

The two minima are independently optimized; the supplied witnesses attain both in these cases. They are state-label costs, with dictionaries and operations added as in §6. One-reading availability of each Boolean answer is a stronger requirement than preserving all of them through joint decoding.

For $B=2$, the three bits $a,c,[x=I]$ attain five classes. All four Boolean views together still have only five attainable tuples. For $B=4$, two four-state quotients attain the seven classes separated by all proper quotients. For $B=8$, the identity view alone is optimal for state recovery. The original engine's greedy witnesses establish the $d_B-1$ bound; they are explicitly not claimed to minimize these costs.

## 12. What becomes decidable before naming the task

The output enables the designer to choose an **information and operation contract**, with proofs of its consequences:

| Designer-supplied distinction | Mathematical effect |
|---|---|
| Must the current display support every original operation? | Restricts it to the completely enumerated quotient class; excludes the held-out six-state reachability summary |
| Must every permitted reading use one view, or may several be combined? | Changes the relevant menu bound; §8.4 and §8.2 are different guarantees |
| How many state values, global table bits, and cell reads are available? | Selects a resource frontier without assigning weights to particular tasks |
| Must a named source distinction survive? | Deletes precisely the kernels that identify that pair; can break the $V_4$ choice symmetry |
| Is preprocessing allowed, and how long is the source unchanged? | Changes whether a permutation phase index amortizes its construction |
| Are source-table edits frequent enough to require a small edit bound? | Can exclude the dense cycle index even when its static readings are cheap |
| Must the selection itself respect source automorphisms? | Requires whole symmetry orbits or an unchosen parameterized family, rather than an arbitrary short witness list |

No empirical interest score is inferred. If none of these conditions distinguishes incomparable alternatives, the mathematically warranted answer is the alternatives and their exact separation witnesses.

The cited existing engines make different decisions [3–5]: `carrier_discovery` searches grammar-relative separating coordinates; `task_carrier_synthesis` takes task-answer tables and reader costs; `task_display_discovery` takes specified queries/updates or a named task family. The additional decision here is available before those task inputs: which operation-stable distinctions exist, which compositional question families they support, which action relations admit indexes, what information is unattainable under a state cap, and how much joint reading is required to combine the alternatives.

This does not replace the existing task optimizers. A subsequent chosen family can be instantiated as their input. The present result resolves the prior choice of a family and its resource contract without pretending that relevance follows from the algebra alone.

## 13. Executable evidence and replay

The reproducibility archive supplies:

- `discovery.py`: the frozen generic engine.
- `cycle_index.py` and `test_cycle_index.py`: the separate linear permutation index and its counted-oracle checks.
- `verify_certificate.py`: an independent exhaustive checker with no import from the engine.
- `test_discovery.py`: control and renaming checks against independent partition enumeration.
- `run_checks.py`: complete replay, source controls, exact joint-menu cost audit, chain bounds, and corrupted-certificate rejection.
- The neutral held-out source, frozen certificate, freeze receipt, independent verification, menu costs, semantic reveal, and reveal checker.
- The $V_4$, $C_4$, and permutation input tables and certificates.

From the extracted directory:

```sh
python3 run_checks.py
python3 discovery.py heldout-subject.json --symmetry > replay.json
python3 verify_certificate.py heldout-subject.json replay.json
python3 heldout_reveal_check.py
```

Only the Python standard library is required. The independent checker checks source binding, all congruences, least seed-generated relations, every quotient-operation equation, stated finite laws, costs of the declared packed payloads, information frontiers, joint-kernel witnesses, elementary contexts, reachability, cycle coordinates, and automorphism orbits.

The recorded run passes nine test methods: seven cover 74 small algebra instances, including all 27 unary operations on three states and all 16 binary operations on two states; two check the separate linear cycle index, including all 153 permutations on one through five names. It verifies the chain menu formula for 28 $(n,B)$ cases with $2\le n\le8$, independently checks the held-out 4,140 partitions, and rejects seven deliberately corrupted certificates. These computations check finite instances and implementation behavior; the general theorems rest on their proofs above.

### Contract closure

| Requirement | Resolution |
|---|---|
| Effective subjects and reader costs | §§2, 6 |
| Questions fixed independently of drawings | §2.3; semantic definition (1) |
| No supplied target-question list or weights | Construction §3; information order §7 |
| Interpreted alternatives and concise families | §§3, 5 |
| Uniform construction and transferable guarantee | Theorems 1, 4, 5, 6 |
| Manageable menu where possible; obstruction otherwise | §§8.1–8.4 |
| Symmetry and no unjustified favorite | §§8.2, 9 |
| Description, loading, storage, decoding and edits charged | §§6, 8.2, 10 |
| Successor-oracle control | §10, including exact lower bound |
| $V_4/C_4$ control without a supplied $C_2$ target | §9 |
| Fresh subject with questions and views withheld | §11 and replay records |
| Additional pre-task design decision | §12 |

Within the explicitly chosen effective class and view contracts, the requested issues have positive theorems, exact counterexamples, or proved limits. No unresolved claim of universal human relevance, universal small menus, or completeness over unrestricted drawings is used to close the contract.

## 14. Sources

1. Stanley Burris and H. P. Sankappanavar, *A Course in Universal Algebra*, Chapter II §§5–6 and Lemma 8.2. Standard congruence, quotient, homomorphism, and product-kernel facts. [Author-hosted text](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf).
2. Ralph Freese, *Computing Congruences Efficiently*, **Algebra Universalis** 59 (2008), 337–343, especially §§4–5. [Author-hosted paper](https://math.hawaii.edu/~ralph/Preprints/computingCongruences.pdf). The solution uses the elementary-translation method with its own conservative bound, not the paper's strongest running-time claim.
3. DiagramaticMaximaliism, `carrier_discovery`, fixed revision `90b430f`, [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/carrier_discovery/README.md) and [design](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/carrier_discovery/DESIGN.md).
4. Same revision, `task_carrier_synthesis`, [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/task_carrier_synthesis/README.md).
5. Same revision, `task_display_discovery`, [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/task_display_discovery/README.md).

The family-transport argument, stated menu bounds, oracle adversary, and held-out separation are proved in this document. Their presentation makes no claim that the elementary underlying facts are new research results.
