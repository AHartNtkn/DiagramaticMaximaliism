# Q179 — Deriving joint observations from an exact source description

## Result and scope

There is a uniform construction before a type adapter exists. A sufficient input condition is an **exact regular word or tree description with a finite-copy monadic second-order interpretation of the native structure**. From that description the construction derives attainable observation states, extensions valid in every realization of a state, native characteristic formulas, finite realizing specimens, and exact conclusions from partial observations. It also derives finite coverage bounds when they exist. Neither an invariant nor a list of realizable types or candidate composite inspections is input.

Two boundaries are necessary. Source descriptions must cover the intended class, not merely generate some examples. Physical access must distinguish the facts on which a conclusion depends. Failure of either requirement has an explicit indistinguishability counterexample below and a constructive remedy.

The result concerns all finite specimens in the stated source class, with no bound on specimen size. It constructs a finite picture for any specified finite logical and selection horizon. It does not assert that one finite picture preserves arbitrarily many future selections. The physical observer need not produce a derivation: a conclusion is licensed by an acquired witness or guard whose validity the construction has established.

The automata machinery is established mathematics; the construction here applies it to derive the semantic adapter and the acquisition obligations that the supplied Q166 adapter assumes. Section 13 identifies the implemented scope precisely.

## 1. Inputs, authority, and native identity

### 1.1 Native structures and questions

Fix a finite relational signature \(\sigma\), with specified arities. A specimen is a finite \(\sigma\)-structure \(M\). An assignment \(\bar a\in M^k\) gives meanings to the currently named variables \(\bar x\). Equality means identity of native elements. A subsequent selection appends an element of the same \(M\); it need not differ from previous selections unless the requested pattern includes the corresponding inequalities. An extension changes the assignment, not the specimen or its laws.

The question language is native first-order logic over \(\sigma\). Given a finite family of questions and a maximum number \(b\) of further selections, take a logical budget large enough to include those selections and the residual quantifier ranks. A root budget \(q+b\) suffices for questions of rank at most \(q\) after at most \(b\) selections. Equality and every relation on tuples of the selected names are generated from the signature. Tests between two or more new selections are included automatically.

Functions can be treated by their graphs only when totality, uniqueness, and the interpretation of their outputs are part of the exact source specification. No such extension is needed for the examples.

### 1.2 The sufficient source condition

The source description consists of:

1. A finite ranked alphabet and a finite bottom-up tree automaton \(G\). Its accepted finite trees are the legal construction descriptions. Finite words are the unary-tree special case.
2. A fixed finite number \(d\) of copies of each tree node. Native elements are literal pairs \((i,v)\), \(1\leq i\leq d\), selected by supplied MSO formulas \(\delta_i(v)\). Distinct selected pairs are distinct native elements.
3. MSO formulas defining each native relation on such pairs. These definitions are the native semantics of the source, not a list of observation types.
4. A finite conjunction of additional native laws, or an effectively supplied MSO condition expressing them, translated to the descriptions and intersected with \(G\). An arbitrary infinite list of laws is not silently treated as a finite automaton.

Write \(I(t)\) for the decoded native structure. The essential authority is

\[
\mathcal C=\{I(t):t\in L(G)\}/\cong. \tag{1}
\]

Here the quotient says only that the class is closed under isomorphism. Native elements are not quotiented. Several construction descriptions may decode to isomorphic structures; none of the resulting native conclusions depends on which description was used.

The finite grammar, interpretation syntax, arities, and required well-formedness are effectively checkable. The description need not include a decomposition of the actual specimen. It describes the whole class.

There are three distinct authority cases:

| Initial specification | What must be established |
|---|---|
| Exact constructor semantics | Equation (1) is the definition of the source class. |
| Native structural laws | Prove both that every decoded structure satisfies the laws and that every intended finite structure has a description. |
| Samples or an incomplete generator | Only the generated subfamily is justified; an absent generated pattern does not establish impossibility throughout the intended class. |

Merely checking that generated structures satisfy the laws proves only one inclusion. Intersecting a grammar with translated laws cannot repair missing descriptions.

For a laws-only input, a uniform search can enumerate candidate finite grammars, interpretation formulas, and proofs of the two inclusions in a fixed sound proof system. It terminates when such a certificate is provable. This is a semidecision procedure, not a total recognizer of which arbitrary theories admit an exact regular description. The positive theorem requires the checked description or its coverage certificate; it does not hide coverage in a type adapter. Both worked word sources have elementary coverage proofs in Sections 7 and 8.

### 1.3 Access is another input

The native access contract specifies readable primitive relations, equality, how additional native handles may be obtained, and which completeness assertions are authorized. Examples are an arbitrary-handle supplier, a fair enumeration without an end signal, a complete enumeration with an authenticated end, a neighbor iterator, or a complete construction description of the actual specimen.

