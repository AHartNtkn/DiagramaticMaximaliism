# Q59 disclosed vocabulary

This is the human-readable specification of the primitive algebra. The accompanying JSON manifest is the machine-readable inventory. `kernel.py` implements the new typed expressions; `expansion.py` interprets the compiled compatibility expressions. `PROOFS.md` proves the inference rules and countercode theorems. No primitive receives an input filename, a theory name, a domain tag, or a source-law verdict.

## 1. Conventions and type discipline

`Fin(n)` means the finite token indices `0,...,n-1`. Index equality is exact identity in its declared sort. Equal cardinalities do not identify distinct input sorts. Internally numbered ports can be renamed bijectively without changing the mathematical structure.

Every record has exactly the declared fields. Booleans are not accepted as integers. Every index is range-checked. A constructor parameter is actual finite data, not a Python callback or an arbitrary predicate. A child expression is decoded by its declared primitive semantics.

There are three different equalities:

- Equality of complete typed function records: equal source vertex, target vertex, and all function values.
- Equality of permutations: equal target token at every source token.
- Equality of two exported operations in an overlay: equal signatures and every operation value.

Coordinate equality between different scene-site records is none of these equalities. Scene edges refer to semantic site keys. Labels and SVG text do not supply algebraic information to the checker.

All finite sizes belong to the mathematical type families. Runtime guards admit source sorts of size at most eight, at most 250,000 canonicalization trials, expression depth at most 32, and at most 4096 records in a core closure. These are reported computational limits. A failed resource guard is not a proof that no mathematical encoding exists. External countercodes use the parametric schema and can exceed the input-size bound; the registry's countercodes need at most fifteen algebra elements.

## 2. The fifteen new core combinators

The `op` field is an expression constructor, not an input-domain tag.

| Constructor and fields | Exact native well-formedness and decoding | Law rule |
|---|---|---|
| `matching(digits)` | With `n=len(digits)`, digit `j` lies in `Fin(n-j)`. Delete that indexed token from the unused-token list. Result is a function `Fin(n)→Fin(n)`. | The output is a bijection by deletion induction. Empty matching is allowed as the complement used by `fix`; a family degree must be positive. |
| `fix(point,child)` | Child is a matching of degree `n-1`; `point∈Fin(n)`. Transport the child along the ordered complement of `point` and extend by `point↦point`. | Bijection and the designated fixed point. |
| `family(children)` | A nonempty list of equal-degree positive matchings, either all free or all `fix`. A fixed family has exactly `n` rows and row `a` fixes point `a`. Application is `f(a,b)=child_a(b)`. | Row bijectivity; also idempotence for the fixed family. |
| `transpose(child)` | Child is a binary operation. Exchange the two input positions and transpose its decoded table; output sort is retained. | Swap row/column bijectivity and left/right self-distributivity. Preserve idempotence, commutativity, associativity, and two-sided-identity status where well-typed. |
| `saturate(children)` | A nonempty list of distinct equal-positive-degree matching seeds. Close under conjugation by each seed and its inverse. Deduplicate by extensional matching equality. | Produces precisely the union of their conjugacy orbits under the generated permutation group. It is closed under conjugation by every resulting matching. |
| `conjugate(child,order)` | Child is `saturate`. `order` is a bijection of the complete saturated matching set. Elements are those ordered matchings; output is the unique matching equal to `p q p⁻¹`. | Row bijectivity, idempotence, left self-distributivity. |
| `overlay(children)` | Exactly two operation expressions with equal signatures and equal complete decoded operations. Both expressions remain explicit. Return their one common operation. | Union of child A laws, with a common interpretation. E requires a countercode satisfying the entire overlay. |
| `quiver(vertices,source,target)` | Positive vertex count; equal nonempty arrow endpoint lists; every endpoint is a vertex index. Parallel arrows retain different arrow indices. | Supplies typed incidence only. No category equation follows merely from an endpoint drawing. |
| `pullback(child)` | Child is `quiver`. Derive exactly the ordered pairs `(a,b)` with `target[a]=source[b]`. No other pair has an address. | Exact composability domain. |
| `mark_units(child,arrows)` | Child is `pullback`; exactly one arrow per vertex, and that arrow is a loop at the vertex. | Supplies typed identity candidates; it does not force their identity equations. |
| `erase_units(child)` | Child is `mark_units`. Mark unit-containing composable pairs as having a derived output equal to the other argument. | Identity equations; these outputs have no writable choice digit. |
| `choose(child,digits)` | Child is a pullback, marked pullback, or unit-erasing pullback. For each nonreserved composable pair, choose one arrow from `Hom(source[a],target[b])` by its local index. Exact digit count is required. | Composable-domain and output-endpoint laws; identities also hold after `erase_units`. Associativity requires a countercode or a stronger construction. |
| `functions(sizes,generators)` | A nonempty list of positive token-set sizes. Each distinct generator has exactly `source`, `target`, and one `values` target index per source token. Several source tokens may have the same target. | Typed total finite functions; no target-theory test. |
| `closure(child)` | Child is `functions`. Add the identity function at each vertex, then saturate under every composable ordered pair of actual functions. Equality uses the complete typed function record. | All four category predicates: composability, endpoint correctness, identities, associativity. |
| `reindex(child,order)` | Child is `closure`; `order` is a bijection of its complete function-record list. Transport arrow indices, all composites, and units. | Preserve every category law and all retained distinctions. |

