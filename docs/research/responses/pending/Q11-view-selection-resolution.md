# Q11-request-02 — Complete resolution: selecting jointly sufficient views

## Theorem

The requested algorithm exists, including for arbitrary unary and binary MSO-defined view relations.

Given the finite alphabet, the finite menu of views, and the finite task library in the request, an algorithm terminates and returns every inclusion-minimal subset of views that covers every task. For each returned subset, it returns a defining first-order formula for every task, using only equality, order, and that subset's original relation names.

The algorithm returns an empty list exactly when the full menu fails. With an empty task library, it returns the one-element list whose sole member is the empty subset.

The substantive step beyond the unary case is an effective conversion of the selected ordered binary relations to finitely many unary predicates that are first-order interdefinable with the selected relations. This conversion is proved in Sections 2–4; it does not assume that binary relation values were already supplied as unary bits.

## 1. Notation and the two published ingredients

Let \(A\) be the input alphabet and \(V\) the finite set of view indices. For \(J\subseteq V\), let

\[
\mathfrak O_J(w)=
(\operatorname{Pos}(w),<,(U_a)_a,(R_b)_b)
\]

be the visible structure for the selected views, where the \(U_a\) are all selected unary names and the \(R_b\) are all selected binary names. The order is the input word's order. Original letter predicates are not visible unless the selected views make them available.

A task \(\tau(\bar x)\), of arity \(k\in\{0,1,2\}\), is covered by \(J\) if some FO formula \(\varphi(\bar x)\) satisfies

\[
\mathfrak O_J(w)\models\varphi(\bar p)
\iff
w\models\tau(\bar p)
\]

for every \(w\in A^*\) and every \(\bar p\in\operatorname{Pos}(w)^k\).

For \(k=0\), the empty tuple exists even on the empty word. For \(k>0\), the empty word has no tuples to test.

We use two established effective results:

1. MSO formulas on finite words can be translated to finite automata. Free position variables are encoded by singleton marker tracks. See Büchi's theorem, for example Libkin [2], Theorem 7.21, and its automata construction.
2. FO separation of two regular word languages is decidable, and a separator formula can be constructed when one exists. The exact result used is Place–Zeitoun [1], Theorem 3.2 and Corollary 6.2. Its vocabulary consists of order and unary letter predicates.

The construction below supplies the missing reduction from the stated binary-view vocabulary to that exact separation theorem.

## 2. A bounded number of equivalence classes at each cut

Fix \(J\). For a word of length \(n\) and a cut \(c\in\{0,\ldots,n\}\), define an equivalence relation on the positions \(u,v\le c\) by

\[
u\equiv_c v
\iff
\bigwedge_b\ \forall z>c\
\left[
  (R_b(u,z)\leftrightarrow R_b(v,z))
  \land
  (R_b(z,u)\leftrightarrow R_b(z,v))
\right].
\tag{1}
\]

Thus two positions are equivalent precisely when they have identical outgoing and incoming relation values to every later position, for every selected binary name.

### Lemma 1: effective uniform bound

One can compute an integer \(K\ge1\), depending only on the selected view definitions, such that \(\equiv_c\) has at most \(K\) equivalence classes for every word and every cut.

**Proof.** For each selected binary relation \(R_b(x,y)\), construct a complete deterministic finite automaton with state set \(Q_b\), over

\[
A\times\{0,1\}^2,
\]

recognizing the valid encodings of words with exactly one first-variable marker, exactly one second-variable marker, and \(R_b(x,y)\) true. The markers may coincide.

At a cut \(c\), associate to each \(u\le c\) two states of this automaton:

- the state after reading positions \(1,\ldots,c\) when the first-variable marker is at \(u\) and the second-variable marker has not yet appeared;
- the state after the same prefix when the second-variable marker is at \(u\) and the first-variable marker has not yet appeared.

For any future \(z>c\), the remainder of the input is identical when comparing two past positions with the same associated states. Putting the missing marker at \(z\) therefore gives the same acceptance answer. The two states respectively determine equality of the outgoing and incoming relation values to all future positions.

Taking the tuple of both states for every \(b\), equal tuples imply (1). Hence

\[
\boxed{K=\prod_b |Q_b|^2}
\tag{2}
\]

is a valid bound. If there are no binary names, use the empty product \(K=1\). This bound is computable from the MSO definitions. \(\square\)

The automata states are used only to obtain a bound. They will not be exposed to the reader as additional observations.

## 3. Unary predicates definable from the visible binary relations

