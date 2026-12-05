# Placement instruction 2

After freezing the combined `operator-prediction.md` at SHA256 `e99bb261835c0bbc00e3b4357ddfd55a72689a4e85ca3472393e89a282f8826f`, issue this reproducible instruction:

Place one opaque token on the AE slot of `physical-triangle.png`. Lift it; while lifted the committed tree remains T1. Move it to the center of the open AC slot, approximately (482,293) in the 1000-by-800 image, and place it there. This placement commits the edit.

The reviewer issued this written physical instruction and applied the printed readback rule. No physical token was moved by a human or actuator, and no browser event was issued.

## Independent readback

The printed readback is T = ({AC, CE, AE} minus {f}) union {BC, BD}. For the chosen f = AC, recover T = {BC, BD, CE, AE}. The printed outside-cycle information leaves AB, CD, DE absent. This matches the predicted native memberships.

Ordering the edges as the path D–B–C–E–A gives a direct native check: all five vertices are reached exactly once along a four-edge path, hence the selected graph is connected and acyclic. Degree counting gives (1,2,2,1,2) in vertex order (A,B,C,D,E).
