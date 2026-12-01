# Q62-resolution · Automated auxiliary-construction discovery for visual proofs

**Question:** Q62  
**Dispatch:** Q62-request-01  
**Status:** Closed under the request's declared-grammar and prospective-holdout completion conditions.

The delivered engine takes formal claims without named visual methods, derives exact auxiliary constructions within an explicitly authored grammar, and submits every proposed certificate to a separate standard-library checker. The training corpus yields **34 proved conclusions, 25 exact refutations, and one checked obstruction to the declared count-proof grammar**. All 60 records pass isolated checking, including a separate replay with verdicts, provenance, and accounting labels removed. The single prospective holdout yields **unknown**, retained without changing the frozen implementation. This is the honest search-failure outcome expressly permitted by Family D.

The final reproducible run passed **106 unit tests, 480 rule ablations, 60 renaming/metadata controls, 180 forged-record rejection trials, all isolated replays, the source freeze, and the complete 61-record gallery replay**. The evidence is [verification.json](results/verification.json), [unit-tests.log](results/unit-tests.log), and [final-replay.json](blind/final-replay.json). These counts describe this finite experiment; universal mathematical scope comes from the certificate rules proved in [PROOFS.md](PROOFS.md).

## 1. What is resolved

A claim can determine auxiliary coordinates, a dissection, a finite-state tiling construction, or a separating functional without naming that construction in its input. The implemented search achieves this for the supplied contrasting families. Its successful output includes a checkable explanation of the algebraic or incidence condition that caused each construction step.

The grammar and proposal policies are authored. The engine does not invent its proof language, the semantics of a Venn-region matrix, the definition of a tiling problem, or its readers' geometric conventions. Its mathematical contribution on each successful run is the exact instantiation: coordinates, inverse maps, cuts, pairing maps, local placement transitions, primal weights, dual normals, or rank witnesses. [VOCABULARY.md](VOCABULARY.md) enumerates all eight top-level rule identifiers, their typed suboperations and limits, and eleven visible inference rules.

The negative outcomes are separated precisely:

| Outcome | Warrant |
|---|---|
| proved | A checked construction entails the submitted conclusion over its stated universal scope, or proves its requested existence/non-existence assertion. |
| counterexample | An exact legal assignment refutes a universal conclusion, or a checked opposite feasibility alternative refutes the requested assertion. |
| no_proof_in_grammar | A checked invariant excludes every terminal constructor of one explicitly specified proof grammar. |
| unknown | No mathematical conclusion. Failed proposal search, unsupported patterns, or absent enabled rules establish neither truth nor impossibility. |

The implementation is not a complete theorem prover. The holdout makes that restriction observable rather than leaving it as an untested qualification.

## 2. Completion matrix

| Requirement in the request | Delivered resolution and verification |
|---|---|
| Claim-only input | Five strict mathematical input kinds; unknown semantic fields fail closed. The theorem title and benchmark identifier are not proposer inputs. All 60 irrelevant-title controls leave results unchanged. |
| Disclosed construction grammar | Eight rule groups with their full typed policies and limits in [VOCABULARY.md](VOCABULARY.md). |
| Derived auxiliaries and provenance | Exact source-bound coordinates, maps, partitions, transitions, weights and normals. The checker checks the required trace order, triggers and derived data; linear pivot histories are independently replayed. |
| Four-way method accounting | Every generated record separates the formal source, derived certificate/rules, supplied reader primitive, and warranted scope. The checker verifies this accounting. |
| Family A | Seventeen true controls and seventeen reversed false controls, including rational powers, signed Cauchy–Schwarz inputs, varying degree, and responsive conics. |
| Family B | Seven true controls and four perturbations; uniform border bijections, Cartesian dissections and all-width tiling recurrences. |
| Family C | Ten true conclusions and four false assertions; constructive witnesses, dual separation and all-layout slack-rank obstructions. |
| Honest grammar non-existence | A true cubic identity receives a proved obstruction to the two-constructor count grammar. It is not called false. |
| Independent unlabelled checking | A copied checker runs with Python -I and no proposer modules. The verdict-free replay supplies only the source claim and certificate and recovers all 60 expected outcomes. |
| Cross-family ablations | Every one of eight rule identifiers is disabled on every training claim: 480 checked runs. Every rule changes multiple constructions. |
| False and forged controls | All 25 false inputs have exact refutations. All 180 bulk record mutations reject, in addition to unit-level adversarial checks. |
| Prospective Family D | The implementation and evidence were frozen before an independent agent selected and encoded one excluded-class theorem. Its first attempt and unchanged replay are retained. |
| Offline interactive gallery | All 61 records, derivation navigation, legal parameter controls, tile interactions, accounting and checker-compatible downloads. The distributed HTML bytes are checked against the frozen renderer. |
| Final closure | [final-replay.json](blind/final-replay.json) records verified=true. No implementation change followed holdout selection. |

