# Native interpretation audit made after construction

This audit was requested after the native sources, compiled models, and their hashes had been fixed. It names native meanings of already constructed response classes. It supplied neither a native input nor an independently selected late query, and it changes no source, model, compiler, or reader. The generic compiler uses no path or cut predicate. `audit_interpretation.py` derives the following predicates from the native adjacency relation and compares every scope with the frozen models' incidence marks.

Run `python fresh/audit_interpretation.py` from the evidence directory. Exact model hashes, all scope lists, the cross-table, and checks are in `interpretation-results.json`.

## Context and native predicates

Every result in this audit refers to the initial assignment in which all five native edge-cost records have category `1`. After an edit, these classifications require a new derivation; they are not context-independent labels for the edge sets.

Direct enumeration from `native-network.json` gives precisely these s-to-t routes:

- `su → ut` (edge IDs in route order).
- `su → uv → vt` (edge IDs in route order).
- `sv → vt` (edge IDs in route order).

For a nonempty edit scope K, define R(K) by the existence of a native route whose every edge ID is a member of K. Define C(K) by K having a nonempty intersection with the edge-ID set of every native route. Thus removing K disconnects s from t. Here an *edge cut* means such a route-hitting set; it need not be an inclusion-minimal cut, nor exactly the outgoing edge boundary of a vertex subset.

The inclusion-minimal scopes satisfying R are exactly the three route edge sets. The inclusion-minimal scopes satisfying C are `{su, sv}`, `{su, vt}`, `{ut, vt}`, `{ut, sv, uv}`. These lists are independently computed, not passed to the compiler.

## Minimax law: the response is exactly the route/cut signature

List response values in the fixed replacement order `(0, 1, 2+)`.

At replacement `0`, a route has maximum cost zero exactly when every one of its edges is edited. A zero-scored route exists exactly when R(K) holds. Otherwise every route has an unedited unit-cost edge, so the optimum is `1`. At replacement `1`, the assignment remains all ones, and the optimum is `1`. At replacement `2+`, a route has score `2+` exactly when at least one of its edges is edited. Every route has that score exactly when C(K) holds; otherwise an untouched route still has score `1`. Consequently

\[F^{\max}_K(0)=\begin{cases}0&R(K),\\1&\neg R(K),\end{cases}\qquad F^{\max}_K(1)=1,\qquad F^{\max}_K(2+)=\begin{cases}2+&C(K),\\1&\neg C(K).\end{cases}\]

The four truth-value pairs yield four distinct complete responses, so these two native predicates characterize the exact compiled response classes at this assignment:

| Native condition | Response at `(0,1,2+)` | Number of scopes |
| --- | --- | ---: |
| Neither | `(1, 1, 1)` | 10 |
| Route, no cut | `(0, 1, 1)` | 4 |
| Cut, no route | `(1, 1, 2+)` | 6 |
| Route and cut | `(0, 1, 2+)` | 11 |

There are 15 scopes satisfying R: inclusion-exclusion on the three route edge sets gives `8 + 8 + 4 - 2 - 2 - 2 + 1 = 15`. Exactly four of them fail C: `{su,ut}`, `{su,ut,uv}`, `{sv,vt}`, `{sv,vt,uv}`. A scope with the three-edge route automatically hits both two-edge routes. For the first two-edge route to be included while a route remains untouched, neither edge of the other two-edge route may be selected; the symmetric argument gives the other two cases. Hence 11 scopes satisfy both predicates. The complete enumeration gives six cut-only scopes and ten scopes satisfying neither predicate.

## Capped sum law: route detection remains; the cut distinction disappears

At replacement `0`, the integer cost of a native route is the number of its unedited edges. The minimum is zero exactly when R(K) holds. Suppose R(K) fails. If K meets either two-edge route, its cost becomes one, and no route can have cost zero. The optimum is therefore `1`. The only nonempty K meeting neither two-edge route is `{uv}`; the two short routes still cost two and the long route also costs two. Its capped optimum is `2+`.

At replacement `1`, every native route has at least two unit-cost edges, so the capped optimum is `2+`. At replacement `2+`, every edge costs at least one and every route still has at least two edges, so the capped optimum remains `2+`, independently of the cut predicate. Therefore

