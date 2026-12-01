# Q70 · Exact mathematical proofs

This document proves the certificate rules used by the Q70 package. The input is a finite polynomial with rational coefficients and nonnegative integer exponent vectors. The domain is stated explicitly as either all of \(\mathbb R^n\) or the nonnegative orthant. Every assertion of polynomial identity means equality of the coefficient of every exponent vector, including exponents whose input coefficient is zero.

The circuit-number criterion is the standard circuit theorem of Iliman and de Wolff [1]. The proofs below also address lower-dimensional simplices, coordinate-zero strata, and both signs of an odd-exponent term. The exact examples and separating certificates are derived explicitly; they do not depend on a numerical optimization verdict.

Two corrections to the request are necessary:

* \((x^2-y^2)^2\) **is** SONC. Section 10 gives the circuit and replaces this proposed separator by \((x+y+z)^2\).
* Exponent containment alone does not prove weighted AM–GM or its coefficient bound. Sections 13–14 distinguish the geometric invariants, exact arithmetic checks, and the declared reader model.

## 1. Polynomial and circuit conventions

Write \(\mathbb N=\{0,1,2,\ldots\}\). For \(\alpha\in\mathbb N^n\),

\[
x^\alpha=\prod_{i=1}^n x_i^{\alpha_i},\qquad
\operatorname{supp}(\alpha)=\{i:\alpha_i>0\}.
\]

The factor \(x_i^0\) is 1, including when \(x_i=0\). No negative exponent or fractional exponent is admitted in the input polynomial. For a nonzero polynomial \(f\), its Newton polytope is

\[
\operatorname{Newt}(f)=\operatorname{conv}\{\alpha:f_\alpha\ne0\}.
\]

A nontrivial simplicial circuit has affinely independent outer exponents
\(\alpha_0,\ldots,\alpha_r\), with \(1\le r\le n\), and an integer exponent \(\beta\) satisfying

\[
\lambda_j\in\mathbb Q_{>0},\qquad
\sum_{j=0}^r\lambda_j=1,\qquad
\beta=\sum_{j=0}^r\lambda_j\alpha_j.                 \tag{1}
\]

Thus \(\beta\) lies in the relative interior of the simplex and differs from each outer exponent. Affine independence makes the weights unique. Since the linear system has integer coefficients, its unique solution is rational whenever it exists.

With positive rational \(c_j\) and rational signed tail coefficient \(b\), define

\[
p(x)=\sum_{j=0}^r c_jx^{\alpha_j}+b x^\beta,
\qquad
\Theta=\prod_{j=0}^r(c_j/\lambda_j)^{\lambda_j}>0.    \tag{2}
\]

For a global certificate each \(\alpha_j\) is even coordinatewise. On the nonnegative orthant, arbitrary nonnegative integer outer exponents are sound; an implementation may conservatively retain the even restriction. A positive monomial is separately admissible when its exponent is even on \(\mathbb R^n\), or arbitrary on the nonnegative orthant.

## 2. Necessary Newton-vertex restrictions

**Lemma 2.1.** If a nonzero polynomial is nonnegative on \(\mathbb R^n\), every Newton vertex has positive coefficient and even exponent. On the nonnegative orthant, every Newton vertex has positive coefficient, without the parity conclusion.

**Proof.** Let \(\alpha\) be a vertex. Some linear functional \(w\) uniquely maximizes \(w\cdot\gamma\) at \(\gamma=\alpha\) among the finitely many support exponents. For a sign vector \(s\in\{\pm1\}^n\), substitute \(x_i=s_i t^{w_i}\) and divide by \(t^{w\cdot\alpha}\). As \(t\to\infty\), the value tends to \(f_\alpha s^\alpha\), which must be nonnegative. Taking all signs positive gives \(f_\alpha>0\); flipping a coordinate rules out an odd entry of \(\alpha\). On the nonnegative orthant only the all-positive substitution is available. ∎

Consequently a negative Newton-vertex coefficient cannot be repaired by a different global nonnegativity proof. However, a failed search for a circuit does not itself identify such a vertex or prove negativity.

**Lemma 2.2.** An integer point in a convex hull of integer exponents has a convex expression using an affinely independent subset, with strictly positive rational weights on that subset.

**Proof.** Choose an expression with the fewest positive weights. An affine dependence among those exponents gives a nonzero vector \(d\) with \(\sum d_j=0\) and \(\sum d_j\alpha_j=0\). Moving the weights in one direction along \(d\) until the first weight becomes zero preserves nonnegativity, normalization, and the expressed point, contradicting minimality. The remaining exponents are affinely independent, and their integer linear system has a rational solution. ∎

This lemma justifies finite simplex enumeration for exponent containment. It does not solve the coefficient-allocation inequalities.

## 3. Rational weighted AM–GM and the exact power test

**Lemma 3.1.** For positive weights summing to one and nonnegative real \(u_j\),

\[
\sum_j\lambda_j u_j\ \ge\ \prod_j u_j^{\lambda_j},  \tag{3}
\]

with equality precisely when all \(u_j\) are equal, including the case when all are zero.

**Proof.** For positive \(u_j\), put \(G=\prod u_j^{\lambda_j}\) and \(v_j=u_j/G\). The inequality \(\log t\le t-1\), whose derivative test gives equality only at \(t=1\), yields

\[
0=\sum_j\lambda_j\log v_j
\le\sum_j\lambda_jv_j-1.
\]

