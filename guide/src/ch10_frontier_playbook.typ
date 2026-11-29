#import "theme.typ": *

// =========================================================================
// CHAPTER 10
// =========================================================================
= The Open Frontier and the Designer's Field Guide

#opening-puzzle(title: "Opening Puzzle · Five Unsolved Problems and Eleven Everyday Tasks")[
  We have mapped where diagrammatic synthesis succeeds completely, where positive search alone survives, and where sharp geometric or computational walls stand. Five crisp mathematical questions remain genuinely open at the frontier---each stripped down by partial theorems to its irreducible core. What exact capabilities would solving them unlock, which broader questions genuinely depend on an extra design choice, and how should a domain designer put the entire toolkit to work today?
]

== The Computational Landscape at a Glance

Step back and view the entire terrain in @fig-landscape. Every major problem in this guide falls into one of four columns: *Decidable & Constructive* (total synthesis with certificates), *Positive Search Only* (semi-decidable---you always get a verified diagram when one exists, never a universal rejection test), *Obstructed / No Positive Search* (co-r.e.-hard, PSPACE-complete, superpolynomial, or structural collapse), and the *Five Open Problems*.

#guide-figure(
  "../figures/fig14_decidability_landscape.svg",
  [The grand computational landscape of diagrammatic maximalism, organizing the field's main results across decidable constructive algorithms, positive-only synthesis procedures, sharp obstructions, and five open problems.],
  full: true,
  label-name: "fig-landscape",
)

== Five Open Problems at the Frontier

Each of the five open problems below has already been simplified by substantial partial theorems, isolating the exact mathematical bottleneck that remains.

=== 1. Deriving a Complete Incidence Language from One Binary Table

Start with a finite nonempty set $M$ equipped with _one total binary operation_ given by its multiplication table. For any finite system $A <= M^n$, its operation-preserving measurements are homomorphisms $f: A arrow.r M$, and each state $a in A$ labels those marks by $f mapsto f(a)$. *Open problem:* Decide from the binary table whether there exists a finite arity bound $k >= 1$ such that every labelling agreeing with some state on every subset of $<= k$ marks agrees with a single state on _all_ marks (equivalently, _finite-type natural dualizability_ of $M$), and extract $k$ on success---or prove undecidability.

- *What is already known:* Arbitrary finite multi-operation algebras (including constants) reduce effectively to *one binary operation table* preserving every bound $k >= 2$. Decidable pockets include arity $k = 1$, all 1- and 2-element algebras, congruence-distributive near-unanimity domains, and flat zero-forcing meet tables. An explicit 3-element table ($a dot a = b$, else $0$) fails every $k$ via finite projective-plane systems, and no fixed generator-count cutoff can decide existence.
- *What a resolution unlocks:* Taking nothing but a single finite operation table and automatically synthesizing the complete local incidence vocabulary for every finite system built from it.

=== 2. Deriving the Full Overlap of Two Views

Suppose two homogeneous relational views $A$ and $B$ index the exact same aligned marks inside a finitely bounded homogeneous ambient structure $M$. *Open problem:* Decide whether the common parameter-free FO-definable relations of $A$ and $B$ across _all_ arities have a finite relational basis (equivalently, whether the closed oligomorphic automorphism chain $H_k = "Aut"(C_k)$ stabilizes at $H = overline(chevron.l "Aut"(A) "," "Aut"(B) chevron.r)$ at some finite arity $k$), and construct the shared primitives and bidirectional translations when YES.

- *What is already known:* At any fixed arity $n$, connected components of the atomic-diagram graph compute all common $n$-ary relations, and knowing $k$ yields effective translations. The entire general two-reader problem reduces to *a single common Rado graph $R$ with one correlated unary predicate per view*. Decided subclasses include unary ambient structures, decidable monadic stability (with full basis synthesis whenever either reader is monadically stable), and freely assignable $t$-colored common graphs (basis arity $<= max(2, t - 1)$).
- *Remaining core:* Deciding stabilization when the unary predicates interact with the common Rado graph $R$ in constrained, correlated ways.

=== 3. Recognizing Failure of Every Finite Graph Assembly Budget

Given a finite list $F$ of forbidden induced simple graphs, when can every permitted graph in $cal(C)_F$ be assembled from parts using a uniform finite label budget (vertex creation, disjoint union, relabelling, and complete join between two labels---i.e., _bounded clique-width_)?

- *What is already known (half the problem is completely solved):* Combining Oum's excluded vertex-minor bound with Courcelle--Oum $C_2 "MSO"_1$ tree automata makes every fixed rank-width bound $r$ *completely decidable*. Enumerating $r$ halts on _every_ bounded-clique-width class and automatically outputs a sufficient label budget, an exact tree grammar filtering against $F$, and a terminating parser. Partial theorems also decide sparse classes, powers of cycles, finite coloured treewidth, induced-minor universality, and reduce the remaining problem to monadically dependent classes excluding a flipped grid as an induced minor.
- *Remaining core:* Only the *negative recognition half*---an algorithm halting on _precisely_ those finite uncoloured lists $F$ of unbounded clique-width (which by dovetailing yields a total decision), or a proof that no such failure recognizer exists.

=== 4. Finite Proof Kits for Synchronous Cross-Language Bridges

