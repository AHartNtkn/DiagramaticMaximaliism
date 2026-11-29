#import "theme.typ": *

#part-page(
  "IV",
  "Proof Geometry, Interactive Editing, and Continuous Motion",
  "Diagrams do not merely sit still on a page: they encode higher-dimensional proofs, evolve under local rewrites, repaint in response to edits, and flex continuously beneath a user's cursor. Here we chart the exact boundaries of proof identity, edit locality, and continuous dragging.",
  (
    ("Chapter 7", "Proofs as Geometry: Higher Pasting, Surfaces, and Dependent Types"),
    ("Chapter 8", "Interactive Editing, Repaint Locality, and Continuous Dragging"),
  ),
)

// =========================================================================
// CHAPTER 7
// =========================================================================
= Proofs as Geometry: Higher Pasting, Surfaces, and Dependent Types

#opening-puzzle(title: "Opening Puzzle · Three Ways a Proof Diagram Can Betray You")[
  Imagine building a geometric proof editor. Three nasty surprises lie in wait: (1) You paste 4-dimensional cells together from a finite palette, and two completely different formal derivations produce the *exact same* pasted shape---even though every pasting up to dimension 3 behaved flawlessly! (2) You compose two classical combinatorial proofs using Hughes cut reduction, and suddenly *every* proof of the same theorem collapses to a single trivial arrow! (3) You hand a learner a depth-2 linear-logic puzzle *with a known valid proof*, and try to highlight only the single-link moves that stay completable---only to slam straight into NP-completeness! Where do these walls come from, and which proof geometries escape them?
]

== Higher-Dimensional Pasting: Dimension 3 vs. Dimension 4

In higher category theory, a $k$-cell represents a rewrite between $(k-1)$-cells, and pasting labelled regular directed complexes (RDCs) is supposed to encode formal proofs modulo strict $omega$-category axioms (associativity and interchange). Does a pasted shape *uniquely* remember its formal derivation?

#theorem-box(title: "The Sharp Dimension-4 Wall for Faithfulness of Pasting", ids: ("Q02",))[
  For finite well-typed cell palettes (one generator per cell, principal-boundary attachments):
  1. *Dimensions $<= 3$ (unrestricted reuse):* *Unconditionally faithful and full!* Every valid palette through dimension 3 uniquely identifies formal proofs by their pasted molecular shapes.
  2. *Arbitrary finite dimension under the intersection promise (`Q02` rounds 01--05):* Whenever every composable pair's pasted images intersect solely along their common boundary, faithfulness and fullness are *completely decidable in every finite dimension*! On failure, the algorithm outputs two unequal parallel recipes with identical molecular image; on success, it constructs a strict inverse. (The 4D negative control has 526 distinct source classes squeezed over 525 molecular images---two valid serializations isolated from each other under adjacent interchanges.)
  3. *Dimension 4 under unrestricted generator reuse (`Q02` round 06):* *Undecidable!* Bad palettes are *r.e.-complete* (and good palettes are co-r.e.-complete): an editor can search for two unequal recipes producing isomorphic labelled domains, yet no computable function bounds the shortest bad pasting! (*Proof idea:* Positive string rewriting is encoded into recolored regular 2-atoms; a forbidden rewrite computation exposes the 37-cell 4D obstruction, whereas without that computation rank ordering rules out flow cycles and keeps pasting faithful.)
]

== Classical Cut Collapse vs. Multiplicative Proof Surfaces

Can a geometric calculus capture *proof identity* (not just provability) for classical logic? Dominic Hughes's *Proofs Without Syntax* represents classical proofs as nicely coloured cographs mapping via a skew-fibration onto the formula boundary. Yet #qid("Q05") reveals a dramatic collapse the moment you compose them with ordinary Hughes cut reduction.

