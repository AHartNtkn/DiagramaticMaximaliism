# Audit of the independent raster reading

## Separation of the two steps

The original `independent-visual-reading.md` is preserved unchanged. That
response used only the supplied raster figure and reading legend at its reading
step. After the response was sealed, the parent disclosed a transcription
error and authorized reading `q184/native.json` for this audit. The present
audit is therefore subsequent verification, not a second blind reading.

## Exact result

The source row identifier is **`4nrak4`**. The raster response transcribed it as
`4hrak4`. This is one identifier error. It affects two of the seven excluded-pair
names in the response and the same row's name in the example completion.

| Result | Audit |
| --- | --- |
| Forced pair `tjmm52 -> 836fwa` | Recovered with exact native identifiers |
| Seven excluded dot positions | All seven positions were recovered |
| Exact excluded-pair identifiers | Five of seven were exact; two used the misread row identifier |
| Prefix exhaustion argument | Correct for the displayed incidences and source law |
| Independent 3-row, 1-row, and 4-row construction | Correct |
| Example completion | Uses valid distinct-column choices after substituting the correct row identifier |
| Original statement that all labels were legible | Too strong: one label was misread |

The two corrected exclusions are:

- `4nrak4 -> fg5qgj`;
- `4nrak4 -> 836fwa`.

The other five exclusions require no correction:

- `tjmm52 -> fg5qgj`;
- `tjmm52 -> 7kvhjr`;
- `see3z6 -> 3fp7wb`;
- `t2juq9 -> 7kvhjr`;
- `udv6y2 -> 836fwa`.

## Independent native check

Enumerating all injective row-to-column choices from `native.json` gives 15
completed constructions. Their union of selected pairs excludes exactly the
seven pairs above; their intersection is exactly
`{(tjmm52, 836fwa)}`. This audit used the following complete code, from the
directory immediately above `q184`:

```python
import itertools
import json
from pathlib import Path

x = json.loads(Path("q184/native.json").read_text())
rows, columns, allowed = x["rows"], x["columns"], x["allowed"]
solutions = [
    p for p in itertools.permutations(range(len(columns)))
    if all(allowed[i][p[i]] for i in range(len(rows)))
]
native_pairs = {
    (rows[i], columns[j])
    for i in range(len(rows))
    for j in range(len(columns))
    if allowed[i][j]
}
selected_sets = [
    {(rows[i], columns[p[i]]) for i in range(len(rows))}
    for p in solutions
]
supported = set.union(*selected_sets)
forced = set.intersection(*selected_sets)
excluded = native_pairs - supported
assert len(solutions) == 15
assert forced == {("tjmm52", "836fwa")}
assert excluded == {
    ("tjmm52", "fg5qgj"),
    ("tjmm52", "7kvhjr"),
    ("see3z6", "3fp7wb"),
    ("4nrak4", "fg5qgj"),
    ("t2juq9", "7kvhjr"),
    ("4nrak4", "836fwa"),
    ("udv6y2", "836fwa"),
}
print(json.dumps({
    "completions": len(solutions),
    "excluded": sorted(excluded),
    "forced": sorted(forced),
}, indent=2))
```

## Scope of the evidence

This is a successful software-agent recovery of the structural restriction
with a recorded identifier-transcription failure. It is not complete optical
transcription success and is not evidence of spontaneous human noticing.
The subsequent native check does not erase that failure.

The parent reports that a separate typed-SVG reader recovers all seven exact
identifiers. That result was not independently inspected in this audit: its
permitted input was the native JSON only. It should be supported by that
reader's own executable evidence, rather than attributed to the raster reading.