Given a finite automaton recognizing the right-padded convolution of a submonoid $R subset.eq A^* times B^*$ (closed under componentwise concatenation with independent cuts), decide whether $R$ is _finitely generated_ by its unique minimal set of indecomposable bridge atoms $"At"(R) = R_+ without R_+ R_+$ and output that finite kit on YES---or prove undecidability.

- *What is already known:* Testing $R = F^*$ for any candidate finite kit $F$ is decidable via automatic relations, giving a terminating decision for any *prescribed kit size $k$* and a positive search that halts on every finitely generated input with the unique minimal kit. Equal-length, recognizable, no-unilateral-pair, finite-band, and unary-tape full-projection cases are all decided. However, $"At"(R)$ itself need _not_ be automatic, and testing atoms inside an arbitrary automatic region is undecidable.
- *Remaining core:* Recognizing infinitely generated synchronous automatic submonoids without a supplied size bound (or proving undecidability, extending the asynchronous commuting-stream obstruction of Chapter 6).

=== 5. Bounded Local Propagation on Arbitrary Pinned Planar Disk Libraries

Given a finite domain $D$ and a finite library $Gamma$ of relation tables with fixed _clockwise_ port orders, decide whether there exists a uniform width $k$ such that standard $k$-consistency (iterated pruning of partial assignments on $<= k$ wires anywhere in the disk) detects every unsatisfiable pinned planar disk diagram, and return $k$ on YES.

- *What is already known:* Testing linked ternary/quaternary weak near-unanimity (WNU) polymorphisms (Barto--Kozik) is universally sufficient with width $max(3, "max arity")$. Whenever a full-domain planar crossover exists, unrestricted bounded width decides the planar problem. *Complete classifications* are established for all *Boolean* domains (AND, OR, or majority), all *Mal'tsev* libraries (majority iff YES), libraries where all 2- and 3-value unary lists have planar disk definitions (or slot support $<= 2$), extreme unary-support libraries, and 3-element 2-decomposable libraries, alongside rich Latin, abelian, and Clebsch obstructions.
- *Remaining core:* Arbitrary finite domains failing WNU without a crossover, Mal'tsev operation, or unary-list promise.

== When a Question Needs One More Design Choice

A recurring insight across Chapters 1--9 is that several tempting "universal" questions do _not_ have a single mathematical answer until the designer fixes one extra convention. Whenever you encounter one of these five questions, specify the missing ingredient before asking for a theorem:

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
    ([*5. Complete partial constructions*], [Sharp planar pin-conflict budget via near-unanimity (Ch. 9); Boolean/Mal'tsev planar $k$-consistency (Ch. 10); polytime Hamiltonian-path menu (Ch. 7).], [Free MLL hint menus with reference proof are NP-complete; exact MLL LPs are superpolynomial (Ch. 7).]),
    ([*6. Choose observations & derived views*], [Tuple orbits, formal concepts & Petri nets (Ch. 4); minimal word menus (Ch. 6); per-quotient codes, min Euclidean axes & semialgebraic state views (Ch. 4).], [Unary tree marks (Ch. 6), subject-wide homogeneous codes, optimal boxicity, and polynomial state updates (Ch. 4) are undecidable.]),
    ([*7. Translate, synchronize & bridge languages*], [One-way streaming/Choffrut, vertex-merge traces, total independent labels, additive & reversible bridges (Ch. 6); alignment matchings (Ch. 4).], [Two-way regular word translators, partial compatible-pair labels, and one-way asynchronous commuting bridges are undecidable (Ch. 6).]),
    ([*8. Specify discrete gestures & local undo*], [Convex swap panes & distance-cut token orders (Ch. 3); bounded Hamming/spatial read-only repaint, single-edge undo & Pareto menus, finite coherent sections (Ch. 8).], [Uniform finite-state comparators (Ch. 3), path-independent unbounded repaint, shape-changing tree edits (Ch. 8), and MLL reconfiguration (Ch. 7) hit hard walls.]),
    ([*9. Lift continuous controls & dragging*], [Offline semialgebraic lift & openness test, bounded-surface branch-cover ILP, finite-fibre covering-map online atlas, stateless modes within $+1$ (Ch. 8).], [General online causal lifting (cones), torus branch covers (Ch. 8), and tie-free rotating captions (Ch. 2) are obstructed/undecidable.]),
    ([*10. Realize physical behaviors*], [Static planar spring circular-minor test, $2s+3$ dynamic sample verification, 1-pole & clique-free closure (Ch. 9).], [Planar crossovers are undecidable; hidden physical rates cancel invisibly; approximation does not imply exact attainment (Ch. 9).]),
    ([*11. Compare feasible designs & quality*], [Counterfactual perturbation, exact finite reading-effort trees, real QE on continuous proofs, fixed incidental-mark budgets (Ch. 2).], [Exact domain-wide relative cue dominance (Ch. 2) and linear-vs-exponential proof-size comparison (Ch. 5) are undecidable.]),
  ),
)

#takeaway-box(title: "The Unifying Moral of Diagrammatic Maximalism")[
  Geometry is neither magic nor mere decoration. Once you state _what mathematical structure is given_, _what the reader or editor can do_, and _what must remain invariant_, mathematics itself draws a remarkably crisp line: telling you which polytopes, concepts, wiring media, coordinate axes, proof strips, and local update policies emerge _necessarily_ from the subject---and warning you with surgical counterexamples the instant an interface promises more than geometry or computation can deliver.
]
