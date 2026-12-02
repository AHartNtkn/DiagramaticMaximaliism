# Conceptual Framework for Diagrammatic Maximalism

**Diagrammatic maximalism** is the systematic realization of mathematical structure by geometric and combinatorial structure, with the objective of making mathematical construction, reasoning and proof directly manipulable.

The aim is not merely to illustrate mathematics after the fact, nor to collect isolated computability boundaries or domain catalogs. The aim is a coherent general theory explaining **when a geometric or combinatorial substrate genuinely carries mathematics**, **how multiple views and gestures coordinate**, and **what makes one diagram objectively clearer or more truthful than another**.

---

## 1. The Four Viewpoints

A diagrammatic representation is never judged from a single angle. Every domain design and every general theorem sits at the intersection of four interacting viewpoints:

| Viewpoint | Core question | What it yields |
| --- | --- | --- |
| **I. Structural (Algebraic & Categorical)** | What object kinds (primary and derived), equalities, operations, dualities, quotients, fibers, symmetries and universal properties exist in the subject? | Structural inventory, intrinsic vs. arbitrary choices, decompositions, and cross-kind maps. |
| **II. Ambient Geometric (Law Absorption)** | Which mathematical laws disappear automatically into the geometry of a carrier space, which illegal states become unrepresentable, and which theorems come *for free* from the space? | Substrate selection, native geometric operations, ambient-theorem proofs, and sharp geometric obstructions. |
| **III. Dynamic & Manipulative** | When a learner drags, rewires or edits a diagram, which degrees of freedom, constraints, invariants (what refuses to move) and singularities/bifurcations become directly felt? | Legal gesture semantics, invariant preservation, witness vs. endpoint separation, undo and lifting laws. |
| **IV. Perceptual & Epistemic Quality** | Which parallel spatial primitives (symmetry, containment, convexity, alignment, connectedness, crossing) are warranted by the subject, and which are misleading artifacts? | Objective comparisons separating mathematical warrant, parallel/sequential reader costs and empirical claims. |

Treating only one viewpoint in isolation creates predictable failures:
- **Structural without geometric** yields faithful tables and encodings that force the reader to simulate every axiom by hand.
- **Geometric without structural** yields suggestive pictures with hidden assumptions, unexamined degenerate cases, or broken equivalences.
- **Static without dynamic** misses how manipulation reveals invariants, constraints, and hidden branch choices.
- **Mathematical without perceptual/epistemic** conflates semantic faithfulness with readability, or treats a 2D figure as a sequential tape inspected one cell at a time.

---

## 2. Intrinsic Diagrammaticity: Law Absorption and Free Theorems

A foundational lesson of the programme is that **semantic faithfulness and local rewriting do not by themselves distinguish genuine geometry from a disguised encoding**:

- Every finite category admits a local path-gluing presentation whose rewrite rules simply encode its entire composition table ([path-gluing obstruction](../archive/docs/research/addressed/Q01.md)).
- Any algebraic certificate (such as the diagonal entries of $A = L^{\mathsf T} D L$) can be plotted as points above or below zero on a 1D rank line, giving a sound, checkable sign chart that performs almost no geometric reasoning of its own ([residual-refinement & rank-rail analysis](../archive/docs/research/addressed/Q54.md)).
- Entering an arbitrary finite operation table as a "native operation" in an abstract schema does not make it geometrically intrinsic; even clone membership alone fails as an anti-table barrier because one-hot encoding with coordinate routing and $\min/\max$ realizes *every* finite algebra inside an unrestricted mixed clone. Genuine geometric law absorption must therefore be **grammar-relative** (arity-bounded same-coordinate primitives without source-state indexing, obeying strict forced-clone laws and complete finite universal Horn obstructions) ([spatial-primitive separation](../archive/docs/research/addressed/Q92.md) · [canonical carrier discovery](../archive/docs/research/addressed/Q97.md)).

What separates an **intrinsically diagrammatic** representation from a disguised encoding or post-hoc plot is formalized by the presentation-relative resource theory of [law absorption](../archive/docs/research/addressed/Q56.md):

