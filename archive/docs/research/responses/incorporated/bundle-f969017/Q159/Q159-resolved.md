# Q159 · Discovering the relation that makes a graphical inference reusable

## Result and scope

**The request is resolved for explicit classes of modular, real affine, and static affine sources.** The construction derives an auxiliary relation from the native operations, uses a failed inference to select which relation to expose, and proves that the selected relation survives every permitted reuse. It also produces precise failures: an actual execution refuting the claim, or a countermodel showing that a declared assertion language cannot repair the inference. These are different outputs.

The common consequential step is **compute a source-generated stable span, find its annihilating equations, and close any selected equations under every pullback before displaying them**. For cyclic translations the span is a module and its calculation reduces to a gcd. For real transformations the same calculation finds polynomial coefficients. For static affine constructions, eliminating the independently variable source quantities finds the relations among the constructed quantities. The translators supply native substitutions, not parity, squared norm, an alternating midpoint sum, or a proof graph.

The result reuses established symbolic invariant synthesis. Linear-span propagation and bounded-degree polynomial lifting are covered by Müller-Olm and Seidl [1,2]; abstract fixed-point computation is an established framework [3]. The contribution here is the complete source-to-assertion-to-visible-use construction, its use obligations, and its limits. No asymptotic advantage over an equally prepared symbolic proof is claimed.

The deliverables are this note, `Q159-figures.html`, the standard-library Python producer `q159_core.py`, two independent checkers, native JSON inputs, generated certificates, and three executed test transcripts. Run instructions are in §11.

### What is supplied, and what is derived

| Supplied by the subject or designer | Derived by the construction |
|---|---|
| State variables with exact identities; initial conditions; native operations with their full domains | Action matrices obtained by substitution |
| Original judgment; a partial reading or failed step, if available | Equations separating misleading predecessors from possible executions |
| A feature grammar, such as all monomials of degree at most two | The coefficients of the auxiliary equation and the additional equations needed for its reuse |
| A graphical grammar: named directed differences, congruence labels, and quadratic level sets with exact annotations | Which quantities a mark references, its coefficients, its relation type, and its proof dependencies |
| A goal-proof checker, or an exact real-algebraic decision procedure when general semialgebraic goals are requested | Initialization, preservation, goal and source-readback certificates |

These choices are substantive. A degree bound is not inferred from an arbitrary mathematical subject. One may try degrees 1, 2, …, but that search has no general stopping guarantee. For the rotation control we compare degrees 1 and 2; the negative degree-one result is itself checked. The executable receives the degree explicitly. The basic arithmetic and drawing primitives are resources. The sufficient equation and decomposition into reusable obligations are not supplied.

All real operations below are **unguarded and total**. A guarded program must retain its guards; applying this unguarded analysis after dropping a guard is only an overapproximation, and the exactness theorem no longer follows. The executable accepts rational affine maps, including the explicitly described rational parameter families. It does not claim to decide arbitrary mathematics or implement arbitrary quantifier elimination.

## 1. The constructive principle

### 1.1 Native substitutions determine the search

Let states be $x\in\mathbb R^n$, initially in a nonempty finite set $I\subseteq\mathbb Q^n$. Choose a column of rational polynomial features

\[
\phi(x)=(\phi_1(x),\ldots,\phi_N(x))^{\mathsf T},
\]

including the constant 1. The exact input contract is:

1. Substitution into each native operation $T_u$ derives a matrix $M(u)$ such that $\phi(T_u x)=M(u)\phi(x)$ identically.
2. One can compute rational matrices $M_1,\ldots,M_K$ with
   \[
   \operatorname{span}_{\mathbb R}\{M(u):u\text{ legal}\}
   =\operatorname{span}_{\mathbb R}\{M_1,\ldots,M_K\}.
   \tag{1}
   \]

For rational affine operations, all monomials of total degree at most $d$ work, with $N=\binom{n+d}{d}$. Their coefficients are obtained by multiplying the substituted affine expressions. No invariant is needed for this translation.

The implemented parameter family has

\[
T_t(x)=\frac{A(t)x+b(t)}{q(t)},\qquad t\in\mathbb R,
\]

where $A,b,q$ have rational coefficients. The executable verifies $q(0)>0$, all odd-degree coefficients zero, and all even-degree coefficients nonnegative. Hence $q(t)>0$ for every real $t$. This sufficient denominator test is deliberately narrower than all nonvanishing polynomials.

For degree-$d$ features, expansion gives

\[
q(t)^d\phi(T_t x)=N(t)\phi(x),\qquad N(t)=\sum_{j=0}^{D}t^jN_j.
\tag{2}
\]

The $N_j$ give (1). One inclusion follows from (2). For the other, evaluate at $D+1$ distinct rational parameters. Multiplication by the nonzero $q(t)^d$ and inversion of the Vandermonde matrix express each $N_j$ as a linear combination of actual lift matrices. This is an exact polynomial calculation, not approximate sampling. For a restricted parameter set the argument must be redone; silently using all real parameters would change the subject.

The $N_j$ are algebraic generators of a matrix span. They are **not native operations**, and a product of them is not advertised as an executable history.

### 1.2 Stable span and all equations in the chosen language

Compute

\[
W_0=\operatorname{span}\{\phi(a):a\in I\},\qquad
W_{i+1}=W_i+\sum_{j=1}^K M_jW_i.
\tag{3}
\]

Stop when the dimension stops increasing. There are at most $N-\dim W_0$ strict increases. Let $W$ be the result and let the rows of $H$ form a basis of its annihilator:

\[
H\phi(x)=0. \tag{4}
\]

**Theorem 1.** If $R$ is the actual reachable set, then

\[
W=\operatorname{span}\{\phi(r):r\in R\}.
\tag{5}
\]

Consequently (4) generates exactly all linear equations in the selected features that hold on every reachable state. With the monomial grammar, these are all valid polynomial equations of degree at most $d$.