The spelling `erase_units` describes a derived ambient output. There is no independently writable unit-product cell followed by a repair pass. It therefore has an A rule, not an undeclared local-enforcement L rule.

### 2.1 Compositional productions actually searched

For each total binary operation, using its numeric signature and values:

1. Construct `family(matching)` when its rows are bijections of the output set.
2. For a homogeneous operation, construct `family(fix(matching))` when the exact fixed-point insertion decodes to it.
3. For a homogeneous operation, construct `conjugate(saturate(matching))` when its translation matchings are distinct, their orbit has no extra elements, and conjugation decodes exactly to the source operation.
4. Repeat those productions for the transposed operation and wrap the resulting term in `transpose`.
5. For each pair of basic productions whose A sets are incomparable, construct one `overlay` if the projections decode identically and every E entry has a whole-overlay countercode.

For each typed combination of total unary source/target maps, a partial homogeneous arrow composition, and any compatible total unary identity map, construct:

- `choose(pullback(quiver))`, or the marked-unit variant when an identity symbol is retained;
- the unit-erasing variant when its derived products are faithful;
- `reindex(closure(functions))` from the regular incoming-arrow action when its entire decoded source/target/composition/unit data is faithful.

Bindings of source, target, composition, and any identity symbol use distinct operation records. The search examines all signature-compatible bindings; it does not choose them by symbol spelling. It is exhaustive for these productions. It does not enumerate every AST up to the depth guard or every finite permutation embedding.

The search certificate records construction counts for operation productions and for endpoint-role bindings that pass the typed domain and endpoint checks. Rejected endpoint-role bindings are filtered before that record is emitted. A zero count is a boundary of this finite production fragment, not a proof that no expression in the entire algebra can encode the input. True source laws are not copied into the A list. The A list comes from expression rules; the actual truth value comes from finite evaluation; the E claim comes from a full countercode.

## 3. Address and scalar constructors

The compatibility interpreter has these three address constructors:

| Address constructor | Parameters and addresses |
|---|---|
| `power` | Positive `n`, nonnegative `arity`; all tuples of that arity over `Fin(n)`, in lexicographic order. Arity zero has the one empty tuple. |
| `rectangle` | A list `sizes` of positive cardinalities; the complete Cartesian product, in lexicographic order. |
| `pairs` | Positive `n`, Boolean `strict`; pairs `(a,b)` with `a≤b`, or `a<b` when strict. |

Scalar value types are `{"finite":n}`, `boolean`, `natural`, and `positive`. Finite values are indices, natural values are nonnegative integers, and positive values are strictly positive integers. No scalar's spelling denotes a source element or an unrecorded operation.

## 4. The seventeen compatibility combinators

