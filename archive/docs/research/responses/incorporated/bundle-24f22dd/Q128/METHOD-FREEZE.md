# Q128-03 method freeze — finite constraint alternatives and coherent incidence families

This file fixes the method, native input interface, purpose, resources, and applicability claim before an independent agent selects the fresh experimental subject. The file's SHA-256 will be recorded before that selection. No later experiment may change these definitions silently. Implementation defects may be fixed without changing the contract, with a change log.

## Native interface

A source JSON has these exact fields:

- `name`: a descriptive string, never a dispatch key.
- `variables`: ordered records `{name: string, values: [distinct string,...]}`. These are native finite coordinates, not picture axes supplied by the author. Each domain is nonempty.
- `constraints`: records `{name: string, scope: [variable-name,...], allowed: [[native-value,...],...]}`. Each is an extensional native relation; scopes have distinct variable names, and rows have the matching arity. The solution set `L` is all total assignments satisfying every relation.
- `focus`: one total assignment, as an object from variable names to native value strings. It must satisfy the constraints.
- `variation`: either `{kind: "valid_replacement", editable: [variable-name,...]}` or `{kind: "native_steps", editable: [variable-name,...], steps: [{from: assignment, to: assignment},...]}`. In the first case the native use permits any simultaneous replacement on editable coordinates whose completed assignment is legal. In the second, only the explicitly supplied directed steps are permitted; their endpoints must be legal and agree on noneditable coordinates. The allowed alternative set `S` is respectively the legal assignments agreeing with focus outside editable coordinates, or those reachable from focus using the supplied steps (including focus). The two meanings must not be conflated. No actual past history is supplied or reconstructed.
- `device`: `{max_scope: positive integer, allow_witness_ids: boolean}`. A native-coordinate chart may mention at most `max_scope` distinct native coordinates. Witness identifiers are a separately priced additional resource.

The fixed purpose is **coherent exploration of all allowed alternatives**: after any finite sequence of adding/removing coordinate pins, enumerate or select compatible native alternatives, recover a complete native witness if one exists, preserve the SAME selected alternative while moving among charts, compare it with focus, and determine which mixed coordinate selections are legal. This is one uniform purpose, not a supplied list assigning one task to each picture. Every pin context and every compatible native selection is covered. In valid-replacement mode, a completed difference is a licensed simultaneous edit; an atomic monotone edit certificate may be derived from the alternative set. In native-steps mode, an endpoint must be accompanied by a path of supplied native steps when a route is requested.

The source class is all explicit finite-domain constraint systems with the above semantics. The implementation need not be efficient for large sources; all enumeration counts and bounds will be charged. Human conversion from intensional mathematics to extensional tables must be documented, and checked independently in the fresh experiment.

## Fixed physical construction language

A chart is a finite incidence table. Its sites have two states, blank or marked. A row/column key is a native value or an explicitly decoded finite tuple; key size is charged. One selected alternative is indicated by a separate focus/selection marker, not by changing the meaning of the membership mark. The same rectangle/line painter is used for every source. There is no dispatch on subject names, constraint names, or mathematical genres.

For a nonempty native scope U, the chart's relation is `P_U = projection_U(S)`. A marked site at tuple t means exactly `exists s in S: s|U=t`. Charts use their shared native-coordinate identities as explicit equality links; mere matching glyph positions does not create a link. A chart with two coordinates can be laid out as a grid. For other widths, use a mechanical lexicographic tuple list. Native value order is an announced display convention, not a mathematical law.

The reconstruction of a chosen chart family is its NATURAL JOIN, with the same native coordinate assignment used at every incidence. The join interpretation and its checked equality with S are part of the emitted artifact. Selecting a chart tuple filters the SAME joint native assignment relation; never replace that relation by a product of independently selected marginals.

For an optional witness lift, create W consisting of complete alternative tuples, with reproducible row identifiers and a printed tuple key. Emit binary incidences `I_i(w,v) iff w[i]=v`. A full assignment is valid exactly when ONE w satisfies all selected incidences. This is a derived related domain and explicit quantified equality binding, not a free opaque tuple oracle. Charge W rows, tuple keys, incidence sites, and witness-ID comparisons. A witness lift is allowed only when `allow_witness_ids` is true. It is a universal constructive fallback, not a minimum-cost claim among all conceivable graphics.

