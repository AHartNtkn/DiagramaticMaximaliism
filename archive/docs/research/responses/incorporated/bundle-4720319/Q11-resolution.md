# Q11 — Complete resolution: incomparable first-order permutation queries

## Result

For the signatures and uniform first-order query language in Q11-request-01.md, the two views are incomparable. Every requested definability verdict is settled:

| View | Signature, with equality | Same directed cycle | Inversion |
| --- | --- | --- | --- |
| Wiring | \(\{<,S\}\) | Not first-order definable | First-order definable |
| Cycle | \(\{S,E\}\) | First-order definable | Not first-order definable |
| Combined | \(\{<,S,E\}\) | First-order definable | First-order definable |

The proofs below apply to all finite permutations of unbounded size. The wiring lower bound already holds on the permutations that advance two positions cyclically. The cycle-view lower bound has a witness for every size \(n\ge2\).

## 1. Structures and query semantics

For \(n\ge1\), write \([n]=\{1,\ldots,n\}\). Given a permutation \(\sigma:[n]\to[n]\), define

\[
S_\sigma(a,b)\iff \sigma(a)=b,
\]

\[
E_\sigma(a,b)\iff
\text{there exists an integer }k\ge0\text{ such that }\sigma^k(a)=b,
\]

and

\[
I_\sigma(a,b)\iff
a<b\ \land\ \sigma(b)<\sigma(a).
\]

The definition of \(E_\sigma\) here specifies the mathematical query; it does not claim that the quantification over iteration lengths is available in first-order logic.

The three structures assigned to \(\sigma\) are

\[
W_\sigma=([n],<,S_\sigma),\qquad
C_\sigma=([n],S_\sigma,E_\sigma),\qquad
B_\sigma=([n],<,S_\sigma,E_\sigma).
\]

In \(C_\sigma\), the usual order on \([n]\) is used externally to specify the target query \(I_\sigma\); it is not a relation available to formulas. Numeric element labels in this proof are metanotation, not constant symbols. Supplying two element names means assigning values to the two free query variables. It supplies neither an order on names nor a constant for every element.

“Two free variables” allows additional bound variables; it does not restrict the language to the two-variable fragment of first-order logic.

## 2. All positive entries

In the wiring and combined signatures, inversion is defined by

\[
\boxed{
\iota(x,y):=
x<y\ \land\
\exists u\,\exists v\,
\bigl(S(x,u)\land S(y,v)\land v<u\bigr).
}
\]

Because \(S\) is the graph of a permutation, the conjunction forces \(u=\sigma(x)\) and \(v=\sigma(y)\). Thus \(\iota(x,y)\) holds exactly when \(x<y\) and \(\sigma(y)<\sigma(x)\). The formula has precisely the two free variables \(x,y\), uses no constants or arithmetic, and is independent of \(n\).

In the cycle and combined signatures, same-cycle membership is defined by

\[
\boxed{\varepsilon(x,y):=E(x,y).}
\]

This proves all four positive entries.

## 3. Inversion is not definable in the cycle view

Fix any \(n\ge2\), and choose

\[
\sigma=(1\ 2\ \cdots\ n).
\]

Thus \(\sigma(t)=t+1\) for \(t<n\), and \(\sigma(n)=1\). Since this permutation has one directed cycle, \(E_\sigma\) is true of every ordered pair.

The bijection

\[
f:[n]\longrightarrow[n],\qquad f(t)=\sigma(t)
\]

is an automorphism of \(C_\sigma\). Indeed,

\[
\begin{aligned}
S_\sigma(f(a),f(b))
&\iff \sigma(\sigma(a))=\sigma(b)\\
&\iff \sigma(a)=b\\
&\iff S_\sigma(a,b),
\end{aligned}
\]

where the middle equivalence uses injectivity of \(\sigma\). The map also preserves equality and the universal relation \(E_\sigma\).

Every first-order formula is invariant under this automorphism:

\[
C_\sigma\models\psi(a,b)
\iff
C_\sigma\models\psi(f(a),f(b)).
\]

For completeness, this follows by induction on formulas. Atomic formulas are preserved by the definition of automorphism. Boolean operations preserve the equivalence. For an existential quantifier, a witness \(c\) is transported to \(f(c)\), and the converse uses \(f^{-1}\); universal quantifiers follow likewise.

But the desired inversion query is not preserved:

\[
I_\sigma(1,n)=\text{true},
\]

because \(1<n\) and

\[
\sigma(n)=1<2=\sigma(1).
\]

On the other hand,

\[
I_\sigma(f(1),f(n))
=I_\sigma(2,1)
=\text{false},
\]

because \(2<1\) is false.

