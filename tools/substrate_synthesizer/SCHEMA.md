# Uniform finite-table input

The synthesizer accepts a JSON document with exactly four keys: `sorts`,
`relations`, `operations`, `tasks`. It has no theory, notation, layout or
renderer selector. All identifiers are arbitrary nonempty strings; their
spelling and array order carry no mathematical meaning. An element identifier
is scoped by its sort. Relations and operations have separate namespaces.

## Signature and finite tables

- `sorts` is a nonempty array of `{ "id": string, "elements": [string,...] }`.
  Every element array is nonempty and has no duplicates. Sort IDs are unique.
- `relations` is an array of `{ "id": string, "sorts": [sortId,...],
  "tuples": [[elementId,...],...] }`. The length and typing of each tuple
  must match `sorts`. Listed tuples are true; all unlisted tuples are false.
  Relation IDs are unique; repeated tuples are rejected.
- `operations` is an array of `{ "id": string, "inputs": [sortId,...],
  "output": sortId, "table": [{"args":[elementId,...],"value":elementId},...] }`.
  Argument tuples are unique and well typed. An unlisted argument tuple is
  undefined. Totality is a table property, not an extra declaration. Nullary
  operations use `inputs:[]` and an argument tuple `[]`.

The implementation accepts at most 8 elements per sort and at most 250,000
candidate renumberings. If sort sizes are n_i, the latter count is
`product(factorial(n_i))*product(factorial(numberOfSortsOfSize(k)))`.
Exceeding either bound is an explicit input rejection. These are computational
limits, not mathematical properties of the supplied structure.
The anonymous mathematical tables are minimized first. Tied witnesses are
resolved using task syntax with variable/task labels erased; this keeps task
bindings invariant under permutations of mathematically identical sorts or
symbols. Tasks cannot change the anonymous mathematical tables or detectors.

## Tasks

`tasks` is a nonempty array of `{ "id": string, "variables": [...],
"expression": expression }`. Task IDs are unique. A variable declaration is
`{"id": variableId,"sort":sortId}` or
`{"id":variableId,"subsets":sortId}`. The latter ranges over all subsets of
the named sort. Tasks are evaluated on every assignment to their free
variables. A task may also have no free variables.

Every expression is a JSON record with exactly one of the following keys.

| Constructor | Value | Result |
|---|---|---|
| `var` | variable ID | Its assigned element or subset |
| `const` | `{sort: sortId, element: elementId}` | A typed element |
| `op` | `{symbol: operationId, args: [expression,...]}` | Operation result or undefined |
| `rel` | `{symbol: relationId, args: [expression,...]}` | Boolean |
| `eq` | Two same-type expressions | Boolean equality |
| `leq` | Two integer expressions | Integer comparison |
| `not` | Boolean expression | Boolean negation |
| `and`, `or` | Array of Boolean expressions | Conjunction or disjunction |
| `exists`, `forall` | `{var: variableId, sort: sortId, body: Boolean expression}` | Finite quantifier |
| `distance` | `{symbol: relationId, args: [element,element]}` | Shortest-path distance |
| `row_leq` | `{symbol: relationId, args: [element,element]}` | Inclusion of two incidence rows |
| `adherence` | `{symbol: relationId, args: [element,subset]}` | Every incident column meets the subset |

`distance` requires a connected, nonempty, symmetric, irreflexive binary
relation on one sort. `row_leq` and `adherence` require a binary relation;
their element/subset inputs belong to its first sort. Under a verified finite
topology interpretation, adherence is membership in topological closure.
Without that interpretation it retains the explicitly stated incidence meaning.
No constructor supplies a structural decomposition, drawing instruction,
coordinate, proof hint or mathematical theory name.

Undefined operations use JSON null as a distinguished result. Applying an
operation to an undefined argument remains undefined. A relation, row-inclusion
or adherence test with an undefined argument is false; a distance is undefined.
Equality compares distinguished undefined results as equal. An integer
comparison with an undefined operand is false. These are declared task-language
semantics, not a claim about any logic of partial terms.

## Complete small example

```json
{
  "sorts": [
    {"id":"aa","elements":["a0","a1"]},
    {"id":"bb","elements":["b0","b1","b2"]}
  ],
  "relations": [
    {"id":"rr","sorts":["aa","bb"],
     "tuples":[["a0","b2"],["a1","b1"],["a1","b2"]]}
  ],
  "operations": [],
  "tasks": [
    {"id":"tt","variables":[{"id":"x","sort":"aa"},{"id":"y","sort":"bb"}],
     "expression":{"rel":{"symbol":"rr","args":[{"var":"x"},{"var":"y"}]}}}
  ]
}
```

Run `python synth.py input.json result-directory`, then
`python -I checker.py input.json result-directory/certificate.json observations.json`.
The checker does not import the synthesizer or its renderer.
