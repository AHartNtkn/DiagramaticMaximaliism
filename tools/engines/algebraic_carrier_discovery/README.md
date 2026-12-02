# Algebraic & Invariant-Driven Carrier Discovery

Structure-driven, pure-stdlib table-free carrier discovery engine and independent mathematical verifier that replace brute-force finite-pool enumeration with exact algebraic synthesis scaling cleanly to $|A| \in [2, 64]$:

- **Subdirect / congruence decomposition:** Polynomial-time separating subdirectly irreducible quotient extraction and exact necessary-and-sufficient relational lifting checks.
- **Four exact algebraic synthesis families** (all enforcing strict anti-one-hot compression $0 < d < |A|$ and full-domain Tier-$\mathsf{A}$ law absorption):
  1. Universal & compressed matrix-affine quotients over $\mathbb{Q}, \mathbb{F}_2, \mathbb{F}_3, \mathbb{F}_5, \mathbb{F}_7$;
  2. Birkhoff join-irreducible & Dilworth chain-decomposition $(\min, \max)$ lattice carriers with exact $M_3 / N_5$ obstructions;
  3. Compressed low-degree permutation and exact rational orthogonal/reflection carriers for finite groups (e.g., $S_4 \to 4$ strands, $D_6 \times C_2 \to 6$-port orthogonal) with exact prime-power cyclic obstructions;
  4. Synthetic planar-ternary-ring coordinatization of prime-order projective planes $PG(2, p)$ ($Fano$, $PG(2,3)$, $PG(2,5)$) with exact characteristic determinant / addition-cycle obstructions over $\mathbb{Q}$.

## Usage

```sh
python3 -B engine.py probes/s4.spec.json > /tmp/s4.cert.json
python3 -B checker.py probes/s4.spec.json /tmp/s4.cert.json
python3 -B -m unittest test_theory.py test_affine.py test_suite.py
```

See [`SCHEMA.md`](SCHEMA.md) for the input/certificate schema and [`PROOFS.md`](PROOFS.md) for all decomposition, synthesis, and tractability proofs.
