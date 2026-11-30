# Q57-request-01 · Derive complementary continuous geometric views and visual proofs directly from continuous equations

Construct a domain-general mathematical derivation mechanism, executable synthesizer, and standalone symbolic checker that take **explicit continuous mathematical specifications** (rational, algebraic, entropic/logarithmic, or trigonometric equations, inequalities, symmetries, constraints, or conserved quantities on continuous domains) and automatically derive **complementary geometric views**, **invariant and singularity decompositions**, and **independently checkable visual proofs or geometric obstructions**—validated across three genuinely contrasting continuous mathematical worlds plus a blind post-freeze fourth continuous system.

## Context and what finite-table tools leave open

The programme's existing executable synthesis tools ([structure_discovery.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/tools/structure_discovery.py), [refinement_diagrams](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/tools/refinement_diagrams/README.md)) operate primarily on finite tables. Even the quadratic branch of [Q54](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q54.md) reduces a rational symmetric matrix to a 1D signed rank rail of precomputed congruence pivots rather than deriving continuous geometric loci, regime partitions, or linked spatial views. Meanwhile, [visual-proofs.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/visual-proofs.md) illustrates by hand how input-exchange symmetry transforms AM–GM ($h = \sqrt{ab} \le (a+b)/2$) into a semicircle and RMS into a hyperbola, and how changing the algebraic coefficients flips the conic and the inequality—yet no reusable continuous synthesizer derives such figures, identifies when a candidate continuous geometry fails (as 3-circle Venn diagrams fail for multivariate information), or links multiple continuous views of a dynamical system directly from its equations.

Q57 breaks out of finite-table entrenchment without fixating on any single continuous application domain.

## Uniform continuous specification input

Define **one** documented declarative symbolic specification format (e.g., JSON/YAML AST or algebraic expression schema) with no per-problem hardcoded visual template tag:

- **Continuous state and parameter spaces:** named real variables, explicit domain constraints (intervals, positivity cones, simplices $\Delta_k$, smooth manifolds or products with boundary), and symbolic parameters.
- **Mathematical relations:** named equations, inequalities, smooth/algebraic/entropic/trigonometric functionals, conservation laws, or planar/low-dimensional ODE vector fields $\dot{x} = F(x; \mu)$.
- **Task declaration:** chosen from a small formal task grammar:
  1. *Prove or refute a universal inequality* on the legal domain, deriving the exact equality locus and any domain/sign-reversal boundary;
  2. *Diagnose an obstruction in a candidate geometric substrate* (e.g., nonnegative region-measure realization) and derive a valid nonnegative/faithful continuous geometric view;
  3. *Derive synchronized complementary views and regime/singularity decompositions* (equilibria, critical levels, turning points, separatrices) and certify how a named perturbation breaks an ambient geometric invariant.

## Required controls spanning three contrasting continuous worlds

All three controls below must be processed by the **same shared derivation mechanism** (not three disconnected scripts):

1. **World 1 — Symmetry-reduced continuous inequalities.**
   Encode parameterized algebraic/mean inequalities on $a, b > 0$ generalizing the AM–GM semicircle ($h^2 = ab$) and RMS hyperbola ($h^2 = (a^2 + b^2)/2$), including the two-parameter family
   $$h^2 = \alpha(a^2 + b^2) + \beta ab \quad (\alpha, \beta \in \mathbb{Q})$$
   and at least one genuinely distinct extension (such as a weighted/asymmetric two-variable mean where exact exchange symmetry breaks, or a three-variable symmetric slice). Directly from the equations, the synthesizer must:
   - Detect linear/exchange/scaling symmetries (or certify their absence in the asymmetric variant) and derive symmetry-adapted coordinates (e.g., $m = (a+b)/2$, $d = (a-b)/2$ as eigendirections of variable exchange),
   - Derive the exact reduced conic/level locus, open/excluded boundary endpoints, exact equality locus ($d = 0$ or shifted locus), and the parameter boundary in $(\alpha, \beta)$ where the conic switches type (ellipse/circle vs. parabola vs. hyperbola) or where the inequality reverses/fails, and
   - Emit an inspectable geometric visual proof (SVG/HTML) whose geometric reading (e.g., vertical coordinate bounded above/below by radius/vertex) is certified across the entire legal domain.

