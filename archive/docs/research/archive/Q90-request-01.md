# Q90-request-01 · Concurrent, Causal, and Distributed Process Diagrammatic Realizability: True Concurrency vs. Interleaving, Space-Time Poset Dimension, Consistent-Cut Lattices, and Petri-Net Invariant Obstructions

**Question ID:** `Q90`  
**Dispatch ID:** `Q90-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/docs/framework.md) · [Q56 law absorption](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/archive/docs/research/addressed/Q56.md) · [Q63 crossings & topology](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/archive/docs/research/addressed/Q63.md) · [Q76 algorithm geometry](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/archive/docs/research/addressed/Q76.md) · [Q79 higher categories](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/archive/docs/research/addressed/Q79.md) · [Q83 universal theory](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b10/archive/docs/research/addressed/Q83.md)

---

## 1. Problem and Motivation

Our closed algorithm-geometry engine (`Q76`) certifies *sequential* execution traces, and our 2-categorical engine (`Q79`) certifies algebraic string-diagram movies—yet neither addresses **concurrent, causal, and distributed processes** (Petri nets, Mazurkiewicz traces, Winskel prime event structures, Lamport asynchronous space-time diagrams, and vector clocks), where the geometric representation itself decides whether independence, causality, conflict, and deadlock are natively visible or exponentially obscured:

1. **True concurrency vs. interleaving collapse:** Representing $n$ pairwise-independent concurrent events as a sequential interleaving state-transition graph creates $n!$ distinct diamond execution paths and $2^n$ global states—and drawing any single sequential trace introduces a **false total order** (an unrequested visual implication!). By contrast, a **causal partial order / Mazurkiewicz trace** $(E, \le)$ absorbs the commutation law $a b = b a$ natively (Tier $\mathsf{A}$), until branching conflict (`#`) or cyclic resource contention requires explicit choice/conflict geometry.
2. **Lamport space-time realizability & poset-dimension obstructions:** When can a finite causal poset $(E, \le)$ be drawn as a **$k$-lane Lamport space-time diagram** (a partition of $E$ into $k$ vertical process timelines with strictly monotone inter-process causal arrows)? By **Dilworth's theorem**, the minimum number of sequential lanes equals the exact **width** $\mathrm{width}(E, \le)$ (certified by a maximum antichain of size $k$ and a dual chain cover of size $k$!). Worse still, when can a causal poset be drawn in the 2D plane without spurious causal inversions—i.e. realized as a **2D dominance / planar order diagram**? By **Dushnik–Miller order dimension**, $\dim(E, \le) \le 2$ iff the comparability complement has a transitive orientation—failing sharply on the **standard 3-crown $S_3^0$** (the 6-element fence/crown of dimension 3), which cannot be realized as a 2D dominance diagram!
3. **Consistent cuts, distributed snapshots & Birkhoff duality:** Every legal global snapshot of a conflict-free concurrent run is a **downward-closed ideal (consistent cut)** $C \subseteq E$ ($e \in C, e' \le e \implies e' \in C$). By **Birkhoff's representation theorem**, the distributive lattice $\mathcal{J}(E)$ of consistent cuts is dual to $(E, \le)$—and an **inconsistent cut** (a vertical/curved frontier slicing a causal message arrow backwards) has an exact single-arrow visual obstruction witness!
4. **Petri-net linear duality vs. spurious state-equation markings:** For a Petri net $(P, T, F^-, F^+, M_0)$ with incidence matrix $C = F^+ - F^- \in \mathbb{Z}^{|P|\times |T|}$, exact integer/rational **S-invariants** ($y^T C = 0, y \ge 0$) certify token conservation, **T-invariants** ($C x = 0, x \ge 0$) certify cyclic firing counts, and **empty siphons** ($^\bullet S \subseteq S^\bullet$) certify permanent deadlock! Crucially, however, linear state-equation feasibility ($M_0 + C x = M, x \in \mathbb{Z}_{\ge 0}^{|T|}$) is **necessary but NOT sufficient** for true reachability—classic **spurious markings** satisfy the state equation yet are unreachable (often certified by an unmarked trap/siphon or finite reachability obstruction)!

**Core question:** Formalize and prove the exact mathematical theory of **concurrent, causal, and distributed process diagrammatic realizability**—unifying (a) **true-concurrency Mazurkiewicz traces & prime event structures** vs. interleaving state-space explosion, (b) **Dilworth lane-width duality, vector-clock embedding minimality, and Dushnik–Miller 2D order-dimension obstructions** for Lamport space-time diagrams, (c) **Birkhoff consistent-cut distributive lattices & inconsistent-cut arrow-crossing witnesses**, and (d) **Petri-net S/T-invariants, siphon/trap deadlock witnesses, and spurious state-equation reachability separations**—and build an unforked pure-stdlib synthesizer + isolated `-I` checker + offline interactive space-time / Petri-net / cut-lattice explorer across contrasting worlds.

---

## 2. Formal Requirements

