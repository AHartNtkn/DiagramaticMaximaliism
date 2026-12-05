# Discover consequential restrictions in an assignment table

Suppose each row must choose one permitted column, and no column can serve twice. Rows may denote workers, roles in a construction, or any other distinct obligations with that law. A dot can be individually permitted and yet absent from every complete assignment. Reordering a single grid can make several such restrictions visible at once.

[Open a four-row drawing](shift-assignments.svg). The top two rows can use only the first two columns. Count them: whatever those rows choose, both columns are taken. The dot in row C under column 2 cannot be used. The first three rows can use only the first three columns, so row D cannot use column 3. The diagram preserves both dots and every other entry in the source. The empty rectangles and equal counts supply the reason to rule the dots out.

## Make a figure from your own table

Run from the repository root:

```sh
python3 tools/assignment_figures/draw.py tools/assignment_figures/shifts.json /tmp/shifts.svg
```

Use distinct row and column identifiers within each sort, a rectangular matrix of integer zeros and ones, and the stated rule of one choice per row and capacity one per column. The program accepts 1–10 rows and 1–10 columns. Set `--budget 1` on the example. You get a diagram explaining one exclusion and a choice of two tied conclusions. Use `--offer 2` to draw the other. With the default budget the procedure finds one diagram explaining both. If A is also permitted to choose column 5, every dot belongs to some complete assignment and the tool returns the unpartitioned grid. If A and B can each choose only column 1, it draws the shortage. [Example input](../../tools/assignment_figures/shifts.json) · [Figure generator](../../tools/assignment_figures/draw.py)

For a collection of rows, place them first and place all their neighboring columns first. Their upper-right rectangle has no dot. More rows than columns proves impossibility. Equal numbers imply that, in every completion, those rows exhaust those columns. Any allowed dot below this block in one of its columns is unusable. Nested collections can share one drawing. The method searches for up to three paired boundaries that explain the largest number of distinct exclusions, using the fewest boundaries on a tie. With a positive budget on an impossible source, it offers a largest shortage and then favors fewer rows. A zero budget shows the original grid.

On any feasible finite assignment problem, every unusable permitted pair admits an equal-count witness of this kind. A single chain of nested witnesses need not cover them all. The procedure derives the specific observations and their supporting layout within a supplied purpose, matrix display and counting rule. Its enumeration grows exponentially, and an exact symbolic search can recover the same conclusions. The evidence establishes what can be read under the stated rules. [General witness theorem and exact comparison](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q184/Q184-resolution.md) · [Eight-row figure with a concealed answer](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q184/Q184-reader.html)
