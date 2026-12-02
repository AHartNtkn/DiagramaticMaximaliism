# Check curvature, holonomy or symplectic dynamics

Supply an oriented mesh with rational triangle angles or square faces and optional transport loops, or a sequence of supported rational phase-space maps in dimension two or four. Meshes and maps can share one input. The checker can bind its calculations to that input.

Run from the repository root.

```sh
engine=tools/engines/curved_symplectic
python3 "$engine"/synthesizer.py "$engine"/inputs/holdout.json --out /tmp/curved-certificate.json
python3 "$engine"/checker.py /tmp/curved-certificate.json --input "$engine"/inputs/holdout.json
```

The certificate records exact geometric data such as angle defects, transport around specified loops and the effect of each supported map on the symplectic form. A determinant or area check alone cannot establish symplecticity in dimension four. The mesh result concerns the given combinatorics and angle geometry. The checker derives compatible face scales from the supplied angles and verifies shared edge lengths. Loop and map claims require the hypotheses in the schema.

[Mesh and map contracts](SCHEMA.md) [Mathematical results and limits](../../../archive/docs/research/addressed/Q84.md)
