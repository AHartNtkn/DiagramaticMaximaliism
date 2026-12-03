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
  [Different guarantees available to a designer. The last column gives questions to ask when composing constructions.],
  full: true,
  label-name: "fig-landscape",
)

== Choosing a Construction and Checking Its Scope

A designer needs to know which objects a procedure takes, which features of the diagram it chooses, and how the resulting diagram supports the learner's task. A procedure may derive a chart from equations, compare candidate views with a supplied reader, or verify a proposed drawing. Each answers a different design question. The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/research/README.md")[ranked research frontier] identifies which missing capabilities would change those decisions.

=== Choose what the learner must recover and derive a carrier

For supported rationally specified objects, a carrier search can derive a parametrization, find a convex body description, recover an invariant quotient, or identify a conserved quadratic. Its construction rules and search bounds are explicit. A genus obstruction can exclude a rational parametrization even when an implicit curve is a suitable view. A certificate for the set of states leaves further obligations if a requested edit or symmetry must act on the result. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/continuous_carrier_discovery")[Continuous carriers]

A learner interested only in a task $T$ can use a view $pi$ whenever $T$ is constant on each fibre of $pi$. The decoder is unique on the image. A continuous decoder follows when $T$ is continuous and $pi$ is a quotient map onto that image. On the square $[-1,1]^2$, the readings $x$, $y$ and $x^2+y^2$ suggest three different one-coordinate views. Each is exact for its own task and identifies points distinguished by at least one other. An optimum for a stated chart family, resolution and observation profile gives the designer a conditional choice. For the counting task in Chapter 1, the two coordinates suffice for every history. For undo, the pair AB and BA certifies exactly which distinction the endpoint lost. The cost of reading counts answers only the first brief. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/continuous_task_charts")[Task-conditioned charts]

The task may determine the projection itself. Mark alternating states in a four-state cycle and require the reading after every number of successor steps. Two classes suffice, and the successor toggles them. Mark a single state instead: the number of steps to that mark distinguishes all four positions. For finite deterministic partial edits, the design command derives the coarsest classes preserving the selected observations and enabledness through every script. The editor can play the command that distinguishes a pair. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/tools/examples/briefs/transition-view.json")[Run the cycle]

A continuous reading can lose information within the source window. On $y=(x-1)^2+2$ with $0<=x<=2$, the discovered parameter is $t=-2x$. Select $t=-5/2$ or $-3/2$: the original settings $5/4$ and $3/4$ both give the loss $33/16$. On $0<=x<=1/2$ that witness disappears. The bounded polynomial decoder search returns inconclusive for recovering the setting from the loss. Both the window and the observable must travel through the same parameterization. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/domain-problems/carrier-readings.md")[Inspect the readings]

For a finite projection, draw a row for each witness with its enabled edits, then group the rows by projected state. Preview a sequence by following each possible witness through the whole sequence. If $e$ takes $a_0$ to $b_0$ and $f$ only takes $b_1$ to $c$, the projected edges $A arrow.r B$ and $B arrow.r C$ each exist. Trying $f$ at the actual arrival $b_0$ exposes the impossible continuation. For words projected to histograms, the same distinction can be tracked by combining compatible position histories under the count quotas. The grouping follows the projection. Row and port geometry comes from the renderer. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/domain-problems/instance-views.md#build-an-editor-for-a-chosen-witness-and-its-projected-state")[Construction and examples]

Retaining a chosen word also has an access cost. Consider $n=2^m$ positions, $m>=2$, with at most one active position. The count is public. The user can insert a one into an empty word, delete the sole one, or inspect any position. Count all other persistent information, including layout and caches, in binary cells. With the minimum $m$ cells, some inspection reads $m$ cells and some edit changes $m$ cells. With $n$ membership cells, reading and changing one auxiliary cell suffice. Any one-probe design requires at least $n$ such cells. These are sharp tradeoffs for that workload and reader. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/linked_witness_views")[Linked-view constructions]

