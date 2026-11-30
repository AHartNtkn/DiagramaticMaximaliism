# Q57 resolution: certified continuous geometry synthesis

## Deliverable and interpretation

**Observed result:** all three prescribed worlds and the weighted extension pass independent checking. The independently chosen Hopf holdout was run after the freeze with zero implementation changes; its full certificate was rejected because the frozen equilibrium-completeness rules do not cover that system. The report preserves that failure, independently resolves its mathematics, and distinguishes its diagnostic views from the checked controls.

This package supplies an executable continuous symbolic synthesizer, one declarative input language, an independently parsed standalone checker, generated SVG and interactive HTML views, exact scope proofs, and a post-freeze transfer experiment. Runtime generation and checking use Python 3.12 and SymPy 1.14.0; rendering uses the standard library. No network request, language model, external proof service, or proof oracle is used at runtime.

The mathematical scope is a finite authored collection of rules whose hypotheses are checked. It covers the complete requested two-parameter quadratic family, the weighted extension on its declared positive-weight domain, the information inequalities on the entire closed probability simplex and the prescribed affine slices, and the conservative/damped quartic at every energy and every positive damping value. Acceptance does not assert completeness for arbitrary elementary functions, constrained manifolds, or all possible continuous systems. The fourth-system outcome is recorded separately below without modifying the frozen rules.

The authoritative mathematical arguments are in `SCOPE-PROOFS.md`; `VOCABULARY.md` distinguishes input data, authored algorithms and theorems, computed quantities, and display choices. `SCHEMA.md` specifies the input, and `docs/CONTRACT.md` specifies the certificate fields and their semantics. The original request is retained verbatim as `Q57-request-01.md`.

## Running the deliverable

