# Q69 vocabulary and equality conventions

## Mathematical state, syntax, and semantic equality

**State ID.** A distinct string naming one member of the declared finite state set. State identity is string equality. Two distinct IDs remain distinct targets even when every rendered coordinate agrees.

**Domain model.** The mathematical datum assigned to a state ID by a domain adapter: a permutation, a literal swap word, an expression tree, a word in a rewrite alphabet, or a point on a specified continuous parameter domain. The generic checker does not execute this metadata. The domain tests verify the adapters' transitions and semantic readings.

**Literal word.** An ordered list of generator indices. Two lists are identical exactly when their lengths and entries agree. Evaluating a word gives a permutation. Equal evaluated permutations need not imply identical words.

**Expression-tree node record.** A record indexed by a path of child indices from the tree root. The two leaves labelled `a` in `ab+ac` are distinct path-indexed records with the same variable denotation. They are not one stored record or two references to one mutable record.

**Semantic equivalence.** A declared relation such as equal word evaluations or equal polynomial denotations. It differs from literal state identity, literal syntax equality, equality of record maps, and equality of one handle anchor.

**Quotient map.** A map q whose fibres identify a declared equivalence relation. A rendering factors through q when r = r̄ ∘ q. Then every fixed anchor extractor also factors through q. A gesture cannot uniquely distinguish two target IDs in one q-fibre using that anchor alone.

## Rendering and dragging

**Visual record.** A named declarative SVG drawing instruction with rational coordinates, a drawing kind, text, and declared axis-aligned extents. A record ID supplies correspondence across renders. A record may be absent in another state's render. The checker treats absence, changed text, changed kind, or changed coordinates as a changed record.

**Handle identity.** A persistent record ID h. Every source and target of a transition labelled h must provide that record. Its anchor is its `(x,y)` pair. The prototype's one persistent root handle tags the chosen rewrite subject; it does not identify every internal tree node across a reassociation.

**Gesture context.** The source state, selected layout, handle ID, legal target set, speculative target anchors, and tie rule captured at pointer-down. Pointer-move changes the preview state; it does not recompute that context.

**Pointer coordinate.** The desired anchor coordinate in the diagram's coordinate system. The browser converts client coordinates through the SVG transform and then uses the resulting decimal as a rational value. Exact finite selection refers to this rationalized coordinate. Native browser transforms and physical pointer measurements are not exact rational measurements.

**Speculative rendering.** Rendering each legal future state and extracting the same handle's anchor from each resulting record map. The prototype uses this procedure directly. It is an independent implementation of the nearest-target D2 model, not the complete Dragology library or a certification issued by its authors.

**Nearest-target set.** All target IDs attaining the least squared Euclidean distance to the pointer. The finite runtime retains this entire set and selects its Unicode-code-point least ID for deterministic behavior. The multiplicity warning remains visible.

**Unique reachability.** There exists a pointer where exactly one target minimizes distance. For finite nonempty target sets, every target has this property exactly when target anchors are pairwise distinct.

**Aliasing.** Distinct target IDs have equal anchors in the same fixed gesture. Their distance functions agree for all pointers. Aliasing is not the same as a tie between distinct anchors on a Voronoi boundary.

**Separation and margin.** δ is the minimum distance between distinct target anchors in one gesture. The largest uniform open ball, centered at each site, guaranteeing unique selection has radius δ/2. Certificates store δ² and margin² = δ²/4 exactly. Empty pair sets have infinite separation; unusable empty gestures are reported separately.

**Voronoi minimizer cell.** The set of pointers where one target is among the minimizers. It is an intersection of affine closed halfplanes. In the stated unweighted Euclidean model it is convex. A duplicate anchor gives two identical minimizer cells and no unique-selection region for either target.

## Continuous geometry

**Image set.** The subset A of the screen plane reached by an anchor map γ. It is distinct from γ's parameter domain and from its fibres. A circle traversed twice has the same image set and reach as a circle traversed once.

**Nearest-point projection.** P_A(u), the set of points of A minimizing distance from u. A single projected point need not select a single mathematical parameter.

**Medial set.** M_A = {u : P_A(u) has at least two distinct points}. Coincident descriptions of the same projected point are counted once. At the center of a circle, every point of the circle minimizes distance.

