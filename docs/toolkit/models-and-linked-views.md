# Construct a model that answers questions chosen after delivery

A reader can ask a fresh question after the figure has been built. They might select an editable record in a calculation and ask how a change would affect the whole, choose a combination of values across charts, move tokens in a group, or inspect a partly observed function. The native input and permitted actions differ in each case.

## Follow a proposed edit into a response view and back

Suppose a finite calculation uses several input records. From the whole calculation a reader selects a record and asks which changes could produce a particular result. In the response view, a row represents a replacement value and its marked column represents the resulting whole. Several choices of *which records to edit* can have the very same row of marks for every possible replacement. Returning to the calculation therefore requires remembering the chosen records as well as the response map.

Three named voters A, B and C have initially voted no. Voting records have the values no and yes. A separate decision has the values return and accept. Under the [majority law](examples/model-views/majority.json), any two yes votes suffice. The [unanimity law](examples/model-views/unanimity.json) requires all three. The edit rule in both examples expressly permits setting several currently equal voting records together. Build an offline workbench containing both native sources:

```sh
python3 tools/model_views/context.py docs/toolkit/examples/model-views/majority.json docs/toolkit/examples/model-views/unanimity.json --output /tmp/vote-views.html
```

1. Open the generated HTML. In **Majority vote** select A, choose **Achieve a desired whole value**, check only **accept**, and require an actual change. Try **This one native record**, then **Discover all permitted collective scopes**. The first search is empty. The second offers AB, AC and ABC; the first two are the minimal successful sets.
2. Choose AB with replacement yes and enter its response view. The dot in the no row lines up with return; the dot in the yes row lines up with accept. AC gives the same two dots. Apply the AB choice and return to the whole. A and B now show yes and C still shows no. The AC choice would have left B unchanged. [Inspect the response marks](examples/model-views/majority-response.png)
3. Switch to **Unanimity vote**, which has its own all-no starting assignment. Preserve the previous substitution command. Changing A and B to yes now produces return. Preserve the previous desired effect while retaining AB and there is no solution. Allow scope rediscovery and preserve the effect again. The only successful edit sets A, B and C to yes. Applying that edit returns three changed native records and the whole value accept.

**Why the view is valid.** For a chosen set of input records, replace their common initial value by one variable wherever those records occur, including repeated references. Hold other inputs fixed. Propagating that variable through the native operations derives a unary function from replacement to whole value. Composing the native tables pointwise supplies a finite library of these functions. Equal functions can share a table. Grouping them does not determine which original records are to change; the reader keeps the chosen set and concrete assignment when committing the edit. A change of law or assignment requires recomputation.

To use another subject, supply finite named sorts, total operation tables, typed input records with declared editing permissions, an acyclic calculation with ordered arguments, its output and the allowed scope rule. The method takes the interpretation of the circuit and the permission to edit as inputs. It derives the response functions, the sets on which a proposed change succeeds and their exact native consequences. The general command produces the overview, query, response, commit and continuation controls for the supplied files. The mark-table convention and these interaction types are supplied. The number of unary functions and eligible sets can grow rapidly. [Build a workbench](../../tools/model_views/context.py) · [Native circuit and operation contract](../../archive/docs/research/responses/incorporated/bundle-6db7bdd/Q128/API-SCHEMA.md)

## Which charts belong together?

Supply finite named fields and their domains, constraints as tables of allowed tuples, one admissible starting assignment, and permitted variations. The [colour assignment](examples/model-views/colours.json) gives each of three people a different colour. All six assignments are legal replacements. With a device that can draw at most two fields per chart, the following commands produce three pairwise grids. Open the resulting HTML locally.

```sh
python3 tools/model_views/charts.py docs/toolkit/examples/model-views/colours.json /tmp/charts.json
python3 tools/model_views/draw.py /tmp/charts.json /tmp/charts.html
```

Choose a marked cell in each grid, using the same colour wherever a person appears twice. Each full selection gives a permitted assignment. Removing the grid for A and B would allow both to take red while C takes green. Restrict the source's allowed tuples to the three cyclic rotations of its baseline. Now the value at B uniquely determines the value at A and C. Two grids suffice, and there are three equally cheap ways to choose them.

The program first derives the reachable complete assignments. For each candidate set of fields it marks the tuples that actually occur. An adequate collection must rule out every false complete assignment under the natural join and show every varying field. A weighted set cover finds every minimum collection under the stated site-and-header price. If no collection works, the program returns a false assignment that survives every eligible projection. With common witness rows available it can instead draw the incidences of complete assignments. The reader must carry **one and the same row** across incidences. This is a construction for an explicit table and pin-selection purpose. Choosing meaningful native fields, variation laws, and this kind of chart remains design work. [Interactive alternative and route examples](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q128/Q128-03-figures.html)

## Which walks reach the same point?

Give a complete presentation of a finitely generated abelian group. Each integer vector of generator counts represents a walk. Two walks have the same endpoint precisely when their difference lies in the lattice generated by the relation columns. Smith normal form supplies periodic directions, free directions and translations for the named generators. Tick positions have a native interpretation. Rulers, wraparound and integer translation are the model designer's geometric conventions.

```sh
python3 tools/model_views/geometry.py compile-group docs/toolkit/examples/model-views/translations.json -o /tmp/translation.json
python3 tools/model_views/draw.py /tmp/translation.json /tmp/translation.html
python3 tools/model_views/geometry.py walk /tmp/translation.json 2 -1 1
```

Compilation requires SymPy 1.14.0. The [source](examples/model-views/translations.json) identifies moves a and b and gives b period three. The c direction stays free. In the HTML reader, give one token counts (2, −1, 1) and the other (−2, 0, 1). They meet. Their difference (4, −1, 0) is four copies of (1, −1, 0) plus one copy of (0, 3, 0). Remove the period relation and the endpoints separate. When native distance counts moves using the original generators, use the unit-step generator graph. A straight segment on the ruler display need not realize a native move.

## How much of a function do its observations reveal?

Start with one stable real self-map of the unit interval, a warranted Lipschitz bound and rational intervals for values at sampled abscissae, including both endpoints. The program intersects the sample cones with the range bound. Its lower and upper polygonal boundaries give the sharp pointwise possible values. For iteration it follows one midpoint function and propagates an error bound. Independent choices of a height at each step could describe different functions.

```sh
python3 tools/model_views/geometry.py compile-band docs/toolkit/examples/model-views/contraction.json -o /tmp/band.json
python3 tools/model_views/draw.py /tmp/band.json /tmp/band.html
python3 tools/model_views/geometry.py iterate /tmp/band.json --x 0 --steps 5
```

The [two endpoint observations](examples/model-views/contraction.json) have values 1/3 and 2/3. A Lipschitz bound of 1/3 forces the full line segment between them. The reader can choose five iterations from zero and get exactly 121/243. Widen only the bound to 1 and the midpoint can have any value in [1/6, 5/6]. Show a finer band by acquiring new observations. The `acquire` command supports a piecewise-linear source with checked rational knots and slopes. The interactive stage selector reveals observations already acquired. Increasing magnification reveals the same evidence at a different size. [Interactive models and refinement controls](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q191/Q191-models.html) · [Mathematical guarantees and costs](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q191/Q191-resolved.md)
