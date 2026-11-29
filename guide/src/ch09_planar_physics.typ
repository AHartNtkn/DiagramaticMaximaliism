#import "theme.typ": *

#part-page(
  "V",
  "Constraint Puzzles, Physical Networks, and the Open Frontier",
  "Planar wiring, finite constraint tables, and scalar mass–spring networks reveal unexpected bridges between topology, universal algebra, and real analysis. We close with the five open problems leading the current frontier and a practical field guide for domain designers.",
  (
    ("Chapter 9", "Planar Constraints, Conflict Explanations, and Physical Networks"),
    ("Chapter 10", "The Open Frontier, Deferred Lines, and the Designer's Field Guide"),
  ),
)

// =========================================================================
// CHAPTER 9
// =========================================================================
= Planar Constraints, Conflict Explanations, and Physical Networks

#opening-puzzle(title: "Opening Puzzle · Explaining a Dead End Without Crossing Wires")[
  You are building two planar disk editors. In the first, a learner wires up finite relation-table components inside a disk and pins values on exposed rim terminals; when the pins conflict, you want to highlight at most $k$ conflicting pins to explain why. In the second, a learner wires positive springs and hidden masses inside a disk to match a prescribed terminal force response $L + z M$. Can you decide in advance whether your component library allows *universal planar compilation* (building a crossover gadget)? Can you decide the *exact pin-explanation budget* $k$? And if planar spring disks can approximate a target response to *any* positive tolerance $epsilon > 0$, must there exist an *exact* finite disk diagram?
]

== Planar Crossovers vs. Sharp Conflict-Explanation Pin Budgets

Here sits one of the most striking pairings of opposites in the whole repository: compare #qid("Q20") and #qid("Q24"). Both take the *exact same input*---a finite library of component relation tables with cyclically ordered ports over a finite alphabet $D$, wired into planar disk diagrams!

=== 1. Universal planar crossovers are UNDECIDABLE (`Q20`)

Every unrestricted (non-planar) wiring over the library compiles into an equivalent planar disk diagram *if and only if* the library can build a single planar *crossover gadget* over the full alphabet $D$ (swapping two crossing wires without altering their values). For Boolean XOR gates, a 6-event planar crossover exists at sweep width 3; for equality gates alone, no crossover exists.

#theorem-box(title: "Undecidability of Planar Crossover Recognition", ids: ("Q20",))[
  Deciding whether a finite relation-table library admits a planar crossover gadget is *undecidable*!
  - *Positive search & bounded width:* Enumerating planar gadgets terminates on every yes-instance (returning a validated crossover), and fixing a sweep-width ceiling makes synthesis decidable---yet *no computable function* bounds the required sweep width on positive inputs.
  - *Proof idea:* Encode triviality of finitely presented groups. When the group is trivial, even-parity relators build planar bit-converters transporting values onto wires that already cross. When the group is nontrivial, two involutions fail to commute; after a local basis change, *every* planar sweep preserves the cyclically ordered group product of nonzero boundary coefficients, and on crossing support all extensions contribute with *positive sign* so internal multiplicities can never cancel the noncommuting obstruction!
]

=== 2. Yet the sharp planar pin-conflict budget is COMPLETELY DECIDABLE (`Q24`)!

Now ask: suppose a user pins rim terminals of an initially satisfiable planar disk diagram over that *same* component library, making the diagram unsatisfiable. What is the smallest uniform pin budget $k >= 2$ such that *every* rejected pin set contains a conflicting subset of at most $k$ pins?

Look at Panel B of @fig-springs-pins: in an equality network, two differently pinned terminals always conflict ($k = 2$). In a binary OR tree, pinning every leaf to `0` and the root to `1` creates a minimal conflict of size $n + 1$: drop *any* single pin and a valid assignment immediately appears! So OR trees force unbounded conflict explanations.

#guide-figure(
  "../figures/fig13_planar_springs_and_pins.svg",
  [Panel A: Static planar spring realizability (`examples.md`). Left: four terminals with unit crossing diagonals and $1/2$ rim edges violate the circular-minor inequality ($det A[\{1,2\},\{4,3\}] = -3/4 < 0$), forbidding *any* disk realization. Right: four unit spokes to *one* hidden interior slider couple all pairs by $1/4$ completely planarly! Panel B: A binary OR tree with leaves pinned `0` and root pinned `1` forces arbitrarily large minimal pin conflicts (`Q24`).],
  full: true,
  label-name: "fig-springs-pins",
)

#idea-box(title: "Why Planarity Doesn't Even Need Crossovers to Match Unrestricted Pin Budgets", ids: ("Q24",))[
  A $(k+1)$-ary *near-unanimity (NU)* operation $f: D^(k+1) arrow.r D$ obeys $f(a, dots, a, b, a, dots, a) = a$ whenever at most one coordinate differs from $a$. If $f$ preserves every component table columnwise, then given $k+1$ completions each omitting one pin of a $(k+1)$-pin set, applying $f$ coordinatewise produces a valid completion matching *all* $k+1$ pins---proving minimal conflicts have size $<= k$.
  
  Why does the converse hold even for *planar* libraries lacking crossovers? Cut apart occurrences of a hidden variable into separate boundary copies! If separate values pass all tree tests while no single shared value works, a *tree lemma* amplifies that discrepancy into planar disk diagrams with arbitrarily large minimal conflicts. Thus a finite planar budget $k$ forces hidden-variable elimination by tree pruning---encoding *unrestricted* non-planar constraint formulas on a planar disk with repeated boundary names (zero crossovers needed!), which forces a $(k+1)$-ary NU polymorphism!
]

