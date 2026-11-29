#import "theme.typ": *

// =========================================================================
// CHAPTER 4
// =========================================================================
= Derived Objects, Finite Models, and Measured Coordinates

#opening-puzzle(title: "Opening Puzzle · What Can a Table, a Model, or a Metric Build by Itself?")[
  Suppose your mathematical specification never mentions a diagram at all. Instead, it hands you one of four raw ingredients: (1) a finite incidence or operation table, (2) a homogeneous relational structure specified by forbidden finite configurations, (3) a compact space with continuous distance metrics and observation maps, or (4) a polynomial dynamical system with readouts. What *new* object kinds, intrinsic marks, independent control panes, and exact coordinate axes can a toolkit derive automatically---without a human author smuggling in arbitrary names or layout choices?
]

== What a Single Finite Model Intrinsically Determines

When a domain is specified by one explicit finite relational or algebraic structure $A$ (with no hidden external names), its automorphism group $"Aut"(A)$ acts as a surgical truth detector: anything preserved by every symmetry is intrinsic to the model; anything broken by a symmetry requires an extra human choice (`finite-model-choices.md`, `instance-views.md`).

This single principle unlocks *seven completely constructive finite algorithms*:

1. *Every definable relation (`finite-model-choices.md`):* The parameter-free first-order definable $r$-ary relations on $A$ are *precisely* unions of $"Aut"(A)$-orbits on $A^r$. Enumerating permutations lists all orbits and synthesizes an explicit FO formula for each.
2. *Equivariant design selection (`finite-model-choices.md`):* Given a finite set of acceptable candidate designs carrying an $"Aut"(A)$-action, one single symmetry-respecting design exists *if and only if* the acceptable set contains a *common fixed point of $"Aut"(A)$*. Look at the four-state Klein switch group $\{0, a, b, c\}$ ($c = a + b$, order-two elements, `domain-problems/README.md`): with no named switches, all 6 permutations of $\{a, b, c\}$ are automorphisms, so the 3 decompositions into two order-two switch modules form one orbit with *no* fixed point. Naming $a$ fixes its module, yet symmetry still swaps the two complements $\langle b \rangle$ and $\langle c \rangle$. Naming both $a$ and $b$ finally pins down both modules and their order!
3. *Comparing two views without listing queries (`finite-model-choices.md`):* For two parameter-free definable views $V, W$ on the same finite carrier $A$, view $V$ can recover every FO query of $W$ *if and only if* $"Aut"(V) <= "Aut"(W)$. On three named points $\{a, b, c\}$, naming only $a$ vs. naming only $b$ are incomparable because each leaves a transposition moving the other's distinguished point. (Watch the warning: single-model rigidity does *not* imply uniform cross-size definability---directed successor paths are rigid at every length $n$, yet no single uniform FO formula defines strict ancestor across all $n$!)
4. *Generating a view on a different carrier (`finite-model-choices.md`):* In a two-sorted finite model $M$ carrying an $A$-view $V$, a second sort $B$, and cross-sort judgments, $V$ interprets $B$ together with an $M$-definable identification to the *specified* $B$ *if and only if* the restriction map $"Aut"(M) arrow.r "Aut"(V)$ is *bijective*. On a triangle of 3 unnamed vertices and 3 edges *with incidence*, fixing vertices fixes every edge, so vertices generate edges intrinsically as unordered pairs. Drop incidence (3 unrelated tokens on $B$), and fixing vertices still leaves $6$ permutations of $B$---blocking any single definable alignment.
5. *Aligning unnamed marks across two kinds (`finite-model-choices.md`):* Given compatibility relation $R subset.eq A times B$ and joint symmetry group $G$: a bijective alignment exists iff $R$ has a perfect matching (Hall's theorem certificates failures; edge deletion classifies *possible* vs. *forced* pairs). A single *intrinsic* ($G$-equivariant) alignment exists *if and only if* the bipartite orbit graph has a perfect matching linking $G$-orbits $[a]$ and $[b]$ whenever some $(a, b') in R$ has identical point stabilizers $G_a = G_(b')$.
6. *Independently adjustable control panes (`instance-views.md`):* Given a finite nonempty table $R$ of legal joint configurations over named parts, a subset $S$ of parts is a *legal cut* iff splicing the $S$-coordinates of any row into any other row stays in $R$. Legal cuts form a finite *Boolean algebra* whose atoms give the *unique finest Cartesian factorization* into independently adjustable panes! With 3 bits of even parity, every pair projection contains all 4 bit-pairs, yet *no* nontrivial cut passes---so independent pairwise controls always admit the illegal triple `001`. Naming deterministic local moves adds a further check: flipping two independent bits simultaneously forces a joint pane even when the static table splits.
7. *Hidden distinctions forced by operations & elementary Petri nets (`instance-views.md`):*
   - *Stable refinement:* Given a finite algebra of total operations and an initial visible partition of states, iteratively split blocks whenever fixing all but one argument of some operation sends two states of a block to different blocks. Termination yields the *coarsest congruence* refining the visible readings so every operation acts cleanly on visible blocks (e.g., on $\{0, 1, 2, 3\}$ with $x mapsto min(x+1, 3)$ and only `3` initially marked "finished," two rounds expose all four stages).
   - *Elementary token-net synthesis:* Given a finite labelled state-change graph, enumerating candidate pure 0/1 places ("regions" where each event consistently consumes, produces, or ignores the token) and checking state separation plus disabled-event blocking synthesizes a *minimum-place elementary Petri net* whenever one exists (via Badouel--Bernardinello--Darondeau region theory). On a commuting square of events $a, b$, two independent places generate the graph while distinguishing histories $a b$ and $b a$ from their shared marking.

== Deriving New Object Kinds and Intrinsic Marks

What if a subject never names a quotient or derived object kind in advance? Even a bare object--attribute incidence table automatically manufactures a brand-new kind of mathematical object: its *formal concepts* (`instance-views.md`). For an object set $S$, write $S'$ for the attributes shared by all of $S$; for an attribute set $T$, write $T'$ for the objects possessing all of $T$. A Galois-closed pair $(S, T)$ with $S' = T$ and $T' = S$ is a formal concept, giving *three* synchronized displays straight from the table: marking its objects, marking its attributes, and plotting it inside the inclusion-ordered concept lattice.

#guide-figure(
  "../figures/fig09_concepts_and_parity.svg",
  [Panel A: Deriving the formal concept lattice directly from a 3-object incidence table (`instance-views.md`). Panel B: Why pairwise projections fail on 3-bit even parity---every pair permits all four bit-pairs, letting the illegal triple `001` slip past all three pairwise panels, so exact binary display forces four shared witnesses (`instance-views.md`).],
  full: true,
  label-name: "fig-concepts-parity",
)

