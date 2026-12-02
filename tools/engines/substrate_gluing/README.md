# Check when local diagram coordinates fit together

Describe local pieces, the points to identify on each seam, their coordinate maps, and the readings to preserve. Inputs can also specify chart transitions around cycles, candidate coordinate changes, or linked views with update rules. The output records which objects remain distinguishable and how the requested readings and separation margins behave after gluing.

The example constructs an order view and a simplex view joined along their seam, then checks the comparison of layouts. The reported normalized margin rises from 1/2002 to 1/4 under one supplied change of coordinates. The generated input collection also includes loops whose composed transitions have nontrivial holonomy.

From the repository root, run

```sh
engine=tools/engines/substrate_gluing
python3 "$engine/worlds.py" --out /tmp/gluing-inputs
python3 "$engine/engine.py" /tmp/gluing-inputs/world1_order_simplex.json --out /tmp/gluing-result.json
python3 "$engine/checker.py" /tmp/gluing-inputs/world1_order_simplex.json /tmp/gluing-result.json
```

Local agreement on a seam does not establish a single global coordinate frame. A loop can return to the starting piece in different coordinates, and identifications can collapse distinctions needed by a cross-piece task. The comparison concerns the supplied pieces, transitions, candidate layouts and reader.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q81.md)
