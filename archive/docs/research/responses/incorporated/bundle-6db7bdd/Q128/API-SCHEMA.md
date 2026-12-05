# Round-04 compiler and mark-reader API

The normative mathematical contract is `METHOD-FREEZE.md`. `compiler-seal.json` fixes the implementation used before independent fresh-subject selection. `control-api-examples.json` supplies complete JSON examples for the APIs below. `unresolved-effect-rebase.json` is a regression example preserving two distinct possible old effects as qualified branches.

## Source and compiler

```sh
python context_synthesis.py controls/word.json models/word.json
python check_compiler_controls.py
```

`compile_source(source)` accepts exactly the frozen native circuit schema. Operation IDs must be distinct. Repeated identical operation-table rows are accepted; conflicting rows are rejected. An input and a calculation node may have the same string ID because references are explicitly tagged. Empty native IDs and values are permitted. Zero-argument operations, zero inputs, and zero editable inputs are supported. All typed input assignments are legal; only the declared edit permissions restrict a query's scope.

The compiled schema is `q128-04.context-model/1`. It has these fields:

| Field | Shape and meaning |
|---|---|
| `method_sha256`, `compiler_sha256`, `source_sha256` | Frozen-method bytes, producer bytes, and canonical native-source JSON hashes. |
| `algebra_id`, `model_id` | Typed algebra identity and calculation/use identity; current input values do not enter `model_id`. |
| `sorts` | Ordered `{id, values}` records, preserving native alphabet keys. |
| `inputs` | Ordered `{id, sort, editable}` records. Current values live in the retained state. |
| `nodes`, `output`, `topological_order`, `output_sort` | Original typed references, a valid evaluation order, and the output type. Repeated references retain one input identity. |
| `use` | The supplied scope permission. |
| `primitive_tables` | `{id, arguments, result, rows, columns, marks}`; `arguments` names argument sorts, `rows` lists native argument tuples, `columns` lists result values, and `marks` is a binary row-by-column matrix. |
| `polynomial_banks` | One `{input_sort, functions, closure, finite_map_bound}` record per editable input sort. |
| `initial_state` | The initial complete native assignment and its identity/version/fingerprint. |
| `scope_profiles` | Every initially eligible scope and its actual calculation-response derivation. |
| `profile_groups`, `refinement_trace` | Exact whole-response classes, progressive distinguishing probes, and separating values. |
| `work`, `physical_cost` | Discrete construction/reading counts and physical table/reference sizes. |

A polynomial function is `{id, output_sort, rows, columns, marks, derivation}`. Its rows are unary native tuples `[[v], ...]`. Its derivation is one of:

- `{kind: "constant", value: y}`;
- `{kind: "identity"}`;
- `{kind: "apply", operation: op, arguments: [function_id, ...]}`.

These witnesses use only previously constructed functions. Every bank also supplies the full closure relation as `{operation, arguments: [function_id, ...], function_id}` records. The leastness witness and complete closure are independently checked. A function's presence in this bank is not a permission to use it as the current whole's response.

Each scope profile is `{scope, sort, current_value, function_id, derivation}`. The derivation has:

- `inputs: [{input, function_id}]` for every native input record;
- `constants: [{sort, value, function_id}]` for distinct explicit constants referenced by the calculation;
- `nodes: [{node, operation, arguments: [function_id, ...], function_id}]` in topological order;
- `output: function_id`.

`profile_groups` has records `{sort, function_id, scopes}`. It groups solely by the typed complete response, including across different current-value pools. This does not identify the native assignments produced by different scopes.

`refinement_trace` separates homogeneous `(sort,current_value)` pools. Each record has `sort`, `current_value`, `stages`, and `separating_values`. A stage has `probe`, `tested_values`, and `classes: [{observed_outputs, scopes}]`. The first probe is the current value; later probes follow the remaining native alphabet order. Every pair of unequal response functions in that pool has a witness `{left_scope, right_scope, value, left_output, right_output}`. The separating value is the first differing value in native alphabet order.

## Exact identities and hashes

Canonical JSON uses `ensure_ascii=False`, `sort_keys=True`, and separators `(',', ':')`, encoded as UTF-8. Digests are SHA-256.

- A function ID is `"F" + digest([input_sort, output_sort, ordered_output_values])`.
- `assignment_sha256` hashes the complete dictionary from input IDs to native values. The model ID and integer assignment version are checked separately.
- `algebra_id` hashes `{sorts, operations}` with operation tables normalized to one row for every argument tuple in native product order.
- `model_id` hashes `{algebra_id, inputs, nodes, output, use}`; these `inputs` omit initial values.
- Operation-record and query-receipt hashes detect inconsistent record changes. They are not authentication or historical-attestation mechanisms. A self-consistent different query is a different legitimate request; an independent audit can additionally compare a receipt against the originally retained external request.

Different presentations can have different model IDs. Native semantic equivalence under a stated correspondence is a separate claim checked from the native definitions. No equality of pixels or hash IDs substitutes for that proof.

## Retained states and context reconstruction

`initial_state(model)` returns a copy of the initial state. `make_state(model, assignment, version=0)` validates a complete typed assignment and creates:

```text
{model_id, version, assignment, assignment_sha256}
```

Versions are nonnegative integers. Every successful commit increments the version, including an explicitly permitted no-op substitution. Direct use of a state from another model is rejected.

