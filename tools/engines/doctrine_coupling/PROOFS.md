# Q91: proofs, exact counterexamples, and verification boundaries

## 0. Statement of scope

This document proves a theory for explicitly presented finite diagrams and rational polyhedral problems. A finite presentation alone does not imply decidability: a presentation can specify an infinite model class. The effective claims below concern finite enumerated domains, rational affine constraints, positive definite rational quadratic projection, finite transition graphs, finite catalogs, and the explicitly checked obligations of the receipt kernel.

All rational arithmetic in certificates denotes arithmetic in $\mathbb Q$. Convex projection theorems are stated over finite-dimensional real inner-product spaces; the rational-polyhedral corollary explains why the relevant minimizers have rational coordinates. An exact rational coordinate is different from an exact rational Euclidean distance: the latter need not exist.

The following corrections to the request are necessary.

1. A pullback uses a cospan $X_1\to I\leftarrow X_2$. A span $X_1\leftarrow I\to X_2$ alone supplies no maps with which to define $X_1\times_I X_2$.
2. Individually chosen valid states compose exactly when those states satisfy all seams and bridges. Individual feasibility, and even feasibility of each proper subset of seams, does not guarantee a joint state.
3. Invariance of a legal set does not imply equivariance of a chosen repair. The metric must be preserved, and a nonunique minimizer requires a compatible selection rule.
4. Constancy on quotient fibres is equivalent to the existence of an induced map. It does not identify that map with an independently prescribed projected repair.
5. Safe pruning preserves Pareto objective values under the conditions proved below. It need not preserve every distinct design record realizing an equal objective value.
6. Identical interface signatures suffice for pruning only when they determine every relevant dependence of future feasibility and future objectives.
7. Scope intersection is meaningful after types and transports are fixed. Product scopes in different types cannot literally be intersected.
8. A law at one stage is a law of that stage's state. Its preservation as a predicate of a later state requires a checked transport argument. Stage-qualified laws can instead be retained as predicates of an explicit execution trace.
9. A rational Euclidean squared distance can encode an irrational Euclidean distance. Norm tags, squared-distance tags, units, exact values, and lower bounds must not be conflated.
10. SHA-256 commitments provide conditional content binding, not origin authentication. An attacker who replaces the root commitment and recomputes every hash has produced a different committed artifact; hashes alone cannot identify the intended root.
11. An exact defect witness is not automatically a minimal witness. Minimality requires a stated order or optimization problem. Deletion-minimal conflict cores and minimum-cardinality cores are different notions.
12. A correctly checked receipt about an external attestation does not turn that attestation into a kernel proof.

No holdout parameters or results are used in this document.

## 1. Typed doctrine diagrams

### 1.1 States, legal sets, interfaces, and bridges

Let $V$ be a finite set of doctrine indices. For each $i\in V$, fix a type $X_i$ and a legal subset $L_i\subseteq X_i$. Membership in $L_i$ means that the declared local obligations hold. A chosen locally certified state is an element $r_i\in L_i$.

For each seam $e=(i,j)$, fix an interface type $I_e$ and two total maps

$$p_e:X_i\longrightarrow I_e,\qquad q_e:X_j\longrightarrow I_e.$$

For each bridge $b$, fix a subset of indices $V_b\subseteq V$ and a predicate $B_b$ on $\prod_{i\in V_b}X_i$. A bridge may impose a relation involving three or more doctrines. A bridge that is not entailed by the seams must be checked separately.

Define the joint legal set

$$J=\left\{r\in\prod_{i\in V}L_i:
  p_e(r_i)=q_e(r_j)\text{ for every seam }e=(i,j),\quad
  B_b((r_i)_{i\in V_b})\text{ for every bridge }b\right\}.$$

Equality in an interface means equality of values of the declared type. Equality of a printed identifier, equality up to a quotient, and equality of unquotiented states are different relations. The schema must specify which relation it checks.

### Theorem 1 — Joint realizability and the universal property

A fixed family $(r_i)_{i\in V}$ of locally legal states defines a joint state if and only if every seam equality and every bridge predicate holds for that family.

Moreover, let $T$ be any type and let $f_i:T\to L_i$ be maps satisfying those equalities and predicates pointwise. There is a unique map $f:T\to J$ whose $i$th coordinate is $f_i$.

**Proof.** The first statement is precisely membership in the displayed set $J$. For the second, define $f(t)=(f_i(t))_{i\in V}$. The pointwise obligations prove $f(t)\in J$. If another map has the same coordinate maps, its value at each $t$ is the same tuple, so it is equal to $f$. This proves existence and uniqueness. With no extra bridge predicates, this is the finite limit of the stated interface diagram. With bridges, it is the subset of that limit selected by the bridge predicates. $\square$

The theorem makes no inference from the truth of separate local certificates to the seam equations. Those equations are additional propositions.

### 1.2 Locally feasible seams with an empty joint set

Take three doctrines with states $x_1,x_2,x_3\in\{0,1\}$. Every local state is legal. Impose

$$C_1:x_1-x_2=0,\qquad C_2:x_2-x_3=0,\qquad C_3:x_3-x_1=1.$$

These are typed seams with interface $\mathbb Q$: the last seam compares $x_3$ with $x_1+1$. Each pair of doctrines admits a state satisfying its seam. More strongly, every proper subset of the three seams is jointly feasible:

| Retained seams | Satisfying tuple $(x_1,x_2,x_3)$ |
|---|---|
| $C_1,C_2$ | $(0,0,0)$ |
| $C_1,C_3$ | $(0,0,1)$ |
| $C_2,C_3$ | $(0,1,1)$ |

Every smaller subset is satisfied by one of these tuples. All three equations are impossible, because their sum is $0=1$. Thus the set of three seams is both deletion-minimal and minimum-cardinality among unsatisfiable subsets of this instance. Local legality, one-seam feasibility, and feasibility of every proper seam subset all coexist with an empty global pullback.

The same contradiction works over $[0,1]^3\cap\mathbb Q^3$ and over $[0,1]^3\subseteq\mathbb R^3$. In matrix form, write $Ex=f$ with rows

$$E=\begin{pmatrix}1&-1&0\\0&1&-1\\-1&0&1\end{pmatrix},\qquad
f=\begin{pmatrix}0\\0\\1\end{pmatrix}.$$

The exact equality multiplier $\mu=(-1,-1,-1)$ satisfies $\mu^TE=0$ and $\mu^Tf=-1$. This is a rational contradiction certificate, independently checkable by multiplication and addition.

### Theorem 2 — Complete finite and rational-polyhedral certificates

For finite explicitly enumerated state domains, joint realizability is decidable by enumeration. An infeasible instance admits an exact finite conflict certificate, and every infeasible finite constraint family has a deletion-minimal infeasible subset.

For a rational affine joint system

$$Az\le b,\qquad Ez=f,$$

exactly one of the following alternatives holds:

1. A rational feasible vector $z$ exists.
2. Rational multipliers $\lambda\ge0$ and unrestricted rational $\mu$ exist such that

$$\lambda^TA+\mu^TE=0,\qquad \lambda^Tb+\mu^Tf<0.$$

**Proof, finite case.** Evaluate every local predicate, seam, and bridge on every tuple in the finite Cartesian product. A feasible tuple is a positive certificate. For infeasibility, list for each tuple a constraint it violates; checking that the tuple list is complete and that each indicated violation is true verifies emptiness. Starting with an infeasible constraint family, remove a constraint whenever the remaining family is still infeasible. The finite deletion process terminates at a deletion-minimal infeasible family. This process does not prove minimum cardinality unless all smaller subsets have also been excluded. $\square$

