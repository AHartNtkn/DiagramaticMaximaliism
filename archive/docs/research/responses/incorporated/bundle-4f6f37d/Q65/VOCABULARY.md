# Q65 vocabulary of equality, incidence and change

An observer needs three coordinates for an equality claim. Which world supplies the two values? Which data may the equality forget? Which references must it preserve? For example, two redex positions can point to one stored application, two different stored applications can unfold to the same term, and two unequal terms can reduce to the same normal form. Each statement has a different test. [Schema](SCHEMA.md) · [Sharing proofs](notes/sharing.md)

## Names, states and interfaces

| Term | Exact meaning in Q65 |
|---|---|
| Stored ID | A key in one table of one state. A reference resolves in its specified namespace. MLL `ax:A` and `cut:A` are distinct edges even when both have the same endpoint pair. A later sharing gesture may reassign a spelling whose former node was pruned. |
| Port | A specific argument or incidence site. A parent ID and a port index distinguish two child references even when both refer to one ID. An MLL par has two possible premise ports. A concrete rewrite path token has one input and one output. |
| Incidence | An edge's endpoint relation or a numbered port's reference to a target. The chosen world specifies whether the endpoints are ordered. A crossing of drawn strokes adds no incidence to a stored graph. |
| Position | A word offset or ordered sequence of child indices. In a sharing DAG a structural position determines a stored ID via traversal from the root. Many positions can determine the same ID. In a term tree with unique incoming incidence each valid child path determines exactly one distinct vertex. |
| Concrete state equality | The same required map entries, list positions, string values, types and node IDs. Different JSON whitespace and map member order leave this equality unchanged. A checked graph transition can require exact successor records even when two candidates are isomorphic. |
| Isomorphism | A bijection on the specified vertex or ID sets that preserves the listed labels, roots, ports, binder pointers or external boundary references for the particular world. An endpoint bijection that exchanges two designated external ports fails a boundary-preserving comparison. |
| Quotient | Equivalence classes under one declared relation. A path word, for example, identifies all admissible path graphs having the same labels at corresponding ranks and the same source/sink roles. Q65 does not use a single equality across all three worlds. |
| Interface | Data fixed across a stated operation. MLL cut reduction preserves the ordered list of external formula **types**. A path splice preserves the predecessor output and successor input where the replacement attaches. A tree splice preserves the chosen incoming context port. A sharing beta step preserves the root **type**, while the root **ID** may change. |
| Trace | An ordered finite list of transitions with specified sources and targets. The list distinguishes doing J then K from doing K then J even when the final states are equal. |
| Certificate | Finite data from which the checker reconstructs the proposition claimed for the accompanying input. Examples include a switched cycle, a sequence of graph substitutions, and two rewrite paths to one endpoint. `ok=true` reports successful verification and can accompany a proved negative result. |

Sources for the three interface conventions and certificate fields are [MLL](notes/mll.md), [sharing](notes/sharing.md), and [rewriting](notes/rewrite.md).

## MLL proof structures

A **formula ID** denotes one vertex of the formula forest. Its record is a signed atom, an ordered tensor, or an ordered par. Two distinct vertices may have the same formula type. An **axiom link** is an undirected edge pairing two dual atomic vertices. A **cut link** is an undirected edge between two dual forest roots. The **external conclusions** are the remaining specified roots, in boundary order. A **proof structure** satisfies these usage, typing, and forest conditions. A **proof net** here is a proof structure satisfying the Danos–Regnier criterion for unit-free multiplicative linear logic without MIX. [MLL semantics](notes/mll.md)

