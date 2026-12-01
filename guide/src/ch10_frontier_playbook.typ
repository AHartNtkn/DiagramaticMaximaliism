#import "theme.typ": *

// =========================================================================
// CHAPTER 10
// =========================================================================
= The Open Frontier and the Designer's Field Guide

#opening-puzzle(title: "Where Does the Picture Come From?")[
  A learner may transform a vector and mix the outcomes. What in those rules suggests drawing a hull? Once the hull is visible, what can the learner prove with a single line? How much of that derivation can a designer repeat when the subject or the task changes?
]

== The Computational Landscape at a Glance

@fig-landscape distinguishes constructive algorithms, searches guaranteed to succeed on feasible inputs, and lower bounds or obstructions. A positive search can remain useful while the existence of a general failure test is open.

#guide-figure(
  "../figures/fig14_decidability_landscape.svg",
  [Examples of constructive synthesis, positive search, obstructions, the seventeen verified closed pillars (`Q55`--`Q62`, `Q64`, `Q66`--`Q67`, `Q69`--`Q71`, `Q73`--`Q75`), and the active Tier 1 / Tier 2 open frontier.],
  full: true,
  label-name: "fig-landscape",
)

== Closed Foundational & Synthesis Pillars and the Open Frontier

The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[research index] tracks the programme's frontier. Seventeen foundational and synthesis problems---the original four pillars (`Q55`--`Q58`), six wave-two closures (`Q59`, `Q60`, `Q61`, `Q62`, `Q64`, `Q66`), and seven wave-three/four closures covering inverse law absorption, Declarative Dragging (`D2` / Dragology), SONC visual proofs, bidirectional lenses, visual counterexamples, and finite-resolution conditioning (`Q67`, `Q69`, `Q70`, `Q71`, `Q73`, `Q74`, `Q75`)---are now independently replayed and closed, alongside three partial incorporations (`Q63`, `Q65`, `Q72`) awaiting companion executable zip replay.

#theorem-box(title: "Forward & Inverse Law Absorption and Universal Substrates (Q56 & Q67)")[
  Relative to declared native operations, local rule schemas, and external verifiers, Q56 partitions laws invariantly into *ambiently absorbed* ($sans(A)$), *locally rewritten* ($sans(L)$), *extrinsically policed* ($sans(E)$), and *unsupported* ($sans(U)$) tiers, proving exact coverage iff $d_b$ is legal and injective alongside sharp thresholds ($"dim"(P)$, $d_"face" (b)$, $d H(X) = 0$). Q67 (`62` formal cases, `125` assertions, `132` unit tests, pure-stdlib `-I` verifier) inverts this theory: it proves that *initial*, *minimum-dimensional*, and *canonical* realizations are strictly distinct (on affine chains $C_n$ min dim $= 1$ vs. initial dim $= n - 1$; on $bb(F)_2^2$ XOR min $= 2$ vs. initial $= 3$), establishes three constructive inverse theorems---table-only pointed-isotope Alexander recovery for finite Latin tables, the $e_i - e_j$ root-edge criterion for submodular base polytopes, and the closed-embedded leaf-relation criterion for global smooth quotients (separating the Möbius-band return-holonomy obstruction)---proves a sharp two-pane split for two true laws (arithmetic vs. geometric mean under affine binary ops, synced by nonconvex $u = 2^t$), and maps exact decidability vs. NP-complete 3D order dimension and undecidable PL-subdivision embeddability in $bb(R)^5$.
]

