# Q66 · Linked tree–polytope synthesis and bifurcation geometry

**Resolution:** the literal universal specification is false. The attached package gives explicit a counterexample to its universal rational-threshold requirement and a separate rational-coordinate obstruction, proves a corrected two-player synthesis theorem, implements that theorem, and verifies all four controls through one frozen pipeline.

This is a negative resolution of the universal claim together with a constructive result of stated scope. It is **not** a claim that an arbitrary-player solver, a general mixed-SPE enumerator, or an all-rational threshold algorithm has been implemented. Exact rational arithmetic on polynomial certificates can describe irrational algebraic values; requiring the values themselves to be rational is the false requirement.

The complete arguments are in [PROOFS.md](PROOFS.md); exact terminology is in [VOCABULARY.md](VOCABULARY.md); input, output, and verification contracts are in [SCHEMA.md](SCHEMA.md). The original request is retained as [Q66-request-01.md](Q66-request-01.md).

## 1. What has been resolved

| Requested assertion or deliverable | Resolution and evidence |
|---|---|
| Rational-coordinate-only interpretation of arbitrary-player Nash output | Refuted by an explicit rational \(2\times2\times2\) game with a unique irrational equilibrium. Algebraic certificates remain possible. PROOFS §2 and `verify_obstructions.py`. |
| Rational thresholds for every rational-coefficient one-parameter family | Refuted even for an affine \(2\times3\) bimatrix family: its sole support/count threshold is \(\sqrt2\). The implemented replacement computes exact algebraic thresholds. PROOFS §§3,8; `strata/irrational_drag.json`. |
| Literal single-utility-entry interpretation of the four-regime drag | Impossible: the other player's strict dominance at the Prisoner's Dilemma point remains unchanged. Control 1 itself permits one parameter changing several entries; that attainable interpretation is implemented. PROOFS §§4,10. |
| Tree, reduced normal form, best-response geometry, complete Nash, and CE synchronization | Implemented for rational two-player games and perfect-recall trees, with explicit maps and complete support polytopes. Original tree recovery from normal payoffs is not identifiable. PROOFS §§5–7,11–13. |
| Subgame-perfect equilibrium certification | Complete pure-SPE enumeration for accepted trees; all mixed Nash equilibria are also certified SPE when there are no proper subgames. General mixed-SPE enumeration with proper subgames is outside the executable contract; its finite polynomial formulation is given in PROOFS §11. |
| Exact law-absorption ledgers | 32 source-bound ledgers distinguish native mathematical laws from the external work that prepares and verifies the geometry. No law is inferred from pixels. PROOFS §13; `ledgers/`. |
| Exact bifurcation completeness | Proved and implemented for the declared Nash signature of continuous piecewise rational-polynomial bimatrix families. Every candidate point and open interval is evaluated exactly. PROOFS §8; `parameters.py`; `checker.py`. |
| Four mandatory controls | Atlas, mixed-only domination with segment collapse, one-information-set merge, and a fresh post-freeze asymmetric cyclic game all passed. Sections 5–8 below. |
| Isolated checker, mutation rejections, Node agreement, and freeze | 64 Python tests, 17 Node tests, 35 isolated checker replays, and unchanged frozen sources. Section 10; `results/verification.json`; `results/HOLDOUT-REVIEW.md`. |
| Offline interactive HTML/SVG explorer | Complete standalone `explorer.html`, with exact rational live solves and a separate exact algebraic-boundary certificate view. Actual event handlers and embedded HTML scripts were exercised in Node. Section 9. |
| Q58 reading and gesture comparisons | Exact finite reader catalogue with a proved geometric predicate and Bellman-optimal query depths; 340 input cases checked. Both views use the same parameter family and therefore the same declared jump set. Section 11. |

The universal positive completion condition cannot hold because a required universal assertion is false. The counterexamples close that assertion; the scope table prevents the implemented constructive result from being mistaken for the impossible specification.

## 2. Exact constructive contract

### Fixed inputs

The synthesizer accepts either:

1. a finite two-player normal-form game with rational payoff matrices \(A,B\in\mathbb Q^{m\times n}\); or
2. a finite rooted two-player extensive tree with rational terminal payoffs, rational chance probabilities, well-formed information sets, and perfect recall.

All labels are opaque strings. Player identity is the index 0 or 1; player display names may coincide. Strategy, node, action, and information-set labels are interpreted only through their declared equality and incidence relations. Relabeling does not change a computed payoff or equilibrium.

