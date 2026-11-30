# Q55-request-02: executable resolution and exact boundary

## 1. Result

The package implements the requested experiment with one tag-free finite-table
schema, structural discovery, law-absorbing native carriers, an independent
standalone checker, generated vector diagrams, sequential and spatial quality
certificates, explicit Pareto fronts, relabelling/edit controls and prospective
content-hash transfer trials.

**All ten named mathematical controls have at least two genuinely distinct
law-absorbing views.** The development run has 49 scenes, 29 qualifying scenes,
47 formal tasks, 2,359 free-variable assignments, 5,656 supported scene/task
assignments, 287 local law records, 840 source-obligation records and 153 admitted
counterconfigurations. All 126 tests pass. These are executable measurements,
not estimated counts: run `python3 reproduce.py --results reproduced` and inspect
`reproduced/validation.json`; run `python3 -m unittest discover -v` for the tests.

The result has a precise boundary. The first independently selected frozen
transfer, a finite category with partial composition, produced **no qualifying
view**. The second, a tetrahedral quandle, produced two. Both trials are retained;
checker acceptance of the first certifies accurate failure reporting, not a
successful diagram. This implementation does not establish a two-view theorem
for every finite signature admitted by its input grammar.

The complete deliverable comprises source code, raw inputs, exact semantic scene
JSON, SVGs, every structural/law/quality certificate, reproduction scripts, the
content manifest, the prospective selection records and independent expected
answers. `Q55-gallery.html` is a self-contained inspector. `PROOFS.md` supplies
full proofs; `VOCABULARY.md` lists every authored rule. There are no unfinished
implementation stubs or external mathematical/LLM oracles.

## 2. What is discovered and what is authored

The input has exactly four fields: sorts, relations, operations and tasks.
Identifiers supply references only. Every total/partial table is data; no
field states ring, topology, graph, loop, category, quandle, renderer, quotient,
coordinate or desired picture. The parser rejects undeclared fields and malformed
references. Formal tasks use one typed grammar of application, membership,
equality, Boolean operations, finite quantification, graph distance, row
implication and incidence adherence.

Canonicalization minimizes the mathematical integer-table encoding over all
permitted sort and element renumberings. Task references break only structural
ties, with binder/task spellings erased. The implementation admits at most eight
elements per sort and 250,000 canonicalization trials. These are explicit
computational caps. The proof is elementary: a renaming bijects the same set of
candidate encodings, so the lexicographic minimum is unchanged. The checker
independently checks the supplied raw-to-normalized bijection and every task;
it does not need to trust canonical minimality to establish soundness.

The finite authored structural library performs these analyses:

- Every strong definedness-saturated congruence of each homogeneous operational
  reduct; on total operations this is ordinary congruence compatibility.
- Every nontrivial binary direct product obtained from a pair of congruences
  whose paired quotient map is a bijection onto the complete product.
- Every formal concept of every binary incidence, the extent-inclusion covers,
  row-inclusion preorder, equal-row quotient and quotient covers.
- Exact finite-topology closure of the distinct column-extension family.
- BFS distances and edge-distance cuts on connected, nonempty, symmetric,
  irreflexive binary relations, with exact tie or Hamming-distance obstructions.
- Total homogeneous binary operation laws: commutativity, associativity,
  idempotence, row and column cancellation, units, translations and every
  translation-composition equality or endpoint failure.

Those analyses route to ten structural carrier families and three disqualified
baselines. The input author supplies no construction hints; the system designer
supplies this finite generic vocabulary. It is not an unrestricted invention
engine for new mathematics or new visual grammars. In particular, the word
“discovery” refers to finding all applicable instances of the disclosed analyses,
not to inventing the congruence theorem, FCA, cube embeddings or a new theory of
3-nets during execution.

## 3. Required controls

### 3.1 Rings from two opaque binary tables

The exhaustive algebra analysis examines all 203 set partitions for the six-element
input and all 15 for the four-element input. It finds four congruences and one
nontrivial binary product for the former; three congruences and no such product
for the latter. There is no ring-name dispatch.

Interpreting the supplied fixture elements as residues, the six-element quotient
partitions are

