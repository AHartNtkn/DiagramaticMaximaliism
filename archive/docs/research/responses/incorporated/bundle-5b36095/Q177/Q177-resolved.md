# Q177 · When an approximate drawing warrants one lawful native state

## Resolution

The warranted promise is determined by the **joint set of lawful states consistent with the permitted observations**. A small residual for each displayed law does not establish that this set is nonempty. Even a reconstructed member of that set does not identify a specimen fixed before the drawing was read.

This report gives:

1. An exact specification of the different promises and their quantifiers.
2. A terminating construction for rational semialgebraic laws, observations, equivalences and uses.
3. An exact, efficient specialization for calibrated measurements of differences on a graph, with a common native witness, an optimal display repair, sharp native readback and short inconsistency certificates.
4. Controls separating local consistency, global consistency, reconstruction, identification, residual conditioning and physical use.
5. Sharp access limits and attainable remedies.

The general methods are established real algebraic decision, constraint optimization, error bounds and validated numerics. The task here is to derive the correct coupled problem from the native subject and the readable marks, and to preserve its meaning through subsequent uses. No new numerical method is claimed.

The restricted theorem is complete for its stated input class. A total decision procedure for every possible unambiguous native presentation is impossible; §11 gives a reduction explaining that boundary.

## 1. The input contract

### 1.1 Native laws and native identity

Let \(z\in\mathbb R^n\) be a tuple of native coordinates. Specify:

- \(L(z)\): the native laws.
- \(K(z)\): the admissible domain, including justified scale bounds.
- \(z\sim z'\): the exact native equivalence, if distinct coordinate tuples denote the same state.
- \(o(z)\): the quantities the permitted instruments can observe.
- \(d\): the finite transcript obtained by reading the drawing.
- \(E(o(z),d)\): the **joint** observation-error relation.
- \(Q\), \(q\) and \(T\): the requested predicates, quantities and partial native edits.

Finite discrete alternatives, such as uncertain incidences or a choice of chart, can be additional variables ranging over a specified finite set. They must remain alternatives until evidence excludes them.

A query about a state modulo \(\sim\) must satisfy \(z\sim z'\Rightarrow q(z)=q(z')\). An edit must respect that equivalence, or the input must specify additional frame information. Fixing a mathematical gauge does not measure an absolute physical position.

The joint consistency set is

\[
\boxed{\mathcal C(d)=
\{z:K(z)\land L(z)\land E(o(z),d)\}.}
\tag{1}
\]

For independent bounded observation errors,

\[
E(o(z),d)\equiv
\bigwedge_{i=1}^m |o_i(z)-d_i|\le\epsilon_i.
\tag{2}
\]

Independence here means that every error tuple in the stated product of intervals is permitted; it is not a probabilistic assertion. If several marks use one uncertain origin, scale or clock, introduce that same nuisance variable in every relevant equation. Replacing it by unrelated nuisance variables enlarges \(\mathcal C(d)\), possibly admitting explanations that the physical instrument cannot produce.

### 1.2 Calibration and nearby states

An observation error and a native distance are different quantities. For a calibrated ruler with scale \(s_i>0\) display units per native unit, a signed displacement reading \(m_i\), and a justified total error \(\rho_i\) display units,

\[
d_i=m_i/s_i,\qquad \epsilon_i=\rho_i/s_i.
\tag{3}
\]

If each of two endpoints has independent absolute position error at most \(\rho\), their difference has error at most \(2\rho\). If the same translation affects both endpoints, it cancels. This follows by subtracting the endpoint equations.

Quantization, measurement error and a changed drawing have separate roles. A quantizer with cell width \(h\), nearest-cell reporting and additional error \(\eta\) warrants an error at most \(h/2+\eta\). An optimal correction calculated later does not reduce this acquisition error.

Specify a native metric \(d_N\), or a relation \(\operatorname{Near}_r(z,a)\), when “nearby” is required. Its units and invariance under \(\sim\) are part of the contract. When the raw marks do not determine any single native tuple \(a\), distance from a corrected state to the drawing is instead an observation or graphical cost, such as

\[
c_D(z)=\max_i |s_i o_i(z)-m_i|.
\tag{4}
\]

For the graph examples, this is the maximum movement of an independently drawn ruler tick. It is not a distance between two globally placed sets of vertices.

### 1.3 Source laws, observation error and intended use

If the source laws have an uncertain parameter \(\theta\in\Theta\), the consistency relation is

\[
\widetilde{\mathcal C}(d)=
\{(\theta,z):\theta\in\Theta,\ K_\theta(z),\
L_\theta(z),\ E(o_\theta(z),d)\}.
\tag{5}
\]

The statements

\[
\exists\theta\exists z,\qquad
\forall\theta\exists z,\qquad
\exists z\forall\theta
\]

have different meanings. They respectively permit some law to have an explanation, require each law to have an explanation, and require one state to satisfy every law. A claim about the actual unknown pair must hold for every pair in (5). Moving a mark does not establish any of these alternatives by itself.

The intended use is another input. A tolerance sufficient to preserve order can be insufficient for an equality, a clearance or a long sequence of edits. There is no task-independent interpretation of “accurate enough.”

## 2. What each conclusion warrants

In the following table, any readback about an original specimen requires both \(\mathcal C(d)\ne\varnothing\) and the external acquisition premise that this specimen obeys the stated laws and produced the observations within \(E\).

| Promise | Exact condition or returned evidence |
|---|---|
| Some lawful state explains all marks | \(\exists z\in\mathcal C(d)\) |
| A chosen corrected state | Return one \(z_*\in\mathcal C(d)\), with its membership certificate |
| One native state is identified | \(\mathcal C(d)\ne\varnothing\) and \(\forall z,z'\in\mathcal C(d),\,z\sim z'\) |
| A particular specimen \(z_0\), fixed in advance, is identified | Acquisition evidence for that specimen, and every consistent state is equivalent to \(z_0\) |
| A claim is possible | \(\exists z\in\mathcal C(d),\,Q(z)\) |
| A claim is warranted for an unknown original specimen | \(\forall z\in\mathcal C(d),\,Q(z)\) |
| A chosen reconstruction permits an edit | \(z_*\in\operatorname{dom}T\) |
| Every consistent original specimen permits that edit | \(\mathcal C(d)\subseteq\operatorname{dom}T\) |
| The reconstructed state is within \(r\) of the original | \(\forall z\in\mathcal C(d),\,d_N(z_*,z)\le r\) |

Emptiness is an inconsistency verdict, not permission to exploit a vacuous universal statement.

Individual successful repairs establish

\[
\forall i\;\exists z_i\;P_i(z_i).
\]

Joint use requires

\[
\exists z\;\forall i\;P_i(z).
\tag{6}
\]