#theorem-box(title: "Sharp Pin-Explanation Budget via Near-Unanimity", ids: ("Q24",))[
  For any finite component library on $|D| >= 2$ (trivial budget $0$ if $|D| = 1$):
  - A uniform conflict-explanation budget $k >= 2$ works on every initially satisfiable planar disk diagram *if and only if* the library is preserved by a *$(k+1)$-ary near-unanimity polymorphism*.
  - The sharp optimal budget equals *(least preserving NU arity) $- 1$*, and is *identical* for planar and unrestricted wiring!
  - By Zhuk's decidability theorem (2013), both existence and exact computation of the sharp budget $k$ are *completely decidable* from the component tables. (Verified across all 273 single-table Boolean libraries of arity $<= 3$: 183 admit majority $arrow.r.double k = 2$; 2 first pass at arity 4 $arrow.r.double k = 3$; 88 are unbounded.)
]

== Planar Mass--Spring Networks: Exact Synthesis vs. Approximation

Turn now to continuous physical networks wired inside a disk (`Q18`, `Q25`, `examples.md`): positive-weight springs (graph Laplacian $L$) and nonnegative diagonal masses $M$ attached to hidden interior nodes, observed solely through the Schur-complement force--displacement response matrix $Lambda(z)$ of the pencil $L + z M$ on $n$ cyclically ordered rim terminals ($z > 0$ is the Laplace frequency parameter; the exact same mathematics governs resistor--capacitor networks and lumped heat conduction!).

=== 1. Static quadratic energies ($z = 0$): completely characterized!

When there are no masses ($z = 0$), a learner sets scalar rim displacements $x$ and hidden sliders relax to minimize the strictly convex quadratic energy $frac(1,2) x^top A x$. By the Curtis--Ingerman--Morrow circular-planar theorem, a symmetric balanced target $A$ (kernel = constants) is realized by positive planar springs *if and only if* for every circular pair of disjoint $k$-lists $I, J$ appearing in order $I$ followed by the reverse of $J$ around the rim,
$ (-1)^k det A[I, J] >= 0. $
Look back at Panel A of @fig-springs-pins: unit crossing diagonals with $1/2$ rim edges yield $det A[\{1,2\},\{4,3\}] = 1/4 - 1 = -3/4 < 0$, ruling out *any* planar realization regardless of how many hidden sliders you add (and persisting under small perturbations). Yet four unit spokes to a single hidden interior slider induce a uniform coupling of $1/4$ between *every* pair including opposite corners---proving visible cross-coupling alone cannot refute planarity!

=== 2. Dynamic responses ($z > 0$): exact attainment vs. uniform approximation

Once hidden masses enter, the response matrix $Lambda(z)$ becomes a rational matrix function of $z > 0$ with $s$ distinct visible poles. Two intense investigations (#qid("Q18") and #qid("Q25")) uncovered subtle phenomena that sharply reshape what a physical-network editor can promise:

- *Finite exact verification (`Q18`):* Testing one proposed planar network at *$2 s + 3$ distinct positive rational values of $z$* certifies exact agreement on *all* $z > 0$! (Careful: testing each frequency with a *different* network fails---a 5-terminal wheel passes every single-frequency static test yet has no common dynamic realization.)
- *Hidden physical rates can cancel invisibly (`Q18`):* A 5-mass planar disk with physical rates $\{1, 4, 6, 11\}$ can have rate $11$ cancel *completely* from the terminal Schur complement, leaving only visible poles $\{1, 4, 6\}$---yet every realization is forced to contain a hidden rate $>= 7$! Any synthesizer restricting internal rates to visible poles is therefore unsound. And minimum witness sizes can explode (one modest cross-measurement target forces at least *5,607 hidden masses*!).
- *Exact attainment strictly separates from uniform approximation (`Q25`):* On any compact positive frequency band (say $z in [1, 2]$), there exist explicit *2-terminal* rational targets that are uniform limits of planar disk networks to *every* positive tolerance $epsilon > 0$, yet *no finite planar disk attains them exactly*! Moreover, cyclic rim order matters dramatically: a target can admit an exact planar drawing in one cyclic terminal order and have *strictly positive approximation distance* in another.
- *Decidable exact & closure classes (`Q18`, `Q25`):*
  - *Exact synthesis (`Q18`):* Positive enumeration terminates on every realizable target; terminating exact decisions exist for affine responses, all 1-pole targets, 2-terminal 2-pole targets, trees, bounded physical rates + massless path length, and specified spherical 2-port template strips.
  - *Uniform closure (`Q25`):* Completely decidable for *all rational 1-pole targets* (any terminal count and residue rank!), single common terminal direction (any number of poles), 2 poles on $<= 3$ terminals, single rate per terminal, two rates with no 4-terminal proper clique, compensated 2-terminal responses, and triangle-free support decompositions.
- *Why Q18 and Q25 were retired:* Once the 2-terminal counterexample decisively proved that approximation at every tolerance does *not* imply finite exact realizability, classifying the residual unrestricted multirate disk matrices became specific to one passive scalar pencil ($L + z M$) without any remaining dependency for the general theory of diagrammatic maximalism. Both lines were cleanly retired with all constructive subclasses and obstructions preserved in the catalogue.

#takeaway-box(title: "Planarity Is Neither All-Easy Nor All-Hard", ids: ("Q18", "Q20", "Q24", "Q25"))[
  Planar crossover compilation is undecidable (`Q20`), yet planar conflict-explanation pin budgets are completely decidable and match unrestricted wiring via near-unanimity (`Q24`). In planar physical networks, distinguish *exact synthesis under a vertex cap* (decidable via real QE), *arbitrarily accurate approximation* (`Q25`), and *unbounded exact realization* (`Q18`)---even on two terminals, meeting every tolerance does not guarantee an exact finite diagram exists!
]
