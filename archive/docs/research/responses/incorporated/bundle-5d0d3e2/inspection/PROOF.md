# General action and native-readback proof

## Premises and exact claim

The native family is the one in the frozen public `NATIVE.md` and the copied validating constructor `Graph.from_record`: a finite simple undirected graph `G=(V,E)` with `V={0,...,n-1}`, `n>=3`, and every vertex incident to an edge. The parser treats an edge as an unordered pair, forbids duplicate pairs, and accepts exactly this family. No geometry, passage cost, orientation, source identity or private attribute is part of the native record.

The action criterion is supplied by the actual first response: a closed native walk traverses every native edge exactly once; a vertex may be revisited; decline is acceptable exactly when no such walk exists. The criterion is not inferred from the old pixels. This proof makes no claim about a different inspection criterion.

Write `R(u,v)` when a finite native walk joins `u` to `v`, allowing the zero-length witness for `u=v`. The revised equivalence classes are the classes of `R`. For every eligible graph:

**A usable round exists if and only if `R` has one class and every native degree is even.**

`round_view.py` implements this decision, constructs a complete round on the positive branch, and supplies a direct obstruction witness on the negative branch. The claims below concern successful execution with sufficient finite resources; exhaustion is never a mathematical decline.

## Necessity

Let `v_0,e_1,v_1,...,e_m,v_m` be an accepted round, with `v_m=v_0` and each native edge used once.

Every native vertex has an incident edge. Because the round uses every edge, each vertex appears among its endpoints. Any two listed vertices are joined by a contiguous portion of the round, reversing direction if needed. Thus all native vertices belong to one reachability class.

At a fixed vertex `v`, pair each arrival with the next departure in the cyclic order of the round. Closure makes that pairing valid at the selected start as well. Each used edge incident to `v` contributes exactly one arrival or departure, and the round uses every incident edge once. Therefore `d_v` equals twice the number of such pairs and is even. This reasoning permits any number of repeated visits to `v`; it forbids only reusing an edge.

If a graph has a vertex of odd degree, the complete incidence list of that vertex is therefore an impossibility witness. If its vertices admit a partition `L,R` with no crossing edge and with an edge on each side, induction on walk length shows every walk remains on its initial side. Such a walk cannot traverse both named edges. This is a second direct impossibility witness. The respondent supplied this cut argument for its concrete contrast before this repair; the general application here extends that already supplied relation.

## Sufficiency and construction

Assume a finite connected graph with every degree even. Start at any selected vertex `s` and successively take an unused incident edge, marking each chosen edge used. Stop when the current endpoint has no unused incident edge. A finite graph ensures the process stops.

It can stop only at `s`. To see this, suppose its endpoint is a different vertex `x`. Along the trail, every previous arrival at `x` is paired with a departure, while the final arrival is unpaired. The trail therefore used an odd number of edges incident to `x`. Since the original degree at `x` is even, at least one incident edge would still be unused, contradicting the stopping condition. The same argument does not force an unused edge at `s`, because the initial departure is paired with the final arrival there. The constructed trail is closed.

Remove the used edges from the available set. Each vertex loses an even number of incidences, so all residual degrees are even. If no edges remain, the current closed trail is the required round.

If an edge remains, some vertex of the current closed walk is incident to an unused edge. For a proof, choose a path in the original connected graph from a current-walk vertex to an endpoint of an unused edge. If that path has a first unused edge, its preceding edges are used, so its first endpoint is already a vertex of the current walk. If the path has no unused edge, its final vertex is already on the current walk and is incident to the chosen unused edge. In either case a suitable attachment vertex exists.

Start another maximal unused-edge trail at that attachment vertex. The same parity argument, now applied to the even residual degrees, makes it closed. Insert its full vertex sequence at the attachment visit in the previous closed walk. The result is closed and uses each selected edge once. It adds at least one edge. Since the original edge set is finite, repeating this procedure eventually uses every edge exactly once.

This proves sufficiency for every eligible input, including vertices of degree greater than two and rounds with repeated vertex visits. No fixed graph size, number of cycles, or shape assumption enters the argument.