For a reachability task, distinguishing every valid comparison can require more information than detecting failures at a chosen distance. Take the unit ball in $bb(R)^m$ and let $x$ produce every point on the segment from the origin to $x$. In the disk, every finite sample admits two rankings, yet no fixed finite set of continuous readings compares the entire disk exactly. If one may leave targets within $epsilon$ of the segment undecided, exactly $m+1$ continuous semialgebraic readings suffice and are necessary for $0<epsilon<=1$. Exact continuous panels exist for rational semilinear domains with the compact convex, continuously varying attainability assumptions; constant-rank families with bounded finite-sample order dimension admit a uniformly bounded number at positive resolution. These guarantees use exact comparisons of the readings. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/comparison-geometry.md")[Constructions and resolution bounds]

=== Carry the proof and gesture through the choice of view

Consider the curve $y^2=(x^2-1)^2$ on the window $-2 <= x <= 2$, $-3 <= y <= 3$. A learner may flip the sign of $y$. The claim is that $y >= x^2-1$ whenever $y >= 0$. At $(2,3)$ the comparison holds with equality. The flip reaches $(2,-3)$, still on the curve. Here the hypothesis fails and the comparison is false. The conditional theorem remains true throughout the window.

For quantifier-free rational polynomial conditions on bounded real coordinates, a construction derives a cylindrical algebraic decomposition adapted to the model, claim and edits. The visual language supplies ordered-root lines. The procedure supplies their polynomials, multiplicities, branch charts and sign inferences. The point where the two branches meet at $x=1$ lies over a section of the base axis. Between consecutive roots $r<s$, a free coordinate $lambda$ records the selected position as $(1-lambda)r + lambda s$. Retaining this coordinate lets an edit act on the actual source point. An atlas checker checks the original request, projection levels, root coverage and program binding, relying on shared exact arithmetic and projection code. The SVG displays the proof schematically. Spacing between marks supplies no measurement certificate. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/domain-problems/root-coordinate-proofs.md")[Worked construction and edit replay]

Suppose three states have three different answers. A scalar encoding at 0, 1 and 2 permits a single exact-coordinate inspection. If the physical viewport has just two available values on each axis, every one-dimensional placement identifies two answers. The same states at $(0,0)$, $(1,0)$ and $(0,1)$ still have different readings in a two-by-two viewport. This is a case in which minimizing dimension or raw inspection count first would discard the only feasible candidate in the given pair. The finite cross-stage checker tests the carrier, its proof justifications, projected gestures and viewport together. Using it for a continuous proof requires a translation preserving those semantics. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/cross_stage_composition")[Cross-stage semantics]

For a stochastic edit, two displayed-as-equal states can enable exactly the same outcomes with different probabilities. Exact Markov aggregation requires matching total probability into each observable block. For a geometric cue, decide whether the boundary at the allowed error is included. If the nearest unsafe observation attains that error, treating the threshold as safe can invalidate the reading. Finite rational kernels and bounded rational boxes allow exact checks of these respective kinds. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/stochastic_robustness")[Stochastic and robust auditing]

For a rendered figure, ask where the evidence can actually be inspected. Two relation edges can cross while each still joins the intended vertices. In a rectangular area proof, translating pieces can remove an incidental alignment, while clipping a required mark can remove the displayed warrant. The SVG comparator uses a specified mark correspondence, supported painting operations and a declared reading resolution. The designer can select a judgment and locate the supporting or conflicting marks in both drawings. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/tools/README.md#compare-rendered-svgs")[Compare the final drawings]

=== Which costs belong to the source and which to the diagram?

Raw bits $x_1, dots, x_n$ and cumulative parities $p_j=x_1 ⊕ dots ⊕ x_j$ determine one another. Suppose the learner reads a named prefix or flips a named raw bit. The designer allows each mutable display cell to hold the parity of an interval. Regard that cell as an edge $(a,b)$ between prefix boundaries carrying $p_a ⊕ p_b$, where $p_0=0$. Along a path from zero to $j$, the interior terms cancel. Flipping bit $i$ changes precisely the intervals containing $i$.

