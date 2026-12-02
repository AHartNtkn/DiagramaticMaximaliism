# Q97 exact schema, version 1

## 0. Executable scope and integers

The executable solver decides embeddings into finite direct products of the four profiles below. Profiles are fixed native languages, not user-supplied coordinates or domain templates. Source tables supply finite semantics only; evaluation of a delivered native program never consults a source operation table. The engine does not decide unrestricted geometric realizability.

All JSON numeric values must be integers (booleans do not count as integers). Reject floating-point tokens, NaN, Infinity, duplicate JSON keys, unknown fields and malformed references. JSON canonical hashing is UTF-8 `json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)`. Certificates include the entire source plus this SHA-256. When verifying a claim about a particular input, use `--spec FILE`; a self-contained certificate alone cannot authenticate which input a user intended.

## 1. Source

```
{
  "schema": "q97.spec/1",
  "elements": ["opaque labels, at least two, distinct"],
  "operations": [
    {"symbol": "opaque", "arity": 2, "table": [0,1,1,0]}
  ],
  "relations": [
    {"symbol": "opaque", "arity": 2, "tuples": [[0,0],[1,1]]}
  ],
  "equations": [
    {"id": "opaque", "variables": 1,
     "left": {"op":"opaque", "args":[{"var":0},{"var":0}]},
     "right": {"element":0}}
  ]
}
```

This is an illustrative schema instance, not a required source. Operation and relation symbols are unique within their respective namespaces; equation IDs and element labels are unique. Operations have nonnegative arity; relations have positive arity. Tables list results in lexicographic Cartesian-product order on element indices, including one result for arity zero. Relation tuples are distinct and lexicographically sorted. Terms have exactly one of `var`, `element`, or the two keys `op,args`. Terms may mention an element index as a marked parameter; its native value in a coordinate is the corresponding bit. Every supplied equation must hold on every source assignment. Invalid equations cause input rejection, never an impossibility certificate. The executable fragment assumes at least two states; the singleton extension is treated mathematically in `PROOFS.md`.

No fields for domain, medium, coordinates, candidate template, or preferred profile are accepted. Element indices are serialization addresses, not domain information. The accepted source is a finite model, not a presentation of an unspecified or infinite model.

## 2. Profiles and native operation programs

The profile names are fixed: `affine`, `euclidean`, `order`, `wiring`.
Every coordinate map is a surjection `h: elements -> {0,1}`. Both bits are required. In every profile operations act separately in each coordinate; no native program can read another coordinate or branch on an element identifier.

- `affine`: raw coordinate space `[0,1]` with exact rational endpoints. Programs are `{"kind":"constant","value":b}` or `{"kind":"literal","index":i,"flip":b}`. They denote `b`, `x_i`, or `1-x_i`.
- `euclidean`: raw coordinate space `{0,1}` as the two endpoints of a unit segment with squared distance. The same native programs denote projection to a selected input endpoint, reflection about `1/2`, and orthogonal projection onto a marked endpoint. This is an axis profile, not the full class of normal-line reflection arrangements.
- `order`: raw coordinate space `[0,1]`, operations min/max and endpoints. Program `{"kind":"lattice","antichain":[[variable indices],...]}` denotes the maximum of the indicated minima. Empty antichain denotes 0, and an antichain containing the empty set denotes 1. Sets and lists use increasing/lexicographic order. The antichain is the unique family of minimal true Boolean inputs. This is the full bounded distributive lattice polynomial clone on these endpoint coefficients.
- `wiring`: raw coordinate space `S_2`, bit 0 denotes the straight matching and bit 1 the crossed matching. Program `{"kind":"parity","constant":b,"variables":[indices]}` composes the selected matchings and a fixed crossed matching when b=1. Repetition cancels, so indices are distinct and increasing. This is the entire word-operation clone of `S_2` with constants, not all finite permutation groups.

For a surjection h, every Boolean input tuple lifts to a source tuple. A source operation descends through h iff equal bit tuples always have equal output bits. Its induced Boolean function is therefore unique. Membership in each native language is decided exactly; no operation-role menu is supplied with the source. Programs have size bounded by a function of arity, independently of the source cardinality.

## 3. Native relations

For relation arity k, atoms are as follows. Every profile admits `{"kind":"false"}`, and the empty conjunction denotes true.

- affine/order: `{"kind":"le","i":i,"j":j}` for distinct i,j, and `{"kind":"pin","i":i,"value":b}`. The latter means equality to endpoint b.
- euclidean: `{"kind":"eq","i":i,"j":j}` and `{"kind":"ne","i":i,"j":j}` for i<j, and endpoint pins. These are squared-distance 0 or 1 predicates on the two-point raw domain.
- wiring: `{"kind":"parity_eq","variables":[indices],"value":b}` for every nonempty subset of the k variable indices and b=0,1. Equality of the composed matching to the indicated fixed matching is the native predicate.

