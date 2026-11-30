# Q55 — Certified substrate synthesis from one finite-table specification

## 1. Result and exact claim

This deliverable implements one finite-table language, a deterministic
synthesizer, nine authored scene grammars, an isolated certificate checker,
formal task readers, and an exact comparative cost model. It satisfies every
specified development control. The executable program uses Python's standard
library and makes no network, proof-oracle or LLM calls.

The achievement is **structural routing and certified comparison**, with the
authored knowledge disclosed in `vocabulary.json`. The program does not invent
new mathematical detectors, visual grammars, or observation primitives.

The proved computational scope is finite inputs with at most eight elements
per sort and at most 250,000 candidate sort/element renumberings. Within that
scope it exhaustively discovers:

1. Strong congruences of each homogeneous operation reduct, and all binary
   products certified by pairs of those congruences.
2. Every formal concept of each binary incidence, its concept-cover relation,
   the row-inclusion preorder and its antisymmetric quotient, and whether the
   family of column extensions is a topology.
3. Exact edge-semicube coordinates, or a complete obstruction to a hypercube
   isometry, for each nonempty connected symmetric irreflexive binary relation.

For **total** homogeneous algebras, the product search is complete for ordinary
nontrivial direct-product decompositions. The restriction for partial algebras
is stated in §10; the implementation never silently promotes a reduct result
to a claim about unrelated relations or heterogeneous operations.

Evidence is executable. `results/validation.json` records the end-to-end
checks, `results/summary.json` and `results/summary.csv` record all comparisons,
and every input has its own `certificate.json`, SVGs and HTML gallery.
The separate `Q55-gallery.html` embeds every scene and its semantic data.

## 2. Files and reproduction

| File | Responsibility |
|---|---|
| `SCHEMA.md` | Complete user-facing input grammar |
| `CONTRACT.md` | Exact task, scene, observation and certificate semantics |
| `core.py` | Input validation, canonicalization, finite task evaluation and scene readers |
| `structural.py` | Exhaustive congruence, concept, topology and distance-cut discovery |
| `synth.py` | Structural routing, scene construction, layout search, quality comparison and SVG rendering |
| `checker.py` | Independent raw-input/certificate checker; no sibling imports |
| `observations.json` | Frozen elementary-observation model |
| `vocabulary.json` | Complete list of authored detectors, lowering rules, quality predicates and exclusions |
| `fixtures.py` | Development-control encodings and a separate reference task evaluator |
| `test_inputs.json` | Expected development-control answer counts and external interpretation maps |
| `reproduce.py` | Regenerate controls, certify all inputs, compare views and check frozen hashes |
| `test_structural.py`, `test_core.py`, `test_pipeline.py`, `test_checker_geometry.py` | Mathematical, invariance, adversarial and isolation tests |
| `build_gallery.py` | Build the self-contained HTML gallery from certified scenes |
| `freeze.json` | SHA-256 hashes fixed before transfer selection |

Python 3.12 was used. No third-party Python dependency is required. From the
extracted `q55` directory:

```bash
python -m unittest discover -v
python reproduce.py
python build_gallery.py results Q55-gallery.html
python -I checker.py inputs/z6.json results/z6/certificate.json observations.json
```

The `-I` checker invocation succeeds with only `checker.py` and the three JSON
files available. The test suite actually copies those four files into a fresh
temporary directory and runs that isolated command.

For the post-freeze transfer's separate permutation-oracle check, also run
`python verify_transfer.py`. Its input encoder and oracle are supplied in
`transfer_encoder.py`; neither file is imported by the frozen pipeline.

For a fresh fifth theory, supply its finite tables and formal tasks in a new
file obeying `SCHEMA.md`, then run:

```bash
python synth.py fifth.json results/fifth
python -I checker.py fifth.json results/fifth/certificate.json observations.json
```

Alternatively, put it at `inputs/transfer_05.json` and run `python reproduce.py`.
The reproduction driver discovers `inputs/transfer*.json` without any change
to the synthesizer or checker. It checks every frozen hash before and after
execution. A failed input or failed check is an error, not a successful result
with an inferred certificate.

## 3. One input language, with identifier invariance

The only top-level fields are `sorts`, `relations`, `operations`, and `tasks`.
Sort declarations give opaque identifiers. Relations list their true typed
tuples. Operations list typed argument/result rows; an omitted argument tuple
is undefined. Totality is detected from the table. There is no theory,
renderer, decomposition, coordinate, visual-style or proof-hint field.

Tasks use typed element and subset variables, finite quantifiers, operation
application, relation lookup, equality, Boolean connectives, integer comparison,
distance, incidence-row inclusion and adherence. Every task is evaluated on
every assignment of its free variables. The ring predicates are ordinary
formulas in this grammar. No `zero_divisor`, `nilpotent`, `ring`, `topology`, or
`partial_cube` task constructor exists.

The nilpotence task, for example, first quantifies an absorbing element for the
selected binary operation, excludes that element, and tests the first `n`
iterated powers. All table entries and names remain opaque to structural
discovery. For an `n`-element multiplication table with an absorbing zero,
reaching zero by iteration must first happen within `n` powers: otherwise a
nonzero value repeats and the deterministic iteration cannot first reach zero
later. This establishes completeness of the finite power bound on the ring
controls without adding a ring-specific detector.