From the extracted `q57` directory:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m unittest test_render -v
python experiments.py --out results
python freeze.py verify freeze-manifest.json
```

Node is required only for the JavaScript DOM-harness test. It is unnecessary for synthesis, symbolic checking, SVG generation, or opening the generated HTML in a browser.

The four development specifications are executable individually:

```sh
python synthesize.py specs/quadratic.json --out results/quadratic
python synthesize.py specs/weighted.json --out results/weighted
python synthesize.py specs/probability.json --out results/probability
python synthesize.py specs/quartic.json --out results/quartic
```

Each successful run writes the raw specification, exact certificate, independent verification result, self-contained interactive HTML, SVG snapshots, and view-index metadata. The generator invokes the checker before rendering.

The checker can be copied into a directory containing only itself, the raw specification, and the certificate, and run with Python's isolated mode:

```sh
python -I checker.py spec.json certificate.json
```

Its only nonstandard dependency is SymPy. It imports neither the engine nor the renderer. The independent logarithm verifier is embedded in the checker, so no generator interval module is needed. A separate standard-library audit can be run with `python audit_log_verifier.py`.

## One language and actual common computation

`cg/1` describes named real states and parameters, explicit comparison domains, zero equations, scalar functionals, vector fields, and optional probability tensors and affine simplex slices. The task grammar has inequality, nonnegative-measure obstruction, and invariant/critical/singular decomposition forms. There is no problem-name, world-name, or visual-template selector. Names identify mathematical declarations or supply display text.

The parser traverses a restricted arithmetic AST. Exact integer and rational arithmetic, radicals, logarithms, trigonometric expressions, and a declared Shannon-entropy primitive are syntactically available. Syntax acceptance does not imply that the proof rules decide every such expression. The checker retains denominator, logarithm, and radical domain obligations even when algebraic cancellation could remove their textual evidence. Unsupported complete-root or domain claims are rejected.

The core's actual returned expressions feed the certificates:

| Common operation | Computation | Uses in the controls |
|---|---|---|
| Pullback | Simultaneous substitution and expansion | Symmetry/weighted coordinates and probability slice/rank formulas |
| Jet | Gradient and Hessian | Quadratic matrices, logarithmic slice derivatives, mechanical scalar analysis |
| Symmetry residual | Difference after a specified linear map | Exchange preservation or its exact failure locus |
| Critical zero equations | Factored defining equations | Equality and graph-domain boundary equations, conditional-rank equations, equilibria and singularities |
| Level equation | Difference of two scalar expressions | Conic graph, information diagonal, energy levels and turning equations |

Specialized mathematical recognizers instantiate these operations. A fixed exchange matrix, the entropy/KL theorem, root-completeness procedures, planar stability rules, and stable-manifold comparison are authored mathematics. Their coefficients, maps, derivative expressions, roots, witnesses, and theorem hypotheses are computed from the specification. General symmetry-group enumeration and automatic invention of new theorem schemas are outside the implementation.

The views are continuous geometric loci: conics, affine probability sections with nonnegative information coordinates, and aligned configuration/potential/phase diagrams. They are not finite pivot tables or one-dimensional rails of precomputed signs.

## World 1: complete quadratic parameter partition

For

\[
h^2=\alpha(a^2+b^2)+\beta ab,\qquad a,b>0,\quad h\ge0,
\]

the exchange eigenspaces give

\[
m=(a+b)/2,\quad d=(a-b)/2,\quad a=m+d,\quad b=m-d.
\]

The derived legal domain is `m>0, |d|<m`. Set

\[
A=2\alpha+\beta,\qquad B=2\alpha-\beta,\qquad C=A+B=4\alpha.
\]

The checked graph and normalized radicand are

\[
h^2=A m^2+B d^2,\qquad (h/m)^2=A+Bt,\qquad t=d^2/m^2\in[0,1).
\]

Since `A+Bt=(1-t)A+tC`, the exact endpoint conditions are:

| Property | Necessary and sufficient conditions |
|---|---|
| Real height for every positive input pair | `A>=0` and `C>=0` |
| `h<=m` throughout the everywhere-real domain | `A<=1` and `C<=1`, in addition to reality |
| `h>=m` throughout the everywhere-real domain | `A>=1` and `C>=1` |
| Equality when `B!=0` | `t=(1-A)/B` lies in `[0,1)` |
| Equality when `B=0` | Every legal state if `A=1`; none otherwise |

The full legal relation outside the everywhere-real cone is retained as `0<=t<1, A+Bt>=0`. The scope proof gives every empty, singleton, truncated, and half-open case; it distinguishes a universal statement on that relation from a mean defined for every positive input.

At fixed `m`, the conic is `h²-Bd²=A m²`. For `B<0,A>0` it is an ellipse; it is a circle in the displayed coordinates exactly when `B=-1`. For `B>0,A!=0` it is a hyperbola, with orientation determined by `A`. `A=0` and `B=0` produce point, intersecting-line, horizontal-line, or empty degeneracies as appropriate. There is **no nondegenerate parabola** in this fixed-mean family: the augmented conic matrix is singular when `B=0`. Oblique sections of the three-dimensional cone are a different question.

The generated view preserves equal horizontal and vertical units for the conic. The endpoints `|d|=m` are excluded because one input is zero. An interior radicand-zero endpoint is included when both inputs remain positive. Equality markers come from derived roots, including tangencies that a sampling grid could miss.

For the genuinely asymmetric extension,

\[
h^2=w a^2+(1-w)b^2,\quad M=w a+(1-w)b,\quad0<w<1,
\]

the checker proves

\[
h^2-M^2=w(1-w)(a-b)^2\ge0.
\]

Hence `h>=M`, with equality exactly at `a=b`. The coordinates `M,r=a-b` give `a=M+(1-w)r, b=M-wr` and the exact open bounds `-M/(1-w)<r<M/w`. Ordinary exchange is a symmetry at fixed weight exactly when `w=1/2`; positive scaling remains equivariance. The scope proof separately handles endpoint weights and the distinction between ordinary exchange and other linear maps preserving only the quadratic form.

Evidence: `results/quadratic/`, `results/weighted/`, and `SCOPE-PROOFS.md`, §1.

## World 2: obstruction, nonnegative geometry, and exact entropy regimes

The state is the entire closed simplex `p_i>=0, sum p_i=1`, not a table restricted to four distributions. Entropy extends continuously by `0 log 0=0`. The input additionally specifies XOR, Copy, AND, independent uniform bits, four edges, and two affine triangles.

### Nonnegative Venn obstruction

For the seven nonempty subsets, the union-incidence matrix is

\[
M_{S,T}=1\quad\text{iff}\quad S\cap T\ne\varnothing.
\]

The engine constructs and inverts this matrix. The checker reconstructs both it and the subset entropies. The unique region-mass vector is `M⁻¹H`. For XOR the triple-intersection mass is `-1`; for Copy it is `+1`. Thus no nonnegative measure on the seven Venn regions can realize the XOR entropies. This rules out arbitrary nonnegative measurable regions, and therefore also area-proportional circles. It does not mistake failure of circle geometry for failure of entropy itself. The underlying signed-measure formalism is described by Yeung [1, §§3.3–3.4]; the concrete witness is recomputed here.

### Nonnegative complementary geometry and universal inequality

Define the conditional-product law by

\[
Q_{xyz}=\begin{cases}
 p_{xz}p_{yz}/p_z,&p_z>0,\\
 0,&p_z=0.
\end{cases}
\]

It is normalized, and positive `p_xyz` implies positive `Q_xyz`. Expanding the logarithms proves

\[
I(X;Y\mid Z)=D_2(P\Vert Q).
\]

Applying `-ln t>=1-t` to square-root likelihood ratios gives the geometric bound

\[
I(X;Y\mid Z)\ge
\frac{\sum_{xyz}(\sqrt{p_{xyz}}-\sqrt{Q_{xyz}})^2}{\ln2}\ge0.
\]

The two square-root vectors have norm one. Their squared chord distance supplies the nonnegative lower bound. Equality is exactly `P=Q`, expressed without division as

\[
p_{xyz}p_z=p_{xz}p_{yz}\quad\text{for every outcome}.
\]

For binary axes this is equivalent to the two determinants `p00z*p11z-p01z*p10z=0`. The formulation includes zero-support faces: `p_z=0` forces every corresponding joint mass to zero.

The linked views retain the affine probability point, all eight probability square areas and marginals, and

\[
(U,V)=\bigl(I(X;Y),I(X;Y\mid Z)\bigr)\in[0,1]^2.
\]

Interaction information is `J=U-V`; its zero locus is the diagonal, with the two sign regimes on opposite sides. Pairwise independence is `U=0`; conditional independence is `V=0`. The information pair alone is not injective, so the original probability data remain visible. These coordinates are not labelled as a canonical partial-information decomposition; Williams–Beer uses an additional redundancy definition [2].

### Continuous sign partitions and certified logarithmic root

On

\[
P(s,t)=(1-s-t)P_{\rm independent}+sP_{\rm XOR}+tP_{\rm Copy},
\]

with `s,t>=0,s+t<=1`, let `F=J(P)`. The derived entropy formula is

\[
F(s,t)=H(P(s,t))-3h_2((1+t)/2).
\]

The checked logarithmic derivative gives `F_s<0` in the triangle interior. The independent–Copy edge is strictly positive away from independence. The XOR–Copy edge `G(t)=F(1-t,t)` increases strictly from `-1` to `+1`. It therefore has exactly one zero `r`, and the independently verified rational bracket is

\[
\frac{178849903}{268435456}<r<\frac{11178119}{16777216}.
\]

Its decimal approximation is `0.6662678106817...`; the exact definition is the unique zero, not that decimal. The bracket width is `1/268435456`.

For `0<t<r`, there is exactly one `s=sigma(t)` with zero interaction, positive interaction below that value of `s`, and negative interaction above it. At `t=r`, only the XOR–Copy edge point is zero. For `t>r`, all legal points have positive interaction. At `t=0`, only the independent vertex has zero interaction. The zero curve itself is not monotone in the Copy weight; the separate rational audit proves this using three disjoint root brackets.

On the independent–XOR–AND triangle, the `XY` marginal stays uniform and independent, so `U=0` throughout. The two conditional-rank equations vanish simultaneously only at the independent vertex. Hence interaction is strictly negative at every other point of that entire triangle.

The analytic checker reconstructs log-product derivative identities, verifies positive affine arguments and exact polynomial coefficient sign certificates, and uses rational arithmetic with an explicit remainder bound for the logarithm series. No floating sample establishes a sign, a unique root, or an equality locus. Mixed-sign coefficient tests are reported as undecided by that sufficient sign rule; the exact triangle arguments use the proved directional or independence facts appropriate to each case.

Evidence: `results/probability/`, `validation/rational-log-audit.txt`, and `SCOPE-PROOFS.md`, §2.

## World 3: all quartic energy regimes and damping

The raw scalar and two fields are

\[
H(q,p)=p^2/2+q^4/4-q^2/2,\qquad
F_0=(p,q-q^3),\qquad F_\gamma=(p,q-q^3-\gamma p),\quad\gamma>0.
\]

The checker derives `V'=q(q-1)(q+1)`, so the conservative equilibria are the centers `(±1,0)` at energy `-1/4` and the saddle `(0,0)` at energy `0`. The exact squared turning roots are