Order atoms by their canonical JSON strings. Given h and a source relation R, the coordinate relation is the conjunction of ALL admitted atoms true on every tuple in h(R), including false exactly when R is empty. This is the strongest admitted relation preserving source positives. Thus no additional relation-interpretation search is hidden.

## 4. Observation records, obligations and certificates

An obligation has one of two forms:

- `{"kind":"pair","a":a,"b":b}` for every a<b;
- `{"kind":"nonrelation","symbol":r,"tuple":[indices]}` for every source tuple absent from r.

Order obligations by canonical JSON. A coordinate covers a pair if its bits differ, and covers a nonrelation if its strongest native relation rejects the bit tuple. All source positives must hold.

Each observation record has EXACTLY:
```
{"id":"profile:bitstring", "profile":"...", "map":[bits],
 "operations": {"symbol": native_program},
 "relations": {"symbol": [native_atoms]},
 "covers": [obligation_indices],
 "cost": [continuous_axes, discrete_axes, wire_ports],
 "absorption": [equation_ids]}
```

Costs per observation are affine/order `[1,0,0]`, euclidean `[0,1,0]`, wiring `[0,0,4]`. They count declared resources, not human clarity or quality. Every observation must absorb all supplied equations on its full raw domain. A finite source equation true in all Boolean valuations transfers to the affine and lattice domains as proved in `PROOFS.md`; marked parameters are endpoints. List absorption IDs in source order.

All admissible observations are listed, ordered by id. An interpretation is a subset of this list; its raw state domain is their product. An interpretation is faithful exactly when the union of its covers is all obligations. Profiles may be combined only by direct product, never by cross-coordinate evaluation.

Certificate EXACT fields:
```
{"schema":"q97.certificate/1", "spec":source,
 "spec_sha256":"hex", "invariants":{...},
 "obligations":[...], "observations":[...],
 "profiles": {
    "affine": {"status":"realizable|impossible",
                "observation_ids":[...], "uncovered":[indices]}, ...},
 "combined": {"status":"realizable|impossible",
              "observation_ids":[...], "uncovered":[indices]},
 "pareto":[{"cost":[...],"observation_ids":[...],"absorption":[IDs]}]}
```

Profile and combined results list all observations admitted there and the exact complement of their joint coverage. An uncovered obligation is a complete obstruction for arbitrary finite products in that profile or combined suite; an enumeration search cutoff must NEVER be reported as impossibility.

`invariants` has keys `operations` and `entropic_pairs`. For each source operation, `operations[symbol]` has `idempotent`, plus `commutative`, `associative`, `medial`, `left_involutive`, `latin` for binary operations only. Each result is `{"holds":true,"witness":null}` or `{"holds":false,"witness":[indices]}` with the first lexicographic counterexample. For nullary idempotence use witness `[a]` if the constant differs from a. For arity k>0 idempotence tests f(a,...,a)=a. Binary left involutivity means f(x,f(x,y))=y. Latin witness `[side,row,i,j]`, side=0 for equal outputs within a row and 1 within a column, i<j. `entropic_pairs` lists every pair of operations (in source order with first index<=second), each `{"first":symbol,"second":symbol,"holds":bool,"witness":null_or_flat_matrix}` for the interchange equation on an arity(first)-by-arity(second) matrix. Both nullary operations commute iff their values agree. A nullary/non-nullary pair tests preservation of that constant.

## 5. Pareto semantics and replay

An observation has a nonnegative integer 3-vector cost and absorbs a set of equation IDs. A feasible subset costs the sum of its coordinate costs; it absorbs the intersection of its coordinate absorption sets (all are the full equation set in this profile). Costs are compared componentwise, with at least one strict inequality for domination; absorbed law sets must include the dominated set. Output every nondominated achievable cost vector, with the lexicographically least sorted observation-ID list attaining it. This is a finite summary of resource vectors, NOT an enumeration of all coordinate placements or all isomorphism classes. Costs carry no scalar weights. Pareto entries are sorted lexicographically by their cost vectors.

The engine can use dynamic programming over coverage bitsets and prune dominated intermediate costs. Equal cost/coverage states retain the lexicographically least sorted ID list. Zero-coverage coordinates cannot improve any nonnegative cost and are excluded from optimal solutions. The checker must independently verify the complete observation universe and exact frontier; it must not trust witness completeness or a claimed optimum.

CLI: `python3 -I engine.py SPEC.json` emits one self-contained certificate to stdout. `python3 -I checker.py CERT.json --spec SPEC.json` verifies it. `python3 -I checker.py` replays bundled certificates and checks the freeze manifest, without importing sibling code or executing the engine. A copied checker plus a certificate and its source works in an otherwise empty directory.