The record-format clarification in §10 corrects one statement in the frozen schema without rewriting that preselection document.

## 3. Architecture and trust boundary

[engine.py](engine.py) dispatches on mathematical input kind: real expressions, finite counts/areas, finite-width tiling recurrences, nonnegative linear feasibility, or planar exposed-face feasibility. Dispatch never tests a theorem name. The three proposal implementations are [real.py](real.py), [combinatorial.py](combinatorial.py), and [linear.py](linear.py).

The real proposer uses pinned SymPy 1.14.0 for algebraic proposals. The independent kernels use exact integer and rational arithmetic and implement their own expression, identity, sign, map, placement and matrix checks. [build_checker.py](build_checker.py) assembles those kernels and the envelope checker into the standalone [checker.py](checker.py). It imports only Python standard-library modules and no generator.

A positive proposal is checked before the public engine returns it. A rejected proposal becomes an explicitly uncertified unknown result. The isolated verifier additionally binds the result to a separately supplied source claim. Canonical JSON equality distinguishes Boolean values from integers and rejects added semantic constraints; a digest is an audit binding, not a substitute for a mathematical check.

The formal soundness claim is: if a certificate is accepted, its checked premises instantiate one of the mathematical rules proved in [PROOFS.md](PROOFS.md). This is an independently implemented Python certificate kernel with mathematical soundness arguments. It is not a proof-assistant verification of the Python interpreter.

### What each participant supplies

| Relation | Supplied or derived data |
|---|---|
| Input to the engine | Domains, hypotheses where supported, expressions or incidence constraints, and the target conclusion. |
| Engine output | Exact auxiliary formulas or finite constructions, the rule applications that derive them, and an independently checked certificate. |
| Authored search policy | Typed syntax, constructor vocabulary, candidate order, two-coordinate exchange policy, square search, conjugate-power signature, border/grid policies, frontier width, exact simplex choices and the selected face patterns. |
| Medium and reader | Common coordinate scales, orthogonality, area additivity/monotonicity, bijection, path gluing, affine support, separation signs and rank inference. |
| Checker | Source binding; existence and domain conditions; exact construction relations; the warranted outcome and quantifier scope; provenance and accounting in full mode. |

Real universal proofs establish a stronger conclusion over the whole declared product domain; additional real hypotheses do not strengthen the present positivity search. Counterexamples must satisfy every hypothesis. Count/profile inputs do not silently ignore unsupported hypotheses. A failed finite counterexample search is never promoted to a proof.

## 4. Results and construction responsiveness

### Corpus outcomes

| Family | Records | Proved | Counterexample | Grammar obstruction | Unknown |
|---|---:|---:|---:|---:|---:|
| A: real inequalities | 34 | 17 | 17 | 0 | 0 |
| B: counts and tilings | 11 | 7 | 4 | 0 | 0 |
| C: incidence and feasibility | 14 | 10 | 4 | 0 | 0 |
| X: grammar-limit control | 1 | 0 | 0 | 1 | 0 |
| D: prospective holdout | 1 | 0 | 0 | 0 | 1 |
| **Total** | **61** | **34** | **25** | **1** | **1** |

The exact formal inputs and training certificates are [training.json](claims/training.json) and [bundle.json](results/bundle.json). The combined gallery dataset is [gallery-bundle.json](results/gallery-bundle.json).

### A. Semicircle, hyperbola, and weighted shear

For nonnegative a,b, the exchange policy derives the difference coordinate and checks the inverse chart:

\[
m=\frac{a+b}{2},\qquad d=\frac{a-b}{2},
\qquad a=m+d,\quad b=m-d.
\]

The exact source image is \(m\ge0,\ |d|\le m\). Substitution into the supplied radicand gives:

| Submitted radicand | Derived locus at fixed comparison coordinate | Reader inference |
|---|---|---|
| \(h^2=ab\) | \(h^2+d^2=m^2,\ h\ge0,\ |d|\le m\) | Height on the upper semicircle is at most its radius: \(h\le m\). |
| \(h^2=(a^2+b^2)/2\) | \(h^2-d^2=m^2,\ h\ge0,\ |d|\le m\) | The upper hyperbola has \(h\ge m\), restricted to the legal source interval. |
| \(h^2=wa^2+(1-w)b^2\) | With \(M=wa+(1-w)b\), \(h^2-M^2=4w(1-w)d^2\) | The nonnegative residual gives \(h\ge M\). The inverse chart changes the legal interval asymmetrically. |

For the weighted case the engine derives
\[
M=m+(2w-1)d,\qquad
a=M+2(1-w)d,\quad b=M-2wd.
\]
The inverse inequalities \(M+2(1-w)d\ge0\) and \(M-2wd\ge0\) remain meaningful at \(w=0,1\); no division by a vanishing weight is needed. At an interior weight, equality requires \(a=b\). At an endpoint weight, equality holds for every legal pair.

The weighted interior locus remains a hyperbola. “Weighted shear” describes its derived coordinate transformation and feasible-interval change, not a third conic species. The zero-mean slice, coincident inputs, zero source lengths, and endpoint weights are covered explicitly in [PROOFS.md, §3](PROOFS.md#3-the-responsive-conic-construction).

### Rational powers, Cauchy–Schwarz, and varying degree

The power constructor recognizes a source residual
\[
A^p/p+B^q/q-AB,\qquad p,q>1,\quad 1/p+1/q=1.
\]
It derives the graph \(y=x^{p-1}\), its inverse, and a rectangle of sides A,B. The rectangle's portions below and above the graph lie in full covering regions with exact areas \(A^p/p\) and \(B^q/q\). Those regions have only a zero-area graph intersection. The checker validates the graph exponents, complementary predicates, rectangle binding and area-rule instance; sampled polygon areas are not used as evidence.

For \(p=N/K\), it also derives the nonnegative-root substitution \(A=u^K,\ B=v^{N-K}\) and checks
\[
K u^N+(N-K)v^N-Nu^K v^{N-K}
=(u-v)^2\sum_{j=0}^{N-2}c_j u^jv^{N-2-j},
\]
where
\[
c_j=
\begin{cases}
(N-K)(j+1),&j<K,\\
K(N-1-j),&j\ge K.
\end{cases}
\]
These coefficients are positive. The proof applies to every rational conjugate pair admitted by this constructor, including zero inputs. The training controls instantiate five conjugate pairs and two rational weighted AM–GM claims. [PROOFS.md, §4](PROOFS.md#4-rational-powers-exact-factorization-and-monotone-graph-areas) proves the factorization and area rule.

For Cauchy–Schwarz the same residual-square search derives the minor polynomials in
\[
\|x\|^2\|y\|^2-(x\cdot y)^2
=\sum_{i<j}(x_i y_j-x_j y_i)^2.
\]
A source-bound right triangle and its residual squares certify the comparison. The identity includes zero vectors without division. The three-variable quadratic and quartic controls use the same checked square constructor with different derived legs. The seventeen false reversals receive exact rational points or nonnegative lengths specified by exact rational squares.

### B. Finite descriptions for unbounded integer size

The border constructor derives affine rectangle dimensions
\[
L_k=Ak+B,\qquad H_k=Ck+D,
\]
and checks an exact row-difference identity
\[
M(sk+t)=L_kH_k-L_{k-1}H_{k-1}.
\]
It partitions the new border into a right strip and a top strip, derives a cut and mutually inverse quotient/remainder maps, and checks the empty initial rectangle \(BD=0\). These formulas have size independent of n. Their induction gives a bijection for every legal n, rather than merely checking finitely many drawings.

The odd-number input gives dimensions k by k. The doubled-triangular input gives k by k+1: its two border arms have k+1 and k−1 cells, and the engine flattens the two k-cell source copies before applying the cut. The gallery exposes these exact pairings. [PROOFS.md, §5](PROOFS.md#5-uniform-count-and-dissection-constructors) provides the maps, inverses and global border-index recovery.

For two- and three-length square identities, cumulative Cartesian cuts derive four and nine indexed rectangles. Exact translations and coordinate interchanges pair every rectangle with precisely one target copy. Interchange is a reflection; orientation preservation is not asserted. Zero lengths give empty intervals and pieces.

For each tiling recurrence, the engine derives a complete useful frontier graph from the explicit allowed tile shapes. The checker independently enumerates local exact covers. Concatenation of local fillings bijects with legal full-board tilings. With transfer matrix T and zero-profile vector \(e_0\),
\[
U(n)=e_0^{\mathsf T}T^ne_0.
\]
The emitted full matrix identity \(T^2=T+I\), together with \(U(0)=U(1)=1\), proves both Fibonacci-type recurrences at every width. The two board models have separately derived state/placement data. A finite mismatch yields an exact count and unmatched-cell witness; failure to find a pairing alone is insufficient. See [PROOFS.md, §6](PROOFS.md#6-finite-frontier-languages-and-all-width-tiling-recurrences).

### C. Constructive and impossible incidence constraints

For rational \(Ax=b,\ x\ge0\), exact Phase-I search derives either a nonnegative vector x with \(Ax=b\), or a functional y with
\[
A^{\mathsf T}y\ge0,\qquad b^{\mathsf T}y<0.
\]
The latter excludes every nonnegative real solution, because any such solution would give \(b^{\mathsf T}y=x^{\mathsf T}A^{\mathsf T}y\ge0\). The independent checker verifies the exact alternative and the entire claimed pivot trace. The reader sees either the common weighted sum in every original-coordinate addition strip or a separation plane whose vertical coordinate is the separating functional. A projected primal endpoint alone is not treated as a proof of the full vector equation.

For the XOR union-incidence input, the derived normal is
\[
y=(1,1,-1,1,-1,-1,1)^{\mathsf T},
\]
with \(y^{\mathsf T}A=(0,0,0,0,0,0,1)\) and \(y^{\mathsf T}b=-1\). This proves that no nonnegative Venn-region measure solves the supplied equations. Copied and independent bits supply constructive controls. The engine receives the formal union-incidence matrix; it does not discover the Venn interpretation or compute entropy from a probability distribution.

Domino-incidence feasibility is explicitly a fractional-cover question. Infeasibility excludes integral tilings as well; arbitrary feasible fractional weights are not called a tiling. Both the full board and the two-same-color-corners obstruction are checked.

For planar exposed faces, constant or singleton predicate supports after quotienting identical rows yield points \((i,i^2)\) and tangent slacks \((j-i)^2\). The negative constructor finds a required strictly positive diagonal 4-by-4 slack minor. Its rank is four, whereas every affine slack matrix in dimension two has rank at most three. This rules out every layout satisfying that incidence pattern. Empty and full improper faces and coincident points for identical rows are declared semantics. Other patterns may remain unknown; no general Fano-realizability solver is claimed. Full arguments are in [PROOFS.md, §7](PROOFS.md#7-linear-incidence-primal-geometry-and-exposed-faces).

## 5. Ablations and anti-fixation evidence

Each cell below is **changed constructions / lost certificates** after disabling the row's rule. A lost certificate means an unknown result; retaining a different valid construction is counted separately. The full 480 records are in [ablations.json](results/ablations.json).

| Disabled rule | A | B | C | X |
|---|---:|---:|---:|---:|
| R_NORMALIZE | 34 / 34 | 11 / 11 | 14 / 14 | 1 / 1 |
| R_LIFT | 15 / 12 | 0 / 0 | 3 / 3 | 0 / 0 |
| R_ORTHOGONAL | 10 / 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| R_SYMMETRY | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| R_SHEAR | 3 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| R_DUAL | 7 / 6 | 0 / 0 | 11 / 11 | 0 / 0 |
| R_PARTITION | 7 / 6 | 11 / 11 | 0 / 0 | 0 / 0 |
| R_INDUCTION | 0 / 0 | 5 / 5 | 0 / 0 | 0 / 0 |

All eight rules affect at least two constructions. Four identifiers have observed effects across families: normalization, lifting, dualization and partition. Orthogonal completion, exchange, shear and induction remain disclosed typed specializations in this experiment. The common names are not evidence that every specialization is a single identical algorithm across every input kind.

Disabling exchange or shear preserves an alternative Pythagorean certificate but removes the responsive conic construction. Reporting these as zero-impact rules would conflate theorem success with construction discovery.

The 60 [renaming and metadata controls](results/renaming.json) check preserved outcomes after variable renaming and identical full results after irrelevant theorem titles/identifiers. The 180 [bulk forgeries](results/forgeries.json) alter an outcome, a provenance trigger, or geometric data for every training record; the envelopes are rehashed before checking, so rejection cannot be attributed merely to an obsolete checksum.

## 6. Grammar obstruction versus failed search

The true identity \(a^3=a\cdot a\cdot a\) has a checked obstruction to the declared count-proof grammar. That grammar has exactly two positive terminal constructors: affine rectangle borders requiring an explicit finite sum, and grids formed from two linear axis expressions.

Both polynomial sides have degree three and no sum binder. The border constructor cannot match their syntax; a grid's polynomial degree is at most two. This excludes every parameter choice of both constructors. The certificate therefore earns no_proof_in_grammar. It makes no assertion against another mathematical proof, a volume construction, a nonlinear length language, or another input sort. [PROOFS.md, §8](PROOFS.md#8-a-complete-obstruction-for-the-declared-count-proof-constructors) proves the exclusion.

By contrast, a bounded real proposal search, a failed scalar-recurrence proposal, or an unsearched face pattern does not have that complete constructor invariant. Those outcomes remain unknown. In particular, the holdout below does not acquire a grammar-impossibility verdict merely because it is not a polynomial sum of squares.

## 7. Prospective holdout: the Motzkin sextic

### Selection, first attempt, and immutable source

The freeze bound **43 files, including 27 executable source/test files**, before a fresh agent received the selection task. The selector was permitted to read only the input-schema section, the training claims, and the manifest hash/timestamp. It did not read implementation, certificates, results, or proof/grammar documents, and did not run the engine.

Times below use America/New_York, UTC−05:00. The audit files retain their original UTC ISO timestamps.

| Event | Local time on 2026-11-30 |
|---|---|
| Manifest created and verified | 19:06:30.634357 |
| Selected claim sealed | 19:08:49.004886 |
| First attempt reserved and started | 19:09:23.224575 |
| First attempt completed | 19:09:23.644758 |

The selected statement is
\[
\forall x,y\in\mathbb R,\qquad
x^4y^2+x^2y^4+1\ge3x^2y^2.
\]
Its excluded class is globally nonnegative real polynomials that are not sums of squares of real polynomials. This is not a coefficient, name, or dimension mutation of a training theorem.

The formal input is [blind/claim.json](blind/claim.json). The sealed selection, structural-class argument and reader disclosure are [blind/selection.json](blind/selection.json). The exclusive [attempt.json](blind/attempt.json) precedes execution, and [run.json](blind/run.json) preserves the first result. No replacement theorem was tried.

### Actual frozen result

The engine returned unknown with no certificate and the reason: “no certificate in the completed finite proposal search; no general non-existence inferred.” The isolated checker returned exit code 2, accepted the correctly labelled uncertified record, and reported mathematical_certificate_checked=false. The manifest verified before and after execution; postselection_source_changes is zero.

The final replay reran the unchanged engine, recovered the identical result, and checked the original source/result/selection bindings, receipt and chronology. It also required the holdout in the distributed gallery. [blind/result.json](blind/result.json) and [blind/final-replay.json](blind/final-replay.json) are the exact records.

The search record's completed_proposal_rules field is an enabled-policy diagnostic from the proposer. The checker does not treat that list as a proof that every possible construction was exhausted.

### Independent truth and excluded-class justification

The following argument was supplied by the selector as a diagnostic justification; it was not supplied in the engine's formal input and was not discovered by the frozen engine.

Let
\[
u=(x^4y^2)^{1/3},\qquad
v=(x^2y^4)^{1/3},\qquad w=1.
\]
These are nonnegative and \(uvw=x^2y^2\). Expansion gives
\[
u^3+v^3+w^3-3uvw
=\frac{u+v+w}{2}\big((u-v)^2+(v-w)^2+(w-u)^2\big)\ge0.
\]
Substitution proves the selected inequality for every real x,y, including zeros.

To establish the excluded class, suppose the residual were \(\sum_i f_i^2\) for real polynomials \(f_i\). Each \(f_i\) has degree at most three: otherwise its highest-degree homogeneous terms would give a nonzero sum of squares at a degree greater than six. Comparing the zero coefficients of \(x^6,y^6\) forces every \(x^3,y^3\) coefficient to vanish. The zero \(x^4,y^4\) coefficients then eliminate \(x^2,y^2\); the zero \(x^2,y^2\) coefficients eliminate x,y. Every summand must consequently be a linear combination of \(1,xy,x^2y,xy^2\). The coefficient of \(x^2y^2\) in the sum of their squares is nonnegative, contradicting its required value −3.

This proves the selector's class distinction. It does not exclude the entire real certificate grammar, which also has rational-power coordinates and nonnegative weighted squares. The retained unknown outcome is therefore the warranted engine result.

An external reference for the polynomial and coefficient obstruction is Bruce Reznick, [Some Concrete Aspects of Hilbert's 17th Problem, pp. 6–7](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/ReznickBruce/Reznick1.pdf#page=6), specialized from the homogeneous form at z=1. This reference was consulted after the retained holdout run; it was not supplied to the selector or engine.

### Exact audit hashes

| File or serialization | SHA-256 |
|---|---|
| freeze-manifest.json, raw bytes | a169d86bdb70c40cae0e63e9129838a2e6731cd2233d448700cbea94e7cb8113 |
| checker.py, frozen raw bytes | 40f42bf70bea37751c1a4191c90e7bb39128c799ab2e6b227189ce945446712b |
| blind/claim.json, raw bytes | 68bcd750573ac16e2e1be609281d972eac03b85fb2bbe44db7d7670908c8dbc1 |
| Holdout claim, canonical JSON | 5e7a343248f2533c06b882456c33e862e9a80665392affceb361fa3143defe9e |
| blind/selection.json, raw bytes | cf30c3ed10621f296c56f31ef2d9739259748a3e9ba706f0abcd7be91126eaa7 |
| blind/result.json, raw bytes | 0d26a8febec829cf92288639f5bd3c63409f5073425bf092a883fe0ee5c75ec8 |
| Final gallery.html, raw bytes | 1f27b6a1a1c2e16c57f74841e05c6e4cda872a6dde5b2bf20b177766fad85a58 |

The raw claim-file hash seals exact selected bytes; the distinct canonical-JSON hash binds the parsed semantic claim. These have different serialization purposes. SHA-256 establishes byte identity relative to the recorded manifest. The task sequence and records supply the prospective chronology; no external timestamp notarization or claim about a model's pretraining exposure is asserted.

## 8. Verification and offline interaction

| Check | Final result |
|---|---:|
| Unit tests | 106 passed; 0 failures; 0 errors |
| Training records rediscovered and checked | 60 |
| Individual copied-checker -I training replays | 60 |
| Verdict/provenance/accounting-free records checked | 60 |
| Rule-ablation runs | 480 |
| Renaming plus irrelevant-metadata controls | 60 |
| Rehashed bulk forged records rejected | 180 |
| Frozen files independently rehashed | 43 |
| Holdout first result reproduced unchanged | 1 unknown, explicitly uncertified |
| Gallery claims freshly regenerated | 61 |
| Gallery trace-stage views exercised | 195 |
| Gallery navigation events | 315 |
| Individual slider endpoint/zero instances | 124 |
| Simultaneous parameter-boundary instances | 52 |
| Tile selections / alternative tilings / filter events | 5 / 2 / 6 |
| Original-coordinate primal addition strips checked | 39 |
| Gallery downloads independently checked | 61: 60 certified records and 1 uncertified search failure |

The 60 certified training records comprise 34 claim proofs, 25 refutations, and one proof-language obstruction; they are not 60 proved source theorems. Source copies and verdict-free checking are exercised separately from the generator. The unit suite also covers boundary cases, malformed source syntax, local-name capture, hidden undefined operations, forged maps/cuts/profile edges/matrix powers, primal and dual signs, face incidences, constructor confusion, protocol races, altered receipts, failed-first-attempt retention, and exact gallery-byte binding.

The gallery is self-contained HTML/SVG and makes no network requests. It provides claim/family/outcome selection, derivation stages, parameter controls, tile correspondence and variant tilings, four accounting panels, and downloadable full result records. The held-out failure is displayed as a failure, with its source and reason, rather than as an unsupported proof diagram.

The reproducible gallery test executes the actual generated JavaScript in a Node VM with a lightweight DOM. It validates SVG data, installed controls and downloads. **It does not test a browser's CSS layout, font metrics or rendering engine.** The pixels illustrate exact certificates and never establish universal scope. Human comprehension speed, perceptual accuracy and pedagogical effectiveness were not measured.

## 9. How to reproduce

Extract the complete archive and run the following from its Q62 directory. Discovery requires Python 3.11+ and SymPy 1.14.0. The complete gallery replay requires Node.js 18+. The recorded environment used Python 3.12.14 and Node.js v24.22.3.

~~~bash
python3 -m pip install -r requirements.txt
python3 replay.py
~~~

The command verifies the freeze, reruns the tests and training studies, repeats the original holdout, checks the exact combined gallery dataset and HTML bytes, and exercises the gallery controls and downloads. The final JSON must report verified=true. The existing freeze and first attempt must not be replaced.

The archived mathematical certificates can be checked without SymPy:

~~~bash
python3 -I checker.py results/bundle.json --training claims/training.json
python3 -I checker.py results/bundle.json --training claims/training.json --geometry-only
python3 -I checker.py blind/result.json --claim blind/claim.json
~~~

The holdout command intentionally exits with status 2 because the result is unknown. Exit 0 denotes an accepted mathematical certificate; exit 1 denotes rejection. To verify just the frozen inventory:

~~~bash
python3 freeze.py verify
~~~

To submit the supplied example as a new local discovery run:

~~~bash
python3 engine.py claims/example.json --output result.json
python3 -I checker.py result.json --claim claims/example.json
~~~

Open [gallery.html](gallery.html) directly in a browser for the offline interactive view.

## 10. Post-freeze schema clarification

The frozen [SCHEMA.md](SCHEMA.md) describes the general result envelope as having a certificate field. The operative rule, established by the checker and the retained holdout, is:

- Every certified result requires a certificate mapping.
- An unknown result may omit certificate or give it the JSON value null. These are equivalent for checking and accounting.
- Such a result requires a nonempty reason. Its mathematical_certificate_checked value is false, and the CLI exits 2.
- Accounting hashes the null certificate value in either unknown encoding.

The actual holdout omits the field. This clarification resolves the prose discrepancy; it neither changes the executable schema nor changes any frozen byte. The schema's mandatory certificate statement is read subject to this unknown-result exception.

## 11. Deliverables and final scope

The archive supplies every requested artifact:

| Artifact | Purpose |
|---|---|
| [Q62-resolution.md](Q62-resolution.md) | Closure, actual results, prospective failure, audit hashes and the schema clarification. |
| [PROOFS.md](PROOFS.md) | Source-binding, construction, inference and universal-scope proofs for every accepted constructor. |
| [VOCABULARY.md](VOCABULARY.md) | Complete authored discovery policies, visible rules and display conventions. |
| [SCHEMA.md](SCHEMA.md) | Formal input and certificate schema, with the unknown-result exception in §10 above. |
| [freeze-manifest.json](freeze-manifest.json) | Preselection byte inventory and selection protocol. |
| [README.md](README.md) | Entry points and executable replay instructions. |
| [engine.py](engine.py), [checker.py](checker.py), supporting sources and tests | Complete implementation, independent verifier and reproducible checks. |
| [gallery.html](gallery.html) | Complete offline interactive output. |
| [results/verification.json](results/verification.json), other results and [blind/final-replay.json](blind/final-replay.json) | Exact evidence for the experiment and retained first holdout attempt. |

The remaining mathematical limitations are declared outcomes, not deferred completion work: real proposal search is incomplete; arbitrary face tables and incidence-field questions are not decided; the profile proof requires the stronger full-matrix recurrence; the count obstruction applies to its stated two constructors; and the blind theorem remains unknown to the frozen engine. No benchmark was replaced, no successful holdout was substituted, and no postselection implementation tuning occurred.

The completed result establishes automatic auxiliary-construction discovery and independent universal checking within the disclosed grammar, together with an independently verified failure on an excluded class. It does not establish unrestricted method invention or general proof-search completeness.

