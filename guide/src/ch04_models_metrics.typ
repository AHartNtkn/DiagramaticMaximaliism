#import "theme.typ": *

// =========================================================================
// CHAPTER 4
// =========================================================================
= Derived Objects, Finite Models, and Measured Coordinates

#opening-puzzle(title: "Opening Puzzle · What Can a Table, a Model, or a Metric Build by Itself?")[
  Suppose your mathematical specification never mentions a diagram at all. Instead, it hands you one of four raw ingredients: (1) a finite incidence or operation table, (2) a homogeneous relational structure specified by forbidden finite configurations, (3) a compact space with continuous distance metrics and observation maps, or (4) a polynomial dynamical system with readouts. What _new_ object kinds, intrinsic marks, independent control panes, and exact coordinate axes can be derived automatically---without a human author smuggling in arbitrary names or layout choices?
]

== What a Single Finite Model Intrinsically Determines

When a domain is specified by one explicit finite relational or algebraic structure $A$ (with no hidden external names), its automorphism group $"Aut"(A)$ acts as a surgical truth detector: anything preserved by every symmetry is intrinsic to the model; anything broken by a symmetry requires an extra human choice.

This single principle unlocks *seven completely constructive finite algorithms*:

1. *Every definable relation:* The parameter-free first-order definable $r$-ary relations on $A$ are _precisely_ unions of $"Aut"(A)$-orbits on $A^r$. Enumerating permutations lists all orbits and synthesizes an explicit FO formula for each.
2. *Equivariant design selection:* Given a finite set of acceptable candidate designs carrying an $"Aut"(A)$-action, one single symmetry-respecting design exists _if and only if_ the acceptable set contains a *common fixed point of $"Aut"(A)$*. Look at the four-state Klein switch group $\{0, a, b, c\}$ ($c = a + b$, order-two elements): with no named switches, all 6 permutations of $\{a, b, c\}$ are automorphisms, so the 3 decompositions into two order-two switch modules form one orbit with _no_ fixed point. Naming $a$ fixes its module, yet symmetry still swaps the two complements $chevron.l b chevron.r$ and $chevron.l c chevron.r$. Naming both $a$ and $b$ finally pins down both modules and their order.
3. *Comparing two views without listing queries:* For two parameter-free definable views $V, W$ on the same finite carrier $A$, view $V$ can recover every FO query of $W$ _if and only if_ $"Aut"(V) <= "Aut"(W)$. On three named points $\{a, b, c\}$, naming only $a$ vs. naming only $b$ are incomparable because each leaves a transposition moving the other's distinguished point. (Caution: single-model rigidity does _not_ imply uniform cross-size definability---directed successor paths are rigid at every length $n$, yet no single uniform FO formula defines strict ancestor across all $n$.)
4. *Generating a view on a different carrier:* In a two-sorted finite model $M$ carrying an $A$-view $V$, a second sort $B$, and cross-sort judgments, $V$ interprets $B$ together with an $M$-definable identification to the _specified_ $B$ _if and only if_ the restriction map $"Aut"(M) arrow.r "Aut"(V)$ is *bijective*. On a triangle of 3 unnamed vertices and 3 edges _with incidence_, fixing vertices fixes every edge, so vertices generate edges intrinsically as unordered pairs. Drop incidence (3 unrelated tokens on $B$), and fixing vertices still leaves $6$ permutations of $B$---blocking any single definable alignment.
5. *Aligning unnamed marks across two kinds:* Given compatibility relation $R subset.eq A times B$ and joint symmetry group $G$: a bijective alignment exists iff $R$ has a perfect matching (Hall's theorem certificates failures; edge deletion classifies _possible_ vs. _forced_ pairs). A single _intrinsic_ ($G$-equivariant) alignment exists _if and only if_ the bipartite orbit graph has a perfect matching linking $G$-orbits $[a]$ and $[b]$ whenever some $(a, b') in R$ has identical point stabilizers $G_a = G_(b')$.
6. *Independently adjustable control panes:* Given a finite nonempty table $R$ of legal joint configurations over named parts, a subset $S$ of parts is a _legal cut_ iff splicing the $S$-coordinates of any row into any other row stays in $R$. Legal cuts form a finite _Boolean algebra_ whose atoms give the *unique finest Cartesian factorization* into independently adjustable panes. With 3 bits of even parity, every pair projection contains all 4 bit-pairs, yet _no_ nontrivial cut passes---so independent pairwise controls always admit the illegal triple `001`. Naming deterministic local moves adds a further check: flipping two independent bits simultaneously forces a joint pane even when the static table splits.
7. *Hidden distinctions forced by operations & elementary Petri nets:*
   - *Stable refinement:* Given a finite algebra of total operations and an initial visible partition of states, iteratively split blocks whenever fixing all but one argument of some operation sends two states of a block to different blocks. Termination yields the *coarsest congruence* refining the visible readings so every operation acts cleanly on visible blocks (e.g., on $\{0, 1, 2, 3\}$ with $x mapsto min(x+1, 3)$ and only `3` initially marked "finished," two rounds expose all four stages).
   - *Elementary token-net synthesis:* Given a finite labelled state-change graph, enumerating candidate pure 0/1 places ("regions" where each event consistently consumes, produces, or ignores the token) and checking state separation plus disabled-event blocking synthesizes a *minimum-place elementary Petri net* whenever one exists (via Badouel--Bernardinello--Darondeau region theory). On a commuting square of events $a, b$, two independent places generate the graph while distinguishing histories $a b$ and $b a$ from their shared marking.

== Deriving New Object Kinds and Intrinsic Marks

What if a subject never names a quotient or derived object kind in advance? Even a bare object--attribute incidence table automatically manufactures a brand-new kind of mathematical object: its *formal concepts*. For an object set $S$, write $S'$ for the attributes shared by all of $S$; for an attribute set $T$, write $T'$ for the objects possessing all of $T$. A Galois-closed pair $(S, T)$ with $S' = T$ and $T' = S$ is a formal concept, giving _three_ synchronized displays straight from the table: marking its objects, marking its attributes, and plotting it inside the inclusion-ordered concept lattice.

#guide-figure(
  "../figures/fig09_concepts_and_parity.svg",
  [Panel A: Deriving the formal concept lattice directly from a 3-object incidence table. Panel B: Why pairwise projections fail on 3-bit even parity---every pair permits all four bit-pairs, letting the illegal triple `001` slip past all three pairwise panels, so exact binary display forces four shared witnesses.],
  full: true,
  label-name: "fig-concepts-parity",
)

