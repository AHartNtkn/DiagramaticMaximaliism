#import "theme.typ": *

// =========================================================================
// CHAPTER 2
// =========================================================================
= Visual Proofs and Objective Diagram Quality

#opening-puzzle(title: "Opening Puzzle · Two Pictures, One Proof, Three Traps")[
  Everyone has seen the classic square dissection proving $(a + b)^2 = a^2 + 2 a b + b^2$, and the semicircle altitude proving $sqrt(a b) <= (a + b) / 2$. Now ask two uncomfortable questions. First: _where did the semicircle come from?_ If you start from the algebraic inequality instead of a textbook hint, can you actually derive the semicircle---and does the same derivation produce a _different_ curve if you swap the geometric mean for the quadratic mean? Second: suppose you draw the square dissection at $a = b$. Every piece is mathematically accurate, yet the picture silently lies to the reader. How can we measure and compare *diagram quality* on objective mathematical grounds?
]

== Deriving an Auxiliary Proof Figure from a Claim

In traditional mathematics, a "proof without words" feels like a stroke of lightning: someone clever remembers a semicircle or a dissection, draws it, and the audience nods. A deeper question asks whether the algebraic structure of a claim itself can _derive_ the figure, its geometric inference, and its equality cases.

Watch how this works on the arithmetic--geometric mean inequality for positive reals $a, b > 0$, comparing $h = sqrt(a b)$ against $m = (a + b)/2$.

#idea-box(title: "Letting Symmetry Choose the Coordinates")[
  Notice that swapping $a$ and $b$ leaves both $m$ and $h$ unchanged. On linear coordinates $(a, b)$, the swap operator has two natural eigendirections: the fixed sum $m = (a + b)/2$ and the sign-flipping half-difference $d = (a - b)/2$. Write $a = m + d$ and $b = m - d$, and substitute into $h^2 = a b$. Instantly we get $h^2 = m^2 - d^2$, or equivalently:
  $ d^2 + h^2 = m^2, quad h > 0. $
  Now hold $m$ fixed and plot the attainable pairs $(d, h)$ in orthogonal coordinates with a shared scale. Out pops the *upper semicircle* of radius $m$, missing its two endpoints (where $a$ or $b$ would hit zero). The vertical height $h$ cannot exceed the radius $m$, attaining equality precisely at the center $d = 0$ (meaning $a = b$).
]

Is this derivation genuinely discovering geometry, or merely disguising our memory of the semicircle? Test it by *changing the mathematics and running the exact same recipe again*. Replace the geometric mean by the *quadratic (RMS) mean* $h = sqrt((a^2 + b^2)/2)$. Plugging $a = m + d$ and $b = m - d$ into the identical coordinates yields
$ h^2 = m^2 + d^2, quad -m < d < m. $
Holding $m$ fixed and plotting $(d, h)$ now traces a *branch of a hyperbola* sitting entirely above the horizontal line $h = m$, attaining its _minimum_ at $d = 0$. More generally, any symmetric quadratic form $h^2 = alpha (a^2 + b^2) + beta a b$ transforms cleanly into $h^2 = (2 alpha + beta) m^2 + (2 alpha - beta) d^2$. The choice of orthogonal axes and shared scale is a deliberate display convention; the curve's shape (semicircle vs. hyperbola), its missing endpoints, and the direction of the inequality all emerge directly from the algebra.

#guide-figure(
  "../figures/fig05_amgm_vs_rms.svg",
  [The same symmetry-eigendirection recipe ($a = m + d$, $b = m - d$) derives two opposite visual proofs. Left: for $h = sqrt(a b)$, fixing $m$ traces an upper semicircle proving $h <= m$. Right: for $h = sqrt((a^2 + b^2)/2)$, fixing $m$ traces a hyperbola segment above $h = m$, proving $h >= m$. Both attain equality uniquely at $d = 0$.],
  full: true,
  label-name: "fig-amgm-rms",
)