**Proof, rational affine case.** First replace each equality by two opposite inequalities. Fourier–Motzkin elimination removes one variable at a time. A positive-coefficient upper bound and a negative-coefficient lower bound produce a new inequality by multiplying both inequalities by nonnegative rational numbers and adding them to cancel the variable. Inequalities with zero coefficient pass through. Record the nonnegative rational combination of original inequalities used for every derived row.

If elimination produces $0\le c$ with $c<0$, its recorded combination gives $\lambda\ge0$ and, after recombining the opposite equality rows, a free multiplier $\mu$ with the stated identities. Conversely, such identities applied to a feasible $z$ would yield $0\le\lambda^Tb+\mu^Tf<0$, which is impossible.

If no contradictory constant row appears, the final zero-variable system is feasible. Reconstruct variables in reverse elimination order. At each step, the already chosen rational values produce finitely many rational lower and upper bounds. The eliminated inequalities say every lower bound is at most every upper bound. Choose a rational value between the greatest lower bound and least upper bound; if one side is absent, choose a rational value satisfying the other side, and if both are absent choose zero. Back substitution gives a rational feasible vector. Thus one alternative always holds and the two cannot both hold. $\square$

A finite discrete choice together with rational affine constraints is also decidable: enumerate the choices and apply the second part to each resulting affine system. There is no polynomial-time claim here. Arbitrary polynomial equations over rational unknowns are not included in this completeness theorem. Evaluating a supplied rational tuple against such equations is still an exact, terminating check.

## 2. Repair, isometries, projections, and quotients

### 2.1 Projection characterization

Let $H$ be a symmetric positive definite matrix, and define

$$\langle u,v\rangle_H=u^THv,\qquad \|u\|_H^2=u^THu.$$

Let $C\subseteq\mathbb R^n$ be nonempty, closed, and convex. Define $P_C^H(x)$ as the minimizer of $\frac12\|z-x\|_H^2$ over $z\in C$.

### Lemma 3 — Existence, uniqueness, and exact first-order certificate

The minimizer exists, is unique, and equals $z\in C$ if and only if

$$\langle x-z,w-z\rangle_H\le0\quad\text{for every }w\in C.$$

**Proof.** Fix $c\in C$. The intersection of $C$ with the closed $H$-ball centered at $x$ of radius $\|c-x\|_H$ is nonempty and compact in finite dimension. A continuous objective attains its minimum there, and points outside that ball cannot improve on $c$. Strict convexity of the squared norm makes the minimizer unique: two distinct minimizers would have a midpoint of strictly smaller objective.

If $z$ minimizes, the point $z+t(w-z)$ lies in $C$ for $0\le t\le1$. Its right derivative at zero is $\langle z-x,w-z\rangle_H$, which must be nonnegative. This gives the inequality. Conversely,

$$\|w-x\|_H^2=\|z-x\|_H^2+\|w-z\|_H^2-2\langle x-z,w-z\rangle_H,$$

so the inequality implies that $z$ minimizes; it also shows strict improvement over every $w\ne z$. $\square$

### Lemma 4 — Rational polyhedral quadratic repair

Suppose $C=\{z:Az\le b,Ez=f\}$ is nonempty, all matrices and vectors are rational, $H$ is rational positive definite, and $x$ is rational. Then $P_C^H(x)$ has rational coordinates. An exact certificate consists of $z,\lambda,\mu$ satisfying

$$Az\le b,\quad Ez=f,\quad \lambda\ge0,$$

$$H(z-x)+A^T\lambda+E^T\mu=0,\qquad
\lambda_i(A_i z-b_i)=0\quad\text{for every }i.$$

**Proof of certificate soundness.** For every feasible $w$, stationarity and feasibility give

$$\langle x-z,w-z\rangle_H
=\lambda^TA(w-z)+\mu^TE(w-z)
\le0.$$

Complementarity eliminates every inactive term; active terms have $A_i(w-z)\le0$. Lemma 3 proves optimality and uniqueness.

**Proof of existence and rationality.** Let $z$ be the real minimizer and let $J$ be its active inequality indices. Choose a maximal linearly independent set of rows of $E$ and $A_J$, and call the resulting matrix $M$ and right-hand side $q$. Consistency of the active equations implies that every discarded row equation follows from $Mz=q$. For every $d\in\ker M$, both $z+\varepsilon d$ and $z-\varepsilon d$ are feasible for all sufficiently small positive $\varepsilon$: active rows remain equalities and the finitely many inactive rows retain positive slack. Thus $H(z-x)$ is orthogonal to $\ker M$, so for some $\eta$,

$$H(z-x)+M^T\eta=0,\qquad Mz=q.$$

The block matrix of this linear system is nonsingular. Indeed, if $Hv+M^T\nu=0$ and $Mv=0$, multiplication by $v^T$ gives $v^THv=0$, hence $v=0$; row independence then gives $\nu=0$. All coefficients and right-hand sides are rational. Exact Gaussian elimination therefore gives rational $z$ and $\eta$.

It remains to obtain nonnegative inequality multipliers. Set $r=H(x-z)$, which is now rational. If the rational affine system

$$A_J^T\lambda_J+E^T\mu=r,\qquad\lambda_J\ge0$$

were infeasible, Theorem 2 applied to its variables would supply a rational vector $d$ with $A_Jd\le0$, $Ed=0$, and $r^Td>0$. For sufficiently small positive rational $\varepsilon$, the point $z+\varepsilon d$ remains feasible, and its objective change is

$$-\varepsilon r^Td+\tfrac12\varepsilon^2d^THd<0,$$

contradicting optimality. Consequently the multiplier system is feasible, and Theorem 2 gives rational multipliers. Assigning zero to inactive inequality multipliers gives the stated certificate. $\square$

For inequality-only systems, at most $n$ linearly independent active rows suffice. To prove this, choose a nonnegative expression of $H(x-z)$ by active row normals with the fewest positive coefficients. If those normals were linearly dependent, choose a nonzero dependence $\sum_i c_i a_i=0$ and reverse its sign if necessary so some $c_i>0$. With $t=\min_{c_i>0}\lambda_i/c_i$, the coefficients $\lambda_i-tc_i$ remain nonnegative, preserve the same vector, and set at least one positive coefficient to zero. This contradicts minimal support. Hence the selected rows are independent and their number is at most $n$. Their Gram matrix $A_SH^{-1}A_S^T$ is positive definite, so the associated multiplier equations have a unique rational solution.

Consequently the producer's enumeration of active subsets of size at most $n$, followed by exact primal and sign checks, is complete for nonempty inequality polyhedra. If no such certificate exists, the polyhedron is empty and Fourier–Motzkin elimination supplies the Farkas certificate. This establishes termination without a numerical tolerance. A particular implementation may support a narrower family; the general theorem does not enlarge its declared input grammar.

For finite Hamming repair or a finite transition graph with rational nonnegative edge lengths, complete finite enumeration or exact shortest-path verification gives an analogous finite certificate. A selected minimizer must state its deterministic tie rule if ties are possible.

### Theorem 5 — Isometric equivariance

Let a group $G$ act on a metric space $X$ by isometries, and suppose $gC=C$ for every $g\in G$. Write