\[
\{\{0,3\},\{1,4\},\{2,5\}\},\qquad
\{\{0,2,4\},\{1,3,5\}\}.
\]

Their paired class map gives the familiar product, equivalent after quotient
renaming to \(x\mapsto(x\bmod2,x\bmod3)\). All factor operation tables are
computed, rather than supplied. The four-element input's unique proper
nontrivial congruence is \(\{\{0,2\},\{1,3\}\}\). Exhaustion of every partition
pair proves the stated absence of a nontrivial binary product.

The required nonzero-zero-divisor tasks return \(\{2,3,4\}\) modulo 6 and
\(\{2\}\) modulo 4. The nonzero-nilpotent tasks return the empty set modulo 6
and \(\{2\}\) modulo 4. Zero is selected through the operation table's absorbing
property, not by an identifier convention. The tasks and independent fixture
expectations are in `fixtures.py` and `test_inputs.json`.

Qualifying competing views include the symmetric table and congruence-fibre
view for both inputs, and the independent product grid for the six-element input.
The additive operation additionally supports a permutation table and translation
matchings. These single-operation views explicitly omit multiplication and do
not answer the multiplication-dependent tasks.

| Input/view | Marks | One operation lookup | Nonzero zero-divisor query, worst per element | Nonzero nilpotent query, worst per element |
|---|---:|---:|---:|---:|
| Six-element symmetric table | 72 | 1 | 108 | 162 |
| Six-element product grid | 37 | 5 | 540 | 810 |
| Six-element three-class fibres | 252 | 5 | 540 | 810 |
| Six-element two-class fibres | 240 | 5 | 540 | 810 |
| Four-element symmetric table | 32 | 1 | 48 | 56 |
| Four-element congruence fibres | 116 | 5 | 240 | 280 |

These costs use the same eager formal task interpreter; they do not assume a
specialized mental shortcut for a ring factorization. The product saves marks
and exposes five convex coordinate-fibre regions. The symmetric table wins
sequential lookup. The fibre views expose their quotient constraints but incur
large arrow-crossing costs, all reported: 1,066 and 832 for the two six-element
views, and 153 for the four-element view. The implementation does not hide a
poor geometric arrangement behind a positive law certificate.

### 3.2 Topological incidence, concepts and specialization

The Sierpiński incidence produces three formal concepts and the expected two-class
chain. The finite-circle incidence produces seven formal concepts, eight concept
covers and the four-point quotient order with two minimal and two maximal
points, every minimum below every maximum. The specialization convention is
\(p\le q\) iff every supplied open containing \(p\) also contains \(q\);
opens are upward closed in this convention.

Both spaces receive a strict-height Hasse carrier and a containment-region
carrier. The Hasse order is reflexive transitive reachability in a DAG. The
region order is inclusion among distinct site masks. Every original point is
retained by a point-to-class anchor; every original open has a separate generator
address. Membership is recovered by upward generation. The raw Boolean matrix
is an evaluated baseline with zero structural absorption.

| Finite-circle view | Membership probes | Row-inclusion probes | Adherence worst case | Strict enclosures | Crossing-free reachable node pairs | Actual / forced crossings |
|---|---:|---:|---:|---:|---:|---:|
| Raw matrix, disqualified | 1 | 14 | 35 | 0 | 0 | 0 / 0 |
| Hasse order | 11 | 154 | 385 | 0 | 2 | 1 / 1 |
| Containment regions | 37 | 518 | 1,295 | 4 | 0 | 0 / 0 |

The Hasse crossing minimum is exact only for assignments of class identities
among the existing fixed-height slots. In the circle, all four cross-level
edges join two nodes on each of two levels, forcing one crossing in that class.
No claim is made about unrestricted curved diagrams. The region view exposes
four strict inclusions without edge crossings, but its declared sequential
membership reader inspects more sites.

On every supplied point/subset pair, adherence agrees with topological closure
because the topology check succeeds. The same formula remains an exact incidence
query when topology fails; the program then stops calling it topological closure.

### 3.3 Edit graphs and the partial-cube boundary

