# Which cells can change together?

Suppose a designer wants a reader to take two completed grids and build a third. Each cell may use the entry in either original grid. A legal Latin square has each digit once in every row and column. For a four-by-four Sudoku, the same rule also applies inside each two-by-two box.

| Row | First grid | Second grid | A third Latin square |
| --- | --- | --- | --- |
| 1 | 1234 | 1324 | 1234 |
| 2 | 3412 | 2413 | 2413 |
| 3 | 2143 | 3142 | 3142 |
| 4 | 4321 | 4231 | 4321 |

**Can the reader keep the 2 in row 1, column 2 of the first grid, and take the 2 in row 2, column 1 of the second?** For a Latin square the answer is yes, and the rightmost column gives the unique completion. The four cells at the intersections of rows 2 and 3 with columns 1 and 4 trade their 2s and 3s together. The other four disputed cells can stay put. Either group can be switched independently, giving four legal boards.

With the box rule, the two marked entries would put two copies of 2 in the upper-left box. In fact the box rule unites both groups into one exchange. The only Sudoku boards available by these cell choices are the two we started with. The changed law has affected the meaning of an entire region, although every cell still offers the same entries.

## Derive the exchange from a different subject

The script starts with two bijections of the labels A, B, C and D. One is the identity. The other swaps A with B and C with D. For example, taking the second bijection’s value at A forces taking its value at B to keep B from occurring twice. The diagram records which choices must travel together and when a whole region can be switched. The script exports that checked instruction and applies it to the two grids, first with Latin laws and then with the additional box laws.

The grids are supplied as functions from (row, column) to digit. Each law states that a digit occurs exactly once in a specified unit. The designer supplied this encoding, the two boards, the intended mixing operation and the mathematical meaning of a box. The proof device supplies the language of switches and equality paths. It derives the actual regions and their marked reasons from the laws without a supplied pairing between the bijection and the board. Here the grouping can also be found directly by following the two possible positions of each digit in each unit.

Run from the repository root with a fresh output directory.

```sh
python3 docs/domain-problems/exchange_readings.py /tmp/grid-exchanges
```

Open `latin.html` and `sudoku.html` in the output directory to inspect the different regions. The files `latin-reading.json` and `sudoku-reading.json` record the checked responses to the same two requested entries. An independent list-based check tries all 256 choices on the eight disputed cells and compares the complete set of resulting legal grids with all selections of the generated regions. [Replay script](exchange_readings.py) · [Proof transfer engine](../../tools/engines/proof_transfer/README.md)
