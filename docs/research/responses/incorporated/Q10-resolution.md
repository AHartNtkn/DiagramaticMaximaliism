# Q10 resolution · No finite basis for power-cycle queries

**Status: resolved negatively.** For every finite set of positive indices \(K\), there is an explicitly computable prime \(p\) such that \(E_p\) has no uniform first-order definition in \((<,S,(E_k)_{k\in K})\) over all finite ordered permutations. The proof already works on the cyclic-advance-by-one permutations specified in the request.

## 1. The theorem and the explicit prime

For a permutation \(\sigma\) of a finite linearly ordered set \(A\), write

\[
S(a,b)\iff \sigma(a)=b,
\qquad
E_k(a,b)\iff a\text{ and }b\text{ belong to the same cycle of }\sigma^k.
\]

The signature is relational: \(S\) and the \(E_k\) are binary relation symbols, and \(<\) is the given strict linear order. Equality is available. Formulas have no parameters or additional constant symbols.

**Theorem.** Let \(K\subseteq\mathbb N_{\ge1}\) be finite. Put

\[
M=\prod_{k\in K}k,
\]

with the empty product equal to \(1\). For every prime \(p\) with \(p\nmid M\), the relation \(E_p\) is not uniformly first-order definable from \(<,S,(E_k)_{k\in K}\).

In particular, make the explicit choice

\[
\boxed{p=\text{the least prime divisor of }M+1.}
\tag{1}
\]

This prime can be computed by taking the least integer \(d\ge2\) dividing \(M+1\): that least divisor is prime, since a proper prime divisor of a composite \(d\) would be a smaller divisor of \(M+1\). Moreover, \(p\nmid M\), because a divisor of both \(M\) and \(M+1\) divides \(1\).

Thus no finite \(K\) generates all of the relations \(E_m\).

## 2. Evaluate the queries on cyclic advance by one

Let \(L_n\) be the linear order on \(\{0,\ldots,n-1\}\), for \(n\ge1\), and define

\[
\sigma_n(i)=i+1\pmod n.
\]

Let \(\mathcal C_n^K\) be the expansion of \(L_n\) by the graph of \(\sigma_n\) and the relations \(E_k\) for \(k\in K\).

For every positive integer \(k\), let \(E_{k,n}\) denote the cycle relation of \(\sigma_n^k\), whether or not \(k\in K\). Then

\[
E_{k,n}(i,j)
\iff \gcd(n,k)\mid(j-i).
\tag{2}
\]

**Proof.** Repeated application of \(\sigma_n^k\) sends \(i\) to \(i+tk\pmod n\). Hence \(i,j\) belong to the same cycle exactly when

\[
tk\equiv j-i\pmod n
\]

has an integer solution \(t\). If such a solution exists, \(\gcd(n,k)\) divides \(j-i\). Conversely, let \(d=\gcd(n,k)\) and suppose \(j-i=cd\). Bézout's identity gives integers \(u,v\) with \(uk+vn=d\); multiplication by \(c\) gives the required solution \(t=cu\). An integer solution can be made nonnegative by adding a sufficiently large multiple of \(n\), so it indeed describes forward iteration. This proves (2).

Consequently, if

\[
\gcd(n,M)=1,
\tag{3}
\]

then \(\gcd(n,k)=1\) for every \(k\in K\), and every named \(E_k\) is the universal binary relation.

For the selected prime \(p\), equation (2) gives

\[
E_{p,n}\text{ is universal}
\iff p\nmid n.
\tag{4}
\]

If \(p\nmid n\), the gcd is \(1\). If \(p\mid n\), the gcd is \(p\), and \(\sigma_n^p\) has exactly \(p\) cycles, consisting of the positions with each residue modulo \(p\). In particular, positions \(0\) and \(1\) are not \(E_p\)-related.

All arithmetic in this section specifies finite structures and analyzes their relations. It is not added to the first-order signature.

## 3. Eliminate the named relations on the restricted family

On every \(\mathcal C_n^K\), the relation \(S\) is defined from the order alone by

\[
\begin{aligned}
\operatorname{Next}(x,y)
&:=x<y\;\wedge\;\neg\exists z\,(x<z\wedge z<y),\\
\operatorname{First}(y)
&:=\neg\exists z\,(z<y),\\
\operatorname{Last}(x)
&:=\neg\exists z\,(x<z),\\
\operatorname{CycSucc}(x,y)
&:=\operatorname{Next}(x,y)
\;\vee\;
\bigl(\operatorname{Last}(x)\wedge\operatorname{First}(y)\bigr).
\end{aligned}
\tag{5}
\]

The final disjunct gives the edge from the greatest element to the least. It also gives the self-loop when \(n=1\). These are abbreviations for formulas, not additional relation or constant symbols.

Given any formula \(\varphi\) in the original signature, form a pure-order formula \(\varphi^\circ\) by replacing every atom \(S(u,v)\) with \(\operatorname{CycSucc}(u,v)\), every atom \(E_k(u,v)\) with \(u=u\), and leaving order, equality, Boolean operations and quantifiers unchanged. Rename bound variables in the replacements to avoid capture.

Induction on the formula proves that, whenever (3) holds, for every assignment \(\bar a\),

\[
\mathcal C_n^K\models\varphi(\bar a)
\iff L_n\models\varphi^\circ(\bar a).
\tag{6}
\]

