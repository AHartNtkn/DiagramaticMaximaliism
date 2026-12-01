# Substrate IR: exact executable scope

Schema identifier: `q83.substrate/1`. The executable specification is `checker.py`; it uses no sibling imports. All indices are zero based. A doctrine name and every record ID are labels, never dispatch instructions. Primitive tags select mathematical algorithms.

This IR verifies a finite/rational fragment. It does not certify a general geometric realization, classify table-free local rules, interpret arbitrary cones, or search all possible ambient media. In particular, entering a finite operation table as a native operation is a declaration of that interface; the checker does not prove that the operation is intrinsically spatial. This distinction prevents a table encoding from being silently certified as geometric law absorption.

## 1. JSON and scalar rules

The root is a JSON record. Duplicate JSON keys and floating-point JSON numbers are rejected. Integers are exact Python integers. A rational scalar is an integer or a string of the form `p/q` or `p`, using ASCII decimal digits, with integer numerator and positive denominator. Outputs use reduced rational strings with positive denominator, omitting `/1`. Boolean values are not numeric scalars. IDs are nonempty strings, unique within their list. Unknown fields in mathematical records are rejected. The optional `description` and root `provenance` fields are annotations with no mathematical force.

All sorts are finite, nonempty, and explicitly bounded. Empty equation systems are allowed; their variable count must be supplied. General quantified formulas over an unbounded class of finite models are not a supported primitive.

## 2. Root fields

| Field | Required | Meaning |
|---|---|---|
| `schema` | yes | Exactly `q83.substrate/1`. |
| `name` | yes | Display label. |
| `description` | no | Display annotation. |
| `laws` | yes | List of universally quantified finite equational laws. |
| `media` | yes | Nonempty list of explicit finite algebras, with optional metric/lens data. |
| `queries` | yes | Lists of distinct law IDs whose model classes and closures are requested. |
| `morphisms` | no | Finite homomorphisms on explicitly declared signatures. |
| `atlases` | no | Finite permutation transports on polygonal 2-complexes. |
| `systems` | no | Rational, integer, prime-field, or polyhedral feasibility systems. |
| `cochains` | no | Three consecutive graded modules and two differentials, with explicit chain/cochain direction. |
| `provenance` | no | Descriptive experimental provenance, not a certificate. |

Complete examples are the JSON documents in `fixtures/`; `make_fixtures.py` constructs only the four known inputs.

## 3. Laws and finite native algebras

A law has `id`, `variables`, `left`, and `right`, and optional `description`. `variables` is the ordered list of sort names for its universally quantified variables. Terms have exactly two constructors:

```haskell
data Term = Var Natural | Op Name [Term]
data Equation = Equation [(VariableIndex, SortName)] Term Term
```

The JSON encodings are `["var", i]` and `["op", name, term1, ...]`. A nullary operation is `["op", name]`. Both terms must have the same sort when the medium supports the signature. Syntactically malformed terms are rejected even if a referenced sort or operation is absent. An absent sort or operation makes the law unsupported for that medium; it does not make the law true.

A medium has `id`, `sorts`, `operations`, and optionally `metric`, `lens`, `extra_cost`, `description`. `sorts` maps each sort name to its positive cardinality; its elements are exactly the integers from zero through cardinality minus one. Each operation has `inputs` (ordered sort names), `output` (one sort name), and `table` (a flat list of output indices). For arguments `(a1,...,ak)` with input cardinalities `(n1,...,nk)`, the table index is the mixed-radix index `(...((a1*n2+a2)*n3+a3)...)*nk+ak`. A nullary table has one entry.

The checker evaluates every assignment of the law's variables. A false supported equation has its first lexicographic counterassignment reported. This is a countermodel to that equation in that medium, not a proof that no different medium realizes an unrelated subject.

`A` means the equation holds under every assignment in the explicitly declared native algebra. `U` means the equation is false or its signature is unsupported in this interface. This implementation has no local-rule calculus and no external law-enforcement calculus, so it does not claim to derive the fuller project tiers `L` and `E`.