**Cut-locus closure.** The convention K_A = closure(M_A) used in this package. The term has other conventions in the literature. In this convention a point of K_A can have a unique continuous projection. For the parabola, (0,1/2) is such a point.

**Reach.** The infimum of d_A(u) over u in M_A, with empty infimum infinity. It is the sharp radius of the open tube in which every pointer has a unique nearest point. Statements at exactly that radius require a separate check.

**Monotonicity.** Nondecrease of a specified parameter along a specified oriented pointer trajectory. It requires a direction condition in addition to unique projection. Positive reach alone imposes no direction on the pointer.

**Covering sheet.** One inverse branch on an evenly covered neighborhood. For z ↦ z^k, k distinct lifts lie over every observed point. A chosen initial lift and continuous pointer path determine a unique continuation. A chart-dependent sheet label can jump while the lifted point stays continuous.

**Branch memory.** Retained information distinguishing the k possible lifts over one observed point. At least k memory values are necessary if every initial lift must be supported; a modulo-k sheet label suffices with local charts. The universal cover R → S¹ instead requires an unbounded winding count. The demonstrator uses an exact integer turn counter and draws the resulting phase numerically.

**Sampling condition.** Every true angular increment between consecutive nonsingular pointer samples must have absolute value strictly below π for the short-arc continuation rule. An antipodal pair is reported as undersampled. Endpoints cannot certify that unobserved extra turns did not occur.

## Synchronization and rewrites

**Synchronized state.** A tuple satisfying a declared relation S. A pane observes a projection of S. The prototype stores one authoritative state ID and derives every pane from the same current preview.

**Lift fibre.** All synchronized states projecting to a requested pane value. No members means the request is inconsistent; multiple members means the pane value underdetermines the synchronized state. A memoryless exact state recovery exists for all reachable values precisely when every such fibre is a singleton.

**Locality support.** A declared set of record IDs allowed to change during a rewrite. Complement preservation means literal equality of every record map entry outside that set, including absence. The moving handle must also remain in the action's declared screen region.

**Independent square.** Four declared states and four legal transitions with a common source and join, disjoint change supports, fixed complement records, and disjoint convex screen regions. The checker verifies these conditions. Fixed independent interpolants then define a two-parameter square whose opposite boundary routes are homotopic relative endpoints.

**Overlapping critical pair.** Two rewrite rules applied at intersecting word intervals or tree paths from one source. It is not an independent square. Equal denotations or a common descendant do not, by themselves, supply a homotopy of specified screen paths.

**Endpoint repaint area.** The exact area of the union of declared before/after extent rectangles for changed records. This is a deterministic rendering-cost proxy. It is neither the area swept during an animation nor a measured browser-pixel cost.

## Native laws, reading cost, synthesis, and trust

**Observed render equation.** Equality of two normalized finite render maps. It establishes that one declared pair looks identical according to the record contract. It does not prove an ambient law over all well-formed substrate states.

**Native law.** A law proved from a declared substrate and its fixed operations. The executable theorem library supports boundary matchings with gluing, path tracing, identity, and reversal. It checks every supplied render's applicability and uses the general matching theorem for the laws. Other native protocols require their own proofs; absence of a library template is not a mathematical impossibility verdict.

**Grounded reader call.** A fixed selector and a domain-independent operation on selected visual records. Scalar calls read one coordinate or text value. Spatial calls test collinearity, common x/y coordinate, or proper interior crossing of selected straight segments. Calls cannot read model metadata or query answers. Unit cost is an explicit abstract reader model, not a claim about human perception or computation time.

**Pareto dominance.** At least equal numerical quality in every listed direction, supersets of both observed-law and ambient-law sets, and at least one strict improvement. The synthesizer retains every candidate not dominated by another disclosed candidate. Different equal-sized law sets remain incomparable.

**Exact certificate.** An input-bound report whose complete contents are independently recomputed with rational arithmetic and algebraic definitions. It certifies the supplied finite transition/render tables and supported analytic descriptors. It does not establish a domain adapter's unexpressed intended semantics or solve arbitrary renderer programs.

**Source freeze.** A complete SHA-256 ledger for executable core sources and selected formal documents, created before the fourth-domain selection. A data-only encoder written later occupies the reserved `holdout/` directory. The replay checks both frozen-source coverage and the receipt's binding to the exact manifest bytes. This is reproducible local provenance, not an external timestamp authority.