Suppose, toward a contradiction, that \(\varphi(x,y)\) uniformly defines \(E_p\). Define the pure-order sentence

\[
\theta:=\forall x\,\forall y\,\varphi^\circ(x,y).
\tag{7}
\]

Equations (4) and (6) imply, for every \(n\ge1\) coprime to \(M\),

\[
L_n\models\theta\iff p\nmid n.
\tag{8}
\]

There is no assertion about \(\theta\)'s value at other lengths, and none is needed.

## 4. The finite-order indistinguishability argument

Let \(\operatorname{qr}(\theta)\) denote the maximum depth of nested quantifiers. The following is the finite-order Ehrenfeucht–Fraïssé argument; the game-to-formula correspondence and a sufficient bound \(2^q\) are stated in Libkin [1], slides 17–19. We give the slightly sharper bound directly.

**Lemma.** If \(a,b\ge2^q-1\), then \(L_a,L_b\) satisfy the same first-order sentences of quantifier rank at most \(q\).

**Proof.** In the \(q\)-round game, preserve the order and equality of selected elements. With \(r\) rounds left, maintain that corresponding gaps of unselected elements have equal sizes or both have size at least

\[
T_r=2^r-1.
\]

This holds initially. Repeat an existing match when a selected element is chosen again. In equal gaps, respond at the same position. Otherwise both gaps have size at least \(T_r=2T_{r-1}+1\). If the chosen position leaves fewer than \(T_{r-1}\) elements on one side, copy that side's size; both opposite sides have at least \(T_{r-1}\) elements. If both sides have at least \(T_{r-1}\) elements, respond with exactly \(T_{r-1}\) elements to the left; the right side also has at least that many. The invariant persists. At the end the matches preserve equality and order, so Duplicator wins. The Ehrenfeucht–Fraïssé theorem gives the conclusion. \(\square\)

Now set \(q=\operatorname{qr}(\theta)\). For any integer \(t\ge0\), put

\[
n_0=p(Mt+1),\qquad n_1=p(Mt+1)+M.
\tag{9}
\]

Both lengths satisfy the restriction (3), because

\[
\gcd(n_0,M)=\gcd(p,M)=1,
\qquad
\gcd(n_1,M)=\gcd(n_0,M)=1.
\tag{10}
\]

But

\[
p\mid n_0,
\qquad
n_1\equiv M\not\equiv0\pmod p.
\tag{11}
\]

Take, explicitly, \(t=2^q\). Both lengths exceed \(2^q-1\), so the lemma gives

\[
L_{n_0}\models\theta\iff L_{n_1}\models\theta.
\tag{12}
\]

Equation (8), together with (10)–(11), requires \(\theta\) to be false in \(L_{n_0}\) and true in \(L_{n_1}\). This contradicts (12), proving the theorem.

For a quantitative version, if the proposed binary definition has quantifier rank \(r\), then the translation (5)–(6) has rank at most \(r+1\), and (7) has rank at most \(r+3\). Thus the two explicit lengths

\[
n_0=p\bigl(M2^{r+3}+1\bigr),\qquad n_1=n_0+M
\]

already force the contradiction for every proposed definition of rank at most \(r\).

## 5. Why restriction is sufficient, and what is resolved

A uniform definition valid on all finite ordered permutations must be valid on every \(\mathcal C_n^K\) satisfying (3). The proof produces a contradiction using only such permutations. The restricted family need not itself be first-order definable: we select its members externally and apply the alleged definition to them.

The comparison with long finite orders is exact. Every pure-order sentence of fixed quantifier rank has one truth value on all sufficiently large finite orders, by the lemma. On the restricted lengths, (8) would force two different truth values at arbitrarily large lengths. The relation \(S\) cannot prevent this reduction, since (5) defines it from the order, and every named \(E_k\) is universal there.

When \(K=\varnothing\), the construction gives \(M=1\), \(p=2\), \(n_0=2(t+1)\), and \(n_1=n_0+1\): the usual even/odd obstruction. The same construction applies when \(K=\{1\}\); naming \(E_1\) does not yield a finite basis.

Finite sequences of auxiliary first-order definitions do not alter the conclusion: substituting each defining formula into subsequent formulas produces a single first-order formula in the original signature.

The requested issues are therefore all decided:

| Requirement | Resolution |
|---|---|
| Does a finite index set generate every \(E_m\)? | No, by the theorem. |
| Explicit prime for each finite \(K\) | Least prime divisor of \(1+\prod_{k\in K}k\), with empty product \(1\). |
| Finite-model exclusion of \(E_p\) | Equations (7)–(12) and the finite-order game lemma. |
| Test on cyclic advance by one at coprime lengths | Equations (2)–(6). |
| Why the restricted lower bound suffices | Any globally valid definition must remain valid on the selected permutations. |
| Comparison with sufficiently long finite orders | Fixed quantifier rank cannot distinguish the two lengths in (9) once both exceed the threshold. |

This settles the stated finite-basis problem for the family \(\{E_m:m\ge1\}\) under uniform first-order definability. No issue from the request remains open.

## Reference

[1] Leonid Libkin, *The Finite Model Theory Toolbox of a Database Theoretician*, PODS 2009, slides 17–19: the Ehrenfeucht–Fraïssé theorem and indistinguishability of sufficiently long finite linear orders. [Author-hosted slides](https://homepages.inf.ed.ac.uk/libkin/papers/fmt-pods09-talk.pdf).
