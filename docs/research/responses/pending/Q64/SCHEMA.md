# Q64 finite structural schema, version 1

The engine accepts one JSON document. The keys below name mathematical data
types, never subject names. All lists may be empty. IDs are opaque strings;
integers in tables index the explicitly supplied finite lists. Reordering a
list requires transporting every table that indexes it. Renaming strings does
not change any mathematical result. No file name or domain label is inspected.

## Raw input

Top-level keys, all required: `version` (1), `relations`, `operations`,
`actions`, `algebras`, `pairings`, `linear_maps`, `maps` (lists).

* Relation: `{id,left:[ids],right:[ids],matrix:[[0 or 1]]}`. Matrix shape is
  |left| by |right|. Every relation induces a formal-concept anti-isomorphism.
  Every relation is also tested as a set system on its left list: the distinct
  column supports must include empty/full sets and be closed under union and
  intersection. A successful test derives a finite topology. Duplicate column
  supports are rejected for topology interpretation, but permitted for FCA.
* Operation: `{id,elements:[ids],table:[[index]]}`. A square total binary table.
  The engine tests the group axioms; only a successful test licenses subgroups,
  conjugation, abstract automorphisms, and quotient multiplication.
* Action: `{id,operation:id,points:[ids],table:[[index]]}`. Row g is a permutation
  of the point indices. The tested convention is a(gh,x)=a(g,a(h,x)).
* Algebra: `{id,operation:id,basis:[ids],unit:[Q],product:[[[Q]]],matrices:[[[Q]]],
  primitive:[Q],roots:[[Q]],root_polynomial:[[Q]]}`. Q is a canonical rational
  string. `product[i][j]` gives e_i e_j in the named Q-basis. Matrices act on
  column vectors; `matrices[g][i][j]` is output coordinate i of g(e_j).
  Polynomial coefficient lists run from constant to leading coefficient;
  `root_polynomial` coefficients are algebra vectors. The primitive element
  must generate the entire algebra. Its minimal polynomial is derived from
  powers and proved irreducible over Q by exhaustive Kronecker interpolation.
  Associativity, commutativity, unit, group action, distinct automorphisms,
  multiplicativity, field degree = group order, and exact root factorization
  are all checked. Failing hypotheses reject that algebra block.
* Pairing: `{id,operation:id,rows:[ids],cols:[ids],cyclotomic:m,values:[[K]],
  weights:[Q],class_map:[index],representations:[[[[K]]]],samples:[...]}`.
  K is a list of phi(m) rational strings in Q[zeta_m], coefficient order
  ascending. The cyclotomic polynomial is derived, not trusted. Every weight
  is positive. `class_map[g]` is a column index. `representations[i][g]` is a
  square matrix, allowed to have dimension depending on i. All representations
  must be actual matrix homomorphisms and have the supplied trace. Empty
  representations are permitted but do not establish genuine characters.
  Class-map fibres and weights are checked against conjugacy classes and
  |class|/|group|. Pairings can fail orthogonality without invalidating raw data;
  the report then records failure and no orthogonal-basis claim.
  Sample: `{id,values:[K],action:id or null}`. A nonnull action is checked to
  have this permutation character. Otherwise this is only a supplied vector.
* Linear map: `{id,source:pairing-id,target:pairing-id,matrix:[[K]],embedding:[index]}`.
  Matrix shape is target columns by source columns. The scalar field must
  agree. `embedding` maps target-group indices to source-group indices;
  empty means no group-map claim. An injective homomorphism and the exact
  class-fusion pullback matrix establish restriction. The weighted adjoint is
  always derived; genuine induction follows only when restriction is checked.
* Set map: `{id,source:relation-id,target:relation-id,table:[index]}` maps left
  indices of the source relation to left indices of the target relation.
  Continuity, monotonicity, preimages, and final quotient topology are derived
  only when both relation column families pass the topology test.

All records and IDs must be unique in their respective list. Cross-references
must exist. Dimension, numeric grammar, index bounds and matrix shape are
validated before deductions. Booleans are not accepted as integers.

## Certificate

Top-level `{version:1,input_sha256:hex,results:{...}}`. The hash is SHA-256 of
UTF-8 `json.dumps(raw,sort_keys=True,separators=(',',':'),ensure_ascii=True)`.
The checker receives the raw file and certificate separately; the input hash
is a binding check, never a substitute for recomputing the mathematics.