| Term | Exact relation or test |
|---|---|
| Dual | Recursive involution on ordered formula types, flipping atom signs and interchanging tensor and par while preserving child order. |
| Formula-type equality | Same connective at corresponding tree positions and same name and sign at every corresponding leaf. An atomic cut may replace one external ID with a different ID of equal type. |
| Switching | One total function from par IDs to left/right premise slots. The switched multigraph has the formula IDs as vertices, both tensor premises, each selected par premise, all axiom links and all cut links. |
| Connected class | Equivalence class of vertices under existence of an undirected active-edge path. The diagnostic field `components` is the partition into these classes. |
| Tree / DR correctness | A tree is connected and acyclic. DR correctness universally quantifies this predicate over all switchings of the same structure. |
| Simple cycle | Distinct active edge IDs arranged in a closed walk, with distinct vertices before returning to the start. Two parallel edge IDs between the same two vertices form a length-two cycle. |
| Separated side | A nonempty proper subset of formula IDs with zero active edges between it and its complement in a specified switching. A minimum-cardinality side is one connected class. |
| Canonical obstruction | First choose a globally shortest cycle if any switching has one. Otherwise choose a globally smallest separated side. Ties use the exact switching, ID and path orders in SCHEMA. This fixes one certificate in the concrete serialization. Renaming IDs can alter a tie or the deterministic cut schedule while preserving mathematical correctness. |
| Axiom contraction | Delete an atomic cut, one incident axiom, and its two vertices. Transfer the former use of the axiom mate to the surviving dual cut endpoint. |
| Principal contraction | Delete a cut between a tensor and its dual par; delete those roots and cut left child to left child and right to right. |
| Independent cuts | The two edits have disjoint deleted IDs/links and neither changes an incidence required or modified by the other. Their residual maps commute up to fresh ID renaming. |
| Strip or plane drawing | An assignment of geometric routes to specified incidences. A marked-strip drawing may show endpoint gluing by matching IDs at different locations. A fixed boundary order can force drawn crossings. Abstract nonplanarity concerns the impossibility of any plane embedding of the unswitched graph. |

The two minimum-size definitions, contraction proofs, and a switched-tree example whose unswitched graph has a K₃,₃ minor are in [notes/mll.md](notes/mll.md).

## Sharing, binding and unfolding

Fix the entire typed constructor signature when comparing two sharing graphs. Each root/port reference points to one stored ID. A bound variable points to a lambda ID independently of its subtree's printed names. A structural path follows only child ports. [Sharing semantics](notes/sharing.md)

| Term | Exact relation or operation |
|---|---|
| Fan-out | Number of stored pairs (parent ID, port index) targeting an ID. This is an incoming multiplicity in the serialized parent-to-child orientation. A junction badge exposes reuse in the opposite value-to-consumer orientation. Binder pointers and the external root reference contribute zero to this count. |
| Scope / dominance | The target binder of a variable must lie on **every** structural path from the root to that variable. A subgraph can refer to an ambient binder on those paths. One variable ID can have different binder depths in different tree positions. |
| Binder wire | Variable-to-lambda reference, preserved by graph isomorphism. A change in which lambda a variable targets can change the term even if every displayed name remains the same. |
| Typed sharing-graph isomorphism | Root-preserving bijection on stored IDs preserving node tags, parameter types, constructor symbols, every ordered child target, and every binder target. It preserves the equivalence relation on structural paths given by ending at the same ID. |
| Unfolding U(G) | Create one syntax node per structural path from the root, keeping the ordered child extensions. At a variable path, encode its binder by the count of intervening lambdas. This forgets which paths ended at the same stored ID. |
| Alpha-equivalence | For named unfolded terms with the same free symbols and types, equality after consistent capture-avoiding renaming of bound names. In this closed-root fragment it is exactly equality of canonical de Bruijn trees. At the stored graph level a consistent relabeling of IDs transports all pointers along the bijection. Changing a printed name alone requires zero graph rewrites. |
| Copy / unsharing | Clone one target's reachable cone with one fresh ID per original ID and retarget one specified **stored port**. Internal binder pointers follow cloned lambdas, ambient binder pointers retain their original targets. All unfolded positions passing through that port see alpha-identical trees. |
| Beta / substitution | At a stored application of a lambda, copy its body, replace variables pointing to that lambda with references to the one argument ID, and redirect all incoming structural uses of the application. The tree action is simultaneous capture-avoiding substitution at the pairwise-disjoint positions ending at that application. |
| Beta-normal | No application has a lambda at its function port anywhere reachable. This is equivalent to absence of beta-redexes in the unfolding. Constructor equations and eta-reduction are absent from this predicate. |
| Same normal form | In a Q65 comparison both traces exhibit beta-normal final trees, and those trees compare for literal equality in the de Bruijn syntax. Traces may terminate early when used without a normal-form comparison. |

