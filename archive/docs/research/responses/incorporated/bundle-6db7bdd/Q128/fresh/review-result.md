# Independent figure and native-meaning review

All reported findings are closed in the reviewed files. The final visual recheck inspected `01-fresh-handoff.png` and `03-law-and-intention.png`; the initial review inspected all seven PNGs.

- Figure 01 routes the long references above the calculation records. The two reported occlusions are absent, ordered ports remain visible, and the caption states that crossing reference lines do not join.
- Figure 03 identifies the illustrated scope as **Example K={su, sv}**. It does not assert an additional precommitted reader choice.
- The magenta target underline is explained as **desired whole value**.
- Report §8.3 now distinguishes the selected scope from the direct route: it includes `uv` in addition to the direct route's edges, and `uv` is not an edge of that route.
- Figure 07 uses the singular **1 distinct native scope**.

The independent executable `python fresh/verify_figure_marks.py` passes for the current generated files: **226 SVG binary sites** agree with the metadata and painted membership dots; **42 response-row outputs** agree with direct native path scoring, literal word edits, or constant-zero semantics. This checker imports neither compiler nor reader. Exact reviewed SVG/PNG hashes are retained in `review-result.json` and `figure-mark-verification.json`.

Report §8 is consistent with the native source and audits. Its claims correctly qualify minimality by the selected record, define a cut as a route-hitting set, restrict the path/cut classification to the initial all-1 assignment, state partition incomparability, and distinguish the new minimax target criterion from the original sum criterion. The committed native sources, frozen models, and sealed compiler remain unchanged.

The recorded browser evidence reports **53 reference endpoint/ordered-port checks**, each also sampling path-interior clearance, and **229 pairwise record-rectangle non-overlap checks**. The number 229 is not a count of path samples. This review inspected that result; it did not rerun the browser. Sampling is not a formal proof of continuous geometric clearance. The rendered-artifact inspection and scripted checks are not a human usability study.
