# Q46 — A terminating decision procedure and a minimum-axis construction

## Result

**The endpoint in Q46-request-01 is decidable. On every feasible input, the least number of axes and semialgebraic descriptions of all required maps, with real algebraic coefficients, are computable.**

No dimension budget, source Gram basis, or proposed pattern of shared axes is required.

The missing ingredient is the following stronger auxiliary result.

> **Finite-rank decision theorem.** Let \(A,B\) be nonempty semialgebraic sets given over the real algebraic numbers, and let \(H:A\times B\to\mathbb R\) be a continuous semialgebraic function given over that field. There is an algorithm deciding whether
> \[
> \sup_{n,\ a_1,\ldots,a_n\in A,\ b_1,\ldots,b_n\in B}
> \operatorname{rank}[H(a_i,b_j)]_{i,j=1}^{n}
> \]
> is finite. If it is finite, its exact value and a factorization by finitely many semialgebraic scalar functions are computable.

Sections 1–4 prove this theorem, including the stopping test. Sections 5–8 turn it into the requested decision and optimization procedure. Section 9 checks the controls.

Two published results are used at specific points:

- A computable finite differentiability threshold for a semialgebraic function to be analytic: El-Siblani–Kurdyka [2].
- Separation of variables for algebraic functions with separated singularities: Oleinikov [3].

The algebraic test below computes the actual ramification and pole loci through normalization. A polynomial discriminant alone is insufficient. The proof also explains the separation criterion directly.

## 1. Rank of a function of two variables

For an arbitrary function \(H:A\times B\to\mathbb R\), define
\[
\operatorname{rk}H
=\dim_{\mathbb R}\operatorname{span}\{H(a,-):a\in A\},
\]
allowing the value \(+\infty\).

This equals the supremum of the ranks of its finite evaluation matrices. In particular,
\[
\operatorname{rk}H\le r
\quad\Longleftrightarrow\quad
\det[H(a_i,b_j)]_{i,j=1}^{r+1}=0
\quad\text{for all }a_i,b_j.
\tag{1}
\]

To justify the equality, finitely many linearly independent functions admit an invertible evaluation matrix: the evaluation functionals span the dual of their finite-dimensional span, since a function vanishing at every argument is the zero function.

If the rank is \(r>0\), choose \(a_1,\ldots,a_r\) and \(b_1,\ldots,b_r\) such that
\[
M=[H(a_i,b_j)]_{i,j=1}^{r}
\]
is invertible. Then
\[
H(a,b)
=
\begin{bmatrix}H(a,b_1)&\cdots&H(a,b_r)\end{bmatrix}
M^{-1}
\begin{bmatrix}H(a_1,b)\\ \vdots\\H(a_r,b)\end{bmatrix}.
\tag{2}
\]

Indeed, the functions \(H(a_i,-)\) form a basis, and their coefficients are determined by evaluation at the \(b_j\).

For continuous semialgebraic \(H\), the functions in this factorization are continuous and semialgebraic. If the defining coefficients are real algebraic, the sample points can also be chosen real algebraic: the invertibility condition defines a nonempty semialgebraic set over that field, and real algebraic sampling applies [1].

For any specified \(r\), condition (1) is a first-order sentence over the reals and can be decided by quantifier elimination. Its successive use becomes a terminating rank algorithm only after finite rank has been established. The next three sections provide that establishment.

## 2. A finite-rank test on a connected Nash product

Let \(U\subset\mathbb R^p\) and \(V\subset\mathbb R^q\) be nonempty connected open semialgebraic sets, with \(p,q>0\). Suppose
\[
H:U\times V\to\mathbb R
\]
is Nash, meaning real analytic and semialgebraic.

### 2.1. An algebraic equation for the selected function

Work over the computable algebraically closed field \(k=\overline{\mathbb Q}\), embedded in \(\mathbb C\). Compute an absolutely irreducible polynomial
\[
P(x,y,T)=a_m(x,y)T^m+\cdots+a_0(x,y)
\in k[x,y,T]
\tag{3}
\]
vanishing on the graph of \(H\).

Here is an explicit way to obtain it. First eliminate quantifiers from a graph formula. Multiply its nonzero, nonconstant atomic polynomials to obtain a nonzero polynomial vanishing on the graph. At each graph point at least one of those polynomials must vanish: otherwise every atomic sign would remain unchanged in an ambient neighborhood, and the graph would include an open subset of the space of \((x,y,T)\), contrary to single-valuedness. Factor the resulting polynomial over \(k\), and use real quantifier elimination on real and imaginary parts to select a factor vanishing identically on the graph.

Such a factor exists because the restrictions of the factors are analytic on connected \(U\times V\), and their product vanishes identically. A finite product of nonzero analytic functions cannot vanish identically there. A selected factor cannot depend only on \(x,y\), since a nonzero polynomial in \(x,y\) does not vanish on a nonempty open subset.

Absolute factorization itself is effective: test the finitely many possible positive factor degrees, express coefficient comparison using real and imaginary parts, and apply real quantifier elimination and algebraic sampling. Repeating a successful factorization reduces the degrees and terminates.

