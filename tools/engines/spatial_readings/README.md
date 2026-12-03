# Derive spatial evidence for pair feasibility

Two records can be related by the existence of an adjustment. If the adjustment constraints are rational linear inequalities in the difference of the records and auxiliary variables, the designer can derive rulers on which their endpoints decide feasibility. A reader can cite the marks that justify either answer. The construction works for any finite list of records with rational coordinates of unrestricted precision.

## Try a change with a joint limit

A record has two coordinates. A proposed change has increments $d_x,d_y$. An allowance $t$ must satisfy $d_x\le t$, $-d_x\le t$ and $t\le 2$. The second increment must lie between zero and three. The increments together may sum to at most four. The input supplies these inequalities and six records. It specifies no rulers, projected coordinates or choice of endpoint test. [Source](examples/trimmed_changes.json) · [Generated diagram](examples/trimmed_changes.svg)

From the repository root, with Python 3.10 or later, run

```sh
python3 tools/dm.py run spatial_readings examples/trimmed_changes.json /tmp/change-proof.json --svg /tmp/changes.svg
python3 tools/dm.py check spatial_readings examples/trimmed_changes.json /tmp/change-proof.json --svg /tmp/changes.svg --pairs
python3 tools/engines/spatial_readings/reader.py /tmp/change-proof.json origin corner
```

The dispatcher resolves relative input paths inside the engine directory. For a source elsewhere, pass its absolute path. The diagram shows one row per record on each ruler. Reading a pair uses the horizontal coordinates of their marks.

| Derived coordinate | What the reader can inspect |
|---|---|
| Second coordinate | The target point lies in the source record’s interval from its coordinate to three units above it. This enforces the asymmetric range. |
| First coordinate | Two intervals, each extending one unit on either side of its record’s coordinate, have overlapping horizontal projections exactly when the change is within two units. |
| Sum of both coordinates | The target point must be at or below the source record’s threshold on this ruler. Its threshold is its own sum plus four. |

Moving from `origin` to `edge` satisfies all five endpoint comparisons, including equality on the sum ruler. Moving to `corner` satisfies the separate-coordinate bounds, but its sum is five. The reader cites the point for `corner` beyond the threshold for `origin`. Moving to `outside` exceeds the sum threshold by just $1/1000$. Integer ranks keep that distinction visible even if a rounded affine plot would erase it. Increasing the joint limit to five makes the entire third ruler unnecessary. [Executable variations](test_geometry.py)

## Supply a task

Supply `dimension` (positive), `auxiliary_dimension` (nonnegative), and an `inequalities` array. Each row `{"a": [...], "b": ...}` means $a\cdot(z,u)\le b$, where $z=y-x$ and $u$ is existentially quantified. Use JSON integers or exact rational strings, including fractions such as `"1/7"`. Two opposite rows express an equality. Optional `records` are objects with a distinct string `id` and a `values` list of the stated dimension. A `name` supplies the figure title. An optional nonnegative `panel_budget` asks whether that many channels suffice.

The JSON certificate includes the elimination stages, facet witnesses, selected axes, source-bound marks and a runtime `scene`. The reader accepts either the certificate or its `scene` field on its own. A positive answer cites every facet comparison. A negative answer cites one failed comparison and gives the number inspected to find it. Use the checker without `--pairs` to verify the structural construction and each record's marks. The optional pair check also compares the result with direct source feasibility for every loaded ordered pair. Request `--svg` on both commands to draw and verify the order-preserving integer ranks. Run without `--svg` to get the exact source classification if the projection is empty or lower-dimensional.

## Where optimality comes from

The reader language provides scalar rulers, independent affine placement of marks for each record, and one fixed observation on each ruler. The available observations are point order, point equality, interval membership, intersection and inclusion. The reader takes their conjunction. Eliminating the auxiliary variables gives a polyhedron of permitted differences. Remove redundant bounds and group its facet normals up to scale and sign. Each group supplies one ruler. The compiler uses order for a one-sided bound, interval overlap for a symmetric band and point membership for an asymmetric band. That final glyph convention breaks ties between equally economical constructions.

For a nonempty full-dimensional projection, the number of distinct unoriented facet normals is the exact minimum channel count. An interval whose affine endpoints are ordered for *all* input records must have fixed width. Translating both records together preserves the task, so every valid endpoint comparison depends only on their difference. One allowed observation can therefore supply bounds on at most one normal line. Every facet needs an actual boundary of an accepting comparison. The whole space needs zero channels. The engine detects lower-dimensional and empty projections and leaves channel optimization there unclassified.

For a fixed task, loading $n$ records stores linearly many endpoint keys. A table explicitly indexed by every ordered pair has quadratically many entries. A symbolic index storing the same endpoints supplies the identical comparisons and witnesses. Ranking the endpoints costs sorting, changes lengths and may require a growing viewport. The minimum measures observation channels in the specified language. It makes no prediction about which diagrams people find easiest to read. [Theorem and independent assessment](../../../archive/docs/research/addressed/Q121.md)
