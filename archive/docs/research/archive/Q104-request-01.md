# Q104-request-01 · Multi-Step & Nonlinear Premise-Driven Visual-Proof Synthesis

- **Question ID:** `Q104`
- **Dispatch ID:** `Q104-request-01`
- **Pinned repository state:** [`7b30325`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

The repository already establishes the policy-relative foundations of free theorems and universal visual proofs ([`free_visual_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/free_visual_proofs), [`symbolic_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/symbolic_auditor), [`docs/framework.md`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/docs/framework.md)):

- Unrestricted visual freeness is impossible (extensional maps cannot separate oracle-free from oracle-calling constructions, runtime non-leakage is undecidable, and arbitrary semantic bridges collapse freeness).
- Fixing an explicit construction and observation policy restores a rigorous theory separating premise-driven visual proofs from post-hoc answer plots, verifying all-codimension / curved-wall / irrational-root strata via exact Hermite/Sturm CAD, and computing all inclusion-minimal ambient axiom supports.

**The current bottleneck:** Executable premise-driven proof synthesis in [`symbolic_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/symbolic_auditor) only searches a **depth-1 affine grammar** (2D points with affine premise coordinates, native `coord`/`orient`/`quadrance` observations, and bounded `square`/`neg` wrappers). Real visual proofs across geometry, algebra, and convexity construct **multi-step intermediate geometric objects purely from the premises**—line–line intersections, orthogonal projections and reflections, midpoints/barycenters, convex hulls, circle/conic intersections, and polar duals—so that the claimed inequality, identity, or incidence becomes a direct native observable of the constructed figure without ever smuggling the conclusion into the construction.

---

## 2. Exact Mathematical Problem Statement

Develop a general, domain-agnostic theory and executable synthesizer for **multi-step and nonlinear premise-driven visual proofs** across contrasting geometric/algebraic substrates.

### Part A — General Theory of Multi-Step Premise-Driven Constructions

1. **Typed premise-only constructor DAG algebra:**
   - Define an explicit, substrate-parametric constructor algebra $\mathcal{C}$ of acyclic construction DAGs built strictly from **premise objects** (points, lines, segments, circles/quadrics, or affine subspaces parameterized by free variables $x \in \Omega$) using native geometric steps—at minimum:
     - *Affine/barycentric constructors:* rational affine combinations, midpoints, parallel lines through a point;
     - *Projective/incidence constructors:* joining two distinct points into a line (`join`), intersecting two non-parallel lines (`meet`), with explicit algebraic non-degeneracy side-conditions;
     - *Metric/Euclidean constructors:* perpendicular line through a point, orthogonal projection onto a line, reflection across a line, and circle/quadratic intersection (producing algebraic branches over $\mathbb{R}$ cleanly without floating-point approximations).
   - Define the exact **premise-purity / non-leakage semantics** for multi-step DAGs: every intermediate object and every final observation must be generated solely from the declared premise signature and constructor policy, rejecting any hidden answer-channel, conclusion-dependent branch, or lookup table.
2. **Depth-hierarchy & constructor-separation theorems:**
   - Prove **strict depth separation**: exhibit explicit universal theorem families (proved by exact algebraic derivation) that admit a certified premise-driven visual proof at constructor depth $k = 2$ or $k = 3$ (e.g., constructing an altitude foot / orthogonal projection or a projective intersection point before reading a native metric or collinearity observable) while being **provably unprovable at depth $k = 1$** (and unreachable in the affine-only depth-1 grammar of `symbolic_auditor`).
   - Prove **strict constructor-family separation**: separate affine-only, projective (`join`/`meet`), Euclidean-linear (perpendicular/projection/reflection), and quadratic/circle-intersection constructor algebras with explicit minimal witness claims proved possible in one algebra and provably impossible in strictly weaker algebras.
3. **Algebraic, degree & symmetry obstructions to constructibility:**
   - Prove general obstruction theorems showing when a true universal claim **cannot** be proved by a bounded-depth construction in a given constructor policy—including:
     - *Field-degree / Galois obstructions* (e.g., quadratic compass-straightedge constructors cannot construct irreducible cubic loci, whereas affine/projective linear constructors preserve $\mathbb{Q}(x)$);
     - *Degeneracy / branch-splitting obstructions* where a naive construction succeeds on the generic open cell but fails on a lower-dimensional degenerate stratum (e.g., parallel lines in `meet`, coincident base points in `join`, or tangent/empty circle intersections) unless either handled by exact case-split stratification or ruled out by an explicit non-degeneracy premise;
     - *Minimal ambient axiom supports:* lift exact $2^m$ minimal ambient-axiom support classification to multi-step DAGs (tracking which geometric axioms—e.g. parallel postulate / inner-product positivity / non-degeneracy—are genuinely required for each construction step and final observation).

### Part B — Executable Multi-Step Premise-Driven Synthesizer & Checker

Deliver a clean, **pure Python standard-library** synthesizer (`engine.py`) and independent mathematical verifier (`checker.py`) using exact rational / polynomial / real-algebraic arithmetic (zero floats, zero domain-name branching):

1. **Claim-only input:** Takes ONLY (a) the parameter domain $\Omega$, (b) the premise geometric/algebraic objects, (c) the declared constructor policy (allowed native constructors + depth bound $k$ + ambient axioms), and (d) the target universal claim (an inequality, identity, or incidence relation). **No hand-written auxiliary construction is supplied in the input.**
2. **Synthesis output:**
   - On success: emits a **certified multi-step constructor DAG**, exact algebraic verification across **all strata** (including codimension-$\ge 1$ degenerate strata where denominators or discriminants vanish, either handled cleanly or explicitly gated by premises), and all **inclusion-minimal ambient axiom supports**;
   - On failure: clearly distinguishes (i) `FALSE_CLAIM` (with an exact counterexample witness), (ii) `REJECTED_POST_HOC_TAINT` (if an audited candidate sneaks conclusion/oracle data into its construction), (iii) `NO_CONSTRUCTION_IN_POLICY` (proved complete for the bounded grammar/depth, or honestly labeled `INCONCLUSIVE` when a search budget is hit), and (iv) `INSUFFICIENT_AMBIENT_AXIOMS` (with an exact countermodel satisfying the premises and active axioms while falsifying the claim).
3. **Mathematical verifier:** Independently checks step-by-step constructor legality, premise purity, denominator/branch non-degeneracy across all strata, exact polynomial/semialgebraic validity of the final observation, minimal axiom supports, and counterexamples.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Verify the single domain-agnostic synthesizer across at least **six contrasting probes**:

1. **Orthogonal projection / Pythagoras–altitude inequality (depth $\ge 2$, metric-linear):** Requires constructing the foot of the perpendicular from a point to a line before reading native quadrances; provably impossible at depth 1.
2. **Projective incidence / collinearity (depth $\ge 2$, `join`/`meet`):** A projective configuration (e.g. Desargues/Pappus/harmonic-conjugate incidence) requiring iterated line-point `join` and line-line `meet` with explicit degeneracy handling.
3. **Quadratic / circle-intersection construction (nonlinear):** A geometric claim requiring a genuine quadratic/circle intersection branch (e.g. constructing an equilateral/isometric witness or tangent chord) separated from linear-only constructors.
4. **Degenerate-stratum trap:** A claim where a generic construction works off a vanishing denominator/discriminant locus but fails on a lower-dimensional degenerate stratum—the synthesizer must either cover the degenerate stratum or reject the incomplete proof with an exact degenerate counter-instance.
5. **Ambient-axiom sensitivity probe:** A claim whose synthesized multi-step proof succeeds under Euclidean inner-product positivity but fails in an indefinite or shear-distorted ambient metric, with exact minimal axiom support and countermodel.
6. **Obstruction & false-claim controls:** One true claim provably unreachable in the restricted constructor policy (e.g., cubic/affine-only obstruction) and one false claim yielding an exact counterexample.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Verification means checking mathematical soundness, stratum completeness, premise purity, and exact counterexamples.
- **No hard-coded theorem lookup:** Synthesis must search/derive DAGs purely from the declared constructor algebra and premises; renaming variables or applying affine coordinate changes must not defeat synthesis.

**Completion condition:**
1. `PROOFS.md` proving all Part A depth-separation, constructor-separation, degeneracy, and obstruction theorems;
2. `SCHEMA.md` documenting the exact claim, policy, and multi-step proof-DAG formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, unit/property `test_suite.py`, and the 6+ contrasting probes passing with exact arithmetic and zero floats.