**Proof.** Equation (1) and stability put every native successor of a vector in $W$ back in $W$. Induction on the length of a native execution therefore gives the right side of (5) as a subspace of $W$. Conversely, the span of reachable feature values includes $W_0$. It is stable under every native lift because the successor of a reachable state is reachable. By (1) it is stable under every $M_j$, so minimality of (3) gives the reverse inclusion. An equation $h\phi=0$ is true throughout $R$ exactly when $h$ annihilates this span. ∎

This is stronger than looking only for a globally conserved expression $hM_j=h$. For example $x\mapsto2x$, starting at 0, has the invariant $x=0$, although the nonzero expression $x$ is not globally conserved. Equation (3) finds that invariant.

### 1.3 The certificate supports arbitrary later operations

Compute coefficient matrices $C_j$ with

\[
HM_j=C_jH. \tag{6}
\]

They exist: each row of $HM_j$ annihilates $W$. A checker verifies the native substitution identities, $H\phi(a)=0$ for every initial state, and every equality (6). If a reader later selects $u$, then $M(u)=\sum_j\alpha_j(u)M_j$, and

\[
H\phi(T_u x)=\left(\sum_j\alpha_j(u)C_j\right)H\phi(x)=0.
\tag{7}
\]

The reader can apply (7) to a continuation chosen after construction. No pre-enumeration of that continuation is needed. Repeating (7) warrants arbitrary finite native words.

A displayed subset of the rows of $H$ need not be inductive by itself. If the mark carries rows $U$, its certificate must establish $UM_j=D_jU$ for every action. Close a proposed row under all pullbacks $h\mapsto hM_j$ until its span stabilizes. This computes the equations its second and later uses require.

### 1.4 How the actual failed inference selects the mark

Suppose the available reading is the original safety judgment $P(x)$, and an attempted step supplies

\[
P(s),\qquad\neg P(T_u s).
\]

Evaluate $H\phi(s)$. A nonzero entry identifies a source-valid relation that excludes this misleading predecessor. If every entry is zero, **no true equation in the declared language excludes it**.

A complete goal-directed procedure maintains a pullback-closed row space $U\subseteq\operatorname{row}(H)$, initially zero:

1. Check the target on the initial states; a failure is an actual zero-step counterexample.
2. Search for $x,u$ satisfying $P(x)\land U\phi(x)=0\land\neg P(T_u x)$.
3. If none exists, $J=P\land(U\phi=0)$ has initiation, preservation and implication of the original goal.
4. Otherwise choose a row of $H$ that is nonzero at $\phi(x)$, add it to $U$, and close under every pullback.
5. If no such row exists, return this failed step as an obstruction to **equality strengthening in this language**, not as an actual execution.

Each successful addition increases the dimension of $U$: the current countermodel satisfies all old rows but not the new row. There are at most $\operatorname{rank}(H)$ additions. A canonical row order makes selection deterministic. The resulting mark need not have minimum size.

For rational semialgebraic $P$, Step 2 is a decidable existential real-algebraic query after clearing the known positive denominators; exact real-algebraic decision procedures are a declared resource [6]. They decide this finite formula, not unbounded reachability. Their time and their proof certificates must be charged. The executable here implements exact relation discovery, separation of supplied failed predecessors, and the elementary family-specific certificates below; it does not purport to include that general decision engine.

**Theorem 2, exact boundary.** Assume $P$ holds initially. Some conjunction $E$ of equations in the feature language makes $P\land E$ true at every initial state and preserved by every native operation if and only if

\[
P(x)\land H\phi(x)=0\ \Longrightarrow\ P(T_u x)
\tag{8}
\]

holds for every native operation. Indeed, initialization and preservation of $P\land E$ imply that every equation in $E$ is true on reachable states; by Theorem 1, $H\phi=0\Rightarrow E$. Any predecessor in (8) satisfies $P\land E$, so its successor satisfies $P$. Conversely, (4) is already inductive, so (8) proves that $P\land(H\phi=0)$ is inductive. ∎

For the more restrictive format in which the equations alone must imply the goal, the exact test is $H\phi=0\Rightarrow P$. These two tests must not be confused.

## 2. What the figure asserts and what the reader checks

A mark is attached to **named source expressions**, not to an unexplained colour or coincident pixel positions. Its record consists of the source variable IDs, exact rational coefficients, the equation it denotes, its initialization and pullback certificates, and a goal inference. The figure exposes the terms used in that inference. The JSON certificate records all coefficients needed to audit it.

The graphical grammar has three relevant constructions:

* A congruence mark names the starting residue, period, modulus and each permitted increment. A step remains on the marked residue class because the increment and any modular wrap are multiples of the period.
* A positive quadratic equation is drawn as a level ellipse with named coordinate axes and an exact completed-square annotation. Its projection bound follows because the other squared term is nonnegative. A relation such as $y=x^2$ is drawn as a parabola or as an equality between $y$ and a square area. The equation warrants the mark; approximate drawing coordinates do not establish it.
* An affine vector relation is drawn with directed arrows and exact endpoint IDs. Equal arrows refer to an established equality of displacement vectors. A badge such as $(P_2-P_0)/2$ can be expanded back to those two source IDs and their exact coordinates.

This is a rendering prescription: select the relation type from the synthesized coefficients. The HTML implements its modular, planar quadratic, and midpoint example families; it is not a general renderer for every polynomial row. It may use exact rational $LDL^{\mathsf T}$ decomposition to expose nonnegative quadratic terms. It does not infer an equation from how the plotted curve happens to look. These are annotated graphical proofs; no claim of an intrinsically geometric or annotation-free calculus is made.

Adding a proved mark does not add a premise to the mathematical claim. It records a consequence of the original source. Imposing an unproved mark as a restriction on legal states or operations would define a different subject and requires a separate claim. The changed-source tests below keep this distinction explicit.

## 3. Cyclic translations: the first control and its transferable warrant

### 3.1 Derivation from the increments

