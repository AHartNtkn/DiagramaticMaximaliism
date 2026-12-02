#import "theme.typ": *

// =========================================================================
// CHAPTER 8
// =========================================================================
= Interactive Editing, Repaint Locality, and Continuous Dragging

#opening-puzzle(title: "Opening Puzzle · One Bit Flipped, One Rod Straightened")[
  Two everyday interactions test the heart of an interactive math interface. First, a user edits _one_ letter on the far left of a displayed word or tree: can we promise that nothing more than $R$ steps away will repaint, _and_ that undoing any sequence of edits restores every hidden track without path-dependent drift? Second, a user drags the free handle of two hinged unit rods smoothly out to full extension $r = 2$ and pulls back: how many bits of memory are needed to remember which side the elbow bent toward---and why does dragging two unnamed points through a half-turn force _two_ stateless modes?
]

== Compiling Discrete Rewrites into Continuous Local Motion

Suppose your domain specifies a discrete rewrite system (strings or port graphs) plus a finite list of contextual equations stating which parallel rewrite histories should count as the same proof or motion. Can we build a continuous geometric state space in which every elementary rewrite is a bounded-support local animation (dimension $<= 2$), disjoint rewrites slide past each other independently, and directed piecewise-linear (PL) homotopy classes of paths match the discrete history category _bijectively_?

- *Any supplied finite list of equations compiles faithfully:*
  - *Adjacent permutation swaps:* Monotone finite-PL paths avoiding triple coincidences realize _exact commutation classes_ (crossing lists per token).
  - *Finite string-rewrite presentations:* Compiling each parallel-path equation into ordered 2D triangles plus a reversible local cap (without requiring cancellation) realizes every presented history category bijectively on completed words, proved via barycentric threshold rounding.
  - *Branching rooted port graphs & coarse unrooted port graphs:* Retaining finite proxies plus attachment tables extends exact local PL realization to arbitrary rooted port-graph rewrites (with linear resting size), and shuffle triangulation plus quotienting _after_ triangulation extends it to unrooted port graphs modulo isomorphism (where e.g. two identical edits on opposite sides of a 4-cycle collapse their parameter square to the triangle $0 <= s <= t <= 1$).
- *Tracking a selected site through a rewrite:* When a site is selected on a directed cycle, an explicit rotation carries the mark forward, deletion clears it, and splitting a 2-cycle into a 4-cycle leaves two symmetric descendants exchanged by a half-turn---so an invariant editor must select _both_ descendants or clear the mark unless extra boundary orientation distinguishes one child.
- *Deciding whether a finite list of equations collapses ALL parallel histories:* What if you do not supply the path equations, and instead ask whether _some_ finite list of concrete contextual equations forces every pair of parallel directed histories to become equal? Even when the rooted port-graph system is *guaranteed terminating and confluent with linear run-length bound $f + 3$*, this question is *undecidable*. (A Turing machine consuming 1 fuel vertex per step creates two parallel $(n+2)$-step histories from an $n$-fuel chain whose every proper contiguous subpath is unique, yielding finitely many exceptions iff the machine halts.)

== Repaint Sensitivity, Spatial Radius, and Coherent Undo

Now examine what happens when a user edits a single position of a synchronized display. Look carefully at @fig-repaint: _three_ distinct interface costs are easily confused, and separating them explains every theorem in this section.

#guide-figure(
  "../figures/fig11_repaint_locality.svg",
  [Separating three distinct repaint guarantees. Top: *Prefix-XOR* forces a single edit on bit 1 to repaint the entire suffix (unbounded Hamming count _and_ unbounded spatial radius). Bottom: *First-bit-to-last-site* changes only *1* cell anywhere (bounded Hamming sensitivity), yet at unbounded distance $n - 1$ from the edit (failing spatial locality).],
  full: true,
  label-name: "fig-repaint",
)

=== 1. Read-only synchronized displays: sensitivity & spatial radius are decidable

