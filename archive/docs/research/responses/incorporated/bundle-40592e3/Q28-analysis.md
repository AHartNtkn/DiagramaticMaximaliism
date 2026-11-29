# Q28 — Verified partial classification and planar obstruction theorems

## Status

**Q28-request-01 is partially resolved.** The linked ternary/quaternary WNU test is sufficient for every finite library. It is also necessary on Boolean domains, on libraries with a Mal’tsev polymorphism, when all lists of two and three values can be imposed, when each slot has at most two possible values, and under the unary hypotheses in §17. In those classes a positive answer returns `max(3,r)`. Sections 18–19 give further ways to prove unbounded width by inspecting a three-terminal disk relation. Sections 20–21 specify when splitting wires or restricting the domain transfers that conclusion and give counterexamples to both unrestricted inferences. For arbitrary finite domains the report establishes neither a terminating recognizer nor undecidability.

One sufficient route to a full resolution would prove that every pinned finite language that fails the ordinary bounded-width criterion also has unsatisfiable **legal planar** instances with stable families of arbitrarily large width. That implication is unproved here. The original decision problem could also have a different characterization; no result below rules that out or assumes the implication.

Write

\[
\Gamma^+=\Gamma\cup\{\{a\}:a\in D\},\qquad
r=\max\bigl(\{0\}\cup\{\operatorname{arity}(R):R\in\Gamma\}\bigr).
\]

All planar constructions respect the specified clockwise orders. Reflections of a supplied table are never assumed available. Multiple edges, repeated variables in one constraint, and unrestricted variable degree are allowed.

### Results established in this report

| Input or verified hypothesis | Answer supplied here | Bound or certificate |
|---|---|---|
| One-element domain | YES | `max(2,r)` |
| Boolean domain | Complete classification | AND, OR, or majority preserves every table iff YES; return `max(3,r)` |
| Arbitrary domain with linked WNU pair | YES | Return `max(3,r)` |
| Arbitrary domain with a Mal’tsev polymorphism (§15), including all affine coset tables over a common finite abelian group | Complete classification | Majority iff YES, returning `max(3,r)` |
| Lists of size two and three have disk definitions, or each argument slot has at most two possible values (§16) | Complete classification | Linked WNU pair iff YES |
| All unary disk relations have size 0, 1, or the full domain size (§17), or the domain has three values and all primitives are 2-decomposable | Complete classification | Linked WNU pair iff YES |
| Supplied legal full-domain crossover | Complete classification | Linked WNU pair iff YES |
| Supplied nontrivial ternary quasigroup table | NO | Legal crossover plus the cancellation proof in §8 |
| Supplied full inverse image of a nontrivial Latin relation | NO | Planar quotient construction in §9 |
| A pairwise-full ternary disk table with nontrivial Latin image (§19) | NO | Finite fiber saturation constructs a §9 witness |
| Three concrete repair rows in a ternary disk with a common nonzero abelian charge (§18) | NO | Planar counting disks and grid strategies |
| Pinned Clebsch graph or reflexive four-cycle | NO | Explicit planar Boolean parity definitions in §§10 and 12 |
| Arbitrary domain failing the WNU test, with none of these negative certificates | Unresolved here | No complete criterion or undecidability proof is claimed |

## 1. The exact consistency property

For an instance with variable set \(V\), a stable family of width \(k\) is a family

\[
H_S\subseteq D^S\qquad(S\subseteq V,\ |S|\le k)
\]

such that:

1. Every \(h\in H_S\) satisfies every constraint whose set of argument variables is a subset of \(S\), including singleton pins.
2. If \(T\subseteq S\), then \(h|_T\in H_T\) for every \(h\in H_S\).
3. If \(|S|<k\), \(v\in V\setminus S\), and \(h\in H_S\), then some \(g\in H_{S\cup\{v\}}\) restricts to \(h\).

“Nonempty” means \(H_\varnothing=\{\varnothing\}\). This implies that every indexed \(H_S\) is nonempty, by successive extensions.

The algorithm in the request computes the greatest such family. Every stable family survives every deletion round, by induction on the rounds. Conversely, a nonempty fixed point satisfies the three conditions. Thus an explicit stable family is sufficient to certify failure of the algorithm on an unsatisfiable instance. This is the same partial-homomorphism strategy formalism used in [2, §3.1].

For fixed \(k\), the initial number of assignments is at most

\[
\sum_{j=0}^{\min(k,|V|)}\binom{|V|}{j}|D|^j.
\]

Testing and deleting assignments is therefore effective. This fact concerns one finite instance; it supplies no bound on the size of a counterexample library instance.

## 2. A terminating sufficient test for every finite domain

### The finite condition

Enumerate functions

\[
v:D^3\longrightarrow D,\qquad w:D^4\longrightarrow D
\]

and check the following identities for all \(x,y\in D\):

\[
\begin{aligned}
v(x,x,x)&=x, &w(x,x,x,x)&=x,\\
v(y,x,x)&=v(x,y,x)=v(x,x,y),\\
w(y,x,x,x)&=w(x,y,x,x)=w(x,x,y,x)=w(x,x,x,y),\\
v(y,x,x)&=w(y,x,x,x).
\end{aligned}
\]

Check that each function preserves every relation of \(\Gamma\): applying it coordinatewise to any suitable list of rows must produce another row. Idempotence already ensures preservation of all singleton pins.

There are at most \(|D|^{|D|^3+|D|^4}\) function pairs, so this test terminates. Its purpose is decidability, not efficiency.

**Proposition 1.** If a pair passes, return

\[
\boxed{k=\max(3,r).}
\]

This is a valid bound for all instances, and hence for all legal planar instances.

The implication is the finite idempotent bounded-width theorem and its ternary/quaternary characterization [1, Theorems 2.7–2.8]. The numerical bound for the particular strategy algorithm is also stated directly in [2, Theorem 1]. Failure of this finite test proves failure of unrestricted bounded width. It is **not**, without an additional argument, a planar negative answer.

### Why the numerical bound applies to the requested deletion rule

Suppose its fixed point is nonempty at \(k=\max(3,r)\). Regard every surviving \(H_S\) as an added relation on \(S\).

Compute the same greatest fixed point using simultaneous deletion rounds, removing all assignments that fail a requirement against the preceding round. Each \(H_S\) is preserved by \(v,w\). Initially this follows from preservation of the original constraints. A simultaneous round intersects relations with inverse images under restriction maps and with existential projections expressing extension support; both operations preserve closure under a polymorphism. Induction proves the claim for the fixed point. No closure assertion about an intermediate single-assignment deletion is needed.

For \(T\subseteq S\) with \(|T|\le2\), restriction gives \(\pi_T H_S\subseteq H_T\), and successive extensions give the reverse inclusion. Every triple has its own surviving relation. Thus the added instance is a nonempty \((2,3)\)-minimal instance to which the theorem applies. Its solution satisfies every original constraint, because every original set of argument variables has size at most \(r\le k\).

If \(|D|=1\), the smaller admissible bound \(\max(2,r)\) suffices directly: a completion fails exactly when some imposed table rejects its uniquely determined row.

## 3. Fixed planar substitutions preserve stable families

This section addresses the transfer issue explicitly identified in the request.

### Statement

Let \(\Delta\) be a finite source language on \(D\), with maximum arity at most \(a\), where \(a\ge1\). Suppose every source relation has a fixed finite planar definition using \(\Gamma^+\), with its **distinct free variables** on the disk boundary in the source relation's specified cyclic order. The definition uses conjunction and existential quantification. Its internal variables are distinct from its free variables. Identifications within individual constraints are permitted.

Replace each source constraint by a fresh copy of its defining diagram, attaching its free variables to the corresponding original variables. Internal variables of different copies are distinct. Call the resulting instance \(J\).

**Proposition 2.** If the source instance \(I\) has a nonempty stable family of width \(ak\), then \(J\) has one of width \(k\). Also,

\[
I\text{ has a completion}\quad\Longleftrightarrow\quad
J\text{ has a completion}.
\]

If \(I\) is legal planar, so is \(J\).

The condition on distinct free variables prevents a substitution from merging arbitrarily many original variables through a chain of equality identifications. The parity definitions used below satisfy it.

### Proof

For each permitted boundary tuple of each defining diagram, choose one complete satisfying assignment of that diagram. These are finite choices. Use the same choice whenever the same boundary tuple is encountered in a particular substituted copy.

Associate a source-variable set \(\sigma(y)\) to each target variable \(y\):

- If \(y\) is an original variable, put \(\sigma(y)=\{y\}\).
- If \(y\) is internal to the copy replacing a source constraint, put \(\sigma(y)\) equal to that constraint's entire source scope, meaning its set of argument variables.

For a tested set \(S\) of target variables, put

\[
U(S)=\bigcup_{y\in S}\sigma(y).
\]

Then \(|U(S)|\le a|S|\). Choose \(h\in H_{U(S)}\). Assign each tested original variable its value under \(h\). If an internal variable from a substituted copy is tested, the entire source scope of that copy belongs to \(U(S)\). The tuple supplied by \(h\) satisfies the source constraint. Assign every tested internal variable from that copy the value in the selected complete assignment for that tuple. Let \(K_S\) consist of all assignments obtainable in this way.

**Local satisfaction.** A fully tested target constraint using an internal variable is satisfied by the selected complete assignment for its substituted copy. A fully tested target constraint using only original boundary variables requires a separate argument. Let their set be \(T\). Restrict \(h\) to \(T\), then extend this restriction in the source family to the whole source scope of that copy. This uses at most \(a\) variables. The resulting source tuple has a satisfying internal extension, so its restriction to the already fixed variables \(T\) satisfies the target constraint. No additional allowance beyond \(ak\) is needed.

