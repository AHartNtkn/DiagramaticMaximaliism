# Q109: exact repair theorems, counterexamples, and certificate scope

## 0. Meaning and scope

This document proves the mathematical rules in `SCHEMA.md` and separates them from statements that would be false without additional hypotheses. The executable is a standalone implementation of the declared certificate families. The commit-pinned repository files referenced in the request were not available for inspection; no integration with those engines is asserted.

All input polynomials and matrix entries are rational. Square roots denote their nonnegative real roots. An algebraic formula is specified by polynomial identities and sign conditions, not by floating-point evaluation. A continuous retraction of a set D onto C means a continuous map R:D→C with C⊆D and R(c)=c for every c∈C. Consequently R²=R. A cut Σ is disjoint from C, and the repaired domain is D=M\Σ. The topology on every displayed subset of Euclidean space is its subspace topology unless another topology is explicitly stated.

The implementation's principal geometric class is

\[
Q(x)=(x-c)^TB(x-c),\quad C=\{Q=1\},\quad
M=\{\alpha\le Q\le\beta\},\qquad
0\le\alpha\le1\le\beta,
\tag{0.1}
\]

where d≥2, c is rational, and B is rational symmetric positive definite. Cues instead use the filled legal set K={Q≤1}; charts support C or K. Recognition checks polynomial identities. A semialgebraically equivalent description outside the recognized syntax need not be recognized. No shape-name label is used by the mathematical rules.

The following distinctions are necessary throughout:

- A topology obstruction is a theorem about every admissible continuous map. Failure of a particular candidate is a different claim.
- A discriminant root certifies a branch event under the stated regularity conditions. It does not by itself certify failure of commutation.
- A lower bound for reach is not an exact reach value. Reach of C is not the distance from C to an arbitrarily selected cut.
- The chart optimum is over the stated diagonal family. Finite-grid certification concerns the supplied task points. Neither implies separation of every state on opposite sides of a curved wall.
- The reported Pareto frontier is over the declared policy catalogue. It is not the frontier over all semialgebraic maps and formulas.

Established facts used below are identified where needed: functorial homology and cohomology, the sphere's homology, the relative PL approximation theorem, semialgebraic cell decomposition, and real quantifier elimination. References appear in §10. The new deductions and the implementation-specific inequalities are proved below.

## 1. Topological obstruction certificates and the general limit

### 1.1 Split-inclusion obstructions

Let i:C→M be inclusion. If R is a retraction, R∘i=id. Functoriality gives

\[
R_*i_* = \mathrm{id}
\tag{1.1}
\]

on every homology group, with any coefficient ring, and every homotopy group based at a point of C. Hence i_* must be a split injection. For rational homology, a linear injection admits a linear left inverse, so failure of injectivity is exactly the rational vector-space splitting obstruction. For fundamental groups a left inverse must be a group homomorphism; injectivity alone is insufficient.

Also C must be closed in M. Regarding iR as an M-valued map, C is exactly its fixed-point set. The diagonal in M×M is closed because M is Hausdorff, so this fixed-point set is closed.

These are necessary conditions. They are not a characterization of retractability. For a simple distinction between rational and integral tests, the boundary circle of a Möbius band maps by multiplication by 2 on H₁. That map splits over Q. An integral retraction would require an integer n with 2n=1 and therefore cannot exist.

### 1.2 A finite rational chain certificate

Suppose a finite simplicial pair (K,L) has been proved to triangulate (M,C). Let Dᶫ and Dᵏ be its rational boundary matrices and J its chain inclusion. At degree j, a certificate consists of rational vectors z,w,ℓ satisfying

\[
D^L_jz=0,\qquad D^K_{j+1}w=Jz,\qquad
\ell D^L_{j+1}=0,\qquad \ell z=1.
\tag{1.2}
\]

The first identity makes z a cycle in C. If z were a boundary in C, the last two identities would give 1=0. Thus its class is nonzero. The second identity makes its image a boundary in M. Therefore i_* kills a nonzero class, contradicting (1.1). Verification uses only rational matrix multiplication.

This proves a general certificate rule. The delivered engine does not construct arbitrary triangulations or accept arbitrary chain complexes as substitutes for the input geometry. Its `topological_no_retraction` rule verifies the quadratic reduction in §2. A proposed triangulation must itself be related to the original sets by a verified construction; boundary matrices without that relation are insufficient.

### 1.3 Even split homology and fundamental groups can miss the obstruction

Take M=CP² and C=CP¹≅S² with the usual inclusion. This is a compact rational real algebraic pair: identify CP² with the Hermitian 3×3 matrices P satisfying

\[
P^2=P,\qquad \operatorname{tr}P=1.
\]

Write the three real diagonal entries and the real and imaginary parts of the three upper-diagonal entries as nine real coordinates. These are polynomial equations with rational coefficients. A Hermitian idempotent has eigenvalues 0 and 1; trace one means rank one. The map [z]↦zz*/(z*z) identifies complex lines with these matrices. Moreover tr(P*P)=1, so this set is bounded and closed. C is specified by making the third row and column zero. Its upper-left block has the form

\[
\frac12\begin{pmatrix}1+w&u-iv\\u+iv&1-w\end{pmatrix},
\qquad u^2+v^2+w^2=1,
\]

which gives the stated sphere directly.

The standard cellular decompositions have one cell in dimensions 0,2,4 for CP² and in dimensions 0,2 for CP¹. Thus all cellular differentials are zero, the inclusion splits on every homology group, and both fundamental groups are trivial. Nevertheless no retraction exists. Let a generate H²(S²;Z), and let h generate H²(CP²;Z), chosen with \(i^*h=a\). The cup product has a²=0 and h²≠0. One way to compute the latter is to represent h by the dual class of a projective line: two distinct projective lines meet transversely in one point with positive complex orientation, so h² evaluates to 1 on CP². Contravariance gives \(i^*R^*=\mathrm{id}_{H^*(C)}\). Since i* is an isomorphism in degree two, this forces \(R^*a=h\); naturality of cup products then gives

\[
0=R^*(a^2)=(R^*a)^2=h^2\ne0.
\]

This contradiction shows why the additive homology and fundamental-group tests are only necessary. The standard projective-space cellular and cup-product computations are documented in [H], §3.2; the rational algebraic realization and the retraction deduction above are explicit.

### 1.4 No complete general algorithm, or complete effective negative-certificate system

Skopenkov's Theorem 1.1 [S] states that, for each even l>1, it is undecidable whether a given finite 2l-dimensional simplicial complex retracts onto a specified subdivision of Sˡ. The paragraph preceding that theorem states the equivalence of continuous and PL extension existence by relative PL approximation. This is a retractability theorem, so an additional reduction from arbitrary extension problems is unnecessary.

Here are two explicit transfers into rational semialgebraic data.

**Basic closed polynomial syntax, variable dimension.** For a complex K on n vertices use coordinates x₁,…,xₙ and impose

\[
x_i\ge0,\quad \sum_i x_i=1,\quad
\prod_{j\in F}x_j=0\quad\text{for each minimal nonface }F\text{ of }K.
\tag{1.3}
\]

The support {i:x_i>0} is a simplex exactly when it includes no nonface. Thus (1.3) is precisely the usual realization of K as a union of faces of the standard simplex. It is compact and defined by a conjunction of rational polynomial equations and inequalities. The additional nonface equations for a subcomplex L define its realization, including equations x_i=0 for vertices absent from L. Consequently the basic closed input grammar is already broad enough for the undecidability theorem when dimension and degree are unrestricted.

