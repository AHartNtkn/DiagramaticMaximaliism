# Q30 resolution: exact mark minimization is undecidable

## 1. Result and scope

The requested exact synthesis algorithm does not exist. The obstruction is computing the optimum at a prescribed mark budget, including when a finite solution and its definitions are already supplied.

For an input instance \(I\), write

\[
\mu(I)\in\mathbb N\cup\{\infty\}
\]

for its minimum number of unary MSO marks, with \(\mu(I)=\infty\) when no finite family works. Put

\[
\mathsf{Budget}_k=\{I:\mu(I)\le k\}.
\]

**Theorem 1.** For every fixed integer \(k\ge0\), \(\mathsf{Budget}_k\) is recursively enumerable complete (\(\Sigma^0_1\)-complete) under computable many-one reductions. Hardness holds on an effectively constructed family satisfying

\[
\mu(I)\in\{k,k+1\},
\]

with an explicit \((k+1)\)-mark solution supplied by the construction.

At \(k=0\), the family needs only:

- source symbols of ranks zero, one and two;
- a regular class of finite ordered source trees;
- visible unary letter predicates and one binary relation;
- a visible Gaifman graph of maximum degree two;
- one Boolean target;
- an explicit one-mark solution whose reader is \(\exists x\,M(x)\).

The binary visible relation is successor between consecutive terminal leaves. It is not the source child relation.

**Theorem 2.** If both the mark budget \(k\) and the maximum quantifier rank \(q\) of the FO readers are bounded, feasibility is decidable. On a positive input, the procedure constructs the readers and uniform parameter-free MSO definitions of the marks. It needs no bound on the size or quantifier rank of those MSO definitions.

Theorem 1 resolves the exact-synthesis specification negatively through its expressly permitted prescribed-budget alternative. It does **not** assert that the separate, weaker question \(\mu(I)<\infty\) is undecidable: every instance used for hardness is finitely feasible. Section 6 states precisely what is established about that weaker question.

## 2. Verification and the semidecision upper bound

Let \(K\) be the regular source class. Let \(V_1,\ldots,V_s\) have supplied source-MSO definitions \(\nu_1,\ldots,\nu_s\), and let targets \(R_1,\ldots,R_t\) have definitions \(\rho_1,\ldots,\rho_t\).

Given proposed unary definitions \(\alpha_1(x),\ldots,\alpha_k(x)\) and FO readers \(\psi_j(\bar x_j)\), substitute the \(\nu_i\) and \(\alpha_\ell\) into the readers. Call the resulting source-MSO formulas \(\widehat\psi_j\). The proposal is correct exactly when the following source-tree language is empty:

\[
\left\{T\in K:
 T\models\bigvee_{j=1}^{t}\exists\bar x_j\,
 \neg\bigl(\widehat\psi_j(\bar x_j)\leftrightarrow
               \rho_j(\bar x_j)\bigr)
\right\}.
\]

For a Boolean target the tuple is empty and its existential prefix is omitted. The effective equivalence between tree MSO and finite tree automata, Boolean closure, and automaton emptiness decide this test. See [2, Sections 1.3, 1.7 and 3.3]. A nonempty counterexample language also provides a finite tree and a disagreeing tuple.

Enumerating all proposed definitions and readers with exactly \(k\) predicate names therefore semidecides \(\mathsf{Budget}_k\). “At most \(k\)” is equivalent: unused predicates may be defined as false. This proves the recursively enumerable upper bound in Theorem 1.

## 3. Undecidability at budget zero

### 3.1 The established source problem

For a nonempty word \(w=a_1\cdots a_n\), let \(W(w)\) have domain \(\{1,\ldots,n\}\), predicates \(P_a\) for letters, and directed successor

\[
S(p,q)\quad\Longleftrightarrow\quad q=p+1.
\]

Place, van Rooijen and Zeitoun prove the following result [1, Theorem 7.3]: from a deterministic Turing machine \(A\), one can effectively construct context-free languages \(L_+,L_-\) such that

\[
A\text{ halts on empty input}
\quad\Longleftrightarrow\quad
\exists\sigma\in\mathrm{FO}(P_a,S)\;
\begin{cases}
W(w)\models\sigma&\text{for every }w\in L_+,\\
W(w)\not\models\sigma&\text{for every }w\in L_-.
\end{cases}
\tag{1}
\]