=== Three Proof Conventions---and When Motion Breaks a Caption

Beyond auxiliary loci, static pictures carry complete proofs in three distinct ways:

1. *Constructive area dissections:* Suppose both sides of an identity are sums of rectangle areas whose side lengths are nonempty sums of independent positive length variables. Slice every rectangle along its cumulative summand lengths horizontally and vertically. Every resulting tile has dimensions $x_i times x_j$. Because polynomial equality on positive reals equals coefficient equality, grouping tiles by unordered pairs $\{x_i, x_j\}$ (allowing quarter turns) pairs left tiles bijectively with right tiles. This completely automates visual proofs for sum-of-products identities. By contrast, finding a uniform bounded-piece rigid dissection across an arbitrary semialgebraic polygon family is far subtler: an arbitrarily thin rectangle and a unit square are equidecomposable at every individual aspect ratio (by Bolyai--Gerwien), yet no single fixed piece count works uniformly across all aspect ratios.
2. *Growing bijective pictures:* On an $n times n$ grid, group each cell $(i, j)$ by $k = max(i, j)$. Layer $k$ is the L-shaped border expanding a $(k-1)$-square to a $k$-square, containing $(k-1) + k = 2k - 1$ cells---proving $sum_(k=1)^n (2k - 1) = n^2$ with a constant-size visual rule as $n$ grows. (In general, a bijection can exist uniquely at every size $n$ while resisting any single finite-state pairing rule---for example, counter-rotating marks whose matching graph is nonregular.)
3. *Classical geometric configurations:* Splitting a diameter into segments $a$ and $b$ and erecting the perpendicular to the semicircle yields two similar right triangles whose altitude satisfies $h^2 = a b$ while staying $<= (a + b)/2$.
4. *Exposed-face implication polytopes and separable signed incidences:* Given a finite table of objects and Boolean predicates, embedding truth rows as $0/1$ vectors and taking their convex hull assigns each predicate an exposed face $F_q = \{p : p_q = 1\}$. Because extremal points can only combine generators on the face, $inter.big_(q in A) F_q subset.eq F_r$ proves the implication $A arrow.r.double r$ across the whole table, while non-containment surfaces a counterexample row (for the divisors of $6$, a square carries divisibility by $2$, $3$, and $6$, and adding "not divisible by $6$" deforms it into a triangle). For a rational semialgebraic judgment on two separately supplied objects $x$ and $y$, quantifier elimination plus rank factorization of each polynomial $p(x, y) = u(x)^T L M v(y)$ prepares an independent point $A(x)$ and oriented hyperplane $B(y)$ whose sign recovers $p(x, y)$ without putting the answer in either drawing.
5. *Residual-refinement synthesis with isolated observation checking:* A single four-rule kernel---residual refinement ($F = P + R$), zero-face support inference, exact tuple quotienting, and signed order-rank embedding---generates independently checkable geometric proofs and linked views across finite Boolean implications ($G = H + R$), rational symmetric quadratic nonnegativity ($A = L^T D L$ with exact kernel basis or rational negative witness), and finite projection/edit systems, surviving removal of answer labels and standalone verification.

#sidenote(title: "Topological snag")[
  Even a tiny caption placement can hit algebraic topology: asking a moving diagram to highlight "the nearer end" of an unoriented diameter without ever allowing a tie asks for a continuous section of the circle double cover $S^1 arrow.r bb(R)P^1$.
]

Watch what happens when a static visual proof is made _interactive_. Suppose a symmetric diagram determines an unoriented diameter and its two unit endpoints, and you want a continuous caption that always sits closer to one end without ever tying. For any single static drawing, picking either end works fine. Now rotate the diameter smoothly through half a turn ($180 degree$). The unoriented line returns to its exact starting state, yet any continuous choice of endpoint lands on the _opposite_ end. Formally, a tie-free continuous caption induces a section of the circle double cover, forcing an integer degree $d$ satisfying $2 d = 1$---impossible. Thus a continuously varying proof diagram must either allow ties, jump discontinuously, remember an orientation in hidden memory, or label both ends symmetrically.

