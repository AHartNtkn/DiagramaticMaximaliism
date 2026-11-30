# Mathematical scope and proof obligations

This file states the propositions implemented by the finite synthesizer and
its separate checker. The proof-rule registry is finite and authored. Neither
executable calls an LLM, theorem service, GAP, a computer algebra package, or
the other executable. Runtime dependencies are the Python standard library.

## 1. Input, equality and termination

A signature gives finite nonempty sorts, finite relations and single-valued
partial operation tables. Names serve only as references. Sort equality,
element equality within a sort, equality of stored identifiers, and equality
of mathematical tables are distinct relations. No cross-sort equality is
inferred. Missing operation rows denote undefinedness; this is distinct from
any named element.

The parser/type checker rejects undeclared fields, repeated identifiers within
the relevant namespace, repeated relation tuples, repeated operation arguments,
unknown references, ill-typed expressions and empty sorts. The executable
canonicalizer admits at most 8 elements per sort and at most 250,000 sort/element
relabelling trials. It rejects a larger search rather than reporting a partial
canonical form. There is no polynomial-time claim. Arbitrary operation arity,
relation arity and finite signatures can make later exhaustive searches large.

Every implemented loop enumerates a finite product, finite powerset, finite
partition set, finite permutation set, or a finite graph traversal. Thus it
terminates mathematically on finite admissible inputs. Resource exhaustion is
not interpreted as a negative mathematical certificate.

## 2. Canonicalization and invariance