2. **World 2 — Probability and information geometry on a simplex.**
   Encode three binary random variables $(X, Y, Z)$ via their joint distribution $p \in \Delta_7$ (together with explicit 1D/2D continuous slices interpolating between canonical corners: XOR synergy $Z = X \oplus Y$ with independent uniform $X, Y$; Copy redundancy $X = Y = Z$; AND; and independent uniform bits), along with the symbolic Shannon entropy, mutual information, and interaction information functionals $H, I(X;Y), I(X;Y \mid Z), I(X;Y;Z) = I(X;Y) - I(X;Y \mid Z)$. Directly from these definitions, the synthesizer must:
   - **Diagnose a substrate obstruction:** formally certify why 3-circle area-proportional Venn / I-diagrams fail as a nonnegative geometric substrate for three variables, producing an explicit witness on the XOR distribution where $I(X;Y;Z) = -1 < 0$ versus Copy redundancy where $I(X;Y;Z) = +1 > 0$, proving no nonnegative measure on the 7 nonempty Venn atoms matches all Shannon subset entropies ([Yeung 2008](https://doi.org/10.1007/978-0-387-79234-7));
   - **Derive a valid nonnegative geometric representation:** synthesize complementary continuous views—such as a marginal/simplex slice view linked to a nonnegative redundancy–synergy decomposition or submodular entropy-cone face view (cf. [Williams and Beer 2010](https://arxiv.org/abs/1004.2515))—exposing marginals, pairwise independence ($I(X;Y) = 0$ on XOR despite full 3-way dependence), and the positive/negative interaction regimes without depicting negative areas; and
   - **Prove a nontrivial information inequality geometrically:** derive and certify at least one universal inequality on the family (such as strong subadditivity / conditional mutual information nonnegativity $I(X;Y \mid Z) \ge 0$ or concavity/convexity of entropy/divergence along a simplex slice) together with its exact equality locus (Markov chain / conditional independence surface).

3. **World 3 — Conservative vs. non-conservative planar dynamical systems.**
   Encode a 1-DOF algebraic or trigonometric Hamiltonian system $H(q,p) = \frac{1}{2}p^2 + V(q)$ with nontrivial multi-regime topology—such as the double-well quartic $V(q) = \frac{1}{4}q^4 - \frac{1}{2}q^2$ or the pendulum $V(q) = 1 - \cos q$—together with its damped perturbation $\dot{q} = p,\; \dot{p} = -V'(q) - \gamma p$ ($\gamma > 0$) ([Arnold 1989](https://doi.org/10.1007/978-1-4757-2063-1)). Directly from the symbolic equations, the synthesizer must:
   - Derive **synchronized complementary views**: configuration space ($q$), potential-energy landscape ($q \mapsto V(q)$ with critical energy slices), and phase portrait ($(q,p)$ level sets / trajectories), aligned on their shared $q$-axis so turning points $V(q) = E$ align vertically with $p = 0$ phase intersections;
   - Symbolically extract and classify all equilibria (centers vs. saddles via Jacobian/Hessian eigenvalues), critical energy values, turning points, and separatrices partitioning qualitatively distinct motion regimes (e.g., left/right wells vs. unbounded oscillation, or libration vs. rotation); and
   - **Certify exact structural breakdown under damping ($\gamma > 0$):** symbolically compute $\dot{H} = -\gamma p^2 \le 0$ and show precisely which geometric properties break and which survive—level sets of $H$ cease to be invariant trajectories and become strict Lyapunov funnels transverse to the flow everywhere off $p = 0$, centers become attracting spirals/nodes, and homoclinic/heteroclinic separatrices break into basin-of-attraction boundaries.

4. **Post-freeze fourth continuous system (cross-family transfer).**
   Freeze the derivation engine, symbolic analyzer, view-synthesis rules, and independent checker by content hash. Then encode an **independently chosen fourth continuous mathematical system** from a family not used during development or tuning—for instance, a 2D convex duality / Legendre–Fenchel conjugate pair, a parametric planar curve family with envelope/caustic singularities, a Lotka–Volterra conserved-vs-perturbed planar system, or a 1D/2D bifurcation normal form—into the exact same input format with zero code changes. Record all derived views, certificates, and any failures or missed structures honestly.

## Deliverable

Return an executable prototype (with no external proof/LLM oracle), generated inspectable views (SVG/HTML), symbolic certificates, a standalone checker, and a mathematical scope proof:

1. **Shared continuous derivation pipeline.** Implement and document the common mathematical stages reused across all worlds—such as symmetry/coordinate reduction, symbolic invariant & Lie-derivative testing ($\dot{H} = 0$ vs. $\dot{H} \le 0$), critical-point/singularity & Jacobian/Hessian stratification, level-set/polytope/cone geometry extraction, and multi-view axis synchronization. Include an **ablation test** showing that disabling shared derivation stages (e.g., symmetry reduction, invariant/level-set classification, or singularity extraction) degrades or halts derivation across *multiple* worlds.
2. **Executable multi-view generator.** Emit inspectable, synchronized vector/interactive views (SVG/HTML) for every control and the post-freeze fourth system, clearly marking derived equality loci, obstructions, equilibria, separatrices, and regime boundaries.
3. **Standalone symbolic certificate checker.** Provide an isolated checker (importing neither generator nor renderer) that accepts the raw equation specification plus unlabelled geometric/symbolic certificates (explanatory prose and verdict labels stripped) and independently verifies:
   - every inequality proof, equality locus, and domain/sign-reversal boundary (using exact symbolic algebra, certified interval/rational bounds, sum-of-squares, or real quantifier elimination; cf. [Basu, Pollack and Roy](https://perso.univ-rennes1.fr/marie-francoise.roy/bpr-ed2-posted3.html)),
   - the 3-variable Venn impossibility witness and nonnegative decomposition/inequality certificate on $\Delta_7$, and
   - every equilibrium classification, conservation identity $\dot{H} = 0$, Lyapunov dissipation inequality $\dot{H} \le 0$, and turning-point/separatrix correspondence.
4. **Authored vs. derived accounting and scope proof.** Supply a frozen `VOCABULARY.md` distinguishing (a) every mathematical feature derived from the input equations, (b) every authored symbolic analyzer and visual mapping rule, and (c) every display choice (axis assignment, scale, linked-view alignment). Prove the exact mathematical scope of each visual inference across all legal parameter and state instances, explicitly handling degenerate and boundary cases.

## Non-vacuity and baselines

- **No three-script disguise.** Three separate domain-keyed plotting scripts wrapped in a single CLI fail the brief. The shared derivation core must contain no world-name branches (`if domain == "dynamics": ...`), and the ablation must confirm genuine cross-world reuse.
- **No purely numerical eyeball plots.** Sampling points on a grid and plotting a curve without a symbolically/certified checked proof of the universal inequality, obstruction, or invariant breakdown does not meet the verification bar.
- **No Q54 sign-rail collapse.** Precomputing an algebraic verdict and plotting signs on a 1D rank rail fails the continuous geometric view requirement; the derived continuous geometry (conic locus, simplex/nonnegative decomposition, synchronized potential/phase portrait) must itself carry the warranted visual inference.
- **Honest scope.** If exact symbolic verification succeeds on rational/algebraic and elementary logarithmic/trigonometric fragments while requiring certified interval arithmetic on transcendental roots (e.g., pendulum separatrices or binary entropy slices), state that boundary explicitly and certify error bounds rigorously.
