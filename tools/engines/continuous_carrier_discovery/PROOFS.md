# Continuous carrier constructions and their obstructions

The following mathematical obligations underlie `engine.py` and the independent `checker.py`. The implementation grammar and exact interface are specified in `SCHEMA.md`. The theorems below distinguish an exact carrier of the legal states from a verified realization of every declared operation and law.

## 0. Statements that require qualification

1. **Homeomorphisms preserve topology.** Arbitrary homeomorphisms cannot identify a circle with a line, lower its intrinsic dimension, or remove a non-Hausdorff orbit quotient. The valid trivialization theorem concerns unrestricted *choice of native domain and transport of operations*, not the existence of a homeomorphism to an arbitrary fixed Euclidean domain. See Theorem 2.2.
2. **Rational identities do not establish coverage.** A constant point on a curve satisfies every defining equation. A birational chart can omit real points. Every emitted exact carrier therefore has a separate coverage argument.
3. **Real invariant images require real conditions.** Algebraic syzygies alone need not describe the image of an invariant map. For example, `x²+y²` takes precisely the nonnegative values, although its single coordinate has no polynomial relation.
4. **Intrinsic dimension is fixed by exact semantics.** For a fixed legal state space, or a fixed specified orbit quotient, exact semialgebraic carriers have the same intrinsic dimension. Stored-coordinate count, dimension of a redundant lift, and intrinsic dimension are different quantities.
5. **An omitted chart point is not an algebraic singularity.** The complete conic construction uses two charts with positive denominators. It has no singular point. The Pareto trade-off is native algebraic degree versus chart count.
6. **A finite search is not a nonexistence proof.** Failure to find a rational point within the policy bound yields `INCONCLUSIVE`. No unbounded rationality, invariant-generation, or spectrahedral-lift decision procedure is claimed.
7. **A carrier and its operations are separate obligations.** A carrier may exactly describe the legal states while an operation remains unsupported. Only a result with all operation and symmetry obligations certified and all declared laws at Tier A is a fully verified realization of the specification.

These qualifications are mathematical requirements, not implementation shortcuts.

## 1. Semantics, policies, and law tiers

### 1.1 Legal states and the chosen quotient

Let

\[
M=\{x\in\mathbb R^n:f_1(x)=\cdots=f_r(x)=0,
                         g_1(x)\ge0,\ldots,g_s(x)\ge0\},
\]

where every coefficient is rational. A specification declares polynomial or rational operations, polynomial vector fields, a symmetry action or equivalence relation, and laws. Denominators of rational operations are part of their domain obligations.

The policy chooses exactly one semantic target:

- **State semantics:** equality means equality of points of `M`.
- **Orbit semantics:** equality means membership in the same orbit of the explicitly declared action on `M`.

A symmetry does not authorize quotienting unless orbit semantics is selected. Equality of an invariant tuple is not silently substituted for orbit equivalence: separation must be proved.

An exact carrier has a finite collection of admitted native domains `D_i`, a decoding map on each domain, and an explicit equality relation between decoded states. The decoding maps must cover the chosen target. Within an injective chart, an inverse is supplied. Across overlapping charts, equality means equality of decoded states. For an orbit carrier, decoding selects a representative and encoding is constant precisely on the declared orbits.

Thus two parameters in different stereographic charts can denote the same state. They are different parameter records, identified by the stated equivalence. A convex-hull carrier stores the point of the hull, not a barycentric witness: two convex combinations with the same vector sum are the same native state.

### 1.2 An admissible grammar must be fixed before examining a candidate

A policy consists of:

1. a grammar of native domains and native operations;
2. permitted coefficient fields and formula classes;
3. permitted equality relations, charts, and lift projections;
4. finite search bounds where a search is bounded;
5. the evidence required for exact coverage, operation transport, and each law;
6. explicit complexity metrics and their partial order.

Examples of admitted primitives in this package are affine spaces, finite rational convex hulls, positive diagonal quadratic shells and balls, affine slices of the positive-semidefinite cone, a fixed quadratic graph primitive, and the anchored rotation quotient proved below. There is no primitive `legal_set_of_this_input` that accepts an arbitrary new predicate and automatically counts it as absorbed.

The *family* names select productions, not mathematical domain labels. Production applicability is determined by exact polynomial degrees, coefficient identities, matrix ranks, definiteness, and certified actions. The engine does not inspect a probe name to decide mathematics.

### 1.3 Tiers

For a declared law `ell`, the four tiers mean:

| Tier | Meaning |
|---|---|
| A | The law follows on the entire native domain from an admitted primitive contract and a checked symbolic transport certificate; no per-state check of the original predicate remains. |
| L | A policy-admitted, table-free local enforcement rule maintains the law. This is local enforcement, not “valid only on a local chart.” |
| E | The carrier leaves the law to external enforcement or verification. This is not a proof that the law is false. |
| U | The syntax or mathematical obligation is unsupported or unresolved by this checker. |

The current productions emit A, E, and U. They do not claim to implement a local-rewriting system and therefore do not emit L.

A once-only symbolic proof is not an external per-state constraint test. Conversely, copying `f(x)=0` to an otherwise unrestricted raw-coordinate record, then testing it whenever a record is used, does not make it intrinsic.

## 2. The anti-cheat theorem and the correct transport theorem

### Theorem 2.1 — Policy-relative intrinsicness

Fix a grammar and its proved primitive contracts. A carrier absorbs a law at Tier A precisely when the certificate establishes that every native state and every admitted execution of its native operations satisfy the transported law. If a carrier is merely `R^n` with identity decoding and a nontrivial legality predicate checked externally, it does not absorb that predicate.

**Proof.** The positive statement is the definition of a primitive contract together with closure under the grammar's verified constructions. For an equation, a rational parametrization supplies a coefficientwise identity; a native shell supplies its defining quadratic identity; a convex-hull primitive supplies its closure under convex combination. These are universal statements over the full native domain. Composition preserves universality when all intermediate maps are defined.

For the negative statement, “nontrivial” means some `x in R^n` fails the predicate. Identity decoding sends that native state to the same illegal point. Thus full-domain legality is false. Restricting the states by a newly supplied arbitrary predicate changes the native domain; that operation is unavailable in the fixed grammar. Merely recording that predicate does not prove the required universal statement. ∎

This theorem does **not** reject every identity map. If the legal set already is an admitted simplex or diagonal ball, identity decoding can be a valid use of that primitive. The criterion is the native contract and its proof, not whether the formula for the map happens to be the identity.

### Theorem 2.2 — Unrestricted transport makes absorption vacuous

Suppose arbitrary legal domains can be installed as native primitives and operations can be transported along arbitrary bijections, or along arbitrary homeomorphisms when continuity is required. Then every true law of every specification is intrinsic in this unrestricted sense.

**Proof.** Choose the native domain to be `M` itself and decoding to be the identity. The already declared operations and true laws are native. More generally, for a homeomorphism `h:D -> M`, define each transported operation by

\[
F_D=h^{-1}\circ F_M\circ h
\]

for unary operations, and use one copy of `h` on each argument for higher arities. Transport predicates by composition with `h`. Substitution into an equation between operations cancels each adjacent `h h^{-1}`. A law is therefore true on `D` exactly when it was true on `M`. Continuity is preserved by composition. This construction supplies no restriction on what the native medium may encode. ∎

The same argument applies to a chosen quotient if its topology and operations permit the asserted transport. It does not manufacture a Hausdorff quotient where none exists.

### Proposition 2.3 — Why “arbitrary homeomorphisms erase the obstruction” is false