This proves (3) and its positive equality case. If some \(u_j\) is zero, the product is zero, and the positive-weight sum is zero exactly when every \(u_j\) is zero. ∎

For exact checking, let

\[
D=\operatorname{lcm}_j\operatorname{denominator}(\lambda_j),
\qquad m_j=D\lambda_j\in\mathbb N_{>0}.
\]

Then \(\Theta\) is the unique positive \(D\)-th root of the positive rational number

\[
R=\prod_j(c_j/\lambda_j)^{m_j}.
\]

For any nonnegative rational \(a\),

\[
a\le\Theta\quad\Longleftrightarrow\quad a^D\le R.  \tag{4}
\]

Equality and strict inequality are preserved as well, because \(t\mapsto t^D\) is strictly increasing on nonnegative reals. Both sides of (4) are rational; positive denominators may be cleared by integer multiplication. **The left side is the nonnegative magnitude of the adverse tail coefficient. Using the signed negative coefficient before taking an odd power is unsound.**

No logarithm, root approximation, tolerance, or floating-point rounding is required to accept a certificate. Logarithms in the proofs are mathematical tools, not checker operations.

## 4. Circuit-number soundness and necessity

For global circuits put \(y_i=|x_i|\). Even outer exponents imply \(x^{\alpha_j}=y^{\alpha_j}\). Apply (3) to

\[
u_j=\frac{c_j y^{\alpha_j}}{\lambda_j}.
\]

Using (1),

\[
\sum_jc_jy^{\alpha_j}\ge\Theta y^\beta.             \tag{5}
\]

The exponent identity remains valid at zero coordinates. Indeed, positive weights imply

\[
\beta_i=0\quad\Longleftrightarrow\quad
\alpha_{0i}=\cdots=\alpha_{ri}=0.                  \tag{6}
\]

If a zero coordinate has \(\beta_i>0\), the relevant product and \(y^\beta\) both vanish. If \(\beta_i=0\), all factors contributed by that coordinate are 1.

**Theorem 4.1.** Under the circuit hypotheses:

1. On \(\mathbb R^n\), when \(\beta\) is even, \(p\ge0\) if and only if \(b\ge-\Theta\).
2. On \(\mathbb R^n\), when \(\beta\) has an odd coordinate, \(p\ge0\) if and only if \(|b|\le\Theta\).
3. On the nonnegative orthant, \(p\ge0\) if and only if \(b\ge-\Theta\).

**Sufficiency.** In cases 1 and 3 the tail monomial is nonnegative, and (5) gives \(p\ge(\Theta+b)y^\beta\). In case 2, \(bx^\beta\ge-|b|y^\beta\), so (5) gives \(p\ge(\Theta-|b|)y^\beta\). A nonnegative even tail on \(\mathbb R^n\), or a nonnegative tail on the nonnegative orthant, needs no magnitude bound.

**Necessity.** There exists \(z\in\mathbb R^n\) solving the \(r\) independent equations

\[
(\alpha_j-\alpha_0)\cdot z
=\log\frac{c_0/\lambda_0}{c_j/\lambda_j},
\qquad j=1,\ldots,r.                              \tag{7}
\]

At \(y_i=e^{z_i}>0\), all the AM–GM inputs are equal. Thus
\(\sum c_jy^{\alpha_j}=\Theta y^\beta\).
Taking \(x=y\) proves the necessary condition \(b\ge-\Theta\). When \(\beta\) has an odd coordinate, a sign vector can make \(bx^\beta=-|b|y^\beta\). Nonnegativity at that point requires \(|b|\le\Theta\). ∎

The signed-tail distinction is essential. A positive odd monomial cannot be treated as a nonnegative residual term on \(\mathbb R^n\).

## 5. Exact equality loci, including zero-coordinate strata

For a point \(x\), let \(Z(x)=\{i:x_i=0\}\). The theorem below gives an exact finite semialgebraic description; it does not rely on logarithms near coordinate hyperplanes.

**Theorem 5.1.** For any circuit accepted by Theorem 4.1, its zero set is the union of the following sets.

**A. Vanishing outer monomials.** Every outer monomial vanishes:

\[
Z(x)\cap\operatorname{supp}(\alpha_j)\ne\varnothing
\quad\text{for every }j.                          \tag{8}
\]

Condition (8) forces \(x^\beta=0\), so it is sufficient for \(p(x)=0\).

**B. Nonzero tail monomial.** Require \(|x|^\beta>0\), the equality equations

\[
\frac{c_j|x|^{\alpha_j}}{\lambda_j}
=\frac{c_0|x|^{\alpha_0}}{\lambda_0}
\quad(j=1,\ldots,r),                              \tag{9}
\]

and the applicable coefficient/sign conditions:

* for an even \(\beta\) globally, or for the nonnegative orthant: \(b=-\Theta\);
* for an odd \(\beta\) globally: \(|b|=\Theta\) and \(bx^\beta<0\).

In the orthant formula, \(|x|=x\). With globally even outer exponents, \(|x|^{\alpha_j}=x^{\alpha_j}\), so (9) is a system of polynomial equations with rational coefficients. Tightness \(|b|=\Theta\) is checked by equality in (4).

**Proof.** If \(|x|^\beta=0\), the tail is zero and the polynomial is a sum of nonnegative outer terms. Its value is zero exactly when every outer term is zero, which is (8). Conversely, (8), (1), and positivity of the weights imply that the tail vanishes too.

