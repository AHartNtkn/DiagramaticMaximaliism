# Task-Conditioned Carrier Synthesis & Reader-Driven Medium Selection

Pure Python standard-library synthesizer and standalone isolated exact verifier (`python3 -I checker.py`) closing the feedback loop from reader tasks and perceptual/access modalities back into finite carrier synthesis (`engine.py` + `checker.py`).

## Core Capabilities

- **Syntactic congruences & task-enabled compression:** Computes the greatest task-sufficient congruence $\theta^*(\mathcal{S}, T, \Sigma_{\mathrm{req}})$ respecting $r$-ary coordinatewise saturation ($\theta^r \subseteq \ker T$), demonstrating task-enabled dimension compression, refinement breaks, and why exhaustive synthesis must search beyond the coarsest quotient alone (coarsest-only search trap).
- **Single-subject, multi-task medium divergence:** Synthesizes and evaluates carriers across declared geometric families under exact `(task_soundness, cue_warrant, C_P, dimension, absorbed_laws)`, certifying three provably distinct optimal media on the same finite structure with no common minimizer.
- **Modality-flip & linked two-view dominance:** Computes exact worst-case adaptive primitive read costs $C_{\mathcal{P}}$ via complete Bellman state graphs, certifying Pareto flips when only reader primitive weights change and strict dominance of certified equal-kernel linked two-view pairs over every single-view carrier—plus exact observation-kernel, primitive-kernel, and cost-budget impossibility certificates.
- **Independent isolated verification:** `checker.py` runs standalone under `python3 -I` with zero imports from `engine.py`, independently verifying congruence maximality, exhaustive candidate completeness, ambient law absorption, exact Bellman optimality (upper and lower bounds), linked-view bijections, Pareto frontiers, and obstructions.

## Quick Commands

```sh
python3 tools/dm.py audit tools/engines/task_carrier_synthesis/probes/02-three-media.json
python3 tools/dm.py audit tools/engines/task_carrier_synthesis/probes/03-modality-flip.json
python3 tools/dm.py test task_carrier_synthesis
```

## References

- Mathematical proofs & scope boundaries: [PROOFS.md](PROOFS.md)
- Input & certificate schema: [SCHEMA.md](SCHEMA.md)
- Independent review record: [Archive review](../../../archive/docs/research/addressed/Q108.md)
