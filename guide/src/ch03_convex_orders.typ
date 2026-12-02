#import "theme.typ": *

#part-page(
  "II",
  "Discovering Geometry from Objects, Models, and Metrics",
  "Can a mathematical subject choose its own polytopes, token orders, derived concepts, intrinsic marks, and coordinate axes? Here we trace how symmetry groups, finite tables, and distance laws carve out exact geometric displays---and where dimension and undecidability walls appear.",
  (
    ("Chapter 3", "Convex Displays, Swap Geometries, and Token Orders"),
    ("Chapter 4", "Derived Objects, Finite Models, and Measured Coordinates"),
  ),
)

// =========================================================================
// CHAPTER 3
// =========================================================================
= Convex Displays, Swap Geometries, and Token Orders

#opening-puzzle(title: "Opening Puzzle · Why the Four-Position Star Breaks Every Polytope")[
  You have $n$ named positions connected by a simple graph $H$ of allowed token swaps. A state assigns $n$ distinct labels to those positions; each legal gesture swaps the labels at the two ends of an edge of $H$. You want a single convex polytope whose vertices are the $n!$ states, whose edges are _precisely_ the legal swaps, and on which renaming the labels acts by an affine transformation. When $H$ is the 4-position path `1–2–3–4`, the truncated octahedron works like magic. Now rearrange those exact same three edges into a 4-position _star_ (one center connected to three leaves). Suddenly _no_ single convex polytope works---and not even a crossing-free drawing of bent arcs on a flat screen works. Why? And what rescues the star?
]

== Draw What a Mixture Can Attain

Suppose a state is a planar vector $x$, a finite group $G$ gives its allowed linear transformations, and a randomized choice of outputs is observed through its mean. The possible observations form the convex hull of the points $g x$. Every allowed random choice gives a convex combination. Conversely any convex combination supplies probabilities of transformations attaining that mean. Repeating the operations stays inside this hull because the group permutes the orbit points and the hull is convex.

For an attainable target, show the orbit points and mixing weights. Three points suffice in the plane. For an unreachable target, show a direction in which the target projects strictly beyond every orbit point. The same inequality holds for all mixtures. This works for polygons, segments and singletons.

Try the four quarter-turns of $(3,1)$. Two different opposite pairs with equal weights both reach the origin. Recovering the learner's choice from the endpoint alone is impossible. The target $(4,0)$ is unreachable because the largest first coordinate among the orbit points is three. The #link("https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/main/docs/domain-problems/mixing")[mixing interface] checks both kinds of witness with exact arithmetic. Changing the transformations changes the figure produced by the same construction.

== Paths Alone Admit a Single Convex Swap Polytope

Let us inspect the 4-position path $P_4$ vs. the 4-position star $K_(1,3)$ side by side before stating the general theorem. On $P_4$, swapping positions `1–2` and swapping positions `3–4` touch disjoint positions, so doing them in either order reaches the same permutation, weaving neat *4-cycles* into the 24-vertex, 36-edge state graph (the skeleton of the 3-dimensional truncated octahedron).

On the star $K_(1,3)$, _every_ pair of swaps shares the center. Multiplying two distinct star transpositions produces an oriented 3-cycle that uniquely remembers both swaps in order. Therefore the star's 24-vertex, 36-edge state graph contains *no 4-cycles at all*---its girth is 6. Recall Euler's planar bound for girth-6 graphs: $E <= frac(3,2)(V - 2) = frac(3,2)(24 - 2) = 33$. With 36 edges, the star's state graph cannot even be drawn without crossings on a flat screen. In fact, a flat crossing-free arc drawing of all swaps exists _if and only if_ $H$ is a path on at most *4* positions (degree $>= 4$ breaks the bipartite planar bound $E < 2V$, and the triangle $K_3$ yields nonplanar $K_(3,3)$).

#guide-figure(
  "../figures/fig04_star_vs_permutohedron.svg",
  [Left: the 4-position path $P_4$ yields the 3D permutohedron (truncated octahedron), whose 24-vertex, 36-edge skeleton even embeds flat without crossings. Right: the 4-position star $K_(1,3)$ has girth 6 ($36 > 33$ planar bound) and admits _no_ single affine-symmetric polytope, yet splits cleanly into three complementary rank-vector panes.],
  full: true,
  label-name: "fig-star-vs-perm",
)

What about arbitrary convex polytopes in _any_ dimension, provided arbitrary label renamings act affinely?

