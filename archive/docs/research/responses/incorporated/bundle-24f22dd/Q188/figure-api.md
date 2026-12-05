# Primary figure API

Open `figure.html` directly in a browser. The only runtime dependency is that
browser. All functions are exposed as `window.Q188`; no network access is used.
The implementation was written against the independently supplied baseline
without reading the withheld native variants. The parent disclosed the variants
after implementation but before the first hash was recorded; therefore the
record is not a hash commitment preceding disclosure. No variant-specific edit
was needed. A later wording correction distinguished four inclusion-minimal
outcomes from the full set of authorized outcomes.

## Native encoding

The model is a JSON value with:

- `vertices`: distinct vertex-label strings;
- `edges`: distinct records `{id, ends: [u,v]}` for a simple undirected graph;
- `required`, `forbidden`: arrays of distinct edge IDs;
- `purpose`: the initial intended edge ID;
- `initialMask`: integer bit mask.

Bit `2**i` states membership of `model.edges[i]`. The baseline order is
`AB, BC, CD, DE, AC, BD, CE, AE`, so its initial mask is 15. Every value returned
by a getter is a deep copy. State masks are safe integers in `[0,2**m)`, where
`m` is the number of edges. Unknown IDs, repeated IDs and contradictory
restrictions are rejected. The pure enumerator permits up to 20 edges; the
figure uses eight. This limit is computational, not mathematical.

## Pure functions

All optional `model` arguments default to the baseline, not the currently
edited restriction set; pass `getModel()` to use the current restrictions.

| Function | Result |
|---|---|
| `validateModel(model)` | `{valid, errors}` |
| `validateState(mask, model)` | `{valid, connected, acyclic, edgeCount, degree, violations}` |
| `enumerate(model)` | Array of every legal native tree mask in ascending mask order |
| `minimalCompletions(mask, desiredEdge, model)` | Every legal completion with inclusion-minimal changed support, as `{mask, deltaMask, added, removed}` records |
| `deriveCycle(mask, desiredEdge, model)` | `{vertices, edges, unionMask}` in cyclic incidence order, or `null` if the desired edge is already present |

`minimalCompletions` and `deriveCycle` reject invalid starting states or unknown
desired edges by throwing an exception. `enumerate` rejects an invalid model.
The legality checker uses disjoint-set unions to verify connectivity and
acyclicity; it does not trust the cycle chart. The completion enumerator computes
changed supports from all legal states. Cycle construction independently finds
the unique tree path between the desired edge's two endpoints.

## Readback

- `getState()` returns `mask`, `edges`, `version`, `goalEdge`, `goalSatisfied`,
  native validity fields, and current `required`/`forbidden` arrays.
- `getModel()` returns the current model.
- `getChart()` returns `null` after a commit and otherwise a JSON record with
  `status`, `selectedEdge`, `baseMask`, `version`, `unionMask`, `cycleVertices`,
  `cycleEdges`, `minimalSupports`, `candidateMasks`, `eligibleRemovals`, and
  `blockedSlots`. Blocked charts also provide `reason`.

## Explicit actions

| Function | Native effect |
|---|---|
| `selectEdge(id)` | Selects an absent edge and derives a chart; T stays fixed |
| `commitRemoval(id, expectedVersion)` | Adds the selected edge and removes this eligible edge atomically; optional expected version rejects stale gestures |
| `setState(maskOrEdgeIDs)` | Validates and loads an explicitly supplied starting tree |
| `setConstraints(requiredIDs, forbiddenIDs)` | Applies restrictions only if the current tree satisfies them; clears undo history |
| `setConstraints({required,forbidden})` | Equivalent one-argument form |
| `reset()` | Restores the unconstrained baseline, initial state and selected AE |
| `undo()` | Restores the preceding state under the current restrictions |

Action functions return `{ok:true,...}` on success or `{ok:false,reason,...}`
on rejection. They update the same state and renderer used by pointer and
keyboard actions. On invalid input the committed state is unchanged.

## UI selectors for an independent operator test

- SVG source: `#gap-handle`.
- SVG target: `[data-slot="AB"]`, analogously for other cycle edges.
- Equivalent commit button: `[data-remove="AB"]`.
- Native edge selector: `[data-native-edge="AE"]`.
- Exact readback: `#state-readback`.
- Consequence preview: `#preview`.
- Native status: `#status`.
- Restriction inputs: `[data-required="AB"]`, `[data-forbidden="AC"]`.

The native state is unchanged during pointer motion. A drop within 31 SVG units
of an eligible slot commits; other drops cancel. SVG coordinates are converted
using the screen transform, so CSS scaling does not change the semantic choice.
Click and keyboard commit buttons provide exact alternatives to dragging.

The SVG has a fixed viewBox, but adapts to browser width. If an exceptionally
narrow viewport makes the slots difficult to distinguish, use the labelled
buttons. The figure claims exact discrete readback, not an exact measurement of
screen pixels or a continuous family of native intermediate states.
