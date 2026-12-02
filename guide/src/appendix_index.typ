#import "theme.typ": *

#pagebreak(weak: true)
#current-part.update("Appendix · Thematic Decision Reference")
#heading(level: 1, numbering: none)[Appendix: Thematic Decision Reference]

This reference table summarizes every major construction, classification, computability boundary, and open problem covered in this guide, grouped by mathematical topic so you can look up any design guarantee at a glance.

#heading(level: 2, numbering: none)[Geometry, Views, Models, and Visual Quality]

#guide-table(
  columns: (1.55fr, 0.85fr, 2.0fr, 0.45fr),
  full: true,
  headers: ("Problem", "Status", "Sharp Criterion or Obstruction", "Ch."),
  rows: (
    ([Native composition vs. disguised encoding], pill-yes(label: "Separated"), [Gluing + matching-label 1-in/1-out contraction accepts wires & directed graphs, rejects lists & non-discrete tables.], [Ch. 1]),
    ([Linear observations & canonical lifts], pill-yes(label: "Classified"), [Compatible readings = $"im" T$; invertible shears destroy invariant lifts whenever $ker T eq.not 0$ and $y eq.not 0$.], [Ch. 1]),
    ([Cluster dendrogram metric recovery], pill-yes(label: "Classified"), [Height-labelled hierarchy recovers original distances iff the space is an ultrametric (otherwise minimax chain distance).], [Ch. 1]),
    ([Endpoint-to-history synthesis], pill-yes(label: "Decidable"), [Equivariant history via stabilizer-fixed edges; literal edge-by-edge extension iff reachable graph is a rooted out-tree.], [Ch. 1]),
    ([Sum-of-products area dissection proofs], pill-yes(label: "Constructive"), [Slice rectangles along cumulative summands and match unordered variable pairs; symmetry axes derive AM–GM vs. RMS loci.], [Ch. 2]),
    ([Implication polytopes & separable incidences], pill-yes(label: "Constructive"), [0/1 hull exposed faces certify finite implications; rank factorization separates semialgebraic two-input judgments into point/hyperplane signs.], [Ch. 2]),
    ([Residual-refinement proof & edit synthesis], pill-yes(label: "Constructive"), [Shared `REFINE`/`ZERO_FACE`/`QUOTIENT`/`EMBED` kernel generates certified diagrams for finite implications, rational quadratics & projection edits.], [Ch. 2]),
    ([Visual cue quality (fixed budget vs. relative)], pill-no(label: "Mixed / Undec."), [Fixed incidental-mark budget (with layout choice) is decidable; global relative comparison of two renderers is undecidable (PFA).], [Ch. 2]),
    ([Single affine-symmetric convex swap display], pill-yes(label: "Classified"), [Exists iff swap graph $H$ is a path (the $(n-1)$-D permutohedron); flat crossing-free arcs work iff $H$ is a path on at most four vertices.], [Ch. 3]),
    ([Jointly faithful partial convex swap panes], pill-yes(label: "Classified"), [Exists iff admissible ordered partitions cover all edges & separate all positions (trees = paths & stars); max pane dim $= n - 1$.], [Ch. 3]),
    ([Token-order display from a raw move graph], pill-yes(label: "Decidable"), [Exact isometric swap display iff partial cube (Eppstein distance cuts); uniform finite-state comparator across sizes is $Sigma^0_1$-complete.], [Ch. 3]),
    ([Single finite model symmetries & views], pill-yes(label: "Decidable"), [Orbits = definable queries; fixed points = equivariant design; $"Aut"(V) <= "Aut"(W)$ = dominance; Hall/orbit matchings = alignment.], [Ch. 4]),
    ([Independent controls, refinement & Petri nets], pill-yes(label: "Decidable"), [Legal cuts form a Boolean algebra; stable refinement gives coarsest congruence; 0/1 regions synthesize minimal elementary nets.], [Ch. 4]),
    ([Formal concepts & intrinsic quotient marks], pill-yes(label: "Per-Q Dec."), [Ramsey templates separate finite tuple concept catalogues from uncountable explosions & code any specified quotient; subject-wide is $Pi^0_1$-c.], [Ch. 4]),
    ([Simultaneous meshes & affine interpolation], pill-semi(label: "Undecidable"), [Simplicial meshing undecidable even for PL maps with fibres $<= 2$ (via $2V$); affine face interpolation solves all rational PL spans, undecidable in general.], [Ch. 4]),
    ([Minimum Euclidean metric coordinate sharing], pill-yes(label: "Decidable"), [Nash-cell finite evaluation rank + Gram form + PSD block decomposition $sum A_S = I_r$ synthesizes exact minimum axes.], [Ch. 4]),
    ([Uniform interval-box dimension (boxicity)], pill-no(label: "Mixed / Undec."), [1-axis (interval) & $|F| <= 2$ boundedness are decidable; computing optimal uniform dimension is undecidable even given upper bound $H$.], [Ch. 4]),
    ([Observational state coordinates (polynomial)], pill-semi(label: "Σ⁰₁-complete"), [Semialgebraic state view always constructible (Gröbner); 1D always polynomial; general polynomial state views are r.e.-complete.], [Ch. 4]),
  ),
)

