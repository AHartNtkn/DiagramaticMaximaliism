# Turn a subject and a task into a diagram

Start with the objects, laws or observations that specify your subject. Include a particular question or required action if one is already known. The executable design command accepts a JSON document for a supported task. Set `schema` to `dm.design/1`, describe the mathematics in `subject` and specify the required judgment in `task`. Use one of the supported pairs below or use the brief at the end of this page to specify a task that needs further research.

If you have the objects and their operations but no particular question yet, start by comparing what can be learned from different views. On a finite operation table, a quotient can compute with a summary label and an action index can expose which states are reachable. They can preserve different information about the same object. Selecting a reading still leaves open what a user should be able to change. [Explore readings first](../../tools/engines/discovered_readings/README.md)

## When the subject is known before the task

One way to develop a brief is to propose two uses of the *same* object that depend on different distinctions. Given a finite bijection, try finding the image of one element and deciding whether two elements lie in the same orbit. Which part of a proposed picture would you inspect for each? What source work did the builder perform when it placed those marks? A second possible view is informative when you can say what becomes easier to read or change and what extra work it costs. Retain both if choosing between them requires knowing the designer’s purpose. The design command below starts once a supported task is selected. The finite-algebra procedure above can propose readings before the brief reaches that point.

## Run a design

From the repository root, choose a fresh output directory.

```sh
python3 tools/dm.py design tools/examples/briefs/history-undo.json --out /tmp/dm-history
```

Open `/tmp/dm-history/diagram.html` in a browser. Select the count pair **(1,1)** and inspect the possible outcomes of **undo**. Select **AB** in the source pane and apply undo. It becomes **A** and its counts become **(1,0)**. Repeat from **BA** and the counts become **(0,1)**. The empty history has a separate disabled outcome. Seeing only the two counts leaves the last command ambiguous. Selecting the history supplies the witness for one of the two outcomes. The input specifies the projection and the edit. The generator computes which histories lie over each count pair, which edits they permit and what each edit produces. The two panes and their inspection controls come from the renderer. [History and count input](../../tools/examples/briefs/history-undo.json)

The output folder also contains `report.json`, the supplied brief, and the inputs and certificates used by the mathematical checkers. For the finite-projection, implication and quadratic tasks, `diagram.svg` shows the construction and `evidence.svg` shows its geometric observations. The continuous reading viewer links chart coordinates and collision witnesses back to the original source quantities. In either case distinguish what was constructed, what the checker establishes and which choices of visual language or reader are supplied.

## Choose the subject and task

| Subject and task kinds | What you give | What the example establishes |
| --- | --- | --- |
| `finite_transition_system` and `distinguish_states` | `states`, named partial `edits`, tables of `observations`, and the requested `readings`. | Derives the coarsest state classes preserving the readings and edit availability after any finite command sequence. Select two source states and inspect a sequence distinguishing them, or see their shared class. [Four-state cycle](../../tools/examples/briefs/transition-view.json) |
| `moving_line_segment` and `prove_intersection` | Rational polynomial `slope` and `intercept`, a horizontal `segment` on the x-axis and a `parameter_domain`. Coefficient arrays start with the constant term. | Inspect the reason a line does or does not meet a fixed segment. Changing the parameter can invalidate a particular witness even when another proves the claim. [Moving intersection](../../tools/examples/briefs/moving-intersection.json) |
| `finite_projection` and `edit_outcomes` | Source and target lists `S` and `T`, a surjection `pi` listing one target per source and covering every target, and named partial maps in `edits`. | The diagram exposes both undo outcomes at one target and identifies a source witness for each. A missing edit is visibly disabled. [History and counts](../../tools/examples/briefs/history-undo.json) |
| `predicate_table` and `implication` | Named objects, Boolean rows for each predicate, and queries with premises and one conclusion. | On the four listed divisors, being divisible by both 2 and 3 implies divisibility by 6. Divisibility by 2 alone admits the counterexample 2. Each query's figure groups the rows by their evidence. The input table bounds the claim. [Divisibility queries](../../tools/examples/briefs/finite-implication.json) |
| `quadratic_form` and `nonnegativity` | A symmetric rational matrix `A`, optionally a rational invertible change of coordinates. | For the example the checker verifies a weighted-square decomposition of $(x_1-x_2)^2$. The positive term proves nonnegativity for every real input. Its zero set gives the equality line spanned by $(1,1)$. An indefinite matrix instead yields an exact negative witness. [Quadratic form](../../tools/examples/briefs/quadratic.json) |
| `semialgebraic_model` and `prove_with_edits` | Named real `variables`, dimensionless `units`, rational box `window`, optional Boolean polynomial `model`, `edits` and `initial` state. The task gives a `claim` and optional `hypotheses`. | The generated root lines explain the sign of the polynomial on each legal cell. An edit can preserve the conditional theorem while carrying the selected state outside its hypotheses. The same design command also accepts the native subject and task. [Shifted parabola](../../tools/engines/root_coordinate_proofs/examples/parabola.json) · [Input language and replay](../../tools/engines/root_coordinate_proofs/README.md) |
| `polynomial_model` and `compare_readings` | Named variables, polynomial laws, a bounded source window, task observables and a reader profile with a resolution and tolerance. | The program derives a chart for the calibration curve and tests which readings distinguish settings or losses. The full parameter and individual source coordinates form the candidate reading family. [Calibration input](../../tools/examples/briefs/calibration.json) · [Walkthrough](carrier-readings.md) |

