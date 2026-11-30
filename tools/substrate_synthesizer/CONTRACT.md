# Revision 2 executable contract

Raw input, task grammar, normalization, and algebra/incidence/graph structural
certificates retain revision 1 semantics. `operation_laws` adds exact total
homogeneous binary table laws and translation-composition traces. No input tags.
All indices below are normalized indices. n means the relevant sort cardinality.
All operations in a structural algebra carrier are total homogeneous operations.

Bundle: `{normalized,maps,tasks,structural,scenes,observations,quality,comparisons}`.
Scene: `{id,substrate,focus,code,geometry,ledger}`; focus has sorts,operations,
relations arrays. No verdict labels/prose are part of the semantic scene.

## Carrier grammar, independent of any supplied input

1. `symmetric_table` and baseline `raw_table`:
`{sort,n,ops:[{symbol,arity,mode,entries:[{args,value}]}]}`. Mode full has
one entry per n^arity tuple. Mode symmetric requires arity 2 and stores only
x<=y; f(x,y) reads entry(min(x,y),max(x,y)). All values are in 0..n-1.
A symmetric table has at least one symmetric operation; raw_table has only full.

2. `fiber_bundle`:
`{sort,n,blocks,ops:[{symbol,arity,quotient:[{args,value}],residuals:[{args,index}]}]}`.
Blocks partition 0..n-1 into k proper nontrivial classes. Quotient is total on
k^arity. For each original tuple a, residual index is typed by the block selected
by quotient(class(a)); decoded value is that block's index-th member. Thus the
selected equivalence is a congruence for every wellformed code. Residual digits
are not unconstrained full operation outputs.

3. `product_grid`:
`{sort,n,dimensions:[k,l],coordinates:[[i,j]],ops:[{symbol,arity,factors:[entries0,entries1]}]}`.
k,l>1 and coordinates bijects the n original elements with k*l pairs. Each factor
is a total table on its own carrier. Decode coordinatewise then invert the
bijection. The two coordinate kernel congruences and factor independence follow
for every wellformed code; factor associativity/commutativity do not follow.

4. `latin_table` and `translation_matching`:
`{sort,n,operation,lehmer:[[digits] per row]}`. A row has n digits, digit j is
in 0..n-j-1. Decode a permutation by successively deleting that indexed entry
from the ordered unused list. Row cancellation is structural; column
cancellation, two-sided identity and associativity remain external. Calling a
verified instance a Latin square does not claim every permitted configuration
has bijective columns. Both carriers have the same permutation parameters but
genuinely different incidence geometry and reading rules.

5. `order_hasse`:
`{relation,sorts:[ps,os],classes,heights,edges,generators}`. Classes partition all
original points. Edges are distinct ordered class pairs rising strictly in
integer height. Native order is reflexive transitive reachability. There is one
set of generator class indices per original column. Decode R(p,U) iff some
class g in generators[U] reaches class(p). Native order is automatically a
partial order on class IDs; columns are automatically upward closed. Equality
of that native order with the input's row-inclusion quotient is an external
faithfulness condition, not part of wellformedness. The entire column family
being a topology is external.

6. `order_regions`:
`{relation,sorts:[ps,os],classes,site_count,masks,generators}`. Masks are pairwise
distinct nonempty subsets of 0..site_count-1, one per class; 1<=site_count<=8. Native order is mask
inclusion. Incidence uses upward generation as in order_hasse. Thus reflexivity,
transitivity, antisymmetry and upward closure are structural. Native geometric
regions realize exactly this inclusion order; no arbitrary extra regions.

7. `simple_graph`:
`{relation,sort,n,edges}`. Edges are distinct unordered pairs encoded u<v. No
loops or directed edges. Decode adjacency by unordered membership. Symmetry
and irreflexivity are structural; connectedness and bipartiteness external.

