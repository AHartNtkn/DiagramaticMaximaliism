# How much of an action can the reader see?

Suppose the subject has three positions A, B, C and two commands. One exchanges A with B, and the other exchanges B with C. First derive what every finite word of commands does. Then compare drawings for two questions: “Where does the token initially at A go?” and “Where do all three tokens go?”

Run the example from the repository root with Python 3 and a fresh output directory. It writes the source, the derived effects, SVGs for the three displays, all six rendering experiments and their checked reader policies. [Runnable example](action_raster_readings.py)

```sh
python3 docs/domain-problems/action_raster_readings.py /tmp/dm-action-readings
```

## From words to subjects for the rendering experiment

The action constructor starts with the identity table and closes under appending each command. When two words have the same output at every input, their effects share a table. The six resulting tables are exactly the permutations of A, B and C. Closure under both commands proves that every word, of any length, has one of these effects. Reading just the A column groups these tables into three pairs. For example, both the identity and the B–C exchange fix A. They differ on B and C. [Discover action views](../../tools/engines/action_views/README.md)

The example takes the checked effect tables as its source objects for the raster experiment. It supplies three renderers, the public ordering A, B, C, and a reader who can inspect any chosen cell at unit cost. There is no free inspection of the table or source identifier. Each source can be loaded before either question is asked. The geometry and palette in this example are designer choices. [Compare observations](../../tools/engines/raster_evidence/README.md)

| Supplied display | Observations available | Worst-case probes for the image of A | Worst-case probes for the whole action |
| --- | --- | ---: | ---: |
| Incidence matrix | Three rows of three binary cells, one mark in each row and column | 2 | 3 |
| Two color cells | One cell gives the image of A, another the image of B. Three calibrated colors name the three outputs. | 1 | 2 |
| Only the first incidence row | Three binary cells marking the image of A | 2 | Impossible |

For the incidence matrix, two binary observations can locate the mark in the first row, including the case where both observations are blank. After learning the image of A, the image of B has two candidates, and one more inspection determines the entire permutation. The bounds are sharp. One binary probe distinguishes at most two of the three possible images of A. Two binary probes distinguish at most four of the six permutations. The color display spends more symbols per observation. Knowing both color values forces the omitted image of C. Looking at one color can distinguish at most three permutations. These prices assume known legends, individually addressable cells and perfectly distinguishable symbols.

The first row alone has an exact collision. The identity and the B–C exchange paint precisely the same pixels, including their blank cells. Any adaptive sequence of inspections returns the same observations in the two cases. Drawing one additional row resolves that ambiguity at the stated three-probe total. A designer interested only in the first question has no reason to pay that cost. The inspection result concerns a reader with the declared physical access. Human search time, learning the legend and retaining the particular word behind a permutation are separate questions.

## Use another action and follow a particular state

Supply state names and native total command tables, including commands that merge states. Choose the initial state by name. The full-action reading always uses the original state order. In the drawings the selected row comes first. The incidence display shows every row, the short display encodes the images of all but the last row (at least one), and the single-row display shows only the selected image. Each encoded image uses enough ternary ink digits to name a state. On three states the short display is the two-color-cell example above. All three renderers and the unit-cost camera are supplied design choices.

```sh
python3 docs/domain-problems/action_raster_readings.py /tmp/register-displays --source tools/engines/action_views/examples/register.json --selected 11
```

The source commands swap the bits or clear the first one. Starting from `11`, both “turn, then clear” and “clear” end at `01`. Starting from `01`, those histories end at `00` and `01` respectively. No inspection of the selected row can identify the full action. The complete incidence drawing takes three probes in the worst case for either question. Read `comparison.json` for the results, the native commands witnessing a collision, and links by filename to every checked experiment. The finite action search enumerates effects and observation profiles. The raster search considers adaptive reading strategies. Use small tables for either exhaustive calculation. [Source table](../../tools/engines/action_views/examples/register.json)