The circle is not homeomorphic to the real line. More strongly, there is no continuous injection of the circle into the real line.

**Proof.** A continuous injection from a compact space into a Hausdorff space is a homeomorphism onto its image: images of closed sets are compact and hence closed. The image of the connected circle in `R` would be a compact connected set, hence a nondegenerate closed interval. Removing an interior point disconnects that interval. Removing any one point of the circle leaves a connected set, as witnessed by a stereographic chart. Homeomorphisms preserve connectedness after removal of corresponding points. This is a contradiction. ∎

Consequently, a single chart whose native domain is `R` and whose decoding and inverse are continuous cannot cover the whole circle: its inverse would be the prohibited continuous injection. The admitted rational charts require such an inverse, with all its denominators nonzero on the stated image. A native circle primitive is a different grammar choice. It cannot be smuggled into a “free Euclidean chart” policy by renaming it.

## 3. What an exact certificate must establish

### 3.1 Substitution and denominators

Write a rational map as `phi_j=N_j/D_j`, with rational-coefficient polynomials. For an equation `f=0`, substitution and multiplication by a common denominator yield a polynomial numerator `R`. The equality holds wherever the denominators are nonzero if and only if `R` is the zero polynomial, provided the native parameter domain is Zariski dense in its asserted affine domain. With a native algebraic relation, one instead proves an explicit identity modulo that relation.

A coefficient-by-coefficient zero check is exact. Evaluation at finitely many test points is not a replacement.

A certificate must separately prove every denominator nonzero on its claimed domain. In the conic atlas below, the denominator is `1+a*t²` with `a>0`, so it is positive on all of `R`. An inverse-chart denominator may vanish at a point assigned to another chart; the coverage argument names that point.

### 3.2 Inverses and full coverage

For an injective chart, the two identities

\[
\psi_i(\phi_i(u))=u,
\qquad
\phi_i(\psi_i(x))=x
\]

are checked on their stated domains. The first proves injectivity. The second proves coverage of the stated target region. A further finite-cover argument must show that those target regions exhaust the legal set.

For orbit semantics, the necessary statements are instead

\[
\pi(gx)=\pi(x),\qquad
\pi(x)=\pi(y)\Longleftrightarrow x\sim_G y,
\]

plus an exact description of `pi(M)`. An algebraic relation between invariant coordinates proves neither separation nor real-image coverage by itself.

### 3.3 Operations and flows

For a declared polynomial map `F`, preservation of an equation can be proved by an identity

\[
f_i(F(x))=\sum_j a_{ij}(x)f_j(x).
\]

Inequalities need a separate sign argument; a sufficient certificate is preservation of each inequality polynomial, modulo the equations. This is sufficient, not necessary.

For a polynomial vector field `V`, the Lie derivative is

\[
D_VH=\sum_j\frac{\partial H}{\partial x_j}V_j.
\]

If this vanishes identically on the legal domain and `x(t)` is a differentiable solution remaining in that domain, the chain rule gives

\[
\frac{d}{dt}H(x(t))=0.
\]

Thus `H` is constant on each interval of existence. This statement does not certify global existence. For example, `x'=x²` has the solution `x(t)=x(0)/(1-t*x(0))`, which need not exist for every real time.

Tangency to equations is an additional closure obligation. An identity `D_V f=A(x) f` for the vector of defining equations ensures a solution starting with `f=0` stays there on its interval of existence, by uniqueness for the resulting linear homogeneous equation. Preservation of each inequality polynomial ensures its sign is constant and is a sufficient boundary certificate. These conditions are deliberately conservative; a failure of this particular proof does not show that the flow leaves the set.

A declared symmetry must first preserve the legal set. For a linear-flow generator `J`, a sufficient certificate is `D_J f` in the defining equation ideal for every equation and `D_J g=0` modulo that ideal for every inequality. The equations remain zero by the homogeneous-system argument above, and each inequality value stays constant. The linear flow exists for every real time, so these identities prove preservation for the whole group. Positive scaling is the linear flow with `J=I`, since every positive scale is `exp(t)` for a real `t`. An unsupported or uncertified symmetry blocks a fully verified result, even when the state carrier itself is exact.

On the full space `R^n`, polynomial invariance under a linear-flow symmetry generated by `J` is equivalent to the identity

\[
D_Jp=\nabla p(x)\cdot Jx=0.
\]

Indeed, differentiate `p(exp(tJ)x)` and use `D_Jp=0`; conversely, differentiate invariance at `t=0`. This proves invariance under the specified connected one-parameter group. It does not prove invariance under an additional disconnected symmetry such as a reflection. On a legal set already proved invariant under the symmetry, an identity modulo its defining equations suffices; the proof evaluates that identity only along the group orbit in the legal set.

For quotient operations, one must also prove descent. A sufficient condition for a polynomial map is equivariance, and for a vector field the corresponding infinitesimal equivariance identity. It is enough for these identities to hold modulo the defining equations once the group action is certified to preserve the legal set. For example, if `DF(x) Jx-JF(x)=0` there, differentiating `exp(-tJ) F(exp(tJ)x)` gives zero, proving equivariance on the entire legal orbit. Ambient polynomial equivariance is not required when the two maps agree on every legal state. Alternatively one may prove directly

\[
\pi(F(x))=\overline F(\pi(x))
\]

or the derivative version for vector fields. A purported conservation observable must be constant on the orbits before it denotes a scalar observable of the quotient.

### 3.4 Transport stays within the admitted formula grammar

For a state carrier with rational chart maps `phi_i` and inverses `psi_j`, the native version of a certified polynomial operation is the explicit finite collection

\[
F_{ji}(u)=\psi_j(F(\phi_i(u))).
\]

Its domain is the set of parameters for which the chosen inverse chart is defined. Closure of `F` and coverage by the target charts ensure these finitely many domains cover every legal input parameter. Agreement on overlaps follows from injectivity of the target charts and equality of decoded states. A deterministic implementation can choose the first inverse chart with nonzero denominator. This is a finite rational construction with verified domain conditions, rather than an unspecified homeomorphism.

For a vector field the corresponding formula is

\[
V_i(u)=D\psi_i\big|_{\phi_i(u)}\,V(\phi_i(u)).
\]

It describes each solution while it remains in that chart. Transition to another verified chart represents the same state. For a quotient with section `sigma`, the induced polynomial map is `pi F sigma`; the descent identity in Section 3.3 ensures it has the intended semantics independently of the chosen representative. These constructions supply native operations from the supplied exact formulas. They do not certify global existence of an ODE solution or admit arbitrary transported predicates as new primitives.

### 3.5 Exact ideal reduction and variable-permutation invariance

For affine equations, checking identities by sequential division by an arbitrary input list is insufficient: a nonzero remainder can depend on the order of generators. The admitted affine production first computes an exact reduced row-echelon basis. Each pivot equation expresses one pivot variable as an affine expression in free variables. Substituting all these expressions yields a unique polynomial in the free variables.

This remainder is zero if and only if the polynomial belongs to the affine equation ideal. Indeed, subtracting the substituted polynomial is a sum of multiples of the pivot equations, by successive substitution. Conversely any multiple of a pivot equation becomes zero. If the remaining free-variable polynomial vanished on the entire affine solution set, it would vanish on all of `R^k`, hence be the zero polynomial. Thus the zero verdict is invariant under variable permutations and under choosing a different input generating list for the same affine ideal.

