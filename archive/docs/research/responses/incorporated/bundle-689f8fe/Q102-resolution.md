# Q102 resolution: exact continuous auditing and automatic free proofs

**Status: Resolved for the exact symbolic declarations and finite construction policies specified in this package.** False unrestricted promises are corrected by explicit counterexamples and impossibility proofs; finite-language limits are stated separately from undecidability.

The complete implementation is in [engine.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/engine.py) and [checker.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/checker.py). The mathematical proofs are in [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/PROOFS.md), the input and certificate contracts in [SCHEMA.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/SCHEMA.md), and the pre-holdout source commitment in [FREEZE.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/FREEZE.json). All requested deliverables, development probes, first-run holdout records, and validation evidence are supplied together.


The package implements both requested modes over symbolic semialgebraic input: continuous candidate auditing and automatic premise-driven visual-proof synthesis. Candidates and claims admit any positive finite number of real coordinates and arbitrary finite polynomial degrees. The executable contracts use finite piecewise-rational map descriptions, finite declared gesture families, and a finite construction policy. Every accepted universal assertion is checked on its entire declared real domain, including lower-dimensional strata. The final blind holdout passed on its first execution, with 218 independently committed assertions and all 26 frozen file hashes unchanged. [SCHEMA.md §§1–4, automatic synthesis section; PROOFS.md §§1, 8, 15.]

## 1. Requirement closure

| Requirement | Implemented result and exact scope |
| --- | --- |
| Continuous symbolic candidates without hand discretization | `symbolic_candidate/1` declares ambient and legal loci, semantic polynomials, cues, repairs, views, and gestures using rational polynomials and finite rational-map branches. There is no state-table or executable-callback input. |
| Accidental cues versus universal invariants | Complete real-domain cue and warrant queries; exact all-time legal, semantic-preserving drag certificates; complete endpoint-refutation existence queries within each declared gesture family; bounded rational witness extraction with a distinct exhausted-search status. |
| Qualitative walls and degeneracies | Complete relative topological boundaries, complete commanded event loci for declared families, exact path events, and separately labelled coordinate-fiber witnesses. All dimensions are retained. |
| Continuous history and epistemic distinctions | Protocol-relative hierarchy proofs, exact supplied and automatically selected base-return witnesses, and a circle-cover example with a separate monodromy proof. |
| Multi-view repair compatibility | Exact coordinate or piecewise-rational projection equations, rational or real-algebraic failure witnesses, and separate projected-retraction range and fixed-point checks. |
| Conditioning, clearance, observation, quantization | Verified derivative/slack bounds; attained and unattained infimum analysis; exact observation-factorization and quantizer collision tests; task-distinct-pair separation. |
| Curved universal proofs and automatic synthesis | Target-independent native construction enumeration, complete sign-invariant CAD, exact counterexamples, every optional-axiom subset, and all inclusion-minimal nonvacuous supports. |
| Exact standalone verification and comparison | Standard-library engine and verifier with no sibling imports, floating-point arithmetic, `assert` statements, or probe-name dispatch; seven-coordinate, non-scalarized comparison of verified guarantees. |

The first seven rows are specified and proved in SCHEMA.md and PROOFS.md §§1–15 and Appendices D–E. The executable isolation and source restrictions are checked by `test_suite.py`; the comparison order is defined in SCHEMA.md §9. The finite baseline’s 21-coordinate profile appears in the request’s motivation. The implemented seven-coordinate order is explicit and does not claim to reconstruct that profile.

## 2. Continuous audit contracts

A candidate defines `M` and `C` by Boolean polynomial formulas, with the implemented legal set equal to their conjunction. Rational coefficients are exact data; quantified coordinates range over the reals. A piecewise-rational map must have a finite closed guard cover of its relevant domain, nonzero original denominators on every selected branch, and equal values on overlaps. Finite closed pasting proves continuity. Cancellation does not erase a pole: an original expression `x/x` remains undefined at zero. A repair additionally satisfies `R(M) ⊆ C` and `R(c)=c` on `C`. [SCHEMA.md §4.1; PROOFS.md §§1, 15.2.]

