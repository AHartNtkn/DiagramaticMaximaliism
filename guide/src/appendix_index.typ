#import "theme.typ": *

#pagebreak(weak: true)
#current-part.update("Appendix · Complete Repository Reference Index")
#heading(level: 1, numbering: none)[Appendix: Complete Index of Results (Q01–Q51 & Essays)]

This master index maps every numbered research question (`Q01`–`Q51`) and every standalone technical essay in `docs/research/addressed/` to its verdict, core discovery, and location in this guide.

#heading(level: 2, numbering: none)[Numbered Research Questions (Q01–Q51)]

#guide-table(
  columns: (0.58fr, 0.92fr, 2.75fr, 0.55fr),
  full: true,
  headers: ("ID", "Status", "Core Mathematical Discovery", "Ch."),
  rows: (
    ([#qid("Q01")], pill-yes(label: "Addressed"), [Label-invariant gluing + matching-label 1-in/1-out contraction separates wires & directed graphs from serialized lists & non-discrete tables.], [Ch. 1]),
    ([#qid("Q02")], pill-no(label: "Mixed / Undec."), [Pasting always faithful in dim $<= 3$ & decidable in all dims under intersection promise; unrestricted reuse is undecidable (r.e.-c bad) at dim 4.], [Ch. 7]),
    ([#qid("Q03")], pill-semi(label: "Deferred"), [Substitution gluing fits in dim 1; convex swap panes force dim $n-1$ (`Q19`); exact metric axes decided (`Q46`). Broad hierarchy deferred.], [Ch. 10]),
    ([#qid("Q04")], pill-semi(label: "Deferred"), [Marked strips realize symmetric MLL; Hughes classical cut collapses (`Q05`); broad cross-logic proof equivalence deferred.], [Ch. 7, 10]),
    ([#qid("Q05")], pill-no(label: "Obstructed"), [Hughes classical cut selection fails even the unit law; full cut quotient collapses completely to 1 arrow per entailment.], [Ch. 7]),
    ([#qid("Q06")], pill-yes(label: "Π Decidable"), [Native bounded-template port-graph normalization decides $Pi$-type $beta eta$-equality; path transport = presented groupoid (undecidable w/ rels).], [Ch. 7]),
    ([#qid("Q07")], pill-no(label: "Undecidable"), [Finite aperiodic actions factor uniquely; proper tensor/PROP splits & primitive-change linear-regularity (even w/ equality oracle) undecidable.], [Ch. 5]),
    ([#qid("Q08")], pill-no(label: "Mixed / Π⁰₁"), [Finite normalizers for $a x = b x$ & group norms; equivariant sections decidable (Presburger); faithful finite-monoid gluing undecidable.], [Ch. 5]),
    ([#qid("Q09")], pill-yes(label: "Decidable"), [Deduplicated ternary quotients, universal polygon/stencil carriers vs. Euclidean rigid-motion bound, vertex-merge traces & Geiger wiring.], [Ch. 6]),
    ([#qid("Q10")], pill-no(label: "Obstructed"), [Power-cycle menus = supernatural number lattice ($m divides "lcm"(K)$); no finite FO or fixed-arity MSO-predicate basis; 1 regular-trace view works.], [Ch. 6]),
    ([#qid("Q11")], pill-yes(label: "Decidable"), [Faithful permutation views are FO-incomparable; minimal sufficient menus of unary/binary MSO word views & FO formulas are computable.], [Ch. 6]),
    ([#qid("Q12")], pill-yes(label: "Constructive"), [Supplied contextual rewrite equations on strings, rooted port graphs & coarse unrooted graphs compile into exact $<= 2$-D local PL motions.], [Ch. 8]),
    ([#qid("Q13")], pill-yes(label: "NP-complete"), [Finite coherent equivariant reversible updates iff invariant partition into admissible sections (decidable, NP-complete at fibre size 3).], [Ch. 8]),
    ([#qid("Q14")], pill-no(label: "Undecidable"), [Existence of a finite contextual path-equation basis collapsing parallel directed histories is undecidable even for terminating confluent graphs.], [Ch. 8]),
    ([#qid("Q15")], pill-no(label: "PSPACE-comp."), [Bounded-edit reachability between correct MLL proof nets is PSPACE-complete for every fixed budget $k >= 2$ and binary $k$.], [Ch. 7]),
    ([#qid("Q16")], pill-yes(label: "Decidable"), [Bounded Hamming sensitivity regular display synthesis is decidable for all total synchronous regular word relations (with exact bound).], [Ch. 8]),
    ([#qid("Q17")], pill-yes(label: "Classified"), [A single affinely $S_n$-equivariant convex swap polytope exists iff the swap graph $H$ is a path (the $(n-1)$-D permutohedron).], [Ch. 3]),
    ([#qid("Q18")], pill-semi(label: "Retired"), [Planar mass–spring verification in $2s+3$ samples; 1-pole, tree, template-strip decisions; hidden rates cancel; unrestricted exact synthesis retired.], [Ch. 9]),
    ([#qid("Q19")], pill-yes(label: "Classified"), [Jointly faithful partial convex swap panes classified by admissible ordered partitions (trees = paths & stars); max pane dim is always $n - 1$.], [Ch. 3]),
    ([#qid("Q20")], pill-semi(label: "Undecidable"), [Planar crossover existence for finite relation libraries is undecidable (positive search & fixed sweep-width synthesis work).], [Ch. 9]),
    ([#qid("Q21")], pill-no(label: "Superpoly."), [Exact linear extended formulations of MLL completions require superpolynomial size even for single-atom tensor-only forests (via TSP).], [Ch. 7]),
    ([#qid("Q22")], pill-no(label: "Undecidable"), [Synthesizing a two-way regular (2DFT) translator between semantically determined word views is undecidable even for a 1-bit target.], [Ch. 6]),
    ([#qid("Q23")], pill-semi(label: "Deferred (±1)"), [Constructive stateless role-assignment cover within $+1$ mode for every $H <= S_n$; exact for full naming, budgets 1, 2, 4, and $n <= 5, 10, 14$.], [Ch. 8]),
    ([#qid("Q24")], pill-yes(label: "Decidable"), [Sharp planar pin-conflict budget = (least near-unanimity arity) $minus 1$, identical to unrestricted wiring and decidable via Zhuk's theorem.], [Ch. 9]),
    ([#qid("Q25")], pill-semi(label: "Retired"), [Uniform planar spring approximation strictly separates from exact finite attainment; 1-pole & clique-free closure decided; general closure retired.], [Ch. 9]),
    ([#qid("Q26")], pill-yes(label: "Decidable"), [Existence and exact minimum spatial repaint radius for same-rank substitutions on ordered branching trees are decidable with regular synthesis.], [Ch. 8]),
    ([#qid("Q27")], pill-semi(label: "Undecidable"), [Coherent path-independent reversible word editing with *any* finite repaint radius is undecidable (already for equal-fibre projections).], [Ch. 8]),
    ([#qid("Q28")], pill-open(label: "Open Frontier"), [Planar $k$-consistency on pinned disks: Boolean, Mal'tsev, small-list, 3-element 2-decomposable & crossover cases solved; arbitrary finite $D$ open.], [Ch. 10]),
    ([#qid("Q29")], pill-yes(label: "Decidable"), [Free symmetric monoidal acyclic wiring recognition & exact inverse synthesis from presentation + equality oracle are decidable.], [Ch. 5]),
    ([#qid("Q30")], pill-semi(label: "Σ⁰₁-complete"), [Both fixed-budget minimization and existence of *any* finite unary MSO tree marking for FO readers are r.e.-complete (2-vs-impossible).], [Ch. 6]),
    ([#qid("Q31")], pill-no(label: "Π⁰₁-c / PP Dec."), [Single finite wire alphabet for multiple models: 5-diagram test, existence & minimization undecidable for acyclic wiring, *decidable* for PP diagrams.], [Ch. 5]),
    ([#qid("Q32")], pill-yes(label: "Decidable"), [Strict hypergraph/Frobenius junction recognition & exact inverse synthesis are decidable via Hilbert gradings + 6-condition junction test.], [Ch. 5]),
    ([#qid("Q33")], pill-yes(label: "Decidable"), [Free compact closed (bends + circles) recognition & synthesis are decidable via linear box counts + one-counter forest reachability.], [Ch. 5]),
    ([#qid("Q34")], pill-yes(label: "Decidable"), [Free cartesian sharing/deletion recognition & synthesis are decidable both from presentations (Petri + Gröbner) and directly from finite tables.], [Ch. 5]),
    ([#qid("Q35")], pill-open(label: "Open Frontier"), [Finite bridge-axiom kit for synchronous automatic submonoids: positive search & fixed kit size $k$ solved; unbounded recognition open.], [Ch. 6, 10]),
    ([#qid("Q36")], pill-semi(label: "Σ⁰₁-complete"), [Unrestricted finite regular independent pane labels for partial compatible-pair relations are r.e.-complete (total case is decidable).], [Ch. 6]),
    ([#qid("Q37")], pill-no(label: "Π⁰₁-hard"), [Finite bridge-kit existence for asynchronous specifications with commuting streams is not even semi-decidable (via 25-piece PCP reduction).], [Ch. 6]),
    ([#qid("Q38")], pill-yes(label: "Decidable"), [Simultaneous discovery of Frobenius junctions + arbitrary commutative scalar laws (erasure, parity, infinite units via cones) is decidable.], [Ch. 5]),
    ([#qid("Q39")], pill-semi(label: "Σ⁰₁-complete"), [Under per-size adjacent-swap promise, per-size search works, yet uniform finite-state comparator existence is r.e.-complete (even on forests).], [Ch. 3]),
    ([#qid("Q40")], pill-no(label: "co-r.e.-hard"), [Recognizing a globally jointly faithful family of onto graphical quotients is not even semi-decidable (already for 22 unary generators).], [Ch. 5]),
    ([#qid("Q41")], pill-semi(label: "Undecidable"), [Simultaneous simplicial meshing of two maps is undecidable even for rational PL maps with fibres $<= 2$ (via $2V$); positive QE search works.], [Ch. 4]),
    ([#qid("Q42")], pill-yes(label: "Per-Q Dec."), [Per-quotient intrinsic finite tuple code in homogeneous models is decidable & constructive; subject-wide guarantee is $Pi^0_1$-complete.], [Ch. 4]),
    ([#qid("Q43")], pill-no(label: "Mixed / Parked"), [Optimal uniform boxicity is undecidable even given upper bound $H$; 1-axis (interval) & $|F| <= 2$ boundedness are decidable; general $|F|$ parked.], [Ch. 4]),
    ([#qid("Q44")], pill-semi(label: "Σ⁰₁-complete"), [Feasibility of finite observation briefs (1 distinction) & 2-vs-1 pane minimization are undecidable on presentations; decidable on unary words.], [Ch. 5]),
    ([#qid("Q45")], pill-open(label: "Open Frontier"), [Finite shared FO vocabulary of two aligned homogeneous views: reduced to common Rado graph + correlated unary predicates; general case open.], [Ch. 10]),
    ([#qid("Q46")], pill-yes(label: "Decidable"), [Exact minimum-axis Euclidean coordinate sharing for compact semialgebraic metrics & observations is completely decidable and constructive.], [Ch. 4]),
    ([#qid("Q47")], pill-open(label: "Open Frontier"), [Finite graph assembly grammar (bounded clique-width): positive synthesis & parser extraction solved; negative failure recognition open.], [Ch. 10]),
    ([#qid("Q48")], pill-semi(label: "Parked"), [Uniform bounded-piece polygon dissections; rectangle sum-of-products solved constructively (`visual-proofs`); general brief parked on scope.], [Ch. 2]),
    ([#qid("Q49")], pill-semi(label: "Parked"), [Uniform finite-state growing bijections; odd-sum border rule illustrates constant-size pairing (`visual-proofs`); general brief parked on scope.], [Ch. 2]),
    ([#qid("Q50")], pill-semi(label: "Σ⁰₁-complete"), [Semialgebraic observational state views always constructible (Gröbner); 1D always polynomial; general polynomial state views r.e.-complete.], [Ch. 4]),
    ([#qid("Q51")], pill-open(label: "Open Frontier"), [Complete finite incidence language from one binary operation table (finite-type natural dualizability): reduced from arbitrary algebras; open.], [Ch. 10]),
  ),
)

#heading(level: 2, numbering: none)[Standalone Technical Essays & Domain Guides]

#guide-table(
  columns: (1.35fr, 2.9fr, 0.55fr),
  full: true,
  headers: ("Repository File", "Core Contribution", "Ch."),
  rows: (
    ([`affine-views.md`], [Affine face-interpolation solves all common-coordinate rational PL spans constructively yet remains undecidable for general semialgebraic spans.], [Ch. 4]),
    ([`bridge-operations.md`], [Feedback soundness cannot be inherited from serial+tensor closure; bijective relabelling transfers; reversible subgroup bridges always yield finite kits.], [Ch. 6]),
    ([`concepts-from-incidence.md`], [Finite Ramsey template test separates bounded tuple catalogues of *all* formal concepts from uncountably many concepts in homogeneous models.], [Ch. 4]),
    ([`dragging.md`], [Offline lift decidable (universal iff open); bounded-surface branch-cover ILP vs. torus undecidability; online lifting undecidable (cones) yet covering maps on finite fibres & graphs.], [Ch. 8]),
    ([`finite-model-choices.md`], [Orbit tests for definable queries, fixed-point equivariant design selection, view dominance, cross-carrier generation, and mark-alignment matchings.], [Ch. 4]),
    ([`finite-model-menus.md`], [Terminating exact optimal graphical menu synthesis from finite operation tables for both finite observation briefs and global faithfulness.], [Ch. 5]),
    ([`independent-word-labels.md`], [Decidable minimal independent pane labels for total synchronous relations; fixed-budget compatible-pair hardness; decidable Presburger additive bridge kits.], [Ch. 6]),
    ([`macro-boxes.md`], [Undecidability of opaque macro bases (3-box free group), PROP distributive laws, finite-model wiring bases (McKenzie), and proof-size ratios; decidable fixed-box linear-regularity.], [Ch. 5]),
    ([`order-views.md`], [Eppstein distance cuts characterize isometric token-order views (partial cubes) and synthesize exact minimum-token drawings from raw move graphs.], [Ch. 3]),
    ([`partial-proof-editing.md`], [Exact free-choice MLL link-extension menu is NP-complete even with a reference proof and depth $<= 2$, yet polytime on Q21's Hamiltonian-path family.], [Ch. 7]),
    ([`proof-surfaces.md`], [Marked strips + disk switching + 5D ambient isotopy realize symmetric MLL exactly; single-sheet genus formula $frac(1,2)"rank"_(bb(F)_2)(K_L)$ breaks gluing; intuitionistic sharing.], [Ch. 7]),
    ([`reversible-edge-edits.md`], [Exact minimum-radius single-edge local undo via rational subspaces; undecidable shape-changing tree edits; exact multi-pane repaint Pareto frontiers.], [Ch. 8]),
    ([`streaming-and-locality.md`], [Constructive one-way rational recovery, Choffrut subsequentiality & bounded-lag tests; decidable unbounded-radius spatial word selectors & fixed-radius trees.], [Ch. 6, 8]),
    ([`structural-wires.md`], [Uniqueness of bare structural maps, exact pure-scalar verifier (refuting naive context cancellation), finite forward search for `Q32`, and degree-$<= 2$ obstruction.], [Ch. 5]),
    ([`visual-cue-comparison.md`], [Fixed incidental-mark budgets (with layout choice) are decidable on regular domains; global relative dominance between two succinct views is undecidable (PFA cutpoint).], [Ch. 2]),
    ([`domain-problems/*.md`], [Permutation Lab 5 views, AM–GM vs. RMS visual proofs, square-dissection quality audit, linear shears, ultrametrics, Petri regions, legal cuts, binary-plane XOR pins, and 11-task catalogue.], [Ch. 1–2, 4, 6, 10]),
  ),
)