| Input | Discovered result | Two primary carrier types |
|---|---|---|
| Four-state path | Exact three-bit isometry | Simple graph; cut panel |
| Four-state square | Exact two-bit isometry | Simple graph; cut panel |
| Square plus diagonal | Equidistant tie at an edge | Simple graph; symmetric distance panel |
| \(K_{2,3}\) | Six tie-free cuts, but a graph-distance/Hamming mismatch | Simple graph; symmetric distance panel |

For the normalized diagonal square, edge \([0,1]\) and vertex 2 have distances
\((1,1)\). For normalized \(K_{2,3}\), the reported pair \([0,1]\) has graph
distance 1 and cut Hamming distance 3. These are exact witnesses, not failure
labels without data. The separate checker reconstructs every distance and cut.

The cut test is complete for its stated graph class. In any isometric cube
embedding, an edge changes one bit and its distance halves identify that bit.
Every nonconstant coordinate changes along some path in a connected graph.
Thus all coordinate cuts occur among the edge cuts; if their deduplicated bits
fail a distance comparison, no isometric cube embedding exists.

The square's graph takes one probe for adjacency and six for distance. Its cut
panel takes four for either. Therefore the sequential primary frontier is the
graph for next-step lookup and the panel for distance. Adding spatial axes
retains both on each joint frontier: the graph has eight marks and six clean
reachable pairs; the panel has sixteen marks and twenty-two aligned site pairs.
This is a task-dependent change with explicit costs, not a weighted score.

For \(K_{2,3}\), the graph has eleven marks, one actual crossing and an exact
convex-placement minimum of one; the distance panel has twenty-five marks and
zero crossings. A distance read costs ten graph edge-slot probes versus one
panel cell. The graph nevertheless retains ten reachable vertex pairs after
crossing edges are removed. This metric concerns existence of clean paths,
not preservation of their shortest lengths. Both remain on the joint frontier.
The convex restriction must not be confused with unrestricted planarity.

### 3.4 Order-five loop versus cyclic group

The nonassociative control is not a guessed invalid table. The fixture program
enumerates reduced Latin tables in lexicographic order and selects the first
with an associativity failure. Its table is

| \(*\) | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 2 | 3 | 4 |
| 1 | 1 | 0 | 3 | 4 | 2 |
| 2 | 2 | 3 | 4 | 0 | 1 |
| 3 | 3 | 4 | 1 | 2 | 0 |
| 4 | 4 | 2 | 0 | 1 | 3 |

Every row and column is bijective and 0 is a two-sided unit. The explicit
failure is

\[
(1*1)*2=0*2=2,\qquad 1*(1*2)=1*3=4.
\]

The cyclic group satisfies all 125 associativity equations; the loop satisfies
74 and fails 51. Define \(L_a(x)=a*x\). The matching display draws both
\(L_a\circ L_b\) as a two-edge path and \(L_{a*b}\) as a direct edge for every
\((a,b,x)\). Endpoint agreement is exactly the associativity equation. Thus
all 125 geometric traces close for the group; 74 close for the loop. The gallery
computes these counts from the emitted edges and identifies the first unequal
endpoint pair. This is the translation-composition alternative explicitly
allowed by the request; it is not a claimed general Reidemeister theorem.

The qualifying pair is a permutation-coded table and translation-matching
geometry. The first has 25 marks and costs one probe per operation. The second
has 425 nodes and 400 edges, costs two probes per operation, and displays every
composition comparison. Its 716 proper crossings on the loop are reported.
Its grid alignment and clean path structure keep it incomparable with the table
on the joint quality vector. Parallel exposure does not erase its density cost.

A symmetric table and a permutation table can have the same visible matrix on
a commutative instance. They are not used as the required two distinct visual
substrates. The required pair uses matrix incidence versus matching paths.

## 4. Universal law absorption and illegal-state exclusion

For a native grammar K, let W_K(c) mean that code c is well formed and D_K(c)
be its decoded finite structure. An absorbed property P means

\[
\forall c\;\bigl(W_K(c)\Rightarrow P(D_K(c))\bigr).
\]

This quantifier is independent of the supplied input. Faithfulness is checked
later as equality between D_K(c) and the selected input reduct. The code never
defines W_K(c) as “the input passed P.” The proof kernel recognizes the following
structural constructors.