The native source is $\mathbb Z/m\mathbb Z$, initial residue $a$, and any finite list of everywhere-enabled increments $s_1,\ldots,s_k\in\mathbb Z$. Choose homogeneous features

\[
\phi(x)=\binom1x,\qquad
M_s=\begin{pmatrix}1&0\\s&1\end{pmatrix}
\]

over $\mathbb Z/m\mathbb Z$. The source-generated stable module is generated by

\[
(1,a),\ (0,s_1),\ldots,(0,s_k).
\]

Its displacement ideal is generated by

\[
g=\gcd(m,s_1,\ldots,s_k).
\]

Its annihilating condition on $(1,x)$ is

\[
\frac m g(x-a)=0\pmod m,
\quad\text{equivalently}\quad x\equiv a\pmod g. \tag{9}
\]

Here is the elementary justification, avoiding any general assumption about duality over rings. An annihilating row has $c_0=-c_1a\pmod m$ and $c_1s_i=0\pmod m$. Bézout's identity for $m,s_i$ makes these conditions equivalent to $c_1g=0\pmod m$, hence to $c_1$ being a multiple of $m/g$. Thus (9) generates all such conditions.

### 3.2 Proof, and actual counterexamples when the target is reachable

Initialization of (9) is immediate. If $x'=x+s_i-qm$, then

\[
x'-a=(x-a)+s_i-qm
\]

is divisible by $g$ whenever $x-a$ is. A forbidden residue $b$ is excluded when $g\nmid(b-a)$.

This class permits an exact converse. Compute integers $u_0,u_1,\ldots,u_k$ with

\[
u_0m+\sum_i u_is_i=g. \tag{10}
\]

If $b-a=tg$, set $c_i=(tu_i)\bmod m\in\{0,\ldots,m-1\}$. Executing increment $s_i$ exactly $c_i$ times gives endpoint $b\pmod m$. The nonnegative counts are a compressed legal word: there are no guards and the increments commute. Thus

\[
R=\{x:x\equiv a\pmod g\}. \tag{11}
\]

For the requested control $m=8,a=0,s_i\in\{2,-2\}$, the derived period is 2. The weak claim $x\ne7$ admits $5\to7$, while (9) excludes 5. Starting at 0, both increments preserve the even class, and 7 is not even. Adding a legal increment 1 changes $g$ to 1 and gives the actual trace

\[
0\xrightarrow{-2}6\xrightarrow{+1}7.
\]

Changing the modulus to 9 also gives $g=1$; repeated $+2$ reaches every residue. Changing to modulus 18, start 5 and increments 6 and 9 gives $g=3$, so the reusable relation is $x\equiv2\pmod3$. These outputs are calculated from the changed source.

### 3.3 A locally successful repair that fails at its second use

In the original modulo-eight source let

\[
J=\{0,2,3,4,6\}=\{x:x\notin\{1,5,7\}\}.
\]

All three assertions $J(0)$, $J\Rightarrow x\ne7$, and

\[
J(x)\land x'=x\pm2\ \Longrightarrow\ x'\ne7
\]

are true: the only possible predecessors of 7 are 1 and 5. Nevertheless $3\to5$ does not preserve $J$. The second step $5\to7$ is no longer licensed by it. The path $3\to5\to7$ refutes the proposed reusable inference, **not** the original claim, because 3 is unreachable from 0. Closing all uses derives the even class instead of merely deleting immediate predecessors of 7.

A separate operation-dependency test uses modulus 12 and increments 4 and 6. The assertion $x\equiv0\pmod4$ proves initialization, exclusion of 1 and preservation under $+4$, but $0\xrightarrow{+6}6$ refutes its other preservation obligation. Joint closure derives modulus 2.

### 3.4 A choice between marks

Within congruence marks $x\equiv a\pmod h$ with $h\mid m$, validity is equivalent to $h\mid s_i$ for every $i$, hence $h\mid g$. Such a mark excludes $b$ exactly when $h\nmid(b-a)$.

For modulus 12, start 0 and increment 6, modulo 2 and modulo 3 both prove exclusion of 1. They support different later queries: modulo 2 excludes 3 but cannot exclude 2; modulo 3 excludes 2 but cannot exclude 3. Modulo 6 answers every later exclusion query exactly. The strongest mark is not necessary for the first target. Its necessity is relative to the interface requiring exact answers to all later membership questions from the admitted residue class.

The figure can be prepared before a reader supplies a new native word or forbidden residue. The reader recovers $m,a,s_i,g$, checks divisibility or (10), and applies the same calculation. An exhaustive drawing instead needs one node per residue visited and explicit transitions. Formula (11) is also an exact symbolic orbit description; the graphical construction has no advantage over that symbolic description.

## 4. All rotations, changed metrics, and actual failure

### 4.1 Derive the quadratic rather than name it

The native operation family is

\[
R(t)=\frac1{1+t^2}
\begin{pmatrix}1-t^2&-2t\\2t&1-t^2\end{pmatrix},
\quad t\in\mathbb R,
\]

together with $-I$. Every origin rotation occurs: for a rotation with cosine $c\ne-1$, set $t=s/(1+c)$; the case $c=-1$ is $-I$. Start at $(1,0)$, with target $x\le1$.

Degree one gives no nonzero equation. Degree two uses

\[
\phi=(1,x,y,x^2,xy,y^2)^{\mathsf T}.
\]

Substitution gives (2) with denominator $(1+t^2)^2$ and numerator degree four. Stable-span calculation has rank five, and its annihilator is generated by

\[
(-1,0,0,1,0,1).
\]

The discovered relation is therefore

\[
x^2+y^2=1. \tag{12}
\]

One can inspect the rank without trusting the program. A quadratic vanishing at the four reachable points $(1,0),(-1,0),(0,1),(0,-1)$ has no linear terms and has equal coefficients of $x^2$ and $y^2$, opposite to its constant term. Vanishing also at the reachable point $(3/5,4/5)$ forces its $xy$ coefficient to zero. Thus only multiples of (12), written with zero right side, remain. The first three of those points already rule out a nonzero affine equation.