Notice a sharp design trap when transporting a selected concept along an incidence-preserving map $(f, g)$ between two tables: transporting the concept's _objects_ and closing yields $f(S)''$, while transporting its _attributes_ and taking matching objects yields $g(T)'$. Always $f(S)'' subset.eq g(T)'$, and they can strictly diverge. Send one row `a` carrying `p` to `u` carrying `{q, r}` alongside another row `v` carrying only `{q}`: object transport selects `{u}`, whereas attribute transport selects `{u, v}`. An interface must declare which side a drag transports---or highlight both and point out that `v` lacks `r`.

=== When different auxiliary objects explain the same relation

Think of six states as the two-letter subsets of A, B, C and D. Connect distinct states that share a letter. Give the designer just the resulting adjacency table with opaque state names. The reading rule lets two rows explain a connection by pointing to a shared mark. It supplies no parts in advance. Which parts does the table justify?

#guide-figure(
  "../figures/shared-part-choices.svg",
  [Each dot records that a state carries a mark. The shaded rows AB and AC share A in the first design and ABC in the second. Looking at AD and BC distinguishes the two explanations while keeping the source states fixed.],
  full: true, label-name: "fig-shared-parts",
)

Each mark can cover at most three of the twelve edges, so four marks are necessary. Both families shown in @fig-shared-parts reach four. They cannot be identified by renaming the marks alone. A symmetry of the *source* that takes each pair to its complementary pair exchanges the families. A learner who wants only yes/no membership can instead use three classes of complementary pairs and test inequality. The quotient costs nine static fields under the stated reader tariff, while either four-mark explanation uses sixteen. A designer wanting an actual common part has a reason to pay the difference.

