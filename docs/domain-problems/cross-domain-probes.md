# Cross-Domain Probes: Testing the Four Viewpoints Across Four Worlds

To test the [conceptual framework](../framework.md) without getting trapped in any single domain, we apply its four viewpoints—**Structural**, **Ambient Geometric (Law Absorption)**, **Dynamic / Manipulative**, and **Perceptual / Epistemic Quality**—side by side to four compact, radically different mathematical subjects:

1. **Discrete algebra:** small commutative rings ($\mathbb{Z}/6\mathbb{Z}$ vs. $\mathbb{Z}/4\mathbb{Z}$)
2. **Discrete topology:** the 4-point finite circle
3. **Continuous probability / information geometry:** three binary random variables on $\Delta_7$
4. **Continuous dynamics:** a 1-DOF conservative vs. damped oscillator $H(q,p) = \tfrac{1}{2}p^2 + V(q)$

Each probe is deliberately brief. Its job is to test what the current toolkit derives automatically, where law absorption does real work, and where manual invention is still forced.

---

## Probe 1 · Discrete Algebra: $\mathbb{Z}/6\mathbb{Z}$ vs. $\mathbb{Z}/4\mathbb{Z}$

**Raw specification.** Two finite carriers of sizes 6 and 4, each with two binary operation tables $(+, \times)$. No ring terminology, no prime factorization, no clock layout is supplied.

- **Structural viewpoint:**
  - *What the toolkit derives today:* Running [`tools/structure_discovery.py`](../../tools/structure_discovery.py) (`congruence` and `symmetries` on [`z4_ring.json`](../../tools/examples/z4_ring.json) and [`z6_ring.json`](../../tools/examples/z6_ring.json)) confirms that both rings have trivial automorphism groups (0 and 1 are fixed by the operations), that `[[0, 2], [1, 3]]` is an operation-compatible congruence (ideal) of $\mathbb{Z}/4\mathbb{Z}$, whereas the non-unit/unit split `[[0, 2, 3, 4], [1, 5]]` of $\mathbb{Z}/6\mathbb{Z}$ is *not* a congruence and refines immediately to singletons; its two proper congruences (mod 2 and mod 3) intersect trivially and give an independent product factorization $\mathbb{Z}/6\mathbb{Z} \cong \mathbb{Z}/2\mathbb{Z} \times \mathbb{Z}/3\mathbb{Z}$, while $\mathbb{Z}/4\mathbb{Z}$ has a single proper ideal $(2)$ with $2 \cdot 2 = 0$ (nilpotent) and cannot factor.
- **Ambient geometric viewpoint (law absorption):**
  - A **single clock circle** absorbs modular *addition* (rotational symmetry) while completely hiding multiplication, zero divisors, and the Chinese Remainder split.
  - A **$2 \times 3$ product grid** for $\mathbb{Z}/6\mathbb{Z}$ absorbs *both* addition and multiplication componentwise: a zero divisor is immediately visible as any nonzero cell on either coordinate axis `(0, *)` or `(*, 0)`, and the CRT isomorphism becomes a geometric tautology rather than a theorem to check.
  - For $\mathbb{Z}/4\mathbb{Z}$, no nontrivial product grid exists. Instead, a **two-fiber quotient view** over $\mathbb{Z}/2\mathbb{Z}$ (even fiber $\{0, 2\}$, odd fiber $\{1, 3\}$) absorbs the ideal structure and exposes the nilpotent collapse $2 \cdot 2 = 0$ (the entire even fiber squares to the origin).
- **Dynamic & perceptual comparison:**
  - Multiplication by a unit permutes cells rigidly (bijective motion); multiplication by a zero divisor collapses an entire row/column or fiber onto one line. A Cayley table preserves all entries with zero crossings, yet hides both the CRT decomposition and the geometric difference between $\mathbb{Z}/6\mathbb{Z}$'s axis zero divisors and $\mathbb{Z}/4\mathbb{Z}$'s nilpotent ideal.