Let
\[
A=k[x_1,\ldots,x_p,y_1,\ldots,y_q],
\qquad L=k(x,y)[T]/(P).
\]
Write \(h\in L\) for the class of \(T\). The selected Nash germ gives an embedding of \(L\) into the field of meromorphic germs, sending \(h\) to the germ of \(H\).

### 2.2. Compute the actual algebraic bad locus

Let \(B\) be the integral closure of \(A\) in \(L\), with its finite morphism
\[
\pi:\operatorname{Spec}B\longrightarrow\operatorname{Spec}A.
\]

Define
\[
\Delta=\pi\bigl(
\{\pi\text{ is not étale}\}
\ \cup\
\{h\text{ is not regular}\}
\bigr).
\tag{4}
\]

The second set records poles of the rational function \(h\) on the normalization. Both sets are algebraic and their image is closed, because \(\pi\) is finite.

The following finite polynomial operations compute \(\Delta\).

1. **Obtain an integral generator.** Put \(t=a_mh\). It satisfies the monic equation
   \[
   Q(Z)=Z^m+\sum_{j=0}^{m-1}a_j a_m^{m-1-j}Z^j.
   \tag{5}
   \]
   The domain \(R=A[Z]/(Q)\) is finite over \(A\) and has fraction field \(L\).

2. **Normalize.** Compute the normalization \(B\) of \(R\), retaining the images of \(A\) and \(t\). Normalization algorithms for affine algebras in characteristic zero terminate [4]. Since \(R\) is integral over \(A\), its normalization is exactly the integral closure of \(A\) in \(L\).

3. **Compute the non-étale locus.** Obtain a presentation
   \[
   B=A[z_1,\ldots,z_\ell]/(F_1,\ldots,F_s).
   \]
   In \(B\), let \(J\) be the ideal generated by the \(\ell\times\ell\) minors of the relative Jacobian
   \[
   \left(\frac{\partial F_i}{\partial z_j}\right)_{i,j}.
   \tag{6}
   \]
   Its zero set is the non-étale locus in this situation.

   For \(\ell=0\), the unique \(0\times0\) minor is \(1\), so \(J=B\).

   Here the qualification matters. Those minors in general detect failure of unramifiedness. In the present finite dominant map to affine space they detect failure of étaleness as well. At a closed point where the relative Jacobian has full rank, the tangent map to the smooth base is injective. The local dimension of the source equals the dimension \(p+q\) of the base. Its tangent dimension is consequently \(p+q\), so the source is smooth and the differential is an isomorphism. Conversely, an étale map has zero relative tangent space. This also follows from the normalization criterion in [6].

4. **Compute the pole locus.** Form the ideal quotient
   \[
   D=(a_mB:t)=\{b\in B:bt\in a_mB\}.
   \tag{7}
   \]
   The function \(h=t/a_m\) belongs to \(B_{\mathfrak q}\) exactly when some \(b\notin\mathfrak q\) satisfies \(bt\in a_mB\). Therefore its nonregular locus is \(V(D)\).

5. **Compute the image.** The reduced ideal of \(\Delta\) is
   \[
   E=\sqrt{(J\cap D)\cap A}.
   \tag{8}
   \]
   Indeed, \(V(J\cap D)=V(J)\cup V(D)\), and contraction gives the closed image under a finite morphism.

6. **Compute its irreducible algebraic subsets.** Obtain the minimal prime ideals
   \[
   \mathfrak p_1,\ldots,\mathfrak p_s
   \]
   of \(E\), and their elimination ideals in \(k[x]\) and \(k[y]\).

Normalization, factorization, radical and minimal-prime computation, ideal quotient, intersection, and elimination are terminating exact algebraic computations [4,7]. Only finite algebraic coefficient extensions are needed. There is no numerical approximation in this test.

### 2.3. The separation criterion

Accept the Nash product precisely when
\[
\boxed{\quad
\text{for every }j,\qquad
\mathfrak p_j\cap k[x]\ne(0)
\quad\text{or}\quad
\mathfrak p_j\cap k[y]\ne(0).
\quad}
\tag{9}
\]

An empty \(\Delta\) passes the test.

Equivalently, there are nonzero polynomials \(D_x(x)\), \(D_y(y)\) such that
\[
\Delta\subseteq
\bigl(V(D_x)\times\mathbb C^q\bigr)
\cup
\bigl(\mathbb C^p\times V(D_y)\bigr).
\tag{10}
\]

For (9) to imply (10), select a nonzero polynomial from one available elimination ideal for each \(\mathfrak p_j\), and multiply the selected polynomials in the respective variable groups. Conversely, an irreducible algebraic set lying in a union of two closed algebraic sets lies in one of them.

This is the separated-singularity criterion for finite algebraic separation of variables [3]. In this formulation no purity theorem or codimension assumption on \(\Delta\) is needed.

### 2.4. Proof that the criterion is exact

**Finite rank implies (10).** Apply (2). Its factors are algebraic functions of \(x\) alone or \(y\) alone. Remove finitely many hypersurfaces in \(x\)-space so that all the \(x\)-factors are regular on a common finite étale cover of the remaining open set. Leading coefficients and polynomial discriminants of their defining equations supply a sufficient set to remove. Do the same in \(y\)-space.

