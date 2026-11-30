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
  [Examples of constructive synthesis, positive search and obstructions. The final column lists the seven design problems studied below.],
  full: true,
  label-name: "fig-landscape",
)

== Seven Open Problems

The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[research index] links to the full mathematical statement of each problem.

=== 1. Discover and Compare Visual Substrates from One Uniform Specification

The residual-refinement generator (Chapter 2) closes diagram and inference synthesis inside three separate input schemas and two fixed templates (signed rank charts and two-column grouped arrow views). What remains open is removing both the per-theory adapters and the fixed visual substrate.

Given *one uniform declarative specification* of a finite multi-sorted structure (opaque element names, relation and operation tables, and a task, with no theory tag), can a single synthesizer automatically discover structural decompositions (independent coordinate factorizations, operation-forced congruences, formal concept lattices, partial-cube distance cuts, symmetry orbits), generate *at least two genuinely distinct visual substrates* with isolated soundness certificates, and objectively compare them on faithfulness, observation cost, and incidental burden? A genuine solution must pass relabelling and single-edit sensitivity tests across rings ($bb(Z)/6 bb(Z)$ vs. $bb(Z)/4 bb(Z)$), finite topological spaces, and edit graphs, then transfer post-freeze to an unseen fourth mathematical theory encoded in the same uniform schema.

=== 2. Bound the Number of Readings as Resolution Increases

Let a compact semialgebraic space $X$ describe the states of a system. Each state $x$ determines a compact convex attainable set $D(x)$ that contains $x$, varies continuously in Hausdorff distance and contains $D(y)$ whenever $y in D(x)$. For a fixed direction $u$, the maximum of $u dot z$ over $z in D(x)$ gives a continuous scalar reading. If the attainable sets are semialgebraically specified, so is this reading. The readings for all directions together test inclusion of the sets, hence attainability. An exact panel with finitely many continuous semialgebraic readings can fail to exist.

Even two successful readings on *every finite sample* give no guarantee. In the closed unit disk, let a state attain just the segment from the origin to itself. Any finite sample consists of chains on distinct rays, with the origin below them if present. Order the rays one way for the first reading and in reverse for the second, increasing along each ray in both. The two rankings recover every comparison in the sample.

To see why a finite continuous panel fails, suppose one exists. For each boundary point, record which readings exceed their values at the origin. Two points on distinct rays have the same record, since a finite panel has only finitely many records. On the second ray, each unrecorded reading is constant between the origin and the boundary by monotonicity. Sufficiently near the origin, every recorded reading on that ray also falls below the corresponding reading at the first boundary point, by continuity. The panel therefore accepts a nonzero point on the wrong ray.

Suppose a designer requests resolution $epsilon > 0$. Every truly attainable target $y$ must pass coordinatewise comparison with its source $x$. Any $y$ at distance at least $epsilon$ from $D(x)$ must fail. A sufficiently fine finite net of support directions works at each resolution by compactness. On the radial disk one can even use the same *number* of readings at every resolution. Write $x=r u$ with $u$ a unit vector. Show $r$ and the four readings $min(1, r / epsilon)(1 plus.minus u_j)$ for $j=1,2$, assigning zero at the origin. Each is nondecreasing along a ray. A passing target of radius at least $epsilon$ has a source of at least that radius, so both angular factors saturate and the opposite signs force identical directions. A smaller target already lies within $epsilon$ of the origin in every attainable set.

If every finite sample admits a common bound on the number of exact readings, does some fixed number suffice at *all* positive resolutions, using continuous semialgebraic readings that may change with the resolution? Construct such panels from the relation or exhibit one family for which the required number grows without bound.

=== 3. Derive a Complete Incidence Language from One Binary Table

Let $M$ carry a single binary operation given by its table. On each nonempty subalgebra $A$ of a finite positive power of $M$, the marks are homomorphisms $f: A arrow.r M$. State $a$ assigns mark $f$ its value $f(a)$. Can we decide from the table whether some $k$ guarantees that any labelling agreeing with a state on each group of at most $k$ marks comes from one state globally? On success, extract a sufficient $k$ and enumerate the compatible incidence types.

This is finite-type natural dualizability. Finite multi-operation tables reduce to binary tables while preserving sufficient bounds of at least two. A table of size $m$ admits the bound $max(4,m+1)$ on its *full powers*. In a proper subalgebra the coordinate values of an otherwise consistent labelling may form a tuple outside the subalgebra. On the three-element table with $a dot a = b$ and all other products zero, finite systems defeat every bound. To compute the marks and test a proposed labelling on one given system, try the #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools#derive-and-check-state-measurements")[finite measurement tool].

=== 4. Derive the Full Overlap of Two Views

Two homogeneous relational views read the same marks in a finitely bounded homogeneous structure. Can a finite vocabulary express exactly the relations of every arity that both views define without parameters? Construct its primitives in each view and give the translations when possible.

At fixed arity, connected components of the graph of atomic diagrams compute the shared relations. A sufficient arity bound makes extraction effective. The general problem reduces to two views of a common Rado graph with a correlated unary predicate in each view, up to first-order interdefinition. Treating these marks as freely assignable discards the hard cases.

=== 5. Certify Completion in a Planar Constraint Library

Fix a finite value domain and a list of constraint tables with specified clockwise port orders. Singleton pins on variables are allowed. The reader checks partial assignments on every set of up to $k$ variables, deleting assignments that violate constraints, lack surviving restrictions or fail a one-variable extension. Can the designer extract one $k$ for which this test detects every inconsistent pinned diagram in the legal disk embedding, or establish an obstruction to that decision?

Unrestricted bounded width suffices. An expressible planar crossover lets unrestricted instances be tested inside disks. For Boolean libraries a bound exists precisely when AND, OR or majority preserves every table. For Mal'tsev libraries the criterion is preservation by a majority operation. The general case needs inconsistent instances whose embeddings respect the port orders and whose local assignments survive.

=== 6. Synthesize Finite Proof Kits for Word Pairs

The input automaton recognizes the right-padded convolution of pairs in a submonoid $R subset.eq A^* times B^*$. To expose a native composition step, both pieces must themselves be valid judgments. Does $R$ have a finite generating kit for componentwise concatenation with independent cuts? Return the kit on success.

The indecomposable nonidentity pairs form the unique minimal kit. Candidate kits can be tested, and a shortest pair missing a first factor forces an additional atom. This decides every prescribed bound on kit size and constructs the kit on every finitely generated input. The unrestricted decision must also handle inputs with infinitely many atoms.

=== 7. Recognize Failure of a Finite Graph Assembly Budget

The allowed graphs exclude a given finite list of induced subgraphs. An assembly uses labelled vertex creation, disjoint union, whole-label relabelling and complete join between distinct labels. A fixed label budget across the class is equivalent to bounded clique-width.

For each rank-width threshold, finite vertex-minor obstructions and bounded-width counting monadic second-order satisfiability give a decision. Searching the thresholds produces a grammar and a parser on every bounded class. Can a complementary procedure halt on exactly the unbounded classes, or can such a procedure be ruled out for actual input lists? A decision would tell a designer whether a common assembly budget is possible before committing to the notation.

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
