# Q188 — complete operable-diagram submission

Read `Q188-resolution.md` for the full answer, proofs, comparisons and scope.

## Operate the figures

Open `figure.html` in a browser. The initial task is to include edge AE in a
spanning tree. Inspect the cycle, choose an edge to remove, and drag the GAP to
its slot or activate its labelled button. Exact edge sets and degrees are
printed after each commit. Required/forbidden edges and alternative legal
starting trees can be entered through the figure.

For a physical construction, print `physical-figure.svg` and use one opaque
token. Start on AE and place it on any permitted destination. The page gives
the exact native readback. `physical-triangle.svg`, `physical-one-choice.svg`
and `physical-blocked.svg` give the independently specified variants.

Open `transfer.html` for the matrix brief. Its initial request is b=2/5.
Move the point to either intersection of the request line and the operating
track. The exact matrix is previewed before commitment. Read
`transfer-operator.md` for instructions without solved target matrices, and
`transfer-report.md` for the derivation and verification.

Both HTML files are self-contained. They make no network requests.

## Reproduce the checks

Python 3 and Node are sufficient for the checks below; no third-party packages
are needed.

```sh
python3 verify-native.py
node verify-engine.cjs
node figure-event-check.js
node verify-variants.cjs
python3 operator-check.py
python3 compare-baselines.py
node transfer-dom-verify.js
python3 transfer-verify.py
python3 transfer-verify.py transfer-example-state.json
```

The JavaScript event tests use documented DOM test doubles. They execute the
actual application scripts and handlers, but do not test browser rendering or
physical input dispatch. A browser executable was unavailable in the production
environment. `transfer-browser-verify.py` is a complete optional browser test;
it was not successfully executed here. The SVG figures were separately
rendered and visually inspected. No human usability study is claimed.

`make-physical.py` regenerates the four printable SVG figures. Existing PNG
files are rendered previews; the operating semantics are specified by the SVG
labels and the report.

## Evidence record

The independent native inputs are in `briefs/`. The guide and initial designs
were frozen as recorded in `trial-record.md`. Operator predictions, action
instructions, independent checks, the implementation audit and exact JSON
results are included. The source and reports distinguish proved mathematics,
finite executable verification, model-agent review, and unmeasured human
usability.