== Objective Diagram Quality: Salience, Counterfactuals, and Reading Cost

A diagram can be 100% mathematically faithful---preserving every equation, every proof step, and minimal dimension---and still be _bad_. Why? Because simply putting ink on a page makes geometric coincidences _salient_ to the eye: equal lengths, parallel lines, shared colors, centered dots, or left-to-right ordering. Objective diagram quality turns "clarity" from vague aesthetics into an auditable mathematical test.

Look at three mathematically valid drawings of the exact same proof of $(a + b)^2 = a^2 + 2 a b + b^2$ in @fig-quality.

#guide-figure(
  "../figures/fig06_quality_dissection.svg",
  [Three mathematically valid drawings of the exact same square dissection. *(a)* Drawing at $a = b$ introduces an unwarranted four-way congruence. *(b)* Adding four bold center dots and four distinct fills adds salient visual structure with no mathematical job. *(c)* Generic $a eq.not b$ with matching soft shading on the two $a b$ rectangles aligns visual salience with the mathematical task.],
  full: true,
  label-name: "fig-quality",
)

These three panels expose three distinct quality phenomena:
- *Unsupported specialization (panel a):* At $a = b$, all four regions look congruent. Perturbing the instance to $a = 2, b = 3$ preserves every step of the proof while shattering the four-way congruence---proving mathematically that the congruence was an _optional artifact_ of the chosen instance, not a consequence of the theorem. (If the subject _were_ specifically "a square divided into four congruent quarters," that perturbation would be illegal; the claim's scope decides which counterfactuals are allowed.)
- *Unassigned visual burden (panel b):* Keeping $a = 2, b = 3$ and adding four prominent center dots or four loud textures asserts nothing false, yet forces the reader to look past four salient marks that do zero mathematical work. Erasing them leaves every reading intact.
- *Warranted cue alignment (panel c):* Giving the two $a b$ rectangles a matching soft tint _does_ add ink, yet earns its keep if the task asks the reader to locate the paired terms in one glance. Notice the sharp distinction between _locating_ the pair (where shared tint helps) and _justifying_ why their areas agree (which still rests on the side lengths $a$ and $b$).

=== Comparing Two Views of a Relation

Place A above B on one line and Y above X on another. Draw the two incidences A–X and B–Y as straight wires. Both wires carry information. Their intersection adds a visible event that carries none. Exchanging X and Y removes it if the display order is free. Now draw all four possible incidences. In every ordering the two diagonals cross once. That cost belongs to straight two-column wiring for this relation. A two-by-two matrix exposes the same four answers by cell lookup and has no routes to trace. A full matrix also reserves space for every possible pair, which matters on a sparse relation.

The crossing count follows from endpoint order. Its effect on a person's reading speed calls for evidence about the task and the reader. In a swap history the crossing itself can record the required event. In the square proof an accidental equality of lengths can attract attention even with no wires at all. In each case, ask which visible relationships the reader can use and which they must look past.

=== What a Quality Toolkit Can Already Compute

When the candidate layouts, salient cue predicates, and task semantics are specified explicitly, three concrete decision procedures apply immediately:

1. *Finite Pareto filtering:* Evaluate each candidate on the declared cost vector (e.g., unsupported cues, reading inspections, space), discard strictly dominated layouts, and preserve incomparable Pareto-optimal options whenever no exchange rate is given.
2. *Exact worst-case reading effort on finite tables:* Model admissible `(object, layout)` pairs as states and permitted cue inspections as unit-cost queries. Recursively split the set of remaining cases by every informative inspection, taking $1 + max_"outcome" "cost"$ and minimizing over inspections (cost $0$ once all remaining cases share the same answer). Deleting one inspection and recomputing reveals whether a cue is indispensable. Importantly, this measures _deliberate inspection cost_; an irrelevant distraction an ideal reader can ignore must be tracked separately as visual burden.
3. *Continuous geometric proofs via real quantifier elimination:* When parameters, layout constraints, correctness conditions, and salient-event predicates (even with a perceptual tolerance like $|a - b| <= epsilon (a + b)$) are rational semialgebraic, Tarski real quantifier elimination decides exactly which Boolean combinations of salient cues can occur, tests whether any apparent equality is forced by all admissible hypotheses, and extracts algebraic sample layouts attaining every nondominated cue pattern.

=== The Limit of Domain-Wide Automated Comparison

What if you try to compare two diagram renderers _across an infinite domain_ (say, all words in a regular language), asking whether View 1 always introduces at most as many incidental decorative marks as View 2? Here a sharp decidability wall appears.

#idea-box(title: "Fixed Budget vs. Relative Dominance Across an Infinite Domain")[
  Consider regular word domains where each view displays the word faithfully plus a synchronous-automaton-specified panel of identical incidental marks on addressable sites of length $n + 1$. Checking whether View 1 stays below a *fixed absolute budget* $k$ is easy: guess $k + 1$ distinct occupied sites in parallel and check automaton emptiness. Even choosing the best layout from a regular family per object stays decidable.
  
  Asking whether View 1 has *fewer or equal marks than View 2 on every word* is a different beast: using an alphabet of size $D$, a deterministic site-word can simulate the random coin flips of a rational probabilistic finite automaton (PFA), so View 1 has exactly $D^(n+1) dot Pr["accept"(w)]$ marks while View 2 marks half the sites ($D^(n+1)/2$). Deciding whether View 1 ever exceeds View 2 becomes *strict cutpoint emptiness at $1/2$ for PFAs*---a classic undecidable problem.
]

