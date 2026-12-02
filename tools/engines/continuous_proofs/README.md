# Construct a geometric proof from continuous equations

State variables, parameters, equations, domain restrictions and the tasks to prove. The engine uses symbolic pullbacks, critical-point calculations and level sets to propose a geometry and proof for the supported families. The proposer uses SymPy.

Run from the repository root.

```sh
engine=tools/engines/continuous_proofs
python3 "$engine"/synthesize.py "$engine"/specs/quadratic.json --out /tmp/quadratic-proof
python3 "$engine"/checker.py "$engine"/specs/quadratic.json /tmp/quadratic-proof/certificate.json
```

Read the generated obligations and their verification alongside the rendered views. The implemented families include homogeneous two-variable mean graphs, three-variable probability constraints and conservative or damped quartic dynamics. A proof for a selected branch depends on its domain conditions. Failure to find a construction leaves other representations open.

[Specifications](specs/) [Python dependency](requirements.txt) [Mathematical results and limits](../../../archive/docs/research/addressed/Q57.md)