A source grammar is not a physical enumeration facility. A source witness generated by the compiler is not a handle in the current specimen. A logical existence statement is not a promise that a restricted interface can return a witness. These distinctions are retained in the output.

## 2. The common mathematical operation

Mark a legal source tree with exactly one native element for each free first-order variable. Marks for different variables may designate the same native pair. Let \(S_k\) be the regular language of legal descriptions with \(k\) such marks.

For a native formula \(\varphi(\bar x)\), replace native relation atoms by their interpretation formulas, replace equality by pair identity, and restrict quantifiers to the selected native pairs. Effective MSO-to-tree-automaton translation produces an automaton for

\[
L_\varphi=\{(t,\bar a)\in S_k:I(t),\bar a\models\varphi\}. \tag{2}
\]

The operations needed below are:

\[
L_{\varphi\land\psi}=L_\varphi\cap L_\psi,
\qquad L_{\neg\varphi}=S_k\setminus L_\varphi,
\qquad L_{\exists y\,\psi}=\pi_y(L_\psi). \tag{3}
\]

Projection forgets the extra variable mark while keeping the same source tree. It therefore quantifies over elements of the same specimen. It does not allow changing the specimen to one in which the desired extension happens to exist.

Emptiness is decidable by finite-state reachability. A nonempty language yields a finite accepted tree, hence a native witness. An empty language yields a finite reachability certificate with no accepting state. The effective automata/MSO correspondence and interpretation translation are standard [1–3]. The following proofs establish the additional observation and acquisition claims.

Equation (1) supplies the reason that omitted source descriptions cannot change these answers. All intended specimens have a description, and all accepted descriptions decode to intended specimens.

## 3. Derive the observation states and their extensions

This construction does more than list formal types: it removes unattainable candidates, extracts native realizers, and makes extension availability uniform in every realizing specimen.

Let \(A_k\) be the finite set of native atomic formulas on \(x_1,\ldots,x_k\), including equality. For each requested \((k,q)\), build a finite partition \(\mathcal P_{k,q}\) of \(S_k\).

**Rank zero.** Split \(S_k\) by every atom in \(A_k\), discarding empty intersections. Each retained part \(P\) has a native characteristic formula \(\chi_P\), a conjunction of signed atoms, and a native realizing specimen obtained from its automaton.

**Rank \(q+1\).** First construct \(\mathcal P_{k+1,q}\). For every child part \(C\), form

\[
E_C=\pi_{x_{k+1}}(C)=L_{\exists x_{k+1}\chi_C}. \tag{4}
\]

Split the atomic partition of \(S_k\) by all the languages \(E_C\), again removing empty parts. A retained parent part has a native formula

\[
\chi_P(\bar x)=D_P(\bar x)\land
\bigwedge_{C\in X_P}\exists y\,\chi_C(\bar x,y)
\land
\bigwedge_{C\notin X_P}\neg\exists y\,\chi_C(\bar x,y), \tag{5}
\]

where \(D_P\) is its atomic diagram and \(X_P\) records the positive projection tests. Define \(\operatorname{Ext}(P)=X_P\).

### Theorem 1. Exact extension semantics

For every \(P\in\mathcal P_{k,q+1}\), every native realization \((M,\bar a)\) of \(P\), and every \(C\in\mathcal P_{k+1,q}\),

\[
C\in\operatorname{Ext}(P)
\quad\Longleftrightarrow\quad
\exists b\in M\;(M,\bar a,b)\models\chi_C. \tag{6}
\]

**Proof.** The partition splits by membership in \(E_C\), so \(P\) is either a subset of \(E_C\) or disjoint from it. By (3), membership in \(E_C\) is precisely existence of the extra mark in the same description. Interpretation turns that mark into an element of the same \(M\). Formula (5) is native, so isomorphic descriptions and native realizations agree. This proves both directions for every realization of \(P\). ∎

### Theorem 2. Exact truth and realizability

Every native formula of quantifier rank at most \(q\), with free variables among \(\bar x\), is constant on each part of \(\mathcal P_{k,q}\). Every retained part is attainable in the intended class, and every omitted formal candidate is unattainable.

**Proof.** The rank-zero claim is the atomic partition. Boolean connectives preserve constancy. For \(\exists y\,\psi\), the child partition determines \(\psi\), and Theorem 1 gives exactly the child parts available in the current realization. Thus existential truth is a disjunction over \(\operatorname{Ext}(P)\); universal truth follows by complement. Induction proves constancy. Emptiness checks and the two directions of (1) prove the attainability claims. ∎

This supplies the finite types, extension table, atomic evaluations, and realizers assumed by the previous adapter. The invariant is the result of repeated projection and partition refinement. It is not selected by a source-name dispatch.

### Joint selections and the necessary horizon decrease

A joint extension is a path

