# Q58-request-01 · Parallel spatial reader models and interactive invariant exposure for objective diagram quality

Formulate and analyze (1) a **parallel geometric reader model** equipped with an explicit finite library of constant-cost spatial primitives and a **mathematical warrant test** separating universally warranted visual cues from specialization or layout artifacts, and (2) a **manipulative invariant model** for interactive diagrams characterizing how legal continuous drags or discrete edits expose mathematical invariants and qualitative singularities—supported by **sharp ranking-inversion theorems** against sequential cell-lookup models, exact **decidability/complexity boundaries**, and an **executable quality analyzer** validated across combinatorial, order/topological, and continuous geometric diagram pairs.

## Context and what existing quality and interaction models miss

The programme already has exact mathematical machinery for two narrower facets of diagram quality and interaction:

- **Sequential site-inspection quality ([diagram-quality.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/diagram-quality.md) and [Q52](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q52.md)).** Q52 decides existence of, and synthesizes, minimum-burden display policies on synchronous regular families where a reader inspects raw visible sites one by one—effectively a sequential tape/decision-tree observer charging unit cost per indexed cell. That model captures verification certificates and linear scan cost, but it cannot explain why parallel spatial structure (enclosure, convexity, collinearity, symmetry, connectedness, crossing-free paths) lets a viewer grasp a mathematical relation at a glance while an informationally equivalent matrix or list demands scanning $O(n)$ or $O(n^2)$ cells (cf. [Larkin and Simon 1987](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x), [Treisman and Gelade 1980](https://doi.org/10.1016/0010-0285(80)90005-5), [Ghoniem, Fekete and Castagliola 2005](https://doi.org/10.1057/palgrave.ivs.9500092)).
- **Lifting and repaint interaction ([interaction.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/interaction.md), [dragging.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/dragging.md), [reversible-edge-edits.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/reversible-edge-edits.md)).** Existing interaction theorems settle continuous path-lifting decidability, covering-space mode budgets, and discrete Hamming repaint radius. They do not formalize the central epistemic function of an interactive mathematical diagram: **exposing which geometric relations remain invariant across legal manipulations and revealing where qualitative singularities or bifurcations occur** (for instance, dragging the split parameter in an $(a+b)^2$ dissection away from $a = b$ to refute accidental four-way congruence while preserving the $ab = ab$ area identity).

Q58 closes both gaps with one mathematically clean framework, keeping mathematical facts, formal reader/primitive assumptions, and empirical claims about human vision strictly separated.

## Mathematical inputs and explicit separation of grounds

Define formal specifications for three linked objects:

- **Instance family and task $(\mathcal{I}, Q)$.** A finite or rational semialgebraic family $\mathcal{I}$ of legal mathematical instances (objects, relations, or proof hypotheses) and a formal query or justification task $Q$ on $\mathcal{I}$.
- **Display family $\mathcal{D}$ and parallel primitive library $\mathcal{P}$.** A mapping from instances $I \in \mathcal{I}$ to legal geometric scenes $D(I)$ (embedded in $\mathbb{R}^2$, or finite geometric/combinatorial complexes with coordinates), together with an explicit finite library $\mathcal{P}$ of declared parallel spatial primitives—including at least:
  1. *Containment / enclosure* (region or convex-hull inclusion),
  2. *Convexity* (convex vs. non-convex region/polygon),
  3. *Collinearity / parallel alignment* (within exact algebraic equality or declared rational tolerance $\varepsilon > 0$),
  4. *Reflection / rotation symmetry* (global or marked-subgroup invariance),
  5. *Path connectedness / component separation* (topological connectivity of drawn strokes/regions), and
  6. *Crossing / interior intersection detection* (presence, location, or count of interior segment/curve crossings).
  State explicitly the cost model (e.g., constant unit cost $O(1)$ per parallel primitive evaluation, or explicit parameterized primitive weights) and contrast it against the **sequential site-inspection model** (charging unit cost per indexed cell/coordinate/symbol lookup, as in [diagram-quality.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/diagram-quality.md#computing-reading-costs-and-layout-tradeoffs)).
- **Interactive gesture family $(\mathcal{M}, \mathcal{G})$.** A space of legal diagram configurations equipped with a family $\mathcal{G}$ of legal continuous drags (e.g., semialgebraic control paths $t \mapsto \gamma(t)$) or discrete local edits, with explicit degrees of freedom.

**Strict separation rule.** Clearly distinguish: (a) **mathematical judgments** (whether a primitive holds on all legal instances, whether a crossing is forced, whether a quantity is invariant under $\mathcal{G}$), (b) **formal reader/salience assumptions** (which primitives belong to $\mathcal{P}$, their declared costs and tolerances $\varepsilon$), and (c) **empirical claims about human perception** (which may motivate $\mathcal{P}$ in commentary but must never appear as unstated premises in a mathematical proof).

## Deliverable

Return a rigorous theoretical analysis (definitions, proofs of separation and decidability/complexity theorems) together with an executable analyzer and standalone witness checker:

1. **Parallel geometric reader model and mathematical warrant test.**
   - Formalize the parallel reader $\mathcal{R}_{\mathcal{P}}$: specify how $\mathcal{R}_{\mathcal{P}}$ composes evaluations from $\mathcal{P}$ (nonadaptively or adaptively) to decide a query $Q$ or certify a witness on $D(I)$, and define its reading cost $C_{\mathcal{P}}(D, Q)$ and incidental-cue burden $B_{\mathcal{P}}(D, Q)$.
   - Formalize the **mathematical warrant test** classifying every salient primitive $p \in \mathcal{P}$ satisfied by a displayed instance $D(I)$ into:
     - **Universally warranted** ($p(D(I'))$ holds for every legal instance $I' \in \mathcal{I}$ under the display rule, licensing a general inference),
     - **Task-witnessing / discriminative** ($p(D(I))$ varies across $\mathcal{I}$ and participates in an inclusion-minimal certificate separating the answer classes of $Q$), or
     - **Unwarranted artifact**, subdivided cleanly into *instance-specialization artifacts* (false on some other legal instance $I' \in \mathcal{I}$, e.g., $a = b$ congruence in the $(a+b)^2$ proof) and *layout artifacts* (eliminable on the *same* instance $I$ by an alternative legal layout $D'(I)$ preserving the required readings, e.g., avoidable wire crossings or accidental collinearity).

2. **Manipulative invariant model for interactive diagrams.**
   - Formalize the action of legal gestures $\mathcal{G}$ on configurations: define the **degrees of freedom** (local dimension of legal moves at a generic configuration), the **gesture-invariant algebra/predicates** (quantities and spatial primitives in $\mathcal{P}$ that remain constant along every legal trajectory in $\mathcal{G}$), and the **singularity / bifurcation locus** $\Sigma_{\mathcal{G}}$ (codimension $\ge 1$ strata where qualitative spatial primitives in $\mathcal{P}$ jump—such as collinearity/overlap degeneracies, crossing creation/annihilation, convexity loss, symmetry enhancement like $a = b$, or topological disconnection).
   - Define a formal criterion for **manipulative invariant exposure**: characterize when the legal gesture family $\mathcal{G}$ is *sufficiently rich* to falsify every unwarranted instance-specialization artifact (by moving off $\Sigma_{\mathcal{G}}$ into generic position) while strictly preserving every universally warranted invariant—and prove when a restricted gesture family fails to separate warranted invariants from accidental coincidences.

3. **Sharp separation theorems (ranking inversion across three contrasting worlds).**
   Prove rigorous separation theorems exhibiting explicit, parameterized diagram pairs $(D_1^{(n)}, D_2^{(n)})$ representing the **exact same mathematical input and task** where sequential cell-lookup cost $C_{\text{seq}}$ and parallel geometric cost $C_{\mathcal{P}}$ **strictly invert the quality ranking** (with explicit asymptotic gaps, e.g., $O(1)$ vs. $\Omega(n)$ or $\Omega(n^2)$ in opposite directions, or strict reversal of Pareto dominance). The separating pairs must span **three genuinely distinct mathematical worlds**:
   - **World 1 — Combinatorial / relational:** e.g., an $n \times n$ adjacency/incidence matrix vs. a crossing-free / aligned / symmetric geometric graph or cut-panel layout (contrasting point-adjacency lookup against global connectivity, bipartiteness/symmetry, or cut-class queries).
   - **World 2 — Order, logic, or topology:** e.g., a raw pairwise order/implication table vs. an order-preserving Hasse / nested-containment Euler or exposed-face polytope view (contrasting single-pair lookup against transitive containment, universal implication, or extremal-element detection).
   - **World 3 — Continuous / interactive geometry:** e.g., a numeric/coordinate table or static specialized dissection ($a = b$) vs. a parameterized continuous geometric construction with legal drags (such as the $(a+b)^2$ dissection, AM–GM semicircle with movable split, or equal-area triangle/shear family), showing how parallel primitives + legal dragging invert both reading cost and unwarranted-cue burden relative to static or tabular encodings.

4. **Decidability and complexity boundaries.**
   Establish exact decidability and complexity results (upper bounds and matching hardness/undecidability boundaries where applicable) for:
   - Evaluating optimal parallel reading cost $C_{\mathcal{P}}(D, Q)$ and classifying warranted vs. unwarranted primitives on (i) finite relational/graph display families (comparing with [Q52](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q52.md) and [Almagor, Arbel and Sheinvald 2026](https://doi.org/10.4230/LIPIcs.ICALP.2026.159)), and (ii) rational semialgebraic continuous display families (via real quantifier elimination / cylindrical algebraic decomposition, cf. [Basu, Pollack and Roy](https://perso.univ-rennes1.fr/marie-francoise.roy/bpr-ed2-posted3.html));
   - Testing whether a declared gesture family $\mathcal{G}$ preserves a candidate invariant predicate $p \in \mathcal{P}$ globally and computing/certifying its qualitative singularity strata $\Sigma_{\mathcal{G}}$.

5. **Executable quality analyzer and standalone checker.**
   Deliver a runnable analyzer (no external LLM/oracle) and an isolated checker that take formal scene, instance-family, and gesture specifications and output:
   - sequential site-inspection cost $C_{\text{seq}}$ and optimal reading tree (where finite),
   - parallel geometric cost $C_{\mathcal{P}}$ and minimal primitive certificates directly computed from scene geometry,
   - warrant classification for every salient primitive in $\mathcal{P}$—with an **explicit counterexample instance or alternative layout** certifying every cue marked unwarranted, and
   - manipulative invariant and singularity-stratum reports under $\mathcal{G}$, verified across at least the three contrasting diagram pairs above (plus at least one negative/degeneracy control where a gesture hits a singularity or fails to falsify an accidental coincidence).

## Non-vacuity and baselines

- **No hidden oracle primitives.** Every primitive in $\mathcal{P}$ must be a genuine, domain-independent geometric/topological predicate evaluated purely on scene geometry—never a task-specific "answer oracle" primitive disguised as a visual feature.
- **No arbitrary scalar collapse.** Retain sequential cost, parallel cost, unwarranted-cue burden, and invariant-exposure metrics as distinct vector components; report Pareto fronts rather than hiding inversions behind arbitrary weighted sums.
- **No static-only or finite-only restriction.** Both parallel spatial reading and interactive manipulation across finite *and* continuous geometric families are required; an analyzer that only counts matrix cells or only handles static SVG without gesture/invariant analysis does not satisfy the brief.
- **Honest scope.** If exact decidability holds for a cleanly specified fragment of $\mathcal{P}$ (e.g., first-order semialgebraic geometric predicates and fixed-degree polynomial drags) while unrestricted topological or transcendental predicates are undecidable, prove both sides of that boundary explicitly.