For each cue, universal truth `C ⇒ p` and semantic warrant `C ∧ p ⇒ meaning` are separate queries. A legal path with equal semantic values and unequal endpoint cue values refutes invariance on that semantic fiber. It need not refute the warrant implication. The segment and repaired-segment search enumerates endpoints within the declared rational height bound and verifies the whole time interval; legal endpoints alone do not establish a legal path. Its failure status states exactly that the bounded grammar supplied no witness. [SCHEMA.md §4.2; PROOFS.md §2.]

A declared family supplies `γ(u,t)` for controls satisfying `A(u)` and `0≤t≤1`. Its initial state is `γ(u,0)`; source-state coordinates can be among the controls. The engine proves definedness, continuity, and legality for every admissible control and time. Task preservation is checked separately. When only some controls preserve semantics, a refutation search imposes preservation for all times before accepting those controls. Refutation means cue true at the complete command’s start and false at its end. Interior contacts with equal endpoint cue values still appear in the complete event report. [SCHEMA.md, “Declared gesture-family schemas”; PROOFS.md Appendix E §§1–3.]

For a Boolean pulled-back cue `Q(u,t)`, an event means arbitrarily close opposite-truth times with the same controls. The implementation eliminates the neighborhood quantifiers exactly: the first nonzero time derivative of each polynomial atom determines its right-hand sign, while odd derivative order reverses the left-hand sign. All derivatives zero means that polynomial is identically zero for the fixed control. Finite Boolean composition yields the one-sided cue values. Disagreement on an available side detects precisely the events, including endpoint changes and isolated touches. Existential projection through `z=γ(u,t)` gives the complete commanded state locus. The codimension field means global `dim(C)` minus the reported stratum dimension. [PROOFS.md Appendix E §§4–8.]

The epistemic hierarchy uses explicit reader protocols: `E0` observes the current display; `E1` additionally records the unlabelled set of reachable observations; `E2` records labelled ordinary-command traces; `E3` admits coupled-view commands. Continuous semialgebraic examples prove each strict refinement. If `E1` instead records responses indexed by every command word, it already reconstructs the traces and the proposed `E1/E2` separation collapses. The executable certifies finite legal histories and observable base returns; a covering or holonomy conclusion requires the additional theorem supplied for the circle example. [PROOFS.md §4 and Appendix B.]

Linked views are validated continuous maps. The checker decides `πR=rπ` on all of `M`; failures retain exact states and unequal results. Successful commutation with a certified global retraction proves that the view map restricts to a retraction from `π(M)` onto `π(C)`. A noncommuting view is checked separately for fixing `π(C)` and mapping every `π(x)` into `π(C)`. Thus the curved counterexample uses two actual repairs, not merely an arbitrary continuous comparison map. [SCHEMA.md §6; PROOFS.md §6.]

Quantitative reports state their domain and quantity. Slack bounds concern the declared polynomial; they are not silently treated as distances to an unspecified forbidden set. Verified `h≥m>0` and `‖∇h‖²≤B` imply positive slack under perturbations of norm at most `ε` when `Bε²<m²` and the joining segment stays in the ambient domain. Branchwise Frobenius Jacobian bounds similarly certify repair Lipschitz bounds along ambient segments. Exact infimum queries distinguish empty domains, negative values, attained zero, unattained zero, and positive infimum; an optional lower-bound-set computation returns the exact finite algebraic infimum. [SCHEMA.md §7 and metric extensions; PROOFS.md §7, §15.2, Appendix D.]

Observation sufficiency is checked by `O(x)=O(y) ⇒ T(x)=T(y)` on legal pairs. Both implication directions are reported independently. Finite quantizers permit strict and nonstrict guards, merge equal-label guards, prove totality and unique output, and search for task-distinct pairs with equal labels. Their guards read candidate coordinates; factorization through a separately restricted observation is not assumed. Task separation uses precisely the legal pairs with unequal semantic polynomial values. [PROOFS.md Appendix D §§3–5.]

