# Q105 input, certificate, native grammar, and verification schema

Policy: `q105.structural/1`. Source: `q105.spec/1`. Certificate: `q105.certificate/1`.

This is a structural construction policy, not an exhaustive search policy for all admissible geometric programs. `unsupported` diagnostics do not mean nonexistence. The reported Pareto frontier is complete only for the finite list of constructions emitted in that certificate.

## 1. Running the compiler and verifier

Python 3.10 or later is sufficient. All dependencies are the Python standard library and the supplied local `.py` files. No installation, network access, or third-party package is needed.

Run from the extracted `Q105` directory:

```sh
python3 engine.py probes/s4.spec.json > s4.new.certificate.json
python3 checker.py probes/s4.spec.json s4.new.certificate.json
python3 -m unittest discover -p 'test_*.py' -v
python3 theory_checks.py
```

The compiler prints JSON to standard output. The checker prints a JSON confirmation and exits zero on success. Invalid input or a failed certificate raises `ValueError` in the Python API; the command-line entry points report an error and exit with status two.

To regenerate opaque examples and measurements:

```sh
python3 test_suite.py --benchmarks regenerated_probes --stress
```

That command constructs every probe, compiles it, independently verifies it, and writes its source, certificate, and `BENCHMARKS.json`. It is an ordinary mathematical test and measurement run. There are no hashes, manifests, provenance assertions, or reproduction-by-byte checks.

Python APIs are:

```python
from engine import compile_spec
from checker import check

certificate = compile_spec(specification)
verified = check(specification, certificate)
```

`check` returns `True` or raises `ValueError`. It never invokes discovery. Its five `verify_*.py` dependencies are independently written verifier implementations, not imports of the corresponding discovery modules.

## 2. Source JSON

A complete two-state example is:

```json
{
  "schema": "q105.spec/1",
  "elements": ["r7", "q2"],
  "operations": [
    {"symbol": "w9", "arity": 1, "table": [1, 0]}
  ],
  "relations": [],
  "equations": [
    {
      "variables": 1,
      "left": ["op", "w9", ["op", "w9", ["v", 0]]],
      "right": ["v", 0]
    }
  ]
}
```

The five top-level fields shown are required, with no additional source fields. The element list has 2 through 64 distinct nonempty strings. Its positions, from zero to n−1, are table indices. Operation and relation symbols are nonempty strings, distinct across the signature. Their spelling is never used as mathematical evidence.

Every operation and relation record has exactly `symbol`, `arity`, and `table`. Operation arity is 0, 1, or 2; relation arity is 1, 2, or 3. A k-ary table has nᵏ entries, ordered lexicographically. The address is accumulated by `address = address*n + argument`. A nullary operation has a one-entry table.

Operation outputs are integer indices in `[0,n)`. Relation values are integers `0` and `1`; both true and false tuples are explicit. JSON booleans are not accepted as mathematical table entries. Decimal and exponent-notation JSON numbers are rejected. All mathematical input numbers have integer JSON syntax.

Each equation has exactly `variables`, `left`, and `right`. There are 1 through 4 variables. A variable term is `['v',i]`; an operation term is `['op',symbol,term0,...]` with the declared arity. Each side has depth at most 16 edges. The combined recursive node count of the two terms is at most 256, counting repeated subterms each time they appear in the JSON tree. The compiler and checker use this same bound independently.

Every supplied equation must be true under every source assignment. A false equation makes the input invalid. Every emitted encoding must absorb **all** supplied equations on its full native domain; equations cannot be dropped to improve a result.

There is no input field for a group name, preferred field, expected coordinates, coordinate pool, source family, certificate, dimension, or test identifier.

## 3. Certificate layout

The root certificate fields are:

| Field | Meaning |
|---|---|
| `schema` | `q105.certificate/1` |
| `policy` | `q105.structural/1` |
| `scope` | Literal statement that constructions and exclusions are verified and the frontier ranges only over emitted candidates |
| `structure` | The operation-congruence and relation-lifting report |
| `families` | Reports keyed by `affine`, `lattice`, `groups`, `projective` |
| `cost_axes` | `['stored_scalar_ports','declared_scalar_arithmetic_budget']` |
| `frontier` | Sorted identifiers `family-key:index` into the reports’ candidate lists |
| `phase_runtime_ns` | Integer elapsed nanoseconds for structural analysis and each family pass |
| `runtime_ns` | Integer total compiler elapsed nanoseconds |

