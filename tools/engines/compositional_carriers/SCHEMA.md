# Q106 input, certificates, and exact catalogue

This schema describes the implemented finite catalogue. Its definitions are
independent of which candidates a particular run discovers. The executable
definitions are in [input_schema.py](input_schema.py), [structure.py](structure.py),
[carriers.py](carriers.py), [coupling.py](coupling.py), and [engine.py](engine.py).
The mathematical guarantees and their limits are proved in [PROOFS.md](PROOFS.md).

## 1. Running the implementation

Run commands from the extracted `q106` directory. Python's standard library is
the only dependency.

```bash
python engine.py specification.json > certificate.json
python checker.py specification.json certificate.json
python -m unittest discover -p 'test*.py'
```

`engine.py` writes a complete JSON certificate to standard output. A malformed
source produces an error on standard error and exit status 2. The programmatic
compiler entry point is `engine.compile_spec(raw_spec)`; it returns the
certificate dictionary. `input_schema.normalize(raw_spec)` returns a validated
deep copy with explicit policy defaults. `input_schema.read_json(path)` reads
UTF-8 JSON, validates it, and returns the normalized source.

The checker receives the original source and the certificate; its verification
does not require running discovery or trusting the compiler's candidate list.
The programmatic entry point is `checker.check(raw_spec, certificate)`.

## 2. Source format: `q106.spec/1`

The root has exactly four required fields and one optional field.

| Field | Type | Meaning |
|---|---|---|
| `schema` | string | Exactly `q106.spec/1`. |
| `sorts` | nonempty list of sort declarations | Finite nonempty source sets. |
| `operations` | list of operation declarations | Total functions, including nullary operations. |
| `relations` | list of relation declarations | Predicates specified by their complete truth tables. |
| `policy` | dictionary, optional | Overrides of the defaults in Section 3. |

A sort declaration has exactly `id` and `elements`. Its identifier is a
nonempty string, and sort identifiers are distinct. `elements` is a nonempty
list of distinct nonempty strings. Labels may be reused in different sorts.
Their list positions, starting at zero, are the indices used by tables.

An operation declaration has exactly `id`, `inputs`, `output`, and `table`.
`inputs` is a list of zero, one, or two declared sort identifiers. `output` is
a declared sort identifier. A relation declaration has exactly `id`, `inputs`,
and `table`; its argument list has length one, two, or three. Operation and
relation identifiers are nonempty strings and are jointly distinct. They
need not be distinct from sort identifiers.

### Table addressing

For input cardinalities \(n_0,\ldots,n_{r-1}\), the flat address of
\((a_0,\ldots,a_{r-1})\) is

\[
\sum_{i=0}^{r-1}a_i\prod_{j=i+1}^{r-1}n_j.
\]

Thus the last argument varies fastest. Every table has exactly
\(\prod_i n_i\) entries. A nullary operation has one entry. Operation entries
are integer indices in the output sort. Relation entries are the integers 0
and 1. JSON booleans are rejected as table entries.

There are no domain tags, distinguished element names, explicit factor hints,
or separately trusted action declarations. An operation is *local* when every
input sort is its output sort. This includes every nullary operation. Every
other operation is a cross-sort operation. A relation is local when all its
argument sorts agree.

Unknown root, declaration, and policy keys are rejected. Floating-point values
are rejected recursively. The JSON reader also rejects decimal/exponent number
tokens, nonfinite number tokens, and duplicate dictionary keys. Cardinalities
are not capped at 64. The explicit table lengths and chosen enumeration bounds
determine the work required.

### Complete source example

This source declares one unary three-cycle. The identifiers carry no geometric
meaning. Under this policy its only affine candidate has dimension two.

```json
{
  "schema": "q106.spec/1",
  "sorts": [{"id": "s", "elements": ["a", "b", "c"]}],
  "operations": [{"id": "u", "inputs": ["s"], "output": "s", "table": [1, 2, 0]}],
  "relations": [],
  "policy": {"families": ["affine"], "fields": ["Q"], "max_factors": 1}
}
```

