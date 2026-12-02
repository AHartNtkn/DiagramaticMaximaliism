# Search for an auxiliary construction for a claim

Give a claim in the supported real-algebraic, counting/tiling or linear-incidence language, including its hypotheses and conclusion. The proposer searches its construction rules for proof steps. The example asks for the arithmetic–geometric mean inequality on two nonnegative variables. The proposer uses SymPy.

Run from the repository root.

```sh
engine=tools/engines/auxiliary_proofs
python3 "$engine"/engine.py "$engine"/claims/example.json --output /tmp/auxiliary-proof.json
python3 "$engine"/checker.py /tmp/auxiliary-proof.json --claim "$engine"/claims/example.json
```

Inspect the auxiliary objects, proof steps and geometric representation in the output. Check against the original claim to bind its variables and conclusion. Search is limited to the implemented rules and bounded candidates. An unsuccessful search leaves the claim undecided.

[Claim example](claims/example.json) [Python dependency](requirements.txt) [Mathematical results and limits](../../../archive/docs/research/addressed/Q62.md)
