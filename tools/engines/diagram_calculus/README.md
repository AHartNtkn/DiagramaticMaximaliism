# Derive a calculus for linear maps from finite scalar tables

Given addition, multiplication, zero and one on a finite set, this engine constructs parts for building linear maps and determines which small replacements preserve meaning. Inputs and outputs are ordered coordinate lists. Putting diagrams side by side takes their block sum. Connecting matching outputs to inputs composes their matrices. The tables determine the gate labels and equations. The engine supplies these assembly operations, directed acyclic wires, and bounds for discovering gates and rules.

## Compare two routes with a single route

The example compares a wire with a circuit that copies its input onto two routes and adds them back together. Its addition is XOR. At input `on`, the two routes give `off` and the wire gives `on`. Changing the lower-right entry of `add` from 0 to 1 changes the model to Boolean OR. The same two diagrams then agree at every input and can replace each other inside any compatible diagram. [Example source](examples/two-routes.json)

Run from the repository root.

```sh
d=tools/engines/diagram_calculus
python3 "$d/guide.py" run "$d/examples/two-routes.json" --out /tmp/two-routes.json
python3 "$d/guide.py" check "$d/examples/two-routes.json" /tmp/two-routes.json
python3 "$d/guide.py" test
```

## Describe a subject or an equality

- **Scalar tables alone.** Supply `elements` as distinct nonempty strings, `zero` and `one` as their zero-based indices, and `add` and `mul` as square tables of indices in that order. The engine checks the commutative semiring laws. It returns a signature with one labelled gate per matrix with one to three ports in total. A `2 → 1` gate adds its two inputs with the displayed coefficients. A `1 → 2` gate sends two multiples of its input onward. Zero-width boundaries are allowed.
- **An equality.** Supply a JSON object with `tables`, `left` and `right`. Each side has input width `m`, output width `n`, a topologically ordered list of gate keys in `nodes`, and the `edges`. Each edge `[s,i,t,j]` connects output port `i` of node `s` to input port `j` of node `t`. Node −1 denotes the external input and node number `len(nodes)` the external output. Every port has exactly one wire. A crossing leaves connections unchanged. The compiler’s `generators` field lists keys with their types and matrices.
- **A context.** Optionally supply `context` in the same graph format, with a single `"$hole"` node having the input and output widths of the two sides. Substitution joins all matching ports, including direct through wires. The report separately gives `patch_judgment` and the judgment on the two plugged diagrams. A zero gate following the hole can make different patches agree in that particular context.
- **Separate files.** Both `run TABLES --left LEFT --right RIGHT` and `check TABLES RESULT --left LEFT --right RIGHT` accept the two sides separately. Omit `--out` to write a result to standard output.

## Read the proof

The field `one_bounded_rule` tests whether the pair itself is an equation with at most three input wires, three output wires and six gate vertices across both sides. This finite rule predicate presents equality at **every finite width and depth**. The guarantee follows by reducing each diagram to the canonical diagram for its matrix, using the bounded copy, addition, coefficient and interaction laws. It does not require storing all pairs of small drawings. Open expressions with different boundaries cannot be compared as an equality.

For a practical proof, the engine translates each gate output to a vertex that sums its incoming weighted edges. A normalization removes internal vertices, adds parallel coefficients and erases zeros. Each `ELIM` step records every incoming/outgoing edge pair at one vertex. Its inspection cost can grow with the degree. Each `ADD` uses one cell of the supplied addition table. The checker replays the steps from the original port diagrams and cross-checks the resulting sparse matrices by propagating coefficients directly. Unequal matrices give a concrete separating input, a unit vector, and the two readings at a named output position.

Completeness concerns equality of linear maps, including equality in contexts. Binary products of two variable inputs lie outside this language. The construction gives no shortest-proof, proof-identity, unique-medium or perceptual-optimality guarantee. [Normal-form argument and rule bounds](../../../archive/docs/research/responses/incorporated/bundle-18feb17/Q123/Q123-resolution.md) · [PROPs for linear systems](https://arxiv.org/abs/1505.00048)
