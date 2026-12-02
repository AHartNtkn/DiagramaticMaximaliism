#import "theme.typ": *

#part-page(
  "V",
  "Constraint Puzzles, Physical Networks, and the Open Frontier",
  "Planar wiring, finite constraint tables, and scalar mass–spring networks reveal unexpected bridges between topology, universal algebra, and real analysis. The closing chapter assembles the unified designer's field guide alongside the seven open directions of the universal theory.",
  (
    ("Chapter 9", "Planar Constraints, Conflict Explanations, and Physical Networks"),
    ("Chapter 10", "The Open Frontier and the Designer's Field Guide"),
  ),
)

// =========================================================================
// CHAPTER 9
// =========================================================================
= Planar Constraints, Conflict Explanations, and Physical Networks

#opening-puzzle(title: "Opening Puzzle · Explaining a Dead End Without Crossing Wires")[
  You are building two planar disk editors. In the first, a learner wires up finite relation-table components inside a disk and pins values on exposed rim terminals; when the pins conflict, you want to highlight at most $k$ conflicting pins to explain why. In the second, a learner wires positive springs and hidden masses inside a disk to match a prescribed terminal force response $L + z M$. Can you decide in advance whether your component library allows _universal planar compilation_ (building a crossover gadget)? Can you decide the _exact pin-explanation budget_ $k$? And if planar spring disks can approximate a target response to _any_ positive tolerance $epsilon > 0$, must there exist an _exact_ finite disk diagram?
]

== Planar Crossovers vs. Sharp Conflict-Explanation Pin Budgets

Here sits one of the most striking pairings of opposites in diagrammatic theory. Take the _exact same input_---a finite library of component relation tables with cyclically ordered ports over a finite alphabet $D$, wired into planar disk diagrams---and ask two natural questions. One is undecidable; the other is completely decidable with an exact sharp bound.

=== 1. Universal planar crossovers are undecidable

Every unrestricted (non-planar) wiring over the library compiles into an equivalent planar disk diagram _if and only if_ the library can build a single planar *crossover gadget* over the full alphabet $D$ (swapping two crossing wires without altering their values). For Boolean XOR gates, a 6-event planar crossover exists at sweep width 3; for equality gates alone, no crossover exists.

#theorem-box(title: "Undecidability of Planar Crossover Recognition")[
  Deciding whether a finite relation-table library admits a planar crossover gadget is *undecidable*.
  - *Positive search & bounded width:* Enumerating planar gadgets terminates on every yes-instance (returning a validated crossover), and fixing a sweep-width ceiling makes synthesis decidable---yet _no computable function_ bounds the required sweep width on positive inputs.
  - *Proof idea:* Encode triviality of finitely presented groups. When the group is trivial, even-parity relators build planar bit-converters transporting values onto wires that already cross. When the group is nontrivial, two involutions fail to commute; after a local basis change, _every_ planar sweep preserves the cyclically ordered group product of nonzero boundary coefficients, and on crossing support all extensions contribute with _positive sign_ so internal multiplicities can never cancel the noncommuting obstruction.
]

=== 2. Yet the sharp planar pin-conflict budget is completely decidable

Now ask: suppose a user pins rim terminals of an initially satisfiable planar disk diagram over that _same_ component library, making the diagram unsatisfiable. What is the smallest uniform pin budget $k >= 2$ such that _every_ rejected pin set contains a conflicting subset of at most $k$ pins?

Look at Panel B of @fig-springs-pins: in an equality network, two differently pinned terminals always conflict ($k = 2$). In a binary OR tree, pinning every leaf to `0` and the root to `1` creates a minimal conflict of size $n + 1$: drop _any_ single pin and a valid assignment immediately appears. So OR trees force unbounded conflict explanations.

#guide-figure(
  "../figures/fig13_planar_springs_and_pins.svg",
  [Panel A: Static planar spring realizability. Left: four terminals with unit crossing diagonals and $1/2$ rim edges violate the circular-minor inequality ($det A[\{1,2\},\{4,3\}] = -3/4 < 0$), forbidding _any_ disk realization. Right: four unit spokes to _one_ hidden interior slider couple all pairs by $1/4$ completely planarly. Panel B: A binary OR tree with leaves pinned `0` and root pinned `1` forces arbitrarily large minimal pin conflicts.],
  full: true,
  label-name: "fig-springs-pins",
)

#idea-box(title: "Why Planarity Doesn't Even Need Crossovers to Match Unrestricted Pin Budgets")[
  A $(k+1)$-ary *near-unanimity (NU)* operation $f: D^(k+1) arrow.r D$ obeys $f(a, dots, a, b, a, dots, a) = a$ whenever at most one coordinate differs from $a$. If $f$ preserves every component table columnwise, then given $k+1$ completions each omitting one pin of a $(k+1)$-pin set, applying $f$ coordinatewise produces a valid completion matching _all_ $k+1$ pins---proving minimal conflicts have size $<= k$.
  
  Why does the converse hold even for _planar_ libraries lacking crossovers? Cut apart occurrences of a hidden variable into separate boundary copies. If separate values pass all tree tests while no single shared value works, a *tree lemma* amplifies that discrepancy into planar disk diagrams with arbitrarily large minimal conflicts. Thus a finite planar budget $k$ forces hidden-variable elimination by tree pruning---encoding _unrestricted_ non-planar constraint formulas on a planar disk with repeated boundary names (zero crossovers needed), which forces a $(k+1)$-ary NU polymorphism.
]

