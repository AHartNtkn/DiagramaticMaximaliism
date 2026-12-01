# Q70 resolution: exact circuit and rational-SOS visual proof discovery

**Question:** Q70 / Q70-request-01.  
**Status:** **Closed.** The mathematical proofs, implementation, controls, cone exclusions, frozen holdout, and independent clean-extraction replay satisfy the stated completion conditions, with the explicit corrections and scope limits below.  
**Source freeze:** 22 files; SHA-256 manifest `1a7827907a7a2792e0bdbe6378c06b02d00044e01293560b0938f70aa385de77`.

## 1. Resolution and corrections

The package implements discovery from unlabelled sparse rational polynomials on either all of `R^n` or the nonnegative orthant. It constructs exact Newton geometry, discovers nonnegative circuits and coefficient allocations, finds rational Gram/SOS identities and rational-SOS multipliers, searches rational negative witnesses, and returns one of the five requested statuses. Every published positive proof or counterexample passes a separate isolated checker process. A bounded search or an exceeded checker envelope returns `unknown`.

Two mathematical corrections are necessary to resolve the request accurately.

1. **The proposed SOS-not-SONC example is incorrect.** The polynomial `(x^2-y^2)^2 = x^4+y^4-2*x^2*y^2` is a nonnegative circuit with midpoint weights `1/2,1/2` and circuit number 2. The replacement is `(x+y+z)^2` on `R^3`; Section 4 gives a full-cone separating functional, independently checked by `obstruction_checker.py`.
2. **Exponent containment does not absorb the coefficient inequality.** Motzkin with adverse coefficient 2 and with adverse coefficient `31/10` has identical Newton geometry, while one is strictly positive and the other is negative at `(1,1)`. The exact Q56 ledger distinguishes native barycentric facts from coefficient, parity, source-binding, and AM–GM obligations.

The status names specify a proof method. They do not assert that SOS and SONC form disjoint classes. Separate checked obstructions establish the actual incomparability claims.

Complete mathematical arguments, including all boundary cases, are in `PROOFS.md`. The circuit theorem has the primary provenance of Iliman and de Wolff [1]; the package supplies its own complete soundness proof and uses rational integer-power checking.

## 2. Exact circuit certificates and equality

For affinely independent outer exponents `alpha_j`, the checker verifies positive rational weights satisfying

\[
\sum_j\lambda_j=1,\qquad
\beta=\sum_j\lambda_j\alpha_j.
\]

For positive allocated coefficients `c_j`, define

\[
\Theta=\prod_j(c_j/\lambda_j)^{\lambda_j}.
\]

The checker does not approximate this number. With `D` the least common multiple of the weight denominators, it checks

\[
|b|^D\le\prod_j(c_j/\lambda_j)^{D\lambda_j}
\]

using exact rational arithmetic. On `R^n`, outer exponents must be even. An odd inner exponent requires the absolute-value bound for either sign of its coefficient. A positive even inner term is instead a nonnegative residual monomial. On the nonnegative orthant, non-even outer and residual exponents are permitted; only a negative inner term needs the circuit bound. These domain distinctions are checked rather than inferred from a picture.

Coefficient allocation is an exact polynomial identity. If two circuits use the same exponent, their coefficients are added and compared with the single input coefficient; no coefficient is duplicated by drawing the exponent in two triangles. Every exponent in the reconstructed polynomial is reconciled, including exponents absent from the input.

The checker derives an exact equality descriptor. For a tight adverse circuit, normalized outer monomials must agree and the signed tail must be nonpositive. These equations also retain the boundary case in which all outer monomials vanish. For a strict circuit bound, equality requires every outer monomial to vanish. Thus strict slack alone does not imply global strict positivity: `x^2+y^2-xy` still vanishes at the origin. A positive constant outer monomial excludes that boundary case, proving strict positivity for the Motzkin perturbation with coefficient 2. For a sum of nonnegative terms, the zero set is the intersection of the summand zero sets.

For rational SOS, the checked identity is

\[
d^2f=\sum_i w_i p_i^2,\qquad d\not\equiv0,\quad w_i>0.
\]