`results` has these lists (indices and bitmasks refer to raw enumeration):

* `relations`: `{id,concepts:[[left_mask,right_mask]],covers:[[i,j]]}`.
  Concepts are ordered lexicographically by (left_mask,right_mask). Covers
  point from a strictly smaller left support to a larger left support.
* `groups`: `{id,valid,identity,inverses,subgroups,conjugations,automorphisms,
  normal,characteristic,orbits,quotients}` when valid; `{id,valid:false}` otherwise.
  Subgroups/normal/characteristic are sorted mask lists. Conjugations are
  permutations indexed by g; automorphisms are lexicographically ordered.
  Orbits are sorted lists of subgroup masks, themselves lexicographically
  sorted. Quotient: `{kernel,cosets,table}`; cosets are sorted masks.
* `actions`: `{id,valid,orbits,fixed}` when valid, else `{id,valid:false}`.
  Orbits are sorted point-mask lists; `fixed[g]` is the fixed-point mask.
* `algebras`: `{id,primitive_polynomial,fixed_spaces,root_permutations}`.
  Polynomial entries are Q strings. Each fixed space, in subgroup order:
  `{subgroup,basis,degree,pointwise_stabilizer,setwise_stabilizer,normal,
  root_orbits,factors}`. `basis` is the unique nonzero-row RREF basis.
  `factors` are products of (T-root) for corresponding sorted root-orbit masks.
* `pairings`: `{id,row_gram,column_gram,orthonormal,complete,characters,
  central_idempotents,samples}`. Grams and all arithmetic results use canonical
  K encodings. Column Gram is X*X (unweighted); a complete orthonormal system
  must give diag(1/weights). `characters` means genuine complete irreducible
  characters, established by actual trace witnesses, valid classes/weights,
  and square orthonormality. Central idempotents are K coefficient vectors in
  group enumeration, or [] without the character conclusion. Each sample:
  `{id,coefficients,reconstruction,residual_norm,permutation_character}`.
* `linear_maps`: `{id,adjoint,restriction_valid,coefficients,reciprocity}`.
  Coefficients have target rows by source rows and equal inner products of
  restricted source rows with target rows. Reciprocity is exact equality of
  the corresponding adjoint coefficients, independently recomputed.
* `topologies`: `{id,valid,opens,closed,order,quotient}` when valid, else
  `{id,valid:false}`. Opens/closed are sorted mask lists; order[x] is the mask
  of all y such that every open containing x contains y. Quotient is a sorted
  list of indistinguishability masks.
* `maps`: `{id,preimages,continuous,monotone,bad_open,bad_order,
  quotient_opens,quotient_map}`. Preimages are aligned with sorted target opens.
  `bad_open` is the first bad target mask or null. `bad_order` is the first
  lexicographic pair [x,y] or null. Quotient opens are all target-index masks
  with open preimage; quotient_map means surjective and exactly that topology.
* `tasks`: `{id,kind,a,b}`. Kind is `equal` or `subset`; a,b are Q-string lists.
  Normality tasks have id `operation-id/subgroup-mask`; a,b are respectively
  subgroup membership of x and g*x*g^-1, flattened (g,x) in enumeration order.
  Pairing tasks have id `pairing-id/gram`; a is flattened row-Gram K coordinates,
  b is the matching identity coordinates. Continuity tasks have id `map-id/order`;
  a,b are specialization memberships of (x,y), (f(x),f(y)).
* `spatial`: one entry per task, same order: `{id,truth,layouts,frontier}`.
  Exact common geometry schema and metric formulas will be defined in
  `VOCABULARY.md` before freeze; no renderer or checker changes after freeze.
* `ledger`: fixed input-independent law/grammar records, fully specified in
  `VOCABULARY.md` and proved in `PROOFS.md` before freeze.

No report says that an arbitrary orthonormal matrix is a character table, that
a finite sample of field elements is the entire field, or that a finite T0
space is homeomorphic to the usual real circle. All structural derivations
are conditional on explicitly checked hypotheses.

## Arithmetic and failure conventions