### 3.1 Canonicalization

The canonicalizer enumerates every within-sort element permutation and every
permutation of equally sized sorts. For each candidate, it sorts anonymous
relation and operation definitions by their typed finite tables. It selects
the least mathematical table signature.

Among witnesses for that **same** least structural signature, it selects the
least alpha-normalized task syntax. Lexical binder positions replace variable
names; task labels are erased. Identical symbol definitions are ordered by
first syntactic task reference. Unreferenced duplicates retain their
multiplicity and are interchangeable.

This secondary step matters when, for example, two identically sized sorts
have identical operation tables but a task names only one of them. It fixes
the task-to-scene correspondence without changing the normalized structure.
Changing a task cannot alter which structural analyses fire.

**Invariance proof.** A typed relabelling bijects the sets of candidate
renumberings. Therefore their anonymous structural signatures have the same
minimum. The relabelling also preserves the set of task-reference tuples over
the minimizing witnesses, after alpha-normalization. Hence the normalized
mathematical tables, structural derivations and task-specific comparison
vectors agree. Input-identifier bindings differ by the supplied isomorphism.
The checker verifies that binding directly rather than trusting the search.

A chosen binding is not an intrinsic coordinate system. If an automorphism
moves an element, an injective assignment of elements to fixed plane points
cannot be invariant under that automorphism. The guarantee is isomorphic
derivations and invariant comparisons, not a unique intrinsic orientation.

### 3.2 Relabelling experiments

The pipeline renames every sort, element, relation and operation identifier
and permutes declaration and table-array orders on `z6`, `circle` and
`square4`, at two fixed seeds per control. It checks exact agreement of the
normalized structures, structural certificates, quality records and Pareto
comparisons. Additional canonicalization regressions cover identical sorts,
duplicate operation/relation symbols, constants moved by automorphisms, and
eight combined identifier/order/binder-label permutations.

These checks are reproducible in `test_pipeline.py` and `test_core.py`.

## 4. Required controls: structural results

All counts below are derived from the raw tables and independently recomputed
by `checker.py`. Residues and point names in this section explain the fixtures;
the actual inputs use opaque identifiers.

| Control | Independently checked discovery | Generated substrates |
|---|---|---|
| `z6` | 203 partitions examined; 4 congruences; one proper two-factor product | Operation table, product grid, two quotient/fibre diagrams |
| `z4` | 15 partitions examined; 3 congruences; no proper product | Operation table, quotient/fibre diagram |
| `sierpinski` | 3 concepts; 2 specialization classes; topology verified | Incidence matrix, bipartite incidence, concept Hasse diagram |
| `circle` | 7 concepts; 8 concept covers; 4 specialization classes and 4 specialization covers; topology verified | The same three incidence substrates |
| `path4` | 3 distinct semicube cuts; all distances equal Hamming distances | Node-link graph, 3-bit cut panel |
| `square4` | 2 distinct semicube cuts; all distances equal Hamming distances | Node-link graph, 2-bit cut panel |
| `diagonal4` | Equidistant tie on an edge | Node-link graph, exact distance panel |
| `k23` | 6 distinct cuts and no ties, but graph/Hamming distances disagree | Node-link graph, exact distance panel |

Thus every required control has at least two mathematically different scene
grammars. The differing marks and reading functions are specified in §5.

### 4.1 Rings, found through their operation reducts

For the two binary operation tables of `z6`, the four compatible partitions
are the discrete partition, congruence modulo 2, congruence modulo 3, and the
indiscrete partition. The map

\[
  x\longmapsto(x\bmod2,x\bmod3)
\]

is bijective and both operations act coordinatewise. The program obtains its
partition maps and quotient tables by enumeration, not by supplying these
residue formulas. The canonical diagram may exchange the two coordinates.

For `z4`, the sole proper nontrivial congruence is

\[
  \{\{0,2\},\{1,3\}\}.
\]

Its quotient operations are those of `Z/2Z`. No pair of proper congruences
gives a bijective class-pair map. Completeness of the total-algebra factor
search therefore proves direct indecomposability. A product of more than two
nontrivial factors would yield a two-factor product by grouping factors, so
the binary obstruction also excludes that possibility.

The generic task evaluator finds the nonzero zero divisors `{2,3,4}` in `z6`
and `{2}` in `z4`. The nonzero nilpotent sets are empty and `{2}`, respectively.
The same answers are recovered from every generated scene for each ring.
The quotient/fibre scene retains the exact lift of every operation tuple, so
the quotient has not erased the information needed to distinguish `0` from
`2` in `z4`.

### 4.2 Finite topologies and the two different closures

For the four-point control, let `a,b` be minimal and `c,d` maximal, with
`a<c,a<d,b<c,b<d`. The seven supplied column extensions are

\[
 \varnothing,\{c\},\{d\},\{c,d\},\{a,c,d\},\{b,c,d\},P.
\]

There are 14 true incidence pairs among 28 possible pairs. The detector first
proves that these extensions form a topology. It then has the specialization
order

\[
 p\le q\quad\Longleftrightarrow\quad
 \forall U\;(p\in U\Rightarrow q\in U).
\]

For incidence derivations `A'` and `B'`, the formal-concept extent closure is

\[
 A''=\bigcap\{U:A\subseteq U\}=\uparrow A.
\]

