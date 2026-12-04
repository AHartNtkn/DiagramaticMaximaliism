# Q155 resolved: derive the operation by deriving its quotients

## Result and scope

There is a construction that derives the reader's operation and the meanings of its operands together. Start with the native operation tables. Find equivalence relations that those operations preserve. The equivalence classes become the possible states of a displayed register, and the induced operations on those classes become the reader's instructions. Choose enough registers to distinguish the native elements.

The construction does **not** begin with instructions meaning “intersection,” “parity,” or “turn.” Those meanings are outputs. On a cycle, it derives periodic advance. On the positive divisors of a squarefree integer, it derives two different procedures:

- For greatest common divisor, a selected mark can be retained or erased.
- For squarefree multiplication, a selected mark can be retained or toggled.

The same derivation also determines when a mark may denote a parity test and when it must denote prime divisibility. Adding gcd to a multiplication task can invalidate a previously adequate interpretation of the marks, even though those marks still encode every native element. Rearranging them cannot fix the failure.

The exact construction theorem concerns **faithful, memoryless operations acting independently on corresponding coordinates**. This is an explicitly chosen design class within a broader physical platform. It is not claimed to include every possible reader. The growing examples attain the minimum number of binary coordinates in that class; in fact, their number also attains the elementary information bound for storing one of their native elements. Neither reader time nor total design cost is claimed globally optimal.

The algebraic embedding used here is classical: separating congruences yield an embedding into the product of quotient algebras. Birkhoff states this correspondence in *Subdirect unions in universal algebra* (1944); see also Burris–Sankappanavar, II§8, Lemma 8.2. The contribution here is the explicit operation-discovery contract, its executable realization, the classification of admissible readings, and the comparison of tasks. No new universal-algebra representation theorem is claimed. [R1, R2]

## 1. What is supplied, and what is not

### 1.1 Native input

A finite source is a finite nonempty set \(A\), native names for its elements, and a finite signature \(\Sigma\) of deterministic total operations

\[
f^A:A^{r_f}\longrightarrow A.
\]

The input gives exact operation tables, or an effective native specification from which the required finite tables can be obtained. Generating those tables is preparation work. A family may instead come with laws and a proved construction of its quotients; §§4–6 provide such constructions for every size in their stated families.

The recurring use is evaluation of designated native operations and finite terms on subsequently supplied operands. When the answer is a native element, returning its native name is part of the task. Scalar observations, such as distance, require an additional proved decoder; a small quotient is not assumed to answer every scalar query by itself.

Nothing in this interface assigns a mathematical meaning to a color, location, stroke, or motion. In the executable small examples, the derivation receives shuffled, opaque names and exact tables. It receives neither prime exponents nor an already chosen bit vector for each name.

### 1.2 Physical access, fixed across competing designers

Use a finite but extensible array of indexed, distinguishable binary cells. A reader/controller can:

1. sample a selected cell;
2. write either distinguishable state;
3. move an address cursor, branch on a sampled state, and execute a finite instruction sequence;
4. consult explicitly stored labels and finite program data.

Each source-dependent literal, program, dictionary, address map, and table is charged as stored information. Native-source access is available during preparation. Post-preparation operand encoding and result decoding are explicit, charged procedures, not free calls to the original operation.

This access realizes arbitrary finite computations on the available records. It therefore permits a native answer table, a symbolic algorithm, a global bit program, an operation on several registers, or the construction below. The low-level instruction set has no primitive named gcd, parity, intersection, advance, or mathematical rotation.

A register with \(q\) distinguishable states can use \(\lceil\log_2q\rceil\) cells. Alternatively, it can use a marker selecting one of \(q\) registered positions. In the latter medium, position selection and movement costs must be declared. Drawing its positions around a circle does not make angular measurement exact or free. The figures use exact discrete position indices; their plotted coordinates are illustrations.

Thus the platform does not select the decisive mathematical procedure. In particular, binary storage does not force coordinatewise Boolean operations: all cross-coordinate programs remain available to every competitor.

### 1.3 The construction class

The method searches for a map

\[
e:A\hookrightarrow B_1\times\cdots\times B_k,
\qquad e(a)=(h_1(a),\ldots,h_k(a)),
\]

and, for every native \(f\), previously unknown tables

\[
f_i:B_i^{r_f}\to B_i
\]

satisfying

\[
h_i(f^A(a_1,\ldots,a_{r_f}))
=f_i(h_i(a_1),\ldots,h_i(a_{r_f})).                 \tag{1}
\]

An output coordinate may depend on the corresponding coordinate of each operand, but not on their other coordinates. There is one encoding for each native element, with no hidden semantic state. Restrict \(B_i\) to the states actually used by \(h_i\), so \(h_i\) is surjective.

The designer declares a bound on \(|B_i|\), or a cost for it. Without such a restriction, taking \(k=1\), \(B_1=A\), and \(h_1=\mathrm{id}\) merely reproduces the original answer table. That is an admitted baseline, not the substantive result.

Independent coordinate operations are a declared design policy, not a consequence of all native tasks. The policy seeks operations that can be carried out by repeating a small local instruction. The equations derive which instruction and which tests can satisfy that policy. Failure means failure of this class; it does not mean that the source cannot be drawn or computed.

## 2. A construction theorem that leaves the local operation open

### Theorem 1 — joint derivation of meanings and operations

Let \(A\) be the finite total algebra above, and let a permitted local alphabet size be specified. A faithful design satisfying (1) exists exactly when there is a family of congruences \(\theta_1,\ldots,\theta_k\) such that