## 3. Policy and quantification bounds

| Key | Default | Accepted values and effect |
|---|---|---|
| `families` | `['boolean','birkhoff','chain','affine','permutation','orthogonal','projective']` | Distinct names from this list; enables local carrier constructions. |
| `fields` | `['Q',2,3,5,7]` | Distinct entries, each `Q` or an integer prime; permits rational and prime-field constructions. |
| `max_factors` | `2` | Positive integer; maximum number of selected quotient factors **per sort**. |
| `scalar_limit` | `4` | Nonnegative integer; every rational rank assignment is examined for quotients of cardinality at most this limit. |
| `max_perm_degree` | `6` | Nonnegative integer; bounds the sum of coset-orbit degrees in each permutation or orthogonal construction. |
| `max_group_orbits` | `2` | Nonnegative integer; bounds the number of coset orbits, with repetition permitted. |
| `coupling` | `['affine','lattice','permute','simplex','matrix_action','projective']` | Distinct names from this list; enables the cross-sort primitives in Section 8. |

Empty lists are permitted. Boolean values are not integer bounds. There is no
silent candidate, time, dimension, or subgroup cutoff. List order is preserved
by normalization and can change certificate indices. The mathematical
alternatives depend on the enabled names and numerical bounds.

Every singleton quotient has one trivial candidate of dimension zero,
independently of the enabled families and fields. No other singleton candidates
are emitted. A field not declared in `fields` is not used: in particular,
orthogonal candidates require `Q`, and a projective plane over \(\mathbb F_p\)
requires the integer \(p\).

## 4. Exact scalar encoding and coordinate counts

All certificate arithmetic is integral or rational. A rational scalar is the
canonical list `[numerator, denominator]`, with positive denominator and
relatively prime entries. Examples are `[0,1]`, `[-3,2]`, and `[5,1]`. A scalar
over \(\mathbb F_p\) is an integer in `0..p-1`. Integer lattice coordinates and
permutation images are integer indices, not rational pairs.

Every local candidate has an `n`-row `coordinates` array. Every row has exactly
`dimension` scalar entries. The dimension convention is:

| Family | Scalar entries per element |
|---|---:|
| `trivial` | 0 |
| `boolean`, `birkhoff` | Number of join-irreducibles of the selected ordered lattice reduct |
| `chain` | 1 |
| `affine` | Vector-space dimension of the emitted coordinates |
| `permutation` | Permutation degree \(d\), stored as its \(d\) images |
| `orthogonal` | \(\sum_i(d_i-1)^2\), with a flattened matrix for each nontrivial coset orbit |
| `projective` | 3 normalized homogeneous coordinates |

The scalar-coordinate cost does not count rational bit lengths, field bit
lengths, fixed formula parameters, or the number of rows in the embedding
table. Projective dimension two is therefore charged three scalar coordinates.
An orthogonal block of action rank two is charged four scalar coordinates.

## 5. Structural report

The certificate's `structure` dictionary has `sorts`, `dependency_edges`, and
`cross_descent`. This report is computed from the raw tables, before choosing
local geometric carriers.

### Congruences and decompositions

Each sort report has `id`, `congruences`, and `decompositions`. Congruences are
listed in lexicographic order of their canonical partition arrays. A partition
array has one class index per source element. Classes receive consecutive
indices in order of their first source element.

Each congruence record has these fields:

| Field | Meaning |
|---|---|
| `partition` | Canonical quotient map from source positions to class indices. |
| `quotient_size` | Number of classes. |
| `si` | Whether the quotient is nontrivial and subdirect-irreducible. |
| `monolith` | The lexicographically first pair of distinct quotient indices identified by every nonzero quotient congruence; `null` if no such pair exists. |

All local operation congruences are enumerated, not only SI quotients.
Relations do not participate in defining these operation congruences. Quotient
operations are evaluated on the first representative of each class. Quotient
relations are weak images: a quotient tuple is true when some true source
tuple projects to it.