### Why the delivered stack performs this construction

The stack initially follows a maximal unused-edge trail from the selected start. Every selected edge is marked in one global Boolean array before its opposite endpoint is pushed; neither endpoint can subsequently select it again. Each vertex has a cursor through its local edge list, so an exhausted stack entry has no unused incident edge.

The first maximal trail closes at the start by the parity argument above. Popping exhausted entries records that trail backwards. If, while popping back through its vertices, the stack reaches a vertex with unused incident edges, the next push sequence follows a maximal trail in the residual even graph. That trail closes at the same vertex. Its reverse pop sequence is placed between the preceding and following reverse portions at that vertex. Reversing the final pop list therefore inserts exactly that closed trail at the corresponding visit. This is the cycle-splicing construction just proved, with the stack storing visits until their remaining incident edges are exhausted.

Every chosen edge causes exactly one push. Every stack entry is popped once. Connectedness guarantees that exhausting all visited vertices also exhausts all native edges: if an unused edge remained, the attachment argument would exhibit a visited vertex with an unused incident edge, contradicting that its last stack entry was exhausted before it was popped. The final reversed list has `m+1` vertices and the exact closed, one-use traversal established by the splicing argument.

The edge-order control changes only which available incident edge is selected. The proof uses no special edge order. The start is any native vertex; every eligible vertex is incident to an edge. Hence both edge orders and every accepted start are covered.

## Independent witness checking

`check_certificate` does not call the constructor. It first validates the exact native record, the current graph identity, the report field set, the analysis, and the action syntax.

For a round, it canonicalizes every consecutive pair in the complete action and counts those pairs. Equality with the multiset assigning multiplicity one to each native edge establishes every edge once and no other traversal. The independent public action-syntax check establishes adjacency and closure. It separately computes the step-to-edge references and compares every field with the supplied trace. The selected start must agree. This check does not depend on the route having been produced by the stack algorithm.

For an odd-degree witness, it selects the complete native incidence list at the named vertex and checks exact agreement and odd length. For a cut, it checks nonempty, disjoint, duplicate-free vertex lists whose union is `V`; checks every native edge for absence of a crossing; and checks the two edge references for membership on their named sides. These are precisely the premises of the impossibility arguments above. A syntactically valid decline with a forged witness is rejected.

The analysis record is recomputed from the native edge relation. Its check uses exact serialized JSON equality so Boolean values cannot stand in for degree or step integers through Python's `True == 1` behavior. Native vertices already use the public constructor's strict integer predicate. The certificate checker validates mathematical action evidence, not the historical origin of a supplied report or the particular scan order used to obtain it.

`judge` extends the same criterion to arbitrary complete actions. For a syntactically valid round, its exact multiplicities are the acceptance test. For decline, the proved necessity and sufficiency theorem makes the connectivity/parity decision exact. Thus this control can evaluate a respondent's independent round without asking it to copy the constructor's route.

## Native inventory and readback

The public specification, read before the initial revised SVG was generated, supplies the written native inventory: integer vertex labels; unordered edge membership; adjacency, incidence, degree and finite walk relations; canonical serialization; installation; and every elementary native query. `002-SEMANTIC-DECISIONS.json` records the designer's refinement before implementation. The complete graphical denotations below are fixed by the delivered code and grammar; their documentation is not claimed to precede the supplied starting sketch.

There are three ordered roles absent from the undirected edge relation: the canonical ordinal used to name a stored edge, the ordered visits of a proposed walk, and the reader's selected prefix. They are not identified with one another. An edge's endpoints are unordered; traversal `from` and `to` are ordered. Distinct step records may denote visits to the same native vertex. In a valid delivered plan they never denote reuse of the same native edge.

`analyse` builds two incidence references for each stored edge, one at each endpoint. Hence the local list length equals native degree. The breadth-first search adds a vertex only along an incident edge, so every returned member is reachable from its seed. Conversely, along any path from that seed, induction on path length shows each next vertex is added before the search is exhausted. Thus each produced class is exactly a reachability class. Starting the next search at the least unvisited label gives the declared class order. Parity is the remainder of the exact degree modulo two.

