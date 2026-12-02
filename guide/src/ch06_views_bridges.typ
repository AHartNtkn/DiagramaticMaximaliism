#import "theme.typ": *

// =========================================================================
// CHAPTER 6
// =========================================================================
= Observations, Menus, and Cross-Language Bridges

#opening-puzzle(title: "Opening Puzzle · Two Faithful Views That See Different Worlds")[
  Give a reader two completely faithful views of the same permutation $pi$: View A shows the linear order of positions plus the wiring of $pi$; View B shows the directed cycle diagram of $pi$. Both views contain 100% of the information about $pi$. Yet a reader restricted to first-order visual inspection can count inversions in View A but _cannot_ tell whether two points lie in the same cycle---while in View B they see cycles instantly but _cannot_ count inversions. When can a finite menu of views cover all required queries, when can you translate between views automatically, and when can finite bridge rules connect _two completely different diagrammatic languages_?
]

== Universal Incidence Carriers, Wire Traces, and Vertex Merges

Before comparing readers, ask what happens when we encode arbitrary finite relational structures into _one fixed combinatorial incidence geometry_.

- *Exact quotients require deduplication:* In ordered ternary incidence, element maps determine tuple maps iff the joint port function is injective. A naive pointwise quotient can create duplicate tuples with identical endpoints (minimal failure size: 5); merging duplicate tuples is the exact reflector recovering the relational coequalizer.
- *One universal incidence carrier:* Representing each $r$-ary tuple of relation $j$ by an oriented polygon boundary with $j + 3$ spacer corners followed by $r$ element-attached ports faithfully encodes _every_ finite relational signature while preserving embeddings, nonempty finite products, and coequalizers. Switching to _pattern stencils_ (where unlisted patterns permit all fillings) preserves even the empty product (universal terminal object) across all schemas at once.
- *Why rigid Euclidean symmetry cannot be universal:* Can a fixed Euclidean dimension $D$ realize every finite structure's symmetries by ambient rigid motions? *No---it fails already on empty sets.* The symmetric group $S_n$ contains an elementary abelian 2-group $(bb(Z)/2)^(floor(n/2))$ of commuting disjoint transpositions, and commuting orthogonal involutions in $bb(R)^D$ are simultaneously diagonalizable, capping their rank at $D$.
- *Constructive primitive-positive wiring:* Given a finite relational model $A$ and nonempty target relation $S subset.eq A^k$ of $m$ rows, form the direct power $A^m$ with the $k$ columns of $S$ as exposed terminals. By Geiger's theorem, enumerating homomorphisms $A^m arrow.r A$ either yields a tuple outside $S$ (refuting _every_ possible wiring) or certifies $A^m$ itself as an exact existential wiring for $S$.

Now suppose a reader inspects a labelled wiring diagram by tracing regular path expressions between vertex groups, and the designer compresses the picture by _merging_ some vertices. Look at Panel A of @fig-merge-xor: merging $u$ and $v$ in two disconnected edges $x arrow.r^a u$ and $v arrow.r^b y$ invents the ghost route $a b$ from $x$ to $y$. Subset-pair BFS tracking `(original reachable vertices, displayed reachable blocks)` *decides* whether a vertex merge preserves _every_ regular-language endpoint query and outputs a shortest false route on failure. Better still, for a menu of multiple merged panes where the user checks whether the _same word_ traces $x arrow.r y$ across all selected panes, product-automaton inclusion computes every inclusion-minimal sufficient pane menu. (Caution: asking each pane separately whether _some_ word fits `ab|cd` falsely accepts when Pane 1 invents `ab` and Pane 2 invents `cd`, whereas demanding the _same_ word intersects $\{e, a b\} inter \{e, c d\} = \{e\}$ cleanly.)

#guide-figure(
  "../figures/fig10_vertex_merge_and_xor.svg",
  [Panel A: Merging vertices $u$ and $v$ creates the ghost trace $a b$, caught automatically by subset-pair BFS. Panel B: On the binary plane $bb(F)_2^2$, pinning $a = 1, b = 1$, and $c = a plus.o b = 1$ passes every pairwise check while failing globally; compressing the view to basis $(a, b)$ preserves this 3-pin conflict only if pins on $c$ are kept as explicit linear constraints.],
  full: true,
  label-name: "fig-merge-xor",
)

Panel B of @fig-merge-xor highlights a parallel compression lesson: on a $d$-dimensional binary vector space $bb(F)_2^d$ ($d >= 2$), $d$ basis functionals suffice to separate every state, yet $2^d - 1$ marks are needed to read every nonzero functional directly---and because $"GL"(d, 2)$ acts transitively on nonzero functionals, _no_ $d$-mark basis is renaming-invariant (only the full $2^d - 1$ display or the family of bases is intrinsic). Moreover, compressing the binary plane from $(a, b, c)$ to $(a, b)$ destroys the user's ability to pin $(1, 1, 1)$ independently unless a pin on $c$ is retained as the linear constraint $a + b = c$, whose Gaussian elimination directly emits the minimal odd-dependency certificate.