Their theorem is stated for locally threshold testable separators; the same paper identifies that class with FO over letter predicates and successor, without the order relation. The languages in its reduction consist of nonempty words. No arbitrary finite-graph input is used here.

We may ensure that the union of the languages is nonempty by adjoining a fresh one-letter word \(\diamond\) to \(L_+\). This preserves (1): a separator can be enlarged by the FO-definable singleton language \(\{\diamond\}\), and a separator for the enlarged pair separates the original pair after replacing the fresh letter predicate by false. The fresh letter does not appear in \(L_-\).

### 3.2 Effective regular source trees

Convert the two grammars to Chomsky normal form, using only productions

\[
A\to BC\qquad\text{or}\qquad A\to a.
\]

There are no empty-word productions. Rename their nonterminals and production symbols disjointly.

For each binary production introduce a rank-two source symbol; for each terminal production introduce a rank-zero source symbol. Introduce two further rank-one symbols \(r_+,r_-\). A source tree is

\[
r_i(t),\qquad i\in\{+,-\},
\]

where \(t\) is a production-labelled derivation tree from the start nonterminal of grammar \(i\).

Here is an explicit recognizing bottom-up automaton. It has a state \(q_{i,A}\) for each nonterminal and a final state \(q_{\mathrm{acc}}\). Its transitions are

\[
\begin{aligned}
f_{i,A\to a}&\longrightarrow q_{i,A},\\
f_{i,A\to BC}(q_{i,B},q_{i,C})&\longrightarrow q_{i,A},\\
r_i(q_{i,S_i})&\longrightarrow q_{\mathrm{acc}},
\end{aligned}
\]

where \(S_i\) is the start nonterminal. There are no other transitions, and only \(q_{\mathrm{acc}}\) is accepting. In particular, a tag cannot appear in a proper derivation subtree. This constructs a regular tree class \(K\) effectively.

### 3.3 The visible signature and target

Expose \(P_a(x)\) precisely at a leaf whose terminal production emits \(a\). Thus \(P_a\) is a finite disjunction of rank-zero source labels. Put

\[
\operatorname{Leaf}(x):=\bigvee_a P_a(x).
\]

Also expose successor between consecutive leaves in left-to-right order. For completeness, all formulas needed to define it in source MSO can be given explicitly. Write \(C=C_1\lor C_2\) for source child adjacency. Define reflexive descent by

\[
\operatorname{Down}(u,v):=
\forall X\left[
 \left(X(u)\land
 \forall p\forall q\bigl((X(p)\land C(p,q))\to X(q)\bigr)\right)
 \to X(v)
\right].
\]

The source tree satisfies \(\operatorname{Down}(u,v)\) exactly when \(v=u\) or \(v\) is a descendant of \(u\): every downward-closed set containing \(u\) must include each descendant, and the set of descendants itself witnesses the converse.

For leaves, define

\[
\begin{aligned}
\operatorname{Before}(x,y):={}&
\operatorname{Leaf}(x)\land\operatorname{Leaf}(y)\land\\
&\exists z\exists l\exists r\,
\bigl(C_1(z,l)\land C_2(z,r)\land
      \operatorname{Down}(l,x)\land\operatorname{Down}(r,y)\bigr).
\end{aligned}
\]

Two leaves satisfy this formula exactly when their first differing child choices are left and right, respectively. Now expose

\[
S(x,y):=\operatorname{Before}(x,y)\land
\neg\exists z\,
 \bigl(\operatorname{Before}(x,z)\land\operatorname{Before}(z,y)\bigr).
\]

The reader sees equality, the \(P_a\), and \(S\). The source child predicates, production labels and tags are not visible.

The sole target is the Boolean observation

\[
\beta:=\exists x\,\operatorname{label}_{r_+}(x).
\tag{2}
\]

Every node of the source tree remains in the reader's domain.

### 3.4 Accounting for every internal node

