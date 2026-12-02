# Q99 resolution — Ambient inference, universal visual certificates, and exact limits

**Question:** Q99-request-01  
**Disposition:** The unrestricted positive specification is impossible. The general theory is resolved by explicit obstruction and soundness theorems. A complete implementation of an exact, policy-relative certificate system is supplied for a stated geometric fragment.

The formal arguments are in [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/PROOFS.md); the executable contract is in [SCHEMA.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/SCHEMA.md). The code, specifications, certificates, independent forgeries, freeze record, and blind holdout accompany this resolution. Run `python3 -I replay.py` from this directory to reproduce the verification.

## 1. What has been settled

The requested distinction cannot be an intrinsic property of final coordinates or of the extensional construction map alone. It can be an exact property of a **submitted construction derivation, fixed primitive interpretations, restricted observation and bridge languages, and checked universal proof obligations**. That is the distinction implemented here.

Three further corrections are mathematically necessary:

1. An omitted stratum does not imply a false theorem. A diagnosis promising a target counter-instance must actually verify one.
2. Infinite geometric bifurcation obstructs finite connected or suitably definable strata, not arbitrary profile partitions. A finite Boolean vocabulary always has finitely many truth profiles.
3. Unrestricted support and stratum minimization, and a total four-verdict classifier for arbitrary mathematical inputs, cannot be supplied. Their unrestricted versions decide undecidable problems. Finite proof and countermodel certificates can nevertheless be checked exactly.

These are proved results, not deferred research obligations. The implementation does not relabel a restricted solver as a general decision procedure.

### Requirement disposition

| Requested obligation | Resolution |
|---|---|
| General definition of ambient free inference | Fixed-policy definition, interpreted-isomorphism invariance, construction and bridge obligations; PROOFS Definition 4 and Theorem 5 |
| Absolute separation from post-hoc calculation | Impossible from the extensional map or unrestricted program semantics; PROOFS Theorems 1–3 |
| Rejection of declared answer rails and lookup displays | Implemented with checked pointwise display soundness and answer dependence retained through affine relays |
| Universal continuous scope | General finite-stratum soundness and effective semialgebraic boundary; exact rational cell and cone certificates implemented |
| Universal unbounded discrete scope | General successor-coverage theorem; symbolic integer-rectangle partition induction implemented |
| Missing degeneracy | Exact omitted-cell and later-integer counter-instances, with generic-cell or finite-prefix validity checked |
| Infinite bifurcation/non-stratifiability | Explicit continuous counterfamily and exact criteria relative to the admissible stratum class |
| Substrate-strength lower bound | Affine automorphism theorem, a normed-space countermodel, and exact affine-bilinear model certificates |
| Necessary ambient axioms | Semantic subset certificates, deletion countermodels, all inclusion-minimal and minimum-cardinality supports for successful real-family certificates |
| Minimal strata | Exact profile-fiber and connected-fiber minima; explicitly distinguished from minimum proof-schema count |
| Standalone verifier | `checker.py`: standard library only, no sibling imports, floats, `assert` statements, or domain-name dispatch |
| Four contrasting probes | Eight public candidates across continuous convexity, combinatorial induction, substrate strength, and hidden degeneracy |
| Blind post-freeze test | Four-file SHA-256 freeze, independent input authorship, and preserved first-attempt evidence |
| Adversarial rejection | Independent hand-derived baselines, fifty forged certificates, and copied-checker isolation replay |

## 2. Why the unrestricted definition fails

### 2.1 Equal maps can have different computational provenance

Let r be an allowed native constructor and let the target φ be true throughout its legal domain. Define s to call an oracle for φ and then return r on the oracle's true branch. For every legal θ,

\[
s(\theta)=r(\theta).
\]

The programs differ in prohibited oracle use but denote the same map. An extensional classification must give them the same answer, contradicting the demanded provenance distinction. Computing and discarding the oracle result gives another example. PROOFS Theorem 1 proves the obstruction.