\[
|A/\theta_i|\text{ is permitted},\qquad
\bigcap_i\theta_i=\Delta_A.                       \tag{2}
\]

For each such family there is an effective construction of the operand encoding, all reader operations, native decoding, and a proof of correctness for every finite term. Conversely, every design in §1.3 arises this way, up to naming the states of each register.

Here a **congruence** is an equivalence relation satisfying, for each native operation,

\[
a_j\mathrel\theta b_j\ (1\le j\le r_f)
\quad\Longrightarrow\quad
f^A(a_1,\ldots,a_{r_f})\mathrel\theta f^A(b_1,\ldots,b_{r_f}).
\]

**Construction and proof.** Set

\[
B_i=A/\theta_i,\qquad h_i(a)=[a]_{\theta_i},
\]

and define

\[
f_i([a_1]_{\theta_i},\ldots,[a_{r_f}]_{\theta_i})
=[f^A(a_1,\ldots,a_{r_f})]_{\theta_i}.             \tag{3}
\]

The congruence condition makes (3) independent of the representatives. Equality of two complete profiles is equivalence in every \(\theta_i\); (2) therefore makes \(e\) injective. Its inverse on \(e(A)\) is a decoder, implementable by a stored dictionary or a proved structured rule. Equation (3) is exactly (1).

For the converse, define \(a\mathrel{\theta_i}b\) iff \(h_i(a)=h_i(b)\). If corresponding inputs have equal \(h_i\)-values, applying the deterministic \(f_i\) gives equal output values. Equation (1) then proves congruence compatibility. Surjectivity identifies \(B_i\) bijectively with the \(\theta_i\)-classes, and (1) forces its table to be (3). Injectivity of the full profile gives (2).

Finally, induction on a native term \(t\) proves

\[
e(t^A(a_1,\ldots,a_r))
=t^{\prod_i A/\theta_i}(e(a_1),\ldots,e(a_r)).     \tag{4}
\]

The variable case is the definition of \(e\); the operation case follows from (1) and the induction hypotheses. Every intermediate result remains in \(e(A)\), so repeated applications are justified, including arbitrary mixtures of the supported operations. No new appeal to the original table is needed during such evaluation. ∎

The proof is the separating-congruence construction from universal algebra, specialized to a reader contract. [R1, R2]

### 2.1 A reproducible discovery procedure

For each partition of \(A\) into at most the permitted number of classes, assign temporary class indices \(h(a)\). For each \(f\), start with an entirely unassigned local table. For every native input tuple, impose

\[
\text{table}_f(h(a_1),\ldots,h(a_{r_f}))
\mathrel{:=}h(f^A(a_1,\ldots,a_{r_f})).            \tag{5}
\]

Reject the partition exactly when a previously assigned entry receives a different value. Because \(h\) is surjective, every local input tuple has native representatives, so a surviving table is total and uniquely determined. This is a direct algorithm for checking the congruence condition and deriving (3).

For binary cells and a binary native operation, (5) leaves **all sixteen** possible four-entry tables eligible. The algorithm does not choose a table from a list labeled AND and XOR. It infers the entries from the source, rejecting inconsistent interpretations of the cell.

Next, each surviving partition separates some unordered pairs of native elements. Choose partitions whose separated pairs cover all \(\binom{|A|}{2}\) pairs. Minimizing the number of binary coordinates is an exact finite set-cover problem. Other declared additive descriptor costs give the corresponding weighted problem. This is an optimum for that objective and those quotient candidates, not automatically an optimum for geometry, execution time, or arbitrary physical programs.

There are finitely many partitions. Testing one takes at most one pass through each native operation table, using class-tuples as keys. Enumerating partitions and selecting a separating family can be exponentially expensive or worse in the input cardinality. The general algorithm is an effective completeness result; the family classifications below provide more informative and more efficient constructions.

### 2.2 From a derived table to a physical operation

A finite decision program can sample the local operand states and write the table's result. Its program data are the derived table. For binary operations, the four output bits can be reused at every coordinate having that same table.

There is also a common way to expose the action geometrically. Fix the second local operand \(v\), and derive the unary transition

\[
T_v(u)=f_i(u,v).
\]

Draw registered states and the arrows of \(T_v\). A permutation cycle licenses movement around its registered positions; a swap licenses toggling; a constant map licenses resetting. These descriptions come from the **derived transition function**. The common construction does not select a different complete renderer by the source's name.

How to draw or actuate those transitions remains an implementation choice. A graph, a detented mechanism, a truth-table card, and a bit program can implement the same derived operation. The task warrants the transition; costs and access determine which implementation is preferable.

The executable implementation pass makes this distinction inspectable. For every derived \(q\)-state transition \(T\), it checks whether all \(T(u)\) are equal; if so, it emits that reset. Otherwise it checks whether every \((T(u)-u)\bmod q\) has the same value \(\delta\); if so, it emits \(u\mapsto u+\delta\pmod q\). Otherwise it retains the exact finite table. All local input tuples are checked against the uncompressed tables. These compression patterns are declared implementation choices after semantic derivation, and the table fallback preserves every finite function. No operation name or native-domain label selects a pattern.

### 2.3 What is necessary beyond this class

For an implementation with one closed, canonical encoding per native element and exact commuting operations, native identities hold on those encoded states, whether or not its operations are coordinatewise. In a more general implementation with several encodings or retained history, identities need hold only after native decoding, or on the quotient by indistinguishability under permitted future observations. A controller can, for example, increment an irrelevant counter forever while its decoded selection returns after one native cycle. Invertibility, idempotence, period, and distinguishability constrain the native-decoded behavior; particular colors, coordinates, and gestures do not follow.

