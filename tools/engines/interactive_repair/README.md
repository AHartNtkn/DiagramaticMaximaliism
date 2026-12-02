# Certified Interactive Diagram Synthesis & Automated Defect Repair

Exact, pure-stdlib synthesis and automated defect repair engine across three declarative regimes:

- **Finite interactive diagrams (`q103.finite/1`):** Jointly diagnoses and repairs unwarranted visual cues, non-commuting linked-view repairs (including minimal view enrichment vs. alternative global retractions), observation-kernel collisions, and display-grid collisions—emitting a frontier of nondominated repairs or exact mathematical obstructions (`packing`, `observation_kernel`, `coupled_view_conflict`, `finite_exhaustion`). Includes [`lower_q100.py`](lower_q100.py) to export repaired candidates directly to `candidate_auditor`.
- **Continuous rational piecewise-linear widgets (`q103.pl/1`):** Exact rational Fourier–Motzkin synthesis and independent vertex-enumeration checking of continuous cue repairs, commuting view repairs, and affine rescalings over bounded rational polytopes.
- **Unrestricted affine chart rescaling (`q103.affine/1`):** Exact symbolic two-objective Pareto frontier (`grid_margin` vs. `task_radius`) over arbitrary rational affine maps $(A, b)$ inside a declared viewport, handling infinite frontiers and unattained rational suprema cleanly.

The finite example supplies states, observations, a projection and interaction policies. Read its certified repairs to determine when an edit should change the view or retain more information about its source.

## Repository-root example

```sh
d=tools/engines/interactive_repair
python3 "$d/engine.py" "$d/probes/finite_02_fiber.json" /tmp/dm-fiber.json
python3 "$d/checker.py" "$d/probes/finite_02_fiber.json" /tmp/dm-fiber.json
```

See [`SCHEMA.md`](SCHEMA.md) for the exact input/output contracts and [`PROOFS.md`](PROOFS.md) for all existence, minimality, and obstruction proofs.