For a single nonlinear equation, division by that one polynomial is a complete ideal-membership test for its principal ideal: the leading monomial of a nonzero product is the product of leading monomials, so a polynomial multiple cannot leave a nonzero reduced remainder. This is ideal membership, not a general test for vanishing on a real zero set. A nonzero remainder is therefore not a proof of failure of a semantic law; the law can remain E. The checker recomputes these reductions rather than trusting a claimed zero residual.

## 4. Constructive families

### 4.1 Affine spaces: exact solution and minimum dimension

Let the equations be `A*x=b`, with rational coefficients and no inequalities. Exact row reduction either proves inconsistency or produces a rational solution `c` and a rational matrix `B` whose columns form a basis of `ker A`. Let `k=n-rank A`. Choose a rational left inverse `L` with `L B=I_k`.

Then

\[
\phi(z)=c+Bz,\qquad \psi(x)=L(x-c)
\]

are mutually inverse between `R^k` and the complete affine solution set. Every defining equation vanishes under substitution. The dimension is exactly `k`.

No affine parametrization from fewer than `k` free coordinates is surjective: its image has affine dimension at most the number of source coordinates. More generally, an exact semialgebraic chart cannot reduce the intrinsic dimension. Thus this construction attains the minimum dimension in the affine family. Ambient reduction is strict exactly when `rank A>0` and the system is consistent.

### 4.2 Polynomial graph extraction without a domain label

Suppose a polynomial `p` admits a rational vector `v` with

\[
D_vp=1.
\]

Let `ell` be the linear homogeneous part of `p`. Then `ell(v)=1`. Choose a rational matrix `B` spanning `ker ell`, so `T=[B,v]` is invertible. Its last inverse row is `ell`. Write `P` for its first `n-1` inverse rows and define `g(z)=p(Bz)`.

The identity `D_vp=1` implies

\[
p(Bz+t v)=g(z)+t
\]

by comparing coefficients in `t`. Therefore

\[
\phi(z)=Bz-vg(z),\qquad \psi(x)=Px
\]

are inverse polynomial maps between `R^(n-1)` and `p=0`.

**Proof of coverage.** Every `x` has the unique expression `B(Px)+v*ell(x)`. If `p(x)=0`, the displayed identity gives `ell(x)=-g(Px)`, hence `x=phi(Px)`. Conversely `p(phi(z))=0`, and `P phi(z)=z`. ∎

This is a complete decision and synthesis procedure for this graph production: solving `D_vp=1` is a rational linear system in the coordinates of `v`. It is not a complete test for all rational hypersurfaces. The native algebraic degree is one. Decoder degree is computed from the actual coordinate formulas; for a positive-dimensional graph it is the degree of `p`, while a zero-dimensional graph has a constant decoder of degree zero. These are distinct metrics.

### 4.3 Rationality, conics, and complete rational atlases

A birational parametrization of an irreducible `d`-dimensional variety over a field `K` exists exactly when its function field is isomorphic to `K(t_1,...,t_d)`. This equivalence follows directly by pulling rational coordinates and rational inverses through the maps: the two composites being identities means the induced field maps are inverse. A merely dominant rational map is an assertion of unirationality, not necessarily birationality. Full real coverage is stronger than a function-field statement.

For a quadratic polynomial `q`, choose a rational point `p` with `q(p)=0`. A line `p+t*v` gives

\[
q(p+t v)=t\nabla q(p)\cdot v+t^2 v^TQv,
\]

where `Q` is the quadratic matrix. Whenever `v^TQv` is nonzero, its second intersection is

\[
p-\frac{\nabla q(p)\cdot v}{v^TQv}\,v.
\]

This is the line-pencil construction. Its exceptional directions must be handled before it can be called a full carrier. The following positive-definite conic construction handles the entire real locus with two free charts.

#### Theorem 4.1 — Complete exact atlas for a pointed positive-definite conic

Let

\[
M=\{x:(x-c)^TH(x-c)=R\},
\]

where `H` is a positive-definite rational `2 by 2` matrix, `R>0`, and `c` is rational. Suppose rational vectors `v,w` and `a>0` satisfy

\[
v^THv=R,\qquad v^THw=0,\qquad w^THw=aR.
\]

For `s` equal to `+1` or `-1`, define

\[
\phi_s(t)=c+s\frac{(1-at^2)v+2t w}{1+at^2},\qquad t\in\mathbb R.
\]

Each map is injective and has image `M` minus the single point `c-sv`. Together the two maps cover `M`. Their native domains are two copies of `R`, identified on overlaps by equality of decoded states.

**Proof.** The denominator is positive. Orthogonality and the two norm identities give

\[
\big((1-at^2)v+2tw\big)^T H
\big((1-at^2)v+2tw\big)
=R\big((1-at^2)^2+4at^2\big)
=R(1+at^2)^2.
\]

Thus every parameter gives a legal point. For `y=x-c`, define

\[
\psi_s(x)=
\frac{s\,w^THy}{a(R+s\,v^THy)}.
\]

The denominator vanishes on the conic exactly at `y=-sv`. To see this, write uniquely `y=alpha*v+beta*w`. The conic equation is `alpha²+a*beta²=1`, and the denominator vanishes exactly when `alpha=-s`, which forces `beta=0`.

Substitution gives `psi_s(phi_s(t))=t`. Conversely, for `alpha²+a*beta²=1` and `alpha != -s`, the parameter is `t=s*beta/(1+s*alpha)`; elementary substitution recovers `alpha` and `beta`. Therefore `phi_s(psi_s(x))=x`. The two omitted points are different, so coverage is complete. ∎

For the unit circle this reduces to

\[
\phi_+(t)=\left(\frac{1-t^2}{1+t^2},\frac{2t}{1+t^2}\right),
\qquad \phi_-(t)=-\phi_+(t).
\]

Both native Zariski closures are affine lines and have degree one. The reported ambient dimension is the maximum number of coordinates in one native patch, namely one; it is not a claim of a global embedding of the circle into `R`. Both denominators are positive, so neither chart has a real pole. The target is smooth. Its omitted points are covered by the other chart, not counted as singularities.

A single free real chart with the required continuous inverse cannot cover the circle by Proposition 2.3; hence two is the minimum chart count for this free-line chart policy. The same argument applies to every real ellipse by an affine homeomorphism.

A rational point is essential to a rational-coefficient conic parametrization. If one exists, the construction gives a rational parametrization. Conversely a rational parametrization with coefficients in `Q` has a rational value at any rational parameter avoiding its finitely many poles, hence supplies a rational point.

#### Arithmetic caveat

The real conic `x²+y²=3` has no rational point. If `x=a/c`, `y=b/c` with coprime integers, then

\[
a^2+b^2=3c^2.
\]

Squares modulo `3` are `0` and `1`, so both `a` and `b` are divisible by `3`; the equation then forces `c` divisible by `3`, a contradiction. It does have real points and a parametrization over `R` using `sqrt(3)`. Real rationality and rational-coefficient synthesis are therefore different questions.

The implementation performs a bounded rational-point search and never promotes search failure to this arithmetic obstruction. This example is a proof of the distinction, not an unimplemented certificate falsely reported by the program.

### 4.4 Invariant coordinates, syzygies, and an exact symmetry quotient

#### The full simultaneous rotation action

Let `SO(2)` act simultaneously on `u=(u1,u2)` and `v=(v1,v2)`. Define

\[
a=\|u\|^2,\qquad b=\|v\|^2,\qquad
c=u\cdot v,\qquad d=\det(u,v).
\]

Direct expansion gives the syzygy

\[
ab=c^2+d^2. \tag{4.1}
\]

The exact real invariant image is

\[
K=\{(a,b,c,d):a\ge0,\ b\ge0,\ ab=c^2+d^2\}. \tag{4.2}
\]

