# Repeatable working-sheet operations

## Start without the selected question

Give a new reader only `B.schema.json`, `READER_PREQUESTION.md` and `initial.png` or `initial.svg`. Do not give this page, the report, later figures or predictions until the reader has written an observation/question. This was the order used for the separate reader arranged by root. Its record remained unavailable to this designer.

The initial page has 24 literal native rows. Read each row as an ordered-argument operation evaluation; locate its result by its printed identifier. Equality of labels is semantic equality of native elements. Horizontal spacing is only nominal spelling order. The `?` marks say the native cell was not queried.

## Actual sequence of moves

1. Compare the aligned meet result marks. All twelve print b00. Compare the join result with the R argument in each corresponding row; all twelve agree. Look at the four remaining R columns of the b00 coverage row. This produced the first question about completing b00's behavior.
2. Keep the first page intact. Freeze `PREDICTION_01.json`, then add four returned meet records from `test01.records.jsonl`. Apply absorption explicitly to obtain the corresponding join equalities. This proves b00 is least for `x <= y` iff `meet(x,y)=x`.
3. Copy the initial two-panel layout and replace the fixed L argument by b01. Ask both operations for R=b02 through b15; their 28 records form `second.svg`. This is an exploratory move because the first sheet supplies no comparisons between two non-b00 distinct labels. The initial attempt's coverage error is retained; use `second_corrected.svg` for an accurate current coverage grid.
4. Compare the b02 and b03 rows across both panels. Their meet labels are equal and their join labels are equal, although b02 and b03 are distinct. Copy these four literal records onto `signature_pretest.svg`. Write the new chosen function `s(y)=(meet(b01,y),join(b01,y))`; its ordered coordinates are now an explicit added convention.
5. Put the native labels b02 and b03 beside their equal s-pairs. Do not identify the native labels. Propose using the equality of s-pairs as an equivalence for a quotient. The intended induced operations would be `s(y) ⋏ s(z) := s(meet(y,z))` and `s(y) ⋎ s(z) := s(join(y,z))`, provided the right side is independent of both chosen representatives. These are not assumed to be coordinatewise operations on B × B.
6. Copy the declared-idempotence record `meet(b02,b02)=b02` into a context with two explicit argument slots. Change only the first slot to b03 and leave the result blank. This yields the exact native query `meet(b03,b02)`, equivalent by commutativity to the requested cell `meet(b02,b03)`. Prepare the analogous join query. Save and hash `PREDICTION_02.json` before asking them.
7. Enter the returned results in the same positions to obtain `signature_posttest.svg`. The meet output b00 has s-pair `(b00,b01)`, distinct from the unchanged context's `(b00,b04)`. The join output b04 has s-pair `(b01,b04)`, also distinct. This completes the counterexample rather than erasing the failed prediction.
8. After the result is proved, use `final_witness.svg` to display the two failures and the five-label closed sublattice. Its upward order convention is new and is justified in the report; it was not available to the initial renderer.
9. For the reader-resource control, remove both cross-label probe cards from the evidence the reader may retain. Keep the 56 fixed-anchor records, identifiers and laws. Use `control_before.svg` with the two explicit lawful continuation tables. Request the one distinguishing meet cell again; this is a separately charged repeated evaluator observation. Add its result to obtain `control_after.svg` and restore the counterexample. This control is not a new blind discovery trial.

## Material implementation

Print the SVG/PNG pages or copy their labelled rows onto paper. Cut/copied rows preserve their operation, ordered L/R arguments and result. Juxtaposition means placing records next to one another; it does not equate their labels. A consistent column permutation must move every instance of every label together. A suspected equality gets an added mark and never erases a native identifier. An unqueried cell remains `?` until a returned native value is attached; a value deduced from the laws is separately labelled as a deduction.

No movable web interface is required for these operations. The SVG pages are complete printable working sheets, and the preserved before/after pages record the performed operations.

## Replay without native access

From any directory, run:

```sh
python /workspace/scratch/9c08d122ac26/q184v3/designer-b/replay.py --output-dir /workspace/scratch/9c08d122ac26/q184v3/designer-b/replayed
```

This rebuilds eight SVGs and their eight PNGs solely from cached records and the proof data. It does not call `sources/query.py`, does not regenerate sources, and does not alter historical query ledgers or frozen prediction files. It refuses to overwrite the historical figure directory. Python's standard library performs the mathematics and SVG construction; the `inkscape` executable renders PNGs.

To verify the exact mathematical claims and commitments, run:

```sh
python /workspace/scratch/9c08d122ac26/q184v3/designer-b/verify_all.py
```

That command makes no native queries. It records its own cached-read and assertion costs in `analysis_runs.jsonl`. The original investigation runners are also supplied for audit, but they are not the replay mechanism and their initial/second query guards refuse duplicate requests once record files exist.
