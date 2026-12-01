# Q80-request-01 · Spectral and Operator-Theoretic Diagrammatic Realizability: SVD Ellipsoids, Jordan Obstructions, Numerical Ranges, and Pseudospectral Stability

**Question ID:** `Q80`  
**Dispatch ID:** `Q80-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/docs/framework.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/archive/docs/research/addressed/Q56.md) · [Q58 spatial quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/archive/docs/research/addressed/Q58.md) · [Q72 hybrid `D2` dragging review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/archive/docs/research/addressed/Q72.md) · [Q74 visual counterexamples review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/archive/docs/research/addressed/Q74.md) · [Q75 chart conditioning review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a87f149/archive/docs/research/addressed/Q75.md)

---

## 1. Problem and Motivation

Linear operators $A \in \mathbb{R}^{n\times n}$ (and parametric operator families $A(t)$) sit at the heart of linear algebra, differential equations, control theory, quantum mechanics, and numerical analysis—yet standard visualizations routinely **deceive readers**:

- Plotting only the **eigenvalues** $\Lambda(A)$ makes a highly non-normal or defective Jordan matrix look indistinguishable from a benign normal/diagonal matrix with the exact same spectrum, hiding massive **transient norm amplification** ($\|A^k\|_2 \gg 1$ even when spectral radius $\rho(A) < 1$!) and extreme **perturbation sensitivity** ($\varepsilon$-pseudospectra bulging far outside $\Lambda(A)$).
- Plotting only the **unit-circle image ellipsoid** $A(S^1)$ absorbs rank, singular values $\sigma_1 \ge \sigma_2$, orientation $\operatorname{sgn}(\det A)$, and operator norm $\|A\|_2 = \sigma_1$, yet hides invariant subspaces, complex eigenvalues, and Jordan shear obstructions!
- Dragging a parameter $t$ across a **diabolic point** (normal symmetric degeneracy where eigenvalues cross cleanly with orthogonal eigenvectors) behaves totally differently from dragging through or circling a **Jordan exceptional point (EP)** (non-normal defective degeneracy with $\sqrt{t}$-branch-point sensitivity and monodromy swapping eigenvalues under a $2\pi$ loop!).

**Core question:** Formalize and prove the exact mathematical theory of **spectral & operator-theoretic diagrammatic realizability**—characterizing what operator laws each geometric view absorbs (SVD ellipsoid, invariant-subspace/Jordan flag, Kippenhahn elliptical numerical range $W(A)$, and certified $\varepsilon$-pseudospectrum $\Lambda_\varepsilon(A)$), proving sharp **spectral-insufficiency, Jordan-obstruction, and exceptional-point monodromy theorems**, and building an unforked pure-stdlib executable **linked operator-geometry synthesizer** + isolated `-I` checker + offline interactive operator-dragging workbench across contrasting worlds.

---

## 2. Formal Requirements

1. **Exact Linked Operator Substrates & Law-Absorption Classification (`Q56`, `Q58`):**
   - For rational matrices $A \in \mathbb{Q}^{n\times n}$ ($n = 2, 3$ and structured families) and exact rational 1-parameter / 2-parameter families $A(t), A(u,v)$:
     - **SVD & Action View:** Certify exact rational quadratic-form invariants of $A^T A$ ($\operatorname{tr}(A^T A) = \sigma_1^2+\sigma_2^2$, $\det(A^T A) = \sigma_1^2\sigma_2^2$, principal-axis eigendirections, orientation $\operatorname{sgn}(\det A)$, rank/kernel nullspace).
     - **Spectral & Jordan-Flag View:** Certify characteristic & minimal polynomials, algebraic vs. geometric multiplicity, normal ($A^T A = A A^T$) vs. non-normal defect $\|A^T A - A A^T\|_F^2 > 0$, and **Jordan shear obstruction** (proving no eigenbasis exists when $\dim \ker(A - \lambda I) < m_a(\lambda)$, and exhibiting the exact generalized-eigenvector flag $\{0\} \subset \ker(A-\lambda I) \subset \ker(A-\lambda I)^2$).
     - **Numerical Range $W(A)$ View:** Prove and certify the exact **Elliptical Range Theorem** for $2\times 2$ operators (foci at the eigenvalues $\lambda_1, \lambda_2$; minor-axis length $\sqrt{\|A\|_F^2 - |\lambda_1|^2 - |\lambda_2|^2}$, vanishing iff $A$ is normal!), plus exact supporting-line / Hermitian-part boundary tangents $\lambda_{\max}(\tfrac{1}{2}(e^{i\theta}A + e^{-i\theta}A^*))$ for $n \ge 3$ and containment $\operatorname{conv}(\Lambda(A)) \subseteq W(A)$.
     - **Certified $\varepsilon$-Pseudospectrum $\Lambda_\varepsilon(A)$ & Transient-Growth Witnesses:** Using exact rational certificates on the smallest singular value $\sigma_{\min}(zI - A) \le \varepsilon$ (equivalently certifying an explicit rational perturbation matrix $E$ with $\|E\|_2 \le \varepsilon$ such that $z \in \Lambda(A+E)$!) and exact rational vectors $v_0$ witnessing transient amplification $\|A^k v_0\|_2 / \|v_0\|_2 > 1$ despite $\rho(A) < 1$ (or $\|e^{tA}v_0\| > \|v_0\|$ despite $\alpha(A) < 0$).
2. **Sharp Spectral Deception & Singularity Theorems:**
   - **Eigenvalue-plot insufficiency theorem:** Exhibit an exact pair $(A_{\mathrm{norm}}, A_{\mathrm{non}})$ with identical characteristic polynomial and identical spectrum $\Lambda(A_{\mathrm{norm}}) = \Lambda(A_{\mathrm{non}})$ inside the stable disk $\rho < 1$, proving $A_{\mathrm{norm}}$ is monotone contracting ($\|A_{\mathrm{norm}}\|_2 = \rho < 1$, $W(A_{\mathrm{norm}}) = \operatorname{conv}(\Lambda)$) while $A_{\mathrm{non}}$ exhibits arbitrarily large certified transient growth and $\varepsilon$-pseudospectral protrusion outside the unit circle (connecting directly to `Q58` visual warrant and `Q74` counterexamples).
   - **Diabolic vs. Jordan Exceptional-Point (EP) Dragging Theorem (`Q72`):** Characterize continuous dragging along closed loops and straight segments in parameter space $(u, v)$ around (a) a normal symmetric diabolic degeneracy (real-analytic crossing, zero eigenvalue-swap monodromy, bounded condition number of eigenbasis) versus (b) a non-normal Jordan exceptional point (discriminant $\Delta(u,v) = 0$ simple zero wall, Puiseux $\sqrt{r}$ eigenvalue splitting, non-trivial $\mathbb{Z}/2\mathbb{Z}$ branch-swap monodromy around a loop encircling the EP, and unbounded eigenvector conditioning $\kappa(V) \to \infty$).

---

## 3. Mandatory Contrasting Operator Worlds (Anti-Fixation Controls)

One unforked pure-stdlib synthesizer + isolated exact checker must handle **three contrasting operator worlds** plus a **blind post-freeze 4th operator family**:

1. **World 1 — Normal vs. Non-Normal Iso-Spectral Contrast & Transient Growth ($2\times 2$ & $3\times 3$):**
   - Contrast a normal stable operator against a non-normal / defective Jordan-perturbed operator with the **exact same rational eigenvalues** $\rho < 1$: link the unit-ball SVD ellipsoid, exact elliptical numerical range $W(A)$ (collapsing to a segment/point iff normal, bulging outside the unit disk when non-normal), explicit certified perturbation matrices $E$ witnessing $z \in \Lambda_\varepsilon(A)$ with $|z| > 1$, and exact rational transient-growth trajectory $v_0, Av_0, \dots, A^k v_0$ peaking strictly above $\|v_0\|_2$.
2. **World 2 — Defective Jordan Shear Obstruction & 3D Generalized-Eigenvector Flag:**
   - A $3\times 3$ defective rational operator (e.g., a $2\times 2$ Jordan block plus a $1\times 1$ block, and a nilpotent $3\times 3$ single Jordan block) contrasting an explicit eigenbasis-diagonalizability obstruction certificate against the invariant flag $\{0\} \subset V_1 \subset V_2 \subset \mathbb{Q}^3$, exact SVD principal axes, and exact numerical-range supporting tangents.
3. **World 3 — Parametric Dragging Through Diabolic vs. Exceptional-Point (EP) Singularities:**
   - Compare a 2-parameter normal symmetric family $A_{\mathrm{sym}}(u,v)$ (diabolic point at $(0,0)$ with exact zero monodromy around a rational polygonal loop) against a 2-parameter non-normal family $A_{\mathrm{EP}}(u,v)$ (e.g., $\begin{pmatrix} u & 1 \\ v & -u \end{pmatrix}$ or shifted Jordan family with discriminant wall $u^2 + v = 0$, certifying exact discriminant sign changes, real-to-complex collision at the wall, and non-trivial branch-swap monodromy along an explicit rational polygon encircling the EP!).
4. **World 4 — Blind Post-Freeze Operator Family:**
   - Freeze all operator-analysis, exact perturbation/pseudospectrum, numerical-range, Jordan/flag, monodromy, HTML/SVG compilation, and isolated checker code under a SHA-256 manifest *before* selecting and encoding a fresh unseen rational operator / parametric family (e.g., a $3\times 3$ companion/Toeplitz nilpotent perturbation, a discrete damped oscillator with non-normal coupling, or a 2-parameter defective shear family). Run unchanged and verify all certificates, bounds, and obstructions.

---

## 4. Deliverables and Completion Conditions

1. `Q80-resolution.md`, `PROOFS.md` (linked operator law-absorption classification, elliptical numerical-range normality characterization, iso-spectral transient-growth & pseudospectral deception proof, Jordan-flag obstruction, and diabolic vs. EP monodromy separation), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable pure-Python-stdlib synthesizer + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports) independently verifying characteristic/minimal polynomials, exact rational perturbation matrices $E$ certifying $z \in \Lambda_\varepsilon(A)$ (checking exact $\det(zI - (A+E)) = 0$ and $\|E\|_2^2 \le \varepsilon^2$ via exact rational characteristic-polynomial/Sylvester bounds!), exact transient-growth witnesses $\|A^k v_0\|_2^2 > \|v_0\|_2^2$, Jordan-flag inclusions, elliptical $W(A)$ inequalities, monodromy winding parity, and forged-certificate rejections (forged perturbation exceeding $\varepsilon$, false diagonalizability claim on defective matrix, forged stability claim ignoring transient peak, fake monodromy loop).
3. Full unit test suite, forgery rejection suite, and a **self-contained offline interactive HTML/SVG operator workbench** (zero external non-SVG URLs) displaying synchronized views of (i) unit-circle SVD ellipsoid & vector orbit $A^k v_0$, (ii) complex plane with eigenvalues $\Lambda(A)$, numerical range $W(A)$, and certified $\varepsilon$-pseudospectrum contours with clickable perturbation inspector $E$, and (iii) interactive $(u,v)$ parameter plane letting users drag through diabolic points and loop around exceptional points to watch eigenvalues swap (verified via Node.js automated state agreement tests matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node interactive tests, negative controls, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze operator family are independently reproduced.