`reader_projection(model)` removes compiler audit/cost metadata and returns the public incidence marks, native keys, typed references and retained-state fixture. The compiled model never stores the original unmarked operation-value table as a second reader oracle.

`derive_profiles(model, state)` composes all current scope responses from public primitive marks, binds each computed function to its public incidence table, and returns:

```text
{model_id, version, assignment_sha256, whole,
 profiles, groups, refinement_trace, work}
```

The initial profiles are a reusable public construction. A later query derives its relevant scopes from the new assignment. A supplied later atlas is checked by reconstructing its profiles from marks; that verification work is charged. A stale atlas is rejected.

## Query, native choice, and return

The call signature is:

```python
query(model, state, p, kind="achievement", scope_mode="one", scope=None,
      value=None, targets=None, require_change=False, atlas=None)
```

`p` must identify an editable input. Scope modes are:

- `one`: only `[p]`; do not supply `scope`.
- `chosen`: supply one eligible scope containing `p`.
- `discover`: consider every current eligible scope containing `p`; do not supply `scope`.

For `kind="substitution"`, supply one typed `value` and no targets. For `kind="achievement"`, supply `targets` as a native output-value list and no replacement value. Target duplicates are removed and the set is put in native output order. An empty target set is permitted. With `require_change=True`, the current value is excluded.

The result has `record`, `realizations`, `minimal_successful_scopes`, `status`, `unresolved_choice`, `work`, `phase_work`, `scalar_use_cost`, `receipt_sha256`, and `data_used`. A realization is:

```text
{id, scope, value, whole, assignment, function_id}
```

Every realization has its complete native updated assignment. Inclusion-minimal successful scopes are reported separately; other realizations are retained. The result status is `no_realization`, `unique_realization`, or `choice_required`.

The operation record retains algebra/model identity, assignment version and fingerprint, a full assignment snapshot, persistent native binding schema, selected input, sort/current value, scope mode, exact scopes, actual scope derivations, intent, requested value or target set, the genuine-change flag, all lightweight `{scope,value,whole,function_id}` possibilities, an optional explicit `choice`, and its record digest.

`commit(model, state, query_result, choice_index=None)` rejects stale model/version/assignment evidence and inconsistent receipts. It reruns the query from the actual marks and compares the complete native realization family and scope witnesses. This validation is charged separately. If more than one realization remains, a choice index is required. Return applies exactly the selected scope's uniform native assignment patch and produces:

```text
{state, whole, choice, record, work, phase_work,
 scalar_use_cost, validation_note}
```

The returned state has the incremented version. The completed record retains the old request and the chosen scope/value/effect; it does not silently redefine that scope under the new assignment. A new query may use that retained scope after revalidation. In the word control, the retained two-position role after `BBBB` is distinct from a newly selected four-position role.

## Explicit rebasing and a change of law

```python
rebase(model, new_state, record, preserve="command", scope_policy="retain")
```

Normal commits never cross model identities. An explicit rebase can use changed laws while requiring the same persistent input IDs, input sorts, output sort, and native value alphabets. A mismatch returns `alignment_required`; an explicit, independently checked native alignment is needed before proceeding. Changing domain ordering alone does not change those native alphabets.

`preserve="command"` retains each old `(scope,value)` command. It cannot be combined with `scope_policy="rediscover"`, since changing the scope changes the command. `preserve="effect"` retains the achievement query's target set. For a substitution, each old realized effect remains a separately qualified origin-labelled continuation. A committed substitution has one origin. Uncommitted substitutions with different possible effects do not become one silently unioned target set.

`scope_policy="retain"` revalidates each old scope. `scope_policy="rediscover"` is an explicit request to find scopes again for the intended effect. Invalid old scopes are reported rather than silently shrunk or replaced.

The returned structure has `status`, `queries`, `rejected_scopes`, `old_context_reused=False`, and work counts. Successful branches additionally record old/new model IDs and versions, the preservation policy, and a convenience `query` field that is non-null only when exactly one branch remains. Substitution-to-effect branches carry `rebase_origin_realization`. Status `rebased` means the continuations were computed; it does not commit any branch. All old function IDs are replaced by actual derivations under the new model and assignment.

## Work and comparison scope

The reader reports primitive/function site inspections, map-row lookups, native-ID/value reads, comparisons, native writes, materialized answer-value writes, entry/return/orientation actions, retained records, context rebuilds, pointwise compositions, decoded public functions, references and cache hits. Query work separates entry from action. Commit work includes repeated receipt validation and the native return. These vectors are declared operations, not a complete processor-instruction count or measured human time.

The supplied scalar policy adds map-row lookups, ID/value reads, comparisons, native and answer writes, entry/return and orientation actions. Site counts and storage remain visible separately. Construction and teaching are separate lifecycle costs.

`compare_query_plans` is an explicit initial comparator, not an exhaustive or strongest-baseline result. It runs native overview evaluation with unaffected-node reuse, the actual response reader, an authored identical response plan, one stated rich-overview orientation protocol, and the native symbolic calculation. It reports equality of native answers and chooses staying on ties. A rich overview with indexed focus, a simplified supplied symbolic formula, and other explicit protocols can improve those comparisons; they must be credited. Complete lifecycle comparisons also need the full native answer/record copies, initial bank/atlas construction, subsequent rebuilding, and native return, beyond a query-only score.