## 3. Automatic construction and full stratum coverage

The synthesis input supplies a claim, a parameter domain, layout variables, and a substrate policy. It supplies no construction program or stratum partition. Permitted point coordinates are affine expressions in premise parameters with coefficients from finite policy alphabets and a declared support bound. Native observations are coordinate selection, determinant orientation about the origin, and symmetric Gram quadrance; a finite depth of square and negation wrappers completes the grammar. Layout variables may influence the Gram matrix and ambient axioms, but not constructor coordinates. [SCHEMA.md, “Substrate policy.”]

The catalogue generator receives the policy before it receives any target. It enumerates every attainable observation polynomial and retains a permitted program for each distinct polynomial. Exact equality with the target supplies the interpretation relation. Deduplication preserves completeness because all subsequent wrappers preserve polynomial equality. Consequently, a true target outside this catalogue receives `REJECTED_NO_CONSTRUCTION`; it does not become a theorem merely because real-field reasoning proves it. Explicitly forbidden answer/oracle operations receive `REJECTED_POST_HOC_PLOT`. These are syntactic policy statements, not a claim to reconstruct the historical origin of polynomial coefficients. [PROOFS.md §10 and Theorem 15.]

One complete joint CAD fixes the domain, target, and every optional axiom on every cell. The full coefficient, reductum, and principal-subresultant projection handles degree drops and nullification; exact ordered-algebraic samples and Sturm isolation distinguish irrational sections. Every section and sector is retained. The algorithm then classifies all `2^m` axiom subsets from that same decomposition as proving, admitting a countermodel, or vacuous. It returns every inclusion-minimal nonvacuous proof support. A substrate-insufficiency verdict requires a matching native construction, truth under the consistent full catalogue, and a countermodel satisfying every retained active axiom. Mere grammar exhaustion does not establish insufficient substrate. [PROOFS.md §§8, 11, 15.1; SCHEMA.md, “Complete cell and support evidence.”]

## 4. Corrections required for a sound resolution

**Strict positivity at roots.** `(t²−2)²>0` is false at both `t=±√2`. Its nonstrict version is true everywhere, and its strict version is true on a domain excluding those roots. A complete certificate must retain both zero-dimensional sections. Likewise, `(y−x²)²>0` fails along the parabola despite holding off that curve. The executable returns exact counterexamples rather than certifying the requested false universal statements. [PROOFS.md §§8–9; probes 03 and 05.]

**Unbounded degree versus quantifier domain.** Every finite first-order formula over real polynomial equations and inequalities is decidable; allowing arbitrarily large finite degrees across inputs does not change that theorem. Integer Diophantine quantification and unbounded program histories introduce different boundaries. Hilbert’s tenth problem over the rationals is not invoked as a proved undecidability result. Rational SOS certificate verification is exact, but rational SOS search is not substituted for complete real-field decision. [PROOFS.md §§9, 13; references R1, R2, R5, R10.]

**Rational trajectories.** Rational input coefficients do not guarantee rational witnesses: `x²=2` has none. Even rational endpoints need not admit a nonconstant rational connecting arc. On the smooth genus-one curve `y²=x³−x`, the upper arc from `(-1,0)` to `(0,0)` is algebraic, while a rational parametrized arc would contradict Riemann–Hurwitz. The executable therefore distinguishes exact real-algebraic decisions from bounded rational trajectory extraction. [PROOFS.md §2.2 and reference R3.]

**One projection versus a product.** The repair `R(x,y)=(x,x²)` commutes with projection onto `x`, although its image is a parabola. A single commutation equation expresses constancy on projection fibers, not product decomposition. The product theorem requires both coordinate-view commutations and Cartesian ambient geometry. [PROOFS.md §6.]

**Pointwise versus uniform positivity.** On `0<x<1`, the positive slack `h(x)=x` has unattained infimum zero; `1+x` has unattained infimum one. The exact zero criterion is `∀ε>0 ∃x∈C: h(x)<ε`, together with nonnegativity and nonemptiness. A finite threshold quantizer also cannot recover a task with infinitely many attained values. [PROOFS.md §7 and Appendix D; probe 08.]

