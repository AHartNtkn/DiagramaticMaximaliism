# Repeatable sheet operations and code

## Start with the actual pre-question state

Read `prequestion_reader.md` and open `initial.png` before reading `RESULT.md` if you want the original question-free encounter. The complete first evidence is `records_initial.jsonl`, but the designer first inspected the PNG rather than that text. All copies of one native identifier denote the same element. Native compose argument order is fixed. `?` means uninspected.

## Repeat the actual path-copy move

Print a copy of `initial.svg` or `initial.png`. Copy each visible compose(a01,−) record to a card with four fields: operation compose, first argument a01, second argument x, and result y. Place the card for result y next to a card whose second argument is y. If no such inspected card exists, put a labelled `?` at the unresolved next step. Starting at a00, a03, a04 and a05 produces `paths_pretest.png`. Do not invent an arrow at an unlabelled crossing.

The first prediction and its two complete lawful continuations are in `prediction_01.md`; its chronological freeze is `prediction_01_freeze.json`. After adding `records_test01.jsonl` and `records_completion.jsonl`, the same move gives `paths_completed.png`. Preserve the earlier sheet so the added evidence remains identifiable.

## Repeat the inverse comparison

Locate a03 and a06 in the C1 path row. Copy their inverse record cards below the row, retaining argument/result roles. Match each printed inverse result to its name in the path rows. The results a03 and a04 belong to different rows. This is the exact counterexample to a function on row identity. The proof that the path rows are equivalence classes is in `inspection_02.md` and `RESULT.md`; it is a separately justified convention.

## Repeat the useful four-state calculation

After that proof, each card in `action_cards.png` acts on four labelled row states, and each entire card is labelled by a native element. The four native representative-product records supporting a card are printed beneath it. Print and cut out two chosen cards, or use copies side by side. To calculate compose(x,y), follow x's arrow from C0, match its result state name to y's input state name, and follow y's arrow. Repeat for C1,C2,C3. Match the four resulting destinations to one of the twelve cards. Distinctness and the action law prove that its native label is the product.

For x=a06 and y=a07 the four traces are supplied in `working_composition.png`. The exact requested product was not in the 72-cell acquisition set when this move was performed. Its frozen prediction and later literal native result are separate files. To calculate inverse(x), reverse every arrow of x's permutation card and find the card with those four destinations. This reverses a permutation of states; it is not the ill-defined operation of inverting a representative of a row.

## Repeat the negative control

Use only `resource_reduced.png`, `resource_evidence.jsonl` and the public schema. The two complete alternatives P and Q agree on this evidence and the laws but disagree on a row-level inverse. Compare their predictions for inverse(a06); then add only `records_resource_check.jsonl`. Match that new result to the retained a03 inverse card to finish the counterexample. This is a reduced resource for a reader, not a claim that the designer forgot earlier observations.

`resource_restored.png` is the explicitly labelled later replay of the completed comparison: the two input arguments are both in C1, and their inverse results are in C1 and C2. It was produced from the retained evidence and the already performed extra observation, with no additional native query.

## Offline commands

Run these commands from this directory. The three example output directories are fresh folders; no command below invokes `sources/query.py` or mutates its ledger.

```sh
python replay_all.py --output-dir /tmp/q184-designer-a-replay
python calculator.py compose a06 a07
python calculator.py inverse a07
```

For individual figures:

```sh
python replay_initial.py --output-dir /tmp/q184-designer-a-initial
python render_paths.py --stage pretest --output-dir /tmp/q184-designer-a-paths
python render_paths.py --stage completed --output-dir /tmp/q184-designer-a-paths
python build_action_sheet.py --output-dir /tmp/q184-designer-a-action
python finish_artifacts.py working-move --output-dir /tmp/q184-designer-a-move
python finish_artifacts.py control --output-dir /tmp/q184-designer-a-control
python render_control_after.py --output-dir /tmp/q184-designer-a-control
```

`build_initial.py` is the historical acquisition-and-render program, preserved byte-for-byte after its freeze. Its `query-and-render` phase intentionally refuses to run if the initial literal-record file exists. Use the safe replay programs above for reproduction. `comparison_models.py` and `verify_action.py` are complete original calculation programs; `replay_all.py` redirects their fresh outputs into the requested replay directory and does not overwrite historical freezes or reports.

The dependency is Python 3 plus the `inkscape` executable on PATH. All mathematical work uses Python's standard library. The scripts load literal records from the directory containing the scripts, so retain all `records_*.jsonl`, the JSON action/model files, and the Python files together.
