# Diagnose and repair a moving proof

Specify a real parameter, a legal domain, a claim, and what a constructed witness must establish. Give the constructors, possible guards and allowed extra premises. The solver cuts the parameter line into exact sign cells, including isolated algebraic points, and reports separately where the claim is false, construction fails, and a defined construction supplies the wrong witness.

For example, the claim can hold throughout an interval even though a midpoint formula divides by zero at one endpoint. The midpoint case below has three exact solutions. The learner can give up that endpoint, use one guard to switch formulas, or keep all states and introduce a total constructor. Each wins on a different resource. The checker reconstructs the successful programs, their losses and their required named premises.

Run from this directory with Python 3.10 or newer.

```sh
python3 engine.py probes/02_three_way_pareto.json -o /tmp/midpoint-repairs.json
python3 -I checker.py probes/02_three_way_pareto.json /tmp/midpoint-repairs.json
python3 -m unittest discover
python3 run_probes.py --output /tmp/dynamic-proof-probes
```

Read `diagnosis` for the failure, `drags` for a legal segment or its obstruction, and `frontier` for valid repairs with their coverage and costs. A rational segment can cross a failing irrational point midway. A failure in a different connected component cannot be reached from the chosen start. A `CERTIFIED` result can establish that no allowed repair exists. The checker's affirmative mathematical result has `claims_verified: true`.

For hypothesis repairs, the default `r1_candidates` policy compares inclusion-weakest successful restrictions. Set it to `"all_successful"` to include stricter restrictions that can trade extra domain loss for fewer premises. The `r1_maximal` field reports weakest hypotheses in both modes.

The executable handles a single real parameter and finite supplied constructor, hypothesis and guard vocabularies. A bound on program size defines the class of repairs. Exceeding an operational budget yields `INCONCLUSIVE`. The exact domain and Pareto order, strict evaluation at division holes, and the distinction between a false conjecture and a broken proof are specified in the [input format](SCHEMA.md) and [proofs](PROOFS.md).
