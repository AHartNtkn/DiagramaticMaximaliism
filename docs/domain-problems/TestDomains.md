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

Viewed FirstConvo.md:1-120

Fair catch—that closing framing leaned way too hard on string diagrams and wiring media. The whole point of the programme is to start from an unambiguous mathematical subject *without* presupposing a visual method (wires, polytopes, loci, lattices, incidence configurations, proof figures, or linked views) and see what the toolkit can actually derive—and where it falls short and forces manual invention.

To genuinely test that, we want small domains that **resist** being reduced to a compositional wiring calculus, have deep multi-layered structure, and have almost no good visual explanation in practice. Here are six strong candidates of that kind:

---

### 1. Finite Topological Spaces (2–5 points, from Sierpiński space to the 4-point "finite circle")
* **The structure:** Open vs. closed sets, closure and interior operators, Kuratowski's 14-set algebra, separation axioms ($T_0, T_1, T_2$), continuous maps, quotient topologies, Alexandrov duality (open-set lattice $\leftrightarrow$ specialization preorder), and genuine homotopy theory (removal of "beat points" / deformation retracts—a 4-point space already has $\pi_1 \cong \mathbb{Z}$).
* **Why it's underserved visually:** General topology relies almost entirely on abstract open-set axiom chasing and $\varepsilon$-$\delta$ metric disks, which actively mislead on non-Hausdorff spaces, quotients, and finite homotopy.
* **How it tests the toolkit:**
  * Can the toolkit *derive* the specialization preorder, closed-set duality, and closure/interior operators directly from an open-set table—without us hand-coding Alexandrov duality?
  * Multi-view synchronization (open-set blobs $\leftrightarrow$ specialization poset $\leftrightarrow$ continuous-map fibers) and checking which invariants survive quotients or beat-point edits.
  * Diagram quality & visual proofs: diagnosing why Venn-blob drawings obscure continuity and order, and deriving visual proofs of facts like "$T_1$ finite spaces are discrete" or "continuous = order-preserving."
* **Size:** 3–5 points—tiny, completely enumerable, yet remarkably deep.

---

### 2. Small Galois Extensions ($\mathbb{Q}(\sqrt{2},\sqrt{3})/\mathbb{Q}$ and $\mathbb{Q}(\sqrt[3]{2},\omega)/\mathbb{Q}$)
* **The structure:** Degree-4 ($V_4$) and degree-6 ($S_3$) splitting fields combining several distinct object kinds: polynomials and their roots, intermediate subfields, the Galois automorphism group, normal vs. non-normal intermediate extensions ($\mathbb{Q}(\sqrt[3]{2})$ vs. $\mathbb{Q}(\omega)$), trace/norm maps, and the order-reversing Galois correspondence.
* **Why it's underserved visually:** Textbooks draw two static, disconnected Hasse skeletons (subfields on the left, subgroups on the right) and then do *all* actual Galois reasoning—normality, conjugation of roots, fixed fields, basis choice, factoring over intermediate fields—purely symbolically.
* **How it tests the toolkit:**
  * *Derived object kinds & duality:* recovering the Galois correspondence from the `(element/root, automorphism)` fixed-point incidence table.
  * *Symmetry & canonicality:* identifying which bases, elements, and root pairings are intrinsic vs. symmetry-breaking (automorphism/stabilizer tests).
  * *Multi-view & continuous extension:* linking root permutations, subfield lattices, and polynomial factorizations—and even testing monodromy (dragging polynomial coefficients continuously around the discriminant, where root labels swap!).
  * *Visual proofs:* visually establishing why a subfield is normal iff its subgroup is normal, or why $\mathbb{Q}(\sqrt[3]{2})$ has trivial automorphism group despite degree 3.
* **Size:** 4 and 6 elements/automorphisms—small enough to work out completely.

---

### 3. Multivariate Information Theory on 3 Binary Random Variables
* **The structure:** Joint probability distributions on $\{0,1\}^3$ (the simplex $\Delta_7$), marginals, conditional independence, Markov chains ($X - Y - Z$), entropy/mutual information, Shannon information inequalities, and the distinction between **redundancy** (Copy), **independence**, and **synergy** ($Z = X \oplus Y$, where every pair is independent yet the triple is deterministic).
* **Why it's underserved visually:** Not just underserved—*actively broken* in practice. Textbooks use 3-circle Venn / I-diagrams, which put negative numbers inside overlapping areas (because interaction information $I(X;Y;Z)$ can be negative), destroying area intuition and conflating genuinely different joint structures.
* **How it tests the toolkit:**
  * *Continuous geometry & fibers (Ch. 4 & 8):* minimum-axis/semialgebraic views of distributions under marginal and entropy observations, and lifting continuous drags while keeping marginals fixed.
  * *Compatibility & hidden witnesses:* pairwise independence vs. global dependence in a *continuous* probabilistic setting.
  * *Visual proofs & quality diagnosis (Ch. 2):* formally pinning down *why* Venn/I-diagrams fail as an objective diagram-quality defect, and testing whether the toolkit can derive a better geometric proof of the chain rule, subadditivity, or data processing inequality.
* **Size:** 3 binary variables (8 joint states)—compact, continuous, and completely non-wiring-based.

---