1. **Law absorption ($\mathsf{A}$ / $\mathsf{L}$ / $\mathsf{E}$ / $\mathsf{U}$).** Fix a subject $T = (\Sigma, \mathcal{A}, \mathcal{M}, \mathcal{L})$ and a substrate $\mathcal{S} = (\mathcal{C}, \equiv, \mathcal{O}, \mathcal{P}; \mathsf{N})$ with explicit native protocols $\mathsf{N}$, local rule schemas $R$, and external evaluators/verifiers $E$. Package realizability $\mathsf{Real}_j(F)$ ($j=0,1,2$) partitions laws—invariantly under symbol renaming and substrate isomorphism—into **ambiently absorbed** ($\mathsf{A}$, holding automatically on every well-formed configuration), **locally enforced** ($\mathsf{L}$, table-free local rewrites such as adjacent free-group cancellation), **extrinsically policed** ($\mathsf{E}$, requiring an external table or algebraic verifier), and **unsupported** ($\mathsf{U}$). Because transporting *all* operations through a bijection preserves the profile, diagrammaticity is strictly relative to declared native interfaces—not an informal property of words like *list* or *table*.
2. **Illegal-state exclusion vs. exact coverage.** Under an explicit reading $d_b : Q_b \to \mathcal{A}_b$ with $d_b \rho_b = \operatorname{id}_{\mathcal{M}_b}$, exact coverage $\rho_b(\mathcal{M}_b) = Q_b$ holds **if and only if** every configuration reads as legal ($d_b(Q_b) \subseteq \mathcal{M}_b$) **and** $d_b$ is injective (no redundant encodings, such as transitive edges in a DAG). Graded exclusion records exactly which invariants hold on every raw configuration:
   - *Discrete algebra:* perfect wire matchings ambiently absorb bijection, associativity, units and inversion with exact coverage; one-copy path gluing excludes serialized permutation paths for all $n \ge 2$ and realizes finite-category tables iff the category is discrete.
   - *Order & logic:* acyclic directed reachability absorbs all poset axioms; coordinate order on $\mathbb{R}^d$ realizes a finite poset iff $\dim(P) \le d$; exposed-face Boolean hulls absorb conjunction/entailment, admit exact face-signature set $\mathsf{Meet}^+(V_b)$ (precisely the models of valid Horn implications and denials), and have exact minimum affine dimension $d_{\mathrm{face}}(b) = \min_{S \in \mathsf{S}(b)}(\operatorname{rank}[\mathbf{1}\ S] - 1)$. Raw answer tables with independently stored derived cells violate conjunction/entailment, whereas primitive-only Boolean matrices obey them extensionally (differing in bounded-probe query cost).
   - *Convex mixtures, dynamics & post-hoc rails:* convex hulls absorb simplex mixtures with exact mean coverage; fixed-energy level-set traces absorb conservation iff $dH(X) = 0$ (ruling out damped flows, while leaving the timed ODE separate); signed rank rails absorb order/sign relations of supplied numbers but **not** consistency with a fixed source matrix $A$ or Boolean table $b$.
3. **Ambient-theorem inference ("free theorems").** Core domain deductions follow from native theorems of the ambient space: Hahn–Banach separation in convex geometry, Pythagoras and Thales in Euclidean geometry, Jordan curve separation and winding numbers in planar topology, Reidemeister/Desargues closure in incidence geometry, or Liouville area conservation in symplectic phase space. Because unrestricted extensional or runtime non-leakage is undecidable and unrestricted semantic bridges collapse freeness to a constant picture, genuine free inference is formalized **relative to an explicit construction and observation policy**—separating premise-driven ambient derivations (verified across all-codimension strata or complete predecessor-coverage induction with minimal ambient axiom support) from post-hoc answer plots and lookup tables ([free visual-proof proofs & auditor](../archive/docs/research/addressed/Q99.md)).
4. **Structural functoriality & exact limits of interior unification.** Symmetries, quotients, fibers and morphisms of the subject transport cleanly to symmetries, projections, slices and deformations of the geometry—without injecting arbitrary orderings, labels or bases as fake geometric facts. Across contrasting regimes, coherent idempotent normalizers, exact coverage retractions, Galois polarity, Chu transport, and interior signature amalgamation form a genuine shared interior—while sharp non-collapse impossibility theorems prove exactly why classical domain bridges (Pol–Inv, closed-cone Farkas separation, composite-modulus integral annihilators, nonabelian holonomy, and finite-catalog countermodel completeness) cannot be collapsed into one purely formal doctrine ([interior unification proofs & kernel](../archive/docs/research/addressed/Q98.md)).