8. `cut_panel`:
`{relation,sort,n,bits}`. n pairwise distinct bit rows of one positive width d.
Decode adjacency iff Hamming distance is 1. Symmetry, irreflexivity, bipartiteness,
coordinate consistency are structural. Exact graph-distance = Hamming-distance
and connectedness are external unless n=2^d (then all cube vertices occur).

9. `symmetric_distance`:
`{relation,sort,n,entries:[{args:[u,v],value:positive_integer}]}` for u<v.
Native displayed distance mirrors entries and fixes diagonal 0. Adjacency iff
value=1. Symmetry/irreflexivity are structural; displayed triangle inequality
and equality with the decoded graph shortest-distance remain external.

10. baseline `raw_matrix`:
`{relation,sorts:[ps,os],rows,columns,values:[[bool]]}`. Every Boolean independently
variable. No discovered structural law absorbed.

11. negative baseline `sign_rail`:
`{values:[bool]}`. The parameters are the discovered total binary operations'
associativity flags followed by incidence topology flags followed by graph
isometry flags, in catalogue order. No original symbol in focus, all original
sorts omitted. Arbitrary bit values are wellformed. Exact supplied verdict
projection is independently checked, but zero laws are structural. Does not
qualify toward the two required carriers.

All list-of-set encodings use increasing elements; operations ordered by symbol;
tables lexicographically ordered by args. All dimensions and indices are integers,
not Booleans. Carrier validation precedes comparison with input tables.

## Routing

Per homogeneous operational reduct whose operations are ALL total: raw_table;
symmetric_table iff at least one binary operation commutes; fiber_bundle for
every proper nontrivial congruence; product_grid for every certified nontrivial
binary product. Per total homogeneous binary row-bijective operation: latin_table
and translation_matching. Per nongraph binary incidence: raw_matrix, order_hasse,
order_regions from the row-preorder quotient. Per eligible graph (symmetric,
irreflexive, connected, nonempty): simple_graph plus cut_panel when isometric,
else symmetric_distance. One sign_rail baseline per input. Full focus reduct
fidelity is mandatory; focused views explicitly lose other symbols.

## Geometry

`{nodes:[{key,x,y}],cells:[{key,x,y,value}],edges:[{a,b,directed}],
regions:[{key,tiles:[[x0,y0,x1,y1]],members:[site_keys]}],
panes:[{key,nodes:[node_keys],cells:[cell_keys]}]}`.
Integer coordinates; site keys globally unique. Every site belongs to exactly
one semantic pane. Every edge joins two distinct nodes. Regions have positive
integer rectangles with disjoint interiors within that region; empty union is
allowed. Members are EXACT closed-point containment among all scene sites.
There are no arbitrary/decorative semantic panes, regions, sites, or edges.

Base matrix routine: first argument is row, remaining tuple is column in
lexicographic order (nullary uses one row/column). One pane per displayed matrix.
Every corresponding row/column equality is bidirectional. Values below are
read from emitted sites; geometry must bind each to its carrier parameter or
deterministically derived value. Code-only facts never substitute for missing
marks.

- table carriers: cells [op,oi,*args], mirrored full matrix for symmetric mode;
  pane [op,oi] for each op; no other marks.
- latin_table: cells [op,oi,a,b], pane [op,oi].
- product_grid: nodes [element,sort,e] at (100+60*i,100+60*j), all in pane
  [coordinates]. Regions [fibre,dimension,value] are the minimal padded (12)
  rectangles enclosing exactly the nodes having that coordinate. Factor cells
  [factor,fi,oi,*args] in one pane [factor,fi,oi] per factor op, below coordinates.
- fiber_bundle: element nodes [element,sort,e], class nodes [class,c], application
  nodes [application,oi,*args] with edges class->its members and application->
  decoded output, all undirected. One main pane [fibres]. Regions [fibre,c]
  are rectangles padded by 16 horizontally and 14 vertically, enclosing exactly the elements of that class (not class
  nodes). Quotient cells [q,oi,*classargs] and residual cells [res,oi,*args], each
  in their own [q,oi]/[res,oi] matrix pane.
