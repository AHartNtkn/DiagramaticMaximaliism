# Guarded Multi-DAG & Ambient Dimension-Lifting Visual Proof Synthesis

Pure Python standard-library synthesizer and independent exact verifier for premise-driven stratum-guarded visual-proof covers and $2\mathrm{D} \to 3\mathrm{D}$ ambient dimension-lifting visual proofs (`engine.py` + `checker.py`).

## Core Capabilities

- **Guarded multi-DAG proof covers & guard non-leakage:** Synthesizes disjoint stratum-partitioned covers $\{(G_i, D_i)\}$ from premise-only guard vocabularies, enforcing syntactic/semantic guard non-leakage (rejecting conclusion-oracle guards), exhaustive coverage across degenerate boundary strata, branch totality, and exact conclusion identities.
- **Minimal ambient-axiom support antichains:** Computes exact global and branch-local minimal support tables, certifying both branch-wise axiom collapse (each branch needing strictly fewer axioms than any unbranched proof) and exponential $2^m$ minimal-support antichains.
- **Ambient dimension-lifting ($2\mathrm{D} \to 3\mathrm{D}$):** Lifts planar claims into 3D incidence and paraboloid/power-plane constructors (`lift_plane`, `paraboloid`, `power_plane`, `join_plane`, `meet_plane_plane`, `meet_line_plane`, `project_base`), certifying Desargues's ambient-theory separation against a verified 91-point $\mathbb{F}_9$ nearfield non-Desarguesian plane, quadratic-to-linear power-axis residual collapse, and strict depth collapse—bounded by persistent cubic Galois obstructions.
- **Independent exact verification:** `checker.py` independently checks guard non-leakage, disjoint coverage, sequential branch totality, symbolic identities, unpruned bounded-search exhaustion (`NO_COVER_WITHIN_BUDGET`), minimal-support antichains, obstructions, and finite incidence countermodels.

Supply premise objects, a semialgebraic domain, a claim, a constructor policy and a branch budget. The paraboloid example searches from the claim. The Desargues construction checks a supplied proof graph. A bounded exhaustion verdict rules out only the covers inside the specified policy.

## Repository-root example

```sh
d=tools/engines/guarded_3d_proofs
python3 "$d/engine.py" "$d/evidence/paraboloid_graph.request.json" -o /tmp/dm-paraboloid.json
python3 "$d/checker.py" /tmp/dm-paraboloid.json
```

## References

- Mathematical proofs & scope boundaries: [PROOFS.md](PROOFS.md)
- Input & certificate schema: [SCHEMA.md](SCHEMA.md)