**Proof of image equality.** Every input gives the inequalities and the identity. If `a>0`, a tuple satisfying (4.2) is obtained from

\[
u=(\sqrt a,0),\qquad v=(c/\sqrt a,d/\sqrt a).
\]

If `a=0`, the relation forces `c=d=0`, and `u=0`, `v=(sqrt b,0)` realizes the tuple. ∎

**Proof of separation.** If `a>0`, a unique rotation sends `u` to `(sqrt a,0)` and sends `v` to the displayed pair. Hence equal invariant tuples are in the same orbit. If `a=0`, the orbit is determined by the length of `v`. ∎

The induced bijection from the topological orbit quotient to `K` is a homeomorphism. Indeed, `a+b=||u||²+||v||²` makes the invariant map proper. Explicitly, if invariant tuples of points in a closed subset converge, the corresponding input points are bounded and have a convergent subsequence; its limit is in the closed subset and maps to the limiting tuple. Thus the invariant map is closed and is a quotient map.

The invariant ring is

\[
\mathbb R[u_1,u_2,v_1,v_2]^{SO(2)}
\cong\mathbb R[a,b,c,d]/(ab-c^2-d^2). \tag{4.3}
\]

Here is a direct generation argument. Over `C`, put `z1=u1+i*u2`, `z2=v1+i*v2` and use their conjugate-coordinate symbols as two more independent linear coordinates. Rotation gives weights `+1,+1,-1,-1`. Invariance of a polynomial forces every surviving monomial to have equal total positive and negative weight: a finite Laurent polynomial in the rotation parameter that vanishes on the infinite unit circle is identically zero. Every such monomial is a product of the four pairings `z_i*bar(z_j)`. Their real and imaginary parts are generated by `a,b,c,d`.

There is only the relation (4.1). Localizing at `a`, it solves `b=(c²+d²)/a`, while `a,c,d` vary on the open set `a>0`. Any further relation would therefore give a polynomial vanishing on an open set in three independent real variables and would be zero. Clearing powers of `a` introduces no new relation: `ab-c²-d²` is primitive and irreducible as a polynomial linear in `b`, and it is relatively prime to `a`. This proves (4.3).

Equivalently, `a,b,c` are primary invariants and `1,d` give a free module basis over `R[a,b,c]`, with multiplication governed by `d²=ab-c²`. Independence follows by evaluating the two signs of `d` on the open region `ab>c²`.

This is an exact primary/secondary invariant construction. It also shows why a syzygy quotient and its real inequalities must both be reported.

#### The anchored action used by the executable probe

Impose `||u||²=1`. The exact quotient now has free coordinates `(c,d)`, because

\[
b=c^2+d^2.
\]

Encoding and a representative-selecting decoding are

\[
\pi(u,v)=(u\cdot v,\det(u,v)),\qquad
\sigma(c,d)=((1,0),(c,d)).
\]

The matrix

\[
R_u=\begin{pmatrix}u_1&u_2\\-u_2&u_1\end{pmatrix}
\]

is a rotation whenever `||u||²=1`. It sends `u` to `(1,0)` and `v` to `(c,d)`. Thus every orbit meets the section exactly once, and equal `(c,d)` values mean exactly the same orbit. Both the section and encoding are polynomial, and `pi sigma=id`. These formulas prove the quotient is homeomorphic to `R²`.

Two admissible carriers follow:

- a free carrier with two stored coordinates `(c,d)`;
- a syzygy carrier with three stored coordinates `(c,d,b)` and native relation `b=c²+d²`.

Both have intrinsic dimension two. The second has a genuinely derived syzygy; the first eliminates it. Both strictly reduce stored-coordinate count from the original four. The native algebraic degrees are respectively one and two. Every invariant polynomial on the anchored locus is a polynomial in `c,d`: rotate to the section and evaluate that polynomial at `(1,0,c,d)`.

#### Rational changes of basis

Let `x=T z` with rational invertible `T`. If a certificate verifies

\[
T^{-1}JT=\operatorname{diag}(J_2,J_2),\quad
J_2=\begin{pmatrix}0&-1\\1&0\end{pmatrix},
\qquad
T^THT=\operatorname{diag}(1,1,0,0),
\]

then all the preceding formulas apply to `z=T^{-1}x`. This proves the construction depends on the polynomial action and anchor, not variable names or a supplied geometric label.

A useful synthesis route is to find a rational vector `p` with `p^THp=1`, choose `w` in `ker H`, and try `T=[p,Jp,w,Jw]`. The checker verifies the displayed identities and invertibility instead of trusting this route. Failure of a bounded search for `p` is inconclusive.

### 4.5 Affine hulls and finite rational convex hulls

After solving linear equations as in Section 4.1, a linear-inequality specification becomes

\[
P=\{z\in\mathbb R^k:b_i+a_i\cdot z\ge0\quad(1\le i\le m)\}.
\]

A rational boundedness certificate consists, for each coordinate `j` and sign `s in {+1,-1}`, of nonnegative rational weights satisfying

\[
\sum_i w_i a_i=s e_j.
\]

Adding the inequalities with these weights gives a finite lower bound on `s*z_j`; both signs bound that coordinate. Thus the certificate proves boundedness using only rational matrix arithmetic.

Conversely, for a nonempty bounded polyhedron the row vectors `a_i` positively span `R^k`. Otherwise a separating vector `v != 0` has `a_i dot v>=0` for every `i`, and `z+t v` remains feasible for every `t>=0`, contradicting boundedness. Hence the weights exist. They can be chosen rational: choose a nonnegative solution with linearly independent positive-support columns and solve its rational linear system. A dependence among positive-support columns permits a coefficient adjustment until one coefficient vanishes, so such a solution is obtained after finitely many support reductions.

At a vertex, active inequality normals span `R^k`. If they did not, a nonzero vector orthogonal to all active normals would permit sufficiently small displacements in both directions while preserving all inactive strict inequalities, contradicting extremality. Therefore every vertex is among the feasible solutions obtained from `k` linearly independent active inequalities. Enumeration of those subsets is finite and exact.

A nonempty bounded polyhedron is the convex hull of these vertices. To see this without assuming a vertex list, start at any point in a positive-dimensional face. Choose a line in the affine span of that face. Boundedness gives two endpoints in proper faces, and the original point is a convex combination of the endpoints. Repeat in the proper faces. The face dimension decreases at each step, terminating at vertices. This proves coverage.

The executable production additionally checks that the resulting vertices affinely span the `k` reduced coordinates. A lower-dimensional set caused only by inequalities is not silently assigned dimension `k`; it is outside this production unless the affine reduction already removed those equalities. The case `k=0` is a single feasible point and is checked separately.

The native state is `z in conv(V)`, with `k` stored coordinates. A barycentric expression

\[
z=\sum_i\lambda_i v_i,\qquad \lambda_i\ge0,
\quad\sum_i\lambda_i=1
\]

is a construction witness, not a distinct state record. If barycentric weights were stored instead, equality would have to quotient them by equality of the vector sum. Confusing these two choices would give the wrong dimension and injectivity claim.

Mixture closure is intrinsic:

\[
\theta\sum_i\lambda_i v_i+(1-\theta)\sum_i\mu_i v_i
=\sum_i\big(\theta\lambda_i+(1-\theta)\mu_i\big)v_i
\]

for `0<=theta<=1`; the new weights are nonnegative and sum to one. The minimum possible affine coordinate count is the affine dimension `k`, attained by this construction. A simplex has a unique barycentric witness; an arbitrary polytope need not.

