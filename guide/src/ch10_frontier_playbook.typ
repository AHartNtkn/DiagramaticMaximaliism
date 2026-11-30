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
  [Examples of constructive synthesis, positive search, obstructions, the four verified foundational pillars, and the proposed next-wave synthesis targets.],
  full: true,
  label-name: "fig-landscape",
)

== Four Closed Foundational Pillars and the Next-Wave Frontier

The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[research index] tracks the programme's frontier. All four foundational problems issued during the realignment---spanning all four viewpoints of the #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/framework.md")[conceptual framework]---are now independently verified and closed.

#theorem-box(title: "Law Absorption and Illegal-State Exclusion (Q56)")[
  Relative to declared native operations, local rule schemas, and external verifiers, package realizability $sans("Real")_j (F)$ partitions a subject's laws invariantly into *ambiently absorbed* ($sans(A)$), *locally rewritten* ($sans(L)$), *extrinsically policed* ($sans(E)$), and *unsupported* ($sans(U)$) tiers. Under an explicit reading $d_b$ with $d_b rho_b = "id"$, exact coverage $rho_b (cal(M)_b) = Q_b$ holds *iff* every configuration reads as legal ($d_b (Q_b) subset.eq cal(M)_b$) *and* $d_b$ is injective. Sharp thresholds classify all three worlds: finite-category one-copy gluing holds iff the category is discrete; coordinate-order embedding in $bb(R)^d$ holds iff $"dim"(P) <= d$; exposed-face Boolean hulls exclude exactly Horn-inconsistent signatures ($sans("Meet")^+(V_b)$) with minimum affine dimension $d_"face" (b) = min_(S in sans(S)(b)) ("rank"[bold(1) S] - 1)$; convex hulls exclude outside means exactly; fixed-energy level sets absorb flow conservation iff $d H(X) = 0$ (ruling out damped oscillators); and post-hoc sign rails fail consistency with a fixed source input.
]

#theorem-box(title: "Parallel Spatial Quality and Manipulative Invariants (Q58)")[
  Equipping a reader with coordinate-evaluated spatial primitives (enclosure, convexity, collinearity, parallelism, symmetry, stroke-union connectivity, proper crossings) strictly inverts sequential cell-lookup rankings across combinatorial, order, and continuous worlds---achieving $(C_"seq", C_cal(P)) = (n, n)$ for summary tables versus $(2 n r, 1)$ for geometric views, and $(n, n, 1, 1)$ versus $(2 n, 1, 0, 0)$ once a legal layout drag refutes an accidental specialization cue. Every salient cue receives an epistemic class (*Universal*, *Discriminative*, *Incidental*) plus independent layout ($L_j$) and instance ($A_j$) counterexamples. Under legal gestures $cal(G)$, an incidental cue is exposed *iff* $"Reach"_cal(G) (x) inter {not p} eq.not emptyset$, and the qualitative jump locus $Sigma_cal(G) inter L$ has strictly smaller dimension than the move leaf $L$. Exact complexity ranges from *P* and *NP-complete* on explicit finite families to *co-$exists bb(R)$*, *PSPACE*, and *$"NP"^(exists bb(R))$* on quantifier-free semialgebraic families, while unbounded discrete rational affine reachability, global-sine formulas, and CW null-homotopy are undecidable.
]

#theorem-box(title: "Uniform Law-Absorbing Multi-Substrate Synthesis (Q55 Rounds 01 & 02)")[
  Promoted directly to pure-stdlib `tools/substrate_synthesizer/` (`126/126` unit tests, `38`-file freeze manifest), one tag-free finite-table schema discovers congruences/products, Latin cancellation/translation matchings, formal concepts/topologies, and Djoković partial-cube cuts across rings ($bb(Z)/6 bb(Z)$ vs. $bb(Z)/4 bb(Z)$), order-5 non-associative loops vs. $bb(Z)/5 bb(Z)$, finite topologies, and edit graphs. It lowers into *10 qualifying law-absorbing carriers* plus *3 explicitly disqualified baselines* (including post-hoc `sign_rail`), emits universal native law-absorption ledgers with Lehmer countercodes, evaluates *11 exact parallel spatial metrics* alongside sequential probes across three unweighted Pareto fronts, verifies every `bundle.json` via an isolated `-I checker.py`, and validates cleanly on two blind post-freeze transfers: an honest negative boundary on a 2-object/5-arrow split-retraction finite category and a positive transfer on the 4-element tetrahedral quandle.
]

