# Q33 · Discovering exact compact closed wiring languages

## Result

**The recognition problem in Q33-request-01 is decidable.** The supplied equality program is sufficient. Cups and caps need not be designated, target boxes may have empty input or output words, and vertex-free circles must retain their multiplicities.

More precisely, there is an algorithm which, on every promised input, terminates and returns either:

- **Yes:** a finite typed target signature, a target diagram for each source generator, and source terms for every target box, cup, and cap. The resulting substitutions are mutually inverse strict symmetric monoidal functors fixing every sort and every ordered word of sorts.
- **No:** exhaustion of a finite list of forward substitutions, each rejected by terminating tests. The proof below establishes that this list includes every possible isomorphism, up to renaming target box labels.

This is a constructive recognition theorem proved below. The coherence references at the end supply background for the prescribed diagram language; they are not being cited as previously published proofs of this recognition theorem.

## 1. Exact input and graph conventions

Write the source presentation as

\[
\mathcal C=\langle S;G\mid L_i=R_i\ (1\leq i\leq r)\rangle_{\mathrm{ssm}},
\]

where each source generator has type \(g:u_g\to v_g\), with \(u_g,v_g\) ordered words in the finite sort set \(S\). The suffix indicates presentation as a strict symmetric monoidal category. An algorithm deciding equality of every pair of parallel source terms is supplied and promised correct and terminating.

The involution \(s\mapsto s^*\) on \(S\) is part of the input. Put

\[
\mathcal O=S/(s\sim s^*),\qquad
m=|G|,\qquad
M=\max\bigl(\{0\}\cup\{|u_g|+|v_g|:g\in G\}\bigr).
\]

For a finite target signature \(B\), let \(\mathsf W(S,B)\) denote the exact free compact wiring category in the request.

### 1.1 Finite data for a diagram

A diagram \(D:u\to v\) is specified by:

1. A finite set of vertices labeled by elements of \(B\). A vertex labeled \(b:x\to y\) has an ordered list of input slots indexed by \(x\) and an ordered list of output slots indexed by \(y\).
2. The ordered external input positions indexed by \(u\) and output positions indexed by \(v\).
3. A perfect matching on the disjoint union of all vertex slots and external boundary positions.
4. A vector \(\lambda(D)\in\mathbb N^{\mathcal O}\) counting vertex-free circles by duality orbit.

The matching is typed as follows. Give an external input of sort \(s\) the endpoint label \(s^*\), an external output of sort \(s\) the label \(s\), a vertex input slot of sort \(s\) the label \(s\), and a vertex output slot of sort \(s\) the label \(s^*\). Matched endpoints must have dual labels.

Consequently, a strand between an external input and output preserves its wire sort. A strand joining two inputs, or two outputs, joins dual sorts. These conventions also apply when \(s=s^*\).

An isomorphism of diagrams fixes all external positions, preserves vertex labels, and preserves each vertex's individual input and output slot indices. It must also preserve \(\lambda\). Thus the order of box slots is never quotiented out. A vertex of arity zero is retained as a labeled scalar vertex. An edge joining two slots of a vertex is retained in the matching; it is not counted as a vertex-free circle.

Composition joins corresponding output and input positions and follows the resulting paths. A path between retained endpoints gives a matching edge; a closed path with no retained endpoint gives one new vertex-free circle of its orbit. Tensor is disjoint union with concatenated boundary words. This is the matching-and-circle description prescribed by the question. The vertex-free part is the colored Brauer construction described in [2, Definitions 3.16–3.22 and Remark 3.23].

These data give terminating algorithms for composition, tensor, and equality. For equality, first compare the circle vectors. Then enumerate the finitely many label-preserving vertex bijections fixing external positions, and check the matched partner of every vertex slot and every external position.

### 1.2 Three facts used below

**Persistence.** Tensor and composition never delete a labeled vertex or a vertex-free circle already present in an operand. Joining external boundaries can add vertex-free circles, but cannot remove them. An edge whose two ends are vertex slots is also unchanged when external boundaries are joined.

**Finite matching enumeration.** For fixed external words, fixed target signature, and fixed number of vertices of each label, there are finitely many diagrams having no vertex-free circles. Enumerate distinct indexed copies of the prescribed vertices and all type-compatible perfect matchings on their slots and external positions. Duplicate isomorphism classes cause no difficulty.

