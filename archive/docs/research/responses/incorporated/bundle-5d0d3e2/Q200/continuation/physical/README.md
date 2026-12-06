# Complete device synthesis for the fixed quadratic classification task

This continuation constructs a figure and its executable reader instructions jointly. The search covers every source-to-frame function on the declared device. It does not choose a list of chart types. The reader starts with a fixed interpreter and receives the actual synthesized instruction payload through a counted acquisition channel.

The result is a complete, finite, device-level decision for one explicitly scoped task. The source is the original quadratic command-qualification problem. The hardware and access model are a new formal capability variation. They are not a measurement of a human reader.

## Inputs fixed before the search

`physical-contract.json` fixes the native source path and digest, the query, exact conformance inputs, constructor interface, physical outputs, reader prior, possible capabilities, costs, and stopping promise. `input-freeze.json` records the contract, source, and compiler digests before enumeration. It documents computational ordering, not historical preregistration of an empirical experiment.

The raw source is `../../upstream/main-source.json`. Its laws are

\[
r=x^2+4xy+5y^2,\qquad c=5x^2+28xy+41y^2,\qquad r\le20.
\]

The reader must return the ordered pair

\[
q(x,y)=([r\ge9],[c\le30])
\]

for the same selected native command. Returning only the conjunction is a different, easier task. The current task does not additionally require inspecting a displayed native proof premise: its evidence predicate is true. An exact source certificate establishes what the classifier means; loading a legend does not prove that certificate.

All four responses are realizable. The exact reading pairs `(8,40)`, `(8,20)`, `(10,40)`, and `(10,26)` already appear in the preceding native conformance calculation. The compiler reads them from the frozen contract, constructs exact native inputs, and checks them against the raw source laws. In particular,

\[
u=\sqrt{(9r-c)/8},\quad v=\sqrt{(c-r)/8},\quad
x=(3u+v)/\sqrt2,\quad y=-(u+v)/\sqrt2
\]

gives a lawful input for each pair. The returned JSON records the exact radicals and the checks. For `(10,26)` it recovers the original command `P=(7,-3)`.

### What the native quotient proves

Two native inputs are equivalent here exactly when they give the same ordered truth pair. This quotient is sufficient for the specified response: a decoder correct on each of the four classes is correct on every native input whose classifier returns that class. The four explicit lawful inputs prove that none of the classes is fictitious.

This is **response sufficiency**, not automatically cost-preserving equivalence of constructors. A raw-input encoder might vary its output within one class and avoid the work of canonicalizing that class. Therefore the physical synthesis starts at an explicitly fixed classifier latch and reports its fixed native computation cost. It proves complete downstream selection after that interface; it does not prove global creation dominance over every algorithm reading arbitrary raw `(x,y)` values.

The quotient also fails for broader uses. Distinct inputs can have the same truth bits but different exact readings, inverse branches, source identities, or inspected premises. Exact inverse recovery requires a finer native distinction and an adequate output channel. Changing the thresholds requires reclassifying the source. Requiring a displayed witness replaces the true evidence predicate by the actual inspection condition. None of these tasks inherits the four-class certificate without a new proof.

## The physical device and the reader's initial knowledge

The only source-dependent output is a static `2 × 2` array of binary sites. Site order is top left, top right, bottom left, bottom right. A frame is one of sixteen four-bit words. The sixteen-bit constructor lookup table gives one frame for each native class. Consequently, there are exactly

\[
16^4=65\,536
\]

source-to-frame functions. No drawing grammar, salience list, or preferred coordinate map narrows this set.

The source is selected after the static decoder and labels have been fixed. The decoder channel cannot secretly transmit a different answer program for each selected source. The variable display sites are the entire permitted source-dependent channel.

Every reader can inspect any single site. Four additional pair probes are independently optional:

| Profile bit | Pair | Frame bit mask |
|---:|---|---:|
| 0 | Top row | 3 |
| 1 | Bottom row | 12 |
| 2 | Left column | 5 |
| 3 | Right column | 10 |

The compiler checks all sixteen subsets of these capabilities. Profile `1` has only the top-row pair in addition to singleton probes; profile `4` has only the left-column pair. A physical observation costs one stipulated device action. Pair results encode the lower-indexed site as the low outcome bit.

The fixed prior knows the site addresses, black/white bit meanings, response bit order, and the instruction format. It does not initially know a synthesized decoder. The only source-dependent executable state is the program counter. A probe outcome selects the next instruction and is then discarded. Instructions cannot access retained source coordinates, a hidden history, a free native-answer oracle, or a source-dependent training record.