**Restriction.** If \(S'\subseteq S\), restrict \(h\) to \(U(S')\). Any internal variable still tested has its entire source scope in \(U(S')\), so its selected value is unchanged. Thus restriction preserves membership in \(K\).

**Extension.** If \(|S|<k\) and one target variable \(y\) is added, at most \(a\) source variables are added to \(U(S)\). Extend \(h\) successively to \(U(S\cup\{y\})\), whose size is at most \(ak\). Every previously selected internal value is unchanged, because the boundary values on which it depends are unchanged. Select a complete assignment for any newly tested copy. This supplies the required extension.

The empty assignment belongs to \(K_\varnothing\). Hence \(K\) is a nonempty stable family. Exact boundary semantics proves the equivalence of completions. Substitution in disjoint disks around source constraint vertices proves planarity and preserves the clockwise port orders. ∎

The width loss is independent of the number of internal variables in a fixed defining diagram and of every variable's degree.

## 4. A complete classification when a crossover is supplied

Assume there is a finite legal planar definition, with four distinct free boundary variables, of

\[
C_D=\{(x,y,x,y):x,y\in D\}.
\]

**Proposition 3.** Under this hypothesis, the requested planar property is equivalent to ordinary bounded width of \(\Gamma^+\). The finite test in §2 is then a complete decision procedure, returning \(\max(3,r)\) in the positive case.

### Proof of the converse, including the width bound

Draw an arbitrary source incidence graph with each constraint's required clockwise port order, allowing transversal edge crossings away from vertices. Replace each crossing by the supplied planar definition of \(C_D\). The resulting diagram is planar, and exact crossover semantics preserves completions.

For every pair \((b,c)\in D^2\), fix a complete satisfying assignment of the crossover with boundary \((b,c,b,c)\). A variable on an original wire segment depends on one source variable. An internal variable of a crossover copy depends on the two source variables whose wires crossed. Thus a tested set of at most \(k\) target variables depends on at most \(2k\) source variables.

A source stable family of width \(2k\) gives a target family by the same fixed-choice construction as in §3. A fully tested crossover constraint involving an internal variable is satisfied by its selected complete assignment. If it uses only boundary variables and one crossed source variable has not been assigned, choose any value for that missing variable. The full crossover boundary tuple has a satisfying extension, proving that this already tested constraint is satisfied as well. Every surviving original constraint is satisfied by the source family. Restriction preserves the selected values; adding one target variable requires adding at most two source variables. This proves

\[
\text{source has a stable family of width }2k
\ \Longrightarrow\
\text{planarized target has one of width }k.
\]

If ordinary bounded width fails, choose an unsatisfiable source instance surviving width \(2k\), for each admissible \(k\). Its planarization is an unsatisfiable legal diagram surviving width \(k\). The forward direction is §2. ∎

This proves the needed consistency transfer; equality of boundary solution sets alone was not the proof.

A supplied crossover can be verified by enumerating all assignments of its finite diagram. Searching for such a diagram does not turn this conditional classification into a general recognizer.

## 5. The planar parity obstruction, with all stability conditions checked

Let the domain be \(\mathbb F_2\). Supply both parity relations of arities two, three and four. Take an \(m\times m\) square grid \(G\), one variable per edge, and one constraint per vertex. A vertex of degree \(d\) receives its degree-\(d\) parity table. Choose charges \(c_v\) with

\[
\sum_{v\in V(G)}c_v=1\pmod2.
\]

The instance is unsatisfiable: summing all vertex equations counts every edge variable twice.

Fix \(k\ge4\), and choose \(m>2k+2\). For \(F\subseteq E(G)\) with \(|F|\le k\), delete the tested edges \(F\). At most \(k\) horizontal rows and at most \(k\) vertical columns have an edge deleted in their respective directions. All untouched rows and columns belong to one connected component of \(G-F\): every such row intersects every such column. Their union has at least \(m^2-k^2>m^2/2\) vertices. Denote the unique connected component with more than half the vertices by \(C(F)\).

Let \(H_F\) be the edge assignments on \(F\) extending to an assignment on all edges whose vertex equations fail at exactly one vertex, with that vertex in \(C(F)\).

**Existence.** For any prescribed defect vertex \(z\), flip the charge at \(z\). The revised total charge is even. A connected graph admits an edge assignment with any even-total charge vector: take a spanning tree, set non-tree edges to zero, and solve successively at leaves; the root equation follows from the even total. Thus every \(H_F\) is nonempty.

**Local satisfaction.** The only false vertex equation is at the defect. Every vertex of \(C(F)\) has an incident undeleted edge, since that connected component has more than one vertex. Consequently the defect's whole constraint scope is not tested. Every fully tested constraint is true.

**Restriction.** If \(F'\subseteq F\), the connected component of \(G-F'\) that includes \(C(F)\) is still a majority component, so \(C(F)\subseteq C(F')\). The same full edge assignment witnesses membership after restriction.

**Extension.** Suppose \(|F|<k\) and an edge \(e\notin F\) is added. The majority component \(C(F\cup\{e\})\) is a subset of \(C(F)\). Move the defect to a vertex of the new majority component along a path in \(G-F\), flipping every bit along that path. Internal path vertices have two incident bits flipped; only the two endpoints change charge discrepancy. No tested value in \(F\) changes. Assign \(e\) its value in the modified full assignment. This supplies a member of \(H_{F\cup\{e\}}\).

Thus \(H\) is a nonempty stable family of width \(k\). This proves failure for every fixed width using legal planar instances, without any complexity assumption.

For the equality control, \(k=2\) already suffices. The unary value sets at a stable fixed point must agree across every equality edge. Therefore incompatible pins in the same equality-connected vertex set cannot survive. If no such incompatibility exists, assign one common value on each equality-connected vertex set. The request's \(k=3\) bound is valid but not sharp for equality alone.

## 6. Complete Boolean classification

**Theorem 4.** For \(D=\{0,1\}\), the requested property holds if and only if at least one of the following operations preserves **every** table of \(\Gamma\):

\[
\land,\qquad\lor,\qquad
\operatorname{maj}(x,y,z).
\]

When the answer is positive, \(k=\max(3,r)\) is valid. Consequently checking these three operations is a terminating recognition procedure for every Boolean input, with any supplied port orders.

### Positive direction

For AND, use ternary and quaternary conjunction as \(v,w\) in §2. For OR use the corresponding disjunctions. If a majority operation \(m\) preserves the tables, take \(v=m\) and

\[
w(x_1,x_2,x_3,x_4)=
m\bigl(m(x_1,x_2,x_3),m(x_1,x_2,x_4),m(x_1,x_3,x_4)\bigr).
\]

This is a preserving four-argument near-unanimity operation, so the identities in §2 hold.

### Planar facts used in the negative direction

The crisp constructions in Fulla–Živný [3, Lemma 21 and the proof of Lemma 23] imply the following, with both singleton pins available:

- If AND and OR both fail, Boolean disequality has a finite planar definition.
- With disequality available, failure of majority gives a planar ternary relation \(S\) satisfying \(\{100,010,001\}\subseteq S\) and \(000\notin S\).
- With disequality available, failure of minority \(\mu(x,y,z)=x\oplus y\oplus z\) gives a planar definition of \(\operatorname{NAND}_2=\{00,01,10\}\).

These statements use only projection, singleton pins, identifications of adjacent boundary arguments, boundary negation through disequality, and planar conjunction. They require no minimization of non-crisp costs. The paper uses the same clockwise incidence convention as the request.

### Deriving parity and transferring the witnesses

Assume all three tested operations fail. Obtain disequality and \(S\) as above.

If minority preserves \(\Gamma\), it preserves every relation defined by conjunction and existential quantification over \(\Gamma^+\): apply the operation to complete satisfying assignments. Applying minority to the three unit rows of \(S\) gives \(111\). Any additional row would have weight two, and its minority combination with the two corresponding unit rows would give the forbidden row \(000\). Hence

\[
S=\{100,010,001,111\}.
\]

If minority fails, obtain NAND and define

\[
T(x,y,z)=S(x,y,z)\land\operatorname{NAND}_2(x,y)
\land\operatorname{NAND}_2(y,z)\land\operatorname{NAND}_2(z,x).
\]

The three binary constraints follow the three boundary arcs of the ternary diagram. Its relation is exactly \(\{100,010,001\}\).

Now define

\[
P(x,y,z)\iff\exists a,b,c\;
T(x,a,b)\land T(y,b,c)\land T(z,c,a).
\]

Its incidence graph is a six-cycle with three exterior leaves. The relation \(T\) is symmetric, so its free-variable labels can be assigned to the three attachment positions in the clockwise order required by this embedding. This does not reflect any underlying \(\Gamma\)-diagram. Regarding the bits as integers, its equations imply

\[
x+y+z+2(a+b+c)=3.
\]

Thus the boundary has odd parity. Conversely, boundary \(111\) extends with \(a=b=c=0\); boundary \(100\) extends with \((a,b,c)=(0,0,1)\); the other two unit rows extend by the corresponding rotation. Therefore \(P\) is precisely odd ternary parity.

In either case odd ternary parity is planarly definable. Negating one boundary bit gives even ternary parity. Pinning one argument gives either binary parity relation. Connecting two ternary parity diagrams at one existential variable gives either four-argument parity relation, with the external arguments in their stated cyclic order.

The intermediate relations disequality, \(S\), NAND, exactly-one-of-three and ternary parity force no equality between distinct arguments, so a correct defining diagram cannot identify two of their free variables. Pinning one argument of the ternary parity diagram retains two distinct free variables even when the resulting binary relation is equality. The four-argument construction uses fresh copies and four distinct exterior variables. Its symmetric parity relations allow the required clockwise attachment orders. Thus the hypotheses of Proposition 2 are satisfied without free-variable identifications or reflected primitives.

All parity relations in §5 therefore have fixed legal planar definitions over \(\Gamma^+\). For any target width \(k\), take the parity witness of source width \(4k\) and apply Proposition 2 with \(a=4\). The result is an unsatisfiable legal \(\Gamma^+\)-instance with a nonempty stable family of width \(k\). This proves the negative direction. ∎

The argument does not infer unbounded width from NP-hardness and does not assume \(\mathrm P\ne\mathrm{NP}\).

## 7. A unary definability shortcut is false

An attempted extension of the Boolean proof would assert that, with singleton pins, every unrestricted unary existential-conjunctive definition has a planar one. This assertion is false.

Let \(H\) be the disjoint union of two irreflexive five-vertex cliques \(A_1,A_2\) and one irreflexive four-vertex clique \(C\). Take its 14 vertices as \(D\), and supply the binary adjacency relation \(E\), together with the mandatory singleton pins. Put

\[
B=V(A_1)\cup V(A_2).
\]

Unrestrictedly, \(B\) has the unary definition

\[
B(x)\iff\exists y_1,y_2,y_3,y_4\;
\bigwedge_{0\le i<j\le4}E(y_i,y_j),\qquad y_0=x.
\]

It asks for a rooted five-clique. It accepts every vertex in either five-clique and no vertex in the four-clique.

Suppose a planar unary diagram defines \(B\). Suppressing its binary constraint vertices gives a planar graph with distinguished variable \(x\) and unary pins. It is satisfiable because \(B\ne\varnothing\), so it has no adjacency loop.

If the graph-theoretic connected component of \(x\) has a pin, adjacency forces the value at \(x\) into the same target connected component as the pinned value. It could not accept vertices in both \(A_1\) and \(A_2\). Thus that connected component has no pin.

The Four-Colour Theorem [4] maps this unpinned loopless planar graph to \(C\). Permuting its four colours gives any prescribed value of \(C\) at \(x\). Keep a satisfying assignment on each remaining connected component of the diagram. The resulting full assignment accepts a value outside \(B\), a contradiction.

Therefore \(B\) is not planarly definable, even though every singleton pin is available. This disproves the shortcut, not the possible equality of planar and ordinary bounded width.

## 8. Quasigroup tables: a chiral crossover and a negative answer

This section proves another negative case. It does not establish that every language of unbounded ordinary width has a planar quasigroup interpretation.

### Proposition

Let `D` be finite and nonempty. Suppose a table in the language is

\[
R=\{(x,y,z):q(x,y)=z\},
\]

where `q` is a quasigroup operation: fixing any two of `x,y,z` determines the third uniquely. The specified clockwise slot order of `R` is `(x,y,z)`, up to rotation. All singleton pins are permitted.

Then `R` and the pins planarly pp-define

\[
C_D=\{(x,y,x,y):x,y\in D\}
\]

on four distinct boundary variables in that clockwise order. No reflected copy of `R` is used.

Consequently the supplied-crossover result in §4, applies to any such language. In fact, when `|D|>1`, the language cannot admit a linked ternary/quaternary WNU pair, as proved below. Thus **every such nontrivial quasigroup language is a negative Q28 library**.

### Binary equality

Choose `a` in `D`. The map `P(x)=q(x,a)` is a permutation. Compute its finite order `N`. A chain of `N` constraints

\[
R(t_{i-1},a_i,t_i),\qquad a_i=a\quad(1\le i\le N)
\]

defines `t_N=t_0`. The endpoint variables are distinct syntactic variables. Each `a_i` is a fresh variable with its own singleton pin. The incidence graph is a path with pendant pin branches. It embeds in a thin strip, with each pendant branch placed on the side required by the clockwise order of its `R` constraint. Thus binary equality is planarly pp-definable with two distinct boundary variables.

This allows a straight track to transmit an unchanged value while supplying that value to a nearby constraint. Equality definitions are fixed finite diagrams and may be inserted in disjoint thin neighborhoods of the track.

### Three strip gates

A strip has inputs at its top left and top right and outputs at its bottom left and bottom right. Its clockwise boundary order is

\[
(\mathrm{inputL},\mathrm{inputR},\mathrm{outputR},\mathrm{outputL}).
\]

Each gate below has one displayed `R` constraint, in addition to the equality diagrams on the unchanged track. The unchanged track is realized using the equality definition. Direction words refer to the positions of the three incident edges at the `R` constraint; their listed order is clockwise.

| Gate | Value map from the two inputs to the two outputs | Equation at the `R` constraint | Clockwise directions of slots 1, 2, 3 |
|---|---|---|---|
| `T` | `(x,y) ↦ (x,q(x,y))` | `R(x,y,z)` | west, northeast, southeast |
| `W` | `(t,c) ↦ (w,c)`, where `q(w,t)=c` | `R(w,t,c)` | southwest, northwest, east |
| `V` | `(b,c) ↦ (b,a)`, where `q(a,b)=c` | `R(a,b,c)` | southeast, west, northeast |

The unchanged track in `T` and `V` is the left track. In `W` it is the right track. The two changed-track endpoints lie respectively above and below the constraint. These placements show directly that every gate is planar and every `R` constraint has precisely its supplied clockwise order. In particular, `W` is **not** implemented by reflecting an `R` constraint.

All four boundary variables of each gate can be chosen distinct. The equality relation imposes equality of the unchanged input and output values; it does not identify their variable names. The changed input and output names are also distinct. All variables of different gate definitions, except the endpoints deliberately joined in strip composition, are fresh.

### Implementing the inverse without reflection

For each fixed `c`, the map

\[
W_c(t)=w\quad\Longleftrightarrow\quad q(w,t)=c
\]

is a permutation of `D`. Hence `W` is a permutation of `D²`. Compute its order `M`. The same strip gate repeated `M-1` times implements `W^{-1}`. A reflection is unnecessary because a finite permutation's inverse is a nonnegative power of itself.

Explicitly,

\[
W^{-1}(x,c)=(y,c)\quad\Longleftrightarrow\quad q(x,y)=c.
\]

This is the step that a tempting three-constraint construction implements with the wrong clockwise order. Repetition of `W` repairs that error.

Now stack the strips in the order `T`, then `M-1` copies of `W`, then `V`. For any input `(x,y)`, put `c=q(x,y)`. The successive two-track values are

\[
(x,y)\xmapsto{T}(x,c)
\xmapsto{W^{M-1}}(y,c)
\xmapsto{V}(y,x).
\]

Each gate is the graph of a total function, and each is bijective. Thus all inputs have exactly the stated outputs, and no extra boundary tuple is admitted. Reading the four boundary variables clockwise yields `(x,y,x,y)`. This proves the proposition.

### Effective size bound

Every `W_c` acts on `|D|` elements, so its order divides

\[
L=\operatorname{lcm}(1,2,\ldots,|D|).
\]

One may take `M=L`, even without computing the exact order of `W`. The same bound works for the order of `P` in the equality definition. The resulting diagram is finite and can be constructed solely from the input table. Its size depends only on `D`, not on the instance to be planarized.

For a one-element domain the crossover relation is the full four-ary relation and a diagram with four isolated free variables already suffices.

### Remaining algebraic gap

The proposition does not planarize a pp-definition of `R` whose incidence graph is nonplanar or whose free variables are not cofacial. To use it through a restriction or equivalence quotient, the restriction, the quotient linkage, and the lifted quasigroup relation must each be supplied by legal planar definitions with suitable boundary orders. Ordinary pp-interpretability alone does not give those diagrams.

### Why a linked WNU pair is impossible on a nontrivial quasigroup

Assume there are idempotent polymorphisms `v` and `w` of arities three and four satisfying the linked WNU identities. Choose `a,b` in `D`, put `e=q(a,b)`, and write

\[
R_b(x)=q(x,b),\qquad L_a(y)=q(a,y).
\]

Both are permutations. Every idempotent polymorphism `f` commutes with both permutations: for example, applying `f` to the rows `(x_i,b,q(x_i,b))` gives

\[
f(R_b(x_1),\ldots,R_b(x_n))=R_b(f(x_1,\ldots,x_n)).
\]

It therefore also commutes with their inverses. Define the loop isotope

\[
p(x,y)=q(R_b^{-1}(x),L_a^{-1}(y)).
\]

Then `p(e,y)=y=p(y,e)`, and every such `f` preserves `p`. The operation `p` remains a quasigroup operation, so cancellation is valid.

Set

\[
u(x)=v(x,e,e)=w(x,e,e,e).
\]

The WNU and linking identities say that replacing the unique `x` by its placement in any other coordinate gives this same value `u(x)` for either arity. In `D^n`, the tuple `(x,...,x)` is the coordinatewise, left-associated `p`-product of the `n` tuples that have `x` in one coordinate and `e` in every other coordinate. Preservation and idempotence therefore give

\[
x=p(p(u(x),u(x)),u(x))
\]

and

\[
x=p(p(p(u(x),u(x)),u(x)),u(x))=p(x,u(x)).
\]

Since also `x=p(x,e)`, left cancellation gives `u(x)=e`. The first displayed identity now gives `x=e`. As `x` was arbitrary, `D` has one element.

For `|D|>1` this contradiction rules out a linked WNU pair. The ordinary bounded-width characterization and the planar crossover strategy-transfer theorem therefore provide unsatisfiable legal planar instances surviving every fixed admissible width.

## 9. Full inverse images of Latin relations are planar obstructions

### Exact hypothesis

Let `R ⊆ D³` be a supplied table, or a relation already supplied with a legal planar pp-definition having three distinct boundary variables in its specified cyclic order. Write `B_i=pr_i(R)` for the coordinate projection of `R` onto slot `i`.

Suppose there are nonempty finite sets `Q_i` and surjections

\[
\pi_i:B_i\twoheadrightarrow Q_i
\]

such that

\[
R(x,y,z)\quad\Longleftrightarrow\quad
q(\pi_1x,\pi_2y)=\pi_3z,
\]

for a Latin operation `q:Q_1×Q_2→Q_3`: fixing any two of its three arguments determines the third uniquely. The equivalence is asserted for **every** triple in `B_1×B_2×B_3`; outside that product `R` is false. Assume the common cardinality of the `Q_i` is greater than one.

This is a saturation hypothesis, stronger than merely saying that the quotient relation `R/(ker π_1,ker π_2,ker π_3)` is Latin. Arbitrary representatives of a permitted class triple must satisfy `R`.

Under this hypothesis, the library is negative for Q28.

### Converting the three supports to one support

Choose `b∈B_2` and `c∈B_3`. The binary relations

\[
L_{12}(y,u):=R(y,u,c),\qquad
L_{13}(z,v):=R(z,b,v)
\]

are legal planar definitions: the pinned third or second variable is a pendant branch. On equivalence classes they define bijections

\[
\ell_{12}:Q_1\to Q_2,
\qquad
\ell_{13}:Q_1\to Q_3.
\]

Define

\[
S(x,y,z):=\exists u,v\;
R(x,u,v)\land L_{12}(y,u)\land L_{13}(z,v).
\]

Before expanding the supplied `R` diagrams, the incidence graph is a tree, with free variables `x,y,z` at the ends of the three arms of the central `R` constraint. Each of the two additional `R` constraints lies on its own arm and has its pinned leaf on the side required by its clockwise slot order. The outer boundary order is `x,y,z`. Substituting the supplied planar diagrams preserves this embedding. Thus this is a legal planar definition with distinct free variables.

All three free supports are `B=B_1`. On `Q=Q_1`, its class operation is

\[
q'(\alpha,\beta)=\ell_{13}^{-1}
  \bigl(q(\alpha,\ell_{12}(\beta))\bigr).
\]

This is a quasigroup operation. By the saturation hypothesis, `S` is the full inverse image of its graph under `π=π_1` in all three coordinates.

It therefore suffices to consider the equal-support case.

### Quotient equality and a quotient crossover

Write `θ=ker π`. Choose `a∈B`. The binary relation

\[
P(x,z):=S(x,a,z)
\]

is the full inverse image of a permutation of `Q`. If that permutation has order `N`, a chain of `N` copies of `P` defines exactly `θ` on `B`. Thus quotient equality has a legal planar definition with two distinct boundary variables.

Use this quotient equality along the unchanged tracks in the three strip gates from §8, replacing the Latin table there by `S`. Every gate is now the full inverse image of the corresponding permutation of `Q²`. A power of the middle gate implements its inverse on `Q²`, with no reflection. The composite defines exactly

\[
C_\theta=\{(x,y,x',y')\in B^4:
\pi(x)=\pi(x'),\;\pi(y)=\pi(y')\}
\]

with the four free variables in the indicated clockwise order.

The quotient pins are also planar: to require `π(x)=α`, choose a representative `a_α∈B` and impose `θ(x,a_α)` with the second variable pinned to `a_α`.

### Lifting stable families

The nontrivial quasigroup template on `Q`, with singleton pins, has no linked WNU pair, by the loop-isotope proof in §8. Hence for every width it has an unsatisfiable unrestricted instance with a nonempty stable family. Its planar crossover gives an unsatisfiable planar instance with a stable family of arbitrarily large width.

Lift a source variable over `Q` to one target variable restricted to `B`. The unary restriction is itself the projection `∃y,z S(x,y,z)` of the planar `S` diagram and may be attached to every source variable, including isolated ones. Replace each source quasigroup relation by `S`; implement a source singleton pin using the planar `θ` definition just given. Fix a section `s:Q→B`. Any source stable assignment lifts by applying `s` to each tested source variable. The saturation hypothesis ensures that all lifted tuples of a permitted source relation satisfy `S`, without requiring representatives to coordinate across different constraints. For internal variables of the fixed planar definitions, select a satisfying extension for each permitted boundary tuple, exactly as in the substitution proof of §3.

Each tested target variable depends on a bounded number of source variables. Restrictions preserve the selected values, and an extension by one target variable requires only a bounded number of source extensions. Thus a source stable family of width `ak` yields a target stable family of width `k`, where `a` is the maximum source arity among the relations replaced by fixed diagrams. Here `a=3` suffices. Combined with the `2k` crossover transfer, an unrestricted quasigroup witness of width `6k` supplies a target witness of width `k`.

Every target solution would project under `π` to a source solution. Therefore the lifted instance is unsatisfiable. Its drawing is planar and respects every supplied clockwise order. Taking the source width arbitrarily large proves the negative Q28 conclusion.

### Finite recognition of the hypothesis

For a supplied ternary table, this hypothesis is decidable by a finite search. Enumerate a partition of each support `B_i`. Compute the induced relation on the three sets of partition classes. Check that all three sets have the same size greater than one, that every assignment to two class coordinates has exactly one compatible third class, and that every Cartesian product of three compatible classes is included in `R`.

The same finite check applies to any separately supplied planar definition after its finite boundary relation is evaluated. Searching unboundedly many planar definitions is only a semidecision procedure for finding this obstruction; no claim of completeness is made.

### Gap relative to a general affine quotient

An arbitrary pp-defined affine quotient need not satisfy the displayed saturation condition on representatives. Even when it does, its defining diagram need not be planar. The construction above settles neither issue. In particular, it does not justify replacing an unrestricted congruence definition by a planar two-terminal relation.

### Counterexample: a Latin image alone does not force unbounded width

Let `D=F₂²`, write its elements as `0=00, 1=01, 2=10, 3=11`, and define

\[
T(a,b)=(b,a+b).
\]

Thus `T` fixes `0` and cyclically permutes `1→3→2→1`. Supply the ternary table

\[
R=\{(u,T(u),T^2(u)):u\in D\}
 =\{(0,0,0),(1,3,2),(2,1,3),(3,2,1)\}.
\]

Let `π(a,b)=a`. The image of `R` under `π` in each coordinate is

\[
\{(0,0,0),(0,1,1),(1,0,1),(1,1,0)\},
\]

the graph of Boolean XOR. Nevertheless, the library consisting of `R` and all singleton pins has width three on **all** incidence graphs.

To see this, replace every `R(x,y,z)` semantically by the two permutation equations

\[
y=T(x),\qquad z=T^2(x).
\]

This is exact even when argument variables repeat. Consider connected components in the graph of these permutation equations. An unpinned connected component admits the all-zero assignment. In a component with a pin `p=c`, the equations along any path prescribe one unique value at each variable.

Suppose the original ternary instance has a nonempty stable family of width three. Every surviving assignment on a pair of variables linked by one of these equations satisfies the equation: extend the assignment to the at most three variables of the original `R` constraint, then restrict back. Also `H_{\{p\}}={c}`.

Induct along a path from `p` to a variable `v`. For its final edge `u→v`, extend any surviving assignment on `{p,v}` to `{p,u,v}`. The path induction determines the value at `u`, and the edge determines the value at `v`. Hence every surviving unary assignment at `v` has the same uniquely propagated value. Every original constraint and pin is satisfied by these propagated values, because its scope has a nonempty surviving relation and all its surviving unary projections are singletons. Thus pinned components also have solutions. Combining the components gives a global solution.

The kernel `θ=ker π` is not pp-definable from this language, despite the Latin image. An explicit idempotent binary polymorphism is

| `f(x,y)` | `y=0` | `y=1` | `y=2` | `y=3` |
|---|---:|---:|---:|---:|
| `x=0` | 0 | 0 | 0 | 0 |
| `x=1` | 0 | 1 | 0 | 2 |
| `x=2` | 0 | 3 | 2 | 0 |
| `x=3` | 0 | 0 | 1 | 3 |

It satisfies `f(Tx,Ty)=T f(x,y)`, so it preserves `R`; idempotence preserves every singleton pin. But `(0,1)` and `(2,3)` are pairs in `θ`, while applying `f` coordinatewise gives `(f(0,2),f(1,3))=(0,2)`, which is not in `θ`. Primitive-positive definitions preserve every polymorphism of their defining language, so no such definition of `θ` exists.

This finite example separates three assertions: a relation may have a Latin image under arbitrary surjections; those surjections need not have pp-definable kernels; and their fibers need not be saturated. Only the first assertion holds in this example.

## 10. The pinned Clebsch template has unbounded planar width

This section eliminates a candidate for a separation between ordinary and pinned planar bounded width.

### Template and conclusion

Let

\[
D=\mathbb F_2^4=\{0,\ldots,15\},\qquad
S=\{1,2,4,8,15\},\qquad
E(u,v)\iff u\mathbin{\mathrm{xor}}v\in S.
\]

This is the Clebsch graph. Add every unary singleton relation, as required by Q28. All primitives are binary or unary, so there is no clockwise-order ambiguity.

**Conclusion.** For every admissible consistency width \(k\), this template has an unsatisfiable legal planar instance with a nonempty stable family of width \(k\).

The contrast motivating this example is that, without pins, a loopless planar graph maps to the Clebsch graph exactly when it is triangle-free. The substantive implication is a theorem of Naserasr; see *Mapping Planar Graphs into Projective Cubes*, [author manuscript](https://www.irif.fr/~reza/pdfs/papers/N13.pdf), [DOI](https://doi.org/10.1002/jgt.21703). The reverse implication follows because the Clebsch graph has no triangle. Consequently the unpinned planar problem has bounded width, but that fact does not extend to the pin expansion.

### 10.1. Pinned leaves define every nonadjacent pair

Write the five elements of \(S\) as \(s_1,\ldots,s_5\). Their sum is zero, and the fifteen nonzero elements of \(D\) are precisely the five generators and the ten distinct sums \(s_i+s_j\), \(i<j\).

For distinct nonadjacent vertices \(u,v\), there is a unique pair \(i<j\) with \(v-u=s_i+s_j\). Their common-neighbor set is

\[
N(u)\cap N(v)=\{u+s_i,u+s_j\}=\{a,b\}.
\]

Applying the same calculation to \(a,b\) gives

\[
N(a)\cap N(b)=\{u,v\}.
\]

Thus a variable \(z\) is restricted to \(\{u,v\}\) by adding two fresh leaf variables, pinned respectively to \(a,b\), and joining each leaf to \(z\) by an \(E\)-constraint. This is a planar unary diagram. Every domain restriction below uses these fresh leaves; no nonprimitive list relation is assumed.

We use the ordered pairs

\[
P_0=(0,3),\quad P_1=(0,5),\quad P_2=(0,6),\quad Q=(1,7).
\]

The first entry encodes Boolean zero and the second entry encodes Boolean one. For example, \(P_0\) is defined by leaves pinned to \(1,2\), and \(Q\) by leaves pinned to \(3,5\).

### 10.2. Planar Boolean negation paths

For each of the following sequences, join consecutive variables by \(E\), and restrict each variable to its displayed pair:

\[
\begin{aligned}
&(0,3),\ (4,7),\ (11,8),\ (3,0),\\
&(0,5),\ (2,7),\ (13,8),\ (5,0),\\
&(1,7),\ (0,6),\ (15,9),\ (7,1).
\end{aligned}
\]

Every pair in the display consists of two nonadjacent vertices. On two consecutive ordered pairs, the edge relation has exactly the two Boolean rows \(00,11\). These are direct finite-table identities, checked by the accompanying program. Therefore Boolean position is preserved along each path. The last ordered pair reverses the first, so the two endpoint values, when both are read in the original order, encode opposite Boolean values.

This supplies planar negation diagrams on \(P_0,P_1,Q\). A path with pinned leaves has a disk embedding with its two endpoints on the boundary.

### 10.3. Planar translation among the Boolean pairs

The edge relation, read in the displayed Boolean orders, has tables

\[
E|_{P_0\times Q}=E|_{P_1\times Q}=\{00,10,11\},
\qquad E|_{P_2\times Q}=\{00,11\}.
\]

For \(P\in\{P_0,P_1\}\), take variables \(x\in P\), \(y\in Q\), and fresh negation paths from \(x\) to \(x'\) and from \(y\) to \(y'\). Impose

\[
E(x,y)\land E(x',y').
\]

The first edge forbids \((x,y)=(0,1)\); the second, because both arguments are negated, forbids \((x,y)=(1,0)\). The surviving Boolean table is exactly \(\{00,11\}\). The graph formed by these two edges and the two negation paths is a cycle, with pinned leaves attached. It is planar and has \(x,y\) on its outer face.

Hence Boolean equality can be translated between \(P_0\) and \(Q\), and between \(P_1\) and \(Q\). Between \(P_2\) and \(Q\), a single edge already gives Boolean equality. Serial composition yields planar equality translations between \(P_0\) and each \(P_i\).

Every internal variable in these serial compositions is fresh. No two distinct boundary variables are identified.

### 10.4. A planar ternary NAND diagram

Let \(y_i\in P_i\), \(i=0,1,2\), and introduce a variable \(z\) adjacent to a fresh leaf pinned to \(0\). Thus \(z\in N(0)=S\). Impose the three edges \(E(z,y_i)\).

When \(y_i\) encodes zero, its value is \(0\) and it places no further restriction on \(z\in S\). When it encodes one, the allowed values of \(z\) are respectively

\[
S\cap N(3)=\{1,2\},\qquad
S\cap N(5)=\{1,4\},\qquad
S\cap N(6)=\{2,4\}.
\]

Every two of these sets intersect, and their three-way intersection is empty. Therefore the three-edge star has the Boolean boundary relation

\[
\operatorname{NAND}_3=\{0,1\}^3\setminus\{111\}.
\]

Substitute the translations of §10.3 along the second and third arms. The resulting diagram has three distinct free variables, all restricted to \(P_0\), and defines \(\operatorname{NAND}_3\) in the common Boolean encoding \(0\mapsto0,1\mapsto3\).

The central star, the two-terminal translations on its arms, and all fresh pinned leaves have a planar disk embedding with the three free variables on the boundary. Their order may be chosen arbitrarily by rotation and the symmetry of the final Boolean relation. Binary primitives impose no reflection obstruction.

### 10.5. From NAND and negation to planar parity

This step can be checked directly; it does not infer a local-consistency lower bound from NP-hardness.

Negating all three arguments of \(\operatorname{NAND}_3\) gives \(\operatorname{OR}_3\). Pinning the third argument of \(\operatorname{NAND}_3\) to Boolean one gives \(\operatorname{NAND}_2\). The singleton pin is the primitive pin to the actual domain value \(3\).

Define

\[
T(x,y,z)\iff
\operatorname{OR}_3(x,y,z)\land
\operatorname{NAND}_2(x,y)\land
\operatorname{NAND}_2(y,z)\land
\operatorname{NAND}_2(z,x).
\]

This is exactly-one-of-three. Draw the ternary OR diagram centrally and the three binary diagrams along the three boundary arcs. The result is planar with three distinct free variables.

Now define

\[
P(x,y,z)\iff\exists a,b,c\;
T(x,a,b)\land T(y,b,c)\land T(z,c,a).
\]

Its incidence graph before substitution is a six-cycle with three exterior leaves. The integer equation

\[
x+y+z+2(a+b+c)=3
\]

shows that its boundary has odd parity. Conversely, \(111\) extends with \(a=b=c=0\); \(100\) extends with \((a,b,c)=(0,0,1)\); the remaining two unit rows extend by rotation. Thus \(P\) is odd ternary parity.

Negating one boundary variable supplies even ternary parity. Pinning one variable supplies both binary parity relations. Joining two ternary parity diagrams at one fresh variable supplies both parity relations of arity four, with the four exterior variables in their required cyclic order. All these are fixed finite planar definitions over the pinned Clebsch template.

### 10.6. Arbitrarily large local-consistency lower bounds

For each width \(k\), start with the square-grid parity obstruction at width \(4k\): one Boolean variable per edge, one parity constraint per grid vertex, and an odd total charge. Choose the grid side greater than \(8k+2\). The grid is unsatisfiable, and its movable-defect stable family survives width \(4k\), as established in Q28.

Replace every arity-two, -three, or -four parity constraint by the fixed planar Clebsch definition above. Completions are preserved because the boundary relations are exact.

Stable families transfer with width loss at most four: associate each original variable with itself, and every internal variable in a replacement diagram with the entire source scope, which has at most four variables. A tested target set of at most \(k\) variables therefore depends on at most \(4k\) source variables. For each satisfying source boundary tuple choose one complete assignment of its defining diagram. Use those fixed assignments to give tested internal variables their values. Restriction preserves these choices, and adding one tested target variable requires extending on at most four source variables. If a fully tested primitive constraint has only boundary variables, extend its tested source values to the whole source scope before using exact boundary semantics. Thus the source stable family induces a target stable family of width \(k\).

Substitution in disjoint disks preserves planarity. This proves the stated conclusion for every \(k\).

### Finite checks

The complete verifier is in Appendix C; save it as `q28_clebsch_verify.py` and run `python3 q28_clebsch_verify.py`. The program uses only the Python standard library. It checks every nonadjacent-pair restriction, every path transition, the two translation relations, the mixed-domain NAND table, the fully expanded primitive pinned graph for common-domain NAND, and the exactly-one triangle identity. Planarity follows from the constructions in §§10.1–10.5; the program does not claim to derive the arbitrary-width lower bound from finitely many test instances.

## 11. A nilpotent cellular automaton can still yield planar parity

This section refutes the proposed implication from a uniform bound on active space-time height to bounded consistency width. It does not prove anything about the undecidability of Q28.

Let

\[
D=\{\bot\}\cup(\{0,1,2\}\times\mathbb F_2).
\]

Define the two-input local rule

\[
f((i,a),(j,b))=
\begin{cases}
(i+1,a+b),&i=j<2,\\
\bot,&\text{otherwise},
\end{cases}
\]

and set \(f(\bot,x)=f(x,\bot)=\bot\). Addition of data bits is modulo two. On a configuration \(x:\mathbb Z\to D\), put \(F(x)_n=f(x_n,x_{n+1})\).

The state \(\bot\) is spreading. Moreover \(F^3(x)\) is the constant \(\bot\) configuration for every \(x\). Whenever a non-bottom value is produced, its phase is exactly one greater than both input phases; no phase greater than two belongs to \(D\). Following any dependency path through three updates therefore gives a contradiction if the final value is non-bottom. This proves nilpotency with uniform bound three. The rule is symmetric in its two inputs, but its constraint ports can still be assigned the fixed clockwise order below.

Supply the ternary table

\[
R(x,y,z)\iff z=f(x,y)
\]

in clockwise port order \((x,y,z)\), and allow the singleton pins from Q28. For \(\epsilon\in\mathbb F_2\), use the formula

\[
P_\epsilon(a,b,c)\iff
\exists t,u,p,o\;
 R(a,b,t)\land R(c,p,u)\land R(t,u,o)
 \land p=(0,0)\land o=(2,\epsilon).
\]

Its incidence graph is a tree. It has a disk embedding with the three distinct free variables \(a,b,c\) on the boundary. Each relation copy is placed by rotation in its required clockwise order; the first two argument positions of \(R\) are semantically interchangeable because \(f(x,y)=f(y,x)\). Thus every cyclic ordering required for the resulting symmetric ternary relation is available without reflecting a primitive table.

The pin \(o=(2,\epsilon)\) forces both \(t\) and \(u\) to have phase one. The first relation consequently forces \(a,b\) to have phase zero. The second relation, together with \(p=(0,0)\), forces \(c\) to have phase zero and copies its data bit into \(u\). The remaining data equation is

\[
a_{\rm bit}+b_{\rm bit}+c_{\rm bit}=\epsilon.
\]

Conversely every such phase-zero boundary tuple extends uniquely through the displayed equations. Hence

\[
P_\epsilon
=\{((0,a),(0,b),(0,c)):a+b+c=\epsilon\}.
\]

Both ternary Boolean parity relations are therefore planarly definable on the two-element subset \(\{0\}\times\mathbb F_2\). Pinning one argument gives binary parity, and joining two ternary copies gives four-argument parity. Replacing the constraints of a planar Tseitin grid by these fixed gadgets preserves unsatisfiability and transfers stable families with a constant loss in width, as proved in Proposition 2 in §3. Consequently this seven-element pinned language has **unbounded planar consistency width**, despite the associated cellular automaton being nilpotent after three steps on every initial configuration.

The exact obstruction is reuse of a finite active patch: once one patch defines parity, repeating it gives arbitrarily large width obstructions. A bound on the height of each patch does not bound the size or width of diagrams formed from many copies.

### Complete finite verifier

The complete verifier is in Appendix D; save it as `nilpotent_ca_verify.py` and run `python3 nilpotent_ca_verify.py`. It checks all \(7^4=2401\) input windows determining three successive updates, and all \(7^3=343\) free boundary assignments for each pinned parity gadget. The latter check can evaluate the unique internal outputs directly because \(R\) is the graph of a function.

Observed output:

```text
Verified f^3 is everywhere bottom on all 2401 length-four windows.
Pinned depth-two gadget, charge 0 : [((0, 0), (0, 0), (0, 0)), ((0, 0), (0, 1), (0, 1)), ((0, 1), (0, 0), (0, 1)), ((0, 1), (0, 1), (0, 0))]
Pinned depth-two gadget, charge 1 : [((0, 0), (0, 0), (0, 1)), ((0, 0), (0, 1), (0, 0)), ((0, 1), (0, 0), (0, 0)), ((0, 1), (0, 1), (0, 1))]
```

## 12. Reflexive four-cycle parity and a simply connected counterexample

### Conclusions

The reflexive four-cycle with all singleton pins has unbounded planar consistency width. The proof below supplies planar definitions of Boolean negation and ternary NAND, then of parity. It does not infer a consistency lower bound from computational hardness.

Consequently, simple connectedness of a finite simplicial complex does not imply bounded planar width for its pinned ternary face relation. An explicit counterexample is the octahedral triangulation of the two-sphere.

Neither conclusion classifies arbitrary finite languages.

### 12.1. Reflexive four-cycle and planar lists

Let \(Q=\{0,1,2,3\}\), with arithmetic modulo four, and put

\[
E(a,b)\iff a-b\not\equiv2\pmod4.
\]

Thus \(E\) is the edge relation of a four-cycle together with all four loops. Every unary subset \(L\subseteq Q\) is defined by

\[
L(x)\iff\bigwedge_{q\in Q\setminus L}E(x,p_q),\qquad p_q=q+2,
\]

where every \(p_q\) is a fresh variable with the indicated singleton pin. Indeed \(E(x,q+2)\) excludes exactly \(x=q\). The diagram is a star of pinned leaves. All lists used below therefore have planar unary definitions.

An ordered pair \((a,b)\) encodes Boolean zero by \(a\) and Boolean one by \(b\). The primitive relation \(E\) is symmetric, so no binary port-order issue arises.

### 12.2. Boolean negation on \(A=(0,1)\)

Restrict the two distinct boundary variables \(x,y\) to \(A\). Introduce

\[
r\in(2,3),\qquad u\in(1,2),\qquad v\in(0,3),
\]

and impose

\[
N(x,y)\iff\exists r,u,v\;
E(x,r)\land E(r,u)\land E(u,y)
\land E(r,v)\land E(v,y).
\]

This defines exactly \(x\ne y\) on \(A\). Here is a direct table calculation. The edge from \(A=(0,1)\) to \((2,3)\) is Boolean disequality. The path from \((2,3)\) to \(A\) through \((1,2)\) has Boolean table \(\{00,01,11\}\). The path through \((0,3)\) has table \(\{00,10,11\}\). Their intersection is Boolean equality. Thus \(r\) and \(y\) have the same Boolean position, while \(x\) has the opposite position.

The two length-two paths form a cycle between \(r,y\), and \(x\) is a leaf adjacent to \(r\). Both boundary variables lie on its exterior face. All unary gadgets attach in separate sectors.

### 12.3. Translators to three Boolean pairs

Set

\[
P_0=(1,2),\qquad P_1=(1,3),\qquad P_2=(1,0).
\]

The following diagrams translate Boolean position from \(A\) to each \(P_i\).

For \(P_0\), take \(x\in A\), \(y\in(1,2)\), and impose a direct edge \(E(x,y)\) in parallel with the path

\[
x\;—\;(0,3)\;—\;(2,3)\;—\;y.
\]

The direct edge has Boolean table \(\{00,10,11\}\), and the three-edge path has \(\{00,01,11\}\). Their intersection is \(\{00,11\}\).

For \(P_1\), use the two parallel paths

\[
x\;—\;(0,3)\;—\;(2,3)\;—\;y,
\qquad
x\;—\;(1,2)\;—\;y,
\]

with \(x\in A\), \(y\in(1,3)\). Their Boolean tables are respectively \(\{00,01,11\}\) and \(\{00,10,11\}\), again intersecting in equality.

For \(P_2\), use the negation diagram of §12.2. The last pair \((1,0)\) reverses \(A\), so Boolean negation in the order \(A\) is Boolean equality from \(A\) to \(P_2\).

Each translator is a two-terminal planar diagram. Every displayed internal variable is fresh. No two distinct free variables are identified.

### 12.4. Ternary NAND in one Boolean domain

Use three variables \(y_i\in P_i\), one variable \(z\in\{0,1,2\}\), and the three edges \(E(y_i,z)\).

When \(y_i\) encodes zero, its value is \(1\), and its excluded neighbor is \(3\), which was already excluded from \(z\)'s domain. When \(y_i\) encodes one, its value is respectively \(2,3,0\), so it excludes respectively \(z=0,1,2\). Hence an allowed value of \(z\) exists exactly when the three Boolean inputs are not all one.

Substitute the translators of §12.3 on the three arms, with three distinct boundary variables \(x_0,x_1,x_2\in A\). The resulting boundary relation is

\[
\operatorname{NAND}_3=\{0,1\}^3\setminus\{111\}.
\]

The star and the substituted arm diagrams have a disk embedding with the three boundary variables on the boundary. Each unary restriction uses fresh pinned leaves. The common-domain NAND diagram has fourteen Boolean-pair variables and one three-valued internal variable, before expanding unary restrictions into their pinned leaves.

### 12.5. Planar parity

Negate all three inputs of \(\operatorname{NAND}_3\) to obtain \(\operatorname{OR}_3\). Pin one input of \(\operatorname{NAND}_3\) to Boolean one to obtain \(\operatorname{NAND}_2\). Define

\[
T_1(x,y,z)\iff
\operatorname{OR}_3(x,y,z)\land
\operatorname{NAND}_2(x,y)\land
\operatorname{NAND}_2(y,z)\land
\operatorname{NAND}_2(z,x).
\]

The relation is exactly-one-of-three. The ternary diagram is placed centrally and the binary diagrams along the three boundary arcs, giving a legal planar definition. Now put

\[
P(x,y,z)\iff\exists a,b,c\;
T_1(x,a,b)\land T_1(y,b,c)\land T_1(z,c,a).
\]

The incidence graph before substitution is a six-cycle with three exterior leaves. The integer identity

\[
x+y+z+2(a+b+c)=3
\]

implies odd boundary parity. Conversely, \(111\) extends with \(a=b=c=0\), and \(100\) extends with \((a,b,c)=(0,0,1)\); rotating the last assignment covers the two other unit rows. Thus \(P\) is exactly odd ternary parity.

Negating one argument yields even ternary parity. Pinning one argument yields both binary parities. Composing two ternary parity diagrams at one fresh variable yields both four-argument parities. Each has distinct free variables on its boundary in any chosen cyclic order, since the final Boolean relation is symmetric.

For any target consistency width \(k\), take the planar square-grid parity obstruction surviving width \(4k\), with odd total charge and grid side larger than \(8k+2\). Replace every constraint by the corresponding fixed planar definition. Completions are preserved. A tested internal variable depends on the at most four source variables at the replaced constraint; a tested original variable depends on itself. The union of source variables associated with at most \(k\) tested target variables therefore has size at most \(4k\). Fix one satisfying internal extension for each permitted source tuple. Using these fixed extensions transfers the source stable family to a target stable family of width \(k\), as in Proposition 2 in §3. The resulting instance remains unsatisfiable and planar. This proves unbounded planar width.

### 12.6. A simply connected face-template counterexample

Let \(K\) have vertices \(Q\cup\{s,t\}\), equatorial edges \(01,12,23,30\), edges from each pole to every equatorial vertex, and triangular faces

\[
\{s,i,i+1\},\quad \{t,i,i+1\}
\qquad(i\bmod4).
\]

There is no edge \(st\). This is the boundary triangulation of an octahedron: identify the three antipodal pairs as \((0,2),(1,3),(s,t)\), and map them to \((\pm e_1,\pm e_2,\pm e_3)\) in \(\mathbb R^3\). Its geometric realization is homeomorphic to \(S^2\), by radial projection from the origin. Simple connectedness can also be checked directly using edge paths: take the spanning tree consisting of the four edges from \(s\) to \(Q\), together with \(t0\). The four triangular faces incident with \(s\) make all four equatorial edge generators trivial. The faces \(t01,t12,t23\) then make \(t1,t2,t3\) trivial successively. These are all seven non-tree edge generators, so the edge-path fundamental group is trivial.

Define the symmetric ternary relation

\[
F(a,b,c)\iff\{a,b,c\}\text{ is a simplex of }K,
\]

where repeated coordinates are allowed, so one- and two-element supports are included.

With fresh variables pinned to \(s,t\), the unary diagram

\[
U(x)\iff F(x,s,s)\land F(x,t,t)
\]

defines exactly \(Q\). Neither pole is accepted, because \(st\) is not an edge; every equatorial vertex is adjacent to both poles. On \(Q\), the binary diagram

\[
E(x,y)\iff F(x,y,y)
\]

defines exactly the reflexive four-cycle of §12.1.

Both substitutions are planar. A repeated pole or repeated binary endpoint uses two parallel incidence edges at one ternary constraint; those edges can be placed next to each other in its prescribed cyclic order. For \(F(x,y,y)\), slot one is incident with \(x\), and slots two and three with \(y\); exchanging the two equal-valued endpoints is immaterial. Each singleton pin is a fresh leaf. The original three-variable relation is symmetric, but the construction does not need a reflected primitive.

Insert \(U\) at every simulated four-cycle variable and replace each \(E\) edge by its one-constraint definition. These are fixed planar definitions with distinct boundary variables. Thus the parity definitions and stable-family transfer above apply unchanged, now over the six-element face template \(F\). The pinned ternary face language of this simply connected complex has unbounded planar width.

### 12.7. Finite verification

The complete verifier is in Appendix E; save it as `reflexive_c4_octahedron_verify.py` and run `python3 reflexive_c4_octahedron_verify.py`. The complete standard-library program checks every unary subset definition on the four-cycle and on the octahedral template, all displayed two-terminal tables, the full common-domain NAND boundary table by exhaustive internal assignments, the exactly-one triangle identity, and all primitive face-table substitutions. The check verifies finite table equalities. The planar embeddings and arbitrary-width conclusion are supplied by the preceding proofs.

## 13. Why the general-domain obligation remains

### 13.1. A bound on explanatory pins is a different property

The Boolean relation \(A(x,y,z)\iff z=x\land y\) is preserved by coordinatewise AND, so Theorem 4 gives \(k=3\). Nevertheless it has no uniform bound on the number of pins in an inclusion-minimal conflict.

Take a planar binary tree of AND constraints with \(n\) input leaves. Pin every input to \(1\), and pin the root output to \(0\). These \(n+1\) pins are contradictory. Deleting the root pin allows the all-one assignment. Deleting any one input pin allows that input to be \(0\), and evaluating the tree then gives root output \(0\). The underlying unpinned diagram is satisfiable. Thus the minimal conflicting pin count is unbounded although the requested propagation width is bounded.

This explicitly separates the terminal-pin budget comparison in the request from Q28.

### 13.2. Algebraic and crossover limits

For finite templates with all singleton pins, the ordinary failure theorem can already supply a *full inverse image* of the addition relation on a nontrivial finite abelian group. In Definition 29 and Theorem 31 of *On the Constant-Factor Approximability of Minimum Cost Constraint Satisfaction Problems*, the interpretation uses a subset of the original domain and a surjection onto the group. The inverse-image table is definable by an unrestricted existential conjunction. Thus the saturation required by §9 is available for a suitable choice of unrestricted witness. The missing step is a disk definition in a usable port order, or another source of planar contradictions. Definitions produced by the theorem can have wires that cross. Section 7 shows that even unary predicates can distinguish the two settings. [Definition 29 and Theorem 31](https://drops.dagstuhl.de/storage/00lipics/lipics-vol353-approx-random2025/html/LIPIcs.APPROX-RANDOM.2025.19/LIPIcs.APPROX-RANDOM.2025.19.html)

The crossover theorem in §4 is likewise conditional. Its hypothesis is stronger than is needed for a negative library. For example, odd ternary parity restricted to the two values \(0,1\) in \(D=\{0,1,2\}\) already yields the planar negative witnesses of §6. A full-domain crossover cannot be defined with four distinct boundary variables: each boundary variable must permit value \(2\), so none can be incident with a parity constraint or a singleton pin. All four would then be independent unconstrained variables, giving \(D^4\), not \(C_D\).

Enumerating finite counterexamples also does not finish the recognition problem. For any proposed width \(k\), one can enumerate finite legal embeddings, test unsatisfiability by exhaustive assignments, and run the exact deletion algorithm. This search terminates whenever that particular \(k\) fails. The negative library condition requires failure of **every** admissible \(k\). Conversely, observing no counterexample up to a finite diagram size does not certify a bound.

The definition has the effective quantifier form

\[
\exists k\ge\max(2,r)\;\forall I\;
\bigl[I\text{ legal}\Longrightarrow
(H_k(I)\ne\varnothing\Longrightarrow I\text{ satisfiable})\bigr],
\]

where the predicate for a fixed finite encoding of \(I\) is decidable. This is a quantifier description, not a terminating recognition procedure or an undecidability proof.

**Remaining obligation.** Decide the case where the linked identities fail and the library falls outside the classifications below, or prove that this decision is undecidable. The missing case includes intermediate families of planar unary restrictions on templates lacking a Mal’tsev operation. The ternary witness lemma in §15 still applies there. A missing triple alone cannot certify failure of bounded width, as the AND example shows. Sections 18–19 give sufficient negative certificates with explicit tests on a supplied ternary disk. No proof here ensures that the search for such a disk terminates on every remaining input.

## 14. Finite verification

The complete Python 3 program in Appendix A implements the exact fixed-point deletion rule, the finite WNU-pair enumeration, and the Boolean preservation test. It uses only the standard library.

Executed results:

```text
Boolean single-table cases: 217 YES, 56 NO; all 273 agree with the complete WNU-pair enumeration.
EXACTLY-ONE triangle: all 8 boundary tuples checked; exactly the 4 odd tuples have an extension, each unique.
Exact consistency checks: equality path rejected at k=2; odd disequality triangle survives k=2 and is rejected at k=3; repeated-variable and nullary contradictions rejected.
4x4 parity grid: 24 variables, 16 constraints; unsatisfiable by odd total charge, with a nonempty stable k=4 family (12951 scopes).
All finite checks passed. They do not classify arbitrary domains.
```

The 273 cases are all nonempty single Boolean tables of arities one through three. They are not an exhaustive test of arbitrary finite languages. The proofs, rather than these finite checks, establish Theorem 4 and the arbitrary-width parity construction.

The new finite checks are also complete programs, in Appendices B–E. They check the algebraic and boundary-table calculations used in the new proofs:

| Check | Exhaustive scope | Result |
|---|---|---|
| Chiral quasigroup crossover | Every generated reduced Latin table of orders 1–5: 63 tables | Exact swap; every listed gate rotation clockwise |
| Clebsch unary restrictions | All 80 nonadjacent pairs | Exact two-pinned-leaf definitions |
| Clebsch NAND diagram | All eight boundary tuples of the expanded 77-variable, 79-edge pinned graph | Exactly the seven NAND tuples |
| Nilpotent automaton | All 2,401 length-four input windows | Third update always bottom |
| Nilpotent-automaton parity diagram | All 343 boundary assignments, for each charge | Exactly the four prescribed parity tuples |
| Reflexive four-cycle and octahedron | All 16 unary subsets and all 16 binary substitutions | Exact unary and binary relations |
| Reflexive four-cycle NAND | All 49,152 assignments of the 15-variable diagram | Exactly the seven NAND tuples |

Additional finite checks for §§15–19 gave the following results.

- All 2,825 linear subspaces of \( (\mathbb F_2^2)^3 \) were tested. There were 8,964 pair-supported missing triples across 630 tables. The restriction and quotient in §15 gave a nontrivial full inverse Latin image in every case.
- On all 512 binary tables on three values, the neutral pairs from §16 agreed with the pairs on which no conservative binary polymorphism was commutative, by checking all 64 choices. In every case one preserving operation simultaneously chose a preferred value on each other pair and projected to its first argument on the neutral pairs. The binary full-projection classification in §17 also passed direct enumeration of all 65,536 binary tables on four values.
- For the counting disk in §18, all 2,804 tuples of residues for moduli 2 through 6 and vertex degrees 2 through 4 were encoded, carried through the adjacent gates, and checked against the two output pin/block tests. Each test accepted precisely its residue class. In the modulo-nine example in §19 the fixed table contained exactly the 243 triples satisfying addition modulo three, with three final classes per slot.

The finite checks do not substitute for the arbitrary-width arguments. In each negative case the full proof uses a fixed planar definition, exact boundary semantics, and the stable-family transfer theorem.

## 15. A decision procedure for libraries with a Mal'tsev polymorphism

**Theorem.** Suppose a ternary operation `p` on the domain preserves every table and satisfies
\[
p(x,y,y)=p(y,y,x)=x.
\]
Then bounded consistency on all the pinned disk diagrams is equivalent to the existence of a majority polymorphism. Both hypotheses can be checked by enumerating ternary operations on the given finite domain. A majority gives the bound \(\max(3,r)\) from §2. In its absence, the proof gives legal planar contradictions surviving every admissible width.

This includes all languages of affine cosets of subgroups of powers of a common finite abelian group, in any dimension. The operation \(p(x,y,z)=x-y+z\) preserves each coset. The procedure only needs the tables. Empty tables are preserved vacuously.

### Detecting failure of majority by a ternary disk diagram

Call a relation *2-decomposable* if membership is equivalent to membership in all its projections to at most two slots, including the empty projection. The following intermediate equivalence applies to **every** finite pinned library.

**Lemma.** There is a majority polymorphism if and only if every ternary relation definable by a legal disk diagram with three distinct terminals on its boundary is 2-decomposable.

A majority preserves relations defined by diagrams, by applying it to three complete witnesses. If the three pairs of a proposed triple each extend to a row, take one such row for each pair. Their coordinatewise majority is the proposed triple.

Conversely, assume all ternary disk relations are 2-decomposable. Each primitive table is then 2-decomposable. Otherwise take a tuple that passes the pair tests and fails the table. Choose an inclusion-minimal set of its slots on which the prescribed values have no extension. Its size is at least three. Leave three of those slots free, pin the other slots in the minimal set to their prescribed values, and leave each slot outside the set existentially quantified. This one-box disk accepts each prescribed pair after projection and excludes the prescribed triple.

Consequently any instance, including a nonplanar one, can be analyzed as an equivalent binary network. Replace a table by its unary and binary projections on the original formal slots before making the identifications in its occurrence. These projections have unary and two-terminal disk definitions. A repeated variable in a binary condition gives a unary condition by joining the two terminals around the outside of the defining disk. Nullary contradictions can be checked immediately.

We need a property of path consistency on these binary networks. Use a unary domain \(U_i\) for each variable and a binary relation \(P_{ij}\) on each distinct pair, initially intersecting the constraints and imposing the unary restrictions. Use the full relation for unconstrained pairs. Set \(P_{ji}=P_{ij}^{-1}\). Iterate unary support checks on every pair and the path updates
\[
P_{ij}\ \leftarrow\ P_{ij}\cap (P_{ih}\circ P_{hj})
\quad(h\ne i,j),
\]
where the composition existentially chooses a common value at \(h\). After each domain change restrict incident pairs to their endpoint domains. Every intermediate unary and binary relation has a disk definition. Projection caps an end, composition joins two diagrams in series, and intersection places them in parallel between common terminals. A two-terminal disk can be rotated to position either terminal first. These operations preserve the port orders *within* each diagram. Use fresh copies for each operand, so this argument concerns the definition of an individual relation and works for a network of any genus.

At a nonempty fixed point, **any assignment to a subset that respects its unary domains and pair relations extends to a solution**. To add a variable \(x\), each assigned \(i\) with current value \(a_i\) imposes a set
\[
F_i=\{b\in U_x:(a_i,b)\in P_{ix}\}.
\]
Each set is nonempty by support, and any two intersect by the path test through \(x\). If their total intersection is empty, take a minimally conflicting subfamily. Keep three leaves of this subfamily free and pin the rest to their assigned values in a star of the two-terminal \(P_{ix}\) diagrams with center in \(U_x\). The prescribed triple cannot extend in the star. For each prescribed pair, omitting the third set leaves a common center value by minimality. That center value has *some* neighbor at the third leaf by unary support. Thus the pair extends to a full row of this ternary disk relation. This contradicts the hypothesis of the lemma. An empty assigned set allows any value in the nonempty domain. Successive additions now complete the assignment.

Apply the extension property to the following finite network. Introduce a variable \(X_t\) for each triple \(t\in D^3\). For each table and each three of its rows impose that table on the variables indexed by their column triples. Solutions are precisely ternary polymorphisms. The three coordinate projections are solutions, so their restrictions survive every path and domain update. Prescribe \(X_t\) to be the repeated entry whenever \(t\) has one. Any two prescriptions are witnessed together by a coordinate projection, since two subsets of at least two positions in a three-position set intersect. This partial assignment therefore respects every final domain and pair relation. Its extension is a majority polymorphism, proving the lemma.

### From a ternary obstruction to a Latin relation

Suppose now that \(p\) is a Mal'tsev polymorphism and there is no majority. By the lemma there is a planar ternary relation \(R\) containing extensions of every pair of a missing triple \((a,b,c)\). Such a diagram can also be found by enumerating finite disks and calculating their boundary tables. Write \(P_{ij}\) for the pair projections of \(R\). Every binary relation preserved by \(p\) is *rectangular*. Three corners \((u,v),(u',v),(u',v')\) give the fourth \((u,v')\) by applying \(p\) coordinatewise. Thus two neighborhoods on the same side are disjoint or equal. This applies to the pair projections.

Choose \(t=(a,b,c_0)\in R\). For each slot \(i\), let \(U_i\) contain those values \(d\) such that \((d,t_j)\in P_{ij}\) for both other slots \(j\). Each restriction has a planar unary definition by attaching two pinned projection diagrams. The missing triple belongs to \(U_1\times U_2\times U_3\). Restrict the three terminals of \(R\) to these sets, obtaining a disk relation \(S\).

Every pair projection of \(S\) is full on its two sets. Indeed, for \(x\in U_i\) the neighborhoods of \(x\) and \(t_i\) in every \(P_{ij}\) coincide, since they contain \(t_j\). For \(y\in U_j\) we have \((t_i,y)\in P_{ij}\), hence \((x,y)\in P_{ij}\). Complete that pair to a row of \(R\) with remaining value \(z\). The same neighborhood equalities give compatibility of \(z\) with both \(t_i\) and \(t_j\), so \(z\in U_k\). The row belongs to \(S\), as asserted.

For each slot, partition its values by equality of their sets of completing ordered pairs in \(S\). Viewed as a binary relation between that slot and the other two together, \(S\) is rectangular by the same calculation, using \(p\) coordinatewise on the ordered pairs. Hence two sections sharing even one pair coincide. Replacing any slot value by another in its class preserves membership. On the three class sets, any two classes have a completion by full pair projection. Its third class is unique since, after choosing fixed representatives of the first two classes, any two possible third values share this completing pair. The quotient is therefore Latin, and \(S\) is its full inverse image. Its order exceeds one because \(S\) excludes \((a,b,c)\) within the product of its supports. Section 9 transfers arbitrary-width contradictions for exactly this hypothesis. The construction uses a mathematical flattening to prove rectangularity. All physical additions to the original ternary disk are attached separately at its terminals.

Bulatov and Marx use rectangular projections and a minimal missing tuple in their analysis of global cardinality constraints. Here the ternary witness comes from a disk, its unary restrictions attach at individual boundary terminals, and the resulting Latin relation gives lower bounds for the specified consistency test. [Bulatov and Marx, Lemmas 2.10 and 6.5](https://lmcs.episciences.org/1025/pdf)

**A binary example.** Take \(D=\mathbb F_2^2\) with three equivalence relations, one for agreement on each of \(u\), \(v\), and \(u+v\). Join three exterior variables to one central variable by these three relations in turn. A boundary triple \((x,y,z)\) extends precisely when \(x_1+y_2=z_1+z_2\). In fact the first two tests fix the center to \((x_1,y_2)\) and the third tests the displayed equation. This planar star gives the full inverse image of XOR and decides the library negatively. Each individual primitive only compares two wires.

**Application to other libraries.** Any finite collection of planar definitions whose tables jointly admit a Mal’tsev operation and lack a majority is a negative certificate for the host library. First use this theorem on those tables with their exhibited boundary orders. Then apply §3 to their unsatisfiable planar instances, choosing the starting width to cover the substitution loss. Arbitrary further tables in the host do not affect the resulting instances.

The theorem gives the same verdict for ordinary and planar width throughout the class with a Mal'tsev polymorphism. For example the coordinate permutations in §9 preserve a majority even though a chosen projection of the rows has XOR as its image. The class partition just proved arises from the sections themselves and carries the full inverse-image guarantee.

## 16. A decision procedure when lists of two and three values can be imposed

**Theorem.** Suppose that each two-element and each three-element subset of \(D\) can be imposed at a wire by a one-terminal planar diagram. The bounded-width test of §2 is then **necessary and sufficient** for Q28. In particular, it decides the problem for every conservative library (one containing every unary relation). One can run the test directly on the original tables and return \(\max(3,r)\) on success. The proof below constructs planar negative witnesses in the other case. A list equal to the whole domain requires only an unconstrained wire.

### Implications between two-value lists

For a pair \(P\subseteq D\) and \(a\in P\), write \(L=(P,a)\) for the assertion that a wire in \(P\) has value \(a\). Write \(L^*\) for the other value of the pair. Build a finite directed graph on these literals.

Take any primitive table, restrict its formal slots independently to singletons or pairs, and project away singleton slots. Use every such nonempty restricted table. A *minimal conflict* is an assignment on some of its remaining slots that has no extension to a row although every proper subassignment does. For every two distinct positions of a minimal conflict carrying literals \(L,M\), insert the arrows \(L\to M^*\) and \(M\to L^*\). The graph reverses arrows under the involution \(*\). Distinct occurrences can carry literals from the same pair.

Each arrow has a two-terminal disk diagram for a Boolean implication on the indicated lists. Pin the other entries of the minimal conflict, leave all unspecified entries existential, and attach the box's unary lists. The pair of truth values (true, false) is impossible for the indicated source and target assertions. The diagram admits both (true, true) and (false, false), by dropping one of the two entries of the minimal conflict and using the unique other value on its pair. Composing along a path preserves these three facts. Paths in both directions, imposed in parallel, give an exact bijection of the lists matching the two assertions. In particular a path from \(L\) to \(L^*\) and one back give a planar negation on \(P\). Call such a pair *neutral* in this proof.

Pass to the partially ordered set of strongly connected components, ordered by reachability. A component is fixed by \(*\) precisely when it contains neutral literals. Give fixed components sign zero, and give the others opposite signs on dual components, nondecreasing along arrows. Here is a construction. While a nonfixed component remains, take a minimal nonfixed component that is minimal in the whole remaining order, mark it negative, and mark its maximal dual positive. Remove the two and repeat. Such a minimal component always exists. Otherwise a nonfixed \(X\) has a minimal fixed \(F\le X\), and some minimal fixed \(F'\le X^*\le F\). Thus \(F'=F=X^*\), a contradiction. The signs constructed in successive rounds have the required order. Exactly one value of each nonneutral pair is positive.

Define an idempotent binary operation \(f\) by choosing the positive value of a nonneutral pair and the first argument on a neutral pair. It preserves every primitive. Given two input rows, use as the box at each slot the set of its two input values. If the output violates the table it contains a minimal conflict in this box. A one-slot conflict cannot occur because \(f\) chooses an input value. If the conflict has a positive literal, every other literal in it is negative by the arrows. Whenever \(f\) returns a negative value both inputs must have that value. Whichever row supplies the positive value then realizes the whole conflict. If there is no positive literal, the first row realizes all the neutral literals as well as the negative ones. Both cases contradict that the inputs are rows.

### Combining the remaining pair choices

Form a finite many-sorted language. There is a sort for each nonempty \(B\subseteq D\) of size at most three whose two-element subsets are all neutral. For each primitive and every choice of a sort at each slot, use the restriction of its table to that product, with the corresponding types. Include the singleton pins in each sort. Every such table on appropriately typed terminals has a disk definition over the original library, by placing its unary list at each slot.

First suppose the sorted language admits a majority operation \(m_B:B^3\to B\) at each sort, jointly preserving all its typed tables. Construct three ternary polymorphisms \(h_1,h_2,h_3\) of the original library as follows. Start with the three projections. A step chooses one coordinate projection \(\pi_j\) and simultaneously replaces each \(h_i\) by \(f(h_i,\pi_j)\). Among the finitely many attainable triples of functions choose one minimizing
\[
\sum_{t\in D^3}|B_t|,\qquad B_t=\{h_1(t),h_2(t),h_3(t)\}.
\]
At every input \(t\) all these values come from entries of \(t\), by conservativity. A step applies a single map to the old set at each input and so cannot increase its cardinality. If \(B_t\) contains a nonneutral pair, choose \(j\) at which its positive value occurs in \(t\). The map at \(t\) merges the two values of that pair, contradicting minimality. Thus every \(B_t\) is one of the sorts.

Set \(g(t)=m_{B_t}(h_1(t),h_2(t),h_3(t))\). For any three primitive rows, their images under the three \(h_i\) are rows of that same table. They lie in the typed restriction to the sorts \(B_t\) indexed by their columns. Preservation of the restriction by the sorted majority shows that \(g\) preserves the original primitive. On a neutral pair the three functions \(h_i\) still agree with the original projections, since \(f\) always returns its first argument there. Thus \(g\) acts as majority on that pair. On any input with both members of a nonneutral pair, its positive value persists among the three outputs at every step, since it is chosen against either member. The final set is a singleton, so \(g\) selects that positive value. In particular on each nonneutral pair \(g\) is the ternary join in the order that puts its positive value last. Take
\[
v=g,\qquad w(x,y,z,t)=g(g(x,y,z),g(x,y,t),g(x,z,t)).
\]
On neutral pairs these have the linked near-unanimity values. On the other pairs both take the join of all their inputs. This proves all the §2 identities, which only involve two distinct values at a time.

Now suppose the sorted majority does not exist. The ternary disk lemma in §15 applies with types. In its proof use a separate variable \(X_{B,t}\) for each sort \(B\) and \(t\in B^3\). Each path composition joins matching sorts, each unconstrained pair is the product of its sorts, and the star extends over its center's sort. The three projection solutions and the intersection of their pairs of majority positions are unchanged. Thus there is a sorted ternary disk relation with an excluded triple whose three pairs all extend. Expand its typed primitives in the original library and attach sort restrictions to the variables. At terminal \(i\) let \(a_i\) be the excluded triple's value. Choose one row witnessing each of its three pairs. The row differing only at slot \(i\) supplies a second value \(b_i\ne a_i\). Trim that terminal to \(P_i=\{a_i,b_i\}\) by its unary list. The trimmed relation still contains the three witness rows. Each \(P_i\) belongs to a sort all of whose pairs are neutral, so it has the negation diagram already constructed.

These three pairs can carry one common Boolean signal. For any two terminal positions, pin the third to its excluded value. The resulting binary relation contains both choices with exactly one of the two entries equal to its excluded value and forbids the choice in which both equal it. Intersect this relation with a copy preceded on *both* terminals by the corresponding negations. The intersection is exactly the bijection matching opposite Boolean values, in the convention that \(a_i\) denotes true. One extra negation gives the bijection matching equal values. These binary constructions use only parallel and series compositions in disks. Use them on the three arms to put the trimmed ternary relation on one common pair. Its three witness rows have the excluded triple as their Boolean majority. The resulting Boolean language also contains negation, which excludes AND and OR as polymorphisms. Section 6 therefore supplies unsatisfiable planar instances surviving arbitrarily large width. After substituting the fixed disks, §3 gives the claimed lower bound on the original domain. Common-pair variables can each receive their unary list, including any otherwise isolated variable.

The sorted-majority alternatives are exhaustive. They give either the linked pair of operations on the original tables or the planar witnesses that refute every proposed bound. The implication graph uses minimally infeasible partial assignments as in the Boolean aggregation literature. Here the two admitted rows along each path, the planar implementation of the arrows, and the reduction of three projection images to the sorts \(B_t\) are needed for the width conclusion. [Dokow and Holzman, *Aggregation of binary evaluations*](https://holzman.technion.ac.il/files/2012/09/jetagg.pdf)

### When the slot supports themselves have size at most two

The same conclusion holds, without any extra unary-list hypothesis, if every slot of every nonempty table has at most two values in its projection. Indeed, a particular slot with two values already implements its pair list by existentially filling the other slots of a fresh copy of the primitive. In the implication graph only pairs occurring as such projections are needed. All other pairs have isolated literals, and can receive either orientation. In the sorted language construction one need only consider pair and singleton sorts at each original slot: intersecting the projection with a larger sort adds either no restriction, a singleton, or the empty set. More explicitly, take as sorts only the neutral pairs occurring at slots and all singletons. In a preservation test the set \(B_t\) at a slot lies within its primitive pair. If it is a pair, it is neutral and occurs there. On triples outside these preservation tests define \(g\) directly: choose majority on any neutral pair, the ternary join on a nonneutral pair, and the first entry on triples of distinct values. No primitive can test a three-distinct column in this case. The typed proof and the negative construction now require only the available pair lists and pins.

## 17. The opposite extreme for unary restrictions

Suppose \(|D|\ge3\) and every unary relation definable by a disk with one external wire is empty, a singleton, or all of \(D\). Under this promise the linked-WNU test of §2 is again necessary and sufficient. This result has two cases depending on which binary relations can occur.

For a two-terminal disk relation projecting onto all of \(D\) on both sides, pinning a terminal gives a nonempty unary fiber. Every row and column of its incidence matrix therefore has either one entry or all entries. If no row or column is full this is a permutation graph. A full row and no full column would force every column to consist just of its entry in that row, contradicting full projection on the first coordinate. The same holds with the roles reversed. Two full rows force every column to be full. Thus besides the full relation and permutation graphs, the only possibility is one full row and one full column with no other entries, the relation \(x=a\lor y=b\). Joining its two terminals defines the unary set \(\{a,b\}\), so \(a=b\). Crosses with two different centers also give a forbidden two-value list, by intersecting the crosses and projecting onto one slot. Hence all crosses, if any, share one center \(c\). Every definable permutation fixes this center: intersect its graph with the cross and project to obtain \(\{c,\pi^{-1}(c)\}\).

If a cross exists, the binary operation that returns the common argument on equal inputs and returns \(c\) on unequal inputs preserves every table. Indeed, take two rows of a primitive, pin their agreeing slots, and leave their differing slots free. Each free slot has full unary projection. If these slots cannot all be set to \(c\), take a minimal obstructing subset. Its size is at least two. Of the slots in this subset leave two free, pin the others in the subset to \(c\), and project away all slots outside the subset. The resulting planar binary relation omits \((c,c)\) and contains rows \((a,c),(c,b)\) with \(a,b\ne c\), by minimality. Both projections are full by the unary promise. Every binary possibility above contains \((c,c)\), a contradiction. The operation is the meet of the semilattice with bottom \(c\) and incomparable remaining values. Its ternary and quaternary iterates give the linked operations in §2.

If no cross exists and a majority fails, take the ternary disk relation of §15 with a missing triple that is supported on every pair. All its slot supports are full, since each has at least two values among the three pair witnesses. Each pair projection is full as well. A permutation projection from slot \(i\) to \(j\) would force any witness for the prescribed pair on \(i,k\) to have the missing triple's value also at \(j\). Next pin any one coordinate of the ternary relation. Each resulting binary slice has full unary projections, by fullness of the ternary relation's pair projections. Hence each slice is either full or a permutation graph. A full slice at \(x=a\) gives a full row in every slice at fixed \(y\), making all of those slices full. This would allow the missing triple. The same argument works at any coordinate. All slices are therefore permutation graphs. The ternary relation is Latin, giving the planar lower bound by §§3 and 8. A majority gives the positive case directly.

The promise here concerns all unary disk relations. On inputs satisfying it, the finite operation test classifies the library without first having to recognize the promise.

**A consequence for three values.** Every three-element library whose primitive tables are 2-decomposable, including every binary library on three values, is decided by the linked-WNU test. If all three two-element lists are available, §16 applies. Otherwise any pairwise-intersecting finite family of nonempty planar unary sets has nonempty intersection. A singleton in the family belongs to every member. Without a singleton, the only way to have empty intersection on three elements is to use all three two-element sets. Now apply the binary-network argument of §15. Its sets \(F_i\) are unary disk relations, since each is a fiber of a two-terminal disk relation. At the path-consistent fixed point they intersect pairwise and hence jointly. The indicator construction therefore gives a majority polymorphism in this case.

### Why adjoining unavailable lists changes the problem

On \(D=\mathbb F_2^3\), let \(E_i(x,y)\) test equality of bit \(i\), for \(1\le i\le3\). Bitwise majority preserves these comparisons and singleton pins. Every unary diagram over this library has a set of solutions that factors over the three bits: each displayed condition, including a pin, is a conjunction of conditions on individual bits, and witnesses on different bits can be chosen independently. Thus proper diagonal and exactly-one lists need additional primitives. If one supplies the two lists
\[
P=\{000,111\},\qquad U=\{100,010,001\},
\]
a star with center in \(U\) and three terminals in \(P\) joined by the respective \(E_i\) implements Boolean exactly-one. Two inputs of that Boolean relation give neither their AND nor their OR in general, and the majority of its three unit rows is forbidden. Sections 3 and 6 therefore give planar contradictions surviving every width for the enlarged library. The original library has bounded width even on unrestricted diagrams. This explains why the hypothesis in §16 matters for the general decision.

## 18. An abelian obstruction requiring only three concrete rows

Let a three-terminal disk have table \(T\) with supports \(B_i\). Suppose there are maps \(d_i:B_i\to G\) into one finite abelian group, a nonzero \(\delta\in G\), and two values \(a_i,b_i\) at each slot with \(d_i(a_i)=0\) and \(d_i(b_i)=\delta\). Assume every row satisfies
\[
d_1(x)+d_2(y)+d_3(z)=\delta,
\]
and that the three rows with exactly one \(b_i\) and the other two entries \(a_j\) occur. **The host library has unbounded planar width.** This criterion allows incomplete binary projections, arbitrary other representatives and arbitrary orders of \(\delta\). In particular \(\delta\) may have smaller order than the exponent of \(G\).

**Putting the three pairs on one wire type.** Encode bit 0 by \(a_i\) and bit 1 by \(b_i\). Pinning slot \(k\) to \(a_k\) gives a two-terminal relation from type \(i\) to type \(j\) that admits both encoded complementary pairs, and all its rows satisfy \(d_j(y)=\delta-d_i(x)\). Using two such links through the third type gives transport between any two different types that preserves the decoded value and admits both encoded equal-bit pairs. Three links around the types give a complement on type 1. Transport the arms of \(T\) so every external wire has type 1. Write \(d=d_1\), and attach the unary projection \(B_1\) when necessary. Complementing an output arm gives a disk on \(x,y,z\) such that

- every solution satisfies \(d(x)+d(y)=d(z)\),
- each encoded triple of bits with ordinary integer sum \(x+y=z\le1\) has a solution.

In this second statement the symbols denote bits before encoding. These two guarantees hold whichever arm is chosen as output: the strong three-row condition and the decoded equation are both symmetric before complementing. The underlying tables keep their own clockwise orders.

**Counting on parallel Boolean wires.** A planar gate on two neighboring tracks uses one hidden wire \(t\) and two of the preceding additions, imposing the decoded equations \(u+t=u'\) and \(v'+t=v\). Here and in this gate description the equations use decoded values. The terminals occur with \(u,u'\) on the left track and \(v,v'\) on the right. All solutions conserve the sum on the two tracks. For encoded inputs the gate admits the sorted outputs \((\max(u,v),\min(u,v))\): choose the encoded transfer bit \(t=1\) for the input 01, and \(t=0\) otherwise. Thus a fixed sequence of adjacent compare-exchanges (for example repeated bubble-sort passes) can send every encoded input string to its sorted string of the same weight, while **every** solution conserves the sum of the decoded values. The second conclusion holds even when intermediate wires take values outside the encoding.

Let \(N\) be the exponent of \(G\). Represent a residue \(j\in\mathbb Z/N\) by a bundle of \(N-1\) bits of weight its representative in \(\{0,\ldots,N-1\}\). At a vertex of degree \(s\) and charge \(c\in\{0,1\}\), place the \(L=s(N-1)\) incoming bits in their boundary order and sort them as above. Pin the first \(c\) outputs to encoded 1. Divide as many remaining positions as possible into consecutive blocks of length \(N\), identify the wires within each block, and pin the final remainder to encoded 0. These identifications are on adjacent output positions, away from the input bundles. Each block contributes zero in \(G\) on *any* solution, since its contribution is \(N\) times one group value. Hence the sum decoded from the incident bundles must be \(c\delta\). Conversely, any encoded binary input of weight congruent to \(c\) modulo \(N\) has a solution: its sorted output starts with the required ones, is constant on each full block and ends with the required zeros. We use degrees at least two, so there are enough output positions. The argument only uses bundle weights and tolerates reversal of the within-bundle order when joining disks.

**The witnesses.** On a square grid put a residue in \(\mathbb Z/N\) on every edge, with the *unsigned* incident sum required to equal \(c_v\) at vertex \(v\). Set one black vertex's charge to 1 and all others to 0. These source instances have strategies of arbitrarily large width by the following version of §5. Multiplying the equations by the alternating bipartition signs gives each edge opposite coefficients at its ends. For a defect at a specified vertex, correct just that vertex's charge so the signed charge total is zero. Set off-tree edges to zero and solve on a spanning tree from its leaves. This gives a full residue assignment with exactly that defect. Changing consecutive edges on a path by alternating increments transports the discrepancy from one end to the other and preserves the interior sums. The increments can always cancel the old discrepancy since the endpoint coefficient is a unit. For at most \(k\) tested edges use as admissible partial assignments those having a full witness with sole defect in the majority component of the grid minus the tested edges. On a grid of side greater than \(2k+2\) this component exists by the untouched-row-and-column argument of §5. A restriction enlarges the component, and before testing a new edge the defect can be moved along untested edges into the new component. Its whole vertex scope is never tested. This proves stability.

Replace each edge by its bundle and use the counting disks just constructed. A target solution would give a group value on each edge by summing its bundle. Subtracting all white equations from all black equations would give \(0=\delta\). Thus every target instance is contradictory.

For the width transfer, fix the binary encoding of each source residue on each edge bundle and, for each allowed source tuple at a vertex, fix one full extension inside that vertex disk. Each tested bundle wire then depends on one source edge and each tested internal wire on at most four. Take a source family of width \(4k\). On a set of at most \(k\) target variables, use all assignments obtained from source-family rows on the union of their dependencies by these fixed choices. Restricting preserves the choices. Adding a target variable extends the source row by at most four edges. A fully tested constraint involving an internal wire is satisfied by the selected disk extension. For a constraint on bundle wires alone, restrict to its source edges and extend within the source family to the whole vertex scope; the prescribed encoding of those tested wires is unchanged. Hence the target family is stable at width \(k\). All source variables have precisely two occurrences, so each bundle runs along a single edge corridor with no need to branch a bundle around a variable vertex.

The group test for a supplied ternary table in this criterion is effective even without a proposed \(G\). Enumerate the choices of the six representatives. Present an abelian group with one generator for each slot-value pair and one for \(\delta\). Impose the row equations and the six specified value equations as integer linear relations. A finite quotient in which \(\delta\) survives exists exactly when its class in this presented group is nonzero. Smith normal form decides this: a nonzero torsion coordinate survives in its finite cyclic factor, and a nonzero free coordinate survives reduction modulo any integer larger than its absolute value. This gives the required finite group and maps.

**A consequence for a proposed planarization.** Suppose an unrestricted affine gadget is drawn with wire crossings and three complete witness assignments realize the three encoded rows above. Whenever a crossed wire is constant across the three witnesses, it can be pinned to that constant on both sides of the crossing and cut there. This retains all three witnesses and every surviving solution still gives a solution of the original gadget by joining the two equal constants. If such cuts open every crossing, the planar result just proved applies even if many other boundary rows were lost. In general the three assignments can vary on both wires of a crossing. The unrestricted first-power interpretation theorem in §13 does not give the required constancy.

## 19. Saturating the fibers of a ternary disk relation

There is a separate finite negative test for a ternary disk relation \(R\) with full projections on each pair of its three supports \(B_i\). Suppose maps from the three supports onto the carriers of a nontrivial Latin relation send every accepted row into that Latin relation. Arbitrary representatives of a quotient row need not give an accepted row of \(R\). Nevertheless the host is negative.

To see this, first allow two values in slot 1 to be exchanged if some fixed pair of values in the other two slots completes both. The equivalence relation generated by these exchanges has a two-terminal disk definition. For each \(c\in B_3\), pin slot 3 to \(c\) in a fresh copy of \(R\), giving a two-terminal relation \(L_c\) between slots 1 and 2. The series composition with its converse relates those slot-1 values having a common neighbor in \(L_c\). This relation is reflexive on all of \(B_1\) since the projection on slots 1 and 3 is full. It is also symmetric. Compose the relations for the finite list of \(c\)'s in order, and repeat that whole list \(|B_1|\) times. A path in the union of length at most \(|B_1|-1\) can take one step on each pass and wait at its current value at all other factors. Conversely every walk through the composition uses only those exchanges. This gives the required equivalence \(E_1\). The same construction with the respective slots gives \(E_2,E_3\). Each exchange links two values with the same Latin image, because the two other images determine the third uniquely.

Attach the three equivalences on separate arms of the ternary disk, allowing any representative of the corresponding \(E_i\)-class to enter the original relation. The resulting table contains the old one, keeps all concrete pair projections full, and still maps into the same Latin relation. Recompute the exchanges and repeat. Since the table only grows within a fixed finite product, the procedure reaches a fixed table \(S\). It is saturated under its final three equivalences by construction. On their class sets all pairs have a completion by fullness. Given two possible output classes over the same input classes, fix identical representatives of both inputs in two witnessing rows using saturation. The two outputs now share one exact completing pair, so they are in the same exchange class. This proves uniqueness in every slot. The quotient is Latin and is nontrivial because each exchange class stays within one original Latin fiber. The fixed table therefore satisfies §9, with a constructed disk definition. The finite procedure computes the final table and its classes even without the maps. For pairwise-full input it detects whether a nontrivial Latin image exists: such an image forces success as just proved, and the final class maps themselves give an image of the initial table whenever the final quotient is nontrivial.

For example, on \(\mathbb Z/9\) take all rows \(z=x+y\), together with \((0,0,3)\). The table has full pair projections and maps to addition modulo 3. There is no choice of three slot-wise sections lifting every modulo-3 addition row in this particular quotient. If \(a_i,b_j,c_k\) were representatives, then for \(i=1,2\) the special row is unavailable, so \(a_i+b_j=c_{i+j}\) modulo 9. Subtraction gives \(c_{t+1}-c_t=a_2-a_1\) for all \(t\) modulo 3. Summing gives \(3(a_2-a_1)=0\) modulo 9, impossible since \(a_2-a_1=1\) modulo 3. The saturation procedure still constructs the negative certificate.

## 20. What conditioning can recover from an unrestricted witness

Let \(I\) be any instance for which splitting the occurrences of at most \(h\) variables into independent leaves permits a legal disk drawing. If \(I\) is unsatisfiable and has a stable family of width \(k+h\), then there is an unsatisfiable **pinned legal** instance with a stable family of width \(k\). Choose a surviving assignment on the split variables by successive extensions from the empty assignment. Pin each leaf to the chosen value of its original variable. Target completions glue to source completions. For each set \(S\) of tested target variables, take the projections of source-family rows on the nonsplit tested variables together with *all* the split variables, keeping only rows with the chosen values. Assign the tested leaves their pins. These projections are nonempty at the empty set, are restriction-closed, and can be extended when adding a wire, since the source family has the extra \(h\) places. Any fully tested target constraint is a source constraint supported on this enlarged set. In particular a uniformly bounded number of variables accounting for the crossings of an ordinary negative family would suffice. Unrestricted affine gadget substitution can instead require separate split variables in every grid cell.

For the three-row test of §18 it would be too strong to assume that every internal variable of an unrestricted affine definition has a pin retaining three of four Boolean parity rows. For example give a selector three values \(1,2,3\) and let \(r_0=000,r_1=011,r_2=101,r_3=110\). Admit precisely \((r_0,j),(r_j,j)\) for each selector value \(j\). Its projection is even parity, but each selector pin leaves only two rows. The coordinate fixed in that pair depends on the pin. With two disjoint types in a single finite alphabet these are ordinary finite tables. This particular projection *is* planar. Its role is to isolate the inference about conditional rows that a crossing-reduction proof would need to justify.

Even the **joint** bounded width of every pinned selector slice does not imply bounded width after projection. Over the field of three elements, partition the relation \(x+y+z=0\) into the following three slices, writing each row as three digits:
\[
S_0=\{021,102\},\qquad S_1=\{000,012,120,201\},\qquad S_2=\{111,210,222\}.
\]
Add a selector slot with value \(i\) on slice \(S_i\). The operation returning the repeated entry when there is one and zero otherwise preserves all three slices. To check this, triples with a repeated row return that row. There are no three distinct rows in \(S_0\). Each of the four choices of three distinct rows from \(S_1\) returns \(000\), and the three distinct rows of \(S_2\) return \(210\). Thus the pinned-slice language with all three slices has a common majority. Projecting out the selector instead gives the full Latin relation \(x+y+z=0\), which has unbounded planar width by §8. This argument permits arbitrary mixtures of the three pinned slices in one instance.

Nor does a restriction to three possible pairs of values on two intersecting wires automatically implement their crossing. In the Boolean library with \(\le\) and pins, consider the three allowed pairs \(00,01,11\). There is no four-terminal disk relation
\[
\{(x,y,x,y):x\le y\}.
\]
Indeed, draw the binary constraints as directed implication edges. In a satisfiable instance, first set the vertices forced by paths from a 1-pin or to a 0-pin. On the other vertices solutions are exactly the choices of upward-closed sets of strongly connected components in the resulting directed acyclic quotient. Two nonconstant variables forced equal in every solution must be in the same strongly connected component: the principal upward closure of one of two distinct components separates them in at least one direction. The three proposed rows keep all four terminals nonconstant, force equality in each opposing pair and sometimes distinguish the two pairs. Thus the drawing would contain two disjoint connected sets, each joining a different pair of alternating boundary terminals. A path in one set separates the two terminals of the other in the disk. This contradicts disjointness. The availability of a two-terminal predicate on the three allowed pairs therefore does not supply the required four-terminal substitution.

## 21. Reducing the domain by unary sets

Suppose a finite family of one-terminal disk relations covers triples in the following sense: for every nonempty subset of \(D\) of size at most three, one member contains that whole subset. Use the members as sorts and take all restrictions of primitive tables to products of sorts, independently at each slot. Include the local singleton pins. **Ordinary bounded width of this sorted library is equivalent to ordinary bounded width of the original.** A planar negative witness family over the sorted library also transfers to the original.

For the equivalence use the two-ternary-operation characterization of congruence meet-semidistributivity. In the finite idempotent case of §2 it says that bounded width is equivalent to ternary polymorphisms \(p,q\) satisfying idempotence and
\[
p(x,x,y)=p(x,y,x)=p(y,x,x)=q(x,y,x),\qquad q(x,x,y)=q(x,y,y).
\]
The sorted version follows by taking the disjoint union of the sorts, adding their unary type guards and using tagged relations: on every mixed-tag triple let both operations select its minimum value in a fixed order of the tagged domain. All the displayed equations either use triples wholly within one sort or use only mixed-tag triples with the same set of two values. Every preservation test for a typed relation uses just one sort in each column. Conversely the unary type guards ensure that global operations restrict to the sorts. The tagged instances and typed instances have the same bounded-width property: propagate the required tags at each variable, reject incompatible tags locally by testing complete scopes, and use the typed policy on well-typed variables. [Jovanović, Marković and McKenzie, Theorem 3.1](https://cdn-dev.vanderbilt.edu/t2-my-dev/wp-content/uploads/sites/3069/2019/02/9.pdf)

Global operations restrict to the specified subsets since each subset has a diagram definition. For the other direction, fix one covering sort for each set of one, two or three values. Evaluate \(p\) or \(q\) on a triple using the sorted operation on the sort chosen for the set of its entries. The displayed identities compare triples with exactly the same entry set. Given three rows of any primitive, choose these sorts column by column. All three rows belong to the corresponding typed restriction, so coordinatewise application gives a row of the primitive. This constructs ordinary bounded-width polymorphisms over \(D\). For the planar witness transfer, each typed test can be expanded in its disk by attaching the appropriate unary definitions, and §3 supplies the stable families. In particular, whenever the cover uses proper subsets, an ordinary-unbounded but planar-bounded counterexample would yield a sorted counterexample with smaller maximum sort size.

**Why coverage matters.** Take \(D=\mathbb F_3\times\{0,1\}\), with a ternary relation requiring the third residue to be the sum of the first two and allowing all bits. Add an AND table on the bits supported entirely on residue zero. Every diagram has independent conditions on residues and on bits. A variable incident with an AND box has residue zero. A variable incident with a singleton pin has a fixed residue and bit. The set of possible residues at any one variable is an affine image over \(\mathbb F_3\), hence empty, a singleton, or the whole field. Whenever all three residues are possible, the variable has neither an AND incidence nor a pin, so its bit is unrestricted. Thus the maximal proper unary disk sets are the three whole residue fibers. Each can actually be imposed by projecting a sum box with the other two arguments pinned. Every relation on specified fibers obtained even by an unrestricted diagram is closed under bitwise AND: keep a satisfying residue assignment and take the coordinatewise meet of two satisfying bit assignments. The family of all such restricted boundary relations therefore has bounded width. Meanwhile the original ternary table is the full inverse image of ternary group addition and gives planar unbounded width by §9. The fiber at zero with its AND table precludes a global Mal’tsev operation: applying such an operation to the three AND rows \((0,0,0),(1,0,0),(1,1,1)\) would force \((0,1,1)\). These are bit triples within that fiber. Proper subsets alone can therefore miss all the group-valued information that makes the original problem hard.

### Recognizing unary lists supplied by a bounded-width binary sublibrary

Let \(\Delta\) be a pinned library of unary and binary tables with ordinary bounded width. **Its unary relations definable by arbitrary existential conjunctions are exactly the ones with disk definitions.** This supplies an effective sufficient test for the list hypothesis of §16 even when the input also contains higher-arity or ordinary-unbounded-width tables. Choose a binary sublibrary with the linked operations, test its unrestricted unary definitions as below, and use their disks in the full library. One may also use binary tables already implemented by supplied disks. Section 7 shows why the assertion about unary definitions requires a hypothesis.

To prove it, take a binary instance \(I\) with terminal \(x\), having nonempty unary relation \(S\). For any \(a\notin S\), add a distinguished pin \(x=a\). Singleton linear arc consistency (SLAC) refutes this instance by Kozik’s bounded-width theorem. In the binary case its refutation can be unfolded into an unsatisfiable cactus mapping to the pinned instance. Here are the details. First regard a repeated-slot constraint \(R(v,v)\) as the unary predicate \(R(d,d)\). Represent each current unary domain by a rooted test mapping its root to the tested variable. Initially use all unary constraints there. It suffices that the test’s possible root values be contained in the current domain. With the current domains attached, the SLAC cycle criterion at \(v\) tests whether a walk from \(v\) back to \(v\) has a lift with the same prescribed value at both ends. Take fresh copies of the binary steps around that walk, join its endpoints, and attach fresh copies of the current rooted tests at its vertices. The root values of the resulting cycle exclude every value ruled out by that walk. Intersect with previous tests by joining at the root. A missing support across a single edge uses an edge followed by its reverse. Unary tests attach at only one vertex. Iterating the finitely many domain reductions leading to an empty domain gives an unsatisfiable test mapping to the pinned instance. Its binary multigraph was built by attaching cycles, edges, and earlier tests at single vertices, so it is a cactus. This is the path-pattern characterization of SLAC specialized to binary relations. [Kozik, §5.1 and the bounded-width theorem](https://arxiv.org/pdf/1605.00565)

All vertices of a cactus can lie on one face: at an articulation put the next incident block in its own exterior sector, with a cycle drawn as a polygon. Mark the vertices bearing copies of the distinguished pin. Use one common free variable instead of those pins, joined to every marked vertex by a spoke in that face, and contract the spokes to it. This can be done on the sphere, then a face incident with the common variable is taken as the exterior of the disk. Binary constraints have no chiral choice. An initial repeated-slot constraint can be restored as a local loop at its variable. Every solution of \(I\) at \(x=b\) pulls back to the cactus with all marked values \(b\), so the disk accepts all of \(S\). Setting its terminal to \(a\) would solve the refutation, hence is impossible. Intersect the disks over all \(a\notin S\) at their common terminal. The whole domain has the free-wire definition. An empty definable relation on a domain of size at least two can use incompatible pins. On a singleton domain, an empty definition requires an empty primitive, which itself gives a disk contradiction.

For a finite test of ordinary definability of nonempty \(S=\{s_1,\ldots,s_m\}\), enumerate the \(m\)-ary polymorphisms of \(\Delta\). Every one must send \((s_1,\ldots,s_m)\) into \(S\). This is also sufficient: in the indicator instance for these operations (as in §15 with \(m\) input rows), the possible values of \(X_{(s_1,\ldots,s_m)}\) are their evaluations and include every \(s_i\) by the projections. Thus the test supplies an unrestricted definition, to which the cactus argument applies. There are finitely many sublibraries of the unary and binary input tables to check. Each needed list may come from a different such sublibrary, since the resulting unary disks can be used independently. If together they supply all required lists, §16 decides Q28 on the **entire** input. The cactus argument concerns one free terminal; identifying occurrences of several independent terminals by exterior spokes can require a crossing.

As a finite check, on three values take every binary table preserved either by minimum in the order \(0<1<2\) or by the majority returning zero on three distinct inputs. There are 340 such tables. For each, and for each of its three candidate two-element lists, run the cycle tests on its binary-polymorphism indicator with the excluded value pinned at the designated column. All 1,020 verdicts agree with exhaustive evaluation of its idempotent binary polymorphisms.

## References

1. Marcin Kozik, Andrei Krokhin, Matt Valeriote and Ross Willard, *Characterizations of several Maltsev conditions*, Algebra Universalis 73 (2015), 205–224. [Author manuscript](https://andreikrokhin.webspace.durham.ac.uk/wp-content/uploads/sites/78/2021/04/2014MaltsevPaper.pdf), especially Theorems 2.7 and 2.8. [DOI](https://doi.org/10.1007/s00012-015-0327-2).
2. Albert Atserias and Víctor Dalmau, *Promise Constraint Satisfaction and Width*. [Author manuscript](https://www.cs.upc.edu/~atserias/papers/pcsps-and-width/pcsps-and-width.pdf), §3.1 and Theorem 1. The cited theorem in that section concerns ordinary CSPs.
3. Peter Fulla and Stanislav Živný, *On planar valued CSPs*, Journal of Computer and System Sciences 87 (2017), 104–118. [Author manuscript](https://www.cs.ox.ac.uk/standa.zivny/publications/fz17jcss-preprint.pdf), §2.1, Lemma 21, and the crisp part of the proof of Lemma 23. [HTML](https://arxiv.org/html/1602.06323v3).
4. Neil Robertson, Daniel Sanders, Paul Seymour and Robin Thomas, *The Four-Colour Theorem*, Journal of Combinatorial Theory, Series B 70 (1997), 2–44. [Author manuscript](https://thomas.math.gatech.edu/PAP/fc.pdf).
5. Andrei A. Bulatov and Stanislav Živný, *Satisfiability of Commutative vs. Non-Commutative CSPs*, ICALP 2025, article 37, Proposition 11. [Full proceedings text](https://drops.dagstuhl.de/storage/00lipics/lipics-vol334-icalp2025/html/LIPIcs.ICALP.2025.37/LIPIcs.ICALP.2025.37.html).

6. Reza Naserasr, *Mapping Planar Graphs into Projective Cubes*, Journal of Graph Theory 74 (2013), 249–259. [Publisher abstract and DOI](https://onlinelibrary.wiley.com/doi/abs/10.1002/jgt.21703).

## Appendix A. Complete executable finite checks

Save the following block as `q28_verify.py` and run `python3 q28_verify.py`. The program is a verifier for the stated finite results; it does not claim to implement the missing arbitrary-domain planar recognizer.

```python
#!/usr/bin/env python3
"""Finite checks for Q28; the general-domain planar classifier is not implemented.

This program checks the Boolean criterion against the finite WNU-pair test,
checks the parity gadget, and runs the request's exact consistency algorithm
on finite controls. It uses only Python's standard library.
"""

from itertools import combinations, product


def preserves(operation, operation_arity, rows):
    rows = tuple(rows)
    if not rows:
        return True
    relation_arity = len(rows[0])
    allowed = frozenset(rows)
    for chosen in product(rows, repeat=operation_arity):
        result = tuple(operation(tuple(row[j] for row in chosen))
                       for j in range(relation_arity))
        if result not in allowed:
            return False
    return True


def boolean_operations(relations):
    operations = (("AND", 2, lambda xs: min(xs)),
                  ("OR", 2, lambda xs: max(xs)),
                  ("majority", 3, lambda xs: int(sum(xs) >= 2)))
    return tuple(name for name, arity, operation in operations
                 if all(preserves(operation, arity, rows)
                        for rows in relations))


def wnu_pairs(domain):
    """Enumerate precisely the idempotent WNU pairs with the linking identity."""
    domain = tuple(domain)
    if not domain or len(set(domain)) != len(domain):
        raise ValueError("domain must list distinct values and be nonempty")
    keys = [(arity, xs) for arity in (3, 4)
            for xs in product(domain, repeat=arity)]
    parent = {key: key for key in keys}

    def root(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def join(left, right):
        left, right = root(left), root(right)
        if left != right:
            parent[right] = left

    for x, y in product(domain, repeat=2):
        exception_keys = []
        for arity in (3, 4):
            for i in range(arity):
                xs = (x,) * i + (y,) + (x,) * (arity - i - 1)
                exception_keys.append((arity, xs))
        for key in exception_keys[1:]:
            join(exception_keys[0], key)
    fixed = {}
    for arity in (3, 4):
        for x in domain:
            key = root((arity, (x,) * arity))
            if key in fixed and fixed[key] != x:
                return
            fixed[key] = x
    roots = tuple(dict.fromkeys(root(key) for key in keys))
    free = tuple(key for key in roots if key not in fixed)
    for values in product(domain, repeat=len(free)):
        assignment = dict(fixed)
        assignment.update(zip(free, values))
        tables = tuple({xs: assignment[root((arity, xs))]
                        for xs in product(domain, repeat=arity)}
                       for arity in (3, 4))
        yield tables


def has_wnu_pair(relations, pairs):
    for ternary, quaternary in pairs:
        if all(preserves(ternary.__getitem__, 3, rows)
               and preserves(quaternary.__getitem__, 4, rows)
               for rows in relations):
            return True
    return False


def strong_consistency(domain, variable_count, constraints, width):
    """Return the greatest stable family from the exact deletion rule in Q28.

    Each constraint is (scope, rows), with ordered integer variable indices;
    repeated indices are allowed. The result maps each sorted tested scope
    to a frozenset of assignments in that order.
    """
    domain = tuple(domain)
    if not domain or len(set(domain)) != len(domain):
        raise ValueError("invalid domain")
    if variable_count < 0 or width < 0:
        raise ValueError("negative size")
    checked = []
    for scope, rows in constraints:
        scope, rows = tuple(scope), frozenset(map(tuple, rows))
        if any(v < 0 or v >= variable_count for v in scope):
            raise ValueError("invalid variable index")
        if any(len(row) != len(scope) or any(x not in domain for x in row)
               for row in rows):
            raise ValueError("invalid table row")
        checked.append((scope, rows))
    variables = tuple(range(variable_count))
    scopes = [scope for size in range(min(width, variable_count) + 1)
              for scope in combinations(variables, size)]
    family = {}
    for scope in scopes:
        positions = {v: i for i, v in enumerate(scope)}
        relevant = [(tuple(positions[v] for v in atom_scope), rows)
                    for atom_scope, rows in checked
                    if all(v in positions for v in atom_scope)]
        family[scope] = frozenset(
            row for row in product(domain, repeat=len(scope))
            if all(tuple(row[i] for i in indices) in allowed
                   for indices, allowed in relevant))
    while True:
        projections = {}
        for scope, rows in family.items():
            for i in range(len(scope)):
                projections[(scope, i)] = frozenset(
                    row[:i] + row[i + 1:] for row in rows)
        updated = {}
        for scope in scopes:
            rows = family[scope]
            for i in range(len(scope)):
                smaller = scope[:i] + scope[i + 1:]
                rows = frozenset(row for row in rows
                                 if row[:i] + row[i + 1:] in family[smaller])
            if len(scope) < width:
                for v in variables:
                    if v not in scope:
                        larger = tuple(sorted(scope + (v,)))
                        rows = rows & projections[(larger, larger.index(v))]
            updated[scope] = rows
        if updated == family:
            return updated
        family = updated


def satisfiable(domain, variable_count, constraints):
    return any(all(tuple(row[v] for v in scope) in rows
                   for scope, rows in constraints)
               for row in product(tuple(domain), repeat=variable_count))


def parity_grid(side):
    if side < 2:
        raise ValueError("side must be at least two")
    vertices = tuple(product(range(side), repeat=2))
    edges = []
    for i, j in vertices:
        if i + 1 < side:
            edges.append(((i, j), (i + 1, j)))
        if j + 1 < side:
            edges.append(((i, j), (i, j + 1)))
    edge_index = {frozenset(edge): index for index, edge in enumerate(edges)}
    constraints = []
    for i, j in vertices:
        neighbors = ((i - 1, j), (i, j + 1), (i + 1, j), (i, j - 1))
        scope = tuple(edge_index[frozenset(((i, j), neighbor))]
                      for neighbor in neighbors
                      if 0 <= neighbor[0] < side and 0 <= neighbor[1] < side)
        charge = int((i, j) == (0, 0))
        rows = frozenset(row for row in product((0, 1), repeat=len(scope))
                         if sum(row) % 2 == charge)
        constraints.append((scope, rows))
    return len(edges), tuple(constraints)


def main():
    pairs = tuple(wnu_pairs((0, 1)))
    assert len(pairs) == 256
    yes = no = 0
    for arity in range(1, 4):
        universe = tuple(product((0, 1), repeat=arity))
        for mask in range(1, 1 << len(universe)):
            rows = frozenset(row for i, row in enumerate(universe)
                             if (mask >> i) & 1)
            direct = bool(boolean_operations((rows,)))
            algebraic = has_wnu_pair((rows,), pairs)
            assert direct == algebraic, (arity, sorted(rows))
            yes += int(direct)
            no += int(not direct)
    print(f"Boolean single-table cases: {yes} YES, {no} NO; "
          f"all {yes + no} agree with the complete WNU-pair enumeration.")

    exactly_one = lambda x, y, z: x + y + z == 1
    counts = {}
    for x, y, z in product((0, 1), repeat=3):
        counts[(x, y, z)] = sum(
            exactly_one(x, a, b) and exactly_one(y, b, c)
            and exactly_one(z, c, a)
            for a, b, c in product((0, 1), repeat=3))
    assert all(count == int(sum(row) % 2 == 1)
               for row, count in counts.items())
    print("EXACTLY-ONE triangle: all 8 boundary tuples checked; "
          "exactly the 4 odd tuples have an extension, each unique.")

    equality = frozenset(((0, 0), (1, 1)))
    inequality = frozenset(((0, 1), (1, 0)))
    path = [((i, i + 1), equality) for i in range(4)]
    path += [((0,), frozenset(((0,),))), ((4,), frozenset(((1,),)))]
    assert not satisfiable((0, 1), 5, path)
    assert not strong_consistency((0, 1), 5, path, 2)[()]
    triangle = [((0, 1), inequality), ((1, 2), inequality),
                ((2, 0), inequality)]
    assert not satisfiable((0, 1), 3, triangle)
    assert strong_consistency((0, 1), 3, triangle, 2)[()]
    assert not strong_consistency((0, 1), 3, triangle, 3)[()]
    repeated = [((0, 0), inequality)]
    assert not strong_consistency((0, 1), 1, repeated, 2)[()]
    false_nullary = [((), frozenset())]
    assert not strong_consistency((0, 1), 0, false_nullary, 2)[()]
    print("Exact consistency checks: equality path rejected at k=2; "
          "odd disequality triangle survives k=2 and is rejected at k=3; "
          "repeated-variable and nullary contradictions rejected.")

    edge_count, constraints = parity_grid(4)
    # Summing all equations proves unsatisfiability: each variable occurs twice,
    # and exactly one constraint has odd charge.
    incidences = [sum(scope.count(v) for scope, _ in constraints)
                  for v in range(edge_count)]
    assert all(count == 2 for count in incidences)
    assert sum(next(iter(rows)).count(1) % 2
               for _, rows in constraints) % 2 == 1
    family = strong_consistency((0, 1), edge_count, constraints, 4)
    assert family[()]
    print(f"4x4 parity grid: {edge_count} variables, "
          f"{len(constraints)} constraints; unsatisfiable by odd total charge, "
          f"with a nonempty stable k=4 family ({len(family)} scopes).")
    print("All finite checks passed. They do not classify arbitrary domains.")


if __name__ == "__main__":
    main()

```


## Appendix B. Complete quasigroup crossover verifier

Save this block as `quasigroup_crossover_verify.py` and run `python3 quasigroup_crossover_verify.py`.

```python
#!/usr/bin/env python3
"""Verify the chiral strip construction on every reduced Latin table up to order 5."""

from itertools import permutations, product
from math import atan2, lcm, pi


def reduced_latin_squares(order):
    """Yield every Latin square with first row/column 0,1,...,order-1."""
    symbols = tuple(range(order))
    columns = [{j} for j in symbols]
    rows = [symbols]

    def search(index):
        if index == order:
            yield tuple(rows)
            return
        tail = tuple(x for x in symbols if x != index)
        for suffix in permutations(tail):
            row = (index,) + suffix
            if all(row[j] not in columns[j] for j in symbols):
                rows.append(row)
                for j in symbols:
                    columns[j].add(row[j])
                yield from search(index + 1)
                for j in symbols:
                    columns[j].remove(row[j])
                rows.pop()

    if order == 1:
        yield (symbols,)
    else:
        yield from search(1)


def clockwise(directions):
    """Screen coordinates have y increasing downwards: angle increases clockwise."""
    angles = tuple(atan2(y, x) % (2 * pi) for x, y in directions)
    steps = tuple((angles[(i + 1) % 3] - angles[i]) % (2 * pi)
                  for i in range(3))
    return abs(sum(steps) - 2 * pi) < 1e-12


def verify_table(table):
    order = len(table)
    symbols = tuple(range(order))
    assert all(set(row) == set(symbols) for row in table)
    assert all({table[x][y] for x in symbols} == set(symbols)
               for y in symbols)
    right_divide = {(value, y): x for x, y in product(symbols, repeat=2)
                    for value in (table[x][y],)}
    exponent = lcm(*range(1, order + 1))

    # The equality wire is a positive power of the pinned translation q(x,0).
    for x in symbols:
        current = x
        for _ in range(exponent):
            current = table[current][0]
        assert current == x

    for x, y in product(symbols, repeat=2):
        # T: (x,y) -> (x,q(x,y)).
        left, right = x, table[x][y]
        # Positive copies of W implement its inverse.
        for _ in range(exponent - 1):
            left = right_divide[right, left]
        # V: q(new_right, left) = old_right.
        right = right_divide[right, left]
        assert (left, right) == (y, x), (table, x, y, left, right)


def main():
    # Slots 1,2,3 of each R gate, in clockwise order.
    assert clockwise(((-1, 0), (1, -1), (1, 1)))  # T: W, NE, SE.
    assert clockwise(((-1, 1), (-1, -1), (1, 0)))  # W: SW, NW, E.
    assert clockwise(((1, 1), (-1, 0), (1, -1)))  # V: SE, W, NE.
    expected = (1, 1, 1, 4, 56)
    total = 0
    for order, expected_count in enumerate(expected, 1):
        count = 0
        for table in reduced_latin_squares(order):
            verify_table(table)
            count += 1
        assert count == expected_count, (order, count)
        total += count
        print(f"Order {order}: all {count} generated reduced Latin tables passed.")
    print(f"All {total} tables passed; all three strip rotations are clockwise.")


if __name__ == "__main__":
    main()
```


## Appendix C. Complete pinned Clebsch verifier

Save this block as `q28_clebsch_verify.py` and run `python3 q28_clebsch_verify.py`.

```python
#!/usr/bin/env python3
"""Finite checks for the pinned Clebsch planar parity construction.

Only standard-library dependencies are used. The companion proof establishes
planarity and the unbounded consistency-width conclusion.
"""

from collections import deque
from itertools import combinations, product


D = tuple(range(16))
GENERATORS = frozenset((1, 2, 4, 8, 15))
NEIGHBORS = {x: frozenset(x ^ s for s in GENERATORS) for x in D}
PAIRS = {
    "P0": (0, 3),
    "P1": (0, 5),
    "P2": (0, 6),
    "Q": (1, 7),
}
FLIP_PATHS = {
    "P0": ((0, 3), (4, 7), (11, 8), (3, 0)),
    "P1": ((0, 5), (2, 7), (13, 8), (5, 0)),
    "Q": ((1, 7), (0, 6), (15, 9), (7, 1)),
}


def edge_table(left, right):
    return frozenset((i, j) for i in (0, 1) for j in (0, 1)
                     if right[j] in NEIGHBORS[left[i]])


def defining_pins(pair):
    left, right = pair
    assert left != right and right not in NEIGHBORS[left]
    common = tuple(sorted(NEIGHBORS[left] & NEIGHBORS[right]))
    assert len(common) == 2
    assert NEIGHBORS[common[0]] & NEIGHBORS[common[1]] == frozenset(pair)
    return common


class PinnedGraph:
    """An actual E-and-singleton-pin CSP, with no primitive list relations."""

    def __init__(self):
        self.adjacency = []
        self.pins = {}

    def variable(self):
        index = len(self.adjacency)
        self.adjacency.append(set())
        return index

    def edge(self, left, right):
        self.adjacency[left].add(right)
        self.adjacency[right].add(left)

    def pinned_leaf(self, variable, value):
        leaf = self.variable()
        self.pins[leaf] = value
        self.edge(variable, leaf)

    def pair_variable(self, pair):
        variable = self.variable()
        for value in defining_pins(pair):
            self.pinned_leaf(variable, value)
        return variable

    def flip(self, variable, name):
        path = FLIP_PATHS[name]
        previous = variable
        for pair in path[1:]:
            current = self.pair_variable(pair)
            self.edge(previous, current)
            previous = current
        return previous

    def equality_to_q(self, variable, name, q_variable):
        assert name in ("P0", "P1")
        self.edge(variable, q_variable)
        flipped_left = self.flip(variable, name)
        flipped_right = self.flip(q_variable, "Q")
        self.edge(flipped_left, flipped_right)

    def translate_from_p0(self, variable, destination):
        if destination == "P0":
            return variable
        q_variable = self.pair_variable(PAIRS["Q"])
        self.equality_to_q(variable, "P0", q_variable)
        result = self.pair_variable(PAIRS[destination])
        if destination == "P1":
            self.equality_to_q(result, "P1", q_variable)
        elif destination == "P2":
            self.edge(result, q_variable)
        else:
            raise ValueError("unsupported destination")
        return result

    def satisfiable(self, assignment):
        domains = [set(D) for _ in self.adjacency]
        for variable, value in self.pins.items():
            domains[variable] = {value}
        for variable, value in assignment.items():
            domains[variable].intersection_update((value,))

        def propagate(current):
            arcs = deque((left, right)
                         for left, neighbors in enumerate(self.adjacency)
                         for right in neighbors)
            while arcs:
                left, right = arcs.popleft()
                permitted = {value for value in current[left]
                             if NEIGHBORS[value] & current[right]}
                if not permitted:
                    return False
                if permitted != current[left]:
                    current[left] = permitted
                    arcs.extend((other, left) for other in self.adjacency[left]
                                if other != right)
            return all(current)

        def search(current):
            if not propagate(current):
                return False
            choices = [(len(domain), variable)
                       for variable, domain in enumerate(current)
                       if len(domain) > 1]
            if not choices:
                return True
            _, variable = min(choices)
            for value in sorted(current[variable]):
                extension = [set(domain) for domain in current]
                extension[variable] = {value}
                if search(extension):
                    return True
            return False

        return search(domains)

    def boundary_table(self, variables, pairs):
        return frozenset(bits for bits in product((0, 1), repeat=len(variables))
                         if self.satisfiable({variable: pair[bit]
                                              for variable, pair, bit
                                              in zip(variables, pairs, bits)}))


def nand_graph():
    graph = PinnedGraph()
    boundary = tuple(graph.pair_variable(PAIRS["P0"]) for _ in range(3))
    translated = tuple(graph.translate_from_p0(variable, name)
                       for variable, name in zip(boundary, ("P0", "P1", "P2")))
    center = graph.variable()
    graph.pinned_leaf(center, 0)
    for variable in translated:
        graph.edge(center, variable)
    return graph, boundary


def main():
    pair_count = 0
    for left, right in combinations(D, 2):
        if right not in NEIGHBORS[left]:
            defining_pins((left, right))
            pair_count += 1
    assert pair_count == 80
    print("All 80 nonadjacent pairs have exact two-pinned-leaf definitions.")

    equality = frozenset(((0, 0), (1, 1)))
    negation = frozenset(((0, 1), (1, 0)))
    for name, path in FLIP_PATHS.items():
        assert path[0] == PAIRS[name]
        assert path[-1] == tuple(reversed(path[0]))
        for pair in path:
            defining_pins(pair)
        for left, right in zip(path, path[1:]):
            assert edge_table(left, right) == equality
        graph = PinnedGraph()
        left = graph.pair_variable(PAIRS[name])
        right = graph.flip(left, name)
        assert graph.boundary_table((left, right), (PAIRS[name], PAIRS[name])) == negation
    print("All three primitive pinned negation paths have the exact Boolean table.")

    implication = frozenset(((0, 0), (1, 0), (1, 1)))
    for name in ("P0", "P1"):
        assert edge_table(PAIRS[name], PAIRS["Q"]) == implication
        graph = PinnedGraph()
        left = graph.pair_variable(PAIRS[name])
        right = graph.pair_variable(PAIRS["Q"])
        graph.equality_to_q(left, name, right)
        assert graph.boundary_table((left, right), (PAIRS[name], PAIRS["Q"])) == equality
    assert edge_table(PAIRS["P2"], PAIRS["Q"]) == equality
    print("All required Boolean equality translations have the exact table.")

    expected_nand = frozenset(bits for bits in product((0, 1), repeat=3)
                             if bits != (1, 1, 1))
    mixed_nand = frozenset(bits for bits in product((0, 1), repeat=3)
                          if any(all(PAIRS[name][bit] in NEIGHBORS[center]
                                     for name, bit in zip(("P0", "P1", "P2"), bits))
                                 for center in GENERATORS))
    assert mixed_nand == expected_nand
    graph, boundary = nand_graph()
    actual_nand = graph.boundary_table(boundary, (PAIRS["P0"],) * 3)
    assert actual_nand == expected_nand
    print("Fully expanded pinned NAND3 graph:", len(graph.adjacency), "variables,",
          sum(map(len, graph.adjacency)) // 2, "edges,", len(graph.pins), "pins;")
    print("all 8 boundary tuples checked, exactly 7 accepted.")

    def exactly_one(x, y, z):
        return x + y + z == 1

    odd_parity = frozenset(bits for bits in product((0, 1), repeat=3)
                          if sum(bits) % 2 == 1)
    triangle = frozenset((x, y, z) for x, y, z in product((0, 1), repeat=3)
                        if any(exactly_one(x, a, b) and exactly_one(y, b, c)
                               and exactly_one(z, c, a)
                               for a, b, c in product((0, 1), repeat=3)))
    assert triangle == odd_parity
    print("Exactly-one triangle has exactly the 4 odd-parity boundary tuples.")
    print("All finite Clebsch checks passed.")


if __name__ == "__main__":
    main()
```


## Appendix D. Complete nilpotent-automaton verifier

Save this block as `nilpotent_ca_verify.py` and run `python3 nilpotent_ca_verify.py`.

```python
#!/usr/bin/env python3
"""Finite checks for the nilpotent-CA planar-parity counterexample."""

from itertools import product


DOMAIN = (None,) + tuple(product(range(3), (0, 1)))


def update(left, right):
    if left is None or right is None:
        return None
    phase_left, bit_left = left
    phase_right, bit_right = right
    if phase_left == phase_right and phase_left < 2:
        return phase_left + 1, bit_left ^ bit_right
    return None


def main():
    for window in product(DOMAIN, repeat=4):
        row = window
        for _ in range(3):
            row = tuple(update(row[j], row[j + 1])
                        for j in range(len(row) - 1))
        assert row == (None,)
    print("Verified f^3 is everywhere bottom on all",
          len(DOMAIN) ** 4, "length-four windows.")

    for charge in (0, 1):
        accepted = {
            (a, b, c)
            for a, b, c in product(DOMAIN, repeat=3)
            if update(update(a, b), update(c, (0, 0))) == (2, charge)
        }
        expected = {
            ((0, a), (0, b), (0, c))
            for a, b, c in product((0, 1), repeat=3)
            if a ^ b ^ c == charge
        }
        assert accepted == expected
        print("Pinned depth-two gadget, charge", charge, ":", sorted(accepted))


if __name__ == "__main__":
    main()
```


## Appendix E. Complete reflexive-cycle and octahedron verifier

Save this block as `reflexive_c4_octahedron_verify.py` and run `python3 reflexive_c4_octahedron_verify.py`.

```python
#!/usr/bin/env python3
"""Finite checks for the explicit C4/octahedral planar-parity constructions."""

from itertools import combinations, product


Q = tuple(range(4))
D = tuple(range(6))
S, T = 4, 5
A = (0, 1)
PAIRS = ((1, 2), (1, 3), (1, 0))


def edge(a, b):
    return (a - b) % 4 != 2


FACES = tuple(
    frozenset((pole, i, (i + 1) % 4))
    for pole in (S, T)
    for i in Q
)


def face(a, b, c):
    support = frozenset((a, b, c))
    return any(support <= triangle for triangle in FACES)


def subsets(values):
    return tuple(
        frozenset(chosen)
        for size in range(len(values) + 1)
        for chosen in combinations(values, size)
    )


def four_cycle_list(value, allowed):
    return all(edge(value, (q + 2) % 4) for q in Q if q not in allowed)


def octahedral_list(value, allowed):
    return (
        face(value, S, S)
        and face(value, T, T)
        and all(
            face(value, (q + 2) % 4, (q + 2) % 4)
            for q in Q
            if q not in allowed
        )
    )


def path_table(ordered_domains):
    rows = set()
    for values in product(*ordered_domains):
        if all(edge(a, b) for a, b in zip(values, values[1:])):
            rows.add(
                (
                    ordered_domains[0].index(values[0]),
                    ordered_domains[-1].index(values[-1]),
                )
            )
    return frozenset(rows)


class Diagram:
    def __init__(self):
        self.domains = []
        self.edges = []

    def variable(self, domain):
        result = len(self.domains)
        self.domains.append(tuple(domain))
        return result

    def connect(self, left, right):
        self.edges.append((left, right))

    def path(self, left, domains, right):
        previous = left
        for domain in domains:
            current = self.variable(domain)
            self.connect(previous, current)
            previous = current
        self.connect(previous, right)

    def negate(self, left, right):
        r = self.variable((2, 3))
        self.connect(left, r)
        self.path(r, ((1, 2),), right)
        self.path(r, ((0, 3),), right)

    def translate(self, index, left, right):
        if index == 0:
            self.connect(left, right)
            self.path(left, ((0, 3), (2, 3)), right)
        elif index == 1:
            self.path(left, ((0, 3), (2, 3)), right)
            self.path(left, ((1, 2),), right)
        elif index == 2:
            self.negate(left, right)
        else:
            raise ValueError("translation index must be 0, 1, or 2")

    def boundary_counts(self, boundary, binary=edge):
        counts = {bits: 0 for bits in product((0, 1), repeat=len(boundary))}
        for values in product(*self.domains):
            if all(binary(values[left], values[right]) for left, right in self.edges):
                bits = tuple(
                    self.domains[index].index(values[index]) for index in boundary
                )
                counts[bits] += 1
        return counts


def main():
    for allowed in subsets(Q):
        assert {q for q in Q if four_cycle_list(q, allowed)} == allowed
        assert {d for d in D if octahedral_list(d, allowed)} == allowed
    assert all(face(a, b, b) == edge(a, b) for a, b in product(Q, repeat=2))
    assert {d for d in D if face(d, S, S) and face(d, T, T)} == set(Q)
    assert len(FACES) == 8
    assert len({pair for f in FACES for pair in combinations(sorted(f), 2)}) == 12
    print("All 16 unary lists and all 16 edge substitutions checked on the octahedron.")

    eq = frozenset(((0, 0), (1, 1)))
    neq = frozenset(((0, 1), (1, 0)))
    le = eq | frozenset(((0, 1),))
    ge = eq | frozenset(((1, 0),))
    assert path_table((A, (2, 3))) == neq
    assert path_table(((2, 3), (1, 2), A)) == le
    assert path_table(((2, 3), (0, 3), A)) == ge
    assert path_table((A, PAIRS[0])) == ge
    assert path_table((A, (0, 3), (2, 3), PAIRS[0])) == le
    assert path_table((A, (0, 3), (2, 3), PAIRS[1])) == le
    assert path_table((A, (1, 2), PAIRS[1])) == ge

    negation = Diagram()
    x, y = negation.variable(A), negation.variable(A)
    negation.negate(x, y)
    counts = negation.boundary_counts((x, y))
    assert {bits for bits, count in counts.items() if count} == neq

    for index, pair in enumerate(PAIRS):
        translator = Diagram()
        x, y = translator.variable(A), translator.variable(pair)
        translator.translate(index, x, y)
        counts = translator.boundary_counts((x, y))
        assert {bits for bits, count in counts.items() if count} == eq
    print("Negation and all three Boolean translators checked exhaustively.")

    nand = Diagram()
    boundary = tuple(nand.variable(A) for _ in range(3))
    translated = tuple(nand.variable(pair) for pair in PAIRS)
    center = nand.variable((0, 1, 2))
    for index, (x, y) in enumerate(zip(boundary, translated)):
        nand.translate(index, x, y)
        nand.connect(y, center)
    counts = nand.boundary_counts(boundary)
    expected = set(product((0, 1), repeat=3)) - {(1, 1, 1)}
    assert {bits for bits, count in counts.items() if count} == expected
    face_counts = nand.boundary_counts(boundary, lambda a, b: face(a, b, b))
    assert counts == face_counts
    for domain in nand.domains:
        assert {d for d in D if octahedral_list(d, domain)} == set(domain)
    assignment_count = 1
    for domain in nand.domains:
        assignment_count *= len(domain)
    print(
        f"Full common-domain NAND: {len(nand.domains)} variables, "
        f"{len(nand.edges)} edges, {assignment_count} assignments checked."
    )
    print("All primitive octahedral expansions agree with the NAND boundary relation.")

    for row in product((0, 1), repeat=3):
        exactly_one = (any(row) and all(not (a and b) for a, b in combinations(row, 2)))
        assert exactly_one == (sum(row) == 1)
        extension_count = sum(
            (row[0] + a + b == 1)
            and (row[1] + b + c == 1)
            and (row[2] + c + a == 1)
            for a, b, c in product((0, 1), repeat=3)
        )
        assert extension_count == int(sum(row) % 2 == 1)
    print("Exactly-one and its triangle parity definition checked on all eight rows.")
    print("All finite checks passed; the notes provide the arbitrary-width proof.")


if __name__ == "__main__":
    main()
```
