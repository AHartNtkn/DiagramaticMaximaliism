# Hybrid D2 vocabulary and operational contract

This is the fixed vocabulary interpreted by this package. It is a reference implementation of the Q72 algebra; it is not a claim of binary/API compatibility with a particular Dragology release. Dragology's original model-driven/speculative-rendering design and its `closest`, `between`, `vary`, and floating modifiers motivate the correspondence below. The exact arithmetic, interval certificates, latch memory, and group-action checks are additional obligations. Source: Horowitz, Blinn, and Heer, *Declarative Dragging*, [authors' paper](https://declarative-dragging.github.io/D2.pdf), §§3–4.

## Types and denotations

For a finite variable list, a parameter value is a rational vector in the declared rectangular domain. A continuous drag segment denotes the entire real affine interpolation between two such vectors. Each polynomial AST denotes its ordinary real polynomial, independently of its expanded coefficient table. A scene point denotes the pair of evaluated coordinate polynomials. A segment endpoint references a named scene point; it does not store an independently mutable coordinate copy.

A wall predicate is a polynomial zero test. A sign vector is the tuple of actual signs of all wall polynomials at one parameter value. A sign region is the inverse image of one such tuple. A **chamber** is a connected component of the complement of the wall union; an equal sign vector does not assert connectedness. A certified chamber patch is the positive-radius L-infinity ball around a reported rational sample, contained in that sample's chamber and in the declared domain.

A fact is a named Boolean formula over exact wall signs. The exact discrete state is the ordered list of true fact IDs. The retained state is a separately identified fact list evaluated on a previously visited sign vector. It can disagree with the current exact state. A branch register is a finite permutation action or an action on a free-group basis, updated by certified event words; it is distinct from the retained state.

```haskell
data Verdict proof witness
  = Certified proof
  | Refuted witness
  | Unresolved String

data HybridProgram
  = HybridProgram ChamberLeaf WallTransition BetweenHomotopy
                  HysteresisBand BranchSwitch FloatingAnchor
```

The six fields are sequenced behavior records. Their data references and all mathematical results are bound to the raw input by a canonical SHA-256 digest. Empty lists denote inactive operators, not missing implementations.

## Six operators

| Operator | Inputs and operational result | Required certificate | D2 correspondence and boundary |
|---|---|---|---|
| `chamber_leaf` | Variables, wall polynomials, fact guards. Evaluate the current point and its scene; report its exact stratum. | Polynomial identities, rational signs, and a local-clearance bound for each requested sample. | A `vary`-like continuous parameter family. No nearest-point projection or global connected-component enumeration is inferred. |
| `wall_transition` | An affine segment. Compute the ordered union of all wall-root times and evaluate before/at/after facts. | Square-free union polynomial, exact isolators, multiplicities per original wall, simultaneous incidence, and active-state changes. | Guarded reactive switching. Auxiliary predicate roots may leave the semantic state unchanged. |
| `between_homotopy` | Either same-endpoint PL candidates or endpoints plus a finite waypoint-grid search request. Select the first path satisfying every invariant on every entire segment. | Exact univariate sign partitions for all candidates; a rejecting segment/invariant for each failed candidate. | `between` is permitted only for a certified geometric interpolation. Failure of the straight path is not hidden by a crossfade. Exhausting the grid proves failure in that grid, not impossibility of all paths. |
| `hysteresis_band` | A positive normalized-score threshold and previous sign-vector memory. Update atomically to a current vector only after every differing wall clears its threshold. | Exact replay, normalization/gradient bounds, and the jitter/variation theorems in PROOFS §3. | Distance-based `whenFar` does not by itself imply a Schmitt latch. The additional state and exact/retained distinction are explicit here. |
| `branch_switch` | Ordered generic event rules, finite maps or free-group substitutions, and prescribed corner words. Transport the register, compare full actions, and diagnose ambiguity. | Checked inverse maps, every finite register value or free basis image, and geometric path-word binding where supplied. | Explicit `withBranch`-style history. One bit suffices only for two reachable branch alternatives. |
| `floating_anchor` | Named handle references and variable indices; an independent pointer indicator drives a bounded rational parameter update. | Handle-coordinate identities and declared-domain checks. | Floating visual feedback is not itself a mathematical intermediate state. Only the actual parameter/scene path and its certified invariants make that claim. |

The renderer never changes behavior based on a world name. Geometric types (point, segment, polygon), polynomial operators, Boolean sign guards, and action types are the complete low-level vocabulary. The separate `make_worlds.py` authors the training data; neither compiler, checker, renderer nor replay imports it.

## Motion and transport are different obligations

An endpoint interpolation is one parameterized path. A homotopy between two paths is a two-parameter family with fixed boundary conditions. The executable PL checker decides the former. The signed strand controls additionally establish equality in the braid group using a faithful Artin action and the geometric crossing-word binding; PROOFS §6 proves the commuting and Yang–Baxter laws. Generic supplied actions establish only equality in their declared action, unless a separate faithfulness theorem applies.

Each corner has an entire action, not merely an endpoint test on one chosen register value. A bound corner also requires the two paths to have the same endpoints, legal invariants, and unambiguous extracted words. Direct motion through a simultaneous projection event is reported as ambiguous when its event rules do not determine an order. It is not silently replaced by either neighboring generic path.

## Runtime semantics

Pointer axes are quantized to rational increments of 1/4096 of their declared ranges. Exact predicates operate on these rationals. Between successive pointer samples, the mathematical input is the affine segment; the JavaScript exact kernel resolves its full wall-event partition. SVG coordinates and wall contours are floating approximations used for painting, not for certification.

The scene is drawn from actual facts. The delayed readout is visibly separate. Branch actions use ordered events and the relevant invariants. Invalid or ambiguous transport makes its register explicitly unresolved and does not silently restore a branch on subsequent motion. Certified path playback restarts from its declared initial value and transports every compatible displayed register.

## Law-absorption ledger

The terms below are presentation-relative, following the pinned [Q56 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q56.md) and [Q58 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q58.md).

| Law or property | Exact mechanism | Classification in this implementation |
|---|---|---|
| Vertex–edge incidence | Each endpoint references its named vertex's coordinate expression. | Ambient in this scene construction. |
| Fixed coordinate equality | Identical coordinate expressions denote identical real values. | Ambient in the expression interpretation. |
| Horizontal order along an accepted chamber path | A continuous nonzero coordinate difference retains sign. | Consequence of the ambient real order and chamber restriction. |
| Distinct fixed token heights | Squared separation is at least the positive squared height difference. | Ambient in this specified family. |
| Positive triangulation areas and nonoverlap | Strict lower-paraboloid faces project to a planar convex subdivision. | Geometric theorem for the declared empty-circle guards; selection is externally checked. |
| Exact Delaunayhood, LP optimality, cubic root count | Determinant or score/discriminant guards. | External algebraic evaluation. |
| Hysteresis and branch state | Explicit memory records and exact transition rules. | Operational enforcement, not a consequence of picture geometry. |
| Signed braid coherence | Exact free-group substitution plus the faithful Artin theorem. | Externally certified action equality tied to geometric crossings. |
| Perceived clarity or learning benefit | No user study is supplied. | Not claimed. |

`quality.py` retains the exact nondominated finite-menu designs under three separately stated charges. It does not introduce a weighted quality score, infer human performance, or convert a sampled scalar lag into a global geometric bound.