A decomposition record has `quotients`, `direct`, and `relations`. `quotients`
lists indices into that sort's congruence array. For a nonsingleton sort, the
catalogue examines every nondecreasing multiset of nonuniversal congruences of
sizes 1 through `max_factors`, retaining those whose intersection is equality.
The identity congruence is eligible. Repeated congruences and algebraically
redundant factors are retained. A singleton has just its one-factor identity
decomposition.

`direct` is true precisely when the product of selected quotient cardinalities
equals the source cardinality. Otherwise the separating map has a proper
subdirect image. Decompositions are ordered by factor count and then by their
quotient-index tuples. Their `relations` array gives the lifting reports for
local relations.

### Relation lifting

A lifting report has `id`, `lifts`, `strong`, `image_sizes`, and `witness`.
For a relation with several sorts, select one chosen quotient per distinct
sort, apply that same quotient to every argument of that sort, and enumerate
all such selections. Write the resulting tuple projections as \(q_j\). Then

\[
\texttt{lifts}\quad\Longleftrightarrow\quad
R=\bigcap_j q_j^{-1}(q_j[R]).
\]

`strong[j]` says that the single quotient projection already satisfies
\(R=q_j^{-1}(q_j[R])\). `image_sizes[j]` is \(|q_j[R]|\). `witness` is `null`
when `lifts` is true; otherwise it is the first lexicographic false source
tuple admitted by every projected positive image. Choices follow first
appearance of distinct sorts in the relation's argument list, then the order
of selected quotient factors.

A failed lifting equation rejects the proposed factorwise reconstruction of
that predicate. It does not reject the injective joint carrier. The exact
joint predicate remains transported on the joint image. Each joint candidate
reports lifting results for **every** original relation in `relation_lifting`.

### Cross-sort descent

`dependency_edges` is the sorted list of distinct input-sort/output-sort pairs
from cross-sort operations. It does not add edges for relations or nullary
operations.

For each cross-sort operation, `cross_descent` examines every choice of one
local congruence for each input argument and one for the output. Repeated input
sorts may use independently chosen congruences in this test. A record has `id`,
`inputs` (quotient indices), `output` (quotient index), `descends`, and `witness`.
The exact criterion is

\[
q_i(a_i)=q_i(b_i)\text{ for every }i
\quad\Longrightarrow\quad
q_o(f(\mathbf a))=q_o(f(\mathbf b)).
\]

On failure, `witness` is a pair of source tuples with equal chosen input
quotient values and unequal output quotient values. The first representative
of each input quotient tuple is retained when selecting this witness.

## 6. Local carrier catalogue and record format

`factors` has one record for every sort and every congruence, including the
universal congruence. A record has `sort`, `quotient`, `candidates`, and
`obstructions`. `quotient` indexes that sort's structural congruence array.

Every carrier record has `family`, `dimension`, `domain`, `coordinates`,
`operations`, `relations`, and `proof`. All quotient operations must have
native descriptors. Additional relations do not disqualify an otherwise
valid candidate; supported predicates appear in `relations`, and the others
remain explicit source predicates.

### `trivial`

For a singleton, the sole record has `dimension: 0`,
`domain: {"kind":"singleton"}`, `coordinates: [[]]`, and
`proof: {"kind":"singleton"}`. Every operation descriptor is a constant with
value `[]`.

### `boolean`, `birkhoff`, and `chain`

Examine every **ordered** pair of binary operation declarations. Their tables
must define associative, commutative, idempotent operations satisfying
absorption and distributivity. No operation name determines which is meet.
Both order orientations are examined, and duplicate operation tables may
produce duplicate witnesses.

Let \(J\) be the join-irreducibles in source-index order. Birkhoff coordinates
are \(\phi(a)_j=[j\le a]\). The `birkhoff` construction is available for every
such distributive reduct whose complete operation signature is native. The
`boolean` construction requires \(n=2^{|J|}\), so every bit vector is attained.
Both use `domain: {"kind":"chain_product","lengths":[2,2,2]}` when \(|J|=3\).
The list length is the dimension; it is not fixed to three.

