#import "theme.typ": *

// =========================================================================
// CHAPTER 6
// =========================================================================
= Observations, Menus, and Cross-Language Bridges

#opening-puzzle(title: "Opening Puzzle · Two Faithful Views That See Different Worlds")[
  Give a reader two completely faithful views of the same permutation $pi$: View A shows the linear order of positions plus the wiring of $pi$; View B shows the directed cycle diagram of $pi$. Both views contain 100% of the information about $pi$. Yet a reader restricted to first-order visual inspection can count inversions in View A but *cannot* tell whether two points lie in the same cycle---while in View B they see cycles instantly but *cannot* count inversions! When can a finite menu of views cover all required queries, when can you translate between views automatically, and when can finite bridge rules connect *two completely different diagrammatic languages*?
]

== Universal Incidence Carriers, Wire Traces, and Vertex Merges

Before comparing readers, ask what happens when we encode arbitrary finite relational structures into *one fixed combinatorial incidence geometry* (`Q09`).

- *Exact quotients require deduplication (`Q09` round 01):* In ordered ternary incidence, element maps determine tuple maps iff the joint port function is injective. A naive pointwise quotient can create duplicate tuples with identical endpoints (minimal failure size: 5); merging duplicate tuples is the exact reflector recovering the relational coequalizer.
- *One universal incidence carrier (`Q09`):* Representing each $r$-ary tuple of relation $j$ by an oriented polygon boundary with $j + 3$ spacer corners followed by $r$ element-attached ports faithfully encodes *every* finite relational signature while preserving embeddings, nonempty finite products, and coequalizers. Switching to *pattern stencils* (where unlisted patterns permit all fillings) preserves even the empty product (universal terminal object) across all schemas at once!
- *Why rigid Euclidean symmetry cannot be universal (`Q09`):* Can a fixed Euclidean dimension $D$ realize every finite structure's symmetries by ambient rigid motions? *No---it fails already on empty sets!* The symmetric group $S_n$ contains an elementary abelian 2-group $(bb(Z)/2)^(floor(n/2))$ of commuting disjoint transpositions, and commuting orthogonal involutions in $bb(R)^D$ are simultaneously diagonalizable, capping their rank at $D$.
- *Constructive primitive-positive wiring (`Q09`):* Given a finite relational model $A$ and nonempty target relation $S subset.eq A^k$ of $m$ rows, form the direct power $A^m$ with the $k$ columns of $S$ as exposed terminals. By Geiger's theorem, enumerating homomorphisms $A^m arrow.r A$ either yields a tuple outside $S$ (refuting *every* possible wiring) or certifies $A^m$ itself as an exact existential wiring for $S$!

Now suppose a reader inspects a labelled wiring diagram by tracing regular path expressions between vertex groups, and the designer compresses the picture by *merging* some vertices (`Q09`). Look at Panel A of @fig-merge-xor: merging $u$ and $v$ in two disconnected edges $x arrow.r^a u$ and $v arrow.r^b y$ invents the ghost route $a b$ from $x$ to $y$! Subset-pair BFS tracking `(original reachable vertices, displayed reachable blocks)` *decides* whether a vertex merge preserves *every* regular-language endpoint query and outputs a shortest false route on failure. Better still, for a menu of multiple merged panes where the user checks whether the *same word* traces $x arrow.r y$ across all selected panes, product-automaton inclusion computes every inclusion-minimal sufficient pane menu. (Careful: asking each pane separately whether *some* word fits `ab|cd` falsely accepts when Pane 1 invents `ab` and Pane 2 invents `cd`, whereas demanding the *same* word intersects $\{e, a b\} inter \{e, c d\} = \{e\}$ cleanly!)

#guide-figure(
  "../figures/fig10_vertex_merge_and_xor.svg",
  [Panel A: Merging vertices $u$ and $v$ creates the ghost trace $a b$ (`Q09`), caught automatically by subset-pair BFS. Panel B: On the binary plane $bb(F)_2^2$, pinning $a = 1, b = 1$, and $c = a plus.o b = 1$ passes every pairwise check while failing globally; compressing the view to basis $(a, b)$ preserves this 3-pin conflict only if pins on $c$ are kept as explicit linear constraints (`instance-views.md`).],
  full: true,
  label-name: "fig-merge-xor",
)

Panel B of @fig-merge-xor highlights a parallel compression lesson from `instance-views.md`: on a $d$-dimensional binary vector space $bb(F)_2^d$ ($d >= 2$), $d$ basis functionals suffice to separate every state, yet $2^d - 1$ marks are needed to read every nonzero functional directly---and because $"GL"(d, 2)$ acts transitively on nonzero functionals, *no* $d$-mark basis is renaming-invariant (only the full $2^d - 1$ display or the family of bases is intrinsic). Moreover, compressing the binary plane from $(a, b, c)$ to $(a, b)$ destroys the user's ability to pin $(1, 1, 1)$ independently unless a pin on $c$ is retained as the linear constraint $a + b = c$, whose Gaussian elimination directly emits the minimal odd-dependency certificate!