Suppose the yield of \(t\) is \(w\), with \(|w|=n\ge1\). Its derivation tree has \(n\) terminal leaves and \(n-1\) binary-production nodes. The latter identity follows by counting edges: if there are \(b\) binary nodes, then \(2b=b+n-1\).

The tag adds one more node. Consequently the visible domain has:

- \(n\) nodes forming the labelled successor word \(W(w)\);
- exactly \(n\) further nodes with no visible unary labels or binary incidences.

Call this visible structure \(D(w)\). It depends up to isomorphism only on \(w\), irrespective of the parse or its grammar tag. All internal nodes remain available to FO quantifiers; they have not been discarded.

For the following translation proof, \(D(w)\) is isomorphic to the structure with domain

\[
\{0,1\}\times\{1,\ldots,n\},
\]

where copy zero has the word predicates and successor, while copy one has neither. These pairs describe an isomorphism used in the proof. The actual source input is the tree already constructed.

### 3.5 Exact correspondence with word separation

If \(\sigma\) separates \(L_+\) from \(L_-\), restrict each of its quantifiers to \(\operatorname{Leaf}\). The resulting FO sentence on the visible signature defines (2) on every source tree. Hence zero marks suffice.

Conversely, suppose a zero-mark reader \(\chi\) defines (2). We translate it into word FO even though its quantifiers range over internal nodes as well as leaves.

Let \(e\) assign a copy index in \(\{0,1\}\) to every free variable. Define \(T_e\) on atomic formulas by

\[
\begin{aligned}
T_e(x=y)&=\begin{cases}x=y&e(x)=e(y),\\\bot&e(x)\ne e(y),\end{cases}\\
T_e(P_a(x))&=\begin{cases}P_a(x)&e(x)=0,\\\bot&e(x)=1,\end{cases}\\
T_e(S(x,y))&=\begin{cases}S(x,y)&e(x)=e(y)=0,\\\bot&\text{otherwise}.\end{cases}
\end{aligned}
\]

Commute the translation with Boolean connectives, and set

\[
T_e(\exists x\,\theta):=
\bigl(\exists x\,T_{e[x:=0]}(\theta)\bigr)
\lor
\bigl(\exists x\,T_{e[x:=1]}(\theta)\bigr).
\tag{3}
\]

Bound variables can first be renamed to avoid shadowing. Induction on formulas proves that this translation preserves satisfaction under the two-copy description. In particular,

\[
D(w)\models\chi
\quad\Longleftrightarrow\quad
W(w)\models T_{\varnothing}(\chi).
\]

Thus \(T_{\varnothing}(\chi)\) separates \(L_+\) from \(L_-\). We have proved

\[
\mu(I)=0
\quad\Longleftrightarrow\quad
L_+,L_-\text{ have an FO-successor separator}.
\tag{4}
\]

This equivalence also handles ambiguous grammars and any word belonging to both languages. In the latter case, the two tags give isomorphic visible structures with different target values, so no zero-mark reader exists.

### 3.6 A supplied one-mark witness

On every constructed instance, use

\[
M(x):=\operatorname{label}_{r_+}(x),
\qquad
\psi:=\exists x\,M(x).
\tag{5}
\]

This is a uniform parameter-free unary source formula and a correct FO reader. Equations (1), (4) and (5) give

\[
\mu(I_A)=
\begin{cases}
0,&A\text{ halts},\\
1,&A\text{ does not halt}.
\end{cases}
\tag{6}
\]

Together with Section 2, this proves \(\Sigma^0_1\)-completeness at budget zero. It also rules out an optimizer that is required to terminate only on finitely feasible inputs: all inputs in (6) are finitely feasible, with the witness (5) known in advance.

## 4. The exact gap at every prescribed budget

Fix \(k\ge0\) and put \(m=2^k\). Start with a nonempty source class from Section 3.

### 4.1 An allowed source-tree expansion

Replace each source node labelled \(f\) by a chain of exactly \(m\) nodes, with roles \(0,\ldots,m-1\). For \(d<m-1\), the label \((d,f)\) has rank one. The last label \((m-1,f)\) has the original rank of \(f\), and its ordered children are the role-zero nodes of the expanded original children.

The resulting class is regular. A finite tree automaton checks the role sequence and the repeated \(f\), simulates an original transition at role \(m-1\), and forwards the resulting state along the chain to role zero. The source root has role zero. Maximum source rank remains two.

