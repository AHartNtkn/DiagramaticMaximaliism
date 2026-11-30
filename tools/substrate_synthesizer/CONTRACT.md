# Executable interfaces

Raw input has exactly `sorts`, `relations`, `operations`, `tasks`. Sorts have
`id,elements`; relations `id,sorts,tuples`; operations `id,inputs,output,table`,
where each table entry has `args,value`. Missing operation rows are undefined.
Identifiers are arbitrary nonempty strings. No cross-sort element equality is
implicit. Tasks have `id,variables,expression`; variables is an ordered list of
`{id,sort}` or `{id,subsets}`. Quantifiers bind `{var,sort,body}`.

Expression grammar (single constructor per dictionary):

- `{"var": identifier}`; `{"const": {"sort": sortid,"element": elementid}}`.
- `{"op":{"symbol": opid,"args":[expressions]}}`.
- `{"rel":{"symbol": relid,"args":[expressions]}}`.
- `{"eq":[e,e]}`, `{"leq":[e,e]}`, `{"not":e}`, `{"and":[e,...]}`,
  `{"or":[e,...]}`; no Boolean short circuit in the declared reader.
- `{"exists":{"var":id,"sort":sortid,"body":e}}` and `forall` likewise.
- `{"distance":{"symbol":relid,"args":[e,e]}}`.
- `{"row_leq":{"symbol":relid,"args":[e,e]}}` compares incidence rows.
- `{"adherence":{"symbol":relid,"args":[point-expression,set-expression]}}`
  is true iff every column incident to the point intersects the set. On a
  certified topology this is membership in topological closure.

Normalized task symbol/sort/element references are integers; variable IDs and
task IDs are retained only as binders/labels. Normalized mathematical data S
has `sizes,relations,operations`. Relations have `sorts,tuples`; operations
`inputs,output,table`. All tuple rows sorted lexicographically.

Bundle keys: `normalized`, `maps`, `tasks`, `structural`, `scenes`, `observations`,
`quality`, `comparisons`. Maps has `sorts:[rawSortId]`,
`elements:[[rawElementId]]`, `relations:[rawRelationId]`,
`operations:[rawOperationId]`. A map is normalized-index -> raw identifier.
Structural schema is supplied by structural.py. Checker verifies every map
and normalized task against raw input, independently of canonicalization.
Canonicalization minimizes mathematical tables first. Only among tied
structural minima does alpha-normalized task syntax select a witness; identical
symbol definitions are ordered by first task reference. Task and binder labels
are excluded from this tie-break. Structural discovery is unchanged by tasks.

Every scene is `{id,substrate,focus,data,geometry}`. `id` is an integer.
Focus is `{sorts:[indices],relations:[indices],operations:[indices]}`.
Scene data is a complete finite mathematical reading, with no prose/verdict.
Geometry is `{nodes:[{key:[...],x:int,y:int}],edges:[{a:[...],b:[...]}],cells:[{key:[...],x:int,y:int,value:JSON}]}`.
Every node and cell counts as one mark, every edge as one mark. Nodes and
cells have distinct centers; edges join distinct listed nodes. Geometry keys
are semantic addresses, never free decorative marks. Crossing count counts
proper intersections of nonincident straight edge segments. Also count
nonincident node-on-edge incidences and equal node/cell centers.
All grid panes obey both directions of the row/column correspondence: two
cells have equal y exactly when their first arguments agree, and equal x
exactly when their remaining argument tuples agree. Concept covers rise
strictly in y. Original domain identifiers are public query keys. Text labels
spell existing mark keys; they are not separately counted semantic marks.

Substrates and exact data:

1. `operation_table`: `{sort,operations:[operation indices],tables:[raw normalized op table]}`.
   Cell keys `["op",operation,*args]`, with value output integer or null for
   every argument tuple, including undefined ones. No nodes/edges. x/y are
   injective grid positions determined by the generator; checker verifies
   each operation's first argument is its row and remaining tuple its column.
2. `product_grid`: `{algebra,product,coordinates,factors:[congruence records]}`.
   Exactly the referenced structural product and its two congruences.
   Nodes `["element",sort,x]` at (120+70*c0,100+70*c1).
   Cells `["factor",factorIndex,operation,*quotientArgs]` give quotient output
   or null. No edges. Two coordinate reads plus two factor cell reads plus
   one inverse coordinate read cost 5 for binary operations (arity+3).