It is the least open superset in this finite topology. Topological closure is
instead

\[
 \operatorname{cl}(A)=\downarrow A
 =\{p:\forall U\;(p\in U\Rightarrow U\cap A\ne\varnothing)\}.
\]

The task language's adherence expression uses the latter displayed formula.
For arbitrary incidence it retains precisely that incidence meaning; the
program does not call it topological closure unless the topology test succeeds.

For Sierpiński opens `∅,{1},{0,1}`, the two operators already differ:
`{1}''={1}`, while `cl({1})={0,1}`. The implementation does not conflate them.
The general finite-space/preorder relationship is discussed by May and
Pishevar, whose convention orders opens downward; this report uses the
explicit opposite convention above. [R4]

### 4.3 Partial-cube boundary

For every edge `uv`, the detector computes

\[
 W_{uv}=\{x:d(x,u)<d(x,v)\}.
\]

An equidistant vertex prevents the two sides from partitioning the vertices.
If there are no ties, the detector deduplicates complementary cuts, places one
bit per cut on each vertex, and checks **every** pairwise Hamming distance.

The path has three cuts, and the square has two. The diagonal square has an
edge with a vertex at distance 1 from both endpoints, giving its tie witness.

`K_{2,3}` passes the tie test. Its six cuts are still not an isometric
coordinate system. On every edge the graph distance is 1 and the six-cut
Hamming distance is 3. The two vertices on its size-two side have graph
distance 2 and Hamming distance 6. The emitted canonical witness uses the
first disagreeing canonical pair, which is an edge.

An invalid binary cut panel is never presented as an exact distance view.
The rejected cut data and its obstruction remain in the structural
certificate. The valid replacement is an exact distance panel. This switch
is triggered by the verified obstruction, not by the input's filename.

## 5. Exact scene semantics

An unlabelled scene consists of typed semantic addresses, integer coordinates,
cell values and edge endpoint references. It has no explanation, verdict text
or theory label. HTML headings and SVG titles are presentation annotations;
the checker reads the JSON scene.

Original element identifiers remain distinct public query keys. A node, cell
or edge is one semantic mark. Its text label spells its address and is not
counted as another assertion. Every mathematical mark must match a prescribed
address; additional or missing marks are rejected.

| Substrate | Meaning of marks and spatial relations | Recovery rule |
|---|---|---|
| Operation table | Row identifies the first argument; column identifies the remaining tuple; cell gives output or undefined | Direct cell read |
| Product grid | Each original element has its pair of quotient coordinates; factor panes give both quotient operations | Read input coordinates, apply each factor operation, invert the coordinate pair |
| Quotient fibres | Class-to-element edges give the congruence; quotient cells give projected operations; application nodes name exact input tuples and point to exact outputs | Follow the selected application edge; retain all original identities |
| Incidence matrix | Row and column keys identify a typed pair; Boolean cell states incidence | Direct Boolean cell read |
| Bipartite incidence | Separate row and column vertices; a straight segment exists exactly for each true pair | Test its edge slot |
| Concept Hasse | Nodes are formal concepts; covers point upward; distinct row/column anchor cells bind every original identity to a concept | Incidence iff the row anchor reaches the column anchor upward |
| Node-link graph | Vertex keys are original elements; segments are precisely the undirected relation pairs | Adjacency by edge inspection; distance by graph search |
| Cut panel | Row identifies a vertex and column a certified cut; cell gives its side | Distance is Hamming distance; adjacency is distance 1 |
| Distance panel | Row/column identify vertices; cell gives verified shortest-path distance | Direct distance read; adjacency is distance 1 |

All grid panes satisfy both directions of the spatial typing rule: equal `y`
coordinates mean equal first arguments, and equal `x` coordinates mean equal
remaining argument tuples, within the pane. Different row/column keys require
different corresponding coordinates. Every concept cover rises strictly.
Product coordinates obey their explicit lattice-point formula. The checker
verifies these spatial properties as well as the semantic values.

Colour is redundant. Unspecified lengths, slopes, distances between unrelated
marks, and the left-to-right order of incomparable concepts have no mathematical
meaning. Edges crossing away from a node do not introduce an incidence.

### 5.1 Faithfulness and exact projection

Each scene is an exact reading of its declared signature reduct. All required
control scenes preserve the **entire** input table signature and all original
element identities: both loss coordinates are zero.

For a larger multi-symbol input, a scene can focus on only selected symbols.
The checker counts every omitted relation Boolean cell and every omitted
operation argument cell, including false/undefined cells. Tasks referencing an
omitted symbol are explicitly unsupported. The reader never substitutes a
hidden raw table for a missing scene reading.

A bare concept lattice would be insufficient. The retained identity anchors
are essential. Duplicate incidence rows or columns may have equal concept
anchors, but their distinct identifier-to-anchor records remain present.
Equality of anchors therefore does not identify the original elements.

Likewise, a quotient alone would lose distinctions within each class. The
quotient/fibre substrate deliberately retains exact application lifts; its
faithfulness claim includes those additional marks and their cost.

## 6. Objective comparison under the frozen reader model

The observation model is `finite-probes-v1`. Queries have addressable keys;
arithmetic, finite Boolean computation and identifier equality are free.
Every expression argument and quantified assignment is evaluated, with no
short-circuit discount and no cache. The cost is a probe count for this
specified reader, not measured human time or a minimum over all algorithms.