A decoder may keep additional information. If a task observes only some native distinctions, a design need only preserve distinctions visible through permitted future operations and observations. This can be formalized by equality of all contextual observations. The equality condition in Theorem 1 is appropriate for the tasks returning arbitrary native elements here; it is not imposed on every possible scalar-only task.

There cannot be a unique operation chosen by native semantics alone. Given a correct encoding \(e\), an \(r\)-ary operation \(U\), and a physically realizable bijection \(b\) of its valid states, use the recoding \(b\circ e\) and define \(U'(b(z_1),\ldots,b(z_r))=b(U(z_1,\ldots,z_r))\). The result is equally correct. Its recoding work must be charged, but semantics alone cannot distinguish it. An origin, coordinate order, basis, glyph choice, or cost criterion can break such ties.

## 3. The cycle diagnostic, including the distance-only task

Let \(X\) have \(n>2\) labeled elements and let \(s\) be a single \(n\)-cycle. Put

\[
d_s(x,y)=\min\{k\ge0:s^k(x)=y\text{ or }s^{-k}(x)=y\}.
\]

### 3.1 Exactly what each task must recover

**Proposition 2.** For two \(n\)-cycles on the same labeled set,

\[
d_s=d_t\quad\Longleftrightarrow\quad t=s\text{ or }t=s^{-1}.
\]

**Proof.** The pairs at distance one recover the undirected labeled cycle. Its two consistent orientations give its two successor permutations, including when \(n=3\). Reversing the orientation preserves all undirected step counts. ∎

Thus distance determines labeled adjacency, but not which of its two cyclic orientations is the designated advance. Advance determines \(s\) itself. Conditional on a known distance function, exactly two sources remain, so one binary choice, equivalently the direction of one edge, suffices to add advance. The number of possible sources is \((n-1)!\), while the number of distance functions is \((n-1)!/2\).

This information statement concerns the **entire accessible source-dependent record**, including its legend and interpreter. It does not require a distance drawing to discard orientation. If it already records which direction means \(s\), it can serve both uses without adding information.

For a distance-only construction, recover the undirected cycle and choose either orientation \(r\) by a declared tie-break. For a construction using \(s\) directly, the true orientation is retained. Both are correct for distance. Only the latter automatically supports the designated advance.

### 3.2 What the common quotient construction derives

**Proposition 3.** The congruences of the unary algebra \((X,s)\) correspond to divisors \(d\mid n\). The quotient has \(d\) states, and its induced operation is a single \(d\)-cycle. A family of these quotients is faithful exactly when

\[
\operatorname{lcm}(d_1,\ldots,d_k)=n.             \tag{6}
\]

**Proof.** Choose \(x_0\) and identify \(s^j(x_0)\) with \(j\in\mathbb Z/n\mathbb Z\). Compatibility with \(s\), together with \(s^n=\mathrm{id}\), gives compatibility with every positive and negative translation. If \(H\) is the equivalence class of zero, translation invariance makes \(H\) a subgroup: for \(a,b\in H\), translating \(a\sim b\) by \(-b\) gives \(a-b\sim0\). Every subgroup is the set of multiples of a divisor \(d\mid n\). The quotient is residue modulo \(d\), with successor adding one modulo \(d\). Two joint profiles agree precisely when their difference is divisible by every \(d_i\), which proves (6). ∎

This proves an operation distinction before placement: every nontrivial quotient requires periodic advance. Independent binary coordinates cannot implement an \(n\)-cycle for \(n>2\), since their quotient periods have lcm at most two. A binary counter with carries remains possible on the same physical platform, but it is a cross-coordinate program.

More generally, independent registers of at most \(q\) states suffice exactly when every maximal prime power dividing \(n\) is at most \(q\). Necessity follows from (6): some factor must supply each prime power. Sufficiency follows by using those prime powers as the quotient sizes. This is a classification of independent-register implementations, not a restriction on arbitrary binary computation.

### 3.3 A justified turn, wrap, or lookup

The \(n\)-state quotient has exactly one cycle of transitions. Arrange its states in that transition order at \(n\) registered positions on a wheel. The derived operation becomes one detent of rotation. Equivalently, use indices \(0,\ldots,n-1\) and the wrap rule

\[
j\mapsto\begin{cases}j+1&j<n-1,\\0&j=n-1.\end{cases}
\]

The wheel and wrap rule implement the same derived quotient transition. An explicit successor table also does so. Neither the wheel origin nor its clockwise drawing orientation is forced by the native cycle. The origin is movable by native automorphisms, and reflection conjugates the two drawing orientations.

For exact positions \(k(x)\in\mathbb Z/n\mathbb Z\), distance is obtained by

\[
d_s(x,y)=\min(r,n-r),\qquad
r=(k(y)-k(x))\bmod n.                           \tag{7}
\]

Alternatively, count ticks along both arcs. The physical chord length is not the native distance. A factor of size \(d<n\) does not by itself determine (7); reconstructing \(k\) from several factors, or looking up its unique full profile, is additional charged work.

### 3.4 The exact fixed-displacement obstruction

Suppose an injective placement \(p:X\to\mathbb R^r\) promises

\[
p(sx)=p(x)+v
\]

for one fixed nonzero displacement \(v\). Iterating gives \(p(x)=p(x)+nv\), so \(v=0\), a contradiction. Even allowing \(v=0\) would make all vertices of the orbit coincide.

The obstruction is to fixed translation in ordinary real coordinates under the displayed equality. It does not exclude rotations, modular translations, finite permutations, stateful programs, or lookup. The induced operation on decoded selections has period exactly \(n\). On a closed canonical set of one encoded state per native element, the physical operation also has period exactly \(n\); retained history can prevent literal physical repetition. No claim concerns every physical state.

### 3.5 Native transcript

The fixed source orbit is

\[
\text{Alder}\to\text{Fir}\to\text{Cedar}\to\text{Ginkgo}
\to\text{Birch}\to\text{Elm}\to\text{Dogwood}\to\text{Alder}.
\]

The convention is constructed before the queries below. Its exact registered positions are those seven successive indices.

| Native request | Reader actions on the figure | Native answer |
|---|---|---|
| Distance from Fir to Elm | Count the backward arc Fir, Alder, Dogwood, Elm: three steps; the other arc has four | \(3\) |
| Advance Cedar once | Move one detent in the indicated direction | Ginkgo |
| Advance Cedar seven times | Read Ginkgo, Birch, Elm, Dogwood, Alder, Fir, Cedar | Cedar |
| Reverse the indicated direction | Distances stay the same; one advance from Cedar now reads Fir | Distances unchanged, different advance |

![Cycle figure: exact discrete indices, two arcs, and a directed advance](figures/cycle.png)

## 4. A growing native arithmetic family

Let

\[
P=p_1\cdots p_m
\]

be a product of distinct primes, and let \(A_P\) be the \(N=2^m\) positive divisors of \(P\). The two tasks use exactly this same set of integers:

\[
M(a,b)=\gcd(a,b),\qquad
G(a,b)=a\star b=\frac{ab}{\gcd(a,b)^2}.          \tag{8}
\]

The second expression is again a squarefree divisor of \(P\). Its identity is \(1\), and \(a\star a=1\). The identity for gcd on \(A_P\) is \(P\), and \(M(a,a)=a\).

The source can be given by its native integer specification or by tables with completely opaque labels. In the latter case the algorithms below recover a generating basis or meet-atoms from the tables. The integer description is used for readable transcripts, not to supply the algorithm's cell meanings in advance.

If only \(P\) is supplied, obtaining its prime factors or enumerating \(A_P\) is charged preparation. No fast factorization claim is used. If the list of distinct primes is supplied as native input, verifying it and constructing conversions are still part of the declared input/preparation contract.

### 4.1 Derive the operation table, not merely a placement

Take any nonconstant binary quotient map \(h\). Because it is surjective, every assignment of local Boolean operands has native representatives. Consequently every native identity is an identity of the induced two-state table.

For \(G\), name \(h(1)\) by zero. The identity law gives \(g(0,u)=g(u,0)=u\), and \(a\star a=1\) gives \(g(u,u)=0\). These equations force

\[
g(0,0)=0,\quad g(0,1)=g(1,0)=1,\quad g(1,1)=0.
\]

The previously unknown local operation is XOR. Reversing the two state names gives its conjugate XNOR table.

For \(M\), name \(h(P)\) by one. Its identity law gives \(m(1,u)=m(u,1)=u\), and idempotence gives \(m(u,u)=u\). These force

\[
m(0,0)=m(0,1)=m(1,0)=0,\qquad m(1,1)=1.
\]

The local operation is AND; reversing the two state names gives OR. Thus the table is selected by the laws, up to naming the two physical states.

Currying these tables makes the physical distinction explicit:

| Derived native task | Second local operand \(0\) | Second local operand \(1\) |
|---|---|---|
| Gcd | Reset the first state to \(0\) | Leave the first state unchanged |
| Squarefree multiplication | Leave the first state unchanged | Swap the first state between \(0\) and \(1\) |

The same general register access can execute all four transitions. Their mathematical roles have not been supplied as physical primitives.

### 4.2 Derive what each binary mark means

Write \(\nu_i(a)=1\) when \(p_i\mid a\), and zero otherwise. These symbols are used to **classify the output of the derivation**, not as the input format of the opaque-table synthesis.

**Proposition 4 — all squarefree-multiplication quotients.** After fixing \(h(1)=0\), the nontrivial binary quotient maps for \(G\) are exactly

\[
h_S(a)=\sum_{i\in S}\nu_i(a)\pmod2,
\qquad\varnothing\ne S\subseteq\{1,\ldots,m\}.  \tag{9}
\]

**Proof.** Each divisor is the \(\star\)-product of the distinct primes dividing it. Since the derived two-state operation is XOR, a homomorphism is determined by its values on those primes, and its value on any divisor is their XOR. This gives (9). Conversely, prime exponents in \(a\star b\) are \(\nu_i(a)+\nu_i(b)\pmod2\), so each (9) obeys the required equation. Nonempty \(S\) makes it nonconstant. ∎

A family of such tests separates native divisors exactly when its incidence vectors span \(\mathbb F_2^m\). Indeed, two profiles agree precisely when their exponent-vector difference is in the kernel of the matrix of those incidence vectors. A trivial kernel is equivalent to rank \(m\). Thus any basis of the dual vector space gives a minimum \(m\)-cell design. There is no native reason to prefer one ordered basis when the source gives only this group law.

**Proposition 5 — all gcd quotients.** After naming the identity state by one, the nontrivial binary quotient maps for \(M\) are exactly

\[
h_c(a)=[c\mid a],\qquad c\mid P,\quad c>1.    \tag{10}
\]

**Proof.** The local operation is AND. Its preimage \(F=h^{-1}(1)\) is nonempty because \(P\in F\). It is closed under gcd. It is upward closed for divisibility: if \(a\mid b\) and \(h(a)=1\), then

\[
1=h(\gcd(a,b))=h(a)\wedge h(b)=h(b).
\]

Because the source is finite, \(c=\gcd\{a:a\in F\}\) belongs to \(F\). Every element of \(F\) is divisible by \(c\), and upward closure gives the converse. Hence \(F=\{a:c\mid a\}\). Nonconstancy forces \(c>1\). Conversely, \(c\mid\gcd(a,b)\) iff \(c\mid a\) and \(c\mid b\), proving (10). ∎

Every separating family of gcd tests must include \(h_{p_i}\) for every prime \(p_i\). To distinguish \(1\) from \(p_i\), (10) must have \(c\mid p_i\), and \(c>1\) forces \(c=p_i\). These \(m\) prime tests do separate all divisors. Consequently the minimum gcd profile is unique up to permuting its coordinates and reversing local state names.

Both tasks therefore need and attain \(m\) binary coordinates. The information lower bound is immediate: \(k\) binary cells have at most \(2^k\) possible profiles, so an injective encoding of \(2^m\) native elements requires \(k\ge m\). This is a minimum for selected-value storage, not a minimum for the whole apparatus, its labels, its preparation, or human effort.

### 4.3 A table-driven construction for all sizes

The exhaustive procedure (5) works on every finite input. For this growing family, it has structural specializations that avoid enumerating all \(2^{N-1}-1\) binary partitions.

For a promised Boolean meet table, derive

\[
a\le b\quad\Longleftrightarrow\quad M(a,b)=a.
\]

Find its bottom element and its atoms, meaning elements strictly above bottom with no element strictly between. Their native names are discovered from the table. For each atom \(p\), define \(h_p(a)=[M(p,a)=p]\). This is the prime-divisibility interpretation when the names are actual divisors. Order and atom extraction take \(O(N^2)\) table comparisons; checking the resulting profiles and all pair equations takes \(O(mN^2)\) Boolean work for a fixed number of binary operations.

For a promised elementary abelian group table, find its identity, start with the identity subgroup, and repeatedly choose an element outside the subgroup already generated. Multiplication by the new element forms a disjoint coset and doubles the generated subgroup. Recording the choice made at each doubling derives a basis and its binary coordinates from the table. At most \(m\) doublings are needed. A final check of all native pairs validates the complete homomorphism certificate, so a mistaken promise cannot silently validate a false encoding.

For both tasks together, derive meet-atoms and check both tables against the same profiles. The same local-table inference routine (5) validates every route. These are algebraic specializations of one construction, not a switch between renderers by a subject label.

## 5. The same drawing, a changed task, and a forced change of interpretation

Assume \(6\mid P\), and suppose initially only \(\star\) is required. Choose an invertible parity basis with first coordinate

\[
z_1(a)=[2\mid a]\oplus[3\mid a],
\]

and take another coordinate \(z_2(a)=[3\mid a]\), followed by the other prime tests. This is a faithful minimum-size \(\star\)-drawing, because \([2\mid a]=z_1(a)\oplus z_2(a)\). Its operation is coordinatewise XOR.

Now add the native task gcd while retaining the physical resources. The first coordinate cannot have any local gcd table at all:

\[
z_1(2)=z_1(3)=1,
\]

but

\[
z_1(\gcd(2,2))=1,
\qquad
z_1(\gcd(2,3))=0.                               \tag{11}
\]

The same local input \((1,1)\) would need two different outputs. Changing colors, spacing, coordinate order, or the shape of the figure does not repair (11). The problem is the meaning of the mark and the locality of its operation.

The actual table-driven replay finds another such witness without being given these two-prime coordinates. On the divisors of \(30\), its selected native group generators are \(10,3,15\), and the second derived coordinate is parity of divisibility by \(2,3,5\). Operand pairs \((10,1)\) and \((10,15)\) both give local inputs \((0,0)\), but their gcds are \(1\) and \(5\), whose local values are zero and one. The saved receipt records the two conflicting assignments.

![A synthesized parity coordinate fails the added gcd task](figures/locality.png)

**Proposition 6.** Up to exchanging the two state names, the common nontrivial binary quotients for \(\star\) and gcd are exactly the prime-divisibility tests.

**Proof.** In the normalization of (10), a gcd quotient has the form \(h_c\). If \(c\) has at least two prime factors, split all its prime factors into two nonempty sets with products \(a,b\). Then \(h_c(a)=h_c(b)=0\), but \(a\star b=c\) has value one, contradicting XOR preservation. If \(c=p\) is prime, its divisibility test is both (9) and (10). ∎

There are three fully specified repairs:

1. **Change the coordinate meanings to prime tests.** The same \(m\) cells then support both tasks. Use the inferred AND table for gcd and XOR table for \(\star\). The two tables require eight output bits in total and a supplied task selection. No extra selected-value bits are needed.
2. **Keep the old parity meanings and allow cross-coordinate computation.** If \(z=B\nu\), compute \(B^{-1}z\) for each operand, apply AND, and apply \(B\) to the answer. Straight matrix evaluation uses at most \(3m(m-1)\) XOR operations and \(m\) AND operations, with at most \(2m^2\) stored matrix bits. This is an upper bound; sparse bases can cost less. It is not an \(\Omega(m^2)\) lower bound.
3. **Store both profiles.** This adds \(m\) redundant data bits per selected divisor, together with the conversion or loading procedure. It retains direct local operations for both conventions.

No new mathematical information about a selected divisor is needed in the first two repairs: the old parity basis was already injective. The new task forces an additional distinction in the **local interpretation**, or additional communication between coordinates.

### 5.1 A stronger arrangement-only obstruction

A fixed coordinatewise AND operation cannot implement a nontrivial exponent-two group by any injective encoding, regardless of how many coordinates or what layout is used. For every native \(a\), it would imply

\[
e(1)=e(a\star a)=e(a)\wedge e(a)=e(a).
\]

Similarly, fixed coordinatewise XOR cannot implement gcd faithfully, because

\[
e(a)=e(\gcd(a,a))=e(a)\oplus e(a)=0
\]

for every \(a\). These are failures of the interpreted operation, not arrangement problems.

A general interpreter can nevertheless implement both by reading different derived table data. Its low-level code can remain the same. The semantic operation has changed, and those table data must be counted.

### 5.2 An optional exact cost when the command cannot be external

If one insists on one unparameterized physical binary operation \(F\), with separate injective encodings \(e_M,e_G\) and no externally supplied task command, their image sets intersect in at most one state. A shared state \(z\) would satisfy

\[
F(z,z)=z\quad\text{and}\quad F(z,z)=e_G(1),
\]

so every shared state equals \(e_G(1)\). At least \(2N-1\) physical states are required. For \(N=2^m\), this requires \(m+1\) binary cells when \(m\ge1\). A mode bit together with \(m\) prime coordinates attains that bit bound. With an external task selection, the mode need not be stored in each operand and \(m\) cells suffice. The lower bound concerns this stated single-operation contract only.

## 6. Readable native transcripts and repeated use

Use \(P=30030=2\cdot3\cdot5\cdot7\cdot11\cdot13\). After joint derivation, a marked cell in column \(p\) means \(p\) divides the selected native integer. The registered positions are aligned by the derived quotient, not by an assumed semantic role of left or right.

| Native divisor | 2 | 3 | 5 | 7 | 11 | 13 |
|---|---:|---:|---:|---:|---:|---:|
| \(110\) | 1 | 0 | 1 | 0 | 1 | 0 |
| \(1155\) | 0 | 1 | 1 | 1 | 1 | 0 |
| Gcd result | 0 | 0 | 1 | 0 | 1 | 0 |
| Squarefree-product result | 1 | 1 | 0 | 1 | 0 | 0 |

**Gcd transcript.** Load the first profile. The zero columns of the second profile instruct resets; its one columns instruct identity. The remaining marks are in columns \(5,11\). Decode their native product as \(55\). Applying the same second operand again leaves those marks unchanged, so \(\gcd(\gcd(110,1155),1155)=55\).

**Squarefree-product transcript.** Load the first profile. Toggle exactly the columns marked in the second: \(3,5,7,11\). The resulting marks are \(2,3,7\), which decode as \(42\). Toggling the same columns again restores \(110\). Native verification gives \(110\cdot1155/55^2=42\), and \(42\star1155=110\).

These intermediate profiles explain the repeated operations. For the native maps \(R_b(a)=M(a,b)\) or \(R_b(a)=G(a,b)\), respectively,

\[
R_b^2=R_b\quad\text{or}\quad R_b^2=\mathrm{id}.
\]

For varying operands, associativity gives \(R_cR_b=R_{M(b,c)}\) or \(R_cR_b=R_{G(b,c)}\). Equation (4) proves that the derived register operations have exactly those meanings.

![The same prime-profile drawing supports two derived operations](figures/divisors.png)

The executable compiles and saves certificates before issuing transcript queries. Its readback routine receives only the operand profiles, the small derived tables, and the native-name decoder. All native pairs are checked against the independent arithmetic definitions during certificate validation, before those transcript queries. The complete pair checks establish the certificate on their finite inputs; the proofs above establish the family result for arbitrary \(m\).

## 7. Cost and translation ledger

### 7.1 What the translators contribute

| Stage | Supplied or introduced | Charge and limitation |
|---|---|---|
| Native semantics to finite table | Exact values of the native operations, or source algorithms to produce them | All evaluations and table storage; an infinite semantic description is not assumed to become a finite table for free |
| Table to quotients | Equivalence tests and induced local tables, jointly inferred by (5) | Exhaustive search in general; structural extraction for the proved families |
| Quotients to figure | Names for classes, register positions, alignment of corresponding coordinates | Labels, address data, space, precision, and construction; geometry is a chosen implementation of the derived transition |
| Native input to profile | Evaluation of \(h_i\), or an input dictionary | Divisibility tests, factor conversion, or dictionary access are charged |
| Profile operation | Derived finite transitions | Cell samples, writes, controller instructions, and any global work are charged |
| Profile to native answer | Inverse encoding | A dictionary lookup or product of indicated primes; no free native-answer oracle |

For an opaque set of \(N=2^m\) names, storing all input profiles uses \(Nm\) data bits, before names and index metadata. Output decoding can use an inverse array indexed by an \(m\)-bit profile, using \(N\lceil\log_2N\rceil\) identifier bits. Both dictionaries are stored lookup data. They record one code per native element, not one result for every native pair.

If the source names are actual divisors and the prime factor list is available, the \(m\) primes and a uniform divisibility/product procedure can replace those dictionaries. That saves stored profiles while moving work into operand encoding and result decoding. The table-backed executable uses dictionaries; the hand-readable arithmetic figure uses the structured prime legend. Their storage costs must not be conflated.

The reference JSON repeats a four-entry table at each coordinate for readability. For the joint binary design that is \(8m\) table-output bits before JSON, labels, and metadata, rather than the eight bits of a shared-table implementation. Its reader also constructs an inverse profile-to-name dictionary on initialization; that construction and the native-name lookup are charged preparation/loading work. The separate transition compressor interns equal programs and verifies its compressed operations against these tables. No actual file-size optimum is claimed.

### 7.2 Reader costs in a declared bit-cell model

Consider two operand profiles already loaded into distinct arrays, a fresh result array, and a controller implementing one four-entry table. A simple fused sweep uses two input samples and one output write per coordinate: at most \(2m\) samples and \(m\) writes, plus \(O(m)\) branch/address instructions. The same output table is reused at every coordinate. This yields an \(O(m)\) bound for either task on loaded profiles.

When the controller learns the two operands **only** through these input-cell probes, with no supplied identifiers or dictionary shortcut, \(2m\) input probes are necessary in the worst case for both tasks. For XOR, flipping any unprobed input changes its corresponding output. For AND, on the all-one operands, flipping any unprobed input changes the output. This is a probe bound under that stated input-access assumption, not a lower bound on every conceivable physical gesture. Writing a fresh result and selecting addresses are separate charges.

An in-place erasing reader can use a different count: sample the second operand and reset the first when that sample is zero. An in-place toggle reader also samples the old first state where it must toggle. Both are allowed on the platform. This is why the report does not identify the fused sweep with a universal time optimum.

If one hardware or physical gesture changes many aligned cells, its parallel depth may be one, but its extent, required alignment, number of changed cells, and actuation mechanism remain declared resources. If a word machine packs the \(m\) bits into one word and supplies bitwise operations, the operations take a constant number of word instructions. A symbolic method receives the same benefit.

The end-to-end accounting is

\[
C_{\mathrm{select}}+C_{\mathrm{encode}}(a)+C_{\mathrm{encode}}(b)
+C_{\mathrm{operate}}+C_{\mathrm{decode}}.
\]

For integer operands, an encoding by \(m\) divisibility tests costs those tests on the integer bit lengths. Decoding costs the multiplications forming the selected product. This can dominate the \(m\)-cell operation. No uncharged factoring, divisibility, arithmetic, or native-name recognition is hidden in a gesture.

### 7.3 Cycle costs

From an explicit successor table, traversing the orbit builds the index/name association using \(n\) successor accesses and \(O(n\log n)\) identifier/index bits, excluding literal name lengths. A labeled wheel has \(n\) registered marks. A fixed minimum separation requires growing extent; a fixed extent requires increasingly fine positional resolution.

Tick counting uses actual movements. An exact index reader uses (7), with index retrieval, modular subtraction, comparison, and decoding charged. One detent of advance is one movement only in a medium that supplies that detent. Its generic binary implementation needs address/index manipulation; it does not gain a free real-number operation from the illustration.

A full distance table uses \(n^2\lceil\log_2 n\rceil\) bits before labels. A successor table uses \(n\lceil\log_2 n\rceil\) bits. The wheel can support both tasks without the distance table, but a symbolic cyclic index supports them with the same mathematical formula.

## 8. Comparisons required by the request

| Competitor, with the same underlying access | Storage/preparation | Reader work and conclusion |
|---|---|---|
| Ordinary symbolic method | Native integers and their algorithms; or the same derived index/prime normal form | Euclidean gcd and the arithmetic definition (8) remain valid. On prime profiles, symbolic AND/XOR is exactly the same computation as the figure. On cyclic indices, (7) is the same distance computation. No general speed superiority is claimed. |
| Complete search in a fixed instruction language | Enumerates programs, encodings, tables, and resource-bounded records | It includes every compiled design here. Its best attainable cost cannot exceed the cost of this construction. The contribution is a structural derivation, classification, and certificate, not an unattainable optimum beyond that search. |
| Native answer-table diagram | For one binary operation on \(N\) named elements, \(N^2\lceil\log_2N\rceil\) answer bits before labels and indexing | A direct indexed result fetch is available when equally available to the other methods; address formation and output decoding still count. The quotient design replaces pair answers with per-element profiles and constant-size local tables in the proved families. |
| Diagram executing the native definition | A labeled cycle graph; or an integer arithmetic flowchart for gcd and (8) | Following graph edges and counting gives the cycle tasks. Arithmetic flowchart execution gives the divisor tasks. The quotient figures instead supply proved local movements/reset/toggle instructions, without evaluating gcd or (8) during the profile operation. |
| Derived quotient figure | Small quotient tables plus profiles/dictionaries or a structured legend; general search may be expensive | Operations and mark meanings follow from native compatibility. Small local programs are reusable on all operands. Native conversion remains charged. |

In an indexed word-RAM model, a full native table can answer a binary operation by one result-word fetch after the operand identifiers are available. Under that same model, packed prime profiles and the derived tables can also be manipulated by constant-size word operations when the word is large enough. In a bit-cell model the bit-level work is charged on both sides. Neither model should be mixed selectively to manufacture an advantage.

The source-operation tables used for opaque-input synthesis are themselves large. Their preprocessing cost is not erased merely because the final reader omits them. Conversely, native integer formulas or family laws can generate the small-profile construction without materializing every pair answer; the proof of that structural route is part of the result.

The finite program-search result in Q119 already supplies a general bounded discovery baseline. Q126 supplies a derivation after particular affine measurement policies are fixed. Here the unknowns in (5) include the local operation and the operand equivalence classes, while the classifications show which native laws force their change. This is the additional step, rather than another optimization of arrangement after an interpretation has been chosen. [R3–R5]

## 9. Reproduction and verification

The core derivation and checking programs use Python's standard library. The theorem permits nullary operations as well; the supplied finite-table engine implements positive arities. Its general partition enumerator has an explicit limit of eight native elements for reproducible exhaustive runs, while structural certificates are checked on growing inputs through 256 elements. The engine provides:

- exhaustive congruence enumeration on small finite algebras;
- joint inference of every eligible binary predicate and local table;
- exact minimum separation by binary quotients on the small examples;
- structural, table-driven derivation of Boolean-group and Boolean-meet profiles on larger examples;
- a reader that evaluates only the compiled profiles and local tables;
- native verification, iteration checks, and transcripts;
- figures generated from the same fixed conventions.

The executable source, its checks, certificates, transcripts, and figures are included with this report. Run `python3 replay.py`; add `--figures` in an environment with `matplotlib` to regenerate the illustrations. The replay instructions and exact observed results are recorded in `README.md` and `verification.json`.

The completed replay reports:

| Verification | Observed result |
|---|---|
| Unit checks, including every two-input Boolean table before constraints | 21 passed; no failures or errors |
| Exhaustive binary inference on eight opaque native names | 127 normalized nonconstant predicates tested per task; 7 gcd quotients, 7 group quotients, 3 joint quotients |
| Exact minimum binary coordinate count for each eight-element task | 3 |
| Exhaustive cycle partitions at sizes 6, 7, 8 | 203, 877, 4140 partitions; quotient sizes exactly the divisors of the cycle size |
| Growing table-derived arithmetic cases | 24 cases, ranks 1–8, up to 256 native elements; 349,520 native-operation input tuples checked |
| Saved reader certificates | 18 |
| Compressed-mechanism equivalence | All 361 local input tuples checked across those certificates |
| Queries selected after the certificate file was saved | 20 divisor-operation queries and 5 cycle-distance queries, independently verified |

The compressed reader executes Dogwood's index \(6\) as \((6+1)\bmod7=0\), then decodes Alder, without fetching the successor table. Across all saved certificates, the inferred controlled actions reduce to resets and modular shifts; the tests also cover arbitrary tables that require the exact fallback.

Examples selected by the post-compilation query generator include

\[
\gcd(715,15)=5,\qquad715\star15=429,
\]

and

\[
\gcd(105,70)=35,\qquad105\star70=6.
\]

The record saves the certificate's SHA-256 before those queries and the deterministic query seed. Their independence from preparation is also explicit in `replay.py`: query operands are selected only after saving and re-reading the certificate.

The mathematical proofs cover all sizes satisfying their hypotheses. Exhaustive finite checks validate the implementation and supplied certificates; they are not presented as a replacement for those proofs.

## 10. Boundaries and completion

The following distinctions prevent stronger claims than the construction warrants.

1. **Discovery versus a preselected operation.** The input gives native operations; it gives no local table or cell predicate. Equation (5) solves for both. The primitive program interpreter is fixed, but its source-derived operation data are counted and visible.
2. **Construction class versus physical possibility.** Theorem 1 is complete for faithful, canonical, memoryless coordinatewise designs. Global programs, several encodings of one native element, and hidden history lie outside its converse and remain available competitors.
3. **Nontriviality versus lookup.** Unbounded quotient size admits the native answer table. The growing divisor families instead use two-state quotients and constant-size derived tables while \(|A_P|=2^m\) grows.
4. **Required semantics versus chosen implementation.** Periodicity, invertibility, idempotence, and contextual distinctions are required of native-decoded behavior. Their literal physical identities require a closed canonical encoding. Wheels, wraps, colors, origin choices, coordinate orders, and table interpreters are implementation choices.
5. **What distance forgets.** Reversal identifies two possible source permutations for the distance task. It does not identify distinct labeled vertices within one source, and it does not forbid retaining orientation.
6. **What task expansion changes.** A parity basis already preserves the full native divisor. Adding gcd forces prime tests for a local reading, or requires cross-coordinate computation; it need not add information about the divisor.
7. **Optimization.** Minimum binary selected-value storage and finite pair-cover optima are proved under their stated contracts. No optimum over arbitrary media, human cognition, or all program costs is asserted.
8. **Third-subject obligations.** Supply exact native operations and the observation interface; derive enough permitted-size congruences to separate required distinctions; prove the source translation; implement the induced tables; account for encoding and native decoding. Failure of small quotients is a precise obstruction to independent small registers, not to every drawing.

All requested deliverables are supplied: an open-operation starting contract; a construction theorem and converse; the complete cycle diagnostic; growing arithmetic families; a same-element task expansion that changes the permitted interpretation; figures and native transcripts; reproducible derivation; comparisons against symbolic, fixed-language-search, native-definition, and answer-table methods; and explicit limits on discovery and optimality.

### References

- **R1.** Garrett Birkhoff, *Subdirect unions in universal algebra*, Bulletin of the American Mathematical Society **50** (1944), 764–768. [Primary paper](https://projecteuclid.org/journals/bulletin-of-the-american-mathematical-society/volume-50/issue-10/Subdirect-unions-in-universal-algebra/bams/1183506230.pdf).
- **R2.** Stanley Burris and H. P. Sankappanavar, *A Course in Universal Algebra*, 2012 online update, II§8, especially Lemma 8.2. [Author-hosted text](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf).
- **R3.** Project Q119, *Discovering task displays across presentations*, pinned source `253aed4`. [Project record](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q119.md).
- **R4.** Project Q126, *Derive an incidence or magnitude reading from the same spatial substrate*, pinned source `253aed4`. [Project record](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q126.md).
- **R5.** Project Q150 request, *Derive a graphical language for instances from the structure of a subject*, pinned source `253aed4`. [Project request](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/docs/research/open/Q150-request-01.md).