Notice a sharp design trap when transporting a selected concept along an incidence-preserving map $(f, g)$ between two tables (`instance-views.md`): transporting the concept's *objects* and closing yields $f(S)''$, while transporting its *attributes* and taking matching objects yields $g(T)'$. Always $f(S)'' subset.eq g(T)'$, and they can strictly diverge! Send one row `a` carrying `p` to `u` carrying `{q, r}` alongside another row `v` carrying only `{q}`: object transport selects `{u}`, whereas attribute transport selects `{u, v}`. An interface must declare which side a drag transports---or highlight both and point out that `v` lacks `r`.

=== Infinite Homogeneous Subjects: Finite Tuple Codes vs. Uncountable Explosions

Now step from finite tables to a countably infinite *homogeneous* relational structure $M$ (a Fraïssé limit specified by a finite list of forbidden induced substructures). Two remarkable theorems tell a designer when derived objects can be drawn using *finite sets of tuples of the subject's own elements* (invariant under every renaming):

#theorem-box(title: "Complete Concept Catalogues & Intrinsic Quotient Codes", ids: ("Q42",))[
  1. *Deriving ALL formal concepts from homogeneous incidence (`concepts-from-incidence.md`):* Let $r = max(2, "max arity")$ and $h = max(r, "max forbidden size")$. A finite template search over allowed induced structures on $h$ pairs $(x_i, y_i)$ with $R(x_j, y_i)$ true for $j < i$ and $R(x_i, y_i)$ false gives a *terminating dichotomy*:
     - If a homogeneous $h$-pair template exists, stretching it along $bb(Q)$ yields either off-diagonal incidence ($eq.not$) or strict order ($<$), generating *uncountably many* formal concepts---making any complete finite-tuple presentation impossible!
     - If no template exists, witness sequences have bounded length $< n$, so every concept (even with infinite extent!) is generated by at most $n - 1$ objects (and dually attributes), yielding a *complete finite list of tuple views*, membership tests, and lattice order.
  2. *Drawing a specified quotient of a tuple orbit (`Q42`):* For any *individual* definable quotient $e$ of a tuple orbit in $M$, a terminating Ramsey-template test computes the finite algebraic closure $S$ (all elements with finite orbit under $"Stab"(e)$). An intrinsic finite picture (a parameter-free definable finite set of tuples having the exact stabilizer $"Stab"(e)$) exists *if and only if* fixing $S$ pointwise fixes $e$. On success, the algorithm constructs the explicit finite code (size $<= |S|!$) and checks well-definedness of joint relations across multiple quotient kinds.
  3. *Subject-wide guarantee (`Q42`):* Deciding in advance whether *every* definable quotient of $M$ admits an intrinsic finite code is *$Pi^0_1$-complete (co-r.e.-complete)*! (Proved by encoding periodic Wang tilings into finite parameter cliques with cohomological triangle/tetrahedron parity markers.)
]