| Elementary reading | Probe charge |
|---|---:|
| Operation or incidence table cell | 1 |
| Graph or bipartite edge slot | 1 |
| Product/fibre operation with arity `a` | `a+3` |
| Incidence through a `c`-concept Hasse view | `2+c(c−1)/2` |
| Distance through an `n`-vertex node-link view | `n(n−1)/2` |
| Distance or adjacency through a `d`-cut panel | `2d` |
| Exact distance-panel cell | 1 |

The product operation charge comprises `a` input-coordinate reads, two factor
cell reads and one inverse-coordinate read. A concept incidence read observes
the two identity anchors and the cover slot for every unordered concept pair;
the upward orientation determines its direction. Graph distance observes all
unordered edge slots and computes shortest paths. These deliberately explicit
readers make the costs reproducible; they do not assert optimal visual
strategies for the individual structures.

Row inclusion makes two incidence reads per column. Adherence for a subset
`A` makes `1+|A|` incidence reads per column. Thus the concept primitive charge
propagates through those generic task expressions as well.

The eight-dimensional cost vector for a given task is

\[
 (\text{collapsed pairs},\text{omitted table entries},
 \text{unsupported cases},\text{total probes},\text{marks},
 \text{crossings},\text{node-edge incidences},\text{coincidences}).
\]

Cell count is reported as a breakdown of mark count, not as a ninth objective.
The comparator reports weak-all/strict-one Pareto dominance and separately
checks strict improvement in **every** coordinate. All required views have
equal zero information loss, so no pair improves strictly in all eight
coordinates. The program does not relabel ordinary Pareto dominance as that
stronger property.

### 6.1 Ring comparisons

| Control / view | Marks | Crossings of emitted scene | Operation-read workload, each operation | Zero-divisor workload | Nilpotence workload |
|---|---:|---:|---:|---:|---:|
| `z6` operation table | 72 | 0 | 36 | 648 | 972 |
| `z6` product grid | 32 | 0 | 180 | 3,240 | 4,860 |
| `z6` quotient fibres, 3 classes | 177 | 761 | 180 | 3,240 | 4,860 |
| `z6` quotient fibres, 2 classes | 166 | 830 | 180 | 3,240 | 4,860 |
| `z4` operation table | 32 | 0 | 16 | 192 | 224 |
| `z4` quotient fibres | 82 | 115 | 80 | 960 | 1,120 |

In `z6`, the table and product grid are Pareto alternatives for every declared
task: the product grid uses fewer marks and the table uses fewer probes. Both
dominate the emitted quotient/fibre layouts. In `z4`, the operation table
dominates the quotient/fibre layout on the declared tasks and costs. Exposing
a genuine quotient does not by itself make a view preferable under this model.

The large fibre-graph crossing counts are reported as costs of their actual
drawings; no crossing minimum is claimed for those drawings.

### 6.2 Topological-incidence comparisons

| Control / view | Marks | Cells | Crossings | Membership probes | Row-inclusion probes | Adherence probes |
|---|---:|---:|---:|---:|---:|---:|
| Sierpiński matrix | 6 | 6 | 0 | 6 | 24 | 48 |
| Sierpiński bipartite | 8 | 0 | 0 | 6 | 24 | 48 |
| Sierpiński concept Hasse | 10 | 5 | 0 | 30 | 120 | 240 |
| Circle matrix | 28 | 28 | 0 | 28 | 224 | 1,344 |
| Circle bipartite | 25 | 0 | 16 | 28 | 224 | 1,344 |
| Circle concept Hasse | 26 | 11 | 0 | 644 | 5,152 | 30,912 |

The Sierpiński matrix dominates the other two views. For the four-point circle,
all three remain Pareto alternatives. The bipartite view uses fewer marks than
the matrix but has 16 forced crossings **within its two-layer straight-line
layout class**. The concept view has fewer marks than the matrix and zero
crossings, at a higher declared probe cost.

The number 16 is not the unrestricted crossing number of the abstract
incidence graph. Both generator and checker enumerate all `4!×7! = 120,960`
left/right vertex orders. Each resulting segment-intersection count is exact.
The matrix's 28 cells and zero edge crossings refer to a different substrate.

### 6.3 Edit-graph comparisons

| Control / view | Marks | Crossings | One adjacency query | One distance query | One comparison of two distances |
|---|---:|---:|---:|---:|---:|
| Path node-link | 7 | 0 | 1 | 6 | 12 |
| Path cut panel | 12 | 0 | 6 | 6 | 12 |
| Square node-link | 8 | 0 | 1 | 6 | 12 |
| Square cut panel | 8 | 0 | 4 | 4 | 8 |
| Diagonal square node-link | 9 | 0 | 1 | 6 | 12 |
| Diagonal square distance panel | 16 | 0 | 1 | 1 | 2 |
| `K₂,₃` node-link | 11 | 1 | 1 | 10 | 20 |
| `K₂,₃` distance panel | 25 | 0 | 1 | 1 | 2 |

The path node-link view dominates its cut panel in this model. The square
gives the requested task reversal: node-link dominates for next-step testing,
whereas the cut panel dominates for distances and distance comparisons.

