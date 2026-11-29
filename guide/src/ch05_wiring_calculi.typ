#import "theme.typ": *

#part-page(
  "III",
  "Compositional Calculi, Wiring Media, and Cross-Language Bridges",
  "String diagrams are the workhorse of compositional mathematics, yet bare wires, bends, sharing, and junctions obey very different algebraic laws. Here we see how a toolkit can automatically discover all four exact wiring media---and trace the sharp cliff where macros, gluing, and multi-pane views turn undecidable.",
  (
    ("Chapter 5", "Discovering the Right Wiring Medium"),
    ("Chapter 6", "Observations, Menus, and Cross-Language Bridges"),
  ),
)

// =========================================================================
// CHAPTER 5
// =========================================================================
= Discovering the Right Wiring Medium

#opening-puzzle(title: "Opening Puzzle · Four Flavors of Wire, One Hidden Equation")[
  You are handed a finite process calculus---typed generators, serial and parallel composition, finite defining equations, and a working program that decides whether any two process expressions are equal. You do _not_ know whether its equations are secretly just bare acyclic string diagrams, or whether wires can bend backward in cups and caps, or split and copy like functional dataflow, or fuse at Frobenius junctions while discarding detached closed loops. Can an algorithm test _all four_ visual media automatically and construct the boxes and bidirectional translations? And what happens the moment you allow _multiple_ partial panes or opaque user-defined _macro boxes_?
]

== The Four Exact Wiring Media: All Four Are Decidable

One of the cleanest results in diagrammatic theory is that *all four canonical single-medium discovery problems are completely decidable and constructive* when given a finite symmetric monoidal presentation with an equality decider. A compiler can simply run all four recognizers in parallel.

#guide-figure(
  "../figures/fig07_wiring_media_spectrum.svg",
  [The four exact structural wiring media all admit terminating recognition and exact bidirectional synthesis from a presentation with an equality oracle. Just beyond a single exact free medium lies a sharp undecidability cliff.],
  full: true,
  label-name: "fig-wiring-spectrum",
)

=== 1. Bare acyclic wiring

Suppose equality should be pure graph isomorphism of acyclic port-matched boxes on the given wire sorts. How can an algorithm recover unknown boxes without guessing infinitely many translations?

#idea-box(title: "Box Counts as a Linear Quotient")[
  In a free symmetric monoidal category, box counts _add_ under both serial and parallel composition. Form the rational vector space on the source generators modulo the differences of generator counts across all defining equations. Inverse translations induce inverse linear maps, so the dimension of this quotient equals the exact number of target boxes. Picking a basis of generators fixes the exact nonnegative integer box counts of every source generator; since every bare box preimage exposes all its ports with zero net through-wire excess, only finitely many typed acyclic matchings exist to check via graph isomorphism and the equality oracle.
]

This immediately accepts redundant composite names (expanding them into primitives) and commuting scalars (identical disconnected graphs), while cleanly rejecting an idempotent $e compose e = e$ (zero count class, yet $e eq.not "id"$) or a swap equated to identity.

=== 2. Compact closed bends and closed wires

Add wire duality (an involution on sorts---enumerate all finitely many involutions if none is supplied) with cups, caps, and observable vertex-free circles. By box-count additivity, cups and caps must be _box-free_ and _circle-free_. Once a forward linear basis fixes box counts and circle counts per duality orbit, how do we test whether the source can actually build a bare cup? Every intermediate boundary pairs live ends, and applying a generator with $p$ input caps avoids closing a circle iff the joins form a _forest_ (achievable with $p + 1$ live pairs). That reduces cup and cap synthesis to exact *one-counter reachability*. Redundant bends pass; any theory erasing detached circles fails strict compact closedness because it collapses distinct target scalars.

=== 3. Free cartesian sharing and deletion

Now allow copying $Delta: X arrow.r X times X$ and deletion $!: X arrow.r 1$, where two diagrams are equal iff their unfolded output trees match. Here box counts _stop_ being additive because copying doubles boxes and deletion erases them. Recognition overcomes this with a three-step engine:
1. *Structural maps via Petri nets:* Wire counts reduce deletion existence to finite Petri-net reachability; tracking wires still denoting an input variable yields a second Petri net that constructs the diagonal $Delta$ (verified against comonoid and naturality laws).
2. *Bounding the basis:* Following projections to the root primitive bounds the finite list of candidate primitives.
3. *Exact unfolded sizes via Gröbner bases:* Interpreting each candidate primitive by $1 + sum "args"$ imposes polynomial constraints whose ideal reduction reveals the exact unfolded node count of every source output, reducing synthesis to finite tree search.