#guide-figure(
  "../figures/interval-parity-tree.svg",
  [Two operations on the same four summary cells. To read prefix 4, combine the two highlighted edge values on its path from zero. To flip bit 3, toggle the two highlighted intervals that contain position 3.],
  full: true, label-name: "fig-interval-parity",
)

For four bits, storing the individual bits gives worst-case costs of four inspections and one changed bit. Storing all prefixes reverses the costs. The tree in @fig-interval-parity needs at most two of each. These are the three undominated pairs among interval-summary designs. Every admissible graph must connect all five vertices, and taking a shortest-path tree preserves the root distances while reducing or preserving each edit cut. Comparing all 125 trees is therefore enough. Those costs concern the loaded diagram. If the source copy remains live, flipping the first raw bit also changes one entry in a raw array or four entries in a cumulative array. Static routes and loading incur their own costs. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/domain-problems/presentation-costs.md")[Runnable design and its cost model]

=== Determine what the proof covers

A diagram for one size can work for the wrong reason. If $m$ independent symbols each have $q$ possibilities, a reader recovering the whole word with at most $b$ such observations per round needs at least $ceil(m/b)$ rounds. There are $q^m$ possible words and at most $q^(b t)$ transcripts after $t$ rounds. Grouping the coordinates in blocks of $b$ attains the bound. The conclusion depends on the finite alphabet available to each observation and a layout that supplies no other state-dependent signal. Uniform certificates for supported schemes can establish all-size bounds or thresholds beyond the cases drawn. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/parametric_families")[Parametric families]

The moving-line brief asks whether $y=t x+t^2-t$ meets $y=0$ on $0<=x<=1$ for $0<=t<=2$. At $t=1/2$ the intercept formula returns $x=1/2$. At $t=0$ it divides by zero, although the entire segment lies on the line. At $t=2$ the line misses the segment. Select the step and inspect its witnesses and sign conditions at each parameter. This interface accepts one polynomially varying slope and intercept and a fixed horizontal segment; it reports the limits of its proof search. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/tools/examples/briefs/moving-intersection.json")[Inspect the proof]