The six-feature JSON certificate permits direct inspection of the source matrices, five coefficient matrices, accepted span generators and pullback identities. The $-I$ operation is also supplied and checked explicitly.

The weak half-plane admits $(0,2)$. Taking $t=-1$ sends this state to $(2,0)$. Relation (12) excludes that predecessor. Its proof is:

* **Start:** $1^2+0^2=1$.
* **Preservation:** expansion of the two native coordinate numerators gives
  \[
  ((1-t^2)x-2ty)^2+(2tx+(1-t^2)y)^2=(1+t^2)^2(x^2+y^2).
  \]
  The exceptional operation $-I$ also preserves the sum.
* **Goal:** $y^2\ge0$ gives $x^2\le1$; if $x>1$, then $x^2>1$, a contradiction.

The figure makes the missing step visible: the point must remain on the marked circle, whose horizontal projection ends at 1. A reader selects a fresh $t$ after construction, identifies the actual coordinates and operation, uses preservation, and obtains another instance of $x\le1$. The HTML uses exact rational arithmetic for entered parameters. The proof covers real parameters too.

For a direction $w=(a,b)$ selected later,

\[
(ax+by)^2+(-bx+ay)^2=(a^2+b^2)(x^2+y^2)=a^2+b^2,
\]

so $w\cdot(x,y)\le\sqrt{a^2+b^2}$. The bound is a consequence of the stored relation, not a newly supplied invariant.

### 4.2 Changes to the actual source change the answer

Supply the following matrices directly, without a metric or change-of-coordinates matrix:

| Native family, with denominator $1+t^2$, plus $-I$ | Initial state | Synthesized equation | Licensed bound |
|---|---|---|---|
| $\begin{pmatrix}1-t^2&-4t\\t&1-t^2\end{pmatrix}$ | $(2,0)$ | $x^2+4y^2=4$ | $x\le2$ |
| $\begin{pmatrix}1+t-t^2&-5t\\t&1-t-t^2\end{pmatrix}$ | $(2,0)$ | $x^2-2xy+5y^2=4$ | $x\le\sqrt5<3$ |

In the first case a legal parameter $t=1$ sends $(2,0)$ to $(0,1)$, so Euclidean squared norm is not preserved. The second equation yields

\[
\frac45x^2+5\left(y-\frac{x}{5}\right)^2=4,
\]

hence $x^2\le5$. Carrying forward the earlier claim $x\le2$ would be wrong: $t=1/4$ gives $(38/17,8/17)$. The claim $x\le3$ is valid and the implemented rational bound checker proves it.

For any derived positive definite equation $(x-c)^{\mathsf T}Q(x-c)=r^2$, a fresh rational linear bound $w^{\mathsf T}x\le b$ is certified by

\[
Q\succ0,\quad b-w^{\mathsf T}c\ge0,\quad
(b-w^{\mathsf T}c)^2\ge r^2w^{\mathsf T}Q^{-1}w. \tag{13}
\]

An exact $LDL^{\mathsf T}$ factorization checks positivity. To prove (13), expand the nonnegative quadratic of $z-\lambda Q^{-1}w$, where $z=x-c$, and minimize in $\lambda$. This gives
$(w^{\mathsf T}z)^2\le(z^{\mathsf T}Qz)(w^{\mathsf T}Q^{-1}w)$. The zero direction is immediate. For $r>0$, equality is attained at a scalar multiple of $Q^{-1}w$, so (13) is exact for the full ellipse. It need not be necessary for a smaller reachable subset.

Finally, adding dilation by two to the original source gives the actual one-step counterexample $(1,0)\to(2,0)$. The old polynomial transforms as

\[
(x^2+y^2-1)\circ D=4(x^2+y^2-1)+3,
\]

so it cannot pass preservation. The computed degree-two feature span becomes full. The actual trace, rather than absence of an invariant, establishes falsity.

### 4.3 Candidate marks and the visible gain

The half-plane $x\le1$ warrants the present bound but not its preservation by all rotations. The disk $x^2+y^2\le1$ warrants every future rotated bound; the circle equality additionally warrants exact radius one. Neither exact radius nor parity is intrinsically necessary in all graphical languages: a previously proved global theorem could support a single “safe” label. Necessity here concerns the specified features and reuse interface.

The gain is a **new licensed visible inference** relative to the partial half-plane reading. It is not an empirical claim that a human reads the diagram faster than the algebra. The executable adds any row used by a successful bound certificate to the displayed selection and closes its pullbacks; it does not attribute a full-basis proof to an insufficient smaller selection.

## 5. A non-orbit example and a sharp language limit

Supply the native affine accumulator

\[
F_b(x,y)=(x+1,y+2x+b),\qquad (x_0,y_0)=(0,0),\qquad b\in\mathbb Q.
\]

The target is $y\ge0$. The same six-feature calculation derives

\[
h_b=y-x^2-(b-1)x=0. \tag{14}
\]

The lift is

\[
M_b=\begin{pmatrix}
1&0&0&0&0&0\\
1&1&0&0&0&0\\
b&2&1&0&0&0\\
1&2&0&1&0&0\\
b&b+2&1&2&1&0\\
b^2&4b&2b&4&4&1
\end{pmatrix}.
\]

Direct substitution gives $h_b\circ F_b=h_b$. Starting at zero gives $h_b=0$. For $b=1$, (14) is $y=x^2$, which implies the goal. The weak hypothesis $y\ge0$ admits $(-1,0)\to(0,-1)$, and the equation excludes that predecessor. The exact reachable states are $(n,n^2)$, $n\in\mathbb N$, while (14) admits every point on a real parabola. The relation is therefore not a labelling of the exact orbit.

For $b=0$, the actual orbit is $(n,n(n-1))$, so the goal is still true. However

\[
\left(-\frac12,\frac34\right)
\xrightarrow{F_0}
\left(\frac12,-\frac14\right) \tag{15}
\]