\[
P_{k,q}\longrightarrow P_{k+1,q-1}\longrightarrow\cdots
\longrightarrow P_{k+j,q-j}. \tag{7}
\]

Repeated application of (6) proves that every such path is realizable in every starting realization. The terminal diagram records relations among all selected names, including relations between new names. Distinctness constraints remain explicit inequalities.

Ranks must decrease. In the equality-only language, pointed sets of sizes two and three have the same rank-one type. After selecting a different second element, the rank-one formula asserting a third distinct element separates them. Therefore a rank-one to rank-one extension table cannot be read uniformly across both specimens.

Nor can one finite state set handle unboundedly many future selections throughout a class with unbounded finite cardinalities: a continuation requesting sufficiently many pairwise distinct elements separates any two unequal finite cardinalities. The result is an effective family of finite pictures, available at any finite horizon.

## 4. What partial evidence licenses

Let \(e\) be an acquired native transcript, expressed as a conjunction of the signed primitive facts and any authorized completeness statements. Let

\[
\mathcal C(e)=\{(M,\bar a):M\in\mathcal C,\ M,\bar a\models e\}.
\]

Reject inconsistent evidence separately. For a proposed joint pattern \(B(\bar x,\bar y)\), define

\[
\begin{aligned}
\operatorname{May}_e(B)&\iff
\exists(M,\bar a)\in\mathcal C(e)\;M\models\exists\bar y B,\\
\operatorname{Must}_e(B)&\iff
\forall(M,\bar a)\in\mathcal C(e)\;M\models\exists\bar y B.
\end{aligned} \tag{8}
\]

The compiler decides the first by testing \(L_{e\land\exists\bar yB}\) for nonemptiness and the second by testing \(L_{e\land\neg\exists\bar yB}\) for emptiness. When both truth values remain possible, both tests return native realizing specimens. These are actual countermodels to a stronger conclusion, not merely syntactically consistent type descriptions.

The drawing uses the following distinct readings:

| Mark or rule | Required warrant |
|---|---|
| Named point | A supplied native handle, with equality interpreted as identity. |
| Positive or negative relation label | An actual test answer or a consequence of an acquired guard. |
| Witnessed joint extension | Actual selected handles satisfying its complete required pattern. |
| Guaranteed existence | An acquired native guard entailing the extension's existential formula. |
| Excluded extension | An acquired native guard entailing the negation of that existential formula. |
| Unresolved alternative | Both truth values have native realizers compatible with the evidence. |
| Hypothetical state thumbnail | A native source witness for that state, explicitly distinct from the current specimen. |

New evidence intersects \(\mathcal C(e)\) with another condition. Therefore possible alternatives can disappear and guaranteed alternatives can increase. Two separately possible extensions are not thereby jointly possible. Their simultaneous availability is tested by one formula naming both tuples, including every required cross-relation and inequality.

## 5. Derive which inspections and guards to seek

For any finite set of acquired or proposed handles, generate the atom applications supported by the access contract from the native signature and those handles. No dictionary of composite inspections is input.

For a target formula \(\varphi\), enumerate finite signed conjunctions \(D\) of these atoms. Discard inconsistent conjunctions. Retain a positive guard precisely when

\[
L_{D\land\neg\varphi}=\varnothing,
\]

and a negative guard precisely when \(L_{D\land\varphi}=\varnothing\). Remove any guard with a sufficient proper sub-conjunction. This is a complete computation of inclusion-minimal conjunctive guards in the generated atomic vocabulary: every finite atomic transcript on those handles is such a conjunction.

This can also choose an inspection rather than print every guard. Partition the attainable states by the answers to the available atoms. If a cell has both target values after every available atom has been fixed, no adaptive sequence of those atom tests can decide it; the compiler returns opposite-answer native witnesses in that cell. Otherwise a finite decision tree exists.

With positive costs for atom tests, the optimal worst-case tree on this fixed handle set is computed by the finite recurrence

\[
V(S)=
\begin{cases}
0,&\varphi\text{ is constant on }S,\\
\min_p\{c(p)+\max(V(S\cap p),V(S\cap\neg p))\},&\text{otherwise},
\end{cases} \tag{9}
\]

where the minimum uses available tests that split \(S\) into two nonempty parts, and a nonconstant unsplittable set has value \(\infty\). Every recursive call has fewer states. This optimizes only the declared primitive tests on those handles. Obtaining a useful new handle has its own cost and termination contract.

A fair native enumeration with decidable primitive tests can search for any generated existential atomic guard. If the guard is guaranteed to have witnesses in the actual specimen, the search terminates. Fairness alone gives no uniform delay bound and no finite certificate that an unsuccessful search is complete.

## 6. Derive completeness evidence: exact fiber bounds

Guard synthesis must not merely discover a missing relation test. It must establish when the displayed selections exhaust the relevant alternatives.