Given a total synchronous regular compatibility relation (saying which display words or tree annotations are valid for each input), we want a regular display selector with minimal visual disruption on single-site input edits:
- *Bounded Hamming sensitivity on words:* Asking whether a regular selector exists that changes at most $K$ output sites _anywhere_ in the word (for some unprescribed finite $K$) is *completely decidable*, synthesizing both the regular selector and its exact worst-case sensitivity bound. (Subtlety: regularity matters---the relation fixing sorted binary words $0^* 1^*$ admits non-regular sorting with sensitivity 1, yet _every_ regular selector for it has unbounded sensitivity.)
- *Bounded spatial repaint radius on words:* Asking whether a regular selector exists that never changes any site at distance $> R$ from the edit (even allowing the selector to depend on word length and absolute position) is *completely decidable* via ultimate periodicity of block-effect sets $C_j$, synthesizing $(F, R)$ without any pre-supplied bound on $R$ or state count.
- *Optimal spatial repaint radius on ordered branching trees:* For same-rank label substitutions on ordered trees (where the policy may inspect the entire tree shape at load time), *deciding whether a finite repaint radius exists AND synthesizing a regular policy attaining the exact minimum radius* are both *decidable*. (*Proof idea:* Partition trees into zones of height $<= 2 k$; a single tree automaton tracks parent-zone compatibility with child pivot sets, and level-by-level transition maps over a finite domain are ultimately periodic, giving an effective finite cutoff on $k$.)
- *Shape-changing tree edits:* Once edits can _rewrite tree shapes_ via a finite library of linear local pattern replacements, deciding bounded repaint radius on surviving nodes immediately becomes *undecidable* (recursively inseparable via reversible 2-stack machines beside an arbitrarily long unary padding tail).

=== 2. Editable partial views: the razor-sharp Path-Independence Wall

Now allow the user to _edit_ a partial view directly while hidden data sits underneath, demanding exact undo. Four results fit together like clockwork:

#guide-table(
  columns: (1.65fr, 1.0fr, 2.15fr),
  full: true,
  headers: ("Editable Partial-View Guarantee", "Status", "Exact Characterization & Boundary"),
  rows: (
    ([Finite display graph + hidden fibres: equivariant, reversible, _path-independent_ updates], pill-yes(label: "Decidable (NP-c)"), [Exists iff each component's states partition into _admissible sections_ invariant under the component stabilizer. NP-complete already with 3 hidden states per display (3-coloring reduction).]),
    ([Unbounded words: _single-edge_ local undo with bounded repaint radius], pill-yes(label: "Decidable + Min R"), [Exact rational linear algebra: equal exterior-class fibre counts across $b arrow.r c$ stabilize in $<= |Q|$ subspace drops, computing the _exact minimum radius $R$_ and a synchronous regular bidirectional policy.]),
    ([Unbounded words: exact undo + _path independence_ + uniform finite repaint radius], pill-semi(label: "Undecidable"), [Undecidable even for a letter projection with equal-sized fibres at every length. Positive automaton enumeration still certifies feasible inputs. (A 48-state finite obstruction has a 9-cycle chart overlap forcing fractional weight $1/2$.)]),
    ([Multi-pane menu repaint tradeoffs], pill-yes(label: "Exact Pareto"), [Automaton cycle/longest-path analysis computes the _entire_ Pareto frontier of `(pane count, worst-case repainted cells, worst-case distance)` subject to joint separation.]),
  ),
)

#sidenote(title: "Why path independence hurts")[
  Compare rows 2 and 3: every single edge of a 48-state obstruction admits a clean radius-0 inverse, yet the 24 radius-0 global charts overlap in a connected graph containing an _odd 9-cycle_---blocking any global integral partition.
]

== Continuous Dragging, Singularities, and Mode Budgets

Now move from discrete letters to _continuous mechanisms_: a space $E$ of internal realizations (assemblies) projecting via a continuous semialgebraic map $p: E arrow.r B$ onto visible draggable controls $B$. Look at the two canonical pictures in @fig-dragging.

#guide-figure(
  "../figures/fig12_dragging_singularities.svg",
  [Panel A: Two unit rods pinned at $(0, 0)$ with handle on $(r, 0)$, $1 <= r <= 2$. Both elbow branches $(r/2, plus.minus sqrt(1 - r^2/4))$ merge at full extension $r = 2$; a 2-sheet covering (1 saved sign bit) restores either assembly on reversal. Panel B: Rotating two unnamed points through $180 degree$ closes a loop in unordered space while swapping their handles, forbidding any single global naming rule yet solved cleanly by two open modes ($x_1 eq.not x_2$ and $y_1 eq.not y_2$).],
  full: true,
  label-name: "fig-dragging",
)

