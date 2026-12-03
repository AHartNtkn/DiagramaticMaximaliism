# Q130 — A diagram convention derived across finite lattice models

**Status: resolved for the stated fragment.** The subject is the category of all finite bounded lattices and all homomorphisms preserving meet, join, bottom, and top. The construction derives the meanings of the marks, a minimum vocabulary for a specified reader, the complete minimum rule set for a specified one-round inference device, and translations along every allowed map. Distributivity is exactly the condition for replacing closure-after-union by plain union. An executable compiler, an independently implemented checker, generated diagrams, and reproducible counterexamples accompany this document.

The result is a synthesis theorem for a restricted device and reader. It makes no claim to select a best medium among arbitrary diagram languages. All optimality statements below identify their admissible designs and charged operations.

## 1. Subject, inputs, and judgments

A model is a nonempty finite lattice

\[
L=(|L|,\wedge,\vee,0,1).
\]

The one-element lattice, with \(0=1\), is permitted. The models defining the scope are **all** such lattices. They are specified by the lattice laws and finiteness, not by a list of examples. The chains \(C_n\), for every \(n\geq1\), establish that the class has arbitrarily large instances.

An instance is supplied as a Boolean matrix for \(x\leq y\), with finite element indices. The compiler checks reflexivity, antisymmetry, transitivity, bounds, and unique greatest lower and least upper bounds for every pair. Equivalently, meet/join tables can be converted to this input by \(x\leq y\iff x\wedge y=x\). Display labels are optional cosmetic names; element identity is the array index. The emitted certificate records both.

An allowed map \(f:L\to M\) is a function satisfying

\[
f(0)=0,\quad f(1)=1,\quad
f(x\wedge y)=f(x)\wedge f(y),\quad
f(x\vee y)=f(x)\vee f(y).
\]

Its source meaning is to carry lattice values and computations to another admissible model while preserving these operations. These maps include sublattice embeddings and quotient maps. Arbitrary monotone functions are excluded: the monotone function from the four-element Boolean lattice to \(C_2\) sending both atoms to \(1\) fails to preserve their meet.

The judgments of interest are values of finite lattice terms, equality and order between those values, membership of a displayed mark, and translation of these judgments along an allowed map. A positive equation or order judgment must be preserved. A distinction need not be preserved by a noninjective map.

The supplied source has **no proposed depiction, mark interpretation, or graphical rule list**. These are generated. The exhaustive small cases and fresh random instances in §13 test the implementation; they do not define or enlarge the theorem's scope.

## 2. Fixed device and reader; derived meanings

Fix the following generic device. A drawing has finitely many independently addressable binary marks. A state is a selection of marks. The reader can compare selections, form their intersection or union, and inspect finite AND gates with one conclusion. An AND gate reads all its input marks in the original selection and activates its conclusion when every input is selected. All gates in a round use that same original selection.

The synthesis requirements for an element drawing \(D:L\to\mathcal P(P)\) are:

\[
D\text{ is injective},\qquad D(0)=\varnothing,\qquad D(1)=P,
\qquad D(x\wedge y)=D(x)\cap D(y).
\tag{1}
\]

Thus the generic reading of meet is overlap. The positions \(P\), their individual meanings, the drawing of each element, and the rules for join are unknown. The first design objective is to minimize \(|P|\). This is a search over all possible mark truth tables satisfying (1), not a search restricted in advance to a named lattice embedding.

### Lemma 1 — Every permitted mark is a principal threshold

For a mark \(p\in P\), let

\[
F_p=\{x\in L:p\in D(x)\}.
\]

This set is nonempty because \(1\in F_p\), excludes \(0\), is upward closed, and is closed under meet. Upward closure follows because \(x\leq y\) gives \(D(x)=D(x)\cap D(y)\). Meet closure follows from (1). Since \(L\) is finite,

\[
t_p=\bigwedge F_p\in F_p,
\qquad
p\in D(x)\iff t_p\leq x,
\qquad t_p\ne0.
\tag{2}
\]

Consequently the semantics of every possible mark have been derived: a selected mark tests a nonzero principal threshold. Two marks with the same threshold repeat the same truth table.

### Lemma 2 — The unique minimum vocabulary is forced

Write

\[
J(L)=\{j\ne0:j=a\vee b\Longrightarrow j=a\text{ or }j=b\}.
\]

For \(j\in J(L)\), the join of all elements strictly below \(j\) is strictly below \(j\). Otherwise a finite join of strictly smaller elements would equal \(j\), contradicting join-irreducibility by induction on the number of terms. Denote this join by \(j_*\). Every element strictly below \(j\) is below \(j_*\), so \(j_*\) is the unique lower cover of \(j\).

