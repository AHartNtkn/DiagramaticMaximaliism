# Conceptual Framework for Diagrammatic Maximalism

**Diagrammatic maximalism** is the systematic realization of mathematical structure by geometric and combinatorial structure, with the objective of making mathematical construction, reasoning and proof directly manipulable.

The aim is not merely to illustrate mathematics after the fact, nor to collect isolated computability boundaries over finite tables. The aim is a coherent theory explaining **when a geometric or combinatorial substrate genuinely carries mathematics**, **how multiple views and gestures coordinate**, and **what makes one diagram objectively clearer or more truthful than another**.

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

A foundational lesson of the programme ([Q01](../archive/docs/research/addressed/Q01.md) and [Q54](../archive/docs/research/addressed/Q54.md)) is that **semantic faithfulness and local rewriting do not by themselves distinguish genuine geometry from a disguised encoding**:

- Every finite category admits a local path-gluing presentation whose rewrite rules simply encode its entire composition table ([Q01](../archive/docs/research/addressed/Q01.md)).
- Any algebraic certificate (such as the diagonal entries of $A = L^{\mathsf T} D L$) can be plotted as points above or below zero on a 1D rank line, giving a sound, checkable sign chart that performs almost no geometric reasoning of its own ([Q54](../archive/docs/research/addressed/Q54.md)).

What separates an **intrinsically diagrammatic** representation from a disguised encoding or post-hoc plot are four properties:

1. **Law absorption.** Equational, relational or topological laws of the subject become *automatic tautologies* of the ambient substrate—requiring zero explicit rewrite rules or mental bookkeeping. (In strand diagrams, associativity and bijectivity are absorbed by topological composition of strands; in a Hasse diagram, transitivity is absorbed by upward reachability; in a convex hull, closure under mixing is absorbed by convexity.)
2. **Illegal-state exclusion.** Invalid configurations are unrepresentable in the geometric carrier itself, rather than merely flagged after the fact. (You cannot draw a non-bijection with $n$ unbroken strands; you cannot place a point inside a convex hull that is not a valid mixture; you cannot move off a Hamiltonian level curve in a conserved flow.)
3. **Ambient-theorem inference ("free theorems").** Core domain deductions follow from native theorems of the ambient space: Hahn–Banach separation in convex geometry, Pythagoras and Thales in Euclidean geometry, Jordan curve separation and winding numbers in planar topology, Reidemeister/Desargues closure in incidence geometry, or Liouville area conservation in symplectic phase space.
4. **Structural functoriality.** Symmetries, quotients, fibers and morphisms of the subject transport cleanly to symmetries, projections, slices and deformations of the geometry—without injecting arbitrary orderings, labels or bases as fake geometric facts.

Formalizing law absorption and proving sharp obstructions to it across substrates is the core foundational target of [Q56](research/open/Q56-request-01.md).

---

## 3. Atlas of Geometric Substrates and What They Give for Free

A geometric substrate is not a neutral canvas; it is a mathematical universe with built-in laws, free inferences, and hard limits:

