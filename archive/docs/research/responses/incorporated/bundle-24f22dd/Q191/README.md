# Q191: complete resolution and executable geometric models

Read `Q191-resolved.md` for the complete construction, proofs, cost accounting,
obstructions, comparisons, and independent readings.

## Use the models

Open `Q191-models.html` in a browser. It is standalone and makes no network
requests. Select a group, move either token by any integer count of a native
generator, add or negate tokens, and compare their exact addresses. Enabling the
word metric exposes the unit-edge generator graph.

The function section lets you choose a rational starting point, iteration count,
threshold, tolerance, or integration/maximum interval after the model was built.
The compact file exposes acquired stages 0–6. `Q191-models-extended.html` uses
the same controls and includes the independently chosen function's complete
acquired refinement through stage 15. In the extended file, select
`independently-chosen-folded-map`, enter `5/13`, eight iterations, and tolerance
`1/1000`, then choose **Reveal a sufficient stage**. Its certified error is
`1735411/2400000000`, less than the requested tolerance.

The stage selector reveals already acquired observations. The recorded extension
acquired 32,704 new observations after the reader chose its stricter tolerance;
it did not obtain values specifically along the chosen orbit. All 65 original
observations and seven original polygon records are retained.

Use `Q191-models.png` or `Q191-models.svg` for a static view of the constructions.
The group arrows and polygon coordinates are generated from the model data.

## Reproduce and supply a fresh source

The Python construction uses Python 3.10+. Only group compilation requires
SymPy 1.14.0. The optional figure generator uses the pinned Matplotlib and NumPy
versions in `requirements.txt`; that complete pinned environment requires
Python 3.11+ because of NumPy. The checkers and independent readers use the
Python standard library. Node 18+ runs the JavaScript replay checks.

```sh
python3 -m pip install -r requirements.txt
python3 q191_model.py compile-group sources/holdout_group.json -o replay-group.json
python3 q191_verify.py replay-group.json --source sources/holdout_group.json
python3 q191_model.py walk replay-group.json 12 -15
python3 q191_model.py iterate models/holdout_map_extended.json --level 15 --x 5/13 --steps 8
python3 q191_model.py accuracy --L 7/5 --steps 8 --tolerance 1/1000
```

`MODEL_CONTRACT.md` gives the frozen source and reading contracts. A new group
source designates exactly the abelian quotient by its integer relation columns;
the constructor needs no geometry or operation table. A direct function input to
`compile-band` supplies a certified rational Lipschitz bound and rational sample
intervals; `acquire` also accepts the complete checked piecewise affine source
format exhibited in `sources/` and exposes only its sampled values to the model.

```sh
python3 q191_model.py acquire sources/sampled_map.json --level 7 -o replay-map.json
python3 q191_verify_exact_refinement.py replay-map.json
```

The general checker handles interval observations and independently tests all
affine switch candidates. Its worst-case cost is cubic in sample count. The
separate exact-sample checker verifies full refinements in linear scans, apart
from exact-arithmetic and parsing costs. Use that checker for the large model.

## Checks and evidence

```sh
python3 -m unittest discover -p 'test_*.py' -v
python3 q191_group_independent_audit.py
python3 q191_verify.py models/holdout_group.json --source sources/holdout_group.json
python3 q191_verify.py models/holdout_map.json --source sources/holdout_map.json
python3 q191_verify_exact_refinement.py models/holdout_map_extended.json
python3 q191_truth_audit.py
node test_reader.js
node test_reader.js --extended
```

`evidence/` preserves the method freeze, fresh source choices, model freezes,
subsequent reader questions, action traces, observation costs, independent
certificate checks, and the later native-source truth audit. All originally
selected reader requests are resolved. The original record that the compact
model's bound was insufficient is retained as a historical stage; the later
extended reading records its completion.

Independent reader scripts recompute the chosen readings and write new receipts.
Run them in a copy if retaining the original recorded chronology. The acquisition
replay script refuses to overwrite its recorded extension or acquisition receipt.

The interface checks execute the exact JavaScript arithmetic and DOM/SVG
transitions in Node. They do not claim full-browser layout or human usability
validation. All certified decisions use integers or rational arithmetic;
floating-point coordinates only position the marks.

## Rebuild the visual readers

```sh
python3 build_viewer.py
python3 build_viewer.py --extended
python3 make_figure.py
```

The first two commands read only compiled models and the generic reader source.
They do not read native function definitions or answer-specific data.
