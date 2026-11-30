# Frozen authored vocabulary

This is an inventory of the implementation's supplied mathematical knowledge,
carrier conventions, proof rules, and quality policy. A new input supplies only
the uniform finite tables and typed tasks. The system does not invent these
rules or discover an unrestricted visual language.

## 1. Executable modules

| Module | Authored function |
|---|---|
| core.py | Strict one-schema parser; expression types; exhaustive canonical integer-table form; alpha-insensitive task tie-break; raw finite task semantics |
| structural.py | Exhaustive homogeneous strong congruences and binary products; FCA and row preorders; finite-topology test; exact graph distance cuts; finite binary-operation laws and translations |
| carriers.py | Thirteen native grammars; syntax validation before raw fidelity; exact decoders; law profiles; deterministic countercode search; structural routing |
| synth.py | Thirteen concrete semantic geometry lowerings; convex graph-order enumeration; assembly and SVG/JSON output |
| geometry.py | Exact geometric measurements and a generic SVG renderer |
| evaluate.py | Geometry-only scene readings; eager task probes; loss; forced-crossing bounds; separate sequential and joint Pareto comparison |
| checker.py | Separate stdlib implementation of raw/map/task checks, structures, carrier decoders, proof-rule kernel, scene binding, measurements and comparisons |
| fixtures.py | Development controls, exhaustive reduced-loop construction, independently computed task expectations |
| reproduce.py | Fixture byte replay, synthesis/checking, summaries, validation evidence, prospective input replay, before/after freeze verification |
| freeze.py | SHA256 per-file and aggregate manifest creation/verification; explicit transfer exclusions |
| build_gallery.py | Self-contained inspection of emitted SVGs, ledgers, task vectors and Pareto fronts; no mathematical routing |

The retained core.py revision-1 scene reader is compatibility/regression code,
not called by revision-2 synthesis or checker. Its nine old reading names are
operation_table, product_grid, quotient_fibres, incidence_matrix, bipartite,
concept_hasse, node_link, cut_panel, distance_panel. Revision-2 scenes are read
only by evaluate.SceneReader and the independent checker. Their geometry has
its own mandatory region/pane/direction semantics. Retention does not add an
undisclosed synthesis route.

## 2. Structural proposal vocabulary