Timings are observations made with `perf_counter_ns`. The checker verifies their types and nonnegativity; it does not certify that an elapsed time recurs or independently authenticate timing claims. They do not affect Pareto dominance.

Every family report has `summary`, `candidates`, `obstructions`, and `notes`. Notes may be explanatory strings or structured diagnostics. They are not mathematical exclusion certificates. A missing positive candidate is never a certificate of general impossibility.

### Common positive-candidate fields

| Field | Meaning |
|---|---|
| `family` | One of `matrix_affine`, `chain_lattice`, `permutation`, `orthogonal`, `projective` |
| `domain` | Exact native domain descriptor, specified below |
| `dimension` | Actual stored scalar-port count d, with 0<d<n |
| `coordinates` | n rows of exactly d scalar entries; row a encodes source index a |
| `operations` | One native descriptor for every source operation, in source declaration order |
| `relations` | One native descriptor for every source relation, in source declaration order |
| `absorbed` | Exactly `[0,...,number_of_source_equations−1]` |
| `proof` | Family-specific derivation and law certificates |
| `cost` | Two nonnegative integers under the common objective below |
| `barrier` | The exact compression and native-policy assertions below |
| `structural_cost` | Additional checked geometric accounting for group/projective candidates, when present |

Every native operation/relation descriptor repeats `symbol` and `arity`. A symbol cannot be omitted, substituted, or assigned to a different signature position. Coordinate rows are verified to be distinct; projective rows additionally use canonical normalization.

Rational scalars are reduced pairs `[numerator,denominator]`, where the denominator is positive. The canonical rational zero is `[0,1]`. Finite-field scalars and chain/permutation entries are integers. No floating-point mathematical value is used.

The barrier record is exactly:

```json
{
  "strict_compression": true,
  "complete_distinct_port_indicator_bank": false,
  "native_program_policy": "q105.structural/1"
}
```

The bank assertion has the complete n-state, n-distinct-port meaning in `PROOFS.md`. It follows from d<n. It does not forbid every Boolean coordinate or every truncated simplex. Native syntax and full-domain equation checks are separate required conditions.

## 4. Structural report and relational lifting

`structure.kind` is `selected_si_separating_family`. Fields are:

- `n`: source size.
- `complete_congruence_lattice: false` and `all_meet_irreducibles: false`.
- `principal_congruence_count`: the number of distinct nonzero principal operation-congruences, independently recomputed by the verifier.
- `factors`: at most n−1 quotient records.
- `meet`: `[0,...,n−1]`, certifying that the listed congruences intersect in equality.
- `relational_lifting`: one diagnostic for each source relation.

Each factor gives `congruence`, a length-n list of canonical equivalence-class indices; `avoid_pair`, two separated source indices; `monolith_pair`, their distinct quotient indices; `quotient_size`; and `operations`, the induced quotient operation tables.

The quotient is certified SI by checking that every nonzero principal quotient congruence identifies the reported `monolith_pair`. This implies that every nonzero congruence does. The checker also independently verifies congruence compatibility, quotient tables, and separation of all distinct source indices.

For an r-ary relation R and the quotient maps q_i, `factorable` means exactly

\[
R=\bigcap_i(q_i^r)^{-1}(q_i^r[R])\quad\text{as subsets of }A^r.
\]

`strong_quotients[i]` records whether the individual quotient satisfies the stronger saturation equality `R=(q_i^r)^−1(q_i^r[R])`. `projection_cardinalities` gives each weak image’s size. If `factorable` is false, `witness` is an r-tuple of source indices outside R whose image passes every weak quotient relation. If it is true, `witness` is `null`.

These are operation-congruences with explicitly checked relational diagnostics. They are not advertised as arbitrary strong relational SI quotients. The quotient report does not automatically admit a native product encoding or claim that its scalar-port sum meets the compression bound.

