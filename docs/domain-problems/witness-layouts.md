# Choose a layout for derived witnesses

Given a finite symmetric irreflexive relation, suppose the task is to explain why two distinct states are related by pointing to an object they share. Which objects should the designer draw, and can a reader still recover the original relation from the drawing? The witness solver finds every smallest family of shared marks under that reading rule. The layout comparison draws each family as two straight-wire layouts and a dot matrix, then checks the resulting SVGs at a chosen resolution. [How the witnesses are derived](discovering-auxiliary-objects.md) · [What the renderer checks](diagram-quality.md)

Run from the repository root, choosing a new output directory.

```sh
python3 docs/domain-problems/witness_layouts.py build tools/examples/briefs/auxiliary-witnesses.json /tmp/witness-layouts
python3 docs/domain-problems/witness_layouts.py check /tmp/witness-layouts
```

Use `--against` to check a saved figure against the relation and witness requirement in a current brief.

```sh
python3 docs/domain-problems/witness_layouts.py check /tmp/witness-layouts --against tools/examples/briefs/auxiliary-witnesses.json
```

Reordering the state list and the corresponding rows and columns preserves the result. If a revised table relates `v00` and `v01`, the checker identifies that pair and reports that the saved subject had the opposite answer. A stronger requirement for a unique witness also requires a fresh check under that task. The command assesses the saved bundle as a whole. Individual results on a changed subject can still hold. Each figure is checked at its saved resolution.

Open `family-1/gallery/index.html` to inspect one witness family in all three layouts. Selecting a reading identifies the marks used to establish it. The state legend and source-level answers are in `readings.json`. To answer a positive source query, locate a single witness incident to both states. To answer a negative query, rule out each candidate witness by inspecting an absent incidence for at least one state. An unreadable incidence leaves the source answer open whenever neither argument succeeds. The source defines its diagonal to be false even though a state's row may contain several witnesses.

For the six-state input, both minimum families use four marks. In the first family, `s1` and `s3` (source states `v00` and `v02`) share `m1`. The rows for `s1` and `s2` share no mark. Following a wire through an incidental crossing onto another wire would give a spurious inference. The verified endpoint or matrix-cell readings decide these queries.

| Layout, for either family | Distinct source pairs readable at 2 SVG units | Incidental crossings | Inspection sites in figure |
| --- | ---: | ---: | ---: |
| Listed witness order | 15 of 15 | 20 | 12 segments |
| Reversed witness order | 15 of 15 | 28 | 12 segments |
| Dot matrix | 15 of 15 | 0 | 24 cells |

Add `--resolution 3` to the build command and choose a fresh directory. The two-unit strokes now fall below the declared threshold. Neither wire layout establishes any distinct source pair, while the dot matrix still establishes all fifteen. This compares the renderer's supported readings and incidental structure under an explicit display assumption. It supplies no measurement of human reading time.

To use another table, copy the example brief, replace the named states and square Boolean matrix, and keep the task `derive_auxiliary_objects`. The witness rule, minimum number of marks, and three candidate layout types define the search. The table determines the optimal supports. The renderer requires a nonempty right axis, so an empty relation with an empty optimal family ends with an explicit scope message. [Example brief](../../tools/examples/briefs/auxiliary-witnesses.json) · [Executable](witness_layouts.py)