The inner product is linear in its first argument. Row Gram is X W X*, column
Gram X*X. Sample coefficient i is sum_j w_j sample_j conjugate(X_ij).
The same coefficient/reconstruction formulas are reported if orthogonality
fails, but no projection theorem is then claimed. `complete` means square
and orthonormal, not merely equal row/column counts. Invalid trace or
homomorphism witnesses, class partitions or class weights make `characters`
false. Raw K entries and positive weights must still be well formed.
Maps with a nontopological endpoint report `{id,valid:false}`. Actions whose
operation fails group recognition report `{id,valid:false}`.

For M: source class vectors -> target class vectors, M† = W_source^-1 M*
W_target. The target-row by source-row coefficient is
<M(source_row),target_row>. Reciprocity compares this with the conjugate of
<M†(target_row),source_row>.

## Exact spatial records

For each task, `truth` is all(a_i==b_i) or all(a_i<=b_i).
Three layouts, in order `summary`, `paired`, `spatial`, each have keys
`name,native,sequential,parallel,marks,area,crossings,derived_answer_cells,
points,rectangles,values`. Point coordinates and rectangle coordinates are Q
strings. Rectangles are [xmin,ymin,xmax,ymax]. Values are Q strings attached
to points; values=[] for spatial. All drawings have no stroke segments, so
proper segment crossings are exactly zero. No claim about total ink crossings
or perceptual visual clutter is made by that metric.

Let n=len(a)=len(b)>0. Summary has points (0,2i), values a_i-b_i for equality,
and values 1 if a_i>b_i else 0 for subset. Its native is `scalar`, sequential
and parallel counts n, and derived_answer_cells=n. Paired has points (0,2i),
(2,2i) in that order for each i, values a_i,b_i, native `scalar`, sequential
and parallel counts 2n, derived_answer_cells=0.

For equality, spatial has native `reflection`; let c=1+max_i(|a_i|,|b_i|).
Points are (-c-a_i,2i),(c+b_i,2i); reflection in x=0 holds iff the task is true.
The bare point coordinates determine b_i-a_i but need not determine a_i and
b_i separately: for n=1, (a,b)=(0,0) and (-1,-1) have the same drawing. The
certified companion task retains the original scalars. No injective source
encoding or exact Q56 coverage of scalar pairs by bare geometry is claimed.
For subset (only Boolean a,b are generated), spatial has native `enclosure`;
points (2i,a_i) and rectangles [2i-1/2,-1,2i+1/2,b_i]. Every point is in the
rectangle union iff the task is true. Spatial sequential count=2n, parallel=1,
derived_answer_cells=0. Marks=#points+#rectangles. Area is
(maxx-minx+1)*(maxy-miny+1), including all rectangle corners. For n=0 all
layouts have empty points/rectangles/values, zero counts/area, truth=true.

The frontier is the sorted list of nondominated layout names minimizing the
six coordinates (sequential,parallel,marks,area,crossings,
derived_answer_cells). Equal vectors do not dominate each other. This is exact only for
these three declared candidates. Scalar counts refer to independent source
scalar/cell readings; reflection/enclosure are ideal parallel primitives.
Summary precomputation and source binding are external, not free reasoning.

## Exact ledger records

`ledger` is the following list; each record has `grammar`, `law`, `tier`,
`source_binding`, `proof`, `counterexample`.

| grammar | law | tier | source_binding | proof | counterexample |
|---|---|---|---|---|---|
| relation_polarity | closure_and_antitone_duality | A | E | P1 | null |
| permutation_simplex | invariant_subset_equals_fixed_vector | A | E | P2 | null |
| orthogonal_coordinates | projection_and_pythagoras | A | E | P3 | null |
| weighted_adjoint | inner_product_adjointness | A | E | P4 | null |
| upper_sets | continuity_equals_monotonicity | A | E | P5 | null |
| reflection_stencil | equality_equals_reflection | A | E | P6 | null |
| enclosure_columns | inclusion_equals_enclosure | A | E | P6 | null |
| raw_pairing | source_orthogonality | E | E | P3 | {matrix:[[1,1],[0,1]],weights:[1,1]} |
| fixed_planar_projection | full_metric_fidelity_above_dimension_two | U | E | P7 | {vectors:[[0,0,0],[0,0,1]],projection:[[1,0,0],[0,1,0]]} |
| rendered_gallery | human_immediacy | U | E | P8 | null |

Counterexample JSON numeric literals above are integers. The mathematical
proofs apply to all valid states of the declared grammar; bindings to arbitrary
mutable source tables are external. Ledger A never asserts that an unchecked
input satisfies field, group, character or topology axioms.