**Topological versus commanded boundaries.** A relative boundary describes nearby opposite-truth legal states. A permitted gesture may stay stationary on that boundary, making its commanded event locus empty. Conversely, isolated contacts can matter even when they are not codimension one. The package reports the full topological boundary, exact family events, and narrower fiber-adjacency witnesses separately. [PROOFS.md §5 and Appendix E; probe 09.]

## 5. Nine contrasting public probes

Each row is backed by the matching JSON files in `probes/` and `certificates/`, regenerated and checked by `test_suite.py`.

| Probe | Verified result |
| --- | --- |
| `01-continuous-cues` | The alignment cue is refuted by the exact segment `(0,0)→(0,1)` with preserved semantics; nonnegative squared norm is universal. |
| `02-repairs-and-pareto` | A repaired segment follows `(t,t²)`. The parabolic repair and valid projected repair disagree at `(0,1)`, producing view values `0` and `1`. The curve has attained zero edge slack; the product candidate has certified slack `1/2`. Their guarantee vectors are incomparable. |
| `03-irrational-strata` | Nonstrict and root-excluded strict square claims are free theorems. The unrestricted strict claim has exactly two failing root sections, with algebraic isolators. |
| `04-premise-synthesis` | The native quadrance claim is proved with minimal support `{metric_nonnegative}`. Dropping that axiom yields an exact countermodel. Forbidden answer syntax and an unavailable native cubic receive distinct rejection statuses. |
| `05-curved-degeneracy` | The squared parabolic residual is nonnegative. Its strict version fails on one-dimensional curved strata; a returned witness is `(-2,4)`. |
| `06-continuous-base-return` | An exact rational half-circle lift changes state from `(1,0)` to `(-1,0)` while the circle-squaring base returns to `(1,0)`. Appendix B proves its nontrivial covering monodromy. |
| `07-finite-dimension-and-rational-views` | A three-dimensional plane retraction commutes with a non-coordinate projection; a three-parameter square is automatically synthesized and certified. |
| `08-infima-observations-and-quantizers` | The open interval gives unattained infima `0` and `1`, a threshold collision, and zero unattained task separation. Continuous fibers admit an adequate finite task quantizer. Two separated task levels have exact squared separation `4`. |
| `09-declared-gesture-families` | A declared parabolic drag supplies a cue refutation. A controlled vertical family produces a complete one-dimensional commanded wall with endpoint strata. A stationary boundary family produces no events. Another family automatically yields an observable base return. |

The Pareto comparison uses seven coordinates: table-free syntax, ambient dimension, repair validity, certified commuting-view IDs, universal-cue IDs, verified margin lower bounds, and verified gradient upper bounds. It compares agreed contracts and units. Unknown numerical guarantees make dominance unavailable; they do not establish opposing advantages. Reported bounds are guarantees, not necessarily optimal clearance values. [SCHEMA.md §9; PROOFS.md §12.]

## 6. Completeness, verification, and reproduction

The declared finite family questions and complete CAD assertions are real-field decisions. The native catalogue search is exhaustive for its finite grammar. Neither statement extends to arbitrary algebraic path synthesis, unrestricted constructor programs, or unbounded gesture histories. PROOFS.md §3.1 gives a compact continuous-gesture simulation of counter-machine reachability. Observable base returns establish their stated endpoint relation; automatic covering recognition and full interactive equivalence are not claimed. Resource exhaustion is inconclusive, not a counterexample or an undecidability proof. [PROOFS.md §§3–4, 13, Appendix E §10.]

Before the fresh blind holdout, the integrated 112-test suite passed in isolated normal and optimized modes. The forgery suite rejected 29 attack cases in both modes, giving 58 rejections, while accepting 18 valid controls. Separate cleanroom execution accepted nine certificates in both modes, giving 18 acceptances. Attacks include illegal drags, altered task preservation, invalid root evidence, dropped strata, forged constructors and supports, false commutation, omitted commanded walls, hidden quantizer collisions, and modified inputs with recomputed digests. These counts concern pre-holdout validation only. [Runnable checks: `test_suite.py`, `forgery_suite.py`; final validation receipts accompany the completed package.]