If \(|x|^\beta>0\), (6) implies that all outer monomials are positive. Equality in (5) is precisely (9). In the even-tail or orthant case,

\[
p=(\sum c_j|x|^{\alpha_j}-\Theta|x|^\beta)
 +(\Theta+b)|x|^\beta,
\]

so both summands vanish precisely under the stated conditions. In the odd-tail global case, write \(a=|b|\) and \(\sigma=x^\beta/|x|^\beta\in\{\pm1\}\). Then

\[
p=(\sum c_j|x|^{\alpha_j}-\Theta|x|^\beta)
 +(\Theta-a)|x|^\beta+(a+b\sigma)|x|^\beta.
\]

All three summands are nonnegative. Their simultaneous vanishing gives (9), tightness, and the adverse sign. ∎

Inactive coordinates, absent from every outer exponent, are unrestricted. Lower-dimensional circuits can therefore have positive-dimensional zero sets. A strict circuit bound excludes set B but does not exclude set A: \(x^2+y^2-xy\) has a strict bound and vanishes at the origin. If an outer exponent is zero, condition (8) is impossible; then a strict adverse-tail bound proves strict positivity everywhere.

For a finite sum of nonnegative circuits and nonnegative residual monomials, the zero set is exactly the intersection of their zero sets. This follows because a finite sum of nonnegative real numbers is zero exactly when every summand is zero.

## 6. Coefficient splitting and triangulations

**Theorem 6.1.** Suppose each \(p_k\) is certified by Theorem 4.1, each \(r_\gamma\ge0\), each residual monomial is nonnegative on the stated domain, and the exact identity

\[
f=\sum_{k=1}^m p_k+\sum_\gamma r_\gamma x^\gamma     \tag{10}
\]

holds coefficientwise. Then \(f\ge0\) on that domain.

**Proof.** Every summand is nonnegative, so their finite sum is nonnegative. ∎

In the budget form, a positive input coefficient \(f_\alpha\) is allocated as positive outer coefficients \(c_{k,\alpha}\) and a nonnegative residual. The exact requirement is

\[
\sum_k c_{k,\alpha}+r_\alpha=f_\alpha,
\]

together with exact reconciliation of every signed tail coefficient. Drawing several simplices at the same exponent does not duplicate its available coefficient.

Soundness needs (10), not a triangulation. Circuit simplices may overlap. A **triangulation**, when claimed, additionally requires that their union equal the Newton polytope and that intersections be common faces. The control in Section 9 satisfies that stronger geometric condition. The proof does not relabel an arbitrary overlapping circuit cover as a triangulation.

### 6.1 Exact Newton hull and pulling triangulation

For a finite support set, a support exponent is a Newton vertex exactly when it has no convex expression in the other support exponents. Lemma 2.2 makes simplex enumeration with rational linear systems a complete finite test for this question, subject to an explicitly reported resource limit. Selecting coordinate rows of full rank from the matrix of exponent differences gives a coordinate projection that is injective on the affine span. Thus computations in these intrinsic rational coordinates preserve faces and affine independence, including for a lower-dimensional Newton polytope.

In dimension \(d\), a facet has \(d\) affinely independent vertices. Enumerate each such \(d\)-tuple, solve for its normal, and retain it precisely when every support point lies in one closed halfspace and at least one lies strictly on that side. The equality set is a proper face of dimension at least \(d-1\), hence exactly a facet. Conversely, every facet has such a tuple, so this procedure finds every facet. All rank and side tests are rational.

Fix one total order on the vertices. A pulling triangulation chooses the least vertex \(v\), recursively triangulates each facet not incident to \(v\) using the same order, and joins \(v\) to every resulting simplex. The zero-dimensional case is a single point.

**Why this is a triangulation.** Induct simultaneously on dimension for the triangulation claim and for compatibility with restriction to any face. If a face \(H\) is not incident to \(v\), some facet not incident to \(v\) includes \(H\); restriction is its recursively defined pulling triangulation, and the other facet restrictions agree by induction. If \(H\) is incident to \(v\), restricting the recursive construction joins \(v\) to the pulling triangulations of the facets of \(H\) not incident to \(v\), again the same construction. This proves compatibility. Every ray from \(v\) through a point of the polytope reaches a facet not incident to \(v\); boundedness and the facet inequalities guarantee an endpoint on such a facet. Hence the joins cover the polytope. Two such joins meet along the join of \(v\) with their common boundary face, because the endpoint of each ray on a facet not incident to \(v\) is unique. Compatible facet triangulations therefore make intersections common simplex faces. Finally, \(v\) is outside each selected facet's affine hyperplane, so adjoining \(v\) preserves affine independence. This establishes coverage, face intersections, and simplex dimension. ∎

This procedure constructs Newton-polytope triangulations. Whether their simplices admit the required tails and coefficient allocations is a further circuit-search question. Boundary tail exponents can require circuits on lower-dimensional faces. The certificate checker can establish nonnegativity from (10) without trusting a displayed triangulation.

Finite simplex enumeration and bounded rational budget search are not a complete decision procedure for the SONC cone. Likewise, a bounded SOS or rational-SOS search can miss a valid certificate. Search failure has status `unknown`; it is not a proof of nonmembership or negativity.