We now give a construction for any finite linearly ordered structure satisfying the bound in Lemma 1.

At a position \(t\), define the relation immediately before \(t\) by

\[
\begin{aligned}
E_t^-(u,v):={}&u<t\land v<t\\
&{}\land\forall z\left(t\le z\ \longrightarrow\
\bigwedge_b
\left[
(R_b(u,z)\leftrightarrow R_b(v,z))
\land
(R_b(z,u)\leftrightarrow R_b(z,v))
\right]\right).
\end{aligned}
\tag{3}
\]

Define the relation immediately after \(t\) by

\[
\begin{aligned}
E_t^+(u,v):={}&u\le t\land v\le t\\
&{}\land\forall z\left(t<z\ \longrightarrow\
\bigwedge_b
\left[
(R_b(u,z)\leftrightarrow R_b(v,z))
\land
(R_b(z,u)\leftrightarrow R_b(z,v))
\right]\right).
\end{aligned}
\tag{4}
\]

Here \(s\le t\) abbreviates \(s<t\lor s=t\). Both definitions use exactly the visible relations and order.

### 3.1 Canonically number the equivalence classes

Order each set of equivalence classes by its least member, giving ranks \(1,\ldots,m\), where \(m\le K\).

The rank predicates are first-order definable. To make this explicit, let

\[
\begin{aligned}
\operatorname{Rep}^{\pm}(t,r):={}&
E_t^\pm(r,r)\land
\neg\exists v\,(v<r\land E_t^\pm(v,r)).
\end{aligned}
\]

For a fixed nonnegative integer \(d\), the abbreviation

\[
\operatorname{Exactly}_d z\,\chi(z)
\]

means

\[
\exists z_1\cdots z_d
\left[
\bigwedge_{i<j}z_i\ne z_j
\land
\forall z\left(
\chi(z)\leftrightarrow\bigvee_{i=1}^d z=z_i
\right)
\right].
\tag{5}
\]

When \(d=0\), this is \(\forall z\,\neg\chi(z)\).

Define, for \(1\le j\le K\),

\[
\begin{aligned}
\operatorname{Rank}^{\pm}_j(t,u):=
\exists r\bigl[
&E_t^\pm(u,r)\land\operatorname{Rep}^{\pm}(t,r)\\
&{}\land\operatorname{Exactly}_{j-1}z\,
  (z<r\land\operatorname{Rep}^{\pm}(t,z))
\bigr].
\end{aligned}
\tag{6}
\]

All indices in (5)–(6) are finite formula-construction indices. They introduce neither arithmetic nor named domain elements. Bound variables are renamed freshly when formulas are substituted.

### 3.2 Class ranks can only decrease

On advancing the cut past \(t\), the future loses the one position \(t\). Therefore two old positions equivalent under \(E_t^-\) remain equivalent under \(E_t^+\): old classes can merge but cannot split.

The new position \(t\) either joins a class of old positions or forms a new class. If it forms a new class, its least member is \(t\), greater than every old class representative.

It follows that an old class of rank \(j\) has some new rank \(i\le j\). More explicitly, the new least representative of that class is an old representative of rank at most \(j\), and mergers cannot increase the number of representatives preceding it.

The map on class ranks need not preserve the order between distinct ranks: classes 1 and 3 may merge while class 2 remains distinct. The property used below is precisely

\[
\boxed{f_t(j)\le j.}
\tag{7}
\]

Thus, for each individual position, its class rank can strictly decrease at most \(K-1\) times as the cut moves right.

### 3.3 The finite unary annotation

Use the following unary predicates, each explicitly FO-definable in the selected view vocabulary.

**Original unary values.** Retain every \(U_a(t)\).

**Diagonal values.**

\[
\operatorname{Diag}_b(t):=R_b(t,t).
\]

**Rank when the position is first included.**

\[
B_j(t):=\operatorname{Rank}^+_j(t,t).
\tag{8}
\]

**Rank transitions.** For \(1\le i\le j\le K\), let

\[
\begin{aligned}
T_{j,i}(t):={}&
\exists u\,
(\operatorname{Rank}^-_j(t,u)\land
 \operatorname{Rank}^+_i(t,u))\\
&{}\lor
\left(
i=j\ \land\ \neg\exists u\,\operatorname{Rank}^-_j(t,u)
\right).
\end{aligned}
\tag{9}
\]

In (9), \(i=j\) is an equality of construction indices: retain the second disjunct when the indices agree and omit it otherwise. Absent old ranks are assigned the identity transition. For each \(j\), exactly one \(i\le j\) satisfies \(T_{j,i}(t)\).