**Fixed ambient dimension nine, Boolean semialgebraic syntax.** Choose l=2, so the complexes have dimension at most four. Assign their vertices distinct integer points

\[
v_t=(t,t^2,\ldots,t^9)\in\mathbb R^9.
\]

Every at most ten such points are affinely independent by the Vandermonde determinant. Two simplices of dimension at most four therefore have an affinely independent union of vertices; uniqueness of barycentric coordinates makes their intersection exactly their common face. This is an effective embedding. Each simplex is a compact rational polyhedron, and the finite union is rational semialgebraic. Hence the unrestricted problem is undecidable even in fixed R⁹ when finite Boolean formulas are allowed. This statement does not assert undecidability for every low ambient dimension or for (0.1).

There is also a certificate limitation. Positive retractability of finite rational polyhedral pairs is semidecidable: enumerate finite compatible subdivisions and simplicial maps fixing the legal subpolyhedron. Each proposed subdivision and map has finite exact combinatorial and rational-geometric checks. Relative PL approximation guarantees that a continuous retraction has such a finite PL description; subdivision choices can be made rational, and the restriction on the legal subpolyhedron is retained exactly. Equivalently, enumerate finite rational PL descriptions and verify their agreement on common faces, range in the legal polyhedron, and identity there. These are decidable finite polyhedral conditions.

If non-retractability also had a sound complete system of finite certificates with a terminating computable checker, enumerate certificates alongside positive PL maps. Exactly one search would eventually succeed, deciding retractability, contrary to [S]. Therefore **no sound complete recursively checkable finite obstruction-certificate system exists for all these inputs**. This does not affect verification of a supplied bounded formula or a sound incomplete family of obstruction rules.

## 2. Retractions, minimum cuts, and reach for quadratic levels

### 2.1 Exact normalization and positive definiteness

A rational quadratic polynomial can be written xᵀAx+bᵀx+c₀ with symmetric rational A by halving each mixed coefficient. If A is invertible, completing the square gives the rational center c=−A⁻¹b/2. The geometry rules verify the resulting polynomial identity with a nonzero scalar multiplier; they do not infer equivalence from numerical samples. Positive definiteness is decidable by rational symmetric elimination, for example B=LDLᵀ with L invertible and every diagonal entry of D positive: uᵀBu=(Lᵀu)ᵀD(Lᵀu)>0 for u≠0. The converse follows from exact Gaussian elimination on a positive-definite matrix.

For an ambient inequality aQ+b≥0, a>0 supplies a lower bound Q≥−b/a; a<0 supplies an upper bound; a=0 is a constant condition. Intersecting these conditions with Q≥0 yields the certified α and β. The certificate checks the raw identities and all effective bounds.

### 2.2 Radial repair and exact minimum cut size

On Q(x)>0 define

\[
R_{\rm rad}(x)=c+\frac{x-c}{\sqrt{Q(x)}}.
\tag{2.1}
\]

Substitution gives Q(R_rad(x))=1. If Q(x)=1 the map fixes x. The positive square root is continuous on Q>0, so (2.1) is continuous and semialgebraic there. Its exact graph is specified by

\[
s>0,\quad s^2=Q(x),\quad s(y-c)=x-c.
\tag{2.2}
\]

If α>0, the cut is empty and this is a global retraction of M. If α=0, any hypothetical global retraction restricts to a retraction of {Q≤1} onto {Q=1}. The positive-definite linear change y=B¹ᐟ²(x−c) identifies this restricted pair with the unit ball and its boundary sphere. The latter's nonzero H_{d−1} class maps to zero in the contractible ball, contradicting §1.1. Alternatively M itself is contractible and C is a sphere. When β>1, C is an interior level of M; it is **not** the boundary of M, so the restriction argument is essential to the ball/boundary formulation.

Deleting {c} makes (2.1) a retraction. The minimum cut cardinality is therefore exactly one, and the minimum semialgebraic cut dimension exactly zero. These minima apply to arbitrary continuous retractions on the remaining domain, not just radial candidates. The empty cut is impossible, while the supplied singleton attains the bounds. A rational center and positive-definite factorization certify this reduction; an irrational matrix square root need not be computed by the engine.

There is no canonical least cut under inclusion. Every point p strictly within {Q<1} can be deleted instead: project each ray from p onto its unique positive intersection with the convex quadratic boundary. The intersection parameter is the positive root of a quadratic with continuous coefficients, giving a continuous algebraic retraction fixing C. Two different singleton cuts intersect in the empty set, which is inadmissible. Thus no admissible cut is a subset of every admissible cut. Cardinality, semialgebraic dimension, inclusion-minimality, and metric distance from C are distinct objectives.

### 2.3 Reach is not an arbitrary repair's cut

For a nonempty compact set C, its reach is the supremum of radii r for which every point at distance less than r from C has exactly one nearest point [F, §4.1]. Define

\[
N(z,p)\iff p\in C\ \land\
\forall q\in C\quad \|z-p\|^2\le\|z-q\|^2.
\]

The set Bad of points admitting two distinct minimizers is semialgebraic when C is: this is a first-order polynomial formula, and real quantifier elimination applies. Compactness supplies a minimizer. On the complement of Bad the unique minimizer is a continuous retraction. Indeed, if zₙ→z and pₙ are nearest points, compactness provides convergent subsequences; each limit minimizes distance at z. Uniqueness there forces every subsequential limit to be the same point and hence pₙ to converge. Therefore

\[
\operatorname{reach}(C)=\inf_{z\in\mathrm{Bad}}\operatorname{dist}(z,C),
\tag{2.3}
\]

with infimum of the empty set infinity. General real quantifier elimination can in principle compute an exact algebraic finite value for rational compact semialgebraic C. This is a theoretical metric algorithm, not an implemented general CAD routine and not a solution to minimum-cut synthesis over all retractions.

Positive reach is not automatic. Let

\[
C=([-1,1]\times\{0\})\cup(\{0\}\times[-1,1]).
\]

For 0<t<1, the point (t,t) has the distinct nearest points (t,0) and (0,t), both at distance t. As t tends to zero, (2.3) gives reach(C)=0. A positive safe margin requires additional geometric hypotheses.

### 2.4 Exact reach of the quadratic level

Let λ₋ and λ₊ be the smallest and largest eigenvalues of B. Then

\[
\boxed{\operatorname{reach}(\{Q=1\})=\frac{\sqrt{\lambda_-}}{\lambda_+}.}
\tag{2.4}
\]

**Lower bound.** Translate c to zero. For p,q∈C, expansion of qᵀBq=pᵀBp=1 gives

\[
n(p)\cdot(q-p)
=-\frac{(q-p)^TB(q-p)}{2\|Bp\|},\qquad
n(p)=\frac{Bp}{\|Bp\|}.
\]

Since ‖Bp‖²=pᵀB²p≥λ₋pᵀBp=λ₋,

\[
|n(p)\cdot(q-p)|\le\frac{\lambda_+}{2\sqrt{\lambda_-}}\|q-p\|^2.
\]

At a nearest point p, the Lagrange multiplier condition gives z−p=t n(p), with |t|=dist(z,C). Thus

\[
\|z-q\|^2-\|z-p\|^2
\ge\left(1-|t|\frac{\lambda_+}{\sqrt{\lambda_-}}\right)\|q-p\|^2.
\]

The right side is positive for q≠p below the radius in (2.4), proving uniqueness.

**Upper bound.** Put a=1/√λ₋ and b=1/√λ₊. If a=b, the center has multiple nearest points at distance a. Otherwise choose orthogonal unit eigenvectors e₋,e₊. For z=h e₋ with

