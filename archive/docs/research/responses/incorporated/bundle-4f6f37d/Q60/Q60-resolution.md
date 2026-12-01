# Q60 resolution: nonlinear continuous equation-to-geometry certification

**Status: Closed under the completion conditions in the supplied request.**

The three development worlds are implemented and independently reproduced: all twelve controls receive accepted mathematical certificates. The fresh post-freeze fourth system is a FitzHugh–Nagumo planar system. The unchanged engine rejects it with an explicit inference boundary. That negative transfer result is retained, as the request permits. The complete frozen reproduction command passed with no skipped stages on its second independent attempt; the first attempt's browser-startup failure is preserved.

The archive also supplies a separately labelled post-experiment correction for an invalid diagnostic equilibrium marker and the browser-startup race. These corrections leave the frozen engine, selected input, certificates, original gallery, and blind result unchanged. Use `postfreeze-renderer-correction/Q60-views-corrected.html` for inspection; `q60/Q60-views.html` preserves the experimental output.

## 1. Delivered implementation and evidence

| Requirement | Delivered result and evidence |
|---|---|
| Shared symbolic and exact-interval mechanism | `symbolic.py`, `intervals.py`, `kernel.py`; complete finite vocabulary in [VOCABULARY.md](VOCABULARY.md) |
| Pure mathematical inputs and explicit certificates | Twelve specifications in `specs/`; input, trace, certificate, verdict, and provenance contracts in [SCHEMA.md](SCHEMA.md) |
| Independent standalone checker | `checker.py`, with no generator/renderer sibling imports; direct `python3 -I` and clean-directory public-verifier replays |
| Complete mathematical scope arguments | [SCOPE-PROOFS.md](SCOPE-PROOFS.md), [flow proofs](proofs/flow.md), [geometry proofs](proofs/geometry.md), and [probability proofs](proofs/distribution.md) |
| Causal cross-world ablations and corruption rejection | [experiments.json](reports/experiments.json), `experiments.py`, `isolated_replay.py` |
| Independent rational interval audit | `audit_intervals.py`; [interval-audit.json](reports/interval-audit.json) |
| Prospective frozen holdout | [freeze-manifest.json](freeze-manifest.json), [selected input](holdout/spec.json), [selection record](holdout/selection.json), [holdout analysis](reports/holdout-analysis.md) |
| Inspectable offline gallery | `Q60-views.html`, `view-digests.json`, `check_gallery.py`; thirteen scenes, no external URLs, complete fresh verdict replay |
| Actual renderer tests | `slicer_renderer_test.py`, `renderer_tests.js`, `tests/test_renderer.py`; real QtWebEngine execution, not a simulated DOM |
| Independent complete reproduction | [independent-reproduction.md](reports/independent-reproduction.md) and [independent-reproduction.json](reports/independent-reproduction.json) |
| Runnable source and dependencies | Complete source in `q60/`, `requirements.txt`, [README.md](README.md), and `reproduce.py` |
| Post-experiment defect corrections | Separate sibling directory `postfreeze-renderer-correction/`, with a complete builder, corrected gallery/runner, regression evidence, and independent verification |

The original request and its commit-pinned project context are retained in `request.md` and `context/`. The archive does not require reconstruction of omitted code or completion of templates.

## 2. World 1: nonlinear dynamics, symmetries, and bifurcations

### Radial cubic control

For the specified Hopf normal form, the engine derives

\[
R=x^2+y^2,
\qquad x\dot y-y\dot x=R,
\qquad \dot R=2R(\mu-R).
\]

At any real equilibrium the ideal identity forces a sum of squares to vanish, so the origin is the only equilibrium. This supplies the nonlinear ideal/SOS completeness witness absent from Q57. The bounded coefficient search derives the quadratic function and the complete homogeneous linear commuting-generator space; the rotational generator is not supplied in the input.

The exact classification is:

| Growth parameter | Checked conclusion |
|---|---|
| `mu < 0` | The origin is globally asymptotically stable |
| `mu = 0` | The origin remains globally asymptotically stable despite its nonhyperbolic linearization; `R'=-2R²` |
| `mu > 0` | The unique periodic orbit is `R=mu`, has period `2*pi`, and attracts every nonzero solution |

The symmetry claim is complete for the declared class of homogeneous linear generators. It is not a search over every nonlinear Lie symmetry. See [flow proofs](proofs/flow.md) and the `flow_radial` input/certificate/verdict triple in `artifacts/`.

### Symmetry-broken control

The approved elliptical anisotropy is

\[
\dot x=(\mu-R)x-(1+\varepsilon)y,\qquad
\dot y=(1-\varepsilon)x+(\mu-R)y,
\qquad |\varepsilon|\le\tfrac12.
\]

The derived positive quadratic is

\[
Q=(1-\varepsilon)x^2+(1+\varepsilon)y^2
=x\dot y-y\dot x,
\quad \dot Q=2Q(\mu-R),
\quad \tfrac12R\le Q\le\tfrac32R.
\]

For `mu > 0`, the certified trapping annulus is

\[
\mu/4\le Q\le3\mu.
\]

The inner-boundary derivative is at least `mu²/4`, and the outer-boundary derivative is at most `-6*mu²`. There are no equilibria in the annulus, so the stated Poincaré–Bendixson premises establish a periodic orbit. The separately checked identity `div(F/Q)=-2R/Q` excludes two cycles by annular flux; the negative Floquet integral establishes attraction. Trapping alone is not used to infer uniqueness.

For nonzero anisotropy, the extra term `-4*eps*x*y` in `R'` excludes invariant positive circles. The homogeneous linear symmetry space has dimension zero there and dimension one on `eps=0`. Rank minors and bases regular on each stratum prevent a generic nullspace computation from silently discarding exceptional parameters. [Proof and hypotheses](proofs/flow.md).

### Conservative and logistic controls

The Lotka–Volterra signs supplied in the request describe **predator–prey**, not competitive, interaction: the two cross partial derivatives have opposite signs. For positive `a,b,c,d`, the engine derives

\[
H(u,v)=cu-d\log u+bv-a\log v,
\qquad (u_*,v_*)=(d/c,a/b).
\]

Saturation by the positive state coordinates, guarded denominators, and explicit ideal relations prove positive-equilibrium completeness. Strict convexity and proper positive-quadrant sublevels establish that every nonminimum conservative level is a closed periodic trajectory.

For the centered logistic perturbation

\[
\dot u=u(a+kd/c-bv-ku),\qquad
\dot v=v(cu-d),\qquad k\ge0,
\]

the same potential satisfies `H'=-ck(u-d/c)²`. For `k>0`, the largest invariant subset of the zero-derivative set is the equilibrium, so the verified LaSalle premises give global positive-quadrant convergence. The independent Dulac identity is `div(F/(uv))=-k/v<0`. The focus/node transition is exactly `k=2c*sqrt(a/d)`; the conservative stratum is `k=0`. [Complete flow proofs](proofs/flow.md).

## 3. World 2: duality, supporting envelopes, and evolutes

### Full conjugates and equality relations

For arbitrary real `p>1`, the power control is interpreted on `x>=0`, with value `+infinity` outside that domain. Put `q=p/(p-1)`. The derived full conjugate is

\[
f^*(y)=
\begin{cases}
0,&y\le0,\\
y^q/q,&y>0.
\end{cases}
\]

The complete contact relation is `x>0, y=x^(p-1)` together with `x=0, y<=0`. On the nonnegative primal/dual quadrant, this gives precisely the requested Young equality relation. The boundary branch is retained rather than omitted by an interior stationarity calculation.

The two nonsmooth controls supply their full extended-real duals:

| Primal function | Finite dual domain | Conjugate there |
|---|---|---|
| `Abs(x)` | `[-1,1]` | `0` |
| `Max(0,x-1,-x-1)` | `[-1,1]` | `Abs(y)` |

