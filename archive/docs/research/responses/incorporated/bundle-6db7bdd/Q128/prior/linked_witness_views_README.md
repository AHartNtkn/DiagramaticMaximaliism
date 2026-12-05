# Inspect a selected witness and its projected possibilities

Give a finite set of source states, a surjection onto target states, named observations, and partial edits. The compiler builds two linked panes. A user can execute a command from the selected source, pause the source while inspecting a target, and compare every possible execution from that target. Each execution follows one original source through its entire script. Following a different source at each step can suggest an impossible target trace.

Run from the repository root. The example input path is relative to the engine directory. Use absolute paths for your own input and outputs.

```sh
python3 tools/dm.py run linked_witness_views inputs/trace-impossible.json -o /tmp/linked-trace.json --html /tmp/linked-trace.html
python3 tools/dm.py check linked_witness_views inputs/trace-impossible.json /tmp/linked-trace.json
```

Open `/tmp/linked-trace.html` in a browser. In the first preview from A, command e can lead to B, and a B source permits f to C. No original A source permits both steps. Compare [the repaired input](inputs/trace-repaired.json), in which one additional edit makes the whole trace possible. The HTML works offline. Python uses its standard library. The JavaScript interaction tests use Node.

## Specify a finite subject

Set `kind` to `finite` and supply the following fields in `brief`. Names are nonempty strings. Reading values can be null, Booleans, integers, or strings. The JSON array order controls placement and example selection.

| Field | Meaning |
| --- | --- |
| `W`, `V`, `p` | Source names, target names, and a total surjection from source to target. |
| `edits` | Named partial source-to-source functions. Omitting a source disables that edit there. |
| `source_readings`, `target_readings` | Named total observation tables on their respective objects. |
| `tasks` | Arrays `source`, `target`, and `retain` name source readings to observe, infer from a target, or preserve during a lift. Set `exact` to true to require exact resumption of the selected source. |
| `lifts` | Named lists of authorized source/successor pairs. |
| `policies` | Optional explicit choice tables indexed by policy, lift, source and requested target. |
| `relabellings` | Optional symmetry generators for states, readings, edits and lifts. Omitted permutations act as identity. In `values`, a reading's array of typed pairs gives its scalar action, e.g. `[[1,"1"],["1",1]]`. A map from labels to images works when each label uniquely identifies an observed scalar. A field-qualified key such as `source_readings:label` selects the namespace. |

Attach any finite tasks at the top level:

- A `previews` entry gives `start` with exactly one of `selected` or `target`, a `script` of edits, and optionally a `requested` sequence of targets including the initial target.
- A `requests` entry gives `source`, `lift` and `target`. An optional `choice` or named `policy` selects an authorized successor. The report distinguishes a unique lift, several possibilities, an explicit selection and no lift. The symmetry obstruction concerns selection from the bare request before anyone chooses.
- A `lift_previews` entry gives `start_target`, `lift` and `target`. The result preserves every original-source/successor pair and records which sources have no possible lift. [Pointed subsets example](inputs/nonproduct.json)

The finite atlas reports which readings and edits descend through the projection, with a pair of witnesses where they differ. Its stable partition records the coarsest refinement of the target needed by the declared readings, deterministic edits and exact-resumption policy. Lifts still use the original witnesses. Geometry, colors, ordering and controls follow the renderer's conventions.

## Specify a uniform family

Set `kind` to `uniform`. Supply a local `seed` with finite lists `A`, `B`, a surjection `q` from A to B, optional partial local `edits` and optional total local `readings`. Give a positive word length `n` and `start_hist` in B order, with entries summing to n. Each script entry is a zero-based position and local edit. Optional `requested` histograms constrain successful traces. An optional `selected` word identifies an actual original. [Uniform example](inputs/binary-preview.json)

The result counts compatible original words, exhibits one when available and records the first disabled step separately from projection mismatches. It derives the counts by combining per-position histories under the initial histogram quotas. The checker recomputes these layers for every input. By default it additionally enumerates all words when the full word space has at most 100,000 elements. Generic nonlocal edits and arbitrary word-level lift relations fall outside this representation.

For exact binary-cell storage and access comparisons, run `python3 tools/engines/linked_witness_views/resources.py --output /tmp/linked-cells.json --svg-dir /tmp/linked-cells`. This measures the model's cell probes and updates. The displayed HTML stores additional interaction state.