\[
0<h<h_0=(a^2-b^2)/a,
\]

write u=q·e₋ for q∈C. The squared norm of its remaining coordinates is at least b²(1−u²/a²), with equality in the e₊ direction. Consequently the minimum squared distance is the minimum of

\[
(u-h)^2+b^2(1-u^2/a^2),\qquad -a\le u\le a.
\]

This strictly convex quadratic has minimizer u*=h/(1−b²/a²)∈(0,a). Both

\[
q_\pm=u_*e_-\pm b\sqrt{1-u_*^2/a^2}\,e_+
\]

are nearest points, at squared distance b²(1−h²/(a²−b²)). As h increases to h₀, these distances tend to b²/a=√λ₋/λ₊. Hence (2.3) supplies the reverse bound.

### 2.5 The executable reach and margin certificate

The rule `radial_repair` uses rational quantities

\[
\Lambda=\|B\|_\infty,\qquad
\mu=1/\|B^{-1}\|_\infty,\qquad
\rho_0^2=\mu/\Lambda^2.
\tag{2.5}
\]

For any eigenvector choose a coordinate of maximum absolute value. The corresponding row equation gives |λ|≤‖B‖∞. Applying this argument to B⁻¹ gives λ₋≥μ and λ₊≤Λ. Equation (2.4) therefore proves reach(C)≥ρ₀. The checker verifies B⁻¹B=I, the absolute row sums, and the rational inequalities; it does not need numerical eigenvalues.

The positive rational `safe_margin` η satisfies 4η²<ρ₀². Thus 2η<ρ₀ is strictly below a certified unique-projection radius. It also avoids the radial singular point because dist(c,C)=1/√λ₊≥1/√Λ≥ρ₀. This is a geometric tube guarantee on the relevant part of M; when C lies on the boundary of M it is a relative neighborhood, not a claim that the entire Euclidean tube belongs to M. No nearest-point optimality or Lipschitz constant is asserted for radial normalization. For an eccentric level, its central cut and the nearest-point nonuniqueness locus are different sets.

## 3. View commutation, fold obstructions, and enrichment

### 3.1 Exact criterion for a fixed repair

Let π:D→V=π(D) and R:D→C be continuous. There is a set map r:V→π(C) satisfying rπ=πR exactly when

\[
\pi(x)=\pi(x')\Longrightarrow\pi R(x)=\pi R(x')
\quad(x,x'\in D).
\tag{3.1}
\]

Necessity follows by substitution. For sufficiency define r(v) using any preimage of v; (3.1) makes the definition independent of that choice. It fixes π(C) because R fixes C. If π is a quotient map, continuity of πR implies continuity of r by the definition of quotient topology. A continuous surjection from compact D into Hausdorff V is closed and therefore quotient. After deleting a cut, D need not be compact; quotientness must then be proved or continuity of the actual r checked directly.

A certificate `radial_fibre_failure` supplies rational points x,x' with equal view, positive unequal Q values, and the same nonzero displacement in the selected coordinate. For the nonconstant affine view a x_i+b, the repaired visible displacements are a(x_i−c_i)/√Q(x) and a(x_i−c_i)/√Q(x'). They differ. This proves failure of (3.1) for that radial repair, not for every repair.

Across all possible repairs, the exact abstract problem is a relative section problem. For a candidate retraction r:π(M)→π(C), define

\[
E_r=\{(x,y)\in M\times C:\pi(y)=r(\pi(x))\}.
\]

A commuting R is exactly a continuous section of E_r→M whose value at c∈C is (c,c). This characterization does not reduce to a discriminant test. Constant π already leaves the unrestricted retraction problem of §1.4.

### 3.2 The least continuous enrichment for a fixed R

Define

\[
\widetilde\pi=(\pi,\pi R),\qquad
\widetilde r(u,v)=(v,v).
\tag{3.2}
\]

Since R²=R,

\[
\widetilde\pi(Rx)=(\pi Rx,\pi R^2x)=(\pi Rx,\pi Rx)
=\widetilde r(\widetilde\pi(x)).
\]

The diagonal output belongs to \(\widetilde\pi(C)\), and all points of that legal image are fixed. The displayed formulas are continuous, even when D is noncompact. No quotient assumption is needed here because the factor map is given explicitly. They are semialgebraic whenever π and R are.

For precise minimality, say a view v̂ refines π when π=h v̂ for a continuous decoder h. If v̂ admits a continuous commuting repair r̂, then

\[
(\pi,\pi R)=(h,h\widehat r)\widehat v.
\tag{3.3}
\]

Thus (3.2) is decoded continuously from every such sufficient refinement. This proves leastness in the continuous factorization preorder, up to mutual decoding. It does not assert minimum polynomial degree or expression length. For a scalar view it adds one scalar; when (3.1) fails, zero added coordinates cannot suffice for that fixed R.

On C, (3.2) is (π,π), so it preserves every identification π makes between legal states. Exact view commutation does not require distinguishing legal sheets. For planar radial repair the polynomial enrichment (x,Q) already works via (x,q)↦(c_x+(x−c_x)/√q,1), although it reveals more than (x,c_x+(x−c_x)/√Q) at x=c_x. Adding the other continuous coordinate y also works by recovering the full planar state. It is minimal in added scalar count when the original view is impossible, but is not least in the information order.

### 3.3 A fold without a commutation obstruction

Consider

\[
C=S^1,\qquad
M=\{(x,y):-1\le x\le1,\ 1-x^2\le y^2\le4(1-x^2)\}.
\]

For |x|<1 define R(x,y)=(x,sgn(y)√(1−x²)), and at x=±1 define R(x,0)=(x,0). The sign never changes through zero at an interior x in this domain. At either endpoint the second output coordinate tends to zero. Hence R is continuous, semialgebraic, fixes C, and commutes with π=x and r=id. M has nonempty two-dimensional interior. The projection on C still has its two folds. Therefore folds alone do not imply failure of continuous commutation; the ambient fibers matter.

### 3.4 All-repair obstruction for a quadratic band

It suffices first to use the centered view t=e_iᵀ(x−c). A nonzero rational affine scale and offset of x_i are related to t by an affine homeomorphism, so all existence and obstruction results transfer without a sign assumption on the scale. Put

\[
k=e_i^TB^{-1}e_i>0,\quad
h(t)=c+\frac t{k}B^{-1}e_i,\quad m(t)=t^2/k,
\quad v=x-h(t),\quad z=v^TBv.
\tag{3.4}
\]

Then e_iᵀv=0, and expansion gives the exact identity

\[
Q(x)=m(t)+z.
\tag{3.5}
\]

The legal visible interval is [−√k,√k]. If α<1, choose rational t with αk<t²<k; rational density assures such a t. The full ellipsoidal ball

\[
D_t=\{h(t)+v:e_i^Tv=0,\ v^TBv\le1-m(t)\}
\]

belongs to M because α<m(t)≤Q≤1≤β. Its boundary C_t is exactly the legal fiber C∩π⁻¹(t). A commuting view retraction must fix t. Thus any continuous global R would restrict to a retraction D_t→C_t. For d=2, a connected interval would map continuously to its two endpoints while fixing both, which is impossible. For d>2, the nonzero boundary homology class is killed in its ball. This proves `fibre_no_commuting_retraction` against every continuous R.

For the unit-circle band 1/4≤Q≤4, t=3/4 gives the exact segment between (3/4,−√7/4) and (3/4,√7/4). These endpoints and the entire segment satisfy the certified inequalities. This is an obstruction independent of any proposed formula for R.

