# Keep a circle mark through motion and renaming

An interface lets the reader retain a phase on a circle. Moving through the subject must move the answer continuously. Renaming a subject point must rotate the *same* answer by its prescribed angle. This tool decides whether one persistent mark suffices. When it takes several, it constructs a display with the fewest distinct marks, along with the phase that a reader who selected one of them carries through each move.

## Try competing faces

From the repository root, build and check a design in a fresh output directory.

```sh
python3 tools/dm.py run joint_choices build examples/coupled.native.json /tmp/choice-both
python3 tools/dm.py check joint_choices examples/coupled.native.json /tmp/choice-both
python3 tools/dm.py run joint_choices trace examples/coupled.native.json /tmp/choice-both examples/coupled-return.query.json
python3 tools/dm.py run joint_choices read examples/coupled.native.json /tmp/choice-both face f:first:0 2/3 3/7
python3 tools/dm.py run joint_choices build examples/coupled-relaxed.native.json /tmp/choice-relaxed
```

Open `/tmp/choice-both/diagram.html`. At `v0` start with phase 0, follow `e:a:0` and rename backward. The native point returns to `v0` with selected phase 1/2. Repeat the sequence to recover phase 0. The two native face laws each admit a singleton when imposed alone. Imposing them together forces two persistent marks. In the relaxed source, one face traverses a loop once forward and once backward. This changes the required minimum to one. The expandable face rows in each diagram expose the winding equations and their lower-bound witnesses.

## Supply a subject

The input describes a connected, finite polygonal cell complex of dimension at most two. Its circle is measured in turns. Supply the following JSON fields, as in [the example](examples/coupled.native.json).

| Field | Meaning |
| --- | --- |
| `vertices` | Array of names. |
| `edges` | Records with `id`, `src` and `dst`. |
| `faces` | Records with `id` and a nonempty closed boundary walk of `[edge,sign]` pairs with signs ±1. Boundary order and parametrization matter. |
| `m`, `r` | The renaming group is cyclic of order `m`. One application rotates an answer by `r/m` turns. |
| `action` | Dictionaries `vertices`, `edges`, `faces` mapping each native cell to its renamed cell. Orbits have size `m`. All incidences, orientations and parametrized boundary words must be preserved. |

The `read` command accepts a vertex with no coordinates, an edge with one rational parameter in [0,1], or a face with radius and boundary parameter in [0,1]. It reports the roots as exact fractions of a turn, with approximate unit-circle coordinates. The `trace` command accepts a starting vertex, the initial index in increasing phase order, and a path of oriented edges and integer renamings. After the initial selection, it follows the actual retained mark. [Example trace](examples/coupled-return.query.json)

## Understand the minimum

A lift of each edge in the quotient by renaming has a phase shift. Following these shifts around each face gives an integer winding. Correcting edge lifts by whole turns must cancel every face winding simultaneously. The certificate provides the corrections at the reported minimum and rational combinations of the face equations proving that every admissible number is a multiple of that minimum. The checker reconstructs the quotient from the source, checks the equations, and checks the phase construction on native vertices, edges and face sectors. It shares the native parser and quotient compiler with the solver.

Taking all roots of the constructed power of the phase gives the displayed marks and the cover that remembers one selected mark. The minimum measures a fixed number of distinct persistent marks, or equally many covering-memory states per point with continuous equivariant readback. Its proof assumes this circle response law and free cyclic native action. Choosing the legal display medium or comparing interaction costs across different contracts requires further design information.