### The delivered legend is an actual program

The payload starts with a three-bit `records − 1` header. Each instruction is sixteen bits:

| Instruction | Exact fields |
|---|---|
| Probe | `0`, a three-bit action identifier, and four three-bit branch addresses |
| Return | `1`, the two literal native response bits, and thirteen zero bits |

Address `7` denotes an impossible branch; valid records occupy addresses `0` through at most `6`. The root is address `0`.

The receiver reads and stores every payload bit, parses the header, and validates every instruction. Only then can it execute the program. The Python simulator and the viewer's JavaScript implement these acquisition transitions separately from execution. The viewer hides the interpreted legend before acquisition and permits native verification only after returning a response.

Exact source-independent program storage is at most 115 bits; the source-dependent program counter uses at most three bits. These are explicit device capabilities. Storage is reported, not silently converted into a new monetary or time charge.

## Complete creation and use accounting

The exact source preprocessor evaluates the fixed circuit using eight multiplications, four additions, and two comparisons. It then supplies the two-bit latch. These fourteen operations are a formal exact-arithmetic count. They are not a claim about bit complexity, arbitrary real-number hardware, or human timing. The native trace in `results.json` exposes every operation.

The constructor pays sixteen setup writes to install its complete frame lookup table. For each command it performs one lookup and four site writes, including writes of zero and writes to invariant sites. Thus the per-command creation count is fourteen classifier operations plus five output operations, or nineteen actions under the contract. The example traces reconstruct each actual displayed frame through these steps.

For a reader program with `n` records and worst-case `d` observations:

| Resource | Exact count |
|---|---:|
| Decoder payload | `L = 3 + 16n` bits |
| Decoder creation | `L` writer actions |
| Encoder installation | `16` writer actions |
| Reader acquisition | `L + n + 1 = 4 + 17n` actions |
| Program storage | `L` bits |
| Per-command physical observations | `d` |
| Per-command interpreter dispatches | `d + 1` |
| Per-command response emissions | `1` |
| Per-command reader use | `2d + 2` actions |
| Per-command source computation and frame creation | `19` actions |

For `N` commands and one known reader profile, the total setup plus creation/use action count is

\[
16+L+(L+n+1)+N(19+2d+2)
=23+33n+N(21+2d).
\]

This sum uses the contract's unit action prices. Different independently supplied relative prices can be applied to the reported operation counts. The theorem does not infer those prices from native mathematics.

The additional quantity `k`, the number of sites whose value changes with the source class, is a **hardware capacity coordinate**. It is neither total physical area, total ink, nor site-write count. The contract considers capacities `k ≤ 2` and `k ≤ 3`. Every figure still occupies the same four-site device and receives four writes per command. If an additional variable site has no charge and the capacity allows it, it cannot be treated as an invented creation penalty.

## Why the candidate coverage is complete

### All physical frames and source encoders

The device admits exactly sixteen frames. Every four-class lookup table is one of the 65,536 functions. Conversely, each function is physically realized by its sixteen-bit table followed by the four addressable writes. These maps commute with every admitted site or pair observation. This is the device-level realization certificate.

A noninjective table maps two distinct required answers to one identical frame. The source-independent decoder then observes identical outcomes on both inputs and cannot return both answers correctly. Thus all noninjective maps are inadequate. The injective maps number

\[
16\cdot15\cdot14\cdot13=43\,680.
\]

The compiler checks every four-frame subset, of which there are 1,820, and every capability profile. Every adequate ordered map is one of the 24 permutations of such a subset. This reduction is cost-preserving: renaming the four source classes changes only the two literal bits in return records. It does not change a probe, branch shape, record count, payload length, acquisition action, or source-variable site. The stored cost table therefore applies to every one of the 43,680 adequate maps, rather than merely to the displayed examples.

Constant-one sites are allowed. The earlier scratch checker normalized invariant sites to zero; this compiler does not. That explains the different attaining-map counts. Both zero and one are legal physical values, and constant assignments preserve the stipulated acquisition/use costs.

### Every permitted useful reader program has a counted tree normal form

The search is over informative trees, but the interpreter can parse directed instruction graphs. The following argument closes that gap for this four-answer, static, deterministic, program-counter-only model.

Take any correct terminating delivered program and execute it on the four native classes. A run cannot revisit an instruction: with the same fixed frame and program counter, it would repeat the same transition forever. Unroll the four runs. Distinct copies of an instruction have disjoint compatible source-class sets. Replace a continuation whose compatible set is a singleton by a direct return of that class's two bits.

