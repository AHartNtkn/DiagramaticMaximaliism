# Q30-request-02 — Complete resolution of finite marking existence

## 1. Result

**Theorem.** The existence predicate in Q30-request-02 is $\Sigma^0_1$-complete under computable many-one reductions. Consequently, there is no algorithm that always terminates and decides whether some finite family of uniform unary source-MSO marks permits FO readers for all the required relations.

The lower bound already holds with:

- a regular class of nonempty ordered source trees over a ranked alphabet of maximum rank three;
- one binary target;
- one unary visible predicate and finitely many binary visible predicates;
- every physical source node retained in the reader's domain.

The reduction can additionally be arranged so that each output instance either has a solution using at most two marks or has no solution using any finite number of marks. The impossibility argument allows the marks to be arbitrary subsets chosen independently on each finite tree.

The proof below addresses unbudgeted existence directly. Its negative instances admit no finite marking scheme. No inference from the prescribed-budget lower bound is needed.

## 2. Positive instances are computably enumerable

Enumerate all finite lists of unary source-MSO formulas and FO readers of the appropriate target arities. For each candidate, substitute the source-MSO definitions of the visible predicates and the proposed marks into the readers. The assertion that some reader disagrees with its target on some tuple is then a source-MSO sentence:

$$
\operatorname{Bad}:=
\bigvee_j \exists\bar x\,
\bigl(\widehat\varphi_j(\bar x)\mathbin{\oplus}R_j(\bar x)\bigr).
$$

For a sentence target, the displayed quantifier block is empty. The symbol $\oplus$ denotes exclusive disjunction.

Effectively translate this sentence to a tree automaton and test whether its language intersects $K$. Finite-tree MSO-to-automaton translation and automaton emptiness are effective [1, §§1.7 and 3.3]. Accept a candidate precisely when the intersection is empty. Thus the procedure eventually returns actual formulas and readers on every positive instance, and it never returns an incorrect witness.

This proves the $\Sigma^0_1$ upper bound. Sections 3–8 prove undecidability; Section 9 proves the matching many-one lower bound.

### Arbitrary colourings and uniform source-MSO marks

For fixed readers and a fixed number $k$ of mark predicates, the formula $\operatorname{Good}(\bar X)$ asserting correctness of all readers on all tuples is source-MSO. If every tree of $K$ has a successful arbitrary assignment to $\bar X$, it also has a unique lexicographically least successful assignment.

To make this selection explicit, use the source preorder $<_{\mathrm{pre}}$, which is source-MSO-definable from ancestry and the ordered child indices. Order the $k$ membership bits at each node by their predicate indices and use $0<1$. The formula

$$
\begin{aligned}
\operatorname{Less}(\bar Y,\bar X):=\exists z\,\Bigl[
 &\forall u\bigl(u<_{\mathrm{pre}}z\to
       \bigwedge_{i=1}^{k}(Y_i(u)\leftrightarrow X_i(u))\bigr)\\
 &\land\bigvee_{i=1}^{k}
   \bigl(\neg Y_i(z)\land X_i(z)\land
       \bigwedge_{j<i}(Y_j(z)\leftrightarrow X_j(z))\bigr)
\Bigr]
\end{aligned}
$$

defines that ordering. Put

$$
\begin{aligned}
\operatorname{MinGood}(\bar X)&:=
\operatorname{Good}(\bar X)\land
\neg\exists\bar Y\,
  (\operatorname{Good}(\bar Y)\land\operatorname{Less}(\bar Y,\bar X)),\\
\alpha_i(x)&:=
\exists\bar X\,(\operatorname{MinGood}(\bar X)\land X_i(x)).
\end{aligned}
$$

These are uniform parameter-free source-MSO marks. Finiteness of each source tree guarantees the minimum; for $k=0$ there is a single empty assignment. Thus arbitrary successful colourings for fixed finite readers and palette exist throughout $K$ exactly when such uniform marks exist. In particular, every negative instance proved in Section 9 also excludes arbitrary per-tree colourings for any fixed finite palette and reader.

## 3. Two context-free languages extracted from a machine

The construction starts from a deterministic blank-input machine $M$ with two halting outcomes, Accept and Reject. It may also diverge.

**Lemma 3.1.** One can effectively produce context-free grammars $G_+,G_-$ over a common finite alphabet $A$, generating only nonempty words, such that:

$$
M\text{ accepts}\ \Longrightarrow\
L(G_+)\text{ and }L(G_-)\text{ have an FO word separator},
$$

$$
M\text{ rejects}\ \Longrightarrow\
L(G_+)\cap L(G_-)\ne\varnothing.
$$

Here an FO word separator is a sentence on letter-labelled positions with strict linear order that accepts every word of the first language and rejects every word of the second. There is no required behavior when $M$ diverges.

**Proof.**

