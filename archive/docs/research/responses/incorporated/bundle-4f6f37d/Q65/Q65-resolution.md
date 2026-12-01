# Q65 — Manipulable proof-net correctness, cut elimination, and sharing geometry

**Question:** Q65-request-01. **Project context:** commit `b228ca4` of `AHartNtkn/DiagramaticMaximaliism`. **Resolution:** exact mathematical contracts, complete certificate synthesis and independent replay, and an offline interactive inspector for the three specified executable classes. Section 10 records the frozen holdout and the completion checks.

## 1. Results and necessary corrections

The delivered engine decides Danos–Regnier correctness for every well-formed finite unit-free MLL input that completes within host resources. It returns a canonical minimum switching obstruction for an incorrect structure, or a complete cut-elimination trace whose every state is independently checked. The sharing engine implements typed graph beta and copy operations, with exact binder references, and verifies the corresponding unfolded tree action. The rewrite engine extracts complete word and first-order term critical-peak catalogues, checks strict termination weights, and supplies joins or exact nonjoinability evidence. Directed path and ordered tree-port splices realize those rewrite relations. The inspector synchronizes those certified states with their graph, tree, witness, and diamond views. [Definitions and proofs](PROOFS.md) · [Exact formats](SCHEMA.md) · [Complete replay](run_all.py)

Three qualifications are mathematically necessary.