starts in the visible goal and on the synthesized parabola, then violates the goal. This is a genuine limit of the assertion language, at **every polynomial degree**.

**Proof of the limit.** If a polynomial $p(x,y)$ vanishes at every reachable $(n,n(n-1))$, the polynomial $p(X,X(X-1))$ has infinitely many roots. It is identically zero. Thus every source-valid polynomial equality holds at the predecessor in (15). No conjunction of such equalities can remove that failed step, even when the original target remains in the induction hypothesis. Theorem 2 therefore rules out every repair using only polynomial equations. ∎

The claim is repaired by the inequality assertion $x\ge0\land y\ge0$: it holds initially and $x'=x+1\ge0, y'=y+2x\ge0$. This is derived from the original source, not imposed on the legal subject. For $b<0$, there is instead the genuine first-step counterexample $(0,0)\to(1,b)$. More generally the goal is true exactly when $b\ge0$, since

\[
y_n=n(n-1)+bn.
\]

Thus the changed case distinguishes a different successful relation, insufficiency of an equality language, a successful inequality repair, and falsity of a modified claim. Linear inequalities $x\ge0,y\ge0$ also prove the $b=1$ case. Degree two is a choice for discovering the explanatory equality, not a necessary degree for all proofs.

### A dependency between synthesized rows

Start at $(0,0)$, allow $F(x,y)=(x,1-y)$ and $S(x,y)=(y,x)$, and target $x\le1$. The row $p_x=x^2-x=0$ proves initiation and the goal and is preserved by $F$. It is not preserved by $S$: $(0,2)\to(2,0)$. Synthesis derives $p_x=0,p_y=y^2-y=0$, with

| Pullback | $F$ | $S$ |
|---|---|---|
| $p_x$ | $p_x$ | $p_y$ |
| $p_y$ | $p_y$ | $p_x$ |

Closing the row selected by a failed inference therefore adds the other row. This is a transfer of the same “all uses” step that repaired the modular example.

## 6. Static construction: midpoint cycles and source identities

### 6.1 Eliminate the freely variable source quantities

For a static source $y=Az+b$, with independently variable $z\in\mathbb R^p$ and rational $A,b$, a proposed affine relation $h_0+h^{\mathsf T}y=0$ is universally valid exactly when

\[
h^{\mathsf T}A=0,\qquad h_0+h^{\mathsf T}b=0. \tag{16}
\]

These equations are solved for the unknown coefficients $h_0,h$. Equivalently, annihilate the source feature vectors $(1,b)$ and $(0,A_{:j})$. This is the static instance of the source-span calculation, with no temporal operations.

The derived equations define exactly $b+\operatorname{im}A$. If a misleading assignment is outside this affine image, a derived equation separates it. If it is in the image and violates the target, solving $Az=y-b$ yields an actual source counterexample. This static exactness is stronger than merely excluding one proposed assignment.

### 6.2 A growing independently specified family

Take independently named points $P_0,\ldots,P_{n-1}\in\mathbb R^d$, $n\ge3$, and the native construction

\[
M_i=(P_i+P_{i+1})/2,
\]

with cyclic indices. No distinctness, convexity or nondegeneracy premise is imposed. For $n=4$, the target is $\lVert M_1-M_0\rVert=\lVert M_2-M_3\rVert$. The stronger directed-vector relation and its source diagonal are withheld.

Insert unknown coefficients into $\sum_i\lambda_iM_i=0$. Coefficient collection at each independently variable $P_i$ gives

\[
\lambda_i+\lambda_{i-1}=0. \tag{17}
\]

The construction, rather than the translator, determines the solution:

* For even $n$, all relations are multiples of $M_0-M_1+\cdots-M_{n-1}=0$.
* For odd $n$, only the zero relation is possible.

This also proves the rank claims: the midpoint matrix has rank $n-1$ for even $n$ and rank $n$ for odd $n$. For odd $n$, every proposed midpoint assignment is realized by

\[
P_i=\sum_{j=0}^{n-1}(-1)^jM_{i+j}.
\]

Adding adjacent formulas cancels every term except $2M_i$. Hence no nontrivial universal restriction on midpoint positions alone exists for odd $n$, even outside linear equalities.

For even $n$, every nonzero universal midpoint-only linear relation has all $n$ coefficients nonzero. This is a precise minimum-support statement in that language. Permitting source-point expressions or another language changes the statement.

### 6.3 Why the quadrilateral mark proves the length judgment

For four points, the derived relation rearranges to

\[
M_1-M_0=M_2-M_3.
\]

Expanding the native midpoint definitions supplies the source readback:

\[
2(M_1-M_0)=P_2-P_0=2(M_2-M_3). \tag{18}
\]

The other opposite pair follows by cyclic relabelling: $2(M_2-M_1)=P_3-P_1=2(M_3-M_0)$. The two arrows $M_0\to M_1$ and $M_3\to M_2$ receive the same exact badge $(P_2-P_0)/2$. Equality of their displacement vectors implies equality of their lengths, the original judgment. The diagram visibly retains orientation and the two source endpoint IDs.

One displayed instance is

\[
P_0=(0,0),\ P_1=(1,3),\ P_2=(5,2),\ P_3=(4,-2).
\]

It gives $M_0=(1/2,3/2),M_1=(3,5/2),M_2=(9/2,0),M_3=(2,-1)$. Both arrows equal $(5/2,1)$, and doubling either recovers the referenced source difference $(5,2)$.

### 6.4 A fresh static use after the mark is constructed

Let the reader subsequently choose any affine map $G(z)=Bz+c$, including a singular map. Midpoint construction commutes with $G$, and (18) gives

\[
G(M_1)-G(M_0)=B(M_1-M_0)=B(M_2-M_3)=G(M_2)-G(M_3).
\tag{19}
\]

The transformed source points are a new legal instance, so (19) proves a new instance of the original equal-length judgment. The relation holds even when arrows vanish or distinct source points acquire equal coordinates.

