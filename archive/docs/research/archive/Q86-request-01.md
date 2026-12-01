# Q86-request-01 · Conic, Semidefinite, and Metric-Rigidity Diagrammatic Realizability: Euclidean Distance Matrices, Bar-Joint Stress Obstructions, and Facial-Reduction Certificates

**Question ID:** `Q86`  
**Dispatch ID:** `Q86-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/docs/framework.md) · [Q56 law absorption](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q56.md) · [Q70 SONC/SOS visual proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q70.md) · [Q75 chart conditioning](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q75.md) · [Q80 spectral operators](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q80.md) · [Q81 substrate gluing](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q81.md)

---

## 1. Problem and Motivation

Our flagship Universal Theory (`Q83`) proved that primal–dual witness duality works completely for fields ($\mathbb{Q}, \mathbb{F}_p$), rational polyhedra (Farkas), and unrestricted $\mathbb{Z}$-SNF systems—yet **breaks down sharply on curved semidefinite / conic doctrines** for two deep mathematical reasons:

1. **Weakly infeasible spectrahedra (Pataki–Touzov failure of ordinary Slater duality):** A rational affine slice of the positive semidefinite cone $\mathbb{S}^m_+$ such as $\begin{pmatrix} 0 & 1 \\ 1 & t \end{pmatrix} \succeq 0$ has *no* PSD realization, yet every ordinary dual certificate $Y \succeq 0$ with $A^*(Y) = 0$ has $\langle C, Y \rangle = 0$ rather than $< 0$—requiring an explicit **facial-reduction / Liu–Pataki exact infeasibility certificate** (a finite chain of exposing PSD matrices $Y_1, \dots, Y_r$ reducing the cone face step by step until a strict separating witness emerges)!
2. **Irrational algebraic realizations forced by rational metric/LMI constraints:** Even when a rational linear matrix inequality (LMI) or a rational **Euclidean Distance Matrix (EDM)** / bar-joint framework is feasible in $\mathbb{R}^d$, its *unique* realization can force algebraic irrational coordinates (e.g., an equilateral triangle of rational squared edge lengths `1, 1, 1` in $\mathbb{R}^2$ has height $\sqrt{3}/2$, or `Q83`'s rational LMI forcing $x = \sqrt{2}$), whereas the **Gram matrix** $G = P^T P \succeq 0$ remains **100% exact rational**!

This opens a foundational geometric domain sitting right at the intersection of convex optimization, distance geometry, and interactive structural diagrams: **Conic, Semidefinite, and Bar-Joint Metric-Rigidity Realizability**:
- When does a rational squared-distance matrix $D_{ij} = \|p_i - p_j\|_2^2$ realize in Euclidean space $\mathbb{R}^d$? By Schoenberg's theorem, iff the centered Gram matrix $G = -\tfrac{1}{2} J D J$ is **positive semidefinite** ($G \succeq 0$) of **rank $\le d$**—with negative eigenvalue / negative Rayleigh-quotient vectors $v^T G v < 0$ (or Cayley–Menger determinant sign violations) serving as exact dual non-embeddability certificates!
- When is a **bar-joint framework** $(G, p)$ (e.g. a 4-bar linkage vs. braced square vs. $K_4$ / Desargues / bipartite $K_{3,3}$ tensegrity) **flexible** (admitting a non-trivial infinitesimal flex $u \in \ker R(p)$), **infinitesimally rigid**, or **universally / globally rigid** (certified by a **Connelly PSD equilibrium stress matrix** $\Omega \succeq 0$ of corank $d+1$ with $\Omega p = 0$)?

**Core question:** Formalize and prove the exact mathematical theory of **conic, semidefinite, and metric-rigidity diagrammatic realizability**—unifying (a) exact rational **Schoenberg / Cayley–Menger EDM realizability** & rank-defect dimension obstructions, (b) **spectrahedral feasibility vs. Liu–Pataki facial-reduction infeasibility certificates** (closing `Q83`'s weak-infeasibility gap!), and (c) **bar-joint infinitesimal rigidity, Maxwell–Laman counts, flexible mechanisms, and Connelly PSD stress matrices**—and build an unforked pure-stdlib **EDM / spectrahedral / rigidity synthesizer** + isolated `-I` checker + offline interactive linkage & spectrahedron explorer across contrasting worlds.

---

## 2. Formal Requirements

1. **Exact Rational Schoenberg / Cayley–Menger EDM Realizability & Dimension Bounds:**
   - Given a finite symmetric matrix $D \in \mathbb{Q}_{\ge 0}^{n\times n}$ with zero diagonal, form the exact rational Schoenberg Gram matrix $G = -\tfrac{1}{2} J D J$ ($J = I - \tfrac{1}{n}\mathbf{1}\mathbf{1}^T$).
   - **Realizability & Minimal-Dimension Theorem:** Prove and certify via exact rational congruent $LDL^T$ / inertia decomposition ($P G P^T = L \Delta L^T$ with $\Delta$ diagonal or $2\times 2$-block diagonal over $\mathbb{Q}$, zero floating-point drift!) that:
     - $D$ is Euclidean realizable iff $G \succeq 0$ (zero negative inertia), with exact minimal embedding dimension $d_{\min} = \operatorname{rank}(G)$;
     - Whenever $D$ is **non-Euclidean** (e.g., $K_{1,3}$ tree metric with unit edges and distance $2$ between leaves -> squared distances `1` and `4`, violating the Euclidean triangle/Schoenberg inequality, or a metric violating the 4-point Cayley–Menger bound), emit an explicit exact rational **dual obstruction vector** $v \in \mathbb{Q}^n$ with $\mathbf{1}^T v = 0$ and $v^T G v < 0$ (equivalently $v^T D v > 0$)!
     - Separate **rational Gram realizability** ($G \in \mathbb{Q}^{n\times n}$, exact $LDL^T$) from **rational coordinate realizability** ($p_i \in \mathbb{Q}^d$), proving explicitly via equilateral triangles / regular simplices that rational squared distances can force algebraic-number coordinates while admitting exact rational Gram certificates!
2. **Spectrahedral Feasibility & Exact Facial-Reduction Infeasibility Certificates (Closing `Q83` Meta-Theorem 3's Weak-Infeasibility Gap):**
   - For rational affine LMI slices $\mathcal{S} = \{x \in \mathbb{R}^k : A_0 + \sum_{j=1}^k x_j A_j \succeq 0\}$ ($A_j \in \mathbb{S}^m(\mathbb{Q})$):
     - Certify **strict feasibility** via an explicit rational witness $x \in \mathbb{Q}^k$ and exact rational $LDL^T$ positivity of $A(x) \succ 0$ (or boundary feasibility $A(x) \succeq 0$ with exact kernel basis);
     - Certify **strongly infeasible** slices via a single rational dual PSD matrix $Y \succeq 0$ satisfying $\langle A_j, Y \rangle = 0$ ($\forall j \ge 1$) and $\langle A_0, Y \rangle < 0$;
     - Certify **weakly infeasible** slices (such as Pataki–Touzov's $\begin{pmatrix} 0 & 1 \\ 1 & t \end{pmatrix} \succeq 0$ and higher-dimensional 2-step chains!) via an explicit finite **Liu–Pataki facial-reduction certificate** $(Y_1, V_1; \dots; Y_r, V_r)$ where each $Y_s \succeq 0$ exposes a proper face $\ker Y_s = \operatorname{im} V_s$ of the current reduced cone until the final step yields a strict separating certificate $\langle V_r^T A_0 V_r, Y_{\mathrm{final}} \rangle < 0$!
3. **Bar-Joint Rigidity, Infinitesimal Flexes & Connelly PSD Equilibrium Stress Certificates:**
   - Given a finite bar-joint graph $(G, p)$ with rational vertex coordinates $p_i \in \mathbb{Q}^d$ ($d = 2, 3$):
     - Compute the exact rational **rigidity matrix** $R(p)$ (rows $(p_i - p_j)$ on edge $ij$), its exact right kernel (trivial rigid motions $\dim = \binom{d+1}{2}$ + non-trivial infinitesimal flexes), and its exact left kernel (**equilibrium self-stresses** $\omega \in \mathbb{Q}^{|E|}$ with $\sum_{j\sim i} \omega_{ij}(p_i - p_j) = 0$);
     - Certify **flexibility** via an explicit non-trivial rational flex vector orthogonal to rigid motions (e.g., 4-bar square linkage);
     - Certify **infinitesimal rigidity** via exact rank $\operatorname{rank} R(p) = dn - \binom{d+1}{2}$ (e.g., braced square, $K_4$);
     - Certify **universal/global rigidity** (on generic/convex braced frameworks such as $K_4$ or convex polygon + crossing diagonals!) via an explicit exact rational **Connelly PSD stress matrix** $\Omega \succeq 0$ (verified via exact $LDL^T$!) with $\Omega p = 0$, $\Omega \mathbf{1} = 0$, and exact corank $d + 1$, contrasted against a **non-globally-rigid / flip-ambiguous** infinitesimally rigid framework (e.g., two triangles glued along an edge, admitting a reflection flip with zero PSD stress of corank $d+1$!) AND a **special singular realization** where Maxwell–Laman counts pass yet a geometric collinearity / conic coincidence creates an accidental self-stress & infinitesimal flex (e.g., $K_{3,3}$ on a conic or 3-bar collinear triangular prism!).

---

## 3. Mandatory Contrasting Conic/Rigidity Worlds (Anti-Fixation Controls)

One unforked pure-stdlib synthesizer + isolated exact checker must handle **three contrasting conic/rigidity worlds** plus a **blind post-freeze 4th system**:

1. **World 1 — Euclidean Distance Matrices & Schoenberg Dimension/Non-Euclidean Obstructions:**
   - Contrast (a) a rational-coordinate 2D realization (3-4-5 right triangle / rectangle), (b) an irrational-coordinate / rational-Gram 2D realization (equilateral triangle, squared distances `1,1,1`), (c) a 3D regular tetrahedron forcing $d_{\min} = 3$ (with exact certificate obstructing $d \le 2$), and (d) a **non-Euclidean metric** ($K_{1,3}$ claw with squared distances `1` and `4`, or a strict triangle-inequality violation) with exact dual vector $v^T G v < 0$.
2. **World 2 — Spectrahedra: Strictly Feasible, Strongly Infeasible & Weakly Infeasible Facial Reduction:**
   - Contrast (a) a strictly feasible 2D elliptope / correlation spectrahedron ($\begin{pmatrix}1 & x & y \\ x & 1 & z \\ y & z & 1\end{pmatrix} \succeq 0$ slice), (b) a strongly infeasible LMI with a 1-step dual $Y \succeq 0$, (c) Pataki–Touzov's weakly infeasible 2×2 slice $\begin{pmatrix} 0 & 1 \\ 1 & t \end{pmatrix} \succeq 0$ certified by a 2-step facial-reduction chain (plus explicit proof that no 1-step strict dual exists!), and (d) a 3×3 multi-step weakly infeasible LMI chain!
3. **World 3 — Bar-Joint Rigidity: Flexible Linkage, Flip-Ambiguous Rigid, Globally Rigid Connelly Stress & Singular Collinear Flex:**
   - Contrast four exact 2D rational bar-joint frameworks: (a) 4-cycle flexible square (1 non-trivial flex), (b) two triangles sharing one edge (infinitesimally rigid, flip-ambiguous, zero self-stress), (c) convex $K_4$ (globally rigid with explicit exact rational Connelly PSD stress matrix $\Omega \succeq 0$ of corank 3!), and (d) a **Maxwell–Laman singular realization** (e.g., 6-vertex prism / $K_{3,3}$ on a conic/degenerate position where edge count $2n-3$ holds yet $\operatorname{rank} R(p) < 2n-3$, exposing both a non-zero self-stress and an accidental infinitesimal flex!).
4. **World 4 — Blind Post-Freeze Conic / Metric-Rigidity System:**
   - Freeze all EDM/Schoenberg, $LDL^T$-inertia, facial-reduction, rigidity-matrix, Connelly-stress, HTML/SVG compilation, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen conic/rigidity system (e.g., a 5-point 3D bipyramid EDM + non-Euclidean perturbation, a 3D wheel/tensegrity bar-joint framework, or a fresh 4×4 weakly infeasible spectrahedron). Run unchanged and verify all inertia, facial-reduction, rigidity, and stress certificates.

---

## 4. Deliverables and Completion Conditions

1. `Q86-resolution.md`, `PROOFS.md` (exact rational $LDL^T$ inertia soundness, Schoenberg EDM realizability & minimal dimension proof, Liu–Pataki facial-reduction soundness & weak-infeasibility separation, Maxwell–Laman rigidity & Connelly PSD stress universal-rigidity soundness, and honest scope limits regarding algebraic-number coordinate extraction / non-generic global rigidity), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable pure-Python-stdlib synthesizer + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports, zero floating-point constants) independently verifying exact rational $LDL^T$ PSD/inertia factorizations, dual EDM obstruction vectors, every step of facial-reduction chains ($Y_s \succeq 0$, $\operatorname{im} V_s = \ker Y_s$, final strict separation), rigidity matrix ranks/flexes/stresses, Connelly PSD stress corank, and forged-certificate rejections (forged PSD factorization on indefinite matrix, fake 1-step dual on weakly infeasible LMI, fake facial-reduction matrix not annihilating reduced constraint, forged Connelly stress with negative eigenvalue or wrong corank, fake rigidity claim on singular $K_{3,3}$).
3. Full unit test suite, forgery rejection suite, and a **self-contained offline interactive HTML/SVG Conic & Rigidity Explorer** (zero external non-SVG URLs) letting users inspect EDM Gram inertia & non-Euclidean obstructions, step through facial-reduction chains on spectrahedra, and poke/flex bar-joint linkages while viewing exact rigidity rank, equilibrium tension/compression bars, and Connelly stress eigenvalues (verified via Node.js automated state agreement tests matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node interactive tests, forgery rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze conic/rigidity system are independently reproduced.
