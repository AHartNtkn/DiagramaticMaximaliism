# Choose a drag representation

Supply the state and move data, a finite list of candidate encodings, and the pointer queries in the [folded-parabola specification](data/folded_parabola.json) or another [example](data/). For discrete moves it derives nearest-target boundaries, ambiguous targets, return gestures, repaint area and the distinctions the supplied reader can see. For a supported curve it computes exact projection and branch information. The report gives each candidate's measurements and the nondominated candidates.

The parabola example distinguishes a query with a unique nearest point from one with two equally near points. A tied projection requires an interaction decision even though the underlying curve is smooth. The frontier compares the supplied candidates under the engine's metrics.

Run from the repository root.

```sh
d=tools/engines/dragology
python3 "$d/synthesize.py" "$d/data/folded_parabola.json" --output /tmp/dm-drag.json
python3 "$d/checker.py" "$d/data/folded_parabola.json" /tmp/dm-drag.json
```