Five crisp theorems classify every natural dragging guarantee:

1. *Offline prescribed drag tracking:* Given a semialgebraic mechanism $p: E arrow.r B$, initial assembly $q_0$, and prescribed continuous semialgebraic drag $gamma: [0, 1] arrow.r B$, deciding whether $gamma$ lifts continuously and constructing a semialgebraic lift are *completely decidable* (via Hardt triviality and real QE). Better still, for proper surjective $p$, _every_ drag lifts from _every_ initial assembly *if and only if $p$ is an open map* (decidable in FO over real algebraic numbers). A concrete three-bar linkage pinned at $(0, plus.minus 3/4)$ with tip $P_x in [-1/10, 1/10]$ is proper and surjective yet blocks dragging right from $A = (-1, 0), P = (0, 0)$, catching non-openness cleanly.
2. *Finite covering branch memory through mergers:* Ask for a finite covering $pi: C arrow.r B$ decoding continuously onto $E$ (so each control point keeps finitely many continuation states).
   - On _compact triangulated surfaces with nonempty boundary_ (for simplexwise-injective $p$), exact minimum sheet count is *computable* via cutting the surface to a disk and solving a finite integer linear program. (Two unit rods need 2 sheets; complex squaring $z mapsto z^2$ on the closed disk defeats _every_ finite cover because boundary degree would satisfy $2 k = 1$, even though $z mapsto z^2$ is open so every single drag lifts.)
   - On _periodic controls (the 2-torus)_, feasibility at unbounded degree is *undecidable* (encoding periodic Wang tilings).
3. *Continuous causal online lifting:* Ask for a single _causal_ lifting rule $(e, gamma) mapsto tilde(gamma)$ continuous jointly in initial state and path.
   - *General compact semialgebraic maps:* *Undecidable*---already for _open_ height maps $p: C Y arrow.r [0, 1]$ on closed cones $C Y$. Why? A continuous causal policy exists _if and only if_ the fibre $Y$ is *contractible* (undecidable for finite simplicial complexes). For $Y =$ interval, an explicit causal formula works; for $Y =$ circle, every individual drag lifts yet _no_ continuous online policy exists.
   - *Finite fibres & finite graphs:* *Completely decidable and constructive.* A proper semialgebraic map with finite fibres admits a continuous causal online policy _if and only if_ *$p$ is a covering map* (tested via openness + local injectivity in real QE, synthesizing a finite atlas of local inverse charts). For finite graph-to-graph maps, covering reduces to forbidding collapsed edges over nonisolated controls and verifying bijection of incident edge germs at every vertex.
4. *Alternating discrete panes & loop holonomy:* On finite update tables, checking inverse commands and declared commuting squares is decidable, and minimizing loop-holonomy "surprise" (maximum hidden states moved by any loop at a base display) is computable over fundamental cycles of a spanning tree. Remember from the 4-position star: putting two swaps in different panes does _not_ make them commute if they share the center.
5. *Stateless continuous role-assignment mode budgets:* Suppose an editor sees $n$ distinct moving points in the plane without saving drag history, and must assign roles modulo an interchange subgroup $H <= S_n$ using $r$ open stateless modes (each continuously choosing an $H$-coset).
   - *Full naming ($H = \{1\}$):* Exact minimum mode count is
     $ r_"opt" (n, \{1\}) = n + 1 - min_(p " prime") s_p (n), $
     where $s_p (n)$ is the base-$p$ digit sum of $n$.
   - *Universal $+1$ constructive algorithm:* For _every_ $n$ and _every_ subgroup $H <= S_n$, a terminating algorithm constructs a working open cover using at most *$r_"opt" + 1$ modes* (searching for an $S_n$-equivariant map to the $r$-fold join of $S_n / H$ that becomes ordinarily nullhomotopic).
   - *Exact classifications:* 1 mode iff $H = S_n$; 2 modes iff $H = A_n$; the *4-mode budget is completely decided for every input*; exact optima are computed for every subgroup at $n <= 5$, $n = 10$, and $n = 14$. Look at the surprise at $n = 10$: selecting *1 distinguished point* costs *6 modes*, whereas selecting an *unordered pair* costs *9 modes*---the exact same cost as naming all 10 points. (Closing the remaining $plus.minus 1$ exact-optimum gap for arbitrary subgroups, such as 3 vs. 4 modes for transitive 6-point actions of $A_5$ and $S_5$, remains open, while the constructive $+1$ cover already supplies a working interface.)