For normal-form input the output gives:

- every Nash equilibrium as a finite union of products of closed support polytopes, including positive-dimensional sets;
- all isolated equilibria and all pure equilibria;
- the complete correlated-equilibrium inequality system and vertex list;
- every pure strategy's exact best-response region;
- every strictly mixed-dominated pure strategy, with a maximizing domination margin and an exact mixture witness;
- maximum total welfare over Nash equilibria and over CE, with a strict separating CE witness when the gap is positive.

For extensive input it additionally gives every full pure plan, the explicit own-reachability equivalence, its quotient map, the reduced strategic matrices, terminal-distribution maps, every information-closed subgame, and every pure SPE. Perfect-information backward induction retains all tied optimal continuation choices. When the tree has no proper subgames, every computed mixed Nash equilibrium is an SPE. The flag `all_nash_certified_spe=false` means that this additional conclusion is not certified; it does not assert that Nash and SPE differ.

### Parameter inputs

A family has a rational compact interval, a finite rational partition, rational-polynomial matrix entries on each part, and equal endpoint values at adjacent parts. The matrices have fixed dimensions and strategy labels.

The parameter solver computes a finite exact decomposition and the minimal jump set for

\[
\sigma(t)=
\bigl(\text{attained exact support pairs},\;
\text{Nash cardinality},\;
\text{pure equilibria},\;
\text{support-cell dimensions}\bigr).
\]

Cardinality is an integer or the explicit value `continuum`. Coordinates themselves are not part of this discrete signature: they may vary smoothly without a qualitative jump. CE dimension, CE vertex count, and mixed-SPE predicates are not included in the implemented signature.

Rational parameters and fixed rational games use exact fractions. An irrational boundary is encoded by an irreducible polynomial, a rational isolating interval, and rational coefficient residues in the corresponding ordered algebraic field. At that boundary the solver computes the complete exact Nash and CE data in the field; it does not round the root.

### Declared boundaries

The executable contract does not include arbitrary-player Nash enumeration, imperfect-recall behavioral synthesis, general mixed-SPE enumeration when proper subgames exist, or parameterized extensive trees. These are distinguished from the proved impossibilities. General finite-player Nash and perfect-recall mixed-SPE conditions admit polynomial descriptions and exact semialgebraic methods, as explained in PROOFS §§8,11; this package does not implement such a general solver.

There is no size-independent runtime guarantee. Support enumeration, polytope vertex enumeration, full-plan expansion, and exact polynomial projection can require large finite computations. The demonstrations and saved evidence concern the concrete input sizes in this package.

## 3. Exact rationality boundaries

### 3.1 A rational game whose only Nash equilibrium is irrational

Give each of three players actions 0 and 1. Action 0 pays zero. Define the action-1 pure payoffs by

\[
u_1(1,b,c)=\frac13-bc,\qquad
u_2(a,1,c)=c-\frac{a+1}{3},\qquad
u_3(a,b,1)=\frac{a+1}{3}-b.
\]

These formulas specify eight rational payoff triples. If \(x,y,z\) are the probabilities of action 1, the three payoff differences are

\[
D_1=\frac13-yz,\qquad
D_2=z-\frac{x+1}{3},\qquad
D_3=\frac{x+1}{3}-y.
\]

At equilibrium \(y=0\) forces \(z=1\), which forces \(y=1\); \(y=1\) gives the reverse contradiction. Thus \(y,z\) are interior and \(y=z=(x+1)/3\). At \(x=0\), \(D_1=2/9>0\); at \(x=1\), \(D_1=-1/9<0\). Hence \(x\) is also interior and \((x+1)^2=3\). The unique equilibrium is

\[
(x,y,z)=\left(\sqrt3-1,\frac{\sqrt3}{3},\frac{\sqrt3}{3}\right).
\]

This refutes rational-number equilibrium output for arbitrary finite rational games. It does not refute algorithms using rational polynomials to encode algebraic numbers. The raw tensor is saved in `controls/three_player_obstruction.json`; `verify_obstructions.py` checks its coefficients and exact algebraic identities. Uniqueness is proved in PROOFS §2.

### 3.2 An affine family with an irrational jump

On \(7/5\le t\le3/2\), take

\[
A=\begin{pmatrix}1&-1&1\\0&0&0\end{pmatrix},\qquad
B(t)=\begin{pmatrix}0&t-1&1-t/2\\0&-1&-t/2\end{pmatrix}.
\]