For a total order, the `chain` construction uses the number of strict
predecessors as its one coordinate and domain
`{"kind":"chain_product","lengths":[n]}`. It does not enumerate arbitrary
minimum-chain decompositions of a partial order. Proofs have `kind` equal to
`birkhoff` or `chain_rank`, plus `meet_symbol`, `join_symbol`, and the exact
`join_irreducibles` list.

### `affine`

For each declared field, form the pointed free vector space with
\(v_0=0,v_a=e_{a-1}\). Each operation determines its offset and partial linear
maps from tuples whose other arguments are zero. Quotient by the least linear
subspace generated by binary affine defects and invariant under all these
partial linear maps. Emit this universal matrix-affine candidate if its
quotient coordinates are injective.

The domain is `{"kind":"Q"}` or `{"kind":"Fp","p":3}`. Its proof is
`kind: universal_affine`, with `base_index: 0`, `kernel_basis` in reduced row
echelon form, and `free_columns` listing nonpivot columns. Every field scalar
in the proof uses the encoding from Section 4.

When `Q` is declared and \(2\le n\le\texttt{scalar_limit}\), examine **all**
\(n!\) assignments of the ranks \(0,\ldots,n-1\) to quotient elements. Retain
each assignment for which every operation is affine. Its proof has
`kind: scalar_rank` and `assignment`, the rank of each source element. No
selected ordering, reflection quotient, or heuristic rank assignment replaces
this enumeration.

For example, a rational two-dimensional simplex has coordinates
`[[[0,1],[0,1]], [[1,1],[0,1]], [[0,1],[1,1]]]`. The universal construction
decides whether *some* injective matrix-affine realization exists over its
field. The finite catalogue emits the universal coordinates and the stated
rank assignments; it does not enumerate all faithful lower-dimensional
quotients or all rational point configurations.

### `permutation` and `orthogonal`

Every binary operation defining a group is examined as a group reduct. The
remaining operations must match the group grammar in Section 7. Enumerate
every subgroup, construct its action on left cosets, and examine all subgroup
multisets with at most `max_group_orbits` entries and total coset degree at most
`max_perm_degree`. The combined kernel must be the identity subgroup.

Subgroups are sorted by cardinality and then source-index tuple. Cosets are
ordered by their least source index. Their disjoint-union action gives the
permutation coordinates. The identity subgroup's regular action, the whole
group's fixed point, repeated subgroups, and repeated isomorphic orbits are
permitted. There is no requirement that degree be smaller than group order.

A permutation domain is `{"kind":"permutation","degree":3}` for degree
three. A row `[2,0,1]` means the permutation sending 0 to 2, 1 to 0, and 2 to 1.

When `Q` is declared, the same faithful coset multisets also give orthogonal
candidates. For each orbit of degree \(d_i>1\), set \(r_i=d_i-1\) and use the
basis \(e_0-e_{d_i-1},\ldots,e_{d_i-2}-e_{d_i-1}\). The represented matrix is

\[
M(g)_{ab}=[a=g(b)]-[a=g(d_i-1)],\qquad 0\le a,b<r_i.
\]

Its Gram matrix is \(G_{ab}=1+[a=b]\), and \(M(g)^TGM(g)=G\). Rows of each
matrix are flattened consecutively. Degree-one orbits contribute no matrix
entries. The domain has `kind: orthogonal_blocks`, `field: Q`,
`blocks: [{size,gram}]`, and `action_rank`, the sum of block sizes. For one
size-two block the Gram matrix is `[[[2,1],[1,1]],[[1,1],[2,1]]]`.

Both proofs list `group_operation`, `identity`, `inverses`, `subgroups`,
`cosets`, `degrees`, and `kernels`. Their kinds are `coset_action` and
`coset_orthogonal`. All faithful bounded choices are retained; minimum degree,
equal kernels, and local cost do not remove alternatives.

### `projective`

