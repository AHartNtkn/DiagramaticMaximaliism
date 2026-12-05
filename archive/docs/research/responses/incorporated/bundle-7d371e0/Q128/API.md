# Complete reader interface

This interface is an implementation of the second designer's derived action account. It is not an input requirement imposed on the independent native author. The fixed source is the full ring `M_2(F_2)`; selecting a matrix or mathematical witness changes no native arithmetic.

## Model

`model.json` has schema `q128-05.action-family/1`, the exact `native_sha256`, and these fields:

- `matrix_order`: all sixteen native matrix IDs, in the supplied order.
- `matrix_zero`, `matrix_one`: the two given native identity IDs.
- `vectors`: four records `{id,coordinates}`, with IDs `v0,v1,v2,v3` for `(0,0),(0,1),(1,0),(1,1)` respectively.
- `vector_zero`: `v0`; `basis_vectors`: ordered `[v2,v1]`.
- `vector_addition`: four-by-four result-ID array in vector order.
- `matrices`: sixteen records `{id,entries,action,kernel,image,descriptor}`. `action` maps each vector ID to its image ID. `entries` retains the four given scalar coordinates. `kernel` and `image` are exact vector-ID lists. `descriptor` is `[is_zero,trace,determinant]`.
- `native_addition`, `native_multiplication`: the unchanged native result-ID arrays, available to the explicit native-table baseline. The action reader does not use these fields.
- `rank_one_grid`: records `{kernel_nonzero_vector,image_nonzero_vector,matrix}`.
- `invertible_matrices`, `central_matrices`, `descriptor_groups`: native-ID lists and groups computed and separately verified from the source.

The browser action reader reconstructs its action maps from the drawn arrow endpoints and labelled ports, and vector addition from the displayed table cells. The explicit table baseline reads the native operation tables instead. A complete-assignment witness links each combined reading. No separate per-query answer table is supplied.

## Algebraic terms and formulas

Terms are exactly:

```haskell
Term = Var Name | Const MatrixID | Add Term Term | Mul Term Term
Formula = Truth Bool | Equal Term Term | Not Formula
        | And Formula Formula | Or Formula Formula | Implies Formula Formula
        | Forall Name Formula | Exists Name Formula
```

Their complete JSON forms are:

```json
{"tag":"var","name":"A"}
{"tag":"const","id":"m04"}
{"tag":"add","left":{"tag":"var","name":"A"},"right":{"tag":"const","id":"m09"}}
{"tag":"mul","left":{"tag":"var","name":"A"},"right":{"tag":"var","name":"B"}}
{"tag":"true"}
{"tag":"false"}
{"tag":"eq","left":{"tag":"var","name":"A"},"right":{"tag":"const","id":"m00"}}
{"tag":"not","body":{"tag":"false"}}
{"tag":"and","left":{"tag":"true"},"right":{"tag":"false"}}
{"tag":"or","left":{"tag":"true"},"right":{"tag":"false"}}
{"tag":"implies","left":{"tag":"true"},"right":{"tag":"false"}}
{"tag":"forall","var":"A","body":{"tag":"eq","left":{"tag":"var","name":"A"},"right":{"tag":"var","name":"A"}}}
{"tag":"exists","var":"A","body":{"tag":"eq","left":{"tag":"var","name":"A"},"right":{"tag":"const","id":"m00"}}}
```

The textual parser accepts `+`, `*`, parentheses, native IDs `m00` through `m15`, and `0`/`1` for the two ring identities. It accepts `=`, `!=`, `not`, `and`, `or`, `=>`, `true`, `false`, `forall A. ...`, and `exists A. ...`. Multiplication binds more tightly than addition; negation more tightly than conjunction, then disjunction, then right-associative implication. Quantifier scope extends to the following formula, with parentheses available to restrict it. Unicode logical symbols are aliases. Repeated free variables refer to one matrix in one assignment. A quantified variable has ordinary lexical scope, including shadowing.

## Joint query

`readQuery(algebra, request)` accepts:

```json
{
  "mode":"search",
  "condition":"true",
  "test":"A != 0 and B != 0 and A*B = 0",
  "terms":["A+B", "B*A"],
  "bindings":{}
}
```

`condition` and `test` may be strings or formula ASTs; each term may be a string or term AST. Defaults are mode `search`, condition `true`, test `true`, no returned terms and no bindings. Every unbound free variable in condition, test or terms ranges over all sixteen native matrix IDs. Explicit bindings fix the named free variables; unknown IDs or bindings to unused/non-free names are rejected. There is no imposed fixed bound on term/formula depth or the number of variables. Evaluation is finite; large formulas can require large finite work.

Let `E` be the assignments satisfying the explicit bindings and condition. Every output row retains its complete free-variable assignment, the test truth, and the joint tuple of requested term values.

- In **search** mode, return every row in `E` satisfying the test. These rows are mathematical witnesses, not records of performed events. An empty result has status `no_witness`; it does not declare the native ring inconsistent.
- In **evidence** mode, an explicitly stipulated unknown selected assignment is constrained by the bindings and condition. Return every row of `E` and the distinct joint `(test truth, term values)` alternatives. Empty `E` has status `inconsistent_evidence`. One alternative has status `determined`; more than one has status `underdetermined`. `possibly_true` and `necessarily_true` are reported only for nonempty `E`.

The evidence mode is an explicit change of available information, not an assertion that the original source left the ring unknown. A chosen witness may be pinned as an exact mathematical selection. Pinning it does not establish that it was a previously unknown actual assignment.

The query result records the parsed ASTs, variable order, exact output rows and work counts. Row identity is the ordered complete assignment, not an independently chosen value in each displayed result column. All requested outputs are evaluated in that same assignment. Combining separate findings requires intersection on the common native assignment; concatenating independently possible output values is unsound.

## Reading and work

The action backend obtains a product by following `B` then `A` at each of the two basis ports and locating the unique matrix with the resulting ordered image pair. A sum uses the displayed vector-addition cells on the two image pairs, then the same exact inverse lookup. This gives the original native matrix ID. The full four-vector arrows remain inspectable; kernel/image and scalar-descriptor group readings are derived views with their native IDs retained.

The table backend performs the strongest direct native ordered-pair lookup. Primitive counters remain separate: arrow reads, vector-sum reads, native-table reads, inverse-ID reads, term/formula nodes, comparisons, quantifier bindings, candidate assignments, and copied assignment fields. They are executed protocol events, not measurements of human time or processor instructions.

The decoder proof in `THEORY.md` covers every finite term and formula and every combination admitted here. Executed finite tests supplement that proof; a finite test suite is not claimed to enumerate all formulas.