On the diagonal square, node-link dominates for adjacency; distance queries
retain both views because the distance panel trades more marks for fewer
probes. On `K₂,₃`, both views remain Pareto alternatives on every declared
task: the node-link view has fewer marks and the distance panel has no
crossings. The node-link minimum of one crossing is over all placements in
the declared convex/parabola order class. It is not a claim that `K₂,₃` is
nonplanar.

### 6.4 Literal single-table-entry sensitivity

`circle_flip.json` removes exactly the tuple `["aa12","ab06"]`: membership
of one maximal point in the formerly full column. No other declaration,
table entry or task changes.

| Quantity | Original circle | One incidence removed |
|---|---:|---:|
| Positive incidences | 14 | 13 |
| Formal concepts | 7 | 10 |
| Concept covers | 8 | 15 |
| Concept-view marks | 26 | 36 |
| Concept-view crossings | 0 | 4 |
| Two-layer bipartite crossing minimum | 16 | 10 |
| Membership answers true | 14/28 | 13/28 |
| Row-inclusion answers true | 8/16 | 6/16 |
| Adherence answers true | 44/64 | 42/64 |
| Topology test | Pass | Missing full extension |
| Pareto frontier, each task | Matrix, bipartite, concept | Matrix, bipartite |

The matrix now dominates the concept view. All three generated views remain
faithful to the edited incidence; the missing-full witness prevents importing
an invalid topology interpretation.

The square/diagonal-square pair separately demonstrates a substrate change
from `cut_panel` to `distance_panel`, with a changed obstruction and frontier.
It is one undirected-edge edit but **two** ordered-pair table edits. The
incidence experiment above supplies the literal one-entry requirement.

## 7. Proof of discovery and certification scope

### 7.1 Exhaustive congruence and product search

A restricted-growth string of length `n` records a set partition by assigning
the first class label 0 and introducing each new label immediately after the
largest preceding label. Every equivalence relation on `0,…,n−1` has exactly
one such string. The enumeration therefore omits no partition.

For each operation and each quotient argument tuple, the generator verifies
that all original argument tuples in that class fibre have the same
definedness. If defined, their outputs must have the same class label. These
conditions are exactly strong compatibility for the declared partial-table
semantics. They are ordinary operation compatibility for total tables.

For compatible partitions `α,β`, define

\[
 \eta(a)=([a]_\alpha,[a]_\beta).
\]

The certificate verifies that each pair of classes is the image of exactly
one original element and that coordinatewise quotient operations reconstruct
every original operation row and every undefined argument tuple. Hence
`η` is an isomorphism of the specified operational reduct onto the displayed
product.

Conversely, for a total algebra isomorphic to `B×C`, the two projection
kernels are congruences, every class pair has one original element, and the
coordinate operations reconstruct the table. They appear in the exhaustive
partition search. Therefore an empty product list excludes every nontrivial
total-algebra product.

Testing only `α∩β=Δ` and `α∨β=∇` would not suffice. The implementation tests
the actual bijection. For ordinary total algebras, the related factor-
congruence theorem is Burris–Sankappanavar, II.7, Theorem 7.5. [R2]

### 7.2 Complete concept and preorder discovery

For a finite incidence `I⊆P×O`, define

\[
 A'=\{u\in O:\forall p\in A,\ pIu\},\qquad
 B'=\{p\in P:\forall u\in B,\ pIu\}.
\]

The two maps reverse inclusion and satisfy
`A⊆B'` iff `B⊆A'`. Consequently double derivation is extensive, monotone and
idempotent. A formal concept is precisely `(A,A')` with `A=A''`. Enumerating
all subsets of `P` and retaining those fixed points produces every concept.

The cover calculation checks every strict extent-inclusion pair and excludes
pairs with an intermediate extent. In a finite poset, transitive closure of
the covers equals its order: choose a minimal next element of an interval
and induct on the interval size. Thus upward cover reachability recovers
exact extent inclusion.

Let `γ(p)` be the least concept whose extent includes `p`; let `μ(u)` be the
concept whose extent is the extension of column `u`. That extension is a
closed extent, since it is the derivation of the singleton attribute set.
Then

\[
 pIu\iff\gamma(p)\le\mu(u).
\]

The forward implication follows because `μ(u)` is one of the concepts used
to generate `γ(p)`. The reverse follows because `p` belongs to the extent of
`γ(p)`. This proves exact incidence recovery from the Hasse scene plus its
identity anchors. The standard FCA definitions and this recovery convention
are documented by Ganter, Rudolph and Stumme. [R1]

Incidence-row inclusion is reflexive and transitive by subset inclusion.
Mutual inclusion is row equality. Quotienting by equal rows therefore gives
a partial order, whose covers the finite algorithm computes exactly.

For the topology test, a finite extension family is closed under arbitrary
unions and finite intersections iff it includes `∅,P` and is closed under
binary union and intersection. Every union of members is the union of a
finite subfamily because the family is finite. The binary test is therefore
complete. Duplicate column identities are retained, while this test is
explicitly about their family of extensions.

### 7.3 Complete hypercube obstruction

Suppose a connected graph has an isometric map `h` to a hypercube. An edge
`uv` changes exactly one coordinate, say `i`. For every vertex `x`, Hamming
distance to `h(u)` versus `h(v)` differs by exactly 1, and the nearer endpoint
is determined precisely by bit `i`. Thus there can be no edge tie, and that
edge's semicube partition is the partition by coordinate `i`.