\[
q^2=1\pm\sqrt{1+4E},
\]

with their reality and nonnegativity guards retained.

| Energy | Exact conservative geometry |
|---|---|
| `E<-1/4` | Empty level |
| `E=-1/4` | Two stationary points |
| `-1/4<E<0` | Two disjoint periodic energy loops; four regular turning points |
| `E=0` | One connected figure-eight level; a saddle and two homoclinic orbits |
| `E>0` | One bounded periodic energy loop crossing both wells; two regular turns |

The configuration axis, potential graph, and phase plane use the same `q`. Their intersections align because both turning-point readings are exactly `V(q)=E` and `p=0`. The critical root at `q=0,E=0` is stationary, not a regular turn. The positive-energy motion is bounded because the potential is coercive.

Damping gives the exact identities

\[
\dot H=-\gamma p^2,\qquad \operatorname{div}F_\gamma=-\gamma.
\]

The vector field crosses every regular energy level toward lower energy when `p!=0`. At a turning point `p=0`, the instantaneous energy derivative is zero. Nevertheless, energy decreases over every nonzero time interval of a nonstationary trajectory: if its integral decrease vanished, continuity would force `p` identically zero and hence an equilibrium.

At each well, the eigenvalues satisfy `lambda²+gamma*lambda+2=0`. Thus the well is an attracting focus for `0<gamma<sqrt(8)`, a repeated defective stable node at equality, and a stable node with distinct real eigenvalues above it. The origin remains a saddle with eigenvalues `(-gamma±sqrt(gamma²+4))/2`.