#theorem-box(title: "Parallel Spatial Quality, Manipulative Invariants & Finite-Resolution Conditioning (Q58 & Q75)")[
  Q58 equips a reader with coordinate-evaluated spatial primitives, strictly inverting sequential cell-lookup rankings across combinatorial, order, and continuous worlds and proving exact manipulative exposure ($"Reach"_cal(G) (x) inter {not p} eq.not emptyset$) and complexity thresholds (P/NP-c finite vs. co-$exists bb(R)$/PSPACE/$"NP"^(exists bb(R))$ semialgebraic). Q75 (`74` Python tests, `17` isolated `-I` systems, `18` primal--dual LP optima, `1,495` Node checks, `44`-file freeze) bridges exact realizability to finite-resolution displays $[0,1]^d$: it formalizes supremal scale-normalized margins $mu_Phi$ and condition numbers $kappa_Phi$, proves the exact $N$-target `D2` packing optimum $1 / (2 (ceil(sqrt(N)) - 1))$ and exponential midpoint-chain decay $mu_n^* = 2^(-n-1)$, separates monic coefficient vs. root radii and non-monotone fixed-phase grid snapping (`0.49/0.51`), and synthesizes lawful preconditioned charts (achieving gain `536169/203` on the blind `1/10007` oblique quadrilateral).
]

#theorem-box(title: "Uniform & Compositional Multi-Substrate Synthesis (Q55 & Q59)")[
  Promoted to pure-stdlib `tools/substrate_synthesizer/` (`126/126` unit tests, `38`-file freeze), Q55 discovers congruences/products, Latin cancellation matchings, formal concepts/topologies, and partial-cube cuts across finite algebras, lowering into *10 law-absorbing carriers* plus *3 disqualified baselines* with universal law ledgers and 11 parallel spatial metrics. Q59 (`69` new tests, `154`-file freeze, `25` controls, `58` native scenes, `646` countercodes) replaces the flat catalog with a compositional algebra of primitive combinators (`Product`, `Fiber`, `Overlay`, `Quotient`, `ActionGraph`, `PartialComposabilityOverlay`, `ConjugationOrbitOverlay`, `Transporter`) guided by Q56 absorption and Q58 parallel fronts, resolving partial heterogeneous categories and quandles, proving Horn-clause overlay bounds and exact conjugation absorption, and validating on a blind $C_2 times C_2$ action + partial transporter holdout (`198` answers).
]

#theorem-box(title: "Continuous, Auxiliary, Non-SOS Visual Proofs & Visual Counterexamples (Q57, Q60, Q62, Q70 & Q74)")[
  Q57 (`54` tests) and Q60 (`66` tests, `109` audited intervals, `408` isolated `-I` cases) derive certified equation-to-geometry views across quadratic/weighted means, Venn impossibility, strong subadditivity, quartic/Hopf/Lotka--Volterra dynamics, Legendre--Fenchel duals, evolute caustics, and multi-parameter $Delta_7$ fibers. Q62 (`106` tests, `60` claims) synthesizes auxiliary proofs directly from unlabelled claims and hits the non-SOS Motzkin sextic wall, which Q70 (`104` Python + `44` Node groups) closes via exact integer-power rational SONC / circuit-polynomial discovery, multi-circuit splitting, rational-SOS fallback, half-Newton non-SOS obstructions, and a global non-SONC separating functional on $(x+y+z)^2$. Q74 (`89` Python tests, `4,344` Node exact states, `20`-file freeze) builds the dual theory of Pareto-optimal visual counterexample synthesis and interactive refutation-by-dragging, proving H10/path/threshold obstructions, deriving bounded and analytic global infinite fronts across polynomials, critical graphs ($K_3$), and polygons, and validating on both a blind false cubic (`refuted`) and a blind true quadratic (`proved` via exact rational SOS).
]

