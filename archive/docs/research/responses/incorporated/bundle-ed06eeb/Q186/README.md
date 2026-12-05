# Q186 — Complete resolution and executable evidence

Start with [Q186-resolution.md](Q186-resolution.md). Open
[q186-interactive.html](figures/q186-interactive.html) to choose native operands,
follow derived paths, and read the computed product. The HTML is self-contained
and uses no network resources. The `figures` directory also has seven static
SVG/PNG pairs.

## Reproduce everything

From this directory:

```sh
python3 run_all.py
```

Use Python 3.10 or newer and Node.js 18 or newer. The mathematical synthesis and
all mathematical checkers use Python's standard library. SVG and HTML generation
also use only the standard library. PNG regeneration additionally uses Pillow;
if Pillow is absent the supplied PNG files remain available and SVG/HTML still
regenerate. The complete reader check uses Node.js, without installing JavaScript
packages. No command uses a network connection.

The run writes `verification-run.json` and prints one completion record per
phase. It regenerates the inputs, certificates, figures, and verification
receipts. It does not modify the written resolution or the original request.

## Run the synthesizer on another native input

```sh
python3 synthesize.py inputs/s3.json --output result.json
```

An input is a JSON object with distinct string `elements`, a square
`multiplication` matrix of element indices, and optional `observations`.
Each observation is an array with one native answer per element. Omitting
observations requires full native-value recovery. The program verifies
associativity and a monoid identity. The following is a complete two-element
native input:

```json
{
  "elements": ["x0", "x1"],
  "multiplication": [[0, 1], [1, 0]]
}
```

No action, output medium, renderer, predicate, group name, or switch instruction
is accepted as an input field. `is_group` in a certificate is an audit result,
not a selection branch.

## What the certificates mean

- `scalar.signatures` records all admissible nonconstant predicates for all
  sixteen truth functions, including indistinguishable native pairs.
- `scalar.rejections` records an explicit contradictory operand-pair witness
  for every rejected predicate.
- `scalar.initial` is the selected original convention maximizing the number
  of required pairs distinguished, with a minimum bit basis.
- `profiles` is the minimum pure disjoint-context-profile display, computed as
  a comparison even when bits alone suffice.
- `repair` is the actual selected extension. It separates only original
  unresolved required pairs, then removes redundant bits. It records all
  selected class partitions, maps, incidences, retained bits, and native truth
  functions.
- `design_table_reads` gives exact metered indexed reads by phase.

The solver returns one deterministic optimum per search state; it does not
claim a tied optimum is unique. Its minimum is conditional on the stated
policy. For groups, the context-position optimum is global among actions
repairing the chosen scalar readings. For monoids, the search class uses
disjoint copies of cyclic context quotients. `scope-checks.json` proves an
explicit limit of general monoid optimality.

## Evidence files

| File | Evidence |
|---|---|
| `synthesis-summary.json` | Counts, selected costs, residual pairs, and maps for five uses |
| `certificates/*.json` | Full synthesis and native reader-replay records |
| `independent_verification.json` | Every Boolean predicate/truth function and exhaustive small-degree action checks |
| `context-refinement.json` | Failed binary readings generate the selected new context addresses; all initial partitions audited |
| `scope-checks.json` | Exact group residual repairs and a monoid counterexample to unrestricted optimality |
| `validator_evidence.json` | Independent scalar, partition, cover, invalid-input, and decoding audits |
| `figures/geometry-metrics.json` | Positive-resolution geometry and actual ink/reading lengths |
| `figures/reader-checks.json` | Actual inline JavaScript agrees with all 140 displayed native products and UI answers |
| `verification-run.json` | Full-run commands, outputs, return codes, and timings |

All Python and JavaScript sources needed to regenerate those records are
included. The static figure geometry was rendered and visually inspected. The
inline reader is executed using a minimal Node DOM; no full-browser CSS-layout
or empirical human-reading claim is made.

## Source boundary

`Q186-request-01.md` is the original request. Its three pinned GitHub references
were read. The response distinguishes established coset/action mathematics
from the failure-directed construction demonstrated here. The figures store
single-element profiles; they do not store the native operand-pair tables used
only by the design phase and independent checkers.

The full report states all physical conventions, conditional optimality,
finite-search bounds, costs, negative evidence limits, and remaining scope
exclusions. There are no unfinished implementations or proposed tests in this
bundle.