1. **Mazurkiewicz Traces, Prime Event Structures & True-Concurrency Law Absorption:**
   - Given a finite alphabet $\Sigma$, symmetric irreflexive independence relation $I \subseteq \Sigma \times \Sigma$, and finite word $w \in \Sigma^*$ (or finite **prime event structure** $(E, \le, \#)$ with hereditary conflict: $e_1 \# e_2, e_2 \le e_3 \implies e_1 \# e_3$):
     - Construct the exact causal Hasse DAG $(E, \prec)$ of the trace $[w]_I$ (minimum transitive reduction) and prove exact equivalence: two words $u, v$ lie in the same Mazurkiewicz trace $[w]_I$ iff their labelled causal posets are isomorphic.
     - Quantify exact **interleaving blowup vs. causal compactness**: prove that $k$ pairwise-independent events have $k!$ linearizations and $2^k$ consistent cuts yet a $k$-node, $0$-edge causal poset, and verify that any single linearization introduces $\binom{k}{2}$ unrequested (false) order pairs not warranted by $(E, \le)$.
     - For prime event structures with conflict $\#$, certify the exact set of **legal conflict-free configurations** (downward-closed, conflict-free subsets of $E$) and prove that when conflict is nonempty, the configuration poset fails to be a lattice (lacking joins across conflicting branches—separating distributive Birkhoff lattices from conflict domains!).
2. **Dilworth Lane-Width Duality, Vector-Clock Dimension & 2D Order-Dimension Obstructions:**
   - **Exact Minimum-Lane Theorem (Dilworth Primal–Dual Certificate):** For any finite causal poset $(E, \le)$, compute BOTH an explicit partition into $k$ chains (sequential process timelines / Lamport lanes) AND a witness antichain $A \subseteq E$ of size $|A| = k$, proving $k = \mathrm{width}(E, \le)$ is exact and optimal!
   - **Vector-Clock Faithfulness & Minimal Dimension Theorem:** Prove Charron-Bost's exact bound: assigning each lane $i \in \{1, \dots, k\}$ a vector clock $V(e) \in \mathbb{Z}_{\ge 0}^k$ via componentwise max-merge on causal predecessors faithfully encodes causality ($e_1 \le e_2 \iff V(e_1) \le V(e_2)$ componentwise) in dimension $k = \mathrm{width}(E, \le)$—and prove via the **standard $k$-crown / Charron-Bost family** that $\dim(E, \le)$ (the minimum number of linear extensions intersecting to $\le$) is the exact sharp lower bound on vector-clock / dominance-embedding dimension (explicitly separating $\dim(P) \le \mathrm{width}(P)$ when $\dim(P) < \mathrm{width}(P)$ vs. the $k$-crown where $\dim(S_k^0) = k$!).
   - **2D Realizability vs. 3-Crown Obstruction:** Certify 2D realizer pairs $(L_1, L_2)$ ($\le \; = L_1 \cap L_2$, giving an exact 2D planar dominance embedding $(x(e), y(e)) = (\operatorname{rank}_{L_1}(e), \operatorname{rank}_{L_2}(e))$) whenever $\dim(P) \le 2$, and emit an exact **non-2-realizability obstruction certificate** (e.g., an explicit odd-cycle / 3-crown $S_3^0$ witness in the incomparability/hypergraph structure, verified exhaustively) whenever $\dim(P) \ge 3$!
3. **Birkhoff Consistent-Cut Lattices & Inconsistent-Cut Crossing Witnesses:**
   - For conflict-free causal posets $(E, \le)$, construct the exact distributive lattice $\mathcal{J}(E)$ of consistent cuts (downward-closed ideals), verify the join-irreducible bijection $\mathrm{JI}(\mathcal{J}(E)) \cong (E, \le)$ (Birkhoff duality), and certify for any proposed cut $C \subseteq E$:
     - either `consistent: true` (every causal arrow $e' \to e$ either stays inside $C$, stays outside $C$, or crosses forward from $C$ to $E \setminus C$), OR
     - `consistent: false` with an exact **backward-crossing causal arrow witness** $(e', e)$ satisfying $e' \le e$, $e \in C$, and $e' \notin C$!
4. **Petri-Net Linear Invariants, Siphons/Traps & Spurious Reachability Obstructions:**
   - For bounded integer Petri nets $(P, T, F^-, F^+, M_0)$:
     - Certify exact nonnegative integer **S-invariants** ($y^T C = 0, y \in \mathbb{Z}_{\ge 0}^{|P|} \setminus \{0\}$, proving $y^T M = y^T M_0$ for all reachable $M$) and **T-invariants** ($C x = 0, x \in \mathbb{Z}_{\ge 0}^{|T|} \setminus \{0\}$);
     - Certify **siphons** ($^\bullet S \subseteq S^\bullet$, proving an initially unmarked or emptied siphon remains permanently empty, causing transition-deadness/deadlock) and **traps** ($S^\bullet \subseteq {}^\bullet S$, proving an initially marked trap never empties);
     - **State-Equation vs. True Reachability Separation Theorem:** Prove and construct explicit bounded Petri nets exhibiting:
       1. *Linear-invariant unreachability* (certified directly by $y^T M \neq y^T M_0$ or Farkas/SNF infeasibility of $M_0 + C x = M, x \ge 0$);
       2. *Spurious state-equation marking* where an explicit nonnegative integer firing-count vector $x \in \mathbb{Z}_{\ge 0}^{|T|}$ satisfies $M_0 + C x = M \ge 0$, YET $M$ is **strictly unreachable** from $M_0$ (certified BOTH by an explicit unmarked-siphon/trap obstruction or exact finite reachability-graph exhaustion!), refuting the false claim that the state equation characterizes Petri-net reachability;
       3. *Live vs. deadlocked net* (e.g., 2-process circular resource wait / dining-philosophers deadlock) with an explicit firing sequence to a dead marking ($M_{\mathrm{dead}}$ disabling all transitions) AND its emptied siphon certificate!
5. **Honest Scope & Decidability Boundaries:**
   - Explicitly scope exact verification to finite posets, finite prime event structures, and bounded Petri nets (explicitly noting that general unbounded Petri-net reachability is Ackermann-complete / Leroux–Czerwinski–Orlikowski, and general poset-dimension recognition for $\dim(P) \le k$ is NP-complete for $k \ge 3$ by Yannakakis). Never overclaim unbounded reachability decidability from finite-state checks.

---

## 3. Required Worlds, Controls & Blind Holdout

1. **World 1 — Space-Time Poset Width, Order Dimension & Birkhoff Cut Lab:**
   - Contrasting causal posets: (a) a 3-process Lamport message-passing run of width `3` and order dimension `2` (proving $\dim(P) < \mathrm{width}(P)$ cleanly via both a 3-chain / 3-antichain Dilworth certificate AND a 2D dominance realizer $(L_1, L_2)$!), (b) the **standard 3-crown $S_3^0$** (6 events, width `3`, certified $\dim(S_3^0) = 3$, proving non-2D dominance realizability), (c) a consistent vs. inconsistent distributed snapshot cut with explicit backward-arrow witness, and (d) a prime event structure with hereditary conflict `#` contrasting conflict-free Birkhoff cuts against joinless branching configurations.
2. **World 2 — True Concurrency vs. Interleaving Explosion:**
   - A concrete Mazurkiewicz trace family (e.g., 4 independent events + causal barrier / diamond lattice) explicitly comparing exact interleaving path count, false-order pair count on any sequentialization, causal Hasse DAG size, and Birkhoff cut lattice size, alongside a conflicting mutual-exclusion event structure.
3. **World 3 — Petri-Net Conservation, Deadlock & Spurious State-Equation Separation:**
   - Three contrasting bounded Petri nets: (a) a conservative live producer–consumer / mutual-exclusion net with exact S- and T-invariants and marked trap, (b) a 2-resource circular-wait deadlock net with explicit deadlock firing trace + emptied siphon certificate, and (c) a **spurious state-equation net** exhibiting an explicit $x \in \mathbb{Z}_{\ge 0}^{|T|}$ with $M_0 + C x = M$ while certifying $M$ is strictly unreachable via both an unmarked-trap/siphon witness and exact reachability-graph exhaustion!
4. **Blind Post-Freeze World 4 (Mandatory Holdout):**
   - Freeze all synthesizer, checker, proof, and schema files via a SHA-256 manifest *before* selecting or inspecting World 4.
   - Select an unseen nontrivial concurrent/distributed benchmark (combining a fresh multi-process causal poset with nontrivial Dilworth width, vector clocks, order-dimension verdict, and consistent/inconsistent cuts PLUS a fresh bounded Petri net with invariants and reachability/spurious-marking audit) and run the frozen pipeline unmodified on attempt 1.

---

## 4. Deliverables & Completion Condition

Submit a single self-contained `.zip` archive in `docs/research/responses/pending/` containing:
1. **`PROOFS.md` & `Q90-resolution.md`:** Complete, self-contained mathematical proofs of all theorems, sharp counterexamples/refutations (explicitly flagging and correcting any overstrong clause in this prompt), and decidability/complexity boundaries.
2. **Pure-stdlib Python 3.12 engine + isolated `-I checker.py` (`0` sibling imports, `0` floats, `0` `assert`s, `0` hardcoded world names):**
   - Independently verifies Mazurkiewicz trace Hasse DAGs, hereditary conflict & configuration sets, Dilworth chain covers & antichains, vector-clock faithfulness, 2D realizer pairs vs. non-2D obstructions, Birkhoff cut consistency & backward-arrow witnesses, Petri-net S/T-invariants, siphons/traps, firing traces, deadlock witnesses, and spurious-marking certificates.
   - Dedicated forgery suite + unit tests + deterministic clean-room replay script (`run_all.py`).
3. **Offline single-file interactive HTML/SVG explorer (`0` external non-SVG URLs) + Node.js exact agreement tests:**
   - Lets a user toggle between Lamport $k$-lane space-time view, 2D dominance coordinates (or 3-crown obstruction witness), interactive cut-frontier dragging (immediately highlighting any backward-crossed causal arrow!), and step-by-step Petri-net token firing with live S-invariant conservation, siphon highlighting, and spurious-marking comparison.
4. **Freeze manifest & blind World 4 receipt** proving zero post-freeze code edits.
