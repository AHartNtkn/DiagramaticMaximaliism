# Derive a dictionary between native views

Use this engine when a selection in one subject needs a reading in another and you know which native laws the translation should preserve. It returns every dictionary compatible with those laws and any independent observations. For two selections it reads both through the same dictionary. The HTML reader shows the native records supporting each answer.

From this directory, run

```sh
python engine.py derive examples/requirements.json /tmp/dictionaries.json --html /tmp/dictionaries.html
python engine.py check examples/requirements.json /tmp/dictionaries.json
python -m unittest discover
```

## Select across two views

**Prerequisites and native state tables.** In the example, completion requires both left and right records. The target provides five named states, two operation tables, and two constants. Neither operation has a supplied semantic role. The engine checks the lattice laws under each choice of roles. From the tables it derives the Boolean tests that can read a record, then matches their implication order to the prerequisites. Selecting the left and right records gives either (linen, ink) or (ink, linen). Their meet is always bare and their join is always both. The HTML reader shows the truth set of each test and its native threshold. [Input](examples/requirements.json)

Change the source by adding `"anchors": [{"record":"left", "state":"linen", "value":true}]` when you can independently establish that fact. A single dictionary survives and the left selection denotes linen. The optional `inspection` section lists probes you can actually perform and the selections to resolve. Before choosing an answer, the engine derives the least worst-case total cost of resolving their joint reading, or exhibits two indistinguishable dictionaries with different answers. Predictions under a hypothetical dictionary do not supply an observation.

Use `kind: lattice_unoriented` with exactly two binary operations and two named constants. Each table uses the row and column order in `native_algebra.elements`. If the roles are known, use `kind: lattice` with a `lattice` object containing `elements`, `bottom`, `top`, `meet`, and `join`. A prerequisite pair `[a,b]` means that b requires a. The default faithful mode asks for exact prerequisite implication and collectively distinguishes all native states. With `mode: directional` each dictionary gives the least native state satisfying a selection and reads the records true at each state. These two operations form an adjunction. Distinct records or states may receive the same reading.

**Meeting points and native vertices.** The route example supplies complete pair-meeting information for three abstract points, together with adjacency on five native vertices. From adjacency, the engine constructs the edges as unordered adjacent vertex pairs and tries each injective translation preserving and reflecting meeting. The two consecutive junction selections have ten possible ordered native answers. Each junction separately can be any of five vertices. Most of the 25 separately plausible combinations never occur together. Open any dictionary in the reader to see its edges and their actual intersections. Removing the final target adjacency leaves four dictionaries. [Input](examples/route.json)

In a graph source, anchors name a source `point` and two `endpoints`. An independently observed triple can be added to `triple_observations` as `{"points":["a","b","c"], "value":true}`. An optional inspection uses the id of an existing `query` and a list of probes with a `name`, three distinct `points`, and an optional positive integer `cost`. An unanswered probe changes the available experiment. An observed answer constrains the dictionaries. The source can also be studied on its own using the clique-partition and full triple-table reconstruction functions. [Graph implementation](graphs.py)

## Resolve a dictionary using a drawing

Three anonymous edge marks meet in pairs. The native graph includes both a triangle and a three-edge star. Either component can account for the marks. Suppose a second drawing is independently known to depict precisely this entire connected edge selection, allowing subdivision. Its vertex disks and incident ports are legible, although none is labelled with a native identity. Read the drawing and apply the measurement to the surviving dictionaries.

```sh
python displayed_graph.py examples/concurrence.json examples/triangle.svg
python displayed_graph.py examples/concurrence.json examples/star.svg
```

The redraw engine counts disks and ports in the actual SVG. On a connected routed graph the independent cycle count is `1 + ports/2 − disks`. Splitting one segment adds two ports and one disk and leaves this count unchanged. For each candidate dictionary, the selection engine independently computes the nullity of the binary incidence matrix of its translated edges. Only matching dictionaries survive. The diagram must show the same whole selection. Applying the census to the entire disconnected native graph, or to an unrelated display, would supply a different observation. [Drawing contract](../redraw_inspections/wire_census.py) · [Source and selections](examples/concurrence.json) · [Run the workflow](displayed_graph.py)

| Display | Measured disks, ports | Independent cycles | Surviving dictionaries | Joint endpoint reading |
| --- | --- | --- | --- | --- |
| [Triangle](examples/triangle.svg) | 3, 6 | 1 | 6 of 12 | Any permutation of x, y, z |
| [Star](examples/star.svg) | 4, 6 | 0 | 6 of 12 | (s, s, s) in every dictionary |

An unlabelled triangle gives no way to name its three edges. Add an independently observed anchor mapping source a to edge xy and two triangle dictionaries remain. Also observing b on edge yz leaves one. The a-to-xy anchor conflicts with the star drawing and yields zero. The inspection resolves the shared center before any naming decision in the star case. [Worked checks](test_view_dictionaries.py)

## Scope and checks

The applications supply different native data and share a decision rule. Keep the complete candidate interpretation until the last joint reading. A property holds with certainty only if every surviving candidate grants it. An inconsistent source gives zero candidates. A missing endpoint in a graph readback is explicit. The source selects the lawful interpretation class, query and independently observable probes. Inferring these conditions from a field description is a separate design decision. Graph enumeration can require one trial per injection into native edges. Lattice role search covers four operation/bound permutations and matching can still grow factorially. Least-cost adaptive planning can visit exponentially many subsets of candidates.

The checker recomputes the full JSON result using the same producer. The separate test suite compares all native dictionaries and witness pairs for the three-point route against a four-vertex path enumeration on all 1,024 five-vertex graphs. It also exercises the fork example, a changed source with no solution, and the anchored and role-oriented interfaces. [Independent checks](test_view_dictionaries.py) · [Derivation, proofs and larger replay](../../../archive/docs/research/addressed/Q158.md)
