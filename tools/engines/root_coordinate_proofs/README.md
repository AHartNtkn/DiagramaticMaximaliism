# Draw a polynomial claim in root coordinates

Supply a bounded real polynomial model and a claim, quantity, witness condition or fibre-count task. The engine partitions the source into sign-invariant cells by cylindrical algebraic decomposition. It constructs coordinates within each legal cell, checks how the task depends on the ordered roots, and compiles the declared edits. An illustration at a selected state includes its source coordinates, its chart and the exact inference. The atlas carries the evidence across the entire specified real domain.

## Run a proof and edit its source

From the repository root, choose a new output directory. The registry resolves relative input and command paths inside this engine directory. Use absolute paths for files elsewhere.

```sh
python3 tools/dm.py run root_coordinate_proofs examples/parabola.json --out /tmp/root-proof --commands examples/parabola.commands.jsonl
python3 tools/dm.py check root_coordinate_proofs examples/parabola.json /tmp/root-proof/program.json
```

Open `/tmp/root-proof/diagram.svg`. On the supplied parabola the claim is $y\ge 2$. Substituting its equation gives $y-2=(x-1)^2$, whose sign is nonnegative on both sides of the double root. The initial point is $(3/4,33/16)$. After the declared increment, `after.svg` shows $(1,2)$, where equality holds. The complete command outcomes are in `replay.json`. The exact coordinates and evidence for each figure are in `snapshot.json` and `after.json`. [Source and claim](examples/parabola.json) · [Commands](examples/parabola.commands.jsonl)

To issue your own commands, load the checked program and enter one JSON object per line. For example, enter `{"op":"edit","id":"increment"}`, then `{"op":"svg","path":"/tmp/current-proof.svg"}`.

```sh
python3 tools/engines/root_coordinate_proofs/interact.py tools/engines/root_coordinate_proofs/examples/parabola.json /tmp/root-proof/program.json
```

Use `show` to inspect the current state, and `fiber` with a `parameter` for an exact fibre-count task. `--view identity` or `--view normalized` selects a generated coordinate presentation for the figure. Use `--inspect` to permit explicit state or chart resets. These are inspection operations. Commands declared by the subject retain their stated guards and effects. [Fibre classifications and assignment choices](examples/reactor.json)

## Check a text contrast threshold

For ordinary text subject to the WCAG 2.2 minimum contrast of 4.5 to 1, fix the background relative luminance at $9/50$. Which foreground luminances work? Let $L$ range from zero to one. Depending on which colour is lighter, either $(L+1/20)/(9/50+1/20)$ or its reciprocal must reach $9/2$. The brief supplies these two tests. The generated atlas partitions the entire interval at the exact thresholds. The passing foregrounds are $[0,1/900]$ and $[197/200,1]$, including both boundaries. At background $1/5$ the dark interval extends to $1/180$ and even a white foreground falls short. Computing the relative luminances from encoded colours is a separate step in applying the standard. [Source brief](examples/text-contrast.json) · [Contrast requirement](https://www.w3.org/TR/WCAG22/#contrast-minimum) · [Ratio](https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio) · [Relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance)

```sh
python3 tools/dm.py design tools/engines/root_coordinate_proofs/examples/text-contrast.json --out /tmp/text-contrast
```

## Specify a new subject

| Field | Meaning |
| --- | --- |
| `format`, `variables`, `units` | Use `root-proof/1` and give distinct variable identifiers and unit `"1"` for every dimensionless variable. |
| `window` | One closed bounded interval per variable. Use integers or exact rational strings. |
| `model`, `hypotheses` | Optional Boolean formulas. For example `{"=":"y-x^2"}` requires a polynomial to equal zero. Use `=`, `!=`, `<`, `<=`, `>` or `>=`, and combine formulas with `and`, `or` or `not`. |
| `task` | Use `{"kind":"prove","claim":...}`, `{"kind":"value","expression":...}`, or `{"kind":"witness","condition":...}`. A `fiber_count` task names its parameter and gives named classifier formulas for the second coordinate. |
| `edits` | A `map` gives polynomial `updates` indexed by source coordinates. An `assign` gives constant `values` for a subset and leaves the other coordinates to be solved from the original constraints. Each edit has an `id` and can have a `when` guard. |
| `initial`, `name` | Optional original source point and display title. Without an initial point, the program displays a certified counterexample, witness or chart sample where one is available. |

Polynomials use variable names, sums, products, nonnegative integer powers and division by a nonzero rational constant. Rational and real-algebraic values have exact finite encodings at runtime. The finite decomposition certifies whole real cells. Fibre counting currently uses one parameter and one other real coordinate. Interactions take finitely encoded rational or real-algebraic source states. The SVG depicts root order and identities schematically. Its screen positions carry no certified metric scale. General multivariate decomposition can be expensive; failure to finish gives no verdict.

A disproved claim includes a source counterexample. A proof with `nonvacuous: false` has no legal hypothesis-satisfying state. An empty model has no drawable state. A partial assignment can leave multiple legal targets; the response preserves the choice until the user supplies a target witness. The checker re-derives the mathematical assertions from the original request and the atlas or program. It shares the exact scalar, polynomial and projection arithmetic with the producer. [False claim](examples/false_claim.json) · [Witness](examples/witness.json) · [Changing the hypothesis branch](examples/branches.json) · [Exact bounds and proof](../../../archive/docs/research/addressed/Q117.md)