Factoring through premise data does not fix it: the answer is itself determined by those data. If the premise map is injective, every map factors through its image.

Exact semantic oracle non-use for arbitrary programs is also undecidable. Given a machine M, a total constructor can simulate M for n steps, call the oracle only when termination has been detected, and return a fixed drawing. It avoids the oracle on every input exactly when M never terminates. PROOFS Theorem 2 gives this reduction and the diagonal termination argument. The primary sources are Church and Turing, listed in PROOFS §22.

The implementable conclusion is to verify a submitted derivation in a closed, interpreted construction language. That does not recover the author's earlier calculations, intentions, or every extensionally equivalent implementation.

### 2.2 An unrestricted bridge can do all the mathematical work

For any universally true φ, choose a constant drawing c and observable predicate \(c=c\). The ambient theory proves reflexivity, while

\[
(c=c)\Rightarrow\varphi(\theta)
\]

is semantically valid. An unrestricted semantic warrant therefore makes every theorem free in a trivial substrate. PROOFS Theorem 3 proves the collapse.

The bridge must be restricted and its dependencies exposed. Merely inserting a geometric axiom into a derivation does not establish necessity. Conversely, when the fixed background already proves the target, no additional axiom can be semantically necessary, even if a geometric proof is useful.

### 2.3 The four mathematical properties do not partition all inputs

A correct native construction with a true claim can have an invalid proof, a false minimum-support declaration, or an incomplete cover omitting only true instances. These do not automatically provide a post-hoc diagnosis or a target countermodel.

Defects also overlap: an oracle-generated display may omit a failing boundary and use an insufficient substrate simultaneously. A priority rule selects one diagnosis operationally; it does not make the mathematical properties disjoint.

The interface preserves the four substantive tags and adds:

- **`INVALID_CERTIFICATE`:** the checker rejected the submitted syntax or evidence.
- **`INCONCLUSIVE`:** the engine did not produce sufficient evidence for a substantive verdict.

Neither means that the target is false or that no other proof exists. PROOFS Theorems 9, 19, and 20 establish these distinctions.

## 3. The corrected general theory

Fix a policy

\[
K=(L_{\rm src},L_{\rm geo},B,A,\Sigma_{\rm native},\mathcal P,\mathcal B,\mathcal K).
\]

Its fields specify the subject and geometric languages, fixed background, nominated ambient axioms, interpreted native operations, observation language, bridge calculus, and sound checker. Let \(L(\theta,c)\) mean that c is a legal configuration for θ.

A policy-relative universal proof supplies an admissible construction derivation; totality

\[
\forall\theta\in\Theta\;\exists c\;L(\theta,c);
\]

an allowed observation p; an ambient proof

\[
\forall\theta\in\Theta\;\forall c\;[L(\theta,c)\Rightarrow p(\theta,c)];
\]

and a bridge in the restricted calculus

\[
\forall\theta\in\Theta\;\forall c\;
[L(\theta,c)\land p(\theta,c)\Rightarrow\varphi(\theta)].
\]

If necessary ambient contribution is additionally required, specify the goal and axiom units being measured, and provide a nonempty semantic support with countermodels. A geometric opcode appearing in a formula is not enough.

The definition is invariant under renaming and interpreted isomorphisms preserving the complete native interface and proof policy. It is not invariant under arbitrary replacement by extensionally equal code. Native operations are computations; the policy determines which computations are licensed as geometric construction.

### Continuous certificates

For \(\Theta=\bigsqcup_i C_i\), provide a legal representative \((\theta_i,c_i)\), observation truth there, and a proof that the required profile is constant throughout \(C_i\) over **every** legal layout. For arbitrary θ, coverage supplies a stratum, totality supplies a legal configuration, invariance supplies the observation, and the bridge supplies φ. The representative does not prove invariance. PROOFS Theorem 6 gives the full argument.