A construction that becomes undefined at an endpoint may support a true conclusion everywhere. A proof repair can exclude that endpoint, introduce a branch with another valid construction, or enlarge the allowed constructors. These choices cost different things. A failed claim in another connected component also gives a counterexample without a permissible continuous drag from the current state. Exact one-parameter sign decompositions support these distinctions. In spatial proof search, lemma patterns and explicit regularity assumptions bound the claim-only search. Curve repairs that use a supplied rational parametrization still have to certify its coverage of the real curve. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/dynamic_proof_repair")[One-parameter proof repair] · #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/tools/engines/lemmatized_proofs_repair")[Spatial proofs and higher-degree repair]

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
    ([*1. Decompose & discover carriers* from raw tables], [Grammar-relative algebraic discovery up to $|A|=64$ (Ch. 3); heterogeneous SI factorization, typed cross-family couplings & $r$-ary syntactic congruences (Ch. 4); fixed-box & symmetry tests (Ch. 4--5).], [One-hot mixed-clone cheating & Adian--Rabin undecidability (Ch. 3); coarsest-only search trap & factor-vs.-joint conflicts (Ch. 4); opaque macro completeness (Ch. 5).]),
    ([*2. Compute by geometry* (choose a wiring medium)], [Law-absorption tiers & interior unification kernel (Ch. 1); 4 exact wiring recognizers---acyclic, bends, cartesian, Frobenius + scalars (Ch. 5); Geiger PP wiring (Ch. 6).], [Non-collapse of classical domain bridges (Ch. 1); global multi-pane faithfulness, finite briefs on presentations & single linear wire alphabets (Ch. 5).]),
    ([*3. Reason, normalize & prove visually*], [Policy-relative free visual proofs, 16-constructor planar DAGs, guarded covers & $2"D" arrow.r 3"D"$ lifting (Ch. 2, 7); native $Pi$-graph normalizer & intersection-promise pasting (Ch. 7).], [Unrestricted freeness impossibilities & cubic Galois obstructions (Ch. 2, 7); 4D unrestricted cell reuse (Ch. 7); finite directed history & equational bases (Ch. 5, 8).]),
    ([*4. Represent proof identity & dependencies*], [Marked strips + disk switching for symmetric MLL; $2^m$ minimal ambient-axiom support antichains & branch-strict reduction (Ch. 7).], [Hughes classical cut collapses to 1 arrow; single-sheet MLL suffers genus $floor(n/2)$ and breaks swap gluing (Ch. 7).]),
    ([*5. Complete partial constructions*], [Sharp planar pin-conflict budget via near-unanimity (Ch. 9); polytime Hamiltonian-path menu (Ch. 7).], [Free MLL hint menus with reference proof are NP-complete; exact MLL LPs are superpolynomial (Ch. 7).]),
    ([*6. Choose observations & derived views*], [Tuple orbits, formal concepts & Petri nets (Ch. 4); minimal word menus (Ch. 6); per-quotient codes, min Euclidean axes & semialgebraic state views (Ch. 4).], [Unary tree marks (Ch. 6), subject-wide homogeneous codes, optimal boxicity, and polynomial state updates (Ch. 4) are undecidable.]),
    ([*7. Translate, synchronize & bridge languages*], [One-way streaming/Choffrut, vertex-merge traces, total independent labels, additive & reversible bridges (Ch. 6); alignment matchings & minimal commutation enrichment (Ch. 4, 8).], [Two-way regular word translators, partial compatible-pair labels, and one-way asynchronous commuting bridges are undecidable (Ch. 6).]),
    ([*8. Specify discrete gestures, audit & repair*], [Convex swap panes & distance-cut token orders (Ch. 3); `dm.py audit` / `dm.py build`, bounded repaint, single-edge undo, finite/PL/affine automated repair & Pareto menus (Ch. 1, 8).], [Uniform finite-state comparators (Ch. 3); path-independent unbounded repaint, shape-changing tree edits & greedy multi-defect repair failure (Ch. 8).]),
    ([*9. Lift continuous controls & curved repair*], [Offline semialgebraic lift & openness test, covering-map online atlas, stateless modes within $+1$, radial jump-locus Federer-reach collars & 2D/3D curved-wall chart optima (Ch. 8).], [Split-inclusion homology ($S^1 subset D^2$) & Skopenkov $bb(R)^9$ undecidability, Sturm fold / fibre-ball obstructions, cone online lifting & torus branch covers (Ch. 8).]),
    ([*10. Realize physical behaviors*], [Static planar spring circular-minor test, $2s+3$ dynamic sample verification, 1-pole & clique-free closure (Ch. 9).], [Planar crossovers are undecidable; hidden physical rates cancel invisibly; approximation does not imply exact attainment (Ch. 9).]),
    ([*11. Compare feasible designs, tasks & quality*], [Perturbation, exact Bellman $C_(cal(P))$ task-conditioned medium selection, modality-flip & linked two-view dominance checks, real QE & optimal regular policies (Ch. 2).], [Exact domain-wide relative cue dominance (Ch. 2), NP-hard general adaptive primitive/multi-view selection (Ch. 2), and linear-vs.-exponential proof-size comparison (Ch. 5).]),
  ),
)

#takeaway-box(title: "Test the Interface Promise")[
  Choose a concrete task and give both a successful witness and a case that forces rejection. Determine which part of the drawing supplies each step of either argument. If different constructions have the same visible endpoint, preserve their witnesses separately whenever the lesson asks the learner to justify how the endpoint was obtained.
]
