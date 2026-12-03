# Discover affordable activities on affine binary objects

Give a set of named bits, affine equations over the two-element field, structural linear maps, and one legal instance. The builder produces drawings before an observation or intended change is chosen. Each drawing gives a meaning to inspecting a cell and to toggling it. Comparing drawings identifies source parities and translations that one makes cheaper than another.

![Three derived cells for four switches constrained to have odd parity.](examples/ledger.svg)

From the repository root, run the four-switch trial using Python 3.10 or later. Open `trial.html` in the figures directory to select a drawing, compile a parity, inspect its cells and try a one-cell change.

```sh
python3 tools/dm.py run affine_activity_views examples/ledger.json --out /tmp/affine-views.json --figures /tmp/affine-figures
python3 tools/dm.py check affine_activity_views examples/ledger.json /tmp/affine-views.json
d=tools/engines/affine_activity_views
python3 "$d/synthesis.py" trial "$d/examples/ledger.json" --view split-0 --query 3
python3 "$d/synthesis.py" trial "$d/examples/ledger.json" --view split-0 --shift 15
```

In this [source](examples/ledger.json), $a+b+c+d=1$ and the two named sums are $a+b$ and $b+c$, with addition modulo two. The first drawing stores $b,c,d$. The second stores $a+b+1$, $b+c$ and $b$. The extra constant accounts for the offset of the legal affine space. Reading $a+b$ now takes one inspection instead of two. Reading $c$ costs one inspection in the first and two in the second. Toggling the cell for $b$ in the second drawing toggles all four original switches, preserving both named sums and the odd-parity constraint. The first drawing needs three cell toggles for the same source change. Neither view loses a legal source state.

## Supply an object family

Use an absolute path for your own source with `dm.py`. The input gives `name`, a list of distinct `variables`, and an `instance` listing one bit per variable. Each item in `equations` gives `terms` as a list of zero-based coordinate indices and `value` as 0 or 1. Each item in `maps` gives a distinct `name`, a list of labelled `outputs` and a corresponding list of `rows`. Rows are lists of indices whose bits are added. Repeated indices cancel. Both equations and maps may be empty. A known source operation can be supplied as a structural map when it is linear in these coordinates. The method does not infer its meaning from variable names.

The construction solves the equations and writes $x=x_0+Nz$. It offers the `atoms` view on free coordinates. For each map it scans its rows in their declared order, keeps independent rows restricted to the legal directions, and completes them with independent source coordinates. The resulting `split-i` views have $d$ bits each, where $d$ is the affine dimension. Output order can change the chosen basis when rows are dependent. Equal alternatives can have no separating witness.

## Read, edit and compare

The native `trial` command takes an original-source coefficient mask for `--query` or a translation mask for `--shift`. Bit zero names the first source coordinate. When both are supplied, the shift is committed first. An optional `--constant 1` complements the observation. `synthesis.py run SOURCE PROGRAM --view ID` executes a finite program built with `return`, `shift` followed by `then`, or `if` with `zero` and `one` continuations. For example, a program that only reads $a+b$ is `{"return":[{"terms":[0,1]}]}`. An optional `definitions` dictionary supplies transparent expression names; naming a parity adds no stored bit.

The `views` record holds the basis and inverse, centered source forms, semantic edit for each cell and instance values. The `witnesses` give strict source-indexed comparisons between views whenever they exist. The `transfers` give sharp costs for simulating one primitive read or toggle in another basis. The checker verifies the parameterization against the original equations, the map-row selection, both directions of every display, and the transfer and witness claims.

If the displayed coordinates are $y=Bz$, the exact fresh-query inspection count for $qz+c$ is the number of nonzero entries of $qB^{-1}$. The edit $z\mapsto z+\delta$ needs one toggle for every nonzero entry of $B\delta$. These counts assume one active basis, individually addressable binary cells, a fixed layout and no retained source-dependent answers. Building the drawing, compiling a route, maintaining another view, returning explicit tuples and navigating to cells have their own charges. A prior answer can reduce the work of a later query. The browser demonstrates an inspection protocol; the figures and example outcomes do not measure human attention. [Theorem, controls and boundaries](../../../archive/docs/research/addressed/Q132.md)