These are reusable finite computations, not calls to a legacy renderer. Their ASTs expose every scalar parameter. The compiler reads the old code format; the interpreter below branches only on these primitive operators.

| Constructor and fields | Exact decoding | Absorption rule and boundary |
|---|---|---|
| `cells(domain,output,values)` | Exactly one correctly typed scalar per declared address. | Typed functionality only; no structural qualification by itself. |
| `unordered(child)` | Child has all upper-pair addresses including the diagonal. Application reads the address obtained by sorting its two arguments. | Symmetry/commutativity: reversed arguments select the identical stored parameter. Other laws require countercodes. |
| `tensor(children)` | Two equal-arity homogeneous finite operation expressions. Apply each operation to its own input coordinates. | Both projection kernels are congruences; coordinate independence. Common equational/Horn laws propagate when proved for both factors. |
| `transport(coordinates,child)` | Child is `tensor`. `coordinates` is a bijection onto the entire Cartesian product. Decode by coordinate conversion, child application, and inverse conversion. | Isomorphism transports all law statuses with their scopes and witnesses. |
| `partition(blocks)` | A nonempty list of nonempty disjoint finite blocks whose union is `Fin(n)`; every block is strictly ordered. Derive the quotient projection and local block indices. | A genuine equivalence relation and exact quotient map. It does not by itself make arbitrary operations compatible. |
| `fibre(partition,quotient,residual)` | Compute the quotient output class from projected arguments. Interpret the residual value only as an index into that selected output block. | Compatibility with the selected quotient is universal. Source associativity does not follow merely from quotient associativity. |
| `ranked_edges(heights,edges)` | Nonempty integer-height list; distinct sorted directed edges, each strictly increasing height. | Acyclicity. |
| `reach(child)` | Child is `ranked_edges`; derive reflexive transitive reachability. | Native reflexivity, antisymmetry, transitivity. |
| `distinct_masks(sites,masks)` | Positive site count; nonempty pairwise distinct masks, each a strictly ordered nonempty site subset. | Distinct set denotations. No arbitrary externally supplied order matrix. |
| `inclusion(child)` | Compare the finite masks by subset inclusion. | Native partial-order laws. Distinctness is necessary for antisymmetry on mask indices. |
| `upper(order,generators)` | `order` is native reachability or inclusion. Each column has a finite generator subset. `R(x,u)` means some generator is below `x`. | Upward incidence. Does not force the selected column family to be a topology. |
| `preimage(partition,child)` | Pull a binary relation on quotient classes back along the partition map in its first input. | Equal quotient classes have equal rows; original point identities remain distinct indices. Other preservation needs an explicit rule. |
| `mirror(diagonal,child)` | Child has one Boolean or positive scalar per strict unordered pair. Mirror it to both ordered pairs and derive the diagonal. Boolean diagonal is declared; positive off-diagonal values use diagonal zero and yield nonnegative values. | Symmetry, specified diagonal, and, for positive distances, separation of distinct indices. Triangle inequalities are external. |
| `bit_injection(bits)` | Nonempty equal-length positive-width bit rows, all distinct; entries are integer zero or one. | Injective binary coordinates. |
| `hamming(child)` | Count differing coordinates of each pair of bit rows. | Symmetry, zero diagonal, triangle inequality, and separation for injective rows. |
| `equal_value(value,child)` | Boolean relation holding where the child's value equals the declared integer. | No blanket law. For threshold value one after Hamming, symmetry, irreflexivity, and parity bipartiteness follow. |
| `diagnostic(values)` | A list of Boolean marks with no operation or relation binding. | Zero structural A entries; nonqualifying even when it displays true source facts. |

### 4.1 Exact compatibility expansions

`Bind` below means an external checked association to the numeric input symbol and exact signature; it adds no ambient law.