== Readers, Power Cycles, View Menus, and Node Markings

Now return to our opening puzzle of two faithful permutation views. Why do two faithful pictures disagree on what a reader can see? Because *reader power* matters just as much as information content!

#theorem-box(title: "View Expressiveness, Power Cycles, and Minimal Word Menus", ids: ("Q10", "Q11"))[
  1. *Faithful views can be FO-incomparable (`Q11`):* On finite permutations, `(order + wiring)` defines inversions (which fails cycle-view invariance), while `(cycle view)` defines same-cycle membership $E_1$ (which on cyclic advance by 2 defines odd cardinality, impossible in FO from order + wiring).
  2. *Exact lattice of power-cycle views (`Q10`):* Let $E_m (x, y)$ mean "$x, y$ lie in the same cycle of $sigma^m$." From a nonempty finite menu $\{E_k : k in K\}$ (plus order and wiring), $E_m$ is FO-definable *if and only if* *$m divides "lcm"(K)$*! (For instance, $E_2$ and $E_3$ jointly unlock $E_6$!) Infinite menus are classified by the lattice of *supernatural numbers* plus one bottom element for $K = emptyset$. Even allowing *arbitrary* finitely many fixed-arity MSO predicates plus FO interpretations still cannot FO-generate all $E_p$ (proved by Büchi DFA periodicity and Ehrenfeucht--Fraïssé block games). Yet upgrading the reader to regular wire tracing $(s^m)^*$ (`Q09`) recovers *every* $E_m$ from a single edge diagram!
  3. *Minimal sufficient word-view menus (`Q11` round 02):* Given any finite menu of unary and binary *MSO-defined views* on ordered finite words and any finite list of tasks, a *terminating algorithm* computes *all* inclusion-minimal sufficient subsets and compiles explicit FO defining formulas! (*Proof idea:* Left-to-right cut profiles of binary MSO relations can merge only boundedly many times, encoding binary relations into unary rank-drop annotations so decidable FO-separation of regular languages settles coverage.)
  4. *Closure lattice, not powerset adjunction (`Q11`):* FO definability forms a computable closure lattice, yet the raw task-set map has *no* right adjoint on powersets because two views can unlock a joint query neither sees alone (two bit views unlocking XOR).
]

What if, instead of choosing from existing views, you want to *enrich* a regular tree display by adding $k$ unary node marks (defined in MSO on the source tree) so a first-order reader can suddenly answer target MSO queries?

#theorem-box(title: "Unary Tree Markings Are Σ⁰₁-Complete", ids: ("Q30",))[
  For regular finite ordered trees with MSO-defined visible and target relations (`Q30`):
  - *Round 01 (Fixed budget & minimization):* Feasibility at every fixed budget $k$ is *$Sigma^0_1$-complete (r.e.-complete)*---even when handed a working $(k+1)$-mark solution! Minimization is uncomputable.
  - *Round 02 (Any finite number of marks):* Even deciding whether *any* finite palette of unary marks exists is *$Sigma^0_1$-complete*, already for a single binary target on rank-$<= 3$ trees---with a sharp *2-marks-or-impossible* dichotomy! (In the negative branch, cyclic rotation of 3 identical-FO-type subtrees defeats *even non-uniform* finite palettes.)
  - *Positive pockets:* Unbounded enumeration synthesizes marks on every feasible input; fixing *both* mark budget $k$ and FO quantifier rank $q$ makes feasibility and exact minimization *completely decidable* via tree automata! And Hanf locality gives explicit manual obstructions (strict ancestor on successor paths fails every finite palette).
]

== Streaming Translation vs. Two-Way Word Translation

Suppose View 1 ($f$) mathematically determines View 2 ($g$) on a regular domain $L$, meaning $f(u) = f(v) arrow.r.double g(u) = g(v)$. Can a compiler automatically synthesize a finite-state translator $h$ with $h(f(u)) = g(u)$? The answer depends dramatically on whether the views are *one-way* or *two-way*!

- *One-way rational views (`streaming-and-locality.md`):*
  - *Rational translator:* *Always exists and is constructive!* Simply invert the one-way rational graph of $f|_L$ and compose with $g|_L$.
  - *Deterministic streaming (subsequential) translator:* *Decidable and constructive* via Choffrut's twinning criterion and Mohri determinization! (Control: $f(t_i a^n) = a^n t_i$, $g(t_i a^n) = i^n$ has a rational translator but no subsequential one because a deterministic machine must wait unboundedly to see the trailing tag $t_i$.)
  - *Bounded input/output length lag:* *Decidable* by weighting subsequential transitions by $1 - |"output"|$ and checking that every productive cycle has total weight $0$.