Let \(p\) be the probability of the first row. The three column payoffs are \(0,tp-1,p-t/2\). Row indifference requires \(y_2=1/2\). Direct comparison gives the complete equilibrium set:

| Parameter | Row probability \(p\) | Column distribution |
|---|---:|---|
| \(t<\sqrt2\) | \((2-t)/(2(t-1))\) | \((0,1/2,1/2)\) |
| \(t=\sqrt2\) | \(1/\sqrt2\) | \(y_2=1/2,\ y_1+y_3=1/2,\ y_1,y_3\ge0\) |
| \(t>\sqrt2\) | \(1/t\) | \((1/2,1/2,0)\) |

Thus the exact jump set is \(\{\sqrt2\}\), with a segment only at the jump. The polynomial \(t^2-2\) has exactly one root in \((7/5,3/2)\), since its endpoint signs differ and its derivative is positive there. The generated certificate uses the tighter rational isolator \((239/169,577/408)\). Both encodings denote the same root. PROOFS §3 and `strata/irrational_drag.json` supply the proof and independently checked computation.

### 3.3 One parameter is not one changing utility entry

Changing only one utility entry leaves the other player's payoff matrix fixed. At a strict Prisoner's Dilemma point that other player has a strictly dominant action, which therefore remains dominant along the entire drag. The requested transition to Matching Pennies, where neither player has a dominant action, is impossible.

The successful atlas below uses one continuous parameter that changes several entries. For the genuinely narrower case of one affine utility entry, PROOFS §4 also proves a positive theorem: every Nash support-polytope threshold is rational, because every relevant determinant has rank-one parameter dependence and degree at most one.

## 4. The synthesis theorem and the exact links

For nonempty support sets \(I\subseteq\{1,\ldots,m\}\), \(J\subseteq\{1,\ldots,n\}\), define

\[
X_{I,J}=\{x\in\Delta_m:\ x_i=0\ (i\notin I),\ J\subseteq\operatorname{BR}_2(x)\},
\]

\[
Y_{I,J}=\{y\in\Delta_n:\ y_j=0\ (j\notin J),\ I\subseteq\operatorname{BR}_1(y)\}.
\]

These are bounded rational polytopes. Their exact-support parts are nonempty precisely when their vertices collectively give positive mass to every required support coordinate; averaging those vertices then gives a positive witness. The complete Nash set is

\[
NE(A,B)=\bigcup_{I,J}\bigl(X_{I,J}\times Y_{I,J}\bigr)
\]

over attainable support pairs. Soundness follows because every positive action is a best response. Completeness follows by choosing the actual supports of any equilibrium. Closed boundary points may belong to more than one stored product; they are not counted as distinct equilibria merely because several records denote them. Positive-dimensional products are retained in full. Rational vertex enumeration therefore suffices for a finite exact description, even when the set has irrational points. PROOFS §6 proves the vertex and clipping algorithms, attainment test, dimension calculation, and isolated-point filtering.

The best-response region for a row \(s\) is

\[
C_s=\{y\in\Delta_n:(A_s-A_i)y\ge0\text{ for every }i\}.
\]

It is empty exactly when a mixture of the other rows strictly dominates \(s\). The converse uses a finite convex separation argument, not a pairwise pure-strategy comparison. PROOFS §5 proves the equivalence and the strict positive-margin certificate.

For joint recommendation probabilities \(\mu_{ij}\), CE is defined by nonnegativity, normalization, and the obedience inequalities

\[
\sum_j\mu_{ij}(A_{ij}-A_{kj})\ge0
\quad(i\ne k),\qquad
\sum_i\mu_{ij}(B_{ij}-B_{i\ell})\ge0
\quad(j\ne\ell).
\]

Their intersection is convex. A Nash profile gives the independent law \(\mu=x\otimes y\), which satisfies all these inequalities. The correctly typed inclusion is therefore

\[
\operatorname{conv}\{x\otimes y:(x,y)\in NE(A,B)\}\subseteq CE(A,B).
\]

It is not an inclusion of marginal profiles directly into a joint-distribution polytope. Products of support-polytope vertices generate the convex hull on the left: expand any \(x\) and \(y\) as convex combinations and multiply their coefficients. This also makes the Nash welfare maximum exact, including continua. PROOFS §7 proves the inclusion and separation calculation.