The passage ledger enumerates the canonical edge tuple directly; therefore ledger row `e_i {v_u,v_v}` denotes exactly the native pair at index `i`. The traversal table enumerates the certified steps; each source, edge and destination agrees with the complete action. The prefix status compares the edge's unique step index with the selected prefix length. Vertex focus tests equality of a native label or incidence of that label to the row's edge. No geometric coincidence is used in those definitions.

Pagination restricts each table to a stated contiguous index interval. The intervals of all valid pages partition that table's full index set. Consequently every row is available through a finite sequence of supplied controls, and no omitted row is converted into a negative native assertion. The selected-step header is computed from the full certified trace regardless of pages. The decision and obstruction also use the complete native graph.

The SVG writes the same numbers and pairs into visible text and exact data attributes. Its native-record metadata carries the complete exact snapshot and is explicitly included in Q_revised. The PNG exporter renders that SVG and strips ancillary nonimage metadata. The SVG remains the exact semantic source if raster resolution is insufficient for a chosen scale. Actual exported PNGs are visually inspected; this observation supports those inspected exports, not a theorem that arbitrary unbounded labels are readable at a fixed physical display size.

## Full Q_old failure and the all-access boundary

Let `D(G)=(n,d_0,...,d_(n-1))`. The public old implementation has the following factorization for every eligible graph and every fixed request/control tuple `q`:

`old_output(G,q) = F(D(G),q)`.

Each summary, vertex reading, histogram, unbounded degree-count parameter, finite sum list including repetitions, and degree comparison is defined from `D(G)` alone. Every validation error depends on syntax, parameter types and the common vertex range, not native adjacency. Standard help text is fixed program text. Both layout orders, both layouts, four scales and every focus choice are computed only from `n`, degrees and those controls. All circle identifiers are vertex labels; ticks denote incidence-count units with no individual passage reference; title and description are fixed; visible labels and annotations are determined by the same data. The fixed PNG export receives the same SVG, removes ancillary metadata, and therefore has the same output under the same renderer environment. Caller-selected destinations, filenames and execution times are not additional native old readings.

The actual response's two graphs both satisfy `D(G)=(8,2,2,2,2,2,2,2,2)`. It follows that every allowed old query has identical complete old output, not merely the recorded finite examples. For any finite adaptive strategy using only those outputs and fixed auxiliary choices, induction on the transcript length gives identical transcripts: equal prior transcripts select the same next query, and the factorization gives equal next answers. Conditioning on the same random seed gives the same statement for a randomized strategy. This is a grammar-wide argument, including the old visible identifiers and metadata.

The response supplies a concrete accepted round on its A input and a cut proof showing that only decline can be acceptable on its B input. Hence no action choice that factors solely through Q_old evidence can be guaranteed acceptable for both. The response already supplied this general factorization argument and its concrete comparison; this document confirms its premises against the public code rather than claiming the contrast as the designer's discovery.

This is not all-access equivalence. The full native records, their edges, source bytes and native metadata differ; the separate native queries can distinguish them. The respondent actually used that access to resolve them before this repair. The revised ledger makes endpoint, reachability, parity and traversal comparisons delivered controls, but it does not create previously inaccessible native facts. A direct symbolic procedure or ordinary endpoint depiction with the same theorem can support the same decision.

## Executable checks and their scope

`verify_round_view.py` independently searches all edge-once trails from vertex 0 for every eligible labeled graph with `n=3,4,5`. This finite search does not use the connectivity/parity theorem to decide existence. For every such graph it checks every start and both constructor orders against that independent result and validates the returned action and certificate. Separate implementation checks exercise even disconnected inputs, repeated vertex visits, odd-degree obstruction, partial pages, focus, prefix controls and forged certificates. The test emits exact counts and times.

These tests resolve finite implementation risks. The preceding proof supplies the all-eligible-family claim. Neither test enumeration nor the supplied A/B pair establishes unrestricted purpose identification, superiority over direct reasoning, or a probability of successful future human use.
