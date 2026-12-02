# Compile and inspect an algorithm execution

Supply an executable JSON specification with state, legal steps, invariants, display maps and a termination measure. Select one declared example or pass a fresh JSON input with `--input`. The compiler can choose actions under the selected policy or read an action list with `--actions`.

Run from the repository root.

```sh
engine=tools/engines/algorithm_geometry
python3 "$engine"/compiler.py --spec "$engine"/specs/gcd.json --example 0 --out /tmp/gcd-run.json
python3 "$engine"/checker.py --spec "$engine"/specs/gcd.json --run /tmp/gcd-run.json
```

The run records states, actions, invariant and measure checks and the result certificate. Inspect the supplied specifications for Bézout coefficients, integer flow, sorting or deferred acceptance. The input author supplies the execution and drawing rules. One verified run establishes facts about that execution. An invariant or termination argument for every input needs its separate proof.

[Example specifications](specs/) [Mathematical results and limits](../../../archive/docs/research/addressed/Q76.md)