To distinguish \(j_*\) from \(j\), some threshold \(t\) must satisfy \(t\leq j\) and \(t\not\leq j_*\). If \(t<j\), then \(t\leq j_*\); hence \(t=j\). Every faithful drawing satisfying (1) therefore requires a mark whose threshold is each \(j\in J(L)\).

Conversely every \(x\in L\) is the join of the join-irreducibles below it. Prove this by induction on the number of elements below \(x\): bottom is the empty join; an irreducible is its own join; a nonzero reducible is \(a\vee b\) for two strictly smaller elements, to which induction applies. Therefore

\[
\eta_L(x)=\{j\in J(L):j\leq x\}
\tag{3}
\]

is injective and satisfies (1).

**Conclusion:** the minimum number of marks is exactly \(|J(L)|\). Every minimum drawing has exactly these truth tables, up to renaming the marks. This is an optimality statement about all faithful Boolean drawings satisfying (1), including ones whose mark meanings were initially unknown.

## 3. Synthesize the graphical rules

A raw selection \(A\subseteq J(L)\) denotes \(\bigvee A\). Define

\[
c_L(A)=\eta_L\!\left(\bigvee A\right).
\tag{4}
\]

This map is extensive and monotone. The join-generation lemma gives
\(\bigvee\eta_L(x)=x\); hence \(c_L(c_L(A))=c_L(A)\). A **legal state** is a selection fixed by \(c_L\). The legal states are precisely the selections in (3).

A raw selection and a legal state have different readings. A raw selection is an instruction to join its indicated source elements. Once closed, membership and nonmembership of every mark correctly describe the resulting element. Unselected marks in an unclosed instruction must not be read as false predicates of that resulting element.

Generate the finite set

\[
\Sigma_L=\left\{A\Rightarrow j:
\begin{array}{l}
j\notin A,\quad j\leq\bigvee A,\\
j\not\leq\bigvee B\text{ for every }B\subsetneq A
\end{array}\right\}.
\tag{5}
\]

Each generated rule is drawn as an AND gate from its premise marks to one conclusion mark. No empty premise is generated, since \(c_L(\varnothing)=\varnothing\). Unary gates record strict order between irreducibles. Larger gates record additional join consequences.

### Lemma 3 — One simultaneous round is exact

For every raw selection \(S\),

\[
c_L(S)=S\cup\{j:\text{some }(A\Rightarrow j)\in\Sigma_L
\text{ has }A\subseteq S\}.
\tag{6}
\]

Soundness follows from \(j\leq\bigvee A\leq\bigvee S\). Conversely, for \(j\in c_L(S)\setminus S\), choose a subset-minimal \(A\subseteq S\) with \(j\leq\bigvee A\). Its rule is in (5). This proves (6), including the claim that gates need not wait for the conclusions of other gates.

### Lemma 4 — This direct rule set is forced by the device

Consider any sound system of single-conclusion AND gates, on the same marks and with no auxiliary marks, that computes \(c_L\) in one simultaneous round. For a rule \(A\Rightarrow j\) in (5), run that system on input \(A\). It must activate \(j\), so it has a gate \(B\Rightarrow j\) with \(B\subseteq A\). Soundness gives \(j\leq\bigvee B\), and minimality of \(A\) forces \(B=A\).

Thus every admissible direct system includes every rule in (5). The generated system is the unique least such set of rules. It minimizes both gate count and total premise incidences among these direct single-conclusion systems. A smaller system may exist if newly inferred marks can be reused in later steps; that is a different reader and is not the claimed optimum.

The closure construction and the direct unit implication basis are established mathematics; [1, §§2,5–6] gives these constructions. Lemmas 1–4 explain why they solve the present synthesis objectives, rather than assuming their graphical meanings or rule list as input.

## 4. A usable generated language

The common vocabulary consists of mark tokens, selection, overlap, union, and an AND-to-conclusion gate. For every model the compiler emits the meanings of its tokens and the gates that are licensed there. The meaning of these token types and reader actions is fixed across the whole subject.

| Source operation or judgment | Direct reading of legal selections |
| --- | --- |
| \(0\) | Empty selection |
| \(1\) | All marks selected |
| \(x\wedge y\) | \(\eta_L(x)\cap\eta_L(y)\) |
| \(x\vee y\) | \(c_L(\eta_L(x)\cup\eta_L(y))\) |
| \(x\leq y\) | Inclusion of the two selections |
| \(x=y\) | Equality of the two selections |
| \(x\not\leq y\) | A mark selected at \(x\) and absent at \(y\) |
| Legal state | Every gate with selected premises has a selected conclusion |