For a table of partial commands, one can instead seek Boolean resources whose local changes agree with every legal step and whose guards block every forbidden one. Independent one-shot commands can end in the same resource state in either order. The coordinates can explain a supplied sequence and its first failed step. Identifying the sequence someone actually performed still requires a history that distinguishes it. #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/docs/domain-problems/discovering-auxiliary-objects.md")[Worked construction and reader comparisons]

=== Infinite Homogeneous Subjects: Finite Tuple Codes vs. Uncountable Explosions

Now step from finite tables to a countably infinite _homogeneous_ relational structure $M$ (a Fraïssé limit specified by a finite list of forbidden induced substructures). Two sharp theorems tell a designer when derived objects can be drawn using _finite sets of tuples of the subject's own elements_ (invariant under every renaming):

#theorem-box(title: "Complete Concept Catalogues & Intrinsic Quotient Codes")[
  1. *Deriving ALL formal concepts from homogeneous incidence:* Let $r = max(2, "max arity")$ and $h = max(r, "max forbidden size")$. A finite template search over allowed induced structures on $h$ pairs $(x_i, y_i)$ with $R(x_j, y_i)$ true for $j < i$ and $R(x_i, y_i)$ false gives a *terminating dichotomy*:
     - If a homogeneous $h$-pair template exists, stretching it along $bb(Q)$ yields either off-diagonal incidence ($eq.not$) or strict order ($<$), generating *uncountably many* formal concepts---making any complete finite-tuple presentation impossible.
     - If no template exists, witness sequences have bounded length $< n$, so every concept (even with infinite extent) is generated by at most $n - 1$ objects (and dually attributes), yielding a *complete finite list of tuple views*, membership tests, and lattice order.
  2. *Drawing a specified quotient of a tuple orbit:* For any _individual_ definable quotient $e$ of a tuple orbit in $M$, a terminating Ramsey-template test computes the finite algebraic closure $S$ (all elements with finite orbit under $"Stab"(e)$). An intrinsic finite picture (a parameter-free definable finite set of tuples having the exact stabilizer $"Stab"(e)$) exists _if and only if_ fixing $S$ pointwise fixes $e$. On success, the algorithm constructs the explicit finite code (size $<= |S|!$) and checks well-definedness of joint relations across multiple quotient kinds.
  3. *Subject-wide guarantee:* Deciding in advance whether _every_ definable quotient of $M$ admits an intrinsic finite code is *$Pi^0_1$-complete (co-r.e.-complete)*, proved by encoding periodic Wang tilings into finite parameter cliques with cohomological triangle/tetrahedron parity markers.
]

#sidenote(title: "Pair vs. infinite class")[
  An unordered pair $\{x, y\}$ is pictured intrinsically by its two members $S = \{x, y\}$. By contrast, an equivalence class of infinitely many interchangeable points has $S = emptyset$ and admits no finite intrinsic picture at all.
]

== Compositional Multi-Family Discovery and Task-Conditioned Quotients

Real mathematical specifications rarely stay inside a single homogeneous carrier family: a symmetry group acts on a Boolean lattice, a collineation group permutes a projective plane, or a product combines binary switches with nonabelian permutations. Extending the polynomial-time single-family discovery of Chapter 3 to *multi-sorted, coupled, and task-conditioned* finite models yields three core structural laws.

=== 1. Heterogeneous subdirect factorization and relational lifting

Rather than enumerating all meet-irreducible congruences (which explodes to $2^(n-1) - 1$ coatoms even on an $n$-element identity algebra), *greedy pair-avoiding congruence maximization* extracts at most $n - 1$ separating subdirectly irreducible (SI) quotients in polynomial time. On heterogeneous products such as $A_m = \{0, 1\}^m times S_3$ (size $N = 6 dot 2^m$, verified cleanly through $|A| = 48$), compositional factorization automatically routes each factor into its native carrier with logarithmic total dimension $d = m + 3$---where every restricted single-family carrier fails.