On the product of these covers, \(h\) is regular. The finite extension generated by \(h\) is an intermediate extension, so its normalization is finite étale on the same base open set. The function \(h\) is regular on that normalization: it is integral over the base after these restrictions and belongs to the intermediate field. Thus all points of \(\Delta\) lie over one of the removed hypersurfaces, proving (10).

**Condition (10) implies finite rank.** Set
\[
U_{\mathbb C}=\mathbb C^p\setminus V(D_x),
\qquad
V_{\mathbb C}=\mathbb C^q\setminus V(D_y).
\]
Over \(U_{\mathbb C}\times V_{\mathbb C}\), the map \(\pi\) is finite étale and \(h\) is regular.

The associated finite covering has a finite monodromy action of
\[
\pi_1(U_{\mathbb C}\times V_{\mathbb C})
=\pi_1(U_{\mathbb C})\times\pi_1(V_{\mathbb C}).
\]
Take the finite covers corresponding to the kernels of the two restricted permutation actions. The Riemann existence theorem makes these algebraic finite étale covers, say
\[
U'\longrightarrow U_{\mathbb C},
\qquad
V'\longrightarrow V_{\mathbb C};
\]
the precise comparison theorem is [5, Theorem 3.4].

Their product kills the full monodromy action. Consequently the pullback of \(\pi\) splits topologically into copies of \(U'\times V'\); full faithfulness in the Riemann existence theorem makes this an algebraic splitting. On the copy for any selected branch, \(h\) is a regular function.

Both \(U'\) and \(V'\) are affine, since they are finite over affine varieties. Therefore
\[
\mathcal O(U'\times V')
=\mathcal O(U')\otimes_{\mathbb C}\mathcal O(V').
\]
Every element of this tensor product is a finite sum of simple tensors. Taking local branches gives
\[
H(x,y)=\sum_{\nu=1}^{N}g_\nu(x)h_\nu(y)
\tag{11}
\]
on a nonempty Cartesian open neighborhood, for algebraic scalar functions in the separate variable groups.

One may choose that neighborhood around a real point of the original \(U\times V\) avoiding \(D_xD_y=0\). Such points exist because nonzero complex polynomials do not vanish on a real open set. The complex factorization makes every sufficiently large evaluation determinant zero; real evaluation matrices have the same rank over \(\mathbb R\) and \(\mathbb C\).

Finally, if a determinant of order \(N+1\) vanishes locally, it is an analytic function of its sample points on the connected domain
\[
U^{N+1}\times V^{N+1}.
\]
The analytic identity theorem makes it vanish throughout that domain. Hence \(\operatorname{rk}H\le N\) on all of \(U\times V\).

This proves the criterion. The covers used in the proof need not be constructed by the decision procedure: the finite algebraic test (9) already decides whether they imply finite rank.

### 2.5. Why a raw polynomial discriminant is wrong

For \(x,y>0\), the function
\[
H(x,y)=\sqrt{x}+\sqrt{y}
\]
has rank at most two. Its irreducible equation is
\[
P(T)=(T^2-x-y)^2-4xy,
\]
whose discriminant in \(T\) is
\[
4096x^2y^2(x-y)^2.
\]
The factor \(x-y\) records equality of values of distinct analytic branches. At a positive point with \(x=y\), the germs \(\sqrt{x}-\sqrt{y}\) and \(-\sqrt{x}+\sqrt{y}\) are distinct and analytic despite having equal values there. It is not an obstruction to finite rank.

Normalization and (4) remove this false obstruction. Oleinikov's singularities are defined using distinct regular germs, rather than distinct values [3].

The complex locus is essential too. The Nash function \(1/(1-xy)\) on \((-1/2,1/2)^2\) has no real singularity there, but has infinite rank. Its genuine pole hypersurface \(xy=1\) projects dominantly onto both variable groups, so (9) rejects it.

## 3. Continuous semialgebraic functions: detect and remove nonanalyticity

We now drop analyticity and retain continuity. First consider a continuous semialgebraic
\[
H:U\times V\to\mathbb R
\]
on connected open semialgebraic \(U\subset\mathbb R^p\), \(V\subset\mathbb R^q\), where \(p,q>0\).

### 3.1. Compute the exact nonanalytic locus

Obtain a nonzero polynomial \(P(x,y,T)\) vanishing on the graph, by the product-of-atomic-polynomials construction in Section 2.1. Put
\[
D_0=\deg P,\qquad
N=\left\lfloor\frac{D_0^7}{2}\right\rfloor+1.
\tag{12}
\]

El-Siblani–Kurdyka prove that a semialgebraic function satisfying an equation of total degree \(D_0\), if of class \(C^N\) with \(N>D_0^7/2\), is analytic [2]. Applying this on neighborhoods shows that the analytic locus is exactly the locus where \(H\) is locally \(C^N\).

That locus is computable by real quantifier elimination. No quantification over functions is needed. For example, the graph of the partial derivative in coordinate \(j\) is specified by the limit condition
\[
\forall\varepsilon>0\ \exists\delta>0\ \forall s:
\quad
0<|s|<\delta
\ \Longrightarrow\
\bigl|H(w+se_j)-H(w)-as\bigr|<\varepsilon|s|,
\tag{13}
\]
with the domain restriction included. The variable \(a\) is the derivative value. Substituting the graph formula of \(H\) turns this into a first-order formula over the reals.

