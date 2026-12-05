# Post-seal correction: control after-state caption

Completed UTC: 2026-12-05T17:01:47.930851+00:00.

The previous deliverable manifest had SHA-256 `58c19567f3b89983ba74beb3983e449ce69e7ea9a8bb8c29693d4840cbfd81a9`. Its exact bytes, the old renderer and the old after-state SVG/PNG are preserved under `post_seal_corrections/2026-12-05_control_after_caption/`. They are historical versions, not replacements of prediction evidence.

Only the after-state caption changed. It now reads: “The 56 fixed-anchor cells remain. The original probe cards were removed; one observation is restored below.” The before-state renderer branch and saved before-state drawing are unchanged.

The affected SVG differs from its preserved predecessor by exactly that one text-node substitution. It was rerendered with Inkscape, and the PNG was visually inspected for legibility and clipping. No other figure was rerendered. All existing top-level file hashes other than `render_control.py`, `control_after.svg` and `control_after.png` remained unchanged before this correction record and the later seal were written. In particular, all prediction evidence and the native ledger are unchanged.

The correction made zero native calls, decoded one cached native record for rendering, and performed one SVG build, one PNG render and one PNG inspection. Native investigation cost remains 59 requests, 58 distinct cells. Earlier accounting and replay reports remain historical snapshots of the previous seal. The existing `replayed/` files were not regenerated.

`POST_SEAL_CORRECTION_2026-12-05.json` records before/after hashes and bounded verification. `SEAL_02.json` identifies the explicitly later seal. The updated `DELIVERABLES.sha256.json` hashes current deliverables and the preserved correction history.
