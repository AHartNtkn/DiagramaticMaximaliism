# Q93-request-01 · Exact Ordered Real-Algebraic Field Realizability and Algebraic-Degree Obstructions: Exact $\mathbb{Q}(\alpha)$ Arithmetic, Irrational Conic/LMI Certificates, and Rational-vs.-Algebraic Coordinate Separations

**Question ID:** `Q93`  
**Dispatch ID:** `Q93-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/docs/framework.md) · [Q66 algebraic game bifurcations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/archive/docs/research/addressed/Q66.md) · [Q83 universal theory](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/archive/docs/research/addressed/Q83.md) · [Q84 curved & symplectic](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/archive/docs/research/addressed/Q84.md) · [Q85 symmetry & Weyl](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/archive/docs/research/addressed/Q85.md) · [Q86 conic & rigidity realizability](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/archive/docs/research/addressed/Q86.md) · [Q86 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab4/tools/engines/conic_rigidity/SCHEMA.md)

---

## 1. Problem and Motivation

Both our flagship Universal Theory (`Q83` Meta-Theorem 3) and our conic/rigidity closure (`Q86` §5) uncovered the **exact same fundamental wall** for pure-$\mathbb{Q}$ realizability engines: **rational inputs routinely force irrational real-algebraic witnesses**, breaking pure-$\mathbb{Q}$ primal, dual, and coordinate certificates!

Consider four sharp, independently verified examples already sitting in our programme:

1. **Rational LMIs with zero rational primal OR dual/facial-reduction witnesses (`Q86` §5 & `Q83`):** In `Q86`, the explicit $4\times 4$ rational symmetric pair $(T, S)$ satisfies $t T + x S \succeq 0 \iff t \ge 0,\; x = \sqrt{2}\,t$. Consequently:
   - The boundary-feasible spectrahedron $T + x S \succeq 0$ has its **unique** primal solution at $x = \sqrt{2} \notin \mathbb{Q}$; and
   - The strongly infeasible rational affine LMI $\langle T, X \rangle = -3,\; \langle S, X \rangle = -3,\; X \succeq 0$ has an exact separating dual $Y = T + \sqrt{2}\,S \succeq 0$ (with $\|Y\|_F^2 = 27$), yet admits **no nonzero rational PSD dual and no rational first facial-reduction step**!
2. **Dimension-dependent rationality of Euclidean Distance Matrices (`Q86`):** The equilateral triangle with rational squared distances $D_{ij} = 1$ ($i \neq j$) has **no rational coordinate realization in $\mathbb{R}^2$** (its signed area $\sqrt{3}/4 \notin \mathbb{Q}$ forces the quadratic extension $\mathbb{Q}(\sqrt{3})$), yet **does** have a rational coordinate realization in $\mathbb{R}^3$ ($(1,0,0), (0,1,0), (0,0,1)$ scaled by $1/\sqrt{2}$, or exact rational coordinates $(1,0,0),(0,1,0),(0,0,1)$ for $D_{ij}=2$!)—showing that **minimum dimension $d_{\min}$ and minimum rational dimension $d_{\mathbb{Q}}$ strictly separate**!
3. **Irrational-only incidence & polytope realizations (Perles's configuration):** The classic **9-point, 9-line Perles configuration** (the 2D Gale-diagram core of Perles's irrational 8-dimensional polytope with 12 vertices) is realizable in $\mathbb{P}^2(\mathbb{R})$ over the **quadratic field $\mathbb{Q}(\sqrt{5})$**, yet admits **zero rational realization in $\mathbb{P}^2(\mathbb{Q})$** because its collinearities force the golden-ratio cross-ratio $\phi^2 - \phi - 1 = 0$!
4. **Higher algebraic degree & compass-and-straightedge obstructions (Gauss–Wantzel / cubic extensions):** Regular polygons, Coxeter reflections (`Q85`), and algebraic equilibria (`Q66`) stratify cleanly by exact algebraic extension degree $[\mathbb{Q}(\alpha):\mathbb{Q}]$: the square lives in $\mathbb{Q}$ (degree `1`), the equilateral triangle and regular pentagon live in quadratic extensions $\mathbb{Q}(\sqrt{3}), \mathbb{Q}(\sqrt{5})$ (degree `2`, compass-and-straightedge constructible), while the regular **heptagon** ($\alpha = 2\cos(2\pi/7)$, minimal polynomial $t^3 + t^2 - 2t - 1 = 0$) forces **irreducible degree `3`** (impossible in any tower of quadratic extensions!).

**Core question:** Formalize and prove the exact mathematical theory of **ordered real-algebraic field realizability and algebraic-degree obstructions**—unifying (a) a pure-stdlib **exact ordered real-algebraic number field $\mathbb{Q}(\alpha) \cong \mathbb{Q}[t]/(p(t))$ arithmetic & sign engine** (irreducible minimal polynomial + exact rational Sturm isolating interval, zero floating-point drift!), (b) **exact pivoted $LDL^T$ inertia, spectrahedral primal/dual & facial-reduction certification over $\mathbb{Q}(\alpha)$** (directly closing `Q86` §5's irrational $4\times 4$ LMI wall!), and (c) **exact rational-vs.-algebraic-degree coordinate obstructions** (dimension-dependent rationality $d_{\min} < d_{\mathbb{Q}}$, Perles's $\mathbb{Q}(\sqrt{5})$ non-rationality theorem, and cubic degree-$3$ / tower-of-quadratics impossibility for the regular heptagon)—and build an unforked pure-stdlib engine + isolated `-I` checker + offline interactive algebraic-field realizability explorer across contrasting worlds.

---

## 2. Formal Requirements

1. **Exact Ordered Real-Algebraic Field Arithmetic & Sign Certification ($\mathbb{Q}(\alpha)$, Zero Floats):**
   - Represent an ordered simple real-algebraic field $K = \mathbb{Q}(\alpha) \subset \mathbb{R}$ canonically by:
     - a monic **irreducible** polynomial $p(t) \in \mathbb{Q}[t]$ of degree $m \ge 1$ (certified squarefree AND irreducible over $\mathbb{Q}$, e.g. via rational-root / Kronecker / Eisenstein / exact modular-lifting irreducibility check for small degrees $m \le 6$!), and
     - an exact rational **isolating interval** $[u, v] \subset \mathbb{Q}$ ($u < v$) containing **exactly one** real root $\alpha$ of $p(t)$ (certified via exact Sturm sequence sign-variation count $V(u) - V(v) = 1$ with $p(u)p(v) < 0$!).
   - Represent every element $a \in K$ canonically as a polynomial $a(t) \in \mathbb{Q}[t]$ of degree $< m$, with exact pure-stdlib field operations: `+`, `-`, `*`, exact multiplicative inverse via extended Euclidean algorithm (`gcd(a, p) = 1`), and **exact sign determination** $\operatorname{sign}(a(\alpha)) \in \{-1, 0, +1\}$ (via exact `gcd(a, p)` zero test + adaptive exact rational bisection of $[u, v]$ using Sturm/sign-change refinement until $a(t)$ has no root in $[u', v']$ and constant sign on $[u', v']$—100% exact, zero floating-point approximations!).
   - Prove soundness and termination of exact sign determination for every nonzero $a \in \mathbb{Q}(\alpha)$ (since $p$ is irreducible and $\deg a < \deg p$, $\gcd(a, p) = 1$ implies $a(\alpha) \neq 0$, so bisection separates $\alpha$ from all roots of $a$ in finitely many exact rational steps!).
2. **Exact Pivoted $LDL^T$ Inertia & Spectrahedral Primal–Dual Certification Over $\mathbb{Q}(\alpha)$ (Closing `Q86` §5's Wall):**
   - Lift pivoted $1\times 1$/$2\times 2$ block $LDL^T$ congruence ($P M P^T = L \Delta L^T$) directly from $\mathbb{Q}$ to **arbitrary ordered real-algebraic fields $K = \mathbb{Q}(\alpha)$**, certifying exact PSD/PD/indefinite inertia $(n_+, n_-, n_0)$ over $K$ with zero floating point!
   - **Closure of `Q86` §5's Irrational LMI Wall:**
     - Certify exact primal boundary feasibility of `Q86`'s $4\times 4$ rational pencil $T + x S \succeq 0$ over $\mathbb{Q}(\sqrt{2})$ at $x = \alpha$ ($p(t) = t^2 - 2$, $[1, 2]$), exhibiting exact $LDL^T$ PSD congruence and exact kernel basis over $\mathbb{Q}(\sqrt{2})$;
     - Certify exact strong infeasibility of `Q86`'s 8-parameter rational affine LMI $\langle T, X \rangle = -3, \langle S, X \rangle = -3, X \succeq 0$ via the exact $\mathbb{Q}(\sqrt{2})$ PSD dual $Y = T + \alpha S \succeq 0$ (verifying $Y \succeq 0$ via exact $\mathbb{Q}(\sqrt{2})$ $LDL^T$ and $\langle Y, A(x)\rangle = -3(1 + \alpha) < 0$!), **paired with** the exact proof that no rational PSD witness exists!
   - **Algebraic-Degree Minimality Theorem:** Prove for a given rational LMI or geometric realization what minimal field extension degree $m = [K:\mathbb{Q}]$ is forced, separating rational-witnessable (`m=1`), quadratic-forced (`m=2`, e.g., $\sqrt{2}, \sqrt{3}, \sqrt{5}$), and cubic-forced (`m=3`, e.g., $2\cos(2\pi/7)$ or cubic LMI root!) systems.
3. **Dimension-Dependent Rationality & Metric Embedding Obstructions ($d_{\min}$ vs. $d_{\mathbb{Q}}$):**
   - Prove the exact **Schoenberg Rational-Dimension Separation Theorem**:
     - For squared distances $D_{ij} = 2$ ($i \neq j$, regular triangle of side $\sqrt{2}$), minimal real dimension is $d_{\min} = 2$ (realizable over $\mathbb{Q}(\sqrt{3})$ via exact algebraic coordinates, **impossible** in $\mathbb{Q}^2$ because $4 \cdot \mathrm{Area}^2 = 3$ is non-square in $\mathbb{Q}$!), whereas **rational coordinate dimension is $d_{\mathbb{Q}} = 3$** (exact rational vertices $(1,0,0), (0,1,0), (0,0,1) \in \mathbb{Q}^3$)!
     - For unit equilateral triangle $D_{ij} = 1$, prove exact realizability in $\mathbb{Q}(\sqrt{3})^2$ vs. rational realizability in $\mathbb{Q}^4$ (via $1 = (\tfrac{1}{2})^2 + (\tfrac{1}{2})^2 + (\tfrac{1}{2})^2 + (\tfrac{1}{2})^2$, contrasting $\mathbb{Q}^3$ where $2$ vs. $1$ depends on Legendre's three-square / Gram-congruence invariant!).
4. **Irrational-Only Configurations & Constructibility Obstructions (Perles $\mathbb{Q}(\sqrt{5})$ & Heptagon Degree `3`):**
   - **Perles's 9-Point Configuration Theorem:** Provide an exact $\mathbb{Q}(\sqrt{5})$ projective coordinate realization ($p(t) = t^2 - t - 1$, $[1, 2]$) verifying every collinear triple ($\det = 0$ identically in $\mathbb{Q}(\phi)$!) and every non-collinear triple ($\det \neq 0$ in $\mathbb{Q}(\phi)$!), PLUS an explicit algebraic derivation proving that **every** realization of Perles's configuration in $\mathbb{P}^2(K)$ forces a root of $t^2 - t - 1 = 0$ in $K$—hence **zero realization exists in $\mathbb{P}^2(\mathbb{Q})$**!
   - **Gauss–Wantzel / Cubic-Degree Obstruction:** Realize the regular **heptagon** (and its exact reflection/metric relations) inside the cubic field $\mathbb{Q}(\alpha)$ ($p(t) = t^3 + t^2 - 2t - 1 = 0$, $\alpha = 2\cos(2\pi/7) \in [1, 2]$), proving $p(t)$ is irreducible over $\mathbb{Q}$ (no rational roots by Rational Root Theorem, degree 3) and therefore $3 \nmid 2^k$ makes the regular heptagon **impossible** over $\mathbb{Q}$ or *any* iterated quadratic (compass-and-straightedge) extension!
5. **Honest Scope & Complexity Boundaries:**
   - Explicitly scope exact algebraic certification to declared simple extensions $\mathbb{Q}(\alpha)$ (with exact irreducibility/Sturm checks) rather than claiming an automated arbitrary-degree multivariate real-algebraic quantifier solver or general Galois-group decomposition for arbitrary degree $m$. Note explicitly that a primitive element $\gamma$ merges two extensions $\mathbb{Q}(\alpha, \beta) = \mathbb{Q}(\gamma)$, while degree multiplication $[\mathbb{Q}(\alpha,\beta):\mathbb{Q}]$ can grow exponentially when combining independent radicals.

---

## 3. Required Worlds, Controls & Blind Holdout

1. **World 1 — Irrational Spectrahedra & Conic Duality Lab (Closing `Q86` §5):**
   - Exact $\mathbb{Q}(\sqrt{2})$ primal boundary witness AND $\mathbb{Q}(\sqrt{2})$ strong-infeasibility PSD dual witness for `Q86` §5's $4\times 4$ rational pair $(T, S)$ (both verified via exact pivoted $LDL^T$ over $\mathbb{Q}(\sqrt{2})$!), contrasted with a rational-witnessable LMI (`m=1`) and a cubic-root LMI/quadratic-form threshold (`m=3`, e.g. $t^3 - 2 = 0$ or $t^3 + t^2 - 2t - 1 = 0$).
2. **World 2 — Dimension-Dependent Rationality Lab ($d_{\min}$ vs. $d_{\mathbb{Q}}$):**
   - Exact comparison across: (a) 3-4-5 right triangle ($d_{\min} = d_{\mathbb{Q}} = 2$, $m=1$), (b) equilateral triangle $D_{ij}=2$ ($d_{\min} = 2$ over $\mathbb{Q}(\sqrt{3})$ vs. $d_{\mathbb{Q}} = 3$ in $\mathbb{Q}^3$), (c) unit equilateral triangle $D_{ij}=1$ ($d_{\min}=2$ over $\mathbb{Q}(\sqrt{3})$ vs. rational embedding in $\mathbb{Q}^4$), and (d) regular tetrahedron $D_{ij}=2$ ($d_{\min}=d_{\mathbb{Q}}=3$ via alternating cube vertices $(0,0,0),(1,1,0),(1,0,1),(0,1,1)$!).
3. **World 3 — Perles's $\mathbb{Q}(\sqrt{5})$ Configuration & Regular Heptagon Cubic Obstruction:**
   - Exact $\mathbb{Q}(\phi)$ realization & non-rationality proof of Perles's 9-point projective configuration, paired with the regular pentagon ($\mathbb{Q}(\sqrt{5})$, degree `2`) vs. the regular heptagon ($t^3 + t^2 - 2t - 1$, degree `3`, proving non-constructibility in any quadratic tower).
4. **Blind Post-Freeze World 4 (Mandatory Holdout):**
   - Freeze all synthesizer, checker, proof, and schema files via a SHA-256 manifest *before* selecting or inspecting World 4.
   - Select an unseen nontrivial algebraic-field realizability instance (combining a fresh irrational-forced rational LMI or metric realization over a fresh quadratic or cubic minimal polynomial—e.g. $\sqrt{7}$, $\sqrt{11}$, or $t^3 - 3t - 1 = 0$—verified via exact $\mathbb{Q}(\alpha)$ $LDL^T$ and exact irreducibility/Sturm isolation) and run the frozen pipeline unmodified on attempt 1.

---

## 4. Deliverables & Completion Condition

Submit a single self-contained `.zip` archive in `docs/research/responses/pending/` containing:
1. **`PROOFS.md` & `Q93-resolution.md`:** Complete, self-contained mathematical proofs of exact $\mathbb{Q}(\alpha)$ arithmetic/sign termination, pivoted $LDL^T$ inertia over ordered fields, `Q86` §5's $\mathbb{Q}(\sqrt{2})$ LMI closure, $d_{\min}$ vs. $d_{\mathbb{Q}}$ separation, Perles's non-rationality theorem, and degree-$3$ heptagon non-constructibility, plus explicit refutations/corrections of any overstrong clause in this prompt.
2. **Pure-stdlib Python 3.12 engine + isolated `-I checker.py` (`0` sibling imports, `0` floats, `0` `assert`s, `0` hardcoded world names):**
   - Independently verifies minimal-polynomial irreducibility, Sturm root isolation, exact $\mathbb{Q}(\alpha)$ sign evaluations, exact pivoted $LDL^T$ over $\mathbb{Q}(\alpha)$, LMI primal/dual certificates, EDM coordinate norms, projective incidence determinants ($\det = 0$ vs. $\det \neq 0$), and degree-obstruction certificates (rejecting reducible polynomials, ambiguous intervals, floats, duplicate keys, and forged signs/inertias).
   - Dedicated forgery suite + unit tests + deterministic clean-room replay script (`run_all.py`).
3. **Offline single-file interactive HTML/SVG explorer (`0` external non-SVG URLs) + Node.js exact `BigInt` polynomial/field agreement tests:**
   - Lets a user inspect exact $\mathbb{Q}(\alpha)$ elements as polynomials in $\alpha$ alongside dynamically refined exact rational Sturm brackets, toggle rational vs. algebraic-extension realizations (e.g., equilateral 2D $\mathbb{Q}(\sqrt{3})$ vs. 3D $\mathbb{Q}^3$; Perles's 9-point $\mathbb{Q}(\sqrt{5})$ configuration; heptagon degree-3 tower obstruction), and inspect exact $\mathbb{Q}(\sqrt{2})$ $LDL^T$ certificates for `Q86`'s irrational LMI.
4. **Freeze manifest & blind World 4 receipt** proving zero post-freeze code edits.