#idea-box(title: "Spectral Rigidity of Affine Swap Polytopes")[
  Center the $S_n$-orbit of polytope vertices at the origin and average the inner product so $S_n$ acts orthogonally. By Izmestiev's polytope matrix theorem, the edge-geometry matrix is relabelling-invariant, forcing it to be a scalar shift of the interchange Laplacian on $H$. Its kernel identifies the polytope's entire direction space with the first positive eigenspace of that Laplacian. By the Belotserkovskiy--Chen eigenspace theorem, this space consists of copies of the $(n-1)$-dimensional standard representation of $S_n$ (ruling out one exceptional 4-cycle case by vertex degree). Self-adjointness of transpositions forbids _two_ copies, leaving a _single_ standard copy whose base vector assigns distinct real ranks to the $n$ positions. Sorting those ranks puts the $n$ positions along a line, and the polytope's extreme edge rays swap _only_ consecutive ranks---forcing $H$ to be literally that path.
]

#theorem-box(title: "Classification of Single Affine-Equivariant Swap Polytopes")[
  Let $H$ be a connected simple swap graph on $n$ positions. A single convex polytope whose vertices correspond to all $n!$ permutations, whose edges are precisely the swaps in $H$, and on which label renaming acts affinely exists _if and only if_ *$H$ is a path* (realized by the $(n-1)$-dimensional permutohedron).
  
  *Corollary for injective multi-pane displays:* If every pane must individually distinguish all $n!$ states while lifting each edge to a legal swap, each pane must present a Hamiltonian path of $H$---so an injective family covers all swaps _if and only if_ $H$ is a union of Hamiltonian paths.
]

== Rescuing the Star: Partial Panes and the $n - 1$ Dimension Wall

The 4-position star $K_(1,3)$ has _no_ Hamiltonian path, so even an army of injective convex panes fails. Yet look back at the right side of @fig-star-vs-perm: give Leaf 1 rank $-1$, the center rank $0$, and the other two leaves rank $+1$. Place each position's rank in the coordinate indexed by whichever label sits there, and take the convex hull. This partial polytope _forgets_ which label is at Leaf 2 versus Leaf 3---yet its edges swap consecutive rank levels, exposing the exact swap between Leaf 1 and the center. Building one such pane per leaf yields three partial convex views that expose _every_ swap with a unique gesture and _jointly_ pinpoint all 24 states.

When does this multi-pane rescue succeed for an arbitrary swap graph $H$? And can splitting into many partial panes lower the polytope dimension so everything fits in 2D? Both questions have complete answers.

#sidenote(title: "Two failure modes")[
  A swap graph can fail joint partial displays in two independent ways: the tree `ca, cb, cx, xy` covers every swap yet cannot separate leaves `a` and `b`; the 7-path `0–1–2–3–4–5–6` plus chord `1–5` separates all positions yet no admissible partition executes chord `1–5`.
]

#theorem-box(title: "Jointly Faithful Partial Convex Displays & Minimum Dimension")[
  Call an ordered partition of the $n$ positions into nonempty blocks *admissible* if every pair of positions in consecutive blocks is an edge of $H$.
  1. *Exact characterization:* A finite family of affinely $S_n$-equivariant convex panes exposing every swap in $H$ (with unique edge lifting) and jointly separating all $n!$ states exists _if and only if_ the admissible partitions (i) put every edge of $H$ between consecutive blocks in some partition, and (ii) place every pair of distinct positions in different blocks in some partition. When feasible, at most $|E(H)| + n - 1$ panes suffice. Among trees, *precisely paths and stars* pass.
  2. *The $n - 1$ dimension wall:* On _every_ feasible $n$-position swap graph, the minimum possible dimension of the largest pane is *still $n - 1$*---no matter how many panes are used. (For $n >= 5$, every nontrivial representation of $S_n$ below dimension $n - 1$ kills the alternating group $A_n$; for $n = 4$, the 2D representation on pair-partitions kills $V_4$.) Thus even arbitrarily many 2D affinely equivariant convex panes cannot faithfully display 4-position swaps.
]

#sidenote(title: "Beyond S_n")[
  What if your symmetry group is _not_ $S_n$, or you want a polytope realizing a specified face-duality involution $delta$? Both are _decidable_ over real closed fields.
]