The meet equation holds because \(j\leq x\wedge y\) exactly when \(j\leq x\) and \(j\leq y\). The join equation follows from join-generation. Inclusion reflects order because
\(x=\bigvee\eta_L(x)\). These arguments also prove the other rows.

A composite lattice term is evaluated by repeatedly applying the two displayed operations. Source tables are unnecessary for a reader who has the generated marks and gates. The program's `evaluate` implements all finite terms built from variables, zero, one, meet and join. Semantic equality in a supplied model is decided by comparing the resulting masks; this is not a procedure for deciding all possible unrelated theories.

Drawing positions and cosmetic names may change freely. An edge means incidence with a particular gate port; crossing edges add no incidence. Repeated graphical references labelled with the same mark ID test the same bit. They are not additional independently stored bits. The SVG renderer repeats these references in separate rule rows so that each gate is legible.

## 5. Transport, including non-isomorphic maps

For an allowed map \(f:L\to M\), derive a target bundle for each source mark:

\[
R_f[j]=\eta_M(f(j)).
\]

A source mark need not map to one target mark. Its image may be bottom, an irreducible, or a join of several irreducibles. Define the translation of a legal selection by

\[
T_f(S)=c_M\!\left(\bigcup_{j\in S}R_f[j]\right).
\tag{7}
\]

### Theorem 5 — The generated convention is natural

For every finite bounded lattice homomorphism and every source element,

\[
T_f(\eta_L(x))=\eta_M(f(x)).
\tag{8}
\]

Indeed, the target element denoted by the union of bundles is

\[
\bigvee_{j\leq x}\bigvee\eta_M(f(j))
=\bigvee_{j\leq x}f(j)
=f\!\left(\bigvee_{j\leq x}j\right)=f(x).
\]

The empty join uses preservation of bottom. Closing gives (8). Since \(\eta_L\) is a bijection onto the legal states,

\[
T_{\mathrm{id}_L}=\mathrm{id},\qquad
T_{g\circ f}=T_g\circ T_f.
\tag{9}
\]

The first identity holds on legal states. On arbitrary raw masks the corresponding normalization of the identity is \(c_L\), not the literal identity. One can alternatively quotient raw masks by equality of their joins; (7) then defines the same translation on equivalence classes.

Equation (8), together with operation preservation, proves

\[
T_f(S\cap U)=T_f(S)\cap T_f(U),
\quad
T_f(c_L(S\cup U))=c_M(T_f(S)\cup T_f(U)),
\tag{10}
\]

as well as preservation of empty and full selections. Induction on a lattice term \(t\) gives

\[
T_f(\llbracket t\rrbracket_L(\mathbf S))
=\llbracket t\rrbracket_M(T_f\mathbf S).
\tag{11}
\]

Thus term evaluation commutes with transport, and truth of an equality or order judgment is preserved in the forward direction. Strict inequality, disequality, and a particular separating mark may disappear. If \(f\) is injective, equality and order are also reflected: from \(f(x)\leq f(y)\), derive \(f(x\wedge y)=f(x)\), then \(x\wedge y=x\).

If source mark \(j\) is selected at \(x\), every mark in \(R_f[j]\) is selected at \(f(x)\), since \(f(j)\leq f(x)\). The converse may fail when \(f\) identifies values. Section 6 gives the exact truth condition for each named target mark.

This is more than running the same local depiction algorithm on several models. The generated state lattices and the maps (7) form a functor; the bijections \(\eta_L\) form a natural isomorphism from the source-value functor. The bare sets \(J(L)\) are not claimed to form a covariant functor with one-to-one mark destinations.

### Worked failure of unnormalized relation composition

Let \(B_2=\{0,u,v,1\}\) be the four-element Boolean lattice, and let \(M_3=\{0,a,b,c,1\}\) be the five-element diamond. Take the bounded embeddings

\[
C_2\xrightarrow{f}B_2\xrightarrow{g}M_3,
\qquad g(u)=a,\quad g(v)=b.
\]

The sole irreducible of \(C_2\) is its top. Its first bundle is \(\{u,v\}\). Ordinary relational composition produces \(\{a,b\}\), but the composite map sends top to top, whose correct selection is \(\{a,b,c\}\). The target rule \(\{a,b\}\Rightarrow c\) repairs the discrepancy. This proves that the closure in (7) cannot be omitted even when both maps are embeddings.

