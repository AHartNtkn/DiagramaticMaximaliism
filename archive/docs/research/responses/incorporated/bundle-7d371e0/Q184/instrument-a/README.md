# Literal comparison board: delivered instrument A

Open `delivered/states/000/figure.png` before reading raw result files. Each panel is one literal view of a native operation. The native schema and laws are in `reader-schema.json`. No mathematical question is assigned.

## Native reading rules

The name printed at the left of a row is the varying argument x. The panel title gives the complete ordered operation expression, for example `product(a0,x)`. A ring marks the result on the printed native-name columns; the ring also prints its literal result name. All panels use exactly the same native-name order. A question mark is an uninspected cell, not a result value.

Equal native names denote the same native element. Nominal order, geometric distance, diagonal shape and adjacency assert no other mathematical relation. The source names `a0` through `a8` are opaque labels, not supplied numerical coordinates. Operations are named `product` and `sum`; their exact permitted meanings are the public laws and the fixed table accessed by the evaluator.

A copied card prints the operation, each ordered argument and literal result. An uninspected copied context keeps its result as `?`. A trace connects a selected literal result to an equal named argument of the next selected card. It does not infer unobserved values or a general theorem. Reader notes remain annotations, separate from native facts.

## Your workspace and controls

The coordinator supplies an exact copy of the delivered state as `../reader-a/work/`. Use that existing workspace under role `reader_a`; its 36 starting cells are already charged, leaving 220 of the 256 allowed submissions. Do not initialize another role or reset the allowance.

The following complete command displays two already supplied views without any native query. Run it from `q184v4`, or use absolute paths for both arguments:

```sh
python3 instrument-a/diagram.py --work reader-a/work view --views product:1:a0 product:1:a4
```

A binary view string is operation, varying argument index, and fixed native anchor, separated by colons. Index **0** means the first argument varies; index **1** means the second varies. Thus `product:1:a4` is `product(a4,x)` and `product:0:a4` is `product(x,a4)`. Any native anchor and either declared operation are available. Panels are juxtaposed in the order you supply them, using one common native order. A change of view alone reveals no new native cell.

These examples document existing actions; they do not prescribe a mathematical inquiry. Choose your own views and records.

| Action | What it already does | Native access |
|---|---|---|
| `view --views` followed by one or more view strings | Select and juxtapose any legal native slices. | None; missing values remain unknown. |
| `order --labels` followed by each native ID exactly once | Reorder all panels' input rows and result columns consistently. | None. |
| `collect --views` followed by chosen views, and `--reason` | Acquire those views' missing cells and display them. An optional `--prediction` is saved before the query. | One request per newly requested distinct cell. |
| `ask --operation`, `--args`, `--reason`, optional `--prediction` | Request an exactly specified native cell, save the prior reason/prediction/evidence digest, and update the diagram. | One request if unknown; otherwise a logged cache use. |
| `pin --operation`, `--args`, optional `--caption` | Copy a complete ordered record or an uninspected context into a numbered card. | None. |
| `trace --cards` followed by two to four numbered cards | Verify and print the exact result-to-next-argument name equalities along those cards. | None. An unknown preceding result or unequal names are rejected. |
| `note --text` | Record and display your observation, question, mathematical definition, alternative, prediction or conclusion. | None. The note is not a native fact. |
| `replay --output-dir` | Regenerate every saved working state from its literal record snapshot. | None. |

The `ask` and `collect` actions accept `--repeat` for a deliberate fresh request of an already known cell. Every such request is charged. Without it, cached values are reused and that use is recorded. Every action prints only file locations and access counts, so the saved PNG can be the first inspection of new values.

For complete argument syntax, these commands are runnable without looking up native values:

```sh
python3 instrument-a/diagram.py --work reader-a/work ask --help
python3 instrument-a/diagram.py --work reader-a/work collect --help
python3 instrument-a/diagram.py --work reader-a/work pin --help
python3 instrument-a/diagram.py --work reader-a/work trace --help
```

Each successful material action saves a new numbered directory under `work/states/`, with the entire evidence/state, an SVG, a PNG and hashes. Earlier states remain available. The most recent PNG path is printed. Native acquisitions also save `before-query.json`, exact requests, original responses and process metadata under `work/acquisitions/`. Do not overwrite them.

## Available mathematics and additions

You may use ordinary algebra, exact finite reasoning, symbolic notes and complete verification programs. Record any specialist recognition, textual lookup, derived definition, proof or alternative construction you introduce. The source's original familiar construction and complete table are withheld; do not inspect custodian files or another investigator's work. Use the delivered evaluator access and the fixed role.

The delivered graphical instrument already supplies arbitrary anchored views, both binary input positions, alignment, consistent reordering, record copying, result-to-argument tracing, notes and new observations. It does not supply a native question, an interestingness score, a derived-property solver, a cycle decomposition, an equivalence-class calculator, arbitrary expression evaluation or new panel types. New mathematical ideas are yours. A new graphical convention or renderer must also be attributed to you rather than to the initial delivery.

Before resolving a chosen inquiry, record what evidence would change your answer and a concrete prediction or conditional test criterion. A result that follows from earlier information may still require mathematical work to establish; distinguish that from two logically possible source continuations. Preserve failed conjectures and complete their mathematical interpretation.

The exact native contract is `../sources/ACCESS.md`. Each of the 256 allowed submissions is charged, including repeats and errors; the native ledger is authoritative. Direct evaluator calls, if necessary, must use `reader_a` and be recorded separately. The local counter cannot automatically infer calls made outside this instrument.

## Reproduction

With Python 3 and Inkscape on PATH, this replays an encounter without querying:

```sh
python3 instrument-a/diagram.py --work reader-a/work replay --output-dir /tmp/q184-a-frames
```

Use an empty output directory outside the working directory. PNG and SVG bytes are compared with every original saved frame. The synthetic fixture in `development-fixture/` is author QA, not part of your received native evidence.