Full theorems, benchmark ledgers, and exact verifiers: [law-absorption proofs & verifier](../archive/docs/research/addressed/Q56.md) · [inverse absorption & universal substrates](../archive/docs/research/addressed/Q67.md) · [active enforcement & repair](../archive/docs/research/addressed/Q87.md) · [interior unification & non-collapse](../archive/docs/research/addressed/Q98.md).

---

## 3. Atlas of Geometric Substrates and What They Give for Free

A geometric substrate is not a neutral canvas; it is a mathematical universe with built-in laws, free inferences, and hard limits:

| Substrate | Absorbed laws & illegal states excluded | Free geometric inferences | Typical obstructions |
| --- | --- | --- | --- |
| **Affine & convex geometry** | Convex combinations, barycentric mixtures, extreme-point generation. | Hyperplane separation (Farkas / Hahn–Banach), exposed-face containment ([implication polytopes](domain-problems/implication-geometry.md), [mixing hulls](domain-problems/mixing/README.md)). | High intrinsic dimension ($d_{\mathrm{face}}$); non-convex or non-affine symmetries; pairwise-consistent but globally inconsistent triples. |
| **Euclidean & inner-product geometry** | Metric distance, angle, orthogonality, rigid symmetries. | Orthogonal projection, Pythagoras, Cauchy–Schwarz, conic loci from symmetry axes ([AM–GM vs. RMS](domain-problems/visual-proofs.md)). | Cannot enforce order-only or purely combinatorial structure without introducing misleading metric coincidences; irrational algebraic fields $\mathbb{Q}(\alpha)$ required for regular polygons and some LMI witnesses. |
| **Order, poset & lattice geometry** | Reflexivity, antisymmetry, transitivity; Galois closures ([formal concepts](domain-problems/instance-views.md#deriving-a-new-object-kind-from-incidence)). | Upward/downward containment, meet/join cones, Alexandrov specialization order, Hasse covers. | Non-transitive relations, cyclic dynamics, coordinate order dimension $\dim(P)$, metric tradeoffs. |
| **Incidence & projective geometry** | Multi-way incidence, collinearity, point–line duality. | Closure theorems (Desargues, Pappus, Reidemeister 3-nets for loop associativity), dual reading. | Crossing clutter in flat projections; metric/inequality information absent. |
| **Planar & surface topology** | Continuous deformation (isotopy), connectedness, boundary gluing, strand bijectivity. | Jordan separation, crossing parity, winding number, homology/genus bounds ([proof surfaces](../archive/docs/research/addressed/proof-surfaces.md)). | Non-planar crossing obstructions; loss of rigid metric/quantitative data. |
| **String, hypergraph & port wiring** | Associativity, unit laws, monoidal interchange, Frobenius sharing or cartesian copying (when matched to doctrine). | Composition by gluing, local rewrite surgery, normal forms ([wiring calculi](domain-problems/structure.md)). | Fails when the subject is not freely generated by the wiring doctrine (e.g., effectful state, non-associative loops, continuous flows). |
| **Symplectic & phase-space geometry** | Continuous flows, energy/level-set conservation ($dH(X) = 0$), canonical coordinates $(q, p)$. | Level-curve confinement, separatrix topology, equilibrium classification, area preservation. | Breaks immediately under dissipation/damping ($dH(X) = -cp^2$) or non-Hamiltonian forcing; level sets alone do not enforce timed ODEs. |

---

## 4. The Four Modes of Diagrammatic Mathematics

Rather than forcing every subject into a single visual paradigm (such as string diagrams or finite tables), the programme distinguishes four complementary modes—each supported across both discrete and continuous mathematics:

1. **Diagrammatic calculi:** Geometric languages in which expressions, states and transformations are *constructed and computed* natively (wiring media, Euclidean compass-and-straightedge constructions, lattice/region operations, convex hulls).
2. **Proof geometries:** Diagrams denoting *proofs as mathematical objects in their own right*, specifying proof equivalence, intrinsic geometric correctness, composition/cut, and sharing sensitivity ([structure.md](domain-problems/structure.md#4-represent-proof-identity)).
3. **Visual proofs across families:** Geometric configurations whose ambient theorems establish a universal claim—including equality cases, degeneracies, and counterexamples on failure—across an infinite or continuous family of instances ([visual-proofs.md](domain-problems/visual-proofs.md)).
4. **Coordinated multi-view presentations & manipulation:** Multiple views of one object, relation or dynamical system linked by isomorphisms, projections, dualities, lifts or constraints—where dragging in one pane exposes invariants, fibers, witnesses and qualitative phase transitions across the others ([instance-views.md](domain-problems/instance-views.md), [interaction.md](domain-problems/interaction.md)).

---

## 5. Parallel Spatial Quality, Manipulative Epistemology, and Cross-Viewpoint Trade-Offs

Objective diagram quality separates three distinct grounds of judgment—formalized with exact reader, warrant, and manipulative-epistemology models ([diagram-quality.md](domain-problems/diagram-quality.md) · [spatial quality proofs](../archive/docs/research/addressed/Q58.md) · [manipulative epistemology & fixed-candidate auditor](../archive/docs/research/addressed/Q100.md)):

1. **Mathematical warrant and eliminability:** Every true salient geometric cue is classified as **Universal**, **Discriminative** (in an inclusion-minimal task certificate), or **Incidental**, paired with independent same-instance layout-eliminability ($L_j$) and instance-variation ($A_j$) counterexamples, plus the explicit semantic bridge $\forall(I,\lambda)\in\Omega,\ p_j(S(I,\lambda)) \Rightarrow F(I)$.
2. **Parallel spatial reading, strict interactive hierarchy & trade-off laws:** A parallel geometric reader strictly inverts sequential site-lookup rankings across combinatorial, order, and continuous worlds. Under a fixed observation vocabulary, interactive access forms a **strict four-level epistemic hierarchy**—static single-snapshot ($\mathcal{E}_0$) $\subsetneq$ memoryless reachable-set dragging ($\mathcal{E}_1$, exposing invariants and refuting accidental cues via $\operatorname{Reach}_{\mathcal G}(x) \cap \{\neg p\} \ne \varnothing$) $\subsetneq$ path/history-aware manipulation ($\mathcal{E}_2$, exposing hysteresis and base-return holonomy) $\subsetneq$ coupled multi-view editing ($\mathcal{E}_3$, exposing repair non-commutation and orbit-equivariant lift obstructions). Exact cross-viewpoint trade-off laws (including sharp midpoint absorption vs. $2^{-(n+1)}$ conditioning penalties and Euclidean $d \ge N-1$ dimension penalties) separate fixable defects from genuine non-scalarized Pareto-incomparable alternatives.
3. **Empirical human evidence:** Attention weights, visual fatigue and pedagogical transfer require empirical testing and must never be smuggled in as pure theorems.

---

## 6. Anti-Fixation Principle: Examples Are Probes, Never Destinations

A persistent hazard in diagrammatic research is **myopia**—either drilling indefinitely into hard decidability edge cases of one narrow theorem, or expanding sideways into standalone monographs on individual mathematical subjects. To keep the focus strictly on the **general theory**:

- Every general theoretical claim, quality criterion, or synthesis mechanism is stress-tested across **compact, contrasting mathematical worlds**—spanning discrete algebra, order/topology, convex/probabilistic geometry, and continuous dynamics.
- Specific domains ([Cross-domain probes](domain-problems/cross-domain-probes.md) and [Candidate test domains](domain-problems/TestDomains.md)) serve strictly as compact falsification probes to expose blind spots in a general principle, never as standalone destinations.

---

[Cross-domain probes](domain-problems/cross-domain-probes.md) · [Domain design guide](domain-problems/README.md) · [Mathematical methods](methods.md) · [Runnable tools](../tools/README.md) · [Open research frontier](research/README.md)
