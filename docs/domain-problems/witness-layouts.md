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

## Compare representation and layout together

Use `compare` when the reader might prefer to inspect a direct answer, or when a family with extra marks might make a better drawing. This command draws the full symmetric adjacency table, every minimum shared-witness family, and the family with one witness for each positive unordered pair. The last family is included if it is larger than the minimum. Each representation goes through both straight-wire orders and the dot matrix at the same resolution.

```sh
python3 docs/domain-problems/witness_layouts.py compare docs/domain-problems/witness-layout-example.json /tmp/complete-witness-designs
```

Read `comparison.json` for the named-state legend, each design's source answers and evidence, the gallery paths, and the alternatives on each frontier. For the direct view the row and column axes are two copies of the same states. Either symmetric entry can establish the answer. A visible dot in a direct adjacency cell establishes a positive answer; it supplies no third object common to the two states. In a witness view a positive needs two visible incidences to the same mark. A negative needs one visible exclusion per candidate mark. In all views, `related: null` means that the display did not establish the answer. Add `--bundle /tmp/witness-layouts` when comparing a source for which a checked witness bundle already exists. The workflow checks applicability before reusing its structural result.

The five-state example has the triangle `a,c,d` and two further edges `b,c` and `d,e`. Its minimum family has three marks; the pair family has five. At resolution 2 the following four designs each decide all five positive and five negative pairs.

| Representation and layout | Positive pairs with a visible shared witness | Incidental crossings | Inspection sites | Most elementary readings needed to certify one answer |
| --- | ---: | ---: | ---: | ---: |
| Direct adjacency, matrix | 0 | 0 | 25 cells | 1 |
| Three witnesses, listed wires | 5 | 7 | 7 segments | 3 |
| Five pair witnesses, listed wires | 5 | 5 | 10 segments | 5 |
| Three witnesses, matrix | 5 | 0 | 15 cells | 3 |

The decision frontier requires every source answer. The shared-witness frontier additionally requires a mark the reader can point to for each positive answer. Within each eligible set the comparison minimizes crossings, sites, and the maximum number of elementary relation readings in a certificate. An elementary reading can itself require tracing several visible segments. These costs describe the figure and its checking procedure; human search times require separate evidence.

Within the three default layouts, omitting the larger family loses the five-crossing, ten-site design on both frontiers. Allow another layout for every representation to see whether that advantage persists.

```sh
python3 docs/domain-problems/witness_layouts.py compare docs/domain-problems/witness-layout-example.json /tmp/witness-designs-extra-order --order-by-support
```

The extra layout orders the right-hand marks by the mean row position of their incident states. Ties retain input order, and empty supports come last. The three minimum-family witnesses are now ordered `m1,m3,m2`. This drawing has **two crossings on seven segments**, decides all ten answers, and supplies a common mark for every positive. It dominates the five-witness drawing under all three costs. In the expanded comparison, the larger family contributes no new frontier point. The six-state example also gains no frontier point from its larger family under the default layouts. Neither comparison exhausts all witness families or layout orders. [Five-state comparison source](witness-layout-example.json) · [Six-state comparison source](../../tools/examples/briefs/auxiliary-witnesses.json)
