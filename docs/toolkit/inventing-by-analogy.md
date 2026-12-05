# Use a worked journey diagram to construct a native proof figure

A road diagram can teach a reader to follow arrows. That instruction has different consequences under an unrestricted travel law and a one-move pass. In the target subject, the designer wants the reader to find a legal sequence of deductions or token conversions that meets a stated goal. A point labelled by a single fact can hide whether several premises are available together. Arrows between facts can consequently suggest an impossible proof.

## Construct and read a figure

The [native input](../../tools/analogy_figures/tiles.json) gives a triangular road diagram, a worked endpoint reading and legal probes. The target has three raw tiles and a rule that turns one raw tile into one finished tile. It asks whether at least one raw and two finished tiles can coexist. Generate a diagram and use its printed start, field labels and arrow labels to find a native witness.

```sh
python3 tools/analogy_figures/draw.py tools/analogy_figures/tiles.json /tmp/turn-tiles.svg
```

With unrestricted travel the procedure discovers that a reader may follow a path. Starting at the point labelled `(3, 0)`, follow two `turn` arrows to `(1, 2)`. From the same native target, change the donor's `journey_law.maximum_moves` from `null` to `1` in a copy of the input and rerun. There are four points in either figure. The new figure has six arrows. The direct arrow from `(3, 0)` to `(1, 2)` carries the word `turn;turn`, which the reader can replay on the original tiles. A changed donor law has changed what a target arrow means while preserving the native witness.

Change only the target goal to `[2, 2]`. Three tiles can never meet both thresholds. On the certified domain of at most three tiles that goal is false everywhere. The compiler retains the raw count to tell which strict moves are possible and drops the finished count. Every reachable point is covered. On a different native subject, a negative reading needs the same closure and goal check; the simple absence of a drawn path is insufficient.

## What the construction derives

The full donor triangle admits the same endpoint readings under either travel law. Removing the direct shortcut distinguishes them. The search asks which query splits the candidate relational expressions. The worked probes and exact expression-equivalence checks recover finite path-following in one case and identity-or-one-arrow in the other. [Donor experiment and mathematical argument](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q185/Q185-resolution.md)

On the target, a candidate slot can omit a native quantity, give its presence or give its exact count. Merge states only when their goal answers agree and each labelled strict action is possible on both or neither. Where the action is possible, their successors must have the same visible description. These conditions let an entire displayed action word be followed from any state its starting mark denotes. The procedure constructs a chart and chooses an arrow relation on which the donor reading exactly agrees with reachability between chart values. The drawing includes one native action word for each displayed arrow. A diagram under these rules need not distinguish every history reaching a point.

Use the [generator](../../tools/analogy_figures/draw.py) on your own single target by editing the field names, starting vector, threshold goal and rule vectors. The supported laws are persistent Boolean addition of facts by componentwise maximum and natural-number rewriting by subtracting the required inputs and adding the outputs. Strict steps exclude unchanged native states. Token inputs need a provable finite bound from positive weights of at most three per field. Displayed pages admit at most twelve points. The given directed-map drawing vocabulary, oracle access, expression grammar, slot grammar and layout are real design inputs. A native solver can compute and draw these same reachable states directly. The donor's contribution is the warranted reading to preserve, which determines whether a displayed step must stand for a whole native derivation. On dense pages, inspect the rendered arrows and labels for collisions before using the page as a human-readable proof. [Persistent facts](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q185/generated/persistent.svg) · [Consuming resources](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q185/generated/consuming.svg)