For merging, the coordinate projection \(B_2\to C_2\), with
\(0\mapsto0,u\mapsto1,v\mapsto0,1\mapsto1\), identifies the bottom and \(v\). The source distinction \(0<v\) and its separating mark disappear. All required equations still hold.

## 6. Synthesize exact local tests for transport

The forward bundle construction is not the only available reading. For every \(y\in M\), define

\[
h_f(y)=\bigwedge\{x\in L:y\leq f(x)\}.
\tag{12}
\]

The set being met is nonempty because it includes \(1\). Preservation of meets makes it meet-closed, so its meet is one of its members. Upward closure then proves the adjunction

\[
h_f(y)\leq x\quad\Longleftrightarrow\quad y\leq f(x).
\tag{13}
\]

This determines \(h_f\) uniquely. Applying (13) twice gives

\[
h_{g\circ f}=h_f\circ h_g.
\tag{14}
\]

For a target mark \(q\in J(M)\), a conjunction inspecting source marks \(A\subseteq J(L)\) has truth value

\[
A\subseteq\eta_L(x)\quad\Longleftrightarrow\quad\bigvee A\leq x.
\]

Combining this equivalence with (13) gives an exact synthesis criterion:

\[
\boxed{\text{The test “all marks in }A\text{ are selected” computes target bit }q
\text{ for every legal source state}\iff\bigvee A=h_f(q).}
\tag{15}
\]

For the left-to-right implication in (15), equality of the two predicates means equality of the principal upper sets of \(\bigvee A\) and \(h_f(q)\). Evaluating at each threshold gives both inequalities, hence equality.

The compiler enumerates all subset-minimal solutions of (15), and separately reports all solutions of minimum cardinality. It never treats these two notions of minimality as interchangeable. Since \(h_f(q)\) is a join of irreducibles, the enumeration always succeeds. Its minimum cardinality is the exact worst-case number of inspected marks required by an exact positive-conjunction reader for this query: on the full selection every conjunct must be read. This does not claim optimality among arbitrary adaptive algorithms or Boolean circuits.

The tests apply to legal source states. For a raw instruction first take \(c_L\); otherwise a different join decomposition of the same element can cause a false negative.

## 7. Symmetry and the absence of a distinguished choice

Embed the three-atom lattice \(M_3\) into the four-atom lattice
\(M_4=\{0,a,b,c,d,1\}\) by preserving \(0,1,a,b,c\). This is a bounded lattice homomorphism: any two distinct old atoms still meet at bottom and join at top.

For the new target mark \(d\), the only source element whose image is above \(d\) is top. Thus \(h_f(d)=1\). The shortest exact tests are precisely

\[
\{a,b\},\qquad\{a,c\},\qquad\{b,c\}.
\tag{16}
\]

Every pair joins to top. No singleton does. On every legal source selection each one of the three tests separately decides whether target mark \(d\) is selected.

Permute \(a,b,c\) in both lattices and fix \(d\) in the target. These source and target automorphisms commute with the inclusion. They permute the three pairs in (16); no pair is fixed by all of them. Therefore no procedure invariant under isomorphisms of this map can choose one of its shortest tests as distinguished. The invariant output is the entire family of three alternatives. That is what `compile_map` returns and the generated diagram displays.

A supplied total order on the source marks selects one: sort each shortest test by that order and choose the lexicographically first resulting list. This choice is invariant under relabellings that also transport the supplied order. An arbitrary array-index order is available for storage, but does not establish a source-invariant preference.

The same issue applies to a distinguished individual mark. The two atoms of \(B_2\) are exchanged by an automorphism, so neither is naturally distinguished. Both remain available. Its irreducible order has exactly two linear extensions, also exchanged by that automorphism. An externally supplied ordering selects one. The common language requires neither a selected atom nor a selected linear extension.

