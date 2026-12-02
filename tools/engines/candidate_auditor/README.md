# Audit and compare finite diagram candidates

Supply a `q100.candidate/1` declaration or a bundle of candidates for comparison. Each declaration describes a finite rational model, the native expressions, reader observations and commands, postconditions, and any edits, symmetries or noise models to evaluate. The auditor enumerates the declared states. It reports which obligations hold and which pairs of designs are comparable on the chosen coordinates.

From the repository root, audit two candidates that trade compactness against display conditioning.

```sh
engine=tools/engines/candidate_auditor
python3 -I "$engine"/engine.py "$engine"/probes/04_coupling_conditioning.json /tmp/candidate-audit.json
python3 -I "$engine"/checker.py "$engine"/probes/04_coupling_conditioning.json /tmp/candidate-audit.json
```

The report covers native expression dependencies and enforcement, reachable behavior and trace discrimination, visual warrant and cue access, repair squares and lens laws, symmetry, rational noise, quantization and modality. A verified report may diagnose a defective candidate. A Pareto comparison concerns the alternatives supplied.

For a claim about a reader, inspect the observation and experiment policy. The E1 signature discards command/result correlations. Recovering all response-class facts requires reproducible experiments or access to the declaration. The A/L/E/U labels classify the declared postcondition pipeline. They do not establish a spatial locality theorem for arbitrary programs. Finite clearance and reachability also have different meanings from an open neighborhood in a continuous state space.

The checker recomputes the report. Producer and checker share parts of their semantic calculations. [Input and report schema](SCHEMA.md) · [Mathematical guarantees](PROOFS.md) · [Worked comparisons](PROBES.md) · [Checker scope](CHECKER_REVIEW.md)

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-eb4a082/Q100-resolution.md)
