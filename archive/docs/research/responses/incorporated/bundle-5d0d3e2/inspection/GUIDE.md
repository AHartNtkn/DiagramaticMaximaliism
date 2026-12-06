# Exact passage ledger and inspection round

This release accepts the public finite passage maps and supports the response's stated inspection: one closed walk traverses every undirected passage exactly once; revisiting a place is allowed. It returns a complete round or a concrete impossibility witness. `PROOF.md` justifies that decision for every eligible native graph, subject to execution resources.

The active input is the original supplied source. `artifacts/original.svg` and `artifacts/original.png` are actual exports from it. `artifacts/respondent-contrast.svg` and its PNG show the contrast already supplied in the first response. That contrast is not a fresh evaluation case.

## Run the release

Use a writable copy of this directory. Keep the frozen release unchanged. Python 3 and its standard library suffice for all native operations, decisions, certificates and SVG. PNG export additionally requires Inkscape. The delivered controls are terminal commands; there is no browser or undisclosed click interface.

From the copy, the following commands run on the shipped original input:

```sh
python -B native_cli.py record
python -B round_view.py read '{"read":"analysis"}'
python -B round_view.py solve --output artifacts/plan.json
python -B round_view.py check artifacts/plan.json
python -B round_view.py render --output artifacts/current.svg
python -B round_view.py render --format png --output artifacts/current.png
```

`solve` emits the complete native record, input controls, degree/reachability facts, complete action, and checkable certificate. `check` independently checks the saved action and witness against the currently installed input without calling the round constructor. It checks the selected start and valid edge-order name; it does not certify historical execution of a particular constructor order.

Use `native_cli.py install` to install a different complete eligible JSON record in the writable copy. The command accepts a path, or `-` to read a complete JSON record from stdin. Installation validates and canonicalizes the record before replacing `native/active.json`. Regenerate the view and report afterward: existing exports remain snapshots of their earlier input. `check` rejects a saved report if its native record differs from the installed graph.

The exact input schema is unchanged: precisely `vertex_count` and `edges`; integer vertex count at least three; unique unordered pairs of distinct in-range integer vertices; every vertex incident to an edge. Booleans, loops, duplicates including reversed duplicates, isolated vertices and extra record fields are rejected. No empty-passage case is eligible.

## Read the figure

The left table lists native vertex labels, degree, degree parity, and reachability class. Two labels have the same class exactly when a native walk joins them. `C0`, `C1`, … order these classes by least vertex label. Class labels are derived facts, not extra native vertices.

The middle table assigns `e0`, `e1`, … to the complete lexicographically sorted list of canonical endpoint pairs. Each row displays the two exact native endpoints of that passage. These references are local to the current graph. Installing a different graph may change which pair is named `e3`; the endpoints, not the ordinal alone, determine its native denotation.

The right table lists the proposed ordered traversal. A row `v3 → e5 → v6` means traverse native passage `e5` from vertex 3 to vertex 6. Every repeated `v3` denotes the same native vertex 3. It is not a new vertex. A complete accepted plan has exactly one traversal row per native edge and its final vertex equals its initial vertex.

The decision strip uses the complete native record. A displayed page need not display every vertex or passage. Every table prints its page and row interval. Omitted rows do not assert absent passages. Positions, spacing, widths and line lengths have no graph-theoretic denotation.

The prefix control marks which passages the proposed plan has used by the selected step. The ledger prints `done @ t` or `unused @ t`; `t` is that passage's unique step in the plan. The selected step is also printed above the tables. Gold marks a selected vertex and incident rows. The selected step uses green fill. All these meanings also have text or exact JSON readings.

For decline, the right panel displays one of two witnesses. A cut partitions the vertices into two nonempty sets, with a native edge on each side and no edge joining the sides. Alternatively, a vertex has an odd number of incident edges. Both are sufficient impossibility proofs; the saved report supplies their complete native references.

## Choose and inspect a plan

On the shipped original source these complete commands select an alternative construction and inspect its third step:

```sh
python -B round_view.py solve --start 6 --edge-order descending --output artifacts/from-6.json
python -B round_view.py read '{"read":"step","start":6,"edge_order":"descending","index":3}'
python -B round_view.py render --start 6 --edge-order descending --step 3 --focus 6 --output artifacts/from-6-step-3.svg
python -B round_view.py read '{"read":"edge","edge":5}'
python -B round_view.py read '{"read":"incidence","vertex":6}'
python -B round_view.py read '{"read":"reachable","vertex":6}'
```

`--start` selects a native initial vertex. `--edge-order ascending` or `descending` determines the order in which the constructor scans local passage references. These controls can produce different valid rounds; they do not promise to enumerate every possible round. On an impossible input they preserve the justified decline.

`--step 0` displays the unused state before traversing any edge. The default selects the whole plan. For decline, only step 0 is valid. `--focus` changes emphasis only. It neither changes the plan nor moves the page.

The three pages are selected independently and are numbered from zero. Page size ranges from 1 to 30. For a table with `N > 0` rows, valid page indices are `0` through `ceil(N / page_size) - 1`. A decline has no traversal rows, and its only step page is 0. This original-source command deliberately shows partial tables:

```sh
python -B round_view.py render --page-size 3 --vertex-page 2 --edge-page 1 --step-page 1 --step 3 --focus 6 --output artifacts/paged.svg
```

The selected step appears in the header even when its row is on another page. No page changes automatically.

## Check an independently chosen action

`judge` checks the complete supplied action. It accepts any round meeting the response's rule, including rounds different from the constructed plan. These commands evaluate the first response's concrete action on the shipped source and an incorrect decline:

```sh
python -B round_view.py judge '{"type":"round","vertices":[0,3,6,1,4,7,2,5,0]}'
python -B round_view.py judge '{"type":"decline"}'
```

For a syntactically valid round, the result lists every edge's traversal multiplicity, all missing edges, and repeated edges. Native adjacency and closure are checked first. `judge` does not turn a failed action into an accepted alternative.

## Retained access and verification

`native_cli.py` retains every supplied native query, walk check, action-syntax check and installation control. `old_view.py` retains every supplied count reading and image control. Those native observations were available before this repair. Their availability is not credited as a new discovery.

```sh
python -B native_cli.py neighbors 0
python -B old_view.py read '{"read":"summary"}'
python -B round_view.py --help
python -B round_view.py render --help
python -B verify_round_view.py
```

`Q-REVISED.md` gives the complete reading grammar and denotations. `PROOF.md` gives the general decision and readback proofs. `SCOPE-AND-ATTRIBUTION.md` states provenance, resource limits and the boundary of the result. Successful finite tests support implementation checks; the general theorem is justified by the proof, not by counting examples.