## 5. Universal affine information and scalar-affine candidates

The affine pass always computes five universal quotients, in order Q, F₂, F₃, F₅, F₇. The domain descriptors are `{'kind':'Q'}` and `{'kind':'Fp','p':p}`.

Each `summary.affine_quotients` entry has `domain`, `base_index` (zero), `dimension`, `kernel_rank`, `kernel_basis`, `coordinates`, `collisions`, and `faithful`. The basis is the reduced row echelon basis of the **least** operator-invariant defect subspace in K^(n−1). `collisions` lists all equivalence classes of source indices with equal quotient coordinates and at least two indices. Universal `dimension` is not a minimum-dimension assertion.

A `forced_collision` obstruction gives its field, a distinct `pair`, `universal_dimension`, `full_collapse`, and a `proof` with `kind='least_invariant_kernel'` and the kernel basis. The independent checker reconstructs the least kernel in a different homogeneous formulation. A submitted larger invariant kernel is not accepted.

Positive candidates use the full domain Kᵈ and the native expression

\[
F(x_1,\ldots,x_k)=c+\sum_i\lambda_i x_i.
\]

The serialized operation kind is `matrix_affine`, with `offset` c and one d×d matrix per argument in `matrices`. Every matrix must be scalar. Over Q its scalar coefficient is an integer in `[-2,2]`; offsets may be arbitrary exact rational vectors. Over Fₚ coefficients and offsets are residues. There are at most two nonzero input terms per output row.

Native relation kinds are `true`, `false`, and `equal` (binary vector equality). The positive source’s universal input operators must all be scalar; a faithful nonscalar quotient receives `unsupported_basis_optimization`. This avoids basis-dependent sparse-matrix admission.

Proof kinds are:

- `universal_quotient`: explicit identity projection on the faithful scalar quotient.
- `scalar_projection`: an onto separating functional over Q; minimum dimension one.
- `free_scalar_projection`: base-p digit coordinates when the universal kernel is zero; minimum dimension is the least d with pᵈ≥n.

Each proof has `projection` and `universal_dimension`. `minimal_dimension` is optional and is present only when justified by the rational one-dimensional construction or the finite-field cardinality lower bound. Other successful finite-field scalar outputs make no minimum-dimension claim.

Full-domain laws are checked by exact affine coefficient comparison, not by assignments from the source image alone. General affine-kernel optimization and arbitrary native affine predicates are outside the implemented positive pass.

## 6. Minimum chain-lattice candidates

The lattice summary gives `recognized` and `lattices`. Each lattice record identifies the chosen meet/join operation symbols, `distributive`, and its `join_irreducibles`. Distributive records also give the verified `minimum_dimension` for the lattice reduct.

The native domain is

```text
{'kind':'chain_product','lengths':[l0,...,l(d-1)]}
```

Coordinate i ranges over integers `0,...,li−1`. Here li is one plus the number of join-irreducibles in its chain. The encoding counts join-irreducibles below each source element in each chain.

Native operation kinds are `min`, `max`, `arg` with `index`, and `const` with a vector `value`. Min and max are coordinatewise binary operations. Native predicate kinds are `truth`, `false`, binary `eq`, binary coordinatewise `le`, and binary coordinatewise `ge`.

The proof gives `meet_symbol`, `join_symbol`, `join_irreducibles`, `chains`, `matching`, `antichain`, and `minimal_dimension`. Chains partition J(L), and the antichain has the same size. This proves both the upper construction and the lower bound; the checker does not trust a claimed matching cardinality.

Every supplied equation is checked on the entire chain product using Boolean threshold semantics for each coordinate and each nontrivial threshold. This is exact for arbitrary terms in the declared min/max/projection/constant grammar.

A nondistributivity obstruction has family `chain_lattice`, the two operation symbols, kind `M3` or `N5`, and five source `elements`. The verifier checks the complete meet and join tables restricted to those five indices. The exclusion concerns a lattice homomorphism into any product of chains. It is not a claim that no weaker order embedding exists.

## 7. Group action and orthogonal candidates

