# Q101 schema and frozen admission policy

Policy identifier: `q101.frozen-grammar/1`. Input schema: `q101.spec/1`. Certificate schema: `q101.certificate/1`.

This document defines the entire executable search space. The general, unbounded forcing theorems are in `PROOFS.md`; an executable exclusion is an exclusion from this policy unless its certificate explicitly gives a universal affine collapse. Dimensions, coordinate alphabets, coefficient bounds, and program stages below are fixed before any input is inspected. No probe identifier selects a policy.

## 1. Exact data and invocation

Use Python 3.10 or later and the standard library. No package installation is needed. The two production programs are independently executable, with no sibling imports. All mathematical calculations use integers or `fractions.Fraction`. They contain no floating-point literals or `assert` statements.

```sh
python3 -I engine.py probes/p003.json > certificate.json
python3 -I checker.py probes/p003.json certificate.json
python3 -I -O checker.py probes/p003.json certificate.json
python3 -I checker.py
```

The first command writes only standard output. The verifier writes a JSON result to standard output on success, or a JSON error to standard error and exits with status 2. With no arguments, `checker.py` runs its embedded exact affine/Euclidean control; it does not need the current directory, a manifest, a sibling Python module, or network access. The two-file invocation verifies the complete supplied certificate, including all exclusions and the frontier. `--self-test` is an explicit spelling of the no-argument control.

A JSON mathematical integer must have JSON integer syntax and Python type exactly `int`; `true`, `false`, decimal-point numbers, exponent notation, infinities, and NaN are not accepted as mathematical integers. Duplicate object keys are rejected. Rational coefficients in the universal-affine certificate and Gram matrix use `[numerator, denominator]`, with positive denominator and reduced fraction. Most native program coefficients are bounded integers, so their descriptor fields use integers directly. Unknown fields are rejected at source, certificate, profile, and witness boundaries. Native operation and relation descriptors must equal one of the independently regenerated canonical descriptors.

Opaque labels are nonempty Unicode scalar-value strings; lone surrogates are rejected. They are used only as distinct keys; their text supplies no mathematical evidence. The source hash is SHA-256 of UTF-8 JSON with sorted dictionary keys, separators `,` and `:`, and Unicode preserved. Thus the source is bound by canonical JSON content, not whitespace.

## 2. Opaque finite source

A source has exactly these fields:

```json
{
  "schema": "q101.spec/1",
  "elements": ["q8", "m2"],
  "operations": [{"symbol": "r5", "arity": 1, "table": [1, 0]}],
  "relations": [],
  "equations": [{
    "variables": 1,
    "left": ["op", "r5", ["op", "r5", ["v", 0]]],
    "right": ["v", 0]
  }]
}
```

There are at least two distinct element labels. The element list gives the table indices `0,...,n−1`. An operation record has exactly `symbol`, `arity`, and `table`; its arity is 0, 1, or 2. A relation record has the same fields and arity 1, 2, or 3. Symbols are distinct across the whole signature. Operation values are integers from `0` through `n−1`. Relation values are integers 0 or 1.

A k-ary table has exactly `n^k` entries. Tuples are ordered lexicographically, with address

`(((a0*n+a1)*n+a2)*n+...)`.

Thus a nullary operation has one table entry. Both true and false relation tuples are part of the specification; false tuples cannot be omitted.

An equation has exactly `variables`, `left`, and `right`. The variable count is 1 through 4. Terms are `['v', i]` or `['op', symbol, term0, ...]`, with exact operation arity. The maximum term depth is eight edges and the combined node count of both sides is at most 128. Every supplied equation is first checked in the finite source. A false equation makes the input invalid; it does not become an impossibility certificate. Every supplied equation is mandatory at Tier A for an admitted witness. The grammar has no optional equation-dropping mode.

The source has no field for coordinates, media, a preferred family, a group name, a domain tag, a program, a cost, an ordering hint, or a probe identifier.

## 3. Ambient spaces and finite point pools

A **raw domain** is where a native program and its Tier-A equations are interpreted. A **point pool** is the independently fixed finite set from which discovery may choose the images of source states. The two sets coincide only for the finite profiles. In particular, a point pool in `Q^d` does not turn an equation on all `Q^d` into a finite sampling check.

