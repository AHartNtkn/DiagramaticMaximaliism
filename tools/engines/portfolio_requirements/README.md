# Find what a family of diagrams still hides

Give the possible source states, what can be read about each state, which states each action can reach, and what the existing diagrams jointly reveal. The program asks what could be observed after any finite sequence of choices, including questions about several possible continuations of the *same* choice. It generates questions that separate states the reader currently sees as identical. The designer supplies the purpose of following and explaining selections. No list of missing questions is required.

## Compare two dispatch plans

Both plans permit the sequences “assign, ship” and “assign, cancel.” In the first plan an assignment commits the user to one service. In the second plan the selected assignment leaves both services available. Before assignment both panels read *waiting*. Afterwards both read *assigned*. Knowing the possible sequences leaves open which options survive together. [Source](examples/shipping.json)

From the repository root, run with Python 3.10 or newer.

```sh
d=tools/engines/portfolio_requirements
python3 "$d/requirements.py" "$d/examples/shipping.json" --forward-only --output /tmp/dispatch-requirements.json
python3 -I "$d/checker.py" "$d/examples/shipping.json" /tmp/dispatch-requirements.json --forward-only
python3 "$d/emit_brief.py" "$d/examples/shipping.json" /tmp/dispatch-requirements.json --forward-only --output /tmp/dispatch-brief.json
```

Read `generated_residuals` in the certificate. For the two waiting plans the question is whether assignment can lead to an assigned state from which cancellation cannot reach closure. The answer is yes for `separate` and no for `flexible`. The program derives three information gaps and six distinguishable classes. The brief gives the formula of each selected requirement, its dependencies, a pair of original states when the current panels fail, and the remaining reader obligations.

A repair is to draw one branch per possible assignment, with the available actions on that branch. On the first plan, follow the branch carrying ship alone. On the second, the single assignment branch carries ship and cancel together. The *same branch* is the witness. Reading the union of its labels with labels from another branch would lose the distinction. If both plans offer only the common ship-and-cancel assignment, the source changes and the two waiting states merge. The [checks](test_suite.py) exercise both the repaired portfolio and the changed law.

## Specify your source and reader

- `states` is a nonempty array of distinct string identifiers. `observations` maps every state to a native JSON reading. An optional `named_predicates` maps a predicate name to the states where it holds.
- `actions` maps a name to a table of possible successor lists. An omitted row or empty list makes that action unavailable. Opaque state identifiers do not give the reader an inspection. `converse:` is reserved.
- `portfolio` gives the **joint passive reading** at each original state. Use an array of panel readings when all panels share that selection. If omitted, it equals the native observation. For independently chosen settings or several saved handles, the states must describe their *joint assignments*, including any constraints on them. A table of individual answers cannot specify how selections relate.
- By default a reader may ask about predecessors as well as successors. Pass `--forward-only` consistently to the producer, checker and brief writer for a purpose concerned only with future actions. An existential predecessor is a possible explanation. To recover an actual earlier execution, represent its record in the source. [Worked phase model](examples/cams.json) · [Phase and lamp figure](examples/cams.svg)

The admitted questions are native reading equalities and predicates, closed under negation, conjunction and “some successor by action *a* satisfies …”. Universal questions use negation. Start with states having identical native readings and predicate answers. Split a class whenever two members have different sets of reachable classes under a permitted action. At stability every finite question is constant on every class, by induction on the formula. Conversely the generated characteristic formulas distinguish every pair of classes. The passive portfolio answers every question exactly when each of its reading fibres fits inside one final class. Individual views can fail this test while their combination succeeds.

The checker recomputes the coarsest partition by eliminating unmatched state pairs and evaluates each formula against the source. The producer drops redundant conditions on this model when displaying explanations. A short separating question can survive a change of input only if its meaning is checked again. The semantic decision prices neither inspection nor control of the actual source. A full source copy plus a decoder is a legitimate competitor when its storage and running cost are allowed. The search can be expensive on explicit tables, particularly after compiling several saved selections. For a register width of k and n source values there are (n+1)^k assignments including empty slots. The Python function `compile_registers` in [relations.py](relations.py) constructs forward bind, optional inverse bind, save, forget and fresh selection on one-sort unary source relations. Run the generated table with `--forward-only` so that interface actions retain their declared directions.

## Read a geometric repair on a new sensor pair

Two sensors on a bounded setting interval report the squared distances from their known centers. For the same setting, put the compatible points for each reading on aligned rails. A common point answers the joint request. For independent settings choose any one mark from each rail. The executable takes integer or exact rational entries and returns rational solutions.

```sh
d=tools/engines/portfolio_requirements
python3 "$d/sensor_rails.py" "$d/examples/shared-sensors.json" --svg /tmp/shared-sensors.svg
python3 "$d/sensors.py" run "$d/examples/sensor-script.json"
```

![Aligned rails showing one common setting at two thirds](examples/shared-sensors.svg)

With centers −1 and 2 on [−3,4], the reading 25/9 allows −8/3 and 2/3. The reading 16/9 allows 2/3 and 10/3. The shared setting is 2/3. Independent readings give four ordered pairs. Changing the second reading to 25/9 leaves no common point. The printed fractions give exact positions when close marks overlap on the screen. [Rail input](examples/shared-sensors.json) · [Conic and rail construction](examples/sensors.svg)

For readings u=(x−a)² and v=(x−b)² with a≠b, subtraction gives x=(u−v+b²−a²)/(2(b−a)). Check the interval and both original equations. Over the reals this settles every two-slot request using ordered-field operations. Over the rationals a one-slot request has points only when its nonnegative reading has a rational square root within the translated interval. Coincident centers can hide the selected sign. A one-sided interval can remove that ambiguity. The script interpreter keeps candidates bound to their earlier choices, so a later filter applies to the same row. A proposed setting and an actual supplied setting carry different provenance. [Script input](examples/sensor-script.json)

## Check repeated undo from constructors

```sh
d=tools/engines/portfolio_requirements
python3 "$d/histories.py" encode AABBA
python3 "$d/histories.py" source --max-length 4 > /tmp/four-event-source.json
python3 "$d/requirements.py" /tmp/four-event-source.json --forward-only --output /tmp/four-event-requirements.json
python3 -I "$d/checker.py" /tmp/four-event-source.json /tmp/four-event-requirements.json --forward-only
python3 "$d/test_suite.py"
```

Counts support arbitrary further additions. To undo an actual event repeatedly, keep the selected path or an exact history code. Given totals (a,b), a fixed-length code needs at least ⌈log₂ binom(a+b,a)⌉ extra bits because repeated undo recovers the whole order. Ranking the words attains this width. When unlike adjacent events may exchange, a state is just a count pair. Its possible predecessors are exactly (a−1,b) for positive a and (a,b−1) for positive b. Which removal actually happened requires a separate execution record. The finite export stops extension at its specified length. The unrestricted claims follow by induction. [History and predecessor figure](examples/histories.svg) · [Proofs and independent review](../../../archive/docs/research/addressed/Q141.md)

Closing a brief for a *direct reader* also requires an implementation of each promised inspection, action and witness transfer, with costs over the full stated scope. For histories, path steps and exact ranks give different implementations. For calibration, the shared rail and a symbolic inverse both discharge the same joint question. The finite producer leaves the choice and synthesis of those implementations open.
