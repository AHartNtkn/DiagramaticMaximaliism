# Construct spatial proofs and repair nonlinear interactions

Supply a claim and primitive objects, or a system of geometric constraints. The independent checker verifies the resulting construction and its algebraic conditions. Both programs use the Python standard library.

| Given | Construct or check | Scope |
| --- | --- | --- |
| Symbolic points and incidences, or a cone, vertex and section plane | Find a spatial construction using intermediate incidences or tangencies. Return the construction graph, domain guards and exact proof of its conclusion. | Structural lemma patterns support central-incidence and quadric-section families. The rules for generating auxiliaries are supplied by the engine. |
| Positive-semidefinite quadratic inequalities and a common strict interior point | Construct a continuous retraction onto their intersection and certify a rational interior radius. | Includes unbounded intersections and linear constraints. The radius refers to the supplied center. |
| A cubic or quartic curve with a rational parametrization | Derive and check a generic inverse, verify real coverage and separate projection sheets at exceptional fibres. | The search covers prescribed parametrization and rational-event classes. |
| A simplicial inclusion or product of spheres inside its product of balls | Test homology and cup-product obstructions. For products, construct a radial retraction after a cut and prove the least possible cut dimension. | Failure to find a cohomological obstruction leaves the general retraction question open. |
| An ellipse, center, viewport, grid and finitely many labelled points | Derive feasible affine charts and compare their grid margins and conditioning. | Optimality is among the reported candidates. The universal positive-diagonal collision test applies to a fixed center on a central two-by-two grid. |

From this directory, run a claim that supplies neither auxiliary points nor a proof graph.

```sh
python3 engine.py evidence/01_claim_only_spatial_incidence.request.json -o /tmp/spatial-proof.json
python3 -I checker.py /tmp/spatial-proof.json --request evidence/01_claim_only_spatial_incidence.request.json
python3 test_suite.py
python3 run_probes.py --output /tmp/spatial-repair-probes
```

The incidence example constructs a depth-five proof. The sphere–cone section builds a depth-seven focal/directrix proof. Compression is conditional on reusable intermediate facts, shared subexpressions or symmetries. Inspect the reported guards before applying a diagram to a singular instance. `INCONCLUSIVE` is an unresolved input. Its check may validate individual annotations while making no existence claim. [Input and result formats](SCHEMA.md) · [Constructions and their guarantees](PROOFS.md)