Yet factoring an algebra's _operations_ does not automatically factor its _relations_ or _cross-sort maps_:

#theorem-box(title: "Exact Relational Lifting, Cross-Sort Descent, and Factor-vs.-Joint Conflicts")[
  1. *Exact relational lifting:* Given separating quotients $\{q_i\}$ of an algebra $A$, an $r$-ary relation $R subset.eq A^r$ lifts faithfully without losing distinctions _if and only if_
     $ R = inter.big_i (q_i^r)^(-1) (q_i^r [R]). $
     Even a 3-element chain fails this test when `{0, 2}` projects onto all images and admits the false positive `1`; likewise, a 4-state coupled relation can defeat _every_ 2-state SI separating family.
  2. *Cross-sort kernel descent:* A cross-sort morphism or action $f: A arrow.r B$ descends cleanly across quotients $p$ on $A$ and $q$ on $B$ iff $ker p subset.eq ker(q compose f)$.
  3. *Typed cross-family couplings & factor-vs.-joint Pareto conflicts:* Coupling heterogeneous carriers across `permute`, `matrix_action`, `affine`, `lattice`, and `projective_linear` interfaces exposes irreducible trade-offs between factor-local optimality and joint coupling. A 3-cycle admits a 1D rational order/rank representation locally, yet coupling it to a rational affine or orthogonal action forces a *2D* $bb(Q)$ carrier (generalizing to prime $p$-cycles via Eisenstein irreducibility, while collapsing back over $bb(F)_3$).
]

=== 2. Task-conditioned $r$-ary syntactic congruences and the coarsest-only trap

When a finite model comes paired with a specific reader task $T$ on $r$-tuples, we no longer need to separate every pair of elements---only pairs distinguishable by $T$. Computing the *greatest congruence* $theta^*$ whose coordinatewise power satisfies
$ (theta^*)^r subset.eq ker T $
recovers the universal task quotient $q_(theta^*) = p compose phi$, enabling dramatic task-conditioned compression (for arbitrary $n$, collapsing an $n$-bit Boolean algebra to a single parity bit).

#counterexample-box(title: "The Coarsest-Only Search Trap")[
  It is tempting to always collapse a subject to its coarsest task-compatible congruence $theta^*$ first, and only then search for a geometric carrier. That greedy shortcut is *mathematically unsound*: collapsing to $theta^*$ can destroy algebraic or geometric regularity, forcing a higher reader cost or blocking a native table-free carrier altogether, whereas retaining a *strictly finer* congruence embeds cleanly into a low-cost geometric medium. Task-conditioned discovery must therefore search across the congruence lattice above the trivial equality rather than locking blindly onto $theta^*$.
]

== Shared Meshes, Affine Interpolation, and Exact Metric Axes

Now replace discrete tables by _continuous spaces_ (compact semialgebraic sets over the rationals) with maps and distances between them. Four major results map out what geometry can be synthesized automatically.

=== 1. Simultaneous simplicial meshes vs. face-interpolating affine views

Suppose a configuration space $S$ maps continuously onto two related object spaces $A$ and $B$ via $f: S arrow.r A$ and $g: S arrow.r B$. Can we place _one_ finite simplicial mesh on $S$ (plus meshes on $A$ and $B$) so both $f$ and $g$ send vertices to vertices simplicially?