The synchronization maps have distinct mathematical meanings:

| Domain → codomain | Exact relation |
|---|---|
| Full pure plans → reduced strategies | Quotient by equality of the player's own-reachable information/action pairs. Every full plan and quotient fiber is retained. |
| Reduced strategy pair → terminal probability law | Exact stochastic evaluation of the tree, including chance probabilities. |
| Joint law over reduced plan pairs → terminal law | Linear pushforward through the stored terminal distributions. |
| Mixed profile \((x,y)\) → independent joint law | Injective product map \(\mu_{ij}=x_i y_j\); marginalization is its inverse on its image. |
| Information-set merge → admissible plans | Restriction to plans choosing the same action at the two merged sets. This is not a quotient of all contingent plans. |
| Full law → plotted point | A declared coordinate projection. Equal plotted points need not denote equal laws. |

A normal-form matrix does not identify a unique historical tree. The normal-form tree pane uses a declared simultaneous-game realization. For extensive input, the pane uses the actual supplied tree. Likewise, strategic-form CE recommends a complete reduced plan before play; it is not identified with every extensive-form correlation concept.

## 5. Control 1 — continuous four-regime atlas

The family linearly interpolates between the following four games on successive intervals \([0,1]\), \([1,2]\), and \([2,3]\):

| \(t\) | Regime | \(A\) | \(B\) |
|---|---|---|---|
| 0 | Prisoner's Dilemma | `[[3,0],[5,1]]` | `[[3,5],[0,1]]` |
| 1 | Stag Hunt | `[[4,0],[3,2]]` | `[[4,3],[0,2]]` |
| 2 | Chicken | `[[4,1],[5,0]]` | `[[4,5],[1,0]]` |
| 3 | Matching Pennies | `[[1,-1],[-1,1]]` | `[[-1,1],[1,-1]]` |

Write \(p,q\) for the probabilities of the first row and first column. The complete qualitative classification is:

| Parameter | Complete Nash form |
|---|---|
| \(0\le t<2/3\) | Unique pure \((p,q)=(0,0)\). |
| \(t=2/3\) | Exactly two isolated pure profiles: \((0,0),(1,1)\). |
| \(2/3<t<3/2\) | Two diagonal pure profiles and one interior profile. Both interior coordinates are \((1+t)/(4t-1)\) on \((2/3,1]\), and \((3t-5)/(5t-8)\) on \([1,3/2)\). |
| \(t=3/2\) | Exactly two isolated pure profiles: \((0,0),(1,1)\). |
| \(3/2<t<5/3\) | Unique pure \((0,0)\). |
| \(t=5/3\) | \(\{p=0,\ 0\le q\le1\}\cup\{q=0,\ 0\le p\le1\}\). |
| \(5/3<t<7/3\) | Two asymmetric pure profiles and one interior profile. Both interior coordinates are \((3t-5)/(5t-8)\) through \(t=2\), and \(1/2\) from \(t=2\). |
| \(t=7/3\) | \(\{q=1,\ 0\le p\le1/2\}\cup\{p=1/2,\ 0\le q\le1\}\cup\{q=0,\ 1/2\le p\le1\}\). |
| \(7/3<t\le3\) | Unique fully mixed profile \((1/2,1/2)\). |

Consequently

\[
\boxed{\Sigma_{\rm atlas}=\{2/3,\;3/2,\;5/3,\;7/3\}.}
\]

The interpolation knots 1 and 2 are not bifurcations of the declared signature. The projection root \(8/5\) is also not a bifurcation. The algorithm keeps these auxiliary decomposition points for its proof and excludes them from \(\Sigma\) after exact comparison. The even count of two at the first two thresholds is allowed because those games are degenerate; no generic odd-count theorem is applied at a degenerate input. PROOFS §10 and `strata/atlas.json` verify every point and interval.

### Strict Chicken correlation surplus

At \(t=2\), in row-major order, take

\[
\mu=(1/3,1/3,1/3,0).
\]

Its four nontrivial obedience slacks are \((0,1/3,0,1/3)\). Each player receives \(10/3\), so total welfare is \(20/3\). The two pure Nash equilibria each have welfare 6; the mixed Nash equilibrium has welfare 5. Therefore the maximum over every convex combination of Nash product laws is 6, and

\[
\boxed{\max_{CE}W-\max_{NE}W=20/3-6=2/3.}
\]