**Effective expression by compact operations.** Every such graph has a term in its vertex labels, cups, caps, identities, and symmetries. One construction first bends each vertex's inputs into outputs, tensors these vertex states, and uses caps to realize pairs of vertex slots that are matched to each other. Every slot matched to an external position supplies that position. Cups supply edges between two external positions. Permute the boundary into the prescribed order and bend the required external inputs back. Tensor the required vertex-free circles. This procedure uses each specified vertex exactly once. In particular, it works for a single formal vertex designated as a substitution hole.

The two snake identities and the stated swap conventions justify bending and unbending. The proof below uses the graph language stipulated in the request directly; it does not infer recognition merely from an equality theorem. See also the qualification about the scope of the classical references in Section 8.

Explicitly, if \(u=s_1\cdots s_n\), use \(u^*=s_n^*\cdots s_1^*\). Tensor sort cups and permute their ends to obtain \(\eta_u:I\to u^*u\); construct \(\varepsilon_u:uu^*\to I\) dually. The name of \(b:u\to v\) is \((1_{u^*}\otimes b)\circ\eta_u\). A state \(z:I\to u^*v\) is unbent to \((\varepsilon_u\otimes1_v)\circ(1_u\otimes z):u\to v\). One vertex-free circle of the orbit of \(s\) is \(\varepsilon_s\circ\sigma_{s^*,s}\circ\eta_s\).

## 2. A finite-dimensional invariant of the source presentation

For a source term \(t\), let \(\nu(t)\in\mathbb N^G\) count its uses of each source generator. Identities and symmetries contribute zero. Tensor and serial composition add count vectors.

For every defining equation set

\[
a_i=\nu(L_i)-\nu(R_i)\in\mathbb Z^G,
\]

and compute the rational vector space

\[
V=\mathbb Q^G/\operatorname{span}_{\mathbb Q}\{a_1,\ldots,a_r\}.
\tag{1}
\]

Write \([g]\in V\) for the class of the coordinate vector indexed by \(g\).

**Lemma 2.1.** If two source terms are equal in \(\mathcal C\), their count vectors have the same class in \(V\).

**Proof.** The strict symmetric monoidal axioms preserve counts. Replacing one side of a defining equation by the other changes the count vector by \(a_i\) or \(-a_i\). Replacement within a tensor or composition context leaves this difference unchanged. Every finite derivation therefore preserves the quotient class. ∎

A numerical assignment \(g\mapsto w_g\in\mathbb Q\) annihilates all \(a_i\) exactly when it gives a linear functional on \(V\). This observation will be applied to box counts and to differences between two possible circle assignments.

**Caution.** \(\dim V\) is not being identified with the number of target boxes. Signed additive invariants can assign opposite nonzero values to cups and caps. The argument uses particular box-count functionals and a basis of \(V\), without making that identification.

## 3. A finite list covering all possible forward isomorphisms

Assume temporarily that there is an isomorphism

\[
F:\mathcal C\longrightarrow\mathsf W(S,B),
\qquad H=F^{-1}.
\tag{2}
\]

The following bounds and basis lemma hold for every such isomorphism.

### 3.1 Bounds on target signatures

**Lemma 3.1.** The target has at most \(m\) box labels, and every box has at most \(M\) slots in total.

**Proof.** For each target box \(b\), choose a source term for \(H(b)\). The diagram \(F(H(b))=b\) has exactly one vertex. By persistence, exactly one source generator application in this term contributes that vertex. If its label is \(g_b\), then \(F(g_b)\) has exactly one vertex, labeled \(b\).

The same source label cannot contribute the unique vertex for two different target labels, since its image is fixed. Thus \(b\mapsto g_b\) is injective and \(|B|\leq m\).

In \(F(g_b)\), no two slots of the vertex labeled \(b\) can be matched to each other: such an edge would persist in \(F(H(b))\), whereas a bare box has every slot matched to its corresponding external position. There are no other vertices in \(F(g_b)\). Hence every slot of \(b\) is matched to a different external position of \(F(g_b)\), giving

\[
|\operatorname{dom}b|+|\operatorname{cod}b|
\leq |u_{g_b}|+|v_{g_b}|\leq M.
\]

The argument includes nullary boxes. ∎