Consequently, no formula in \(\{S,E\}\) defines inversion. This obstruction holds for every \(n\ge2\), so it supplies witnesses of arbitrarily large finite size. Query arguments do not invalidate the proof: the automorphism transports the assigned pair \((1,n)\) to the assigned pair \((2,1)\), and there are no constants required to remain fixed.

## 4. Same-cycle membership is not definable in the wiring view

### 4.1 Define the test permutations using order alone

In the pure order signature \(\{<\}\), introduce the following abbreviations:

\[
\begin{aligned}
\operatorname{Min}(x)
&:=\neg\exists z\,(z<x),\\
\operatorname{Max}(x)
&:=\neg\exists z\,(x<z),\\
\operatorname{Succ}(x,y)
&:=x<y\land
   \neg\exists z\,(x<z\land z<y),\\
R(x,y)
&:=\operatorname{Succ}(x,y)
   \lor\bigl(\operatorname{Max}(x)\land\operatorname{Min}(y)\bigr),\\
D(x,y)
&:=\exists z\,\bigl(R(x,z)\land R(z,y)\bigr).
\end{aligned}
\]

Each abbreviation expands to a first-order formula using only order and equality. Bound variables are renamed freshly whenever an abbreviation is substituted.

On the nonempty finite linear order

\[
L_n=([n],<),
\]

\(R\) defines advancement by one position cyclically, including the step from the greatest element to the least. Therefore \(D\) defines the graph of the permutation

\[
\tau_n(t)=1+\bigl((t-1+2)\bmod n\bigr).
\]

The modular expression describes the selected permutation mathematically. The defining formula \(D\) uses no arithmetic.

For \(n=1\), both \(R\) and \(D\) are the identity relation on the singleton. For \(n=2\), \(R\) is the transposition and \(D\) is the identity permutation. Thus the construction is valid at every permitted size.

### 4.2 The distinguished positions are the two endpoints

Choose the least and greatest positions. They are selected uniformly by \(\operatorname{Min}(a)\) and \(\operatorname{Max}(b)\).

For these positions,

\[
\boxed{E_{\tau_n}(1,n)\iff n\text{ is odd}.}
\tag{1}
\]

To prove (1), first suppose \(n\) is odd. Applying \(\tau_n\) exactly \((n-1)/2\) times to \(1\) reaches \(n\), since

\[
1+2\frac{n-1}{2}=n.
\]

For \(n=1\), this is zero iterations, and the two endpoints are the same element.

If \(n\) is even, adding two modulo \(n\) preserves the parity of position labels. Therefore the odd position \(1\) cannot reach the even position \(n\).

The full cycle decompositions agree with this calculation. For odd \(n\ge3\), there is the single cycle

\[
(1\ 3\ \cdots\ n\ 2\ 4\ \cdots\ n-1).
\]

For even \(n\), there are the two cycles

\[
(1\ 3\ \cdots\ n-1)
\qquad\text{and}\qquad
(2\ 4\ \cdots\ n).
\]

In particular, at \(n=2\) these are two fixed-point cycles.

### 4.3 Translate an alleged cycle-membership formula

Suppose there were a uniform first-order formula \(\varphi(x,y)\) in \(\{<,S\}\) such that, for every finite permutation \(\sigma\),

\[
W_\sigma\models\varphi(a,b)
\iff E_\sigma(a,b).
\]

Construct \(\varphi^\sharp(x,y)\) by replacing each atomic subformula \(S(u,v)\) by \(D(u,v)\). Leave order atoms, equality atoms, Boolean operations, and quantifiers unchanged, renaming bound variables to prevent capture.

This is a uniform syntactic substitution of a fixed formula. It introduces no arithmetic, constants, second-order quantification, or transitive closure.

Induction on formulas gives

\[
L_n\models\varphi^\sharp(a,b)
\iff
W_{\tau_n}\models\varphi(a,b).
\tag{2}
\]

For an \(S\)-atom, (2) is exactly the definition of \(D\). The order and equality cases are unchanged. The Boolean cases follow from their truth conditions. Quantifiers range over the same set \([n]\) on both sides, so the inductive equivalence also holds for quantified formulas.

Now form the pure-order sentence

\[
\boxed{
\Theta:=
\exists a\,\exists b\,
\bigl(
\operatorname{Min}(a)\land
\operatorname{Max}(b)\land
\varphi^\sharp(a,b)
\bigr).
}
\]

A nonempty finite linear order has unique endpoints. Combining (1), (2), and the assumed correctness of \(\varphi\),

\[
\begin{aligned}
L_n\models\Theta
&\iff W_{\tau_n}\models\varphi(1,n)\\
&\iff E_{\tau_n}(1,n)\\
&\iff n\text{ is odd}.
\end{aligned}
\tag{3}
\]

