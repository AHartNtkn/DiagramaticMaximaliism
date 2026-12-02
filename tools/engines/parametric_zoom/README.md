# Build quotient views with access to their fibres

Give a finite group or ring table, poset or labelled transition system as a JSON object with `id`, `kind` and `source`, then use `synth.py --input` to generate a hierarchy. The certificate describes the quotients, maps and fibres and records which queries survive each reduction. Use a source-level query when a coarse class contains several distinguishable answers.

The example builds a collection of hierarchies and parameterized schematics. Schematic induction uses specified rules for rectangular shells, cyclic graphs and their products, cubes or path swaps with affine size parameters. The finite hierarchy interface accepts fresh sources. Agreement on a few preview sizes is insufficient to validate a schematic at all sizes.

Run from the repository root.

```sh
d=tools/engines/parametric_zoom
python3 "$d/synth.py" --output /tmp/dm-zoom.json
python3 "$d/checker.py" /tmp/dm-zoom.json
```
