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
  [Examples of constructive synthesis, positive search, sharp obstructions, established general-theory foundations, and the remaining executable ceiling.],
  full: true,
  label-name: "fig-landscape",
)

== General-Theory Foundations and Strategic Next Directions

The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[research status page] tracks the programme's active priorities, while all historical proof reviews and submission records live in the repository archive. Across the live toolkit (`tools/dm.py`), established general results organize cleanly into four mathematical themes:

#theorem-box(title: "Law Absorption, Compositional & Task-Conditioned Carrier Discovery, and Interior Unification")[
  Relative to declared native operations, local rule schemas, and external verifiers, laws partition invariantly into *ambiently absorbed* ($sans(A)$), *locally rewritten* ($sans(L)$), *extrinsically policed* ($sans(E)$), and *unsupported* ($sans(U)$) tiers, with exact coverage iff the reading map $d_b$ is legal and injective alongside sharp dimension and conservation thresholds ($"dim"(P)$, $d_"face" (b)$, $d H(X) = 0$). Because one-hot encoding realizes every finite algebra inside an unrestricted mixed clone (and faithful permutation realization of arbitrary finitely presented groups is Adian--Rabin undecidable), anti-table-cheat discovery is strictly *policy- and grammar-relative* (`carrier_discovery`, `multipoint_carrier_discovery`, `algebraic_carrier_discovery`, `compositional_carriers`, `task_carrier_synthesis`): beyond single-family algebraic discovery scaling up to $|A| = 64$, automatic heterogeneous factorization discovers cross-family coupled carriers (`permute`, `matrix_action`, `affine`, `lattice`, `projective_linear`) with exact relational-lifting boundaries and factor-local vs. joint-coupling Pareto separations (1D vs. 2D $bb(Q)$ three-cycle conflict); and closing the feedback loop from reader tasks and modalities back into synthesis via $r$-ary syntactic congruences proves task-enabled compression, the coarsest-only search trap, single-subject 3-task medium divergence, fixed-$(cal(S), T)$ modality flips, and linked two-view dominance over every single view. Across contrasting regimes, seven abstract interior theorem families form a genuine shared interior executed by one non-branching kernel (`interior_unification`), bounded by sharp non-collapse impossibility proofs.
]

#theorem-box(title: "Free Theorems, Guarded Multi-DAG & 3D Dimension-Lifting Visual Proofs, and Exact Geometry")[
  Three sharp impossibility theorems rule out unrestricted visual freeness, while fixing an explicit construction and observation policy restores a rigorous general theory (`free_visual_proofs`, `symbolic_auditor`, `multistep_visual_proofs`, `guarded_3d_proofs`): premise-driven ambient derivations separate cleanly from post-hoc answer plots; 16-constructor planar DAG synthesis proves strict depth ($k = 2, 3$ vs. $1$) and family ($cal(A) subset.neq cal(I) subset.neq cal(E) subset.neq cal(Q)$) separations; and lifting to *stratum-guarded multi-DAG covers* and *$2"D" -> 3"D"$ ambient dimension-lifting* enforces guard non-leakage, resolves single-DAG rational-pole obstructions with 2-branch covers, proves branch-strict axiom reduction and $2^m$ minimal-support antichains, certifies Desargues's ambient-theory separation against a verified 91-point $bb(F)_9$ nearfield plane, and proves paraboloid/power-plane residual and depth collapse bounded by persistent cubic Galois obstructions ($X^3 - 2$). Complementary exact provers cover residual refinement, rational SONC/SOS circuits, Pareto visual counterexamples, inductive schematics, MLL proof nets, rational conic rigidity, balanced tropical curves, and ordered real-algebraic fields $bb(Q)(alpha)$.
]

#theorem-box(title: "Manipulative Epistemology, Nonlinear Continuous Repair, and Interactive Compilation")[
  Objective diagram quality separates mathematical cue warrant (Universal, Discriminative, Incidental) from reader cost models (parallel spatial primitives strictly inverting sequential lookup; effective modality kernels $ker O subset.eq ker T$). Interactive access forms a *strict four-level epistemic hierarchy* ($cal(E)_0 subset.neq cal(E)_1 subset.neq cal(E)_2 subset.neq cal(E)_3$), while unbounded continuous gesture reachability is undecidable. Unified fixed-candidate auditing (`dm.py audit`, `candidate_auditor`, `symbolic_auditor`) and offline interactive HTML/SVG workbench compilation (`dm.py build`) pair with automated defect repair across finite, rational piecewise-linear, unrestricted affine (`interactive_repair`), and *curved nonlinear semialgebraic manifolds in $bb(R)^d$* (`nonlinear_repair`): split-inclusion homological retraction obstructions ($S^1 subset D^2$, Skopenkov undecidability transfer), radial jump-locus repair with rational Federer-reach collars, Sturm/resultant fold and fibre-ball commutation obstructions, degree-1 vs. degree-2 curved cue separation, 2D/3D centered diagonal chart optima with certified unattained irrational ($sqrt(2)$) and rational (`50/49`) suprema, and exact PL-vs.-curved law-absorption separation.
]

#theorem-box(title: "Continuous Comparison Panels Across Resolutions")[
  For compact semialgebraic convex reachability models $x mapsto D(x)$ (Hausdorff-continuous, reflexive, transitive), exact finite continuous panels can fail even on the radial disk $D(x) = [0, x]$ by continuity at the origin. Yet across every positive Euclidean resolution $epsilon in (0, 1]$, the exact sharp count on the unit $m$-ball $B^m$ is *$m + 1$* (three explicit continuous semialgebraic gauges on the disk, matching the Borsuk--Ulam / IVT lower bound). Furthermore, every 1D domain admits an exact 2-gauge panel, *every rational semilinear (polyhedral) domain* of arbitrary mixed rank admits an exact computable continuous piecewise-affine panel with no sample-dimension promise, and every constant-rank / full-ambient-rank domain with sample dimension $d$ has a common count at most $(q + 1)(d + 1)$. Conversely, even bounded-count domains can force growing formula complexity, and dropping semialgebraicity refutes the uniform-count conjecture already in $bb(R)^3$.
]

=== Horizons Beyond the Core

With compositional multi-family coupling, task-conditioned medium selection, guarded and 3D dimension-lifting visual-proof synthesis, nonlinear continuous repair, and offline interactive HTML/SVG workbench compilation all integrated across `52` engines in `tools/dm.py`, the clearest remaining horizons are extending `dm.py build` to render 3D lifted proof scenes and curved jump-locus continuous repair workbenches, and lifting task-conditioned medium selection from finite specifications into continuous semialgebraic families.

#sidenote(title: "Archive & parked work")[
  Parked edge-case computability residuals (whose constructive baselines remain live) and withdrawn standalone subject-matter requests are documented in the repository archive. Specific mathematical domains appear strictly as compact contrasting probes inside general-theory investigations, never as standalone frontier silos.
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