## 7. Motzkin: exact nonnegativity, perturbations, and PSD obstruction

Let

\[
M=x^4y^2+x^2y^4+1-3x^2y^2.
\]

The outer exponents are \((4,2),(2,4),(0,0)\), and

\[
(2,2)=\tfrac13(4,2)+\tfrac13(2,4)+\tfrac13(0,0).
\]

All outer coefficients are 1. Hence \(D=3\), \(\Theta^3=27\), and the adverse coefficient satisfies \(3^3=27\). Theorem 4.1 proves global nonnegativity.

The constant monomial excludes all zero-coordinate strata. Equations (9) reduce to

\[
x^4y^2=x^2y^4=1.
\]

Dividing the first equality by the second gives \(x^2=y^2\). Substitution gives \(|x|=|y|=1\). Thus the real zero set is exactly \(\{(\pm1,\pm1)\}\); the nonnegative-orthant zero set is \(\{(1,1)\}\).

For
\(M_a=x^4y^2+x^2y^4+1-a x^2y^2\):

* \(a=31/10\): \(M_a(1,1)=3-31/10=-1/10\), an exact rational counterexample.
* \(a=2\): \(2^3=8<27\), and the constant monomial excludes boundary zeros. Thus \(M_2>0\) everywhere and its real zero set is empty.

### 7.1 Half-Newton support theorem

**Lemma 7.1.** If \(f=\sum_i q_i^2\ne0\), then every exponent of every \(q_i\) lies in \(\tfrac12\operatorname{Newt}(f)\).

**Proof.** Fix any real weight vector \(w\). Let \(d\) be the greatest \(w\)-weight of any monomial in any \(q_i\), and let \(q_i^{[d]}\) be the terms of weight \(d\). The weight-\(2d\) part of \(f\) is

\[
\sum_i(q_i^{[d]})^2.
\]

This polynomial is nonzero: a real sum of squares that is identically zero has every summand identically zero, whereas at least one \(q_i^{[d]}\) is nonzero. Therefore the largest \(w\)-weight in \(f\) is exactly \(2d\). Every exponent \(\gamma\) of a square factor satisfies
\(w\cdot\gamma\le\tfrac12 h_{\operatorname{Newt}(f)}(w)\).
This holds for every \(w\), so separation by linear functionals gives the claimed membership. ∎

### 7.2 Explicit Motzkin Gram infeasibility

The half Newton triangle has vertices \((0,0),(2,1),(1,2)\). Its integer points are exactly

\[
B_M=\{(0,0),(1,1),(1,2),(2,1)\}.                  \tag{11}
\]

For completeness, its facet inequalities are
\(u\le2v\), \(v\le2u\), and \(u+v\le3\), with \(u,v\ge0\).
If \(u=0\) or \(v=0\), only \((0,0)\) is possible. Otherwise \(u,v\ge1\) and \(u+v\le3\), giving the other three points in (11).

By Lemma 7.1 any SOS identity would have

\[
M=z^TQz,\qquad z=(1,xy,xy^2,x^2y)^T,\qquad Q\succeq0.
\]

Among all sums of two exponents in (11), the exponent \((2,2)\) is produced only by \((1,1)+(1,1)\). Coefficient comparison therefore requires

\[
Q_{xy,xy}=-3.                                    \tag{12}
\]

The vector \(e_{xy}\) gives the explicit PSD contradiction
\(e_{xy}^TQe_{xy}=-3<0\).
Thus **no real polynomial SOS identity exists for Motzkin**, irrespective of what degree or monomial basis an attempted solver initially chooses. Lemma 7.1 justifies the basis reduction, so (12) is an infeasibility certificate for the full polynomial-SOS problem.

## 8. The Choi–Lam control

The polynomial stated in the request is the dehomogenization at \(w=1\) of the quaternary quartic
\(x^2y^2+y^2z^2+z^2x^2+w^4-4xyzw\). Write its three-variable form as

\[
C=x^2y^2+y^2z^2+z^2x^2+1-4xyz.
\]

Its four outer exponents are
\((2,2,0),(0,2,2),(2,0,2),(0,0,0)\), and their equal-weight mean is \((1,1,1)\). Thus \(D=4\), \(\Theta^4=256=4^4\), and the odd-tail signed criterion proves \(C\ge0\) globally.

Equality requires
\(x^2y^2=y^2z^2=z^2x^2=1\) and \(xyz>0\). Solving gives

\[
Z(C)=\{(x,y,z)\in\{\pm1\}^3:xyz=1\}.
\]

The half Newton simplex has exactly the integer points
\(\{(0,0,0),(1,1,0),(0,1,1),(1,0,1)\}\).
To verify this, each coordinate is between 0 and 1. An integer point therefore has zero-one coordinates. The three singleton-coordinate vectors cannot be nonnegative mixtures of the listed vertices; \((1,1,1)\) has coordinate sum 3, exceeding the maximum 2. The four listed points remain.

An SOS square factor would consequently be a linear combination of \(1,xy,yz,xz\). No two associated exponents sum to \((1,1,1)\). Every corresponding Gram identity has zero coefficient on \(xyz\), contradicting its coefficient \(-4\) in \(C\). This also proves non-SOS without numerical PSD computations.

## 9. A non-SOS control with two adjacent triangles and actual splitting

Use

\[
F=1+2x^4y^2+2x^2y^4+x^6y^6-3x^2y^2-3x^4y^4.      \tag{13}
\]

