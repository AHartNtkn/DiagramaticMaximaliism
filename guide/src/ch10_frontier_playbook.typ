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
  [Examples of constructive synthesis, positive search, sharp obstructions, established general capabilities, and the four open general-theory problems.],
  full: true,
  label-name: "fig-landscape",
)

== General-Theory Foundations and the Open Frontier

The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[open research index] tracks the programme's active general-theory problems, while all historical proof reviews and submission records live in the repository archive. Across the live toolkit (`tools/dm.py`), established results organize cleanly into five mathematical themes:

#theorem-box(title: "Law Absorption, Intrinsic Primitivity, and Carrier Synthesis")[
  Relative to declared native operations, local rule schemas, and external verifiers, laws partition invariantly into *ambiently absorbed* ($sans(A)$), *locally rewritten* ($sans(L)$), *extrinsically policed* ($sans(E)$), and *unsupported* ($sans(U)$) tiers, with exact coverage iff the reading map $d_b$ is legal and injective alongside sharp dimension and conservation thresholds ($"dim"(P)$, $d_"face" (b)$, $d H(X) = 0$). Inverting this relation separates *initial*, *minimum-dimensional*, and *canonical* realizations (e.g., affine chains $C_n$ have min dim $1$ vs. initial dim $n - 1$), supplies constructive inverse recoveries (Latin Alexander recovery, submodular-base root edges, smooth leaf-relation quotients separating Möbius holonomy), and maps decidability against PL-subdivision undecidability. To block disguised lookup tables, genuine spatial primitives obey strict forced-clone laws (exact 5-pair scalar-affine classification over $bb(Q)/bb(R)$, polynomial-time matrix-affine quotients, normal-line reflections, Birkhoff $(min, max)$ min dim $max(1, "width"("JI"(L)))$, and projective incidence). On finite multi-sorted tables, tag-free uniform and compositional synthesizers discover congruences, products, loops, formal concepts, and partial-cube cuts across law-absorbing carriers and combinators, while active enforcement compiles minimal confluent Tier-$sans(L)$ rewrites and exact convex KKT ($L_2^2$ vs. $L_1/L_oo$) repair operators.
]

#theorem-box(title: "Exact Visual Proofs, Algebraic Geometry, and Counterexamples")[
  Exact rational and real-algebraic provers separate genuine geometric inference from numerical approximation across four families: residual-refinement and auxiliary-construction synthesis; exact rational Newton-polytope / SONC circuit proofs, rational-SOS fallbacks, and global non-SONC cone obstructions (such as $(x+y+z)^2$); Pareto-optimal visual counterexamples with certified open basins, minimal critical obstructions, and boundary-crossing refutation drag paths; and inductive parametric schematics $cal(S)(n)$ that reject small-$n$ deceptions (such as Moser circle regions) while certifying hierarchical quotient/fiber zooming. In continuous and metric geometry, exact rational pivoted $L D L^T$ Schoenberg EDMs, Liu--Pataki facial reduction with Laurent PSD approach curves, Connelly PSD bar-joint stresses, exact Hermite/Sturm 2D cylindrical algebraic decomposition, balanced tropical curves, and exact ordered real-algebraic fields $bb(Q)(alpha)$ (degrees $1$--$6$) close rational LMI and Cartesian-degree obstructions (such as $sqrt(2)$ LMIs, unit equilateral rational dimension $d_(bb(Q)) = 4$, Perles $bb(Q)(phi)$ incidence, and regular pentagon/heptagon degree bounds).
]