Construct derivative graphs recursively up to the fixed order \(N\). Require that these derivatives exist throughout a neighborhood and are continuous there; continuity also has the quantified epsilon–delta definition. This gives a finite first-order formula for local \(C^N\) regularity.

Thus one computes the exact semialgebraic set
\[
S=\{(x,y)\in U\times V:
H\text{ is not analytic on any neighborhood of }(x,y)\}.
\tag{14}
\]

### 3.2. A finite test for removal in the separate variables

Compute a finite partition of \(S\) into connected Nash cells \(T_1,\ldots,T_s\). Nash cell decomposition and its construction by cylindrical algebraic decomposition are given in [1, Theorem 1.3].

For every \(T_j\), compute the two semialgebraic dimensions
\[
p_j=\dim \pi_U(T_j),\qquad
q_j=\dim \pi_V(T_j).
\]

Then there exist semialgebraic \(E\subset U\), \(F\subset V\) satisfying
\[
\dim E<p,\qquad \dim F<q,\qquad
S\subseteq(E\times V)\cup(U\times F)
\tag{15}
\]
if and only if
\[
\boxed{\qquad
\text{for every }j,\quad p_j<p\ \text{or}\ q_j<q.
\qquad}
\tag{16}
\]

**Proof of sufficiency.** Set
\[
E=\bigcup_{p_j<p}\pi_U(T_j),\qquad
F=\bigcup_{p_j=p}\pi_V(T_j).
\tag{17}
\]
Condition (16) gives the required dimension bounds and (15).

**Proof of necessity.** Suppose a connected Nash cell \(T\subset S\) has both projection dimensions full. For a lower-dimensional semialgebraic \(E\subset U\), its inverse image in \(T\) has empty interior in \(T\). Otherwise the projection to \(U\) would map a nonempty open part of \(T\) into a lower-dimensional set. In Nash coordinates on \(T\), all \(p\times p\) derivative minors would vanish on that open part. Analytic continuation on connected \(T\) would make them vanish everywhere, contradicting the full-dimensional image.

The inverse image is semialgebraic, so empty interior implies dimension smaller than \(\dim T\). The same reasoning applies to the inverse image of \(F\subset V\). Their union cannot equal \(T\). Thus (15) is impossible.

### 3.3. Failure of this test proves infinite rank

If \(H\) has finite rank, (2) expresses it as a finite sum of products of semialgebraic functions of the separate variables. Each such function is Nash off a lower-dimensional semialgebraic set. To see this, apply cylindrical Nash decomposition with the function value as the last coordinate: over every full-dimensional base cell the graph is a Nash section, and the complement of those base cells has smaller dimension. Taking the unions of the exceptional sets for these finitely many factors gives \(E,F\) satisfying (15).

Therefore failure of (16) proves
\[
\operatorname{rk}H=+\infty.
\tag{18}
\]

This step detects the obstruction in \(H(x,y)=\min(x,y)\): its nonanalytic locus is the diagonal, whose projections both have full dimension.

### 3.4. Success reduces the problem to finitely many Nash products

Suppose (16) succeeds. Replace \(E,F\) from (17) by their closures relative to \(U,V\), respectively. Closure preserves their smaller semialgebraic dimensions. Hence
\[
U_0=U\setminus\overline E,\qquad
V_0=V\setminus\overline F
\]
are dense open semialgebraic subsets.

Compute their finitely many connected components:
\[
U_0=\bigsqcup_{\alpha=1}^{a}U_\alpha,\qquad
V_0=\bigsqcup_{\beta=1}^{b}V_\beta.
\]
The restriction of \(H\) to every \(U_\alpha\times V_\beta\) is Nash. Apply the terminating test of Section 2 to each of them.

If any one has infinite rank, so does \(H\).

If all have finite ranks \(r_{\alpha\beta}\), put
\[
R=\sum_{\alpha,\beta}r_{\alpha\beta}.
\]
Any evaluation matrix with sample points in \(U_0,V_0\) can be partitioned according to those connected components. Its rank is at most the sum of the ranks of the resulting submatrices, hence at most \(R\).

Every evaluation determinant of order \(R+1\) therefore vanishes on
\[
U_0^{R+1}\times V_0^{R+1}.
\]
This subset is dense in \(U^{R+1}\times V^{R+1}\), and the determinant is continuous. It consequently vanishes everywhere. Thus \(H\) has finite rank on its original full domain.

This use of continuity handles all points removed in this step. No recursion on their lower-dimensional sets is required.

## 4. General semialgebraic domains and termination

Take finite Nash cell partitions
\[
A=\bigsqcup_{\alpha}A_\alpha,\qquad
B=\bigsqcup_{\beta}B_\beta.
\]
For each cell, use its effective Nash parametrization by \((-1,1)^p\) in its own dimension. These parametrizations exist and are obtained from cylindrical algebraic decomposition [1].

Every ordered pair \(A_\alpha,B_\beta\) gives a continuous semialgebraic function on a Cartesian product of open cubes.

