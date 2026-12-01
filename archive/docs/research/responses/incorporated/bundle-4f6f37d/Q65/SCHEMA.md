# Q65 input, evidence, and inspector schema

The public formats use UTF-8 JSON. Lists have order and permit repeated values wherever the rules below allow them. Map equality ignores member order. All indices start at zero. Evidence integer fields use JSON integers, and truth-valued fields use JSON booleans. Rewrite view indices also admit integral-valued JSON numbers within the safe range specified below. The checker rejects duplicate map keys when decoding a file. The tables below give the recognized fields. Complete inputs and their corresponding evidence records are in [examples/inputs.json](examples/inputs.json) and [examples/evidence.json](examples/evidence.json).

## Running the tools

```sh
python3 engine.py --input examples/inputs.json --output /tmp/q65-evidence.json
python3 -I checker.py /tmp/q65-evidence.json
python3 render.py /tmp/q65-evidence.json /tmp/q65-inspector.html
```

The checker is standalone. The renderer checks a byte snapshot of its evidence and embeds the resulting data and local JavaScript into the HTML. For machine-readable view queries, pass a JSON file of requests to the checker. [engine.py](engine.py) · [checker.py](checker.py) · [render.py](render.py)

```sh
printf '%s\n' '[{"record":"mll_subtle","controls":{"switching":{"P":"R"}}},{"record":"sharing-shared","controls":{"step":1}},{"record":"term-join","controls":{"peak":0,"step":0}}]' > /tmp/q65-views.json
python3 -I checker.py /tmp/q65-evidence.json --views /tmp/q65-views.json
```

### Envelopes and verdicts

| Document | Fields and meaning |
|---|---|
| Single input | `kind`, `input`, optional `name`. The kind is `mll`, `sharing`, or `rewrite`. |
| Input bundle | `schema="q65-input-v1"`, `inputs` (nonempty ordered list of named single inputs), optional `comparisons` (default empty list). Names are distinct nonempty strings. |
| Single evidence record | `kind`, `input`, `certificate`, optional `name`. The world checker validates the certificate against the input in this record. |
| Evidence bundle | `schema="q65-v1"`, `records` (nonempty ordered list of evidence records with distinct nonempty string names), optional `comparisons` (default empty list). |
| Successful check | `ok=true`, `records` (list of `{name,kind,summary}`), `comparisons` (verified claims with derived counts). A nameless single record is reported as `record`. |
| View request | `{record,controls}` with a record name and a controls map. Omitted controls default to an empty map. The response is the list of world-specific views in request order, after checking the whole evidence document. |
| Rejected check | CLI exits with code 1 and writes `{"ok":false,"error":message}` to standard error for a handled error. This covers malformed structures, unsupported input, invalid proofs, incorrect claims and invalid view requests. |

A successful check attests to the particular propositions in the evidence. An MLL summary of `invalid` means the checker proved a switching defect. A rewrite summary of `nonconfluent` means the checker proved a fork with disjoint descendant sets. A rewrite summary of `unknown` means a specified search cap prevented a decision. All three can accompany `ok=true`. An interrupted computation with no accepted evidence supplies no verdict. [Bundle checker](checker_parts/main.py)

### Cross-record sharing comparisons

Each comparison has exactly five fields.

| Field | Check |
|---|---|
| `left`, `right` | Names of checked sharing records with equal constructor declaration maps, including types. Both final trees must be beta-normal before either truth value of `same_normal_form` is meaningful here. |
| `same_unfolding` | Boolean equality of the two **initial** canonical de Bruijn trees. |
| `same_normal_form` | Boolean equality of the two **final** canonical de Bruijn trees. |
| `isomorphic` | Boolean existence of a bijection between the two **initial** stored ID sets preserving root, node tags, constructor names, domain annotations, numbered child references and variable-to-lambda pointers. |

A returned comparison adds `left_vertices` and `right_vertices`, the respective initial stored node counts. There is no implicit pairwise comparison among unlisted records. The input bundle below can also be sent as a single input without its outer bundle. Its one switching has two vertices joined by one axiom edge. [Bundle checker](checker_parts/main.py)