- *Two-way deterministic word views (`Q22`):*
  - Once views may scan back and forth (2DFTs, allowing reordering or duplication), deciding whether a regular 2DFT translator $h$ exists is *undecidable*---*even when $g$ outputs a single bit!* (*Proof idea:* A 1-bit translator is a regular separator between $E = f(L inter g^(-1)(0))$ and $O = f(L inter g^(-1)(1))$. Encoding valid even vs. odd transitions of a 2-counter machine padded by $m$ vs. $2m$ symbols guarantees $E inter O = emptyset$ always, while a regular separator exists iff the machine halts!)

== Independent Pane Labels and Cross-Language Bridge Kits

Finally, consider a judgment $R(d, e)$ connecting *two different diagrammatic languages* sitting side by side in separate panes (`domain-problems/README.md`). Two crisp questions arise: (1) Can each pane compute a small *independent* summary label so a lookup table decides $R(d, e)$? (2) Can every valid pair $(d, e)$ be proved compositionally from a *finite kit of primitive bridge axioms*?

#sidenote(title: "Feedback caution")[
  In `bridge-operations.md`, closing a judgment under serial *and* parallel composition does *not* make feedback/port-sharing sound! Pairing the identity on 1 element with a transposition on 2 elements preserves serial and tensor validity, yet looping input to output produces `true` vs. `false`.
]

=== 1. Independent finite pane labels (`independent-word-labels.md`, `Q36`)

- *Total synchronous specification on $X times Y$ (`independent-word-labels.md`):* *Completely decidable with simultaneous minimum vocabularies!* Row-equivalence ($forall y,\, R(x,y) = R(x',y)$) and column-equivalence are automatic relations; testing finiteness of their length-lex representatives decides feasibility (e.g., length-parity needs 2 labels per side; equality on $\{0, 1\}^*$ needs infinitely many) and builds regular label automata plus the exact lookup table.
- *Partial specification---compatible pairs only (`Q36`):* Given disjoint positive $P$ and negative $N$ (with unspecified "don't care" pairs), independent finite regular labels exist iff $P$ and $N$ are recognizably separable. Fixed budget $k >= 2$ is r.e.-complete (`independent-word-labels.md`), and #qid("Q36") proves *unrestricted finite existence is also $Sigma^0_1$-complete*---already for binary words with $P =$ diagonal and $N =$ symmetric length-preserving automatic edges (via wait-padded synchronization of machine history graphs)! Positive search still succeeds on every feasible input, and disjoint left projections $pi_1 (P) inter pi_1 (N) = emptyset$ immediately yield a 1-bit left label.

=== 2. Finite cross-language bridge kits (`bridge-operations.md`, `independent-word-labels.md`, `Q37`)

When can a compositional cross-sort relation $R$ be built from finitely many primitive bridge rules? Four sharp regimes emerge:

#guide-table(
  columns: (1.55fr, 1.05fr, 2.2fr),
  full: true,
  headers: ("Cross-Language Bridge Regime", "Status", "Result & Exact Mechanism"),
  rows: (
    ([Bijective sortwise relabelling (`bridge-operations.md`)], pill-yes(label: "Sound & Complete"), [Preserves serial, parallel, port-sharing, and hiding automatically; pairing generators and single-sort rules derives the entire translation graph.]),
    ([Additive multiset judgments (`independent-word-labels.md`)], pill-yes(label: "Decidable"), [For Presburger $S$ closed under addition ($0 in S$), indecomposable atoms are Presburger-definable; finite kit exists iff atoms have a uniform coordinate bound (decidable, with greedy proof synthesis).]),
    ([Reversible asynchronous bridges (`bridge-operations.md`)], pill-yes(label: "Always Finite!"), [If an asynchronous automaton recognizes a *subgroup* of a product of two groups (inverses allowed), constructive Anisimov--Seifert telescoping extracts a finite bridge kit even for infinite groups and unequal step sizes!]),
    ([One-way asynchronous bridges with commuting streams #qid("Q37")], pill-no(label: "Π⁰₁-hard"), [Not even positively semi-decidable! A fixed 25-piece kit + 4-state PCP excursion automaton generates everything iff PCP has *no* match; a match creates infinitely many padded mandatory atoms. Individual pair validity stays decidable.]),
    ([Synchronous free-word submonoids #qid("Q35")], pill-open(label: "Open Frontier"), [Positive search & fixed kit size $k$ are decidable, yet general finite-kit recognition without a bound remains open (see Chapter 10).]),
  ),
)

#takeaway-box(title: "Matching Reader Power to Interface Promises", ids: ("Q09", "Q10", "Q11", "Q22", "Q30", "Q36", "Q37"))[
  Always declare the *reader* alongside the diagram. Fixed-position word menus (`Q11`), total independent pane summaries, one-way streaming translators, vertex-merge trace checks (`Q09`), additive bridges, and reversible asynchronous bridges all admit complete synthesis. Adding "don't care" pairs (`Q36`), arbitrary node-mark enrichment (`Q30`), two-way word re-encoding (`Q22`), or one-way asynchronous commuting streams (`Q37`) pushes recognition across the undecidability boundary.
]
