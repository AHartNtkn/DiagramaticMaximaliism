# Discover sparse polynomial nonnegativity proofs

Give a rational polynomial and its variables, with domain all real tuples or the nonnegative orthant. The search uses the Newton support to find circuit decompositions whose nonnegativity follows from weighted arithmetic–geometric mean inequalities. It also searches supported polynomial and rational sum-of-squares forms and rational counterexamples.

The example proves nonnegativity of the quartic by a circuit certificate. Its exponent (2,2) is the midpoint of (4,0) and (0,4), so the two positive outer terms bound the negative inner term. The certificate includes the original polynomial, the decomposition, and exact coefficient checks.

From the repository root, run

```sh
engine=tools/engines/sonc_proofs
python3 "$engine/synthesizer.py" --expression 'x**4 + y**4 - 2*x**2*y**2' --output /tmp/polynomial-proof.json
python3 "$engine/checker.py" /tmp/polynomial-proof.json
```

A successful certificate proves the stated inequality on its domain. A negative rational value refutes it. An unknown result leaves both possibilities open. An impossibility claim about a particular certificate cone requires its own checked separating witness.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q70.md)
