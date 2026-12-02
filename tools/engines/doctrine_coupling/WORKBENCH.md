# Offline workbench

Open `workbench.html` directly in a browser. It has no external assets, network calls, package dependencies, or server requirement. Modern browsers with `BigInt`, SVG, and Pointer Events are required.

## Controls

1. **Typed pipeline:** click a stage to inspect its illustrative interaction record. Choose output and input endpoints, then select **Connect stages**. A mismatched type is rejected and drawn as a red dashed proposed connection. The connection ledger allows disconnection; **Restore initial chain** restores the four matching seams. These connections check declared endpoint types; they do not certify imported engine outputs.
2. **Repair and projection:** drag the black input point or click a new location in the plane. Drag coordinates are quantized to exact multiples of `1/20`. Arrow keys move the focused input point by `1/20`. Fraction fields accept any integer or rational fraction, including inputs outside the displayed viewport. All numerical calculations continue to use the exact rational inputs.
3. **Legal-set selector:** the coupled triangle `u≥0, v≥0, u+v≤2` displays the repair–projection defect; the product square `[0,2]²` satisfies the Euclidean product-splitting hypothesis. A zero defect at a single triangle input is labelled pointwise agreement, not a theorem about every input.
4. **Swap symmetry:** select the Euclidean metric or `diag(1,4)` on the line `u+v=1`. The fixed witness `(0,0)` gives an exact weighted-metric failure of equivariance. The displayed squared defect uses the unweighted Euclidean metric and is labelled accordingly.
5. **Joint Pareto:** compare exhaustive compatible-pair enumeration, greedy stage-1 pruning, and interface-grouped pruning. The blue design has total cost `2`; the red design has cost `101` and an additional law. Both are Pareto optimal under law-set inclusion. Greedy pruning destroys the blue design. These distinct law sets prevent a claim that either composite dominates the other.
6. **Forgery controls:** run six explicit guard predicates for law inclusion, tier inflation, norm/scale mismatch, scope widening, hash-chain mismatch, and degraded-cue erasure. These are browser demonstrations of the predicates. They are not a replacement for independent receipt replay.
7. **Receipt inspector:** the source selector distinguishes live illustrative records, the three verified archive snapshots, and imported files. The archive snapshots embed the exact World 1, 2, and 3 bundles as inert JSON, with 11, 1, and 9 receipts respectively. Each passed the independent checker before embedding; the displayed root digest identifies the archived bundle. The browser displays that snapshot without rerunning certification. Import an atomic receipt, a `q91.bundle/1` report, or an array of reports. Every record with `receipt_id` and `schema_version` is listed. Scope members, absorbed laws, enforced `L`/`E` laws, cost vector, exact margin, norm/scale, provenance, soundness, degraded cues, and the full JSON remain visible. `null` margin is labelled “No certified margin.” The **Save selected JSON** button saves the selected record without rewriting its claimed provenance.

The built-in interaction records use `q91.workbench-record/1` and `browser_illustration` provenance. They are deliberately distinguished from certified `q91.receipt/1` records. Imported JSON is inspected without treating an embedded certification claim as trusted. Use the independent Python checker for receipt and warrant verification.

## Exact JavaScript API

The script with ID `q91-kernel` exports `globalThis.Q91`; it has no DOM dependency. `test_workbench.js` extracts and executes this same script with Node’s built-in `vm` module.

All rational API outputs are reduced strings with a positive denominator. Integral values omit `/1`. Input fractions can be strings or safe integer JSON numbers. Floating-point numbers are rejected. Arithmetic is implemented with `BigInt` numerators and denominators.

| Function | Contract |
|---|---|
| `rat(x)` | Normalize an integer or rational fraction to a canonical string. |
| `add(a,b)`, `sub(a,b)`, `mul(a,b)`, `div(a,b)`, `compare(a,b)` | Exact rational arithmetic and ordering. |
| `project({A,b,point,weights})` | Minimize `Σᵢ weightsᵢ·(qᵢ−pointᵢ)²` subject to `Aq≤b`. Default weights are all `1`. Return `{point, cost}`. |
| `projectionDetailed(input)` | The same projection, with selected active inequality indices and exact nonnegative KKT multipliers for the documented objective `Σᵢ weightsᵢ·(qᵢ−pointᵢ)²`. `multipliers[j]` belongs to inequality `active[j]`; all unlisted inequality multipliers are zero. |
| `linear(matrix,point)` | Exact rational matrix–vector multiplication. |
| `square({ambient,projection,projected})` | Compare ambient repair followed by linear projection with projection followed by projected repair. Return both paths, the vector difference, its squared Euclidean norm, and pointwise equality. |
| `equivariance({repair,action})` | Compare repair followed by a linear action with the action followed by repair. Return both paths and their exact defect. |
| `dominates(a,b)` | Strict set-inclusion/cost/margin Pareto dominance. Records have `{id,laws,costs,margin,interface}`. Interface identity is deliberately not part of local numerical dominance. |
| `frontier(records)` | Return all undominated records; distinct equal-valued records remain. |
| `join(a,b)` | Return `null` if interfaces differ; otherwise union laws, add corresponding costs, and take the minimum margin. |
| `compositions(A,B,mode)` | Return the global frontier after `exact`, `greedy`, or `safe` stage-1 pruning. |
| `finitePullback({domains,seams})` | Enumerate assignments in finite variable domains satisfying all equality/inequality seams. A seam has `{left,right,relation:"eq"|"neq"}`. |
| `typedConnection(from,to)` | Check identity exclusion and equality of `from.output_type` with `to.input_type`. |
| `guard(kind,claim)` | Execute one explicit illustrative receipt-algebra guard. |
| `canonical(value)` | Compact JSON with Unicode scalar key ordering, matching Python `ensure_ascii=False, sort_keys=True`. Reject floats and unsafe numerical integers. |
| `parseJSON(text)` | Parse pure JSON while rejecting duplicate keys, floating-point syntax, unsafe numerical integers, and prototype-related keys. Encode arbitrary exact numbers as rational strings. |

### Projection method

The implementation enumerates subsets of at most `dimension` active inequalities, solves the exact rational Gram/KKT system, rejects singular systems and negative multipliers, and checks every original inequality. A feasible KKT point is the unique weighted squared-distance minimizer because the diagonal weights are strictly positive. An empty feasible set produces an exception. The method is generic in the dimension and the number of inequalities; active-set enumeration is intended for small finite examples.

Only SVG rendering and pointer-to-grid conversion use `Number`. Mathematical predicates, costs, projections, Pareto relations, and defects use the rational kernel. A drag first rounds the screen-derived grid index to an integer, then constructs the exact fraction `index/20` before calling the kernel. The responsive SVG scaling therefore does not change the specified quantization.

## Tests

Run the dependency-free Node test suite:

```sh
node test_workbench.js
```

To require a particular Python-produced agreement vector file:

```sh
node test_workbench.js agreement-vectors.json
```

The optional vector sections are `projection`, `dominance`, `frontier`, `joins`, and `canonical`. The tests compare the exact JavaScript outputs to the Python-produced expected outputs without deriving expectations from the JavaScript implementation. Both parsed operands are normalized to plain JSON so an object's JavaScript prototype does not affect value comparison. The supplied corpus has 153 cross-engine vectors, including 102 rational QPs; together with 14 independent kernel checks, the Node invocation runs 167 checks. The archive replay script creates and supplies the agreement file.

The workbench does not select, construct, or embed a blind holdout. A post-freeze receipt bundle can be imported through the same generic inspector without modifying this file.
