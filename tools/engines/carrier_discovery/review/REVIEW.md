# Q97 independent implementation review

## Verdict

**No actionable correctness or scope findings. No changes requested before freeze.**

The review covered `DESIGN.md`, `SCHEMA.md`, `engine.py`, `checker.py`,
`test_suite.py`, `forgery_suite.py`, the relevant proofs, and the original
request's scope requirements. This review occurred before holdout construction.

## Implementation findings

- **Observation completeness:** Both implementations enumerate all
  2^n - 2 nonconstant Boolean maps. Operation descent checks every source input
  tuple; surjectivity makes the induced Boolean function unique.
- **Native programs:** Constants, literals, lattice antichains, and parity
  programs implement the declared classes. Nullary operations and argument
  ordering are handled consistently.
- **Ambient equations:** Source validation covers every assignment to the
  variables actually used. The checker separately reduces literal, lattice, and
  parity terms to exact normal forms, including marked element parameters.
- **Relations:** Both implementations enumerate the complete declared atom
  language and retain precisely the atoms satisfied by every positive image
  tuple. Empty relations receive `false`. Coverage checks both state separation
  and reflection of negative relation tuples.
- **Pareto frontier:** The engine's prefix dynamic program and checker's
  residual-obligation calculation preserve all nondominated cost vectors and
  the required least sorted observation-ID witness. Their pruning is valid for
  the declared positive coordinate costs and identical absorption sets.
- **Validation and binding:** The checker reconstructs claims from validated
  source semantics and uses type-sensitive comparison. External `--spec`
  binding prevents substituting a different self-consistent source. Duplicate
  keys, floating numeric tokens, unknown fields, and altered semantic claims are
  rejected.
- **Verifier independence:** `checker.py` uses only standard-library imports,
  does not import sibling modules, and does not invoke the engine.
- **Scope:** Completeness is explicitly relative to the four fixed profiles and
  direct products. The reviewed text does not present the restricted compiler
  as a solver for the unrestricted geometric families.

## Additional independent checks

| Check | Extent | Result |
|---|---:|---|
| Native-class membership and evaluation | All 65,814 Boolean functions of arities 0-4 | Both implementations agreed with independently enumerated literal/parity classes and direct monotonicity checks |
| Exact Pareto costs and canonical witnesses | 2,000 seeded instances; up to 13 candidate coordinates and 8 obligations | Both algorithms matched exhaustive enumeration of every candidate subset |

The Pareto comparison used seed `971903`, the exact declared resource
increments, redundant coordinates, duplicate coverage/cost signatures, and
infeasible instances.

The native enumeration returned these total admitted counts over arities 0-4:

| Profile | Admitted functions |
|---|---:|
| affine | 30 |
| euclidean | 30 |
| order | 199 |
| wiring | 62 |

## Replay and provenance

The checks were first executed as two inline Python programs during the review.
`review_checks.py` reconstructs those exact enumerations and comparisons, using
paths relative to this bundle. Its reporting is combined into one JSON receipt.
It adds no new test cases and constructs no holdout.

From the bundle root, run:

```sh
python3 -I review/review_checks.py
```

The review harness imports the two reviewed implementations to compare their
functions against independent finite enumeration. This does not change the
standalone verifier's import boundary.

No core file was modified by this reviewer. The only saved review artifacts are
`review/REVIEW.md` and `review/review_checks.py`.
