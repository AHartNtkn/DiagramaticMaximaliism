# Q97-request-01 · General Theory of Canonical Carrier & Representation Discovery: Structural-to-Geometric Forcing, Table-Free Synthesis from Specification Alone, and Non-Uniqueness Obstructions

**Question ID:** `Q97`  
**Dispatch ID:** `Q97-request-01`  
**Status:** Open (Tier 1 · General Theory Core)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md) · [Q56 law absorption](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q56.md) · [Q67 inverse absorption & universal substrates](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q67.md) · [Q83 universal realizability core](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q83.md) · [Q92 intrinsic spatial primitives](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q92.md)

---

## 1. Problem and Motivation

Our existing theory of diagrammatic maximalism is far stronger as an **auditor** than as a **discovery theory**. Given a mathematical subject $T$ *together with* a human-supplied candidate medium $\mathcal{S}$, we can classify its laws into ambiently absorbed ($\mathsf{A}$), locally rewritten ($\mathsf{L}$), externally policed ($\mathsf{E}$), and unsupported ($\mathsf{U}$) (`Q56`, `Q87`), verify that its native operations are not disguised lookup tables (`Q92`), and check geometric feasibility (`Q83`). Even existing discrete synthesizers (`Q55`, `Q59`) operate by trying a hardcoded menu of pre-named carrier templates on tiny finite tables.

That leaves the central constructive question of the entire general theory open:

> **Given ONLY an abstract mathematical specification $T$ (its sorts, equations, relations, invariants, and task—with scrambled opaque names, no domain tags, and NO human-supplied medium or template menu), what general structural invariants of $T$ mathematically *force*, *select*, or *obstruct* a genuinely geometric, law-absorbing carrier space?**

**Scope discipline (critical):** This is a **general-theory problem**, not a monograph on any single branch of mathematics. Do **not** build a domain-dispatched catalog of special cases. Specific mathematical structures appear strictly as compact, contrasting cross-domain probes to test, separate, and falsify general forcing and obstruction theorems. If any conjectured forcing or uniqueness statement below is false in full generality, **refute it with an exact minimal counterexample and prove the sharp corrected theorem**.

---

## 2. Formal Requirements

1. **General Model of Intrinsic Geometric Primitive Bases (Anti-Table-Cheat Foundation):**
   - Formulate a clean, domain-independent definition of a **geometric primitive basis** $\mathcal{B} = (\mathcal{M}, \mathcal{O}_{\mathrm{geom}}, \mathcal{R}_{\mathrm{geom}})$ parametrized by intrinsic algebraic/geometric closure laws rather than domain names—covering at minimum four orthogonal geometric families in one common formalism:
     1. **Affine / convex primitives** (barycentric/affine combinations and halfspace/polyhedral containment over $\mathbb{Q}$ or ordered real-algebraic extensions);
     2. **Euclidean / orthogonal primitives** (inner-product reflections, orthogonal projections, distance/angle preservation);
     3. **Order / lattice / cone primitives** (coordinate partial order, componentwise $\min$/$\max$, monotone Galois closures);
     4. **Incidence / topological-wiring primitives** (collinearity/projective incidence, planar/strand gluing and permutation/bijection composition).
   - Generalize the table-cheat barrier (`Q92`) into a **uniform non-degeneracy / intrinsic-primitivity criterion**: an encoding $\rho : T \to \mathcal{B}$ qualifies as genuine **geometric law absorption** only if every realized operation lies inside the **declared intrinsic clone/relation closure** of $\mathcal{B}$ (ruling out piecewise-lookup interpolation, arbitrary coordinate indexing tables, and hidden external evaluators).

