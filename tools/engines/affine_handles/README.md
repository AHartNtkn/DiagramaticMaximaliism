# Derive movable coordinates from linear preservation requirements

Suppose a state consists of named real quantities. You know which linear combinations must stay fixed and which scalar bounds hold throughout a change. This engine constructs coordinate drawings in which moving one selected point implements a legal change. You can inspect the initial drawing, try a specific drag, or request a path to another state.

## Try a fixed-margin table

From the repository root, run the producer and the independent mathematical checker. Paths to example inputs resolve inside the engine directory.

```sh
python3 tools/dm.py run affine_handles examples/margins.json /tmp/margins.json --svg /tmp/margins.svg
python3 tools/dm.py check affine_handles examples/margins.json /tmp/margins.json
python3 tools/engines/affine_handles/drag.py tools/engines/affine_handles/examples/margins.json c0001-p1 -- -3/4
```

The source is a two-by-two table with given row and column sums. Start at $(1/4,3/4,3/4,1/4)$ in row order. Every legal displacement is a multiple of $(1,-1,-1,1)$. The four choices of pivot yield four charts. The last command selects the top-right entry and drags its point down by $3/4$, ending at $(1,0,0,1)$. All four table cells change. Three of the four drawn coordinates stay fixed. The shell command uses `--` before a negative rational displacement. The SVG compares raw and derived positions for the first requested gesture. If no gesture was requested it depicts the initial state. [Example input](examples/margins.json)

## Supply a subject and inspect the answer

Give distinct string `labels`, a list of `observations` (one linear coefficient row per preserved reading), an `initial` vector, and a `targets` list. Each target specifies a unique `name`, its endpoint `values`, and optionally its own `start`. Set `targets` to `[]` to obtain charts without requesting paths. Optional `immutable` coordinate indices add preserved readings. Optional `lower_bounds` and `upper_bounds` accept a rational per coordinate, or `null` for an unbounded endpoint. Use integers and exact rational strings.

The JSON answer gives every support-minimal kernel line as a primitive direction $c$, and each line's full interval of legal parameters at the initial state. A chart chooses a key $j$ with $c_j\ne0$. Its selected mark reads $q_j=x_j$. Each other mark reads $q_i=x_i-(c_i/c_j)x_j$. Holding these readings fixed forces $x'=x+(\Delta q_j/c_j)c$. The figure prints the actual linear readings beside the rails. For further gestures, give `drag.py` the chosen chart identifier and a signed **mark displacement**. Its optional `--state` takes a JSON list of coordinates from the previous answer. The stored circuit interval is measured in units of $c$, so its orientation can reverse relative to the mark. Check intervals afresh at each state.

Every requested legal endpoint has a path of at most $n-\mathrm{rank}(A)$ gestures. Every intermediate coordinate stays between its starting and requested ending values. Each step takes a sign-compatible circuit until one more residual vanishes, lowering the dimension of the kernel on the remaining support. The catalog can have exponentially many lines. The finite-direction worst-case lower bound is the dimension of the feasible affine hull, which can be smaller than the reported nullity when bounds force coordinates.

The designer supplies the quantities, desired invariants, and any endpoint task. The method supplies calibrated linear rails, one moving point per gesture, and a preference for a pivot that minimizes the largest source displacement per unit drag. It derives the chart formulas, available motions, legal intervals and paths. Selecting another eligible pivot retains that coordinate as the actual handle. One moving point can entail many source writes, extra work to read a raw quantity, or a costly chart switch. A command accepting a full endpoint can make the same change in one invocation. These different costs determine which interface suits a task. [Mathematical construction, costs and selection obstructions](../../../archive/docs/research/responses/incorporated/bundle-18feb17/Q125-round-01/Q125-resolution.md)