| Native construction | Automatically enforced | Concrete illegal class excluded | Constraints still external |
|---|---|---|---|
| One output per unordered argument pair | Commutativity | Different outputs after exchanging arguments | Associativity, units, cancellation |
| Residual index typed by a quotient-selected output block | Selected congruence | Output escaping its required quotient class | Other congruences and internal operation laws |
| Two independent factor tables and a product bijection | Factor independence and both kernels | An output coordinate depending on the other factor's inputs | Factor operation laws |
| Successive deletion from unused row values | Row cancellation | Two entries in one row with the same output | Column cancellation, unit, associativity |
| Strict-height DAG reachability | Native class partial order | A directed cycle or failure of transitive reachability | Exact equality with row order, topology |
| Distinct finite site masks with inclusion | Native class partial order | Mutual inclusion of distinct class masks | Exact row-order equality, topology |
| Upward generation from column generators | Monotone incidence on native order | An incident class below a nonincident class in the same column | The family being all opens or closed under unions/intersections |
| Strict unordered graph pairs | Symmetry and irreflexivity | A one-way adjacency or self-loop | Connectedness, bipartiteness, cube isometry |
| Injective bit rows with Hamming-one adjacency | Simple bipartite graph and cut consistency | Same-parity adjacent vertices or inconsistent cut membership | Connectedness/isometry unless the full cube occurs |
| Positive mirrored pair distances with fixed zero diagonal | Simple symmetric value-one adjacency | Asymmetric adjacency or a loop | Triangle inequality and shortest-distance equality |

The deletion argument is an induction: at step j there are exactly n-j unused
values; removing one cannot repeat a previously removed value. It proves row
cancellation for every code. It does not prove column cancellation. Choosing
the identity permutation in every row yields \(f(a,b)=b\), a legal code in
which each column repeats its column index when \(n>1\). Choosing the same nonidentity cycle in every row yields
\(f(a,b)=\sigma(b)\), whose two association orders give \(\sigma(c)\) and
\(\sigma^2(c)\). These are concrete counterconfigurations, not hypothetical warnings.

Likewise, a valid symmetric table can be nonassociative, a compatible fibre
operation can fail the ring laws, and an arbitrary subset of a cube can be
disconnected. The full-cube exception is proved from injectivity and
\(n=2^d\), which force every bit string to occur; flipping differing bits gives
the exact shortest path. All such side conditions are explicit in the ledger.

Every local ledger partitions its registered native properties into absorbed
and external, records false external properties too, names the excluded classes,
and supplies complete valid countercodes for the illustrated admitted classes.
The checker revalidates every countercode, its fixed signature/partition/frame,
and the failure of the named predicate. The list illustrates representable
illegal states; it does not claim to enumerate every possible counterexample.

A separate complete input-obligation registry accounts for all discovered source
claims in every competing view. For example, the six-element symmetric table
must list both discovered nontrivial congruences and the product as external;
the product grid absorbs the selected kernels/product but not catalogue
completeness. A single-operation view marks obligations requiring the missing
operation as omitted. No discovered source obligation silently disappears when
the carrier changes.

The raw table, raw Boolean matrix and post-hoc sign rail have empty absorbed
lists and never count toward the two-view requirement. Generic finite typing or
functionality alone receives no structural credit. The sign rail is retained
specifically as a negative baseline.

## 5. Checking, measurements and Pareto claims

`checker.py` is a standalone standard-library program. It imports none of the
generator, renderer, carrier or evaluator modules. It verifies the submitted
normalization maps against the raw tables and independently reconstructs typed
tasks, structural catalogues, native decoding, law
profiles, source-obligation binding, semantic geometry, task answers/probes and
quality comparisons. Isolated execution copies only this checker and three JSON
files to a temporary directory and uses Python isolated mode.

A scene's free parameters are bound to typed sites and exact edges. Regions
must have exactly their prescribed semantic members. A point-class anchor or
quotient cell cannot be relocated into a structural region, then legitimized
merely by recomputing region members and scores. Extra decorative regions,
marks or panes are rejected. Display names, colors, prose and verdict labels
are not trusted mathematical evidence.

