# Q99-request-01 · General Theory of Free Theorems, Ambient Geometric Inference, and Certified Universal Visual Proofs Across Infinite/Parametric Families

**Question ID:** `Q99`  
**Dispatch ID:** `Q99-request-01`  
**Status:** Open (Tier 1 · General Theory Core)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md) · [Visual proofs overview](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/domain-problems/visual-proofs.md) · [Q54 residual refinement & rank-rail lesson](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q54.md) · [Q56 law absorption](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial warrant](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q58.md) · [Q68 parametric schematics](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q68.md) · [Q92 intrinsic spatial primitives](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q92.md)

---

## 1. Problem and Motivation

A central pillar of diagrammatic maximalism is that a good geometric substrate gives **free theorems** (ambient geometric inferences such as convex hyperplane separation, Pythagoras, Jordan separation, or projective closure) and supports **genuine visual proofs**. Yet right now we still lack a **general mathematical theory of visual proof and ambient inference**:

1. **The post-hoc plot loophole:** As `Q54` exposed, you can solve any algebraic problem with an external calculator and then plot the resulting signs on a 1D number line. The resulting figure is 100% sound and checkable, yet the geometry did **zero** mathematical work—it merely illustrated an externally computed answer. We need an exact general criterion separating **genuine ambient free theorems** from **post-hoc witness plots** and **disguised calculations**.
2. **The universal-scope / general-position problem:** A single static drawing depicts *one* instance. Mathematicians routinely distrust "proofs without words" because a drawing can silently assume general position, hide a degenerate boundary case, or hold for small $n$ while failing at larger $n$ (like Moser's circle-division deception). We need an exact general theory of **when a finite collection of geometric configurations rigorously certifies a universal claim $\forall \theta \in \Theta,\; \varphi(\theta)$ across an infinite continuous or discrete-parametric family $\Theta$**—and when no finite visual proof can exist.

**Core question:** Establish the **general, domain-independent mathematical theory of ambient ("free") theorems and certified universal visual proofs**—precisely separating genuine geometric inference from post-hoc answer plots, characterizing exact stratification/invariance/induction certificates for universal scope across infinite families, proving sharp substrate-strength lower bounds and non-visualizability obstructions, and delivering a domain-agnostic visual-proof auditor (`python3 -I checker.py`).

**Scope discipline (critical):** This is a **general-theory problem** about visual proof and ambient inference, **not** a catalog of visual proofs in one branch of mathematics. Specific claims appear strictly as small, contrasting cross-domain probes (and counter-probes) to test and separate general theorems.

---

## 2. Formal Requirements

1. **Formal Definition & Separation of Ambient Free Theorems vs. Post-Hoc Plots:**
   - Given a subject specification $T$, an intrinsic geometric substrate $\mathcal{S} = (\mathcal{C}, \mathcal{O}_{\mathrm{geom}}, \mathrm{Th}(\mathcal{S}))$ with explicit ambient axioms $\mathrm{Th}(\mathcal{S})$ and bounded-complexity spatial observation predicates $\mathcal{P}$, and a table-free construction map $\rho : \Theta \to \mathcal{C}$:
     - Formulate a rigorous, invariant definition of **genuine ambient ("free") inference**: a universal claim $\forall \theta \in \Theta,\; \varphi(\theta)$ is a **free theorem of $(\mathcal{S}, \rho, \mathcal{P})$** iff:
       1. **Construction independence / non-leakage:** $\rho(\theta)$ is built strictly from the *premise data* of $\theta$ using the declared native geometric operations—without invoking an external decision oracle for $\varphi(\theta)$ or smuggling a precomputed truth bit/certificate into coordinates (formalized cleanly via syntactic/computational separation of premise-driven geometry vs. witness-encoding maps);
       2. **Ambient derivation:** $\mathrm{Th}(\mathcal{S})$ + the premise-incidence specification of $\rho(\theta)$ logically entails an observable geometric predicate $p(\rho(\theta)) \in \mathcal{P}$ which semantically warrants $\varphi(\theta)$ across *every* legal instance and legal layout.
     - **Non-triviality / Anti-Cheat Separation Theorem:** Prove rigorously that (a) post-hoc sign/rank rails (`Q54`-style answer plots), (b) lookup-table coordinate encodings (`Q92`-style cheats), and (c) single-instance accidental cues (`Q58`-style layout luck) **strictly fail** this free-theorem definition even when they are 100% sound and verifier-checkable.

2. **Certified Universal Visual Proofs Across Infinite / Parametric Families:**
   - Formalize a general **Universal Visual Proof Certificate** $\Pi = (\Theta, \mathcal{S}, \rho, \mathcal{P}, \mathcal{D}, \mathcal{W}, \mathcal{I})$ covering both:
     - **Continuous parameter families** $\Theta \subseteq \mathbb{R}^k$ (semialgebraic / polyhedral parameter spaces): exact **finite cell/stratum cover** $\Theta = \bigsqcup_{\alpha \in A} C_\alpha$ (including all codimension-$\ge 1$ boundary and degeneracy strata!), exact proof that the combinatorial/geometric invariant $p(\rho(\theta))$ is **stratum-invariant** on each $C_\alpha$, and one certified representative witness per stratum (so no hidden degeneracy can slip through);
     - **Discrete unbounded families** $\Theta = \mathbb{N}_{\ge n_0}$ (parametric schematic families): exact **base-stratum + geometry-preserving inductive step** (showing how the geometric construction $\rho(n) \mapsto \rho(n+1)$ preserves the ambient invariant uniformly for all $n \ge n_0$, strictly separating valid geometric induction from finite-prefix small-$n$ deceptions).
   - **Soundness & Completeness Boundaries:** Prove that every accepted Universal Visual Proof Certificate $\Pi$ is mathematically sound for $\forall \theta \in \Theta,\; \varphi(\theta)$, AND prove **exact failure/obstruction theorems** characterizing three distinct ways visual proofs fail:
     1. **Missing degeneracy / boundary-stratum failure** (generic interior drawing true, codimension-1 boundary fails—with explicit counter-instance witness);
     2. **Infinite bifurcation / non-stratifiability obstruction** (families where no finite visual case split can cover $\Theta$ inside a given observation vocabulary $\mathcal{P}$);
     3. **Substrate-strength lower bound** (proving a universal claim $\varphi$ is *provably not* a free theorem of a weaker substrate $\mathcal{S}_1$, e.g. pure order/affine/topological, and strictly requires an extra ambient axiom of $\mathcal{S}_2$, e.g. Euclidean/convex/metric—with an exact non-standard / substrate-automorphism countermodel preserving $\mathcal{S}_1$ while breaking $\varphi$!).

3. **Exact Visual-Proof Minimality & Necessary Ambient Axioms:**
   - Given a certified free theorem in $(\mathcal{S}, \rho, \mathcal{P})$, define and compute its **minimal ambient axiom support** (which ambient geometric theorems of $\mathcal{S}$ are actually used, with countermodels showing that dropping any axiom in the minimal support breaks the inference) and its **minimal stratum count** (when two strata merge into one uniform visual proof vs. when a case split is mathematically unavoidable).

4. **Domain-Agnostic Visual-Proof Auditor & Standalone Verifier (`python3 -I checker.py`):**
   - Build a pure-stdlib Python engine (`engine.py`) and completely standalone verifier (`checker.py`, zero sibling imports, zero floats, zero `assert`s, zero domain-name dispatch) that takes a candidate visual proof specification and certifies one of exact, mutually exclusive verdicts:
     - `CERTIFIED_FREE_THEOREM` (genuine ambient universal proof with minimal axiom support and complete stratum/induction closure);
     - `REJECTED_POST_HOC_PLOT` (sound witness display that fails premise-driven non-leakage);
     - `REJECTED_INCOMPLETE_STRATA` (valid on generic instances but misses a boundary/degeneracy or small-$n$ failure, emitting an explicit counter-instance);
     - `REJECTED_INSUFFICIENT_SUBSTRATE` (emits an explicit substrate-preserving countermodel proving $\mathcal{S}$ lacks the ambient strength to make $\varphi$ free).

---

## 3. Contrasting Cross-Domain Probes, Blind Holdout & Forgeries

- Validate the *same* domain-agnostic auditor across at least **four compact, contrasting probes** (never domain monographs):
  1. A **continuous inequality / convex-geometric probe** separating genuine ambient proof (e.g. convex/Euclidean locus with explicit equality/boundary stratum) from a `Q54`-style post-hoc sign-rail plot;
  2. A **combinatorial / inductive parametric probe** separating a certified geometry-preserving inductive proof across all $n \ge 1$ from a deceptive small-$n$ stabilization failure;
  3. A **substrate-strength separation probe** exhibiting a claim that is a free theorem in a stronger geometric substrate $\mathcal{S}_2$ but strictly impossible in a weaker substrate $\mathcal{S}_1$ (certified by an explicit $\mathcal{S}_1$-preserving countermodel);
  4. A **hidden-degeneracy probe** where a generic-position visual proof appears airtight on the open stratum but fails on an omitted codimension-1 boundary stratum (caught automatically with an exact counter-instance).
- **Pre-commit freeze & blind post-freeze holdout:** Freeze `engine.py`, `checker.py`, `PROOFS.md`, and `SCHEMA.md` via SHA-256 before testing on an unseen **blind family of candidate visual proofs** containing at least one genuine universal proof, one disguised post-hoc witness plot, and one omitted-degeneracy failure. Run unchanged on attempt 1.
- **Adversarial forgery suite:** Verify under `python3 -I` that `checker.py` rejects oracle-leaking coordinates, incomplete stratum partitions, bogus induction steps, and invalid substrate countermodels.

---

## 4. Deliverables & Completion Condition

1. `PROOFS.md` & `Q99-resolution.md` — Formal theory of ambient free theorems, non-leakage separation from post-hoc plots, universal stratification/induction soundness, substrate-strength lower bounds, and honest scope limits.
2. `SCHEMA.md` — Exact domain-agnostic visual-proof & certificate schema (zero floats).
3. `engine.py`, `checker.py`, `test_suite.py`, `forgery_suite.py`, `FREEZE.json`, and `holdout/` — Independently replayable via `python3 -I checker.py`.
4. **Completion condition:** Rigorously settles what makes a geometric proof genuinely "free" and universally valid across families—refuting post-hoc cheats and hidden degeneracies cleanly across contrasting probes and a blind holdout.