Use finite configuration encodings with a unique successor whenever the machine has not halted. For specificity, an encoding has left and right delimiters and a finite tape interval, exactly one cell of which is marked by the state and head position. Start from a fixed encoding $c_0$. At every simulated transition append a blank cell at both ends of the interval, then perform the machine transition. The new boundary cells ensure that either head movement is possible. Their tape symbols are blank, but one can receive the head/state marker when the head moves beyond the old interval. Halted configurations have no successor. The language of configuration encodings is regular. The successor relation consists of copying the tape except for a bounded local update at the head, together with the two prescribed new boundary blanks. It is checked by a finite-state comparison of the two tapes with this bounded displacement.

Write $\widehat c_i=c_i$ for even $i$ and $\widehat c_i=c_i^{\mathrm{rev}}$ for odd $i$. Use separator symbols $\#$ and $\$$ absent from configuration encodings. Histories have the form

$$
\widehat c_0\#\widehat c_1\#\cdots\#\widehat c_n\$,
\qquad n\ge0.
$$

Require, in both languages, that the first configuration is the fixed initial one and that the last configuration has state Reject. In $L_0$ require

$$
c_i\longrightarrow_M c_{i+1}
\quad\text{for every even }i<n;
$$

in $L_1$ impose this requirement for every odd $i<n$. These are effective context-free conditions. For each language the checked adjacent pairs are disjoint. A pushdown automaton pushes the first encoding of a checked pair and pops it while reading the oppositely oriented second encoding. Finite control checks the local transition and the extra boundary blanks, using bounded delay for the bounded displacement. It then reuses its empty stack for the next checked pair. An unmatched first or final configuration is checked for well-formedness by finite control. Configuration parity, the initial word, and the final Reject state are also finite-state checks. This describes an effective PDA construction, hence an effective context-free grammar. Every accepted word is nonempty.

If $M$ rejects, its completed computation is a history in both languages. Conversely, a history in both languages satisfies every consecutive transition, and therefore is the unique initial computation of $M$ ending in Reject.

Suppose instead that $M$ accepts with configurations $c_0,\ldots,c_t$. Define the finite string

$$
u=\widehat c_0\#\widehat c_1\#\cdots\#\widehat c_t\#,
\qquad B=|u|.
$$

No word of $L_0$ and word of $L_1$ have a common prefix of length $B$. To prove this, suppose such a common prefix exists. Both words begin with the fixed initial encoding. A delimiter $\$$ cannot occur before position $B$, because it is the final symbol and both words have length at least $B$. At step $i<t$, one of the two languages checks the transition out of $c_i$. Its next configuration must therefore be precisely $c_{i+1}$. Neither word can end there, since no configuration of this accepting computation is Reject. The shared prefix consequently agrees with $u$ through the separator following $c_{i+1}$. Induction gives the whole prefix $u$. The word in $L_{t\bmod2}$ must now verify a transition out of the accepting configuration $c_t$, which is impossible.

Let

$$
F=L_0\cap A^{<B},
\qquad
P=\{v\in A^B:\exists w\in A^*\ (vw\in L_0)\}.
$$

Both sets are finite. The language

$$
F\ \cup\ PA^*
$$

includes $L_0$ and is disjoint from $L_1$. The short words are disjoint because an intersection word would be a rejecting computation; the prefix cylinders are disjoint by the preceding bound. A fixed finite word and a fixed finite prefix are FO-definable using the first position, successor, and letter predicates; successor itself is FO-definable from strict order. Finite disjunction gives the required FO separator. This proof also covers an empty language and immediate halting.

Set $G_+=G_0$ and $G_-=G_1$ for grammars of $L_0,L_1$. Convert them effectively to Chomsky normal form without an empty-word production. Empty languages are permitted. This completes the proof. ∎

The alternating-history and finite-prefix techniques also underlie the context-free separation argument in [2, §7]. The lemma above supplies the specific accept/reject implications needed here.

## 4. Effective regular source, visible relations, and binary target

Let $G_+,G_-$ be context-free grammars over a common finite alphabet $A$. Their languages consist of nonempty words. Use Chomsky normal form with binary productions $D\to EK$ and terminal productions $D\to a$, with the nonterminals and production names of the two grammars disjoint. Suppose for the positive implication that an FO sentence $\sigma$ over word positions, their strict linear order, and their unary letter predicates accepts every word of $L(G_+)$ and rejects every word of $L(G_-)$. The instance constructed below is independent of the existence or choice of $\sigma$.

### 4.1. The regular source

Write $S$ for the start symbol of the following regular tree grammar, $F$ for a filler, $P_{i,D}$ for an $i$-parse rooted at nonterminal $D$, and $W_i$ for an $i$-word wrapper, for $i\in\{+,-\}$. Let $D_i$ be the original start nonterminal of $G_i$. Use the following rules:

