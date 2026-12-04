# Q149 resolved: deriving continuous choices from native plane constraints

## 1. Result and contract

There is a complete, effective construction for an oriented real two-plane field over a finite triangulated orientable surface, with a unit section prescribed on a named subcomplex. It derives its local frames and integer winding data from the matrix entries. It returns either an evaluable global section or a finite obstruction certificate excluding **every continuous section satisfying the prescription**. The decision reduces to transporting integer turns across unprescribed edges. A closed region whose remaining boundary is prescribed must have total turn zero.

The mathematical algorithm permits continuous piecewise rational-polynomial matrices of constant rank, in any finite ambient dimension. The executable producer and checker use the smaller, unbounded class of rational piecewise affine nonzero row matrices in three ambient coordinates, with prescribed arrows given by normalized piecewise rational-polynomial vectors on a subgraph. This is a restriction of the expression grammar, not a fixed list of surfaces: the number of vertices, triangles, handles, boundary curves and prescribed edges is unbounded. Matrix entries can determine a nonzero obstruction. The native torus example below demonstrates this without supplying a transition function or a characteristic number.

The required higher-dimensional and dependent-choice controls are settled separately. A first section on the five-sphere does not imply a compatible pair. A prescribed first map on the two-sphere can obstruct the second even though replacing that first map permits a pair. No claim is made that greedily solving individual stages decides arbitrary witness dependencies.

### What a successful drawing means

Write the original constraints as a tower

\[
E_r\xrightarrow{p_r}E_{r-1}\longrightarrow\cdots
\longrightarrow E_1\xrightarrow{p_1}X.
\]

A point of \(E_i\) is a tuple \((x,v_1,\ldots,v_i)\) satisfying the first \(i\) constraints. A solution is a continuous map \(s:X\to E_r\) whose composite to \(X\) is the identity, with the prescribed coordinates fixed on the named subset. This quantifies over compatible tuples. The statement \(\forall x\,\exists(v_1,\ldots,v_r)\) is weaker.

An atlas answer has a different domain: \((x,i)\), where \(i\) names a valid chart. A history-dependent answer has a path or state as an additional input. Neither is a section on \(X\) unless the returned tuple is independent of that extra input.

For a matrix field \(M(x)\) with \(n\) columns and rank \(n-2\), the supported section problem is

\[
E_x=\ker M(x),\qquad M(x)v(x)=0,\qquad\|v(x)\|=1,
\qquad v|_A=s_A.
\]

The surface's coordinates and the coordinates of \(v\in\mathbb R^n\) are distinguished. A triangle identifier and barycentric coordinates specify the original point through the supplied coordinate map; they are not a replacement meaning for the witness.

The declared reader operations are rational/algebraic arithmetic and sign tests, positive square roots, matrix projection and change of basis, evaluation of circle rotations and continuous argument increments, traversal of an identified edge, and addition of signed integers. The designer supplies the geometric meaning of the original coordinates and of a unit arrow. The producer derives all chart guards, frames, transitions and turn counts used with those operations.

## 2. Finite input and verifiable promises

The general input consists of:

1. A finite simplicial complex \(K\), its vertex identifications and triangle incidences, and coordinate access to the original surface \(X\cong |K|\). Queries either supply a simplex identifier and barycentric coordinates, as in the executable reader, or use a rational semialgebraic homeomorphism to native coordinates supplied by a finite graph formula. In the latter case inverse point localization is a real-algebraic query and its cost is charged. An unspecified arbitrary coordinate map would not suffice for that claim. Each edge has one or two incident triangles. Each vertex link is an interval or a circle. These finite checks verify the surface promise. Triangle orientations must induce opposite directions on each interior edge; a graph traversal obtains such orientations or rejects the orientability promise.
2. A matrix of rational polynomials in barycentric coordinates on each triangle. The matrices agree on identified edges, verified by polynomial identities. Rational functions with certified nonzero denominators are equally admissible. The matrix dimensions and the number of simplices are not fixed.
3. The rank promise \(\operatorname{rank}M(x)=n-2\) at every point, including boundaries. All larger minors vanish and the sum of squares of the minors of size \(n-2\) is strictly positive. These are decidable real-algebraic statements on each closed triangle. For rank zero the matrix must be zero.
4. A named subcomplex \(A\). The prescribed map \(s_A\) has a semialgebraic graph formula with rational, or finitely encoded real-algebraic, coefficients. It defines exactly one value at each point of \(A\), is continuous, agrees at identified points, and satisfies the unit and kernel equations. Uniqueness, existence and the epsilon–delta condition on each closed simplex are first-order real-algebraic checks, as are agreement and the equations. In the implementation, \(A\) is a subgraph and an arrow is a nonzero rational-polynomial vector divided by its norm; edge pieces have rational endpoints.
5. An orientation of the plane field, or the promise that one exists. It is obtained and checked from the derived frames below. Orientability of the base does not imply orientability of its plane field.

Invalid rank, discontinuous prescriptions, nonmanifold links, or a failed orientation promise are **invalid inputs**, not proofs that a valid section problem has a negative answer. The particular local expression grammar must also be stated; unsupported expressions do not receive a mathematical verdict.

