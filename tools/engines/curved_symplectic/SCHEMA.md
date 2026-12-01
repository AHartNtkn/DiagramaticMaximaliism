# Q84 input and certificate schema · version 1

All numbers below denoting angles, coordinates, slopes, areas, or matrix entries are canonical rational strings: `0`, an integer, or `n/d` with positive denominator, gcd(|n|,d)=1, d>1. JSON numbers are used only for dimensions, iteration counts, and combinatorial counts. Floats and boolean-as-integer values are invalid. IDs are nonempty strings matching `[A-Za-z0-9_.-]+`; each list of named records has unique IDs. Unknown keys are rejected by the checker. JSON duplicate keys are rejected. Hashing uses UTF-8 `json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)`.

## Input

The root has exactly `schema`, `meshes`, `maps`. `schema` is `q84-input-v1`; both lists may be empty, but not both.

### Mesh records

Exactly `id`, `title`, `vertices`, `faces`, `loops`. `vertices` is a list of distinct vertex IDs. Each face has exactly `id`, `vertices`, `angles`; three or four distinct cyclically ordered vertices, with orientation counterclockwise in its Euclidean chart. Triangles have rational angles strictly between 0 and 1, summing to 1 in units of pi. Four-sided faces are squares: all four angles `1/2`. Edges join consecutive listed vertices. Paired incidences must have opposite directions. Each edge has one or two incidences; each vertex link must be one path (boundary) or one cycle (interior); the face adjacency graph must be connected. No duplicate undirected face vertex set, unused vertex, or duplicate undirected edge within a face is allowed. Every surface is thus oriented and may have boundary.

**Metric certification.** A triangle side joining corners i and i+1 has positive relative length `2 sin(pi * angles[(i+2)%3])`; square sides have relative length 1. Set the first face scale to 1. Along a spanning tree of the dual graph propagate positive scale ratios needed for equal paired side lengths. Verify every paired edge equality exactly in Q(zeta_N), where N is the lcm of 4 and twice all angle denominators. Rational polynomial arithmetic modulo Phi_N certifies identities. This proves the existence of a Euclidean metric, with no decimal coordinates or numerical tolerance. It is complete for triangular meshes with the declared rational angles and for meshes admitting the stated square metrics; overall scale is immaterial. The certificate need not store scale choices.

### Loop records

Each loop has `id`, `kind`, plus exactly one of the following payloads.

- `kind: "dual_boundary"`, `vertices: [vertex IDs]`: a nonempty proper selection of interior vertices. The union of their closed barycentric dual cells must be an embedded disk disjoint from the original surface boundary. The verifier constructs its barycentric triangles and checks manifold links, connectedness, Euler characteristic 1, and one boundary cycle. Its boundary must also be a simple dual face strip (no face center repeated, except closure). This latter interface restriction makes visual replay unambiguous. The oriented strip is derived, starting at the lexicographically least face ID; selected primal vertices lie to the left.
- `kind: "strip"`, `faces: [face IDs]`: a list of length at least 3 including the final return to its first face. Consecutive faces must share exactly one edge. The strip may backtrack and has no claimed enclosed disk. The checker computes whether its dual 1-cycle is nonzero in rational homology; `true` proves noncontractibility. The first face and direction are preserved.

A dual boundary retains the oriented edge selected at each cut, including when two faces meet along several edges. For a face-only `strip`, such an adjacency is ambiguous and is rejected. For example, triangle `(c,a,b)` and square `(c,b,d,a)` admit the selected disk `{c}` with route `(f,g,f)` and distinct crossings `b→c`, `a→c`; its angle sum is 5/6 and holonomy is 7/6.

At face edge i, set d(0)=0 and d(i)=sum_(j=1..i)(1-r_j). If f edge i and g edge j are paired, the transported vector's component angle changes by `d_g(j)+1-d_f(i)` modulo 2. Store the unique representative in [-1,1). Prefix turns start at zero and are reduced modulo 2 into [0,2). For a positively oriented disk boundary, the final residue is the sum of enclosed interior defects modulo 2.

### Map records

Exactly `id`, `title`, `dimension`, `steps`, `iterations`, `polygon`, `target`, `pairs`. Dimension is 2 or 4. Iterations is an integer from 0 through 40. Steps is nonempty.

- An affine step has exactly `kind: "affine"`, `matrix`, `translation`. Matrix is square of the declared dimension and invertible; translation has that dimension. Arbitrary invertible rational matrices are admitted, including controls that fail symplecticity.
- A continuous piecewise affine shear step has exactly `kind: "shear_q"` or `"shear_p"`, `knots`, `left_slope`, `right_slope`. Dimension must be 2. Knots is a nonempty ordered list of `[x,y]` pairs with strictly increasing x. Define h by linear interpolation and the supplied exterior slopes. `shear_q` sends (q,p) to (q+h(p),p); `shear_p` sends (q,p) to (q,p+h(q)). Each such step is globally bijective and symplectic on each affine region. Every polygon edge is split at every crossed knot before mapping.