Define
\(A=(0,0)\), \(B=(4,2)\), \(C=(2,4)\), \(D=(6,6)\).
The Newton polygon is the convex quadrilateral with boundary order \(A,B,D,C\). Its diagonal \(BC\) gives the triangulation

\[
T_1=\operatorname{conv}(A,B,C),\qquad
T_2=\operatorname{conv}(B,C,D).
\]

The line through \(BC\) is \(u+v=6\). Point \(A\) lies strictly below it and \(D\) strictly above it; the triangles intersect in precisely the segment \(BC\) and their union is the quadrilateral. The two tail exponents are their respective barycenters:

\[
(2,2)=\tfrac13(A+B+C),\qquad
(4,4)=\tfrac13(B+C+D).
\]

The exact circuit decomposition is

\[
F=\underbrace{1+x^4y^2+x^2y^4-3x^2y^2}_{M}
 +\underbrace{x^4y^2+x^2y^4+x^6y^6-3x^4y^4}_{N}.
                                                               \tag{14}
\]

Both circuit numbers are 3. The coefficients at \(B\) and \(C\), each equal to 2 in the input, are each split as \(1+1\). This is an actual allocation of the same input coefficient to two distinct circuit terms. The polynomial has two negative coefficients; one circuit plus nonnegative monomials can have at most one negative coefficient. Therefore at least two circuits are necessary.

Since \(M\) and \(N\) are nonnegative, \(F\) is nonnegative. Every sign corner \((\pm1,\pm1)\) is a zero of both. Conversely, a zero of \(F\) must be a zero of \(M\), so these four points are exactly its real zero set.

### 9.1 Exact non-SOS certificate

The half Newton polygon has vertices \((0,0),(2,1),(3,3),(1,2)\). Its integer points are

\[
B_F=\{(0,0),(1,1),(1,2),(2,1),(2,2),(3,3)\}.      \tag{15}
\]

The facet inequalities are

\[
u\le2v,\quad v\le2u,\quad 2u-v\le3,\quad 2v-u\le3.
\]

They imply \(0\le u,v\le3\). Enumerating those 16 integer pairs gives exactly (15).

Suppose \(F=z^TQz\) for a PSD Gram matrix on that basis. Since \(F\) is even in both variables, average this identity over the four independent sign substitutions. Averaging preserves positive semidefiniteness and removes a Gram entry whenever its two monomials have different coordinatewise parities. In the order

\[
z=(1,x^2y^2,xy,x^3y^3,xy^2,x^2y)^T,
\]

the averaged matrix therefore has the form

\[
Q=\operatorname{diag}(A_2,B_2,[2],[2]),\qquad
A_2,B_2\succeq0.                                 \tag{16}
\]

The singleton entries are forced to be 2 because the exponents \((2,4)\) and \((4,2)\) arise only by squaring \(xy^2\) and \(x^2y\), respectively. The remaining coefficient equations are

\[
(A_2)_{00}=1,\quad (B_2)_{11}=1,\quad
(B_2)_{00}+2(A_2)_{01}=-3,\quad
(A_2)_{11}+2(B_2)_{01}=-3.
\]

But \(F(1,1)=0\) while (16) gives

\[
z(1,1)^TQz(1,1)
=(1,1)A_2(1,1)^T+(1,1)B_2(1,1)^T+4\ge4.
\]

This contradiction proves non-SOS. Equivalently, the PSD implication
\(v^TQv=0\Rightarrow Qv=0\), applied to the all-ones vector after parity averaging, would force each singleton entry in (16) to be zero. That implication follows from any real Gram factorization \(Q=R^TR\): \(v^TQv=\|Rv\|^2=0\) gives \(Qv=R^TRv=0\).

## 10. An SOS polynomial outside the full global SONC cone

First, the proposed example in the request has the exact circuit

\[
(x^2-y^2)^2=x^4+y^4-2x^2y^2,
\]

with endpoints \((4,0),(0,4)\), midpoint \((2,2)\), weights \(1/2,1/2\), and circuit number 2. It is both SOS and SONC. More generally every binomial square is a nonnegative circuit or a monomial square.

The correct separator used here is

\[
S=(x+y+z)^2=x^2+y^2+z^2+2xy+2xz+2yz.              \tag{17}
\]

Its one-square SOS certificate is explicit. We prove that **no global SONC decomposition exists**, including decompositions with initially unlisted exponents.

**Lemma 10.1.** If nonzero globally nonnegative polynomials satisfy \(f=\sum_k p_k\), then
\(\operatorname{Newt}(p_k)\subseteq\operatorname{Newt}(f)\) for every \(k\).

**Proof.** Fix a weight vector \(w\) and let \(d\) be the largest support weight among all summands. For any summand with highest weight \(d\), its highest-weight polynomial is globally nonnegative, because it is the pointwise limit of
\(t^{-d}p_k(t^{w_1}x_1,\ldots,t^{w_n}x_n)\) as \(t\to\infty\). These highest-weight polynomials cannot cancel: their sum is nonnegative and nonzero. Thus the support function of \(\operatorname{Newt}(f)\) equals the largest summand support function. Separation gives the assertion. ∎