This proves exact synthesis and minimum affine dimension for the stated bounded full-relative-dimensional polyhedral class. It does not claim that minimum extension complexity, minimum number of facets, or minimum semidefinite matrix size is solved.

### 4.6 Exact spectrahedral descriptions of quadratic bodies

Suppose an affine rational coordinate change puts the body into

\[
B=\{z:\sum_i d_i z_i^2\le R\},\qquad d_i>0,\ R>0.
\]

Define the rational affine matrix pencil

\[
M(z)=
\begin{pmatrix}
R&d_1z_1&\cdots&d_nz_n\\
d_1z_1&d_1&&0\\
\vdots&&\ddots&\\
d_nz_n&0&&d_n
\end{pmatrix}.
\]

For a scalar `a` and vector `b`, exact completion of squares gives

\[
(a,b)^TM(z)(a,b)
=\sum_i d_i(b_i+a z_i)^2
+a^2\left(R-\sum_i d_i z_i^2\right).
\]

Therefore `M(z)` is positive semidefinite if and only if `z in B`: the forward implication uses `b_i=-a*z_i`, and the reverse implication is the displayed sum of nonnegative terms. This proves an exact spectrahedron with rational coefficients, without numerical eigenvalues or square roots.

Positive-semidefinite matrices are closed under convex combination, because evaluation on any vector turns such a combination into a convex combination of nonnegative numbers. Since `M` is affine, this proves mixture closure intrinsically.

The native stored variables remain the `n` entries of `z`; the matrix entries are exact derived formulas. The body's intrinsic dimension is `n` because `R>0` gives nonempty interior. Its Zariski closure is `R^n`, so its native algebraic degree is one even though its boundary is quadratic.

For the two-dimensional unit disk there is also the smaller exact pencil

\[
\begin{pmatrix}1+x&y\\y&1-x\end{pmatrix}\succeq0.
\]

The determinant is `1-x²-y²`; on the disk both diagonal entries are nonnegative, and conversely positive semidefiniteness implies the determinant inequality. Size one, even with a finite affine polyhedral lift, cannot describe the disk by Theorem 5.2. Thus this example has minimum positive-semidefinite matrix size two within that stated convention. The implementation's general diagonal-body pencil is a certified construction, not a claim of minimum matrix size for all bodies.

### 4.7 Canonical quadratics and conservation foliations

Let

\[
H(x)=x^TQx+b^Tx+c,
\]

with symmetric rational `Q`. Rational congruence diagonalization is constructive. If a diagonal entry is nonzero, use it as a pivot and complete a square. If every diagonal entry is zero but an off-diagonal entry `Q_ij` is nonzero, replacing a basis vector by `e_i+e_j` gives the nonzero diagonal value `2Q_ij`; pivot there. Repeat in the remaining orthogonal subspace. The process terminates with

\[
T^TQT=D
\]

diagonal and `T` rational invertible. This preserves rank, and the signs of nonzero diagonal entries give the real signature. No square root is needed. Normalizing arbitrary positive rational entries to `1` would require square roots and is not asserted over `Q`.

If `Q` is nonsingular, the rational center is `c0=-Q^{-1}b/2`, and

\[
H(c0+Tz)=h_0+\sum_i d_i z_i^2.
\]

For a verified invariant `D_VH=0`, introduce a native energy coordinate

\[
e=h_0+\sum_i d_i z_i^2.
\]

The state `(z,e)` belongs to a fixed quadratic-graph primitive. The native vector field has stationary energy coordinate. The graph equation holds automatically, and its preservation follows from the already checked Lie-derivative identity. Decoding drops `e` and applies `c0+Tz`; encoding appends the exact value of `H`. These maps are inverse on the graph.

This is a conservation-foliation carrier: each energy value selects a coordinate slice. It adds one stored coordinate and does **not** reduce intrinsic dimension, which remains `n`. The native graph is smooth because the derivative of its defining polynomial with respect to `e` is `1`; its algebraic degree is two.

For a fixed energy with all `d_i>0`, a positive radius gives an `(n-1)`-dimensional shell; a zero radius gives one point; a negative radius gives the empty set. The emitted shell production uses the positive-radius case and `n>=2`. A positive-radius ball has dimension `n`. These formulas prove the reported dimensions, rather than inferring dimension from the mere number of equations.

For the special linear vector field `V(x)=Ax` and centered quadratic `H=x^TQx`,

\[
D_VH=x^T(A^TQ+QA)x.
\]

Since the matrix is symmetric, this polynomial is identically zero exactly when `A^TQ+QA=0`. The condition is an exact matrix identity and is preserved by congruence and the corresponding change of basis of `A`.

A general invariant polynomial also defines level sets, but those sets need not form a global product. For example, `x²+y²` has a point as its zero fiber and circles as its positive fibers. A local regular-value theorem cannot justify a global free coordinate system across that singular fiber. The finite grammar does not assert such a theorem.

## 5. Exact obstructions

### Theorem 5.1 — Squarefree cubic obstruction

Let `f in R[x]` be a cubic with nonzero leading coefficient and `gcd(f,f')=1`. If rational functions `r(t),s(t) in R(t)` satisfy

\[
s(t)^2=f(r(t)),
\]

then both are constant. Consequently, the real curve `y²=f(x)` has no nonconstant rational parametrization, and no finite atlas of free rational charts covers it.

**Self-contained proof.** Work over `C`; a contradiction there implies the real statement. Assume `r` is nonconstant. Consider the rational differential

\[
\omega=\frac{dr}{s}
\]

on the projective parameter line. We inspect its order at every point, including infinity, using a local coordinate `u`.

- If `r` is finite and `f(r)` is nonzero, then `s` is nonzero and `dr/s` has no pole.
- If `r` takes a root `a` of `f`, write `ord(r-a)=m>0`. Squarefreeness makes `ord(f(r))=m`, hence `m=2k` and `ord(s)=k`. Characteristic zero gives `ord(dr)=m-1`, so `ord(omega)=k-1>=0`.
- If `r` has a pole of order `m>0`, the cubic leading term gives `ord(f(r))=-3m`. Thus `m=2k`, `ord(s)=-3k`, and `ord(dr)=-2k-1`. Again `ord(omega)=k-1>=0`.

Hence `omega` has no pole anywhere on the projective line. But a rational differential `h(t)dt` without a finite pole has polynomial `h`. If `h` is nonzero of degree `d`, the coordinate `u=1/t` gives `h(1/u)*(-u^{-2}du)`, with a pole of order `d+2` at infinity. Therefore `omega=0`, so `dr=0`, contradicting nonconstancy in characteristic zero. If `r` is constant, the equation makes `s` constant as well. ∎

The same obstruction excludes a nonconstant rational map from any affine space with a Zariski-dense parameter domain: a nonconstant multivariate rational map restricts to a nonconstant rational map on a suitable affine line. To justify this last assertion, choose a coordinate on which a nonconstant coordinate function depends, and specialize the other coordinates outside the zero sets of the finitely many nonzero denominator and derivative coefficients. A nonzero real polynomial cannot vanish on all of `R^m`, so such a specialization exists.

The real cubic has infinitely many real points because `f` is positive on one real half-line. Finitely many constant charts therefore cannot cover it.

#### Genus and the explicit certificate

The projective closure

\[
Y^2Z=f_3X^3+f_2X^2Z+f_1XZ^2+f_0Z^3
\]

is smooth. On the affine chart, a singular point would require `y=0`, `f(x)=0`, and `f'(x)=0`, impossible by squarefreeness. The only point at infinity is `[0:1:0]`, where the partial derivative with respect to `Z` is nonzero.

