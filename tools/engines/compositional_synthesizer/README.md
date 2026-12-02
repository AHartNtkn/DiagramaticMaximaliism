# Compose carriers for finite operations and tasks

Supply finite sorts, partial or total operation tables, relation tuples and typed task expressions. The engine looks for structures that its typed primitive operations can express, including composable pairs in partial categories, conjugation operations and actions. It compares composed views with the available baseline scenes.

Run from the repository root.

```sh
engine=tools/engines/compositional_synthesizer
python3 "$engine"/synth.py "$engine"/inputs/category3_parallel.json /tmp/composed-scenes
python3 "$engine"/checker.py "$engine"/inputs/category3_parallel.json /tmp/composed-scenes/bundle.json
```

Inspect the bundle alongside the SVGs. The law ledger identifies facts enforced by each construction and externally checked properties with counterexamples. Each task has its own reading costs. The authored vocabulary, typing rules, search bounds and reader policy determine the comparison.

[Primitive vocabulary](vocabulary.json) [Worked subjects](inputs/) [Proofs](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q59/PROOFS.md) · [Construction rules](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q59/VOCABULARY.md)