Write `G2={0,1}`, `G3={−1,0,1}`, and `G4={0,1,2,3}`. Cartesian point pools are `Gm^d`, ordered lexicographically. Rational projective points are normalized by dividing by the first nonzero coordinate, making that coordinate 1. The rational point pool consists of all distinct lines with a nonzero normal in `{−1,0,1}^d`, sorted lexicographically after normalization. Its sizes are 4 for d=2 and 13 for d=3. Finite-field projective points use the same first-nonzero-coordinate normalization modulo p and enumerate every point. Permutations are tuples of images of `0,...,m−1`, in lexicographic order.

The compiler reports these 31 profiles, in the order generated by `profiles()`:

| Family | Parameters | Raw domain | Point pool |
|---|---|---|---|
| `affine` | d=1,2; m=2,3 | `Q^d` | `Gm^d` |
| `euclidean` | d=1,2,3; m=2,3 | `Q^d` with standard dot product | `Gm^d` |
| `order` | d=1,2; m=2,3,4; also (d,m)=(3,2) | full finite product chain `Gm^d` | same |
| `mixed` | d=1,2; m=2,3 | full finite product `Gm^d` | same |
| `permutation` | m=2,3; d=m | full symmetric group `S_m` | same |
| `householder` | homogeneous width d=2,3 | rational lines `P^(d−1)(Q)` with standard dot product on normals | height-one rational pool |
| `projective_q` | homogeneous width d=2,3 | `P^(d−1)(Q)` | height-one rational pool |
| `projective_fp` | homogeneous width d=2,3; p=2,3 | full `P^(d−1)(F_p)` | same |

A profile key is `family:d:m`, with `:p` appended for `projective_fp`. For projective rational and Householder profiles m=3 records the permitted entries −1, 0, 1 in the normalized pool. A profile's raw domain does not depend on a chosen source embedding.

## 4. Native operation grammar

Every family admits argument projections and constants from its fixed point pool, at every appropriate source arity. Consequently a successful Euclidean-family witness need not interpret every source symbol as an isometry: the exact descriptor is authoritative. A nontrivial quandle probe forces the reflection descriptor; its family label alone is not that assertion.

Common descriptors are:

- `{"kind":"arg","index":i}`: select argument i.
- `{"kind":"const","value":[...]}`: a fixed geometric point; the vector must be a member of the profile's pool.

The remaining descriptors are generated by these rules.

### Affine

`{"kind":"aff","matrix":[...],"offset":[...]}` evaluates `M concat(args)+b`. M has d rows and k*d columns, b has d entries, all coefficients and offsets belong to `{−1,0,1}`, and each matrix row has at most two nonzero entries. The program is interpreted on the entire rational affine domain. It need not preserve the entire point pool. The source images must be closed under its prescribed finite operation table.

This admits signed scalar reflection, coordinate-routing matrix operations, and actual sums of two scalar coordinates. It realizes finite structures outside the coordinatewise Boolean-product class. This is a separation claim, not class inclusion: two-state Boolean meet is not rational matrix-affine. Adjoining these profiles to the earlier Boolean-product policy gives a proper extension; the finite suite alone does not subsume Boolean products of unbounded dimension. It does not admit arbitrary unbounded matrices, coefficients, rational denominators, or dimension.

### Euclidean

For unary symbols, `{"kind":"iso","matrix":[...],"offset":[...]}` uses a signed permutation matrix. The offset of output row i is `c` when its sign is −1 and zero otherwise, where c=1 for G2 and c=0 for G3. This is an exact rational isometry about the cube center. No nonorthogonal matrix is admitted. Binary symbols have only the common constants and projections in this family.

### Order

Binary `{"kind":"min"}` and `{"kind":"max"}` act coordinatewise on the full product chain. There is no arbitrary lattice-operation table or source-dependent closure operator.

### Controlled mixed grammar

A unary map has one output row per coordinate, each either a fixed scalar in Gm or a signed selection of one input coordinate. Complement is `c−x`, with c as above.

A binary descriptor

`{"kind":"mix","joins":[j0,...],"rows":[[s0,v0],...]}`

first computes `h_i=min(x_i,y_i)` if ji=0, or `max(x_i,y_i)` if ji=1. Each output row then selects a constant (s=0, v∈Gm), h_v (s=1), or c−h_v (s=−1). Routing indices refer to geometric coordinates. There is exactly one min/max stage and one signed output-selection stage. There is no branch, equality test, predicate-to-number conversion, source-indexed array, extra min/max layer, or unbounded circuit macro. The interpretation domain is the entire finite grid, including points outside the chosen source image.