| Pinned family | Primitive expression |
|---|---|
| `raw_table` | A `cells(power(...))` expression per retained operation. |
| `symmetric_table` | `unordered(cells(pairs(strict=false)))` for each symmetric binary operation; ordinary `cells` for other retained operations. |
| `latin_table` | `family(matching(...))`. The historical name does not claim column bijectivity. |
| `translation_matching` | The same matching-family semantics, with additional generic path-comparison geometry. |
| `product_grid` | `transport(tensor(factor0,factor1))` per operation. |
| `fiber_bundle` | `fibre(partition,quotient_cells,residual_cells)` per operation. |
| `order_hasse` | `preimage(partition,upper(reach(ranked_edges),generators))`; expose the same native order as auxiliary data. |
| `order_regions` | `preimage(partition,upper(inclusion(distinct_masks),generators))`; expose the same native order as auxiliary data. |
| `simple_graph` | `mirror(false,cells(strict_pair_boolean_addresses))`. |
| `cut_panel` | `equal_value(1,hamming(bit_injection))`; retain Hamming distance as auxiliary data. |
| `symmetric_distance` | `equal_value(1,mirror(0,positive_pair_cells))`; retain the distance as auxiliary data. |
| `raw_matrix` | `cells(rectangle(...),boolean,...)`. |
| `sign_rail` | `diagnostic(...)`, with no subject operation/relation bindings. |

The compatibility scene includes its full primitive expansion and a complete law ledger. Each external entry has a countercode with its own full expansion, preserving the same primitive grammar and law signature across finite parameter sizes. The fixed upstream bundle remains available for comparison and replay; it is not silently exempt from active combinator ablation.

The source-native geometry specification and exact lowering are detailed in `research/legacy_expansion.md`. The preserved semantic values and geometry imply preserved task readings and all original metric values. Layout plans do not add independently writable operation outputs.

## 5. Proof-rule inventory

The following are the only new structural inference schemes. Every application checks its typed premises.

| Rule | Premise | Conclusion |
|---|---|---|
| Deletion induction | Legal matching digits | Bijection |
| Fixed-point insertion | Bijection on a complement | Bijection fixing its inserted point |
| Indexed family | Each row is a matching | Row bijectivity; fixed diagonal when row `a` fixes `a` |
| Opposite | A bound binary operation | The law-transport map in §2 |
| Conjugacy saturation | Matching seeds and closure under seed/inverse conjugation | Closure under conjugation by every generated matching |
| Native conjugation | Saturated matching domain | Row bijectivity, idempotence, left self-distributivity |
| Interpretation overlay | Equal full decoded operations | Every child A law for that common operation |
| Endpoint pullback | Typed endpoint maps | Exact composable-domain addresses |
| Dependent output selection | Output digit belongs to the required hom-set | Endpoint-output law |
| Derived unit outputs | Reserved unit-pair outputs are the other argument | Identity laws |
| Function closure | Typed finite functions, identities, compositional saturation | All category laws |
| Coordinate tensor | Coordinatewise operations | Projection congruences and independence; common equations/Horn laws |
| Isomorphic transport | A full bijection and transported operations | Preserve law truth and witnesses |
| Algebraic pullback | Homomorphisms, equality of images, and a nonempty result in every required sort | Universal Horn preservation through a subalgebra of a product |
| Quotient compatibility | A dependent output-fiber expression | Quotient homomorphism equations |
| Homomorphic quotient | A genuine congruence and decoded quotient | Equational preservation; no blanket Horn preservation |
| Ranked reachability | Strict-height edges | Partial-order laws |
| Distinct-mask inclusion | Pairwise distinct finite sets | Partial-order laws |
| Upper generation | A transitive native order | Upward closure of each generated column |
| Unordered address | One parameter per unordered input pair | Symmetry/commutativity |
| Mirroring | Strict pair parameters and fixed diagonal | Symmetry and the diagonal law |
| Hamming parity | Distinct bit rows and distance-one adjacency | Simple bipartite relation; full-cube hypotheses additionally imply connectivity and isometry |

All local-enforcement lists are empty. Named source theories are not premises of any rule.

### 5.1 Exact additional logical solvers

`horn.py` decides arbitrary single-conclusion equality Horn clauses for one row-permutation operation, optionally idempotent. It uses only premise equality, operation functionality, row injectivity, and the declared diagonal equations. Its negative branch extends finite partial injections to permutation rows and returns the complete native countercode and variable assignment. The finite-model proof is in `PROOFS.md`, Theorem 4.

