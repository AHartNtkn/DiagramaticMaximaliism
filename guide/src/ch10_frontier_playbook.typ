#import "theme.typ": *

// =========================================================================
// CHAPTER 10
// =========================================================================
= The Open Frontier, Deferred Lines, and the Designer's Field Guide

#opening-puzzle(title: "Opening Puzzle · What Still Stands Unconquered?")[
  After fifty-one investigations, forty-plus closed theorems, and fifteen standalone constructions, a sweeping map of diagrammatic maximalism has come into focus. Yet five crisp, independently assignable mathematical questions remain genuinely open at the frontier---each one reduced by recent partial breakthroughs to its sharpest possible core. What exact capabilities would solving them unlock, why were nine earlier broad conjectures cleanly deferred, and how should a domain designer navigate the entire toolkit today?
]

== The Computational Landscape at a Glance

Before zooming into the five open questions, step back and look at the entire terrain in @fig-landscape. Every major result in this guide falls into one of four columns: *Decidable & Constructive* (total synthesis with certificates), *Positive Search Only* (r.e. / semi-decidable---you always get a verified diagram when one exists, never a universal rejection test), *Obstructed / No Positive Search* (co-r.e.-hard, PSPACE-complete, superpolynomial, or structural collapse), and the *Five Active Open Frontier Questions*.

#guide-figure(
  "../figures/fig14_decidability_landscape.svg",
  [The grand computational map of *Diagrammatic Maximalism*, classifying the programme's major discoveries across decidable constructive algorithms, positive-only synthesis procedures, sharp obstructions, and the five active open frontier questions.],
  full: true,
  label-name: "fig-landscape",
)

== The Five Live Open Frontier Questions

Each active question is ranked by how much its resolution advances the core goal: turning an unambiguous mathematical specification directly into justified diagrammatic representations. Crucially, major partial breakthroughs (most recently in `bundle-40592e3`) have already stripped each problem down to its razor-sharp mathematical core.

=== 1. Deriving a Complete Incidence Language from One Binary Table #qid("Q51")

*Top Priority.* Hand a toolkit a finite nonempty set $M$ with *one total binary operation* given by its multiplication table. For any finite system $A <= M^n$, its operation-preserving measurements are homomorphisms $f: A arrow.r M$, and each state $a in A$ labels those marks by $f mapsto f(a)$. *Question:* Decide from the binary table whether there exists a finite arity bound $k >= 1$ such that every labelling agreeing with some state on every subset of $<= k$ marks agrees with a single state on *all* marks (equivalently, *finite-type natural dualizability* of $M$), and extract $k$ on success---or prove undecidability!

- *Already proved:* Exact equivalence to finite-type natural dualizability; effective reduction of *arbitrary* finite multi-operation algebras (including constants) to *one binary operation table* preserving every bound $k >= 2$ (which launched round 02); decidability for $k = 1$, all 1- and 2-element algebras, congruence-distributive near-unanimity domains, and flat zero-forcing meet tables; explicit 3-element projective-plane obstruction failing every $k$, and proof that no fixed generator-count cutoff can decide existence.
- *Why it leads:* A positive algorithm would take *just one finite operation table* and automatically synthesize the complete local incidence vocabulary for every system built from that model!

=== 2. Deriving the Full Overlap of Two Views #qid("Q45")

*Priority \#2.* Suppose two homogeneous relational views $A$ and $B$ index the exact same aligned marks inside a finitely bounded homogeneous ambient structure $M$. What is the *complete* shared vocabulary of predicates readable in both $A$ and $B$ across *all* arities? *Question:* Decide whether the common parameter-free FO-definable relations of $A$ and $B$ have a finite relational basis (equivalently, whether the closed oligomorphic automorphism chain $H_k = "Aut"(C_k)$ stabilizes at $H = overline(chevron.l "Aut"(A) "," "Aut"(B) chevron.r)$ at some finite arity $k$), and return the shared primitives and translations when YES.

- *Already proved:* At any fixed arity $n$, connected components of the atomic-diagram graph compute all common $n$-ary relations, and knowing $k$ yields effective translations. Round 01 achieved a sweeping reduction: the entire general two-reader problem reduces to *a single common Rado graph $R$ with one correlated unary predicate per view* (`Q45-request-02`)! Also decided: unary ambient structures, decidable monadic stability (with full basis synthesis whenever either reader is monadically stable), and freely assignable $t$-colored common graphs (basis arity $<= max(2, t - 1)$).
- *Surviving obligation:* Deciding stabilization when the unary predicates have *constrained/correlated* interaction with the common Rado graph $R$.