### 3.5 A dimension-minimal cut preserving the original view

Remove

\[
\Sigma=\{x\in M:z=0,\ m(t)<1\}
=\{h(t):\alpha\le m(t)<1\}.
\tag{3.6}
\]

No point of C is deleted. On the remaining domain define

\[
R_{\rm fib}(x)=
\begin{cases}
h(t)+\sqrt{(1-m(t))/z}\,v,&m(t)<1,\ z>0,\\
c+\operatorname{sgn}(t)B^{-1}e_i/\sqrt{k},&m(t)\ge1.
\end{cases}
\tag{3.7}
\]

The second branch never evaluates sgn at zero. At m=1 it equals h(t). Substitution into (3.5) proves Q(R_fib(x))=1, and a legal point is fixed: for m<1 its z equals 1−m, while at a tip v=0. The visible repair is clamping t to [−√k,√k], followed by the original affine scale and offset.

For continuity at a tip, the first branch satisfies

\[
\left\|\sqrt{(1-m)/z}\,v\right\|
\le\sqrt{(1-m)/\lambda_-}\longrightarrow0
\quad\text{as }m\uparrow1.
\]

Together with convergence of h(t), this agrees with the second branch. All other continuity claims follow from the positive denominator and square root on the first branch, and continuity of the explicit second branch on each of its two intervals. Thus (3.7) is a continuous semialgebraic retraction with exact base-view commutation.

If α=1, (3.6) is empty, so the repair is global. If α<1 it has semialgebraic dimension one. This dimension is minimal among all semialgebraic cuts retaining C and enabling the original view. For every t with α<m(t)<1, an admissible cut must meet D_t, or §3.4 applies to the uncut ball. Its projection therefore includes a nonempty interval. A zero-dimensional semialgebraic set is finite by semialgebraic cell decomposition [B, §3.5], and its projection cannot include an interval. Thus no cut of dimension zero or −1 suffices; (3.6) attains one.

Every such base-view cut has distance zero from C. As t tends to a legal endpoint from within α<m(t)<1, the center h(t) approaches the legal tip and the radius of D_t tends to zero. Each required cut point in D_t consequently approaches that tip. No complete positive-radius relative collar of C survives. This proves the zero `safe_margin` in `fibre_repair` when α<1. When α=1 its cut is empty and a positive bound from §2.5 can be used as a geometric domain margin, without a derivative or Lipschitz claim for (3.7).

### 3.6 Why the requested discrete sign enrichment can fail

For M={1/4≤x²+y²≤4}, C=S¹, and the ordinary Euclidean view (x,sgn y), the legal image is

\[
W=((-1,1)\times\{-1,1\})\cup\{(-1,0),(1,0)\}.
\]

The ambient image includes (1,1), witnessed by (1,1/2)∈M. Legal visible points (x_n,1) with x_n increasing to 1 converge to (1,1), which is absent from W. Hence W is not closed in its ambient image. By §1.1, no continuous retraction onto W exists. Also the sign map itself is discontinuous; continuous maps from a connected domain to a finite discrete set are constant. Finally, even disregarding continuity, sign enrichment does not factor radial repair: (3/5,4/5) and (3/5,1) have equal (x,sgn y) but repaired first coordinates 3/5 and 3/√34.

The implemented rule generalizes the closedness argument to any two-dimensional quadratic band with β>1. In (3.4), the other coordinate of v is the coordinate relative to the conditional fiber center. Multiplying it by any nonzero rational scalar merely swaps the two sign labels if the scalar is negative. The legal sign images have t in the open interval (−√k,√k), with label zero only at the tips. At t=√k the ambient admits z>0 sufficiently small because 1<β, so a nonzero-label endpoint belongs to the ambient image but not to the legal image. This supplies the same nonclosedness obstruction. A differently glued sheet space would need a different declared topology and map; it cannot silently replace (x,sgn y).

### 3.7 Exact discriminants and folds

For a plane curve

\[
F(x,y)=a y^2+b(x)y+c(x),\qquad a\in\mathbb Q\setminus\{0\},
\]

put Δ=b²−4ac. Completing the square gives

\[
(2ay+b(x))^2=\Delta(x).
\tag{3.8}
\]

Thus a fiber has two, one, or zero distinct real solutions according as Δ is positive, zero, or negative. Direct evaluation of the Sylvester determinant, or the product over the two roots, gives Res_y(F,F_y)=−aΔ. At a simple real root x₀ of Δ, let y₀=−b(x₀)/(2a). Then F_y=0 but F_x=−Δ'(x₀)/(4a)≠0. In local coordinates t=2ay+b(x), equation (3.8) is t²=Δ(x); the inverse function theorem for Δ makes x a smooth function of t² with nonzero quadratic term. This is a fold of the projection to x. Repeated discriminant roots require additional analysis; Δ identically zero is a nonisolated degeneracy.

For Q(u,v)=b₁₁u²+2b₁₂uv+b₂₂v², the legal polynomial Q−1 has

\[
\Delta(u)=4b_{22}-4\det(B)u^2
=4b_{22}(1-u^2/k),\qquad k=b_{22}/\det(B).
\]

Both roots are simple. This verifies the fold separately from the ambient fiber obstruction of §3.4. The executable's independent quadratic-in-one-variable audit applies to (3.8) even when the coefficients b,c have higher degree; it does not claim a general repair theorem for those curves.

## 4. Curved cues and exact degree separation

### 4.1 The declared vocabulary and task

Let the legal set be K={Q≤1}, with B positive definite, and the target be T={Q≤τ}, where 0≤τ<1. A cue in the supported vocabulary is one polynomial inequality p(x)≥0. Soundness means

\[
x\in K\land p(x)\ge0\Longrightarrow Q(x)\le\tau.
\]

The task additionally requires p(c)≥0, preventing the identically false cue from being a repair. Exact target classification is a stronger property, attained by the supplied quadratic. The `nested_target` rule checks the raw target polynomial equals a positive rational multiplier of τ−Q.

### 4.2 No degree-one threshold can meet the task

Write an affine candidate as p(c+u)=b+aᵀu. Acceptance of c requires b≥0. For any u with uᵀBu=1,

\[
p(c+u)+p(c-u)=2b\ge0.
\]

At least one of these two legal boundary points has p≥0. Both have Q=1>τ and are outside the target. Soundness fails. This proves `affine_cue_impossible`, including degree-zero candidates. The witness is an actual accepted point, not merely a limit of points.

The polynomial p*=τ−Q has degree two and

\[
p^*(x)\ge0\iff Q(x)\le\tau.
\]

It accepts c, rejects every legal boundary point, and has zero leakage. Hence the minimum degree in this single-threshold vocabulary is exactly two. The rule `cue_repair` requires degree_limit≥2. Permission is required when the cue changes; an input candidate already equal to a positive multiple of τ−Q is retained exactly with `changed=false`.

### 4.3 Exact affine diagnosis and algebraic witnesses

Put s=aᵀB⁻¹a. Cauchy–Schwarz in the B inner product gives

\[
\max_{u^TBu\le1}a^Tu=\sqrt s.
\tag{4.1}
\]

If a≠0, equality is attained at u=B⁻¹a/√s, whose Q value is one. Therefore an affine candidate is empty on K exactly when b+√s<0. This is the `cue_empty` rule. If a≠0 and b+√s≥0, the maximizing boundary point is a leakage witness because τ<1. It has the certificate form

\[
c+\frac{B^{-1}a}{s}\sqrt s.
\]