The first formula does not imply the second. This is the missing implication in a drawing that certifies its readings separately.

### Retaining one state through later uses

For deductions about a chosen reconstruction, retain its exact coordinates or an exact defining relation that singles out that state modulo native equivalence. Give later deductions references to this same state and version. For edits, retain

\[
z_0=z_*,\qquad z_{j+1}=T_j(z_j).
\tag{7}
\]

For deductions about the unknown original, retain (1), with one variable for each native coordinate and the original joint error relation. After an edit use the joint relation \(z\in\mathcal C(d),\,z'=T(z)\). Do not reconstruct a different initial state separately for each later use.

For example, when \(t\in[0,1]\), the two possible values \(q_1=t\) and \(q_2=1-t\) each range over \([0,1]\), but \((q_1,q_2)=(1,1)\) is impossible. Separate intervals are sound outer bounds; they do not authorize arbitrary combinations of existential choices. The exact joint readback is

\[
\{(q_1(z),\ldots,q_k(z)):z\in\mathcal C(d)\}.
\tag{8}
\]

A specimen identifier and version record which physical acquisition the claims refer to. Such a label does not itself prove the instrument's accuracy or the truth of the source laws.

## 3. A constructive principle derived from the supplied laws

### Theorem 1: effective semialgebraic reconstruction

Suppose the native laws, admissible domain, observation relation, equivalence, requested uses, and any costs or distance relations to be computed are supplied by finite first-order formulas over the reals with rational or real-algebraic polynomial coefficients. Then a terminating exact procedure can:

1. Decide whether (1) is empty.
2. Return a real-algebraic tuple \(z_*\in\mathcal C(d)\) when it is nonempty.
3. Decide each supplied first-order native claim, including uniqueness modulo \(\sim\), existence of a compatible sequence of uses and universal applicability of an edit.
4. Compute a formula for (8).
5. Compute the exact minimum of a continuous semialgebraic repair cost, and a minimizing state, when its feasible set is nonempty and compact.
6. Compute attained minima and maxima of continuous semialgebraic native queries over a nonempty compact consistency set.

**Construction.** Substitute the supplied observation formulas into \(K\land L\land E\). This constructs the reconstruction problem; a decoder is not an input. Apply effective real quantifier elimination and algebraic sample-point construction. These algorithmic ingredients are standard [1].

Membership of a proposed witness is checked by evaluating the defining polynomial signs at its algebraic coordinates. Such coordinates have finite exact descriptions by polynomials and rational isolating data, with the necessary algebraic dependencies retained.

A universal query is checked by deciding the absence of a counterexample:

\[
\neg\exists z\,
\bigl(K(z)\land L(z)\land E(o(z),d)\land\neg Q(z)\bigr).
\tag{9}
\]

Uniqueness is checked by deciding the absence of \(z,z'\in\mathcal C(d)\) with \(\neg(z\sim z')\). An operation sequence is expressed by one initial variable \(z_0\) and all its successive defining equations, not separate existential initial states.

For optimization, introduce a cost variable \(r\), project the relation

\[
z\in S,\qquad c(z)\le r
\]

onto \(r\), and determine its least feasible endpoint. Compactness and continuity imply that this endpoint is attained. Sample the minimizing fiber to obtain a state. Without those hypotheses, the procedure must distinguish a minimum from an unattained infimum.

For an emptiness claim, a complete sign decomposition with its projection and root-isolation data is one finite, checkable certificate. It can be much larger than a witness. Merely listing unsuccessful numerical starts is not such a certificate.

**Scope.** Compactness is unnecessary for basic semialgebraic feasibility and first-order decision. Nonsingularity is unnecessary throughout this theorem. The general algorithm can be expensive; §4 gives a much smaller exact algorithm for an identifiable family. General cylindrical algebraic decomposition has a doubly exponential worst-case dependence on dimension; this is not a claim that every special case needs that cost [1].

### Which repair is being optimized?

The choices

\[
\min_{z\in L\cap K} c_D(z),
\qquad
\min_{z_*\in\mathcal C(d)}
\sup_{z\in\mathcal C(d)}d_N(z_*,z)
\tag{10}
\]

optimize different promises: changing the drawing as little as possible, and estimating the original state as accurately as possible. Section 5 gives different exact optimizers for the same observations.

For the second optimization, the algorithmic claim requires an effectively semialgebraic native distance. Its minimum is attained when \(\mathcal C(d)\) is nonempty and compact and \(d_N\) is continuous on \(\mathcal C(d)\times\mathcal C(d)\): the inner maximum is then attained and depends continuously on \(z_*\). A declared native equivalence alone supplies neither such a metric nor these regularity properties.

If the declared errors are insufficient and \(L\cap K\) is nonempty and compact with continuous observations, the minimum extra allowance

\[
\alpha_*=
\min_{z\in L\cap K}
\max_i\frac{(|o_i(z)-d_i|-\epsilon_i)_+}{w_i},
\qquad w_i>0,
\tag{11}
\]

is a useful diagnostic. If \(L\cap K\) is empty, no finite observation allowance repairs the native laws. Without an attainment hypothesis, compute the infimum and test separately whether it is attained. None of these optima is evidence that the physical acquisition errors were actually \(\epsilon_i+\alpha_*w_i\). The report must identify whether the proposed action is a new measurement, a revised error assumption, or a visibly annotated correction of the drawing.

## 4. A complete practical family: calibrated difference measurements

### 4.1 Native model and graphical construction

Let \(G=(V,E)\) be a finite connected graph; parallel measurements are allowed. Each measurement has a direction \(u\to v\). A native state assigns a real height \(p_v\) to every named vertex. Simultaneous translation of all heights is the native equivalence. Fix \(p_r=0\) as a gauge at one chosen vertex.

An observation concerns the native difference \(p_v-p_u\). Draw it on its **own signed ruler strip**, with endpoint identifiers \(u,v\), a calibrated zero and scale, and an observed tick. Endpoint identifiers across strips refer to the same native vertices.

The strips are independent observations. Arbitrary inconsistent data cannot instead be drawn as exact differences of one set of global vertex coordinates: those differences would telescope around every cycle before any test was performed.

After calibration, each strip yields

\[
a_e-\epsilon_e\le p_v-p_u\le a_e+\epsilon_e.
\tag{12}
\]

The decoder is constructed from the native difference law and the ruler calibration by making two directed inequalities:

\[
p_v-p_u\le a_e+\epsilon_e,\qquad
p_u-p_v\le-a_e+\epsilon_e.
\tag{13}
\]

Thus an arc \(u\to v\) has weight \(a_e+\epsilon_e\), and its reverse has weight \(-a_e+\epsilon_e\). Write this directed weighted graph as \(H\).

