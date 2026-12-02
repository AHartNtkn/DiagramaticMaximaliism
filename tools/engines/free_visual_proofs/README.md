# Test what a visual construction proves

Supply a candidate construction, its premises, claimed observation, domain and optional ambient axioms. The engine searches for polynomial identities, support witnesses, or rational countermodels. The checker distinguishes a premise-driven theorem, a post-hoc display, an omitted stratum and an insufficient ambient substrate. For example, removing a boundary from the tested domain can make a displayed identity appear universal.

The executable handles affine coordinates with a planar bilinear form over its specified real domains, and a separate induction rule for integer rectangles. A positive verdict establishes the specified syntactic participation and proof obligations. Final coordinates alone cannot establish the historical origin of a constant or whether a geometric measurement was indispensable. An inconclusive search exits with status 2. Inspect the verdict of a successfully checked certificate to learn which diagnosis was proved. [Input and certificate formats](SCHEMA.md) · [Proofs and limitations](PROOFS.md)

Run from the repository root.

```sh
d=tools/engines/free_visual_proofs
python3 "$d/engine.py" "$d/probes/pythagorean_strong.json" -o /tmp/dm-visual-theorem.json
python3 "$d/checker.py" /tmp/dm-visual-theorem.json
```

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-eb4a082/Q99-resolution.md)