If a=0 and b≥0, any boundary point witnesses leakage; for example c+(e_i/B_ii)√B_ii. If a=0 and b<0 the cue is empty. Thus affine candidates are completely classifiable within this nested-body class. Arbitrary nonlinear candidate cues may receive an exact witness if found, but failed bounded witness search is not a soundness proof.

For any emitted `cue_leak`, the checker evaluates the raw legal inequalities, candidate, and target at the algebraic point. Section 8 gives the exact sign rules. The geometric theorems do not substitute for these input-level checks.

### 4.4 Why unrestricted Boolean “degree one” is different

The degree-one impossibility is false if an arbitrary Boolean combination of affine inequalities counts as one cue. For the unit disk and target x²+y²≤1/4, the four affine constraints |x|≤1/4 and |y|≤1/4 select a square with x²+y²≤1/8. They accept the center and are sound. A conjunction specifying x=c even selects the center alone using linear equations. Hence a bound on atom degree without a bound on the Boolean vocabulary does not imply the single-threshold separation theorem. Exact classification of an entire curved target is a stronger requirement than accepting the required task state without leakage.

### 4.5 General bounded-template synthesis

For fixed δ, write p_a(x)=Σ_{|ν|≤δ}a_νx^ν with a finite parameter vector a. For a declared semialgebraic task condition D(a), existence of a sound task-admissible cue is the first-order sentence

\[
\exists a\;\Big(D(a)\land
\forall x\,[K(x)\land p_a(x)\ge0\Rightarrow T(x)]\Big).
\tag{4.2}
\]

The finite parameterization includes every degree-≤δ single threshold, so real quantifier elimination decides (4.2), and a negative answer is an exact degree-δ impossibility theorem for that vocabulary. A fixed Boolean template is handled by adding finitely many polynomial coefficient vectors. This is a general real-algebraic algorithm in principle, not implemented arbitrary CAD. Rational-coefficient limitations and finite catalogues are specified in §7.

## 5. Diagonal chart optimization, finite grids, and whole-wall impossibility

### 5.1 Exact support and the admissible family

The declared charts are

\[
z_i=a_i(x_i-c_i),\qquad a_i\in\mathbb Q_{>0},
\]

with viewport ∏_i[−H_i,H_i], H_i>0 rational. Let

\[
s_i=(B^{-1})_{ii}>0.
\]

The exact coordinate support of C or K is √s_i. Indeed,

\[
|e_i^Tu|=|(B^{-1}e_i)^TBu|
\le\sqrt{s_i}\sqrt{u^TBu},
\]

and equality on Q=1 is attained at u=B⁻¹e_i/√s_i. Therefore the entire legal set fits the viewport exactly when

\[
a_i^2s_i\le H_i^2\quad\text{for every }i.
\tag{5.1}
\]

These are rational squared comparisons, including equality at the boundary.

### 5.2 Exact optimum, rational attainment, and epsilon construction

With positive rational weights w_i, the declared objective is

\[
m(a)=\min_i w_i a_i.
\]

This is the co-norm of the diagonal linear map from the input maximum norm to the output norm ‖z‖_w=max_i w_i|z_i|: for ‖u‖∞=1 at least one |u_i|=1, yielding the lower bound min_i w_i a_i, and the coordinate vector of a minimizing index attains it. It is not an unspecified condition-number objective.

Define

\[
S^2=\min_i\frac{w_i^2H_i^2}{s_i}>0.
\tag{5.2}
\]

Every feasible chart satisfies m≤S by (5.1). Over real scales, choosing a_i=S/w_i attains S, because S≤w_iH_i/√s_i for each i. Over rational scales, every m(a) is rational. Hence S is attainable over rational charts only if S is rational; if it is rational, that same choice a_i=S/w_i is feasible and rational, proving sufficiency.

If S is irrational, it remains the exact supremum over rational scales. Given rational ε>0, choose rational q with 0<q<S and S−q<ε, and put a_i=q/w_i. Then (5.1) holds and m=q. Such a q can be found using rational bisection or dyadic enumeration with the exact tests

\[
q^2<S^2,\qquad(q+\epsilon)^2>S^2.
\tag{5.3}
\]

No numerical square root is needed. For S²=n/d in lowest terms, S is rational exactly when n and d are integer squares: the square of a reduced fraction has a reduced numerator and denominator that are squares. Exact integer square-root tests decide this. This proves `chart_bound`; §5.4 gives the joint optimum used by `diagonal_chart`.

The supremum in (5.2) is over charts satisfying viewport fit, before finite-grid constraints are imposed. An emitted collision-free chart attaining S is consequently optimal among collision-free charts too. An emitted collision-free chart satisfying (5.3) is within ε of the collision-free supremum whenever that class is nonempty, because its supremum cannot exceed S. A colliding trial chart alone does not prove that every admissible diagonal chart collides. The complete finite-task optimization in §5.4 addresses the additional constraints, and its supremum can be smaller than (5.2).

### 5.3 Exact finite-grid certification and packing

Let the grid step Δ_i>0 satisfy N_i=2H_i/Δ_i∈Z_{>0}. For −H_i≤z_i<H_i the cell index is floor((z_i+H_i)/Δ_i); the endpoint z_i=H_i belongs to N_i−1. Thus the closed viewport is assigned to exactly ∏N_i cells without an extra endpoint cell.

For each supplied rational task point, transformed coordinates under a rational chart are rational. Membership and floor indices are exact integer/rational comparisons. A `diagonal_chart` certificate verifies every task point is in the viewport, its declared cell is correct, and every pair with different labels has different cells. These finitely many comparisons establish the promised finite-task separation. Points with equal labels may use the same cell. The provided list need not exhaust the legal set, so this claim is not extended to unlisted points.

A `grid_collision` supplies two differently labelled indices and their exact common cell. If the number of distinct labels exceeds ∏N_i, select one task point from each label. Distinct-label separation would inject this larger set into the cells, contradicting the pigeonhole principle. This proves `grid_packing_obstruction` for every chart mapping those points into the viewport, including non-diagonal charts.

### 5.4 Complete finite-task optimization by a finite scale partition

For each coordinate i put u_{ji}=p_{ji}−c_i for the supplied rational task points. In addition to fitting the legal set, every displayed task point must belong to the viewport. The exact effective upper scale is

\[
A_i^2=\min\left\{H_i^2/s_i,\ H_i^2/u_{ji}^2\text{ for each }u_{ji}\ne0\right\}.
\tag{5.4}
\]

This is positive rational even when A_i is irrational. The admissible scale set is the rational points of (0,A_i]. The extra bounds in (5.4) are necessary because the schema permits task points outside the legal set.

For a nonzero offset u_{ji}, the point's coordinate changes grid cell only at a positive scale

\[
a_i=\frac{-H_i+k\Delta_i}{u_{ji}},\qquad 0\le k\le N_i,
\tag{5.5}
\]

within the admissible interval. These breakpoints are rational. A zero offset always maps to zero and contributes no breakpoint. Partition (0,A_i] into all positive breakpoint singletons, the open intervals between consecutive breakpoints, and the terminal interval up to A_i. If A_i is rational, it is also a singleton and is excluded from the preceding open interval. If A_i is irrational, its singleton has no rational member and is omitted. Each resulting atom is either a rational singleton or the rational points of an open interval with rational lower endpoint and rational squared upper endpoint. Every admissible rational scale belongs to exactly one atom.

