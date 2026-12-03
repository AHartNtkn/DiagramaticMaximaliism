# Prove which inventories can be built from local rules

Supply a finite list of piece kinds and the rules for consuming and producing them. The engine compiles the rules before a start or a target has been chosen. Its figure describes whole families of possible increments. A later reader can use the same figure to justify an exclusion or recover a history of original rules for a reachable inventory.

## Compile once and choose two readings

Run from the repository root with Python 3.10 or later. The unified command resolves relative input paths inside this engine.

```sh
python3 tools/dm.py run construction_proofs examples/workshop.json -o /tmp/construction.json --svg /tmp/construction.svg
python3 tools/dm.py check construction_proofs examples/workshop.json /tmp/construction.json
python3 tools/engines/construction_proofs/reader.py /tmp/construction.json '[1,2,0,0]' '[0,11,1,0]'
python3 tools/engines/construction_proofs/reader.py /tmp/construction.json '[1,2,0,0]' '[0,15,1,0]' --expand
python3 tools/dm.py test construction_proofs
```

The workshop coordinates are press, units, lathe and store. Initially there is one press marker and two units. Reachability of eleven units at the lathe requires an increment of nine. Open the **One marker s0 · s2** grid. An increment in row 1 has the form $1+4j$. Nine occurs in column 2, before the first filled site at thirteen. Thus eleven is unreachable. The same row excludes increments one and five. To check the reason for every history, start at row 0 with increment zero. Each available addition of four, six or seven moves to the corresponding residue, whose first filled value is at most the current row's first value plus that addition. The zero-yield exchanges stay in the group. Every enabled step preserves the filled region.

For fifteen units the required increment is thirteen. Follow the first-site witnesses in rows 1 and 2 to get seven plus six. The cited zero-yield exchanges connect the required marker endpoints. The expanded reader returns rule indices `[4,0,3,0]`. Rule 4 produces six units, rule 0 moves to the lathe, rule 3 returns to the press with seven more units, and rule 0 finishes at the lathe. A start at the store instead permits only multiples of six as increments. Rule 5 needs two store markers, so its consumption of a unit cannot invalidate either proof. [Workshop rules](examples/workshop.json) · [Full-size workshop figure](examples/workshop.svg)

## Read a translated grid

```sh
python3 tools/dm.py run construction_proofs examples/panels.json -o /tmp/panels.json --svg /tmp/panels.svg
python3 tools/dm.py check construction_proofs examples/panels.json /tmp/panels.json
python3 tools/engines/construction_proofs/reader.py /tmp/panels.json '[0,0]' '[4,3]' --expand
```

A horizontal step supplies three tiles, a vertical step supplies two pins, and the third rule supplies one of each. Six copies of the third rule equal two horizontal and three vertical steps. This carry leaves six possible remainders $B=(t,t)$ for $0 ≤ t < 6$. Each separate grid starts at its own remainder. Every site has the form $B+n(3,0)+m(0,2)$ for nonnegative integers $n,m$. Membership in any grid proves reachability. The target (4,3) lies one step in each direction from (1,1). Along the line of targets $(x,1)$, the only possible remainder is (1,1), so exactly $x=1+3n$ is attainable. Overlapping sites in different grids can denote the same inventory. For a nonzero start, locate the difference between target and start. [Panel rules](examples/panels.json) · [Full-size production figure](examples/panels.svg)

## Specify a source and interpret the result

| Input or output | Meaning |
| --- | --- |
| `species` | Distinct JSON strings giving the coordinate order. Names have no mathematical role. |
| `rules` | Array of objects with input vector `u` and output vector `v`. Each has one nonnegative JSON integer per species. A rule is enabled when the inventory contains its entire input, including any piece it returns. |
| `-o FILE`, `--svg FILE` | Write the checked JSON certificate and optionally the source-derived SVG. Choose distinct file paths. |
| Reader arguments | Pass two JSON arrays in species order. Both have the same restrictions on coordinates as rule vectors. |
| `reachable` | A sequence of `{"path":[...],"repeat":n}` blocks. Each path lists zero-based indices of source rules. The CLI checks that every repetition is enabled and that the path ends at the target. Use `--expand` when the whole history fits in memory. |
| `unreachable` | Every source history is excluded by the named chart or a conserved total. A residue failure reports the threshold in units divided by the chart gcd. SVG labels give the first attainable increment in original units. |
| `inconclusive` | The recognized charts leave this query open. Identical endpoints always have the empty history. |

The checker reads the original source and the certificate independently of the producer. For a production chart it checks the freely available periods, each carry against the raw outputs, and every remainder. For a counter chart it checks conservation, all rule guards, mutual zero-yield routes, closure of components under every enabled rule, and the least achievable increment in each residue. Each least value comes with a predecessor witnessing attainment. The inequalities shown beneath the rows prove minimality under further steps.

## Mathematical and display scope

- **Pure production in the plane.** Two species, empty inputs, and nonzero output vectors spanning a two-dimensional cone give an exact chart for every start and target. The two extreme generators supply the periods. The finite product of carry orders gives the number of base records and can be large.
- **One nondecreasing resource.** The engine tries each coordinate as resource. All rules must conserve the total of the other coordinates. Rules needing at most one marker must consume zero resource. Zero-yield moves must give mutually reachable groups with no moves between groups. Positive one-marker moves must stay inside their group. Unconditional resource production is permitted. Exact readings cover zero or one marker, arbitrary nonnegative resource counts and arbitrary final marker kinds. For higher marker counts, conservation can still exclude a changed total. A two-marker rule may consume resource when its full guard is met.
- **Meaning of the marks.** The designer supplies the integer-dot and directed-segment medium, the two recognition procedures and the later reachability question. The compiler derives periods, carries, routes, guards and thresholds from the raw rules. Grid distances depict numbers of period steps. In counter rows the number printed above each column identifies the step. A large threshold switches to row-relative columns centered on its first filled site. Colors, orientations and page positions are display choices.
- **Cost.** The producer enumerates every production base or solves shortest paths among normalized residues. The reader checks certificate data on load and scans production bases or accesses the relevant component and residue. The CLI independently checks each compressed path block without iterating its repeat count. Expanding it takes space and time proportional to the history length. A symbolic reader with the same preprocessing and integer arithmetic can use the same warrants.

## Decide which count distinctions can be merged

In a fixed marker component let *S* be the set of attainable increments. Suppose the future reading can append any number of units to a proposed increment and then ask whether the result lies in *S*. Two proposed counts can share a mark exactly when every appended suffix gives the same membership answer from either count. Appending a unit is a change to the proposed target. The source need not have a rule that produces one unit.

For nonempty yields let *g* be their gcd, *b* the least yield divided by *g*, and *w* the array of first attainable normalized counts. The normalized conductor is *c* = max(*w*) − *b* + 1. When *c* is positive the distinct prefix has length *g*(*c* − 1) + 1, followed by period *g*. When *c* is zero the period starts immediately. With no positive yields, zero and all positive counts form the two classes. These are counts of semantic distinctions. An integer threshold can encode a large prefix compactly. For the press and lathe, increments eight and nine occupy different classes because eight is attainable and nine is a gap. For the store, zero and six share a class because every later addition gives the same answer from both.
