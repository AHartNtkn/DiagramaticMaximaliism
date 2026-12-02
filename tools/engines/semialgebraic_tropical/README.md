# Build exact real cells and tropical subdivisions

Supply a list of jobs in the polynomial or lattice-support formats. Real-algebraic jobs use rational polynomials, variable orders, and sign or quantified conditions. Tropical jobs use exponents, lifting weights and, for signed patchworking, coefficient signs. The certificates describe the requested sign cells, projections, separating witnesses, or weighted polyhedral skeleton.

The example checks 23 jobs. The discriminant of the parameterized quartic vanishes both where the real root count changes and where only complex roots collide. Exact sign and root evidence distinguishes those regions. Zero-dimensional cells can also retain an isolated real point that sampling the surrounding regions misses.

From the repository root, run

```sh
engine=tools/engines/semialgebraic_tropical
python3 "$engine/engine.py" "$engine/data/world1.input.json" /tmp/curve-cells.json
python3 "$engine/checker.py" "$engine/data/world1.input.json" /tmp/curve-cells.json
```

Use the job schema for supported dimensions and projections. A tropical skeleton alone does not determine real topology at a specified parameter. A patchworking conclusion requires its sign, subdivision and parameter hypotheses. Production and validation both call the same algebra implementation.

[Input format](SCHEMA.md) · [Mathematical results and scope](../../../archive/docs/research/addressed/Q89.md)