**Relation values between a preceding class and the new position.**

\[
\begin{aligned}
A^\to_{b,j}(t)
&:=\exists u\,
  (\operatorname{Rank}^-_j(t,u)\land R_b(u,t)),\\
A^\leftarrow_{b,j}(t)
&:=\exists u\,
  (\operatorname{Rank}^-_j(t,u)\land R_b(t,u)).
\end{aligned}
\tag{10}
\]

These values are constant on each preceding class: the position \(t\) is among the future positions quantified over in (3).

List all the predicates just defined as

\[
\lambda_1(t),\ldots,\lambda_d(t).
\]

Their simultaneous truth values assign to each position a letter of the finite alphabet

\[
\Gamma=2^{\{1,\ldots,d\}}.
\]

Call the resulting word \(a_J(w)\). The position set and its order are unchanged.

Every annotation bit is defined from the visible structure by an FO formula. After substituting the original MSO definitions of the selected views, every \(\lambda_\ell\) is also an effective MSO formula over the input word.

## 4. Recover every binary view relation in first-order logic

### 4.1 A first-order formula for rank propagation

For fixed \(r,s\in\{1,\ldots,K\}\) and positions \(x<y\), define

\[
\operatorname{Run}_{r,s}(x,y)
\]

to express that applying the transitions at exactly the positions \(z\) with \(x<z<y\) takes rank \(r\) to rank \(s\).

Here is a complete finite FO construction. For every strictly decreasing sequence

\[
r=j_0>j_1>\cdots>j_m=s,
\qquad 0\le m\le K-1,
\]

take the formula

\[
\begin{aligned}
\exists z_1\cdots z_m\biggl[
&x<z_1<\cdots<z_m<y\\
&{}\land\bigwedge_{\ell=1}^m
T_{j_{\ell-1},j_\ell}(z_\ell)\\
&{}\land\bigwedge_{\ell=0}^m
\forall z\left(
z_\ell<z<z_{\ell+1}\longrightarrow
T_{j_\ell,j_\ell}(z)
\right)
\biggr],
\end{aligned}
\tag{11}
\]

where \(z_0\) and \(z_{m+1}\) in the last line mean \(x\) and \(y\), respectively. For \(m=0\), necessarily \(r=s\), and the formula is

\[
x<y\land
\forall z\,(x<z<y\longrightarrow T_{r,r}(z)).
\]

Take the disjunction of (11) over all the indicated sequences. If there is no such sequence, use false.

Every actual rank trajectory has at most \(K-1\) changes by (7), so it supplies witnesses to one disjunct. Conversely, a satisfied disjunct specifies the transition at each change and requires the state to stay fixed everywhere between changes. The transitions are functional, so the specified trajectory is the actual one. This proves that the formula has the claimed meaning.

### 4.2 Recover relation values

For \(x<y\), the rank of \(x\) immediately before \(y\) is obtained by starting with \(B_r(x)\) and applying precisely the transitions strictly between \(x\) and \(y\). Therefore \(R_b(x,y)\) is equivalent to the following FO formula over the annotation bits:

\[
\begin{aligned}
\beta_b(x,y):={}&
(x=y\land\operatorname{Diag}_b(x))\\
{}\lor{}&
\left[
x<y\land
\bigvee_{r,s=1}^K
\bigl(
B_r(x)\land\operatorname{Run}_{r,s}(x,y)
\land A^\to_{b,s}(y)
\bigr)
\right]\\
{}\lor{}&
\left[
y<x\land
\bigvee_{r,s=1}^K
\bigl(
B_r(y)\land\operatorname{Run}_{r,s}(y,x)
\land A^\leftarrow_{b,s}(x)
\bigr)
\right].
\end{aligned}
\tag{12}
\]

If the endpoints are consecutive, no transition is applied; the \(m=0\) case of (11) gives exactly this behavior. Equal endpoints use the separately recorded diagonal value.

### Lemma 2: effective FO interdefinability

For the selected views, one can compute a finite unary annotation such that:

- every annotation bit is FO-definable from the selected view relations and order;
- every selected view relation is FO-definable from the annotation bits and order;
- both translations retain the same positions and order and introduce no parameters.

**Proof.** The first statement is given by (3)–(10). The second follows from retaining the original unary predicates and using (12) for each binary predicate. Formula substitution proves both statements for arbitrary FO formulas. \(\square\)