- translation_matching: for each row a, nodes [L,a,stage,x] stages 0,1 and all x,
  edges 0,x -> 1,f(a,x), one pane [translation,a]. For EACH pair a,b a separate
  pane [compose,a,b] with [C,a,b,stage,x] stages 0,1,2 and all x. Edges are
  0,x -> 1,f(b,x); 1,x -> 2,f(a,x); 0,x -> 2,f(f(a,b),x). Directed. Geometric
  two-edge vs direct endpoints coincide exactly when the corresponding
  associativity equation holds. No verdict badges; all n^3 traces are exposed.
- order_hasse: nodes [class,c] with height strictly increasing upward in y;
  directed edges are code.edges. Pane [order]. Cells [class_of,p] value class;
  pane [anchors]. Cells [generator,U,c] Boolean membership, pane [generators]
  (rows U,columns c). Every point and column retained via these observations.
- order_regions: nodes [site,i] at (60+40*i,80), pane [sites]. Region [downset,c]
  has one square per site in masks[c], half-width 5+len(mask), centered there.
  Other cells/panes same as order_hasse, below sites. Strict geometric union
  inclusion agrees exactly with strict mask inclusion. Native inclusion itself
  is the order, not a precomputed truth label.
- simple_graph: nodes [vertex,v] at (60+45*r,60+6*r*r) for a permutation rank r;
  undirected code edges. Pane [graph]. Chosen order minimizes proper crossings
  over ALL n! orders (fixing reversal/rotation optional exact optimization).
  Forced crossing bound is ONLY for this convex-placement class.
- cut_panel: cells [bit,v,j], pane [bits] with rows v/columns j; node [vertex,v]
  in pane [states] to their right. Region [cut,j] is union of padded squares at
  the state nodes whose bit j=0. No independent adjacency edges.
- symmetric_distance: cells [distance,u,v] full n*n matrix; pane [distance].
- raw_matrix: cells [relation,ri,p,q] full Boolean matrix; pane [relation,ri].
- sign_rail: cells [flag,i], value code.values[i], y determined by Boolean and
  distinct x by i; one pane [rail]. Zero other marks, zero qualifying laws.

Exact carrier construction coordinates and semantic pane sets are frozen in
synth.py. Checker independently enforces permitted spatial constraints, exact
mark values, edge sets, region sets and members, and exact pane membership.

## Ledger and proofs

carriers.py declares deterministic finite law registry, proof-rule vocabulary,
scopes and constructive counterconfigurations; checker.py independently
reimplements all rules and verifies all entries. Each ledger partitions all
registered laws applicable to that carrier, with actual-instance Boolean truth
for external checks. Absorbed laws require an input-independent proof schema:
unordered-argument address, dependent-output-fibre typing, coordinatewise
product, deletion-permutation induction, strict-height reachability, finite-set
inclusion with distinct masks, upward generation, unordered-edge address,
Hamming-one parity, complete cube, or mirrored positive distance. None may use
'input passed the law' as proof of universality. Generic table functionality
or finite typing alone do not qualify.

Excluded classes are negations of those exact scoped structural predicates.
Admitted invalid states are complete wellformed countercodes preserving the
fixed dimension/signature/partition skeleton, plus independently computed law
failure witnesses. It is not asserted that every unabsorbed predicate must
have a counterexample in every cardinality. A blank external witness is not
proof of enforceability. Baselines have empty absorbed lists and qualify false.

## Observations and quality