$$
\begin{aligned}
 S&\to e\mid m(W_+,W_-,W_-),\\
 W_i&\to w_i(P_{i,D_i},S),\\
 P_{i,D}&\to b_{i,D\to EK}(P_{i,E},P_{i,K})
                &&(D\to EK\in G_i),\\
 P_{i,D}&\to t_{i,D\to a}(F,F)
                &&(D\to a\in G_i),\\
 F&\to e\mid m(W_+,W_-,W_-)\mid f_a(F,F,F)
                &&(a\in A\text{ for the last alternative}).
\end{aligned}
$$

Every constructor has the rank displayed. All recursive applications generate finite terms. These are finite regular tree-grammar rules, equivalently transitions of a nondeterministic bottom-up automaton with one state per grammar nonterminal and sole final state $S$. The alternatives $F\to e$ and $F\to m(W_+,W_-,W_-)$ intentionally repeat the two $S$-rules. This makes a substituted $S$-term available to both states without inserting a unary node. Write $K$ for the regular set of accepted trees. Each tree is nonempty, and $e\in K$.

Define a virtual ordered rooted tree $H$ on the source nodes with labels $e,m,t_{i,D\to a},f_a$. An $e$-node has no children. An $f_a$-node has as $H$-children its three physical children in order. For clarity, the terminal nodes of the parse of $w_i(u,s)$ are precisely the nodes in $u$ reached from its root by zero or more steps through binary-production nodes $b$, ending at a node labelled $t$. The two fillers of a terminal emission are outside this parse. Order its terminal emissions from left to right in the parse, and write them $t_1,\ldots,t_n$, with $n\ge1$. The $H$-children of the $m$-node that owns the three wrappers are the first emissions of their parses, in wrapper order. The $H$-children of $t_j$ are the roots of its two physical fillers, in physical order, followed by $t_{j+1}$ if $j<n$, or by the root of the wrapper's tail $s$ if $j=n$. Its virtual letter is the right-hand side of its terminal production. The virtual letter of $f_a$ is $a$. Thus each inner node of $H$ has exactly three children and has exactly one kind from $A\cup\{\mathrm{macro}\}$, with kind $\mathrm{macro}$ assigned to $m$.

The description defines three effective source-MSO child relations on the indicated node domain. In detail, reachability along a definable relation $D(u,v)$ is MSO-definable by quantifying over the $D$-closed sets that contain the start node. Apply this first to the physical child relation restricted to edges with a binary-production parent to recover the individual parse. Its terminal order is determined, for two distinct emissions, by taking the left and right children of their lowest common binary branching ancestor. First, last, and next follow by quantification over this finite ordered set. The wrapper and tail are obtained through physical child edges. A second application of the closure formula to the three resulting $H$-child relations gives the reflexive $H$-descendant relation. Least common ancestors and the three outgoing branch indices are then source-MSO-definable. These definitions never quantify over a relation variable. Explicitly, for any source-MSO binary formula $E$ one can use

$$
\operatorname{Reach}_E(x,y):=
\forall X\Bigl(
 [X(x)\land\forall u\forall v\,(X(u)\land E(u,v)\to X(v))]
 \to X(y)
\Bigr).
$$

This expresses reflexive reachability along $E$. All set quantifiers introduced when substituting $E$ are renamed to avoid capture.

The result is indeed a tree. For a wrapper with $n$ emissions, its $n$ corresponding ternary nodes form a chain along third children, with their pairwise disjoint filler subterms grafted in the first two child positions, and the disjoint tail subterm grafted at the end. Induction over finite source terms makes each such wrapper a virtual tree with the prescribed first emission as root. Grafting three such virtual trees at $m$, and grafting the physical subterms at $f_a$, proves the claim. Exactly the physical $e$-nodes are leaves of $H$. Within an $m$-node's three word trees, following the third child from the first emission at each successive emission reaches the corresponding tail after spelling the yield of the indicated parse. The other branches can be arbitrary.

### 4.2. The visible signature and target

The reader domain is the full set of physical source nodes. Supply the following source-MSO relations and no others:

* $L(x)$ holds at the $e$-nodes.
* $D(x,y)$, on distinct $L$-nodes only, is the cyclic tournament edge. At $v=\operatorname{lca}_H(x,y)$, let $i,j\in\{0,1,2\}$ be the distinct outgoing child indices toward $x,y$, respectively. Set $D(x,y)$ iff $j=i+1\pmod 3$.
* For each $a\in A\cup\{\mathrm{macro}\}$, $K_a(x,y)$ holds precisely for distinct $L$-nodes whose $H$-least common ancestor has kind $a$.

In particular, an internal source node has no incident visible binary tuples and fails $L$. There is no visible unary name for a physical child index, for a grammar identity, for a production, or for the third-child spine. The tournament records cyclic orientation of three children and is invariant under their simultaneous cyclic rotation.