When the domain, construction graph, and observations all have effective semialgebraic descriptions, quantifier elimination and compatible cell decomposition supply finite exact analysis. The domain alone being semialgebraic is insufficient. Exact representatives may be algebraic irrational numbers. The implementation uses a smaller rational-cell language and does not implement full cylindrical algebraic decomposition. See PROOFS Theorem 12 and the Collins primary reference in §22.

### Unbounded induction

Let \(L_n\) be the legal configurations at n. Prove the base for every legal base configuration, preservation along a declared relation, and

\[
\forall c'\in L_{n+1}\;\exists c\in L_n\;R_n(c,c').
\]

Every legal successor must have a covered predecessor. Producing one good successor for each predecessor proves only an invariant on reachable configurations. For a deterministic constructor, checking its actual step \(\rho(n)\to\rho(n+1)\) provides the required coverage. PROOFS Theorem 7 supplies the induction argument.

## 4. Exact failures and non-stratifiability

### Missing strata and false targets are different

The triangle \((0,0),(1,0),(0,t)\) has signed double area t. A proof for \(t>0\) does not establish strict positivity on \([0,1]\): t=0 is a counter-instance.

Omitting t=0 from a certificate for \(t^2\ge0\), however, produces no false target. The certificate is incomplete while the theorem remains true. The implemented rejection requires an actual refutation at the omitted parameter; otherwise the engine remains inconclusive.

### Infinite bifurcation

On \([0,1]\), put g(0)=0 and, for \(1/(n+1)\le t\le1/n\), define

\[
g(t)=(-1)^n\left(t-\frac1{n+1}\right)\left(\frac1n-t\right).
\]

The pieces agree at endpoints. Their absolute values are bounded by one quarter of the squared interval width, proving continuity at 0. The zero set is

\[
\{0\}\cup\{1/n:n\ge1\}.
\]

Every connected stratum of the zero-sign fiber is a singleton, so infinitely many connected strata are required. A finite semialgebraic profile partition is also impossible: a semialgebraic subset of the real line is a finite union of points and intervals, so a semialgebraic subset of this zero set is finite. PROOFS Theorem 11 supplies the details.

The three arbitrary sign fibers nevertheless form a finite disconnected partition. The obstruction therefore concerns the specified connected or semialgebraic method, not every finite proof of every theorem about g.

For a fixed finite-valued profile h, the exact general criteria are:

- Arbitrary strata: minimum \(|h(\Theta)|\).
- Connected strata: minimum equal to the sum of connected-component counts of the fibers.
- Semialgebraic strata with finite profile image: a finite partition exists exactly when every fiber is semialgebraic.

Even the first minimum cannot be computed for arbitrary total computable profiles. A bounded-simulation profile can take one value exactly when a given machine never terminates and two values otherwise. A total minimizer would decide termination. PROOFS §§13 and 32 establish these boundaries.

### Substrate strength

The shear \(F(x,y)=(x+y,y)\) preserves every affine combination. It sends the Euclidean-perpendicular pair \((1,0),(0,1)\) to \((1,0),(1,1)\), whose dot product is 1. Thus pure affine observations cannot define parameter-free Euclidean perpendicularity. The argument must preserve the actual source premises; it cannot silently shear away a metric premise. See PROOFS Theorem 15.

A universal weak-theory countermodel uses \(\|(x,y)\|_1=|x|+|y|\) on the real plane. This satisfies the norm axioms by coordinatewise absolute-value inequalities. At \(u=(1,0),v=(0,1)\), the parallelogram-law sides are 8 and 4. Inner-product norms satisfy the identity by bilinear expansion. This verifies the complete weak structure and a refuting instance, rather than merely setting a Boolean symbol named “metric” false. See PROOFS Theorem 16.

## 5. Exact minima and their units

For fixed B, premises Γ, nominated finite A, and goal ψ, a support J satisfies

\[
B\cup\Gamma\cup J\models\psi.
\]

