# Can a pinned reading change?

Choose a legal specimen, lock some readings at their current values, and challenge another reading. The diagram distinguishes a value forced on every compatible specimen, one fixed only on the selected component, and one that changes along a continuous drag. A different specimen comes with its native coordinates. A drag comes with an exact path that preserves all the pins. [Open the calibration example](examples/calibration.html)

## Keep the specimen and change the locks

Take a linear calibration curve with offset $a$ and slope $b$, and an additional coordinate $t$. At the specimen $(1,0,1)$ the squared readings at 0 and 1 both equal 1. The squared midpoint reading is also 1.

- Lock both end readings. The signed values $a$ and $a+b$ each have constant sign along any legal path. With those signs fixed, a drag cannot change the midpoint reading. The compatible calibration $(a,b,t)=(-1,2,0)$ has midpoint reading 0. The diagram separates it from the selected calibration by a pinned sign.
- Also lock the load $a^2+b^2+t^2$ at 2. Opposite end signs would require $|b|=2$, already too large. The remaining branches both force midpoint reading 1.
- From all three pins, release the reading at 1. On the selected branch $a=1$ a circle $b^2+t^2=1$ becomes available. A drag from $(1,0,1)$ to $(1,1,0)$ changes the midpoint reading from 1 to $9/4$.

The marks bind a root sign to its source reading and a metric section to its branch. Branches with the same proved reading point to a shared value. Open the equations to inspect the exact quadratic restriction. For a drag, the graph previews the challenge value along the certified path. Its pixel positions are approximate. [Source laws and readings](examples/calibration.json) · [Original specimen and locks](examples/locked.json)

Run from the repository root with Python 3.10 or later and SymPy. The launcher resolves input paths relative to the engine directory.

```sh
python3 tools/dm.py run pinned_readings releases examples/calibration.json examples/locked.json /tmp/releases.json --html /tmp/releases.html
python3 tools/dm.py check pinned_readings examples/calibration.json /tmp/releases.json --query examples/locked.json
```

Open the generated HTML and change **Retained pins** to inspect each of the eight cases. For one query, replace `releases` with `solve`. Provide a new source and query to generate a figure for other admitted inputs. Release enumeration produces a certificate for every subset of the requested pins and records the inclusion-minimal releases allowing a different value or a drag. Several pins may have to be released together.

## Input and guarantee

A source has distinct coordinate names, an optional list of affine equality laws (each expression equals zero), and a nonempty dictionary of named polynomial readings. An optional `name` supplies the title. Use exact rational coefficients and Python arithmetic syntax, including `**` for powers. After restricting to the affine laws, each reading must be affine, the square of an affine form, or a nonnegative quadratic with positive-definite quadratic part. The positive-definite parts of the last kind must be proportional. A query gives a legal `point` in the native coordinate order, a list of `pins`, and a `challenge` reading name. Coordinates admit integers, exact arithmetic strings such as `"sqrt(2)"`, and selected real roots such as `{"poly":[1,0,-2],"interval":[1,2]}`. Coefficients run from highest to lowest degree. Interval endpoints must be rational and isolate one distinct root strictly inside.

Each nonzero square lock gives two possible signed branches. Differences of proportional range equations give affine constraints. Intersecting the resulting affine space with the remaining metric level gives an empty set, a singleton, an ellipsoid section, or two isolated points. On a connected ellipsoid the quadratic reading is constant precisely when its restricted linear term vanishes and its quadratic part is proportional to the restricted metric. Two isolated points are tested separately. A family of lines, sign branches, affine rows and ellipsoid sections forms the supplied diagram language. The producer derives which marks occur and the source coordinates of the witness and path.

An unsupported source produces an explicit scope result. Exact arithmetic, affine elimination and section geometry are shared with the checker. The checker reconstructs the source constraints and validates branch coverage, each proof of constancy, separator and path formula. Passing `--query` additionally verifies that the result answers the originating locks and challenge. There may be exponentially many sign combinations and release sets. A symbolic elimination and connectivity procedure with the same preparations is a valid comparison. [Mathematical scope and review](../../../archive/docs/research/addressed/Q143.md)