There is a finite, source-independent way to generate the predicates to examine. On the selected names \(\bar x\) and one prospective name \(y\), form the atom set from the native signature and enumerate its Boolean functions. Each is a candidate unary restriction \(g(\bar x,y)\). Prioritize restrictions present in the question: an atom with exactly one not-yet-selected variable becomes a candidate by renaming that variable to \(y\). Thus the graph question produces \(E(a,y)\), and the order question produces \(a<y\) and color predicates, without an author supplying either as an invariant. Complete enumeration is finite, although it can be expensive.

For any such generated \(g\), under current evidence \(e\), consider

\[
c(e,g)=\sup\{|\{b\in M:M\models g(\bar a,b)\}|:(M,\bar a)\in\mathcal C(e)\}. \tag{10}
\]

For a nonempty evidence class, the source condition makes this supremum effectively computable in \(\mathbb N\cup\{\infty\}\), with no supplied cardinality invariant.

### Theorem 3. Effective maximum fiber cardinality

Add one set-membership flag \(S_i(v)\) for each interpretation copy and impose

\[
S_i(v)\ \longleftrightarrow\ \delta_i(v)\land g^I(\bar x,(i,v)). \tag{11}
\]

These are MSO constraints. Give a tree node weight equal to the number of its true \(S_i\) flags. The total weight of a legal marked description is exactly the number of distinct native elements satisfying \(g\). Thus (10) is the maximum accepted weight of an effectively constructed finite tree automaton with nonnegative integer node weights.

Here is a finite algorithm for that maximum. Compute the productive states and the states admitting a positive-weight tree. Remove states and transitions that cannot occur in an accepting run. For every retained transition

\[
\sigma(q_1,\ldots,q_r)\to q,
\]

draw a dependency edge \(q_i\to q\) for each child position \(i\). Mark that edge positive if the node weight is positive or some *other child position* admits a positive-weight tree. A repeated state in two child positions is still two positions.

If a useful strongly connected set of states has an internal positive edge, accepted weights are unbounded. Otherwise every accepted weight is realized by a tree with no repeated state on a root-to-leaf path. If \(N\) states remain, compute maximum weights for trees of heights up to \(N\) by the finite recurrence

\[
W_0(q)=-\infty,\qquad
W_{h+1}(q)=\max_{\sigma(q_1,\ldots,q_r)\to q}
\left(w(\sigma)+\sum_{i=1}^r W_h(q_i)\right), \tag{12}
\]

including nullary transitions. The answer is \(\max_{q\text{ accepting}}W_N(q)\). An empty source is reported separately.

**Proof.** A positive dependency edge realizes a one-hole context with positive weight outside its hole. A directed cycle through that edge gives a same-state positive context. Inserting this context repeatedly into a productive tree and then into an accepting context gives unbounded weights. Conversely, a repeated state along an accepting path gives a closed dependency walk. Without a positive cycle, every edge of that walk has zero weight, all removed nodes have zero weight, and all off-path subtrees have zero weight. Replacing the ancestor subtree by the repeated-state descendant preserves acceptance and total weight. Repeated removal produces height at most \(N\). Recurrence (12) then computes every possible maximum. Source constraints and legal variable marks survive these replacements because the whole constrained language was compiled before the argument. ∎

For word automata the same proof reduces to detecting a useful cycle with positive total edge weight, followed by longest-path computation after contracting zero-weight strongly connected sets.

### Generated native cover rule

If the result is finite \(c\), then \(e\), together with \(c\) different supplied elements \(z_1,\ldots,z_c\) satisfying \(g\), entails

\[
\forall y\left[g(\bar x,y)\longleftrightarrow
\bigvee_{i=1}^c y=z_i\right]. \tag{13}
\]

Any additional element would contradict the computed maximum. If \(c=0\), no selections are needed. If fewer than \(c\) satisfying elements have been acquired, the cap alone does not establish exhaustion. If \(c=\infty\), it establishes only that no uniform finite saturation bound exists under \(e\); another guard or an authenticated end may still decide a particular query.

This is a derived completeness facility. The compiler has not assumed that a failed search means absence.

There is also an explicit sufficient condition for total physical acquisition. If a question uses readable atoms and guarded quantifiers, and every guard has either a complete enumerator or a proved exact finite cardinality together with fair native supply, evaluate recursively over the acquired finite fibers. For a guard of exact cardinality \(c\), the search terminates after finding \(c\) distinct satisfying handles, and (13) justifies replacing its quantifier by a finite disjunction or conjunction. Exact cardinality is checked by upper and lower source consequences; it is not inferred from an upper bound. This gives a total observation procedure under the stated facilities. Without them, (8) remains the exact partial conclusion.

## 7. Source A: finite simple graphs of degree exactly two

### Derive the exact source from the native laws

