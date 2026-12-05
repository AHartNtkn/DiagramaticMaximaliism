# Use a figure to discover a mathematical question or consequence

Start with a sheet of observations when the relationship worth studying is still open. When the subject is an assignment problem and the aim is already known, rearranging a permission table can expose choices that no complete assignment can use.

## Start with a sheet of observations before choosing a question

Given an exact finite subject with named unary or binary operations, choose an initial set of native inputs using only their names and argument roles. Make a sheet showing each inspected input and its literal result. Keep the same identifier in the same column everywhere. Separate the argument and result tracks, and mark uninspected cells. A person can then copy two records, reorder all copies of the identifiers together, or trace a result to another argument. An alignment is a suggestion to investigate. Give it a native meaning by explaining which substitution or prediction it would license and checking a cell on which two still-possible explanations disagree.

Build a worksheet from the repository root:

~~~sh
python3 tools/observation_sheets/build.py tools/observation_sheets/fork.json /tmp/working-sheet.html
~~~

Open the HTML and inspect the panels before reading the comparison below. Choose an unfamiliar input, record your prediction and question, and request its value. The page keeps both the prediction and the result. A repeated request is distinguished from a new one. The native tables are embedded in the file for offline evaluation; the drawing initially displays only the listed observations. For a new subject, give distinct string `elements`, finite operation tables of arity one or two returning those names, and an `initial` list containing one operation name and its arguments per observation. Native table indices use the order of `elements`. Optional `laws` are declarations from the source. The page does no inferential work on their behalf. [Example source](../../tools/observation_sheets/fork.json) · [Worksheet generator](../../tools/observation_sheets/build.py)

**A controlled comparison.** In two panels anchored at `anchor`, `left` and `right` give the same results. Could they be substituted for one another in later comparisons? With the [alternative source](../../tools/observation_sheets/chain.json), all ten initial records and their layout are identical. Query `meet(left,right)`. The alternative returns `left`; the first source returns `base`. Since `meet(left,left) = left`, one more comparison on the first source suffices to refute the proposed substitution: `base` and `left` have different pairs of anchor readings. On the alternative, checking both operations in every context proves that the anchor classes do support substitution. These models are a worked diagnostic for the design method. Their preselected test gives no evidence about which question a new person would independently invent.

A designer working from another table must still choose what deserves attention, invent a mathematical interpretation and justify any new probing rule. When a recorded guess fails, retain what failed and determine which stronger claim it refutes. Distinguish a fresh lookup of a mathematically forced value from a test that resolves genuinely competing explanations. A symbolic investigation can make the same discovery or a different useful one at lower cost. [Inspect original sheets before revealing their investigations](../../archive/docs/research/responses/incorporated/bundle-a8a4411/Q184/Q184-03-reader.html) · [Trials, comparisons and scope](../../archive/docs/research/responses/incorporated/bundle-a8a4411/Q184/Q184-03-resolution.md)

## Discover consequential restrictions in an assignment table

Suppose each row must choose one permitted column, and no column can serve twice. Rows may denote workers, roles in a construction, or any other distinct obligations with that law. A dot can be individually permitted and yet absent from every complete assignment. Reordering a single grid can make several such restrictions visible at once.

[Open a four-row drawing](shift-assignments.svg). The top two rows can use only the first two columns. Count them: whatever those rows choose, both columns are taken. The dot in row C under column 2 cannot be used. The first three rows can use only the first three columns, so row D cannot use column 3. The diagram preserves both dots and every other entry in the source. The empty rectangles and equal counts supply the reason to rule the dots out.

### Make a figure from your own table

Run from the repository root:

```sh
python3 tools/assignment_figures/draw.py tools/assignment_figures/shifts.json /tmp/shifts.svg
```

Use distinct row and column identifiers within each sort, a rectangular matrix of integer zeros and ones, and the stated rule of one choice per row and capacity one per column. The program accepts 1–10 rows and 1–10 columns. Set `--budget 1` on the example. You get a diagram explaining one exclusion and a choice of two tied conclusions. Use `--offer 2` to draw the other. With the default budget the procedure finds one diagram explaining both. If A is also permitted to choose column 5, every dot belongs to some complete assignment and the tool returns the unpartitioned grid. If A and B can each choose only column 1, it draws the shortage. [Example input](../../tools/assignment_figures/shifts.json) · [Figure generator](../../tools/assignment_figures/draw.py)

For a collection of rows, place them first and place all their neighboring columns first. Their upper-right rectangle has no dot. More rows than columns proves impossibility. Equal numbers imply that, in every completion, those rows exhaust those columns. Any allowed dot below this block in one of its columns is unusable. Nested collections can share one drawing. The method searches for up to three paired boundaries that explain the largest number of distinct exclusions, using the fewest boundaries on a tie. With a positive budget on an impossible source, it offers a largest shortage and then favors fewer rows. A zero budget shows the original grid.

On any feasible finite assignment problem, every unusable permitted pair admits an equal-count witness of this kind. A single chain of nested witnesses need not cover them all. The procedure derives the specific observations and their supporting layout within a supplied purpose, matrix display and counting rule. Its enumeration grows exponentially, and an exact symbolic search can recover the same conclusions. The evidence establishes what can be read under the stated rules. [General witness theorem and exact comparison](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q184/Q184-resolution.md) · [Eight-row figure with a concealed answer](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q184/Q184-reader.html)
