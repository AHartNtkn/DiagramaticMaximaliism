# Placement instruction 1

After freezing `operator-prediction.md` at SHA256 `beea39af124087e3ae8aafc273431b0cb2ab3336beba4235cc915b0b3ac1d44e`, issue this reproducible instruction:

Place one opaque token on the AE slot of `physical-figure.png`. Lift it; while lifted the committed tree remains T0. Move it to the center of the open BC slot, approximately (546,389) in the 1000-by-800 image, and place it there. This placement commits the edit.

The reviewer issued this written physical instruction and applied the printed readback rule. No physical token was moved by a human or actuator, and no browser event was issued.

## Independent readback

The printed readback is T = {AB, BC, CD, DE, AE} minus {f}. For the chosen f = BC, recover T = {AB, CD, DE, AE}. The printed outside-cycle information leaves AC, BD, CE absent. This matches the predicted native memberships.

Ordering the edges as the path B–A–E–D–C gives a direct native check: all five vertices are reached exactly once along a four-edge path, hence the selected graph is connected and acyclic. Degree counting gives (2,1,1,2,2) in vertex order (A,B,C,D,E).
