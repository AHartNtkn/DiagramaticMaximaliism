# Realize related objects and their maps

Give named finite abelian groups, finite posets or rational polytopes together with typed arrows and the equations or universal properties the views should exhibit. The synthesizer constructs coordinates and maps together, then checks composites, exact sequences, adjunctions and pullbacks in their supported types. Inspect the entry for each obligation. A faithful view of each object separately can still fail a required equation between maps.

The example asks whether the two given order maps are adjoint. The certificate records the result of testing the order equivalence on every pair. Other [specifications](examples/) cover noncommuting paths and a false pullback. The supported object realizations and arrows determine the scope of the synthesis.

Run from the repository root.

```sh
d=tools/engines/functorial_diagrams
python3 "$d/synthesizer.py" "$d/examples/world2_adjunction.json" -o /tmp/dm-adjunction.json
python3 "$d/checker.py" "$d/examples/world2_adjunction.json" /tmp/dm-adjunction.json
```
