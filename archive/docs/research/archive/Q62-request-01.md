# Q62-request-01 · Automated Auxiliary-Construction Discovery for Visual Proofs

**Question ID:** `Q62`  
**Dispatch ID:** `Q62-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Visual proofs guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md) · [Q54 refinement diagrams review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q54.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q57 continuous synthesis review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q57.md)

---

## 1. Problem and Motivation

Our closed visual-proof tools (`Q54` residual refinement and `Q57` continuous equation-to-geometry synthesis) verify that a geometric configuration proves a claim across all legal instances—**once the auxiliary construction strategy is supplied** (e.g., 0/1 polytope faces in `Q54`, or exchange eigencoordinates $(m, d)$ and the $(I(X;Y), I(X;Y \mid Z))$ plane in `Q57`).

Yet the deepest step of mathematical diagramming is **discovering the auxiliary construction itself**—the extra circle, symmetry eigendirection, coordinate change, dissection cut, pairing rule, or dual cone that turns an opaque symbolic claim into an immediate visual inference. As emphasized in our management charter: *name exactly who supplied the medium, the visible primitives, and the rule of inference; ask what a designer would still need to invent if given only the subject and the claim.*

**Core question:** Formalize and implement an **auxiliary-construction search and explanation engine** whose input is *only* a formal mathematical claim (hypotheses + target inequality, identity, or impossibility—with no visual method named) and whose output is:
1. a **derived auxiliary construction** built from a small, disclosed, domain-general grammar of geometric/algebraic moves (symmetry eigenbasis extraction, orthogonal/Pythagorean completion, area/product dissection, dualization/Legendre transform, linear/convex projection, bijective partition pairing),
2. an **explicit provenance trace** explaining *why* each auxiliary element was introduced (what algebraic residual or obstruction triggered it),
3. a **scope-certified visual proof** (what visible inference the reader uses, why it holds across all legal instances including boundary/degenerate cases, and how the figure changes when the claim changes), and
4. **honest impossibility/non-existence diagnostics** when no proof exists in the declared construction grammar (or when the claim itself is false, returning a geometric counterexample).

---

## 2. Contrasting Benchmark Families (Anti-Fixation Controls)

One unified search engine (with zero theorem-name branching and mandatory cross-family rule-ablation tests) must operate across **three genuinely different proof families** plus a **blind post-freeze theorem**:

1. **Family A — Real algebraic inequalities (varying symmetry & degree):**
   - Symmetric and asymmetric two- and three-variable inequalities: AM–GM ($\sqrt{ab} \le (a+b)/2$), RMS–AM, weighted AM–GM / Young's inequality ($ab \le a^p/p + b^q/q$ for rational $p, q$ with $1/p + 1/q = 1$), Cauchy–Schwarz in $\mathbb{R}^2$ and $\mathbb{R}^3$, and a **false / sign-flipped mutation** of each claim (must automatically produce a concrete geometric counterexample rather than a proof).
   - Must demonstrate **figure responsiveness**: changing the claim (e.g., $h^2 = ab \mapsto h^2 = (a^2+b^2)/2 \mapsto h^2 = wa^2 + (1-w)b^2$) must automatically transform the derived auxiliary geometry (semicircle $\to$ hyperbola $\to$ asymmetric weighted shear) via the same discovery rules.

2. **Family B — Combinatorial, tiling, and counting identities:**
   - Families whose figures grow with an integer parameter $n$: sum of first $n$ odd numbers $= n^2$, triangular numbers $2(1 + \dots + n) = n(n+1)$, polynomial area identities $(a+b)^2 = a^2 + 2ab + b^2$ and $(a+b+c)^2$, and Fibonacci/checkerboard recurrence tilings—plus a **non-identical perturbed claim** that fails bijective pairing and yields a concrete leftover-tile witness.
   - Must emit a **uniform finite-description rule** (constant-size rule generating the dissection or border pairing at arbitrary $n$) together with a proof of bijection across all $n \ge 1$.

3. **Family C — Discrete/continuous incidence & impossibility proofs:**
   - Deriving geometric impossibility or separation proofs directly from linear/convex/incidence constraints: e.g., certifying why a 3-variable signed entropy vector (XOR) has no nonnegative Venn-region measure, why a finite Boolean implication does or does not admit a 2D exposed-face realization, or why a non-realizable incidence configuration violates a linear/rank constraint—contrasting positive constructive witnesses against dual Farkas/Fano obstructions.

4. **Family D — Blind post-freeze theorem:**
   - Freeze the entire search grammar, heuristics, verifier, and renderer under a SHA-256 manifest *before* choosing and encoding a fresh unseen mathematical claim from an excluded class (e.g., Harmonic–Geometric mean inequality, sum of cubes $(\sum_{k=1}^n k)^2 = \sum_{k=1}^n k^3$, or a 3-variable Minkowski/triangle inequality). Run unchanged and report the derived construction (or honest search failure).

---

## 3. Mandatory Method-Discovery Accounting

Every generated visual proof must explicitly separate and machine-verify:
- **Supplied by the input claim:** hypotheses, domain, target conclusion.
- **Derived by the engine:** exact auxiliary objects, coordinates, cuts, dual hyperplanes, or bijections, with the search rule that fired at each step.
- **Supplied by the medium/reader convention:** explicit visible primitive used (e.g., vertical projection onto a diameter, non-overlapping area equality, separating hyperplane sign, one-to-one tile correspondence).
- **Warranted inference & universal scope:** proof that every legal instance (including vanishing lengths, equal inputs, boundary degeneracies) satisfies the visual configuration.

---

## 4. Deliverables and Completion Conditions

1. `Q62-resolution.md`, `PROOFS.md`, `VOCABULARY.md` (complete enumeration of every authored discovery rule and visible inference rule), `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable discovery engine + isolated standalone checker (`python3 -I checker.py` with zero generator imports) that checks the unlabelled geometric proof and universal scope independently.
3. Cross-family rule-ablation suite (disabling each discovery rule to verify it genuinely drives multiple claims), false-claim counterexample tests, forged-proof rejection tests, unit tests, and an offline interactive HTML/SVG gallery displaying the step-by-step emergence of each auxiliary construction.
4. **Completion condition:** Closed once all derivations, scope proofs, ablations, counterexample/forgery tests, isolated `-I` checker replays, freeze-manifest verification, and the prospective blind post-freeze theorem are independently verified.