Declared exact reader is eager, no cache, no Boolean short circuit, arithmetic
free. A cell/site/edge-slot probe has unit cost. Original variable assignment
and expression semantics match revision1, including null undefined behavior.
Lookup costs: tables/matrices/distance cell=1; matching operation=2;
factor/fibre operation=arity+3; graph adjacency=1, shortest path=n(n-1)/2;
cut adjacency/distance=2*d. order_hasse incidence=1+k+k(k-1)/2 (anchor, generators,
all possible oriented edge slots); order_regions incidence=1+k+2*k*site_count
(anchor, generators, mask-pair membership probes). row_leq and adherence compose
these incidence probes as in revision1. Native order could support cheaper
specialized observations; these are not silently assumed.

All 11 geometry metrics use exact arithmetic: marks, proper_crossings,
node_edge_hits, coincidences, enclosure_pairs, convex_regions, compactness_sum,
grid_alignment_pairs, reflection_matches, translation_matches,
crossing_free_reach_pairs. Details in geometry.py and the independently
implemented checker. Reflection/translation refer to decorated site alignments,
not automatic semantic graph automorphisms. Convex/compactness uses union area
and convex hull area; empty regions contribute zero. Enclosure counts strict
inclusions of nonempty unions. Forced crossings: exact convex-order minimum
for simple_graph, with class named; for order_hasse, exact minimum over class
permutations within each existing equal-height level's geometric slots. Other
geometries receive a zero certified universal lower bound (not a claim their
template minimum is zero).

Quality records declare all omitted raw-table coordinates, collapsed pairs,
per-task answers/probe vectors, total and worst-case cost, geometry measurements,
and forced bound. Compare each task separately: loss, unsupported cases, total,
worst, marks, crossings, node hits, coincidences and forced bound are costs;
enclosure/reflection/translation/grid/convexity/compactness/reachability are
benefits. Sequential frontier omits parallel metrics; joint frontier uses all.
Weak-all/strict-one Pareto dominance and all-strict dominance are reported
separately. No weighted scalarization and no hardware/perceptual speed claims.

## Freeze and transfer

All executable modules, schema, observation policy, carrier/proof/metric
vocabulary, developer controls and tests freeze by SHA256 before independent
selection of a new theory. The order-5 pair is a development control. Earlier
revision's S3 is also excluded from the new unseen selection. After freeze
only a new schema-conforming input, provenance, results, gallery and report
may be written; frozen code must remain byte-identical.

## Final certificate refinements

Every structural region's members must be exactly its typed semantic members,
not merely all sites geometrically enclosed. Product/fibre regions admit only
their selected element nodes; downset regions only selected site nodes; cut
regions only the selected state nodes. An unrelated cell/anchor translated
into a region is rejected even if its geometric-members list and metrics agree.

Each ledger additionally has input_obligations, a complete sorted list of
{law,scope,holds,enforcement,proof_rules}. Every discovered operation, congruence,
product, incidence/order/topology and graph/cut claim is accounted for in every
view. Enforcement is absorbed only when a native proof applies to that exact
retained scope; external means the supplied instance still requires checking;
omitted means some required original sort/symbol is absent from the focus.
The native ledger remains raw-independent; this binding is a separate pass.

Quality additionally records qualifies. Each sequential/joint comparison has
feasible_frontier over supported tasks and structural_frontier over supported,
qualifying scenes, recomputed on those restricted candidate sets. The original
frontier includes unsupported lower-bound diagnostics and is not presented as
a set of usable answers. Neither feasibility nor qualification adds a scalar
weight. Matrix spacing is square (40 units on both axes), so mirrored binary
tables have genuine diagonal reflection alignment.

### Generator placement versus checker equivalence

Numerical matrix spacing and placement of auxiliary panes below other panes
are deterministic generator conventions. The checker admits other integer
placements that preserve the declared row/column address incidence, required
order directions, exact typed region memberships and other carrier-specific
bindings. It measures the submitted geometry anew. In particular, an anchor
pane outside every structural region may be above or below the order sites;
variable matrix row/column gaps can be accepted. Thus acceptance does not
assert byte-identical generator layout or diagonal reflection for every
accepted matrix placement. It certifies the combinatorial carrier law and
the exact spatial measurements actually reported for that placement.