Projection to the `x` projective line is a two-sheeted map branched at the three simple roots and at infinity, with ramification index two at each. At a root, the equation gives `x-a` a nonzero quadratic leading term in the local coordinate `y`. At infinity, in coordinates `u=X/Y`, `v=Z/Y`, the equation gives `v=f3*u³` plus terms of higher order, so `x=u/v` has a pole of order two. These local expansions give the asserted ramification indices. Its genus is one. An elementary Euler-characteristic count proves this: triangulate the sphere with the four branch values among the vertices and lift the triangulation. Edges and faces have twice as many lifts; each branch vertex has one lift instead of two. Therefore

\[
\chi=2\cdot2-4=0,
\]

and a connected compact orientable surface with Euler characteristic zero has genus one. Connectedness follows because a squarefree cubic is not a square in `C(x)`, so `Y²-f(X)` is irreducible.

For `f=x³-x`, an exact squarefreeness certificate is

\[
\left(-\frac92x\right)(x^3-x)
+\left(\frac32x^2-1\right)(3x^2-1)=1.
\]

The checker verifies this polynomial identity coefficient by coefficient. It does not estimate a numerical discriminant or infer genus from a drawing.

The general positive-genus obstruction follows by the same differential principle: a nonconstant map from the projective line to a smooth projective curve extends everywhere, and pulls a nonzero regular differential back to a nonzero regular differential. Local coordinates show regularity of the pullback; in characteristic zero its derivative cannot vanish identically. The projective line has no such differential, as proved above. Genus at least one means there is a nonzero regular differential. For the standard algebraic formulation, see the Stacks Project's [Riemann–Hurwitz theorem](https://stacks.math.columbia.edu/tag/0C1B) and [genus-zero characterization](https://stacks.math.columbia.edu/tag/0C6L). The explicit cubic obstruction used by the executable checker needs only the preceding elementary order calculation.

### Theorem 5.2 — Curved sets are not exact affine polyhedral images

Let `H` be positive definite and `R>0` in dimension at least two.

1. The shell `x^THx=R` is not the convex hull of finitely many points.
2. The body `x^THx<=R` is not the convex hull of finitely many points.
3. The body is not the affine image of a polyhedron given by finitely many linear equations and inequalities, in any finite dimension.

**Proof of 1.** For two distinct shell points `x,y` and `0<theta<1`,

\[
(\theta x+(1-\theta)y)^TH(\theta x+(1-\theta)y)
=R-\theta(1-\theta)(x-y)^TH(x-y)<R.
\]

Thus no convex subset of the shell has two distinct points, whereas the shell does. ∎

**Proof of 2.** The same strict identity makes every shell point an extreme point of the body. There are infinitely many shell points in dimension at least two. Every extreme point of the convex hull of a finite vertex list must be one of the listed points: a convex combination involving two distinct listed points is not extreme. Hence no finite list suffices. ∎

**Proof of 3.** Projection of a finite polyhedron is a finite polyhedron. This follows by eliminating variables one at a time: for the eliminated variable, combine each lower bound with each upper bound, retain bounds not involving it, and handle equalities by substitution. There are finitely many resulting linear inequalities. Coefficients remain rational if the original coefficients were rational.

An affine image is a projection after adding affine equations. If it equalled the body, intersect with a two-dimensional affine plane through the center. The resulting ellipse disk would have a finite half-plane description. Its boundary would then lie in finitely many lines, because a point where every inequality is strict is interior. Each line meets the nondegenerate ellipse in at most two points, contradicting the infinite boundary. ∎

The certificate consists of exact positive-definiteness, positive radius, and dimension at least two; rational diagonal congruence proves these facts. This obstruction holds even with arbitrary real vertices and coefficients, so in particular it rules out rational polyhedral carriers. It does not rule out nonlinear images of polytopes or spectrahedra. Section 4.6 gives an exact spectrahedral construction for the body.

### Theorem 5.3 — Polynomial invariant collapse for positive scaling

Let the positive real scalars act on `R^n`, `n>=1`, by `x -> s*x`, `s>0`. Every invariant polynomial is constant. Nevertheless zero and a nonzero vector are in different orbits. Therefore no tuple of polynomial invariants, of any degree or length, separates the orbits.

**Proof.** Decompose `p` into homogeneous parts `p=sum_d p_d`. Invariance says

\[
\sum_d s^d p_d(x)=\sum_d p_d(x)
\]

for all positive `s`. Equality of polynomials in `s` forces `p_d(x)=0` for every `d>0` and every `x`. Hence only the constant part remains. A positive multiple of a nonzero vector is never zero. ∎

There is also a topological obstruction: every nonzero orbit has zero in its closure. A continuous invariant scalar function must therefore take its value at zero on every orbit. The same holds for continuous maps into Hausdorff spaces, by uniqueness of limits. Consequently the topological orbit quotient cannot be homeomorphic to a subset of a Euclidean space with a separating continuous encoding. This is an obstruction that arbitrary homeomorphisms cannot remove.

### Proposition 5.4 — A syzygy obstructs a free polynomial invariant algebra

For the full simultaneous rotation action of Section 4.4, the invariant ring is not a polynomial ring in three variables.

**Proof.** Let `m=(a,b,c,d)` be the maximal ideal at the origin of

\[
A=\mathbb R[a,b,c,d]/(ab-c^2-d^2).
\]

The relation has no linear term, so `m/m²` has dimension four. The algebraic dimension is three: on `a!=0`, the variables `a,c,d` are free and determine `b`. A polynomial algebra in three variables has a three-dimensional cotangent space at every real point; an algebra isomorphism preserves maximal ideals and `m/m²`. Thus no such isomorphism exists. ∎

The restriction to a **polynomial invariant algebra** matters. The three invariant polynomials

\[
(a-b,2c,2d)
\]

actually separate the real orbits and have image `R³`. For a proposed triple `(z1,z2,z3)`, put `r=sqrt(z1²+z2²+z3²)`, `a=(r+z1)/2`, `b=(r-z1)/2`, `c=z2/2`, and `d=z3/2`; these values satisfy (4.2) and recover that triple. Conversely `a+b=r`, so the recovery is unique. Thus a policy allowing arbitrary semialgebraic readouts can eliminate the displayed syzygy. The obstruction is to a free polynomial algebra with polynomial readouts, not to every topological or semialgebraic coordinate system. The positive-scaling theorem supplies the stronger, unconditional polynomial non-separation obstruction for invariant coordinates.

## 6. Dimension, strict upgrades, and the exact Pareto order

### 6.1 Dimension statements

For an exact state carrier, the intrinsic dimension is the semialgebraic dimension of `M`; for an exact orbit carrier, it is the dimension of the proved semialgebraic quotient. It is not generally `n minus the number of equations`. For example, `x²+y²=0` has a single real point.

The constructions establish dimensions directly:

| Production | Intrinsic dimension | Stored native coordinates |
|---|---:|---:|
| Consistent affine equations | `n-rank(A)` | same |
| Polynomial graph `D_v p=1` | `n-1` | `n-1` |
| Positive quadratic shell | `n-1` | `n` |
| Complete conic atlas | `1` | `1` per chart |
| Full-relative-dimensional polytope | reduced affine dimension `k` | `k` |
| Positive quadratic body or LMI | `n` | `n` |
| Anchored rotation quotient, free | `2` | `2` |
| Anchored rotation quotient, syzygy | `2` | `3` |
| Quadratic conservation graph | `n` | `n+1` |

