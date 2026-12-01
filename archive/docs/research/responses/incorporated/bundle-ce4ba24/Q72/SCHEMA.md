# Q72 raw specification and certificate schema

Version: `q72-1`. All numbers are integer JSON values or rational strings `a/b`; floating JSON values are forbidden. Variable order is significant. Lists are ordered. IDs are unique in their respective lists. Unknown expression operators fail closed. World names are descriptive metadata and must never control compilation, checking, or rendering.

## Raw input

```
{
  "schema": "q72-1", "id": "descriptive_name", "title": "Title",
  "variables": ["u", "v"],
  "bounds": [["-3", "3"], ["-3", "3"]],
  "eta": "1/8",
  "walls": [{"id": "w", "expr": ["sub", "u", "v"], "scale": "1"}],
  "facts": [{"id": "u_before_v", "guard": {"wall": "w", "in": [-1]}}],
  "samples": [{"id": "sample", "point": ["-1", "1"]}],
  "paths": [{"id": "drag", "vertices": [["-1", "1"], ["1", "1"]],
             "invariants": [{"id": "clearance", "expr": "1", "relation": ">"}]}],
  "traces": [{"id": "replay", "points": [["-1", "1"], ["1", "1"]]}],
  "homotopies": [{"id": "motion", "candidates": [
       {"vertices": [["-1", "1"], ["1", "1"]]}],
       "invariants": [{"id": "clearance", "expr": "1", "relation": ">"}]}],
  "corners": [],
  "scene": {"points": [], "segments": [], "polygons": [], "handles": [], "view": [-3,3,-3,3]},
  "notes": []
}
```

The example is a complete minimal input, not a required world. Optional lists default to empty; `facts`, `samples`, `paths`, `traces`, `homotopies`, `corners`, and `scene` may be empty. At least one variable, finite strictly increasing bounds, and positive `eta` are required. Every supplied point lies in the closed bounds. Every wall has a positive rational `scale`. Its normalized scalar is `expr/scale`, not Euclidean signed distance.

### Polynomials

An expression is an integer, rational string, a variable name, or one of:

- `["add", e1, ..., en]`, `["mul", e1, ..., en]` (empty sums/products allowed).
- `["sub", a, b]`, `["neg", a]`, `["pow", a, k]`, where `k` is a nonnegative integer.
- `["det", [[e11,...],...]]`, a nonempty square matrix.

Canonical terms are `[[coefficient_string, [exponent_1,...,exponent_d]], ...]`, nonzero coefficients only, sorted lexicographically by exponent vector. Zero is `[]`. Rational strings are reduced with positive denominators, omitting `/1`.

### Guards

Guards are booleans, `{"wall": id, "in": [signs]}`, `{"all": [guards]}`, `{"any": [guards]}`, or `{"not": guard}`. Signs belong to `{-1,0,1}`. Exact discrete state is the ordered list of fact IDs whose guards are true. Thus the finite fact state is defined on all strata and depends only on actual wall signs. A sign region is not claimed to be connected. Each reported positive-radius chamber patch is an L-infinity ball lying in one connected chamber.

### Paths and homotopies

Vertices specify a continuous piecewise-affine path in parameter space, each edge parameterized on `[0,1]`. Invariants are polynomial expressions required to be `>`, `>=`, `=`, `<=`, or `<` zero. A certificate must decide the invariant on the whole closed interval using exact univariate algebra, including tangencies and endpoint zeros. Every wall restricted to every edge is recorded. An identically zero restriction is a `wall_following` stratum, never a finite list of crossings. Algebraic event times are represented by the restricted polynomial and rational isolating intervals, with rational roots recorded exactly when found. Roots at both endpoints and repeated roots must be handled.

The homotopy synthesizer tests candidates in supplied order, selects the first certified legal one, or returns `no_legal_candidate` with exact failures. This verdict quantifies over this finite catalogue, not all continuous paths. The global existence and fixed-endpoint path-class boundaries are separate theorems.