Although endpoints are used to choose the query arguments, they are bound by quantifiers in \(\Theta\). The resulting sentence has no parameters or constants.

### 4.4 Apply the published finite-order lower bound

Libkin, *Elements of Finite Model Theory* (Springer, 2004), Corollary 3.12, printed p. 33, proves that even cardinality is not first-order definable over finite linear orders [1]. Odd cardinality is therefore also undefinable, since negating an odd-cardinality definition would define even cardinality.

The hypotheses match (3): \(\Theta\) is one first-order sentence in the pure strict-order signature, and \(L_n\) ranges over all nonempty finite orders up to isomorphism. The permutation relation has been eliminated by the explicit formula substitution. Thus (3) contradicts the cited corollary, and the alleged \(\varphi\) cannot exist.

The contradiction can also be exhibited at arbitrarily large sizes. If \(\varphi\) has quantifier rank \(q\), the formulas above give

\[
\operatorname{qr}(D)=2,\qquad
\operatorname{qr}(\varphi^\sharp)\le q+2,\qquad
\operatorname{qr}(\Theta)\le q+4.
\]

Libkin's Theorem 3.6 and the Ehrenfeucht–Fraïssé Theorem 3.9 imply this sufficient bound: two pure finite linear orders whose cardinalities exceed \(2^r\) agree on all sentences of quantifier rank at most \(r\) [1].

Take \(r=q+4\) and any even \(N>2^r\). The orders \(L_N\) and \(L_{N+1}\) must agree on \(\Theta\), while (3) requires them to disagree. Such even \(N\) can be arbitrarily large. These yield the required finite-permutation witnesses \(W_{\tau_N}\) and \(W_{\tau_{N+1}}\).

## 5. What the separation establishes

The two negative results have different causes.

**The supplied order enables inversion.** The formula \(\iota\) compares both the input positions and their images. The cycle signature does not make those comparisons available, and the cycle rotation in Section 3 preserves every supplied relation while changing the required inversion answer.

**The supplied cycle relation enables same-cycle membership.** The relation \(E_\sigma\) is mathematically determined by \(S_\sigma\), but Section 4 proves that no uniform first-order formula reconstructs it, even when the full order is available. Supplying \(E\) therefore adds first-order expressive power.

More formally, let \(\mathcal Q_W,\mathcal Q_C,\mathcal Q_B\) denote the binary queries on the stated named permutations definable in the wiring, cycle, and combined signatures. The proved witnesses give

\[
I\in\mathcal Q_W\setminus\mathcal Q_C,
\qquad
E\in\mathcal Q_C\setminus\mathcal Q_W.
\]

Hence the first two query classes are incomparable. Signature inclusion and these same witnesses also give

\[
\mathcal Q_W\subsetneq\mathcal Q_B,
\qquad
\mathcal Q_C\subsetneq\mathcal Q_B.
\]

The presence of the full graph \(S_\sigma\) faithfully specifies the named permutation in both views. It does not supply a first-order formula for every query determined by that permutation. These conclusions concern exactly the stipulated signatures and query language.

## 6. Obligation status

| Obligation in the request | Resolution |
| --- | --- |
| Define inversion in the wiring view | Explicit formula in Section 2 |
| Define same-cycle membership in the cycle view | Atomic formula in Section 2 |
| Decide both queries in the combined signature | Both formulas in Section 2 |
| Refute cycle-view definability of inversion over unbounded finite sizes | Automorphism witnesses for every \(n\ge2\), Section 3 |
| Refute wiring-view definability of cycle membership over unbounded finite sizes | Parity reduction and arbitrary-size witnesses, Section 4 |
| Test advancement by two positions cyclically | Explicit pure-order definition and cycle analysis, Sections 4.1–4.2 |
| Justify distinguished positions | Quantifier-defined least and greatest positions, Section 4.2 |
| Justify the reduction to pure finite linear orders | Formula substitution and satisfaction induction, Section 4.3 |
| Cite and match the lower bound | Libkin's results and matched hypotheses, Section 4.4 |
| Identify the contribution of each supplied relation | Section 5 |

**No obligations from Q11-request-01.md remain open.**

## Reference

[1] Leonid Libkin. *Elements of Finite Model Theory*. Texts in Theoretical Computer Science: An EATCS Series. Springer, 2004. Corollary 3.12, p. 33; Theorem 3.6, p. 29; Theorem 3.9, p. 32. [Author-hosted PDF](https://www.cs.toronto.edu/~libkin/fmt/fmt.pdf). [Publisher record and DOI](https://doi.org/10.1007/978-3-662-07003-1).