Apply the lemma to a proposed SONC decomposition of (17). Every exponent in every summand must lie in
\(\operatorname{conv}\{(2,0,0),(0,2,0),(0,0,2)\}\), so every summand is homogeneous of degree 2. The only even integer exponents there are its three vertices. An integer point in the relative interior of an edge is its midpoint. No integer point lies in the relative interior of the full triangle, because all three coordinates would be positive integers summing to 2.

Consequently every nontrivial circuit summand has the form

\[
a x_i^2+b x_j^2+c x_ix_j,\qquad
a,b>0,\quad |c|\le2\sqrt{ab}.
\]

Define a linear functional on homogeneous quadratic coefficients by

\[
\mathcal L(x_i^2)=1,\qquad \mathcal L(x_ix_j)=-1\quad(i\ne j).
\]

For every such circuit,
\(\mathcal L(p)=a+b-c\ge a+b-|c|\ge0\).
For a nonnegative monomial square it is also nonnegative. But

\[
\mathcal L(S)=3-2-2-2=-3<0.
\]

This separates (17) from the full global SONC cone. Together with Section 7 it proves incomparability of polynomial SOS and global SONC. The domain is essential: on the nonnegative orthant all the monomials in (17) are nonnegative, so it is not a separator for an orthant cone admitting arbitrary nonnegative monomial residuals.

## 11. Rational-SOS certificates and denominator zeros

**Theorem 11.1.** Suppose a nonzero rational polynomial \(q\), rational polynomials \(p_i\), and positive rational weights \(w_i\) satisfy the exact identity

\[
q^2 f=\sum_i w_i p_i^2.                           \tag{18}
\]

Then \(f\ge0\) everywhere on \(\mathbb R^n\).

**Proof.** At every point with \(q\ne0\), divide by \(q^2>0\). The zero set of a nonzero real polynomial has empty interior: by induction on the number of variables, vanishing on an open rectangle forces every univariate coefficient polynomial to vanish identically. Thus points with \(q\ne0\) are dense. Continuity of \(f\) extends the inequality to points where \(q=0\). ∎

No assertion about \(f\)'s equality locus at \(q=0\) follows from (18) alone. That locus requires additional evaluation or an independent characterization. Requiring \(q\not\equiv0\) is essential: otherwise the identity \(0=0\) certifies every polynomial incorrectly.

A direct identity for Motzkin is

\[
(1+y^2)M=(1-x^2y^2)^2+[xy(1-y^2)]^2+[y(1-x^2)]^2. \tag{19}
\]

Expansion verifies every coefficient. Let \(q=1+y^2\) and let \(p_1,p_2,p_3\) be the three bracketed polynomials. Multiplying (19) by \(q=1^2+y^2\) gives the required square-denominator identity

\[
q^2M=\sum_{i=1}^3\bigl(p_i^2+(yp_i)^2\bigr),
\qquad
M=\sum_{i=1}^3\left[\left(\frac{p_i}{q}\right)^2+
\left(\frac{yp_i}{q}\right)^2\right].             \tag{20}
\]

Here \(q>0\) everywhere. The shifted raw polynomial \(G(x,y)=M(x+1,y)\) has the same identity after the substitution \(x\mapsto x+1\), with the same denominator. It remains non-SOS: substituting \(x\mapsto x-1\) into an SOS identity for \(G\) would give an SOS identity for \(M\). A bounded SONC search failing on \(G\) is only a search outcome; it does not prove that \(G\) is outside SONC.

For a denominator with real zeros, another exact identity illustrates the continuity issue:

\[
(x^2+y^2)M=[xy(x^2+y^2-2)]^2+[x(y^2-1)]^2+[y(x^2-1)]^2.
                                                               \tag{21}
\]

Multiplication by \(x^2+y^2\) yields six square numerators for a square denominator. The rational expressions are undefined at the origin, but the polynomial is defined there and equals 1.

More generally, if a searched multiplier has a checked identity
\(h=\sum_j v_j r_j^2\not\equiv0\), \(v_j>0\), and
\(hf=\sum_i w_i p_i^2\), then
\(h^2f=\sum_{i,j}w_iv_j(p_ir_j)^2\), which is an instance of (18). No numerical PSD claim is sufficient without a checked exact identity and exact positive weights or a checked exact PSD factorization.

## 12. Log-convex, AGE, geometric-programming, and tropical relations

These relations explain the geometry; the checker uses the rational power test.

For \(x_i=e^{z_i}>0\), divide the adverse-tail circuit by \(x^\beta\) and define

\[
H(z)=\sum_jc_j\exp((\alpha_j-\beta)\cdot z).
\]

Equation (5) proves \(H(z)\ge\Theta\), and (7) supplies a point attaining equality. Thus

\[
\inf_{z\in\mathbb R^n}H(z)=\Theta.                \tag{22}
\]

The Hessian is
\(\sum_j c_j e^{(\alpha_j-\beta)\cdot z}
(\alpha_j-\beta)(\alpha_j-\beta)^T\), hence PSD. It is positive definite on the span of the exponent differences and zero on its orthogonal complement. The logarithm of \(H\) is also convex: its Hessian is the weighted covariance matrix of those exponent differences, with positive weights proportional to the exponential terms. These are explicit convexity statements about the exponential expression; they do not assert convexity of the original polynomial in \(x\).

For \(a>0\), define the unnormalized relative entropy expression

\[
D(\lambda\Vert c/a)=\sum_j\lambda_j\log
\frac{\lambda_j}{c_j/a}.
\]

