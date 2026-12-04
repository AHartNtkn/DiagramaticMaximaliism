# Derive operations a reader can perform on a diagram

Give the tool native names and the operations a reader will repeatedly apply. It finds marks whose values can be updated separately and whose joint values identify the native answer. For each mark the native tables force a local action. A reader may shift the mark, reset it or follow an exact table. A derived operation can feed another.

For example, a panel has a position and a face. Combining two panels takes the position from the first and the face from the second. The source lists the four names and the sixteen native answers. The tool uses only equality of names. It derives two binary marks and a different action at each mark. Applying `combine(north-near, south-far)` yields `north-far`. The HTML reader shows the encoding and lets you repeat the operation with its result.

From the repository root run

```sh
python3 tools/dm.py run reader_operations build examples/panels.json /tmp/panels-reader.json --html /tmp/panels-reader.html
python3 tools/dm.py check reader_operations examples/panels.json /tmp/panels-reader.json
python3 tools/dm.py run reader_operations read /tmp/panels-reader.json combine north-near south-far
python3 tools/dm.py run reader_operations build examples/panels-and-advance.json /tmp/panels-advance.json
```

Adding a particular four-step advance changes what is possible on the same native panels. Every binary mark compatible with both operations gives the same reading on `north-near` and `south-near`. Two independent marks could already store every panel. The obstruction concerns the actions they must perform. It leaves room for a mark that consults another mark or for a larger alphabet.

## Supply another subject

Give an ordered list of distinct strings in `labels` and a list of named total operations in `operations`. Each operation has a positive integer `arity`. Its flat `values` list gives native answer names for all operand tuples in Cartesian order, with the last operand changing fastest. For subject and output files outside the engine directory use absolute paths. [Panel source](examples/panels.json) · [Changed task](examples/panels-and-advance.json)

| Construction | What the tool derives and checks |
| --- | --- |
| `binary` (default) | On at most eight native elements it considers every nonconstant binary partition, tests whether every operation descends, and minimizes the number of marks needed to separate every pair. A refusal names a pair which no compatible binary mark separates. |
| `orbit` | Supply a unary cyclic `generator` by native operation name and optionally an `anchor` label. It derives one position per native name by repeated application. Other tasks must descend. This coordinate may store a table as large as the native operation. |
| `atoms` or `basis` | Supply a binary `generator` by name on a Boolean meet algebra or an elementary abelian two-group, respectively. The construction proposes atom memberships or basis coordinates and checks them against **every** declared operation. Failure of this particular choice leaves other encodings open. |

The checker applies every compiled transition to every native operand tuple, decodes the resulting name and compares it with the source. It verifies the minimum binary mark count or rechecks the refusal. The guarantee assumes one fixed encoding per object and independent memoryless updates at corresponding coordinates. The number of marks measures register count. The codebook, action tables, decoding work and the effort of using a drawing also matter when choosing a design. [Proof, independent controls and illustrated growing families](../../../archive/docs/research/addressed/Q155.md)