- **Toolkit status:** [tools/substrate_synthesizer](../../tools/substrate_synthesizer/README.md) ([Q55](../../archive/docs/research/addressed/Q55.md)) now derives the CRT product grid vs. unique ideal quotient directly from opaque $(+, \times)$ tables, emits universal native law-absorption ledgers with countercodes (disqualifying post-hoc sign rails), and evaluates 11 parallel spatial metrics across three unweighted Pareto fronts alongside [Q56](../../archive/docs/research/addressed/Q56.md) and [Q58](../../archive/docs/research/addressed/Q58.md).

---

## Probe 2 · Discrete Topology: The 4-Point Finite Circle

**Raw specification.** Four points $P = \{a, b, c, d\}$ and a family $O$ of subsets closed under union and intersection (specifically, the minimal open sets $U_a = \{a\}$, $U_b = \{b\}$, $U_c = \{a, b, c\}$, $U_d = \{a, b, d\}$, generating 9 open sets), supplied purely as a binary incidence relation `in(p, U)`.

- **Structural viewpoint:**
  - *What the toolkit derives today:* Feeding the open-set incidence table to [`tools/structure_discovery.py concepts`](../../tools/structure_discovery.py) computes the formal concept lattice directly from raw incidence without knowing anything about topology. Restricting to point-generated concepts recovers the **Alexandrov specialization preorder** ($a, b \le c$ and $a, b \le d$)—a 4-element crown poset whose order complex is homeomorphic to the circle $S^1$ (with $\pi_1 \cong \mathbb{Z}$!).
- **Ambient geometric viewpoint (law absorption):**
  - **Venn-blob drawings** of the 9 open sets are visually congested, obscure continuity, and falsely invite metric/Hausdorff intuition (open neighborhoods look like disjoint disks even though $a$ lies in every neighborhood of $c$ and $d$).
  - The **specialization Hasse diagram** (a 4-node crown: $a, b$ on the bottom, $c, d$ on the top, four edges) absorbs *all* open-set axioms automatically: every open set is simply a downward-closed set, every closed set is an upward-closed set, and **a map is continuous if and only if it is order-preserving**! Illegal non-open subsets and non-continuous maps become visibly transparent.
- **Dynamic & perceptual comparison:**
  - Adding a "beat point" (a point with a unique immediate cover/predecessor) vs. deleting a point in the crown shows homotopy visually: the 4-point crown has *no* beat points (so it is a minimal finite model of $S^1$), whereas deleting one edge immediately creates beat points that collapse the entire space to a single point (contractible!).
  - Comparing **incidence matrix** (4×9 = 36 cells, zero crossings, hides order and continuity) vs. **specialization Hasse crown** (4 nodes, 4 edges, zero crossings, absorbs all 9 open sets and continuity) exposes a dramatic **parallel spatial vs. sequential lookup** inversion: in the Hasse crown, continuity and closure are parallel visual containment checks.
- **Toolkit status:** [tools/substrate_synthesizer](../../tools/substrate_synthesizer/README.md) ([Q55](../../archive/docs/research/addressed/Q55.md)) derives `order_hasse` and `order_regions` carriers alongside raw incidence baselines, certifies law absorption natively, and scores parallel containment/crossing/symmetry metrics directly against sequential probe costs ([Q56](../../archive/docs/research/addressed/Q56.md), [Q58](../../archive/docs/research/addressed/Q58.md)).

---

## Probe 3 · Continuous Information Geometry: Three Binary Random Variables

**Raw specification.** Joint probability distributions $p \in \Delta_7 \subset \mathbb{R}^8_{\ge 0}$ ($\sum p_{xyz} = 1$) on $\{0,1\}^3$, with marginal projections, conditional independence, Shannon entropies $H(X), H(Y), H(Z), H(X,Y), \dots$, and interaction information $I(X;Y;Z) = I(X;Y) - I(X;Y\mid Z)$.