### 4. Small Finite Commutative Rings with Zero Divisors & Nilpotents ($\mathbb{Z}/4\mathbb{Z}$, $\mathbb{Z}/6\mathbb{Z}$, $\mathbb{Z}/8\mathbb{Z}$, $\mathbb{F}_2[\varepsilon]/(\varepsilon^2)$)
* **The structure:** Two coupled operations (addition + multiplication linked by distributivity), generating rich derived sub-objects: units, zero divisors, nilpotents, ideals, quotient rings, and the sharp structural split between Chinese Remainder decomposability ($\mathbb{Z}/6\mathbb{Z} \cong \mathbb{Z}/2\mathbb{Z} \times \mathbb{Z}/3\mathbb{Z}$) and indecomposable local rings with nilpotents ($\mathbb{Z}/4\mathbb{Z}$, $\mathbb{F}_2[\varepsilon]/(\varepsilon^2)$).
* **Why it's underserved visually:** Clock diagrams visualize modular *addition* and completely hide multiplication, ideals, zero divisors, and nilpotents. Ring theory at small orders falls straight back to Cayley tables and symbolic ideals.
* **How it tests the toolkit:**
  * *Automatic structural discovery:* independent coordinate cuts rediscovering the CRT split of $\mathbb{Z}/6\mathbb{Z}$ and certifying that $\mathbb{Z}/4\mathbb{Z}$ and $\mathbb{F}_2[\varepsilon]/(\varepsilon^2)$ cannot split.
  * *Congruence refinement & derived objects:* discovering ideals as the operation-compatible partitions, separating unit actions from nilpotent collapses, and testing automorphism orbits.
  * *Visual proofs & comparison:* comparing candidate multi-operation representations on how directly they expose $ab = 0$ with $a,b \neq 0$ vs. $a^2 = 0$, and visually proving why a finite ring without zero divisors must be a field.
* **Size:** 4–8 elements—trivial to compute exhaustively, surprisingly tricky to represent cleanly!

---

### 5. Small Non-Associative Loops & Quasigroups (Order 4–5)
* **The structure:** A finite set with a Latin-square multiplication $(Q, \cdot)$ that has unique left/right division (`\`, `/`) and an $S_3$ **parastrophy** symmetry (6 conjugate operations from the same ternary relation $x \cdot y = z$), isotopy vs. isomorphism, and non-associative identities (Bol, Moufang, associativity).
* **Why it's underserved visually:** Taught almost purely as Latin squares / Cayley tables. The geometric viewpoint (a **3-net** of three families of parallel lines where associativity = Reidemeister's closure theorem and Moufang = hexagonal closure) lives in niche incidence-geometry literature and is almost never used as an explanatory or manipulable visual calculus.
* **How it tests the toolkit:**
  * *Discovery from a single table:* starting from just a 5×5 multiplication table, can the toolkit recover the 3-way symmetric incidence structure, detect the $S_3$ parastrophy symmetries, and expose associator failures via commuting-action / closure geometry?
  * *Obstructions (Q28):* Latin squares sit right on the boundary of local propagation / planar consistency obstructions.
  * *Quality comparison:* rigorously comparing a Cayley table, a 3-net incidence drawing, and bipartite-matching slices for checking division, isotopy, and associativity failures.
* **Size:** Order 4–5 (order 5 is the smallest size with non-associative loops).

---

### 6. Representation Theory of a Small Group ($S_3$ or $D_4$)
* **The structure:** Group elements, conjugacy classes, irreducible representations, character tables (3×3 for $S_3$, 5×5 for $D_4$), row-and-column orthogonality, Maschke decomposition into irreps, tensor-product rules, and induction/restriction duality (Frobenius reciprocity) with subgroups ($C_2, C_3 \le S_3$).
* **Why it's underserved visually:** Character tables are famously presented as opaque grids of numbers; students check orthogonality and decompose representations by arithmetic dot products with almost no visual intuition for why row and column orthogonality hold simultaneously or what induction vs. restriction geometrically does.
* **How it tests the toolkit:**
  * *Cross-kind duality & linear observations:* conjugacy classes vs. irreps as dual objects, linear observation/projection views (Ch. 4) for decomposing a module into isotypic components.
  * *Symmetry & invariance:* what survives basis change (characters/projections) vs. what depends on an arbitrary basis choice (matrix entries).
  * *Visual proofs:* seeing whether the toolkit can derive a geometric/incidence explanation for Schur orthogonality or Frobenius reciprocity.
* **Size:** Order 6 ($S_3$, 3 irreps) or order 8 ($D_4$, 5 irreps).

---

*(Note: from the previous list, **`RCC-5` qualitative spatial reasoning** and **AGM iterated belief revision on 3 worlds** also avoid the string-diagram bias—both are about relational/order/state-space geometry rather than wires.)*

### Which kind of stress-test do you want?
* If you want a **pure discrete-conceptual test** (derived dualities, hidden equivalence, visual proofs, non-obvious geometry): **#1 Finite Topological Spaces** or **#2 Small Galois Extensions**.
* If you want to test **continuous geometry + broken conventional visuals + inequalities**: **#3 Multivariate Information Theory on 3 Binary Variables**.
* If you want a **tiny algebraic table with maximal surprise** (where the toolkit has to discover structure from raw tables without hand-holding): **#4 Small Commutative Rings ($\mathbb{Z}/4, \mathbb{Z}/6, \mathbb{F}_2[\varepsilon]/(\varepsilon^2)$)** or **#5 Order-5 Loops/Quasigroups**.

Do any of these jump out as the right testbed—or is there a different mathematical flavor (e.g., analysis, number theory, differential/discrete geometry, logic) you'd rather aim at?