Division proves nonnegativity where `d` is nonzero, and polynomial continuity extends it everywhere. The equality descriptor has a separate branch `d=0 AND f=0`; a denominator zero does not automatically become a zero of the target polynomial.

## 3. Required controls and actual outcomes

The driver passes only the raw polynomial and explicitly disabled rules to the synthesizer. Benchmark names and expected labels remain in the driver. The independently replayed results are:

| Input | Discovery result | Additional exact evidence |
|---|---|---|
| Motzkin `x^4*y^2+x^2*y^4+1-3*x^2*y^2` | `proved_sonc` | One circuit, weights `1/3`, bound `27=27`; real zeros `(±1,±1)`; checked non-SOS obstruction. |
| Choi–Lam `x^2*y^2+y^2*z^2+z^2*x^2+1-4*x*y*z` | `proved_sonc` | Four outer exponents, weights `1/4`, bound `256=256`; zeros are sign triples with product 1; checked non-SOS obstruction. |
| Adjacent-triangle polynomial `F`, below | `proved_sonc` | Two actual adjacent triangles, two shared coefficients split `1+1`, and checked non-SOS obstruction. |
| Motzkin with adverse coefficient 2 | `proved_sonc` | Strict bound `8<27`; the checker derives an empty real zero locus. |
| Motzkin with adverse coefficient `31/10` | `counterexample` | Exact point `(1,1)`, exact value `-1/10`. |
| `(x+y+z)^2` on `R^3` | `proved_sos` | One rational polynomial square; independently checked global SONC separating value `-3`. |
| `(x^2-y^2)^2` | `proved_sonc` | Corrects the proposed separator; it belongs to both cones. |
| Motzkin with the SONC and polynomial-SOS branches disabled | `proved_rational_sos` | A nonconstant denominator and six exactly checked square numerators. |
| `M(x+1,y)` with all default rules enabled | `proved_rational_sos` | The rational fallback succeeds after the bounded SONC and polynomial-SOS searches fail; denominator `1+y^2`. |
| Robinson form `sum x_i^6 + 3*x^2*y^2*z^2 - sum_sym x^4*y^2` | `proved_rational_sos` | An additional development control with an exact multiplier certificate. |

Seven additional controls cover non-even outer exponents on the nonnegative orthant, the same inequality's failure on `R^2`, a positive odd tail, a strict circuit with a boundary zero, zero and positive constant polynomials, and the documented search-limit result `unknown` for `x^34`.

Across all **17 development controls**, the outcome counts are **10 SONC, 1 SOS, 3 rational SOS, 2 counterexamples, and 1 unknown**. The full inputs, certificates, checker-derived equality descriptions, and Newton geometry are in `results/`; `results/summary.json` records the exact counts.

### The required nontrivial triangulation

Use

\[
F=1+2x^4y^2+2x^2y^4+x^6y^6-3x^2y^2-3x^4y^4.
\]

Its Newton quadrilateral has vertices

\[
A=(0,0),\quad B=(4,2),\quad C=(2,4),\quad D=(6,6).
\]

The diagonal `BC` separates it into triangles `ABC` and `BCD`. Their respective inner exponents are `(2,2)` and `(4,4)`, each with weights `1/3,1/3,1/3`. The exact decomposition is

\[
\begin{aligned}
F={}&\bigl(1+x^4y^2+x^2y^4-3x^2y^2\bigr)\\
 &+\bigl(x^4y^2+x^2y^4+x^6y^6-3x^4y^4\bigr).
\end{aligned}
\]

Both circuit numbers are 3. Each coefficient 2 at `B` and `C` is allocated as `1+1`. The two triangles intersect exactly in their common edge and their union is the Newton quadrilateral. Because `F` has two negative coefficients, one adverse circuit plus nonnegative residual monomials cannot prove it; at least two circuits are required. Its real zero set is exactly `(±1,±1)`.

The geometry routine also reports general circuit covers separately from triangulations. It constructs exact hull vertices, classifies support exponents by parity and location, enumerates supporting facets in intrinsic coordinates, and produces pulling triangulations. The triangulation matching this certificate is selected explicitly in `results/geometry/adjacent_triangles.json`.