#sidenote(title: "Pair vs. infinite class")[
  In `Q42`, an unordered pair $\{x, y\}$ is pictured intrinsically by its two members $S = \{x, y\}$. By contrast, an equivalence class of infinitely many interchangeable points has $S = emptyset$ and no finite intrinsic picture at all.
]

== Shared Meshes, Affine Interpolation, and Exact Metric Axes

Now replace discrete tables by *continuous spaces* (compact semialgebraic sets over the rationals) with maps and distances between them. Four major results map out what geometry can be synthesized automatically.

=== 1. Simultaneous simplicial meshes vs. face-interpolating affine views

Suppose a configuration space $S$ maps continuously onto two related object spaces $A$ and $B$ via $f: S arrow.r A$ and $g: S arrow.r B$. Can we place *one* finite simplicial mesh on $S$ (plus meshes on $A$ and $B$) so both $f$ and $g$ send vertices to vertices simplicially?

#theorem-box(title: "Simultaneous Meshes & Affine Face Interpolation", ids: ("Q41",))[
  - *Simultaneous simplicial meshes (`Q41`):* Positive search via Tarski real quantifier elimination finds a common mesh whenever one exists, yet general recognition is *undecidable*---already when $A, B$ are squares, $f, g$ are rational piecewise-linear (PL) with fibres of size $<= 2$, and each map is *individually* triangulable! Nor is there any computable bound on the target vertex count. (*Proof idea:* Encode Brin's higher-dimensional Thompson group $2V$ via a partial affine rectangle bijection $h$ paired with an identity component; a common simplicial mesh forces $h$ to permute finitely many vertices, hence have *finite order*---an undecidable property in $2V$!)
  - *Relaxing to affine face interpolation (`affine-views.md`):* Allow a source vertex to land *anywhere inside* a target simplex, extending affinely on each source simplex. Immediately *every rational PL span in common coordinates becomes constructively solvable* by intersecting the affine subdivisions! Yet for general *semialgebraic* spans (allowing semialgebraic changes of target coordinates), even this relaxed problem remains *undecidable* (proved by attaching rational-power fibres $t_i^(2^(u_i - v_i))$ and using the semialgebraic Łojasiewicz Hölder inequality to force bounded prefix displacement).
]

=== 2. Minimum Euclidean axes for states and metric observations

In #qid("Q41"), coordinates could stretch distances arbitrarily. What if the subject specifies *exact distances* (continuous rational semialgebraic metrics) on the state space and on each of finitely many observed spaces, and asks whether Euclidean coordinates can realize *every* state distance and every observation distance *simultaneously* by letting each observation simply retain a subset of the state axes?

#idea-box(title: "How Q46 Decides Exact Euclidean Sharing on a Continuum", ids: ("Q46",))[
  For a finite sample of points, Gram factorization settles Euclidean embeddability in milliseconds. On a *continuum*, every finite sample can embed while the required dimension blows up to infinity---for instance, the interval $[0, 1]$ with square-root metric $sqrt(|x - z|)$ has anchored kernel $min(x, z)$, whose $n times n$ determinant is nonzero for *every* $n$!
  
  `Q46` solves this in four clean stages: (1) Decide whether the anchored distance kernel has *finite evaluation rank* by computing its nonanalytic locus into Nash cells (El-Siblani--Kurdyka) and testing ramification/pole projections via algebraic normalization and finite étale monodromy; (2) Extract the exact positive-definite Gram form spanning $bb(R)^r$; (3) Pull back each observation's kernel to a bilinear form $Q_i$ on $bb(R)^r$ and test $Q_i$ globally via real QE; (4) Decompose the identity matrix into positive semidefinite blocks $A_S$ indexed by subsets $S$ of observations viewing those axes:
  $ sum_S A_S = I_r, quad sum_(S in.rev i) A_S = Q_i, $
  and minimize the total axis count $sum_S "rank"(A_S)$ over the finitely many candidate rank vectors using real QE!
]

#theorem-box(title: "Exact Minimum-Axis Metric Synthesis", ids: ("Q46",))[
  Given compact rational semialgebraic state and observation spaces with continuous semialgebraic metrics and surjections, it is *completely decidable* whether exact Euclidean coordinate-sharing views exist; on success, the algorithm returns the *minimum total number of axes*, each observation's axis subset, and real-algebraic embedding formulas.
]

