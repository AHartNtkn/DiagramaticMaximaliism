# Multi-Step & Nonlinear Premise-Driven Visual-Proof Synthesis

Exact, pure-stdlib claim-only synthesizer and independent verifier for multi-step planar geometric proof DAGs built strictly from declared premises.

- **16 native planar constructors:** affine/barycentric (`midpoint`, `affine`, `barycenter`), projective incidence (`join`, `meet`, `parallel`), metric-linear (`perpendicular`, `project`, `reflect`), and quadratic/conic (`circle`, `line_circle`, `circle_circle`, `line_conic`, `line_conic_linear`, `line_circle_linear`, `polar`).
- **Exact algebraic & stratum verification:** Checks DAG acyclicity, premise purity (rejecting post-hoc answer channels), sequential denominator and nonnegative-radicand totality across all strata via exact CAD/Sturm arithmetic, and exact $2^m$ minimal ambient-axiom support antichains (`fixed_DAG`, `semantic_claim`, `bounded_policy`).
- **Sharp obstructions:** Certifies strict depth separations ($k=2,3$ vs. $k=1$), constructor-family separations ($\mathcal{A} \subsetneq \mathcal{I} \subsetneq \mathcal{E} \subsetneq \mathcal{Q}$), cubic Galois obstructions, degenerate-stratum traps, and false-claim counterexamples.

## Usage

```sh
python3 -B engine.py evidence/probes/01-projection-depth2.json -o /tmp/proj.cert.json
python3 -B checker.py /tmp/proj.cert.json
python3 -B test_suite.py
```

See [`SCHEMA.md`](SCHEMA.md) for the exact request/certificate format and [`PROOFS.md`](PROOFS.md) for all separation and obstruction theorems.