== Readers, Power Cycles, View Menus, and Node Markings

Now return to our opening puzzle of two faithful permutation views. Why do two faithful pictures disagree on what a reader can see? Because *reader power* matters just as much as information content.

#theorem-box(title: "View Expressiveness, Power Cycles, and Minimal Word Menus")[
  1. *Faithful views can be FO-incomparable:* On finite permutations, `(order + wiring)` defines inversions (which fails cycle-view invariance), while `(cycle view)` defines same-cycle membership $E_1$ (which on cyclic advance by 2 defines odd cardinality, impossible in FO from order + wiring).
  2. *Exact lattice of power-cycle views:* Let $E_m (x, y)$ mean "$x, y$ lie in the same cycle of $sigma^m$." From a nonempty finite menu $\{E_k : k in K\}$ (plus order and wiring), $E_m$ is FO-definable _if and only if_ *$m divides "lcm"(K)$*. (For instance, $E_2$ and $E_3$ jointly unlock $E_6$.) Infinite menus are classified by the lattice of *supernatural numbers* plus one bottom element for $K = emptyset$. Even allowing _arbitrary_ finitely many fixed-arity MSO predicates plus FO interpretations still cannot FO-generate all $E_p$ (proved by Büchi DFA periodicity and Ehrenfeucht--Fraïssé block games). Yet upgrading the reader to regular wire tracing $(s^m)^*$ recovers _every_ $E_m$ from a single edge diagram.
  3. *Minimal sufficient word-view menus:* Given any finite menu of unary and binary *MSO-defined views* on ordered finite words and any finite list of tasks, a *terminating algorithm* computes _all_ inclusion-minimal sufficient subsets and compiles explicit FO defining formulas. (*Proof idea:* Left-to-right cut profiles of binary MSO relations can merge only boundedly many times, encoding binary relations into unary rank-drop annotations so decidable FO-separation of regular languages settles coverage.)
  4. *Closure lattice, not powerset adjunction:* FO definability forms a computable closure lattice, yet the raw task-set map has _no_ right adjoint on powersets because two views can unlock a joint query neither sees alone (two bit views unlocking XOR).
]

What if, instead of choosing from existing views, you want to _enrich_ a regular tree display by adding $k$ unary node marks (defined in MSO on the source tree) so a first-order reader can suddenly answer target MSO queries?

#theorem-box(title: "Unary Tree Markings Are Σ⁰₁-Complete")[
  For regular finite ordered trees with MSO-defined visible and target relations:
  - *Fixed budget & minimization:* Feasibility at every fixed budget $k$ is *$Sigma^0_1$-complete (r.e.-complete)*---even when handed a working $(k+1)$-mark solution. Minimization is uncomputable.
  - *Any finite number of marks:* Even deciding whether _any_ finite palette of unary marks exists is *$Sigma^0_1$-complete*, already for a single binary target on rank-$<= 3$ trees---with a sharp *2-marks-or-impossible* dichotomy. (In the negative branch, cyclic rotation of 3 identical-FO-type subtrees defeats _even non-uniform_ finite palettes.)
  - *Positive pockets:* Unbounded enumeration synthesizes marks on every feasible input; fixing _both_ mark budget $k$ and FO quantifier rank $q$ makes feasibility and exact minimization *completely decidable* via tree automata. Hanf locality also gives explicit manual obstructions (strict ancestor on successor paths fails every finite palette).
]

== Streaming Translation vs. Two-Way Word Translation

Suppose View 1 ($f$) mathematically determines View 2 ($g$) on a regular domain $L$, meaning $f(u) = f(v) arrow.r.double g(u) = g(v)$. Can a compiler automatically synthesize a finite-state translator $h$ with $h(f(u)) = g(u)$? The answer depends dramatically on whether the views are _one-way_ or _two-way_.

- *One-way rational views:*
  - *Rational translator:* *Always exists and is constructive.* Simply invert the one-way rational graph of $f|_L$ and compose with $g|_L$.
  - *Deterministic streaming (subsequential) translator:* *Decidable and constructive* via Choffrut's twinning criterion and Mohri determinization. (Control: $f(t_i a^n) = a^n t_i$, $g(t_i a^n) = i^n$ has a rational translator but no subsequential one because a deterministic machine must wait unboundedly to see the trailing tag $t_i$.)
  - *Bounded input/output length lag:* *Decidable* by weighting subsequential transitions by $1 - |"output"|$ and checking that every productive cycle has total weight $0$.
