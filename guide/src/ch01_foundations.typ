#import "theme.typ": *

#part-page(
  "I",
  "Foundations: What Makes a Diagram Truly Diagrammatic?",
  "We begin not with abstract definitions, but with a single concrete permutation, five synchronized ways to draw it, and two deceptively simple questions: when is geometry genuinely doing the mathematics, and how can we tell a good picture from a misleading one?",
  (
    ("Chapter 1", "The Programme and the Five Views of One Permutation"),
    ("Chapter 2", "Visual Proofs and Objective Diagram Quality"),
  ),
)

// =========================================================================
// CHAPTER 1
// =========================================================================
= The Programme and the Five Views of One Permutation

#opening-puzzle(title: "Opening Puzzle · Five Views of One Swap Sequence")[
  Suppose a learner starts with three tokens in order `1 2 3` and applies three adjacent swaps: first swap positions 1 and 2 ($s_1$), then positions 2 and 3 ($s_2$), then positions 1 and 2 again ($s_1$). The final order is `3 2 1`. Look at five interactive panes on screen: a two-line table, a $3 times 3$ permutation matrix, a cycle diagram, a braided three-strand wiring diagram, and a walk around a hexagon. Now suppose the learner applies a braid move, replacing $s_1 s_2 s_1$ with $s_2 s_1 s_2$. Three panes freeze completely; two panes rearrange themselves. *Why?* And if two different systems present the exact same permutation algebra, how can mathematics tell which one is genuinely geometric?
]

== The Founding Vision of Diagrammatic Maximalism

Most mathematical software treats diagrams as an afterthought: symbolic syntax does the real work underneath, and a picture is painted on top as an illustration. *Diagrammatic maximalism* inverts that priority. Its working objective is:

#quote(block: true)[
  *The systematic realization of mathematical structure by geometric and combinatorial structure, with the objective of making mathematical construction, reasoning, and proof directly manipulable.*
]

#sidenote(title: "Four pillars")[
  From the founding conversation (`FirstConvo.md`), the programme rests on four pillars: compositional calculi, proof geometry, geometric presentations of objects & theorems, and synchronized multi-view systems.
]

Crucially, this is an independent mathematical research programme rather than a catalogue of isolated UI tricks. The ultimate aim is to start from an *unambiguous specification* of a mathematical subject---whether given by axioms, a finite model, an operation table, a semialgebraic space, or a list of forbidden patterns---and *derive*, *construct*, or *objectively judge* its diagrammatic representations.

At the same time, the programme treats negative results as first-class discoveries. Knowing *why* no single convex polytope can draw the swaps of a four-position star, or *why* no algorithm can certify four-dimensional pasting under arbitrary cell reuse, does not end the design task---it pinpoints the exact hypothesis that forced the wall and tells the designer which relaxation opens the door.

#guide-figure(
  "../figures/fig02_architecture_map.svg",
  [The architecture of the *Diagrammatic Maximalism* research programme. Every investigation starts from a precise mathematical specification and terminates in a constructive algorithm, a positive-only synthesis procedure, or a sharp impossibility/complexity obstruction.],
  full: true,
  label-name: "fig-arch",
)

== The Five Views of One Permutation: Objects vs. Presentations

Return to our opening puzzle. The *Declarative Dragging* Permutation Lab displays five linked views of the permutation $pi = 321$ (sending $1 mapsto 3, 2 mapsto 2, 3 mapsto 1$) reached by the swap word $s_1 s_2 s_1$. Why did three panes stay motionless during the braid move $s_1 s_2 s_1 arrow.r.long s_2 s_1 s_2$ while two panes changed?

Because there are actually *two different mathematical objects* on the screen! A *swap history* is an ordered word of elementary adjacent moves ($s_1 s_2 s_1$); its *endpoint* is the bijection $pi = e(h)$ obtained by evaluating that word from `1 2 3`. The software stores the history and computes the endpoint from it.