If a compact semialgebraic surface is supplied before a triangulation, its named **closed** semialgebraic prescribed subsets can be made subcomplexes by a compatible triangulation. For this optional theoretical extension, admit continuous matrix functions specified by rational semialgebraic graph formulas: pulling back polynomial entries through a semialgebraic triangulation need not keep them polynomial. All projection guards and winding decisions below remain first-order semialgebraic. That conversion has a cost; the implementation starts with a triangulation and does not perform it. Effective real quantifier elimination and compatible triangulation are available algorithms; Basu's Theorem 4.5 gives a general triangulation bound of \((sd)^{2^{O(k)}}\) arithmetic operations in ambient dimension \(k\), with the paper's conventions for polynomial count \(s\) and degree \(d\). This is not a bit-complexity bound for this entire construction. [Basu, §§2, 4](https://www.math.purdue.edu/~sbasu/ams_final_submission.pdf).

## 3. Deriving coordinates from the matrices

### 3.1 Arbitrary ambient dimension

On a region where \(r=n-2\) selected rows form an independent matrix \(B\), form the orthogonal projection

\[
P=I-B^{\mathsf T}(BB^{\mathsf T})^{-1}B.
\]

It projects onto \(\ker M\); different valid row selections give the same \(P\). Try pairs of ambient coordinate vectors \(e_i,e_j\), and retain a pair for which

\[
D_{ij}=(e_i^{\mathsf T}Pe_i)(e_j^{\mathsf T}Pe_j)
       -(e_i^{\mathsf T}Pe_j)^2>0.
\]

The projected coordinate vectors span the two-dimensional kernel, so some pair works at each point. Gram–Schmidt gives a frame \(F=(f,g)\):

\[
f=\frac{Pe_i}{\|Pe_i\|},\quad
g=\frac{Pe_j-f(f\cdot Pe_j)}{\|Pe_j-f(f\cdot Pe_j)\|}.
\]

The positive determinant guard certifies every denominator. Enumerate valid row and coordinate choices, and refine the source triangulation until each closed triangle has one valid choice throughout. Real quantifier elimination checks each proposed guard. This process terminates: the strict guards give a finite open cover, compactness gives a Lebesgue number, and repeated barycentric subdivisions have mesh tending to zero. Original-coordinate access and prescriptions are pulled back under the explicit subdivision maps.

For adjacent triangles \(f,h\), calculate

\[
R_{fh}(x)=F_f(x)^{\mathsf T}F_h(x).
\]

Its determinant is constantly \(+1\) or \(-1\) on their common edge. Propagate orientation signs through the dual graph and flip second frame vectors when required. A contradictory sign product on a dual cycle rejects the oriented-plane promise. On a surface, the incident triangles at each vertex are connected through incident edges, so the same check also enforces agreement at vertex-only intersections. After orientation, \(R_{fh}\in SO(2)\), and

\[
F_h=F_fR_{fh},\qquad z_f=R_{fh}z_h
\]

are the exact changes of coordinates for a physical arrow \(F_fz_f=F_hz_h\). No transition function was supplied by the author.

### 3.2 Exact affine row matrices in three coordinates

For the executable subclass, write \(M=n^{\mathsf T}\), where \(n\) is affine on a triangle and has rational vertex values \(n_0,n_1,n_2\). It is nonzero on that triangle exactly when

\[
0\notin\operatorname{conv}\{n_0,n_1,n_2\}.
\]

A rational separating vector \(h\) with \(h\cdot n_i>0\) for all three vertices certifies this. Such an \(h\) can be computed exactly: enumerate the nonempty affinely independent subsets of the three vectors, solve the rational least-norm affine-combination equations on each subset, retain nonnegative barycentric solutions, and choose the candidate of least norm. The closest vector \(h\ne0\) satisfies \(h\cdot n_i\ge\|h\|^2>0\).

Choose a rational vector \(a\ne0\) perpendicular to \(h\), for example \(h\times e_j\) for the first nonparallel axis. Then \(n\) is never parallel to \(a\). Define

\[
p=n\times a,\quad q=n\times p,\quad
f=p/\|p\|,\quad g=q/\|q\|.
\]

The frame is valid on the entire closed triangle, and \(f\times g=\widehat n\). The separator's three rational inequalities certify the construction. An alternative implementation can refine until one coordinate of \(n\) has a strict common sign and choose a different coordinate axis as \(a\); this is the same guarded construction with additional source subdivision.

This orientation follows the normal supplied by the row matrix. Changing \(n\) to \(-n\) preserves every legal arrow and reverses the sign of the obstruction class and its region pairings. If the producer also recomputes its vertex and edge choices, the displayed cochain can additionally change by a coboundary. The existence verdict is unchanged.

## 4. The complete obstruction calculation

### 4.1 Build the one-dimensional part

Keep \(s_A\) exactly. Choose a legal unit arrow at each remaining vertex. On an unprescribed edge, use either adjacent triangle's derived frame to join the two endpoint directions continuously. For endpoints that would make a straight interpolation pass through zero, insert a quarter-turn pivot. Normalize the resulting piecewise affine coordinate path and convert it back with the edge frame.

All steps use finitely many polynomial or algebraic expressions and explicit positive guards. The edge is assigned **one** arrow path, used by both incident triangles. It is not independently chosen twice. The circle fibre is connected, so this step always succeeds on valid input.

### 4.2 Measure one integer per unprescribed face

Give every edge a fixed orientation. For an oriented triangle \(f\notin A\), follow its three boundary arrows in induced boundary order, express them in \(F_f\), and compute

\[
c_f=\deg\big(F_f^{\mathsf T}s|_{\partial f}:\partial f\to S^1\big)\in\mathbb Z.
\]

This is a turn count, not a measurement of the triangle's screen angles.

Here is a finite exact degree certificate. Subdivide each semialgebraic boundary arc until its direction remains in an open half-plane around its initial direction; certify the positive dot-product inequality on each subinterval. Compactness and nonvanishing guarantee termination. Replace each arc by the segment joining its endpoint coordinates. The straight interpolation homotopy stays in the certified half-plane and cannot meet zero. Join positively proportional endpoints by radial segments if their unnormalized lengths differ. Choose a rational ray avoiding the finitely many polygon vertices, and count its signed crossings using exact determinants and order tests. The resulting integer is \(c_f\).

For rational-polynomial paths in the three-dimensional implementation, use the rational-polynomial coordinate pair \((s_{\mathrm{raw}}\cdot p,s_{\mathrm{raw}}\cdot q)\). Its two entries differ from orthonormal coordinates by positive scale factors. Interpolating those factors to one is a nonvanishing homotopy, so it has the same degree. Strict positivity tests can use exact univariate root isolation or rational Bernstein subdivision. The certificate does not round a sampled angle sum.

### 4.3 State exactly which choices can change these turns

Let \(b_e\in\mathbb Z\) add that many complete positive turns along an unprescribed oriented edge, keeping its endpoints. Put \(b_e=0\) on prescribed edges. Let

\[
D_{fe}=\begin{cases}
+1&\text{if the boundary of }f\text{ traverses }e\text{ forward},\\
-1&\text{if it traverses }e\text{ backward},\\
0&\text{otherwise}.
\end{cases}
\]

Then the new face degrees are exactly

\[
\boxed{c'=c+Db.}
\]

An edge between two oriented triangles has opposite incidences, so its turn adds to one face and subtracts from the other. A prescribed edge cannot transport a turn. Changing a frame throughout a disk has boundary degree zero. Changes of the initial vertex arrows do not create additional invariants: connect old and new vertex arrows by paths in their circle fibres, extend these changes over incident edges, and compare the resulting edge paths relative to their endpoints. Their differences are integers \(b_e\). Thus every legal continuous global section would give a solution of \(c+Db=0\), even if it uses completely different vertex values and local formulas.

Here is a direct proof of that last quantifier. Suppose a global section \(t\) existed. At each free vertex choose a real rotation angle taking \(t(v)\) to the producer's chosen \(s(v)\), and choose angle zero at vertices of \(A\). Extend these finitely many angles as a real piecewise affine function on \(K\). Rotating \(t\) by this function gives a global section \(t'\) with the producer's vertex values and with \(t'|_A=s_A\). Along a free edge, the oriented ratio of \(t'\) to \(s\) is now a circle loop based at one. Its degree is an integer \(b_e\). On each face the ratio adds the signed sum of these degrees to \(c_f\), while the boundary of \(t'\) has degree zero because \(t'\) extends over the face. Hence \(c+Db=0\). This argument applies to arbitrary continuous \(t\), without a semialgebraic or formula-size restriction.

### 4.4 Solve by a dual graph

Draw a vertex for each triangle outside \(A\). Join two dual vertices across an unprescribed interior edge. An unprescribed boundary edge joins its triangle to an exterior sink. Prescribed edges block these joins. Work separately in each connected dual region.

- If the region reaches an exterior sink, a spanning tree transports all face turns to that sink.
- If it has no exterior sink, a spanning tree can cancel all but one face. The last face receives the region total
  \(C_R=\sum_{f\in R}c_f\). Cancellation is possible exactly when \(C_R=0\).

This is a complete integral test. No rational relaxation and no omitted divisibility condition are involved: every permitted column of \(D\) is a signed incidence column of this graph. It also covers internal prescribed curves and prescribed two-dimensional subcomplexes. Edges of a prescribed triangle already belong to \(A\), so no permitted dual edge can cross them.

If \(C_R\ne0\), set \(z_f=1\) on that coherently oriented region and zero elsewhere. The checker verifies

\[
z^{\mathsf T}D=0,\qquad z^{\mathsf T}c=C_R\ne0.
\]

These two finite equations prove that no integer \(b\) works. The preceding comparison with any hypothetical section proves that **no continuous permitted section exists**, rather than only rejecting the producer's choices. The listed triangles are the source pieces supporting the obstruction.

The class \([c]\in C^2(K,A;\mathbb Z)/\delta C^1(K,A;\mathbb Z)\) is the relative Euler obstruction. The equality with the usual Euler class is standard; the decision and its sufficiency have just been proved directly in dimension two. [Hatcher, §3.3 and Proposition 3.22](https://pi.math.cornell.edu/~Hatcher/VBKT/VB.pdf).

## 5. Producing the actual global arrow

Suppose the graph calculation gives \(b\) with \(c+Db=0\). Let \(J_x\) be the positive quarter turn in the oriented plane. For a three-dimensional normal, \(J_xv=\widehat n(x)\times v\). Replace the edge path, parameterized forward by \(t\in[0,1]\), by

\[
s'_e(t)=\cos(2\pi b_et)s_e(t)+\sin(2\pi b_et)J_ts_e(t).
\]

The endpoints and prescribed edges remain exactly unchanged. Every face now has degree zero. In its frame, its boundary arrow therefore has a continuous real-valued angle lift \(\theta_f:\partial f\to\mathbb R\) with equal values at the starting and ending point. The winding certificate constructs this lift by accumulating branch-local argument increments; a certified open-half-plane segment has a unique increment of absolute value less than \(\pi\).

Let \(o_f\) be the barycenter. Write a noncentral point uniquely as

\[
x=(1-r)o_f+r y,\qquad y\in\partial f,\quad0<r\le1.
\]

Choose any fixed \(\theta_{0,f}\), and define

\[
\Theta_f(x)=(1-r)\theta_{0,f}+r\theta_f(y),
\qquad
v_f(x)=F_f(x)
\begin{pmatrix}\cos\Theta_f(x)\\\sin\Theta_f(x)\end{pmatrix}.
\]

At the barycenter use \(\Theta_f(o_f)=\theta_{0,f}\). The bounded boundary lift proves continuity there. On every edge this is precisely \(s'_e\). Consequently adjacent triangles return the same ambient vector, including at vertices. The finite closed-set pasting argument gives a continuous section on all of \(X\). Prescribed faces retain \(s_A\) instead of being refilled.

The formula is an evaluable construction, not just a vanishing-class assertion. A fresh rational or real-algebraic source point can be located exactly, converted to barycentric coordinates, and evaluated to requested numerical precision. The mathematical section is defined on all real points. Exact equality of two triangle descriptions follows from the common edge formula, independently of floating-point evaluation error. Trigonometric values can be retained as finite expressions or approximated with certified arithmetic if error bounds are required.

### Failure repair and what it gives up

On any chart, \(v_f(x)=f_f(x)\) is already a valid local arrow. On an overlap, independently choosing the first vector of each frame need not give the same physical arrow. The transition matrix lets the reader measure that discrepancy, or express one already chosen arrow in the other chart. Coordinate conversion does not make two distinct local choices equal.

Another repair transports all degrees within a dual region to one selected face and punctures that face. The boundary loop extends over the punctured face by radial retraction, even when its degree is nonzero. This yields a section on the surface with the selected points removed; an obstruction prevents filling those punctures. It preserves prescribed arrows and continuity on the reduced domain, and explicitly drops totality on the original surface.

Thus the available repairs relax either independence from a chart label or coverage of every original point. A discontinuous single-valued branch rule instead relaxes continuity. These are different promises and are labeled separately in the reader instructions.

If prescribed arrows must be retained, use the punctured repair as one open chart \(X\setminus P\), where \(P\) is the finite set of unfilled face centers. Add a small open disk around each point of \(P\), strictly within its face and disjoint from \(A\), with the first frame vector as its local arrow. This is a full open cover and it preserves every prescription wherever applicable. The two answers on a punctured disk differ by a circle-valued ratio of degree equal to that face's residual charge. The repair therefore gives explicit same-point disagreements, rather than merely a list of formulas with poles.

## 6. The required controls

### 6.1 Sphere normals \(x+a e_3\)

For any nonzero \(n\) and auxiliary axis \(d\), put

\[
P_nd=d-\frac{n\cdot d}{n\cdot n}n,
\qquad V_d(n)=\frac{P_nd}{\|P_nd\|}.
\]

The exact guard is \((n\cdot n)(d\cdot d)-(n\cdot d)^2>0\). The formula returns a unit arrow in the original ambient coordinates, perpendicular to the native row \(n^{\mathsf T}\).

For \(a=0\), the attempt \(V_{e_1}(x)\) fails precisely at \(x=\pm e_1\). The rule \(V_{e_2}(x)\) works on neighborhoods of both points. This identifies failures of a particular formula; it does not by itself prove that every formula fails.

To obtain that universal obstruction directly, derive the following oriented orthonormal frames for \(x=(x_1,x_2,x_3)\in S^2\):

\[
\begin{aligned}
f_N&=\left(1-\frac{x_1^2}{1+x_3},-\frac{x_1x_2}{1+x_3},-x_1\right),\\
g_N&=\left(-\frac{x_1x_2}{1+x_3},1-\frac{x_2^2}{1+x_3},-x_2\right),\\
f_S&=\left(1-\frac{x_1^2}{1-x_3},-\frac{x_1x_2}{1-x_3},x_1\right),\\
g_S&=\left(\frac{x_1x_2}{1-x_3},-1+\frac{x_2^2}{1-x_3},-x_2\right).
\end{aligned}
\]

The north frame excludes the south pole; the south frame excludes the north pole. To derive them, for a unit pole vector \(a\) form the reflection

\[
H_a(x)=I-\frac{(a+x)(a+x)^{\mathsf T}}{1+a\cdot x},\qquad x\ne-a.
\]

It satisfies \(H_a a=-x\). Apply \(H_{e_3}\) to \((e_1,e_2)\) and \(H_{-e_3}\) to \((e_1,-e_2)\); the resulting columns are exactly those displayed above. Equivalently, \(H_a(I-2aa^{\mathsf T})\) is the meridian rotation taking \(a\) to \(x\), and has the same action on the pole's perpendicular plane. Direct substitution of \(x_1^2+x_2^2+x_3^2=1\) verifies unit lengths, orthogonality, and \(f_N\times g_N=f_S\times g_S=x\). No frame is part of the input.

At the equator \(x=(\cos\theta,\sin\theta,0)\), direct dot products give

\[
F_N^{\mathsf T}F_S=
\begin{pmatrix}
-\cos2\theta&\sin2\theta\\
-\sin2\theta&-\cos2\theta
\end{pmatrix}
=\operatorname{Rot}(2\theta+\pi).
\]

Its degree is two. If \(F_Nz_N=F_Sz_S\) were a global arrow, the two maps \(z_N,z_S\) would extend over their hemisphere disks. Each equatorial degree would therefore be zero, but \(z_N=(F_N^{\mathsf T}F_S)z_S\) would force their degree difference to be two. This contradiction excludes **all** continuous choices. The same calculation explains the hairy-ball baseline and identifies the missing two-dimensional test.

Restriction to any loop does admit a closed choice. Trivialize the pulled-back oriented plane field along the interval tracing the loop; at the return endpoint its frame differs by a rotation. A compensating path of rotations makes the endpoints agree. This one-dimensional repair cannot fill the degree-two transition over the sphere.

At a fresh overlap point \(x=(1,1,1)/\sqrt3\), two valid local arrows are

\[
V_{e_1}(x)=(2,-1,-1)/\sqrt6,
\qquad V_{e_2}(x)=(-1,2,-1)/\sqrt6.
\]

Their dot product is \(-1/2\) and their positively oriented sine is \(\sqrt3/2\): they differ by \(2\pi/3\) at the same original \(x\). Both are attainable, but they cannot be identified as one answer.

For \(a=2\), write \(n=x+2e_3\). Its third coordinate is at least one, so it is never parallel to \(e_1\). Consequently \(V_{e_1}(n)\) is a global solution. Its restriction to every patch agrees because every patch evaluates that one formula. This is a positive certificate, not just an absence of the previous obstruction.

### 6.2 Rotation is a change of presentation

For an orthogonal transformation \(Q\), transform the native vectors and the selected auxiliary axis together. Then

\[
P_{Qn}(Qd)=Q(P_nd),\qquad V_{Qd}(Qn)=Q V_d(n).
\]

Thus validity and nonvanishing are invariant. The bias \(e_3\) in the input and the independently chosen drawing axis \(e_1\) have different roles, and both roles are recorded. A producer that selects a new coordinate axis after re-description may obtain a different legal section; it has made a new design choice. Euler vanishing is invariant. Reversing an orientation reverses its displayed sign, not its zero/nonzero status.

No canonical equivariant choice is asserted. At a point on the bias axis, the rotations fixing the native data rotate every legal perpendicular unit arrow. A choice invariant under all of those rotations cannot exist. That extra symmetry contract is stronger than the section contract in this question.

### 6.3 A first arrow on \(S^5\), but no compatible pair

For \(x\in S^5\subset\mathbb R^6\), let

\[
Jx=(-x_2,x_1,-x_4,x_3,-x_6,x_5).
\]

Since \(J^{\mathsf T}J=I\) and \(J^{\mathsf T}=-J\), \(v(x)=Jx\) is a global unit vector perpendicular to \(x\). If any first choice admitted a continuous second unit arrow \(w\perp x,v\), the pair would be two independent tangent fields.

Adams' theorem gives a maximum of \(\rho(n)-1\) independent fields on \(S^{n-1}\), where \(n=(2a+1)2^{c+4d}\), \(0\le c\le3\), and \(\rho(n)=2^c+8d\). For \(n=6\), \(\rho(6)-1=1\). Therefore **no first choice** admits the full pair on \(S^5\). [Adams, Theorem 1.1](https://www.math.ens.psl.eu/~benoist/refs/Adams.pdf).

Keeping the particular first field \(Jx\), put

\[
Q_x=I-xx^{\mathsf T}-(Jx)(Jx)^{\mathsf T},\qquad
w_i(x)=Q_xe_i/\|Q_xe_i\|.
\]

Each formula is legal on its nonzero guard. These six open guards cover the sphere because \(\sum_i\|Q_xe_i\|^2=\operatorname{tr}Q_x=4\). They give the promised local second construction while keeping the first. Their possible disagreement at identical \(x\) is why they are an atlas, not a global pair.

On \(S^3\subset\mathbb H\), use \(v(q)=iq\), \(w(q)=jq\). If \(q=(a,b,c,d)\), then

\[
iq=(-b,a,-d,c),\qquad jq=(-c,d,a,-b),\qquad kq=(-d,-c,b,a).
\]

The four columns \(q,iq,jq,kq\) have Gram matrix \((a^2+b^2+c^2+d^2)I\). Hence on the unit sphere the last three columns form a continuous orthonormal tangent frame. These formulas directly supply the compatible pair in original coordinates.

### 6.4 Keeping or replacing a first mark

The first mark in this example is any unit direction \(u(x)\), with no requirement that it be tangent to \(x\). Keeping the prescribed map \(u(x)=x\) makes the second plane \(u(x)^\perp=T_xS^2\), whose obstruction is two. No global second mark exists.

If replacement is permitted, set

\[
u(x)=e_3,\qquad w(x)=e_1\quad\text{for all }x\in S^2.
\]

At the original object \(x=e_1\), the first mark has changed from \(e_1\) to \(e_3\); the original object has not changed. The revised pair keeps unit length, orthogonality, continuity and independence from history. It relinquishes preservation of the prescribed first map.

Replacement here is not a homotopy through unit first maps. The identity \(S^2\to S^2\) has degree one and a constant map has degree zero. More generally the second plane is the pullback of \(TS^2\) by \(u\), so its Euler number is \(2\deg u\). Keeping the homotopy class of the identity would therefore still block the second mark.

## 7. Boundary changes and an independently chosen native matrix

### 7.1 Disk, annulus, and several prescribed boundaries

For the constant horizontal plane, the disk's relative obstruction is the winding of its boundary arrow. Degree zero extends; degree one does not. Pointwise feasibility is identical in the two inputs. A radial arrow on the punctured disk retains the once-winding boundary and fails to extend at its center. A constant center-chart arrow supplies a local alternative whose disagreement around that puncture has degree one.

On an annulus, use the same increasing angular convention on both circles. Their induced boundary orientations are opposite. The obstruction is

\[
k_{\mathrm{outer}}-k_{\mathrm{inner}}.
\]

Thus two degree-one boundary maps extend together, even though neither degree-one map extends across a disk. If their parameterizations differ but their degrees agree, lift their ratio to a real angle on the circle and interpolate that angle across the annulus. This supplies the extension, not merely its homotopy class.

For a planar surface with two holes, prescribed degrees in common counterclockwise conventions give

\[
k_{\mathrm{outer}}-k_{\mathrm{hole\,1}}-k_{\mathrm{hole\,2}}.
\]

The executable source is a \(6\times4\) rectangular grid with two unit cells removed, triangulated into 44 triangles. The values \((2,1,1)\) extend. Changing only the outer boundary to obtain \((1,1,1)\) gives obstruction \(-1\). The producer actually transports the initial \(+2,-1,-1\) face turns through permitted edges in the first case.

An internal prescribed circle can separate two tests even when the total over the entire surface is zero. Fill the annulus's hole, prescribe winding zero on the outer boundary and winding one on the internal circle. The inner disk has obstruction \(+1\), and the annular region has obstruction \(-1\). Their sum is zero but the fixed circle prevents transport between them. Removing the internal-circle prescription changes the verdict to success without changing the matrix or the outer boundary. This is why the algorithm checks every sealed dual region.

### 7.2 Native torus matrices

The original objects are phase pairs \((s,t)\in(\mathbb R/4\mathbb Z)^2\). Define piecewise affine coordinate functions by their periodic values:

| Phase | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| \(C\) | 1 | 0 | -1 | 0 |
| \(S\) | 0 | 1 | 0 | -1 |

Interpolate linearly between consecutive phases. Supply only the native matrix

\[
M_m(s,t)=\begin{pmatrix}S(s)&S(t)&m+C(s)+C(t)\end{pmatrix}.
\]

Split the periodic \(4\times4\) square grid along increasing diagonals. It has 16 distinct vertices and 32 triangles. The matrix is rational affine on each triangle and agrees across all identified edges. Neither a map to a sphere nor an obstruction value is part of this source.

For \(m=1\) and \(m=3\), rank is one everywhere. The first two entries vanish simultaneously only at \((s,t)\in\{0,2\}^2\), where the third entries are \(m+2,m,m,m-2\), all nonzero at those two parameters.

For an independent mathematical check, normalize the derived normal \(n_m=M_m^{\mathsf T}\). At \(m=1\), the north pole has preimages \((0,0),(0,2),(2,0)\) with local degrees \(+1,-1,-1\). The sign follows from the slopes of \(S\), positive at phase zero and negative at phase two; division by the positive third coordinate does not change the local orientation. The normal map has degree \(-1\). Its perpendicular plane field is the pullback of \(TS^2\), so its Euler number is \(-2\). The exact producer independently recovers total winding \(-2\) from its polynomial edge paths.

At \(m=3\), the third matrix entry is at least one. The projected-axis formula \(V_{e_1}(n_3)\) gives a global arrow, and the producer also constructs one by its generic gluing method. These two legitimate choices need not be identical. The matrix change therefore changes the verdict. At the intervening parameter \(m=2\), the row vanishes at \((2,2)\); the two cases are not joined by a family preserving the rank promise.

At the fresh original object \((s,t)=(1/2,5/2)\), the \(m=3\) row is \((1/2,-1/2,3)\). The explicit global rule returns

\[
v=\frac{(37,1,-6)}{\sqrt{1406}}.
\]

The reader checks \(M_3v=(37/2-1/2-18)/\sqrt{1406}=0\) and \(37^2+1^2+(-6)^2=1406\).

At the same phase pair for \(m=1\), two valid local arrows are

\[
v_1=(5,1,-2)/\sqrt{30},\qquad
v_2=(1,5,2)/\sqrt{30}.
\]

They have dot product \(1/5\) and oriented sine \(2\sqrt6/5\). Their disagreement is real, while their legality is checked directly against the same native row. The global impossibility comes from the region sum \(-2\), not from that one disagreement alone.

Applying \((v_1,v_2,v_3)\mapsto(v_2,-v_1,v_3)\) to every ambient vector gives a harmless re-description. The checked obstruction remains \(-2\), although individual chart axes and face turns may change. Exact midpoint subdivision of the annulus likewise preserves success while changing its local cochain and required edge turns. Any number of subdivisions is admitted by the same finite grammar.

## 8. Producer, checker, drawings, and reader operations

The accompanying `q149` directory is a complete runnable implementation. It needs Python 3 and SymPy for the producer, checker and exact reader. NumPy and Matplotlib are used only to regenerate the scientific drawings. Node is used only when rebuilding and checking the standalone interactive reader. The delivered reader works offline without those development tools.

### 8.1 Source grammar

The native JSON fields are:

| Field | Exact meaning |
|---|---|
| `normals` | One rational vector of length three at each vertex. Its barycentric interpolation is the native row matrix on each triangle. |
| `triangles` | Three distinct vertex indices per simplex. Vertex/edge identifications are specified by identical indices; source orientations may be repaired coherently. |
| `fixed_vertices` | Optional nonzero rational raw arrows, keyed by vertex index. Their normalized directions are prescribed. |
| `fixed_edges` | Optional prescribed paths, keyed by the increasing pair `i,j`. Parameter \(t\) goes from vertex \(i\) to vertex \(j\). |
| Edge path piece `a,b,v` | Rational interval endpoints, with three coefficient arrays in increasing powers of the edge's global parameter \(t\). Normalize this polynomial vector. Pieces partition \([0,1]\), are nonzero, perpendicular to the interpolated normal, and agree in normalized direction at their joins. |
| `positions`, `name` | Optional drawing coordinates and title. Screen positions are not evidence for surface topology or the plane constraints. |

Integers and rational strings such as `"2/7"` are exact inputs. The incidence list defines the abstract surface. The reader's original point is a simplex with barycentric coordinates, modulo the declared face identifications. For the native torus, these are also converted to phase coordinates modulo four. An external geometric source must supply its coordinate map; that map is part of the declared meaning, not inferred from a screen picture.

The subclass's closed-surface Euler numbers are even because its plane fields are pullbacks of \(TS^2\). Its relative obstructions can be arbitrary integers. The general matrix algorithm in §§2–5 is not subject to the evenness restriction. The executable deliberately does not advertise a parser for arbitrary ambient matrix dimensions or prescribed two-dimensional faces.

### 8.2 What the two programs do

`engine.py produce` derives separating vectors, local frames, vertex arrows, polynomial edge paths, exact boundary windings, the dual graph, and the integral solution or obstruction. Negative outputs also give edge turns for a prescribed-data-preserving punctured section, its residual degrees, and the omitted face centers.

`engine.py check` rereads the original source and verifies surface links, rank, all frame guards, polynomial kernel identities, nonvanishing of every edge path, agreement at endpoints, preservation of prescribed data, exact face windings, dual-region annotations, and either \(c+Db=0\) or \(z^{\mathsf T}D=0\ne z^{\mathsf T}c\). It also checks the repair's residual equation. It never invokes `produce`. The two routines use the same rational and polynomial arithmetic library, so this is an independently checking routine, not a claim of a formally verified or implementation-independent trusted base.

The exact degree implementation isolates real roots of the polynomial transverse to a generic rational ray. Odd crossings contribute their orientation sign; tangencies contribute zero. Endpoint-ray coincidences are avoided by a finite search through more slopes than the number of endpoints. This handles repeated and algebraic roots. The checker recomputes these counts from the source-derived paths; it does not trust an alleged obstruction number.

### 8.3 Run and query

From the extracted `q149` directory, the following are complete commands:

```sh
python3 fixtures.py generated
python3 engine.py produce generated/native_torus_m_1.source.json torus-new.certificate.json
python3 engine.py check generated/native_torus_m_1.source.json torus-new.certificate.json
python3 engine.py read generated/pants_2_1_1.source.json generated/pants_2_1_1.certificate.json 21 1/7 2/7 4/7 --exact --digits 35
python3 engine.py read generated/internal_ring_kept.source.json generated/internal_ring_kept.certificate.json 0 1/4 1/3 5/12 --repair --digits 35
python3 -m unittest -v test_engine.py
```

`--exact` returns finite expressions using rational arithmetic, square roots, exact-sign-selected argument branches, sine and cosine. `--digits` evaluates those expressions at the requested decimal precision. It avoids converting the source to machine floats before forming the expression. The default command and the interactive reader use numerical coordinates for display; those numerical values are not the evidence for the topological verdict.

`--repair` returns the continuous prescribed-data-preserving section on the punctured domain and rejects the omitted centers. `--local` returns the first local frame vector. In a failure atlas, use that latter formula on a strictly interior center disk, which is disjoint from the prescribed subgraph; applying it indiscriminately on prescribed edges would change the task.

### 8.4 Drawings and how to read them

- `controls.svg` derives the two-turn sphere transition, locates the projection formula's zeros, shows valid replacements there, and contrasts the compatible-tuple controls.
- `torus.svg` displays the native matrix's four possible simultaneous zeros of its first two entries and the signed north-pole counts for the changed source.
- `gluing.svg` is generated from checked certificates. It displays the initial face degrees, the allowed edge turns that cancel them, a fixed internal circle blocking cancellation, and the centers omitted by the repair. Small face numbers refer directly to source triangle records. An arrow on an edge follows increasing vertex-index order; its integer label is \(b_e\). Its two incidences determine which face gains and which loses that turn.
- `viewer.html` permits selection of a source, any face, any edge or dual region, and fresh barycentric or edge parameters. It evaluates the global section or punctured repair, compares both answers at an identified join, displays the derived change-of-frame matrix, and identifies obstruction supports. It also shows the separate center-chart alternative. Its phase branches are generated using exact polynomial half-plane certificates before numerical display.

The drawing's licensed inference is local and compositional: read a face's winding, follow an unprescribed join to see the signed transfer, and add those contributions until only a region boundary remains. Prescribed edges stop transfers. An unprescribed boundary edge permits discharge. The screen angles and distances do not determine a winding; the displayed path and exact certificate determine it.

## 9. Checked changed-source results and reader transcripts

The fourteen generated source/certificate pairs have these outcomes. Nonzero entries in the obstruction column are certified integer pairings, not numerical estimates.

| Native source | Triangles | Result | Obstruction or construction |
|---|---:|---|---|
| Octahedral surface, affine normal \(n=y\) | 8 | No | \(+2\) |
| Octahedral surface, affine normal \(n=y+2e_3\) | 8 | Yes | Every corrected face degree zero |
| Disk, boundary degree 0 | 4 | Yes | Fixed boundary retained |
| Disk, boundary degree 1 | 4 | No | \(+1\) |
| Annulus, outer/inner degrees \((1,1)\) | 8 | Yes | Joint extension |
| Annulus, outer/inner degrees \((1,0)\) | 8 | No | \(+1\) |
| Two holes, degrees \((2,1,1)\) | 44 | Yes | Edge turns of absolute value at most 2 |
| Two holes, degrees \((1,1,1)\) | 44 | No | \(-1\) |
| Native torus, \(m=1\) | 32 | No | \(-2\) |
| Native torus, \(m=3\) | 32 | Yes | Derived section |
| Rotated description of native torus, \(m=1\) | 32 | No | \(-2\) |
| Midpoint subdivision of annulus \((1,1)\) | 32 | Yes | Verdict unchanged; local turns change |
| Disk with fixed winding-one internal ring, outer degree 0 | 12 | No | Separate region sums \(-1,+1\) |
| Same disk with internal-ring prescription released | 12 | Yes | Same matrix and outer boundary |

The octahedral shifted matrix is an additional affine source, not a claim that \(y+2e_3\) equals \(y/\|y\|+2e_3\). The unit-sphere inputs requested in the question are handled by the exact formulas and symbolic checks of §6. For the zero-shift octahedron, radial normalization does identify its kernel field with the sphere tangent field.

### Transcript A: select an unannounced join in a successful construction

Use the two-hole source with degrees \((2,1,1)\). Its nonzero initial cochain entries are

\[
c_0=2,\quad c_3=-1,\quad c_9=-1.
\]

The reader selects edge `1,8`, parameter \(t=2/5\), incident to faces 0 and 3. The certificate assigns \(b_{1,8}=-2\). In face 0 that cancels its two turns; the opposite incidence transfers two turns to face 3, whose remaining turn continues along the displayed route to face 9. The whole source has no residual degree.

Both triangle evaluators return, to displayed precision,

\[
(0.309016994374948,\ 0.951056516295153,\ 0).
\]

The recorded maximum coordinate discrepancy is about \(5\times10^{-16}\), a numerical evaluation check. Exact equality follows from the common edge formula. The source row is \((0,0,1)\), so the returned third coordinate is zero and its unit length follows from the sine/cosine construction.

Now select face 21, with vertices `[14,22,21]`, at barycentric coordinates \((1/7,2/7,4/7)\). Its original planar point is \((2/7,20/7)\). The exact evaluator returns

\[
\left(\cos\!\left(\frac47\arctan\frac13\right),
\sin\!\left(\frac47\arctan\frac13\right),0\right),
\]

approximately \((0.983145775358690,0.182823369387944,0)\). This query was not a vertex sample used by the producer.

### Transcript B: inspect a region that cannot cancel

In `internal_ring_kept`, the reader selects faces 0–7, the annular region. Its boundary chain has coefficients

\[
\begin{array}{c|rrrrrrrr}
e&0,1&1,2&2,3&0,3&4,5&5,6&6,7&4,7\\\hline
(\partial z)_e&1&1&1&-1&-1&-1&-1&1.
\end{array}
\]

Every listed edge is prescribed. Every unprescribed edge contributes zero to this boundary chain. The region's cochain sum is \(-1\), so the two certificate equations immediately exclude a global extension. The inner faces 8–11 have sum \(+1\); the reader cannot move that turn across the prescribed internal ring to cancel the outer region's turn.

The repair omits the centers of faces 0 and 8. At the fresh point \((1/4,1/3,5/12)\) of face 0, its punctured section is approximately

\[
(-0.998203466991462,-0.0599152608792165,0),
\]

while the separate center chart gives \((-1,0,0)\). Both satisfy the original matrix equation and unit-length condition. Around their annular overlap the discrepancy has degree \(-1\). This is the identified failure of agreement. The center chart is disjoint from the prescribed subgraph, and the punctured section retains all prescribed arrows. Releasing the inner-ring prescription changes the original promise and permits global agreement.

### Transcript C: inspect changed native matrix data

For the torus at \(m=1\), the computed nonzero face degrees are \(c_{11}=c_{20}=-1\). All 32 faces form a closed dual region, giving \(-2\). Select edge `0,4`, \(t=2/5\). Its two independently chosen chart-first arrows have change-of-frame matrix approximately

\[
\begin{pmatrix}0.9822119013&-0.1877758798\\
0.1877758798&0.9822119013\end{pmatrix}.
\]

This matrix converts the coordinates of one physical arrow; its first columns also quantify the difference between the two local first-vector choices. It does not erase that difference. The punctured repair supplies a common arrow on this ordinary join, and the residual two turns remain at the selected center instead.

Changing only \(m\) to three produces a zero cochain and a global section. At the same edge parameter both triangle evaluators return \((0,1,0)\), up to displayed rounding. The fresh phase query in §7 additionally recovers an explicit arrow directly from the original matrix values.

Complete machine-readable transcripts, including original normals, transition matrices, overlap queries and repair-center comparisons, are in `generated/*.transcript.json`.

## 10. Costs and comparison with the available methods

Let \(V,E,F\) be the refined mesh sizes, \(P\) the total number of polynomial edge-path pieces that are actually checked, \(d\) their maximum scalar degree, and \(L\) their coefficient bit size. Let \(W\) denote the cost of exact polynomial root isolation and sign tests on those pieces. These are costs of deriving and reading the proof, not just drawing a precomputed verdict.

| Stage | Charged work |
|---|---|
| Native translation | Reading matrices and prescriptions; checking all edge identities, kernel equations, nonvanishing and source links. The affine-normal subclass uses a constant number of rational closest-point candidates per face. |
| General polynomial input | Rank tests, local row selection, Gram determinants, real quantifier elimination, and every refinement. No polynomial bound is claimed for this general stage. A pre-triangulation conversion is charged separately. |
| Derived one-skeleton | Rational vertex arrows and polynomial edge paths, including every detour or supplied piece. |
| Winding | Exact univariate root and sign computations, charged as \(W\); all polynomial coefficients and subdivision certificates have to be produced/read. |
| Integral decision | A dual traversal and spanning-tree flow: \(O(V+E+F)\) graph operations, plus integer additions. If \(C=\sum_f|c_f|\), routed turns satisfy \(|b_e|\le C\), so their bit size is \(O(\log(C+2))\). Sorting and library arithmetic add their actual costs. |
| Certificate size | Mesh references, rational frame guards, polynomial edge paths and coefficients, \(F\) degrees, up to \(E\) integer turns, and the negative support/boundary when present. In symbols, native/path data plus \(O((V+E+F)\log(V+E+F+C+2))\) bits, including index sizes. |
| Checking | Recompute source validity and winding; check the integer equations. A signature binds the certificate to a source but is not a substitute for those checks. |
| Fresh point | Locate its simplex, evaluate the matrix/frame, find the radial boundary point, read at most three edge-lift records, and evaluate the expression. The work depends on path pieces, root/sign computations if not preprocessed, expression size and requested precision. |
| Fresh obstruction | Inspect the selected region's faces and edge incidences, verify its boundary is prescribed, and add its degrees. This costs the size of that supporting subcomplex. |
| Figure | Explicit triangle/edge marks scale with the mesh; generating certified phase subdivisions and drawing them is additional work. |

The executable's unrestricted numerical display is not the computational model for exact validity. The producer/checker use exact rational arithmetic and real-root decisions. The exact-expression reader addresses extreme rational scales; numerical display remains subject to its chosen precision and arithmetic. Coefficient growth and difficult root isolation are not hidden by the linear graph stage.

For the affine-normal subclass, \(p\) has edge degree at most one and \(q\) at most two. A derived free raw edge arrow has degree at most three; its winding pair has degree at most five. A prescribed raw arrow of degree \(d_0\) gives a winding pair of degree at most \(d_0+2\). Thus the root-isolation calls have degree at most \(\max(5,d_0+2)\), and each edge piece participates in at most two face computations. \(W\) charges the root isolations, all interval refinements and rational sign evaluations with their actual coefficient and endpoint bit lengths. This locates the algebraic cost that the graph-operation count alone omits.

**Exact pointwise real-algebraic decision.** It can decide that each circle fibre is nonempty and can select a legal point on semialgebraic pieces. Those decisions succeed for both sphere controls and for both disk boundary tasks. Their quantifiers do not require one continuous section. The extra information here is the compatibility of selected paths around each two-dimensional face.

**Explicit frames and transition winding.** These provide the local mathematical method used here. The additional work required by the brief is deriving them from native matrices, establishing their guards, and returning original-coordinate evaluation and a checked repair. Supplying the transitions initially would omit that work.

**Relative Euler classes and obstruction cochains.** These give exactly the complete criterion in this effective class. The figure is a way to derive and inspect their incidence calculation. It does not claim a stronger theorem than the relative obstruction calculation.

**Symbolic reader.** A symbolic program using the same matrices, frame guards, polynomial paths and integral incidence data can make every decision and answer every query above. It can tie the graphical reader. The achieved result is a source-derived, checkable construction and repair on changed inputs, with no author-supplied decisive transitions; it is not a separation between visual and symbolic computational power.

### Relation to the linked project work

At commit `8138b9c`, the [root-coordinate engine's README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/tools/engines/root_coordinate_proofs/README.md) describes exact CAD cells, witnesses and source-coordinate queries. Those are useful native algebraic primitives, but its documented pointwise witness contract does not by itself enforce this global gluing condition. The [homological engine's README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/tools/engines/homological_diagrams/README.md) computes cycles and boundaries from a supplied complex; here the new native-data work also derives the bundle frames and winding cochain before the integral calculation. The [moving-choice example](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/docs/domain-problems/visual-proofs.md) uses a circle double cover and a loop-degree contradiction. The sphere controls here require a two-dimensional obstruction despite success on every loop. These comparisons concern the cited documented contracts, not an audit of every program in the repository.

## 11. Verification and completion

The full engine gate passed **15 tests**. It checks all fourteen source variations, every edge join at a fresh parameter, prescribed values, original-coordinate kernel and norm equations, boundary-preserving repairs, algebraic and repeated-root crossings, relative rather than merely total cancellation, rejection of altered certificates, and rejection of rank drops, malformed dimensions and prescribed paths with interior zeros. It also checks exact-expression recovery with normal scales \(10^{400}\) and \(10^{-400}\). The recorded run is `test_results.txt`.

The independent control script passed **28 exact symbolic/arithmetic checks**, covering the displayed sphere frames and transition, explicit overlap arrows, the local second-arrow projector on \(S^5\), quaternion identities, the torus rank and degree calculation, and the exact fresh torus arrow. Adams' theorem is an explicitly cited theorem dependency; these tests do not purport to prove it. Numerical control samples are separately labeled in `control_results.json`.

The standalone reader was checked against the Python evaluator at **117** selected points and joins, with maximum coordinate difference about \(6.22\times10^{-15}\). Its DOM model and event handlers passed **170** checks, including changed datasets, fresh rational inputs, invalid denominators, selected edges, and puncture handling. Browser rendering was not tested because a browser executable was unavailable; the static mathematical drawings were visually inspected. The build script reproduces its arithmetic and interaction checks before writing the reader.

The declared effective surface class has a complete existence decision, a construction on every positive input, an all-continuous negative certificate on every negative input, and a prescribed-data-preserving local repair. The requested dependent-choice controls are also decided. The general polynomial-matrix procedure, its narrower executable grammar, numerical display precision, and theorem dependencies are stated separately so that none of these results is mistaken for an unrestricted decision algorithm for arbitrary witness towers.