Let $\operatorname{Anc}_H$ be reflexive ancestry on the virtual domain, obtained from the union of its three child relations. Define

$$
\begin{aligned}
\operatorname{LCA}_H(p,x,y):={}&
\operatorname{Anc}_H(p,x)\land\operatorname{Anc}_H(p,y)\\
&\land\forall t\,
\bigl((\operatorname{Anc}_H(t,x)\land\operatorname{Anc}_H(t,y))
\to\operatorname{Anc}_H(t,p)\bigr).
\end{aligned}
$$

The sole binary target is

$$
\begin{aligned}
R(x,y):={}&L(x)\land L(y)\land x\ne y\\
&\land\exists p\exists c\,
\bigl(\operatorname{LCA}_H(p,x,y)\land
\operatorname{Macro}_H(p)\land
\operatorname{child}^H_0(p,c)\land\operatorname{Anc}_H(c,x)\bigr).
\end{aligned}
$$

Here $\operatorname{Macro}_H$ is the source label $m$. Thus $R$ holds exactly when the lowest common ancestor is a macro and $x$ descends from its child zero. The target is false on every other pair, including every pair involving a physical node that is not a live leaf. All predicates used in its definition are parameter-free source-MSO.

The target distinguishes one of the three outgoing branches at a macro. The visible tournament records only their cyclic orientation. It does not name the branch indexed by zero.

## 5. FO access to the virtual hierarchy and word tests

An ordered pair $u=(u_0,u_1)$ of $L$-nodes codes their virtual least common ancestor, including a leaf when $u_0=u_1$. Every node of $H$ is coded. Let $C(x,y,z)$ assert that three distinct live leaves form a directed triangle:

$$
\begin{aligned}
C(x,y,z):={}&L(x)\land L(y)\land L(z)
 \land x\ne y\land y\ne z\land z\ne x\\
&\land\bigl[
(D(x,y)\land D(y,z)\land D(z,x))
\lor(D(y,x)\land D(z,y)\land D(x,z))
\bigr].
\end{aligned}
$$

For a valid code $u=(u_0,u_1)$, define the FO predicate $\operatorname{Ball}(u,z)$ by

$$
\begin{aligned}
L(z)\land\bigl[&
(u_0=u_1\land z=u_0)\\
&\lor\bigl(u_0\ne u_1\land
 [C(u_0,u_1,z)\lor
  \exists t\,(C(u_0,u_1,t)\land
       (C(u_0,t,z)\lor C(u_1,t,z)))]
\bigr)\bigr].
\end{aligned}
$$

This says exactly that $z$ is a leaf below the virtual node coded by $u$. For distinct $u_0,u_1$, the triangle witnesses $t$ are exactly the leaves in the third child subtree of their lowest common ancestor. The triangles with $u_0,t$ and with $u_1,t$ select the other two child subtrees. If $z$ lies outside that ancestor's subtree, all its edges to the three child subtrees have the same direction and none of these triangles exists. The equality case gives the singleton leaf set.

For node codes write $u\preceq v$ when $\forall z\,(\operatorname{Ball}(v,z)\to \operatorname{Ball}(u,z))$. This means that $u$ is an ancestor of $v$, allowing equality. Indeed incomparable nodes have disjoint nonempty leaf sets, and a proper ancestor strictly increases the leaf set because all branching is ternary. Mutual ancestry is equality of coded nodes. Write $u\prec v$ for proper ancestry. Leaf kind is $u_0=u_1$, and kind $a$ for an inner node is $K_a(u_0,u_1)$. Thus one can use FO quantification over virtual nodes as an abbreviation for quantifying over two $L$-nodes. All decoded predicates and equality are invariant under choice of coding pair. An existential virtual-node quantifier expands to two physical-node quantifiers guarded by $L$; a universal virtual-node quantifier expands with the corresponding guard as an implication. Equality of virtual nodes always means mutual ancestry, not equality of the two coding pairs. Write $M(u)$ for macro kind, and $J(u)$ for leaf kind. A physical live leaf $x$ has code $x^*=(x,x)$.

For a macro $p$, its slots are the first subsequent macros or leaves on all paths below $p$. Precisely,

$$
 Slt(p,s):=M(p)\land (M(s)\lor J(s))\land p\prec s\land
 \neg\exists t\,(M(t)\land p\prec t\land t\prec s).
$$

For each leaf $x$ below $p$ there is exactly one slot $s$ with $s\preceq x^*$. Each slot also has exactly one parent macro: it is the closest proper macro ancestor of that slot. The virtual nodes strictly between $p$ and $s$ are the positions of a nonempty word: they all have letter kinds, and $\prec$ linearly orders them. Nonemptiness follows because each of the three group roots is an emission node, including when its word has length one. Evaluate $\sigma$ on these positions. Concretely, restrict each of its position quantifiers to $p\prec u\prec s$, use equality of virtual nodes for position equality, $\prec$ for strict word order, and kind $a$ for its letter predicate. This defines an FO formula