#heading(level: 2, numbering: none)[Wiring Media, Observations, and Cross-Language Bridges]

#guide-table(
  columns: (1.55fr, 0.85fr, 2.0fr, 0.45fr),
  full: true,
  headers: ("Problem", "Status", "Sharp Criterion or Obstruction", "Ch."),
  rows: (
    ([Single exact wiring medium (all 4 media)], pill-yes(label: "Decidable"), [Acyclic wiring, compact bends, cartesian sharing (presentations & finite tables), and Frobenius junctions (strict & arbitrary scalars) are all decidable.], [Ch. 5]),
    ([Linear-regular rules (fixed vs. new primitives)], pill-no(label: "Mixed / Undec."), [Decidable on fixed displayed boxes; undecidable if primitive replacement is allowed (even with an equality decider).], [Ch. 5]),
    ([Opaque macro bases, PROP splits & finite-model bases], pill-no(label: "Undecidable"), [All undecidable (Mihailova 3-box trap, Rabin group triviality, McKenzie--Tarski); finite aperiodic action theories factor uniquely.], [Ch. 5]),
    ([Faithful gluing of finite monoid calculi], pill-no(label: "Undecidable"), [Not even semi-decidable for faithfulness (Jackson weak amalgam); specific mixed equations ($a x = b x$, group norms) normalize cleanly.], [Ch. 5]),
    ([One wire alphabet for multiple relational models], pill-no(label: "Π⁰₁-c / PP Dec."), [5-diagram criterion; existence & minimization undecidable for acyclic wiring, yet completely *decidable* for primitive-positive diagrams.], [Ch. 5]),
    ([Multi-pane graphical quotients & finite briefs], pill-no(label: "Undec. / Fin. Dec."), [Global faithfulness is co-r.e.-hard; finite briefs & 2-vs-1 minimization are r.e.-complete on presentations, yet *decidable* from finite operation tables.], [Ch. 5]),
    ([Universal incidence carriers & vertex-merge traces], pill-yes(label: "Decidable"), [Polygons/stencils encode all finite schemas (rigid Euclidean fails); subset-pair BFS decides merge traces & Geiger $A^m$ synthesizes PP wiring.], [Ch. 6]),
    ([Power-cycle views & minimal MSO word menus], pill-yes(label: "Classified"), [Power-cycle FO lattice = supernatural numbers (no finite FO/MSO-predicate basis); minimal unary/binary MSO word menus are computable.], [Ch. 6]),
    ([Unary MSO node markings for FO tree readers], pill-semi(label: "Σ⁰₁-complete"), [Both fixed-budget minimization and *any* finite palette existence are r.e.-complete (2-vs-impossible); decidable under joint budget + rank caps.], [Ch. 6]),
    ([One-way streaming vs. two-way word translators], pill-no(label: "Mixed / Undec."), [One-way rational always works; subsequential (Choffrut) & bounded lag are decidable; two-way 2DFT translation is undecidable even for 1 bit.], [Ch. 6]),
    ([Independent pane labels (total vs. partial)], pill-semi(label: "Mixed / Σ⁰₁-c"), [Total synchronous relations admit exact minimum vocabularies; partial compatible-pair specifications are r.e.-complete.], [Ch. 6]),
    ([Finite cross-language bridge axiom kits], pill-no(label: "Mixed / Π⁰₁"), [Bijective relabellings, Presburger additive multisets, and reversible subgroup bridges work; one-way asynchronous commuting streams are $Pi^0_1$-hard.], [Ch. 6]),
  ),
)