Strict ambient reduction means the final column is less than the original `n`. It is proved by the displayed formulas and exact inverse or quotient arguments, not inferred merely because some constraints disappeared from the output text.

A rational map from `k` free coordinates cannot have a Zariski-dense image of algebraic dimension greater than `k`: its coordinate functions lie in a field of transcendence degree `k`. For real semialgebraic maps, dimension of the image cannot exceed dimension of the domain; apply cylindrical cell decomposition to the graph and its coordinate projections, and take the maximum cell dimension. See Coste, [Theorem 3.18](https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf#page=57), for this statement and its proof. These bounds explain why an exact conic needs at least one free coordinate and the anchored quotient at least two. The quoted semialgebraic dimension fact is used only as a general lower-bound principle; the executable dimensions above have explicit inverse maps and direct elementary proofs.

### 6.2 When a law is strictly upgraded

A strict E-to-A upgrade occurs exactly when a declared law that the baseline left to external checking is certified on the complete native domain and on every certified native operation relevant to it. Examples are:

- substitution makes an implicit conic equation a zero polynomial on both complete charts;
- a convex-hull or positive-semidefinite primitive ensures mixture closure;
- invariant encoding plus orbit separation makes the specified symmetry equality intrinsic;
- an energy coordinate and a verified stationary energy derivative make conservation intrinsic.

A dimension reduction is neither necessary nor sufficient for such an upgrade. The energy graph adds a coordinate but absorbs the selected conservation structure; a lossy low-dimensional map would not be an exact carrier at all.

### 6.3 Metric conventions

For each carrier the five-coordinate comparison uses

\[
(d,\ A,\ \delta,\ c,\ s).
\]

Here:

- `d` is intrinsic semantic dimension;
- `A` is the **set of law identifiers** certified at Tier A;
- `delta` is the maximum algebraic degree of the Zariski closure of a native chart;
- `c` is the number of native charts;
- `s` is the number of singular points of those native algebraic closures, when that number is certified finite.

The current emitted native closures are all smooth, so `s=0` is proved in each case. It is not a count of chart omissions, poles, disconnected pieces, or failures of a coordinate search. General singular loci are outside these productions; an arbitrary singular locus is not silently assigned a finite count.

Native algebraic degree is not decoder degree. The latter is separately reported as the maximum total degree of numerator and denominator formulas. The body of a full-dimensional ellipsoid has native algebraic degree one, since its Zariski closure is all affine space; its curved boundary is still quadratic. For an atlas the degree convention takes a maximum per chart, not the sum over copies. This convention is essential to the stated Pareto comparison.

Carrier `C` dominates `D` when

\[
d_C\le d_D,\quad A_C\supseteq A_D,\quad
\delta_C\le\delta_D,\quad c_C\le c_D,\quad s_C\le s_D,
\]

and at least one comparison is strict. Incomparable absorbed-law sets remain incomparable; they are not converted to counts or weights. Equal-score distinct candidates both survive.

For a conic whose native shell and complete rational atlas absorb the same laws, the score rows are

\[
\text{shell}: (1,A,2,1,0),\qquad
\text{atlas}: (1,A,1,2,0).
\]

The shell has fewer charts; the atlas has smaller native algebraic degree. Neither dominates the other. This is an exact multi-family Pareto trade-off without falsely changing intrinsic dimension or inventing a singularity.

### Theorem 6.1 — Exact finite-policy frontier

For a finite emitted candidate set with independently checked metrics and law tiers, deleting exactly those candidates dominated by another emitted candidate returns precisely the non-dominated set.

**Proof.** A removed candidate has an explicit dominating witness, so cannot be non-dominated. A retained candidate has no dominator among the enumerated candidates, which is the definition of non-dominance. No weighted sum, tie-breaking preference, or scalar objective is used. ∎

Completeness of this frontier is relative to the candidate set, or to a finite production policy whose complete candidate set has actually been enumerated. It is not a claim that no undiscovered rational or semidefinite carrier has a better score. Exact affine dimension and the two-chart lower bound are stronger family-specific minima proved separately above.

## 7. Decided classes, limits, and invariance

### 7.1 The executable claims

The following are constructive decisions for their stated productions:

- consistent rational affine systems without inequalities;
- the polynomial-graph condition `D_vp=1`;
- positive-definite centered quadratic shells and bodies with positive radius;
- a complete rational atlas of such a plane conic once a rational base point is found;
- bounded linear polyhedra with a boundedness certificate and full dimension after the declared affine equations are eliminated;
- rational conjugates of the anchored rotation action once the exact conjugacy certificate is found;
- a nonsingular quadratic conservation polynomial whose Lie derivative is identically zero;
- the squarefree separated cubic obstruction;
- the positive-scaling polynomial non-separation obstruction;
- the positive-definite curved-set polyhedral obstruction.

“Decided” here is not extended to every mathematical member of a broad named family. The code reports a witness, a proved obstruction with its exact scope, or `INCONCLUSIVE`. Some recognized target classes have certificate searches bounded by policy. Their failed searches remain inconclusive.

Operation support and symmetry support are reported separately. An exact state carrier does not become a fully verified specification solely because its legal states are exact. Every asserted action must preserve those states, and every asserted operation must have the required closure and transport evidence. Unsupported law kinds receive U; failed sufficient proof attempts can receive E without asserting falsity.

### 7.2 Finite grammar completeness versus general synthesis

For any finite grammar bound that restricts coefficient numerators and denominators, formula length, parameter dimension, and chart count to finite sets, exhaustive enumeration is finite. If a complete verifier for the resulting semialgebraic obligations is used, existence and the Pareto frontier in that bounded grammar are decidable. The proof is literal finite enumeration followed by exact verification.

A stronger bounded-template theorem allows unknown **real** coefficients, provided every domain, equality relation, and orbit relation used in the obligation is supplied by a finite semialgebraic formula. Fix the number of coefficients and formula supports. Under this restriction, denominator conditions, substitution identities, injectivity, surjectivity, and polynomial-law preservation can be expressed as a first-order sentence over an ordered real closed field. For example, exact image equality is

\[
\forall x\;[x\in M\ \Longleftrightarrow\ \exists u\;(u\in D\land x=\phi(u))].
\]

Clearing denominators together with their nonvanishing conditions turns this into polynomial equalities and inequalities. Quantifier elimination for real closed fields decides the resulting sentence. The same argument applies to a spectrahedral lift of fixed matrix size and fixed number of lift variables: positive semidefiniteness is expressed by the nonnegativity of all principal minors. This is an existence result for a decision method, not a claim that the current small stdlib engine implements general quantifier elimination. A source for the precise effective quantifier-elimination statement is van den Dries, [Alfred Tarski's elimination theory for real closed fields](https://doi.org/10.2307/2274424).

The semialgebraic-relation restriction is necessary. For a concrete rational generator take

\[
J=\operatorname{diag}\left(
\begin{pmatrix}0&-1\\1&0\end{pmatrix},
\begin{pmatrix}0&-2\\1&0\end{pmatrix}\right).
\]

The orbit of `(1,0,1,0)` is

\[
(\cos t,\sin t,\cos(\sqrt2 t),\sin(\sqrt2 t)/\sqrt2).
\]

Its intersection with the plane fixing the first pair at `(1,0)` is a countably infinite subset of the second ellipse, obtained at `t=2*pi*k`. A semialgebraic subset of a real ellipse is, in two rational charts, a finite union of points and intervals: the finitely many univariate polynomials defining it have finitely many roots and constant signs between roots. Such a set cannot be countably infinite. Therefore this orbit is not semialgebraic. In fact it is dense in the product of the two ellipses, because integer multiples of the irrational angle ratio `sqrt(2)` are dense modulo one. An elementary proof of that density uses the pigeonhole principle to obtain nonzero integer multiples modulo one arbitrarily close to zero, whose further multiples form arbitrarily fine meshes.

The anchored rotation action used here has an explicitly proved polynomial orbit criterion, so its quotient obligations satisfy the restriction. The bounded-template theorem does not cover arbitrary linear-flow orbit relations merely because their infinitesimal generators have rational entries.

Quantifying over real coefficients is not the same as requiring rational coefficients. A real solution to coefficient equations need not have rational coordinates, as the conic example shows. Unbounded rational searches are only searches unless further arithmetic decision methods are supplied. No blanket undecidability theorem for real-algebraic rationality or unbounded rational-coefficient synthesis is asserted here.

Allowing arbitrarily large semidefinite lifts is also different from a fixed-size first-order problem. Enumeration of sizes does not furnish a terminating negative answer. Moreover, not every convex semialgebraic set has any spectrahedral lift: Scheiderer's [Spectrahedral shadows](https://arxiv.org/abs/1612.07048) gives explicit nonexistence results. The package uses the fully proved ellipsoid construction and polyhedral obstruction above; it does not use that external theorem as a substitute for a certificate on an arbitrary input.

### 7.3 A proved complexity barrier

Even deciding whether a rational polynomial legal locus is nonempty includes Boolean satisfiability. Given a Boolean formula in three-literal conjunctive normal form, introduce real variables `x_i` and equations

\[
x_i(1-x_i)=0.
\]

They force every `x_i` to be `0` or `1`. Encode a positive literal by `x_i` and a negative literal by `1-x_i`. For each clause with literal values `l1,l2,l3`, add

\[
(1-l1)(1-l2)(1-l3)=0.
\]

This equation holds exactly when the clause has a true literal. The construction has polynomial size and degree at most three, and its real solution set is nonempty exactly when the original formula is satisfiable. Thus a general exact discovery procedure that decides legality/nonemptiness includes this decision problem. This is an explicit complexity reduction, not an unsupported assertion of undecidability.

### 7.4 Renaming, term order, and changes of basis

Permuting terms does not change a polynomial after equal exponent vectors are combined. Renaming variables does not change coefficients or exponents; permuting the variable list simply permutes exponent positions and corresponding matrix coordinates. Exact identities, rank, definiteness, dimensions, and obstruction statements are invariant under these transformations. A symmetric coefficient-height search domain is also invariant under coordinate permutations. The mathematical verdicts and score frontier must therefore agree, even when chosen coordinate formulas differ.

Every certified construction is covariant under an explicitly supplied rational invertible affine change of variables: compose decoding with the change and encoding with its inverse; conjugate the symmetry and transport the operation formulas. Exact legality, coverage, and law proofs are preserved. Intrinsic dimension and native-chart degree are unchanged because the native domains can be retained.

This covariance of certificates is not a claim that an unboundedly incomplete *recognizer* makes the same discovery in every basis. A finite rational-height point search is not invariant under arbitrary linear rescaling. If the bound is `B` and `N>B`, the ellipse

\[
N^2x^2+N^2y^2=1
\]

has rational points `(1/N,0)` but no nonzero rational point with both numerator and denominator bounded by `B`: every nonzero such coordinate has magnitude at least `1/B>1/N`. It is rationally linearly equivalent to the unit circle. Likewise, a syntactically separated cubic can cease to be separated after a linear change of coordinates.

The tests therefore establish unconditional renaming and term-order invariance, and exact covariance on the selected nontrivial change-of-basis controls. They do not claim general search invariance under all of `GL_n(Q)`. Strengthening the policy to require that property would require additional complete invariant recognition or arithmetic algorithms.

## 8. Independent checking obligations

The checker does not import discovery logic. Its role is to verify the following consequences of each supplied certificate:

| Certificate | Exact mathematical obligations |
|---|---|
| Affine system | Matrix rank, `A*c=b`, `A*B=0`, `L*B=I`, and dimensions of the nullspace. |
| Polynomial graph | `D_vp=1`, the frame inverse, polynomial substitution, and both inverse identities. |
| Quadratic shell/body | Invertible affine frame, exact expansion to a positive diagonal form, positive radius, and affine inverse identities. |
| Conic atlas | Positive definiteness, the three scalar orthogonality/norm identities, substitution on both charts, inverse formulas, positive denominators, and the two-point coverage argument. |
| Polytope hull | Reduced inequalities, nonnegative boundedness weights, complete feasible active-set vertex enumeration, full affine span, and exact affine inverse. |
| Ellipsoid LMI | Exact coefficient matrices and the completion-of-squares identity in Section 4.6. |
| Anchored quotient | Matrix conjugacy, anchor normalization, invariant formulas and derivatives, syzygy identity, section identities, and the explicit unit-vector rotation proving orbit separation. |
| Conservation graph | Quadratic normalization, exact encoding and decoding, and coefficientwise zero Lie derivative. |
| Cubic obstruction | Exact separated cubic form, nonzero leading coefficients, and a Bezout identity `u*f+v*f'=1`. |
| Curved-set obstruction | Exact positive-definite quadratic classification, positive radius, and dimension at least two. |
| Scaling obstruction | The declared positive-scaling action on the unconstrained real space, plus distinct zero/nonzero orbit witnesses. |
| Law tiers, operations, and symmetries | Recomputed identities, action preservation, and closure/descent obligations, without trusting stored residuals or claimed tiers. |
| Pareto frontier | Recomputed metrics, the actual Tier-A law sets, and all pairwise dominance comparisons. |

No floating-point residual tolerance is relevant to any of these proofs. Exact rational arithmetic, sparse polynomial coefficient arithmetic, rational matrix elimination, and the listed finite certificate theorems suffice. The checker need not solve the discovery problem again to validate a positive carrier; where completeness of a finite vertex set or the returned frontier is asserted, it independently enumerates the stated finite mathematical obligations.

## 9. References and proof provenance

The carrier constructions, coefficient identities, orbit-separation arguments, cubic differential proof, polyhedral obstruction, scaling obstruction, metric definitions, and finite-policy frontier proof are given in full above. They are the mathematical basis for the executable certificates.

The following primary mathematical references delimit the broader background; none is an unverified oracle inside the executable checker.

1. The Stacks Project, [Riemann–Hurwitz, Section 53.12](https://stacks.math.columbia.edu/tag/0C1B), and [Curves of genus zero, Section 53.10](https://stacks.math.columbia.edu/tag/0C6L). These support the standard general curve formulation; the emitted cubic obstruction has an independent proof in Section 5.1.
2. Lou van den Dries, [Alfred Tarski's elimination theory for real closed fields](https://doi.org/10.2307/2274424), *Journal of Symbolic Logic* 53 (1988), 7–19. The cited statement is effective quantifier elimination over real closed fields; it is not a claim about rational coefficient solutions.
3. Claus Scheiderer, [Spectrahedral shadows](https://arxiv.org/abs/1612.07048), *SIAM Journal on Applied Algebra and Geometry* 2 (2018), 26–44. The cited fact is that some compact convex semialgebraic sets have no semidefinite representation; this rules out a universal existence theorem for the convex-lift family.

4. Michel Coste, [An Introduction to Semialgebraic Geometry](https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf), October 2002, Section 3.3, especially Lemma 3.17 and Theorem 3.18. These give the general image-dimension and injective-map dimension statements used in Section 6.1.