- If either cell has dimension zero, it is a singleton and that restriction has rank at most one.
- Otherwise apply Section 3.

It is necessary to process every cell, including lower-dimensional cells of the original domains. A lower-dimensional connected part need not be a limit of a top-dimensional part.

Finite rank of every cell-pair restriction is equivalent to finite rank on \(A\times B\). One implication is restriction. For the other, partition any finite evaluation matrix by the cell labels of its row and column sample points and use
\[
\operatorname{rank}M
\le \sum_{\alpha,\beta}\operatorname{rank}M_{\alpha\beta}.
\tag{19}
\]
The right side has a finite uniform bound.

This proves the finite-rank decision theorem:

1. The initial cell partitions are finite.
2. The exact nonanalytic loci are computed using the fixed integer (12).
3. The projection-dimension tests are finite.
4. Each remaining Nash product is decided by the finite algebraic test (9).
5. All rank searches occur only after a positive finite-rank decision.

For the last step, test (1) for \(r=0,1,2,\ldots\). The first true sentence gives the exact rank. Its termination now follows from the preceding decision, rather than from an assumed dimension bound. Formula (2), obtained by algebraic sampling, gives a semialgebraic factorization.

## 5. Decide finite-dimensional Euclidean embeddability of the source

Choose a real algebraic anchor \(o\in X\). Define
\[
K(x,z)=\frac{d_X(o,x)^2+d_X(o,z)^2-d_X(x,z)^2}{2}.
\tag{20}
\]
This is a continuous semialgebraic symmetric function with real algebraic defining coefficients.

Apply Sections 1–4.

If \(K\) has infinite rank, no finite-dimensional Euclidean isometric embedding exists. Indeed, after translating an embedding to send \(o\) to zero, (20) would equal its ordinary inner-product kernel.

Suppose \(K\) has finite rank \(r\). If \(r=0\), then \(d_X(o,x)^2=K(x,x)=0\) for every \(x\). The metric assumption makes \(X\) a singleton; surjectivity makes every \(Y_i\) a singleton. Return \(d=0\), all \(I_i=\varnothing\), and the unique maps to \(\mathbb R^0\).

The remainder assumes \(r>0\).

### 5.1. Recover a nonsingular Gram matrix without assuming positivity

There exist \(p_1,\ldots,p_r\in X\) for which
\[
G=[K(p_j,p_k)]_{j,k=1}^{r}
\tag{21}
\]
is nonsingular.

For a proof, let \(V\) be the span of the functions \(K(p,-)\). The rule
\[
\langle K(p,-),K(q,-)\rangle=K(p,q)
\]
defines a well-defined symmetric bilinear form on \(V\). It is nondegenerate: pairing \(h\in V\) with \(K(q,-)\) gives \(h(q)\), so vanishing of every pairing implies \(h=0\). Any basis selected from the generating functions \(K(p,-)\) therefore has a nonsingular matrix (21).

Use quantifier elimination and sampling to find real algebraic \(p_j\) with \(\det G\ne0\). Put
\[
k(x)=\bigl(K(p_1,x),\ldots,K(p_r,x)\bigr)^T.
\]
Finite rank and the basis property imply
\[
K(x,z)=k(x)^TG^{-1}k(z)
\quad\text{for all }x,z\in X.
\tag{22}
\]

The source has a Euclidean embedding precisely when \(G\) is positive definite. If it is not, this finite Gram matrix already obstructs positive semidefiniteness. If it is, (22) proves positive semidefiniteness of the entire kernel.

This avoids using positive-Gram-basis growth before positivity has been established.

### 5.2. Recover canonical source coordinates

If \(G\) is positive definite, compute a Cholesky factor
\[
G=CC^T
\]
with real algebraic entries, and define
\[
w(x)=C^{-1}k(x)\in\mathbb R^r.
\tag{23}
\]
Then
\[
w(o)=0,\qquad
K(x,z)=w(x)^Tw(z),
\]
and
\[
\|w(x)-w(z)\|^2
=K(x,x)+K(z,z)-2K(x,z)
=d_X(x,z)^2.
\tag{24}
\]

Thus \(w\) is a continuous semialgebraic isometric embedding, and its values span \(\mathbb R^r\). Its graph has real algebraic defining coefficients.

## 6. Reduce all observations to finite coefficient matrices

For each observation, use anchor \(f_i(o)\) and pull back its anchored kernel:
\[
L_i(x,z)=
\frac{
d_{Y_i}(f_i(o),f_i(x))^2+
d_{Y_i}(f_i(o),f_i(z))^2-
d_{Y_i}(f_i(x),f_i(z))^2
}{2}.
\tag{25}
\]

Let
\[
W=[w(p_1)\ \cdots\ w(p_r)],\qquad
H_i=[L_i(p_j,p_k)]_{j,k=1}^{r}.
\]
The matrix \(W\) is invertible. The only possible symmetric matrix giving \(L_i\) as a bilinear form in the source coordinates is
\[
Q_i=W^{-T}H_iW^{-1}.
\tag{26}
\]

