# Development mechanisms before the freeze

This inventory describes the four development instantiations. It does not propose a fifth instantiation.

| Input | Mechanisms exercised together |
|---|---|
| development/algebra.json | Finite min algebras, unary native operations, homomorphism sections, commuting readout maps, coherent normalizers, checked finite rewrite steps, equation enforcement profiles, and an identity Chu transport |
| development/order.json | The six-element standard example S3, a finite catalogue of linear-extension rank maps, dimension obstruction from simultaneous reversal requirements, and forgetting one required test |
| development/convex.json | Exact rational linear-inequality arithmetic, finite integer assignment traces, Farkas numerical identities, Galois closure, an equivalent incidence presentation, and missing-target-state coverage after inclusion |
| development/topology.json | Three-vertex gluing over Z/2, twisted versus untwisted loop equations, a forgotten edge condition, modular boundary failure, and rational half-witness arithmetic |

`witness_checks.py` separately checks explicit mathematical counterexamples from PROOFS.md. These are arithmetic audits of the proofs, not additional engine instantiations. No file in `holdout/` exists when the required source files are frozen.

The post-freeze author must select a new combination of structural mechanisms, provide both a positive combined realization and a non-collapse witness, use only the frozen schema, and calculate expectations independently. The author must commit input bytes and expected outcomes before the first engine/checker invocation on that input. Kernel or schema changes after that point invalidate a claim of unchanged attempt-one success.
