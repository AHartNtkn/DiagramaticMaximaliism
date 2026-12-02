# Proofs: multi-step premise-driven visual constructions

This manuscript states and proves the theory used by `engine.py` and `checker.py`. It states the observation and constructor policies needed for the separation claims. The distinctions are essential: a true scalar inequality has no intrinsic construction-depth lower bound, rational Euclidean operations are constructible by incidence arithmetic when an appropriate coordinate frame is supplied, and unrestricted conic–conic intersections can construct cubic extensions.

## 1. The policy is part of the theorem

Fix a parameter tuple \(x\), a semialgebraic domain \(\Omega(x)\), and a finite typed premise signature \(p_1(x),\ldots,p_n(x)\). The abstract theorems assume that these are defined values of their declared types throughout the admitted domain. The executable separately checks this premise-family totality before solving or auditing a request; Section 10 explains why a failure is not a counterexample to the target theorem. Coefficients of the defining formulas belong to \(\mathbb Q\), or to a specified effective real algebraic extension. Free parameters may take arbitrary real values; this does not make them numerical algebraic constants.

A **constructor policy** specifies:

1. The types of permitted values.
2. Each constructor's input and output types, exact defining relation, and side conditions.
3. The literal constants and rational affine coefficient tuples it permits.
4. The permitted branch predicates and a branch-selection rule fixed independently of the target claim.
5. A depth bound, and any arity, coefficient-size, branch-count, or node-count bounds used to make its grammar finite.
6. The native observation relations and the permitted relation between an observation and the target claim.
7. A model class for ambient data and a finite list of candidate ambient axioms.

The depth of a premise reference is zero. The depth of a constructor node is one plus the maximum depth of its argument references. Observation evaluation does not add constructor depth. A named macro has the depth of its expanded DAG unless the policy explicitly declares it to be a primitive operation. Thus native `project(point,line)` has different depth from its expansion `meet(line,perp(point,line))`.

### 1.1 Types and exact equality

In the plane, the following types suffice for the examples:

\[
\begin{aligned}
\mathsf{Point}&=\mathbb R^2,\\
\mathsf{Line}&=\{(a,b,c):(a,b)\ne(0,0)\},\\
(a,b,c)\sim(a',b',c')&\iff (a',b',c')=\lambda(a,b,c)\text{ for some }\lambda\ne0,\\
\mathsf{Circle}_G&=\mathbb R^2\times\mathbb R,\\
\mathsf{Conic}&=\{Q:Q\text{ is a nonzero symmetric }3\times3\text{ matrix}\}.
\end{aligned}
\]

Here \(G\) is the declared symmetric metric matrix and a circle denotes the equation \((X-C)^TG(X-C)=r^2\). The field name `radius_squared` is a coefficient, not an implicit nonnegativity premise. In Euclidean geometry a negative value gives an empty locus; any required nonemptiness is checked by the operation's root guards. For non-Euclidean \(G\), the name “circle” is only a constructor label: the actual relation is this quadratic equation. A conic matrix denotes \(\widetilde X^TQ\widetilde X=0\), with \(\widetilde X=(X_1,X_2,1)^T\). The executable stores its six polynomial coefficients. Scalar multiplication of a line or conic equation by a nonzero scalar preserves its zero locus. Distinct node identifiers remain distinct stored records even if their geometric denotations are equal.

The implementation deliberately retains the chosen coefficient record. A labelled quadratic root `+` or `-` uses the line parameter determined by that record. Negating the line coefficients can exchange the two labels. Thus each labelled root operation acts on coefficient records, while the unordered pair of its two results respects geometric equality. The default branch palette permits both labels. A singleton palette expresses an encoding-sensitive policy and does not carry an automatic affine-equivariance guarantee.

Projective points, if enabled, are nonzero triples modulo nonzero scalar multiplication. They are a different type from affine points. An affine `meet` cannot silently return a projective point at infinity.

Other substrates use the same interface: a type is given by a definable domain and a specified equality relation; each operation is a definable partial function or a finite-valued relation with a declared selection rule. For example, affine subspaces can be encoded by linear systems modulo equality of their solution sets. A convex-hull constructor can return a finite vertex list with a defined ordering and verified orientation predicates. A conic polar has homogeneous line coefficients \(Q\widetilde P\). A projective polar requires this vector to be nonzero; the executable affine polar additionally requires its first two coefficients not both to vanish, excluding the line at infinity. These additions do not alter the soundness theorem below.

### 1.2 Exact elementary constructors

Write \(q_G(v)=v^TGv\).

**Rational affine combination.** For a fixed permitted tuple \((r_1,\ldots,r_s)\in\mathbb Q^s\) with \(\sum r_i=1\),

\[
\mathsf{aff}_{r_1,\ldots,r_s}(P_1,\ldots,P_s)=\sum_i r_iP_i.
\]

The tuple is a policy literal. It is not an arbitrary rational function of the parameters. The midpoint is the tuple \((1/2,1/2)\).

**Join.** For distinct affine points \(A,B\),

\[
\mathsf{join}(A,B)=[A_2-B_2:B_1-A_1:A_1B_2-A_2B_1].
\]

Its side condition is \(A\ne B\). In coordinates this is the disjunction \(A_1\ne B_1\lor A_2\ne B_2\).

