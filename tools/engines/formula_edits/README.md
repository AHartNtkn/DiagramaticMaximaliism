# Discover competing ways to change a polynomial

Give the degree and coefficients of a square-free monic polynomial. The engine searches for short formulas for the whole polynomial family, finds each formula's regular assignments at your input, then asks what happens if you move one scalar and freeze its neighbors. It can discover a coefficient handle that keeps the other coefficients fixed, a factor handle that keeps the other roots fixed, and hybrid controls. The input contains no edit menu or invariant.

## Make a change and inspect it

Run from the repository root with Python 3.10 or later and SymPy 1.14.

```sh
d=tools/engines/formula_edits
python3 tools/dm.py run formula_edits examples/quadratic.json -o /tmp/edits.json
python3 tools/dm.py check formula_edits examples/quadratic.json /tmp/edits.json -o /tmp/paths.json
python3 "$d/view.py" /tmp/edits.json /tmp/paths.json -o /tmp/gestures.html
python3 "$d/choose.py" /tmp/paths.json --keep-root 0 0
```

Open `/tmp/gestures.html`. Choose a formula, an assignment and a slot. Move the mark or enter a tick. The page shows the resulting polynomial, its changing coefficients and the greatest factor preserved along the entire segment. Changing the selection returns to the initial polynomial. Each offered segment has an exact symbolic certificate. The approximate mark positions and the 1,001 ticks serve the display.

The example is $p=X(X-3)$. If someone wants to keep the root zero, a coefficient control and a factor control can both do it. Each changes the polynomial by a multiple of $X$. Translate the source to $(X-1)(X-4)$ by changing the constant and linear coefficients to 4 and −5. Run discovery again and request `--keep-root 1 0`. Only the factor chart qualifies. Its direction is $X-1$, so both coefficients move. Requiring the constant coefficient to stay fixed as well, with `--keep-coefficient 0`, yields an empty menu. Chart and lift numbers in the filter start at one and the slot number at zero. Several lifts can describe the same source transition with different selected records. [Quadratic source](examples/quadratic.json) · [Cubic source](examples/cubic.json)

## Supply an object

Use `{"degree": n, "coefficients": [[real, imaginary], ...]}` with integer $n\ge2$. Give exactly $n$ pairs, starting with the constant coefficient. The omitted leading coefficient is one. Each component is a JSON integer or a signed rational fraction string such as `"-3/7"`. Equality is coefficient equality over the complex numbers. The source must have distinct roots. For your own files, pass absolute paths to the toolkit commands. To produce independent SVG panels and an index, run `python3 "$d/render.py" /tmp/edits.json /tmp/paths.json --out /tmp/edit-panels`.

## Why these handles are available

The engine supplies binary addition and multiplication, leaves for the indeterminate and independently adjustable scalars, a one-slot device, and a preference for the fewest tree records among parameterizations of full generic rank. Degree $n$ requires at least $n$ leaves for the indeterminate and full rank requires at least $n$ scalar leaves. A binary tree with $2n$ leaves costs $4n-1$ records. Two descriptions attaining this bound at every square-free source are Horner coordinates and a product of linear factors. Other minimum formulas can qualify: on the cubic example the search finds five charts and thirteen assignments. All minimum formulas are compared up to equality of their expanded polynomial maps and renaming of the slots.

With every other scalar frozen, changing a selected slot by $h$ gives $p+hD$ for its computed polynomial direction $D$. Both $p$ and $D$ are available in the checked output. Their monic gcd gives exactly the initial roots retained throughout a nonzero move. The coefficient changes are proportional to the coefficients of $D$. These facts justify the root and coefficient filters. A regular path must avoid both root collisions and zeros of the chart's Jacobian. There can be several assignments to a chart over the same polynomial. Following a selected root around a loop can exchange root labels even when the coefficients return to their start.

The theorem covers arbitrary finite degree. Running the exhaustive tree search, inverse solving and root enumeration can be expensive. The independent executable checker enumerates all minimum classes in degrees two and three. It returns one certified real-direction segment per slot and regular assignment when exact algebra and the path search succeed. It tries up to 44 halvings by default; use `--max-halvings N` for a smaller step near a collision. An inconclusive path search leaves the formula theorem intact. The theorem also gives paths between arbitrary assignments within a regular chart; finding and displaying such paths for user-specified endpoints is beyond the executable. Formula DAGs with sharing, other devices, repeated-slot actions and arbitrary subject languages require separate methods. [Mathematical argument and checks](../../../archive/docs/research/addressed/Q125-round-03.md)