More generally, if isomorphisms \(\alpha:L\to L'\) and \(\beta:M\to M'\) satisfy \(f'\alpha=\beta f\), then
\(h_{f'}\beta=\alpha h_f\). Consequently \(A\mapsto\alpha[A]\) bijects the exact, subset-minimal, and minimum-cardinality tests for the corresponding target marks. The output families, rather than arbitrary chosen members, respect source symmetry.

## 8. The stronger reading: distributive models

### Theorem 6 — Exact specialization criterion

For a finite lattice \(L\), the following are equivalent:

1. \(L\) is distributive.
2. Every \(j\in J(L)\) is join-prime: \(j\leq x\vee y\) implies \(j\leq x\) or \(j\leq y\).
3. \(c_L(A)=\mathord\downarrow A\cap J(L)\) for every \(A\subseteq J(L)\).
4. Every generated rule in (5) has a one-mark premise, or no rules are needed.
5. The union of any two legal selections is legal; equivalently \(\eta_L(x\vee y)=\eta_L(x)\cup\eta_L(y)\).

**Proof.** If distributivity holds and \(j\leq x\vee y\), then
\(j=(j\wedge x)\vee(j\wedge y)\). Join-irreducibility implies one of these two meets equals \(j\), proving (2). Induction on the length of a finite join gives (3). If (3) holds, every nontrivial minimal implication has a singleton premise, giving (4). Under (4), every inferred mark lies below an original selected mark, so (3) follows. In particular unions of legal down-sets remain legal, proving (5). Under (5), both source operations are faithfully interpreted as set intersection and set union. Set distributivity, followed by injectivity of \(\eta_L\), proves source distributivity. This completes all implications. ∎

In this case the legal selections are exactly the order ideals of \(J(L)\). This is the finite distributive representation theorem; [2] supplies a machine-checked formalization of that established theorem. The proof above also identifies the exact permission needed by this generated reader.

The compiler decides the condition and returns an explicit triple when it fails. It tests join-primality of every irreducible. If \(j\leq x\vee y\) but \(j\not\leq x,y\), then

\[
j\wedge(x\vee y)=j,
\qquad (j\wedge x)\vee(j\wedge y)<j,
\]

because both meets are strictly below the join-irreducible \(j\). Thus \((j,x,y)\) is a checkable counterexample to distributivity, not merely a failure of a search heuristic.

### Stronger transport on the distributive subcategory

For distributive \(L,M\), \(h_f\) restricts to an order-preserving function

\[
\lambda_f:J(M)\longrightarrow J(L).
\tag{17}
\]

To prove this, take \(q\in J(M)\). Its threshold \(h_f(q)\) is nonzero, since \(q\not\leq f(0)=0\). If \(h_f(q)\leq x\vee y\), then
\(q\leq f(x)\vee f(y)\). Primality of \(q\) implies \(h_f(q)\leq x\) or \(h_f(q)\leq y\). Hence \(h_f(q)\) is join-prime and therefore join-irreducible. Monotonicity follows directly from the adjunction.

Every target membership test now requires exactly one source mark:

\[
T_f(S)=\lambda_f^{-1}[S],\qquad
\lambda_{g\circ f}=\lambda_f\circ\lambda_g.
\tag{18}
\]

The map on mark tests goes in the opposite direction to the map on values. Inverse image preserves intersection and union. This direction reversal is essential; sending each source irreducible to a single target irreducible would be a different and false promise.

In fact, the argument that \(h_f(q)\) is an irreducible uses only join-primality of the particular target mark \(q\). Distributivity of the target alone therefore licenses the one-source-mark tests, even for a nondistributive source. Distributivity at both ends licenses plain-union readers at both ends.

## 9. Separating examples and information loss

For \(M_3\), the generated marks are \(a,b,c\), and the legal selections are

\[
\varnothing,\ \{a\},\ \{b\},\ \{c\},\ \{a,b,c\}.
\]

The three rules are

\[
\{a,b\}\Rightarrow c,\quad
\{a,c\}\Rightarrow b,\quad
\{b,c\}\Rightarrow a.
\]

Plain union would draw \(b\vee c\) as \(\{b,c\}\), incorrectly leaving \(a\) absent. Closing draws top. In source terms,
\(a\wedge(b\vee c)=a\), whereas \((a\wedge b)\vee(a\wedge c)=0\). Testing any collection of chains, even chains of unbounded size, cannot eliminate this counterexample from the declared subject of all finite lattices.

The irreducible orders of \(M_3\) and the eight-element Boolean lattice \(B_3\) are both three-element antichains. They therefore have the same unary implications: none. But \(\{a,b\}\) forces \(c\) in \(M_3\), and not in \(B_3\). Discarding the nonunary rules loses mathematical information; the order on marks does not reconstruct a general lattice's join.

There is also no universal bounded gate arity for the full subject with these marks and no auxiliary bits. For \(n\geq2\), put \(I=\{a_1,\ldots,a_n\}\), add \(d\), and take the family of all subsets of \(I\cup\{d\}\) except \(I\), ordered by inclusion. It is intersection-closed and includes the empty and full sets, so it is a finite lattice. Its join is union except that union equal to \(I\) must be enlarged to the full set. Each singleton is an atom; the singletons join-generate every element, so they are precisely its irreducibles.

The sole nontrivial minimal implication is

\[
I\Rightarrow d.
\]

Every proper subset of \(I\) is closed. No sound rule with a smaller premise can add a new mark when starting at \(I\); thus repeated firing of such smaller rules cannot repair the omission. This family proves unbounded necessary arity even for an iterative reader on the same marks. It has \(2^{n+1}-1\) source elements and is generated by `--family one-rule --size n`.

## 10. What is synthesized, and what is proved

**Synthesis theorem.** For every finite bounded lattice input and every allowed finite map, the terminating procedures in this package produce:

1. A minimum faithful Boolean vocabulary satisfying (1), uniquely determined up to renaming.
2. The unique least sound one-round single-conclusion rule system computing normalization on that vocabulary.
3. A drawing of every source value, a normalization of every fresh selection, and sound and complete readings of the stated operations and judgments.
4. Translations satisfying (8)–(11), with identity and composition proved for the entire category.
5. Every shortest exact positive-conjunction test for every target mark, with all equally short alternatives retained.
6. A decision and certificate for the plain-union specialization, and contravariant one-mark tests whenever both models are distributive.

Termination follows from finite source tables and finite subset enumeration. Correctness and restricted optimality follow from Lemmas 1–4 and Theorems 5–6. The one-element model emits zero marks, no rules, and one legal selection; all arguments include it.

These are design choices beyond invoking a named embedding theorem. The source and the specified reader force the mark truth tables; synthesis minimizes their number, derives every indispensable direct gate, selects the union specialization only when justified, and optimizes each map query. It also proves when a chosen optimum cannot respect the source symmetries. None of these choices is inferred by extrapolating from sample models.

## 11. Inspection cost and conversion cost

The charges here are explicit symbolic costs. They are not claims about human recognition time.

The table describes reader algorithms. The executable uses direct union for a distributive join and the certified one-mark tests for a distributive target. Its integer bit masks still incur the usual multiword costs; the per-bit lookup bound refers to a reader with addressed bits.

Let \(N=|L|\), \(k=|J(L)|\), \(r=|\Sigma_L|\), and
\(\ell=\sum_{A\Rightarrow j\in\Sigma_L}|A|\). Let \(W(k)=\lceil k/w\rceil\) machine words of \(w\) bits, with constant-size treatment of \(k=0\).

| Task | Charged work after preprocessing |
| --- | --- |
| Check a specified rule's premises in a state | At most \(|A|\) addressed mark inspections |
| Read one exact transported target bit using an optimum test | At most \(\min\{|A|:\bigvee A=h_f(q)\}\) addressed inspections; this is optimal among exact conjunction tests |
| Meet, equality, or order on masks | \(O(W(k))\) word operations |
| General join using the direct rules | Union plus one rule scan; \(O(k+\ell+r)\) elementary incidence work, or \(O((r+1)W(k))\) for the supplied mask implementation |
| Join of legal distributive selections | \(O(W(k))\) word operations; no gate scan |
| General forward transport | Union of at most \(k\) target bundles plus target closure |
| Distributive transport | One source-bit lookup per target mark via (18), plus writing the target mask |

For \(M_3\hookrightarrow M_4\), the invariant full threshold code for the new bit reads three marks. A supplied choice of any optimum in (16) reduces this to two. The compiler reports both the exact cost and the ambiguity. For every model, local gate firing needs no lattice-table search after synthesis.

The costs to obtain this reader must also be charged:

- The source order table has \(N^2\) Boolean entries. Deriving bounds and both operation tables is polynomial in \(N\); the independent checker uses direct extremum tests, with an \(O(N^4)\) elementary worst-case bound. The compiler uses integer bit masks for the order ideals.
- Computing the \(N\) element selections requires \(Nk\) threshold incidences. Store the optional source-to-mask and mask-to-source index if constant-number table lookups for source IDs are wanted. Without it, decoding a selection by joining its selected irreducibles takes at most \(k\) source join-table lookups.
- The general rule construction enumerates \(2^k\) masks. One subset-join table lookup per nonempty mask computes all their joins. Testing every possible conclusion and every single deletion costs at most \(O(k^2 2^k)\) mask tests; charge multiword mask operations separately. There are at most \(k2^{k-1}\) possible nontrivial single-conclusion rules when \(k\geq1\). No polynomial bound in the input size is claimed.
- Distributivity is checked from source operations before powerset enumeration. If it holds, the compiler emits exactly the unary implications \(\{p\}\Rightarrow q\) with \(q<p\) in \(J(L)\), avoiding the exponential rule search. The criterion is justified by Theorem 6.
- A map supplied as a table needs \(N\) target indices and \(O(N^2)\) pair checks once operation tables exist. Its column masks require \(k_Lk_M\) bits. Enumerating all exact local tests can require \(2^{k_L}\) candidates per target bit and exponential output. On a distributive source, each threshold has a unique subset-minimal generating set: the maximal irreducibles below it; the compiler uses this polynomial alternative. To justify it, primality forces each such maximal irreducible to equal a member of any generating set for the threshold, and those maxima themselves join to the threshold.

For a distributive model, the general and specialized state encodings are literally the same subsets of the same marks. A state therefore needs no recoding. The extra information authorizing the specialized reader is the source distributivity certificate, checked independently by the supplied program. The general metadata can be recovered from the order on irreducibles by emitting the strict-order unary rules. Keeping only cover arrows trades fewer stored arrows for repeated reachability or closure work; the complete direct unary list is used here.

Outside the distributive class, erasing nonunary rules is irreversible without retaining more source information, as \(M_3\) and \(B_3\) prove. A general model cannot be converted to the specialized interpretation while preserving both lattice operations merely by changing the layout. Faithful set intersection and union would imply source distributivity by Theorem 6.

## 12. Files and executable fresh instances

The package uses Python 3.10 or newer and the standard library. No server, package installation, or network connection is required.

| File | Purpose |
| --- | --- |
| `q130.py` | Model/map compiler, source generators, term evaluator, CLI |
| `check.py` | Independent order-based oracle and certificate checker |
| `render.py` | Exact static SVG drawings of languages and map tests |
| `test_q130.py` | Behavioral and boundary regression tests |
| `verify_all.py` | Replay tests, the finite audit, and all generated-file checks |
| `examples/` | Generated model certificates, map certificates, and SVG drawings |
| `verification.json` | Recorded independently checked counts |
| `README.md` | Commands and exact JSON conventions |

Run these commands in the extracted directory:

```sh
python3 -m unittest -v test_q130.py
python3 check.py exhaustive
python3 verify_all.py --out verification.json
python3 q130.py examples --out examples
python3 q130.py generate --family ideals --size 6 --seed 271828 --out fresh.json --svg fresh.svg
python3 check.py verify fresh.json
python3 q130.py generate --family one-rule --size 4 --out rule4.json --svg rule4.svg
python3 check.py verify rule4.json
python3 q130.py map examples/diamond3.json examples/diamond4.json --function '[0,1,2,3,5]' --out transport.json --svg transport.svg
python3 check.py map examples/diamond3.json examples/diamond4.json transport.json
```

`compile SOURCE.json --out RESULT.json --svg DRAWING.svg` accepts any user-supplied source satisfying §1. `generate` offers chains, Boolean lattices, height-two lattices, fresh seeded ideal lattices, and the unbounded-arity family. The ideal-lattice generator supplies only a semantic order table to the compiler; it does not supply the resulting marks or rules.

For a wide distributive example, use `generate --family chain --size 40`. The checker option `verify --no-subsets` avoids enumerating its \(2^{39}\) raw masks. It still checks the source laws, the full element correspondence, all element pairs, and the exact complete direct unary basis for a distributive model. On a nondistributive model that option omits the full arbitrary-mask/direct-basis check and must not be reported as that stronger check.

SVG labels include element indices so duplicate cosmetic labels cannot merge source identity. Large drawings explicitly report omitted rows and the count of rows in the full JSON. Such a partial SVG view is not a claim that the omitted rules are absent.

## 13. Independent verification and its limits

The `verify` and `map` commands do not import the compiler. The checker reconstructs meet and join by greatest/least-bound tests on the supplied order. It derives forced probes by comparing principal ideals differing in exactly one element. It computes semantic closure as the intersection of all semantic supersets of a raw mask. For map tests it compares truth vectors over all source values, rather than trusting the compiler's join-decomposition algorithm.

The exhaustive driver does import the compiler as the implementation under test. It enumerates every relation compatible with a fixed linear ordering, retains exactly the lattices, and examines every candidate function at the declared map size bound. Every finite poset admits a linear extension: repeatedly remove a minimal element, whose existence follows because a finite strict descent cannot continue indefinitely. Therefore these naturally labelled orders cover every isomorphism type at those sizes, with possible repeated types. They are not a count of unlabelled lattices.

The executed finite audit returned:

| Check | Count |
| --- | ---: |
| Naturally labelled lattice orders at sizes 1, 2, 3, 4, 5 | 1, 1, 1, 2, 7 |
| Total source orders through size 5 | 12 |
| Distributive source orders among them | 8 |
| Source element pairs checked | 221 |
| Raw and closed selections checked | 83 |
| Candidate functions between orders through size 4 | 1,444 |
| Bounded lattice homomorphisms among those functions | 60 |
| Noninjective / nonsurjective homomorphisms | 47 / 40 |
| Transported source elements | 213 |
| Identity selections | 14 |
| Composable pairs of audited homomorphisms | 904 |
| Source elements checked under composition | 3,280 |
| Contravariantly composed distributive target probes | 1,831 |
| Local test candidates checked by truth vectors | 712 |
| Composite-term valuations checked | 2,979 |
| Deliberately corrupted claims rejected | 6 |

The explicit \(C_2\to B_2\to M_3\) test detects one missing bit under raw relation composition. The \(M_3\to M_4\) test verifies all three optimum pairs and a cyclic automorphism moving every one of them. The independent oracle also checks claimed distributivity witnesses against the actual source operations. The final behavioral suite has 14 passing tests. The generated-file audit verifies eight model certificates, five map certificates, and 13 SVG documents. `verify_all.py` reproduces these counts.

These finite checks detect implementation errors. The proofs in §§2–8, rather than these counts, establish the claims at every finite size. No formal proof assistant is used for this package's entire synthesis theorem; the cited formalization concerns the classical distributive representation theorem.

## 14. Relation to the linked work

The pinned [Q31](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/archive/docs/research/addressed/Q31.md) starts with a fixed wiring language and asks for an interpretation realizing the joint equations of supplied models. Its unrestricted obstruction does not prevent the restricted terminating synthesis here.

The [planar proof engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/multistep_visual_proofs/README.md) synthesizes constructions from geometric premises, targets, and a constructor budget. The [indexed-family engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/parametric_families/README.md) verifies a supplied design across indices. The [scalar-table engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/diagram_calculus/README.md) derives gates and equations from one semiring table. These descriptions refer to their READMEs at commit `422b494`.

Here both the unknown mark meanings and the family-wide transport are synthesized. The additional obligations are met by the exact mark lower bound, the specified-reader gate optimum, the naturality equations, and the symmetry-sensitive local map tests. The mathematical ingredients are credited below; no priority claim is made for the classical constructions.

## 15. Completion ledger

| Requirement in Q130 | Resolution |
| --- | --- |
| Effective subject with arbitrarily large instances | All finite bounded lattices; decidable source validation; \(C_n\) for every \(n\) |
| Scope models versus theorem tests | Source laws in §1; explicitly bounded independent tests in §13 |
| Withhold local depictions, meanings and rules | Only the source order and generic device are inputs; §§2–3 derive them |
| Common vocabulary and fresh drawings | §4 and the executable source generators/SVG renderer |
| Direct reasoning throughout the family | Exact overlap, closure-join, equality, order, and local gate inference |
| Non-isomorphic transport | Explicit embeddings and projection; (7)–(11) |
| Identity, successive maps, distinctions that may merge | Theorem 5 and the projection counterexample |
| Names and free layout irrelevant | Index-based incidence semantics and isomorphism covariance |
| No invariant distinguished choice | Three transported-query optima and the two-atom symmetry; extra order specified |
| Stronger reading from a source hypothesis | Theorem 6: plain union exactly under distributivity |
| Failure without the hypothesis | \(M_3\), the raw-composition example, and rejected nonhomomorphism |
| Mathematical benefit and all conversion costs | Exact mark/query optima, local gate reasoning, and §11 |
| Synthesis beyond checking a supplied language | Unknown truth-table optimization, generated direct rules, optimized map tests |
| Executable fresh instances and independent checks | Complete Python programs, generated examples, and §13 |

There is no remaining obligation within this stated fragment.

## References

[1] K. Adaricheva, J. B. Nation, and R. Rand, *Ordered Direct Implicational Basis of a Finite Closure System*, arXiv:1110.5805, especially §§2, 5–6. [Primary paper](https://arxiv.org/abs/1110.5805). This supplies the established closure-on-irreducibles and direct-unit-basis context.

[2] Matthew Doty, *Birkhoff's Representation Theorem for Finite Distributive Lattices*, Archive of Formal Proofs, 2022. [Formal development](https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html). The page cites G. Birkhoff, *Rings of sets*, Duke Mathematical Journal 3(3), 443–454 (1937), [DOI](https://doi.org/10.1215/S0012-7094-37-00334-X).