All task coordinate cell indices are constant on an open atom: no value crosses any grid boundary there. Singleton atoms handle the floor convention and viewport endpoints exactly, including the direction reversal for negative u_{ji}. Each interval has a rational sample. An explicit construction for lower bound l≥0 and upper bound √U with l²<U is to take an integer K>√U and set

\[
a=l+\frac{U-l^2}{K+l}.
\]

This is strictly greater than l and strictly less than √U because K+l>√U+l. Thus atom sampling uses only rational arithmetic and an integer square-root bound.

Form the finite Cartesian products of one atom per axis. Every rational diagonal chart satisfying the fit conditions belongs to one such product, and every point's entire cell vector is constant on that product. A product is feasible exactly when its cell vectors distinguish every differently labelled pair. Exhaustive enumeration consequently decides finite-task feasibility within this chart family. A negative result is justified only after every product has been classified; exceeding an enumeration budget is `INCONCLUSIVE`.

For a feasible product B, let b_i be the supremum of its i-th atom. Its exact objective supremum is

\[
S_B=\min_i w_i b_i.
\tag{5.6}
\]

The upper bound follows from a_i≤b_i. Conversely, for any rational q<S_B, each singleton already has w_i a_i>q, and each open atom admits a rational a_i exceeding q/w_i. Choosing these independently gives m(a)>q. This proves (5.6), including when an endpoint is irrational or excluded. Since every b_i² is rational, S_B² is rational. The global finite-task supremum is

\[
S_{\rm grid}^2=\max_{B\text{ feasible}}\min_i w_i^2b_i^2.
\tag{5.7}
\]

It is obtained by exact comparisons over a finite set. If there is no feasible product, no rational diagonal chart can separate all supplied labels while satisfying the viewport requirements.

Attainment is more restrictive than in §5.2. It requires S_grid to be rational, since a rational chart has rational objective, and at least one product maximizing (5.7) must admit a rational choice in each intersection

\[
I_i\cap[S_{\rm grid}/w_i,\infty).
\tag{5.8}
\]

For the atom partition above, (5.8) fails precisely when its threshold equals the excluded upper endpoint of an open atom; thresholds strictly below an upper endpoint can be exceeded by rational density, and a singleton at or above the threshold is admissible. Checking these endpoint conditions proves necessity and sufficiency. Thus a rational value of S_grid can be unattained because a grid collision begins exactly at the limiting scale.

If the supremum is unattained, choose a maximizing product and a positive rational q with S_grid−ε<q<S_grid. In each open atom choose a rational scale above both its lower endpoint and q/w_i; use the fixed scale for a singleton. The resulting chart is feasible and has margin greater than q, hence within ε. A rational bracket for √(S_grid²), or the same squared comparisons as (5.3), constructs q without floating point. If the supremum is attained, choose scales satisfying (5.8). Independent verification can reconstruct all breakpoint atoms and classify their Cartesian products before accepting the optimum, rather than trusting a count or a proposed best product.

**Rational unattained example.** Let Q=2(x²+y²), viewport [−1,1]², steps (1/2,1/2), weights (1,1), and differently labelled points (49/100,0) and (51/100,0). Whole-body fit requires a_x,a_y≤√2; the task-point viewport bounds are weaker. Their positive first coordinates remain below 1 for every admissible scale, so the only possible separating grid boundary is 1/2. The larger coordinate reaches it at a_x=50/51 and the smaller at a_x=50/49. They occupy different cells exactly for

\[
50/51\le a_x<50/49.
\]

Both second coordinates are zero, so no choice of a_y changes this condition. Therefore the exact objective supremum is 50/49, and it is not attained. Taking rational a_x arbitrarily close to 50/49 from below and a_y=11/10, which is less than √2 and greater than 50/49, approaches that supremum. This example proves why rationality alone is not an attainment criterion for the grid-constrained problem.

### 5.5 No affine or projective chart removes every curved-wall collision

Suppose α<1<β and the task distinguishes Q<1 from Q>1 throughout M. A finite polyhedral grid has boundaries in finitely many affine hyperplanes. Let F be an invertible affine chart, or an invertible projective chart with denominator nonzero on a neighborhood of M. Require the chart to display the entire legal wall: F(C) must be a subset of the closed viewport. A chart that moves the wall outside the viewport fails this coverage requirement. If some p∈C maps strictly within one cell, continuity and invertibility give nearby points from both sides of C in that same cell and within the viewport. They can be chosen in M because α<1<β. Therefore every cell can be monochromatic only if F(C) lies in the union of the grid boundary hyperplanes, including the viewport boundary.

This required inclusion is impossible. For an affine chart, preimages of proper hyperplanes are proper hyperplanes. For

\[
F(x)=(Ax+b)/(v^Tx+d),
\]

the preimage of aᵀz=s is

\[
(a^TA-sv^T)x+(a^Tb-sd)=0.
\]

The coefficient pair is nonzero because the homogeneous projective matrix is invertible. The preimage is therefore empty when its spatial coefficient is zero and its constant is nonzero, and otherwise a proper affine hyperplane. Each such hyperplane intersects the positive-definite quadratic hypersurface in a set with empty relative interior: after changing coordinates to a sphere, fixing a nonzero linear functional cannot hold on an open spherical patch. A finite union of these closed sets and empty sets cannot cover C. In dimension two, a line meets the nondegenerate conic in at most two points, which gives the same conclusion directly. Hence no chart in either class can make the entire two-sided task collision-free.

This is the `curved_wall_grid_obstruction` rule. An additional `wall_collision` may exhibit exact algebraic inside/outside points in a single cell, and the checker validates those points against the raw ambient input. Existence of the universal obstruction does not depend on finding a particular rational witness.

If the task distinguishes exact legal membership Q=1 from Q≠1, one-sided state access suffices for the same local-cell argument: use the legal point itself and a nearby illegal point. The executable's universal wall rule deliberately uses the stricter two-sided hypothesis stated in the schema. A custom finite quantizer whose codes directly test Q≤1 is outside the polyhedral-grid hypothesis and is not ruled out. A finite task list or a positive guard band also defines a different task; collision freedom for it must be certified separately.

### 5.6 Scope of chart synthesis

General rational affine/projective synthesis with arbitrary task formulas is not implemented. Section 7 gives a real-coefficient bounded-template decision formulation. The delivered exact chart class comprises (5.1)–(5.7), exhaustive finite rational task optimization over positive centered diagonal charts, exact verification of each emitted chart, and the negative packing and whole-wall rules. The number of scale products can be large, so the implementation may exhaust its declared enumeration budget; that produces `INCONCLUSIVE`, never a negative feasibility conclusion or a global optimum claim from a partial enumeration. An identity chart may be emitted as a separate feasible policy alternative without an epsilon-optimality promise.

## 6. Finite Euclidean PL maps cannot absorb the exact curved law

For u≠v on C={Q=1} and 0<t<1,

\[
Q((1-t)u+tv)
=1-t(1-t)(u-v)^TB(u-v)<1.
\tag{6.1}
\]

Hence C has no nonconstant line segment. The affine image of a simplex is convex; if it lies in C, it is a single point. A map affine on every simplex of a finite polyhedron, with its entire image in C, therefore has finite image and cannot parametrize the whole C.

For `pl_no_retraction`, assume the band has α<β and a map is continuous and given by finitely many ambient affine formulas on polyhedral pieces. Every point of C is a limit of points in the full-dimensional relative collar furnished by the band, even if C is one of its two boundary levels. On a full-dimensional piece with formula y=Ax+b, if its values satisfy Q(y)=1 on an open set, the polynomial Q(Ax+b)−1 vanishes identically. Its quadratic part is AᵀBA, so positive definiteness forces A=0. Each such piece has constant image. There are only finitely many pieces; continuity and approximation by their interiors make the image of C a subset of finitely many constants. A retraction would fix every point of the infinite set C, a contradiction.