The checker permits some placements beyond the generator's deterministic layout:
for example, alternative matrix gaps or an anchor pane above the order sites,
provided required address incidence, direction, region membership and other
bindings hold. It measures the submitted geometry anew. Acceptance therefore
certifies semantic fidelity and measured geometry, not byte identity with the
generator's SVG.

Sequential observations are declared unit-cost named cell, site or potential
edge-slot reads. Arithmetic on observed values is free; evaluation is eager,
quantifiers exhaust their assignments and repeated reads receive no cache credit.
Every task gives all answers, all assignment costs, their sum and their maximum.
The costs are not measured human search times or claims of optimal algorithms.

Eleven exact geometry measurements record marks, proper crossings, nonincident
node-on-edge hits, coincident centers, strict region inclusions, convex regions,
rational compactness, within-pane grid alignment, decorated-site reflection and
translation matches, and crossing-free reachable pairs. Forced-crossing bounds
are separately computed by exact enumeration in the named graph/Hasse layout
classes. Reflection/translation scores refer to site alignment, not arbitrary
semantic automorphisms. Empty regions contribute zero. Geometry uses integers
and exact rational arithmetic, with no floating comparison tolerance.

The quality relation minimizes loss, unsupported cases, total/worst probes,
marks and incidental defects while maximizing the stated spatial exposures.
Pareto dominance requires no worsening on any axis and strict improvement on
at least one; all-strict dominance requires improvement on every axis. No
weighted sum is used. Absolute exposure counts can favor more marks, and marks
are simultaneously a cost; that tension remains visible.

Every task publishes three fronts for each mode:

1. Structural: supported tasks and a qualifying native law profile.
2. Feasible: all supported tasks, including raw baselines.
3. Diagnostic: every scene, including unsupported probe lower bounds.

The third is not presented as a set of methods that answer the task. In
particular, a sign rail with no answer is excluded from both usable fronts.

The change from sequential to spatial comparison is substantive. On circle
membership the structural sequential frontier is the Hasse view alone; the
joint frontier retains Hasse and regions. On square distance, sequential
comparison selects the cut panel; joint comparison retains both panel and graph.
On ring operation lookup, the symmetric table wins sequentially while product
and quotient alternatives survive joint comparison. These are explicit
incomparabilities, not a claim that one visualization is universally best.

## 6. Relabellings, edits and audit corrections

Four controls—six-element ring, circle, square and order-five loop—are relabelled
with two deterministic seeds each. Every element, sort, relation and operation
identifier changes; declaration arrays and all table orders are permuted.
Normalized mathematical data, structural results, complete scenes and ledgers,
quality vectors and comparisons remain identical. Separate core tests cover
alpha-renaming of binders and symmetry between identical sorts/symbols.

The single-incidence circle edit removes one maximal point from the full column.
The exact raw input differs at that one bit. Concept count changes from 7 to 10,
concept covers from 8 to 15, and topology fails with a missing-full-set witness.
Membership truths change 14/28 to 13/28, row-inclusion truths 8/16 to 6/16, and
adherence truths 44/64 to 42/64. Region inclusions change from four to two and
the Hasse forced bound changes from one to zero. The two native order types
remain valid, while their external topology assertion changes to false.

The loop edit changes only \(1*1\) from 0 to 1. It preserves the unit and
destroys both row and column cancellation. Associative triples change from 74
to 71. The two cancellation-based routes disappear; only disqualified baselines
remain, so every structural frontier is empty. This is an intentional
sensitivity diagnostic. A carrier whose premise has ceased to hold is not
retained under a misleading structural label.

Adding the square's diagonal is one undirected edge, hence two Boolean relation
coordinates. It replaces the exact cut route with the mirrored-distance route
and exposes the tie obstruction. The literal one-coordinate requirements are
separately met by the incidence and operation edits above.

An independent pre-freeze review found and corrected three issues: an unbounded
site count could break the region inclusion realization; region membership checks
needed exact semantic typing, not just geometric truth; and every discovered
source property needed explicit accounting across competing views. Regression
checks reject both original geometric exploits and forged/missing obligations.
The review also required task-feasible frontiers and corrected an output filename.
The complete review and its closure are retained in `docs/pre-freeze-review.md`.