=== 3. Recognizing Failure of Every Finite Assembly Budget #qid("Q47")

*Priority \#3.* Given a finite list $F$ of forbidden induced simple graphs, when can every permitted graph in $cal(C)_F$ be assembled from parts using a uniform finite label budget (vertex creation, disjoint union, relabelling, complete join between two labels---i.e., *bounded clique-width*)?

- *Already proved (half the problem is completely solved!):* By combining Oum's excluded vertex-minor bound with Courcelle--Oum $C_2 "MSO"_1$ tree automata, every fixed rank-width bound $r$ is *completely decidable*! Enumerating $r$ halts on *every* bounded-clique-width class and automatically synthesizes a sufficient label budget, an exact tree grammar filtering against $F$, and a terminating parser! Additional partial theorems decide sparse classes, powers of cycles, finite coloured treewidth, induced-minor universality, and reduce the remaining problem to monadically dependent classes excluding a flipped grid as an induced minor.
- *Surviving obligation:* Only the *negative recognition half* (`Q47-request-02`): give an algorithm halting on *precisely* those finite uncoloured lists $F$ of unbounded clique-width (completing a total decision by dovetailing), or prove no such failure recognizer exists!

=== 4. Finite Proof Kits for Synchronous Cross-Language Bridges #qid("Q35")

Given a finite automaton recognizing the right-padded convolution of a submonoid $R subset.eq A^* times B^*$ (closed under componentwise concatenation with independent cuts), decide whether $R$ is *finitely generated* by its unique minimal set of indecomposable bridge atoms $"At"(R) = R_+ without R_+ R_+$ and output that finite kit on YES---or prove undecidability.

- *Already proved:* For any candidate finite kit $F$, $R = F^*$ is testable via automatic relations, yielding a terminating decision for any *prescribed kit size $k$* and a positive search that halts on every finitely generated input with the unique minimal kit! Also decided: equal-length, recognizable, no-unilateral-pair, finite-band, and unary-tape full-projection cases. Yet subtle obstructions block naive attacks: $"At"(R)$ itself need *not* be automatic, and testing atoms inside an arbitrary automatic region is undecidable.
- *Surviving obligation:* Recognizing infinitely generated automatic submonoids (without a kit-size bound), or proving undecidability (recalling that `Q37` only rules out *asynchronous* commuting-stream inputs).

=== 5. Bounded Local Propagation on Arbitrary Pinned Disk Libraries #qid("Q28")

Given a finite domain $D$ and a finite library $Gamma$ of relation tables with fixed *clockwise* port orders, decide whether there exists a uniform width $k$ such that standard $k$-consistency (iterated pruning of partial assignments on $<= k$ wires anywhere in the disk) detects every unsatisfiable pinned planar disk diagram, and return $k$ on YES.

- *Already proved:* Testing linked ternary/quaternary weak near-unanimity (WNU) polymorphisms (Barto--Kozik) is universally sufficient with width $max(3, "max arity")$. Whenever a full-domain planar crossover exists, unrestricted bounded width decides the planar problem. *Complete classifications* are already proved for: (1) all *Boolean* domains (AND, OR, or majority), (2) all *Mal'tsev* libraries (majority iff YES, lifting rectangular projections to full inverse images of Latin relations), (3) libraries where all 2- and 3-value unary lists have planar disk definitions (with a cactus-unfolding test for binary sublibraries) or slot support $<= 2$, and (4) extreme unary-support and 3-element 2-decomposable libraries, plus rich Latin/abelian/Clebsch negative certificates.
- *Surviving obligation:* Arbitrary finite domains failing WNU without a crossover, Mal'tsev operation, or unary-list promise.

== Why Nine Historical Proposals Were Deferred

Nine of the original broad foundational conjectures (`docs/research/deferred/`) were cleanly parked *not* because they were abandoned, but because partial theorems and worked domain briefs resolved every concrete design question inside them while showing that the remaining ultra-general formulation depended on an unspecified human choice (reader language, proof equivalence, identity-tracking convention, or hard interface trigger).