The verifier recomputes the entire certificate from its input and requires canonical equality, including every evidence record. It runs without sibling imports and behaves identically under `-I` and `-I -O`. Engine and checker embed the same audited algorithm: independent execution is provided, not independently authored implementations or a formally verified proof kernel. Shared implementation defects remain a trust limitation. [SCHEMA.md §§1–3; PROOFS.md Appendix C.]

The earlier frozen package passed 295 archived checks and remains unchanged. A requirements review identified missing executable scope, prompting the expanded final package and a new freeze; the new freeze did not follow a holdout failure. Its manifest records 26 files, including the required engine, checker, proofs, and schema. Fresh blind inputs are tested only after that freeze, with their actual outcome recorded separately.

From the final package directory, these commands regenerate a public certificate outside the frozen directory and replay verification without modifying package files:

```sh
python3 -B -I engine.py probes/09-declared-gesture-families.json -o /tmp/q102-gesture-certificate.json
python3 -B -I checker.py /tmp/q102-gesture-certificate.json
python3 -B -I -O checker.py /tmp/q102-gesture-certificate.json
python3 -B -I test_suite.py
python3 -B -I -O test_suite.py
python3 -B -I forgery_suite.py
sha256sum engine.py checker.py PROOFS.md SCHEMA.md
```

The same engine/checker commands apply to every supplied probe and to new inputs satisfying the published schemas. A checked `COUNTEREXAMPLE` remains a counterexample; `ACCEPTED_CERTIFICATE` confirms the declared result and does not convert it into a theorem.


## 7. Final blind holdout: first-run result

A fresh agent received only the original request, final schema, and freeze manifest before authoring inputs. It generated a fresh seed, committed both input files and an independent expectation file, and then executed each engine input once. The four first checker invocations covered both certificates under `-I` and `-I -O`. The immutable first-run receipt records **218 passing mathematical assertions, zero failures, and zero changed frozen files**. The assessment adapter was written after execution; neither the input nor the expectation files were revised. [holdout/GENERATION.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/GENERATION.json), [holdout/expected.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/expected.json), [holdout/FIRST_RUN.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/FIRST_RUN.json).

### Fresh candidate pair

The candidates are the continuous graphs `y=5x²` and `y=7` in the plane. Their residual task polynomials have the same legal task value zero. The accidental cue is `x≤2/11`; nonnegative vertical clearance is universal on both graphs.

| Obligation | First-run result |
| --- | --- |
| Continuous accidental-cue witness | The curved candidate supplies `(t,5t²)`, from `(0,0)` to `(1,5)`, with constant residual task value. The raised graph supplies the straight segment `(t,7)`. |
| Genuine repair noncommutation | The curved repair and the projected retraction `y↦max(y,0)` disagree at `(0,1)`, giving `0` and `1`. Both retraction laws are certified. |
| Declared-family event | The complete command `(2t,20t²)` has its sole cue event at `t=1/11`, at state `(2/11,20/121)`. Its higher-speed time parameter is distinct from the builtin drag's event time `2/11`. |
| Observable base return | For base `2x−x²`, the command gives `4t(1−t)`, which is nonconstant and returns to zero; observation `x` changes from `0` to `2`. |
| Exact clearance infima | Declared slack `h=y` has attained infima `0` and `7`. The gradient bound squared is exactly `1`; the raised graph's supplied perturbation `1/2` is certified safe. |
| Non-scalarized comparison | The raised graph dominates through its commuting-view set and verified margin bound. The other five comparison coordinates are equal. |

The exact candidate certificate retains 44 algebraic evidence queries. Both candidates deliberately audit a single achieved task value zero; this holdout makes no task-value-diversity claim. [holdout/certificate-candidates.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/certificate-candidates.json).

### Fresh claims and substrate countermodel