#counterexample-box(title: "Why Hughes Cut Reduction Destroys Classical Proof Identity", ids: ("Q05",))[
  - *Exact proof identity fails even the unit law (round 01):* Take $B = p and q$, and let $u: B arrow.r B$ be two disjoint copies of the linear identity (2 edges). Any candidate identity $g: B arrow.r B$ has at least 1 output edge. Under *every* atomic cut order and *every* insertion direction, splitting the cut over $p and q$ forces $g compose u$ to retain at least *4 copies* of each output edge of $g$---so $g compose u$ has $>= 4$ edges $eq.not 2$, defeating $g compose u = u$ before associativity is even tested!
  - *Full cut quotient collapses completely (rounds 02--05):* Quotienting by all permitted strict cut reducts and linear identities first trivializes $"End"(p and q)$ (delayed garbage collection yields $t_a = t_a t_(a+1)$ from $t_1 = 1$, forcing $t_n = 1$ for all $n$), and globally collapses *all* unit-free classical proofs to the *thin entailment preorder*: at most *one arrow* from $A$ to $B$ (exactly one iff $A tack.r B$ classically)! To teach classical proof distinctions, an editor must either change the composition rule or pick a coarser equivalence strictly between isomorphism and full cut closure.
]

Turn instead to *unit-free symmetric Multiplicative Linear Logic (MLL) without Mix*, where proof identity is crystal clear: a cut-free proof is an axiom linking pairing dual leaves so that every Danos--Regnier switching graph is a tree (`proof-surfaces.md`).

#guide-figure(
  "../figures/fig08_proof_surfaces_and_mll.svg",
  [Panel A: On $(p times.o p^bot), (p ⅋ p^bot)$, pairing duals inside $p times.o p^bot$ creates a cycle in every switching; only the cross-root linking yields a tree (`examples.md`). Panel B: Drawing disjoint axiom arcs on *one* orientable sheet in fixed boundary order forces genus $g(L) = frac(1,2) "rank"_(bb(F)_2)(K_L)$, breaking symmetric exchange under gluing---whereas abstract marked strips (or 5D ambient-isotopic sheets) implement cut by literal port gluing (`proof-surfaces.md`).],
  full: true,
  label-name: "fig-mll-surfaces",
)

Two crisp theorems in `proof-surfaces.md` clarify exactly what surfaces can and cannot do for MLL:
- *Abstract marked strips & 5D ambient isotopy (exact):* Represent each axiom link by an abstract PL rectangle attached to dual port intervals. Thickening each Danos--Regnier switched forest component into a disk and gluing the strips tests admissibility topologically: the linking is valid *if and only if* *every switching yields a single disk*! Cut is literal gluing along matching $B$-ports (atomic cut preservation forbids closed loops), and embedding strip cores in a 4D slab (sheets in 5D) makes ambient isotopy rel boundary *bijective* with axiom linkings.
- *One common orientable sheet in fixed cyclic order (genus obstruction):* Requiring all axiom links to lie as disjoint arcs on a single compact connected orientable surface with fixed cyclic boundary ports forces exact minimum genus
  $ g(L) = 1 / 2 "rank"_(bb(F)_2) (K_L), $
  where $K_L$ is the binary endpoint-alternation matrix ($(K_L)_(i j) = 1$ iff arcs $i, j$ alternate on the boundary circle). Correct MLL proofs on $n$ pairs already force genus $floor(n/2)$ (reversing $n$ leaves gives $K_L = J - I$). Worse, gluing two connected sheets along a boundary interval *adds* their genera---so a 2-strand swap (genus $>= 1$) composed with itself has genus $>= 2$ and can never equal the genus-$0$ identity!

Outside MLL, `proof-surfaces.md` also notes a clean benchmark for *intuitionistic* proof identity: proving $B and B$ from $x: A, f: A arrow.r.double B$ by sharing one application (`let y = f(x) in <y, y>`) vs. duplicating (`<f(x), f(x)>`) collapses to the same normal $lambda$-term yet remains distinct under nonduplicating rule permutations (Heijltjes--Hughes--Straßburger) and survives cutting an identity into $x$.

== Navigating and Completing Partial MLL Proofs

Suppose your editor adopts MLL proof nets and wants to offer learners three helpful interactive features: (1) smooth local editing between finished proofs, (2) a linear-programming model of all valid completions, or (3) a live "smart hint" menu showing which next axiom link keeps the partial drawing completable. All three hit sharp complexity walls!