`conjugation_equations.py` decides arbitrary equations for the unbounded finite conjugation constructor. It translates terms to signed group words, reduces adjacent inverse letters, and either proves equality or constructs finite permutation generators along a reduced-word path. It returns a native conjugacy-saturated countercode and assignment. An optional computational limit returns no verdict when exceeded. Theorem 6 proves completeness without using an external theorem service.

These interfaces do not implement unrestricted Horn logic over all combinations of relation symbols, several operations, arbitrary finite groups, or arbitrary categories. The registry, the two exact solvers, and the compositional preservation rules are separate disclosed scopes.

## 6. Countercode constructor inventory

Every external entry in a new native ledger includes the entire alternative AST, not just a table of claimed answers.

| Schema | Constructor strategy |
|---|---|
| Free matching family | Enumerate all permutation rows at sizes two, three, and four until each non-A registry predicate has a complete witness. The explicit size-two witnesses are proved in `PROOFS.md`. |
| Pointed matching family | The same finite enumeration restricted to row `a` fixing `a`; size-three witnesses establish every remaining registry boundary. |
| Opposite schema | Transpose a complete countercode and transport the failed law identifier. |
| Conjugation | Saturate the identity and three transpositions fixing one of four base tokens. This one code refutes column bijectivity, associativity, commutativity, right distributivity, and a two-sided identity. |
| Endpoint choices | One-vertex complete choice codes with two arrows refute identities and associativity as applicable. |
| Unit-erasing choices | A three-arrow one-vertex code with forced identity products and a nonassociative remaining table. |
| Finite-function closure | No E entry in the category registry; every registered category law is A. |
| Overlay | Try the disclosed finite witness pool, encode each candidate in both child schemas, require exact decoded equality, and refute the law on the resulting whole overlay. |
| Compatibility expansion | Prefer an already false source code, then its valid admitted-state witness, then the frozen finite countercode bank with matching primitive grammar and law signature. Compile and validate the entire alternative expression. |
| Matching Horn solver | Quotient all clause subterms by premise/congruence/injectivity closure; complete each prescribed row partial injection to a permutation. |
| Conjugation equation solver | A generic degree-two/three permutation search for up to four variables, followed when needed by the constructive reduced-word path witness. |

The overlay pool consists of the explicit tetrahedral table, the explicit five-element idempotent Latin table, the fifteen-element operation and its transpose defined in `PROOFS.md` §7.4, and all row-permutation tables of sizes two and three with their transposes. These are input-independent proof witnesses. They are never selected by a source-domain name.

An E label is not inherited just because a child had it. The complete composed witness is mandatory. An unsuccessful witness search does not establish A; the candidate cannot receive a complete certified ledger from that search.

## 7. Geometry vocabulary and exact quality predicates

Every scene uses finite lists of addressed node and cell records, directed or undirected edge records referring to node keys, closed axis-aligned rectangle tiles grouped into regions, and named panes partitioning the relevant sites. The checker rejects extra unbound marks and validates each semantic port/wire relation. Geometry functions inspect these data, not source theory names.

| Measurement | Exact definition | Preferred direction |
|---|---|---|
| `marks` | Number of nodes and cells, plus edge records, plus region tiles. | Smaller |
| `proper_crossings` | Unordered pairs of nonincident edge records crossing transversely in both segment interiors. | Smaller |
| `node_edge_hits` | A node distinct from both declared endpoint records lies on an edge segment. | Smaller |
| `coincidences` | Unordered pairs of node/cell records having equal coordinates. | Smaller |
| `enclosure_pairs` | Ordered pairs of nonempty region unions with strict set inclusion, checked by exact rational area and intersection. | Larger |
| `convex_regions` | Nonempty rectangle unions whose area equals their convex-hull area. | Larger |
| `compactness_sum` | Sum over nonempty regions of exact union area divided by convex-hull area. | Larger |
| `grid_alignment_pairs` | Within each pane, unordered site pairs agreeing in x or y; sum over panes. | Larger |
| `reflection_matches` | Per pane, maximum decorated multiset agreement under the four horizontal, vertical, and diagonal reflections through its bounding-box center; sum over panes. | Larger |
| `translation_matches` | Per pane, maximum decorated multiset agreement under a nonzero vector equal to a difference of equally decorated sites; sum over panes. | Larger |
| `crossing_free_reach_pairs` | Remove every edge with a proper crossing or nonincident node hit; count unordered vertex pairs connected by remaining edges, ignoring direction. | Larger |