## 4. Exact cone separation

### Motzkin is not a polynomial SOS

The half-Newton support theorem forces every possible square factor to use only

\[
z=(1,xy,xy^2,x^2y).
\]

In any Gram identity `M=z^T Q z`, the exponent `(2,2)` arises only from squaring `xy`. Coefficient equality therefore forces

\[
Q_{xy,xy}=-3,
\]

contradicting positive semidefiniteness. The obstruction checker independently enumerates the complete half-Newton lattice basis before applying this argument; the proof does not merely reject one arbitrarily selected Gram basis.

For Choi–Lam, its complete half-Newton basis is `1,xy,xz,yz`, and no pair of these monomials has product `xyz`. Coefficient equations therefore give `0=-4`. For the two-triangle polynomial `F`, parity averaging and the validated zero `(1,1)` produce an exact linear inconsistency. The output includes rational linear-combination witnesses, independently replayed by tests without repeating elimination.

### An SOS outside global SONC

Let `S=(x+y+z)^2`. For any decomposition into globally nonnegative polynomials, every summand's Newton polytope lies in the target Newton polytope. Consequently any SONC summand for `S` would be a homogeneous quadratic circuit on two variables, or a nonnegative monomial square.

Define

\[
L(x_i^2)=1,\qquad L(x_ix_j)=-1\quad(i\ne j).
\]

A quadratic circuit has the form `a*x_i^2+b*x_j^2+c*x_i*x_j` with `|c|≤2*sqrt(a*b)`. Hence

\[
L(p)=a+b-c\ge a+b-|c|\ge0.
\]

But `L(S)=3-2-2-2=-3`. This proves nonmembership in the **full global SONC cone**, allowing arbitrary proposed summand supports. The argument does not apply to the enlarged orthant certificate rule, under which every monomial of `S` is already nonnegative.

These four exclusions are separately checked by:

```bash
python3 -I obstruction_checker.py obstruction_certificates.json
```

The full exact checked equations and witnesses are saved in `results/obstructions_checked.json`.

## 5. Rational-SOS discovery is exercised as a real fallback

The shifted polynomial `G(x,y)=M(x+1,y)` is non-SOS: an SOS identity for `G`, composed with `x -> x-1`, would give one for Motzkin. The default discovery run returns `proved_rational_sos` for this raw expanded polynomial. No assumption of SONC nonmembership is inferred from its failed bounded SONC search.

The algebra behind the discovered multiplier is

\[
(1+y^2)M=(1-x^2y^2)^2+[xy(1-y^2)]^2+[y(1-x^2)]^2.
\]

If the three square factors are `p_i` and `q=1+y^2`, multiplication by `q=1^2+y^2` gives

\[
q^2M=\sum_{i=1}^3\bigl(p_i^2+(yp_i)^2\bigr).
\]

Substitution `x -> x+1` gives the translated control. This denominator is strictly positive. A second proof in `PROOFS.md` uses `x^2+y^2`, whose zero at the origin demonstrates why the continuity argument and the separate denominator-zero equality branch are needed.

## 6. Q56 law-absorption conclusions

The analysis uses the exact pinned Q56 presentation-relative definitions [2]. It makes no claim that arbitrary pixels enforce an algebraic theorem.

| Mathematical fact | Native or external in the declared interface |
|---|---|
| Positive weights, sum one, and the generated point's relative-interior membership | Ambient for the native open-simplex barycentric constructor. Imported weights and exponent labels require exact external validation. |
| Uniqueness of weights | An affine theorem for affinely independent outer exponents; independence of imported exponents is checked. |
| Even outer exponents | Native only for a typed constructor `alpha=2*u`; generic affine shape does not establish parity. |
| Preservation of an input coefficient under the two sliders | Native to the budget-preserving slider operation; exported allocations are still reconciled coefficientwise. |
| Binding to the raw input, integer exponents, parity and coefficient identity | External checker obligations. |
| Circuit-number inequality and whether it is strict or tight | External exact rational-power comparison. |
| AM–GM and the passage from exponent identities to nonnegativity | The proved semantic theorem; convex containment alone does not supply it. |
| Equality, coordinate-zero strata, and adverse tail signs | Exact symbolic obligations derived by the checker. |

