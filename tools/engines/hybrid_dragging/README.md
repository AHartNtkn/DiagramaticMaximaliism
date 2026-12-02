# Analyze a drag across algebraic walls

Supply bounded parameters, polynomial wall expressions, sign guards for displayed facts, a hysteresis width, and sampled points or paths. The engine derives wall events and guard or latch states for its supported traces. It records simultaneous events so that a drag crossing a corner need not invent an intermediate state.

The [cubic example](worlds/cubic.json) distinguishes the one-root, three-root and multiple-root regimes using the discriminant, including the triple-root cusp. A verified trace concerns the declared guards, paths and event model. Guard labels and their intended mathematical interpretation come from the specification.

Run from the repository root.

```sh
d=tools/engines/hybrid_dragging
python3 "$d/synthesizer.py" "$d/worlds/cubic.json" /tmp/dm-hybrid.json
python3 "$d/checker.py" "$d/worlds/cubic.json" /tmp/dm-hybrid.json
```