The executed late choice $B=\begin{pmatrix}2&1\\1&3\end{pmatrix},c=(7,-2)$ gives two arrows $(6,11/2)$, each of squared length $265/4$. The HTML lets the reader choose other rational matrices and offsets after the mark is present.

An equal-length tick alone cannot license this reuse. The vectors $(1,0)$ and $(0,1)$ have equal lengths, while the later map $\operatorname{diag}(2,1)$ gives squared lengths 4 and 1. The stronger directed-vector mark therefore warrants a concrete visible inference unavailable from the weaker mark.

### 6.5 The identity requirement cannot be discharged locally twice

Two separate triangle arguments may correctly give

\[
v=(C-B)/2,\qquad w=(F-E)/2.
\]

They do not give $v=w$. For example take source differences $C-B=(2,0)$ and $F-E=(0,4)$; then $v=(1,0)$, $w=(0,2)$. Both local midpoint identities hold and the combined equal-length conclusion fails. Reusing the same badge needs the same source expression, or an independently proved equality between the two differences.

In the quadrilateral source both expansions actually refer to $P_2-P_0$. Replacing one required endpoint by an independent new variable changes the coefficient matrix and invalidates that identity in general. The arbitrary-static-source checker tests exact source IDs and rejects a certificate attached to a renamed source. Coincident coordinates do not establish identity of input records.

At $n=6$, the derived relation instead equates $M_0+M_2+M_4$ and $M_1+M_3+M_5$, hence the centroids of those triples. At $n=5$, there is no such relation. These are changed-source results of (17), not manually supplied templates.

## 7. What transfers across the sources

| Source evidence supplied by translation | Consequential common calculation | Result exposed for use |
|---|---|---|
| Modulus, start and additive update matrices | Close the generated module under every increment; annihilate it | A derived modulus and its divisibility/Bézout warrant |
| Coefficients of real native affine maps; generic monomial features | Close the initial feature span under every derived lift; annihilate it | A circle, ellipse, parabola, or a dependency between several equations |
| Rational coefficients of static definitions in independent source parameters | Annihilate their homogeneous source span | Alternating midpoint relations and exact directed-displacement equalities |

In all three, changing source coefficients or source identities changes the equations to solve. The shared calculation determines which coefficient combination survives; it does not merely render a conclusion already chosen by the translator. Failure-driven selection then chooses a separating relation and closes all dependencies required for reuse.

The project baselines have narrower or different endpoints. Q116 supplies its structural lemma language and constructors [8]. Q136 already derives congruences and reusable multiset rules and explicitly allows a symbolic tie [9]. Q148 asks for source readback and compatible identities across a family [10]. This answer retains those obligations and adds actual auxiliary-equation discovery, complete reuse checking, and an expressiveness obstruction.

## 8. Cost, size and witness inspection

Let $N$ be feature count, $K$ the number of coefficient matrices, $s$ the number of initial feature vectors, $r\le N$ the number of displayed independent equations, $S_{\rm lift}$ the cost of explicitly expanding native substitutions, and $L$ the largest rational numerator/denominator bit length used by an arithmetic operation.

| Stage | Cost and stored data |
|---|---|
| Feature preparation | $N=\binom{n+d}{d}$; substitution expansion costs $S_{\rm lift}$. The dense exponent table has $Nn$ integer slots. Initial feature evaluation costs $O(sN(n+d))$. Parameter degrees and dense coefficient output are charged. |
| Stable span | $O(sN^2+KN^3)$ exact field operations. Retain a work queue of at most $N$ accepted independent vectors. |
| Full equations and pullbacks | $O((K+1)N^3)$ additional field operations; $O((K+1)N^2+sN)$ rational entries including actions and proof data. Solve for all pullback coefficients with a single factored equation basis. |
| Failure-driven selection | At most $r$ separating additions; total pullback closure has at most $r$ independent row insertions. At most $r+1$ global goal queries, plus the initial-state check. Processing $f$ supplied diagnostic predecessors additionally costs $O(f(N(n+d)+N^2))$ arithmetic operations. |
| General goal reasoning | Add the exact costs of those real-algebraic queries and their returned proof certificates. The polynomial span calculation does not absorb them. |
| Source/certificate audit | Direct coefficient identities and (6) cost $O((K+1)N^3+sN^2)$, plus checking the native expansion. The independent executable uses a different interpolation-grid check; see below. |
| Proposed numeric state | Evaluate the explicitly listed features and $r$ rows; $O(N(n+d)+rN)$ field operations with the straightforward monomial evaluation used here. |
| Fresh native word of length ℓ | Read all ℓ operation IDs/parameters. The prepared universal certificate supplies preservation; evaluating actual states costs the native arithmetic for all ℓ steps. |
| Annotated mark | $O(rN)$ coefficient entries in the general form, with source-ID references. Sparse equations are smaller. Rendering many explicit source points still costs their number. |

These are arithmetic-operation bounds. Bit costs multiply them by the cost of exact arithmetic on integers of the encountered lengths. They do not treat arbitrarily large labels as unit size. The degree and the count $N$ can themselves make the procedure large.

A polynomial bit bound is available for the fixed explicit lift problem. Clear rational denominators across the finitely many seed and matrix entries, obtaining integer entries of bit length $B_0$, at most the sum of the original entry bit lengths plus their largest numerator length. Each accepted work-queue vector is an unmodified seed or a matrix product of length at most $N$ applied to a seed. Its bit length is $O(NB_0+N\log N)$. Gaussian elimination can be performed through determinants/minors or fraction-free elimination, whose bit lengths are polynomial in $N,B_0$. This justifies polynomial bit complexity in the expanded lift input; it does not promise a polynomial bound in a compact expression that expands to exponentially many features. The code keeps unmodified accepted vectors separate from its elimination basis.