Then \(D(\lambda\Vert c/a)=\log a-\log\Theta\), so its nonpositivity is exactly the circuit bound. This is the arithmetic–geometric-exponential (AGE) interpretation for this one-tail support.

With circuit supports and allocated adverse tail magnitudes fixed, positive outer allocations satisfy monomial inequalities

\[
a\prod_j(\lambda_j/c_j)^{\lambda_j}\le1
\]

and coefficient budgets are posynomial inequalities after division by the positive input coefficient. These constraints have the stated geometric-programming form. Enumerating supports, requiring exact rational certificates, or imposing arbitrary equalities between sums introduces additional tasks; the entire implementation is not thereby a complete geometric-programming decision procedure.

For the exact tropical comparison define the **normalized** affine functions

\[
t_j(z)=\log(c_j/\lambda_j)+(\alpha_j-\beta)\cdot z.
\]

Their weighted mean is the constant \(\log\Theta\). Therefore
\(\max_jt_j(z)\ge\log\Theta\). Equation (7) makes all \(t_j\) equal, so

\[
\inf_z\max_j t_j(z)=\log\Theta
=\inf_z\log\sum_j\lambda_j e^{t_j(z)}.            \tag{23}
\]

The first equality uses affine balancing; the second uses AM–GM and an attainable equality point. If one instead uses the unnormalized affine functions
\(\log c_j+(\alpha_j-\beta)\cdot z\), their minimax value is
\(\sum_j\lambda_j\log c_j\), omitting the entropy term
\(-\sum_j\lambda_j\log\lambda_j\). For Motzkin the unnormalized maximum gives threshold 1, while the circuit number is 3. Thus an ordinary tropical maximum cannot silently replace the exact coefficient bound. The normalized correspondence in (23) explicitly retains the weight information that supplies the missing factor.

## 13. Q56: presentation-relative law absorption

The classifications here use the pinned Q56 definitions [3], including their distinction between native state construction, local rules, external verification, and binding to the fixed source polynomial.

Fix affinely independent exponents and let the native barycentric operation be

\[
\Phi:\{\lambda_j>0,\ \sum_j\lambda_j=1\}
\longrightarrow \operatorname{relint}\operatorname{conv}\{\alpha_j\},
\qquad \Phi(\lambda)=\sum_j\lambda_j\alpha_j.
\]

This map is a bijection. Surjectivity is the definition of relative interior for a simplex, and injectivity follows from affine independence. Restricting to rational weights whose images are integer exponents preserves this bijection with the relative-interior integer points. In this declared native interface, positivity, normalization, and affine containment hold for every constructed state. If position and weight labels are stored independently, their consistency instead needs a check.

| Claim | Exact status for the declared interface |
|---|---|
| The generated point lies in the relative interior | Ambient consequence of \(\Phi\) on the open weight simplex. |
| Weights are positive and sum to one | Ambient if the native state domain is that simplex; external validation for arbitrary imported arrays. |
| Barycentric weights are unique | Ambient affine theorem after affine independence is established. |
| Outer exponents are even | Ambient only in a typed constructor \(\alpha=2u\), \(u\in\mathbb N^n\); ordinary affine shape does not establish parity. |
| Integer exponents, source coefficients, source support | External source-binding and type checks for imported data. |
| Exact affine independence and the barycenter equation in an untrusted certificate | External rational linear-algebra checks. |
| Coefficient allocations sum to the input coefficient | Native only for a declared budget-preserving constructor; external coefficient identity for exported certificates. |
| \(a\le\Theta\), strictness, and tightness | External exact rational-power comparison. |
| AM–GM and conversion from monomials to nonnegativity | The theorem proved in Sections 3–4; it does not follow from drawing a simplex. |
| Tail signs, coordinate-zero strata, and equality locus | External symbolic conditions from Section 5. |

The limits are witnessed by concrete pairs. Motzkin with adverse coefficient 2 and with adverse coefficient \(31/10\) has exactly the same exponent geometry but different nonnegativity verdicts. Similarly,
\(1+x^4-2x^2\ge0\), whereas its exponent-translate
\(x+x^5-2x^3\) equals \(-18\) at \(x=-2\). Their interval shapes and midpoint relation agree; their exponent parities differ. No inference using only those affine shapes can distinguish these facts.

Coefficient-splitting sliders preserve the source polynomial only when the complete allocation identity remains enforced. They can change certificate feasibility while leaving all exponent positions unchanged. A projection of a higher-dimensional Newton polytope can also create apparent containment or crossings that are absent in exponent space; such projected cues are not theorem hypotheses.

## 14. Q58: exact spatial-reading comparison and its limits

The pinned Q58 model [4] charges grounded calls from a declared catalogue of domain-independent geometric operations. It does not grant an unbounded number of separately selected enclosures for the cost of one call. The following theorem concerns the **containment subtask**, not full polynomial nonnegativity.

**Theorem 14.1.** There is an integer-exponent family for which a scalar-coordinate reader needs exactly \(2m\) queries in the worst case, while one declared set-enclosure call answers the same containment question.

**Construction.** For \(m\ge1\), let \(L=2m+2\) and fix the even triangle

\[
T=\operatorname{conv}\{(0,0),(2L,0),(0,2L)\}.
\]

For independently varying bits \(u_i,v_i\in\{0,1\}\), use the distinct marked integer exponents

\[
\beta_i=(2i+u_i,\ 2L-2i-1+v_i),\qquad 1\le i\le m.
\]