#theorem-box(title: "Domain-Wide Visual-Cue Comparison Dichotomy")[
  For regular domains with synchronous-automaton-specified incidental marks:
  - *Fixed budget $k$ (with or without regular layout selection):* *Decidable*, with constructive layout extraction on each object.
  - *Exact global relative comparison* ("View 1 never uses more incidental marks than View 2 on any object"): *Undecidable*, even when every object has a unique layout and both views share the same faithful core.
]

=== Select an Adequate Display with Minimum Burden

In a synchronized regular display, each position supplies an inspectable symbol. An occurrence is charged if it is conspicuous and belongs to no inclusion-minimal short certificate of any required answer. Agreement is tested against all legal cases with the same length and query. A constant crossing can then be charged even if the two wires themselves are indispensable. Either of two independently sufficient copies of a reading can earn credit.

If every object admits an adequate display, we can decide whether a single synchronous regular policy attains minimum burden on every object. On success we can recognize every tied optimum and select one. Compute a charge bit for each site, then let a min-plus automaton choose a legal adequate display and add those bits. The existence of a policy is equivalent to the minimum-value function admitting an unambiguous weighted automaton. Subtract its unique run weight from each original labelled display run. Accepting paths have nonnegative cost, and the zero-cost paths give precisely the optimal displays. Shortest-path potentials make those paths recognizable by a finite automaton. The decision uses #link("https://doi.org/10.4230/LIPIcs.ICALP.2026.159")[Almagor, Arbel and Sheinvald's unambiguisability theorem]. The policy chooses among displays for a specified reading task and salience convention.

#takeaway-box(title: "Separating Mathematics, Reader Model, and Empirical Evidence")[
  Three grounds for judging diagram quality must never be blurred: (1) _what follows from the mathematics_ (optional vs. forced geometric coincidences, checked by perturbation or real quantifier elimination), (2) _what follows from a stated reader model_ (exact inspection trees, fixed cue budgets), and (3) _what requires empirical testing on human viewers_ (attention weights and visual distraction in practice). Never blame a notation for a cost that a better layout removes.
]