This establishes the binary-to-unary transfer in both directions. The annotation introduces no extra first-order information: any formula using its bits can be translated back to the original permitted vocabulary.

If all selected views are unary, one can simply use those predicates themselves as the \(\lambda_\ell\); Sections 2–4 are then unnecessary.

## 5. Reduce each coverage question to regular-language separation

Fix a selected subset \(J\), its unary formulas \(\lambda_1,\ldots,\lambda_d\), and a task \(\tau(x_1,\ldots,x_k)\).

For a word \(w\) and a tuple \(\bar p\), annotate each position \(z\) by

\[
\left(
\{\ell:\mathfrak O_J(w)\models\lambda_\ell(z)\},
\{h:p_h=z\}
\right).
\tag{13}
\]

The finite alphabet is

\[
\Gamma_k=2^{[d]}\times2^{[k]}.
\]

Write \(e_J(w,\bar p)\) for this annotated word. Each marker index appears at exactly one position, but different marker indices may appear at the same position. In particular, (13) handles \(p_1=p_2\).

Define the positive and negative images

\[
\begin{aligned}
L^+_{J,\tau}
&=\{e_J(w,\bar p):w\models\tau(\bar p)\},\\
L^-_{J,\tau}
&=\{e_J(w,\bar p):w\models\neg\tau(\bar p)\}.
\end{aligned}
\tag{14}
\]

These need not be complementary languages over \(\Gamma_k\). They may intersect: different input words can have identical visible structures and opposite task values.

### 5.1 The images are effectively regular

Retain the original letter temporarily, working over \(A\times\Gamma_k\). Let \(C_\ell(z)\) mean that the annotation asserts bit \(\ell\), and \(M_h(z)\) mean that marker \(h\) is present. Let \(\lambda_\ell^\rho\) denote the MSO formula obtained by substituting the selected view definitions into \(\lambda_\ell\).

Define

\[
\operatorname{Marks}_k:=
\bigwedge_{h=1}^k
\exists u\left(
M_h(u)\land
\forall v(M_h(v)\longrightarrow v=u)
\right).
\]

The positive encodings are defined by the MSO sentence

\[
\begin{aligned}
\operatorname{Marks}_k
\ \land{}&
\bigwedge_{\ell=1}^d
\forall z\,(C_\ell(z)\leftrightarrow\lambda_\ell^\rho(z))\\
\land{}&
\exists x_1\cdots x_k
\left(
\bigwedge_{h=1}^k M_h(x_h)
\land\tau(\bar x)
\right).
\end{aligned}
\tag{15}
\]

For \(k=0\), the marker conjunction and the quantifier prefix are absent. Replace \(\tau\) by \(\neg\tau\) for the negative encodings.

Translate (15) and its negative version to automata, then project each letter \((a,b,H)\) to \((b,H)\). This letter projection constructs automata for (14). All operations are effective.

### 5.2 Rewriting is equivalent to separation

\[
\boxed{
\tau\text{ is covered by }J
\iff
L^+_{J,\tau}\text{ and }L^-_{J,\tau}
\text{ are FO-separable}.
}
\tag{16}
\]

**Forward direction.** Translate an alleged FO rewriting from the selected view vocabulary to annotation predicates using Lemma 2. Replace every annotation bit by the corresponding disjunction of alphabet letter predicates. Bind the free tuple variables to the singleton markers, using

\[
\operatorname{Marks}_k\land
\exists x_1\cdots x_k
\left(
\bigwedge_h M_h(x_h)\land\widehat\varphi(\bar x)
\right).
\]

This FO sentence accepts every positive image and no negative image.

**Reverse direction.** Let \(\theta\) be an FO separator over \(\Gamma_k\). Rename its bound variables away from \(x_1,\ldots,x_k\). For each alphabet letter \((b,H)\in\Gamma_k\), replace its unary letter predicate at \(z\) by

\[
\begin{aligned}
&
\bigwedge_{\ell\in b}\lambda_\ell(z)
\land
\bigwedge_{\ell\notin b}\neg\lambda_\ell(z)\\
&{}\land
\bigwedge_{h\in H}z=x_h
\land
\bigwedge_{h\notin H}z\ne x_h.
\end{aligned}
\tag{17}
\]

Expand the \(\lambda_\ell\) by their FO definitions in the original selected view signature. The resulting formula \(\varphi_{J,\tau}(\bar x)\) uses exactly the permitted vocabulary.

Induction on \(\theta\) gives

