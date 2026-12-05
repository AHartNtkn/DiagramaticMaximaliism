# Repeated placement instruction

After freezing `operator-prediction.md` at SHA256 `931a2f871713b186ee3a750a4aec80101759c02b0a15505f4e6fdb8f1f878ca4`, issue this reproducible instruction for the corrected main figure:

Starting with the opaque token at BC after action 1, lift it. The last committed state persists while lifted. Move to the CD slot at approximately (400,494) and place it there.

No physical movement or browser event was executed by the reviewer; this is a written physical-placement instruction and a symbolic application of the printed readback.

## Independent readback

The unchanged readback T = {AB, BC, CD, DE, AE} minus {f}, with f = CD, gives T = {AB, BC, DE, AE}. Compared with the previous T = {AB, CD, DE, AE}, it restores BC and removes CD. AE stays present. The corrected description of later placements is accurate.

The path C–B–A–E–D reaches every vertex without repetition. Degrees are (2,2,1,1,2) in order (A,B,C,D,E), as predicted.