#theorem-box(title: "Sharp Pin-Explanation Budget via Near-Unanimity")[
  For any finite component library on $|D| >= 2$ (trivial budget $0$ if $|D| = 1$):
  - A uniform conflict-explanation budget $k >= 2$ works on every initially satisfiable planar disk diagram _if and only if_ the library is preserved by a *$(k+1)$-ary near-unanimity polymorphism*.
  - The sharp optimal budget equals *(least preserving NU arity) $minus 1$*, and is _identical_ for planar and unrestricted wiring.
  - By Zhuk's decidability theorem (2013), both existence and exact computation of the sharp budget $k$ are *completely decidable* from the component tables. (Across all 273 single-table Boolean libraries of arity $<= 3$: 183 admit majority $arrow.r.double k = 2$; 2 first pass at arity 4 $arrow.r.double k = 3$; 88 are unbounded.)
]

== Planar Mass--Spring Networks: Exact Synthesis vs. Approximation

Turn now to continuous physical networks wired inside a disk: positive-weight springs (graph Laplacian $L$) and nonnegative diagonal masses $M$ attached to hidden interior nodes, observed solely through the Schur-complement force--displacement response matrix $Lambda(z)$ of the pencil $L + z M$ on $n$ cyclically ordered rim terminals ($z > 0$ is the Laplace frequency parameter; the exact same mathematics governs resistor--capacitor networks and lumped heat conduction).

=== 1. Static quadratic energies ($z = 0$): completely characterized

When there are no masses ($z = 0$), a learner sets scalar rim displacements $x$ and hidden sliders relax to minimize the strictly convex quadratic energy $frac(1,2) x^top A x$. By the Curtis--Ingerman--Morrow circular-planar theorem, a symmetric balanced target $A$ (kernel = constants) is realized by positive planar springs _if and only if_ for every circular pair of disjoint $k$-lists $I, J$ appearing in order $I$ followed by the reverse of $J$ around the rim,
$ (-1)^k det A[I, J] >= 0. $
Look back at Panel A of @fig-springs-pins: unit crossing diagonals with $1/2$ rim edges yield $det A[\{1,2\},\{4,3\}] = 1/4 - 1 = -3/4 < 0$, ruling out _any_ planar realization regardless of how many hidden sliders you add (and persisting under small perturbations). Yet four unit spokes to a single hidden interior slider induce a uniform coupling of $1/4$ between _every_ pair including opposite corners---proving visible cross-coupling alone cannot refute planarity.

=== 2. Dynamic responses ($z > 0$): exact attainment vs. uniform approximation

Once hidden masses enter, the response matrix $Lambda(z)$ becomes a rational matrix function of $z > 0$ with $s$ distinct visible poles. Five sharp structural results govern what a physical-network editor can promise:

- *Finite exact verification:* Testing one proposed planar network at *$2 s + 3$ distinct positive rational values of $z$* certifies exact agreement on _all_ $z > 0$. (Caution: testing each frequency with a _different_ network fails---a 5-terminal wheel passes every single-frequency static test yet has no common dynamic realization.)
- *Hidden physical rates can cancel invisibly:* A 5-mass planar disk with physical rates $\{1, 4, 6, 11\}$ can have rate $11$ cancel _completely_ from the terminal Schur complement, leaving only visible poles $\{1, 4, 6\}$---yet every realization is forced to contain a hidden rate $>= 7$. Any synthesizer restricting internal rates to visible poles is therefore unsound. Moreover, minimum witness sizes can explode (a modest cross-measurement target already forces at least *5,607 hidden masses*).
- *Exact attainment strictly separates from uniform approximation:* On any compact positive frequency band (say $z in [1, 2]$), there exist explicit *2-terminal* rational targets that are uniform limits of planar disk networks to _every_ positive tolerance $epsilon > 0$, yet *no finite planar disk attains them exactly*. Furthermore, cyclic rim order matters dramatically: a target can admit an exact planar drawing in one cyclic terminal order and have _strictly positive approximation distance_ in another.
- *Decidable exact subclasses:* Under any fixed vertex cap, real quantifier elimination decides exact attainment and uniform error bounds. Without a vertex cap, positive enumeration terminates on every realizable target, and terminating exact decisions exist for affine responses, all 1-pole targets, 2-terminal 2-pole targets, trees, bounded physical rates plus massless path length, and specified spherical 2-port template strips.
- *Decidable uniform-closure subclasses:* Arbitrary-precision approximation is completely decidable for *all rational 1-pole targets* (any terminal count and residue rank), single common terminal direction (any number of poles), 2 poles on $<= 3$ terminals, single rate per terminal, two rates with no 4-terminal proper clique, compensated 2-terminal responses, and triangle-free support decompositions. (Unrestricted multirate exact realization and closure remain mathematically open.)

#takeaway-box(title: "Planarity Is Neither All-Easy Nor All-Hard")[
  Planar crossover compilation is undecidable, yet planar conflict-explanation pin budgets are completely decidable and match unrestricted wiring via near-unanimity. In planar physical networks, distinguish _exact synthesis under a vertex cap_ (decidable via real QE), _arbitrarily accurate approximation_, and _unbounded exact realization_---even on two terminals, meeting every tolerance does not guarantee an exact finite diagram exists.
]