Coercive sublevels are forward invariant and compact. The largest invariant subset of `p=0` consists of the three equilibria. LaSalle's theorem and finiteness give convergence to one of them. Nonconstant periodic and homoclinic trajectories cannot persist under strict energy decrease. These conclusions use explicit hypotheses of the ODE theorems, not arrows in a numerical portrait [3].

The common boundary of the two well basins is the saddle's stable manifold. Every nonstationary state on it has `H>0`. The former `H=0` homoclinic curves are not the damped boundary. The exact sets `H<0,q<0` and `H<0,q>0` are guaranteed subsets of the two basins.

The certificate also locates the adjacent stable branches. For an even quartic with `a=-2c2>0,b=4c4>0`, set

\[
\kappa=(\gamma+\sqrt{\gamma^2+4a})/2,\quad
c=(\gamma+\sqrt{\gamma^2+2a})/2,\quad
r^2=a/(2b).
\]

On the positive branch adjacent to the saddle,

\[
0<q\le r\quad\Longrightarrow\quad-\kappa q\le p(q)\le-cq.
\]

The negative branch follows by central reflection. The proof uses the stable-manifold Taylor coefficient and exact upper/lower residuals in a scalar differential comparison. Its scope ends at the branches' first intersections with `|q|=r`; it does not assert that every global return through that strip lies in the band. The band is an enclosure, not an exact separatrix formula.

Evidence: `results/quartic/` and `SCOPE-PROOFS.md`, §§3–6.

## Verification, ablation, and freezing

The final prefreeze validation recorded:

| Experiment | Observed result |
|---|---|
| Symbolic/parser/coverage tests | 44 passed |
| Renderer and JavaScript tests | 10 passed |
| Development controls | All four accepted: three worlds plus weighted extension |
| Isolated checker runs | Four accepted with only checker/specification/certificate present |
| Deliberately corrupted certificates | All 16 rejected |
| Direct `+1` corruption of the common level operation | Rejected in all three worlds |

The ablation has twelve executions, with the expected dependence pattern:

| Disabled operation | Symmetric quadratic | Weighted extension | Probability | Quartic |
|---|---|---|---|---|
| Pullback | Rejected | Rejected | Rejected | Accepted; this control needs no coordinate pullback |
| Critical zero equations | Rejected | Rejected | Rejected | Rejected |
| Level equations | Rejected | Rejected | Rejected | Rejected |

The separate `+1` experiment changes a computed expression rather than merely removing metadata. The checker rejects the changed conic level, information diagonal, and energy level. This confirms actual cross-world mathematical dependence on the common operation. Operational trace prose is stripped before these checks and supplies no trusted premise.

Mutations test conic coefficients, equality and excluded endpoints, variance, Venn inversion, conditional-rank equations, XOR signs, logarithmic root enclosures, polynomial sign coefficients, dissipation, missing equilibria, turning equations, characteristic polynomials, resultants, topology counts, and the stable-manifold enclosure radius. Full results are in `results/experiments.json`; commands and logs are in `validation/`.

SVGs were rasterized for layout inspection. Client update functions were executed through a Node DOM harness, including weighted tangencies and energy `E=-10^-12`. Full browser execution was unavailable. The symbolic checker proves coordinate relations and theorem premises; it does not formally verify every sampled SVG vertex or browser pixel. For the conic and quartic views, algebraically derived roots and permitted intervals determine topology before display sampling. Entropy shading, mapped entropy curves, and generic diagnostic nullclines remain sampled displays with the exact symbolic interpretation stated separately.

The final audit closed omitted raw constraints, source/auxiliary name collisions, nonalphabetical probability-axis ordering, required analytic task coverage, tangency markers, near-separatrix interval separation, and independent topology/enclosure checking. Unsupported additional equations are rejected rather than discarded.

The freeze was created at **2026-11-30 21:24:12 UTC** (16:24:12 America/New_York) before selection of the fourth system. It binds 27 source, test, development-specification, and mathematical-document files. The aggregate SHA-256 is

```text
847034715a9c71829013e6e11f9778763f3d216a61c34bfb9de2a18647a09ef4
```

`freeze.py verify freeze-manifest.json` recomputes every listed digest. Python 3.12.14 and SymPy 1.14.0 are recorded. This establishes byte equality of the listed implementation files; it is not a reproducible operating-system image or a cryptographic proof of the selector's independence.

## Independent fourth system: observed transfer failure

### Selection and unchanged execution

A fresh agent selected the **supercritical Hopf normal form** after the freeze. The selection commitment is timestamped **2026-11-30 21:26:57 UTC** (16:26:57 America/New_York), later than the freeze. The agent read only the schema and vocabulary, received the development-family exclusion list, inspected no implementation or results, and committed one system before writing its JSON. The selection was not replaced or tuned after execution. The disclosure and independent predictions are preserved in `holdout/selection.md`.

The exact new input is

\[
\dot x=\mu x-y-x(x^2+y^2),\qquad
\dot y=x+\mu y-y(x^2+y^2),\qquad R=x^2+y^2,
\]

on all of `R²`, with arbitrary real `mu`. An attracting periodic orbit makes this a distinct family from the development mechanics. A constantly damped mechanical system cannot have a nonstationary periodic orbit under its strict energy decrease, while a conservative mechanical system cannot have an isolated attracting cycle across different conserved energy levels.

The unchanged command was:

```sh
python synthesize.py holdout/spec.json --out results/holdout
```

It exited with code 1 and recorded:

```text
accepted: false
parametric equilibrium completeness needs a globally nondegenerate linear elimination equation
```

The isolated checker reproduced the same rejection. A separate read-only audit checked 45 exact algebraic/ODE identities and confirmed the independent mathematical predictions; that audit is not acceptance by the frozen checker. The 27 frozen file digests remained unchanged. `holdout/result.json` records the chronology, command, raw-input hash, rejection, isolated execution, and freeze verification.

**This is a failed full-certificate transfer test.** The three prescribed worlds are checked successes; the Hopf system is not a fourth checked success. The requested experiment explicitly permits recording failures, and this result identifies a concrete boundary of the implemented vocabulary. It does not establish sufficient generality for arbitrary continuous systems.

### What the frozen engine did derive