For dimension 2, `polygon` is a simple counterclockwise rational polygon with at least three distinct vertices and strictly positive signed area; adjacent collinear points are permitted if edges have positive length and do not overlap. `target` is another such polygon or null. `pairs` is empty. For dimension 4, `polygon` and `target` are null; `pairs` is a nonempty list of records with exactly `u`, `v`, each a vector of length 4. Coordinates are interleaved `(q1,p1,q2,p2)`; J is block diagonal with blocks [[0,1],[-1,0]]. Matrices act on column vectors. Translations do not alter tangent-vector pairings.

## Certificate

Exactly `schema`, `source`, `input_sha256`, `meshes`, `maps`, with schema `q84-certificate-v1`. `source` is the entire input; `input_sha256` hashes its canonical JSON. Verification with `--input original.json` additionally requires byte-for-byte canonical JSON equality with the independently supplied original input. Certificate record lists preserve source order.

### Mesh result

Exactly `id`, `counts`, `chi`, `closed`, `metric`, `vertices`, `gauss_bonnet`, `loops`.

- `counts`: exactly integer `V`, `E`, `F`, `boundary_edges`, `boundary_vertices`.
- `chi`: V-E+F. `closed`: no boundary edges.
- `metric`: exactly `compatible: true`, `cyclotomic_order: N`.
- `vertices`: source order; each exactly `id`, `angle_sum`, `defect`, `boundary`, `flat`, `slit`, `overlap`. Interior defect is 2-angle_sum; boundary defect is 1-angle_sum. `flat` means defect=0 relative to an open disk or a closed half-disk respectively. For interior vertices, slit=max(defect,0) and overlap=max(-defect,0), in units pi. For boundary vertices both are null; their defect is boundary turning, not interior cone curvature.
- `gauss_bonnet`: exactly `sum` and `target`, both rational strings; sum of interior cone defects plus boundary turning equals target=2 chi.
- `loops`: source order; each exactly `id`, `kind`, `faces`, `crossings`, `prefix_turns`, `holonomy`, `enclosed_vertices`, `curvature_sum`, `disk`, `nonzero_homology`. `crossings` records have exactly `from`, `to`, `edge` (the positively oriented edge in `from`), `turn`. `prefix_turns` has one more entry than crossings. `enclosed_vertices` preserves the supplied selection order for a disk loop and is empty for a strip. `curvature_sum` is a rational string for disk loops, null otherwise. `disk` is true only for validated dual boundaries. `nonzero_homology` is computed for every loop.

### Map result

Exactly `id`, `dimension`, `steps`, `matrix`, `translation`, `determinant`, `pullback`, `symplectic`, `volume_preserving`, `polygons`, `areas`, `packing`, `pairings`.

- For each affine step, the step result is exactly `kind`, `determinant`, `symplectic`, `pullback` with the exact matrix A^T J A. For each PL shear, exactly `kind`, `determinant: "1"`, `symplectic: true`, `slopes` (left slope, interpolation slopes in knot order, right slope).
- If every step is affine, `matrix`, `translation`, and `pullback` describe the entire composition, where the first step acts first. `symplectic` is the exact total test, which can be true even if individual affine steps fail it. Otherwise these three fields are null and `symplectic` is true iff the determinant product is 1 (the total derivative in dimension 2 has this same determinant on every affine region). `determinant` is the constant product of step determinants; `volume_preserving` means determinant=1 (oriented volume). A non-symplectic factor can be undone by a later factor, so classification is always of the composite.
- For dimension 2, `polygons` lists the initial polygon and each complete-word iterate; `areas` lists their signed shoelace areas in the same order. Determinant-negative inputs reverse the area sign on alternating iterates; the initial polygon and target are counterclockwise. For dimension 4 these lists are empty.
- `packing` is null unless a 2D target is supplied, in which case exactly `source_area`, `target_area`, `symplectic_embedding_obstructed`. The last boolean is source_area > target_area, independent of whether the tested map itself is symplectic: it states that NO injective area-preserving real extension can map the source region into the target region. This is an obstruction, not a sufficient embedding criterion.
- `pairings` preserves source order; each has exactly `u`, `v`, `before`, `after`. For 4D maps these are omega(u,v) and omega(Mu,Mv) for the total derivative. For 2D it is empty.

## Reproduction commands

`python3 synthesizer.py inputs/training.json --out certificates/training.json`

`python3 -I checker.py certificates/training.json --input inputs/training.json`

`python3 compile_explorer.py certificates/training.json --out explorer.html`

The compiler calls the isolated standalone checker on every certificate before writing HTML. Its input-only JavaScript calculations are replay logic, not an alternative metric admission checker.

`node test_explorer.js explorer.html`

`python3 run_all.py --clean-room`

## Trust and exactness boundary

The admission tests check topology, genuine Euclidean face metrics, exact rational invariants and real piecewise affine map semantics. Rasterization, SVG trigonometry and display coordinates use finite precision solely for illustration. No displayed decimal or pixel coordinate participates in an acceptance decision. The SHA-256 manifest demonstrates byte integrity relative to a preserved manifest; it is not an external timestamp or an independently signed research protocol.