Thus the native construction does absorb affine mixture laws. It does not absorb the entire inequality merely by placing a point in a simplex. The two Motzkin perturbations provide a fixed-geometry counterexample to that stronger claim.

## 7. Q58 parallel-spatial result

The proved comparison concerns the containment subtask under explicit query interfaces, following pinned Q58 [3]. It neither hides preparation cost nor asserts measured human performance.

For `m` independently varied integer markers in a fixed even triangle, `PROOFS.md` constructs a family where deciding that every marker lies strictly in the triangle needs exactly **2m scalar coordinate reads** in the worst case. A single explicitly declared domain-independent **set-enclosure** query answers the same question. If only closed enclosure is available, a rational inset gives the same answer on all admitted integer markers.

For separate circuit panels with one selected panel per enclosure query, the conjunction instead needs `m` calls. Arithmetic bounds, parity, source binding, hull construction and rendering remain separately charged. A table interface given the same enclosure primitive loses the claimed disadvantage, as required by Q56's invariance principle.

Invertible affine layout changes preserve convexity, containment, barycentric weights and common-face incidence. They do not preserve apparent Euclidean symmetry, equal lengths or angles. The three-dimensional explorer view labels its projection, and validates incidence in the original exponent vectors.

## 8. AGE, geometric programming, and tropical scope

For positive coordinates `x_i=exp(z_i)`, divide a circuit's positive part by `x^beta`:

\[
H(z)=\sum_j c_j\exp((\alpha_j-\beta)\cdot z).
\]

The proof establishes `inf H = Theta`, with an attainable minimizing affine-balance solution. It proves convexity of `H` and log-convexity, and gives the relative-entropy identity

\[
\sum_j\lambda_j\log\frac{\lambda_j}{c_j/a}
=\log a-\log\Theta.
\]

For fixed circuit supports, the coefficient-allocation inequalities have geometric-programming form. The implementation searches a disclosed finite rational allocation family; it does not claim to implement a complete geometric-programming or AGE optimizer.

The exact tropical correspondence uses the normalized affine forms

\[
t_j(z)=\log(c_j/\lambda_j)+(\alpha_j-\beta)\cdot z,
\qquad \inf_z\max_j t_j(z)=\log\Theta.
\]

Dropping the normalization loses the entropy term. For Motzkin the unnormalized maximum gives threshold 1, while the circuit number is 3. The full proof states precisely which affine balancing identity is tropical and where the external AM–GM bridge is used.

## 9. Executable architecture and admitted limits

`synthesizer.py` performs exact rational linear algebra and polynomial arithmetic. It enumerates circuit supports from positive admissible input exponents, searches coefficient budgets, solves rational Gram systems using valid symmetry and zero constraints, checks PSD by exact elimination, and tries an explicit finite family of SOS multipliers. Its parser does not evaluate user code. Expansion is bounded before excessive multiplication.

`checker.py` imports only the standard library and no sibling module. It rejects malformed dimensions, duplicate exponents/JSON keys, unexpected certificate fields, incorrect barycenters, affine dependence, invalid parity, negative remainder terms, false coefficient identities, wrong counterexample values, zero denominators, and resource excess. The producer's separate isolated publication gate avoids emitting candidates outside this envelope; the replay driver rechecks the saved artifacts independently.

The discovery bounds are explicit: at most 6 variables, 64 terms, degree 32, 50,000 simplex trials per containment search, 4,096 support combinations, 10,000 allocations, a 28-monomial Gram basis, and 4,096 rational Gram-parameter assignments. The point grid, allocation ratios, and multiplier family are source-visible. The constructor uses one circuit per adverse input term and can miss decompositions requiring that term to be divided among several circuits. A failed search returns `unknown`.

The checker accepts a broader but bounded certificate language, documented in `SCHEMA.md`. No finite search here is asserted to decide arbitrary real polynomial nonnegativity, real SOS membership, or full SONC membership.

## 10. Offline explorer and verification coverage