- **Structural viewpoint:**
  - Three benchmark distributions separate the core phenomena on the exact same marginal profile (each variable uniform on $\{0,1\}$, $H = 1$ bit):
    1. **Independence:** $p_{xyz} = 1/8$ (total entropy 3 bits; all mutual informations 0).
    2. **Redundancy (Copy):** $X = Y = Z$ ($p_{000} = p_{111} = 1/2$; total entropy 1 bit; $I(X;Y;Z) = +1$).
    3. **Synergy (XOR):** $Z = X \oplus Y$ ($p_{000}=p_{011}=p_{101}=p_{110}=1/4$; total entropy 2 bits; every *pair* is independent yet the triple is deterministic, so $I(X;Y;Z) = -1$).
- **Ambient geometric viewpoint (why conventional visuals fail):**
  - Textbook **3-circle Venn / I-diagrams** attempt to use planar *area* (a nonnegative measure) to represent signed information atoms. Because XOR synergy has $I(X;Y;Z) = -1 < 0$, the central overlap region receives a **negative number inside a positive area**. The substrate's ambient law (nonnegativity of area) directly *contradicts* the mathematics—an objective substrate-mismatch obstruction!
  - By contrast, the **probability simplex $\Delta_7$** (and its projection to the **Shannon entropy cone** $\Gamma_3^* \subset \mathbb{R}^7_{\ge 0}$ bounded by elemental polymatroid inequalities $H(A \mid B) \ge 0$ and $I(A;B \mid C) \ge 0$) absorbs nonnegativity and convexity of mixtures automatically, while the **marginal fiber** (fixing pairwise marginals at uniform) is a 1-parameter line segment inside $\Delta_7$ interpolating continuously between XOR ($Z = X \oplus Y$), Independence ($p = 1/8$), and XNOR ($Z = 1 \oplus X \oplus Y$)!
