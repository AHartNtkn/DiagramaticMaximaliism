Ran command: List docs directory (`git status && find docs -maxdepth 4 -not -path '*/.*' | sort`)
Viewed README.md:1-143
Viewed plan.md:1-100
Ran command: List docs/domain-problems/ (`ls -la docs/domain-problems/`)
Viewed README.md:1-165
Viewed instance-views.md:1-127
Viewed examples.md:1-70
Viewed brief.md:1-18
Viewed visual-proofs.md:1-24
Viewed diagram-quality.md:1-59
Ran command: List repository root (`ls -la`)
Ran command: List guide directory (`find guide -maxdepth 4 -not -path '*/.*' | sort`)
Viewed README.md:1-8
Viewed ch10_frontier_playbook.typ:1-98
Viewed ch05_wiring_calculi.typ:1-120

To stress-test the existing toolkit (the 11 design tasks in [docs/domain-problems/README.md](file:///home/antigravity/AHartNtkn/DiagramaticMaximaliism/docs/domain-problems/README.md) and the playbook in [ch10_frontier_playbook.typ](file:///home/antigravity/AHartNtkn/DiagramaticMaximaliism/guide/src/ch10_frontier_playbook.typ)), a good candidate should avoid domains already heavily worked in the repo (permutations/swaps, Boolean circuits/MLL, dependent types, planar springs, binary vector spaces, toy Petri nets, formal concept tables) while exercising *several* parts of the toolkit at once—wiring discovery, multi-view/derived objects, symmetries, constraint propagation, and diagram quality.

Here are six small, structure-rich candidates that are taught and manipulated almost entirely via dry symbols or lookup tables in practice:

---

### 1. Functional Dependencies & Schema Normalization (Armstrong's Axioms on 3–4 attributes)
* **The domain:** Functional dependencies $X \to Y$ on 3–4 attributes (only 8–16 subsets), closure systems, canonical covers, lossless-join decompositions, and BCNF vs. 3NF.
* **Why it's underserved visually:** Every CS student learns it via arrow-list symbol pushing and Chase tableaux; there is almost no practical graphical calculus for deriving dependencies, spotting redundancies, or seeing why a decomposition is lossless or loses a dependency.
* **What parts of the toolkit it tests:**
  * *Two related object kinds:* syntactic FD sets (presentations) vs. semantic closure lattices / legal tables.
  * *Wiring discovery (Ch. 5):* Armstrong's axioms naturally test the **cartesian** (copy/delete) wiring recognizer vs. bare wiring.
  * *Structure & decomposition (Ch. 4):* independent coordinate cuts, tree-joined projections (lossless joins), and derived formal concepts (closed attribute sets).
  * *Quality & certificates (Ch. 2 / Q52):* minimal reading certificates for detecting a redundant FD or justifying why a schema is 3NF but not BCNF.
* **Scope:** Tiny and fast; 3–4 attributes already exhibit every real subtlety (multiple minimal covers, BCNF/3NF split, dependency loss).

---

### 2. Three-Valued Łukasiewicz Logic (`Ł3`, the 3-element MV-algebra)
* **The domain:** $\{0, \tfrac{1}{2}, 1\}$ with negation $\neg x = 1 - x$, non-idempotent monoidal sum/product ($x \oplus y = \min(1, x+y)$, $x \odot y = \max(0, x+y-1)$), residuated implication $x \to y$, and definable lattice operations $\wedge, \vee$—optionally contrasted with Belnap's 4-valued bilattice `B4`.
* **Why it's underserved visually:** Unlike Boolean algebra (Venn diagrams, Karnaugh maps, logic gates, ZX), `Ł3` and MV-algebras are almost universally done with 3×3 truth tables and Wajsberg axioms.
* **What parts of the toolkit it tests:**
  * *Wiring media (Ch. 5):* contrasting the non-idempotent monoidal fragment $(\oplus, \odot, \neg)$ against the idempotent lattice fragment $(\wedge, \vee)$.
  * *Finite-model synthesis & local vocabularies (Ch. 4–5 / Q51):* `Ł3` has a ternary majority (median) operation, so it hits the **positive** side of Q24 (sharp pin-conflict budget = 2) and Q51 (finite local incidence vocabulary).
  * *Independent cuts:* `B4` factors cleanly into two independent Boolean channels (`evidence-for` / `evidence-against`), whereas `Ł3` is irreducible (prime size 3), forcing a coupled or constrained view.
  * *Visual proofs (Ch. 2):* embedding `Ł3` into $[0,1]$ (piecewise-linear McNaughton geometry) lets us derive symmetry-axis visual proofs of identities like $(x \to y) \to y = x \vee y$.
* **Scope:** 3 elements—exhaustive finite-model algorithms run instantaneously.

---

### 3. Qualitative Spatial Reasoning: `RCC-5` (5-Atom Region Connection Calculus)
* **The domain:** The 5 mutually exclusive spatial relations between nonempty regions (`EQ`, `PP`, `PPi`, `PO`, `DR`), forming a 32-element relation algebra with nondeterministic composition, converse, path consistency, and geometric realization.
* **Why it's underserved visually:** Papers draw 5 Venn cartoons to *define* the atoms, then abandon visuals completely and dump an opaque 5×5 (or 8×8 for RCC-8 / 13×13 for Allen's Interval Algebra) acronym table for composition and constraint solving.
* **What parts of the toolkit it tests:**
  * *Relational wiring & alphabets (Q31):* primitive-positive synthesis on nondeterministic composition tables.
  * *Partial completion & local propagation (Q24 / Q28):* checking pin-conflict budgets and bounded $k$-consistency (path consistency!) on 3–4 region constraint networks.
  * *Symmetries & derived views (Ch. 4):* `PP`/`PPi` anti-automorphism, derived macro-relations (`part-of`, `overlaps`) via formal concepts.
  * *Geometry & dragging (Q43 / Ch. 8):* when a consistent RCC-5 network can be realized on 1D intervals vs. requiring 2D planar regions, and dragging regions across boundary transitions.
* **Scope:** 5 atoms, 3–4 region networks—very compact yet touches almost every chapter of the guide.

---

### 4. Small Algebraic Effects: 1-Bit Global State (`get` / `put_0` / `put_1`)
* **The domain:** The Plotkin–Power Lawvere theory of 1-bit mutable state (7 crisp equations governing non-commutativity, idempotence, state erasure, and branching), optionally extended with `fail` (exceptions).
* **Why it's underserved visually:** Algebraic effects and handlers are taught almost exclusively via equational derivations, monadic `do`-notation, and operational semantics (occasionally ad-hoc decision trees, rarely a genuine compositional graphical calculus).
* **What parts of the toolkit it tests:**
  * *Dual object kinds:* syntactic effect trees (histories) vs. semantic state transformers $S \to S \times V$ (only 16 distinct 1-bit-to-1-bit transformers).
  * *Wiring discovery (Ch. 5):* cleanly triggers failure of free cartesian wiring (effectful `put` breaks copying/discarding), then lets the toolkit formally compare implicit-effect boxes against explicit state-threading wires!
  * *Congruence refinement & macros (Ch. 4–5):* which tree distinctions survive if a handler only observes the return value, and whether adding a derived macro like `toggle` preserves a finite box-level rulebook.
  * *Quality comparison (Ch. 2):* decision tree vs. explicit state-rail diagram vs. transition table on verifying laws like `get(put_0(x), put_1(x)) = x`.
* **Scope:** 2 states, 16 semantic transformers—tiny, self-contained, and genuinely non-commutative.

---

### 5. Abstract Interpretation: The `Sign × Parity` Reduced Product
* **The domain:** Two small abstract domains (`Sign` = 5 elements $\{\bot, -, 0, +, \top\}$ and `Parity` = 4 elements $\{\bot, \mathrm{Even}, \mathrm{Odd}, \top\}$), Galois connections from $\mathcal{P}(\mathbb{Z})$, abstract transfer functions ($+^\sharp, \times^\sharp$), precision loss, and the **reduced product** operator eliminating impossible pairs like `(0, Odd)` (collapsing 20 pairs to 13 states).
* **Why it's underserved visually:** Static analysis texts draw one Hasse diamond for `Sign` and then handle transfer functions, completeness failures, and reduced-product synchronization entirely via tables and formulas.
* **What parts of the toolkit it tests:**
  * *Multi-view synchronization (Ch. 4 & 6):* incompatible cross-pane pairs, join-of-projections, and shared witnesses between the `Sign` and `Parity` panes.
  * *Operation-forced distinctions (Ch. 4):* congruence refinement showing which distinctions `+` vs. `×` force an abstract view to retain to stay complete.
  * *Pinned constraint propagation (Q24 / Q28):* propagating Sign+Parity constraints across small arithmetic expression graphs (`x + y = z`, `x * y = w`).
  * *Quality comparison (Ch. 2):* two synchronized small panes with reduction links vs. one 13-node reduced lattice.
* **Scope:** 5 + 4 elements (13 reduced states)—very fast to analyze completely.

---

### 6. Iterated Belief Revision (`AGM` + Darwiche–Pearl on 3 Possible Worlds)
* **The domain:** 3 possible worlds (8 belief sets, 13 total plausibility preorders), revision $K * \varphi$ and contraction $K \div \varphi$ connected by the Levi/Harper identities, and competing iterated-revision rules (Boutilier natural vs. Lexicographic vs. Moderate).
* **Why it's underserved visually:** Almost entirely taught as symbolic postulate lists (`K*1–K*8`, `C1–C4`). Informal Grove-sphere cartoons illustrate single-step revision statically but don't work as a calculus for iterated revision or comparing policies.
* **What parts of the toolkit it tests:**
  * *Hidden vs. visible state (Ch. 4):* congruence refinement—starting from only the visible belief set (minimal worlds), how much of the hidden plausibility ranking do future revisions force a view to keep?
  * *State-change geometry & undo (Ch. 3, 4, 8):* commuting-action geometry (when do two revisions commute?), local undo (when does contraction reverse revision?), and `S_3` equivariance of tie-breaking.
  * *Quality & justification (Ch. 2):* comparing entrenchment matrices, Grove spheres, and layered Hasse diagrams for justifying why a belief survives $(K * \varphi) * \psi$.
* **Scope:** 3 worlds, 13 epistemic states—small enough to enumerate and test exhaustively.

---

### Quick comparison & top picks

| Candidate | Core Flavor | Biggest Toolkit Stress-Test | Size |
| :--- | :--- | :--- | :--- |
| **1. Functional Dependencies** | Relational / order-theoretic | Cartesian wiring, lossless cuts, presentations vs. closures, quality | 3–4 attrs |
| **2. Łukasiewicz `Ł3`** | Non-classical algebra / logic | Wiring media, Q24/Q51 positive synthesis, visual proofs in $[0,1]$ | 3 values |
| **3. `RCC-5`** | Qualitative spatial / relational | Nondeterministic composition, Q28 path consistency, 1D vs. 2D realizability | 5 atoms |
| **4. 1-Bit State Effects** | Compositional / PL semantics | Wiring obstructions, explicit state-rail derivation, histories vs. semantics | 2 states / 16 maps |
| **5. `Sign × Parity`** | Multi-view / lattices | Cross-pane synchronization, precision loss, congruence refinement | 13 reduced states |
| **6. AGM Belief Revision** | State transitions / hidden order | Hidden-state refinement, commuting actions, undo, justification | 3 worlds / 13 states |

If you want the **broadest end-to-end test of creating a compositional graphical calculus** (testing wiring media, presentations vs. semantics, and diagram quality), **#4 (1-Bit Global State)** or **#1 (Functional Dependencies)** are probably the sharpest choices. If you want to lean more into **finite-model discovery, constraint propagation, and geometric realizability**, **#3 (`RCC-5`)** or **#2 (`Ł3`)** will push those parts of the toolkit hardest.

Which of these—or what direction—appeals most? Once we pick one, we can write a crisp [domain brief](file:///home/antigravity/AHartNtkn/DiagramaticMaximaliism/docs/domain-problems/brief.md) and run the toolkit on it step by step.

> "creating a compositional graphical calculus" if the toolkit only allows that, then it's failed at its core purpose.

Viewed coverage.md:1-100

Given an unambiguous specification of a mathematical domain—whether by axioms/presentations, a model or family of models, finite or semialgebraic structures, transition systems, or claims to prove—along with the intended semantics and tasks, the **ideal outcome** of applying the toolkit is a complete, mathematically justified **diagrammatic infrastructure for understanding, proving, and manipulating the domain**.

Importantly, the visual medium is an *output*, not an assumption. A full ideal outcome delivers eight interlocking things:

---

### 1. Structural Inventory & Derived Object Kinds
Starting from the raw specification, the toolkit extracts what the mathematics actually contains before drawing anything:
* **All relevant object kinds—including derived ones:** Not only the objects initially named, but secondary kinds that emerge naturally from the subject (e.g., quotients, dual objects/concepts, factorizations, histories vs. endpoints, invariants, orbits), together with what makes two objects of each kind equal.
* **Decomposition & coupling:** Whether the domain splits cleanly into independent modules/factors, or where operations irreversibly couple parts together.
* **Symmetries & canonicality:** The exact automorphism structure of the domain, separating what is **intrinsic** to the mathematics from what requires an **arbitrary choice** (an ordering, basis, labelling, witness, reference state, or layout).
* **Cross-kind maps and joint judgments:** All mathematically meaningful maps, projections, dualities, and multi-object relations connecting the domain's object kinds.

### 2. Derived Diagrammatic Representations (Presentations & Calculi)
For each object kind and task, the toolkit derives concrete diagrammatic representations—whether geometric loci, polytopes, incidence configurations, lattices, matrices/grids, token nets, coordinate projections, *or* wiring calculi—each equipped with:
* **Explicit interpretation:** Exactly what every mark, spatial relation, and boundary denotes, and which geometric equivalences represent mathematical equality (geometric coherence).
* **Native operations & rules:** Which mathematical constructions, equations, or inequalities happen *by geometry* (continuous deformation, local moves, incidence checks) rather than symbol-pushing—with soundness and completeness proofs on the intended scope, or an exact certificate of what a single medium cannot capture.
* **Complementary instance views ("positive redundancy"):** For any individual object in the domain, the family of distinct views derivable from its parts, actions, and correspondences, stating precisely what each view makes directly readable and what information it discards.

### 3. Visual Proofs & Proof Geometry
Visual proof is a first-class deliverable, not an illustration tacked on afterward:
* **Visual proofs of domain claims:** For key theorems, identities, inequalities, or obstructions in the domain, geometric configurations whose structure directly establishes the conclusion across *all* admissible instances (including degenerate, boundary, and sign/orientation-flipping cases), explicitly stating which geometric inference the reader uses and why the hypotheses license it.
* **Proof geometry (when proofs themselves are objects):** A specification of which derivations count as the same proof, an intrinsic geometric correctness criterion, geometric composition/cut, and what distinguishes distinct proofs of the same judgment (or a proof that a candidate quotient collapses those distinctions).

### 4. Multi-View Synchronization, Cross-Language Reasoning & Partial Construction
Because one view rarely exposes everything cleanly, the toolkit specifies how multiple views work together:
* **Cross-view translations & compatibility:** Exact conditions for when a fact in one view determines a fact in another, when several partial views are jointly faithful (and minimal menus achieving this), when pairwise links need a shared witness, and how hidden distinctions forced by domain operations constrain every valid view.
* **Cross-language reasoning:** Sound and complete ways to establish or witness a judgment relating *different* kinds of objects across different diagrammatic languages.
* **Partial states & conflict explanation:** For constructive tasks, what partial commitments fix, whether valid completions exist, when bounded local propagation suffices, and minimal, inspectable **conflict certificates** explaining why a user's choices are inconsistent.

### 5. Interactive Manipulation, Gestures & Dynamics
To make the diagrams genuinely *doable* rather than merely static pictures:
* **Native gestures:** Which discrete moves or continuous drags correspond directly to mathematical actions, what counts as one elementary edit, and how an edit in one view propagates to all linked views.
* **Exact behavioral guarantees:** Settled verdicts on **local undo**, **path independence**, **repaint locality/radius**, **continuous path lifting**, **branch memory through singularities**, and **stateless mode budgets**—distinguishing what can be promised from the visible state alone vs. what requires storing history or hidden state.

### 6. Objective Diagram Quality & Tradeoff Frontier
Semantic adequacy is not enough (a tangled wire diagram and a clean matrix can express the exact same relation). The toolkit objectively compares candidate representations and layouts on stated tasks:
* **Salience vs. mathematical warrant:** Identifying what a drawing makes conspicuous—including incidental alignments, crossings, apparent congruences, or groupings among *indispensable* marks—and testing (by varying layouts and legal instances) which features carry genuine mathematical meaning vs. unsupported impressions.
* **Evidence, justification & search cost:** Classifying which visible sites belong to minimal reading certificates or witness justifications, which create **unassigned visual burden**, and what worst-case inspection effort a reader pays to locate and verify an answer.
* **Nondominated design frontier:** Reporting when one representation or layout strictly dominates another on stated costs, and preserving incomparable alternatives when a choice depends on an external tradeoff or reader preference.

### 7. Provenance Ledger & Sharp Obstruction Certificates
Every part of the resulting design is mathematically accountable:
* **Full traceability:** Every representational choice—every mark, axis, equivalence, proof step, and gesture—is traced explicitly to either:
  1. a mathematical consequence of the domain specification,
  2. a declared choice of task, reader model, or display medium, or
  3. an empirical/perceptual/aesthetic choice outside pure mathematics.
* **Sharp impossibility certificates:** Wherever an appealing promise fails (e.g., no equivariant canonical view, no single faithful planar/convex display, no finite complete local rulebook, no bounded conflict explanation, no global continuous naming section), the toolkit returns a **concrete separating counterexample or obstruction proof** naming the exact hypothesis that breaks and what relaxation makes a construction possible.

### 8. Actionable Interface / Skill Specifications
Finally, the verified representations compile into concrete, testable interactive skills—each specifying a starting state, legal user manipulations across synchronized views, and an observable checker that verifies the intended mathematical reasoning or witness rather than an accidental proxy.

---

In short, testing the toolkit on a novel domain succeeds to the extent it actually **produces these outputs from the domain specification** (or honestly flags where the toolkit currently has a gap and forces us to supply a visual method, reader model, or construction by hand—which is itself valuable research evidence).

With that benchmark on the table, which kind of domain would you like to pick to put the toolkit through its paces?
