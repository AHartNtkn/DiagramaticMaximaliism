# Q189 — executable construction language

This package accompanies the complete mathematical resolution in
`Q189-resolution.md`. It requires Python 3.10 or later and only the standard
library. No installation, service, account or network access is required.

## Run

```sh
python3 q189_language.py selftest
python3 q189_language.py demo --out-dir demo
python3 q189_language.py build demo/brief.json --out-dir rebuilt
```

The first command performs the exhaustive finite checks and prints their counts.
The second compiles a native state-family brief, renders the derived diagram,
constructs two independently authored fragments, and exercises the separating
context and loop control. The third reproduces a construction from its native
brief. SVG files can be opened directly in a browser or vector-image viewer.

## Native input and authored input

`demo/brief.json` lists allowed native assignments and no graphical edges. The
compiler verifies empty/full assignments, union and intersection closure, and
separation of observation identities, then derives all prerequisite implications
and their cover relations.

An author can instead supply a complete finite drawing, for example:

```json
{
  "events": ["draft", "review", "test", "release"],
  "edges": [
    ["draft", "review"],
    ["draft", "test"],
    ["review", "release"],
    ["test", "release"]
  ],
  "boundary": ["draft", "release"]
}
```

An edge `["draft", "test"]` means every native assignment selecting `test`
also selects `draft`. Repeated edges do not add requirements. Directed cycles
are refused in this edition because they would equate distinct named Boolean
observations. A cycle does not make the allowed-assignment family empty.

`build` writes `construction.svg` and `construction.json`. The JSON lists the
authored edges, cover edges, full order, allowed assignments, and exact boundary
order. An exported JSON file can be imported again; when it supplies both edges
and assignments, their native meanings must agree.

## Programmatic operations

The public functions and class are fully implemented:

- `compile_family(events, states)` discovers the order from native assignments.
- `compile_lattice(elements, join, meet, bottom, top)` validates complete native
  operation tables, derives the join-irreducible tests, and returns state readback.
- `Drawing(events, edges)` validates a finite directed presentation.
- `Drawing.add_edge(before, after)` maintains reachability incrementally and
  returns an explicit cycle in `CycleError` on refusal.
- `Drawing.trace(boundary)` computes the induced boundary order, including paths
  through private observations.
- `interface_glue_check(left_boundary, right_boundary)` uses only the two
  certified boundary diagrams to decide compatibility.
- `glue(left, right, common)` constructs the full joined native diagram. Exactly
  the explicitly listed identities may coincide; undeclared collisions fail.
- `Drawing.ideals()`, `Drawing.covers()`, and `Drawing.same_native_family(other)`
  provide native readback, normal form, and full named equality.

The boundary-only compatibility checker and full `glue` have different jobs.
The former does not inspect private diagrams. The latter constructs and checks a
full reference result for explicit readback; it is not a claim of constant-cost
merging or a compact output algorithm.

## Costs and scope

SVG and JSON export explicitly enumerate all native states by trying subsets.
That can take exponential time in the number of tests. Neither the mathematical
language nor its boundary guard requires that enumeration.

The program implements the distinct-test edition. The report additionally proves
the synchronized-test alternative and the fixed-page identity-reference
convention. The SVG renderer uses upward placement and may relocate marks.

`selftest-results.json` records the executed finite checks. They test the program;
the report proves the results for arbitrary finite size. The checks include a
counterexample showing that boundary equality does not preserve hidden state
counts.

The renderer first tries a compact layered arrangement. If a stroke would cross
an unrelated vertex mark, it switches to a scaled strictly convex arrangement.
The latter can use a large page. Crossings between strokes alone do not identify
observations.
