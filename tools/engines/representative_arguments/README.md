# Derive a graphical argument for a family

A pair of walks can witness a claim only if they agree on every shared endpoint or edge the claim requires. A polynomial can be nonnegative at every supplied observation and negative at a new setting. In both cases the tool can derive *which observations support a single inference*. The designer supplies the native laws, target and allowed observations. The construction determines compatible supports and shows how to read one on a fresh instance. Python and SymPy are required.

## From a network claim to actual walks

```sh
python3 tools/dm.py run representative_arguments examples/shared.json examples/roads.json /tmp/shared-argument
python3 tools/dm.py check representative_arguments examples/shared.json examples/roads.json /tmp/shared-argument
```

Open `/tmp/shared-argument/diagram.html`. The page draws the supplied native vertices, shows the two walks and identifies their shared final edge. The two occurrences of `record_ed_41` refer to the same edge record. The source is a finite premise graph with public vertices and a goal consisting of walks of specified lengths and labels. Repeated vertex variables refer to the same vertex. Repeated edge slots refer to the same edge. The instance supplies a label- and incidence-preserving match of the premise into another graph. [Source](examples/shared.json) · [Recipient and premise match](examples/roads.json)

A column represents a whole candidate tuple of edges in the premise graph. It contains a 1 in a normalization row and a violation bit for every tested label, incidence or equality. The target asks for total weight one with zero in every violation row. With nonnegative weights a tuple that violates any requirement must receive zero weight. A surviving tuple supplies the complete witness. Its image under the premise match supplies the reader's actual walk, even when distinct vertices merge. Failure on the premise graph itself gives a counterexample. Translating a goal with $r$ edge positions on a premise with $E$ edges prepares $E^r$ candidates before testing compatibility. Add `--limit N` when drawing to stop before preparing more than $N$ candidates. A budget stop leaves validity open.

## From nonnegative measurements to a value at a fresh setting

```sh
python3 tools/dm.py run representative_arguments examples/box.json examples/sample.json /tmp/box-argument
python3 tools/dm.py check representative_arguments examples/box.json examples/sample.json /tmp/box-argument
```

Each named observation supplies an evaluation point and the premise that its value is nonnegative. The subject supplies a rational box, a list of monomial exponents and optionally nonpositive coefficient constraints. A native instance gives coefficients in the same order and a query point. Use integers or exact fractions as `[numerator, positive denominator]`. [Polynomial family](examples/box.json) · [Coefficients and selected point](examples/sample.json)

The example takes $f(x,y)=1+x+2xy$ on $[0,2]\times[1,3]$. At $(1/2,2)$ the four evaluations have weights $3/8,3/8,1/8,1/8$. The values $1,1,7,15$ give $7/2$. Moving to a side of the box removes two contributions. The page plots supplied measurements for one or two coordinates, displays the exact weighted calculation at all dimensions and links the full proof. Direct evaluation from the coefficients checks the result.

Each column now contains the monomial values at one measured point. A coefficient inequality contributes another column. Solving $A\lambda=b$ with $\lambda\geq 0$ yields an evaluation identity when both sides are multiplied by the native coefficient vector. The same procedure that removed incompatible walk tuples here selects sufficient observations and weights. For a nondegenerate full separately affine family, the corner values are independent and determine a unique weighted reading. Knowing all signs suffices to infer nonnegativity without fetching their magnitudes.

A global `CERTIFIED` identity works over the declared box. A `GUARDED_ATLAS` supplies a complete set of pointwise candidate bases for the constant rational columns. A point without a valid basis has no nonnegative observation identity there. The selected polynomial may nevertheless have a positive value. A negative direct evaluation with all observation premises checked yields a native `COUNTEREXAMPLE`. Basis enumeration can be combinatorial. The general semialgebraic coverage test proved in the report is outside the program.

## Walks of unbounded length

```sh
python3 tools/dm.py run representative_arguments examples/regular.json examples/walks.json /tmp/regular-argument
python3 tools/dm.py check representative_arguments examples/regular.json examples/walks.json /tmp/regular-argument
```

Here `premise` is a conjunction of directed regular-path atoms and `conclusion` is a disjunction of such conjunctions. The public variables keep their native assignments across the implication. The operators are `lit`, `eps`, `zero`, `seq`, `alt`, `star` and `plus`. Each atom has `src`, `dst` and `re`. Walks can reuse edges. The example splits a nonempty walk at its first edge. The resulting two walks are `[out]` and `[back, out]`, and their common endpoint is the native vertex `island`. [Implication](examples/regular.json) · [Folded native walk](examples/walks.json)

This route constructs finite automaton summaries on canonical expansions of the supplied walks. A summary retains joint variable assignments at the interface and the reachability relations of the conclusion automata. All legal expansions must accept. A rejection gives an actual graph refuting the implication. Readback reconstructs a compatible witness on the expansion and transports its edge references through the supplied match. The search and stored summaries can be large. Here `--limit N` caps assembly states. The regular language supports shared vertices. The fixed-length network route additionally expresses shared edge records.

Use a fresh output directory for each drawing. `check` validates the JSON family proof and reading against the source. For a graph counterexample or a budget stop, use `-` in place of an instance to inspect the family result alone. [Proofs and independent checks](../../../archive/docs/research/addressed/Q148.md)
