# Q90 certificate protocol, version 1

This is a closed schema. A verifier rejects unknown fields, missing fields, duplicate JSON keys, nonintegral numbers, booleans where integers are required, and malformed indices. All integer arithmetic is exact. Identifier strings have no mathematical significance. No code dispatches on a world identifier.

## Commands

`python3 -I synth.py INPUT.json CERTIFICATE.json`

`python3 -I checker.py INPUT.json CERTIFICATE.json`

`python3 -I build_explorer.py INPUT.json CERTIFICATE.json OUTPUT.html`

The synthesizer and checker are standalone standard-library files, with no sibling imports. The checker binds the certificate to the exact input bytes by SHA-256. Input and certificate arrays use the order described below; order is immaterial only where explicitly stated. The checker independently reconstructs mathematical relations rather than importing synthesis code. Errors exit nonzero with a diagnostic; resource exhaustion never produces a mathematical verdict.

## Input

Top-level keys: `format` (exactly `q90-world-v1`), `title` (string), `posets` (array), `nets` (array).

A poset has exactly `id`, `title`, `events`, `edges`, `conflict`, `cuts`, `trace`.

- `id`, `title`: strings. IDs are distinct within each collection.
- `events`: distinct strings; their indices are 0 through n-1.
- `edges`: distinct directed index pairs, generating the strict order. Cycles and loops are invalid. Transitive edges are permitted.
- `conflict`: distinct unordered pairs `[a,b]` with a<b. These specify the entire symmetric conflict relation. It must be irreflexive and hereditary along the generated order, not merely a list of conflict generators.
- `cuts`: array of records with exactly `name` (string), `members` (sorted distinct event indices).
- `trace`: null, or a record with exactly `alphabet` (distinct strings), `independence` (distinct lexicographically increasing letter pairs), `word` (letter array of length n), `compare_words` (array of letter arrays). Independence is symmetric by unordered-pair convention and irreflexive. The generated order must equal the word's dependence order on position indices. Repeated equal letters are dependent.

A net has exactly `id`, `title`, `places`, `transitions`, `pre`, `post`, `initial`, `queries`, `traces`.

- Places and transitions are arrays of distinct strings; their indices start at 0. At least one place and transition are required.
- `pre`, `post`: place-major rectangular matrices of nonnegative integers, each with one column per transition.
- `initial`: one nonnegative integer per place. These are ordinary weighted P/T nets, with no inhibitor arcs, priorities, or capacities.
- A query has exactly `name`, `marking`, `counts`; `counts` is null or a nonnegative integer vector, one entry per transition, which must satisfy the state equation for `marking`.
- A trace has exactly `name`, `steps`; `steps` is a transition-index array, which must be enabled successively from the initial marking.

## Certificate

Top-level keys: `format` (exactly `q90-certificate-v1`), `input_sha256`, `posets`, `nets`.

Each poset certificate has exactly:

- `id`: matching input identifier.
- `closure`, `hasse`: lexicographically sorted strict-order and cover pairs.
- `chains`: partition into nonempty lists in strict increasing order; `antichain`: sorted incomparable indices of the same cardinality as the chain partition. Empty posets have both arrays empty.
- `clocks`: one integer vector per event, with one coordinate per chain. V(e)[i] is the number of events on chain i weakly below e. This equals max-merge on causal predecessors followed by increment on the event's chain.
- `linearization_count`: exact number of linear extensions, counted by ideal dynamic programming.
- `false_order_pairs`: number of unordered incomparable event pairs; every linear extension adds exactly this many strict comparisons.
- `ideal_masks`: sorted masks for all downward-closed subsets; `lattice_edges`: sorted `[mask,mask]` pairs with exactly one added event.
- `join_irreducibles`: event-index order, records `event`, `mask`, with mask equal to the principal ideal of the event. Empty posets give an empty array.
- `configuration_masks`: sorted ideal masks which avoid every conflict pair.
- `joinless_pair`: null for empty conflict, otherwise two legal masks whose union includes a conflict pair.
- `cuts`: input order, records with exactly `name`, `mask`, `consistent`, `witness`. Witness is null for a consistent cut, otherwise a cover pair `[a,b]` with a excluded and b included.
- `trace_equivalence`: null for nontrace input, otherwise one boolean per comparison word, computed up to labelled-poset isomorphism (equal-letter position rank determines the only possible bijection).
- `dimension`: record with exactly `lower`, `upper`, `realizer`, `obstruction`. The realizer is a list of linear extensions whose intersection is exactly the order. Empty order has lower=upper=0 and no extensions; a nonempty chain has lower=upper=1; nonchains have lower at least 2. A 2-realizer certifies exact dimension 2. For a non-2D order, lower=3, upper=realizer length, and obstruction is a record `kind`=`reverse_extension_triangles`, `rows` listing exactly every linear extension once, each row with `order` and `cycle`. The triple `cycle` is a directed triangle in the tournament obtained by retaining P and reversing all incomparable pairs relative to `order`. Thus lower=3 is proved independently of the realizer upper bound. Bounds above 3 need not coincide; there is no unsupported claim of exact higher-dimensional optimization.