| Substrate | Absorbed laws & illegal states excluded | Free geometric inferences | Typical obstructions |
| --- | --- | --- | --- |
| **Affine & convex geometry** | Convex combinations, barycentric mixtures, extreme-point generation. | Hyperplane separation (Farkas / Hahn–Banach), exposed-face containment ([implication polytopes](domain-problems/implication-geometry.md), [mixing hulls](domain-problems/mixing/README.md)). | High intrinsic dimension; non-convex or non-affine symmetries; pairwise-consistent but globally inconsistent triples. |
| **Euclidean & inner-product geometry** | Metric distance, angle, orthogonality, rigid symmetries. | Orthogonal projection, Pythagoras, Cauchy–Schwarz, conic loci from symmetry axes ([AM–GM vs. RMS](domain-problems/visual-proofs.md)). | Cannot enforce order-only or purely combinatorial structure without introducing misleading metric coincidences. |
| **Order, poset & lattice geometry** | Reflexivity, antisymmetry, transitivity; Galois closures ([formal concepts](domain-problems/instance-views.md#deriving-a-new-object-kind-from-incidence)). | Upward/downward containment, meet/join cones, Alexandrov specialization order, Hasse covers. | Non-transitive relations, cyclic dynamics, metric or quantitative tradeoffs. |
| **Incidence & projective geometry** | Multi-way incidence, collinearity, point–line duality. | Closure theorems (Desargues, Pappus, Reidemeister 3-nets for loop associativity), dual reading. | Crossing clutter in flat projections; metric/inequality information absent. |
| **Planar & surface topology** | Continuous deformation (isotopy), connectedness, boundary gluing, strand bijectivity. | Jordan separation, crossing parity, winding number, homology/genus bounds ([MLL strips & surfaces](../archive/docs/research/addressed/proof-surfaces.md)). | Non-planar crossing obstructions; loss of rigid metric/quantitative data. |
| **String, hypergraph & port wiring** | Associativity, unit laws, monoidal interchange, Frobenius sharing or cartesian copying (when matched to doctrine). | Composition by gluing, local rewrite surgery, normal forms ([wiring calculi](domain-problems/structure.md)). | Fails when the subject is not freely generated by the wiring doctrine (e.g., effectful state, non-associative loops, continuous flows). |
| **Symplectic & phase-space geometry** | Continuous flows, energy/level-set conservation, canonical coordinates $(q, p)$. | Level-curve confinement, separatrix topology, equilibrium classification, area preservation. | Breaks immediately under dissipation/damping or non-Hamiltonian forcing (exposing what conservation actually bought). |

---

## 4. The Four Modes of Diagrammatic Mathematics

Rather than forcing every subject into a single visual paradigm (such as string diagrams or finite tables), the programme distinguishes four complementary modes—each supported across both discrete and continuous mathematics:

1. **Diagrammatic calculi:** Geometric languages in which expressions, states and transformations are *constructed and computed* natively (wiring media, Euclidean compass-and-straightedge constructions, lattice/region operations, convex hulls).
2. **Proof geometries:** Diagrams denoting *proofs as mathematical objects in their own right*, specifying proof equivalence, intrinsic geometric correctness, composition/cut, and sharing sensitivity ([structure.md](domain-problems/structure.md#4-represent-proof-identity)).
3. **Visual proofs across families:** Geometric configurations whose ambient theorems establish a universal claim—including equality cases, degeneracies, and counterexamples on failure—across an infinite or continuous family of instances ([visual-proofs.md](domain-problems/visual-proofs.md)).
4. **Coordinated multi-view presentations & manipulation:** Multiple views of one object, relation or dynamical system linked by isomorphisms, projections, dualities, lifts or constraints—where dragging in one pane exposes invariants, fibers, witnesses and qualitative phase transitions across the others ([instance-views.md](domain-problems/instance-views.md), [interaction.md](domain-problems/interaction.md)).

---

## 5. Parallel Spatial Quality and Dynamic Invariants

Objective diagram quality must separate three distinct grounds of judgment ([diagram-quality.md](domain-problems/diagram-quality.md)):

1. **Mathematical warrant:** Does a conspicuous feature (an alignment, equal length, symmetry, containment, crossing, or shared area) follow from the hypotheses for *every* legal instance, or is it an artifact of one specialized drawing or layout? Perturbation and real quantifier elimination test this directly.
2. **Reader model (parallel spatial vs. sequential lookup):** A human reader does not inspect a geometric figure like a Turing tape head reading one cell at a time. Parallel visual primitives—enclosure, convexity, symmetry, collinearity, connectivity, slope, and visual chunking—can make global invariants legible at a glance, whereas dense tables charge sequential lookup and cluttered wire bundles charge path tracing. Formalizing parallel spatial reader models alongside manipulative invariants is the focus of [Q58](research/open/Q58-request-01.md).
3. **Empirical human evidence:** Attention weights, visual fatigue and pedagogical transfer require empirical testing and must never be smuggled in as pure theorems.

---

## 6. Anti-Fixation Principle: Examples Are Probes, Never Destinations

A persistent hazard in diagrammatic research is **single-domain fixation**—treating one fertile example (wiring diagrams, planar springs, pendulums, or Boolean tables) as a stand-in for all of mathematics. To prevent replacing one fixation with another:

- Every general theoretical claim, quality criterion, or synthesis mechanism must be stress-tested across **contrasting mathematical worlds**—spanning discrete algebra, order/topology, convex/probabilistic geometry, and continuous dynamics.
- Compact, side-by-side probes ([Cross-domain probes](domain-problems/cross-domain-probes.md) and [Twelve candidate test domains](domain-problems/TestDomains.md)) serve to expose exact blind spots and test whether the general framework actually transfers, not to become self-perpetuating domain silos.

---

[Cross-domain probes](domain-problems/cross-domain-probes.md) · [Domain design guide](domain-problems/README.md) · [Mathematical methods](methods.md) · [Runnable tools](../tools/README.md) · [Open research frontier](research/README.md)