$$
 P(p,s):=Slt(p,s)\land\sigma^{(p,s)} .
$$

At every macro, $P$ is true at some slot and false at some slot. In the positive word group the designated chain along third children ends in the wrapper's tail slot and spells a word of $L(G_+)$. In either negative word group that chain spells a word of $L(G_-)$. These facts prove the two existence claims even if other paths spell words in either language or in neither.

## 6. Two uniform marks in the separable case

For an internal slot $s$, which is itself a macro, reserve the leaves given by

$$
\begin{aligned}
 W(s,z):={}&M(s)\land L(z)\land
 \exists c\,[Slt(s,c)\land c\preceq z^*\land P(s,c)\\
 &\quad\land\neg\exists u\exists v\,
      (c\preceq u\land Slt(u,v)\land v\preceq z^*\land P(u,v))].
\end{aligned}
$$

All terms in this expression have the preceding FO definitions on the unmarked view. Equivalently, the first slot step from $s$ toward $z$ satisfies $P$, and every later slot step toward $z$ fails $P$. This set of leaves is nonempty: choose a slot satisfying $P$ at $s$, then a slot failing $P$ at each subsequent macro until a leaf is reached. The descent terminates on a finite tree. Sets $W(s,\cdot)$ for distinct $s$ are disjoint. If a leaf belongs to one, $s$ is the starting macro of the deepest $P$-satisfying step on its full macro-to-leaf route, which is unique.

Let $Z(p,s)$ be the source-MSO test that the outgoing child from $p$ toward slot $s$ has index zero. Define the following two unary marks:

$$
\begin{aligned}
 U_{\mathrm d}(z)&:=L(z)\land\exists p\,\bigl(Slt(p,z^*)\land Z(p,z^*)\bigr),\\
 U_{\mathrm r}(z)&:=L(z)\land\exists p\exists s\,\bigl(
 Slt(p,s)\land M(s)\land Z(p,s)\land W(s,z)\bigr).
\end{aligned}
$$

Here $z^*=(z,z)$ is the leaf code and $M(s)$ is the macro-kind test. These are source-MSO formulas, by translation of the visible predicates in $W$ and $Slt$ and use of the ordered source definition of $Z$. Only the former translation uses $\sigma$.

For an FO reader, write $J(s)$ for the leaf-kind test and define

$$
 I(p,s):=Slt(p,s)\land\left[
       (J(s)\land U_{\mathrm d}(s_0))\lor
       (M(s)\land\exists z\,(W(s,z)\land U_{\mathrm r}(z)))
       \right],
$$

where $s_0$ is the first coordinate of the pair coding $s$. For a leaf code both coordinates are the same physical leaf. For a leaf slot $s$ the formula tests $Z(p,s)$ because the parent macro is unique. For an internal slot $s$, each $z$ reserved by $W(s,z)$ is reserved by $s$ alone, and $s$ has a unique parent macro $p$. Therefore $U_{\mathrm r}(z)$ has exactly the truth value of $Z(p,s)$ on this nonempty set. This proves $I(p,s)\leftrightarrow Z(p,s)$ for every slot of $p$. Using different unary names for direct storage and reservation permits one physical leaf to perform both roles.

The reader is

$$
 L(x)\land L(y)\land x\ne y\land K_{\mathrm{macro}}(x,y)
 \land\exists s\,\bigl(I((x,y),s)\land s\preceq x^*\bigr).
$$

Under its guards $(x,y)$ codes $p=\operatorname{lca}_H(x,y)$. The unique slot of $p$ above $x$ belongs to the same outgoing branch as $x$. The reader is therefore correct on every source node pair. An FO separator thus gives a solution using at most two marks. Their definitions are uniform and parameter-free; no choice of colours is left to an individual source tree.

## 7. No finite palette in the common-word case

### 7.1. The homogeneous source trees

If instead one word $a_1\cdots a_d$ lies in both languages, $d\ge1$, choose fixed derivations of this word in the respective grammars. For each $h\ge0$ there is a source term whose $H$ is the complete ternary tree of height $h(d+1)$, with levels of kinds
$$
 (\mathrm{macro},a_1,\ldots,a_d)^h
$$
and only $e$-nodes at leaf depth. Induct on $h$ starting with $e$. At each of the three wrappers of a new macro use the relevant fixed derivation. In each of the two fillers at its $j$-th emission, build a full ternary tree whose successive inner levels have kinds $a_{j+1},\ldots,a_d$, using filler symbols $f_a$ and putting independent copies of the previous height-$(h-1)(d+1)$ term at all filler leaves. At the final emission this means using the previous term immediately. Put another such term at the wrapper tail. Every filler is allowed by the grammar. The real third-child emission chain now has the same sequence of kinds and arities as its side subtrees. There is no requirement that the entire collection of these special witnesses be regular. Each is an allowed member of the one effectively constructed regular $K$.