Test, by real quantifier elimination,
\[
\forall x,z\in X,\qquad
L_i(x,z)=w(x)^TQ_iw(z).
\tag{27}
\]
If this fails for any \(i\), reject the requested coordinate drawing.

Here is why (27) is necessary. Translate any proposed drawing so \(u(o)=0\), translating each target drawing by the corresponding selected coordinates. Gram preservation extends \(w(x)\mapsto u(x)\) uniquely to a linear isometry
\[
B:\mathbb R^r\longrightarrow\mathbb R^d,
\qquad B^TB=I_r.
\tag{28}
\]
Indeed, a linear relation among the \(w(x)\) is sent to a vector of squared norm zero by equality of all Gram products. Each selected coordinate projection of \(Bw(x)\) consequently has a kernel of the form (27).

Assume all tests (27) pass. For every subset \(S\subseteq\{1,\ldots,m\}\), introduce one symmetric \(r\times r\) matrix \(A_S\).

The exact remaining feasibility condition is
\[
\boxed{
\begin{aligned}
A_S&\succeq0 &&\text{for every }S,\\
\sum_{S\subseteq[m]}A_S&=I_r,\\
\sum_{\substack{S\subseteq[m]\\i\in S}}A_S&=Q_i
&&\text{for }i=1,\ldots,m.
\end{aligned}}
\tag{29}
\]

Positive semidefiniteness can be expressed by the nonnegativity of all principal minors. Thus (29) is a finite existential formula over the reals.

### Necessity

In (28), label a row of \(B\) by the set \(S\) of observations that retain its corresponding axis. Let \(B_S\) consist of the rows with that label. Then
\[
A_S=B_S^TB_S
\]
satisfies (29).

### Sufficiency

Given (29), factor
\[
A_S=B_S^TB_S,
\qquad
B_S\in\mathbb R^{r_S\times r},
\qquad
r_S=\operatorname{rank}A_S.
\tag{30}
\]
Concatenate these matrices in a fixed order of the subsets \(S\), and put
\[
u(x)=\operatorname{concat}_{S\subseteq[m]}B_Sw(x).
\tag{31}
\]
By the second equation of (29),
\[
\|u(x)-u(z)\|^2=\|w(x)-w(z)\|^2=d_X(x,z)^2.
\]

For observation \(i\), select precisely the row blocks whose labels contain \(i\). Equations (25), (27), and (29) then give
\[
\|\pi_{I_i}u(x)-\pi_{I_i}u(z)\|^2
=d_{Y_i}(f_i(x),f_i(z))^2.
\tag{32}
\]
Section 8 constructs the required target maps from this equality.

The label \(S=\varnothing\) is retained in (29). It accounts for source coordinates invisible to every observation. A label with several indices accounts for an axis retained by several observations; its squared contribution enters the source sum once.

Each \(L_i\), \(Q_i\), and target map remains indexed by the original \(Y_i\) and \(f_i\). Neither equal distances nor coincident values for different observations identify their targets or their fibres.

## 7. Compute the exact least number of axes

The required minimum is
\[
\boxed{
d_{\min}
=\min\left\{
\sum_{S\subseteq[m]}\operatorname{rank}A_S:
(A_S)_S\text{ satisfies (29)}
\right\}.}
\tag{33}
\]

For any actual \(d\)-axis drawing, the block for label \(S\) has at least \(\operatorname{rank}A_S\) rows. Hence its \(d\) is at least the value of (33).

Conversely, the factorization (30) uses exactly \(\operatorname{rank}A_S\) rows for that label. Formula (31) therefore realizes the value in (33).

For every feasible family,
\[
r\le\sum_S\operatorname{rank}A_S\le 2^m r.
\tag{34}
\]
The first inequality follows from \(\operatorname{rank}\sum_SA_S=r\); the second follows from the size of each matrix.

Compression takes place within each fixed label \(S\). There is no additional constraint \(|I_i|=\operatorname{rank}Q_i\): axes with different labels can restrict to linearly dependent scalar functions in one observation.

To compute the minimum, enumerate the finite collection of rank vectors
\[
(r_S)_{S\subseteq[m]}\in\{0,1,\ldots,r\}^{2^m}
\]
in nondecreasing order of their sums. For each vector, add the exact rank conditions to (29), and decide the resulting formula.

Rank at most \(k\) means that all \((k+1)\times(k+1)\) minors vanish. Rank at least \(k\) means that some \(k\times k\) minor is nonzero. The zero-rank case is \(A_S=0\). These are finite polynomial conditions.

The first feasible vector gives \(d_{\min}\). Real algebraic sampling supplies matrices \(A_S\) with real algebraic entries at that optimum. Their factors \(B_S\) can also be chosen with real algebraic entries, either by exact positive semidefinite factorization or by sampling the polynomial equations in (30) with the required row ranks.

One can sample those factors directly. For a proposed rank vector, use variables \(B_S\in\mathbb R^{r_S\times r}\), replace each \(A_S\) in (29) by \(B_S^TB_S\), and add \(\det(B_SB_S^T)>0\) when \(r_S>0\). A zero \(r_S\) contributes an empty matrix. This is a finite existential polynomial formula whose sampled solution already supplies all coordinates.

Thus feasibility and exact optimization are both computable. Optimization requires no further unbounded search once the source rank has been computed.