$$M(x)=\operatorname*{argmin}_{z\in C}d(x,z).$$

Whenever minimizers exist,

$$M(gx)=gM(x).$$

If every $M(x)$ has exactly one element, the selected repair $\rho$ satisfies

$$\rho(gx)=g\rho(x).$$

**Proof.** The map $z\mapsto gz$ is a bijection from $C$ to $C$, and $d(gx,gz)=d(x,z)$. It therefore sends exactly the minimizers for $x$ to exactly the minimizers for $gx$. Singleton minimizer sets give equality of the selected values. $\square$

For a linear action $g$ and the quadratic metric above, the isometry hypothesis is $g^THg=H$. With $H=I$, this is orthogonality. Affine isometries satisfy the corresponding condition on their linear part. Nonempty closed convex $C$ gives uniqueness by Lemma 3. The same set-valued theorem applies to Hamming distance and graph distance when the action preserves those distances.

### 2.2 Exact weighted counterexample and the ordinary $L_1$ caveat

Let $C=\{(u,v):u+v=1\}$ and let $g(u,v)=(v,u)$. The legal set is $g$-invariant. Use $H=\operatorname{diag}(1,4)$ and input $x^*=(0,0)$. Parametrize $C$ by $(t,1-t)$. The objective, up to its positive factor $1/2$, is

$$t^2+4(1-t)^2=5(t-4/5)^2+4/5.$$

Hence

$$\rho(x^*)=(4/5,1/5),\quad
g\rho(x^*)=(1/5,4/5),\quad
\rho(gx^*)=(4/5,1/5).$$

The exact defect $g\rho(x^*)-\rho(gx^*)$ is $(-3/5,3/5)\ne0$. Its Euclidean squared norm is $18/25$. The failed hypothesis is metric invariance: $g^THg=\operatorname{diag}(4,1)\ne H$.

Ordinary $L_1$ distance is preserved by a coordinate swap. It is therefore incorrect to attribute a swap-equivariance failure merely to the use of $L_1$. At $x^*=(0,0)$, every point of the segment $\{(t,1-t):0\le t\le1\}$ minimizes the $L_1$ distance to the same line $C$. A rule choosing the lexicographically least minimizer selects $(0,1)$. Since $gx^*=x^*$, it selects $(0,1)$ again after acting on the input, while acting on its first output gives $(1,0)$. This failure is caused by a nonequivariant tie rule. The set of all minimizers remains equivariant as Theorem 5 requires.

### Theorem 6 — Product splitting is sufficient, and necessary on the full Euclidean domain

Let $X=Y\oplus K$ be an orthogonal decomposition of finite-dimensional inner-product spaces. Let $C\subseteq X$ be nonempty, closed, and convex, and let $\pi(y,k)=y$. Set $D=\pi(C)$.

The following statements are equivalent:

1. There exists a retraction $r:Y\to D$ such that $\pi P_C=r\pi$ on every point of $X$.
2. There is a nonempty closed convex $F\subseteq K$ such that $C=D\times F$.

When these conditions hold, $D$ is closed and convex, $r=P_D$, and

$$P_C(y,k)=(P_Dy,P_Fk).$$

**Proof that 2 implies 1.** For any fixed $f_0\in F$, the identity $D=\{y:(y,f_0)\in C\}$ proves that $D$ is closed and convex. Orthogonality gives

$$\|(y,k)-(d,f)\|^2=\|y-d\|^2+\|k-f\|^2.$$

The two variables minimize independently. Their unique minimizers are $P_Dy$ and $P_Fk$, so projecting the result gives $P_Dy$. The projection $P_D$ is a retraction onto $D$.

**Proof that 1 implies 2.** For $y\in D$, define the nonempty fibre $F_y=\{k:(y,k)\in C\}$. Choose $y,y'\in D$ and $z\in F_{y'}$. Since $r$ fixes $y$, commutation forces

$$P_C(y,z)=(y,v)\quad\text{for some }v\in F_y.$$