#counterexample-box(title: "Two Valid Views of a Disk That Cannot Share Axes", ids: ("Q46",))[
  Take the Euclidean unit disk with two scalar projections: along $e = (1, 0)$ and along the oblique unit vector $v = (3/5, 4/5)$. Either projection alone is simply a coordinate axis after rotating the disk. Jointly, their orthogonal projectors $P, Q$ have trivial intersection $"im"(P) inter "im"(Q) = \{0\}$, forcing the shared PSD block $A_(\{1,2\}) = 0$. The remaining hidden block must be $A_emptyset = I - P - Q$, which evaluates to $-9/25 < 0$ at $e$---not positive semidefinite! Even adding arbitrarily many extra dimensions cannot realize both oblique projections as subsets of one orthogonal axis frame.
]

=== 3. Interval-box compatibility vs. common-witness marks

What if a domain specifies *compatibility* rather than exact distances---say, a hereditary class of graphs defined by a finite list $F$ of forbidden induced subgraphs, represented by intersecting axis-aligned boxes in $bb(R)^d$ (boxicity $<= d$)?

- *One axis ($d = 1$, interval graphs):* *Decidable* for *every* finite forbidden list $F$! By Lekkerkerker--Boland, minimal non-interval witnesses (induced cycles $C_(>=4)$ or shortest-path asteroidal triples) have *treewidth at most 5*, letting Courcelle's MSO tree-automaton theorem decide 1-axis sufficiency (`Q43`).
- *Small forbidden lists & cographs:* For $|F| = 1$ ($F = \{H\}$), boundedness holds iff $H$ is an induced subgraph of $P_3$ (disjoint cliques, 1 axis). For $|F| <= 2$, boundedness with budget extraction is *decidable* (`Q43` round 02). Cographs have an exact formula (join adds axis costs, disjoint union takes max).
- *Computing the optimal uniform axis count:* *Undecidable* (`Q43` round 01)---even when a valid finite upper bound $H$ is supplied as part of the input! (Encoded via periodic Wang tilings and $K_(2t) - t K_2$ blowups.) Meanwhile, for any *single* finite graph, enumerating endpoint orders always finds its optimal rational box drawing.
- *When boxes fail altogether (`domain-problems/README.md`):* If a finite downward-closed compatibility table permits all three pairs of $\{1, 2, 3\}$ while forbidding the triple $\{1, 2, 3\}$, *no box dimension $d$ can ever represent it* (by Helly's theorem on intervals, pairwise intersecting boxes always share a common point!). Instead, drawing one mark per *inclusion-maximal permitted group* and linking each object to its groups gives the *unique minimum-mark common-witness diagram* (here, 3 marks).

=== 4. Observational state coordinates from polynomial dynamics

Finally, suppose a domain gives a compact rational semialgebraic state space with finitely many polynomial actions and polynomial readouts. Two states should share the same on-screen state coordinate iff *every* future sequence of actions produces identical readouts.

#theorem-box(title: "Semialgebraic vs. Polynomial State Views", ids: ("Q50",))[
  - *Semialgebraic state view:* *Always effectively constructible.* Closing the ideal of reading differences on two copies of the space under action pullbacks stabilizes in finitely many steps by Hilbert's Basis Theorem (detected via Gröbner bases), yielding an exact minimal state view with single-valued semialgebraic updates.
  - *All-polynomial state view (polynomial coordinates, updates, and readouts):* Always exists when the ambient space has *one real variable*. In higher dimensions, positive search finds a verified polynomial view whenever one exists, yet existence is *$Sigma^0_1$-complete (undecidable)*---proved by encoding infinite PCP into invariant rational polytopes on an interval times 14 circles!
]

#counterexample-box(title: "Same Observational Equivalence, Razor-Thin Polynomial Wall", ids: ("Q50",))[
  On the unit square $[0, 1]^2$, read out $x$ and apply the polynomial action $(x, y) mapsto (x^a y^b, y^c)$ for integers $a, b >= 1, c >= 0$. For *every* parameter choice, the observational quotient is identical: it collapses the line $x = 0$ to a single point and distinguishes all other states. Yet an all-polynomial state view exists *if and only if* *$a > c$*! At $(2, 1, 1)$, coordinates $(u, v) = (x, x y)$ update cleanly as $(u v, v^2)$. At $(1, 1, 1)$, the update becomes $(v, v^2 / u)$---and *no* finite change of polynomial coordinates can eliminate that division!
]

#takeaway-box(title: "What Raw Specifications Deliver Automatically", ids: ("Q41", "Q42", "Q43", "Q46", "Q50"))[
  Single finite models yield nearly everything algorithmically (orbits, fixed-point designs, cross-carrier interpretations, independent cuts, stable congruences, Petri nets, formal concepts). On continua, exact Euclidean metric sharing (`Q46`) and semialgebraic observational quotients (`Q50`) are completely constructive, whereas simultaneous simplicial meshes (`Q41`), optimal uniform boxicity (`Q43`), subject-wide homogeneous codes (`Q42`), and all-polynomial state updates (`Q50`) mark exact computability boundaries.
]