Node decorations retain their structural role; cell decorations also retain the cell value. Reflection and translation scores do not assert semantic automorphisms. The four reflection maps use doubled integer coordinates, so diagonal reflections with half-integer ordinary coordinates are exact.

`forced_crossings` is a separate declared bound: exact minimum over convex vertex orders for the preserved simple-graph layout, exact minimum over equal-height-slot permutations for the preserved Hasse layout, and zero as a general lower bound for other layouts. Zero is not labelled their exact optimum.

Loss metrics are omitted primitive argument/relation slots and collapsed element pairs outside the retained focus. Task metrics are unsupported assignment count, total probes, and worst probes. Unsupported tasks retain null answer/cost fields; their zero comparison probe value is only a lower bound, paired with their unsupported count.

The sequential Pareto axes are loss, unsupported count, total probes, and worst probes. The joint axes add the geometry costs and benefits above, retaining each direction. Dominance means weak improvement on every axis and strict improvement on at least one; all-strict dominance is also reported. There is no scalar weighting.

The final composition selector additionally orders the actual **sets of source-scoped A laws**. A candidate dominates another only if its A set is a superset, all joint costs are no larger, all joint benefits are no smaller, and at least one relation is strict. A strict relation can be proper law-set inclusion or a strict numeric coordinate. A count of A entries is never substituted for set inclusion. Only structurally qualifying candidates that support the selected task are eligible. The output gives the law-only frontier, the joint absorption/spatial frontier, all dominance pairs, and the union of per-task selected scene IDs. `selection.py` and the independent checker compute this same relation. The finite-poset preservation theorem is in `PROOFS.md` §9.3.

### 7.1 New native reading charges

| Native read | Displayed data and declared charge |
|---|---|
| Matching-family operation | The addressed source port and its unique target: 2 probes. |
| Conjugation operation | Complete input matchings and comparison against the displayed matching set: `2*degree*(matching_count+2)` probes. |
| Category source/target | The arrow's typed endpoint incidence: 2 probes. |
| Category identity | Its displayed identity cell: 1 probe. |
| Category composition | Reconstruct the displayed quiver/function or choice data under the declared complete-scene reading protocol; charge the number of nodes, cells, and edges. |
| Overlay operation | Decode both projections consistently; use the smaller declared per-application protocol cost for their common operation. Both projections remain part of its geometry metrics. |

These are specified accounting protocols, not optimal adaptive decision-tree costs and not human timing claims. The inherited costs and all task-evaluation conventions are recorded exactly in `baseline/observations.json`. Evaluation is eager, exhaustive, and uncached; quantifiers examine every assignment.

## 8. Anti-cheating and scope checks

Raw inputs retain only sorts, relations, operations, and formal tasks. Missing operation rows mean undefinedness. Primitive expression records appear only in the synthesized output. The search and checker must reject unknown expression fields or operators.

All candidate construction is driven by typed data, exact native decoding, certified law profiles, and the declared geometry comparisons. No input filename, theory label, or symbol spelling selects a construction. A positive law evaluation on the source is not a universal proof. A diagnostic rail is never promoted merely because its supplied Boolean value is correct.

Compiling an old scene into explicit primitives preserves compatibility without making its old family name a new primitive. Disabling a primitive removes every active candidate whose expression uses it. The archived upstream comparison remains available but does not count as a surviving candidate in an ablation.

Canonicalization is finite and exact within its disclosed bounds. Closure guards reject excessive resource use, and the independent logical solver can separately report resource exhaustion without a mathematical verdict. The registry's proofs and countercodes are complete for the emitted law scopes; no claim of unrestricted synthesis, arbitrary-Horn decidability, unique layouts, or optimal human reading is made.