Let \(p(x)\) denote the role-zero node of the chain to which \(x\) belongs. This notation abbreviates a definable relation, not a new function in the reader's signature. For fixed \(m\), \(p(x)=u\) is expressed by saying that \(u\) has role zero and \(x\) is reached from \(u\) by fewer than \(m\) downward child steps. It is unique: consecutive role-zero nodes on a downward source path are exactly \(m\) edges apart.

Original source labels are read at role-zero nodes. The original \(i\)-th child relation is obtained by following \(m-1\) chain edges and then child \(i\). Restricting original node and set quantifiers to role-zero nodes therefore gives an effective MSO translation of every original source formula.

Expose the binary relation

\[
E(x,y)\quad\Longleftrightarrow\quad p(x)=p(y),
\]

and, for each original visible relation \(V\), its lift

\[
V^{\uparrow}(x_1,\ldots,x_a)
\quad\Longleftrightarrow\quad
V(p(x_1),\ldots,p(x_a)).
\]

These are source-MSO formulas. Every expanded source node remains a reader-domain node.

Retain the original Boolean target, translated to role-zero nodes. Add \(k\) unary targets \(U_1,\ldots,U_k\), where \(U_j(x)\) is bit \(j\) of the role of \(x\). Each \(E\)-class consequently realizes all \(2^k\) distinct target-bit vectors exactly once.

### 4.2 Why the first \(k\) marks cannot convey the Boolean answer

Take any successful solution using at most \(k\) marks, padding with false marks if necessary. Suppose distinct \(x,y\) in the same \(E\)-class have identical mark-bit vectors. Transposing \(x,y\) and fixing every other node preserves equality, \(E\), every lifted visible relation, and every mark. It is therefore an automorphism of the structure seen by the reader.

But the roles of \(x,y\) differ, so at least one target \(U_j\) distinguishes them. No FO unary formula can distinguish elements exchanged by an automorphism. This contradicts correctness. Hence all \(m=2^k\) mark vectors appear exactly once in every \(E\)-class.

Let \(D\) be the original unmarked visible structure. Irrespective of how the successful marks were defined, the marked expanded structure is now isomorphic to the canonical structure on

\[
\operatorname{dom}(D)\times\{0,1\}^k,
\]

with

\[
\begin{aligned}
E((u,b),(v,c))&\Longleftrightarrow u=v,\\
V^{\uparrow}((u_1,b_1),\ldots,(u_a,b_a))
 &\Longleftrightarrow V(u_1,\ldots,u_a),\\
M_j(u,b)&\Longleftrightarrow b_j=1.
\end{aligned}
\]

The isomorphism sends a node to its original node and its actual mark-bit vector. In particular, choosing different permutations of mark vectors within individual chains conveys no additional isomorphism-invariant information to the reader.

An FO Boolean reader on this canonical structure translates to an FO sentence on \(D\) by the same finite-copy induction as (3), now splitting each quantifier over \(2^k\) bit vectors. Equality checks both coordinates; \(E\) checks the original-node coordinates; mark atoms become Boolean constants; lifted relation atoms become original relation atoms. Thus a successful \(k\)-mark solution implies an original zero-mark reader.

### 4.3 Matching upper bounds

If the original Boolean target has a zero-mark reader, choose \(M_j:=U_j\). Read each \(U_j\) by the atom \(M_j(x)\). Lift the original Boolean reader by replacing equality with \(E\), each visible relation with its lift, and leaving quantification unrestricted. All \(E\)-classes are nonempty, so induction proves this lifted reader correct.

Irrespective of the original zero-mark answer, \(k+1\) marks suffice: use the \(k\) role-bit marks and one extra mark on the role-zero node corresponding to the original positive tag. Its existential closure reads the Boolean target.

Since the source class is nonempty, the automorphism argument also rules out fewer than \(k\) marks. We obtain an effective instance \(J_{A,k}\) satisfying

\[
\mu(J_{A,k})=
\begin{cases}
k,&A\text{ halts},\\
k+1,&A\text{ does not halt}.
\end{cases}
\tag{7}
\]