A ternary relation may supply the collinearity relation of the complete plane
\(\operatorname{PG}(2,\mathbb F_p)\), with \(n=p^2+p+1\) and declared prime
\(p\). Repeated points are collinear. The construction verifies the incidence
axioms and the prime-field planar ternary ring, then emits normalized
homogeneous coordinates: the first nonzero entry is one.

The domain fields are `kind: projective`, `field: Fp`, `characteristic: p`,
`vector_dimension: 3`, `projective_dimension: 2`, and
`normalization: first_nonzero_one`. Proof kind `planar_ternary_ring` records
the recognizing `relation`, `frame`, `field_labels`, and all `lines`.
There is one frame normal form per recognizing relation. Other valid prime
plane frames are equivalent under fixed projective linear changes. This
catalogue does not search arbitrary projective point configurations or
nonprime fields.

## 7. Native local operation and relation descriptors

Every local operation descriptor repeats `symbol` and `arity`. Its additional
fields and complete evaluation rules are:

| `kind` | Additional fields | Evaluation |
|---|---|---|
| `constant` | `value` | Return this fixed coordinate vector; any source arity. |
| `projection` | `argument` | Return the coordinate vector of that zero-based argument. |
| `min` | none | Binary coordinatewise minimum. |
| `max` | none | Binary coordinatewise maximum. |
| `complement` | none | Unary \(x_j\mapsto1-x_j\), admitted only for binary lattice coordinates. |
| `matrix_affine` | `offset`, `matrices` | \(b+\sum_iM_ix_i\), with one square matrix per argument, over the candidate field. |
| `group_identity` | none | Identity permutation, or the identity matrix in every orthogonal block. |
| `group_inverse` | none | Inverse permutation, or inverse in every matrix block. |
| `group_multiply` | optional `reverse: true` | Compose permutations \((g\circ h)(j)=g(h(j))\), or multiply corresponding matrices; reverse the arguments when requested. |
| `projective_linear` | `matrix` | Unary invertible \(3\times3\) matrix modulo \(p\), followed by projective normalization. |

The lattice families admit only min, max, binary-coordinate complement,
constants, and projections. Affine candidates use matrix-affine descriptors
for every operation, including constants and projections. Group families
admit only the group operations, constants, and projections. Projective
candidates admit constants, projections, and unary projective linear maps.
An operation matching several templates needs only one native witness.

Each local relation descriptor repeats `symbol` and `arity`. Its `kind` is
one of `false`, `true`, `equality` with `arguments: [i,j]`, `all_equal`, `le`,
`ge`, or `projective_collinear`. Equality compares whole vectors. `le` and
`ge` compare lattice coordinates coordinatewise. Projective collinearity is
the vanishing of the \(3\times3\) determinant modulo the declared prime.
Every descriptor is tested against every source tuple, including false ones.

## 8. Cross-sort plans: typed actions and morphisms

A cross-sort plan is `{"components": [Primitive]}`. Component position \(j\)
means the primitive returns the coordinates of selected output factor \(j\).
There is exactly one component per selected output factor. A reference has
`argument` and `factor`, both zero-based indices: first select an operation
argument, then one selected quotient carrier of that argument's sort.

Every primitive is one fixed formula evaluated on coordinate vectors. No
primitive selects coefficients or branches by a source element identifier.
All raw operation tuples are checked. Constants and structural projections
are always available and consume no additional coupling-grammar capability:

| `kind` | Fields | Restriction |
|---|---|---|
| `constant` | `value` | The entire output factor is constant on the operation table. |
| `projection` | `input: Ref` | The referenced argument has the output sort, and its selected factor index is the output component index. |

The three action primitives `permute`, `simplex`, and `matrix_action` obey that
same target restriction: `target.argument` has the output sort and
`target.factor` equals the output component index. The group reference comes
from a different argument. These are endomorphism actions on one selected
factor, not implicit identifications of independently coordinatized sorts.
Affine, lattice, and projective morphisms can connect different sorts.

### Affine morphism

Fields are `kind: affine`, `field`, `inputs`, `matrices`, and `offset`. The
output must have domain `Q` or `Fp`. Evaluation is