A proof from J and a countermodel for every deletion \(J\setminus\{a\}\) establish inclusion-minimality. They do not establish minimum cardinality among all supports. For cardinality k, rule out every nominated subset smaller than k.

The implementation supplies a stronger record: a proof or an actual rational countermodel for **every** subset of A. Successful outputs therefore give semantic minima among the nominated subsets, not merely minima among discovered proofs. No subset is declared insufficient because a proof search failed. The fixed background remains in force.

Unrestricted minimization cannot be total. For a one-axiom set A={ψ} and goal ψ, the empty set is the minimal support exactly when ψ is logically valid. The reduction can require the supplied support to be satisfiable by replacing ψ with \(Q\lor\psi\) for a fresh Q. A total minimizer would decide first-order validity. PROOFS Theorems 17–18 prove this.

Stratum minima require equally explicit units. For the fully calibrated midpoint family:

| Quantity | Value | Reason |
|---|---:|---|
| Uniform proof of the weak inequality | 1 | One nonnegative-square argument works for every parameter |
| Observation-profile strata | 2 | Positive versus zero gap; a disconnected positive fiber is permitted |
| Connected profile strata | 3 | Negative-parameter interval, zero point, positive-parameter interval |

The checker reports the last two and does not identify them with minimum proof-schema count. Its connected count uses every face-closure incidence, including higher-codimension intersections. PROOFS Theorem 27 proves the exact correspondence with connected components of the fibers.

## 6. The executable fragment

The real fragment fixes real arithmetic, affine operations on \(\mathbb R^2\), and a symmetric form

\[
G=\begin{pmatrix}g_{00}&g_{01}\\g_{01}&g_{11}\end{pmatrix}.
\]

Its entries are affine expressions in declared layout variables. It is not automatically positive definite or Euclidean. Optional ambient axioms are affine constraints on those variables. An indefinite matrix is a legitimate weak model when the declared theory has imposed no positivity restriction.

Native point coordinates are affine expressions in premise parameters. Observations may use coordinates, quadrance, signed orientation, signed rectangle area, and polynomial arithmetic. General executable code and nonlinear coordinate calculations are excluded. Answer-sign and sign-table operations are interpreted only for the sound post-hoc diagnosis and cannot certify a native theorem.

The source meaning is fixed by the observations and explicit comparisons. There is no arbitrary unverified implication that could hide the source theorem in a bridge. The syntax test that an observation mentions geometry does not establish an indispensable geometric contribution: that measurement could cancel algebraically. The positive tag is explicitly relative to the declared policy.

For real families, the checker reconstructs the complete product partition into open intervals and singleton cuts, including every boundary intersection. It verifies identities of the form

\[
f=\sum_i h_i e_i+\sum_j c_j s_j^2\prod_r g_{jr},
\]

where the equality assumptions vanish, coefficients are positive rationals, and inequality factors are nonnegative. Strict targets additionally require a verified strictly positive term. This proves the target throughout the cell; representative sampling does not establish invariance.

For integer families, it verifies symbolic endpoint order, a disjoint half-open rectangle partition, exact successor construction, identity inclusion of the old lattice set, the base count, and the uniform recurrence.

This code does not implement arbitrary semialgebraic domains, arbitrary norms, higher-dimensional substrates, general programs, arbitrary first-order theories, or unrestricted induction relations. Those scopes are addressed by the general theory and its boundaries.

Even the admitted expression language can state \((t^2-2)^2>0\), false only at \(\pm\sqrt2\). No rational counter-instance exists. A rational-countermodel-only search must not infer truth from its unsuccessful search. The tests verify that the engine remains inconclusive. Full real-closed-field methods could resolve this with algebraic-number evidence; the current engine does not claim to implement them.

## 7. Public probe results

The same implementation generated and independently checked eight envelopes. Exact outputs are recorded in [evidence/public-results.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/evidence/public-results.json).