```json
{
  "schema": "q65-input-v1",
  "inputs": [{
    "kind": "mll",
    "name": "atomic-identity",
    "input": {
      "nodes": {
        "u": {"op":"atom","name":"P","pol":"+"},
        "v": {"op":"atom","name":"P","pol":"-"}
      },
      "axioms": {"A":["u","v"]},
      "cuts": {},
      "conclusions": ["u","v"]
    }
  }]
}
```

## MLL

A state is the initial input and also the unit of trace replay. Its four fields are mandatory. Formula IDs, axiom IDs, cut IDs and atom names match `[A-Za-z][A-Za-z0-9_]*`. Formula, axiom and cut tables have separate ID namespaces.

| Field | Values |
|---|---|
| `nodes` | Nonempty map from formula ID to `{op:"atom",name,pol}` with `pol` equal to `"+"` or `"-"`, or to `{op,left,right}` with `op` equal to `"tensor"` or `"par"`. Left and right reference distinct formula IDs. |
| `axioms` | Map from axiom ID to two signed atomic formula IDs with the same name and opposite polarities. All atoms are paired exactly once. |
| `cuts` | Map from cut ID to two pointwise dual formula IDs. Duality interchanges tensor and par, flips atom polarity, and preserves the order of child ports. |
| `conclusions` | Ordered list of external root IDs. Each formula is used exactly once across child slots, cut endpoints and external roots. Child references form an acyclic forest. |

The certificate has exactly `status,states,steps,checks,witness`. `states[0]` equals the input. For every state i, `checks[i]={switchings,trees}` counts all total par choices and those yielding a connected acyclic multigraph. `steps[i]` takes state i to state i+1. There is one more state than step.

| Status | Evidence |
|---|---|
| `valid` | Every switching of every state is a tree. The last state has no cuts and `witness` is null. Each step preserves the ordered conclusion **types**. |
| `invalid` | There is exactly one state, no steps, and one canonical witness with fields `kind,switching,vertices,edges`. The switching is a total par-ID map to `"L"` or `"R"`. |

Structural edge IDs have the form `prem:<formula>:L` and `prem:<formula>:R`. Each tensor contributes both and each par contributes its selected one. Axiom and cut edge IDs have the forms `ax:<id>` and `cut:<id>`. They retain separate edge identities even when their endpoint pairs coincide. A cycle witness lists distinct vertices in cyclic order and the distinct edge IDs joining each vertex to its cyclic successor. The initial vertex appears once. Length two uses parallel edges. The checker first minimizes cycle length across all switchings. Ties use sorted par IDs with L before R, then distinguished edge ID, then the lexicographically first shortest return path by edge IDs after traversing the distinguished edge in its serialized direction.

If there is no switched cycle, a `separation` witness lists the vertices of a nonempty proper side and exactly its internal active edges, both sorted. No active edge joins the side to its complement. The checker minimizes side cardinality across switchings and breaks ties by switching order, then the sorted vertex list. Witness kinds are the strings `"cycle"` and `"separation"`.

The producer and certificate scheduler select the lexicographically least cut ID at each step.

| Step | Exact fields |
|---|---|
| Atomic cut | `{rule:"axiom",cut,axiom,removed:[u,m],replacement:v}`. Selected cut [u,v] and axiom [u,m] in either axiom endpoint order. Delete u and m and transfer m's former use to v. |
| Principal cut | `{rule:"principal",cut,tensor,par,new_cuts}`. Remove the two named formula roots and their cut. Pair their corresponding left children and corresponding right children. The new cut-ID map uses the first two IDs r0,r1,… absent from the source cut table. |

