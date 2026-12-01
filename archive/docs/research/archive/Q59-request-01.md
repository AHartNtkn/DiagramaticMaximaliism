# Q59-request-01 · Compositional Carrier Synthesis Beyond Fixed Authored Catalogs

**Question ID:** `Q59`  
**Dispatch ID:** `Q59-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Q55 Round 02 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q55.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 spatial-quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Promoted Q55 Round 02 synthesizer](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/README.md) · [Q55 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/SCHEMA.md) · [Q55 universal carrier proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/tools/substrate_synthesizer/PROOFS.md)

---

## 1. Problem and Motivation

Our closed uniform synthesizer (`Q55-02`, now in `tools/substrate_synthesizer/`) routes tag-free finite multi-sorted structures into **10 flat hand-authored carrier grammars** (`symmetric_table`, `latin_table`, `translation_matching`, `product_grid`, `quotient_fibres`, `order_hasse`, `order_regions`, `simple_graph`, `cut_cube`, `symmetric_distance`) plus 3 disqualified baselines. Its two blind post-freeze transfers exposed the exact ceiling of any flat authored menu:

1. **Partial heterogeneous composition (`transfer_05` — 2-object, 5-arrow split-retraction finite category):** yielded **0** qualifying law-absorbing views because all primary algebraic carriers assumed total homogeneous binary reducts.
2. **Higher equational identities (`transfer_06` — 4-element tetrahedral quandle):** row cancellation was absorbed by permutation carriers, while idempotence, column bijectivity, and self-distributivity $a \triangleright (b \triangleright c) = (a \triangleright b) \triangleright (a \triangleright c)$ all remained external.

**Core question:** Can we replace a flat catalog of monolithic diagram templates with a small, disclosed **compositional algebra of primitive geometric/combinatorial substrate combinators**—whose composition search is driven directly by machine-checkable law-absorption ledgers (`Q56`) and parallel spatial quality metrics (`Q58`)—so that qualifying law-absorbing carriers are *composed* from primitives rather than selected from a fixed menu?

---

## 2. Precise Inputs and Semantics

1. **Uniform tag-free input schema:** Extend (or remain backward-compatible with) the Q55 Round 02 declarative JSON schema (`sorts`, `relations`, `operations`, `tasks`, opaque identifiers, zero `kind`/`domain`/`renderer` tags), explicitly supporting:
   - **Partial operations** (defined on a typed subset or fibered domain, e.g., composable morphism pairs $\operatorname{cod}(f) = \operatorname{dom}(g)$),
   - **Heterogeneous multi-sorted operations & typed incidence relations** (e.g., $\operatorname{dom}, \operatorname{cod}: \mathrm{Mor} \to \mathrm{Obj}$, actions $G \times X \to X$, pairings $A \times B \to C$),
   - **Total homogeneous operations** (rings, loops, quandles, groups).
   Canonicalization must remain invariant under arbitrary within-sort element relabelling and equal-sized-sort swapping.

2. **Compositional carrier grammar $\mathcal{C}$:** Define an explicit, finite, disclosed library of **primitive substrate combinators** (NOT per-theory templates) and typed **composition operators** (e.g., fibered product/pullback of carriers, quotient/projection overlay, directed typed quiver / port-graph carrier with composable-endpoint gluing, automorphism/conjugation action graph, Hasse/region containment carrier, orthogonal grid product). Each primitive combinator must carry:
   - an exact syntactic well-formedness specification over unlabelled mathematical geometry,
   - a **compositional law-absorption inference rule** specifying how absorbed ($\mathsf{A}$), locally rewritten ($\mathsf{L}$), and externally checked ($\mathsf{E}$) law classes propagate under each composition operator (strictly following Q56's presentation-relative semantics—never generalizing from a single input), and
   - an explicit **countercode constructor** witnessing every law declared external ($\mathsf{E}$) by constructing a valid carrier configuration that violates that law.

3. **Explicit anti-cheating boundary:**
   - Every authored primitive combinator, composition rule, law-absorption inference rule, and quality predicate must be enumerated in a machine-readable `VOCABULARY.md` / JSON manifest.
   - Zero domain-name, theory-name, or input-filename branching is permitted.
   - Post-hoc zero-absorption signposts (e.g., `sign_rail` or raw lookup tables) must be explicitly marked non-qualifying.
   - If a law (such as self-distributivity or associativity) cannot be absorbed by any valid composition within the declared combinator basis, the engine must **prove or witness** that boundary honestly with a countercode rather than smuggling the law into an opaque validator.

---

## 3. Mandatory Controls and Tests

Every control must pass through the **exact same** unforked synthesis and isolated verification pipeline:

1. **Q55-02 failure boundary 1 (partial heterogeneous category):** The 2-object, 5-arrow split-retraction finite category (`transfer_05` from `Q55-02`) AND a non-trivial 3-object finite category with non-commuting vs. commuting triangles. The compositional synthesizer must derive at least one qualifying law-absorbing view that natively absorbs domain/codomain composability (i.e., non-composable pairs are syntactically unrepresentable in the quiver/path geometry!) and explicitly partitions identity/associativity into absorbed vs. external with countercodes.
2. **Q55-02 failure boundary 2 (quandle / conjugation algebra):** The 4-element tetrahedral quandle (`transfer_06` from `Q55-02`) AND a non-quandle rack or non-self-distributive idempotent Latin square differing by a minimal edit. Show precisely which laws (e.g., right-multiplication bijections, idempotence fixed points, conjugation action orbits, or self-distributivity) are absorbed by composed action/quiver carriers vs. provably external with explicit countercodes.
3. **Backward-compatibility regression controls:** $\mathbb{Z}/6\mathbb{Z}$ vs. $\mathbb{Z}/4\mathbb{Z}$ (CRT product vs. nilpotent quotient), the 4-point finite circle topology (Alexandrov Hasse/regions), and the non-associative order-5 loop vs. $\mathbb{Z}/5\mathbb{Z}$. Confirm that composed carriers match or strictly refine Q55-02's law-absorption and parallel-spatial Pareto fronts.
4. **Sensitivity & ablation controls:**
   - Single-entry edits breaking composability, idempotence, self-distributivity, or cancellation must trigger immediate structural changes in the synthesized carrier set and ledgers.
   - Disabling each major combinator/composition rule (ablation runs) must measurably degrade absorption or feasibility on the corresponding controls.
   - Relabelling invariance: random opaque permutations of all element and symbol names must produce isomorphic canonical bundles and identical law ledgers/Pareto fronts.
5. **Blind post-freeze transfer:** Freeze the entire source, combinator library, proof rules, and checker under a SHA-256 manifest *before* selecting and encoding a **fresh unseen finite multi-sorted structure** from an excluded family (e.g., a small group action / Schreier coset space, a finite monoid with zero/idempotents, a small module over $\mathbb{F}_2$, or a partial algebra). Record the prospective selection, pre-committed independent task answers, and honest successes or boundaries.

---

## 4. Required Deliverables and Completion Conditions

1. **Mathematical theory & scope proofs (`PROOFS.md` + `Q59-resolution.md`):**
   - Exact compositional soundness theorems proving that every law marked $\mathsf{A}$ on a composed carrier holds across *all* well-formed instances of that composed carrier type (never merely on one input),
   - Exact countercode theorems for all laws marked $\mathsf{E}$,
   - Explicit characterization of what equational/Horn laws *can* vs. *cannot* be absorbed within the declared combinator algebra.
2. **Executable pure-Python (stdlib-only preferred; document any dependency) synthesizer + isolated standalone checker:**
   - Isolated `python3 -I checker.py` with zero sibling imports validating raw inputs, composed scene bundles, law ledgers, countercodes, parallel spatial metrics, and task answers.
   - Full unit test suite, mutation/forgery rejection tests, ablation suite, freeze-manifest verifier, and offline interactive HTML/SVG gallery comparing composed carriers on all controls and the blind transfer.
3. **Completion condition:** The request is closed once all mathematical soundness/obstruction proofs, all regression + boundary + ablation + mutation tests, isolated `-I` checker verification, and the prospective post-freeze transfer are independently replayed and verified.