Even better: if your subject is specified by *finite tables of total operations* (no equational presentation or finite-basis promise at all), free cartesian term geometry can be synthesized _directly_: local finiteness forces the target sort-dependency graph to be _acyclic_ (a cycle would breed arbitrarily deep terms), bounding term depth, and just *two variables per sort* suffice to test injectivity across _every_ boundary. On two distinct 2-element sorts, a bijection freely generates a unary box; on _one_ 2-element sort, a swap satisfies $f^2 = "id"$, so no acyclic free term signature realizes it.

=== 4. Frobenius junctions---strict and with arbitrary scalar laws

Hypergraph (Frobenius) diagrams allow wires to branch and merge freely ($mu, eta, delta, epsilon$). Under _strict_ hypergraph equality, every detached vertex remains observable. Recognition combines Hilbert-basis nonnegative box gradings with a *six-condition finite test* on box-free, detached-free generators $(m, n, v)$ (inputs, outputs, vertices): nonempty creation, nonempty deletion, surjective output/input maps with repeats, $gcd(\{n - m\}) = 1$, and _one common_ nonnegative combination with both $sum (m - v) > 0$ and $sum (n - v) > 0$ (whose positive surpluses recycle newly created vertices without forming detached cycles).

What if the source _erases_ detached vertices (like the 2-element relational equality model), or counts them mod 2 (parity), or treats them as an infinite group of scalar units? First, once translations are proposed, stripping detached vertices and checking collected scalar pairs _as pure scalars_ decides scalar laws (caution: never cancel a context blindly---$p times.o s = p$ fails to imply $s = 1$ when $p = 0$ and $s = 2$ in 2D vector spaces). Even better, *simultaneous discovery* of boxes, junctions, and _any_ finite commutative scalar presentation is completely decidable: Presburger equality tests whether the induced scalar monoid splits off cleanly, and for infinite unit groups a *closed-cone test* (verified via shifted periodic copies) catches subtle "half-cone" obstructions where attainable scalars fill only $bb(N) subset bb(Z)$.

#sidenote(title: "Fast rejection rule")[
  If every box-free source generator only pairs ports in blocks of size $<= 2$, gluing never forms a 3-legged component---instantly ruling out Frobenius junctions under _any_ scalar law. Conversely, once cups and caps lift, _one_ 3-legged junction generates all four of $mu, eta, delta, epsilon$.
]

== The Sharp Cliff: Macros, Gluing, Factorization, and Multi-Pane Quotients

Step just one inch beyond recognizing a single exact free medium, and a cluster of sharp undecidability walls rises up. Understanding _exactly_ where these walls sit prevents chasing impossible automation.

=== 1. Changing primitives, factoring theories, and encapsulating macro boxes

Suppose you want copying and discarding to become explicit visual wires (a _linear-regular_ presentation where every variable occurs once on each side).
- *Keep the displayed boxes fixed:* *Decidable and constructive.* For each equation, verify variable occurrence counts match, give left occurrences fresh distinct variable names, and use the equality decider to check whether some name-respecting bijection to the right occurrences still holds.
- *Allow replacing primitive symbols:* *Undecidable*---_even when an effective term-equality decider is supplied._ (Encoded from Post correspondence via $H(x, x) = F(A(x))$: a PCP match supplies an inverse $r$ of $A$ letting $F(x) := H(r(x), r(x))$, whereas without a match weight invariance traps $F$ inside ground terms.)
- *Factoring theories into modules:* Finite _aperiodic_ action theories factor uniquely (because $x y = 1 arrow.r.double x = y = 1$ forces projections to commute across decompositions). Yet deciding whether an arbitrary finitely presented action theory (or unary PROP) splits properly into two nontrivial factors is *undecidable* (via $bb(Z) times G$ and Rabin group triviality: $bb(Z)$ is indecomposable, while $G eq.not 1$ splits).
- *Opaque macro boxes:* Adding a single derived macro box can shatter finite equational completeness even when pairwise equality remains decidable.

#counterexample-box(title: "The Three-Box Macro Trap in a Free Group")[
  Let a wire carry two reduced words in the free group on $x, t$. Give the learner box `X` appending $(x, x)$, box `T` appending $(t, t)$, and their inverses. Ordinary inverse cancellation is a complete finite rulebook. Now add _one_ extra macro box `U` appending $(t, 1)$ (and $U^(-1)$). You can still decide any _individual_ box equation simply by expanding both tracks. Yet the generated subgroup is the Mihailova fibre product over $bb(Z)$, which has _infinitely generated second homology_---proving *no finite set of unconditional box-level equations* on those six opaque names can ever derive all true equalities. More generally, deciding whether an opaque macro menu admits a finite complete rulebook, or whether finite pulling laws present a unique ordered PROP composite, or whether a finite total-function algebra admits a finite complete wiring calculus (via McKenzie--Tarski), are all *undecidable*.
]