Every authored candidate must have the same first and last parameter vectors. Alternatively a homotopy may supply `"search":{"start":point,"end":point,"subdivisions":k}` instead of `candidates`, where integer `2 <= k <= 8`. The compiler constructs the direct candidate, then every one-waypoint candidate from the Cartesian interior grid `lo_j+(hi_j-lo_j)*i/k`, `i=1..k-1`, in lexicographic order, excluding waypoints equal to either endpoint. This automatically synthesizes a detour when one exists in that finite search language. Candidate certificates include their canonical `vertices` for unambiguous playback. `search` and `candidates` are mutually exclusive.

Each segment additionally has a joint event partition. Its polynomial is the monic square-free least common multiple of the nonconstant nonzero restricted wall polynomials. Each isolated root identifies exactly which original walls vanish, its before/at/after sign and fact vectors, and the matching generic event rules. The raw optional `event_rules` list uses `{"wall":id,"before":guard,"at":guard,"after":guard,"action":generator_id}`, with guards defaulting true. Endpoint events have no automatically inferred crossing action. Multiple matching walls or multiple matching rules for one wall receive explicit ambiguity statuses.

### Hysteresis

At the first trace point retain its entire actual sign vector. At each later point, if any actual sign is zero, retain the old vector. Otherwise let `D` be the indices where actual and retained signs differ. Replace the entire retained vector iff every `i in D` has `abs(w_i/scale_i) >= eta`. No independently composed wall bits are used. Actual signs and exact fact state are reported separately from retained signs and retained fact state. Every retained vector equals a previously sampled actual vector. A zero initial vector is allowed and remains explicitly a stratum label until a qualified update. This is a sampled pointer contract; path event certificates separately resolve every wall intersection of the affine segments between samples.

### Corner actions

A corner record has `id`, `kind`, `degree`, `generators`, `lhs`, `rhs`, `expect`, and optional geometric explanation. `kind` is `finite_action` or `free_group_action`. `expect` is `equal` or `different`. A word is a list of generator IDs; inverse generators must be explicitly defined and checked through an optional `inverses` list of ID pairs. A finite generator is a permutation of `0..degree-1`. A free group generator is a list of `degree` reduced words, with letters signed integers in `1..degree`. Word composition applies listed actions from left to right. Free group substitution and adjacent inverse cancellation certify exact action equality; equality is a certificate of action equality, not automatically an unspecified group presentation's word problem. Standard Artin actions are instantiated explicitly for the braid controls and justified in PROOFS.md. All corner records are universally checked over the entire finite register or each free group basis generator, not just one initial value.

`generators` is an ID-to-action dictionary. Optional `lhs_path` and `rhs_path` must be supplied together, refer to declared paths with the same endpoints, and have every vertex off all walls. The extracted ordered event words must equal the declared words; both paths must be legal and have no ambiguous action event. These conditions are recorded separately in `path_binding.holds` and included in the corner verdict. Generic action equalities without path bindings are not mislabeled as geometric loop certificates.

### Scene

Scene geometry uses the same polynomial expressions. Point: `{"id", "xy":[e,e], "label", "guard"?}`. Segment: `{"id", "a":point_id, "b":point_id, "guard"?}`. Polygon: `{"id", "vertices":[point_id,...], "guard"?}`. Handle: `{"point":point_id,"variables":[variable_index_x, variable_index_y]}`. A `-1` variable index leaves that coordinate fixed. Nonnegative indices in one handle must be distinct. Coordinates of a handle must equal the indicated variables (the checker and generic UI check this requirement). Guards default true. View is the rational SVG view rectangle `[xmin,xmax,ymin,ymax]`; it controls pixels only and uses the same integer/rational-string number grammar. Walls and scalar hysteresis bands are drawn by evaluating generic wall polynomials. Drawing is approximate; predicates use exact rationals. Omitted wall `scale` defaults to 1.

## Certificate

The synthesizer produces deterministic JSON with raw-spec canonical SHA-256, expanded wall polynomials, derivative bounds, certified point signs and positive-radius patches, whole-segment wall root/invariant results, catalogue homotopy decisions, complete hysteresis replay, corner action comparisons, and emitted six-op behavior AST. `checker.py` consumes the raw specification and certificate separately and rejects mismatches. The checker uses only Python stdlib, does not import compiler modules, and checks determinant origins as polynomial identities.

The executable certificate field names and canonical serialization are fixed before the holdout. The checker never treats a certificate's status string as evidence.