Run further examples from the same directory.

```sh
python3 tools/dm.py design tools/examples/briefs/finite-implication.json --out /tmp/dm-divisibility
python3 tools/dm.py design tools/examples/briefs/quadratic.json --out /tmp/dm-quadratic
python3 tools/dm.py design tools/examples/briefs/calibration.json --out /tmp/dm-calibration
```

The divisor example reports `REFUTED` and records the counterexample under the second query in `report.json`. The history and quadratic examples report `CHECKED`. In the continuous example, a collision rules out recovery from the selected reading on the specified window. An inconclusive search leaves the corresponding mathematical question open. A subject outside the supported input languages needs its own construction or a different [method](../methods.md).

A chart report has two levels. Read `carrier_status` for the discovery claim and the top-level `status` for the requested comparison. For example, `NO_ELIGIBLE_CHART` can accompany a proved obstruction to rational parametrization. The comparison of readings then remains unanswered. If a comparison runs but some candidate readings remain undecided, the report says `PARTIAL` and identifies the affected task and reader.

## Decide which auxiliary objects to draw

For a finite table whose parts are unknown, give the subject kind `symmetric_irreflexive_relation`, `finite_relation` or `partial_unary_operations` and the task `derive_auxiliary_objects`. Supply the source names and tables. The derived marks or resource coordinates must support a reader that answers questions on those original inputs. The workbench compares direct and auxiliary descriptions and lets the learner inspect a witness or follow a command. [Six-state brief](../../tools/examples/briefs/auxiliary-witnesses.json) · [When two explanations fit the same source](discovering-auxiliary-objects.md)

## Compare how presentations implement one task

Use `finite_query_system` with `design_bit_memory` when the source gives explicit query and update tables. Give a budget for mutable bits, inspections and writes. The interface shows the resulting cell program. Use `bit_sequence` with `design_prefix_parity` for interval summaries, `append_only_words` with `design_monitor` for forbidden substrings, or `finite_poset` and `finite_lattice` with `design_chain_coordinates` for coordinatewise join and meet. Each contract measures different work. Source loading, static routes and synchronization have separate costs. [Finite memory brief](../../tools/examples/briefs/display-memory.json) · [Worked parity construction](presentation-costs.md)

## Specify a research brief

Begin with “Given this subject, what should someone be able to see, infer, or do?” State the mathematical success condition before specifying how a picture might meet it. Ask for a construction of a representation and an account of why it works. A candidate view qualifies when its interpretation and operations support that task. If the lesson itself prescribes a medium or gesture, record that as input and identify the design choices still to be made.

| Specify | What to specify |
| --- | --- |
| Domain and use | Theory or structure family, encodings and promises, size parameter, mathematical task and what a user would do on one concrete instance. |
| State and equality | Objects or proofs, partial states, boundaries and labels, observable equivalence, symmetries and the distinctions the task must retain. |
| Geometry and interpretation | Which constraints come from the task or the available display? Which kinds of marks, arrangements, movements and meanings should the toolkit derive? Identify the source of each consequential choice in the result. |
| Observation or command | Record any known requirements. Where these are open, ask the method to propose what a reader could inspect, what would count as a meaningful change, what it preserves, and how the user would carry it out. |
| Visual proof, when relevant | Which construction makes the conclusion follow, what geometric inference can the reader use, and how does it apply throughout the hypotheses? Say whether the construction is supplied or must be discovered. [Proof examples](visual-proofs.md) |
| Diagram quality | Which features will stand out, which readings do they support, and what must a reader look past? Compare another adequate depiction on a stated task. Give a counterfactual change, an observable cost or a limit on what can be concluded. [Worked proof](diagram-quality.md) |
| Target and scope | Write the correspondence or equation, its quantifiers, obligations on legal inputs and invalid commands, and the cost model if a budget matters. |
| Discriminating tests | Give a construction that passes and a failure or contrasting specification. Explain what would go wrong in the interface if the distinction were ignored. |
| Evidence and finish | Cite the closest theorem with its hypotheses. State what the designer can construct or check at the end. If that guarantee is impossible, identify the relevant obstruction and any construction still available under the given hypotheses. |

For example, “show which links are possible” could mean testing one pair on an empty proof, testing it with all the user's current commitments, or offering a sequence of edits between two finished proofs. Give the chosen inputs and output explicitly. A template filled in with a theorem that already meets them is a design decision ready to use. [Domain design guide](README.md) · [Worked interface decisions](examples.md) · [Reachability and witness checking](mixing/README.md)