#guide-figure(
  "../figures/fig03_permutation_five_views.svg",
  [Five views of $pi = 321$ and its swap history (`instance-views.md`). Top row: *endpoint views* (two-line table, permutation matrix, cycle diagram) depend solely on the bijection $pi$ and ignore how it was reached. Bottom row: *history views* (braided wiring and the marked walk on the permutohedron hexagon) distinguish $s_1 s_2 s_1$ from $s_2 s_1 s_2$, even though both walks finish at the bottom vertex `321`.],
  full: true,
  label-name: "fig-perm-five",
)

Each of the five views extracts a different structural aspect of its object---and quietly smuggles in different *extra choices*:

- *Two-line notation* reads $pi(i)$ directly, and swapping adjacent output tiles edits two images at once. Yet writing `1 2 3` left-to-right introduces an arbitrary linear order if the underlying set $X$ was unordered.
- *The permutation matrix* places a dot at $(i, pi(i))$. Scanning a row reads $pi(i)$; scanning a column reads $pi^(-1)(j)$; transposing the matrix draws the inverse. Unlike free tiles, dragging one dot into an occupied column forces a compensating move to preserve bijectivity.
- *The cycle diagram* follows iteration $x, pi(x), pi^2(x), dots$, exposing orbit membership and cycle lengths immediately---here `(1 3)(2)`. Unlike the first two views, it needs *no* input ordering at all: ring spacing and where a ring starts carry zero mathematical meaning.
- *The wiring diagram* draws one track per token and a crossing per swap, making the factorization $s_1 s_2 s_1$ directly editable. An *endpoint-only* wiring view simply joins input $i$ directly to output $pi(i)$ without crossings; showing the three-crossing braid requires either remembering the learner's actual history or picking a sorting algorithm and labeling the result as a choice.
- *The permutohedron* gives each ordering $p$ the coordinate vector whose $j$-th entry is the current position $p^(-1)(j)$ of token $j$, and takes the convex hull. For $n = 3$ this yields a regular hexagon whose edges are precisely the adjacent swaps, with both reduced words $s_1 s_2 s_1$ and $s_2 s_1 s_2$ appearing as opposite 3-step walks from `123` to `321`.

#sidenote(title: "Fibre test")[
  A property of histories can be read from an endpoint view *if and only if* it is constant on every fibre $e^(-1)(pi)$. Swap parity passes; swap length fails because appending $s_1 s_1$ adds 2 without moving $pi$.
]

Watch what happens when you drop *bijectivity* and apply the exact same constructions to an arbitrary finite endomap $f: X arrow.r X$, such as $a mapsto b, b mapsto c, c mapsto b$: following successors still works, producing a cycle `(b c)` with an incoming tree tail `a -> b`; the incidence matrix still works, showing two dots in column $b$ and an empty column $a$. What fails is treating the diagram as three permutation tracks---empty columns have no preimages. Testing how a construction mutates when one axiom is dropped is one of the sharpest habits in this entire programme.

And notice a subtle bonus: once you distinguish histories from endpoints, *new mathematical objects* emerge naturally. Fix $pi = 321$ and make each of its reduced swap histories a vertex, connected by an edge whenever a single braid move or disjoint-swap interchange links them. For `321`, those two hexagon walks become the two vertices of a single-edge *proof-of-equivalence* graph---an object the matrix of $pi$ alone can never express.

== Native Composition vs. Disguised Syntax

Now face a foundational puzzle that worried the programme from page one (`FirstConvo.md`). Take the permutation category $bold(P)$, whose morphisms $n arrow.r n$ are permutations in $S_n$. Consider two completely different ways to represent $bold(P)$:

1. *Wire presentation:* Draw $n$ inputs matched by directed wires to $n$ outputs. To compose two diagrams, glue the outputs of the first to the inputs of the second and trace the paths.
2. *Serialized list presentation:* Draw a single labelled path storing the word $sigma(1), dots, sigma(n)$. To compose two lists, read both words, multiply them in a hidden lookup table, and emit a brand-new labelled path.