NAND is the d=1,m=2 case with min followed by complement. Reusing native operation symbols in equations does not increase the permitted program budget for defining a new source operation.

### Permutation

Composition is `(ab)(i)=a(b(i))`. A descriptor `{"kind":"word","letters":[[i,sign],...]}` is a nonempty constant-free word of length at most three in the source operation's argument positions, with signs ±1. Binary words have no fixed noncentral group constants. For unary symbols, `{"kind":"act","left":[...],"right":[...]}` permits left or right multiplication by one fixed permutation: at least one side is identity. The geometric parameter is a permutation of the fixed m wires, not a source multiplication table. All equations are checked on the entire `S_m`.

### Rational Householder lines

`{"kind":"reflect","reverse":false}` maps `([x],[y])` to `[H_x y]`. The true flag reverses the arguments. Computation uses

`R(x,y)=(x·x)y−2(x·y)x`

and projective normalization. It is well-defined for every pair of nonzero rational normal vectors. A line is identified with every nonzero rational multiple of its normal; this is not equality of oriented vectors.

### Projective incidence profiles

These admit common constants and argument projections as operations. They have no arbitrary projective construction language, cross-product program, field-specific lookup function, or source-dependent linear transformation. Their additional expressive power is their exact incidence relation grammar.

## 5. Relations

Every profile admits the two constant predicates. All profiles admit equality at arity two. Cartesian profiles admit coordinatewise `≤`. Euclidean, rational normal-line, and rational projective profiles admit orthogonality of the stored vectors/normals. Permutations admit commutation. Euclidean profiles also admit equality of the two adjacent squared distances on a triple.

At arity three, all nonpermutation profiles admit collinearity. In a Cartesian domain this is `rank[b−a,c−a]≤1`; in a homogeneous projective domain it is homogeneous rank at most two, checked by the determinant for d=3. At homogeneous width two every triple is collinear.

Cartesian profiles additionally admit one rational affine atom `l(tuple)=0` or `l(tuple)≤0`. Its flattened coefficient vector has entries from `{−1,0,1}`, one or two nonzero entries, and offset in `{−1,0,1}`. This is a fixed bounded predicate grammar. It does not admit a source-indexed list of accepted tuples or arbitrary conjunctions. The unbounded universal-affine relation theorem separately studies arbitrary finite equality/halfspace conjunctions and certifies its conclusions in the forcing ledger.

Relation descriptors are `truth`, `eq`, `le`, `linear`, `orthogonal`, `equidistant`, `collinear`, and `commutes`, with fields exactly as regenerated by `relation_programs()`. A `truth` descriptor has integer field `value`; `linear` has `coefficients`, `offset`, and `comparison` equal to `eq` or `le`.

## 6. Canonicalization, dependency pruning, and the barrier

Affine native programs are identified by their full affine normal forms, including values outside the point pool. Finite-domain programs are identified by their complete raw-domain functions. The rational line programs are retained by descriptor; their admitted primitive forms are finite. Equivalent admitted operation descriptions retain the representative minimizing arithmetic count, then serialized length, then lexicographic JSON. This does not rely on the compiler's proposed certificate.

Relation atoms are identified by truth tables **on the fixed point pool**. This is observational equivalence for every permitted embedding, not equality of predicates on all rational space. It preserves this policy's admissibility and frontier because equations have no relation symbols and the cost vector does not count predicate descriptions. It must not be reused to claim ambient equivalence of `x≤1` and the constant-true predicate.

Before constructing candidate tables, an exact input-dependency test removes a native program if its argument-dependency set omits a position on which the supplied finite table depends. This is a necessary condition for preservation and uses no symbol names. It changes candidate counts but does not change the set of realizations. A conservative syntactic dependency set may retain extra candidates; it never removes a feasible candidate.

The anti-table boundary has four independently checked parts:

1. Only the source-independent raw domains, point pools, primitive forms, and bounded parameters in §§3–5 are admitted.
2. Native programs have no source-state indices, source-table addresses, arbitrary lookup arrays, equality-test branches, or conversion of a relation truth value into an operation coordinate.
3. For affine, order, and mixed profiles, d must be strictly less than the number of source states. In every Cartesian profile, a complete indicator bank is forbidden: n **distinct scalar coordinate ports** must not be assignable to n different source states so that each port, after a nonconstant affine rescaling, is 1 exactly at its assigned state and 0 at every other state. The checker decides this by exact distinct-port matching. The criterion is invariant under source permutations, coordinate permutations, and nonconstant affine rescaling of individual ports.
4. Every requested equation holds on the complete raw domain. In particular, an equation true only on a table-built finite image cannot qualify as Tier A.

The typed projective and permutation interfaces expose lines and permutations, not scalar coordinate readout that can be routed into the affine/mixed grammar. A projective coordinate vector can look like a standard basis vector without making an indicator bank available through that interface. The prohibition does not ban all abstractly definable indicators or every affine recombination that is an indicator. Those stronger demands conflict with the positive requirements; `PROOFS.md §1.3` gives exact counterexamples. Even the compressed simplex `{0,e1,e2}` can realize all three-state unary tables with short affine maps. The claimed boundary is therefore a finite denotational program policy with a proved non-collapse theorem, not a provenance test for whether somebody once consulted a table.

The three-state cyclic selector in `PROOFS.md §2` is impossible in **every** admitted profile. Its obstruction is independent of the pool-size bounds and defeats all admitted programs, including those that happen to act as small tables on particular finite subsets.

## 7. Ambient equation procedures

- Affine/Euclidean: substitute the chosen operations and compare exact affine coefficient arrays for every output coordinate.
- Rational Householder/projective: translate terms to homogeneous integer polynomial vectors and compare every cross minor of the two output vectors. Nonzero rational vectors remain nonzero under every admitted reflection/projection/constant operation; the polynomial identity criterion is both necessary and sufficient.
- Finite order/mixed/permutation/finite-field projective: enumerate every assignment from the entire raw domain, including points absent from the source embedding.

The reflection-quandle medial equation supplies an adversarial test: it holds on the three-state source but fails on the full rational normal-line space. A certificate claiming its ambient absorption must fail.

## 8. Certificate

The top-level fields are exactly:

- `schema`, `policy`, `source_sha256`;
- `universal_affine`: the independent unbounded forcing ledger described in §9;
- `profiles`: exactly 31 records, in frozen order;
- `frontier`: the sorted list of all nondominated successful profile keys.

A successful profile record has exactly `key`, `family`, `status`, `cost`, `witness`, and `absorbed`. Status is `realized`. Its witness has `embedding`, `operations`, and `relations`; Euclidean and Householder witnesses additionally have `gram`.

`embedding` has one integer point-pool index per source state, with no repeated index and with all barrier checks satisfied. The operation and relation descriptor lists correspond exactly to the source declaration order. They cannot omit a symbol. `gram[a][b]` is the exact standard dot product of the selected rational vectors. The verifier derives the vectors from independently generated pool indices, recomputes every entry, and thereby verifies a rational factorization and positive semidefiniteness without taking an irrational square root. `absorbed` is exactly the integer list of all source-equation indices.

An eliminated profile has exactly `key`, `family`, `status`, and `obstruction`, with status `impossible`. There are two obstruction forms:

- `{"kind":"universal-affine-collapse","pair":[a,b]}` for affine/Euclidean profiles when the forcing ledger identifies two distinct states. This is an unbounded rational matrix-affine obstruction and is independently proved by that ledger.
- `{"kind":"exhausted-frozen-grammar","scope":"q101.frozen-grammar/1","operation_candidates":[...],"relation_candidates":[...]}`. Counts are regenerated after dependency and local-equation pruning. The checker independently searches every admitted embedding/program alternative and rejects the claim if any witness exists. Counts alone are not trusted as a proof of absence; replay supplies the complete finite refutation. This form makes no unbounded geometric claim.

The engine uses source-degree variable ordering and bitset propagation. The checker has a separate fixed-order search using explicit candidate-index lists and directly checked constraints. It does not invoke or import the engine search. The primitive semantics are the specified trust kernel reproduced in both standalone files; the programs are not independent implementations of Python or rational arithmetic.

## 9. Universal matrix-affine forcing ledger

This ledger has arbitrary rational matrix coefficients and no anti-table admission status. Its source-basis coordinates are mathematical proof data, not a native discovery witness automatically exempted from the policy.

Its exact fields are:

`universal_dimension`, `kernel_rref`, `kernel_pivots`, `closure_ranks`, `quotient_matrix`, `coordinates`, `native_operations`, `collapse_pairs`, `relation_forcing`.

`universal_dimension` is the dimension of the initial quotient; it is **not** the minimum faithful dimension. The verifier reconstructs the raw mixed-difference equations and checks the least invariant kernel, quotient coordinates, native affine matrices, every preserved operation tuple, and every collapse.

For each relation, `true_addresses` identifies all positive tuples. Each false address has two independently checked alternatives, one for the affine hull and one for the convex hull of positive tuple vectors:

- a combination with rational weights summing to 1, additionally nonnegative for a convex witness; or
- an affine separator whose value at the false tuple is 1 and whose values at true tuples are all 0 (affine case) or nonpositive (convex case).

Consequently the ledger certifies exact realizability by arbitrary finite affine-equality conjunctions or by arbitrary finite rational halfspace conjunctions in the universal model, or a genuine all-dimension obstruction. It does not assert that one halfspace suffices. Empty positives use the false predicate. The checker validates witness arithmetic without rerunning the linear-program synthesis.

The least faithful unbounded dimension is characterized in `PROOFS.md §3.3` by invariant kernels satisfying pair-separation and relation-separation conditions. The compiler's finite search gives exact minimum costs within this policy. It does not solve an unbounded rational subspace optimization by mislabeling universal rank.

## 10. Costs and frontier

A successful profile's exact four-axis resource vector is

`[storage_width, pool_entry_alphabet, arithmetic_count, primitive_family_count]`.

Storage width is d Cartesian coordinates, d homogeneous coordinates, or m permutation wires. It is not automatically affine rank, projective dimension d−1, topological dimension, or an unbounded minimum. Pool-entry alphabet is the profile parameter m (p in a finite-field profile), not the cardinality of an infinite rational raw domain and not the number of levels actually used in one embedding.

Arithmetic count is zero for native constants, projections, isometries, order operations, group words/actions, and reflections. For an affine descriptor, each row contributes `max(0, nonzero_matrix_entries−1)`, plus its number of negative matrix coefficients, plus 1 if its offset is nonzero. For a mixed binary descriptor it is the number of complemented output rows. A mixed unary descriptor is affine and uses the same affine count. This declares which arithmetic the primitive interface makes explicit; it is not a human time estimate. Primitive-family count is 2 for a mixed profile and 1 otherwise.

Only arithmetic count varies within one fixed profile. Therefore the least feasible arithmetic count dominates every higher-count witness in that profile, with the same three other costs and the same mandatory absorbed-law set. One witness for that least count is sufficient. Across profiles, ordinary componentwise dominance is used, with at least one strict improvement. Equal-cost successful profiles are all retained. There is no weighted sum, lexicographic scalarization of the four resource axes, or loss of a required equation.

The general Pareto theorem supports primitive-set inclusion and variable absorbed-law sets as additional axes. This executable fixes the requested absorbed-law set and compares primitive-family counts; it does not pretend to enumerate every unrequested mathematical identity.

## 11. Tests, freeze, and scope

`python3 -I verify_freeze.py --require-holdout` checks every frozen digest and the pre-execution holdout bindings. `python3 -I test_suite.py --require-holdout` repeats those checks, runs the initial probes, hostile label/index permutations, and post-freeze holdouts, and compares the original-input certificates with the saved deterministic certificates. `python3 -I forgery_suite.py` runs malicious certificates in both normal and optimized isolated interpreters. Both use temporary directories outside the bundle and compare SHA-256 digests of all bundle files before and after execution. Generated certificates are temporary test data, not writes into the bundle.

`FREEZE.json` records the four required frozen files and their digests before construction of holdout specifications. Holdout provenance records the freeze digest and the pre-execution specification hashes. Replay must use unchanged frozen files on attempt one. The manifest is an integrity/chronology record, not an external timestamp authority.

This is an exact but exponential finite compiler. Large inputs may take substantial time; the engine does not turn a timeout into an impossibility certificate. It supports one finite sort, the stated arities, the stated equation bounds, and the declared finite parameter suite. It does not classify arbitrary unbounded rational/projective constructions, all finite fields, arbitrary mixed circuits, unrestricted finite signatures, or unspecified notions of intrinsic geometric dimension. The general theorems and the concrete finite policy are stated separately so that these limits cannot be mistaken for universal obstructions.