Every nonconstant coordinate changes on some edge: join two vertices having
different bits by a graph path. Hence, after deleting constant coordinates,
the distinct edge semicubes are exactly the coordinate cuts of any isometric
embedding, up to permutation and complementation. Their computed Hamming
metric must therefore equal the graph metric on every pair.

This proves necessity of both checks and proves that a tie-free distance
mismatch excludes **every** binary hypercube isometry, not just the particular
layout produced by this program. Conversely, equality of all pairwise
distances directly certifies an isometry. The number of distinct cuts is also
the minimum number of nonconstant binary coordinates.

This is a finite exhaustive verification of the edge-semicube construction
associated with Djoković's characterization. Chepoi states the classical
criterion and construction in §1.2 of the cited paper. [R3]

### 7.4 Scene and task soundness

For each scene grammar, §5 gives a reconstruction of every retained table
entry from its primitive marks. The checker verifies the complete mark
inventory and spatial constraints before applying that reading.

For the operation table, incidence matrix, bipartite graph, and node-link
graph, reconstruction is the corresponding cell or edge lookup. The product
case follows from §7.1 and the bijection of displayed coordinate pairs. The
fibre case retains every exact input/output edge. The concept case follows
from §7.2. The cut case follows from §7.3. The distance-panel case uses
independently verified distances; in a loop-free undirected graph, distance
one is exactly adjacency.

Induction on a well-typed task expression now establishes equality of raw
and scene evaluation. Variable and constant cases use their identity keys;
primitive applications use the preceding reconstruction; connectives and
finite quantifiers apply the same truth functions to equal subresults.
Explicit undefined-value rules are identical in both evaluators. Unsupported
symbols cause an unsupported record rather than a fabricated answer.

The same induction adds the declared charges, proving every reported probe
count. The checker derives both the raw result and the scene result using
its own implementation. It imports no generator, structural detector or
renderer module.

### 7.5 Burden and comparison correctness

Proper segment intersections use integer orientation determinants; shared
endpoints do not count as crossings. Collinearity and bounding-interval checks
count nonincident node-on-edge incidences. Equal coordinates count
coincidences. Node, cell and edge inventories determine mark count exactly.

For bipartite views, exhaustive permutation search examines every two-layer
order. For node-link views, it examines every vertex order on the specified
parabola, a convex placement. Alternating endpoints characterize the proper
crossings of disjoint chords. Independently enumerating these finite classes
proves each claimed minimum within that class. Other scenes claim only the
crossings of their emitted coordinates.

Pareto comparison enumerates every ordered pair of scene cost vectors. A
scene is on the reported frontier iff no other vector is weakly smaller in
all coordinates and strictly smaller in at least one. The all-strict relation
is computed separately. No aggregation weights or qualitative preference
judgments are concealed in these comparisons.

## 8. Verification and prospective freeze

Before transfer selection, the complete test suite passed **45 tests**.
The end-to-end pipeline additionally records nine development inputs, six
renamed/permuted controls, the literal one-incidence sensitivity experiment,
eleven certificate/observation mutations rejected, and one isolated checker
execution. Six further geometry-mutation regressions reject swapped cell
positions in five substrate families and reversed concept-cover orientation.

The review found and fixed two concrete defects before freezing: arbitrary
task bindings among equal canonical table witnesses, and insufficient spatial
validation of non-operation grid panes. The final source includes the
regression tests; the original acceptance bugs are not left as limitations.

Fifteen source/specification files were frozen at
`2026-11-30T19:03:17.527272+00:00`. The SHA-256 of `freeze.json` is

```text
1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba
```

The manifest fixes the synthesizer, detectors, scene lowerings, renderer,
quality evaluator, checker, schema, observation rules, vocabulary, reproduction
driver and tests. An isolated selector was dispatched only after that hash
was recorded. Its permitted preselection reads were `SCHEMA.md` and the
manifest, excluding implementation, tests, vocabulary and generated results.

The transfer's selection record and execution outcome are reported in §11.
The hash proves byte identity with the recorded source. The local timestamps
and session record document the prospective protocol; they are not an
externally notarized timestamp or a statistical claim of independent sampling.

## 9. Relationship to the requested prior work

**Formal concept analysis.** The incidence detector directly implements
finite Galois derivations, closed extents, concept order and identity anchors.
These are established FCA constructions, not new discoveries attributed to
the synthesizer. Q55 adds common-input routing, alternate substrates and a
separate finite certificate checker. [R1, R5]

**Universal algebra.** The algebra detector uses ordinary congruence and
factor ideas, made exhaustive at the declared finite sizes. The important
engineering condition is the checked class-pair bijection, together with
exact reconstruction of the operation graph. Relation tables outside that
reduct are not silently asserted to factor. [R2]

**Partial cubes.** The graph detector uses edge semicubes and complete
distance verification. The contribution here is their integration as
identifier-blind routing evidence and scene certificates, including explicit
failure witnesses and a valid alternate scene. [R3, R6]

**Penrose.** Penrose separates mathematical declarations from authored visual
interpretations and can express genuinely different visual substrates. Its
Figure 18 explicitly contrasts disk and inclusion-tree interpretations.
Q55's distinction is therefore not that Penrose can only restyle one template.
Here raw finite tables trigger an enumerated family of structural analyses;
certified results route to authored scene grammars, whose readings and costs
are checked independently. [R7]