Both systems present the *exact same mathematical category* $bold(P)$. Therefore, as proved in the founding conversation, *no invariant that depends solely on category equivalence can tell wires apart from serialized lists*. If we want to capture what makes wires genuinely diagrammatic, our test *must* inspect the presentation itself: its incidence graphs, boundary ports, labels, and composition moves.

#idea-box(title: "Separating Gluing from Encoding Without Cheating", ids: ("Q01",))[
  How do you tell native geometric composition from a disguised lookup table *without* peeking at benchmark names or semantics? Look at what happens when you glue two diagrams at their shared boundary: in a wire diagram, every glued interior vertex has *one edge in and one edge out with the exact same label*, so contracting those redundant 1-in/1-out junctions immediately produces the composite. In a serialized list of `1, 2`, gluing two copies of the identity list creates *two* consecutive `1`-then-`2` pairs, and no label-matching 1-in/1-out contraction can ever erase the extra pair!
]

#theorem-box(title: "Structural Separation of Native Composition", ids: ("Q01",))[
  Define a presentation-level predicate accepting a composition operation precisely when the composite diagram is obtained (up to isomorphism) by (1) gluing matching boundary ports, followed by (2) contracting internal 1-in/1-out vertices whose incoming and outgoing edge labels agree. This predicate is completely invariant under bijective renaming of vertices, objects, and labels, and cleanly separates all four benchmarks:
  - *Accepted:* Permutation wire diagrams (all $n$) and native directed port graphs (which need zero contractions).
  - *Rejected:* Serialized permutation lists (uniformly for all $n$, via the non-decreasing count of consecutive `1, 2` edge pairs).
  - *Finite-category multiplication tables:* Accepted *if and only if* the category is discrete (every arrow is an identity), because contracting $f compose "id"_B$ forces the opaque label of $f$ to equal the label of $"id"_B$.
]

== What Passes Between Views: Fibres, Metrics, Actions, and Histories

In `instance-views.md`, the same fibre-and-invariance discipline produces five crisp, immediately usable constructions for everyday mathematical objects.

=== 1. What passes from view $v$ to view $w$?

Suppose $f: A arrow.r B$ relates two object kinds, drawn by views $v$ of $A$ and $w$ of $B$. A purely visual translator $t$ satisfying $t(v(a)) = w(f(a))$ exists *if and only if* $v(a) = v(a')$ always implies $w(f(a)) = w(f(a'))$. On finite tables, grouping rows checks this immediately, and any conflicting pair exposes the exact distinction view $v$ discarded. For a multi-object relation $R$, truth is directly readable from displayed values iff it is constant across all compatible underlying tuples; otherwise an "existential highlight" only certifies that *some* compatible tuple works, not necessarily the actual hidden state.

=== 2. Linear observations and why shears kill canonical lifts

Suppose states live in a finite-dimensional rational vector space $V$, and panes display linear observations $T_i x$. Stacking the matrices into one matrix $T$ solves everything by elementary linear algebra:
- Compatible displayed tuples are precisely $"im" T$, and the left nullspace yields their exact linear consistency equations.
- The menu separates every state iff $T$ has full column rank; testing subsets finds all smallest separating menus.
- Every compatible display $y$ corresponds to the entire affine fibre $x + ker T$.

Can the interface canonically pick *one* state inside a nontrivial fibre $x + ker T$ without making an arbitrary choice? Surprisingly, for every nonzero reading $y eq.not 0$ and every nonzero kernel vector $k in ker T$, *no single lift is invariant under the linear symmetries preserving all observations*. Why? Pick a linear functional $ell$ on $"im" T$ with $ell(y) = 1$. The invertible linear *shear*
$ x mapsto x + ell(T x) k $
fixes every observation $T x$ identically while shifting any chosen lift of $y$ by $k$! For example, observing $(x, y, x+y)$ of a state $(x, y, z)$ leaves $z$ ranging over an entire line: row reduction might conveniently pick $z = 0$, yet the shear $z mapsto z + x$ preserves every reading on screen. Selecting a unique lift always requires extra data---such as a chosen complement or an inner product (giving the orthogonal lift).