In the shared identity application example, two ports target the same application ID. The alternative has one application ID per port. The initial node counts, five and six, disprove graph isomorphism. Equal canonical trees prove equality up to alpha after unfolding. Their reductions give the same normal tree. A separate copy-then-beta trace ends with two distinct constant IDs where direct beta leaves just one. [Reproducible examples](examples/inputs.json) · [Sharing separation proof](notes/sharing.md)

## Rewriting, local peaks and confluence

A **rule** is a directed pair of words or ranked first-order terms with an ID. A **match** determines a position and, for terms, an assignment to rule pattern variables. All repeats of a pattern variable must match structurally equal subtrees. Variables already in the subject remain rigid during matching. A **context** is a prefix and suffix around a word segment, or an ordered term with one distinguished subtree position. Gluing replaces the segment or subtree while preserving that context. [Rewrite relations](notes/rewrite.md)

| Term | Exact relation or test |
|---|---|
| Word/path equality | Exact Unicode code-point sequence equality. This is equivalent to labeled directed path isomorphism preserving external source and sink. Empty words denote the direct wire between them. |
| First-order term equality | Equal variable names at corresponding variable leaves, equal function names at corresponding function vertices, and recursively equal corresponding ordered children. For concrete tree-port graphs this is exactly root-, label- and ordered-port-preserving isomorphism. |
| Contextual step t → u | Apply the named rule at one valid word segment or child path of t, using a matching substitution in the term case. The result u has the unchanged surrounding context. |
| Descendant | A state reachable by zero or more steps, written →*. Every state is its own descendant. |
| Fork / local peak | Two finite paths with one common source. A local peak has one step per arm. Its two immediate targets are the reducts. |
| Critical peak | A canonical local peak from two overlapping rule matches. The word catalogue unifies coinciding code points on intersecting intervals. The term catalogue unifies the inner left side with a nonvariable subtree of the outer left side after renaming the two copies' variables apart. |
| Most-general unifier | A substitution making the two compared patterns equal through which every other unifier factors by further substitution. An occurs check excludes an assignment of a variable to a term properly using itself. Canonical variable representatives determine reproducible exported maps. |
| Join / diamond | A common descendant of the two reducts plus traces from each reduct to it. Either trace can have length zero. A Q65 diamond need not have one step on each continuation and its common endpoint need not be irreducible. |
| Normal form / irreducible | No rule matches at any position. Distinct normal forms under one ancestor refute confluence. They alone do not prove that the two immediate reducts have disjoint descendant sets, because those reducts can share some other descendant. |
| Local confluence | Every local peak has a join. |
| Confluence | Every pair of finite paths with the same source has a join. For the admitted class, joinability of every critical peak implies local confluence by overlap analysis; strict termination then gives confluence by well-founded induction. |
| Church–Rosser | Two states related by a finite zigzag of forward or reverse rule steps have a common descendant. In a confluent relation joinability realizes this equivalence. |
| Termination by positive weights | Weight is additive over letters or function symbols, with each term variable leaf worth one. Each rule strictly decreases the measure and does not increase any variable's multiplicity. Substituting any term of weight at least one preserves strict decrease; inserting a context preserves the difference. |
| Disjoint / unknown | Disjointness requires both exact descendant sets and an empty intersection. Unknown reports a truncated arm when the discovered states furnish neither a join nor a complete disjointness proof. |
| Persistent interface and track map | A surviving vertex or port can be traced from a source along a rewrite sequence. To glue an endpoint isomorphism back into a larger context, the isomorphism must identify the tracked interface images required by that context. The implemented path and ordered-tree splices establish this through their specified boundary ports. |