This linear separating functional proves that the chosen CE law lies strictly outside the convex hull of all Nash product laws. See `certificates/atlas_anchor_2.json` and PROOFS §7.

## 6. Control 2 — mixed-only domination and segment collapse

For \(-1/2\le t\le1/2\), use

\[
A(t)=\begin{pmatrix}0&t&1\\1&0&0\end{pmatrix},\qquad
B=\begin{pmatrix}2&0&3/4\\0&2&3/4\end{pmatrix}.
\]

The half-and-half mixture of columns 1 and 2 earns 1 against either row, strictly exceeding column 3's \(3/4\) by \(1/4\). Neither pure column dominates column 3. Its best-response region is empty, and its payoff line lies at least \(1/4\) below the upper envelope.

With \(p\) the first-row probability, the complete equilibria are:

| Parameter | Equilibrium set |
|---|---|
| \(t<0\) | Unique \(p=0,\ y=(0,1,0)\). |
| \(t=0\) | Segment \(0\le p\le1/2,\ y=(0,1,0)\). |
| \(t>0\) | Unique \(p=1/2,\ y=(t/(1+t),1/(1+t),0)\). |

Thus \(\Sigma=\{0\}\). Negative drags select one segment endpoint; positive drags approach the other. The game is nondegenerate exactly when \(t\ne0\), so this segment is an actual knife-edge equilibrium set. The third row-payoff entry is 1 specifically to avoid a permanent irrelevant best-response tie. See PROOFS §9 and `strata/domination_drag.json`.

## 7. Control 3 — one information-set merge

Player 1 chooses \(U\) or \(D\). Player 2 then chooses \(L\) or \(R\). The leaf payoffs are

\[
\begin{array}{c|cc}
&L&R\\\hline
U&(2,0)&(0,2)\\
D&(1,1)&(3,0)
\end{array}.
\]

With two distinct information sets for player 2, the four contingent plans are \(LL,LR,RL,RR\), in branch order \(U,D\). The strategic matrices are

\[
A_{\rm PI}=\begin{pmatrix}2&2&0&0\\1&3&1&3\end{pmatrix},\qquad
B_{\rm PI}=\begin{pmatrix}0&0&2&2\\1&0&1&0\end{pmatrix}.
\]

Backward induction chooses \(R\) after \(U\), \(L\) after \(D\), then \(D\) at the root. This is the unique SPE, with payoff \((1,1)\). The unreﬁned Nash set is larger: root action \(D\), and a mixture with mass \(a\) on \(LL\) and \(1-a\) on \(RL\), where \(0\le a\le1/2\). Testing only the reached leaf would miss the off-path SPE restriction.

Now change only the information-set identifier of the second player-2 node so that it equals the first. Every node, edge, action, owner, and leaf payoff is otherwise identical. Plans must now choose the same action after both root choices, leaving \(LL\) and \(RR\). The normal form is the displayed \(2\times2\) leaf matrix.

The unique equilibrium is

\[
\boxed{p_U=1/3,\qquad q_L=3/4,\qquad (u_1,u_2)=(3/2,2/3).}
\]

The terminal law is \((1/4,1/12,1/2,1/6)\). No proper subgame survives the merge, so this mixed Nash equilibrium is also an SPE. The merge restricts contingent plans; it does not identify all four old plans by an equivalence relation. See PROOFS §12 and `certificates/information_separate.json`, `certificates/information_merged.json`.

## 8. Control 4 — actual post-freeze holdout

The source manifest was created before the actual holdout was encoded. A separate reviewer verified the manifest, drew fresh operating-system entropy using the frozen generator, ran the unchanged pipeline, and checked the result independently from the raw matrices using an adjugate formula.

The actual game is

\[
A=\begin{pmatrix}0&-11&5\\2&0&-11\\-1&11&0\end{pmatrix},\qquad B=-A.
\]

Its unique Nash equilibrium is

\[
\boxed{x=(11/27,71/378,17/42),\qquad
y=(11/14,13/189,55/378).}
\]

The payoff pair is \((-11/378,11/378)\). Every strategy has positive probability. The CE polytope is the single point \(x\otimes y\), no action is strictly dominated, and every joint law has total welfare zero.

The independent calculation gives

\[
\operatorname{adj}(A)=
\begin{pmatrix}121&55&121\\11&5&10\\22&11&22\end{pmatrix},
\qquad S=378,\qquad\det A=-11.
\]