The final test suite has 126 tests and the reproduction evidence records 31
pipeline corruption cases. The verbose unittest command prints the full suite's
test names and total. The reproduction JSON records the separate pipeline checks. Every
geometry metric, false proof rule, omitted exclusion, false qualification,
invalid permutation digit, missing composition edge, false obstruction, extra
pane/region, wrong task cost, incorrect frontier and source-obligation omission
has rejection coverage. Earlier independent metric implementations also agreed
on 500 seeded random valid geometries.

## 7. Prospective freeze and two unseen subjects

The source, schema, native carrier definitions, structural detectors, proof-rule
registry, observation policy, quality evaluator, standalone checker, developer
controls, tests and vocabulary were frozen on **30 November 2026 at
16:22:45 America/New_York** (21:22:45 UTC). The manifest covers 38 files.

Aggregate SHA-256:

```text
901958988d91dc07bc59ae76377dbb9f8aa163dfe72dceea6d72fe00769154ca
```

Manifest SHA-256:

```text
dc9b1b5ed84a92d263a45d678b556a1bd13edc79554246f1a6519ff318aaf724
```

Each chooser received only the schema, manifest, size bound and excluded
subjects before selection. Neither saw the implementation or results before
fixing a subject, raw input and independent expected answers. The first chooser
selected a finite category. A second independent selection was commissioned
before the root received that trial's outcome; its chooser was told only to
exclude categories as well as the development families. It selected a quandle.
All trials and misses are reported. No unsuccessful trial was replaced and no
frozen code or policy changed.

| Trial | Subject fixed, UTC | Input/expected answers committed, UTC | Qualifying views | Scene-supported assignments |
|---|---|---|---:|---:|
| 05: split-retraction category | 21:24:34 | 21:27:21 | 0 | 0/239 |
| 06: tetrahedral quandle | 21:28:39 | 21:30:07 | 2 | 549/549 in each of three operation-preserving views |

Content hashes establish unchanged bytes across the recorded selection/run
boundary. They are not a cryptographic proof of an agent's private prior
knowledge. The prospective records disclose the procedure, every supplied file,
and the exclusion of the earlier revision's S3 trial.

### 7.1 Negative transfer: a finite category

The independently chosen category has two objects and five arrows, generated by

\[
i:B\to A,\qquad r:A\to B,\qquad r\circ i=1_B,
\qquad i\circ r=e\ne1_A.
\]

The encoder realizes the arrows as actual finite functions and supplies source,
target, identity and partial composition tables. It has no binary relations,
three unary operations and one partial binary operation with thirteen defined
compositions. The single schema accepts it with 240 candidate renumberings.
Fourteen tasks have 239 independently committed assignments covering identities,
composability, associativity, idempotents, isomorphisms, the strict one-sided
inverse and splitting.

Every independent answer agrees with both raw and normalized task semantics.
The structural engine examines all 52 partitions of the five-arrow sort and
finds the discrete congruence and the strong congruence identifying \(1_A\)
with \(e\). It finds no nontrivial product. Its operational scene routes require
total homogeneous tables, so this partial/heterogeneous signature generates
only an empty sign-rail baseline: zero marks, zero absorbed laws, zero qualifying
views and zero supported scene-task assignments. Its four source obligations
are correctly marked omitted. Loss is eleven element-pair distinctions and
thirty-seven possible operation-table coordinates.

For all fourteen tasks the feasible and structural frontiers are empty. The
diagnostic frontier \([0]\) does not turn the empty view into a method for
answering the task. Checker acceptance verifies this record accurately; it
cannot be read as successful category synthesis.

This is an explicit counterexample to unrestricted successful synthesis by this
frozen implementation over every admitted signature. The complete failed trial,
independent answers and validation are retained in `transfer_artifacts/` and
`results/transfer_05/`. No encoding correction or subject change occurred.

### 7.2 Positive operation-level transfer, incomplete axiom absorption: a quandle

The second subject is the four-element conjugacy class of \((0\,1\,2)\) in
\(A_4\), with \(x\triangleright y=y^{-1}xy\). Only that four-element set and
its single total binary table are supplied; the group table and subject name
are absent from the input. The normalized table is

