# Initial opaque probes

Every `pNNN.json` file has only the opaque source-schema fields. Neither
the mathematical names below nor supplied coordinates occur in those
specifications. `make_probes.py` constructs their tables, then deterministically
scrambles state indices and symbol names. `test_suite.py` adds an independent
second scrambling and compares profile statuses and costs.

| File | Finite specification | Required distinguishing result |
|---|---|---|
| p001.json | One unary map on three states, one fixed state and one two-cycle | Rational scalar reflection and Euclidean/permutation realizations |
| p002.json | Binary map `(x,y) -> (x_2,y_1)` on four Boolean pairs | Matrix-affine realization; the operation is not medial |
| p003.json | Binary map `x*y=2x-y mod 3` | Three-dimensional rational normal-line reflection; rational affine obstruction |
| p004.json | Unary three-cycle | Affine, Euclidean and permutation discovery beyond products of two-state actions |
| p005.json | Multiplication, inverse and unit of the six permutations of three positions | Literal permutation-group realization, including a nullary operation |
| p006.json | Three-element chain with meet, join and its order relation | Multi-level lattice realization with exact relation reflection |
| p007.json | Five-element diamond lattice with its order relation | Non-distributive obstruction to literal chain-product and bounded mixed lattices |
| p008.json | Two-state NAND | Controlled mixed realization; affine and literal-order obstructions |
| p009.json | Commutative idempotent cyclic selector on three states | Hard obstruction across every declared family |
| p010.json | Seven-point characteristic-two projective incidence | Prime-field realization and rational projective obstruction |
| p011.json | Four rational projective points, exactly three on one line | Rational and prime-field projective realization |

The normal-line probe asks for idempotency, involutivity and left
self-distributivity. It deliberately does not ask the entire rational
normal-line domain to absorb the medial law of its particular three-state
restriction.

The test harness validates every supplied equation directly against the
finite input table before compilation. It copies `checker.py` alone into a
temporary directory and checks each certificate with both `-I` and `-I -O`.
All test-generated files are temporary. A SHA-256 comparison of every file
in the bundle before and after a successful run verifies that the test
command did not modify the bundle.

`make_probes.py` is the separate, explicitly mutating initial-data generator.
It is never called by the non-mutating test command. No blind holdout is
constructed by that generator.