The assumptions exclude three invalid readings. If M=C, the identity is an affine restriction and works; α<β is required. Intrinsic PL coordinates followed by a nonlinear embedding into Euclidean space do not make that embedding ambient piecewise affine. A discontinuous rule that is identity exactly on C and constant elsewhere is not a continuous PL retraction.

By contrast, the algebraic formulas (2.1) and (3.7) satisfy Q(Rx)−1=0 identically on their declared domains. This is exact absorption of the legal polynomial in the sense used here. A finite PL approximation may have small residual, but cannot have zero residual everywhere while fixing the full curved boundary under these assumptions.

The unit circle also admits the rational parametrization

\[
t\longmapsto\left(\frac{1-t^2}{1+t^2},\frac{2t}{1+t^2}\right).
\]

Substitution gives x²+y²=1 exactly. This chart omits (−1,0); a second chart is required to cover that point. Rational parametrization over Q is not available for every rational quadratic level. For x²+y²=3, a rational point would give integers a,b,n with gcd(a,b,n)=1 and a²+b²=3n². Squares modulo 3 force 3 to divide a and b; substituting then forces 3 to divide n, a contradiction. The algebraic radial construction does not require a rational point on C.

## 7. Bounded-formula verification, synthesis, and Pareto scope

### 7.1 Verification of supplied semialgebraic map graphs

Let D and C have fixed semialgebraic formulas and let G(x,y) be a supplied finite formula for a proposed graph. First verify \(G(x,y)\Rightarrow D(x)\land C(y)\) universally, so the graph has no values outside its stated domain or range. A formula originally defined on a larger input domain is first restricted explicitly by conjoining D(x); values outside C are still rejected. The following additional conditions are first-order real statements:

1. For every x∈D there is exactly one y∈C with G(x,y).
2. For every c∈C, c∈D and G(c,c).
3. For every x∈D and ε>0 there exists δ>0 such that, for all x'∈D and graph values y,y',
   \[
   G(x,y)\land G(x',y')\land\|x-x'\|^2<\delta^2
   \Longrightarrow\|y-y'\|^2<\epsilon^2.
   \]

These statements exactly express a continuous retraction with that graph. Idempotence then follows from the range and fixed-point conditions. Rational-function denominators can be required nonzero, and algebraic roots can be introduced using polynomial equations and isolating sign conditions. Commutation of supplied map graphs is another first-order universal relation.

Quantifier elimination over real closed fields decides these finite formulas [P, Theorem 1; B, §2.1]. It applies equally to checking a proposed cut, cue, or chart within a fixed formula. It does **not** quantify over all possible finite formulas or arbitrary map complexity. There is consequently no contradiction with §1.4. The checker delivered here specializes these universal claims to proved rules and exact arithmetic; it is not an implementation of general quantifier elimination.

### 7.2 Real coefficients, rational coefficients, and finite height

If the number of atoms, degrees, monomials, and Boolean structure are fixed, their coefficients form a finite real vector. Prepending existential quantifiers for that vector to §7.1 or (4.2) gives a decidable bounded-template real-coefficient synthesis problem. When the input is rational and the feasible real semialgebraic parameter set is nonempty, a real algebraic sample can be selected by real-algebraic algorithms. This does not force a rational sample: the constraint a²=2, a>0 is a direct counterexample. Thus real QE cannot be advertised as a general rational-coefficient existence algorithm.

A precise finite rational alternative is to bound the coefficient height. For a declared H enumerate reduced fractions p/q with |p|≤H and 1≤q≤H for every coefficient in a fixed finite template catalogue. This is a finite set. Exact verification decides each candidate, so it completely decides feasibility and the Pareto frontier **within that height and catalogue**. If a search stops before that finite enumeration is complete, it has not proved even this bounded negative claim. Increasing H is a search for rational solutions; failure at finitely many heights does not establish unrestricted nonexistence. The executable's `budget` limits its own searches and root refinements, not the size of all possible proofs.

### 7.3 Declared Pareto order and genuine incomparable options

The executable minimizes the six-coordinate vector

\[
(\text{cut dimension},\ \text{added view coordinates},\
\text{changed repair},\ \text{cue degree},\
\text{changed chart},\ -\text{chart margin}).
\tag{7.1}
\]

Empty cut has dimension −1. A dominates B exactly when every coordinate of A is no greater and at least one is smaller. This is not a weighted scalar score. For a finite catalogue, pairwise comparison removes precisely the dominated plans; any surviving plan has no dominating plan in that catalogue, and every removed plan has an explicit dominator. Equal cost vectors do not dominate each other.

For α<1 and the scalar view, radial repair with enrichment has first three costs (0,1,0) when α=0 and (−1,1,0) when α>0. Fiber repair with the original view has (1,0,1). With the other coordinates equal, neither dominates the other: the fiber option uses fewer added coordinates, while the radial option has a smaller cut and preserves the baseline repair. This proves incomparability under the declared objectives. It is not an intrinsic theorem about every imaginable cost function. Modifying a global continuous R while preserving the original view is not a third feasible option when α<1; §3.4 excludes it.

Policy flags remove constructions from the catalogue. Combining the permitted retraction/view construction with each required cue and chart construction yields complete catalogue plans. A proved all-points wall obstruction or incompatible mandatory policy can make that feasible catalogue empty. An empty list caused by unsupported formulas or exhausted search has a different meaning and must remain `INCONCLUSIVE`.

An epsilon-optimal changed chart at an unattained supremum is not a global Pareto optimum among all rational charts. For its achieved margin m<S, the definition of supremum supplies a feasible rational chart with larger margin; a value greater than both m and the identity margin, when needed, ensures a changed chart with the same change cost. More directly, there are arbitrarily many improving values below S, so at most one improving choice is the identity. The remaining cost coordinates are unchanged. The identity itself can remain nondominated because its change cost is zero. The executable therefore reports an attained finite-catalogue frontier and a separate exact supremum/nonattainment certificate, without identifying these two notions.

## 8. Exact arithmetic behind the certificate rules

### 8.1 Quadratic algebraic points and sign comparisons

A point record `(base,direction,radicand)` denotes b+v√r with rational b,v and r≥0. Substituting it into any rational polynomial reduces exactly to A+B√r because (√r)²=r. Addition and multiplication use

\[
(A+B\sqrt r)(C+D\sqrt r)=(AC+BDr)+(AD+BC)\sqrt r.
\]

To determine its sign, handle r=0 or B=0 directly. For r>0, if A and B have the same nonzero sign, the sum has that sign; if either is zero the other term decides it. If their signs differ, compare A² and B²r: the larger absolute term decides the sign, and equality gives zero. Every comparison is rational. The sign of a squared expression is never substituted for the sign of the original expression without this case distinction.

Consequently the checker can evaluate raw polynomial inequalities at cue, wall, and retraction witnesses exactly. Grid membership for an algebraic point follows by these same comparisons against rational cell boundaries. No rounded representative is a proof witness.

### 8.2 Resultants, real-root isolation, and Sturm signs