### Theorem 2: feasibility, reconstruction and sharp readback

The following are equivalent:

1. All observations (12) have one common native state.
2. Every directed cycle of \(H\) has nonnegative total weight.
3. Every oriented cycle of measurements satisfies

\[
\left|\sum_{e\in C}\sigma_e a_e\right|
\le\sum_{e\in C}\epsilon_e,
\tag{14}
\]

where \(\sigma_e=1\) or \(-1\) according to the traversal direction.

When feasible, shortest-path distances from \(r\) give a witness

\[
p_v=d_H(r,v),\qquad p_r=0.
\tag{15}
\]

The exact range of a subsequent native difference is

\[
\boxed{p_t-p_s\in[-d_H(t,s),\,d_H(s,t)].}
\tag{16}
\]

Both endpoints are attained by states satisfying all original observations.

**Proof.** Sum (13) along a directed cycle. The left side telescopes to zero, so a negative cycle contradicts any proposed assignment.

Conversely, without a negative cycle, shortest distances are finite because the bidirected graph is connected. For every arc \(u\to v\) with weight \(c_{uv}\),

\[
d_H(r,v)\le d_H(r,u)+c_{uv}.
\]

Hence (15) satisfies every inequality. The two traversal directions give (14). Any closed walk decomposes into directed cycles, so it suffices to consider simple directed cycles, including the appropriate cycles for parallel measurements.

Summing constraints along every \(s\)-to-\(t\) path gives the upper bound in (16). The assignment \(p_v=d_H(s,v)-d_H(s,r)\) attains it. Interchanging \(s,t\) proves and attains the lower bound. Convex combinations of the two attaining assignments satisfy every linear constraint and attain every intermediate value. ∎

This is the classical difference-constraint construction [2], now derived from the actual native laws, endpoint references and calibrated strips.

A witness is checked by one pass through (12). An inconsistency certificate is one directed cycle, checked by adding its rational weights. Neither check depends on trusting the search algorithm.

### 4.2 Exact optimal correction

Suppose every ruler has the same calibration \(s>0\), measured in display units per native unit. In native units let

\[
\tau_*=\min_{p_r=0}\max_{e=(u,v)}
|p_v-p_u-a_e|.
\]

The minimum maximum tick movement is \(s\tau_*\). Equivalently, rescale all heights and readings into the common display-coordinate scale; the formula below then returns the movement directly in display units.

The exact answer is

\[
\boxed{\tau_*=
\max_C
\frac{\left|\sum_{e\in C}\sigma_e a_e\right|}{|C|},}
\tag{17}
\]

with value zero for a graph without nontrivial cycle discrepancies.

**Proof.** A correction bounded by \(\tau\) changes a cycle sum by at most \(|C|\tau\), giving the lower bound. At the right-hand side of (17), every cycle satisfies (14) with \(\epsilon_e=\tau\). Theorem 2 supplies an attaining native state. ∎

Computing (17) does not require listing all cycles. Give the two directions of each measurement weights \(+a_e\) and \(-a_e\), without tolerances. The graph with no measurements has \(\tau_*=0\). Otherwise, if \(\mu\) is the minimum directed cycle mean, then

\[
\tau_*=\max(0,-\mu).
\tag{18}
\]

Karp's exact dynamic program computes this value in \(O(|V||E|)\) arithmetic operations [3]. A feasible state at \(\tau_*\), together with a cycle whose discrepancy is \(|C|\tau_*\), certifies optimality independently of that algorithm. At \(\tau_*=0\), a zero-error witness alone establishes optimality.

For positive allowed-error weights \(w_e\), measured in native units per cost unit, the analogous normalized optimum is

\[
\min_p\max_e\frac{|p_v-p_u-a_e|}{w_e}
=
\max_C\frac{|\sum_C\sigma_ea_e|}{\sum_Cw_e}.
\tag{19}
\]

For possibly unequal ruler calibrations \(s_e\), measured in display units per native unit, set \(w_e=1/s_e\). The objective in (19) is then exactly the maximum tick movement \(\max_e s_e|p_v-p_u-a_e|\). This is a cycle-ratio problem, or a rational linear program. It reduces to ordinary minimum cycle mean, with a common scaling factor, when the weights are equal. To compute a uniform *extra* allowance in native units on top of existing \(\epsilon_e\), use base arc weights \(\pm a_e+\epsilon_e\) in (18).

### 4.3 Why a cycle basis alone is insufficient with interval errors

Take three parallel \(A\to B\) readings \(0,2,-2\), each with error at most \(1\). Comparing the second with the first gives discrepancy \(2\), within the summed error \(2\). Comparing the third with the first also passes. But the second and third differ by \(4\), exceeding their total error \(2\).

Equivalently, a common difference would have to belong to

\[
[-1,1]\cap[1,3]\cap[-3,-1]=\varnothing.
\]

The two chosen basis checks used incompatible corrections of the first reading. Exact zero cycle equations can be checked on a basis. Bounded-error inequalities require the full coupled system, not independently repaired basis cycles. Keeping the same edge-error variables in all uses, or applying Theorem 2, resolves the issue.

### 4.4 Cost

Let \(n=|V|\), \(m=|E|\), and let rational inputs have at most \(b\) bits per numerator and denominator.

| Work or retained information | Cost in this family |
|---|---|
| Native references | \(2m\) endpoint references, plus direction, unit, scale and error data |
| Feasibility and one witness | \(O(nm)\) exact arithmetic operations by Bellman–Ford |
| Uniform optimal display correction | \(O(nm)\) arithmetic operations by minimum cycle mean and witness recovery |
| All pairwise sharp readbacks | \(O(n^3)\) arithmetic operations by Floyd–Warshall |
| One returned witness | \(n-1\) rational heights after fixing the gauge |
| Check a witness | \(m\) interval-membership checks |
| Check a negative or critical cycle | At most \(n\) arc additions for a simple directed cycle |
| Graphical adjustment | Exactly \(s_e|p_v-p_u-a_e|\) display units on strip \(e\) |

These are arithmetic counts, not constant-time claims about arbitrarily large integers. Shortest-path values are sums of at most \(n-1\) rational input weights after cycles are removed; their bit lengths, and those of the cycle means, are polynomial in \(n,b\).

For disconnected measurement graphs, apply the test separately on each connected part. Differences between parts remain unbounded unless additional measurements or physical anchors relate them. Fixing an arbitrary zero independently in each part is not evidence of their relative physical height.

## 5. Fresh positive case: one reconstruction, compatible uses and a consequential edit

The native subject is a height assignment to three labeled sites \(A,B,C\), modulo translation. There is no previously supplied decoder or true height tuple.