## 8. Output the maps and the axis subsets

Order the subsets \(S\subseteq[m]\), for example by their binary indicator vectors, and concatenate the \(r_S\) rows in that order. This specifies the axes of (31).

Define \(I_i\) as the union of the consecutive row-index ranges for labels \(S\) with \(i\in S\), in their inherited order.

For \(y\in Y_i\), set
\[
v_i(y)=\pi_{I_i}u(x)
\quad\text{for any }x\in X\text{ with }f_i(x)=y.
\tag{35}
\]

Surjectivity ensures existence of \(x\). If \(f_i(x)=f_i(z)\), equation (32) gives
\[
\|\pi_{I_i}u(x)-\pi_{I_i}u(z)\|^2=0,
\]
so (35) is independent of the chosen preimage.

For arbitrary \(y,y'\), choose preimages and apply (32):
\[
\|v_i(y)-v_i(y')\|=d_{Y_i}(y,y').
\]
The metric assumption makes \(v_i\) injective. It is therefore the required isometric embedding.

Continuity of \(d_{Y_i}\) makes \(v_i\) continuous for the supplied Euclidean topology. Compactness of \(Y_i\) and injectivity then make it a topological embedding.

Its graph has the explicit first-order description
\[
(y,t)\in\operatorname{graph}(v_i)
\quad\Longleftrightarrow\quad
y\in Y_i\ \land\
\exists x\in X:
\bigl(f_i(x)=y\ \land\ t=\pi_{I_i}u(x)\bigr).
\tag{36}
\]
Quantifier elimination converts (36) into a quantifier-free semialgebraic description over the real algebraic numbers. The same applies to (23) and (31).

All constants introduced by sampling, Cholesky factorization, and (30) are real algebraic. Hence these are exactly real algebraic descriptions of the maps. This statement concerns their defining coefficients; it does not require every value at a transcendental input point to be algebraic.

The output consists of:

1. The integer \(d_{\min}\).
2. The explicitly listed subsets \(I_i\subseteq\{1,\ldots,d_{\min}\}\).
3. A semialgebraic graph formula for \(u\).
4. A separate semialgebraic graph formula for every \(v_i\).

Equations (24), (29), (32), and (36) verify the entire output.

## 9. Controls and a dimension check

### 9.1. The two overlapping views of the Euclidean cube

For \(X=[0,1]^3\), use
\[
w(x,y,z)=(x,y,z).
\]
For the observations \((x,y)\) and \((y,z)\),
\[
Q_1=\operatorname{diag}(1,1,0),\qquad
Q_2=\operatorname{diag}(0,1,1).
\]
Choose
\[
A_{\{1\}}=\operatorname{diag}(1,0,0),\quad
A_{\{1,2\}}=\operatorname{diag}(0,1,0),\quad
A_{\{2\}}=\operatorname{diag}(0,0,1),\quad
A_\varnothing=0.
\]
Their ranks sum to three. The source Gram rank is three, so (34) proves optimality. The \(y\)-axis is retained in both observations.

### 9.2. The snowflake interval

For \(X=[0,1]\), \(d(x,z)=\sqrt{|x-z|}\), and anchor zero,
\[
K(x,z)=\frac{x+z-|x-z|}{2}=\min(x,z).
\]
On the interior square, its nonanalytic locus is the diagonal. Both projections have dimension one, so (16) rejects finite rank.

The finite-sample calculation agrees. If
\[
0<t_1<\cdots<t_n\le1,\qquad t_0=0,
\]
then
\[
[\min(t_i,t_j)]_{i,j=1}^{n}
=L\,\operatorname{diag}(t_1-t_0,\ldots,t_n-t_{n-1})\,L^T,
\]
where \(L_{ij}=1\) for \(j\le i\) and \(0\) otherwise. Its determinant is
\[
\prod_{j=1}^{n}(t_j-t_{j-1})>0.
\]
The ranks are unbounded, although every finite sample is Euclidean.

### 9.3. A quadratic observation of an ordinary interval

Let \(X=[0,1]\) and \(Y=[0,1/2]\) have ordinary distances, with \(f(t)=t^2/2\). The source coordinates can be \(w(t)=t\), while
\[
L(t,z)=\frac{t^2z^2}{4}.
\]
Any bilinear coefficient matrix in source dimension one would give \(q\,tz\) for a constant \(q\).

Evaluation at \((t,z)=(1,1)\) forces \(q=1/4\). Evaluation at \((1/2,1)\) then gives \(1/16\) on the left and \(1/8\) on the right. Test (27) fails. Thus separate Euclidean embeddability and a distance-nonincreasing observation do not imply feasibility.

### 9.4. The minimum number of axes can exceed source rank

Replace the preceding observation by \(f(t)=t/2\). Then \(Q_1=1/4\), and (29) forces
\[
A_{\{1\}}=\frac14,\qquad
A_\varnothing=\frac34.
\]
Both matrices have rank one. Formula (33) gives \(d_{\min}=2\), although the source Gram rank is one.

An optimal drawing is
\[
u(t)=\left(\frac t2,\frac{\sqrt3\,t}{2}\right),
\qquad
I_1=\{1\},
\qquad
v_1(y)=y.
\]
Its full squared distance is
\[
\left(\frac{t-z}{2}\right)^2+
\left(\frac{\sqrt3(t-z)}2\right)^2=(t-z)^2.
\]
This distinguishes intrinsic Euclidean dimension from the number of coordinate axes required by the observation constraints.

## 10. Complete decision procedure

For the promised input format, perform the following operations in order.

1. Choose an algebraic anchor and form \(K\) and the \(L_i\).
2. Decide finite rank of \(K\) by Sections 2–4. Reject if its rank is infinite.
3. Compute its exact rank \(r\). If \(r=0\), return the singleton solution in dimension zero.
4. Choose an invertible principal Gram matrix and test positivity. Reject if that matrix is not positive definite.
5. Construct \(w\), compute every \(Q_i\), and decide all identities (27). Reject if any fails.
6. Decide the finite positive-semidefinite system (29). Reject if it has no solution.
7. Enumerate its finitely many rank vectors to compute (33), and sample an algebraic minimizer.
8. Construct (30)–(36) and return the minimum-axis drawing.

| Requested issue | Resolution |
|---|---|
| No supplied dimension bound | Sections 2–4 decide finite rank before any rank enumeration. |
| Infinite spaces with Euclidean finite samples | Infinite rank is detected by a terminating algebraic/semialgebraic test. |
| Source positivity | One nonsingular basis Gram matrix decides it after finite rank is known. |
| Several observations with different fibres | Each pulled-back kernel is checked separately in (27). |
| Axes retained by several observations | Labels \(S\) and equations (29) describe them exactly. |
| Source directions invisible in every observation | The matrix \(A_\varnothing\) remains available. |
| Least output dimension | Finite rank-vector optimization proves and attains (33). |
| Real algebraic output descriptions | Algebraic sampling and quantifier elimination construct all graph formulas. |
| Feasibility versus optimization | Both are decidable, with separate terminating stages. |

The method is an exact termination proof. It does not assert a practical complexity bound.

## References

[1] Michel Coste, **Real Algebraic Sets**, in *Arc Spaces and Additive Invariants in Real Algebraic and Analytic Geometry*, Panoramas et Synthèses 24 (2007), pp. 1–32. Theorem 1.3 and the following discussion give Nash cell decomposition and its construction by cylindrical algebraic decomposition. [Publisher excerpt](https://smf.emath.fr/sites/default/files/2020-01/smf_pano-synth_24_1-32__sample.pdf). For explicit quantifier elimination and sampling algorithms, see also Saugata Basu, Richard Pollack, and Marie-Françoise Roy, *Algorithms in Real Algebraic Geometry*, second edition, 2006, [DOI](https://doi.org/10.1007/3-540-33099-2); and Saugata Basu, [Algorithms in Real Algebraic Geometry: A Survey](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf), Section 2.

[2] Ali El-Siblani and Krzysztof Kurdyka, **On the regularity of a semialgebraic function**, *Annales Polonici Mathematici* 125 (2020), pp. 25–46. The bound used is \(C^N\Rightarrow\) analytic when \(N>d^7/2\), for an annihilating polynomial of total degree \(d\). [Publisher statement](https://www.impan.pl/en/publishing-house/journals-and-series/annales-polonici-mathematici/all/125/1/113681/on-the-regularity-of-a-semialgebraic-function), [DOI](https://doi.org/10.4064/ap190719-19-3).

[3] V. A. Oleinikov, **Algebraic functions with separated singularities**, *Mathematics of the USSR-Izvestiya* 5 (1971), pp. 1303–1324, Theorem 1. [Math-Net record](https://www.mathnet.ru/eng/im2172), [DOI](https://doi.org/10.1070/IM1971v005n06ABEH001236).

[4] Gert-Martin Greuel, Santiago Laplagne, and Frank Seelisch, **Normalization of rings**, *Journal of Symbolic Computation* 45 (2010), pp. 887–901. [Author paper](https://arxiv.org/abs/0904.3561), [DOI](https://doi.org/10.1016/j.jsc.2010.04.002).

[5] J. S. Milne, **Lectures on Étale Cohomology**, version 2.21 (2013), Theorem 3.4, Riemann existence. [Author PDF](https://www.jmilne.org/math/CourseNotes/LEC.pdf).

[6] The Stacks Project, **Lemma 58.11.1**, normalization in a finite field extension: unramifiedness and finite étaleness. [Tag 0BQK](https://stacks.math.columbia.edu/tag/0BQK). For the local form relevant to the Jacobian test, see **Lemma 37.37.1**, [Tag 0GS7](https://stacks.math.columbia.edu/tag/0GS7).

[7] Patrizia Gianni, Barry Trager, and Gail Zacharias, **Gröbner bases and primary decomposition of polynomial ideals**, *Journal of Symbolic Computation* 6 (1988), pp. 149–167. The paper gives primary-decomposition and radical algorithms and the required basic ideal operations. [Author institution record](https://research.ibm.com/publications/grobner-bases-and-primary-decomposition-of-polynomial-ideals), [DOI](https://doi.org/10.1016/S0747-7171(88)80040-3).