#theorem-box(title: "Continuous Equation-to-Geometry Synthesis and Visual Proofs (Q57)")[
  An independently replayed symbolic/interval synthesizer, isolated `-I` checker (`54/54` tests, `12` cross-world ablations, `16` rejected mutations, `27`-file freeze manifest), and 5-view offline interactive gallery derive certified views directly from equations across three contrasting continuous worlds: (a) the complete two-parameter quadratic mean partition $h^2 = A m^2 + B d^2$ (no nondegenerate fixed-$m$ parabola) plus the asymmetric weighted identity $h^2 - M^2 = w(1-w)(a-b)^2 >= 0$; (b) the $7 times 7$ Venn matrix impossibility witness (XOR mass $-1$ vs. Copy $+1$), universal chord-distance strong subadditivity with division-free Markov equality, and a width-$2^(-28)$ rational XOR--Copy zero bracket on $Delta_7$; and (c) the five-regime quartic double-well with damping dissipation $dot(H) = -gamma p^2$ and an explicit scalar-comparison stable-manifold enclosure band $-kappa q <= p(q) <= -c q$. On the blind post-freeze supercritical Hopf holdout, the frozen checker honestly rejects certification at linear-elimination equilibrium completeness, diagnosing the exact nonlinear wall $x dot(y) - y dot(x) = R$.
]

#theorem-box(title: "Continuous Comparison Panels Across Resolutions (Q53 Constructive Picture)")[
  For compact semialgebraic convex reachability models $x mapsto D(x)$ (Hausdorff-continuous, reflexive, transitive), exact finite continuous panels can fail even on the radial disk $D(x) = [0, x]$ by continuity at the origin. Yet across every positive Euclidean resolution $epsilon in (0, 1]$, the exact sharp count on the unit $m$-ball $B^m$ is *$m + 1$* (three explicit continuous semialgebraic gauges on the disk, matching the Borsuk--Ulam / IVT lower bound). Furthermore, every 1D domain admits an exact 2-gauge panel, *every rational semilinear (polyhedral) domain* of arbitrary mixed rank admits an exact computable continuous piecewise-affine panel with no sample-dimension promise, and every constant-rank / full-ambient-rank domain with sample dimension $d$ has a common count at most $(q + 1)(d + 1)$. Conversely, even bounded-count domains can force growing formula complexity (no exact or jointly semialgebraic family), and dropping semialgebraicity refutes the uniform-count conjecture already in $bb(R)^3$ with rank-$<= 1$ convex ideals and sample dimension $<= 5$.
]

=== Tier 1 · Top Priorities (Core Mission — Work on These First)

Building on the four closed pillars above, five standalone problems in `docs/research/open/` target the central unsolved bottlenecks of diagrammatic maximalism:

1. *Inverse law absorption & universal geometric substrates (Q67):* Invert Q56---given a theory and ambient geometry class, establish universal/minimal-dimension substrate existence, sharp cross-domain realization/obstruction theorems, and multi-pane splitting theorems.
2. *Compositional carrier synthesis beyond fixed catalogs (Q59):* Replace flat authored menus with a compositional algebra of primitive combinators guided by Q56 law-absorption ledgers and Q58 parallel metrics, resolving partial heterogeneous categories and quandles.
3. *Certified live draggable multi-view interfaces (Q61):* Unify Q56, Q57, and Q58 to derive synchronized draggable panes, dynamic law-survival certificates, exact qualitative jump strata $Sigma_cal(G)$, and artifact-exposure witnesses.
4. *Automated auxiliary-construction discovery for visual proofs (Q62):* Derive auxiliary circles, eigenbases, dissection cuts, dual hyperplanes, or bijective rules directly from unlabelled claims with provenance traces and rule ablations.
5. *Parametric schematic diagrams & hierarchical zooming (Q68):* Break the "$n <= 8$" tiny-instance trap with certified finite schematics valid for all $n >= n_0$ (rejecting small-$n$ deceptions) and multi-scale quotient/fiber zooming preserving law absorption and visual warrant.

=== Tier 2 · Valuable Expansions & Stress Tests (When Bandwidth Allows)

Five additional standalone problems in `docs/research/open/` fix conceptual blind spots and stress-test the framework across rich mathematical worlds without diluting Tier 1 focus:

- *Semantic vs. incidental crossings, curvature & ambient topology (Q63):* Separate semantic crossings/isotopy (braids/knots) from forced Sylvester--Gallai curvature (Fano plane) and genus obstructions vs. eliminable layout crossings.
- *Nonlinear continuous certification & bifurcations (Q60):* Extend Q57 past linear elimination via ideal/SOS/CAD equilibrium completeness, polar symmetry discovery, Hopf & Lotka--Volterra limit cycles, Legendre--Fenchel / evolute caustics, and multi-parameter $Delta_7$ fibers.
- *Coupled multi-object dualities & Galois correspondences (Q64):* Derive synchronized dual views and intrinsic/symmetry-invariance absorption across small Galois extensions ($V_4, S_3$), finite character duality ($S_3, D_4$ Frobenius reciprocity), and Alexandrov topology.
- *Manipulable proof-net correctness, cut elimination & sharing (Q65):* Make MLL Danos--Regnier switching witnesses, step-by-step cut-elimination traces, sharing-sensitive $lambda$-term graphs, and confluence critical-pair diamonds directly geometric and interactive.
- *Linked tree--polytope synthesis & strategic game bifurcations (Q66):* Synchronize extensive-form trees, best-response upper envelopes, and correlated-equilibrium polytopes with exact rational payoff-perturbation jump strata $Sigma_cal(G)$.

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