`explorer.html` is one self-contained offline HTML/SVG file, with no remote fonts, scripts, or network requests. It provides the exact Motzkin coefficient controls, the two shared-coefficient sliders, Choi–Lam's disclosed three-dimensional projection, coefficient tables, rational probing, and raw/certificate JSON import and export. Its exact decisions use BigInt fractions; plotted pixel coordinates and the heatmap are display approximations.

The final pre-freeze replay passed:

| Gate | Reproduced result |
|---|---:|
| Python unit tests | 104 |
| JavaScript exact-state test groups | 44 |
| Actual inline-UI event transitions in the DOM harness | 15 |
| Development controls | 17 |
| Rule ablations | 8 |
| Separate isolated main-checker replays in the control/ablation driver | 25 |
| Independently checked cone exclusions | 4 |
| Saved development result JSON files reproduced | 77 |

The JavaScript groups include all 41 Motzkin slider settings, all 361 pairs of shared-coefficient slider settings, 17 Python-generated fixture cases, adversarial imported fields, and isolated Python replay of exported certificates. The Python suite includes the requested forged-circuit, wrong-barycenter, wrong-exponent and wrong-bound failures, together with source binding, domain errors, denominator-zero handling, resource exhaustion, manifest mutation, and archival replay checks.

The DOM harness executes the real inline scripts and their bound events. Generated SVGs were rendered and inspected. **Full browser/CSS layout and hit-testing verification was unavailable because there was no working Chromium executable.** That limitation does not affect the exact Node/Python state and certificate checks and is not reported as a completed browser test.

The eight ablations show the effects of removing SONC, multiple circuits, coefficient splitting, SOS, rational fallback, rational counterexample search, all positive provers, and every search rule. The relevant multi-circuit and fallback controls become `unknown` when the required mechanism is removed; removing SONC on Motzkin exposes a successful rational-SOS route.

## 11. Freeze and the first unseen non-SOS holdout

All 22 source/configuration/proof files were frozen at **2026-12-01 03:40:41.368286 UTC**, before the holdout was selected or encoded. The manifest digest is

```text
1a7827907a7a2792e0bdbe6378c06b02d00044e01293560b0938f70aa385de77
```

A separate worker with no conversation history selected the inequality after verifying that digest. The worker was instructed not to read the producer, its tests, the benchmark data/results, or the explorer source, and did not run the main solver. The fixed input was recorded at **2026-12-01 03:42:17.210107 UTC**:

\[
P(x,y)=\frac{22}{13}
+\frac{660275}{2106}x^4y^2
+\frac{8421875}{7488}x^2y^6
-\frac{67375}{468}x^2y^2.
\]

Its input-file SHA-256 is

```text
fc6dbfe966bddfe91ade7aa461d035d791c1abc1cb932c7850d4458497524aa4
```

This uses the new exponent triangle `(0,0),(4,2),(2,6)`, with weights `(2/5,2/5,1/5)` for `(2,2)`. It is a generalized circuit example with rational coordinate and coefficient scalings; it is not the exact Motzkin or Choi–Lam development input.

The **first frozen solver run returned `proved_sonc`**. The checker found `D=5` and verified exact equality of both sides of the power test:

\[
\left(\frac{67375}{468}\right)^5
=\frac{1388333780722015380859375}{22450667885568}.
\]

The source manifest verified unchanged before and after that run. There was no reselection or source adjustment for this trial. The separate non-SOS proof uses the complete half-Newton basis

\[
\{(0,0),(1,1),(1,2),(1,3),(2,1)\},
\]

which forces the Gram diagonal indexed by `xy` to be `-67375/468`. The holdout has equality points `(±3/7,±2/5)`.

`holdout/selection.json` records selection provenance and input binding; `SELECTION.md` gives the mathematical construction and its limitations. This is one isolated-worker post-freeze trial with a preserved transcript and hashes. It is not claimed to be an independently human-selected or statistically representative benchmark. The hash manifest proves byte equality relative to its recorded digest; the recorded event order supplies the temporal provenance.

## 12. Completion ledger and replay