The claim variables are ordered `(v,u)`, with parameter domain `u≥0`. The engine synthesizes a native determinant followed by squaring for

\[
(u+13-v^2)^2\ge0.
\]

The nonstrict claim is `CERTIFIED_FREE_THEOREM` with empty ambient support. The strict version is `COUNTEREXAMPLE`. Both receive complete coverage of 14 active CAD cells. The four falsifying strata are the two curved branches `u=v²−13` and the two endpoint states `(v,u)=(±√13,0)`, with dimensions one and zero. The engine's concrete rational counterexample is `(v,u)=(-5,12)`.

The second policy uses native quadrance

\[
(\lambda-5)(w+3/5)^2,\qquad w\ge0.
\]

With only the cap `λ≤7` active, the verdict is `REJECTED_INSUFFICIENT_SUBSTRATE`. The unique inclusion-minimal support is the omitted floor `λ≥5`. Every one of the four optional-axiom subsets is classified. The emitted countermodel `(w,λ)=(0,3)` satisfies the retained cap and gives target value `−18/25`. The separately precommitted countermodel `(0,4)` gives `−9/25`; the receipt distinguishes these two assignments. [holdout/certificate-claims.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/certificate-claims.json).

### Freeze and provenance

The final freeze manifest SHA-256 is:

```text
62adc1022d0432a1eb68687ab5ba5642ebeb18b91ea637566357007ee6a6b587
```

The first-run receipt SHA-256 is:

```text
41076ad63fa8f9d5510818e39637d680d771410aa4208074fee75befc6d4a3c0
```

The recorded provenance establishes separate-agent blindness, input/expectation commitment before execution, and local byte continuity. It does not claim external timestamp notarization or a cryptographic proof of historical noninspection. The earlier immutable validation checkpoint, including its 295-check first-run receipt, is preserved in `prior-freeze/`; the final package entry point is this report.

## 8. Final verification ledger

| Gate | Observed result | Replay evidence |
| --- | --- | --- |
| Integrated normal suite before holdout | 112 passed; nine development probes; no package-byte mutation | [INTEGRATED-PREFREEZE.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/evidence/INTEGRATED-PREFREEZE.json) |
| Integrated optimized suite | 112 passed under `-I -O`; final freeze checked; no package-byte mutation | [INTEGRATED-OPTIMIZED.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/evidence/INTEGRATED-OPTIMIZED.json) |
| Final integrated replay | 112 passed, including both fresh holdout inputs and both checker modes; no package-byte mutation | [FINAL-REPLAY.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/evidence/FINAL-REPLAY.json) |
| Adversarial certificates | 29 cases × two modes: 58 rejections; 18 valid-control acceptances | [FORGERIES.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/evidence/FORGERIES.json) |
| Checker alone in an otherwise empty directory | 11 certificates × two modes: 22 acceptances; 11 byte-identical stdout pairs | [CLEANROOM.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/evidence/CLEANROOM.json) |
| Final blind first run | 218 precommitted assertions passed; attempt 1; zero failures | [FIRST_RUN.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/holdout/FIRST_RUN.json) |
| Frozen bytes | All 26 files unchanged | [FREEZE.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/66bfb576a14b41901648a8fec8ecb9912e9a8fb2/tools/engines/symbolic_auditor/FREEZE.json) and the final receipts |

The complete certificate collection records 12 candidate audits, 13 claim results, two Pareto comparisons, two rational cone checks, and 191 exact query records, counting each of the eleven certificates once. These are verification records, not finite input-state tables.

The holdout's independent mathematical assessment is also reproducible without rerunning either engine or checker:

```sh
python3 -B -I holdout/assess.py --replay
```

`PACKAGE-SHA256.json` inventories every delivered file except itself. The archive preserves all required source, proof, schema, probe, forgery, freeze, and holdout files. There are no unfinished implementation steps in the supported contracts. Unsupported constructor languages, undeclared command closure, arbitrary rational-path synthesis, and unbounded generated histories retain the explicit boundaries proved above.