- *Two-way deterministic word views:*
  - Once views may scan back and forth (2DFTs, allowing reordering or duplication), deciding whether a regular 2DFT translator $h$ exists is *undecidable*---_even when $g$ outputs a single bit._ (*Proof idea:* A 1-bit translator is a regular separator between $E = f(L inter g^(-1)(0))$ and $O = f(L inter g^(-1)(1))$. Encoding valid even vs. odd transitions of a 2-counter machine padded by $m$ vs. $2m$ symbols guarantees $E inter O = emptyset$ always, while a regular separator exists iff the machine halts.)

== Independent Pane Labels and Cross-Language Bridge Kits

Finally, consider a judgment $R(d, e)$ connecting _two different diagrammatic languages_ sitting side by side in separate panes. Two crisp questions arise: (1) Can each pane compute a small _independent_ summary label so a lookup table decides $R(d, e)$? (2) Can every valid pair $(d, e)$ be proved compositionally from a _finite kit of primitive bridge axioms_?

#sidenote(title: "Feedback caution")[
  Closing a cross-language judgment under serial _and_ parallel composition does _not_ make feedback or port-sharing sound. Pairing the identity on 1 element with a transposition on 2 elements preserves serial and tensor validity, yet looping input to output produces `true` vs. `false`.
]

=== 1. Independent finite pane labels

- *Total synchronous specification on $X times Y$:* *Completely decidable with simultaneous minimum vocabularies.* Row-equivalence ($forall y,\, R(x,y) = R(x',y)$) and column-equivalence are automatic relations; testing finiteness of their length-lex representatives decides feasibility (e.g., length-parity needs 2 labels per side; equality on $\{0, 1\}^*$ needs infinitely many) and builds regular label automata plus the exact lookup table.
- *Partial specification---compatible pairs only:* Given disjoint positive $P$ and negative $N$ (with unspecified "don't care" pairs), independent finite regular labels exist iff $P$ and $N$ are recognizably separable. Both fixed budget $k >= 2$ and *unrestricted finite existence are $Sigma^0_1$-complete*---already for binary words with $P =$ diagonal and $N =$ symmetric length-preserving automatic edges (via wait-padded synchronization of machine history graphs). Positive search still succeeds on every feasible input, and disjoint left projections $pi_1 (P) inter pi_1 (N) = emptyset$ immediately yield a 1-bit left label.

=== 2. Finite cross-language bridge kits

When can a compositional cross-sort relation $R$ be built from finitely many primitive bridge rules? Five sharp regimes emerge:

#guide-table(
  columns: (1.55fr, 1.05fr, 2.2fr),
  full: true,
  headers: ("Cross-Language Bridge Regime", "Status", "Result & Exact Mechanism"),
  rows: (
    ([Bijective sortwise relabelling], pill-yes(label: "Sound & Complete"), [Preserves serial, parallel, port-sharing, and hiding automatically; pairing generators and single-sort rules derives the entire translation graph.]),
    ([Additive multiset judgments], pill-yes(label: "Decidable"), [For Presburger $S$ closed under addition ($0 in S$), indecomposable atoms are Presburger-definable; finite kit exists iff atoms have a uniform coordinate bound (decidable, with greedy proof synthesis).]),
    ([Reversible asynchronous bridges], pill-yes(label: "Always Finite"), [If an asynchronous automaton recognizes a _subgroup_ of a product of two groups (inverses allowed), constructive Anisimov--Seifert telescoping extracts a finite bridge kit even for infinite groups and unequal step sizes.]),
    ([One-way asynchronous bridges with commuting streams], pill-no(label: "Π⁰₁-hard"), [Not even positively semi-decidable. A fixed 25-piece kit + 4-state PCP excursion automaton generates everything iff PCP has _no_ match; a match creates infinitely many padded mandatory atoms. Individual pair validity stays decidable.]),
    ([Synchronous free-word submonoids], pill-open(label: "Open Problem"), [Search returns the unique minimal kit on every finitely generated input, and each specified size bound is decidable. Deciding whether *some* finite kit exists for an arbitrary promised relation is open.]),
  ),
)

#takeaway-box(title: "Matching Reader Power to Interface Promises")[
  Always declare the *reader* alongside the diagram. Fixed-position word menus, total independent pane summaries, one-way streaming translators, vertex-merge trace checks, additive bridges, and reversible asynchronous bridges all admit complete synthesis. Adding "don't care" pairs, arbitrary node-mark enrichment, two-way word re-encoding, or one-way asynchronous commuting streams pushes recognition across the undecidability boundary.
]
