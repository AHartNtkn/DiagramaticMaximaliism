# Compositional & Multi-Family Coupled Carrier Discovery

Pure Python standard-library engine and independent verifier for automatic heterogeneous factorization and cross-family coupled carrier discovery from opaque finite single-sorted and multi-sorted specifications (`engine.py` + `checker.py`).

## Core Capabilities

- **Heterogeneous factorization & exact lifting:** Automatically computes congruence lattices, subdirect-irreducible (SI) monoliths, direct/subdirect decompositions, relational lifting diagnostics (catching operation-compatible projections that destroy coupled relations), and cross-sort kernel descent (`structure.py`).
- **Multi-family carrier catalogue:** Synthesizes exact carriers across Boolean, Birkhoff/distributive chain lattices, universal matrix-affine & 1D $\mathbb{Q}$ rank-assigned affine spaces, compressed group permutation/orthogonal actions, and prime projective planes $\mathrm{PG}(2,\mathbb{F}_p)$ (`carriers.py`).
- **Table-free cross-family coupling & Pareto trade-offs:** Searches typed cross-family coupling primitives (`permute`, `matrix_action`, `affine`, `lattice`, `projective_linear`, `const`), proving strict factor-local vs. joint-coupling Pareto separations (e.g., 1D-vs.-2D $\mathbb{Q}$ three-cycle conflicts) and emitting certified obstructions (`coupling.py`).
- **Independent exact verification:** `checker.py`, `verify_carriers.py`, and `verify_coupling.py` never import the synthesis modules and independently re-verify every congruence, relational lift, local catalogue, cross-family coupling law, obstruction witness, and non-scalarized Pareto frontier using exact integer/rational/$\mathbb{F}_p$ arithmetic.

## Quick Commands

```sh
python3 tools/dm.py audit tools/engines/compositional_carriers/probes/symmetry_on_boolean.json
python3 tools/dm.py audit tools/engines/compositional_carriers/probes/greedy_cycle.json
python3 tools/dm.py test compositional_carriers
```

## References

- Mathematical proofs & scope boundaries: [PROOFS.md](PROOFS.md)
- Input & certificate schema: [SCHEMA.md](SCHEMA.md)
- Independent review record: [Archive review](../../../archive/docs/research/addressed/Q106.md)