**Q54.** The linked baseline explicitly supplied three mathematical proposal
policies in §3.3 and an authored visual grammar in §3.4. Its transfer discussion
limited its claim to an instance within the declared input class. Q55 replaces
those theory-specific input schemas and proposal branches with one finite
signature grammar and invariant-based routing. Its visual and mathematical
primitives remain authored and disclosed. [R8]

## 10. Boundaries and what a designer still supplies

The finite-table schema is broader than the implemented visual routing. This
distinction is deliberate and checked through focus/omission records.

- **Size.** Inputs exceeding the stated element or canonical-search bound are
  rejected. The algorithms are exhaustive, not polynomial-time claims.
- **Algebraic reducts.** Congruences use operations whose input and output sorts
  are all the same. Heterogeneous operations and unrelated relations do not
  participate in that factor certificate. Their omitted tables are counted.
- **Partial operations.** The implemented congruences require definedness
  saturation on each quotient argument fibre. Ordinary partial-algebra
  products can have projection kernels that fail this stronger condition.
  For example, a partial unary identity defined only at `(0,0)` on
  `{0,1}²` is the product of two identities each defined only at `0`, but its
  coordinate kernels are not strong congruences. The program's negative
  partial-product result excludes only its declared strong-congruence class.
- **Scene coverage.** Binary relations have the stated incidence/graph routes.
  Arbitrary-arity relations and heterogeneous-operation-only inputs do not
  have a dedicated scene grammar. A homogeneous algebra with no proper
  nontrivial congruence may generate only its operation table. The theorem
  of at least two distinct substrates covers every required control and any
  further input meeting the explicit route conditions, not every conceivable
  finite signature.
- **Intrinsic structure.** The program does not establish ring axioms,
  homotopy type, automorphism groups, token-net regions or every useful
  decomposition. It reports only the exact invariants in the frozen vocabulary.
- **Quality.** Probe costs are for the fixed eager reader; text aesthetics,
  total computational work, optimal decision trees, human learning and
  perceptual time are not measured. Crossing minima are restricted to the
  declared finite layout classes. The report does not claim a universally
  preferred visual notation.
- **Export boundary.** The checker certifies the JSON scene and its integer
  geometry. SVG/HTML are deterministic exports through the frozen renderer;
  the checker does not parse SVG, measure fonts or validate browser
  rasterization. Representative emitted diagrams were also rendered and
  visually inspected. Text labels do not enter the mathematical cost model.

A designer supplies a finite mathematical definition as tables, the desired
formal task, and—when extending the system—a new generic detector or scene
grammar with its reading and proof obligations. For the required controls
and the recorded transfer run, no per-theory synthesis adapter or visual
instruction is supplied. The fixture encoders merely expand mathematical
definitions into the uniform schema and are separate from the synthesizer.

## 11. Post-freeze fourth theory: the symmetric group S3

The independent selector chose `S3` at
`2026-11-30T19:04:28.474281+00:00`, after the freeze in §8. It supplied all six
permutations of three letters, composition, inversion and identity: one
binary, one unary and one nullary total operation, with 36, 6 and 1 rows.
There are no supplied relations. Element, operation, row and task orders were
shuffled. The input has only opaque IDs and the four uniform-schema fields.

The selector read the schema and freeze manifest, chose one candidate, and
computed expected answers from permutation functions before running any
synthesizer or checker. The complete record is `transfer_selection.md`; its
independent encoder/oracle is `transfer_encoder.py`.

Input SHA-256:

```text
3b2d2d338e4fb765197753645f7f34823998e01da1c9cfe5f1e8130b0aa5667e
```

### 11.1 Unchanged-code result

The frozen detector examined 203 partitions and returned exactly three
congruences: discrete, indiscrete, and

\[
 \{\{e,(123),(132)\},\{(12),(13),(23)\}\}.
\]

The latter is the normal-subgroup congruence for `A3`, with a two-element
quotient. No proper two-factor product was found. By §7.1 this certifies
direct indecomposability of the supplied total operational signature.

Two faithful substrates were generated and independently accepted:

| View | Marks | Cells | Crossings | Collapsed pairs | Omitted table entries |
|---|---:|---:|---:|---:|---:|
| Operation table | 43 | 43 | 0 | 0 | 0 |
| Quotient fibres with exact lifts | 107 | 7 | 362 | 0 | 0 |

Both scenes answered every transfer task. `verify_transfer.py` compared
**all 206 scene/assignment answers** against the selector's direct permutation
oracle, including the identities of the satisfying assignments, not merely
their counts.

| Task | True assignments | Table probes | Quotient/fibre probes |
|---|---:|---:|---:|
| Commuting ordered pairs | 18/36 | 72 | 360 |
| Conjugate ordered pairs | 14/36 | 648 | 3,024 |
| Central elements | 1/6 | 72 | 360 |
| Nonidentity elements whose square is the identity | 3/6 | 18 | 66 |
| Nonidentity elements whose cube is the identity | 2/6 | 24 | 96 |
| Values attained by a commutator | 3/6 | 1,080 | 4,968 |
| Values attained as squares | 3/6 | 36 | 180 |
| Associativity, identity and inverse laws | 1/1 | 924 | 4,560 |

