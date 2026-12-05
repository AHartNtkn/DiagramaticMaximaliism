# Independent operator predictions

## Review conditions

The reviewer is a model agent who authored the native brief. Before this prediction, the reviewer inspected only `physical-figure.png`, its displayed instructions and readback rule, and the already-known native brief. No producer report, design notes, source code, target lookup, or verification output was inspected. This is a model-agent physical-diagram review, not a human usability test or a browser test.

## Prediction 1, frozen before the first placement instruction

Intent: make AE present, from T0 = {AB, BC, CD, DE}.

Chosen destination: the open slot labelled **BC**, centered at approximately (546,389) in the displayed 1000-by-800 image. The initial token is to be on AE. This paragraph identifies the chosen destination; it does not yet issue the placement instruction.

Predicted memberships: AE changes from absent to present; BC changes from present to absent. AB, CD, and DE remain present. AC, BD, and CE remain absent. Every native edge membership not named as changing remains fixed.

Predicted degrees, in the fixed vertex order (A,B,C,D,E):

- Initial: (1,2,2,2,1).
- After placement: (2,1,1,2,2).

Thus A and E each gain one incident edge, B and C each lose one, and D's degree stays at two.

Predicted invariants: the fixed vertex set and potential-edge set are unchanged; the selected native edge set has cardinality four, is connected, and has no cycle. Its A–E adjacency is direct. The resulting graph is the path B–A–E–D–C.

This prediction was written before a token-placement instruction was recorded.

## Prediction 2, frozen before the second placement instruction

The reviewer next inspected only `physical-triangle.png` and its displayed instructions. The displayed initial state is T1 = {BC, AC, BD, CE}; the intent remains AE present.

Chosen destination: the open slot labelled **AC**, centered at approximately (482,293) in the displayed 1000-by-800 image. The token is initially to be on AE. This paragraph identifies the chosen destination; it does not yet issue the second placement instruction.

Predicted memberships: AE changes from absent to present; AC changes from present to absent. BC, BD, and CE remain present. AB, CD, and DE remain absent.

Predicted degrees, in the fixed vertex order (A,B,C,D,E):

- Initial: (1,2,3,1,1).
- After placement: (1,2,2,1,2).

A loses AC and gains AE, so its degree remains one despite the change of its neighbor. C loses one incident edge, E gains one, and B and D retain their degrees and incident selected edges.

Predicted invariants: the fixed vertex set and potential-edge set are unchanged; the selected native edge set has four edges, is connected, and is acyclic. BC and BD, which the readback lists outside the depicted cycle, remain present. The resulting graph is the path D–B–C–E–A.

This second prediction was appended before the second token-placement instruction was recorded. The first prediction's pre-action SHA256 was `beea39af124087e3ae8aafc273431b0cb2ab3336beba4235cc915b0b3ac1d44e`.

## Prediction 3, frozen before a repeated placement

The reviewer re-inspected the corrected main figure, SHA256 `47363b04c302a809629335841c5e5b76ad6e55b2e68afb4cc37921af930d8e28`. It now distinguishes the first placement from later placements. Its exact readback remains unchanged.

Starting from the first selected result, T = {AB, CD, DE, AE}, the token is at BC. Choose the CD slot, centered at approximately (400,494).

Predicted memberships: restore BC and remove CD; retain AE and every other membership. Thus the predicted new T is {AB, BC, DE, AE}, the path C–B–A–E–D. The fixed vertex-order degree sequence changes from (2,1,1,2,2) to (2,2,1,1,2): B gains one, D loses one, and C changes its selected neighbor without changing degree. Connectivity, acyclicity, four-edge cardinality, and direct AE adjacency remain preserved.

The second prediction's pre-action SHA256 was `e99bb261835c0bbc00e3b4357ddfd55a72689a4e85ca3472393e89a282f8826f`. This third prediction is recorded before the repeated-placement instruction.