#heading(level: 2, numbering: none)[Proofs, Interactive Editing, Dragging, Physics, and Open Problems]

#guide-table(
  columns: (1.55fr, 0.85fr, 2.0fr, 0.45fr),
  full: true,
  headers: ("Problem", "Status", "Sharp Criterion or Obstruction", "Ch."),
  rows: (
    ([Higher-dimensional pasting faithfulness], pill-no(label: "Dim-4 Wall"), [Always faithful in dim $<= 3$ & decidable in all dims under intersection promise; unrestricted cell reuse is undecidable (r.e.-c bad) at dim 4.], [Ch. 7]),
    ([Classical Hughes cuts vs. MLL proof surfaces], pill-no(label: "Collapse / Strips"), [Hughes cut collapses to 1 arrow per entailment; MLL marked strips + disk switching are exact, while one sheet forces genus $frac(1,2)"rank"_(bb(F)_2)(K_L)$.], [Ch. 7]),
    ([MLL reconfiguration, LPs & free hint menus], pill-no(label: "Hard / Poly."), [Reconfiguration ($k >= 2$) is PSPACE-c; exact LPs are superpolynomial (TSP); free hint menus are NP-c (yet polytime on the TSP family).], [Ch. 7]),
    ([Dependent $Pi$-types & identity-path transport], pill-yes(label: "Π Decidable"), [Native bounded-template port-graph normalization decides $Pi$-type $beta eta$-equality; path transport = presented groupoid (undecidable w/ rels).], [Ch. 7]),
    ([Continuous local PL rewrites & history bases], pill-no(label: "Mixed / Undec."), [Supplied contextual equations compile into $<= 2$-D PL motions; deciding finite directed history bases is undecidable even for confluent systems.], [Ch. 8]),
    ([Read-only repaint sensitivity & spatial radius], pill-yes(label: "Decidable"), [Bounded Hamming sensitivity on words & exact minimum spatial radius on words and same-rank trees are decidable; shape-changing trees undecidable.], [Ch. 8]),
    ([Editable partial views & local undo], pill-no(label: "Path-Ind. Wall"), [Finite coherent sections decidable (NP-c); unbounded single-edge local undo decidable (min $R$); unbounded path-independent local undo undecidable.], [Ch. 8]),
    ([Continuous dragging, branch memory & modes], pill-no(label: "Mixed / +1 Opt."), [Offline lift decidable (universal iff open); surface branch-cover ILP vs. torus undecidability; online lift = covering maps on finite fibres (undecidable on cones); stateless modes constructive within $+1$.], [Ch. 8]),
    ([Planar crossovers vs. pin-conflict budgets], pill-yes(label: "Mixed / Dec."), [Planar crossover recognition is undecidable, yet sharp planar pin-conflict budget = (least near-unanimity arity) $minus 1$ is completely decidable.], [Ch. 9]),
    ([Planar mass--spring synthesis & closure], pill-semi(label: "Mixed / Sep."), [Static circular-minor test exact; $2s+3$ dynamic samples verify; hidden rates cancel; approximation strictly separates from exact attainment.], [Ch. 9]),
    ([Forward & inverse law absorption (Q56, Q67)], pill-yes(label: "Classified"), [Invariant $sans(A)/sans(L)/sans(E)/sans(U)$ profile, exact coverage & thresholds (Q56); Q67 (`62` cases, `132` tests) separates initiality vs. min dim, proves table-only Latin Alexander inverse, submodular-base edge criterion, smooth leaf-relation quotients + Möbius holonomy, sharp 2-pane mean split & PL-subdivision undecidability.], [Ch. 10]),
    ([Parallel spatial quality, crossings & $epsilon$-robust charts (Q58, Q63, Q75)], pill-yes(label: "Classified"), [Q58 exact Bellman/row-span/Sturm analyzer; Q63 (`110` tests, blind Petersen) 3-term burden decomposition & Fano $5=2+1+2$; Q75 (`74` tests, `17` `-I` systems, `18` LP optima) proves $N$-target packing $1/(2(ceil(sqrt(N))-1))$, midpoint chain $2^(-n-1)$, grid non-monotonicity & gain `536169/203`.], [Ch. 10]),
    ([Uniform & compositional synthesis (Q55, Q59)], pill-yes(label: "Constructive"), [Tag-free Q55 (`tools/substrate_synthesizer/`, 10 carriers, `126` tests) + Q59 combinator algebra (`69` tests, `154`-file freeze, `58` native scenes, `646` countercodes, Horn & conjugation proofs, blind $C_2 times C_2$ action + transporter).], [Ch. 10]),
    ([Continuous & nonlinear visual proofs (Q57, Q60)], pill-yes(label: "Constructive"), [Q57 (`54` tests) covers quadratic means, $7 times 7$ Venn impossibility, strong subadditivity & quartic double-well; Q60 (`66` tests, `109` intervals) adds Gröbner/Sturm Hopf & Lotka--Volterra cycles, Legendre--Fenchel duals, evolute caustics & $Delta_7$ fibers (honest FitzHugh--Nagumo wall).], [Ch. 10]),
    ([Auxiliary/SONC proofs, proof nets & counterexamples (Q62, Q65, Q70, Q74)], pill-yes(label: "Constructive"), [Q62 (`106` tests) auxiliary proofs; Q65 (`72` tests, `23` records / `6` holdouts, DOM `1280`/`480`, `512` port-boundary graphs) MLL DR & Plump DPO confluence wall; Q70 (`104` Py + `44` Node) SONC & `(x+y+z)^2` obstruction; Q74 (`89` Py tests, `4,344` Node) visual counterexamples & refutation drag paths.], [Ch. 10]),
    ([Live views, dualities & game bifurcations (Q61, Q64, Q66)], pill-yes(label: "Constructive"), [Q61 (`31,120` transitions) certifies draggable panes; Q64 ($K_5$ holdout) synthesizes Galois/character/Alexandrov dualities; Q66 (`64` Py + `17` Node tests) syncs game trees/envelopes/polytopes across exact algebraic fields ($sqrt(3), sqrt(2)$).], [Ch. 10]),
    ([Declarative Dragging, hybrid combinators, proof-by-dragging & lenses (Q69, Q71, Q72, Q73)], pill-yes(label: "Constructive"), [Q69 (`17` `-I` systems, blind $K_3$) Voronoi $delta/2$ & Federer reach; Q72 (`85` tests, `9` isolated worlds, `24` rejections, `12` byte-identical outputs) hybrid wall-crossing & atomic hysteresis; Q71 (`657` `-I` runs, `512`-CNF) proof-by-dragging; Q73 (`109` tests, `60,934` Node) bidirectional lenses & counterfactual highlighting.], [Ch. 10]),
    ([Parametric zoom, algorithms, functors & probability (Q68, Q76, Q77, Q78)], pill-yes(label: "Constructive"), [Q68 (`67` tests, $M_2(bb(F)_2) times bb(F)_3$) schematics & zoom; Q76 (`47` Py + `17` Node, blind Gale--Shapley) algorithm geometry; Q77 (`70` tests, `9` `-I` diagrams) staircase inflation, $bb(Z)/4$ cocycle & pullbacks; Q78 (`52` tests, `814` Node, blind 2D OT) conditioning mosaics, Kantorovich OT & martingale trees.], [Ch. 10]),
    ([Higher categories, operators, gluing & homology (Q79, Q80, Q81, Q82)], pill-yes(label: "Constructive"), [Q79 (`109` Py + `1,020` Node, Chrome pass, blind $S_3$) 2D/3D/4D isotopy & $K_5$/$P_4$; Q80 (`38` Py + `12` Node, `5,145` cells) SVD/Jordan/$W(A)$/EP monodromy; Q81 (`240` Py, `1,671` Node) gluing, holonomy & seam gain; Q82 (`161` Py, `1,867` Node, Klein bottle) SNF torsion & bottleneck stability.], [Ch. 10]),
    ([Universal theory, curved/symplectic & symmetry (Q83, Q84, Q85)], pill-yes(label: "Constructive"), [Q83 (`69` tests incl. `18` refutations, blind Hamming/Steane CSS) `q83.substrate/1` IR & 4 sharp meta-theorems; Q84 (`70` tests, `59` rejections, genus-2 torus) cyclotomic Gauss--Bonnet & 4D symplectic; Q85 (`50` tests, blind $C_3$ + $A_3$) Cartan/Weyl & factor-2 $C_4$ CST syzygy.], [Ch. 10]),
    ([Conic/rigidity, active $sans(L)/sans(E)$ repair & multi-modality (Q86, Q87, Q88)], pill-yes(label: "Constructive"), [Q86 (`82` tests, `38` `-I` replays, blind 3D/$K_5$/4x4 weak LMI) Schoenberg EDMs, Liu--Pataki facial reduction & Connelly stresses; Q87 (`66` Py + `11,981` Node, blind World 4) $sans(A)/sans(L)/sans(E)/sans(U)$ rewrites, KKT/$L_1$/$L_oo$ repair & $M_k$ Pareto; Q88 (`91` Py + `2,666` Node, blind cubics) $ker O subset.eq ker T$, $B_3$ inversion & visual--linear bridge.], [Ch. 10]),
    ([Semialgebraic, concurrency, coupling, spatial primitives & $bb(Q)(alpha)$ (Q89--Q93)], pill-yes(label: "Constructive"), [Q89 (`58` jobs, `1,024` signs) Hermite/Sturm CAD & Viro; Q90 (`122,429` checks, Chromium pass) traces, Dilworth/2D dim & Petri spurious markings; Q91 (`84+13` rejections, live interop `27` receipts) `q91.receipt/1` & iff commutation; Q92 (`64` cases) table-free primitives; Q93 (`45 times 2 + 13` rejections, `d=631`) $bb(Q)(alpha)$ $L D L^T$ closing `Q86` $sqrt(2)$ LMI, Perles & heptagon.], [Ch. 10]),
    ([Continuous comparison panels across resolutions], pill-semi(label: "Partial / Sharp"), [Exact in 1D & on all rational semilinear/polyhedral domains; sharp $m+1$ on radial $m$-balls; constant-rank bound $(q+1)(d+1)$; semialgebraicity essential ($bb(R)^3$ obstruction).], [Ch. 10]),
    ([Tier 1 · General Theory Core (4)], pill-open(label: "Tier 1 (4)"), [Canonical carrier discovery from specification alone (Q97), genuine interior unification vs. non-collapse (Q98), free theorems & certified universal visual proofs (Q99), and manipulative epistemology, cross-viewpoint trade-offs & fixed-candidate auditing (Q100).], [Ch. 10]),
  ),
)
