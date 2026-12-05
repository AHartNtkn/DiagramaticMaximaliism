# Post-encounter corrections

The original tools, instructions and figures remain unchanged. They are the evidence for what each reader actually received and used. This directory records two corrections made only after all four encounters were complete and sealed. Neither correction is credited as a pre-question capability.

## A: captions now fit their cards

`diagram-a.py` is the complete A instrument with complete caption wrapping and card heights adjusted to the wrapped text. All native operations, record keys, acquisition accounting, view controls, reordering and equality tracing are unchanged. The original renderer clipped captions after 110 characters and could draw shorter captions past the card edge; the reader recorded the visible overflow. The original native expressions and values remained readable.

`corrected-a-frames/` exports all 27 saved states with the corrected layout. States 000–005 remain byte-identical; later states have the corrected captions. These exports are explicitly later redraws, not the figures the reader saw. The new `redraw` command exports corrected figures without changing a historical state or requesting a native cell:

```sh
python3 release/diagram-a.py --work reader-a/work redraw --output-dir /tmp/q184-a-corrected-review
```

The output directory must be absent or empty. To reproduce historical pixels exactly, use the frozen original:

```sh
python3 instrument-a/diagram.py --work reader-a/work replay --output-dir /tmp/q184-a-historical-review
```

`verify_layout.py` compares every native row group across the original and corrected renderers, checks preservation of complete caption text, and asks Inkscape for the actual text bounds of a long-caption fixture. It makes no native requests:

```sh
python3 release/verify_layout.py
```

## B: export and render are separate actions

The B executable is unchanged. `export-copies` writes and logs complete copied records but does not render a new frame. Call `render --note` afterward when a frame is wanted. `README-B.md` is the complete corrected guide, with commands interpreted from the `instrument-b` directory. The historical guide remains alongside the frozen executable. The reader discovered this documentation discrepancy and used the already available explicit render action.

## Continue exploration in a separate copy

Keep the supplied history intact. To try either instrument, copy the complete unpacked directory and run the controls in that separate copy. Its future requests extend that copy's ledgers and are not part of the sealed trials. This complete example, run from the unpacked q184v4 directory, makes a separate workspace and displays two A views without acquiring anything:

```sh
q184_explore_dir="$(mktemp -d /tmp/q184-explore.XXXXXXXX)"
cp -a . "$q184_explore_dir/q184v4"
cd "$q184_explore_dir/q184v4"
python3 release/diagram-a.py --work reader-a/work view --views product:1:a0 sum:1:a0
```

The remaining A controls are documented in the original complete guide at `instrument-a/README.md`; use `release/diagram-a.py` for new actions in the copy. The completed A state has 39 charged requests and 217 remaining. To use B in the same copy, change into `instrument-b` and follow `../release/README-B.md`; its completed state has 44 charged requests and 212 remaining. The literal source tables are now included for independent verification, so continuing this published copy is exploration, not a new blinded trial.