#guide-table(
  columns: (1.55fr, 1.05fr, 2.2fr),
  full: true,
  headers: ("Interactive Proof Feature", "Complexity", "Exact Theorem & Witness"),
  rows: (
    ([Reconfigure between two correct MLL proofs replacing $<= k$ links per step #qid("Q15")], pill-no(label: "PSPACE-comp."), [PSPACE-complete for *every* fixed budget $k >= 2$ and for binary $k$. Block amplification ($r = floor(k/2)$) forces every $k$-edit to move at most 1 Heijltjes--Houston block jump.]),
    ([Exact compact linear formulation of all correct MLL linkings #qid("Q21")], pill-no(label: "Superpoly."), [No polynomial-size real extended formulation exists---even with *one* atom $p$ and *tensor alone*! The forest $s: p, t: p^bot, (p^bot times.o p)^(k-1)$ has linkings = directed Hamiltonian paths, projecting onto $"TSP"(K_k)$ (Fiorini et al.).]),
    ([Exact free-choice "stays completable" hint menu with a *promised reference proof* (`partial-proof-editing.md`)], pill-no(label: "NP-complete"), [NP-complete even at formula depth $<= 2$ with all learner links on the *same* atom! Exact polytime menus imply $P = "NP"$; poly-size bad-pin certificates imply $"NP" = "coNP"$.]),
    ([Same free-choice menu on the Q21 Hamiltonian-path family (`partial-proof-editing.md`)], pill-yes(label: "Polytime!"), [Despite Q21's LP lower bound and arbitrarily large minimal bad-pin cycles, testing degrees $<= 1$, no cycles, and no premature $s arrow.r t$ path decides extendibility in polynomial time!]),
  ),
)

#sidenote(title: "Two surprises at once")[
  Compare rows 2 and 4 of the table! The exact *same* tensor-only sequent family that kills compact linear formulations (`Q21`) admits a fast polynomial-time hint menu (`partial-proof-editing.md`), even though its minimal uncompletable pin sets grow arbitrarily large!
]

== Dependent Types and Identity Paths (`Q06`)

Can port graphs handle *dependent types* (where types depend on earlier terms)? #qid("Q06") answers positively for the entire dependent-product ($Pi$-type) fragment, and maps the exact boundary for intensional identity types (`Id`, `refl`, `J`):

- *Variable-only dependent substitution (`Q06` round 01):* Admits a clean pure incidence model: a substitution is a map of declarations commuting with the projection from dependent vertices to base vertices, with context extension acting by pullback/pushout.
- *Native bounded-template graph normalization (`Q06` rounds 03--05):* For the free dependent-product theory on a base type $A$, family $B(x)$, and arbitrary finite depths of $Pi$-types with $beta eta$-equality, *two elaborated well-typed terms are judgmentally $beta eta$-equal if and only if their natively normalized port graphs are boundary-isomorphic!* Each term normalizes independently using fixed port arities and uniformly bounded single rewrite templates (rotating a marked reader through sharing trees, lifting environments under binders, full copying on substitution, and pruning spent routes for $eta$).
- *Identity paths & path induction (`Q06`):* Watch the crisp separation between *judgmental* (silent) conversion and *propositional* (witness-bearing) equality:
  1. $J(C, d, x, "refl") mapsto d$ computes *silently*.
  2. Transporting $u: B(x)$ along $p: x = y$ then $q: y = z$ is propositionally equal to transporting along $p dot q$, yet for variable paths $p, q$ they are *distinct normal forms*---fusing them must display an explicit identity witness! Likewise, both $p$ and $J(C, "refl", y, p)$ share the same reflexivity data yet remain distinct normal forms.
  3. Given a finite directed graph of points/paths with finitely many declared path equations, two parallel path words $w, v: x arrow.r y$ induce uniformly equal transports across all families $B$ *if and only if* *$w = v$ in the presented groupoid* (proved via the Hofmann--Streicher groupoid model). With no declared relations, free reduced words decide equivalence cleanly; with arbitrary finite relations, even a *single vertex* encodes the Novikov--Boone group word problem---making automatic witness discovery *undecidable*!

#takeaway-box(title: "Engineering a Geometric Proof Editor", ids: ("Q02", "Q05", "Q06", "Q15", "Q21"))[
  Higher pasting is safe up to dimension 3 or under the intersection promise (`Q02`). For MLL, marked strips beat single orientable sheets (`proof-surfaces.md`), while general reconfiguration (`Q15`), exact LP relaxation (`Q21`), and unrestricted free-link hint menus (`partial-proof-editing.md`) hit hard complexity barriers unless restricted to structured sequent classes. In dependent type editors (`Q06`), native port-graph normalization decides $Pi$-type $beta eta$-equality, while identity-path editors must keep judgmental `refl` steps separate from witness-bearing path fusions.
]