Normalizing its column sums gives \(x\); normalizing its row sums gives \(y\). PROOFS §15 proves uniqueness of both Nash and CE for the positive-rate cyclic family, including the singular-matrix case. The actual instance and standard-library-only arithmetic replay are in [results/HOLDOUT-REVIEW.md](results/HOLDOUT-REVIEW.md).

| Record | Value |
|---|---|
| Frozen source and dependency files | 23 |
| Initial control inputs | 10 |
| Manifest SHA-256 | `0579ffc1c6ed4152e4e9ce88a82d9bb40b6156aa27cb17012d5d96d88eaa9ceb` |
| Raw holdout SHA-256 | `9fabe4060d58d85e54e891fec1d5facf793befd8bdc0ee627ed7564b93f42e45` |
| Frozen checker SHA-256 | `00be9c8c4796be3dd65397e1421dc4bd8aceeeb0d4224b5efd2418deb60031c4` |

The manifest freezes Python, JavaScript, requirements, and the HTML template. Rebuilding the HTML may change only its embedded JSON data. Inventory checks reject added executable sources. The holdout receipt binds its input to the manifest; generation refuses an existing holdout and refuses to refreeze it.

The actual rates were unknown before the freeze; the generator class was declared beforehand. The chronology is locally recorded, without external secrecy or trusted timestamp attestation. This is the precise blindness claim, not an independently administered external benchmark.

## 9. Offline linked explorer

Open [explorer.html](explorer.html) directly in a browser. It has no network dependency. Select a control, drag the payoff slider or enter an exact rational parameter, choose a Nash support profile or CE vertex, and inspect the linked matrix, tree, best-response, Nash, CE, and exact-law panes.

At every rational slider value, the independent JavaScript implementation solves the current matrices using BigInt fractions. The slider's decimal string denotes its exact rational value. Nash continua remain products of convex hulls; the selected profile is identified separately from the complete set. Chance edges show declared chance probabilities separately from unconditional reach probabilities. A selected joint law is pushed through the tree's exact terminal-distribution map.

Best-response lines are drawn for a one-dimensional opponent simplex; higher-dimensional simplices use declared projections. CE and Nash plots also disclose their projections. A projected intersection never establishes equality of full laws or CE membership: the explorer checks the complete selected vector against every exact obedience inequality.

An algebraic-boundary button opens its exact polynomial, isolator, field-valued solution, and signature in a separate proof pane. The live rational panes stay at their explicitly displayed rational parameter. The explorer does not pretend that a rounded rational input is the irrational boundary.

The mandatory Node suite executes the real UI event handlers and embedded offline HTML scripts. It compares all 32 fixed Python certificates, 25 packaged rational samples, 15 rational stratum points, 13 interval probes, one algebraic proof view, 37 pure terminal-law selections, and five uncatalogued decimal slider values. The optional graphical Chromium replay was skipped because no usable browser executable was installed. No visual-browser pass is claimed.

## 10. Independent verification and rejection tests

`checker.py` was developed separately from the producer. It imports no sibling module and launches no solver subprocess. `verify_saved_reports.py` copies only that file into a temporary directory and invokes Python with `-I` on every saved certificate.

The checker reconstructs the full expected data from the raw input: reductions, subgames, support polytopes, isolated equilibria, CE inequalities and vertices, best-response regions, maximal domination margins, welfare witnesses, projection polynomials, root coverage, exact point/interval signatures, and the minimal jump set. Checking only a proposed equilibrium point would not establish completeness; this checker also rejects missing support cells and omitted CE vertices.

Fixed rational reports use Python's standard library. Algebraic reports additionally use SymPy to establish irreducibility of the field polynomial; the checker performs its own rational polynomial, root-count, ordering, field, linear-algebra, and game reconstruction work. Independence means no shared producer implementation, not a claim of disjoint mathematical theorems or a machine-checked proof assistant.

The recorded post-freeze results are:

| Verification | Result |
|---|---:|
| Python unit tests | 64 passed |
| Node exact and interactive tests | 17 passed |
| Fixed certificates replayed with isolated checker | 32 accepted |
| Parameter-stratum certificates replayed with isolated checker | 3 accepted |
| Source-bound Q56 ledgers | 32 verified |
| Q58 finite input cases | 340 verified |
| Pipeline command statuses | 11 successful; the optional browser command reports a skip |
| Freeze before and after holdout replay | Unchanged |

