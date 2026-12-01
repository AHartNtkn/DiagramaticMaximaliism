# Q76-request-01 · Diagrammatic Algorithm and Invariant Synthesis: Law-Absorbing Execution Geometry and Monotone Visual Termination

**Question ID:** `Q76`  
**Dispatch ID:** `Q76-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3341101/docs/framework.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3341101/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3341101/archive/docs/research/addressed/Q58.md) · [Q67 inverse law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3341101/archive/docs/research/addressed/Q67.md) · [Q71 proof-by-dragging review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3341101/archive/docs/research/addressed/Q71.md)

---

## 1. Problem and Motivation

Our closed work synthesizes geometric substrates for *static structures* (`Q55`, `Q59`, `Q67`), *static/interactive proofs* (`Q54`, `Q62`, `Q70`, `Q71`), and *continuous/draggable configurations* (`Q61`, `Q69`, `Q73`). Yet one of the most powerful promises of diagrammatic maximalism—turning **dynamic algorithms, loop invariants, duality certificates, and termination/complexity bounds** into directly manipulable geometry—remains open.

In textbook algorithm animations, geometry is merely decorative: bars bounce while a loop invariant or termination proof stays hidden in prose. Under **diagrammatic maximalism**, a genuine **law-absorbing execution substrate** must satisfy three exact mathematical obligations:

1. **Invariant absorption (`Q56` for dynamic steps):** Every legal algorithm step $s \mapsto s'$ acts as a native geometric operation in the substrate that preserves the loop invariant $I(s)$ automatically (or separates exactly which part of $I$ is Tier-$\mathsf{A}$ ambiently absorbed vs. Tier-$\mathsf{E}$ guarded—e.g., removing a maximal square from an $a \times b$ integer rectangle preserves $\gcd(a,b)$ and total tiled area; pushing flow along an augmenting path preserves flow conservation at internal nodes while capacity nonnegativity bounds the step; adjacent wire swaps in a sorting network preserve multiset membership).
2. **Geometric termination & optimality witness (`Q58`):** A ranking function / potential $V(s)$ (remaining untiled area, residual cut capacity, inversion count, unsettled vertex distance) maps to a directly observable geometric quantity that decreases strictly on every step ($V(s') < V(s)$) and, at termination, exposes an independently checkable **optimality / postcondition certificate** (final square side $= \gcd$, saturated min-cut partition $= $ max-flow value, zero crossings $= $ sorted order, shortest-path tree slack $= 0$).
3. **Interactive stepping, counter-stepping & optimality perturbation (`D2`):** Users can step forward, attempt an *illegal* step (which is either geometrically impossible or rejected with an exact invariant-violation witness), and perturb inputs/choices to compare alternative valid execution traces (e.g., different augmenting paths or pivot orders reaching the same certified optimum with different step counts).

**Core question:** Formalize and prove the mathematical theory of **law-absorbing diagrammatic algorithm execution, geometric loop invariants, and monotone visual termination**, prove sharp obstructions separating invariants that can vs. cannot be ambiently absorbed across iterative updates (including undecidability of general invariant/termination synthesis), and build an unforked executable **algorithm-to-geometry execution compiler** + isolated `-I` checker + offline interactive execution workbench across contrasting algorithmic worlds.

---

## 2. Formal Requirements

1. **Exact Dynamic Invariant-Absorption & Monotone-Termination Theory:**
   - Given a formal deterministic or nondeterministic step algorithm $\mathcal{A} = (S, \Sigma_{\mathrm{in}}, \to, I, V, \text{Post})$ and a declared geometric execution substrate $(G, \rho, d, \mathcal{O}_{\mathrm{step}})$:
     - Prove exact **step-preservation & postcondition-warrant theorems**: every native geometric step preserves $I$, strictly decreases the exact rational/integer geometric potential $V(s') < V(s)$ (proving finite termination and step bound $V(s_0)$), and when no legal step remains, the final geometry certifies $\text{Post}(s_{\mathrm{end}})$ via an exact dual/structural witness.
     - Classify every invariant clause into Tier $\mathsf{A}$ (preserved by every native geometric edit) vs. Tier $\mathsf{E}$ (requires an explicit guard check on the step), preventing decorative animations from claiming ambient invariant absorption.
     - Prove sharp **obstructions**: (a) universal loop-invariant / ranking-function synthesis for arbitrary effective transition systems decides halting; (b) exhibit an explicit algorithm invariant that cannot be preserved by a naive unconstrained substrate without either restricting native steps or adding a coupled dual pane.
2. **Trace Equivalence & Alternative-Choice Comparison:**
   - Support nondeterministic valid step choices (e.g., choosing among multiple legal augmenting paths or multiple legal inversions to swap), certifying that *every* legal trace terminates at a certified optimum while comparing step-count / geometric-work differences across traces.

---

## 3. Mandatory Contrasting Algorithmic Worlds (Anti-Fixation Controls)

One unforked execution compiler + isolated exact checker must operate across **three contrasting algorithmic paradigms** plus a **blind post-freeze 4th algorithm**:

1. **World 1 — Arithmetic / geometric tiling: Euclidean GCD & continued-fraction rectangle dissection:**
   - Given positive integers $(a, b)$, each step removes a maximal $b \times b$ square from the remaining $a \times b$ rectangle (emitting quotient $q_k$ and remainder $r_k$). Certifies exact area-partition conservation, $\gcd(a,b)$ preservation (with exact Bézout linear-combination witness reconstructed directly from the tiling!), strict monotone decrease of remaining area/perimeter, and exact termination at a square of side $\gcd(a,b)$—contrasted against an illegal over-cut step rejected by the checker.
2. **World 2 — Combinatorial optimization & duality: Integer Max-Flow / Min-Cut (Ford–Fulkerson / Edmonds–Karp):**
   - Given a directed integer-capacity network $(V, E, c, s, t)$: each legal augmenting-path step adds bottleneck $\Delta > 0$ along forward edges and subtracts along backward residual edges. Certifies internal-node flow conservation, capacity bounds $0 \le f(e) \le c(e)$, strict increase of flow value $|f|$ (equivalently strict decrease of residual capacity potential), and upon termination an exact **saturated $s$–$t$ min-cut $(S, T)$** proving $|f| = c(S, T)$ via `Q58` visual cut separation—plus comparing two legal augmenting-path choices (including a bad-order zig-zag vs. shortest-path trace).
3. **World 3 — Permutation / order algorithms: Adjacent-swap sorting & inversion-crossing elimination:**
   - Given a permutation $\pi \in S_n$ drawn as a wiring diagram: every legal step resolves a proper wire crossing (adjacent inversion $\pi_i > \pi_{i+1}$). Certifies multiset/bijection conservation (Tier $\mathsf{A}$ on wiring), strict decrease of exact proper crossing count $\operatorname{inv}(\pi)$ by $1$ per step (exact termination in $\operatorname{inv}(\pi_0)$ steps, independent of which inversion is picked!), and zero-crossing sorted postcondition verified in `Q58` depth $1$—contrasted against an illegal non-inversion swap that *increases* crossings.
4. **World 4 — Blind post-freeze algorithm:**
   - Freeze all execution-compiler, invariant-ledger, potential-verifier, HTML/SVG generator, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen discrete/geometric algorithm (e.g., Gale–Shapley deferred acceptance with blocking-pair elimination, Kruskal/Prim minimum spanning tree with cut-property certification, or Dijkstra shortest-path relaxation with triangle-inequality permanence). Run unchanged and certify every step, invariant, monotone potential, optimality witness, and illegal-step rejection.

---

## 4. Deliverables and Completion Conditions

1. `Q76-resolution.md`, `PROOFS.md` (dynamic `Q56` invariant-absorption theorem, monotone geometric termination & postcondition-certificate soundness per world, trace-confluence vs. work-variance theorems, and halting obstruction for general invariant/variant synthesis), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable algorithm-to-geometry compiler + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports) independently verifying every execution step, invariant ledger, monotone potential sequence, final optimality/postcondition certificate, and illegal-step rejection.
3. Full unit test suite, forged-step / broken-invariant / non-monotone-potential / fake-optimality rejection tests, and a **self-contained offline interactive HTML/SVG execution workbench** supporting step-by-step execution, alternative valid choice selection, illegal-step attempt rejection, and optimality witness inspection (verified via Node.js automated execution-trace replay matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node trace-replay tests, forged-execution rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze algorithm are independently reproduced.