Three independent ruler strips give the following signed readings. The scale is \(30\) display pixels per native unit, and the acquisition contract gives a total error of at most \(2\) pixels per strip.

| Strip | Observed displacement | Permitted interval |
|---|---:|---:|
| \(A\to B\) | \(60\) px | \([58,62]\) px |
| \(B\to C\) | \(93\) px | \([91,95]\) px |
| \(A\to C\) | \(150\) px | \([148,152]\) px |

The figure in the accompanying files displays these input strips, the derived corrections and the native uncertainty set. Its displayed ruler coordinates, rather than the decorative positions of the site labels, are the measurements. Rescaling the figure requires rescaling its calibration and error bands together.

### 5.1 Construction from the observed marks

The cycle discrepancy is

\[
60+93-150=3\text{ px}.
\]

By (17), every lawful correction must move some tick by at least \(1\) pixel. The corrected readings

\[
(59,92,151)\text{ px}
\tag{20}
\]

move every tick by exactly \(1\) pixel and satisfy \(59+92=151\). They determine the common native state

\[
\boxed{p_A=0,\qquad p_B=59/30,\qquad p_C=151/30.}
\tag{21}
\]

This proves existence and optimal display repair from the approximate inputs. The state was not computed independently and then supplied as an unexplained exact picture.

At radius \(1\), the reconstruction is unique in the chosen gauge: \(B\ge59\), \(C-B\ge92\) and \(C\le151\) force equality in all three constraints. The physical observation error is still \(2\) pixels; uniqueness of an *optimal repair* does not identify the original specimen.

### 5.2 All states still consistent with the original measurements

Use pixel coordinates \(b=30p_B\), \(c=30p_C\), with \(p_A=0\). Their exact consistency set simplifies to

\[
\mathcal C_{\rm px}
=\{(b,c):b\ge58,\ c\le152,\ c-b\ge91\}.
\tag{22}
\]

Its three vertices are

\[
(58,149),\qquad(58,152),\qquad(61,152).
\]

The omitted original inequalities are redundant: (22) implies \(b\le61<62\), \(c-b\le94<95\) and \(c\ge149>148\). This also proves (22) exactly, rather than only as an enclosure.

The sharp difference ranges are

\[
\begin{aligned}
p_B-p_A&\in[58/30,61/30],\\
p_C-p_B&\in[91/30,94/30],\\
p_C-p_A&\in[149/30,152/30].
\end{aligned}
\tag{23}
\]

### 5.3 Two compatible native uses

**Use 1: compose the two height differences.** At the retained state (21),

\[
(p_B-p_A)+(p_C-p_B)=59/30+92/30=151/30=p_C-p_A.
\]

All three values refer to the same \(p\).

**Use 2: construct the native midpoint and test a clearance.** Add a site \(M\) with the law \(2p_M=p_A+p_C\). At (21),

\[
p_M=151/60,\qquad p_M-p_B=11/20.
\tag{24}
\]

For the unknown original specimen, the sharp clearance is instead

\[
\boxed{p_M-p_B\in[1/2,3/5].}
\tag{25}
\]

To verify (25), work in pixels:

\[
c/2-b=(c-b)-c/2\ge91-152/2=15,
\]

\[
c/2-b\le152/2-58=18.
\]

The first endpoint is attained by \((b,c)=(61,152)\), the second by \((58,152)\). Dividing by \(30\) proves the bound and its sharpness.

**Consequential edit.** Raise \(B\) by \(\Delta\ge0\), leaving \(A,C\) fixed, and require that \(B\) not cross \(M\). The exact criterion is:

- For the chosen reconstruction (21), \(\Delta\le11/20=0.55\).
- For every specimen consistent with the original drawing, \(\Delta\le1/2=0.50\).

Thus \(\Delta=13/25=0.52\) is justified for the selected reconstruction, but not for an unidentified original specimen. The candidate \((b,c)=(61,152)\) is an explicit counterexample to the latter claim. For a strict clearance after editing, replace each endpoint inequality by a strict inequality.

An edit of \(1/30\) native unit at the chosen reconstruction gives