The candidate records give the correct gradient `(2x,2y)`, Hessian `2I`, complete symbolic Jacobian, divergence `2mu-4R`, and Lie derivative

\[
\dot R=2R(\mu-R).
\]

They propose the equilibrium `(0,0)` and derive there

\[
\operatorname{tr}J=2\mu,\quad \det J=\mu^2+1,\quad
\chi_J(\lambda)=\lambda^2-2\mu\lambda+\mu^2+1,
\quad\Delta=-4.
\]

The candidate also supplies the exact equations `F=0, det(J)=0`, with no elimination resultant. These algebraic expressions are retained even though the full checker rejects the decomposition.

The rejection occurs at equilibrium completeness. The fixed parameter-dependent completeness procedure requires a field equation that solves one state linearly with a globally nonzero coefficient. Neither supplied cubic field equation meets that criterion. The mathematical problem has a short alternative proof, but adding that alternative to the checker would change the frozen proof vocabulary. No such change was made.

### Independent mathematical resolution of the selected system

Direct expansion gives the second identity

\[
x\dot y-y\dot x=x^2+y^2=R.
\]

At an equilibrium the left side vanishes; a sum of two real squares is zero only at the origin. This proves unique equilibrium for every parameter and resolves the completeness question mathematically, independently of the frozen checker's unsupported rule.

For `R>0`, polar coordinates give

\[
\dot r=r(\mu-r^2),\qquad \dot\theta=1.
\]

The radial derivative is inward for `R>max(mu,0)`, so every forward solution remains bounded and extends for all positive time. The scalar equation gives the complete regimes:

| Parameter | Origin | Other forward trajectories |
|---|---|---|
| `mu<0` | Hyperbolic attracting focus | All approach the origin |
| `mu=0` | Nonhyperbolic, asymptotically stable | All approach the origin; `R(t)=R0/(1+2R0*t)` |
| `mu>0` | Hyperbolic repelling focus | Every nonzero initial state approaches `R=mu` |

For `mu>0`, `R=mu` is invariant and `theta` advances at unit speed. It is therefore a periodic orbit of period `2pi`. Radial monotonicity excludes any other nonstationary periodic orbit. Linearizing the radial equation at `r=sqrt(mu)` gives rate `-2mu` and transverse Floquet multiplier `exp(-4pi*mu)`. Thus the cycle attracts every nonzero initial state. These are independently proved facts, not claims accepted by the frozen checker.

The eigenvalues at the origin are `mu±i`, so the real parts cross zero at `mu=0`. The stabilizing cubic radial term and the cycle on the positive side identify the supercritical Hopf transition. The simultaneous real locus `F=0,det(J)=0` is empty, since `det(J)=mu²+1>0` at the only equilibrium. Thus the engine's determinant-zero equations cannot by themselves locate this oscillatory bifurcation. The trace expression does expose a possible zero-real-part threshold, but the frozen engine supplies no Hopf theorem or cycle certificate.

### What is missing, and how the views are labelled

The frozen system does not certify this input's complete equilibrium set, the nonlinear classification at `mu=0`, the invariant circle's attraction or period, the Floquet multiplier, or the complete Hopf regime partition. It does not derive a symmetry-adapted radial/angular coordinate map. These omissions are recorded explicitly; the independent mathematical analysis is not presented as additional frozen-engine output.

The checked synthesis CLI correctly stops before rendering a rejected certificate. To make its candidate geometry inspectable, the **unchanged standalone renderer** is also invoked on the candidate data. Its raw output is preserved under `results/holdout/raw-render/`. A separate copy under `results/holdout/diagnostic-views/` adds rejection status and removes generic language implying that this candidate was certified. These changes annotate generated output only; they add no mathematical inference or visual mapping rule. `holdout/VIEW-NOTES.md` records the annotation and observed omissions.

The diagnostic picture shows the supplied field, nullclines, scalar contours, and proposed equilibrium. It is one generic polynomial view, with fixed scalar levels `[0,1,2,4]`, no automatic snapshots for the three supplied parameter cases, and no resultant panel because the elimination list is empty. Its horizontal and vertical pixel scales differ, so circles in state coordinates appear as ellipses on the page; no Euclidean metric inference is warranted from that shape. At `mu=0`, its label is only the linear type, not the independently proved nonlinear attraction. Even when a contour happens to coincide with `R=mu`, that coincidence is not a frozen cycle certificate. The gallery marks this entry **UNCERTIFIED DIAGNOSTIC**. It must not be read as evidence that the fourth-system check passed.