\[
\mathfrak O_J(w)\models\varphi_{J,\tau}(\bar p)
\iff
e_J(w,\bar p)\models\theta.
\]

The separator property and (14) identify the right-hand side with \(w\models\tau(\bar p)\). This proves the reverse direction and constructs the required rewriting. \(\square\)

If it is required that every argument variable appear syntactically, conjoin the tautologies \(x_h=x_h\). This does not change the relation.

## 6. Apply Place–Zeitoun, including the empty word

Determinize and complete the two image automata for (14), take their product DFA, and compute the finite semigroup generated by its letter-induced state transformations. Both languages on nonempty words are recognized by the resulting common morphism.

Place–Zeitoun [1], Theorem 3.2, now decides separation and constructs a separator in precisely the required word vocabulary: order and unary letter predicates. This supplies both positive and negative termination in (16).

The published theorem is formulated for nonempty words. Extend it as follows. First reject if \(\epsilon\) belongs to both image languages. Decide separation after removing \(\epsilon\) from each. If \(\theta_+\) separates those nonempty languages, put

\[
\operatorname{Empty}:=\neg\exists z\,(z=z)
\]

and define

\[
\theta:=
\begin{cases}
(\neg\operatorname{Empty}\land\theta_+)\lor\operatorname{Empty},
&\epsilon\in L^+_{J,\tau},\\
\neg\operatorname{Empty}\land\theta_+,
&\epsilon\notin L^+_{J,\tau}.
\end{cases}
\tag{18}
\]

This is a separator on all finite words. In the present construction:

- for \(k=0\), exactly one image has \(\epsilon\), according to the Boolean task's value on the empty input;
- for \(k>0\), neither image has \(\epsilon\), because there is no tuple of positions.

Thus (18) covers every empty-word obligation.

The theorem is not being applied directly to binary-relation structures. Lemma 2 first supplies an effective, expressiveness-preserving unary encoding, and (14)–(17) then establish the exact separation equivalence.

## 7. Compute every minimal covering subset and its formulas

The complete procedure is:

1. Enumerate every subset \(J\subseteq V\).
2. Compute its unary annotation and both FO translations by Sections 2–4, or use the supplied unary predicates directly if there are no selected binary relations.
3. For every task \(\tau\), construct the two regular languages (14).
4. Decide FO separation by Section 6. Mark \(J\) as covering exactly when every task receives a positive answer.
5. Return precisely those covering subsets \(J\) for which every immediate deletion \(J\setminus\{v\}\), \(v\in J\), fails to cover.
6. For each returned \(J\) and each task, construct a separator, handle the empty word by (18), and apply (17). Return the resulting FO formula in the original selected view vocabulary.

Every subset/task loop is finite. Automata construction, the finite formula constructions, and separation all terminate. Separator construction terminates on every positive decision. Thus the whole procedure terminates, including when there are no solutions.

### Correctness and minimality

Equation (16) proves that Step 4 decides coverage exactly and that Step 6 produces valid defining formulas.

Coverage is monotone in the selected view subset: a formula can ignore newly available relation names.

Consequently, testing immediate deletions suffices for inclusion-minimality. If some proper subset \(I\subsetneq J\) covered all tasks, choose \(v\in J\setminus I\). Monotonicity would make \(J\setminus\{v\}\) cover them too.

Conversely, an inclusion-minimal covering subset has no covering immediate deletion. Thus Step 5 returns every and only the requested minimal subsets.

If any subset covers, the full menu covers by monotonicity. Since the menu is finite, every covering subset has an inclusion-minimal covering subset. Therefore the returned list is empty exactly when the full menu fails.

If there are no tasks, every subset covers vacuously, so the unique minimal subset is \(\varnothing\). The returned list is then \([\varnothing]\), not the empty list.

As an independent final check on any returned formula, substitute the original MSO view definitions and decide the validity of

\[
\forall\bar x\,
\bigl(\varphi_{J,\tau}^{\rho}(\bar x)
\leftrightarrow\tau(\bar x)\bigr)
\]

over words. The quantifier prefix is absent for a Boolean task.

## 8. Requested controls

### 8.1 Length is determined, but parity is not FO-definable from order

Take \(A=\{a\}\), no view predicates, and the Boolean task that the length is even.

The ordered structure determines the input \(a^n\) up to isomorphism: a finite linear order has a unique order type for each cardinality.

The task is MSO-definable, including at length zero. For example,