For \(k=0\), each chain has one node and \(E\) is equality. This completes Theorem 1 for every prescribed budget.

## 5. Exact synthesis with bounded reader quantifier rank

### 5.1 Deciding and synthesizing marks for fixed readers

Fix \(k\) and a family of FO readers \(\psi_j\) using unary predicate names \(M_1,\ldots,M_k\). Treat those predicates temporarily as set variables \(X_1,\ldots,X_k\). Substitute only the supplied visible definitions. The assertion that this assignment makes all readers correct on all node tuples is the MSO formula

\[
\operatorname{Good}(\bar X):=
\bigwedge_j\forall\bar x_j\,
\left(\widehat\psi_j(\bar x_j;\bar X)
      \leftrightarrow\rho_j(\bar x_j)\right).
\tag{8}
\]

Tree automata decide whether

\[
\forall T\in K\quad T\models\exists X_1\cdots\exists X_k\,
\operatorname{Good}(\bar X).
\tag{9}
\]

Indeed, test emptiness of \(K\) intersected with the MSO language defined by \(\neg\exists\bar X\,\operatorname{Good}(\bar X)\).

Condition (9) allows a different arbitrary successful assignment on each tree. In this input class that is sufficient to construct uniform parameter-free MSO definitions.

To prove this, let \(\prec\) be source preorder on all nodes: an ancestor precedes its proper descendants, and otherwise the first differing ordered-child indices determine the order. It is MSO-definable using the descent formula and a finite disjunction over ordered child indices.

Lexicographically order tuples of sets by node preorder, then by the fixed mark index, taking \(0<1\). Explicitly, \(\bar X<_{\mathrm{lex}}\bar Y\) means

\[
\bigvee_{i=1}^{k}\exists x\left[
 \neg X_i(x)\land Y_i(x)
 \land\bigwedge_{j<i}(X_j(x)\leftrightarrow Y_j(x))
 \land\forall y\left(y\prec x\to
       \bigwedge_{j=1}^{k}(X_j(y)\leftrightarrow Y_j(y))\right)
\right].
\tag{10}
\]

Define

\[
\operatorname{MinGood}(\bar X):=
\operatorname{Good}(\bar X)\land
\neg\exists\bar Y\,
\bigl(\operatorname{Good}(\bar Y)
       \land\bar Y<_{\mathrm{lex}}\bar X\bigr).
\]

On each finite tree satisfying (9), the finite nonempty set of successful assignments has a unique lexicographically least member. Therefore

\[
\alpha_i(x):=
\exists X_1\cdots\exists X_k\,
\bigl(\operatorname{MinGood}(\bar X)\land X_i(x)\bigr)
\tag{11}
\]

defines its \(i\)-th mark uniformly. The only free variable in (11) is \(x\). All uses of source order, labels and children are in the definitions of the marks; they are not added to the visible signature.

Necessity of (9) is immediate from any valid marking. Thus (9) is an exact decision procedure for the existence of marks for the fixed readers, and (11) supplies the definitions. At \(k=0\), there is one empty tuple of assignments and the procedure reduces to checking the supplied readers directly.

### 5.2 A finite search over readers

For a finite relational signature, fixed free-variable list and fixed quantifier rank \(q\), an effective finite list of FO formulas represents all formulas of rank at most \(q\), up to logical equivalence.

Here is a direct construction. At rank zero, list every Boolean function of the finitely many atomic formulas on the allowed free variables, including truth and falsity. At rank \(q+1\), take every Boolean function of those atoms and of the formulas \(\exists y\,\theta\), where \(\theta\) runs through the finite rank-\(q\) list with one additional available free variable. Rename bound variables as needed. Structural induction on formulas proves completeness of these lists; logically redundant entries need not be detected or removed.

Build such a list for each target arity in the signature extended by \(k\) marks. Enumerate the finite Cartesian product of reader choices. Test each choice by (9). If one succeeds, return its readers together with (11); if all fail, no solution with that \(k,q\) exists. A free variable omitted by a representative can be restored by conjoining its reflexive equality, without changing truth or quantifier rank. This proves Theorem 2.