== Manipulative Epistemology, Fixed-Candidate Auditing, and Automated Repair

Why does dragging a diagram teach a learner things a static screenshot cannot? Formalizing interactive access under a fixed observation vocabulary yields a *strict four-level epistemic hierarchy* alongside unified fixed-candidate auditing (`dm.py audit`), offline HTML/SVG workbench compilation (`dm.py build`), and automated defect repair across finite, piecewise-linear, and affine domains.

#theorem-box(title: "Strict Four-Level Epistemic Hierarchy & Unified Auditing")[
  Under a fixed observation vocabulary, interactive access strictly refines distinguishability across four levels:
  $ cal(E)_0 subset.neq cal(E)_1 subset.neq cal(E)_2 subset.neq cal(E)_3, $
  - *$cal(E)_0$ (static single snapshot):* Sees only the current displayed observation $O(x)$.
  - *$cal(E)_1$ (memoryless reachable-set dragging):* Exposes $(O(x), \{O(z) : z in "Reach"_A (x)\})$, revealing interactive invariants and refuting accidental cues via $"Reach"_(cal(G))(x) inter \{not p\} eq.not emptyset$. (Crucial subtlety: allowing _endpoint programming_ collapses $cal(E)_1$ into $cal(E)_2$.)
  - *$cal(E)_2$ (path/history-aware manipulation):* Exposes transition-system hysteresis latches and base-return loop holonomy.
  - *$cal(E)_3$ (coupled multi-view editing):* Exposes multi-view repair non-commutation and equivariant lift obstructions (certified by the exact orbit-admissible criterion $F_"orbit" (u) eq.not emptyset$, which strictly refines stabilizer-only checking).

  Minimal separating models have sizes 3, 3, and 4 (with a combined 10-state strict witness). Both finite candidates (21-coordinate non-scalarized Pareto verdicts balancing table-freeness, cue refutation, commutation, orbit lifts, and exact rational `grid_margin`/`voronoi_margin` against sharp $2^(-(n+1))$ midpoint-chain and $d >= N - 1$ Euclidean penalties) and arbitrary-dimension semialgebraic continuous candidates (exact CAD, finite-jet commanded jump strata $Sigma_(cal(G))$, rational-view commutation, and 7-axis Pareto verdicts) are audited directly via `dm.py audit`.
]

When an audit flags a defect in a finite, rational piecewise-linear (PL), or rational affine diagram, four constructive repair theorems tell us exactly when the defect can be healed automatically and when a multi-defect conflict forces a Pareto choice:

1. *Multi-view commutation & minimal enrichment:* Repair $R$ commutes cleanly with view projection $pi$ _if and only if_ $ker pi subset.eq ker(pi R)$. When commutation fails, passing to the coarsest auxiliary enrichment kernel $K = ker pi inter ker(pi R)$ restores diagonal commutation with exact alphabet bounds ($sum n_v$ joint labels and $max n_v$ auxiliary symbols).
2. *Semantic cue repair:* Warranted observable cues form a complete powerset lattice with greatest element $I_O (H)$; pair discrimination is characterized by bipartiteness, while an observation-kernel obstruction $ker O subset.eq.not ker 1_B$ certifies that no cue repair over $O$ can rescue a task without changing the view itself.
3. *Unrestricted rational affine chart rescaling & symbolic Pareto frontiers:* Over arbitrary rational affine charts $(A, b)$ mapping into $[L, U]^d$, exact half-open cell-array linear feasibility computes the complete symbolic two-objective Pareto frontier (`grid_margin` vs. `task_radius`) alongside exact viewport packing bounds $N = product (floor(U_j / h + 1/2) - floor(L_j / h + 1/2) + 1)$. Even in 1D, exact rational suprema need not be attained: on $\{0, 4/5, 1\}$ inside $[-1/10, 19/10]$, `grid_margin = 8/45` is attained whereas `task_radius = 1/5` is an unattained supremum.
4. *Multi-defect non-collapse:* Greedy sequential repair is unsound: a minimal 3-state two-view conflict proves that repairing defects one at a time fails where joint synthesis succeeds, and the non-scalarizable frontier $\{(0, 3), (1, 1), (3, 0)\}$ proves no single linear weight vector recovers every Pareto-optimal repair.