For double-pushout (DPO) graph rewriting a production may be described by a span pointing from a persistent interface into a left and a right graph. Q65 has no generic DPO matcher or arbitrary DPO confluence decision. Its graph correspondence proves exactly the path and ordered-tree cases with their stated equality and gluing rules. In the separate executable counterexample, bare one-loop reducts are isomorphic by exchanging vertices 0 and 1. Adding a fixed marker loop at vertex 0 makes the two irreducible extensions nonisomorphic. [Port-incidence correspondence and literature](notes/rewrite.md) · [Persistent-interface counterexample](port_boundary.py)

## Absorption, manipulation and inspection

| Term | Meaning relative to the declared presentation |
|---|---|
| Candidate / admitted / positive instance | A candidate supplies the raw format. Admission checks its structural hypotheses. A task predicate may then hold or fail on an admitted instance. A disconnected well-formed MLL structure is admissible evidence for a negative verdict. |
| Ambient absorption | Native equality or incidence already realizes the stated law in the admitted presentation. Consistent renaming of bound display names changes no binder pointer. Admission and preparation of a malformed raw input are separate operations. |
| Local enforcement | A specified rewrite rule realizes a law. “Local” identifies the selected redex and its interface. It gives no uniform bound on copying a body cone, garbage collection, finding the match, or verifying the whole result. |
| Extrinsic checking | An evaluator checks a predicate beyond the given incidence and local edits, such as universal switching correctness or the complete joining of a critical-peak catalogue. |
| Unsupported | The requested predicate or operation has no sound implementation in the stated presentation. The restricted termination proof method can reject a terminating system. |
| Gesture | A change to layout, choice, or mathematical state. Dragging a vertex changes coordinates; toggling a par selects a different switched graph of the same proof structure; advancing a certified step selects a different mathematical state. These have distinct invariants. |
| Geometric cue and warrant | A cue is a predicate on the displayed geometry, such as stroke connectivity or a proper interior crossing. A warrant proves that for every permitted display satisfying the stated source-to-display contract, the cue implies the advertised semantic fact. |
| Q58 connectivity / proper crossing | Connectivity asks if the nonempty union of all selected closed segments is path connected. The crossing call compares the number of unordered selected segment pairs that intersect transversely in both relative interiors to a declared threshold. Endpoint contacts and collinear overlaps have zero proper-crossing count. A prepared separation pane must account for possible edge/edge crossings as well as edge/probe crossings. |
| Manipulative exposure | A legal gesture exposes a layout-dependent cue if a reachable layout loses that cue while the relevant semantic fact is held fixed. Exposure depends on the allowed gestures and starting layout. |
| Parallel spatial depth | Worst-case number of adaptive, unit-cost calls to the declared spatial or scalar predicates; the size-indexed catalogue fixes each selector independently of the unknown instance. One spatial call may evaluate a global geometric predicate on many selected segments. The metric charges each call, including calls that could execute simultaneously. Reading a prepared, source-bound witness excludes the cost of constructing and validating that witness and emitting its geometry. It gives no bound on unrestricted visual perception. |
| Freeze / blind holdout | Freeze identifies the exact algorithm, checker, renderer and test bytes by digest before separately obtaining a new input. Holdout replay tests those fixed files on that input. A pass is evidence about that run; universal soundness relies on the separately stated proofs. |

The four enforcement tiers require a named substrate and its allowed operations. The spatial claim requires both its primitive library and its source-to-display bridge. The project definitions and exact primitive semantics are in [Q56](context/Q56.md), [Q58](context/Q58.md), and [Q58 resolution, §1.1](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/responses/incorporated/bundle-a91129d/Q58-resolution.md).