| Requirement | Deliverable and evidence |
|---|---|
| Exact raw-polynomial discovery, Newton hull, rational simplices and allocations | `synthesizer.py`, `results/geometry/`, raw inputs, exact reconstructed certificates. |
| SONC/SOS/rational-SOS/counterexample/unknown distinctions | All five outcomes in the 17 controls, checked independently. |
| Circuit and splitting soundness, equality and denominator-zero proof | `PROOFS.md`, `checker.py`, derived equality descriptions and regressions. |
| Explicit Motzkin PSD infeasibility and both cone-separation directions | `obstruction_certificates.json`, `obstruction_checker.py`, `results/obstructions_checked.json`. |
| Non-SOS multi-circuit control with actual triangulation and split coefficients | `F`, its two circuits and independent Gram obstruction. |
| Q56/Q58 analyses, with declared geometric primitives and external obligations | `PROOFS.md` Sections 13–14 and this resolution Sections 6–7. |
| AGE/log-convex/tropical relationship without an invalid tropical shortcut | `PROOFS.md` Section 12. |
| Standalone isolated checker with no sibling imports | `python3 -I checker.py ... --problem ...`; copied-file isolation tests. |
| Unit, forgery, Node state, UI event and ablation tests | 104 Python tests, 44 Node groups, 15 DOM interactions, eight ablations. |
| Source freeze before fresh holdout selection and unchanged successful run | `freeze-manifest.json`, `evidence/freeze-record.json`, `holdout/selection.json`, `holdout/result.json`. |
| Reusable offline interactive explorer | `explorer.html`. |
| Complete terminology and schema | `VOCABULARY.md`, `SCHEMA.md`. |
| Independent clean-extraction reproduction | `evidence/independent-replay.md` and `evidence/independent-replay.json`; all required replay gates passed. |

To reproduce all recorded gates after extraction, run:

```bash
python3 replay.py
```

The replay checks source hashes, executes the Python and Node suites, regenerates development results into a temporary directory, compares all saved JSON files, checks the four cone exclusions, regenerates the holdout into a different temporary directory, compares its archived proof/check/geometry/result files, checks its non-SOS certificate, and verifies source hashes again. Python bytecode caches are omitted from the distributed archive.

### Independent clean-extraction result

A separate worker verified the audit archive hash, extracted its 121 files into a fresh directory with no Python bytecode caches, and ran `python3 replay.py` there. The command exited 0 and reproduced **104 Python tests, 44 Node groups, 15 DOM interactions, 17 controls, eight ablations, 25 isolated control/ablation checker replays, 77 saved development JSON files, four cone exclusions, and the holdout's SONC proof and non-SOS exclusion**. All 22 frozen hashes and all 121 archived file bytes remained unchanged.

The worker also copied only `checker.py`, a Motzkin certificate and its raw input into a separate empty directory. The isolated checker accepted the valid certificate and rejected a forged inner exponent changed from `(2,2)` to `(3,2)` with a false-barycenter error. The worker independently enumerated the holdout half-Newton basis and checked both the forced negative Gram diagonal and the saved rational linear contradiction.

The audited archive SHA-256 was `1534acb4fad8db030ae74396aa31c3c4cc352b83163214f848f957218bc8ac2f`. The final deliverable adds the audit evidence and this completion record; its frozen executable/configuration/proof bytes are identical. The separate audit documents preserve the actual commands, runtime versions, checks and archive-to-final distinction. No requested mathematical or executable completion item remains open.

## References

1. Sadik Iliman and Timo de Wolff, *Amoebas, nonnegative polynomials and sums of squares supported on circuits*, Research in the Mathematical Sciences 3, 9 (2016), Theorem 3.8. [Primary article](https://doi.org/10.1186/s40687-016-0052-2); [arXiv:1402.0462](https://arxiv.org/abs/1402.0462).
2. [Q56 law-absorption review at commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md).
3. [Q58 spatial-quality review at commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md).
4. [Conceptual framework at b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) and [visual-proofs guide at b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md).

Every mathematical assertion used for acceptance is proved in `PROOFS.md` or checked by the accompanying exact code. The cited papers establish provenance; they do not replace the supplied soundness and exclusion proofs.