Mutation tests reject forged Nash probabilities, deleted support cells, omitted CE vertices, changed CE halfspaces, false or nonoptimal domination claims, wrong welfare/envelope data, stale tree reductions, omitted subgames, changed information sets, fake bifurcations, deleted projection polynomials, omitted roots, wrong root isolators, noncanonical derived scalars, and altered executable inventories. Root-ordering tests distinguish distinct roots whose isolating intervals overlap.

Evidence is retained in [results/verification.json](results/verification.json), [results/isolated-replay.json](results/isolated-replay.json), the referenced logs, and [AUDIT.md](AUDIT.md). The pre-freeze run is separately retained under `results/verification-prefreeze.json` and `results/prefreeze-logs/`.

## 11. Q56 and Q58 conclusions

### Law absorption

The ledger is relative to explicit native mathematical operations. After source preparation, simplex membership enforces probability normalization; an information-set-indexed plan enforces one action per information set; upper-envelope halfspaces enforce best-response optimality; CE halfspaces enforce obedience and convexity; and choosing points in a certified support-polytope product enforces Nash best responses.

Producing those coefficients from the source game, proving complete enumeration, checking every subgame, and proving bifurcation completeness are external obligations. The ledgers mark them accordingly. `A` does not mean that arbitrary SVG pixels or arbitrary JSON are intrinsically correct. No local rewrite law is claimed without an implemented rewrite calculus. Inverse recovery of a historical tree from a normal matrix is unavailable. PROOFS §13 establishes the legal-state, coverage, and source-binding distinctions.

### Reading costs and Pareto comparison

For \(n\) payoff pairs with \(a_j\in\{1,3\}\), \(b_j\in\{0,2\}\), consider the task of deciding \(a_j<b_j\) for every \(j\). A point-and-step-roof construction makes this equivalent to all selected points lying in a selected polygon's open interior. `quality.py` evaluates actual exact point-in-polygon membership and the Bellman optimum for the declared finite query catalogue.

| View/interface | Sequential query depth | Spatial query depth | Stored records |
|---|---:|---:|---:|
| Raw matrix entries | \(2n\) | \(2n\) | \(2n\) scalar entries |
| Point/polygon geometry | \(2n\) | 1 | \(3n+2\) point/vertex records |
| Derived Boolean margin summary | \(n\) | \(n\) | \(n\) derived Booleans |

For \(n\ge2\), geometry and the margin summary are Pareto-incomparable on the two reading depths. Geometry improves the declared spatial depth relative to raw entries, but adding storage as a third objective makes geometry and the raw matrix incomparable. Construction reads all \(2n\) source payoffs and is accounted for separately. The general argument is in PROOFS §14; all \(4^n\) inputs for each \(n=1,2,3,4\), totaling 340, were checked.

For gestures, a draggable matrix and linked geometry that alter the same raw family have the same \(\Sigma_\sigma\). Locking the matrix while allowing the diagram to move would change the interface comparison and does not establish an intrinsic geometric advantage. The package reports identical jump sets for the two permitted gestures. These are formal catalogue results, with no claim about measured human speed, accuracy, or cognition.

## 12. Reproduce and inspect

From the extracted `q66` directory, with Python, Node, and the pinned SymPy dependency installed:

```sh
python3 -m pip install -r requirements.txt
python3 freeze.py verify
python3 run_all.py
```

To check only the delivered holdout and its parameter counterparts:

```sh
python3 -I checker.py certificates/holdout.json
python3 -I checker.py strata/atlas.json
python3 -I checker.py strata/irrational_drag.json
```

The full reproduction instructions, new-input commands, file inventory, and preservation of the original post-freeze record are in [README.md](README.md). Running `run_all.py` regenerates derived reports and records a new verification time; it does not redraw the holdout or alter the frozen executable sources.

## Sources and evidence hierarchy

The project-specific meanings of absorption and spatial/manipulative comparison use the supplied commit-pinned [framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md), [Q56](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md), [Q58](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md), and [test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md). Copies are retained in `context/`.

PROOFS.md supplies self-contained arguments for the new constructions and cites the primary game-theory and real-algebraic sources for the surrounding theory. Concrete results above are bound to the raw controls, exact certificates, standalone checker, and recorded replay. A passing finite test suite is evidence about this implementation and these cases; the universal two-player claims depend on the proved algorithms and the stated input contract.