On these members, the live-leaf structure is the lexicographic power of the directed triangle on all $3^{h(d+1)}$ leaves, enriched only by binary kind labels determined by the depth of first divergence. All other physical nodes form an isolated set, have no visible labels, and are present in the reader domain. This is the exact input to the colored finite-rank lower bound.

### 7.2. The coloured finite-rank obstruction

Let the live domain be the leaves of a full ordered ternary tree of height $H$. Number the three child positions by $0,1,2$ at every internal node. For distinct leaves $x,y$, let $v$ be their lowest common ancestor. Write $x\to y$ if their respective child positions at $v$ are $i,i+1\pmod 3$. This defines a tournament. Allow a finite family of binary predicates $D_j(x,y)$ whose truth, for distinct live leaves, depends only on the depth of $v$. Their truth on the diagonal is fixed, for example always false. The structure may also have a unary predicate selecting the live domain, any fixed finite number of arbitrary unary predicates, and any finite set of additional points. Every binary relation involving an additional point is empty. Unary predicates on these points are arbitrary.

Suppose there are distinguished internal depths with at least one such depth in every interval of $p$ consecutive internal depths, where $p$ is fixed independently of $H$. Suppose a target relation $R(x,y)$ on these structures has the following property. For each node $v$ at a distinguished depth and every choice $x_i$ of a leaf from each of its three child subtrees, the three truth values

$$
R(x_0,x_1),\quad R(x_1,x_2),\quad R(x_2,x_0)
$$

are not all equal. The target in Section 4 has truth values $1,0,0$ on these three pairs at every macro depth.

**Lemma 7.1.** For unbounded heights $H$, no fixed first-order formula over the displayed signature defines $R$, even when the unary predicates are chosen separately for each structure.

**Proof.** First work on the live domain. For a prefix node $v$, let $T_v$ denote the induced, unary-coloured structure on all live leaves below $v$. The induced structures are taken on the full subtrees even when the argument inspects only a short interval of depths. Two structures have the same rank-$q$ type when they satisfy the same FO sentences of quantifier rank at most $q$. A pointed type is the corresponding type with one named element. A fixed finite relational signature has finitely many rank-$q$ types with any fixed number of named elements. This follows by induction from atomic diagrams and the sets of types of one-element extensions.

The composition fact we need follows from the $q$-round Ehrenfeucht–Fraïssé game. Take three pairwise disjoint summands and orient all edges between summands in a directed 3-cycle. Give every crossing pair the prescribed $D_j$ values for that level. If corresponding summands have the same rank-$q$ types with their respective named elements, their sums have the same rank-$q$ type with all these elements named. Duplicator plays the given strategies independently within each paired pair of summands. The strategies preserve all internal atomic relations, and the correspondence of summand indices preserves the crossing atomic relations. Any cyclic rotation of the three summand indices is allowed. The same argument permits substituting a $q$-equivalent pointed subtree into its enclosing context, since all relations between its leaves and any fixed external leaf are constant across the subtree.

Call the nodes from some $v$ down through all of its descendants at distance at most $h$ a fragment of height $h$. We prove inductively that a sufficiently tall tree has a fragment of height $h$ in which, at each individual depth, all $T_v$ have the same unpointed rank-$q$ type. The bound is independent of the values of the depth labels and of the unary colouring. At rank zero the claim holds with $H(0,h)=h$, since there are no nullary relation symbols or named elements.

For the induction step let $N\ge1$ be the number of pointed rank-$q$ types. Take a rank-$q$ fragment of height $L=(N+1)^2(h+1)$ by the induction hypothesis. Write $A_v$ for the set of pointed rank-$q$ types realized by leaves in $T_v$. For each relative depth $d<L$ in the fragment there is a function $f_d$ taking the pointed rank-$q$ type of a leaf in any child summand to its pointed rank-$q$ type in its parent. To verify well-definedness, compare two child summands with the same pointed type. Their siblings have matching unpointed rank-$q$ types by the induction hypothesis at depth $d+1$. A cyclic rotation matches the chosen child positions and the preceding composition fact matches the pointed parents. The depth labels on the crossing pairs agree because the two parents are at the same depth.

For every node $v$ at relative depth $d<L$ this gives the exact equality

$$
 A_v=f_d\left(\bigcup_{w\text{ child of }v} A_w\right).
$$

Set $S_d=\bigcup_{v\text{ at relative depth }d}A_v$. Then $S_d=f_d(S_{d+1})$, so its cardinality is nondecreasing with depth and is bounded by $N$. The $L+1$ depths therefore include a consecutive interval of at least $(N+1)h+1$ depths of equal cardinality. On each step in that interval $f_d:S_{d+1}\to S_d$ is bijective. In particular, $|A_w|\le |A_v|$ for each parent–child pair there.