| Candidate | Verified verdict | Exact result |
|---|---|---|
| Midpoint convexity | `CERTIFIED_FREE_THEOREM` | Gap \(h t^2\ge0\); minimum support size 1 with three alternative minima; 2 profile classes and 3 connected strata |
| Relayed sign rail | `REJECTED_POST_HOC_PLOT` | Sound sign display whose answer dependence survives an affine relay |
| Answer-sign lookup | `REJECTED_POST_HOC_PLOT` | Sound three-entry sign table followed by affine scaling |
| Strong Pythagorean substrate | `CERTIFIED_FREE_THEOREM` | Defect \(2t g_{01}=0\); unique minimal support is axis orthogonality |
| Weak affine-bilinear substrate | `REJECTED_INSUFFICIENT_SUBSTRATE` | Emitted matrix has entries \(g_{00}=g_{11}=0,g_{01}=1\); t=1 gives defect 2 |
| Collapsed crossing | `REJECTED_INCOMPLETE_STRATA` | Generic proper crossing is proved; t=0 makes both strict orientation tests zero |
| Square-shell induction | `CERTIFIED_FREE_THEOREM` | Exact old-square plus two-strip partition; four symbolic grid atoms; all n≥1 |
| Three-step polynomial deception | `REJECTED_INCOMPLETE_STRATA` | Agreement at n=1,2,3; at n=4 the actual count is 16 and the proposed count is 52 |

For midpoint convexity, the three minimum supports are separately \(h=1\), \(h>0\), and \(h\ge0\). The empty support is refuted by \(h=-1,t=1\). For the Pythagorean family, diagonal normalization is unnecessary: \(g_{01}=0\) alone proves the equality.

The induction verifies

\[
[0,n+1)^2=[0,n)^2\sqcup([n,n+1)\times[0,n+1))\sqcup([0,n)\times[n,n+1)).
\]

The added counts are n+1 and n. The old lattice set maps identically into the successor; half-open boundary ownership prevents double-counting the corner. The false formula is

\[
n^2+((n-1)(n-2)(n-3))^2,
\]

which gives 52 at n=4. These are exact checked witnesses, not visual estimates.

## 8. Verification and adversarial evidence

The semantic suite has **12 passing tests**, including all eight public candidates, a multivariate boundary-face family, renaming invariance, inclusion-minimal versus minimum-cardinality supports, exact parsing, and three necessary inconclusive outcomes.

The independent forgery suite has **60 passing checks**:

- Nine accepted hand-derived baseline certificates, including all eight public candidates.
- Fifty rejected mutations covering answer leakage, nonlinear coordinates, missing or duplicated cells, forged profiles, false strictness, incomplete supports, false countermodels, and invalid induction geometry, base, or step.
- One successful replay with `checker.py` copied alone into an otherwise empty directory.

Every mutation is sent to a fresh `python3 -I checker.py` process. The forgery suite imports neither the checker nor the engine. Its evidence is hand-derived. Results are in [evidence/forgery-results.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/evidence/forgery-results.json); the independent review is in [evidence/KERNEL_REVIEW.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/evidence/KERNEL_REVIEW.md).

Executed static checks found zero floating-point literals and zero `assert` statements in the core code. The checker imports only standard-library modules. The descriptive name is validated and echoed; it never selects proof rules.

Tests support implementation validation. Universal mathematical soundness follows from the stated interpretation and proofs in PROOFS Theorems 24–29. The kernel is not formally verified in a proof assistant, and review does not establish absence of every possible implementation defect.

## 9. Freeze and blind first-attempt outcome

`engine.py`, `checker.py`, `PROOFS.md`, and `SCHEMA.md` were frozen before the blind-author dispatch. The exact commitments are in [FREEZE.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/FREEZE.json). A fresh agent, given no parent conversation history, read only the frozen schema and freeze manifest. It did not inspect the code, proofs, public probes, tests, certificates, or execution results. It authored five new bare specifications and fixed their expected verdicts before execution.

The frozen engine and checker then ran **unchanged on attempt 1**. All five cases passed:

| Blind candidate | Verified outcome |
|---|---|
| Parallelogram identity, positive offset quadrance, and oriented-axis profile | Native universal proof; 9 canonical cells, 3 profile classes, 5 connected strata, unique minimum optional support `{scale_positive}` |
| Cubic sign lookup hidden behind a midpoint, two translations, and triangle orientation | Sound post-hoc plot; source signs −1, 0, 1 give observed values −3, 0, 4 |
| Three distinct points becoming collinear at a rational interior parameter | Omitted-stratum refutation at \(t=2/3\) |
| Lattice rectangle growing on all four sides | Native induction from n=0; five disjoint pieces and nine symbolic partition atoms |
| Coordinate median asserted to force equal bilinear side lengths | Full-theory substrate countermodel; the unforced cross term changes the two quadrances |

The continuous case ranges over all real t,u and all a>0, with Gram form aI. Its observations simplify to

\[
0,\qquad tu,\qquad a(1+t^2).
\]

The first and third prove the target conjunction. The orientation profile has three values. Its zero fiber is the connected union of the two coordinate axes; its four nonzero quadrants give four further connected fiber components. This proves the independently expected count five. Removing a>0 permits a=0, refuting strict positivity; hence the optional support is necessary.

The integer case is

\[
R_n=[-n,2n+1)\times[-2n,n+2)\cap\mathbb Z^2,
\qquad |R_n|=(3n+1)(3n+2).
\]

The old rectangle and four boundary strips partition its successor. Their added counts sum to \(18n+18\), matching the closed-form difference. At n=0 the count is 2. The checker field `induction_base` reports the starting index 0; the author's base-count fact is 2. These denote different quantities.

The preserved [holdout/FIRST_ATTEMPT.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/holdout/FIRST_ATTEMPT.json) records all five commands, exit codes, exact outputs, input hashes, certificate hashes, and core hashes before and after execution. It reports `PASS`, `passed: 5`, `total: 5`, and `core_unchanged: true`. The independent derivations are in [holdout/AUTHOR.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/holdout/AUTHOR.md); expectations and input commitments are in [holdout/EXPECTED.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/holdout/EXPECTED.json) and [holdout/INPUT_MANIFEST.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/free_visual_proofs/holdout/INPUT_MANIFEST.json).

The subsequent complete replay also passed all four verification groups: semantic/kernel tests, independent forgeries, public certificates, and blind holdout replay. The frozen hashes remained unchanged. The replay uses temporary output files and does not replace the first-attempt record.

This is independent post-freeze input authorship within the declared language. It is not blind discovery of an unknown input language. Hashes establish byte equality; the session record establishes the reported workflow. Neither is claimed as a cryptographic proof of author ignorance or externally attested chronology.

## 10. Reproduction and final status

From the extracted `q99` directory:

```sh
python3 -I replay.py
python3 -I checker.py --freeze FREEZE.json certificates/midpoint.cert.json
python3 -I checker.py certificates/square_induction.cert.json
python3 -I checker.py < holdout/certificates/collinear_rational_hole.cert.json
```

To audit a fresh specification in the declared language:

```sh
python3 -I engine.py probes/pythagorean_strong.json -o result.json
python3 -I checker.py result.json
```

A successful checker exit verifies its reported verdict, including a verified rejection of a candidate. The JSON tag distinguishes the mathematical outcomes. An engine exit of 2 is inconclusive and does not create a new certificate. The standalone checker can also be copied without its siblings and given an envelope on standard input; the forgery suite exercises that mode.

The original unrestricted positive demands have been refuted where they are impossible, and their necessary distinctions have been formalized. The stated restricted implementation, all eight public candidates, fifty adversarial mutations, and all five independently authored blind cases have been verified. General real-algebraic decision procedures, arbitrary proof-language discovery, historical provenance recovery, absolute geometric necessity, and unrestricted minimality are not claimed. Their absence is explicit in the mathematical disposition rather than left as an open implementation task.