Two companion synthesis procedures generalize this geometry beyond permutations:
- *Arbitrary finite transitive actions:* Given any finite group $G$ acting transitively on a finite state space $X$ with a $G$-invariant move graph, enumerating $G$-invariant quotients and solving real closed field (RCF) quantifier-elimination systems for vertex exposure and edge-functional maximization *decides* existence and synthesizes a jointly faithful family minimizing the largest pane dimension (e.g., $bb(Z)/3$ on $K_3$ recovers the equilateral triangle of dimension 2).
- *Self-antipolar geometric duality:* Given a finite bounded face lattice $L$ and an order-reversing involution $delta$, RCF quantifier elimination decides whether there exists a full-dimensional polytope with $0$ in its interior whose vertices $v_i$ satisfy $v_i dot v_j >= -1$ with equality iff atom $j <= delta(i)$ (for instance, a regular triangle centered at $0$ of squared circumradius $2$ passes, while any $i <= delta(i)$ fails immediately since $v_i dot v_i >= 0 eq.not -1$).

== Working Backwards: Discovering Token Orders from a Move Graph

So far we started with permutations and built polytopes. Now flip the question around: suppose a domain hands you nothing but a *finite connected simple move graph* $G$ of states---no token names, no permutation group, no coordinates. When can you invent a persistent set of $k$ tokens so that each state is a linear ordering of those tokens and _shortest gesture distance_ between any two states equals their adjacent-swap (Kendall tau) distance?

#idea-box(title: "Distance Cuts Reveal the Hidden Tokens")[
  Assign each linear order of $k$ tokens a binary vector with one bit per unordered token pair, recording which token comes first. One adjacent swap flips _exactly one_ comparison bit, so adjacent-swap distance equals Hamming distance. Consequently, a move graph embeds isometrically into adjacent swaps _if and only if_ it is a *partial cube* (an isometric subgraph of a hypercube). Better still, Eppstein's distance-cut test finds all $d$ independent comparison bits directly from the graph without knowing any tokens: for every edge $a b$, partition vertices into those strictly closer to $a$ versus strictly closer to $b$ (rejecting any tie). Allocating two private tokens per cut realizes every distance on at most $2 d$ tokens, and finite search over $k <= 2 d$ finds the exact *minimum* token count.
]

Try it on two tiny controls: a 6-cycle $C_6$ has 3 clean distance cuts and immediately discovers $k = 3$ tokens (the hexagon of $S_3$). A triangle $K_3$ fails the tie test on its very first edge---a 3-state editor where every state reaches every other in one gesture can never represent those moves as single adjacent swaps.

Now scale up from one finite graph to an _infinite regular family_ of state graphs (one slice per input length $n$), promised to admit a faithful adjacent-swap token-order drawing on $n$ handles at _every_ size $n$. Can a designer ask for *one uniform finite-state comparator* (an automaton reading a state word with two marked positions) that draws every slice?

#theorem-box(title: "Uniform Token-Order Renderers Across Growing Families")[
  Under the promise that every length-$n$ slice admits an exact adjacent-swap token-order display:
  - *Per-size computable renderer:* *Always exists* by enumerating injections on the finite length-$n$ slice.
  - *Budgeted / positive finite-state synthesis:* Any candidate finite-state comparator is verifiable across _all_ lengths by automaton emptiness, so positive search finds a smallest comparator on every feasible family, and a fixed state-count budget is decidable.
  - *Existence of ANY uniform finite-state comparator:* *Undecidable ($Sigma^0_1$-complete)*---even when every length slice is a _forest_ drawable with disjoint pairs of neighboring handles.
  
  *Why:* A finite-state comparator induces a regular 2-colouring via permutation sign (parity of inverted handle pairs), because every adjacent swap flips sign. Encoding Turing machine halting into regular 2-colourability of bounded-degree padded forests via odd-length routing paths turns comparator existence into halting.
]

== Grammar-Relative Carrier Discovery and Algebraic Scaling

Discovering tokens from a move graph is a special case of the blank-page problem: _given an opaque finite specification---operations, relations, and equations, with no domain tags and no supplied medium---can an algorithm synthesize a table-free geometric carrier automatically?_ Two sharp barrier theorems prove why discovery must be *grammar- and policy-relative*:

#counterexample-box(title: "Two Barriers Against Unrestricted Carrier Discovery")[
  1. *One-hot mixed-clone collapse:* Clone membership alone never blocks lookup tables. Encoding each element $a in A$ as a basis vector $e_a$ and setting
     $ F_b (x_1, dots, x_k) = max_(f(a_1, dots, a_k) = b) min_i (x_i)_(a_i) $
     realizes _every_ finite algebra and relation with ambient Tier-$sans(A)$ absorption inside an unrestricted mixed clone. Genuine anti-table-cheat discovery therefore restricts programs to *arity-bounded, same-coordinate primitives without source-state indexing*, yielding exact residual-separation criteria, complete finite universal Horn obstructions ($Gamma_A arrow.r.double x_a = x_b$ or $Gamma_A arrow.r.double R(x_t)$), initial quotients $A slash theta_K(A)$, and genuine Pareto non-uniqueness (e.g., a 2-state involution yields incomparable table-free carriers across $[0, 1]$, Euclidean $\{0, 1\}$, and $S_2$ matchings, whereas 2-state NAND is obstructed across every direct product of two-point affine, Euclidean, order, and matching profiles).
  2. *Adian--Rabin total discovery barrier:* Deciding whether an arbitrary finitely presented group admits a faithful finite-strand permutation carrier reduces to group finiteness, hence is *undecidable*.
]

Beyond exhaustive two-point or 31-profile multi-point pool search (which scales exponentially in $|A|$), *structure-driven algebraic carrier discovery* achieves strict compression $0 < d < |A|$ in *polynomial time* up to $|A| = 64$ across four canonical families:

#guide-table(
  columns: (1.35fr, 1.85fr, 1.6fr),
  full: true,
  headers: ("Algebraic Carrier Family", "Polynomial-Time Constructive Discovery", "Sharp Obstruction & Scale"),
  rows: (
    ([*Birkhoff / Dilworth distributive lattices*], [Extract join-irreducibles $J(L)$ and compute exact minimum dimension $d_"min" = "width"(J(L))$ via bipartite matching (`boolean6`, $|A|=64 arrow.r d=6$).], [Closed 5-element $M_3$ and $N_5$ sublattice obstructions; poset dimension $<= 3$ in general is NP-complete.]),
    ([*Scalar matrix-affine quotients*], [Compute universal quotient $U = V slash W$ over $bb(Q)$ and $bb(F)_(2,3,5,7)$ with scalar compression ($d = 1$ over $bb(Q)$, $ceil(log_p n)$ over $bb(F)_p$; $|A|=64 arrow.r d=6$).], [Cyclotomic lower bound $p - 1$ for $p$-cycles; fixed-matrix-affine obstruction for $R_8$ (resolved by 2D nonlinear reflections).]),
    ([*Compressed group actions*], [Polynomial structural subgroup search ($<= 3$ coset orbits) and exact rational reduced permutation modules $G = I + J = X X^T$ in $\{-1, 0, 1\}$ ($S_4$: $|A|=24 arrow.r d=4$).], [Exact prime-power cyclic obstruction $mu(C_(p^k)) = p^k$ (no nontrivial compression below order).]),
    ([*Synthetic prime $P G(2, p)$*], [Planar-ternary-ring coordinatization directly from incidence tables without pool search (Fano, $P G(2,3)$, $P G(2,5)$ with $|A|=31$).], [Exact characteristic obstructions ($det = -2$ for Fano, $det = 3$ for $P G(2,3)$, $p$-step addition cycles for $p >= 5$); general matroids are $exists bb(R)$-complete.]),
  ),
)

#sidenote(title: "Real vs. rational dim")[
  Complete rational squared-distance tables are decidable in polynomial time over $bb(R)$ via exact Schur-complement Gram rank, yet real and rational dimensions split sharply: a unit equilateral triangle embeds in real dimension 2 but requires *rational* dimension 4.
]

#takeaway-box(title: "Choosing a Swap, Token-Order, or Algebraic Carrier")[
  Want one affine-symmetric convex polytope for swaps? Only paths work ($P_n$); partial convex panes rescue stars at affine dimension $n - 1$. Starting from a raw finite move graph? Distance cuts decide exact token-order displays. Starting from an opaque finite algebra or incidence table? Declare an arity-bounded, source-index-free grammar to defeat one-hot cheating, then invoke polynomial-time algebraic discovery (Birkhoff/Dilworth lattices, matrix-affine quotients, compressed group actions, or synthetic $P G(2, p)$) before falling back to pool enumeration---or decompose heterogeneous multi-family subjects using the compositional discovery machinery of Chapter 4.
]