Their coordinate intervals are positive and their first-coordinate intervals are disjoint. Every \(\beta_i\) lies in \(\operatorname{relint}T\) exactly when \(u_i=v_i=0\). Thus all marked points lie there exactly when all \(2m\) independent bits are zero.

**Scalar lower bound.** On the all-zero instance, an algorithm that has not read some coordinate cannot distinguish that instance from the instance obtained by changing that coordinate's bit to 1. The latter point lies on the boundary, so strict containment fails. All \(2m\) coordinate reads are necessary; reading all coordinates is sufficient.

**Spatial upper and lower bounds.** Declare a grounded, domain-independent call
\(\operatorname{Enclosed}(\{\beta_1,\ldots,\beta_m\},\operatorname{relint}T)\),
whose selectors are fixed independently of the input bits. One such call answers the question. Zero calls cannot answer a nonconstant question. If the operation admits only closed enclosure, use instead the rational inset

\[
K=\{(s,t):s\ge\tfrac12,\ t\ge\tfrac12,
                         s+t\le2L-\tfrac12\}.
\]

For integer marked exponents, membership in \(K\) is equivalent to strict membership in \(T\). ∎

The raw coefficient/exponent table under the scalar-coordinate interface has the same \(2m\) lower bound: opaque numeric coefficient labels do not supply the missing coordinate bits. A table of already-computed per-point containment answers costs \(m\) Boolean reads on the all-true instance, but its answers required preparation. A single already-computed conjunction costs one read after even more preparation. Transporting the same set-enclosure operation to a table interface removes the claimed separation, as required by Q56's interface-relative principle.

For \(m\) separate circuit panels and a catalogue with one selected panel per enclosure call, the conjunction instead needs \(m\) calls in the worst case. An unread panel can be changed from valid to invalid independently. A one-call result for all panels would require a separately specified global set/region enclosure operation and a proved source-preserving layout.

No bound here counts source parsing, exact hull construction, barycentric solving, coefficient allocation, validation, or rendering as free total computation. The complete circuit certificate also needs parity and coefficient checks that this enclosure predicate does not answer. These are formal query-complexity statements, not measured claims about human speed or visual acuity.

Legal invertible affine changes of the exponent display preserve relative-interior membership, barycentric weights, incidence of common faces, and convexity. They need not preserve equal Euclidean lengths, angles, or apparent regularity. The former cues have the stated affine warrant; the latter are layout-dependent unless separately tied to a mathematical question. Moving coefficient sliders with fixed exponents is instance variation of the allocation problem, not a proof that the source polynomial changed.

## 15. Checker conclusions and honest status labels

The proved rules support these conclusions:

* `proved_sonc`: checked circuit hypotheses, exact power bounds, domain restrictions, and coefficient identity (10).
* `proved_sos`: a checked exact polynomial sum of positively weighted squares, or an equivalent exact PSD Gram identity.
* `proved_rational_sos`: a checked identity (18) with a nonzero denominator polynomial.
* `counterexample`: a rational point in the stated domain whose exactly evaluated polynomial value is negative.
* `unknown`: none of the bounded searches produced a valid certificate or counterexample.

The positive labels state how nonnegativity was proved; they are not disjoint mathematical cones. A polynomial can admit several certificate types. In particular, `proved_sonc` does not imply non-SOS, and `proved_rational_sos` does not imply failure of SONC. Nonmembership requires an additional checked obstruction such as Sections 7, 9, or 10.

These theorems do not establish empirical independence of a blind test. That requires the recorded order of source freeze, hash verification, later holdout selection, and unchanged execution. No holdout is specified in this proof document.

## References and reproducible checks

1. Sadik Iliman and Timo de Wolff, *Amoebas, nonnegative polynomials and sums of squares supported on circuits*, Research in the Mathematical Sciences 3, 9 (2016), especially Theorem 3.8. [Primary article](https://doi.org/10.1186/s40687-016-0052-2), [arXiv:1402.0462](https://arxiv.org/abs/1402.0462). This is provenance for the circuit criterion; the soundness proof used here is stated in full above.
2. Sadik Iliman and Timo de Wolff, *Separating inequalities for nonnegative polynomials that are not sums of squares*, [arXiv:1201.4061](https://arxiv.org/abs/1201.4061). This gives additional literature on rational Motzkin separation; this package uses the explicit half-Newton diagonal obstruction in Section 7.
3. [Q56 law-absorption review, commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md), especially the presentation-relative hierarchy, coverage/exclusion distinction, convex-mixture theorem, and source-binding boundary. The exact supplied revision is preserved in `context/Q56.md`.
4. [Q58 spatial-quality review, commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md), especially the grounded-call model, semantic warrant, and separation of sequential and spatial reader costs. The exact supplied revision is preserved in `context/Q58.md`.
5. [Conceptual framework, commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) and [visual-proofs guide, commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md). These supply the task's discovery, source-binding, and reader-warrant contracts.

From the package directory, run `python3 -m unittest discover -v` for the exact circuit, domain, identity, obstruction, and forged-certificate checks, and `node test_explorer.js` for the offline explorer's state agreement. The package replay driver records isolated `python3 -I checker.py` invocations and freeze-manifest verification. The arguments and measured results are recorded in `Q70-resolution.md`; the mathematical assertions above do not depend on an unreported test count.
