# Independent review of the printable operating figures

## Scope and access limits

The reviewer was a separate model agent who authored the frozen native brief. The reviewer inspected `physical-figure.png`, `physical-triangle.png`, their visible instructions and readback formulas, and the already-known native data. The reviewer did not read the producer's report, baseline design, implementation source, another designer's notes, target outcomes, or producer verification output. Predictions were written before the corresponding placement instructions.

This review applies written, reproducible token-placement instructions and independently calculates their native consequences. No human or actuator physically moved a token. No browser event was executed. Thus this supplies an agent reading-and-decoding check plus independent executable mathematics; it supplies no human usability measurement or browser integration test.

The native states are subsets of E = {AB, BC, CD, DE, AC, BD, CE, AE} that are spanning trees on V = {A,B,C,D,E}. Every transition between two such trees is authorized. The purpose of each initial placement is AE present.

## Predictions and selected actions

Degree tuples below use the fixed vertex order (A,B,C,D,E).

| Placement | Initial selected edges | Token destination | Prediction made before placement instruction | Recovered selected edges | Predicted and checked degrees |
|---|---|---|---|---|---|
| 1, five-edge figure | AB, BC, CD, DE | BC, approximately (546,389) | Add AE, remove BC; preserve all other native memberships | AB, CD, DE, AE | (1,2,2,2,1) → (2,1,1,2,2) |
| 2, triangle figure | BC, AC, BD, CE | AC, approximately (482,293) | Add AE, remove AC; preserve all other native memberships | BC, BD, CE, AE | (1,2,3,1,1) → (1,2,2,1,2) |
| 3, repeated placement in five-edge figure | AB, CD, DE, AE; token at BC | CD, approximately (400,494) | Restore BC, remove CD; retain AE and every other membership | AB, BC, DE, AE | (2,1,1,2,2) → (2,2,1,1,2) |

The screen coordinates are measured against each 1000-by-800 PNG. The labels, rather than these approximate coordinates, identify the native choices. The first two destination choices were made by the reviewer from the printed open slots without seeing producer-selected outcomes.

For placement 1, the visible readback rule is T = {AB,BC,CD,DE,AE} minus the token's selected edge. Substituting BC yields {AB,CD,DE,AE}. Its edges form the path B–A–E–D–C. This gives an immediate independent check of connectivity and acyclicity, with four selected edges.

For placement 2, the visible rule is T = ({AC,CE,AE} minus the token's selected edge) union {BC,BD}. Substituting AC yields {BC,BD,CE,AE}. Its edges form the path D–B–C–E–A. The outside-cycle memberships BC and BD are retained explicitly; AB, CD, and DE remain absent. A's selected neighbor changes from C to E, although its degree stays one.

For placement 3, substituting CD in the five-edge readback gives {AB,BC,DE,AE}. Its edges form C–B–A–E–D. Restoring the previous gap BC is necessary: merely removing CD from the previously committed tree would violate the promise of a spanning tree. C's degree stays one while its selected neighbor changes from D to B.

In every selected action, AE is present afterward. The changed native state is the labelled edge subset itself. The operation is not merely a different drawing, a permutation of vertex labels, or a selection highlight.

## Reproducible physical instructions

Use one opaque token. For each initial figure, start with the token on AE. Lift the token, move it to the selected slot in the table, and place it there. The printed rule declares placement to be the commit event and lifting to be a preview during which the previous committed tree persists. For placement 3, begin with the token at BC after placement 1, then move and place it on CD. Read the new native edge set by the printed formula. Complete action records are in `operator-action-01.md`, `operator-action-02.md`, and `operator-action-03.md`.

These instructions are executable by a person using the printed page. The review records the instructions and their semantic consequences, not an observation of somebody executing the physical movements.

## Independent executable check

Run:

```sh
python3 operator-check.py
```

The program is self-contained and uses only the Python standard library. It does not read producer files. It checks that each recovered edge is a native potential edge, that the selected edge count is four, that union-find detects no cycle, that all five vertices are connected, and that the degrees and membership changes equal the predictions. It also checks all four printed destinations in the five-edge figure, both printed destinations in the triangle figure, and every distinct successive pair of allowed gaps within each figure.

Observed result: **PASS**. Three selected placements and six initial open destinations were checked. The exact output is recorded in `operator-check-results.json`.

## Defects found and corrected

The initially inspected five-edge figure stated that placing the token on f adds AE, removes f, and preserves every other membership. That statement is accurate for the first placement from gap AE; it is inaccurate for a later placement. For example, moving from BC to CD restores BC and removes CD while AE remains present. The reviewer reported this mismatch. The producer stated that the same issue had also been noticed independently and regenerated the image.

The reviewer re-opened the regenerated five-edge figure and verified the corrected sentence: “First placement: add AE, remove f. Later: add the previous gap edge, remove f.” The exact readback was unchanged. The inspected corrected image had SHA256 `47363b04c302a809629335841c5e5b76ad6e55b2e68afb4cc37921af930d8e28`. Placement 3 and the repeated-gap checks verify the corrected semantics independently.

The first inspection of the triangle also showed explanatory center text close to and partly crossing the AE slot and left edge. The labels, other slots, and exact readback were readable, and this did not prevent the selected AC action. This layout observation was reported separately.

The reviewer re-opened the regenerated triangle figure. Its center now reads “3-cycle” and “one gap”, with visible separation from the AE and AC slots and from the CE slot below. The previously observed overlap is resolved. The inspected regenerated image had SHA256 `2dd80d95ff5047f0a9ea8d454c61769cb785815f0e07298f8d6a482891b2f587`. The native labels, initial state, operating rules, and readback are unchanged.

## Prediction record

The tool-call sequence recorded the following SHA256 digests immediately after writing predictions and before recording their corresponding placement instructions:

| Prediction checkpoint | SHA256 |
|---|---|
| Before placement 1 | `beea39af124087e3ae8aafc273431b0cb2ab3336beba4235cc915b0b3ac1d44e` |
| Before placement 2 | `e99bb261835c0bbc00e3b4357ddfd55a72689a4e85ca3472393e89a282f8826f` |
| Before placement 3 | `931a2f871713b186ee3a750a4aec80101759c02b0a15505f4e6fdb8f1f878ca4` |

The current `operator-prediction.md` is the append-only combined record. These hashes identify the recorded versions; they are not an independently timestamped experimental protocol.

## Supported conclusion

On the two supplied starting trees, the reviewer could identify a permitted physical destination, predict consequential native changes and preserved relations, and decode the changed labelled tree from the printed rule. Independent code confirms the native legality of every printed open destination and the corrected behavior under repeated placement. These findings support the operability and mathematical interpretation of this physical construction on the inspected cases. They do not establish human learnability, performance, or an executed browser interaction.