- **Dynamic & perceptual comparison:**
  - Dragging a point along that fixed-marginal fiber inside $\Delta_7$ makes a startling mathematical fact directly tangible: **every pairwise view stays frozen (uniform independent pairs) while the joint distribution moves continuously from pure synergy to pure independence**, proving visually why pairwise projections cannot capture global structure (mirroring the discrete parity witness in [instance-views.md](instance-views.md#when-several-links-need-the-same-witness), now in a continuum!).
- **Toolkit status:** [Q57](../../archive/docs/research/addressed/Q57.md) supplies a verified symbolic/interval synthesizer, isolated checker, and offline interactive view that automatically certifies the $7 \times 7$ Venn negative-area obstruction (XOR $= -1$ vs. Copy $= +1$), proves universal strong subadditivity via the chord-distance bound $I(X;Y \mid Z) = D_2(P\|Q) \ge \frac{1}{\ln 2}\sum(\sqrt{p_{xyz}}-\sqrt{Q_{xyz}})^2 \ge 0$ with division-free Markov equality $p_{xyz}p_z = p_{xz}p_{yz}$, pairs the simplex slice with $(I(X;Y), I(X;Y \mid Z)) \in [0,1]^2$, and brackets the XOR–Copy zero to width $2^{-28}$.

---

## Probe 4 · Continuous Dynamics: 1-DOF Conservative vs. Damped System

**Raw specification.** State $(q, p) \in \mathbb{R}^2$ (or $S^1 \times \mathbb{R}$) evolving under $\dot{q} = p$, $\dot{p} = -V'(q) - \gamma p$, with energy $H(q,p) = \tfrac{1}{2}p^2 + V(q)$ (for example, a double-well polynomial $V(q) = \tfrac{1}{4}q^4 - \tfrac{1}{2}q^2$ or periodic $V(q) = 1 - \cos q$).

- **Structural viewpoint:**
  - Distinct object kinds emerge directly from the equations: instantaneous **configuration** $q$, full **phase state** $(q, p)$, **energy level** $E = H(q,p)$, **equilibria** ($p = 0, V'(q) = 0$), and **trajectories** (integral curves). When $\gamma = 0$, $dH/dt = 0$ supplies an exact first integral; when $\gamma > 0$, $dH/dt = -\gamma p^2 \le 0$ turns $H$ into a strict Lyapunov function.
- **Ambient geometric viewpoint (law absorption):**
  - When $\gamma = 0$, plotting the **energy landscape** $y = V(q)$ directly above the **phase portrait** $(q, p)$ (sharing the horizontal $q$-axis!) absorbs the entire qualitative dynamics into geometry:
    - A horizontal energy line $y = E$ immediately slices out the forbidden region ($V(q) > E$ is physically unreachable—illegal states visually excluded!), turning points ($V(q) = E \iff p = 0$), and connected wells.
    - Every phase trajectory is literally a **level curve** $p = \pm\sqrt{2(E - V(q))}$ directly beneath the corresponding energy slice—so conservation of energy is *absorbed by staying on one contour*, local minima of $V$ become centers (closed loops), and local maxima of $V$ become saddles whose **separatrices** partition the plane into qualitatively distinct oscillation vs. circulation/escape regimes!
  - Turn on damping ($\gamma > 0$), and watch what breaks: level curves are no longer invariant trajectories; trajectories strictly cross contours inward toward the minima of $V$, and saddles lose their homoclinic/heteroclinic loops. That contrast demonstrates precisely *which* visual inference depended on conservation ($dH/dt = 0$).
- **Dynamic & perceptual comparison:**
  - Dragging the energy level $E$ upward across a local maximum of $V$ lets the learner *feel* the topological bifurcation (two separate closed loops merging into one through a figure-eight separatrix) as a single continuous gesture, while dragging $(q, p)$ in the phase pane simultaneously moves the point in configuration space and the energy bar on $V(q)$.
- **Toolkit status:** [Q56](../../archive/docs/research/addressed/Q56.md) proves the exact conservation criterion $dH(X)=0$ and damped-oscillator obstruction, [Q58](../../archive/docs/research/addressed/Q58.md) formalizes manipulative invariants and singularity strata, and [Q57](../../archive/docs/research/addressed/Q57.md) automatically derives the shared-axis quartic energy/phase portrait, 5 exact energy regimes, damping focus-to-node transition ($\gamma = \sqrt{8}$), and verified stable-manifold enclosure band $-\kappa q \le p(q) \le -cq$—while honestly flagging the next boundary on non-Hamiltonian Hopf limit cycles.

---

## Diagnostic Summary Across All Four Worlds

| Probe | What current verified tools & proved theory supply | Next-wave boundary exposed | Active request |
| --- | --- | --- | --- |
| **$\mathbb{Z}/6\mathbb{Z}$ vs. $\mathbb{Z}/4\mathbb{Z}$** | Uniform/compositional synthesis ([Q55](../../archive/docs/research/addressed/Q55.md), [Q59](../../archive/docs/research/addressed/Q59.md)), forward/inverse absorption ([Q56](../../archive/docs/research/addressed/Q56.md), [Q67](../../archive/docs/research/addressed/Q67.md)), quality ([Q58](../../archive/docs/research/addressed/Q58.md)), parametric zooming ([Q68](../../archive/docs/research/addressed/Q68.md)), `D2`/lenses/conditioning ([Q69](../../archive/docs/research/addressed/Q69.md), [Q71](../../archive/docs/research/addressed/Q71.md), [Q73](../../archive/docs/research/addressed/Q73.md), [Q75](../../archive/docs/research/addressed/Q75.md)), algorithms & exact sequences ([Q76](../../archive/docs/research/addressed/Q76.md), [Q77](../../archive/docs/research/addressed/Q77.md)), 2-cat isotopy & 3-cochains ([Q79](../../archive/docs/research/addressed/Q79.md)), and heterogeneous gluing ([Q81](../../archive/docs/research/addressed/Q81.md)). | Universal doctrine-level synthesis uniting all 28 pillars; Coxeter/Weyl reflection chambers & Chevalley–Shephard–Todd syzygy quotients. | [Q83](../research/open/Q83-request-01.md) · [Q85](../research/open/Q85-request-01.md) |
| **4-point finite circle** | Hasse/region & Alexandrov duality ([Q55](../../archive/docs/research/addressed/Q55.md), [Q64](../../archive/docs/research/addressed/Q64.md)), inverse order thresholds ([Q67](../../archive/docs/research/addressed/Q67.md)), zooming & live dragging ([Q61](../../archive/docs/research/addressed/Q61.md), [Q68](../../archive/docs/research/addressed/Q68.md)), `D2`/lenses/conditioning ([Q69](../../archive/docs/research/addressed/Q69.md), [Q73](../../archive/docs/research/addressed/Q73.md), [Q75](../../archive/docs/research/addressed/Q75.md)), Galois adjunctions ([Q77](../../archive/docs/research/addressed/Q77.md)), multi-chart holonomy gluing ([Q81](../../archive/docs/research/addressed/Q81.md)), and simplicial homology/torsion/persistence ([Q82](../../archive/docs/research/addressed/Q82.md)). | Universal descent-obstruction theory; discrete Gauss–Bonnet curvature & parallel-transport holonomy on curved surfaces. | [Q83](../research/open/Q83-request-01.md) · [Q84](../research/open/Q84-request-01.md) |
| **3-variable info theory** | Venn obstruction, SSA, $\Delta_7$ fibers ([Q57](../../archive/docs/research/addressed/Q57.md), [Q60](../../archive/docs/research/addressed/Q60.md)), inverse submodular-base ([Q67](../../archive/docs/research/addressed/Q67.md)), SONC/counterexamples/hybrid `D2`/conditioning ([Q70](../../archive/docs/research/addressed/Q70.md), [Q72](../../archive/docs/research/addressed/Q72.md), [Q74](../../archive/docs/research/addressed/Q74.md), [Q75](../../archive/docs/research/addressed/Q75.md)), conditioning mosaics, Kantorovich OT & martingale trees ([Q78](../../archive/docs/research/addressed/Q78.md)), seam gluing ([Q81](../../archive/docs/research/addressed/Q81.md)), and persistent filtrations ([Q82](../../archive/docs/research/addressed/Q82.md)). | Universal primal–dual witness duality & compact-metric Pareto tradeoffs across doctrines. | [Q83](../research/open/Q83-request-01.md) |
| **1-DOF conservative vs. damped dynamics** | Level-set conservation, leaf-relation quotients & Möbius holonomy ([Q56](../../archive/docs/research/addressed/Q56.md), [Q67](../../archive/docs/research/addressed/Q67.md)), quartic + Hopf + Lotka–Volterra ([Q57](../../archive/docs/research/addressed/Q57.md), [Q60](../../archive/docs/research/addressed/Q60.md)), live/`D2`/preconditioning ([Q61](../../archive/docs/research/addressed/Q61.md), [Q69](../../archive/docs/research/addressed/Q69.md), [Q72](../../archive/docs/research/addressed/Q72.md), [Q75](../../archive/docs/research/addressed/Q75.md)), algorithm geometry ([Q76](../../archive/docs/research/addressed/Q76.md)), and linked SVD/Jordan/Kippenhahn $W(A)$/exact $\varepsilon$-pseudospectra & EP monodromy ([Q80](../../archive/docs/research/addressed/Q80.md)). | Symplectic 2D area-preserving vs. dissipative flows & 4D $\mathrm{SL}(4,\mathbb{Q})\setminus\mathrm{Sp}(4,\mathbb{Q})$ separation; curved parallel transport. | [Q84](../research/open/Q84-request-01.md) · [Q83](../research/open/Q83-request-01.md) |

All four probes now have verified implementations across all **28 closed pillars (`Q55`–`Q82`, integrated in `tools/dm.py`)**, focusing the active Tier-1 frontier on the flagship **Universal Theory of Diagrammatic Realizability (`Q83`)**, curved metric & symplectic realizability (`Q84`), and Coxeter/Weyl reflection & representation-theoretic realizability (`Q85`).

[Conceptual framework](../framework.md) · [Twelve candidate test domains](TestDomains.md) · [Open research frontier](../research/README.md)