For a query L, `models` lists precisely the supplied media satisfying every equation in L. `closure` lists the equations satisfied by every listed model. An empty model class therefore has every law in its closure; `empty_model_class: true` reports this vacuity explicitly. This finite-catalog closure is not logical consequence over every algebra or every geometric medium.

## 4. Finite morphisms

A morphism has `id`, `source`, `target`, `maps`, optionally `operations`, and optionally `description`. Endpoints are medium IDs. `maps` assigns an explicit function array to every source sort, with values in the corresponding target sort. `operations` selects source operation names to check; its default is every source operation. Signatures on the selected operations must match exactly.

The checker tests each operation-preservation equation on all source argument tuples. The result is a homomorphism of that declared reduct. It reports injectivity, surjectivity, and the laws whose symbols lie entirely in the checked signature. Surjective homomorphisms transfer those equations from source to target; injective homomorphisms reflect them. These finite maps do not automatically provide a transport functor for the separately supplied atlases or a chain map between separately supplied complexes.

## 5. Permutation atlases

An atlas has `id`, positive integer `vertices`, positive integer `degree`, `edges`, `faces`, and optionally `description`. Vertices are `0..vertices-1`. An edge record `[u,v,p]` assigns the permutation p of `0..degree-1` from u to v. Reverse transport is its inverse. Self-edges and duplicate undirected edges are rejected in this schema; longer loops are expressed as edge paths. A face is a list of at least three distinct vertices, closing from its last vertex to its first. Every boundary edge must exist.

Composition uses function order: transport along u→v→w is `p_vw ∘ p_uv`. The checker multiplies every face word. It constructs a deterministic spanning forest and tree transports h_v. For an edge u→v it records the residual `h_v^(-1) p_uv h_u`. It derives the orbits of the group generated by these residual permutations in each connected base region.

Statuses are `invalid_cocycle`, `nontrivial_holonomy`, and `trivial`. `effective` means that these labels extend to a finite covering of the stated polygonal complex. This follows from the explicit covering construction proved in `PROOFS.md`. It is false if a face relation fails. `trivial` means that a full parallel frame exists. Nontrivial holonomy does not negate effectivity. A parallel section is a different question: its selected fiber element must be fixed by every residual permutation.

The labels and spanning forest are computed certificates, not canonical coordinates. Gauge-invariant statements are validity, triviality, and the isomorphism class of the resulting action.

## 6. Arithmetic systems and certificates

Each system has `id`, `kind`, `A`, `b`, optionally `n`, and `modulus` exactly when `kind` is `modular`. A is an m×n matrix and b is a vector of length m. If m=0, n is required. If n is supplied otherwise, it must agree with every row length.

| Kind | Primal predicate | Infeasibility certificate |
|---|---|---|
| `rational` | Ax=b, x rational | yA=0 and yb≠0, y rational. |
| `integer` | Ax=b, x integer | Rational annihilator as above, or integer y and integer q≥2 with yA=0 mod q, yb≠0 mod q. |
| `modular` | Ax=b over the declared prime field F_p | yA=0 mod p, yb≠0 mod p. |
| `polyhedron` | Ax≤b, x unrestricted rational | y≥0, yA=0, yb<0. |

Integer and modular systems require integral A and b. Prime-field moduli are validated by exact trial division. Integer obstruction moduli may be composite. Integer nonnegativity constraints, arbitrary cones, semidefinite constraints, nonlinear polynomial predicates, and algebraic-number witnesses are not supported kinds.

A primal certificate is exactly `{"status":"feasible","x":[...]}`. A dual is `{"status":"infeasible","y":[...]}` with `"modulus":q` when modular. The checker evaluates the displayed equations and signs directly; it does not rerun Gaussian elimination, integer diagonalization, or Fourier–Motzkin elimination. Thus a solver defect cannot by itself make an invalid arithmetic certificate pass.

## 7. Graded complex windows

The `cochains` list is a historical field name for both chain and cochain windows. Each entry has `id`, `kind` in `rational|integer|modular`, `degree`, `direction` in `chain|cochain`, `previous`, `next`, `value`, `n_previous`, plus `modulus` for prime-field coefficients and optional `description`.