#theorem-box(title: "Draggable Interfaces, Declarative Dragging (D2), Bidirectional Lenses & Proof-by-Dragging (Q61, Q64, Q66, Q69, Q71 & Q73)")[
  Q61 (`31,120` transitions), Q64 (Galois/character/Alexandrov dualities), and Q66 (game tree--envelope--polytope algebraic bifurcations) establish synchronized draggable and dual-kind views. Q69 (`17` isolated `-I` systems, blind $K_3$ 4-chip holdout) formalizes unweighted Euclidean `D2` dragging (Voronoi margin $delta/2$, Federer reach, covering memory, quotient--discrimination conflict, and disjoint-region rewrite locality). Q71 (`657` isolated `-I` runs, `344` rejected forgeries, blind W4 on `512` CNFs) compiles finitely enumerable guarded rewrite calculi into sound, separated, 4-slot paginated proof-by-dragging editors emitting history & canonical certificates plus halting obstructions. Q73 (`109` Python tests, `60,934` Node checks, `22/22` UI scenarios, blind 64-automata holdout) establishes certified bidirectional multi-view lenses---refuting universal PutPut failure via constant-complement product lenses (exact equal-fiber Set/continuous characterization), proving edit-pair stabilizer $G_((s,v))$ lift obstructions, coupled Q56 absorption ledgers, and strict/anchored counterfactual cross-view highlighting across permutations, planar minors, and 2D rational LPs.
]

#theorem-box(title: "Continuous Comparison Panels Across Resolutions (Q53 Constructive Picture)")[
  For compact semialgebraic convex reachability models $x mapsto D(x)$ (Hausdorff-continuous, reflexive, transitive), exact finite continuous panels can fail even on the radial disk $D(x) = [0, x]$ by continuity at the origin. Yet across every positive Euclidean resolution $epsilon in (0, 1]$, the exact sharp count on the unit $m$-ball $B^m$ is *$m + 1$* (three explicit continuous semialgebraic gauges on the disk, matching the Borsuk--Ulam / IVT lower bound). Furthermore, every 1D domain admits an exact 2-gauge panel, *every rational semilinear (polyhedral) domain* of arbitrary mixed rank admits an exact computable continuous piecewise-affine panel with no sample-dimension promise, and every constant-rank / full-ambient-rank domain with sample dimension $d$ has a common count at most $(q + 1)(d + 1)$. Conversely, even bounded-count domains can force growing formula complexity (no exact or jointly semialgebraic family), and dropping semialgebraicity refutes the uniform-count conjecture already in $bb(R)^3$ with rank-$<= 1$ convex ideals and sample dimension $<= 5$.
]

=== Tier 1 · Top Priorities (Core Mission — Work on These First)

Four standalone problems in `docs/research/open/` now target the highest-leverage remaining bottlenecks---multi-scale schematics, dynamic algorithm geometry, functorial morphisms, and measure-theoretic probability:

1. *Parametric schematic diagrams & hierarchical zooming (Q68):* Break the "$n <= 8$" tiny-instance trap with certified finite schematics valid for all $n >= n_0$ (rejecting small-$n$ deceptions) and multi-scale quotient/fiber zooming preserving law absorption and visual warrant.
2. *Diagrammatic algorithm & loop-invariant synthesis (Q76):* Compile iterative algorithms into law-absorbing execution substrates where native geometric steps preserve loop invariants, monotone geometric potentials bound termination, and halting exposes an exact optimality certificate (Euclidean GCD tiling, max-flow/min-cut, wiring inversion elimination).
3. *Functorial & commutative-diagram realizability (Q77):* Simultaneously lift diagrams of mathematical structures and morphisms into native geometric functors---proving sharp joint-dimension inflation theorems, split vs. non-split exact-sequence geometric obstructions, and Galois-connection realization criteria.
4. *Measure-theoretic & probabilistic diagrammatic realizability (Q78):* Synthesize law-absorbing substrates for conditioning/d-separation/Simpson's paradox (rank-1 mosaic alignment), optimal-transport couplings & Kantorovich duality (zero-crossing submodular vs. crossing non-submodular), and barycenter-preserving martingale stopping trees exposing unbounded tail-mass leakage.

=== Tier 2 · Pending Executable Replays (Substantial Partial Incorporations)

Three verified partial incorporations remain open in `docs/research/open/` solely for companion executable `.zip` upload and isolated replay:

- *Hybrid continuous--discrete `D2` dragging & Dragology combinators (Q72 --- partial incorporation, `Q72-resolution.zip` pending):* Report, proofs, holdout analysis & offline `demo.html` verified (derivative-bound patches, atomic-latch variation bound & impossible `(+,+,-)` bit refutation, 5-site Delaunay transverse active corner, overlapping-disc holdout walls).
- *Semantic vs. incidental crossings, curvature & ambient topology (Q63 --- partial incorporation, companion `.zip` pending):* Report & offline `gallery.html` verified (exact 3-term burden decomposition, rational Pappus/Desargues, Fano $5 = 2+1+2$ continuous/2-crossing witnesses).
- *Manipulable proof-net correctness, cut elimination & sharing (Q65 --- partial incorporation, companion `.zip` pending):* Report & offline `inspector.html` verified (3-schema Plump 2010 DPO confluence undecidability proof and rewriting fork).

#sidenote(title: "Parked computability & residual frontiers")[
  Six earlier open problems---nonlinear mixed-rank discontinuous traces & oracle-free bound extraction for continuous comparison panels (Q53), planar local consistency on arbitrary libraries (Q28), finite word-pair proof kits under independent cuts (Q35), finite first-order overlap bases on Rado-graph expansions (Q45), unbounded clique-width recognition for $F$-free graphs (Q47), and finite-type natural dualizability from a binary table (Q51)---are parked in the repository archive. Their constructive procedures on positive, bounded, semilinear, constant-rank, or finite inputs remain available whenever a concrete design calls for them.
]

== When a Question Needs One More Design Choice

The definition of a valid translation, proof or observation determines the following design decisions.

- *"What is the minimum geometric dimension of a theory?"* Pure substitution gluing always fits in 1-dimensional port graphs, whereas affine-symmetric swap polytopes force dimension $n - 1$ (Chapter 3) and exact metric views have their own computable minimum axis count (Chapter 4). Dimension is meaningful only once you declare which geometric observable or symmetry must survive.
- *"Is there a universal syntax-free proof geometry?"* Marked strips realize symmetric MLL, whereas classical cut reduction collapses Hughes's combinatorial proofs (Chapter 7), and intuitionistic sharing distinguishes proofs that unfold to the same normal term. You must specify _proof equivalence_ (which derivations count as the same proof) before choosing a surface.
- *"How should dependent path induction be drawn?"* Native port-graph normalization decides $Pi$-type $beta eta$-equality, and path transport is equality in the presented groupoid (Chapter 7). Extending further to full path induction $J$ or natural-number recursors requires choosing how open motives and fillers are represented and which deformations count as silent conversion.
- *"Is there a universal relational carrier or finite basis of views?"* Polygon and stencil carriers encode every finite signature, while rigid Euclidean symmetry fails on empty sets; power-cycle views have no finite first-order basis yet collapse to a single view under regular wire tracing (Chapter 6). Both answers depend entirely on the declared _reader language_.
- *"How do continuous rewrites track identities across splits and rotations?"* Coarse matched-step histories compile faithfully into $<= 2$-D local PL motions (Chapter 8), whereas keeping persistent _material vertex identity_ across rotations, deletions, or symmetric splits changes the target category and requires an explicit identity-transport convention.

== The Domain Designer's Quick-Reference Playbook

When designing a graphical interface or proof editor for a concrete mathematical subject, match what your user must _do_ against these eleven design tasks:

