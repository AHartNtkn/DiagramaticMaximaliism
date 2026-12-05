# Binary 2 × 2 matrices

## Native sets and identifiers

Let `F = {0, 1}`. For `x, y ∈ F`, define

- `x +₂ y = (x + y) mod 2`;
- `x ·₂ y = (x y) mod 2`.

Let `M` be the set of all 2 × 2 matrices whose entries belong to `F`.
For `a, b, c, d ∈ F`, the identifier of `[[a, b], [c, d]]` is

`id([[a, b], [c, d]]) = 8a + 4b + 2c + d`.

Thus the matrix identifiers are precisely the integers from 0 through 15.
The distinguished matrices are `Z = [[0, 0], [0, 0]]` and
`I = [[1, 0], [0, 1]]`, with identifiers 0 and 9 respectively.

## Native operations

For `A = [[a, b], [c, d]]` and `B = [[e, f], [g, h]]`, define

```
A + B = [[a +₂ e, b +₂ f],
         [c +₂ g, d +₂ h]]

A B = [[(a ·₂ e) +₂ (b ·₂ g), (a ·₂ f) +₂ (b ·₂ h)],
       [(c ·₂ e) +₂ (d ·₂ g), (c ·₂ f) +₂ (d ·₂ h)]]
```

The order of the factors in `A B` is the order written.

## Files and evaluation

`elements.csv` gives every matrix identifier and its four entries, in the
column order `id,a,b,c,d`.

`addition.csv` and `multiplication.csv` give the complete native operation
tables. The first column is the left operand. The remaining column headers
are the right operands, in identifier order. Each table entry is a matrix
identifier.

`evaluator.py` implements the constructor, entry projection, addition, and
multiplication using integer arithmetic. It has no external dependencies.
Its command forms are:

```
python evaluator.py matrix a b c d
python evaluator.py entries matrix_id
python evaluator.py add left_id right_id
python evaluator.py multiply left_id right_id
```

`matrix`, `add`, and `multiply` print a matrix identifier. `entries` prints
`[a,b,c,d]` as JSON. Input identifiers must belong to `{0,…,15}` and input
entries must belong to `F`.
