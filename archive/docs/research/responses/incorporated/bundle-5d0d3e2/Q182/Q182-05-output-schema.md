# Generic compiler and reader data contract

## Run

```sh
python3 q182_synthesis.py --compile Q182-05-generic-fixture.json --output Q182-05-generic-fixture-compiled.json --reader Q182-05-generic-fixture-reader.json --repair
python3 q182_synthesis.py --self-test
```

The compiler accepts exactly the finite syntax and bounds in the frozen procedure. It has no per-claim solver selector, diagram hint, expected verdict, or proof-device field. Unknown native fields are rejected. The executable uses Python's standard library only.

## Native JSON

Required top-level fields are `schema`, `domains`, `prefix`, and `atoms`. `schema` is exactly `q182-05-native-v1`. Optional `id` and `title` are display text and have no mathematical effect.

`domains` maps variable names to nonempty lists of one to three distinct values. Values are integers or strings; Booleans are rejected. Equality is typed, so integer `0` and string `"0"` are distinct. Domain order is retained for table columns and deterministic choice tie-breaks.

`prefix` is a list of at most four records, each exactly `{q,var}`. The value of `q` is `forall` or `exists`. Variable names are nonempty strings; each is bound once and has exactly one declared domain. An empty prefix is allowed.

`atoms` is a list of at most five records, each exactly `{id,vars,rows}`. Atom IDs are nonempty and distinct. `vars` lists distinct bound variable names. `rows` lists exactly the true tuples, without duplicates; each coordinate has the variable's declared type and value. Omitted tuples are false. A nullary true relation has `vars:[]` and `rows:[[]]`; a nullary false relation has `rows:[]`. No atoms means the true empty conjunction.

The compiler normalizes atom column order to prefix order without changing meaning. Native leaves preserve every source atom. No additional semantic assumptions are inferred from names or titles.

## Reader-only JSON

The reader file has schema `q182-05-reader-v1` and fields:

* `id`, `title`: display labels.
* `native`: the complete normalized native source.
* `leaves`: the complete source relations, with fields `id`, `bag`, `scope`, `rows`.
* `proof`: the selected local proof operation tree.

A relation record is `{bag,scope,rows}`. `bag` is the list of original atom IDs whose conjunction and permitted eliminations produced this relation. `scope` lists the live variable names. Every row lists the actual typed native values in that scope order. Rows are sorted by their domain indices. An empty relation is explicitly `rows:[]` and retains its scope.

Every proof node has `id`, `op`, and `state`. Node IDs are deterministic paths such as `root.next` and `root.branch0`; they are references, not native variables.

The state is `{alpha,live_prefix,factors}`. `alpha` records the actual values assigned to an outer prefix. `live_prefix` is the remaining native quantifier prefix. `factors` lists the complete current factor relations. A repeated native variable name denotes one binding across all factors.

### MERGE

Fields:

* `merge_kind`: `JOIN` or `PRODUCT`.
* `inputs`: the two current factor relations.
* `output`: their natural join.
* `shared`: the exact common live variable names, empty for a product.
* `groups`: records `{key,left_rows,right_rows,pairs}`.
* `next`: the continued proof.

Each `key` gives the values of `shared`. `left_rows` and `right_rows` are zero-based indices into the displayed input rows with that key. Each `pairs` entry is `{left,right,output}`, giving the two source-row indices and their resulting output-row index. Every compatible pair is listed; incompatible coordinate values never share a group. One-sided groups remain visible. With no common coordinates there is one empty key whenever either input has a row, and compatibility is unrestricted tuple concatenation.

### ELIM

Fields:

* `quantifier`: `exists` or `forall` from the native prefix.
* `variable`, `domain`: the eliminated coordinate and its complete declared values.
* `input`, `output`: the relation before and after elimination.
* `grid`: complete records `{surviving,cells,output_row}`.
* `next`: the continued proof.

There is a grid row for every possible surviving tuple, including tuples without support. Each cell is `{value,present,input_row}`. `input_row` is its supporting source-row index, or null. `output_row` is the surviving tuple's output index, or null. Existential elimination retains a grid row with at least one marked cell. Universal elimination retains a row only when every domain-value cell is marked. All cells in one row refer to the same surviving binding.

### VACUOUS

Fields are `quantifier`, `variable`, `domain`, `default`, and `next`. The variable is absent from every current factor. Its domain is nonempty. The default is the first declared value and supplies an irrelevant winning choice when needed.

### CASE

Fields are `quantifier`, `variable`, `domain`, and `branches`. Each branch is `{value,proof}`. The full declared domain is printed even when a decisive branch suffices.

For a positive universal or a negative existential certificate, every domain value has a retained branch. A positive existential or a negative universal certificate retains a least-cost decisive branch. The branch's state records the fixed outer value and the correspondingly restricted factors. The case split never changes the native quantifier order.

### CLOSED

Fields are `truth`, `empty_conjunction`, and `factor`. No variables remain. `factor` is the nullary conjunction relation, or null for the empty conjunction. The empty tuple means true; an empty relation means false. This is a terminal result reached through the displayed local operations, not an additional opaque native leaf.

## Producer-only compiled JSON

The compiled file has schema `q182-05-compiled-v1`. It includes:

* The normalized native source and its hash.
* `truth` and `initial_leaf_cost`.
* `selected`: chosen operation, card cost, additional and total certificate cost, operation-node count, and canonical control serialization.
* `first_moves`: every applicable root move with its checked truth and optimal continuation cost.
* `fallback`: complete join-then-inner-elimination plan and its charged cost.
* `reader`: the reader-only data described above.
* `strategy`: locally decoded winning decisions and all checked opponent plays.
* `search`: evaluated state and relation-table counts, prospective state bound, and a statement that no truth oracle was used by the planner.
* `certificate_cost_audit`: an independent recount from the exported relation rows, pairing records, full fibre grids and retained branch panels. The public `audit_reader_cost` function does not invoke the planner or re-synthesize the claim.
* Optional `observation_release`, when requested.

The producer search alternatives, costs, and native-game audit results are not supplied as diagram leaves. A reviewer can receive only the reader file and fixed conventions.

## Local strategy reconstruction

For a true sentence, the winner is `exists`; for a false one it is `forall`. The decoder follows the selected local proof. It reverses joins through identical common coordinates, uses supporting existential cells, follows actual opponent columns, and obeys retained case branches. For a negative join it retains a failed conjunct; a negative universal fibre supplies a failed value.

The decoder is run on every complete tuple of opponent values. The audit checks the native atoms on every resulting play and checks that each winning choice is identical whenever all preceding opponent observations agree. Thus a later observation cannot silently influence an earlier choice. The procedure does not enumerate winning strategies to choose one.

## Observation-release output

The repair search retains domains and atoms. It enumerates interleavings of the original universal-variable order and existential-variable order, permitting only universals to move earlier across existentials. Every such reversed pair costs one. Each candidate is processed by the identical planner.

`candidates` records the prefix, released pairs, release cost, truth, diagram cost, and decoded strategy. `selected` is a true candidate of minimum release cost, then minimum diagram cost, then canonical prefix order. It is null if this repair class cannot make the sentence true. The changed prefix is a changed information contract and must be displayed as such.

## Audit separation

`Native.direct_truth()` evaluates the original quantified game by direct finite recursion. It is called only by the generic self-test, not by the synthesis recurrence, local decoder, or figure construction. The generic fixtures and tests are established before the independent claims are read. They are implementation checks, not independently specified application claims.