The certified group summary gives `group_operation`, `identity`, `inverses`, `order`, `inner_automorphism_orbits`, `automorphism_scope`, and an observational `runtime_ns`. The orbits are those of the **recognized group reduct**. Extra named constants can prevent conjugations from being automorphisms of the full source. No complete source automorphism group is asserted.

Discovery builds cyclic and two-generator subgroups, normalizers of cyclic subgroups, and element centralizers. It tests single coset actions and combinations of at most three actions. Among actions with identical kernels, the least available orbit degree is retained. One witness is retained per feasible sorted degree pattern; dominated patterns are pruned within the declared group construction policy. No complete subgroup lattice is generated.

### Permutations

The domain is `{'kind':'permutation','degree':m}` and is the entire symmetric group S_m. A coordinate row is `[p(0),...,p(m−1)]`. Composition means `(p*q)(i)=p(q(i))`.

### Rational orthogonal blocks

The domain is

```text
{
  'kind':'orthogonal_blocks',
  'field':'Q',
  'blocks':[{'size':r,'gram':G}, ...],
  'action_rank':sum_of_block_sizes
}
```

For a degree-k coset orbit, r=k−1 and G=I+J. The native domain is the product of all rational matrix groups O(G). A source row concatenates the r×r matrix entries block by block, each block in row-major order. Its scalar dimension is Σr², not Σr.

The Gram factor is explicitly X=[I|−1], so G=XXᵀ, and G is positive definite. This is a rational bilinear-form model; it does not assert a square rational change of basis to the standard dot product in rank r.

### Native signature and law proofs

Both group families admit operation kinds `group_multiply` (optional `reverse:true`), `group_inverse`, `group_identity`, `projection` with `argument`, and `constant` with `value`. Constants/projections can interpret source operations of any supported arity. Relation kinds are `true`, `false`, `equality` with two argument positions, and `all_equal`.

The proof identifies the recognized operation, identity and inverses, selected `subgroups`, orbit `degrees`, exact `kernels`, and `factorial_lower_bound`. `degree_minimum_certified` is true exactly when the constructed permutation degree equals that bound. For S₄ this proves the minimum four. For the seven-strand product probe it is false.

Each requested law has a proof in `proof.laws`:

- `group_word`: equal reduced words in variables and source-group constants. This proves validity throughout either full native group domain.
- `finite_symmetric_group`: an exhaustive check of all assignments from S_m, with at most 200,000 assignments. This fallback is permitted only for reduced words without nonidentity constants and only for the permutation domain. It cannot prove a law on the infinite orthogonal domain.

An unsupported law suppresses the candidate. In particular, a finite source’s exponent law cannot be declared valid on an infinite orthogonal group by testing source elements.

A `prime_power_order_bound` obstruction supplies a source element of order n=pᵏ, the prime and exponent, and `minimum_degree=n`. This excludes strict permutation-degree compression for that cyclic prime-power group.

`structural_cost` records `scalar_slots`, `multiplication_steps` for one product, and `action_rank`. It is separate from the uniform two-axis comparison below.

## 8. Prime-order projective candidates and obstructions

Recognition requires a full ternary collinearity relation for a projective plane with n=p²+p+1 points, p prime. Lines are derived from pairs of points. The summary records the relation symbol, `order`, `line_count`, `line_size`, the complete list `lines`, and observational `runtime_ns`. Every ternary entry, including repeated-point tuples, is checked.

The domain descriptor is:

```text
{
  'kind':'projective',
  'field':'Fp',
  'characteristic':p,
  'vector_dimension':3,
  'projective_dimension':2,
  'normalization':'first_nonzero_one'
}
```

The native domain is all projective points in P²(Fₚ). Coordinate rows have three residues, not all zero, normalized so the first nonzero entry is one. Equality is equality of these normalized rows. The source relation is interpreted by determinant zero.

Native relation kinds are `projective_collinear`, `true`, `false`, `equality` with two argument positions, and `all_equal`. Native operations are `projection` with `argument` or `constant` with a normalized projective `value`. Every equation is reduced to a variable or a constant, giving a full-domain proof.