#theorem-box(title: "Manipulation, Multi-View Coupling, Conditioning, and Perceptual Quality")[
  Objective diagram quality separates mathematical cue warrant (Universal, Discriminative, Incidental with layout and instance counterexamples) from reader cost models: a parallel spatial reader strictly inverts sequential site-lookup rankings across combinatorial, order, and continuous worlds, while multi-modality auditing verifies effective observation kernels ($ker O subset.eq ker T$), channel-collapse repair, and witness-preserving visual--linear bridges. Crossing and curvature burdens decompose invariantly into fiber minimum, reachability gap, and removable excess. Finite-resolution conditioning connects exact realizations to bounded displays $[0,1]^d$ via scale-normalized margins $mu_Phi$, condition numbers $kappa_Phi$, sharp $N$-target packing $1 / (2(ceil(sqrt(N)) - 1))$, exponential midpoint-chain decay $2^(-n-1)$, safe quantization steps, and lawful anisotropic affine preconditioning. Dynamically, declarative dragging (`D2`) certifies Voronoi separation $delta/2$, continuous Federer reach, hybrid polynomial wall-crossing, atomic hysteresis latches, and paginated proof-by-dragging; bidirectional multi-view lenses characterize `PutGet`/`GetPut`/`PutPut` laws and stabilizer lift obstructions; and compositional multi-doctrine coupling proves typed cospan pullbacks, an exact *iff* criterion for Euclidean repair--projection commutation ($C = D times F$), flat-block holonomy atlases, and safe interface-grouped Pareto pruning.
]

#theorem-box(title: "Continuous Comparison Panels Across Resolutions")[
  For compact semialgebraic convex reachability models $x mapsto D(x)$ (Hausdorff-continuous, reflexive, transitive), exact finite continuous panels can fail even on the radial disk $D(x) = [0, x]$ by continuity at the origin. Yet across every positive Euclidean resolution $epsilon in (0, 1]$, the exact sharp count on the unit $m$-ball $B^m$ is *$m + 1$* (three explicit continuous semialgebraic gauges on the disk, matching the Borsuk--Ulam / IVT lower bound). Furthermore, every 1D domain admits an exact 2-gauge panel, *every rational semilinear (polyhedral) domain* of arbitrary mixed rank admits an exact computable continuous piecewise-affine panel with no sample-dimension promise, and every constant-rank / full-ambient-rank domain with sample dimension $d$ has a common count at most $(q + 1)(d + 1)$. Conversely, even bounded-count domains can force growing formula complexity, and dropping semialgebraicity refutes the uniform-count conjecture already in $bb(R)^3$.
]

=== The Four Open General-Theory Problems

Research focuses strictly on advancing the *general theory of diagrammatic maximalism itself*---avoiding both vertical edge-case computability drilling and horizontal standalone subject-matter monographs (specific domains serve strictly as compact contrasting probes):

1. *Canonical carrier & representation discovery from specification alone:* Move beyond auditing human-supplied media or enumerating hardcoded templates. Prove general structural-to-geometric forcing and cross-family elimination theorems from opaque specifications across intrinsic geometric primitive bases (affine/convex, Euclidean/orthogonal, order/lattice, incidence/wiring), characterize canonicality vs. forced Pareto-incomparable carriers and total obstructions, and build a table-free domain-agnostic carrier-derivation compiler.
2. *Genuine interior unification vs. provable limits of non-collapse:* Determine rigorously how far diagrammatic realizability unifies in its *interior* beyond boundary receipt wrappers---proving master lifting, exact-coverage, primal--dual polarity, and change-of-substrate theorems once in one abstract framework, specializing cleanly across equational, order, convex/conic, and topological/descent probes, and proving exact interior non-collapse obstructions where over-unification fails---backed by one strictly non-branching abstract kernel.
3. *General theory of free theorems, ambient inference & certified universal visual proofs:* Formally separate genuine premise-driven ambient ("free") inference from post-hoc answer plots and lookup-table cheats; characterize exact stratification/degeneracy closure and geometry-preserving induction for universal visual proofs across infinite continuous and discrete-parametric families alongside substrate-strength lower bounds; and build a domain-agnostic visual-proof auditor.
4. *Manipulative epistemology, cross-viewpoint trade-offs & unified fixed-candidate auditing:* Prove the strict domain-independent interactive epistemic hierarchy ($cal(E)_0$ static $subset.neq cal(E)_1$ memoryless drag $subset.neq cal(E)_2$ path/holonomy/hysteresis $subset.neq cal(E)_3$ coupled multi-view), prove general cross-viewpoint trade-off and non-improvability laws, and deliver one domain-agnostic fixed-candidate auditor separating fixable defects from genuine Pareto-incomparable alternatives.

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
