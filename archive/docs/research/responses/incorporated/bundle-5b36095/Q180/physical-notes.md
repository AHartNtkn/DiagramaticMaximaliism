# Physical diagnostic contracts

These inputs are finite, synthetic device experiments. Each `#` is a foreground
sample at one integer address. Each `.` is background. The physical command
uses four-neighbour adjacency of the sampled image, not connectivity inferred
from a label or a native relation. All coordinate arrays and renderer parameters
are in the input files; `python3 physical.py` reproduces the arrays and validates
the action witnesses.

`primitive_returns(case)` does not read `native`, `source_masks`, `source_paths`,
`renderer`, or a proposed defect. The native-name registration consists of the
supplied `anchors`. A selection returns a native identity precisely when its
registered anchor belongs to the physical mask selected. The returned
`footprint` is the full physical mask for flood selection, or the complete pixel
path for a contact-following gesture. This is an explicit interpretation of
physical actions, not a claim about unmeasured attention.

## Flood selection

The two source stencils are disjoint. Each consists of a 4-by-5 rectangular
region and a three-sample horizontal tip. Their tips end at x=9 and start at
x=11 on y=7, leaving source sample (10,7) blank. The renderer dilates each
foreground sample by one horizontal sample. Their two dilated tips therefore
both paint (10,7). The resulting band is one sample high. Both registered
anchors belong to the same four-neighbour foreground class.

A primitive action is one tap at any of the 450 sample addresses. A background
tap selects no native identity. A foreground tap selects the entire
four-neighbour foreground class of that address. Subsequent primitive actions
add their selected identities to the current selection; deletion is not in
this contract. Thus the original action image is exactly `{empty, {A,B}}`.
Selecting the singleton `{A}` is impossible with any number of these union-add
actions. This follows directly from their action image, without an attention
assumption.

The native task is to select the block of a public partition that includes A.
With partition `{{A},{B}}`, the foreground flood returns an invalid answer.
With partition `{{A,B}}`, the identical raster and physical action return a
valid answer. No claim is made that the identical picture can independently
tell these native partitions apart. The public native table supplies the
semantic distinction.

The redraw family translates only B's source stencil horizontally by integer
displacements 0 through 4. For displacement 1, the dilated tips are adjacent;
they still yield one foreground class. At displacement 2, at least one blank
sample separates them. The action image becomes `{empty,{A},{B}}`. This is the
first displacement in that finite family making a singleton flood possible.
The native shapes and named partition stay fixed. Both singleton selections
are then available in one action. Selecting `{A,B}` changes from one action to
two, so retaining cheap group selection and obtaining cheap singleton selection
are incomparable requirements when both count.

An additional permitted command `select_registered_name(A)` would select A in
one action on either drawing. Under that expanded contract the band creates no
unavoidable minimum-action penalty for the singleton task. No behavioral loss
is asserted when such a command is available.

## Contact following

In the original 21-by-21 raster, the foreground samples are x=2 through 18 on
y=10, and y=2 through 18 on x=10. These samples are the orthographic projections
of two separate source paths: W--E at z=0 and N--S at z=1. Source incidences
therefore give the matching `{{W,E},{N,S}}`. Their projected intersection is
not a native incidence.

A permitted contact-following gesture starts at a named endpoint, follows
four-neighbour foreground steps, and stops at the first different named
endpoint. From W, E, N, and S can each be reached in 16 steps. Returning E
respects the matching; returning N or S does not. The executable supplies a
shortest raw-coordinate path for each returned endpoint. The physical search
never asks whether a pixel is a crossing.

For the junction control, both source paths have z=0 and their common point is
a native incidence. All distinct port pairs are then natively connected. The
complete sampled raster stays identical; the two previously unsupported
continuations now respect the source relation.

The same-matching redraw places W and E at (2,6),(18,6) and N and S at
(2,14),(18,14), drawing two horizontal paths. Thus the redraw assumes endpoint
positions may change. It does not claim to preserve four fixed alternating
boundary ports in a single plane. Each native matched pair remains reachable
in 16 pixel steps and one complete gesture, while no unmatched pair is
reachable. Both source strands, all four native names, and the native matching
remain present.

Although the physical gesture admits arbitrarily long walks, its endpoint
image is computable by the supplied finite breadth-first search. Every
successful walk can lose repeated-vertex loops while retaining its endpoints
and its first-terminal condition. The resulting simple path has at most
`number_of_foreground_samples - 1` steps. Stopping search expansion at every
other named endpoint therefore discovers every attainable return.

Both original and repaired drawings admit a one-gesture correct W-to-E path.
The repair removes unsupported physical continuations; this fact alone does
not prove a lower optimum task cost or a measured error reduction. A policy
restriction, unresolved native ambiguity, or observed reader behavior would
be needed for that further conclusion.

## Reproduction and exact scope

The diagnostic generator makes five translated flood drawings, the unchanged
flood drawing with a different public native partition, and original,
junction-control, and repaired route drawings. Flood search enumerates all
450 seed commands for each drawing. Route search enumerates the image of all
finite first-terminal contact-following walks, retaining one shortest witness
for each endpoint. Render uncertainty is not left implicit: these experiments
use the specified integer grid, dilation radius exactly one, and exact
orthographic thresholding. A different sampling grid, renderer, or physical
action law requires a new input experiment.