Apply Lemma 3 to the feasible point $(y',z)$. The inner product becomes

$$\langle (0,z-v),(y'-y,z-v)\rangle=\|z-v\|^2\le0.$$

Therefore $z=v\in F_y$. Since $y,y'$ were arbitrary, every fibre is the same set $F$. Thus $C=D\times F$. Each fibre is closed and convex. Fix $k_0\in F$; then $D=\{y:(y,k_0)\in C\}$ is also closed and convex. The first half now gives $\pi P_C(y,k)=P_Dy$; surjectivity of $\pi:X\to Y$ implies $r=P_D$. $\square$

The same proof applies to a block-diagonal positive definite metric, with the corresponding inner products on $Y$ and $K$. An oblique projection or a metric with cross terms need not have the required orthogonal splitting. Necessity is a full-domain assertion; agreement on a finite test set does not force $C$ to be a product. No necessity claim is made for nonconvex legal sets or for an arbitrary nonmetric repair.

### 2.3 Exact coupled-polygon defect

Let

$$C=\{(u,v):u\ge0,\ v\ge0,\ u+v\le2\},\qquad \pi(u,v)=u.$$

Then $D=\pi C=[0,2]$. At $x^*=(2,2)$, take $z=(1,1)$. For every $(u,v)\in C$,

$$\langle x^*-z,(u,v)-z\rangle=u+v-2\le0.$$

Lemma 3 proves $P_C(2,2)=(1,1)$. However, $P_D(2)=2$. Thus

$$\pi P_C(2,2)=1\ne2=P_D\pi(2,2),$$

and the signed defect $\pi P_C-P_D\pi$ is $-1$. Both repairs are individually valid nearest-point repairs. Their composition square fails.

The point is an explicit exact witness. No claim that it minimizes coordinates, input norm, or defect size is needed. For example, inputs $(2,\varepsilon)$ with rational $0<\varepsilon\le2$ give an ambient first coordinate $2-\varepsilon/2$, and hence nonzero defects of magnitude $\varepsilon/2$ tending to zero. There is no least positive defect magnitude in this family.

### Theorem 7 — Exact quotient factorization criterion

Let $\pi:X\twoheadrightarrow Y$ be surjective and let $\rho:X\to X$ be any map. There exists a unique map $\bar\rho:Y\to Y$ satisfying $\pi\rho=\bar\rho\pi$ if and only if

$$\pi(x)=\pi(x')\ \Longrightarrow\ \pi\rho(x)=\pi\rho(x')$$

for every $x,x'\in X$.

**Proof.** If $\bar\rho$ exists, equal projected inputs have equal images under $\bar\rho$. Conversely, define $\bar\rho(y)=\pi\rho(x)$ for any $x$ with $\pi(x)=y$. Surjectivity supplies such an $x$, and the displayed implication makes the value independent of the choice. The equation follows by construction. Any map satisfying it has this value at every $y$, so it is unique. $\square$

If $\rho$ retracts onto $C$, then the induced map retracts onto $\pi C$: its values lie there, and for $y=\pi c$ with $c\in C$, it has value $\pi\rho(c)=\pi c=y$. This proves retraction, not nearest-point optimality. For a separately specified projected repair $r$, one must additionally check $r=\bar\rho$.

If $\pi$ is not surjective, the induced map is uniquely determined only on $\pi X$. If $\pi$ is an orbit quotient and $\rho$ is equivariant, the fibre condition follows; fibre constancy itself is weaker than equivariance.

On a declared finite input domain, exhaustive fibre comparisons decide existence and exhaustive square evaluations decide agreement with a prescribed map. A single unequal evaluation disproves that square. A finite list of agreeing samples supports only that finite scope unless an additional structural proof establishes a universal identity.

## 3. Joint Pareto order and the boundary of pruning

### 3.1 Exact objective order

Fix a finite set of globally identified law predicates $\Lambda$. A law identifier includes its type, parameters, and semantics; equal spellings with different meanings are not the same law. Let an objective be

$$o=(W,c,m),\qquad W\subseteq\Lambda,\quad c\in\mathbb Q^r,\quad m\in\mathbb Q^s,$$

where costs are minimized and margins are maximized. Each coordinate has a fixed meaning and unit. Define weak dominance by

$$o'\succeq o\quad\Longleftrightarrow\quad W'\supseteq W,\quad c'_j\le c_j\ (1\le j\le r),\quad m'_k\ge m_k\ (1\le k\le s).$$

Strict dominance means weak dominance and inequality of objective tuples. If law tiers matter, replace $W$ by a tuple of sets, one per distinct evidence tier, and require inclusion in the appropriate channel. A receipt may not replace that typed relation by a law-count comparison or infer promotion between channels.

The Pareto outcome set of a finite catalog consists of its undominated objective tuples. The Pareto design set consists of design records whose outcomes are undominated. Distinct records can have the same outcome. These two sets must not be conflated.

The raw-count comparison $|\{L_1,L_2\}|>|\{L_3\}|$ proves neither inclusion $\{L_1,L_2\}\supseteq\{L_3\}$ nor any implication about $L_3$. With equal costs and margins, these two law sets are incomparable in the stated order.

### Theorem 8 — Local Pareto pruning can delete the unique global optimum

There is a finite two-stage catalog in which a candidate strictly dominated in Stage 1 is required by the unique globally Pareto-optimal outcome, even though every Stage-1 candidate has a feasible continuation.

**Construction.** Couple stages by equality of the displayed signature. Costs add, law sets unite, and margins combine by minimum. Here each law name denotes the same composite promise in either table, and either stage can supply a witness for that promise. This declared semantics justifies union; it is different from silently identifying predicates of differently typed stage states.

| Stage-1 candidate | Signature | Laws | Cost | Margin |
|---|---|---|---:|---:|
| $a_1$ | red | $\{\alpha,\beta\}$ | $0$ | $2$ |
| $a_2$ | blue | $\{\alpha\}$ | $1$ | $1$ |

| Stage-2 candidate | Required signature | Laws | Cost | Margin |
|---|---|---|---:|---:|
| $b_r$ | red | $\{\gamma\}$ | $10$ | $1$ |
| $b_b$ | blue | $\{\beta,\gamma\}$ | $0$ | $1$ |

Inside Stage 1, $a_1$ strictly dominates $a_2$ in every objective coordinate. The only feasible composites are $(a_1,b_r)$ and $(a_2,b_b)$. Their objectives are respectively

$$\bigl(\{\alpha,\beta,\gamma\},10,1\bigr),\qquad
\bigl(\{\alpha,\beta,\gamma\},1,1\bigr).$$

The second strictly dominates the first and is therefore the unique Pareto outcome and the unique minimum-cost design. Greedy Stage-1 pruning removes $a_2$ and destroys it. If $b_r$ is omitted, the same local domination deletes the sole feasible composite. $\square$

One cost coordinate is enough to refute decomposability. Repeating the displayed cost in repair, visual, and sequential coordinates yields the same conclusion for a three-coordinate cost vector.

### Theorem 9 — Exact finite replacement criterion

Let $F$ be a finite feasible design set, let $F'\subseteq F$ be the retained set, and let $o:F\to P$ map to a partially ordered objective set with weak dominance $\succeq$. Then

$$\operatorname{Pareto}(o(F'))=\operatorname{Pareto}(o(F))$$

if and only if

$$\forall d\in F\ \exists d'\in F':\ o(d')\succeq o(d).$$

**Proof of sufficiency.** Let $v$ be a maximal objective in $o(F)$. A retained objective $v'\succeq v$ exists. Maximality forces $v'=v$, so every original Pareto objective remains. Conversely, let $u$ be maximal in $o(F')$. If it were not maximal in $o(F)$, some $v\in o(F)$ would strictly dominate it. A retained $v'\succeq v$ would strictly dominate $u$, contradicting retained maximality.

**Proof of necessity.** In a finite partially ordered set, every element lies below a maximal element: repeatedly choose a strictly larger element until the process terminates. Given $d\in F$, choose such a maximal $v\succeq o(d)$ in $o(F)$. Equality of Pareto outcome sets places $v$ in $o(F')$, giving the required $d'$. The empty-set case satisfies the same statement with the usual empty quantifiers. $\square$

This is a condition for preservation of objective values, not preservation of all records. For example, deleting one of two distinct records with identical maximal objectives preserves the Pareto outcome set and changes the Pareto design set. A system promising record preservation must retain aliases or reconstruct all equivalent records.

### Theorem 10 — Sufficient interface state and monotone aggregation make pruning safe

Let Stage-1 candidates form a finite set $A$ and possible future continuations form a finite set $B$. A continuation may itself be an entire multi-stage pipeline. Let $\sigma:A\to I$ be an interface signature and $u:A\to P$ a local objective. Assume:

1. Feasibility factors through the signature: $(a,b)$ is feasible exactly when $\Phi(\sigma(a),b)$ holds.
2. Every future contribution relevant to the final objective is a function $h(\sigma(a),b)$ of that signature and continuation.
3. The final objective is $o(a,b)=H(u(a),h(\sigma(a),b))$, where $H$ is monotone in its first argument for the relevant objective orders.

If $\sigma(a_1)=\sigma(a_2)$ and $u(a_1)\succeq u(a_2)$, then every feasible $(a_2,b)$ can be replaced by feasible $(a_1,b)$ with weakly dominating final objective. Deleting $a_2$ preserves the global Pareto outcome set, provided the replacements are retained or themselves replaced by a terminating chain with the same property.

**Proof.** The equal signatures make the two feasibility predicates identical, so the same $b$ remains feasible. They also make the future contributions equal. Monotonicity of $H$ then yields

$$H(u(a_1),h(\sigma(a_1),b))\succeq H(u(a_2),h(\sigma(a_2),b)).$$

This supplies the replacement required by Theorem 9. Finite strict local dominance gives terminating replacement chains; ties require a fixed retained representative. $\square$

Separable additive costs satisfy the hypothesis when

$$c(a,b)=c_A(a)+c_B(\sigma(a),b).$$

Law union $W_A(a)\cup W_B(\sigma(a),b)$ and minimum margin $\min(m_A(a),m_B(\sigma(a),b))$ are monotone under inclusion and the margin order. This statement presupposes that the final laws are valid at their declared type and that the margins have comparable units and interpretations. Other aggregators are permitted if their monotonicity is proved.

Strict local dominance can become equality after union or minimum: a future stage may add a law missing locally, or impose the same tighter margin on both designs. Thus weak global replacement is the correct conclusion.

The exact hypothesis for the particular same-continuation substitution is simply: every continuation feasible after $a_2$ is feasible after $a_1$, and its final objective weakly improves. That condition is necessary and sufficient for this substitution rule. Theorem 10 supplies a structural way to establish it. It is sufficient but not necessary for every possible safe pruning policy; Theorem 9 allows replacement by a different continuation.

### 3.2 Why identical signatures alone are insufficient

Let $\sigma(a_1)=\sigma(a_2)=0$, let both candidates have the same laws and margin, and let local costs be $0$ and $1$. There is one continuation $b$, feasible after either candidate. Suppose its additional cost is $100$ after $a_1$ and $0$ after $a_2$. Then $a_1$ locally dominates $a_2$, yet their global costs are $100$ and $1$. Their signatures are equal, but future cost is not a function of the stated signature. The omitted dependence invalidates pruning.

The sufficient signature must account for future repair costs, reader costs, feasibility, law semantics, warrant flags, normalization data, and every other attribute used by later constraints or objectives. Naming a record an interface does not prove that it has this sufficiency property.

## 4. Typed receipts and composition soundness

### 4.1 What a receipt certifies

A receipt is a finite JSON record with a declared schema version, a receipt identifier, a doctrine tag, an input commitment, typed scope, law claims, exact objective data, norm and scale data, a warrant status, and evidence. The concrete field grammar and supported evidence constructors are specified in SCHEMA.md. The verified contract is selected by the warrant-kernel tag; a descriptive doctrine tag cannot override that contract. The theorem here states the obligations the implementation must discharge; it does not extend the implementation to arbitrary evidence languages.

A receipt can be correctly checked while reporting an obstruction, a failed square, or a degraded cue. Verification of a report is distinct from the positive truth of all reported warrants.

Two provenance modes have different meanings:

* **checked_by_kernel:** the designated kernel has independently checked the stated finite or algebraic obligation from its data and certificate.
* **external_attested:** a stated source supplied the claim; checking its JSON form and content commitment does not verify the source's mathematical conclusion.

A claim with external provenance remains externally attested under composition unless a kernel subsequently checks that exact claim with an applicable proof rule. A raw engine field named valid or verified is data to be interpreted by its adapter, not an additional proof rule. For recognized native contracts, extraction consistency is nevertheless checked: source input hashes and tier fields must agree with the wrapper, and every explicit false or null soundness field in the full native output contributes its canonical field path to the wrapper's degraded list. Preserving a null flag as unestablished does not turn it into a proved negative or positive native assertion. These checks prevent an adapter from misreporting the source; they do not prove every mathematical conclusion in that source.

The provided native adapters target the actual source contracts recorded in the source manifest. Q83 finite-algebra absorption, Q86 geometric feasibility, Q87 finite active-map tiers, and Q88 accessibility cues have different meanings. In particular, absence of A/L/E/U fields in a geometric engine does not authorize inferring absorption. Only claims independently reconstructed by the declared local kernel receive kernel provenance. Source execution and source hashes establish which contract was run; they do not enlarge the kernel's mathematical scope.

### 4.2 Typed finite scope

Fix a root pipeline input $P$ and a finite set $\Omega$ of context names, with an explicit enumeration and a committed universe identifier. A scope is a subset $S\subseteq\Omega$. In the implemented contract, every context name aliases this same fixed checked payload $P$; the names do not denote different execution inputs, geometric regions, or future user actions. Each stage's resolved input is computed from $P$ and its explicit input binding. The universe commitment hashes both the complete root input commitment and the sorted context names. A declaration for a different universe identifier has a different type, even if its context strings happen to match.

More generally, when a stage has its own context type $\Omega_i$ and scope $S_i\subseteq\Omega_i$, an explicit transport $t_i:\Omega\to\Omega_i$ determines the scope applicable at the root:

$$t_i^{-1}(S_i)=\{\omega\in\Omega:t_i(\omega)\in S_i\}.$$

The correct narrowing obligation for a composite using those stages is

$$S_{\mathrm{out}}\subseteq\bigcap_i t_i^{-1}(S_i).$$

In the implemented common-root case, each $t_i$ is the identity on the named root universe, so this reduces to ordinary set intersection. The general transported-scope formula explains how another implementation could type distinct contexts; the delivered grammar does not silently infer those transports. Distinct universe commitments cannot be silently equated. A context name alone does not establish a universal property of a continuous space. A separate checked structural certificate may establish a universal square for the fixed region and metric specified by $P$.

For independent domains, the native scope of a product is $S_1\times S_2$, not $S_1\cap S_2$. To state the same narrowing law for that product, choose root universe $\Omega_1\times\Omega_2$ and use the two coordinate projections as transports. Their inverse-image intersection is exactly $S_1\times S_2$.

### 4.3 Stage-qualified law predicates

Let a certified stage realization consist of its resolved input, output, and declared mathematical interpretation. A trace is a typed tuple of these stage realizations. The serialized trace records stage outputs; the committed root input and receipt dependencies determine the corresponding resolved inputs. A stage law $\ell_i$ is a predicate on the realization at stage $i$, which may itself be a finite algebra, a map, a geometry, or a reader. Its trace law is

$$\widehat\ell_i(\tau)=\ell_i(\operatorname{pr}_i\tau).$$

This is pullback of a predicate along a coordinate projection. A union of stage-qualified law sets denotes conjunction of these trace predicates. It does not assert that all predicates hold of the final stage state.

If a pipeline instead claims that a law survives a map $T:X\to Y$, it must supply the appropriately typed preservation statement

$$\ell_X(x)\Longrightarrow\ell_Y(Tx)$$

for every input in the asserted scope. For finite input scope, exhaustive evaluation can certify it. In a symbolic fragment, an applicable exact proof certificate may certify it. A bare type match or hash match does not.

For example, a source state $x=0$ satisfies the predicate $x=0$, while the map $T(x)=x+1$ sends it to a state that fails the corresponding output predicate. A stage law is therefore not automatically a final-state law. The trace law remains true because it refers to the original stage coordinate. The delivered composition constructors claim trace laws; they do not implement an unrequested general final-state law-preservation language.

Absorbed and enforced law claims remain in their declared evidence channels. Repairing an input into the zero set of a predicate proves that result is legal. It does not prove the predicate holds for every unrepaired input under the declared operations, or that it holds at a different stage. No composition constructor creates an A-tier claim from an E-tier claim merely by relabeling it. Native tier names require the definitions in their source contracts; the receipt algebra does not assume a universal total ordering of tiers.

### 4.4 Norms, units, margins, and exactness

Objective coordinates are comparable only if their labels, directions, units, and interpretations agree. Let a raw radius be $r$ and let a positive coordinate scale denominator be $s$. Its normalized radius is $r/s$; a raw squared radius normalizes to $r^2/s^2$. The receipt's exact_margin field already stores the normalized quantity, so it must not be divided by scale a second time. The separate scale field identifies the normalization used and is checked during comparisons and conversions. Equality of raw numerals is insufficient. Scale zero and negative scale are invalid.

The norm tag identifies the actual norm or distance functional and its state space. A tag for squared $L_2$ distance is not interchangeable with a tag for $L_2$ distance: squared distance has different units and is not itself a norm. Weighted metrics also identify their matrix and coordinate interpretation, rather than using a generic L2 label.

An exact margin value and a certified lower bound are different claim types, distinguished by margin_kind. Rational input data do not make every exact Euclidean distance rational. The distance from $(0,0)$ to $u+v=1$ is $1/\sqrt2$, whereas its squared distance is $1/2$. A rational-only grammar must restrict the supported exact margins, encode squared-distance values with the correct tag, or explicitly certify rational bounds. It cannot relabel a bound as the exact distance. If Pareto selection compares certified lower bounds, its objective is the declared guaranteed margin, not the unknown exact robustness radius. A loose lower bound can change that guarantee frontier relative to the frontier of actual radii.

The implemented reader metric is a separately declared finite labelled codebook $(p_i,\ell_i)$. It is not automatically identified with the reader's state domain, observation map, or task values. Its quantitative statement is the following exact separation calculation. For a norm $N$, put $\delta=\min_{\ell_i\ne\ell_j}N(p_i-p_j)$. Open balls of common radius $r$ around differently labelled sites are pairwise disjoint for every $r\le\delta/2$: intersection would imply $\delta\le N(p_i-z)+N(z-p_j)<2r\le\delta$. For $r>\delta/2$, the midpoint of a closest differently labelled pair belongs to both balls. Thus $\delta/2$ is the exact largest radius with this disjointness property. The stored value is $\delta/(2s)$ for L1 and L_inf, and $\delta^2/(4s^2)$ for L2_squared. If no differently labelled pair exists, the implementation reports the margin as undefined instead of inventing a finite value. This codebook separation theorem does not assert a margin for another task or observation map without an explicit identification.

An explicit conversion may transport a bound. For example, if two norms $N,M$ on the same typed vector space satisfy a verified inequality $M(v)\ge aN(v)$ for every relevant displacement, where $a>0$ is rational, then

$$\inf_{z\in B}M(x-z)\ge a\inf_{z\in B}N(x-z).$$

Therefore an $N$-distance lower bound $\delta$ yields an $M$-distance lower bound $a\delta$. The proof is pointwise application of the norm inequality followed by an infimum. It does not assert equality of exact distances. A conversion also needs the same bad-state set $B$, coordinate transport, and physical units. A kernel may conservatively reject all mismatched tags when it does not implement such certificates.

Product margin aggregation also requires a semantic proof. If the legal product is $C_1\times C_2$, distance is the product $L_p$ metric, and the bad set is the complement of that legal product, then distance to the bad set is the minimum of the coordinate distances: leaving either factor suffices, and any departure has at least the distance to the departed factor's bad set. For an arbitrary coupled legal set, this formula need not hold. The implemented minimum of comparable child margins is a certified uniform bound for independent perturbations at the recorded stages. It is not a robustness radius for perturbing the root input and propagating that perturbation through SERIES; that additional statement would require checked continuity or Lipschitz bounds for the stage maps. A field aggregation rule cannot create such a geometric theorem absent its hypotheses.

The cost vector is a declared rational design-penalty ledger with axes repair, visual, and sequential. Base penalties are input data; supported repair kernels add their exact declared repair objective to the repair axis. Addition and comparison are statements about that ledger. They do not assert that a graph-edge count, an L1 distance, and a quadratic energy are identical physical units.

### 4.5 The four composition constructors

The constructors below produce explicit trace or product outputs and state-qualified claims.

**SERIES.** Verify that every output passed to the next stage has the declared type and exact value, and that the next stage's input commitment binds that value and its contextual parameters. The implemented ports are rational coordinate vectors named point; a bound target is an explicit null slot in the submitted template and receives the exact upstream value before verification. Every adjacent pair in the declared child sequence must have a checked binding. Restrict root scope to the inverse images of every child scope. Retain prior stage claims as trace predicates. The delivered constructor does not claim additional final-state inheritance. Square analysis checks every equation in a declared finite scope, or verifies a supported universal structural certificate. A defect report verifies a specific unequal pair. An explicit synchronization requirement additionally binds the referenced square's region, weights, and projection or action to the actual stage data and requires the universal commuting result. An unattached diagnostic square is not a synchronization certificate for unrelated stages. Requesting synchronization with a defect or mere probe agreement must be rejected.

**PULLBACK.** Form candidate tuples of child states. Check every declared seam equality and bridge constraint as in Theorem 1. A positive joint receipt requires a valid tuple. A negative receipt requires a verified finite or rational-polyhedral infeasibility witness as in Theorem 2, within the supported certificate fragment. Pullback formation alone does not prove nonemptiness.

**PARALLEL_PRODUCT.** Form tuples with the declared coordinate types. Pull back each law along its coordinate projection. The applicable root scope is the intersection of the transported scopes. Independent product claims and a later coupling seam are distinct obligations. Costs or margins are combined only by declared, checked aggregation rules.

**PARETO_SELECT.** First verify the catalog, compatibility, exact objective values, and normalized comparison semantics. Then retain precisely the outcomes with no strict dominator under set inclusion and componentwise numerical order. Tier-tagged stage law guarantees keep A, L, and E distinct; U entries are not positive guarantees. When a receipt denotes alternatives, its unconditional guarantee is the intersection of selected alternatives' guarantees, its reported cost bound is their coordinatewise maximum, and its common margin bound is their minimum. It does not assert that all alternatives execute simultaneously. Exhaustive finite checking proves exactness for that catalog. If a pruned catalog is used, either verify the replacement condition of Theorem 9 or verify the sufficient hypotheses of Theorem 10 and the relevant replacements. A catalog hash identifies that finite catalog; it does not prove that the catalog enumerates every conceivable design.

These constructors reject unknown evidence tags and undefined conversions. Their parameter declarations are part of the committed input, so a change in a seam, objective direction, law identity, tie rule, normalization, or scope universe changes the input being checked.

### 4.6 Warrant flags and provenance propagation

Let a positive warrant flag denote a stated proposition, such as cue soundness on a declared scope. If a composite relies on a child's warrant, it cannot output true when that child reports false. For the simple unconditional propagation rule, the output flag is the conjunction of the applicable child flags and the newly checked composition conditions. Thus any false cue flag persists.

A flag may be true on a strictly smaller scope even if it fails elsewhere, but obtaining this stronger scoped result requires an explicit check over the smaller scope. Silently deleting the false flag or narrowing scope without such a check is not a proof. The conservative constructor that propagates false by conjunction is sound without a recovery rule.

Kernel provenance propagates only across obligations the kernel has checked. If any indispensable positive claim is externally attested, the composite may state that dependency; it may not present the resulting claim as unconditional kernel verification. Negative and degraded receipts can themselves have checked provenance: the checked proposition is that the obstruction or degradation is real.

### Theorem 11 — Inductive receipt soundness

Assume:

1. Strict parsing rejects duplicate JSON keys, floating-point values, nonfinite constants, malformed rationals, invalid types, and unsupported schema or evidence tags.
2. Every accepted atomic kernel certificate implies its declared proposition on its declared finite scope. External claims retain their external provenance.
3. Every composition uses one of the rules above and checks its complete typing, value, seam, scope, law, status, unit, objective, and provenance obligations.
4. The receipt dependency graph is finite and acyclic, with unique identifiers and explicit dependencies.

Then every accepted positive kernel claim in a composed receipt is true on its asserted scope. No composition rule enlarges the applicable child scopes, promotes an enforced law to absorption, silently inherits an unpreserved final-state law, erases a relied-upon false warrant, or compares incompatible objective coordinates. An accepted obstruction or defect claim proves the corresponding failure within its declared scope.

**Proof.** Topologically order the dependency graph. Atomic nodes satisfy the statement by assumption 2. Assume the statement for the predecessors of a composite node.

For SERIES, scope transport makes every invoked child proposition applicable to the root contexts being claimed. Exact value and type checks ensure the verified child relation concerns the actual preceding output. Retained trace laws are true by the induction hypothesis and predicate pullback. Final-state claims are true by the separately checked preservation implications. A square or defect is true by its exact equations or inequations.

For PULLBACK, child legality follows inductively and the checked seams and bridges imply joint legality by Theorem 1. A negative affine or finite witness implies emptiness by Theorem 2.

For PARALLEL_PRODUCT, each coordinate satisfies its child proposition, and predicate pullback makes the conjunction true of the tuple. The checked aggregators establish the numerical claims actually made.

For PARETO_SELECT, the checked feasible catalog supplies the candidate set and objectives. Exhaustive comparisons apply precisely the declared partial order; hence the selected outcome set is its Pareto set. If pruning was applied, Theorem 9 or Theorem 10 establishes equality with the stated unpruned catalog's Pareto outcomes.

Each constructor checks the inverse-image scope inclusion, preserves evidence channels, enforces the warrant rule, and checks objective semantics. External evidence is never used as an atomic kernel proof. This completes induction. $\square$

This is a soundness theorem, not a claim that every mathematically true statement has an accepted receipt. It is conditional on the actual kernel rules satisfying their stated proof obligations. A deliberately small kernel can reject valid but unsupported certificates and remain sound.

### 4.7 Canonical content commitments

Let $C(j)$ be the specified canonical byte serialization of a strictly parsed JSON value $j$. It must be deterministic and injective on the accepted logical JSON-value grammar. Object keys are sorted, separators are fixed, strings have a specified UTF-8 encoding, and no duplicate keys or floats are accepted. Computed rational output values use reduced fraction strings. Submitted rational strings may use distinct accepted spellings for the same rational number; these remain distinct JSON inputs with distinct canonical bytes. Thus this is canonicalization of JSON syntax, not quotienting by rational semantic equality. A receipt body excludes its own digest field. Define

$$h(j)=\operatorname{SHA256}(C(j)).$$

Every receipt binds the exact input value and the exact canonical bodies or digests of its dependencies, as specified by the schema. A verifier recomputes these values; it does not trust a supplied digest merely because it has 64 hexadecimal characters.

### Proposition 12 — Conditional hash-chain binding

Fix a trusted root commitment to a finite receipt dependency graph. Suppose the verifier recomputes every input, output, dependency, and root commitment. If an accepted verification uses changed canonical content but the same trusted root digest, then either the changed content is outside the committed graph, or two distinct canonical committed values have the same SHA-256 digest.

**Proof.** Consider the changed committed value nearest a leaf whose canonical bytes differ. If its recorded digest stays the same, those two byte strings already form a collision. Otherwise its new digest changes the bytes of every directly dependent node that commits it. Follow such a path toward the root. At the first node where bytes change but the digest does not, there is a collision. If none occurs, the root digest changes, contradicting the fixed trusted root. $\square$

Thus hash-based tamper detection is conditional on collision or second-preimage resistance and on having the intended root commitment. It is not an unconditional mathematical injectivity theorem for a fixed-length hash. Recomputing all hashes, including the root, produces a self-consistent new graph. This alone proves neither origin authenticity nor continuity with the old graph. Content commitments also do not make an external engine's unproved claim true; semantic checking remains a separate obligation.

### 4.8 Concrete kernel obligations and their mathematical justification

The delivered kernel uses the following restricted contracts. A broader theorem elsewhere in this document does not add an unsupported input constructor.

**Rational polyhedral repair.** The region is given by $Az\le b$, a rational input point, and positive rational diagonal weights. The repair objective is $\sum_jw_j(z_j-x_j)^2$. Its stationarity equation is therefore $2W(z-x)+A^T\lambda=0$, matching Lemma 4 after the harmless global objective scaling. The checker verifies the primal inequalities, multiplier signs, complementarity, and stationarity. An infeasible result instead supplies nonnegative Farkas multipliers. Equalities can be expressed by opposite inequalities. The ordinary checking path needs no numerical optimizer.

**Finite algebra.** Each sort is a nonempty explicitly enumerated finite set and every operation is a complete typed table. For a supported equation, the kernel evaluates both terms at every assignment of its finitely many variables. Equality on every assignment proves that equation in that declared finite algebra. A failing assignment is an exact counterexample. A missing operation or unsupported sort yields an unsupported claim; it does not prove an identity. This is an exhaustive finite semantic check, not a proof for all algebras of a signature.

**Finite active repair.** Let $S$ be the explicit finite state set, let $N:S\to S$ be the deterministic local normal-form map obtained by following the supplied rules, and let $R:S\to L$ be the selected nearest legal-state map. The checker rejects a local rule cycle and requires a reachable legal target for every state. Hamming and L1 distances are evaluated exactly; unweighted graph distance is obtained by finite breadth-first search. Distance ties select the least declared state index. The active map is $R\circ N$. For a law truth table $\ell:S\to\{\mathrm{false},\mathrm{true}\}$, the checked classification is A when $\ell$ is true on $S$, otherwise L when it is true on $N(S)$, otherwise E when it is true on $(R\circ N)(S)$, and otherwise U. The checker also requires every law true on $N(S)$ to remain true on $(R\circ N)(S)$; native truth on all of $S$ is automatically preserved by maps into $S$. Exhaustive evaluation proves each positive claim and this cumulative preservation condition on the declared finite images. This definition distinguishes the local, external, and active maps; a claim about $R\circ N$ is not a claim about $R$ alone. It is a finite map-image calculus and does not reimplement Q87's unbounded word-normalization binding or rewriting completeness.

**Exact geometry.** For points $p_i\in\mathbb Q^d$, the checker verifies each declared squared edge length by $\|p_i-p_j\|_2^2$. Its edge row acts on a velocity tuple $v$ as $\langle p_i-p_j,v_i-v_j\rangle$. The derivative of the squared-length function is twice this row, so the reported exact matrix rank is the rank of the corresponding linearized length constraints. No additional generic-rigidity theorem is inferred solely from a rank numeral. Orthogonality of a matrix and the equations $Mp_i=p_{\sigma(i)}$ prove symmetry of the point configuration. The checker additionally verifies preservation of the declared undirected edge relation, establishing the corresponding linkage symmetry.

If a selected vertex $p_v$ is placed at a supplied target $a$, the geometry stage translates every vertex by $t=a-p_v$. The differences $(p_i+t)-(p_j+t)=p_i-p_j$ prove exact preservation of every edge length and every row of the rigidity matrix, hence its rank. If $Mp_i=p_{\sigma(i)}$ before translation, the translated symmetry is the affine isometry

$$g_t(x)=Mx+(t-Mt),$$

because $g_t(p_i+t)=Mp_i+t=p_{\sigma(i)}+t$. The translated configuration need not be invariant under the unshifted linear map $M$. A synchronization certificate must bind the actual action it claims, including an affine offset when that offset is relevant to the claimed map. A matrix-only square certifies the linear action stated by its own data. Accordingly, the delivered synchronization rule rejects attachment of such a square to a geometry action with nonzero affine offset.

**Finite readers.** For an observation map $o:S\to O$ and task $t:S\to T$, adequacy means that some decoder $d:o(S)\to T$ satisfies $t=d\circ o$. The proof of Theorem 7, with $t$ in place of $\pi\rho$, gives the exact criterion $o(s)=o(s')\Rightarrow t(s)=t(s')$. Pair enumeration decides it and supplies a counterexample pair when false. A cue is sound exactly when every state at which it fires satisfies its declared truth predicate. The affine point-view computation and the labelled-codebook margin are additional exact calculations on their explicitly supplied data. Their relation to a reader task is not inferred from a descriptive name.

**Squares.** A finite square is checked at every index of its supplied tables; that check certifies the square, not separate legality or optimality of a table called rho. Rational repair squares check KKT witnesses at every declared probe. Universal projection commutation is accepted under the sufficient syntactic certificate that each constraint row involves only the retained coordinates or only the discarded coordinates; this proves product splitting. Universal symmetry commutation is accepted when the matrix is isometric for the declared weights and transforms the normalized halfspace rows into the same set. Invertibility then gives equality of legal sets. These are sufficient structural certificates. Failure of a sufficient certificate does not prove noncommutation. If all probes agree without such a certificate, the result is probe agreement; an unequal probe is an exact defect. For a requested projection synchronization, the kernel additionally compares the square's region and weights with the resolved repair input and checks that the designated reader is exactly the first-coordinate projection with zero offset. For a requested symmetry synchronization it compares the designated action matrix. The relevant stage identifiers must be actual children. This binds the theorem to the declared stages instead of accepting an unrelated commuting example. SERIES without such a requirement makes no promise that every separately definable order of its operations commutes.

**Finite catalog and receipt materialization.** The catalog calculation enumerates the full interface-compatible Cartesian product, computes the declared objectives, and compares the exact and interface-pruned Pareto outcome sets. It treats the stated interface as the full continuation key of that input model. The receipt materializer derives every receipt field from the root input, exact evidence, and preceding records. The ordinary checker reconstructs that derivation and compares the entire submitted bundle with the reconstruction. It does not accept a claimed scope, law set, status, or digest without checking the corresponding derived value. The compiler may call this trusted materializer after producing certificates; that is one semantic kernel, not two independently implemented semantic kernels. Certificate verification remains independent of the producer's optimization search and does not invoke the producer or a sibling module.

## 5. Decidability and honest negative boundaries

The terminating fragments proved here are finite enumerated domains; finite maps and transition graphs; rational affine feasibility and its exact dual certificates; rational positive definite quadratic projection onto rational polyhedra; finite catalog dominance; strict finite receipt parsing and acyclic composition; and any additional evidence constructor for which the kernel supplies its own terminating, sound decision procedure.

There are three distinct tasks:

1. Checking a supplied finite witness, rational assignment, or rational dual identity.
2. Deciding existence within the stated finite or rational-affine fragment.
3. Synthesizing models, repairs, or diagrams over arbitrary infinite theories.

The proofs above establish the first two only in their stated fragments. They do not establish a general decision procedure for the third. The [canonical Q83 resolution, scope caveats](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/archive/docs/research/addressed/Q83.md) distinguishes its finite A/U calculus, supported exact arithmetic fragments, and finite candidate frontiers from unsupported synthesis languages. The [canonical Q87 resolution, Theorem 2.3](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab43a735cedd2966a8cad8963060574f0dae/archive/docs/research/addressed/Q87.md) states a halting reduction for native absorption over arbitrary computably presented infinite media. These are distinct boundaries: the latter reduction has the language and quantifiers stated there and is not automatically a theorem about every other synthesis language. The exact source contracts and integration revisions are recorded in INTEGRATION.md. Using an adapter does not bypass either boundary.

### Theorem 13 — No general solver for arbitrary infinite effective doctrines

There is no terminating algorithm that decides joint realizability for every finitely described diagram whose local state domains may be infinite and whose local membership predicates are computable.

**Proof.** Given a program $M$ and its input $w$, define one doctrine with state domain $\mathbb N$ and legal set

$$L_{M,w}=\{t\in\mathbb N:M\text{ halts on }w\text{ within }t\text{ computation steps}\}.$$

For any supplied $t$, membership is decidable by a bounded simulation. The doctrine has a finite effective description obtained from $M,w$. Its legal set is nonempty exactly when $M$ halts on $w$. A general realizability decider would therefore decide halting.

For completeness, no halting decider exists: if $H(p,w)$ decided whether program $p$ halts on input $w$, construct a program $D(s)$ that loops forever when $H(s,s)$ says halt and halts when it says do not halt. Let $d$ be the program description of $D$. Either answer from $H(d,d)$ contradicts the specified behavior of $D(d)$. Thus $H$ cannot exist.

The one-doctrine construction is a special case of a finite coupled diagram. If a fixed number of doctrines is required, add any number of singleton legal doctrines and constant interface maps; joint realizability remains equivalent to nonemptiness of $L_{M,w}$. This proves the claim without making any assertion about rational polynomial solvability. $\square$

This reduction does not affect checking a supplied finite halting trace, or the terminating affine and finite fragments above. It separates witness verification from unbounded existence search.

In particular, an arbitrary finite list of polynomial equations over rational unknowns is not a rational affine system. Fourier–Motzkin elimination does not decide its feasibility. Integer Diophantine undecidability does not by itself prove the same assertion with unrestricted rational unknowns: allowing rational solutions changes the problem. Rational polynomial solvability is a separate arithmetic decision problem. No claim about its current global research status, and no result about it, is needed for Q91. For the distinction between integer, rational, and first-order definability problems, see Bjorn Poonen, [Characterizing integers among rational numbers with a universal-existential formula](https://math.mit.edu/~poonen/papers/ae.pdf), introduction and Theorem 1.1. This is a reference for the distinction, not an assertion that a historical status statement is current.

Nor does a finite commutation table prove equality on an infinite ambient domain. Nor does a finite Pareto catalog prove global optimality over an unenumerated design class. Nor does a signed or hashed receipt turn an unverified external engine into a proof kernel. Every accepted statement must retain the quantifiers, domain, provenance, and units its evidence actually supports.

## 6. Obligations discharged by the examples and the frozen experiment

The mathematical examples establish distinct facts and should be read at their exact strength:

| Obligation | Exact evidence |
|---|---|
| Joint legality | Theorem 1 and checked seam/bridge predicates |
| Locally feasible, globally empty coupling | Three-equation triangle, proper-subset witnesses, multiplier $(-1,-1,-1)$ |
| Symmetry-equivariant repair | Theorem 5 with checked isometry, invariant legal set, and uniqueness |
| Weighted symmetry failure | Input $(0,0)$, outputs $(4/5,1/5)$ and $(1/5,4/5)$ |
| Coupled repair–projection failure | Input $(2,2)$, projected values $1$ and $2$ |
| Product commutation | Theorem 6; full-domain necessity also proved |
| Quotient descent | Theorem 7, with prescribed repair agreement checked separately |
| Local pruning failure | Theorem 8's two-stage finite catalog |
| Safe pruning | Theorems 9 and 10, with finite comparison or verified replacements |
| Typed receipt composition | Theorem 11 under the declared kernel obligations |
| Content binding | Proposition 12, conditional on the intended root and hash resistance |

A freeze manifest commits files before the holdout is selected. Unchanged manifest entries after the run establish equality of the committed file bytes, subject to the same hash qualification. A successful first run on an unseen finite instance is evidence that the frozen implementation handled that instance without revision. It is neither a proof of universal software correctness nor a substitute for the mathematical hypotheses above. The holdout is to be selected only after this proof file, the schema, compiler, checker, and other declared frozen files have been committed by the freeze procedure.