== Nonlinear Curved Continuous Repair and Topological Obstructions

Move now from polyhedral and affine charts to *curved nonlinear semialgebraic manifolds in $bb(R)^d$ ($d >= 2$)* (such as circles, spheres, ellipsoidal bands, and folded algebraic curves). Five sharp results separate what curved interactive repair can synthesize cleanly from irreducible topological and algebraic walls:

#guide-table(
  columns: (1.45fr, 1.8fr, 1.55fr),
  full: true,
  headers: ("Curved Repair Phenomenon", "Exact Constructive Law", "Sharp Obstruction or Separation"),
  rows: (
    ([*Global retraction & jump-locus repair*], [Excising the minimal jump locus $Sigma$ yields an exact algebraic radial repair on $M without Sigma$, with exact spectral Federer reach $sqrt(lambda_"min") / lambda_"max"$ and certified rational operator-norm collar $mu / Lambda^2$.], [*Split-inclusion homology obstruction* (prototypically $S^1 subset D^2$) forbids any continuous retraction $M arrow.r L$; *Skopenkov undecidability transfer* makes continuous retractability of basic-closed polynomial sets undecidable already in fixed $bb(R)^9$.]),
    ([*Nonlinear view commutation & folds*], [Exact un-divided Sturm/GCD discriminant chains certify fold loci, and coarsest continuous refinement $(pi, pi compose R)$ restores commutation across folded sheets.], [Exact *fibre-ball commutation obstructions* block commutation for $alpha < 1$; Euclidean sheet splitting $(x, "sgn"(y))$ fails closedness for $d = 2, beta > 1$.]),
    ([*Curved semantic cues*], [Single-threshold quadratic cues cleanly separate concentric nested quadratic bodies.], [*Degree-1 vs. degree-2 separation:* No linear (degree-1) single-threshold cue can isolate an inner nested quadratic body without bleeding across the outer shell.]),
    ([*2D/3D curved-wall chart optima & PL separation*], [Exact centered diagonal chart optimization decides viewport and grid optima inside the declared budget.], [Certified *unattained irrational ($sqrt(2)$) and rational boundary-collapse (`50/49`)* suprema; universal curved-wall grid obstructions; sharp *PL collar separation* from exact curved law absorption.]),
  ),
)

#sidenote(title: "Honest symbolic ceiling")[
  For curved geometries beyond single positive-definite quadratic bands and quadratic-in-one-variable plane curves (such as general cubics or multi-equation curved intersections), the repair engine honestly reports `INCONCLUSIVE` rather than approximating with floats.
]

#takeaway-box(title: "Honest Promises for Editable & Draggable Interfaces")[
  Keep seven promises strictly distinct: (1) _read-only Hamming or spatial locality_ (decidable on words and same-rank trees), (2) _per-edge local undo_ (decidable with optimal radius), (3) _global path-independent local undo_ (NP-complete on finite spaces; undecidable on unbounded words), (4) _offline drag lifting vs. continuous online causal lifting_ (open maps vs. covering maps on finite fibres), (5) _stateless open modes_ (constructive within $+1$ mode for every symmetry group), (6) _epistemic access level $cal(E)_0..cal(E)_3$ and automated finite/PL/affine repair_ (audit via `dm.py audit`, avoid greedy sequential repair, preserve unattained rational suprema), and (7) _curved nonlinear repair_ (respect split-inclusion homology obstructions like $S^1 subset D^2$, excise minimal jump loci with certified rational Federer-reach collars, and distinguish degree-2 curved cues and exact curved law absorption from linear or PL approximations).
]
