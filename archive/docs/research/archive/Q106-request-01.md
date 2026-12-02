# Q106-request-01 · Compositional & Multi-Family Coupled Carrier Discovery

- **Question ID:** `Q106`
- **Dispatch ID:** `Q106-request-01`
- **Pinned repository state:** [`b70a763`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b70a763/docs/framework.md)), two complementary capabilities currently sit disconnected:

1. **Single-family carrier discovery** ([`algebraic_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/algebraic_carrier_discovery), [`multipoint_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/multipoint_carrier_discovery), [`carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/carrier_discovery)): derives compressed geometric/algebraic carriers from opaque finite tables up to $|A|=64$, but searches a fixed menu of *individual* carrier families (Boolean, Birkhoff lattice, scalar affine, group action, prime projective plane) in parallel. Subdirect-irreducible (SI) decomposition is currently diagnostic rather than driving automatic cross-family synthesis.
2. **Doctrine coupling & substrate gluing** ([`doctrine_coupling`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/doctrine_coupling), [`substrate_gluing`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/substrate_gluing)): glues heterogeneous substrates and audits coupled laws, but assumes a human designer has *already chosen* the factor carriers for each sort or sub-structure.

**The missing general-theory bridge:** Real mathematical subjects are routinely **heterogeneous, factored, or coupled**—a direct/subdirect product of incomparable algebraic factors (e.g., a distributive lattice paired with a cyclic or non-abelian group), or a multi-sorted structure where one sort acts equivariantly on or maps into another sort belonging to a completely different geometric family. Today, single-family discovery fails or degenerates to naive lookup encoding on such structures, while coupling engines cannot synthesize their inputs.

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **compositional and multi-family coupled carrier discovery** for opaque finite single-sorted and multi-sorted specifications $\mathcal{S} = (\{A_s\}_{s \in S}, \mathcal{F}, \mathcal{R}, \mathcal{C})$ consisting of finite sort carriers $A_s$, within-sort operations $\mathcal{F}$ and relations $\mathcal{R}$, and cross-sort operations/actions/morphisms $\mathcal{C}$ (no domain labels or pre-supplied media).

### Part A — Exact Structural Theorems & Obstructions

1. **Heterogeneous Factorization & Exact Lifting Boundary:**
   - Given an opaque finite specification $\mathcal{S}$, characterize when structural decompositions—congruence lattices, subdirect-irreducible (SI) factorizations, direct-product decompositions, and sort/fiber projections—safely lift **heterogeneous** per-factor carriers $\{\Phi_j: A_j \hookrightarrow M_j\}$ drawn from *distinct* declared families (Boolean, Birkhoff/distributive lattice, affine/matrix-affine, group permutation/orthogonal action, projective/incidence) into a faithful joint product or fibered carrier $\Phi = (\Phi_1, \dots, \Phi_k)$ in the product ambient medium $\prod_j M_j$.
   - State and prove the exact **relational and cross-sort lifting criterion** (necessary and sufficient conditions for a relation $R \subseteq \prod A_s$ or cross-sort map $\alpha$ to factor or lift faithfully through a separating family of congruences/quotients), together with an explicit minimal counterexample where operation-compatible SI projections destroy a coupled relation and must be rejected or refined.

2. **Table-Free Cross-Family Coupling Primitives & Gluing/Distortion Obstructions:**
   - Define a clean, explicit, domain-agnostic grammar $\mathcal{G}_{\mathrm{coup}}$ of **table-free cross-family coupling primitives** realizing a cross-sort action or morphism $\alpha: A_1 \times A_2 \to A_2$ or $f: A_1 \to A_2$ between heterogeneous carriers $\Phi_1, \Phi_2$ (for example: signed/unsigned coordinate permutation and orthogonal matrix actions of a group carrier on a lattice, Boolean, or affine carrier; affine/linear projections between affine carriers; monotone/order-preserving maps between lattice carriers; incidence-preserving collineations).
   - Prove a sharp **factor-local vs. joint-coupling Pareto separation theorem**: construct a minimal coupled specification where the individually minimum-dimension (or family-optimal) carriers $\Phi_1^*, \Phi_2^*$ for the two sorts *cannot* support any table-free realization of the coupling $\alpha$ inside $\mathcal{G}_{\mathrm{coup}}$, whereas lifting one factor to a higher dimension or switching its carrier family restores a table-free coupled realization—proving that compositional synthesis cannot greedily commit to factor-local optima without tracking the coupling constraint.
   - Prove a sharp **coupling impossibility obstruction**: give exact structural invariants (e.g., faithful action orbit/stabilizer mismatch, kernel non-inclusion $\ker \Phi_1 \not\subseteq \ker \alpha$, or non-affine/non-monotone action invariants) that certify when *no* table-free coupling exists within $\mathcal{G}_{\mathrm{coup}}$ for a given pair of carrier families (or across the entire declared grammar).

3. **Compositional Scaling Separation:**
   - Prove a clean asymptotic/quantitative separation exhibiting an explicit family of coupled/product structures (scaling to total size $\ge 32$–$64$) where every single-family carrier in the base menu either fails to exist or forces linear/exponential naive dimension, whereas automatic heterogeneous decomposition + coupling synthesis runs in polynomial time with certified exact witnesses and logarithmic/sublinear joint dimension.

### Part B — Executable Domain-Agnostic Compositional Discovery Engine

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational/integer arithmetic (no floats in proofs or comparisons, no domain-name branching):

1. **Input:** An opaque finite single-sorted or multi-sorted specification (sorts, elements, operations, relations, cross-sort actions/morphisms, declared family/coupling grammar policy). Renaming sort names, element IDs, or operation symbols must leave all mathematical verdicts and Pareto sets invariant up to isomorphism.
2. **Output:**
   - Exact structural decomposition analysis (congruence/SI/direct factors, cross-sort dependency graph, and exact relational-lifting verdict);
   - Per-factor carrier synthesis across heterogeneous families (Boolean, Birkhoff lattice, affine/matrix-affine, group action, projective/incidence);
   - Joint coupled carrier synthesis across $\mathcal{G}_{\mathrm{coup}}$ returning an **exact non-scalarized Pareto frontier** (comparing joint dimension, number of table-free absorbed within-sort and cross-sort laws, factor-count/seam complexity, and grammar expressivity);
   - Exact mathematical obstruction witnesses whenever a factor family fails, relational lifting fails, factor-local optima conflict with a coupling, or no table-free coupling exists.
3. **Independent checker:** Re-verifies every congruence/SI/product projection, relational lift, per-factor faithfulness, table-free cross-family coupling law on every tuple, Pareto non-dominance, and every obstruction witness strictly from the raw input specification.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Incomparable heterogeneous product:** A direct or subdirect product combining two structurally incompatible families (e.g., a distributive lattice or Boolean algebra paired with a non-abelian group such as $S_3$ or $D_4$, or an affine factor paired with a lattice factor) where no single base family succeeds cleanly, yet automatic decomposition synthesizes an exact heterogeneous product carrier.
2. **Equivariant symmetry-on-geometry coupling:** A multi-sorted structure where a finite group acts faithfully and table-freely on a second sort carrying a distinct geometry (e.g., $D_4$ or $S_3$ acting by coordinate permutations/reflections on a distributive lattice, Boolean cube, or affine configuration).
3. **Factor-local vs. joint-coupling conflict (Pareto separation):** A coupled structure where the minimum-dimension carrier of one sort breaks table-free realization of the cross-sort map/action, forcing a certified dimension lift or family switch and exposing a strict trade-off between factor-local minimality and joint table-free coupling.
4. **Relational-lifting failure control:** A structure whose operations factor cleanly through SI/congruence quotients, yet an extra relation or cross-sort constraint fails the relational lifting criterion—verifying that the engine detects the exact lifting counterexample and either refines the decomposition or reports the obstruction rather than emitting an unsound carrier.
5. **Scale & renaming-invariance probe:** A coupled/product structure of size $|A| \ge 32$–$64$ (or multi-sorted total size $\ge 32$) solved in polynomial time, verified under randomized element/symbol renamings.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact rational/symbolic proofs, clean code, and thorough unit/property tests verifying mathematical correctness and edge cases.
- **No domain branching:** The engine must operate solely on structural/algebraic/relational inputs; renaming IDs or permuting tuples must not alter mathematical verdicts.
- **Honest scope boundaries:** State explicitly which factorization and cross-family coupling classes are decided in polynomial time vs. where unrestricted multi-sorted synthesis hits NP-hardness or undecidability/$\exists\mathbb{R}$ limits.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact arithmetic and zero floats.