The summary fields are `status,states,steps,witness`, where `states,steps` are counts and `witness` is the kind string or null. The view accepts `step` (state index, default 0) and `switching` (partial map over that state's par IDs, defaulting unassigned IDs to L). It returns `step,switching,nodes,edges,diagnostic,highlight`. The switching in the output is total. Nodes are sorted IDs and the edges are sorted `{id,u,v}` records. The diagnostic is `{connected,acyclic,components}`, with each connected class listed by its sorted vertex IDs. The highlight is the source witness at its specified switching, otherwise null. The browser’s “Show all premises” option additionally draws inactive par edges with a separate style. This layout option leaves the active edge list and checked view unchanged. MLL imposes no explicit par-count bound in the Python producer or checker. One state with p pars requires enumerating exactly `2**p` switchings. The JavaScript exhaustive agreement harness uses a separate maximum of 16 pars per sampled state. [MLL checker](checker_parts/mll.py) · [Proofs and canonical tie-breaking](notes/mll.md) · [JavaScript state API](viewer.js)

## Typed lambda and constructor DAGs

The input fields are `signature,graph,actions`. Types are `"o"` and two-element lists `[domain,codomain]`. The signature maps constructor names to `{args:[type,…],result:type}`. The graph has fields `root,nodes`, with a root ID and a map from each ID to one stored record. Node IDs and constructor names match `[A-Za-z][A-Za-z0-9_-]{0,47}`.

| Stored record | Numbered structural ports |
|---|---|
| `{op:"ctor",name,ports}` | Ordered constructor arguments, typed by its declaration. An empty port vector denotes a nullary constructor. |
| `{op:"app",ports:[function,argument]}` | The argument type must equal the function domain. |
| `{op:"lam",param,ports:[body]}` | `param` is the domain type. |
| `{op:"var",binder,ports:[]}` | `binder` references a lambda ID. Every structural root-to-variable path must visit that lambda. |

All IDs are structurally reachable from the root. Structural ports form a DAG. Several numbered ports may target the same ID, including two ports of one parent. `actions` is a list of requested gestures; traces may end before beta normality.

| Gesture | Exact action and interpretation |
|---|---|
| Copy | `{op:"copy",at:parent,port:i}`. Port i must target an ID with at least two incoming structural ports. Clone all structurally reachable descendants of that target, including itself, preserving internal identifications. Retarget only the selected stored port. |
| Beta | `{op:"beta",at:application}`. Its function port must target a lambda. Clone that lambda's body cone except variables bound by that lambda. Replace references to those variables by the original argument ID. Redirect every use of the selected application, including the root reference when applicable. |

The certificate has fields `states,steps` with one more state than step. A state is `{graph,tree}`. A step is `{move,clones,sites}` with the requested action, a map from precisely the cloned source IDs to fresh IDs, and the number of root paths ending at `move.at`. For copy each such path extends by the one selected port. For beta they are the pairwise-disjoint tree redex positions contracted simultaneously. Sort the clone domain lexicographically by ASCII ID and assign N0,N1,… in sequence, skipping IDs already present before the move. Copied variables target the fresh lambda when its binder is cloned, or keep the ambient binder ID otherwise. Successor nodes are exactly those reachable from the resulting root.

The tree values are `["ctor",name,[children…]]`, `["app",function,argument]`, `["lam",domain,body]` and `["var",index]`. The index counts intervening lambda ancestors along this particular structural path. Index zero means the nearest binder. The summary is `{kind:"sharing",steps,root_type,final_nodes,final_normal}`. The controls map accepts `step` (valid state index, default 0). The returned fields are `step,root,nodes,tree,next`. The last field is the outgoing certificate step, or null at the final state.

| Quantity | Inclusive maximum |
|---|---:|
| Distinct stored IDs per state | 192 |
| Unfolded syntax positions per state | 8192 |
| Syntax nodes on one structural path | 80 |
| Syntax nodes per type | 255 |
| Arrows along one type path | 24 |
| Constructor declarations | 256 |
| Arguments per constructor | 128 |
| Gestures per input | 64 |

Exceeding a bound rejects the input or state. It establishes no reduction or normal-form verdict. [Sharing checker](checker_parts/sharing.py) · [Graph operations and proofs](notes/sharing.md)

## Rewriting

| Input field | Values |
|---|---|
| `domain` | `"string"`, `"path"`, or `"term"`. The first two use words of Unicode code points; path words identify directed labeled paths up to boundary-preserving isomorphism. |
| `rules` | Ordered list of `{id,lhs,rhs}`. IDs are distinct nonempty strings. A word left side is nonempty and a word right side may be empty. A term is `{var:name}` or `{fun:name,args:[term,…]}`, with nonempty names and fixed function arities. A term left side has a function at its root. |
| `termination` | `{type:"positive_weights",weights:map}`, mapping precisely the word symbols or function names used in the rules to positive integers. Every rule decreases total weight, counting term variable leaves as 1, and each variable occurs at most as many times on the right as on the left. |
| `max_states` | Optional positive integer. The synthesizer retains at most this many distinct states per arm of each critical peak, including the immediate reduct. Omission requests exhaustive search. |

The public `path` wire format is the canonical word. The graph splice preserves the predecessor output and successor input at the two patch boundaries. The `term` wire format is an ordered first-order syntax tree with rigid subject variables while matching. A tree splice preserves the redex's incoming context port, or the external root port. General branching, cyclic port graphs, pointer-alias DAGs, higher-order binding, and arbitrary DPO rule specifications have no corresponding rewrite input variant. The stated fragment has no fixed global depth or byte bound beyond host resources; a state cap bounds only retained distinct states per search arm. [Rewrite implementation](rewrite_engine.py) · [Scope and correspondence proofs](notes/rewrite.md)

The certificate has fields `status,peaks,witness`. Each peak has the ten base fields below, plus the fields required by its outcome. Entries use outer rule order, then inner rule order, then relative position order. The catalogue keeps self-pairs, coincident positions and inclusions. An empty catalogue is valid.

| Peak fields | Meaning |
|---|---|
| `outer,inner,at` | Rule IDs and the relative position of the inner rule. For words, offsets are code point indices in the smallest joint overlap word, with the outer rule starting at zero. For terms, positions are lists of child indices; the empty list denotes the root. Term overlaps are at nonvariable outer positions in preorder. |
| `substitution,source` | Words have an empty map. For terms, store the solved most-general substitution after renaming outer variables with `O/` and inner variables with `I/`. Identity entries are omitted, and unassigned equivalent variables retain the smallest representative name. The source is the jointly matched overlap word or instantiated outer term. |
| `left,right` | First steps, respectively the outer rule at the root/start and the inner rule at the recorded position. |
| `left_steps,right_steps` | Lists of continuations starting from each first step's `after`. Every first step and continuation has exactly `{rule,position,before,after}`. |
| `outcome` | One of the cases below. |

| Outcome | Additional fields | Force of the checked evidence |
|---|---|---|
| `join` | `endpoint` | Both continuations end at this same word or ordered term. Either continuation may be empty. The endpoint may still admit rewrites. |
| `disjoint` | `left_states,right_states,left_normal,right_normal` | Two duplicate-free lists give the exact reflexive descendant sets of the immediate reducts and have empty intersection. Each continuation ends at its declared irreducible term at minimum distance to any normal form on that arm. |
| `unknown` | None | Both continuations are empty. Independent bounded BFS finds no common retained state and at least one arm omitted an unseen successor at its specified cap. |

The system status is `nonconfluent` if any peak has the disjoint outcome, `unknown` if any peak is unresolved and no disjoint peak is proved, and `confluent` otherwise. `witness` is the index of a proved disjoint peak with smallest sum of continuation lengths, breaking ties by catalogue index. Otherwise it is null. The comparison is among certified disjoint peaks; the two compulsory first steps add two to each candidate cost. The summary fields are `status,peaks,witness` with an integer peak count.

The controls are `peak` and `step`, each defaulting to zero. Before clamping, each value must be a finite integral JSON number with absolute value at most 9007199254740991. Thus `1.0` is accepted and normalized to 1, while a Boolean, null, a fractional value, or a number outside the safe range is rejected, including for an empty catalogue. Each accepted index is then clamped to the available range. At step zero both arms show their immediate reducts. At each subsequent step both unfinished arms advance and the shorter arm stops at its last endpoint. The view has fields `status,count,peak,step,source,left,right,left_step,right_step,outcome`. The `left,right` values are the two current states and the step fields identify the applications producing them. For an empty catalogue, `count=0`, `peak=-1`, `step=0`, and all six state, transition and outcome fields are null. [Rewrite checker](checker_parts/rewrite.py) · [Examples and proofs](notes/rewrite.md)