2. **Structural-to-Geometric Forcing & Elimination Theorems (The Core General Theory):**
   - Identify **intrinsic, syntax-invariant structural signatures** of an opaque specification $T$ (e.g., clone identities such as idempotence, entropic/medial laws, Mal'tsev terms, majority/near-unanimity terms, associativity/invertibility, semilattice/distributivity laws, congruence-lattice modularity/distributivity, automorphism-orbit structure, and preservation of convex/linear/order invariants).
   - Prove **exact necessary-and-sufficient (or sharp sufficient + tight obstruction) forcing theorems** mapping these opaque structural invariants directly to the four geometric primitive families above:
     - **Positive forcing:** Exact structural conditions under which $T$ *canonically derives* a faithful, table-free, law-absorbing realization inside a specific geometric primitive basis $\mathcal{B}$ (with explicit universal/quotient construction of the coordinates and native operations directly from $T$'s invariants—e.g. congruence quotients, character/eigen-coordinates, Birkhoff join-irreducibles, universal affine/matrix quotients, or Cayley/automorphism actions).
     - **Sharp cross-family elimination:** Exact structural obstructions proving that *no* faithful table-free realization of $T$ exists in basis $\mathcal{B}_1$ at *any* finite dimension (e.g., non-entropic / non-medial laws blocking scalar-affine absorption; non-distributive lattices blocking coordinate $(\min,\max)$ absorption; non-involutive or torsion obstructions blocking Euclidean reflection absorption; non-discrete composition blocking 1-copy planar wiring), accompanied by checkable finite obstruction witnesses.

3. **Canonicality, Initiality, and Non-Uniqueness Obstructions:**
   - Extending `Q67`'s separation of initial vs. minimum-dimensional realizations, prove **exact general theorems characterizing when a canonical/universal geometric carrier exists vs. when genuinely incomparable carriers are forced**:
     - Exhibit and certify a clean opaque theory $T_{\mathrm{split}}$ that admits **two non-isomorphic, table-free, Pareto-incomparable geometric realizations** across *distinct* primitive families (proving that even after banning table cheats, "the" canonical geometric carrier of $T$ is not unique without declaring a task/metric preference).
     - Exhibit and certify a clean finite opaque theory $T_{\mathrm{none}}$ that admits **no** table-free ambient ($\mathsf{A}$) realization in *any* finite-dimensional product or combination of the declared primitive bases (forcing Tier-$\mathsf{L}$ local rewrites or Tier-$\mathsf{E}$ external policing), with an exact checkable obstruction proof across every basis in the suite.

4. **Domain-Agnostic Carrier-Derivation Compiler & Standalone Verifier (`python3 -I checker.py`):**
   - Build a pure-stdlib Python compiler (`engine.py`) and completely standalone verifier (`checker.py`, zero sibling imports, zero floating-point arithmetic, zero `assert` statements, zero domain-name dispatch) that:
     - Accepts **strictly opaque specifications** (arbitrary renamed symbols, no hints about which geometric family applies, no supplied coordinates or medium);
     - Automatically extracts the structural invariants of $T$, **derives** every feasible table-free geometric realization across the primitive bases (or emits an exact obstruction certificate for each eliminated basis), computes the exact law-absorption set and non-scalarized Pareto frontier of discovered carriers, and emits a self-contained JSON certificate;
     - Re-verifies every claimed realization, table-freeness proof, absorption ledger, and cross-basis impossibility obstruction independently in `python3 -I checker.py`.

---

## 3. Contrasting Cross-Domain Probes & Blind Holdout Protocol

To guarantee genuine generality (and prevent single-domain fixation or hardcoded templates):
- Test the *same* opaque compiler across at least **four structurally contrasting probe families** (all fed with scrambled opaque symbol names):
  1. An **equational algebraic probe** separating affine/entropic vs. non-entropic/group-like vs. reflection-quandle structure;
  2. An **order/lattice probe** separating distributive vs. modular/non-distributive ($M_3/N_5$) vs. poset-dimension barriers;
  3. A **convex/metric/incidence probe** separating affine/barycentric vs. Euclidean vs. projective-incidence absorption;
  4. A **hybrid / non-uniqueness & total-obstruction probe** exhibiting both $T_{\mathrm{split}}$ (incomparable multi-basis carriers) and $T_{\mathrm{none}}$ (provable impossibility across all declared bases).
- **Pre-commit freeze & blind post-freeze holdout:** Freeze `engine.py`, `checker.py`, schemas, and proofs via SHA-256 manifest *before* constructing an unseen **blind hybrid theory** (combining opaque laws from two distinct structural signatures, including at least one positive multi-basis discovery case and one negative elimination case). Run the frozen compiler unchanged on attempt 1 and record the complete unmodified receipt.
- **Adversarial forgery suite:** Include an isolated `-I` forgery test suite verifying that `checker.py` rejects table-encoded cheats masquerading as geometric primitives, false impossibility obstructions, dropped equations, coordinate collisions, and tampered Pareto frontiers.

---

## 4. Deliverables & Completion Condition

Deliver a self-contained bundle (pure Python stdlib + optional offline HTML/SVG explorer verified with Node BigInt if interactive inspection is included):
1. `PROOFS.md` & `Q97-resolution.md` — Complete mathematical definitions, forcing/elimination/non-uniqueness theorems, any prompt refutations/corrections, and explicit scope boundaries.
2. `SCHEMA.md` — Exact opaque-specification and certificate schema (zero floats, exact integer/rational/algebraic scalars).
3. `engine.py`, `checker.py`, `test_suite.py`, `forgery_suite.py`, `FREEZE.json`, and `holdout/` — All replayable cleanly from a fresh directory via `python3 -I checker.py`.
4. **Completion condition:** Every general theorem is proved cleanly without hidden domain tags; every probe and the blind post-freeze holdout pass independent `-I` verification; all adversarial forgeries (especially disguised table cheats) are rejected; and the report states candidly which structural classes are completely characterized vs. still open.