Let C(M) be the set of all integer table encodings obtained by permutations of
sorts and elements, followed by ordering relation/operation definitions by their
mathematical signatures and tables. Sorting sorts by size merely removes
permutations that cannot attain the lexicographic minimum. The normal form is
min C(M). A relabelling gives a bijection C(M) -> C(M'), hence the minimum is
identical. This establishes name independence of every deterministic structural
analysis and lowering that consumes that minimum.

Several bijections can attain the same minimum. Alpha-normalized task references
choose a minimum among those witnesses; identical symbol definitions are ordered
by first task reference. Task IDs and binder spellings are excluded. Thus changing
names and declaration/table order leaves normalized tasks and all task-indexed
quality data unchanged. This does not assert that every automorphism has a unique
intrinsic point name. A selected witness breaks symmetry for display labelling,
while preserving the same normalized mathematics and task references.

The checker does not trust a claimed normal form: it checks the supplied explicit
sort, element and symbol bijections against every raw table and task. Canonical
minimality is needed for generator invariance, not for soundness of a submitted
faithful diagram. A different correct isomorphism could support a sound diagram.

## 3. Complete structural analyses within the declared vocabulary

### 3.1 Congruences and products

For each sort, take its homogeneous operational reduct: all operations whose
input sorts and output sort are that sort. Enumerate every set partition once
as a restricted-growth sequence. For every operation and every tuple of quotient
classes, enumerate all original tuples of those classes. Accept the partition
exactly when all those tuples have the same definedness status and, when defined,
their outputs belong to one class. This is strong definedness-saturated congruence
compatibility. On total operations it is the ordinary congruence condition.
The quotient table is forced by the accepted partition, so it is sound and the
enumeration finds every congruence in the stated model.

For two accepted congruences alpha and beta, form

    x |-> ([x]_alpha, [x]_beta).

If that map is bijective onto the entire product of quotient sets, it is an
isomorphism for total operations: each coordinate preserves every operation,
and bijectivity gives the inverse. Conversely, the kernels of the two coordinate
projections of any nontrivial binary direct product are congruences, and their
paired map is bijective. Exhausting partition pairs therefore finds every binary
product decomposition of the homogeneous total reduct, up to the displayed
choice of quotient coordinates and interchange of factors.

This is not a factorization theorem for unrelated relation symbols, nor a claim
that every multi-sorted factorization has been found. For partial operations,
strong definedness saturation is stricter than the unrestricted componentwise
product definition. Only the explicitly tested strong model is certified.

### 3.2 Binary incidence, concepts and native order

For I subset P x O, define A'={U | every p in A satisfies I(p,U)} and
B'={p | every U in B satisfies I(p,U)}. Direct quantification proves A subset A'',
monotonicity of double derivation, and A''''=A''. Exhausting subsets A of P and
retaining A=A'' enumerates precisely the formal concepts (A,A'). Ordering by
extent inclusion gives all order pairs; a pair is a cover exactly when no third
extent lies strictly between. The computed closure lattice is complete: meets
are intersections of closed extents and joins are the closure of unions.

Define p <= q iff row(p) subset row(q). This is a preorder. Equal rows define an
equivalence relation; quotienting by it makes the order antisymmetric. Every
column extension is upward closed for this order, directly from its definition.
Each column is the upward closure of its minimal quotient classes because a
finite poset has a minimal predecessor in every nonempty downward search.
Hence the order-plus-generator encoding reconstructs every original incidence
bit, including repeated rows and repeated columns. It loses no point or column
identity: class_of records every original point and the generator matrix has a
separate address for every original column.

The family of distinct column extensions is a topology exactly when it has
empty/full sets and is closed under pairwise unions and intersections. On a
finite family, arbitrary unions reduce to finitely many distinct members;
induction reduces finite union/intersection closure to pairwise closure.
When this check passes, <= is the specialization convention in which opens are
upward closed. Task adherence(p,A) is equivalent to p belonging to cl(A): every
open neighborhood of p intersects A. When the family is not a topology, the
same formula remains an exact incidence query, and is not called topological
closure.

### 3.3 Graph cuts, success and exact obstructions

The graph detector requires a nonempty connected symmetric irreflexive binary
relation on one sort. BFS computes exact shortest distances. For each edge uv,
partition vertices by d(x,u)<d(x,v) versus the reverse inequality. A tie is a
negative certificate: in a Hamming cube, endpoints of an edge differ in exactly
one bit, and distances from any vertex to those endpoints differ by exactly 1.
An isometric cube embedding therefore cannot admit an equidistant vertex.

With no ties, deduplicate the unordered cuts, choose a canonical side for each,
and give a vertex one bit per cut. Verify every pair's Hamming distance against
its graph distance. Equality for every pair is itself a complete isometry
certificate, including injectivity and Hamming-1 adjacency.

Conversely, if an isometric cube embedding exists, the cut of an edge is exactly
the bit coordinate changed by that edge. Every nonconstant coordinate is changed
along a path in a connected graph, so every such coordinate occurs among the
edge cuts. Deduplication removes only duplicate presentations of the same
coordinate cut. Therefore these cuts must reproduce every graph distance. A
reported pair mismatch proves no isometric cube embedding exists. This is an
exact yes/no test for the declared connected graph class, not just a sufficient
heuristic. The certificate gives the actual distances and mismatching pair.

### 3.4 Latin cancellation, identity and translation closure

For a total binary table f on n elements, every row is bijective exactly when
its n outputs are pairwise distinct; similarly for columns. Two-sided units
are exactly those e satisfying f(e,x)=x=f(x,e) for every x. The detector checks
all n^3 associativity equations and supplies the lexicographically first failure
when one exists. All other registered laws are finite universally quantified
formulae evaluated directly from the table.

Put L_a(x)=f(a,x). For each a,b,x,

    (L_a composed with L_b)(x) = f(a,f(b,x)),
    L_(f(a,b))(x)              = f(f(a,b),x).

Thus equality of these maps for every a,b is exactly associativity; this proof
does not need cancellation. When rows are bijective, each L_a is a permutation,
and the display realizes the maps as permutation matchings. The composition
panes expose both the two-edge path and direct path for every triple. Their
endpoint equality is the associativity equation itself, not a plotted verdict.
No general 3-net Reidemeister theorem is claimed. A verified Latin instance has
the combinatorial incidence data of a Latin 3-net, but arbitrary row-permutation
codes need not have bijective columns and are not called 3-nets without that
external check.

## 4. Law absorption is universal over a syntactic type

Let K be a named carrier grammar, W_K(c) its input-independent wellformedness
predicate, D_K(c) its decoded finite structure, and P a scoped structural law.
An absorbed-law entry asserts

    for every c: W_K(c) implies P(D_K(c)).

W_K never calls a supplied input law checker. Faithfulness is a separate equation
D_K(c)=the selected input reduct. The checker first validates W_K and the native
mark binding, then checks faithfulness, then validates the proof-rule profile.
The following rule schemas prove those universal implications.

### 4.1 Unordered-argument address

A symmetric operation has exactly one free output parameter for {a,b}, addressed
by (min(a,b),max(a,b)). Reversing arguments computes the identical address, hence
identical value. An asymmetric pair of outputs has no code. Two displayed
mirror cells are derived copies of one parameter, not two independent outputs.
Associativity, identity, idempotence and cancellation are not consequences of
that address rule. For example, the symmetric table [[1,0],[0,0]] fails
associativity: (0*0)*1=0*1=0 while 0*(0*1)=0*0=1.

### 4.2 Dependent output fibre

Fix a partition B_0,...,B_(k-1). A quotient operation q accepts class indices.
For arguments a, the residual digit belongs to the finite index set of
B_(q(class(a))). Decoding selects the indicated member of that block. If two
argument tuples have equal class tuples, their output blocks are identical.
Their residual digits may differ but cannot cross the required block boundary.
Thus every such code preserves the selected congruence. An output in the wrong
class is syntactically unrepresentable. No arbitrary full output table is
retained as an escape hatch.

### 4.3 Coordinatewise product

A code gives a bijection A <-> B x C and one operation per factor. Decoding acts
separately in the two coordinates. Changing only a C-coordinate cannot affect
the B-output; the dual statement also holds. Consequently both projection
kernels are congruences, the paired projection is bijective, and the factor
independence predicate holds for every code. This does not enforce the internal
algebraic laws of either factor.

### 4.4 Deletion-permutation induction

Begin with the ordered list of n unused symbols. At step j choose a digit in
0..n-j-1 and remove exactly that indexed symbol. By induction the unused list
has n-j distinct symbols. Each selected symbol is absent thereafter. After n
steps each symbol has been selected exactly once. Every row is a permutation,
so f(a,b)=f(a,c) implies b=c. No code can repeat a value within one row.

Columns remain independent across rows: choosing the identity permutation in
every row gives f(a,b)=b, which fails column cancellation for n>1. Choosing the
same nonidentity cyclic permutation in every row gives f(a,b)=sigma(b); then
f(f(a,b),c)=sigma(c) and f(a,f(b,c))=sigma^2(c), which differ. These are valid
carrier configurations and explicit admitted illegal states for stronger laws.

### 4.5 Strict-height paths and finite-set inclusion

In the path carrier every edge strictly increases an integer height. A nonempty
cycle would imply h(c)<h(c), impossible. Reflexive transitive reachability is
reflexive by the empty path, transitive by concatenation, and antisymmetric by
acyclicity. Claims refer to class IDs; two original point IDs can still denote
points in the same row-equivalence class.

In the region carrier every class has a distinct finite site subset. Inclusion
is reflexive, transitive and antisymmetric on these subsets; distinctness transfers
antisymmetry to class IDs. Geometric square unions preserve exactly the site
subset order: distinct site centers are separated; for a proper subset, squares
at its sites have smaller halfwidth. An omitted site has a center absent from
the other union, proving the converse. The native region grammar itself restricts the site count to at most 8,
independently of the source input. Thus every mask has at most eight sites and
squares at different sites have disjoint interiors at spacing 40.

For either carrier, R(p,U) means there exists a generator g<=class(p).
If class(p)<=class(q), transitivity implies g<=class(q), hence R(q,U). Thus
upward closure is also absorbed. It does not force the supplied family of
columns to be all opens or a topology: all generator sets may be empty, omitting
the full set. It also does not force the native class order to equal the
row-inclusion order of an arbitrary generated incidence; that equation is an
external fidelity check on the supplied instance.

### 4.6 Undirected pairs and Hamming-one edges

A simple graph code consists of two-element subsets. Membership is invariant
under exchange and no singleton is a two-element subset, giving symmetry and
irreflexivity. Arbitrary edge subsets can disconnect the graph or form triangles.

Distinct equal-length bit rows define edges at Hamming distance 1. Distance is
symmetric, a row has self-distance 0, and changing one bit reverses bit-sum parity.
Thus the decoded graph is simple and bipartite, with a single consistent bit
value per vertex and coordinate. This alone does not imply graph/Hamming
isometry: an arbitrary induced cube subset can be disconnected. If n=2^d and
all rows are distinct, all bit strings occur. Flip the differing bits one at a
time to obtain a path of Hamming length; every edge changes one bit so no
shorter path can exist. Full-cube connectedness and isometry are then absorbed.

### 4.7 Mirrored positive distances

One positive integer is stored per unordered pair, and diagonal zero is fixed.
The decoded distance table is symmetric and separates distinct vertices; its
value-1 adjacency is symmetric and irreflexive. Triangle inequalities are not
enforced: values 1,1,3 on three distinct points give a counterexample. Nor is
shortest-path equality enforced by mere mirroring. The standalone checker must
compute graph distances and validate that equality for an actual emitted view.

### 4.8 Negative baselines

An unrestricted table, unrestricted Boolean matrix and arbitrary Boolean rail
have zero entries in the absorbed-law profile. Their values can be bound
faithfully to a supplied instance, but that says nothing about every other
permitted configuration. Typed functionality alone is not counted as a
discovered structural law. Qualification is exactly nonempty structural
absorption, so a sign rail can never count toward the required two views.

## 5. Illegal-state ledger semantics

For every carrier the law registry has explicit scopes: operation index,
relation index, chosen partition/factor, or displayed native class order.
The absorbed and external lists partition that registry; a failed external
property is reported false, not silently discarded. Excluded entries are exactly
the negations of proved absorbed properties and name the same proof rule.

An admitted entry supplies a complete alternative wellformed code of the same
carrier with the same declared dimensions/signature and fixed partition/factor
skeleton, plus the named law that is false after decoding. The checker validates
that code and recomputes the false predicate. These finite witnesses prove
representability of the exhibited illegal classes. They are not the proof of
universal absorption. Failure to find a counterexample does not promote an
external law into an absorbed one. The finite symbolic/type proof schemas above
are the trusted mathematical kernel, separately implemented in the checker.
An additional input-obligation registry accounts for every discovered source
claim across every competing view. Its classifications bind the exact retained
operation/relation index or selected decomposition to a native proof, otherwise
marking external checking or omitted scope. Catalogue completeness and validity
of the supplied structural records remain external checks. This is proof-carrying
finite code, not a proof assistant formalization of the
Python implementation or a claim of a tiny independently verified compiler.

## 6. Geometry, readings and objective comparison

The scene has exact semantic site keys, edge endpoints, integer coordinates,
finite rectangle unions and an exact partition into semantic panes. The checker
rejects extra decorative sites, panes and regions. It checks that every free
parameter is faithfully realized and that every derived replica agrees with its
single native source. SVG labels, colors and explanatory prose are irrelevant
to certificate validity; the checker reads JSON only.

The geometry-backed task reader uses cells, coordinate sites, edge incidence and
region membership. Structural region memberships must match their prescribed
typed site sets, so relocating unrelated cells into a region is invalid even
when a submitted geometric-members list was recomputed. The reader never replaces a missing displayed operation by consulting
the raw table. Expression induction proves task soundness: primitive scene reads
equal the input primitive by the carrier/fidelity checks; each expression
constructor applies the same Boolean, equality, quantifier, operation or graph
semantics to equal child results. Undefined values propagate by the declared
rules. Eager traversal adds exactly the declared primitive charges. All free
assignments and quantified assignments are enumerated; no unreported shortcut
or cache reduces a charge.

Costs are a declared probe model, not inferred human reaction times. The eleven
spatial metrics are exact functions of emitted geometry, not empirical cognitive
scores. Site reflection/translation matches ignore labels but retain role and
cell value, and do not establish whole-diagram semantic automorphisms. A straight
edge crossing is proper only when four distinct endpoints meet transversely in
both segment interiors. A nonincident node on an edge is separately counted.
Coinciding centers are a third separate defect.

Rectangle-union inclusion is computed from exact intersection area. Each union
is finite, closed and equals the closure of its interior; an omitted boundary
point would therefore imply omitted interior points nearby. With disjoint tile
interiors, equality of intersection and smaller area is equivalent to set
inclusion. Convexity is equality of union area and convex-hull area; compactness
is their exact rational ratio. Empty regions contribute zero. For crossing-free
reachability, remove every edge with a proper crossing or nonincident node hit,
then count unordered reachable vertex pairs in the remaining undirected graph.

For a simple_graph scene all vertices lie on a strictly convex parabola chain.
Two disjoint chords cross exactly when their endpoint positions alternate.
Exhausting vertex orders gives the exact minimum within that prescribed convex
placement class. It is not the unrestricted planar crossing number: a graph
can be planar while every convex straight-line placement has a crossing.
For order_hasse, enumerate assignments of class IDs among the existing geometric
slots in each equal-height level. This gives an exact minimum within that fixed
level/slot class, independently of the particular drawn assignment. The four-point
circle has two nodes on each level and all four cross-level edges, so its
proper-crossing minimum is one. Other templates report zero as a valid general
lower bound and do not label it an exact template minimum.

A quality vector lists every direction: smaller loss, unsupported count, total
and worst probes and incidental defects; larger the declared spatial exposures.
A dominates B in the Pareto sense iff every cost is <=, every benefit is >=,
and at least one inequality is strict. All-strict dominance additionally requires
strict inequality on every axis. The implementation publishes both relations,
as well as a sequential-only front and a joint front. It neither sums unrelated
units nor invents scalar weights. Incomparability is a reported result. Separate fronts restrict candidates to
those that answer the selected task, and then to those that also qualify
structurally. Unsupported zero-probe lower bounds remain diagnostic only.

## 7. Exact end-to-end guarantee and boundaries

For every successfully parsed input within the canonicalization cap, discovery
is exhaustive for: the stated homogeneous congruences and binary products; all
formal concepts and row-preorder quotients of binary incidences; exact partial
cube recognition on eligible graphs; and the declared total binary operation
laws. Every generated view is independently checked for its stated focus, ledger
and quality. Original distinctions outside that focus are counted as lost.

At least two distinct law-absorbing carrier families are required and tested for
each of the ten named mathematical controls in the request. A single edit can
remove an invariant and its associated route; the deliberately corrupted loop
is such a diagnostic and is not falsely forced through a Latin carrier. The
implementation does not promise two views for every arbitrary finite signature.
It does not synthesize new law schemas, invent universal geometry, solve arbitrary
mathematics, or infer unregistered domain axioms. It has no automorphism-group,
token-net-region, unrestricted planarity, minimal multi-factor decomposition,
Reidemeister-theorem or perceptual-performance detector. A designer seeking one
of those capabilities must add a disclosed generic detector, native type/lowering,
proof rule and independent checker implementation before freezing a new version.

The post-freeze trial tests reuse of this exact authored vocabulary on a separately
chosen finite theory. Content hashes certify unchanged bytes after the recorded
selection boundary. They do not cryptographically prove a human/agent's private
prior knowledge. The selection record discloses the independence procedure and
excluded development families so the evidential claim remains auditable.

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