#theorem-box(title: "Simultaneous Meshes & Affine Face Interpolation")[
  - *Simultaneous simplicial meshes:* Positive search via Tarski real quantifier elimination finds a common mesh whenever one exists, yet general recognition is *undecidable*---already when $A, B$ are squares, $f, g$ are rational piecewise-linear (PL) with fibres of size $<= 2$, and each map is _individually_ triangulable. Nor is there any computable bound on the target vertex count. (*Proof idea:* Encode Brin's higher-dimensional Thompson group $2V$ via a partial affine rectangle bijection $h$ paired with an identity component; a common simplicial mesh forces $h$ to permute finitely many vertices, hence have _finite order_---an undecidable property in $2V$.)
  - *Relaxing to affine face interpolation:* Allow a source vertex to land _anywhere inside_ a target simplex, extending affinely on each source simplex. Immediately *every rational PL span in common coordinates becomes constructively solvable* by intersecting the affine subdivisions. Yet for general _semialgebraic_ spans (allowing semialgebraic changes of target coordinates), even this relaxed problem remains *undecidable* (proved by attaching rational-power fibres $t_i^(2^(u_i - v_i))$ and using the semialgebraic Łojasiewicz Hölder inequality to force bounded prefix displacement).
]

=== 2. Minimum Euclidean axes for states and metric observations

In the meshing problem, coordinates could stretch distances arbitrarily. What if the subject specifies _exact distances_ (continuous rational semialgebraic metrics) on the state space and on each of finitely many observed spaces, and asks whether Euclidean coordinates can realize _every_ state distance and every observation distance _simultaneously_ by letting each observation simply retain a subset of the state axes?

#idea-box(title: "Deciding Exact Euclidean Coordinate Sharing on a Continuum")[
  For a finite sample of points, Gram factorization settles Euclidean embeddability immediately. On a _continuum_, every finite sample can embed while the required dimension blows up to infinity---for instance, the interval $[0, 1]$ with square-root metric $sqrt(|x - z|)$ has anchored kernel $min(x, z)$, whose $n times n$ determinant is nonzero for _every_ $n$.
  
  The complete decision runs in four stages: (1) Decide whether the anchored distance kernel has _finite evaluation rank_ by computing its nonanalytic locus into Nash cells (El-Siblani--Kurdyka) and testing ramification/pole projections via algebraic normalization and finite étale monodromy; (2) Extract the exact positive-definite Gram form spanning $bb(R)^r$; (3) Pull back each observation's kernel to a bilinear form $Q_i$ on $bb(R)^r$ and test $Q_i$ globally via real QE; (4) Decompose the identity matrix into positive semidefinite blocks $A_S$ indexed by subsets $S$ of observations viewing those axes:
  $ sum_S A_S = I_r, quad sum_(S in.rev i) A_S = Q_i, $
  and minimize the total axis count $sum_S "rank"(A_S)$ over the finitely many candidate rank vectors using real QE.
]

#theorem-box(title: "Exact Minimum-Axis Metric Synthesis")[
  Given compact rational semialgebraic state and observation spaces with continuous semialgebraic metrics and surjections, it is *completely decidable* whether exact Euclidean coordinate-sharing views exist; on success, the algorithm returns the *minimum total number of axes*, each observation's axis subset, and real-algebraic embedding formulas.
]

#counterexample-box(title: "Two Valid Views of a Disk That Cannot Share Axes")[
  Take the Euclidean unit disk with two scalar projections: along $e = (1, 0)$ and along the oblique unit vector $v = (3/5, 4/5)$. Either projection alone is simply a coordinate axis after rotating the disk. Jointly, their orthogonal projectors $P, Q$ have trivial intersection $"im"(P) inter "im"(Q) = \{0\}$, forcing the shared PSD block $A_(\{1,2\}) = 0$. The remaining hidden block must be $A_emptyset = I - P - Q$, which evaluates to $-9/25 < 0$ at $e$---not positive semidefinite. Even adding arbitrarily many extra dimensions cannot realize both oblique projections as subsets of one orthogonal axis frame.
]

=== 3. Interval-box compatibility vs. common-witness marks

What if a domain specifies _compatibility_ rather than exact distances---say, a hereditary class of graphs defined by a finite list $F$ of forbidden induced subgraphs, represented by intersecting axis-aligned boxes in $bb(R)^d$ (boxicity $<= d$)?

