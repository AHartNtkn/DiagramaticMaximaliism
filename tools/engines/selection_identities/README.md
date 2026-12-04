# What identity does a selection need to keep?

Two records can stand for one bookmark if every permitted future use gives the same observable result. Supply the finite native values, total typed operations, and directly readable sorts. The program derives the classes of records, draws the fibres and, for a pair of distinct identities you select, returns a native operation that tells them apart.

From the repository root:

```sh
python3 tools/dm.py run selection_identities examples/dial.json /tmp/bookmarks.json --html /tmp/bookmarks.html
python3 tools/dm.py check selection_identities examples/dial.json /tmp/bookmarks.json
```

The six dial positions in the [example](examples/dial.json) have a lamp and an advance command. Positions 1 and 2 both have their lamp off. Advance once and their lamps disagree. Positions 1 and 4 give the same reading after every number of advances. The output groups the six positions into three bookmarks. Change the lamp to light only at position 0 and all six become distinct.

Use strings for the native values in each sort. Each operation's value list follows the Cartesian product of its input sorts in the supplied order, with the last input varying fastest. The three fields in `compare` give the sort and two native records. The checker propagates observable distinctions backwards through the tables independently and evaluates the returned question on both selected records.

All native values may serve as retained parameters. For restricted parameter access, a shared frame of reference or simultaneous selections, encode the complete legal state and its permitted observations. Separately adequate identities can lose a relationship when two views renumber their objects independently. [Report, joint selection controls and limits](../../../archive/docs/research/addressed/Q154.md)

For a derived class to have a unique name in another finite type, supply the permitted changes of names as a finite group action on both types. The Python API in [equivariant.py](equivariant.py) constructs an injective equivariant code or a group of source orbits with too few compatible target orbits. Its section procedure separately asks whether a native producing record can be chosen consistently in every fibre. The [tests](test_equivariant.py) exercise both decisions. Several native records with computable equality can implement a bookmark even when it lacks a canonical representative.

## Can one ruler stand for the selected element?

Choose a ruler from the checked representation of a finite lattice. Its levels become observable values, and its native meet and join tables specify what the reader can do to a bookmark before reading the ruler again. Run these from the repository root.

```sh
python3 tools/engines/selection_identities/ruler_bookmarks.py tools/engines/selection_identities/examples/diamond.json 0 bottom b
python3 tools/engines/selection_identities/ruler_bookmarks.py tools/engines/selection_identities/examples/three-atoms.json 0 bottom b
```

In the four-element diamond the first ruler stays sufficient through every meet and join. The records bottom and b belong to the same one of two classes. Adding a third incomparable atom changes the answer, even though those two records start at the same level. Join each with c. The first result is c, the second is top, and the ruler now reads 0 and 1. The new lattice requires all five identities for continued use. You supply the chosen ruler, the legal operations and the two records. The [ruler construction](../instance_languages/README.md) supplies the actual levels that the bookmark checker uses.