| \(\triangleright\) | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 0 | 2 | 3 | 1 |
| 1 | 3 | 1 | 0 | 2 |
| 2 | 1 | 3 | 2 | 0 |
| 3 | 2 | 0 | 1 | 3 |

The frozen engine emits a raw table, permutation-coded table, translation
matching and sign rail. The middle two qualify because their grammars enforce
row bijectivity. All twelve tasks and all 549 assignments match the precommitted
permutation-model answers in each of the three operation-preserving views:
1,647 independently compared scene answers. The sign rail answers none.

The tested identities include idempotence (4/4), right self-distributivity
(64/64), mediality (256/256), order-three right translations (16/16) and unique
right-translation fixed points (16/16). Associativity holds on 16/64 triples,
commutativity on 4/16 pairs, and no two-sided identity exists. The cyclic crossing
equations have sixteen solutions: four constant and twelve nonconstant triples.
All values come from complete finite enumeration in the independent encoder and
validator, not external mathematical software.

This transfer must not be overstated. A quandle requires bijectivity of the
right translations \(R_y(x)=x\triangleright y\), corresponding to columns.
The native code enforces bijectivity of \(L_x(y)=x\triangleright y\), corresponding
to rows. Column bijectivity and idempotence remain external. Right
self-distributivity has no structural detector or law-ledger rule, although its
formal task is answered correctly. The frozen system therefore reuses a faithful
generic algebraic encoding; it does not discover or enforce the complete quandle
axioms.

That limitation has a concrete valid native code. An admitted change to the
first Lehmer row decodes it as \([1,2,3,0]\), with the other rows unchanged.
Every row remains bijective, but a column repeats 1, \(0\triangleright0=1\),
and self-distributivity fails on 27/64 triples. At \((0,0,0)\), the two sides
are 3 and 1. The retained countercode proves the missing enforcement directly.

For all twelve tasks, the structural sequential frontier consists of the
permutation table and the joint frontier retains both table and matching. The
table uses sixteen marks and 2,804 total probes over the workload; the matching
uses 432 marks, 5,608 probes, 284 proper crossings and 32 node-edge hits. Its
larger spatial exposure is a separate benefit, not an excuse to suppress those
costs. The complete result is in `transfer_06_report.md` and
`transfer_06_artifacts/`.

### 7.3 Combined replay

The final unchanged-code replay covers fourteen inputs, fifty-four scenes,
seventy-three tasks, 3,147 free-variable assignments and 7,303 supported scene
assignments. It verifies the manifest before and after the run and separately
executes the checker in isolation on both transfer inputs. The negative category
assignments remain unsupported; the denominator is not silently reduced to
successful trials.

## 8. Relationship to the cited work

