# Choose a mathematical method

Start with the object or relation that is specified and the judgment someone needs to make. If a method takes a projection, a reading vocabulary, a proof grammar or a reader model as input, that choice is still the designer’s responsibility. The engine documentation gives the native input, an example, and the scope of the answer. Four combinations of subject and task also have an executable [design brief](domain-problems/brief.md).

## Discover what to draw

| Given | Designer’s decision | Method and guarantee |
| --- | --- | --- |
| Finite operations, relations and maps between sorts | Which distinctions, coordinates or factors are recoverable from the tables? | [Structure discovery](../tools/README.md#discover-structure-in-finite-models) derives cuts, congruences or orbits under explicit tests. [Finite substrate synthesis](../tools/substrate_synthesizer/README.md) compares candidates in a fixed vocabulary. |
| Finite tables together with observations the reader needs | Which quotient retains enough information? Would a different medium make it easier to read? | [Task-conditioned discovery](../tools/engines/task_carrier_synthesis/README.md) computes congruences and scores candidates under a declared reader. [Coupled carriers](../tools/engines/compositional_carriers/README.md) tests factors and relations between sorts. |
| Rational polynomial equations, constraints and operations | Can states be represented with fewer coordinates, or should states related by an action count as one object? | [Continuous carrier discovery](../tools/engines/continuous_carrier_discovery/README.md) constructs and checks supported parameterizations and quotients. A failed production excludes only its stated class. |
| A subject and a candidate geometry | Which laws become automatic, and which still need explicit enforcement? | [Law absorption](../tools/engines/law_absorption/README.md) demonstrates forward checks on built-in examples and accepts new inputs for inverse law recovery in its specified classes. [Spatial primitives](../tools/engines/spatial_primitives/README.md) tests whether named operations can act geometrically in the declared media. |
| A proposed diagram for each size of an indexed family | Which assertions survive all sizes? | [Parametric families](../tools/engines/parametric_families/README.md) checks supported symbolic rules and can give the first failure. [Parametric diagrams](../tools/engines/parametric_zoom/README.md) describes the inputs for schematics and quotient views. |

## Make an inference visible

| Given | Wanted | Method and guarantee |
| --- | --- | --- |
| A finite predicate table, a rational symmetric matrix or a finite map with edits | A figure whose face incidence, residuals or fibres answer the task | [Refinement diagrams](../tools/refinement_diagrams/README.md) constructs and checks the corresponding diagram. The [implication example](domain-problems/implication-geometry.md) explains how containment proves the claim on the given model. |
| A claim and premises | A figure and a sequence of warranted inferences, or a counterexample | [Auxiliary constructions](../tools/engines/auxiliary_proofs/README.md), [structural lemmas](../tools/engines/lemmatized_proofs_repair/README.md) and [guarded constructions](../tools/engines/guarded_3d_proofs/README.md) search different grammars. [Visual counterexamples](../tools/engines/visual_counterexamples/README.md) constructs refuting instances in supported classes. [What counts as a visual proof](domain-problems/visual-proofs.md) |
| A candidate visual proof and a parameter the reader can move | Determine where the inference holds, fails, or needs repair | [Free theorems](../tools/engines/free_visual_proofs/README.md) checks dependence on premises under a stated policy. [Dynamic proof repair](../tools/engines/dynamic_proof_repair/README.md) distinguishes a reachable failure from one outside the starting component. |
| An attainable convex set or a proposed mixture of transformed states | Membership evidence for an included target or a separating witness for an excluded target | [Mixtures of symmetries](domain-problems/mixing/README.md) gives an interactive rational construction. [Comparison geometry](comparison-geometry.md) states when a finite family of readings suffices. |
| A polynomial, distance constraint, incidence problem or proof net in a specified formalism | An exact certificate specialized to the claim | [Polynomial certificates](../tools/engines/sonc_proofs/README.md) · [Semialgebraic geometry](../tools/engines/semialgebraic_tropical/README.md) · [Conic rigidity](../tools/engines/conic_rigidity/README.md) · [Proof nets](../tools/engines/proof_nets/README.md) |

## Connect views and support action

| Given | Wanted | Method and guarantee |
| --- | --- | --- |
| An affine binary model with specified visible bits | Which direct edits are indispensable if every pair of visible states must be connected without changing any bit twice? | [Derive the edit graph](domain-problems/affine-observation-edits.md) from the attainable changes. Naming a derived source variable preserves the graph when the monitored readings stay fixed. |
| Two object kinds, a projection, and legal source edits | Which witnesses lie above the selection? Is a projected edit single-valued, ambiguous or unavailable? | [Finite projection brief](../tools/examples/briefs/history-undo.json) and [individual views](domain-problems/instance-views.md). For entire traces, retained selections, histogram views and authorized lifts, use [linked witness views](../tools/engines/linked_witness_views/README.md). If the target must also support edits, [bidirectional lenses](../tools/engines/bidirectional_lenses/README.md) tests specified laws for lifting them. |
| Equations and task quantities in the original coordinates | Readings for the same task on a discovered parameterization | [Carrier and readings](domain-problems/carrier-readings.md) transports the window and quantities through the map before comparison. [Chart selection](../tools/engines/continuous_task_charts/README.md) evaluates supplied readings under a specified observer. |
| Candidates for a carrier, proof and gestures, or a candidate interactive diagram | Do the choices work together? Which repairs preserve the task? | [Joint finite search](../tools/engines/cross_stage_composition/README.md) tests combinations within a catalogue. [Finite and piecewise-linear repair](../tools/engines/interactive_repair/README.md) and [nonlinear repair](../tools/engines/nonlinear_repair/README.md) apply to stated classes. |
| A continuous gesture or an observation of an uncertain transition | What is a stable update? Which predictions can be made from the view? | [Dragging](../tools/engines/dragology/README.md) classifies nearest-point uniqueness and ambiguity for supported curves and compares finite placements. [Stochastic observations](../tools/engines/stochastic_robustness/README.md) checks aggregation and robust cue claims for specified models. |

## Judge what the reader can see

An extra mark, adjacency or alignment can suggest a claim the model does not entail. A mathematically warranted feature can also be too expensive to find or too small to resolve. Specify the legal displays, the task and what the reader can distinguish before claiming an improvement. [Comparing diagram quality](domain-problems/diagram-quality.md)

- **Warrant and effort.** Compare direct spatial readings with sequences of inspections under an explicit reader model. [Spatial quality](../tools/engines/spatial_quality/README.md) · [Multimodal access](../tools/engines/multimodal_access/README.md)
- **Noise and resolution.** For drawings with crossings, distinguish avoidable layout artifacts from topological constraints and meaningful intersections. For coordinate displays, compare scale-normalized margins and conditioning. [Crossing topology](../tools/engines/crossing_topology/README.md) · [Chart conditioning](../tools/engines/chart_conditioning/README.md)

[All engines and subject-specific constructions](../tools/engines/README.md) · [Contrasting subjects](domain-problems/cross-domain-probes.md) · [Capabilities and open gaps](research/coverage.md)