The table dominates the quotient/fibre scene for all eight tasks under the
frozen vector. The transfer does not manufacture a favourable ranking for
the derived quotient. Its result is successful structural discovery,
multi-substrate generation and exact checking, with an unfavourable cost
comparison for one generated view.

### 11.2 What transferred, and what did not

No new branch, detector, task constructor, lowering, checker clause or metric
was added. The new theory uses noncommutative group questions, a unary inverse
table and a nullary identity table, through the same signature grammar used
for rings, incidences and edit relations.

The program did not autonomously select conjugacy classes, a Cayley-generator
graph or a semidirect-product substrate. The supplied task asks a conjugacy
predicate and the generic evaluator computes its truth table. That is distinct
from a detector selecting a new substrate from conjugacy structure.

One concrete missed structure is

\[
 S_3\cong C_3\rtimes C_2.
\]

The independent verification script establishes it directly: choose
`a=(123)` and `b=(12)`; verify `a³=b²=e`, `bab=a⁻¹`, and that the six words
`a^i b^j` with `0≤i<3,0≤j<2` are all distinct permutations. The frozen library
has no semidirect-product detector or lowering. This omission does not
contradict its direct-product obstruction.

All **15 frozen file hashes** matched before and after the full ten-input
execution and before and after the separate permutation-oracle comparison.
`results/validation.json` and `results/transfer_validation.json` record these
checks. No failed transfer run, substitute theory or post-freeze tuning was
needed.

## 12. Completion ledger

| Requested obligation | Delivered evidence |
|---|---|
| One uniform declarative schema | `SCHEMA.md`, all ten input JSON files, strict parser and checker |
| No identifier-based theory recognition | Anonymous-table canonicalization; complete renaming/permutation regressions |
| Structural discovery on all controls | Complete congruence, concept/preorder/topology and distance-cut certificates |
| At least two genuine substrates per control | 25 SVG/JSON scenes across ten inputs; substrate semantics in §5 |
| Standalone checker without generator imports | `checker.py`; isolated subprocess test |
| Faithfulness and spatial semantics | Exhaustive primitive validation, grid/cover checks and reconstruction proofs |
| Objective information, task and burden costs | Frozen observation model; all 91 scene/task comparison records |
| Dominance and incomparable alternatives | Exact task-specific frontiers; tables in §6 and §11 |
| Rings and their obstruction/quotient | `z6`, `z4`, exhaustive factor proofs and generic predicate answers |
| Incidence-derived topology and order | `sierpinski`, `circle`, separate concept and topological closures |
| Both partial-cube failure mechanisms | `diagonal4` tie; `k23` tie-free distance mismatch |
| Literal one-entry sensitivity | `circle_flip`; changed concepts, topology witness and Pareto frontier |
| Frozen cross-theory transfer | Prospective S3 selection; unchanged hashes; two accepted scenes; independent oracle |
| Fresh fifth-theory reproduction | Commands in §2; no synthesis code modification required |
| Honest authored vocabulary and limits | `vocabulary.json`, §§1, 9–11 |

The completed run has **10 inputs, 25 scenes, 37 task records, 2,000 raw task
assignments, and 4,402 scene/assignment evaluations**. All generated scenes
and supported task evaluations passed independent checking. All 45 unit tests
passed again after freezing. The broad exclusions in §10 are explicit limits
of this implementation, not unsupported claims hidden behind the successful
control results.

## References

- **[R1]** B. Ganter, S. Rudolph, G. Stumme, *Explaining Data with Formal Concept
  Analysis*, definitions and incidence recovery, pp. 2–4.
  <https://iccl.inf.tu-dresden.de/w/images/4/49/IntroFCA-RW2019.pdf>
- **[R2]** S. Burris, H. P. Sankappanavar, *A Course in Universal Algebra*,
  II.7, Definition 7.4 and Theorem 7.5.
  <https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf>
- **[R3]** V. Chepoi, *Distance-preserving subgraphs of Johnson graphs*, §1.2,
  recalling Djoković's hypercube criterion and coordinate construction.
  <https://arxiv.org/pdf/1503.04047>
- **[R4]** J. P. May, Y. Pishevar, *Finite Spaces and Larger Contexts*.
  <https://math.uchicago.edu/~may/PAPERS/FINITE.pdf>
- **[R5]** B. Ganter, R. Wille, *Formal Concept Analysis: Mathematical
  Foundations*. <https://doi.org/10.1007/978-3-642-59830-2>
- **[R6]** D. Ž. Djoković, *Distance-preserving subgraphs of hypercubes*,
  Journal of Combinatorial Theory B 14 (1973), 263–267.
  <https://doi.org/10.1016/0095-8956(73)90010-5>
- **[R7]** K. Ye et al., *Penrose: From Mathematical Notation to Beautiful
  Diagrams*, SIGGRAPH 2020, official project page, especially Figure 18.
  <https://penrose.cs.cmu.edu/siggraph20>
  <https://doi.org/10.1145/3386569.3392375>
- **[R8]** *Q54 resolution*, repository revision `60d1fa9`, §§3.3–3.4,
  8.5 and 14. Retrieved file blob:
  `8c0ea6700617a1a630e7b5dcd2a5017e13c65225`.
  <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/60d1fa9/docs/research/responses/pending/Q54-resolution.md>