First, termination and ordinary critical-pair joinability do not yield a confluence decision procedure for arbitrary port-graph rewriting. In the general injective DPO setting, confluence remains undecidable for finite terminating systems. Strong joinability must preserve the tracked identities of persistent vertices; ordinary endpoint isomorphism can lose the distinctions a surrounding graph needs. Section 7 gives an executable counterexample and identifies the precise implemented graph fragments. This settles the unrestricted demand by an obstruction, rather than treating it as an unimplemented feature. [Plump 2010, Theorem 1, Definition 6 and Theorem 2](https://eprints.whiterose.ac.uk/195071/1/Plump.ECEASST.10.pdf) · [General-graph boundary proof](PROOFS.md)

Second, the constant-call spatial claim applies to a prepared, source-bound witness and Q58's declared ideal primitives. It does not make synthesis, certificate checking, geometry generation, or unrestricted human inspection constant-time. A raw crossing or an attractive layout carries no DR verdict. Section 8 proves the exact segment constructions. [Q58 resolution, §1.1](context/Q58-resolution.md) · [Spatial proof](PROOFS.md)

Third, equal unfolded normal forms do not identify stored sharing graphs or reduction histories. The implementation preserves and tests all three distinct relations: literal stored incidence, typed graph isomorphism, and equality of unfolded de Bruijn terms. [Sharing proofs](PROOFS.md) · [Comparison schema](SCHEMA.md)

## 2. Unified mathematical interface

For each world fix an admitted state set C, a stated equality ≡, a one-step relation indexed by rule and address, and an observation map. A checked step records its exact source, rule, address and target. A history is a composable finite list of steps. A joining 2-cell records two histories with a common source and equal final values under the declared equality. It does not assert that the histories are the same list or that every pair of histories with those endpoints is identified.

| World | State data | Observation or equality |
|---|---|---|
| MLL | Formula IDs, ordered premise references, atomic axiom pairs, cut pairs, ordered conclusions | A switching chooses one premise per par. Equality for a recorded step is literal incidence under the specified fresh-ID policy. Boundary preservation is equality of ordered formula types. |
| Sharing | Rooted, typed acyclic child references and variable-to-lambda references | U(G) has one syntax node per structural root path. Graph isomorphism is a bijection preserving root, tags, types, numbered ports and binder targets. U equality forgets which paths ended at the same stored ID. |
| Rewriting | Word or ranked first-order term; the rule ID and match address label a step | Words compare by code-point sequence; terms compare by labels and numbered child paths. Path/tree-port equality is boundary- and port-preserving isomorphism. |

The exact equalities, step relations and replay proofs are in [PROOFS.md, §§1–5](PROOFS.md). The following are different user actions, with different invariants:

| Gesture | Changed data | Invariant |
|---|---|---|
| Drag or layout selection | Coordinates and edge routes | All semantic IDs, references, selected steps and switchings |
| Par toggle | One active premise removed and the other added | The unswitched MLL input, formulas, axioms, cuts and boundary |
| Next cut step | Formula/link incidence | Ordered boundary types and DR correctness |
| Next copy step | One selected port and its freshly cloned descendant IDs | U(G), typing and binding |
| Next beta step | The selected stored application and its incoming uses | Typing; U(G) changes by the specified simultaneous tree beta step |
| Next fork step | The two displayed rewrite prefixes | Common initial source and the validity of every displayed leg |

The HTML controls play the certified actions. Arbitrary graph editing and arbitrary redex selection are not asserted features. For sharing, new supported action sequences are supplied as JSON and synthesized by the engine. MLL synthesis selects the least cut ID automatically; rewrite synthesis extracts the complete critical-peak catalogue. The state-agreement harness checks the exact semantic view selected by each exercised control; the DOM harness executes the actual embedded handlers and reads the emitted SVG incidences. [Viewer](viewer.js) · [Inspector](inspector.js) · [Event and geometry tests](dom_agreement.js)

## 3. Presentation-relative law-absorption ledger

Use Q56's tiers A, L, E, U: ambient absorption, enforcement by declared local rewrites, enforcement by an external evaluator, and unsupported operation. The substrate here has admitted typed incidence, reference equality, numbered ports and graph patching. Serialized JSON is the raw import format; admission is checked separately. The display substrate additionally has Q58's fixed-selector closed-segment predicates. No verdict lookup, arbitrary graph traversal, unfolding equality or full normalizer is silently declared a native geometric primitive. [Q56](context/Q56.md) · [Vocabulary](VOCABULARY.md)

| Law or task | Tier in the declared substrate | Exact reason and remaining work |
|---|---|---|
| One axiom partner per admitted atomic leaf | A | Axiom incidence is a perfect matching in C. Importing arbitrary JSON still requires checking pairing and dual atomic labels. |
| A drawn crossing does not join wires | A | Semantic incidence is the endpoint-ID relation. Coordinate intersection changes no reference. |
| Commutation of independent graph patches at their endpoints | A | Updates have disjoint deleted data and do not change each other's required or modified incidences; residual updates commute, up to fresh-ID renaming. |
| Identification of two stored cut schedules | Not an A law of histories | Their step lists remain distinct. A checked interchange square relates their effects; it does not erase either list. |
| Axiom and tensor/par cut reduction | L | The two declared patch schemas implement the reduction. Their correctness is proved and independently replayed. |
| Universal DR correctness | E | All switching predicates must hold. Local link incidence alone admits incorrect structures. |
| Minimum obstruction and binding its displayed edges to the source | E | Minimum search, exact edge identities, switching activity and display correspondence require evaluation. |
| Renaming printed bound variable names | A | A variable denotes its binder through its lambda reference. No stored field depends on the printed bound name. Scope checking of raw references remains an import obligation. |
| Beta and copy/unsharing | L | A redex determines a patch and clone map. Selecting one redex does not bound the amount of cloning or the number of tree positions affected. |
| Equality of unfoldings, normal forms or graph isomorphism on imported records | E | The checker separately calculates these predicates; none is inferred from the drawing's shape. |
| Contextual application of a word/term rule | L | The match and substitution determine a replacement at a specified interval or child path. |
| Complete critical-pair extraction, strict termination and confluence | E | The global claims require the entire overlap catalogue and checked weight/trace evidence. |
| Connectivity of the prepared cycle pane; zero crossings in the prepared separation pane | A in the declared spatial interface | One exact native call suffices after the E-tier source/display obligations. |
| A complete confluence decider for arbitrary terminating DPO systems | U | The unrestricted task is undecidable. The path/tree fragment has a separate proved implementation. |

These rows classify specific packages under specific interfaces. They do not classify a law by whether its syntax looks graphical. In particular, upgrading the interface with a global normalizer would change the ledger and would require charging that preparation or oracle. The patch-commutation, binding and spatial statements are proved in [PROOFS.md](PROOFS.md); their resource charges are in §9.

## 4. MLL: correctness, minimum defects and elimination

### 4.1 Exact admitted inputs

The input is unit-free MLL without MIX, with atomic axioms. Every formula ID is used exactly once as a child, cut endpoint or external root. Every atom has exactly one dual axiom partner. Child references form a finite forest. Each tensor and par has ordered left/right references; each cut joins ordered-dual types. Axiom, cut and premise edges have distinct identities even when two edges have the same endpoint pair. Malformed input is rejected before a positive or negative DR verdict is meaningful. [SCHEMA.md](SCHEMA.md)

For each of the exactly 2^p choices at p pars, retain both tensor premises, the selected par premise, and every axiom/cut edge. Regard this as an undirected multigraph. The no-MIX DR criterion requires every such graph to be connected and acyclic. The checker reconstructs all edges from the formula ports; it does not trust a certificate-supplied graph. [Hughes and van Glabbeek, §3](https://kilby.stanford.edu/~rvg/pub/mall.pdf) · [Independent verifier](checker_parts/mll.py)

### 4.2 Meaning and proof of minimum

The canonical priority is **cycle first**. If any switching has a cycle, return a globally shortest simple cycle across all switchings. For each active edge e=uv, remove e and find a shortest path from v to u. Appending e gives a simple cycle, including a two-edge parallel cycle. Removing any edge of a globally shortest cycle supplies a candidate no longer than that cycle, proving minimum length. Canonical ties use switching order, edge ID and lexicographic shortest-path order.

If no switching has a cycle, choose a globally minimum-cardinality nonempty proper side A with no boundary edge. Such a side is a union of connected classes. A smallest class is no larger than any nonempty union, so minimizing class size across disconnected switchings suffices. The checker independently derives the same minimum and canonical tie. The certificate specifies a complete switching and exact vertex/edge IDs. These are minimum-size claims, not merely inclusion-minimality. [PROOFS.md, §2](PROOFS.md) · [MLL tests](tests/test_mll.py)

For a switching with n vertices, m edges and c connected classes, its cycle rank is m−n+c. Thus when m=n−1, a disconnected switching also has a cycle. A purely disconnected acyclic example and a connected cyclic example require different balances. The examples distinguish those cases; the subtle example has one tree switching and one switching with both defects. [Derivation and examples](notes/mll.md)

### 4.3 Cut elimination

An atomic cut contracts a cut/axiom path: delete the atomic cut, one incident axiom and the two deleted formula IDs, then transfer the axiom mate's former use to the surviving dual endpoint. A principal cut deletes its tensor/par roots and replaces their cut by two cuts joining corresponding child types. The checker independently derives the exact successor, checks fresh cut IDs, and compares ordered boundary types.

The local proofs show that each switched reduct is a tree whenever the source is correct. The verifier additionally enumerates every switching after every step, so a false preservation claim cannot bypass concrete replay. Each step deletes exactly two formula IDs. Hence repeated reduction cannot be infinite; a remaining cut would have one of the two available schemas, so the produced terminal state is cut-free. Independent cuts commute under the explicitly stated noninterference condition, while their recorded schedules remain distinct. [PROOFS.md, §3](PROOFS.md)

### 4.4 Layout distinction

The training input `mll_nonplanar` has 34 formula vertices and eight pars. All 256 switchings are trees. Its unswitched graph nevertheless has a K₃,₃ minor: three positive tensor row subtrees and three negative par column subtrees are six disjoint connected vertex sets, with one axiom edge for each row/column pair. Deleting their connecting trunks and contracting each subtree yields K₃,₃. The bipartite planar bound m≤2n−4 fails at n=6,m=9. Each switching is connected because every negative par path reaches a leaf and its axiom reaches the positive tree, and it has exactly 33 edges. This proves the distinction independently of the chosen screen layout. [Construction and test](notes/mll.md) · [Minor and switching verification](tests/test_mll.py)

The inspector supplies a forest layout of the selected switching, a circular projection, and marked edge strips whose endpoint IDs specify gluing. A separate cut-free example has a plane drawing and a crossed drawing obtained by changing boundary order. An intersection in the latter drawing does not change incidence or DR correctness. [Layout analysis](notes/mll.md)

## 5. Binding, beta and persistent sharing distinctions

### 5.1 Binding and unfolding

A variable record points to a lambda ID. Every structural root-to-variable path must pass through that lambda. This all-path condition is stronger than finding one acceptable path. A variable ID may be reached at different binder depths, so the implementation computes its de Bruijn index for each unfolded path, not once per stored variable. The root is closed; a subgraph can reference a lambda dominating it from the ambient graph. [Binding proof](PROOFS.md) · [Scope and depth tests](tests/test_sharing.py)

U(G) creates one syntax node per structural root path. Two paths ending at the same ID unfold to separate syntax nodes. Equality of U values is precisely alpha-equivalence for the unfolded closed terms with the fixed typed signature; it is not graph isomorphism. Incoming structural port multiplicity is the explicit reuse relation. The inspector marks multiplicities greater than one at the referenced ID and numbers the consumer ports. There is no separate undocumented fan-node calculus.

### 5.2 Real graph operations and their tree laws

For copy, select one parent port whose target ID has at least two incoming structural ports, then clone that target and all descendants with one fresh ID per source ID. Internal references retain their original equality pattern. A copied variable points to the copied lambda if its binder is cloned, and to its original ambient lambda otherwise. Retarget exactly the chosen stored port. Projecting each clone back to its source preserves every structural path and binder reference, so

\[
U(\operatorname{copy}_{(v,i)}G)=U(G).
\]

This operation can copy a whole descendant DAG; it does not necessarily remove all reuse within that DAG. The exact clone domain, fresh-ID map, surviving records and port transfer are certified. [Copy proof](PROOFS.md)

For beta at application r whose function is lambda b, clone b's body except variables bound by b. Replace those variables with references to r's argument. Redirect every structural use of r, or replace the root reference when r is the root. Let P_G(r) be all root paths ending at r. No two paths in P_G(r) can be in a proper-prefix relation, since that would give a positive child path from r to itself. They therefore denote pairwise disjoint tree redexes, and

\[
U(\operatorname{beta}_rG)
=\operatorname{parallelBeta}_{P_G(r)}(U(G)).
\]

This equals exactly |P_G(r)| ordinary beta steps in any order. Scope dominance and the clone map establish capture avoidance, including when the argument's descendants and the body's descendants intersect. The checker also calculates substitution directly on de Bruijn trees, including lifting only indices free relative to the argument. [Beta proof](PROOFS.md) · [Independent sharing verifier](checker_parts/sharing.py)

### 5.3 Equal terms, different graph proofs

Let I=λx.x, a:o, and let p be a constructor with ordered argument types [o,o] and result type o. The initial graph for `sharing-shared` has five stored IDs; both p ports target the same application I a. `sharing-copied` has six IDs; its ports target distinct applications with the same I and a references. Both unfold to p(I a,I a), and both traces finish at p(a,a). Different cardinalities prohibit a graph isomorphism. The first trace contracts two tree sites in one graph action; the second uses two graph actions. [Checked comparison](reports/final/evidence.json)

The `sharing-copy-beta` trace begins at the same five-ID graph, copies one use, and reduces both applications. Its final graph has three IDs, with two distinct constant records at p's ports. Direct beta finishes with two IDs and one constant record used twice. Thus even normal sharing graphs can differ while their normal trees agree. The comparison checker requires equal typed constructor signatures and two certified beta-normal endpoints before evaluating a normal-form equality claim. [Comparison checker](checker_parts/main.py) · [Unfinished-trace and signature rejection tests](tests/test_integration.py)

## 6. Rewriting: complete peaks, real diamonds and shortest failures

### 6.1 Termination and overlap completeness

Assign positive integer weights to every word symbol or function symbol and weight one to each term-variable leaf. Each rule l→r must strictly decrease total weight and satisfy Δₓ=multₓ(l)−multₓ(r)≥0. For any substitution σ,

\[
W(l\sigma)-W(r\sigma)
=W(l)-W(r)+\sum_x\Delta_x\bigl(W(\sigma x)-1\bigr)>0.
\]

Contexts add the same weight to both sides. The natural-valued ranking proves termination and finite descendant searches. This is a sufficient executable termination class; it is not a recognizer for all terminating presentations. [Termination proof](PROOFS.md) · [Weight checks](rewrite_engine.py)

Word extraction checks all ordered rule pairs and all intersecting relative interval positions, including self-overlaps, equal starts and inclusions. Term extraction standardizes the two copies' variables apart, checks every nonvariable position of the outer left side, and computes an MGU with an occurs check. Disjoint matches commute. At a variable overlap, reducing the same instantiated subtree at all repeated variable positions and then at its right-side uses gives a join. At a nonvariable overlap, the actual fork factors through the enumerated critical peak by substitution and context. These arguments include nonlinear left sides and erased variables. Hence all extracted peaks join if and only if the relation is locally confluent; strict termination then gives confluence by well-founded induction. [Complete overlap and Newman proofs](PROOFS.md) · [Independent extraction checker](checker_parts/rewrite.py)

### 6.2 What each certificate proves

A join supplies both actual first steps, every continuation step and an exactly equal final word or term. The renderer draws each recorded rule application with its address; endpoint equality has a separate marker and is not drawn as an invented rewrite arrow.

A nonjoinability certificate supplies the **complete** descendant set of each immediate reduct, proves each set reachable and closed, and proves their intersection empty. It additionally supplies shortest paths to distinct irreducible endpoints. Two distinct normal forms below a source already refute confluence, but they alone do not prove that two specified intermediates have no other common descendant. The complete disjoint closures establish the stronger claim. A cap-exhausted search yields `unknown` unless an independent join or disjointness proof has already been obtained. [PROOFS.md, §5](PROOFS.md) · [Fake-diamond, missing-peak and false-disjointness tests](tests/test_rewrite.py)

For exhaustive searches, the selected obstruction minimizes the total length of its two normalizing arms across unjoinable critical peaks; the two initial steps are included in the reported interpretation. With a cap, the minimum is only among certified disjoint peaks. No universal shortest witness over all contextual source terms is inferred from that finite comparison.

### 6.3 A minimum mutation with a globally shortest obstruction

The training system A:aa→a, B:ab→a is confluent. Its four ordered critical entries are the two coincident self-peaks, aaa with equal reduct aa, and aab with reducts ab and aa that both reduce to a. All rules decrease length.

Change the single right-side character of A to b. Then

\[
aaa\longrightarrow_A ba,
\qquad
aaa\longrightarrow_A ab\longrightarrow_B a.
\]

Both ba and a are irreducible; the immediate descendant closures are {ba} and {ab,a}. The three-step total is globally minimum for this mutation. A two-step total would require two distinct irreducible immediate reducts. Disjoint matches leave another redex; coincident matches have equal reducts; the only minimal proper overlaps aaa and aab each leave a reducible arm. Adding an external context does not remove that redex. No zero-character mutation changes the original system, so the one-character change is also minimum under the stated rule-symbol edit metric. [Full minimality proof](PROOFS.md) · [Exhibited inputs](examples/inputs.json)

The term example f(g(x))→g(x), g(h(x))→h(x), f(h(x))→h(x) gives a nontrivial diamond from f(g(h(x))) to h(x). Its catalogue also has four entries. Every leg is independently matched and replayed. [Term evidence](examples/evidence.json)

## 7. Port-graph gluing and the unrestricted obstruction

The `path` adapter has one input and output per labeled token and distinguished external ends. A match is a contiguous directed subpath. The executable splice deletes its tokens, retains the predecessor output and successor input, and connects a fresh right-side path between them, including the direct wire for an empty word. Reading labels commutes with this splice. Equal words correspond exactly to label- and boundary-preserving path isomorphisms.

Ordered term-port trees have one input per vertex and numbered output ports. Their splice retains the incoming context port and replaces the selected subtree by a fresh instantiated right side. Repeated variables require equal matched subtrees; each right-side use receives its own tree copy. These are actual incidence rewrites with a proved two-way correspondence to the string/term step relation. They do not implement cyclic graph matches or pointer-alias DAG rewriting. [Path/tree proofs](PROOFS.md) · [Splice tests](tests/test_rewrite.py)

The general boundary can be seen with three vertex-preserving edge-deletion schemas: delete either of two ordinary loops at distinct vertices; merge parallel ordinary loops at one vertex by deleting one; and delete an ordinary nonloop. Every step decreases edge count. In the unmarked signature, a normal graph has the original vertices and either no edges if the source had no loop, or exactly one loop otherwise. Normal results are therefore isomorphic. Every minimal overlap uses only ordinary edges.

Now extend the signature by an untouched marker loop and put it at vertex 0 of a two-vertex graph having one ordinary loop at each vertex. Deleting one ordinary loop gives two irreducible results. Their bare ordinary-edge reducts are isomorphic only by exchanging vertices 0 and 1; the marker prohibits that exchange. Thus all bare critical pairs still join modulo isomorphism, but this context has two nonisomorphic normal forms. Preserving tracked attachment identities is essential. The supplied argument proves the unmarked classification for arbitrary finite multigraphs; the executable's 512 three-vertex checks are additional finite tests. [Boundary proof and attribution](PROOFS.md) · [Runnable counterexample](port_boundary.py)

The general DPO theorem consequently cannot be replaced by ordinary critical-pair endpoint equality. Plump's sufficient strong-joinability criterion and undecidability theorem state the broader boundary; Q65's implemented paths and trees satisfy their own exact gluing correspondence above. No generic DPO decision is claimed. [Plump 2010](https://eprints.whiterose.ac.uk/195071/1/Plump.ECEASST.10.pdf)

## 8. Exact Q58 spatial reads and manipulative exposure

Q58 connectivity concerns the nonempty union of selected **closed segments**. Its proper-crossing operation counts **all unordered selected segment pairs** intersecting transversely in both relative interiors. A probe-versus-edge-only interpretation would be a different primitive. The size-indexed selector catalogue is fixed independently of the unknown instance; the prepared pane uses the fixed selector selecting all designated witness segments. [Pinned exact definitions](context/Q58-resolution.md)

For a cycle of k source edges, split one source vertex into two terminal display positions with the same source ID. Put k+1 permanent short horizontal junction segments at distinct heights. A solid vertical connector fills each consecutive gap exactly when the candidate source-bound active edge has the required incidence. The selected segment union is connected if and only if all gaps are filled. Gluing the terminal copies by their common source identity closes the cycle. Source vertex/edge distinctness and exact switching activity are separate verified conditions. One connectivity call then reads the obstruction, including a two-edge parallel cycle. Dashed cut strokes are explicitly replaced by solid segments in this pane. [Spatial soundness proof](PROOFS.md)

For separation, assign each active edge its own horizontal row. Put an endpoint strictly left of a vertical probe exactly when its source vertex belongs to A; otherwise put it strictly right. Same-side endpoints have different horizontal coordinates. Select all edge-row segments and the solid probe, whose ends extend beyond every row. Different horizontal rows never intersect. A row properly crosses the probe exactly when its source edge crosses the partition. Therefore the all-pairs proper-crossing count equals the number of active boundary edges. One comparison with zero, under the checked nonempty/proper-side contract, proves disconnection. Repeated endpoint labels are separate display references to one source ID, with an explicit projection; they are not new formula vertices. [Spatial proof](PROOFS.md) · [Exact BigInt segment checks](dom_agreement.js)

The six-atom regression with axiom pairs (a,b), (c,f), (d,e) explains why routing each side arbitrarily in its half-plane was insufficient: two same-side edges could intersect, incorrectly increasing Q58's all-pairs count. The edge-row construction excludes that failure. The cycle regression uses oppositely oriented serialized endpoints of an axiom and cut, ensuring the two distinct edge IDs do not collapse into one drawn segment. [Regression test](tests/test_spatial_witness.py)

Raw-layout dragging preserves graph incidence while changing unlicensed crossing cues. A par toggle holds the proof structure fixed but changes the selected graph. A rewrite gesture changes the mathematical state under a proved invariant or commuting equation. The prepared witness geometry is not freely dragged; its construction maintains the hypotheses of its warrant. Thus the interface explicitly distinguishes layout exposure, selection change and semantic reduction. These are finite geometric and semantic guarantees; no constant human perceptual latency is asserted.

## 9. Cost, independence and executable limits

The MLL producer uses a conservative negative-case bound

\[
O\!\left(2^p\,[n\log n+m\log m+m(n+m)]\right)
\]

for sorting and per-edge shortest paths, under constant-time ID comparison and dictionary lookup. This is an implementation bound, not a lower bound for the abstract DR decision problem. A valid trace charges the sum of its per-state audits. Single-switching working storage is O(n+m), in addition to the retained input and trace. [Cost derivation](notes/mll.md)

A sharing graph with V stored IDs can have exponentially many unfolded positions U. Returning its full tree already costs Ω(U). Copy allocates one ID for each member of its clone domain; beta can redirect many incoming uses and contract many tree positions. The checker visits unfolded positions with their binder ancestry. Implemented bounds are 192 stored IDs, 8192 unfolded positions, 80 syntax nodes per structural path, 255 syntax nodes per type, 24 arrows per type path, 256 constructor declarations, 128 arguments per constructor, and 64 actions. Exceeding a bound gives no normal-form verdict. [Exact limits and costs](SCHEMA.md) · [Sharing analysis](notes/sharing.md)

Rewrite search is finite under the checked ranking, but the number and size of descendants need not be small. A supplied `max_states` limits each retained arm set, not proof size in every other dimension. Omitting it requests exhaustive exploration. The general mathematical termination argument is independent of machine recursion or memory limits; a resource failure supplies no positive or negative certificate. The JavaScript exhaustive state-agreement harness separately limits an MLL state to 16 pars. [Schemas](SCHEMA.md) · [Rewrite analysis](notes/rewrite.md)

The producer and checker have separate implementations. The standalone checker is assembled from the independent verifier fragments and imports only the Python standard library. The replay verifies exact assembly bytes, copies that single script to a fresh directory, and invokes `python3 -I` there. Every synthesized record's name, kind and input is also compared with the actual submitted input snapshot. JavaScript reconstructs selected semantic views and replays tree/rule transitions independently; the HTML must embed exactly those tested scripts and the checked evidence. Independence here means independent implementations and process/import isolation, not a proof that authors cannot make correlated mistakes. The mathematical proofs establish the general implications; tests exercise concrete cases and adversarial mutations. [Replay implementation](run_all.py) · [Isolated checker](checker.py)

The required tests verify actual event wiring and emitted SVG data under a small DOM model at widths 1280 and 480. That model has no CSS layout or font engine. Actual browser rasterization remains unverified: the environment's Chromium launcher had no browser executable, and the separate browser could not reach the local file server. No screenshot or human-perception claim is used as a completion condition. The optional browser harness is delivered separately from the stdlib/Node replay. [Event-test scope](dom_agreement.js) · [Optional harness](browser_test.py)

## 10. Frozen holdout, independent verification and closure

### 10.1 Actual order and committed bytes

The complete pre-freeze run passed 72 tests and 305 selected semantic states over 17 training records. The write-once freeze then committed 43 files at **2026-11-30T23:43:03.753815+00:00**, before dispatching a fresh agent with no inherited conversation. The author read only the schema, holdout protocol and manifest. It wrote six new inputs and their pre-replay predictions, committing its receipt at **2026-11-30T23:47:16.487761+00:00**. The frozen combined replay ran at **23:48:14–23:48:20 UTC**. No frozen source was changed after the holdout was seen. [Pre-freeze report](reports/pre-freeze/verification.json) · [Manifest](freeze-manifest.json) · [Authorship](holdout/authorship.md) · [Receipt](holdout/receipt.json) · [Final report](reports/final/verification.json)

| Bound bytes | SHA-256 |
|---|---|
| Freeze manifest | `0ed9553d4e0686de8fdf846281f330dd7935f761bf830e2ff97e5e7495435858` |
| Fresh holdout input | `0c5d6cdc064c146309ea58882ce7d9762459af7361b68755d4c943fe6e880ea2` |
| Combined evidence | `7db799f702dbc4d9428f37b70a95f23bb76228a11e7f89aee02c708adb2cd1f8` |
| Combined offline inspector | `39475d8aaa065eaa6056b40fcc282d5224f7e8e41759a5a2d89d73164ae6a819` |

The receipt and replay bind the exact input bytes to the certificate subjects. Local hashes do not cryptographically prove historical priority or honest blindness. Those aspects additionally depend on the recorded dispatch sequence and author's declaration. The three authored holdout files were retained unchanged. [Exact protocol and trust boundary](HOLDOUT-PROTOCOL.md)

### 10.2 Holdout outcomes

Every prediction was confirmed by the frozen engine and isolated checker, then examined by an independent reviewer for its world.

| Fresh case | Verified outcome |
|---|---|
| `holdout-mineral-identity-composition` | Two expanded identities for F=Quartz⊗(Rutile⅋Spinel), joined by a cut. Six states, five reductions; all switchings are trees with counts 16,8,8,4,4,4. Vertex counts 20,18,16,14,12,10; final cuts zero. Both orientations of a principal tensor/par cut are exercised. |
| `holdout-jade-permuted-linking` | Well-formed but incorrect. Exactly two of four switchings are trees. Canonical bad choice `Choice=R, Cochoice=L`; globally shortest cycle has seven edges. |
| `holdout-ambient-shared-beta-then-copy` | Stored-ID counts 10→8→14; action site counts 2,1. A local cloned variable targets its new lambda while ambient variables still target `Outer`. Final tree is beta-normal, root type o→o. |
| `holdout-ambient-distinct-beta-pair` | Stored-ID counts 11→14→12; action site counts 1,1. Same initial unfolding and same final normal tree as the preceding case, but different initial and final graph cardinalities. |
| `holdout-unicode-path-absorbing-product` | Four length-decreasing rules over an astral code point and a BMP symbol. Twelve critical peaks, all joining. The operation is an absorbing two-symbol product; all 30 recorded path applications were independently replayed with code-point offsets. |
| `holdout-term-idempotence-disagreement` | Four critical peaks; nonconfluent, witness index 1. The nonlinear rule `Fuse(Fold(x),x)→Stamp(x)` overlaps `Fold(Fold(x))→Fold(x)`. The selected immediate reducts are distinct irreducible terms, with disjoint singleton descendant sets. |

The MLL reviewer reconstructed all 48 state/switching pairs directly from raw JSON and checked them by iterative leaf deletion and edge balance. The sharing reviewer independently followed every structural path and binder target, obtaining 20 initial tree positions and 14 final tree positions for both traces. The rewriting reviewer separately enumerated all path overlaps and the four nonlinear term peaks. These reviews did not change the freeze. [MLL review](notes/review-holdout-mll.md) · [Sharing review](notes/review-holdout-sharing.md) · [Rewrite review](notes/review-holdout-rewrite.md)

### 10.3 Required verification results

| Check | Result |
|---|---|
| Python unit and adversarial tests | **72 passed** |
| Evidence subjects bound to submitted input snapshots | **23 of 23 records matched** |
| Standalone checker copied alone and invoked with `-I` | **23 records and 3 sharing comparisons accepted** |
| Node/Python selected-state agreement | **378 views matched** |
| Independent JavaScript tree/rule transition replay | **90 transitions passed** |
| Embedded viewer source and evidence equality | **Exact match** |
| Actual DOM-handler/SVG tests, width 1280 | **378 states; 9512 drawn edges; 1098 par toggles; 108 reduction-button steps; 5 drag checks passed** |
| Actual DOM-handler/SVG tests, width 480 | **The same counts passed** |
| Cycle segment geometry in each combined DOM run | **20 permanent junction segments checked** |
| Separation segment geometry | **All selected segment pairs checked; zero proper crossings in the certified separated examples** |
| Six-atom false-crossing regression | **All 6 segment pairs and zero crossings confirmed at widths 375 and 1171** |
| General-graph boundary executable | **512 unmarked finite checks; 2 nonisomorphic marked normal forms** |
| HTML replay | **Byte-identical; 105507 bytes** |
| Freeze before and after holdout | **All 43 file digests and the source inventory matched** |

The counts are observations from this run, not statistical generalization. The unit suite rejects forged switching totals, wrong/nonminimum cycles, invalid cut successors, bad scope and capture, false graph comparisons, omitted critical peaks, fabricated diamond endpoints, invalid match addresses, false normality/disjointness, unsound termination weights, wrong budget claims, bad controls, changed/missing/added frozen sources, and evidence for substituted subjects. [Exact final result](reports/final/verification.json) · [Unit log](reports/final/unit-tests.log) · [Holdout result](holdout/report.json)

The optional rasterized-browser test is **unverified**, for the environment limitation stated in §9. This does not replace, weaken or mislabel the required Node semantic/event agreement tests. The inspector is fully packaged for local browser use; no screenshot-based claim is made.

### 10.4 Completion ledger

| Requested item | Disposition and evidence |
|---|---|
| Unified proof/history framework and Q56 ledger | Established in §§2–3, with exact equality and native-interface declarations. |
| Valid and subtly invalid MLL structures | Synthesized and checked, including a post-freeze valid composite cut-net and a seven-edge defect. |
| Minimum switching witnesses | Proved globally minimum under the stated cycle-first policy; independent checker recomputes the minima. |
| Certified complete cut traces | Implemented, with ordered-boundary and every-state DR checks. |
| Plane, nonplanar and strip distinction | Proved with a K₃,₃-minor correct net and explicit alternative drawings; selectable layouts provided. |
| Alpha absorption, beta and unsharing | Proved for typed binder-reference DAGs; actual cloning and port changes replayed independently. |
| Equal unfoldings/normal forms with distinct graph proofs | Initial and final examples certified, including the fresh binder-sensitive pair. |
| Complete overlaps and confluence diamonds | Implemented and proved for the admitted word, first-order term, path and ordered-tree relations. |
| Minimal nonconfluent mutation | One-character rule mutation and globally shortest three-step fork proved. |
| General port-graph demand | Its unrestricted decision claim is refuted; the persistent-interface obstruction and the exact executable fragment are supplied. |
| Q58 constant-call witness reading | Proved with exact closed-segment and all-pairs crossing semantics, conditional on certified source binding. |
| Isolated checker, rejection suite and offline HTML/SVG | Delivered and replayed; browser rasterization boundary stated. |
| SHA-256 freeze and fresh unseen holdout | 43 files frozen first; 6 separately authored cases passed without algorithm changes. |

**Q65-request-01 is resolved with the explicit scope correction for general port-graph confluence.** The remaining exclusions are proved impossibility or declared interface/resource boundaries, not deferred implementation tasks. The deliverable files, code and evidence are complete.

## 11. Reproduction and file map

From the extracted `q65` directory:

```sh
python3 freeze.py verify
python3 verify_holdout.py
```

These commands verify committed sources and repeat the full required replay. `inspector.html` opens directly offline. For a new supported input, use the complete commands in [README.md](README.md), then read the checker output against that actual input. `SCHEMA.md` is the public format contract; `PROOFS.md` gives the complete arguments, and `VOCABULARY.md` distinguishes references, path unfoldings, graph bijections and semantic equality.

| Files | Purpose |
|---|---|
| `engine.py`, world engines | Certificate synthesis and concrete graph operations |
| `checker.py`, `checker_parts/` | Standalone verifier and independently implemented source fragments |
| `render.py`, `viewer.js`, `inspector.js`, HTML template | Checked offline display synthesis and semantic interaction |
| `tests/`, `state_agreement.js`, `dom_agreement.js` | Unit/adversarial, semantic agreement, actual event and segment-geometry checks |
| `freeze.py`, manifest and digest, holdout protocol | Source commitment and chronology contract |
| `verify_holdout.py`, `run_all.py` | Exact input binding and reproducible replay |
| `examples/`, `holdout/`, `reports/` | Complete inputs, certificates, author predictions, results and command logs |
| `port_boundary.py` | Runnable persistent-interface counterexample |
| `notes/`, `context/` | Detailed world analyses, independent reviews and pinned project context |


