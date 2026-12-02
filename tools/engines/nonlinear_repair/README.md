# Nonlinear Continuous Interactive Repair & Topological Obstructions

Give a legal semialgebraic set, an ambient set of potential edits, and the permitted repairs, cues, or chart operations. The geometric retraction rules handle positive-definite quadratic levels and corresponding bands. Fold analysis also covers supported quadratic-in-one-variable plane curves. In the disk example, the output explains why dragging every point of the disk continuously onto its boundary is impossible and what removing the center permits.

## Core Capabilities

- **Topological retraction obstructions & minimal jump-locus repair:** Certifies split-inclusion homological obstructions proving no continuous global retraction exists (e.g., $S^1 \subset D^2$), synthesizes exact radial algebraic retractions on $M \setminus \Sigma$ with certified singular jump locus $\Sigma$ and rational Federer-reach safe collars, and separates algebraic Tier-$\mathsf{A}$ law absorption from finite piecewise-linear approximations.
- **Nonlinear view-commutation, folds & sheet enrichment:** Audits polynomial/quadratic view projections via exact Sturm/resultant discriminant chains, certifies fibre-ball commutation obstructions across fold singularities, synthesizes coarsest continuous refinements $(\pi, \pi \circ R)$ vs. signed branch enrichment, and proves exact conditions under which Euclidean $(x, \operatorname{sgn}(y))$ fails closedness.
- **Curved semantic cue repair & 2D/3D chart preconditioning:** Synthesizes warranted degree-2 quadratic cues on nested curved bodies alongside degree-1 linear impossibility proofs; solves exact centered diagonal viewport/grid optimization across 2D/3D curved walls—including certified unattained irrational ($\sqrt{2}$) and rational boundary-collapse suprema plus universal curved-wall grid obstructions.
- **Independent isolated verification:** `checker.py` runs standalone under `python3 -I` with zero imports from `engine.py`, `exact.py`, or `grid.py`, independently checking cleared-denominator polynomial identities, un-divided Sturm/GCD fold chains, exhaustive grid-box optima, policy-catalogue Pareto frontiers, and exact `INCONCLUSIVE` fallbacks outside the decided quadratic/curve classes.

## Repository-root example

```sh
d=tools/engines/nonlinear_repair
python3 "$d/engine.py" "$d/probes/01_disk.json" -o /tmp/dm-disk.json
python3 "$d/checker.py" "$d/probes/01_disk.json" /tmp/dm-disk.json
```

## References

- Mathematical proofs & scope boundaries: [PROOFS.md](PROOFS.md)
- Input & certificate schema: [SCHEMA.md](SCHEMA.md)
