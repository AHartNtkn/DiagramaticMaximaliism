# Stochastic views and visual inference under perturbation

## Scope

This document treats a finite state set, finite action and observation alphabets, rational Markov matrices or explicitly listed relations, deterministic quotient views, and explicitly supplied rational linear laws. Its general geometric statements apply to arbitrary subsets of a metric display space; the executable geometric fragment is stated separately in the geometry supplement and schema.

The formulas below depend on the following distinctions.

1. The safe-resolution threshold is an **extended-real infimum**. It need not be rational, and a finite supremum need not itself be a safe radius.
2. Zero distance need not mean finite boundary contact without suitable compactness hypotheses.
3. Support trace equivalence, exact distributional trace equivalence, and bisimulation are different equivalences. A coarsest bisimulation refinement is not an algorithm for either trace equivalence.
4. Exact trace probabilities determine support traces. Thus the reverse separation—different support traces but equal exact trace laws—is impossible for the same observation protocol.
5. Three-valued reporting has a precise advantage when abstention is allowed and truth on an entire perturbation ball is required. It cannot strictly dominate every binary display independently of the performance coordinates and admissible binary semantics.
6. The always-false, empty positive cue is sound at every radius. A resolution impossibility must demand complete, truthful discrimination, or a specified nonempty set of positive tasks.
7. The partition fibre theorem concerns deterministic quotient views. For a stochastic observation channel the exact condition is a linear feasibility problem, not just equality on fibres.
8. Rational linear kernel repair has rational optima. Arbitrary nonlinear convex repair need not.

These corrections do not weaken the finite decision procedures below: each procedure has a precise complete input class and an independently checkable certificate. A Markov action supplies one kernel, while a relational action supplies a successor set. A mixed model with an unobserved nondeterministic choice among probability distributions would additionally need scheduler semantics; the engine does not silently choose such a semantics.

## 1. State, action, repair, and observation semantics

Let $X$ be a nonempty finite set of configurations, $M\subseteq X$ the legal configurations when legality is required, $A\subseteq A^+$ the base and enlarged action alphabets, and $O:X\to Y$ a finite observation map. An enlarged observation $O^+:X\to Y^+$ must refine $O$: some map $h:Y^+\to Y$ satisfies $O=hO^+$. Tasks are maps or predicates on $M$, with their declared semantics held fixed when views are changed.

A rational Markov action is a matrix $K_a\in\mathbb Q_{\ge0}^{X\times X}$ with $K_a\mathbf1=\mathbf1$. Row distributions act on the right: $(\mu K_a)(z)=\sum_x\mu(x)K_a(x,z)$. A relational action is $F_a:X\to\mathcal P(X)$. Empty successor sets are permitted and mean that no continuation with that action exists. Deterministic actions $f_a:X\to X$ embed by

\[
K_a(x,z)=\mathbf1_{z=f_a(x)},\qquad F_a(x)=\{f_a(x)\}.
\]

An unavailable stochastic action may instead be modeled by a distinguished, observably labeled failure state; it must not be silently represented by a row whose sum is zero.

A stochastic retraction onto $M$ is a kernel $R:X\to\Delta(M)$ satisfying $R(m)=\delta_m$ for every $m\in M$. A relational retraction has $R(x)\subseteq M$, with $R(m)=\{m\}$; require nonempty $R(x)$ if total repair is intended. After extending the codomain to $X$, both satisfy $R^2=R$. The converse fails for Markov kernels: the matrix whose every row is the same non-Dirac distribution is idempotent, but fixes no state by its Dirac distribution. Thus the executable retraction constraints are support on $M$ **and** Dirac rows on $M$.

## 2. Exact linked-view commutation

### Theorem 2.1 — stochastic quotient criterion

Let $\pi:X\twoheadrightarrow B$ be a surjection and let $P\in\{0,1\}^{X\times B}$ have $P_{xb}=\mathbf1_{\pi(x)=b}$. For a Markov kernel $K$, the following are equivalent:

1. There is a Markov kernel $k:B\to\Delta(B)$ with $KP=Pk$.
2. For all $x,x'$ with $\pi(x)=\pi(x')$, and every $b\in B$,

   \[
   \sum_{z:\pi(z)=b}K(x,z)=\sum_{z:\pi(z)=b}K(x',z).
   \tag{2.1}
   \]

When these conditions hold, $k$ is unique and

\[
k(b,c)=\sum_{z:\pi(z)=c}K(x,z)\quad\text{for any }x\in\pi^{-1}(b).
\tag{2.2}
\]

**Proof.** The $(x,c)$ entry of $KP$ is the left-hand block sum; the same entry of $Pk$ is $k(\pi(x),c)$. Equality implies (2.1). Conversely, (2.1) makes (2.2) independent of the chosen $x$. Its entries are nonnegative, and summing over $c$ gives $\sum_zK(x,z)=1$. Thus it is a Markov kernel, satisfies the matrix equation, and is the only possible one. Multiplying $KP=Pk$ on the left by any initial row distribution proves commutation for every initial distribution. ∎

This is strong lumpability, including independence from the initial distribution; the block-sum criterion is the Kemeny–Snell criterion restated in [Tian and Kannan, Theorem 2.3](https://people.nmsu.edu/jtian/publications/2006-3.pdf).

The countercertificate is a source pair $x,x'$ in one fibre, a target fibre, and its two unequal rational block sums. A supplied quotient $k$ is checked directly against $KP=Pk$; existence of some quotient and correctness of a supplied quotient are separate questions.

### Theorem 2.2 — relational quotient criterion

There exists $f:B\to\mathcal P(B)$ satisfying

\[
\pi(F(x))=f(\pi(x))\quad\text{for all }x
\tag{2.3}
\]

if and only if $\pi(x)=\pi(x')$ implies $\pi(F(x))=\pi(F(x'))$. The descended relation is unique. Equivalently, whenever $x\sim x'$ and $x\mathrel F z$, there is $z'$ with $x'\mathrel F z'$ and $z\sim z'$, and the same condition holds after interchanging $x,x'$, where $\sim=\ker\pi$.

**Proof.** If (2.3) holds, both image sets equal $f(\pi(x))$. Conversely, equality on fibres defines $f(b)$ using any preimage of $b$. Membership of a target class is exactly the stated existential matching property in each direction. ∎

The result applies simultaneously to any finite family of action and repair relations. It is a bisimulation condition because it matches successor equivalence classes at each step, rather than merely comparing completed trace languages.

### Theorem 2.3 — unique coarsest simultaneous stable enrichment

Fix an initial partition $\mathcal P_0$ of $X$, for example the fibres of one view or the common refinement of several required views and task observations. For any partition $\mathcal P$, refine each block using the signatures

\[
\left([x]_{\mathcal P},\ (K_a(x,D))_{a\in A^+,\,D\in\mathcal P}\right)
\tag{2.4}
\]

in the Markov case, or

\[
\left([x]_{\mathcal P},\ (\mathbf1_{F_a(x)\cap D\ne\varnothing})_{a\in A^+,\,D\in\mathcal P}\right)
\tag{2.5}
\]

in the relational case. Here all declared transition labels $a$ are used and $K_a(x,D)=\sum_{z\in D}K_a(x,z)$. Iterate until no split occurs.

The iteration terminates after at most $|X|-|\mathcal P_0|$ strict rounds. Its final partition $\mathcal P_*$ is stable for every declared transition and is the unique coarsest stable partition refining $\mathcal P_0$. Consequently its quotient view is the least informative *deterministic* enrichment of the initial view that supports all requested descended transitions.

**Proof.** Each strict round increases the number of nonempty blocks, which is bounded by $|X|$. At termination, the signatures are constant within every block, so Theorem 2.1 or 2.2 applies to each transition. Let $\mathcal Q$ be any stable partition refining $\mathcal P_0$. Inductively assume $\mathcal Q$ refines $\mathcal P_i$. Every $D\in\mathcal P_i$ is a union of $\mathcal Q$-blocks. Markov masses into $D$ are sums of masses into those blocks and therefore constant on each $\mathcal Q$-block. Relational reachability of $D$ is the disjunction of reachability of those blocks and has the same constancy. Hence $\mathcal Q$ also refines $\mathcal P_{i+1}$. At termination every stable enrichment refines $\mathcal P_*$, proving coarseness and uniqueness. ∎

This is a direct finite proof in the coarsest-partition tradition of [Paige and Tarjan](https://doi.org/10.1137/0216062). It does not assert a particular asymptotic bound for the straightforward implementation.

**Minimality certificates.** Supply every partition stage. A checker verifies that each next partition is *exactly* the equivalence of the corresponding signature, and that the final stage is stable. The induction in the proof then certifies coarseness, not just stability. Each split has a source pair, transition label, prior target block, and unequal masses or Boolean reachability values.

**Observable form of a split certificate.** Define characteristic predicates for the initial view classes. Inductively, a new block is definable by its previous block predicate and equalities $\Pr_a(\varphi_D)=q$ for all previous blocks $D$, or by Boolean combinations of $\langle a\rangle\varphi_D$ in the relational case. Rational threshold tests also distinguish unequal masses. Thus every split has a finite *branching modal* certificate. Such a certificate need not be a single action/observation trace. The chosen observation language must admit these probability or successor tests before calling them directly available reader observations.

### Counterexample 2.4 — stable refinement is stronger than trace equivalence

Use seven states $x,y,p,q,r,t,f$, one action $a$, and observations

\[
O(x)=O(y)=S,\quad O(p)=O(q)=O(r)=A,\quad O(t)=T,\quad O(f)=F.
\]

Set

\[
x\to p,\quad y\to\tfrac12q+\tfrac12r,\quad
p\to\tfrac12t+\tfrac12f,\quad q\to t,\quad r\to f,
\]

with $t,f$ absorbing. Every finite observation history from $x$ and $y$ has the same probability: the first successor has label $A$, and the next label is $T$ or $F$, each with probability $1/2$, and then remains constant. Nevertheless $p,q,r$ split immediately by their $T/F$ masses; $x,y$ then split because their masses into $\{p\}$ are $1$ and $0$. Replacing each positive-probability edge by a relational edge gives equal support trace languages from $x,y$, while the relational bisimulation refinement still separates them.

### Proposition 2.5 — stochastic and set-valued views

For a stochastic view $V\in\mathbb Q_{\ge0}^{X\times Y}$ with $V\mathbf1=\mathbf1$, linked-view commutation is

\[
RV=Vr,\qquad r\ge0,\qquad r\mathbf1=\mathbf1.
\tag{2.6}
\]

This is necessary and sufficient by the meaning of composing Markov kernels; it is a rational linear feasibility problem in the entries of $r$. Equal rows of $V$ must give equal rows of $RV$, but that condition is insufficient. For example,

\[
V=\begin{pmatrix}1&0\\1/2&1/2\end{pmatrix},\qquad
R=\begin{pmatrix}0&1\\1&0\end{pmatrix}
\]

have distinct view rows, so the row-equality condition is vacuous. The equation forces

\[
r=V^{-1}RV=\begin{pmatrix}1/2&1/2\\3/2&-1/2\end{pmatrix},
\]

which is not Markov. The deterministic-view fibre theorem therefore does not generalize by replacing fibres with equality of channel rows. One can compare channel enrichments by stochastic postprocessing, but Theorem 2.3 makes no least-enrichment claim in that larger order.

For a relational view $H\subseteq X\times Y$, exact commutation is equality $RH=Hr$ of relational compositions, equivalently Boolean matrix products. On finite sets existence of $r\subseteq Y\times Y$ is decidable by finite enumeration. Again, the deterministic-view refinement theorem does not apply without a specified enrichment order and additional proof.

## 3. Four epistemic protocols and strict inclusions

### 3.1 Protocol definitions

Let $\operatorname{Reach}_A(x)$ use positive-probability edges in the Markov case and listed edges in the relational case, allowing the empty action word. Define

\[
E_0(x)=O(x),\qquad
E_1(x)=\bigl(O(x),\{O(z):z\in\operatorname{Reach}_A(x)\}\bigr).
\tag{3.1}
\]

The reachability statistic is an unordered **set**, with no multiplicities, action indices, visit counts, or probabilities. In this submission $E_0^{\mathrm{dist}}=E_0^{\mathrm{supp}}$ and $E_1^{\mathrm{dist}}=E_1^{\mathrm{supp}}$: the distributional reader receives exact probabilities first at the history levels. This explicit choice preserves Q100's deterministic protocol. There is no probability distribution intrinsically determined by an unordered reachable set; a random exploration and stopping policy would be additional input.

A history is $\tau=y_0a_1y_1\cdots a_ky_k$. For a Markov system, let $D_y$ be diagonal with $D_y(z,z)=\mathbf1_{O(z)=y}$, and define

\[
P_x(\tau)=e_xD_{y_0}K_{a_1}D_{y_1}\cdots K_{a_k}D_{y_k}\mathbf1.
\tag{3.2}
\]

Its support predicate is $P_x(\tau)>0$. For relations, support means existence of a state path with the indicated action edges and observations. Define $E_2^{\mathrm{supp}}(x)$ to be the language of supported histories over $A,O$, and $E_2^{\mathrm{dist}}(x)$ to be the full function $\tau\mapsto P_x(\tau)$. Define $E_3$ analogously over $A^+,O^+$. In the implementation an enlarged label is the ordered pair of the base and coupled-view labels, so $O$ is a deterministic projection of $O^+$.

For each protocol $i$, write $x\sim_i x'$ for equality of its information. Define its epistemic family $\mathcal E_i$ as all predicates on $X$ that are constant on every $\sim_i$-class. These are exactly the yes/no tasks determined by that protocol.

### Theorem 3.2 — hierarchy and inclusion of deterministic systems

For either support or exact-distribution semantics,

\[
\sim_3\subseteq\sim_2\subseteq\sim_1\subseteq\sim_0,
\qquad
\mathcal E_0\subseteq\mathcal E_1\subseteq\mathcal E_2\subseteq\mathcal E_3.
\tag{3.3}
\]

All three adjacent inclusions are strict in the class of finite systems. They need not be strict in every particular system. Every deterministic system embeds as specified in §1, and the support and exact-distribution protocols then coincide.

**Proof.** $E_1$ explicitly retains $E_0$. The initial label and every reachable label can be recovered from the history language. Exact history probabilities determine that language by positivity. Enlarged histories determine base histories by restricting actions to $A$ and summing over the finitely many refined observation histories with the specified base labels. For support, replace summation by existence. Therefore equality at the higher protocol implies equality at the lower one. Predicates constant on coarser classes are constant on finer classes. For deterministic transitions each possible history has probability $1$, and every other history has probability $0$, so probabilities add no information beyond support. The strict examples below complete the proof. ∎

### 3.3 Explicit strictness witnesses

Every transition row is stated; each example is a total deterministic system with three states $x,y,z$ and $O(x)=O(y)=0, O(z)=1$.

| Strict inclusion | Base transition $a$ | Enlarged transition | Equal information for $x,y$ | Distinguishing information |
|---|---|---|---|---|
| $\mathcal E_0\subsetneq\mathcal E_1$ | $x\mapsto z, y\mapsto y, z\mapsto z$ | None | Initial label $0$ | Reachable label sets $\{0,1\}$ versus $\{0\}$ |
| $\mathcal E_1\subsetneq\mathcal E_2$ | $x\mapsto z, y\mapsto x, z\mapsto z$ | None | Initial $0$, reachable set $\{0,1\}$ | History $0a1$ from $x$, not from $y$ |
| $\mathcal E_2\subsetneq\mathcal E_3$ | Identity on all states | $b:x\mapsto z, y\mapsto y, z\mapsto z$ | Every base history $0a0a\cdots0$ | Enlarged history $0b1$ |

The last example uses the advertised enlarged action alphabet; an analogous example can use a genuinely finer view instead. Disjoint unions with observation tags separating the three examples yield one system with all three strict inclusions simultaneously.

### Theorem 3.4 — support is strictly weaker than exact probabilities

Use states $x,y,t,f$, with $O(x)=O(y)=S, O(t)=T, O(f)=F$. Let $t,f$ be absorbing and

\[
K_a(x)=\tfrac13\delta_t+\tfrac23\delta_f,\qquad
K_a(y)=\tfrac23\delta_t+\tfrac13\delta_f.
\tag{3.4}
\]

Then $x,y$ have the same initial observation, the same $E_1$ statistic, and the same supported histories of every finite length. They have different exact history laws, since $P_x(SaT)=1/3\ne2/3=P_y(SaT)$.

**Proof.** The only nonempty histories after the initial $S$ choose either $T$ or $F$ on the first step and repeat it thereafter; both choices have positive probability from both states. The displayed one-step probabilities are unequal. ∎

This is a strict separation between observation semantics **within a stochastic model**. It does not assert that stochastic systems uniformly solve more tasks than every deterministic presentation: the comparison fixes the available observations, actions, and resources. Static display of the entire transition matrix would change those resources. Conversely, a static observation difference already gives a different length-zero history, so interaction cannot erase a distinction retained by the protocol.

Exact probability information here is an ideal mathematical statistic derived from the rational specification. A finite sample sequence does not itself determine an arbitrary rational probability exactly. Pairwise distinguishability also does not assert successful identification during one reset-free experimental run.

## 4. Complete finite trace algorithms and their certificates

### Theorem 4.1 — exact distributional equivalence by a finite linear span

For a fixed observation map $O$, define the full-history vectors

\[
v_{y_0a_1y_1\cdots a_ky_k}
=D_{y_0}K_{a_1}D_{y_1}\cdots K_{a_k}D_{y_k}\mathbf1,
\qquad
W=\operatorname{span}_{\mathbb Q}\{v_\tau:\tau\text{ is a finite history}\}
\subseteq\mathbb Q^X.
\tag{4.1}
\]

The implementation seeds its basis with the nonzero indicator vectors $D_y\mathbf1$ and repeatedly adds $D_yK_av$ when linearly independent of the retained vectors. It records the corresponding history by prepending the observation $y$ and action $a$. This process retains at most $|X|$ vectors, terminates after finitely many rational elimination steps, and yields a basis of $W$. Two states have equal exact trace laws if and only if their coordinates agree in every retained basis vector; length-zero observation distinctions are already included.

**Proof.** The seeds are exactly the length-zero histories. If $v=v_\tau$, then $D_yK_av$ is the vector of the history formed by prepending $y,a$ to $\tau$. Thus every retained vector is a full-history vector. There can be at most $|X|$ independent vectors. At termination the retained span includes all seeds and is invariant under each $D_yK_a$. Induction on history length then shows that it includes every $v_\tau$, so it equals $W$. The difference functional $e_x-e_{x'}$ vanishes on every history vector exactly when it vanishes on a basis. Equation (3.2) identifies these coordinates with trace probabilities. ∎

The initial indicators have rank $r=|O(X)|$. The spans generated by histories with at most $j$ actions either strictly increase or remain unchanged thereafter. Consequently every inequivalent pair has a separating history with at most $|X|-r$ actions; the weaker bound $|X|-1$ is valid uniformly. Breadth-first processing of independent generators realizes this bound.

For equality certification, a checker recomputes every retained vector from its reported history, checks independence, checks that each $D_y\mathbf1$ is in the span, and checks closure under every $D_yK_a$. It then checks equality of state coordinates. For inequality certification, direct multiplication of the separating history suffices. The checker may instead independently reconstruct the closed span.

An equivalent formulation seeds $\mathbf1$ and closes under $K_aD_y$, treating equality of the initial observation separately. That formulation spans suffix-history probabilities; the implementation uses the full-history formulation above. Confusing the two multiplication orders would give incorrect word provenance.

This is the finite-dimensional mechanism underlying weighted-automaton equivalence; [Tzeng's original paper](https://doi.org/10.1137/0221017) establishes polynomial-time equivalence for finite probabilistic automata. No probabilistic-equivalence undecidability claim applies to this exact finite problem.

**Extension to emitted stochastic observations.** If each observation is sampled from a rational channel $V:X\to\Delta(Y)$, conditionally independently given the current state, replace $D_y$ by the diagonal emission matrix $E_y(x,x)=V(x,y)$. The same proof uses seeds $E_y\mathbf1$ and closure under $E_yK_a$; these matrices need not be idempotent. Alternatively, replace the state set by $X\times Y$, use deterministic observation $(x,y)\mapsto y$, transition
\[
K'_a((x,y),(x',y'))=K_a(x,x')V(x',y'),
\]
and initial distribution $\iota_x(x',y')=\mathbf1_{x=x'}V(x,y')$. Expanding the finite product gives exactly the emitted-observation history law. This reduction requires the stated independent-emission semantics. The delivered schema's history fields use deterministic observations; its arbitrary-channel requests decide $RV=Vr$ rather than silently introducing a different noisy-observation history protocol.

### Theorem 4.2 — exact support equivalence by subset pairs

For $S\subseteq X$, define

\[
T_{a,y}(S)=\{z:O(z)=y,\ \exists s\in S\text{ with }s\mathrel{F_a}z\},
\tag{4.2}
\]

where $s\mathrel{F_a}z$ means $K_a(s,z)>0$ in the Markov case. If initial observations differ, the length-zero history separates the states. Otherwise start from $(\{x\},\{x'\})$ and explore the deterministic successor relation

\[
(S,T)\mapsto(T_{a,y}(S),T_{a,y}(T))
\tag{4.3}
\]

for every $a,y$. The support languages differ exactly when a reachable pair has precisely one empty member.

**Proof.** Induction on the read word shows that each subset is exactly the set of possible current states after that word from the corresponding start. The word is supported exactly when this subset is nonempty. There are at most $2^{|X|}\cdot2^{|X|}=4^{|X|}$ subset pairs. Exhaustive reachability therefore terminates and proves either a mismatch or equality for all words. ∎

A predecessor chain yields a separating word. For an equality certificate, supply the reachable subset-pair set; a checker verifies the initial pair, transition closure, and the absence of an empty/nonempty mismatch. It may independently reconstruct the entire reachable set. The algorithm compares trace languages, including histories that merge multiple possible state paths; it does not replace them by a bisimulation partition.

## 5. Distributional law absorption relative to native interfaces

### 5.1 Formal tiering

Fix a subject signature and laws, a declared family of raw configurations $Q$, semantic reading $d$, native constructors and operations $\mathsf N$, admitted local rule schemes $\mathsf R$, and external evaluator or repair protocols $\mathsf E$. A realization protocol must satisfy the declared input, preparation, operation, and raw export contracts, not merely print a desired truth value.

Let $\mathsf{Real}_0(L)$ mean that the law package is realized with native protocols alone; $\mathsf{Real}_1(L)$ permits the declared local rules as well; and $\mathsf{Real}_2(L)$ additionally permits the declared external protocols. These classes are increasing. Define

\[
\begin{array}{ll}
\mathsf A:&\mathsf{Real}_0(L),\\
\mathsf L:&\mathsf{Real}_1(L)\text{ and not }\mathsf{Real}_0(L),\\
\mathsf E:&\mathsf{Real}_2(L)\text{ and not }\mathsf{Real}_1(L),\\
\mathsf U:&\text{not }\mathsf{Real}_2(L).
\end{array}
\tag{5.1}
\]

For an ambient invariant, every native well-formed configuration must satisfy the law, and every admitted native action must preserve it. Saying “a configuration is well formed exactly when an arbitrary semantic verifier accepts it” does not by itself prove geometric absorption: that verifier is part of preparation and must be charged to its declared tier. Tiering is invariant under renaming and under isomorphisms transporting *all* declared structures, because transporting a protocol and its proof preserves each realization condition. The tier therefore depends on the declared interface.

The following constructions give concrete native laws; they do not declare every property of a probability model ambient merely because the model uses a simplex.

### Theorem 5.2 — simplices, normalized partitions, and mass

On a finite outcome set $I$, define

\[
\Delta_I(\mathbb Q)=\{p\in\mathbb Q^I:p_i\ge0,\ \sum_i p_i=1\}.
\]

Use normalized partitions as native configurations: rational endpoints $0=s_0\le s_1\le\cdots\le s_n=1$, with segment $i$ assigned outcome $i$, and read $p_i=s_i-s_{i-1}$. This has exact semantic coverage of rational distributions and ambiently absorbs nonnegativity and total mass one. Native disjoint union of outcome regions realizes event addition; grouping labels realizes marginalization; native convex subdivision realizes rational mixtures.

**Proof.** Differences of ordered endpoints are nonnegative; their sum telescopes to $s_n-s_0=1$. Conversely, cumulative sums of any rational probability vector supply valid endpoints. Measures of disjoint labeled unions add by summing their disjoint segment lengths. Grouping a partition by a map $f:I\to J$ gives $f_*p(j)=\sum_{i:f(i)=j}p_i$, whose total is one. For a rational mixture, cut the unit interval into pieces of lengths $\alpha_k$, install a scaled copy of partition $p^{(k)}$ in piece $k$, and group equal labels. Its $i$-mass is $\sum_k\alpha_kp_i^{(k)}$. ∎

The same proof works with area-one rectangular partitions by taking each segment times a unit interval. Label sets and areas must be derived from the same partition; independently stored printed marginal numbers do not inherit the consistency equation.

For any row-stochastic $K$, direct summation gives

\[
\sum_j(pK)_j=\sum_i p_i\sum_jK_{ij}=1.
\tag{5.2}
\]

Thus a native stochastic splitter followed by label merging preserves mass. This gives no automatic conservation of a different quantity $v$: that law requires $Kv=v$ or another explicitly stated invariant.

### Theorem 5.3 — couplings and marginal consistency

For fixed rational marginals $p\in\Delta_I, q\in\Delta_J$, set

\[
\Gamma(p,q)=\{\gamma\ge0:\sum_j\gamma_{ij}=p_i,\ \sum_i\gamma_{ij}=q_j\}.
\tag{5.3}
\]

It is a nonempty bounded rational polytope: $p_iq_j$ is feasible and $0\le\gamma_{ij}\le1$. Row/column summation of one joint mass assignment ambiently realizes marginalization. There is also an explicit native matching construction with exact coverage of all rational couplings and fixed marginals, so this claim need not rely on an external membership test.

**Proof of the native construction.** Choose a positive common denominator $N$. Make $Np_i$ left tokens labeled $i$, $Nq_j$ right tokens labeled $j$, and a perfect matching of the $N$ left tokens to the $N$ right tokens. Assign mass $1/N$ to each matched pair. Define $\gamma_{ij}$ as the number of matching edges with endpoint labels $i,j$, divided by $N$. Every left and right token has exactly one edge, so row and column masses are $p,q$ for every native matching. Given a rational $\gamma\in\Gamma(p,q)$, enlarge $N$ so all $N\gamma_{ij}$ are integers, then allocate exactly that many edges between the two label groups. Counts agree with the available tokens by the marginal equations, so a matching exists. Native rewiring of a perfect matching preserves every token's degree and therefore both marginals. ∎

This construction is semantically surjective and deliberately permits distinct matchings with the same joint law. It does not claim one-to-one coverage. Its coordinates or token ordering are layout choices rather than semantic order on the outcomes. The transport-polytope formulation and its optimization context are treated in [Peyré and Cuturi, *Computational Optimal Transport*](https://arxiv.org/abs/1803.00567).

### Theorem 5.4 — stochastic dominance as a support-constrained coupling

Let $I=\{v_1<\cdots<v_n\}$ be a finite totally ordered set. A distribution $p$ is first-order stochastically dominated by $q$ if

\[
\sum_{i=k}^n p_i\le\sum_{i=k}^nq_i\quad(1\le k\le n).
\tag{5.4}
\]

This holds if and only if a coupling $\gamma\in\Gamma(p,q)$ exists with $\gamma_{ij}=0$ whenever $v_i>v_j$. For rational $p,q$, such a coupling can be rational.

**Proof.** An ordered coupling satisfies $\mathbf1_{X\ge v_k}\le\mathbf1_{Y\ge v_k}$ pointwise; taking finite sums proves (5.4). Conversely, let $P_k=\sum_{i\le k}p_i,\ Q_k=\sum_{i\le k}q_i$. The tail inequalities give $P_k\ge Q_k$ for every $k<n$. Partition $[0,1)$ into consecutive intervals $I_i=[P_{i-1},P_i)$ and $J_j=[Q_{j-1},Q_j)$, and set $\gamma_{ij}=|I_i\cap J_j|$. Row and column sums are $p,q$. If $i>j$, then $P_{i-1}\ge P_j\ge Q_j$, so the intervals have zero overlap. All endpoints and overlap lengths are rational. ∎

Native matched tokens constrained to ordered endpoints therefore absorb this dominance relation. An unconstrained simplex does not: it permits arbitrary pairs of distributions. The broader coupling characterization belongs to [Strassen's original marginal-existence theorem](https://doi.org/10.1214/aoms/1177700153); the elementary finite-chain proof above is sufficient here.

### Theorem 5.5 — conditional factorization and the null-denominator boundary

For $\gamma\in\Gamma(p,q)$ and $p_i>0$, define $K(j\mid i)=\gamma_{ij}/p_i$. Then $K(\cdot\mid i)$ is a probability distribution and

\[
\gamma_{ij}=p_iK(j\mid i).
\tag{5.5}
\]

For $q_j>0$, define $L(i\mid j)=\gamma_{ij}/q_j$. At indices where both are positive,

\[
p_iK(j\mid i)=\gamma_{ij}=q_jL(i\mid j),
\tag{5.6}
\]

which is the finite Bayes factorization.

**Proof.** Divide the corresponding marginal equation by its positive denominator. Equation (5.5) is the definition multiplied by that denominator; (5.6) follows twice. If $p_i=0$, nonnegativity and the zero row sum force $\gamma_{ij}=0$ for every $j$. Any probability row $K(\cdot\mid i)$ then satisfies (5.5), so the joint law does not select a unique conditional row. The ratio $0/0$ is undefined. ∎

Thus an exact interface must either return “undefined on this null event,” restrict conditioning to positive mass, or record an explicit arbitrary completion. A completion is additional data; it is not an inferred conditional fact. Reading all conditionals from one joint partition absorbs the valid factorization equations. Storing a joint array and conditional arrays independently does not absorb them unless a native construction, local rule, or external check enforces the linkage.

### Theorem 5.6 — invariance under a Markov coupling

Let $K$ on $I$ and $L$ on $J$ be Markov kernels. Let $H$ on $I\times J$ satisfy, for every source pair $(i,j)$,

\[
\sum_{j'}H((i,j),(i',j'))=K(i,i'),\qquad
\sum_{i'}H((i,j),(i',j'))=L(j,j').
\tag{5.7}
\]

Then $\gamma\in\Gamma(p,q)$ implies $\gamma H\in\Gamma(pK,qL)$. In particular, if $pK=p, qL=q$, the joint transition preserves $\Gamma(p,q)$.

**Proof.** The first updated marginal at $i'$ is

\[
\sum_{i,j,j'}\gamma_{ij}H((i,j),(i',j'))
=\sum_{i,j}\gamma_{ij}K(i,i')
=\sum_i p_iK(i,i').
\]

The second marginal follows by the same summation with the other equality. Nonnegativity and total mass follow from row stochasticity. ∎

The product coupling $H((i,j),(i',j'))=K(i,i')L(j,j')$ shows that a coupling transition always exists without extra support constraints. Native transitions satisfying (5.7) therefore absorb this preservation law. If support is restricted to a relation $S\subseteq I\times J$, invariance of that relation additionally requires $H(s,S)=1$ for every $s\in S$.

For a fixed $p$, stationary kernels are precisely $K\ge0, K\mathbf1=\mathbf1, pK=p$, a rational polytope. Equivalently, joint flows $\gamma_{ij}=p_iK_{ij}$ belong to $\Gamma(p,p)$. Conversely a flow in $\Gamma(p,p)$ recovers $K_{ij}=\gamma_{ij}/p_i$ on positive-mass states; zero-mass rows require an explicit arbitrary Markov completion. This is the same null-row issue as conditioning, not an exception to stationarity.

**Relational counterpart.** For relations $F:I\to\mathcal P(I)$ and $G:J\to\mathcal P(J)$, suppose a joint successor relation $H$ on $I\times J$ satisfies
\[
\pi_I(H(i,j))=F(i),\qquad \pi_J(H(i,j))=G(j).
\]
For a joint state relation $S\subseteq I\times J$, write $H[S]=\bigcup_{s\in S}H(s)$. Then
\[
\pi_I(H[S])=F[\pi_I(S)],\qquad \pi_J(H[S])=G[\pi_J(S)].
\]
Indeed, image under a projection commutes with union, and the assumed equalities apply to each source pair. Thus fixed projected sets remain fixed when the corresponding marginal relations preserve them. If every allowed joint successor stays in a declared admissible relation, membership in that relation is preserved as well. These are support and incidence laws, not statements assigning an unprovided probability to nondeterministic choices.

### 5.7 Exact descent obstruction for summary views

**Theorem.** Let $s:Q\to S$ be a summary and $L:Q\to Z$ a task value, with $Z=\{\mathrm{false},\mathrm{true}\}$ permitted. There exists $\bar L:S\to Z$ with $L=\bar Ls$ on $Q$ if and only if

\[
s(q)=s(q')\Longrightarrow L(q)=L(q').
\tag{5.8}
\]

**Proof.** Factorization gives equality by substitution. Conversely, assign $\bar L(s(q))=L(q)$; (5.8) makes this well defined on the image of $s$, and extend arbitrarily elsewhere. ∎

A witness violating (5.8) rules out every summary-only computation of the task, whether native, local, or external. Accessing the original joint distribution changes the interface and therefore is not a counterexample to this obstruction.

For linear summaries $s(p)=Hp$ on the whole simplex and a linear target $\ell^Tp$, exact descent is equivalent to

\[
\ell\in\operatorname{span}\{\mathbf1,\text{rows of }H\}.
\tag{5.9}
\]

**Proof.** Membership gives an affine formula in $Hp$, since $\mathbf1^Tp=1$. If it fails, rational elimination yields $d\in\ker H\cap\mathbf1^\perp$ with $\ell^Td\ne0$. The uniform distribution $u$ has positive coordinates. Choose rational $t>0$ so $u\pm td\ge0$. These two distributions have equal summaries and unequal target values. ∎

**Mean-only witness.** On numeric outcomes $(-1,0,1)$, use

\[
p=(1/2,0,1/2),\qquad q=(0,1,0).
\]

Both means are zero. Yet $\Pr(X=0)$ is $0$ versus $1$, and the second moment is $1$ versus $0$. Mean-only views cannot decide either law. They also cannot decide stochastic dominance: $q\preceq_{st}q$ is true but $p\preceq_{st}q$ is false because the upper tail at $1$ has mass $1/2>0$; the pair of mean summaries is $(0,0)$ in both cases.

**Marginals-only witness.** On $\{0,1\}^2$, use

\[
\gamma^{=}=\begin{pmatrix}1/2&0\\0&1/2\end{pmatrix},\qquad
\gamma^{\ne}=\begin{pmatrix}0&1/2\\1/2&0\end{pmatrix}.
\tag{5.10}
\]

Both marginal pairs are $((1/2,1/2),(1/2,1/2))$. But $\Pr(X=Y)$ is $1$ versus $0$, $\Pr(Y=1\mid X=1)$ is $1$ versus $0$, and the martingale row constraints $\sum_j(v_j-v_i)\gamma_{ij}=0$ hold for $\gamma^=$ and fail for $\gamma^{\ne}$. Thus marginals cannot express those joint-law tests. For independence, compare $\gamma^=$ with the matrix having all four entries $1/4$; their marginal summaries again agree, and only the latter is independent.

The contrast is precise: a joint transport configuration absorbs marginal consistency because its marginal values are derived from the same joint masses. A marginals-only summary forgets the joint masses and cannot decide arbitrary properties of the selected coupling. It can still decide statements depending only on marginals, including whether *some* coupling with a specified linear constraint exists; that existential statement is a different task from testing the selected joint law.

### 5.8 Local enforcement, external enforcement, and the finite catalog boundary

Here is an explicit table-free local arithmetic example, separate from any input label declaring a repair to be local. Raw configurations are finite nonnegative rational lists $p$ with positive total. The raw export reads that list without changing it; native stage-zero protocols do not normalize it. Admit at stage one the two uniform local list rules: a head-removal rule adds the head to a scalar accumulator, and a head-processing rule divides one saved entry by the final positive accumulator. The first traversal starts at accumulator zero; induction on list length proves its final value is $s=\sum_i p_i>0$. The second traversal returns $q_i=p_i/s$. These rules terminate after finitely many head removals, use no table indexed by the whole source configuration, and satisfy $\sum_iq_i=1$. They fix every already normalized list. Because raw lists such as $(1,1)$ violate normalization, the law is not ambient under the specified raw export contract; because the admitted local rules enforce it, it has tier $\mathsf L$ for this interface. If these local rules are absent and only an external normalization service is admitted, the same law has tier $\mathsf E$. With neither protocol it is unsupported. A zero-total input must instead produce an explicit failure result or require additional distribution data; division by zero is never a repair.

The executable catalog has a narrower, finite purpose. It lists distributions $p^{(1)},\ldots,p^{(N)}$, a linear summary $H$, linear law predicates, and supplied repair kernels on the catalog indices. For each law the engine evaluates every listed distribution, groups equal summaries, and applies Theorem (5.8). A supplied repair is valid exactly when it is row stochastic, has support only on indices satisfying the law, and fixes every such index by its Dirac row.

Relative to this **finite declared family and the caller's declared protocol labels**, the catalog assigns $\mathsf A$ if every entry satisfies the law; otherwise $\mathsf L$ if a valid repair is supplied under a local label; otherwise $\mathsf E$ if a valid repair is supplied under an external label; otherwise $\mathsf U$. It verifies the repair's mathematical effect. It does **not** establish that an arbitrary supplied matrix is generated by local, table-free rules, and the label alone is no proof of that property. Such a matrix can belong to tier $\mathsf E$ under a more restrictive native/local grammar. The formal locality claim is therefore conditional on the declared protocol, whereas the native constructions in §§5.2–5.6 and the local normalization rules above have their stated structural proofs.

The catalog classification is neither synthesis of a native geometric grammar nor proof that an unlisted distribution satisfies the law. If a truth predicate fails to descend to the summary, a supplied repair can still act on the full catalog index; it cannot operate from the summary alone without additional information. Truth descent and full-index repair validity are different assertions and are reported separately.

## 6. Exact kernel repair and certificates

### Theorem 6.1 — commuting repair is rational linear optimization

Fix a deterministic view partition, an original rational kernel $R$, and any finite collection of rational linear constraints on a replacement $Q$. The constraints may impose fixed marginals, a fixed stationary distribution, specified zero entries, legal-state support, Dirac retraction rows, or any supplied rational linear equality or inequality. Require additionally $Q\ge0, Q\mathbf1=\mathbf1$ and equality of every same-fibre pair of block sums.

The feasible set is a compact rational polytope. If nonempty, minimizing total entrywise deviation

\[
\|Q-R\|_1=\sum_{i,j}|Q_{ij}-R_{ij}|
\tag{6.1}
\]

has a rational minimizer and rational minimum. It reduces exactly to an LP by variables $0\le u_{ij}\le1$, inequalities $u_{ij}\ge Q_{ij}-R_{ij}$, $u_{ij}\ge R_{ij}-Q_{ij}$, and objective $\sum_{ij}u_{ij}$.

**Proof.** All displayed constraints are rational and linear. Row stochasticity bounds every $Q_{ij}$ between zero and one, and the auxiliary variables are explicitly bounded, so the feasible set is closed and bounded. At a minimizer each $u_{ij}$ can be lowered to $|Q_{ij}-R_{ij}|$, proving exact equivalence to (6.1). A linear function on a nonempty compact polytope attains its minimum on a face with a vertex. At a vertex a full-rank selection of active rational constraints uniquely determines all coordinates, so rational elimination makes the vertex and its objective value rational. ∎

The same proof applies to the channel feasibility problem $RV=Vr$. It does **not** apply to arbitrary law formulas: if both factors vary, independence $\gamma_{ij}=p_iq_j$, Bayes products $p_iK_{ij}$, and stationarity $pQ=p$ are bilinear. A fixed stationary $p$ gives linear constraints in $Q$, as used by the engine.

There is no blanket rational-optimum theorem for arbitrary convex objectives with rational coefficients. The polynomial $(z^2-2)^2$ is strictly convex on $[1,2]$, since its second derivative is $12z^2-8>0$, and its unique minimizer is $\sqrt2$. Rescaling $z=1+t$ places this counterexample in a probability coordinate $t\in[0,1]$. The delivered exact repair claim is linear, not arbitrary convex optimization.

### 6.2 Independent LP certificate identities

For the canonical problem

\[
\min c^Tx\quad\text{subject to }Ax\le b,\ Ex=f,\ x\ge0,
\tag{6.2}
\]

an optimality certificate is a feasible $x$ and vectors $\lambda\ge0,\eta$ with

\[
d=c+A^T\lambda+E^T\eta\ge0,\qquad
c^Tx=-b^T\lambda-f^T\eta.
\tag{6.3}
\]

For every feasible $z$,

\[
c^Tz+b^T\lambda+f^T\eta
=z^Td+\lambda^T(b-Az)\ge0.
\tag{6.4}
\]

Thus (6.3) proves optimality without trusting the producer's pivots or comparing two solver outputs.

An infeasibility certificate is $\lambda\ge0,\eta$ with

\[
A^T\lambda+E^T\eta\ge0,\qquad
b^T\lambda+f^T\eta<0.
\tag{6.5}
\]

A hypothetical feasible $z\ge0$ would give

\[
0\le z^T(A^T\lambda+E^T\eta)
=\lambda^TAz+\eta^Tf
\le\lambda^Tb+\eta^Tf<0,
\]

a contradiction. An unboundedness certificate consists of a feasible $x$ and $v\ge0$ with $Av\le0, Ev=0, c^Tv<0$; then $x+tv$ is feasible for every $t\ge0$ and its objective tends to $-\infty$. Internal kernel/channel problems are bounded. Their report checker verifies optimality and infeasibility certificates. The unboundedness identity describes the generic solver utility and its tests; the bounded report schema does not require an unboundedness-certificate checker.

### 6.3 Finite exact simplex

Two-phase simplex first minimizes the sum of nonnegative artificial variables in an explicitly feasible augmented problem. A positive phase-I optimum proves original infeasibility; zero permits pivoting artificial basic variables out wherever a nonartificial pivot exists, followed by phase II. In the implementation, any remaining artificial basic variable has value zero and its canonical row has zero coefficients in every nonartificial column. Such a row is inert: it stays zero while artificial columns are excluded from phase-II entering choices. Retaining these rows is equivalent to deleting the corresponding redundant equations. All pivot operations use addition, multiplication, and division by a nonzero rational; hence arithmetic remains rational. Optimal tableau multipliers yield (6.3), while the positive phase-I optimum yields (6.5).

For completeness, Bland's rule selects the smallest-index eligible entering variable and the smallest-index basic variable among minimum-ratio ties. Here is the finite-pivot argument. If bases cycled, every pivot on that cycle would be degenerate, so all dictionaries would denote the same primal point. Let $t$ be the largest variable index changing basis. At a dictionary where $t$ leaves and $s<t$ enters, let $d$ be the direction increasing $x_s$. Its objective derivative is negative and $d_t<0$. Every changing basic variable $i<t$ is zero; the leaving tie rule forces $d_i\ge0$. At a later dictionary where $t$ enters, all nonbasic reduced costs with index $<t$ are nonnegative, while the cost at $t$ is negative. Nonbasic indices $>t$ never changed basis and have direction zero. Expressing the same objective derivative in that dictionary therefore gives a strictly positive value, a contradiction. Finitely many bases imply termination. This is Bland's anti-cycling mechanism; see [the original paper](https://doi.org/10.1287/moor.2.2.103).

The proof concerns exact arithmetic. Floating-point sign decisions would require a different error analysis and are not used here.

### 6.4 Enrichment versus kernel change: a certified trade-off

Consider the four-state kernel in (3.4), with view blocks $\{x,y},{t},{f\}$. Its block sums into $\{t\}$ differ by $1/3$, so it does not descend. Minimal enrichment splits $x,y$ and changes no transition entry: its cost pair $(\text{extra blocks},\ell_1\text{ change})$ is $(1,0)$.

Keeping the original view and making both source rows $(1/2)\delta_t+(1/2)\delta_f$ restores commutation with cost $(0,2/3)$. This value is optimal even if other destinations are permitted. For any common block-distribution $v$ used by the two source rows, data processing for the finite $\ell_1$ norm gives

\[
\|Q_x-R_x\|_1+\|Q_y-R_y\|_1
\ge \|v-\pi_*R_x\|_1+\|v-\pi_*R_y\|_1
\ge\|\pi_*R_x-\pi_*R_y\|_1=2/3.
\]

The first inequality follows by summing absolute values before merging coordinates; the second is the triangle inequality. The displayed repair attains the bound. Thus these two cost pairs are Pareto-incomparable when both coordinates are minimized. This comparison is relative to the explicitly supplied constraints: if the original kernel violates a requested preservation law, merely enriching its view is not a feasible law-preserving candidate.

## 7. General metric warrant: exact statements needed by every implementation

Let $g:C\to Z$ be a display map into a metric space, $M\subseteq C$ the true task states, and $P\subseteq Z$ the visually positive region. Write $N=g(C\setminus M)$. Under closed-ball perturbations, a one-sided cue is $\varepsilon$-robust exactly when

\[
\forall x\in C\setminus M\ \forall p\in P,\quad d(g(x),p)>\varepsilon.
\tag{7.1}
\]

With an explicit permitted uncertainty band $U\subseteq C$, replace $C\setminus M$ by $C\setminus(M\cup U)$, and distinguish the band visually. The band cannot be silently identified with either truth value.

Define

\[
\delta(P,N)=\inf\{d(p,n):p\in P,n\in N\}\in[0,+\infty],
\tag{7.2}
\]

with infimum of the empty set $+\infty$. If the cue is sound at radius zero, it is fragile at every positive radius if and only if $\delta(P,N)=0$. Every $0\le\varepsilon<\delta$ is safe; every $\varepsilon>\delta$ is unsafe; $\varepsilon=\delta<\infty$ is unsafe exactly when some pair attains that infimum. These statements follow directly from the defining property of an infimum and from (7.1). Accordingly the report must separate **supremal safe tolerance** from **safety at the supremum**.

The use of $\|x-y\|_2^2$ instead of $\|x-y\|_2$ is an exact reparameterization, not a new metric: its tolerance variable is squared radius. For squared-Euclidean reports, compare $\|x-y\|_2^2\le\varepsilon$; do not apply the triangle inequality to squared distance or confuse its task-separation threshold with half a distance.

### 7.1 Counterexamples to unqualified geometric claims

**Irrational threshold with rational display points.** In one dimension take $P=\{0\}$ and $N=\{q\in\mathbb Q:q>0, q^2>2\}$. All displayed coordinates are rational, yet their $L_\infty$ distance infimum is $\sqrt2$. For squared-Euclidean tolerance use $N=\{q\in\mathbb Q:q>0, q^4>2\}$; the infimum of squared distances is again $\sqrt2$.

**Safe endpoint without attainment.** For $P=\{0\}$, $N=\{1+1/n:n\ge1\}$, the supremum is $1$ and is safe for closed-ball perturbations. For $N=\{1\}$, the same supremum is unsafe. Thus the same numeric threshold does not determine endpoint safety.

**Zero distance without boundary intersection.** In $\mathbb R^2$, take $P=\{(n,0):n\in\mathbb N_{>0}\}$ and $N=\{(n,1/n):n\in\mathbb N_{>0}\}$. Both are closed, disjoint, and have no finite accumulation points. Their distance is zero, so the cue is fragile, but their closures do not meet. If the closure of one set is compact and both are considered in the same ambient metric space, a zero-distance sequence has a convergent subsequence and yields a point in both closures. Without that hypothesis, “boundary contact” is not an equivalent characterization.

**Empty cue.** $P=\varnothing$ satisfies (7.1) for every $\varepsilon$, regardless of the distances between true and false task states. Therefore one-sided soundness alone admits no universal binary-cue impossibility.

### 7.2 Complete discrimination, uncertainty, and the sharp radius

Let $T=g(M)$ and $N=g(C\setminus M)$. A *complete truthful binary reader* is a map $b:Z\to\{\mathsf T,\mathsf F\}$ required to output $\mathsf T$ on every closed $\varepsilon$-ball around every $t\in T$, and $\mathsf F$ on every such ball around every $n\in N$. Define the reachable observation sets

\[
T_\varepsilon=\bigcup_{t\in T}\overline B_\varepsilon(t),\qquad
N_\varepsilon=\bigcup_{n\in N}\overline B_\varepsilon(n).
\]

Such a reader exists if and only if $T_\varepsilon\cap N_\varepsilon=\varnothing$: necessity follows because the same observation cannot receive both values, and sufficiency follows by assigning the specified values on the two disjoint sets and arbitrary values elsewhere.

If $T\cap N\ne\varnothing$, no nonnegative radius permits complete truthful binary discrimination. Otherwise, in a normed vector space the two closed radius-$\varepsilon$ balls around $t,n$ intersect if and only if $\|t-n\|\le2\varepsilon$, by the triangle inequality and the midpoint construction. Hence the supremal binary-discrimination radius is $\tfrac12\inf_{t,n}\|t-n\|$, with equality decided by attainment as above. In squared-Euclidean units the threshold is $\tfrac14\inf_{t,n}\|t-n\|_2^2$. If the reader is restricted to a viewport, this statement uses perturbation balls intersected with that viewport; the midpoint implication remains valid for a convex viewport and points in it.

The maximally decisive truthful three-valued reader on reachable observations is

\[
v(z)=\begin{cases}
\mathsf T,&z\in T_\varepsilon\setminus N_\varepsilon,\\
\mathsf F,&z\in N_\varepsilon\setminus T_\varepsilon,\\
\mathsf U,&z\in T_\varepsilon\cap N_\varepsilon.
\end{cases}
\tag{7.3}
\]

Values outside the union are irrelevant to the task. Every truthful reader permitted to abstain must abstain on the overlap: the same observation can arise from both truth classes. Conversely (7.3) is truthful and abstains nowhere else among reachable observations.

**Information-order theorem.** At a reachable observation $z$, let $S(z)\subseteq\{\mathsf T,\mathsf F\}$ be the nonempty set of truth values compatible with that observation and the perturbation model. Interpret a truthful message as a set $J(z)$ with $S(z)\subseteq J(z)$; smaller sets report at least as much information. There is a unique most informative truthful report, namely $J(z)=S(z)$. Its only possible values are $\{\mathsf T\}$, $\{\mathsf F\}$, and $\{\mathsf T,\mathsf F\}$, corresponding to (7.3). A truthful reader can restrict itself to the two singleton messages exactly when $S(z)$ is a singleton at every reachable observation, equivalently when $T_\varepsilon\cap N_\varepsilon=\varnothing$. Thus uncertainty is necessary precisely on the overlap. This is an information-order theorem, not an empirical readability assertion.

**A precise conditional strict Pareto theorem.** Fix a finite counting measure or any finite measure $\nu$ on reachable observations. Give a reader the error cost
\[
E(b)=\mathbf1_{\exists z,\ s\in S(z): b(z)\in\{\mathsf T,\mathsf F\},\ b(z)\ne s}
\]
and guaranteed-discrimination benefit
\[
G(b)=\nu\{z:S(z)=\{b(z)\}\}.
\]
An uncertain output is not a truth assertion, so it contributes no error and no singleton discrimination. The ternary reader (7.3) has $E(v)=0$ and $G(v)=\nu\{z:|S(z)|=1\}$. Every total binary reader has $G(b)\le G(v)$; if the overlap is nonempty, it also has $E(b)=1$. Therefore $v$ strictly Pareto-dominates every total binary reader under the cost coordinates $(E,-G)$ whenever the overlap is nonempty. If the overlap is empty, a correct binary reader ties $v$, so strict domination of every binary reader is impossible. This proves both the strictness condition and its converse for these declared coordinates.

This comparison adds no cost for a third symbol or for abstention. Such costs can create a trade-off and invalidate the dominance conclusion. The executable geometric Pareto report uses a different, explicitly finite candidate family: safety is a feasibility condition, benefits count whole input-region records classified nominally by one singleton value, and repair costs are declared description costs. Its frontier is relative to those candidates and those coordinates; it does not assert the universal $(E,-G)$ theorem as its own optimization result.

### 7.3 Erosion and rescaling without endpoint mistakes

For a proposed positive region $P_0$, the largest subset satisfying one-sided warrant at radius $\varepsilon$ is

\[
P_\varepsilon=P_0\setminus\bigcup_{n\in N}\overline B_\varepsilon(n)
=\{p\in P_0:\forall n\in N, d(p,n)>\varepsilon\}.
\tag{7.4}
\]

Every safe subset must omit the removed points, and every retained point satisfies (7.1), proving maximality by inclusion. Writing simply $\operatorname{dist}(p,N)>\varepsilon$ can remove extra endpoint-safe points when the infimum is not attained; it agrees with (7.4) when each relevant distance minimum is attained. Usual morphological erosion of a positive truth region by the perturbation ball is the equivalent statement that every perturbed point stays in that truth region, with open/closed boundary conventions declared.

For a homothety $H_s(z)=c+s(z-c)$, $s>0$, norm distances multiply by $s$, and squared-Euclidean distances multiply by $s^2$. Thus a positive margin increases according to these exact factors. A zero margin remains zero under every finite $s$, so finite affine rescaling cannot repair an actual zero-distance knife edge. For arbitrary affine $Az+b$, a bound $\|Av\|\ge\alpha\|v\|$ yields a margin lower bound $\alpha\delta$; a noninjective map may destroy separation. Viewport containment restricts admissible scalings and prevents an unqualified unbounded-margin claim. Exact optimization is claimed only for the specific rational transformation family in the schema.

## 8. Decidability, completeness, and renaming invariance

### 8.1 Completely decided finite problems

For the input classes defined above, the following are complete finite procedures:

- Row-stochasticity and prescribed linear laws: rational arithmetic and finite comparisons.
- Deterministic-view lumpability and relational bisimulation: the fibre tests of §2.
- Minimal simultaneous deterministic enrichment: finite exact partition refinement, with stage certificates.
- Static and memoryless epistemic partitions: observation equality and finite graph reachability.
- Exact support history equivalence: subset-pair reachability.
- Exact rational history-law equivalence: finite invariant-span construction.
- Linear constrained commuting kernel repair and stochastic-channel descent: finite exact two-phase simplex with independent dual or Farkas certificates.
- Truth descent and declared A/L/E/U classifications on a finite catalog: exhaustive evaluation of that catalog and verification of supplied protocols.

For finite unions of bounded rational axis-aligned regions with explicitly open or closed faces, $L_\infty$ and squared-Euclidean distances reduce to finite rational endpoint computations; the geometric supplement proves the exact region operations and endpoint certificates. These claims do not extend automatically to arbitrary predicates or unbounded symbolic continuous models.

### Theorem 8.2 — no universal algorithm for arbitrary computable predicates

There is no algorithm deciding soundness or positive-radius robustness for every program-specified predicate, even when every displayed point is rational.

**Proof.** Given a machine program $e$, take $C=\mathbb N$, display every $n$ at $g(n)=0\in\mathbb Q$, and use positive region $P=\{0\}$. Define $m_e(n)$ to mean “program $e$ has not halted within the first $n$ computation steps.” This is a total computable predicate: simulate only $n$ steps. The cue is sound at radius zero exactly when $m_e(n)$ holds for every $n$, which is exactly nonhalting of $e$. The same equivalence holds at every positive radius because all points are already in the cue region. A universal auditor would decide nonhalting and therefore halting, contradicting the diagonal argument. For completeness, if a halting decider existed, the program that loops precisely when that decider says its own input program halts would contradict the decider on its own code. ∎

An injective rational display can also be used: set $g(n)=1/(n+1)$ and $P=(0,1]\cap\mathbb Q$. Every point is still positive, so the same reduction applies.

Similarly, arbitrary countably infinite computable deterministic transition systems can simulate a machine configuration step by step; reachability of its halting configuration would decide halting. These systems are already a special case of Markov systems with Dirac rows. They can be embedded as rational points of a continuous ambient space if arbitrary computable transitions and predicates are permitted. This establishes a boundary for that unrestricted specification class, not for all continuous kernels, all polynomial dynamics, or every named notion of probabilistic equivalence. In particular, it does not contradict the finite exact trace decision theorem of §4.

### 8.3 Invariance and the meaning of a Pareto certificate

Let state renaming be a bijection $\sigma:X\to X'$, with every matrix, relation, observation, view, law coefficient, and task transported accordingly. Permuting summation indices preserves row stochasticity, block masses, trace probabilities, linear constraints, and the entrywise $\ell_1$ objective. Set images preserve relational reachability. The partition-refinement signatures and span equations transport by the same permutation. Thus all mathematical verdicts and unordered partitions are equivariant under state renaming; label renaming likewise preserves verdicts. Lexicographic solver or BFS tie choices may select different but valid optimal kernels or separating words. Tests must compare invariant results, not require identical arbitrary witnesses.

A finite Pareto certificate is relative to an explicit feasible candidate set and explicitly oriented cost coordinates. Candidate $a$ dominates $b$ exactly when every cost of $a$ is no larger and at least one is smaller. Exhaustive pairwise comparisons certify the frontier of that finite set. They do not certify that no unenumerated view, display transformation, or repair has better costs. For the specific enrichment/kernel comparison in §6.4, the coarseness proof and LP optimum justify the two candidate minima along their respective fixed interfaces; no scalarization silently chooses between them.

## References

All historical references below identify prior results; the finite claims used by the deliverable have explicit proofs above.

1. AHartNtkn, [Conceptual framework, commit `d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/docs/framework.md).
2. AHartNtkn, [Q56, commit `d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/archive/docs/research/addressed/Q56.md).
3. AHartNtkn, [Q100, commit `d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/archive/docs/research/addressed/Q100.md).
4. J. P. Tian and D. Kannan, *Lumpability and Commutativity of Markov Processes*, Stochastic Analysis and Applications 24 (2006), 685–702, [author-hosted paper](https://people.nmsu.edu/jtian/publications/2006-3.pdf), [DOI](https://doi.org/10.1080/07362990600632045).
5. R. Paige and R. E. Tarjan, *Three Partition Refinement Algorithms*, SIAM Journal on Computing 16 (1987), 973–989, [DOI](https://doi.org/10.1137/0216062).
6. K. G. Larsen and A. Skou, *Bisimulation through Probabilistic Testing*, Information and Computation 94 (1991), 1–28, [DOI](https://doi.org/10.1016/0890-5401(91)90030-6). This is prior work on probabilistic branching equivalences; it is not used to identify branching equivalence with trace equivalence.
7. W.-G. Tzeng, *A Polynomial-Time Algorithm for the Equivalence of Probabilistic Automata*, SIAM Journal on Computing 21 (1992), 216–227, [DOI](https://doi.org/10.1137/0221017).
8. G. Peyré and M. Cuturi, *Computational Optimal Transport*, [author-submitted text, arXiv:1803.00567](https://arxiv.org/abs/1803.00567).
9. V. Strassen, *The Existence of Probability Measures with Given Marginals*, Annals of Mathematical Statistics 36 (1965), 423–439, [DOI](https://doi.org/10.1214/aoms/1177700153).
10. R. G. Bland, *New Finite Pivoting Rules for the Simplex Method*, Mathematics of Operations Research 2 (1977), 103–107, [DOI](https://doi.org/10.1287/moor.2.2.103).


---

# Appendix — Exact rational geometric decision procedures

This file specifies and proves the geometric results implemented by
`geometry.py`. Run the geometric regression and property tests with
`python -m unittest test_geometry` from the deliverable directory.

## 1. Decided input class and conventions

A box is a nonempty product of finitely many bounded intervals with rational
endpoints. Each endpoint has an independent inclusion flag. A degenerate
interval `[a,a]` is permitted; either open endpoint would make it empty and
is rejected. All boxes have the same positive dimension. Each of the three
lists `positive`, `negative`, and `cue` denotes a finite union of boxes.
An empty list denotes the empty set. If every list is empty and no viewport
is supplied, the output dimension is zero.

Write these three unions as `P`, `N`, and `Q`. The semantic display records
have truth labels; `P` and `N` are their respective geometric images.
Multiple records may have identical coordinates. Thus `P intersect N`
indicates that a coordinate has both possible truth labels. The auditor
reports such ambiguity with an exact rational point. Intersections between
records of the same truth label introduce no contradictory truth labels.

The displacement function is either

\[
 D_\infty(x,y)=\max_i|x_i-y_i|,
 \qquad D_2(x,y)=\sum_i(x_i-y_i)^2.
\]

`l2_squared` means the second expression: `epsilon` is the **squared**
Euclidean radius. Squared Euclidean distance is not a metric. No square
root is evaluated or encoded as a rational number. All arithmetic in the
auditor uses `fractions.Fraction`; inputs accept integers and integer or
signed-fraction strings, not JSON floating values or decimal/scientific
strings. Unknown geometry and box fields are rejected.

All quantifiers below may range over rational coordinates. Every attained
minimum and every reported violation in this input class has rational
coordinates, so the same yes/no conclusions hold if the input boxes are
interpreted over the reals. The uncertainty rule is evaluated only on the
reachable observation domain when counting its three visual labels.

## 2. Distances and endpoint attainment

For two coordinate intervals `I,J`, define the nonnegative closure gap

\[
 g(I,J)=\max(0,\inf I-\sup J,\inf J-\sup I).
\]

If the closures overlap, choose a rational point in their intersection;
otherwise choose their nearest endpoints. These are rational closure
minimizers. The coordinate infimum is attained precisely when either:

1. the intervals intersect as actual sets, giving gap zero; or
2. their gap is positive and both nearest endpoints belong to the intervals.

For boxes `A,B`, let `g_i` be their coordinate gaps. Independent coordinate
choices give

\[
 \delta_\infty(A,B)=\max_i g_i,
 \qquad \delta_2(A,B)=\sum_i g_i^2.
\]

For squared Euclidean distance, the infimum is attained if and only if
**every** coordinate infimum is attained. Indeed each squared coordinate
distance is at least `g_i^2`, and equality in their sum requires equality
in each coordinate.

For the infinity norm, writing `r=max_i g_i`, the infimum is attained if
and only if every axis with `g_i=r` has an attained coordinate infimum.
Axes with `g_i<r` admit rational interval points at distance strictly below
`r`, even when their coordinate infima are unattained. If `r=0`, every axis
is maximal, so this criterion becomes actual box intersection. In
particular, requiring all coordinate minima to be attained when `r>0`
would be an incorrect test for the infinity norm.

For finite unions, the union infimum is the minimum of the finitely many
box-pair infima. It is attained if and only if at least one pair attaining
that minimum has an attained box-pair infimum. If either union is empty,
the infimum is the sentinel `infinity`, with `attained=false`. The
`endpoint_safe=true` field then means that every finite tolerance is safe;
it does not introduce an infinite-radius observation model.

### Rational witnesses above an unattained infimum

Let `a_0,b_0` be rational closure minimizers for a minimizing box pair, and
let `a_1,b_1` be the rational coordinate midpoints of those boxes. These
midpoints satisfy every open inequality. For `0<t<1`, define

\[
 a_t=(1-t)a_0+ta_1,\qquad b_t=(1-t)b_0+tb_1.
\]

These points belong to the actual boxes. Both displacement functions are
convex in the difference vector. For the squared Euclidean case this
follows directly from

\[
 \|(1-t)u+tv\|^2
 =(1-t)\|u\|^2+t\|v\|^2-t(1-t)\|u-v\|^2.
\]

Write `delta=D(a_0,b_0)` and `A=D(a_1,b_1)`. For `epsilon>delta`, the exact
rational choice

\[
 t=\min\left(\tfrac12,
       \frac{\epsilon-\delta}{2(A-\delta+1)}\right)
\]

is strictly positive and gives `D(a_t,b_t)<epsilon`. This proves termination
constructively without numerical approximation or a search over floating
tolerances. At an attained endpoint the auditor instead constructs an
actual minimizing pair.

## 3. Warrant, the safe tolerance interval, and fragility

The positive cue warrants truth at tolerance `epsilon` exactly when

\[
 \neg\exists q\in Q\;\exists n\in N:
       D(q,n)\le\epsilon.
\]

This is a one-sided warrant: absence of the cue makes no false assertion.
In particular an empty cue is safe at every finite tolerance.

Let `delta=inf D(Q,N)` and let `a` record attainment. The exact test is

\[
 \mathsf{Safe}(\epsilon)
 \iff \delta=\infty\ \lor\ \epsilon<\delta
       \ \lor\ (\epsilon=\delta\land\neg a).
\]

The proof follows from the definition of infimum. Below it there is no
violating pair. At it a pair exists exactly when it is attained. Above a
finite infimum a pair exists, with the rational construction in Section 2.

At zero this criterion tests actual intersection, not intersection of
closures. Thus `Q={0}` and `N=(0,1]` give a sound zero-tolerance cue, while
`Q=N={0}` do not. When the cue is sound and `delta` is finite, its set of
safe nonnegative tolerances is `[0,delta)` if the distance is attained, and
`[0,delta]` otherwise. A threshold need not be a **maximum** safe tolerance.
When the cue is already unsound, the safe set is empty; the reported zero
distance is not claimed to be its safe maximum.

A cue is called fragile when it is sound at zero and fails at every
positive tolerance. The preceding equivalence proves

\[
 \mathsf{Fragile}\iff
 (Q\cap N=\varnothing)\land\inf D(Q,N)=0.
\]

For finite bounded box unions, zero infimum implies a common closure
point for some box pair. Let that rational point be `z`, and let `a,b` be
the two rational midpoint anchors. The emitted certificate means

\[
 q_n=z+\frac{a-z}{n+1},\qquad
 n_n=z+\frac{b-z}{n+1},\qquad n\ge1.
\]

Every `q_n` belongs to the cue box and every `n_n` to the negative box. If
`A=D(a,b)`, their displacement is exactly `A/(n+1)` for the infinity norm
and `A/(n+1)^2` for squared Euclidean distance. Soundness ensures `A>0`.
For any positive rational tolerance one can choose an integer `n` making
this expression at most that tolerance. This is a certificate for all
positive tolerances, separate from the concrete witness at the input
tolerance.

The rationality and boundary-contact statements require the stated input
class. For arbitrary subsets of the rational line, `Q={0}` and
`N={r in Q:r>0 and r^2>2}` have infinity-norm separation `sqrt(2)`. For
squared distance, replacing `r^2>2` by `r^4>2` gives separation `sqrt(2)`
again. Thus rational coordinates alone do not force a rational infimum.
For unbounded sets, zero separation need not give a common finite closure
point: `{(n,0):n>=1}` and `{(n,1/n):n>=1}` have zero separation and disjoint
closures. The general theorem is about zero distance; the finite bounded
box specialization justifies the endpoint certificate.

## 4. Exact negative-aware erosion

For the infinity norm define the existential closed-ball neighborhood

\[
 B_\epsilon(N)=\{y:\exists n\in N,\ D_\infty(y,n)\le\epsilon\}.
\]

For one input box, subtract `epsilon` from every lower endpoint and add it
to every upper endpoint, preserving its endpoint flags. This gives its
neighborhood exactly. Necessity follows coordinatewise. For sufficiency,
each coordinate interval intersects the closed interval of radius
`epsilon` about `y_i`; select a rational point in each intersection. Open
faces stay open: an excluded nearest endpoint cannot witness equality in
the distance bound. Neighborhoods distribute over finite unions.

The emitted repaired cue is

\[
 E_\epsilon(Q,N)=Q\setminus B_\epsilon(N).
\]

It is safe because no retained cue point has a negative point within the
specified tolerance. It is the **largest safe subcue of the original
cue** under set inclusion: any safe subcue must omit every point of
`Q intersect B_epsilon(N)`. This operation is negative-aware erosion; it
need not equal the morphological erosion `Q minus a radius-epsilon ball`
relative to the complement of `Q`. The latter depends on all points not
in the cue, rather than on the specified negative meaning.

Finite box difference is exact. Intersect the minuend with the subtracted
box. At each axis, emit the lower and upper slabs outside that
intersection, then restrict that axis to the intersection before treating
the next axis. The first axis where a point leaves the intersection
assigns it to exactly one emitted slab. Complementing the cut endpoint
flags retains the correct faces, including degenerate faces. Subtracting
each negative-neighborhood box in sequence computes the difference of
the finite unions. The resulting number of boxes can grow; no polynomial
bound or globally minimal box description is claimed.

Euclidean-ball neighborhoods are not generally finite unions of axis
boxes. The squared-Euclidean audit therefore omits a finite-box erosion
candidate and states that restriction explicitly. It still computes
exact original-cue distances, violations, binary obstructions, rescaling,
and uncertainty channels in that mode.

## 5. Total binary decoders and the uncertainty channel

For an observation coordinate `y`, define the exact possible-meaning set

\[
 \Gamma_\epsilon(y)=
 \{\mathsf{true}:\exists p\in P,\ D(y,p)\le\epsilon\}
 \cup
 \{\mathsf{false}:\exists n\in N,\ D(y,n)\le\epsilon\}.
\]

On reachable observations this set is nonempty. Its singleton values
receive the `certain true` and `certain false` styles; its two-element
value receives the `uncertain` style. An empty set means the observation
is unreachable under the input model and is outside the three-style
domain. Every compatible semantic label belongs to `Gamma`. Conversely,
any truthful set-valued decoder must include `Gamma(y)` at each
observation. Thus this rule is the unique pointwise smallest truthful
possible-meaning decoder.

A **total correct robust binary decoder** exists exactly when the two
reachable-observation neighborhoods are disjoint. If they overlap, one
observation is compatible with both labels and either binary choice is
wrong for one of them. If they are disjoint, use `true` on the positive
neighborhood and `false` elsewhere.

For the infinity norm, neighborhood overlap holds exactly when some
`p in P,n in N` have `D_infinity(p,n)<=2epsilon`. The forward implication
is the triangle inequality; the reverse implication uses the rational
midpoint `(p+n)/2`. For squared Euclidean displacement it holds exactly
when some pair has `D_2(p,n)<=4epsilon`. The forward implication follows
from

\[
 \|p-n\|^2\le2\|p-y\|^2+2\|n-y\|^2,
\]

and the midpoint proves the reverse implication. The midpoint has
squared displacement `D_2(p,n)/4` from each source point. All three points
in each obstruction certificate are rational.

Consequently `binary_decoder.separation` stores the **source separation**,
and `radius_factor` is `2` or `4`. Equality obstructs a decoder exactly
when that source separation is attained. These obstructions concern total
correct classification of both truth labels. They do not rule out a safe
partial positive cue, since the empty positive cue remains safe.

There is no objective-free theorem that a three-style channel strictly
Pareto-dominates every two-style channel. When the neighborhoods are
disjoint, a binary decoder already communicates the exact truth at every
reachable observation, using two styles. When they overlap, no correct
total binary decoder is feasible; that is an infeasibility theorem, not a
numerical cost comparison. A Pareto statement requires explicit feasible
families and objectives, which the engine supplies in Section 7.

## 6. Affine scale bounds and universal viewport obstruction

The implemented affine family is `x -> s*x+t`, with positive **uniform**
rational scale `s` and rational translation `t`. Rotations, shears,
nonuniform coordinate scales, nonlinear layouts, and label changes are
outside this family. The viewport must fit the entire original input
display `P union N union Q`, before any cue erosion.

Let `L_i,H_i` be the coordinate extrema of that union and let `v_i` be the
viewport width. For each positive source width `w_i=H_i-L_i`, feasibility
requires `s*w_i<=v_i`. Therefore the finite scale supremum is

\[
 s_* = \min_{i:w_i>0}v_i/w_i.
\]

For `0<s<s_*`, centering the source envelope within the viewport gives a
valid translation. At `s=s_*>0`, the same centered translation works if
and only if every source extreme aligned with an open viewport face is
excluded from the actual source set. The flags on the source envelope
record whether some input box attains each coordinate extreme. On an
axis with saturated width there is no alternative translation that could
repair a failed endpoint condition. Unsaturated axes have strict slack.
These observations prove both necessity and sufficiency of the reported
scale attainment test.

If `s_*=0`, there is no admissible positive scale. If every source width
is zero, translations fit the source point for every positive scale and
there is no finite upper bound. Empty sources likewise have no finite
bound. With no viewport the scale family is unbounded.

Open viewport faces can prevent attainment. Mapping `[0,2]` into `(0,6)`
allows every `0<s<3` but not `s=3`; a maximal admissible rational scale does
not exist. The output reports supremum `3`, `attained=false`, and includes
the admissible rational candidate `3/2`. Mapping `(0,2)` into `(0,6)`
does allow `s=3`. Finite input scale lists are supplemented with `s_*`
when attained, or `s_*/2` otherwise. No maximum is fabricated.

Distances scale by `s` for the infinity norm and `s^2` for squared
Euclidean displacement; attainment is unchanged. Thus the largest
admissible scale maximizes a positive cue margin whenever that scale
exists. A zero separation remains zero under every admissible positive
scale. Uniform rescaling cannot cure a knife-edge contact.

There is also a stronger obstruction independent of the affine family.
For a viewport of widths `v_i`, every two points in it satisfy

\[
 D_\infty(x,y)\le V_\infty=\max_i v_i,
 \qquad D_2(x,y)\le V_2=\sum_i v_i^2.
\]

If both truth labels must remain nonempty and `V_infinity<=2epsilon`, or
`V_2<=4epsilon`, every placement of those labels in the viewport has a
cross-label pair with intersecting perturbation neighborhoods. No total
correct robust binary decoder exists for **any such layout**. This holds
at equality even if the viewport diameter itself is unattained, because
every actual pair then has distance at most the displayed bound. The
`any_layout_viewport_obstruction` certificate states this global
viewport conclusion. If that certificate is absent, the engine does not
infer arbitrary-layout feasibility from its affine candidates.

## 7. Finite candidate family and the exact Pareto certificate

For the identity transformation and each selected positive scale with its
centered translation, the auditor lists:

1. the original one-sided positive cue;
2. exact negative-aware erosion, in infinity-norm mode;
3. the exact possible-meaning uncertainty rule;
4. the total binary decoder, marked infeasible if its neighborhoods overlap.

A candidate is feasible exactly when its assertions are safe and the
entire transformed input display fits the viewport, if one is given.
Unsafe candidates receive zero certified records.

The information-coverage objective is the number of **entire input
truth-labelled box records** whose every nominal point receives the
correct singleton assertion. This is an explicit finite task score, not
Lebesgue volume and not a count of arbitrary rational points. It retains
the intended weight of degenerate input point records. Duplicate or
overlapping input records count separately; changing the record
decomposition can change this objective.

For a one-sided cue, a positive record is certified exactly when it is a
subset of the cue union; negative records receive no assertion. For the
uncertainty channel, a positive record is certified exactly when its
epsilon-neighborhood test against the negative union has no violation;
negative records are treated symmetrically. A feasible total binary
decoder certifies every input record. These statements concern all
nominal coordinates of each record. They do not promise singleton output
for every perturbed observation of that record; the uncertainty rule
remains truthful at every such observation, including its uncertain
outputs.

Description complexity is the sum of three declared integer costs:

- number of region tests: output cue boxes for explicit cues, positive
  plus negative input boxes for the uncertainty rule, and positive input
  boxes for the total binary rule;
- number of visual labels: two for a one-sided cue or binary decoder,
  three for uncertainty on the reachable domain;
- number of affine parameters: zero at the identity, otherwise `d+1`.

The auditor maximizes information coverage and minimizes this complexity.
It reports exactly those feasible candidates for which no listed feasible
candidate is at least as good on both objectives and strictly better on
one. Pairwise comparison is a complete proof for this **finite candidate
family**. Equal objective pairs remain on the frontier. No universal
optimality over all layouts, all cue formulae, all box decompositions, or
all possible cost models is claimed.

## 8. Output and checker obligations

`audit_geometry(raw)` returns JSON-safe dictionaries, lists, strings,
integers, booleans, and nulls. The principal records are:

- `cue_warrant`: zero soundness, tolerance safety, exact distance threshold
  with attainment, fragility, a rational violation when unsafe, and the
  endpoint-approach certificate when fragile;
- `semantic_ambiguity`: an actual positive/negative intersection point,
  or null;
- `binary_decoder`: exact source separation, radius factor, an actual
  rational midpoint obstruction when the current layout is impossible,
  and the universal viewport obstruction when its diameter bound applies;
- `repairs`: the finite candidate records, their explicit cue unions or
  declarative rules, exact transforms, feasibility, certified record
  indices, objective values, frontier identifiers, and scale bound.

The delivered independent checker recomputes interval endpoint feasibility,
box-pair infima and attainment, memberships and displacement of each
reported witness, semantic ambiguity, endpoint-approach equations,
viewport widths and extremal flags, erosion equality, whole-record
coverage, complexity, and pairwise Pareto dominance. None of these checks
requires trusting the optimizer or evaluating floating values.