Their certificates enumerate the complete affine partition, vertex subgradients, contact intervals, and boundary support rays. The flat-bottom control includes the full zero-slope contact interval. Exact crossings, domination, adjacency, and monotone slopes establish completeness. [Geometry proofs](proofs/geometry.md).

### Normal-envelope elimination and four ordinary cusps

For a regular plane curve `r`, let `v=r'`, `a=r''`, `w=v·v`, and `d=det(v,a)`. The normal-line family is `Phi(Z,t)=(Z-r(t))·v(t)`. Solving `Phi=Phi_t=0` with `d!=0` gives

\[
E=r+(w/d)Jv,\qquad \kappa=|d|/w^{3/2}.
\]

The generator derives the normal-offset formula; the independent checker recomputes the solution by Cramer's rule. It also checks denominator guards, complete supported critical ideals, and cusp jets.

For `a>b>0`, with `delta=a²-b²`, the ellipse evolute is

\[
E(t)=\left(\frac{\delta}{a}\cos^3t,
-\frac{\delta}{b}\sin^3t\right).
\]

Its four stationary parameter classes are `0, pi/2, pi, 3*pi/2`. At each, `det(E'',E''')=18*delta²/(a*b)>0`, so all four singularities are ordinary cusps, and their images are distinct. Curvature has two minima `b/a²` and two maxima `a/b²`. For the circle, the evolute is one center point and has zero ordinary cusps; every parameter is stationary. This certifies the requested ellipse/circle case, not an automated four-vertex theorem for every closed convex curve. [Derivation and completeness proof](proofs/geometry.md).

The law-absorption ledger distinguishes supporting-half-plane containment and contact from externally checked source binding, conjugacy, and complete slope domains. A finite drawn set of supports does not itself prove universal convexity. [VOCABULARY.md, geometric interfaces](VOCABULARY.md).

## 4. World 3: continuous probability fibers and information bounds

The engine constructs the combined pairwise marginal map from the eight binary states. Its rank is seven, with nullspace

\[
\operatorname{span}(1,-1,-1,1,-1,1,1,-1).
\]

Intersecting the resulting affine fiber with all eight atom nonnegativity inequalities gives its complete feasible interval. The input does not supply the nullspace direction or expected Markov roots.

For the uniform control,

\[
p_{xyz}=\frac{1+t(-1)^{x+y+z}}8,
\qquad -1\le t\le1.
\]

All three pairwise distributions remain uniform. With `s=(1+t)/2`,

\[
H(X,Y,Z)=2+h_2(s),\qquad
I(X;Y;Z)=h_2(s)-1.
\]

The exact ranges are `H in [2,3]` and `I in [-1,0]`. Along one parity endpoint, independence, and the other endpoint, interaction information is **-1, 0, -1**. XOR and XNOR do not have opposite interaction-information signs. The nonnegative linked views use joint masses, pairwise masses, and nonnegative mutual/conditional mutual information rather than interpreting signed interaction information as a nonnegative area.

The biased control has four independently varying parameters:

\[
a\in[1/4,1/3],\quad b\in[2/5,1/2],\quad
c\in[3/5,2/3],\quad t\in[-1/40,1/40],
\]

with `p=q+t*v`, where `q` is the product Bernoulli law and `v` is the parity direction. Every atom is at least `1/120` on this box. Pairwise marginals remain fixed as `t` varies with `a,b,c` held fixed. The certified outward rational bounds are

\[
2.651153361331\le H\le2.889246428510,
\qquad -0.049371191637\le I\le0.
\]

These are terminating rational bounds, not rounded equality claims. The proof uses `I=-D_KL,2(p||q)`, separately affine atom/reference formulas, checked second-derivative signs, and the complete sixteen-vertex enumeration. It establishes bounds over the full parameter continuum. The asymmetric fixed-marginal control additionally certifies its nonsymmetric full fiber, unequal endpoint entropy values, and the interior maximum.