**Formal concept analysis.** The binary-incidence detector implements the Galois
closure construction of concepts and the extent-inclusion order. The region and
Hasse views here use the recovered row-order quotient, together with generators
that reconstruct the original incidence. This follows the finite-context
mathematics surveyed by Ganter, Rudolph and Stumme; it does not claim to invent
FCA. See [their introduction](https://iccl.inf.tu-dresden.de/w/images/4/49/IntroFCA-RW2019.pdf)
and the requested [Ganter–Wille reference](https://doi.org/10.1007/978-3-642-59830-2).

**Universal algebra.** Congruences and product kernels supply a common analysis
for the opaque ring, group, loop and quandle tables. The implementation uses
complete finite enumeration and an explicit quotient-product bijection. Its
homogeneous scope and stronger partial-operation convention are stated instead
of claiming an unrestricted multi-sorted factorization theorem. Background:
[Burris and Sankappanavar, *A Course in Universal Algebra*](https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf).

**Djoković cuts.** The graph analysis uses the two distance halves of every edge,
then checks the resulting Hamming metric exactly. Its success and negative
certificates specialize the partial-cube idea, with a direct elementary
completeness proof in `PROOFS.md`. References:
[Djoković 1973](https://doi.org/10.1016/0095-8956(73)90010-5) and
[Chepoi's account of the distance-halfspace construction](https://arxiv.org/pdf/1503.04047).

**Translations of quasigroups.** The correspondence between associativity and
\(L_aL_b=L_{a*b}\) is also described in the official
[GAP LOOPS documentation, §3.3](https://gap-packages.github.io/loops/doc/chap3_mj.html).
Here it is implemented directly on finite tables and explicit geometric paths;
GAP is not a dependency or oracle.

**Penrose.** Penrose separates mathematical statements from user-authored visual
interpretations and generates diagrams using a constraint specification and
optimization. This prototype instead begins with finite tables, discovers
instances of a frozen invariant vocabulary and routes them to restricted native
carriers with proof rules and exact measurements. Its carrier library is still
authored. This is a different, bounded pipeline, not a claim to remove the need
for visual-language design. See the [Penrose SIGGRAPH 2020 paper page](https://penrose.cs.cmu.edu/siggraph20).

**Q54.** The pinned [Q54 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q54.md)
distinguishes its common refinement rules from three authored input adapters
and fixed visual conventions. This revision replaces those separate input
schemas with one finite signature language, discovers several structural
invariants before lowering, admits genuinely different geometric readings, and
adds universal native-law/exclusion records and spatial Pareto axes. The negative
sign-rail baseline demonstrates why a sound instance certificate alone does
not establish law absorption. The category transfer and quandle countercode
also prevent the stronger result from being overstated.

## 9. Reproduction and requirement accounting

Use Python 3.10+ from the extracted `q55r2` directory:

```bash
python3 freeze.py verify freeze.json
python3 -m unittest discover -v
python3 reproduce.py --results reproduced
python3 build_gallery.py reproduced reproduced-gallery.html
python3 transfer_artifacts/validate_expected.py
python3 transfer_06_artifacts/validate_results.py
```

For a fresh schema-conforming input:

```bash
python3 synth.py input.json new-result
python3 -I checker.py input.json new-result/bundle.json observations.json
```

`SCHEMA.md` supplies a complete runnable JSON example. The checker can be copied
alone with the raw input, bundle and observation JSON; neither synthesis nor
rendering is necessary for verification.

| Requested obligation | Delivered evidence / exact scope |
|---|---|
| One uniform input without theory tags | SCHEMA.md, strict parser, all fourteen inputs |
| Structural discovery | Complete enumerations and explicit obstructions within PROOFS.md's scope |
| Two genuinely distinct law-absorbing views for named controls | Specific matrix/fibre, Hasse/region, graph/panel and table/matching pairs for all ten unedited controls |
| Universal law/illegal-state ledger | Native grammar proofs, complete local partition, complete source-obligation accounting, executable countercodes |
| Independent unlabelled checker | checker.py; isolated runs and forged-certificate rejection evidence |
| Sequential and parallel quality | All task costs, eleven exact geometry metrics, restricted forced-crossing bounds |
| Explicit Pareto tradeoffs | Full vectors; diagnostic, task-feasible and qualifying fronts; no weighted scalar score |
| Ring, topology, graph, loop controls | Sections 3.1–3.4 and every per-input bundle |
| Relabelling invariance | Eight full relabelling/permutation trials on four controls, plus canonicalization proof |
| Single-table sensitivity | Literal circle incidence and loop operation edits; additional undirected diagonal edit |
| Blind post-freeze transfer | Two prospective subjects under one unchanged hash; category failure and quandle's bounded success retained |
| Honest authored vocabulary and related work | Frozen VOCABULARY.md, PROOFS.md, pinned references above |

The remaining boundary is mathematical capability, not an unfinished code path:
this fixed library has no qualifying native lowering for the partial/heterogeneous
category signature, and its quandle views do not enforce the defining quandle
axioms. New generic partial-operation carriers, heterogeneous composition
semantics or self-distributivity proof rules would change the disclosed vocabulary
and require a new prospective freeze. No claim that those capabilities are
already supplied is made.

The inspection gallery has no external assets. Its HTML structure, unique IDs,
embedded data and JavaScript syntax were checked, and SVGs were rasterized with
Inkscape for visual inspection. Automated browser interaction testing was
unavailable because the installed Chromium launcher had no executable browser
binary. The independent checker verifies the semantic JSON and its exact geometry.
The SVG renderings were inspected separately.
