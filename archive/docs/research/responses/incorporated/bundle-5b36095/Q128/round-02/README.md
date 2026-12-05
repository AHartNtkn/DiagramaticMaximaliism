# Q128-02 executable evidence

The synthesizer receives native element names and complete binary operation tables. It derives the meanings of binary sites, physical operation programs built from NAND, minimum separating bases, and all site orders that minimize the declared occupied-extent objective. The input does not supply a renderer, predicate, target-operation assignment, or selection-transport rule.

Read the [complete resolution](Q128-02-resolution.md), open the [self-contained figures](Q128-02-figures.html), or compare the result with the [issued request](Q128-request-02.md). The [independent mathematical review](theory-review.md) gives additional proof details. The resolution's final table maps every requirement to its construction and evidence.

## Reproduce

Use Python 3.10 or newer. Synthesis, independent verification, and tests use only its standard library.

The full replay regenerates figures using Matplotlib 3.10.8. If that dependency is absent, install the tested version:

```bash
python -m pip install -r requirements.txt
```

```bash
python run_all.py
```

This regenerates native fixtures and six certificates, runs the independent example analysis, verifies every certificate independently, runs nine portable tests, checks the declared reader-cost experiment, and regenerates the figures. The wrapper resolves paths from its own location and can be invoked from another working directory. Its full run requires `reader_costs.py` and `render_figures.py`.

For an explicitly partial replay containing only synthesis, independent verification, and tests:

```bash
python run_all.py --core-only
```

The summary distinguishes a partial core replay from a complete replay. `verification.json` records the result and artifact hashes. `test-results.txt` records the test output. `certificate-verifications.json` records the independent verdicts for all six certificates.

## Use another native source

The exact input format is:

```json
{
  "elements": ["a", "b"],
  "operations": [
    {"name": "combine", "table": [0, 1, 1, 0]}
  ]
}
```

Each operation table is flat, in row-major order: entry `n*a+b` is the native output index for operands `a,b`. Element and operation names are arbitrary distinct nonempty strings. No algebra recognizer dispatches on these names.

```bash
python convention_synthesis.py source.json certificate.json
python verify_certificate.py source.json certificate.json
```

By default both commands promise every native operation in the source. To change the promised uses without changing the native model, pass the same explicit list to both commands:

```bash
python convention_synthesis.py m3.json m3-f-certificate.json --use f
python verify_certificate.py m3.json m3-f-certificate.json --use f
```

The verifier does not accept a certificate's use list as a substitute for this external request. Omitting `--use f` from the second command asks it to verify both original operations and therefore rejects that restricted certificate.

## Files and guarantees

- `convention_synthesis.py` enumerates nonconstant predicates, derives their uniform binary truth functions, groups compatible predicates, solves exact minimum separation, and enumerates all minimum-extent site orders. It retains alternative polarities and tied layouts.
- `verify_certificate.py` never imports the compiler. It checks the supplied records using independent truth-function inference, brute-force basis/layout enumeration, and shortest NAND search. It checks every native predicate conflict, site meaning, member board, operation realization, extent shortcut or counterexample, and cost vector.
- `independent_check.py` independently analyzes the examples and records actual NAND gate traces. Its fixture-specific assertions are controls, not source-specific branches in the synthesizer or generic verifier.
- `fixtures.py` documents and writes the native models. The private set/rank/group descriptions in that source generator are absent from the emitted JSON. `verify_certificate.py:make_s3_source` separately constructs the six-permutation composition table.
- `test_conventions.py` checks portability, arbitrary native names, boundary cases, and rejection of malformed, incomplete, or corrupted certificates.
- `scope_counterexample.py` and `scope-counterexample.json` check a native algebra that has a faithful mixed NAND/extent realization but has no faithful uniform-local realization. This scope check runs in both full and core replays.
- `reader_costs.py` and `reader-results.json` specify and check a separate reader contract. Their prices are declared device units, not empirical measurements of perception.
- `render_figures.py`, `Q128-02-figures.html`, and `figures/` present the derived native meanings and physical operation traces.
- `prior-art-notes.md` pins the inspected comparison sources and states what their benchmark supplies.

## Exact scope

A site is blank or marked. A physical NAND gate acts pointwise on two registered boards; earlier gate results may be reused. Integer bit zero is the leftmost site. The occupied extent is zero for a blank board and otherwise the index of the rightmost marked site plus one, measured from the fixed origin.

The compiler finds a shortest NAND DAG for each of the 16 binary truth functions. For each induced physical signature it returns every minimum-cardinality predicate basis that distinguishes the native elements. It then retains every site permutation minimizing summed occupied extent over all native values. It also tests, on every native operand pair, whether choosing the longer or shorter operand board implements a native operation; an extent tie chooses the first operand. The per-operation score is the minimum NAND gate count or one unit for a verified extent shortcut. Alternative signatures remain available as cost vectors.

Extent selection is a post-search shortcut on an already derived uniform-local convention. The existence and refusal claims concern NAND-local realizations and exclude mixed NAND/extent programs. The checked four-element scope counterexample shows that the mixed language can realize an algebra refused by the local search.

This coverage also excludes larger bases, nonuniform operation rules at different sites, and arbitrary geometry. A failure certificate is a failure of this declared grammar. In particular, `s3-certificate.json` records two nonconstant scalar predicates but no separating signature for all of S3 composition. `s3-obstruction.json` lists the indistinguishable native pairs. It does not claim that S3 has no graphical depiction.

Operation preservation on every native operand pair extends by induction to every finite term over the promised operations. It does not recover the actual syntax or undo history of a term from its native value.

## Cost of finding a convention

`finding-work.json` reports the number of predicate candidates, the conservative full compatibility-scan bound `(2**n - 2) * number_of_promised_operations * n**2`, the number of explored pair-cover subproblems, and the number of site orders tested. It separately reports the reusable physical NAND compilation search. These are named stage counts, not wall-clock measurements and not a complete count of CPU operations. Output sizes and exhaustive searches can grow exponentially.
