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
    ([Forward & inverse law absorption], pill-yes(label: "Classified"), [Invariant $sans(A)/sans(L)/sans(E)/sans(U)$ profile, exact coverage & thresholds; separates initiality vs. min dim & canonicity, proves constructive inverse recoveries & PL-subdivision undecidability.], [Ch. 10]),
    ([Table-free spatial primitives & active enforcement], pill-yes(label: "Classified"), [Separates intrinsic affine, reflection, coordinate $(min, max)$ & incidence primitives from lookup tables; compiles minimal confluent Tier-$sans(L)$ rewrites & exact KKT/$L_1$/$L_oo$ repairs.], [Ch. 10]),
    ([Multi-doctrine coupling & heterogeneous gluing], pill-yes(label: "Constructive"), [Typed cospan pullbacks, iff Euclidean repair--projection commutation ($C = D times F$), flat-block holonomy atlases, seam preconditioning & interface-grouped Pareto pruning.], [Ch. 10]),
    ([Uniform & compositional carrier synthesis], pill-yes(label: "Constructive"), [Tag-free finite structure discovery & 32-primitive compositional carrier algebra across law-absorbing carriers ranked on non-scalarized Pareto fronts.], [Ch. 10]),
    ([Exact visual proofs, SONC & counterexamples], pill-yes(label: "Constructive"), [Auxiliary proofs, exact rational SONC/SOS & non-SONC cone obstructions, Pareto visual counterexamples, inductive parametric schematics & MLL proof nets.], [Ch. 10]),
    ([Exact real, conic, rigidity & $bb(Q)(alpha)$ geometry], pill-yes(label: "Constructive"), [Rational Schoenberg EDMs, Liu--Pataki facial reduction, Connelly stresses, Hermite/Sturm 2D CAD, balanced tropical curves & ordered $bb(Q)(alpha)$ $L D L^T$ (deg 1--6).], [Ch. 10]),
    ([Parallel quality, multi-modality, crossings & conditioning], pill-yes(label: "Classified"), [Exact cue warrant & parallel-vs.-sequential inversions, $ker O subset.eq ker T$ modality bridges, 3-term crossing burden decomposition, sharp packing $1/(2(ceil(sqrt(N))-1))$ & chart preconditioning.], [Ch. 10]),
    ([Declarative dragging (`D2`), hybrid walls & bidirectional lenses], pill-yes(label: "Constructive"), [Voronoi $delta/2$ & Federer reach, hybrid polynomial wall-crossing & atomic hysteresis, proof-by-dragging compilers, certified multi-view lenses & counterfactual provenance.], [Ch. 10]),
    ([Grammar-relative canonical carrier discovery], pill-yes(label: "Classified"), [Refutes clone-only anti-table barrier (one-hot mixed clone) & arbitrary-presentation total discovery (Adian--Rabin); proves residual separation, complete Horn obstructions, $A/theta_K(A)$ initiality, $S_n$ simplex forcing, forced non-uniqueness & direct-product obstructions.], [Ch. 10]),
    ([Interior unification & non-collapse limits], pill-yes(label: "Classified"), [7 abstract interior theorem families (coherent normalizers, Galois polarity, Chu transport, limits) + exact non-collapse proofs (rationalization/nonabelian holonomy, finite-catalog vs. ambient, difunctional/amalgamation coupling, halting dual wall).], [Ch. 10]),
    ([Policy-relative free theorems & universal visual proofs], pill-yes(label: "Classified"), [3 unrestricted-freeness impossibility theorems; premise-driven non-leakage vs. post-hoc plots, all-codimension stratum/induction soundness, infinite-bifurcation & affine-shear/$ell_1$ lower bounds, exact $2^m$ minimal axiom supports.], [Ch. 10]),
    ([Manipulative epistemology & fixed-candidate auditing], pill-yes(label: "Classified"), [Strict $cal(E)_0 subset.neq cal(E)_1 subset.neq cal(E)_2 subset.neq cal(E)_3$ hierarchy, midpoint $2^(-n-1)$ & Euclidean $d >= N-1$ trade-off laws, orbit-equivariant lifts & unified 21-coordinate Pareto auditor.], [Ch. 10]),
    ([Continuous comparison panels across resolutions], pill-semi(label: "Partial / Sharp"), [Exact in 1D & on all rational semilinear/polyhedral domains; sharp $m+1$ on radial $m$-balls; constant-rank bound $(q+1)(d+1)$; semialgebraicity essential ($bb(R)^3$ obstruction).], [Ch. 10]),
  ),
)