3. `quotient_fibres`: `{algebra,congruence,map,quotients,lifts:[raw op tables]}`.
   Exposes one proper nontrivial congruence and every exact operation lift.
   Nodes `["element",sort,x]`, `["class",classIndex]`, and
   `["application",operation,*args]` for every defined operation row.
   Edges class->its elements and application->output element. Application
   node itself is a labelled input tuple. Cells `["quotient",operation,*args]`
   give all quotient outputs/null. Original partial operation is read by
   matching an application node and following its output edge. Reading it
   costs arity+3 (input classes, quotient, lift, output). Undefined tuples are
   detected by absence after a full application lookup, still one primitive.
4. `incidence_matrix`: `{relation,rows,columns,tuples}`; rows/columns are integer
   counts. Every cell `["relation",relation,p,q]` gives Boolean incidence.
5. `bipartite`: same data. Nodes `["row",p]` at (80,60+35*rankL(p)),
   `["column",q]` at (360,60+35*rankR(q)); edges iff incidence. A pair inspection
   costs one. Geometry includes all vertices, even isolated ones. Generator
   minimizes crossings over ALL two-layer row/column permutations; quality
   includes `layout_minimum` verified by complete enumeration.
6. `concept_hasse`: `{relation,concepts,covers,point_anchor,column_anchor}`.
   point_anchor[p] is the concept generated by singleton p; column_anchor[q]
   has extent equal to that column's extension. Nodes `["concept",i]`,
   edges exactly covers. Cells `["point_anchor",p]` and `["column_anchor",q]`
   carry anchor indices and are separate labelled keys. Incidence is upward
   reachability from point anchor to column anchor. Read costs 2 anchor reads
   plus one probe for each unordered concept pair: 2+c*(c-1)/2. (The full
   directed cover relation is observed; its orientation is upward.)
7. `node_link`: `{relation,vertices,edges,distances}`. Nodes `["vertex",x]`
   at distinct integer points on the parabola (60+45*r,60+6*r*r) in some
   vertex order, edges equal graph edges. Minimize proper crossings over
   all permutations; quality `layout_minimum` verifies complete enumeration.
   Adjacency costs 1. Distance observes all n*(n-1)/2 edge slots, then computes
   shortest path; arithmetic is free in this probe model.
8. `cut_panel`: `{relation,coordinates,cuts}` only for graph obstruction=null.
   Cells `["bit",vertex,dimension]` carry bits. Each vertex and bit dimension
   is labelled. Distance and adjacency each cost 2*dimension bits, returning
   Hamming distance or equality to 1, respectively.
9. `distance_panel`: `{relation,distances}` only for an eligible graph with
   non-null obstruction. Cells `["distance",u,v]` carry exact distance.
   Distance and adjacency each cost one cell; adjacency iff distance=1.

All scenes are exact for their focus reduct; missing symbols explicitly lose
their whole tables. Each sort in focus retains distinct original elements.
No scene claims a global factorization of unrelated relation symbols.

Quality record per scene:
`{scene,loss:{collapsed_pairs:0,omitted_entries:int},marks:int,cells:int,
crossings:int,node_edge_incidents:int,coincidences:int,layout_minimum:int|null,
tasks:[{task:int,answers:[JSON]|null,costs:[int]|null,cases:int,unsupported:bool}]}`.
Omitted entries counts all argument tuples for omitted operation symbols and
all possible Boolean tuple cells for omitted relation symbols. A task is
unsupported iff a referenced symbol is outside focus (or operator requires
an inapplicable relation). Never silently read the raw table for a scene.
Variables enumerate Cartesian products in declaration order, element range
0..n-1 or all subsets in bitmask order. Return null for undefined operation;
operations applied to undefined arguments remain null without a table probe.
Equality treats null as a distinguished undefined result (null==null true),
and leq involving null is false. Quantifiers exhaust all assignments, sum
costs, and use normal Boolean semantics. No cache. row_leq costs 2*m incidence
reads. adherence costs (1+|A|)*m incidence reads. Evaluate every such read,
even if an earlier condition decides the Boolean result.

Observations is the exact public observation dictionary in observations.json.
Checker accepts optional third CLI argument to supply that dictionary, rejects
unknown models, and recomputes all answers/costs from the scene reading. Raw
evaluation must give identical answers for every supported task.

Comparisons are computed separately per task from cost vectors:
`[collapsed_pairs,omitted_entries,unsupportedCases,totalTaskProbes,marks,crossings,node_edge_incidents,coincidences]`.
Use weak-all/strict-one Pareto dominance and separately all-strict dominance.
Report each task's frontier and all ordered dominating scene pairs. Layout
minimum applies ONLY to the declared two-layer or convex order class.