Since \(S\) is finite, there are finitely many signatures with labels \(1,\ldots,k\), \(0\leq k\leq m\), and with each box's total arity at most \(M\). These are the signatures the algorithm enumerates.

### 3.2 A basis whose images are small

Call the bare target boxes, the cups, and the caps its primitive arrows. Each has at most one labeled vertex and no vertex-free circle.

**Lemma 3.2.** There is a subset \(J\subseteq G\) such that \(\{[j]:j\in J\}\) is a basis of \(V\), and every \(F(j)\) has at most one labeled vertex and no vertex-free circle.

**Proof.** Choose source terms for the inverse images of all target primitive arrows. Let \(U\subseteq G\) be the set of source labels used in these terms. If \(g\in U\), persistence in the image of the relevant term shows that \(F(g)\) has at most one vertex and no vertex-free circle.

For an arbitrary source generator \(g\), express the target diagram \(F(g)\) using target primitives and structural symmetries. Substitute the chosen source terms. This produces a source term using only labels in \(U\), and its denotation is \(H(F(g))=g\). Lemma 2.1 implies that \([g]\) belongs to the span of \(\{[u]:u\in U\}\). Thus those classes span \(V\); choose a basis from them. ∎

The algorithm enumerates all subsets \(J\subseteq G\) whose classes form a basis of (1). This is a finite Gaussian-elimination calculation, including the empty basis when \(V=0\).

### 3.3 Recovering all vertex counts from a chosen basis

Fix an enumerated target signature \(B\) and a basis subset \(J\). For each \(j\in J\), enumerate every diagram of type \(u_j\to v_j\) with at most one labeled vertex and no vertex-free circle. There are finitely many, by Section 1.2.

For a chosen set of these diagrams, let \(n_b(j)\in\{0,1\}\) be the number of vertices labeled \(b\) in the chosen image of \(j\). Compute the unique coordinates

\[
[g]=\sum_{j\in J}\alpha_{gj}[j]
\quad\text{in }V
\tag{3}
\]

and define

\[
n_b(g)=\sum_{j\in J}\alpha_{gj}n_b(j).
\tag{4}
\]

If any value in (4) is negative or nonintegral, discard this choice.

Why is (4) mandatory for an isomorphism? The number of vertices labeled \(b\) is additive under both target operations. Any forward functor respecting the source equations therefore gives a linear functional on \(V\). Its values on a basis determine its values everywhere.

For every source generator not in \(J\), now enumerate all typed matching diagrams with exactly \(n_b(g)\) vertices of each label and no vertex-free circles. Keep the already chosen diagrams for \(j\in J\). Write the resulting diagrams as \(D_g\).

This enumeration is finite. Cycles passing through vertices, edges joining slots of the same vertex, disconnected diagrams, and nullary scalar vertices are all included. Only vertex-free circles remain unspecified.

### 3.4 Recovering the circle counts by linear algebra

Introduce unknowns

\[
c_{g,O}\in\mathbb N\qquad(g\in G,\ O\in\mathcal O)
\]

and propose

\[
F(g)=D_g\otimes\prod_{O\in\mathcal O}\bigcirc_O^{\,c_{g,O}}.
\tag{5}
\]

For \(j\in J\), impose \(c_{j,O}=0\), as required by the basis-image enumeration.

Evaluate each relation using only the \(D_g\). Let \(D(L_i)\) and \(D(R_i)\) be those computed diagrams. Delete their vertex-free circles and compare the remaining labeled matchings. If they are not isomorphic, reject: adding vertex-free circles cannot repair the discrepancy.

Otherwise, equality of their circle counts after (5) is exactly

\[
\sum_{g\in G}(a_i)_g\,c_{g,O}
=\lambda_O(D(R_i))-\lambda_O(D(L_i))
\qquad(i,O).
\tag{6}
\]

The right sides are computed integers. They include every circle created when the fixed matchings are joined. Each added circle in (5) contributes once for each use of its generator and persists thereafter, which proves (6).

**Lemma 3.3.** For each orbit \(O\), equations (6) together with \(c_{j,O}=0\) for \(j\in J\) have at most one rational solution.

**Proof.** If \(c,c'\) are two solutions, their difference \(z_g=c_{g,O}-c'_{g,O}\) satisfies