\[
(p_A',p_B',p_C')=(0,60/30,151/30).
\]

Its three differences are \((60,91,151)\) pixels. The two incident strips change coherently; the \(A\to C\) difference remains \(151\). This supplies an explicit lawful edited state as well as the two compatible deductions.

### 5.4 A different optimal objective selects a different state

Let the native distance be anchored-coordinate \(L_\infty\) distance, measured in pixels. The selected display-repair optimum \((59,151)\) has worst distance \(2\) pixels from states in (22).

Both coordinates in (22) range over intervals of width \(3\). Therefore any point estimating all consistent states has worst \(L_\infty\) error at least \(3/2\). The state

\[
(b^\#,c^\#)=(119/2,301/2)
\tag{26}
\]

belongs to (22), attains that lower bound, and is the unique optimum at that radius. Its three ruler corrections are \((-1/2,-2,+1/2)\), so its maximum graphical correction is \(2\) pixels.

The best display repair and the best estimator of the original state therefore differ on the same task data. Choosing which promise is needed changes the concrete output.

### 5.5 Price of the positive construction

No new measurement is needed for (21). The graphical repair moves three ticks by \(1\) pixel each: maximum movement \(1\), total movement \(3\). The exact native state requires two rational heights and the anchor convention. Endpoint references and the original three error intervals must remain available for verification.

Exact readback requires the retained rational certificate \((59,151;30)\), giving the two numerators and common denominator, together with the anchor and endpoint references. These are symbolic numerical data. Arithmetic on them supplies exact native answers; measuring the rendered ticks alone supplies only the precision justified by the physical acquisition contract.

The midpoint is one rational native construction; (25) has two short linear-inequality certificates and two attaining witnesses. Evaluating both uses at (21) adds no acquisition error. A reader who subsequently measures the printed corrected drawing acquires a new graphical error, which must be propagated using the new measurement contract.

The optimal \(1\)-pixel repair is not a retrospective improvement of the original \(2\)-pixel sensor bound.

## 6. Local accuracy with different global conclusions

### 6.1 Six exact local tests on an annulus

Consider six vertices \(A_i,B_i\), with \(i\) interpreted modulo \(3\). There are twelve directed measurement strips:

\[
\begin{array}{ll}
a_i:A_i\to A_{i+1},& b_i:B_i\to B_{i+1},\\
r_i:B_i\to A_i,& d_i:B_i\to A_{i+1}.
\end{array}
\]

They form six triangular faces of an annular triangulation. All readings below use one common calibrated ruler unit; a unit change in a reading moves its independent ruler tick by one such unit. The ring vertices show incidence, not measured heights. Assign the readings

\[
a_i=b_i=d_i=1,\qquad r_i=0.
\tag{27}
\]

Every displayed triangular residual vanishes:

\[
r_i+a_i-d_i=0,\qquad
d_i-r_{i+1}-b_i=0.
\tag{28}
\]

Each triangle by itself is realized by real heights. Nevertheless, a single real height assignment on the annulus would imply

\[
0=(p_{A_1}-p_{A_0})+
(p_{A_2}-p_{A_1})+
(p_{A_0}-p_{A_2})
=a_0+a_1+a_2=3,
\]

a contradiction.

With error at most \(\epsilon\) on each edge, that same cycle requires \(3\le3\epsilon\). Therefore the joint observations are infeasible for every \(\epsilon<1\), even though every local face residual is exactly zero. At \(\epsilon=1\), the constant assignment \(p_v=0\) is feasible, so the optimal uniform graphical correction is exactly \(1\).

The runnable negative case uses \(\epsilon=1/4\). Its cycle deficit is \(3-3/4=9/4\); it is an algebraic obstruction, not a failure of a numerical search.

### 6.2 Why one additional global condition is exactly what is missing

The six face equations can be solved as

\[
d_i=r_i+a_i,\qquad
b_i=r_i+a_i-r_{i+1}.
\tag{29}
\]

Thus the \(a_i,r_i\) are six free real parameters. A real height assignment on six connected vertices, modulo translation, has five free parameters.

The one missing condition is

\[
a_0+a_1+a_2=0.
\tag{30}
\]

It is sufficient as well as necessary. Set

\[
p_{A_0}=0,\quad p_{A_1}=a_0,\quad
p_{A_2}=a_0+a_1,\quad p_{B_i}=p_{A_i}-r_i.
\]

Equation (30) closes the outer cycle, and (29) gives all remaining required differences.

Consequently one independent real period condition is necessary and sufficient once the face equations are exact. If the edge values are already readable, this costs three additions and no new acquisition. If only the six face residuals are observable, the family \(a_i=b_i=d_i=h,\ r_i=0\) produces the same six zeros for every \(h\). Its legal member \(h=0\) and its illegal member \(h=1\) are indistinguishable through that access. A permitted period measurement is additional information.

For just these two alternatives, one binary mark distinguishing them suffices. For arbitrary real periods, a finite-precision interval for the period can certify exclusion of zero, but cannot in general certify exact equality to zero. An exact zero-period certificate, a discrete period promise, or a joint tolerance question is then required. This distinction prevents a single noisy mark from being credited with exact equality information.

With uncertain face equations, retaining a noisy period independently is not sufficient: all permitted edge corrections must still be solved jointly. Section 4.3 explains why.

### 6.3 Changing the realizable domain changes the conclusion

Cut the annulus along one radial seam and give the two sides distinct endpoint identities. The indices now run from \(0\) to \(3\), with \(A_3\ne A_0\) and \(B_3\ne B_0\). The same local readings on the resulting strip have the exact witness

\[
p_{A_i}=p_{B_i}=i.
\]

The local face accuracy is unchanged; the global witness conclusion changes because the endpoint-identification law changed. A designer can legitimately restrict a claim to this cut domain, provided the new endpoint identities are displayed. It cannot be reported as a reconstruction of the original annulus.

Likewise, real-valued heights and circle-valued phases have different native laws. A nonzero real cycle period can be compatible with phases modulo a declared period. Such a change is a change of subject, not a consequence of better graphical precision.

## 7. The two specified discriminating controls

### 7.1 Small residuals with no legal state

Use dimensionless variables \(x,y\); if the physical variables have length and reciprocal-length units, first set \(x=x_{\rm phys}/\ell\), \(y=\ell y_{\rm phys}\).

For the original laws

\[
x=0,\qquad xy=1,
\]

the legal set is empty. At \((d,1/d)\), \(d>0\), the residuals are \((d,0)\). They tend to zero without any common legal state. The two exact individual solution sets are disjoint.

No residual-only threshold on this unbounded scale can establish an original-law witness. A symbolic law check refutes the equations immediately; a scale bound is needed for the displayed residuals to provide a positive inconsistency margin, not for the elementary symbolic contradiction.

If a justified bound \(|y|\le B\), \(B\ge0\), is available, then

\[
|x|\le\epsilon_1,\qquad |xy-1|\le\epsilon_2
\]

is feasible exactly when

\[
\boxed{B\epsilon_1+\epsilon_2\ge1.}
\tag{31}
\]

Necessity follows from

\[
1\le |xy-1|+|x||y|
\le\epsilon_2+B\epsilon_1.
\]

For sufficiency, if \(\epsilon_2\ge1\), take \(x=y=0\). Otherwise (31) implies \(B>0\), and \(y=B,\ x=(1-\epsilon_2)/B\) works. For equal errors,

\[
\boxed{\min_{|y|\le B}\max(|x|,|xy-1|)=1/(B+1),}
\tag{32}
\]

attained by \(x=1/(B+1),\,y=B\).

For example, \(B=9\) makes every residual budget below \(1/10\) impossible. A measured or independently warranted scale bound is consequential new information. A designer may request it, show it as a domain condition, or decline the residual-based claim. Merely choosing a favorable \(B\) would be unjustified.

Changing the law \(x=0\) to \(x=d\) makes \((d,1/d)\) exact for a different law. That is a source-law perturbation, not a lawful reconstruction under the original conditions.

### 7.2 The same legal state with different allowable repairs

Let \(u=x/\ell\). The residuals

\[
r_1(u)=|u|,\qquad r_3(u)=|u|^3
\]

have exactly the same legal state \(u=0\). At residual allowance \(\epsilon=10^{-6}\),

\[
r_1(u)\le\epsilon\Rightarrow |x|\le10^{-6}\ell,
\qquad
r_3(u)\le\epsilon\Rightarrow |x|\le10^{-2}\ell.
\tag{33}
\]

Both bounds are attained.

The accompanying residual figure marks the same horizontal residual cutoff and the native movement limit \(\tau=10^{-3}\ell\). A snap or physical overlay allowed to move the raw mark by at most \(\tau\) is warranted by the first cue. The second cue permits the raw position \(x=10^{-2}\ell\), which exceeds the movement limit by a factor of ten.

A further physical construction that copies the raw mark and adds \(\ell\) produces \(x+\ell\); its error relative to the exact construction from the legal state is still \(|x|\). Thus the difference affects a subsequent use, not just a residual plot.

If the reader uses the exactly reconstructed native state \(x=0\) instead, both presentations give the same answer to every native query. The different bounds concern raw graphical placement, repair and physical transfer; they do not create different uncertainty about an already known lawful singleton.

For a requested movement limit \(\tau\), the derived residual requirements are

\[
\epsilon_1\le\tau/\ell,\qquad
\epsilon_3\le(\tau/\ell)^3.
\tag{34}
\]

At \(\tau=10^{-3}\ell\), these are \(10^{-3}\) and \(10^{-9}\). A designer can therefore measure \(u\) directly, increase residual precision to the second requirement, or reject the proposed physical use. The tolerance is derived from the intended native action.

## 8. When residuals can be converted into native distance

### Theorem 3: a compactness criterion

Let \(K\subseteq\mathbb R^n\) be nonempty and compact, \(r:K\to[0,\infty)\) continuous, and let

\[
Z=\{z\in K:r(z)=0\}.
\]

The residual \(r\) must encode **all** the relevant native laws in stated units.

If \(Z=\varnothing\), then

\[
\min_{z\in K}r(z)>0.
\tag{35}
\]

If \(Z\ne\varnothing\), define

\[
\omega(t)=
\max\{\operatorname{dist}(a,Z):a\in K,\ r(a)\le t\}.
\tag{36}
\]

Then \(\omega(t)\to0\) as \(t\downarrow0\).

Here \(\operatorname{dist}(a,Z)=\inf_{z\in Z}\|a-z\|\) for a specified norm on the draft coordinates. Its interpretation as native error requires the chart, calibration and any gauge choice to justify that norm. The same result holds for a supplied continuous native distance on all of \(K\), including nonlawful draft tuples; a distance defined only between lawful states cannot be applied to those drafts without an extension.

**Proof.** The empty-set statement follows from attainment of the minimum and the absence of zeros. For (36), suppose a sequence \(a_j\in K\) has \(r(a_j)\to0\) but remains at distance at least \(\eta>0\) from \(Z\). A subsequence converges to \(a_\infty\in K\). Continuity gives \(r(a_\infty)=0\), and \(\operatorname{dist}(a_j,Z)\le\|a_j-a_\infty\|\) along this subsequence, a contradiction. For the continuous native-distance variant, replace the final norm by \(d_N(a_j,a_\infty)\to0\). ∎

When \(Z\ne\varnothing\), and \(K,r\) and the chosen distance relation are effectively semialgebraic, Theorem 1 can compute a sufficient residual threshold for any prescribed positive rational or real-algebraic distance \(\tau\). One exact construction minimizes \(r\) over

\[
\{a\in K:\operatorname{dist}(a,Z)\ge\tau\}.
\]

If this set is empty, the distance target already holds everywhere in \(K\). Otherwise its minimum \(\mu\) is positive, and \(r(a)\le\mu/2\) implies \(\operatorname{dist}(a,Z)<\tau\). The distance condition is expressible by quantifying over \(Z\), so this is an effective construction in the stated family.

Compactness is sufficient, not necessary. A suitable compact residual sublevel can replace \(K\). Neither an unspecified bounded region nor arbitrary computable continuity supplies an algorithmic modulus by itself.

The controls in §7 show why the residual formula and the domain matter: escape to infinity defeats the first example, while the second has exact moduli \(t\) and \(t^{1/3}\).

### A directly checkable local certificate

For a square \(C^1\) native system \(F(z)=0\), let \(A\) be an invertible matrix and \(B=\{z:\|z-z_0\|\le R\}\) a closed norm ball. Verify

\[
\|AF(z_0)\|\le\eta,\quad
\sup_{z\in B}\|I-A\,DF(z)\|\le q<1,\quad
\eta+qR\le R.
\tag{37}
\]

Then \(T(z)=z-AF(z)\) maps \(B\) into itself and is a contraction. Its iterates converge to one fixed point \(z_*\in B\), with

\[
F(z_*)=0,\qquad
\|z_*-z_0\|\le\eta/(1-q).
\tag{38}
\]

Indeed, the derivative bound makes \(T\) \(q\)-Lipschitz, the last inequality proves \(T(B)\subseteq B\), and the successive differences of the iterates are bounded by a convergent geometric series. The limit is fixed by continuity. Invertibility of \(A\) turns the fixed-point equation into \(F(z_*)=0\); contraction proves uniqueness in \(B\).

For polynomial \(F\), outward-rounded interval arithmetic on \(DF\) over \(B\) can justify the uniform bound in (37). The ball must also satisfy the native inequalities, permitted domain and observation errors. For example, verified Lipschitz bounds \(L_i\) for observations give the sufficient checks

\[
|o_i(z_0)-d_i|+L_iR\le\epsilon_i.
\]

This is an explicit way to justify a regularity condition rather than infer one from a small plotted residual. Validated interval Newton and Krawczyk methods provide related simultaneous root certificates [4].

Failure of (37) is not infeasibility. For \(F(x)=x^3\), its derivative at zero makes this simple contraction test fail for every constant preconditioner, although the unique root is exactly known. Nor does local uniqueness identify the original specimen without evidence that every relevant consistent state lies in the certified region.

## 9. An independently specified native case: trajectories

Let a native state be an entire finite trajectory

\[
z_{k+1}=f(z_k),\qquad 0\le k<N.
\]

The observed marks \(a_0,\ldots,a_N\) have local step residual at most \(\delta\):

\[
|a_{k+1}-f(a_k)|\le\delta.
\]

A common trajectory witness within radius \(\tau\) means

\[
\exists z_0\;\forall k\in\{0,\ldots,N\},\
|f^k(z_0)-a_k|\le\tau.
\tag{39}
\]

For a polynomial \(f\) and finite \(N\), introducing all \(z_k\) and their recurrence equations makes (39) another instance of Theorem 1. The native trajectory laws are supplied independently of the graph-height example; the shared mathematical step is joint feasibility of one tuple, followed by quantified readback.

### Same local residual, different global reconstruction budgets

For \(f(x)=x\), take \(a_k=k\delta\). Every local residual is exactly \(\delta\), while every native trajectory is constant. The exact best repair is

\[
\inf_p\max_{0\le k\le N}|k\delta-p|=N\delta/2.
\tag{40}
\]

The endpoints \(0,N\delta\) force this lower bound; the midpoint \(p=N\delta/2\) attains it. If the initial state is fixed at \(0\), the maximum error is \(N\delta\).

For \(f(x)=\lambda x\), \(0\le\lambda<1\), use the single exact trajectory \(z_k=f^k(a_0)\). If \(e_k=|a_k-z_k|\), then

\[
e_{k+1}\le\delta+\lambda e_k,\qquad e_0=0,
\]

so

\[
e_k\le\delta(1-\lambda^k)/(1-\lambda)
\le\delta/(1-\lambda).
\tag{41}
\]

Taking \(a_0=0\), \(a_{k+1}=\lambda a_k+\delta\) attains the finite bound in (41) at every step. Thus these examples have the same local residual \(\delta\).

For \(N=100,\delta=10^{-3},\lambda=1/2\), the identity system needs best existential radius \(1/20=0.05\), while the contraction has a common witness within \(1/500=0.002\), even with its initial state fixed to the initial reading. A requested radius \(0.01\) therefore rejects the former horizon and accepts the latter.

In the identity example, restricting the claimed horizon to \(N\le2\tau/\delta\) is an attainable remedy for an existential trajectory; the fixed-initial-state requirement gives \(N\le\tau/\delta\). The initial-state quantifier must not be changed silently.

This is exactly the type of common-witness promise studied by shadowing. Existing shadowing theorems supply it under their dynamical hypotheses; they do not follow from local residual accuracy alone [5]. The elementary examples above do not rely on those hypotheses or on a failed routine.

## 10. Identification can remain impossible at arbitrarily high precision

Consider a point on an oriented calibrated line whose native law is \(x^2=1\). Native equivalence is equality, so the positions \(-1\) and \(+1\) are distinct. Suppose the only permitted probe is the unsigned squared distance \(o(x)=x^2\).

The graphic therefore exposes only the unsigned measurement, with identical marks for the two signs. It does not also display the specimen's signed position; that would provide an additional permitted observation.

Even an exact observation \(o(x)=1\) leaves

\[
\mathcal C=\{-1,+1\}.
\]

Reconstructing \(x_*=+1\) is lawful. It cannot warrant the claim that a fixed original specimen lies to the right of the origin.

**Access theorem.** If two admissible states give exactly the same values for every permitted probe, any adaptive sequence of those probes has the same transcript on the two states. A guaranteed answer to a predicate that differs between them is impossible through that access.

**Proof.** The first probe has the same answer. Inductively, identical previous answers lead to the same next probe and answer. Any final output is therefore the same. Randomization cannot give a guarantee either: fix the same random choices in both executions. ∎

One extra oriented sign bit is necessary and sufficient in this two-state example. It can be acquired by a signed-position instrument whose error is strictly less than \(1\), so its intervals for \(-1\) and \(+1\) are disjoint. Increasing the accuracy of the squared-distance probe supplies no such bit.

For \(M\) pairwise distinguishable alternatives, at least \(\lceil\log_2M\rceil\) additional binary answers are required in the worst case, by counting distinct transcripts. This concerns the distinctions needed by the task; a query constant on those alternatives needs none.

For a real scalar query with finite attained extrema \(L,U\) over \(\mathcal C\), the best single numerical answer with uniform absolute-error guarantee has error

\[
\eta_{\min}=(U-L)/2,
\]

attained by \((L+U)/2\). Necessity follows by applying the claimed error to both extrema. That answer need not be a value obtained at one native state; demanding such a state is a different optimization. This explains why a good reported number alone is weaker than a reusable reconstruction.

## 11. Why the input language must be restricted

No total procedure can decide common-witness existence for every unambiguous native presentation.

Given a program \(P\), let legal native states be integers \(n\) such that \(P\) halts within \(n\) steps. Membership of each proposed state is decidable by a finite simulation. Let every state have the same exact observation \(0\).

A common witness exists if and only if \(P\) halts. A procedure that always returned either a witness or a correct impossibility certificate would decide halting. To recall the obstruction directly: if a total halting decider existed, a program could run that decider on its own description and loop precisely when the decider said it halts, giving a contradiction.

Even a compact domain and a computable continuous residual are insufficient for a universal exact decision algorithm. Define

\[
a_P=
\begin{cases}
2^{-T},&P\text{ first halts at step }T,\\
0,&P\text{ never halts}.
\end{cases}
\]

To approximate \(a_P\) with error at most \(2^{-N}\), simulate \(P\) for \(N\) steps; return its exact value if it has halted, and zero otherwise. Thus \(a_P\) is a computable real, uniformly from \(P\).

On \(K=[0,1]\), let \(r_P(x)=a_P\). This is continuous and computable. Its zero set is nonempty exactly when \(P\) never halts. A universal zero-set emptiness decision would again decide halting.

These results do not obstruct the rational semialgebraic theorem: an arbitrary computable real supplied through an approximation routine is not a rational or real-algebraic coefficient supplied with exact algebraic data. The effective presentation hypothesis is consequential.

## 12. Comparison with the applicable baselines

The relevant comparison uses the same laws, observations, error budget and native task. Switching the permitted perturbations changes the problem.

| Method | What it gives on this task | What must be supplied or checked |
|---|---|---|
| Structured backward error | Minimum joint observation adjustment making one native state exact | Specify which observations may change and hold the native laws fixed [6] |
| Difference constraints / rational LP | Complete graph feasibility, witness, inconsistency and sharp linear readback | Derive one variable per native vertex and all coupled inequalities from the calibrated strips [2] |
| Minimum cycle mean | Exact uniform graphical correction in the equal-scale graph case | Use the full directed constraint graph; unequal scaling needs cycle ratios or LP [3] |
| Condition numbers and error bounds | Convert an appropriate residual into distance on a specified domain | Justify the zero set, units, neighborhood and constants; the cubic control needs a nonlinear modulus [7] |
| Validated numerics | A simultaneous local root and, under the certificate, local uniqueness | Verify the whole system and the observation/domain restrictions; an unsuccessful inclusion test is inconclusive [4] |
| Real algebraic decision | Complete semialgebraic feasibility and quantified readback, including singular cases | Finite exact polynomial presentation; compactness/continuity for attained optimization [1] |
| Shadowing | One exact trajectory explaining all time samples under a specified bound | Verify the required dynamical hypotheses and whether the initial state may change [5] |

For the graph family, the difference-constraint baseline already suffices at the stated budget. The supplied implementation uses that construction and minimum cycle mean, rather than a more expensive generic real-algebraic solver. No improvement over those standard algorithms is asserted.

For nonlinear equations, a small validated local certificate can be preferable to global elimination. Equation (37) states a concrete sufficient test. A global infeasibility claim requires a global certificate; failing that local test is not one.

Backward error permits different meanings depending on which data can change. For Q177, repairing the whole observation vector while holding the laws fixed is appropriate. Repairing each law independently, or changing the law parameters, does not establish (1). This distinction is part of the perturbation model, not an objection to backward-error analysis.

### The three supplied project references

These comparisons use the linked revision, 1595e0a, rather than an unspecified current checkout.

- **Perturbations of supplied cues.** Its documented inputs already distinguish complete discrimination, one-sided certification and an uncertain answer. It audits supplied stochastic, geometric and law data, with their semantic relationship supplied by the user [8]. Here (1), the native queries and their calibration explicitly provide that relationship. A cue margin alone is not a common-state proof.
- **Costs and conditioning of charts.** Its documented task compares admitted charts, scale-normalized margins and specified grid resolutions for supplied rational geometry and predicates [9]. Once a witness has been reconstructed, it can guide its rendering. For the cubic control, the native-distance requirement first determines the residual budget; a chart change must preserve that contract. Choosing a chart does not by itself reconstruct a state from inconsistent marks.
- **Refinements of a fixed lawful specimen.** Its documented affine compiler derives query bounds from fixed native laws, linear probes and a stable specimen identifier, with sharp bounds conditional on joint consistency [10]. In the graph case, feed it the law \(p_A=0\), probe rows \(e_v-e_u\), the original intervals divided by \(30\), and the midpoint query row \((e_A+e_C)/2-e_B\). Theorem 2 supplies a separate joint feasibility certificate. The original-specimen conclusion still depends on the acquisition contract; a constructed witness can instead be explicitly selected as a new synthetic specimen.

This derives the native problem and readback from available inputs without assuming a previously known inverse or using a renderer's preferred tolerance as evidence.

## 13. Reproducible checks and closure

The accompanying Python program uses exact rational arithmetic. It implements the graph construction, returns a witness or a negative cycle, computes the exact uniform correction, and checks the certificates independently of the search routines. The demonstration also checks the positive native uses, the optimal-estimation distinction, the supplied numerical controls, the annulus and the basis-cycle trap. Its scope is the graph family and these explicit controls, not an implementation of general quantifier elimination.

The accompanying figure generator creates precise diagrams and a residual plot. The numerical assertions are established by the equations and rational checks; the pictures illustrate the physical access and the resulting choices.

### Reproduce the delivered results

Run these commands from the extracted bundle directory:

    python3 Q177-native-witness.py --self-test
    python3 Q177-native-witness.py --demo > Q177-certificates.json
    python3 Q177-native-witness.py --verify Q177-certificates.json
    python3 Q177-native-witness.py --solve Q177-positive-input.json > Q177-positive-certificate.json
    python3 Q177-native-witness.py --verify Q177-positive-certificate.json --against Q177-positive-input.json
    python3 Q177-figures.py --input Q177-certificates.json --output .

The solver and checker require only Python 3.10 or later and its standard library. The last command additionally requires Matplotlib. The figures are delivered in both PNG and SVG formats, so running the renderer is optional.

The verifier without an external input checks the mathematical claims about the data embedded in the certificate. The external-input option additionally compares the normalized rational graph data and requires exactly the requested ordered query certificates. It does not authenticate a physical acquisition or infer the native meaning of an unstated calibration.

The delivered verification record reports 72 deterministic rational graph checks: 52 feasible and 20 infeasible. Their optima agree with an independent exhaustive simple-cycle calculation on graphs of at most six vertices, and their feasibility verdicts agree with an independent negative-cycle calculation. Five corrupted mathematical certificates and two input-binding failures were rejected. The complete demonstration was also verified after replacing every reconstruction and optimization entry point with a function that raises an exception; certificate checking still succeeded.

These finite checks audit the implementation. The theorems and proofs above establish the general claims.

### Requirement closure

| Request in Q177 | Resolution |
|---|---|
| Native laws, observations, errors, equivalences and nearby states | §§1–2 |
| Existence versus identification of an original specimen | §2; explicit distinction in §§5, 10 |
| Construct a decoder from laws and observations | Theorems 1–2 |
| Return a useful bound or checkable native certificate | Negative cycles, witness coordinates, critical cycles and sharp ranges in §§4–5 |
| Preserve joint use after separate local repairs | Equations (6)–(8); basis-cycle counterexample |
| Consequential mark, coordinate, domain or use decision | §5 edit bound; §6 period/cut; §7 residual coordinate; §9 horizon; §10 sign bit |
| Price information, graphical repair and native readback | §§4.4, 5.5, 6.2, 10 |
| Same local accuracy with different global conclusions | Annulus versus cut strip; identity versus contraction trajectories |
| Fresh common witness and at least two compatible native uses | Equations (21), (24) and the explicit lawful edit |
| Substantive negative case, not failed numerical search | Cycle contradiction, escape-to-infinity control, indistinguishable probes and undecidability reduction |
| Justify or request regularity | Compactness criterion and the checkable certificate (37) |
| Compare with applicable established methods at the same budget | §12 |
| Separate graphical error, source-law uncertainty and intended use | §1.3 and the quantified conclusions |

The remaining choices are explicit input choices—native equivalence, acquisition contract, intended query and cost objective—not unresolved mathematical steps. Within the stated effective family the procedure decides the requested promise; outside it, the given obstructions identify what additional information or restriction is required.

## References

[1] Saugata Basu, [*Algorithms in Real Algebraic Geometry: A Survey*](https://arxiv.org/pdf/1409.1534), especially §2.1 (effective real quantifier elimination), §2.2 (sample points) and the complexity discussion.

[2] MIT OpenCourseWare, [*6.046J Design and Analysis of Algorithms, Lecture 11: All-Pairs Shortest Paths*](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/312f4a419009b58f8147b75975db4347_MIT6_046JS15_lec11.pdf), Spring 2015, difference constraints, pp. 5–7.

[3] Richard M. Karp, [*A Characterization of the Minimum Cycle Mean in a Digraph*](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1977/Archive/ERL-m-77-47.pdf), UCB/ERL M77/47 (1977); published in *Discrete Mathematics* 23 (1978), 309–311.

[4] Siegfried M. Rump, [*Verification methods: Rigorous results using floating-point arithmetic*](https://www.tuhh.de/ti3/rump/intlab/ActaNumerica2010.pdf), *Acta Numerica* 19 (2010), 287–449, §13, especially Theorems 13.2–13.3 and the discussion of multiple roots.

[5] Sergei Yu. Pilyugin and Sergey Tikhomirov, [*Lipschitz shadowing implies structural stability*](https://arxiv.org/pdf/1010.3688), definitions and Theorem 1.

[6] Nicholas J. Higham, [*What Is Backward Error?*](https://nhigham.com/2020/03/25/what-is-backward-error/) (2020), especially the definition and the choice of which inputs may be perturbed.

[7] Alexander Y. Kruger, [*Error Bounds and Metric Subregularity*](https://arxiv.org/pdf/1405.1130), definitions of local error bounds and metric subregularity.

[8] DiagramaticMaximaliism, [stochastic robustness engine, README at revision 1595e0a](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/stochastic_robustness/README.md).

[9] DiagramaticMaximaliism, [chart conditioning engine, README at revision 1595e0a](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/chart_conditioning/README.md).

[10] DiagramaticMaximaliism, [refinement readings engine, README at revision 1595e0a](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/refinement_readings/README.md).
