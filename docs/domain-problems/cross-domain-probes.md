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
- **Toolkit status:** [`tools/substrate_synthesizer`](../../tools/substrate_synthesizer/README.md) derives the CRT product grid vs. unique ideal quotient directly from opaque $(+, \times)$ tables, emits universal native law-absorption ledgers with countercodes (disqualifying post-hoc sign rails), and evaluates 11 parallel spatial metrics across three unweighted Pareto fronts.

---

## Probe 2 · Discrete Topology: The 4-Point Finite Circle

**Raw specification.** The minimal open neighborhoods of four points are $U_a=\{a\}$, $U_b=\{b\}$, $U_c=\{a,b,c\}$ and $U_d=\{a,b,d\}$. Taking their unions gives exactly seven opens: $\varnothing$, $\{a\}$, $\{b\}$, $\{a,b\}$, $\{a,b,c\}$, $\{a,b,d\}$ and the whole space. Both the matrix and the order diagram can be derived from the same point–open incidence table.

- **Structure.** Order the points by $x\leq y$ when $x$ belongs to every open neighborhood of $y$. This convention makes opens downward closed. The strict relations are $a<c$, $a<d$, $b<c$, $b<d$. The order complex has four vertices and four edges forming a cycle. It realizes a circle.
- **Law absorption.** In a matrix, checking a point against a *named* open is one cell lookup. In the four-node Hasse diagram, the reader can construct an open by selecting points and taking everything below them. An arbitrary selection of points alone can still fail to be open. A map between finite spaces is continuous precisely when it preserves the neighborhood order.
- **Change the subject.** Remove one of the four strict relations and equip the points with the topology of downward-closed sets for that order. The order complex becomes a path. Its endpoints can be removed successively by beat-point reductions, leaving one point. This edit changes the space and its mathematical properties.
- **Compare the views.** The incidence matrix has $4\times7=28$ cells. The Hasse diagram uses four vertices and four covers, and allows the reader to test continuity of a proposed map by checking the four covers. Direct lookup of a named open requires keeping its name and membership information. Operation counts depend on which of these tasks the reader must perform. [Order and incidence constructions](../../tools/substrate_synthesizer/README.md)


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
- **Toolkit status:** [`continuous_proofs`](../../tools/engines/README.md#use-a-construction-specialized-to-a-particular-subject) supplies a verified symbolic/interval synthesizer, isolated checker, and offline interactive view that automatically certifies the $7 \times 7$ Venn negative-area obstruction (XOR $= -1$ vs. Copy $= +1$), proves universal strong subadditivity via the chord-distance bound $I(X;Y \mid Z) = D_2(P\|Q) \ge \frac{1}{\ln 2}\sum(\sqrt{p_{xyz}}-\sqrt{Q_{xyz}})^2 \ge 0$ with division-free Markov equality $p_{xyz}p_z = p_{xz}p_{yz}$, pairs the simplex slice with $(I(X;Y), I(X;Y \mid Z)) \in [0,1]^2$, and brackets the XOR–Copy zero to width $2^{-28}$.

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
- **Toolkit status:** The law-absorption, spatial-quality, and continuous-proof engines prove the exact conservation criterion $dH(X)=0$ and damped-oscillator obstruction, formalize manipulative invariants and singularity strata, and automatically derive the shared-axis quartic energy/phase portrait, 5 exact energy regimes, damping focus-to-node transition ($\gamma = \sqrt{8}$), and verified stable-manifold enclosure band $-\kappa q \le p(q) \le -cq$.

---

## What transfers between these probes?

| Probe | What can be derived or checked | What the next designer must supply |
| --- | --- | --- |
| Rings on four and six elements | Operation-compatible quotients reveal the product decomposition in one ring and the nontrivial ideal in the other. | Which operation the learner should explain. A compact display for repeated addition can make multiplication costly to inspect. |
| Four-point finite circle | Point–open incidence determines a neighborhood order. Its covers suffice for checking monotonicity. | Which names must survive. A reader checking membership in a named open may want a different view from a reader constructing continuous maps. |
| Entropy of three binary variables | The XOR distribution disproves the proposed nonnegative-area interpretation. Conditional mutual information has a different exact nonnegativity certificate. | An interpretation of each visible region or distance that remains valid as the distribution changes, including zero-probability cases. |
| Conservative and damped dynamics | The derivative of energy along the flow decides whether an energy contour can contain an entire trajectory. | Whether the task needs the locus, direction or elapsed time. A conservation figure alone can represent the first while losing the other two. |

Each probe separates a general construction from a design choice. To establish transfer, apply the same construction and checker to another formal input and record which choices the new application still requires. [Conceptual framework](../framework.md) · [Candidate test domains](TestDomains.md) · [Research priorities](../research/README.md)