\[
\begin{aligned}
\exists X\bigl[
&\forall x(\operatorname{First}(x)\longrightarrow X(x))\\
{}\land{}&
\forall x\forall y\,
(\operatorname{Succ}(x,y)\longrightarrow
 (X(x)\leftrightarrow\neg X(y)))\\
{}\land{}&
\forall x(\operatorname{Last}(x)\longrightarrow\neg X(x))
\bigr].
\end{aligned}
\tag{19}
\]

Here

\[
\begin{aligned}
\operatorname{First}(x)&:=\neg\exists y(y<x),\\
\operatorname{Last}(x)&:=\neg\exists y(x<y),\\
\operatorname{Succ}(x,y)&:=x<y\land
\neg\exists z(x<z\land z<y).
\end{aligned}
\]

On a nonempty input, (19) forces \(X\) to hold exactly at odd-numbered positions, and hence forces the last position to have even index. On the empty word, all three universal clauses hold.

No FO sentence using order alone defines this task. This is the finite-order parity lower bound, for example Libkin [2], Corollary 3.12. Allowing the empty word cannot provide a definition that fails to exist already on the nonempty inputs.

The view-selection procedure therefore rejects the empty menu for this task, despite the order's determining the whole unary-alphabet input up to isomorphism.

### 8.2 Two individually insufficient bit views jointly suffice

Use the alphabet

\[
A=\{a_{00},a_{01},a_{10},a_{11}\}.
\]

Let the first view supply the one unary predicate

\[
P(x):=P_{a_{10}}(x)\lor P_{a_{11}}(x),
\]

and the second supply

\[
Q(x):=P_{a_{01}}(x)\lor P_{a_{11}}(x).
\]

The task is

\[
\tau(x):=P_{a_{01}}(x)\lor P_{a_{10}}(x).
\]

Both views together define it by

\[
\boxed{
(P(x)\land\neg Q(x))
\lor
(\neg P(x)\land Q(x)).
}
\tag{20}
\]

With only \(P\), the one-position inputs \(a_{00}\) and \(a_{01}\) have identical visible structures and opposite task values.

With only \(Q\), the one-position inputs \(a_{00}\) and \(a_{10}\) have identical visible structures and opposite task values.

An FO formula has the same truth value on identical visible structures with the same assigned position. Therefore neither individual view covers the task. Their empty subset also fails.

The unique minimal solution is the pair of views, with formula (20). Thus one must test joint expressibility for subsets; singleton coverage followed by set cover would miss this solution.

## 9. Obligation status

| Requested obligation | Resolution |
| --- | --- |
| Decide coverage for arbitrary selected unary/binary MSO views | Lemmas 1–2 and separation equivalence (16) |
| Terminate on negative instances | Place–Zeitoun separation decision after the exact transfer |
| Return defining formulas | Constructive separation and substitution (17) |
| Return every inclusion-minimal covering subset | Finite enumeration and immediate-deletion test |
| Return an empty list exactly when the full menu fails | Monotonicity and finite minimal-subset argument |
| Justify unary annotated images | MSO construction (15) and letter projection |
| Justify transfer to binary views | Effective bounded-cut-class argument and FO reconstruction (12) |
| Preserve the exact reader vocabulary | All annotation bits expand to FO formulas in selected original names |
| Include the empty word | Separate Boolean value and formula (18) |
| Include coincident tuple positions | Marker sets in (13), allowing both indices at one position |
| Give the length/parity control | Formula (19) and the cited FO lower bound |
| Give the positive joint-coverage control | The two-bit example and formula (20) |

**No obligations in Q11-request-02.md remain open.**

## References

[1] Thomas Place and Marc Zeitoun. *Separating Regular Languages with First-Order Logic*. Logical Methods in Computer Science **12**(1:5), 2016, pp. 1–30. Theorem 3.2, p. 7; Corollary 6.2, p. 15. Word vocabulary: Section 3, p. 6. Nonempty-word convention: Section 2, p. 5. [Published article](https://lmcs.episciences.org/1628). [Published PDF](https://lmcs.episciences.org/1628/pdf). [DOI](https://doi.org/10.2168/LMCS-12(1:5)2016). This is the journal version of the cited CSL-LICS 2014 paper.

[2] Leonid Libkin. *Elements of Finite Model Theory*. Springer, 2004. Theorem 7.21, p. 124, for MSO and regular word languages; Corollary 3.12, p. 33, for the finite-order parity lower bound. [Author-hosted PDF](https://www.cs.toronto.edu/~libkin/fmt/fmt.pdf). [Publisher DOI](https://doi.org/10.1007/978-3-662-07003-1).