\[
y=b+\sum_i M_ix_i.
\]

`field` is `Q` or an integer prime. Each matrix has one row per output
coordinate and one column per coordinate of its referenced input factor.
Over `Q`, admissible input domains are `Q`, `chain_product`,
`orthogonal_blocks`, and `singleton`. Over \(\mathbb F_p\), they are that same
`Fp` domain, `chain_product`, and `singleton`. Integer lattice coordinates
are reduced modulo \(p\) in the finite-field case.

Permutation image arrays are not numeric affine features: a relabeling of
permutation ports need not act linearly on their integer image labels.
Projective homogeneous coordinates are likewise not ordinary affine inputs.
The solver uses all admissible input factors; unused columns may have zero
coefficients. Exact linear consistency decides existence. One solution with
free coefficients zero represents all solutions having the same table
behavior and primitive support.

### Lattice morphism

Fields are `kind: lattice`, `inputs`, and `rows`. Inputs and output must be
chain products. Concatenate the referenced input vectors in `inputs` order.
Each output row is exactly one of:

| Row descriptor | Meaning |
|---|---|
| `{"op":"constant","value":v}` | Fixed legal target-chain value. |
| `{"op":"coordinate","index":i}` | One input coordinate. |
| `{"op":"min","indices":[i,j]}` | Minimum of two distinct input coordinates. |
| `{"op":"max","indices":[i,j]}` | Maximum of two distinct input coordinates. |

For target chain length \(L\), a selected coordinate must have length at most
\(L\). A minimum is well typed when the smaller source-chain length is at
most \(L\); a maximum when the larger is at most \(L\). This grammar has one
min/max operation per output coordinate. It does not search arbitrary
monotone maps or unrestricted lattice terms.

### Coordinate permutation action

Fields are `kind: permute`, `group`, `target`, and `ports`. The group factor
is a degree-\(d\) permutation. The target/output is a chain product with
exactly \(d\) coordinates, all having the same chain length. `ports` is a
bijection of `0..d-1`. Evaluation is

\[
y_{\mathrm{ports}[g(i)]}=x_{\mathrm{ports}[i]}.
\]

All port bijections are examined. This primitive is restricted to lattice
coordinates; an arbitrary affine basis change need not preserve direct
coordinate permutations.

### Affine simplex action

Fields are `kind: simplex`, `group`, `target`, and `vertices`. A degree-\(d\)
permutation acts on a target of affine coordinate dimension \(d-1\), over
the target's `Q` or `Fp` field. `vertices` is an ordered, affinely independent
list of \(d\) distinct points chosen from the target factor's coordinate
rows. Every such ordered frame is examined.