Start at any node on the first depth of that interval. If some descendant within $h$ steps has smaller $|A|$, move down to such a descendant. Each move decreases a positive integer bounded by $N$, so there are at most $N-1$ moves, leaving at least $h$ further levels. At the final node the next complete fragment of height $h$ has constant $|A|$. For every edge of this fragment, $f_d(A_w)\subseteq A_v$, the two sets have equal size, and $f_d$ is injective. Thus $A_w=f_d^{-1}(A_v)$, the inverse image taken in $S_{d+1}$. Inductively every node on one depth of this fragment has the same set $A_v$. Its unpointed rank-$(q+1)$ type is determined by $A_v$ because an initial move in the $(q+1)$-round game can be answered with a leaf of the same pointed rank-$q$ type, after which Duplicator wins the remaining $q$ rounds. This proves the induction. For instance one may take $H(q+1,h)=H(q,(N+1)^2(h+1))$.

Let $q$ be the rank of a proposed reader. Choose a rank-$(q+1)$ fragment of height at least $p$. Among its first $p$ internal depths choose a distinguished one, and let $v$ be any node at that depth. The three child summands of $v$ have the same unpointed rank-$(q+1)$ type. In particular each realizes the same set of pointed rank-$q$ types. Choose $x_i$ with a common pointed rank-$q$ type in the three distinct children. Rotating the summands in the composition argument shows that the ordered pairs $(x_0,x_1),(x_1,x_2),(x_2,x_0)$ have the same rank-$q$ type in $T_v$. Their rank-$q$ types still agree in the entire live structure by the enclosing-context argument. In the full structure Duplicator responds identically on the additional points in both games. No binary tuples connect these points to the live domain. Every rank-$q$ reader therefore gives the three pairs the same truth value, contrary to the hypothesis on $R$. ∎

### 7.3. Applying the obstruction

Fix a common word $w=a_1\cdots a_d$ and let $p=d+1$. Macro depths in the trees of Section 7.1 are exactly the multiples of $p$ below leaf depth. The binary kind predicates have values depending only on the depth of the lowest common ancestor. For any proposed finite set of marks and any proposed FO reader, choose the rank $q$ and then a height $h(d+1)$ large enough for Lemma 7.1.

The lemma supplies a macro and leaves $x_0,x_1,x_2$ from its three actual child subtrees such that the three ordered pairs have the same rank-$q$ type. But the target values are

$$
R(x_0,x_1)=1,\qquad R(x_1,x_2)=0,\qquad R(x_2,x_0)=0.
$$

The reader therefore fails on at least one pair in this source tree. Since this holds for every finite palette and reader rank, the constructed instance is negative.

The unlabelled tournament obstruction is also stated in [3, §1.3]. The argument above supplies the depth-labelled, arbitrary-colouring form and the treatment of all additional physical nodes required by this reduction.

## 8. Undecidability of finite existence

Fix an effective enumeration of deterministic machines with two halting outcomes, Accept and Reject. A machine can diverge. There is no total computable function that returns yes on every accepting blank-input machine and no on every rejecting blank-input machine.

Here is a diagonal proof, including the required totality condition. For a program index $e$, effectively form the blank-input machine $M_e$ that runs program $e$ on input $e$ and adopts its binary outcome. If a total function $d$ separated the two blank-machine outcomes, the total program $P(e)$ could return Reject when $d(M_e)$ is yes and Accept when it is no. Let $p$ be an index for $P$. Then $M_p$ has the opposite outcome to the one required by $d(M_p)$, a contradiction. No requirement on diverging machines is used.

Sections 4–7 give an effective tree construction $I(G_0,G_1)$ with both implications:

$$
L(G_0),L(G_1)\text{ have an FO word separator}
\quad\Longrightarrow\quad
I(G_0,G_1)\text{ has a finite marking scheme},
$$

$$
L(G_0)\cap L(G_1)\ne\varnothing
\quad\Longrightarrow\quad
I(G_0,G_1)\text{ has no finite marking scheme}.
$$

Applying it to the grammars just constructed gives a total computable map $f$ from machines to valid instances with

$$
M\text{ accepts}\Longrightarrow f(M)\in Q,
\qquad
M\text{ rejects}\Longrightarrow f(M)\notin Q,
$$

where $Q$ is the requested finite-existence predicate. Any total decider for $Q$ would contradict the first diagonal argument. The construction is not a promise-problem decider: $f(M)$ is a valid instance even when $M$ diverges, and a hypothesized decider for $Q$ must terminate there as well.

## 9. The matching many-one lower bound

