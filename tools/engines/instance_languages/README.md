# Derive graduated rulers from native distances or lattice operations

Each tick means a test on a native object. If passing one test implies passing another, their true sets may form a nested chain. A single marker can then record exactly which prefix of the chain is true. The program derives the tests, fits them into a minimum number of rulers for the selected interpretation, and lets a reader work with two native objects on the resulting figure.

## Read a distance

From the repository root, give a new output directory to each design run.

```sh
python3 tools/dm.py run instance_languages examples/two-branches.json /tmp/branch-rulers
python3 tools/dm.py check instance_languages examples/two-branches.json /tmp/branch-rulers
```

Open `/tmp/branch-rulers/diagram.html`. Select **school** and **park**. Add the unit gaps between the two markers on each of the two rulers. The total distance is five. Each graduation names native states whose distance comparison determines which side of the graduation the marker occupies. The distance-one graph has a square and two attached branches. Its input gives only the distances. [Metric source](examples/two-branches.json)

The source gives a nonempty square matrix of integer `distance` values and optional distinct string `labels` in matrix order. The unit-distance graph must be connected and its shortest-path metric must be the given metric. Its distance cuts must reproduce every native pair distance by counting disagreements. This recognizes the finite unweighted partial cubes. A triangle with all off-diagonal distances one fails that test. It still has an ordinary triangular drawing.

The default `"orientation":"roots"` tries every native state as the common zero for the cuts. The option `"orientation":"all"` tries all choices of cut sides, up to eighteen cuts. On a star with four leaves these policies attain three and two rulers respectively. Exhaustive orientation search is exponential. The unrestricted optimum on this graph class is its isometric integer lattice dimension, for which a polynomial algorithm is known. [Eppstein](https://arxiv.org/abs/cs/0402028)

## Construct a meet or join

```sh
python3 tools/dm.py run instance_languages examples/rank-three-flats.json /tmp/flat-rulers
python3 tools/dm.py check instance_languages examples/rank-three-flats.json /tmp/flat-rulers
```

The labelled flats are the empty set, all singleton and two-element subsets of four points, and the full set. The source asks to implement meet by taking the smaller position on each ruler. This yields four rulers. Select **ab** and **c** and choose **join**. Their raw union would contain exactly three points, which is absent from the source. The least legal selection above it is **abcd**. Change `"task":"meet"` to `"task":"join"` in a copy and run the tool on its absolute path. Six rulers now implement join directly by coordinatewise maximum. Their ticks mean that an upper constraint has been ruled out. Selecting **ab** and **c** gives **abcd** with no correction. [Flat source](examples/rank-three-flats.json)

Supply either a Boolean order matrix `leq` or the two zero-indexed native operation tables `meet` and `join`. The former can use a single-model input from the [lattice language tool](../lattice_languages/README.md). Each table is square in label order. Choose task `meet` or `join` to obtain the corresponding literal operation; both readings are available in the figure. The default lattice task is join. The checker validates all legal operand pairs in the native tables. For a nonliteral operation the viewer scans the stored legal state positions and obtains the least upper correction or greatest lower correction. That scan and the label catalogue are part of its cost. The [submitted explorer](../../../archive/docs/research/responses/incorporated/bundle-253aed4/Q150/Q150-explorer.html) also displays explicit implication rules on its small examples.

## Why the grouping works

Truth sets nested by inclusion provide prefix coordinates. Incomparable truth sets cannot both be positive thresholds of a single coordinate. A minimum chain partition and an antichain of the same size give a constructive optimum for this threshold reading. For distance, the two marker positions disagree at exactly as many thresholds as their absolute displacement. For meet as minimum, the tests are the join-irreducibles below the selected element. For join as maximum they are the meet-irreducible upper bounds that exclude it. Every faithful representation preserving that literal operation by a product of finite chains must represent all its indispensable tests. Both operations act literally on the same lattice language exactly in the distributive case.

The source adapters and the rule for drawing a chain as a ruler are supplied by the method. The tests, their inclusion order and grouping are derived from each native input. Choosing another reader or a native task outside these families requires a justified translation. The cost bound concerns the number of rulers. Label legends, the cost of deriving cuts or irreducibles and the work of constructing a reading are separate. A native table also answers a single indexed query directly. [Mathematical assessment](../../../archive/docs/research/addressed/Q150.md)