The initial laws say that the graph is finite, nonempty, simple, undirected, and every vertex has exactly two different neighbors. A selected vertex already requires nonemptiness. Every connected component is a cycle of length at least three. To prove this, start at a vertex and continue at each step along the unique edge other than the edge just used. Finiteness forces a repeat. The first repeat closes a simple cycle; a repeat at an internal path vertex would give it a third incident edge. Every cycle vertex already has its two neighbors, so no edge leaves the cycle. Removing its vertex set and repeating gives the full decomposition.

Consequently the exact legal word language is

\[
(v^{\ge3}\#)^+.
\]

The \(v\)-positions are the native vertices. Two are adjacent if they are consecutive positions in a block, or are that block's first and last positions. These definitions are first-order over word order and letter predicates, hence satisfy the source condition. Every legal word decodes to a lawful graph, and the preceding decomposition gives a word for every intended graph. To admit the empty unpointed graph too, replace the outer plus by a star; this changes none of the pointed claims. An additional exact-order law, such as six vertices, is another regular source restriction.

The source description gives adjacency semantics. It does not supply cycle length as an observation type, a triangle test, an extension table, or a neighbor-cover rule.

### Derive the relevant joint observation

Ask

\[
P(a):=\exists u\,v\;[u\ne v\land E(a,u)\land E(a,v)\land E(u,v)]. \tag{14}
\]

For the generated section \(g(a,y)=E(a,y)\), (10) returns exactly two. The nonemptiness test for two different neighbors succeeds and the test for three fails. This discovers the cover (13) after two different neighbors are obtained.

Guard synthesis then returns the following sufficient guards (the positive guard needs no separate inequality because the source forbids loops):

\[
\begin{aligned}
E(a,u)\land E(a,v)\land E(u,v)&\Rightarrow P(a),\\
u\ne v\land E(a,u)\land E(a,v)\land\neg E(u,v)&\Rightarrow\neg P(a).
\end{aligned} \tag{15}
\]

For the positive guard, \(u,v\) are the native witnesses. For the negative guard, the derived degree cap proves that every candidate witness pair is \(u,v\) in one of its two orders. Undirectedness gives the same cross-edge answer in either order. All other vertices are irrelevant for this stated reason.

The generated primitive test between the new selections is \(E(u,v)\). No number of additional degree tests supplies its value.

### The exact six-vertex access obstruction

Use native names \(0,\ldots,5\) and root \(a=0\). Let \(M\) be the six-cycle with successive names modulo six. Let \(N\) be the two triangles on \(\{0,1,5\}\) and \(\{2,3,4\}\).

Give the observer all six names, arbitrary equality tests, all degree tests, and only adjacency tests of the form \(E(0,z)\). Every permitted answer is identical: all degrees are two and the root neighbors are exactly \(1,5\). Even an exhaustive adaptive observer has identical transcripts. But \(E(1,5)\), and hence (14), is false in \(M\) and true in \(N\).

The exact conclusion under this interface is therefore “possible but not established; its negation is also possible.” A physical absence conclusion is unavailable despite full knowledge of the order and all permitted tests. Adding the cross-edge test makes (15) executable.

### Change the degree law

For a source with exactly three neighbors at every vertex, two different neighbors and their nonedge do not establish absence. A concrete pair is \(K_{3,3}\) and the triangular prism, both with six vertices: choose a vertex in each, and in the prism select one triangle neighbor and its matching-edge neighbor. The selected pair is nonadjacent in both, but the prism root has a triangle through the omitted third neighbor.

If all three different neighbors \(u,v,w\) are obtained under a justified degree-three source law, the correct test becomes

\[
P(a)\iff E(u,v)\lor E(u,w)\lor E(v,w). \tag{16}
\]

This follows from the same finite-cover substitution. It does not assert that the entire class of all degree-three graphs satisfies the regular-source condition. The local degree law already proves the displayed cover; an exact regular generator for a restricted degree-three class would let the same full compiler derive it.

## 8. Source B: finite red/blue linear orders

This source is specified independently: a finite nonempty strict total order, with every element exactly one of red or blue. Its exact descriptions are the nonempty words over \(\{r,b\}\). Native elements are word positions, native order is position order, and colors are letter predicates. Listing a finite order increasingly proves coverage; decoding proves the other inclusion.

Ask whether a red element followed by a blue element can be selected after \(a\):

\[
Q(a):=\exists u\,v\;[a<u\land u<v\land R(u)\land B(v)]. \tag{17}
\]

The common operation (3), with these relation definitions, derives the language of marked words with an \(r\) and then a later \(b\) after the root. The relevant joint evidence is an order relation between differently colored selections, not a graph edge.

The words \(rrb\) and \(rbr\), rooted at their first position, permit the same one-additional-element observations: there is one later red element and one later blue element. They disagree on (17). Testing only order relative to the root and the new element's color misses the joint fact. A comparison between the later red and later blue elements distinguishes these two actual three-element specimens.

There is a crucial difference from the degree-two source. Under the unrestricted source laws, the section \(g(a,y)=(a<y)\) has unbounded cardinality. The weighted automaton detects a positive cycle; orders with arbitrarily many later positions supply explicit witnesses. Seeing the chosen blue element before the chosen red one excludes only that pair.

### No finite atomic negative certificate

Take any consistent finite transcript consisting of equality, order, and colors on finitely many named elements, including \(a\). If it has no already witnessed red-before-blue pair after \(a\), extend its finite realizing order by appending a fresh red element and then a fresh blue element after all existing elements. Every recorded atom remains true, and (17) becomes true. Therefore no such finite transcript entails \(\neg Q(a)\).

Positive evidence remains useful: any named red \(u\) and blue \(v\) with \(a<u<v\) establish \(Q\). This source has physically obtainable one-sided evidence but no finite atomic absence certificate without additional authority.

Two concrete repairs are available. An authenticated complete enumeration supplies

\[
\forall y\;\bigvee_{i=1}^n y=z_i, \tag{18}
\]

after which all quantified alternatives are finite. Alternatively, an exact cardinality-three law plus three different acquired elements establishes (18) without an end signal. In the latter source, the \(rbr\) ordering does certify the negative answer. Adding this law changes the source automaton and the derived guards; no order-specific inference code is selected.

Thus the same computation produces a finite local saturation rule for the graph source and an unboundedness obstruction for the order source. The difference is forced by their initial laws.

## 9. A tree-defined source with four-way evidence

The general condition is not limited to words. Consider finite nonempty strict partial orders generated by

\[
t ::= \mathrm{one}\mid\mathrm{parallel}(t,t)\mid\mathrm{series}(t,t).
\]

Parallel composition puts no order relations between the two disjoint element sets. Series composition puts every left element below every right element. These constructor semantics define the source exactly. Leaves are native elements; two leaves are ordered when their lowest common ancestor is a series constructor with the first in its left subtree and the second in its right subtree. This is MSO-definable on finite binary trees.

The common construction excludes the induced four-element pattern with exactly the strict relations

\[
a<c,\qquad b<c,\qquad b<d. \tag{19}
\]

Here is a direct native check of the exclusion. Restricting any constructor term to a nonempty subset of its leaves again gives such a term, after suppressing constructors with only one nonempty side. In pattern (19), the comparability graph is the connected path \(a-c-b-d\). Thus no top-level parallel split is possible. Its incomparability graph is the connected path \(b-a-d-c\), so no top-level series split is possible either. A four-element term needs one of those two splits. Contradiction.

All proper induced suborders of (19) are generated: the three-element cases are a fork, an inverted fork, or one comparison plus an isolated element; these have direct series/parallel terms. The obstruction is therefore four-way evidence, not a prohibited unary or binary relation taken alone.

Adding a four-element terminal with order (19) changes the exact source grammar. A four-copy interpretation gives its four native elements. The same emptiness query now returns that terminal as a native witness. This is an independently specified source and a source-law change handled by the same mathematical procedure.

## 10. What cannot be recovered from weaker starts

### 10.1 Missing source coverage

Suppose the only source access is a black-box stream of finite models. One source emits the six-cycle forever. A second source emits the same six-cycle for its first \(h\) calls and subsequently emits both the six-cycle and two triangles. Any procedure stopping after \(h\) calls on the first source has the same transcript on the second. Their classes disagree on attainability of a rooted triangle.

Thus positive samples cannot certify that all realizable joint patterns have appeared. The formal candidate list may be finite; without a coverage stage or another completeness guarantee, its unseen candidates remain possible.

Even reading an arbitrary generator's entire program does not give a uniform attainability decision procedure. Given a program \(p\), construct a generator that emits the six-cycle, simulates \(p\), and additionally emits two triangles if the simulation halts. Deciding whether a rooted triangle belongs to its exact generated class would decide whether \(p\) halts. The regular-source restriction supplies the specific missing operation—decidable emptiness—rather than treating arbitrary program semantics as that operation.

An exact regular description remedies this with emptiness and a decoded native witness. A certified complete finite list remedies it by exhausting the list. An effective small-model bound remedies it by enumerating all recognized models up to the bound. A relevant universal law can settle a particular exclusion without resolving the whole class.

This argument concerns indistinguishable available evidence, not identical complete specifications with different meanings.

### 10.2 Missing physical relation access

The six-cycle/two-triangles example is stronger than a finite-prefix obstruction: the complete permitted observable reducts are identical. No amount of computation or further degree inspection repairs it. The remedy is the missing cross-relation test or another authorized facility that determines the same fact.

### 10.3 Why a weaker structural slogan is insufficient

Bounded degree and a finite list of local logical profiles do not by themselves decide which profiles are attainable under arbitrary background laws. Bollig and Kuske explicitly distinguish effective Hanf normal forms from enumerating only realizable threshold profiles; the latter would decide a satisfiability problem that remains undecidable in their bounded-degree setting [4]. This is why the positive result uses exact regular source semantics and effective emptiness rather than locality alone.

Likewise, a joint pattern realized somewhere in a class cannot be read as available over every matching tuple. The projection refinement in (4)–(6) is the step that establishes that stronger reading.

## 11. Costs and the decision that changes

Let \(k\) be the number of handles and let \(r_R\) be the arity of relation \(R\). Before removing symmetry or law consequences, there are at most

\[
k^2+\sum_{R\in\sigma}k^{r_R}
\]

native atom applications. Guard enumeration on \(p\) available atoms has at most \(3^p\) signed partial assignments. The type refinement and logic-to-automaton translation can be much larger; repeated projection and determinization can create towers of state counts. The general automata logic translation has nonelementary worst-case complexity [3]. There is no polynomial compilation claim.

Compilation is source-and-question work. Its result is reused across arbitrarily large specimens. Physical acquisition is charged separately:

| Situation | Sufficient acquisition after the stated authority is available |
|---|---|
| Degree-two graph, complete neighbor iterator | Obtain the two neighbors; check their inequality if not guaranteed; make one cross-edge query. |
| Degree-two graph, arbitrary enumerated vertices | Search by root-adjacency tests until both neighbors are found, then one cross-edge query. A finite enumeration order can require linearly many probes in the number of vertices. |
| Degree-two graph, root-only edge tests | Exact answer is impossible for the displayed pair of specimens. |
| Red/blue order, partial atomic supply | A red-before-blue witness suffices positively; no finite negative transcript suffices under the unrestricted laws. |
| Red/blue order, complete ordered description | A linear scan decides (17), retaining whether a later red element has appeared before a later blue element. |

For the degree-two question, at least one further binary answer is necessary after the two neighbors are known, because the two six-vertex specimens still agree on the acquired facts. Testing \(E(u,v)\) attains that one-test bound on the acquired handle set. Other facilities could determine the same fact indirectly. The compiled plan matches the optimal direct hand-derived query. It does not improve that query's asymptotic specimen cost. Its contribution is deriving which query is decisive and which completeness evidence makes its negative answer valid, from a new source specification.

Similarly, a programmer given a complete finite ordered specimen can solve (17) directly. The source-level construction adds a class-wide proof of the guard, exact partial-information conclusions, and the diagnosis that an end signal or size law is needed for absence. Exhaustive enumeration of one specimen does not supply these claims about unexamined specimens or incomplete access.

## 12. Resolution of the requested obligations

| Requested issue | Resolution |
|---|---|
| Begin without observation types or extension rules | Sections 2–3 derive them from raw source semantics. |
| Distinguish syntactic candidates from independently attainable states | Every retained state passes an exact automata nonemptiness check and has a decoded native witness. |
| Interpret extension edges in every realizing model | Theorem 1; projection keeps the same source description. |
| Respect joint relations among new selections | Full native atoms at the terminal level and complete paths (7). |
| Determine what evidence and completeness to seek | Generated atomic guards, decision trees, and exact fiber maxima, Sections 5–6. |
| Provide realizable marks and native inference guards | Sections 3–6 and the reading contract in Section 4. |
| Justify omission of alternatives | Source coverage plus emptiness, or the finite native cover (13). |
| Demonstrate independent sources with changed joint structure | Degree-two graphs, colored orders, and the tree-defined order example. |
| Include physically available but incomplete evidence | Exact root-only graph obstruction and the order's one-sided finite evidence. |
| Isolate missing source information | The model-stream prefix construction and explicit remedies. |
| Compare compilation and acquisition costs | Section 11; no advantage over an already derived optimal direct specimen query is claimed. |
| Avoid an infinite-horizon finite-state overclaim | A proved finite-horizon family, with the cardinality obstruction stated in Section 3. |

Every requested issue has either a constructive theorem under an explicit checkable source condition or an explicit indistinguishability obstruction with a useful remedy. The construction does not purport to recognize all decidable source classes or to acquire unavailable evidence.

## 13. Executable construction and verification

The accompanying package implements the word-source instance with **arbitrary regular word grammars and arbitrary first-order definitions of the native domain and relations**. Source files are JSON data read by one `Source.from_spec` constructor. The engine does not dispatch on a graph, order, powerset, or vector source name. Its grammar states describe the source words before any native names or question are supplied.

`automata_engine.py` implements valid assignment tracks, Boolean operations, projection, determinization, minimization, source restriction, shortest witnesses, all native atomic diagrams, the recursive partitions of Section 3, formula evaluation through their extension tables, exact partial consequence, query-derived fiber sections, conditional maximum-fiber computation, and generated saturation covers. The implementation checks empty evidence separately from a legitimate maximum of zero.

`reproduce.py` reads the raw source and question files, generates the semantic tables and inspection plans, and compares them with independent native evaluations. The complete generated characteristic formulas, native realizing descriptions, and extension lists are in `horizon-types.json`; numerical results and native countermodels are in `results.json`. The diagrams in `Q179-joint-observations.svg` and its PNG rendering state exactly which facts and completeness guards license each branch.

`observation_design.py` additionally derives the actual next primitive test. Given the two-neighbor evidence, the native signature, and unrestricted adjacency access on the three acquired handles, it generates twelve atom applications, retains two attainable truth-labelled alternatives, and computes the optimal one-test tree: inspect \(E(u,v)\). Restricting the capability to \(E(a,-)\) leaves six generated applications and two opposite-answer alternatives with the same complete permitted-probe vector. The output supplies a selected triangle and a selected four-cycle witnessing this fixed-handle indistinguishability. The stronger equal-order six-vertex obstruction is proved in Section 7. Exact generated plans and witnesses are in `design-results.json`.

The implemented source logic is first-order over finite words, not a separately implemented general MSO-to-tree frontend. It is a uniform effective subclass of the theorem, and suffices for the two independently specified executable sources. The tree-defined order case is established by the general construction and the direct proof in Section 9.

The verified graph output is:

| Derived partition | Attainable states |
|---|---:|
| \(T(1,0)\) | 1 |
| \(T(2,0)\) | 3 |
| \(T(3,0)\) | 15 |
| \(T(2,1)\) | 12 |
| \(T(1,2)\) | 8 |

The question-to-section pass extracts \(E(a,y)\) from (14), computes maximum two, produces the two-distinct-witness guard, and verifies its universal cover. For (17), it extracts \(a<y\), \(R(y)\), and \(\neg R(y)\); each has an unboundedness certificate. Under the additional evidence that \(a\) is greatest, the \(a<y\) fiber has maximum zero. Inconsistent evidence is reported as empty.

Independent finite checks passed on all 59 cycle-block descriptions with at most twelve vertices: 592 roots, 6,220 native edge comparisons, 67,234 triple-type comparisons, 592 exact root-extension comparisons, 6,220 exact pair-extension comparisons, and 1,184 two-neighbor guard checks. Every generated type in the displayed table occurs in this test set. These checks compare the **entire actual successor-type set in each tested native specimen** with the generated extension list.

For the second source, all 510 nonempty red/blue words of length at most eight passed 3,586 direct rooted-query comparisons. A separate base-language suite passed 1,869 direct first-order semantic comparisons. Changing only the source grammar to cycle lengths at least four makes (14) false throughout the class; changing it to blocks of exactly two vertices computes neighbor maximum one. The latter source is a disjoint union of edges under the same adjacency definition.

These finite checks validate the implementation on the stated cases. The proofs of Theorems 1–3 establish the claims for arbitrary source sizes; the tests are not substituted for those proofs.

Run `python3 reproduce.py` and `python3 observation_design.py` from the extracted package directory. The computations use the Python standard library. `make_figure.py` regenerates the SVG; PNG regeneration additionally uses Inkscape when available.

## References

[1] J. W. Thatcher and J. B. Wright, *Generalized finite automata theory with an application to a decision problem of second-order logic*, Mathematical Systems Theory 2 (1968), 57–81. [IBM author publication record](https://research.ibm.com/publications/generalized-finite-automata-theory-with-an-application-to-a-decision-problem-of-second-order-logic).

[2] Bruno Courcelle, *Monadic second-order definable graph transductions: a survey*, Theoretical Computer Science 126 (1994), 53–75. [Author-hosted paper](https://www.labri.fr/perso/courcell/Textes1/MSOTrans(1994).pdf). Used for finite-copy interpretations and backward logical translation.

[3] Nils Klarlund and Anders Møller, *MONA Version 1.4 User Manual*, BRICS NS-01-1 (2001), especially the automaton–logic connection and the discussion of complexity. [Author/institution-hosted manual](https://www.brics.dk/NS/01/1/BRICS-NS-01-1.pdf).

[4] Benedikt Bollig and Dietrich Kuske, *An optimal construction of Hanf sentences*, Journal of Applied Logic 10 (2012), 179–186; preprint pp. 3–4 and Theorem 3.1. [Author preprint](https://arxiv.org/pdf/1105.5487).

[5] Supplied project baseline, Q166, *Formula-derived guards given an extension-type adapter*, resolution §2 and its compiler. [Referenced archive](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/docs/research/responses/pending/Q166-reproducible-02.zip). Retrieved and inspected for this response.