Express \(x=\sum_i\lambda_i v_i\), with \(\sum_i\lambda_i=1\). Set
\(\lambda'_{g(i)}=\lambda_i\), and return
\(\sum_i\lambda'_i v_i\). A degree-three group permutation therefore needs
a two-dimensional target for this primitive.

### Rational matrix action with finite point frames

Fields are `kind: matrix_action`, `group`, `target`, `blocks`, `change`, and
`offset`. The group domain is `orthogonal_blocks`. If its block sizes are
\(r_1,\ldots,r_k\), the target is a rational affine carrier of dimension
\(r=\sum_i r_i\). `blocks` lists these sizes. Interpret the source vector as
the corresponding flattened matrices and let \(M\) be their block diagonal
matrix. Evaluation is

\[
y=C M C^{-1}(x-o)+o.
\]

The catalogue fixes \(o\) to the arithmetic mean of **all distinct target
factor points**. For each block of size \(r_i\), choose an ordered tuple of
\(r_i+1\) distinct target points. Its first \(r_i\) points minus its last
point supply that block's columns of \(C\). Different blocks may reuse
points. Examine every such tuple of block frames and retain only invertible
\(C\) satisfying the operation table. Entries of `change` and `offset` are
rational pairs.

This is an exact **finite point-frame catalogue**. It is not a decision
procedure for all rational similarities, arbitrary offsets, or every
equivalent rational group representation.

### Fixed projective morphism

Fields are `kind: projective`, `input`, `matrix`, and `prime`. Input and output
are full projective-plane carriers over the same declared prime. `matrix` is
invertible modulo that prime. Apply it to the referenced homogeneous vector,
then divide by the first nonzero coordinate. The output must depend only on
that input factor. A projective frame determines the matrix up to scalar;
every source tuple verifies the result.

### Plan alternatives

For each cross operation, discovery retains one native plan for each
inclusion-minimal attainable primitive-support set. It also retains the
external alternative `plan: null`. Constant and structural-projection
components add no support. Nonminimal support is omitted because replacing
it by smaller support preserves the absorbed operation and cannot worsen a
joint objective. Formula witnesses with identical support and source-table
behavior are not separate objective choices.

## 9. Joint relations

`native_relations` lists `{id, descriptor}` records for original relations
that have an exact admitted predicate. The native relation grammar adds no
coupling capability beyond the selected carrier families. Therefore every
recognized relation is absorbed; there is no separate choice to leave such a
relation external at identical grammar capacity.

The available joint descriptors are:

| `kind` | Meaning |
|---|---|
| `false`, `true` | Constant predicate on the complete argument domain. |
| `factorwise` | `tests` lists `{factors,native}` records; conjoin their local predicates. Used for a local relation only when its exact lifting equation holds and every selected factor supplies its projected predicate. |
| `coordinate_equal` | Every argument has the same sort; `arguments: [i,j]` selects two concatenated joint coordinate vectors to compare. |
| `coordinate_all_equal` | All arguments have the same sort and their concatenated coordinates agree. |
| `coordinate_le`, `coordinate_ge` | Binary coordinatewise comparison on one sort whose selected factors are all chain products. |

Independent bases of different sorts do not define a native cross-sort
equality or order predicate. Cross-sort relations outside the constant
predicate grammar remain exact transported predicates. Their rectangular
lifting results are still computed and checked. Absence from
`native_relations` means external, not false, forgotten, or approximately
realized.

## 10. Certificate root and joint choices

The root certificate fields are:

| Field | Meaning |
|---|---|
| `schema` | `q106.certificate/1`. |
| `policy` | Fully normalized source policy. |
| `scope` | Explicit statement of finite-catalogue Pareto scope. |
| `cost_axes` | The five ordered numeric axis names below. |
| `structure` | Section 5. |
| `factors` | Section 6. |
| `candidates` | All represented joint choices, including dominated ones. |
| `coupling_obstructions` | Failed coupling catalogues for specific carrier configurations and operation identifiers. |
| `obstructions` | Global bounded joint-catalogue emptiness, if applicable. |
| `frontier` | Zero-based indices into `candidates`. |

A joint candidate has `sorts`, `cross`, `native_relations`, `relation_lifting`,
`cost`, and `grammar`.

Each entry of `sorts` has `id`, `decomposition`, and `carriers`.
`decomposition` indexes that sort's structural decomposition array. The
\(j\)-th entry of `carriers` selects a local candidate from the factor report
for the \(j\)-th quotient in that decomposition. Repeated equal quotients can
select different local carriers. Every complete selection over all sorts is
examined.

`cross` has one `{id,plan}` record for every cross-sort operation. A nonnull
plan realizes the entire operation, not merely some output factors. A null
plan means the raw operation remains externally transported on the injective
joint image.

### Cost and expressivity order

`cost_axes` is exactly:

```json
[
  "stored_scalar_coordinates",
  "negative_native_within_laws",
  "negative_native_cross_laws",
  "factor_count",
  "internal_seams"
]
```

The `cost` array is \([d,-w,-c,f,s]\):

* \(d\) sums the dimensions of **every selected factor**, including repeated
  factors. It uses the scalar conventions in Section 4.
* \(w\) counts all original local operation realization equations, plus native
  local relation equivalences. A source operation counts once, not once per
  factor or table cell.
* \(c\) counts cross-sort operations with nonnull plans, plus native cross-sort
  relation equivalences.
* \(f\) counts selected factors across all sorts, including singleton factors.
* \(s=\sum_{\text{sorts}}(\text{selected factor count}-1)\).

`grammar` is a sorted set of strings. It has `family:<name>` for every selected
carrier family and `coupling:<kind>` for every nonstructural primitive used
in a nonnull cross plan. No weight converts this set into a scalar cost.

Candidate \(a\) dominates \(b\) precisely when every numeric cost of \(a\) is
at most the corresponding cost of \(b\), `grammar(a)` is a subset of
`grammar(b)`, and at least one comparison is strict. Equal profiles do not
dominate. The `frontier` retains every represented candidate having an
undominated profile.

### Which alternatives remain distinct

Different quotient selections, local carrier selections, or absorbed
cross-operation subsets remain distinct, even when their cost counts agree.
For one fixed carrier configuration and one fixed absorbed cross-operation
subset, formulas with the same final grammar support may use one witness.
Native relation choices are determined as described in Section 9. The engine
does not select one absorbed subset merely because another subset has the
same cardinality.

This is completeness for abstract carrier and law-support choices, not an
enumeration of every formula string or every off-image affine extension.
Canonical lattice ports, coset ports, affine bases, and projective frames are
identified only with ambient changes under which the typed grammar is
invariant. Consistent source renaming preserves mathematical profiles and
transports witnesses up to those changes; certificate array positions need
not remain equal.

## 11. Obstruction records and their scope

| `kind` | Location and essential fields | Certified statement |
|---|---|---|
| `catalogue_empty` | Factor report; `family`, `scope: declared_structural_catalogue` | Independent complete enumeration finds no candidate in that enabled local family catalogue. |
| `universal_affine_collision` | Factor report; `family: affine`, `domain`, `proof` | No injective matrix-affine realization exists over that field, in any dimension. The proof gives the universal kernel basis, free columns, and a separated source pair with equal quotient coordinates. |
| `coupling_catalogue_empty` | Coupling report; `output_factors`, explicit finite-catalogue `scope` | Those output factors have no matching typed primitive for this fixed carrier configuration. |
| `rational_line_cycle` | Coupling report; `output_factor`, `target_argument`, `fixed`, `cycle`, explicit one-dimensional affine `scope` | A rational affine self-map of a line cannot induce the displayed cycle of length at least three on distinct represented points. |
| `joint_catalogue_empty` | Certificate root; `sorts`, explicit bounded-decomposition `scope` | Listed sorts have no carrier assignment to any selected separating quotient multiset within the policy. |

`coupling_obstructions` records the applicable carrier selection in `sorts`
and the failed operation in `id`, together with its obstruction list.
Relational failures and quotient-descent failures use their structural
witness records rather than asserting geometric nonexistence.

A rational-line cycle excludes affine self-maps on that one-dimensional
target; it does not by itself exclude a formula reading additional
independent target coordinates. The complete coupling-catalogue check is the
separate negative result for the selected configuration.

Except for the stated universal affine and rational-line theorems, an empty
catalogue does not prove impossibility for every medium described by a broad
family name. In particular, it does not decide arbitrary Boolean circuits,
arbitrary monotone maps, all rational representation changes, or unrestricted
projective realization.

## 12. Independent checking and finite scope

The independent checker reconstructs the structural and local carrier
catalogues, checks every operation and native predicate on all raw tuples,
recomputes typed cross-plan alternatives and objective profiles, and compares
the complete attainable frontier classes. Congruence compatibility,
injectivity, directness, SI witnesses, relation lifting, descent failures,
and obstruction scopes are separate obligations. Merely checking the emitted
frontier for pairwise non-dominance is insufficient.

Enumerating congruences, subgroup multisets, scalar assignments, decompositions,
frames, and joint choices can require exponential work. The schema's finite
policy bounds define a decidable exact catalogue. They do not establish a
polynomial bound for unrestricted synthesis. Polynomial claims for specific
subproblems and the displayed heterogeneous scaling family are stated in
[PROOFS.md](PROOFS.md).