#guide-table(
  columns: (1.5fr, 1.75fr, 1.55fr),
  full: true,
  headers: ("What Your User Must Do", "Use This Constructive Tool", "Watch Out For This Wall"),
  rows: (
    ([*1. Decompose a domain* into modules or macros], [Fixed-box linear-regular test (Ch. 5), unique finite aperiodic factors (Ch. 5), symmetry fixed-point test (Ch. 4).], [Replacing primitives, opaque macro completeness, and faithful finite-monoid gluing are undecidable (Ch. 5).]),
    ([*2. Compute by geometry* (choose a wiring medium)], [Run all 4 exact wiring recognizers---acyclic, bends, cartesian, Frobenius + scalars (Ch. 5); Geiger PP wiring (Ch. 6); finite-table menus (Ch. 5).], [Global multi-pane faithfulness, finite briefs on presentations, and single linear wire alphabets are undecidable (Ch. 5).]),
    ([*3. Reason, normalize & prove visually*], [Symmetry-axis loci & rectangle cuts (Ch. 2), native $Pi$-graph normalizer (Ch. 7), intersection-promise pasting (Ch. 7).], [4D unrestricted cell reuse (Ch. 7), finite directed history bases (Ch. 8), and finite-model equational bases (Ch. 5) are undecidable.]),
    ([*4. Represent proof identity*], [Marked strips + disk switching for symmetric MLL; check sharing sensitivity on intuitionistic proofs (Ch. 7).], [Hughes classical cut collapses to 1 arrow; single-sheet MLL suffers genus $floor(n/2)$ and breaks swap gluing (Ch. 7).]),
    ([*5. Complete partial constructions*], [Sharp planar pin-conflict budget via near-unanimity (Ch. 9); planar consistency on an appropriate template (Ch. 10); polytime Hamiltonian-path menu (Ch. 7).], [Free MLL hint menus with reference proof are NP-complete; exact MLL LPs are superpolynomial (Ch. 7).]),
    ([*6. Choose observations & derived views*], [Tuple orbits, formal concepts & Petri nets (Ch. 4); minimal word menus (Ch. 6); per-quotient codes, min Euclidean axes & semialgebraic state views (Ch. 4).], [Unary tree marks (Ch. 6), subject-wide homogeneous codes, optimal boxicity, and polynomial state updates (Ch. 4) are undecidable.]),
    ([*7. Translate, synchronize & bridge languages*], [One-way streaming/Choffrut, vertex-merge traces, total independent labels, additive & reversible bridges (Ch. 6); alignment matchings (Ch. 4).], [Two-way regular word translators, partial compatible-pair labels, and one-way asynchronous commuting bridges are undecidable (Ch. 6).]),
    ([*8. Specify discrete gestures & local undo*], [Convex swap panes & distance-cut token orders (Ch. 3); bounded Hamming/spatial read-only repaint, single-edge undo & Pareto menus, finite coherent sections (Ch. 8).], [Uniform finite-state comparators (Ch. 3), path-independent unbounded repaint, shape-changing tree edits (Ch. 8), and MLL reconfiguration (Ch. 7) hit hard walls.]),
    ([*9. Lift continuous controls & dragging*], [Offline semialgebraic lift & openness test, bounded-surface branch-cover ILP, finite-fibre covering-map online atlas, stateless modes within $+1$ (Ch. 8).], [General online causal lifting (cones), torus branch covers (Ch. 8), and tie-free rotating captions (Ch. 2) are obstructed/undecidable.]),
    ([*10. Realize physical behaviors*], [Static planar spring circular-minor test, $2s+3$ dynamic sample verification, 1-pole & clique-free closure (Ch. 9).], [Planar crossovers are undecidable; hidden physical rates cancel invisibly; approximation does not imply exact attainment (Ch. 9).]),
    ([*11. Compare feasible designs & quality*], [Perturbation, finite reading trees, real quantifier elimination, and optimal regular policies for indexed displays (Ch. 2).], [Exact domain-wide relative cue dominance (Ch. 2) and linear-vs-exponential proof-size comparison (Ch. 5) are undecidable.]),
  ),
)

#takeaway-box(title: "Test the Interface Promise")[
  Choose a concrete task and give both a successful witness and a case that forces rejection. Determine which part of the drawing supplies each step of either argument. If different constructions have the same visible endpoint, preserve their witnesses separately whenever the lesson asks the learner to justify how the endpoint was obtained.
]
