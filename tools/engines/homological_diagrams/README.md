# Read homology and persistence from a simplicial complex

Give the vertices, edges or triangles that generate a finite simplicial complex, its filtrations, and the chains to query. Vertex positions and cover data are optional. The engine derives boundary maps and Betti numbers over the rationals and the two-element field, plus integral torsion in degree one, with cycles and boundaries that can be inspected in the complex. With a filtration, persistence distinguishes a feature present at one level from one surviving to another. The annulus example exposes the class of its hole. [Input grammar](SCHEMA.md)

Use the optional HTML command to explore the checked complex. The certificate concerns the supplied finite abstract complex and filtration. The drawn positions alone do not certify its topology.

Run from the repository root.

```sh
d=tools/engines/homological_diagrams
python3 "$d/synthesizer.py" build "$d/inputs/annulus.json" /tmp/dm-annulus.json
python3 "$d/checker.py" /tmp/dm-annulus.json
python3 "$d/synthesizer.py" html /tmp/dm-annulus.html /tmp/dm-annulus.json
```