**Affine meet.** For lines \(\ell=[a:b:c]\), \(m=[a':b':c']\), put \(\Delta=ab'-a'b\). If \(\Delta\ne0\),

\[
\mathsf{meet}(\ell,m)=\left(\frac{bc'-b'c}{\Delta},\frac{ca'-c'a}{\Delta}\right).
\]

A projective meet instead returns the cross product if it is nonzero; it admits parallel distinct affine lines but still rejects coincident lines.

**Parallel.** The parallel to \([a:b:c]\) through \(P\) is \([a:b:-aP_1-bP_2]\).

**Perpendicular.** A direction of \([a:b:c]\) is \(v=(-b,a)^T\). The \(G\)-perpendicular through \(P\) has normal \(Gv\), hence equation

\[
(Gv)^T(X-P)=0.
\]

It is legal when \(Gv\ne0\). Invertibility of \(G\) is a sufficient ambient condition. It is not sufficient to make a projection legal: a nonzero direction may be null for an indefinite metric.

**Projection.** If \(A\) belongs to \(\ell\), \(v\ne0\) directs \(\ell\), and \(q_G(v)\ne0\),

\[
H=\mathsf{project}_G(P,\ell)
 =A+\frac{(P-A)^TGv}{q_G(v)}v.
\tag{1}
\]

The result is independent of the choice of \(A\) and nonzero rescaling of \(v\): replacing \(A\) by \(A+sv\) subtracts \(s\) from the scalar fraction, and rescaling \(v\) cancels between numerator, denominator, and final vector multiplication. Equivalently, for normal \(n=(a,b)^T\),

\[
H=P-\frac{n^TP+c}{n^T\operatorname{adj}(G)n}\operatorname{adj}(G)n,
\]

with the corresponding nonzero denominator. No global nonsingularity assumption on \(G\) is needed for this formula: \(v^TGv\ne0\) already makes the foot unique on the chosen line, including when \(G\) is singular elsewhere. Reflection is \(2H-P\), with exactly the same projection guard.

**Circle through a point.** \(\mathsf{circle}(A,B)\) has center \(A\) and quadratic coefficient \(q_G(B-A)\). The implementation permits radius zero and arbitrary symmetric metrics; a stricter Euclidean-circle policy can impose an explicit positive-radius premise.

**Quadratic intersections.** A line–conic intersection substitutes a one-dimensional affine parametrization into a polynomial of degree at most two. A circle–circle intersection for circles with the same quadratic part subtracts their equations to obtain the radical axis, then solves a polynomial of degree at most two. Leading-coefficient, radical-axis, discriminant, and finiteness conditions remain explicit. The result is a finite list of real roots or a branch labelled by a fixed selector such as increasing line parameter. A coincident pair of circles has an infinite intersection and is not a legal input to a finite-root constructor unless a separate type and rule handle that case.

No floating approximation is part of these definitions. A specialized algebraic root can be recorded by a square-free polynomial and an isolating rational interval, or by a Thom encoding. For symbolic parameters the record describes a root of a polynomial over the parameter field on a specified semialgebraic cell; it is not a fixed algebraic number over \(\mathbb Q\).

## 2. Premise purity and soundness

A DAG node refers only to premise identifiers or earlier node identifiers. Its operation label, literal coefficients, branch label, and argument types must belong to the declared policy. There is no constructor accepting the target expression, a target value, an oracle value, a theorem name, or an arbitrary callback. A native observation may read premises and DAG outputs but may not introduce a new geometric value.

The synthesis procedure may use the target to select a DAG. Prohibiting that would prohibit synthesis itself. What is prohibited is a target or answer value becoming an additional runtime premise, or an unregistered branch rule consulting the conclusion.

**Theorem 1 (noninterference with an explicit answer channel).** Suppose a legal DAG \(D\) is evaluated in environments \((x,z)\) and \((x,z')\) with the same declared premises and ambient data, and different values of an undeclared answer channel. Both evaluations have the same legality, branch selection, and denotation at every node.

**Proof.** Premise references have equal denotations in the two environments. Suppose the assertion holds for all arguments of a node. The node's registered operation receives identical arguments and identical permitted literals. Its side condition and fixed branch selector therefore have the same result, and its output has the same denotation. Induction through a topological order proves the assertion, including final observations. \(\square\)

This is a policy-relative mathematical statement. It does not identify the historical motivation of a designer, detect that a permitted rational literal was guessed from an answer, or prove the absence of a hidden oracle in an opaque implementation. All native operations must have independently checked exact definitions. An unrestricted lookup-table constructor destroys the theorem's intended premise restriction by changing the policy.

### 2.1 Universal witness claims and faithful observations

For a claim

\[
\forall x\;(\Omega(x)\Longrightarrow\exists w\;R(x,w)),
\tag{2}
\]

a visual proof supplies legal DAG outputs \(w=D(x)\) and verifies \(R(x,D(x))\) by the registered native observations. The relation \(R\) fixes the geometric role of each witness. Specifying that a point lies on a base line and satisfies perpendicularity is a target property, not a supplied construction DAG.

For a premise-only scalar claim \(F(x)\), the policy must additionally specify the permitted observation relation and its bridge to \(F\). An arbitrary implication from an arbitrary true native observation to \(F\) would permit a constant figure to “prove” every already-known theorem. Consequently, the depth lower bounds in this manuscript apply to the stated witness relation or to an observation policy imposing the same witness role. They do **not** assert that every possible proof of the associated scalar inequality has the same depth. In the executable policy, a binder-free true scalar claim can be verified at depth zero by native arithmetic on premise parameters and an empty DAG; no visual-depth separation is asserted for that case.

### 2.2 Soundness with algebraic branches

Let \(L_D(x,z)\) express the complete legality and evaluation relation for all intermediate values \(z\), including every side condition and branch label. A sound certificate establishes

\[
\begin{aligned}
&\forall x\;[\Omega(x)\Longrightarrow\exists z\;L_D(x,z)],\tag{3}\\
&\forall x,z\;[(\Omega(x)\land L_D(x,z))\Longrightarrow R(x,\operatorname{out}(z))].\tag{4}
\end{aligned}
\]

If constructors are deterministic, (3) provides a legal output and (4) verifies it. If a constructor deliberately returns several permitted branches, (4) verifies every permitted result. Verifying only \(\exists z[L_D\land R]\) would allow the verifier to choose a favorable root after seeing the conclusion. It is valid only if the constructor policy itself defines that selection and proves it independent of the target.

For finitely many guarded DAGs \((\gamma_j,D_j)\), replace (3) by complete guard coverage and legality on every selected guard; verify (4) on every selected branch. Overlapping guards are permitted if every output they allow satisfies the target relation. An ordered “first satisfied guard” rule can instead be made explicit.

**Theorem 2 (certificate soundness).** A legal, premise-pure DAG certificate satisfying (3) and (4) proves (2) in every declared ambient model satisfying the certificate's assumptions.

**Proof.** Fix such a model and parameter value satisfying \(\Omega\). Formula (3) gives a legal evaluation \(z\). Formula (4) gives \(R(x,\operatorname{out}(z))\). This supplies the existential witness in (2). Theorem 1 proves the stated noninterference property independently. \(\square\)

When all defining relations are semialgebraic over an effective real algebraic coefficient field, these obligations are sentences in the theory of real closed fields. Exact quantifier elimination therefore provides a decision procedure in principle; this is a mathematical existence statement, not a claim that a restricted implementation supports every such input. Tarski's decision procedure and Collins's CAD are primary references [Tarski; Collins; ACM].

## 3. Strict depth-two and depth-three projection witnesses

Consider point-only premises, the Euclidean metric, and

\[
A=(0,0),\qquad B=(1,t),\qquad P=(0,1),\qquad t\in\mathbb R.
\]

No premise line or fixed coordinate frame is supplied as an additional constructor input. The target asks for a point \(H\) satisfying

\[
\begin{aligned}
&\operatorname{orient}(A,B,H)=0,\\
&(P-H)\cdot(B-A)=0,\\
&q(P-A)=q(P-H)+q(H-A),\\
&q(P-H)\le q(P-A).
\end{aligned}
\tag{5}
\]

The first two conditions uniquely specify the perpendicular foot. The last two are the Pythagorean identity and altitude inequality read from the constructed points.

**Theorem 3 (exact minimum depth two with primitive projection).** In a policy whose depth-one point-producing operations on these inputs are only fixed rational affine combinations, but which permits `join` and primitive `project(point,line)`, (5) has a depth-two visual proof and no depth-one visual proof.

**Proof: construction and validity.** Let \(L=\mathsf{join}(A,B)\), then \(H=\mathsf{project}(P,L)\). Their depths are one and two. Since \(B-A=(1,t)\), all joins and projections are legal: \(A\ne B\) and \(q(B-A)=1+t^2>0\). Formula (1) gives

\[
H=\left(\frac{t}{1+t^2},\frac{t^2}{1+t^2}\right).
\]

Consequently

\[
P-H=\left(\frac{-t}{1+t^2},\frac1{1+t^2}\right),\quad
q(P-H)=\frac1{1+t^2},\quad
q(H-A)=\frac{t^2}{1+t^2},\quad q(P-A)=1.
\]

The orientation and dot product in (5) vanish. The identity follows by addition, and the inequality follows because \(t^2\ge0\) and the denominator is positive. These derivations include \(t=0\); there is no omitted degeneracy stratum.

**Proof: lower bound.** With no premise line or circle, `project`, `reflect`, `meet`, and intersection constructors cannot produce a point at depth one. Every remaining point output is a rational affine combination of \(A,B,P\); each coordinate is an affine polynomial in \(t\). If its first coordinate \(\alpha+\beta t\) equalled the uniquely specified foot coordinate, then

\[
(\alpha+\beta t)(1+t^2)=t
\]

for every real \(t\). Comparing the cubic and quadratic coefficients gives \(\beta=\alpha=0\); the linear coefficient then gives \(0=1\), a contradiction. Thus no depth-one point satisfies the first two target relations for every \(t\). \(\square\)

Adding `square` or `neg` wrappers to final scalar observations does not change this point-constructibility argument. The lower bound therefore applies to a depth-one affine-point grammar with such observation wrappers, provided it retains the witness binding in (5).

**Theorem 4 (exact minimum depth three without primitive projection).** Restrict the point constructors to rational affine combinations and `meet`, and the line constructors to `join`, `parallel`, and `perp`. On the same point-only premises, (5) has exact minimum constructor depth three.

**Proof.** Construct

\[
L=\mathsf{join}(A,B),\quad N=\mathsf{perp}(P,L),\quad H=\mathsf{meet}(L,N).
\]

The depths are one, two, and three. The determinant for the final meet is nonzero because the Euclidean line direction has squared norm \(1+t^2>0\); the result is the point of Theorem 3.

At depth one, every constructed line joins two of the three premise points; there are no premise lines to which `parallel` or `perp` can apply. The three premises are noncollinear for every \(t\), since \(\operatorname{orient}(A,B,P)=1\). Therefore a legal meet of two depth-one lines is one of the premise points. Every depth-at-most-two point is consequently either such a premise point or a rational affine combination of depth-at-most-one affine points. Its coordinates remain affine polynomials in \(t\). The coefficient contradiction in Theorem 3 applies. \(\square\)

If the base line is supplied as a premise, primitive projection has depth one. If arbitrary scalar functions can be inserted as coordinates, the lower bound fails. These are changes of policy, not exceptions to the theorem.

## 4. Strict affine/incidence separation and a depth-two Pappus family

Let \(\mathcal A\) permit only fixed rational affine combinations as point constructors. Let \(\mathcal I\) additionally permit `join`, affine `meet`, and `parallel`. Observations do not feed scalar coordinates back into either construction language.

**Lemma 5 (affine closure).** Every point constructed by \(\mathcal A\), at any finite depth, is a rational affine combination of the premise points.

**Proof.** Premise points have coefficient vectors that are standard basis vectors. Substituting affine combinations into an affine combination multiplies and adds rational coefficients; the resulting coefficients sum to the product of the two relevant sums, hence to one. Induction proves the assertion. \(\square\)

**Theorem 6 (strict \(\mathcal A\subsetneq\mathcal I\)).** Take premises

\[
O=(0,0),\ I=(1,0),\ J=(1,1),\ P=(t,1),\qquad t>0.
\]

The claim asks for their unique cross-intersection

\[
X\in OP,\qquad X\in IJ.
\tag{6}
\]

It has an incidence construction of depth two and no affine-only construction at any depth.

**Proof.** The two joins are legal. Their equations are \(x-ty=0\) and \(x=1\); their determinant is nonzero when \(t>0\). Their meet is \(X=(1,1/t)\). By Lemma 5, every affine-only coordinate is affine in \(t\). The polynomial identity \(t(\alpha+\beta t)=1\) cannot hold on the open interval \(t>0\), since its constant coefficient is zero. Thus no affine-only output satisfies the uniquely specified incidence relation. \(\square\)

This example is also a strict depth-two versus depth-one witness in a point-only incidence policy: a depth-one point is affine, whereas the required intersection is not.

### 4.1 Pappus collinearity with exact degeneracy guards

Take six point premises

\[
A_i=(a_i,0),\qquad B_i=(b_i,1),\qquad i=1,2,3.
\]

Define target witnesses \(X_{ij}\), for \(i<j\), by the incidences

\[
X_{ij}\in A_iB_j,\qquad X_{ij}\in A_jB_i.
\]

Set

\[
w_{ij}=(a_j+b_j)-(a_i+b_i).
\]

Require \(w_{12}w_{13}w_{23}\ne0\). One may additionally require pairwise distinct \(a_i\) and pairwise distinct \(b_i\) for the customary six-point configuration; these additional conditions are unnecessary for the determinant proof as long as all three affine meets are legal.

**Theorem 7 (Pappus witness theorem).** The three depth-two cross-intersections are collinear. For the stated policy, this theorem family has no depth-one witness proof.

**Proof: exact construction.** The line \(A_iB_j\) has coefficients

\[
[1:a_i-b_j:-a_i].
\]

Taking the cross product for the two lines defining \(X_{ij}\) gives homogeneous coordinates

\[
V_{ij}=\left(a_jb_j-a_ib_i,\ a_j-a_i,\ (a_j+b_j)-(a_i+b_i)\right).
\tag{7}
\]

The guard \(w_{ij}\ne0\) permits affine normalization. Put \(T_i=(a_ib_i,a_i,a_i+b_i)\). Equation (7) is \(V_{ij}=T_j-T_i\). Hence

\[
V_{13}=V_{12}+V_{23},\qquad \det(V_{12},V_{13},V_{23})=0.
\]

Dividing rows by their nonzero final coordinates preserves the zero determinant. The resulting affine orientation is zero, which is the native collinearity observation. Each join has depth one and each cross-intersection depth two.

**Proof: strictness.** Specialize

\[
(a_1,a_2,a_3)=(0,1,2),\qquad(b_1,b_2,b_3)=(0,t,3),\qquad0<t<1.
\]

All three guards hold: \(w_{12}=1+t\), \(w_{13}=5\), \(w_{23}=4-t\). The required witness

\[
X_{12}=\left(\frac{t}{1+t},\frac1{1+t}\right)
\]

is unique. Every depth-one point has coordinates affine in \(t\). The identity \((\alpha+\beta t)(1+t)=1\) on \((0,1)\) would give \(\beta=0\), \(\alpha+\beta=0\), and \(\alpha=1\), which are inconsistent. A depth-one witness proof for the full family would restrict to one for this subfamily, so none exists. \(\square\)

Merely asking for “three collinear constructed points” would have a depth-zero solution using the three \(A_i\). The target incidences specifying the cross-intersections are therefore indispensable to the separation statement.

## 5. Incidence/Euclidean separation by symmetry

Let \(\mathcal E\) extend \(\mathcal I\) by perpendiculars, projections, and reflections. The following separation assumes there is no globally supplied coordinate frame, no native coordinate-extraction/reinsertion constructor, and no non-affine branch predicate. A premise frame, if present in another task, transforms with the other premises.

**Lemma 8 (equivariance obstruction).** Let a group \(G_0\) act on the premise and output types. Suppose every constructor commutes with the action, every legality predicate is invariant, and every branch selector commutes with the action. Every legal DAG and every permitted guarded DAG then commutes with the action. Therefore a uniquely specified target witness map that does not commute with this action cannot be constructed by that policy.

**Proof.** Induct through the DAG exactly as in Theorem 1, applying the group action to each premise. Invariant guards choose the corresponding branch. If a DAG constructed the unique target map, that map would inherit its equivariance, contradicting the hypothesis. \(\square\)

Fixed rational affine combinations, joins, meets, and parallels commute with every invertible affine map. This can be checked directly from affine combinations and from preservation of line incidence and unique intersections. Their usual distinctness and nonparallelism guards are affine invariant.

**Theorem 9 (strict \(\mathcal I\subsetneq\mathcal E\) for unframed geometric tasks).** With arbitrary three point premises \(A\ne B,P\), the Euclidean perpendicular-foot witness is constructible in \(\mathcal E\) at depth two but is not constructible at any finite depth in \(\mathcal I\) under the hypotheses above.

**Proof.** The \(\mathcal E\) construction is `project(P,join(A,B))`. For the impossibility, take

\[
A=(0,0),\quad B=(1,0),\quad P=(0,1),\quad H=(0,0).
\]

Apply the shear \(S(x,y)=(x+y,y)\), keeping the ambient Euclidean metric fixed. The transformed premise points are \(A'=(0,0)\), \(B'=(1,0)\), \(P'=(1,1)\). Their Euclidean foot is \(H'=(1,0)\), whereas \(S(H)=(0,0)\). Thus the unique foot map is not affine equivariant. Lemma 8 applies. \(\square\)

The separation is a statement about the constructor policy and the admitted premise signatures, not a field-extension separation: all Euclidean-linear operations above are rational.

**Corollary 9a (the one-parameter foot family is also unreachable by incidence).** The family in Theorem 3 cannot be constructed by \(\mathcal I\) at any finite depth. Indeed, \(T_s(x,y)=(x,y+sx)\) fixes \(A=(0,0)\) and \(P=(0,1)\), and sends \(B=(1,t)\) to \((1,t+s)\), so it preserves the family. At \(t=0\) the foot is the origin. Applying \(T_1\) keeps that output at the origin, whereas the correct foot at \(t=1\) is \((1/2,1/2)\). Lemma 8 therefore applies even to this restricted parameter domain.

### 5.1 Why a supplied coordinate frame can collapse this separation

Assume the premise signature supplies a fixed canonical affine frame \(O=(0,0)\), \(I=(1,0)\), \(J=(0,1)\), and the policy permits affine combinations, joins, meets, and parallels. This policy can perform rational arithmetic on points \((a,0)\).

Here is a direct construction, so no straightedge-completeness claim is being assumed. Let \(D=IJ\). A parallel to \(D\) through \((b,0)\) meets the vertical axis at \((0,b)\). Join \(I\) to \((0,b)\); a parallel to this line through \((a,0)\) meets the vertical axis at \((0,ab)\). Transfer it back using a parallel to \(D\), obtaining \((ab,0)\). To construct \(1/b\) for \(b\ne0\), use the same line through \(I\) and \((0,b)\): its parallel through \(J\) meets the horizontal axis at \((1/b,0)\). Addition and subtraction follow from fixed affine combinations, for example \(X+Y-O\). Vertical and horizontal parallels extract each coordinate of any premise point. Recombining the two axis points by \(X+Y-O\) constructs the point having those coordinates.

Induction on a rational expression therefore constructs every rational function of the available coordinates on the domain where the expression is defined. The projection and reflection formulas are rational, so \(\mathcal I\) and \(\mathcal E\) can coincide at unbounded depth on these framed tasks. Additional depth may still be needed to simulate a metric primitive. A theorem asserting strict unbounded-depth incidence/Euclidean separation for every supplied projective or affine frame is false.

A shear with the metric transported as \(G'=(S^{-1})^TGS^{-1}\) preserves metric statements. It does not provide a counterexample to Pythagoras or positivity. In Theorem 9 the metric is deliberately held fixed; the claim being disproved is affine equivariance of the Euclidean foot function.

## 6. Rational/quadratic separation and field obstructions

At a fixed admissible parameter value, let \(K\) be the field generated by the premise coordinates, declared coefficient constants, and metric coefficients. For symbolic obstructions with independent parameters, use their rational-function field. On a constrained parameter stratum, one may instead use the function field of a specified irreducible algebraic stratum when applicable, or prove the obstruction at a single exact specialization. A universal construction must work at every admissible specialization, so one specialized field obstruction suffices.

**Theorem 10 (rational closure).** Every coordinate or defining coefficient produced by rational affine combinations, joins, nondegenerate meets, parallels, perpendiculars, projections, reflections, circle-through-point construction, and conic polarity belongs to \(K\). Any finite branch selection amongst such values also returns a value in \(K\).

**Proof.** Every displayed constructor formula uses only additions, subtractions, multiplications, and division by a verified nonzero element. Polarity uses matrix multiplication. These operations preserve \(K\). Induction proves the assertion. Selecting an already produced value does not create a new field element. \(\square\)

Let \(\mathcal Q\) add circle-through-point construction, real roots of quadratic polynomials, line–conic intersections, and circle–circle intersections whose radical axis reduction is legal. It does not add unrestricted conic–conic intersections.

**Theorem 11 (quadratic-tower obstruction).** Every coordinate constructed by a finite \(\mathcal Q\) DAG belongs to a tower

\[
K=K_0\subseteq K_1\subseteq\cdots\subseteq K_r,
\qquad [K_{i+1}:K_i]\le2.
\]

Therefore the degree over \(K\) of each algebraic constructed coordinate is a power of two. If a target uniquely requires a coordinate of degree not a power of two, no such DAG constructs it, at any depth.

**Proof.** Topologically order all nodes. Rational nodes preserve the current field. A line–conic root satisfies a polynomial of degree at most two over that field. For two circles with the same quadratic part, subtracting equations gives a linear equation, so the same argument applies after the registered radical-axis guard. Adjoining one selected root therefore has degree at most two; the other root, when needed, belongs to the same extension by the sum-of-roots formula. Induction gives the tower. The tower law gives \([K_r:K]=2^s\) for some \(s\le r\). For \(\alpha\in K_r\), the tower law applied to \(K\subseteq K(\alpha)\subseteq K_r\) makes \([K(\alpha):K]\) a divisor of \(2^s\), hence a power of two. \(\square\)

Power-of-two degree is a necessary condition, not a sufficient condition for constructibility. A stronger Galois condition is that the normal closure of the coordinate field over \(K\) must have a 2-group as Galois group. To see necessity, successively adjoin all conjugates of each quadratic generator to a normal extension already constructed. Each such adjunction has degree at most two, so induction gives a finite normal extension of power-of-two degree containing the original tower. Its Galois group, and every quotient Galois group defining a normal subextension, has power-of-two order. The normal closure of any subfield of the tower is such a subextension. This is the classical obstruction underlying straightedge-and-compass impossibility; Wantzel's original paper is a primary reference [Wantzel].

### 6.1 A genuine quadratic witness

**Theorem 12 (strict \(\mathcal E\subsetneq\mathcal Q\)).** From rational premises \(A=(0,0)\) and \(B=(2,0)\), the target

\[
q(C-A)=q(C-B)=q(B-A)=4,\qquad \operatorname{orient}(A,B,C)>0
\tag{8}
\]

has a quadratic construction, but no rational-constructor construction at any depth.

**Proof.** Construct the two circles of radius squared four centered at \(A\) and \(B\). Their equations are

\[
x^2+y^2=4,\qquad(x-2)^2+y^2=4.
\]

Subtraction gives \(x=1\). Substitution gives \(y^2=3\). The orientation condition is \(2y>0\), so the unique selected point is \(C=(1,\sqrt3)\). A policy can provide a fixed left-of-centers selector, or it can expose both fixed quadratic-formula labels for synthesis to enumerate. Neither operation consults the target at runtime.

The two circles have depth one and their labelled intersection depth two. In the executable, the two fixed line-parameter labels are enumerated and the target orientation accepts the appropriate one; there is no runtime conclusion-dependent selector. For the ordered circles just displayed, their radical axis has coefficients \((4,0,-4)\), whose parameter direction points upward, so `+` gives the required root. If selection is a separate primitive in another policy, the selected point has depth three. All guards hold: the centers differ, the radical axis exists, and the discriminant is positive. A rational-only output has rational coordinates by Theorem 10. The polynomial \(u^2-3\) has no rational root: if \(u=p/q\) in lowest terms, \(p^2=3q^2\) forces both \(p\) and \(q\) divisible by three. Hence (8) is impossible in \(\mathcal E\). \(\square\)

The same construction works for arbitrary distinct Euclidean \(A,B\), with the selected point

\[
C=\frac{A+B}{2}+\frac{\sqrt3}{2}R(B-A),\qquad R(u,v)=(-v,u).
\]

The fixed rational specialization above suffices to disprove any universal rational-only construction for that family.

### 6.2 A true cubic target that remains unreachable

**Theorem 13 (cubic witness obstruction).** The target “construct a point \(U=(u,0)\) with \(u>0\) and \(u^3=2\)” is true over the reals, but impossible under \(\mathcal Q\) from rational premises.

**Proof.** The real polynomial \(u^3-2\) changes sign between one and two. It is strictly increasing: for \(v>u\),

\[
v^3-u^3=(v-u)(v^2+vu+u^2)>0.
\]

Thus it has exactly one positive real root. If this cubic were reducible over \(\mathbb Q\), a factorization of degree three would have a linear factor and hence a rational root. A rational root in lowest terms must be an integer dividing two; direct substitution of \(\pm1,\pm2\) gives none. Therefore the root has degree three. Theorem 11 rules out its construction. \(\square\)

The parametrized version \(u^3=t\), \(t>0\), is irreducible over \(\mathbb Q(t)\): if a cubic over this field were reducible, it would have a rational-function root \(r(t)\). Its order of vanishing at \(t=0\) would satisfy \(3\operatorname{ord}_0(r)=1\), impossible because that order is an integer. Hence the same obstruction applies generically, and the specialization \(t=2\) already obstructs an all-strata universal construction.

### 6.3 Arbitrary conic intersections invalidate the cubic obstruction

The rational conics

\[
y=x^2,\qquad xy=2
\]

intersect at the real point \((\sqrt[3]2,\sqrt[3]4)\), because substitution gives \(x^3=2\). Therefore a native operation that returns arbitrary real conic–conic intersections constructs the cubic witness of Theorem 13. Such an operation is strictly stronger than the quadratic-adjunction policy used in Theorem 11. The phrase “quadratic intersection” must name which of these operations is intended.

### 6.4 Depth bounds need arity bounds

For point and line homogeneous coordinates initially polynomial of degree at most \(d_0\), a join or meet is a cross product, so after \(k\) such levels every coordinate polynomial has degree at most \(2^kd_0\). Cancellation can lower degree but cannot increase it. Any normalized rational function whose reduced numerator or denominator degree exceeds the applicable coordinate bound is unreachable in this restricted grammar.

More generally, if every rational primitive has at most \(m\) scalar input entries and numerator/denominator total degree at most \(d\), and the current entries have numerator/denominator degree at most \(D\), substituting and clearing denominators gives degree at most \(mdD\). Induction gives the conservative bound \(D_k\le (md)^kD_0\). This is a sufficient obstruction bound; it is not asserted to be sharp.

The degree of an algebraic output is bounded by \(2^r\), where \(r\) counts quadratic adjunction nodes needed in a topological evaluation, not merely the depth. Independent quadratic nodes in different predecessor branches can contribute independent extensions. With maximum fan-in \(a\), a single output of depth \(k\) has at most \(1+a+\cdots+a^k\) nodes in its fully unfolded dependency tree, giving a depth-derived bound on \(r\). With unbounded fan-in, bounded depth alone supplies no such bound.

## 7. Degeneracy and all-strata validity

**Theorem 14 (generic validity is insufficient).** A DAG verified only on the complement of its denominator, discriminant, or leading-coefficient zero sets need not be a valid construction on the stated parameter domain, even if its simplified output formula extends there.

**Proof by exact examples.**

1. Let \(L:y=0\) and \(M_t:y=tx+1\). For \(t\ne0\), their affine meet is \((-1/t,0)\). At \(t=0\), the equations are \(y=0\) and \(y=1\); no affine intersection exists. Thus the all-real-parameter existence claim is false, with exact counter-instance \(t=0\). Restricting the premise to \(t\ne0\) makes this meet legal. A projective policy gives the different result \([-1:0:t]\), including a point at infinity when \(t=0\).

2. Let \(L:y=0\) and \(N_t:y=tx\). The meet formula gives \((0/t,0)\) for \(t\ne0\), which simplifies to the origin. At \(t=0\), the input lines coincide and the native unique-meet operation is illegal. Cancelling the expression does not legalize that node. Nevertheless the target “there exists a point on both lines” is true on every stratum and has the alternative construction that returns the premise origin. Constructor legality and target truth are different questions.

3. Two unit circles with centers \((0,0)\) and \((d,0)\), for \(d>0\), have \(x=d/2\) and \(y^2=1-d^2/4\). There are two real branches when \(0<d<2\), one coalesced branch when \(d=2\), and no real branch when \(d>2\). At \(d=0\), the circles coincide and the radical-axis step degenerates. A certificate using only the open two-root case omits three distinct behaviors.

4. If \(A=B\), `join(A,B)` is illegal. The total witness relation consisting of collinearity, perpendicularity to \(B-A\), and \(q(P-H)\le q(P-A)\) can still be satisfied by \(H=A\). A guarded construction uses \(H=A\) when \(A=B\) and the ordinary perpendicular foot otherwise. Thus an exact case split can repair a construction when the target itself remains true.

Each example has an exact rational degenerate instance. \(\square\)

A complete certificate must retain the guards of every executed node, even when later algebraic cancellation removes their denominators from an output. Polynomial sign conditions are evaluated on all relevant cells, including zero-dimensional and positive-codimension sections. Root-count certificates must handle leading-coefficient vanishing, repeated roots, and identically zero specialized polynomials; checking the sign of a generic discriminant alone is insufficient. A finite-root operation must either reject a positive-dimensional intersection or use a separately declared total result type.

CAD offers one implementation of the first-order obligations (3)–(4). A correct CAD must establish the hypotheses under which lifted roots and signs are invariant; merely sampling a few points of a curved stratum is not a substitute. These facts underlie the exact decomposition algorithms of Collins and of Arnon–Collins–McCallum [Collins; ACM].

## 8. Exact minimal ambient-axiom supports

Fix a base model class \(\mathcal M\), premise domain \(\Omega\), and candidate axiom formulas \(\alpha_1,\ldots,\alpha_m\). For \(S\subseteq\{1,\ldots,m\}\), let

\[
\mathcal M_S=\{M\in\mathcal M:M\models\Omega\land\bigwedge_{i\in S}\alpha_i\}.
\]

Distinguish three predicates:

\[
\begin{aligned}
\mathsf{Claim}(S)&:\text{ the target is true in every model of }\mathcal M_S,\\
\mathsf{DAG}_D(S)&:\text{ the fixed DAG }D\text{ satisfies (3)–(4) in every such model},\\
\mathsf{Policy}_{k}(S)&:\exists D\text{ of permitted depth at most }k\text{ with }\mathsf{DAG}_D(S).
\end{aligned}
\]

These predicates need not coincide. A construction can require a nonzero denominator that another construction avoids. A theorem can be true without a witness expressible in the chosen bounded policy. A proof must state which of the three support classifications it reports.

For executable parameterizations, the distinction also applies to the premise signature itself. Write \(B_S=\Omega\land\bigwedge_{i\in S}\alpha_i\), and let \(W\) be the exact conjunction of premise well-formedness guards, including nonzero line/conic coefficients and defined premise or metric coefficients. The executable semantic-claim predicate is

\[
\mathsf{Claim}(S)\iff
\forall x\;[B_S(x)\land W(x)\Longrightarrow
\exists w\;(W_{\rm out}(w)\land R(x,w))],
\tag{9a}
\]

where \(W_{\rm out}\) gives only the declared output-type conditions. An invalid input record is excluded from the class of typed geometric instances; it is not an instance falsifying \(R\). In contrast, fixed-DAG and bounded-policy support require total premise parameterization on the entire raw base:

\[
\mathsf{DAG}_D(S)\Longrightarrow\forall x\;(B_S(x)\Longrightarrow W(x)),\qquad
\mathsf{Policy}_k(S)\Longrightarrow\forall x\;(B_S(x)\Longrightarrow W(x)).
\tag{9b}
\]

Their constructor totality and observations are then checked on that same raw base. Thus semantic-claim consistency means satisfiability of \(B_S\land W\), whereas fixed-DAG and bounded-policy consistency mean satisfiability of \(B_S\). These formulas coincide with the abstract typed-family definitions whenever the premise totality assumption holds under the axiom subset.

For example, let a declared line have coefficients \((t,0,0)\), let the raw domain be all real \(t\), and let the target be `true`. Its premise guard is \(W:t\ne0\). The semantic target is true on every well-formed instance, including with no ambient axiom. But a total proof for the raw family requires the candidate axiom \(t\ne0\). Hence the semantic claim has the empty support, while a fixed empty-output DAG and the bounded constructor policy require that axiom. A request that actually omits the axiom is rejected for its non-total premise family; the main task does not silently restrict its domain to \(W\).

For any one of these predicates \(V\), its inclusion-minimal supports are

\[
\operatorname{MinSupp}(V)=\{S:V(S)\text{ and there is no }T\subsetneq S\text{ with }V(T)\}.
\tag{9}
\]

Inconsistent ambient assumptions are reported separately. They may make a universal formula vacuously true, but they are not useful supports for a geometric construction. Either exclude them explicitly in the report or state that all subsets under comparison have nonempty model classes. This qualification is needed if monotonicity is used.

**Theorem 15 (complete support classification).** If each \(V(S)\) can be decided exactly, enumerating all \(2^m\) subsets and retaining precisely the sets satisfying (9) computes all inclusion-minimal supports. For fixed semialgebraic DAGs, \(V=\mathsf{DAG}_D\) is decidable by (3)–(4). For a finite bounded constructor grammar, \(\mathsf{Policy}_k\) is decidable by finite disjunction over all candidates.

**Proof.** Every possible support is a subset of the finite index set and is examined. Exact decision classifies its validity; the proper-subset test is the definition of inclusion minimality. For a DAG, each validity obligation is first order over a real closed field. For a finite grammar, a finite existential search over valid DAGs is decidable by deciding each candidate. \(\square\)

### 8.1 Exact metric-sensitive example

Let the ambient metric be

\[
G_s=\begin{pmatrix}1&0\\0&s\end{pmatrix},
\]

and take \(A=(0,0)\), \(B=(1,1)\), \(P=(0,1)\), as in the executable ambient probe. Use the candidate ambient axioms

\[
\alpha_+=s>0,\qquad \alpha_{\ne0}=1+s\ne0.
\]

The depth-two construction \(H=\mathsf{project}_{G_s}(P,\mathsf{join}(A,B))\) is legal when \(1+s\ne0\) and gives

\[
H=\left(\frac{s}{1+s},\frac{s}{1+s}\right),\qquad
q_{G_s}(P-H)=\frac{s}{1+s},\qquad
q_{G_s}(H-A)=\frac{s^2}{1+s},\qquad q_{G_s}(P-A)=s.
\]

The target binds this unique foot, requires its residual quadrance to be nonnegative, and requires the Pythagorean identity. The identity holds algebraically wherever the foot exists. The native nonnegativity readout is

\[
q_{G_s}(P-H)\ge0\quad\Longleftrightarrow\quad\frac{s}{1+s}\ge0.
\tag{10}
\]

The axiom \(\alpha_+\) makes the projection legal and proves (10). Neither the empty axiom set nor \(\{\alpha_{\ne0}\}\) suffices: the exact countermodel \(s=-1/2\) has a nondegenerate symmetric metric, a legal projection, and \(H=(-1,-1)\), with \(q_{G_s}(P-H)=1-\tfrac12\cdot4=-1\). The perpendicular foot is unique, so no alternative witness repairs this target. Hence the sole inclusion-minimal support amongst these candidate axioms is \(\{\alpha_+\}\) for both the fixed emitted DAG and the semantic claim. The superset with both axioms is valid but not minimal.

For an example falsifying the upper altitude inequality itself, take the same metric family, \(A=(0,0)\), \(B=(0,1)\), and \(P=(1,1)\). When \(s\ne0\), the foot is \(H=(0,1)\), and \(q(P-H)\le q(P-A)\) is exactly \(1\le1+s\). At \(s=-1\) it reads \(1\le0\). This supplements the executable nonnegative-residual probe.

Both calculations establish minimality relative to the candidate list and the diagonal metric model class. They do not assert that global positive definiteness is the logically weakest possible condition: for a general foot inequality the relevant direction's nonnegative squared norm may suffice. Likewise, a coordinate model that already assumes an affine plane cannot meaningfully test independence of the parallel postulate without enlarging the ambient model class.

## 9. Finite bounded search, completeness, and honest statuses

A fixed depth bound does not by itself make a grammar finite. If every rational number is a permitted affine coefficient, depth one already admits infinitely many distinct terms. An implementation can obtain a finite exhaustive search by declaring a finite coefficient palette or a coefficient bit bound, a maximum arity, finitely many primitive labels and branch labels, finitely many premises, and a finite observation template grammar. Any complete-exhaustion claim must include these restrictions in the reported policy.

**Theorem 16 (finite-grammar synthesis completeness).** Under those restrictions, the set of typed terms of depth at most \(k\) is finite. If candidate validity is exactly decidable, enumerating every such term tuple and every permitted branch program finds a valid construction whenever one exists in that grammar. If every candidate is rejected, it proves `NO_CONSTRUCTION_IN_POLICY` for that grammar.

**Proof.** At depth zero there are finitely many premise terms. Given finite sets at smaller depths, each primitive has finite arity, finite allowed literal parameters, and finitely many argument tuples; it therefore contributes finitely many new terms. Induction gives finiteness at every bounded depth. A finite target witness tuple and finite branch grammar preserve finiteness. Every permitted DAG unfolds to a term or term tuple of the same depth, and every such term can be stored as a DAG by identifying equal subterms. Exact checking of the finite enumeration is consequently sound and complete. \(\square\)

This theorem does not license discarding a partial term merely because its generic rational formula matches a previously seen term: they may have different legality domains. Nor may a search discard a construction with a larger axiom requirement if the current goal is to classify every axiom support without retaining enough alternative derivations to prove that no smaller support was lost. Any semantic deduplication must preserve the dimensions of validity relevant to the requested certificate.

**Lemma 16a (the implemented semantic congruence is safe).** Suppose two candidate terms have the same sort, the same exact rational coordinate expressions, the same ordered radical definitions, and the same complete ordered guard formulas with the same `roots_before` indices. They denote the same partial function on premise/ambient inputs. Either may replace the other as an argument of any permitted constructor without changing legality or output. Keeping the first, minimum-depth representative therefore preserves finite-search completeness, including axiom-support searches.

**Proof.** Fix the premise and ambient inputs. The first radical definitions and all guards preceding them are equal in the two records. Both evaluations either fail on the same guard or introduce the same unique nonnegative root. Induction through the ordered roots and guards gives equal legality domains and equal root values. Equal rational coordinate expressions then give identical output records wherever defined. In particular, equal line/conic coefficient records preserve encoding-sensitive quadratic labels; geometric zero-locus equality alone would not suffice.

Every parent constructor receives only its typed argument records and fixed policy literals. Equal partial argument functions have equal definedness domains and supply equal argument records there, so the parent's guards and output agree. This proves contextual equivalence by induction. Repeated square roots that become common dependencies after substitution remain harmless: each is the unique nonnegative root of the same radicand, so separate evaluation and one stored evaluation have equal values and legality.

The enumerator visits depths in increasing order. Replacing a term by its first equivalent representative cannot increase depth. By structural induction, every permitted original term has an equivalent enumerated term within the same depth bound. Equality of the complete guard data holds before selecting an axiom subset, so it preserves validity under every subset. Finally, filtering a witness term by top-level conjuncts involving only that witness cannot remove a solution: each such conjunct is necessary for the full target. The final enumeration of compatible witness tuples and full-target checking therefore remains complete. \(\square\)

The status meanings follow the logical distinctions above:

- `REJECTED_NON_TOTAL_PREMISES` requires an exact parameter instance satisfying the raw active domain and axioms at which a premise-signature guard fails. This rejects the supplied parameterization before construction search or candidate audit. It does not assert that the target theorem is false on well-formed geometric instances.
- `FALSE_CLAIM` requires a well-formed geometric instance satisfying the declared premise domain and intended full ambient assumptions that falsifies the target.
- `INSUFFICIENT_AMBIENT_AXIOMS` requires a well-formed geometric instance satisfying the active assumptions and premise domain that falsifies the claim; the report should identify the stronger intended setting under which the target is valid. A non-total premise parameterization receives the separate rejection above. If the status only concerns a particular partial DAG, it must instead say that construction legality is insufficient, not that the theorem is false.
- `REJECTED_POST_HOC_TAINT` describes an audited candidate that is not a term of the declared premise-only language. It is a certificate rejection, not a proof that the target is false or unreachable.
- `NO_CONSTRUCTION_IN_POLICY` requires either complete finite-grammar exhaustion or a proved invariant such as affine closure, equivariance, or a field obstruction.
- `INCONCLUSIVE` is required when a search budget, unsupported exact-decision fragment, or incomplete enumeration prevents either a construction or an impossibility proof.

`FALSE_CLAIM` and `INSUFFICIENT_AMBIENT_AXIOMS` can overlap as bare logical descriptions unless the system declares its intended full ambient theory and its status precedence. A countermodel under weakened assumptions is not automatically a counterexample under Euclidean assumptions. A failure of premise typing is neither kind of theorem countermodel.

## 10. Correspondence with the executable certificate semantics

Before solving or auditing a candidate, the implementation checks every premise-signature guard against the raw active base \(B_{\rm active}\). If any guard fails, it returns `REJECTED_NON_TOTAL_PREMISES` with the exact failed guard and counter-instance. It does not convert that guard into an unstated domain restriction, and it does not classify the target as false merely because a declared premise becomes ill-typed.

For instance, the line coefficient record \((t,0,0)\) does not denote an affine line at \(t=0\). Even the target `true` cannot repair this non-total premise family. On the valid instances \(t\ne0\), that target remains true. The status therefore reports a premise-totality failure. By contrast, the two lines in the degenerate-intersection probe remain valid lines at \(t=0\); their empty intersection is a genuine counterexample to that probe's existence claim.

### 10.1 Sequential guards prevent vacuous root verification

The implementation represents each genuinely needed square root by a new scalar \(r_i\) with graph relation

\[
r_i^2=d_i(x,r_1,\ldots,r_{i-1}),\qquad r_i\ge0.
\]

Before introducing this relation it records the guard \(d_i\ge0\). Every division records its nonzero-denominator guard before using the quotient, even if later rational simplification cancels that denominator. A guard is checked against the ambient premises and the graph relations of only the roots preceding it. It is not checked under a later, possibly impossible root relation.

**Theorem 17 (sequential totality).** If all these guard checks are valid, every parameter value satisfying the active premises has a unique tuple of root values and a legal value at every DAG node. If the native observation is valid under the final root graph, the emitted DAG proves the witness claim on the entire domain.

**Proof.** Fix the parameter value. Before the first root, every rational operation is defined by its already verified denominator guards. At root \(i\), assume the preceding roots exist uniquely and all preceding operations are legal. The guard check applies to this tuple and gives \(d_i\ge0\). A nonnegative real number has exactly one nonnegative square root, so the tuple extends uniquely. The next operations are then defined by their sequential guard checks. Induction reaches the end of the DAG. The final observation check applies to this legal root tuple and gives the target. This is a constructive proof of (3), followed by (4); it cannot become vacuous because of an unproved later root. \(\square\)

For a rational scalar \(p/q\), where \(q\ne0\) has been checked, equality to zero is equivalent to \(p=0\), and the sign of \(p/q\) equals the sign of \(pq\): their ratio is the positive number \(q^2\). This justifies the implementation's conversion of rational observations to polynomial sign conditions without assuming an unverified sign for \(q\).

The executable `line_conic` and `line_circle` primitives require a nonzero quadratic coefficient and a nonnegative discriminant. The separate `line_conic_linear` and `line_circle_linear` primitives require a zero quadratic coefficient and a nonzero linear coefficient. Neither primitive treats an identically zero specialized polynomial as a unique finite root. The `circle_circle` primitive uses the quadratic radical-axis case. Its degeneracies remain explicit guards. These are exact partial constructors, and a successful emitted DAG must be total on the requested domain.

The current executable policy enumerates globally total DAGs with fixed quadratic labels. It does not add an implicit conditional-selection constructor or automatically join different DAGs on different parameter cells. The general guarded-DAG theorem in Section 2 explains how such a policy extension would be verified. In the implemented policy, a domain restriction can gate an operation, and an incomplete generic candidate is rejected with an exact failed guard. Tangent strata are handled directly because the square-root graph permits discriminant zero.

### 10.2 Truth checking does not manufacture geometry

The existential meaning of the target is checked independently of expressibility by the constructor policy. Its quantified input domain is \(B_S\land W\), so premise well-formedness is an antecedent restriction; only output well-formedness and the target predicate belong to the existential conclusion. The semantic truth procedure can eliminate uniquely determined linear witness equations by exact Gaussian elimination. Every division used in that elimination has a regularity condition. A counterexample obtained on that regular region is valid because the linear equations force the substituted witness. A successful substituted witness proves existence. If the reduction does not decide the entire typed domain, quantified real algebraic decision handles the remaining cases, including singular strata.

Those algebraic witness expressions are never passed to the constructor enumerator as geometric values. The enumerator obtains every point, line, circle, and conic solely through `Context.construct` and its declared typed arguments. The target is used to test candidates. This distinction permits a true cubic target to be recognized as true while all allowed constructions fail.

The checker has its own certificate acceptance and finite-policy enumeration. The producer and checker use the same public constructor definitions and exact arithmetic/CAD kernel. Their independence therefore concerns search and acceptance, not two separately implemented foundations for real algebraic arithmetic. The trusted mathematical interface is explicit in `geometry.py`, `model.py`, and `exact.py`.

### 10.3 Executable probe correspondence

Every probe input declares premises, a finite constructor policy, and a target relation. No probe supplies an auxiliary constructor DAG.

| Probe | Exact mathematical fact checked |
|---|---|
| `01-projection-depth2` | The unique foot of Theorem 3 is synthesized at depth two. Its residual readout is \(1/(1+t^2)\); nonnegativity and Pythagoras hold on all real \(t\). |
| `02-projection-depth1-obstruction` | The same witness relation has no permitted depth-one point; Theorem 3 supplies a stronger structural proof. |
| `03-projection-depth3` | Without primitive projection, the join–perpendicular–meet construction has exact depth three by Theorem 4. |
| `04-pappus-depth2` | The specialized Pappus family in Theorem 7, with \(0<t<1\), is synthesized by the six joins and three cross-intersections needed by its target. |
| `05-pappus-depth1-obstruction` | Its required point \(X_{12}\) has second coordinate \(1/(1+t)\), excluding depth-one affine witnesses. |
| `06-equilateral-quadratic` | With baseline \((0,0),(1,0)\), the selected equilateral point is \((1/2,\sqrt3/2)\); this is Theorem 12 rescaled by \(1/2\). |
| `07-equilateral-linear-obstruction` | Rational constructors cannot create that irrational coordinate; Theorem 10 proves impossibility at every depth. |
| `08-degenerate-intersection-false` | The lines \(y=0\) and \(tx+y-1=0\) have no common affine point at \(t=0\). |
| `09-intersection-gated` | With the premise \(t\ne0\), their unique meet is \((1/t,0)\). |
| `10-ambient-positive` | The calculation in Section 8.1 proves the constructed residual nonnegative under `positive_metric`, and computes all four axiom subsets. |
| `11-ambient-indefinite` | With only \(1+s\ne0\), \(s=-1/2\) falsifies the required residual nonnegativity while the projection is legal. |
| `12-cubic-obstruction` | The real existential target \(u^3=2,u>0\) is true, but the complete finite quadratic grammar has no witness; Theorem 13 proves the stronger unbounded-depth obstruction. |
| `13-false-square` | The universal strict claim \(t^2>0\) is false at the exact value \(t=0\). |
| `14-tangent-stratum` | The line \(y=1\) meets the circle \(x^2+y^2=1+t\) at \(x=\pm\sqrt t\) for \(t\ge0\). The tangent stratum \(t=0\) gives one point and is included. |
| `15-reciprocal-incidence` | Theorem 6's point \((1,1/t)\) is synthesized by joins and a meet at depth two. |
| `16-reciprocal-affine-obstruction` | Exhausting the declared finite depth-one affine palette finds no such point; Lemma 5 and Theorem 6 prove impossibility for every rational affine palette and every depth. |
| `17-projection-incidence-obstruction` | The foot target from the projection probe has no incidence-only construction in the declared finite grammar; Corollary 9a proves the stronger all-depth obstruction under the stated unframed policy. |
| `18-audited-degenerate-gap` | Auditing the generic meet on the ungated domain rejects its denominator at the exact instance \(t=0\). |
| `19-audited-answer-channel` | An `oracle` operation is outside the premise-only constructor signature and is rejected as taint. |
| `20-search-budget` | A zero work budget gives `INCONCLUSIVE`, without a theorem or a nonconstructibility claim. |
| `21-renamed-projection` | Renaming parameters, premises, and witness identifiers preserves successful depth-two synthesis. |
| `22-affine-chart-projection` | Transporting the premises and metric by the affine chart below preserves the projection proof. |
| `23-affine-chart-quadratic` | The transported equilateral construction still uses an exact quadratic branch at depth two. |
| `24-non-total-premise-signature` | The line record \((t,0,0)\) fails its type guard at \(t=0\), independently of the true target. |
| `25-explicit-premise-gate` | Adding \(t\ne0\) makes that premise family total and permits the true target. |
| `26-audited-depth-violation` | A pure depth-two DAG audited under a depth-one policy is invalid construction, without an answer-channel violation. |
| `27-distinct-support-antichains` | The emitted DAG, semantic target, and bounded policy have three distinct minimal-support antichains, as described below. |

The Pappus target binds its three cross-intersections separately; a triple of the original collinear points does not satisfy those witness obligations. The projection target binds incidence and orthogonality separately; an arbitrary point with a nonnegative quadrance cannot replace the foot.

The affine-coordinate regression uses

\[
X'=MX+b,\qquad M=\begin{pmatrix}2&1\\1&1\end{pmatrix},\quad b=(3,-2),
\qquad G'=(M^{-1})^TM^{-1}=\begin{pmatrix}2&-3\\-3&5\end{pmatrix}.
\]

Direct multiplication gives \(M^TG'M=I\) and \(\det M=1\). Thus quadrances and dot products are preserved and oriented areas retain their sign. The transformed projection and equilateral targets express the same metric relations in another affine chart. With both quadratic labels allowed, the geometric pair of roots is preserved even if an encoding changes the label of an individual root. Renaming tests separately verify that parameter and premise identifiers do not drive a theorem-specific search path.

The executable reports fixed-DAG supports, semantic-claim supports, and bounded-policy supports separately, each with all \(2^m\) subset decisions and a separate consistency flag. The semantic table uses the well-formed base \(B_S\land W\); the fixed-DAG and bounded-policy tables require total premises over the raw base \(B_S\), as in (9a)–(9b). Their consistency flags therefore refer to those respective bases.

In probe 27, the only available outputs are the premise points \(A=(0,0)\) and \(B=(1,0)\). The target is

\[
W_2=0\quad\land\quad
\bigl[(W_1=0\land t\le1)\lor(W_1=1\land t\ge0)\bigr].
\]

The candidate axioms are `left`: \(t\le1\), and `right`: \(t\ge0\). The semantic target holds for every real \(t\): choose \(A\) for \(t\le1\), and \(B\) for \(t>1\). Hence its unique minimal support is the empty set. The emitted constant DAG \(W=A\) has minimal support \(\{\texttt{left}\}\). The bounded policy permits either constant DAG but no runtime conditional, so its two minimal supports are \(\{\texttt{left}\}\) and \(\{\texttt{right}\}\). With no axiom, neither constant DAG works globally. This proves directly why the three reported antichains must remain distinct.

For bounded-policy support, the emitted DAG establishes existence on any subset where it remains valid. A false semantic target establishes impossibility; failure of raw-base premise totality also rules out every total permitted DAG. Otherwise the implementation searches the finite policy for an alternative DAG, and a negative search entry requires exhaustion. If a declared search budget is exhausted before this classification completes, the overall result is `INCONCLUSIVE`; no partial list is presented as the complete minimum list. Its `minimal` field follows ordinary logical validity, including vacuity; `minimal_consistent` excludes inconsistent combinations according to the stated base for each table.

## 11. What the separation results establish

For policies without globally available frame constants or coordinate extraction/reinsertion, and for the permitted signature families used above, the cumulative families are strictly separated:

\[
\mathcal A\subsetneq\mathcal I\subsetneq\mathcal E\subsetneq\mathcal Q.
\]

The witnesses are, respectively, the reciprocal cross-intersection of Theorem 6, the unframed perpendicular foot of Theorem 9, and the equilateral point of Theorem 12. These are separations across the admitted class of premise signatures. They are not assertions that every fixed premise signature induces strictness at every inclusion.

Theorem 3 provides a minimum-depth-two metric witness; Theorem 4 gives minimum depth three when projection is expanded; Theorem 7 supplies a depth-two incidence theorem with a nontrivial native collinearity observation; Theorem 12 supplies a quadratic branch. Theorem 14 proves the need to handle all strata. Theorem 15 lifts exact support classification to DAGs. Theorems 10–13 and the degree and equivariance arguments give independently checkable impossibility certificates.

The following unrestricted readings of the assignment cannot be true:

1. A depth lower bound for a bare true scalar inequality under arbitrary observation bridges.
2. An incidence/Euclidean field-degree separation when both operation families preserve the same rational field.
3. Strict incidence/Euclidean separation for every supplied canonical frame and unrestricted finite depth.
4. A cubic obstruction after admitting arbitrary conic–conic intersection.
5. Finite exhaustive bounded-depth search with an infinite literal or coefficient alphabet, solely because the depth is bounded.
6. Full ambient-axiom independence claims beyond the expressly quantified model class.

The corrected statements above satisfy the mathematically meaningful versions while specifying exactly where each lower bound applies.

## Primary references

The proofs of the particular witnesses above are self-contained. The following primary sources support the general decision and constructibility results invoked:

- **[Wantzel]** L. Wantzel, *Recherches sur les moyens de reconnaître si un Problème de Géométrie peut se résoudre avec la règle et le compas*, Journal de Mathématiques Pures et Appliquées, series 1, volume 2 (1837), pp. 366–372. [Article](https://www.numdam.org/item/JMPA_1837_1_2__366_0/) · [Original PDF](https://www.numdam.org/item/JMPA_1837_1_2__366_0.pdf).
- **[Tarski]** Alfred Tarski, *A Decision Method for Elementary Algebra and Geometry*, second edition (1951); original work reprinted in *Quantifier Elimination and Cylindrical Algebraic Decomposition* (1998), pp. 24–84. [Original work, reprinted](https://doi.org/10.1007/978-3-7091-9459-1_3).
- **[Collins]** George E. Collins, *Quantifier elimination for real closed fields by cylindrical algebraic decomposition*, Lecture Notes in Computer Science 33 (1975), pp. 134–183. [Paper](https://doi.org/10.1007/3-540-07407-4_17).
- **[ACM]** Dennis S. Arnon, George E. Collins, Scott McCallum, *Cylindrical Algebraic Decomposition I: The Basic Algorithm*, SIAM Journal on Computing. [Paper](https://doi.org/10.1137/0213054).