#guide-table(
  columns: (0.65fr, 1.85fr, 2.3fr),
  full: true,
  headers: ("Line", "What Is Already Settled", "Why Deferred & Exact Reopening Trigger"),
  rows: (
    ([#qid("Q03") Dimension], [Substitution gluing fits in cell dim 1 (port graphs); swap convex panes force dim $n-1$ (`Q19`); local rewrites fit in dim $<= 2$ (`Q12`); metric coordinates have exact min dim (`Q46`).], [No dimension hierarchy is invariant without naming an extra geometric observable. *Reopen* when a lesson fixes an observable, moves, and uniform translation cost separating presentations.]),
    ([#qid("Q04") Proofs w/o syntax], [Marked strips realize symmetric MLL (`proof-surfaces`); Hughes classical cut collapses (`Q05`); free SM wiring is decided (`Q29`); intuitionistic sharing separated.], [Subformula sequent calculi alone do not fix proof equivalence (e.g., sharing vs. unfolding). *Reopen* when a cross-logic family fixes shared proof distinctions and cut rules.]),
    ([#qid("Q06") Dependent MLTT], [Native local port-graph normalization decides $Pi$-type $beta eta$-equality; identity transport = presented groupoid word problem.], [General path induction $J$ and $bb(N)$-recursors require fixing how open motives/fillers are drawn and which deformations are silent. *Reopen* once fixed.]),
    ([#qid("Q07") Factorization], [Finite aperiodic actions factor uniquely; fixed-box linear-regularity & named-switch tests work; proper splits & primitive change are undecidable.], [Automatic general factorization is proved impossible. *Reopen* only if a lesson specifies extra module interfaces surviving the known obstructions.]),
    ([#qid("Q09") Universal geometry], [Polygon/stencil carriers encode all finite relational signatures; rigid Euclidean symmetry fails on empty sets; vertex-merge wire traces & Geiger wiring are decidable.], [Different map classes flip the answer, and extra query reading is unspecified. *Reopen* when a task requires a new geometric observation (e.g., intermediate vertex selection).]),
    ([#qid("Q10") View bases], [Power-cycle menus = supernatural number lattice (no finite FO or MSO-predicate basis); regular tracing recovers all powers from 1 view.], [Existence of a finite basis depends wholly on the chosen reader language. *Reopen* under the same new-reader trigger as `Q09`/`Q11`.]),
    ([#qid("Q11") View lattices], [FO definability forms a closure lattice (not a powerset right adjoint, by XOR); minimal word-view menus & multi-pane trace menus are computable.], [Going beyond words/FO/traces needs a fixed target observation language. *Reopen* with a concrete new reader and separating display pair.]),
    ([#qid("Q12") Rewrite motion], [Strings, rooted port graphs, and coarse unrooted port graphs all compile into exact $<= 2$-D local PL motions; finite history basis is undecidable (`Q14`).], [Tracking persistent *material vertex identity* across rotations, splits, and noninjective matches changes the target category. *Reopen* once identity semantics are fixed.]),
    ([#qid("Q23") Role modes], [Constructive cover within $+1$ mode for *every* subgroup; full naming, budgets 1, 2, 4, and degrees $<= 5, 10, 14$ all exact.], [No domain brief needs a hard budget at an unresolved $plus.minus 1$ threshold (e.g., 3 vs. 4 modes for transitive 6-point $A_5/S_5$). *Reopen* on a separating budget.]),
  ),
)

== The Domain Designer's Quick-Reference Playbook

Suppose you sit down tomorrow to design a graphical interface for a concrete mathematical subject. Match what your user needs to *do* against the eleven problem families from `docs/domain-problems/README.md`:

#guide-table(
  columns: (1.5fr, 1.75fr, 1.55fr),
  full: true,
  headers: ("What Your User Must Do", "Use This Constructive Tool Today", "Watch Out For This Wall"),
  rows: (
    ([*1. Decompose a domain* into modules or reusable macros], [Fixed-box linear-regular test (`macro-boxes`), unique finite aperiodic factors (`Q07`), switch-orbit fixed-point test (`finite-model-choices`).], [Changing primitives (`Q07`), opaque macro completeness, and faithful monoid gluing (`Q08`) are all undecidable.]),
    ([*2. Compute by geometry* (choose a wiring medium)], [Run all 4 exact recognizers in parallel (`Q29`, `Q33`, `Q34`, `Q32`/`Q38`); use `Q09` Geiger wiring or `finite-model-menus` for finite tables.], [Global multi-pane faithfulness (`Q40`), finite briefs on presentations (`Q44`), and single linear wire alphabets (`Q31`) are undecidable.]),
    ([*3. Reason, normalize & prove visually*], [Symmetry-axis loci & rectangle cuts (`visual-proofs`), native $Pi$-graph normalizer (`Q06`), intersection-promise pasting (`Q02`).], [4D unrestricted cell reuse (`Q02`), finite directed history bases (`Q14`), and finite-model equational bases (McKenzie) are undecidable.]),
    ([*4. Represent proof identity*], [Marked strips + disk switching for symmetric MLL (`proof-surfaces`); check sharing sensitivity on intuitionistic proofs.], [Hughes classical cut collapses to 1 arrow (`Q05`); single-sheet MLL suffers genus $floor(n/2)$ and breaks swap gluing.]),
    ([*5. Complete partial constructions*], [Sharp planar pin-conflict budget via near-unanimity (`Q24`); Boolean/Mal'tsev planar $k$-consistency (`Q28`); Q21 polytime path menu.], [Free MLL hint menus with reference proof are NP-complete (`partial-proof-editing`); exact MLL LPs are superpolynomial (`Q21`).]),
    ([*6. Choose observations & derived views*], [Tuple orbits (`finite-model-choices`), formal concepts & Petri nets (`instance-views`), minimal word menus (`Q11`), per-quotient codes (`Q42`), min Euclidean axes (`Q46`), semialgebraic state views (`Q50`).], [Unary tree marks (`Q30`), subject-wide homogeneous codes (`Q42`), optimal boxicity (`Q43`), and polynomial state updates (`Q50`) are undecidable.]),
    ([*7. Translate, synchronize & bridge languages*], [One-way streaming/Choffrut (`streaming-and-locality`), vertex-merge traces (`Q09`), total independent labels (`independent-word-labels`), additive & reversible bridges (`bridge-operations`), alignment matchings (`finite-model-choices`).], [Two-way regular word translators (`Q22`), partial compatible-pair labels (`Q36`), and one-way asynchronous commuting bridges (`Q37`) are undecidable.]),
    ([*8. Specify discrete gestures & local undo*], [Convex swap panes (`Q17`, `Q19`), distance-cut token orders (`order-views`), bounded Hamming/spatial read-only repaint (`Q16`, `Q26`), single-edge local undo & Pareto menus (`reversible-edge-edits`), finite coherent sections (`Q13`).], [Uniform finite-state comparators (`Q39`), path-independent unbounded repaint (`Q27`), shape-changing tree edits, and MLL reconfiguration (`Q15`, PSPACE-c) hit hard walls.]),
    ([*9. Lift continuous controls & dragging*], [Offline semialgebraic lift & openness test (`dragging`), bounded-surface branch-cover ILP, finite-fibre covering-map online atlas, stateless modes within $+1$ (`Q23`).], [General online causal lifting (cones), torus branch covers (`dragging`), and tie-free rotating captions (double cover) are obstructed/undecidable.]),
    ([*10. Realize physical behaviors*], [Static planar spring circular-minor test (`examples`), $2s+3$ dynamic sample verification (`Q18`), 1-pole & clique-free closure (`Q25`).], [Planar crossovers are undecidable (`Q20`); hidden physical rates cancel invisibly (`Q18`); approximation does not imply exact attainment (`Q25`).]),
    ([*11. Compare feasible designs & quality*], [Counterfactual perturbation, exact finite reading-effort trees, real QE on continuous proofs (`diagram-quality`), fixed incidental-mark budgets (`visual-cue-comparison`).], [Exact domain-wide relative cue dominance (`visual-cue-comparison`) and linear-vs-exponential proof-size comparison (`macro-boxes`) are undecidable.]),
  ),
)

#takeaway-box(title: "The Unifying Moral of Diagrammatic Maximalism")[
  Geometry is neither magic nor mere decoration. Once you state *what mathematical structure is given*, *what the reader or editor can do*, and *what must remain invariant*, mathematics itself draws a remarkably crisp line: telling you which polytopes, concepts, wiring media, coordinate axes, proof strips, and local update policies emerge *necessarily* from the subject---and warning you with surgical counterexamples the instant an interface promises more than geometry or computation can deliver.
]