All three division-free conditional-independence ideals are derived and checked; for these controls they identify the independence root, with feasibility checked separately. Boundary entropy uses the continuous convention `0 log 0=0`. [Probability proofs and exact interval obligations](proofs/distribution.md).

## 5. Shared-operation ablations and finite corruption coverage

Disabling a primitive raises an unsupported result at its actual use site. The independently repeated 48-run matrix gives:

| Disabled operation | Controls losing certification | Worlds affected |
|---|---:|---|
| Differentiation | 12 of 12 | Planar flows, geometry, probability |
| Gröbner elimination | 8 of 12 | Planar flows, geometry, probability |
| Nullspace | 7 of 12 | Planar flows, probability |
| Rational intervals | 12 of 12 | Planar flows, geometry, probability |

World 2's elimination dependency is the nonconstant curve critical ideal; rational affine breakpoints and the constant circle envelope do not require that primitive. The vocabulary discloses normalization and coefficient extraction as additional basic operations, not independently ablated rules.

The mutation suite rejects **396** listed mathematical corruptions: **185** required-field deletions, **162** selected scalar or Boolean changes, and **49** primitive-result changes. Every case is submitted as a complete certificate to public `verify` in a clean directory under `python3 -I`, alongside twelve accepting baselines. Separate isolated CLI checks accept all twelve baselines and reject twelve changed rule tags. Label and coordinate-renaming checks pass for all twelve controls.

This is finite coverage: one selected eligible scalar per top-level witness field and one record per primitive type per control. It is not a claim to test every nested scalar or every possible certificate mutation. [Full case records](reports/experiments.json).

## 6. Prospective blind fourth system

The **56-file** source/rule/test/specification/proof contract was frozen and its manifest hash issued before selection:

| Binding | SHA-256 |
|---|---|
| Manifest bytes | `d95228bfbbd4e18014b4a0828d812c4638be3dd257834afe774e07b4c1c964c2` |
| Source aggregate | `86b0d7e54dbe91596f83ba3812ce38498df34805db0da60f2cef819094ff8adb` |
| Canonical holdout input | `46e77ef54a2d74e0e3df54b430e8b99320908f110f36b14900af0647bd5a0ed7` |

The recorded UTC sequence is freeze at `2026-11-30T23:59:49.185037+00:00`, selection at `2026-12-01T00:01:30.813306+00:00`, and encoding at `2026-12-01T00:02:04.960909+00:00`.

A fresh selector without development history read the request, schema, and manifest, plus syntax-only clarification. One random byte, `c1`, selected FitzHugh–Nagumo from a fixed four-family pool. The record reports one draw, zero candidate executions, and no replacement selection. The raw input supplies no family-name metadata or expected answers. Hashes and issued chronology provide audit evidence; timestamps alone are not cryptographic proof of prior knowledge.

The selected system is

\[
\dot v=v-v^3/3-w+\eta,\qquad
\dot w=(v+7/10-4w/5)/10,
\qquad (v,w)\in\mathbb R^2,\quad \eta\in[0,1].
\]

The unchanged generator returns:

> the bounded quadratic search requires an equilibrium at the origin

Its completed primitive trace is empty. The checker rejects the diagnostic as a mathematical certificate and reports `Uncertified diagnostic`. Indeed `F(0,0)=(eta,7/100)`, so the required origin equilibrium is absent for every allowed parameter. No equilibrium-completeness, symmetry, Lyapunov, bifurcation, or periodic-enclosure theorem is claimed for this holdout. [Selection and observed boundary](reports/holdout-analysis.md).

## 7. Independent reproduction and defects discovered after freezing

The complete command `python3 reproduce.py`, without skip flags, was run from a freshly extracted archive. Its successful second attempt produced:

| Verification gate | Observed result |
|---|---:|
| Unit tests, including real-browser tests | 74 passed; 0 skipped |
| Development certificates | 12 accepted |
| Ablation executions | 48 |
| Isolated public-verifier cases | 408: 12 accepted, 396 rejected |
| Renaming cases | 12 passed |
| Additional clean-directory CLI baseline/corruption pairs | 12 passed |
| Finer rational interval brackets | 109 passed |
| Gallery inventory | 13 views: 12 certified, 1 diagnostic |
| Original real-browser check groups | 18 passed |
| Dispatched slider input events | 124 |
| Runtime errors in the successful browser run | 0 |
| Frozen source files compared byte for byte | 56 identical |
| Regenerated input/certificate/verdict files | 39 identical |
| Original HTML, view-digest manifest, and holdout files | Byte-identical |

The interval auditor independently uses 72 logarithm-series terms and 104-bit root brackets, compared with the certifier's 48 terms and 80-bit brackets/rounding. It imports no generator code. Gallery verification compares complete newly produced checker verdicts, deterministic plot data, all required scene IDs, and every digest. Browser checks exercise actual sliders, filters, desktop/mobile layout, mathematical endpoints, equal coordinate scale, and corruption failures before any badge appears.

**The first complete attempt failed.** After its mathematical checks and gallery replay passed, the browser runner accessed `document.documentElement.dataset` before the root existed. That caused a JavaScript `TypeError` and a Python JSON decoding error. The full command was rerun without editing the frozen source; attempt two exited zero. Both attempts and the failed logs are retained in [independent-reproduction.json](reports/independent-reproduction.json) and `reports/independent-attempts/attempt-1/`. The successful full run took 560.010 seconds; the failed run took 559.020 seconds.

The blind run also exposed a semantic display defect: without a checked equilibrium, the original planar renderer draws a default origin point and calls it an equilibrium. That label is false for the holdout. The four certified development-flow markers are valid; the radial and anisotropic origin points are established in their accepted verdicts. Passing the original eighteen runtime check groups does not prove the diagnostic fallback label correct.

The separate post-experiment companion fixes both concrete defects. Its display client draws a marker only from an accepted equilibrium formula or explicit accepted verdict data, preserving all four valid markers and removing the false holdout point. Its runner waits when the document root is absent. The new regressions reproduce the original false marker and original null-root `TypeError`, then verify the corrected behavior. The companion's twenty browser check groups pass, with the same 124 slider events and unchanged mathematical scene payload. Its builder and independent verification records are supplied in `postfreeze-renderer-correction/`.

The original frozen source and gallery remain intact. Neither companion correction is counted as successful blind transfer, and neither changes the holdout's diagnostic status.

## 8. Reproduction commands and trust boundary

From the extracted archive's parent directory:

```sh
python3 -m pip install -r q60/requirements.txt
python3 q60/reproduce.py
python3 q60/freeze.py verify q60/freeze-manifest.json
python3 postfreeze-renderer-correction/build_and_test.py
```

The Python dependency is SymPy 1.14.0; the measured runtime was Python 3.12.14. Full renderer execution additionally requires the local Slicer/QtWebEngine and offscreen Qt plugin documented in `q60/README.md`. The package downloads no browser. The original frozen runner retains its documented startup race; the companion uses the explicit guard. Partial reproduction flags are documented but were not used in the successful independent full run.

The checker is an independent finite mathematical program, not a proof-assistant kernel or a decision procedure for arbitrary nonlinear systems. Its trusted base includes Python, SymPy exact algebra, and the stated analytic theorem schemas. Raw divisions, powers, logarithms, and roots are domain-checked before cancellation. Generic symbolic nullspaces do not establish rank at every specialization; the actual stratum claims have additional checked guards. Complete critical-root enumeration rejects unresolved algebraic cases rather than silently omitting roots.

All plotted trajectories, contours, polylines, and decimal readouts are numerical diagnostics. Exact claims belong to the accepted witness, its domain, and the isolated verdict. The finite inference boundary, the unsuccessful blind transfer, the original display defect, and the startup retry are explicit parts of this resolution, not omitted failures.
