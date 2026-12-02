# Q97 resolution — canonical derivation, exact obstructions, and the limits of unrestricted synthesis

**Request:** Q97-request-01.  
**Verdict:** A total discovery compiler for arbitrary finite presentations cannot exist. Clone membership is insufficient by itself as an anti-table test. This bundle proves those boundaries, supplies exact corrected general theorems, and implements a complete, independently verified finite fragment. It does not describe that fragment as the unrestricted compiler requested in the original completion condition.

The full proofs are in [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cdc9c44817e1dbc341e64e60ad6bd4e2666/tools/engines/carrier_discovery/PROOFS.md), and every executable claim below can be replayed from the bundle. The accepted source/certificate formats are defined in [SCHEMA.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cdc9c44817e1dbc341e64e60ad6bd4e2666/tools/engines/carrier_discovery/SCHEMA.md).

## 1. What resolves the central question

The general structural invariant is **separation by admissible geometric observables**. Fix the native operation language, relation language and raw-domain law obligations. For a finite structure A, derive every homomorphism h:A→B into an admitted native structure B. Then A has a faithful realization in a finite product of such structures exactly when:

1. every two distinct source states differ under at least one h; and
2. every tuple outside a source relation is sent outside the corresponding native relation by at least one h.

The resulting coordinates are the evaluations

\[
\eta_A(a)=(h(a))_h.
\]

They are derived from the source semantics and native admission rules. No source names, domain labels, hand-selected coordinates or named geometric templates are used. For a finite source, at most one coordinate per distinct-state pair and per false relation tuple is needed. Consequently the obstruction is valid for **every finite product dimension**, not merely the dimensions searched in an experiment. See Theorem 4.2.

The same construction supplies a complete negative certificate. If every admissible h identifies a≠b, the source's finite positive operation/relation diagram implies x_a=x_b in every native target, while the source itself falsifies that implication. A similar clause witnesses a false relation that every target would make true. These are exact finite Horn obstructions, including the relational condition omitted by a kernel-only test. See Theorem 4.3.

For operation-only structures, the intersection

\[
\theta(A)=\bigcap_h\ker h
\]

is a congruence. The quotient A/θ(A) is initial among maps from A into subalgebras of products of the admitted targets. It is faithful exactly when θ(A) is equality. This universal property belongs to the quotient/evaluation image; it does not automatically belong to the larger ambient product. See Theorem 4.5.

These results concern faithful embeddings. To claim ambient law absorption, native targets must satisfy the requested laws on their entire raw domains. The executable profiles have an additional transfer theorem proving that condition, including their continuous intervals. The distinction is explicit throughout the bundle.

## 2. Three requirements that cannot be retained

### Clone membership does not rule out tables

Encode each state a by a standard vector e_a. Every finite operation can be implemented by

\[
F_b(x_1,\ldots,x_k)
=\max_{f(a_1,\ldots,a_k)=b}\min_i(x_i)_{a_i}.
\]

This uses only coordinate routing, min/max and constants. It is also an explicit encoding of the operation table. A uniform affine/Euclidean constraint defines the standard-vector raw domain, so every source equation can hold on all those raw states. Consequently membership in the combined geometric clone alone cannot exclude the encoding, and a finite T_none excluded from that entire clone cannot exist. Theorem 2.1 proves the construction for arbitrary finite operations and relations.

The request's necessary condition—every realized operation belongs to its declared intrinsic clone—can be retained. The counterexample refutes its sufficiency as an anti-table test; it does not refute every stronger admission policy. Likewise, it excludes T_none for the permissive mixed clone, not for every restricted native language.

The corrected executable policy restricts coordinate routing and native syntax. Its programs are bounded in size by arity, independently of source cardinality. The checker verifies that policy. It does not claim a universal semantic test for whether a formula originated from a lookup table.

### Arbitrary finite presentations do not admit a total discovery algorithm