If a maximum budget \(b\) and rank bound \(q\) are both supplied, running this decision procedure for \(k=0,\ldots,b\) in order returns the minimum mark count **among readers of rank at most \(q\)**, or certifies that no such solution uses at most \(b\) marks. This restricted minimum is not asserted to equal the unrestricted minimum.

## 6. What the computability results do and do not imply

The following distinctions are part of the result.

| Task | Established result |
|---|---|
| Verify supplied MSO marks and FO readers | Decidable by tree automata; Section 2 |
| Decide whether marks exist for a fixed FO reader family | Decidable, with uniform mark synthesis; Section 5.1 |
| Decide feasibility at bounded \(k\) and bounded reader rank \(q\) | Decidable, with witnesses; Section 5.2 |
| Decide feasibility at any prescribed \(k\), with reader rank unrestricted | \(\Sigma^0_1\)-complete; Theorem 1 |
| Compute the unrestricted minimum under a finite-feasibility promise | Uncomputable, even with a supplied solution using at most one mark more than the optimum |
| Find some finite solution when one exists | Semidecidable by enumerating \((k,q)\) and using Theorem 2 |
| Decide the standalone condition \(\mu(I)<\infty\) on every input | Not decided by the hardness reduction; its instances all satisfy this condition |

In particular, there is no computable bound on the reader quantifier rank sufficient for every positive instance at a prescribed budget. Such a bound, together with Theorem 2, would decide \(\mathsf{Budget}_k\).

Nor can a general minimum-certification method be obtained merely by finding a solution and continuing to search smaller budgets: the zero-versus-one instances already make the required stopping decision uncomputable.

The distinction from a finite menu over aligned regular words is concrete. The source derivation trees here form a regular **tree** language, while their visible terminal words range over context-free languages. Erasing the derivation incidences from visibility changes the definability problem to separation of those languages. The retained internal nodes do not rescue decidability, because Section 3.5 translates all quantification over them back to word FO. Indeed, the zero-versus-one reduction already supplies a one-element menu: deciding whether that known mark is necessary is undecidable. Its difficulty does not depend on searching an infinite space of potential mark definitions.

## 7. Verification of the three controls

The locality arguments below use the finite bounded-degree Hanf theorem: for every FO quantifier rank and degree bound, some neighborhood radius and counting threshold suffice to determine truth of sentences of that rank. Equal counts of every rooted neighborhood type are stronger than the required threshold agreement. See [3, Theorem 4.3 and Corollary 4.4]. We use closed graph-distance balls: the cited theorem's open ball of integer radius \(d\) is the closed ball of radius \(d-1\). A larger closed radius also suffices, since the smaller neighborhood types are obtained by restriction.

### 7.1 Path-length parity: exactly one mark

Let length mean the number of nodes of a nonempty directed successor path. Put \(\operatorname{Root}(r):=\neg\exists u\,C(u,r)\) and \(\operatorname{Last}(t):=\neg\exists v\,C(t,v)\). Its evenness is defined by the source-MSO formula

\[
\operatorname{Even}:=\exists X\exists r\exists t\left[
\operatorname{Root}(r)\land\operatorname{Last}(t)\land X(r)\land\neg X(t)
\land\forall u\forall v\bigl(C(u,v)\to(X(u)\leftrightarrow\neg X(v))\bigr)
\right].
\]

The alternating set includes precisely the odd-indexed nodes when the root has index one; its exclusion of the last node is equivalent to even node count.

If \(\operatorname{Even}\) is that Boolean formula, set

\[
M(x):=\operatorname{Root}(x)\land\operatorname{Even}.
\]

The reader \(\exists x\,M(x)\) works.

For the lower bound, fix any zero-mark FO sentence. Obtain a closed-ball radius \(r\ge1\) and threshold \(h\) from Hanf locality. Choose consecutive lengths \(n,n+1\) with \(n>2r+h\). Their boundary neighborhood types have identical counts; their single interior neighborhood type has at least \(h\) centers in both paths. The sentence has the same truth value on the two paths, although their parities differ. Hence the optimum is one. If length instead means the number of edges, complementing node parity gives the same optimum.

### 7.2 Already visible ancestor: zero marks

If strict ancestor is a supplied visible relation \(A(x,y)\), its reader is simply \(A(x,y)\). The minimum is zero.

