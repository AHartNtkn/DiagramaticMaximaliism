# Q82 schema and arithmetic contract

This file is the interface contract for the producer, independent checker and explorer.

## Input: `q82-input-v1`

An input is a JSON dictionary with `schema`, `id`, `title`, `facets`, optional `positions`, `queries`, `field_queries`, `cover`, `filtrations`, and `family`.

- `facets`: arrays of one, two or three distinct nonnegative integer vertex IDs. The complete complex is their nonempty subset closure. Vertex order and every simplex orientation are increasing numerical order. Duplicate facets are rejected. Facets need not be inclusion maximal.
- `positions`: dictionary from every decimal vertex ID to two finite drawing coordinates, or omitted entirely for a deterministic circular layout. Coordinates have no algebraic meaning.
- `queries`: array of `{name, chain}` with distinct nonempty names not beginning with the reserved prefix `__`. `chain` is an array of `[edge, integer]` terms; an edge is two ordered distinct vertex IDs, and reversing them reverses its coefficient. The producer adds automatic boundary, free and torsion examples when available.
- `field_queries`: optional array of `{name,ring,chain}` for an arbitrary cycle over just one specified field. Ring is `F2` or `Q`; F2 input coefficients are arbitrary integers reduced modulo two, and Q coefficients are canonical rational strings. The edge terms use the same orientation convention. Names are distinct within this separate namespace and may not begin with `__`. This accepts F2 cycles whose submitted nonnegative lift is not an integral cycle, and fractional rational cycles.
- `cover`: optional `{A, B, query}`; A and B are facet lists defining subcomplexes, and `query` names an input query. Their union must equal K.
- `filtrations`: nonempty array of `{name, default_by_dimension, values}` with distinct nonempty names not beginning with the reserved prefix `family:`. Defaults are three rational strings, all validated even if their dimension is absent; `values` is a required list of `[simplex, rational]` overrides. A rational string is a canonical integer or `numerator/positive_denominator`. All values must be face-monotone. At least two filtrations request a matching between the first two.
- `family`: optional `{range, default_by_dimension, affine}`. `range` is two rational endpoints in strictly increasing order. Each dimensional default is `[intercept, slope]`; each override is `[simplex, intercept, slope]`. Values at parameter t are intercept+slope*t. Monotonicity is checked at both endpoints. Every isolated equality of two simplex values in the closed range is a wall; permanent equalities use the fixed tie order. The producer evaluates endpoints, walls, and one midpoint in every open chamber.

## Certificate: `q82-certificate-v1`

The certificate embeds the complete `input`. Canonical simplices are `vertices` as an integer array, `edges` and `faces` as lexicographically sorted arrays, under `complex`. `complex.simplices` concatenates singleton vertices, edges, faces. `complex.positions` copies drawing coordinates or supplies a deterministic layout.

`boundaries.d1` is the vertex-by-edge integer boundary and `boundaries.d2` is edge-by-face. Matrix entries are integers; a matrix with zero rows is `[]`; the contextual chain ranks determine its column count.

`snf` has integer matrices `U`, `V`, `Uinv`, `Vinv`, `D`, integer `rank`, and `torsion`. They satisfy `U*d2*V=D`, both orders of each inverse equation, positive diagonal nonzero entries forming a divisibility chain, and all other entries zero. Each torsion entry is `{index, order, cycle, chain, detector}` where cycle is column index of Uinv, chain is column index of V, detector is row index of U, and order is the corresponding diagonal integer greater than one.

`homology` has `rank_d1`, `rank_d2_Q`, `rank_d2_F2`, `betti_Q`, `betti_F2` (dimension 0,1,2), `free_rank`, and `torsion` (integer invariant factors greater than one).

`queries` entries have `name`, integer edge vector `z`, and `F2`, `Q`, `Z` witnesses. Field witnesses are `{kind:"bound",chain}` or `{kind:"separate",alpha,pairing}` with nonzero pairing. F2 vectors use 0/1; Q vectors and pairing use canonical rational strings. Integer witnesses are `{kind:"bound",chain}` or `{kind:"obstruct",row,modulus,detector,pairing}`. Modulus zero means an exact integer annihilator of d2; positive modulus is an integer greater than one, dividing every entry of detector*d2 but not detector*z. Explicit input query names and chains must be present unchanged; every extra query is checked in full.

The optional certificate `field_queries` array defaults to empty. Its entries are `{name,ring,z,witness}`. `z` uses canonical bits for F2 and canonical rational strings for Q; `witness` is the corresponding field-witness form above. The checker verifies the cycle equation in the selected field, every witness identity, and preservation of each explicit field query.

`mv` is null or `{query,A,B,overlap,a,b,p,components,component_sums,betti_A_Q,betti_B_Q}`. A/B/overlap are dictionaries of canonical vertex/edge/face index arrays. `z=a-b`, `d1*a=d1*b=p`, a and b have the specified supports, p is supported on the overlap, and components partition overlap vertex IDs. Each component sum is the sum of p at those IDs. The checker computes these partitions and homology ranks independently.

`persistence` is an array. Each entry has `name`, `values` in canonical simplex order, `order` (canonical indices sorted by value, dimension and lexicographic vertices), sparse column arrays `R` and `V` in filtration order, and `intervals`. Sparse columns are strictly increasing lists of row indices. V is homogeneous upper unitriangular. R=boundary*V over F2, R is reduced (distinct nonempty-column maximum indices), and the checker replays the fixed left-to-right algorithm independently.

Each interval is `{dim,birth,death,birth_index,death_index,cycle,killer,zero}`. Indices here refer to filtration order; cycle and killer are sparse canonical simplex indices. Death and killer are null for infinite intervals. Finite cycle is R at the death column, finite killer is V there; infinite cycle is V at the unpaired zero column. Zero records birth=death and is omitted from matching diagrams. Intervals sort by birth_index.

`family` is null or `{range,affine,walls,samples}`. Affine is an array of `[intercept,slope]` in canonical simplex order. Walls are all distinct rational roots of nonconstant pairwise value differences in the closed range, sorted. Samples are `{t,name}` for endpoints, every wall, and every open-chamber midpoint, sorted and deduplicated. Persistence names are `family:<canonical t>`.

`matchings` is an array of `{left,right,epsilon,distance,permutation,strict_hall}` for requested fixed filtration pairs (initially the first two). Epsilon is the maximum pointwise simplex-value difference. Remove zero intervals. If A has n intervals and B has m, the augmented graph has n+m vertices per side: left A then m diagonal copies; right B then n diagonal copies. Real-real costs require equal dimension and compatible finite/infinite endpoints; finite cost is max endpoint difference, essential cost is birth difference. Real-diagonal cost is half lifetime, infinite for essential intervals; diagonal-diagonal cost is zero. `permutation[i]` is the matched right index. Its maximum cost must equal distance and distance<=epsilon. If distance>0, `strict_hall={left,neighbors}` is a nonempty left-index subset with its exact neighborhood under costs strictly less than distance and strictly fewer neighbors. For distance=0 it is null. This proves global optimality.

All verifier failures must raise a caught validation error and return nonzero status. Success includes a JSON report with `status:"VERIFIED"`, isolated-mode status and no sibling imports. Code must not branch on world IDs or titles.