A group has a faithful finite-strand permutation realization exactly when it is finite. Thus a terminating compiler deciding that native family for arbitrary finite group presentations would decide group finiteness, contrary to the Adian–Rabin theorem. This is a direct reduction, not an inference merely from an undecidable word problem. Theorem 3.1 gives the reduction and links the [translated original papers](https://arxiv.org/pdf/2208.08560).

The implemented source is an explicitly given finite model. The undecidability theorem does not apply to its finite-table decision problem, and is not used to excuse incomplete search within the declared profiles.

### Products and arbitrary combinations have different obstruction theories

Even separate product obstructions do not combine automatically: C_6 embeds neither in powers of C_2 nor in powers of C_3, but embeds in C_2×C_3. The correct combined kernel is the intersection of the family kernels.

Mixed native expressions are stronger again. The minimal example is NAND:

\[
\operatorname{NAND}(x,y)=1-\min(x,y),\qquad x,y\in\{0,1\}.
\]

NAND is excluded by each executable profile and every direct product of them, yet the displayed expression realizes it after the affine and order primitives are allowed to interact. Any claim covering “products or combinations” must specify which of these meanings is intended. See §§2 and 5.

## 3. Canonicality and the requested split/none examples

**T_split is the two-state unary involution.** It has native realizations on the interval [0,1], the two Euclidean endpoints, and the two perfect matchings on two strands. Their resource vectors, counting continuous axes, discrete endpoint axes and wire ports, are

\[
(1,0,0),\quad(0,1,0),\quad(0,0,4).
\]

All three absorb u(u(x))=x on every raw state and are Pareto-incomparable. The interval and matching domains are nonisomorphic even as sets. This example proves incomparability for the declared resources; it does not falsely infer that no canonical universal construction can exist. See Theorem 6.2 and `probes/10_split.*.json`.

**T_none is the two-state NAND algebra relative to the declared direct-product suite.** Its only two onto Boolean observations induce NAND or NOR. Neither function is a constant/literal, monotone lattice polynomial, or parity word. Thus no admitted observation separates the states. This is a complete all-finite-dimension obstruction and is minimal among nontrivial state sets. Formula above refutes extending the claim to arbitrary mixed primitives. See Theorem 10.1 and `probes/11_none.*.json`.

There is also an exact symmetry obstruction to a preferred minimum-dimensional choice. Three opaque states embed in a line, but a realization carrying every source permutation as a Euclidean isometry needs an equilateral triangle. For n states, full permutation symmetry forces simplex dimension n−1. The proof uses the rank of the centered Gram matrix. Minimum dimension, canonicality and initiality therefore remain separate concepts. See Theorem 6.1.

## 4. Structural forcing beyond the executable endpoint profiles

The proof file gives the following exact results, with explicit constructions or finite witnesses. They are not assertions that the Boolean-profile compiler implements all their ambient families.

| Structural input | Exact conclusion | Proof / executable evidence |
|---|---|---|
| Finite scalar-affine algebra | Every operation is constant, a selected argument or one common central reflection of a selected argument; a nontrivial reflection has at most one fixed state | Theorem 7.1 |
| Arbitrary finite operations and rational matrix-affine maps | The smallest operator-stable subspace generated by mixed-difference residuals gives a universal quotient; distinct quotient states are necessary and sufficient for faithfulness | Theorem 7.2; `theory_checks.py --linear SPEC.json` |
| Finite unary maps to linear orthogonal projections | Realizable iff all maps are idempotent and commute pairwise; joint eigenspaces construct rational coordinates | Theorem 8.1 |
| Rational squared distances | Euclidean iff the centered Gram matrix is positive semidefinite; rank gives minimum dimension, a negative quadratic value obstructs every dimension | Theorem 8.3; companion triangle/four-cycle checks |
| Finite lattice with literal min/max | Realizable iff distributive; join-irreducibles derive separating coordinates; failed distributivity gives a finite obstruction | Theorem 9.1; M_3/N_5 probes |
| Finite operation-only structure with coordinatewise real min/max polynomials | Realizability in any finite dimension iff the Boolean order observables separate states | Theorem 9.2 |
| Finite poset | Minimum real-chain coordinate count equals order dimension; S_m requires exactly m for m≥3 | Proposition 9.3; six-state S_3 probe |
| Exact projective collinearity/noncollinearity data | A finite polynomial system with vector dimension at most n characterizes real realization; real-algebraic decision is distinct from rational realization | Theorem 9.5; Fano field obstruction in Proposition 9.6 |
| Finite product/unit/inverse interpreted as literal matching operations | Faithful realization iff the source operations form a group; the regular action is the construction | Proposition 9.7 |

The companion also verifies that a nonmedial four-state operation is matrix-affine; a three-state reflection quandle has rational normal-line geometry; a product of two reflections can have order three; and operator-stability closure can destroy an initially faithful mixed-difference quotient. These examples test the scope of the general claims.

## 5. What the compiler and checker cover exactly

`engine.py` accepts only opaque finite semantics and equations. It enumerates every nonconstant Boolean observable and derives its induced operations. Native membership is then decided by exact normal forms:

- affine: endpoint constants and signed coordinate selections;
- Euclidean: endpoint reflections, selections and projections onto marked endpoints;
- order: the full bounded min/max term clone with endpoint coefficients;
- wiring: the full word-operation clone of S_2, with constants.

Relations are the precise conjunction languages in `SCHEMA.md`. Operations act separately in each coordinate. These are fixed native languages, not a user-supplied menu of candidate shapes. They are narrower than arbitrary matrix maps, arbitrary normal-line reflection configurations, arbitrary Galois closures, or all finite permutation groups.

The emitted certificate records every admitted observation, native program, strongest native relation, source-pair/nonrelation obligation, all-dimensional profile obstruction, absorbed-law set, and nondominated resource vector. The law ledger includes every supplied equation. For affine and order intervals, the checker proves native equations through symbolic normal forms; checking the encoded endpoints alone is not substituted for that argument.

`checker.py` was implemented independently. It uses no sibling imports, does not run the engine, and reconstructs the complete observable universe. The engine uses a subset-prefix coverage dynamic program; the checker uses a residual-obligation graph. Both compute every nondominated vector and its least sorted coordinate-ID witness. Neither scalarizes the resource vector.

The source parser rejects duplicate keys, noninteger numeric tokens, booleans in integer fields, unknown fields, malformed terms and false input equations. A resource failure produces an error, never an impossibility certificate. Large valid inputs can require exponential resources.

Use external source binding:

```bash
python3 -I engine.py probes/10_split.spec.json > derived.json
python3 -I checker.py derived.json --spec probes/10_split.spec.json
```

A certificate can authenticate its internal consistency, not which source a user meant. The adversarial suite therefore includes valid substituted-source certificates that pass unbound verification and fail against the original supplied source.

The executable schema supports one sort with at least two states, total operations, finite relations, and equations with exact marked parameters. It does not accept unspecified infinite models, arbitrary first-order specifications or arbitrary real-algebraic parameter syntax. The mathematical residual theorem covers multiple sorts, and the proof file explains the singleton boundary.

## 6. Observed verification results

The final isolated run of `test_suite.py --require-holdout` passed all **43 check groups**. Its full receipt is [receipts/final-tests.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cdc9c44817e1dbc341e64e60ad6bd4e2666/tools/engines/carrier_discovery/receipts/final-tests.json). The independent default replay returned:

```json
{"certificates":17,"freeze_files":47,"ok":true}
```

| Verification | Observed result | Replay |
|---|---:|---|
| Training certificates, with explicit expected profiles and frontiers | 15/15 | `python3 -I test_suite.py --require-holdout` |
| Hostile symbol renaming and reverse state reindexing | 15/15 | Same suite |
| Every two-state binary operation | 16/16 tables | Same suite |
| Checker copied to an otherwise empty directory | 3/3 certificates | Same suite |
| Adversarial verifier checks | 55/55 forgeries rejected; 11/11 positive controls accepted | `python3 -I forgery_suite.py` |
| Exact affine, reflection, lattice, metric, incidence and product examples | 21/21 groups | `python3 -I theory_checks.py` |
| Independent native-language audit | All 65,814 Boolean functions of arities 0–4 | `python3 -I review/review_checks.py` |
| Independent Pareto audit against exhaustive subset enumeration | 2,000/2,000 seeded instances | Same review script |
| Post-freeze hybrid holdout | 2/2 cases; attempt one | `python3 -I test_suite.py --require-holdout` |
| Frozen source/proof/schema/training bytes | 47/47 unchanged | `python3 -I checker.py` |

The 43 groups aggregate the detailed counts in this table; they are not 43 individual Boolean assignments. The standalone checker uses only the standard library, has no sibling imports, and contains no `assert` statements, floating-point literals or true-division operations. Its source and behavior audits are replayable in the bundle.

### Training probes

All source symbols and state indices were scrambled before synthesis. Names in this table identify the external experiment, not fields available to the compiler. A/E/O/W below refer strictly to the schema profiles.

| Probe | States | Positive profiles | Purpose |
|---|---:|---|---|
| Rectangular band | 4 | A, E, O, W | Multiple structural coordinate quotients and six Pareto vectors |
| Nonmedial matrix-affine operation | 4 | None | Restricted-profile rejection contrasted with the companion's faithful matrix-affine derivation |
| Elementary parity group | 4 | W | Genuine composition of two-strand matchings; constants and group equations |
| Dihedral reflection quandle | 3 | None | Restricted-profile rejection contrasted with exact normal-line Euclidean geometry |
| Distributive lattice | 4 | O | Derived meet/join/order coordinates |
| M_3 | 5 | None | Modular, nondistributive obstruction |
| N_5 | 5 | None | Nonmodular obstruction despite nonzero partial observations |
| Standard poset S_3 | 6 | A, O | Exact three-coordinate lower bound |
| Three-state parity incidence | 3 | W | Negative relation reflection, not merely state separation |
| T_split | 2 | A, E, W | Cross-family Pareto incomparability |
| T_none | 2 | None | Minimal product-suite obstruction |
| Rectangular band with retraction | 4 | A, E, O, W | Hybrid operation constraints |
| Empty relation and marked subset | 3 | A, E, O, W | Strongest relation conjunctions and negative tuples |
| Two constants with involution | 2 | A, E, W | Nullary interchange and affine constant compatibility |
| Ternary majority | 2 | O | Arity-independent native derivation and majority identities |

The convex/metric/incidence checks include genuine mathematical positive and negative examples in the companion: a finite strict barycentric obstruction, a rank-one Euclidean distance construction, a non-Euclidean four-cycle metric, and the field-sensitive Fano incidence obstruction. They are not relabeled as coverage of a general convex or projective solver.

### Blind post-freeze hybrid

The exact freeze manifest was created before a new agent designed either holdout. Its SHA-256 is:

```
51c4968da81f3b628a93a0d12d13fc2f7bf270f794c6d559fbabaa329eb95bc0
```

The agent recorded the constructions and predicted results before invoking either executable. It then ran the frozen engine once and the bound checker once on each finished source. No source or frozen file was repaired after observing a result. Full arguments, stdout, stderr, return codes and hashes are retained in [holdout/attempt-1.receipt.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cdc9c44817e1dbc341e64e60ad6bd4e2666/tools/engines/carrier_discovery/holdout/attempt-1.receipt.json).

| Holdout | New structural combination | Result |
|---|---|---|
| `h37` | Four-state rectangular band plus a bijective involutive automorphism | 14 observations; A/E/W realizable; O impossible; six Pareto vectors; all five equations absorbed |
| `h82` | Four-state majority operation plus antipodal involution and their interaction law | Zero observations; every profile and the combined product suite impossible; all six state pairs obstructed |

The positive holdout differs from the training retraction hybrid by the unary map's bijectivity and image size, which no renaming can change. The negative holdout has a ternary/unary signature absent from the training set. Its obstruction is structural: majority identities exclude literal/parity programs, while a monotone Boolean involution would have to be identity and then contradicts the interaction law q(x,c(x),y)=y.

The positive frontier is exactly

\[
(0,0,8),(0,1,4),(0,2,0),(1,0,4),(1,1,0),(2,0,0).
\]

The negative frontier is empty. Both first-attempt engine exits and both first-attempt checker exits were 0, with empty stderr. Subsequent independent replay also passed. The construction notes explicitly distinguish this recorded chronology from an externally authenticated timestamp or a cryptographic proof of ignorance.

## 7. Request audit and remaining scope

| Request component | Final disposition |
|---|---|
| Common model for the four geometric families | Defined, with the additional admission-policy data needed for a meaningful anti-table claim |
| Clone membership itself excludes disguised tables | Refuted by an exact construction for every finite algebra |
| Domain-independent structural forcing | Complete residual separation/Horn obstruction theorem, canonical quotient, naturality and finite dimension bound |
| Exact cross-family elimination | Proven under explicit native languages and operand roles; invalid extensions are refuted |
| Universal versus minimum-dimensional versus preferred realization | Separated by universal-property proofs, symmetry obstruction and T_split |
| Finite obstruction to all unrestricted primitive combinations | Refuted under the clone-only premise; minimal relative T_none verified for the declared product suite |
| Total compiler from every abstract specification | Refuted by the finite-presentation reduction |
| Complete finite compiler and independent standalone checker | Implemented for all inputs of the declared schema and profiles, subject to runtime resources; no search cutoff becomes an impossibility certificate |
| Cross-domain probes, blind holdout, adversarial rejection | Replayed with the counts above; broader companion examples are identified separately from core compiler coverage |

The completely characterized classes are the finite observable profiles, the stated finite scalar-affine and matrix-affine classes, commuting linear orthogonal projections, finite Euclidean distance data, distributive lattices under literal min/max, operation-only coordinatewise lattice-polynomial realizability, and the stated order/wiring categories. The real incidence theorem is an exact polynomial/decision-theoretic characterization, with no general quantifier-elimination implementation in this bundle.

The bundle does **not** close arbitrary rational incidence synthesis, every normal-line reflection configuration, arbitrary Galois-closure synthesis, arbitrary finite permutation-word algebras, every cross-sort native language, or arbitrary presentation-equivalence invariance. Some of these have separate known decision procedures or additional hypotheses; others require a different problem specification. They are not silently treated as eliminated cases, and they are not marked solved by the finite experiment.

Therefore the original unrestricted positive completion condition is not achieved and cannot hold with all its stated premises. The resolution is the explicit refutation plus the proved, executable replacement above.

## 8. Bundle replay

From a fresh extraction of the bundle, using Python 3.10 or later:

```bash
python3 -I checker.py
python3 -I test_suite.py --require-holdout
python3 -I forgery_suite.py
python3 -I theory_checks.py
python3 -I review/review_checks.py
```

No network access or third-party packages are required. The original request, complete proofs, schema, source files, training data, exact holdout receipt, review checks and verification receipts are included. No file needs the original working-directory path to replay.