- *One axis ($d = 1$, interval graphs):* *Decidable* for _every_ finite forbidden list $F$. By Lekkerkerker--Boland, minimal non-interval witnesses (induced cycles $C_(>=4)$ or shortest-path asteroidal triples) have *treewidth at most 5*, letting Courcelle's MSO tree-automaton theorem decide 1-axis sufficiency.
- *Small forbidden lists & cographs:* For $|F| = 1$ ($F = \{H\}$), boundedness holds iff $H$ is an induced subgraph of $P_3$ (disjoint cliques, 1 axis). For $|F| <= 2$, boundedness with budget extraction is *decidable*. Cographs have an exact formula (join adds axis costs, disjoint union takes max).
- *Computing the optimal uniform axis count:* *Undecidable*---even when a valid finite upper bound $H$ is supplied as part of the input (encoded via periodic Wang tilings and $K_(2t) - t K_2$ blowups). Meanwhile, for any _single_ finite graph, enumerating endpoint orders always finds its optimal rational box drawing.
- *When boxes fail altogether:* If a finite downward-closed compatibility table permits all three pairs of $\{1, 2, 3\}$ while forbidding the triple $\{1, 2, 3\}$, *no box dimension $d$ can ever represent it* (by Helly's theorem on intervals, pairwise intersecting boxes always share a common point). Instead, drawing one mark per _inclusion-maximal permitted group_ and linking each object to its groups gives the *unique minimum-mark common-witness diagram* (here, 3 marks).

=== 4. Observational state coordinates from polynomial dynamics

Finally, suppose a domain gives a compact rational semialgebraic state space with finitely many polynomial actions and polynomial readouts. Two states should share the same on-screen state coordinate iff _every_ future sequence of actions produces identical readouts.

#theorem-box(title: "Semialgebraic vs. Polynomial State Views")[
  - *Semialgebraic state view:* *Always effectively constructible.* Closing the ideal of reading differences on two copies of the space under action pullbacks stabilizes in finitely many steps by Hilbert's Basis Theorem (detected via Gröbner bases), yielding an exact minimal state view with single-valued semialgebraic updates.
  - *All-polynomial state view (polynomial coordinates, updates, and readouts):* Always exists when the ambient space has *one real variable*. In higher dimensions, positive search finds a verified polynomial view whenever one exists, yet existence is *$Sigma^0_1$-complete (undecidable)*---proved by encoding infinite Post correspondence into invariant rational polytopes on an interval times 14 circles.
]

#counterexample-box(title: "Same Observational Equivalence, Razor-Thin Polynomial Wall")[
  On the unit square $[0, 1]^2$, read out $x$ and apply the polynomial action $(x, y) mapsto (x^a y^b, y^c)$ for integers $a, b >= 1, c >= 0$. For _every_ parameter choice, the observational quotient is identical: it collapses the line $x = 0$ to a single point and distinguishes all other states. Yet an all-polynomial state view exists _if and only if_ *$a > c$*. At $(2, 1, 1)$, coordinates $(u, v) = (x, x y)$ update cleanly as $(u v, v^2)$. At $(1, 1, 1)$, the update becomes $(v, v^2 / u)$---and _no_ finite change of polynomial coordinates can eliminate that division.
]

#takeaway-box(title: "What Raw Specifications Deliver Automatically")[
  Single finite models yield nearly everything algorithmically (orbits, fixed-point designs, cross-carrier interpretations, independent cuts, stable congruences, Petri nets, formal concepts), while heterogeneous SI factorization, exact relational lifting, cross-family couplings, and $r$-ary syntactic congruences extend discovery across multi-sorted models and reader tasks---provided you avoid the coarsest-only search trap and respect factor-vs.-joint Pareto conflicts. On continua, exact Euclidean metric sharing and semialgebraic observational quotients are completely constructive, whereas simultaneous simplicial meshes, optimal uniform boxicity, subject-wide homogeneous codes, and all-polynomial state updates mark exact computability boundaries.
]