| Detector | Exhausted candidates and accepted invariant | Scope |
|---|---|---|
| Canonicalization | Every sort/element renumbering; lexicographic mathematical table minimum, then alpha-normalized task minimum | Each sort <=8; <=250,000 trial bijections |
| Homogeneous operational reduct | All operations whose input/output sorts agree | Relations and heterogeneous operations are not silently factored |
| Congruence | Every set partition; output class constant and definedness saturated on each argument-class tuple | Complete for this strong partial model; ordinary congruences for total operations |
| Binary direct product | Every pair of accepted congruences whose paired class map bijects onto the full Cartesian product | Every binary product of the total homogeneous reduct |
| Formal concepts | Every point subset A with A=A''; concept pair (A,A'); extent-inclusion covers | Every binary relation |
| Row preorder | Row inclusion, quotient by equal rows, cover relation | Every binary relation; auxiliary order scope stated |
| Topology | Empty/full extensions, every pairwise union/intersection | Distinct column-extension family; no topology tag |
| Graph eligibility | Symmetric, irreflexive, nonempty, connected relation on one sort | Rejected eligibility does not suppress FCA |
| Distance cuts | BFS all distances; edge-relative strict distance halves; deduplicate; compare every pair's Hamming distance | Exact partial-cube yes/no certificate on eligible graphs |
| Binary laws | Totality, commutativity, associativity, idempotence, row/column bijectivity, all two-sided units | Total homogeneous binary operations |
| Translation closure | Every left/right translation, every L_a composed with L_b vs L_(a*b), every endpoint witness | Exact associativity reformulation, no Reidemeister theorem |

No automorphism-group, tuple-orbit, token-net-region, generic theorem-proving,
unrestricted crossing-number, multi-sorted factor, ring-specific ideal,
topology-specific homotopy or quasigroup-classification routine is present.

## 3. Native carriers and routing

The ten qualifying families below each have a nonempty universal structural
profile. They are not ten hand-coded theory adapters: every route is a table
invariant and every code is a generic finite combinatorial type.

| Carrier | Routing condition | Free parameters / reading | Universal structural content |
|---|---|---|---|
| symmetric_table | Total homogeneous reduct with a commutative binary operation | One output per unordered argument pair for commuting operations; other operations full | That operation's commutativity |
| fiber_bundle | Proper nontrivial congruence of total homogeneous reduct | Quotient tables plus residual digits typed by their selected output blocks | Selected congruence compatibility |
| product_grid | Nontrivial binary product | Product coordinate bijection, two independent factor tables | Both kernel congruences and factor independence |
| latin_table | Total binary table with bijective rows | Independent Lehmer deletion code per row, decoded into a matrix | Row cancellation |
| translation_matching | Same row-bijective invariant | Permutation matching pencils plus every three-stage composition/direct trace | Row cancellation; endpoint comparisons expose externally checked associativity |
| order_hasse | Nongraph binary incidence | Equal-row classes, strict-height DAG, generator sets per column | Native class partial order and upward-generated incidence |
| order_regions | Same incidence | Distinct finite masks, exact containment regions, generator sets | Native inclusion order and upward-generated incidence |
| simple_graph | Eligible symmetric connected graph | Unordered distinct vertex pairs; convex node-link geometry | Symmetry and irreflexivity |
| cut_panel | Graph cut isometry succeeds | One injective bit row per vertex; Hamming-1 adjacency | Symmetry, irreflexivity, bipartiteness, coordinate consistency; full cube additionally connected/isometric |
| symmetric_distance | Eligible graph has exact cut obstruction | Positive unordered-pair distances, mirrored; adjacency at 1 | Symmetry and irreflexivity; shortest-distance fidelity is external |

Baselines: raw_table has independent full operation outputs; raw_matrix has
independent Boolean incidence cells; sign_rail has independently variable
Boolean parameters bound to discovered verdicts only for the supplied input.
All three have zero qualifying absorption. sign_rail projects associativity
flags, topology flags, then graph-cut success flags, in catalogue order. It
omits every original sort and symbol. No primary carrier has a verdict bit.

## 4. Complete law registry and proof-rule names

Law scopes identify a specific operation, relation, selected partition/factor,
or native class order. They are never unqualified claims about an entire input.

Registered law names:

- `antisymmetric`
- `associative`
- `bipartite`
- `column_bijective`
- `commutative`
- `congruence_compatible`
- `connected`
- `coordinate_consistent`
- `display_exact_distance`
- `display_triangle`
- `distance_isometric`
- `factor_independent`
- `idempotent`
- `incidence_upward`
- `irreflexive`
- `reflexive`
- `row_bijective`
- `row_order_exact`
- `symmetric`
- `topology`
- `transitive`
- `translation_closure`
- `two_sided_identity`

Registered universal proof schemas:

| Rule | Universal argument |
|---|---|
| `unordered_arguments` | The address (min(a,b),max(a,b)) is unchanged by exchanging a and b, so every assignment to those addresses decodes a commutative operation. |
| `dependent_output_fibre` | The residual index selects a member of the quotient-selected output block. Hence pi(f(a))=q(pi(a)) for every argument tuple, and equal input classes force equal output classes. |
| `coordinatewise_product` | The coordinate map is a bijection onto the full Cartesian product. Each output coordinate is computed solely from the matching input coordinates by its factor table. Both coordinate kernels are congruences and all coordinate combinations are independent. |
| `deletion_permutation` | At step j the digit chooses one of the n-j unused values and deletes it. Induction gives n distinct selected values, hence a permutation and injective row translation for every row. |
| `strict_height_reachability` | Native order is reflexive transitive reachability. Every proper edge strictly increases integer height, so no nonempty directed cycle exists; mutual reachability therefore identifies the same class. |
| `distinct_mask_inclusion` | Native order is finite-set inclusion, which is reflexive and transitive. Mutual inclusion means equal masks; pairwise distinct masks then identify the same class. |
| `upward_generation` | If p is incident because some generator g is below class(p), and class(p) is below class(q), transitivity puts g below class(q), so q is incident too. |
| `unordered_edges` | Each edge address is a strict unordered pair u<v. Its decoded membership is unchanged by endpoint exchange, and no diagonal address exists. |
| `hamming_one_coordinates` | Each vertex has one injectively assigned global binary coordinate row. Adjacency is equality of the symmetric Hamming distance to one, excluding self-adjacency and giving a consistent value for every cut membership. |
| `hamming_parity` | A Hamming-one edge changes exactly one bit, so the parity of the sum of bits changes. The two parities partition all vertices into independent sets. |
| `complete_cube` | Injectivity and n=2^d force all binary d-tuples to occur. Flipping each differing coordinate once gives a path of Hamming length; every edge changes only one coordinate, giving the matching lower bound. Thus the graph is connected and isometric. |
| `mirrored_positive_distance` | The diagonal is fixed to zero and each strict unordered pair stores one positive distance used in both directions. Adjacency at value one is therefore symmetric and irreflexive. |

Full proofs and the logical quantifiers are in PROOFS.md. The proof profile is
selected by native type constructors, never by success of a raw-input law test.
Baseline typing/functionality/totality is intentionally not structural credit.

For homogeneous raw_matrix only, connected means strong directed reachability;
bipartite refers to its underlying undirected adjacency and rejects loops.
For symmetric native graph carriers, connected is ordinary connectedness.

Every registered property of a carrier appears either as absorbed or external;
external values include false values. Excluded classes are exact negations of
absorbed predicates. Admitted entries are complete same-frame countercodes for
actual true external properties. The deterministic proposal search tries:

- Every single stored output change for full/symmetric tables.
- Every permitted residual-digit change and quotient-output change, adjusting
  affected residual indices into the new selected block.
- Every factor-table output change for products.
- Every alternative legal Lehmer digit for row permutations.
- Empty generator families and every generator membership flip for order views.
- Empty and complete graphs, then every unordered edge toggle.
- Every replacement of one bit row by a currently unused bit string.
- Constant-two distance tables, then stored distances 1, 2, n+1 or max+1.
- Constant Boolean matrices and every single incidence-bit flip.

Every proposed code is validated and its false property checked before emission.
The search is not complete for all possible counterconfigurations and never
converts failure to find one into a universal-law claim. Countercodes preserve
the selected native order, partition and coordinate-map frame where applicable.
Their optional witness field is null because the whole finite countercode is
the executable witness; the checker evaluates the quantified failure directly.

## 5. Semantic geometry and fixed layout policy

All sites have typed semantic addresses; every site belongs to one declared
pane; every edge has exact endpoints and a direction Boolean; each region is a
finite union of positive-area integer rectangles. Rectangle interiors are
disjoint within one region, but different regions may overlap. All region
members are exact point containment, including boundaries. No decorative
semantic marks, panes or regions can be added to increase scores.

Matrix rows correspond to the first argument; columns encode remaining tuples
lexicographically. Scalar cells and coordinate points are inspectable. Product
coordinates use a 60-unit lattice. Fibre classes have separate rectangles,
quotient matrices, dependent residual matrices and original-operation arrows.
Matching panes expose both left-translation edges and all n^3 composition
comparisons. Hasse edges rise; inclusion regions use distinct site masks.
Simple graphs use exact best convex order. Cut zero-regions and mirrored distance
panels retain all original vertex IDs. All exact coordinates and labels are
specified in CONTRACT.md and synth.py.

Renderer decisions are authored typography, stroke/color palette, labels from
verified reference maps, separate region legends, SVG metadata and tooltips.
Colors and prose never enter decoding or checking. Interaction is inspection
and zoom only; it does not mutate a mathematical configuration.

## 6. Elementary sequential observations

All arithmetic on already observed values is free, all branches and finite
quantifiers are eager, and there is no cache credit. An observation is an exact
cell, named coordinate site, or potential edge-slot query. This is a declared
lookup/probe model, not the pixel-search cost of an unaided viewer.

| Primitive | Charged probes |
|---|---:|
| Full/symmetric/permutation table operation | 1 |
| Raw incidence or distance cell | 1 |
| Translation matching operation | 2 |
| Product/fibre operation of arity a | a+3 |
| Simple graph adjacency | 1 |
| Simple graph distance | n(n-1)/2 |
| Cut adjacency/distance | 2d |
| Hasse incidence with k classes | 1+k+k(k-1)/2 |
| Region incidence with k masks on s sites | 1+k+2ks |
| Row implication on m columns | 2m incidence reads |
| Adherence(p,A) on m columns | (1+size(A))m incidence reads |

Costs include repeated reads. Raw query-variable IDs are supplied, so equality
of those identifiers costs zero even if a view omits their sort. An unsupported
symbol makes the whole task unsupported, including unused Boolean branches.
Unsupported answers/costs/totals/worst are null; comparison probe fields use a
zero lower bound with a positive unsupported-case count. Consequently a
non-answering baseline can remain nondominated on the deliberately unrestricted
front; its lack of qualification/task support is always separately visible.

## 7. Parallel measurements and comparison directions

| Axis | Exact geometric quantity | Preferred direction in declared comparison |
|---|---|---|
| marks | Nodes + cells + edges + region rectangles | Minimize |
| proper_crossings | Transverse interior crossings of nonincident straight edges | Minimize |
| node_edge_hits | Nonendpoint node on an edge segment | Minimize |
| coincidences | Equal centers of distinct nodes/cells | Minimize |
| enclosure_pairs | Strict inclusions of nonempty region unions | Maximize |
| convex_regions | Nonempty regions whose union area equals hull area | Maximize |
| compactness_sum | Sum of exact union-area / convex-hull-area fractions | Maximize |
| grid_alignment_pairs | Same x or same y site pairs within a pane, counted once | Maximize |
| reflection_matches | Best of four central reflections per pane, summed | Maximize |
| translation_matches | Best nonzero translation per pane, summed | Maximize |
| crossing_free_reach_pairs | Reachable unordered node pairs after deleting crossed or node-hit edges | Maximize |
| forced_crossings | Exact convex-order graph minimum; exact fixed-level slot Hasse minimum; zero lower bound otherwise | Minimize |

Reflection/translation use site role and cell value as decoration, distinguish
Boolean from integer, ignore names, and do not claim semantic automorphisms of
all edges/regions. Alignment covers horizontal/vertical collinearity, not an
unrestricted all-line detector. Absolute exposure counts may reward more marks;
marks are simultaneously a separate cost, producing an explicit tradeoff.
The preferred directions are disclosed design criteria, not a theorem about
human preference or perceptual performance.

Information loss counts unencoded element pairs in omitted sorts and every
possible argument coordinate of omitted operations/relations. Faithful focused
views have no collapse within retained sorts. Each task publishes every answer,
every assignment's probes, total, worst case and support status.

Sequential comparison axes: lost pairs, omitted entries, unsupported cases,
total probes, worst probes. Joint comparison adds all cost and benefit axes
above. Pareto dominance means no worse on every axis and better on at least one.
All-strict dominance means better on every axis. Equal vectors coexist; no
arbitrary scalar weighting or unreported preference breaks a tie.

## 8. Frozen development controls and prospective transfer

Development inputs are z6, z4, sierpinski, circle, path4, square4, diagonal4,
k23, c5, loop5, circle_flip and latin_flip. The final two are literal one-table
edit diagnostics. The ten unedited named mathematical controls must each have
at least two qualifying families. The edited non-Latin loop is permitted to
lose those routes and is reported explicitly; no raw-table fallback is relabelled
as structural discovery.

The previous revision's S3 transfer is already known and excluded from the new
selection. The independent selection occurs only after the content manifest
is created. The selector must introduce a different mathematical subject,
encode only finite tables and tasks, and run unchanged code. Any missing domain
axioms, absent route or quality failure must be retained in the transfer report.
A new input is not a new per-theory adapter: the finite table encoder can name
its subject in provenance, but the supplied JSON cannot carry that name/tag or
construction hints.

## 9. Explicit limits

Partial and heterogeneous operations are parsed and typed, but the primary
operational carrier library targets total homogeneous reducts/row permutations.
Binary incidences and eligible graphs have their specified routes. Relations
of other arities can remain omitted. There is no two-carrier guarantee for every
schema-valid finite structure. The proved guarantees are the listed detector
completeness, exact focused fidelity, universal constructor laws, measured
quality and the required controls/recorded transfer. New law families or spatial
idioms require new disclosed rules, checks and a new freeze.

## 10. Complete source-obligation binding and feasible fronts

Every native ledger is extended with a separate complete source-obligation
registry. In addition to the native law names, its authored assertion names are:
operation_translation_tables_exact, operation_translation_compositions_exact,
congruence_catalogue_complete, product_catalogue_complete,
nontrivial_product_exists, direct_product_decomposition, concept_catalogue_exact,
concept_covers_exact, row_preorder_exact, row_quotient_exact, topology_obstruction,
graph_eligible, shortest_distances_exact, distance_cut_result_exact and
cut_obstruction. Each discovered proper congruence and product has its own scoped
record. Native order claims are bound to domain:native_classes; row_order_exact
is separately external. All discovered scopes are retained in every view's
registry, classified absorbed/external/omitted. A proof of a selected quotient
does not certify another quotient or a complete catalogue.

The order-region type enforces 1<=site_count<=8 even independently of raw input.
Every structural region must enclose exactly its typed member set and no other
site. This prevents semantic region claims being altered by moving unrelated
anchor or matrix panes. Square matrix spacing (40 units on each axis) makes
commutativity's mirrored values visibly align under diagonal reflection.

For each task and both quality modes, feasible_frontier is recomputed among
supported scenes; structural_frontier is recomputed among supported scenes with
a nonempty structural proof profile. These are the usable-method comparisons.
The complete frontier remains explicitly diagnostic, since unsupported task
probe entries are only lower bounds, not achievable answers.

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