**Modular specialization.** Reading the original integers is charged at their full bit lengths. After normalization, including the modulus and start, the source uses $O((k+1)\log(m+1))$ bits; a Euclidean-chain implementation on those normalized values uses $O((k+1)\log(m+1))$ integer divisions. The reference implementation works directly with the original integers, so its division and coefficient costs use those original lengths. A conservative implementation may use the chain as its certificate to control coefficient sizes; the provided implementation emits a flattened Bézout vector and its actual integer lengths are charged. Checking the divisibilities and Bézout identity takes $O(k)$ integer operations; a later exclusion takes one remainder. A compressed positive witness has $k$ counts less than $m$ and takes $O(k)$ modular operations to inspect. Expanding it costs its emitted length. BFS visits $m/g$ states and tests $k(m/g)$ transitions. Drawing all residues costs $\Theta(m)$ nodes; a period badge and source table do not.

**Static specialization.** Dense elimination has a cubic arithmetic bound in the combined matrix dimensions. For midpoint cycles, solving (17) directly takes $O(n)$ scalar steps and yields $n$ signs; the dense reference program uses elimination. The relation and its source cancellation require $O(n)$ coefficient references. The quadrilateral use requires two midpoint expansions and comparison of the referenced endpoint IDs. Applying a new $d'\times d$ matrix to an already recovered displacement costs $O(d'd)$; redrawing every point costs the number of points as well.

**Quadratic specialization.** Positive-definite factorization and inversion cost $O(n^3)$ rational operations. After preparation, a new direction bound uses $O(n^2)$ operations in $Q^{-1}$. The planar controls have six features, rank five, one equation and a fixed number of native coefficient matrices. Exact rational numeric labels, rather than plot pixels, determine correctness.

## 9. Comparison with the requested baselines

| Baseline | What it gives here | What the construction additionally exposes |
|---|---|---|
| Exact reachable or satisfying set | BFS solves the finite cyclic source; gcd already gives its exact symbolic orbit. The rotation orbit is a circle; the static affine image is exactly computable. | A source-bound relation and local inference for a late operation or static use. The accumulator demonstrates a sufficient relation strictly larger than its orbit. |
| Symbolic invariant synthesis | The same feature lifting and stable-span method; bounded-degree completeness is established in this tradition [1,2]. Strongest algebraic invariants for rational nondeterministic affine programs are also computable by a more general method [5]. | The displayed terms, exact source identities, and complete proof obligations needed by the reader. There is a symbolic tie. |
| Interpolant synthesis | An interpolant separates the formulas supplied to the interpolation problem. McMillan's unbounded model-checking method additionally establishes an inductive conclusion [4]. | A separator is never accepted merely because it repairs one failed step. All pullbacks and the goal obligation are checked before reuse. |
| Search through declared lemmas | A library containing parity, norm preservation or the midpoint theorem can find a proof, with matching/search and supplied lemmas charged. | Here the equation coefficients are unknown and derived. The monomial and graphical grammars are still declared resources. |
| Ordinary proof | Gcd divisibility, expansion of squares, and cancellation of midpoint definitions prove the same claims. | The figures expose exactly those relationships for later choices. No lower proof-search cost, reading-time improvement or unique visual necessity is asserted. |

Choosing a relation of minimum visual size is a separate optimization problem. A finite menu can be searched exhaustively while checking initiation, closure and every intended use. Greedy deletion gives only an inclusion-minimal choice under its deletion order. The present construction guarantees sufficiency and a precise language-relative boundary, not a globally shortest figure.

## 10. Failures have explicit scopes

The mathematical procedure and the implemented checkers distinguish the following outcomes:

1. **Certified reusable assertion:** source-derived, initialized, preserved at every legal use, and sufficient for the stated judgment.
2. **Actual counterexample:** supplied initial state plus a legal native execution to a target violation, or an explicit static source assignment violating the target.
3. **Assertion-language obstruction:** a failed inference satisfies every source-valid equation in the declared grammar. Equations in that grammar cannot repair it. The accumulator supplies a proof of this at all degrees and an explicit inequality repair.
4. **Limited goal-checker failure:** the executable found no proof using an individual positive-definite quadratic basis row. This does not establish failure of all row combinations, all polynomial equations, or the claim. The general decision result uses the separately declared real-algebraic procedure.
5. **Outside the input contract:** for example an unhandled guard or a denominator whose nonvanishing has not been established. This is not evidence that the claim is false.

The closure method and the figure interpretation do not leave initiation, reuse or readback to a future prover. Those obligations have been supplied above and checked in the implemented classes. They do not invent a universally adequate assertion language. Nor can a terminating method for every effectively described transition system always return either a valid safety proof or an actual finite bad execution: encoding arbitrary machine configurations and making a designated halting/printing event bad would decide the corresponding undecidable machine problem [7]. This unrestricted obstruction does not apply to the explicit positive results.

## 11. Reproduction and independently checked fresh inputs

Python 3.10 or newer suffices. There are no third-party runtime dependencies. From the extracted `q159` directory:

```bash
python3 q159_core.py examples --outdir examples
python3 q159_affine_check.py test --seed 159 --cases 60 --output affine_results.json
python3 q159_verify_independent.py --seed 159031 --random-cases 200 --output independent_results.json
```

Fresh queries selected after synthesis:

```bash
python3 q159_core.py mod-query examples/mod12.source.json 10
python3 q159_core.py midpoints 10
python3 q159_core.py synth examples/sheared_rotations.source.json --out fresh-certificate.json
python3 q159_affine_check.py check examples/sheared_rotations.source.json fresh-certificate.json
python3 q159_verify_independent.py --verify-source examples/midpoint4.source.json --verify-certificate examples/midpoint4.certificate.json
```

Edit a native source JSON to test different coefficients, initial states, increments or midpoint counts. Rational values are integers or strings such as `"3/7"`; JSON floating values are not accepted by the producer. No invariant field is present in the source format. The public `synthesize(source)` entry point dispatches to the three complete implementations. General affine outputs are equation certificates; only the documented bound format produces a bound certificate. That checker tries individual canonical equation rows and their negatives, not arbitrary linear combinations of rows. A failed bound certificate is not labelled a source counterexample. The optional `failed_predecessors` list supplies diagnostic states to separate; it does not add premises or alter the computed full equation space. The report proves the relevant failed steps, while the script does not claim to diagnose arbitrary partial readings from those points alone.