For a nonzero rational univariate polynomial f, divide by gcd(f,f') to obtain its square-free part g. Form the Sturm sequence g₀=g, g₁=g', g_{j+1}=−rem(g_{j−1},g_j), until the last nonzero constant. At a root of an intermediate sequence term, its two neighbors have opposite signs by the remainder identity; the number of sign variations therefore does not change when that point is crossed. At a simple root of g₀, g₁ is nonzero and g₀ changes from the opposite sign of g₁ to its same sign, so the variation drops by one. It follows that V(a)−V(b), omitting zero entries, counts the distinct roots in (a,b) when neither endpoint is a root.

Signs at infinity follow from leading coefficients and degree parity. A Cauchy bound, for example 1+max_{j<n}|a_j/a_n|, puts every root in a finite interval: beyond it the leading term has absolute value larger than the sum of the others by the geometric-series bound. Rational bisection and exact Sturm counts isolate all distinct roots. Distinct roots have positive separation, so unrestricted refinement terminates; a declared subdivision budget may stop first and must report `INCONCLUSIVE`.

The checker independently verifies interval endpoint nonvanishing, ordering and disjointness, one root in each interval, and equality between the number of intervals and the total real-root count. A repeated-root or zero-discriminant condition is not silently treated as a simple fold. For the quadratic-in-y audit, the exact identities in §3.7 additionally verify the discriminant and its resultant relation.

### 8.3 Universal rules versus pointwise witnesses

Universal claims such as radial range, identity, commutation, cue soundness, reach bounds, and viewport fit are justified by the proved identities and inequalities above after their hypotheses are checked on the raw input. Finite samples are not used to infer those universal claims. Conversely, one exact counterexample suffices to refute an alleged universal property. `candidate_retraction_failure` checks either an ambient point whose polynomial image is not legal, or a legal point not fixed by the polynomial candidate. No discovered witness means only that the bounded search found none.

## 9. Completeness and explicit `INCONCLUSIVE` cases

The mathematical decision scope is as follows. A fixed finite budget can still interrupt a search or root refinement inside a supported family; such interruption is not a negative theorem.

| Question | Complete supported mathematical result | Executable limitation |
|---|---|---|
| Global retraction for a recognized band (0.1) | Exists iff α>0; otherwise the minimum arbitrary cut cardinality is one and minimum dimension zero | Unsupported descriptions or exhausted witness search remain explicit |
| Scalar coordinate view on that band | A continuous global commuting repair exists iff α=1; for α<1 the minimum semialgebraic base-view cut dimension is one | Affine nonzero rescalings and offsets of one coordinate are supported; arbitrary nonlinear/multicoordinate views are not decided |
| Fixed radial view factorization | Exact failure witnesses and the coarsest enrichment theorem | No completeness claim for bounded point search outside the proved family |
| Discrete conditional sign view in dimension two, β>1 | Nonclosed legal enriched image prevents any continuous enriched retraction | Other sign coordinates or altered topologies are not silently covered |
| Reach of the quadratic hypersurface | Exact formula (2.4); executable certifies rationally specified lower bound (2.5) | No arbitrary-set exact-reach implementation is claimed |
| Single-threshold nested-body cue | Minimum degree exactly two; τ−Q classifies target exactly; affine candidates completely diagnosed by (4.1) | Arbitrary targets, Boolean vocabularies, and general nonlinear candidate diagnosis are outside the complete cue profile |
| Diagonal viewport-fit co-norm | Exact rational square of supremum, attainment iff its square root is rational, exact ε construction | This bound omits the finite-grid restrictions and is separate from their optimum |
| Diagonal chart with a finite rational task list | Exhaustive atom-product feasibility decision, exact squared supremum, exact endpoint-sensitive rational-attainment test, exact ε construction | A finite enumeration budget may interrupt this complete mathematical algorithm; arbitrary affine/projective families are not searched |
| Emitted finite task chart | Every transformed point and distinct-label cell comparison is exact | Unlisted states are not certified by a finite task list |
| Finite-grid packing or full two-sided curved wall | Exact impossibility theorems under §5 hypotheses | Guarded tasks and arbitrary curved-cell quantizers require separate claims |
| Finite ambient PL repair on α<β band | Impossible under §6 assumptions | No exclusion of intrinsic PL descriptions or identity on M=C |
| Quadratic-in-one-variable plane-curve discriminant | Exact resultant, root counts, isolated simple folds | Does not synthesize a general repair of that curve |
| Pareto frontier | Exact nondominated subset of all emitted complete policy-catalogue plans | No global frontier over arbitrary formulas, cuts, maps, or chart families |

The global retraction row remains correct at β=1 by restricting to the unit sublevel, and at β>1 by the same argument. The view row uses α≤1, so the only non-obstructed value is α=1, where (3.7) gives the required repair. The α=β=1 case is included for retractions and views but deliberately excluded from the PL no-go rule.

Unknown high-degree/high-dimensional geometry, arbitrary retraction recognition, arbitrary rational-coefficient template synthesis, unsupported cue or chart vocabularies, and unfinished bounded searches are `INCONCLUSIVE`. A decision marked `CERTIFIED` means its stated construction or theorem has a certificate; it does not automatically mean an allowed plan solves every requested task. A decision marked `OBSTRUCTED` requires its applicable negative theorem. No missing certificate, empty search result, or empty partial catalogue is itself an impossibility certificate.

## 10. References and dependency of the proofs

- **[S]** A. Skopenkov, *Extendability of Simplicial Maps is Undecidable*, Discrete & Computational Geometry 69 (2023), 250–259, Theorem 1.1 and its preceding paragraph. [Author's full paper](https://arxiv.org/html/2008.00492v2); [journal DOI](https://doi.org/10.1007/s00454-022-00454-0). Used for the established undecidability theorem and continuous/PL equivalence; §1.4 supplies the semialgebraic reductions and certificate consequence.
- **[C]** M. Čadek, M. Krčál, J. Matoušek, L. Vokřínek, U. Wagner, *Extendability of Continuous Maps Is Undecidable*. [Full paper](https://arxiv.org/html/1302.2370v1). Earlier primary source for the extension undecidability results underlying [S].
- **[F]** H. Federer, *Curvature Measures*, Transactions of the American Mathematical Society 93 (1959), 418–491, §§4.1 and 4.8. [Paper](https://users.math.msu.edu/users/iwenmark/Teaching/MTH995/Papers/MMod_Federer.pdf); [DOI](https://doi.org/10.2307/1993504). Used for the definition of reach. The exact quadratic formula and executable lower bound are proved in §2.
- **[P]** D. Perrucci and M.-F. Roy, *Elementary Recursive Quantifier Elimination Based on Thom Encoding and Sign Determination*, Annals of Pure and Applied Logic 168 (2017), 1588–1604, Theorem 1. [Authors' full paper](https://arxiv.org/html/1609.02879v2); [DOI](https://doi.org/10.1016/j.apal.2017.03.001). Used only for the explicitly identified general real-QE results, not as an assertion that the executable implements that algorithm.
- **[B]** S. Basu, *Algorithms in Real Algebraic Geometry: A Survey*, §§2.1 and 3.5. [Author-hosted paper](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf); [arXiv](https://arxiv.org/abs/1409.1534). Used for real-algebraic algorithm scope and effective semialgebraic triangulation/cell-decomposition facts.
- **[H]** A. Hatcher, *Algebraic Topology*, §3.2, especially the projective-space cup-product calculation; basic homology and functoriality are in Chapters 2–3. [Author-hosted Chapter 3](https://pi.math.cornell.edu/~hatcher/AT/ATch3.pdf); [author's book page](https://pi.math.cornell.edu/~hatcher/AT/ATpage.html). The CP² obstruction uses these established computations; its rational polynomial realization and the contradiction are given in §1.3.