\[F^{+}_K=(0,2+,2+)\text{ if }R(K);\quad F^{+}_{\{uv\}}=(2+,2+,2+);\quad F^{+}_K=(1,2+,2+)\text{ otherwise}.\]

| Sum-law response | Number of scopes |
| --- | ---: |
| `(0, 2+, 2+)` | 15 |
| `(1, 2+, 2+)` | 15 |
| `(2+, 2+, 2+)` | 1 |

## The two class partitions are incomparable

Losing the cut distinction does not make the entire sum-law partition a coarsening of the minimax partition. The minimax neither-class also splits: `{uv}` has constant sum response `2+`, while its other nine scopes have sum response `(1,2+,2+)`. Conversely, the sum-law route class merges minimax route-only and route-and-cut scopes. The exact intersection sizes are:

| Minimax class | Sum `(0,2+,2+)` | Sum `(1,2+,2+)` | Sum `(2+,2+,2+)` |
| --- | ---: | ---: | ---: |
| Neither | 0 | 9 | 1 |
| Route, no cut | 4 | 0 | 0 |
| Cut, no route | 0 | 6 | 0 |
| Route and cut | 11 | 0 | 0 |

## Every scope and its complete native response

All 31 nonempty scopes are listed below. This table records the post-construction audit; it is not an extra answer table used by the interactive reader. `yes` in R means that an entire route's edge set is a subset of K. `yes` in C means that K intersects all three route edge sets.

| Native scope K | R(K) | C(K) | Sum response | Minimax response |
| --- | --- | --- | --- | --- |
| `{su}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{ut}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{sv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{vt}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{uv}` | no | no | `(2+, 2+, 2+)` | `(1, 1, 1)` |
| `{su, ut}` | yes | no | `(0, 2+, 2+)` | `(0, 1, 1)` |
| `{su, sv}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{su, vt}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{su, uv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{ut, sv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{ut, vt}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{ut, uv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{sv, vt}` | yes | no | `(0, 2+, 2+)` | `(0, 1, 1)` |
| `{sv, uv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{vt, uv}` | no | no | `(1, 2+, 2+)` | `(1, 1, 1)` |
| `{su, ut, sv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, ut, vt}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, ut, uv}` | yes | no | `(0, 2+, 2+)` | `(0, 1, 1)` |
| `{su, sv, vt}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, sv, uv}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{su, vt, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{ut, sv, vt}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{ut, sv, uv}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{ut, vt, uv}` | no | yes | `(1, 2+, 2+)` | `(1, 1, 2+)` |
| `{sv, vt, uv}` | yes | no | `(0, 2+, 2+)` | `(0, 1, 1)` |
| `{su, ut, sv, vt}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, ut, sv, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, ut, vt, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, sv, vt, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{ut, sv, vt, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |
| `{su, ut, sv, vt, uv}` | yes | yes | `(0, 2+, 2+)` | `(0, 1, 2+)` |

## What the experiment establishes

The compiler had already constructed the complete response functions and their scope equivalence classes from native operation tables and reference propagation. This later native audit identifies those particular classes with path/cut predicates. The input supplied the directed topology and its scalar scoring calculation, as required to define the native problem; it supplied no scope classification, route/cut signature, or selected target. The method did supply the general intervention grammar and unary-response constructor. Thus the experiment derives this particular native behavioral classification within a fixed constructor; it does not infer an unrestricted ontology or an unrecorded history.

Equal signatures still do not identify native edits. Distinct scopes with a genuine replacement change different edge records even when the whole scalar score agrees. Exact native return must retain K. The scalar optimum and this signature do not specify a unique optimizing route.

The executable audit checks native path evaluation independently, then decodes the frozen compiled function incidence marks and verifies every stored scope and every compiled group membership. It imports only the independent native evaluator, not the compiler or reader. It checks all 93 scope/replacement combinations per model, including the alternate presentation, for 279 comparisons. Selection-source and model hashes are checked before these comparisons. No later query is selected, omitted, or replaced by this audit.