Each net certificate has exactly:

- `id`, `incidence` (=post-pre).
- `s_invariants`, `t_invariants`: sorted distinct primitive nonnegative integer extreme rays of the respective rational null cones, with coordinates in place/transition order. Enumeration uses support subsets with a one-dimensional nullspace; this is a cone-ray enumeration, not a Hilbert basis claim.
- `siphons`, `traps`: all nonempty place masks satisfying the support inclusions, sorted numerically. A transition produces into a mask iff some corresponding post weight is positive; consumes analogously.
- `reachable`: all reachable markings, sorted lexicographically. `reach_edges`: sorted `[source_index,transition_index,target_index]` for every enabled firing. `bounds`: coordinate maxima of reachable markings. These bounds are derived, never enforced as artificial capacities. The checker verifies reachability from M0 and closure under every enabled transition; no truncated graph is accepted.
- `deadlocks`: sorted indices of markings with no enabled transition.
- `live_transitions`: booleans, true exactly if every reachable marking can reach a marking enabling that transition. `live`: conjunction of these booleans.
- `queries`: records, input order, with exactly `name`, `reachable`, `path`, `counts`, `invariant_obstruction`, `siphon_obstruction`, `trap_obstruction`. A reachable query has an enabled path to its target; an unreachable query has null path. `counts` copies the input null/vector. `invariant_obstruction` is null or the index of an S-invariant with different initial and target values. `siphon_obstruction` is null or an initially empty siphon mask marked by the target. `trap_obstruction` is null or an initially marked trap mask emptied by the target. Every available obstruction class must be supplied, although any valid witness within that class is accepted. Exact graph closure decides reachability independently of these optional structural obstructions.
- `traces`: records in input order with exactly `name`, `markings` (including initial and final), `deadlock`, `emptied_siphons`. The last field lists all siphons marked initially and empty at the final marking.

Witness choices (chain partition, antichain, realizer, triangles, query paths, individual obstruction witnesses, joinless pair) need not equal the synthesizer's choices; they must satisfy their stated mathematical conditions.

## Limits and browser integers

The implementation sets default resource limits and reports failure on exceeding them: 16 events, 16 places, 16 transitions, 200,000 linear extensions, and 10,000 reachable markings. Both core programs accept `--unlimited` to remove those explicit budgets. They then define terminating exhaustive procedures for every finite poset and bounded marked net, subject to actual available memory, integer-input parsing, and Python recursion resources; unbounded-net enumeration need not terminate. Finite exhaustive procedures are not advertised as polynomial. The mathematical theorems apply to arbitrary finite input. The executable limits are listed by `synth.py --limits`; the checker is exact for any accepted certificate and reports resource failure rather than a verdict when its limits are exceeded. The graphical explorer's exhaustive mask views target the default event limit.

The HTML generator serializes every integer as a decimal string. JavaScript uses BigInt for token weights, conservation equations, and counts; bounded event/mask indices are converted to Number for indexing and SVG positions. Node tests compare exact decimal encodings. Screen coordinates do not enter any mathematical decision. The standalone HTML has no external dependencies or URLs except the standard SVG namespace URI.

## Freeze and holdout

Freeze every source, proof, schema, test, and template before selecting World 4. Record SHA-256 hashes in `FREEZE.json`. Only data, certificates, rendered HTML, and receipts may subsequently be added. A holdout selector is a separate agent invoked after freeze and supplied the schema, not the training fixtures. `run_all.py` must run the same frozen engine/checker on every JSON fixture discovered under `worlds/`, including the subsequently added holdout. One unchanged pipeline attempt is recorded, including hashes, commands, return codes, and input provenance. The local manifest evidences byte identity and recorded ordering, not externally trusted wall-clock timestamping.