The fresh conjugated-rotation tests choose an invertible rational matrix and a translation privately, expand the resulting native operation coefficients, and pass **only the expanded source** to synthesis. The independent oracle uses the withheld coordinate change to calculate the expected quadratic. Later rational parameters are generated only after synthesis.

The affine checker does not call the producer's feature substitution, closure or matrix routines. For a lift polynomial of parameter degree at most $D$ and degree at most $d$ in each state variable, it checks all grid points $t\in\{0,\ldots,D\}$, $x_i\in\{0,\ldots,d\}$. A polynomial within those degree bounds vanishing on that full Cartesian grid is identically zero, by successive univariate interpolation. Thus this part of checking proves the exact substitution identities; it is not a probabilistic sample test. The grid uses $(D+1)(d+1)^n$ evaluations per family and is deliberately slower than coefficient comparison in high dimension. The checker also verifies initial vectors, every span generator's provenance, full nullity, all pullbacks, and every quadratic-bound arithmetic obligation.

The modular/static checker uses independent BFS, rational elimination and direct evaluation of midpoint definitions. Its source argument is separate from the proposed certificate; changed source identities and omitted equations are rejected.

Executed results are in `affine_results.json`, `independent_results.json`, and `figures_results.json`:

| Verification | Result |
|---|---:|
| All ordered two-increment sources, moduli 2–31 | 10,415 production certificates passed |
| Post-synthesis targets compared with BFS for those sources | 246,015 passed |
| Compressed reachable words independently evaluated | 222,768 passed |
| Additional signed/shifted sources | 200; all 9,839 target residues passed |
| Midpoint-cycle ranks and equations, $n=3,\ldots,40$ | 38 passed |
| Fresh rational midpoint configurations | 200 passed |
| Arbitrary rational static affine sources | 200 passed; 416 relation rows checked |
| Fresh expanded conjugated/translated rotation sources | 60 passed |
| Later rational continuations of those sources | 720 passed |
| Fresh finite affine sources against explicit native words through depth 6 | 30 passed |
| Accumulator parameter changes | 10 passed |
| Native lift interpolation-grid checks in the affine transcript's main tally | 4,041 passed |
| Fresh legal plane uses in the figure script | 1,200 passed |
| Fresh static uses in the figure script | 187 passed |
| Figure-script exact rational arithmetic checks | 175 passed |
| Corrupted affine certificates | All 6 rejected |
| Corrupted gcd certificates | All 10,415 rejected |

The largest numerator or denominator in the generated rational certificates measured by the affine test was 27 bits. This is an observed output-coefficient measurement, not a general intermediate-size bound. Finite tests validate the implementations on those inputs; the mathematical proofs establish the arbitrary-size claims.

The figure script can be tested with `node q159_figures_check.js --out figures_results.json --export figures`. This executes the actual HTML JavaScript under a small DOM adapter and exports the three SVGs. The SVGs were rendered to PNG and inspected. It is not a native-browser layout test.

Open `Q159-figures.html` for inspectable figures and fresh reader choices. It is self-contained. Rational calculations use exact integer fractions; only SVG coordinates use floating-point layout. The figures retain the source expressions and certificates that license their readings.

## References

1. Markus Müller-Olm and Helmut Seidl, **A Note on Karr's Algorithm**, ICALP 2004. [Author-hosted paper](https://www.uni-muenster.de/imperia/md/content/informatik/agmueller-olm/publications/icalp04.pdf). Affine-span propagation and the bounded-degree polynomial extension are the relevant baseline.
2. Markus Müller-Olm and Helmut Seidl, **Computing Polynomial Program Invariants**, Information Processing Letters 91 (2004). [Author-hosted paper](https://www.uni-muenster.de/imperia/md/content/informatik/agmueller-olm/publications/ipl-poly-preprint.pdf). Derivation of all valid polynomial relations of a prescribed form.
3. Patrick Cousot and Radhia Cousot, **Abstract Interpretation: A Unified Lattice Model for Static Analysis of Programs by Construction or Approximation of Fixpoints**, POPL 1977. [Authors' publication page](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml).
4. Kenneth L. McMillan, **Interpolation and SAT-Based Model Checking**, CAV 2003. [Author-hosted paper](https://mcmil.net/pubs/CAV03.pdf). Separation from a bounded proof and the further invariant obligations are distinct.
5. Ehud Hrushovski, Joël Ouaknine, Amaury Pouly and James Worrell, **Polynomial Invariants for Affine Programs**, 2018. [Paper](https://arxiv.org/abs/1802.01810). A stronger all-degree algebraic-invariant baseline for rational affine programs with nondeterministic branching.
6. Saugata Basu, Richard Pollack and Marie-Françoise Roy, **On the Combinatorial and Algebraic Complexity of Quantifier Elimination**, FOCS 1994; journal version JACM 43(6), 1996. [Primary publication](https://ieeexplore.ieee.org/document/365728/), [journal DOI](https://doi.org/10.1145/235809.235813). The invoked resource decides first-order real-algebraic formulas.
7. Alan M. Turing, **On Computable Numbers, with an Application to the Entscheidungsproblem**, 1936, §8. [Paper](https://www.cs.virginia.edu/~robins/Turing_Paper_1936.pdf).
8. Project **Q116: Lemma-based spatial proofs and nonlinear repair**, revision `253aed4`. [Document](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q116.md).
9. Project **Q136: Deriving reusable graphical proof rules from multiset actions**, revision `253aed4`. [Document](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q136.md).
10. Project **Q148-request-02: Derive a graphical proof that applies across a family**, revision `253aed4`. [Document](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/docs/research/open/Q148-request-02.md).