The construction proof has kind `planar_ternary_ring`, relation symbol, a `frame` with `origin`, `horizontal_infinity`, `vertical_infinity`, and `unit`, its `field_labels`, and the law proofs. The verifier checks all incidence tuples independently of the algorithm that found these coordinates.

Characteristic obstruction records have family `projective_Q` and one of:

- `characteristic_determinant`: a normalized quadrangle, a list of forced line intersections, a final collinear source triple, and its nonzero integer determinant. Fano forces characteristic two by determinant −2; PG(2,3) forces characteristic three by determinant 3.
- `characteristic_addition_cycle`: a frame, synthetic unit-axis points and a direction at infinity, p increment steps, and `difference_gcd=p`. The source returns to the origin after p additions of one; the same projective constructions over characteristic zero yield `(p,0,1)`. Their forced identification excludes Q and forces characteristic p over any field.

These are checked incidence proofs, not deductions from successful coordinates over one finite field alone. The positive guarantee covers full Desarguesian planes PG(2,p), with p prime and the supported additional signature. If the reconstructed ternary ring fails the prime-field test, discovery reports an unsupported diagnostic. Arbitrary matroids and incomplete incidence specifications are unsupported.

`structural_cost` records three scalar slots, nine scalar multiplications for the direct determinant predicate, and the finite-field scalar bit width. These relation costs are disclosed but are not included in the common operation-only objective.

## 9. Exact common objective and frontier

Every candidate has

```text
cost = [stored_scalar_ports, declared_scalar_arithmetic_budget]
```

The second entry sums the following fixed **operation-only** circuit scores over every source operation descriptor:

| Native operation | Scalar arithmetic budget |
|---|---:|
| Scalar-affine output row with t nonzero input coefficients | max(0,t−1) additions, one multiplication for each coefficient other than 1, and one offset addition when t>0 (including a zero offset); a constant row has budget zero |
| Orthogonal block multiplication, block rank r | r²(2r−1) |
| Orthogonal block inverse via G⁻¹MᵀG, block rank r | 2r²(2r−1) |
| Constants, projections, min/max, permutation composition/inverse | 0 field-arithmetic operations under this declared score |

For an orthogonal descriptor, block scores are summed. The inverse score is the specified two-dense-products circuit budget; it is not a claim that no optimized inverse formula is shorter. The affine circuit always includes its fixed offset addition in a nonconstant row, even when that offset is zero. This prevents a change of affine origin under source reindexing from changing the comparison score. The score excludes relation evaluation, table compilation, integer indexing, scalar bit length, memory traffic, and elapsed time. It is not a human readability measure or a machine-runtime model.

A candidate dominates another exactly when neither cost entry is larger and at least one is smaller. Equal-cost witnesses are retained. `frontier` must list exactly the nondominated emitted candidate identifiers; the checker recomputes it.

For D₆×C₂ (D₆ means the order-twelve hexagon symmetry group), the degree pattern `(3,2,2)` yields a permutation encoding with seven stored integers and a block orthogonal encoding with six stored rationals. Permutation field arithmetic has budget zero; the orthogonal operations have positive arithmetic budget. Both therefore belong to the declared frontier. This is a proved tradeoff under the stated objective, not a claim that one family is intrinsically preferable.

## 10. Reindexing, completeness, and limits

The universal affine dimensions and collision equivalence relations, lattice minimum dimensions, allowed group degree patterns/costs, projective-plane recognizability, and proved obstruction status are invariant under consistent renaming/reindexing. Literal coordinates, chosen quotient kernels, matchings, frames, and certificate order can change. For an algebra with several SI decompositions, relational diagnostics refer to the explicitly reported factor family; that family is not asserted to be canonical.

The selected SI family is not a canonical complete congruence invariant. The group action policy has a three-orbit bound and a restricted subgroup-generation policy. The positive affine policy admits scalar universal coefficient maps and does not solve general invariant-kernel minimization. Full projective planes are a promise family; arbitrary rational incidence feasibility is not decided.

These boundaries are part of the output contract. The compiler never returns a global `impossible` status, never labels a timeout an obstruction, and never claims that the emitted frontier exhausts all geometric encodings.