\[
\sum_g(a_i)_g z_g=0\quad\text{for every }i,
\qquad z_j=0\quad\text{for every }j\in J.
\]

The first equations say that \([g]\mapsto z_g\) defines a linear functional on \(V\). The second say that this functional vanishes on a basis. It therefore vanishes everywhere, so \(c=c'\). ∎

Solve these systems over \(\mathbb Q\). Discard an inconsistent system or a solution with a negative or nonintegral entry. Otherwise (5) is a concrete forward substitution respecting every source relation, so it induces a strict symmetric monoidal functor \(F\).

**Proposition 3.4.** The preceding procedure produces finitely many forward functors, and every isomorphism of the required kind appears in the list, up to renaming target box labels.

**Proof.** Every enumeration is finite, and each circle system has at most one solution. For an actual isomorphism, Lemma 3.1 includes its signature, Lemma 3.2 includes an appropriate basis and its images, (4) gives its actual vertex counts, and the matching enumeration includes its diagrams with vertex-free circles removed. Its actual circle counts solve (6), so Lemma 3.3 recovers them exactly. ∎

## 4. Deciding whether a fixed candidate supplies the missing bends

Fix one candidate \(F\) from Proposition 3.4. The next tests use only its explicit target diagrams. They do not assume that \(F\) is faithful, and they do not assume any source generator is a cup or cap.

### 4.1 Serializing a source term

Every source term can be written as a sequence of single source-generator applications, tensored with identities, with typed permutations between applications. For a tensor of two terms, execute the first term while carrying the second's input word by identities, then execute the second while carrying the first's output word. Induction on tensor and composition proves the assertion. Symmetries allow any selected distinct current wire ends to be placed in the input-slot order of the next generator.

Starting from \(I\), a prefix whose target diagram has no vertices and no vertex-free circles is a matching of its current output positions into pairs. For one fixed duality orbit, its isomorphism class up to typed output permutation is determined by the number \(c\) of pairs. In a two-sort orbit, each pair has one endpoint of each sort.

### 4.2 Which generators can participate in a cup preimage?

Fix \(O\in\mathcal O\). Retain only source generators whose images satisfy all three conditions:

1. No labeled vertices.
2. No vertex-free circles.
3. Every external input and output sort belongs to \(O\).

Every source term mapping to a bare cup on \(O\) uses only these generators. The first two conditions follow from persistence. For the third, an edge of another orbit in the full substituted diagram cannot end at either final boundary position. With no labeled vertices, following that edge must therefore give a vertex-free circle of the other orbit, contradicting the desired cup.

For a retained generator \(g\), let:

- \(p_g\) be the number of edges pairing two external inputs;
- \(q_g\) be the number of edges pairing two external outputs;
- \(t_g\) be the number of input-to-output edges.

For \(O=\{s,s^*\}\) with \(s\ne s^*\), also let \(t_{g,s}\) and \(t_{g,s^*}\) count input-to-output edges by input sort.

Define the threshold

\[
A_g=
\begin{cases}
p_g+\max\bigl(\lceil t_g/2\rceil,\mathbf1_{p_g>0}\bigr),
&O=\{s\},\\[2mm]
p_g+\max\bigl(t_{g,s},t_{g,s^*},\mathbf1_{p_g>0}\bigr),
&O=\{s,s^*\},\ s\ne s^*.
\end{cases}
\tag{7}
\]

**Lemma 4.1.** From a vertex-free, circle-free prefix with \(c\) pairs on \(O\), one can apply \(g\), with suitable input selection and permutations, without producing a circle exactly when \(c\geq A_g\). The next prefix then has

\[
c'=c-p_g+q_g.
\tag{8}
\]

**Proof of necessity.** Regard the \(c\) current pairs as vertices of an auxiliary multigraph. Each of the \(p_g\) input-input edges joins two selected ends and becomes one edge of this multigraph. Every auxiliary vertex has degree at most two. An auxiliary cycle produces a vertex-free wire circle, so a successful selection makes this multigraph a forest.

If \(p_g>0\), a forest with \(p_g\) edges needs at least \(p_g+1\) vertices, hence \(c\geq p_g+1\). After these joins, there are \(c-p_g\) paths. Their unused ends number \(2(c-p_g)\) in the self-dual case, and \(c-p_g\) of each sort in the two-sort case. These must supply the through-input slots. This gives the remaining inequalities in (7).

**Proof of sufficiency.** If \(p_g>0\), select \(p_g+1\) current pairs and join them into a single path using the \(p_g\) input-input edges. In a two-sort orbit, write these selected pairs as \((x_i:s,y_i:s^*)\), \(0\leq i\leq p_g\), and use the joins

\[
(y_0,x_1),(y_1,x_2),\ldots,(y_{p_g-1},x_{p_g}).
\]

Assign the two ends of each join to its cap's input positions according to sort. For a self-dual orbit, use the same construction without the distinction between endpoint sorts. If \(p_g=0\), no joins are needed.

There remain \(c-p_g\) paths. The inequalities in (7) allow the through-input slots to be assigned distinct remaining ends of their required sorts. Unselected ends continue by identities. Through edges extend paths and the \(q_g\) output-output edges introduce \(q_g\) new paths. This proves (8) without creating a circle. ∎

Thus cup membership is exactly reachability from \(0\) to \(1\) under the finitely many guarded counter rules

\[
c\geq A_g\quad\Longrightarrow\quad c\longmapsto c-p_g+q_g.
\tag{9}
\]

### 4.3 A self-contained terminating reachability algorithm

Here is an explicit finite procedure for (9); no unbounded trial of source terms is required.

Write a rule as

\[
c\geq a\quad\Longrightarrow\quad c\longmapsto c-a+b,
\qquad a=A_g,\quad b=A_g-p_g+q_g\geq0.
\]

Construct a finite directed graph with a main state \(u\). For each rule, give it its own path from \(u\) back to \(u\), consisting of \(a\) decrement edges followed by \(b\) increment edges. All internal states of this path are private to that rule. A zero-length rule can be omitted. Add a new terminal state \(f\), with one decrement edge \(u\to f\) and no outgoing edge.

Label increment edges \(+\) and decrement edges \(-\). A path from \(u\) to \(f\) whose label word has nonnegative prefix sums and total sum zero is equivalent to a run of (9) from counter value zero to one: the final decrement forces the preceding counter value to be exactly one. The rule paths enforce their guards by doing all required decrements before the increments.

Compute a relation \(E\) on pairs of graph states by finite saturation:

1. Put \((x,x)\) in \(E\) for every state \(x\).
2. If \((x,y),(y,z)\in E\), put \((x,z)\in E\).
3. If \(x\xrightarrow{+}y\), \((y,z)\in E\), and \(z\xrightarrow{-}w\), put \((x,w)\in E\).

Stop when no pair is added. There are at most the square of the number of states many pairs, so saturation terminates.

**Lemma 4.2.** \((x,y)\in E\) exactly when there is a path from \(x\) to \(y\) with nonnegative prefix sums and total sum zero.

**Proof.** Every saturation rule preserves this property. Conversely, every nonempty such word decomposes as \(+\,v\,-\,w\), where \(v,w\) have the same property: choose the first return to height zero. Induction on path length and Rules 2–3 establish the converse. ∎

Accept cup membership exactly when \((u,f)\in E\). Record the derivation that first inserts each state pair. A successful derivation reconstructs a finite path, hence a finite sequence of generator applications.

To recover an actual source term, implement the endpoint choices in the sufficiency proof of Lemma 4.1. If the current term is \(T:I\to W\), choose a typed permutation

\[
\pi:W\longrightarrow u_g\otimes R
\]

placing the selected ends in the required input order, and replace \(T\) by

\[
(g\otimes1_R)\circ\pi\circ T.
\tag{10}
\]

Track the finite matching after each step. At counter value one, a final permutation puts the two ends in the order \(s^*s\), yielding a source term whose target image is precisely \(\eta_s\).

### 4.4 Caps and the specified duality convention

To decide cap membership on an orbit, use the retained generators from Section 4.2. Replace each by a formal symbol \(g^{\mathrm{op}}:v_g\to u_g\), retaining the order within each word, and reflect its vertex-free matching diagram. Apply the cup procedure to this formally opposite signature. For the desired cap \(\varepsilon_s:ss^*\to I\), finish the opposite cup construction with output order \(ss^*\): equivalently, use the final ordering for the representative \(s^*\) in Section 4.3.

Reverse the resulting term back: reverse the order of serial composition, invert each permutation, retain tensor order, and replace each formal reversed generator by the corresponding original source generator. This produces a source term of type \(ss^*\to I\) whose image is \(\varepsilon_s\).

Perform these tests for one representative of every duality orbit. For a two-sort orbit, define the source terms for the dual sort by the stipulated swaps:

\[
\eta_{s^*}=\sigma_{s^*,s}\circ\eta_s,
\qquad
\varepsilon_{s^*}=\varepsilon_s\circ\sigma_{s^*,s}.
\tag{11}
\]

These equations describe the chosen source terms at this stage; their required source axioms are checked in Section 6. At a self-dual sort, symmetry of the recovered bends must also be checked there.

If any required cup or cap fails its membership test, reject the candidate \(F\).

## 5. Deciding and constructing the inverse images of boxes

Suppose the preceding tests have supplied source preimages of all cups and caps.

Fix a target box \(b:x_b\to y_b\). For each source generator \(g:u_g\to v_g\) whose image has exactly one vertex, labeled \(b\), and no vertex-free circles, introduce a formal vertex \(h:u_g\to v_g\).

Enumerate all diagrams

\[
K[h]:x_b\longrightarrow y_b
\]

having exactly that one formal vertex, no other vertices, and no vertex-free circles. This is a finite enumeration of typed perfect matchings on the external positions and the ordered slots of \(h\).

For each such diagram, substitute the known diagram \(F(g)\) for \(h\) and decide whether

\[
K[F(g)]=b.
\tag{12}
\]

If so, express \(K[h]\) as a term using \(h\), cups, caps, and symmetries by Section 1.2. Substitute the source generator \(g\) for \(h\) and the recovered source terms for the bends. This gives the required source preimage of \(b\).

**Lemma 5.1.** This finite test succeeds exactly when \(b\) has a source preimage under \(F\).

**Proof.** A successful substitution is a preimage by (12).

Conversely, suppose a source term \(t\) satisfies \(F(t)=b\). Persistence gives exactly one source-generator application contributing the unique vertex; call its label \(g\). Every other application has a vertex-free image, and no application has a vertex-free circle. Replace the distinguished application by the formal vertex \(h\), and replace the other applications by their explicit pure compact matching diagrams. The result is a compact diagram \(K[h]\) with exactly one formal vertex and the required external boundary.

It has no vertex-free circle: any such circle would persist in \(K[F(g)]=b\). Thus it is one of the finitely enumerated matchings. ∎

An edge of \(F(g)\) between slots of its unique vertex, or extra boundary strands, cannot be silently discarded. Equation (12) is tested on the full substituted diagram, including every circle created by the joins. This is why the test works for scalar boxes and for boxes with unused-looking extra wires in a proposed source name.

Reject \(F\) if any target box fails the test.

## 6. Certifying the two inverse substitutions

Let the constructed source terms be

\[
H(b),\qquad H(\eta_s),\qquad H(\varepsilon_s).
\]

The lifting tests give, by target graph equality,

\[
F(H(b))=b,
\quad F(H(\eta_s))=\eta_s,
\quad F(H(\varepsilon_s))=\varepsilon_s.
\tag{13}
\]

However, the source terms do not yet automatically define a functor \(H\). The supplied source equality program now performs the following finite checks.

### 6.1 All target defining equations hold in the source

For every sort, check both snakes after substitution:

\[
(\varepsilon_s\otimes1_s)\circ(1_s\otimes\eta_s)=1_s,
\tag{14}
\]

\[
(1_{s^*}\otimes\varepsilon_s)\circ(\eta_s\otimes1_{s^*})=1_{s^*}.
\tag{15}
\]

Check the dual-sort swap conventions (11). For a self-dual sort, these are exactly

\[
\sigma_{s,s}\circ\eta_s=\eta_s,
\qquad
\varepsilon_s\circ\sigma_{s,s}=\varepsilon_s.
\tag{16}
\]

The strict symmetric monoidal equations are already satisfied in \(\mathcal C\). There are no further equations on target boxes or scalars. By the defining universal property of the free target in the question, passing these checks therefore makes the substitution a well-defined strict symmetric monoidal functor

\[
H:\mathsf W(S,B)\longrightarrow\mathcal C.
\]

### 6.2 The reverse round trip holds on the source generators

For every \(g\in G\), express the finite target graph \(F(g)\) as a compact term and check

\[
H(F(g))=g
\tag{17}
\]

with the supplied equality program.

If all checks pass, (13) implies \(FH=1\) on every target diagram, since it holds on every target primitive and both functors preserve the structural operations. Equation (17) implies \(HF=1\) on every source term for the same reason. Both functors fix all sorts and ordered boundary words by construction.

If any check fails, reject this \(F\). No search over alternative lifts is required for that candidate. If \(F\) were an isomorphism, all source preimages of a specified target arrow would be equal in \(\mathcal C\), and the chosen lifts would necessarily satisfy (14)–(17).

The algorithm uses the equality program only on finitely many parallel pairs per candidate. It does not attempt to verify the promised correctness or termination of that program.

## 7. Complete algorithm and its correctness

The decision algorithm is the following finite procedure.

1. Compute \(m,M\), the orbit set \(\mathcal O\), and the quotient space \(V\) in (1).
2. Enumerate target signatures with at most \(m\) labels and at most \(M\) slots per label.
3. Enumerate source-generator subsets forming bases of \(V\), and their possible images with at most one vertex and no vertex-free circles.
4. Compute all box counts by (3)–(4); discard nonintegral or negative counts. Enumerate the remaining typed matchings with those counts and no vertex-free circles.
5. Compare the circle-deleted relation diagrams. Solve (6) with zero circle counts on the chosen basis. Keep a candidate only when the unique solution is nonnegative integral and the full translated relations hold.
6. For each candidate, decide cup and cap membership by (7)–(10) and the opposite-signature construction. Recover the source terms when the tests succeed.
7. Decide and recover all bare-box preimages by the finite matching test (12).
8. Use the supplied equality program for (14)–(17). Return the candidate signature and both substitutions if all tests succeed.
9. Return **No** if every candidate is rejected.

**Termination.** Proposition 3.4 gives a finite candidate list. Cup and cap membership terminate by finite state-pair saturation. Each box test enumerates a finite set of matchings. The remaining source comparisons terminate by the input promise.

**Soundness.** A returned positive result supplies well-defined functors satisfying both inverse identities, by Section 6.

**Completeness.** Any required isomorphism occurs among the candidates by Proposition 3.4. Its primitive arrows have source preimages, so Lemmas 4.1–4.2 and 5.1 make all lifting tests succeed. The chosen preimages agree with the actual inverse by injectivity, so every final source comparison succeeds. Thus a positive instance is never rejected.

This proves the stated decision theorem and, in particular, termination on every negative promised input. No undecidability reduction or unverified source-equality oracle construction is involved.

## 8. Controls, comparison, and scope

### 8.1 A redundant bend name passes

On one self-dual sort, take source generators \(\eta:I\to ss\), \(\varepsilon:ss\to I\), and a redundant name \(r:I\to ss\), with both snake equations, the symmetric-bend equations, and \(r=\eta\).

The positive output uses no target boxes. Send \(\eta\) and \(r\) to the target cup and \(\varepsilon\) to the target cap. Send the target cup and cap back to \(\eta\) and \(\varepsilon\). Every source round trip holds, including \(r=\eta\). The algorithm includes this candidate by Proposition 3.4.

### 8.2 Deleting every circle fails

Add \(\varepsilon\circ\eta=1_I\) to the box-free self-dual presentation. Equality is decided by the external boundary matching after deleting all vertex-free circles. Every scalar then has the empty matching, so \(\mathcal C(I,I)\) has one element.

In every allowed free target on this sort, the empty diagram and one vertex-free circle have different circle counts. They are distinct scalars, regardless of the chosen box signature. A sort-fixing isomorphism would give a bijection on \(\mathcal C(I,I)\), which is impossible. Thus the required negative control is rejected.

The circle-count invariant in (6) retains precisely the distinction that this quotient removes.

### 8.3 Why the acyclic recognition argument needs an extension

Q29 uses acyclicity to recover a bare primitive from a supplied source generator up to input and output permutations [3]. Bending changes that step.

For an explicit example, take a free compact target on one self-dual sort with a box \(b:I\to s\). Its arrows are generated as an ordinary symmetric monoidal category by the bends and

\[
h=b\otimes\eta:I\to sss,
\]

because

\[
(\varepsilon\otimes1_s)\circ h=b
\tag{18}
\]

by a snake identity. The source name \(h\) and the primitive \(b\) have different arities, so port permutations alone cannot perform this recovery.

One finite source presentation realizing the example has generators \(\eta,\varepsilon,h\), the compact structural equations, and

\[
h=\bigl((\varepsilon\otimes1_s)\circ h\bigr)\otimes\eta.
\tag{19}
\]

The two substitutions \(h\mapsto b\otimes\eta\) and \(b\mapsto(\varepsilon\otimes1_s)\circ h\), with bends fixed, are inverse by (18)–(19). This also supplies an equality decider for this source presentation by translation to target matchings.

The present proof replaces the stronger acyclic primitive-recovery step by a bound on total box arity, a basis of source count classes with small diagram images, and finite contexts using recovered bends.

### 8.4 The meaning of joining wires is fixed

Every wire end participates in exactly one matching pair. Joins can extend paths or close circles. They do not split a strand or merge several strands at an unlabeled branching point. Arbitrary branching allowed by a different cospan convention is therefore outside this theorem. The need to retain closed paths is also explicit in the Brauer composition law [2, Section 3.1 and Remark 3.12].

### 8.5 Empty signatures, scalar generators, and complexity

The construction includes \(S=\varnothing\), \(G=\varnothing\), and \(B=\varnothing\). A target scalar box is a zero-slot labeled vertex and is handled by the vertex-count and one-hole matching arguments. A vertex-free scalar circle is a different datum and is handled by (6). No step identifies them.

The theorem is a termination result. The finite enumerations can be large, and the supplied equality algorithm has no stipulated complexity bound. No practical runtime bound is claimed.

### 8.6 Scope of the coherence references

Selinger states compact closed coherence as equality up to diagram isomorphism in Theorem 4.33, but Caveat 4.34 distinguishes Kelly–Laplaza's proof for simple signatures from the general-signature statement [1]. The current recognition proof uses the explicit graph language fixed in Q33, including arbitrary ordered box slots, and supplies the needed graph algorithms directly. It does not treat that bibliographic caveat as a recognition theorem or omit circles on its account.

## 9. Obligations discharged

| Requirement | Construction or proof |
|---|---|
| Discover an unknown finite box signature | Lemma 3.1 and the finite signature enumeration |
| Discover source terms for cups and caps | Exact one-counter rules and finite saturation, Section 4 |
| Respect the specified involution and symmetric self-duality | Endpoint typing, (11), and source checks (14)–(16) |
| Retain disconnected diagrams, cycles, and scalars | Full matching data and orbit-indexed circle counts, Sections 1 and 3.4 |
| Find source terms for all target boxes | Finite one-hole matching test, Section 5 |
| Respect every source defining equation | Matching comparisons and the circle equations (6) |
| Respect every target defining equation | Finite source equality checks in Section 6.1 |
| Prove both substitutions inverse at all boundaries | Generator checks (13), (17), extended by tensor and composition |
| Terminate on negative instances | Finite forward list plus terminating lifting and equality tests, Section 7 |
| Handle the positive and negative controls | Sections 8.1–8.2 |
| Explain the comparison with Q29 and branching conventions | Sections 8.3–8.4 |

## References

1. Peter Selinger, *A survey of graphical languages for monoidal categories*, Section 4.8, Theorem 4.33 and Caveat 4.34. [arXiv:0908.3347](https://arxiv.org/abs/0908.3347); [full text](https://arxiv.org/html/0908.3347v1). The original reference cited there is G. M. Kelly and M. L. Laplaza, *Coherence for compact closed categories*, Journal of Pure and Applied Algebra 19 (1980), 193–213, [DOI](https://doi.org/10.1016/0022-4049(80)90101-2).
2. Sophie Raynor, *Functorial, operadic and modular operadic combinatorics of circuit algebras*, Journal of Pure and Applied Algebra 229 (2025), 108105, Sections 3.1–3.2. [Author/institution PDF](https://researchonline.jcu.edu.au/89346/1/89346.pdf); [DOI](https://doi.org/10.1016/j.jpaa.2025.108105).
3. Anthony Hart, *Q29 · Recovering graphical primitives from composition and equality*, at the commit specified by the request. [Q29.md, commit 2750850](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850/docs/research/addressed/Q29.md).
