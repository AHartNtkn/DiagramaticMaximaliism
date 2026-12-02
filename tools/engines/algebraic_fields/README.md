# Check a realization over an ordered algebraic number field

Specify a real number field by an irreducible polynomial and a rational interval selecting one root. Supply a geometric or matrix claim over that field and its data, for example a pencil and a proposed feasible point, or projective points and the triples that must be collinear.

Run from the repository root.

```sh
engine=tools/engines/algebraic_fields
python3 "$engine"/synth.py "$engine"/data/blind-input.json /tmp/field-bundle.json
python3 "$engine"/checker.py /tmp/field-bundle.json --input "$engine"/data/blind-input.json
```

Read the sign, inertia, determinant, metric or face certificate for each case. A positive-semidefinite factorization at the given point certifies feasibility of that pencil. A realizability witness in the selected field gives an upper bound on the field required. Minimality and rational impossibility require their own obstruction. The arithmetic supports the degree and coefficient formats in the schema (field degree 1–6).

[Case formats](SCHEMA.md) [Explorer](explorer.html) [Mathematical results and limits](../../../archive/docs/research/addressed/Q93.md)
