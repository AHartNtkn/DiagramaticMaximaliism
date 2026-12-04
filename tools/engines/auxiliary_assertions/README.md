# Discover an assertion that can be used again

A proposed inference can fail on a state that the subject could never produce. To design a useful proof mark, find a relation that the premises force, show that legal operations preserve it, and see whether it excludes the misleading state. In a static construction, the corresponding question is which relations hold for every setting of the independent inputs.

## Work a fresh continuation

In the example, the native update sends three registers $ (u,v,w)$ to $ (v,u+1,w+1)$, starting at $ (1,2,3)$. The user supplies the affine grammar and the suspect predecessor $ (5,7,13)$. The engine derives the equation $u+v=w$, verifies that the update carries it forward, and records that the suspect predecessor violates it.

Run these commands from the repository root. The dispatcher resolves relative input paths inside the engine directory. Use absolute paths for your own inputs. The HTML displays the carried equations, their excluded predecessors and the full equation basis. The certificate stores the coefficients and exact substitution checks behind those readings.

```sh
python3 tools/dm.py run auxiliary_assertions build examples/registers.json /tmp/register-assertion
python3 tools/dm.py check auxiliary_assertions examples/registers.json /tmp/register-assertion
python3 tools/dm.py run auxiliary_assertions read examples/registers.json /tmp/register-assertion examples/continuation.json
```

Open `/tmp/register-assertion/diagram.html` to inspect the result. The fresh three-step continuation ends at $ (3,3,6)$ and the displayed relation evaluates to zero. If updates with last coordinate $w+2$ are also legal, the span has full rank. No nonzero affine equation survives, including the old mark.

## Accepted subjects

Use JSON integers or fraction strings such as `"3/5"` for rational scalars. Supply an exact source and select one of the following input classes.

| Source kind | Required source data | Fresh query and result |
|---|---|---|
| `modular` | Integer `modulus` greater than zero, integer `start`, list of integer `increments`. Optional integer `target`. Increments can be reused any nonnegative number of times. | `{"target":7}` returns a separating remainder or nonnegative multiplicities of the original increments that reach the target. |
| `static` | Distinct `source_ids` for freely varying inputs, distinct `output_ids` disjoint from them, a rational `matrix` with one row per output, optional vector `offset`. | `{"values":{"p":2,"q":"1/3"}}` assigns every input. The result gives the outputs by name and the value of each derived equation in basis order. |
| `affine` | Distinct `variables`, a nonnegative integer `degree`, a nonempty finite list of rational `initial` points and a list of total native `operations`. Optional `failed_predecessors` are points a proposed inference cannot handle. | `{"initial":0,"steps":[{"operation":0}]}` selects a seed and a fresh word by zero-based indices. The result gives all native states, the carried equations and their final values. A parameterized operation accepts a rational `parameter`, defaulting to zero. |

A constant affine operation has `matrix` and optional `offset`. A one-parameter operation has matrix coefficients `numerator`, optional vector coefficients `offset_numerator`, and scalar coefficients `denominator`, all in ascending powers of the real parameter. The denominator must have positive constant term, nonnegative even coefficients and zero odd coefficients. Both forms accept an optional `name`. Every operation is legal from every state. An optional `goal` of the form `{"kind":"linear_upper","direction":[1,0],"bound":1}` asks for an upper bound on the specified linear form.

## What warrants a reading

For affine evolution, lift each seed to its monomials through the chosen degree and substitute each native update into those monomials. The smallest stable span of the lifted seeds is the span of all reachable feature vectors. Its annihilator therefore gives **all equations of that degree** that hold on every reachable state. A row that excludes a supplied predecessor may cease to justify the next use on its own. The tool closes the carried rows under pullback and records each resulting combination. For a real parameter, clearing the positive denominator and comparing polynomial coefficients warrants preservation for every parameter value. The checker independently reconstructs the substitution on a determining interpolation grid.

Static construction uses elimination on the affine image. An equation with zero constant and output coefficients summing to zero survives applying any common affine map to those outputs, coordinate by coordinate. For cyclic translation, common divisibility gives the obstruction and a Bézout identity gives a word for each permitted target. These constructions derive the mathematical contents of the marks. The display uses a supplied convention of labelled equations, tables and a residue register.

The affine feature count is $\binom{n+d}{d}$. Span and pullback calculations operate on that expanded space. The independent substitution checker also evaluates the native expression on a grid of $(d+1)^n$ points at each interpolation parameter. A goal check searches individual computed basis equations for a positive-definite quadratic support certificate. An undecided result can coexist with a different proof or with a real counterexample. The continuation reader distinguishes an actually visited violating state from an unsuccessful proof attempt.

An equality grammar can miss the essential strengthening at every degree. Starting at $(0,0)$, the update $(x,y)\mapsto(x+1,y+2x)$ stays at $(n,n(n-1))$ for nonnegative integers $n$. Every polynomial equation true there holds on the entire real parabola by substitution and the infinite-root property. Thus even all such equations admit a step from $(-1/2,3/4)$ to $(1/2,-1/4)$. Carrying both $x\ge0$ and $y\ge0$ proves nonnegativity directly. The tool diagnoses separation within its supplied grammar. Choosing the new assertion language and its visual encoding remains a design decision.

[Mathematical development and comparisons](../../../archive/docs/research/responses/incorporated/bundle-f969017/Q159/Q159-resolved.md) · [Interactive figures for changed continuations and source identities](../../../archive/docs/research/responses/incorporated/bundle-f969017/Q159/Q159-figures.html)
