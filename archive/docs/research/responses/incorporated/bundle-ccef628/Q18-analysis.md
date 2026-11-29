# Q18 — verified partial results; the general decision problem remains unresolved

## Status

This document does **not** give the terminating, sound and complete synthesis procedure requested in `Q18-request-01.md`, and it does **not** prove that such a procedure is impossible. In particular, no computable bound on the size of a realizing circular planar graph has been established here for general input. The central request remains unresolved. This analysis responds to [Q18-request-01](../../open/Q18-request-01.md).

Appendix AO.3 gives an exact reduction of the general question to consecutive triples of unit boundary springs. The reduced problem still permits an arbitrary interior. Appendices AP–AQ exhibit three measured cross poles requiring exactly 5,607 positive interior masses, and bound the number of additional rates visible at the first port. This is a sharp lower bound over completions of the specified measurements. The results below establish algebraic witnesses and a positive-instance recognition procedure, solve the affine case and the circular planar one-pole case for every terminal count, and decide every response with two distinct finite poles on two or three terminals. The two-terminal bound is six vertices; the three-terminal bound is 24 vertices (Appendix AD), with no restriction on residue ranks. They also prove several obstructions to proposed general solutions and identify exactly why the two cited synthesis theories do not settle the stated problem. Appendices J and N give two input tests that decide further circular planar cases with any number of poles. Failure to find an applicable theorem is not a proof that the problem is known to be open or undecidable.

Appendices AT–AV use static harmonic positions to handle shared wiring, bound witnesses under the stated rank and path hypotheses, and characterize the first two proper moments when the leading moment is diagonal. At full coupling rank on this diagonal class AV.1 decides the prescribed response and attains the smallest possible positive-mass count.

Appendix AW characterizes the first nonzero off-diagonal coefficient at arbitrary common or port-dependent depths. Its full-input tests match every coefficient on the stated spectral classes, and its six-port example passes every circular-minor test in K while admitting no disk.

AY proves that the polynomial equilibria characterize the arbitrary-wiring sample closure with no size bound. BA obtains exact finite scalar synthesis after any positive stiffness perturbation of the specified form. AZ gives a disk approximation bound using the sum of inverse physical rates.

All new claims below are accompanied by proofs. Appendices B, D, F, H, I, J and K include complete runnable SymPy programs. They verify the stated exact identities, two-terminal constructions, and rational exclusion certificates; none is a general synthesis algorithm.

| Input class | Result proved here | Location |
|---|---|---|
| Affine response, arbitrary terminal count | Terminating decision and synthesis by static circular planar synthesis | Section 8.1 |
| One distinct finite pole, arbitrary terminal count | Terminating decision and synthesis; at most $1+n^2[n(n-1)+1]$ vertices | Section 8.4 and Appendix C |
| Two terminals and two distinct finite poles | Explicit necessary and sufficient inequalities; at most six vertices and eight springs | Section 8.5 and Appendix D |
| Two terminals, any pole count, all faster cross coefficients nonpositive | Explicit necessary and sufficient inequalities; at most $3s+1$ vertices for $s$ poles | Section 8.6 and Appendix G |
| Two terminals, all faster coefficients proportional to the two-terminal Laplacian | Sharp construction with $s+\operatorname{rank}R_1-1$ positive interior masses | Section 8.7 and Appendix H |
| Arbitrary pole count without planarity | Exact compact finite-support formulation, with no support-size bound | Appendix E |
| Rank-one total residue, any terminal count and pole count | Terminating planar synthesis by a one-pole reduction and explicit mass and spring attachments | Appendix J |
| Common realization at finitely many sample arguments | Matching the target at any $2s+3$ positive arguments forces equality everywhere, even for a trial network of unknown order | Section J.3 |
| Circular minors, any pole count | Complete monotonicity is necessary; a four-terminal scalar network violates it despite planar realizability at each argument | Appendix K |
| Two distinct poles, arbitrary terminal count, crossings permitted | A finite graph bound decides unrestricted scalar synthesis | Section L.1 |
| Three-connected witnesses, at least three terminals, bounded number of vertices per massless component | Computable size bound from disjoint paths in the disk | Appendix M |
| Every admissible mass row couples to three terminals in an independent set of the high-frequency spring graph | An input test bounds all positive masses and yields a finite planar synthesis bound, for any number of poles | Appendix N |
| Two terminals and a nonzero constant cross numerator over the full pole denominator | Exact planar synthesis attaining the minimum number of positive interior masses | Appendix O |
| Two boundary terminals, a budget of at most three positive interior masses | Exact decision with arbitrarily many massless vertices; at most one auxiliary vertex is needed | Appendix P |
| Approximation of a prescribed response at $2s+3$ frequencies | Uniform stability on every compact positive interval; exactness of bounded-vertex limits; effective separation outside the closure at fixed positive-mass budget | Appendix Q |
| A realization whose reduced inter-mass couplings have a rank-$t$ diagonal completion | At most $r(t+b)$ positive interior masses suffice, with the original disk embedding, for proper dimension $r$ and total residue rank $b$ | Appendix R |
| Triangle-free proper interaction graph, each pair satisfying (S.1) or (S.2) | Input-only decision and algebraic synthesis for arbitrary terminal and pole counts; includes all triangle-free two-pole inputs | Appendix S |
| Proper entries on alternating terminal pairs | An exclusive common component forces a common first cross rate and rank-one products there; a scalar two-pole input satisfies every dynamic circular-minor product test but violates this condition | Appendix T |
| Two terminals with reduced cross numerator of degree at most one; more generally the zero locations of Appendix U | Exact decision on the affine-numerator class for arbitrary pole count and a finite path synthesis test that also applies to the edges of Appendix S | Appendix U |
| Tree realization with arbitrary masses, unobserved leaves, and prescribed terminal order | Terminating decision and algebraic synthesis; a bound from the input counts repeated side-branch resonances and extends to cacti with a given cycle budget | Appendix V |
| Observable dimension equals the coupling rank and the terminal columns satisfy the selection conditions of Appendix W | Exact disk synthesis with arbitrary hidden masses and arbitrary pole count, including dense proper responses | Appendix W |
| Fixed positive-mass budget, each massless component touching at most four marks | Exact decision; at most six springs per retained component even for noncofacial contacts | Appendix X |
| Coupling rank equals observable dimension with pairwise orthogonal nonzero selected terminal columns spanning the coupling space; rank two with an independent triple in the constant spring support | Exact decisions allowing shared massless wiring at the selected terminals | Appendix Y |
| Range of the leading proper coefficient, any rank | A cyclic sign-change bound is necessary; at rank two it characterizes exactly the attainable leading coefficients. Two rank-one modes also admit an exact test for their entire proper part with the static coefficient free | Appendix Z |
| Every possible component passes the residue-space test in Z.2 | Exact decision for the full prescribed response, including overlapping terminal supports and arbitrarily many poles | Section Z.2 |
| Two visible rates, at most three active terminals, faster residue of rank one | Full prescribed-response decision with no rank bound on the slower residue; includes every three-terminal response of proper dimension at most two | Appendix AA |
| Static marked response on three outer terminals and two named interior sites, proportional terminal coupling columns | Necessary and sufficient pair stiffness inequality; at most one auxiliary vertex | Appendix AB |
| Three-connected witness with bounded contact count in each massless region | Input and contact budget bound the actual number of positive interior masses independently of the sizes of massless regions | Appendix AC |
| Three terminals and two visible rates, all residue ranks | Necessary and sufficient semialgebraic residue test; at most 24 vertices for the full prescribed response | Appendix AD |
| Two visible rates and triangle-free leading coupling graph | Exact disk decision for any terminal count and arbitrary constant coefficient | Appendix AE and AE.3 |
| Two rates, a full-support rank-one slow residue, and leading coupling on a star with three or more leaves | Exact inequalities and one-hub synthesis; a separator is forced with four or more leaves | Sections AE.1–AE.3 |
| All four-terminal pairing products agree, all cross entries are nonzero, and (AF.1) holds | Complete decision at arbitrary pole count by finite recovery of the exposed separator and synthesis of its pair branches | Appendix AF |
| Full-support rank-one slow residue, arbitrary faster poles | Necessary covariance cone at the slow pole; a dense full-rank example passes every circular-minor test and violates (AG.1) | Appendix AG |
| Two terminals, three poles, rank-one middle and fast residues | Necessary and sufficient inequalities with disk synthesis, allowing any hidden spectrum | Appendix AH |
| Only the proper cross entry of a pair is prescribed | Positive time kernel is necessary and sufficient; a symmetric mass path gives rational completion for rational input | Appendix AI |
| Rank-one cut between consecutive blocks | Computable pole bound after clamping a forced separator; complete decisions include two-, three- and four-pole families | Appendix AJ |
| Two terminals, a positive drive in the common kernel of all intermediate residues | Three inequalities decide arbitrary pole count; at three poles a rank-one middle residue suffices with arbitrary outer ranks | Appendix AK |
| Arbitrary-rank common cross-frequency profile, diagonal slack and nonalternating constant pairs | Finite disk decision and algebraic synthesis for any number of terminals and poles | Appendix AL |
| Finite admissible site types with the harmonic-line and contact conditions of AM | Exact disk decision at arbitrary pole count, including saturated triangle-free leading Gram data with arbitrary constant stiffnesses | Appendix AM |
| General scalar force balance | Finite polynomial rejection certificates, exact unrestricted decision for finite admissible site sets, and unrestricted approximation on compact positive intervals when every degree passes | Appendix AN |
| Shared reduced terminal couplings in a disk | Two sites can share only a union of two constant-stiffness cliques. An odd-cycle test bounds mass counts, and clamping uniquely identified sites decides further cases with hidden interior masses | Appendix AO and AO.1–AO.2 |
| All inputs passing the elementary checks | Exact reduction in both directions to zero terminal masses, identity constant coefficient and consecutive triples of unit boundary springs | Section AO.3 |
| Three cross poles and a fixed three-pole second diagonal | Sharp asymptotic minimum mass count, exact 5,607-mass example, and lower bounds on first-diagonal pole count and residue budget | Appendices AP–AQ |
| Two-gate regions, and witnesses with direct terminal couplings | Local proper dimension bound and bounded disk synthesis at full coupling rank for the direct-coupling witness class | Appendix AR |
| Cross measurement with a prescribed physical spectral ceiling | Exact disk completion test with one optional fixed diagonal, and sharp asymptotic minimum ceiling for AP | Appendix AS |
| Full coupling rank and terminal contacts satisfying (AT.1) | Exact disk decision with arbitrarily large shared massless wiring, including diagonal constant terms and matching leading support | Appendix AT |
| Proper dimension at most one above coupling rank, with bounded lengths of massless paths | Bounded synthesis with arbitrary separating pairs; an additional contact-span test decides unrestricted inputs | Appendix AU |
| Diagonal leading moment, arbitrary higher dynamics | Exact two-moment projection, circular-minor obstructions, and minimum-mass synthesis for a full input when coupling rank equals proper dimension | Appendix AV |
| First off-diagonal interactions at prescribed orders | Exact parity-dependent projection, sharp positive-mass and dimension counts, and full synthesis for the spectral classes in AW.1–AW.2 | Appendix AW |
| Fixed mass budget and massless regions linked through successive contact faces | Exact static replacement and bounded disk synthesis, including one additional protected contact | Appendix AX |
| Unbounded-order approximation at the samples | Complete rejection hierarchy outside the scalar closure with crossings allowed, and a disk closure test under an inverse-rate budget | Appendices AY–AZ |
| Scalar closure under the stiffness perturbation (BA.1) | Exact finite synthesis for every positive perturbation with arbitrary wiring, and a computable feasibility threshold | Appendix BA |
| Joint divided differences at all positive frequencies | Finite planar exclusion test stable under approximation with unbounded hidden rates and mass counts | Appendix BB |
| Three terminals and entrywise nonnegative residue matrices | Exact synthesis of the whole proper part with the minimum mass count and a computable sufficient rim stiffness for fully prescribed inputs | Appendix BC |
| Approximation with bounded positive-mass count | Reduction of exactness at a rational disk sample limit to closure of purely static marked disk responses | Appendix BD |
| Three outer labels and interior marks | Spherical embedding obstruction for static closure, and exact five-mark synthesis when two coupling ratios coincide | Appendix BE |
| Bounded interior treedepth or bounded total interior spring stiffness | Exact decision at fixed treedepth and effective exclusion outside the stiffness-budgeted sample closure | Appendix BF |
| Cofacial masses and a bounded number of contacts per massless region | Exact decision without a pole, degree or cut-vertex budget | Appendix BG |
| Outerplanar terminal core of bounded cycle rank | Exact decision with arbitrary massless wiring and terminal-free attachments, including the unicyclic case | Appendix BH |
| Bounded trace after eliminating massless vertices, with bounded contacts per massless region | Effective separation outside the corresponding disk sample closure | Appendix BI |
| Collinear residues below the largest rate | Exact three-terminal decision and a sparse-leading decision at seven or more terminals, both at arbitrary pole count | Appendix BJ |
| Two rates, or the componentwise dimension test, with bounded massless path length | Exact disk decision preserving the path bound, including entirely positive interiors | Appendix BK |
| Signed terminal drives and residue budgets | Algebraic modulus obstruction, including full-rank three-pole inputs outside the scalar sample closure | Appendix BL |
| Symmetric pair with one odd rate and compulsory hidden dynamics | Inverse parameter test for a split endpoint and an exact five-mass example | Appendix BM |
| Two rationally independent rate differences in a proper cross entry | Terminating cross-density test, including every three-pole cross entry | Appendix BN |
| Parallel two-terminal pieces with a unique terminal path, at any pole count | Exact linear feasibility test with both measured diagonals and explicit path synthesis | Appendix BO |
| Three-rate pairs assembled across positive separating masses | Exact full-input synthesis test and a necessary connectivity condition for disks with compulsory faster modes | Appendix BP |
| Four or more terminals with equal four-terminal pairing products | Unrestricted full-input decision under the individual terminal pole counts and feedthrough tests in BP.1 | Section BP.1 |
| Limits of fully measured scalar responses at arbitrary hidden order | Finite common strictly positive heat coordinates, and a sharp three-rate factorization threshold excluding full inputs even for arbitrarily large diagonal budgets | Appendix BQ and Sections BQ.1–BQ.2 |
| Three-rate pairs with normalized interior stars or five-mass forests | Exact decisions with unrestricted terminal contacts, a five-mass inverse construction, and the split-path threshold | Appendix BR and BR.1 |
| Two terminals with a normalized interior forest and a bounded number of contacts at one active port per component | Exact full-input decision with arbitrary massless wiring | Section BR.2 |
| Bounded number of distinct physical rates, any terminal count | Exact synthesis with positive interiors, bounded massless path length or at most four contacts per massless region, preserving the rate budget | Appendix BS |
| Positive interior masses on minimum separators for consecutive terminal splits | Maximal circular minors bound witness size for exact disk synthesis and constrain invisible rates seen at an interior minimum cut | Appendix BT |
| General circular planar input | No complete decision procedure or impossibility proof established | Section 11 |

## 1. Energy, positivity, and an observable total mass

Let $T$ be the terminal set, $I$ the interior vertex set, and $L$ the weighted spring Laplacian. For any terminal displacement $x\in\mathbb R^n$,

\[
x^{\mathsf T}W(z)x
=\min_{u_T=x}\left[
\sum_{\{v,w\}\in E}k_{vw}(u_v-u_w)^2
+z\sum_v m_vu_v^2\right].
\tag{1}
\]

The Hessian in the interior variables is $2(L_{II}+zM_I)$. The matrix $L_{II}$ is positive definite: extend an interior vector by zero at all terminals; zero spring energy forces equal values along every edge, and connectedness then forces every value to be zero. Thus the minimum is unique for all $z\ge0$, including $z=0$.

It follows that every realizable response is regular at zero and satisfies

\[
W(0)=W(0)^{\mathsf T},\qquad
W(0)\mathbf1=0,\qquad
\operatorname{rank}W(0)=n-1.
\tag{2}
\]

If at least one mass is positive, $W(z)\succ0$ for every $z>0$. Indeed, zero energy in (1) forces all displacements to be equal, and a positive mass then forces that common value to be zero.

Write the minimizing extension as $u=E(z)x$, so

\[
E_T(z)=I_n,\qquad
E_I(z)=-(L_{II}+zM_I)^{-1}L_{IT}.
\]

Every entry of $E(z)$ is nonnegative. To see the inverse sign directly, a symmetric positive definite matrix $S$ with nonpositive off-diagonal entries can be written $S=\alpha I-N$, where $N\ge0$ and $\alpha>\lambda_{\max}(S)$. Its inverse is the entrywise nonnegative convergent series $\alpha^{-1}\sum_{j\ge0}(N/\alpha)^j$.

Differentiating $W=E^{\mathsf T}(L+zM)E$, the terms involving $E'$ vanish because $E'_T=0$ and $((L+zM)E)_I=0$. Hence

\[
\boxed{W'(z)=E(z)^{\mathsf T}ME(z).}
\tag{3}
\]

A symmetric matrix is **completely positive** when it is a finite sum of matrices $bb^{\mathsf T}$ with $b\ge0$ entrywise. Equation (3) proves that $W'(z)$ is completely positive for every $z\ge0$, not merely positive semidefinite and entrywise nonnegative.

At zero, $E(0)\mathbf1=\mathbf1$. Therefore

\[
\boxed{\mathbf1^{\mathsf T}W'(0)\mathbf1=\sum_v m_v.}
\tag{4}
\]

The total mass is determined by the input function. This does not bound the number of positive masses, because arbitrarily small positive masses are allowed.

A further immediate obstruction is useful when comparing with vector elasticity. If $W(z_0)\mathbf1=0$ for some $z_0>0$, applying (1) to $x=\mathbf1$ forces every mass to be zero. Thus such a response must be constant. For example,

\[
\left(1+\frac{z}{z+1}\right)
\begin{pmatrix}1&-1\\-1&1\end{pmatrix}
\]

cannot be realized by the stated scalar networks.

## 2. An exact algebraic form and constraints across different arguments

Partition $I=P\sqcup Z$, where $P$ consists of positive-mass vertices and $Z$ of zero-mass vertices. Eliminate $Z$ first:

\[
\widehat L=L_{T\cup P,T\cup P}
-L_{T\cup P,Z}L_{ZZ}^{-1}L_{Z,T\cup P}.
\tag{5}
\]

This is a connected weighted Laplacian: symmetry and zero row sums follow from those of $L$, and the inverse sign proved above gives nonpositive off-diagonal entries. This elimination is an algebraic argument; its resulting graph need not be planar.

Put

\[
D=M_T,\qquad A=\widehat L_{TT},\qquad
K=M_P^{-1/2}\widehat L_{PP}M_P^{-1/2},\qquad
B=-M_P^{-1/2}\widehat L_{PT}.
\]

Associativity of Schur complementation gives

\[
\boxed{W(z)=zD+A-B^{\mathsf T}(zI+K)^{-1}B,}
\tag{6}
\]

where $D$ is nonnegative diagonal, $K=K^{\mathsf T}\succ0$, $K_{ij}\le0$ for $i\ne j$, and $B\ge0$ entrywise. If $P=\varnothing$, the last term is zero.

For the orthogonal spectral projections $P_\lambda$ of $K$,

\[
W(z)=zD+A-\sum_\lambda\frac{R_\lambda}{z+\lambda},
\qquad R_\lambda=B^{\mathsf T}P_\lambda B\succeq0.
\tag{7}
\]

The residue of $W$ at $-\lambda$ is $-R_\lambda$; throughout this document $R_\lambda$ denotes the positive-sign coefficient in (7). Consequently all actual poles are simple and negative, the polynomial part has degree at most one, and the coefficient of $z$ is nonnegative diagonal. A pole disappears precisely when $P_\lambda B=0$. In particular, a degree count records observable modes and can omit internal modes.

Also,

\[
\sum_\lambda R_\lambda=B^{\mathsf T}B
\tag{8}
\]

is completely positive. Individual coefficients $R_\lambda$ need not be entrywise nonnegative when several poles are present.

Let $F(z)=zD+A-W(z)$. Its uniquely determined exponential kernel is

\[
G(t)=B^{\mathsf T}e^{-Kt}B,
\qquad F(z)=\int_0^\infty e^{-zt}G(t)\,dt.
\tag{9}
\]

Uniqueness here can be verified without a transform theorem: the Laurent coefficients of $F$ at infinity are $(-1)^jB^{\mathsf T}K^jB$, and these give all Taylor coefficients of the entire matrix function $G$.

Two restrictions follow.

**Strict sign restriction.** Each $G_{ij}$ is either identically zero or strictly positive for every $t>0$. Choose $\beta\ge\max_v K_{vv}$. Then $Q=\beta I-K\ge0$, and

\[
G_{ij}(t)=e^{-\beta t}\sum_{r\ge0}\frac{t^r}{r!}
B_i^{\mathsf T}Q^rB_j.
\tag{10}
\]

Every coefficient is nonnegative. Either all are zero or a positive coefficient makes the sum positive for every $t>0$.

**Joint Gram restriction.** For any finite list of terminals $i_a$ and times $t_a\ge0$,

\[
\Gamma_{ab}=G_{i_ai_b}(t_a+t_b)
\tag{11}
\]

is completely positive. It is the Gram matrix of the nonnegative vectors $e^{-Kt_a}B_{i_a}$. Symmetry of $K$ is essential to this equality.

These restrictions apply even when the planarity requirement is removed.

They are not sufficient, even when one nonnegative factor works for all terminal–time pairs simultaneously. Appendix F constructs a rational five-terminal, three-pole response that passes every joint Gram test and every fixed-argument circular planar test, but has no finite symmetric positive extension in any hidden dimension. Its rejection certificate is a reversible-flow inequality, after the moment identities force every hidden coordinate to one of five specified points.

Appendix E gives an exact finite-support formulation of symmetric positive extension. It bounds the normalized state coordinates in an explicitly computable compact polytope and specifies both their covariance and their pointwise force equations. The still-unbounded number of support points is the remaining obstruction to using that formulation as a general decision procedure; it also does not impose planarity.

## 3. Exact fixed-argument characterization and its finite algebraic test

For a symmetric real matrix $X$, set

\[
r=X\mathbf1,\qquad \Lambda=X-\operatorname{diag}(r).
\]

Fix $z_0>0$. There is an allowed connected scalar circular planar network whose response equals $X$ **at $z_0$** if and only if

1. $r\ge0$ entrywise;
2. $\Lambda$ is the response of a connected circular planar resistor network with the prescribed terminal order.

Here and below, a fixed-argument statement allows the chosen graph and its parameters to depend on $z_0$. The structural equivalence holds for real data. Its decision procedure takes rational or explicitly specified real algebraic data; it is not an algorithm on unspecified arbitrary real inputs.

### Necessity

Solve the network with terminal displacement $\mathbf1$, and denote its full displacement by $h$. The inverse sign and the maximum principle give $0<h_v\le1$. For a terminal $i$,

\[
r_i=\sum_{j\sim i}k_{ij}(1-h_j)+z_0m_i\ge0.
\]

The matrix

\[
L^h=\operatorname{diag}(h)(L+z_0M)\operatorname{diag}(h)
-\operatorname{diag}_T(r)
\tag{12}
\]

is a spring Laplacian on the **same embedded graph**, with spring constants $k_{ij}h_ih_j>0$. Its interior row sums vanish because $((L+z_0M)h)_I=0$; its terminal row sums vanish by subtraction of $r$. Since $h_T=\mathbf1$, its terminal Schur complement is $X-\operatorname{diag}(r)$.

### Sufficiency

Take a static planar realization of $\Lambda$, and put a mass $r_i/z_0$ at terminal $i$. Its response at $z_0$ is $X$.

The static test used here is finite. For disjoint sequences $P=(p_1,\ldots,p_k)$, $Q=(q_1,\ldots,q_k)$ in cyclic order $p_1,\ldots,p_k,q_k,\ldots,q_1$, Curtis–Ingerman–Morrow characterize circular planar responses by symmetry, zero row sums, and

\[
(-1)^k\det\Lambda_{P,Q}\ge0.
\tag{13}
\]

Connectedness adds $\operatorname{rank}\Lambda=n-1$. [CIM, Definition 1.1 and Theorem 3.]

For a rational $W$, asking whether this test holds at **every** $z>0$ is a finite first-order formula over the reals, hence decidable by quantifier elimination. Section 4 proves that passing it does not decide the original problem.

## 4. An explicit response that passes every fixed-argument planar test but is impossible

Let $C$ be the adjacency matrix of the five-cycle with terminals in its cyclic order, and let $J=\mathbf1\mathbf1^{\mathsf T}$. Define

\[
R=I_5+\frac35C+\frac1{10}J,
\qquad
\boxed{W_5(z)=\frac{27}{10}I_5-\frac{R}{z+1}.}
\tag{14}
\]

This input has rational coefficients. The eigenvalues of $R$ are

\[
\frac{27}{10},\quad
\frac{7+3\sqrt5}{10}\text{ twice},\quad
\frac{7-3\sqrt5}{10}\text{ twice}.
\]

They are strictly positive, and every entry of $R$ is strictly positive. Therefore the response has the form (7) with a positive definite coefficient $R$, and its proper exponential kernel $Re^{-t}$ is strictly positive entrywise.

### 4.1 An allowed planar realization at each selected positive argument

Write $L_{C_5}=2I-C$ and $L_{K_5}=5I-J$. Then

\[
W_5(0)=\frac35L_{C_5}+\frac1{10}L_{K_5}.
\tag{15}
\]

Realize this by five cycle springs of stiffness $3/5$, and one massless central vertex joined to each terminal by a spring of stiffness $1/2$. Eliminating the central vertex contributes $\tfrac1{10}L_{K_5}$. The springs can be drawn without crossings, with the cycle edges slightly within the disk.

For a fixed $\zeta>0$, divide every spring constant in this wheel by $\zeta+1$, and give each terminal mass $27/[10(\zeta+1)]$. At $z=\zeta$ its response is

\[
\frac{W_5(0)}{\zeta+1}
+\frac{27\zeta}{10(\zeta+1)}I_5=W_5(\zeta).
\tag{16}
\]

This meets every wiring restriction at the selected argument. The values vary with $\zeta$, so (16) is not a realization of the whole function.

### 4.2 A finite certificate excluding every common scalar network

Put $H=J-2C$. We first prove $x^{\mathsf T}Hx\ge0$ for every $x\ge0$.

Normalize $\sum_i x_i=1$, and maximize $f(x)=\sum_{\{i,j\}\in E(C_5)}x_ix_j$ on the simplex. Choose a maximizer with the fewest positive coordinates. If two such coordinates $x_u,x_v$ correspond to nonadjacent vertices, transferring their fixed sum between them makes $f$ affine in the transfer parameter. An endpoint of that interval has at least the same value and fewer positive coordinates, a contradiction. Hence the positive coordinates form a clique. The five-cycle has no triangles, so there are at most two, giving $f(x)\le1/4$. By homogeneity,

\[
x^{\mathsf T}Hx=(\mathbf1^{\mathsf T}x)^2-4f(x)\ge0.
\tag{17}
\]

But direct calculation gives

\[
\operatorname{tr}(HR)=5-6+\frac12=-\frac12.
\tag{18}
\]

If $R=\sum_a b_ab_a^{\mathsf T}$ with $b_a\ge0$, (17) would give $\operatorname{tr}(HR)=\sum_a b_a^{\mathsf T}Hb_a\ge0$. Thus $R$ is not completely positive.

Every allowed realization would satisfy $W_5'(0)=R$ completely positive by (3), contradicting (18). Therefore **no common scalar network realizes (14), even without planarity**.

This disproves a solution obtained by combining fixed-argument planar synthesis with the ordinary spectral and entrywise positivity conditions. It does not disprove the existence of a different decision algorithm.

## 5. A two-terminal obstruction that survives all alternating derivative sign tests

Let

\[
J_2=\begin{pmatrix}1&1\\1&1\end{pmatrix},\qquad
Q_2=\begin{pmatrix}1&-1\\-1&1\end{pmatrix},
\]

and define

\[
\boxed{W_2(z)=3I_2-\frac{J_2}{z+2}
-\frac{4Q_2}{z+3}-\frac{4J_2}{z+4}.}
\tag{19}
\]

Its static response is $W_2(0)=Q_2/6$. Its eigenvalues on the uniform and difference directions are, respectively,

\[
w_+(z)=\frac{z(3z+8)}{(z+2)(z+4)},\qquad
w_-(z)=\frac{3z+1}{z+3}.
\tag{20}
\]

Both are positive for $z>0$, and

\[
(W_2)_{12}(z)
=-\frac{z^2+3z+4}{(z+2)(z+3)(z+4)}<0.
\]

At any fixed $\zeta>0$, a single spring with stiffness

\[
k_\zeta=\frac{\zeta^2+3\zeta+4}
{(\zeta+2)(\zeta+3)(\zeta+4)}
\]

and two terminal masses

\[
m_\zeta=\frac{3\zeta+8}{(\zeta+2)(\zeta+4)}
\]

realizes $W_2(\zeta)$.

The proper kernel specified by (19) is

\[
G(t)=J_2e^{-2t}+4Q_2e^{-3t}+4J_2e^{-4t}.
\]

Its off-diagonal entry is

\[
G_{12}(t)=e^{-2t}-4e^{-3t}+4e^{-4t}
=(e^{-t}-2e^{-2t})^2.
\tag{21}
\]

This is nonzero, but vanishes at $t=\log2>0$, contradicting (10). Thus (19) has no allowed scalar realization.

This example satisfies more than finitely many sign tests. All three residue matrices of $3I-W_2$ are positive semidefinite. For every integer $r\ge1$,

\[
(-1)^{r-1}W_2^{(r)}(z)
=\int_0^\infty t^re^{-zt}G(t)\,dt
\]

is positive semidefinite and entrywise positive. Each such matrix is also completely positive: it has the form $\begin{pmatrix}a&b\\b&a\end{pmatrix}=bJ_2+(a-b)I_2$ with $a\ge b\ge0$. In particular,

\[
W_2'(0)=\frac1{18}J_2+\frac89I_2,
\qquad \mathbf1^{\mathsf T}W_2'(0)\mathbf1=2.
\]

Appendix A strengthens this example so that every entry of $G(t)$ is strictly positive, while a finite joint Gram certificate still excludes realization.

## 6. McMillan degree is not an upper bound on the required mass count

Take four terminals in cyclic order. For each adjacent pair $12,23,34,41$, insert an interior vertex of mass $2$, and join it to the two terminals by unit springs. Give the terminals zero mass. This allowed graph is a subdivided four-cycle.

Its response is

\[
W_4(z)=2I_4-\frac{R_4}{z+1},\qquad
R_4=\begin{pmatrix}
1&1/2&0&1/2\\
1/2&1&1/2&0\\
0&1/2&1&1/2\\
1/2&0&1/2&1
\end{pmatrix}.
\tag{22}
\]

The eigenvalues of $R_4$ are $2,1,1,0$. For this single simple pole, the minimal unrestricted state dimension is its residue rank, namely $3$: every state realization has residue rank at most its dimension, and a rank factorization supplies a three-dimensional realization.

Nevertheless every scalar spring–mass realization of (22) needs at least **four positive interior masses**. In (6), comparison at infinity forces $D=0$, $A=2I_4$. Since the coefficients $R_\lambda$ in (7) are positive semidefinite, absence of other poles forces $P_\lambda B=0$ for $\lambda\ne1$, and hence $R_4=B^{\mathsf T}B$.

For each nonnegative row $b$ of $B$, the zeros $(R_4)_{13}=(R_4)_{24}=0$ imply $b_1b_3=b_2b_4=0$. Its positive coordinates can therefore cover at most one edge of the four-cycle. The four positive entries $(R_4)_{12},(R_4)_{23},(R_4)_{34},(R_4)_{41}$ require at least four rows. The number of rows of $B$ is exactly the number of positive interior masses.

This refutes the proposed bound by minimal state dimension. It does not refute larger computable bounds.

Appendix I also disproves the proposed bound $N\le r(r+1)/2$ for the number of positive interior masses in a general scalar realization without planarity, where $r$ is the minimal symmetric proper-state dimension. Its rational example has $r=3$ and requires exactly seven masses. Seven exact Farkas certificates exclude all choices of six or fewer normalized hidden coordinates, including arbitrary unobservable modes. Section L.2 excludes planar realization of that example for every terminal order. The lower bound leaves larger computable bounds possible.

## 7. Fixed graphs, algebraic witnesses, and positive-instance recognition

Fix a connected finite graph with a disk embedding and the required terminal order. Assign a variable $k_e>0$ to each edge and $m_v\ge0$ to each vertex. Write the input matrix as $P(z)/q(z)$, with polynomial matrix $P$ and nonzero polynomial $q$, all over $\mathbb Q$.

For $S(z)=L_{II}+zM_I$, equality of responses is equivalent to the polynomial matrix identity

\[
q(z)\left[(L_{TT}+zM_T)\det S(z)
-L_{TI}\operatorname{adj}(S(z))L_{IT}\right]
-P(z)\det S(z)=0.
\tag{23}
\]

Set every coefficient of every entry to zero. Together with $k_e>0,m_v\ge0$, this is a finite semialgebraic feasibility problem over $\mathbb Q$. Invertibility on $z>0$ follows from connectedness, so clearing denominators introduces no spurious positive-domain solution. The case of empty $I$ uses $W=L_{TT}+zM_T$ directly.

Real quantifier elimination decides feasibility and can produce real algebraic sample coordinates. Equivalently, the field of real algebraic numbers is a real closed field, so any such rational-coefficient existential formula true over $\mathbb R$ is true over the real algebraic numbers. Thus a transcendental choice of network values is never essential once a finite topology is fixed. [BPR, Chapters 11, 13–14.]

Enumerating connected finite graphs and their finite combinatorial embeddings, retaining the disk embeddings with the given terminal order, and solving (23) recognizes all positive instances and returns algebraic values. Parallel edges can be combined and self-loops removed, so simple graphs suffice. This enumeration has no proved stopping rule on all negative instances.

A total computable upper bound $N(W)$ on the number of vertices needed on positive instances would turn this into a terminating synthesis algorithm. Conversely, a terminating decision algorithm combined with the recognition procedure would compute such a bound: return zero on rejected inputs and the size of the first found realization on accepted inputs. This equivalence identifies the remaining computability obligation precisely.

## 8. Fully decided restricted cases

### 8.1 Affine responses

An affine function $W(z)=\Lambda+zD$ is realizable if and only if $D$ is diagonal and nonnegative and $\Lambda$ is a connected circular planar static response in the prescribed order.

Necessity of the slope follows from (6). If there were a positive interior mass, connectedness of the reduced graph would make $B\ne0$; (8) would then give a nonzero proper term, contradicting affinity. Sufficiency follows by adding the terminal masses $D_{ii}$ to a static realization of $\Lambda$.

For completeness, the static graph can be chosen critical. The conductance-to-response map for a critical graph is a diffeomorphism onto its response cell [CIM, Theorem 4 and Remark 1]. The ambient space of symmetric zero-row-sum matrices has dimension $n(n-1)/2$, so such a graph has at most that many edges. After discarding irrelevant isolated vertices, connectedness gives at most $1+n(n-1)/2$ vertices. This is an effective bound for the affine case, not the dynamic case.

### 8.2 One pole when planarity is omitted

For

\[
W(z)=A+zD-\frac{R}{z+\lambda},\qquad \lambda>0,
\tag{24}
\]

connected scalar realizability without the planar restriction is equivalent to

\[
\begin{gathered}
D\text{ nonnegative diagonal},\qquad A=A^{\mathsf T},\qquad A_{ij}\le0\ (i\ne j),\\
R\text{ completely positive},\qquad
A\mathbf1=R\mathbf1/\lambda,\qquad
\operatorname{rank}(A-R/\lambda)=n-1.
\end{gathered}
\tag{25}
\]

Necessity follows from (2), (6), and (8). To prove sufficiency, factor $R=\sum_a b_ab_a^{\mathsf T}$ with $b_a\ge0$, omit zero vectors, and put $s_a=\mathbf1^{\mathsf T}b_a>0$. For each $a$, introduce one mass and its incident springs:

\[
m_a=(s_a/\lambda)^2,
\qquad k_{ai}=(s_a/\lambda)(b_a)_i
\quad\text{whenever }(b_a)_i>0.
\tag{26}
\]

Their sum is $\lambda m_a$, so this star contributes $\operatorname{diag}(k_a)-b_ab_a^{\mathsf T}/(z+\lambda)$. Add a direct spring $-A_{ij}$ whenever $A_{ij}<0$, and add terminal masses $D_{ii}$. The summed constant diagonal is correct by $A\mathbf1=R\mathbf1/\lambda$. The static response is a Laplacian of rank $n-1$, so the constructed graph is connected.

There is a bounded factor search: the cone of symmetric $n\times n$ matrices has dimension $h=n(n+1)/2$, and conic Carathéodory gives a completely positive factorization using at most $h$ nonzero vectors. An elementary proof repeatedly uses a linear dependence among more than $h$ outer products to adjust nonnegative coefficients until one vanishes. Therefore (25) is a finite semialgebraic test and gives algebraic synthesis.

For $n=2$, the construction (26) is also planar in the required disk: draw its terminal-to-terminal paths in parallel and its one-terminal branches beside their attachment terminals. Thus **the two-terminal one-pole case is decided**.

For $n>2$, different stars and direct springs in this construction can cross. Conditions (25) alone do not assert circular planar realizability. A separate planar reduction, proved in Appendix C, now gives a terminating test for every terminal count in the one-pole subclass.

### 8.3 The supplied control

The request's unit-mass, two-unit-spring network gives

\[
W_{\mathrm{control}}(z)=I_2-\frac{J_2}{z+2}.
\]

Its uniform eigenvalue is $z/(z+2)$, and its difference eigenvalue is $1$. At zero its response is $Q_2/2$. Replacing it by a single static spring of stiffness $1/2$ preserves that static response but gives uniform eigenvalue zero at every argument and removes the pole. The construction (26), with $b=(1,1)^{\mathsf T}$, $\lambda=2$, returns exactly the original unit mass and unit springs.

### 8.4 One pole with arbitrary terminal count and prescribed circular order

If a response with one distinct finite pole is realizable by the allowed circular planar network, Appendix C proves that it is realizable with at most

\[
E_{\max}=n^2\bigl(n(n-1)+1\bigr),\qquad
N_{\max}=1+n^2\bigl(n(n-1)+1\bigr).
\]

Consequently, finite graph enumeration followed by the exact feasibility test in Section 7 is a terminating, sound, and complete synthesis procedure for this subclass. Terminal masses are retained on the existing terminals. This is a bound on actual spring graphs, including massless interior vertices.

The proof first shows that all positive-mass vertices in each connected subgraph of the graph after deleting the terminals have identical displacement rows. Static reductions at one- and two-vertex separators, recorded without treating them as dynamic equivalences, locate all these masses in one subgraph that can be replaced by a single mass. Weighted harmonic embedding and the punctured-disk resistor theorem supply the planar part of the argument. Conic Carathéodory then bounds the number of additive subgraphs by $n^2$. The complete proof, its source hypotheses, and the bounded synthesis procedure are in Appendix C.

### 8.5 Two terminals and two distinct finite poles

Write

\[
W(z)=A+zD-\frac{R_1}{z+\lambda_1}-\frac{R_2}{z+\lambda_2},
\qquad 0<\lambda_1<\lambda_2,
\qquad S=\frac{R_1}{\lambda_1}+\frac{R_2}{\lambda_2},
\]

with nonzero $2\times2$ matrices $R_1,R_2$. Appendix D proves that an allowed connected circular planar realization exists exactly when

\[
\begin{gathered}
R_1,R_2\succeq0,\qquad
(R_1)_{12}\ge0,\qquad (R_1+R_2)_{12}\ge0,\\
A=A^{\mathsf T},\quad A_{12}\le0,\quad
D\text{ diagonal and nonnegative},\\
A\mathbf1=S\mathbf1,\qquad -A_{12}+S_{12}>0.
\end{gathered}
\]

The construction uses at most four positive-mass interior vertices, no massless interior vertices, and eight springs. Thus there are at most six vertices in total. Arithmetic and square roots construct all parameters from the algebraic partial-fraction data. The number of positive interior masses is sharp: $R_1=R_2=I_2$ requires four, by the sum of the ranks at the two poles. Appendix D proves the criterion, the planar embedding, all degenerate cases, and the full rational response identity.

### 8.6 Any pole count when all faster cross coefficients are nonpositive

For two terminals write $W=A+zD-\sum_{j=1}^{s}R_j/(z+\lambda_j)$ with $0<\lambda_1<\cdots<\lambda_s$, and put

\[
c_j=(R_j)_{12},\qquad
S=\sum_jR_j/\lambda_j,\qquad
\eta=\sum_{j=2}^{s}\max\{-c_j,0\}.
\]

The following are sufficient for an allowed connected circular planar realization:

\[
R_j\succeq0,\quad c_1\ge\eta,\quad
A=A^{\mathsf T},\quad A_{12}\le0,\quad
A\mathbf1=S\mathbf1,\quad
D\text{ diagonal and nonnegative},\quad
-A_{12}+S_{12}>0.
\]

If every $c_j\le0$ for $j\ge2$, these conditions are also necessary. The construction allocates the slow coefficient among two-pole terms and nonnegative one-pole terms, and embeds those terms simultaneously between the two terminals. It uses at most $3s-1$ positive interior masses and no massless interior vertices, hence at most $3s+1$ vertices in total. Appendix G proves all statements, including why the budget inequality is not necessary when faster cross coefficients have mixed signs.

### 8.7 A sharp construction when every faster coefficient annihilates uniform translation

Within Section 8.6, suppose $s\ge2$ and $R_j=r_jL_2$ for $j\ge2$, where $r_j>0$ and

\[
L_2=\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.
\]

Appendix H constructs a path of $s$ masses with terminal springs forming a planar fan, plus one optional mass leaf. It uses exactly $s+\operatorname{rank}R_1-1$ positive interior masses, which is the lower bound from the sum of the active residue ranks. Its criterion is $(R_1)_{12}\ge\sum_{j\ge2}r_j$, together with the spectral, polynomial-part, and translation conditions above; static connectedness then follows automatically. This theorem permits any finite number of poles but retains the stated restriction on all faster coefficients.

## 9. Further reductions for arbitrary pole count

### 9.1 Distance to the terminal-coupled rows

Let the distinct observable poles be $-\lambda_1,\ldots,-\lambda_s$, and set $q(x)=\prod_a(x-\lambda_a)$. Equation (7) gives $q(K)B=0$.

In the graph with edges $ij$ where $K_{ij}<0$, let $S$ be the vertices indexing nonzero rows of $B$. Every connected block of $K$ meets $S$, because the reduced Laplacian is connected to the terminals. Every vertex is at distance at most $s-1$ from $S$: a larger distance would give a vertex at distance exactly $s$ along a shortest path. For such a vertex, the corresponding rows of $K^jB$ would vanish for $j<s$. At least one entry of $K^sB$ would be nonzero: shortest walks have $s$ off-diagonal factors, all of sign $(-1)^s$, and terminate at a positive entry of $B$. Thus the leading term in $q(K)B$ could not cancel.

This bounds a distance, not a vertex count. Moreover, the graph of $K$ can be nonplanar after (5).

### 9.2 Number of subgraphs separated by deleting all terminals

Delete all terminals of an existing realization. Each resulting connected interior subgraph, together with its incident terminal springs, contributes additively to the terminal response. Terminal-to-terminal springs and terminal masses give additional additive terms.

Every pole of a contributing term is a pole of the total response: its coefficients $R_\lambda$ in (7) are positive semidefinite and cannot cancel in a sum. Thus the terms lie in a vector space of dimension at most

\[
d=(s+2)\frac{n(n+1)}2,
\]

using their two polynomial coefficients and their $s$ residue matrices as coordinates. Scaling all springs and masses of any one term by a positive scalar scales its response by that scalar. Conic Carathéodory therefore lets us retain and rescale at most $d$ of the original terms. Deleting the others preserves the embedding; equality of the static response preserves connectivity among the terminals, and each retained interior subgraph is attached to a terminal.

This bounds the number of such subgraphs. It does not bound the size of one connected interior subgraph.

### 9.3 Compression through a fixed separator

Let $q(z)=\prod_{a=1}^s(z+\lambda_a)$ and let $U_v(z)$ be the displacement row at vertex $v$ under the original terminal drives. Every row has denominator dividing $q$, and $qU_v$ has degree at most $s$. For positive-mass vertices this follows from the spectral expansion and the absence of unobservable projections of the input. Zero-mass vertices are fixed linear combinations of the terminal and positive-mass rows.

Fix a separator $S$ of $k$ vertices and consider the connected subgraphs $C$ of the graph after deleting $S$ that meet no original terminal. Leave masses at $S$ outside these subgraphs. The force exerted by $C$ at $S$, under the original terminal drives, is

\[
F_C(z)=Y_C(z)U_S(z)=\frac{R_C(z)}{q(z)},\qquad \deg R_C\le s.
\]

The degree bound follows directly because the force is a sum of spring terms $k_{vw}(U_v-U_w)$. It holds even when the standalone response $Y_C$ has additional poles. These force matrices belong to a vector space of dimension at most $kn(s+1)$. Scaling all the springs and interior masses of $C$ preserves its driven displacement and scales its force. Conic Carathéodory therefore retains and positively rescales at most $kn(s+1)$ such subgraphs with the same summed force at $S$.

The original displacement rows still satisfy every retained vertex equation, and the summed equations at $S$ are unchanged. Thus the response is unchanged. Deletion preserves planarity. A separated subgraph with no terminal can only be massless: otherwise the strictly positive original displacement under uniform positive boundary drive would solve its homogeneous massive equations, contradicting the energy identity. Delete such massless subgraphs; equality of $W(0)$ and its rank $n-1$ ensures that the remaining terminals are connected.

This bounds branching at a fixed separator. It does not bound the size of a retained subgraph or a sequence of different separators.

### 9.4 A full-rank interface bounds the local rational degree

Suppose a terminal-free region attaches through $k\le n$ vertices, and $U_S$ has row rank $k$ over $\mathbb R(z)$. Write $U_S=P/q$ and $F_C=R/q$, with both numerator degrees at most $s$. Select $k$ input columns forming an invertible square matrix $P_0$, and let $R_0$ be the matching force columns. Then

\[
Y_C(z)=R_0(z)P_0(z)^{-1}
=\frac{R_0(z)\operatorname{adj}P_0(z)}{\det P_0(z)}.
\]

The denominator degree is at most $ks$. Hence the standalone response has at most $ks$ distinct poles and McMillan degree at most $k^2s$. This is a rational-order bound; it does not by itself bound the number of physical masses.

### 9.5 Exact replacement of every one-vertex pendant region

For a terminal-free region attached only at $v$, exclude $m_v$ from the region. Its scalar response $y(z)$ satisfies $F_C=yU_v$. Under uniform terminal drive, $h_v=U_v\mathbf1>0$ and $f_C=F_C\mathbf1$ have denominator $q$ and numerator degree at most $s$. Thus $y=f_C/h_v$ has at most $s$ poles.

Its zero attachment mass gives a bounded response at infinity, and absence of ground springs gives $y(0)=0$. The scalar spectral form is therefore

\[
y(z)=\sum_{j=1}^{r}\frac{r_j}{\mu_j}\frac{z}{z+\mu_j},
\qquad r_j>0,\quad \mu_j>0,\quad r\le s.
\]

Replace the region by $r$ independent mass leaves at $v$, with spring stiffness $r_j/\mu_j$ and mass $r_j/\mu_j^2$. Each leaf contributes exactly its displayed summand. The replacement fits in the original region and preserves its full response. A massless pendant region contributes zero and can be deleted.

### 9.6 A fixed response with arbitrarily many distinct massive-vertex transfer rows

**Proposition.** One fixed rational two-terminal response with two poles has realizations with arbitrarily many positive-mass vertices, all having distinct full displacement transfer rows, whose spring graphs are planar and 3-connected. The same response also has a four-vertex realization. Thus the example obstructs counting vertices in an existing realization from observable degree and distinct profiles; it does not obstruct a bound on the size of an equivalent realization.

For any integer $N\ge3$, take terminals $a,b$ and interior vertices $v_1,\ldots,v_N$. Give each interior vertex mass $1/N$, and give the terminals zero mass. Put

\[
\phi_i=i-\frac{N+1}{2},\qquad
\varepsilon_N=\frac1{\sqrt{N^2-1}}.
\]

Join consecutive interior vertices by springs

\[
k_{v_i v_{i+1}}=\frac{i(N-i)}{2N}
\quad(1\le i<N),
\]

and join every interior vertex to both terminals by springs

\[
k_{av_i}=\frac1N\left(\frac12+\varepsilon_N\phi_i\right),
\qquad
k_{bv_i}=\frac1N\left(\frac12-\varepsilon_N\phi_i\right).
\tag{9.6.1}
\]

These are positive real algebraic numbers: $|\phi_i|\le(N-1)/2<\sqrt{N^2-1}/2$.

#### Planarity and connectivity

Place $a=(-1,0)$, $b=(1,0)$, and all $v_i$ in increasing order on the open vertical diameter of the unit disk. Draw straight springs. The springs incident to $a$ lie in the left half-disk; those incident to $b$ lie in the right half-disk. Within either half, they meet only at their terminal. The path springs lie on the vertical diameter. Thus there are no crossings and only the terminals meet the disk boundary.

Deleting any two vertices leaves a connected graph. If both terminals are deleted, the interior path remains. If exactly one terminal is deleted, the other is adjacent to every remaining interior vertex. If neither terminal is deleted, at least one interior vertex remains because $N\ge3$; it joins the two terminals, and every other remaining interior vertex is adjacent to both. The cases of zero or one deletion are immediate from the same descriptions. Hence the graph is 3-connected.

#### Exact response calculation

Let $L_N$ be the path Laplacian with weights $w_i=i(N-i)/2$, and put $w_0=w_N=0$. Its constant vector is a zero eigenvector. Since consecutive $\phi_i$ differ by one,

\[
(L_N\phi)_i=w_{i-1}-w_i
=i-\frac{N+1}{2}=\phi_i.
\tag{9.6.2}
\]

After normalizing the interior masses, the Dirichlet matrix and terminal coupling are

\[
K=I+L_N,\qquad
B=\frac1{\sqrt N}
\left[
\frac12\mathbf1+\varepsilon_N\phi\quad
\frac12\mathbf1-\varepsilon_N\phi
\right].
\]

The terminal diagonal block is $A=\tfrac12 I_2$. The elementary finite sums are

\[
\sum_{i=1}^N\phi_i=0,\qquad
\sum_{i=1}^N\phi_i^2=\frac{N(N^2-1)}{12}.
\tag{9.6.3}
\]

Equations (9.6.2)–(9.6.3) show that the columns of $B$ lie in the orthogonal eigenspaces of $K$ with eigenvalues $1,2$. Their resolvent Gram matrix is

\[
B^{\mathsf T}(K+zI)^{-1}B
=\frac{1}{4(z+1)}
\begin{pmatrix}1&1\\1&1\end{pmatrix}
+\frac{1}{12(z+2)}
\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.
\]

Therefore every $N\ge3$ gives the identical rational response

\[
\boxed{
W(z)=\frac12 I_2
-\frac{1}{4(z+1)}
\begin{pmatrix}1&1\\1&1\end{pmatrix}
-\frac{1}{12(z+2)}
\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.}
\tag{9.6.4}
\]

Both spectral coefficients have rank one, so the observable state dimension is two.

#### Every massive vertex has a different transfer row

For terminal displacements $(u_a,u_b)$, the transfer row at $v_i$ is

\[
U_i(z)=\frac{1}{2(z+1)}(1,1)
+\frac{\varepsilon_N\phi_i}{z+2}(1,-1).
\tag{9.6.5}
\]

The $\phi_i$ are pairwise distinct, so all these rational rows are pairwise distinct. Their static rows $U_i(9.6.0)$ are also distinct. In particular no spring joins vertices with identical full transfer rows. Every mass vertex is directly adjacent to both terminals, and the entire spring graph has diameter two.

The formulas also work for $N=2$, giving an allowed planar realization of (9.6.4) with just two terminals and two interior masses. Consequently this family supplies **no lower bound growing with $N$ on the smallest equivalent realization**. It proves only that low observable order, planarity, 3-connectedness, bounded distance, and absence of equal massive-vertex profiles do not bound the size of the original graph. A successful synthesis bound must use a replacement that can change the existing transfer profiles or replace an entire region.

### 9.7 Equal transfer rows in the furthest possible mass layer

#### Lemma

Consider one connected subgraph left after deleting the terminals of an allowed network. Give its attachment terminals independent displacements and assign them no mass. Assume that the subgraph has positive interior mass and that its response has exactly $s\ge1$ distinct visible poles
$-\lambda_1,\ldots,-\lambda_s$, ordered by
$0<\lambda_1<\cdots<\lambda_s$.

Eliminate its zero-mass interior vertices. Write its response and its positive-mass displacement matrix as

\[
W_C(z)=A-B^{\mathsf T}(K+zI)^{-1}B,\qquad
U(z)=M^{-1/2}(K+zI)^{-1}B,
\tag{9.7.1}
\]

where $M$ is positive diagonal, $K$ is symmetric positive definite with nonpositive off-diagonal entries, and $B\ge0$. The graph of the strictly negative off-diagonal entries of $K$ is connected. Let

\[
S=\{i:B_{i,:}\ne0\},\qquad
q(z)=\prod_{a=1}^s(z+\lambda_a).
\]

Every positive-mass vertex is at graph distance at most $s-1$ from $S$. Moreover, there is one strictly positive probability row $p^{\mathsf T}$, independent of the vertex, such that every vertex at distance $s-1$ has the full displacement transfer row

\[
\boxed{U_i(z)=\frac{q(0)}{q(z)}p^{\mathsf T}.}
\tag{9.7.2}
\]

The reduced graph used for this distance need not be planar.

#### Proof

Let $P_a$ be the spectral projection of $K$ for $\lambda_a$. Every other spectral projection annihilates $B$: its response coefficient is the positive semidefinite matrix $(P_\lambda B)^{\mathsf T}(P_\lambda B)$, so an absent pole forces $P_\lambda B=0$. Thus

\[
\prod_{a=1}^s(K-\lambda_aI)B=0.
\tag{9.7.3}
\]

If there were a vertex farther than $s-1$ from $S$, some vertex along a shortest path from $S$ would have distance exactly $s$. Its rows in $K^jB$ vanish for $j<s$. Its row in $K^sB$ is nonzero: shortest paths contribute products of $s$ strictly negative off-diagonal entries followed by a positive entry of $B$, all of the same sign. This contradicts the monic identity (9.7.3).

The lowest eigenvalue of the irreducible symmetric matrix $K$ has a strictly positive normalized eigenvector $u$, and is simple. One can see this directly by minimizing the Rayleigh quotient: replacing coordinates by their absolute values cannot increase the quadratic form, so a nonnegative minimizing eigenvector exists. A zero coordinate in it would propagate zero along every negative off-diagonal edge by its eigenvector equation. Simplicity follows because two independent minimizing eigenvectors would have a nonzero linear combination with a zero coordinate, whose absolute value would again be a nonnegative minimizing eigenvector. Since $B\ge0$ is nonzero, this eigenvalue is visible; it is $\lambda_1$. Set

\[
b^{\mathsf T}=u^{\mathsf T}B,\qquad
p^{\mathsf T}=\frac{b^{\mathsf T}}{b^{\mathsf T}\mathbf1}.
\tag{9.7.4}
\]

Every attachment terminal has a nonzero column of $B$, because it can reach a positive-mass vertex through the connected interior subgraph. Hence every entry of $b$, and therefore of $p$, is positive.

Now fix a vertex $i$ at distance $s-1$. Its rows in $K^jB$ vanish for $0\le j\le s-2$. Consequently the first $s-1$ terms in the expansion at infinity of

\[
R_i(z):=((K+zI)^{-1}B)_{i,:}
=\sum_{a=1}^s\frac{(P_aB)_{i,:}}{z+\lambda_a}
\]

vanish. Since the common denominator has degree $s$, its numerator is a constant row:

\[
R_i(z)=\frac{c_i^{\mathsf T}}{q(z)}.
\tag{9.7.5}
\]

For $s=1$, the list of vanishing coefficients is empty and the same conclusion follows directly.

The residue at $-\lambda_1$ is
$(P_1B)_{i,:}=u_i b^{\mathsf T}$. Comparing this with (9.7.5) gives

\[
c_i^{\mathsf T}=q'(-\lambda_1)u_i b^{\mathsf T},
\qquad
q'(-\lambda_1)=\prod_{a>1}(\lambda_a-\lambda_1)>0.
\tag{9.7.6}
\]

At $z=0$, uniform attachment displacement produces uniform displacement throughout the ungrounded spring network. Thus
$U_i(0)\mathbf1=1$. Equations (9.7.1), (9.7.5), and (9.7.6) then force
$c_i^{\mathsf T}/\sqrt{m_i}=q(0)p^{\mathsf T}$, which is (9.7.2).

#### Consequence and remaining gap

For $s=1$, all positive-mass vertices are in this layer, recovering the equality used in the one-pole theorem. For $s=2$, every positive-mass vertex with a zero row of $B$ has the same full transfer row.

With at least three attachment terminals, the static separator reductions and harmonic embedding proved in Appendix C locate all vertices satisfying (9.7.2) in one recorded vertex region or one recorded edge region: their static harmonic-measure rows are all $p^{\mathsf T}$, hence their harmonic drawing positions coincide.

This does not complete an induction on $s$. That same recorded region can also have positive masses in shallower layers with different transfer rows. The one-pole dynamic replacement requires equality of **all** positive-mass transfer rows in the region, so it cannot be applied from (9.7.2) alone. The lemma bounds neither the number of shallower vertices nor the size of an equivalent realization.

## 10. Comparison with the cited literature and the role of the hypotheses

The Curtis–Ingerman–Morrow result supplies the static test used in Section 3. Its static reductions do not preserve the allowed dynamic elements. Eliminating a vertex of mass $m>0$ with incident spring constants $a_i$ gives off-diagonal terms

\[
-\frac{a_i a_j}{\sum_\ell a_\ell+zm},
\]

rather than constant spring coefficients. Applying the static theorem separately at different arguments therefore does not prove a common realization.

Guevara Vasquez–Milton–Onofrei work with displacement vectors in dimension $d=2$ or $3$; the planar case has two displacement coordinates per vertex. Their Theorem 4 is genuinely noncrossing: Section 2.3 replaces crossings by vector spring mechanisms. Those replacements use directional stiffness and are unavailable for one scalar displacement per vertex. Thus scalar displacement, rather than a permission for actual crossings, is the decisive mismatch. [GVMO, Sections 1.1, 2.3 and Theorem 4.]

The precise uses of the requested restrictions in the proofs above are:

| Restriction | Mathematical consequence used here |
|---|---|
| One scalar displacement per vertex | An edge has energy $k(u_v-u_w)^2$, so Laplacian off-diagonal entries are nonpositive and the extension matrix is nonnegative. |
| Positive springs and nonnegative point masses | Energy terms cannot cancel; the mass matrix is diagonal; (3), (8), (10), and (11) follow. |
| No ground spring connections | $L\mathbf1=0$, giving the static translation mode, the total-mass identity, and the row relation in (25). |
| Connectedness | Interior Dirichlet matrices are positive definite, and the static terminal response has rank $n-1$. |
| Prescribed cyclic order | It determines which index sequences are circular pairs in (13). |
| No crossings | It is required by the static circular-minor characterization and is retained in (12); arbitrary parallel superposition need not preserve it. |
| One common network for all arguments | It forces the fixed matrices in (6), and consequently the derivative, exponential-kernel, and joint Gram constraints. |
| No transformers, levers, or active elements | No change of state coordinates or crossing replacement can be treated as an allowed circuit unless it preserves the scalar spring and diagonal-mass forms. |

## 11. What remains to be proved

The one-pole circular planar subclass is decided by Appendix C, the two-terminal, two-pole subclass by Appendix D, and the additional arbitrary-pole two-terminal subclasses by Appendices G–H. Appendix J also decides rank-one total residue at arbitrary pole count. Appendices K and L give planar exclusion certificates, Appendix M bounds witnesses subject to additional graph hypotheses, and Appendix N decides a class specified entirely by the input, with arbitrarily many visible poles. Appendix O decides two-terminal inputs with a nonzero constant cross numerator and attains the spectral lower bound on mass count. Appendix P decides the two-terminal budget of up to three positive interior masses. Appendix Q proves finite-sample stability and separates inputs outside the closure at fixed positive-mass budget. Its approximation bound depends on the tolerance. Appendix R shows how to reduce the positive-mass count without introducing crossings when the reduced couplings admit a low-rank diagonal completion. Section R.1 gives a fixed input for which preserving the old site displacements under arbitrary subgraph reweighting requires linearly many sites. Appendix S decides inputs with triangle-free proper support and the stated pair spectra, including all two-pole inputs with that support. Appendix T forces a common component and a common slow mode for crossing pairs, even with dense proper support. Appendix U decides two-terminal inputs with reduced cross numerator of degree at most one and proves a path decomposition for further zero patterns. Section U.1 characterizes three-pole synthesis with no faster hidden modes. Appendix V gives an exact decision when the witness is required to be a tree, including arbitrary massless wiring and unobserved leaves. Appendix W decides a further input-defined class by identifying massive sites with identical displacement rows and recovering each selected terminal as a spring leaf. Appendix X decides fixed mass budgets with at most four marked contacts per massless component. Appendix Y proves that the shared-wiring restriction in Appendix W may be dropped and decides an additional rank-two class. Appendix Z gives a sign-change obstruction for all coupling ranks and an exact rank-two leading-coefficient characterization. Section Z.2 uses the support spaces of individual residues to decide when every prospective massive component reduces to a rank-one coupling or a two-terminal, two-rate problem. Appendix AA settles the three-active-terminal, two-rate case with rank-one faster residue. Appendix AB gives a sharp five-mark static test with a prescribed outer triple and proportional interior couplings. Appendix AC bounds positive sites in three-connected witnesses with a contact budget and gives a separate exact static bound for a bounded connecting forest. Appendix AD decides all three-terminal two-rate inputs and extends the component test to arbitrary fast residue ranks on three attachments. Appendix AE, completed by AE.3, decides two-rate inputs with any triangle-free leading support at any terminal count. Appendix AF recovers a finite list of exposed separator responses at arbitrary pole count and decides the class (AF.1). Appendix AG gives a further rejection test at the slow pole even for dense higher-rank data. Appendix AH decides three-pole pairs with rank-one middle and fast residues even with unbounded hidden rates. Section AH.1 exhibits realizable three-pole inputs for which every scalar realization needs a faster hidden rate, unbounded even at fixed visible pole locations. Appendix AI characterizes the cross function when both diagonal responses may be chosen and gives a finite path test with fixed diagonal budgets. AJ bounds the poles after clamping a forced separator using the measured cross profile. AK decides arbitrary-pole pairs with a common compensated drive and excludes full-rank inputs even when their entire joint time kernel has a nonnegative factor. AL decides arbitrary-rank common profiles with the stated static compatibility. AM bounds disk witnesses from finite admissible site types, harmonic lines and terminal access. AN gives a hierarchy of rejection tests, proves exactness for unrestricted wiring with finite admissible site sets, and constructs unrestricted approximations from a limiting equilibrium. AO bounds the number of sites seeing an odd cycle in the complement of the constant spring graph. AO.1–AO.2 expose forced physical sites and decide several classes from the clamped dynamics. AO.3 reduces every remaining input to consecutive triples of unit boundary springs, with the unresolved dynamics behind their identified sites. AP–AQ give mass-count and observed-pole obstructions from partial measurements. AR bounds the local dimensions behind two gates and decides the full-coupling-rank problem for witnesses with direct terminal access. AS determines when cross measurements admit a completion under a fixed physical spectral ceiling. AT decides a full-rank input class with arbitrary shared terminal wiring. AU bounds the harmonic core and its two-gate records and decides the diagonal-leading, triangle-free second-moment class at $r-b\le1$. AV characterizes the first two moments at diagonal leading moment, and gives minimum-mass synthesis for a fully prescribed input on that class at $r=b$. AW decides the first-arrival projection at arbitrary depths and gives full-input synthesis at the stated dimension bounds or scalar residual stiffness. AX bounds massless regions when a slit through successive contact faces exposes all but at most one mark. AY and BA characterize the arbitrary-wiring sample closure and locate exact feasibility along a stiffness line up to its threshold endpoint. AZ semidecides nonmembership in a disk sample closure under a physical inverse-rate and mass budget. BB extracts a finite family of site transfer rows satisfying simultaneous planar sign constraints, even for disk sample limits. BC realizes every three-terminal proper spectrum with entrywise nonnegative residues at minimum mass count and gives a computable sufficient condition on its prescribed constant term. BD identifies the residual compactness issue at bounded positive-mass count as a static problem with interior marks. BE gives a spherical obstruction in that static closure and a sharp five-mark test when two coupling ratios coincide. BF gives an exact bound for a prescribed interior treedepth and an approximation bound when only the interior spring sum is controlled. BG bounds cofacial massive sites under a contact bound, and BH decides bounded cycle rank with an outerplanar terminal core without a contact bound. BI separates sample targets outside a bounded marked-trace and contact class. BJ decides three-terminal inputs with collinear slower residues and excludes nonconsecutive leading edges in its five-or-more-terminal triangle-free class. BJ.2 also permits an exceptional rate inside the spectrum, and BJ.3 gives a full test at seven or more terminals for triangle-free leading coupling and a common positive slower direction. BK decides the bounded-massless-path witness class for every two-rate input. BL gives a modulus obstruction on full residue data, BM inverts a disk construction with a compulsory hidden rate, and BN decides the projected cross-kernel test at two independent rate differences. BO gives a full diagonal-budget test for parallel pieces with unique terminal paths. BP decides the class with a positive separating mass in each transmitting piece at three visible rates. BP.1 decides unrestricted multi-terminal inputs with a forced common separator and the stated individual terminal spectra. BQ proves strict positivity of individual heat coordinates in a common finite representation at any finite-spectrum sample limit. BQ.1 computes a sharp three-rate factorization obstruction for the prescribed pole sets at both terminals. BR characterizes three-rate star and five-mass tree synthesis. BR.2 bounds two-terminal forest witnesses with localized contacts after arbitrary massless elimination. BS bounds full disk synthesis at any terminal count when the number of distinct physical rates and the stated massless wiring parameter are bounded. BT decides disk synthesis when every positive interior mass belongs to a minimum separator for some consecutive terminal split. The general decision still includes two- and three-terminal inputs with at least three poles, and four or more terminals with two or more poles, outside the proved classes. The remaining request is to establish either:

- a computable bound on the number of vertices needed whenever the input is realizable, or another terminating complete existence test with algebraic synthesis; or
- a reduction from an undecidable problem proving that no algorithm with the requested specification exists.

The examples exclude several proposed sufficiency claims, but are not undecidability reductions. Graph enumeration recognizes positive instances but has no general rejection certificate. Minimal state-space realization, complete-positive factor compression, and a distance bound do not by themselves preserve the required local force equations and planar wiring.

Accordingly, the unrestricted decision/synthesis question in Q18 is not resolved by this document.

## References

- **[CIM]** E. B. Curtis, D. Ingerman, J. A. Morrow, *Circular planar graphs and resistor networks*, Linear Algebra and its Applications 283 (1998), 115–150. [DOI](https://doi.org/10.1016/S0024-3795(98)10087-3); [full paper](https://math.hse.ru/data/2020/02/04/1571788208/curtis%20Circular%20planar%20graphs%20and%20resistor%20networks.pdf). The DOI year segment is `(98)`.
- **[GVMO]** F. Guevara Vasquez, G. W. Milton, D. Onofrei, *Complete characterization and synthesis of the response function of elastodynamic networks*. [arXiv:0911.1501](https://arxiv.org/abs/0911.1501); [author-hosted full paper](https://www.math.uh.edu/~onofrei/elastic-networks.pdf).
- **[BPR]** S. Basu, R. Pollack, M.-F. Roy, *Algorithms in Real Algebraic Geometry*, second edition. [Publisher](https://doi.org/10.1007/3-540-33099-2); [author-hosted full text](https://perso.univ-rennes1.fr/marie-francoise.roy/bpr-ed2-posted3.pdf).

## Appendix A. Strictly positive two-terminal kernels are still insufficient

This appendix rules out the proposed repair of Section 5 that merely requires strict positivity of each scalar kernel entry.

Set $\varepsilon=10^{-6}$ and

\[
W_\varepsilon(z)=(3+\varepsilon)I_2
-\frac{(1+\varepsilon)J_2}{z+2}
-\frac{4Q_2}{z+3}-\frac{4J_2}{z+4}.
\tag{27}
\]

Its static response is $(1/6+\varepsilon/2)Q_2$. Its uniform and difference eigenvalues are $w_+(z)+\varepsilon z/(z+2)>0$ and $w_-(z)+\varepsilon>0$. Its off-diagonal response is negative. Its proper kernel has off-diagonal entry

\[
e^{-2t}\left[(1-2e^{-t})^2+\varepsilon\right]>0.
\]

All diagonal entries are also strictly positive. The residues of $(3+\varepsilon)I_2-W_\varepsilon$ are positive semidefinite. All alternating derivative matrices have the completely positive two-by-two form described after (21). Each fixed-argument planar test still passes.

Nevertheless (27) violates the joint Gram restriction (11). Choose

\[
(x_1,\ldots,x_6)=
\left(1,-\frac12,\frac34,-\frac23,\frac23,-\frac34\right),
\qquad t_a=-\log|x_a|.
\]

Choose terminal 1 for positive $x_a$, terminal 2 for negative $x_a$. Substitution into (11), followed by positive diagonal congruence with entries $x_a^{-2}$, gives the rational matrix

\[
N_{ab}=(1+2x_ax_b)^2+\varepsilon.
\tag{28}
\]

Thus a scalar realization would force $N$ to be completely positive. Let $V$ have rows $(1,x_a,x_a^2)$. Then

\[
N=V\operatorname{diag}(1+\varepsilon,4,4)V^{\mathsf T},
\tag{29}
\]

and $V$ has rank three.

Suppose $N=UU^{\mathsf T}$ with $U\ge0$. Every column of $U$ belongs to the column space of $V$: if $V^{\mathsf T}v=0$, then $0=v^{\mathsf T}Nv=\|U^{\mathsf T}v\|^2$. Write those columns as the values of polynomials $h_j(x)=a_j+b_jx+c_jx^2$ at the six $x_a$. All six values of each polynomial are nonnegative. Multiplying (29) and the Gram factorization by a left inverse of $V$ and its transpose yields

\[
\sum_j(a_j^2+b_j^2+c_j^2)=9+\varepsilon.
\tag{30}
\]

For any such polynomial $h$, define

\[
p(h)=h(x_1)h(x_2)+h(x_3)h(x_4)+h(x_5)h(x_6)\ge0.
\]

From each pair, choose an endpoint where $h\le\sqrt{p(h)}$. The resulting three interpolation nodes are distinct, their absolute values are at most one, and their pairwise distances are at least $1/12$. Each degree-two Lagrange basis polynomial therefore has denominator of absolute value at least $1/144$, and numerator coefficient absolute values at most $1,2,1$. Its coefficient vector has squared norm at most $144^2(1+4+1)=124416$. The triangle inequality for the three interpolation terms gives

\[
a^2+b^2+c^2\le9\cdot124416\,p(h)=1119744\,p(h).
\tag{31}
\]

But $x_1x_2=x_3x_4=x_5x_6=-1/2$, so (28) implies $\sum_jp(h_j)=3\varepsilon$. Equations (30)–(31) would force

\[
9+\varepsilon\le1119744\cdot3\varepsilon=3.359232,
\]

a contradiction. Hence $N$ is not completely positive, and (27) has no scalar realization even when crossings are allowed.

This finite certificate supplies a further obstruction. It does not prove that all joint Gram tests, or any finite list of them, are sufficient for network synthesis.

## Appendix B. Complete exact verification program

Run the following with Python 3 and SymPy. It checks the algebraic identities used above, including the two pointwise constructions and the interpolation constants. The universal arguments, such as copositivity in (17), are proved in the text rather than inferred from sampled numerical values.

```python
#!/usr/bin/env python3
"""Exact algebraic checks for Q18-partial-analysis.md.

Requires Python 3 and SymPy. This checks the displayed finite identities;
the general impossibility proofs are given in the accompanying Markdown.
It is not a general network-realizability decision program.
"""

import itertools
import sympy as s


def equal_matrix(left, right):
    assert left.shape == right.shape
    assert all(s.cancel(a - b) == 0 for a, b in zip(left, right))


def laplacian(vertex_count, edges):
    result = s.zeros(vertex_count)
    for u, v, stiffness in edges:
        stiffness = s.sympify(stiffness)
        assert u != v and stiffness.is_positive
        result[u, u] += stiffness
        result[v, v] += stiffness
        result[u, v] -= stiffness
        result[v, u] -= stiffness
    return result


def response(spring_matrix, masses, terminal_count, variable):
    pencil = spring_matrix + variable * s.diag(*masses)
    terminal = list(range(terminal_count))
    interior = list(range(terminal_count, pencil.rows))
    result = pencil.extract(terminal, terminal)
    if interior:
        result -= (
            pencil.extract(terminal, interior)
            * pencil.extract(interior, interior).inv()
            * pencil.extract(interior, terminal)
        )
    return result.applyfunc(s.cancel)


def verify():
    z = s.symbols("z", positive=True)
    t = s.symbols("t", real=True)
    x = s.symbols("x")
    one2 = s.ones(2, 1)
    difference = s.Matrix([1, -1])
    J2 = s.ones(2)
    K2 = s.Matrix([[1, -1], [-1, 1]])

    # The control from the request.
    L = laplacian(3, [(0, 2, 1), (1, 2, 1)])
    control = response(L, [0, 0, 1], 2, z)
    equal_matrix(control, s.eye(2) - J2 / (z + 2))
    equal_matrix(control.subs(z, 0), K2 / 2)
    equal_matrix(control * one2, z * one2 / (z + 2))
    equal_matrix(control * difference, difference)

    # Four positive interior masses, but McMillan degree three.
    C4 = s.Matrix([[1, 1, 0, 0], [0, 1, 1, 0],
                   [0, 0, 1, 1], [1, 0, 0, 1]])
    R4 = C4.T * C4 / 2
    edges4 = [(j, 4 + i, 1) for i in range(4)
              for j in range(4) if C4[i, j] == 1]
    W4 = response(laplacian(8, edges4), [0] * 4 + [2] * 4, 4, z)
    equal_matrix(W4, 2 * s.eye(4) - R4 / (z + 1))
    assert R4.rank() == 3
    assert R4.eigenvals() == {s.Integer(2): 1, s.Integer(1): 2,
                            s.Integer(0): 1}
    equal_matrix(W4.subs(z, 0) * s.ones(4, 1), s.zeros(4, 1))

    # Five-terminal complete-positivity obstruction.
    C5 = s.zeros(5)
    for i in range(5):
        C5[i, (i + 1) % 5] = 1
        C5[(i + 1) % 5, i] = 1
    J5 = s.ones(5)
    R5 = s.eye(5) + s.Rational(3, 5) * C5 + J5 / 10
    a = s.Rational(27, 10)
    W5 = a * s.eye(5) - R5 / (z + 1)
    W50 = a * s.eye(5) - R5
    H5 = J5 - 2 * C5
    equal_matrix(R5 * s.ones(5, 1), a * s.ones(5, 1))
    assert all(entry > 0 for entry in R5)
    assert (H5 * R5).trace() == -s.Rational(1, 2)
    expected_characteristic = (
        (x - a)
        * (x**2 - s.Rational(7, 5) * x + s.Rational(1, 25))**2
    )
    assert s.expand(R5.charpoly(x).as_expr() - expected_characteristic) == 0
    assert 7**2 > (3 * s.sqrt(5))**2
    wheel_edges = [(i, (i + 1) % 5, s.Rational(3, 5)) for i in range(5)]
    wheel_edges += [(i, 5, s.Rational(1, 2)) for i in range(5)]
    wheel = laplacian(6, wheel_edges)
    equal_matrix(response(wheel, [0] * 6, 5, z), W50)
    equal_matrix(W5, W50 / (z + 1) + a * z * s.eye(5) / (z + 1))
    scaled_wheel = wheel / (z + 1)
    point_masses = [a / (z + 1)] * 5 + [0]
    equal_matrix(response(scaled_wheel, point_masses, 5, z), W5)
    equal_matrix(W5.diff(z).subs(z, 0), R5)

    # Two-terminal isolated-zero obstruction.
    W2 = 3 * s.eye(2) - J2 / (z + 2) - 4 * K2 / (z + 3) - 4 * J2 / (z + 4)
    wp = z * (3 * z + 8) / ((z + 2) * (z + 4))
    wm = (3 * z + 1) / (z + 3)
    equal_matrix(W2.subs(z, 0), K2 / 6)
    equal_matrix(W2 * one2, wp * one2)
    equal_matrix(W2 * difference, wm * difference)
    stiffness2 = (z**2 + 3 * z + 4) / ((z + 2) * (z + 3) * (z + 4))
    mass2 = (3 * z + 8) / ((z + 2) * (z + 4))
    equal_matrix(W2, stiffness2 * K2 + z * mass2 * s.eye(2))
    equal_matrix(W2.diff(z).subs(z, 0), J2 / 18 + s.Rational(8, 9) * s.eye(2))
    assert (one2.T * W2.diff(z).subs(z, 0) * one2)[0] == 2
    g12 = s.exp(-2*t) - 4*s.exp(-3*t) + 4*s.exp(-4*t)
    assert s.expand(g12 - (s.exp(-t) - 2*s.exp(-2*t))**2) == 0
    assert s.simplify(g12.subs(t, s.log(2))) == 0
    assert g12.subs(t, 0) == 1

    # Strictly positive two-terminal extension and finite Gram obstruction.
    eps = s.Rational(1, 10**6)
    Weps = ((3 + eps) * s.eye(2) - (1 + eps) * J2 / (z + 2)
            - 4 * K2 / (z + 3) - 4 * J2 / (z + 4))
    equal_matrix(Weps.subs(z, 0), (s.Rational(1, 6) + eps / 2) * K2)
    equal_matrix(Weps * one2, (wp + eps * z / (z + 2)) * one2)
    equal_matrix(Weps * difference, (wm + eps) * difference)
    nodes = [s.Integer(1), -s.Rational(1, 2), s.Rational(3, 4),
             -s.Rational(2, 3), s.Rational(2, 3), -s.Rational(3, 4)]
    V = s.Matrix([[1, u, u*u] for u in nodes])
    Gram = s.Matrix([[(1 + 2*u*v)**2 + eps for v in nodes] for u in nodes])
    equal_matrix(Gram, V * s.diag(1 + eps, 4, 4) * V.T)
    assert V.rank() == Gram.rank() == 3
    assert min(abs(u-v) for u, v in itertools.combinations(nodes, 2)) == s.Rational(1, 12)
    assert max(abs(u) for u in nodes) == 1
    assert sum(Gram[i, i+1] for i in (0, 2, 4)) == 3 * eps
    assert 144**2 * 6 == 124416
    assert 9 * 124416 == 1119744
    assert 9 + eps > 3 * 1119744 * eps
    # Directly verify every three-node interpolation norm estimate used.
    for selected in itertools.product((0, 1), (2, 3), (4, 5)):
        for index in selected:
            polynomial = s.Integer(1)
            for other in selected:
                if other != index:
                    polynomial *= (x - nodes[other]) / (nodes[index] - nodes[other])
            coefficients = s.Poly(s.expand(polynomial), x).all_coeffs()
            assert sum(c*c for c in coefficients) <= 124416

    print("All exact checks passed: control, four-mass bound, five-terminal")
    print("copositive certificate, pointwise planar constructions, and both")
    print("two-terminal impulse/Gram obstructions.")


if __name__ == "__main__":
    verify()
```


## Appendix C. A finite circular planar synthesis bound for one pole

### Scope and theorem

This document treats the case of **one distinct finite pole**. It does not settle Q18 for two or more distinct finite poles.

The allowed networks are finite connected graphs embedded in a disk, with $n\ge2$ labelled terminals in a prescribed cyclic order, strictly positive scalar spring constants, and nonnegative diagonal point masses. Only the terminals meet the disk boundary. For a spring Laplacian $L$ and diagonal mass matrix $M$, the response is

\[
W(z)=L_{TT}+zM_T-L_{TI}(L_{II}+zM_I)^{-1}L_{IT}.
\]

**Theorem.** Suppose the rational input has the form

\[
W(z)=A+zD-\frac{R}{z+\lambda},
\qquad \lambda>0,
\tag{C.1}
\]

with real coefficients and a nonzero residue coefficient $R$; the actual residue at $-\lambda$ is $-R$. If it has an allowed circular planar realization, it has one with at most

\[
\boxed{E_{\max}=n^2\bigl(n(n-1)+1\bigr)}
\tag{C.2}
\]

spring edges and at most

\[
\boxed{N_{\max}=1+n^2\bigl(n(n-1)+1\bigr)}
\tag{C.3}
\]

vertices. The terminal masses are separate from this count of spring edges and do not require additional vertices.

For rational-coefficient input, this gives a terminating, sound, and complete decision and synthesis procedure for the one-pole subclass: enumerate the finitely many allowed graphs up to (C.3), and solve their polynomial response identities and sign constraints by real quantifier elimination. A successful instance has a realization with real algebraic spring constants and masses.

The proof has four parts:

1. Within each connected subgraph left after deleting the terminals, a single observable pole forces all positive-mass vertices to have identical displacement transfer rows.
2. In a circular planar graph, those equal rows can be localized through static one- and two-vertex separations; the subgraph can then be replaced by one with at most one positive interior mass.
3. A static punctured-disk reduction bounds the number of springs needed around that one mass.
4. Conic Carathéodory bounds how many such subgraphs are needed.

The second part uses a harmonic drawing only to locate a subgraph for a valid replacement. It does not identify arbitrary nonadjacent equipotential vertices.

### C.1. Separate terminal masses and terminal-deleted subgraphs

Delete all terminals from an existing realization. Let $C$ range over the connected subgraphs that remain. Assign to $C$ its interior masses, all its spring edges, and its spring edges incident to the terminals. Assign zero mass to its attachment terminals. Terminal-to-terminal springs are additional separate terms. The original terminal masses remain in the separate term $zD$.

The response is the sum of the responses of these terms and $zD$. Each interior subgraph is connected to at least one terminal. Its interior Dirichlet spring matrix is positive definite, so its response is well-defined at $z=0$.

Eliminating zero-mass interior vertices in a term gives a weighted Laplacian $\widehat L$ on its attachment terminals and its positive-mass vertices $P$. Let

\[
K=M_P^{-1/2}\widehat L_{PP}M_P^{-1/2},
\qquad
B=-M_P^{-1/2}\widehat L_{PT}.
\]

Then $K$ is symmetric positive definite with nonpositive off-diagonal entries, $B\ge0$, and the term's response is

\[
W_C(z)=A_C-B^{\mathsf T}(K+zI)^{-1}B.
\tag{C.4}
\]

For the orthogonal spectral projections $P_\mu$ of $K$,

\[
W_C(z)=A_C-\sum_\mu
\frac{B^{\mathsf T}P_\mu B}{z+\mu},
\qquad B^{\mathsf T}P_\mu B\succeq0.
\tag{C.5}
\]

The positive semidefinite matrices multiplying the negative resolvent terms cannot cancel between additive terms. Therefore every pole of every term is a pole of the total response (C.1). A term with positive interior mass has a nonzero proper part: connectedness implies $B\ne0$, and the sum of its residue coefficients is $B^{\mathsf T}B$.

Consequently every term with positive interior mass has exactly the same single observable pole $-\lambda$. Terms with no interior mass are static.

### C.2. Identical positive-mass displacement rows

Fix a terminal-deleted connected subgraph $C$ with positive interior mass. Write its number of attachment terminals as $b$.

The graph of $K$, with edges $ij$ wherever $K_{ij}<0$, is connected. Indeed, a path in $C$ between positive-mass vertices becomes a path of retained vertices after zero-mass elimination. Hence $K$ is irreducible as a symmetric matrix with nonpositive off-diagonal entries.

By (C.5), every spectral projection other than the one at $\lambda$ annihilates $B$:

\[
P_\mu B=0\quad(\mu\ne\lambda).
\]

Thus $KB=\lambda B$. A nonzero column of $B$ is nonnegative. The Perron theorem applied to $\alpha I-K$, for sufficiently large $\alpha$, shows that a nonnegative eigenvector belongs to the simple lowest eigenspace of $K$, and is strictly positive. Therefore $B$ has rank one and all its columns are proportional to the same strictly positive vector.

Put $a=(\sqrt{m_i})_{i\in P}$. The zero row sums of $\widehat L$ give

\[
Ka=B\mathbf1.
\tag{C.6}
\]

Since $B\mathbf1$ lies in the eigenspace at $\lambda$, (C.6) implies that $a$ lies in the same eigenspace. There is a probability row $p^{\mathsf T}$, with all coordinates positive, such that

\[
B_{it}=\sqrt{m_i}\,\lambda p_t,
\qquad
\sum_{t=1}^b p_t=1.
\tag{C.7}
\]

Every positive-mass vertex therefore has the same displacement transfer row:

\[
\boxed{U_i(z)=\frac{\lambda}{z+\lambda}p^{\mathsf T}.}
\tag{C.8}
\]

Strict positivity of every $p_t$ also follows directly at zero: the interior subgraph $C$ is connected and is incident to every one of its attachment terminals, so its harmonic measure at each such terminal is positive.

Writing $M_C=\sum_{i\in P}m_i$, (C.4) becomes

\[
W_C(z)=A_C-\frac{\lambda^2M_C\,pp^{\mathsf T}}{z+\lambda},
\qquad
A_C\mathbf1=\lambda M_Cp.
\tag{C.9}
\]

For $b=1$ or $b=2$, this already gives a planar one-mass synthesis. Set $k=\lambda M_Cp$. The matrix

\[
L_0=A_C-\operatorname{diag}(k)
\tag{C.10}
\]

is a Laplacian: it has zero row sums and nonpositive off-diagonal entries. A mass $M_C$ joined to terminal $t$ by stiffness $k_t$, together with the static response $L_0$, realizes (C.9). For one terminal $L_0=0$; for two terminals it is one optional direct spring. Both constructions are circular planar.

The case $b\ge3$ requires the following localization argument.

### C.3. Static localization of equal harmonic-measure rows

#### C.3.1 A reduction used only for the harmonic drawing

Temporarily set every interior mass to zero and add a positive spring cycle through the $b$ attachment terminals in their cyclic order. Draw the added cycle close to the disk boundary. Adding terminal-to-terminal springs does not change any interior harmonic-measure row.

Keep the attachment terminals as a fixed set $B_0$. Repeatedly perform the following static reductions.

- If a nonempty connected component $H$ of the graph after deleting a set of at most two retained vertices has no vertex of $B_0$, use its actual neighbor set $S$, so $1\le |S|\le2$.
- If $S=\{a\}$, remove $H$. Its one-terminal static response is zero.
- If $S=\{a,b\}$, replace $H$ and its incident edges by a spring between $a$ and $b$ with the same static two-terminal response. Its stiffness is positive.
- Combine parallel springs by addition.

Every reduction removes at least one vertex other than a terminal, so the process terminates. Every retained harmonic-measure row is unchanged.

These reductions are analysis steps. A region that has positive masses in the original network is recorded, rather than treated as dynamically equivalent to its static replacement.

Maintain records as follows.

- A retained vertex has its original vertex and any removed one-terminal networks attached to it.
- A retained edge has a two-terminal network with the edge's endpoints as its only retained vertices.
- When a region is removed, include all the vertex and edge records it replaces.
- When parallel edges are combined, combine their two-terminal records in parallel.

The interiors of these records have no original attachment terminal. Their interiors are disjoint, and no edge joins interiors of different records. Each vertex record meets the remaining graph only at its retained vertex. Each edge record has the following stronger two-sided property: every connected component left after deleting its two endpoints is incident to both endpoints. Equivalently, every interior vertex can reach either endpoint without passing through the other.

These assertions hold initially. When a connected retained region with actual neighbor set $\{a,b\}$ is removed, its vertices have paths to both endpoints through that region. A vertex record absorbed at one of those vertices inherits those paths. An absorbed edge record has the two-sided property at its old endpoints, and then reaches $a,b$ through the removed region. Parallel unions preserve the two-sided property. For a one-terminal removal, every absorbed record becomes attached solely at the retained endpoint. This proves the record properties by induction.

For a vertex record, every original vertex other than its retained attachment has the same static harmonic-measure row as that attachment. For an edge record with endpoints $a,b$, every original interior vertex has static harmonic-measure row

\[
H_v=\alpha_vH_a+(1-\alpha_v)H_b,
\qquad 0<\alpha_v<1.
\tag{C.11}
\]

The strict inequalities follow from the two-sided property and the strict maximum principle for the two-terminal Dirichlet problem.

Call the final graph the core. It still has the auxiliary terminal cycle. It has no terminal-free connected region separated from the terminal cycle by one or two vertices.

#### C.3.2 The core's harmonic drawing is an embedding

Place the attachment terminals at the vertices of a strictly convex polygon and place every other core vertex at its weighted harmonic position.

The following reduction to the ordinary weighted Tutte theorem verifies injectivity.

First, the core has no cut vertex: after removing one vertex, all surviving terminal-cycle vertices remain connected along that cycle. Any other connected component would be a forbidden terminal-free region.

Next, any two-vertex cut of the core consists of two attachment terminals. If at most one removed vertex were a terminal, the surviving terminal-cycle vertices would still be connected; any other component would again be a forbidden terminal-free region.

For such a terminal cut pair, deleting its two vertices leaves exactly two components, one containing each surviving arc of the terminal cycle. Each arc is connected, and any additional component would be terminal-free and therefore forbidden. In particular, the two terminals cannot be consecutive on the cycle.

Split recursively along these pairs, adding their chord to each resulting piece. The added chord joins fixed terminals and does not change any interior harmonic equation. The two arcs determine the two sides of the chord, each with at least one additional terminal. Thus every piece with interior vertices has at least three fixed terminals on its outer boundary. The pieces occupy convex subpolygons separated by noncrossing terminal chords.

The absence of terminal-free one- or two-vertex separations persists in a piece: its added terminal chord replaces the connectivity of the omitted side. Continue until a piece is 3-connected or has only boundary vertices. Apply the positive-weight Tutte theorem to each 3-connected piece; boundary-only pieces are drawn using their noncrossing chords. The harmonic positions agree on their fixed terminal intersections. The combined drawing is therefore an embedding.

The needed weighted theorem is stated in [GGT, Theorem 3.1], with arbitrary positive row-normalized neighbor weights in equation (3). This is a theorem about the actual harmonic solution, not merely existence of some convex drawing.

In particular, distinct core vertices have distinct positions, no core vertex lies in an edge's open segment, and different core edges have disjoint open segments.

#### C.3.3 All positive masses belong to one record

Every positive-mass vertex has harmonic-measure row $p^{\mathsf T}$ by (C.8). Let

\[
\xi=\sum_{t\in B_0}p_t\,\xi_t
\]

be its harmonic position, where the terminal positions are $\xi_t$. Since $b\ge3$, the polygon is strictly convex, and all $p_t>0$, the point $\xi$ is strictly in the polygon's interior.

By the record properties, a positive-mass vertex maps either to a core vertex or to the open segment of a core edge. The core embedding shows that all positive masses belong to one of the following:

1. one core vertex and its one-terminal record; or
2. one core edge's two-terminal record.

This is a localization statement about the recorded subgraphs. No distinct massive vertices have been identified.

The auxiliary terminal-cycle edges cannot be the core edge in the second case, since $\xi$ is strictly interior. All other records have zero mass and may be reduced statically in the actual dynamic network.

### C.4. Dynamic replacement of the localized record

#### C.4.1 A local equality lemma

Let a region have attachment set $S$, and let $U_S(z)$ be its attachment displacement matrix under the original terminal drives. Suppose $U_S$ has full row rank over $\mathbb R(z)$.

If all its positive-mass vertices have equal global displacement rows, they also have equal rows when $S$ is independently driven. Indeed, if $H_i(z)$ is the local transfer row from $S$ to mass vertex $i$, then

\[
(H_i-H_j)U_S=0.
\]

A right inverse of $U_S$ over $\mathbb R(z)$ gives $H_i=H_j$.

Now eliminate the region's zero-mass interior vertices. Write $C=-\widehat L_{PS}\ge0$, and let $r(z)$ be the common local positive-mass transfer row. Since all positive-mass displacements agree, the equation at mass $i$ is

\[
(s_i+zm_i)r(z)=C_i,
\qquad s_i=C_i\mathbf1.
\tag{C.12}
\]

Each $s_i$ is positive: if it were zero, $C_i=0$ and (C.12) would force $r=0$, contradicting the static identity $r(0)\mathbf1=1$.

Equation (C.12) forces

\[
\frac{s_i}{m_i}=\mu>0,\qquad
\frac{C_i}{s_i}=p_{\mathrm{loc}}^{\mathsf T},
\]

independently of $i$, and therefore

\[
r(z)=\frac{\mu}{z+\mu}p_{\mathrm{loc}}^{\mathsf T}.
\tag{C.13}
\]

The region has one observable pole and a rank-one residue. The construction (C.9)–(C.10), now with the attachment set $S$, replaces it by one mass plus a static Laplacian on $S$.

#### C.4.2 The edge-record case

Let $a,b$ be the endpoints of the localized core edge. Their static harmonic-measure rows are distinct, because their harmonic drawing positions are distinct. Both rows sum to one. Distinct probability rows are linearly independent, so

\[
\operatorname{rank}U_{\{a,b\}}(0)=2.
\]

Hence $U_{\{a,b\}}$ has row rank two over $\mathbb R(z)$. The local equality lemma applies. Its replacement is one mass connected to $a,b$, with an optional direct spring $ab$. It can be drawn along a thin neighborhood of an $a$-to-$b$ path in the old record, without crossing the remaining graph.

#### C.4.3 The vertex-record case

Let $v$ be the localized core vertex.

If $m_v=0$, its nonzero static harmonic-measure row makes $U_v$ a nonzero row over $\mathbb R(z)$, so the local equality lemma applies with one attachment. The entire vertex record is replaced by one spring and one mass leaf at $v$.

If $m_v>0$, then $v$ itself has the common full displacement row (C.8). There can be no additional positive mass in a one-terminal record attached at $v$. Otherwise all positive masses in that record and its attachment would have the same displacement for every terminal drive. The intervening zero-mass vertices would have that same displacement as the unique solution of their static equations with equal boundary values. All incident spring forces at each positive-mass vertex would then be zero, while its equation also includes $zm_iU_i(z)\ne0$. This is a contradiction.

Thus $v$ is already the only positive mass in this case. All its massless one-terminal records have zero response and can be deleted.

After these replacements, remove the auxiliary terminal-cycle springs. They were used only for the harmonic drawing and do not belong to the original response. If one was combined with an original parallel terminal spring, subtract precisely its known auxiliary stiffness; the original nonnegative remainder remains. Since the localized point was strictly interior, no mass replacement used an auxiliary cycle edge.

We have proved:

**One-mass reduction lemma.** Every terminal-deleted connected subgraph whose response has one observable pole has a circular planar realization, in the same attachment order, with at most one positive interior mass.

### C.5. A spring bound with one protected interior mass

For a one-mass term with $b\ge2$ attachments, treat its massive vertex as a protected interior terminal of the static spring network. Choose an edge-minimal network obtainable by the positive moves in [ABCC, Theorem 4]: $Y$-$\Delta$, series/parallel reductions, ordinary pendant/self-loop removal, and antenna jumping. Its static response at the $b+1$ marked vertices is unchanged; restoring the same mass therefore preserves the dynamic response.

By [ABCC, Definition 15 and Theorem 4], its medial graph has $b$ open strands, no closed strands, at most one self-intersection in total, and at most two intersections per distinct strand pair. Each spring corresponds to one intersection. Thus

\[
E_C\le 2\binom b2+1=b(b-1)+1.
\tag{C.14}
\]

No completeness conjecture is used. The marked mass vertex is never eliminated; antenna jumping changes only its embedding.

For $b=1$, the preceding one-mass construction is a single mass leaf, so (C.14) still holds.

A static term with $b\ge2$ attachment terminals has a critical circular planar realization with at most $\binom b2$ edges. This follows from [CIM, Theorem 4 and Remark 1]: a critical graph's positive conductance space has dimension equal to its edge count and maps diffeomorphically to its response cell, whose ambient symmetric zero-row-sum space has dimension $\binom b2$. A static one-terminal term is zero and may be discarded.

Consequently every retained term can be represented using at most $n(n-1)+1$ edges.

### C.6. Count the additive terms and preserve their simultaneous embedding

Keep the terminal mass matrix $D$ fixed. Each remaining additive term has the form

\[
W_C(z)=A_C-\frac{R_C}{z+\lambda},
\qquad
A_C=A_C^{\mathsf T},\quad R_C=R_C^{\mathsf T},\quad
A_C\mathbf1=R_C\mathbf1/\lambda.
\tag{C.15}
\]

Static terms have $R_C=0$. Extend a term by zero rows and columns at terminals it does not meet.

The real vector space of pairs $(A_C,R_C)$ satisfying (C.15) has dimension

\[
2\frac{n(n+1)}2-n=n^2.
\tag{C.16}
\]

The $n$ row constraints are independent, since varying the diagonal of $A_C$ alone gives an arbitrary change in $A_C\mathbf1-R_C\mathbf1/\lambda$.

The original response $W-zD$ is a finite conic combination of these pairs. Conic Carathéodory lets us retain at most $n^2$ original terms with nonnegative coefficients, discarding zero coefficients. Multiplying all springs and all interior masses of a retained term by its positive coefficient scales its response by that coefficient and preserves its pole.

It remains to justify that isolated planar replacements of the retained terms can be drawn together. For each original terminal-deleted connected subgraph, choose an embedded tree connecting its attachment terminals and with those terminals as leaves. One incident edge per attachment terminal suffices; prune unnecessary interior leaves. Trees belonging to different terms have disjoint interiors. Choose thin regular neighborhoods that are pairwise disjoint except at shared terminal points. Each neighborhood is a topological disk, with its attachment terminals in the inherited cyclic order. Any circular planar replacement of that term fits into its neighborhood. For a one-terminal term, use a small neighborhood of an incident path; direct terminal-to-terminal springs can be kept along their original arcs.

Thus every independently reduced term can be embedded simultaneously, without assuming that an arbitrary sum of circular planar networks is circular planar.

There are at most $n^2$ terms and each has at most $n(n-1)+1$ edges. This proves (C.2). Their static sum equals $W(0)$, which has rank $n-1$ because the original network is connected. Therefore all terminals belong to one connected spring graph. Every retained term is attached to a terminal, so the full graph is connected. Removing self-loops and combining parallel edges if necessary gives

\[
|V|\le |E|+1,
\]

which proves (C.3).

### C.7. Terminating synthesis on the one-pole subclass

For rational input with one finite pole, first extract its polynomial part and residue. Reject if it is not of the form (C.1) with $\lambda>0$, $D$ diagonal and nonnegative, and $W(0)$ a connected static response; these are necessary checks, not the complete one-pole test.

Compute $N_{\max}$ from (C.3). Enumerate connected finite simple graphs on at most $N_{\max}$ vertices, with labelled terminals and combinatorial disk embeddings in the required order. Assign positive variables to their spring constants and nonnegative variables to their masses.

For each graph, write the input as $P(z)/q_0(z)$ over $\mathbb Q$, put $S(z)=L_{II}+zM_I$, and impose the coefficient identities

\[
q_0(z)\bigl[(L_{TT}+zM_T)\det S(z)
-L_{TI}\operatorname{adj}S(z)L_{IT}\bigr]
-P(z)\det S(z)=0.
\tag{C.17}
\]

Use the direct formula when there are no interior vertices. Together with $k_e>0$ and $m_v\ge0$, these are rational-coefficient semialgebraic conditions. Connectedness and positive spring constants ensure that the interior Dirichlet block is invertible for $z>0$, so clearing denominators introduces no spurious positive-domain realization. Real quantifier elimination decides each finite feasibility problem. If feasible, real algebraic sample coordinates provide the required parameter values. Equivalently, the real algebraic numbers form a real closed field, so a rational-coefficient existential formula true over $\mathbb R$ has a real algebraic solution. See [BPR, Chapters 11, 13–14].

The enumeration is finite. The size theorem proves completeness on the one-pole subclass. If every test is infeasible, reject. If any test is feasible, return its planar graph, terminal order, and algebraic spring and mass values.

This procedure does not claim a bound or a decision algorithm for responses with two or more distinct finite poles.

### References and exact versions used

- **[ABCC]** Yulia Alexandr, Brian Burks, Sunita Chepuri, Patricia Commins, *Recovering Conductances of Resistor Networks in a Punctured Disk*, arXiv:1812.01517v1, 2018. [Abstract](https://arxiv.org/abs/1812.01517v1), [four-author PDF](https://arxiv.org/pdf/1812.01517v1). Definition 15 and Theorem 4. This is the four-author arXiv version, not the earlier three-author REU draft.
- **[GGT]** Steven J. Gortler, Craig Gotsman, Dylan Thurston, *One-Forms on Meshes and Applications to 3D Mesh Parameterization*. [Author-hosted PDF](https://www.cs.harvard.edu/~sjg/papers/oneForm.pdf). Theorem 3.1 and equation (3) state the positive-weight harmonic embedding result used here. The linked PDF's title is used, even though some search metadata labels it *An Elementary Proof of Tutte's Planar Embedding Theorem*.
- **[CIM]** E. B. Curtis, D. Ingerman, J. A. Morrow, *Circular planar graphs and resistor networks*, Linear Algebra and its Applications 283 (1998), 115–150. [DOI](https://doi.org/10.1016/S0024-3795(98)10087-3), [full paper](https://math.hse.ru/data/2020/02/04/1571788208/curtis%20Circular%20planar%20graphs%20and%20resistor%20networks.pdf). Theorem 4 and Remark 1 give the static edge bound used here.
- **[BPR]** Saugata Basu, Richard Pollack, Marie-Françoise Roy, *Algorithms in Real Algebraic Geometry*, second edition. [Publisher](https://doi.org/10.1007/3-540-33099-2), [author-hosted full text](https://perso.univ-rennes1.fr/marie-francoise.roy/bpr-ed2-posted3.pdf).



## Appendix D. Complete two-terminal, two-pole criterion and synthesis

This theorem solves the subclass with two terminals and exactly two distinct finite poles. It does not settle arbitrary terminal counts or three or more poles. The criterion and construction below are proved directly; the accompanying complete SymPy program checks the construction on seven exact examples, including negative off-diagonal fast-pole coefficients.

### D.1. Necessary and sufficient conditions

Let

\[
W(z)=A+zD-\frac{R_1}{z+\lambda_1}-\frac{R_2}{z+\lambda_2},
\qquad 0<\lambda_1<\lambda_2,
\tag{D.1}
\]

where $R_1,R_2$ are nonzero real $2\times2$ matrices. The actual residues of $W$ at its poles are $-R_1,-R_2$. Define

\[
S=\frac{R_1}{\lambda_1}+\frac{R_2}{\lambda_2},
\qquad
L_2=\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.
\tag{D.2}
\]

**Theorem.** There is a finite connected scalar spring–mass graph embedded in a disk, with its two terminals on the boundary, positive spring constants, nonnegative vertex masses, and response $W(z)$, if and only if all the following conditions hold:

1. $R_1,R_2$ are symmetric positive semidefinite.
2. $(R_1)_{12}\ge0$ and $(R_1+R_2)_{12}\ge0$.
3. $A=A^{\mathsf T}$ and $A_{12}\le0$.
4. $D=\operatorname{diag}(d_1,d_2)$, with $d_1,d_2\ge0$.
5. $A\mathbf1=S\mathbf1$.
6. $\kappa:=-A_{12}+S_{12}>0$.

When the conditions hold, the construction uses at most four positive-mass interior vertices and no massless interior vertices: at most six vertices in total. It uses at most eight springs after parallel springs are combined. All spring constants and masses are real algebraic when the data in (D.1) are real algebraic.

The sixth condition is precisely connectedness at zero frequency: the first, third, and fifth conditions give

\[
W(0)=A-S=\kappa L_2.
\tag{D.3}
\]

The second condition also implies $S_{12}\ge0$, because, writing $c=(R_1)_{12}$,

\[
S_{12}
=c\left(\frac1{\lambda_1}-\frac1{\lambda_2}\right)
+\frac{(R_1+R_2)_{12}}{\lambda_2}\ge0.
\tag{D.4}
\]

Thus checking the stated conditions is a terminating decision procedure for this subclass. The following proof is also an explicit synthesis procedure. Square roots and arithmetic suffice after the partial-fraction data have been obtained.

### D.2. Necessity

Eliminate all zero-mass interior vertices of an allowed network. The resulting stiffness matrix is a weighted graph Laplacian, and the remaining interior mass matrix $M$ is positive diagonal. Let $H$ be its interior stiffness block and $E\ge0$ the negatives of its interior-to-terminal entries. Connectedness to the terminals makes $H$ positive definite. Set

\[
K=M^{-1/2}HM^{-1/2},
\qquad C=M^{-1/2}E.
\]

Then $K$ is symmetric positive definite, $K_{ij}\le0$ for $i\ne j$, and $C\ge0$. Schur complementation gives

\[
W(z)=A+zD-C^{\mathsf T}(zI+K)^{-1}C.
\tag{D.5}
\]

The polynomial part is unique. Consequently $A$ is the terminal block of the reduced Laplacian, so $A=A^{\mathsf T}$ and $A_{12}\le0$; $D$ is the nonnegative diagonal terminal mass matrix. The spectral theorem gives positive semidefinite coefficients $C^{\mathsf T}P_\lambda C$. Comparing with (D.1) makes these coefficients zero at every other eigenvalue. Since each equals $(P_\lambda C)^{\mathsf T}(P_\lambda C)$, its vanishing implies $P_\lambda C=0$. This proves condition 1 without imposing any bound on hidden eigenvalues or their multiplicities.

The matrix $e^{-tK}$ is entrywise nonnegative for $t\ge0$: choose $a$ so large that $aI-K\ge0$ entrywise and use its exponential power series. Hence

\[
G(t):=C^{\mathsf T}e^{-tK}C
=e^{-\lambda_1t}R_1+e^{-\lambda_2t}R_2
\ge0
\tag{D.6}
\]

entrywise. At $t=0$, its off-diagonal entry gives $(R_1+R_2)_{12}\ge0$. Multiplying that entry by $e^{\lambda_1t}$ and letting $t$ tend to infinity gives $(R_1)_{12}\ge0$.

Finally, the static response of a connected graph on two terminals is $\kappa L_2$ for some $\kappa>0$. To see strict positivity directly, its quadratic form is the minimum spring energy for prescribed terminal displacements. Distinct terminal displacements cannot have zero energy on a connected graph. Comparing with $W(0)=A-S$ proves conditions 5 and 6.

### D.3. A nonnegative triangular factor for a $3\times3$ matrix

We use the following elementary fact.

**Lemma.** Every symmetric positive semidefinite, entrywise nonnegative $3\times3$ matrix $M_0$ has a factor

\[
M_0=VV^{\mathsf T},\qquad V\ge0,
\tag{D.7}
\]

with at most three columns. After choosing the column order, their numbers of nonzero entries are at most $3,2,1$, respectively.

**Proof.** If a diagonal entry is zero, the corresponding row and column vanish by the $2\times2$ principal-minor inequalities. Factor the remaining entrywise nonnegative positive semidefinite $2\times2$ matrix by nonnegative Cholesky; the conclusion follows.

Otherwise all diagonal entries are positive. Define

\[
r_{ij}=\frac{(M_0)_{ij}}
{\sqrt{(M_0)_{ii}(M_0)_{jj}}}\in[0,1].
\]

Choose the pair $j,k$ for which $r_{jk}$ is largest, and use the remaining index $i$ as first Cholesky pivot. Then

\[
r_{jk}\ge r_{ij}r_{ik},
\]

because both factors on the right belong to $[0,1]$ and each is at most $r_{jk}$. Therefore the off-diagonal entry of the Schur complement at that pivot is nonnegative:

\[
(M_0)_{jk}
-\frac{(M_0)_{ji}(M_0)_{ik}}{(M_0)_{ii}}\ge0.
\]

The Schur complement is also positive semidefinite. Its ordinary $2\times2$ Cholesky factor can be chosen nonnegative: a positive first pivot gives a nonnegative subdiagonal entry, and a zero first pivot forces its entire row to vanish. Thus, in the selected row order, $M_0=LL^{\mathsf T}$ with $L$ lower triangular and nonnegative. Undoing the row permutation preserves the column support sizes $3,2,1$. Delete zero columns. This proves the lemma.

### D.4. Construct the hidden symmetric system

Write

\[
R_1=\begin{pmatrix}a&c\\c&d\end{pmatrix}.
\]

If $a>0$, set

\[
b=\begin{pmatrix}\sqrt a\\c/\sqrt a\end{pmatrix},
\qquad
\gamma=d-\frac{c^2}{a}\ge0.
\tag{D.8}
\]

If $a=0$, positive semidefiniteness forces $c=0$; set $b=(0,\sqrt d)^{\mathsf T}$ and $\gamma=0$. In either case,

\[
R_1=bb^{\mathsf T}+\gamma e_2e_2^{\mathsf T},
\qquad b\ge0,\quad b\ne0.
\tag{D.9}
\]

The last inequality uses the assumption that $R_1\ne0$.

Define

\[
M_0=
\begin{pmatrix}
1&b^{\mathsf T}\\
b&bb^{\mathsf T}+R_2
\end{pmatrix}.
\tag{D.10}
\]

Its Schur complement at the top-left entry is $R_2$, so $M_0$ is positive semidefinite. Its entries are nonnegative: the only potentially negative off-diagonal entry is
$b_1b_2+(R_2)_{12}=c+(R_2)_{12}$, which is nonnegative by condition 2.

Apply the lemma and write its factor as

\[
V=\begin{pmatrix}u^{\mathsf T}\\C^{\mathsf T}\end{pmatrix},
\qquad
u\in\mathbb R_{\ge0}^{N},\quad
C\in\mathbb R_{\ge0}^{N\times2},\quad N\le3.
\tag{D.11}
\]

After zero columns of $V$ have been deleted,

\[
u^{\mathsf T}u=1,\qquad C^{\mathsf T}u=b,\qquad
C^{\mathsf T}C=bb^{\mathsf T}+R_2.
\tag{D.12}
\]

Put $\delta=\lambda_2-\lambda_1>0$ and

\[
K=\lambda_2I-\delta uu^{\mathsf T}.
\tag{D.13}
\]

Its eigenvalue on $\mathbb Ru$ is $\lambda_1$, its eigenvalue on $u^\perp$ is $\lambda_2$, and its off-diagonal entries are nonpositive. Equations (D.12) immediately give

\[
C^{\mathsf T}(zI+K)^{-1}C
=\frac{bb^{\mathsf T}}{z+\lambda_1}
+\frac{R_2}{z+\lambda_2}.
\tag{D.14}
\]

The nonnegative term $\gamma e_2e_2^{\mathsf T}/(z+\lambda_1)$ will be supplied by one additional mass attached only to terminal 2.

### D.5. Springs and masses

Set

\[
v=K^{-1}C\mathbf1
=\frac{C\mathbf1}{\lambda_2}
+\frac{\delta\,u\,b^{\mathsf T}\mathbf1}{\lambda_1\lambda_2},
\qquad s=u^{\mathsf T}v=\frac{b^{\mathsf T}\mathbf1}{\lambda_1}>0.
\tag{D.15}
\]

Every entry of $v$ is positive. Indeed, every retained column of $V$ has either $u_i>0$ or a positive entry in row $i$ of $C$, and $b^{\mathsf T}\mathbf1>0$.

For each $i=1,\ldots,N$, create a vertex of mass $v_i^2$. Join it to terminal $t$ by a spring of stiffness

\[
k_{it}=v_iC_{it}.
\tag{D.16}
\]

For the moment introduce one massless interior vertex $q$, and join it to vertex $i$ by a spring of stiffness

\[
h_i=\delta s\,u_iv_i.
\tag{D.17}
\]

Omit all springs whose stipulated stiffness is zero. The total stiffness at $q$ is

\[
\sum_i h_i=\delta s^2>0.
\]

Eliminating $q$ creates a spring between distinct vertices $i,j$ of stiffness

\[
\frac{h_ih_j}{\sum_\ell h_\ell}
=\delta u_i v_i u_jv_j.
\tag{D.18}
\]

The reduced interior stiffness matrix is exactly
$\operatorname{diag}(v)K\operatorname{diag}(v)$. Its off-diagonal entries follow from (D.18). For its diagonal entries, use $Kv=C\mathbf1$:

\[
v_i(C\mathbf1)_i+h_i-\frac{h_i^2}{\sum_\ell h_\ell}
=\lambda_2v_i^2-\delta u_i^2v_i^2.
\tag{D.19}
\]

Thus the proper term of this subnetwork is (D.14).

If $\gamma>0$, add one more interior vertex, of mass $\gamma/\lambda_1^2$, joined only to terminal 2 by a spring of stiffness $\gamma/\lambda_1$. Eliminating this vertex contributes polynomial part $(\gamma/\lambda_1)e_2e_2^{\mathsf T}$ and proper term
$-\gamma e_2e_2^{\mathsf T}/(z+\lambda_1)$.

Join the two terminals by a spring of stiffness $\tau=-A_{12}\ge0$, omitting it if $\tau=0$. Assign their masses $d_1,d_2$.

The sum of the terminal spring stiffnesses from all interior vertices is

\[
C^{\mathsf T}v+\frac{\gamma}{\lambda_1}e_2
=S\mathbf1.
\tag{D.20}
\]

Consequently the terminal stiffness block is
$\operatorname{diag}(S\mathbf1)+\tau L_2=A$, by condition 5. Equations (D.14) and (D.20) establish the full identity (D.1), including its polynomial part.

Every interior vertex is connected to a terminal. For $u_i=0$, positivity of $v_i$ implies a terminal spring at $i$. For $u_i>0$, vertex $i$ connects to $q$, and $b=C^{\mathsf T}u\ne0$ supplies a terminal spring from at least one vertex in this hub-connected set. The optional extra vertex has its stipulated terminal spring. If the full graph were disconnected, its two terminals would belong to distinct connected subgraphs and $W(0)$ would have rank zero. Condition 6 excludes this, so the graph is connected.

### D.6. Planarity and the size bound

Before eliminating $q$, each column of $V$ gives one mass vertex. Its neighbors are precisely those of the three vertices $q,T_1,T_2$ corresponding to its positive entries in that column. The lemma therefore gives at most three mass vertices, ordered so that their degree bounds are $3,2,1$.

Temporarily add an unweighted auxiliary edge $T_1T_2$ if the direct terminal spring is absent. Ignore the optional extra vertex attached only to $T_2$. Delete the third mass vertex, if present. If a second mass vertex is present, suppress it when it has two neighbors and otherwise delete it. The resulting multigraph has at most four vertices: $q,T_1,T_2$, and the first mass vertex. Every multigraph on at most four vertices is planar: its simple graph is a subgraph of $K_4$, and parallel edges can be drawn next to each other. Choose a face incident to the auxiliary or actual edge $T_1T_2$ as the outer face. Restore subdivisions and deleted leaves within faces. This gives a planar drawing in which both terminals are on the outer face. Delete the auxiliary edge if it was added, and restore the optional one-terminal mass as a leaf. The drawing can be placed in a disk with precisely the two terminals on its boundary.

The massless vertex $q$ has degree at most three. Its elimination is therefore a local pendant deletion, a series reduction, or a positive star–triangle transformation. Each can be performed within a small disk around that vertex and its incident edges, preserving the disk embedding. Formula (D.18) gives the positive replacement springs. Thus no massless vertex is needed.

There are at most $3+1=4$ positive-mass interior vertices, hence at most six vertices altogether. Before eliminating $q$, the factor gives at most $3+2+1=6$ springs; the direct terminal spring and optional one-terminal spring add at most two. Eliminating a vertex of degree at most three does not increase the number of edges, after parallel edges have been combined. Hence at most eight springs are needed.

The bound of four positive-mass interior vertices cannot be lowered uniformly. For example, choose $R_1=R_2=I_2$, any distinct positive pole parameters, and any positive direct terminal spring. The active symmetric state dimension is
$\operatorname{rank}R_1+\operatorname{rank}R_2=4$. In every network, after massless vertices have been eliminated, the two orthogonal active eigenspaces have dimensions at least those residue ranks. Therefore it needs at least four positive-mass interior vertices.

### D.7. Exact verification program

Run the complete accompanying file:

~~~bash
python q18_two_terminal_two_pole_verify.py
~~~

It implements the factor and spring formulas, verifies the full Schur response as a symbolic rational identity, checks positivity and the size bounds, and verifies a combinatorial planar embedding with both terminals incident to a common face. It checks the graph both before and after eliminating the massless hub. Planarity is verified by enumerating cyclic orders of incident edges and checking the Euler characteristic of the resulting orientable rotation system; no optional graph package is required.

The examples include a full-rank negative off-diagonal fast residue, saturation of the off-diagonal sum inequality, rank-one residues, a diagonal slow residue, a zero slow diagonal entry, the four-state lower-bound situation, and a proper term attached to just one terminal. These finite checks verify the implementation and identities on the listed inputs. The necessity, sufficiency, and uniform six-vertex bound are established by the proofs above.

### D.8. Complete construction and verification code

Save the following block as `q18_two_terminal_two_pole_verify.py` and run it with Python 3 and SymPy.

```python
#!/usr/bin/env python3
"""Exact synthesis and verification for Q18's two-terminal, two-pole subclass.

Run with Python 3 and SymPy:
    python q18_two_terminal_two_pole_verify.py

The mathematical proof is in Q18-two-terminal-two-pole.md. This program checks
seven exact examples, their full rational Schur responses, positive parameters,
and disk planarity before and after elimination of a massless hub. A finite
rotation-system enumerator avoids any dependency on a graph library.
"""

from itertools import combinations, permutations, product
import sympy as sp


Z = sp.Symbol("z", positive=True)
ONE2 = sp.ones(2, 1)
L2 = sp.Matrix([[1, -1], [-1, 1]])


def clean(value):
    return sp.cancel(sp.radsimp(sp.simplify(value)))


def clean_matrix(matrix):
    return matrix.applyfunc(clean)


def same(left, right):
    left = sp.Matrix(left)
    right = sp.Matrix(right)
    assert left.shape == right.shape
    assert all(clean(value) == 0 for value in left - right), (left, right)


def nonnegative(value):
    value = clean(value)
    result = value.is_nonnegative
    if result is None:
        raise ValueError(f"SymPy could not determine the exact sign of {value}")
    return bool(result)


def positive(value):
    return nonnegative(value) and clean(value) != 0


def psd2(matrix):
    return (
        matrix == matrix.T
        and nonnegative(matrix[0, 0])
        and nonnegative(matrix[1, 1])
        and nonnegative(matrix.det())
    )


def nonnegative_factor3(matrix):
    """Return V>=0 with VV^T=matrix and column supports bounded by 3,2,1."""
    assert matrix.shape == (3, 3) and matrix == matrix.T
    assert all(nonnegative(value) for value in matrix)
    for order in permutations(range(3)):
        permuted = matrix.extract(order, order)
        lower = sp.zeros(3)
        valid = True
        for j in range(3):
            pivot = clean(permuted[j, j] - sum(lower[j, k] ** 2 for k in range(j)))
            if not nonnegative(pivot):
                valid = False
                break
            if pivot == 0:
                if any(
                    clean(permuted[i, j] - sum(lower[i, k] * lower[j, k] for k in range(j)))
                    != 0
                    for i in range(j + 1, 3)
                ):
                    valid = False
                    break
                continue
            lower[j, j] = sp.sqrt(pivot)
            for i in range(j + 1, 3):
                lower[i, j] = clean(
                    (permuted[i, j] - sum(lower[i, k] * lower[j, k] for k in range(j)))
                    / lower[j, j]
                )
                if not nonnegative(lower[i, j]):
                    valid = False
                    break
            if not valid:
                break
        if not valid:
            continue
        factor = sp.zeros(3)
        for i in range(3):
            for j in range(3):
                factor[order[i], j] = lower[i, j]
        columns = [j for j in range(3) if any(factor[i, j] != 0 for i in range(3))]
        factor = clean_matrix(factor[:, columns])
        same(factor * factor.T, matrix)
        assert all(nonnegative(value) for value in factor)
        degrees = sorted(
            [sum(factor[i, j] != 0 for i in range(3)) for j in range(factor.cols)],
            reverse=True,
        )
        assert all(degree <= bound for degree, bound in zip(degrees, [3, 2, 1]))
        return factor
    raise AssertionError("No nonnegative triangular factor found")


def connected(vertices, edges):
    adjacency = {v: set() for v in vertices}
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    seen = {vertices[0]}
    todo = [vertices[0]]
    while todo:
        v = todo.pop()
        for w in adjacency[v] - seen:
            seen.add(w)
            todo.append(w)
    return len(seen) == len(vertices)


def disk_embedding(vertices, edges):
    """Find a spherical rotation system after adding edge (0,1).

    A face incident to this edge can be chosen as the outer face, proving
    that terminals 0 and 1 are cofacial. The edge may then be removed.
    """
    vertices = tuple(vertices)
    edges = set(tuple(sorted(edge)) for edge in edges)
    edges.add((0, 1))
    assert connected(vertices, edges)
    adjacency = {v: [] for v in vertices}
    for a, b in sorted(edges):
        adjacency[a].append(b)
        adjacency[b].append(a)
    choices = []
    for v in vertices:
        neighbors = adjacency[v]
        assert neighbors
        # Cyclic rotations are equivalent, so fix the first neighbor.
        choices.append(
            [tuple([neighbors[0], *tail]) for tail in permutations(neighbors[1:])]
        )
    darts = {(a, b) for a, b in edges} | {(b, a) for a, b in edges}
    for selected in product(*choices):
        rotation = dict(zip(vertices, selected))
        successor = {}
        for a, b in darts:
            around_b = rotation[b]
            successor[(a, b)] = (b, around_b[(around_b.index(a) + 1) % len(around_b)])
        unseen = set(darts)
        faces = []
        while unseen:
            start = min(unseen)
            dart = start
            face = []
            while True:
                assert dart in unseen
                unseen.remove(dart)
                face.append(dart)
                dart = successor[dart]
                if dart == start:
                    break
            faces.append(tuple(face))
        if len(vertices) - len(edges) + len(faces) == 2:
            assert any((0, 1) in face or (1, 0) in face for face in faces)
            return rotation, faces
    raise AssertionError("No disk embedding with the terminals cofacial")


def laplacian(vertex_count, edges):
    result = sp.zeros(vertex_count)
    for (i, j), stiffness in edges.items():
        assert positive(stiffness)
        result[i, i] += stiffness
        result[j, j] += stiffness
        result[i, j] -= stiffness
        result[j, i] -= stiffness
    return clean_matrix(result)


def response(stiffness, masses):
    pencil = stiffness + Z * sp.diag(*masses)
    if pencil.rows == 2:
        return pencil
    return clean_matrix(
        pencil[:2, :2] - pencil[:2, 2:] * pencil[2:, 2:].inv() * pencil[2:, :2]
    )


def synthesize_and_verify(name, lambda1, lambda2, residue1, residue2, tau, terminal_masses):
    lambda1, lambda2, tau = map(sp.sympify, (lambda1, lambda2, tau))
    residue1, residue2 = sp.Matrix(residue1), sp.Matrix(residue2)
    terminal_masses = list(map(sp.sympify, terminal_masses))
    assert positive(lambda1) and positive(lambda2 - lambda1)
    assert psd2(residue1) and psd2(residue2)
    assert residue1 != sp.zeros(2) and residue2 != sp.zeros(2)
    assert nonnegative(residue1[0, 1])
    assert nonnegative(residue1[0, 1] + residue2[0, 1])
    assert nonnegative(tau) and all(nonnegative(mass) for mass in terminal_masses)
    static_proper = residue1 / lambda1 + residue2 / lambda2
    assert positive(tau + static_proper[0, 1])
    polynomial = sp.diag(*(static_proper * ONE2)) + tau * L2
    target = polynomial + Z * sp.diag(*terminal_masses)
    target -= residue1 / (Z + lambda1) + residue2 / (Z + lambda2)

    a, c, d = residue1[0, 0], residue1[0, 1], residue1[1, 1]
    if positive(a):
        b = sp.Matrix([sp.sqrt(a), c / sp.sqrt(a)])
        gamma = clean(d - c * c / a)
    else:
        assert a == 0 and c == 0
        b = sp.Matrix([0, sp.sqrt(d)])
        gamma = sp.Integer(0)
    same(b * b.T + sp.diag(0, gamma), residue1)
    gram = sp.ones(1, 1).row_join(b.T).col_join(b.row_join(b * b.T + residue2))
    factor = nonnegative_factor3(gram)
    u = factor[0, :].T
    coupling = factor[1:, :].T
    n = factor.cols
    delta = lambda2 - lambda1
    dynamic = lambda2 * sp.eye(n) - delta * u * u.T
    v = clean_matrix(
        coupling * ONE2 / lambda2
        + delta * u * (b.T * ONE2)[0] / (lambda1 * lambda2)
    )
    same(dynamic * v, coupling * ONE2)
    assert all(positive(value) for value in v)
    same(coupling.T * u, b)
    same(coupling.T * coupling, b * b.T + residue2)
    s = clean((u.T * v)[0])
    assert positive(s)

    hub = 2 + n
    has_leaf = positive(gamma)
    count = 3 + n + int(has_leaf)
    masses = terminal_masses + [clean(value * value) for value in v] + [sp.Integer(0)]
    if has_leaf:
        masses.append(clean(gamma / lambda1**2))
    edges = {}

    def add_edge(i, j, stiffness):
        stiffness = clean(stiffness)
        assert nonnegative(stiffness)
        if stiffness != 0:
            edge = tuple(sorted((i, j)))
            edges[edge] = clean(edges.get(edge, 0) + stiffness)

    for i in range(n):
        for terminal in range(2):
            add_edge(2 + i, terminal, v[i] * coupling[i, terminal])
        add_edge(2 + i, hub, delta * s * u[i] * v[i])
    if has_leaf:
        add_edge(count - 1, 1, gamma / lambda1)
    add_edge(0, 1, tau)
    assert connected(tuple(range(count)), edges)
    assert count <= 7 and len(edges) <= 8
    assert sum(hub in edge for edge in edges) <= 3
    disk_embedding(range(count), edges)
    stiffness = laplacian(count, edges)
    same(response(stiffness, masses), target)

    # Eliminate only the massless hub, using a scalar Schur complement.
    keep = [i for i in range(count) if i != hub]
    reduced = stiffness.extract(keep, keep)
    reduced -= (
        stiffness.extract(keep, [hub])
        * stiffness.extract([hub], keep)
        / stiffness[hub, hub]
    )
    reduced = clean_matrix(reduced)
    reduced_masses = [masses[i] for i in keep]
    same(reduced * sp.ones(len(keep), 1), sp.zeros(len(keep), 1))
    reduced_edges = {}
    for i, j in combinations(range(len(keep)), 2):
        value = clean(-reduced[i, j])
        assert nonnegative(value)
        if value != 0:
            reduced_edges[(i, j)] = value
    same(laplacian(len(keep), reduced_edges), reduced)
    same(response(reduced, reduced_masses), target)
    assert len(keep) <= 6 and len(reduced_edges) <= 8
    assert all(positive(mass) for mass in reduced_masses[2:])
    assert connected(tuple(range(len(keep))), reduced_edges)
    disk_embedding(range(len(keep)), reduced_edges)
    same(target.subs(Z, 0), (tau + static_proper[0, 1]) * L2)
    assert residue1.rank() + residue2.rank() <= len(keep) - 2
    print(
        f"{name}: {len(keep)-2} positive interior masses, "
        f"{len(keep)} vertices, {len(reduced_edges)} springs; "
        "exact Schur identity and terminal-cofacial planarity verified."
    )


def main():
    rat = sp.Rational
    examples = [
        (
            "signed fast coefficient, full ranks",
            2, 5, [[4, 2], [2, 3]], [[1, -rat(3, 2)], [-rat(3, 2), 4]],
            rat(2, 7), [rat(1, 3), rat(2, 5)],
        ),
        (
            "zero total off-diagonal coefficient",
            1, 3, [[1, 1], [1, 2]], [[2, -1], [-1, 2]],
            0, [0, 0],
        ),
        (
            "two rank-one residues with a signed fast coefficient",
            2, 7, [[4, 2], [2, 1]], [[1, -1], [-1, 1]],
            0, [0, rat(1, 2)],
        ),
        (
            "diagonal slow residue, connecting fast residue",
            3, 8, [[1, 0], [0, 4]], [[2, 1], [1, 2]],
            0, [0, 0],
        ),
        (
            "zero leading slow diagonal",
            2, 9, [[0, 0], [0, 9]], [[2, 1], [1, 1]],
            0, [rat(1, 4), 0],
        ),
        (
            "four necessary active states",
            1, 2, [[1, 0], [0, 4]], [[9, 0], [0, 16]],
            1, [0, 0],
        ),
        (
            "proper term at only one terminal",
            1, 3, [[0, 0], [0, 1]], [[0, 0], [0, 4]],
            1, [0, 0],
        ),
    ]
    for example in examples:
        synthesize_and_verify(*example)
    print("All seven exact synthesis and planarity checks passed.")


if __name__ == "__main__":
    main()
```


## Appendix E. Compact normalization and an exact finite-support criterion

This appendix gives an exact reformulation of finite symmetric positive realization. It gives neither a bound on the number of vertices nor a planarity criterion. All claims below are proved directly.

### E.1. Data and positive extensions

Let $\Lambda\in\mathbb R^{r\times r}$ be symmetric positive definite, let $C\in\mathbb R^{r\times n}$, and assume the symmetric realization is minimal:

\[
\operatorname{span}\{\Lambda^k C_i:k\ge0,\ 1\le i\le n\}=\mathbb R^r,
\tag{E.1}
\]

where $C_i$ denotes column $i$. Assume $r\ge1$. Write

\[
F(z)=C^{\mathsf T}(\Lambda+zI)^{-1}C,
\qquad h=\Lambda^{-1}C\mathbf1.
\tag{E.2}
\]

A **finite positive extension** consists of an integer $N$, a symmetric positive definite matrix $\widehat K\in\mathbb R^{N\times N}$ with nonpositive off-diagonal entries, and a matrix $U\in\mathbb R^{N\times r}$, such that

\[
U^{\mathsf T}U=I_r,
\qquad \widehat K U=U\Lambda,
\qquad \widehat B:=UC\ge0
\tag{E.3}
\]

entrywise. These identities imply

\[
\widehat B^{\mathsf T}(\widehat K+zI)^{-1}\widehat B=F(z).
\tag{E.4}
\]

Conversely, any symmetric realization of $F$ with $\widehat K\succ0$, nonpositive off-diagonal entries, and $\widehat B\ge0$ yields (E.3). Indeed, equality of the expansions at infinity gives equality of all moments. The map $\Lambda^k C_i\mapsto\widehat K^k\widehat B_i$ consequently preserves every inner product, since the relevant inner products are moments of order $k+\ell$. It extends, by (E.1), to an isometry $U$ with the required intertwining identities.

### E.2. A compact polytope containing every normalized row

Let $\lambda_1,\ldots,\lambda_s$ be the distinct eigenvalues of $\Lambda$. Choose a rational number $\alpha>0$ small enough that

\[
\sum_{\ell=1}^s\frac{\alpha}{\lambda_\ell+\alpha}<1,
\qquad S=(\Lambda+\alpha I)^{-1}.
\tag{E.5}
\]

Such a rational number exists. Set $x_\ell=(\lambda_\ell+\alpha)^{-1}$, let $e_k$ be the elementary symmetric polynomial of degree $k$ in these $s$ numbers, with $e_0=1$, and put

\[
\Delta=\prod_{\ell=1}^s(1-\alpha x_\ell)>0,
\qquad
a_j=\frac{\alpha^{j-1}}{\Delta}
\sum_{k=0}^{s-j}(-\alpha)^k e_k
\quad(1\le j\le s).
\tag{E.6}
\]

Then every $a_j>0$, and

\[
\Lambda^{-1}=\sum_{j=1}^s a_jS^j.
\tag{E.7}
\]

For positivity, the numbers $b_k=\alpha^ke_k$ satisfy $b_0=1$, $b_1<1$, and
$b_{k+1}\le b_1b_k/(k+1)<b_k$. Every alternating partial sum in (E.6) is therefore positive, by pairing successive terms. To verify (E.7), put $p(t)=\sum_{j=1}^s a_jt^j$. Substitution of (E.6) gives the polynomial identity

\[
(1-\alpha t)p(t)-t
=-\frac{\alpha^s}{\Delta}\,t\prod_{\ell=1}^s(t-x_\ell).
\]

Thus $p(x_\ell)=x_\ell/(1-\alpha x_\ell)=1/\lambda_\ell$, proving (E.7) by the spectral decomposition.

Define

\[
\boxed{
P=\{y\in\mathbb R^r:
h^{\mathsf T}y=1,\quad
y^{\mathsf T}S^jC_i\ge0
\text{ for }0\le j\le s,\ 1\le i\le n\}.}
\tag{E.8}
\]

This set is a compact polytope, possibly empty. To prove boundedness, first note that the vectors $S^jC_i$, $1\le j\le s$, span $\mathbb R^r$. The matrix $(x_\ell^j)_{\ell,j=1}^s$ is invertible, so their span equals the span of the spectral projections of the $C_i$, which is all of $\mathbb R^r$ by (E.1). Moreover, (E.7) gives

\[
h=\sum_{i=1}^n\sum_{j=1}^s a_j S^j C_i.
\tag{E.9}
\]

For $y\in P$, every summand in
$1=h^{\mathsf T}y=\sum_{i,j}a_j y^{\mathsf T}S^jC_i$
is nonnegative. Hence
$0\le y^{\mathsf T}S^jC_i\le1/a_j$.
These bounds on a spanning set of linear functionals bound $y$. Closedness follows from (E.8). Equivalently, (E.9) expresses $h$ as a strictly positive combination of a spanning set of cone generators, so $h$ lies in the interior of their cone. If the coefficients of $\Lambda,C$ are real algebraic, all coefficients defining $P$ are real algebraic and the construction is effective.

### E.3. Exact finite-support equivalence

Define the nonnegative function

\[
\rho(y)=y^{\mathsf T}C\mathbf1\qquad(y\in P).
\tag{E.10}
\]

**Proposition.** A finite positive extension exists if and only if there are a finite integer $N$, vectors $y_1,\ldots,y_N\in P$, numbers $\mu_i>0$, and numbers $c_{ij}=c_{ji}\ge0$, with $c_{ii}=0$, satisfying

\[
\boxed{\sum_{i=1}^N\mu_i y_i y_i^{\mathsf T}=I_r,}
\tag{E.11}
\]

and, at every index $i$,

\[
\boxed{
\sum_{j=1}^N c_{ij}(y_i-y_j)
+\mu_i\rho(y_i)y_i
=\mu_i\Lambda y_i.}
\tag{E.12}
\]

The numbers $c_{ij}$ are symmetric conductances. Equivalently, the jump rates $q_{ij}=c_{ij}/\mu_i$ satisfy the reversibility identity $\mu_iq_{ij}=\mu_jq_{ji}$; equation (E.12) specifies their drift at each support point.

#### Necessity

Start with (E.3). A positive definite symmetric matrix with nonpositive off-diagonal entries has a nonnegative inverse, strictly positive within each connected block of its off-diagonal graph. For completeness, choose $\beta$ greater than its largest eigenvalue and write its inverse as the convergent series
$\beta^{-1}\sum_{k\ge0}(I-\widehat K/\beta)^k$.
Every summand is nonnegative; a path of negative off-diagonal entries gives strict positivity between its endpoints. The same argument applies to $\widehat K+\alpha I$.

Delete any connected block on which $\widehat B$ is zero. The corresponding rows of $U$ are zero: from (E.3), they annihilate every $\Lambda^k C_i$, so (E.1) applies. Deletion therefore preserves $U^{\mathsf T}U=I_r$. On the remaining blocks,

\[
d:=\widehat K^{-1}\widehat B\mathbf1=Uh>0.
\]

Set $\mu_i=d_i^2$, $y_i=U_{i,:}^{\mathsf T}/d_i$, and
$c_{ij}=-\widehat K_{ij}d_id_j$ for $i\ne j$. Then $h^{\mathsf T}y_i=1$. Also

\[
US^jC=(\widehat K+\alpha I)^{-j}\widehat B\ge0
\qquad(0\le j\le s),
\]

so $y_i\in P$. The isometry identity gives (E.11). The identity $\widehat Kd=\widehat B\mathbf1$ gives

\[
\widehat K_{ii}=\rho(y_i)+\frac{1}{\mu_i}\sum_jc_{ij}.
\tag{E.13}
\]

Substituting $U_{i,:}=\sqrt{\mu_i}y_i^{\mathsf T}$ and (E.13) into $\widehat K U=U\Lambda$ gives (E.12).

#### Sufficiency, including strict positive definiteness

Given (E.11)–(E.12), set

\[
U_{i,:}=\sqrt{\mu_i}y_i^{\mathsf T},\qquad
\widehat K_{ij}=-\frac{c_{ij}}{\sqrt{\mu_i\mu_j}}\ (i\ne j),
\qquad
\widehat K_{ii}=\rho(y_i)+\frac{1}{\mu_i}\sum_jc_{ij}.
\tag{E.14}
\]

Equations (E.11)–(E.12) give $U^{\mathsf T}U=I_r$ and $\widehat K U=U\Lambda$. The inequalities with $j=0$ in (E.8) give $UC\ge0$. For every $v\in\mathbb R^N$,

\[
v^{\mathsf T}\widehat Kv
=\sum_{i<j}c_{ij}
\left(\frac{v_i}{\sqrt{\mu_i}}-\frac{v_j}{\sqrt{\mu_j}}\right)^2
+\sum_i\rho(y_i)v_i^2\ge0.
\tag{E.15}
\]

Every connected block of the graph $c_{ij}>0$ has some index with $\rho(y_i)>0$. Otherwise, summing (E.12) over such a block $J$ cancels all conductance terms and yields
$\Lambda\sum_{i\in J}\mu_i y_i=0$.
Invertibility of $\Lambda$ gives $\sum_{i\in J}\mu_i y_i=0$, whose scalar product with $h$ contradicts
$\sum_{i\in J}\mu_i>0$.
Consequently equality in (E.15) forces $v=0$: the first sum makes $v_i/\sqrt{\mu_i}$ constant on each block, and a positive killing term makes that constant zero. Thus $\widehat K\succ0$, proving (E.3).

Two useful identities follow immediately from (E.8) and (E.11):

\[
\sum_i\mu_i y_i=h,
\qquad
\sum_i\mu_i=\|h\|^2.
\tag{E.16}
\]

Repeated support points may be merged by adding their $\mu_i$ and summing their conductances to every other merged group; (E.11)–(E.12) are preserved.

### E.4. Connection to scalar spring–mass networks

Consider
$W(z)=A+zD-F(z)$.
In addition to (E.1)–(E.2), assume

\[
A=A^{\mathsf T},\quad A_{ij}\le0\ (i\ne j),\quad
D\text{ diagonal and nonnegative},\quad
A\mathbf1=C^{\mathsf T}h.
\tag{E.17}
\]

A solution of (E.11)–(E.12) gives an explicit scalar network, without a planarity assertion. Give interior vertex $i$ mass $\mu_i$; use interior spring stiffness $c_{ij}$; join interior vertex $i$ to terminal $t$ with stiffness

\[
k_{it}=\mu_i y_i^{\mathsf T}C_t\ge0;
\]

join distinct terminals $t,u$ with stiffness $-A_{tu}$; and give the terminals the masses in $D$. Omit springs whose stipulated stiffness is zero. Formula (E.16), together with (E.17), verifies the terminal diagonal entries of the Laplacian. The interior block is
$\operatorname{diag}(\sqrt\mu)\widehat K\operatorname{diag}(\sqrt\mu)$,
and its terminal coupling is
$-\operatorname{diag}(\sqrt\mu)UC$.
Equation (E.4) therefore proves that the network response is exactly $W$.

Every interior conductance block is connected to a terminal, by the strict-positive-definiteness argument. If $\operatorname{rank}W(0)=n-1$, the full spring graph is connected: the invertible interior block and Schur complementation give $\operatorname{rank}L=N+n-1$, so the Laplacian has a one-dimensional kernel. Conversely, eliminating massless interior vertices of an allowed connected scalar network gives a positive symmetric realization of $F$, and therefore the finite-support data above.

For a fixed $N$, (E.8), (E.11), and (E.12) are finite polynomial equalities and inequalities in the unknown support points, masses, and conductances. Compactness of $P$ and the fixed total mass (E.16) do not supply a bound on $N$, and no such bound is asserted here.

Appendix I gives a concrete failure of the direct second-moment support bound: three active dimensions can require seven positive interior masses, exceeding $r(r+1)/2=6$. Preserving (E.11) alone does not preserve the force equations (E.12). No claim is made that seven is an upper bound for other rank-three inputs.

## Appendix F. A common nonnegative Gram factor still does not suffice

### Statement and scope

There is an explicit rational five-terminal response $W_*(z)$ with three simple negative poles such that:

1. For every fixed real $\zeta>0$, $W_*(\zeta)$ is the response at $z=\zeta$ of a connected scalar spring–mass network embedded in a disk with terminal order $0,1,2,3,4$.
2. Its proper part has positive semidefinite spectral coefficients, and every finite joint Gram matrix of its exponential kernel is completely positive. All these Gram matrices use restrictions of **one common five-coordinate nonnegative factor**.
3. No finite scalar spring–mass network realizes the whole rational function $W_*(z)$. This impossibility holds without imposing planarity and permits arbitrarily many unobservable internal modes.

This is a counterexample to a proposed characterization by pointwise planar tests and joint complete positivity. It is not an undecidability theorem and does not settle the general Q18 decision problem.

The pentagon, its stationary nonreversible generator, and the reversible-flow separator are adapted from Samuil Petkov, *Complete positivity and equilibrium realizations of reversible observations*, Hexagon 2611.00658v1, Appendix C. The cited identifier is a Hexagon identifier, not an arXiv identifier. The reduction to a matrix resolvent and the addition of the unit five-cycle are proved below. All finite rational calculations are checked by the accompanying complete program, **q18_joint_cp_no_symmetric_extension.py**.

### F.1. The rational matrix

Index the terminals by $0,1,2,3,4$ in cyclic order. Put

\[
b=\begin{pmatrix}2\\2\\2\\8/5\\2\end{pmatrix},\qquad
a=\begin{pmatrix}-2\\2\\2\\0\\-2\end{pmatrix},\qquad
c=\begin{pmatrix}-2\\-2\\1\\2\\1\end{pmatrix},
\qquad
\sigma_x=\frac{17}{35},\quad \sigma_y=\frac{18}{35}.
\tag{F.1}
\]

Let $J$ be the adjacency matrix of the five-cycle with edges
$\{0,1\},\{1,2\},\{2,3\},\{3,4\},\{4,0\}$, each of weight one, and let $L_{C_5}=2I-J$. Define

\[
F(z)=
\frac{bb^{\mathsf T}}{z+1}
+\frac{\sigma_x aa^{\mathsf T}}{z+21/10}
+\frac{\sigma_y cc^{\mathsf T}}{z+61/10},
\qquad
A=L_{C_5}+\operatorname{diag}\!\left(\frac{48}{5}b\right),
\tag{F.2}
\]

\[
\boxed{W_*(z)=A-F(z).}
\tag{F.3}
\]

The three coefficients displayed in $F$ are nonzero positive semidefinite matrices of rank one. The poles are distinct and negative. Moreover,

\[
b^{\mathsf T}\mathbf1=\frac{48}{5},\qquad
a^{\mathsf T}\mathbf1=c^{\mathsf T}\mathbf1=0,
\qquad
W_*(z)\mathbf1=\frac{48}{5}\frac{z}{z+1}b.
\tag{F.4}
\]

In particular $W_*(0)\mathbf1=0$. Sections F.2–F.3 establish positivity and pointwise planar realizability. Sections F.4–F.6 prove the absence of a common network.

### F.2. One nonnegative factor for every joint Gram matrix

The exponential kernel whose Laplace transform is $F$ is

\[
G(t)=e^{-t}
\left[
bb^{\mathsf T}
+\sigma_x e^{-11t/10}aa^{\mathsf T}
+\sigma_y e^{-51t/10}cc^{\mathsf T}
\right],
\qquad t\ge0.
\tag{F.5}
\]

Set $\alpha=11/10$, $\beta=51/10$. Use the five points

\[
p_0=(1,0),\quad p_1=(0,1),\quad p_2=(-1,0),\quad
p_3=(-3/5,-4/5),\quad p_4=(3/5,-4/5),
\tag{F.6}
\]

with weights

\[
\omega=\frac1{28}(5,8,5,5,5)^{\mathsf T}.
\tag{F.7}
\]

Let $P$ be the $5\times2$ matrix with rows $p_i$, $H=[\mathbf1\ \ P]$, $D_\omega=\operatorname{diag}(\omega)$, and

\[
R=\begin{pmatrix}b^{\mathsf T}\\a^{\mathsf T}\\c^{\mathsf T}\end{pmatrix}.
\]

The rational row generator

\[
Q=\frac1{2520}
\begin{pmatrix}
-2979&1304&45&605&1025\\
45&-7180&45&3545&3545\\
45&1304&-2979&1025&605\\
45&4440&2817&-7347&45\\
2817&4440&45&45&-7347
\end{pmatrix}
\tag{F.8}
\]

satisfies the following identities:

\[
Q\mathbf1=0,\quad \omega^{\mathsf T}Q=0,\quad
QH=H\operatorname{diag}(0,-\alpha,-\beta),\quad
H^{\mathsf T}D_\omega H=\operatorname{diag}(1,\sigma_x,\sigma_y).
\tag{F.9}
\]

Every off-diagonal entry of $Q$ is positive. The matrix of facet values is

\[
HR=
\begin{pmatrix}
0&4&4&8/5&0\\
0&0&3&18/5&3\\
4&0&0&8/5&4\\
24/5&12/5&0&0&12/5\\
12/5&24/5&12/5&0&0
\end{pmatrix}\ge0.
\tag{F.10}
\]

Define a $5\times5$ matrix for every $t\ge0$:

\[
\mathcal H(t)=e^{-t}D_\omega^{1/2}e^{tQ}HR.
\tag{F.11}
\]

It is entrywise nonnegative. Indeed, choose $\gamma$ so that $Q+\gamma I\ge0$; then
$e^{tQ}=e^{-\gamma t}\sum_{k\ge0}t^k(Q+\gamma I)^k/k!\ge0$.
Equations (F.9) give, for all $s,t\ge0$,

\[
\begin{aligned}
\mathcal H(t)^{\mathsf T}\mathcal H(s)
&=e^{-(t+s)}
R^{\mathsf T}e^{t\Theta}
\operatorname{diag}(1,\sigma_x,\sigma_y)
e^{s\Theta}R\\
&=G(t+s),
\qquad \Theta=\operatorname{diag}(0,-\alpha,-\beta).
\end{aligned}
\tag{F.12}
\]

Consequently, for any finite list of pairs $(i_\ell,t_\ell)$, with $i_\ell\in\{0,\ldots,4\}$ and $t_\ell\ge0$, the matrix

\[
\mathcal G_{\ell m}=G_{i_\ell i_m}(t_\ell+t_m)
\tag{F.13}
\]

is the Gram matrix of the nonnegative vectors
$\mathcal H(t_\ell)e_{i_\ell}\in\mathbb R_{\ge0}^{5}$.
This is one factor indexed by all terminal–time pairs, not separately selected factorizations for different finite tests.

Since the off-diagonal entries of $Q$ are positive, $e^{tQ}$ is strictly positive for $t>0$. Each column of (F.10) is nonzero. Thus (F.12), with one argument zero, also shows $G_{ij}(t)>0$ for every $i,j$ and $t>0$. Integration gives

\[
F_{ij}(z)=\int_0^\infty e^{-zt}G_{ij}(t)\,dt>0
\qquad(z\ge0).
\tag{F.14}
\]

The generator $Q$ is not reversible with respect to $\omega$:
$D_\omega Q\ne Q^{\mathsf T}D_\omega$.
Equation (F.12) holds because its action on the three-dimensional span of the columns of $H$ is self-adjoint for the weighted inner product in (F.9). The proof does not assert self-adjointness on all five coordinates.

### F.3. Every fixed argument has a circular planar realization

For $z\ge0$, define

\[
r(z)=W_*(z)\mathbf1,\qquad
\Lambda(z)=W_*(z)-\operatorname{diag}(r(z)),\qquad
g_{ij}(z)=J_{ij}+F_{ij}(z)\quad(i\ne j).
\tag{F.15}
\]

Then $\Lambda(z)$ is symmetric, has zero row sums, and has off-diagonal entries $-g_{ij}(z)<0$. As a matrix it is the Laplacian of a complete graph with positive edge weights; hence its rank is four. The question here is whether the same matrix is the boundary response of a graph embedded in a disk.

Curtis–Ingerman–Morrow, Definition 1.1 and Theorem 3, characterize circular planar response matrices by symmetry, zero row sums, and nonnegativity of every signed circular minor. For five terminals these minors have size at most two. Up to symmetry and cyclic permutation, the size-two tests are, for each $i<j<k<l$,

\[
A_{ijkl}=g_{il}g_{jk}-g_{ik}g_{jl}>0,\qquad
B_{ijkl}=g_{ij}g_{kl}-g_{ik}g_{jl}>0.
\tag{F.16}
\]

There are ten tests. The following table verifies all ten identically as rational functions. Put

\[
\Delta(z)=245(z+1)(10z+21)(10z+61)
\tag{F.17}
\]

and define

\[
\begin{aligned}
N_1(z)&=16(25z+382)(70z+419),\\
N_2(z)&=(70z+643)(350z^2+2925z+5347),\\
N_3(z)&=5(70z+419)(70z^2+913z+3699),\\
N_4(z)&=20(3150z^2+36899z+86186),\\
N_5(z)&=24500z^3+449400z^2+2736305z+5054257,\\
N_6(z)&=4(6300z^2+105520z+286561).
\end{aligned}
\tag{F.18}
\]

| $i,j,k,l$ | $\Delta A_{ijkl}$ | $\Delta B_{ijkl}$ |
|---|---:|---:|
| $0,1,2,3$ | $N_1$ | $N_2$ |
| $0,1,2,4$ | $N_3$ | $N_4$ |
| $0,1,3,4$ | $N_1$ | $N_2$ |
| $0,2,3,4$ | $N_5$ | $N_6$ |
| $1,2,3,4$ | $N_6$ | $N_5$ |

All displayed numerators and the denominator are positive for $z\ge0$. Thus $\Lambda(z)$ has a connected circular planar static realization for every such $z$.

Fix $\zeta>0$, choose a static spring network realizing $\Lambda(\zeta)$, and put mass

\[
m_i^{(\zeta)}=\frac{r_i(\zeta)}{\zeta}
=\frac{48}{5}\frac{b_i}{\zeta+1}>0
\tag{F.19}
\]

at terminal $i$. Put zero mass at every interior vertex. At $z=\zeta$, its response is exactly $W_*(\zeta)$. The graph and spring constants may depend on $\zeta$.

This also proves $W_*(z)\succ0$ for every $z>0$: $\Lambda(z)$ is positive semidefinite and $\operatorname{diag}(r(z))$ is positive definite.

### F.4. A common network would give a symmetric nonnegative resolvent

Suppose, for contradiction, that one allowed finite network realizes $W_*(z)$ for every $z>0$. No use of its embedding will be made.

Eliminate its zero-mass interior vertices first. This produces a weighted Laplacian $\widehat L$ on the terminals and positive-mass interior vertices. Its off-diagonal entries remain nonpositive: the eliminated principal Laplacian block is positive definite with entrywise nonnegative inverse, so the Schur complement subtracts an entrywise nonnegative matrix from the remaining off-diagonal entries. For the inverse sign, a positive definite symmetric matrix $S$ with nonpositive off-diagonal entries admits $S=\rho I-N$, with $N\ge0$ and spectral radius less than $\rho$, by taking $\rho$ larger than the largest eigenvalue of $S$; expand $S^{-1}=\rho^{-1}\sum_{k\ge0}(N/\rho)^k$. Zero row sums are preserved by the Schur complement.

Let $I_+$ be the remaining interior vertex set and $M_+$ its positive diagonal mass matrix. If $I_+$ is empty, the response is affine in $z$, already contradicting (F.3). Otherwise set

\[
K=M_+^{-1/2}\widehat L_{I_+,I_+}M_+^{-1/2},
\qquad
C=-M_+^{-1/2}\widehat L_{I_+,T}.
\tag{F.20}
\]

Then $K$ is symmetric positive definite, $K_{ij}\le0$ for $i\ne j$, and $C\ge0$. Schur complementation gives

\[
W_*(z)=zD+\widehat L_{TT}
-C^{\mathsf T}(zI+K)^{-1}C,
\tag{F.21}
\]

where $D\ge0$ is the diagonal terminal mass matrix. The proper term tends to zero at infinity. Comparing polynomial parts of (F.3) and (F.21) forces
$D=0$ and $\widehat L_{TT}=A$. Therefore

\[
F(z)=C^{\mathsf T}(zI+K)^{-1}C.
\tag{F.22}
\]

We now rule out (F.22) for **every finite dimension**, without requiring the additional Laplacian identities of a physical network.

### F.5. Reduction of every hidden dimension to the same five points

Assume that (F.22) holds for some symmetric positive definite $K$ with nonpositive off-diagonal entries and some entrywise nonnegative $C$.

#### F.5.1 Three active eigenvectors and a strictly positive slow vector

Let $P_\lambda$ denote the orthogonal spectral projections of $K$. Its resolvent has coefficients
$C^{\mathsf T}P_\lambda C=(P_\lambda C)^{\mathsf T}(P_\lambda C)$.
Comparing with (F.2) shows that $P_\lambda C=0$ except at
$1,21/10,61/10$. Because each of the three remaining coefficients has rank one, there are orthonormal real vectors $u,v,w$ such that

\[
Ku=u,\qquad Kv=\frac{21}{10}v,\qquad Kw=\frac{61}{10}w,
\tag{F.23}
\]

\[
C=ub^{\mathsf T}+\sqrt{\sigma_x}\,va^{\mathsf T}
+\sqrt{\sigma_y}\,wc^{\mathsf T}.
\tag{F.24}
\]

The signs of these vectors are chosen to give the displayed rows. Other eigenspaces of $K$, of arbitrary dimension, are permitted.

Multiplying (F.24) by $\mathbf1$ gives the crucial identity

\[
C\mathbf1=\frac{48}{5}u.
\tag{F.25}
\]

Since $C\ge0$, $u\ge0$. Split $K$ into its irreducible diagonal blocks, using the graph of its strictly negative off-diagonal entries. Discard any block on which $C$ vanishes; it contributes zero to (F.22). On every remaining block $u$ is nonzero by (F.25), and is strictly positive. Indeed, if $u_i=0$, then the $i$-th equation $Ku=u$ is
$\sum_{j\ne i}K_{ij}u_j=0$, a sum of nonpositive terms. Hence $u_j=0$ at every adjacent vertex; connectedness of that block propagates zero to the whole block, a contradiction.

Thus, after discarding inactive blocks, $u_i>0$ at every retained coordinate. Every spectral projection of a block diagonal matrix is block diagonal. Since $C$ is zero on each discarded block, its three spectral projections are zero there, and hence so are $u,v,w$. These three vectors therefore remain orthonormal after the restriction.

#### F.5.2 The facet constraints and the moment constraints

For every retained coordinate define

\[
\mu_i=u_i^2,\qquad
x_i=\sqrt{\sigma_x}\frac{v_i}{u_i},\qquad
y_i=\sqrt{\sigma_y}\frac{w_i}{u_i}.
\tag{F.26}
\]

The $\mu_i$ are strictly positive and sum to one. Dividing the $i$-th row of $C$ by $u_i$ gives

\[
b_j+a_jx_i+c_jy_i\ge0
\quad(j=0,\ldots,4).
\tag{F.27}
\]

The five inequalities in (F.27) define exactly

\[
\mathcal P=\operatorname{conv}\{p_0,p_1,p_2,p_3,p_4\}.
\tag{F.28}
\]

Here is a finite verification of this assertion. The five normal vectors $(a_j,c_j)$ sum to zero and span $\mathbb R^2$. A recession direction $d$ would satisfy $(a_j,c_j)\cdot d\ge0$ for all $j$; summing makes every such inner product zero, and spanning then forces $d=0$. Thus the feasible polygon is bounded. Intersecting each pair of nonparallel facet lines and retaining the feasible intersections gives precisely the five points (F.6). The accompanying program checks all ten pairs exactly.

Orthogonality in (F.23)–(F.24) gives

\[
\begin{gathered}
\sum_i\mu_i x_i=\sum_i\mu_i y_i=\sum_i\mu_i x_i y_i=0,\\
\sum_i\mu_i x_i^2=\sigma_x,\qquad
\sum_i\mu_i y_i^2=\sigma_y.
\end{gathered}
\tag{F.29}
\]

Each vertex of $\mathcal P$ has Euclidean norm one. Every other point of this polygon has norm strictly less than one, because a nontrivial convex combination of distinct unit-circle points lies strictly within the unit disk. But (F.29) gives

\[
\sum_i\mu_i(x_i^2+y_i^2)=\sigma_x+\sigma_y=1.
\tag{F.30}
\]

All $\mu_i$ are positive. Hence every $(x_i,y_i)$ is one of the five vertices $p_0,\ldots,p_4$.

The total weight assigned to each vertex is necessarily $\omega$. The moment matrix whose columns are
$(1,x,y,x^2,xy,y^2)^{\mathsf T}$ evaluated at the five vertices has column rank five: the determinant using its first five rows is $1728/625$. The vector $\omega$ satisfies all moments (F.29), so it is their unique solution.

#### F.5.3 Reversible dynamics aggregate to symmetric conductances

Let $U=\operatorname{diag}(u)$ and define

\[
\widetilde Q=I-U^{-1}KU.
\tag{F.31}
\]

It is a row generator:
$\widetilde Q\mathbf1=0$, and its off-diagonal entries are nonnegative. It is reversible with stationary weights $\mu_i=u_i^2$, since for $i\ne j$

\[
\gamma_{ij}:=\mu_i\widetilde Q_{ij}=-u_iK_{ij}u_j
=\gamma_{ji}\ge0.
\tag{F.32}
\]

Equations (F.23) give

\[
\widetilde Qx=-\alpha x,\qquad
\widetilde Qy=-\beta y.
\tag{F.33}
\]

Group coordinates according to which vertex $p_\ell$ equals $(x_i,y_i)$. For $\ell\ne m$, sum $\gamma_{ij}$ over pairs in groups $\ell,m$, and call the result $\Gamma_{\ell m}$. These sums are symmetric and nonnegative. Summing (F.33), multiplied by $\mu_i$, over group $\ell$ gives

\[
\sum_{m\ne\ell}\Gamma_{\ell m}(p_m-p_\ell)
=\omega_\ell\,p_\ell\Omega,
\qquad
\Omega=\operatorname{diag}(-\alpha,-\beta).
\tag{F.34}
\]

Thus every finite symmetric nonnegative resolvent (F.22), regardless of hidden dimension or unobservable modes, would produce symmetric nonnegative conductances on these five fixed points satisfying (F.34).

### F.6. An exact separator forbids those conductances

Associate the following row vectors with the five points:

\[
s_0=s_1=s_4=(0,0),\qquad
s_2=(-35/3,35/3),\qquad s_3=(-21,7).
\tag{F.35}
\]

For every pair $\ell<m$, let
$\eta_{\ell m}=(s_\ell-s_m)\cdot(p_m-p_\ell)$.
All ten values are nonpositive. The only nonzero values are

\[
\eta_{02}=-\frac{70}{3},\qquad
\eta_{03}=-28,\qquad
\eta_{24}=-28,\qquad
\eta_{34}=-\frac{126}{5}.
\tag{F.36}
\]

Take the inner product of (F.34) with $s_\ell$ and sum over $\ell$. Symmetry of $\Gamma$ yields

\[
\sum_\ell\omega_\ell\,s_\ell\cdot(p_\ell\Omega)
=\sum_{\ell<m}\Gamma_{\ell m}\eta_{\ell m}\le0.
\tag{F.37}
\]

However, the left side is exactly

\[
\beta-\frac{13}{3}\alpha
=\frac{51}{10}-\frac{13}{3}\frac{11}{10}
=\frac13>0.
\tag{F.38}
\]

This contradiction proves that (F.22) has no finite solution. By Section F.4, $W_*(z)$ has no common finite scalar spring–mass realization.

### F.7. Verification and references

Run:

~~~bash
python q18_joint_cp_no_symmetric_extension.py
~~~

The program uses exact SymPy rational arithmetic. It verifies the generator identities, the nonnegative facet table, the polygon vertices, the full moment rank and weights, all separator coefficients and their positive required sum, the row sums of $W_*$, its rank at zero, all ten off-diagonal signs, and all ten circular minors as rational identities with positive-coefficient certificates. The argument from an arbitrary number of hidden coordinates to the five aggregate weights is proved in Section F.5; it is not inferred from checking a fixed candidate dimension.

The counterexample establishes that even a common finite nonnegative factor for the entire joint Gram kernel, combined with realizability at each positive argument, is insufficient. It supplies an exact rejection certificate for this particular rational input. It does not provide a general criterion, a bound on the size of all realizable inputs, or a proof of undecidability.

- Samuil Petkov, *Complete positivity and equilibrium realizations of reversible observations*, Hexagon 2611.00658v1, Appendix C, especially equations (49)–(53). [Exact version](https://hexagonmath.org/pdf/2611.00658v1). The five-point reversible-flow obstruction used here is credited to this source; the proof above is self-contained.
- E. B. Curtis, D. Ingerman, J. A. Morrow, *Circular planar graphs and resistor networks*, **Linear Algebra and its Applications** 283 (1998), 115–150, Definition 1.1 and Theorem 3. [DOI](https://doi.org/10.1016/S0024-3795(98)10087-3); [full paper](https://math.hse.ru/data/2020/02/04/1571788208/curtis%20Circular%20planar%20graphs%20and%20resistor%20networks.pdf).

### F.8. Complete exact verification code

Save the following block as `q18_joint_cp_no_symmetric_extension.py` and run it with Python 3 and SymPy.

```python
#!/usr/bin/env python3
"""Exact certificate for a pointwise-planar response with no common network.

Run with Python 3 and SymPy:
    python q18_joint_cp_no_symmetric_extension.py

The kernel is
  G(t) = exp(-t) [b b^T + (17/35) exp(-11t/10) a a^T
                        + (18/35) exp(-51t/10) c c^T].
The response is W(z) = L_C5 + diag((48/5)*b) - F(z), where F is the Laplace
transform of G and every edge of C5 has stiffness one. The assertions certify
a single nonnegative five-coordinate Gram factor for all G_ij(t+s), the ten
strict circular-minor inequalities for every z >= 0, and the rational
separating certificate ruling out every finite symmetric positive-definite
Z-matrix resolvent realization.
The proof reducing arbitrary hidden dimension to five aggregate states is
given in Q18-common-frame-obstruction.md. These calculations do not decide
the general network-realizability problem.

Idea source: Samuil Petkov, Hexagon 2611.00658v1, Appendix C.
https://hexagonmath.org/pdf/2611.00658v1 (not an arXiv identifier).
"""

from itertools import combinations

import sympy as sp


def verify():
    rat = sp.Rational
    points = sp.Matrix([
        [1, 0], [0, 1], [-1, 0],
        [-rat(3, 5), -rat(4, 5)], [rat(3, 5), -rat(4, 5)],
    ])
    mu = sp.Matrix([5, 8, 5, 5, 5]) / 28
    weights = sp.diag(*mu)
    ones = sp.ones(5, 1)
    alpha, beta = rat(11, 10), rat(51, 10)
    drift = sp.diag(-alpha, -beta)

    generator = sp.Matrix([
        [-2979, 1304, 45, 605, 1025],
        [45, -7180, 45, 3545, 3545],
        [45, 1304, -2979, 1025, 605],
        [45, 4440, 2817, -7347, 45],
        [2817, 4440, 45, 45, -7347],
    ]) / 2520
    assert all(generator[i, j] > 0 for i in range(5)
               for j in range(5) if i != j)
    assert generator * ones == sp.zeros(5, 1)
    assert mu.T * generator == sp.zeros(1, 5)
    assert weights * generator != generator.T * weights
    assert generator * points == points * drift

    b = sp.Matrix([2, 2, 2, rat(8, 5), 2])
    a = sp.Matrix([-2, 2, 2, 0, -2])
    c = sp.Matrix([-2, -2, 1, 2, 1])
    coefficients = sp.Matrix.vstack(b.T, a.T, c.T)
    basis = ones.row_join(points)
    facets_at_points = basis * coefficients
    assert coefficients.rank() == 3
    assert all(value >= 0 for value in facets_at_points)
    assert all(sum(facets_at_points[:, j]) > 0 for j in range(5))
    assert coefficients * ones == sp.Matrix([rat(48, 5), 0, 0])
    gram = sp.diag(1, rat(17, 35), rat(18, 35))
    assert basis.T * weights * basis == gram
    assert generator * basis == basis * sp.diag(0, -alpha, -beta)

    # Thus exp(t Q) times each nonnegative facet-value column is nonnegative.
    # On span{1,x,y}, Q is self-adjoint in the weights metric. These two
    # identities give the common nonnegative factor for every joint Gram.
    assert gram * sp.diag(0, -alpha, -beta) == (
        gram * sp.diag(0, -alpha, -beta)).T

    # The inequalities b_j+a_j*x+c_j*y >= 0 define precisely this pentagon.
    normals = sp.Matrix.hstack(a, c)
    assert normals.rank() == 2
    assert normals.T * ones == sp.zeros(2, 1)
    vertices = set()
    for i, j in combinations(range(5), 2):
        pair = sp.Matrix([list(normals[i, :]), list(normals[j, :])])
        if pair.det() != 0:
            candidate = pair.inv() * sp.Matrix([-b[i], -b[j]])
            if all(value >= 0 for value in b + normals * candidate):
                vertices.add(tuple(candidate))
    assert vertices == {tuple(points[i, :]) for i in range(5)}
    assert all(points[i, :].dot(points[i, :]) == 1 for i in range(5))

    # Fixed covariance has trace one. Since the polygon is in the unit disk,
    # it forces all hidden support onto the five vertices. Aggregate weights
    # are uniquely determined because the moment evaluation has column rank 5.
    moments = sp.Matrix([
        [1, x, y, x*x, x*y, y*y] for x, y in points.tolist()
    ]).T
    assert moments.rank() == 5
    assert moments[:5, :].det() == rat(1728, 625)
    assert moments * mu == sp.Matrix([
        1, 0, 0, rat(17, 35), 0, rat(18, 35),
    ])
    assert (gram[1, 1] + gram[2, 2]) == 1

    separator = sp.Matrix([
        [0, 0], [0, 0], [-rat(35, 3), rat(35, 3)], [-21, 7], [0, 0],
    ])
    pair_coefficients = {
        (i, j): (separator[i, :] - separator[j, :]).dot(
            points[j, :] - points[i, :])
        for i, j in combinations(range(5), 2)
    }
    assert all(value <= 0 for value in pair_coefficients.values())
    nonzero = {pair: value for pair, value in pair_coefficients.items() if value}
    assert nonzero == {
        (0, 2): -rat(70, 3), (0, 3): -28,
        (2, 4): -28, (3, 4): -rat(126, 5),
    }
    gap = sum(mu[i] * separator[i, :].dot(points[i, :] * drift)
              for i in range(5))
    assert gap == beta - rat(13, 3) * alpha == rat(1, 3)

    z = sp.symbols("z")
    proper = (b * b.T / (z + 1)
              + rat(17, 35) * a * a.T / (z + rat(21, 10))
              + rat(18, 35) * c * c.T / (z + rat(61, 10)))
    adjacency = sp.zeros(5)
    for i in range(5):
        j = (i + 1) % 5
        adjacency[i, j] = adjacency[j, i] = 1
    cycle_laplacian = 2 * sp.eye(5) - adjacency
    constant = cycle_laplacian + sp.diag(*(rat(48, 5) * b))
    response = constant - proper
    row_sums = rat(48, 5) * b * z / (z + 1)
    assert (response * ones - row_sums).applyfunc(sp.cancel) == sp.zeros(5, 1)
    assert response.subs(z, 0) * ones == sp.zeros(5, 1)
    assert response.subs(z, 0).rank() == 4
    assert (ones.T * response.diff(z).subs(z, 0) * ones)[0] == rat(2304, 25)

    def positive_coefficients(expression):
        """Certify positivity for z >= 0 by exact polynomial coefficients."""
        numerator, denominator = sp.fraction(sp.cancel(expression))
        numerator, denominator = sp.Poly(numerator, z), sp.Poly(denominator, z)
        assert numerator.TC() > 0 and denominator.TC() > 0
        assert all(value >= 0 for value in numerator.all_coeffs())
        assert all(value >= 0 for value in denominator.all_coeffs())

    # The off-diagonal entries of the row-zero static response are -g_ij.
    g = adjacency + proper
    for i, j in combinations(range(5), 2):
        positive_coefficients(g[i, j])

    # At five terminals circular minors have size at most two. For i<j<k<l
    # the following are precisely the two possible minors, up to symmetry.
    denominator = 245 * (z + 1) * (10*z + 21) * (10*z + 61)
    p1 = 16 * (25*z + 382) * (70*z + 419)
    p2 = (70*z + 643) * (350*z*z + 2925*z + 5347)
    p3 = 5 * (70*z + 419) * (70*z*z + 913*z + 3699)
    p4 = 20 * (3150*z*z + 36899*z + 86186)
    p5 = 24500*z**3 + 449400*z*z + 2736305*z + 5054257
    p6 = 4 * (6300*z*z + 105520*z + 286561)
    expected_numerators = {
        (0, 1, 2, 3): (p1, p2),
        (0, 1, 2, 4): (p3, p4),
        (0, 1, 3, 4): (p1, p2),
        (0, 2, 3, 4): (p5, p6),
        (1, 2, 3, 4): (p6, p5),
    }
    for i, j, k, l in combinations(range(5), 4):
        minors = (g[i, l]*g[j, k] - g[i, k]*g[j, l],
                  g[i, j]*g[k, l] - g[i, k]*g[j, l])
        for minor, numerator in zip(
                minors, expected_numerators[(i, j, k, l)]):
            assert sp.cancel(minor - numerator / denominator) == 0
            positive_coefficients(minor)

    print("Verified all exact rational identities.")
    print("Q = (1/2520) times:")
    print(2520 * generator)
    print("Nonzero reversible-flow separator coefficients:", nonzero)
    print("Required separator value:", gap, "> 0; all coefficients are <= 0.")
    print("All joint CP Gram matrices have one common five-coordinate factor.")
    print("All ten off-diagonal signs and all ten circular 2x2 minors hold for every z >= 0.")
    print("For every fixed zeta > 0, W(zeta) has an allowed connected circular-planar realization.")
    print("Static realization plus terminal masses (48/5)*b/(zeta+1) gives that fixed-argument network.")
    print("The saturation argument rules out every finite symmetric positive-definite Z-matrix resolvent realization.")
    print("Consequently no one finite scalar mass-spring network realizes the entire W(z).")


if __name__ == "__main__":
    verify()
```


## Appendix G. Any pole count with nonpositive faster cross coefficients

Let $L_2=\begin{pmatrix}1&-1\\-1&1\end{pmatrix}$, and consider

\[
W(z)=A+zD-\sum_{j=1}^{s}\frac{R_j}{z+\lambda_j},
\qquad 0<\lambda_1<\cdots<\lambda_s,
\tag{G.1}
\]

with nonzero real symmetric $2\times2$ coefficients $R_j$. Set

\[
c_j=(R_j)_{12},\qquad
S=\sum_{j=1}^{s}\frac{R_j}{\lambda_j},\qquad
\eta=\sum_{j=2}^{s}\max\{-c_j,0\}.
\tag{G.2}
\]

**Sufficient criterion.** Assume

\[
\begin{gathered}
R_j\succeq0\quad(1\le j\le s),\qquad c_1\ge\eta,\\
A=A^{\mathsf T},\quad A_{12}\le0,\quad A\mathbf1=S\mathbf1,\\
D=\operatorname{diag}(d_1,d_2),\quad d_1,d_2\ge0,\\
\kappa:=-A_{12}+S_{12}>0.
\end{gathered}
\tag{G.3}
\]

Then $W$ has a connected circular-planar scalar spring–mass realization, with at most $3s-1$ positive-mass interior vertices and no massless interior vertices.

**Complete subclass.** If, in addition, $c_j\le0$ for every $j\ge2$, conditions (G.3) are necessary and sufficient. Thus this subclass has a terminating decision and synthesis procedure over real algebraic input data. The faster matrices may have rank two and need not annihilate the uniform terminal vector.

The bound $3s-1$ concerns positive-mass interior vertices. Including the two terminals gives at most $3s+1$ vertices. The separate balanced-fast-pole construction, for $R_j=r_jL_2$ at every faster pole, improves this to the sharp $s+\operatorname{rank}R_1-1$ positive masses.

### G.1. Two elementary synthesis ingredients

#### One pole with an entrywise nonnegative coefficient

Every positive semidefinite, entrywise nonnegative $2\times2$ matrix $R$ has a decomposition

\[
R=\sum_{\ell=1}^{q}a_\ell a_\ell^{\mathsf T},
\qquad a_\ell\ge0,\quad q\le2.
\tag{G.4}
\]

For a positive upper-left diagonal entry this is its nonnegative Cholesky factor; a zero diagonal forces that entire row to vanish, leaving at most one term. Delete zero factors. For each factor let $t_\ell=\mathbf1^{\mathsf T}a_\ell>0$, give one interior vertex mass $t_\ell^2/\lambda^2$, and attach it to terminal $i$ by a spring of stiffness $t_\ell(a_\ell)_i/\lambda$. Its response is

\[
\operatorname{diag}\!\left(\frac{a_\ell a_\ell^{\mathsf T}\mathbf1}{\lambda}\right)
-\frac{a_\ell a_\ell^{\mathsf T}}{z+\lambda}.
\tag{G.5}
\]

Each such star embeds in a disk. Thus a one-pole term with coefficient $R$ requires at most two masses.

#### Two poles with a rank-one slow coefficient

Suppose $0<\alpha<\beta$, $Q=bb^{\mathsf T}$ with $b\ge0$, $b\ne0$, and $R\succeq0$, with $(Q+R)_{12}\ge0$. Then

\[
\operatorname{diag}\!\left[
\left(\frac Q\alpha+\frac R\beta\right)\mathbf1\right]
-\frac Q{z+\alpha}-\frac R{z+\beta}
\tag{G.6}
\]

has a circular-planar realization with at most three positive masses and no massless vertices. Here is the construction used in the two-terminal, two-pole theorem.

The matrix

\[
M=\begin{pmatrix}1&b^{\mathsf T}\\b&bb^{\mathsf T}+R\end{pmatrix}
\tag{G.7}
\]

is positive semidefinite and entrywise nonnegative. It has a nonnegative factor $M=VV^{\mathsf T}$ with at most three columns, whose support sizes are at most $3,2,1$. To prove this, if a diagonal entry vanishes, delete its zero row and use the $2\times2$ factor above. Otherwise normalize the off-diagonal entries to correlations $r_{ij}\in[0,1]$. Choose the first pivot opposite the largest correlation $r_{jk}$. Since $r_{jk}\ge r_{ij}r_{ik}$, its $2\times2$ Schur complement is entrywise nonnegative and positive semidefinite. Nonnegative Cholesky of that complement supplies the stated triangular factor, up to a row permutation.

Write $V=\begin{pmatrix}u^{\mathsf T}\\C^{\mathsf T}\end{pmatrix}$. Then
$u^{\mathsf T}u=1$, $C^{\mathsf T}u=b$, and
$C^{\mathsf T}C=bb^{\mathsf T}+R$. Set

\[
K=\beta I-(\beta-\alpha)uu^{\mathsf T},\quad
v=K^{-1}C\mathbf1>0,\quad t=u^{\mathsf T}v>0.
\]

Zero columns of $V$ are omitted; the displayed strict positivity follows from
$v=C\mathbf1/\beta+(\beta-\alpha)u(b^{\mathsf T}\mathbf1)/(\alpha\beta)$.
Give vertex $i$ mass $v_i^2$, terminal springs $v_iC_{it}$, and a spring
$(\beta-\alpha)t u_iv_i$ to one temporary massless hub. Eliminating the hub gives interior stiffness
$\operatorname{diag}(v)K\operatorname{diag}(v)$. The projections onto $u$ and $u^\perp$ give the proper coefficients $Q$ and $R$, while $Kv=C\mathbf1$ gives the polynomial term in (G.6).

The factor support sizes give at most three mass vertices, ordered with degree bounds $3,2,1$ to the hub and two terminals. Add a temporary edge between the terminals. Delete the third mass vertex, if present. If a second mass vertex is present, suppress it when it has two neighbors and otherwise delete it. The remaining graph has at most four vertices and is planar. Choose a face at the temporary terminal edge as outer, then restore subdivisions and leaves and remove the temporary edge. Both terminals are cofacial. The hub has degree at most three, so a local pendant, series, or positive star–triangle reduction eliminates it while preserving this embedding. This proves (G.6).

### G.2. Allocate the slow cross coefficient

If $\eta=0$, every $R_j$ is entrywise nonnegative: this follows from positive semidefiniteness on the diagonal and $c_j\ge0$ off the diagonal. Apply (G.4)–(G.5) independently at every pole, using at most $2s\le3s-1$ masses.

Suppose $\eta>0$. Then $c_1\ge\eta>0$. Write

\[
R_1=bb^{\mathsf T}+\gamma e_2e_2^{\mathsf T},
\qquad
b=\begin{pmatrix}\sqrt{(R_1)_{11}}\\
c_1/\sqrt{(R_1)_{11}}\end{pmatrix},
\qquad \gamma\ge0.
\tag{G.8}
\]

In particular $b_1b_2=c_1$. For every $j\ge2$ with $c_j<0$, define

\[
\theta_j=\frac{-c_j}{c_1}>0,\qquad Q_j=\theta_jbb^{\mathsf T}.
\tag{G.9}
\]

The slow coefficients satisfy

\[
\sum_{c_j<0}Q_j=\frac{\eta}{c_1}bb^{\mathsf T}\preceq R_1.
\]

For each such $j$, use the two-pole construction (G.6) with slow coefficient $Q_j$ at $\lambda_1$ and fast coefficient $R_j$ at $\lambda_j$. Its required off-diagonal inequality holds with equality:

\[
(Q_j+R_j)_{12}=-c_j+c_j=0.
\]

The unallocated slow coefficient is

\[
R_0=
\left(1-\frac{\eta}{c_1}\right)bb^{\mathsf T}
+\gamma e_2e_2^{\mathsf T},
\tag{G.10}
\]

which is positive semidefinite and entrywise nonnegative. Realize it by (G.4)–(G.5) at $\lambda_1$. Realize each remaining faster $R_j$, for which $c_j\ge0$, by the same one-pole construction.

The proper coefficients now sum to precisely the coefficients in (G.1). The polynomial stiffness terms sum to $\operatorname{diag}(S\mathbf1)$. Add the terminal spring of stiffness $-A_{12}$, if positive, and terminal masses $d_1,d_2$. Since

\[
\operatorname{diag}(S\mathbf1)-A_{12}L_2=A,
\]

the resulting response is exactly $W(z)$.

### G.3. Simultaneous disk embedding and the size bound

Parallel superposition of finitely many two-terminal circular-planar graphs preserves their disk embedding when there are only two marked terminals. To see this explicitly, place the terminals at $(-1,0)$ and $(1,0)$, and choose finitely many pairs
$-1<a_1<b_1<a_2<b_2<\cdots<a_m<b_m<1$. The curves
$y=a_\ell(1-x^2)$ and $y=b_\ell(1-x^2)$, $-1\le x\le1$, bound a lens-shaped disk for each $\ell$. Any two such closed disks intersect exactly at the two terminal points. Put each graph in its own lens, with all edges and nonterminal vertices strictly within that lens. One-terminal stars can use separate lenses with the other terminal unused. A direct terminal spring follows another disjoint arc. Every lens lies within the unit disk. This proves simultaneous planarity without a crossing replacement.

Every interior vertex connects to at least one terminal. The static response is $\kappa L_2$. Since $\kappa>0$, there is a spring path between the two terminals; otherwise the static response would vanish. The full graph is therefore connected.

Let $k$ be the number of negative faster cross coefficients and $p=s-1-k$. The two-pole terms use at most $3k$ masses, the nonnegative faster terms at most $2p$, and the residual slow term at most two. Hence

\[
N\le3k+2p+2=2s+k\le3s-1.
\tag{G.11}
\]

No massless interior vertex remains after the individual hub eliminations.

### G.4. Necessity in the complete subclass

For any allowed network, eliminating massless vertices gives
$F(z)=C^{\mathsf T}(zI+K)^{-1}C$ with $C\ge0$ and $K$ symmetric positive definite with nonpositive off-diagonal entries. Its spectral coefficients are positive semidefinite, and its kernel at zero satisfies

\[
G(0)=C^{\mathsf T}C=\sum_jR_j\ge0
\]

entrywise. If every faster $c_j\le0$, the off-diagonal inequality is exactly

\[
c_1+\sum_{j=2}^{s}c_j=c_1-\eta\ge0.
\]

The remaining conditions in (G.3) follow from the terminal mass matrix, Laplacian sign and row identities, and connectedness of the static graph. Thus they are necessary as well as sufficient in this stated subclass.

When faster cross coefficients have both signs, the budget $c_1\ge\eta$ remains sufficient and is not necessary. For example, the allowed path system

\[
K=3I-\begin{pmatrix}0&1&0\\1&0&1\\0&1&0\end{pmatrix},
\qquad C=[e_1\ e_3]
\]

has cross coefficients $1/4,-1/2,1/4$ at
$\lambda=3-\sqrt2,3,3+\sqrt2$. Its slow coefficient $1/4$ is less than the negative faster budget $1/2$. Positive diagonal normalization $v=K^{-1}C\mathbf1$ gives a scalar spring–mass path between the two terminals. Thus no necessity claim for the budget is made outside the complete subclass above.


## Appendix H. A sharp planar construction for balanced faster coefficients

Put $L_2=\begin{pmatrix}1&-1\\-1&1\end{pmatrix}$. Consider

\[
W(z)=A+zD-\frac{R_1}{z+\lambda_1}
-\sum_{j=2}^{s}\frac{r_jL_2}{z+\lambda_j},
\qquad
0<\lambda_1<\cdots<\lambda_s,\quad s\ge2,\quad r_j>0.
\tag{H.1}
\]

Thus every coefficient at a pole faster than $-\lambda_1$ has rank one and annihilates the uniform terminal vector. This is a restriction on the supplied rational function, not a property asserted for all two-terminal networks.

Write

\[
R_1=\begin{pmatrix}a&c\\c&d\end{pmatrix},\qquad
\eta=\sum_{j=2}^{s}r_j,\qquad
S=\frac{R_1}{\lambda_1}+\sum_{j=2}^{s}\frac{r_jL_2}{\lambda_j}.
\tag{H.2}
\]

**Theorem.** The function (H.1) has an allowed connected circular-planar scalar spring–mass realization if and only if

\[
\begin{gathered}
R_1\succeq0,\qquad c\ge\eta,\\
A=A^{\mathsf T},\quad A_{12}\le0,\quad A\mathbf1=S\mathbf1,\\
D=\operatorname{diag}(d_1,d_2),\quad d_1,d_2\ge0.
\end{gathered}
\tag{H.3}
\]

When these conditions hold, a realization has no massless interior vertices and exactly

\[
N=s+\operatorname{rank}R_1-1\le s+1
\tag{H.4}
\]

positive-mass interior vertices. No realization has fewer such vertices. The graph is a path of $s$ mass vertices, with terminal 1 attached to its first vertex and terminal 2 attached along the path; when $\operatorname{rank}R_1=2$, it also has one mass attached only to terminal 2. A direct terminal spring may be present. Hence it embeds in a disk with both terminals on the boundary.

For real algebraic data, the tests and construction terminate using real algebraic arithmetic and square roots.

### H.1. Necessity

After eliminating massless interior vertices, every allowed network has

\[
W(z)=A+zD-C^{\mathsf T}(zI+K)^{-1}C,
\]

where $K$ is symmetric positive definite with nonpositive off-diagonal entries and $C\ge0$. The spectral coefficients are positive semidefinite. Its kernel $C^{\mathsf T}e^{-tK}C$ is entrywise nonnegative, because the exponential of a Metzler matrix is entrywise nonnegative. At $t=0$, the off-diagonal entry of the kernel in (H.1) is $c-\eta$, so $c\ge\eta$.

The polynomial coefficient $D$ is the nonnegative diagonal terminal mass matrix. The constant polynomial coefficient $A$ is a terminal stiffness block, so it is symmetric and $A_{12}\le0$. Translation invariance at $z=0$ gives $A\mathbf1=S\mathbf1$.

There is no additional connectedness condition in this subclass. Indeed, $\eta>0$, $c\ge\eta$, and $\lambda_j>\lambda_1$ give

\[
S_{12}
=\frac c{\lambda_1}-\sum_{j=2}^{s}\frac{r_j}{\lambda_j}
>\frac{c-\eta}{\lambda_1}\ge0.
\tag{H.5}
\]

Thus the required static response is
$W(0)=(-A_{12}+S_{12})L_2$ with strictly positive coefficient.

### H.2. Reduce the slow coefficient

Since $c\ge\eta>0$, positive semidefiniteness implies $a,d>0$. Set

\[
b_1=\sqrt a,\qquad b_2=\frac c{\sqrt a},\qquad
\gamma=d-\frac{c^2}{a}\ge0,\qquad \beta=b_1+b_2.
\tag{H.6}
\]

Then

\[
R_1=bb^{\mathsf T}+\gamma e_2e_2^{\mathsf T},
\qquad b_1,b_2>0,\qquad b_1b_2=c.
\tag{H.7}
\]

The last term will be realized by one one-terminal mass if $\gamma>0$. It remains to realize the rank-one slow coefficient $bb^{\mathsf T}$ together with every faster coefficient.

### H.3. A Jacobi matrix with prescribed spectral weights

Let $h=b_1^2+\eta$ and choose the positive probability weights

\[
\rho_1=\frac{b_1^2}{h},\qquad
\rho_j=\frac{r_j}{h}\quad(2\le j\le s).
\tag{H.8}
\]

There is a symmetric tridiagonal positive definite matrix $K$ with strictly negative adjacent off-diagonal entries, eigenvalues $\lambda_1,\ldots,\lambda_s$, and

\[
e_1^{\mathsf T}P_{\lambda_j}e_1=\rho_j.
\tag{H.9}
\]

Here is a direct construction. In $\mathbb R^s$, start from
$w=(\sqrt{\rho_1},\ldots,\sqrt{\rho_s})^{\mathsf T}$ and apply Gram–Schmidt, in order, to

\[
w,\quad -\Lambda w,\quad (-\Lambda)^2w,\quad\ldots,\quad
(-\Lambda)^{s-1}w,
\qquad \Lambda=\operatorname{diag}(\lambda_1,\ldots,\lambda_s).
\]

All Gram–Schmidt steps are nonzero: these vectors form a diagonally rescaled Vandermonde matrix with distinct nodes and nonzero weights. If $Q$ has the resulting orthonormal columns, put $K=Q^{\mathsf T}\Lambda Q$. Orthogonality of polynomials of different degrees makes $K$ tridiagonal. The Gram–Schmidt sign convention makes the adjacent entries of $Q^{\mathsf T}(-\Lambda)Q$ positive, so the adjacent entries of $K$ are negative. Orthogonal similarity proves positive definiteness and the spectrum; $Qe_1=w$ proves (H.9).

Let $u>0$ be the unit eigenvector of $K$ for its smallest eigenvalue $\lambda_1$. Strict positivity follows by applying the Perron–Frobenius argument to $aI-K$ for sufficiently large $a$; this matrix is nonnegative and its adjacent entries connect the whole path. Choose the sign so that

\[
u_1=\sqrt{\rho_1}=\frac{b_1}{\sqrt h}.
\tag{H.10}
\]

### H.4. Two nonnegative input columns

Define

\[
C_1=\sqrt h\,e_1,\qquad C_2=\beta u-C_1,\qquad C=[C_1\ C_2].
\tag{H.11}
\]

The entries of $C_1$ are nonnegative. The first entry of $C_2$ is

\[
(C_2)_1
=\frac{\beta b_1-h}{\sqrt h}
=\frac{c-\eta}{\sqrt h}\ge0,
\tag{H.12}
\]

and every other entry is $\beta u_i>0$. Thus $C\ge0$.

Its slow spectral coefficient is $bb^{\mathsf T}$, because
$u^{\mathsf T}C_1=b_1$ and $u^{\mathsf T}C_2=b_2$.
For $j\ge2$, the projection $P_{\lambda_j}u$ vanishes, so
$P_{\lambda_j}C_2=-P_{\lambda_j}C_1$. Equation (H.9) gives
$\|P_{\lambda_j}C_1\|^2=h\rho_j=r_j$. Therefore

\[
C^{\mathsf T}(zI+K)^{-1}C
=\frac{bb^{\mathsf T}}{z+\lambda_1}
+\sum_{j=2}^{s}\frac{r_jL_2}{z+\lambda_j}.
\tag{H.13}
\]

### H.5. Physical parameters, planarity, and minimality

Since $C\mathbf1=\beta u$, set

\[
v=K^{-1}C\mathbf1=\frac{\beta}{\lambda_1}u>0.
\tag{H.14}
\]

Give path vertex $i$ mass $v_i^2$. Join consecutive vertices $i,i+1$ with spring stiffness $-v_iK_{i,i+1}v_{i+1}>0$. Join path vertex $i$ to terminal $t$ with stiffness $v_iC_{it}$, omitting zero springs. The identity $Kv=C\mathbf1$ proves that its interior stiffness block is $\operatorname{diag}(v)K\operatorname{diag}(v)$, so its proper response term is (H.13).

If $\gamma>0$, attach to terminal 2 a vertex of mass $\gamma/\lambda_1^2$ by a spring of stiffness $\gamma/\lambda_1$. Its proper term is $-\gamma e_2e_2^{\mathsf T}/(z+\lambda_1)$. Finally add the direct terminal spring $-A_{12}$, if positive, and the terminal masses specified by $D$.

The total terminal stiffness supplied by the interior springs is
$C^{\mathsf T}v+(\gamma/\lambda_1)e_2=S\mathbf1$.
Consequently the terminal stiffness block is exactly
$\operatorname{diag}(S\mathbf1)-A_{12}L_2=A$.
This proves the entire rational response (H.1).

Draw the path along one side of a polygon and terminal 2 on its other side, with the edges to terminal 2 forming a fan. Terminal 1 attaches only to the first path vertex. The optional direct terminal edge and the optional leaf at terminal 2 fit in the exterior face. Choose that face as the disk boundary face, with both terminals on its boundary and every other vertex strictly within the disk. This gives the required embedding.

There are $s$ path masses and one extra mass exactly when $\gamma>0$, equivalently when $\operatorname{rank}R_1=2$. This proves (H.4). Conversely, in any realization, its mutually orthogonal active eigenspaces have total dimension at least

\[
\operatorname{rank}R_1+\sum_{j=2}^{s}\operatorname{rank}(r_jL_2)
=\operatorname{rank}R_1+s-1.
\]

After zero-mass vertices have been eliminated, the state dimension equals the number of positive-mass interior vertices. This proves the lower bound and minimality.

### Scope and verification

The argument gives a complete arbitrary-pole subclass, not a complete two-terminal characterization. The sign conclusion for $C_2$ uses the special identities $P_{\lambda_j}C_2=-P_{\lambda_j}C_1$ at every faster pole. A general two-terminal rational response need not satisfy them.

The companion program **q18_balanced_fast_verify.py** performs exact construction and symbolic Schur verification on three-, four-, and five-pole examples, including equality in $c\ge\eta$ and a full-rank slow coefficient.

The scalar tridiagonalization used here is consistent with Theorem 4 of Christian Grussler and Tobias Damm, *A Symmetry Approach for Balanced Truncation of Positive Linear Systems* (2012), which concerns quasi-symmetric **SISO** systems. Its theorem does not assert positivity of a second transformed input column; equations (H.11)–(H.12) prove that additional requirement for this subclass. [Author-hosted full text](https://lup.lub.lu.se/search/files/3937565/3163112.pdf).

### H.6. Complete exact construction and verification code

Save the following block as `q18_balanced_fast_verify.py` and run it with Python 3 and SymPy.

```python
#!/usr/bin/env python3
"""Exact checks for Q18's arbitrary-pole balanced-fast-coefficient subclass."""
import sympy as sp


def clean(value):
    return sp.cancel(sp.radsimp(sp.simplify(value)))


def cm(matrix):
    return matrix.applyfunc(clean)


def same(left, right):
    assert left.shape == right.shape
    assert all(clean(x) == 0 for x in left - right), (left, right)


def positive(value):
    result = clean(value).is_positive
    assert result is not None, value
    return bool(result)


def nonnegative(value):
    value = clean(value)
    return value == 0 or positive(value)


def verify(name, poles, fast_weights, slow_b, gamma, tau):
    poles = list(map(sp.sympify, poles))
    fast_weights = list(map(sp.sympify, fast_weights))
    b1, b2 = map(sp.sympify, slow_b)
    gamma, tau = map(sp.sympify, (gamma, tau))
    s = len(poles)
    assert s >= 2 and len(fast_weights) == s - 1
    assert all(positive(x) for x in poles + fast_weights + [b1, b2])
    assert all(positive(poles[i+1] - poles[i]) for i in range(s - 1))
    eta = sum(fast_weights)
    assert nonnegative(b1*b2 - eta)
    assert nonnegative(gamma) and nonnegative(tau)
    h = b1*b1 + eta
    rho = [b1*b1/h] + [r/h for r in fast_weights]
    diagonal = sp.diag(*poles)
    w = sp.Matrix([sp.sqrt(p) for p in rho])
    basis = []
    krylov = w
    for _ in range(s):
        residual = krylov
        for q in basis:
            residual = cm(residual - q * (q.T * residual)[0])
        norm2 = clean((residual.T * residual)[0])
        assert positive(norm2)
        basis.append(cm(residual / sp.sqrt(norm2)))
        krylov = cm(-diagonal * krylov)
    qmat = sp.Matrix.hstack(*basis)
    same(qmat.T*qmat, sp.eye(s))
    dynamic = cm(qmat.T*diagonal*qmat)
    for i in range(s):
        for j in range(s):
            if abs(i-j) > 1:
                assert dynamic[i, j] == 0
            if abs(i-j) == 1:
                assert positive(-dynamic[i, j])
    u = cm(qmat.T[:, 0])
    assert all(positive(x) for x in u)
    same(dynamic*u, poles[0]*u)
    c1 = sp.zeros(s, 1)
    c1[0] = sp.sqrt(h)
    c2 = cm((b1+b2)*u - c1)
    coupling = c1.row_join(c2)
    assert all(nonnegative(x) for x in coupling)
    v = cm((b1+b2)*u/poles[0])
    same(dynamic*v, coupling*sp.ones(2, 1))

    has_leaf = positive(gamma)
    size = s + 2 + int(has_leaf)
    stiffness = sp.zeros(size)
    masses = [sp.Integer(0), sp.Integer(0)] + [clean(x*x) for x in v]
    if has_leaf:
        masses.append(gamma/poles[0]**2)

    def edge(i, j, value):
        value = clean(value)
        assert nonnegative(value)
        stiffness[i, i] += value
        stiffness[j, j] += value
        stiffness[i, j] -= value
        stiffness[j, i] -= value

    for i in range(s-1):
        edge(i+2, i+3, -v[i]*dynamic[i, i+1]*v[i+1])
    for i in range(s):
        edge(i+2, 0, v[i]*coupling[i, 0])
        edge(i+2, 1, v[i]*coupling[i, 1])
    if has_leaf:
        edge(size-1, 1, gamma/poles[0])
    edge(0, 1, tau)
    stiffness = cm(stiffness)
    same(stiffness*sp.ones(size, 1), sp.zeros(size, 1))
    b = sp.Matrix([b1, b2])
    slow = b*b.T + sp.diag(0, gamma)
    l2 = sp.Matrix([[1, -1], [-1, 1]])
    static_proper = slow/poles[0]
    for pole, weight in zip(poles[1:], fast_weights):
        static_proper += weight*l2/pole
    a = sp.diag(*(static_proper*sp.ones(2, 1))) + tau*l2
    z = sp.Symbol("z", positive=True)
    target = a - slow/(z+poles[0])
    for pole, weight in zip(poles[1:], fast_weights):
        target -= weight*l2/(z+pole)
    pencil = stiffness + z*sp.diag(*masses)
    actual = pencil[:2, :2] - pencil[:2, 2:]*pencil[2:, 2:].inv()*pencil[2:, :2]
    same(actual, target)
    assert size-2 == s + slow.rank() - 1
    # Only path edges, terminal2-to-path edges, terminal1-to-first-path,
    # the terminal edge, and one optional terminal2 leaf are permitted.
    for i in range(size):
        for j in range(i+1, size):
            if stiffness[i, j] == 0:
                continue
            allowed = (
                i == 1
                or (i, j) in {(0, 1), (0, 2)}
                or (2 <= i < s+1 and j == i+1)
            )
            assert allowed
    print(f"{name}: {s} poles, {size-2} positive interior masses; exact response and fan graph verified.")


def main():
    r = sp.Rational
    verify("three poles, saturated inequality", [2, 3, 5], [1, 1], [1, 2], 0, 0)
    verify("four poles, full-rank slow coefficient", [1, 2, 4, 7], [1, 2, 1], [2, 3], 2, r(1, 3))
    verify("five poles, unequal weights", [1, 2, 3, 5, 8], [r(1, 2), 1, r(3, 2), 2], [3, 2], 3, 0)
    print("All three arbitrary-pole exact checks passed.")


if __name__ == "__main__":
    main()
```


## Appendix I. A rational rank-three response requiring seven positive interior masses

### Result and scope

The conjectured nonplanar bound $N\le r(r+1)/2$, where $r$ is the dimension of a minimal symmetric proper realization, is false. The rational response below has $r=3$, has a scalar spring–mass realization with seven positive interior masses, and has no such realization with at most six positive interior masses. The impossibility allows arbitrary massless vertices and arbitrary unobservable eigenmodes.

This result does not exclude a different bound in $r$, a bound depending on the input, or a terminating general decision procedure. Section L.2 proves that every realization of this example requires crossings.

All finite calculations, including the seven exclusion certificates, are verified by the standalone file `q18_rank_three_seven_state_verify.py`. That file embeds every rational certificate and requires only Python and SymPy; it does not use numerical optimization or external data files.

### I.1. Explicit rational response

Define the rational vectors

\[
\begin{aligned}
b&=\frac1{4292}(845,208,600,780,507,676,676)^{\mathsf T},\\
a&=\frac1{4292}(-169,-182,-650,-520,169,676,676)^{\mathsf T},\\
c&=\frac1{4292}(1183,104,0,-780,-507,-338,338)^{\mathsf T}.
\end{aligned}
\tag{I.1}
\]

Thus $b^{\mathsf T}\mathbf1=1$ and $a^{\mathsf T}\mathbf1=c^{\mathsf T}\mathbf1=0$. Put

\[
F(z)=\frac{bb^{\mathsf T}}{z+1}
+\frac{(3/4)aa^{\mathsf T}}{z+6}
+\frac{(1/4)cc^{\mathsf T}}{z+2},
\qquad W(z)=\operatorname{diag}(b)-F(z).
\tag{I.2}
\]

An explicit minimal symmetric realization is

\[
\Lambda=\operatorname{diag}(1,6,2),\qquad
C=\begin{pmatrix}b^{\mathsf T}\\(\sqrt3/2)a^{\mathsf T}\\(1/2)c^{\mathsf T}\end{pmatrix}.
\tag{I.3}
\]

The three nonzero rank-one spectral coefficients occur at distinct poles, so the minimal state dimension is three. Although $C$ uses a square root, every entry of $W$ is rational over $\mathbb Q(z)$.

### I.2. A seven-mass realization

Use the seven points, in the displayed order,

\[
X=\begin{pmatrix}
-3/5&-4/5\\4/5&-3/5\\12/13&-5/13\\12/13&5/13\\
0&1\\-3/5&4/5\\-1&0
\end{pmatrix},
\quad
\mu=\frac1{332200}(35000,20625,61347,69797,20625,20625,104181)^{\mathsf T}.
\tag{I.4}
\]

Let $p_i$ be row $i$, with indices $0,\ldots,6$. The nonzero unordered conductances are:

| Edge | Conductance |
|---|---:|
| $0,1$ | $165/2416$ |
| $0,2$ | $51025/358776$ |
| $0,4$ | $1535/239184$ |
| $1,6$ | $205/2416$ |
| $2,4$ | $2951/1195920$ |
| $2,6$ | $109421/332200$ |
| $3,4$ | $17251/531520$ |
| $3,5$ | $585/4832$ |
| $3,6$ | $521937/1328800$ |
| $4,5$ | $15/4832$ |
| $4,6$ | $7049/265760$ |

All other conductances are zero. Write $H=[\mathbf1\ X]$, $M=\operatorname{diag}(\mu)$, and $L$ for this conductance Laplacian. Exact multiplication gives

\[
H^{\mathsf T}MH=\operatorname{diag}(1,3/4,1/4),
\qquad LH=MH\operatorname{diag}(0,5,1).
\tag{I.5}
\]

Create seven interior vertices of masses $\mu_i$, use the displayed conductances as their spring stiffnesses, and join interior vertex $i$ to terminal $t$ with stiffness

\[
k_{it}=\mu_i(b_t+a_tx_i+c_ty_i).
\tag{I.6}
\]

These numbers are nonnegative; omit zero springs. Give the terminals zero masses and use no direct terminal springs. Each interior vertex has total terminal spring stiffness $\mu_i$. The interior stiffness block is therefore $L+M$, while its terminal coupling is $-MH[b\ a\ c]^{\mathsf T}$. Its terminal stiffness block is $\operatorname{diag}(b)$.

Equation (I.5) gives $(L+M)H=MH\Lambda$. Since $L+M\succ0$, Schur complementation yields exactly (I.2). The interior conductance graph is connected, and every terminal has a positive incident spring, so the full graph is connected. All masses and spring stiffnesses in this construction are rational.

### I.3. Every hidden realization reduces to these seven points

Suppose $F(z)=\widehat C^{\mathsf T}(zI+K)^{-1}\widehat C$, where $K\succ0$ is symmetric with nonpositive off-diagonal entries and $\widehat C\ge0$. Comparing the three rank-one spectral coefficients gives orthonormal vectors $u,v,w$ with eigenvalues $1,6,2$, respectively, such that

\[
\widehat C=ub^{\mathsf T}+(\sqrt3/2)va^{\mathsf T}+(1/2)wc^{\mathsf T}.
\tag{I.7}
\]

Unobservable eigenvectors of any multiplicity are allowed. Since $\widehat C\mathbf1=u$, we have $u\ge0$. Discard irreducible coordinate blocks on which $\widehat C$ is zero; the restrictions of $u,v,w$ to those blocks are also zero by the spectral projection identities. On every retained block, $u>0$: the equation $Ku=u$ propagates any zero coordinate along every strictly negative off-diagonal edge.

For each retained coordinate set

\[
\widetilde\mu_i=u_i^2,
\qquad x_i=\frac{\sqrt3\,v_i}{2u_i},
\qquad y_i=\frac{w_i}{2u_i}.
\tag{I.8}
\]

Nonnegativity of (I.7) puts $(x_i,y_i)$ in the polygon

\[
P=\{(x,y):b_t+a_tx+c_ty\ge0\text{ for every }t\}
=\operatorname{conv}\{p_0,\ldots,p_6\}.
\tag{I.9}
\]

The checker verifies the latter equality by all feasible intersections of facet pairs. Boundedness also follows because the facet normals sum to zero and span the plane.

Orthonormality gives total mass one, mean zero, cross moment zero, and variances $3/4,1/4$. In particular

\[
\sum_i\widetilde\mu_i(x_i^2+y_i^2)=1.
\tag{I.10}
\]

All seven vertices in (I.4) lie on the unit circle. Every other point of their convex hull has norm strictly less than one. Thus (I.10), with strictly positive weights, forces every hidden point to be one of those seven vertices.

Set $Q=I-\operatorname{diag}(u)^{-1}K\operatorname{diag}(u)$. This is a reversible row generator with stationary weights $\widetilde\mu$; its conductances are $-u_iK_{ij}u_j\ge0$. Its coordinate drift is $Qx=-5x$, $Qy=-y$. Aggregate weights and conductances over coordinates equal to the same polygon vertex. The resulting seven weights $m_i\ge0$ and unordered conductances $d_{ij}\ge0$ must satisfy

\[
\begin{gathered}
\sum_i m_i=1,\quad\sum_i m_ix_i=\sum_i m_iy_i=
\sum_i m_ix_iy_i=0,\quad\sum_i m_ix_i^2=3/4,\\
\sum_{j\ne i}d_{ij}(p_i-p_j)=m_i(5x_i,y_i)
\quad(0\le i\le6).
\end{gathered}
\tag{I.11}
\]

These aggregate weights are unknown variables; they are not assumed equal to (I.4).

### I.4. Exact certificates force every vertex to occur

Order the unknowns in (I.11) as its seven weights followed by the twenty-one conductances in lexicographic edge order. Let $A_0z=t$ denote the resulting nineteen equations, ordering the five moment equations first and then the two drift equations at each vertex. Thus
$t=(1,0,0,0,3/4,0,\ldots,0)^{\mathsf T}$.

If vertex $k$ is absent, its weight and all incident conductances vanish. Delete those columns from $A_0$, obtaining $A_k$. The standalone checker embeds seven rational vectors $f_k\in\mathbb Q^{19}$ and verifies

\[
A_k^{\mathsf T}f_k\ge0,\qquad t^{\mathsf T}f_k=-1
\quad(k=0,\ldots,6).
\tag{I.12}
\]

Consequently $A_kz=t$, $z\ge0$, is impossible: its scalar product with $f_k$ would give $-1\ge0$. All seven vertices must therefore have positive aggregate weight in every realization. Every finite positive symmetric realization has at least seven coordinates.

Finally, any scalar spring–mass realization can have its zero-mass interior vertices eliminated. Comparing polynomial parts then supplies a positive symmetric resolvent realization of $F$, with dimension equal to the number of positive interior masses. Thus every scalar network realizing (I.2) needs at least seven positive interior masses. Combined with Section I.2, seven is the exact minimum.

The certified lower bound is $7>3(3+1)/2$. It disproves that particular proposed bound and makes no claim against larger or input-dependent computable bounds.

### I.5. Complete exact realization and exclusion certificates

Save this standalone program as `q18_rank_three_seven_state_verify.py` and run it with Python 3 and SymPy. Every rational certificate is embedded below.

```python
#!/usr/bin/env python3
"""Exact rank-three example requiring seven positive interior states.

Requires Python 3 and SymPy. No numerical optimizer or external data file is used.
Run: python q18_rank_three_seven_state_verify.py
"""
from itertools import combinations
import sympy as s

POINTS = [["-3/5","-4/5"],["4/5","-3/5"],["12/13","-5/13"],["12/13","5/13"],["0","1"],["-3/5","4/5"],["-1","0"]]
WEIGHTS = ["175/1661","75/1208","5577/30200","69797/332200","75/1208","75/1208","9471/30200"]
EDGES = [[0,1],[0,2],[0,3],[0,4],[0,5],[0,6],[1,2],[1,3],[1,4],[1,5],[1,6],[2,3],[2,4],[2,5],[2,6],[3,4],[3,5],[3,6],[4,5],[4,6],[5,6]]
CONDUCTANCES = ["165/2416","51025/358776","0","1535/239184","0","0","0","0","0","0","205/2416","0","2951/1195920","0","109421/332200","17251/531520","585/4832","521937/1328800","15/4832","7049/265760","0"]
FARKAS = [
    ["-8/3","0","41/15","0","20/9","0","0","-691/495","-2227/495","-3061/4095","-1923/455","3/65","11/65","-1/45","1/15","0","0","4/45","-2/45"],
    ["-12/5","0","64/25","0","28/15","25048/175","-93104/175","0","0","-1724/2275","-10076/2275","4/975","132/325","-4/25","4/25","-8/75","0","8/75","-8/75"],
    ["7572","0","0","0","-30292/3","-2056/3","-11756/5","-5816/15","-22172/5","0","0","-96152/195","42052/13","11992/5","7572","4376/3","51956/5","7576/15","-1756"],
    ["2516/1261","0","-2516/1261","-5658/1261","-5036/1261","0","0","96/1261","-672/1261","2592/16393","-9504/16393","0","0","1296/1261","0","0","1044/1261","504/1261","792/1261"],
    ["-36/11","0","-28/11","0","100/33","8/165","0","8/165","0","8/165","0","-9832/15015","320/91","0","0","155096/1155","3488/7","8/165","0"],
    ["69036/2419","0","0","0","-285820/7257","-57896/12095","0","-566837/689415","-1521584/137883","-307148/157235","-326700/31447","-56084/11505","1429100/31447","-195276/12095","69036/2419","0","0","78712/36285","74200/7257"],
    ["48/17","28/17","0","0","-260/51","0","0","0","0","0","0","0","0","0","0","0","0","0","0"]
]
FACETS = s.Matrix([
    [845, 208, 600, 780, 507, 676, 676],
    [-169, -182, -650, -520, 169, 676, 676],
    [1183, 104, 0, -780, -507, -338, 338],
]) / 4292


def verify():
    rat = s.Rational
    points = s.Matrix([[rat(v) for v in row] for row in POINTS])
    weights = s.Matrix([rat(v) for v in WEIGHTS])
    conductances = [rat(v) for v in CONDUCTANCES]
    n = 7
    assert EDGES == [list(edge) for edge in combinations(range(n), 2)]
    assert all(value > 0 for value in weights)
    assert all(value >= 0 for value in conductances)
    assert all(points[i, :].dot(points[i, :]) == 1 for i in range(n))
    H = s.ones(n, 1).row_join(points)
    M = s.diag(*weights)
    gram = s.diag(1, rat(3, 4), rat(1, 4))
    assert H.T * M * H == gram

    # The facets define exactly the convex polygon with these seven vertices.
    assert FACETS * s.ones(n, 1) == s.Matrix([1, 0, 0])
    assert FACETS.rank() == 3
    facet_values = H * FACETS
    assert all(value >= 0 for value in facet_values)
    normals = FACETS[1:, :].T
    offsets = FACETS[0, :].T
    assert normals.rank() == 2
    assert normals.T * s.ones(n, 1) == s.zeros(2, 1)
    vertices = set()
    for i, j in combinations(range(n), 2):
        matrix = normals[[i, j], :]
        if matrix.det() != 0:
            point = matrix.inv() * s.Matrix([-offsets[i], -offsets[j]])
            if all(value >= 0 for value in offsets + normals * point):
                vertices.add(tuple(point))
    assert vertices == {tuple(points[i, :]) for i in range(n)}

    # A connected reversible graph on all seven points realizes the drift.
    L = s.zeros(n)
    neighbors = [set() for _ in range(n)]
    for (i, j), value in zip(EDGES, conductances):
        L[i, i] += value
        L[j, j] += value
        L[i, j] -= value
        L[j, i] -= value
        if value > 0:
            neighbors[i].add(j)
            neighbors[j].add(i)
    reached = {0}
    while True:
        larger = reached | set().union(*(neighbors[i] for i in reached))
        if larger == reached:
            break
        reached = larger
    assert reached == set(range(n))
    assert L * H == M * H * s.diag(0, 5, 1)

    # Rational network: masses weights, interior springs conductances,
    # terminal spring matrix E, terminal stiffness diag(b), terminal masses 0.
    E = M * facet_values
    Lpp = L + M
    b, a, c = [FACETS[i, :].T for i in range(3)]
    Lambda = s.diag(1, 6, 2)
    assert all(value >= 0 for value in E)
    assert E.T * s.ones(n, 1) == b
    assert Lpp * s.ones(n, 1) == E * s.ones(n, 1)
    assert Lpp * H == M * H * Lambda
    assert all(sum(E[:, j]) > 0 for j in range(n))
    # Lpp is positive definite because L is a graph Laplacian and M>0.
    z = s.symbols("z")
    proper = (b*b.T/(z+1) + rat(3, 4)*a*a.T/(z+6)
              + rat(1, 4)*c*c.T/(z+2))
    assert (FACETS.T * gram * (Lambda+z*s.eye(3)).inv() * FACETS
            - proper).applyfunc(s.cancel) == s.zeros(n)
    response = s.diag(*b) - proper
    assert response.subs(z, 0).rank() == n-1
    assert (response*s.ones(n, 1) - b*z/(z+1)).applyfunc(s.cancel) == s.zeros(n, 1)

    # Every possible aggregate weight remains a variable in these LP systems.
    # Variables: seven weights, then the 21 unordered conductances.
    A = s.zeros(5 + 2*n, n + len(EDGES))
    target = s.zeros(5 + 2*n, 1)
    target[0], target[4] = 1, rat(3, 4)
    for i in range(n):
        x, y = points[i, :]
        A[:5, i] = s.Matrix([1, x, y, x*y, x*x])
        A[5+2*i:7+2*i, i] = s.Matrix([-5*x, -y])
    for column, (i, j) in enumerate(EDGES, n):
        difference = points[i, :].T - points[j, :].T
        A[5+2*i:7+2*i, column] = difference
        A[5+2*j:7+2*j, column] = -difference
    feasible = weights.col_join(s.Matrix(conductances))
    assert A*feasible == target

    # Farkas: if vertex k is absent, A_k*x=target, x>=0 is impossible.
    # Each certificate has A_k.T*y>=0 but target.T*y=-1.
    assert len(FARKAS) == n
    for omitted, certificate in enumerate(FARKAS):
        kept = [j for j in range(A.cols)
                if j != omitted and
                (j < n or omitted not in EDGES[j-n])]
        y = s.Matrix([rat(v) for v in certificate])
        assert (target.T*y)[0] == -1
        assert all(value >= 0 for value in A[:, kept].T*y)

    print("Verified a rational rank-three response with a seven-mass realization.")
    print("Verified seven exact Farkas certificates, with all aggregate weights free.")
    print("The polygon saturation proof therefore forces at least seven states.")
    print("This refutes N <= r(r+1)/2; it does not refute other computable bounds.")


if __name__ == "__main__":
    verify()
```

## Appendix J. One terminal coupling direction permits arbitrary pole count

Let $A+zD$ be the polynomial part of the input. Suppose its proper part has the sign convention of (7), with $s\ge1$ distinct simple poles $-\lambda_a<0$ and nonzero positive semidefinite coefficient matrices $R_a$. This appendix decides every input with
\[
\operatorname{rank}\left(\sum_a R_a\right)=1
\]
for every terminal count and prescribed circular order. The number of distinct poles can be arbitrarily large. This rank measures the number of terminal directions seen by the internal modes. The minimal symmetric state dimension in this case is $s$.

### J.1. Reduction to a one-pole response on the same spring graph

A realizable input must have $D$ nonnegative diagonal and $S_0:=\sum_a R_a=B^{\mathsf T}B$ entrywise nonnegative by (6)–(8). Reject if either requirement fails. A nonzero entrywise nonnegative positive semidefinite rank-one matrix has a unique nonnegative spanning vector $p$ normalized by $p^{\mathsf T}\mathbf1=1$, namely $p=S_0\mathbf1/(\mathbf1^{\mathsf T}S_0\mathbf1)$. Zero entries of $p$ are allowed. For $x\in\ker S_0$, each $x^{\mathsf T}R_a x=0$ by positivity, hence $R_a x=0$. Thus
\[
R_a=r_a pp^{\mathsf T},\qquad
r_a=\mathbf1^{\mathsf T} R_a\mathbf1>0,\qquad
f(z)=\sum_{a=1}^s\frac{r_a}{z+\lambda_a},\qquad c=f(0)>0.
\]
In particular $W(z)=A+zD-f(z)pp^{\mathsf T}$. For rational-coefficient input, $S_0$, $p$, $f$ and $c$ are rational data: $S_0$ is the leading coefficient at infinity of the strictly proper part $A+zD-W(z)$, and $f=\mathbf1^{\mathsf T}(A+zD-W)\mathbf1$. Distinct algebraic pole rates and their residues can be isolated exactly.

**Theorem.** Such a $W$ is realizable if and only if the bounded one-pole function
\[
V(t)=A-\frac{c}{1+t}pp^{\mathsf T}
\tag{J.1}
\]
is realizable with the same ordered terminals. A positive instance with $s$ finite poles admits a realization with at most $s[1+n^2(n(n-1)+1)]$ vertices.

**Necessity.** In a realization set the terminal masses aside. Let $P$ be the old positive-mass interior vertices. Eliminate the remaining interior vertices only for the calculation, obtaining a reduced static spring Laplacian $\widehat L$ on $T\cup P$. Put $H=-\widehat L_{PT}$ and $K_0=\widehat L_{PP}$. By (6)–(8), $B=M_P^{-1/2}H$ and $B^{\mathsf T}B=S_0$, so each row of $H$ lies in the span of $p^{\mathsf T}$. All entries of $H$ are nonnegative. Hence $H=d p^{\mathsf T}$ with $d=H\mathbf1\ge0$. The reduced Laplacian row sums give $K_0\mathbf1=d$ and $A\mathbf1=H^{\mathsf T}\mathbf1$. The static response satisfies $W(0)\mathbf1=0$, giving $A\mathbf1=c p$ and consequently $\sum_i d_i=c$.

On the **original embedded graph**, keep all springs and set the mass of each $i\in P$ to $d_i$, keeping zero mass everywhere else. For a terminal drive $x$, put displacement $(p^{\mathsf T}x)/(1+t)$ at every site of $P$. It solves the equations of the reduced graph because
\[
(K_0+t\operatorname{diag}d)\mathbf1=(1+t)d,
\qquad Hx=d(p^{\mathsf T}x).
\]
The same calculation works for $d_i=0$. The old massless interior vertices take their unique harmonic extension. This solves the original network equations; positive definiteness of the interior Dirichlet block gives uniqueness. The resulting terminal force is $Ax-H^{\mathsf T}\mathbf1(p^{\mathsf T}x)/(1+t)=V(t)x$. The physical spring graph and its embedding were used throughout.

### J.2. A pendant construction restores the pole spectrum

Suppose (J.1) admits a realization. Its terminal masses are zero because its polynomial part is bounded, by (6). Define
\[
g(z)=\frac{c}{f(z)}-1.
\]
The function $g$ is positive for $z>0$, since $0<f(z)<f(0)=c$. It satisfies $g(0)=0$ and has a decomposition
\[
g(z)=\alpha z+\sum_{j=1}^{s-1} b_j\frac{z}{z+\nu_j},
\qquad \alpha=\frac{c}{\sum_a r_a}>0,\quad b_j>0,\ \nu_j>0.
\tag{J.2}
\]
Indeed, $f'(z)=-\sum_a r_a/(z+\lambda_a)^2<0$ wherever $f$ is real and finite. On each bounded interval between consecutive poles, $f$ decreases from $+\infty$ to $-\infty$ and has a simple zero $-\nu_j$. These are all its zeros since the numerator has degree $s-1$. The residue of $g$ at each zero is $c/f'(-\nu_j)<0$, so choosing $b_j=-c/[\nu_j f'(-\nu_j)]$ matches that residue. The slope at infinity is $\alpha$ as displayed. The remaining constant is determined by equality at $z=0$. For $s=1$ the sum is empty.

At each interior vertex of positive mass $m$ in the one-pole realization, assign mass $m\alpha$ at the vertex itself. For each $j$ attach a separate leaf of mass $m b_j/\nu_j$ by a spring of stiffness $m b_j$. Elimination of the leaf contributes the diagonal term $m b_j z/(z+\nu_j)$ at its attachment. The full interior matrix after this elimination is exactly that of the one-pole realization at $t=g(z)$. Its response is therefore
\[
V(g(z))=A-f(z)pp^{\mathsf T}.
\]
Add $D$ at the terminals to obtain $W$. Every leaf fits in an arbitrarily small neighborhood of its attachment vertex, preserving the prescribed disk embedding. All new masses and stiffnesses are positive and are real algebraic whenever the input and the carrier parameters are real algebraic.

Appendix C decides (J.1) and returns an algebraic realization on at most $N_1=1+n^2(n(n-1)+1)$ vertices on a positive instance. The construction adds at most $s-1$ leaves per positive interior mass, yielding at most $N_1+(s-1)N_1=sN_1$ vertices. This proves both directions of the theorem and gives a terminating synthesis algorithm for the stated subclass.

### J.3. Finite samples determine a network matching a prescribed response

The following separate fact applies to all residue ranks. Let $W(z)=A+zD-\sum_{a=1}^s R_a/(z+\lambda_a)$ with $\lambda_a>0$ distinct. If **one allowed network** matches $W$ at any $2s+3$ distinct positive rational arguments $z_1,\ldots,z_{2s+3}$, it matches $W$ identically. The trial network can have arbitrarily many internal masses.

Set $p_0(x)=\prod_a(x-\lambda_a)$ and expand
\[
h(x)=\frac{p_0(x)^2}{\prod_j(x+z_j)}
=\sum_j\frac{e_j}{x+z_j}.
\]
The decay $h(x)=O(x^{-3})$ gives $\sum_j e_j=\sum_j e_j z_j=0$. Thus $\sum_j e_j W(z_j)=0$, since $h(\lambda_a)=0$. If a trial network matches the samples, its spectral form (7) gives $\sum_\mu h(\mu)R_\mu^{\rm trial}=0$. Every summand is positive semidefinite, and $h(x)>0$ for $x>0$ except at the $\lambda_a$. Every visible trial pole therefore belongs to the prescribed list. Multiplying the difference of the two responses by $\prod_a(z+\lambda_a)$ gives a polynomial matrix of degree at most $s+1$ that vanishes at all sample arguments, hence vanishes identically. This also covers $s=0$. The reduction leaves simultaneous interpolation by an unknown planar graph as an existence question.

### J.4. Four terminals with three distinct poles

Use four terminal springs of stiffnesses $1,2,3,4$, respectively, to one central vertex, and unit springs on the boundary cycle. Here $c=10$, $p=(1,2,3,4)^{\mathsf T}/10$ and $A=L_{C_4}+\operatorname{diag}(1,2,3,4)$. A central mass of $10$ realizes (J.1). Choose
\[
g(z)=z+\frac{z}{z+2}+\frac{3z}{z+5}.
\]
The construction keeps a central mass of $10$, and uses two leaves with (spring stiffness, mass) equal to $(10,5)$ and $(30,6)$. The rational function
\[
f(z)=\frac{10}{1+g(z)}=
\frac{10(z+2)(z+5)}{z^3+12z^2+28z+10}
\]
has three simple negative poles. Its denominator has opposite signs at the ends of each interval $(-12,-5)$, $(-5,-2)$, and $(-2,0)$. The terminal masses are all zero. The following exact check constructs the full three-vertex interior Dirichlet block and compares all sixteen response entries.

```python
import sympy as s

z = s.symbols("z")
spokes = s.Matrix([1, 2, 3, 4])
p = spokes / 10
cycle = s.Matrix([[2, -1, 0, -1], [-1, 2, -1, 0],
                  [0, -1, 2, -1], [-1, 0, -1, 2]])
A = cycle + s.diag(*spokes)
coupling = spokes.row_join(s.zeros(4, 2))
interior = s.Matrix([[50 + 10*z, -10, -30],
                     [-10, 10 + 5*z, 0], [-30, 0, 30 + 6*z]])
g = z + z/(z + 2) + 3*z/(z + 5)
f = s.cancel(10/(1 + g))
calculated = A - coupling * interior.inv() * coupling.T
assert (calculated - (A-f*p*p.T)).applyfunc(s.cancel) == s.zeros(4)
numerator, denominator = s.fraction(f)
assert s.gcd(numerator, denominator) == 1
assert s.Poly(denominator, z).degree() == 3
assert all(denominator.subs(z, a)*denominator.subs(z, b) < 0
           for a, b in [(-12, -5), (-5, -2), (-2, 0)])
```

## Appendix K. Dynamic circular minors and a four-terminal obstruction

Let $P=(p_1,\ldots,p_k)$ and $Q=(q_1,\ldots,q_k)$ be disjoint terminal lists encountered in cyclic order $p_1,\ldots,p_k,q_k,\ldots,q_1$. Define $f_{P,Q}(z)=(-1)^k\det W_{P,Q}(z)$, using the displayed orders to index the determinant.

**Theorem.** For every allowed disk network, $f_{P,Q}$ is a finite nonnegative linear combination of functions
\[
1,\qquad \prod_{j=1}^{d}\frac1{z+\theta_j}\quad(d\ge1,\ \theta_j>0).
\tag{K.1}
\]
The factors may depend on the summand. In particular $(-1)^a f_{P,Q}^{(a)}(z)\ge0$ for all integers $a\ge0$ and all $z\ge0$. If $f_{P,Q}$ is nonconstant, all these inequalities are strict for $z>0$. One integer $\beta$ suffices for **every** circular minor of a given network to have a convergent expansion in $y=(z+\beta)^{-1}$ near $y=0$ with nonnegative coefficients.

**Proof.** Write $S=D_{I,I}$, with empty determinant one. The Schur determinant identity gives
\[
\det W_{P,Q}=\frac{\det D_{(P,I),(Q,I)}}{\det S}.
\]
Here the same arbitrary order of $I$ is used in both lists. A permutation contributing to the numerator determines $k$ vertex-disjoint directed simple paths from $p_i$ to $q_{\sigma(i)}$, with internal vertices in $I$. Follow the selected column of row $p_i$ and continue through the selected row of each interior vertex. The remaining interior rows and columns form a permutation of the unused set. Conversely such paths and a permutation of that set determine the term. Terms using a zero edge contribute zero.

Let $U$ be the set of all interior vertices on the paths and let $d=|U|$. Identify row slot $p_i$ and column slot $q_i$ for the sign calculation. On the used slots the permutation is obtained from $\sigma$ by inserting $d$ interior slots into its cycles, so its sign is $(-1)^d\operatorname{sgn}(\sigma)$. The $d+k$ path entries are off diagonal, giving a further $(-1)^{d+k}$ and the product of their positive stiffnesses. The unused permutation contributes its own sign and sums to $\det S_{I\setminus U,I\setminus U}$. Disk planarity forces $\sigma$ to be the identity: an inversion would give two disjoint paths between alternating boundary endpoints. Consequently
\[
f_{P,Q}(z)=\sum_{\mathcal P}
\left(\prod_{e\in\mathcal P}k_e\right)
\frac{\det S_{I\setminus U,I\setminus U}}{\det S},
\tag{K.2}
\]
where the sum ranges over the disjoint path families pairing $p_i$ with $q_i$. This argument also covers direct terminal edges and an empty sum.

Order $U$ in any way and remove its vertices one at a time from the index set of $S$. For a current set $J$ and the next vertex $v$, the ratio of the new principal determinant to the old one is $(S_{J,J}^{-1})_{vv}$ by the cofactor formula. Their product is the ratio in (K.2). For $J\ne\varnothing$ let $H=L_{J,J}\succ0$; the Dirichlet spring form is positive definite on every such principal set. Diagonalize $H^{-1/2}M_JH^{-1/2}$, which is symmetric positive semidefinite. With its spectral projections $E_\tau$,
\[
(S_{J,J}^{-1})_{vv}=\sum_{\tau\ge0}
\frac{\|E_\tau H^{-1/2} e_v\|^2}{1+z\tau}.
\]
The $\tau=0$ term is constant and each $\tau>0$ term is a nonnegative multiple of $(z+1/\tau)^{-1}$. This includes all zero-mass cases. Expanding the finite products in (K.2) proves (K.1). The derivative inequalities follow by the product rule, with strict signs for every nonconstant product. Choose an integer $\beta$ larger than every $\theta_j$ used by the finitely many families. The identity $(z+\theta)^{-1}=y/(1-(\beta-\theta)y)$ proves the expansion claim. $\square$

A finite test follows for a **specified** rational $\beta$ larger than all visible pole rates of a candidate minor having only negative real poles and a constant polynomial part. Each partial fraction $(z+\lambda)^{-j}$ becomes $y^j(1-(\beta-\lambda)y)^{-j}$. For coefficient index $m$ at least the largest multiplicity, the coefficient is therefore a finite sum $\sum_\lambda p_\lambda(m)(\beta-\lambda)^m$ with real algebraic polynomial coefficients. Its eventual sign is that of the leading coefficient of the polynomial at the largest positive base having a nonzero polynomial. The onset is effective: bound the lower powers of that polynomial by half the magnitude of its leading term, then use rational upper bounds $C m^b r^m$ with $0<r<1$ for the relative contributions from the smaller bases. Such bounds decrease eventually, as certified by their successive-term ratios. Search for an index beyond which their sum is less than the remaining leading-term bound, and check the finite prefix exactly. An identically zero tail is immediate. This verifies each given shift; searching over shifts supplies a positive test for this necessary condition alone.

**Separating example.** Put unit springs on the four boundary-neighbor pairs $12,23,34,41$. Along each diagonal pair $13,24$ use a separate unit mass joined to its two endpoints by unit springs. Set the terminal masses to zero. With $u=e_1+e_3$, $v=e_2+e_4$, and $h=(z+2)^{-1}$, the two internal diagonal entries of $D$ are $z+2$, and the terminal–interior block is $-[u\ v]$. The Schur complement of this scalar network is
\[
W(z)=L_{C_4}+I_4-h(uu^{\mathsf T}+vv^{\mathsf T}).
\tag{K.3}
\]
Each fixed $\zeta>0$ has an explicit disk realization. Put $h_\zeta=(\zeta+2)^{-1}$, spring stiffness $1-h_\zeta$ on the four boundary-neighbor pairs, stiffness $4h_\zeta$ on the four spokes to one massless central vertex, and mass $h_\zeta$ on each terminal. At $z=\zeta$, eliminating the center gives $(1-h_\zeta)L_{C_4}+h_\zeta L_{K_4}+\zeta h_\zeta I_4=W(\zeta)$, since $L_{K_4}=4I_4-\mathbf1\mathbf1^{\mathsf T}$. All components obey the sign restrictions.

Nevertheless $P=(1,2)$ and $Q=(4,3)$ give
\[
f_{P,Q}(z)=\det\begin{pmatrix}-1&-h\\-h&-1\end{pmatrix}
=1-\frac{1}{(z+2)^2},
\qquad
f_{P,Q}'(z)=\frac{2}{(z+2)^3}>0 .
\]
By (K.1), no disk network realizes (K.3) for the whole function. This distinguishes a planarity obstruction even among data possessing one positive scalar network for every argument simultaneously when crossings are allowed, and a disk realization at each argument considered individually. The minor test supplies a rejection witness, not a complete criterion for Q18.

The following symbolic check verifies the two Schur complements and the derivative in this example.
```python
import sympy as s

z = s.symbols("z", positive=True)
h = 1 / (z + 2)
eye = s.eye(4)
ones = s.ones(4, 1)
u = eye[:, 0] + eye[:, 2]
v = eye[:, 1] + eye[:, 3]
B = u.row_join(v)
cycle = s.Matrix([[2, -1, 0, -1], [-1, 2, -1, 0],
                  [0, -1, 2, -1], [-1, 0, -1, 2]])
W = cycle + eye - h * (u*u.T + v*v.T)
cross = cycle + eye - B * ((2 + z)*s.eye(2)).inv() * B.T
spoke = 4*h*ones
wheel = (1-h)*cycle + (4*h + z*h)*eye - spoke*spoke.T/(16*h)
assert (cross-W).applyfunc(s.cancel) == s.zeros(4)
assert (wheel-W).applyfunc(s.cancel) == s.zeros(4)
minor = W.extract([0, 1], [3, 2]).det()
assert s.cancel(minor - (1-h**2)) == 0
assert s.cancel(s.diff(minor, z) - 2*h**3) == 0
```

## Appendix L. Arbitrary-terminal two-pole synthesis without planarity and a planar exclusion

The first theorem gives a finite realization bound when crossing restrictions are lifted for two distinct poles. The second theorem imposes a planarity test even when an unknown realization contains arbitrarily many massless vertices. Applied to Appendix I, it separates planar and unrestricted scalar synthesis.

### L.1. A finite bound for two poles and any number of terminals

**Theorem.** Suppose the rational input has exactly two distinct finite poles. If it has a connected scalar mass–spring realization with arbitrary wiring, then it has one with at most
\[
n+n(n+1)\binom{n+2}{2}
\tag{L.1}
\]
vertices, all of whose interior masses are positive. Feasibility over all such wirings is therefore decidable, with real algebraic witnesses on positive instances.

**Proof.** In any realization, elimination of massless interior vertices gives
\[
W(z)=A+zD-B^{\mathsf T}(K+zI)^{-1}B
\]
as in (6). Here \(B\ge0\), \(K\) is symmetric positive definite with nonpositive off-diagonals, \(A\) has nonpositive off-diagonals, and \(D\) is diagonal and nonnegative. Write the two poles as \(-\alpha,-\beta\), where \(0<\alpha<\beta\). Decompose \(K\) into the connected blocks of its strictly negative off-diagonal graph. Each contributing block has a nonzero input. Its visible poles are among the two given ones since its spectral coefficients are Gram matrices and a sum of positive semidefinite matrices can vanish only when every summand vanishes.

Consider a block with smallest eigenvalue \(\gamma\) and positive unit eigenvector \(u\). The smallest eigenvalue is simple by irreducibility (also for a singleton). It is visible since \(B\ge0\) and \(B\ne0\) on the block. Write \(b=B^{\mathsf T}u\ge0\). The coefficient at \(-\gamma\) is \(bb^{\mathsf T}\). A block with \(\gamma=\beta\) has no other visible pole and its proper contribution is realized by \(K'=[\beta]\), \(B'=b^{\mathsf T}\).

For a block with \(\gamma=\alpha\), define \(T=B^{\mathsf T}B\). Its coefficient at \(-\beta\) is \(T-bb^{\mathsf T}\), possibly zero. Put \(x_i=B_{i,:}^{\mathsf T}/u_i\) and \(w_i=u_i^2\). These nonnegative points and positive probabilities satisfy
\[
\sum_i w_i=1,\qquad \sum_i w_ix_i=b,\qquad
\sum_i w_ix_ix_i^{\mathsf T}=T.
\tag{L.2}
\]
Apply convex Carathéodory to the points \((x_i,x_ix_i^{\mathsf T})\) in a space of dimension \(n+n(n+1)/2\). The same two moments are obtained with positive probabilities on at most \(\binom{n+2}{2}\) of the original points. Use these probabilities and points to define \(u'_i=\sqrt{w_i}\), \(B'_{i,:}=u'_ix_i^{\mathsf T}\), and
\[
K'=\beta I-(\beta-\alpha)u'u'^{\mathsf T}.
\tag{L.3}
\]
This matrix is positive definite with nonpositive off-diagonals. Its spectral action on \(u'\) and \((u')^\perp\), together with (L.2), gives the two coefficients \(bb^{\mathsf T}\) and \(T-bb^{\mathsf T}\) exactly. This also covers a block with only the slow pole.

The pair of coefficient matrices of each block belongs to a space of dimension \(n(n+1)\). Conic Carathéodory retains at most that many blocks whose positively rescaled coefficient pairs sum to the input pair. Implement each rescaling by multiplying \(B'\) by the square root of its coefficient. Assemble the retained matrices by block direct sum for \(K'\) and vertical stacking for \(B'\). The resulting proper response is exact. This proves the bound on interior dimension.

For physical reconstruction let \(v=(K')^{-1}B'\mathbf1\). On every retained block \(v>0\) by irreducibility and the nonzero input. Give vertex \(i\) mass \(v_i^2\), use interior stiffnesses \(-v_iK'_{ij}v_j\) for \(i\ne j\), and connect it to terminal \(t\) with stiffness \(v_i B'_{it}\). Use direct terminal springs \(-A_{tu}\) for \(t\ne u\), together with terminal masses \(D\). Omit zero stiffnesses. The equation \(K'v=B'\mathbf1\) verifies the interior diagonals. The static translation identity implies \(A\mathbf1=(B')^{\mathsf T}v\), which verifies the terminal diagonals. The Schur complement gives the prescribed rational matrix. Each interior block attaches to a terminal, and \(\operatorname{rank}W(0)=n-1\) makes the full graph connected by the Schur complement rank identity.

For decision enumerate the finitely many simple graphs up to (L.1) with the prescribed terminal labels, and apply the coefficient and sign tests in Section 7 to each. Parallel springs can always be combined. This gives a terminating negative test as well as a real algebraic sample on success. The conjectured planarity of any particular witness is unnecessary for this unrestricted decision. Formula (L.3) can introduce interior connections across the original embedding, so (L.1) alone supplies no bound for Q18’s circular planar witnesses. ∎

### L.2. A planar incidence condition surviving massless elimination

**Lemma.** Let \(S\) be a subset of the terminals such that \(A_{tu}=0\) for every distinct \(t,u\in S\), where \(A\) is the constant coefficient of the polynomial part at infinity. In every circular planar realization, the bipartite graph on \(S\) and the positive interior masses, with edges \(ti\) whenever \(B_{it}>0\) in (6), embeds in the disk with the induced cyclic order on \(S\).

**Proof.** Partition the massless interior vertices into their connected components \(H\). Each grounded spring matrix \(L_{HH}\) is positive definite with irreducible nonpositive off-diagonals and hence has strictly positive inverse. Eliminating \(H\) creates a strictly negative off-diagonal entry between each pair of its distinct neighbors outside \(H\), or adds to the magnitude of an existing negative entry. Thus \(A_{tu}=0\) forbids a component adjacent to both \(t\) and \(u\). A positive reduced mass-to-terminal coupling arises exactly from a direct spring or via a single such component adjacent to both its endpoints.

For each \(t\in S\), contract into \(t\) all massless components adjacent to it, using internal edges and incident springs. The contracted connected regions for distinct members of \(S\) are disjoint. They each touch the disk boundary only at their designated terminal if other terminals and their incident edges are first omitted. Keep only the mass vertices, these marked terminals, and one edge for each required incidence. This is a planar minor with its marked terminals in the prescribed order. ∎

**Application to Appendix I.** The response (I.2) has diagonal \(A\), so take all seven terminals for \(S\). Equations (I.7)–(I.12) imply that each of the seven polygon vertex types occurs at least once. For a representative of type \(p_i=(x_i,y_i)\), its terminal coupling row is a positive multiple of \(b^{\mathsf T}+x_i a^{\mathsf T}+y_i c^{\mathsf T}\). The zero column pairs from (I.1) and (I.4), in row order, are
\[
(0,6),\ (0,1),\ (1,2),\ (2,3),\ (3,4),\ (4,5),\ (5,6).
\]
Every other entry is strictly positive. Keeping one mass per type gives a simple bipartite graph on 14 vertices with 35 edges. Every pair of its mass vertices has common terminal neighbors, and each terminal occurs, so it is connected. A simple connected bipartite planar graph on 14 vertices has at most \(2\cdot14-4=24\) edges. The incidence lemma rules out every circular planar realization of (I.2), for every terminal order, including realizations with extra masses and extra massless vertices. Section I.2 supplies a connected unrestricted realization of the same matrix.

## Appendix M. A size bound for 3-connected disks with bounded massless components

Let $n\ge3$. Suppose a realizing spring graph is 3-vertex-connected. Let $b\ge0$ be an upper bound for the number of vertices in each connected component of the induced graph on the zero-mass interior vertices. Take $b=0$ if every interior vertex has strictly positive mass. Write $s$ for the number of distinct visible poles of the response. Then its *actual number of vertices* is bounded by the following function of $n,s,b$. Put

\[
L=(3s+3)(b+1),\qquad t=L+2\binom{L}{3}+1.
\]

A valid bound is

\[
 n+\binom n3 L\,L!\,(t-1)^L. \tag{M.1}
\]

This also bounds a search for witnesses in the specified class. The proof bounds the number of positive masses used by a family of paths without any restriction on zero-mass vertices. The hypothesis on zero-mass components then bounds the total length of these paths.

### M.1. A short three-fan to every interior vertex

Let $v$ be an interior vertex. Add an auxiliary cycle through the terminals in their prescribed order, close to the disk boundary, for selecting faces only. All edges of the cycle are embedded outside the original spring graph apart from their endpoints. Choose an interior face incident with $v$ and name the vertices immediately before and after $v$ on its boundary $a,b$. They are distinct neighbors in the original graph. Indeed, the original 3-connected simple plane graph is 2-connected, and each face boundary is a cycle. Adding the terminal cycle preserves 2-connectivity. Parallel edges at terminals can create digons there, but do not affect the face sectors at $v$. Multiple original springs between the same endpoints can first be combined, choosing one original arc; loops can be discarded. The chosen three distinct vertices $S=\{a,v,b\}$ are incident with one disk face. The auxiliary edges play no role in the following electrical calculations or path searches.

By vertex Menger, the original graph has three vertex-disjoint paths from three distinct terminals to $S$ with distinct destinations. One proof adds a new source adjacent to every terminal and a new sink adjacent to each vertex of $S$. Deleting at most two original vertices leaves both neighbor sets nonempty and the surviving original graph connected. Trim each path at the last terminal visited on the way to its destination. A path ending at a terminal becomes the length-zero path there. Let $J$ be the three sources after trimming; in particular $S\cap T\subseteq J$.

Consider the $3\times3$ minor $h(z)=\det U_{S,J}(z)$ of the full Dirichlet extension matrix, using cyclic orders of the two triples. Its terms admit the identity

\[
 h(z)=\sum_{\mathcal P} \operatorname{sgn}(\pi_{\mathcal P})\left(\prod_{e\in\mathcal P} k_e\right)
 \frac{\det D_{I\setminus V(\mathcal P),I\setminus V(\mathcal P)}(z)}{\det D_{II}(z)}. \tag{M.2}
\]

Here $\mathcal P$ runs over triples of vertex-disjoint simple paths from $S$ to $J$ whose only terminal on each path is its endpoint. Common terminals of the two lists supply a forced trivial path. The permutation $\pi_{\mathcal P}$ is the induced matching with respect to the chosen orders. For the determinant identity, first expand the identity rows $U_T$ at common endpoints, keeping their cofactor signs. For the remaining sources $S'\subset I$ and terminals $J'$, set $C=-D_{I,J'}$ and let $E$ consist of the coordinate rows selecting $S'$. Border $D_{II}$ by the block column $-C$, block row $E$, and corner zero. Its determinant by Schur complementation is $\det D_{II}\,\det(E D_{II}^{-1}C)$. In the permutation expansion each border row selects its start vertex. Following the selected columns produces disjoint oriented paths to distinct border columns. A family paired in the identity order contributes positively: each path with $d$ spring edges has $d$ negative off-diagonal factors and its closed permutation cycle on the path plus border vertex has sign $(-1)^d$. Permuting the terminal ends changes the sign by the sign of their permutation. The unused interior rows and columns contribute precisely the principal determinant in (M.2). This also proves (M.2) for length-zero destinations upon restoring the forced matches.

Only matchings of one sign occur in (M.2). Take a small circle in the interior of the chosen face and join it to $a,v,b$ by disjoint face arcs. With the outer boundary circle of the disk these arcs place the path endpoints on two disjoint boundary components of an annulus. This works even if an endpoint lies on the original terminal circle: append the associated face arc to its trivial path. No arc interior meets any graph edge. Disjoint paths between the two circles preserve cyclic order, possibly with a cyclic shift, as follows by cutting the annulus along one of the paths. The three cyclic shifts all have even sign. A reversal in the initial ordering of one circle changes the common sign only. The paths guaranteed above supply at least one term.

Put $P=\{i\in I:m_i>0\}$ and $Z=I\setminus P$. For any $H\subseteq I$, expansion in the mass diagonal shows
\[
 \deg_z\det D_{HH}=|H\cap P|,\qquad
 [z^{|H\cap P|}]\det D_{HH}
 =\left(\prod_{i\in H\cap P}m_i\right)\det L_{H\cap Z,H\cap Z}>0.
\]
The highest coefficient selects the mass term at every positive-mass vertex; all remaining rows and columns give the displayed spring determinant. Principal submatrices of the positive definite Dirichlet spring block $L_{II}$ are positive definite, and the empty determinant is one. Thus the term for a family $\mathcal P$ in (M.2) is of order $z^{-d(\mathcal P)}$ at positive infinity with positive leading magnitude, where $d(\mathcal P)=|P\cap V(\mathcal P)|$. The common sign and positive leading magnitudes show $h\ne0$ and that its order of vanishing at infinity is exactly $\min_{\mathcal P}d(\mathcal P)$. Each row of $U$ has denominator dividing $q(z)=\prod_{a=1}^s(z+\lambda_a)$ by the spectral expansion after eliminating zero-mass vertices: a direction invisible at the boundary has $P_\lambda B=0$ and contributes to no positive-mass row. Every zero-mass row is a constant linear combination of the terminal and positive-mass rows by its static Dirichlet equations. Thus $h$ has denominator dividing $q^3$ and its order of vanishing at infinity is at most $3s$. Some disjoint family uses at most $3s$ positive-mass interior vertices. This last conclusion is valid even with unrestricted zero-mass components.

Every path in the family has exactly one terminal. If it uses $d_j$ positive-mass interior vertices, there are at most $d_j+1$ contiguous runs of zero-mass interior vertices, each contained in one connected component of that induced graph. The three paths together therefore use at most $b(3s+3)$ zero-mass vertices. Extend the two paths ending at $a,b$ along $av,bv$ to $v$. This gives three paths from $v$ to three distinct terminals, mutually disjoint except at $v$, using at most $L=3+3s+b(3s+3)$ vertices in total. Endpoints of the paths may include either $a$ or $b$ when they are terminals. The argument applies to every interior $v$.

### M.2. Counting vertices with short three-fans

Fix one three-fan per interior apex, and group the apices by their unordered triple $J$ of terminal endpoints. Fix one such triple. A set of at most $L$ vertices supports at most $L$ chosen apices. If the group contained more than $L\,L!\,(t-1)^L$ vertices, its collection of distinct fan vertex sets would have more than $L!\,(t-1)^L$ members. Pad each to size $L$ with fresh private elements. The sunflower lemma gives $t$ distinct sets with common pairwise intersection $C$. Private padding never belongs to $C$, and $J\subset C$. For completeness, the uniform lemma follows by induction on set size $d$. In a family without a $t$-sunflower a maximal disjoint subfamily has at most $t-1$ members. Its union has size at most $d(t-1)$ and hits every set. Sets through any given element, after stripping that element, have no $t$-sunflower and number at most $(d-1)!(t-1)^{d-1}$. Summing yields $d!(t-1)^d$, with empty-family-size case $d=0$ bounded by one.

Take one apex per chosen set. At most $L$ of those apices lie in $C$. From each remaining apex follow each of its three paths until its first vertex in $C$. These three first contacts exist because $J\subset C$, and are distinct because the paths meet only at the apex. There are at most $\binom{L}{3}$ possible unordered triples of contacts. The definition of $t$ supplies three distinct apices with the same contact triple. For each of the three, the union of its three truncated paths without their final contact vertices is connected and disjoint from $C$. These three connected sets are mutually disjoint, since different petals share only $C$. Each is adjacent to each of the three common contacts. Contracting those connected sets yields a $K_{3,3}$ minor, impossible in a planar graph. This proves the group bound, and summation over terminal triples gives (M.1).

For a rational input first apply the elementary spectral necessary tests. Enumerating the bounded graphs, checking their 3-connectivity, disk embeddings and candidate zero-mass patterns against $b$, and solving their semialgebraic component constraints terminates on this restricted witness class. A general Q18 witness can contain zero-mass components of unrestricted size or vertex cuts of size two, and can have only two terminals. No bound on the input-dependent value of $b$ needed in general follows here.

## Appendix N. Circular planar decision from terminal incidences, for any pole count

This theorem tests the coefficients of the prescribed response before searching for a graph. Whenever its hypothesis passes, it bounds **both** the massive and massless vertices in an equivalent circular planar realization. The number of poles on this class is unbounded.

### N.1. The input test and size bound

Use the necessary checks from Sections 1–2 and Appendix E. Write the proper part as \(F(z)=C^{\mathsf T}(zI+\Lambda)^{-1}C\) in minimal symmetric coordinates of dimension \(r\ge1\), and let \(P\) be the compact polytope (E.8). These data are computable over the real algebraic numbers from the negative simple poles and positive semidefinite spectral coefficients. The affine case is already decided. Let \(G_A\) have the terminals as its vertices and the pairs with \(A_{tu}<0\) as its edges, where \(A\) is the constant polynomial coefficient. Form the finite family \(\mathcal S\) of all maximal independent sets of \(G_A\) having at least three vertices.

Test the following sentence by real quantifier elimination:
\[
\forall y\in P\quad
\exists S\in\mathcal S\quad
\#\{t\in S:y^{\mathsf T}C_t>0\}\ge3.
\tag{N.1}
\]
Here the existential choice and the cardinality test are finite disjunctions over sets and triples. One may use any subfamily for which (N.1) holds. If \(P\) is empty, (E.11) already rejects the input.

**Theorem.** For every input satisfying (N.1), the circular planar decision and algebraic synthesis requested in Q18 terminate. Define
\[
N_* = \sum_{S\in\mathcal S}(2|S|-4),\qquad
k_* = n+N_*,\qquad d_* = \binom{k_*}{2}.
\tag{N.2}
\]
Whenever a circular planar realization exists, there is one with at most \(d_*^2\) springs and \(1+d_*^2\) vertices.

**Proof of the positive-mass bound.** Start with any realization. Eliminate the massless interior algebraically to identify its matrices \(K,B\). The isometry and normalization in Appendix E give a point \(y_i\in P\) for every positive interior mass \(i\), with \(B_{it}>0\) exactly when \(y_i^{\mathsf T}C_t>0\). Every such mass belongs to a block with some terminal coupling. Indeed, the static reduced Laplacian on the terminals and positive interior masses is connected, so no interior block can have zero coupling. Assign each mass to one witnessing \(S\) in (N.1).

For a particular \(S\), keep only its assigned \(N_S\) mass vertices in the planar bipartite incidence minor from Appendix L.2. There are at least \(3N_S\) edges. The simple planar bipartite bound, also valid for disconnected graphs on at least three vertices, gives at most \(2(|S|+N_S)-4\) edges. Thus \(N_S\le2|S|-4\). Adding over \(S\) bounds the actual interior positive-mass count \(N\) by \(N_*\).

### N.2. Why all massless spring regions can be compressed

Work in the original disk embedding. Mark all \(k=n+N\) terminals and positive interior masses, and temporarily set the masses to zero. Each component \(H\) of the unmarked vertices gives a static spring network \(G_H\) consisting of \(H\), its neighboring marks and the springs within or incident to \(H\). Write \(R_H\) for this set of neighboring marks.

Every \(v\in R_H\) is incident to the unbounded face of the isolated plane graph \(G_H\). For a boundary terminal this follows from the original disk. If \(v\) is an interior mass, choose its witnessing independent set \(S\). By the inverse sign argument of Appendix L.2, \(H\) can touch at most one terminal in \(S\). Of the three or more positive couplings of \(v\) to terminals in \(S\), choose \(t\) which is not a neighbor of \(H\). The positive reduced coupling supplies an original path from \(v\) to \(t\) given by a direct spring or by a path through a single massless component. That component is different from \(H\). The path therefore meets \(G_H\) only at \(v\), and from \(t\) it continues outside the disk. This proves the facial assertion for each neighbor separately.

For two or more marks in \(R_H\), the exterior face thus supplies a circular planar embedding with all these marks on its boundary. More explicitly, each marked vertex occurs once in the exterior face walk. A repeated occurrence in the face walk of a connected plane graph (apart from the repeated start/end in writing the walk linearly) would separate the incident edges into distinct components after deleting that vertex. In \(G_H-v\), the connected interior \(H\) and all other neighboring marks remain connected. A marked leaf has a single occurrence as well. Take the exterior boundary of a sufficiently thin regular neighborhood of \(G_H\), and bring it to each mark within its exterior corner in disjoint small neighborhoods. This gives a simple boundary curve through all marks in their face order with the rest of the graph inside. A one-mark region has zero static response.

By the circular planar static synthesis theorem used in Appendix C.5, the response of each region with \(b\) marks has a circular planar realization with at most \(\binom b2\) springs in its face order. The local replacements can be embedded simultaneously. In each original region choose a tree spanning its marks as leaves, using one spring at each mark and a tree in \(H\) connecting the chosen neighbors. In the disk bounded by the preceding curve, the order of these leaves along a thin neighborhood of the tree agrees with their cyclic boundary order up to reversal. Indeed, disjoint terminal branches meet the same outer face and may be extended a short distance to that boundary; taking its boundary traversal gives the same perimeter traversal around the tree. Choose the neighborhoods of the trees in the original embedding disjoint except at shared marks, tapering to a point along their selected incident springs. Each replacement fits in its tree neighborhood in the required order. Direct springs between marks can use their original arcs.

The static reduced Laplacian on the \(k\) marks is the sum of the response matrices of the separate regions, extended by zero at the other marks, and the Laplacians of the direct marked-to-mark springs. These matrices lie in the \(d=\binom k2\) dimensional space of symmetric zero-row-sum matrices. Conic Carathéodory retains and positively rescales at most \(d\) terms with the same sum. Scaling a region's spring constants scales its entire static response. The retained regions can therefore be replaced as just proved, and each uses at most \(d\) springs. The total is at most \(d^2\le d_*^2\).

The common static Laplacian on the marks is connected. All retained terms meet a mark, so the new spring graph is connected as well and has at most \(1+d_*^2\) vertices. Restore the original point masses at the marks. Eliminating the remaining massless vertices leaves exactly the same matrix pencil on all marks, so subsequent elimination of the marked interior masses gives the same \(W(z)\) for every positive \(z\). Fixed-graph real algebraic feasibility over the finite list of disk-embeddable graphs within the bound now decides the input and provides an algebraic witness when feasible. ∎

### N.3. A connected family with arbitrarily many visible poles

For every integer \(m\ge1\), take \(n=3m\) terminals partitioned into consecutive triples in their circular order. Put a unit interior mass near each triple and give it a unit spring to each of its three terminals. Join consecutive masses by a path of unit springs on the inward side of these terminal branches. This graph embeds in the disk, and its terminal masses are zero.

Here \(A=I_n\), \(K=3I_m+L_{\rm path}\), and \(B\) has the \(m\) different standard basis columns, each repeated three times. In particular \(B\) has full row rank. Every eigenvalue of \(K\) is visible, and the path tridiagonal has simple eigenvalues: the first coordinate of an eigenvector determines every other coordinate by its recurrence, and a zero first coordinate forces the eigenvector to vanish. Thus the rational response has exactly \(m\) poles.

One may take \((\Lambda,C)=(K,B)\) in (E.8). Every \(y\in P\) has \(y^{\mathsf T}B\ge0\). It has at least one positive entry since \(B\) spans the state space and \(h^{\mathsf T}y=1\). Its positive entry is repeated on a whole triple. The entire terminal set is independent in \(G_A\), so (N.1) holds. The example with \(m=3\) has nine terminals and the three rates \(3,4,6\).

## Appendix O. Exact two-terminal synthesis for a constant cross numerator

Let the input have two terminals and $s\ge1$ distinct finite poles. Perform the spectral checks of Section 2. In particular the rates $\lambda_j$ are positive, the coefficients $R_j$ are nonzero positive semidefinite matrices, and
\[
 W(z)=A+zD-F(z),\qquad
 F(z)=\sum_j\frac{R_j}{z+\lambda_j},\qquad
 q(z)=\prod_j(z+\lambda_j).
\]
Suppose $q(z) F_{12}(z)=c$ is a **nonzero constant**. This is the largest possible order of vanishing at infinity for a nonzero cross entry with this denominator. It includes cross entries with alternating residue signs at arbitrarily many poles.

**Theorem.** In this class the necessary spectral checks, $c>0$, $D$ nonnegative diagonal, $A=A^{\mathsf T}$ with $A_{12}\le0$, and $W(0)\mathbf1=0$, $\operatorname{rank}W(0)=1$, are sufficient for circular planar synthesis. The minimum number of positive interior masses is exactly $\sum_j\operatorname{rank}R_j$.

**Necessity.** Sections 1 and 2 give the matrix tests. The nonnegative resolvent of the interior spring matrix implies $F_{12}(z)\ge0$ for $z>0$; the denominator is strictly positive there. For the mass bound, each $R_j=B^{\mathsf T}P_jB$ has rank at most the dimension of its eigenspace in the positive-mass matrix (6). Those eigenspaces are mutually orthogonal. This lower bound applies even with extra zero-mass sites.

**Construction.** Put $a_j=(R_j)_{11}$, $b_j=(R_j)_{22}$, and $h_j=(R_j)_{12}=c/q'(-\lambda_j)$. Each $h_j$ is nonzero, so $a_j>0$ and $b_j\ge h_j^2/a_j$. Let $a=\sum_j a_j$. Construct the $s$-by-$s$ Jacobi matrix $K$ of Section H.3, with eigenvalues $\lambda_j$, negative adjacent entries $-k_i$, and spectral weights $a_j/a$ at its first coordinate. Empty products below are one. The endpoint cofactor gives
\[
 e_1^{\mathsf T}(zI+K)^{-1}e_s
 =\frac{\prod_{i=1}^{s-1}k_i}{q(z)}.
\]
Indeed, deleting the last row and first column leaves a triangular minor with diagonal $-k_1,\ldots,-k_{s-1}$, and the cofactor sign cancels their signs. This holds for $s=1$ as well. Use the two coupling columns
\[
 B_1=\sqrt a\,e_1,\qquad
 B_2=\frac{c}{\sqrt a\prod_i k_i}\,e_s.
\]
Both are nonnegative. The first diagonal entry of the proper response equals $F_{11}$ by its spectral weights, and the cross entry equals $F_{12}$ by the cofactor formula. At each pole the eigenspace is one-dimensional. Its coefficient matrix therefore has first diagonal entry $a_j$, cross entry $h_j$, and second diagonal entry $h_j^2/a_j$.

Set $v=K^{-1}(B_1+B_2)>0$, using connectedness of the Jacobi path and inverse positivity. Give path site $i$ mass $v_i^2$, its adjacent spring $i,i+1$ stiffness $v_i k_i v_{i+1}$, and its spring to terminal $t$ stiffness $v_i(B_t)_i$ whenever positive. The identity $Kv=B_1+B_2$ makes its interior stiffness matrix $\operatorname{diag}(v)K\operatorname{diag}(v)$. For every $j$ with $\delta_j=b_j-h_j^2/a_j>0$, attach at terminal 2 a leaf of mass $\delta_j/\lambda_j^2$ by a spring of stiffness $\delta_j/\lambda_j$. The leaf adds the missing proper coefficient $\delta_j e_2 e_2^{\mathsf T}$. Join the terminals by a spring of stiffness $-A_{12}$ if positive, and give them the masses $D$. These choices set the off-diagonal of the polynomial part. The absence of ground springs forces its constant row sums to equal $F(0)\mathbf1=A\mathbf1$, fixing its diagonal as well.

The result is a path between the terminals, an optional direct terminal spring, and leaves at terminal 2. It embeds in the disk with both terminals on its boundary. It has $s$ path masses plus one leaf for each rank-two $R_j$. This attains the lower bound. All operations use real algebraic numbers for rational input.

**Three-pole check.** Take $K$ tridiagonal with diagonal $(2,2,2)$ and adjacent entries $-1$, and use $B_1=e_1$, $B_2=2e_3$. With $x=z+2$, its determinant is $q=x^3-2x$, and its proper response is
\[
 F(z)=\frac{1}{q}\begin{pmatrix}x^2-1&2\\2&4(x^2-1)\end{pmatrix}.
\]
Here $v=(5/4,3/2,7/4)^{\mathsf T}$. The three masses are $25/16,9/4,49/16$, and the four spring stiffnesses along the terminal-to-terminal path are $5/4,15/8,21/8,7/2$. The terminal masses vanish and $A=\operatorname{diag}(5/4,7/2)$. The cross residues, ordered by increasing rate, are $1/2,-1,1/2$. The fastest cross residue is positive, and the two faster matrices do not both annihilate uniform translation. This input falls outside Sections 8.6 and 8.7.

## Appendix P. Preserving five marked spring displacements with two prescribed outer terminals

**Theorem.** Let a connected static spring network have at most five marked vertices and let two specified marks be the terminals. Its full static response on the marks has a disk realization with those two terminals on the boundary, all other marks in the interior, and at most one additional vertex. The original spring graph can have arbitrary size and wiring. Consequently, for two terminals, the existence of a scalar realization using at most three positive interior masses is decidable with no restriction on the number of massless vertices. Within this mass budget, permitting crossings gives exactly the same responses.

**Proof.** Eliminate all unmarked vertices statically. Write the resulting Laplacian as $S$, with pair stiffnesses $w_{ij}=-S_{ij}\ge0$. Select the first prescribed terminal $e$. Set aside its incident springs, leaving a weighted graph on at most four marks. For at most three remaining marks, simply draw those edges in a disk with the marks on its rim. For four marks, select as opposite pairs $ac$ and $bd$ a pairing minimizing the product of its two stiffnesses among the three pairings. Draw the rim in order $a,b,c,d$. With $C=w_{ac}w_{bd}$ we have
\[
 C\le w_{ab}w_{cd},\qquad C\le w_{ad}w_{bc}.
\]
These are precisely the circular-minor inequalities on this four-mark Laplacian in the selected order. Here is a direct realization with at most one extra vertex, including the equality cases.

If $C=0$, at most one of the two diagonals is present, so the remaining graph already fits in the rim. For $C>0$, all six weights are positive. Choose $X=w_{ab}$ and $Y=w_{ad}$. Choose positive numbers $l_a,l_b,l_c,l_d$ by
\[
 l_a=\sqrt{XY/w_{bd}},\qquad l_b=X/l_a,\qquad
 l_d=Y/l_a,\qquad l_c=w_{ac}/l_a.
\]
Then $l_al_c=w_{ac}$ and $l_bl_d=w_{bd}$. The rim products at $ab,ad$ equal their required weights, and those at $cd,bc$ are $C/X,C/Y$, respectively, within their required weights. Put a massless central vertex in the disk and give its four spokes stiffnesses $l_i\sum_j l_j$. Its Schur complement contributes $l_i l_j$ to each pair stiffness. Add the nonnegative remainder on each rim edge, omitting zeros. This yields the prescribed four-mark Laplacian.

On the opposite side of the rim on the sphere, put $e$ and draw its set-aside springs as spokes to the rim. The resulting graph has response $S$ on all the marks. The second prescribed terminal is a rim vertex. It is cofacial with $e$, including when their spoke has weight zero: draw the full outside fan to select the incident face and retain the positive spokes. Within that face a simple boundary curve can pass through the two terminals with every other vertex and edge on the graph side. Equivalently, use the complement on the sphere of a thin open lens along a face arc joining the terminals. This gives the required disk. All operations preserve real algebraicity. For rational $S$ even the spoke stiffnesses are rational: each equals $l_i^2+\sum_{j\ne i}l_i l_j$, and the displayed formulas give rational squares and pair products. The construction uses at most ten springs, since the four-mark construction uses at most six.

Restore the original masses at the marks. Static elimination of the one possible auxiliary vertex gives exactly the pencil $S+zM$ on the marks. The subsequent interior Schur complement agrees at every $z$. For the claimed decision, test the general reduced Laplacian on two terminals and zero to three positive interior masses using the finite coefficient identities of Section 7 and connectivity. On success take a real algebraic sample and apply the construction. Conversely every realization within the mass budget supplies such a reduced Laplacian. This algorithm also decides whether the spectral lower bound $r=\sum_j\operatorname{rank}R_j$ on the number of positive interior masses is attained whenever $n=2$ and $r\le3$, by searching exactly $r$ masses.

**Sharp boundary for this static argument.** Six marked vertices can carry the unit-weight $K_{3,3}$ Laplacian. It has no planar realization preserving all six marked displacements, even if none has a prescribed position. In a purported realization, each connected component of unmarked vertices contributes a strictly positive pair stiffness between every two distinct marks it touches, by the strictly positive inverse of its Dirichlet block. Its attachment marks form a clique in the given support graph. Since that graph is triangle-free, each component touches at most two marks. For each required pair choose its direct edge or a path through a component touching that pair. Different pairs use disjoint unmarked interiors. These nine paths give a subdivision of $K_{3,3}$, contradicting planarity. This distinguishes preservation of the full marked response from preservation only of the two-terminal dynamic response. It leaves open the general size bound for a marked response already known to have a planar realization.

The four-mark step uses the same product comparison as the static circular planar characterization. Earlier work on five-node re-embedding also compares determinantal signs while varying the placement of marked nodes. The explicit construction above fixes the two designated outer terminals and supplies component values for the dynamic reconstruction. [Curtis, Ingerman and Morrow](https://doi.org/10.1016/S0024-3795(98)10087-3) · [Mueller, Section 3.3](https://sites.math.washington.edu/~reu/papers/1998/mueller/mueller.pdf)

## Appendix Q. Finite-sample stability and exact realization at bounded size

Section J.3 gave a finite interpolation test on a single candidate. The following quantitative version is uniform in candidate graph size, pole count, and component values. It also controls limits in which springs or masses diverge.

**Theorem.** Let $W_*$ pass the spectral tests (7), with $s$ distinct visible rates, $W_*(0)\succeq0$ and nonnegative diagonal terminal mass. Fix any $m=2s+3$ distinct positive rational samples $z_j$. On every compact interval $J\subset(0,\infty)$ with rational endpoints there is an effectively computable constant $C_J$ such that every allowed network response $W$ satisfies
\[
 \sup_{z\in J}\|W(z)-W_*(z)\|_{\rm op}
 \le C_J\max_{1\le j\le m}\|W(z_j)-W_*(z_j)\|_{\rm op}.
 \tag{Q.1}
\]
The constant depends only on the target rates, the interval and the samples.

**Proof.** Put $k_z(u)=z/[1+(z-1)u]$ for $0\le u\le1$. Every candidate has a finite positive semidefinite matrix measure $\nu$ such that
\[
 W(z)=\int k_z(u)\,d\nu(u).
\]
Indeed the atoms at $u=1,0$ are $W(0),D$, respectively. A rate $\lambda$ gives an atom at $u=(1+\lambda)^{-1}$ of mass $R_\lambda/[\lambda(1+\lambda)]$. This recovers $W(z)=W(0)+zD+\sum_\lambda z R_\lambda/[\lambda(z+\lambda)]$. Use $\nu_*$ for the target measure. Write $u_a=(1+\lambda_a)^{-1}$ for its internal support points and put
\[
 P(u)=u(1-u)\prod_{a=1}^s(u-u_a)^2,\qquad
 Q(u)=\prod_j(1+(z_j-1)u).
\]
Then $w=P/Q\ge0$ and $\int w\,d\nu_*=0$. The $m$ sample kernels form a basis of all $H/Q$ with $\deg H\le m-1$. In fact their numerators have degree at most $m-1$ and are independent: a linear relation has zero residue at each distinct pole corresponding to $z_j\ne1$, leaving at most a constant from $z_j=1$. Thus $w=\sum c_j k_{z_j}$. If $\eta$ denotes the maximum error in (Q.1), then
\[
 0\preceq\int w\,d\nu,\qquad
 \left\|\int w\,d\nu\right\|_{\rm op}\le\eta\sum_j|c_j|.
\]

For each $z\in J$ let $H_z$ be the polynomial of degree at most $m-2$ that interpolates $Q k_z$ at $0,1$ and interpolates both its value and first derivative at each $u_a$. These $m-1$ conditions determine it uniquely by polynomial Hermite interpolation. Write $H_z/Q=\sum_j b_j(z)k_{z_j}$. The quotient $E_z=(Q k_z-H_z)/P$ has removable singularities at all interpolation nodes. More explicitly, $zQ-(1+(z-1)u)H_z$ is a polynomial divisible by $P$; after division the remaining denominator $1+(z-1)u$ is uniformly positive on $J\times[0,1]$. Thus $E_z(u)$ is continuous there. The interpolation error in the kernel is $wE_z$, vanishing on the target support. For a positive semidefinite matrix measure,
\[
 -\|E_z\|_\infty\int w\,d\nu
 \preceq\int w E_z\,d\nu
 \preceq\|E_z\|_\infty\int w\,d\nu.
\]
Combining these bounds proves (Q.1) with any uniform upper bound on $\sum_j|b_j(z)|+\|E_z\|_\infty\sum_j|c_j|$. All coefficients are real algebraic or rational functions of $z$ over the real algebraic numbers. Real quantifier elimination can find an integer upper bound on the compact domain. This proves effectiveness, also for $s=0$.

For the unit-mass control the internal support point is $1/3$. At samples $1,2,3,4,5$ and evaluation argument $z=6$, the two coefficient lists and the error quotient in the proof are
\[
 (c_j)=(-1/24,8/27,-25/36,2/3,-49/216),\quad
 (b_j)=(0,-1/4,25/16,-27/8,49/16),\quad E_6(u)=-27/[8(1+5u)].
\]
Substitution into the two rational identities verifies the coefficients. Thus a maximum sample error $\eta$ bounds the error at $6$ by $59\eta/4$, for every allowed candidate regardless of its hidden poles.

**Closure with a vertex budget.** Suppose in addition $W_*(0)\mathbf1=0$ and $\operatorname{rank} W_*(0)=n-1$. For every fixed integer $N$, there exists a disk realization of $W_*$ on at most $N$ vertices if and only if, for every $\epsilon>0$, some disk network on at most $N$ vertices matches the $m$ samples to error less than $\epsilon$. Component magnitudes need no bounds.

To prove the converse choose a sequence with sample error tending to zero. Equation (Q.1) gives convergence at every positive $z$. Combine parallel springs and pass to one fixed finite labelled topology and disk embedding along a subsequence. Pass again so each stiffness and each mass has a limit in $[0,\infty]$. At fixed terminal drive $x$ clamp all displacements to $[\min(0,\min_i x_i),\max(0,\max_i x_i)]$. This preserves the terminal values and can only decrease the spring and mass energy. Thus minimizers for Section 1 may always be taken in one compact box.

In the limiting energy each infinite spring enforces equality of its endpoints and each infinite mass enforces zero displacement at that vertex. Subject to these constraints, take the sum of the finite limiting energy terms. For each $x$ and $z>0$ the energies of the minimizing sequence are bounded by the convergence already proved. Any limit point of those minimizers satisfies the constraints and its finite energy bounds the limit inferior from below. Conversely a minimizing feasible vector exists on the compact box, and testing it in each network gives the limit superior bound since all infinite-limit terms vanish identically on it. Thus the constrained minimum is exactly $x^{\mathsf T}W_*(z)x$.

Contract the infinite-spring components, add masses there, and retain the positive finite springs between components. Bounded energy for all terminal drives prevents merging two different terminals or pinning any terminal. Disk planarity and terminal order persist by contracting a spanning tree of each such component; each meets at most one terminal. A surviving finite-spring path of total series resistance $r$ from a terminal to a pinned vertex would contribute energy at least $1/r$ under uniform unit terminal drive, for every $z>0$, by weighted Cauchy–Schwarz. This contradicts $\mathbf1^{\mathsf T}W_*(z)\mathbf1\to0$ as $z\downarrow0$. Thus all components meeting the terminals have only finite masses. Their union has response $W_*$; its static nullity counts its connected components, so the static rank hypothesis places all terminals in one component. That component is an allowed realization on at most $N$ vertices. For rational input, Section 7 supplies algebraic values on its finite topology.

Hence failure at fixed $N$ is separated from all size-$N$ sample vectors by a strictly positive distance. A rational lower bound can be found by fixed-size quantifier elimination once failure is known. For unrestricted $N$ the closedness of every bounded-size class does not establish closedness of their union or supply a computable upper bound on the size of a successful class.

### Q.2. An effective outer test when only the number of positive masses is bounded

Let $p$ be a proposed upper bound on the number of positive interior masses, and $k=n+p$. For each rational $0<\epsilon<1/2$ there is a computable edge bound $B(k,\epsilon)$ with this property: any allowed realization within that mass budget admits one allowed approximating network, with the same mass budget and at most $B(k,\epsilon)$ edges, satisfying simultaneously for **all** $z>0$
\[
 (1+\epsilon)^{-1}W(z)\preceq W_{\epsilon}(z)
 \preceq(1-\epsilon)^{-1}W(z).
 \tag{Q.2}
\]
No face condition on the positive-mass vertices is required.

Mark the terminals and the positive interior masses of the original graph. Ignore the masses temporarily. Let $S$ be the static Schur complement on those marks. For any zero-sum demand $b$ on the marks, the minimum flow energy is $b^{\mathsf T}S^+b$. Apply the spectral subspace sparsification theorem of Li and Schild to the marked zero-sum demand space, of dimension $d\le k-1$. It yields a connected reweighted minor for which all these energies lie between $1-\epsilon$ and $1+\epsilon$ times their original values. The demand on a contracted vertex is the sum on its preimage. A contraction can never put two marks in one vertex of the resulting minor: their unit difference demand would have zero energy after contraction and strictly positive energy before. The construction uses an initially connected graph and contracts spanning-tree edges while deleting only permitted nontree edges. Thus the minor retains distinct marks, disk planarity, and the order of the boundary marks. For $d\ge2$, Algorithm 1 and the choice $\rho=2$ in Section 3.1 give a stopping threshold $40000d\log(d)/\epsilon^2$; the looser integer bound $B(k,\epsilon)=\lceil 10^6 k^2/\epsilon^2\rceil$ suffices. In dimension one a single spring realizes the two-mark static response exactly. [Li and Schild, Definition 1.1, Theorem 1.2 and Section 3.1](https://arxiv.org/pdf/1810.03224)

Write $S_\epsilon$ for the marked response of this minor. On the orthogonal complement of the constants, inversion of the energy inequalities gives $S/(1+\epsilon)\preceq S_\epsilon\preceq S/(1-\epsilon)$. Both matrices kill the constants, so the inequalities hold on the full marked space. Restore each marked mass at its image. Adding the same nonnegative diagonal form $zM$ preserves the two multiplicative bounds. Minimizing each energy over the marked interior displacements gives (Q.2).

In particular, for fixed $p$ one can **semidecide being outside the closure** of all sample vectors attainable with at most $p$ positive interior masses and arbitrarily many massless vertices. Use the $m$ samples above and choose a rational $H\ge1+\max_j\|W_*(z_j)\|_{\rm op}$. For $\epsilon=2^{-h}$, $h=2,3,\ldots$, test by real quantifier elimination whether a disk network with at most $p$ positive interior masses and at most $B(k,\epsilon)$ edges has maximum sample error at most $4\epsilon H$. Reject upon the first infeasible test. If the target belongs to the closure, choose a trial with sample error less than $\epsilon H$. Its sample norms are at most $(1+\epsilon)H$, and (Q.2) adds error at most $\epsilon(1+\epsilon)H/(1-\epsilon)$. The finite test therefore succeeds. Conversely success for every $h$ supplies trial vectors converging to the target. A point outside the closure therefore fails some finite test. This combines with positive graph enumeration to decide fixed-mass-budget inputs under the promise that they are either realizable or outside that closure. On inputs in the closure, exact finite realization is the remaining issue. The edge bound here grows with the requested precision. This isolates a possible route to exact synthesis: a computable bound on the positive-mass budget for each realizable input, together with a proof that rational targets in the corresponding sample closure have finite realizations within that budget, would suffice. One would run graph enumeration and the finite outer tests in parallel. Neither of those two hypotheses has been established in general.

## Appendix R. Exact thinning of masses while retaining a disk embedding

A Schur complement on all positive masses may contain crossings in its usual graph drawing. Nevertheless, a particular operation on that dense matrix has an implementation on the original disk graph. It permits an exact bound on the number of positive masses when their interaction matrix has low rank after choosing its diagonal.

**Static identity.** Mark vertices $V_0$ in a connected spring network and write $S$ for the static response on the marks. Choose values $h_i\ge0$ at the marks, at least one positive, and extend $h$ harmonically to the unmarked vertices. Give each spring $ij$ the new stiffness $k_{ij}h_i h_j$, retaining positive springs and the marks with positive $h$. The static response between two distinct retained marks is
\[
 S'_{ij}=h_i h_j S_{ij}. \tag{R.1}
\]
For an unmarked component with at least one positive neighboring mark, inverse positivity gives $h>0$ throughout the component. With $H=\operatorname{diag}(h)$ the new Laplacian before isolating zero vertices is
$HLH-\operatorname{diag}(h_i(Lh)_i)$. The diagonal correction vanishes at every unmarked vertex. Schur complementation at the unmarked component therefore gives the stated off-diagonal factors, also for zero-weight incident arcs. A component all of whose neighboring marks have zero value contributes to no retained pair. Direct marked-to-mark springs obey the same rule. This proves (R.1); the new diagonal entries are fixed by the zero row sums. Every spring in the construction follows an original arc.

**Thinning theorem.** Let the target's proper symmetric realization have dimension $r=\sum_\lambda\operatorname{rank}R_\lambda>0$, and let $b=\operatorname{rank}\sum_\lambda R_\lambda$. In a given planar realization form the reduced static Laplacian $S$ on the terminals and the positive interior masses. Suppose the symmetric off-diagonal array $c_{ij}=-S_{ij}$ between distinct positive interior masses admits a real matrix completion $C$ of rank $t$ by choosing its diagonal entries. Then the same response has a circular planar realization with at most
\[
                         r(t+b)
\]
positive interior masses. The original spring graph supplies the embedding. If it has no massless interior vertices, the new realization has at most $n+r(t+b)$ vertices in total.

**Proof.** Let $E_{ti}=-S_{ti}\ge0$ denote the terminal coupling and let $U_i(z)$ be the original displacement row of positive site $i$ under the terminal drives. From the spectral expansion of (6) the positive-site transfer matrix factors as
\[
 U(z)=H F(z),\qquad H\in\mathbb R^{N\times r}.
\]
Indeed choose a basis of the span of the columns of all spectral projections $P_\lambda B$; the summands are orthogonal across distinct rates and their ranks are $\operatorname{rank}R_\lambda$. Apply the inverse mass square root to this basis to obtain $H$. In particular $\mathbf1_N=H F(0)\mathbf1_n$ by static uniform displacement. Mass scaling is invertible, so $\operatorname{rank}E=\operatorname{rank}B=b$.

Let $d$ be the dimension of the combined row spaces of $C$ and $E$, and choose a basis with values $a_{vi}$ at vertex $i$ ($1\le v\le d$). To each mass assign the vector with coordinates $a_{vi}H_{i\ell}$, $1\le\ell\le r$. Conic Carathéodory represents the sum of these vectors using at most $dr$ original indices with nonnegative coefficients $h_i$; put $h_i=0$ elsewhere. Thus for every row $g$ of $C$ or $E$,
\[
 \sum_i(h_i-1)g_i U_i(z)=0,\qquad \sum_i(h_i-1)g_i=0. \tag{R.2}
\]
The first identity follows by multiplication by $F(z)$. The second follows by taking uniform drive at $z=0$.

Give every terminal $h=1$ and apply (R.1) to all springs. Give retained interior site $i$ mass $h_i m_i$, and keep the terminal masses. On the reduced graph the new positive couplings are $h_i h_j c_{ij}$ between retained masses and $h_i E_{ti}$ to terminals. For each retained site $i$, its new force equation evaluated on the old rows $U$ differs from $h_i$ times its old equation by
\[
 h_i\sum_j(h_j-1)C_{ij}(U_i-U_j).
\]
This is zero by (R.2); the chosen diagonal of $C$ has no effect on this expression. At a terminal $t$ the force difference is $\sum_i(h_i-1)E_{ti}(e_t^{\mathsf T}-U_i)$, again zero by (R.2). Thus the response agrees for every $z>0$. No terminal-free connected component can contain a retained positive mass: the original rows under uniform drive are strictly positive, whereas the homogeneous energy equations on such a component with positive mass have only the zero solution. Components devoid of both masses and terminals make no contribution. The common static response has rank $n-1$, so the terminals are connected. Since $d\le t+b$, the asserted bound follows. The theorem requires neither a sign condition on the diagonal completion nor planarity of its matrix factorization.

**Example.** Use one massless hub and $\ell$ sites for each of two terminals. Each site has mass $1/\ell$ and two springs of stiffness $1/\ell$, one to its terminal and one to the hub. The two families of parallel two-edge paths fit in disjoint regions at the hub. After eliminating the hub all distinct mass pairs have conductance $1/(2\ell^2)$, which admits a rank-one completion. Choose one site per family with $h_i=\ell$ and zero at every other site. The original rows agree within each family by symmetry, so (R.2) holds; the harmonic value at the hub is one. The new network is a path with four unit springs, two unit interior masses, and a massless midpoint. In both networks the normalized interior matrix has rates $1$ on the uniform mode and $2$ on its orthogonal complement, and the response is
\[
 I_2-\frac{\mathbf1\mathbf1^{\mathsf T}}{2(z+1)}
     -\frac{\left(\begin{smallmatrix}1&-1\\-1&1\end{smallmatrix}\right)}{2(z+2)}.
\]

The completion rank $t$ is a hypothesis on a realization. The input bounds $r$ and $b$ directly. A bound on $t$ for some planar realization of every realizable input has yet to be established. Even with a bound on the positive masses, exact compression of arbitrary massless regions is a separate obligation as described in Appendix Q.

### R.1. A fixed input for which thinning with the original displacement rows needs linearly many sites

In the planar family (9.6.1), every diagonal completion of the inter-mass couplings has rank at least $N-1$. Indeed its tridiagonal off-diagonal entries on the path are nonzero. The minor in rows $1,\ldots,N-1$ and columns $2,\ldots,N$ is triangular with nonzero diagonal. Thus the completion rank of an arbitrary realizing graph cannot be bounded from its response, even for the single fixed response (9.6.4).

There is a stronger obstruction which allows arbitrary positive reweighting. Choose any subgraph of (9.6.1) by retaining mass sites and original edges, with the two terminals fixed. Suppose all retained sites have positive mass and keep their original transfer rows (9.6.5). If the reweighted graph realizes (9.6.4), the number $k$ of retained sites satisfies
\[
                         k\ \ge\ 1+\sqrt{(N^2-1)/3}.
\]
To see this, write $x_i=(i-(N+1)/2)/\sqrt{N^2-1}$ on the original sites. At a retained site let $a_i,b_i$ be its two new terminal stiffnesses, zero for an absent spring, $m_i$ its new mass, and $L'$ the reweighted Laplacian of the retained interior path edges. A uniform terminal drive gives the common response $1/(z+1)$ at every site. Its site equation forces $a_i+b_i=m_i$. The difference drive $(1,-1)$ gives $2x_i/(z+2)$ at that site. Equating coefficients of $z$ and then constant terms in the site equations yields
\[
                  a_i-b_i=2m_ix_i,\qquad (L'x)_i=m_ix_i .
\]
Every connected interior component therefore has mass-weighted mean $x$ equal to zero. An interior component is an interval of consecutive original sites; unless it consists of the single site with $x_i=0$, its interval must contain both a negative and a positive coordinate. Two disjoint intervals cannot do this, and a singleton at zero cannot coexist with an interval containing both signs. Hence, provided the target has nonzero difference residue, the retained sites form one interval.

Comparing the uniform-drive proper coefficient at rate $1$ with (9.6.4) gives $\sum_i m_i=1$. Comparing the difference-drive coefficient at rate $2$ gives $4\sum_i m_ix_i^2=1/3$. A probability measure of mean zero supported in $[l,u]$ has variance at most $(u-l)^2/4$: integrate $(x-l)(u-x)\ge0$ and use $-lu\le(u-l)^2/4$. Here $u-l=(k-1)/\sqrt{N^2-1}$, proving the bound. In particular even choosing weights without the restrictions of (R.1) cannot make profile-preserving subgraph selection an input-bounded synthesis method. Section 9.6 already gives a two-mass realization of this same input when the transfer rows may change.

## Appendix S. Exact synthesis from the support and pole coefficients of terminal pairs

This gives a decision from the input alone for arbitrarily many terminals and poles. It applies when no three terminals interact pairwise through the proper part and the individual cross entries satisfy the spectral conditions below. It also gives necessary tests for all inputs with that triangle-free support.

Write $F=A+zD-W=\sum_{j=1}^s R_j/(z+\lambda_j)$ with the rates increasing. Require the basic spectral form, symmetric $A$ with nonpositive off-diagonal, diagonal $D\ge0$, and $W(0)\mathbf1=0$, $\operatorname{rank}W(0)=n-1$. Form the simple graph $G$ on the ordered terminals with edge $tu$ when $F_{tu}$ is not identically zero. Equivalently, $(R_j)_{tu}\ne0$ for at least one $j$. For the theorem suppose $G$ is triangle-free. The following three tests are necessary.

1. No two edges of $G$ have alternating endpoints in the specified cyclic order.
2. Let $L_A$ have off-diagonals $A_{tu}$ and diagonal chosen for zero row sums. It must be a circular planar static response, allowing disconnected networks. No pair with $A_{tu}<0$ may alternate with an edge of $G$.
3. For each $j$, the matrix $M_j$ with diagonal $(R_j)_{tt}$ and off-diagonal $-|(R_j)_{tu}|$ must be positive semidefinite.

For an edge $e=tu$ put $c_j=(R_j)_{tu}$. The three tests and the basic requirements are also **sufficient** if each edge satisfies at least one of the following computable conditions, which may vary from edge to edge.
\[
\begin{split}
 &\sum_{j=1}^h c_j\ge0\quad(1\le h\le s); \tag{S.1}\\
 &F_{tu}(z)\prod_{j:c_j\ne0}(z+\lambda_j)
       \text{ is a positive constant}. \tag{S.2}
\end{split}
\]
In particular this decides **every** triangle-free input for which each edge's sequence of nonzero cross coefficients changes sign at most once, including all triangle-free inputs with two distinct poles. In this last formulation there is no promise that the first sign or total is positive. The proof supplies the rejection when either necessary sign fails.

**Why the terminal pairs are forced.** Delete the terminals from a realizing graph. A connected component of the remaining graph attaches to a set $T_C$ of terminals and contributes its own response on $T_C$, with zero terminal masses. If it contains a positive mass, its proper entry is strictly positive at every $z>0$ for each pair of distinct terminals in $T_C$. To verify this, eliminate its massless vertices with the terminals and positive masses marked. The graph on its positive masses is connected, since paths inside the original component break up into positive mass sites separated by massless runs. Every attachment terminal couples to some positive mass by following a path until its first such site. Thus the proper entry is a product of two nonzero nonnegative coupling vectors with a strictly positive interior resolvent between them. A massless component has zero proper part. Proper entries from different components cannot cancel at positive $z$. Consequently each massive component's attachment set is a clique of $G$, and every edge of $G$ is supplied by one of these components. Triangle-freeness forces each massive component to have one or two attachment terminals.

Choose in one supplying component for each edge a simple path between its two terminals. Different chosen paths have disjoint interiors; two alternating pairs could not have such paths in the disk. This proves test 1. Each purely static component has a static response supported on its attachment set. Every two distinct attachments have strictly negative cross entry by inverse positivity. It cannot attach to alternating endpoints across a chosen path, by the same disk separation. Direct terminal springs obey the same condition. The constant off-diagonal contribution of a massive two-terminal component is nonpositive and confined to its own pair. Moreover $L_A$ satisfies the static circular minor conditions: each circular minor uses disjoint terminal lists, so its entries are the limits of the corresponding entries of $W(z)$ as $z\to+\infty$. These signed minors are nonnegative by Appendix K. With symmetry and zero row sums this gives a circular planar realization of $L_A$ by the static theorem (isolated terminals are allowed). This proves test 2. [Curtis, Ingerman and Morrow](https://doi.org/10.1016/S0024-3795%2897%2910087-3)

At every rate the spectral coefficient of each component is positive semidefinite, supported on a single terminal or one edge. Each $2\times2$ block remains positive semidefinite when its cross entries become minus their absolute values. For the necessity of test 3, first sum all contributions on the same edge into one positive semidefinite block at that rate, then change its cross signs. The resulting blocks and the singleton terms sum to $M_j$.

**How to allocate the diagonal residues.** Conversely test 3 gives a decomposition of each $R_j$ into positive semidefinite blocks on edges and nonnegative diagonal remainders. Here is the construction, including singular matrices. On each connected block of the nonzero off-diagonals of $M_j$, choose a strictly positive vector $d$ with $M_jd\ge0$. One may take a lowest-eigenvalue eigenvector of that block: subtract the block from a sufficiently large scalar identity and use irreducible nonnegative Perron theory. The eigenvalue of $M_j$ is nonnegative by test 3. On singleton blocks take $d_t=1$. For each $c=(R_j)_{tu}\ne0$, assign at $(t,u)$ the diagonals $|c|d_u/d_t$ and $|c|d_t/d_u$, with cross entry $c$. This is a positive rank-one block. The unassigned diagonal at $t$ is $(M_j d)_t/d_t\ge0$. These computations can use algebraic numbers for algebraic inputs. This is the factor-width-two decomposition in the present sign convention. [Boman, Chen, Parekh and Toledo](https://www.cs.tau.ac.il/research/doron.chen/Pubs/factorwidth.pdf)

**Realizing the assigned pair response.** Prescribe zero constant off-diagonal in the high-frequency polynomial part of each pair module, zero terminal masses, and set its constant diagonals by the static row-sum identity. For an edge satisfying (S.1), process the rates in increasing order. Whenever $c_j<0$, split its magnitude among still unused positive cross coefficients at earlier rates. The prefix inequalities guarantee enough is available. Split each participating $2\times2$ block proportionally to the magnitude allocated from it, so that every piece is positive semidefinite. A matched amount $a>0$ now gives a piece at a slow and a fast rate with cross entries $a,-a$. Its two coefficients satisfy Appendix D with zero constant off-diagonal: its static conductance is $a(1/\lambda_{\rm slow}-1/\lambda_{\rm fast})>0$. Each unused positive piece gives a one-pole rank-one coefficient with positive cross entry and has a single-mass realization by Section G.1. These pieces can be placed in parallel between the ends of the edge. For an edge satisfying (S.2), use just the rates with nonzero cross entry. Appendix O applied to its assigned blocks gives the pair module with zero constant off-diagonal; its static conductance $F_{tu}(0)$ is positive. Each leftover singleton coefficient $a>0$ at terminal $t$ and rate $\lambda$ is realized by a leaf of mass $a/\lambda^2$ and spring $a/\lambda$. Its proper coefficient is $a$, and its static response vanishes.

If an edge's nonzero signs change at most once, a negative first nonzero coefficient is impossible: the nonnegative kernel $(B^{\mathsf T}e^{-tK}B)_{tu}$ has the sign of that first coefficient at large $t$. A negative total is impossible by its value at $t=0$. If both checks pass, a one-change sequence starts positive and any decreasing portion of its cumulative sums ends at their nonnegative final value. Thus (S.1) holds. This also permits unrestricted numbers of diagonal-only poles at either end of each edge.

**Fitting the static network among the pair modules.** It remains to justify that one disk can contain everything simultaneously. For $n\ge3$ draw the terminals on a convex polygon, with the edges of $G$ as noncrossing chords or boundary sides. Its internal chords cut the polygon into convex faces. Take a circular planar realization of $L_A$ from test 2. Split it at all terminals into its interior components with their attachment springs, and individual direct terminal springs. Each component's attachment set is a clique of the negative off-diagonal support of $L_A$, by the strict inverse sign. No pair of its attachments alternates with any dividing chord, by test 2. Therefore all its attachments belong to a common closed face: their convex hull has no dividing chord passing through its relative interior transversely (a chord with attachments strictly on both sides would separate such a pair). A set on just one dividing chord can use either adjacent face. The same reasoning assigns every direct spring to a face. Ignore components attached at a single terminal since their static contribution vanishes.

For each face, the union of its assigned components and edges is already a disk graph in the original static drawing with its attachment terminals in their original cyclic order. It admits a drawing in the new face with those same terminals and order, by a disk homeomorphism. One can first shrink the drawing into the disk except for the attachment terminals: unused boundary points impose no constraints. Leave narrow strips along the chord edges for their two-terminal modules by drawing each face network in a slightly smaller disk touching the face corners at its attachment terminals only. A pair module fits in such a strip, also on a boundary side by using its inward collar. The strips and face networks have disjoint interiors, and at shared terminal ends their sectors can be chosen disjoint. Singleton leaves fit in the remaining local sectors. For $n=2$ the static part is at most one spring drawn alongside the sole pair module. Thus all springs and all masses can be placed together with the given order, meeting the outer boundary only at the terminals.

Finally add the prescribed terminal masses $D$. The modules realize exactly the proper coefficients $R_j$; their constant off-diagonals are zero, and the static part contributes precisely the off-diagonals of $A$. Since both target and construction have $W(0)\mathbf1=0$, the constant diagonal entries also agree. Every component touches a terminal, and $\operatorname{rank}W(0)=n-1$ forces connectivity. All tests terminate. For algebraic synthesis of the static part one may test the bounded circular planar graphs with at most $\binom n2$ springs by real quantifier elimination. The remaining module constructions are algebraic. The proof yields an input-computed total size bound even if an available witness originally used arbitrarily many massless regions.

**Separating checks.** With four terminals in order, use dynamic pairs $12,13,34$. On $12$ and $34$ use the unit-mass control. On $13$ use two parallel two-site paths, with unit masses and equal endpoint springs $a$ on each path, and middle spring $k$. Take $(a,k)=(1,1/2),(3,1)$. At rates $1,2,3,5$ this pair has cross coefficients $1/2,-1/2,9/2,-9/2$, respectively. Indeed such a path has normalized interior matrix $aI+kL_2$ and coupling $aI$. All edges pass (S.1), and the three strips give one disk realization. Adding a unit static spring $24$ to the target preserves the proper coefficients, the static circular planarity of $L_A$ by itself, and connectedness. It fails test 2 because $24$ alternates with the forced dynamic pair $13$. Hence no equivalent disk realization exists, even with arbitrary additional vertices.

For a separate check on test 3, let $H$ be the adjacency matrix of the four-cycle $12,23,34,41$, and $H'$ the same symmetric matrix with the sign on $41$ changed. Use rates $1,2$, coefficients $R_1=4I+H$, $R_2=3I/2+H'$, terminal masses zero and $A=\operatorname{diag}((R_1+R_2/2)\mathbf1)$. Both residues are positive definite: the norm of $H$ is $2$, and $(H')^2=2I$. The static pair conductances on the cycle are $3/2,3/2,3/2,1/2$, respectively, so the response satisfies the static rank and translation tests. The edges do not alternate, $L_A=0$, and all pair prefix sums are nonnegative. However $M_2=3I/2-H$ has eigenvalue $-1/2$ on the constants. Thus no scalar realization exists even with crossings permitted. The obstruction uses the shared diagonal residue budget at a pole.

For a complete graph of proper terminal interactions a single massive component may attach to every terminal. The pair decomposition used here then need not exist. Even for a single pair, (S.1) and (S.2) leave general mixed-sign cross functions untreated.

## Appendix T. Crossing terminal pairs must share a slow mode

This necessary test applies to arbitrary terminal and pole counts, including dense proper responses. It distinguishes planarity even among inputs with a single positive scalar realization and with every signed dynamic circular minor in the positive product class (K.1).

Use $G$ from Appendix S. For each edge $e=tu$ write $\gamma_e=\min\{\lambda_j:(R_j)_{tu}\ne0\}$. Make an auxiliary graph whose vertices are the edges of $G$, joining two when their four distinct endpoints alternate around the boundary. Let $E_0$ be a connected component of this auxiliary graph containing at least one crossing, and let $T_0$ be the endpoints of its edges.

**Theorem.** In every allowed realization there is one terminal-deleted component containing positive mass that supplies every edge of $E_0$, exclusively. It touches every terminal in $T_0$. In particular $T_0$ is a clique in $G$. Every pair $tu$ of nonconsecutive members of $T_0$ in their induced cyclic order also has this component as its exclusive supplier. All these exclusive pairs and all edges of $E_0$ have one common first cross rate $\gamma_e=\gamma$. There is a vector $b\in\mathbb R^n_{\ge0}$, strictly positive on $T_0$, such that
\[
   R_\gamma-bb^{\mathsf T}\succeq0,\qquad
   (R_\gamma)_{tu}=b_t b_u
   \quad\text{on each of these exclusive pairs}. \tag{T.1}
\]
The vector is zero outside the actual attachment set of that component. The clique, common-rate and existence tests in (T.1) use only the input.

**Proof.** Every massive terminal-deleted component supplies exactly the clique on its attachment terminals by the positive resolvent argument of Appendix S. Take two alternating edges and choose any supplying component for each. If the components differed, paths joining each pair through its chosen component would be internally disjoint, impossible for alternating boundary endpoints. As the choices were arbitrary, each pair has a unique supplier and the two suppliers coincide. Propagate this equality along the connected component $E_0$. Any chord between nonconsecutive points of $T_0$ has members of $T_0$ strictly on each side. Join one on each side by a path in the forced component. Any other component supplying the chord would have a disjoint crossing path, again impossible.

After massless elimination within the forced component, its normalized Dirichlet matrix $K$ is irreducible, symmetric and positive definite, with nonpositive off-diagonals. Its smallest eigenvalue $\gamma$ is simple with a strictly positive unit eigenvector $u$; this follows by applying Perron theory to a sufficiently large scalar identity minus $K$. Let $B$ be its nonnegative terminal coupling, extended by zero at missing terminals. Then $b=B^{\mathsf T}u$ is strictly positive at every attachment terminal. The first coefficient of its proper response is exactly $bb^{\mathsf T}$. On exclusive pairs no other component contributes at any rate. At $\gamma$ all other components contribute positive semidefinite matrices. This proves all claims.

When $G$ is complete and $n\ge4$, all polygon diagonals have the same exclusive supplier. Indeed the chords joining the neighbors of each vertex cross those indexed by neighboring vertices (for $n=4$ there are just two distinct chords). Every other diagonal with endpoint $i$ crosses the chord joining the neighbors of $i$. Thus the crossing graph on polygon diagonals is connected. The forced component meets every terminal. Every other massive component attaches to at most one terminal or to a consecutive pair, since any set of three terminals contains two nonconsecutive ones for $n\ge4$. For $n\ge6$ the product equations (T.1) can impose algebraic relations on the first coefficients even when all first rates agree.

**Example passing every dynamic circular minor.** Take four terminals in cyclic order, zero terminal masses, and $h_j(z)=1/(z+j)$ for $j=1,2$. On each cyclic-neighbor pair use both rates, on pair $13$ use only rate $1$, and on pair $24$ only rate $2$. For each stipulated pair $tu$ and rate $j$ use one separate mass $4/j^2$ joined to $t,u$ by two springs of stiffness $2/j$. Its proper response is $h_j(e_t+e_u)(e_t+e_u)^{\mathsf T}$ and its constant term is $2/j$ on the two corresponding diagonal entries. Adding the pair modules gives one connected scalar network, with rational positive parameters, when crossings are permitted. It satisfies all conditions necessary for unrestricted positive scalar realization.

The negatives of the off-diagonal entries of $W$ are $h_1+h_2$ on the rim, $h_1$ on $13$, and $h_2$ on $24$. Up to cyclic order and transposition both two-by-two signed circular minors are
\[
                  (h_1+h_2)^2-h_1h_2
                        =h_1^2+h_1h_2+h_2^2 .
\]
These and all order-one signed circular minors already have the positive product representations of Appendix K. Nevertheless $\gamma_{13}=1$ and $\gamma_{24}=2$, contradicting the forced common slow rate. No disk network realizes this response. In particular even the full product condition on all dynamic circular minors, combined with exact unrestricted scalar synthesis, is insufficient.

There is also a same-rate example where the product equations themselves obstruct synthesis. Use six terminals and one separate unit mass joined by unit springs to each pair, with one such mass on every unordered pair except that pair $14$ has two. Every first cross rate is $2$. The coefficients on $14,25,15,24$, all polygon diagonals, are $2,1,1,1$ respectively. Equation (T.1) would give $R_{14}R_{25}=R_{15}R_{24}$ at that rate, whereas the two products are $2$ and $1$. Thus this connected unrestricted realization also has no circular planar equivalent. No completeness assertion for the crossing test is needed in either example.

## Appendix U. Synthesis from the zeros of a terminal cross response

For two terminals use the basic checks preceding Appendix S. Discard diagonal-only rates temporarily: if $c_j=(R_j)_{12}=0$, its diagonal entries can be supplied by independent one-terminal leaves as in Appendix S. Write the remaining proper cross entry in reduced form
\[
              f(z)=F_{12}(z)=p(z)/q(z),\qquad
              q(z)=\prod_{i=1}^k(z+\lambda_i),
              \quad 0<\lambda_1<\cdots<\lambda_k .
\]
The rates in this appendix are relabelled after discarding diagonal-only rates. If $f=0$, all residues are diagonal and the leaves, terminal masses and direct spring $-A_{12}$ suffice under the basic checks.

**Exact numerator class.** For $f\ne0$ of numerator degree at most one, synthesis is possible if and only if the basic checks hold, the leading coefficient of $p$ is positive, and the cross coefficient at the slowest remaining rate is positive. There can be arbitrarily many poles. In this class at most $4s$ positive interior masses suffice, where $s$ counts all original visible rates. In particular, this decides every two-terminal three-pole input with $(\sum_j R_j)_{12}=0$: its cross entry vanishes to order at least two at infinity and its reduced numerator has degree at most one.

More generally suppose that every zero of $p$ is real, writing it as $-u$. The same criterion is sufficient if every $u$ lies either in a gap $(\lambda_i,\lambda_{i+1})$ or above $\lambda_k$, and no finite gap contains more than one zero counted with multiplicity. There may be arbitrarily many zeros above $\lambda_k$. For every realizable input with $f\ne0$, regardless of its numerator, the leading coefficient must be positive since $f(z)>0$ for $z>0$, and the first nonzero cross coefficient must be positive since the nonnegative time kernel is asymptotic to that coefficient times $e^{-\lambda_1t}$. In degree one, writing $p=a(z+u)$, these two requirements imply $a>0$ and $u>\lambda_1$ by $c_1=p(-\lambda_1)/q'(-\lambda_1)$. Thus degree one automatically satisfies the stated zero-location condition. In degree zero a positive constant suffices.

**A finite path test.** For each nonempty subset $J\subseteq\{1,\ldots,k\}$ put $f_J(z)=1/\prod_{i\in J}(z+\lambda_i)$. Keep a subset only if every one of its nonzero residues has the same sign as the residue of $f$ at the corresponding pole. Test feasibility of
\[
                  f(z)=\sum_J a_J f_J(z),\qquad a_J\ge0 . \tag{U.1}
\]
This is finite linear feasibility over real algebraic numbers by equating residues. Every feasible instance satisfying the basic checks admits a disk synthesis. Indeed split the entire $2\times2$ matrix $R_i$ between the terms by the ratios
\[
                 \frac{a_J\operatorname{res}_{-\lambda_i} f_J}{c_i}.
\]
All ratios are nonnegative and sum to one at that pole. Each piece remains positive semidefinite. For a nonzero term, its assigned cross entry has constant positive numerator over exactly its assigned poles. Appendix O realizes its whole pair of terminal drives, with constant off-diagonal zero and at most $2|J|$ positive interior masses. Its static conductance $a_J f_J(0)$ is positive. Place these two-terminal modules in parallel, add the diagonal-only leaves, terminal masses and direct spring, and use the static row sums to verify the constant diagonals. A conic representation in the $k$ residue coordinates needs at most $k$ terms, so $2k^2+2(s-k)$ positive masses suffice. All placements are in parallel strips or pendant sectors. The same finite test can replace the alternatives (S.1) and (S.2) edge by edge in Appendix S: the previous prefix construction uses singleton and two-rate subsets, and a constant numerator uses one full subset. No necessity for (U.1) is assumed on general input.

**Why the zero-location condition passes the finite test.** In degree one, if $\lambda_i<u<\lambda_{i+1}$, express $z+u$ as a convex combination of $z+\lambda_i$ and $z+\lambda_{i+1}$. Dividing by $q$ yields two terms of type $f_J$. At each evaluation node $-\lambda_h$ the two linear numerators have the same weak sign as $u-\lambda_h$ whenever nonzero, since there is no intervening rate. If $u>\lambda_k$, write $z+u=(z+\lambda_k)+(u-\lambda_k)$ instead. These summands are nonnegative at all the evaluation nodes. Hence (U.1) uses at most two terms for the affine numerator, establishing the $4s$ bound including diagonal-only rates.

For the general claim, group the finite gaps containing zeros into maximal runs of consecutive such gaps. A run of length $m$ spans rates indexed $b,\ldots,b+m$ and has zeros at the negatives of $u_i\in(\lambda_i,\lambda_{i+1})$ for $b\le i<b+m$. Its factor has the identity
\[
 \frac{\prod_{i=b}^{b+m-1}(z+u_i)}
      {\prod_{i=b}^{b+m}(z+\lambda_i)}
   =\sum_{h=b}^{b+m}\frac{d_h}{z+\lambda_h},\qquad d_h>0.
\]
Indeed each residue has equally many negative factors in numerator and denominator, and the proper rational function is the sum of those simple fractions. The sets of rate indices used by distinct maximal runs are disjoint. Multiply these identities together, including reciprocal linear factors for all rates outside the runs. This gives a positive combination of the $f_J$ for the in-gap zeros. It is sign-compatible at every pole: for a pole inside a run only the term selecting that pole from its run contributes; at that pole all terms from each other run have the same sign since all their rates are on one side. A pole outside the runs also sees one common sign from each run. All remaining fixed reciprocal factors have common signs.

Finally multiply each term successively by the factors $z+u$ with $u>\lambda_k$. For $h=\max J$ use
\[
                 (z+u)f_J=f_{J\setminus\{h\}}+(u-\lambda_h)f_J .
\]
No empty subset is needed: the numerator degree is at most $k-1$, and multiplying by each factor can cancel at most one denominator factor. Within $J$ the multiplier on the first term's residue is $\lambda_h-\lambda_i\ge0$, and on the second it is $u-\lambda_h>0$. Hence there is no cancellation in the split at any pole. The leading positive scalar completes (U.1). This argument supplies a solution of the finite test for the whole stated zero class.

**Four-pole check.** Put $q=(z+1)(z+2)(z+3)(z+4)$ and $p=z+5/2$. The cross coefficients are $(1,-1,-1,1)/4$, whose third prefix is negative. Take each $R_i$ to have both diagonal entries $1/4$ and the prescribed cross coefficient, with $D=0$, $A_{12}=0$ and $A\mathbf1=F(0)\mathbf1$. These rank-one matrices are positive semidefinite and the static pair conductance is $5/48>0$. The two path terms are
\[
 \frac{p}{q}
  =\frac{1/2}{(z+1)(z+3)(z+4)}
   +\frac{1/2}{(z+1)(z+2)(z+4)} .
\]
Their residues have the required signs at every pole. Thus the construction works here despite failure of the prefix condition and a nonconstant numerator over the full pole denominator.

### U.1. Three visible rates and the need for faster hidden modes

Let a two-terminal input have exactly three visible rates $\alpha<\beta<\gamma$, with cross coefficients $c_1,c_2,c_3$ in that order, including zeros. Subject to the basic checks, the following three inequalities decide exactly whether it admits a disk realization whose entire normalized positive-mass Dirichlet spectrum, after massless elimination, lies at or below $\gamma$:
\[
 c_1\ge0,\qquad c_1+c_2+c_3\ge0,\qquad
 (\gamma-\alpha)c_1+(\gamma-\beta)c_2\ge0. \tag{U.2}
\]
On success the construction uses only the three visible rates as interior eigenvalues. Thus (U.2) is also an unrestricted positive synthesis test; if just its last inequality fails, the spectral bound matters for interpreting the result.

For necessity the first two inequalities follow from the time kernel at large time and at zero. Write $F=B^{\mathsf T}(zI+K)^{-1}B$. Under the spectral ceiling $\gamma$, each diagonal entry of $K$ is at most $\gamma$ by its Rayleigh quotient. Since $K$ has nonpositive off-diagonals, $\gamma I-K$ is entrywise nonnegative. The cross entry of $B^{\mathsf T}(\gamma I-K)B$ is exactly the final left side in (U.2).

For sufficiency, if $c_1+c_2\ge0$ all prefixes are nonnegative and the construction in Appendix S applies; a zero cross entry uses only diagonal leaves at that rate. Otherwise put $a=-(c_1+c_2)>0$, $d=(\beta-\alpha)/(\gamma-\beta)>0$ and $u=a/d$. The last inequality in (U.2) gives $u\le c_1$, and the second gives $a\le c_3$. Allocate the cross vector
\[
                     (u,-u-a,a)
\]
to a three-rate path. It sums to zero and its rate-weighted sum is $(\alpha-\beta)u+(\gamma-\beta)a=0$. Thus its rational cross numerator is constant, positive by evaluation at $-\alpha$ after clearing the denominator. The remaining cross vector is $(c_1-u,-(c_1-u),c_3-a)$, which has nonnegative prefixes. All allocations agree with the signs at the individual rates, so the positive semidefinite diagonal budgets split as in (U.1). The path realization in Appendix O has precisely its assigned Jacobi spectrum and any extra leaves at those same rates. The two-rate module in (D.13) has only its slow and fast eigenvalues and any additional leaf at the slow rate. Because the modules meet only at terminals, their normalized interior matrices form a block sum. This verifies the ceiling on the actual returned realization.

More generally, if $c_\Sigma=\sum_i c_i>0$, every realizing graph obeys
\[
        \max_v K_{vv}\ \ge\ \frac{\sum_i\lambda_i c_i}{c_\Sigma}.
\]
Indeed $B_{:1}^{\mathsf T}K B_{:2}\le(\max_v K_{vv})B_{:1}^{\mathsf T} B_{:2}$ by the off-diagonal signs. When $c_\Sigma>0$, a negative final left side in (U.2) therefore forces some diagonal entry and hence some **invisible eigenvalue** above $\gamma$ in every possible realization. If $c_\Sigma=0$, the two coupling columns have disjoint supports, giving $\sum_i\lambda_i c_i\le0$ even without a ceiling; the last inequality of (U.2) is then automatic for any realization. This also gives the unrestricted decision for the vanishing leading cross moment directly.

## Appendix V. Exact decision for a tree with arbitrary massless wiring and unobserved leaves

**Theorem.** Given the Q18 input with $n$ terminals and $s$ distinct visible pole rates passing the elementary spectral tests, it is decidable whether **some tree** realizes the entire response in the prescribed disk order. Positive cases have real algebraic realizations. A sufficient total vertex bound is
\[
 (s+1)\left[2n-2+\binom n2\,2^{2s}(2s)\right]. \tag{V.1}
\]
Neither the unknown tree nor the set of its leaves is supplied. Terminals may have arbitrary degree; interior leaves and interior vertices of zero mass are allowed. The proof also applies if arbitrary terminal-free one-port networks hang from the tree, since they admit the pendant replacement of Section 9.5. Static reconstruction of a weighted tree from its leaf measurements and inverse spectral reconstruction under a Two-Points Condition treat different observation hypotheses. [Gernandt and Rohleder](https://arxiv.org/abs/2002.03670) · [Blåsten, Isozaki, Lassas and Lu](https://doi.org/10.4171/jst/455)

**The scalar loads on a path.** Work in any realizing tree. Consider two terminals $p,t$ for which the path $v_0=p,v_1,\ldots,v_l,v_{l+1}=t$ has no other terminal. Let its consecutive stiffnesses be $k_0,\ldots,k_l>0$. Drive only these two terminals, holding every other terminal at zero. On the interior of this path, eliminating the incident off-path branches introduces only diagonal loads
\[
 y_i(z)=c_i+m_i z+\sum_{\nu} d_{i\nu}\frac{z}{z+\nu},
 \qquad c_i\ge0,\quad m_i\ge0,\quad d_{i\nu}>0,\quad \nu>0.
 \tag{V.2}
\]
Indeed each off-path branch meets the path only at its attachment. Its driving-point response with other terminals grounded has the scalar spectral form of Section 2, nonnegative static energy, and zero attachment mass if counted separately. Adding independent branches at a site adds the loads, and adding the site's own mass gives the displayed linear term. Endpoint branches do not transmit between $p$ and $t$ when both displacements are prescribed.

Let $T(z)$ be the tridiagonal path Dirichlet spring matrix plus $\operatorname{diag}(y_i(z))$ on the $l$ interior sites. Put $w=-W_{pt}$. The endpoint cofactor gives
\[
                    w(z)=\frac{\prod_{i=0}^l k_i}{\det T(z)}>0
                       \quad(z>0). \tag{V.3}
\]
The formula includes the direct edge when $l=0$. Let $Q(z)=\prod_{a=1}^s(z+\lambda_a)$. For each path site, including endpoints, write $P_i=Q(U_{i,p},U_{i,t})$ for its two displacement numerators. Each is a polynomial row of degree at most $s$ by Section 9.3. The interior force recurrence gives the constant-in-space identity
\[
 k_i\det\begin{pmatrix}P_i\\P_{i+1}\end{pmatrix}
       =Q^2w \qquad (0\le i\le l). \tag{V.4}
\]
In fact $k_{i-1}P_{i-1}+k_iP_{i+1}=(k_{i-1}+k_i+y_i)P_i$, so consecutive determinants agree after multiplication by their stiffnesses. At the first edge the determinant equals $Q^2k_0U_{1,t}$ after weighting, which is $Q^2w$ by the force at $p$. At any pole $-\nu$ in $y_i$, the recurrence implies $P_i(-\nu)=0$ in both coordinates, since its neighbors have polynomial rows. Thus every load rate along this path belongs to the roots of the nonzero polynomial $Q^2w$, at most $2s$ distinct numbers. This includes load poles coincident with visible poles of the original response.

**Counting repeated occurrences of a load pole.** At infinity the degree of growth of $\det T$ is the number $a$ of sites on the path with $m_i>0$. The leading coefficient is their mass product times the principal determinant on the other sites of the path Dirichlet spring matrix with finite nonnegative limiting loads there. It is strictly positive. Since $w$ has denominator dividing $Q$, (V.3) implies $a\le s$.

Visit the distinct load rates in decreasing order. At the current rate $\nu$ let $J$ be the set of $h$ sites carrying that rate. Let $B$ count the sites already encountered, including all sites of positive path mass and all sites having a higher load rate. We claim
\[
 h\le B+\max(0,\operatorname{ord}_{-\nu} w), \tag{V.5}
\]
where positive order denotes a zero and negative order a pole. Write $\delta=z+\nu$. The $J$ block of $T$ has the expansion $-D_J/\delta+O(1)$ with $D_J$ diagonal positive definite. Its determinant has pole order $h$ and its inverse starts with $-\delta D_J^{-1}$. The Schur complement $V(\delta)$ on the remaining path sites is analytic at zero. At zero it is the principal Dirichlet spring matrix on those sites plus their regular loads $y_i(-\nu)$. A negative regular load is possible only at a previously encountered site: lower-rate terms of (V.2) and the static term are nonnegative there. Therefore $d=\dim\ker V(0)\le B$, since the form is positive definite on vectors vanishing at the negative-load sites.

In fact $\det V$ has zero order exactly $d$. Its derivative at zero is the nonnegative diagonal of the regular load derivatives plus the positive semidefinite term $T_{\bar J,J}D_J^{-1}T_{J,\bar J}$. Every nonzero null vector of $V(0)$ must have a nonzero coordinate at a negative-load site since the principal spring form is positive definite. At such a site $y_i'(-\nu)>0$, by (V.2): either the mass is positive or a nonconstant load is present. The derivative of $V$ is therefore positive definite on its kernel. In an orthonormal basis of the kernel and its complement the latter block is invertible at zero, the off-diagonal blocks are $O(\delta)$, and the kernel block has an invertible linear coefficient. Taking the Schur determinant proves the stated order, including the empty block cases. Equation (V.3) now gives $\operatorname{ord}_{-\nu} w=h-d$, proving (V.5).

After this rate, the number of sites counted is at most $2B+\max(0,\operatorname{ord}_{-\nu}w)$. It starts at $a\le s$, there are at most $2s$ rates, and the sum of positive zero orders of the bounded rational $w$ is at most $s$. Consequently at most $2^{2s}(2s)$ path sites carry a positive mass or a nonconstant off-path load. For $s=0$ there are none. Counting distinct rates alone would miss the cancellations measured by $d$ in (V.5).

**Bounding the whole tree.** Let $C$ be the minimal subtree spanning the terminals. It has at most $n-2$ unmarked vertices of degree at least three, since every leaf of $C$ is a terminal. Every nonterminal vertex of $C$ lies on a path of the type considered: in each of two incident directions choose the first terminal on a path to a terminal. Any positive site mass or nonconstant terminal-free load on that vertex is counted on the chosen path. For the latter assertion its pendant branches are among the off-path branches, and their positive coefficients in (V.2) prevent cancellation. Summing the path bound over at most $\binom n2$ pairs thus bounds all such sites of $C$. Every remaining nonterminal degree-two site on $C$ with no mass or nonconstant pendant load can be suppressed by the positive series rule, since a terminal-free static pendant contributes zero. This leaves at most the bracketed number of vertices in (V.1).

At each retained site, combine all terminal-free pendants there into a single scalar response with zero attachment mass. The uniform-drive quotient in Section 9.5 applies to their sum as well, since their summed force still has numerator degree at most $s$ over $Q$. Replace the sum by at most $s$ mass leaves at that site. These leaves fit in a local sector; series reduction follows the old path. The resulting tree realizes the full $W$ in the original terminal order and has at most (V.1) vertices. Enumerating such finite trees, testing the order and solving their coefficient identities by real quantifier elimination proves the theorem.

**A cancellation check.** Use two unit-stiffness end springs and two unit-stiffness intervening springs on a path with three internal sites. Give the middle site mass $2$, the other two sites zero mass, and attach a unit mass leaf by a unit spring to each of those two sites. With $y=z/(z+1)$ the diagonal of $T$ is $(2+y,2+2z,2+y)$ and its adjacent entries are $-1$. Formula (V.3) gives $w=(z+1)/[2(3z+2)(3z+1)]$. At load rate $1$ there are two resonant sites. The regular middle-site block vanishes at $z=-1$ and has nullity one, so the cross entry has exactly one zero there. This realizes the strict difference between a pole's site count and its observed zero multiplicity.

A general Q18 disk can connect two sites of a terminal path through a component outside that path. Its elimination then also changes off-diagonal entries and (V.3) need not hold. A negative result of the tree algorithm alone does not reject such a disk.

## Appendix W. Grouping all positive masses by observable terminal columns

Let $S_0=\sum_\lambda R_\lambda$, $S_1=\sum_\lambda\lambda R_\lambda$ for the proper part $F=A+zD-W$. Put $b=\operatorname{rank}S_0>0$ and $r=\sum_\lambda\operatorname{rank}R_\lambda$. Impose the elementary necessary conditions of Sections 1–2. The following additional conditions involve only the input.

* $r=b$.
* There are $b$ distinct terminals $a_1,\ldots,a_b$ with $(S_0)_{a_ta_t}>0$ and $(S_0)_{a_ta_j}=0$ for $j\ne t$.
* For each selected terminal $a_t$ and every terminal $u\ne a_t$, either $(S_0)_{a_tu}=0$ or $A_{a_tu}=0$.

**Theorem.** On every input satisfying these conditions, Q18 has a terminating decision and exact algebraic synthesis procedure. Writing $d=(s+2)n(n+1)/2$, where $s$ is the number of distinct visible rates, a sufficient total vertex bound is
\[
                     1+d\left[\binom n2+b\right]. \tag{W.1}
\]
The other terminals can couple to several mass groups, and the proper interaction graph on all terminals can be complete. In particular this covers diagonal $S_0$ whenever $r=\operatorname{rank}S_0$, for arbitrary constant spring coefficient $A$ and terminal order.

**Why all massive sites have one of $b$ displacement rows.** Start with any realizing graph, with positive interior masses $M$ after the static elimination of all remaining interior sites. In the normalized representation (6), $S_0=B^{\mathsf T}B$, $S_1=B^{\mathsf T}K B$. Let $J=(a_1,\ldots,a_b)$ in the indicated order and let $D_J$ have diagonal entries $\sqrt{(S_0)_{a_ta_t}}$. The matrix $P=B_{:,J}D_J^{-1}$ has orthonormal nonnegative columns of disjoint support. Its column space equals that of $B$. This space has dimension $b$, and the sum of the visible spectral projection spaces $\operatorname{span}\{P_\lambda B_{:u}:\lambda,u\}$ has dimension $r$. As it contains the former space and $r=b$, it is that same space. It is invariant under $K$. Consequently
\[
 B=P B_*,\quad KP=PK_*,\qquad
 B_*=D_J^{-1}(S_0)_{J,:},\quad K_*=D_J^{-1}(S_1)_{J,J}D_J^{-1}. \tag{W.2}
\]
The positive vector $v$ of square roots of the physical masses satisfies $v=K^{-1}B\mathbf1=P v_*$, $v_*=K_*^{-1}B_*\mathbf1$. Thus every row of $P$ has exactly one positive entry, and each $(v_*)_t>0$. Call its column $t$ the type of that site. The Dirichlet displacement row at site $i$ is
\[
  v_i^{-1}e_i^{\mathsf T}(zI+K)^{-1}B
     =(v_*)_t^{-1}e_t^{\mathsf T}(zI+K_*)^{-1}B_* . \tag{W.3}
\]
Every site of type $t$ has the same row for every drive and every $z>0$, and couples to its selected terminal $a_t$ by a strictly positive reduced spring, to no other selected terminal. These conclusions hold even with arbitrarily many invisible interior eigenvectors.

**Why identifying a type preserves disk realizability.** Consider a connected component $C$ after deleting the original terminals, with its attachment springs and terminals, and with zero masses at those attachment terminals. Suppose $C$ contains a positive mass. Every massless component $H$ inside $C$ touches some positive site since $C$ is connected. Static elimination of $H$ contributes a strictly positive pair stiffness between every two distinct adjacent marks, the marks here being the terminals and positive sites. If $H$ touches $a_t$, every positive site adjacent to it is therefore of type $t$. If it also touched another terminal $u$, that site would couple to both $a_t$ and $u$, forcing $(S_0)_{a_tu}>0$ from $B\ge0$. The same $H$ forces $A_{a_tu}<0$ by static elimination. The third input condition excludes this. Thus all the neighbors of such an $H$ outside itself are $a_t$ and positive sites of its own type. Direct terminal-to-terminal springs are separate terms; none belongs to $C$.

Within $C$, the selected terminal $a_t$, all type-$t$ sites, and all massless components touching $a_t$ form a connected region whenever type $t$ occurs. Indeed each of these sites has a positive reduced coupling to $a_t$, hence an original direct spring or a path via one such component. Regions for different types are vertex-disjoint and contain just one boundary terminal each. For a static calculation contract each region to its terminal, retaining other vertices and positive springs, and summing parallel weights. This is a disk graph on the attachment terminals in their original order. Its response equals that of the static marked Laplacian with the type sites tied to their corresponding selected terminal: the energy over every absorbed massless component is minimized by its constant boundary value, and minimization over the other massless vertices is exactly the usual Schur complement.

Now consider first tying only the positive sites of each type to one common site, leaving the terminal voltage free. This gives a static Laplacian on the terminals and one additional site per occurring type by substituting the equalities in the reduced quadratic form. Each selected terminal occurring in $C$ is a leaf in this reduced Laplacian, with just one neighbor, its type site. Indeed every coupling from that terminal in $C$ goes directly or via one of the above massless components to its own type. Its total leaf stiffness is the sum of those positive couplings. Every selected attachment occurs in this way, since an attachment to $C$ reaches some positive site before leaving $C$. Shorting the leaf to its neighbor therefore produces precisely the contracted static response just calculated. Conversely, from that contracted response, relabel the selected terminal as the type site and attach its original terminal by a spring of the stated total stiffness. This recovers exactly the static Laplacian on the tied type sites and terminals.

Realize the contracted response by the static circular planar theorem with at most $\binom n2$ springs. Each type site can be moved just into the disk and its terminal leaf added in the corresponding boundary sector; the order of all remaining terminals is unchanged. The one-attachment case consists of a single type leaf if its attachment is selected; the contracted zero response needs no edges. Restore at each type site the sum of its positive masses in $C$. For each original terminal drive the minimizing displacements in $C$ already obey the type equalities by (W.3), since the other terminal-deleted components do not influence them. Imposing the equalities in the energy hence leaves its minimum unchanged for every drive. The mass terms under the equalities are precisely the sums just restored. This proves agreement of the full component response, using at most $\binom n2+b$ springs.

Finally apply the conic bound of Section 9.2, including purely static components and direct springs among the additive terms before restoring $D$. At most $d$ original terms with positive rescalings suffice; rescaling a complete term scales its response. Each static term separately has a circular planar realization with at most $\binom n2$ springs (a direct spring already fits this bound). The selected terms can all be replaced in the same disk. For each nontrivial component choose an embedded tree in the original component joining its attachment terminals as leaves, using one incident spring per attachment. Its thin tree neighborhood meets those terminals in their original cyclic order, as in Section N.2, and the neighborhoods can be disjoint except at common terminals. Place the replacement there; use the original arcs of retained direct springs. Every retained component touches a terminal, and the common static response has nullity one, so the result is connected. The spring bound gives (W.1). Section 7 now decides the input on finitely many candidate disk graphs and supplies algebraic component values.

**Explicit criterion in the square diagonal case.** If $b=n$, $S_0$ is diagonal positive and $A$ is diagonal, the contraction can be made globally and the static test becomes particularly simple. Take $J$ in terminal order, $B_*=D_J$, and compute $K_*,v_*$ from (W.2). Check $v_*>0$ and check that
\[
 L_* = \operatorname{diag}(v_*)K_*\operatorname{diag}(v_*)
          -\operatorname{diag}\big( (v_*)_t (D_J)_{tt}\big) \tag{W.4}
\]
is a circular planar static response in terminal order. Together with the basic conditions these checks are necessary and sufficient. Necessity follows by tying each type and shorting its terminal leaf, now in the full graph. In detail, in the reduced form the block on tied type sites is $\operatorname{diag}(v_*)K_*\operatorname{diag}(v_*)$, by $P^{\mathsf T}KP=K_*$ and $v_i=P_{it}(v_*)_t$; the leaf spring contributes the subtracted diagonal. Because $A$ is diagonal there are no other terminal-to-terminal springs. For sufficiency, realize $L_*$ statically, give its former terminal $t$ mass $(v_*)_t^2$, and join it to the new boundary terminal by stiffness $(v_*)_t(D_J)_{tt}$. Add the prescribed terminal masses. Its normalized data are $K_*,B_*$. The spectral representation of the input itself has these data by the same span argument in minimal symmetric coordinates, without assuming a graph. The terminal stiffness diagonal is correct by $W(0)\mathbf1=0$. At most $\binom n2+n$ springs are needed.

**Overlapping terminal couplings.** In circular order $1,2,3,4,5$ use interior type sites $x_1,x_2,x_3$ with masses $1,2,3$. Join each $i\le3$ to $x_i$ by a unit spring. Give a single massless center unit spokes to $x_1,x_2,x_3,4,5$, and add one unit boundary-neighbor spring $12$ drawn inside the disk. The proper part is $H^{\mathsf T}(zM+K_0)^{-1}H$ for
\[
 M=\operatorname{diag}(1,2,3),\qquad K_0=2I_3-\mathbf1\mathbf1^{\mathsf T}/5,\qquad
 H=[\,I_3\ \ \mathbf1_{3\times2}/5\,].
\]
Thus $S_0=H^{\mathsf T}M^{-1}H$ has rank three, its first three columns supply the selected terminals, and $r=3$ since those columns drive the whole mass space. Both terminals $4,5$ couple to every type. Their constant off-diagonals with the selected terminals are zero, while the static spring $12$ joins orthogonal coupling columns. All three input conditions hold. The normalized Dirichlet resolvent is strictly positive for $z>0$, so every pair has a nonzero proper entry.

## Appendix X. Exact static replacement of a massless region meeting at most four marks

Mark the $k=n+p$ terminals and positive interior masses of an allowed graph, ignoring the mass values for the static calculation. Suppose each connected component of the remaining vertices touches at most four distinct marks. Then its full marked static response, with the original terminal order, has a realization on at most $6\binom k2$ springs. Restoring the masses therefore preserves the full dynamic response. In particular this applies whenever the support of the full marked static Laplacian contains no five-vertex clique, since all neighbors of any massless component become pairwise coupled on elimination. There is no bound here on the number of vertices *inside* a component. Nor is it assumed that its contacts are on one face.

**A four-contact replacement in the presence of other wiring.** It is helpful to retain the terminal order by a graph drawn outside the disk. For $n\ge3$ add a rim cycle through the boundary terminals and a new exterior hub joined to every terminal on the outside. This wheel can share endpoint pairs with physical edges but its edges are separate auxiliary arcs. Planarity of the graph with this wheel guarantees a disk embedding in the prescribed order. Indeed the wheel has two sides of the rim, with the hub dividing one side into triangular sectors. Every connected piece off the rim in a hub sector attaches only to one terminal or two consecutive terminals, since no physical edge is incident to the hub. Such pieces can be drawn in narrow collars of the corresponding rim sides on the other side of the rim, preserving their original sector drawings and keeping them disjoint from the pieces already there. Direct rim-parallel edges fit as well. The hub and rim arcs are used only for the embedding test. For $n=2$ a single auxiliary edge between the two terminals enforces cofaciality; either face incident to it supplies a boundary curve. Work on the sphere with this auxiliary graph included.

Let $H$ be a massless component and $R$ its distinct marked contacts, and consider $H$ with its incident springs and contacts as a stand-alone embedded graph. There are no contact-to-contact edges in this piece. If the contacts are cofacial in this embedding, realize its response in their face order by the circular planar theorem with at most $\binom{|R|}{2}$ springs. The tree-neighborhood construction of Section N.2 places this realization in the original drawing. For a face other than the outer face use that face as outer on the sphere. If $|R|\le3$, even without a common face one can draw the exact reduced Laplacian as a triangle, edge, or isolated mark inside a thin neighborhood of a tree in $H$ with the contacts as leaves. Any cyclic order is possible for drawing a complete graph on at most three boundary sites.

It remains to handle $|R|=4$ when the contacts are not cofacial. The exact reduced Laplacian of this piece is the complete graph on $R$ with its six positive pair stiffnesses. We show it can replace $H$ while permitting the other wiring to be re-embedded. Split the rest of the augmented graph at $R$ into its bridges: each component after omitting $R$, together with its incident edges to $R$, is one bridge; an individual edge between contacts is also a bridge. Each nontrivial bridge has its connected interior in one face of the stand-alone $H$ piece, so it touches at most three members of $R$. Conversely the attachments of each bridge are cofacial in that bridge's own drawing. Indeed the connected interior of $H$, together with its open incident edges running up to the contacts, sits in one face of the bridge and reaches every attachment. A bridge with one, two or three attachments can thus be drawn in a disk with those attachments on the boundary. One can bring the disk boundary to them in the common face: after removing any one attachment the interior and other attachments of the bridge stay connected, so the attachment has a single corner of that face. Direct edges need no such argument.

For a given triple of contacts there is at most one rest bridge having those three attachments. Two distinct such bridge interiors together with $H$ and the triple would give a $K_{3,3}$ minor, by contracting the three disjoint connected interiors. Draw the complete graph on $R$ as a tetrahedron on the sphere. Its four triangular faces use exactly the four possible triples. Place each three-contact bridge in the face for its own triple; the two cyclic orders of three points differ only by reflection. Bridges on a pair fit in parallel thin strips along the tetrahedral edge for that pair, and one-contact bridges fit in individual sectors at the contact. These can be allocated disjoint interiors by shrinking the face drawings away from the edge collars except at their contacts. This embeds the entire augmented graph with the six exact reduced stiffnesses replacing $H$. The wheel argument restores the original disk requirement regardless of which external pieces used to occupy its faces.

**Global bound and decision.** The static responses of the massless pieces and the individual direct marked springs sum in a vector space of dimension $\binom k2$. Conic Carathéodory retains and positively rescales at most that many pieces with the same marked response. Apply the replacement to each retained original component in turn in the current augmented embedding. Its contacts are still its original marks; previous replacements act only on other pieces. Each uses at most six springs, including the cofacial case. Auxiliary arcs need no spring values. Connectivity follows from the connected marked Laplacian and the attachment of every nontrivial piece. The finite-size conclusion also decides the existence of a disk realization at any prescribed positive-mass budget $p$ with at most four contacts per massless component. For soundness of this restricted decision, the local cofacial replacements have at most four marks and all their interior vertices belong to that piece, while a tetrahedral replacement has no unmarked vertices. Other pieces meet only at marks. Thus the new graph still satisfies the restriction; it can be checked while enumerating the bounded topologies and mass patterns. If one instead specifies five-clique-free *reduced support*, the same finite search tests that condition on the Schur complement itself.

For example, in a four-contact piece consisting of a massless rim triangle with one contact leaf attached at each rim vertex and a fourth contact joined inside the triangle to all three rim vertices, the interior contact is incident only to bounded triangular faces, while the three leaves are exterior. The tetrahedral replacement applies in this drawing even in the presence of external bridges. For a component with five contacts the complete reduced graph has ten edges and is nonplanar, so this particular six-edge replacement does not extend to arbitrarily large contact sets.

### X.1. A quantitative obstruction even when the marked support is complete

The six-mark obstruction in Appendix P has a neighborhood excluded uniformly over **all** numbers of massless vertices, with no prescribed marked positions required. The following bound uses just the full marked off-diagonal stiffnesses $w_{ab}=-S_{ab}$. It also applies when some marks must appear on the disk boundary in a specified order.

Let $H$ be any simple graph on the marks using only pairs with $w_{ab}>0$. Let $m(H)$ be the smallest number of edges that must be omitted from $H$ for the resulting graph to have the required embedding; one may use ordinary plane embeddings if the marks are unrestricted. For every realizable marked response,
\[
 m(H)\ \le\!
 \sum_{\substack{\{ab,cd\}\subseteq E(H)\\ a,b,c,d\ {\rm distinct}}}
 \min\!\left\{1,\frac{w_{ac}w_{bd}}{w_{ab}w_{cd}},
                    \frac{w_{ad}w_{bc}}{w_{ab}w_{cd}}\right\}. \tag{X.1}
\]
This differs from a support obstruction because all the displayed entries may be strictly positive. All tests (X.1) at a fixed mark count are finite semialgebraic inequalities after a finite embedding computation. They can be imposed on the unknown marked static matrix before searching for the masses in (6).

**Proof.** Let $D$ be the positive definite Dirichlet spring matrix on the unmarked set $I$. For a simple path $P$ from mark $a$ to mark $b$ with all internal vertices unmarked, set
\[
 g(P)=\left(\prod_{e\in P}k_e\right)
            \frac{\det D_{I\setminus P,I\setminus P}}{\det D}.
\]
Empty principal determinants equal one. The one-path identity of Appendix K gives $\sum_{P:a\to b}g(P)=w_{ab}$ and the path weights are invariant under reversal. Sample independently one path per edge $ab$ of $H$ with probabilities $g(P)/w_{ab}$.

For distinct $a,b,c,d$, let $Z_{ab,cd}$ denote the sum over disjoint path pairs for those endpoints with the product of spring weights times the *single* principal determinant ratio on the unused vertices. The signed two-path expansion gives
\[
         w_{ab}w_{cd}-w_{ad}w_{cb}=Z_{ab,cd}-Z_{ad,cb}.
\]
Here the disjoint paths of either matching are included, since the marks may be interior. On a disjoint pair, the product $g(P)g(Q)$ is at least its term in $Z_{ab,cd}$. This follows from the principal determinant inequality $\det D_A\det D_B\ge\det D_{A\cap B}\det D_{A\cup B}$ with $A=I\setminus P$, $B=I\setminus Q$, since $A\cup B=I$. For this inequality eliminate the common indices by Schur complementation and apply the two-block determinant bound for a positive definite matrix. Thus the probability of a meeting is at most $w_{ad}w_{cb}/(w_{ab}w_{cd})$. Reverse the second path to obtain the alternative bound $w_{ac}w_{bd}/(w_{ab}w_{cd})$ for the same event. The determinantal mechanism is related to nonintersection identities for loop-erased walks; here the direct principal-minor comparison suffices. [Fomin](https://arxiv.org/abs/math/0004083)

In each sample, mark each independently ended pair of edges whose paths meet. Omitting at most one edge per such pair leaves a path drawing with disjoint paths for all independent edges. Perturb within thin vertex disks and edge strips to obtain a general-position drawing: adjacent paths can cross; the disjoint independent pairs stay disjoint. The strong Hanani–Tutte theorem gives a plane embedding of this graph. For prescribed terminals use the exterior wheel (or the two-terminal extra edge) of Appendix X in the drawing before applying the theorem. Its arcs meet the sampled paths only at shared ends, and are kept when making the omissions. This yields the required disk embedding. Therefore every sample has at least $m(H)$ meeting pairs, and expectation plus the pairwise probability bounds gives (X.1). [Fulek, Kynčl and Pálvölgyi, unified Hanani–Tutte theorem](https://arxiv.org/abs/1612.00688)

In particular, on two sets of three marks let every cross stiffness be at least $c>0$ and every within-set stiffness at most $u$. For $H=K_{3,3}$ there are $18$ unordered independent edge pairs and intrinsic $m(H)=1$. One of the two alternate products uses two within-set entries. Hence
\[
                                u\ \ge\ c/\sqrt{18}.
\]
For example the complete six-mark response with all nine cross weights $1$ and all six within-set weights $1/10$ has no planar realization for any placement or number of additional vertices. The strict inequality excludes an open neighborhood in the space of marked responses. More generally, if the limiting support has no four-clique, every independent edge pair has an alternate product zero. Applying (X.1) to approximants with $H$ equal to the limiting support shows that the support must itself have the required embedding. Conversely that graph with the limiting weights realizes the limit when it is connected. Thus on this support class, membership in the closure of planar marked responses already implies exact realizability. This conclusion concerns limits of *marked static matrices*; the unknown marks of a general dynamic target need not supply a matrix with this support.

### V.1. Cycles separated by articulation vertices

A cactus is a connected graph in which each edge belongs to at most one simple cycle. For each given integer $g\ge0$, the existence of a disk realization by a cactus with at most $g$ cycles is decidable under the original mass and terminal hypotheses. Cyclic subgraphs attached at only one vertex can in fact be allowed in arbitrary numbers and with arbitrary internal wiring: Section 9.5 first replaces such terminal-free attachments by mass leaves. Write $T(n,s)$ for the bound (V.1). A bound sufficing for the cactus decision is
\[
       (2n+2g-2)(s+1)+(2n+3g-3)\,T(2,2s). \tag{V.6}
\]

To prove this, take the core consisting of the blocks on routes between terminals in the block-cut tree. More explicitly, take the incidence tree of block nodes, cut vertices and the remaining original vertices (non-cut vertices occur as leaves of their block). Take its minimal subtree spanning the terminal vertices and include the entire original block corresponding to each retained block node. In a cactus each such block is one bridge or a simple cycle. All subgraphs outside this core are terminal-free one-port attachments to its vertices. Every retained cycle has at least two distinct gates, meaning vertices on it that are terminals or that connect outside the cycle to a terminal. No component off that cycle can join two distinct cycle vertices: together with the cycle it would give an edge belonging to two simple cycles.

Call all terminals and all core vertices of degree other than two junctions. Every core leaf is a terminal. Since $\sum_v(\deg v-2)=2g'-2$ in the core with $g'\le g$ cycles, there are at most $2n+2g-2$ junctions. Suppressing the other vertices for counting purposes gives at most $2n+3g-3$ segments. A segment is a path between distinct junctions with no internal junction. Its edges are either all bridges or form an arc between consecutive gates on one retained cycle. Every nonterminal gate has core degree at least three; every nongate of a cycle has degree two there. In particular no segment is a loop.

For each segment with endpoints $a,b$, let $Y$ be the standalone two-port response of its path and the terminal-free attachments at its internal vertices, excluding endpoint masses and endpoint attachments. The global harmonic displacement rows of $a,b$ at $z=0$ are linearly independent. For a bridge segment the two sides contain terminals. Prescribe zero on the terminals on one side and one on the other. At static equilibrium the end potentials differ: the segment has positive series conductance, and each nonterminal end is attached on its side to the common prescribed value by a positive effective conductance. A terminal end takes the prescribed value directly. Together with uniform translation this proves independence.

For a cycle segment one can prescribe the static gate potentials independently. For each nonterminal gate $i$, set every terminal accessible off the cycle at that gate to a common value $x_i$. Its aggregated external conductance $k_i$ to this value is positive. These terminal sets are disjoint between gates. Given desired gate voltages $v_i$, solve the cycle arcs harmonically, obtaining the outward force $f_i$ from the cycle at each gate. Prescribe $x_i=v_i+f_i/k_i$ at a nonterminal gate, and prescribe $v_i$ at a terminal gate. Other terminals accessible through a terminal gate may be set to that gate value. Then the force balance holds and uniqueness gives exactly the desired gate voltages. This proves independence for both ends of any cycle segment.

The displacement pair therefore also has rank two over the rational function field. The interface argument of Section 9.4 applies: the forces exerted by the segment are spring forces from original adjacent displacement rows with denominator $Q$, as are the two endpoint displacements. An invertible pair of input columns gives $Y=R_0P_0^{-1}$ with numerator matrices of degree at most $s$, whence $Y$ has at most $2s$ distinct poles. This argument also applies to a single-edge segment. The two-port $Y$ admits a tree realization: replace its internal one-port attachments by their scalar mass leaves and keep the through path. Consequently (V.1) supplies a replacement tree with at most $T(2,2s)$ vertices. Here the component weights of the initial witness can be arbitrary reals, since only the size bound is needed at this stage.

Use the original arc of each segment for a narrow neighborhood joining its endpoints and place its replacement tree there. At each junction retain its mass and replace its own terminal-free attachments by at most $s$ leaves using Section 9.5. Each two-port replacement has exactly one simple path between its endpoints, so it leaves the cactus property and cycle count intact. The replacements in disjoint sectors preserve the terminal order. This proves (V.6); finite tree and graph tests and real algebraic feasibility now give the claimed decision. The proof does not bound the number of successive two-gate cycles in an unrestricted witness.

## Appendix Y. Shared massless wiring at the selected terminals

The first **two** spectral conditions of Appendix W already suffice for a terminating disk decision. In particular the selected terminals may share both proper coupling and high-frequency static coupling with other terminals. If $b=\operatorname{rank}S_0=r>0$ and $S_0$ has a diagonal positive principal submatrix of size $b$, put
\[
                    k=n+b,\qquad d=(s+2)n(n+1)/2.
\]
Every realizable input of this kind has a disk realization with at most $1+d\binom{k}{2}^2$ vertices. The sharper bounds and direct static test in Appendix W still apply under their stated hypotheses.

**Locating a whole type before tying its sites.** All the identities (W.2)–(W.3) use only the first two conditions. At zero the $b$ type rows form the matrix
\[
 H_* = \operatorname{diag}(v_*)^{-1}K_*^{-1}B_* .
\]
It has row rank $b$, since the selected columns of $B_*$ are nonsingular. In particular distinct types have distinct static harmonic-measure rows and any three types have linearly independent static rows.

Take an original terminal-deleted component $C$ that contains positive mass, with all its attachment terminals available as controls. Every type occurring in $C$ couples to its own selected terminal, so that terminal is an attachment. Its static and dynamic rows in the full set of controls vanish outside the attachments; restricting the rows to the attachments preserves their linear relations. We first build an embedded replacement with **one mass site per occurring type**. In this step we preserve the static marked energy under the constraint that masses of each type have equal displacement. This suffices for the full response because the unconstrained minimizing displacements already satisfy those equalities at every $z>0$ by (W.3).

If $C$ has one or two attachments, at most two types occur. Tie the sites of each type in the statically reduced marked Laplacian, by substituting equal displacements in its energy. The resulting Laplacian on at most four marks has an embedding with the one or two attachments on the boundary: it is a subgraph of a tetrahedron, and any two specified vertices of the tetrahedron are cofacial. Assign to each type the sum of its masses.

If $C$ has at least three attachments, use the static core and its vertex and edge records constructed in Section C.3. Place the attachments on a strictly convex polygon. All sites of one type map to the same harmonic position. The core drawing is injective on vertices and open edges. Hence all sites of that type lie in one vertex record (including its retained vertex), or in the interior of one edge record. Every interior site in an edge record has static row in the linear span of the two endpoint rows by (C.11); at most two types occur there. Every site of a vertex record has the static row of its retained vertex, so at most one type occurs there. The harmonic measures of every mass in $C$ are strictly positive on all its attachments by connectedness of the terminal-deleted interior and inverse positivity. Its position is strictly inside the polygon, so no type is localized on an auxiliary terminal-cycle edge.

Eliminate the unmarked massless sites within each record, keeping its endpoints and type sites, and substitute a common variable for all sites of the same type there. A retained massive vertex of a vertex record already provides that variable. The new static form is a Laplacian: each spring of the reduced form either becomes a spring between two distinct remaining variables or contributes zero under the substitution. An edge record now needs only its two endpoints and at most two type sites, so the tetrahedral embedding above fits in a thin neighborhood of its former through path. A vertex record needs at most its attachment and one further site and fits in a local sector. Purely massless records have their usual series conductance or zero one-port response. Reassemble the core without its auxiliary terminal springs, retaining all original nonnegative contributions. This gives the claimed planar static replacement. Indeed static minimization over massless core vertices commutes with the substitutions on the marked sites, which are fixed during this minimization. Restoring the mass sums gives the original response. There is just one representative of each occurring type in this component.

**Compressing the remaining massless regions.** On the terminals and representatives, the full marked static response just obtained is exactly the original reduced Laplacian with sites of each type tied. Pair stiffnesses between distinct groups are therefore the sums of the original pair stiffnesses. In particular each representative $x$ has a positive coupling to its selected terminal $a_x$ and no other representative couples to $a_x$. The graph of reduced positive inter-type conductances is connected when there are at least two occurring types. Before grouping, a path inside the original component between any two massive sites decomposes into runs through massless vertices and consecutive mass sites, giving a connected reduced inter-mass graph. Grouping preserves connectivity.

Work in the actual embedded replacement just built. Suppose there are at least two representatives. Every massless component $H$, with its neighboring marks as contacts, has all contacts on its exterior face. The assertion already holds for contacts that are terminals. For each contacting mass $x$ there are two cases.

* If $H$ does not touch $a_x$, a direct spring or a path through a single other massless component links $x$ to $a_x$. This path meets the graph of $H$ and its contacts only at $x$ and continues outside the disk.
* If $H$ touches $a_x$, it cannot touch a second representative or another selected terminal: static elimination would give a positive coupling between a representative and a selected terminal of a different type. Choose a neighbor $y$ of $x$ in the connected reduced inter-type graph. The coupling from $x$ to $y$ is direct or uses a different massless component. The same is true of the coupling from $y$ to its own selected terminal $a_y$. Concatenation gives a walk from $x$ to $a_y$ meeting the graph of $H$ and its contacts only at $x$. Its interior before $a_y$ need not pass through any terminal. Since $a_y$ is not a contact, this again puts $x$ on the exterior face.

Both arguments permit $H$ to touch unselected terminals of any coupling pattern. As in Section N.2, a component with all contacts on its exterior face can be replaced in the induced order within a tree neighborhood. The statically reduced Laplacian on at most $k$ marks is a sum of region responses and direct springs. Conic Carathéodory retains at most $\binom k2$ summands, each realizable on at most $\binom k2$ springs. The single-representative case instead uses the punctured-disk bound of Section C.5 on the whole component; $n(n-1)+1\le\binom k2^2$ here. Purely static components and direct terminal springs satisfy the same bound.

Finally use Section 9.2 to retain at most $d$ independent additive terms with positive rescalings, preserving their original attachment order and placement as in Appendix W. Restoring $D$ and using the static nullity gives a connected disk graph with the asserted size. Bounded enumeration with real algebraic feasibility completes the decision.

**Check beyond the componentwise leaf hypothesis.** In the five-terminal example of Appendix W, put an additional direct unit spring $34$. The selected terminal $3$ now has both $(S_0)_{34}=1/15>0$ and $A_{34}=-1$. The unique set of three pairwise orthogonal nonzero coupling columns is still $1,2,3$ because columns $4,5$ have positive inner product with every column. One can also make the offending static coupling occur *inside* a massive component: replace the direct spring $34$ and the unit spring $3x_3$ by a massless three-spoke star on $3,4,x_3$ with all spokes of stiffness $3$. Its static elimination supplies unit springs on all three sides, including the additional coupling $4x_3$. It fits near the consecutive ports $3,4$ and $x_3$ in the sector of the original drawing between their spokes to the center. The first three terminal columns still select the three types and span the mass space. Now $(S_0)_{34}=2/5$ and $A_{34}=-1$, both contributed in the terminal-deleted component containing the masses.

### Y.1. Local spectral dimension from static harmonic measures

There is an order estimate on a region that does not require any selected columns. For an arbitrary realization let $r=\sum_\lambda\operatorname{rank}R_\lambda$ and $b=\operatorname{rank}\sum_\lambda R_\lambda$. If the static harmonic-measure rows of a set of positive sites span a space of dimension $h$, the global displacement matrix on those sites factors through a **constant** column space of dimension at most $h+r-b$ for all positive arguments simultaneously.

Indeed use minimal symmetric coordinates from Appendix E, writing the normalized spectral matrix as $\Lambda$ and the terminal coupling as $C_0$ of rank $b$. The global displacement matrix on the sites is $Z(zI+\Lambda)^{-1}C_0$ for a fixed coefficient matrix $Z$ obtained by restricting the isometry and undoing the mass square roots. The static rows are $Z\Lambda^{-1}C_0$. The linear map $w\mapsto w\Lambda^{-1}C_0$ on row vectors has kernel dimension $r-b$. Hence $\operatorname{rank}Z\le h+r-b$, proving the assertion.

In particular consider a region having $j$ attachments with independent global static rows, no original terminal in its interior, and excluding the attachment masses. Its positive sites' static rows are linear combinations of the attachment rows, by static Dirichlet extension. The global transfer on those positive sites is the product of the local positive-site transfer with the global attachment transfer. The latter has a rational right inverse by the static rank hypothesis. Therefore the local transfer columns too lie in a fixed space of dimension at most $j+r-b$. The span of the columns over positive $z$, after invertible positive-mass normalization, is the visible spectral space of the local Dirichlet matrix: its independent reciprocal linear factors recover each spectral projection by partial fractions. Thus the **entire local proper dimension**, counting residue ranks, is at most $j+r-b$. In the case $r=b$, every edge record of Section C.3 has an independently driven two-terminal response of proper dimension at most two, even when its massive sites have arbitrarily many distinct transfer rows. This is independent of how many poles appear elsewhere in the graph.

### Y.2. Static replacement with one contact off the exterior face

Let $H$ be a connected component of unmarked static sites with $k$ distinct marked contacts. In its stand-alone sphere drawing suppose one face contains all contacts except possibly one, $x$. Then the piece can be replaced in a full marked disk network by an exactly equivalent piece with at most $(k+1)^2$ springs, allowing the other wiring to be re-embedded. This statement imposes no bound on $k$. The disk order is protected by the exterior wheel of Appendix X.

Use the specified face as the outside of the piece and the cofacial replacement of Section N.2 if all contacts lie there. Otherwise enclose the piece in a disk through the outside contacts in face order. Each such contact has a single exterior corner since the piece minus that contact is connected. All edges of the piece incident to a contact have their other end in $H$; contact-to-contact springs are separate pieces.

A bounded face of the piece cannot touch two outside contacts $y,z$. An arc through that face joining them cuts the disk in two. Near $y$ the face corner used is distinct from the exterior corner, and incident edges going into $H$ lie on both sides of the arc. This contradicts connectedness of $H$, whose vertices and internal edges avoid the arc. Moreover, at most one outside contact $y$ can share any face with $x$. If two distinct such contacts existed, their face arcs to $x$ would be in distinct bounded faces by the preceding assertion. Joining the arcs at $x$ gives a disk-separating arc with edges into $H$ on both sides at $x$, again impossible.

Split the rest of the augmented graph into bridges at the contacts, as in Appendix X. Each bridge interior is in one face of the piece. Thus any bridge in the bounded faces with more than one attachment uses just the pair $x,y$, for the unique possible $y$ above. If such a pair is needed, draw a slit through their common face from the boundary point $y$ to the interior point $x$. Cut open the disk along it, using two copies of $y$ at its mouth and retaining $x$ at the tip. No spring is cut in its interior; springs incident to $y$ pass to the appropriate copy. Now all contacts, counting both copies of $y$, are on the disk boundary. Use circular planar synthesis on at most $k+1$ contacts. Gluing back the two sides of the slit identifies only the two $y$ copies among the marked variables, and restores exactly the former energy by setting their displacements equal and summing their forces. One may leave a thin lens along the slit for the $x,y$ bridges. Each such bridge, with the rest of the graph set aside, is a disk graph with these two contacts on its boundary by the connected-interior argument of Appendix X; they fit in parallel in that lens.

If no pair bridge is needed, apply the one-puncture theorem of Section C.5 to the piece with $x$ protected. This uses at most $(k-1)(k-2)+1$ springs for at least two exterior contacts. For just one exterior contact a single equivalent spring suffices; a piece with only one contact has zero static response. In both constructions, outer-face bridges can occupy the other side of the enclosing disk in their old order, and bridges with a single attachment in a bounded face can occupy separate sectors at that attachment. All bridges are kept, including any portion of the auxiliary wheel. The augmented embedding therefore gives the required disk embedding. The stated bound covers both constructions.

### Y.3. Rank two without private terminal columns

Suppose $r=b=2$. Let $a,b',c$ be three terminals with nonzero diagonal entries in $S_0$ such that all three off-diagonal entries of $A$ among them vanish. On this class Q18 is decidable with no mass budget, even when every entry of $S_0$ is positive. Here the letter $b'$ denotes a terminal, not the coupling rank. The proof gives the spring bound $d\binom{n+3}{2}(n+4)^2$ with $d$ as in Appendix Y.

In the minimal coordinates of Section E, let $w_i$ be the coefficient row of positive site $i$ after undoing its mass square root. Its transfer row is $w_i(zI+\Lambda)^{-1}C_0$, and its coupling per unit physical mass to terminal $t$ is $w_i(C_0)_{:t}$. The rows $w_i$ are in a two-dimensional space and satisfy $w_i\Lambda^{-1}C_0\mathbf1=1$. They span the full two-dimensional space since the visible-space map is an isometry followed by invertible row rescaling. Hence their convex hull is a nondegenerate segment of an affine line. The three coupling functionals at the specified terminals are nonnegative and none vanishes identically on that segment. A zero can occur only at an endpoint, with at most one endpoint per functional. All sites in the relative interior therefore couple to all three terminals.

There can be at most **one site** coupling to all three. By Lemma L.2 the incidences are a bipartite disk minor with those three terminals still on the boundary. Two such sites together with an exterior hub joined to the three terminals would give a $K_{3,3}$ minor on the sphere. Thus, throughout the original graph, there are at most three distinct coefficient rows: the two endpoint possibilities and at most one further row. Static rows distinguish them since $\Lambda^{-1}C_0$ has rank two.

Within each massive terminal-deleted component, locate the sites of each type in one record as in Appendix Y if it has at least three attachments. Each edge record now has at most three distinct types. Tying equal types produces a static Laplacian with at most five marked vertices including its two endpoints. Appendix P realizes it with the prescribed two outer endpoints and at most one additional massless site. Vertex records have only one static row and hence one type. Components with just two attachments admit the same five-mark construction directly; with one attachment all mass sites there have identical static row and hence one type. These replacements preserve the full marked static energy with each type tied inside the component, and the true displacement rows justify that substitution. We have at most three positive representatives per component.

In the resulting graph the reduced mass-to-terminal couplings are precisely the sums over the original sites of each type. No couplings between the three specified terminals arise on static elimination with representatives kept: their original pair stiffnesses were zero, and tying positive sites does not change entries between two distinct terminal variables. Consider any remaining massless component $H$ in this replacement. It can touch at most one of the three terminals. Choose two of them that are not contacts. Every contacting mass that couples to at least one of these two has a direct or single-component path to it outside the graph of $H$ and its contacts, so lies on the exterior face of $H$. There is at most one type that couples to neither, since even one of these nonzero affine functionals can vanish at at most one point of the segment. There is only one representative of that type here. The argument uses all three terminals of the original input even if some are not attachments of this particular terminal-deleted component. Consequently at most one contact of $H$ fails the exterior-face test. Section Y.2 applies with at most $n+3$ contacts.

Reduce the number of static summands on these marks by conic Carathéodory as in Appendix X, retaining at most $\binom{n+3}{2}$ terms; a prior choice of a common face stays available in the stand-alone piece. When replacing several pieces successively, a re-embedding could change the common face of a later piece. To preserve the hypothesis, keep its original stand-alone drawing, up to reflection, during each bridge insertion in Y.2. More explicitly, every other unmarked component is contained in just one rest bridge with its internal edges intact (its contacts in the current piece's contact set may be bridge attachments). Placing that bridge in a disk uses its old sphere drawing with a chosen face as outer and a homeomorphism, possibly reversing orientation. Thus the property that some face contains all but at most one of its contacts persists. Inserting single-contact bridges also permits their old drawings. The argument applies equally to exterior-face bridges: their former union drawing is inserted on the exterior side with the original boundary contact order. The bound in Y.2 gives at most $(n+4)^2$ springs per retained static summand. Apply Section 9.2 to the original additive component responses, including the static terms, to obtain the claimed total bound. Finite real algebraic synthesis on disk graphs now decides all inputs in the stated class.

For a three-terminal example, give two sites unit masses, join them by a unit spring, join the first to all three terminals by unit springs, and join the second just to terminal 1 by a unit spring. Place the second site alongside the spoke to terminal 1. The two coupling rows are $(1,1,1)$ and $(1,0,0)$, and the normalized stiffness has diagonals $4,2$ and off-diagonal $-1$. Hence $r=b=2$, $A=\operatorname{diag}(2,1,1)$, and every entry of $S_0$ is strictly positive. All three terminals meet the hypotheses of Y.3, while no pair of columns satisfies the orthogonality hypothesis of Appendix Y.

## Appendix Z. Sign changes at the boundary and the exact rank-two leading moment

For a real vector on the cyclically ordered terminals, omit zero entries and count changes of sign around the resulting circle, counting zero changes for the empty vector. For every disk realization with $b=\operatorname{rank}S_0>0$,
\[
  \text{every }v\in\operatorname{im}S_0\text{ has at most }2(b-1)
                  \text{ circular sign changes}. \tag{Z.1}
\]
This is a finite rejection test: enumerate alternating terminal subsequences and check linear feasibility for a vector in the given range with the prescribed strict signs on that subsequence. No information about the number of hidden sites or their eigenvalues is needed.

**Proof.** At any fixed $z>0$ the transfer matrix on the positive interior masses is $M^{-1/2}(zI+K)^{-1}B$. Its row space equals that of $B$, hence $\operatorname{im}S_0$. Select $b$ actual sites whose transfer rows span it. Any $v$ in that space can be produced, up to the common force sign, by injecting signed forces at these $b$ interior sites with all terminals held at zero. This follows by transposing the Dirichlet solution formula, using symmetry of the original spring–mass matrix; it remains true with massless interior sites present. Write $\phi$ for the resulting interior potential and use the output sign $v_t=\sum_i k_{ti}\phi_i$.

Each strictly positive connected component of $\phi$ contains a positive injection. Sum its site equations: the mass terms are nonnegative, and at least one spring leaves the component for a nonpositive vertex or a grounded terminal, giving a strictly positive outward sum. The same argument after sign reversal applies to every negative component. Thus there are at most $b$ signed components altogether. Each positive output terminal has a spring entering a positive component, and each negative output has one entering a negative component.

Take an alternating subsequence of $2h$ boundary terminals. Choose one such incident spring per terminal and contract each used signed component to a distinct center, keeping just those springs. The resulting stars have a disk embedding, and each center sees only one sign. If $h=1$, at least two centers are needed. For $h\ge2$, add a rim cycle on the $2h$ terminals in order. If there are $m$ centers, Euler's formula gives $2h-m+1$ interior faces. Every interior face needs a rim edge since the stars without the rim form a forest. A face with just one rim edge would have a walk in the stars joining its two oppositely signed endpoints, impossible. Every rim edge borders just one interior face, so $2(2h-m+1)\le2h$. Hence $h+1\le m\le b$, proving (Z.1).

**Converse for the first proper coefficient at rank two.** A real algebraic symmetric matrix $S$ of rank two occurs as
\[
     \lim_{z\to+\infty} z\,[A+zD-W(z)]
\]
in the prescribed order for some allowed network, with $A,D$ and all subsequent coefficients free, if and only if $S$ is positive semidefinite, is entrywise nonnegative, and satisfies (Z.1) for $b=2$. There is a construction with just two positive interior masses, both of unit mass. This is an exact projection of the synthesis problem onto one input coefficient.

Necessity follows from $S=B^{\mathsf T}B$ and (Z.1). For sufficiency take an algebraic Gram factor with two rows. Its nonzero column vectors make pairwise angles of at most a right angle. Relative to one nonzero vector their angles can be taken in $[-\pi/2,\pi/2]$; the two extreme angles differ by at most $\pi/2$ by the same pairwise condition. An orthogonal basis using the extreme direction and its perpendicular therefore gives nonnegative columns $(x_t,y_t)^{\mathsf T}$. This basis can be chosen algebraically by testing the finitely many column directions and perpendiculars. Put $c_t=x_t+y_t$ and $p_t=x_t/c_t$ for $c_t>0$.

Between a maximum and a minimum of $p_t$, the values are nonincreasing along each of the two circular arcs going from that maximum to that minimum. Otherwise an increase along one arc provides a threshold $u$ strictly between the two values, with the maximum above and the minimum below. The four positions give alternating signs for $c_t(p_t-u)=(1-u)x_t-u y_t$, a vector in the range of $S$. This contradicts (Z.1). Rank two guarantees that the maximum and minimum differ. Assign the extremizing terminals to just one of the arcs so all nonzero columns are assigned once.

Make two disjoint spring paths between marked sites $L,R$, one along each arc. They will carry the two unit masses. On each path use one intermediate site per distinct assigned level strictly between $1$ and $0$, in decreasing order $1=p_0>p_1>\cdots>p_m>p_{m+1}=0$ from $L$ to $R$. An assigned terminal at level $1$ or $0$ gets a direct spring of stiffness $c_t$ to its corresponding endpoint. At an intermediate level $i$ let $C_i$ be the sum of its assigned $c_t$. First give the path provisional conductances $g_{i,i+1}=\theta/(p_i-p_{i+1})$ with any rational $\theta>0$. Then $p$ is harmonic at the intermediate sites. Solve the scalar Dirichlet equations
\[
 h_0=h_{m+1}=1,\qquad
             \sum_{j\sim i}g_{ij}(h_i-h_j)=C_i .
\]
The path maximum principle gives $h_i\ge1$. Use actual path stiffnesses $g_{ij}h_i h_j$ and attach terminal $t$ at its intermediate level $i$ by stiffness $c_t h_i$.

With the terminals held at zero and $L,R$ independently driven, the intermediate site's responses to unit drives at $L$ and $R$ are $p_i/h_i$ and $(1-p_i)/h_i$. For the first of these, its site force is the sum of $p_i[\sum_jg_{ij}(h_j-h_i)+C_i]$ and $h_i\sum_jg_{ij}(p_i-p_j)$, both zero; the second follows with $1-p_i$. Consequently the statically reduced couplings of terminal $t$ to $L,R$ are exactly $c_t p_t=x_t$ and $c_t(1-p_t)=y_t$. The two paths bound a lens; their ordered groups of pendant springs reach the outer terminals without crossing. Members of a group at the same level fan out in their assigned order. Empty paths use a direct spring and parallel springs may be summed. Any zero column terminal can be connected by terminal-to-terminal springs along a thin boundary collar, which cannot change these reduced couplings. Now $B$ has the desired two rows because the two masses are one, and $B^{\mathsf T}B=S$. All operations are algebraic. The proof leaves the polynomial part and the subsequent proper moments unspecified, so applying it to a given full response certifies only this coefficient.

For example take four terminal columns alternating between $(2,1)^{\mathsf T}$ and $(1,2)^{\mathsf T}$. Their Gram matrix has rank two and every entry is positive. The difference between the two Gram-factor rows has signs $+,-,+,-$, ruling out this leading coefficient in every disk network. The same columns in the cyclic order $(2,1),(2,1),(1,2),(1,2)$ pass the test and the two-path construction realizes the reordered coefficient.

### Z.1. All proper coefficients for two simple rank-one modes

Suppose the *whole* proper part is prescribed as
\[
 F(z)=\frac{aa^{\mathsf T}}{z+\alpha}
              +\frac{cc^{\mathsf T}}{z+\beta},\qquad
       0<\alpha<\beta,
\]
with linearly independent real algebraic vectors $a,c$. Allow the polynomial spring coefficient $A$ to be chosen; any prescribed nonnegative diagonal terminal mass $D$ can be added afterwards. The following decides whether some circular planar network has exactly this $F$, and constructs such a network. Call a terminal active when $(a_t,c_t)\ne(0,0)$.

First require a choice of sign with $a\ge0$, entrywise nonnegativity of $S_0=aa^{\mathsf T}+cc^{\mathsf T}$, and the rank-two sign test (Z.1). All are necessary. For the first, each connected block of the normalized positive-mass Dirichlet matrix has a simple smallest rate with a positive eigenvector and nonzero, nonnegative terminal coupling. Its smallest rate is visible. Thus each block contributing at the overall smallest rate $\alpha$ contributes a nonnegative rank-one matrix there.

**Every active terminal sees the slow mode.** If $a_t>0$ at every active terminal, the three tests just given are sufficient. Begin with columns $(a_t,c_t)^{\mathsf T}$ and the spectral matrix $\operatorname{diag}(\alpha,\beta)$. Choose an orthonormal coordinate system that makes the columns nonnegative and places the first spectral axis strictly inside the positive quadrant. To see existence, their angles occupy $[l,u]\subset(-\pi/2,\pi/2)$ with $u-l\le\pi/2$. An interval of length $\pi/2$ containing $[l,u]$ can have its left endpoint in $(-\pi/2,0)$: intersect this interval of choices with $[u-\pi/2,l]$. This includes the tight case $u-l=\pi/2$. One can obtain algebraic coordinates by real algebraic feasibility for the orthogonality and sign conditions. Write $B,K$ for the data in these coordinates. Now $K=\beta I-(\beta-\alpha)ee^{\mathsf T}$ with $e>0$, $\|e\|=1$, so $K_{12}<0$ and $v=K^{-1}B\mathbf1>0$.

Apply the two-path construction above with $x_t=v_1B_{1t}$, $y_t=v_2B_{2t}$. The circular sign test still applies to these rows. In the two provisional paths choose positive $\theta_1,\theta_2$ summing to $-v_1v_2K_{12}$. Each path contributes *exactly* $\theta_i$ to the statically reduced stiffness between $L,R$: under the unit right drive and zero left drive the outgoing left force has magnitude $g_{01}h_1(1-p_1)/h_1=\theta_i$, including the direct-edge case. After giving the two sites masses $v_1^2,v_2^2$, their normalized terminal coupling is $B$ and their normalized off-diagonal stiffness is $K_{12}$. The two diagonal entries agree with $K$ by the spring row sums $Kv=B\mathbf1$. Thus this network has the prescribed whole $F$.

The construction computes the constant coefficient it consumes. For two distinct terminals $i,j$ on the same path of conductance parameter $\theta$, their induced pair stiffness in $A$ is
\[
       -A_{ij}=\min(x_i y_j,x_j y_i)/\theta ,
\]
with zero between different paths, before any added terminal-only springs. Indeed the Green matrix of the provisional Dirichlet path at levels $p_i,p_j$ is $\min(p_i,p_j)(1-\max(p_i,p_j))/\theta$. This follows by the two linear pieces of the unit-current potential in resistance coordinates on the interval. The actual path Dirichlet block including the grounded terminal springs is its congruence by $\operatorname{diag}(h_i)$, by the equation for $h$. The two factors $h$ cancel the corresponding factors in the terminal couplings. This also gives the formula for different terminals sharing the same level or attached directly at an endpoint. Terminal pairs on neighboring boundary sites may receive additional springs in an exterior collar.

**Some active terminal does not see the slow mode.** In this case also test whether $c$ can be chosen nonnegative and whether the two stars with attachment sets $\operatorname{supp}a$ and $\operatorname{supp}c$ can be drawn together in the disk with distinct interior centers and the prescribed order. This is a finite graph embedding test. These additional conditions are necessary and sufficient. Indeed a terminal-deleted component contributing at $\alpha$ has exactly $\operatorname{supp}a$ as its attachment set: its slow coefficient is a positive multiple of $aa^{\mathsf T}$ by positive semidefinite addition and global rank one, and its slow vector is positive precisely on its attachments. It cannot contribute at $\beta$, since every nonzero contribution there must have range spanned by $c$, which is nonzero outside that attachment set. Thus each contributing component is slow-only or fast-only. A fast-only component likewise has a positive slow eigenvector of its own, with attachment set $\operatorname{supp}c$, forcing the sign condition on $c$. Retain one component of each kind and contract its connected interior to a star center to see the required simultaneous drawing. Conversely each nonnegative rank-one coefficient $dd^{\mathsf T}$ at rate $\lambda$ can be realized by a single mass $(\mathbf1^{\mathsf T}d/\lambda)^2$ and springs $(\mathbf1^{\mathsf T}d/\lambda)d_t$ to its attachment terminals. Use the two-star drawing and join any disconnected parts by boundary-neighbor springs, which leave $F$ unchanged.

**A five-terminal realization.** Take $K$ with diagonals $2$ and off-diagonals $-1$, and
\[
       B=\begin{pmatrix}1&2&3&2&1\\3&2&1&1&2\end{pmatrix}.
\]
Here $v=(9,9)^{\mathsf T}$, and the levels in terminal order are $1/4,1/2,3/4,2/3,1/3$. Use the descending lists $(3,2,1)$ and $(4,5)$ and take $\theta_1=\theta_2=81/2$. With zero terminal masses the resulting network realizes $A-B^{\mathsf T}(zI+K)^{-1}B$, where the only nonzero pair stiffnesses in $A$ are $w_{12}=w_{23}=4$, $w_{13}=w_{45}=2$, and its diagonal is $(42,44,42,29,29)$. All leading Gram entries are positive, and the high-frequency spring support has no independent triple. For a separately prescribed general $A$, the formula for this construction is a realizable choice; the proof does not assert that every other allowable static part can be obtained by these two paths.

### Z.2. A decision for the full response from the support spaces of the individual residues

Here the constant coefficient $A$ is prescribed. The test works with any number of distinct rates and any residue ranks. In particular, in the last case of Z.1, where an active terminal misses the slow mode, it decides Q18 with the **entire input** fixed.

For each nonempty terminal subset $U$ and visible rate $\mu$, compute
\[
 E_\lambda(U)=\operatorname{im}R_\lambda\cap\{v:v_t=0\text{ for }t\notin U\}
\]
at each rate. Consider each vector $p\in E_\mu(U)$ which is strictly positive on $U$ and normalized by $\mathbf1^{\mathsf T}p=1$. For every such triple $(U,\mu,p)$ require at least one of the following:

1. $E_\lambda(U)\subseteq\operatorname{span}p$ for every $\lambda>\mu$.
2. $|U|=2$ and at most one $\lambda>\mu$ has $E_\lambda(U)\ne0$.

Empty families of $p$ impose no condition. This universal test is effective by linear algebra and real algebraic feasibility, including the dependence on $p$. Whenever the test passes, bounded disk graph enumeration decides Q18 and returns an algebraic witness on success.

**Proof.** Work in any realization, leaving terminal masses aside. A connected component of the interior with at least one positive mass has a nonempty attachment set $U$. Eliminating its massless sites yields a connected reduced graph on its positive masses when the terminal vertices are omitted: every interior path through massless sites between successive positive masses induces a positive spring. Each attachment terminal has positive coupling to some mass by following an interior path to the first positive mass. Thus the smallest eigenvalue $\mu$ of the normalized Dirichlet matrix is simple with a strictly positive eigenvector. Its terminal residue is a positive multiple of $pp^{\mathsf T}$ with $p$ strictly positive precisely on $U$. The residue is visible globally. Indeed at every rate the component residues add as positive semidefinite matrices, and each summand's range is contained in the range of that sum, by the kernel identity for a sum of positive semidefinite matrices. As every local residue also vanishes off $U$, its range is contained in $E_\lambda(U)$.

Under condition 1 all residues of this component have range on the same line. Its entire response, including its constant part, can be realized on its own ordered terminals by Appendix J. For $|U|=1$ the same bound follows directly: the one-pole carrier (J.1) is one spring of stiffness $c$ to a mass $c$, and Section J.2 restores the local rates. Under condition 2 the component has at most two visible rates and admits the bound of Appendix C or D. Static components use ordinary circular planar synthesis. These are existence bounds even if the original component parameters and its individual residues are transcendental: the reductions and size proofs work over the reals. Only the final feasibility problem on the rational global input needs algebraic witnesses.

For explicit enumeration put $s=\#\{\lambda\}$, $d=(s+2)n(n+1)/2$, and $N=s[1+n^2(n(n-1)+1)]+n+6$ for $s\ge1$. Each replacement uses at most $N$ vertices including its attachments, by the bounds just cited. Retain at most $d$ original summands with scaling by Section 9.2, drawing their replacements in disjoint tree neighborhoods as in C.6. Include direct terminal springs among the static summands. At most $n+dN$ vertices suffice in total. Static rank $n-1$ ensures connectedness when searching on inputs that satisfy the elementary tests. Section 7 gives termination and parameter extraction.

For the last case of Z.1, any prospective slow component at $\alpha$ has $U=\operatorname{supp}a$. The rank-one space at $\beta$ intersects the corresponding coordinate subspace trivially because $c$ has a nonzero entry outside $U$. Fast-only components meet condition 1 vacuously. More generally, if the residues all have rank one and any later residue with support contained in the support of a nonnegative earlier residue is collinear with that earlier residue, condition 1 holds at every triple. This allows partially overlapping attachment sets of arbitrary sizes.

**A four-rate benchmark.** In cyclic order $1,\ldots,6$ take three stars on $U_1=\{1,2,3\}$, $U_2=\{3,4,5\}$ and $U_3=\{5,6,1\}$, with unit spokes at every terminal and terminal masses zero. Give their centers masses $1,3/2,1$ respectively. Attach a leaf of mass one by a unit spring at the first center. Each star fits on the side of its three consecutive ports, and the three pieces meet only at terminals. Write $u_j$ for their indicator columns. The constant coefficient is $A=\operatorname{diag}(2,1,2,1,2,1)$, and direct elimination gives
\[
 A-W(z)=\frac{z+1}{z^2+5z+3}u_1u_1^{\mathsf T}
       +\frac{2/3}{z+2}u_2u_2^{\mathsf T}
       +\frac{1}{z+3}u_3u_3^{\mathsf T}.
\]
The first scalar contributes two distinct rates, each with a positive residue, since its positive rate roots straddle $1$. The three different supports are incomparable by inclusion, so every prospective component in the input test satisfies condition 1. Here $r=4>b=3$, and the proper interaction graph contains triangles. The criterion decides the full response for any separately supplied rational $A$ with these same proper coefficients.

## Appendix AA. Three active terminals, two modes, and the prescribed static coefficient

**Three-port lemma.** Consider a connected terminal-deleted component with $1\le q\le3$ attachments, zero terminal masses, and local proper dimension at most two. Its full response, including its constant coefficient, has a disk realization with at most two positive interior masses and no massless interior vertices. The same holds, with just one positive interior mass, for a component with just one visible rate. All its attachments occur in their prescribed order.

Write $A$ for its constant coefficient. With one visible rate $\gamma$, the residue is $dd^{\mathsf T}$, $d>0$ on the attachments, by the positive lowest eigenvector argument in Z.2. Take the one-mass star of Z.1 and add terminal springs of stiffness $-A_{ij}$ on the distinct pairs with $A_{ij}<0$. The star has diagonal constant coefficient, and the diagonal after these additions is correct because $A\mathbf1=F(0)\mathbf1$. With two visible rates $\alpha<\beta$ the two rank-one residues are $aa^{\mathsf T},cc^{\mathsf T}$, and $a$ is strictly positive on every attachment. If the two vectors are collinear, the one-mass carrier and Section J.2 with $s=2$ give two positive masses, one on a pendant spring. The carrier is a star with the required terminal springs since there are at most three attachments.

Suppose instead that $a,c$ are independent. In the spectral plane, the nonzero columns $(a_i,c_i)^{\mathsf T}$ have angles in an interval $[l,u]\subset(-\pi/2,\pi/2)$ of width at most $\pi/2$, by entrywise nonnegativity of $S_0$. There is a quadrant containing them with the slow axis **strictly** inside and at least one terminal column **on its boundary**. If $l<0$, take the interval $[l,l+\pi/2]$. Otherwise $u>0$, and $[u-\pi/2,u]$ works. This uses independence in the second case to rule out $u=0$. The bounding ray is the direction of an actual column, so normalization and a perpendicular give algebraic coordinates for algebraic data.

In this basis the spectral matrix $K$ has strictly negative off-diagonal by Z.1, and the coupling matrix $B$ is nonnegative. Put $v=K^{-1}B\mathbf1>0$. Give the two interior sites $x,y$ masses $v_1^2,v_2^2$, join them by a spring $-v_1v_2K_{12}$, and use terminal spokes $v_jB_{ji}$ at site $j$, omitting zeros. Use direct terminal springs $-A_{ij}$ as above. The row sums $Kv=B\mathbf1$ and $A\mathbf1=B^{\mathsf T}v$ give all the diagonals. Schur complementation gives exactly $A-B^{\mathsf T}(K+zI)^{-1}B$.

At most two terminals couple to both sites, since the column on the quadrant boundary couples to only one. For two shared terminals $i,j$ draw the cycle $x,i,y,j,x$ and put the spring $xy$ inside; a private terminal attaches on the outside at its unique site. For one or zero shared terminals use the triangle $x,i,y$ with its pendant terminals, or the tree of two stars joined at their centers. In each case all terminals are cofacial. With at most three terminals any requested cyclic order is obtained up to rotation and reflection. Every direct terminal spring fits in a boundary collar because each pair is consecutive. This proves the lemma, including arbitrary nonpositive off-diagonals of the prescribed $A$ compatible with the row sums. A purely static component on at most three attachments uses only its direct reduced springs.

**Input consequences.**

* For $n=3$ and total proper dimension at most two, Q18 has a terminating decision with its given $A$ and $D$. For two simple independent modes with slow vector positive on the active terminals, the elementary spectral, sign and static connectivity tests suffice: the construction in the lemma works directly on the whole input. An inactive terminal needs only its prescribed direct terminal springs. If some active terminal misses the slow mode, the two-star case of Z.1 applies; both stars can be drawn together since they have at most two common attachments among three terminals and each has an attachment. More explicitly, with two common attachments use the four-cycle above and put any private leaf outside; with at most one common attachment their union is a forest. Restore $D$ and the prescribed pair springs along the rim. The static rank test restores connectedness. Appendix J decides total coupling rank one. Appendix C covers a single pole of any residue rank.
* More generally, with arbitrary $n$, suppose there are at most two visible rates, at most three active terminals, and, in the two-rate case, the residue at the faster rate has rank one. **There is no rank restriction on the slow residue.** Each massive component attaches only to active terminals, since its terminal coupling is nonzero on each attachment and the local leading coefficients add positively. Its slowest residue has rank one, and any nonzero faster residue has range in the range of the global faster residue. Thus every massive component meets the lemma. A static component can meet arbitrarily many inactive terminals; use circular planar static synthesis on it. Positive rescaling and the tree neighborhoods of C.6 retain the prescribed cyclic order and static coefficient even in the presence of inactive terminals. In particular this gives an exact decision for three terminals and two rates whenever the faster residue has rank one.
* The same bound applies at arbitrary terminal and pole counts under the test of Z.2 enlarged by a third alternative: $|U|\le3$, and among the $E_\lambda(U)$ with $\lambda>\mu$ at most one is nonzero and that space has dimension at most one. The proper dimension of any such component is at most two. All arguments of Z.2, including its bound $n+dN$ and its exact algebraic extraction, apply verbatim with the three-port lemma as the replacement for the third alternative.

**Benchmark with slow residue of rank two.** Take terminal order $1,2,3$. In the spectral basis of one connected component put $a=(2,2,2)^{\mathsf T}$ at rate $1$ and $c=(-1,0,1)^{\mathsf T}$ at rate $3$. Add a second component consisting of a single mass $1$ joined only to terminal 2 by a unit spring; it contributes $e_2e_2^{\mathsf T}$ at rate $1$. Prescribe the three direct pair stiffnesses $(w_{12},w_{23},w_{31})=(1,2,3)$. With zero terminal masses the resulting rational input is
\[
 W(z)=
 \begin{pmatrix}16&-1&-3\\-1&16&-2\\-3&-2&17\end{pmatrix}
 -\frac{aa^{\mathsf T}+e_2e_2^{\mathsf T}}{z+1}
 -\frac{cc^{\mathsf T}}{z+3}.
\]
The spectral dimension is three. Use basis vectors $(2,-1)/\sqrt5,(1,2)/\sqrt5$ for the first component. Its coupling columns become $(5,0),(4,2),(3,4)$ divided by $\sqrt5$. Terminal 1 is private; terminals 2 and 3 give the cycle in the lemma. The one-terminal component fits beside terminal 2 and the three prescribed pair springs fit along the rim. The three proper terminals form a clique, and the global faster residue couples only terminals 1 and 3. The proof deals with the prescribed pair springs on this input directly.

### AA.1. A 17-vertex bound and the remaining three-terminal case

For exactly three terminals and at most two rates with a rank-one faster residue in the two-rate case, at most **14 positive interior masses**, zero massless interior vertices, and the three terminals suffice. For two rates with arbitrary residue ranks, the same argument isolates the only component requiring a new size bound: one component on all three terminals with a rank-one slow residue and a faster residue of rank at least two.

In any disk realization at most one terminal-deleted component touches all three terminals; contracting two such components and adding an exterior hub gives a $K_{3,3}$ minor. For a massive component touching all three, the lemma realizes it with at most two masses when its faster residue has rank at most one. This also covers a component with only one visible rate even if it is the global faster rate. Its pair stiffnesses in $A$ can all be set aside for the final rim.

Assign every other massive component to its pair of attachment terminals, assigning a singleton to either incident pair. For each of the three pairs sum just the proper terms assigned to it and call the resulting positive-resolvent term $F_J$. Give this pair the diagonal constant coefficient $\operatorname{diag}(F_J(0)\mathbf1)$. This defines a scalar two-terminal system with arbitrary wiring: statically reduce the assigned original components onto terminals and masses, use their massive-site blocks and terminal spokes, and keep only these springs. This yields precisely the indicated diagonal coefficient by the row sums. If $F_{J,12}(0)>0$ the pair system is connected after omitting unused sites. Appendix D's two-rate necessity uses only this unrestricted scalar system, and its synthesis needs at most four positive masses with no massless sites. If only one rate occurs, factor its nonnegative $2\times2$ positive semidefinite residue into at most two nonnegative columns by triangular Cholesky, and use a star per column. If $F_{J,12}(0)=0$, no contributing connected massive block meets both terminals, by inverse positivity at zero. There are only the scalar singleton residues at each of the two rates; one leaf per terminal and rate uses at most four sites. An empty pair needs none.

Put the three pair networks into disjoint boundary collars, one along each side of the boundary triangle. A triple component goes in the central disk, meeting the collars only at its three attachment vertices. Add the original pair springs $-A_{ij}$ in the rim collars and restore $D$. The resulting terminal diagonal is fixed by $A\mathbf1=F(0)\mathbf1$ and the assigned off-diagonals. Static rank supplies connectedness. The bound is $2+3\cdot4=14$ interior masses. In the arbitrary-rank two-rate case the pair reductions still apply in full. The unknown triple component retains its own static coefficient if its realization consumes terminal pair stiffnesses; the remainder on the rim is nonnegative. Thus bounding that single type of component uniformly for three-port two-rate inputs would finish that entire input class.

### AA.2. A finite synthesis test for a higher-rank faster residue

For a three-terminal input with two visible rates $\alpha<\beta$, suppose the slow residue is $aa^{\mathsf T}$ with $a>0$. Put $S=aa^{\mathsf T}+R_\beta$. In addition to the elementary necessary conditions, consider the positive semidefinite matrix
\[
 G=\begin{pmatrix}1&a^{\mathsf T}\\a&S\end{pmatrix},
\]
with indices $h,1,2,3$. If the Schur complement of **some terminal diagonal** $S_{kk}>0$ in $G$ is entrywise nonnegative, the full response has a realization with at most four positive interior masses and no massless interior sites, for any prescribed admissible $A,D$. This test allows $R_\beta$ to have rank three and all its off-diagonal entries to be negative.

Indeed $G$ is entrywise nonnegative by the sign conditions and positive semidefinite by its Schur complement $R_\beta$ at $h$. Use the chosen terminal as the first Cholesky pivot. The remaining three-by-three matrix is doubly nonnegative, so D.3 gives a permutation and nonnegative triangular factor for it, also if singular. Together they give a nonnegative factor $[u\;B]$ with Gram matrix $G$, in the original column order. Thus $\|u\|=1$, $B^{\mathsf T}u=a$ and $B^{\mathsf T}B=S$. Take $K=\beta I-(\beta-\alpha)uu^{\mathsf T}$. It gives exactly the two prescribed residues. For $v=K^{-1}B\mathbf1$, every used factor row has $v_i>0$: the inverse is $I/\beta+(1/\alpha-1/\beta)uu^{\mathsf T}$, and $u^{\mathsf T}B\mathbf1=a^{\mathsf T}\mathbf1>0$. The usual masses $v_i^2$, terminal spokes $v_iB_{it}$ and inter-mass springs $-v_i v_jK_{ij}$ give this realization. Only rows at or before the pivot $h$ can have a nonzero $u_i$ and thus inter-mass edges. Label the three terminals by their relative pivot order $1,2,3$. The following drawings of the possible full triangular supports verify planarity, including all their subgraphs.

* If $h$ is last, put the first mass inside the boundary triangle and join it to all three terminals. Put the second in the sector between terminals 2 and 3, joining it to both and to the first mass. Put the third in the triangular face on terminal 3 and the two masses and join it to all three. The fourth goes in the face on the first three masses, joining just those masses. This contains the entire required mass clique and all terminal incidences.
* If $h$ is third, the first three masses fit as above. The fourth attaches only to terminal 3 and fits beside it.
* If $h$ is second, only the first two masses may be joined to one another. Draw these two as above; the third has spokes to terminals 2 and 3 and fits in their boundary collar. The fourth is a leaf at terminal 3.

Any input terminal order is achieved by rotation and reflection. Add the three prescribed direct terminal springs along the rim; the force row sums verify the complete constant matrix as in the lemma. The factorization uses only algebraic arithmetic and square roots.

One sufficient condition for the pivot test is $a=Sd$ for a vector $d\ge0$. Indeed D.3 gives a first pivot for $S$ with nonnegative Schur complement on the remaining terminals; their residual entries against $h$ are that same Schur complement times the corresponding coordinates of $d$. For a benchmark take $a=\mathbf1$, $S=3I+\mathbf1\mathbf1^{\mathsf T}/2$, rates $1,2$, $A=(15/4)I$, and $D=0$. Here $d=(2/9)\mathbf1$, and the faster residue $3I-\mathbf1\mathbf1^{\mathsf T}/2$ is positive definite. The construction meets the spectral lower bound of four positive masses. The pivot test is sufficient; a negative pivot test does not reject a general input.

There is also a planar factor test that works when **every terminal pivot fails**. In any cyclic order of $h,1,2,3$, seek $G=bb^{\mathsf T}+\sum_e G_e$ with $b\ge0$ and each $G_e$ a doubly nonnegative two-by-two block on a rim edge (extended by zeros). This is a fixed semialgebraic test. Triangular factorization of each block and combination of singleton factors at the same label give at most one full factor row, one pair row per rim edge, and one singleton row per label. With the resulting $[u\;B]$ use the same $K$ and $v$. Realize its inter-mass edges with one massless hub $h$: join row-site $i$ to $h$ by stiffness $(\beta-\alpha)(u^{\mathsf T}v)u_i v_i$. Eliminating $h$ gives the desired products by (D.18). The full factor row is a star center on the four labels, each pair row subdivides its own rim side, and singleton rows are leaves. This is a wheel drawing with all three original terminals on one face, even when a spoke or rim side is unused. The fourth label $h$ can be kept inside the disk by bringing its boundary curve only to the three terminals. The constant-coefficient springs fit in the boundary collar.

For an exact instance take $G$ with diagonal $1$, cyclic neighbors $3/4$, and opposite entries $17/32$ in the order $h,1,2,3$. For each possible pivot its two neighbors have residual entry $17/32-(3/4)^2=-1/32$. Yet one factor row equal to $\sqrt{17/32}$ on all four labels, pair rows equal to $\sqrt{7/32}$ on their respective rim edges, and singleton rows $\sqrt{1/32}$ give exactly $G$. This is positive definite by the singleton terms. Its first column gives $a$, and the lower block gives $S$, so $R_\beta=S-aa^{\mathsf T}$ has rank three. Rates $1,2$, zero terminal masses, and $A=\operatorname{diag}((aa^{\mathsf T}+R_\beta/2)\mathbf1)$ give a rational full-response benchmark. Neither of the two factor tests has been proved necessary for a general three-port component.

## Appendix AB. A sharp five-mark static test with three prescribed outer terminals

Mark three boundary terminals and two distinct interior sites $x,y$ in a connected static network. Write $w_{ij}=-S_{ij}$ for the pair stiffnesses of the full five-mark Schur complement. Consider a prescribed connected Laplacian with nonnegative pair stiffnesses. Put $f_i=w_{ix},g_i=w_{iy}$ for the three outer terminals. When $f,g$ are positively proportional, the following is **necessary and sufficient** for a disk realization preserving all five displacements and the three prescribed outer terminals:
\[
 \exists\,i\ne j\text{ outer}:\qquad
 w_{xy} w_{ij}\ \ge\ \min(f_i g_j,g_i f_j).                 \tag{AB.1}
\]
On success at most one extra massless vertex suffices. The sufficiency works for arbitrary $f,g\ge0$. The necessity proved here uses their proportionality. This concerns the full marked energy, so $x,y$ retain their individual labels and can afterwards receive any prescribed masses.

**Construction.** Choose a pair $i,j$ in (AB.1), and set aside the third outer terminal $e$. On the four marks $i,j,x,y$ choose a pairing of minimum stiffness product from the three possible pairings. By (AB.1) one can choose either $(ix,jy)$ or $(iy,jx)$ as that pairing. Put its paired vertices opposite on a quadrilateral. Use Appendix P's four-mark construction, valid also for zero products. In this rim order $i,j$ are consecutive. Add $e$ and its incident springs on the opposite side as a fan. The triangular fan sector on the rim side $ij$ has all three prescribed terminals on its boundary. This yields the disk drawing even if some fan or rim springs have zero stiffness: select the sector with all auxiliary arcs present and retain the positive springs. All weights are algebraic for algebraic input.

**Necessity and a stronger obstruction at any terminal count.** The following proof allows $n\ge3$ exterior terminals. Call $i$ active if $f_i,g_i>0$, with $f,g$ positively proportional. There is a partition of the active terminals into two cyclic intervals (one may be empty) such that for distinct members of either interval
\[
                         w_{xy}w_{ij}\ge f_i g_j.           \tag{AB.2}
\]
In particular some pair among any three active terminals satisfies (AB.2). Two or fewer active terminals can be placed in separate intervals; pairs with an inactive terminal always satisfy the nonnegative-product inequality.

Assume at least three active terminals. The marks $x,y$ must belong to the same terminal-deleted component. Otherwise their components both reach the same three boundary terminals, and contracting their interiors and adding an outside hub on the three terminals gives a $K_{3,3}$ minor. All attachments of their component are active: follow an interior path from an attachment up to the first of the two marks, creating a positive reduced coupling. Other terminal-deleted components contribute only nonnegative pair stiffnesses on the exterior terminals. The interior connection from $x$ to $y$ gives $w_{xy}>0$.

The static harmonic-measure rows at $x,y$ with the outer terminals driven are identical. Indeed their two-site Dirichlet matrix $K$ has $K\mathbf1=(\sum f_i,\sum g_i)^{\mathsf T}$, so applying $K^{-1}$ to the proportional coupling rows gives the same probability row twice. Section C.3 places $x,y$ in one record of the harmonic drawing of their component. In a vertex record the interface is a single vertex. Neither mark can be this sole interface because the other would then have zero coupling to all the exterior terminals with both marks held. In an edge record there are two interface vertices and both marks lie in its interior. The two interface vertices have distinct global harmonic positions, so their static probability rows are linearly independent. The marks therefore also have identical *local* static harmonic rows for drives at the interface, by factoring their global rows through the local Dirichlet extension. Denote the common local probability column by $q$ (the one-interface case has $q=1$). The internal reduced pair stiffnesses from $x$ and $y$ to the interface are then $d_xq$ and $d_yq$, respectively: multiply the two identical local harmonic rows by the local two-site Dirichlet matrix and use its row sums. Both scalars are positive because both marks couple to the exterior. Static elimination within the record also gives a nonnegative direct $xy$ stiffness $\tau$.

The rest of the graph sees the record through at most two interface vertices. For the calculation one can make the inside copies of those vertices distinct from every exterior terminal by joining them to the original interface vertices by individual springs of stiffness $L$ and letting $L\to\infty$. The outside response on the terminals and the inside copies is well defined even if an original interface vertex was a terminal. Its physical graph consists of the original outside wiring with pendant leads in the former record, and has the inherited disk drawing. The full marked response converges to the original one: binding each pair of copies to equal potential gives exactly the original static energy, and compactness of potential minimizers proves convergence as in Appendix Q.

At finite $L$, let $t_i$ be the outside pair stiffness column from terminal $i$ to the copies, and let $H$ be the full positive definite Dirichlet block on the copies after separate static reductions and assembly. With $\langle a,b\rangle=a^{\mathsf T}H^{-1}b$ the final pair stiffnesses satisfy
\[
 \begin{aligned}
 f_i'&=d_x\langle t_i,q\rangle,&g_i'&=d_y\langle t_i,q\rangle,\\
 w_{xy}'&=\tau+d_xd_y\langle q,q\rangle,&
 w_{ij}'&=\kappa_{ij}+\langle t_i,t_j\rangle\quad(i\ne j),
 \end{aligned}
\]
where $\kappa_{ij}\ge0$ is from the outside wiring. Inverse positivity makes the unprojected products nonnegative. Orthogonally project the $t_i$ to $q^\perp$ in this inner product. Its dimension is at most one. Two projections with the same weak sign have nonnegative product. Expanding their inner product gives $w_{xy}'w_{ij}'\ge f_i'g_j'$ for that pair.

The signed projection coordinate is a fixed linear functional of $t_i$. It is therefore the terminal current, up to a common sign, when the exterior terminals are grounded and the one or two interface copies receive suitable fixed displacements in the outside graph. Its nonzero entries have at most two cyclic sign changes. Indeed every positive or negative potential component contributing a terminal current contains a copy of matching sign by the maximum principle. Four alternating terminal currents would yield two disjoint connected sets joining alternate pairs of boundary terminals, impossible in the disk. Assigning zeros to adjacent intervals gives the asserted partition for the finite-$L$ system, also when the projection vanishes identically. Pass to a subsequence with the same partition, of which there are finitely many, and take limits. This proves (AB.2) and hence necessity in (AB.1).

For example prescribe $f_i=g_i=1$ at all three outer terminals and $w_{xy}=1$. The exact condition is $\max_{i<j}w_{ij}\ge1$. Thus a complete five-mark support with all three outer pair weights $9/10$ has no disk realization with these designated outer terminals, for any number of massless vertices. Increasing just $w_{12}$ to $1$ gives an exact realization by the construction. Both full marked Laplacians have strictly positive pair weights. This threshold distinguishes the three-outer-terminal requirement from the two-outer-terminal theorem of Appendix P.

## Appendix AC. Bounding positive sites by the number of contacts of a static region

Suppose a realizing graph is 3-vertex-connected, $n\ge3$, and every connected region of massless interior vertices has at most $h$ distinct neighbors among the marks (terminals and positive interior masses). There is no restriction on the number of massless vertices in a region. Then the **actual number of positive interior sites** is at most
\[
 P(n,s,h)=\binom n3 L\,L!\,(t-1)^L,\qquad
 L=(3s+3)(h+2),\qquad t=L+2\binom L3+1 .
\]
Here $s$ counts distinct visible rates. For $h\le4$ Appendix X therefore bounds the total springs of an equivalent disk realization by $6\binom{n+P(n,s,h)}{2}$. Its static regions may be re-embedded in performing the replacement. The three-connectivity hypothesis is on the initial witness. A bounded search with these parameters finds an allowed Q18 realization whenever such an initial witness exists.

**Proof.** Use the three paths of Section M.1 to each positive apex $v$. After extending within its face, their union has at most $3s+3$ marks, including the three distinct terminal ends. The three paths encounter at most $3s+3$ runs through massless vertices: before extension, a path with $a$ positive interior sites has at most $a+1$ runs, and extension to the positive site $v$ creates no additional run. To the set of marks actually visited add one token for each encountered massless component and **all its contact marks**, including those unused by these three paths. There are at most $L$ elements in this enlarged set per apex.

For any fixed triple of terminal ends apply the sunflower counting argument of M.2 to the enlarged sets. If the bound per triple fails there are $t$ distinct sets with common pairwise intersection $C$. Choose their respective apices; at most $L$ of them lie in $C$. On each of the three arms of each remaining apex stop at the first *mark* of $C$, which exists since the terminal ends lie in $C$. The three stops on a given fan are distinct. If any massless component token is shared by two sets, the token and **every** contact of that component belong to $C$. Therefore an arm starting outside $C$ cannot enter a shared massless component before its first stop: its entry would already traverse a shared contact mark. All actual interior vertices of the truncated fans before the stops are consequently disjoint between petals, regardless of the original region sizes. Three apices have the same triple of stops by the choice of $t$; the three disjoint connected interiors and that contact triple give a $K_{3,3}$ minor. This contradiction proves the bound. Counting only one token for a region without putting its contacts into the set would not justify those disjoint interiors.

As a check, draw a unit tetrahedron with three exterior terminals and one unit interior mass. In the face incident to two terminals and the mass, successively insert massless vertices into a subtriangle by joining each new vertex to all three corners. Always choose the subtriangle on the same original side and the latest vertex. The added unmarked component may have any size and has precisely three contact marks. It can even be used with the same target for every size. Compute its separate three-contact static pair stiffnesses, multiply all its springs by a common positive rational small enough that each pair contribution is below one, and assign the remaining stiffness on each original triangle side. All three sides retain positive stiffness. The marked tetrahedron response is then exactly the original one, and inserting a vertex joined to the three corners of a face preserves 3-connectivity. This example verifies why a bound on positive sites cannot be read as a bound on the order of the original graph.

**An alternative way to bound the static graph once the mass count is bounded.** Suppose in a disk realization one can connect every positive interior mass to the boundary by an embedded forest of actual springs with at most $J$ interior vertices in total (counting masses and any massless vertices of the forest). Each tree is rooted at just one original boundary terminal and contains no other terminal. Extra terminal-to-terminal branches in a proposed connecting forest can be omitted to produce this form when every marked component meets the boundary. In particular $J=p$ is sufficient when the graph induced on the marks connects each of the $p$ masses to a terminal.

Cut open the disk along this forest, setting the forest springs aside. The remaining surface is a disk: cutting along a rooted tree is a sequence of slits from the current boundary into its interior. Every mark is on the new boundary. An interior forest vertex of degree $a$ gives $a$ boundary occurrences, and a terminal root of degree $a$ gives $a+1$. The other terminals each give one. Thus there are $n+2J'$ ports for $J'\le J$ interior forest vertices, since there is one tree edge per such vertex. The other springs give a static circular planar network on these ports; some ports or connected components may be isolated. Replace it in the same disk by circular planar synthesis with at most $\binom{n+2J}{2}$ springs. The bound for disconnected data follows by applying the connected theorem on disjoint tree neighborhoods for its original components. Identify corresponding boundary copies by regluing the cut, restore the at most $J$ forest springs once each along the seams, and restore the masses once each. The circular synthesis has its spring interiors inside the cut disk, so the gluing produces a planar drawing with the original terminal order. Identification restricts the static energy to equal copies and adds their output forces; minimizing the unmarked displacements then gives the original pencil on the marks and hence the same $W(z)$. This proves the total spring bound $J+\binom{n+2J}{2}$ without any hypothesis on contact counts of individual regions. Neither the contact bound nor the size of a connecting forest of this kind has been bounded from an arbitrary Q18 input here.

## Appendix AD. Complete three-terminal decision for two visible rates

For $n=3$ and two distinct visible rates, **every realizable input admits an ordered disk realization with at most 24 vertices**, including the terminals. There is no rank restriction on either residue and no assumption on the given constant coefficient $A$. This finishes the three-port case isolated in AA.1. The proof yields a feasibility test on residue matrices alone.

### AD.1. Removing a faster mode on one boundary side

Consider first a prescribed proper part
\[
 F(z)=aa^{\mathsf T}/(z+\alpha)+R/(z+\beta),\qquad
 0<\alpha<\beta,\quad a\in\mathbb R^3_{>0},\quad R\succeq0.
\]
Suppose $S=aa^{\mathsf T}+R$ is entrywise nonnegative. These conditions suffice for a disk realization with **diagonal** polynomial spring coefficient $\operatorname{diag}(F(0)\mathbf1)$. It uses at most eight positive interior masses and one massless interior site. Any allowed direct terminal stiffnesses can be put on the three sides afterwards.

First handle a zero $S_{ij}=0$ for distinct terminals. The matrix $G$ of AA.2 is doubly nonnegative since its Schur complement at $h$ is $R$. Every doubly nonnegative matrix of order four is completely positive, so write $G$ as a sum of outer products of nonnegative rows. The zero forces each row to omit terminal $i$ or terminal $j$. With $k$ the third terminal, group the rows into the two triples $\{h,i,k\}$ and $\{h,j,k\}$, assigning any common rows only once. Each group Gram matrix is doubly nonnegative of order at most three, so by D.3 it has a nonnegative triangular factor with at most three rows. In particular each triple needs at most one row supported on all three of its labels. The four-dimensional existence theorem used here asserts a matrix factorization; the zero and this grouping give the required disk drawing. [Gray and Wilson, *Nonnegative factorization of positive semidefinite nonnegative matrices*](https://doi.org/10.1016/0024-3795(80)90212-8)

Use the factor $[u\;B]$ on these at most six rows and the massless hub $h$ from AA.2. Draw the triangle of terminals with the hub inside and auxiliary spokes from the hub to each terminal, giving three triangular faces. A full triple row can go in its own face, joining its three labels. Two-label rows fit in strips along their tetrahedral edges, including multiple rows on one edge; one-label rows are pendant. The two available triples use distinct inner faces. The auxiliary tetrahedral edges only define regions for the positive physical springs. The three terminals remain on the exterior and the high-frequency constant coefficient is diagonal, since no massless terminal-to-terminal paths were introduced. The identities in AA.2 give the whole $F$. Group matrices may be obtained algebraically by real feasibility for their positive semidefinite, entrywise nonnegative entries and sum; triangular factorization and the physical formulas then remain algebraic.

Now assume the off-diagonal entries of $S$ are positive. For any nonzero nonnegative vector $d\in\operatorname{im}R$ supported on at most two terminals, subtract $tdd^{\mathsf T}$ from $R$. Positive semidefiniteness is preserved exactly up to
\[
 t_{\rm psd}=1/(d^{\mathsf T}R^+d),
\]
by congruence on the range of $R$ and the eigenvalues of a rank-one update; at this endpoint the rank drops by one. A singleton changes no off-diagonal entry of $S$. For support $\{i,j\}$ also require $t\le S_{ij}/(d_i d_j)$. Taking the smaller applicable endpoint either lowers the rank or gives the zero just handled. Other off-diagonals are unchanged, and $S'=aa^{\mathsf T}+R'$ still has nonnegative diagonal. The separated residue $tdd^{\mathsf T}$ at rate $\beta$ is realized by one mass and its one or two terminal springs using Z.1. It fits in a terminal sector or the collar between its two consecutive terminals. Its highest-frequency constant is diagonal. Each step therefore preserves the claimed synthesis implication for the full prescribed proper part.

If $R$ has rank three, first take a coordinate vector $d$; this always lowers it to rank two. At rank two take a nonzero normal $p$ to $\operatorname{im}R$. If $p$ has a zero coordinate one can again take that coordinate vector. If it has both signs choose two coordinates of opposite sign and a strictly positive combination of their coordinate vectors orthogonal to $p$. In the remaining case orient $p$ strictly positively. Then $S p=a(a^{\mathsf T}p)$, so $a=S[p/(a^{\mathsf T}p)]$ with nonnegative coefficient vector. The terminal-pivot construction of AA.2 applies directly. These cases exhaust rank two. At rank one the direct construction in Appendix AA applies with $a>0$ on all three terminals (J.2 handles collinear spectral vectors); rank zero uses one star. Thus there are at most two separated fast-only sites in addition to at most six sites and the hub in the zero-entry construction. This proves the local bound, including singular cases and ties between the endpoints. Every quantity is algebraic for algebraic data.

### AD.2. Exact residue feasibility and assembly

Apply the elementary partial-fraction tests, including nonnegative diagonal $D$, symmetric $A$ with nonpositive off-diagonals, $A\mathbf1=F(0)\mathbf1$, and static Laplacian of rank two. Write $P,Q$ for the residues in $F=A+zD-W$ at the two rates $\alpha,\beta$ in increasing order. The following finite feasibility condition is necessary and sufficient.

* For each unordered terminal pair $e$ take symmetric positive semidefinite two-by-two matrices $P_e,Q_e$ supported on that pair, extended by zeros. Require $P_e$ and $P_e+Q_e$ entrywise nonnegative.
* In addition allow one three-terminal contribution $(P_*,Q_*)$. It can be zero, or $(0,cc^{\mathsf T})$ with $c>0$, or $(aa^{\mathsf T},R)$ with $a>0$, $R\succeq0$, and $aa^{\mathsf T}+R$ entrywise nonnegative.
* Require $P=P_*+\sum_e P_e$ and $Q=Q_*+\sum_e Q_e$.

For necessity decompose an actual network by deleting the terminals and allocating singleton components to pairs as in AA.1. A component's lowest rate is visible and simple with positive terminal vector on precisely its attachments, and its leading coefficient is a nonnegative Gram matrix. At most one component can attach to all three terminals, by the exterior-hub $K_{3,3}$ argument. In the pair groups all local residues are positive semidefinite, slowest residues nonnegative, and leading coefficients nonnegative. This proves the test even when the original local spring constants are transcendental.

For sufficiency realize the three-terminal contribution with diagonal constant by AD.1 or a single fast star. Each pair contribution can also use diagonal constant and at most four positive sites by Appendix D. Explicitly, its static cross conductance equals
\[
 (1/\alpha-1/\beta)(P_e)_{12}+(P_e+Q_e)_{12}/\beta\ge0
\]
in local pair coordinates. If it vanishes both cross entries vanish, so use single-terminal stars for each nonzero diagonal residue. If only one residue occurs, triangular factorization of that nonnegative two-by-two matrix and one star per factor suffice. For two nonzero residues and positive static cross conductance the hypotheses of D.1 hold. The three independent pair networks fit in their respective boundary collars outside the three-terminal piece. Restore the specified springs $-A_{ij}$ and masses $D$ at the rim. The row sum identity verifies all diagonal constants. Every constructed interior vertex is joined to a terminal, and the static rank ensures connectedness. Thus $3+(8+1)+3\cdot4=24$ vertices suffice.

The displayed matrix conditions are semialgebraic with real algebraic input coefficients. Quantifier elimination with algebraic sample points and the described constructions decide and synthesize. Bounded graph enumeration is another implementation. The test works as stated for three boundary terminals. With more terminals but at most three active ones, each massive terminal-deleted component can still use AD.1 or the one- or two-terminal bounds in its own attachment disk, **including its own prescribed pair stiffnesses**. Static components can use circular planar static synthesis. Section 9.2 and C.6 then give a finite global graph bound, using the original tree neighborhoods; inactive terminals and arbitrary static couplings do not need to be discarded. The same componentwise argument adds an alternative to the test of Z.2 at arbitrary pole count: $|U|\le3$ and at most one higher rate has $E_\lambda(U)\ne0$, now with arbitrary dimension of that space.

**A benchmark reaching the zero-entry endpoint.** For rates $1,2$, take
\[
 a=(1,1,6)^{\mathsf T}/\sqrt3,\qquad
 S=\begin{pmatrix}2&1&1\\1&2&3\\1&3&15\end{pmatrix},\qquad
 R=S-aa^{\mathsf T}.
\]
Use $A=\operatorname{diag}(10/3,13/3,35/2)$ and $D=0$. Here $R$ has rank three. Subtracting $e_3e_3^{\mathsf T}$ leaves rank two with normal $(1,-1,1)$. Next subtract $(1,1,0)^{\mathsf T}(1,1,0)$: the $12$ entry of the leading coefficient reaches zero while the faster residue still has rank two. Indeed the remaining leading coefficient is $B^{\mathsf T}B$ for
\[
 B=\begin{pmatrix}1&0&1\\0&1&3\\0&0&2\end{pmatrix},\qquad
 u=(1,1,1)^{\mathsf T}/\sqrt3 .
\]
Here $B^{\mathsf T}u=a$ and $B$ is invertible, so the remaining faster residue $B^{\mathsf T}(I-uu^{\mathsf T})B$ has rank two. The first two rows fit in the two faces $h,1,3$ and $h,2,3$ and the third on the common side $h,3$. The two separated stars fit at terminal 3 and on side 12. This builds the full rational response, including its diagonal constant.

## Appendix AE. Arbitrarily many terminals with two rates and sparse leading coupling

Let $S_0$ be the sum of the two proper residues. Section AE.3 proves a terminating disk synthesis decision for every triangle-free leading graph. We first prove the rim construction, with arbitrary $n$ and prescribed $A,D$, under **either** of these conditions on the graph of strictly positive off-diagonals of $S_0$:

1. Every edge joins consecutive terminals in the given cyclic order; or
2. the graph is triangle-free and has maximum degree at most two, in any terminal order.

The support here concerns the leading coefficient at infinity. The proper response itself may couple every terminal pair and its residues may have unbounded rank as $n$ increases. The constant coefficient can have nonzero entries away from this support.

**What a single component can contribute.** In a massive terminal-deleted component, write $S_C$ for the leading proper coefficient and $w_{ij}=-(A_C)_{ij}$ on distinct attachments. Then $w_{ij}>0$ implies $(S_C)_{ij}>0$. Indeed a constant terminal pair stiffness inside this term arises through a massless component adjacent to both terminals; direct terminal springs are separate terms. The connected interior contains a mass, so this massless component must also be adjacent to a positive site. After static elimination that site has strictly positive coupling to both terminals. The nonnegative Gram formula for $S_C$ proves the implication. Every $(S_C)_{ij}>0$ also occurs in $S_0$, since all component leading coefficients are entrywise nonnegative.

If the component has two visible rates its slow residue is $aa^{\mathsf T}$ with $a$ strictly positive on every attachment. Put $s_{ij}=(S_C)_{ij}/(a_i a_j)$, $d_{ij}=w_{ij}/(a_i a_j)$, and $b(z)=(\beta-\alpha)/[(z+\alpha)(z+\beta)]$. Its positive normalized cross response is
\[
             -W_{C,ij}(z)/(a_i a_j)=b(z)+s_{ij}/(z+\beta)+d_{ij}.
\]
It is exactly $b(z)$ on every nonedge of the local leading graph and strictly greater on every edge, for $z>0$.

Consider an edge $ij$ which is a chord of the local attachment order, and choose one attachment $k,l$ on each open boundary arc from $i$ to $j$. The two order-two circular minor inequalities say that the product for the alternating pairing $ij,kl$ is bounded by the product for *each* other pairing. The normalizing factors agree in all three products. The alternating product is strictly greater than $b(z)^2$, so each nonalternating pairing must contain a leading edge. If the local leading graph is triangle-free, neither $k$ nor $l$ is adjacent to both $i,j$. The two pairing requirements then force $k,l$ to be adjacent to the **same** endpoint of $ij$. Varying $k,l$ independently on their two nonempty arcs shows that every other attachment is adjacent to that one endpoint. No other edges among its neighbors are possible. Thus a triangle-free two-rate component on at least four attachments either has only consecutive leading edges or its entire local leading graph is a star with one vertex adjacent to all the others. For this latter star, reading its leaves from one side of the center around the boundary to the other, every intermediate normalized center-leaf cross response is at most the responses at each end of any containing three-leaf subsequence, by the same product inequalities. In particular all leaves except the first and last have identical normalized center-leaf responses when there are at least four leaves (apply the inequalities to two intermediate leaves and each end in turn).

Under condition 2 the star with at least three leaves is excluded by its degree. Under condition 1 a surviving global rim edge is consecutive on any local attachment set containing its endpoints. A component with only one rate has strictly positive leading coefficients between every pair of its attachments by the positive rank-one lowest residue; in either input class this already precludes four attachments. Thus every prospective massive component with four or more attachments in a realization under the hypotheses has only consecutive local leading edges.

**Compression of that component.** Write $m$ for its number of attachments. Use L.1 on its original scalar system to get nonnegative rows $[u_i,B_{i,:}]$ with Gram matrix
\[
               \begin{pmatrix}1&a^{\mathsf T}\\a&S_C\end{pmatrix}.
\]
Here the extra coordinate is the positive unit slow vector of the original normalized Dirichlet block. A row meets at most two terminal columns, and two such labels must be consecutive since $m\ge4$ and the rim contains no triangle. Assign each row to one incident rim pair containing all its terminal labels, arbitrarily assigning a row with only the extra coordinate. Each group Gram matrix on the pair and $h$ is doubly nonnegative of order three. D.3 supplies at most three nonnegative rows per group with at most one full triple. Draw a fan on the $m$ terminals with interior hub $h$. The full triple row for a rim pair goes inside its fan triangle, pair rows use edge collars, and singleton rows are leaves. The hub implementation of AA.2 now uses at most $3m$ positive sites and one massless interior vertex. It recovers exactly the two residues. Every nonzero local $w_{ij}$ is on a local rim edge by the preceding implication, so the specified pair springs fit. The static row sums give the complete local polynomial part.

Components with at most three attachments have the bounds of AD.1, D or the scalar star construction. Purely static components have the ordinary circular planar bound. For example, take $d=4n(n+1)/2$ and $N=12+4n+\binom n2$. The preceding replacements use at most $N$ vertices in each term, including its attachments. Retain at most $d$ additive terms as in Section 9.2 and assemble them in their actual disjoint tree neighborhoods. At most $n+dN$ vertices suffice in total, giving the decision by Section 7. The proof handles static terms on nonconsecutive terminals in their original neighborhoods and never assumes that the global graph of $-A_{ij}$ is contained in the rim.

For example, for any $n\ge4$ take $u=\mathbf1/\sqrt n$ and give $B$ the $n$ rows $e_i^{\mathsf T}+e_{i+1}^{\mathsf T}$, with cyclic indices. Then $S_C=B^{\mathsf T}B$ has only rim edges, whereas the proper resolvent with $K=2I-uu^{\mathsf T}$ has strictly positive off-diagonal entries at every $z>0$, including on every chord. The hub construction gives a disk with a positive mass on each pair row and a single massless center. All input coefficients are rational. This family has arbitrarily many active terminals in one connected massive component.

### AE.1. A star with at least four leaves forces a massless separator

Consider the other local possibility above: one terminal-deleted massive component on a star of leading couplings, whose center terminal is $c$ and whose $m\ge4$ leaf terminals $1,\ldots,m$ appear in that order after $c$. All attachments see the positive rank-one slow mode $a$. For any two different leaves its cross response is $-a_i a_j b(z)$. Then, with $c$ held fixed, **a single massless interior vertex $v$ separates all the leaves from each other**. Exposing $v$ as an extra port gives a network with only the faster visible rate. The component admits an equivalent disk realization with at most $3(m+1)$ positive masses and one massless interior site.

**Finding the separator.** Delete terminal $c$ and its incident edges for this topological argument. There are no two disjoint paths joining four distinct leaves in pairs, with no terminal in their interiors. Indeed the two paths, if disjoint, give a nonalternating pairing. There is a circular minor for that pairing, strictly positive by (K.2) because it has this path family in the original component. But every such two-by-two minor is zero by the common cross formula for leaves. Positivity here uses the same physical graph at any fixed $z>0$.

Choose a tree joining the $m$ leaves, with these as its only degree-one vertices: choose one incoming edge for each and use connectedness of the component interior. If the tree has two branching vertices, the two outward arms off the path between them at each end yield the forbidden two disjoint paths. The tree is thus a subdivided star centered at one interior vertex $v$. If a bypass path avoiding $v$ joins different arms, choose a segment between distinct arms whose interior is off the tree. Using the outward portions of its two arms gives one path; two unused arms through $v$ give a disjoint path. Conversely if any two leaves are connected after deleting $v$, there is such a segment by following that connection through its successive tree intersections. This proves the separator assertion as a graph statement, still with $c$ excluded.

Let $d_i$ count the minimum number of positive sites on a leaf-$i$ path to $v$ avoiding other terminals and counting $v$ if massive. For two leaves the minimum count is $d_i+d_j-\mathbf1_{m_v>0}$ because their sides off $v$ are disjoint. By the one-path expansion and positive leading principal determinants in M.1, this count is the order at infinity of the leaf-pair response. It is two for every different pair. Hence all $d_i$ are equal and $2d_i-\mathbf1_{m_v>0}=2$, forcing $v$ massless and $d_i=1$. Moreover $c$ cannot reach any intermediate leaf $j$ ($1<j<m$) through the component without traversing $v$ or another terminal. A path of this kind lies after $c$ in the branch of $j$ off $v$, so it is disjoint from the path through the first and last arms of the tree. Their four boundary endpoints alternate, impossible.

**Exposing the separator.** Hold $v$ as another port. Denote its diagonal response by $H(z)>0$ and write its off-diagonals as $-p_t(z)$ to the original terminals. These functions are bounded at infinity since $v$ is massless and off-diagonal mass entries vanish. All leaf-pair entries in the exposed response are zero, as are $cj$ entries for intermediate leaves. Schur elimination of $v$ gives
\[
              p_i p_j/H=a_i a_j b \qquad(i\ne j\text{ leaves}).
\]
All $p_i>0$ on the positive axis by connectivity of the paths to $v$. It follows with three or more leaves that $p_i=a_i p$ for a common $p$ and $H=p^2/b$. The exposed diagonal at any leaf is the old one plus $a_i^2 b$, namely $A_{ii}-S_{ii}/(z+\beta)$ with $S=S_C$. Positivity of the exposed residue matrices forces the whole leaf row to have no other pole. Since $d_i=1$, its coupling $p_i$ to $v$ has zero constant and a nonzero coefficient at order $1/z$. Consequently $p=q/(z+\beta)$ for some $q>0$ and
\[
                  H=\frac{q^2(z+\alpha)}{(\beta-\alpha)(z+\beta)}.
\]
For an intermediate leaf $j$ one has $-W_{cj}=p_c p_j/H$. The right side tends to zero, so $w_{cj}=0$. Write $d=S_{cj}/a_j$ and $\delta=\beta-\alpha$. Substituting the known $W_{cj}$ and $p_j,H$ gives
\[
                  p_c=q\left(\frac d\delta+\frac{a_c-d}{z+\beta}\right).
\]
Thus all intermediate leaves give the same $d$, and $d\le a_c$ since the leading proper coefficient of the exposed network is an entrywise nonnegative Gram matrix. Its static row sum at $v$ determines $q=d+\delta(\sum_t a_t)/\alpha$.

Put $d_0=d e_c$, $a'=a-d_0$ and $S'=S-a d_0^{\mathsf T}-d_0a^{\mathsf T}+d_0d_0^{\mathsf T}$. The exposed response has just the pole $-\beta$. To verify this on its original terminal block, add $p_T p_T^{\mathsf T}/H$ to $W$, using $p_T=q[d_0/\delta+a'/(z+\beta)]$; the result is $A+d_0d_0^{\mathsf T}/\delta-S'/(z+\beta)$. On ports $(v,T)$ the coefficient of the proper subtraction is
\[
             G_q=\begin{pmatrix}q^2&q(a')^{\mathsf T}\\q a'&S'\end{pmatrix}.
\]
The exposed constant spring pairs are precisely $q d/\delta$ from $v$ to $c$ and the old terminal pair stiffnesses. Inside this massive component these terminal pairs can occur only on leading edges, and the intermediate $cj$ constants have just been proved zero. Thus all are local rim pairs. Likewise the only potentially nonzero off-diagonals of $S'$ lie on the two rim edges from $c$.

Factor the nonnegative Gram matrix $G_q$ from the exposed network as in the fan proof above: group rows by a rim pair containing their terminal support, giving at most three rows per fan face. For each resulting nonnegative row $l$ use a separate one-mass star on its support, of mass $(\sum l/\beta)^2$ and spokes $(\sum l/\beta)l_i$. It contributes exactly $ll^{\mathsf T}/(z+\beta)$ to the proper part. Each full triple row fits in its own triangle, smaller rows in its edge collars and sectors. Now add the specified direct $vc$ and terminal springs. The exposed row sums give all constant diagonals. Making $v$ an unforced massless interior vertex again gives back the original two-rate response. This proves the size assertion even if the original zero-mass region or number of leaf-group masses was unbounded.

**An input-only version.** Suppose $P=aa^{\mathsf T}$ with $a>0$ on all $n=m+1$ terminals, $m\ge4$, and the global $S=P+Q$ has precisely this star support. Together with the elementary spectral and static tests, the following additional tests are necessary and sufficient:

* $-A_{ij}=0$ on nonconsecutive pairs.
* There is a common $d=S_{cj}/a_j$ for $1<j<m$, with $d\le a_c$ and $S_{cj}\ge d a_j$ at $j=1,m$.

In fact every component contributing at $\alpha$ attaches to the full support of $a$, and only one such component can occur. Any other component with multiple attachments can touch at most two consecutive terminals. A path through it between nonconsecutive terminals separates the disk, whereas the connected interior of the full component must reach terminals on both sides. The same argument applies to a direct nonconsecutive terminal spring; three pairwise consecutive terminals do not exist here. The proper contributions from other components, if present, are fast-only, supported on rim pairs or singletons, and entrywise nonnegative. In particular they cannot supply the central chord $cj$ to any intermediate leaf. The full component's leading graph therefore contains such a chord; it is triangle-free, so by Appendix AE it must be the entire local star (also on the two extreme leaves). Applying the separator theorem to it proves the stated tests on the global data, since the additional terms only increase rim pair weights.

Conversely the displayed conditions make $G_q$ entrywise nonnegative, with its stated sparse pattern. It is positive semidefinite by the congruence taking $\left(\begin{smallmatrix}1&a^{\mathsf T}\\a&S\end{smallmatrix}\right)$ to $G_q$ (multiply the first Gram column by $q$ and subtract $d$ times the original first column from column $c$). It is completely positive even without assuming an original graph: pivot on each intermediate leaf, whose only possible off-diagonal is to $v$, producing one nonnegative factor row and changing only the remaining $vv$ diagonal. A zero diagonal can just be skipped since its entire row is zero. The final four-by-four matrix on $v,c,1,m$ is doubly nonnegative, hence completely positive by the theorem used in AD.1. The fan factorization and stars now apply. With $q=d+\delta\sum_t a_t/\alpha$, the reconstructed exposed rational matrix has zero static row sum: its $v$ row does by the formula for $q$, and its terminal rows then do by its Schur complement $W(0)\mathbf1=0$. This verifies the diagonals used in the construction from input alone. Interior elimination and the static rank test finish synthesis.

For example take $n=5$, center 0, $u=\mathbf1/\sqrt5$, $B=I+\mathbf1 e_0^{\mathsf T}$, rates $1,2$, $a=B^{\mathsf T}u$ and $S=B^{\mathsf T}B$. Thus $a=(6,1,1,1,1)^{\mathsf T}/\sqrt5$, $S_{0j}=1$ on all leaves, and $d=\sqrt5<a_0$. An explicit realization has one private mass of value $4$ per terminal, attached by a spring of stiffness $2$ to that terminal and $6$ to one massless hub, and a further spring of stiffness $15$ joining terminal 0 directly to the hub. Eliminating it gives normalized stiffness $2I-uu^{\mathsf T}$ and normalized coupling $B$. The constant term is $\operatorname{diag}(12,2,2,2,2)$; the two residues and the whole response are rational.

Consequently for **arbitrary** two-rate inputs with triangle-free $S_0$, the only connected component type outside the preceding bounds is a four-attachment component whose local leading graph is a three-leaf star centered at a boundary terminal. All other components use AD, the rim fan, or the star separator bound, and their static terms are kept in their own attachment disks. The four-leaf tree argument relies on two unused arms; AE.3 treats a three-leaf star by a two-source inequality.

### AE.2. The middle leaf of the four-terminal star

Even for three leaves, the center $c$ and the nonconsecutive middle leaf $2$ have $w_{c2}=0$ inside a massive component of this type. In fact the shortest terminal-avoiding path from leaf 1 to leaf 3 uses exactly two positive masses by the order $z^{-2}$ of their cross entry. Its first mass sees leaf 1 and its last sees leaf 3. Neither of these masses can see leaf 2, by the zero entries $S_{12}=S_{23}=0$. A positive $w_{c2}$ would supply a massless component adjacent to both $c$ and 2 and a path between them through it. This path cannot intersect the chosen 1-to-3 path: a massless component intersecting the latter is adjacent to at least one of its two successive positive masses, since all its massless runs abut such a mass. If this component also touched leaf 2, that mass would see leaf 2. The two paths have alternating endpoints, a contradiction. Direct terminal springs are separate terms, and an independent direct chord $c2$ is likewise incompatible with a connected interior reaching both other leaves.

For this four-terminal case the construction via $G_q$ in AE.1 is sufficient whenever $d=S_{c2}/a_2\le a_c$ and $S_{cj}\ge d a_j$ for $j=1,3$, with local constant pairs on the rim. The algebra and the four-by-four factor argument are unchanged. If the normalized responses $-W_{cj}/a_j$ are identical for all three leaves, the conditions are necessary too. In that case every four-terminal pairing product is equal, so the tree argument applies to the **four terminals including $c$**. It gives a separator for all four directly. The leaf distance count and all exposure equations then follow using the three leaves, since the exposed entries from $c$ to all leaves vanish. For a general three-leaf star the equality of these normalized functions is an additional hypothesis.

### AE.3. A two-source inequality decides the three-leaf star

Fix a positive real $z$. Ground all original terminals and inject forces at two interior sites of a disk network. Read the currents delivered **to** its terminals in boundary order. After zero entries are omitted, the signs change at most twice around the circle. To see this, sum the interior equations on any connected component of vertices of strictly positive displacement. Outgoing spring flux is nonnegative, with a strict term on an edge leaving the component, and the mass term is nonnegative. The component contains a positive source. Reversing signs gives the negative assertion. If both signs occur there is only one source of each sign, so each sign class is connected. A terminal receiving strictly positive current has a positive interior neighbor, and likewise for negative current. Four strictly alternating terminal signs would give vertex-disjoint paths joining the two positive terminals and the two negative terminals, contradicting their boundary order. This proof uses the physical embedding before any massless vertices are eliminated. By symmetry of the interior inverse, the two-source outputs comprise the whole span of the two corresponding rows of the interior terminal-displacement map.

Apply this assertion to the connected four-terminal component in AE.2 in order $c,1,2,3$. In the normalized coordinates of L.1 write $K$ for its interior stiffness, $B$ for its nonnegative coupling, and $u>0$ for the unit slow eigenvector. Here $S=B^{\mathsf T}B$ and $a=B^{\mathsf T}u$. On the range generated by the terminal drives there are only the rates $\alpha,\beta$. The displacement row at positive site $i$, up to a strictly positive row multiplier, is therefore
\[
        v_i=B_{i,:}/u_i+\epsilon a^{\mathsf T},
        \qquad \epsilon=(\beta-\alpha)/(z+\alpha)>0.
\]
Indeed the spectral projection of $B$ at $\alpha$ is $ua^{\mathsf T}$; at $\beta$ it is $B-ua^{\mathsf T}$. All $v_i$ have strictly positive entries on the attachments.

Put $r_i=B_{ic}/u_i$ and $s_i=B_{i2}/u_i$. Distinct leaf columns of $B$ have disjoint supports, since their Gram products vanish and all entries are nonnegative. For any sites $x,y$ with $s_x>s_y$, one has $B_{x1}=B_{x3}=0$. If also $r_x>r_y$, the difference $v_x-v_y$ is strictly positive at $c,2$ and nonpositive at $1,3$. For sufficiently small $\eta>0$, $v_x-(1+\eta)v_y$ has signs $+,-,+,-$. The two-source inequality forbids this. Consequently $(r_x-r_y)(s_x-s_y)\le0$ for every pair.

Give site $i$ probability $\mu_i=u_i^2$. Then $E r=a_c$, $E s=a_2$, and $E(rs)=S_{c2}$. Averaging the pair inequality over two independent sites gives
\[
             2(S_{c2}-a_c a_2)
              =\sum_{x,y}\mu_x\mu_y(r_x-r_y)(s_x-s_y)\le0.
\]
Also every site seeing leaf 1 or 3 has $s_y=0$, so its $r_y$ is at least the $r_x$ of every site seeing leaf 2. The normalized coupling $d_j=S_{cj}/a_j$ is the mean of $r_i$ on sites seeing $j$, with weights $u_iB_{ij}/a_j$. Thus $d_2\le\min(a_c,d_1,d_3)$. These are exactly the hypotheses needed for the $G_q$ construction of AE.2. It gives at most twelve positive sites and one massless interior hub on the four attachments. The argument requires no claim about a separator in the original three-leaf graph.

**Decision and synthesis.** For any terminal count and any two rates with triangle-free leading graph $S_0$, a realizing disk, if one exists, has at most $n+dN$ vertices with $d=4n(n+1)/2$ and $N=12+4n+\binom n2$. The local classification of AE gives consecutive edges or a full star. For at most three attachments use AD, for consecutive edges use the rim fan of AE, for four or more leaves use AE.1, and for three leaves use the bound just proved. The one-rate and static component replacements and the assembly in the attachment neighborhoods are as in AE. Enumerating to this bound and applying Section 7 decides the full prescribed response and returns algebraic weights on acceptance. In the full-support rank-one slow case the two input-only tests of AE.1 apply also for three leaves: the full component supplies the middle chord, AE.2 forces its constant term to vanish, and the inequalities just proved persist upon adding the nonnegative leading contributions on rim pairs. The converse uses the same $G_q$ factorization as AE.1.

**Four-port construction with unequal leaf couplings.** Join each terminal by a spring of stiffness $3/2$ to a private mass $9/4$, and each private mass to one massless hub by a spring of stiffness $3$. Add a spring of stiffness $4$ from $c$ to the hub. On each rim pair $c1,c3$ add one mass of value one joined to its two endpoints by unit springs. All six masses fit in the disk. Eliminating the hub on the four primary masses gives normalized $K=2I-uu^{\mathsf T}$ and $B=I+u e_c^{\mathsf T}$ with $u=\mathbf1/2$. The two rim masses add fast rows $e_c+e_1,e_c+e_3$. Thus $a=(3/2,1/2,1/2,1/2)^{\mathsf T}$, $(d_1,d_2,d_3)=(3,1,3)$, and the full constant coefficient is $\operatorname{diag}(13/2,5/2,3/2,5/2)$.

**Four-port rejection with scalar positive wiring available.** Take rates $1,2$, terminal order $c,1,2,3$, and four sites indexed $0,1,2,3$. Set
\[
 u=(\sqrt{13},1,1,1)^{\mathsf T}/4,\quad
 B_{:,c}=(7/(4\sqrt{13}),3/4,1/2,1)^{\mathsf T},\quad B_{:,j}=4e_j\ (1\le j\le3).
\]
Here $a=B^{\mathsf T}u=\mathbf1$, $S=B^{\mathsf T}B$, and $(S_{c1},S_{c2},S_{c3})=(3,2,4)$. Use $K=2I-uu^{\mathsf T}$, zero terminal masses and diagonal $A=\operatorname{diag}(B^{\mathsf T}K^{-1}B\mathbf1)$. This is an unrestricted positive scalar network: with $h=K^{-1}B\mathbf1>0$ give site $i$ mass $h_i^2$, use inter-site springs $-h_iK_{ij}h_j$ and terminal springs $h_iB_{it}$ wherever strictly positive. The interior row sums follow from $Kh=B\mathbf1$. Its whole response has rational coefficients by the two rational Gram matrices $aa^{\mathsf T},S$. Both order-two circular minors are strictly positive for every $z>0$: the alternating product uses the middle coefficient 2 while the other products use 3 and 4, with the common positive leaf-pair response $b(z)$. Yet $S_{c2}/a_2=2>a_c=1$. No scalar disk realizes these data.

## Appendix AF. Recovering a hidden separator at arbitrary pole count

Assume $n\ge4$, every off-diagonal $C_{ij}(z)=-W_{ij}(z)$ is strictly positive for $z\ge0$, and for each four distinct terminals the products for all three pairings are identical rational functions. These are input tests. They allow the ratios $C_{ij}/C_{ik}$ to vary with $z$. There is an exact reduction to a **finite, computable list** of possible responses with a new separator port exposed. Each list entry requires only pair networks between that port and each original terminal. In particular the following gives a terminating disk decision for arbitrary pole count:
\[
 q_i=C_{ij}C_{ik}/C_{jk},\qquad L_i=W_{ii}+q_i,\qquad
 \#\{\text{distinct negative real poles common to }q_i\text{ and }L_i\}\le2
 \quad\text{for each }i.                                      \tag{AF.1}
\]
Here $j,k$ are any distinct terminals different from $i$; the product identities imply independence of this choice and $q_i q_j=C_{ij}^2$. Neither the number of poles in $W$ nor the union of all the local pole sets needs to be bounded.

**Necessity of a single separator site.** In any realization the path formula gives a terminal-avoiding path for every pair. The product identities and (K.2) forbid two disjoint paths joining two disjoint terminal pairs, by selecting the circular minor for their nonalternating pairing. Choose a path for terminals 1 and 2. Every path between two of the remaining terminals meets its interior. Thus the terminal-deleted component containing its interior reaches every terminal, and a direct edge could not have been the chosen path. Every other terminal-deleted component touches at most one terminal: otherwise its path is disjoint from one on a complementary pair in the full component. Direct terminal edges are excluded by the same argument. The subdivided-star tree and bypass proof of AE.1, now using all original terminals, gives an interior site $v$ separating every pair. Its mass may be positive. After exposing $v$ all components belong to two-port branches $(i,v)$ or attach to just one port. Assign the latter to any incident branch. The branches can always be drawn in separate sectors around $v$, preserving any requested cyclic order.

With all original terminals clamped, write $H(z)>0$ for the exposed diagonal at $v$ and $-p_i(z)$ for the coupling to terminal $i$. Schur elimination of $v$ gives
\[
 C_{ij}=p_i p_j/H,\qquad q_i=p_i^2/H,\qquad W^+_{ii}=L_i.
\]
The original diagonal masses can be included. Each $p_i$ is bounded at infinity and strictly positive on $z\ge0$ by its branch paths. Static row sums of the exposed Laplacian force $p_i(0)=L_i(0)>0$ and $H(0)=\sum_i L_i(0)>0$.

**Finite recovery from zeros and poles.** At a finite complex point $w$, use positive order for a zero and negative order for a pole. The scalar diagonal $H$ has only simple negative real poles, with negative residues, and all its finite zeros, if any, are simple negative real zeros. Indeed $H$ has the form $H(0)+m z+\sum b_\lambda z/(z+\lambda)$ with $m,b_\lambda\ge0$, $\lambda>0$. Unless constant, it has strictly positive imaginary part in the upper half-plane, positive derivative on the real line away from poles, and is positive for $z\ge0$. Consequently
\[
           2\operatorname{ord}_w p_i-\operatorname{ord}_w q_i
                              =\operatorname{ord}_w H\in\{-1,0,1\}.
\]
Off the negative real axis the right side is zero. At a point where $q_i$ is finite and nonzero the only possible order for $p_i$ is zero. Enumerate the at most two integer choices at every finite zero and pole of $q_i$, respecting complex conjugation and the displayed conditions. A nonzero rational function with the resulting divisor at finite points is determined up to a constant. Normalize it by $p_i(0)=L_i(0)$ and retain real rational functions bounded at infinity with only simple negative real poles. This uses complex algebraic root isolation for algebraic input; there is no continuous function parameter. A constant $q_i$ is covered by the empty list of roots. For a joint choice check equality of all $p_i^2/q_i$ and of $p_i p_j/H$ to $C_{ij}$. Thus every possible exposed matrix
\[
                 W^+=\begin{pmatrix}\operatorname{diag}(L_i)&-p\\-p^{\mathsf T}&H\end{pmatrix}
\]
occurs in this finite list. Reject choices failing the elementary spectral, coefficient or static row-sum tests for this matrix. Any pole of $p_i$ must occur in $L_i$ by positive semidefiniteness of exposed residues, and in $q_i$ by the order formula. If $q_i$ has a simple pole there, its residue must be negative because $H=p_i^2/q_i$ has a simple pole with negative residue.

**Testing a list entry.** The exact remaining question for any entry is whether its entries are the assembled responses of the pair branches. This equivalence holds at any pole count. For a successful branch system leave $v$ inside the disk and eliminate it; the identities above recover the target. Conversely the separator construction provides the branches. Under (AF.1) the equivalence is a finite test as follows.

Write $p_i=k_i+\sum c_{i\lambda}/(z+\lambda)$, and write $r_{i\lambda},r_{v\lambda}$ for the coefficients of $-1/(z+\lambda)$ in $L_i,H$. Use zero for absent coefficients. Require $k_i\ge0$. At each rate allocate $y_{i\lambda}\ge0$ to the branches with $\sum_i y_{i\lambda}=r_{v\lambda}$ and $r_{i\lambda}y_{i\lambda}\ge c_{i\lambda}^2$. These are the pair residue conditions. Also require the first nonzero $c_{i\lambda}$ in increasing rate order to be positive and $\sum_\lambda c_{i\lambda}\ge0$, allowing an empty list. These sign conditions are necessary: the first visible cross rate of a component touching both ports is its positive slow mode, and the leading proper pair coefficient is a nonnegative Gram entry. Exposed constant diagonals and slopes must obey the elementary tests; put the original masses at their terminals and the slope of $H$ at $v$.

For sufficiency use the allocated two-by-two residues on branch $i$, the direct pair spring $k_i$, and constant diagonals given by its static row sums. With at most two nonzero cross coefficients the two sign tests give all prefix inequalities (S.1). Equivalently put the at most two residues having nonzero cross entry into one two-rate module by Appendix D or into nonnegative one-rate stars. Its static cross conductance is strictly positive if there is a nonzero cross entry: for two rates use (D.4). All remaining diagonal residues use individual one-terminal leaves. In the absence of a proper cross term, $p_i(0)>0$ gives a positive direct spring. Each branch has the correct diagonal $L_i$ by $L_i(0)=p_i(0)$; the other branch diagonals sum to $H$ because $H(0)=\sum_i p_i(0)$, the residues add as allocated, and the mass at $v$ gives its slope. Algebraic feasible allocations and these bounded constructions give the requested graph and parameters. For more than two possible cross rates the finite recovery still applies, and known pair criteria such as S.1, S.2 and Appendix U can decide additional entries when their hypotheses apply. No general decision for a branch with unrestricted cross spectrum is assumed here.

In the particular case $C_{ij}=a_i a_j f$ for $a_i>0$ and a common rational $f$, each $q_i=a_i^2f$ has only simple finite poles after the elementary input tests. Thus the decision above also terminates whenever $f$ has at most **two negative residues**, however many positive residues it has: the finite-order argument permits a pole of $p_i$ only at a negative residue of $f$. If all residues of $f$ are positive, each $p_i$ is constant. There is then a direct characterization. Put $k=(\sum_i a_i)f(0)$; the only possible exposed data are $p_i=a_i k$ and $H=k^2/f$. After checking the static row sums, it suffices that each $L_i-L_i(0)$ and $H-H(0)$ has nonnegative linear slope and a representation as that linear term plus a sum of positive multiples of $z/(z+\nu)$, $\nu>0$. Necessity is the exposed diagonal spectral form. Conversely draw the springs $a_i k$ to $v$, put the indicated linear masses at their ports, and implement each load $b z/(z+\nu)$ by a pendant mass $b/\nu$ on a spring $b$. The star and its leaves fit in the disk. This argument also covers constant positive $f$.

**A family with varying cross ratios and unbounded spectral degree.** At each terminal $i$ use a separate unit interior mass with a unit spring to $i$ and a spring of stiffness $b_i>0$ to $v$. Take distinct rational $b_i$, mass one at $v$, and zero terminal masses. With $\lambda_i=1+b_i$ the exposed data are
\[
 L_i=1-1/(z+\lambda_i),\qquad p_i=b_i/(z+\lambda_i),\qquad
 H=z+\sum_i\big[b_i-b_i^2/(z+\lambda_i)\big].
\]
Thus (AF.1) holds with at most one common pole at each terminal, independently of $n$. All $n+1$ simple zeros of $H$ give visible poles of $W$: the increasing real function has one zero in each gap between its $n$ poles and in each of the two exterior intervals, all negative since $H(0)>0$, and $p_i$ is finite and nonzero at each. The $n$ exposed poles at $-\lambda_i$ cancel from $W$, including the matching principal terms in $L_i-p_i^2/H$. The recovered finite list accounts for hidden separator frequencies that never occur as poles of the input. The decision on this class applies to every allowed topology, including inputs for which no realizing graph exists.

**Rejection with four terminals and arbitrarily many rates.** At rate 1 prescribe a residue $R_1$ with all off-diagonals 1 and diagonal $(1/2,7,7,7)$. This is an explicitly nonnegative Gram sum: take the outer products of $e_1/\sqrt6+\sqrt6\,e_j$ for $j=2,3,4$ and of $e_2+e_3+e_4$. At each of any number of other distinct positive rational rates use $\mathbf1\mathbf1^{\mathsf T}$. Set $D=0$, $A=\operatorname{diag}(F(0)\mathbf1)$. One-mass stars for the individual factors give a connected scalar realization with arbitrary wiring. Yet all cross entries $C_{ij}$ equal $f=\sum_\lambda 1/(z+\lambda)$, so $q_1=f$ and the forced exposed diagonal $L_1=W_{11}+f$ has coefficient $+1/2$ at $1/(z+1)$. A passive exposed diagonal can only have nonpositive residues. This excludes every disk realization, regardless of graph size, without factoring the zeros of $f$.

### AF.1. Finite separator recovery after grouping consecutive terminals

The separator test can also use observations at a coarser set of ports without sacrificing the prescribed response at the individual terminals. Partition the terminal circle into $g\ge4$ nonempty consecutive groups. Let $J$ be the zero-one matrix copying a group voltage to all its terminals, and compute $\bar W=J^{\mathsf T}WJ$. Suppose its off-diagonals satisfy the positivity and four-terminal product identities of Appendix AF. No such identities are required **within** the original groups. Any realization of $W$ then has an interior site separating all distinct groups. Moreover a finite computable list suffices for the *ungrouped* exposed matrix.

To see this, identify the members of each group along the boundary and sum their terminal masses. Equivalently add boundary arcs and contract those arcs, which preserves the disk order of the group ports. Its response is exactly $\bar W$ by restriction of the quadratic energy and summation of terminal forces. The separator obtained for this grouped graph is an interior vertex, distinct from all contracted terminal groups. Any original path avoiding it between different groups would still give such a connection after identification. Undoing that identification therefore leaves the separator $v$ in the original graph. The argument uses grouping only to detect the separator.

Compute the finite possibilities $\bar p_A,H$ of Appendix AF from $\bar W$ (this finite recovery did not require (AF.1)). For each original terminal $i$ of group $A$, any other group $B$ gives its individual coupling to $v$ as
\[
              p_i(z)=\frac{H(z)}{\bar p_B(z)}
                             \sum_{j\in B}(-W_{ij}(z)).
\]
Indeed on the exposed graph distinct groups have no direct cross response, $\bar p_B=\sum_{j\in B}p_j$, and the emergent cross coupling is $p_i p_j/H$. The denominators are nonzero rational functions. Check the formula using every other group, the sums within each group, and the individual cross identities. A zero individual $p_i$ is allowed. The entries on each group after exposure are then exactly $W_{AA}+p_Ap_A^{\mathsf T}/H$, where $p_A$ here is the column of *individual* couplings. All exposed entries, including the diagonal $H$, are now prescribed rational functions.

It remains exactly to realize one module per group, on its terminals in their original order with $v$ in the complementary gap. Each original branch has this disk order: take a path from $v$ to a terminal of another group meeting the branch only at $v$, and slit to the outer boundary along it. A port-free part at $v$ can be assigned to any branch. Conversely put the module disks in sectors at $v$ in group order. All proper residues allocated at the shared diagonal must be nonnegative and sum to the given coefficient at $v$ at each rate; a branch cannot introduce another rate there by positive semidefinite addition. The branch diagonal at $v$ has static value $\sum_{i\in A}p_i(0)$ by its row sum. The slope can all be assigned once as the mass at $v$. These are finitely many real allocation variables; gluing the branch matrices then gives exactly the specified exposed response and hence $W$. If a group branch has terminal-only components disjoint from $v$, they are allowed in this intermediate assembly. Such components would be disconnected in the final graph since the group has no exterior connection except at $v$; the required connected static rank excludes them on an accepted input.

For example, if every group has at most two terminals and each recovered candidate that passes the elementary checks has at most two distinct exposed rates, this is a complete decision: apply AD, D or C to each branch. Bounded graph feasibility with the allocation variables shared across the tests is one implementation. The rates of the given $W$ itself need not be the rates of these modules. For arbitrary group sizes and rates the finite recovery still removes the unknown separator functions, while actual realizability of the smaller modules remains an obligation.

## Appendix AG. A covariance obstruction at the slow pole

Suppose the least visible rate is $\alpha$ and its residue is $aa^{\mathsf T}$ with $a>0$ on all terminals, $n\ge4$. Put $J=\operatorname{diag}(a)$ and form from the input
\[
             H=J^{-1}\left(\sum_{\lambda>\alpha}
                       \frac{R_\lambda}{(\lambda-\alpha)^2}\right)J^{-1}.
\]
Call a vector circularly unimodal if for every real level $t$ its entries minus $t$, in boundary order and omitting zeros, have at most two sign changes. Equivalently it is weakly increasing from a minimum to a maximum on one arc and weakly decreasing on the complementary arc, allowing constant vectors and ties (use the separating-level argument of Z). Disk realizability implies that $H$ is a sum of outer products of such vectors. In particular, for four chosen terminals in their cyclic order, writing $H_4$ for their principal block and $v=(1,-1,1,-1)^{\mathsf T}$, one has the input inequality
\[
                        v^{\mathsf T}H_4 v\le2\operatorname{tr}H_4. \tag{AG.1}
\]
The number of distinct visible rates and the ranks of the faster residues are arbitrary. The full cone test is effective: conic Carathéodory retains at most $n(n+1)/2$ summands, the positive weights can be absorbed into the vectors, and the arc order constraints give a finite union of systems of weak linear inequalities.

**Moving the frequency origin.** In any realizing graph and for any real $\sigma>-\alpha$, fix $h_T=\mathbf1$ and solve $(L+\sigma M)_{I,:}h=0$. The interior block is positive definite. To see this eliminate massless vertices, whose Dirichlet block is positive definite. Each remaining connected massive block has a strictly positive lowest eigenvector after mass normalization and a nonzero nonnegative terminal coupling. Its lowest rate is visible; positive semidefinite residues of other blocks cannot cancel it. Every such rate is therefore at least $\alpha$. The interior block has nonpositive off-diagonals and a nonnegative inverse, strictly positive within each connected block. Since each block touches the boundary, $h_I>0$. This argument applies also to wholly massless components.

Give edge $ij$ stiffness $h_i h_j k_{ij}$ and site $i$ mass $h_i^2 m_i$. The resulting pencil equals the congruence of $L+(\sigma+s)M$ by $\operatorname{diag}(h)$, minus the diagonal of the terminal vector $W(\sigma)\mathbf1$ (extended by zeros in the interior). The off-diagonals agree and the interior rows of the constant pencil sum to zero by the definition of $h$; at the boundary the indicated diagonal enforces the same row sum. Its response is exactly $W(\sigma+s)-\operatorname{diag}(W(\sigma)\mathbf1)$. The original and transformed networks have the same disk embedding. At $s=0$ a grounded two-site injection in the original at $z=\sigma$ has the same signed terminal currents as a two-site injection in the transformed static network, by rescaling the injected forces. Hence the two-source sign bound in AE.3 holds on the entire interval $(-\alpha,\infty)$. This construction is reversible: shifting the transformed response by $-\sigma$ with the same diagonal correction recovers $W$, by $W(0)\mathbf1=0$.

**The component carrying the slow pole.** Each positive semidefinite summand of $aa^{\mathsf T}$ has image in $\mathbb R a$, so any component contributing there touches every terminal. A connected interior reaching all terminals prevents any other component from joining two nonconsecutive terminals: a simple path in the other component separates the two open boundary arcs, and the first interior would have to meet both. Thus precisely one component contributes at $\alpha$, all others with a proper contribution have at most two consecutive attachments, and their least rate exceeds $\alpha$.

Use the normalized $K,B$ of this full component, with positive unit slow vector $u$ chosen so $B^{\mathsf T}u=a$. For its spectral projections $P_\lambda$ define
\[
             G=\sum_{\lambda>\alpha}\frac{P_\lambda B}{\lambda-\alpha},
             \qquad g_i=G_{i,:}J^{-1}/u_i .
\]
Terms at invisible eigenvalues vanish. For $\tau=z+\alpha\downarrow0$, the $i$th row of $(K+zI)^{-1}B$, divided by $u_i$ and right-multiplied by $J^{-1}$, is $\mathbf1^{\mathsf T}/\tau+g_i+O(\tau)$. These rows differ from physical displacement-transfer rows by positive site and terminal factors, so their two-row spans obey the sign bound just proved. For any sites $i,j$ and real level $t$, subtract $1+\tau t$ times the normalized row of $j$ from that of $i$. Its limit is $g_i-g_j-t\mathbf1^{\mathsf T}$. Four strict alternating signs in that limit would persist at a small positive $\tau$. Therefore $g_i-g_j$ is circularly unimodal for every pair.

With probabilities $\mu_i=u_i^2$ the mean of $g_i$ is zero because $u^{\mathsf T}G=0$. Its covariance is $J^{-1}G^{\mathsf T}GJ^{-1}$, exactly the full component's contribution to $H$ by orthogonality of the spectral projections. Equivalently it is half the mean outer product of the difference of two independent samples. This proves the required cone membership for that component. Every other massive component contributes the Gram matrix of $(K-\alpha I)^{-1}BJ^{-1}$ with columns extended by zeros on the remaining terminals. Each row is nonnegative by inverse positivity and is supported on a singleton or a consecutive pair; it is circularly unimodal. Adding those rows proves the assertion for $H$.

For (AG.1), a restriction of a circularly unimodal vector to a cyclic subsequence is still circularly unimodal. Change its overall sign if necessary so that $v^{\mathsf T}x\ge0$. Some positive-sign position $i$ of $v$ has $x_i\le x_j$ at some negative-sign position $j$, since otherwise a level strictly separating the two position classes would alternate. Hence $0\le v^{\mathsf T}x\le(v-e_i+e_j)^{\mathsf T}x\le\sqrt2\|x\|$. Squaring and summing over the outer products proves the inequality.

**A dense rational test.** Take four terminals, rates $1,2$, slow residue $\mathbf1\mathbf1^{\mathsf T}$ and fast residue $Q=vv^{\mathsf T}/4+I/10$. Use zero terminal masses and constant coefficient $A=\operatorname{diag}(F(0)\mathbf1)+2L_{\rm rim}$, with $F(z)=\mathbf1\mathbf1^{\mathsf T}/(z+1)+Q/(z+2)$ and $L_{\rm rim}$ the unit cycle Laplacian. Both $Q$ and $S_0$ have full rank, and every leading pair coupling is strictly positive. This input has a scalar positive realization with crossings allowed: use two rows $B_{\pm,:}=(\mathbf1\pm v/2)^{\mathsf T}/\sqrt2$, slow vector $u=(1,1)^{\mathsf T}/\sqrt2$, and $K=2I-uu^{\mathsf T}$. The scaling $h=K^{-1}B\mathbf1$ of AE.3 gives actual springs and masses. Add one private fast star per terminal for the $I/10$ term and rim springs of stiffness 2.

Write $g=1/(z+1)$ and $k=1/[4(z+2)]$. The crossing pairing has both factors $g+k$, and both other pairings have factors $2+g-k$. The two order-two circular minors both equal $(2+g-k)^2-(g+k)^2=4+3/(z+1)$. These are completely monotone on $z>0$, as are the individual positive cross responses: $g-k$ has inverse Laplace density $e^{-t}-e^{-2t}/4>0$. This checks every disjoint circular minor in four ports. Nevertheless $H=Q$, $v^{\mathsf T}Qv=22/5$ and $2\operatorname{tr}Q=14/5$. The strict failure of (AG.1) excludes every disk realization regardless of the number of hidden sites.

### AG.1. A regular-frequency test without a residue-rank hypothesis

For any nonaffine input passing the spectral tests, any $z>-\alpha$ and any real terminal vector $q$, form
\[
   H_z=W'(z)-D=\sum_\lambda\frac{R_\lambda}{(z+\lambda)^2},\qquad
   C_{z,q}=(q^{\mathsf T}H_zq)H_z-(H_zq)(H_zq)^{\mathsf T}.
\]
If a disk exists, $C_{z,q}$ is a sum of outer products $ww^{\mathsf T}$ with $q^{\mathsf T}w=0$ and at most two cyclic sign changes in $w$. In particular, on **any four chosen terminals in cyclic order**, with $v=(1,-1,1,-1)^{\mathsf T}$ and $C_4$ the corresponding principal block,
\[
                         v^{\mathsf T}C_4v\le3\operatorname{tr}C_4. \tag{AG.2}
\]
Both this family and the stronger cone condition are finite real quantifier-elimination tests, universally quantifying $z,q$ and bounding the number of outer products by $n(n+1)/2$. Zero vectors and the case $q^{\mathsf T}H_zq=0$ cause no exception.

Indeed let $x_i$ be the transpose of row $i$ of $(K+zI)^{-1}B$ on all positive sites after massless elimination. Then $H_z=\sum_i x_ix_i^{\mathsf T}$. Expansion gives $C_{z,q}=\sum_{i<j}w_{ij}w_{ij}^{\mathsf T}$ for $w_{ij}=(q^{\mathsf T}x_i)x_j-(q^{\mathsf T}x_j)x_i$. Each $w_{ij}$ is perpendicular to $q$ and is a two-source output, up to the positive row scalings already accounted for in AE.3 and AG. On the four chosen positions change its overall sign to make $v^{\mathsf T}w\ge0$, writing $w$ here for the restriction. Some $v_iw_i\le0$, since four alternating strict signs are impossible. Omitting that coordinate from the inner product and applying Cauchy–Schwarz gives $v^{\mathsf T}w\le\sqrt3\|w\|$. This proves (AG.2).

For a check with **three distinct poles and all residues positive definite**, add $I/100$ to the slow residue of the dense example in AG, add a third residue $I/100$ at rate 3, and adjust the constant diagonal for the static row sums. All added terms are realizable by private one-mass branches; the cross entries and all disjoint circular minors stay as in that example. With $z=1$, $q=\mathbf1$, one obtains
\[
      \frac{C_{1,q}}{q^{\mathsf T}H_1q}
       =vv^{\mathsf T}/36+c(I-\mathbf1\mathbf1^{\mathsf T}/4),
       \qquad c=1/400+1/90+1/1600 .
\]
The left side of (AG.2) minus its right side for this normalized matrix is $1/9-5c=23/576>0$. Thus disk synthesis fails with arbitrary hidden order, although the rank-one slow hypothesis is absent.

**Keeping the same hidden directions across frequencies.** One can strengthen these necessary tests without assuming any particular residue ranks. Take the algebraic minimal symmetric realization $(\Lambda,C)$ of E.1–E.2, of dimension $r$. Test for at most $r(r+1)/2$ real columns $y_i\in\mathbb R^r$ such that
\[
              \sum_i y_i y_i^{\mathsf T}=I_r,\qquad y_i^{\mathsf T}C\ge0.
\]
For each $z>-\alpha$ require that $f_i(z)=y_i^{\mathsf T}(\Lambda+zI)^{-1}C$ is entrywise nonnegative. For every subset of $k$ retained rows require that every vector in the span of their $f_i(z)$ has at most $2(k-1)$ cyclic sign changes, for $1\le k\le\lfloor n/2\rfloor$. This is again a finite semialgebraic test after clearing positive denominators and enumerating forbidden strict sign subsequences. In an actual graph, the isometry of E.1 first gives possibly many such rows: inverse positivity yields their nonnegative transfer, and the signed-component argument of Z bounds the output of any $k$ sources. The same argument at negative $z$ uses the diagonal rescaling in AG. Conic Carathéodory applied to the identity decomposition retains the stated number of original directions with positive rescaling. The requirements on subsets and all frequencies persist under that selection. Thus failure excludes every realizing disk. Success supplies consistent observable rows but does not enforce the local force balance (E.12) or produce the embedded springs.

## Appendix AH. Three-pole pairs with rank-one middle and fast residues

Consider a two-terminal response passing the basic spectral and static checks, with three distinct rates $\alpha<\beta<\gamma$. Suppose the residues at $\beta,\gamma$ each have rank one. The slow residue may have either rank. Write $c_1,c_2,c_3$ for the three cross coefficients. Then a scalar disk realization exists **if and only if**
\[
 c_1\ge0,\qquad c_1+c_2+c_3\ge0,\qquad
                 (\gamma-\alpha)c_1+(\gamma-\beta)c_2\ge0.       \tag{AH.1}
\]
The necessary tests apply even to scalar networks with crossings and arbitrarily fast invisible modes. On acceptance U.1 constructs a disk using only the three prescribed rates. In particular no assumption on a hidden spectral ceiling is needed in this class.

The leading cross sum is $B_{:1}^{\mathsf T}B_{:2}\ge0$. A prospective component has nonnegative slow cross coefficient at its lowest rate, so $c_1\ge0$. Necessity of the last inequality only needs work on components whose middle cross coefficient is negative. Such a component must start at $\alpha$, since its lowest terminal mode has nonnegative couplings. If its fast cross coefficient is nonpositive, its own nonnegative leading cross sum already gives $c_{1,\rm loc}\ge -c_{2,\rm loc}$. Thus consider a component with local signs $+,-,+$. Positive semidefinite addition bounds its middle and fast residue ranks by the global ones. We prove the inequality for this component and then sum.

With $K,B$ the local normalized matrices, let $u>0$ be the unit slow vector. Give site $i$ weight $\mu_i=u_i^2$ and define
\[
      L_*x=\operatorname{diag}(u)^{-1}(K-\alpha I)\operatorname{diag}(u)x .
\]
It is self-adjoint for these probabilities and annihilates constants. At site $i$ it is $\sum_{j\ne i}t_{ij}(x_i-x_j)$ with $t_{ij}=-K_{ij}u_j/u_i\ge0$. Divide the two columns of $B$ by $u_i$ rowwise. Positively scale the two columns to make their projections onto the fast eigenspace equal, possible because that projected Gram matrix has rank one and positive cross entry. The scaling multiplies every local cross coefficient by the same positive number. Call the resulting two nonnegative site functions $f,g$. The middle projections are opposite multiples of one function since the middle cross coefficient is negative and the rank is one. By the spectral expansion there are constants $a,b,l,m>0$ and mean-zero functions $\phi,V$ such that
\[
 f=a+l\phi+V,\qquad g=b-m\phi+V,\qquad
 L_*\phi=d\phi,\qquad L_*V=D_* V,
 \qquad d=\beta-\alpha,\quad D_*=\gamma-\alpha .
\]
The first two local cross coefficients are now $ab$ and $-lm E\phi^2$.

Set $p=(b-a)/(l+m)$, $X=(\phi-p)_+$, $Y=(p-\phi)_+$, and $h=\min(f,g)$. Then $f=h+(l+m)X$, $g=h+(l+m)Y$, and $E\phi(X-Y)=E\phi^2$. On $X>0$, positivity of $g$ gives $V\ge m\phi-b$. On $Y>0$, positivity of $f$ gives $V\ge-l\phi-a$. Hence
\[
        lm E\phi^2\le l E(VX)+m E(VY)+lb E X+ma E Y.             \tag{AH.2}
\]
The convex positive-part function gives pointwise
\[
 L_*X\le d(X+p\mathbf1_{X>0}),\qquad L_*Y\le d(Y-p\mathbf1_{Y>0}).
\]
Indeed use the tangent slope $1$ or $-1$ on the positive branch and zero otherwise, including at the kink, in each term of the graph Laplacian. Multiply the first inequality by $g\ge0$ and integrate. Self-adjointness gives $E(gL_*X)=E(XL_*g)$; the middle-mode terms cancel, leaving $(D_*-d)E(VX)\le db E X+dp E(g\mathbf1_{X>0})$. Similarly multiply the second by $f$ to obtain $(D_*-d)E(VY)\le da E Y-dp E(f\mathbf1_{Y>0})$. Substituting into (AH.2), using $E X=(a-Eh)/(l+m)$ and $E Y=(b-Eh)/(l+m)$, yields
\[
 (D_*-d)lm E\phi^2
 \le D_* ab- D_*\frac{lb+ma}{l+m}E h
       +dp\big[l E(h\mathbf1_{X>0})-m E(h\mathbf1_{Y>0})\big].
\]
Here $g=h$ on $X>0$ and $f=h$ on $Y>0$. If $p\ge0$ the last term is at most $d l(b-a)E h/(l+m)$; if $p<0$ it is at most $d m(a-b)E h/(l+m)$. Both bounds are at most $D_*(lb+ma)E h/(l+m)$. This proves $(D_*-d)lm E\phi^2\le D_*ab$, as required. Summing over all components proves necessity. Sufficiency is the construction of U.1. The same argument proves that any violation with three visible rates requires a component with a middle or fast **local residue of rank two**, in addition to an invisible rate above $\gamma$ as proved in U.1.

For a sharp rational boundary take rates $1,2,3$, slow residue $\mathbf1\mathbf1^{\mathsf T}+e_1e_1^{\mathsf T}$, middle residue $bb^{\mathsf T}$ for $b=(2,-1)^{\mathsf T}$, and fast residue $kk^{\mathsf T}$ for $k=(2,1)^{\mathsf T}$. Use $D=0$ and $A=\operatorname{diag}(F(0)\mathbf1)$. The cross coefficients $(1,-2,2)$ attain equality in the second test with a strictly positive leading cross sum. They split as $(1,-2,1)+(0,0,1)$, the first a positive constant-numerator path and the latter a fast one-pole branch. Give the path slow residue $\mathbf1\mathbf1^{\mathsf T}$, the entire middle residue, and half the fast residue. A private slow branch supplies $e_1e_1^{\mathsf T}$. Replacing the middle residue by $5bb^{\mathsf T}/4$ gives $(1,-5/2,2)$. Its proper cross time kernel is $e^{-t}(1-5e^{-t}/2+2e^{-2t})>0$ for all $t\ge0$ by the negative quadratic discriminant, and its leading cross sum is positive. The second test rejects it for any hidden spectrum.

**Consequences for size and localized spectra.** In particular every two-terminal input of observable dimension at most three is decided, with no assumption on the number of physical masses. Three distinct poles at that dimension all have rank one, and fewer poles are covered by C and D. The component test of Z.2 can also admit the following additional option for a prospective support $U$ of size two. Above its lowest rate $\mu$ at most two spaces $E_\lambda(U)$ are nonzero, and if both occur each has dimension one. Every such three-rate component has the two required local rank bounds and is decided by AH. Its positive replacement has at most 18 positive masses by the sign-compatible path decomposition of U and U.1 (at most three residue coordinates, at most three poles per path, with private leaves included in the bound of U). Thus one may use $\max(N,20)$ as the per-component vertex bound in Z.2 with this extra option. The global number of poles can be arbitrarily large.

### AH.1. A planar pair that forces an invisible faster rate

The rank condition in AH matters even when the slow and fast terminal directions are identical. Take two terminals $L,R$ and five interior vertices $x,q,p,y,t$. Give the latter, in this order, masses
\[
              25/16,\quad81/16,\quad12,\quad147/8,\quad147/8
\]
and use zero terminal masses. Join $x$ to each terminal with stiffness $5/4$, join $L$ to $y$ and $R$ to $t$ with stiffness $63$, and use interior springs $xq,qp,py,pt$ of stiffness $135/16,27,21/2,21/2$ respectively. There are three internally disjoint paths from $x$ to $p$. Put the paths through $L,R$ on the outside and $xqp$ between them. This gives the required disk.

In mass-normalized coordinates the interior diagonal is $(7,7,4,4,4)$, with off-diagonals $-3,-2\sqrt3,-1/\sqrt2,-1/\sqrt2$ on those four interior edges. The columns of $B$ are $e_x+6\sqrt6\,e_y$ and $e_x+6\sqrt6\,e_t$. The odd unit vector $(e_y-e_t)/\sqrt2$ has rate $4$. On the even coordinates $x,q,p,(e_y+e_t)/\sqrt2$ the tridiagonal matrix has diagonal $(7,7,4,4)$ and off-diagonals $-3,-2\sqrt3,-1$; its characteristic polynomial is $(X-1)(X-4)(X-6)(X-11)$. For each distinct eigenvalue $j$ the visible coefficient is $B^{\mathsf T}\prod_{k\ne j}(K-kI)/(j-k)\,B$, with the quotient taken factor by factor. This gives
\[
 A=(257/4)I,\qquad R_1=8\mathbf1\mathbf1^{\mathsf T},\qquad
 R_4=\tfrac12\begin{pmatrix}391&-41\\-41&391\end{pmatrix},\qquad
 R_6=(27/2)\mathbf1\mathbf1^{\mathsf T},\qquad R_{11}=0.
\]
The cross coefficients sum to one, while their rate-weighted sum is seven. In **any** realization, $B_{:1}^{\mathsf T}K B_{:2}\le(\max_i K_{ii})B_{:1}^{\mathsf T}B_{:2}$ because all off-diagonals of $K$ are nonpositive. Thus some diagonal is at least seven, so some actual eigenvalue is at least seven. Only $1,4,6$ are visible. This proves that every realization has a faster hidden eigenvalue, including every possible alternate disk wiring. The local middle residue has rank two, and just that one additional rank suffices to cross the boundary (AH.1).

**No ceiling from the visible rates alone.** Even with the three visible rates fixed at $1,2,3$ and the same five-site topology, the necessary hidden rate is unbounded. For any rational $X>3$ put $\theta=2X$, $\epsilon=1/(4X)$, $\xi=\theta+\epsilon$, and $s=2+\epsilon$. Use the same even tridiagonal block with diagonal $(X,2+\theta-X,s,2)$ and consecutive negative off-diagonals of magnitudes $b,r,t$ defined by
\[
 b^2=(X-2)(\theta-X),\qquad
 r^2=\frac{(\theta-1)(\theta-3)(\xi-\theta)}{\theta-X},\qquad
 t^2=1-\epsilon\left[(X-2)+\frac{(X-1)(X-3)}{\theta-X}\right].
\]
All are positive: the bracket is less than $2X$ for $X>3$. Its first two sites have characteristic polynomial $(z-2)(z-\theta)$. The full characteristic polynomial divided by $z-2$ is
\[
          [(z-s)(z-2)-t^2](z-\theta)-r^2(z-X).
\]
It equals $(z-1)(z-3)(z-\xi)$: the cubic is monic, the quadratic coefficient is fixed by the trace, and substitution at $\theta$ and $X$ gives equality at two distinct points. Split its last coordinate into the symmetric pair $y,t'$ with individual diagonal $2$ and springs in the normalized matrix of magnitude $t/\sqrt2$ to $p$. This adds one odd eigenvector at rate $2$.

Let $w$ be a top eigenvector of the even block. Its first and last entries are nonzero and opposite in sign: alternating the four coordinate signs makes the off-diagonals positive, and a scalar diagonal shift followed by Perron positivity gives the claim. Use the two terminal columns $e_x+ke_y, e_x+ke_{t'}$ for $k=-\sqrt2\,w_x/w_{\rm last}>0$. This cancels $\xi$ in both columns. In the eigenbasis of the even block the two endpoint coordinates have equal signs at eigenvalues $1,3$, by oscillation or the alternating signs of the endpoint resolvent residues $-brt/\prod_{j\ne\lambda}(\lambda-j)$. The positive sum of the two endpoint drives sees both. The odd mode always sees the terminal drives at rate $2$. Thus the visible set is exactly $1,2,3$.

The matrices define a scalar graph by $h=K^{-1}B\mathbf1>0$, interior masses $h_i^2$ and physical springs as in AE.3. Its support has the same disk drawing. The resulting response has rational coefficients. Squared off-diagonals of the even block are rational, so its endpoint diagonal resolvents are rational functions over $\mathbb Q$ by the principal cofactors. Its end-to-end resolvent numerator is a signed product $brt$. At the rational eigenvalue $\xi$ the last entry of the adjugate column for the first endpoint is a signed $brt$, while the first entry is a nonzero rational principal determinant. Consequently $k^2$ and $kbrt/\sqrt2$ are rational. These are the only radicals that can enter the terminal resolvent after the even/odd split. Its constant diagonal follows from the static row sums; it has zero off-diagonal. Finally $B_{:1}^{\mathsf T}B_{:2}=1$ and $B_{:1}^{\mathsf T}KB_{:2}=X$ since the two distinct leaf sites have no mutual edge or edge to $x$. Every realization therefore has a rate at least $X$. The middle residue must have rank two by AH, since otherwise (AH.1) would force $X\le3$. Thus the observable dimension is four throughout, and every realization needs at least five positive interior masses to accommodate the extra rate. The displayed disk attains this minimum. This excludes a hidden-rate ceiling depending only on the pole locations, even with fixed terminal count, residue ranks and minimum positive-mass count. It leaves open bounds depending on the full rational coefficients or on graph size.

## Appendix AI. Exact projection onto one terminal cross function

Prescribe just the nonzero proper cross entry $f(z)=\sum_{j=1}^s c_j/(z+\lambda_j)$ for two terminals, with distinct positive real algebraic rates in increasing order and nonzero real algebraic coefficients. Allow the two diagonal functions to be chosen. A scalar disk realizes $f$ exactly if and only if
\[
                   h(t)=\sum_j c_j e^{-\lambda_jt}>0
                           \qquad\hbox{for every }t>0 .           \tag{AI.1}
\]
A positive instance has a finite algebraic construction. For rational $f$ its full response can be chosen rational. The construction uses one mass path, a spring from its first site to the first terminal, and springs from selected sites to the second terminal. Additional rates may be visible on the first diagonal. This freedom is material even when the attempted full input has only three poles, as the example below shows. If the rate differences are commensurate, (AI.1) is a terminating decision: factor out the slow exponential and test strict positivity of a polynomial on $0<x<1$ by real algebraic methods. A single rate requires $c_1>0$.

Necessity follows componentwise from $B^{\mathsf T}e^{-tK}B$. In a connected massive block, $e^{-tK}$ is strictly positive for $t>0$, by shifting to an irreducible nonnegative matrix and taking its exponential series. A nonzero cross entry requires a block seeing both terminals. Positivity of a density also plays a role in O’Cinneide's characterization of rational phase-type laws; the bidiagonal Markov representation there allows directed transitions. We construct a symmetric stiffness with a disk embedding. [Characterization theorem](https://doi.org/10.1080/15326349908807134) · [Bidiagonal representations](https://doi.org/10.2307/1427620)

**Choosing interpolation nodes.** Let $m$ be the order of vanishing of $h$ at zero, allowing $m=0$. Then $H_j=\sum_i c_i(-\lambda_i)^j$ vanishes for $j<m$ and $H_m>0$. Also $c_1>0$ by the large-time asymptotic. For all sufficiently large rational $R>\lambda_s$,
\[
                    \sum_i c_i(1-\lambda_i/R)^k>0
                       \quad\hbox{for every integer }k\ge m.
\]
Here are details of the uniformity in $k$. For $k/R$ small and $k\ge m$ expand by the binomial theorem. The first term is $\binom{k}{m}H_m/R^m$. With $C=\sum_i|c_i|$, the absolute remainder divided by $\binom{k}{m}/R^m$ is at most $C\lambda_s^m(\exp(\lambda_s k/R)-1)$, since $\binom{k}{m+j}/\binom{k}{m}\le k^j/j!$. This handles $k/R\le\delta$ for a fixed $\delta>0$. On any compact interval $\delta\le k/R\le T$, the powers converge uniformly to $e^{-\lambda_i k/R}$ as $R\to\infty$, and $h$ has a positive minimum there. For $k/R\ge T$, the ratios of the other powers to the first are at most $e^{-(\lambda_i-\lambda_1)k/R}$. Take $T$ sufficiently large for strict domination by the slow term.

Choose $k_0\ge m$ with $c_1(R-\lambda_1)^{k_0}>\sum_{i>1}|c_i|(R-\lambda_i)^{k_0}$. Use $k_0$ nodes initially equal to $R$, followed by $\lambda_s,\ldots,\lambda_1$. For each prefix of length $d$ strictly less than the full length form
\[
                   N_d=\sum_i c_i\prod_{j=1}^d(\theta_j-\lambda_i).
\]
The preceding argument gives $N_d>0$ for $m\le d\le k_0$. For later prefixes the slow term still dominates: each appended factor is nonnegative at every still surviving rate, and its ratio to the factor at $\lambda_1$ is at most one. Terms at earlier appended rates vanish. Perturb the first $k_0$ nodes to distinct rational numbers above $\lambda_s$. All required strict inequalities persist by continuity of this finite list. For $d<m$ the sum is exactly zero for **every** polynomial of degree at most $d$ by the vanishing moments. All choices can be found by algebraic enumeration of finite node lists and strict tests, which must succeed under (AI.1).

**An irreducible symmetric path.** Put positive weights proportional to $1,\eta,\eta^2,\ldots$ on the ordered node list, with rational $\eta>0$ small and total weight one. The degree-$d$ monic orthogonal polynomial $P_d$ for this measure tends coefficientwise to $\prod_{j\le d}(x-\theta_j)$ as $\eta\downarrow0$. Indeed its squared norm is at most that of this competitor, $O(\eta^d)$. At each of the first $d$ nodes its value tends to zero, since the corresponding weight has order $\eta^{j-1}$ with $j\le d$. Interpolation of the difference of the two monic polynomials now proves convergence. Thus $\sum_i c_i(-1)^dP_d(\lambda_i)>0$ for $d\ge m$ up to one less than the number of nodes, with zero for $d<m$.

In the orthonormal basis $p_d=(-1)^dP_d/\|P_d\|$, multiplication by $x$ is a positive definite Jacobi matrix $K$ with strictly negative consecutive off-diagonals, by the three-term recurrence of H.3. Take $B_1=e_1$ (the constant polynomial). As a function on the spectral nodes take $B_2(\lambda_i)=c_i/w_i$ at the original rates with weights $w_i$, and zero at the auxiliary nodes. Its coordinates on the mass path are the nonnegative numbers $\sum_i c_i p_d(\lambda_i)$. The cross resolvent in these two vectors is exactly $f$. The scaling by $K^{-1}(B_1+B_2)>0$ gives physical masses and springs as in O. A fan to terminal 2 along one side of the path leaves terminal 1 accessible at the first endpoint. At least one entry of $B_2$ is positive, so the graph is connected.

For a rational full response when $f$ is rational, keep auxiliary nodes rational as above. Approximate the chosen positive weights at the distinct nodes by values of a single rational-coefficient polynomial, then normalize to total one. Such an approximation follows by interpolating arbitrary real values first and approximating the finitely many coefficients by rationals. Moment positivity is preserved by sufficiently close approximation because monic orthogonal coefficients are continuous for strictly positive weights; the lower degree zeros hold identically. The whole pole set is stable under algebraic conjugation. The weight sum is rational, and the resulting weights transform together with their nodes under conjugation. So do the cross residues of rational $f$. The diagonal residue lists are $w_i$ and $c_i^2/w_i$ (take $c_i=0$ at the auxiliary nodes). Both diagonal resolvents are rational over $\mathbb Q$. Static row sums give a rational constant diagonal, with zero constant off-diagonal and zero terminal masses.

**A test with prescribed diagonal budgets.** For a full two-terminal input passing the basic tests one can search a single path of this type together with independent private leaves on both terminals, in either terminal orientation. Choose some of the available diagonal rates as additional path nodes, include every nonzero cross rate, and choose positive first-terminal path residues $a_i$ bounded above by the given first diagonal residues. Require $c_i^2/a_i$ to fit the second diagonal at those nodes. Form the monic orthogonal polynomials with weights proportional to $a_i$, and require $\sum_i c_i(-1)^dP_d(\lambda_i)\ge0$ at every basis degree. This is finite real algebraic feasibility. The path above with its first column scaled by $\sqrt{\sum a_i}$ and the second scaled inversely gives the prescribed cross residues. Singleton leaves supply every diagonal remainder, a direct spring supplies $-A_{12}$ when positive, and the static row sums determine both constant diagonals. Conversely any such endpoint-driven irreducible path with these private leaves has these weights by its spectral expansion, and its nonnegative second coupling gives the very same inequalities. An unrestricted disk can also use other wiring.

For example use the rejected cross coefficients $(1,-5/2,2)$ of AH with rates $1,2,3$. The time kernel satisfies (AI.1). The node order $5,3,2,1$ already gives strictly positive prefix sums $N_d=1/2,1/2,1/2,8$. For example, path weights $(1000,100,10,1)/1111$ in that node order give positive second-column coordinates by the orthogonal polynomial test. This gives a rational scalar disk completion, with the auxiliary rate $5$ visible at terminal 1 only. AH excludes the particular three-pole diagonal data specified there for this identical cross response.

### AI.1. Fixing one diagonal and combining pairs

One may prescribe the **entire proper diagonal at terminal 2** in AI. Its positive pole residues must include a strictly positive amount at every pole of the cross entry, by positive semidefiniteness of the full residue. Subject to this condition and the usual positive simple rates and nonnegative diagonal residues, (AI.1) is still necessary and sufficient. Indeed scale the first path coupling by a positive number $L$ and the second by $1/L$. All cross coefficients are preserved, all proper residues consumed at terminal 2 shrink by $1/L^2$, and the auxiliary rates consume exactly zero there. Choose a sufficiently large rational $L$ and supply every remaining diagonal residue at terminal 2 by a private one-mass branch. Use the positive scaling of the sites again to obtain actual springs. For rational prescribed data the completion stays rational. A specified constant pair stiffness and either terminal mass can be installed directly, with the constant diagonals then determined by the static row sums.

More generally, prescribe all proper cross entries on $n$ ordered terminals, with simple positive rates in the denominator convention above. Suppose their nonzero interaction edges are noncrossing, and prescribe proper diagonals at any independent set of terminals in that graph. Diagonals at all other terminals may be chosen. Prescribe nonnegative terminal masses and constant pair stiffnesses too. Then the following conditions are necessary and sufficient.

* Every nonzero cross entry satisfies (AI.1), and every prescribed diagonal has nonnegative residues including a strictly positive one at each incident cross pole.
* The constant pair stiffnesses, with diagonals chosen for zero row sums, form a circular planar static response. No nonzero constant pair alternates with a proper interaction edge.
* The union of the static pair support and the proper interaction graph is connected.

For necessity, by the clique argument of S each connected massive interior component connects all its attachments through nonzero proper entries. If a constant pair in that same component alternated with one of its proper pairs, the four attachments would give crossing edges in the proper support. If the two pairs are in different components or the constant pair is a direct spring, their paths cannot alternate. More explicitly, a constant pair from a massive component is also proper there by the leading Gram argument of AE; a purely static component supplying it has its own terminal-avoiding path. Static circular planarity follows by the large-frequency circular minors as in S. At frequency zero the pair weights are the specified static weights plus $f_{tu}(0)>0$ on each proper edge, so static rank gives precisely the connectivity test.

For sufficiency, on each proper pair construct the path of AI. Choose an endpoint with free diagonal to receive the auxiliary poles. At the other endpoint use the preceding scaling so that, if its diagonal is prescribed, each consumed residue is at most its available value divided by the number of incident edges. Independence guarantees that this choice of orientation is possible. Add private leaves for the remaining prescribed diagonal residues, including at isolated terminals. Place each pair module in a strip and the static components in the complementary faces, exactly as in S. The support condition gives a connected disk. All rational data admit a rational full response by the rational completion in AI. If instead it is promised only that the proper support is triangle-free, S proves that any crossing of its edges forces rejection, so this is also a complete projection characterization for that class. These projection results explain which restrictions persist when some diagonal measurements are unavailable; Q18 specifies every diagonal.

## Appendix AJ. A rank-one cut with two varying boundary profiles

Let a four-terminal input have two distinct visible rates $\alpha<\beta$ and pass the elementary spectral and static checks. Partition the circular order into consecutive pairs $A,B$. Put $C_{ab}=-W_{ab}$ for $a\in A,b\in B$, **including** the constant pair stiffness. Suppose all four entries are strictly positive on $z>0$, $\det C_{AB}=0$ identically, and both the row and column ratios of this block are nonconstant rational functions. More explicitly, for $A=\{1,2\}$ and $B=\{3,4\}$ test $C_{13}/C_{23}$ and $C_{13}/C_{14}$. Then Q18 has a terminating decision and algebraic synthesis on this input class. No restriction on the ranks of the residues or the support of the leading coefficient is needed.

**A separating site.** In a realizing disk there cannot be two vertex-disjoint paths from $A$ to $B$ with distinct endpoints. Two such paths can be trimmed at any intervening terminals. Their pairing must be nonalternating and gives a strictly positive term in the order-two circular minor by K.2, contrary to the zero determinant. The vertex form of Menger's theorem therefore gives a single separating vertex $v$, allowing the separating set initially to contain endpoints. It is interior: each of the four positive entries supplies a path avoiding all terminals except its own endpoints, so no individual terminal hits them all. All these paths traverse $v$. Consequently one connected component of the terminal-deleted graph reaches all four through $v$, no direct spring joins $A$ to $B$, and all other interior components attach within one pair. The latter components have at most the two original visible rates by positive semidefinite addition and have the bounds of C or D, or are static. Only the full component needs a new bound. Its cross block is exactly the input block.

**What clamping can reveal.** Consider the full component alone and remove any terminal masses from its accounting. If it is static or has only one rate use static synthesis or C directly. Otherwise its lowest rate is $\alpha$ and is simple, with strictly positive ground displacement on every interior site. This follows on the normalized positive masses by irreducibility, and on the massless sites by the positive Dirichlet extension. The full component's positive interior minimum is the minimum of spring energy over mass norm squared with the terminals fixed at zero. Clamping $v$ strictly increases this minimum wherever positive masses remain: equality would give a minimizing displacement vanishing at $v$, which is impossible by simplicity and positivity. This reasoning also covers a massless $v$, by static minimization over the massless sites for each fixed massive displacement. In finite dimension the clamped minimum is attained. Thus no clamped branch has rate $\alpha$.

Denote by $U_t(z)$ the displacement of $v$ in the original full component for a unit drive at terminal $t$ and zero at the others. Section 9.3 gives $U_t=P_t/Q$, where $Q=(z+\alpha)(z+\beta)$ and $P_t$ is a polynomial of degree at most two, allowing feedthrough at a massless $v$. Expose $v$ as a port, with diagonal $H(z)$ and pair couplings $p_t(z)$. Its balance equation and Schur elimination give $p_t=HU_t$ and
\[
                    C_{ab}=H U_a U_b\qquad(a\in A,b\in B).
\]
Each $U_t$ is nonzero by positivity of the cross entries. The two polynomials outside either side are linearly independent because their ratio is the corresponding measured nonconstant ratio. They therefore have at most one common distinct root.

For clarity, consider a clamped connected interior piece on the $A$ side with at least one positive mass. Its boundary lies in $A\cup\{v\}$. After eliminating its massless sites let $K'$ be its normalized stiffness and $B'_A,b'_v$ its coupling columns to $A,v$ (insert zero columns for missing contacts). When driven through the original four terminals, its normalized displacement matrix is
\[
           (zI+K')^{-1}\big(B'_A E_A+b'_v U(z)\big),
\]
where $E_A$ restricts the original drives to $A$ and $U$ is the row at $v$. This very displacement has poles only at the original visible rates by the spectral projection formula in the full component. If the clamped piece has a visible rate $\rho\notin\{\alpha,\beta\}$, multiply by $z+\rho$ and set $z=-\rho$. For the spectral projection $P'_\rho$ this gives
\[
                P'_\rho B'_A E_A+(P'_\rho b'_v)U(-\rho)=0.
\]
The vector $P'_\rho b'_v$ must be nonzero, since otherwise the whole projected coupling vanishes. Hence $U_b(-\rho)=0$ at every $b\in B$. The same condition applies to every piece on this side, so the entire side has at most one new rate, in addition to $\beta$. The identical proof works on the other side. A port-free piece touching only $v$ can be assigned to either side; the identity forces a new rate there to be a common zero on both sides. All new residue matrices in an individual piece have rank one, since every projected coupling is a scalar multiple of $P'_\rho b'_v$.

**Bounding the disk.** After exposure, group the pieces into two networks on at most three terminals each. Each admits the disk order with $v$ in the complementary gap: a path from $v$ to an opposite-side terminal avoiding this network gives a slit from $v$ to the exterior. Put the mass at $v$, if any, on just one side. A connected three-terminal side is replaceable using at most 24 vertices by AD, or C for a single pole (on three ports the one-pole bound of C may be used in place of 24). If a side is disconnected, apply the corresponding bounds independently to its connected parts; each part meets a boundary port. A conservative common bound is $3[24+1+3^2(3\cdot2+1)]$ vertices per side, including its ports. Draw the replacements in sectors meeting only at $v$ and make $v$ interior again. This recovers the full component by the same Schur complement. Direct springs and other original terms with at most two attachments have the bounds of Section 9.2, C and D. For instance, retain at most $4\cdot4\cdot5/2=40$ original response terms by the conic reduction of Section 9.2, scaling their springs and masses together; each retained term has a replacement on fewer than 600 vertices. At most $4+40\cdot600$ vertices suffice in total. Section 7 decides and synthesizes the full rational input without prior knowledge of $v$, $U$, or the individual component responses.

**A disk with new rates on both sides.** Use massless sites $v,h$ joined by a unit spring. On the $A$ side a mass $19/10$ is joined to $v,1,2$ by springs of stiffness $1,2,1$ respectively, and $v$ is joined directly to $1,2$ with stiffnesses $1,2$. On the $B$ side put a private unit mass at each of $3,4$, joined by unit springs to its terminal and to $h$. Join $h$ directly to $3,4$ with stiffnesses $1,3$. Terminal masses are zero. Draw the two sides on opposite sides of $vh$ with each pair on its own boundary arc. Eliminating $v$ first leaves normalized diagonal $2I$ on the three masses before eliminating $h$, coupling column $b=(1/(5\sqrt{19/10}),1,1)^{\mathsf T}$ to $h$ and stiffness $34/5$ there. The full normalized block is $2I-bb^{\mathsf T}/(34/5)$, giving the two distinct visible rates $2-\|b\|^2/(34/5)$ and $2$. The normalized coupling after elimination has strictly positive entries on all three masses and four terminals, and its terminal columns are not all parallel to $b$.

With $v$ clamped, the left side has rate $40/19$ and the right side has rates $12/7,2$. The couplings of $v$ to $1,2$ are $1+2/(4+19z/10)$ and $2+1/(4+19z/10)$; those to $3,4$ have ratio $(1+1/(z+2))/(3+1/(z+2))$ by elimination of $h$. Both ratios vary as required. The two disjoint paths $1v2$ and $3h4$ give a strictly positive other order-two minor. Thus the all-pairing identities of AF do not apply to this dense leading matrix. The example also shows why clamped branches cannot simply be searched at the original pair of rates.

### AJ.1. Counting clamped poles from observable row spaces

The cut also yields an input bound at arbitrary pole count. Take any two consecutive blocks $A,B$ partitioning the circle, each of size at least two, with strictly positive cross block $C_{AB}$ on the positive axis and normal rank one. Every two-by-two minor of this block is circular up to the ordering sign. The same disjoint-path argument and Menger's theorem therefore force one interior separator $v$ for the two blocks. Use all $s$ distinct visible rates in $Q(z)=\prod_j(z+\lambda_j)$, and let $R_j$ be their full residue matrices.

Choose a nonzero row of $C_{AB}$, clear denominators and divide by the greatest common divisor of all its polynomial entries. Denote the largest resulting degree by $d_B$. Use a nonzero column to compute $d_A$ likewise. Normal rank one makes each primitive polynomial vector unique up to nonzero scalar. Let $e_A$ count the rates at which $\operatorname{im}R_j$ contains a nonzero vector supported on $A$, and define $e_B$ correspondingly. In any realization the entire clamped $A$ side has at most
\[
                     s-d_B+e_A                                      \tag{AJ.1}
\]
distinct visible rates, and the clamped $B$ side has at most $s-d_A+e_B$.

In fact the polynomial vector $P_B=Q U_B$ at the separating site has degree at most $s$ and is rationally proportional to the primitive cross row, by $C_{AB}=H U_A^{\mathsf T}U_B$ (row convention). Its scalar multiplier must be polynomial: a denominator in lowest terms would divide every primitive coordinate. Thus at most $s-d_B$ distinct numbers are common roots of $P_B$. Every **new** visible rate on side $A$ already gives such a root by AJ. There is a restriction at the original rates as well. If $P_B(-\lambda_j)\ne0$, some outside drive makes $U$ have a simple pole there. In the clamped piece displacement formula of AJ the double-pole coefficient would then be nonzero unless $P'_{\lambda_j}b'_v=0$. The original site displacements have only simple poles. Consequently every eigenvector in that clamped eigenspace exerts zero force on the clamped site $v$. If the rate is visible in the piece, choose one of these eigenvectors with nonzero terminal load. Extend its displacement by zero on $v$ and the rest of the graph, using harmonic extension to the piece's massless sites. Its force at $v$ vanishes, so it is an original Dirichlet eigenmode whose nonzero terminal load is supported on $A$. Such loads belong to $\operatorname{im}R_j$, by the spectral Gram formula. This accounts for at most the $e_A$ exceptional rates. The argument covers pieces joined to $A$ but disjoint from $v$ after terminal deletion, as well as a shared massless or massive separator.

Whenever each side's bound is at most one, or is at most two and that side has at most two original terminals, this is an exact disk decision for the whole input. The exposed networks on $|A|+1,|B|+1$ terminals then have respectively the bounds from C, D or AD (use static circular synthesis if no rate remains). For a disconnected side use the sum of the bounds for its connected parts, each touching at least one port. A slit to the exterior through the other side gives the order with $v$ in the complementary gap. Conversely the two replacements glue at $v$ in separate sectors with the original order. Their summed size is a computable bound for Section 7. In particular this decides four-terminal **three-pole** cuts with two nonconstant profiles and $e_A=e_B=0$, and four-terminal **four-pole** cuts with $d_A=d_B=2$ and $e_A=e_B=0$. It also allows arbitrarily large blocks at two poles when both profiles are nonconstant and there are no exceptional rates.

**Four distinct poles with two clamped rates on each side.** Put a private unit mass at each of four terminals $i=1,2,3,4$, joined to that terminal by a spring of stiffness $i$ and to a common massless site $v$ by a unit spring. Also join each terminal directly to $v$ by a unit spring. Add unit rim springs $12,34$ and take zero terminal masses. The disk drawing uses four radial branches and the rim. After clamping $v$, the original-terminal couplings to it are
\[
            p_i=1+\frac{i}{z+1+i},\qquad H=8-\sum_{i=1}^4\frac1{z+1+i}.
\]
After elimination the four visible rates are the negatives of the zeros of $H$. These are simple, one in each rate interval $(0,2),(2,3),(3,4),(4,5)$ by monotonicity, signs at the poles and $H(0)>0$. The private poles cancel: equivalently the full normalized stiffness is $\operatorname{diag}(2,3,4,5)-\mathbf1\mathbf1^{\mathsf T}/8$ with these four eigenvalues by the determinant lemma. Each zero gives a rank-one full-support residue because none of the four $p_i$ vanishes there. Thus $e_A=e_B=0$ on the $12\mid34$ cut. The ratios $p_1/p_2=(z+3)^2/[(z+2)(z+5)]$ and $p_3/p_4=(z+7)(z+5)/[(z+4)(z+9)]$ both give degree two. Formula (AJ.1) is attained on each side. The two independent within-pair rim paths preclude the all-pairing equalities of AF.

## Appendix AK. Removing the fastest mode in a compensated two-terminal drive

For a two-terminal input with rates $\lambda_1=\alpha<\cdots<\lambda_s=\gamma$, $s\ge3$, write $c_j=(R_j)_{12}$. Suppose a positive terminal vector $x=(x_1,x_2)^{\mathsf T}$ lies in the kernel of every strictly intermediate residue $R_j$ ($1<j<s$). There is **no rank constraint on either outer residue**. Subject to the elementary spectral, static and connectedness checks, exact disk synthesis is equivalent to
\[
       c_1\ge0,\qquad C=\sum_j c_j\ge0,\qquad
       J=\sum_j(\gamma-\lambda_j)c_j\ge0.                    \tag{AK.1}
\]
The common-kernel hypothesis is a finite linear feasibility test. For three poles the same equivalence holds whenever the middle residue has rank one, irrespective of both outer ranks or of the sign of the middle cross coefficient. This strengthens AH. A realization with $J<0$ at three poles requires a **rank-two middle residue in a single connected massive component**.

**The spring sign identity.** Use $B=[f,g]\ge0$ and the normalized stiffness $K$ on all positive masses, after massless elimination. Put $T=\gamma I-K$, which has nonnegative off-diagonals even with hidden rates above $\gamma$. Set $h=x_1f+x_2g$. On $h_i>0$ let $p_i=x_1f_i/h_i$, and take $p_i=0$ elsewhere. Expansion of the two sides gives
\[
 x_1x_2 f^{\mathsf T}Tg=
 \sum_i h_i(Th)_i p_i(1-p_i)
 +\sum_{i<j}T_{ij}h_i h_j(p_i-p_j)^2.                         \tag{AK.2}
\]
Indeed the coefficient of $T_{ij}h_i h_j$ for an unordered off-diagonal pair on the right is $p_i+p_j-2p_i p_j$, just as on the left. This identity holds for overlapping terminal coupling columns.

The left hand side divided by $x_1x_2$ is exactly $J$. With $P_j$ the spectral projection of $K$ at $\lambda_j$, the hypothesis gives $P_j h=0$ at intermediate rates, since $\|P_j Bx\|^2=x^{\mathsf T}R_jx$. Invisible projections of $B$ vanish as well. Thus $Th=(\gamma-\alpha)P_1h\ge0$ entrywise: each massive component carrying $\alpha$ has the positive unit slow mode at that rate, and every other component has zero projection there. Both terms on the right of (AK.2) are nonnegative. Also $C=f^{\mathsf T}g\ge0$ and the slow projection gives $c_1\ge0$. This proves necessity without a bound on the actual Dirichlet spectrum.

**Construction.** Every nonzero intermediate residue killing $x>0$ is a positive multiple of a mixed-sign rank-one matrix; its cross coefficient is $-b_j<0$. If $c_s\le0$, all partial sums are nonnegative by $C\ge0$ and the prefix construction of S applies. If $c_s>0$, put $r_j=(\gamma-\lambda_j)/(\gamma-\alpha)$, so $0<r_j<1$. A middle amount $b_j$ can be supplied either by the pair of cross coefficients $(b_j,-b_j)$ at $\alpha,\lambda_j$ or by the triple $(r_j b_j,-b_j,(1-r_j)b_j)$ at $\alpha,\lambda_j,\gamma$. The triple has both zero sum and zero rate-weighted sum, hence a strictly positive constant numerator after multiplying by its three pole factors. The pair also has strictly positive constant numerator. Both have the path synthesis of O with compatible positive semidefinite diagonal allocations.

Starting with pairs alone, the needed saving in the slow coefficient is $L=\max(0,\sum b_j-c_1)$. By $J\ge0$, $L\le\sum_j(1-r_j)b_j$. By $C\ge0$, $L\le c_s$. Use a fraction $L/\sum_j(1-r_j)b_j$ of each middle amount in triples, using zero if there are no such amounts. This saves exactly $L$ at the slow end and spends $L$ at the fast end. Residual outer cross coefficients are nonnegative single-pole terms. Split each matrix residue among the terms in proportion to the absolute cross amounts used there; all contributions have matching signs. An entire diagonal-only residue can be supplied by private leaves. Put the path modules in parallel strips, add the direct spring and terminal masses, and recover constant diagonals from the static row sums as in U. There are at most one pair and one triple per intermediate rate, and at most two endpoint terms. For example $10s+4$ positive interior masses suffice, using O's two masses per assigned rate bound and the elementary singleton or two-terminal factorizations at an individual rate.

For the three-pole corollary, a negative middle cross coefficient with rank one gives the required positive kernel vector. When the middle cross coefficient is nonnegative, $c_1\ge0$ and $C\ge0$ already give the prefix test; $J\ge0$ is then automatic. For the assertion about a single component, if a component has negative middle cross coefficient it must start at $\alpha$. A rank-one local middle residue in that component admits the preceding drive, even if another component uses a different drive ratio. Components with nonnegative middle cross coefficient give nonnegative local $J$ directly. This proves the asserted local rank necessity. The five-mass networks in AH.1 attain that rank.

For a four-pole boundary example take rates $1,2,4,7$, $b=(2,-1)^{\mathsf T}$, and residues $(19/6)\mathbf1\mathbf1^{\mathsf T}+e_1e_1^{\mathsf T}$, $bb^{\mathsf T}$, $(3/2)bb^{\mathsf T}$, $3\mathbf1\mathbf1^{\mathsf T}+e_2e_2^{\mathsf T}$ respectively. Take $A=\operatorname{diag}(F(0)\mathbf1)$ and $D=0$. The cross coefficients are $(19/6,-2,-3,3)$, with negative third prefix, $C=7/6$, and $J=0$. The construction uses both triples with their full middle amounts. The remaining fast cross coefficient is $7/6$. Both endpoint residues have rank two.

### AK.1. A quantitative rejection with full-rank intermediate residues

For any two-terminal input with the above pole ordering, define
\[
            M=\sum_{1<j<s}(\gamma-\lambda_j)^2 R_j.
\]
Irrespective of the residue ranks, disk realizability (even scalar realizability allowing crossings) requires
\[
          2\max(0,-J)^2\ \le\
              C\big(\sqrt{M_{11}M_{22}}+M_{12}\big).             \tag{AK.3}
\]
To prove this use (AK.2) with arbitrary $x>0$. The vector $Th$ consists of the nonnegative slow contribution and an intermediate contribution of squared norm $x^{\mathsf T}Mx$. The vector with entries $d_i=h_i p_i(1-p_i)$ is nonnegative and satisfies $d_i^2\le x_1x_2 f_i g_i/4$, since $p_i(1-p_i)\le1/4$. Cauchy–Schwarz gives $x_1x_2 J\ge-\sqrt{x_1x_2 C\,x^{\mathsf T}Mx}/2$. For negative $J$, square and minimize $x^{\mathsf T}Mx/(x_1x_2)$ over positive ratios. Its infimum is $2(\sqrt{M_{11}M_{22}}+M_{12})$, including zero diagonal entries by limits. The result also holds when $C=0$, directly from the same argument.

For example, at rates $1,2,3$ take $R_1=\mathbf1\mathbf1^{\mathsf T}+I$, $R_2=(5/4)(2,-1)^{\mathsf T}(2,-1)+I/10$, and $R_3=2\mathbf1\mathbf1^{\mathsf T}+I$. All three residues are positive definite. With the usual zero terminal masses and constant diagonal fixed by the static row sums, $C=1/2$ and $J=-1/2$. The right side of (AK.3) is $(\sqrt{(51/10)(27/20)}-5/2)/2<1/2$, the left side. Thus no hidden graph suffices. The cross time kernel is strictly positive by the quadratic-discriminant check in AH; the obstruction uses the actual diagonal budgets.

**Every joint time-Gram test can pass.** There is even a rejected example satisfying the joint complete positivity test (11) at *all* terminal selections and times with one fixed finite feature space. Take rates $1,2,3$ and start with residues $\mathbf1\mathbf1^{\mathsf T}, (9/4)(1,-1)^{\mathsf T}(1,-1), 3\mathbf1\mathbf1^{\mathsf T}$. On three sites with probabilities $1/8,1/8,3/4$ set $\phi=(3,-3,0)$ and $V=(3,3,-1)$. The constant, $\phi$, and $V$ are pairwise orthogonal with squared norms $1,9/4,3$. For drive $\pm$ at time $t\ge0$ use the vector of pointwise values
\[
              u_\pm(t)=e^{-t}(1\pm\phi e^{-t}+V e^{-2t})
\]
multiplied coordinatewise by the square roots of the probabilities. Each entry is nonnegative: on the first two sites $1-3x+3x^2>0$ for real $x$, and on the third $1-x^2\ge0$ for $0\le x=e^{-t}\le1$. Orthogonality gives $u_i(t)^{\mathsf T}u_j(s)=\sum_\lambda (R_\lambda)_{ij} e^{-\lambda(t+s)}$. Thus the positive-site factor works simultaneously for every requested joint Gram matrix.

Now add $I/100$ to **each** residue and take $D=0$, $A=\operatorname{diag}(F(0)\mathbf1)$. Each diagonal addition has its own nonnegative private feature $e^{-\lambda t}/10$ for each terminal, so the same simultaneous factorization persists with nine sites in feature space. All three residues are positive definite, and the static rank is one by $F_{12}(0)=7/8>0$. Yet $C=7/4$, $J=-1/4$, and $M=R_2$ has $\sqrt{M_{11}M_{22}}+M_{12}=1/100$. Condition (AK.3) would give $1/8\le7/400$. Hence even a simultaneous bounded nonnegative factorization of the entire heat kernel does not enforce the local spring equations in E.3.

The same rejection calculation applies to any two nonnegative terminal-drive columns $u,v$ in a larger network. Use the two coupling columns $Bu,Bv$ in (AK.2), equivalently replacing every residue by its compression to the two columns $[u,v]$. Thus (AK.3) for all $u,v\ge0$ is a finite real quantifier-elimination test on the original input. The projected polynomial part is immaterial to this necessary test. Also, in Z.2 a prospective two-terminal support $U$ can now admit arbitrarily many available faster rates: let $\gamma$ be the greatest available rate on $U$ and require a common strictly positive vector on $U$ orthogonal to all the spaces $E_\lambda(U)$ for $\mu<\lambda<\gamma$. Every actual intermediate residue kills that vector. If the greatest available rate is absent from a component, its actual middle rates still satisfy the condition. AK gives at most $10s+4$ positive masses per such component; the bounded assembly of Z.2 therefore still applies.

**Two-terminal blocks that cannot coexist.** Partition four ordered terminals as $12\mid34$, set $v=(1,1,-1,-1)^{\mathsf T}$, write $J_k=\mathbf1_k\mathbf1_k^{\mathsf T}$, $L_2=\left(\begin{smallmatrix}1&-1\\-1&1\end{smallmatrix}\right)$, and prescribe
\[
 R_1=8J_4+150\operatorname{diag}(J_2,J_2),\quad
 R_4=(41/2)vv^{\mathsf T}+175\operatorname{diag}(L_2,L_2),\quad
 R_6=(27/2)J_4 .
\]
Use zero terminal masses and $A=\operatorname{diag}(F(0)\mathbf1)$. Every principal pair of proper coefficients admits a two-terminal disk with zero constant pair stiffness (using that pair's own static row sums). Between groups the coefficients are exactly AH.1 with an extra private slow residue $150$ at each terminal. Within a group the cross coefficients are $158,-309/2,27/2$, with nonnegative prefixes, so S applies. In four ports the two positive response values $C_{\rm in}, C_{\rm out}$ on within- and between-group pairs satisfy $C_{\rm in}-C_{\rm out}=150/(z+1)-134/(z+4)$, which has a positive inverse Laplace density. The nontrivial order-two signed circular minor is $(C_{\rm in}-C_{\rm out})(C_{\rm in}+C_{\rm out})$, and the other is zero. Thus all disjoint circular minors are completely monotone. The elementary static tests pass since the static pair weights are strictly positive. But apply the necessary test to the average drive on $1,2$ and the average drive on $3,4$. The middle residue on these drives is $(41/2)L_2$, so the compensated drive kills it. Their cross coefficients are $8,-41/2,27/2$, giving $J=5\cdot8-2(41/2)=-1$. No scalar network realizes the four-port data.

### AK.2. Four simple visible rates can force a faster invisible rate

The common intermediate drive in AK cannot be replaced by the separate existence of a compensating drive at each intermediate pole. There is a rational two-terminal disk with **four rank-one residues**, cross signs $+,-,-,+$, and $J<0$. Every realization needs at least five positive interior masses. This is the first possible pole count for a two-terminal input with rank-one residues that forces an eigenvalue above its fastest visible rate, by C, D and AK at smaller counts.

On the same five-site tree and with the same two outer terminals as in AH.1, specify the normalized positive-mass matrices directly. In order $x,q,p,y,t$ take diagonals $(7,7,137171/34293,41/10,39/10)$, and the four off-diagonals $-3,-2\sqrt3,-1/\sqrt2,-1/\sqrt2$ on $xq,qp,py,pt$. The coupling columns are $e_x+(207\sqrt6/35)e_y$ and $e_x+(213\sqrt6/35)e_t$. The characteristic polynomial is $(X-11)Q(X)$ with
\[
 Q(X)=\frac{3429300X^4-51439400X^3+267450007X^2-548443250X+328970052}{3429300}.
\]
The eigenvector at $11$ has first three coordinates $(1,-4/3,7/(6\sqrt3))$, fourth coordinate equal to minus the third divided by $(69/10)\sqrt2$, and fifth coordinate equal to minus the third divided by $(71/10)\sqrt2$. Both coupling columns are orthogonal to it. For the signed resolvent $B_{:1}^{\mathsf T}(XI-K)^{-1}B_{:2}$, direct cofactor expansion gives the numerator over $Q$ as
\[
       P(X)=\frac{24005100X^3-192040100X^2+3335936957X-11808902331}{24005100}.
\]
The four roots of $Q$ lie respectively in $(0,2),(39/10,4),(401/100,41/10),(5,7)$, by opposite endpoint signs on each interval. They are distinct and exhaust its degree. The derivative of $P$ is strictly positive by its negative discriminant and positive leading coefficient, and $P(4)<0<P(401/100)$. Thus $P(\lambda)/Q'(\lambda)$ has the asserted four nonzero signs, and the entire spectrum is positive. Every residue has rank one by simplicity. The resulting full resolvent has rational coefficients: a diagonal similarity using the site scale factors $(1,1,\sqrt3,\sqrt6,\sqrt6)$ makes $K$ rational (conjugate by the scale matrix and its inverse), and makes both scaled input and dual output couplings rational. Use $h=K^{-1}B\mathbf1$ to get springs and masses as in AH.1, with the same disk embedding and a rational constant diagonal.

Here $B_{:1}^{\mathsf T}B_{:2}=1$ and $B_{:1}^{\mathsf T}KB_{:2}=7$. Since the largest root $\gamma$ of $Q$ is less than seven, $J=\gamma-7<0$. The diagonal lower bound of AH.1 forces an actual eigenvalue at least seven in every scalar realization, whereas all four visible rates are below seven. Four positive masses would already be occupied by the four visible eigenspaces. The five-site disk therefore has minimum positive-mass count. In particular the distinct single-pole null directions at the two negative middle cross coefficients cannot coincide, despite their identical cross signs.

## Appendix AL. Arbitrary-rank residues with a common cross-frequency profile

Let $S=R_1\ne0$ be the residue at the lowest visible rate, with $n$ terminals and $s$ arbitrary. Suppose each faster residue has the form
\[
                  R_j=r_jS+D_j,\qquad r_j\ge0,\qquad
                       D_j\text{ diagonal and nonnegative}.
\]
Take $r_1=1$. Suppose also that no pair with nonzero constant stiffness $-A_{ij}$ alternates with a pair $kl$ having $S_{kl}>0$ (four distinct terminals). In particular any constant stiffnesses on the rim are allowed. These are hypotheses on the input; there is no bound on the rank of $S$ or on the number of poles. Under these hypotheses the elementary spectral and static checks together with the following two tests decide the full Q18 input.

1. The constant pair stiffnesses, with the diagonals that give zero row sums, admit a circular planar static network, allowing isolated terminals.
2. There is a decomposition $S=\sum_{h=1}^k a_h a_h^{\mathsf T}$ into nonzero nonnegative columns whose terminal stars have a simultaneous disk drawing with distinct centers. At most $k=n(n+1)/2$ are needed (or any smaller positive number).

The first test is static circular planar synthesis. The second is finite: enumerate the number of stars and their supports up to the bound, test the resulting graph for a disk embedding with the stated boundary order, and solve the support, positivity and Gram conditions over the reals. For necessity, each massive terminal-deleted component contributing at the global lowest rate contributes exactly the outer product of its lowest mode's nonnegative coupling vector. This vector is strictly positive precisely on that component's attachment terminals. Retain for each terminal one edge into its component, and contract a spanning tree of the connected interior to draw each such star. Selecting original terms by conic Carathéodory and positively rescaling them preserves their simultaneous drawing. The first test follows from the large-frequency limits of the disjoint circular minors as in S.

For sufficiency, each selected star with vector $a_h$ can carry the complete rank-one response with proper part $a_h a_h^{\mathsf T}\sum_j r_j/(z+\lambda_j)$ and zero constant pair stiffnesses. Start with a one-mass star yielding the one-pole carrier of J with the correct value at zero, and attach the private mass leaves of J.2 at its center. This requires at most $s$ positive masses per star and retains its terminal spokes. Give each positive entry of $D_j$ its own one-terminal mass leaf. It remains to realize the specified constant pair stiffnesses with these modules in place.

For this last step draw the terminals on a strict convex polygon ($n=2$ uses parallel strips). For every star on at least three terminals draw the sides of the convex hull of its support as dividers; use the connecting chord for a two-terminal support. Distinct dividers do not cross: crossing pairs from different stars would give disjoint paths with alternating endpoints, and the sides of one hull do not cross each other. Two distinct stars cannot share three attachment terminals. Their three paths between centers through those terminals form a theta graph, whose outer face meets only two of the three path interiors. Thus each hull of size at least three has its own interior face: another divider running across it between nonconsecutive hull vertices would alternate with a pair of the first star, and overlapping identical triangles are excluded. Draw that star inside its hull and place the two-terminal modules in narrow edge strips, including parallel modules on the same pair. Singletons and private leaves use pendant sectors.

Choose a circular planar static realization from test 1. Each static terminal-deleted component has pairwise positive stiffness among its distinct attachments, by the strict Dirichlet inverse, and direct springs need just their two ends. Its attachment clique lies in a common closed face of the dissection, since no pair crosses a divider by the input hypothesis. One way to see the common face is to take the convex hull of the clique: a divider separating vertices on its two open sides would cross a clique pair, and a divider entering the interior of the hull must separate such vertices. If the clique lies in an occupied hull face, every attachment pair must be consecutive on that hull: any other pair alternates with two hull vertices. Thus the clique has at most two members unless the face is a triangle, when its entire static response can be replaced by direct stiffnesses on the three sides. Place all these edge contributions in collars. In every other face the static pieces assigned there have a simultaneous drawing by restricting the original static drawing to those pieces and mapping its disk into that face with the same circular attachment order. Shrink face drawings off the collars away from their common terminal ends as in S. This proves compatibility of the star and static tests, including coincident attachment triples.

The constructed proper coefficients sum to exactly the input residues. Direct terminal masses supply $D$ in the polynomial part. The constant off-diagonals are as prescribed, and the static row sums fix the remaining diagonals. The static rank test guarantees connectedness after isolated internal pieces are omitted. Static bounded synthesis, the finite star tests and J.2 give algebraic output. For example a positive-mass bound is $s[n(n+1)/2+n]$ before adding the massless vertices of the static diagram.

**Dense lowest residues.** When $n\ge4$ and all off-diagonals of $S$ are positive, the second test has a smaller formulation. One full star must supply all polygon diagonals: two alternating required pairs must use the same star, and the crossing graph of the polygon diagonals is connected by the argument of T. The full star excludes every other star except on a singleton or a consecutive pair. Thus find $a>0$ such that $S-aa^{\mathsf T}$ vanishes on nonconsecutive pairs, is nonnegative on rim pairs, and its comparison matrix (same diagonal, negative absolute off-diagonals) is positive semidefinite. The last condition is exactly the allocation into positive semidefinite pair blocks and nonnegative diagonal remainders, by the elementary construction in S. Nonnegative two-port blocks factor as nonnegative outer products. This criterion for a **lowest** residue is necessary for any higher pole data, independently of the common-profile assumption.

For instance, on five cyclic terminals put $S=\mathbf1\mathbf1^{\mathsf T}+(13/8)I+H$, with $H$ the five-cycle adjacency. This rational matrix is completely positive even before adding any private diagonals: take a full column $\mathbf1/\sqrt2$ and the five cyclic shifts of $(1,3/2,1,0,0)^{\mathsf T}/\sqrt2$. Their Gram sum is $S$. The chord values are all one, so the five equations $a_i a_{i+2}=1$ on an odd cycle force $a=\mathbf1$. The resulting comparison matrix $(13/8)I-H$ is negative on $\mathbf1$. No disk has this lowest residue. Arbitrarily many higher residues $r_j S$ with positive rational $r_j$ and distinct positive rational rates can be added: the individual nonnegative factors give a scalar realization with crossings permitted, using zero constant pair stiffnesses. In the other direction, changing $13/8$ to $2$ gives the full star together with one unit pair column $e_i+e_{i+1}$ per rim edge. The same arbitrary profiles then admit the explicit simultaneous disk synthesis above.

## Appendix AM. Finite observable site directions and disk synthesis

Use the minimal symmetric realization $(\Lambda,C)$, $h=\Lambda^{-1}C\mathbf1$, and compact polytope $P$ of E.1–E.2. For $r>0$ define the following set entirely from the input:
\[
 Y=\{y\in P:\ \exists\eta>0,\quad
         I_r-\eta yy^{\mathsf T}\in
                  \operatorname{cone}\{ww^{\mathsf T}:w\in P\}\}.
\]
It is semialgebraic: conic Carathéodory needs at most $r(r+1)/2$ columns in the remaining sum. Real quantifier elimination and cell decomposition determine whether $Y$ is finite, and list its real algebraic points if so. Reject a nonaffine input if $Y$ is empty. Each normalized positive site of an arbitrary witness belongs to $Y$ by E.11. Its **physical** terminal displacement row, its static harmonic row, and the support of its reduced terminal springs are respectively
\[
      y^{\mathsf T}(zI+\Lambda)^{-1}C,\qquad
      H_y=y^{\mathsf T}\Lambda^{-1}C,\qquad
      U_y=\{t:y^{\mathsf T}C_t>0\}.
\]
Indeed in (E.3) the isometry row is $\sqrt{m_i}\,y^{\mathsf T}$: the positive vector $U h$ is $K^{-1}B\mathbf1$ and equals the vector of square roots of the physical masses by the ungrounded spring row sums. Eliminating massless sites does not change the actual displacements on the positive sites.

Here is an input class with a terminating full disk decision. Suppose $n\ge3$, $Y$ is finite of cardinality $k$, and:

* No affine subspace of dimension at most one contains the $H_y$ of four distinct members of $Y$ (counting repeated rows by their distinct members).
* Each $U_y$ is nonempty. For each $y$, either two terminals $i,j\in U_y$ satisfy $A_{ij}=0$, or $|U_y|+|\{w\in Y:U_y\subseteq U_w\}|\le3$.

The hypotheses require no bound on pole count. Under them a disk realization, if one exists, has at most $n+k+\binom{n+k}{2}^2$ vertices. Thus Section 7 gives algebraic synthesis or rejection. The first hypothesis also allows three different types on the same harmonic line.

**Retaining at most one mass per direction.** Apply the harmonic core and records of C.3 to the whole spring graph, with the original terminals on the auxiliary rim. The static reductions preserve harmonic rows and the core vertices and open edge segments have disjoint images in the convex harmonic drawing. All masses of one type have the same position, so they belong to a single vertex record (including its retained vertex) or to the interior of a single edge record. Inside an edge record the actual static harmonic *rows* lie on the affine line of its endpoints by the two-sided Dirichlet property (C.11). Inside a vertex record their harmonic rows are identical. Hence any one record has at most three interior mass types. This uses rows, so an accidental collinearity of drawing positions does not enlarge the count.

Within a record first eliminate its massless interior sites while retaining all masses and its one or two endpoints. Then substitute one common variable per equal-type group in its static energy, summing their masses. A retained massive vertex represents its own group. Tying these displacements leaves the terminal response unchanged at every positive frequency: for every boundary drive the old unconstrained minimizer already has the prescribed equalities. The resulting static form in a record is a Laplacian on at most five marks with at most two designated attachment vertices. The five-mark synthesis of P realizes that complete marked form in a disk with the specified endpoints accessible. With only one endpoint choose any second mark to be accessible as well; with fewer marks the tetrahedron or a subgraph suffices. Disconnected marked parts can also be treated separately. Place the replacement inside a thin disk about its former core edge or vertex, using the vertex record's attachment sector. Retained endpoints' masses are counted just once. The artificial rim springs used for localization have fixed terminal endpoints and can be kept separately throughout each record substitution. Omit their contributions when reinstalling the actual springs. This gives an embedded graph with at most $k$ massive representatives, regardless of how many sites of each type the original graph used.

**Bounding the massless wiring.** The reduced static pair stiffnesses on the representatives and terminals are exactly the old pair stiffnesses summed over each tied group. This follows by minimizing the original static energy over all unmarked massless sites with the type variables held fixed; the local replacement preserves this same constrained energy. In particular the constant terminal pair stiffnesses are still $-A_{ij}$, and a representative still couples to each terminal in its $U_y$. A connected region of unmarked massless sites touches a clique of its marked neighbors in this reduced static graph, by inverse positivity. Let $T_H$ be the terminal contacts of a region. For every contacting mass $y$ the clique condition gives $T_H\subseteq U_y$. If $U_y$ contains a terminal outside $T_H$, its reduced spring to that terminal uses a direct edge or a different region, giving an arc from the mass to the exterior disjoint from the first region and its other marks. Otherwise $T_H=U_y$. Its terminals form a clique in the constant pair stiffnesses, and every other contacting mass $w$ has $U_y\subseteq U_w$. The second hypothesis then bounds the total number of contacts by three. Such a piece can be realized as a triangle, edge or isolated mark in a thin neighborhood of a contact-spanning tree in any order (Appendix X). In every other region all contacts lie on its exterior face, since each terminal itself lies on the exterior. Thus the static circular synthesis and disjoint-neighborhood argument of N.2 bounds each region term by $\binom{n+k}{2}$ springs. Conic Carathéodory retains at most $\binom{n+k}{2}$ such original terms, including any direct springs, on the marked pairs. After restoring masses this proves the stated vertex bound; connectivity follows from the static rank requirement. This argument supplies the needed bound on **both** positive and massless sites.

**A check using only the leading Gram matrix and spectral ranks.** Suppose $\operatorname{rank}S_0=r$ equals the observable dimension, all terminal columns are active, and $S_0$ is entrywise nonnegative with triangle-free off-diagonal support. Suppose each connected block of its comparison matrix (same diagonal and negated off-diagonals) is positive semidefinite and singular. The constant coefficient may be arbitrary subject to the elementary tests. Then the preceding decision applies. Pick on each block a positive nullvector $p$ by irreducible Perron theory. In any conic representation of $I_r$ by rows from $P$, the columns of the nonnegative terminal coupling rows $b=y^{\mathsf T}C$ have Gram matrix $S_0$ with the corresponding positive weights. Each row has support on at most a pair because it cannot meet a zero Gram entry. On a supported pair the square $(p_i b_i-p_j b_j)^2$ is nonnegative; on a singleton use $(p_i b_i)^2$. The sum over the rows with their weights is $p^{\mathsf T}\operatorname{comp}(S_0)p=0$. No row can vanish since $C$ has full row rank and $h^{\mathsf T}y=1$. Thus each candidate is on one of the finitely many rays $b\propto e_i^{\mathsf T}/p_i+e_j^{\mathsf T}/p_j$. The map $y\mapsto y^{\mathsf T}C$ is injective and the normalization fixes the representative on each ray. Any three distinct edge rays are linearly independent: a forest of at most three edges has a leaf for successive coefficient elimination, and the graph has no triangle. The map to $H_y$ is also injective and linear of full domain rank. Therefore no three images of distinct candidates are collinear. Each support has two terminals and belongs to only one possible type, so the alternative contact bound is $2+1=3$ regardless of the constant pair stiffnesses.

For each odd $n\ge5$ take unit masses with coupling matrix $B$ having rows $e_i^{\mathsf T}+e_{i+1}^{\mathsf T}$ in cyclic order. Connect the masses as a path in that order by unit springs, with unit spokes to their two terminals. The path runs just inside the alternating rim of mass sites and boundary terminals. Here $A=2I$, $K=2I+L_{P_n}$, and $S_0=2I+H_{C_n}$ for the cycle adjacency $H_{C_n}$. The comparison matrix is the cycle Laplacian, and $B$ is invertible since an alternating vector round an odd cycle must vanish. The irreducible tridiagonal $K$ has $n$ distinct visible rates: a fixed eigenvalue and first coordinate determine its eigenvector by the row recurrence. Thus $r=n$ and the tests apply at unbounded spectral dimension, without an invertible selection of pairwise orthogonal terminal coupling columns. For a rejected ordering interchange two consecutive labels in the boundary specification while retaining all matrices. Some two distinct required cycle pairs then alternate. In any prospective graph their one-positive-site paths have distinct positive sites because the coupling rows just proved have support on single cycle edges. Nor can their massless portions meet: any such shared massless region would touch two distinct terminals and give a nonzero constant pair stiffness, whereas $A$ is diagonal. The alternating disjoint paths are impossible.

## Appendix AN. Compact equilibrium tests independent of hidden order

The site balance equations of E give a sequence of finite real algebraic rejection tests. They allow arbitrarily large conductances between sites whose observable rows are almost equal. They retain a constraint lost by the simultaneous nonnegative heat-kernel factorization in AK.1. This section also identifies precisely when an atomic solution of the limiting equations gives a finite unrestricted scalar realization.

Use the compact convex polytope $P$ from E, intersected with the necessary half-spaces $y^{\mathsf T}P_1 C_t\ge0$ for every terminal, where $P_1$ is the projection onto the slowest eigenspace of $\Lambda$. These inequalities hold at physical sites by the nonnegative componentwise slow projection on the original masses. Write $b(y)=\Lambda y-\rho(y)y$, $\rho(y)=y^{\mathsf T}C\mathbf1$. Both $b(y)$ and site differences are perpendicular to $h$, because $\Lambda h=C\mathbf1$ and $h^{\mathsf T}y=1$. At each integer degree $d\ge1$ ask for nonnegative finite measures $\mu$ on $P$ and $\xi$ on $P\times\{u:\|u\|=1,\ h^{\mathsf T}u=0\}$ satisfying
\[
 \int yy^{\mathsf T}\,d\mu=I_r,\qquad
 \int v(y)\cdot b(y)\,d\mu
   =\int u^{\mathsf T}Dv(y)u\,d\xi(y,u)
       \quad(\text{all polynomial vector fields }v\text{ of degree }\le d).
                                                               \tag{AN.1}
\]
Here $Dv$ is the Jacobian. An empty direction sphere simply forces $\xi=0$. It suffices to test the coordinate monomials. The tests are finite and terminating: conic Carathéodory gives atomic representatives for each measure's finite moment list, using no more atoms than the number of scalar constraints plus two. All atomic coordinates, weights and identities are semialgebraic. Site mass is automatically $\|h\|^2$ by the first identity. Testing $v(y)=y$ gives
\[
           \xi(1)=\operatorname{tr}\Lambda-\int\rho(y)\|y\|^2\,d\mu
                    \le \operatorname{tr}\Lambda .
\]
These uniform bounds can be imposed explicitly at every degree.

**Necessity and the limiting question.** Use the sites and weights of E.11 for $\mu$. For each positive reduced inter-site stiffness $c_{ij}$ with $d_{ij}=y_i-y_j\ne0$, spread mass $c_{ij}\|d_{ij}\|^2$ uniformly along the straight segment between its endpoints, with fixed direction $u=d_{ij}/\|d_{ij}\|$. This defines $\xi$ on the indicated compact set. Convexity keeps every segment in $P$. Its right side in (AN.1) is the sum of $c_{ij}d_{ij}\cdot(v(y_i)-v(y_j))$ by the fundamental theorem of calculus; E.12 gives the left side. Equal-row springs contribute zero. Thus failure at any degree certifies impossibility even with crossings allowed.

All degrees pass if and only if one pair of finite measures satisfies *every* polynomial identity. Indeed compact support and the uniform total mass bounds give a weakly convergent subsequence from solutions of increasing degrees, and each fixed identity has a continuous integrand. The limiting identities extend to continuously differentiable vector fields on a neighborhood of $P$: on an enclosing box one may approximate a smooth extension and its first derivatives uniformly by polynomials (for example by multivariate Bernstein approximation, differentiating the finite differences). A cutoff inside the neighborhood gives the extension where needed. Consequently, in the absence of such a limiting equilibrium, increasing the degree terminates with a rejection.

There is an equivalent finite certificate at each failed degree. It comprises a symmetric $H$ and a polynomial vector field $v$ of that degree or less, with
\[
 \operatorname{tr}H<0,\qquad y^{\mathsf T}Hy-v(y)\cdot b(y)\ge0\ (y\in P),
 \qquad u^{\mathsf T}Dv(y)u\ge0\ (y,u\text{ as above}).
\]
Integrating contradicts (AN.1). Conversely the finite cone generated by the site and direction evaluation vectors in (AN.1) is closed: convergence of its Gram coordinates bounds the site mass by pairing with $hh^{\mathsf T}$, and convergence of the coordinate for $v(y)=y$ then bounds the direction mass. Compactness gives a representing limit. Strict separation of the desired vector $(I_r,0)$ from this cone gives the displayed certificate with the sign convention shown. It can be extracted over the real algebraic numbers by quantifier elimination.

**Atomic site measure suffices for the scalar force equations.** Suppose (AN.1) holds at all degrees for a common pair with $\mu$ supported on finitely many distinct $y_i$ of positive weights $\mu_i$. Then some nonnegative symmetric $c_{ij}$ solve E.12 on these very sites. To see this, finite conic duality for the complete graph says it is enough to prove
\[
   \sum_i\mu_i b(y_i)\cdot v_i\ge0
   \quad\text{whenever}\quad
       (v_i-v_j)\cdot(y_i-y_j)\ge0\quad(i,j).
\]
Such a list of site velocities can be approximated on the sites by smooth monotone vector fields. Here are the extension details. First add $\epsilon y_i$ to $v_i$, obtaining $v_i'$ with strict inequalities on distinct sites. For sufficiently small $t>0$ the map $y_i\mapsto y_i-tv_i'$ is 1-Lipschitz by squaring distances. A finite 1-Lipschitz map $x_i\mapsto a_i$ between Euclidean spaces extends to one new point $x$: minimize $\max_i(\|a-a_i\|^2-\|x-x_i\|^2)$ over $a$. At its minimum, $a$ lies in the convex hull of the active $a_i$ (otherwise move towards that hull). Take active convex weights $w_i$ with barycenter $a$. The minimum equals $\tfrac12\sum_{ij}w_iw_j(\|a_i-a_j\|^2-\|x_i-x_j\|^2)-\|x-\sum_iw_ix_i\|^2\le0$. Induction over a countable dense set and continuity extend the map globally. Call the extension $T$. Then $(\mathrm{id}-T)/t$ is monotone by the Lipschitz inequality and takes the desired $v_i'$ values. Convolution with smooth nonnegative approximate identities preserves monotonicity and approximates those values. For the resulting smooth fields $u^{\mathsf T}Dv u\ge0$, so (AN.1) proves the work inequality. Take the smoothing scale and then $\epsilon$ to zero. Finite conic duality now gives the stiffnesses. E.3–E.4 reconstruct the normalized matrices and scalar network, with the prescribed constant pair springs included as in E.4. This proves equivalence for an atomic site measure and unrestricted wiring. It does not assert that a diffuse site measure can be replaced by finitely many sites, or that the resulting graph is planar.

**A finite failure despite positive features at every time.** Every limiting equilibrium obeys the quantitative test (AK.3), so the nine-feature full-rank example of AK.1 fails (AN.1) at some finite degree. To verify this implication take the affine terminal functions $f=y^{\mathsf T}C_1$, $g=y^{\mathsf T}C_2$ on $P$. Define $Lq=b\cdot\nabla q$ on affine functions and $Tq=(\gamma-\rho)q-Lq$. For affine $q$ and any smooth scalar $p$, (AN.1) tested with $p\nabla q$ gives
\[
       \int p Lq\,d\mu=\int (u\cdot\nabla p)(u\cdot\nabla q)\,d\xi .
\]
Use $a=x_1 f+\epsilon$, $c=x_2 g+\epsilon$, $k=a+c$ and $d_0=ac/k$ with $x_1,x_2,\epsilon>0$. Subtract the identities to obtain
\[
 \int a Tc\,d\mu-\int d_0 Tk\,d\mu
       =\int\frac{[u\cdot(c\nabla a-a\nabla c)]^2}{k^2}\,d\xi\ge0 .
\]
Indeed the multiplication terms agree since $ac=d_0 k$; the gradient identity is direct differentiation. Let $\epsilon\downarrow0$ on the left, setting the limiting $d_0$ to zero when both functions vanish. Compactness and $0\le d_0\le k/4$ justify passage to the limit. Now $T(y^{\mathsf T}C_i)=y^{\mathsf T}(\gamma I-\Lambda)C_i$, so the Gram identity gives $\int a Tc\to x_1x_2 J$. In $Tk$ the slow summand has nonnegative limit by the added slow half-spaces, and the squared norm of the intermediate part integrates to $x^{\mathsf T}Mx$. The limiting $d_0^2\le x_1x_2 fg/4$ integrates to at most $x_1x_2 C_{12}^0/4$, where $C_{12}^0=(C^{\mathsf T}C)_{12}$ is the leading cross sum denoted $C$ in AK.1. Cauchy–Schwarz and minimization over $x_1/x_2$ give exactly (AK.3). This establishes the finite-failure claim without assuming any upper bound on the order of a candidate graph or on its hidden eigenvalues.

### AN.1. When the Gram constraint forces atomicity

Use the set $Y$ of AM with the tightened $P$ of AN. For every measure satisfying the first constraint of (AN.1), its entire support lies in $Y$. To prove this, normalize by $m=\|h\|^2>0$. Let $K$ be the convex hull of $yy^{\mathsf T}$ on the compact support of the measure. It is compact by Carathéodory, and its barycenter $I_r/m$ lies in its relative interior. Otherwise a proper supporting affine functional would have a nonnegative value on the support, integral zero, and a strictly positive value somewhere on the support, a contradiction. For each support point $y$, the segment from $yy^{\mathsf T}$ to this relative-interior barycenter can be continued a positive distance beyond the barycenter inside $K$ (the assertion is immediate if both coincide). This represents $I_r$ with a positive coefficient on $yy^{\mathsf T}$ and the remainder in the cone defining $Y$.

In particular when $Y$ is finite, unrestricted scalar synthesis, all-degree feasibility of (AN.1), and existence of a solution of E.11–E.12 on a subset of $Y$ are equivalent under E.17 and the static rank check. The last test uses only finitely many linear feasibility problems over the real algebraic numbers: enumerate the subset, assign strictly positive unknown site weights, and assign one nonnegative stiffness per unordered pair. All site coordinates, and therefore all coefficients in the force and Gram constraints, are fixed. The atomic result above proves the implication from all degrees, including for solutions specified initially by diffuse direction measures. Failure of the linear test guarantees a finite polynomial separator. AM adds conditions on the harmonic rows and terminal access to decide the disk question in a subclass.

### AN.2. A limiting equilibrium admits unrestricted network approximation

Under E.17 and the static rank check, suppose (AN.1) passes at all degrees. For any compact interval $J=[a,b]\subset(0,\infty)$ and any $\delta>0$, there is a **single finite connected scalar network**, allowing crossings, whose response differs from $W$ in operator norm by less than $\delta$ throughout $J$. Its terminal masses may be held exactly equal to $D$. For rational input the spring constants and all masses may be taken real algebraic. Consequently if the target has positive distance from all unrestricted networks on even one such interval, a finite rejection test of AN fails. This assertion concerns approximation of the whole response on the indicated interval; it gives no bound for exact disk synthesis.

Here are details of the construction. Use a common pair of measures from AN. Work on the affine hyperplane $E=\{h^{\mathsf T}y=1\}$ with Euclidean coordinates $x\in\mathbb R^l$, $l=r-1$. Denote its isometric affine parametrization by $y(x)$, and identify tangent vectors with their images in $h^\perp$. When $l=0$ the site measure is already atomic. Put $f_t(x)=y(x)^{\mathsf T}C_t$, $f=(f_t)_t$, and form the positive semidefinite tensor measure $S=\int uu^{\mathsf T}\,d\xi(\cdot,u)$ in these coordinates. The weak identity says that $-\operatorname{div}S=b\mu$ as vector distributions on $E$, extending the measures by zero outside $P$. Signs here use $\int v\cdot(-\operatorname{div}S)=\int Dv:S$.

Convolve with a nonnegative smooth probability density supported on a ball of radius $e<1$. Denote the resulting site density by $m_e$, the nonnegative densities $(f_t\mu)*\kappa_e$ by $g_t$, and the smoothed tensor by $S_e$. With constants depending on the input on a fixed box containing the unit neighborhood of $P$,
\[
 \|{-\operatorname{div}S_e}-m_e b\|\le C e m_e,\qquad
       \|g-m_e f\|\le C e m_e .
                                                               \tag{AN.2}
\]
These are pointwise Lipschitz estimates under the convolution integral. Choose a larger fixed box $Q$ with a positive margin around those supports. For fixed $e$, one can approximate $S_e$ and its first derivatives arbitrarily well uniformly by a tensor
$S' =\sum_j A_j(x) d_jd_j^{\mathsf T}$ where $A_j$ are smooth, compactly supported nonnegative densities and $d_j=v_j/\|v_j\|$ for nonzero integer lattice vectors $v_j$. Indeed cover the unit sphere by finitely many sets of small diameter, choose a rational lattice direction in each to that accuracy, and convolve the positional marginal of the portion of $\xi$ in each disjoint cell. Derivative errors are bounded by the direction error times a constant times $\xi(1)\|\kappa_e\|_{C^1}$. For $l=1$ the two directions already suffice.

Fix a small constant $\tau>0$. On the grid $Q\cap t\mathbb Z^l$, give $x$ mass $M_x=t^l(m_e(x)+\tau)$, and springs to the terminals of stiffnesses $G_{xs}=t^l g_s(x)$. Use interior springs from $x$ to $x+t v_j$ of stiffness
\[
        t^{l-2} A_j(x+t v_j/2)/\|v_j\|^2.
\]
Sum coincident edges and use only positive stiffnesses. For fixed directions and sufficiently fine grid, no nonzero interior spring meets the box boundary. Write $L_g$ for the interior-spring Laplacian and $Y_x=y(x)^{\mathsf T}$. On affine coordinates the forward and backward edges give a centered difference of $A_j$ with a minus sign. Taylor expansion therefore gives, uniformly in grid nodes,
\[
       (L_gY)_x/t^l=-\operatorname{div}S'(x)+o(1),
\]
as rows in the tangent space. The uniform error tends to zero as $t\downarrow0$ with $S'$ fixed. By the direction approximation followed by grid refinement, make the error relative to $-\operatorname{div}S_e$ at most any prescribed $\eta>0$ in this formula.

Write $K=L_g+\operatorname{diag}(G\mathbf1)$, $M=\operatorname{diag}(M_x)$. Since $b=\Lambda y-\rho y$ and $\rho=f\mathbf1$, (AN.2) shows that every row of each of $KY-MY\Lambda$ and $G-MYC$ has norm at most
\[
            C t^l \{e m_e(x)+\tau+\eta\}.
\]
The constant is independent of $e,\tau,\eta,t$ on the fixed box. In the norm $\|M^{-1/2}(\cdot)\|_{\rm F}$ both errors are thus $O(e+\sqrt\tau+\eta/\sqrt\tau)$: square, divide by $t^l(m_e+\tau)$, and sum. For each fixed $e$ take the grid fine enough that $\sum_x t^l m_e(x)\le \|h\|^2+1$. Also $\|M^{-1/2}G\|_{\rm F}$ is uniformly bounded since $\|g(x)\|\le C m_e(x)$.

For $z\in J$ use the trial interior response $V(z)=Y(\Lambda+zI)^{-1}C$. Its residual $(K+zM)V-G$ is $(KY-MY\Lambda)(\Lambda+zI)^{-1}C+MYC-G$. The true correction's contribution to the terminal forces is bounded by the residual in the preceding mass norm times $\|M^{-1/2}G\|_{\rm F}/a$, since $K+zM\succeq a M$. The bound is uniform on $J$. Moreover $G^{\mathsf T}Y$ tends to $C^{\mathsf T}$ as the grid error and $e$ tend to zero: its Riemann integral differs from $\int f^{\mathsf T}y^{\mathsf T}d\mu=C^{\mathsf T}$ (viewing $f$ as a row) by $O(e)$ because convolution moves $y$ by at most $e$. Likewise $G^{\mathsf T}\mathbf1$ approximates $\int f^{\mathsf T}d\mu=C^{\mathsf T}h$. Put springs $-A_{ij}$ between distinct terminals, so the resulting terminal constant block approaches $A$ by E.17. These estimates give the asserted approximation by choosing $e,\tau$ small, $\eta\le\tau$, and a sufficiently fine grid for the finitely many needed Riemann sums and difference estimates.

Isolated interior components with no terminal have zero effect and may be omitted. To ensure a single connected graph, add arbitrarily small positive springs along a chain through the terminals. This changes its response only by the chain Laplacian. Positivity of retained parameters is open, and on the compact interval $J$ the response is continuous uniformly in sufficiently small parameter changes since the interior pencil is positive definite there. Positive parameters may therefore be approximated by positive rationals; the prescribed terminal masses are already rational. This completes the approximation. Crossing restrictions have entered neither the tensor representation nor its grid construction.

**A continuous check on the balance construction.** For AN.2 take $\Lambda=\operatorname{diag}(2,5)$, $C=\left(\begin{smallmatrix}1&1\\1/2&-1/2\end{smallmatrix}\right)$ and $y=(1,x)^{\mathsf T}$, with $x$ uniform on $[-\sqrt3,\sqrt3]$. Here $h=(1,0)^{\mathsf T}$, $\rho=2$, and the Gram is $I_2$. These sites obey the inequalities of $P$ because $1\pm x/2$ is positive and the faster coordinate is attenuated still further in every shifted inverse; the slow half-spaces hold as well. The scalar stress density is $3(3-x^2)/(4\sqrt3)$: it vanishes at the endpoints and its negative derivative is $3x/(2\sqrt3)$, the required force density. On $N$ equal cells use the cell centers, mass $1/N$ at each, the two terminal springs $(1\pm x/2)/N$, and stiffness equal to the stress density at each shared cell edge divided by the cell width. The difference of the quadratic stress at the two edges of a cell is exactly its negative derivative at the center times minus the width. Hence $KY=MY\Lambda$ holds exactly, while $Y^{\mathsf T}MY=\operatorname{diag}(1,1-N^{-2})$ by the sum of squared cell centers. The proper response differs from the target by the missing term $(1,-1)^{\mathsf T}(1,-1)/[4N^2(z+5)]$. This checks the edge sign, the mass normalization and the frequency dependence of the approximation directly.

## Appendix AO. Two positive sites can share at most two cliques of terminal couplings

Let $G_A$ have an edge $tu$ exactly when $t\ne u$ and $A_{tu}<0$. Write $U_i$ for the terminals with positive spring stiffness to positive interior site $i$ after static elimination of the massless sites. In **every disk realization**, for every two distinct positive interior sites $i,j$, the graph complementary to $G_A$ on $U_i\cap U_j$ is bipartite. Equivalently the shared terminals are the union of at most two cliques of $G_A$. This applies to distinct physical sites even when their full displacement rows coincide. The number of visible poles plays no role.

**The orientation argument.** Contract each connected component of the massless interior to one vertex for the embedding argument alone, retaining its edges to the terminals and positive sites. Draw an exterior vertex $o$ joined on the other side of the boundary to every terminal. For each shared terminal $t$ the three vertices $i,j,o$ are the leaves of an embedded tree with a single branch point of degree three (suppress degree-two vertices for this description). Indeed use the edge $ot$ and, for each of $i,j$, either its direct edge to $t$ or a path through a single contracted massless component incident to $t$. These choices exist by the positive Schur coupling. If both paths use the same component, that component is the branch point; otherwise it is $t$. Fix one such tree for each shared terminal. Orient the sphere and assign $t$ one of two colors according to the cyclic order of its three leaves $i,j,o$ at its branch point.

If $A_{tu}=0$ for distinct shared terminals, no massless component can touch both: eliminating that component contributes strictly positive pair stiffness between any two terminal contacts, and all other contributions have the same sign. Hence the two chosen trees have disjoint interiors and meet only at $i,j,o$. Their union is a theta graph, with three internally disjoint paths between their branch points, respectively through $i,j,o$. In an oriented sphere the orders of these paths at the two branch points are opposite. For instance the first two paths form a simple closed curve; the third enters the same complementary disk at both ends, giving opposite local rotations with the path labels held fixed. Thus every edge of the complement joins opposite colors. This proves the claim. The exterior vertex and the theta-graph rotation are where the disk with all terminals on its rim enters.

**An input-only decision.** Enumerate the vertex sets of induced odd cycles in the complement of $G_A$, including triangles; denote their number by $q$. Test whether for every $y$ in the admissible set $Y$ of AM, the support $U_y=\{t:y^{\mathsf T}C_t>0\}$ contains one of these cycles. This is finite real algebraic feasibility, and using the tightened $P$ of AN is also valid. If the test passes, a realizing disk has at most $q$ positive interior masses. Assign each physical mass any one contained cycle. No two masses can be assigned the same one by the orientation argument. A graph is nonbipartite precisely when it contains an induced odd cycle, since a shortest odd cycle is chordless. The hypothesis thus means exactly that none of these admissible terminal supports is covered by two cliques.

This bound covers the massless sites as well after replacement. In each massless region its terminal contacts form a clique. Each contacting mass has a terminal coupling outside that clique, so has a path to the exterior disjoint from the rest of the region, as in N.2. The cofacial static synthesis, simultaneous tree-neighborhood embedding and conic term selection there give at most $d^2$ springs with $d=\binom{n+q}{2}$. Hence $1+d^2$ vertices suffice. Check connectivity and the elementary input conditions, then apply Section 7 for a terminating exact disk decision and an algebraic witness on acceptance. Even without the hypothesis on all $y$, at most $q$ actual masses can have a support requiring three or more cliques.

**A check with many poles.** Dissect a convex polygon into a chain of $m$ pentagons by $m-1$ disjoint internal diagonals, choosing the incoming and outgoing diagonals on disjoint sides of each intermediate pentagon. This is obtained by successively gluing a fresh pentagon along a boundary edge and choosing its next edge disjoint from that edge. There are $3m+2$ terminals, the polygon vertices; each pentagon has at least one vertex private to it. Use unit springs on the polygon rim. Subdivide each internal diagonal once at a massless site and use unit springs on its two halves. In each pentagon put one unit mass linked by unit springs to all five corners and to the subdivision points of its internal-diagonal sides. These are disjoint fans within their cells. Static elimination of a subdivision point couples its two end terminals and its two incident masses, with pair stiffness $1/4$ for each pair among these four contacts. Thus $G_A$ consists exactly of the rim and the dissection diagonals. On the five corners of each cell it induces a five-cycle, whose complement is another five-cycle and whose independence number is two.

The reduced inter-mass matrix is irreducible tridiagonal when $m>1$, and the reduced coupling matrix has a private single-coordinate terminal column for every cell. Each massive row is strictly positive exactly on its five corners. All $m$ positive eigenvalues are simple by the tridiagonal recurrence and visible by full row rank of the coupling matrix. In these physical unit-mass coordinates every $y\in P$ has all coordinates nonnegative by the private columns, and at least one coordinate positive by $h^{\mathsf T}y=1$. Its support thus contains all corners of at least one cell, and the new test passes. A physical row on a single cell has no three independent terminals in its support, so N.1 fails. This gives connected rational disk data at arbitrary pole count on which the distinction is attained.

**A single-site conclusion even when the rest of the input is unrestricted.** Suppose the minimal coupling columns at a set of terminals $S$ are positive multiples of one nonzero column $v$ and $G_A[S]$ cannot be covered by two cliques. Then in every realization $Uv$ is a positive multiple of a single physical coordinate vector, where $U$ is the isometry of E.3. It is entrywise nonnegative and has norm $\|v\|>0$; any two nonzero entries would give two sites seeing all of $S$. In particular two such groups with column directions $v,w$ must have either $v^{\mathsf T}w=0$ or $v^{\mathsf T}w=\|v\|\|w\|$. This is an exact input obstruction at arbitrary pole count even if other sites see no terminals directly. For example take two groups of five consecutive terminals, $G_A$ two five-cycles, and cross-group coupling inner products $1/2$ with within-group inner products one (including the column squared norms). Two unit vectors of inner product $1/2$, repeated on the groups, give this rational positive semidefinite leading Gram matrix. It fails the disk test for every possible choice of higher moments. These data can have scalar realizations with crossings: take a unit normalized stiffness $K=I_2$ and at the two sets of ports use columns $(1,0)^{\mathsf T}$ and $(1/2,\sqrt3/2)^{\mathsf T}$, respectively. E.4's physical rescaling gives positive masses and springs, and the two five-cycles can be supplied as direct terminal springs. Static row sums set the constant diagonals and the proper response is rational.

### AO.1. Clamping sites identified from the terminal groups

Find nonempty groups as in the single-site conclusion. Combine groups selecting the same column ray and use all their terminals for that ray. Reject if two distinct rays fail the orthogonality test. Let their unit vectors be $v_1,\ldots,v_p$, let $S_j$ be the group for $v_j$, and let $V$ be their span. Assume $p\ge1$. Let $Q$ denote orthogonal projection onto $V^\perp$, $H=Q\Lambda|_{V^\perp}$, and set
\[
       B'=[\, QC,\ Q\Lambda v_1,\ldots,Q\Lambda v_p\,].
\]
Signs and positive mass factors on the last columns have no effect on the following rank and pole counts. Let $s'$ count the eigenvalues of $H$ with nonzero projected $B'$ there, $b'=\operatorname{rank}B'$, and $a=n-|\bigcup_j S_j|+p$. Empty complement gives $s'=b'=0$. The original full disk question is decidable whenever at least one of the following conditions holds:
\[
      s'\le1,\qquad b'\le1,\qquad
      a\le1,\qquad\text{or}\qquad s'\le2\ \text{and}\ a\le3 .
\]
These are tests of the original rational data with no a priori mass budget. In particular they allow arbitrarily many masses that have **zero** reduced coupling to every original terminal.

**What the clamped data measure.** In the physically normalized representation each $Uv_j$ is exactly its distinct selected coordinate vector. Hold these sites at specified displacements as additional ports. Static elimination of original massless sites commutes with this operation. In the Euclidean space on the other positive sites the new stiffness is the principal submatrix of the old one. The subspace $UV^\perp$ is invariant for this compression, and its restriction is isometric to $H$. The clamped terminal coupling columns lie in that subspace: the old columns are projected to $UQC$, and the new ones are $-UQ\Lambda v_j$ times the positive square root of the selected physical mass. Indeed the physical off-diagonal static block has the two square-root mass factors around the normalized stiffness. Its sign is reversed for the coupling to each new port; normalization at the remaining interior sites cancels their factors. Thus the observable clamped poles number $s'$ and the rank of its total proper Gram is $b'$. One can also recover the mass at the selected coordinate as $(v_j^{\mathsf T}h)^2$ by AM. This argument never assumes the original stiffness has no invisible eigenvalues.

**Embedding the replacement pieces.** Mark the $k=n+p$ original terminals and selected sites in the original graph. A connected component of the unmarked vertices and its incident springs is one piece, and direct marked springs count as separate pieces. Handle all marked masses separately. A piece containing a positive mass cannot touch any terminal in $S_j$: follow a path from that terminal through the connected component up to the first positive mass. The resulting direct or massless path would give an unselected mass a positive coupling to that terminal. A purely massless piece touches a clique of terminals and hence cannot touch all of $S_j$. In either case, for each selected site $j$ touching the piece one can choose $t\in S_j$ outside its contacts. The selected site's direct or massless path to $t$ bypasses the whole piece: in the massless-path case, if its component of unmarked vertices were the piece it would make $t$ a contact. The path uses no other marked site. Each contact therefore has an arc in the complement of the piece to the exterior; boundary terminals already do. All contacts are cofacial in the piece in its inherited embedding. This fact applies even when the $p$ selected sites collectively have no common face in the full graph.

The full clamped response is an additive sum over the pieces and the marked masses. Each piece has poles only among the $s'$ clamped rates by positive semidefinite residue addition; its total proper Gram has rank at most $b'$ for the same reason, padding zeros at unused ports. A nonstatic piece has at most $a$ contacts by the group exclusion. For $s'\le1$ apply the static circular theorem or C in the inherited face order. For $b'\le1$ use J, and for $a\le1$ use independent one-terminal mass leaves at the component's rates with the constant part fixed by the static row sum. For $s'\le2$, $a\le3$ use C, D or AD. In each case these results give finite size bounds depending only on $k$ and $s'$, for all permitted component values, including real-valued decompositions of the given coefficients. In J the starting one-pole replacement has the bound of C and each center needs at most $s'$ masses after the private attachments. Every replacement can therefore be embedded in a disjoint thin neighborhood of a tree spanning that piece's contacts in their face order, by N.2.

For an explicit coarse search bound use $B=(s'+1)(100+k^2[k(k-1)+1])$ vertices per piece, including its contacts; this covers C, J, D, AD and the static and one-terminal bounds. The tuples consisting of the clamped constant coefficient and the $s'$ residue matrices on the $k$ marks lie in dimension at most $(1+s')k(k+1)/2$. Conic Carathéodory retains at most this many original pieces with positive scalings and the same aggregate coefficients. Scale all spring constants and positive masses in a piece by its factor. Use its bounded replacement in its tree neighborhood and restore the individual marked masses. This supplies at most $k+B(1+s')k(k+1)/2$ vertices and the same clamped pencil. Restoring the selected sites as interior vertices gives the original $W$ by Schur complement associativity. Connectedness follows from the common static response on the marks, and every retained nontrivial piece meets a mark. Section 7's finite search on the original $n$ ports proves the decision and supplies algebraic values.

For an elementary check, give a unit mass at the center of a unit-spring five-wheel one additional unit-mass neighbor attached only to that center by a unit spring. All five spoke coupling columns equal the selected center coordinate, the constant terminal graph is the rim cycle, and the neighbor has no terminal coupling. The normalized stiffness is $\left(\begin{smallmatrix}6&-1\\-1&1\end{smallmatrix}\right)$, so both eigenvalues are visible; clamping the center leaves $H=[1]$. In fact arbitrarily many private leaves with different positive clamped rates can be used there: $B'$ still has rank one, regardless of their number or rates. This illustrates why the clamped test and the test requiring an odd cycle in *every* site support have different hypotheses.

### AO.2. Finding a clamped coordinate without proportional columns

There is also an iterative input test for identifying physical coordinates. Start with $V=0$. At each step the induction hypothesis is that an orthonormal basis of $V$ maps under $U$ to distinct physical site vectors, with their signs chosen positively. All remaining site rows must lie in $V^\perp$. Use $P\cap V^\perp$ and form its possible remaining points $Y_V$ by AM's conic test with $I_r$ replaced by the orthogonal projector onto $V^\perp$ (the remaining rows' exact Gram sum). Failure of the Gram feasibility test rejects. If $V^\perp=0$, stop. For each induced odd cycle $S$ of the complement of $G_A$, form the subspace
\[
 D_S=V^\perp\cap
  \bigl(\operatorname{span}\{y\in Y_V:\exists t\in S,\ y^{\mathsf T}C_t=0\}\bigr)^\perp .
\]
All subspaces and orthogonal projectors here can be found over the real algebraic numbers: choose a maximal independent list from the displayed semialgebraic set by real feasibility and sampling.

Every $v\in D_S$ has $Uv$ supported on remaining sites that see all of $S$. By AO there is at most one such physical site. Thus $\dim D_S>1$ rejects, as does nonzero $D_S$ if an already selected site sees $S$. If $D_S$ is a line, take a unit generator $v$. In any realizing graph $Uv=\pm e_i$ for a new site by the isometry. Since $Uh$ is strictly positive, $v^{\mathsf T}h=0$ rejects; otherwise choose the sign making $v^{\mathsf T}h>0$. Then $Uv=e_i$, its normalized site row is exactly $v/(v^{\mathsf T}h)$, and one may adjoin $v$ to $V$ and repeat. The loop adds at most $r$ directions. It may stop with a positive-dimensional unidentified complement.

For any coordinates identified in this way, the clamped $H,B'$ of AO.1 have the same proof. The replacement argument there works under the following more general access test. Set $T_0=\{t:QC_t=0\}$. Require each selected site's support $U_j$ to contain a terminal in $T_0$ and require $U_j$ not to be a clique of $G_A$. No remaining positive site is coupled to any member of $T_0$, because the remaining physical coupling matrix is $UQC$ on those coordinates. Consequently a nonstatic piece avoids $T_0$, and a static piece cannot touch all of $U_j$. These are exactly the bypasses needed to expose every contact of each piece on its exterior face. Use $a=n-|T_0|+p$ and the same numerical search bound and spectral tests as in AO.1. In particular if all coordinates are identified then $Q=0$, all terminals are in $T_0$, and every identified site's support contains its witnessing odd cycle and thus is not a clique. No positive mass can remain since its row would annihilate $h$. This gives exact disk synthesis in that case without any harmonic-line condition. The proportional-column test is included: if the columns on $S$ are positive multiples of $w$, every site missing any one of them is orthogonal to $w$, so at the initial step $w\in D_S$.

For a connected family where the new identification actually changes the decision procedure, attach a unit-mass leaf by a unit spring to each pentagon center in the chain of AO, for $m\ge2$. In center/leaf coordinates the measured input matrix stacks the old $m$-by-$n$ matrix $B$ above an $m$-by-$n$ zero matrix. The normalized stiffness is
\[
        \begin{pmatrix}K_0+I&-I\\-I&I\end{pmatrix},
\]
where $K_0$ is the old center stiffness. The terminal columns span the center space, and one application of this stiffness spans the missing leaf space together with the center space. Thus these are already minimal coordinates. Each eigenvalue $x>0$ of $K_0$ gives the two visible rates $(x+2\pm\sqrt{x^2+4})/2$, strictly increasing on each branch and on opposite sides of one. The full response has $2m$ distinct poles.

Every admissible row has nonnegative center coordinates by the private columns. A zero at any corner of cell $j$ forces the $j$th center coordinate to vanish, since that coupling includes a strictly positive coefficient on center $j$. Hence the cell's five-cycle in the complement yields $e_j\in D_S$ whenever that center remains. As the given disk exists, the dimension bound proves $D_S$ is exactly this line. The loop identifies all $m$ centers, while the leaves have empty terminal support and cannot be identified by an odd cycle. All original terminal columns lie in $V$, every center sees a nonclique, and the remaining stiffness is $I$. AO.2 therefore gives the terminating one-clamped-rate decision. The hypothesis requiring an odd cycle in *every* positive-site support fails on each leaf. No proportional group alone identifies these centers: columns on a shared side involve its two incident centers and occur only on its two endpoints; columns involving just one center occur on its private corners, at most three consecutive corners of a pentagon, which are covered by two cliques. This example tests the iterative subspace criterion on full prescribed data with a nontrivial unselected interior.

### AO.3. The general problem reduces to unit terminal springs in consecutive triples

There is a rational transformation from arbitrary input passing the elementary tests to inputs with zero terminal masses, constant coefficient exactly the identity, and a block-diagonal leading proper Gram with one positive constant $3$-by-$3$ block per old terminal. Each positive transformed instance even admits a realization in which every boundary terminal is a leaf on a unit spring, with the three leaves of each block meeting one positive mass. Deciding this restricted class and returning algebraic witnesses would solve general Q18.

For $n$ original ports let $E$ be the $n$-by-$3n$ matrix with three consecutive copies of each standard basis column. In the corresponding rim order set
\[
       \widetilde W(z)=I_{3n}
          -E^{\mathsf T}(W(z)+(z+3)I_n)^{-1}E .
\]
The inverse exists for $z>0$ since $W(z)\succeq0$ on inputs still under consideration; this preliminary test is semialgebraic. At infinity the leading proper Gram is $E^{\mathsf T}(I+D)^{-1}E$ where $D\ge0$ is the old diagonal of terminal masses. All transformed entries are rational functions over $\mathbb Q$. In the forward direction make the old ports interior, add unit mass at each, and attach three consecutive new boundary leaves to each by unit springs. The fans fit in an outer collar of the old disk. Schur complementation gives the displayed formula.

Conversely suppose **any** disk realizes $\widetilde W$. Within a triple its minimal terminal coupling columns are equal, since their Euclidean squared differences vanish in the measured leading Gram. Directions from distinct triples are orthogonal. The three terminals in a triple are independent in $G_{\widetilde A}$ because $\widetilde A=I_{3n}$. AO selects one distinct positive mass for each triple, and each boundary terminal couples only to that mass after eliminating the massless sites. There are no constant terminal pair stiffnesses, so no massless component touches two different terminals. A massless component meeting a terminal can meet only its selected mass among the positive sites; otherwise that additional site would have positive reduced coupling to the terminal. Hence these components can be replaced in the disk by their one- or two-mark static responses, using an original connecting arc in each nontrivial piece. Direct terminal springs to a positive mass obey the same selection. Combining parallels leaves exactly one spring at each boundary terminal, of stiffness one by its prescribed constant diagonal. The terminal masses vanish by the prescribed polynomial slope.

Excise the leaf springs, retaining the selected sites as ports of the remaining network. In the embedding, move each selected site to its group's boundary interval along one former leaf arc: equivalently contract that pendant arc when selecting the new disk embedding. The arcs for different groups are disjoint, so the selected sites occur in the old cyclic order. The remaining graph is connected since the excised ports were leaves. If $W_c$ denotes its response including the full masses at the selected sites, attaching the leaves again gives $I-E^{\mathsf T}(W_c+3I)^{-1}E$. Choosing one column per triple recovers the full inverse from the compression, so $W_c=W+zI$. Its measured diagonal terminal masses are exactly $D+I$; subtract one at each selected site to obtain nonnegative masses and precisely $W$. All operations on an algebraic witness retain real algebraicity. The presence of isolated massless one-contact branches, if any, never affects this construction. The transformation thus preserves both existence and the ability to extract a witness. In particular resolving only the identification of all masses directly coupled to the external terminals still leaves a subproblem of the original generality behind them.

## Appendix AP. Sharp growth of mass count from three measured cross poles

Take rational $\epsilon>0$, two ports, and prescribe the proper cross function by its three residues
\[
        f_\epsilon(z)=\frac{1/4+\epsilon}{z+1}
                       -\frac1{z+2}+\frac1{z+3}.
\]
One may simultaneously prescribe the entire second proper diagonal to have residue one at each of $1,2,3$ and no other pole. Set both terminal masses and the constant pair stiffness to zero; leave the first proper diagonal free, with constant diagonals set by the static row sums. Write $N(\epsilon)$ for the smallest number of positive interior masses of a disk completion. Then
\[
             \lim_{\epsilon\downarrow0}\epsilon N(\epsilon)
                           =\frac{(\log 2)^2}{4}.                 \tag{AP.1}
\]
The same limit holds with the second diagonal free or with crossings permitted. Every admissible completion is a full Q18 input once both diagonal functions have been specified. This result does not fix the pole count of the first diagonal. Appendix AQ below proves that it cannot stay bounded in the stated three-pole second-diagonal family.

**A fixed mass budget gives a common positive expansion for circular minors.** In K.2 put $H=L_{II}$, $S=H+zM_I$ and let $U$ denote the interior indices traversed by a given system of paths. The determinant ratio equals $\det((S^{-1})_{U,U})$ by the complementary principal minor identity. Diagonalize $H^{-1/2}M_IH^{-1/2}=O\operatorname{diag}(\tau)O^{\mathsf T}$. Apply Cauchy–Binet to the indicated rows of $H^{-1/2}O$ with diagonal weights $(1+z\tau_i)^{-1}$. Every term is a squared minor times a product over a **subset** of those indices. Exactly $N=\operatorname{rank}M_I$ of the $\tau_i$ are positive. Thus the factors in K.1 can be taken from one common multiset of $N$ rates $1/\tau_i$, using each index at most once per product, for all circular minors. The constants from the other indices equal one. Empty interior and empty index sets use determinant one. For one terminal pair the path signs also agree without planarity.

In particular, if the inverse Laplace density of the strictly proper part of a signed circular minor is $h(t)$, then $t^{1-N}h(t)$ is a Laplace transform of a nonnegative measure in the **rate** variable for $N\ge1$. Indeed the inverse transform in $z$ of $\prod_{j=1}^p(z+\theta_j)^{-1}$ is the convolution of $p$ exponentials. After scaling their time variables by $t$, it is $t^{p-1}$ times an integral of $e^{-t\sum_j\theta_j u_j}$ on the unit simplex $\sum u_j=1$. The remaining factor $t^{p-N}$ is itself a positive Laplace transform, including the constant one when $p=N$. Finite sums and products of these transforms retain nonnegativity. The polynomial part here is the constant in K.1 and contributes no density at positive time.

For a simple-pole proper part with residues $c_j$ at rates $\lambda_j$, and $N\ge2$, the resulting necessary condition is finite and entirely algebraic:
\[
         \sum_j c_j (v-\lambda_j)_+^{N-2}\ge0
                              \quad\text{almost everywhere in }v.       \tag{AP.2}
\]
For degree zero use step functions. The left side divided by $(N-2)!$ is the density of the unique measure with Laplace transform $t^{1-N}\sum_j c_j e^{-\lambda_jt}$. Uniqueness here also follows by tilting with $e^{-v}$ to obtain finite measures on $v\ge0$, then pushing forward by $e^{-v}$ and using equality of polynomial moments on $[0,1]$. The sign can be checked interval by interval by real algebraic arithmetic. The condition persists at a larger budget by further integration. For $N=1$ the corresponding condition is simply nonnegative residues.

**Lower bound.** The time density of the displayed input is
$h_\epsilon(t)=e^{-t}[(e^{-t}-1/2)^2+\epsilon]$.
The required mass count tends to infinity: at any fixed positive budget the normalized density must be log-convex on $t>0$, by Cauchy–Schwarz for its positive Laplace measure. The limit as $\epsilon\downarrow0$ would still satisfy the log-convexity inequality, while vanishing only at $\log 2$ in the positive half-line. In detail, take that zero as one *endpoint* of the log-convexity inequality with a different positive endpoint; the positive midpoint violates it. This excludes every bounded subsequence.

Let $d=N-2$ and $L=\log 2$. In (AP.2) use $v=1+1/(1-2^{-1/d})$, which exceeds three for large $d$. Divide by $(v-1)^d$ to obtain
\[
           \epsilon\ \ge\ \tfrac14-(2e^{-L/d}-1)^d .
\]
Since $d\log(2e^{-L/d}-1)=-2L-L^2/d+O(d^{-2})$, the right side equals $L^2/(4d)+O(d^{-2})$. This proves $\liminf \epsilon N\ge L^2/4$ for every wiring and arbitrary diagonal budgets.

**Matching disk construction.** Fix $\gamma>0$ and choose rational $R>3$ with $u=(R-1)^{-1}\sim4\epsilon/[(1+\gamma)L]$. Use $k_0=\lceil L/[-\log(1-u)]\rceil$ initial interpolation nodes at $R$, followed by $3,2,1$. For $k\le k_0$ the prefix sums of AI, divided by $(R-1)^k$, equal
\[
      (x^k-1/2)^2+\epsilon-(x^{2k}-y^k),
               \qquad x=1-u,\quad y=1-2u .
\]
They are strictly positive for all sufficiently small $\epsilon$. To check uniformity, put $w=ku$; throughout these prefixes $0\le w\le L+o(1)$. Taylor expansion of the two logarithms gives
$(x^{2k}-y^k)/u=w e^{-2w}+O(u)$ uniformly on this compact range. At $w=L$ its limit is $L/4$, strictly smaller than $\lim\epsilon/u=(1+\gamma)L/4$. This handles a fixed neighborhood of $L$. On the rest of the range $x^k\to e^{-w}$ uniformly and the square stays bounded away from zero, while the subtracted term is $O(u)$. After appending the node $3$, the next normalized prefix is $2(1/4+\epsilon)-x^{k_0}>0$. After appending $2$ it is $2(1/4+\epsilon)>0$. The prefix after the last node is not used.

Perturb the $k_0$ nodes to distinct nearby rationals above three, retaining the finite list of strict inequalities. AI's orthogonal-polynomial path gives a single disk with $k_0+3$ positive masses and the prescribed cross coefficients. Scale its two coupling columns inversely so its three second-diagonal residues are all below one; its auxiliary nodes have zero second-diagonal residue. Add at most three private leaves to fill those three differences as in AI.1. The full response can be chosen rational, and the component values real algebraic. Thus $N(\epsilon)\le k_0+6$, giving $\limsup\epsilon N\le(1+\gamma)L^2/4$. Let $\gamma\downarrow0$ to obtain (AP.1). For each individual positive $\epsilon$ the general existence argument of AI also applies because $h_\epsilon>0$.

### AP.1. A rational specification whose exact minimum is 5,607 positive masses

For $\epsilon=1/46656$, the minimum in AP is **5,607**, including with its full prescribed second diagonal. This is also the minimum if crossings are allowed or both diagonals are free. The cutoff $G=8086$ is impossible, whereas $G=8087$ suffices for the same optimum. The statements concern all completions of these measurements; AQ gives a separate rejection for any fully specified first diagonal with only three poles.

For $N=5606$, evaluate (AP.2) at $v=8086$. It is strictly negative, so every smaller budget also fails. For the upper bound use $k=5604$ auxiliary nodes initially at $R=8087$, followed by the three target nodes. Write $c_i$ for the cross residues in order $i=1,2,3$. The necessary signs for the following construction are checked as explicit integer inequalities below.

Give distinct auxiliary nodes geometric relative spectral weights $1,\eta,\ldots,\eta^{k-1}$ and give the three target nodes relative weights $\eta^k c_i^2$. For monic orthogonal polynomials of degrees $d\le k$, their limits as $\eta\downarrow0$ are the prefix polynomials from AI. For degrees $d=k+1,k+2$, the limit is $P_{\rm aux}$ times the monic polynomial of degree $d-k$ orthogonal on the three target nodes with weights $c_i^2P_{\rm aux}(i)^2$, where $P_{\rm aux}(X)=\prod_{l\le k}(X-\theta_l)$. To verify the latter limit minimize the squared norm divided by $\eta^k$: any competitor divisible by $P_{\rm aux}$ gives a bounded value. At all auxiliary nodes the minimizer's values thus tend to zero, and at the three target nodes they stay bounded. Interpolation at $d$ distinct nodes after subtracting $X^d$ bounds all coefficients. Any limiting polynomial must be divisible by $P_{\rm aux}$ and minimize the remaining three-node objective, by comparison with its unique monic minimizer. This identifies every subsequential limit.

At the unperturbed nodes put $D_i=46656 c_i(R-i)^k$ and $\overline i=\sum_i iD_i^2/\sum_i D_i^2$. The sign test at degree $k+1$ is $\sum_i D_i(\overline i-i)>0$. At degree $k+2$ the monic quadratic on the three ordered nodes has signs $+,-,+$ there: its vector of weighted values is orthogonal to $1,i$, hence proportional to $(1,-2,1)$, with positive proportionality by its positive second difference and positive weights. These signs match the $D_i$. All earlier signs are strictly positive by the prefix test. These tests involve the limiting polynomials evaluated after first arranging distinct auxiliary nodes; their expressions as products, and the last two three-node tests, are continuous as those distinct nodes tend to $R$. Hence distinct rational nodes just below $R$ retain the signs, and for them sufficiently small rational $\eta>0$ makes the path coupling in AI nonnegative. Rescale the common spectral weights so that the first diagonal residues at the three target nodes are exactly $c_i^2$ (equivalently scale the endpoint coupling). With the prescribed cross residues, the other column consequently has diagonal residues exactly one at those three nodes and zero elsewhere. No private leaves are needed. This gives $5604+3$ positive masses in a disk, all rates at most $8087$, rational full response, and algebraic masses and springs.

Here is the complete integer check. The last assertion uses the necessary moment condition proved in AS.
```python
c = (11665, -46656, 46656)  # the three residues times 46656
assert sum(a * (8086-i)**5604 for i, a in enumerate(c, 1)) < 0

def prefix(R, k):
    D = list(c)
    for j in range(k):
        assert sum(D) > 0
        D = [a * (R-i) for i, a in enumerate(D, 1)]
    assert sum(D) > 0
    return D

D = prefix(8087, 5604)
num = sum(i*a*a for i, a in enumerate(D, 1))
den = sum(a*a for a in D)
assert sum(a * (num-i*den) for i, a in enumerate(D, 1)) > 0
assert sum(a * (8086-i)**5603 for i, a in enumerate(c, 1)) < 0
```

## Appendix AQ. A cross measurement can force additional poles visible at the other port

Keep $f_\epsilon$ of AP and the prescribed second diagonal with residues one at $1,2,3$. For **every** full scalar completion, with or without crossings, let $d_1$ be the number of distinct poles of its first proper diagonal and let $S_1$ be the sum of that diagonal's residues. Put
\[
              m=1+\left\lfloor\frac{1}{72\sqrt\epsilon}\right\rfloor .
\]
Then
\[
           d_1\ge m,\qquad \sqrt{3S_1}\ \ge\ 3^{m-1}/36 .           \tag{AQ.1}
\]
In particular, arbitrarily many distinct poles visible **only at port one** are necessary, irrespective of the diagonal budgets provided at the three cross poles. Allowing arbitrary extra rates at port one still entails a residue budget growing at least exponentially in $1/\sqrt\epsilon$. AP proves existence for each positive rational $\epsilon$. Thus (AQ.1) is an obstruction for full Q18 inputs, including those with many invisible physical modes, rather than just a count of the auxiliary nodes used by one path construction.

**Site polynomials from the measured second diagonal.** In the mass-normalized symmetric representation let $K$ be the positive stiffness, $B_1,B_2\ge0$ its two terminal columns, and $P_j$ its spectral projections at $j=1,2,3$. All other projections of $B_2$ vanish by its prescribed diagonal. Since $e^{-sK}B_2\ge0$, each physical site's polynomial
\[
 q_i(x)=(P_1B_2)_i+x(P_2B_2)_i+x^2(P_3B_2)_i
\]
is nonnegative throughout $[0,1]$ (set $x=e^{-s}$ and use continuity). Every such quadratic can be written
\[
               q_i(x)=a_i^2(x-s_i)^2+c_i x(1-x),\qquad
               0\le s_i\le1,\quad c_i\ge0 .
\]
Indeed write it in the basis $(1-x)^2,x(1-x),x^2$. Nonnegativity forces the middle coefficient to be at least $-2\sqrt{q_i(0)q_i(1)}$, by testing the quadratic in $x/(1-x)\ge0$, including vanishing endpoint coefficients by limits. Take $a_i=\sqrt{q_i(0)}+\sqrt{q_i(1)}$ and $s_i=\sqrt{q_i(0)}/a_i$ when $a_i>0$; otherwise any $s_i$ works. The norm of the vector with entries $a_i^2$ is at most $4\|B_2\|$ by $a_i^2\le2(q_i(0)+q_i(1))$, since these endpoint vectors are $P_1B_2$ and $B_2$. Here and below unqualified vector norms are Euclidean.

Write $p(t)=e^{-tK}B_1\ge0$, $w=e^{-t}$. The cross measurement gives the polynomial identity
\[
       \sum_i p_i(t)q_i(x)= w[(wx-1/2)^2+\epsilon] .
\]
Comparing the quadratic coefficients shows $\sum_i p_i a_i^2=w^3+\sum_i p_i c_i\ge w^3$. At $x_t=1/(2w)\in[5/8,3/4]$, the right side is $w\epsilon$. Nonnegativity now bounds the total $p_i a_i^2$ over $|s_i-x_t|\ge4\sqrt\epsilon$ by $w/16$.

Take the $m$ centers $x_j=5/8+9j\sqrt\epsilon$ for $0\le j<m$, at times $t_j=\log(2x_j)$. The radius-$4\sqrt\epsilon$ open intervals around the centers are disjoint. Set $b_{k,i}=a_i^2$ for sites whose $s_i$ is in interval $k$, and zero elsewhere, and form $M_{jk}=p(t_j)^{\mathsf T}b_k$. Each row has diagonal at least $w^3-w/16$ and off-diagonal sum at most $w/16$, where $2/3\le w\le4/5$. The diagonal dominance margin exceeds $1/6$. Hence $M$ is invertible: test a row indexed by an entry of maximal modulus of any vector. Since the $p(t)$ span at most the $d_1$ projections of $B_1$ at its measured rates, $d_1\ge m$. Each of the three nonzero cross residues requires a pole at both diagonals, so at least $\max(0,m-3)$ additional distinct first-diagonal poles are required.

**A bound independent of all the additional rates.** Expand $p(t)$ about the midpoint $t_*$ of $[\log(5/4),\log(3/2)]$. There $|t-t_*|/t_*<1/3$, since $3/2<(5/4)^2$. The approximation $p_{<d}$ by the terms of degree less than $d$ has error at most $(3/2)3^{-d}\|B_1\|$ in norm, uniformly in $K$ and its size. Indeed $\|(t_* K)^j e^{-t_*K}\|_{\rm op}\le j!$ by the scalar exponential series and the spectral theorem. The truncated vectors span at most $d$ dimensions. For $d=m-1$, the matrix formed by replacing $p$ by $p_{<d}$ has a right nullvector $v$ with $\|v\|_\infty=1$. The disjoint bin supports give $\|\sum_k v_k b_k\|\le4\|B_2\|$. Thus $\|Mv\|_\infty\le6\,3^{-d}\|B_1\|\|B_2\|$. Its lower bound $1/6$ follows from diagonal dominance. Substitution of $\|B_2\|^2=3$ and $\|B_1\|^2=S_1$ gives (AQ.1).

For a concrete full rejected input set $\epsilon=1/46656$, use exactly the three stated rates, and give port one arbitrarily large equal diagonal residues $L$ there (for example $L=10^6$). Use the prescribed second diagonal and cross and the usual nonnegative terminal masses, here zero, with constant diagonal fixed by the static row sums. All three residue matrices are positive definite for this value of $L$, the cross time density is everywhere positive, and the elementary static rank is one since $f_\epsilon(0)>0$. Yet $m=4$ and the first diagonal has only three rates. The contradiction persists as $L\to\infty$. In contrast, changing the first diagonal to the rational completion constructed in AP yields a disk with the **same** cross function and second diagonal.

## Appendix AR. Rank of a two-terminal region and compression with direct terminal couplings

Write $r=\sum_\lambda\operatorname{rank}R_\lambda$ and $b=\operatorname{rank}C$ in the minimal realization of E. The static harmonic row at a positive site is $H_y=y^{\mathsf T}\Lambda^{-1}C$; this map of $y$ has rank $b$. Suppose a region in a realizing disk has just two attachments, whose static harmonic rows in the full graph are distinct. Then the region viewed as an independently driven two-port, with the attachment masses set aside, has proper dimension at most
\[
                              r-b+2 .                              \tag{AR.1}
\]
For one attachment the analogous bound is $r-b+1$. In particular even an unbounded two-terminal region in a realization with $r=b$ admits a bounded replacement using at most two visible rates.

Indeed the global full displacement row at site $i$ is $y_i^{\mathsf T}(z+\Lambda)^{-1}C$. Linear relations over **constant real coefficients** among these rows are exactly linear relations among their $y_i$, by minimality of $(\Lambda,C)$ and the Laurent series at infinity. The local independently driven displacement rows multiplied on the right by the matrix of global attachment displacements give these global rows. Right multiplication is injective on rational rows: at zero the attachment rows are two distinct probability rows, hence independent, or one nonzero probability row in the one-attachment case. Thus the same constant relations hold locally. The dimension of the real span of the local massive rows equals the local proper dimension, by the spectral expansion in local mass-normalized coordinates (multiplying each row by its positive mass factor preserves the dimension of the row span). At zero, the harmonic rows in the region lie in the linear span of the one or two attachment rows by static Dirichlet extension. All its $y_i$ therefore lie in the inverse image of that span, of dimension at most $r-b+2$, or $r-b+1$ respectively. This proves (AR.1). For two gates and $r-b\le1$, the local dimension is at most three: D covers at most two poles, and three poles at this dimension all have rank one and are covered by AH. The static case is a single spring or zero.

For example, AM has the following variant without requiring a finite set of normalized sites. Suppose $n\ge3$, $r-b\le1$, the set of **static rows** $\{H_y:y\in Y\}$ is finite of size $k$, and every $U_y$ contains a pair with $A_{ij}=0$. All are semialgebraic input tests. In the harmonic core of C.3 there are at most $k$ records containing positive masses, counting a retained positive vertex with its vertex record. Each static row gives just one point in the convex drawing and hence one record. Replace each occupied two-gate record by the bounded two-port construction just proved (its endpoints have distinct static rows); 24 positive masses per edge record is a conservative bound by C, D and AH's three-rank-one-pole bound. A vertex record is a one-port and has at most $r$ local rates by the same row-span argument. Its interior may be replaced by at most $r$ mass leaves, keeping its attachment mass separately. The remaining static records have their usual one- or two-port replacements. These replacements preserve the whole response and fit in their record sectors. Thus there exists a disk with at most $P=k(25+r)$ positive interior masses. Every positive site of the *new* realization must again pass the same terminal-support test by E.11; each therefore has access to a terminal outside the contacts of any touching massless region, since these contacts form a clique. N.2 bounds its static wiring by $\binom{n+P}{2}^2$ springs. This gives a terminating full Q18 decision on the stated input class.

### AR.1. Arbitrary spectral dimension with full coupling rank and no massless neighbors of the boundary

When $r=b$, there is a terminating exact decision for existence of a disk realization in which no massless **interior** vertex is adjacent to a boundary terminal. Arbitrarily large massless networks among interior masses are allowed. The proof also gives a terminating decision if every interior mass is required to be positive. These are restrictions on the witness; a negative decision with the restriction does not resolve a general input allowing shared massless terminal wiring.

In such a realization every positive site is joined **directly** to at least one terminal. Indeed its normalized row $y$ has $h^{\mathsf T}y=1$, and $C$ of full row rank implies $y^{\mathsf T}C\ne0$. Positive reduced terminal couplings can only be direct under the stated restriction. Set aside direct terminal springs and terminal masses. Work first with one connected component after the terminals are excised, retaining its attachment edges and terminals. A component with no positive masses has no attachment under the hypothesis. If the attachment set has at most two terminals, every massive row belongs to $E_S=\{y:y^{\mathsf T}C_t=0\text{ for }t\notin S\}$ for that set $S$, of dimension at most two by injectivity of $C^{\mathsf T}$. Direct independent drives at its attachments and the constant row-span argument above give local proper dimension at most two. Use the one-port mass leaves or the two-port bounds; for a single rate a two-port nonnegative Gram factors with at most two nonnegative columns (the two-by-two Cholesky factor, allowing a permutation or zero pivot), giving independent positive stars as in C, plus the constant pair spring. D uses no massless vertices either.

Consider now a component with at least three attachments. A site's support means its direct terminal neighbors. At most $n-2$ sites in it have support of size at least three: retain just the simple bipartite incidence graph of these sites and the $n$ terminals, and add an exterior vertex joined to every terminal. With $h_3$ such sites there are at least $3h_3+n$ edges and at most $2(h_3+n+1)-4$ by planar bipartiteness. All sites of a given singleton support have the same normalized row because $\dim E_{\{a\}}\le1$ and $h^{\mathsf T}y=1$.

For a fixed two-element support $S=\{a,b\}$, each such site $i$ gives the simple disk arc $a,i,b$. These arcs have disjoint interiors and are linearly ordered between the two boundary arcs from $a$ to $b$. Retain the two extremal site indices as exceptions (or all if there are fewer). At every nonextremal site, each incident edge other than the two spokes enters one of the two adjacent strips, neither of which meets another boundary terminal. Each connected massless region incident to this site has its interior confined to one such strip: it cannot cross a direct spoke or pass through another marked mass or terminal. Thus every reduced inter-mass neighbor of $i$ is either on a bounding arc or in that strip, and can have terminal neighbors only in $S$ since its terminal spokes must be direct. This confinement also holds for a direct inter-mass edge. In particular every such neighbor's row is in $E_S$. Equation E.12 gives
\[
                       y_i\in E_S\cap\Lambda^{-1}E_S .
\]
If this space has dimension at most one, the nonextremal sites contribute at most one more normalized row. Otherwise $E_S$ is two-dimensional and $\Lambda$-invariant. For any site in it, $y^{\mathsf T}(z+\Lambda)^{-1}C$ vanishes outside $S$ by symmetry and invariance. But a site in this connected component has a strictly positive displacement from any one of its attachment terminals held at one with the others zero, at every positive frequency. This follows from strict inverse positivity of the full component Dirichlet block, or its convergent shifted adjacency series. It contradicts the existence of a third attachment. Thus each pair contributes at most three distinct site rows. The number of different normalized rows in this component is at most $K_n=2n+3\binom n2$.

**Keeping direct terminal access during replacement.** Apply C.3 to this component with its own attachment terminals on the auxiliary rim. Its local global-drive rows are the restrictions of the original rows to the attachment columns, since the excised graph components do not communicate through driven terminals. Hence there are at most $K_n$ static positions of its positive sites. A core vertex record or open edge record containing such a site is determined by the drawing position; distinct sites in the same position need not initially be tied. An interior mass of a record is directly joined to an original terminal. That terminal must be one of the record's retained endpoints. If the only endpoint is a terminal, the interior cannot belong to a terminal-deleted component with a third attachment. The same argument excludes mass-containing edge records with two terminal endpoints. A one-endpoint record with nonterminal endpoint cannot have an interior mass. Thus every mass inside a record away from retained vertices has a single terminal endpoint $t$ and a second, nonterminal attachment $v$. Every interior mass there has precisely the singleton support $\{t\}$ and the same full displacement row. Retained core masses are kept.

Eliminate the record's massless interior while retaining its masses, $t$ and $v$. Tie the equal massive displacements to one common site, adding their masses; the original unique minimizer already has these equalities under every full terminal drive. Sum the resulting static pair stiffnesses on the three remaining vertices. Their triangle fits in the edge-record disk with $t,v$ accessible. The new representative still has a direct spring to $t$. Any original direct spring from a retained mass to a terminal survives with at least its original stiffness, as it is already a pair term between retained endpoints. If $v$ is massless the replacement creates no edge $tv$: such a contribution before tying would require a direct spring or a path with only massless interiors from $t$ to $v$, excluded by the original restriction. For the same reason a mass-free static reduction creates no terminal-to-massless edge. Auxiliary rim arcs are accounted for at their fixed terminal endpoints. The result has at most $K_n$ massive representatives and retained massive vertices together: distinct occupied records have disjoint drawing positions of their massive sites, and each contributes at most one mass. Every representative is directly attached to an original terminal, and no massless interior is adjacent to one. In the all-positive case no operation has introduced a massless vertex.

In the case permitting massless wiring, every remaining massless region has only positive mass contacts. All these contacts reach the exterior by their direct terminal springs, bypassing the region. N.2 replaces the static regions in their face order inside disjoint tree neighborhoods and retains sufficiently many original terms by conic Carathéodory. Include direct terminal spokes among the terms; a positive reduced terminal coupling can only be represented by that same direct pair, since the region terms are supported entirely on masses. Thus the replacement retains direct access and the restriction on terminal neighbors. With at most $k=n+K_n$ marks, $1+(\binom k2)^2$ is a vertex bound per component. It also bounds the smaller constructions for at most two attachments and the all-positive case.

Finally apply the additive term selection of Section 9.2 to the original terminal-deleted component responses, with the set-aside terminal pair springs included. Each has poles only at the $s$ visible rates, so at most $(s+2)n(n+1)/2$ terms suffice after positive rescaling. Each bounded replacement above fits its component's own attachment order: use a neighborhood of a tree to those attachments as in N.2. Components meet only at fixed terminals. Connectivity follows from the common static rank. The resulting bound on total vertices is $n+(s+2)n(n+1)[1+(\binom k2)^2]/2$. Enumerate disk graphs within it, imposing the relevant mass pattern and using the exact real feasibility test of Section 7. Thus even the negative result on either restricted witness class terminates.

For an example with infinitely many admissible site directions use $n\ge5$ unit masses on a unit-spring path, each joined to consecutive terminals $i,i+1$ (cyclic indices) with stiffnesses 2 and 1. The path lies just inside the alternating rim of masses and terminals. In physical coordinates $C=2I+\mathrm{shift}$ is invertible, $\Lambda=3I+L_{\rm path}$, and $h=\mathbf1$. The path recurrence gives $n$ visible simple rates. The finite-direction hypothesis in AM fails. Indeed on every cycle edge consider the terminal row $(\sqrt{2t},\sqrt{2/t})$ in its two supported columns for $t$ near 2. Its off-diagonal Gram contribution equals 2. Pull the row back by $C^{-1}$ and normalize on $h^{\mathsf T}y=1$, absorbing the scaling in its Gram weight. At $t=2$ these are the physical site rows. The inequalities in E.8 with positive inverse powers are strict there by irreducibility, so the normalized rows still belong to $P$ for $t$ sufficiently close to 2; the zero-power tests follow from their chosen nonnegative couplings. Choose two parameters on opposite sides of 2 in this neighborhood and positive weights summing to one such that the weighted average of $2t+2/t$ is 5. Using the same two weighted rows on each edge recovers exactly $C^{\mathsf T}C$, since both the diagonal and each off-diagonal agree. Pullback recovers the identity Gram and certifies those rows in $Y$. Varying a parameter gives infinitely many types. AR.1 bounds a witness for the direct-coupling decision even in this situation.

### AR.2. A pole bound for repeated direct two-terminal arcs

There is also a rank-independent bound inside a connected terminal-deleted component with at least three attachments. If $k$ distinct masses each have actual direct springs to the same two ports $a,b$, then $k\le2s+1$, even if all other springs and massless wiring are arbitrary, where $s$ is the number of distinct visible rates of the full response. Order the $k$ two-spoke arcs as in AR.1 and choose a middle site. For any third attachment $t$ its displacement from drive $t$ is strictly positive, and has the form $y^{\mathsf T}(z+\Lambda)^{-1}C_t$. A nonzero such entry has order at infinity at most $s$, by its denominator degree. In the reduced positive-mass graph its order equals one plus the distance to a mass coupled to $t$: in the resolvent expansion the first walk reaching the support uses exactly that many inter-mass edges, all with the same sign after the resolvent's alternating factor. Lift this shortest path to the original graph, replacing each reduced edge and the final coupling by a direct spring or a path through massless vertices. The lifted walk reaches $t$ without another terminal and contains at most $s$ positive-site occurrences, counting its start. In leaving the middle arc it must meet all intervening arcs towards the boundary interval of $t$. Each such intersection uses the positive mass of that arc: the two spokes are direct, and no interior path crosses an edge or uses $a,b$. Counting the start and the intervening arcs yields the stated conservative bound. This uses only the direct spokes in the family being counted; other masses need not have direct terminal access.

## Appendix AS. Exact physical spectral ceiling for a prescribed cross measurement

Fix an algebraic ceiling $G>0$. Prescribe a nonzero two-port proper cross function $f(z)=\sum_j c_j/(z+\lambda_j)$ with algebraic data and distinct positive rates. Leave both diagonals free, or prescribe the second proper diagonal as in AI.1. There is a terminating decision and algebraic disk completion subject to **every physical mass-normalized Dirichlet eigenvalue**, including invisible ones, being at most $G$. For a prescribed second diagonal require nonnegative residues, strictly positive at every cross rate, and all its own rates at most $G$. A cross rate above $G$ rejects. The zero terminal masses and the constant pair stiffness may be fixed as in AI.1.

Compute $m_k=\sum_j c_j(G-\lambda_j)^k$ for $k\ge0$, with $0^0=1$. If $f$ consists only of the rate $G$, its cross residue must be positive; one star suffices and private leaves supply any allowed second-diagonal remainder by scaling. Otherwise the test is:
* all $m_k$ are nonnegative, and the positive entries for $k\ge1$ form a nonempty tail of the positive integers;
* if $m_0>0$ and $m_1=0$, then a prescribed second diagonal must have a positive residue at $G$.

Both tests terminate. Among the nonzero bases the largest has nonzero coefficient. Its eventual sign and an index beyond which it strictly dominates the sum of the other terms are effective by geometric decay. All earlier terms are checked exactly.

For necessity use $P=GI-K$, which is symmetric positive semidefinite and entrywise nonnegative, and $m_k=B_1^{\mathsf T}P^kB_2$. A positive walk of length at least one can be extended by one loop on one of its sites: a positive incident entry forces a positive diagonal there by positive semidefiniteness. Hence positivity from a positive index persists. If $m_0>0=m_1$, every site carrying both columns has $P_{ii}=0$, so its row of $P$ vanishes by the same inequality. Such a site is a coordinate eigenvector at $G$ with nonzero $B_2$ projection. This proves the extra diagonal condition. Eventual nonvanishing holds when a cross rate below $G$ is present.

For sufficiency, in the exceptional case $m_0>0=m_1$ set aside a positive $G$-star of cross residue $m_0$, subtracting $m_0/(z+G)$ from the cross target for the remaining construction. This changes only moment zero, leaving a list of moments vanishing up to some index $j_0$ and strictly positive thereafter. In the other cases the original list already has this property (possibly starting at index zero). Ignore any zero cross residues after the subtraction. Start the AI interpolation list with sufficiently many copies of $G$ that the lowest-rate term of the remaining cross function strictly dominates all others in absolute sum after that prefix. This is possible since its base is strictly largest and its coefficient positive. Append all remaining target rates in decreasing order. All prefix sums at indices at least $j_0$ and before the end are strictly positive: for the initial nodes these are the tested moments; on appending a target rate the lower rates' factors are nonnegative, and the lowest rate has the largest factor among surviving terms. Earlier prefix sums vanish for every choice of nodes since all polynomial moments of degrees below $j_0$ vanish. Perturb the initial nodes to distinct positive algebraic numbers strictly below $G$, avoiding the other nodes. The finitely many strict inequalities persist. The orthogonal-polynomial path in AI needs only distinct positive nodes and these prefix signs: its geometric spectral weights approximate the ordered Newton polynomials for any such list, including when an appended node equals $G$. The path has exactly this node spectrum. On its second diagonal it uses only its target cross rates. Scale this path and the set-aside star separately to fit each allowed second-diagonal budget, and add private mass leaves to supply the remainders. A $G$-rate used by the subtraction is available by the second test. Every component stays within the ceiling. This establishes a common finite disk and also explains the possible isolated positive moment at index zero.

For the rational family AP the infimum $G_*(\epsilon)$ of the fastest physical rate over its disk completions satisfies
\[
                    \lim_{\epsilon\downarrow0}\epsilon G_*(\epsilon)
                         =(\log 2)/4 .                              \tag{AS.1}
\]
To see that feasible ceilings diverge, a bounded sequence would give a fixed larger $G>3$ with nonnegative moments for the limiting $\epsilon=0$ function. The entire function $e^{Gt}h_0(t)=\sum_k m_k t^k/k!$ would then be strictly positive at $t=\log 2$, since $m_0=1/4>0$. It is zero there. For a diverging feasible $G$ put $u=1/(G-1)$ and choose $k$ nearest to $L/[-\log(1-u)]$, $L=\log2$. The AP prefix formula for $m_k/(G-1)^k$ has square $O(u^2)$, and $[(1-u)^{2k}-(1-2u)^k]/u\to L/4$. Necessity of $m_k\ge0$ thus gives $\liminf\epsilon G\ge L/4$. In the construction proving AP.1 the auxiliary nodes can be perturbed by less than one, so all rates are at most $R+1$ and $\limsup\epsilon G_*\le(1+\gamma)L/4$ for every $\gamma>0$. This proves (AS.1) with the same asymptotically optimal mass-count construction.

**An unattained infimum.** Use rates $1,2,3$, cross residues $(1,-3,3)$, and second-diagonal residues one at these three rates only. At $G=4$, $m_0=1$, $m_1=m_2=0$ and $m_k>0$ for $k\ge3$. Indeed $m_k=3^k-3\cdot2^k+3$ for $k\ge1$, and $3^k>3\cdot2^k$ for $k\ge3$. The extra diagonal condition fails since the second port has no rate four. For $G<4$ the first moment is $G-4<0$. For every algebraic $G>4$ all moments are strictly positive by binomial translation from four, so the prescribed measurements admit a disk below that ceiling. The infimum four is therefore not attained. If positive second-diagonal budget at four is supplied, it is attained: split off the unit cross residue at four, leaving $6/\prod_{i=1}^4(z+i)$, realized by O. This example distinguishes a spectral infimum from an allowable largest rate.

## Appendix AT. Replacing shared terminal wiring when the contact displacements span an affine plane

Let $r,b,C,\Lambda,h$ have the meanings in E and AR, $Y$ be the admissible set in AM, and $G_A$ the graph of negative off-diagonals of the constant coefficient $A$. For $y\in Y$ put $U_y=\{t:y^{\mathsf T}C_t>0\}$. Assume $r=b$. For each nonempty clique $T$ of $G_A$ for which some $U_y$ contains $T$, test
\[
 \operatorname{affdim}\big(\{(e_t,0):t\in T\}\ \cup\
              \{(0,y):y\in Y,\ T\subseteq U_y\}\big)\le2 .       \tag{AT.1}
\]
Then there is a terminating decision and algebraic synthesis for the full prescribed disk response. The hypothesis concerns only the measured coefficients and permits arbitrary massless wiring in the witness. To test it, seek four affinely independent members of the displayed semialgebraic set. This is finite real algebraic feasibility for each of finitely many terminal subsets.

For example (AT.1) always passes at $r=b$ if $A$ is diagonal and the graph of positive off-diagonals of $C^{\mathsf T}C$ is a matching, allowing isolated terminals. Each possible $y$ occurs with positive weight in an identity decomposition (AM), so $U_y$ is a clique of the latter graph by nonnegativity. If it contains $t$, it lies in $S$ consisting of $t$ and its possible partner. The space of $y$ with couplings supported on $S$ has dimension at most two by injectivity of $C^{\mathsf T}$. Intersecting with $h^{\mathsf T}y=1$ gives at most an affine line. Adding $(e_t,0)$ to these contact rows raises their affine dimension by at most one. No clique of $G_A$ has two vertices.

**A planar force replacement.** Fix a disk realization with at least three terminals placed on a strictly convex polygon. Write the full displacement row as
\[
           R_X(z)=a^{\mathsf T}+y^{\mathsf T}(zI+\Lambda)^{-1}C,
           \qquad X=(a,y).
\]
The terminal and positive interior rows have coefficients $(e_t,0)$ and $(0,y_i)$, respectively. Their massless neighbors satisfy the spring harmonic equations in these same coefficients by linearity and uniqueness of the Dirichlet extension. Place each vertex at $p_X=R_X(0)\Xi$, where the rows of $\Xi$ are the polygon vertices. These are static harmonic positions. The graph retains its original topological embedding even where these positions coincide.

Consider a massless interior vertex $v$ and suppose that on the coefficients of $v$ and its neighbors, $X$ is an affine function of $p_X$. There is a finite disk replacement eliminating $v$ and preserving the full force equations under every terminal drive. It may identify two neighbors whose full coefficients agree. First combine parallel springs and omit zero-force spokes to neighbors with $p_i=p_v$. On the remaining star write $q_i=p_i-p_v$, let $k_i>0$ be its stiffnesses and use $\sum_i k_i q_i=0$. It suffices to reproduce the vector force $k_i q_i$ at each neighbor, summing forces at any identified neighbors. Affine dependence then reproduces its spring force at every $z$.

When the $q_i$ span a line, take signed coordinates $x_i$ on that line about $v$. Among the cyclically ordered neighbors with residual loads $k_i x_i$ choose two consecutive ones with opposite signs. Transfer the smaller absolute load $d$ between them by a spring of stiffness $d/|x_i-x_j|$. At least one residual vanishes. The residuals sum to zero, so iteration ends with every load exhausted. These chords are noncrossing since each joins consecutive remaining neighbors. The empty star needs no springs.

When the $q_i$ span the plane, their rays are weakly cyclically ordered in the incident order, up to reversal. Here is a justification that also applies to a graph with cuts. Include a rim through the terminals, then extend the given embedded simple graph to a simple triangulation of the disk, retaining the original edges. For instance, in each nontriangular face put a cycle with a distinct new vertex for every corner occurrence of its boundary walk. Triangulate the collar one boundary edge and one corner at a time, and cone the inner cycle to a new face vertex. A face with repeated vertices is handled by its distinct occurrences; a bridge appears twice with opposite orientation. In a connected simple graph containing the rim each such nontriangular walk has length at least four. Cone the outer rim on the sphere. This is a simple sphere triangulation and is 3-connected. The disk triangulation is internally 3-connected, or equivalently its interior has no one- or two-vertex cut from the rim; the argument of C.3.2 gives an embedded harmonic drawing. Put stiffness $\delta>0$ on new springs and leave old ones fixed. Eliminating the new vertices adds $\delta$ times a fixed positive semidefinite form on old vertices, by homogeneity. The old interior Dirichlet matrix is nonsingular, so old positions converge to their original values as $\delta\downarrow0$. Cyclic order of nonzero limiting rays follows from the embedded drawings. The same proof can be applied to each new graph after a replacement.

If consecutive rays coincide with lengths $0<s<t$, replace the farther spoke of stiffness $k$ by a spring $kt/(t-s)$ between the two neighbors and increase the nearer spoke stiffness by $kt/s$. Forces at both neighbors and at the center agree. For equal lengths identify the two neighbors along a new arc between the consecutive spokes and sum their stiffnesses. Their full coefficients agree. The arc and contraction can be drawn in the sector between the spokes. Distinct terminals cannot be identified, since their positions differ. Both operations reduce the spoke count. Recheck the one-dimensional case after each reduction.

For distinct remaining rays spanning the plane, every successive angular gap is strictly less than $\pi$: otherwise positive balance forces every vector onto a line. Choose the positive orientation and put $l_i=1/\det(q_i,q_{i+1})$ cyclically. There is a real $d_i$ with
\[
         l_{i-1}(q_i-q_{i-1})+l_i(q_i-q_{i+1})=d_i q_i,
\]
because the determinant with $q_i$ vanishes. Taking dot products with $q_i$ and summing gives $\sum_i d_i\|q_i\|^2=\sum_i l_i\|q_i-q_{i+1}\|^2>0$. Put $\tau=\min_{d_i>0} k_i/d_i$. Add rim springs $\tau l_i$ and keep spokes of stiffness $k_i-\tau d_i>0$, omitting those of stiffness zero. The equations give the old forces at each neighbor; their sum gives balance at the center. The remaining spoke count strictly decreases. Successive rims can be drawn on the center side of earlier rims in a thin neighborhood of the original star, joining the remaining neighbors in their inherited order. Thus iteration ends and uses no additional vertices. Coincident-neighbor contractions sum all incident force equations and point masses. In particular the prescribed displacements still solve the new system for every positive $z$. Detached pieces can be discarded. The terminal forces agree, and static rank $n-1$ ensures terminal connectivity.

**Applying the replacement.** Separate terminal masses and direct terminal springs, and work with each connected component after deleting the terminals, with its attachment terminals restored. A component without positive masses has an ordinary circular planar static replacement with at most $\binom n2$ springs. In a component with positive masses, every connected region $H$ of massless interior vertices that touches a terminal also has a positive mass contact. Its terminal contact set $T$ is a clique of $G_A$, and every positive contact sees every member of $T$ in its reduced terminal coupling. Both statements follow by strict inverse positivity on the connected Dirichlet block of $H$ when massless vertices are eliminated. Its contact coefficients therefore satisfy (AT.1). Every coefficient inside $H$ is a convex combination of these contacts by the static Dirichlet equations. In fact every contact has strictly positive harmonic weight at every interior vertex of $H$.

For a component with at least three attachments, choose their convex polygon and use its harmonic positions throughout. With only the local terminal columns needed, the full coefficient space still maps affinely to these positions. On the contact affine span of each such $H$, the static position map is either injective or has image of dimension at most one. In the injective case the planar force replacement applies successively to vertices of $H$. The surviving coefficients and their static positions do not change. Any new spring between massless sites has both ends in the old region. Contractions involving equal contact coefficients may identify positive sites; their union remains positive. An interior coefficient of this mixed region cannot equal either a terminal or a positive site's coefficient: it has a constant term of total weight strictly between zero and one. A terminal and a positive site also have distinct constant terms. Thus these operations cannot join two massless regions through an intervening mark. New contacts of surviving parts of $H$ are among its old contacts or their identifications. This suffices for iteration, including a split of $H$. Every remaining region touching a terminal has all its contact positions on a line or at one point (a surviving subset of an originally degenerate region). Terminal-free massless regions require no hypothesis.

Apply the static core and record construction C.3 with these attachment terminals fixed. A nonterminal retained core vertex has at least three distinct incident core edges, whose directions span the plane by the harmonic embedding and positive balance. Every incident core edge has an original incident spring in its direction: use the two-sided record property and (C.11) on a path from the vertex to the opposite endpoint in that record. Vertex records contribute only its own position. Consequently no retained interior massless vertex lies in a terminal-touching massless region: all of its incident original neighbors would then have positions on that region's line. In particular there is no path from a terminal to a retained massless vertex using only massless interior vertices, including the last vertex.

Keep retained point masses. Replace each vertex record by a one-gate collection of private positive mass leaves (Section 9.5). Each edge record has distinct static attachment rows by C.3, so AR bounds its proper dimension by $r-b+2=2$. Use its static spring, C's one-rate positive stars for two ports, or D's two-rate construction, as appropriate. These replacements have positive masses at every new interior vertex. The only possible spring directly joining the endpoints has the stiffness given by the negative off-diagonal of the local constant coefficient: after eliminating exclusively massless vertices, all positive sites contribute only strictly proper terms. A terminal and a retained interior massless vertex have zero such pair stiffness by the preceding path exclusion. Thus the resulting component has no interior massless vertex adjacent to a terminal. Artificial terminal rim stiffness, if used in a record, is a direct terminal term and is set aside when realizing its physical part. The replacements fit in the original record sectors.

The full-row-rank condition persists for this individual component. Indeed its proper dimension equals the dimension of the span of its original positive displacement rows as rational rows over constant real scalars. These correspond injectively to their coefficient vectors $y_i$ by minimality. Their leading $1/z$ coefficients $y_i^{\mathsf T}C$ have the same span dimension because $r=b$. All columns outside the component's attachments vanish. In local mass coordinates these leading rows are the reduced terminal coupling rows divided by positive masses, so their span dimension equals its local coupling rank. The argument also holds for components with only one or two attachments, where it immediately bounds the local proper dimension by the attachment count. Such components already have bounded positive replacements by the one-port or two-port constructions. If the replacement splits an original component at its terminals, AR.1 still applies to the whole original component response, which has full local coupling rank and now has a direct-access witness.

Apply the bound of AR.1 to each dynamic component with its own port order. In all cases $k=n+2n+3\binom n2$ gives a uniform per-term bound, for example
\[
                  H= n+(s+2)n(n+1)\left[1+\binom{k}{2}^{2}\right].
\]
This deliberately allows AR.1's entire local component count; it also dominates the static bound. Section 9.2 selects at most $(s+2)n(n+1)/2$ original terms, including direct pair springs, and positive rescaling preserves their realizations. Each replacement with the term's inherited port order fits its own tree neighborhood as in C.6. Thus $n+H(s+2)n(n+1)/2$ is a computable total vertex bound. Fixed-graph enumeration and real algebraic sampling (Section 7) finish the decision and return all requested component values whenever (AT.1) and $r=b$ hold.


**A family with genuinely shared wiring and $2m$ distinct poles.** Use $m\ge2$ consecutive pairs of boundary terminals. In pair $j$, let its terminals each have one spring of stiffness 7 to a separate massless vertex. Join the first such vertex to unit masses $x_j,y_j$ with stiffnesses $7/2,7/4$ and the second with these stiffnesses reversed. Join the $x_j$ in order by a unit-spring path. The two massless vertices and the two masses form a four-cycle in each pair disk. Its two terminal leaves and $x_j$ are accessible from its outer face, so the path can connect the pair disks in their order. Eliminating each massless vertex gives terminal couplings $2,1$ in the specified order and an inter-mass stiffness $1/2$. Thus $A=3I$ and the normalized input $B$ consists of invertible blocks with rows $(2,1),(1,2)$ in their own pair. In the state order listing the $x$'s first, the stiffness is
\[
 K=3I+\begin{pmatrix}I+L&-I\\-I&I\end{pmatrix},
\]
where $L$ is the $m$-vertex path Laplacian. The path Laplacian has simple spectrum by its tridiagonal recurrence. For each eigenvalue $u$ of $L$, the two shifts from 3 solve $v^2-(2+u)v+u=0$. They are distinct; $v=1$ is never a root and $v$ determines $u$. All $2m$ eigenvalues of $K$ are therefore distinct and visible since $B$ is invertible. Its leading off-diagonal support is precisely the matching. Moreover $Y$ is infinite. Rotate the two orthonormal physical coordinate rows of one pair by a sufficiently small angle. Their zero-power couplings stay positive on their own pair and vanish elsewhere. At positive inverse powers all inequalities of (E.8) were strict since $K$ is irreducible and every terminal column is nonzero. Normalize each rotated row by its positive $h$-pairing and use the square of that pairing as its Gram weight; the unchanged other rows complete the identity. Thus a continuum of directions passes AM's tests even in this elementary shared-wiring family.

Permuting terminal labels so that two of these pairs alternate gives a rejected full input, keeping every eigenvalue and both ranks fixed. Each positive leading pair forces a positive mass seeing both ports. From that mass to the two ports take its two direct or massless-only access paths. Their interiors cannot meet because $A$ is diagonal; otherwise a massless-only path connects different terminals. Such access paths for the two different pairs cannot meet at a massless vertex for the same reason, nor at a positive vertex since no site sees terminals of both pairs. The resulting two disjoint arcs join alternating terminals, impossible in the disk.

## Appendix AU. Bounding the harmonic core by the lengths of massless paths

Fix an integer $d\ge0$. Among inputs with $r-b\le1$ there is a terminating decision for existence of a disk in which each simple path consisting entirely of massless interior vertices uses at most $d$ vertices. This includes all-positive interiors ($d=0$), arbitrarily large stars of massless vertices ($d=3$), and arbitrary cut vertices and separating pairs. The conclusion bounds the size of an equivalent witness satisfying the same path condition.

For $n=2$ the proper dimension is at most three and C, D and AH give bounded positive replacements. For $n\ge3$ form the harmonic core of C.3 for the whole graph on its $n$ terminals. Let $s$ be the number of distinct poles and put
\[
 L=(3s+3)(d+1),\qquad t=L+2\binom L3+1,\qquad
 N=n+\binom n3 L\,L!\,(t-1)^L .
\]
There are at most $N$ retained vertices. To see this, choose an interior retained vertex $v$ and two consecutive distinct core neighbors $a,b$ on a common face at $v$. The core with its terminal rim is 2-connected, and every interior core vertex has degree at least three. There are three disjoint paths in the core linking $S=\{a,v,b\}$ to three distinct terminals. In the vertex Menger test a cut of size at most two leaves some vertex of $S$ and every surviving component contains a terminal by the defining core reduction. Trim paths at their first terminal; they now avoid the auxiliary rim edges. A path ending at a member of $S$ that is a terminal is trivial. Replace traversed edges by paths in their original records. This gives a disjoint linkage in the physical graph.

The triple $S$ can be made cofacial for the determinant sign argument of M.1 in an embedding of that same physical graph. Each two-gate record has its endpoints on a common face when considered separately: a path between them outside its interior exists along the rest of a core cycle, including rim edges if needed. Each one-gate record fits in a sector at its attachment. Start from the embedded core and expand the edge records in thin pairwise disjoint strips, attaching the one-gate records in small vertex sectors. A record in a strip is a two-port disk with its endpoints accessible from either side of the strip along its perimeter. Thus a small circle in the chosen core face can still be joined by disjoint face arcs to $a,v,b$; leave their sectors for these arcs when placing the one-gate records. Boundary edge records can be put on the inside of the auxiliary rim, with the auxiliary direct arc on the perimeter. Dropping the auxiliary arcs gives the required arcs in the physical disk.

Take $J$ to be the terminal ends of the linkage. In the minor $\det U_{S,J}(z)$ of the physical displacement matrix, all three-path families have the same sign by the annulus argument in M.1. The leading order at infinity counts the least number of positive interior masses in such a family, and is at most $3s$ by its denominator. Choose a minimizing family. On a path with $j$ positive interior vertices there are at most $j+1$ massless runs, of length at most $d$ each. Thus the family uses at most $L$ vertices. Project its three paths back onto the core. A simple path between retained vertices can traverse a record only between its two distinct gates, and projecting does not increase lengths or identify different retained vertices. These projected paths are disjoint. Extend the paths to $a,b$ by their respective core edges to $v$. Each resulting triple is a three-fan in the core with at most $L$ vertices. The sunflower and $K_{3,3}$ minor argument of M.2, applied to this simple planar core, gives exactly $N$ as above.

Replace one-gate records by private positive leaves. Their local proper dimension is at most $r$ by the constant row-span argument in AR. Every two-gate record has distinct static attachment rows and proper dimension at most $r-b+2\le3$ by AR. Its bounded replacement has at most 24 interior vertices, all positive, by C, D and AH. Static records use only their effective spring when they have two gates. As in AT, any direct edge of a replacement between two retained massless vertices requires an original path through that edge record with exclusively massless interiors. A simple massless path in the resulting graph lies entirely among retained vertices. Lift each of its edges along such an original path in its own record. Distinct records have disjoint interiors, so the lifted path is simple and has at least as many vertices. The condition on $d$ is preserved. There are fewer than $3N$ core edges and at most $N$ vertex records. Thus $(r+73)N$ vertices suffice. Search the resulting finite list, checking the path condition on the assigned zero-mass vertices and imposing the response identities of Section 7.

There is also an input-only application at $r-b\le1$. Require (AT.1) for every nonempty qualifying $T$, and in addition require $\operatorname{affdim}Y\le2$. The latter holds automatically at $r\le3$, since $h^{\mathsf T}y=1$. These tests decide the full Q18 problem on this subclass. For a dynamic terminal-deleted component, apply the force replacement of AT to *all* massless regions on whose contact spans the position map is injective, including regions with no terminal contacts. A terminal-free region has only positive contacts, with coefficients in $(0,Y)$, so its contact span also has dimension at most two. Here an interior massless vertex can agree with a positive contact. If equality prompts a contraction the resulting vertex is positive. Any remaining massless neighbors of the contracted massless vertex were in the same region, and the resulting positive contact has the same coefficient. Identifications of two massless neighbors act within their common region. These operations cannot join unrelated massless regions or enlarge their contact affine spans. The other regions have collinear static positions and none contains a retained interior core vertex. Consequently every retained interior vertex after this stage is positive. Replacing the records as above gives an all-positive realization of the dynamic component.

For applying AU locally, its proper dimension minus coupling rank is at most the global $r-b$: on the span of its original positive displacement coefficients this difference is exactly the nullity of $y\mapsto y^{\mathsf T}C$, by the local row argument in AT. A component with only one or two attachments therefore already has proper dimension at most three and bounded positive synthesis. For larger attachment sets AU with $d=0$ bounds the all-positive replacement. Purely static components use the usual circular planar bounds. The additive term selection and simultaneous embedding in AT complete a bounded search for the unrestricted input. For example, a uniform total bound is $n+(s+2)n(n+1)[(r+73)N+1+\binom n2]/2$ with $N$ evaluated at $d=0$ and $n\ge3$.

As another consequence, X first gives a disk with $d\le7$ whenever a realizing disk has at most four marks incident to each massless region. Indeed each of its replaced regions has at most six springs, and different regions meet only at marks. AU at $r-b\le1$ then guarantees bounded synthesis of the response despite an arbitrary initial number of positive masses. This implication bounds a witness for Q18; the second replacement was proved to preserve the path condition.


**A sharper contact test from the second moment.** The affine-dimension hypotheses of AT and AU may be tested on possible groups of simultaneous contacts. Call a pair of distinct terminal labels $i,j$ forbidden for two adjacent sites if
\[
         (C^{\mathsf T}C)_{ij}=(C^{\mathsf T}\Lambda C)_{ij}=0 .
\]
No two positive contacts of one massless region can carry respective labels $i,j$ of such a pair. Indeed their effective inter-mass spring after eliminating that region is strictly positive. In the normalized physical realization $B^{\mathsf T}B=C^{\mathsf T}C$ forces columns $i,j$ to have disjoint support by nonnegativity. Then $(B^{\mathsf T}KB)_{ij}$ is a sum of nonpositive terms, with a strictly negative term from those adjacent sites. This contradicts its equality to the measured second expression. This rule also allows an elementary refinement of the geometric test: for a given qualifying $T$ use the same candidate points as in (AT.1), but seek four affinely independent points for which no two distinct positive points carry respective labels of a forbidden pair. Reject the *hypothesis* only if such a quadruple exists. For the AU terminal-free test use four points from $(0,Y)$ with the same pairwise constraint. Every genuine set of simultaneous contacts of affine dimension greater than two supplies such a quadruple, so all the conclusions still follow. The computation uses just four variable points, even for a region with arbitrarily many contacts.

### AU.1. A diagonal leading moment and a triangle-free second-moment graph

Let $C^{\mathsf T}C$ be diagonal, and draw the graph $J$ with edge $ij$ for each strictly negative off-diagonal of $C^{\mathsf T}\Lambda C$. A positive off-diagonal rejects, since the physical terminal columns have disjoint supports and $K$ has nonpositive off-diagonals. If $J$ is triangle-free and $r-b\le1$, the full prescribed disk response is decidable, for arbitrary $A$, terminal count and number of visible poles.

In fact each $U_y$ is empty or a singleton by the identity Gram decomposition and the diagonal leading moment. For a set $S$ of labels, the space of $y$ with couplings zero outside $S$ has dimension at most $r-b+|S|$: the map to all couplings has nullity $r-b$, and its image restricted to those columns has dimension at most $|S|$. Normalization by $h^{\mathsf T}y=1$ reduces this dimension by one whenever the normalized set is nonempty. A terminal-touching mixed region therefore has only one terminal contact $t$, and its positive contacts lie on an affine line in the space for $S=\{t\}$. For a terminal-free region the nonempty support labels of its positive contacts form a clique in $J$ by the second-moment argument. Thus all contacts, including those with empty support, lie in the normalized space for at most two labels. It has affine dimension at most two. These arguments apply equally to quadruples in the refined tests. AU gives the result. When $r=b$, AT alone settles diagonal leading moment inputs even without a condition on $J$, by the singleton argument.

**A circular-order obstruction independent of $r-b$.** At diagonal leading moment, two alternating edges $ij,kl$ of $J$ force their four labels to span a complete graph in $J$. A strict off-diagonal arises from an actual reduced spring between two sites seeing the respective terminals. Join each of those sites to its terminal by a direct or massless-only access path, and the sites to one another by a direct or massless-only inter-site path. If a massless region supplies the middle path, it cannot touch a terminal, since all its positive contacts would then see that terminal, whereas these two see distinct singletons. A massless region on an access path, in contrast, touches its terminal, and all its positive contacts see only that terminal. These facts make the three pieces into a simple terminal-to-terminal arc on choosing simple segments. Arcs for alternating disjoint label pairs must intersect, and they have no common terminal or positive site. Their intersection cannot be in an access region: it could belong neither to the other arc's middle nor to an access region of its different labels. Thus their middle segments share a massless region. All four endpoint masses contact that region, giving all six strictly negative off-diagonals. In particular for triangle-free $J$, an alternating pair rejects before any search. This obstruction also applies with additional constant terminal springs or static components.

For a rational test with $n=m\ge4$ ports, take unit masses $x_1,\ldots,x_{m+1}$. Join $x_1,\ldots,x_m$ successively by unit springs and join each port $j<m$ to $x_j$ by a unit spring. Join port $m$ by a spring of stiffness 4 to a massless vertex, and join that vertex by two springs of stiffness 2 to $x_m,x_{m+1}$. Draw the path along the terminals in their order and the last three springs in the last terminal sector. Eliminating the massless vertex gives a terminal coupling column $e_m+e_{m+1}$ and last path stiffness $1/2$. The other columns are $e_1,\ldots,e_{m-1}$. Thus $b=m$, the leading moment is diagonal, and $J$ is the path $1,\ldots,m$. The normalized stiffness is irreducible tridiagonal. Its successive powers on $e_1$ span the entire state space, by the nonzero new coordinate at each step. Consequently $r=m+1$, and the simple tridiagonal spectrum gives $m+1$ distinct visible rates. Every proper cross entry is nonzero by strict inverse positivity. Permuting the terminal order to $1,3,2,4,5,\ldots,m$ leaves these algebraic properties intact but makes the edges $12,34$ alternate. The permuted input has no disk witness of any size.

## Appendix AV. The complete first two proper moments at diagonal leading moment

Write the proper part as $F(z)=D z+A-W(z)=G/z-S/z^2+O(z^{-3})$. Suppose $G$ is diagonal. Let $I_+=\{t:G_{tt}>0\}$. For a symmetric $S$ define $L_S$ to have off-diagonals $S_{ij}$ and diagonal entries chosen for zero row sums. Then $G,S$ extend to a connected scalar disk with the prescribed port order, allowing the rest of $W$ to be chosen, exactly when

1. $G\ge0$ and all rows and columns of $S$ outside $I_+$ vanish;
2. $S_{I_+,I_+}$ is positive definite (vacuous for the empty set);
3. $L_S$ is a circular planar static response, allowing disconnected port groups.

These conditions decide the two-moment projection for arbitrary ranks. In particular **every circular minor inequality for $L_S$ is necessary on a full Q18 input**, independently of $A$ and the higher moments. The positive definiteness concerns the supplied diagonal of $S$, whereas the static test uses its row-sum completion. The static test on possibly disconnected data is the usual circular-minor test, or componentwise synthesis in compatible order. Equivalently one can use finite circular planar graph enumeration for the static response including disconnected networks. Each connected component has the static bound in C.5 and can be replaced in its tree neighborhood.

**Necessity.** In physical mass-normalized coordinates $G=B^{\mathsf T}B$ and $S=B^{\mathsf T}KB$, with $B\ge0$ and $K\succ0$. Thus positive columns are independent with disjoint supports, proving the first two conditions. Call a positive-mass site visible here if it has a nonzero row of $B$; each such site sees a unique label $i$. At each positive site $p$ of mass $m_p$ set $f_p=B_{pi}/\sqrt{m_p}$ for its label, or set $f_p=0$ if it has no label. Write $c_{pq}$ for the effective inter-site springs after all massless eliminations. For distinct labels,
\[
             -S_{ij}=\sum_{p\text{ seeing }i,\ q\text{ seeing }j}
                              f_p c_{pq} f_q .                     \tag{AV.1}
\]
To realize these sums in a static disk, retain the original embedding. A massless region touching a terminal and a positive site touches just one terminal; every positive contact sees that same label. Such regions and direct terminal-to-mass springs supply connected access to each visible site's own terminal, and have no contribution to (AV.1). These access subgraphs are disjoint for distinct labels. A purely static region reaching only terminals, or a direct terminal spring, can be set aside.

In each terminal-free massless region extend the values $f$ on its positive contacts harmonically to its interior. Change each stiffness $k_{uv}$ of the region to $k_{uv}f_u f_v$, omitting zero values. Its effective pair stiffness on contacts $p,q$ becomes $f_p c_{pq}^{\rm region}f_q$. To verify this, first suppose some contact has positive value. The interior values are then strictly positive. For the original region Laplacian $L$ and $E=\operatorname{diag} f$, its new Laplacian agrees with $ELE$ off the diagonal and on every interior diagonal by harmonicity. Its interior Schur complement therefore agrees off the diagonal with the old Schur complement scaled by its two endpoint factors. This calculation permits zero contact values, since only the interior diagonal factors are inverted. A region with all contact values zero contributes nothing. Apply the same product scaling to direct inter-mass springs. All wiring used in these operations is disjoint from the interiors of the terminal access subgraphs. Contract a tree in each access subgraph joining the visible sites to their terminal, discarding the other access edges. This is a planar contraction fixing distinct boundary labels; after contraction there are no other marked sites with nonzero incident scaled springs. Eliminating the surviving massless sites now yields exactly (AV.1) on every distinct pair of terminals. Row sums vanish, hence the resulting static response is $L_S$.

**Sufficiency and algebraic construction.** If $I_+$ is empty, a static terminal path works. Otherwise work on its active labels, put $B_0=\operatorname{diag}(\sqrt{G_{ii}})$, $K_0=B_0^{-1}S_{I_+,I_+}B_0^{-1}$ and $h_0=K_0^{-1}B_0\mathbf1$. The static condition gives nonpositive off-diagonals in $K_0$, so $h_0$ is strictly positive by the shifted inverse series and the strictly positive drive. Take a static disk for $L_S$, dropping isolated inactive labels. At its active marks set $f_i=(h_0)_i/(B_0)_{ii}$, and use the same harmonic extension and product scaling. The effective pair spring on $i,j$ is now $-(h_0)_i(K_0)_{ij}(h_0)_j$. Put a mass $(h_0)_i^2$ at each such mark, move it slightly inside the disk, and join it by one spring $(h_0)_i(B_0)_{ii}$ to its original boundary terminal. The pendant arcs fit in distinct boundary collars. The identity $K_0h_0=B_0\mathbf1$ supplies exactly the diagonal balance for the desired normalized stiffness. Thus the proper response is $B_0^{\mathsf T}(zI+K_0)^{-1}B_0$ on the active labels and zero elsewhere, giving the two supplied moments. Direct springs in a boundary collar may connect components and inactive terminals; only the free constant term changes. All operations preserve algebraicity, starting with the algebraic static synthesis. In particular the two-moment projection always attains the fewest possible positive masses, $|I_+|=\operatorname{rank}G$.

For a numerical distinction from the support test, take four active labels with $G=I$, $S_{ii}=10$, and put $-S_{ij}=1$ on the four boundary sides and 2 on both diagonals. The symmetric matrix $S$ is strictly diagonally dominant and positive definite. Its support is complete, but the circular minor on rows $1,2$ and columns $4,3$ is $1-4<0$. No full disk input can have these two moments, even if all further coefficients and the constant term are free. Reducing both diagonal-pair weights to one yields a circular planar $L_S$ (four spokes of stiffness 4), so it has the stated algebraic disk completion.

### AV.1. Exact minimum-mass synthesis for the full input at $r=b$

Continue to assume $G$ diagonal, and now prescribe all of $W$, with $r=b$. Whenever a disk exists it has one with **exactly $b$ positive interior masses**. There is an exact additional static embedding test for the prescribed constant term. This improves the size guarantee from AT on this class.

Apply the elementary spectral, static rank and sign tests. Compute $K_0,B_0$ as in AV and use its three conditions. The full proper part on the active labels must equal $B_0^{\mathsf T}(zI+K_0)^{-1}B_0$. Indeed the normalized active columns of the minimal $C$ form an orthonormal basis when $r=b$, and the matrix of $\Lambda$ in that basis is exactly $K_0$. Entries at the other labels vanish. Let the groups be the connected components of the off-diagonal graph of $K_0$ on active labels, allowing singletons. For each group install a formal star from a new hub to its labels. Test whether the stars admit a simultaneous disk embedding with a static network of response $L_A$, the row-sum-zero matrix with off-diagonals $A_{ij}$. The static network and the stars may meet only at boundary terminals. Star edges are topological constraints and carry no stiffness in the test.

For necessity, every original positive site has nonzero coupling because $C$ has full row rank. It sees just one label $i$, and its normalized $y$ is uniquely determined by that label: the linear space with coupling supported on $i$ has dimension one and $h^{\mathsf T}y=1$. Hence all sites seeing $i$ have the same full displacement row, irrespective of their terminal-deleted component. The positive entries of this row at any $z>0$ are exactly that component's attachment labels, by the strict inverse sign on the connected Dirichlet block. Every attachment in a component with positive masses sees some positive site there (follow a path to the first such site). Thus two dynamic components with a common label have exactly the same attachment set. The effective inter-mass graph of one such component is connected, since massless-only path segments between positive sites become positive springs. Its quotient on singleton labels connects its attachment set by edges of $J$, and every edge of $J$ is supplied by a component by (AV.1). Hence the distinct attachment sets are precisely the groups. Choose one original component per group and a tree inside it with its attachment terminals as leaves. Inside a thin neighborhood of each tree draw its formal star. Every negative constant off-diagonal arises from a direct terminal spring or a purely static component: a mixed massless region reaching two terminals would have a positive contact seeing both. These static pieces yield $L_A$ and are disjoint from the chosen trees except at terminals. This proves necessity of the simultaneous test.

The test terminates. Decompose the static network at its terminals into pure components and direct pair springs. Section 9.2's static conic argument needs at most $q=\binom n2$ terms to reproduce $L_A$. Each retained term fits its own tree neighborhood and has a circular planar replacement requiring at most $q$ springs. The neighborhoods can avoid all formal stars. Thus enumeration needs at most $q^2$ static springs plus the prescribed star edges, with positive-stiffness feasibility for the static terms only. Include disconnected static graphs and isolated terminals; a zero static matrix needs no springs.

For sufficiency, AV's static synthesis for $L_S$ restricts to each group in its own terminal order: no component of a resistor network can connect labels in different Laplacian blocks. Place the AV mass construction for each group inside its star neighborhood, keeping its terminal attachments. A singleton is just a pendant mass and spring. The static terms in the tested embedding supply the prescribed constant off-diagonals. The dynamic construction has constant diagonal $B_0 h_0$ in vector notation, exactly $F(0)\mathbf1$, and zero constant off-diagonals. Since $W(0)\mathbf1=0$ the combined constant diagonal is also the prescribed one. Add the measured terminal masses. Static rank $n-1$ gives connectivity after omitting any unused isolated auxiliary vertices. The $b$ constructed positive masses attain the spectral lower bound $r$.

For general $r$ with diagonal $G$, the same separation of the purely static terms gives a direct necessary test on the **whole rational function**: $W(z)-L_A$ is realized by the dynamic components, with terminal masses retained and possibly disconnected port groups. Every circular minor of this function therefore satisfies the sign and derivative conclusions of K (the determinant proof permits disconnected components meeting terminals). At order $z^{-2}$ this gives AV's static minor inequalities for $L_S$ directly. More generally the subtraction is necessary whenever $A_{ij}<0$ implies $G_{ij}=0$ for distinct labels. Indeed a massless region in a dynamic component contributing that constant pair would have a positive contact seeing both labels, forcing $G_{ij}>0$. This proves the subtraction test without requiring a full-rank or diagonal leading moment in that case.

## Appendix AW. Exact projection onto the first off-diagonal interaction at any order $k\ge2$

Fix the terminal order, an integer $k\ge2$, and real algebraic numbers $c_{ij}=c_{ji}$ for distinct labels. Prescribe just
\[
                    F_{ij}(z)=c_{ij}z^{-k}+O(z^{-k-1})
                        \qquad (i\ne j,\ z\to+\infty).
\]
Here $F=Dz+A-W$ is the proper part. The diagonals, higher coefficients and polynomial part may be chosen. The following are terminating, necessary and sufficient tests for a disk completion. They are necessary tests on fully prescribed Q18 inputs regardless of the constant coefficient.

* For even $k$, the Laplacian with pair weights $c_{ij}$ must be a circular planar static response, allowing disconnected groups.
* For odd $k$, there must exist nonnegative rows $w_p=(w_{pi})_{i=1}^n$ with $c_{ij}=\sum_p w_{pi}w_{pj}$ for all $i\ne j$, such that the bipartite graph joining each center $p$ to its positive labels embeds in the disk with the specified terminal order. At most $\binom n2$ centers suffice.

There is no prescribed diagonal in this Gram condition. The finite test enumerates center supports and their joint disk embeddings and solves the algebraic constraints on the positive entries. The even test is ordinary circular planar synthesis. In both constructions additional direct terminal springs along a boundary collar can enforce connectivity without changing the proper coefficients.

**Even orders.** Since $k\ge2$, the leading Gram is diagonal. By AV.1 the purely static terms with off-diagonals $A_{ij}$ may be set aside in every realizing graph. In the remaining graph the off-diagonals of the response have leading term $-c_{ij}z^{-k}$, including zero coefficients. The circular minor on disjoint $h$-tuples has the required sign by K. Multiply by $z^{kh}$ and let $z\to+\infty$. The resulting sign conditions are exactly the static circular minors of the proposed Laplacian; CIM gives necessity. The argument in fact gives this necessary condition at odd orders too.

Conversely take a static disk with this Laplacian and $k=2d$. Put a unit mass at each of its labelled marks, move the marks just inside the disk, and attach each port to its corresponding mass by a path containing $d$ unit springs and $d$ unit masses in total, including that mark. Use separate collars for the paths. After massless elimination the different labelled mass paths interact by the reduced springs of weights $c_{ij}$ between their inner ends. In the mass-normalized resolvent expansion, an off-diagonal coefficient of order $a$ is $(B^{\mathsf T}(-K)^{a-1}B)_{ij}$. To cross between distinct labels requires at least $2d$ mass occurrences, counting both endpoint-coupled sites. At that length the only contribution is a single crossing edge between the inner ends, with all other factors equal to one, giving exactly $c_{ij}$. If the edge is absent there is no such contribution. This proves sufficiency, including $d=1$ where the two ends are themselves coupled to the ports.

**Odd orders.** Put $k=2d+1$, $d\ge1$. In the mass-normalized graph let $a_i(p)$ be the minimum number of positive sites on an access path from terminal $i$ to positive site $p$, counting $p$, using the reduced terminal couplings and inter-mass springs without any other terminal. Set it to infinity in the absence of a path. The minimum number of positive sites on a reduced path between distinct terminals is at least $2d+1$. Indeed its first resolvent coefficient at that number of sites is a sum of strictly positive shortest-walk products; diagonal steps and repeated-site walks cannot occur at the shortest length.

Consider balls consisting of the positive sites with $a_i(p)\le d$. Balls of distinct labels are disjoint and no reduced inter-mass edge joins them, since either event yields a shorter terminal-to-terminal path. In the original physical disk form a connected subgraph for each label from its terminal and ball, including all massless regions incident to its ball or to its terminal and the access edges needed to connect them. First set aside purely static components and direct terminal pair springs as in AV.1. Two of these subgraphs cannot share a massless region. A region incident to both balls would supply a reduced inter-mass edge between them, a region incident to a terminal and a foreign ball would place that contact in both balls, and a mixed region cannot touch two terminals at diagonal leading moment. They cannot share a positive site or a terminal either. Connectivity follows by lifting shortest paths to the physical graph, using only sites in the respective ball. If the ball is empty its terminal may stand alone.

The order-$2d+1$ coefficient is the inner product of the two columns of $(-K)^d B$ for the chosen labels. A site's contribution to both can be nonzero only if $a_i(p),a_j(p)\le d+1$. Concatenating paths to that site gives a walk with at most $a_i(p)+a_j(p)-1$ positive occurrences; shortening it preserves a path through the positive graph. Therefore both distances must equal $d+1$. At this first reaching step the entry of $(-K)^dB$ there is strictly positive, being a sum of shortest-walk products. Set $w_{pi}$ equal to that entry when $a_i(p)=d+1$, and zero otherwise. The off-diagonal coefficients are exactly the pair sums in the criterion. Discard rows supported at fewer than two labels. Each remaining center $p$ is outside *every* ball by the same distance argument. For each of its positive labels it is adjacent to the corresponding connected subgraph in the physical graph: the last reduced edge of a shortest access path is direct or lifted through a massless region incident to the ball. Contract the disjoint subgraphs to their terminal labels, retaining these incidences. This yields the required disk embedding of the stars. Finally conic Carathéodory on the off-diagonal pair lists discards all but $\binom n2$ rows; absorb positive scaling by square roots. The retained incidence graph stays embedded.

On acceptance give each center unit mass and use its incidences as springs of stiffness $w_{pi}$. At each label move the joint endpoint of all its springs just inside the disk and place a chain of $d$ unit masses and $d$ unit springs leading from the port to it, including the joint endpoint as the last mass. A mass path between distinct ports of length $2d+1$ in mass occurrences must pass through a single common center. Its shortest-walk weight is the product of the two indicated spring stiffnesses. No shorter positive path exists. This proves the prescribed expansion with algebraic values. Inactive labels may be kept isolated until the boundary collar springs are added.

**The parity distinction is strict.** For six terminals take a static tree with two hubs joined by a unit spring. Attach terminals $1,2,3$ by unit springs to the first hub and $4,5,6$ to the second. Its pair weights are $4/15$ within either triple and $1/15$ across the triples, by inversion of the hub block with diagonal 4 and off-diagonal $-1$. This circular planar array occurs at every even order $k\ge2$.

For any odd-order star representation with all pairs positive, the centers supplying two alternating pairs must coincide: otherwise their two-spoke paths would be disjoint. For each cyclic quadruple its diagonal pairs therefore use one center seeing all four labels. Two distinct centers cannot both see any given triple, since adding the exterior vertex adjacent to all terminals would give a $K_{3,3}$ subgraph. Quadruples sharing three labels have the same center, and successive one-label replacements connect all quadruples. There is therefore one center seeing all labels. Every nonconsecutive pair $ij$ has an alternating pair, so its weight must come exclusively from this center. All such weights have the product form $w_iw_j$. In particular $c_{13}c_{46}=c_{14}c_{36}$. The two-hub tree gives $16/225$ and $1/225$, respectively. Thus every odd order $k\ge3$ rejects this same array, no matter what higher moments, diagonal responses, or constant springs one supplies. More generally for full support and $n\ge4$, an exact odd-order test is one positive product row matching all nonconsecutive pairs and bounded above on every consecutive pair by its prescribed weight. The remaining consecutive weights are realized by separate two-spoke centers next to the boundary sides.

### AW.1. Sharp counts and an exact full-input synthesis at the dimension bound

Let $m$ be the number of labels incident to a positive pair $c_{ij}$. For a nonzero array passing AW, the minimum number of positive interior masses and the minimum possible proper dimension are both $dm$ at $k=2d$. At $k=2d+1$, let $P$ and $R$ be respectively proposed upper bounds on these two counts. The exact simultaneous test is AW's planar factorization with
\[
                 \#\{p\}\le P-dm,\qquad \operatorname{rank}(w)\le R-dm.
\]
Extra inactive labels need no positive masses in these projection results.

For necessity each of the $m$ labels has a shortest route of the stated length to a partner. The first $d$ sites on this route lie in its own radius-$d$ ball, and these balls are disjoint also at even order: a shared site would give at most $2d-1$ occurrences. The vectors $B_i,(-K)B_i,\ldots,(-K)^{d-1}B_i$ are supported on this ball and linearly independent, since at each step a new layer is reached with positive weight. Thus their combined span already has dimension $dm$. At odd order all centers extracted in AW are distinct additional masses. On their coordinate rows the previous span vanishes and the columns $(-K)^d B_i$ restrict to $w$. This gives the further dimension lower bound and proves necessity for the two budgets. The finite row selection in AW can only decrease the factor rank.

The even construction attains both counts. In the odd construction choose a positive number $\gamma$, mass $m_p=(\sum_i w_{pi}/\gamma)^2$ at center $p$, and springs $\sqrt{m_p}w_{pi}$ to the innermost unit masses. This keeps the normalized inter-site couplings $w_{pi}$ and makes the normalized central diagonal block $\gamma I$. The space of all $dm$ chain coordinates together with the column space of $w$ on the centers is invariant and contains the drives. The lower-bound argument reaches all its dimensions. Thus the exhibited counts are $dm+\#\{p\}$ and $dm+\operatorname{rank}w$, as required.

**Fully specified responses, even order.** Suppose a given Q18 input satisfies the off-diagonal order condition of AW at $k=2d$, every active column of the leading Gram has a positive partner in $c$, and its measured proper dimension is $r=dm$. There is a terminating exact decision that returns a disk with exactly $dm$ positive masses on acceptance. The number of poles and the difference $r-b=(d-1)m$ may both be arbitrarily large. Alongside the elementary input checks, test $c_{ij}\ge0$ and realizability of its static Laplacian in the given order. For the constant term use the simultaneous test of AV.1 for $L_A$ and one formal star for each connected component of the positive pair graph on active labels.

Here is the reconstruction from the full input. In minimal coordinates orthonormalize
\[
           C_i,\ (-\Lambda)C_i,\ \ldots,\ (-\Lambda)^{d-1}C_i
\]
in this order with positive normalization of each residual, for each active label $i$. A dependent list rejects by the layer lower bound. Distinct lists are orthogonal, since their mixed inner products are coefficients at orders at most $2d-1$. By dimension they form an orthonormal basis. The matrix $K_*$ of $\Lambda$ has a tridiagonal block in each list: multiplication by $-\Lambda$ raises polynomial degree by one, and symmetry eliminates entries farther than one position from the diagonal. Successive entries of $K_*$ are strictly negative by the normalization of the next residual. Its only possible inter-list entries are between the last vectors. Indeed the maximum degree in the mixed pairing with another factor $-\Lambda$ is $2d-1$, attained only at those two vectors; every lower mixed moment vanishes. If $t_i$ is the positive norm of the last Gram–Schmidt residual (including $\|C_i\|$ when $d=1$), this gives
\[
                  -(K_*)_{i_d,j_d}=c_{ij}/(t_i t_j) \qquad(i\ne j).
\]
The driving matrix $B_*$ has just $\|C_i\|$ at the first site of chain $i$ in its own column. The matrix $K_*$ is positive definite by orthogonal equivalence. Thus $h=K_*^{-1}B_*\mathbf1$ is positive on all chains.

Install mass $h_u^2$ at each chain site, normalized adjacent-chain spring $-(K_*)_{uv}$ as physical spring $-h_u h_v(K_*)_{uv}$ within a chain, and the spring $h_{i_1}\|C_i\|$ from port $i$ to its first site. To provide the couplings *between* the innermost sites, take a static disk for the Laplacian of $c$. Apply AV's harmonic scaling with contact factors $h_{i_d}/t_i$. Its physical pair stiffnesses are exactly those required. Put this disk inside each group's formal star neighborhood with the chains leading out to their respective ports. The identity $K_* h=B_*\mathbf1$ gives every remaining diagonal. The full proper response therefore agrees by the measured orthogonal equivalence. The purely static wiring supplies $L_A$ and terminal masses supply $D$; row sums at zero fix the constant diagonals.

For necessity of the simultaneous embedding test, diagonal leading Gram ensures all constant pair stiffnesses come from purely static pieces as in AV. Each reconstructed normalized block for a pair group is irreducible. Its lowest rate has a simple, strictly positive eigenvector by Perron theory, hence a rank-one residue strictly positive on all labels of that group. A physical component cannot attach to two distinct groups, since its off-diagonal proper entry there would be strictly positive for $z>0$, whereas the reconstructed response is block diagonal. At the group's lowest rate at least one original component supplies a nonzero residue; all contributing residues are positive semidefinite and dominated by the given rank-one matrix. Their images lie in that same line, so that original component touches every label of the group. Select its tree to obtain the required star, independently in each group and disjoint from the purely static wiring. The remaining enumeration and connectivity arguments are exactly AV.1. Necessity of the other tests follows from AW and the elementary spectral checks. All Gram–Schmidt operations, finite static tests and constructions are effective over the real algebraic numbers.

**Fully specified responses, odd order with one remaining dimension.** Suppose $k=2d+1$, every active leading column has a positive partner, and $r=dm+1$. Use the same $d$-vector orthonormal lists and reject on dependence. The lists are mutually orthogonal. There are no inter-list entries of $K_*$ even at their inner ends, since order $2d$ also vanishes. Choose a unit vector for the remaining one-dimensional space. By the degree bound only the last vector in each chain couples to it. Write $-g_i$ for that entry of $K_*$. The measured coefficient is $c_{ij}=t_it_jg_ig_j$: equivalently take the inner product of $(-\Lambda)^d C_i$ and $(-\Lambda)^d C_j$ and observe that their only common coordinate can be the remaining one. Check $c\ge0$. Each $g_i$ is nonzero by the partner hypothesis, so one orientation makes them all positive. The canonical system is now a tree with one central mass. Apply the same $h$-normalization to it and run the constant-term test with a single formal star on the active labels. Necessity follows from the rank-one positive lowest residue as before, and the tree gives sufficiency with exactly $dm+1$ positive masses. These full-input criteria fix every diagonal and every higher coefficient.

### AW.2. Different depths at the ports and a scalar residual stiffness of any rank

All the projection and sharp-count statements in AW–AW.1 allow different positive integer depths $d_i$ at the labels. In the even construction require each off-diagonal to start no earlier than order $d_i+d_j$, and prescribe its coefficient there. In the odd construction use $d_i+d_j+1$. Replace the baseline mass and dimension count $dm$ by the sum of the depths over the incident labels. To see necessity of the static inequalities, multiply each row $i$ and column $j$ in its disjoint circular minor by $z^{d_i}$ and $z^{d_j}$, respectively (and multiply by $z$ per pair in the odd case). For the incidence argument use radius $d_i$ at port $i$. A shared site in two balls gives a walk of length at most $d_i+d_j-1$, an inter-ball edge one of length at most $d_i+d_j$, and a common center in the odd case must have distances exactly $d_i+1,d_j+1$. Its contribution is now read from the inner product of $(-K)^{d_i}B_i$ and $(-K)^{d_j}B_j$. All count and construction arguments use the individual lengths, as do the Gram–Schmidt lists in the full-input statements of AW.1.

There is a further full-input decision with any number of remaining observable directions after the chains have been identified. On the active labels take $d_i\ge1$ and suppose every mixed proper coefficient vanishes up to and including order $d_i+d_j$. Require the individual Gram–Schmidt lists in AW.1 of lengths $d_i$ to be independent, and write $E$ for their orthogonal complement in minimal state space. These are input conditions, also applicable when a label has no partner at the first possible order. Let $q_i$ be the last orthonormal vector of list $i$, $t_i$ its positive residual norm as above, and put
\[
                v_i=\operatorname{proj}_E(-\Lambda)q_i .
\]
If the compression of $\Lambda$ to $E$ is a scalar $\gamma I_E$, the following tests decide the entire input. The empty residual space is allowed. The assumption and the lists can be tested with exact arithmetic; one can search the finite choices $1\le d_i\le r$ if the depths are unspecified.

1. Seek a nonnegative row factor $w$ of the **whole** Gram matrix $(v_i^{\mathsf T}v_j)_{ij}$ with circular-planar incidence stars. At most $m(m+1)/2$ rows suffice for $m$ active labels, by conic selection on all its symmetric entries.
2. Apply AV.1's simultaneous static test to $L_A$ and the groups of the graph of strictly positive off-diagonals of this Gram matrix, including active singletons.

All elementary data checks are assumed. For necessity of the factor, embed the minimal space isometrically in the original positive-site coordinates by E. All list vectors at $i$ live within the radius-$d_i$ ball. Moreover
\[
       v_i=t_i^{-1}(-K)^{d_i}B_i+
                   \text{a vector supported in the ball of }i
\]
in these coordinates. Indeed the leading term of $q_i$ has coefficient $t_i^{-1}$, and projecting $(-K)q_i$ off the lists only subtracts vectors from its own list by the mixed moment vanishing. On a different ball $j$ it vanishes: any site at distance at most $d_i+1$ from $i$ and at most $d_j$ from $j$ would give a positive path of length at most $d_i+d_j$. Thus any physical coordinate shared by two $v_i$ must be at their first exterior layers and has strictly positive entries on the labels it sees. These shared rows have a disk incidence drawing by the ball contraction in AW. Contributions to the Gram diagonal from coordinates belonging to a single $v_i$ may be represented by a nonnegative singleton row regardless of their original sign. Singletons can be placed in terminal sectors. This proves the first test for arbitrary hidden orders.

For sufficiency, in the orthonormal lists and $E$, the chain blocks are tridiagonal as before, with no inter-list entries. Only a last vector $q_i$ couples to $E$, with negative coupling vector $-v_i$. The $v_i$ span $E$: any vector there perpendicular to all of them would be an eigenvector at $\gamma$ perpendicular to every drive, contradicting minimality. Replace $E$ by one coordinate per factor row, give it stiffness block $\gamma I$, and replace each $v_i$ by column $w_{:i}$. Equality of Grams gives an isometry on $E$ carrying each vector to that column. The expanded stiffness agrees with the original under this isometry, with extra orthogonal eigenvectors only at the positive rate $\gamma$. For empty $E$ use no rows. Consequently its full transfer function agrees exactly, its stiffness is positive definite and all its off-diagonals are nonpositive. Its graph consists of the chains and the tested central stars. Each group is a connected block, so the strictly positive response to uniform drive gives $h=K_*^{-1}B_*\mathbf1>0$ on every site. Use masses $h_u^2$, inter-site springs $-h_u h_v(K_*)_{uv}$, and the prescribed normalized terminal couplings scaled by their site factors. The chains fit on the outside of their stars, preserving the terminal order. Insert the construction in the corresponding group neighborhoods supplied by the second test. In the other direction, necessity of that simultaneous test follows as in AW.1: the candidate just constructed has a simple strictly positive lowest residue on each connected group, forcing one original component spanning that group in any realizing disk. All interterminal constant pairs are purely static because the leading Gram is diagonal. Thus the finite tests include the constant, every pole and every diagonal, with at most $\sum_i d_i +m(m+1)/2$ positive masses on acceptance.

**A full rational separation even after every circular-minor test of K.** On six cyclic labels put $A=I/2$, $D=0$, and
\[
 U_{ij}=\begin{cases}4/15&i,j\text{ in the same triple},\\1/15&\text{otherwise},\end{cases}
 \qquad F(z)=\left((z+3)I-\frac{U}{z+1}\right)^{-1},\qquad W=A-F .
\]
The triples are $123,456$; the same-triple rule includes the diagonal. This is an actual passive scalar network with crossings allowed. Factor $U=w^{\mathsf T}w$ using one row equal to $1/\sqrt{15}$ on every label and a row equal to $1/\sqrt5$ on each respective triple and zero elsewhere. Use upper stiffness block $3I$ on six sites, central block $I$ on three sites, rectangular coupling $-w$ from the central sites to the six, and driving columns equal to the first six coordinate vectors. The matrix is positive definite since the eigenvalues of $U$ are $1,3/5,0$. Positive scaling by $h=K^{-1}B\mathbf1$ gives physical springs and masses, with terminal spring stiffnesses $1/2$ since $F(0)\mathbf1=\mathbf1/2$. The leading Gram is $I$, and the first off-diagonal proper coefficient occurs at order three with array given by the off-diagonals of $U$. AW's six-label obstruction rejects it for every disk. Here the residual dimension in AW.2 is two.

Nevertheless every individual $z>0$ has a disk, and even the positive reciprocal-product expansions of K hold for all its circular minors. To check this put $f_x=(z+3-x/(z+1))^{-1}$ at $x=0,3/5,1$. The constant-on-all, triple-contrast, and within-triple mean-zero subspaces have these transfer eigenvalues for $x=1,3/5,0$, respectively. Denote the within-triple and across-triple off-diagonals of $F$ by $P,Q$. Then
\[
  P+Q=(f_1-f_0)/3,\qquad P-Q=(f_{3/5}-f_0)/3,\qquad
  Q=(f_1-f_{3/5})/6 .
\]
In particular $P>Q>0$. At this argument use a static two-hub tree as in AW with six equal terminal spokes $g=3(P+Q)$ and bridge stiffness $3gQ/(P-Q)$. Its effective pair stiffnesses are $P,Q$ by the two-by-two hub inverse. Put mass $(1/2-f_1)/z>0$ on each terminal to match the row sums. This realizes $W(z)$ pointwise.

The functions $f_x$ are positive sums of simple reciprocal factors, by the first-coordinate resolvent of the positive definite two-by-two matrix of diagonals $3,1$ and off-diagonal $-\sqrt{x}$. For $x>y$ the identity $f_x-f_y=(x-y)f_x f_y/(z+1)$ provides a positive reciprocal-product expansion. Hence $Q,P-Q,P+Q$, and $P$ itself have such expansions. A signed size-two circular minor is zero or $P^2-Q^2$ since rows of the disjoint submatrix depend only on their respective triples; the sign of each nonzero minor is fixed by the pointwise disk. This product also has the expansion. Larger disjoint minors vanish by rank at most two. Thus every sign, complete-monotonicity and common-shift conclusion in K holds. It is the third-order simultaneous port interactions that exclude this full input.

**Extracting any subset of labels from a fully prescribed input.** The delay, moment and mass-count obstructions can be applied to any subset $J$ of at least two original labels in its inherited order. The other labels may have arbitrary interactions, even at earlier orders. In fact for any nonnegative boundary vector $g$ positive precisely on $J$, put $E_J=\operatorname{diag}(g_J)$. A necessary partial response on $J$ is
\[
           E_J W_{JJ}(z)E_J
                    -\operatorname{diag}\big(E_J W_{JJ}(0)g_J\big).
\]
It has a disk realization, possibly with disconnected groups, whenever the original disk exists. To verify this, extend $g$ by static harmonicity to all original vertices and call the extension $h$. Scale each spring $uv$ by $h_u h_v$ and each mass at $u$ by $h_u^2$. Omit zero edges and the zero-valued vertices, including the unselected terminals. Every interior component containing a positive value had positive values throughout its original interior by the strict maximum principle. Components on which $h$ vanishes had no connection to a selected terminal except through a grounded terminal. On each kept interior component the scaled pencil equals the corresponding congruence of the original pencil, by harmonicity on its interior. At the selected terminals its diagonal needs the indicated static correction for row sums. Schur complementation gives the formula. Any detached group with active terminals can be joined to the others by boundary collar springs if only the proper coefficients are being tested. Taking $g_J=\mathbf1$ leaves all proper coefficients on $J$ unchanged, and the correction only affects a constant diagonal. In particular mixed earlier coefficients involving labels outside $J$ do not affect the AW tests on $J$. There are finitely many informative choices of depths for pairs with a nonzero prescribed first arrival since such an order cannot exceed the number of distinct visible poles.

## Appendix AX. Cutting a static region through contacts on successive faces

Consider one connected massless region $H$, together with its $k$ marked contacts and all springs inside it or from it to those contacts. Work on the sphere in its inherited embedding. Make a graph on the contacts in which two contacts are adjacent if some face of this stand-alone piece is incident to both. If this graph is connected, the piece can be replaced in the full disk network by one with at most $\binom{2k-2}{2}$ springs for $k\ge2$, preserving the entire static response at its marks, the other wiring, and the terminal order. If all but one contact belong to a connected component of the face graph, there is still a bound $1+(2k)^2$. Single-contact pieces have zero static response. There is no bound on the length of a path in the original network connecting the marks.

First suppose the face graph is connected. There is an embedded tree $T$ joining all contacts, meeting the stand-alone piece only at contacts. To construct it put a point in each needed open face and draw a star to its incident contacts in that face. One may choose corners in the boundary walk and use a disk parametrizing the open face with that walk as boundary to draw the star. Distinct faces have disjoint interiors. Prune a tree of this incidence graph down to its marked vertices and suppress unused branches. It has no unmarked leaf. Cutting the sphere along $T$ produces a disk with each contact $v$ split into at most $\deg_T(v)$ boundary copies. The sum of these degrees is at most $2k-2$ by the degree sum on a tree with no unmarked leaves. Original physical edges meet the slit only at these copies. Temporarily allow separate voltages on them; a copy with no incident physical spring can be ignored. All marks of the cut network are now circular boundary terminals, so its full response admits the usual static replacement with at most $\binom{2k-2}{2}$ springs. Identifying copies of each contact adds their forces at the same voltage, recovering exactly the old marked response.

The slit was chosen for this one region alone and may cross other wiring in the disk. To justify simultaneous placement, choose inside the old cut piece a tree connecting all the nonempty copies as leaves, using just one old incident physical edge per copy and paths in the connected interior $H$. A thin neighborhood of this tree tapers to its leaves in the same cyclic order as the slit disk. Its interior avoids the slit and the rest of the **physical** graph, since only edges of the old region were used. Embed the static replacement inside this neighborhood, then glue the slit; only copies of the same original contact are identified. The new graph uses the original physical sectors there, regardless of other edges that were crossed by the auxiliary slit. The argument works on the sphere with the exterior terminal wheel of X included in the rest, which preserves the prescribed disk order.

If there is one further contact $x$ outside the connected component of the others, choose the slit through the other contacts. No rest path can go from $x$ to another contact without using $H$: successive contacts on such a path would be cofacial in the stand-alone piece. In particular all rest bridges at $x$ attach to this piece only there. Set these bridges aside temporarily; each can be restored as a one-vertex attachment in a sector at $x$, including any marked vertices it carries. In the slit disk $x$ is one protected interior terminal. Use the one-puncture spring bound of C.5, which gives at most $b(b-1)+1$ springs for $b\ge2$ outer copies; for one outer copy a single equivalent spring suffices. Take a thin tree neighborhood as before, this time with $x$ strictly inside it, using one incident edge to $x$ and a small disk about $x$. Its other contacts remain at its boundary. This places the one-puncture replacement and allows the set-aside bridges to be reattached. If $x$ belongs to the outside wheel, keep that whole one-vertex attachment with its embedded wheel; the sphere-to-disk argument in X still applies. The only punctured-disk result invoked is the single protected terminal theorem. [Alexandr, Burks, Chepuri and Commins, Theorem 4](https://arxiv.org/pdf/1812.01517v1)

For a fixed positive-mass budget $p$, this gives a terminating synthesis bound if all original massless regions satisfy either face condition, with no contact budget beyond $k\le n+p$. Retain and rescale at most $q=\binom{n+p}{2}$ regions or direct marked edges by the static conic argument in N.2. There are at most $q[1+4(n+p)^2]$ physical springs after replacement. The face condition can also be imposed on the bounded search: every new massless component of a replacement has all its contacts, apart from possibly $x$, accessible on the same old slit tree. Subpaths of that tree between its contacts pass through the complementary faces of the new component, possibly visiting other contacts in succession. If it has just the exceptional contact there is nothing to test. Thus the bounded replacement still satisfies the stated alternative. Other components' stand-alone embeddings persist in their neighborhoods or one-vertex attachments. With a uniform bound $h$ on contacts the same argument bounds the length of each purely massless path by $2+4h^2$ independently of $p$, so AU gives a full-response witness bound when $r-b\le1$ even without a prior bound on $p$.

For example draw nested triangular cycles joined from each to the next by a bridge between unmarked vertices. Make one vertex per triangle a distinct marked mass; the remaining vertices still form a connected massless region. Attach two outer terminal leaves on the outside of the outer triangle, incident to unmarked vertices. The intervening face after each bridge is drawn reaches the marked vertices of both adjacent cycles, but a complete intermediate triangle separates nonadjacent layers. The face graph is connected for arbitrarily many nested triangles even though the external face sees only the outer layer. In contrast, placing several unmarked separating triangles between *every* successive marked layer can disconnect this face graph. AX does not supply a bound in that situation.

## Appendix AY. A finite rejection certificate outside the scalar sample closure, with no size budget

Assume the spectral and static checks, including (E.17) and $\operatorname{rank}W(0)=n-1$. Fix the $2s+3$ samples of Q. The following three conditions are equivalent:

1. The sample vector of $W$ belongs to the closure of sample vectors of finite connected scalar networks with arbitrary wiring.
2. All degree tests (AN.1) pass.
3. On every compact positive frequency interval $W$ is uniformly approximable by finite connected scalar networks with algebraic parameters and arbitrary wiring.

The implication $2\Rightarrow3$ is AN.2, and $3\Rightarrow1$ uses an interval containing the samples. We prove $1\Rightarrow2$. Consequently the finite polynomial certificates in AN semidecide nonmembership in this closure with no budget on masses, springs, or hidden poles. They reject disk inputs as well. For a promised input that either has a disk or lies outside the arbitrary-wiring closure, running the AN tests alongside disk enumeration gives a terminating answer. The distinction between this promise and general Q18 is material: AW.2 supplies an exact arbitrary-wiring realization with no disk.

**Taking limits of smoothed physical measurements.** Index an approximating sequence by $N$ and use the positive matrix measures $\nu_N$ of Q, including their endpoint atoms. Their total trace is bounded since a positive sample kernel is bounded below on $[0,1]$. Every weak subsequential limit has the target sample integrals. The exposing polynomial $P/Q$ in Q forces its support into the two endpoints and the $s$ target atoms. The sample integrals determine the matrix weights there, since the sample kernels span the rational functions with that fixed denominator and numerator degree at most $2s+2$, which interpolate arbitrary values on these $s+2$ nodes. Thus $\nu_N\to\nu_*$ weakly. In particular no bound on the total unregularized residue or on the total physical mass of the sequence is being assumed.

Let $K_N,B_N$ be the physical mass-normalized stiffness and terminal columns after static elimination, and use the minimal $\Lambda,C$ for the target. For real continuous scalar filters $f,g$ on $(0,\infty)$ which are bounded at zero and $O(\lambda^{-2})$ at infinity, the inner products of the columns of $f(K_N)B_N$ and $g(K_N)B_N$ tend to those of $f(\Lambda)C$ and $g(\Lambda)C$. In fact the spectral integral for the former uses the kernel $\lambda(1+\lambda)f(\lambda)g(\lambda)$ against $\nu_N$ in the coordinate $u=(1+\lambda)^{-1}$. It extends by zero at both endpoints. This observation applies also to finite linear combinations of such columns, whose squared norms then converge. If all approximants along a subsequence have no positive interior site, the target proper part vanishes by the same measure argument; the affine case was decided in Section 8.1. Work below with a nonzero proper part.

**Common bounded coordinates for unbounded physical spaces.** Put $h=\Lambda^{-1}C\mathbf1$. For $1\le j\le s$ take positive filters
\[
             l_j(\lambda)=(\lambda+\alpha)^{-j}(R/(R+\lambda))^2
\]
with $\alpha$ as in E.2 and a sufficiently large rational $R$. There are strictly positive numbers $a_j$ with $\lambda^{-1}=\sum_j a_j l_j(\lambda)$ at every target rate. Indeed solve the square Vandermonde system in the powers $(\lambda+\alpha)^{-j}$ with right side $(1+\lambda/R)^2/\lambda$. Its coefficients converge to the strictly positive coefficients of (E.7). The target columns $l_j(\Lambda)C_i$ span the whole minimal space: the inverse powers span by E.2 and the common extra factor is invertible. Write $S$ for the matrix with those columns and $w$ for the vector with entry $a_j$ at $(j,i)$. Then $Sw=h$. In the closure setting $h\ne0$: the corresponding columns in every physical model are nonnegative, so all target pair inner products of these columns are nonnegative by convergence. Their positive combination cannot have zero norm since they span a nonzero space.

Choose a right inverse $T$ to $S$ with $Th=w$, extending the specified choice of preimage of $h$ to a basis. Define $S_N$ by the same filters on the physical model and put $V_N=S_NT$. The entries of $S_N$ are nonnegative by inverse positivity and products of the shifted inverses. Each mass component sees some terminal, so $a=V_N h=S_N w$ is strictly positive at every positive site. The filters and their products by $\lambda$ are within the preceding decay bound. Since $ST=I$, norm convergence of the indicated column combinations gives
\[
  V_N^{\mathsf T}V_N\longrightarrow I,\qquad
  \|K_N V_N-V_N\Lambda\|_{\rm F}\longrightarrow0 .               \tag{AY.1}
\]
In particular (AY.1) compares the actual generators even when their largest eigenvalues tend to infinity. For any further filter $f$ obeying the same decay bound we likewise have $\|f(K_N)B_N-V_N f(\Lambda)C\|_{\rm F}\to0$.

Give site $p$ weight $a_p^2$ and coefficient column $y_p=(V_N)_{p:}^{\mathsf T}/a_p$. Then $h^{\mathsf T}y_p=1$. Every coordinate is uniformly bounded: it is a weighted average of the fixed numbers $T_{(j,i),k}/w_{(j,i)}$ with weights proportional to $(S_N)_{p,(j,i)}w_{(j,i)}$. Hence all site measures $\mu_N$ are supported in one compact convex set and have bounded total masses $\|V_N h\|^2$. Any weak limit $\mu$ has Gram $I$ by (AY.1).

This limit lies in the tightened polytope of AN. For any $t>0$ and $0\le j\le s$ use $f(\lambda)=e^{-t\lambda}(\lambda+\alpha)^{-j}$. Its physical matrix acting on $B_N$ is nonnegative by the shifted-exponential series and inverse positivity. The last norm limit bounds the $\mu_N$-integral of the squared negative part of $y^{\mathsf T} f(\Lambda)C_i$ by a quantity tending to zero. Thus this linear form is nonnegative on the support of $\mu$. Let $t\downarrow0$ to get (E.8), and for $j=0$ multiply the inequality by $e^{t\lambda_1}$ and let $t\to\infty$ to obtain the slow-projection inequalities of AN.

**Limit of the spring forces.** For distinct sites take weights $c_{pq}=-(K_N)_{pq}a_p a_q\ge0$. The vector sum of the rescaled edge differences at $p$ is exactly
\[
           \sum_{q\ne p} c_{pq}(y_p-y_q)
               =a_p(K_N V_N)_{p:}^{\mathsf T}
                        -a_p(K_N a)_p y_p.
\]
Replacing $K_N V_N$ by $V_N\Lambda$ on the right gives $a_p^2 b(y_p)$ with $b$ from AN, since $\Lambda h=C\mathbf1$. The sum of the norms of all replacement errors is $o(1)$ by (AY.1), Cauchy–Schwarz, the bound on $\|a\|$ and the uniform bound on $y_p$. Form the segment stress $\xi_N$ of AN from these nonnegative conductances. Taking the test field $v(y)=y$ in the difference identity gives $\xi_N(1)=\int y\cdot b(y)\,d\mu_N+o(1)$, hence bounded total stress. A common weakly convergent subsequence gives measures $\mu,\xi$ on the fixed compact set (and the unit tangent directions for $\xi$). Their identity (AN.1) holds for every polynomial test field by the segment integral and the force-error estimate. It also holds for smooth fields by the polynomial approximation in AN.

Some approximating segments could have left the target polytope. To obtain the required support, consider any defining affine half-space $\ell(y)\le0$ of that polytope and write $a_0=\nabla\ell$. Choose a smooth $g$ zero on $(-\infty,0]$ and strictly positive with strictly positive derivative on $(0,\infty)$. The field $v=g(\ell)a_0$ vanishes on the site measure. Its stress integral is $\int g'(\ell)(u^{\mathsf T}a_0)^2\,d\xi=0$, so exterior stress directions are perpendicular to $a_0$. Now test $v=g(\ell)y$. Its left side vanishes and the mixed derivative term on the right vanishes by that perpendicularity. The remaining integral is $\int g(\ell)\|u\|^2\,d\xi=0$, excluding all stress outside this half-space. The finitely many half-spaces give the required support. This proves $1\Rightarrow2$.

In particular on the finite-$Y$ class of AN.1, a rational target in the arbitrary-wiring sample closure actually has an exact finite arbitrary-wiring realization, including when its approximants use infinitely increasing numbers of distinct site types. The general closure theorem gives a finite degree of rejection whenever even approximation with unrestricted wiring is impossible; it supplies neither disk realization for all its passing targets nor finite atomicity for arbitrary $Y$.

For an explicit check of the two smoothing factors in (AY.1), start from the unit-mass control with one additional unit mass directly on port one. Replace this terminal mass by a unit mass on a spring of stiffness $N$ to that port. Put a further private mass $N$ on a spring $1/N$ to port two. In mass-normalized coordinates the three physical rates are $2,N,N^{-2}$, the rows of $B_N$ are $(1,1),(N,0),(0,N^{-3/2})$, and the constant coefficient has diagonal $1+N,1+1/N$. The extra port functions are $Nz/(N+z)$ and $z/[N(z+N^{-2})]$, tending to $z$ and zero at every positive argument. Both total mass and leading Gram norm diverge. Take $\alpha=1,R=2$ for the one target rate. Then $l_1(2)=1/12$ and $V_N=6l_1(K_N)B_N\mathbf1$ tends to the first coordinate vector; $(K_N-2I)V_N\to0$ as well. Thus the generator estimate covers this loss of information at both ends of the physical rate axis.

### AY.1. A quantitative positivity test stable under unbounded-order approximation

For $s>0$ write $H(s)=\sum_\lambda R_\lambda e^{-s\lambda}$. For two labels and any positive column scaling $c$, set
\[
 a=H_{ij}(s),\qquad U=c^2H_{ii}(s)+c^{-2}H_{jj}(s),\qquad
 V=-c^2H'_{ii}(s)-c^{-2}H'_{jj}(s).
\]
If $a>0$, define $p=(U-\sqrt{U^2-4a^2})/2$. Then in the sample closure of all scalar networks, for every $t\ge0$,
\[
                      H_{ij}(s+t)\ \ge\ p\exp(-tV/p).             \tag{AY.2}
\]
All positive-time cross entries must be nonnegative. In particular an isolated positive-time zero of a nonidentically-zero cross heat function excludes the target even from this closure, irrespective of its number of diagonal poles.

Indeed in a finite network take $f=c e^{-sK/2}B_i$ and $g=c^{-1}e^{-sK/2}B_j$, both nonnegative. Let $w=\min(f,g)$ and $v=\max(f,g)$ coordinatewise. One has $\|w\|^2+\|v\|^2=U$ and $\langle w,v\rangle=a$. Cauchy–Schwarz gives $\|w\|^2\ge p>0$. Sorting the two entries in every coordinate increases the sum of products at each pair of coordinates. Since $K$ has nonpositive off-diagonals and the diagonal terms agree, $w^{\mathsf T}Kw+v^{\mathsf T}Kv\le f^{\mathsf T}Kf+g^{\mathsf T}Kg=V$. Positivity of $K$ gives $w^{\mathsf T}Kw\le V$. Positivity of $e^{-tK}$ and scalar Jensen on the spectral measure of $w$ now give
\[
 \langle f,e^{-tK}g\rangle\ge\langle w,e^{-tK}w\rangle
 \ge\|w\|^2\exp\big(-t w^{\mathsf T}Kw/\|w\|^2\big)\ge p e^{-tV/p}.
\]
For limits, the integrands for $H(s)$ and $H'(s)$ in Q's compact rate coordinate extend continuously by zero at both endpoints for each $s>0$. AY's measure convergence transfers these inequalities to the target. A nonnegative, nonzero analytic cross function is positive at some earlier argument before any proposed positive-time zero; (AY.2) then excludes that zero.

A strict violation gives an effective sample separation. For example fix rational $s,t,c>0$ witnessing it. For each of the finitely many heat or derivative kernels $g(u)$ needed, approximate it uniformly on $[0,1]$ by rational polynomials to any requested tolerance. This is effective: near $u=0$ the polynomial in $1/u$ times $e^{-s(1/u-1)}$ and its derivative tend effectively to zero; away from zero ordinary Taylor bounds suffice. The finite sample error bounds the trace of $\nu$ uniformly. To enclose the integral of a polynomial with these sample constraints and positive matrix measure, use real feasibility: represent the measure by rank-one positive atoms using conic Carathéodory for the finitely many sample and polynomial entries, with real algebraic sampling kernels. Such a representation exists by compactness and the trace bound. Enumerate decreasing rational sample tolerances and polynomial errors, bounding the relevant integrals by this finite feasible set. These enclosures converge to the target values by the exposing argument of AY. A strict violation is eventually certified, with a rational sample radius. The same reasoning applies to rational positive sampling times chosen sufficiently close to a given strict violation by continuity.

## Appendix AZ. Disk sample separation with a bound on the sum of inverse physical rates

Here the number of masses and the multiplicities of hidden eigenvalues may both be unbounded. For a finite network let
\[
 \mathcal B=\sum_{p\in I}m_p\big(1+(L_{II}^{-1})_{pp}\big)
           = M_{\rm int}+\sum_{j=1}^{p_+}1/\theta_j ,              \tag{AZ.1}
\]
with zero for empty interior. Here $M_{\rm int}$ is total interior mass, $p_+$ is the number of positive interior masses, and $\theta_j$ are **all** the mass-normalized Dirichlet rates after eliminating the massless vertices, with physical multiplicity. The equality follows by taking the mass-weighted trace of the positive-site principal block of $L_{II}^{-1}$, which is the inverse of the statically reduced Dirichlet stiffness. The units in the sum correspond to choosing unit grounding springs at the terminals in the following estimate.

Fix a rational budget $B\ge0$ for $\mathcal B$. On any finite positive sample list there is a computable-size disk approximation at every prescribed additive tolerance for networks within this budget whose sample response norms are bounded by a given $H$. The approximant can itself satisfy $\mathcal B\le B$. Hence being outside the disk sample closure at budget $B$ is semidecidable. For an exact Q18 input the first summand in (AZ.1) is known from (4) and the terminal masses, and the visible contribution to the second is $\sum_\lambda \operatorname{rank}(R_\lambda)/\lambda$. Thus a bound on just the sum of inverse *hidden* rates suffices to bound $\mathcal B$ for exact realizations.

**Sparsifying the masses without changing the spring embedding.** Anchor the original spring Laplacian at the terminals by $J=L+\operatorname{diag}(\mathbf1_T)\succ0$. For an interior site $p$ write $d_p=1+(L_{II}^{-1})_{pp}$. The static harmonic row $H_p$ is a probability row. Block inversion gives
\[
  (J^{-1})_{pp}=(L_{II}^{-1})_{pp}
                 +H_p(W(0)+I)^{-1}H_p^{\mathsf T}\le d_p .
\]
If $\mathcal B>0$, draw $q$ independent interior sites with probabilities $m_p d_p/\mathcal B$. Give each draw mass $\mathcal B/(q d_p)$ at its site, adding repetitions and keeping the terminal masses unchanged. The resulting diagonal interior form $\widehat M$ has expectation $M_{I}$ embedded by zero on terminals, and its budget with the old springs is exactly $\mathcal B$ in every outcome. For a single draw before averaging, the matrix in coordinates conjugated by $J^{-1/2}$ has rank one and Frobenius norm at most $\mathcal B$, by the bound on $(J^{-1})_{pp}$. Independence and centering give
\[
  \mathbb E\|J^{-1/2}(\widehat M-M_I)J^{-1/2}\|_{\rm F}^2\le B^2/q .
\]
Here and below $M_I$ as a form on all vertices uses the zero embedding just specified. Thus with $q\ge B^2/\delta^2$ one outcome has error at most $\delta$ in operator norm. Testing on an arbitrary displacement with boundary $x$ bounds its absolute mass energy error by $\delta(u^{\mathsf T}Lu+\|x\|^2)$. For $0<z\le Z$ with $Z\delta<1$, minimization of both resulting bounds in (1) gives
\[
 (1-z\delta)W(z)-z\delta I\ \preceq\ \widehat W(z)\ \preceq\
                    (1+z\delta)W(z)+z\delta I.                    \tag{AZ.2}
\]
If $\mathcal B=0$ the mass sampling step is unnecessary.

**Sparsifying the remaining static wiring.** Mark the terminals and at most $q$ surviving masses. Q.2 supplies a reweighted disk minor with at most $\lceil10^6(n+q)^2/\epsilon^2\rceil$ springs, for $0<\epsilon<1/2$. Its marked static stiffness is between the old marked stiffness divided by $1+\epsilon$ and by $1-\epsilon$. Restrict to marked interior coordinates with grounded terminals and invert; each marked grounding resistance has increased by at most a factor $1+\epsilon$. These are precisely the diagonals in (AZ.1) for positive sites, since other sites may be statically eliminated. Scale interior masses by $1/(1+\epsilon)$, keeping terminal masses fixed. Then $\mathcal B\le B$ again. Comparing the full marked energies and minimizing shows the final response lies between $\widehat W(z)/(1+\epsilon)$ and $\widehat W(z)/(1-\epsilon)$. The graph is connected by the minor construction. Given sample bound $H$ and largest sample $Z$, (AZ.2) gives absolute sample error at most $e=Z\delta(H+1)$ before this last approximation, and the additional error is at most $(H+e)\epsilon/(1-\epsilon)$. Both bounds can be made smaller than any specified tolerance by explicit rational choices, independently of $p_+$.

For the decision about closure, use trial sample tolerances $2^{-l}$, with $H$ one above the largest target sample norm. Use the bounds just proved with approximation error $2^{-l}$, enumerate the bounded graphs and mass patterns, and impose sample error at most $2^{1-l}$ and budget at most $B$ by real algebraic feasibility. Inversion of $L_{II}$ in (AZ.1) is valid for every enumerated connected graph. If the target is in the budgeted closure, all tests succeed; if they all succeed, their actual budgeted disk witnesses converge at the samples. A failed test certifies nonmembership. A bound on $B$ for arbitrary exact inputs, and exact finite realization at every rational disk closure point, do not follow from this argument.

The family (9.6.1) also illustrates the difference between the AZ budget and a mass count at a single fixed target. In unit mass-normalized coordinates its stiffness acts on functions of the index $i$ as $I$ plus the path Laplacian with consecutive weights $i(N-i)/2$. On $i^j$ the latter has degree at most $j$ with leading coefficient $j(j+1)/2$: in the two neighbor differences the linear derivative has coefficient $i-(N+1)/2$ and the second derivative has leading multiplier $i^2/2$; higher differences have lower degree. The endpoint weights vanish at the two absent neighbors. Polynomials of degrees $0$ through $N-1$ form a basis on the $N$ sites. Thus the physical rates are $1+j(j+1)/2$ for $0\le j<N$. Their inverse sum is less than $1+\sum_{j\ge1}2/[j(j+1)]=3$. The interior mass sums to one, so $\mathcal B<4$ at every $N$ despite unboundedly many distinct massive displacement rows.

## Appendix BA. A one-parameter perturbation converts scalar closure into exact finite synthesis

Suppose the nonaffine target is in the arbitrary-wiring closure of AY and use its minimal $\Lambda,C,h$. Put $M_0=\|h\|^2>0$, $P_0=I-hh^{\mathsf T}/M_0$. For **every** $\eta>0$ the full response
\[
           W_\eta(z)=A+zD-C^{\mathsf T}(zI+\Lambda+\eta P_0)^{-1}C          \tag{BA.1}
\]
has an exact finite scalar realization with arbitrary wiring. For algebraic input and $\eta$ a graph and algebraic component values can be obtained by the graph feasibility search. Conversely, existence of these realizations along any sequence $\eta\downarrow0$ implies that $W$ is in the arbitrary-wiring closure. The perturbation leaves the coupling columns, uniform-displacement normalization and polynomial part fixed. At the level of site equations it adds a complete graph of weak positive springs. Its role is to allow exact correction of small errors in the local force equations while keeping all final spring constants nonnegative.

**A bounded transition measure.** Use the approximating sequence, the compact coordinates $y_p$, site factors $a_p$ and site measure $\mu$ of AY. Fix $t>0$. Put a mass $a_pa_q(e^{-tK_N})_{pq}/t$ on each ordered pair $(y_p,y_q)$, including $p=q$. This defines symmetric nonnegative measures of total mass at most $\|a\|^2/t$. Take a weak limit $\pi$ along a subsequence with site limit $\mu$. For this fixed $t$, (AY.1) implies
\[
           \|e^{-tK_N}V_N-V_N e^{-t\Lambda}\|_{\rm F}\longrightarrow0 .
\]
Indeed integrate the derivative of $e^{-(t-s)K_N}V_N e^{-s\Lambda}$ from zero to $t$ and use that both factors are contractions. Testing a bounded continuous function of the first coordinate alone, with and without multiplication by the second coordinate vector, gives the following equalities of measures:
\[
 \begin{aligned}
 \pi(dy,\mathbb R^r)&=t^{-1}y^{\mathsf T}e^{-t\Lambda}h\,\mu(dy),\\
 \int y'\,\pi(dy,dy')&=t^{-1}e^{-t\Lambda}y\,\mu(dy).
 \end{aligned}
\]
For the second equality, summing over $q$ gives the row of $e^{-tK_N}V_N$ times $a_p/t$; the stated norm convergence bounds the sum of absolute errors by Cauchy–Schwarz. The first follows by pairing with $h$. Thus both marginals are bounded by $L_t\mu$ for a finite constant $L_t$, and both are carried on the support of $\mu$. With $\Lambda_t=(I-e^{-t\Lambda})/t$, the outgoing integral of $y-y'$ is $b_t(y)\mu(dy)$, where $b_t(y)=\Lambda_t y-(y^{\mathsf T}\Lambda_t h)y$. On the compact support, $b_t\to b$ uniformly as $t\downarrow0$.

**Exact site moments with small force errors at every selected site.** Partition the compact support into finitely many Borel cells of diameter at most $\delta$, ignoring cells of zero mass. In the closure of each cell choose a finite positive cubature for its mass, first moments and all second moments under $\mu$. This is ordinary convex Carathéodory on the vector of evaluations of $1,y_i,y_iy_j$ on the compact cell closure intersected with the support. Write the resulting site locations and weights as $y_i,m_i$; copies at a common location may initially be distinguished. They lie in the polytope of E, have $h^{\mathsf T}y_i=1$, and recover the exact global Gram $I$. For each pair of cells $U,V$ distribute $\pi(U,V)$ on all their ordered pairs of cubature nodes according to the product of their conditional weight proportions. This includes the same-cell case. The resulting symmetric weights $d_{ij}$ are nonnegative. Diagonal weights will have zero force.

Uniformly at each node $i$ in cell $U$,
\[
           \left\|m_i^{-1}\sum_j d_{ij}(y_i-y_j)-b_t(y_i)\right\|
              \le 2 L_t\delta+\omega_{b_t}(\delta).
\]
Indeed compare with the $\mu$-average of $b_t$ on $U$, using its transition integral. Replacing the starting coordinate by $y_i$ and the destination in each cell by its cubature mean changes each difference by at most $2\delta$; the outgoing transition mass per unit site mass is at most $L_t$. The last term bounds variation of $b_t$ on the cell. Taking first $t$ small and then $\delta$ small therefore makes
\[
                   e_i=b(y_i)-m_i^{-1}\sum_jd_{ij}(y_i-y_j)
\]
arbitrarily small in **maximum** norm over the selected sites, while the Gram and all terminal nonnegativity constraints hold exactly.

**Correcting the forces.** Set $z_i=y_i-h/M_0$. The exact moments give $\sum_i m_i=M_0$, $\sum_i m_i z_i=0$ and $\sum_i m_i z_i z_i^{\mathsf T}=P_0$. Each $e_i$ is perpendicular to $h$, and $\sum_i m_i e_i=0$: for $b$ the latter identity is $\Lambda h-C\mathbf1=0$, while the edge forces cancel in pairs. Moreover $G=\sum_i m_i z_i e_i^{\mathsf T}$ is symmetric. The contribution from the target drift, before centering, is $\Lambda-\sum_i m_i\rho(y_i)y_i y_i^{\mathsf T}$, and each undirected edge contributes a symmetric multiple of its difference outer product. Centering changes nothing by the zero total force.

Use the symmetric correction
\[
       k_{ij}=-e_i^{\mathsf T}z_j-z_i^{\mathsf T}e_j+z_i^{\mathsf T}Gz_j.
\]
The moments give $\sum_jm_j k_{ij}=0$ and $\sum_jm_j k_{ij}z_j=-e_i$. For the second equality the first term gives $-P_0 e_i=-e_i$ and the other two cancel since $G$ is symmetric with range in $h^\perp$. All $|k_{ij}|$ are bounded by a fixed multiple of $\max_i\|e_i\|$ depending only on the compact set and $M_0$. Choose the preceding approximation sufficiently accurate that $|k_{ij}|<\eta/M_0$. Give distinct sites symmetric conductances
\[
                    d_{ij}+m_i m_j(\eta/M_0+k_{ij})>0 .
\]
After division by $m_i$, the added force is $\eta z_i+e_i$. The exact normalized balance is now $b(y_i)+\eta P_0 y_i$, which is precisely the drift for $\Lambda+\eta P_0$ because $P_0h=0$. Use terminal springs $m_i y_i^{\mathsf T}C_t$ and the rest of E.4. Its energy and intertwining proof uses the exact Gram and balance, and does not require any extra inequalities for shifted inverses of the perturbed matrix. This constructs (BA.1) at every argument. The static row-sum condition persists, and $W_\eta(0)\succeq W(0)$ since the stiffness perturbation is positive semidefinite. The required static rank and connectivity follow.

This also gives a two-sided computation on a stiffness line. Start at any elementary admissible $\Lambda,C,h$ with $h\ne0$, possibly outside the closure, and increase the stiffness by $uP_0$, $u\ge0$. The perturbed representation can be used even if it becomes nonminimal: on each observable subspace the uniform vector is the same $h$, so restricting $P_0$ there gives its intrinsic projection. More explicitly, the span generated by the columns of $C$ under $\Lambda+uP_0$ contains $h=(\Lambda+uP_0)^{-1}C\mathbf1$. It is invariant under $P_0$ and hence under $\Lambda$, so it is the entire original minimal space. If one parameter is exactly feasible, every larger one is feasible by adding the same complete-graph conductances to its exact site realization. If one parameter lies in the closure, every larger one is exactly feasible by the theorem. Continuity of (BA.1) makes the closure parameters relatively closed on the line. Consequently, when nonempty, their set is a closed upper interval; exact feasibility contains its relative interior above the infimum and can differ therefrom only at the infimum. On a rational starting bracket with the lower endpoint outside the closure and the upper endpoint feasible, the infimum is a computable real. Enumerate algebraic probes from a dense rational mesh, AN failures at lower probes and successful graph searches at upper probes. Pairs of such certified probes with arbitrarily small separation must appear. This avoids requiring a decision exactly at a threshold probe. Neither complete-graph correction nor the resulting interval assertion is a disk-preserving operation.

**Deciding whether the interval is empty.** There is a finite test and an effective upper bracket even if no feasible parameter is known in advance. Test for a positive atomic measure with Gram $I$ on the larger set
\[
        h^{\mathsf T}y=1,\qquad y^{\mathsf T}C\ge0 .
\]
At most $r(r+1)/2$ atoms suffice by conic Carathéodory, so feasibility and algebraic samples are effective even though this larger set need not be bounded. Necessity at any exactly feasible parameter follows from E and the invariance of $h$ and of minimality along the line. Necessity at a closure parameter follows by applying (BA.1) there. Conversely, given the finitely many site locations and weights from this test, set $d_{ij}=0$ and $e_i=b(y_i)$ in the correction formula. All balancing and symmetry identities still hold. Choosing any rational $u>M_0\max_{ij}|k_{ij}|$ gives positive conductances and realizes $W_u$. Thus the test decides whether any nonnegative perturbation is feasible. In the nonempty case the closure threshold is a computable real without any supplied bracket: use zero as a lower bound, the constructed feasible upper bound, and the dense search just described. If the threshold is zero, positive feasible probes arbitrarily close to zero suffice with that fixed lower bound. This locates the remaining possible disagreement between approximation and exact finite arbitrary-wiring synthesis at one endpoint on each such line.

For a strict check on the force correction take three equal site weights $1/3$, use the coordinates $y_i=(1,z_i)$ with $z_i$ the three vectors of length $\sqrt2$ spaced at $120$ degrees in the plane. Their second moment is the three-dimensional identity. Take $h=(1,0,0)$, $\Lambda=\operatorname{diag}(1,2,8)$ and constant total coupling $C\mathbf1=h$. With $d=0$, the target drift on the last two coordinates is $\operatorname{diag}(1,7)z_i$. Orient the first vector along the second coordinate of that plane (the eigenvalue-7 direction). The correcting pair rows are $k_{ij}=-z_i^{\mathsf T}\operatorname{diag}(1,7)z_j$. For the two sites with last coordinate $-1/\sqrt2$, this is $-2$, while for the other two pairs it is $7$. Thus taking $u=3$ gives positive pair weights $1/9,10/9,10/9$; direct force summation gives the shifted drift $\operatorname{diag}(4,10)z_i$ after division by $1/3$. For a minimal nonnegative observation choose three terminal columns with first entry $1/3$ and last two coordinates equal to $z_i/12$ in column $i$. They sum to $h$, are independent, and each terminal coupling at a site is at least $1/4$. This checks a case where a signed correction alone would require a negative spring.

### BA.1. Two ports admit a disk for every sufficiently large feasible-direction shift

At two ports the question whether *some* nonnegative shift in (BA.1) has a disk has a complete elementary answer. Suppose the original data satisfy the spectral, static rank and polynomial checks and $h\ne0$. Require
\[
 C_1^{\mathsf T}C_2\ge0,\qquad
                   C_i^{\mathsf T}h>0\quad\text{for every nonzero }C_i.
\]
These are necessary for any shift and sufficient for a disk at **every sufficiently large shift**, with a computable onset. Necessity follows from nonnegative physical couplings, the positive mass-normalization vector on every massive component, and the invariance of $h$ under the shifts. If only one column is nonzero its scalar spectral residues give private mass leaves, and the static rank supplies the interterminal connection. We give the argument for two active columns.

First consider general two-port data with rates in increasing order, slow cross residue $c_1>0$, and cross residues $c_j$ at the other rates. If there is only one rate use C. In addition to the elementary conditions, a sufficient test is
\[
   \sum_j c_j\ge0,\qquad
   c_1\ge \sum_{j\ge2,\ c_j<0} (-c_j)
                          \frac{\lambda_s-\lambda_j}{\lambda_s-\lambda_1}.
                                                               \tag{BA.2}
\]
To construct the sign-compatible decomposition of U, take demands $-c_j$ at negative faster rates and capacities $c_l$ at positive faster rates. Cover demands using available faster capacities until the demands or these capacities are exhausted. An earlier positive rate covers an amount $b$ of a later demand with a two-rate constant-numerator term using capacity $b$. For a positive rate $l>j$ use instead the three rates $1,j,l$. Their positive constant-numerator term consuming an amount $b$ at the negative rate uses slow capacity $b(\lambda_l-\lambda_j)/(\lambda_l-\lambda_1)$ and fast capacity equal to the rest, by partial fractions. Take each step just large enough to exhaust one demand or one faster capacity. All fractions at the later rate are strictly positive. The slow cost of all three-rate terms is bounded by the right hand sum in (BA.2). If faster capacities run out, fill the leftover demands with two-rate terms from the slow rate. The total slow cost in this case is exactly total demand minus the sum of the original faster capacities, at most $c_1$ by the first inequality. Any unused positives use one-rate stars. All signs are compatible, so U allocates the *full* matrices including both diagonal budgets and realizes the terms in parallel disk strips. This sufficient criterion includes arbitrary signs among the faster residues.

Apply this construction to $\Lambda_u=\Lambda+uP_0$. For $r\ge2$ the smallest eigenvalue is bounded above by $h^{\mathsf T}\Lambda h/M_0$. All remaining eigenvalues lie between $u+\lambda_{\min}(\Lambda)$ and $u+\lambda_{\max}(\Lambda)$, by the min-max principle and the spectrum of $uP_0$. At large $u$ the slow eigenvector tends, up to sign, to $h/\sqrt{M_0}$: its bounded Rayleigh quotient implies $\|P_0 v\|^2=O(1/u)$ for a unit slow vector $v$. The resulting slow cross residue therefore tends to $(C_1^{\mathsf T}h)(C_2^{\mathsf T}h)/M_0>0$. The total of all absolute cross residues is at most $\|C_1\|\|C_2\|$ by Cauchy–Schwarz on the spectral projections. The ratio in (BA.2) tends uniformly to zero for faster indices, while the total signed cross sum is the fixed leading Gram entry. The static rank, row sums and polynomial part were checked in BA. Hence both tests eventually pass. For $r=1$ there is no change along the line and the one-rate construction applies. An effective integer onset can be found for $r\ge2$ by testing integers $U$ until (BA.2) and simplicity and strict positivity of the slow cross residue hold for all $u\ge U$: ordered distinct eigenvalues, real orthogonal spectral projections and the cross conditions with their positive denominators are definable with finitely many real polynomial constraints, including possible faster multiplicities. The limiting estimates prove termination. This is a disk conclusion at large shifts; the argument supplies no monotonicity assertion at smaller shifts.

## Appendix BB. A simultaneous planar sign test survives arbitrary disk sample limits

Write $F(z)=(zI+\Lambda)^{-1}C$ in minimal coordinates of dimension $r>0$. If the target belongs to the disk closure at the samples of Q, there are $q\le r(r+1)/2$ row vectors $u_i^{\mathsf T}$ with the following properties.

1. $\sum_i u_i u_i^{\mathsf T}=I_r$.
2. Each row $u_i^{\mathsf T}F(z)$ is entrywise nonnegative and componentwise nonincreasing on $z>0$.
3. At each $z>0$, for every selection of $k\ge1$ of these rows, **every** linear combination of the selected rows has at most $2(k-1)$ cyclic sign changes after zeros are omitted.

AG already obtains the common-row sign condition for an exact disk, including a larger frequency range reaching towards the first pole. The assertion here is that one common frame, with monotonicity on positive frequencies, survives sample limits even when masses escape into the terminal part. This is a terminating necessary test on the full rational input. Pad with zero rows to the indicated bound, quantify over the finitely many selections and over real frequencies, scales and coefficients, and exclude strictly alternating subsequences of length $2k$ for each selection. In a cyclic vector the length criterion applies for $2k\le n$; larger selections require no sign test. For $k=1$ include both choices of initial sign. All rational denominators have known positive sign on the frequency domain. Finite real quantifier elimination applies. A failed test excludes even approximation at the $2s+3$ positive samples of Q, with no assumption on physical order.

**Physical rows and signed injections.** For one actual graph and frequency $z$, the mass-normalized rows of $(zI+K)^{-1}B$ are the positive interior sites' transfer rows multiplied by their positive mass square roots. They are nonnegative and nonincreasing by inverse positivity and the derivative $-(zI+K)^{-2}B$. Any linear combination of $k$ selected rows is generated by at most $k$ signed interior injections with terminals clamped. The signed component and rim argument of Z gives the bound $2(k-1)$ directly with those selected sites. It applies in the original disk before static elimination. Include in addition one constant row $\sqrt{m_t}e_t^{\mathsf T}$ per positive terminal mass. Adding one such coordinate to a vector can increase its cyclic sign variation by at most two: only the two transitions incident to that position can be new after zero entries are skipped. This proves the same bound for mixed selections containing at least one interior site. A selection of $k$ terminal rows alone has at most $k$ nonzero entries, which suffices for $k\ge2$, and one row has zero changes.

**Extracting one family for all frequencies.** For any finite list $x_1,\ldots,x_m>0$ concatenate each physical row across that list. The Gram matrix of the resulting columns has blocks
\[
  H(x,y)=\frac{W(x)-W(y)}{x-y},\qquad H(x,x)=W'(x).
\]
Indeed these blocks equal $D+B^{\mathsf T}(xI+K)^{-1}(yI+K)^{-1}B$. For a sequence of graphs approaching the samples of Q, every such block tends to its target value, including the derivative blocks. In the measure coordinates of Q and AY the integrand is $\lambda(1+\lambda)/[(x+\lambda)(y+\lambda)]$, with limits zero at the zero-rate end and one at the infinite-rate end. The latter is precisely the contribution of direct terminal mass. Weak convergence therefore suffices, even when the individual proper residues diverge.

Thin each graph's concatenated rows by conic Carathéodory applied to their outer products. At most $nm(nm+1)/2$ rows, with positive rescalings, retain the whole block Gram matrix. All sign conditions on subsets and all componentwise inequalities at the listed frequencies survive. Pad with zeros. Bounded Gram trace bounds every retained row, so a subsequence limits to a factor of the target block Gram. These sign conditions are closed: a violation at a limit uses a fixed combination with strict signs on the witnessing subsequence, hence persists nearby.

Let $d$ be the number of positive diagonal entries of the target $D$, and use its $d$ nonzero square-root rows $D_*$. The canonical target factor at frequency $x$ is $\Phi(x)=[D_*;F(x)]$ with vertical concatenation. Its columns over all $x>0$ span $\mathbb R^{d+r}$. Indeed a left annihilator first annihilates $D_*$ by the limit at infinity, then annihilates each residue projection of $C$ by partial fractions, hence is zero by minimality. Choose a fixed finite spanning list (rational frequencies suffice by continuity). On any list extending it, equality of Gram matrices means the extracted factor has the form $U\Phi(x)$ for a common isometry $U$. To see this, assign each canonical column to its extracted counterpart and use equality of norms of all linear combinations. Thin once more, this time retaining the identity Gram of the rows of $U$. This gives a bound $(r+d)(r+d+1)/2$ **independent of the list**, and rescaling a retained row preserves all the conditions. The padded isometries form a fixed compact set. Any finite collection of frequency constraints can be imposed at once by including all its frequencies and the spanning list. Closedness and the finite intersection property give a single isometry satisfying every constraint.

Write its rows' constant terms as $a_i$ and their proper rows as $b_i(x)$. Taking $x\to\infty$ gives $a_i\ge0$, and monotonicity yields $b_i(x)\ge0$. Isometry on the two orthogonal feature blocks implies $\sum_i a_i^{\mathsf T} b_i(x)=0$. Every summand is nonnegative entrywise, so each row with nonzero constant has zero proper part at every frequency. Its proper coefficient vector vanishes by minimality. The remaining rows therefore give the identity on the proper space and inherit the physical inequalities. A final conic thinning of their identity Gram gives the stated bound. This extraction does not assert that the rows after thinning still satisfy the force equations on a disk.

**Strict separation with four terminals and a full-rank leading moment.** Conditions 2–3 also hold for the rows $u_i^{\mathsf T}C$ by multiplying by $z>0$ and sending $z$ to infinity (only nonnegativity from condition 2 is used here). Thus the leading Gram $S=C^{\mathsf T}C$ has a nonnegative factor with the subset sign bound. With the four boundary labels in numerical order take four unit masses and terminal-spring rows
\[
 B=\begin{pmatrix}2&0&1&0\\1&0&2&0\\0&2&0&1\\0&1&0&2\end{pmatrix}.
\]
Join the four masses successively by unit springs so $K=3I+L_{\rm path}$. Put a spring of stiffness ten on each of the four terminal rim pairs and take zero terminal masses. This rational input is realized with arbitrary wiring. Its leading Gram has positive entries at $13,24$ and zero between the two pairs. In *any* nonnegative Gram factor a row seeing both $1,3$ and a row seeing both $2,4$ must exist. The zeros force each of those rows to vanish on the other pair. Their difference has four cyclic sign changes, violating the two-source bound. The rank-only test (Z.1) at rank four puts no restriction on four signs.

There are even such exclusions with **all** entries of the leading Gram strictly positive. Replace $B$ by $(1-\varepsilon)B+(3\varepsilon/4)\mathbf1\mathbf1^{\mathsf T}$, keeping $K$ and the rim fixed; the row and column sums stay three. The class of four-column leading Grams obeying the frame constraint just used is closed: for any bounded converging sequence, thin the factor to at most ten rows using the four-column outer products, then use bounded trace and closedness of the signs. The displayed Gram is outside, so every sufficiently small rational $\varepsilon>0$ still fails. For example take $\varepsilon=1/1000$. The new leading Gram is $(1-\varepsilon)^2 S+\frac94(2\varepsilon-\varepsilon^2)\mathbf1\mathbf1^{\mathsf T}$. Both matched entries exceed three, all four mixed entries are below $1/200$, and all diagonal entries are at most five. In a ten-row nonnegative factor a row must have its $1,3$ product above $3/10$, hence both entries exceed $1/10$ since every entry is at most $\sqrt5$. Its entries on $2,4$ are below $1/20$ by the mixed bounds. A second row has the reverse inequalities. Their difference again has four changes. For every $0\le\varepsilon\le1$ and $z\ge0$, the proper matrix $B_\varepsilon^{\mathsf T}(zI+K)^{-1}B_\varepsilon$ is nonnegative with row sums $9/(z+3)\le3$. Hence the absolute off-diagonal entries on the rim are at least ten and the opposite-pair entries are at most three. The signed one-by-one and both noninterlaced two-by-two circular-minor inequalities hold at every frequency: each two-by-two comparison is a product of two rim entries against the product of the two opposite entries. BB excludes these inputs from the disk sample closure despite these pointwise inequalities and even though the proper matrix is strictly positive at every finite positive frequency (the path is connected).

## Appendix BC. Exact three-terminal synthesis for any number of entrywise nonnegative residues with sufficient rim stiffness

Let $n=3$. Let the distinct rates be positive and every nonzero residue $R_j$ be positive semidefinite and entrywise nonnegative. With the polynomial part free, **all** these complete proper matrix functions have disk realizations, with exactly $r=\sum_j\operatorname{rank}R_j$ positive interior masses and at most $r$ further massless vertices. There is also a computable triple of nonnegative algebraic numbers $a_{12},a_{23},a_{31}$ depending only on the proper data. For every fully specified input passing the static row-sum and terminal-mass checks and satisfying $-A_{ij}\ge a_{ij}$ on the three pairs, the same size bound and exact algebraic synthesis apply. This result permits arbitrary coincidences of terminal proportions at different poles. The hypotheses concern individual residues; networks can have signed cross residues as well.

**A continuously varying three-terminal static mesh.** Take a fixed plane triangle, identify probability triples with points using barycentric coordinates, and consider a fixed number $l$ of labelled points $p_i$ in its open interior, possibly coincident. There exists a static disk with one interior vertex at each *distinct* point and with harmonic terminal rows exactly $p_i$ in barycentric coordinates. Moreover its grounded Green matrix, read on the $l$ labels and repeating entries for coincident labels, can be chosen **continuous in all the positions, including collisions**. Here the Green matrix is the inverse of the grounded mesh stiffness before adding any masses or pendant springs. We give the details because continuity allows the measured modal rows to be matched exactly at finite stiffness.

Use the three corners and the distinct sites as mesh vertices. For a configuration $p$ lift those vertices to the heights of the convex function
\[
                 f_p(x)=\|x\|^2+\sum_{i=1}^l\|x-p_i\|.
\]
Use the polygonal subdivision projected from their lower convex hull. To a vertex $v$ associate its closed polygon of supporting slopes
\[
   P_v=\{g\in\mathbb R^2:g\cdot(w-v)\le f_p(w)-f_p(v)\text{ at every vertex }w\}.
\]
Equivalently it is the region on which $g\cdot v-f_p(v)$ is maximal among the vertex affine functions of $g$. These cells partition slope space with disjoint interiors. Every interior site's cell contains a unit disk, because one summand at that site has the unit disk of subgradients there. A supporting slope of $f_p$ at another vertex gives strict support away from that vertex thanks to the squared norm. In particular every vertex is exposed, including the corners. Interior cells are bounded: the three corner inequalities bound $g$ in all directions for an interior $v$. The bound is uniform for positions in any fixed compact subset of the open triangle, since the distances to its sides are bounded below and the heights are bounded.

Whenever a site's cell and another vertex cell share a positive-length side, draw their primal edge with conductance equal to that length divided by the distance between the vertices. Only edges with an interior endpoint use this rule; use unit springs on the three rim pairs. The primal edges are noncrossing edges of the projected lower hull. Indeed slopes in the relative interior of a shared side expose the segment joining the two vertices, and projected lower faces form a subdivision of the triangle. The outward normal of a site-cell side towards a neighbor $w$ is $(w-v)/\|w-v\|$. The sum over sides of length times outward unit normal is zero, by rotating the oriented edge vectors of the closed polygon. Thus both affine coordinate functions are harmonic at each site. The mesh is connected: all edges of the projected subdivision are present, and each interior vertex is a vertex of this subdivision. Equivalently any interior-only connected component would have constant values of both coordinates by harmonicity and the maximum principle, incompatible with a bounded site cell having positive-length sides in distinct directions. The grounded matrix is invertible and its harmonic rows are the barycentric coordinates. This construction uses the ordinary lower-hull and planar polygon identities; it does not require a smooth dependence of any particular triangulation.

Here is a convergence proof for the Green matrix. Take any convergent sequence of labelled positions remaining in the interior. Pass to subsequences with fixed label coincidences and face adjacencies. Group sites by their limiting positions. The bounded convex polygons of a group's sites have Hausdorff limits on a further subsequence. Each limit still contains a unit disk: the disk centers are bounded by the uniform cell bound. Limit cells from distinct labels representing distinct sites along this subsequence have disjoint interiors; for convex sets with interior, a compact subset of the interior of a limit is eventually in the sets, by the supporting half-space description or by enclosing it in interior simplices. Corner cells can be intersected with a fixed large square containing all the interior cells strictly inside it. The clipped corner cells retain interiors, by strict support for the corners, and converge to the clipped corner cells of the limit configuration: the corner inequalities converge, and every point of strict inequality in the limit remains in the sequence. Coincident site inequalities with distinct labels do not affect this corner argument.

The limit polygons within a group partition the single cell of the merged vertex. Inclusion follows by taking limits in the slope inequalities. At an interior slope of the merged cell, the affine maximum is strictly larger than the maxima for other groups, so for large indices some member of the group attains it; closure then covers the cell boundary as well. When two limit polygons share a segment of positive length, their common side lengths converge to that segment length. For detail, a compact subsegment of its relative interior avoiding the finitely many subdivision vertices has a neighborhood meeting only the two polygons. On opposite sides, nearby interior points eventually belong to the respective approximating polygons. In a smaller neighborhood only these two approximating polygons can occur by Hausdorff convergence. Their separating line must therefore pass arbitrarily close to each end of the subsegment (use points on both sides of each end), proving the lower bound on length. The reverse bound follows by taking limits of the two side endpoints. The same argument handles clipped corner cells for edges with an interior endpoint. A pair sharing at most a point has shared length tending to zero, again by the endpoint argument, counting missing sides as zero.

Within a group the graph joining cells with positive limiting shared side is connected: a generic segment in the convex merged cell between interior points crosses sides and avoids subdivision vertices. Its corresponding primal edges have conductance tending to infinity since the site distances tend to zero. Between distinct groups the *sum* of conductances converges to the prescribed merged-edge conductance: the lengths partition their common macroscopic side and the denominators tend to the distance of their two positions. This applies also to a group and a corner. For two corners the direct rim weight was fixed separately.

To read off Green convergence, attach a separate labelled leaf by a unit spring at each point and put zero displacement on the corners. Minimize the static spring energy with the leaf displacements fixed. Minimizers lie between the minimum and maximum of zero and the specified leaf values by the maximum principle. Their energies are bounded by a trial with all mesh vertices zero. Thus every limit of minimizers ties each group along the diverging edges. The nonnegative energies have lower limit at least the merged minimum by the between-group limits. Conversely the merged minimizer, assigned constantly to each group, gives the matching upper bound. If $H$ denotes the site Green matrix read on labels, the leaf stiffness is $(I+H)^{-1}$: the vector of leaf currents produces mesh displacements $H$ times that vector, and the unit leaf springs add the same vector of displacement drops. The merged leaf stiffness is positive definite, so convergence of these quadratic forms implies convergence of $H$ by inversion. Every subsequence admits this argument with the same merged limit, proving continuity.

**Exact calibration of the proper response.** First prescribe $l$ distinct rates $\lambda_i$ with rank-one residues $b_i b_i^{\mathsf T}$, $b_i\in\mathbb R^3$ strictly positive. We represent the modal factors as columns; physical terminal coupling matrices below have their transposes as rows. Use trial parameters $(\tilde\lambda_i,\tilde b_i)$ in a small closed Euclidean ball about the desired parameters, retaining positivity and strict rate order. Put
\[
 s_i=\mathbf1^{\mathsf T}\tilde b_i,\quad
 p_i=\tilde b_i/s_i,\quad
 \sqrt{m_i}=s_i/\tilde\lambda_i,\quad g_i=\sqrt{m_i}\,s_i .
\]
Scale all mesh springs by $1/t$ for $t>0$. At each labelled point add one private leaf with mass $m_i$ and a spring of stiffness $g_i$. Distinct leaves at a coincident point can be put in different directions in a single incident face. Write $P$ for the matrix of barycentric rows, $G=\operatorname{diag}(g_i)$ and $M=\operatorname{diag}(m_i)$. After eliminating the mesh vertices the stiffness on the leaves and their positive terminal coupling matrix are respectively
\[
             J=(G^{-1}+tH)^{-1},\qquad JP .
\]
In fact with prescribed terminal displacement $x$ the unloaded mesh gives values $Px$ at the points. Currents from the leaves add displacements $tH$ times the current vector there; their private springs add drops $G^{-1}$ times the same vector. This proves both formulas, also for repeated positions. Hence the mass-normalized matrices are $K=M^{-1/2}JM^{-1/2}$ and $B=M^{-1/2}JP$.

They extend continuously to $t=0$ on the whole trial ball, uniformly there by compactness and the proved continuity of $H$. At zero, $K$ is the diagonal of the trial rates and $B$ has the trial modal rows. For all sufficiently small positive $t$, $K$ has distinct ordered eigenvalues uniformly separated. Choose the unit eigenvector for rate $i$ by normalizing the spectral projection of the $i$th coordinate vector; the norm is uniformly close to one. The map $T_t$ from the trial data to the ordered eigenvalues and the columns $B^{\mathsf T}v_i$ is continuous, and converges uniformly to the identity on the ball. If $x_*$ is the target center and $\sup_x\|T_t(x)-x\|$ is smaller than the ball radius, $x\mapsto x_*+x-T_t(x)$ maps the ball into itself. Brouwer's fixed point theorem supplies $T_t(x)=x_*$ at a **positive, finite** mesh scale. No pole is introduced by a mesh vertex. This gives the exact matrix proper part at every frequency with one mass per simple mode, even if normalized modal vectors coincide. All terminal and interior displacements used in the construction are scalar.

**Arbitrary ranks and fully prescribed inputs.** Each three-by-three positive semidefinite, entrywise nonnegative residue has a factorization into exactly its rank in nonzero nonnegative outer products, at most one of which has three positive entries. To see this, a zero diagonal deletes its coordinate, and the two-coordinate assertion follows from ordinary Cholesky with a positive pivot. For three positive diagonals normalize to unit diagonal. Pivot at the index complementary to the largest off-diagonal correlation. The off-diagonal of the two-by-two Schur complement remains nonnegative: it subtracts a product of two numbers in $[0,1]$ from a number at least as large as either. The Schur complement is positive semidefinite. The pivot column is nonnegative, and the residual decomposition uses only the other two indices. Rescale back to the original coordinates. All steps preserve rank accounting and algebraicity.

Use the mesh construction for all three-entry factors; there is at most one at each rate. Each remaining factor $bb^{\mathsf T}$ at rate $\lambda$ needs only one private mass $(\mathbf1^{\mathsf T}b/\lambda)^2$ attached by springs $\sqrt m\, b_t$ to its one or two active terminals. Place the one-terminal leaves in terminal sectors and the two-terminal stars in parallel strips along their respective sides of the boundary triangle. These strips can be reserved outside the core drawing, which meets them only at the terminals. If there is no triple core, add a static terminal triangle for connectivity. The construction has exactly the indicated number of masses, which is the lower bound from (7), and at most one massless mesh site per triple factor. Rim springs or triangle edges can always be drawn just inside the disk so that only terminals touch its boundary.

For algebraic input, enumerate the finitely many simple disk graphs and mass patterns within these vertex counts, matching the proper part with the constant term free by the fixed-graph real algebraic method. The proof guarantees a hit and hence algebraic component values; it does not require computing a Brouwer fixed point numerically. Read $a_{ij}=-A^{\rm core}_{ij}$ from a returned realization (including the boundary stars). For a prescribed $A$ satisfying the inequalities in the statement, add the three stiffness differences along the rim where positive. The static row sums $A\mathbf1=\sum_j R_j\mathbf1/\lambda_j$ force the desired diagonal once the off-diagonals match. Put the prescribed masses $D$ on the terminals. This constructs the full input. The sufficient rim triple depends on the chosen realization and need not be the least possible. In particular the argument does not decide every input below that triple.

For example prescribe rates $1,2,5$ and the respective three-terminal modal columns $(2,1,1)^{\mathsf T},(4,2,2)^{\mathsf T},(1,2,4)^{\mathsf T}$. The first two coincide in barycentric position at $(1/2,1/4,1/4)$ and the third has a different position. The theorem gives an exact three-mass disk with at most three massless vertices for these three matrix residues and a suitable constant term. The proof uses separate leaf currents even when their mesh positions coincide; identifying the two massive leaves would lose an observable pole.

**Several triangular regions in the prescribed terminal order.** The construction also applies on any triangulation of the boundary polygon. For each rate test whether its residue splits into positive semidefinite, entrywise nonnegative matrices supported on triangulation faces. This is finite real feasibility for each of finitely many triangulations; pair and singleton terms may be assigned to either incident face containing their labels. Use BC on the three corners of each nonempty face, join the disks in their designated faces, and connect the polygon along its sides as necessary. Parallel springs between the same terminals add. The resulting proper function is exactly the sum, and the computed constant coefficient is achievable together with any additional nonnegative stiffnesses on triangulation edges. In particular, if the proper support graph (pairs occurring in some residue) is a noncrossing union of triangles and edges whose distinct maximal cliques share at most one vertex and form a block graph, the face test for entrywise nonnegative residues is automatic. Here a block graph consists of cliques joined at cut vertices, component by component. The cliques extend to faces or edges of a common triangulation since the labels are in convex position and their sides do not cross.

To verify the last statement, peel a leaf clique at its cut vertex $v$. Let $X$ be the other vertices of that clique, with residue submatrix $H$ on $X$ and column $b$ from $X$ to $v$. All other columns at $X$ vanish. Positive semidefiniteness gives $b\in\operatorname{im}H$. Allocate the block on $X\cup\{v\}$ with diagonal $b^{\mathsf T}H^\dagger b$ at $v$ and the given $H,b$ elsewhere. It is positive semidefinite by completing the square; the remaining matrix is positive semidefinite by minimizing over $X$ in the original form. No other off-diagonal changes, so both pieces stay entrywise nonnegative. Their ranks sum to the old rank by the same square completion. Isolated cliques need no splitting. Repeating independently at every rate proves the face condition and retains the lower bound $\sum_j\operatorname{rank}R_j$ as the exact minimum mass count for this proper projection.

## Appendix BD. Static marked closure is sufficient for exact synthesis at a fixed mass budget

Use the elementary target hypotheses of Q, in particular $W(0)\mathbf1=0$ and $\operatorname{rank}W(0)=n-1$. Fix $p$. If the Q sample vector is a limit of disks with at most $p$ interior positive masses, there exist a **connected finite marked Laplacian** $S$ with $n$ prescribed outer labels and $j\le p$ interior labels, and a diagonal nonnegative mass matrix on those marks, with the following two properties.

* Their pencil gives exactly $W$ after eliminating the $j$ interior labels.
* $S$ is a limit, with all pair stiffnesses finite, of static marked responses of disks with the same $n$ outer labels in order and the same $j$ distinct interior labels.

No bound is imposed on the masses or springs along the sequence. In particular if finite connected marked responses in these purely static closures all admit finite static disk synthesis (real parameters suffice), every such dynamic sample limit admits exact disk synthesis within the same mass budget. Under that static hypothesis, Q's budgeted nonmembership procedure and graph enumeration together **decide** Q18 with budget $p$ and give algebraic parameters on acceptance. This implication uses attainment for static limits with real entries, since a rational dynamic target need not specify rational individual marked weights.

**Compactification of a finite list of sites.** Pass to a subsequence of fixed positive-site count and label the sites. In each graph first eliminate every massless interior coordinate statically. The resulting graph on these sites and the terminals is a complete list of possible pairs with individual stiffnesses in $[0,\infty)$, including zeros. Pass to limits in $[0,+\infty]$ of every such stiffness and every retained mass. Merge each connected class of pairs with infinite limiting stiffness. Pairs between classes now have finite limits, and their parallel stiffnesses add. A class having any infinite limiting mass must be clamped to zero in the limiting positive-frequency problem; every other class has mass the finite sum of its site limits.

Here is the energy justification, also at terminals. At any fixed positive frequency the response matrices converge to $W(z)$ by Q's exposing measure argument. Consequently the minimizing energies are bounded for each fixed terminal drive. Maximum and minimum principles put their displacements between $\min(0,\min x)$ and $\max(0,\max x)$. Along convergent subsequences their limits agree on each infinite-stiffness class and vanish where a mass diverges. Taking drives which distinguish any two terminals and drives nonzero at each terminal shows no merged class contains two terminals or contains both a terminal and an infinite mass. The energy lower limit is bounded below by the merged constrained minimum, retaining all finite terms between classes. For the reverse bound assign any merged minimizer to its entire class, identically zero on clamped classes. Every infinite-limit term is then identically zero before passage to the limit, and all remaining terms converge or have zero drop inside a class. This gives equality with $W(z)$ for all $z>0$.

Now take $z\downarrow0$ *after* the preceding limit. The finite constrained minimum tends to the static minimum with the same clamped zero classes. Indeed the static energy is a lower bound and any static minimizer gives the upper limit on adding the finite masses. With constant unit terminal drive the target static energy is zero. Thus no terminal can have a path of positive limiting springs to any clamped class, since a zero-energy displacement must be constant along such a path. Among the other classes, every terminal belongs to the same spring component: otherwise independent terminal constants on the separate components would give additional static null vectors. Keep this component alone. Eliminate any nonterminal classes with zero finite mass statically, retaining as marks the remaining interior classes and all terminals. The resulting $S$ and the summed masses have the first asserted property, with at most $p$ positive interior marks.

**Returning to marked disks.** Choose one representative of each retained class: its original terminal if it has one, otherwise one of its original positive site labels. In the original disks set all masses to zero and use just these representatives as marks. Each is already an allowed distinct label in the appropriate part of the disk. For prescribed displacements on them, minimizing the original static energy is equivalent to first eliminating the original massless sites, then minimizing on the unselected sites of the finite marked graph. The same compactness and constant-recovery argument shows convergence of these static energies to those on the merged classes with those displacements prescribed. There is no mass constraint in this calculation. Components outside the retained spring component have no prescribed marks and can be assigned independent constants. The resulting limit is exactly $S$, proving the second assertion. If the static limit is attained by a finite disk, restore the summed masses only at its marks. The full rational identities on this finite graph then admit algebraic sampling as usual.

Two unconditional consequences delimit what an approximation-only obstruction would require.

1. Without crossing restrictions the finite marked graph $S$ itself is an allowed static synthesis. Thus exact arbitrary-wiring feasibility with at most $p$ massive sites is closed at every target satisfying the static checks in Q, in its finite sample topology.
2. As already proved in Q, if disk approximants use a bounded number of **all** vertices, their limit is attained by a disk of at most that size. In this case work in a subsequence on one fixed disk graph without first eliminating the massless vertices. The first compactification proof applies unchanged, and the spring graph of the surviving component is obtained by contracting connected infinite-stiffness classes and retaining positive finite edges. These minor operations preserve a disk embedding with the terminal order: the classes are disjoint and each contains at most one terminal. A small tree neighborhood meeting the boundary only near that terminal effects each contraction locally; loops have zero energy and parallel edges can be combined. Massless sites can be kept in that graph. In particular, for a fixed vertex bound a rational target failing all the graph feasibility tests has a strictly positive sample distance from all disks in the bound. A positive rational lower bound on that distance is computable by real quantifier elimination on the bounded graph list.

For fixed $p$ this leaves a concrete static question about limits with finitely many retained marks and unbounded unmarked wiring. It also explains why divergent masses alone in a bounded graph cannot give a counterexample to exact disk attainment under the rigid-translation and static-rank conditions.

## Appendix BE. A spherical obstruction for static marked closures with three outer terminals

Let $S$ be a connected static marked Laplacian on three outer terminals and any number of designated interior sites. Write $S_{IT}=-B$, retaining **all** these marks in $S$. Add arbitrary real diagonal entries on the interior block and denote the resulting block by $H$. The diagonal adjustments here test a symmetric matrix; they are not additional physical components. The following simultaneous **strict** tests exclude $S$ even from the static closure used in BD.

* $H$ is invertible and has exactly one negative eigenvalue.
* Every off-diagonal entry of $S_{TT}-B^{\mathsf T}H^{-1}B$ is strictly positive.
* Among the rows of $H^{-1}B$ there is one strictly positive row and another with a strictly negative coordinate.

These tests use only the marked entries. Existence of a diagonal satisfying them is decidable by real quantifier elimination. Strictness makes the obstruction applicable to limits. One may first eliminate untested interior marks statically, or with prescribed nonnegative diagonal additions at them, retaining the three outer labels. The latter elimination has a positive definite pivot provided every eliminated component is grounded by a mark or the additions.

**Proof.** In a prospective realization, include a rim triangle and complete the disk to a simple triangulation keeping that triangle as the exterior face. For precision, first take distinct edges with the same endpoints in parallel as one in an existing arc, and include the rim in an empty boundary collar. If an edge between the same outer endpoints is already present away from the rim, subdivide it by a degree-two vertex with double stiffness on each half, so the rim edge can be added as a distinct simple edge. Nontriangular face walks, including repeated corners, can be completed using the collar construction of AV: introduce a cycle of distinct corner vertices inside each such face, triangulate the collar, and cone its inner cycle. Take all added edges positive with stiffness tending to zero. All added massless subgraphs attach to original vertices, and their Schur correction to the marked form tends to zero, by bounded trial potentials or homogeneity before the remaining original elimination. A simple triangulation with exterior triangle and at least four vertices is a maximal planar sphere graph and is 3-connected. Equivalently one may triangulate first with a new vertex in any triangular face requiring subdivision. The strict conditions continue to hold on some such triangulation. This also proves the reduction from a marked limit by first taking a sufficiently close member of the sequence.

On this finite graph apply the specified diagonal shifts to the interior marks. The unmarked Dirichlet block is positive definite. Eliminate it to obtain the perturbed marked matrix, then eliminate $H$. Add actual strictly positive weights on the three rim edges equal to the three off-diagonal entries of the resulting terminal block. This cancels its off-diagonals. Adjust the three terminal diagonals to make that block zero. The full symmetric matrix has negative off-diagonal entries exactly on graph edges, corank three and exactly one negative eigenvalue, by congruence in the two Schur eliminations. Choose the kernel basis with identity terminal values. Its three-vectors at the interior marks are the rows of $H^{-1}B$.

Lovász and Schrijver prove that on a 3-connected planar graph the normalized rows of **any** such kernel basis form a proper embedding on the sphere, with graph edges drawn as shortest great-circle arcs. The three rim unit basis vectors enclose the positive spherical octant on one side. The strictly positive row lies in that open side; a row with a negative coordinate is on the other side. This is impossible: the rest of the triangulation after the three outer corners are excluded is connected when nonempty. For example its interior triangles can be traversed across interior edges along any generic curve in the disk between interior vertices; each such crossed edge has an interior endpoint since the only three corner-to-corner edges belong to the rim. The interior endpoints and the other interior vertices in successive triangles form connected paths. Thus the graph inside the rim cannot occupy both complementary regions of its spherical image. This proves the obstruction. [Lovász and Schrijver, *On the null space of a Colin de Verdière matrix*, theorem and hypotheses](https://www.numdam.org/articles/10.5802/aif.1703/)

**An exact five-mark case beyond proportionality.** Use the notation of AB with $w=w_{xy}>0$, every $f_i,g_i>0$, and $r_i=g_i/f_i$. Necessarily
\[
  w\,w_{ij}\ \ge\ \frac{g_i g_j}{\max_k r_k}
       \quad\text{for some pair }i,j,\qquad
  w\,w_{ij}\ \ge\ f_i f_j\min_k r_k
       \quad\text{for some pair }i,j.                         \tag{BE.1}
\]
The two witnessing pairs may differ. In particular, **if at least two of the three ratios coincide, (AB.1) is necessary and sufficient**, and a single additional unmarked site suffices on acceptance. The statement holds at the level of static closure as well as exact synthesis.

For the first inequality, suppose every pair strictly fails it. Choose $a>\max r_i$ close enough that all $w\,w_{ij}<g_i g_j/a$. In the two-site block take the free diagonals $d>0$ at $x$ and $-wa$ at $y$, with off-diagonal $-w$. Its determinant is negative. The extension row at $x$ has entries $(wa f_i-wg_i)/(w^2+dwa)>0$, and the row at $y$ has entries $-(w f_i+d g_i)/(w^2+dwa)<0$. For large $d$, the off-diagonal entries of the terminal Schur complement tend to $-w_{ij}+g_i g_j/(wa)>0$. BE now excludes even static approximation. Interchanging $x,y$ gives the second test. If the maximum ratio occurs twice, each pair contains a maximum-ratio label, so $g_i g_j/\max r=\min(f_i g_j,g_i f_j)$ on every pair. If the minimum occurs twice, the second lower bound equals this minimum product on every pair instead. AB's explicit construction works for both cases. For example take $w=1$, $f=(1,1,1)$, $g=(1,2,2)$. With $w_{12}=w_{13}=9/10$ and $w_{23}=19/10$, the connected five-mark Laplacian is excluded even as a static limit. Increasing $w_{12}$ to one gives a disk preserving all five displacements. The ratio test has not established necessity of (AB.1) for three distinct positive ratios.

## Appendix BF. Exact response compression at bounded interior treedepth

Suppose deleting the $n$ terminals leaves a graph of treedepth at most $d$: its vertices belong to a rooted forest with at most $d$ vertices per root-to-leaf path, and each interior spring joins an ancestor to a descendant. The forest edges need not be springs. For any input with $s$ distinct poles, the existence of a disk witness of this kind is decidable, including when arbitrarily many massive and massless vertices, unbounded degrees and unobserved modes are allowed. For $d\ge1$ put
\[
      K=1+\binom{n+d}{2}+n(n+d)(s+1),\qquad N=n+\sum_{j=1}^d K^j .
\]
At most $N$ vertices suffice. For $d=0$ the terminals alone suffice. The reduction retains a subgraph with positive rescalings of its components. There is also a finite interpolation version: for matching only $m$ positive frequency samples, the same bound with $m$ in place of $s+1$ suffices, irrespective of the original number of poles. Either version can preserve one specified additive scalar cost of springs and masses that scales linearly with positive common rescaling, for example the sum of stiffnesses on interior-to-interior edges.

**Proof.** In a realizing graph let $U_i(z)$ be the displacement row at vertex $i$ for all terminal drives, the identity rows being used at the terminals. For the full rational problem each row has denominator dividing $q(z)=\prod_j(z+\lambda_j)$ and numerator degree at most $s$ on using denominator $q$. For massive sites this follows by applying the spectral projection formula to $(zI+K_{\rm phys})^{-1}B$. An invisible rate gives $B^{\mathsf T}P_\lambda B=0$, hence $P_\lambda B=0$, even in a nonminimal physical realization. Massless rows are constant linear combinations of these rows and the terminal drives by static elimination. Thus this fixed-dimensional function space contains the *global driven displacements* throughout each branch, although clamping its attachment vertices separately could expose many additional poles.

For the subforest below an interior vertex $v$, take as interface all terminals, $v$, and its strict ancestors. Its child subtrees have disjoint interiors with no edges between them. Use a virtual root with the terminals alone as interface for the original forest. For each child subtree form a vector recording the current it supplies at every interface site for every terminal drive, in one common sign convention. At an interface vertex $i$ its outward-current row into this subtree is the sum of $k_{ij}(U_i-U_j)$ over springs to subtree vertices. Record the coefficients after multiplication by $q$, or just the evaluations of those rows on the chosen list in the interpolation problem. These vectors have at most $n(n+d)(s+1)$ real entries in the full problem. Also append the off-diagonal entries of the static Laplacian of this child piece reduced to its interface, extended by zero on noncontacts. Their nonpositive signs identify which interface pairs are connected through the child. This uses at most $\binom{n+d}{2}$ further entries. If desired, append the scalar cost of the subtree including its springs to the interface but excluding costs wholly on the interface. This accounts for each spring and mass once in the subdivision into children and the part kept at the interface.

Conic Carathéodory represents the sum of the child vectors by a nonnegative combination of at most $K$ of the original vectors. Keep those with positive coefficient, multiplying every spring in each such subtree, including its interface springs, and every mass there by that coefficient. Interior force equations within the subtree still hold at the original displacements because every term of each equation has the same factor. The total outward-current row at **each** interface vertex is preserved. Every other retained vertex outside the subtrees has its old equation. Thus one may repeat this operation at successive retained parents, with their then-current weights, without changing the global driven response. The forest has at most $K^j$ vertices at depth $j$. The identical proof for $m$ samples uses dimension $n(n+d)m$ before the cost coordinate.

For connectedness, take the forest recursively on the actual connected components of the interior after each root is chosen. This does not increase height: a connected vertex set in the closure of a forest has a unique shallowest member and all its vertices descend from it; apply this observation recursively to a given depth witness. In a top-down step the not-yet-processed children are connected and intact up to common rescalings. As the current graph is connected, each such piece has at least one attachment. Any path between surviving vertices outside the child interiors can be rerouted: each old passage between distinct interface vertices through a child supplied a strictly negative static off-diagonal there. The preserved sum of the static blocks and its nonpositive off-diagonals guarantee a retained child giving such a passage. Each retained child attaches to the surviving outside. Induction therefore keeps one connected graph and preserves the optional additive cost exactly. The disk embedding and forest restriction are inherited. Finite graph and forest enumeration with real algebraic feasibility now gives the decision and algebraic synthesis.

For a family beyond a fixed vertex or degree budget, start with an edge between two terminals and a rooted binary tree of depth $d$ on one side attached by its root to one terminal. Give every vertex unit mass, every tree edge unit stiffness, and the root lead unit stiffness. Replace each child's subtree by $L$ parallel copies with the same parent, dividing all their masses and springs, including their parent leads, by $L$. Repeat at each depth. The scalar dynamic current seen along a parent lead adds over the copies and equals the old one at every frequency, by induction from the leaves. The number of sites and degrees grow with $L$, and every level can branch. BF also permits springs to earlier ancestors and to additional terminals, with the actual multi-terminal current rows jointly constrained in its proof.

### BF.1. A computable disk sample approximation with a budget only on interior springs

Let $B\ge0$ bound the sum of stiffnesses of springs whose **two endpoints are interior** in the physical disk. There are no bounds on any masses, the sum of inverse rates, degrees, the number of vertices, or the stiffnesses incident to terminals. For every $m$-sample list and every positive rational error $\epsilon$ there is a computable vertex bound depending only on $n,m,B,\epsilon$ that approximates every such sample vector to operator-norm error $\epsilon$ within the same budget. Consequently nonmembership in this budgeted disk sample closure is semidecidable.

Use fractional treedepth fragility on the graph induced by the interior vertices. For every integer $a\ge1$ a random vertex set $X$ exists in which each inclusion probability is at most $1/a$ and every residual graph has treedepth at most $d=384a^3(3+\lceil\log_2 a\rceil)$. Hence some outcome has total stiffness of interior springs incident to $X$ at most $2B/a$, by summing the edge bounds. Drop just these springs. Keep the incident terminal springs and masses of $X$; those vertices become isolated in the interior graph and do not raise its treedepth past $d$. [Dvořák and Sereni, *On fractional fragility rates of graph classes*, Corollary 32](https://arxiv.org/pdf/1907.12634)

At every $z>0$ deletion decreases the minimized energy. To bound the decrease in the other direction, extend a unit-norm boundary vector by a minimizer on the cut graph, clamped between the extremal terminal values and zero. Coordinates then have absolute value at most one and the added energy on reinstating the cut springs is at most $8B/a$. This gives a uniform operator-norm bound on the response difference. Omit components without terminals and join the terminals along the rim by a path with total positive stiffness less than $\epsilon/8$ (reserving an exterior collar), so the added response norm is at most $\epsilon/2$ by the same displacement bound. This uses only terminal springs. Choose $a>16B/\epsilon$. The resulting connected graph has the required budget and approximates the samples. Apply the sample version of BF with its cost coordinate to compress it exactly at those samples, with the stated $d$. The resulting subgraph with scaled springs and masses remains a disk. If $B=0$ the cut step already has zero error.

For tolerances $2^{-j}$ enumerate the bounded graphs at that tolerance and decide by real feasibility whether a network of budget $B$ has all sample errors at most $2^{1-j}$ from the target. A limit of budgeted networks passes every test. Conversely success at every $j$ gives actual budgeted networks converging at those samples. The size bound uses the number of samples only and does not require matching the target pole set in the approximants.

The budget differs from AZ even on sequences with a fixed response. For instance put $N$ independent private unit-rate branches at terminal one, with each mass and its incident spring of size $1/N$, and connect terminal two by a unit spring. All interior spring sums vanish. There are $N$ physical rates equal to one, so the inverse-rate sum diverges, while the combined private response is $z/(z+1)$ for every $N$. In the other direction the path family (9.6.1) has bounded AZ budget while its interior stiffness sum grows: its consecutive physical spring weights are $i(N-i)/(2N)$, whose sum is $(N^2-1)/12$. Neither benchmark implies a bound on the least interior stiffness of a realization for every rational input.

## Appendix BG. Two disjoint paths bound disk synthesis with cofacial masses

Fix $h$. Suppose a witness admits a drawing with **all positive interior masses and the ordered terminals accessible on one circle**, with the terminals occurring in their prescribed relative order. This is an auxiliary drawing: a slightly enlarged disk boundary can meet only the prescribed terminals. Suppose also each connected region of massless interior vertices touches at most $h$ distinct marks, where the marks are those masses and terminals. Q18 with these witness requirements is decidable at every terminal count and pole count. In particular this decides existence of an outerplanar witness with all interior vertices massive, using the simplification below for that variant. There is no bound on vertex degrees or the number of cut vertices, and two terminals suffice for the argument.

Set
\[
 c=1+\binom{\max(2,h)}2,\quad L=2+2s+(2s+2)c,\quad
 t=L+2\binom L2+1,\quad b=\binom n2 L\, L!\,(t-1)^L .
\]
We will bound the number of positive interior masses by $b+s(b+n)$. For $k=n+b+s(b+n)$ a total of at most $(c-1)\binom k2$ springs then suffices.

First reduce each massless region with its contacts using circular planar static synthesis in the contacts' circle order. All its contacts lie on the same boundary in the auxiliary drawing. The tree-neighborhood construction of N.2 fits this reduction inside the original disk, preserving simultaneous accessibility of all marks; with one contact the region contributes zero. Each replacement has at most $c-1$ edges and hence at most $c$ vertices. Distinct replacements meet only at marks. Thus any contiguous run of massless interior vertices along a simple path has length at most $c$, counting vertices. Each new massless region still has at most $h$ contacts.

Let $C$ be the union of all simple paths between distinct terminals. It is connected. Every component hanging off $C$ attaches at a single vertex: equivalently, in the block-cut tree keep the minimal block structure joining the terminals, treating a terminal internal to a block as located in that block. Within a retained two-connected block, every vertex and edge lies on a path between two distinct attachment gates (including terminals in the block). This follows by two disjoint paths from the endpoints of the edge to the two gates. A retained bridge lies on a terminal path as well. Call a nonterminal vertex of $C$ relevant if it has positive mass or supports a hanging branch containing a positive mass. Every such vertex is on the exterior face of $C$: it either lies on the common mark circle, or it has access to that circle through its own hanging branch.

**Short terminal paths through every relevant vertex.** Let $v$ be relevant. If removing $v$ separates terminals, choose terminals $a,b$ on different sides reachable from $v$ without intermediate terminals. Every $a$–$b$ path contains $v$. In the cofactor expansion of $-W_{ab}$ the terminal-free-interior spring paths all have positive sign; a path through $j$ positive interior masses has leading order $z^{-j}$, by the principal determinant degree computation of M.1. A direct edge, if present, has order zero. The nonzero off-diagonal is bounded at infinity and has denominator dividing the common $q$ of degree $s$. Consequently some such path uses at most $s$ positive sites.

Otherwise $v$ belongs to a retained two-connected block $H$ and lies on its exterior facial cycle. Indeed the nonterminal endpoints of a retained bridge are terminal-separating, and a cut vertex carrying only hanging branches belongs to just one retained block. Choose $w$ consecutive to $v$ on that cycle, with edge $vw$. Every gate into $H$ from a terminal, including terminals already in $H$, lies on this same face by exterior access. There are at least two distinct gates. By two-connectivity and vertex Menger there are disjoint paths from $v,w$ to distinct gates, allowing trivial paths at common endpoints. Continue to corresponding terminals outside the block when needed, and trim both paths at their first terminal. Write $a,b$ for the resulting distinct terminals. Their gates in $H$ are still distinct, and are now fixed by the choice of $a,b$.

Use the two-by-two transfer minor with rows $v,w$ and terminal columns $a,b$. Every nonintersecting path pair in its expansion enters $H$ through the prescribed gates; a simple path between block vertices cannot leave the block and return, since outside components attach at one vertex. Inside the block the two row endpoints are consecutive on its facial cycle, and the gates are on that cycle. Of the two matchings only one can be noncrossing, by the disk separation of alternating pairs. A gate coincident with a row endpoint forces that match. Thus all path terms have the same sign, and at least one exists. As in (M.2), the minor's order at positive infinity equals the fewest positive masses on its path pairs. Its rows have denominator dividing $q$ by BF, so the nonzero minor has order at most $2s$. Joining a minimizing disjoint pair by $vw$ gives a simple terminal path through $v$. This uses cyclic order in a disk with both endpoint sets on the same face; for two unordered pairs on opposite circles of an annulus both permutation signs could occur.

In either case the resulting path lies in $C$, has just its two endpoints as terminals, and has at most $L$ vertices by the bound on massless runs. For each relevant vertex select one such path. Group them by their pair of terminal endpoints. One vertex set can be selected by at most $L$ different vertices. If a group exceeded $L\,L!\,(t-1)^L$, the sunflower lemma used in M.2 would give $t$ distinct path sets sharing exactly a common core (pad smaller sets by private dummy elements to size $L$). Choose one distinct selecting vertex per set. The common core contains both terminals. At most $L$ selectors are in it. From each other selector follow its two path arms until first meeting common-core vertices, which are distinct on the two arms. Three selectors must have the same unordered contact pair by the choice of $t$. Their truncated paths, excluding the two contacts, are disjoint connected petals.

Add an exterior vertex joined outside the common mark circle to one exposed mark for each of these three petals. If the selector itself is not a positive mark, use a positive mark in its hanging branch and include in the petal a path to it through that branch. These three extensions avoid the core $C$ except at their respective selectors and are mutually disjoint (no extension is necessary at an already marked selector). The two contacts and the exterior vertex are now all adjacent to each of the three disjoint connected petals. Contraction gives $K_{3,3}$ in a planar graph. This contradiction proves the bound $b$ on relevant nonterminals. The exterior vertex supplies the third contact even though the path argument needed only two original terminals.

**Hanging dynamics and size.** At a relevant vertex or terminal $v$, combine its hanging branches into a one-port load, excluding the mass of $v$. If the load is nonzero its scalar response is the quotient of its force under one global drive by $U_{v,j}$ under the same drive. A nonzero drive row coordinate exists by static harmonicity. The force is a sum of spring differences of global displacement rows, so its numerator over $q$ has degree at most $s$, as does the numerator of $U_{v,j}$. Thus the load has at most $s$ poles. It vanishes statically and has zero linear part. It can be replaced by a single pendant path of at most $s$ massive vertices, with just one lead at $v$. In detail, for scalar proper residues $r_\nu>0$ use the Jacobi matrix $K_0$ of H.3 with endpoint spectral weights $r_\nu/\sum r_\nu$, input $B_0=e_1\sqrt{\sum r_\nu}$ and negative adjacent entries. With $a=K_0^{-1}B_0>0$, give its sites masses $a_i^2$, interior edges stiffness $-a_i a_j(K_0)_{ij}$ and the lead stiffness $a_1(B_0)_1$. Its polynomial constant $B_0^{\mathsf T}K_0^{-1}B_0$ gives exactly the zero static response. Empty or purely static hanging loads need no path.

The path can follow an original hanging corridor to a former massive mark on the exterior circle, placing its sites on successive points of a small free boundary interval there. This preserves cofaciality, at different gates in disjoint sectors. The contact bound also persists. If a new path is attached at a massless core vertex, some positive site in the old pendant was reachable from that vertex through massless vertices up to its first positive site. That old contact is available in the original massless region's count for the new single positive contact. At different such vertices the former pendant contacts are distinct; core massless components can only split during the replacement, since no new massless vertices or links between old ones are needed. This gives the asserted count of massive sites. Purely static parts of $C$ may still be large. With at most $k$ marks, thin their static contributions and direct marked edges using conic Carathéodory on the $\binom k2$ pair entries, retain their common drawing, and reduce each selected massless piece on its at most $h$ contacts as before. The connected marked response ensures connectedness of the result. The bounded finite search checks mass patterns, the contact bound and the common-circle embedding in the specified terminal order. All parameters may be supplied algebraically.

If the original requirement is that **all** interior vertices be positive and the witness itself outerplanar with the terminals in order, there were no massless regions at the outset. The terminal core after the hanging replacements already consists entirely of marked sites and has the above bound, with $h=0$. It can be used directly for the finite search. For the more general cofacial-mass result the final static pieces may have vertices away from the common circle.

## Appendix BH. Bounded cycle rank with an outerplanar terminal core, without a massless contact bound

Given $g\ge0$, there is a terminating exact synthesis test for witnesses whose terminal core $C$ is outerplanar as an abstract graph and has cycle rank at most $g$. Here the core is the union of simple terminal-to-terminal paths as in BG, and the cycle rank of a connected graph is $|E|-|V|+1$. The full witness must have the requested disk drawing. Its one-vertex attachments can have arbitrary topology inside that disk. There is no restriction on the size or contact count of a massless region. In particular this decides existence of a tree or unicyclic disk witness at arbitrary pole count. The argument extends V from a unique route between each pair of terminals to paths which can have other routes in parallel.

Retain as junctions all terminals and all core vertices of degree at least three. All leaves of $C$ are terminals. Summing degrees minus two gives at most $2g+n-2$ branching vertices, so there are at most $m=2g+2n$ junctions and at most $m+g$ maximal chains of degree-two internal core vertices between them. This counts parallel chains separately. A chain cannot return to the same junction since none of its internal vertices then lies on a simple terminal path. Hang all terminal-free parts at their unique core attachment.

For any such chain let its endpoints be $a,b$. Holding the endpoints fixed and eliminating terminal-free attachments at its interior sites gives the tridiagonal system of V with scalar loads (V.2). Endpoint loads on other pieces are accounted for separately. Write $w(z)>0$ for the magnitude of the local two-port off-diagonal. The endpoint cofactor is still $w=\prod k_i/\det T(z)$, even though $w$ need not be an entry of the observed matrix. For two chosen global terminal drives $p,t$, use the polynomial rows $P_i=q(U_{i,p},U_{i,t})$. The interior recurrence gives the identity
\[
 J=k_i\det[P_i;P_{i+1}]=w(z)\det[P_a;P_b]
\]
at each edge directed from $a$ to $b$. The last equality follows either by the endpoint current formula or by expanding the local solution in its two endpoint drives. Both $J$ and the determinant on the right are polynomials of degree at most $2s$.

For each chain with internal sites, some choice of $p,t$ gives $J\ne0$. For a bridge in that chain, take two terminals on opposite sides reachable without intermediate terminals. Disjoint paths from the endpoints of the bridge to these terminals exist with only one matching (the other would traverse the bridge through the other row endpoint). Thus the transfer minor is nonzero by M.2's path expansion. If the chain belongs to a two-connected block, choose an edge incident to an internal degree-two site. In an outerplane embedding of the block that edge is on its exterior cycle: both edges at the degree-two vertex belong to this cycle. The two endpoints are consecutive, and all terminal gates of the block lie on the cycle. The disjoint-path and fixed-pairing argument of BG gives a nonzero minor for this edge, again yielding $J\ne0$. The blocks and gates here refer to $C$; a terminal-free hanging part cannot give a simple path entering and returning to the same attachment. This argument requires only an outerplane embedding of the block for counting pairings, so it does not prescribe a new order on the actual disk terminals.

It follows that $w$ has numerator and denominator degrees at most $2s$. At a pole of a load $y_i$, the recurrence forces $P_i$ to vanish there, so the rate is a root of $J$ up to sign. There are at most $2s$ distinct such rates along this chain. The order at infinity of $w$ bounds the number of sites carrying a positive point mass by $2s$, since the highest determinant coefficient in V is strictly positive. Apply (V.5) in descending order of the load rates: the number counted after the current rate is at most twice the previous count plus the positive zero order of $w$ there. This inequality uses only $T$ and its local cofactor, and the sum of those positive orders is at most $2s$. Thus at most $4s\,2^{2s}$ internal sites of any chain carry a positive point mass or nonconstant hanging load. Suppress all other internal sites in series. Each remaining core site, including a junction, needs at most $s$ pendant masses by the one-port quotient and path replacement in BG. This gives the vertex bound
\[
        (1+s)\,[m+(m+g)4s\,2^{2s}].
\]
Suppression, combination of parallel springs and the one-port replacements preserve the disk order and do not increase core cycle rank or destroy outerplanarity of the core. The resulting finite list therefore decides the stated witness class with real algebraic parameters. If the entire graph is required to have at most $g$ cycles, still with outerplanar core, the same search works since the replacements create no pendant cycles.

### BH.1. A two-gate replacement with proportional endpoint signals

Here is a separate way to handle a failure of the two-drive determinant, without assuming that a region between gates $a,b$ was a path. Suppose the matrix of the two global endpoint transfer rows has rank one over $\mathbb R(z)$. Multiply by the common denominator $q$ and express the two polynomial rows as $p_a V,p_b V$ for one **primitive polynomial row** $V$ (its entries have constant gcd) and scalar polynomials $p_a,p_b$. Use $\deg V$ for its largest entry degree. If $s-\deg V\le2$, a terminal-free region meeting the rest only at these two gates has a bounded disk replacement with those same two gate displacements and gate currents under all global drives. The independent two-port response need not be specified. This bound is useful when the two-gate region's clamped spectrum is unknown.

All rows inside the region are rational combinations of the two endpoint rows by local Dirichlet extension. Their numerators over $q$ are therefore polynomial multiples of $V$, by Bézout's identity for its entries. At zero frequency every global row has unit sum. Hence $V(0)\mathbf1\ne0$, and rescaling $V$ once lets every scalar multiplier have constant coefficient one. At a positive interior mass the global transfer tends to zero at infinity, reducing the allowable multiplier degree by one. If $s-\deg V=0$ the region can contain no positive mass and its static pair spring suffices. In the other cases write the gate multipliers as $1+A_1z+A_2z^2$ and $1+B_1z+B_2z^2$, using zero coefficients as needed. Every positive site's multiplier is $1+t_i z$ for some real $t_i$.

Eliminate the region's massless interior vertices, keep its statically reduced direct gate spring, and write $m_i\alpha_i,m_i\beta_i$ for the two nonnegative gate stiffnesses at each positive site of mass $m_i$. Let $k_{ij}$ be its reduced intersite stiffnesses. Comparing coefficients in the force equations after factoring out $V/q$ gives
\[
 t_i=\alpha_i A_2+\beta_i B_2,\qquad
 \sum_j k_{ij}(t_i-t_j)=m_i e_i,\qquad
 e_i=\alpha_i(A_1-t_i)+\beta_i(B_1-t_i)-1 .
\]
Temporarily tie sites with equal $t_i$, summing masses, averaging $\alpha_i,\beta_i$ by mass and adding their spring currents. They had identical driven displacements, hence all two-gate currents are preserved. The resulting distinct levels, sorted increasingly, satisfy $\sum_i m_i e_i=0$ and every prefix sum is nonpositive by cancellation of its internal edges and the signs of its outgoing differences.

Match the negative values $m_i e_i$ in absolute value to positive values at *higher* levels, exhausting both. A left-to-right scan succeeds since no prefix has positive excess. For an amount $u>0$ matched from $i$ to $j$, use two sites of masses $u/(-e_i)$ and $u/e_j$, respectively, with the same gate stiffnesses per unit mass as at $i,j$, and one intersite spring $u/(t_j-t_i)>0$. Each copy satisfies both displayed coefficient equations. A zero-drift site uses its old mass and gate springs alone. Every positive-drift site has at least one positive gate spring by its formula, as does every zero-drift site. The pieces thus attach to the gates, and their masses sum to the original mass at each level, preserving the two total gate currents. Each piece fits in its own parallel strip between the gates: the graph on two gates and two sites with all five possible nongate-pair edges is planar with both gates accessible. The temporary tying was only an algebraic computation.

The two gate-current rows after extracting $V/q$ consist of scalar polynomials of degree at most two at each gate. Thin the parallel pieces, including the direct gate spring as a possible piece, by positive conic Carathéodory on those six coefficients. One additional coordinate recording the static mutual conductance of each newly constructed piece retains any connection these pieces make between the gates. This gives at most seven pieces and fourteen massive sites. If none of the pieces connects the gates, the original two-port static mutual conductance need not be preserved: under the stipulated driven rows the new network still has exactly the required currents, by the coefficient equations. The full graph's response is therefore $W$, with the driven rows giving minimizers even on possibly disconnected parts. All terminals belong to one component by the static rank of $W(0)$; omit any other components. A replacement joining the gates can be drawn in the neighborhood of any old path between them, while one-gate pieces need only local sectors. If the region has no path between the two gates to begin with, treat its one-gate components by BG. Thus actual disk wiring is available in all cases. Success of this local reduction alone gives no bound on the number of regions in a general witness.

## Appendix BI. Effective sample separation with a bound on marked stiffness

Mark all terminals and all positive interior masses. Let $S$ denote the static spring Laplacian after eliminating only unmarked sites. Fix a rational $B>0$ and an integer $h$. Consider connected disk witnesses satisfying $\operatorname{tr}S\le B$ in which each connected component of unmarked sites has at most $h$ distinct marked contacts. There is a computable vertex bound for approximating their response on any $m$ positive samples within error $\epsilon>0$ by witnesses satisfying **both original restrictions**. This semidecides nonmembership in their sample closure. The number of marks, individual physical spring constants and total mass have no prescribed bound. A zero trace budget has no connected witnesses on two or more distinct terminals.

**Converting marked stiffness to a physical spring budget.** Decompose the static system into unmarked components with their contacts, and direct springs between marks. Their reduced marked Laplacians sum to $S$. A piece with a single contact can be omitted. In a piece of trace $\tau>0$ use Q.2 on its contacts with parameter $0<\delta<1/4$, and multiply its resulting spring constants by $1-\delta$. Its new marked form $S_1$ is at most the original and at least $(1-\delta)/(1+\delta)$ times the original. There are at most $E=\lceil 10^6\max(2,h)^2/\delta^2\rceil$ edges. This reweighted minor can be taken in the original disk piece: no two contacts merge, and each contraction into a contact can be performed toward its fixed position. The pieces have disjoint interiors. Direct marked edges can be left as single springs.

Cap every remaining spring in the piece at $K\tau$, with $K=E/\delta$. For contact values of absolute value at most one, this loses at most $\delta\tau$ in energy. Indeed for $S_1$ the total positive injection is at most $\operatorname{tr}S_1\le\tau$: each effective marked edge carries at most twice its stiffness, and their sum is half the trace. Direct each nonzero physical edge current downhill in voltage. This flow is acyclic, so every edge current has magnitude at most the total positive injection by a level cut between its endpoint voltages. Capping adds at most $1/(K\tau)$ to each edge resistance. For fixed contact voltages $u$, the energy is the maximum over flows $f$ conserving current at unmarked sites of $2u^{\mathsf T}\operatorname{div}_{\rm marks} f-\sum_e r_e f_e^2$, by completing squares at the harmonic extension. Testing the *old* maximizing flow after capping proves the claim. The preceding minor step loses at most $4\delta\tau$, since the initial energy was at most $2\tau$. Thus the total loss on any clamped marked values is at most $5\delta B$. The resulting physical spring sum over the whole network is at most $F=EK B$, since piece traces add, and each direct marked spring has trace twice its stiffness. Elimination of newly split unmarked pieces cannot enlarge the original contact count. Retain all masses. The clamping principle and minimization over marked interior values at every $z>0$ transfer the same absolute error bound to the response on unit terminal vectors.

Scale all these springs by $1-\delta$, reserving marked trace at least $\delta B$ under the budget. The added response error is at most $2\delta B$ by the same clamping argument *after* unmarked elimination. Now apply BF.1's interior edge cut with $a>8F/(\delta B)$, incurring error at most $\delta B$. Discard components with no terminal. This can only decrease marked trace: in each surviving component the cut decreased the minimized static form at every prescribed marked vector, taking the sum across all components before omission. Use a terminal rim path of total stiffness less than $\delta B/2$ to reconnect the terminals. This costs less than $\delta B$ in trace and $2\delta B$ in response error. The contact count cannot increase under these edge deletions or additions of direct terminal edges. For separated pieces of massless wiring with no mark, omit the isolated pieces. The resulting graph has interior treedepth bounded by BF.1's $d(a)$, trace at most $B$, and total sample error at most $10\delta B$.

**Thinning while preserving the marked trace bound.** The marked trace is not additive over BF's child subtrees when their interface contains unmarked vertices. At every BF thinning step extend its current and static connectivity coordinates by the following entries. Eliminate unmarked vertices strictly within each child, retaining all its private marks and the full common interface $I$. Its static block on the interface and private marks is
\[
           \begin{pmatrix}A_i&B_i\\B_i^{\mathsf T}&C_i\end{pmatrix}.
\]
Empty private mark sets are allowed. An internal unmarked component reaches a retained vertex since every child is connected and attaches to its interface. Preserve the entries of $\sum_i A_i$ and the sum of the child multipliers $\sum_i t_i$ at their original values (initially each $t_i=1$). Along with BF's other coordinates these linear equalities and $t_i\ge0$ define a nonempty compact polytope. It suffices to use its vertices. Each vertex has at most the number of equality rows in positive coordinates by linear dependence on a larger support.

To see why some vertex preserves the budget, hold the outside network fixed. Let $Z$ denote all still unmarked outside and interface vertices after the child eliminations. The entire principal block $L_{ZZ}$ is fixed by $\sum t_i A_i=\sum A_i$, and is invertible from the original grounded system when $Z$ is nonempty. Pad each $B_i$ on noninterface rows by zeros. The trace after eliminating $Z$ is a constant outside-mark contribution plus
\[
  \sum_i t_i\operatorname{tr}C_i-
  \sum_i t_i^2\operatorname{tr}\big((B_i)_{Z}^{\mathsf T}L_{ZZ}^{-1}(B_i)_{Z}\big).
\]
Indeed the block between outside marks and $Z$ is also fixed by the $A_i$ constraint. Columns corresponding to different private marks make separate contributions to the trace, even though their reduced mutual stiffnesses may change. A missing $Z$ gives zero correction. A multiplier zero corresponds to omitting its entire child; keeping its private mark columns formally zero in this formula has exactly the same trace. The displayed function is concave, so some vertex in a convex decomposition of the original multipliers has trace at most the original trace. Retain those children and rescale as in BF. All sample currents and connectivity persist. Top-down pruning only takes subgraphs and rescales positive masses and springs, hence cannot enlarge a surviving unmarked component's contact set. Repeat with the current trace budget at each step.

For example one may use BF's $K$ for $m$ samples augmented by $1+(n+d)(n+d+1)/2$ in the vertex bound of BF (this use of $K$ is separate from the spring cap). Choose rational $\delta$ small enough that $10\delta B<\epsilon$. The final enumeration can check the two original restrictions: the contact counts are combinatorial at each prescribed mass pattern, and the marked trace is rational in positive spring constants on each connected graph. As in BF.1 the finite tests at decreasing tolerances semidecide the complement of the budgeted sample closure. If $h\le1$, the proof still works with only direct marked edges contributing stiffness. As an example with $h=2$, subdivide an edge of stiffness one into $N$ series springs of stiffness $N$, retaining its endpoints as marks. Their marked trace stays two and the physical spring sum grows as $N^2$.

One sufficient physical condition for the trace hypothesis is a ceiling $\Gamma$ on the largest normalized Dirichlet eigenvalue of the positive masses after unmarked elimination. The constant coefficient $A$ of the observed response after setting aside terminal inertia equals $S_{TT}$. At a positive site the diagonal of the marked spring matrix is at most $\Gamma m_i$. Thus $\operatorname{tr}S\le\operatorname{tr}A+\Gamma(\mathbf1^{\mathsf T}W'(0)\mathbf1-\operatorname{tr}D)$, where $D$ is the terminal mass diagonal. The derivative identity follows by testing constant terminal translation at zero; every interior static displacement is then one. This supplies a necessary closure test for witnesses obeying the ceiling and contact bound; approximants in the trace-budgeted test need not obey that spectral ceiling. No input-only bound on the marked trace of some unrestricted exact disk witness has been deduced here.

## Appendix BJ. Arbitrarily many collinear slower residues and an independent fastest residue

For three terminals, Q18 is decidable when the sum of the residues **strictly below the largest rate** has rank one. The residue at the largest rate can have any rank and signs allowed by positive semidefiniteness and the leading Gram test. The criterion is the elementary spectral, constant-coefficient and static connectivity checks, together with entrywise nonnegativity of the slowest residue and of the sum of all residues. The constant coefficient is prescribed. There is no restriction on hidden rates, the number of slower poles, or the topology of prospective witnesses. The one-rate case is C. The construction below also gives a sufficient synthesis test for larger ordered terminal sets.

Write $F=A+zD-W$. With positive semidefinite residues the range hypothesis forces
\[
 F(z)=aa^{\mathsf T} f(z)+R/(z+\beta),\qquad
 f(z)=\sum_{j=1}^k w_j/(z+\lambda_j),\qquad
 \sum_j w_j=1,\quad w_j>0,\quad 0<\lambda_1<\cdots<\lambda_k<\beta.
\]
The necessary slowest-residue sign follows from the positive slow eigenvector on each connected massive component contributing that rate. Orient $a\ge0$. The leading Gram $S=aa^{\mathsf T}+R$ is entrywise nonnegative since physical terminal-to-mass couplings are nonnegative after massless elimination. We first take $a>0$.

**The scalar admittance at the hub.** Suppose $G_0=\begin{pmatrix}1&a^{\mathsf T}\\ a&S\end{pmatrix}$ has a nonnegative Gram factor $[u\; B]$ whose bipartite incidence graph has a disk drawing: the $n$ terminal columns have the prescribed boundary order, the column $u$ is an interior hub, and each nonzero factor row is a site joined to its nonzero columns. Extra independent fast-only stars, represented by rows with $u_i=0$, are allowed in this drawing. Put
\[
   g(z)=(z+\beta)f(z)-1
       =\sum_j\frac{w_j(\beta-\lambda_j)}{z+\lambda_j},\qquad
   d(z)=\frac{1+1/g(z)}{z+\beta}.
\]
Then $d(0)>1/\beta$ and $d(z)-d(0)$ is a sum of $k-1$ positive multiples of $z/(z+\nu)$. Indeed $g$ has strictly negative derivative between poles and one simple zero in each gap between consecutive poles. Its numerator degree $k-1$ exhausts the zeros. At such a zero $-\nu$, the residue of $d$ is $1/[(\beta-\nu)g'(-\nu)]<0$. The apparent pole at $-\beta$ cancels since $g(-\beta)=-1$. The original poles of $g$ are regular points of $d$, and $d$ is bounded at infinity. Subtracting the value at zero gives the asserted positive decomposition. This uses the ordering of all common-direction rates below $\beta$.

In coordinates on the sites and the hub use the symmetric internal block and terminal coupling
\[
  \begin{pmatrix}(z+\beta)I&-u\\ -u^{\mathsf T}&d(z)\end{pmatrix},
             \qquad \binom B0 .
\]
After eliminating the sites, the hub diagonal is $1/[(z+\beta)g(z)]$ because $u^{\mathsf T}u=1$. Thus the proper term at the terminals is $S/(z+\beta)+aa^{\mathsf T}g(z)/(z+\beta)=F(z)$, using $B^{\mathsf T}u=a$.

For physical parameters take $v_0=g(0)a^{\mathsf T}\mathbf1>0$ and $v=(B\mathbf1+u v_0)/\beta$. Every nonempty factor row has $v_i>0$. Give it mass $v_i^2$, springs $v_i B_{it}$ to the indicated terminals, and spring $v_i u_i v_0$ to the hub if positive. The two zero-frequency balance identities are $\beta v=B\mathbf1+uv_0$ and $d(0)v_0=u^{\mathsf T}v$. Hence the physical site diagonals and the hub spring diagonal are exactly those of the displayed block scaled by the diagonal factors $v_i,v_0$. Put zero mass at the hub and implement $v_0^2(d(z)-d(0))$ there by one pendant mass $c/\nu$ on a spring $c$ for each term $cz/(z+\nu)$. These leaves fit in any free hub sector. The resulting constant coefficient is diagonal, with the required row sums $F(0)\mathbf1$. For three terminals the given pair springs $-A_{ij}$ fit in the boundary collar; add them and $D$. The row sum identity then verifies the entire prescribed matrix. For more than three terminals the same argument applies whenever the factor drawing also accommodates the prescribed direct pair springs, for instance a diagonal $A$.

**Why a three-terminal factor drawing always exists.** Use the Gram reductions of AD.1 on $(a,R)$; their arguments involve $G_0$ only. We verify the additional requirement that *one hub* can reach every nonzero $u_i$. When a leading pair entry is zero, the two groups of nonnegative Gram rows on hub-port triples have the two different triangular fan faces used in AD.1. A fast-only singleton or pair rank-one row split off in the reduction has $u_i=0$ and fits in a boundary collar. The remaining rank-two positive-normal case uses the terminal-first Cholesky pivot of AA.2. With terminals relabelled by their order in that factorization, put its first row in the terminal triangle and its second row in the sector between terminals 2 and 3, with spokes to both. Put the hub inside the face between those two rows and terminal 3, connecting it to both rows. If $h$ is the third or fourth pivot, the third row can see only terminal 3 and the hub, which share a face. The fourth is a leaf (at terminal 3 or the hub). If $h$ is the second pivot, the third row sees only terminals 2 and 3, and fits in the side collar, and the fourth at terminal 3. These drawings include every nonzero entry of the triangular factors, even when some displayed potential incidences vanish. All three boundary labels allow either orientation.

At rank one write $R=cc^{\mathsf T}$. When $c$ is independent of $a$, AA's quadrant construction gives $[u\;B]$ with two rows, with at least one terminal incident to just one of the two sites and at most two shared terminals. Use the two-site drawing of AA and subdivide its intersite edge by the hub to realize the two $u$ incidences. For collinear $c$, put $B$ on one row only, parallel to $a^{\mathsf T}$ with $B^{\mathsf T}B=S$; its $u$ entry is determined by $B^{\mathsf T}u=a$ and lies in $(0,1]$. A hub-only row supplies any remaining squared norm of $u$. Rank zero also has this single-star drawing. These cases exhaust AD.1's reductions, using at most eight row sites including the split fast stars. Consequently $3+8+1+(k-1)$ vertices suffice.

If $a$ has zero coordinates, replace it temporarily by $a+\eta\mathbf1$, $\eta>0$, keeping $R$ and the $w_j$ fixed. The leading matrix stays entrywise nonnegative. Keep the constant pair springs and adjust just the diagonal constants to the new static row sums. Each approximant has the same vertex bound and tends to the original response. Q's bounded-vertex limit theorem gives a disk realization within the bound at the required connected static limit. Equivalently enumerate the finite disk graphs at that bound on the *original* input, using Section 7; this yields algebraic component values, also in the zero-coordinate case. For two terminals the two-port prefix construction S applies directly: all slower cross residues are nonnegative and the final sum is nonnegative. For larger terminal sets with only three active ports the method applies componentwise whenever the corresponding local slow residues are collinear below the same exceptional largest rate, using their attachment order and the assembly of AD.2. In particular global collinearity below that rate passes to each component by positive semidefinite range inclusion. If such a component has no exceptional residue its proper part has rank-one coupling and J applies.

**Three-pole check.** Use $a=(1,1,1)^{\mathsf T}$, rates $1,3,5$ with $w_1=w_2=1/2$ and $\beta=5$, and $S$ with diagonal three and all off-diagonals $1/2$. The fastest residue $R=S-aa^{\mathsf T}$ is positive definite with negative off-diagonals. Take $D=0$ and $A=(11/5)I$. Here $g=2/(z+1)+1/(z+3)$, $d=(z+2)/(3z+7)$ and $v_0=7$. The needed load is $(7/3)z/(z+7/3)$: one unit pendant mass on a spring of stiffness $7/3$. Its clamped rate $7/3$ differs from all three prescribed observed rates. Substitution in the internal block gives the two slow residues $aa^{\mathsf T}/2$ and the independent full-rank fastest residue, with the specified constant coefficient.

### BJ.1. An obstruction on nonconsecutive leading couplings for five or more terminals

Under BJ's spectral hypothesis suppose $n\ge5$, $a>0$ on all terminals, $k\ge2$, and the graph of positive off-diagonals of $S$ is triangle-free. If **any** such edge joins nonconsecutive terminals, no disk realizes the input. This holds for arbitrarily high rank of the fastest residue. When all leading edges are consecutive, there is also a constructive sufficient test: the direct pair springs lie on the rim and $G_0$ is completely positive. Both conditions are effective, the latter by conic Carathéodory and real feasibility. In particular $S$ completely positive and $a=Sx$ for some $x\ge0$ imply the factor condition. Indeed take $S=B^{\mathsf T}B$, $u=Bx$. The inequality $S-aa^{\mathsf T}\succeq0$ gives $\|u\|^2=(a^{\mathsf T}x)\le1$ by testing $x$. Complete the norm with one hub-only row. For rim edges, any nonnegative factor of $G_0$ can be grouped into hub-plus-consecutive-pair triples and refactored on each triangular face with D.3, giving the disk incidence drawing required by BJ.

For the obstruction, all slower residues come from one component after deleting the terminals. Indeed a component contributing a sub-$\beta$ rate must start at such a rate, and its positive lowest vector is proportional to $a$ by range inclusion. Its connected interior thus touches all terminals. Two such interiors would give a $K_{3,3}$ minor with three terminals and an exterior hub. Outside this full component every other piece can touch at most two consecutive terminals: a path between nonconsecutive terminals in such a piece would separate terminals reached by the full component on opposite sides. Thus the full component carries the nonconsecutive leading edge and has the same slower residues. Write $S$ temporarily for its local leading matrix and $w_{ij}$ for its local constant pair stiffnesses. Nonedges of the leading graph have $w_{ij}=0$ by AE. At every positive $z$, its normalized cross entries on a nonedge all equal $b(z)=g(z)/(z+\beta)>0$; on an edge the increment over $b$ is strictly positive. AE's two circular minor inequalities at a chord therefore apply verbatim: every other terminal must neighbor the same endpoint of the chord, and triangle-freeness makes the entire leading graph a star.

Call its center $c$, with leaves $1,\ldots,m$ following it in order, $m\ge4$. The exposed-separator proof of AE.1 through the distance count still applies: all leaf-pair crosses equal $a_i a_j b$, their two-path minors vanish, and $b$ has order two at infinity because $\sum w_j(\beta-\lambda_j)>0$. There is a massless separator $v$ for the leaves with $c$ held fixed, one positive mass on a shortest path from each leaf to $v$, and no path from $c$ to any intermediate leaf avoiding $v$ and the other terminals. Let $H$ be the exposed diagonal at $v$, and $-p_i$ its cross entry to terminal $i$. For the leaves $p_i p_j/H=a_i a_j b$, hence all $p_i/a_i$ agree. The exposed leaf diagonal $W_{ii}+a_i^2 b$ has only the pole $-\beta$, so no other pole is possible in its row by positive semidefinite residues. The path distance gives zero constant in $p_i$, with a positive leading coefficient. Thus, for some $q>0$,
\[
     p_i=q a_i/(z+\beta),\qquad H=q^2/[(z+\beta)g(z)].
\]
For any intermediate leaf $j$, its old cross to $c$ equals $p_c p_j/H$. Boundedness of $p_c$ forces $w_{cj}=0$, since $g$ tends to zero. With $t=S_{cj}/a_j>0$ one obtains
\[
 p_c=q\left[t\,d(z)+(a_c-t)/(z+\beta)\right].
\]
In particular the exposed $cv$ cross has proper residue in $F$ equal to $qt\,\operatorname{res}d$ at each pole of $d$. This number is negative. The *slowest* of these poles is the slowest pole of the entire exposed network: all non-$cc$ original terminal entries after exposure have only the rate $\beta$ (add $p_i p_j/H$ to the original terminal block), while the exposed $cc$ entry is
\[
   A_{cc}-(S_{cc}-2a_ct+t^2)/(z+\beta)+t^2 d(z)
\]
after setting aside terminal inertia. The $v$ row has only poles of $d$ and the rate $\beta$. The $k-1$ poles of $d$ all have rates strictly below $\beta$, and at least one exists. The negative $cv$ residue at the slowest rate contradicts the entrywise nonnegative lowest residue in every passive scalar network, including when its ports have been exposed and its interior splits into several components. This proves the obstruction.

For a separating example take five terminals $c,1,2,3,4$, $u=\mathbf1/\sqrt5$ and $B=I+\mathbf1 e_c^{\mathsf T}$ on five rows. Append two rows $e_c^{\mathsf T}+e_1^{\mathsf T}$ and $e_c^{\mathsf T}+2e_4^{\mathsf T}$ to $B$, extending $u$ by two zeros. Use $a=B^{\mathsf T}u$, $S=B^{\mathsf T}B$, the slower profile and rates $1,3,5$ of BJ's check, and $A=\operatorname{diag}(F(0)\mathbf1)$, $D=0$. The matrices have rational entries. The hub calculation supplies an exact scalar network with unrestricted wiring because the given factor is nonnegative. The leading graph is a star with center $c$ and a nonconsecutive edge, so the disk is excluded. The larger couplings at the two extreme leaves make the three four-terminal pairing products unequal for some choices of four terminals. Thus a single-separator test requiring their equality on the entire input would not detect this example directly.

### BJ.2. The exceptional residue may lie inside the spectrum

More generally let $F=aa^{\mathsf T}f+R/(z+\beta)$ as above, with $w_j>0$ of sum one, $a\ge0$, and $\beta$ distinct from the $\lambda_j$, which may now lie on **both** sides of $\beta$. Put $\bar\lambda=\sum_j w_j\lambda_j$. If $\beta\ge\bar\lambda$ the full three-terminal criterion and vertex bound of BJ still hold. In the equality case at least two distinct $\lambda_j$ occur and the hub itself receives a positive mass. Also, if some $S_{ij}=0$ with $a_i a_j>0$, the inequality $\beta\ge\bar\lambda$ is necessary for *any* scalar witness, so this decides that class irrespective of the position of $\beta$. Negative constant pair entries in $A$ do not affect the necessity.

For the sufficient assertion use
\[
       d(z)=\frac{f(z)}{(z+\beta)f(z)-1}
           =\frac1{\beta-\phi(z)},\qquad
       \phi(z)=1/f(z)-z=\bar\lambda-\sum_l t_l/(z+\xi_l).
\]
The $k-1$ values $-\xi_l$ are the interlacing simple zeros of $f$, and $t_l=-1/f'(-\xi_l)>0$; the constant at infinity follows by expansion. Thus $\beta-\phi$ is a nonnegative constant plus a sum of positive simple fractions. Its reciprocal $d$ is positive for $z\ge0$, has only simple poles at negative zeros of that sum with negative residues, and has a nonnegative linear coefficient at infinity. To verify the zero count directly, the denominator function decreases strictly between its poles and has one zero per interior gap, plus one to the left of the leftmost pole if its constant is positive. At zero constant there is no such exterior zero, and $d(z)\sim z/\sum_l t_l$. In the constant case $k=1$, the hypothesis gives $\beta>\lambda_1$ and $d$ is a positive constant. Since $\phi(0)$ is the positive weighted harmonic mean of the rates, either $\beta>\bar\lambda$ or strict arithmetic-harmonic inequality gives $\beta>\phi(0)>0$. Therefore $d(0)>1/\beta$, $g(0)>0$, and the same balance, positivity and disk proof applies. Add the linear coefficient of $v_0^2d$ as actual mass at the hub. Its proper terms still use at most $k-1$ leaves.

For necessity at a leading zero, use the nonnegative physical columns $B_i,B_j$ after massless elimination. They have disjoint supports since $B_i^{\mathsf T}B_j=0$. Hence $B_i^{\mathsf T}K B_j\le0$ for the normalized Dirichlet stiffness with nonpositive off-diagonals. Its value from the input is $(\bar\lambda-\beta)a_i a_j$, proving the bound. For instance take $w_1=w_2=1/2$ at $1,5$, $a=\mathbf1$ on three terminals, $S=3I$, $R=3I-aa^{\mathsf T}$, and the required diagonal constant. With exceptional rate $3$ this has $d=(z+3)/4$: an interior hub mass realizes the equality case. With exceptional rate $2$ no scalar network has the prescribed responses, even allowing crossings.

### BJ.3. A complete sparse-leading decision with seven or more terminals

Keep the hypotheses of BJ.1 ($a>0$, $k\ge2$, $\beta>\max\lambda_j$, and a triangle-free leading graph). For $n\ge7$ the following conditions, together with the elementary checks, are **necessary and sufficient**:

1. Every positive leading edge and every strictly negative constant pair entry of $A$ joins consecutive terminals.
2. The augmented Gram matrix $G_0$ of BJ is completely positive.

For $5\le n\le6$ the same equivalence holds if the leading graph has four mutually nonadjacent vertices. The factor test, including negative decisions, is finite: seek at most $(n+1)(n+2)/2$ nonnegative Gram rows by conic Carathéodory. This decides a class of full rational inputs with unbounded pole count, not a witness restriction. In particular no cap on massless wiring or physical rates is needed.

Sufficiency is BJ.1's triangular fan with the scalar hub load. For necessity use the unique full component of BJ.1. Nonconsecutive leading edges are excluded there by BJ.1, and no other component or direct terminal spring can span a nonconsecutive pair. A constant pair stiffness inside the full component requires a local leading edge by AE. This proves the first condition.

First suppose there are four terminals $J$ with no **global** leading edge between them. Such a choice is automatic for $n\ge8$ once all edges are on the rim, by taking four alternating labels among the first eight. In the full component all six cross entries on $J$ equal $a_i a_j b(z)$ in magnitude, for $b=g/(z+\beta)>0$. The disjoint-path argument of AE.1 gives an interior separator $v$ for these four labels with the other terminals held fixed. Explicitly, use a tree joining just these four labels through the connected interior with the labels as leaves. Any two disjoint paths on the four leaves would be nonalternating and make their circular minor strictly positive; its two products are equal. Thus the tree is a subdivided four-arm star and a bypass between any two arms gives the same contradiction using the other two arms. In the graph obtained from the interior by omitting $v$, each component can be adjacent to at most one label of $J$.

In fact every such component touches **only a clique of the local leading graph** among the original terminals. Suppose it touches two labels $i,j$ with zero local leading entry. There is an $i$–$j$ path through this component. Use two labels of $J$ which do not touch this component and are different from $i,j$. At least three labels of $J$ do not touch it, and either endpoint in $J$ already touches it. Paths from these two labels to $v$ along the star, and therefore their joining path, avoid the component: an arm lies on just one side of $v$, or is a single edge. The two paths so obtained are vertex-disjoint, with no terminal in their interiors. If the two pairs alternate, disk planarity already excludes them. Otherwise order their four endpoints around the circle. In the circular minor for the two disjoint paths, the competing pairing is the alternating pairing. Both edges of this competing pairing join nonconsecutive terminals, hence each has zero local leading and constant pair coefficient. The chosen two pairs also both have zero local leading and constant pair coefficients. Their two products therefore agree, contradicting strict positivity of the minor. This proves the clique claim. In particular every piece after exposure of $v$ meets at most two original terminals, forming a rim pair when there are two.

**Seven labels without an independent quartet.** Here is a second proof of the clique claim for every $n\ge7$, including the seven-cycle. Any two vertex-disjoint terminal paths through the interior, each joining a nonedge of the local leading graph, are impossible: alternating endpoints contradict planarity, and for nonalternating endpoints the circular minor has equal products by the preceding competing-pair calculation. Choose a tree consisting of a spanning tree of the connected interior and just one spring into it from each terminal. Its paths between nonedge pairs therefore pairwise intersect, including when the pairs share a terminal. Subtrees of a tree have the Helly property: after rooting the tree, the deepest of their shallowest vertices belongs to all of them, by following the path to an intersection. Obtain a common vertex $v$, necessarily interior since there are nonedge pairs avoiding any specified leaf. Each tree branch off $v$ has at most two assigned terminal leaves since its leaves form a clique of the rim graph.

Consider a component of the actual interior after omitting $v$. It is a union of the interior portions of tree branches, connected by actual springs. Label each such branch by all terminals adjacent to it in the physical graph, including its assigned leaves. Branches with no terminal labels are allowed. If one branch touches two nonadjacent labels, join them through its connected interior. This excludes from a second tree path at most the two chosen endpoints and its at most two assigned leaves. Of the remaining at least three labels some pair is nonadjacent, and its tree path avoids this branch and those endpoints. This gives the forbidden disjoint paths. Otherwise suppose the component collectively touches a nonedge pair. On a sequence of adjacent branches between their contacts take a shortest consecutive segment whose label union contains any nonedge. The segment has at least two branches. Its proper prefix and proper suffix each have clique label union and thus size at most two. Together they cover at most four labels, including all assigned leaves of all branches traversed. Join the nonedge endpoints through the connected interior of the segment. Some two of the at least three remaining labels are nonadjacent, and their tree path avoids every selected branch. Again there are disjoint nonedge paths. This proves the same separator property without requiring four independent terminals.

For all original labels put $-p_i$ for their exposed cross entries to $v$, and $H$ for the exposed diagonal of $v$. Each $p_i(z)>0$ for $z>0$ by connectedness of the original interior and a path from $i$ to $v$. Every nonconsecutive pair now has $p_i p_j/H=a_i a_j b$. The graph of nonconsecutive pairs of the cycle is connected and not bipartite for $n\ge5$: at five it is the five-cycle, and at six or more it contains the triangle on $1,3,5$ and is connected since adjacent labels have a common nonneighbor. Hence all $p_i/a_i$ are equal (the positive factors must alternate between two values along its edges, and an odd cycle equates them). For each nonconsecutive pair the minimum positive-site count is two since $b$ has order two at infinity. Its terminal paths factor at $v$ with disjoint sides. If $d_i$ is the minimum count to $v$ including $v$ when massive, then $d_i+d_j=2+\mathbf1_{m_v>0}$ on the connected nonbipartite graph of nonconsecutive pairs. All counts are equal integers, forcing $v$ massless and every count one. All exposed terminal diagonals equal $A_{ii}-S_{ii}/(z+\beta)$ after setting aside terminal inertia. Thus the common $p_i/a_i$ has no pole other than $-\beta$, has zero constant and a nonzero leading term by that leaf distance. For some $q>0$ it equals $q/(z+\beta)$. The full exposed terminal block consequently equals $A-S/(z+\beta)$ (here $A,S$ are the local component coefficients), and $H=q^2[d(z)-1/(z+\beta)]$.

The residue at $\beta$ in the **proper subtraction** of this exposed response, in the order $(v,T)$, is
\[
       \begin{pmatrix}q^2&q a^{\mathsf T}\\q a&S\end{pmatrix}.
\]
To infer complete positivity one must account for the other poles of the exposed network: a higher-pole residue need not in general be completely positive. Here every other pole is strictly slower and supported only at $v$, by the pole computation of BJ. In a connected massive component after deleting the exposed ports, the lowest visible residue is rank one with its vector positive on *all* its attachment labels. Therefore any component touching an original terminal has lowest rate $\beta$ if it contributes there, and its contribution at $\beta$ is a nonnegative rank-one matrix. Components touching only $v$ contribute a nonnegative scalar. Static terms have zero residue. This proves complete positivity of the displayed matrix and, by dividing its first row and column by $q$, of the local $G_0$. All other original components have only rate $\beta$ if dynamic; their leading Grams are completely positive and affect only the terminal block. Adding them proves the second condition for the global matrix as claimed.

For example, take any $n\ge8$, cyclic indices, and $B$ with rows $e_i^{\mathsf T}+e_{i+1}^{\mathsf T}$. Set $u=\mathbf1/\sqrt n$, $a=B^{\mathsf T}u$, and $S=B^{\mathsf T}B$. Any rational slower weights and rates as in BJ and any rational $\beta$ above them give rational residues on taking $R=S-aa^{\mathsf T}$. With a diagonal constant and the prescribed static row sums the factor supplies the disk. The leading graph is the full cycle, while the slower residues meet every pair. Swapping the labels of two adjacent terminals in the prescribed order gives nonconsecutive leading edges, so the same rational dynamics are rejected in that order.

There is another finite decision when $n=5,6$ and each connected component of the triangle-free leading graph has at most three vertices. BJ.1 requires all leading edges to be consecutive and the full component argument requires the constant pair springs on the rim. Under those two conditions complete positivity of $G_0$ is automatic. In fact write $S$ as the direct sum of its support blocks $S_j$ and split $a$ into the corresponding $a_j$. Positivity of $S-aa^{\mathsf T}$ gives $a_j\in\operatorname{im} S_j$ and $\sum_j a_j^{\mathsf T}S_j^+a_j\le1$ by the Schur complement. Give each block a hub coordinate of squared norm $a_j^{\mathsf T}S_j^+a_j$ and cross column $a_j$. This block Gram matrix is positive semidefinite, entrywise nonnegative and of order at most four, hence completely positive by the theorem cited in AD.1. Combining the rows over all blocks and assigning the remaining squared norm to a hub-only row gives the factor. This includes three disjoint leading pairs on six terminals, where there is no independent quartet. Only small matrix complete positivity is used in this argument.

## Appendix BK. A componentwise dimension test, including every two-rate input at bounded massless path length

For a fixed integer $d\ge0$, consider witnesses in which every simple path of massless interior vertices has at most $d$ vertices. **Every two-rate input** has a terminating synthesis decision with this witness requirement, with arbitrary terminal number, residue ranks, constant stiffness and disk order. In particular this decides existence of an all-positive-interior disk for every two-rate input. The global difference $r-b$ of AU may grow with the number of terminals. The same decision holds for any number of rates under the following input test.

For each prospective support $U$, slow rate $\mu$ and positive normalized $p\in E_\mu(U)$ from Z.2, put $V_0=\operatorname{span}p$, and include one $V_j=E_{\lambda_j}(U)$ for each higher rate. Require
\[
             \sum_{j\ge0}\dim V_j-\dim\Big(\sum_{j\ge0}V_j\Big)\ \le1.
\]
One may alternatively allow any triple already decided by a bounded replacement preserving the same massless path condition (in particular any single attachment admits positive pendant masses). The displayed test itself is effective by real algebraic rank tests and quantification over $p$. At two rates it is automatic because the only possible kernel is the intersection of one line with one other subspace. For example take $m$ disjoint consecutive pairs with proper residues on each pair at rates one and two given respectively by $\mathbf1\mathbf1^{\mathsf T}$ and $2I$. Choose zero terminal inertia, diagonal constants from the static row sums, and add rim springs joining the pairs consecutively. The global $r-b=m$ and the properties hold for arbitrary $m$; the individual pairs have positive realizations by D.

In a connected massive component after deleting the terminals, let $V'_j$ be its residue ranges. They are contained in the displayed spaces by Z.2, with $V'_0$ the positive slow line. Its proper dimension $r'$ is the sum of the local ranks and its leading coupling rank $b'$ is the dimension of $\sum V'_j$ since all residues are positive semidefinite. Thus $r'-b'$ is the dimension of the kernel of addition from the external direct sum of the $V'_j$. This map is a restriction of the same addition map on the $V_j$, proving the required local bound. For each such component on at least three ports apply AU with its own $r',b'$ and the same $d$. With one or two ports use positive pendant or bounded positive two-port replacements as in AU. A mass-free component may be large when its vertex degrees are unbounded, even under the path constraint. Its interior has treedepth at most $d$: root a depth-first search tree in each connected component, where all non-tree edges join ancestors, and every root path is simple. Apply BF to this purely static component, retaining a subgraph, so its massless path condition is preserved. (An arbitrary static circular-planar replacement would not by itself prove preservation of $d$.) Direct terminal springs are separate summands. Omit zero one-port static terms.

Choose at most $(s+2)n(n+1)/2$ original summands by the common-residue and constant coefficient selection of Section 9.2. Rescale and fit their bounded replacements in the original attachment-tree neighborhoods. Paths entirely of massless interior vertices stay inside one summand, since different summands meet only at terminals. A computable total bound uses the number of selected terms times the maximum per-component bound from AU and BF over at most $n$ ports, plus $n$; use $r'\le ns$ in AU. The static rank gives connectivity. Fixed-size algebraic feasibility now decides the specified class in both directions. This yields a witness bound under the two-rate hypothesis also whenever an original disk is known to have at most four contacts per massless region, since X first supplies a disk with $d\le7$. That latter implication gives a bound for ordinary synthesis; the final replacements preserve the path requirement and are not asserted to preserve a four-contact condition.

## Appendix BL. A modulus obstruction for signed terminal drives

The following rejection test uses the measured full residue matrices and allows arbitrary mode multiplicities and hidden physical rates. Take nonnegative terminal drive vectors $x,y$, a real number $b$, and the normalized physical coupling matrix $B$ after static elimination of massless sites. Set
\[
 u=B(x+y),\qquad v=B(x-y),\qquad
 E=\|u\|^2-\|v\|^2=4x^{\mathsf T}\Big(\sum R_j\Big)y.
\]
In the formula below all norms and inner products are computable from the input. Let $K$ be normalized stiffness, and let $w$ be a nonnegative observable vector, for instance $Bx'$ with $x'\ge0$, or a nonnegative linear combination of positive resolvents of $K$ applied to such columns. Let $h$ be another nonnegative observable vector, possibly zero. Then every scalar realization satisfies
\[
 \boxed{\quad
 \langle (K-b)w,u\rangle
 \ \le\ \sqrt E\,\|(K-b)w+h\|
           +\|w\|\,\|(K-b)v\| .\quad}                         \tag{BL.1}
\]
The lowest spectral projection of a nonnegative column may also be used as $h$: in each contributing connected component it is its positive ground-state projection or zero. $K-b$ means $K-bI$. An observable vector specified as $f(K)Bz$ pairs with another such vector by summing $f(\lambda_j)g(\lambda_j)z^{\mathsf T}R_j z'$; this includes scalar spectral filters and finite sums.

**Proof.** Put $p=|v|$ coordinatewise and $q=u-p$. Both are nonnegative by $B\ge0$, and $\|q\|^2\le E$ follows from $E=\|q\|^2+2\langle p,q\rangle$. At coordinate $i$,
\[
 ((K-b)p)_i\le \mathrm{sgn}(v_i)((K-b)v)_i
                      \le |((K-b)v)_i|.
\]
For $v_i\ne0$ the diagonal terms agree, and every off-diagonal is nonpositive. At a zero coordinate the left side is nonpositive. Pair this inequality with $w\ge0$, use symmetry to move $K-b$ in the term involving $q$, add $\langle h,q\rangle\ge0$, and use Cauchy–Schwarz for the two terms. This proves (BL.1). The underlying coordinate inequality is a finite real form of the discrete Kato inequality. [Dodziuk and Mathai, *Kato's inequality and asymptotic spectral properties for discrete magnetic Laplacians*](https://arxiv.org/abs/math/0312450)

For a particularly simple three-pole consequence let the difference drive be supported solely at $b$, with visible rates $\alpha<b<\gamma$. Write $s_j=(x+y)^{\mathsf T}R_j(x+y)$. Take $w=u$ and $h=(b-\alpha)P_\alpha u$, which is nonnegative. Then
\[
 E(\gamma-b)^2 s_\gamma\ \ge    \big[(\gamma-b)s_\gamma-(b-\alpha)s_\alpha\big]_+^2.       \tag{BL.2}
\]
The right side and left-hand factor $s_\gamma$ are independent of how much private diagonal spectral weight is supplied at $b$. For two terminals $x=e_1,y=e_2$, adding equal private residues at $b$ to the two diagonals preserves $E$ as well as the difference-drive hypothesis. More generally, use (BL.1) directly when this drive is only close to having a single rate.

**Full rational counterexample.** Put $J=\mathbf1\mathbf1^{\mathsf T}$ and $L=(1,-1)^{\mathsf T}(1,-1)$. At rates $1,2,3$ take $R_1=J$, $R_2=(16/5)L+T I$, and $R_3=4J$ for *any* rational $T\ge0$. Set $D=0$, $A=\operatorname{diag}(F(0)\mathbf1)$ with $F=\sum R_j/(z+\lambda_j)$. The static cross stiffness is $1-8/5+4/3=11/15>0$. In (BL.2), $x=e_1,y=e_2$ give $E=36/5$, $s_1=4$, $s_3=16$. The inequality would require $576/5\ge144$. This excludes every scalar realization even with crossings. At $T=10$ the original port-pair check (AK.3) passes: its $C=9/5$, $J$ in that check is $-6/5$, and its right side is $18$.

In fact there is a simultaneous nonnegative Gram factor for every pair of terminal heat observations at every choice of times. On three atoms of probabilities $1/10,1/10,4/5$ put $V=(4,4,-1)$ and $U=(4,-4,0)$. The constant, $U$ and $V$ are orthogonal with squared norms $1,16/5,4$. With $X=e^{-t}$ the two feature columns are $e^{-t}(1\pm U X+V X^2)$ times the square roots of the probabilities. On the first two atoms the possibly smaller polynomial is $(1-2X)^2$; the third gives $1-X^2$. Thus all features are nonnegative at every $t\ge0$, and orthogonality gives exactly the three matrix residues in their joint time Gram, with separate private nonnegative features for $T I$. The proper cross heat kernel itself is strictly positive for $t>0$, since $1-(16/5)X+4X^2$ has negative discriminant. The contradiction is with the physical force equations.

There are also examples with **all three residues positive definite**. Set $T=10$ and add $I/1000$ separately at rates one and three. This retains the simultaneous nonnegative factor by private features. Apply (BL.1) with the same $x,y,b=2,w=u,h=P_1u$. The left side is still $12$, $E=36/5$, and the two terms on the right are $\sqrt{(36/5)(16+2/1000)}$ and $\sqrt{(40+4/1000)(4/1000)}$, whose sum is less than $12$. Thus a signed drive being *exactly* single-rate is unnecessary.

**Separation from sample limits.** A strict violation of (BL.1) with $w=u$ and $h=(b-\alpha)P_\alpha u$, $b\ge\alpha$ the tested shift and $\alpha$ the target's lowest visible rate, also excludes the target from the unrestricted scalar sample closure of Q. To use only nonnegative filters on approximants, apply the test first to $B'=f_R(K)B$ with $f_R(\lambda)=(1+\lambda/R)^{-3}$ in place of $B$ throughout, then replace $P_\alpha$ by $g_m(K)$, where $g_m(\lambda)=[(1+\alpha)/(1+\lambda)]^m$. These filters preserve entrywise nonnegativity because the inverse of a positive definite spring Dirichlet matrix shifted by the identity is nonnegative. On the finite target spectrum $f_R\to1$ and $g_m\to\mathbf1_{\{\alpha\}}$. Hence finite $R,m$ retain the strict violation. At those fixed filters, every squared norm or inner product in (BL.1) is continuous under Q's exposed sample convergence: each spectral integrand includes two factors $f_R$, a polynomial of degree at most two, and bounded factors $g_m$. Multiplication by $\lambda(1+\lambda)$ gives a continuous function on the compactified rate interval vanishing at both endpoints, so AY’s weak-convergence argument applies without assumptions on approximant terminal masses or unobserved rates. Every actual approximant satisfies the filtered inequality, a contradiction. This also proves a strict separation for the two rational examples above. A single fixed finite pair of rational filter parameters witnessing the violation can be found by enumeration.

## Appendix BM. Inverting a two-terminal construction with a compulsory hidden rate

Consider a two-terminal proper input diagonal in the orthonormal terminal drives $(1,1)/\sqrt2$ and $(1,-1)/\sqrt2$. Let the even drive have spectral weights $s_-,s_0,s_+$ at $\alpha,\beta,\gamma$ with $0<\alpha<\beta<\gamma$ and $s_-,s_+>0$. Let the odd drive have only weight $r$ at $\beta$. These are weights in the two diagonalized channels, not the individual port diagonals. Set
\[
 d=\beta-\alpha,\quad e=\gamma-\beta,\quad
 C=s_-+s_0+s_+-r,\quad x=(e s_+-d s_-)/C,\quad
 M=(d^2s_-+e^2s_+)/C .
\]
Here take $C>0$, $x>e$. On this range any scalar witness has a physical eigenvalue at least $\beta+x>\gamma$: in the original two nonnegative columns the leading overlap is $C/2$ and the rate-weighted overlap is $(\beta+x)C/2$, so the nonpositive off-diagonals of $K$ force some $K_{ii}\ge\beta+x$. This is precisely a regime where restricting synthesis to the observed rates would miss positive instances.

There is a one-real-variable test constructing an actual disk. Look for
\[
 \begin{split}
 x<\theta<M/x,\qquad
 L&=\theta+\frac{x(\theta+d)(\theta-e)}{M-x\theta},\\
 k_1^2&=x(\theta-x),\qquad
 k_2^2=\frac{(\theta+d)(\theta-e)(L-\theta)}{\theta-x},\\
 k_3^2&=(deL-x k_2^2)/\theta>0,\qquad
 t^2=\frac{C k_1^2 k_2^2}{k_3^2(L-\theta)^2}\le r .
 \end{split}                                                    \tag{BM.1}
\]
All denominators are positive. Success yields a disk with five positive interior sites plus at most two private leaves. Clearing denominators gives a terminating real algebraic test. These conditions are necessary as well for the four-site even path described below when $-d,0,e,L$ are its shifted eigenvalues and its high mode is invisible. Failure leaves other physical graphs available.

**Construction and inverse calculation.** In the even sector use the tridiagonal matrix $K_e=\beta I+T$ with diagonal of $T$ equal to $x,\theta-x,e+L-d-\theta,0$, and adjacent entries $-k_1,-k_2,-k_3$. Take the even input $u=\sqrt C e_1+t e_4$ with positive square roots. The first two-site characteristic polynomial is $X(X-\theta)$. Expanding the full determinant and dividing by $X$ gives
\[
    [(X-e-L+d+\theta)X-k_3^2](X-\theta)-k_2^2(X-x).
\]
It equals $(X+d)(X-e)(X-L)$: the leading two coefficients agree and its values at $0,\theta$ agree by (BM.1). Thus the actual even stiffness is positive definite. The high eigenvector has fourth-to-first coordinate ratio $-k_3(L-\theta)/(k_1k_2)$ by the first two and last recurrences, so the high mode is invisible to $u$. Its first two centered moments are
\[
  u^{\mathsf T}Tu=Cx,\qquad
  u^{\mathsf T}T^2u=C(x^2+k_1^2)+t^2 k_3^2=CM .
\]
The second identity is exactly the equation defining $L$. Since $-d$ and $e$ are distinct and nonzero, these moments determine the respective weights $s_-,s_+$ uniquely. The remaining even weight at zero shift is $C+t^2-s_--s_+$. It is nonnegative by the actual spectral calculation.

Split the last site into two equal symmetric sites with the same normalized diagonal $\beta$, each attached to the previous site with normalized coupling $-k_3/\sqrt2$. Both original terminal columns have entry $\sqrt{C/2}$ at site one and each has entry $t$ on its own split site only. The odd coordinate then has rate $\beta$ and weight $t^2$. Add weight $r-t^2$ on each original terminal's own private $\beta$ leaf, so both channel weights at $\beta$ increase by exactly that amount. The even weight becomes $s_0$ by the definition of $C$. Convert the normalized $K,B$ into masses and springs by $h=K^{-1}B\mathbf1>0$, masses $h_i^2$, terminal springs $h_i B_{ij}$ and intersite springs $-h_i h_j K_{ij}$. The two split paths through the terminals are the two outside paths, and the unsplit chain runs between them as in AH.1. Direct terminal stiffnesses and masses fit at the rim, and the static row sums fix the constant diagonals. Thus the construction matches the full prescribed rational response.

Conversely consider this normalized four-site even path, with nonzero consecutive couplings, inputs at its two ends as above and fourth diagonal $\beta$, plus private identical $\beta$ leaves. Then $C$ and the measured first moment force the first input and diagonal as stated. The characteristic recurrence at zero for the four-site chain forces the leading two-site determinant to vanish. Its second shifted eigenvalue is $\theta>x$ by $k_1^2>0$. Largest-eigenvalue strict interlacing with the leading principal block gives $L>\theta$. Comparing the characteristic polynomial at $0,\theta$, the invisible endpoint relation and the second measured moment now force every expression in (BM.1). This proves the inverse claim within the specified construction.

**Exact example above the visible ceiling.** Use $\alpha,\beta,\gamma=1,2,3$ and even weights $93/4,28,99/4$, odd weight $75$. Then $C=1,x=3/2,M=48$, and $\theta=2$ gives $L=21/10$, $k_1^2=3/4$, $k_2^2=k_3^2=3/5$, $t^2=75$. The invisible physical rate is $41/10$ while the measured overlaps force at least $7/2$ in every realization. The nonzero visible residue ranks sum to four, so every realization needs at least five positive interior masses and this disk attains that minimum. Increasing the even and odd middle weights by the same nonnegative amount does not change any of $C,x,M$.

The related test with an **arbitrarily long** even path and arbitrary positive spectra is also finite. Suppose the two-terminal signal couples in the even sector only at the two path ends, with nonnegative coefficients and at least one nonzero. Every irreducible Jacobi path of length $N$ has simple eigenvalues and nonzero endpoint entries for each eigenvector by the recurrence. The sign of the product of its two endpoint entries alternates in increasing eigenvalue order, starting positive: the end-to-end resolvent is a positive constant over $\prod_{j=1}^N(z+\lambda_j)$, by the endpoint cofactor. At every odd-indexed eigenvalue both endpoint entries have the same sign, so the even drive must see it. If its prescribed scalar response has $s_e$ poles then $N\le2s_e$, including when arbitrarily many invisible rates were initially allowed. A private equal pair of leaves at any prescribed visible rate cannot cancel a path residue. Thus endpoint-split paths of any size, with any private equal leaf additions, admit a terminating bounded search ($2s_e+1$ split-path sites and at most two private leaves per observed rate). This sign count concerns the restricted physical class; it does not force arbitrary two-port disks to have path-shaped even dynamics.

## Appendix BN. Deciding the cross-kernel test at two independent rate differences

For a proper two-terminal cross entry with distinct real algebraic rates and algebraic residues, AI's strict-positivity condition is decidable whenever the differences of its rates span a vector space of dimension at most **two** over $\mathbb Q$. This includes every three-pole cross entry, also when the ratios of its gaps are irrational. Consequently AI and AI.1 give terminating yes/no synthesis on this class when both diagonals are free or one whole diagonal is supplied. A failed cross test rejects a fully prescribed Q18 input; prescribed values on both diagonals can impose further constraints, as BL shows.

In dimension zero or one factor out one exponential and test a univariate Laurent polynomial on $0<X<1$ (or use the constant sign). In dimension two choose positive algebraic, rationally independent numbers $a,b$ so every difference is an integer combination of them, by clearing denominators in a rational basis in the number field of the rates. After an everywhere positive exponential factor the density is $P(e^{-at},e^{-bt})$, where $P$ is a nonzero polynomial with real algebraic coefficients (clear negative monomials by a positive factor). At $t>0$ the two coordinates cannot both be algebraic: their logarithm ratio would be the algebraic irrational $b/a$, contrary to Gelfond–Schneider. This is a special real-exponent use of the transcendence argument in the continuous Skolem literature. [Chonev, Ouaknine and Worrell, §2.4, Theorem 2](https://arxiv.org/pdf/1506.00695)

Replace $P$ for the zero test by its square-free part $Q$ and discard the factors $X,Y$. Write $D=aX\partial_X+bY\partial_Y$. Then $Q$ and $DQ$ are coprime over the algebraic closure. Indeed a common irreducible factor $H$ of a square-free polynomial and its derivative would divide $DH$, hence $DH=cH$ by total degree, including the possibility $c=0$. The distinct monomials have distinct weights $ai+bj$, so this forces $H$ to be a monomial, already accounted for. Square-freeness persists over the algebraic closure in characteristic zero. Coprime bivariate polynomials over the algebraic numbers have only finitely many common zeros, all algebraic (equivalently eliminate each variable by resultants). Consequently the one-variable function $Q(e^{-at},e^{-bt})$ has **only simple zeros** for $t>0$. This applies to a repeated zero of the *original* density as well: after taking the square-free part it becomes a detectable sign change.

For a terminating zero test, first certify endpoint intervals free of zeros. At infinity the distinct real exponents give a unique slowest surviving term that eventually dominates the sum of the others; a rational threshold is found with certified exponential estimates. At zero compute successive exact algebraic derivatives until a nonzero one is found. This terminates by linear independence of the distinct exponentials (or their Vandermonde matrix). A Taylor remainder bound on $[0,1]$ and shrinking a positive rational endpoint certify the sign on a right neighborhood of zero. On the residual compact interval run two searches in parallel: seek opposite signs at two rational times, or subdivide into rational intervals whose interval enclosures all exclude zero. The former succeeds if a simple interior zero exists, and the latter if the absolute value has a positive minimum. Use certified nonzero endpoints in creating the compact interval; excess overlap with the already certified endpoint intervals is harmless. A constant $Q$ needs no search. If there is no positive-time zero, the sign of the original $P$ at one certified interior sample decides strict positivity. All tests halt, independently of a lower bound supplied by the user on the size of a positive minimum.

For a rational example take rates $2-\sqrt2,1,2+\sqrt2$ with respective residues $1,-c,1$. The two outer fractions sum to a rational function over $\mathbb Q$ for rational $c$. The strict test is $c<\min_{t\ge0}2e^{-t}\cosh(\sqrt2\,t)$, attained at $t_*=\operatorname{artanh}(1/\sqrt2)/\sqrt2>0$ by differentiation. The minimum is $2\sqrt2(3+2\sqrt2)^{-1/(2\sqrt2)}$, strictly between $3/2$ and $8/5$ (for instance by rational interval Taylor bounds). Thus the first rational choice gives an actual algebraic disk completion and the second prohibits every scalar completion. The separating threshold is transcendental by the same theorem. This calculation decides a projection of the response data; it does not provide the missing decision with two arbitrary diagonal budgets.

## Appendix BO. An exact path synthesis test with both diagonal responses prescribed

Take two terminals and the elementary checks in O. Write the rates as $\lambda_1<\cdots<\lambda_s$, $c_i=(R_i)_{12}$, $b_i=\sqrt{(R_i)_{11}(R_i)_{22}}$, and $w=-A_{12}$. Consider disks formed by putting in parallel finitely many pieces, each with exactly one simple path between its two terminals. Each piece may have arbitrary one-vertex attachments, including cycles and zero masses. Direct springs, terminal masses and private one-terminal loads are allowed. The following linear feasibility problem **decides exactly** whether this class realizes the full input. For each nonempty subset $J$ of the rates put
\[
 f_J(z)=\prod_{j\in J}(z+\lambda_j)^{-1},\qquad
 t_{iJ}=\operatorname{res}_{z=-\lambda_i} f_J(z)
\]
with value zero off $J$. Find $a_J\ge0$ such that, for every $i$,
\[
       \sum_J t_{iJ}a_J=c_i,\qquad
       \sum_J |t_{iJ}|a_J\le b_i.                     \tag{BO.1}
\]
The second inequality prices opposite signs at the same rate against the *measured* diagonal budgets. All coefficients are real algebraic. A feasible solution returns a disk with only measured rates in its normalized interior spectrum.

**A numerator lemma.** Suppose $H=N/q$ is reduced with simple denominator rates $\lambda_1<\cdots<\lambda_k$, positive leading numerator coefficient, and degree $l\le k$. Suppose all numerator roots are real, written $-\xi_j$ with $\xi_1\le\cdots\le\xi_l$ and $\xi_j\ge\lambda_j$. Then $H$ is a nonnegative sum of the $f_J$, including $f_\varnothing=1$. At any pole all nonzero summand residues have the sign of the residue of $H$.

To prove it, recursively remove a numerator factor $z+\xi$. In a finite gap $(\lambda_h,\lambda_{h+1})$ express the factor as the convex combination of the two endpoint factors with the same constant term. Cancel the chosen endpoint pole in each child. At all other poles the replacement factor has the original weak sign, so no split can introduce opposing residues. Above the last pole use $(z+\lambda_k)+(\xi-\lambda_k)$, canceling the pole in the first term. In each child the count of poles at most $x$ still dominates the count of remaining root rates at most $x$ for every real $x$. Indeed removing the later pole and the earlier root can only improve the count difference. When removing the earlier pole and the later root, the difference falls by one only between them. There is no intervening pole there, and immediately before that root the difference is at least its multiplicity, by the original condition at the root. Removing only a root improves the difference. Reducedness excludes equality of an uncanceled pole and a root throughout. After $l$ steps the remaining denominators give the claimed expansion. Its constant is $H(\infty)$.

This also gives an input-only positive synthesis test. Take $H=w_*+F_{12}$ for *any* $w_*\ge0$ satisfying the lemma on the reduced cross poles. Its proper atoms have no sign cancellation, so their absolute residue sums equal $|c_i|\le b_i$. The final direct spring uses the prescribed $w$. Existence of such a $w_*$ is a finite real algebraic question by factoring with ordered root variables and comparing polynomial coefficients. An identically zero proper cross needs only private leaves. As a check beyond the one-root-per-gap calculation in U, at rates $1,2,3,4,5$ the numerator $(z+5/2)^2$ over the full denominator gives $f_{345}/8+3f_{145}/4+f_{125}/8$, with subscripts listing rate indices. Its third-order decay gives zero total and zero first rate moment. Its prefixes cannot all be nonnegative, by summation by parts and its nonzero first residue.

**Necessity for a single path piece.** Let $P$ be the set of interior sites on its unique simple terminal path. Its total cross $-W_{12}$ is the product of the path spring constants times
\[
 \frac{\det(L_{I\setminus P,I\setminus P}+zM_{I\setminus P})}
      {\det(L_{II}+zM_I)} .                              \tag{BO.2}
\]
One proof eliminates every off-path site first. No off-path component can connect two path vertices, since that would give a second simple path. Thus only diagonal loads are introduced. The tridiagonal endpoint cofactor from V gives the path product and the determinant identity for a Schur complement gives (BO.2). A direct path with no internal sites gives just its spring. Endpoint loads do not affect the cross entry.

In the $L_{II}$ inner product, the eigenvalues of the mass quadratic form are nonnegative. The denominator rates, with multiplicities, are the reciprocals of its positive eigenvalues. Restrict the forms to coordinates zero on $P$ to obtain the numerator rates. The variational characterization in decreasing eigenvalue order puts each positive restricted eigenvalue at most the full one at that index. Hence the numerator rates dominate the corresponding denominator rates in increasing order, also for singular mass matrices. Canceling identical rates preserves the cumulative count inequality in the numerator lemma. The reduced poles are simple by the symmetric resolvent formula. The positive leading coefficients follow from positive definiteness of the spring forms and semidefiniteness of the mass forms. The lemma now applies to the actual total cross including its feedthrough. Discard its constant term. For each pole in this piece the sum of absolute atom residues is exactly the absolute local cross residue, at most the geometric mean of its two local diagonal residues. In parallel, positive semidefinite residue matrices add, so every local pole occurs among the global rates. Cauchy–Schwarz bounds the sum of these local geometric means by $b_i$. This proves (BO.1) without assuming common residue signs across different pieces. Private loads only increase the available budgets.

**Sufficiency and parameters.** Given $a_J$, at rate $i$ write $h_J=a_Jt_{iJ}$, $T_i=\sum_J|h_J|$ and $d=(R_i)_{11}$. If $T_i>0$, give each nonzero $h_J$ a rank-one residue with cross $h_J$, first diagonal $d|h_J|/T_i$ and second diagonal $T_i|h_J|/d$. Here $d>0$ and the sum of the second diagonals is $T_i^2/d\le(R_i)_{22}$. Allocate any unused diagonals, including the case $T_i=0$, to private one-terminal leaves. For each $a_J>0$ use O's endpoint Jacobi path on $|J|$ sites for these rank-one residues with cross $a_J f_J$. Give each path zero direct terminal spring. Put the paths in disjoint strips, add the private leaves, the one direct spring of stiffness $w$ if positive, and the prescribed terminal masses. The static row sums fix the remaining two constants. Static rank one guarantees the terminals are connected. An algebraic feasible solution can be chosen with at most $2s$ positive atom coefficients. Indeed add $s$ nonnegative slack variables in (BO.1). If the columns used in a nonnegative solution of the resulting $2s$ equations are dependent, move along a dependence until one active coefficient vanishes. Thus at most $\min(s2^{s-1},2s^2)+2s$ interior masses suffice, with algebraic parameters. The same sign-compatible sufficient test from the numerator lemma can be used on each allocated pair of S's triangle-free assembly.

**A sharp cost of cancellation.** At rates $1,2,3,4$ prescribe cross residues $(1,-3,5,1)$. The atoms $6f_{1234}+2f_3+2f_4$ realize them with absolute residue sums $(1,3,5,3)$. In any atom containing rate 2 with negative residue, rate 1 occurs with positive residue. The ratio of the absolute second residue to the first is $\prod_{j\in J,\,j>2}(\lambda_j-1)/(\lambda_j-2)$, at most three, with equality only for $J=\{1,2,3,4\}$. Rate 1 receives only positive residues. The prescribed second residue therefore forces all the first residue into $6f_{1234}$. That atom contributes $-1$ at rate 4, where the total must be $+1$. The minimum absolute sum there is exactly three. Thus, subject to the elementary checks, $b_4\ge3$ is necessary and sufficient in this class. In particular a common-sign atom expansion as in U is impossible, and the two inputs with equal last diagonals $3,3$ and $1,1$ give opposite decisions in (BO.1). Either choice has a positive semidefinite last residue.

## Appendix BP. A positive separating mass in the three-rate two-terminal problem

At three measured rates $\alpha<\beta<\gamma$, (U.2) decides the full response in a larger witness class. Allow parallel pieces that have a **positive-mass interior vertex on every simple path between their two terminals**, together with direct springs and private loads. Other sites and attachments in each piece are unrestricted. On passing (U.2), U.1 and O realize the data by parallel paths of positive masses and private leaves (the prefix construction pairs earlier positive and later negative cross residues by two-rate path atoms). Each nontrivial path has a positive separator. Thus all three inequalities are sufficient. The new part is necessity despite arbitrary unobserved rates on either side of the separator.

For one piece let $v$ be such a separator. Eliminate the massless sites, which cannot create any connection across the cut except through $v$. In normalized coordinates write $K$ for the positive-mass stiffness matrix and $B_i\ge0$ for the coupling to terminal $i$. There is no direct terminal feedthrough in this piece. The only possible common support site of $B_1,B_2$ is $v$. With $c_i$ now denoting its three local cross residues (zeros allowed), set $C=\sum c_i$ and $M=\sum\lambda_i c_i$. Then
\[
       C=B_1^{\mathsf T}B_2\ge0,\qquad
       M=B_1^{\mathsf T}K B_2\le K_{vv} C.              \tag{BP.1}
\]
The inequality uses the signs of all off-diagonals of $K$. All local visible rates belong to the measured global set by positive semidefiniteness.

Expose $v$ as a third port. Write $H$ for its diagonal response, $U_1,U_2$ for its displacement transfers from the original two terminals and $f=-W_{12}$ for the local cross. Clamping $v$ disconnects the terminals. Schur complementation therefore gives $f=H U_1 U_2$. Put $q=(z+\alpha)(z+\beta)(z+\gamma)$, $Q=qf$, $P_i=qU_i$. The $P_i$ are polynomials because every pole in a driven displacement is seen in the corresponding terminal diagonal, by orthogonal projection of $B_i$. The reciprocal at the cut is consequently
\[
 \frac{1}{m_v}e_v^{\mathsf T}(zI+K)^{-1}e_v
       =\frac1H=\frac{P_1P_2}{qQ}.                       \tag{BP.2}
\]
The positive factor on the left converts normalized displacement to physical displacement per unit force. In particular every eigenvalue seen by $e_v$ outside the measured rates must be a real zero rate of $Q$. This identity and (BP.1) hold for any pole count, with $q$ the product of the measured denominators.

Suppose $M>\gamma C$. Then $C>0$, $K_{vv}>\gamma$ and the spectral average $K_{vv}$ forces some rate $\rho>\gamma$ in the spectral support of $e_v$. Thus $Q(-\rho)=0$. Its degree is two with leading coefficient $C$, and its two root rates have sum $\alpha+\beta+\gamma-M/C<\alpha+\beta$ by the expansion of $f$ at infinity. The other root rate must therefore be less than $\alpha$. This is impossible. Indeed the lowest rate of each connected normalized interior block is visible at some terminal, by its strictly positive lowest eigenvector and a nonzero nonnegative terminal coupling. Every such block touches a terminal since the piece is connected. Hence $zI+K$ has nonnegative inverse for all real $z>-\alpha$. The common contact at $v$ when $C>0$ makes $f=B_1^{\mathsf T}(zI+K)^{-1}B_2$ strictly positive there. Also $q>0$ there. This proves $M\le\gamma C$ for each piece. The slowest residue is nonnegative by the large-time kernel and the leading overlap by (BP.1). Additivity gives all of (U.2).

This identifies a graph constraint on *every* realization of BM's three-rate example, whose $M/C$ exceeds $\gamma$. After deleting the terminals, at least one component joining both of them has no positive-mass interior vertex common to all its terminal paths. In particular even allowing arbitrary parallel pieces and arbitrary one-vertex loads, a two-terminal series-parallel core built by series and parallel composition of springs with positive masses at all series joins cannot realize this response. Flatten the top parallel compositions. Each remaining core is a spring or has a top series join which separates the terminals, and one-vertex loads preserve that separation. Conversely the positive constructions for (U.2) already have cores of this kind. The unrestricted disk in BM shows why rejecting a failure of (U.2) on the original Q18 problem would be incorrect.

### BP.1. An unrestricted multi-terminal decision from two short terminal spectra

Suppose $n\ge4$ and the input satisfies AF's hypotheses. Thus $C_{ij}=-W_{ij}>0$ on $z\ge0$ for $i\ne j$, and the three pairing products on each set of four terminals agree as rational functions. Let $s_j$ count just the distinct poles in $W_{jj}$. The following are sufficient input conditions for a **terminating yes/no decision for all disks**, with no bound assumed on the union of the diagonal spectra. Any one suffices.

1. At least two terminals have $s_j\le2$.
2. All off-diagonal entries of $A$ vanish and at least three terminals have $s_j\le3$.
3. Some off-diagonal entry of $A$ is nonzero, and at least two terminals with $s_j\le3$ have no incident nonzero off-diagonal entry of $A$.

Also, when all off-diagonal entries of $A$ vanish, condition 2 needs only **two** such terminals if the graph of positive leading cross coefficients $\sum_k(R_k)_{ij}$ has two vertex-disjoint edges. In particular condition 2 unconditionally covers three global rates and diagonal $A$ under the pairing hypotheses.

To prove these tests, use AF's forced common separator $v$ and its finite list of algebraic exposed matrices. In any witness put $U_j=p_j/H$, the displacement at $v$ under the $j$th terminal drive. For $q_j=\prod_{\lambda\text{ seen at }j}(z+\lambda)$, $q_j U_j$ is polynomial of degree at most $s_j$, and at most $s_j-1$ if $U_j(\infty)=0$. Indeed each positive site's transfer from $j$ has poles only where its projected input column is nonzero. A massless site's transfer is a static linear combination of these and the terminal drive by the massless equilibrium equations. Every pole of $C_{ij}$ also occurs in $W_{jj}$ by positive semidefiniteness. Hence for every $i\ne j$,
\[
              p_i=\frac{q_j C_{ij}}{q_j U_j}.             \tag{BP.3}
\]
The denominator polynomial is nonzero by transmission. It bounds the number of distinct poles of the actual branch cross $p_i$, irrespective of any poles seen only in its diagonals. Two distinct indices $j$ with this degree at most two suffice for every branch, since at least one is different from $i$.

For a positive mass at $v$, all $U_j(\infty)$ vanish. For a massless $v$, $H(\infty)$ is finite and positive by the scalar load formula and $H(0)>0$. The set of indices with $U_j(\infty)>0$ is exactly the set with $p_j(\infty)>0$. Since $C_{ij}=p_i p_j/H$, its pairs are exactly the edges with nonzero constant cross. If this graph is empty there is at most one positive feedthrough at $v$. Otherwise its nonisolated vertices identify the entire set. This proves the counts in 1–3. In the empty-graph case the product of any two $p_i,p_j$ with zero feedthrough is $O(z^{-2})$. For a massless separator all positive leading cross coefficients must therefore share the single possible feedthrough terminal. Two disjoint leading edges force a positive separator, proving the last assertion.

For the algorithm discard any exposed candidate with more than two poles in some $p_i$. The proof guarantees that every physical witness has a retained candidate. On the remaining candidates run AF's positive semidefinite diagonal allocation and slowest-residue and residue-sum tests on each branch. The proof of AF applies because each *actual candidate cross function* has at most two poles. Every other diagonal residue is a private leaf. Feasible allocations give algebraic disk realizations assembled in the prescribed order, and exhaustion of the list proves impossibility. This differs from requiring the entire set of potential poles common to the two AF.1 functions to have size at most two.

For example, use four terminals and a central unit mass. Join each terminal to the center through its own unit mass and two unit springs. With the center exposed, $p_i=1/(z+2)$ and $H=z+4-4/(z+2)$. Thus every $C_{ij}$ is $1/[(z+2)(z^2+6z+4)]$. At terminal 1 add a private leaf with proper weight one at each of $3-\sqrt5$ and $3+\sqrt5$. Their combined load is rational over $\mathbb Q$, and the whole input has three visible rates and diagonal $A$. At terminal 1 both $C_{12}C_{13}/C_{23}$ and $W_{11}+C_{12}C_{13}/C_{23}$ have all three poles. Thus (AF.1) fails there, while condition 2 decides the full input. One can add any finite number of private leaves at new rational rates at terminal 1 without changing the three local pole counts at the other terminals.

**A polynomial degree test even when every terminal sees many poles.** Keep the same pairing hypotheses. For each $i$, form the monic polynomial
\[
 G_i=\gcd_{j\ne i}(q_j C_{ij}),\qquad
 h_{ij}=-\deg_\infty C_{ij}
\]
where $h_{ij}$ is the order of decay at infinity (zero for nonzero feedthrough). For any admissible feedthrough pattern put $\epsilon_j=1$ for $U_j(\infty)=0$ and zero otherwise. If for each $i$,
\[
             \deg G_i+\min_{j\ne i}(h_{ij}-\epsilon_j)\le2,       \tag{BP.4}
\]
the same branch test decides every candidate with that pattern. Exhaust all patterns allowed by the preceding feedthrough argument, or use the patterns in AF's actual list. If all pass the degree bound the decision is unrestricted. Indeed the polynomials $V_{ij}=q_j C_{ij}/G_i$ for $j\ne i$ are relatively prime as a family. By (BP.3) each $(G_i/p_i)V_{ij}$ is polynomial, so Bézout's identity makes $G_i/p_i$ polynomial. Its degree is at most $s_j-\epsilon_j-\deg V_{ij}=\deg G_i+h_{ij}-\epsilon_j$ for each $j$. The denominator of $p_i$ in lowest terms divides this single polynomial. This proof uses no genericity assumption about zeros or residues. In particular at three global poles it suffices, regardless of constant cross terms, that for every $i$ some ratio $C_{ij}/C_{ik}$ with $j,k\ne i$ is nonconstant. Using the common global $q$ instead of $q_j$, the primitive row $q C_{ij}/\gcd_{k\ne i}(q C_{ik})$ then has an entry of degree at least one. Its polynomial multiplier in $q U_j$ can have degree at most two.

For a family separating the degree test from bounds on individual terminal spectra, join $n\ge4$ terminals to a central unit mass through private unit masses, with terminal spring $i$ and center spring one on arm $i$. Put $\mu_i=i+1$. The exposed crosses are $p_i=i/(z+\mu_i)$, and $H=z+n-\sum_i1/(z+\mu_i)$. The monic $q=H\prod_i(z+\mu_i)$ has $n+1$ distinct negative roots, none at an exposed pole. Indeed $H$ is strictly increasing between poles and goes from negative to positive infinity on every successive interval, including the two exterior intervals. Its last zero is negative since $H(0)>0$. Every root of $q$ is seen at every terminal via $p_i^2/H$. The poles at $-\mu_i$ cancel in the unclamped diagonals: their two singular parts in $W^+_{ii}$ and $p_i^2/H$ both have residue $-i^2$. Thus $q_j=q$ and
\[
               q C_{ij}=ij\prod_{k\ne i,j}(z+\mu_k).
\]
Here $G_i=1$ and $h_{ij}=3$ for every $i\ne j$. Since $A$ is diagonal, at most one terminal can have nonzero $U_j(\infty)$, in any of the candidate physical patterns. Formula (BP.4) gives two at every port. At every terminal one can additionally attach private leaves with proper weight one at every root rate of $q$. They add the rational load $q'(0)/q(0)-q'(z)/q(z)$, leave all cross entries fixed, and make (AF.1) fail at every port because $p_i^2/H$ and the exposed diagonal then have all $n+1$ of those poles. The decision from (BP.4) continues to apply with no short terminal spectrum.

## Appendix BQ. Strictly positive heat-response coordinates in every finite-spectrum sample limit

Let $r=\sum_\lambda\operatorname{rank}R_\lambda$ and choose the minimal symmetric proper realization $(\Lambda,C)$ of E. Write $v_j(t)=e^{-t\Lambda}C_j$ for the $j$th terminal's normalized heat-response vector. If the entire prescribed sample vector is in the arbitrary-wiring scalar closure of AY, there exist at most $r(r+1)/2$ vectors $y_a$ with
\[
 \sum_a y_a y_a^{\mathsf T}=I_r,\qquad
 t\longmapsto y_a^{\mathsf T}v_j(t)
 \quad\text{identically zero or strictly positive on }0<t<\infty
                                                               \tag{BQ.1}
\]
for each $a,j$. The same rows work for every terminal and time. In particular every proper cross heat entry in such a limit is identically zero or strictly positive at every positive time. This concerns the full matrix with finite diagonal data. The cross-only limit in AP can reach a nonzero function with an interior zero when the diagonal measurements are free.

For each port whose rate differences are rational multiples of a single real number, remove the slow exponential and substitute $X=e^{-\delta_j t}$, taking a positive common unit $\delta_j$ for those differences. Then (BQ.1) is a finite real algebraic test, including strict positivity on $0<X<1$. Different ports can use different units. A failed test excludes even approximation at the prescribed samples by scalar networks of unbounded size. Passing it imposes a condition on the observed vectors. AK.1 also exhibits failures of the physical force equations, so a force check is still needed.

**Three steps of a positive symmetric evolution.** For any nonnegative rectangular matrix $A$ and nonnegative unit vectors $f,g$, let $h=f^{\mathsf T}Ag$. Then $f^{\mathsf T}AA^{\mathsf T}Ag\ge h^3$. For $h>0$ put probability $f_i A_{ij}g_j/h$ on the edges with positive weight. The left side is at least $h$ times the expectation of $[(Ag)_i/f_i][(A^{\mathsf T}f)_j/g_j]$ under this law. The omitted terms when some weights vanish are nonnegative. The expected logarithm of the first ratio is $\log h$ plus the relative entropy of the first marginal with respect to $(f_i^2)$, and likewise for the second ratio. Jensen gives the claim. This is the three-edge path case of the tree homomorphism inequality. [Conlon, Kim, Lee and Lee, *Some advances on Sidorenko's conjecture*](https://arxiv.org/abs/1510.06533)

For a physical heat trajectory $u(t)=e^{-tK}B_j$, any coordinate set $S$ and $t>0$, this gives
\[
        \|1_S u(t/2)\|^3\le\|u(t/4)\|^2\,\|1_S u(t)\|.            \tag{BQ.2}
\]
Use $A=e^{-tK/4}$, which is symmetric and entrywise nonnegative. Choose $f$ in the direction of $u(t/4)$ and $g$ in the direction of $1_S u(t/2)$. Multiply the unit-vector inequality by the normalization factors and apply Cauchy–Schwarz on $S$. Vanishing normalizers satisfy (BQ.2) directly. The use of a positive starting time bounds the right-hand prefactor even in sample limits with diverging unsmoothed diagonal residues.

The same inequality has a direct measured form. Let $H_{ij}(t)=v_i(t/2)^{\mathsf T}v_j(t/2)$. At positive $a,b,t$ it gives
\[
 H_{ij}(a+b+t)^3\le H_{ii}(2a)H_{jj}(2b)H_{ij}(a+b+3t).
\]
Apply it to the two physical heat columns at $a,b$ and $A=e^{-tK}$, then take sample limits using AY. In particular a zero at time $t_0>0$ forces zeros throughout $(t_0/3,t_0)$, by varying $a+b$ and $t$, and hence identically by analyticity. This exclusion needs no zero-location oracle: if a nonzero target has such a zero, the inequality is strictly violated at some nearby positive rational parameters, certifiable by interval evaluation.

There is also an algebraic version at any pole spacing. With $S_0=\sum R_\lambda$, nonnegative terminal drives $d,e$ and $z>0$ it reads
\[
 \bigg(\sum_\lambda\frac{d^{\mathsf T}R_\lambda e}{z+\lambda}\bigg)^3
 \le(d^{\mathsf T}S_0d)(e^{\mathsf T}S_0e)
             \sum_\lambda\frac{d^{\mathsf T}R_\lambda e}{(z+\lambda)^3}.
\]
Here $A=(zI+K)^{-1}$ is symmetric entrywise nonnegative. For a sample limit, first smooth both drive columns for a fixed positive time and pass to the limit by AY's filtered Gram convergence. Then send the smoothing time to zero on the finite target spectrum. Quantifying all $d,e,z$ in this formula gives one real algebraic rejection test for arbitrary terminal count.

**Obtaining a common measure of directions.** The result is immediate for $r=0$. Otherwise choose $r$ linearly independent target vectors among all $v_j(t)$ at positive times. These span by independence of the distinct exponentials and minimality. In a sequence of approximants from AY take the corresponding physical heat vectors. All their pairwise inner products, including with any further positive-time observation, converge to their target values by the sample-measure argument of AY applied to exponential filters. Let $V_N$ be the matrix mapping the target basis to its physical counterpart. Then $V_N^{\mathsf T}V_N\to I$ and, for each fixed $j,t>0$, $\|u_{Nj}(t)-V_N v_j(t)\|\to0$ by expansion of the squared norm. Give each nonzero row of $V_N$ a point on the unit sphere in its direction $y$ and weight its squared length. Along a subsequence these finite measures converge weakly to $\mu$, with $\int yy^{\mathsf T}d\mu=I$. For $p_y(t)=y^{\mathsf T}v_j(t)$, positivity of the physical trajectory and norm convergence give $\int(p_y(t)_-)^2d\mu=0$. Taking rational times and using continuity makes all terminal trajectories nonnegative at every positive time on one set of full measure.

Apply (BQ.2) to sites whose row directions lie in a given Borel set $S$ on the sphere. For a set with $\mu$-null boundary, norm convergence at the three fixed times and weak convergence give
\[
 \left(\int_S p_y(t/2)^2d\mu\right)^{3/2}
   \le \|v_j(t/4)\|^2
       \left(\int_S p_y(t)^2d\mu\right)^{1/2}.                    \tag{BQ.3}
\]
This extends to every Borel set by measure approximation with continuity sets, using boundedness of the integrands. For example balls with null boundary form a basis, and their finite unions approximate a measurable set in measure by regularity. Thus the inequality can be used on sets chosen from the limiting trajectories themselves.

**Ruling out zeros whose location varies by site.** For a nonzero $p_y$ with a positive-time zero, the first such zero $t_0$ exists by real analyticity also at zero. Then $p_y(t_0/2)>0$. Fix a compact interval $[a,b]\subset(0,\infty)$ and $\eta>0$. Subdivide it into intervals of length at most $\delta$. In each interval collect the directions having a zero $t_0$ there with $p_y(t_0/2)\ge\eta$, restricting throughout to the full-measure closed set of nonnegative trajectories. These sets are measurable by projection with a compact time interval. At any mesh endpoint $t$ of this interval, for small enough $\delta$ their trajectories have $p_y(t/2)\ge\eta/2$ and $|p_y(t)|\le c\delta^2$. The second bound uses $p_y'(t_0)=0$ at an interior minimum. First and second derivatives are uniformly bounded on the relevant compact intervals because $y$ has norm one. Substitution in (BQ.3) bounds the measure of each such set by a constant times $\delta^2$. The union over the mesh has measure tending to zero. A countable union over intervals and positive rational $\eta$, followed by the finite union over terminals, proves strict positivity or identical vanishing for almost every direction.

Finally the mean of the matrices $yy^{\mathsf T}$ lies in the convex hull of matrices from this full-measure set, including when the set of allowed directions is not closed. To see this, take the closed convex hull in its affine span. A mean on a relative supporting hyperplane forces the measure onto that hyperplane, so restrict to it and descend in dimension. A relative interior point belongs to the ordinary convex hull, by approximating a surrounding simplex from that hull. Now apply finite-dimensional Carathéodory in the trace-one hyperplane, restore the total weight and absorb the weights into the vectors. This proves (BQ.1).

### BQ.1. A sharp three-rate factorization threshold and a uniform rejection for both diagonal budgets

At three equally spaced rates, factor out the slow exponential from each port's heat trajectory. Write $x,y$ for the exponentials of minus the rate gap times the two respective times. On two terminals, the cross heat measurement at the sum of the times becomes
\[
             P(x,y)=c_1+c_2xy+c_3 x^2 y^2 .
\]
If both terminal diagonals have poles only at the three rates, (BQ.1) expresses $P$ as a finite sum of products of nonnegative quadratics on $[0,1]$, each nonzero factor strictly positive on $(0,1)$. Call the cone of these sums with ordinary nonnegativity $\mathcal C$. The condition $P\in\mathcal C$ by itself decides exactly whether the cross data admit a simultaneous nonnegative heat Gram factorization for **some finite diagonal budgets at just these rates**. For the converse, start from a product representation and assign each pair of factor polynomials to the two ports on its own coordinate. Their within-port Gram matrices in the monomials $1,x,x^2$ might have off-diagonal entries. Cancel each entry $d$ at indices $i<j$ with a private coordinate of that terminal having function $\sqrt{|d|}(x^i-\mathrm{sgn}(d)x^j)$. It is nonnegative on the interval and introduces just the desired off-diagonal correction. The cross Gram already has exactly its three diagonal monomial coefficients by the polynomial identity for $P$. The resulting time Gram is precisely that of three positive semidefinite matrix residues. Additional private monomials allow any greater individual diagonal budgets. This is a factorization criterion. A physical realization must also produce the time evolution with a single spring matrix. This distinction also occurs in positive realization theory for discrete-time Hankel factorizations. [Benvenuti and Farina](https://www.kybernetika.cz/content/2003/2/217/paper.pdf)

There is a small semidefinite feasibility test for this entire cone. Put $h(x)=x(1-x)$ and $w=(1,y,x,xy)^{\mathsf T}$. Solve the polynomial coefficient identities
\[
 P=w^{\mathsf T}G w+h(x)(1,y)D(1,y)^{\mathsf T}
        +h(y)(1,x)E(1,x)^{\mathsf T}+k h(x)h(y),
 \quad G,D,E\succeq0,\quad G_{14}=G_{23},\quad k\ge0.          \tag{BQ.4}
\]
Every nonnegative quadratic on $[0,1]$ is a square of an affine function plus a nonnegative multiple of $h$, by the endpoint factorization in AQ (the zero polynomial is allowed). Thus products give (BQ.4). Conversely factor $G=TT^{\mathsf T}$. The quadratic form $v_1v_4-v_2v_3$ pulled back via $T$ has trace zero. A trace-zero symmetric form admits an orthonormal basis on which every diagonal value is zero: choose a unit zero between a nonnegative and a nonpositive direction and induct on its orthogonal complement. In this basis every column of $T$ reshapes to a rank-at-most-one two-by-two matrix. Its linear form on $w$ is therefore a product of two affine functions. Squaring and summing reconstructs $G$. The remaining terms already decompose into allowed products. This proves equivalence, and real algebraic feasibility makes the test exact.

For the family $P_a=a-xy+x^2y^2$, the exact threshold for membership in $\mathcal C$ is
\[
               a_*=(2+\sqrt5)/16.
\]
Every full scalar sample limit with nonzero cross of this form and diagonals on only those three rates in fact requires $a>a_*$. This applies regardless of the sizes of either terminal's diagonal residues. In AP's parameter $a=1/4+\epsilon$ the excluded interval extends through $\epsilon=(\sqrt5-2)/16$.

For the upper bound set $q(x)=(x-1/2)^2$ and
\[
 r_a(x)=4a-(8a+1/2)x+(8a-1/2)x^2.
\]
Direct expansion gives
\[
 P_a=16a q(x)q(y)+h(x)r_a(y)+r_a(x)h(y).
\]
At $a=a_*$, $r_a(x)=\varphi(x-\varphi/2)^2$, where $\varphi=(1+\sqrt5)/2$. Adding a nonnegative constant covers every $a\ge a_*$. Indeed for $a>a_*$ one can choose all nonzero factors strictly positive in the open interval: add a small positive constant to each factor at the threshold. The small resulting coefficient error can be absorbed into the surplus constant because $1\otimes1$ is interior to $\mathcal C$. Explicitly choose a basis of quadratics including $1$. The polynomials $1\pm\eta v$ for its nonconstant basis members $v$ are positive for small $\eta$. Their convex hull together with $1\pm\eta$ contains a neighborhood of $1$. Taking all products of these choices, their barycenter is $1\otimes1$ and they affinely span the whole nine-dimensional coefficient space (take first and mixed differences). Thus small perturbations of the surplus constant still have decompositions with strictly positive factors.

For the lower bound use the centered coordinates $X=2x-1$, $Y=2y-1$ and let $b=\varphi-1\in(0,1)$. Define a symmetric bilinear functional $L$ on the two quadratic factors by its matrix in the basis $1,X,X^2$,
\[
 L=\begin{pmatrix}
  1+b^2 & b & b^2\\ b & b^2/2 & 0\\ b^2&0&0
 \end{pmatrix}.
\]
It gives $L(1-X^2,g)=g(b)$. On two squares $(u+vX)^2,(s+tY)^2$ its value is
\[
           [us+b(ut+vs)]^2+b^2u^2s^2\ge0 .
\]
These identities prove positivity on $\mathcal C$ by the quadratic decomposition. On nonzero squares this expression can vanish only when $u=s=0$. If both factors are strictly positive on the open interval their pairing is strictly positive: a positive coefficient of $1-X^2$ on either side pairs with a strictly positive evaluation of the other factor, and pure squares can vanish in the pairing only when both have an interior zero. In the displayed decomposition of $P_{a_*}$ the first term pairs two multiples of $X^2$, and each remaining term evaluates $r_{a_*}$ at $x=(1+b)/2=\varphi/2$. Therefore $L(P_{a_*})=0$ whereas $L(1,1)=1+b^2>0$. The resulting inequality proves the exact cone threshold. At equality the strict-coordinate theorem (BQ.1) excludes any nonzero physical cross, even as a sample limit with finite prescribed diagonals.

A rational separating input takes rates $1,2,3$, $a=13/50$, both diagonals equal to $10$ at every pole, the specified cross residues $(a,-1,1)$, $D=0$ and $A=\operatorname{diag}(F(0)\mathbf1)$. The residues are positive definite, the static pair conductance is $a-1/2+1/3>0$, and the heat cross has the positive factor $(xy-1/2)^2+1/100$. Nevertheless $a<a_*$ rejects the input even if both diagonal budgets are raised arbitrarily at those three rates. AQ.1's pole-count bound gives just one here. For a positive control *below* the no-hidden-mode threshold $a=1/2$, take $a=12/25$ with even-channel weights $(24/25,5,2)$ and odd-channel weight $7$ solely at rate two in BM's orthonormal convention. BM.1 holds with $x=13/12$, $M=37/12$, $\theta=5/4$, $L=133/83$, squared couplings $13/72,3159/2656,667/2656$ and $t^2=110224/16675<7$. Its actual disk therefore has the same cross family and both measured diagonals on exactly the three rates. The construction and the exclusion give different bounds for physical synthesis; cone membership alone does not give a disk between them.

### BQ.2. A rational input on the boundary with a simultaneous nonnegative Gram factor

Use rates $1,2,3$, both diagonal residues $100$ at every rate, and cross polynomial
\[
          P=\frac{64}{441}-\frac{20}{63}xy+\frac{11}{63}x^2y^2 .
\]
Use zero terminal masses and diagonal $A$ fixed by the static row sums. All residues are positive definite, the static pair conductance is $59/1323$, and the discriminant in $xy$ is $-16/27783$. Thus the proper cross heat is strictly positive even before restricting the range of $xy$. The full time Gram has an ordinary finite nonnegative factorization at every pair of times. Nevertheless **there is no sequence of scalar networks, even with crossings, approaching its response at the samples of Q**.

To verify both assertions let $u,v=2/3\mp2\sqrt7/21$, with $0<u<v<1$, $u+v=4/3$, $uv=8/21$. Write $\operatorname{sym}$ for averaging with the version with $x,y$ exchanged. Direct expansion gives
\[
 P=\operatorname{sym}[(x-u)^2(y-v)^2]
 +\tfrac{64}{63}\operatorname{sym}[h(x)(y-1)^2]
 +\tfrac4{21}h(x)h(y).
\]
These are five positive product terms after expansion of the two averages. Split each term's scalar coefficient equally between its factors by square roots. All resulting monomial coefficients have absolute value at most two, so every entry of either within-port three-by-three coefficient Gram has absolute value at most $20$. The private two-monomial correction of BQ.1 adds at most $40$ to each diagonal while canceling all off-diagonals. Private monomials fill the diagonals to exactly $100$. This constructs the asserted simultaneous nonnegative features for the *given* two diagonals.

For the exclusion define a symmetric bilinear functional in the uncentered monomial basis $1,x,x^2$ by
\[
 L=\begin{pmatrix}539/32&63/4&59/4\\
                   63/4&44/3&41/3\\59/4&41/3&38/3\end{pmatrix}.
\]
It satisfies $L(h,g)=g(1)$ for every quadratic. For two monic squares with roots $U,V$, put $S=U+V$, $T=UV$. Their pairing is
\[
 (S-4/3,\ T-8/21)
 \begin{pmatrix}59/4&-63/4\\-63/4&539/32\end{pmatrix}
 (S-4/3,\ T-8/21)^{\mathsf T}.
\]
The middle matrix has positive first diagonal and determinant $49/128$. Thus the pairing vanishes precisely at the unordered pair of roots $\{u,v\}$. A nonzero constant square pairs strictly positively with every nonzero affine square since the moment matrix on $1,x$ for the functional $L(1,\cdot)$ has the same positive determinant. Together with the quadratic decomposition in BQ.1 this proves nonnegativity on the product cone. Each of the five exhibited terms pairs to zero, including $h(x)h(y)$ since $h(1)=0$.

Now suppose strictly positive interior factors existed as in (BQ.1). Since $P(0,0)>0$, some term has both factors positive at zero. Each of these has a nonzero affine square in its decomposition into a square and a nonnegative multiple of $h$. Every pairing of terms of the two decompositions must be zero. Thus both squares have roots from $\{u,v\}$, one of each. Neither factor can contain a positive multiple of $h$ because its pairing with the other square evaluates that square at one, strictly positive. The factors must then be squares with interior zeros. This contradicts (BQ.1), and proves the sample-limit exclusion for the specified rational input. Raising either measured diagonal at any of these rates preserves both the nonnegative factorization and the exclusion.

## Appendix BR. Exact three-rate tests for stars and minimum-order trees with arbitrary terminal contacts

Use two terminals and three observed rates $\alpha<\beta<\gamma$. Write $c_j=(R_j)_{12}$ and $J=(\gamma-\alpha)c_1+(\gamma-\beta)c_2$. The interior graph below is the graph of strictly negative off-diagonal entries in the normalized positive-mass stiffness $K$ *after* massless elimination. Terminal couplings $B=[B_1,B_2]$ may be distributed throughout this graph. A static pair spring and arbitrary terminal masses are allowed throughout.

**Star theorem.** The three inequalities (U.2), with the elementary full-input checks of O, decide whether a disk exists in which every normalized interior component is a star. The answer is the same if one also permits components of the form $K=D-kk^{\mathsf T}$ for diagonal $D$ and $k>0$. The star can have arbitrarily many leaves, with different masses and diagonal entries. Even when crossings are allowed, a three-rate pair with $J<0$ requires a component outside both classes.

For the proof consider one contributing component. Positive semidefinite addition restricts its visible rates to the three given ones. By AK, a negative local $J$ requires local middle rank two, hence multiplicity at least two for the eigenvalue $\beta$. Write the star as an arrowhead with hub $o$, leaf diagonals $\delta_i$ and leaf-to-hub entries $-k_i<0$. If $\beta$ is different from every $\delta_i$, a $\beta$ eigenvector is determined by its hub value, so multiplicity is at most one. Otherwise the hub value is zero and only the leaves with $\delta_i=\beta$ can have nonzero entries. Their entries must be orthogonal to the vector of their couplings $k_i$. For $D-kk^{\mathsf T}$ the same conclusions follow from $(D_{ii}-\beta)v_i=k_i(k^{\mathsf T}v)$. Thus the entire middle eigenspace in either case is the orthogonal complement of the positive unit coupling direction $t$ *on that group*, extended by zero elsewhere.

Replace that group by just its unit direction $t$ and use the other sites' coordinate vectors unchanged. These give an orthonormal nonnegative basis for the invariant complement. In this basis $K'$ has nonpositive off-diagonals and the retained drives $B'_j$ are nonnegative. At the group coordinate $g$, $K'_{gg}=\beta$ for the star and $K'_{gg}=\beta-\|k_{\rm group}\|^2$ for the rank-one update. Set $b_j=B'_{gj}$. The discarded cross residue obeys $c_2\ge-b_1b_2$ because the original two nonnegative columns have nonnegative inner product on the group. Only the slow and fast rates can be observed in the complement. Therefore $(\gamma I-K')B'_2=(\gamma-\alpha)P'_\alpha B'_2\ge0$. The ground projection is nonnegative because irreducibility and nonnegative couplings make the smallest physical rate visible, and the retained slow eigenvector is nonnegative. In the absence of a slow projection the right side is zero. Pair with $B'_1$ and keep the term at $g$. The off-diagonal signs there give
\[
    (\gamma-\alpha)c_1\ge b_1[(\gamma I-K')B'_2]_g
                       \ge (\gamma-\beta)b_1 b_2 .
\]
This proves $J\ge0$ and contradicts a negative contribution. The other two inequalities in (U.2) follow from the nonnegative slow projection and leading overlap. Conversely U.1 realizes any passing full input by parallel paths with at most three masses per path and private leaves at terminals. Each normalized component is a star, including a single site or edge. This proves the decision without imposing a static wiring bound.

**Five-mass tree theorem.** For $J<0$ there is an inverse spectral test for the *full input* deciding whether it has a realization with five positive interior masses and a normalized interior forest. The test applies even to competitors with arbitrary massless wiring or crossings. Success gives a five-mass disk with positive interiors and proves that five is the global minimum mass count among all disks. The rank requirements are $\operatorname{rank}R_\alpha=\operatorname{rank}R_\gamma=1$ and $\operatorname{rank}R_\beta=2$. Here and below use rate subscripts as labels for the measured matrices.

1. Choose a real $H>\gamma$ and four strictly positive weights $\sigma_\lambda$, for $\lambda=\alpha,\beta,\gamma,H$, satisfying $\sum\sigma_\lambda=1$ and $\sum\lambda\sigma_\lambda=\beta$. Construct the four-site Jacobi matrix $K_e$ with these eigenvalues and spectral weights at its first endpoint, taking negative adjacent entries. Let $O$ be its orthogonal matrix of eigenvectors as columns with $O_{1\lambda}=\sqrt{\sigma_\lambda}$. Equivalently impose these Jacobi and eigenvector equations directly as real algebraic constraints.
2. Choose two-entry real rows $d_\alpha,d_\beta,d_\gamma,e$, and set $d_H=0$. Require $R_\alpha=d_\alpha^{\mathsf T}d_\alpha$, $R_\gamma=d_\gamma^{\mathsf T}d_\gamma$, and $R_\beta=d_\beta^{\mathsf T}d_\beta+e^{\mathsf T}e$. Form the four physical rows $b_i=\sum_\lambda O_{i\lambda}d_\lambda$. Require $b_i\ge0$ entrywise and, writing $a=b_1$, require $a_1a_2+e_1e_2\ge0$.

All variables and comparisons are finite real algebraic data. The free modal rows retain the full two-by-two matrix constraints, including different diagonal budgets at the two terminals.

To see necessity, some connected component has $J<0$. It uses all three observed rates: with nonnegative slow cross and leading overlap, two contributing cross rates cannot give negative $J$ (a component starting at $\beta$ has nonnegative $c_2$). It must also have middle rank two by AK and a physical eigenvalue $H>\gamma$ by U.1. These exhaust the five masses, so the interior tree is connected, with the ranks and multiplicities just stated and $H$ invisible. Of the trees on five sites a path has simple spectrum, and the star theorem excludes the four-leaf star. The remaining tree has three arms of lengths $1,1,2$ at a vertex $p$. Each clamped arm has simple Dirichlet spectrum and an eigenvector nonzero at its attachment endpoint, by the Jacobi recurrence. If $\beta$ is absent from all three arm spectra an eigenvector at $\beta$ is determined by its value at $p$. If $\beta$ occurs in $k$ arms, taking the inner product of the driven arm equation with an arm eigenvector forces the value at $p$ to vanish. The $k$ possible arm amplitudes then obey one nonzero linear constraint at $p$, giving multiplicity $k-1$. Thus $\beta$ must occur in all three arms. In particular both one-site arms have diagonal $\beta$.

On the two one-site arms take the positive unit vector in the direction of their two couplings to $p$, and its perpendicular. The latter is an independent $\beta$ eigenvector. The former, followed by $p$ and the two remaining sites, is an invariant four-site Jacobi path with first diagonal $\beta$. Every endpoint spectral weight of an irreducible Jacobi path is positive. The original terminal columns on the two one-site arms have coordinates $(a_j,e_j)$ in the new two-dimensional basis, and their mutual inner product is nonnegative. This proves all the requirements.

For sufficiency, orient the coupling direction $(1,0)$ and the two terminal directions $(a_j,e_j)$ in a common orthonormal quadrant. This is possible because all three pairwise inner products are nonnegative and the terminal directions have nonnegative first coordinates: omit zeros, order the directions about $(1,0)$, and rotate the lowest angle to zero. In the antipodal vertical case the two terminal directions would have negative inner product. The three directions therefore span an angle at most $\pi/2$. Split the path endpoint into two sites of diagonal $\beta$ with normalized couplings to $p$ given by the old coupling times the coordinates of the rotated unit direction. Use the rotated terminal columns on those two sites. In the coupling and perpendicular directions this construction is exactly the prescribed path plus one independent $\beta$ coordinate. The five-site matrix is positive definite with the prescribed residues.

At least one of the six coordinates of the three rotated directions is zero. If one coupling to $p$ vanishes, its site is a separate one-pole component. The remaining connected component has at most four sites and cannot contribute negative $J$ by the same count above. Thus this case cannot occur on passing data with $J<0$. Likewise a split site with no terminal access is harmless to the drawing. In all other cases at most one split site touches both terminals. Draw that site as the end of the common four-site path, put the terminals on opposite sides and draw their fans to all required path positions. The other split site connects to $p$ and at most one terminal, and fits alongside the edge from $p$ to that terminal, reserving that edge's position when the direct edge is absent. An end with no terminal contact fits as a pendant edge. Both terminals share the outer face and a direct pair spring fits there. Finally use $h=K^{-1}B\mathbf1>0$, masses $h_i^2$, interior springs $-h_ih_jK_{ij}$ and terminal springs $h_i B_{ij}$ for positive entries. Add the prescribed pair spring and terminal masses. The static row sums recover the constant diagonals. This gives a disk with real algebraic parameters and proves the inverse test. It covers arbitrary shared couplings along the path and unequal terminal responses.

### BR.1. Which five-site tree measurements can require a faster rate?

There is a further reduction for **cross measurements with the two diagonal pole sets restricted to the three measured rates but their magnitudes free**. Allow arbitrary parallel sums of normalized interior trees with at most five masses each. The attainable cone of proper cross residues is generated by the path atoms of U.1 and the negative-$J$ cross triples of BM.1 (allow any sufficient middle diagonal budget). This gives a finite real algebraic decision for this projection, since at most three generating triples are needed by conic Carathéodory. For a full prescribed matrix one must still account for its diagonal budgets, as in the preceding inverse test.

Indeed only the five-site fork just analyzed can contribute a negative $J$. Fix its physical matrix. In the four-site Jacobi quotient the eigenvector at its largest rate $H$ alternates strictly along the chain, by Perron positivity after alternating the site signs. Thus its lift has the same sign at the two twin leaves $y,t$ and at the inner site $q$ of the long arm, and the opposite sign at the hub $p$ and the outer tip $x$. Every nonnegative terminal coupling orthogonal to this vector is a conic sum of two-site nonnegative columns balancing one coordinate of each sign. To see this match the positive and negative amounts coordinatewise until exhausted. Expand the bilinear cross response of the two original columns over these pairs of extreme columns. Each pair can itself be used in a scalar network, with no additional visible rate. Its normalized interior remains the same tree, and adding two terminals of degree at most two and an edge joining them gives cycle rank at most three. The graph is planar since a subdivision of either Kuratowski obstruction has cycle rank at least four. Removing the auxiliary edge gives a common outer face for the two terminals.

If the independent odd $\beta$ coordinate has nonnegative cross contribution, the even quotient has at most a rank-one middle residue and hence nonnegative $J$ by AK. The odd term only increases $J$. For a negative odd contribution the two extreme columns must therefore use distinct twin leaves. If their other endpoints differ ($p$ and $x$), they have disjoint supports and $J\ge0$ by U.1. If both use $p$, orthogonality at $H$ gives the coefficient ratio $B_p/B_y=k_y/(H-\beta)$ on the first column, and likewise for the second on $t$. For leading overlap $C=B_1^{\mathsf T}B_2>0$ this gives $B_1^{\mathsf T}K B_2/C=K_{pp}-2(H-\beta)<\gamma$, since $K_{pp}\le H$. Thus the only extreme pair that can have negative $J$ uses $y,x$ and $t,x$. Rescale its two columns inversely until they have equal coefficients at $x$. Their coefficients on the aggregate twin direction are then equal also: the orthogonality equation uses the same two nonzero coordinates of the high quotient eigenvector. At the twin pair the odd cross contribution is minus the product of these even coefficients, because the physical supports there are disjoint. Balanced identical twin couplings with disjoint terminal leads now reproduce the same cross function. This is precisely BM's split path, with no other terminal contacts. Its ratio of first rate moment to leading overlap exceeds $\gamma$ when $J<0$, so the parameter regime and inverse calculation of BM apply. Every remaining extreme pair passes (U.2) and has a path realization. Conversely each listed generator has the stated tree disk.

**At equally spaced rates parallel sums cannot enlarge the negative-$J$ cross region of the single split path.** Use the rates $1,2,3$ (the following moment ratios use the common gap as their unit). In the case $C_0=c_1+c_2+c_3>0$ set $x=(c_3-c_1)/C_0$, $M=(c_1+c_3)/C_0$. The split-path parameters in BM are exactly these $x,M$ and $C=2C_0$. Negative $J$ means $x>1$. For this range, define
\[
 g(x)=\inf_{u>0}\left[
    (u+3x^2/2)^2+3x^4/4-2x^2+\frac{(x^3-x)^2}{u}\right].
\]
A projected cross triple with $J<0$ is attainable by the whole parallel class above **if and only if $M>g(x)$**, and a single five-mass tree suffices. This is an effective test of a strict inequality by one existential real variable.

Indeed put $\theta>x$, $u=x(\theta-x)$. For equal rate gaps the numerator of $k_3^2$ in BM, with positive denominator $(M-x\theta)(\theta-x)$, is $M(\theta-x)-x^2\theta^3+2x^2\theta-x$. Solving positivity for $M$ gives exactly the displayed expression at $u$. It already exceeds $x\theta$ because its difference from $x\theta$ equals $x(\theta^2-1)(x\theta-1)/(\theta-x)$. Therefore $M>g(x)$ is equivalent to feasibility of BM.1 for the projected data: take $s_-=2c_1$, $s_+=2c_3$, and $s_0=r+2c_2$ with sufficiently large odd weight $r$. The strict inequality ensures $M>x$, so both outer weights are positive. BM then constructs the network. Any private equal leaves at the middle rate are immaterial to the cross and can be dispensed with when choosing the diagonal budgets.

To prove necessity for arbitrary sums, extend $g$ to $g(x)=x$ for $x\le1$. It is convex. On $x\ge1$ the first squared term is the square of a nonnegative convex function of $(x,u)$, and $3x^4/4-2x^2$ has positive second derivative. The last term is jointly convex because the quadratic-over-linear function $z^2/u$ is convex and nondecreasing in $z\ge0$, and $x^3-x$ is nonnegative convex there. Taking the infimum in $u$ preserves convexity. At one the infimum is one, and the right limit is one (take $u=x-1$). For $x>1$ the expression exceeds or equals $3x^4-2x^2$, whose slope at one is eight and which is convex on this range. Hence joining the line of slope one preserves convexity and $g(x)-x$ is nondecreasing everywhere.

For every path generator with $C_0>0$, (U.2) gives $x\le1$ and $M\ge x$ since $M-x=2c_1/C_0$. A negative-$J$ generator satisfies the strict bound from BM. In summing positive-$C_0$ triples, $x,M$ average with weights $C_0$, so Jensen preserves the epigraph and retains strictness if any summand was strict. A zero-$C_0$ generator, in the same units divided by the total positive $C_0$, adds increments $\Delta x\le0$, $\Delta M\ge\Delta x$ by (U.2) and $c_1\ge0$. Since $g(x)-x$ is nondecreasing, these increments preserve the bound and its strictness. A final $x>1$ requires at least one negative-$J$ generator. This proves the equivalence, including the strict boundary for the entire parallel class.

For this whole parallel class, the lower endpoint on the slice $(a,-1,1)$ at rates $1,2,3$ can be given explicitly when the two diagonals may be chosen on just those rates. Put $x=1/a-1$. For $0<a<1/2$, a split-path witness of the form BM.1 exists exactly when
\[
   1<x<x_*,\qquad 5x_*^4-124x_*^3+120x_*^2-16x_*+32=0,
                 \qquad 1<x_*<9/8.                              \tag{BR.1}
\]
Thus its infimum is $1/(1+x_*)$ (approximately $0.47381$). In BM the slice forces $C=2a$, $M=x+2$ and $d=e=1$. The freely chosen odd weight can meet $r\ge t^2$ and $r\ge2$ with even middle weight $r-2$. Put $B=2x^2+x+2$. Substitution gives
\[
 k_3^2=\frac{-x^2\theta^3+B\theta-x(x+3)}
                   {(M-x\theta)(\theta-x)},\qquad x<\theta<M/x .
\]
A nonempty interval already requires $x<2$. The cubic numerator on $\theta>0$ is maximal at $\theta_*=\sqrt{B/(3x^2)}$. Its maximum is positive exactly when $4B^3-27x^4(x+3)^2>0$, which factors as $(x+1)^2$ times the quartic in (BR.1). The quartic decreases on $[1,2]$: its derivative is $20x^3-372x^2+240x-16<0$ there. Its signs at one and $9/8$ are opposite. For $1<x<x_*$ the maximum is inside the admissible interval. Indeed $3x^4<B$ throughout $[1,9/8]$ (the difference $3x^4-B$ increases there and is still negative at $9/8$), and $B<3(x+2)^2$. This proves (BR.1), including exclusion of equality throughout this parallel class. The endpoint for unrestricted disks need not agree with this value.

A rational positive case inside the earlier gap is $a=19/40$. Use even weights $(19/20,23,2)$ and odd weight $25$ at rate two. Then $x=21/19$, $M=59/19$, and $\theta=11/9$ gives $k_3^2=1/15$, $t^2=25$. No private leaves are needed. The realized proper dimension is four and $J=-1/20$, so this five-mass disk is globally minimal. Private diagonal leaves at any measured rate may supply additional prescribed diagonal weight.

The five-site inverse test also covers data outside BM's symmetric-channel hypothesis. Starting with the $19/40$ example, define a new full input by
\[
 R'_\lambda=D_\lambda R_\lambda D_\lambda,\qquad
 D_\lambda=\operatorname{diag}\left(1+\frac1{1000(1+\lambda)},
                              1+\frac2{1000(1+\lambda)}\right).
\]
Take zero terminal masses and pair feedthrough, and set $A'=\operatorname{diag}(F'(0)\mathbf1)$, where $F'(z)=\sum R'_\lambda/(z+\lambda)$ denotes the new proper function. These rational data have $J<0$, since $2(19/40)(1+1/2000)(1+2/2000)<1<(1+1/3000)(1+2/3000)$. The two outer rank-one terminal directions are no longer proportional. A scalar fork representation follows by adding $(K+I)^{-1}B_j$ times $j/1000$ to its old column $B_j$. This has the indicated spectral effect and makes both columns strictly positive on all five sites. The raw coupling graph has a $K_{3,3}$ minor: contract the long arm and take its contracted vertex and the two twin leaves opposite the hub and the two terminals. The rotation in BR returns a planar five-mass realization of this same full input with the chosen zero feedthrough. This example tests the embedding step even when the starting scalar representation crosses.

### BR.2. Bounded synthesis for reduced forests with localized terminal contacts

For any two-terminal input, fix $k\ge1$. There is a terminating full-input decision for disks whose normalized positive-mass graph is a forest and in each component some active port has reduced couplings to at most $k$ sites. The choice of port may vary between components. There is no bound on the number of contacts at the other port, on the size of a massless region, or on the pole count at either port. The condition refers to the physical network after static elimination and is checkable on any bounded candidate. For example it includes the five-site hidden-rate tree and allows components with arbitrarily many branches at their hubs.

In a normalized tree component and for the chosen port $j$, write $s_j$ for the number of distinct rates in the measured $jj$ diagonal. A site at distance $d$ from the support of $B_j$ first has a nonzero coordinate in $K^d B_j$. Indeed shorter walks cannot reach it, and in length $d$ each contributing walk has the same sign $(-1)^d$. At least one occurs with nonzero weight. The vector $B_j$ is annihilated by the product of the $s_j$ measured linear spectral factors by positive semidefiniteness. Thus $d\le s_j-1$ everywhere in the component. The tree is covered by at most $k$ balls of that radius, and each ball meets any simple path in at most $2s_j-1$ vertices. Its treedepth is therefore at most $D=k(2s-1)$ for $s\ge1$ distinct global rates, by rooting the tree at any vertex. The affine case has no positive interior masses in a connected witness, by positivity of its lowest observed mode.

To use this depth bound on the *physical* graph, a massless region can meet at most two positive masses: all its mass contacts form a clique after static elimination, and the normalized graph is a forest. Together with the two terminals it has at most four marks. Apply the contact-preserving replacements of X in sequence. Each region then has at most six springs, with its additional interior vertices all massless, and its complete marked static contribution is unchanged. A connected replacement has at most seven vertices. Keep the rooted mass forest. Its two mass contacts, when both occur, are neighbors in that forest, hence comparable. Put any new massless interior sites of a replacement in a chain below its deepest contacting mass, or in a separate rooted chain if it has no mass contact. Physical interior edges now join ancestors and descendants at height at most $D+7$. Mass sites or terminals common to different replacements are identified only once.

Apply BF's subgraph thinning at this physical height. Its deletions and positive common rescalings cannot create a new reduced adjacency between surviving marks. Indeed the mass status of every surviving vertex stays the same, and a direct edge or a path through massless interiors witnessing a reduced adjacency in the thinned graph also existed before thinning. Each new mass component lies inside an old one. If its previously chosen port loses all contacts in this component, the other port could have many contacts, so the localized-contact condition requires a further step. Such a component has only one active port (connectivity guarantees at least one). Replace it by the at most $s$ private single-mass leaves of the scalar one-port formula, in a pendant sector at that terminal. Each new component has one contact. All other components retain at most $k$ contacts at the same active port as before, and the reduced graph remains a forest. These replacements can be made after static elimination of the one-port load: in the physical graph a massless region meeting its masses cannot meet a mass of a different reduced component, and it cannot meet the inactive terminal. It therefore attaches to the remainder only through the active terminal. Purely static two-terminal pieces can be kept separately. A conservative total vertex bound is $(s+1)$ times BF's $N$ at $n=2$ and $d=D+7$. Now apply Section 7 while checking the forest and port-contact conditions, which depend only on adjacency and which vertices are massless. This proves both directions for the original disk class.

## Appendix BS. Bounded synthesis from the number of distinct physical rates

Fix nonnegative integers $p,l$. At any terminal count there is an exact decision and algebraic synthesis for the following witness class:

* The full clamped interior pencil has at most $p$ distinct finite rate values, counting observed and invisible rates together. Multiplicities and the values themselves are unrestricted.
* Each simple interior path consisting entirely of massless vertices has at most $l$ vertices.

In particular **with positive interiors, bounding just the number of distinct invisible rate values suffices**. Given $s$ measured rates and a budget of $b$ additional rate values use $p=s+b$, even if invisible eigenvectors at any of these rates have arbitrarily large multiplicity. The theorem also decides disks with a $p$-rate bound and at most four contacts per massless region without an original path-length bound. The physical rate bound is preserved in the decision. No prior bound is needed on diameter, degree, cycle rank, number of positive masses or spring stiffness.

**Three vertex deletions and distances.** Let $G$ be the physical graph after deleting all terminals. Its spring quadratic form $L_{II}$ is positive definite. In its inner product the generalized mass form has a nonnegative self-adjoint operator, with positive eigenvalues the reciprocal finite rates, and possibly zero. There are at most $p+1$ distinct eigenvalues. Clamping $h$ further sites restricts this form and its inner product to a codimension-$h$ subspace. Interlacing puts at most $h$ restricted eigenvalues, counting multiplicity, in each open gap between successive distinct old eigenvalues, and none outside the old spectral interval. For example in such a gap the counting function below a point changes by between zero and $h$ upon restriction, whereas the old counting function stays constant. Thus at most $(h+1)(p+1)$ distinct eigenvalues remain, counting possible zero. This bounds the size of the **union** of all finite clamped rate sets over the components left by this single deletion.

In one of these components eliminate its remaining massless sites. The normalized positive-mass matrix of the resulting Dirichlet problem is positive definite with nonpositive off-diagonals, even though there may now be ground springs to the clamped sites. Within a component containing positive masses the reduced positive graph is connected. If two positive sites are at graph distance $d$ there, the corresponding entry of the $d$th power of the normalized matrix is nonzero, and the entries of every smaller power vanish when $d>0$. All shortest walks have sign $(-1)^d$. A real symmetric matrix with $m$ distinct eigenvalues is annihilated by a monic polynomial of degree $m$. Hence $d<m$, since every higher power would otherwise be in the span of smaller powers with vanishing entry. Each reduced edge can be followed in the physical graph by a path of at most $l+1$ edges, using positivity of the Dirichlet inverse on connected massless pieces. An arbitrary site of a component containing a mass is within $l$ edges of some mass. Components with no masses have at most $l$ vertices on a simple path. In particular, after deleting any at most three sites of $G$, every surviving component has ordinary graph diameter at most
\[
                   R=(l+1)4(p+1)+2l+1.
\]

**From diameter after deletions to a path bound.** The effective uniform quasi-wideness theorem for graphs excluding $K_5$ as a minor gives a computable $D=N(5,R,5)$ with the following property. From any set of more than $D$ vertices of a planar graph, deletion of at most three vertices leaves five selected vertices with pairwise disjoint radius-$R$ neighborhoods in the residual graph. This is the version for an arbitrary prescribed vertex set. [Dawar and Kreutzer, Lemma 3.3](https://arxiv.org/pdf/0907.4283)

Apply it to the vertices of a simple path in $G$. Deleting at most three vertices cuts that path into at most four pieces. Two of the five selected vertices remain in one piece, so they belong to the same residual component. The preceding diameter bound puts them at distance at most $R$, contradicting the disjoint neighborhoods. Every simple path in $G$ therefore has at most $D$ vertices. A depth-first search on each component makes every edge join ancestors and descendants and gives a forest of height at most $D$. This is where the disk's prohibition of crossings enters. The spectral diameter bound alone would allow large cliques. As a graph consequence, on any fixed excluded-clique-minor class the support graph of a symmetric matrix with nonpositive off-diagonals and at most $p$ distinct eigenvalues has bounded treedepth. Use $l=0$, shift its diagonal to make it positive definite, and replace three and five in the argument by $h-2$ and $h$ for excluded $K_h$.

**Thinning without introducing new rate values.** The following refinement of BF applies at any known physical interior treedepth $D$. At a vertex in its elimination forest keep as interface the terminals, that vertex and its strict ancestors. For the virtual root use only the terminals. Its child subtrees have disjoint interiors and attach only to this interface. Use the *entire separately driven interface response* of each child piece, with its interior masses, its springs to the interface, and no interface masses or springs lying wholly on the interface. All its entries have a constant part and simple proper poles at rates of its clamped interior pencil. At this step the clamped pencils of all child pieces are blocks of the global clamped pencil after deleting the at most $D$ interface interior vertices, using connected child components as in BF. Thus the union of the pole sets has size at most $(D+1)(p+1)$ by the restriction just proved. In particular the vectors recording all these coefficient matrices have joint dimension at most
\[
            k=(n+D)^2[1+(D+1)(p+1)] .
\]
Conic Carathéodory allows retention and positive common rescaling of at most $k$ child pieces, preserving their summed entire interface response. Scale all masses and springs inside each selected piece, including its incident interface springs. The new graph is a subgraph with the same terminal response. At zero frequency the preserved full interface response keeps the same contact connectivity through the children, by the static Dirichlet signs, as in BF. Each retained connected child touches the interface. Connectedness of the whole graph follows as in that argument.

To check the *physical* spectrum, ground just the original terminals and compute the determinant of the full remaining Dirichlet pencil. Eliminate these child interiors for generic $z$. The Schur complement on all other interior vertices is unchanged, since the full interface response of the children is unchanged. The product of clamped child determinants is the other factor in the determinant. Rescaling all data in a child multiplies its clamped determinant by a positive constant independent of $z$, even with singular mass matrices. Hence up to a nonzero constant the old global determinant is the new global determinant times the product of the clamped determinants of all omitted children. This polynomial identity proves that the new finite spectrum, *with multiplicities*, is contained in the old one. Purely massless clamped determinants are positive constants. The argument applies also if the interface is entirely grounded. Consequently one can repeat the step top down with the same $p$, without accumulating any invisible new rates. The forest restriction and the length bound on massless paths are inherited by subgraphs. There remain at most $n+\sum_{j=1}^{D}(1+k)^j$ vertices.

At this bound enumerate the embedded candidates and the choices of massless sites as in Section 7. The distinct-positive-rate count can be checked algebraically on $\det(L_{II}+zM_I)$, for instance by enumerating the multiplicities and at most $p$ positive rate variables in its factorization. An empty interior has determinant one. This yields a terminating decision with the imposed restrictions in both directions. If each massless region instead has at most four contacts, X first gives bounded local replacements with at most six springs per piece. They preserve the entire reduced marked stiffness and hence *all* physical finite rates, including invisible ones. Their massless paths have at most seven vertices. Run the bound with $l=7$ and check the four-contact restriction on the final candidates. Subgraph thinning cannot increase the number of contacts of a massless component, since retained vertices keep their mass status. This proves the variant.

For a check on what the bound controls, a positive star with $m\ge2$ equal unit leaves joined to a unit center by unit springs, with one unit terminal spring from the center to each of two terminals, has leaf-difference rate one of multiplicity $m-1$. The other two rates are the roots of $X^2-(m+3)X+2$, from the center and normalized leaf sum. BS applies with $p=3,l=0$ for every $m$. The determinant argument allows retention of one leaf with mass and incident stiffness both scaled by $m$, keeping the two observed rates and each terminal response. At the other extreme, BS with $p=s$ tests existence using only the measured physical rate values, with arbitrary multiplicities; U.1 shows why rejection at that budget alone does not decide Q18.

## Appendix BT. What the boundary response determines about minimum separators

Partition the terminals into two nonempty consecutive arcs $A,B$. Write $C=-W_{A,B}$, including its constant part, and let $h$ be its rank over the field of rational functions. A separator for this split is a vertex set whose deletion leaves no path from a surviving terminal in $A$ to a surviving terminal in $B$. Endpoints are allowed in a separator. The following bound counts **all interior positive-mass vertices belonging to at least one minimum separator for this split**, even if there are many different minimum separators.

For $h>0$, order rows and columns in opposite boundary orders as in K and define
\[
 d(A,B)=\min_{I\subseteq A,\ J\subseteq B,\ |I|=|J|=h,\ \det C_{I,J}\ne0}
                 \operatorname{ord}_{\infty}\det C_{I,J}.
\]
Here the order is denominator degree minus numerator degree after cancellation. In any witness at most $d(A,B)$ such positive-mass vertices exist. In particular a nonzero constant limit of one maximal minor rules out a positive mass on *any* minimum separator for that split. Take $d=0$ for rank zero.

**Counting sites from one linkage.** Formula (K.2) identifies $h$ with the maximum number of vertex-disjoint $A$–$B$ paths with distinct endpoints. A linkage can be trimmed at intervening terminals to give paths with only interior vertices between their endpoints. Conversely each nonzero minor supplies a linkage, and disk order gives every summand the same sign. By vertex Menger, $h$ is the minimum separator size. For a linkage with interior vertex set $U$, its summand in (K.2) decays at infinity to order exactly the number of positive masses in $U$. Indeed $\det(L_{D,D}+zM_D)$ has degree the number of positive masses in $D$: its leading coefficient is their mass product times the positive principal spring determinant on the remaining massless sites, with empty determinant one. Apply this to the numerator and denominator of the summand. Its leading coefficient is positive, so the order of the sum is the least order of any summand.

Choose a maximal minor attaining $d(A,B)$ and one linkage attaining its order. **Every** size-$h$ separator meets each of these $h$ disjoint paths exactly once. In particular every member of every minimum separator lies on this *same* linkage. Its interior contains just $d(A,B)$ positive masses. The argument counts their union, not a separate allowance for each separator. A crude input bound is $d(A,B)\le hs$ for $s$ observed rates, by using the common denominator of the entries of $C$.

**A terminating synthesis consequence.** Consider disks in which each positive interior mass belongs to a minimum separator for at least one consecutive split. Neither the choice of split for a site nor the choice of separator is supplied. Existence of such a disk is decidable with algebraic synthesis, including arbitrary massless wiring and invisible modes. Reject if any $d(A,B)<0$, by the linkage bound. Otherwise sum $d(A,B)$ over the finitely many unordered consecutive splits to get $b$. There are at most $b$ positive interior masses in such a witness. For each mass choose one witnessing separator and mark *every* member, including its massless members. Also mark all terminals. The total number of marks is at most $k=n+\lfloor n/2\rfloor b$.

Each connected component $H$ of the unmarked vertices is massless. Its contacts all lie on the exterior face of the piece consisting of $H$, its contacts and incident edges. To prove this for an interior contact $v$, take one chosen separator $S$ containing it. An $h$-path linkage for that split traverses $v$ on a path avoiding every other member of $S$. Its two half-paths reach opposite terminal arcs. In the graph with $S$ deleted, the component containing $H$ contains all its contacts outside $S$ and can meet at most one of the two terminal arcs. Choose the half-path ending on an arc disjoint from that component. After leaving $v$ it stays in the component of its terminal endpoint. It therefore avoids $H$ and every other contact, including those in $S$, and joins $v$ to the exterior without meeting the piece again. A terminal contact already has an exterior arc. This also explains why marking the massless members of the selected separators matters.

Apply the cofacial static replacement of N.2 in the inherited contact order. The full static Laplacian on the marks is a sum of the region contributions and the direct marked springs. Conic Carathéodory retains at most $m=\binom{k}{2}$ of these terms with positive rescalings; each needs at most $m$ springs in its original neighborhood. Restore the masses on the marks. This preserves the full response. It also preserves the chosen separator property: paths between surviving marks avoiding any set of marked vertices exist precisely when the corresponding marks are connected after deleting that set in the support of the marked static Laplacian. This follows by replacing passages through each connected unmarked piece by a clique on its contacts, or expanding clique edges back to walks. Thus the chosen sets still separate and their minimum sizes are unchanged by the measured rank test. The positive static connectedness criterion is preserved. A conservative vertex bound is $k+2m^2$. Section 7's finite disk search with a combinatorial check of the stated property gives the decision. If an input has a disk with masses outside all such separators, this bounded search need not detect it.

**Spectral information at a wider cut.** Let $S$ be an *interior* minimum separator of size $h>0$ for one split. Ground the original terminals and let $G$ be the principal $S,S$ block of $(L_{II}+zM_I)^{-1}$. Let $U_A,U_B$ be the displacement matrices on $S$ for the two sets of original terminal drives. For any nonsingular maximal minor, with $I\subseteq A,J\subseteq B$, one has the rational identity
\[
             G=U_{B,J}(C_{I,J})^{-1}U_{A,I}^{\mathsf T},
\]
where the second subscript selects columns. Indeed the diagonal block at $S$ after exposing it as ports is $G^{-1}$. Holding $S$ fixed disconnects the two arcs, so Schur complementation gives $C_{I,J}=U_{A,I}^{\mathsf T}G^{-1}U_{B,J}$. The selected square factors are invertible over the rational functions. Section 9.3 puts every pole of $U_A,U_B$ among the measured poles, including for massless sites. Consequently, if a rate invisible to the original terminals is visible in the force-to-displacement matrix $G$, **every** maximal minor of $C$ vanishes at its negative. These possible additional rates can be listed from the common roots of the nonzero maximal minors' numerators, away from measured poles. The list need not consist of actual rates. For positive-mass sites this visibility has its usual spectral meaning, by the principal resolvent formula and positivity of the compression of each spectral projection. If dropping any one terminal from the cross block leaves rank $h$, every minimum separator is interior: a maximal linkage avoiding that terminal cannot be hit by the other $h-1$ vertices of a separator containing it.

**Sharp two-channel check.** Put four interior unit masses $x,u,v,y$ on a square in that cyclic order, with a unit spring on each side. Give each its own terminal leaf with unit spring and zero terminal mass, labelled $1,2,3,4$ in the same order. Across $12\mid34$, use rows $1,2$ and columns $4,3$. With $w=z+3$ the cross determinant is $1/[w^2(w^2-4)]$: in the symmetric and antisymmetric combinations of the two rails the two transmission factors are $1/[(w-1)^2-1]$ and $1/[(w+1)^2-1]$. Thus $h=2$ and $d=4$. Each of $\{x,u\}$ and $\{y,v\}$ separates the arcs, so all four masses occur on minimum separators for this one split and the union bound is attained. Adding a unit-mass pendant leaf to $x$ leaves the order four by the linkage formula. Its mass belongs to no minimum separator for any split because a simple terminal-to-terminal path cannot use that leaf. This delineates the remaining unrestricted case.