=== 3. Metrics vs. cluster hierarchies (dendrograms)

Given a finite metric space, joining points at distance $<= t$ produces a nested hierarchy of connected components---a dendrogram with merge heights. Does the dendrogram lose information?

#counterexample-box(title: "Two Different Metrics, One Identical Dendrogram")[
  Take three points $A, B, C$ with $A B = 2$, $B C = 3$, and $A C$ equal to either $4$ or $5$. Both satisfy the triangle inequality. In *both* spaces, $A$ merges with $B$ at threshold $2$, and $C$ joins them at threshold $3$. Thus the dendrogram cannot tell $A C = 4$ from $A C = 5$. What it *does* recover is the minimax chain distance $min_"chains" max_"steps" d$---which satisfies the ultrametric inequality. Consequently, the height-labelled hierarchy recovers the original metric *if and only if* the input is an *ultrametric*.
]

=== 4. When can an endpoint canonically supply a history?

Suppose an editor stores only the current vertex $v$ of a finite directed move graph rooted at $r$, and we want to synthesize a history $H(v)$ from $r$ to $v$. Two natural promises turn out to have sharp, distinct characterizations:

- *Symmetry-respecting (equivariant) history selection:* For one representative $v$ in each symmetry orbit, compute the stabilizer subgroup fixing $v$ (and $r$), keep only edges individually fixed by that stabilizer, and check whether $v$ is reachable from $r$ along fixed edges. On a symmetric diamond whose two identically labelled branches can be swapped, the tip is fixed while neither branch is---so the unordered pair of histories is intrinsic, not either branch alone.
- *Literal extension along every move* ($H(v) = H(u) dot e$ whenever the user takes edge $e: u arrow.r v$): Holds *if and only if* the reachable graph is a *rooted out-tree* (counting parallel edges separately)! Even labelling the diamond's two branches differently allows equivariant selection, yet the two edges entering the tip still defeat literal extension. To support literal extension on any cyclic or reconvergent graph, the interface must actually save the history.

=== 5. Factorizations and commuting squares straight from tables

Two final finite-table constructions illustrate how much geometry a raw composition or action table already contains:
- *Factorization diagram of one arrow* (`instance-views.md`): Fix an arrow $f: A arrow.r B$ in a finite category. Make every two-stage factorization $(X, h, k)$ with $k h = f$ a node, and every mediating arrow $m: X arrow.r Y$ with $m h = h'$ and $k' m = k$ a directed edge. Even in the tiny two-element idempotent monoid $\{1, e\}$ ($e^2 = e$), the node $(e, e)$ for $e$ has *two distinct self-maps* ($1$ and $e$), which a naive reachability graph merges. The factorization category is invariant under categorical equivalence and complements the probe view (drawing how $f$ acts on incoming arrows $P arrow.r A$).
- *What two commuting actions actually draw* (`instance-views.md`): Given two commands $f, g$ and a state $s$, evaluate $s, f(s), g(s), g(f(s)), f(g(s))$ and merge occurrences iff the table equates them. Two independent bit-flips draw a genuine four-corner square; assigning *both* commands to flip bit 1 still commutes, yet collapses the picture to two states bouncing back and forth; setting a bit to `0` vs. `1` fails commutation and keeps endpoints apart. Right angles, equal edge lengths, and shaded interiors are all *display conventions* added after the algebra.

#takeaway-box(title: "First Principle of Diagrammatic Design", ids: ("Q01",))[
  Before drawing anything, separate the *mathematical object* from its *presentations* and from *extra choices* (orderings, complements, factorizations, layout angles). Use fibre constancy to check what passes between views, stabilizer fixed points to check what is canonical without arbitrary names, and gluing-plus-contraction to verify that geometry is performing the operation rather than disguising a table lookup.
]