## Family synthesis and stopping

1. Enumerate L from native constraints, then derive S using the declared variation semantics. Record native witnesses and a supplied-step path for every reachable endpoint when applicable.
2. Derive exact independent product factors by testing full tuple factorization, not pairwise marginals. This determines which differences can vary independently. Report the unique finest independent partition, with proof/check. It is interpretive evidence; native-chart optimization still compares every allowed scope, including those crossing factors.
3. Enumerate EVERY nonempty native-coordinate scope of size at most k. Compute its projection from S. For every ghost z in the full native product but outside S, a scope excludes z exactly when its projection lacks z|U.
4. Find every minimum-cost chart family whose excluded ghosts cover all ghosts and whose scopes cover every nonconstant native coordinate needed to identify a selected native assignment. Primary chart cost is the number of binary relation sites, `product(|D_i| for i in U)`, plus `len(U)` native-coordinate header registrations. Record a cost vector (sites, headers, chart count) and use total sites+headers only for the declared primary comparison. Ties are retained. Explicitly priced labels, focus markers, input/source examination, selection reading, and family construction remain separate lifecycle costs.
5. If successful, check `S == natural_join(P_U)` for the whole family, retain an ablation witness for every essential chart, and return a STOP certificate for the fixed purpose. It covers all pin contexts and all finite updates by a reconstruction/induction proof, not a predetermined picture checklist. Reader protocols work directly from displayed incidence marks and decoded keys; no uncharged native membership oracle is allowed.
6. If no native-coordinate family succeeds, return a ghost surviving ALL admissible charts. It is a concrete missing legality/repair question; S and S∪{z} have the same admissible chart tables. Derive the least-width larger native scope excluding that ghost, with its site price. If witness IDs are allowed, construct the common-witness lift and issue a new checked STOP certificate for that extended family. Otherwise report the missing resource/premise instead of claiming completion in the unavailable language.
7. When requested by the fixed exploration purpose, derive a one-argument edit certificate for a selected focus and alternative: in valid-replacement mode, recursively split their endpoint interval using another legal S member until no intermediate member exists. Each leaf is an indivisible constraint-valid simultaneous patch. This is a derived argument, not an extra permanently necessary view: a complete S family can compute it. In native-steps mode use a supplied-step path instead. Cost and any caching are reported separately.

## Required finite experiments

- All native source tables, focus and edit semantics must be explicit and independently checked against the originating mathematics.
- Show actual figures, a native witness read from their marks, a same-witness selection transfer, and a false joint reading that passes each chart separately when an equality link or common witness is broken.
- Include one lawful change of source or use changing product factors, required chart scopes, necessity of a witness lift, or legal edit conclusions.
- Include a successful native-coordinate family and either a failed native-coordinate family with checked repair or another exact obstruction example. The fresh subject is not required to realize every branch; independent controls may supply the rest.
- Compare the identical hand-designed construction, all eligible native-chart families (exact optimization), and a direct full native solution table/constraint evaluation under the same declared label/site and query costs. A copied authored family can tie use costs; no universal discovery speedup is claimed.
- Freeze this file and the native schema BEFORE an independent agent selects the fresh subject. The fresh agent may choose any non-permutation, non-lattice, non-matching finite constraint subject within this interface; no winning chart scope, witness mapping, or factor partition may be supplied in its input.

## Scope safeguards

The method supplies an incidence-table language and an all-pin/alternative-exploration purpose. It does not infer an intrinsic human purpose from arbitrary mathematics, optimize arbitrary geometry, infer temporal permission from validity, or recover lost actual histories. Its STOP conclusion concerns the declared native models, variation law, purpose, complete source evidence, and observations. Additional displays cannot add information once the whole alternative relation and selected native assignment are exactly recoverable; their value must be priced as easier reading or supplied as one-off arguments.