Let c=`value` have length m. `previous` is an m×n_previous incoming differential D; `next` is an r×m outgoing differential E. For `direction: cochain`, these are degrees d−1→d→d+1. For `direction: chain`, these are degrees d+1→d→d−1. Arrays for zero modules retain their dimensions through n_previous and the length of c.

First check ED=0 in the declared coefficient ring. Then compute Ec. If Ec≠0, the result has `class_defined: false`, reports the exact defect, and does not create a boundary-membership task. If Ec=0, a system with ID `cochain:` followed by the entry ID asks whether Dx=c in the same ring. Its certificate determines whether the class vanishes. The degree and direction remain explicit in the report. No class of the defect is used as a validity test.

## 8. Metrics, lenses, and Pareto audit

Metric data have `points`, `labels`, `charts` of equal positive length. Points are equal-length nonempty rational coordinate arrays. The metric is exactly L-infinity on the entire ambient rational vector space, with its real completion supplying the usual nearest-site perturbation geometry. Labels and chart IDs are integer or string values. Distinct labels require discrimination; multiple sites with the same label are alternative sites for that one task outcome.

The coordinate dimension is the number of stored coordinates, not affine rank. The scale R is the maximum pairwise site distance. The separation δ is the minimum distance over pairs with distinct labels; it is null if there are fewer than two labels. The supremal uniform open-ball nearest-label radius is δ/2. For at least two labels, μ=δ/(2R), with μ=0 when R=δ=0. A null margin is not silently replaced by zero.

`local_delta` and `cross_delta` minimize over distinct-label pairs with equal and unequal chart IDs, respectively. Null means that pair set is empty. The global minimum is the minimum of the defined values. `quotient_conflicts` lists distinct-label pairs at identical coordinates. The exact L-infinity packing capacity is `(floor(R/δ)+1)^d` for δ>0. The sharp unrestricted placement bound is `μ≤1/(2(ceil(N^(1/d))−1))`, computed by integer arithmetic. It is an upper envelope for placements with N distinct labels, not a promise that a law-constrained family attains it.

A finite lens has positive `views`, `get` indexed by source state, and `put` indexed by source state then view. Its checker evaluates GetPut, PutGet, and PutPut on all indices. It reports Get injectivity separately. A lawful product lens can have a noninjective Get.

Every Pareto row uses its absorption **set**, cost vector `[coordinate_dimension, point_count]` followed by nonnegative declared `extra_cost`, normalized margin, and the indicator that a declared lens satisfies all three laws. Missing metric data have cost `[0,0]` and null margin; such rows are incomparable with defined-margin rows. Absent lens data score zero. The binary lens score is this explicitly selected objective, not a universal measurement of information loss or pedagogical quality.

Dominance means absorption-set inclusion, componentwise nonincreasing cost, nondecreasing margin, nondecreasing lens score, with at least one strict comparison. Costs must have equal arity. Equivalent objective rows both remain on the frontier. Query frontiers restrict to media absorbing the query laws. Every frontier states `scope: supplied finite media only`.

## 9. Input binding, isolation, and trust boundary

Reports record SHA-256 of canonical JSON input. They repeat the complete structural summary and supply exactly one certificate for every declared or derived arithmetic task. The checker rejects extra, omitted, type-changed, or false structural claims. It uses type-sensitive JSON comparison and independently recomputes the structural facts. The producer reuses these deterministic structural routines; this is one trusted interpreter, not two independent Python implementations. The arithmetic certificate checks are independent of the solver. JavaScript independently recomputes the finite summaries documented by its test output.

`python3 -I checker.py input.json report.json` prints one JSON receipt and exits zero exactly on acceptance. The release tests copy only checker.py, input, and report to a temporary directory, so sibling imports cannot supply hidden verification logic. No source string from an input is evaluated as code.

Malformed input is rejected; there is no fallback to an unverified success status. Theoretical completeness of the four arithmetic algorithms is conditional on ordinary finite resources being available; their worst-case running time is not claimed polynomial. The freeze manifest authenticates the bytes tested after the freeze, but is not an externally signed proof of the experiment's chronology or of novelty relative to inaccessible prior documents.