Even comparing _shortest proof sizes_ across two complete local tree-proof calculi for the exact same judgments is *undecidable* (already between uniform linear ratio and $2^n$ exponential blowup), whereas local inverse wiring translations distort derivation length by at most a bounded linear factor, and shared DAGs beat unshared trees exponentially ($n$ boxes vs. $2^n - 1$ for $t_(n+1) = f(t_n, t_n)$).

=== 2. Gluing calculi over an interface

Sometimes mixed interface equations produce clean canonical forms: for commutative monoids with $a x = b x$ ($a > b >= 1$), separating copies from sums and reducing $a$ parallel wires to $b$ yields unique reduced coefficient matrices in $\{0, dots, a-1\}$. Group-labelled norm equations likewise normalize finitely, and deciding whether a weight-preserving congruence admits a _symmetry-respecting (equivariant)_ canonical representative is *decidable* via Presburger arithmetic---which proves that _only the trivial group_ admits an equivariant section for the norm quotient.

Yet asking the general assembly question---"If I glue two convergent monoid calculi along a shared interface monoid, do both pieces embed faithfully in the pushout?"---hits a hard wall:

#theorem-box(title: "Undecidability of Faithful Gluing")[
  Deciding whether two component monoids embed faithfully into their amalgamated pushout is *undecidable (not even semidecidable for faithfulness)*---even when _both_ component monoids and their shared interface are *finite* (via Jackson's weak amalgam embedding theorem for finite semigroups). Only _collapse_ is semi-decidable by enumerating pushout derivations.
]

=== 3. One wire alphabet for several relational models

Suppose several finite relational models jointly define equality of acyclic port wirings. Can _one_ finite wire alphabet capture all their equations simultaneously?

#theorem-box(title: "Single-Alphabet Realizability vs. Shared Variables")[
  - *Exact 5-diagram criterion:* One faithful finite model exists _if and only if_ tensoring with any diagram $p$ either preserves _every_ joint distinction or erases _every_ joint distinction. Failure always has a checkable 5-diagram witness ($p times.o a = p times.o b$ yet $p times.o c eq.not p times.o d$), and success is bounded by the product of input alphabet sizes $product d_i$.
  - *Acyclic port wiring:* Both existence ($Pi^0_1$-complete, already for two models of arity $<= 2 arrow.r 2$) and exact alphabet minimization (even deciding $d$ vs. $d + 1$ when handed a faithful $(d+1)$-alphabet model) are *undecidable*. (Positive decidable pockets: input-total tables, singleton alphabets, and unary/scalar generators.)
  - *Primitive-positive diagrams (with native variable sharing & hiding):* Both existence and *exact minimum alphabet synthesis become completely decidable*. Diagonalization bounds free variables ($s <= max d_i$), witness columns bound hidden variables, and $product d_i$ caps the search.
]

=== 4. Multi-pane graphical quotients and finite observation briefs

What if _no_ single wiring medium captures your subject (for instance, two commuting unary processes fail all four single-medium tests), yet _multiple_ onto quotient panes separate every process jointly?

#guide-table(
  columns: (1.55fr, 1.05fr, 2.2fr),
  full: true,
  headers: ("Synthesis Question", "Status", "Exact Boundary & Key Mechanism"),
  rows: (
    ([Global jointly faithful pane family from a presentation], pill-no(label: "co-r.e.-hard"), [Not even positively semi-decidable. Already holds for 1 sort, 22 unary generators, 22 confluent rules (unique decipherability of 13 binary word pairs). Trace monoids _do_ admit finite complete families.]),
    ([Finite observation brief (identifications + distinctions) on a presentation], pill-semi(label: "r.e.-complete"), [Positive search finds a verified menu on every feasible brief, yet feasibility is undecidable with 1 sort and _one_ distinction (2nd-order unification). Even minimizing a supplied 2-pane cover to 1 pane is undecidable. Decidable for 1-sort unary words.]),
    ([Smallest pane menu OR global faithfulness from _finite operation tables_], pill-yes(label: "Decidable"), [Counit law forces free terms; local finiteness forces acyclic sort graphs; 2 variables/sort check soundness, carrier-indexed variables check global faithfulness. Synthesizes exact minimum menus (e.g., 4-state $f((i,j),(k,l))=(i,l)$ strictly requires 2 panes).]),
  ),
)

#takeaway-box(title: "The Presentation vs. Finite-Model Divide")[
  Starting from an arbitrary equational presentation, you can automatically recognize _any one_ of the four exact wiring media, or search positively for a finite observation brief, but you cannot generally certify global multi-pane faithfulness, primitive replacement, opaque macro completeness, or faithful monoid gluing. Switching the specification to *finite tables of total operations* restores complete, terminating optimal synthesis across both finite briefs and global separation.
]
