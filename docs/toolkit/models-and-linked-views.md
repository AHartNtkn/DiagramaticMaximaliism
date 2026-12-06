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

## Discover which objects need a view

Start with a reason to use the mathematics. What might a person want to decide? Propose two plausible ways of organizing the subject and find a native question on which the proposed drawings would differ. Give the weaker proposal all the evidence it legitimately carries. When it loses a needed distinction, inspect the native calculation that separates the cases. An intermediate quantity, a witness or a new object in that calculation can earn its own marks. For each transfer between views, say what identifies the *same* native case. Stop once a reader can recover every answer promised for the stated use. If an interpretation remains ambiguous, show how the choice changes the answer or identify information that would decide it.

Suppose the source gives two-by-two binary matrices and their coordinate arithmetic. Scalar descriptors could suit a scalar comparison. But two nonzero matrices with the same trace and determinant can disagree about which right factors multiply to zero. The multiplication formula supplies another candidate object. Each column of a right factor is a pair of scalars on which the left factor acts. A card shows where each pair goes. A grid places rank-one matrices by image and kernel. Now the reader can tell *why* a product is zero by checking whether the right image lies in the left kernel. Two basis images recover any matrix. The action cards consequently also support arbitrary ring arithmetic; for an ordinary lookup the native table is cheaper. The designer proposed the scalar pairs and the two rival readings. The distinguishing comparison and the arithmetic justify investing in the action view for the explanatory use. [See the distinguishing pair](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q128/figures/02-separating-question.svg) · [Read the kernel/image grid](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q128/figures/04-kernel-image-grid.svg)

Open the standalone matrix workbench locally. Choose **Derived action arrows**, set the condition to `true`, the test to `A != 0 and A*A=0 and B!=0 and B*B=B and A*B=A and B*A=0`, and the returned terms to `A+B; B*A`. Leave bindings empty as `{}` and click **Read the joint answer**. Exactly six assignments satisfy the test. Fixing A to m04 leaves B equal to m01 or m05. A property of one candidate and a property of the other cannot be joined as facts about the same unknown B. The same six answers appear under **Native table overview**. [Standalone workbench](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q128/Q128-05-workbench.html) · [Reader grammar](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q128/API.md)

## Follow a selection across a change

For a finite device with known operation and output tables, decide what the user wants to follow. A response class groups native states that give the same output after every word of permitted tests. Tracking one actual but unidentified member is different from tracking the class's entire membership. To draw the next figure, carry the originally selected members along each possible native event, group the destinations by the new response classes, and keep simultaneous descendants in the same alternative. A known rename, a changed law, and an unknown execution can warrant different marks even when the endpoint drawings agree. A distinguishing operation word explains a new class boundary. The user supplies which experiments count and which evidence about the event is available.

A three-phase indicator begins at red and cycles through amber and green. A hidden gate is open for the entire sequence or closed for the entire sequence. Four commands to advance revisit red after the third command in both histories. A reader seeing red at that point still needs both possible histories to answer what the fourth command will do.

```sh
python3 tools/visual_continuation/state_trace.py docs/toolkit/examples/model-views/three-phase-indicator.json > /tmp/indicator-trace.json
python3 tools/visual_continuation/observation.py
```

In each step of the trace, read `current_outcomes` for current alternatives and `worlds` for their retained origins and latent choices. After step two only red and green are possible. Give the second command its own gate name and amber becomes possible too. The observation planner's default examples illustrate when a further output read suffices, when a preliminary operation is needed, and when every attainable experiment fails. It also accepts a JSON file with a machine and possible initial states via `python3 tools/visual_continuation/observation.py INPUT.json`. Exact traces may grow exponentially with independent hidden choices. The observation planner reports incomplete if it exceeds its search budget. To draw another finite system in the interactive reader, paste its native `machine` object into the native-machine field, load it, select a derived class and apply events. [Example input](examples/model-views/three-phase-indicator.json) · [Interactive reader](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q198/Q198-reader.html) · [Comparison figure](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q198/Q198-comparison.svg)

## Which findings can the same evidence support?

When a finite task identifies a relation to discover but leaves its meaning open, enumerate the native interpretations allowed by its constraints. Evaluate every requested finding on each *same* interpretation. Keep one row per surviving witness. A row that satisfies each marginal reading separately can still be impossible jointly. Given legal observations and reports, restrict the rows by the observed native transitions. For nondeterministic observations a guaranteed clarification must succeed on every legal report. A finite belief-state calculation finds a policy minimizing worst-case observation count, or shows that the available observations cannot always determine the requested fact. The designer supplies the task-relevant roles, supports, laws and what the user is asking to recover.

For example, three named leads A, B, C occupy distinct indicated positions 0, 1, 2. Suppose a single inspection reads one lead without disturbing the wiring. With no readings there are six consistent arrangements and precisely six occupied ordered pairs for A and B. Reading A=0 leaves two rows.

| A | B | C |
| --- | --- | --- |
| 0 | 1 | 2 |
| 0 | 2 | 1 |

Each of B and C may display 1. They cannot both display 1 in the same installation. Reading B settles the full arrangement. Further readings of A alone cannot distinguish them. The wiring bijection, the permission to inspect and the meaning of a position came from this problem. If the device only shows the set of occupied positions, all six arrangements report the same set; returning any one as the actual wiring would be unwarranted. The [finite grounding API and runnable worked example](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q128/CORE-API.md) give the calculation for typed relations and show how to keep the native witness through multiple readings.

A [phase and cartridge workbench](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q128/Q128-06-workbench.html) lets you try this style of reasoning on linked native accounts and paths. In the phase example the integer index of a route and the endpoint phase do different jobs in following a selected root. When the work can ask about a new finite path or several remembered selections, the reader may need more storage as the query grows. The [coverage argument](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q128/REQUEST-COVERAGE.md) identifies what is promised in these two examples.