The predicate $Q$ is computably enumerable by enumeration and verification of finite markings and readers. The preceding accept/reject map in fact implies that $Q$ is $\Sigma^0_1$-complete.

Use the parameterized recursion theorem [4, Theorem 1.2] to construct, effectively from a machine $E$ and its input, a blank-input machine $N$ with index $n$ having the following behavior. It dovetails (i) the given computation of $E$ and (ii) the semidecision procedure for $f(n)\in Q$. It accepts if (i) halts first and rejects if (ii) reports membership first; choose acceptance on a simultaneous report.

Formally, encode the given computation by a parameter $e$. Let $g(e,n)$ be the computable function that outputs the code of this race with $e,n$ hardwired. The theorem gives a computable index function $n(e)$ such that $\varphi_{n(e)}=\varphi_{g(e,n(e))}$. Take $N$ to have index $n(e)$. Equality here is equality of partial computed functions, so acceptance, rejection and divergence agree with the specified race.

The rejecting branch can never be taken. If it were, the reported membership $f(n)\in Q$ would contradict the established implication that rejecting machines map outside $Q$. If the given computation halts, $N$ therefore accepts, so $f(n)\in Q$. If that computation diverges and $f(n)\in Q$, the membership search eventually terminates and $N$ rejects, again a contradiction. Thus

$$
E\text{ halts}\quad\Longleftrightarrow\quad f(n)\in Q.
$$

The parameterized recursion theorem supplies $n$ effectively, so this is a computable many-one reduction of the halting problem. When the given computation halts, $N$ accepts, so Section 6 supplies a solution using at most two marks. When it diverges, no finite marking scheme exists. This proves the additional restriction stated in Section 1.

## 10. Coverage of the request

| Required condition | Where it is established |
| --- | --- |
| A finite ranked alphabet and an effective tree automaton for nonempty source trees | Section 4 gives a finite regular tree grammar, an equivalent bottom-up automaton, and the one-node member $e$. |
| Source-MSO definitions of all visible and target relations | Section 4 constructs the virtual child relations, reachability, LCA and branch tests. |
| Every source node retained | Section 4 uses all physical source nodes as the reader domain. Only the live leaves have incident visible binary tuples. |
| A single finite marking family and a single reader throughout $K$ on positive instances | Sections 5–6 give two explicit marks on the positive reduction outputs. Section 2 finds a witness for every positive input. |
| Negative instances with no finite marking scheme | Section 7 proves failure for every finite palette and reader rank, even with arbitrary per-tree colours. |
| Arbitrary additional marks on physical nodes that are not live leaves | The last step of Lemma 7.1 fixes these isolated nodes pointwise in the comparison of queried pairs. |
| Unbounded-degree visible relations | On the negative witnesses, the live leaves form tournaments of unbounded size; every live leaf is adjacent to every other live leaf. |
| Actual undecidability of existence, without a prescribed budget | Section 8 gives an accept/reject inseparability argument for the total existence predicate. |
| Exact semidecision status | Sections 2 and 9 give $\Sigma^0_1$-completeness and a procedure that returns a witness on every positive instance. |

The unary and Boolean controls in the request are consistent with the result: the lower bound uses one binary target. No unproved synthesis criterion or remaining case is required to decide the requested algorithmic question. Its resolution is the impossibility of the proposed total decision-and-witness algorithm.

## References

1. Hubert Comon, Max Dauchet, Rémi Gilleron, Florent Jacquemard, Denis Lugiez, Sophie Tison and Marc Tommasi. *Tree Automata Techniques and Applications*, 1999 edition. Sections 1.7, 2.1–2.4 and 3.3 supply the effective tree-automaton and MSO facts used here. [PDF](https://www.eecs.harvard.edu/~shieber/Projects/Transducers/Papers/comon-tata.pdf).

2. Thomas Place, Lorijn van Rooijen and Marc Zeitoun. “On Separation by Locally Testable and Locally Threshold Testable Languages.” *Logical Methods in Computer Science* 10(3:24), 2014. Section 7, especially Theorem 7.3 and its proof. [DOI](https://doi.org/10.2168/LMCS-10(3:24)2014) · [PDF](https://lmcs.episciences.org/1163/pdf).

3. Colin Geniet and Stéphan Thomassé. *First Order Logic and Twin-Width in Tournaments and Dense Oriented Graphs*, arXiv:2207.07683v5, 2025. Section 1.3 states the unlabelled obstruction for iterated lexicographic products of a directed triangle. Lemma 7.1 above proves the stronger form needed here, including depth labels and arbitrary colours. [PDF](https://arxiv.org/pdf/2207.07683).

4. Sebastiaan A. Terwijn. *Generalizations of the Recursion Theorem*, 2019 author manuscript. Theorem 1.2 states the recursion theorem with parameters. [PDF](https://www.math.ru.nl/~terwijn/publications/recthmplain.pdf).