## Requirement disposition and exact limits

| Requested issue | Disposition and evidence |
|---|---|
| One declarative continuous specification format | Implemented in `SCHEMA.md`; all development and holdout inputs use `cg/1` |
| Common derivation stages | Implemented and actual output dependence demonstrated by ablation and corruption experiments |
| Parameterized mean family and distinct extension | Checked symmetric partition plus weighted asymmetric variance; all endpoint/degenerate cases proved in scope document |
| Venn obstruction and nonnegative alternative | Checked negative atom witness, linked simplex/MI–CMI/square-root geometry |
| Universal information inequality and exact equality | Checked on closed `Delta_7`, including zero marginals |
| Nontrivial continuous entropy regimes | Exact directional and boundary arguments, certified logarithmic root brackets, all six supplied slices retained |
| Aligned configuration/potential/phase views | Generated with identical configuration coordinate and exact turning relation |
| Quartic equilibria, topology, separatrices, damping | Checked five-stratum topology, classifications, dissipation, convergence, basin definition and adjacent-arc enclosure |
| Isolated checker with unlabelled evidence | Independent parser and rule checking; isolated acceptance tests and rejected mutations |
| Frozen authored-versus-derived accounting | `VOCABULARY.md`, schema, contract, scope proof, implementation and tests bound by one manifest |
| Independent post-freeze fourth family with zero rule changes | Executed and documented; full Hopf certificate rejected at a precise unsupported completeness proof |
| Fourth-family inspectable geometry | Diagnostic SVG/HTML generated by unchanged renderer, explicitly marked uncertified |
| Honest misses and mathematical scope | Holdout audit, rejected result, explicit limitations, and independent analytical resolution retained |

The implementation is a symbolic certificate prototype, not a foundational proof assistant. Python, SymPy's exact algebra/root procedures, the elementary logarithm theorem and rational remainder bound, and stated finite-dimensional ODE theorems are trusted infrastructure. The independent checker does not import the generator but uses the same computer-algebra library. Consequently independence means separate parsing, reconstruction, and proof-rule checks, not independent implementation of symbolic arithmetic.

Complete trigonometric equilibrium enumeration, general real quantifier elimination, arbitrary manifold restrictions, automatic discovery of every invariant or linear symmetry, general PID, general bifurcation classification, and exact global separatrix formulas are outside the frozen vocabulary. Parsing an expression in those areas does not grant a proof. Rejection denotes unsupported or invalid evidence, not a mathematical counterexample.

No implementation repair was made after the independent selection. Extending the real-root completeness rule or adding a Hopf theorem would be new development and would require a new freeze and a different untouched test family. The delivered record preserves the requested experiment instead of changing its outcome retrospectively.

## Sources

The control-specific calculations and the holdout analysis are supplied as explicit derivations and executable identities in this package. The general mathematical results used are documented in the scope proof.

1. Raymond W. Yeung, *Information Theory and Network Coding*, author-hosted draft dated November 16, 2007. [Full draft](https://iest2.ie.cuhk.edu.hk/~whyeung/book2/main2_draft.pdf), especially Lemma 2.29, Theorems 2.31 and 2.34, and §§3.3–3.4. Draft pagination is distinguished from the 2008 published book.
2. Paul L. Williams and Randall D. Beer, *Nonnegative Decomposition of Multivariate Information* (2010), [arXiv abstract](https://arxiv.org/abs/1004.2515) and [full version 1](https://arxiv.org/html/1004.2515v1). Cited to distinguish an additional PID definition from the nonnegative geometry actually implemented.
3. Gerald Teschl, *Ordinary Differential Equations and Dynamical Systems*, author-hosted preliminary version. [Full text](https://www.mat.univie.ac.at/~gerald/ftp/book-ode/ode.pdf), especially Theorem 6.15, Lemma 8.2, and Theorems 9.4, 9.5 and 9.9. The package states the applied hypotheses and supplies the quartic and Hopf calculations directly.
