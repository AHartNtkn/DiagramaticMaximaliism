# From a mathematical subject to a graphical convention

## Derive what a mark means and how to calculate with it

Suppose the subject consists of finitely many values and binary operations given by their complete tables. The designer wants a reader to perform some of these operations on figures. Try a physical resource consisting of aligned sites that can be blank or marked. A device can apply the same logical gate to each pair of corresponding sites on two boards. Neither the meanings of the sites nor the physical action for each native operation need to be supplied.

1. Try a yes/no predicate on the native values as the meaning of a mark. For each promised operation, check every pair of operands. If the two predicate bits always determine the result bit, record that truth table. Any conflict rules out this predicate.
2. Gather predicates that give the same truth table for every promised operation. When such a family separates every pair of native values, draw a value by marking its true predicates. Readers can combine two drawings coordinate by coordinate according to the inferred operation. Each resulting drawing decodes to exactly one native value. This applies to fresh compound expressions by induction.
3. Choose a smallest separating set for each viable list of truth tables. To favor compact occupied extent, try the orders of those sites and minimize the sum of rightmost occupied positions across values, counting an empty board as zero. Keep ties. If the intended reader can compare extents directly, test whether choosing the shorter or longer input implements a native operation on every native pair.

For a finite chain with minimum and maximum as its operations, the native thresholds give nested marks. The compact order puts each occupied set into a prefix. The reader finds the larger native element by choosing the longer strip. For a Boolean lattice, the independent atoms give individually selectable marks. The join of boards `110` and `011` is `111` by superposition. Neither input alone shows that output. In the Klein four group, the same search finds coordinates in which multiplying two elements cancels paired marks. The native laws change the reader’s action even though the device stays fixed. [Construction, worked examples and gate traces](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q128/round-02/Q128-02-resolution.md)

Give the tool a JSON object with `elements` (distinct names) and `operations`. Each operation has a `name` and a flat row-major `table` giving the zero-based output index for each ordered pair. The example consists of the order ideals of a poset with one root below two incomparable elements. The native ideals called `left` and `right` each contain the root and one of the upper elements. They have join `both` and meet `root`. Only native names and operation tables enter the synthesis. [Example source](../../tools/site_conventions/ideal_lattice.json)

Run from the repository root using Python 3.10 or newer. The first command derives a family of layouts, checks it independently and produces the figure for the requested pair. It uses the first emitted layout by default. The next command shows the same pair under a different inferred rule and layout.

```sh
tool=tools/site_conventions
python3 "$tool/draw.py" "$tool/ideal_lattice.json" join left right /tmp/ideal-join.svg
python3 "$tool/draw.py" "$tool/ideal_lattice.json" meet left right /tmp/ideal-meet.svg --layout f1/l0
```

The top two rows give the input drawings. Apply the figure’s rule to each aligned pair of marks, then match the resulting row with the native-value key. This recovers `both` in the first figure and `root` in the second. A filled site has the native meaning given by its column of that key. Keep the alternative layouts when the user has supplied no preference between them. [Open the join figure](../../tools/site_conventions/ideal-join.svg)

The family can be saved and reused on new operand pairs.

```sh
python3 "$tool/synthesize.py" "$tool/ideal_lattice.json" /tmp/ideal-layouts.json
python3 "$tool/verify.py" "$tool/ideal_lattice.json" /tmp/ideal-layouts.json
python3 "$tool/draw.py" "$tool/ideal_lattice.json" join root right /tmp/another-join.svg --certificate /tmp/ideal-layouts.json
```

The last operation reads back as `right`. The family file lists the meanings under `sites`, drawings under `source_rows` and admissible comparisons of length under `shortcuts` in each layout. It includes every smallest separating basis for each operation signature and every site order attaining that basis's least total extent. Use `--use join` consistently on the three commands to promise only join. Altering the promised operations can restore a depiction where the full task admits none. On the five-element diamond lattice with three incomparable atoms, join admits a three-site convention while join and meet together admit no faithful uniform binary convention. [Worked diamond and scope proof](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q128/round-02/Q128-02-resolution.md)

The existence test covers uniform site-local actions. Other physical programs, including mixtures of a whole-board comparison and a local operation, can represent a subject this test refuses. Searching all predicates costs exponentially many trials in the number of native values, and checking all bases and site orders adds further work. An indexed native operation table can also answer a query more cheaply than a newly encoded drawing. Use this construction to derive meanings and give readers a manipulable depiction.

## Decide what a selection can carry across depictions

Two faithful depictions of the same object translate by decoding the first and encoding the same native value in the second. A mark that tests just one native property generally has several possible preimages. Keep the joint native bindings when the selection concerns several objects. For example, knowing that a particular atom occurs in the join of two Boolean values says that at least one operand contains it. Each operand individually could be any value. Pairing their marginal possibilities would admit pairs that violate the selection. [Worked translations](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q128/round-02/figures/04-faithful-and-quotient.png)

Distinct object kinds can also share information. From a finite action model, close native commands under composition to obtain the effects of histories. The empty history and a history that applies an involution twice can give exactly the same permutation. A diagram of this permutation can identify the image of a selected position. To recover which step of the actual history to undo, retain evidence from the history. The action construction derives these distinctions and relations. Its renderer supplies tables and arrows. [Derive action objects and correspondences](../../tools/engines/action_views/README.md)

When several presentations describe the same semantic domain, what a reader can recover may depend on the recorder or other facility they use. Identify any two semantic situations that some facility can report identically, then close these identifications transitively. The resulting classes give the finest partition readable through every facility, assuming each covers the semantic domain. A jump written as an abbreviation and a jump executed as a native event can yield the same final position. A mark claiming that a native jump event occurred requires evidence of that event. This test tells a designer which distinctions a proposed convention must respect. [Mathematical criterion and controls](../../archive/docs/research/addressed/Q172.md)