### 7.3 Ancestor from child-only paths: no finite marking

Suppose \(k\) marks and an FO formula \(\varphi(x,y)\) recover strict ancestor from directed successor on every path. The following argument permits an arbitrary assignment of the \(k\) bits to each node of each path, so it also applies to MSO-defined marks.

Add two temporary unary names \(X,Y\) for the tested positions and consider the sentence

\[
\chi:=\exists x\exists y\,
\bigl(X(x)\land Y(y)\land\varphi(x,y)\bigr).
\]

Let \(r\ge1\) be a locality radius for \(\chi\) on degree-two structures. An interior radius-\(2r\) neighborhood is determined by its directed sequence of \(4r+1\) mark vectors, with at most

\[
(2^k)^{4r+1}
\]

possible sequences. Choose a path long enough to have more than this many candidate centers, each at distance at least \(2r\) from both endpoints, with consecutive candidate centers more than \(4r+2\) apart. Pigeonhole gives positions \(a<b\) with identical radius-\(2r\) marked sequences and \(b-a>4r+2\).

Compare two expansions of this same marked path:

\[
\mathcal A:\ X=\{a\},\ Y=\{b\},
\qquad
\mathcal B:\ X=\{b\},\ Y=\{a\}.
\]

Their counts of every rooted radius-\(r\) neighborhood type agree exactly. To see this, match a center \(a+d\) in \(\mathcal A\) with \(b+d\) in \(\mathcal B\) for \(|d|\le r\), and match \(b+d\) with \(a+d\). Their full radius-\(r\) neighborhoods lie within the equal radius-\(2r\) marked sequences. The singleton predicates also match after this exchange. Match every other center with itself; its radius-\(r\) ball sees neither singleton. The two sets of exchanged centers are disjoint by the chosen spacing.

Hanf locality now gives

\[
\mathcal A\models\chi\quad\Longleftrightarrow\quad
\mathcal B\models\chi,
\]

so \(\varphi(a,b)\) and \(\varphi(b,a)\) agree. Strict ancestor is true for the first pair and false for the second. This contradiction proves \(\mu=\infty\).

## 8. Resolution of the requested synthesis objective

The requested output requires both recognizing finite feasibility and returning the unrestricted minimum with definitions and readers. Equations (6) and (7) prove that no algorithm can meet that specification, even on a promised feasible subclass where an explicit solution is already known.

The obstruction is exact optimality at every prescribed budget. It is established within the stated regular-tree/MSO input class, preserves every source node in the reader's domain, permits no hidden visible access to source labels or child relations, and uses only uniform parameter-free unary mark definitions. The three controls have their required values: one, zero, and infinity.

## References

1. Thomas Place, Lorijn van Rooijen and Marc Zeitoun. **On Separation by Locally Testable and Locally Threshold Testable Languages.** *Logical Methods in Computer Science* 10(3:24), 2014. See page 2 for \(\mathrm{FO}(+1)=\mathrm{LTT}\), and Theorem 7.3, pages 24–26, for the reduction from halting to separation of context-free languages. [Paper](https://lmcs.episciences.org/1163/pdf). DOI: [10.2168/LMCS-10(3:24)2014](https://doi.org/10.2168/LMCS-10(3:24)2014).

2. Hubert Comon, Max Dauchet, Rémi Gilleron, Florent Jacquemard, Denis Lugiez, Sophie Tison and Marc Tommasi. **Tree Automata Techniques and Applications**, October 14, 1999 edition. Sections 1.3 and 1.7 give closure and decision procedures; Section 3.3 gives the effective MSO/automata correspondence. [Accessible copy](https://www.eecs.harvard.edu/~shieber/Projects/Transducers/Papers/comon-tata.pdf). The construction in Section 3 above also supplies its own source-class automaton explicitly.

3. Ronald Fagin, Larry J. Stockmeyer and Moshe Y. Vardi. **On Monadic NP vs Monadic co-NP.** *Information and Computation* 120(1), 78–92, 1995. Theorem 4.3 and Corollary 4.4, pages 83–84, give the finite Hanf locality statements used in Section 7. [Paper](https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-infcom95.pdf).