Suppose one original instruction still appears at two internal tree positions. Each position has at least two compatible classes. The sets are disjoint and there are only four classes, so all four classes reach that original instruction. It can become the entry instruction: its subsequent behavior depends only on its counter and the static frame, and is correct on every class. Removing the discarded prefixes shortens every affected run without adding records. Repeat this operation until no internal instruction is duplicated.

The resulting tree has no more internal records than the original program, needs only the four distinct return records already required by the four answers, and has no larger worst-case observation depth. Every internal test has at least two nonempty outcomes. A tree with four leaves therefore has at most three internal nodes and at most seven records. Its depth is at most three. This proves that no permitted directed program is omitted with a better counted preparation or use cost.

The four-class and program-counter-only assumptions matter. The proof is not a general equivalence between trees and programs. Writable source memory, outcome-history instructions, stochastic transitions, or required physical evidence can defeat its pruning steps. Those changes require another state model and completeness argument.

### Joint generation of the image and the reader test

For each possible frame assignment, the compiler considers every admitted informative observation at every compatible-source subset and combines the complete child frontiers. Leaves require one common native response. The recurrence keeps all nondominated pairs `(worst observation depth, record count)`; in this instance each map/profile pair has a single minimum pair.

Equivalently, these are all executable reader trees whose observation-set inverse images lie within one native response class. The input does not nominate horizontal alignment, vertical alignment, duplication, or a salient native predicate as a preferred drawing feature. The complete product search discovers which assignments permit shorter valid protocols. Enumerating encoders first is an implementation order; both encoders and reader protocols are synthesis variables, and the completeness argument covers their entire product.

## The design decisions

First suppose the capability profile is supplied **before** selecting and delivering the decoder. The full attained top-row/left-column conditional frontier, with variable-site capacity shown separately from action costs, is:

| Variable sites `k` | Top-row acquisition | Left-column acquisition | Top-row use | Left-column use | Attaining ordered maps |
|---:|---:|---:|---:|---:|---:|
| 2 | 89 | 123 | 4 | 6 | 96 |
| 2 | 123 | 89 | 6 | 4 | 96 |
| 3 | 89 | 89 | 4 | 4 | 192 |

The displayed horizontal figure places the first truth bit at top left and the second at top right. The vertical figure places them at top left and bottom left. The duplicated figure places the first bit at top left and copies the second bit to top right and bottom left. These are attained synthesis results, not the candidate universe.

With a two-variable-site capacity, the horizontal and vertical outcomes are incomparable. Measuring whether the additional unit-cost pair access is horizontal or vertical determines the useful arrangement. With a three-variable-site capacity and no additional site charge, duplication dominates both in actual acquisition/use cost across these two profiles. Its five-record decoder has an 83-bit payload; a seven-record decoder has a 115-bit payload. Decoder-writing and storage counts improve in the same direction.

These costs concern a conditional portfolio of complete designs. The duplicated frame is identical across the two profiles, but its row-probe and column-probe decoder programs are different. A common frame alone is not a common optimized complete design. Obtaining the capability information must be legitimate and its cost must be retained; the table does not silently perform that calibration.

All sixteen reader profiles are reported, including no additional pair access, every single optional pair, and every combination. The two displayed profiles illustrate a concrete missing capability datum. They are not the complete uncertainty family.

### One complete design when the profile is unknown

When all sixteen profiles are possible and no calibration is performed, singleton probes are the common admitted actions. A horizontal two-site bit array and one fixed 115-bit singleton decoder are valid for every profile. Acquisition costs 123 actions and use costs six actions. `results.json.robust_unknown_profile` gives that single payload and its execution traces on every profile; it does not substitute sixteen different programs.

This is an attained robust minimum for the declared common-program contract. The zero-pair profile is possible, so every observation is binary. Four distinct responses require four distinct return records, at least three binary probe records, and worst-case depth at least two. The displayed decoder attains all three bounds. At least two source-variable sites are also necessary because one binary site has only two possible values. Knowing a profile that admits a pair can instead permit the conditional five-record, one-observation decoder. Thus the missing capability datum has an exact cost consequence and a useful restored figure/program.

The viewer's checkbox selects the same singleton decoder across every displayed capability profile. The source/profile selectors themselves are experimenter controls, outside the modeled reader observation channel.

## The native law changes the synthesized result

The compiler also reruns the complete device search after the preexisting proportional-law change `c = 3r`, while retaining `0 ≤ r ≤ 20`, the query, hardware, and prior interpreter. The realizable responses are now:

| Native interval | Required response |
|---|---|
| `0 ≤ r < 9` | `01` |
| `9 ≤ r ≤ 10` | `11` |
| `10 < r ≤ 20` | `10` |

Response `00` would require both `r < 9` and `r > 10`, so it is impossible. Exact native witnesses are `(r,c)=(8,24),(10,30),(12,36)`, with `y=0` and `x=√r`.

There are now `16³ = 4,096` source-to-frame maps, of which `16·15·14 = 3,360` are adequate. The compiler checks every one up to the same proven label symmetry: 560 three-frame sets, six assignments per set, and all sixteen reader profiles. The fourth latch word is unreachable; changing that word preserves all native behavior and all stipulated installation costs.

The conditional H/V frontier becomes `(2,72,89,4,6)`, `(2,89,72,6,4)`, and `(3,72,72,4,4)` in the same coordinate order as the preceding table. A pair probe now needs three return records rather than four, giving a four-record 67-bit decoder and 72 acquisition actions. The robust singleton program has five records, 83 bits, 89 acquisition actions, and six use actions. The field assignment, impossible outcome branches, native labels, and delivered decoder are regenerated from the changed source classes.

The changed fixed source circuit computes `r` in seven arithmetic operations, computes `c=3r` in one multiplication, and performs two comparisons. Its source computation plus one lookup and four writes costs fifteen formal actions per command. This is a changed source-interface cost, not a free simplification transferred to the reader.

`proportional-law-results.json` records every cost and actual payload, and `proportional-law.svg` shows the resulting three-class figures. This variation reuses the same physical synthesis and transmission code; it is not another hand-coded drawing family.

## What was measured and verified

The compiler validates every program by acquiring its actual payload and executing it on every native class. The original source requires 29,120 codebook/profile syntheses, 48 example/profile syntheses, and one robust-program synthesis. The changed law requires 8,960 codebook/profile syntheses, 48 example/profile syntheses, and one robust-program synthesis. The JSON files record exact subproblem/node counts and the current run's host computation time. That invention work is additional to the delivered device's setup/use counts. No claim is made that exhaustive synthesis is the cheapest invention procedure.

The viewer test runs the actual generated JavaScript under a DOM adapter for all three example figures, all sixteen capabilities, all four native classes, and both conditional and common-program modes: 384 full acquisition/execution trials. It checks that no decoder is installed or interpreted before acquisition, that exact acquisition counts agree with the compiler, that every returned native answer is correct, and that native verification is gated until return. This is script-level behavioral verification; no human-study or browser-layout claim follows from it.

## Files and reproduction

- `physical-contract.json`: starting native, device, reader, resource, and cost contract.
- `input-freeze.json`: hashes recorded before enumeration.
- `native_physical_compiler.py`: complete generator, exact native checks, all-device search, serialization, acquisition, and execution.
- `results.json`: all 1,820 codebooks and all sixteen profile cost tables; actual decoder payloads and native/constructor/reader traces for the displayed results.
- `summary.json`: concise counts and the displayed complete frontier.
- `frontier.svg`: actual labeled figures.
- `viewer.html`: interactive delivered-legend acquisition and native-answer reading.
- `physical_viewer_test.js`: 384 complete generated-script trials.
- `proportional-law-results.json`, `proportional-law-summary.json`, and `proportional-law.svg`: the complete same-device rerun after the native law changes.

From this directory:

```sh
python native_physical_compiler.py
node physical_viewer_test.js
```

The script locates every input relative to its own path. It requires Python with SymPy; the viewer test requires Node.js. Opening `viewer.html` requires no server or network.

`results.json.codebooks[i].sorted_frames` gives a complete set of four distinct frames. Its `profiles[p]` gives all nondominated reader cost choices for profile `p`. Assign those frames to the four native response classes in any order; all 24 assignments have the same costs. For exact decoder payloads on another assignment, call `synthesize(tuple_of_four_frames, profile)`, then `serialize(choice.tree)`, `acquire(payload, profile)`, and `execute(instructions, frame, profile)`. These are complete implementation functions, not placeholders.

## Scope of the closure

This instance closes candidate-frame selection, reader-test selection, decoder delivery, capability variation, and stopping for the frozen classification/device contract. Its coverage is over physical frames and executable behavior, rather than a researcher-selected chart catalog. It does not close arbitrary raw-source construction, arbitrary physical media, all human prior knowledge, or additional native witness tasks. The general physical-coverage theorem states the separate certificates required to extend the method to those cases.
