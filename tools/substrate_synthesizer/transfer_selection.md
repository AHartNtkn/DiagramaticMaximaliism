# Independent post-freeze transfer selection

## Selection and information boundary

Selected theory: **the symmetric group S3**, acting on {1, 2, 3}.
Selection UTC: `2026-11-30T19:04:28.474281+00:00`.
Implementation freeze UTC: `2026-11-30T19:03:17.527272+00:00`.
Freeze manifest SHA-256: `1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba`.

One candidate was selected. The choice was fixed before the transfer input was
written and before any implementation, detector, view, or pipeline result was
inspected. No candidate search or tuning based on detector behavior occurred.

The only external file contents read for selection and encoding were
`SCHEMA.md` and `freeze.json`. The frozen files named by the manifest were read
as byte streams solely to calculate SHA-256 hashes; their contents were not
printed, interpreted, or used in selection or encoding. No implementation,
test, vocabulary, development input, generated pipeline output, or other
agent's discussion was inspected. This report and the encoder are independent
of the synthesizer and checker. Neither program has been run by the selector.

## Exact finite structure

The domain is the set of all six bijections from {1,2,3} to itself. A triple
`(a,b,c)` denotes the permutation taking `1` to `a`, `2` to `b`, and `3` to `c`.
The binary operation is composition: `(g h)(i) = g(h(i))`, so the right argument
acts first. The unary operation sends each permutation to its inverse. The
nullary operation returns the identity permutation. There are no supplied
relations. All operation tables are total.

The JSON sort ID is `p5`. Its element identities are:

| Opaque element ID | Permutation | Image triple |
|---|---|---|
| `k7` | `e` | `(1, 2, 3)` |
| `v2` | `(12)` | `(2, 1, 3)` |
| `c9` | `(13)` | `(3, 2, 1)` |
| `h4` | `(23)` | `(1, 3, 2)` |
| `r6` | `(123)` | `(2, 3, 1)` |
| `b8` | `(132)` | `(3, 1, 2)` |

| Opaque operation ID | Exact interpretation | Table rows |
|---|---|---:|
| `w3` | `(g,h)` maps to `g` composed with `h` | 36 |
| `f8` | `g` maps to its inverse | 6 |
| `u5` | the unique empty argument tuple maps to `e` | 1 |

The input has exactly the four schema keys `sorts`, `relations`, `operations`,
and `tasks`. It supplies opaque IDs, finite raw tables, and formal task
expressions. It has no theory tag, decomposition, construction recipe, drawing
instruction, coordinate, detector selector, or answer annotation. Mathematical
names and the identity mapping appear only in this separate report and encoder.
Element, operation, table-row, and task order are shuffled by a fixed seed.
One sort of size six requires `6! = 720` candidate renumberings, below the
schema limit of 250,000; its size is below the limit of eight.

## Why this is a new subject

The supplied structure and questions are about noncommutative finite groups.
They use permutation composition, inversion, conjugacy, centralizers, element
orders, and commutators. The signature supplies no ring addition, topology
incidence, or edit adjacency. In particular, `(12)(23) = (123)` whereas
`(23)(12) = (132)`, so multiplication is noncommutative. This subject is distinct
from the three development subjects: commutative rings, finite topological
spaces, and reversible/undirected edit graphs. This statement does not predict
which frozen detectors or views will succeed.

## Formal tasks and independent expected answers

For interpretation below, free variable `a6` is x, `j2` is y, and `d0` is z;
the quantified variable `n4` is g. All these variables range over the six
permutations. `e` is the nullary operation value. Juxtaposition is the supplied
composition, with parentheses explicitly present in the JSON AST.

| Task ID | Predicate | Expected true assignments |
|---|---|---|
| `q61` | x y = y x | 18 of 36 ordered pairs |
| `q23` | there exists g such that g x g^(-1) = y | 14 of 36 ordered pairs |
| `q87` | for every y, x y = y x | x = e; 1 of 6 |
| `q42` | x differs from e and x x = e | the three transpositions; 3 of 6 |
| `q15` | x differs from e and (x x) x = e | the two 3-cycles; 2 of 6 |
| `q96` | there exist x,y such that ((x y) x^(-1)) y^(-1) = z | z in {e,(123),(132)}; 3 of 6 |
| `q34` | there exists x such that x x = z | z in {e,(123),(132)}; 3 of 6 |
| `q70` | associativity, two-sided identity, and two-sided inverse laws | true, with the one empty free-variable assignment |

Task `q70` is the conjunction of: for all x,y,z, `(x y) z = x (y z)`;
and for all x, `e x = x`, `x e = x`, `x^(-1) x = e`, and `x x^(-1) = e`.

These answers follow directly from the specified permutation action and are
exhaustively recomputed by `build_expected_answers()` in `transfer_encoder.py`.
That function does not interpret the task AST or import pipeline code.

For `q61`, the centralizer of e has six elements, each transposition has a
centralizer of size two, and each 3-cycle has a centralizer of size three.
Thus the number of commuting ordered pairs is `6 + 3*2 + 2*3 = 18`.
For `q23`, the conjugacy classes are `{e}`, `{(12),(13),(23)}`, and
`{(123),(132)}`, giving `1^2 + 3^2 + 2^2 = 14` ordered pairs. These same
centralizers give center `{e}`. The identity has order one, transpositions
have order two, and 3-cycles have order three. Every commutator is even; the
identity and both 3-cycles are attained. The transpositions and identity square
to e; each 3-cycle squares to the other 3-cycle. Associativity follows from
function composition, and the supplied identity and inverses satisfy both
sides of their respective laws.

Complete expected true assignments are recorded below. Every other assignment
of the listed free variables is false. The input supplies total operations, so
none of these tasks has an undefined intermediate result.

```json
{
  "q15": {
    "false_count": 4,
    "free_variables": [
      "a6"
    ],
    "total_assignments": 6,
    "true_assignments": [
      {
        "a6": "b8"
      },
      {
        "a6": "r6"
      }
    ],
    "true_count": 2
  },
  "q23": {
    "false_count": 22,
    "free_variables": [
      "a6",
      "j2"
    ],
    "total_assignments": 36,
    "true_assignments": [
      {
        "a6": "b8",
        "j2": "b8"
      },
      {
        "a6": "b8",
        "j2": "r6"
      },
      {
        "a6": "c9",
        "j2": "c9"
      },
      {
        "a6": "c9",
        "j2": "h4"
      },
      {
        "a6": "c9",
        "j2": "v2"
      },
      {
        "a6": "h4",
        "j2": "c9"
      },
      {
        "a6": "h4",
        "j2": "h4"
      },
      {
        "a6": "h4",
        "j2": "v2"
      },
      {
        "a6": "k7",
        "j2": "k7"
      },
      {
        "a6": "r6",
        "j2": "b8"
      },
      {
        "a6": "r6",
        "j2": "r6"
      },
      {
        "a6": "v2",
        "j2": "c9"
      },
      {
        "a6": "v2",
        "j2": "h4"
      },
      {
        "a6": "v2",
        "j2": "v2"
      }
    ],
    "true_count": 14
  },
  "q34": {
    "false_count": 3,
    "free_variables": [
      "d0"
    ],
    "total_assignments": 6,
    "true_assignments": [
      {
        "d0": "b8"
      },
      {
        "d0": "k7"
      },
      {
        "d0": "r6"
      }
    ],
    "true_count": 3
  },
  "q42": {
    "false_count": 3,
    "free_variables": [
      "a6"
    ],
    "total_assignments": 6,
    "true_assignments": [
      {
        "a6": "c9"
      },
      {
        "a6": "h4"
      },
      {
        "a6": "v2"
      }
    ],
    "true_count": 3
  },
  "q61": {
    "false_count": 18,
    "free_variables": [
      "a6",
      "j2"
    ],
    "total_assignments": 36,
    "true_assignments": [
      {
        "a6": "b8",
        "j2": "b8"
      },
      {
        "a6": "b8",
        "j2": "k7"
      },
      {
        "a6": "b8",
        "j2": "r6"
      },
      {
        "a6": "c9",
        "j2": "c9"
      },
      {
        "a6": "c9",
        "j2": "k7"
      },
      {
        "a6": "h4",
        "j2": "h4"
      },
      {
        "a6": "h4",
        "j2": "k7"
      },
      {
        "a6": "k7",
        "j2": "b8"
      },
      {
        "a6": "k7",
        "j2": "c9"
      },
      {
        "a6": "k7",
        "j2": "h4"
      },
      {
        "a6": "k7",
        "j2": "k7"
      },
      {
        "a6": "k7",
        "j2": "r6"
      },
      {
        "a6": "k7",
        "j2": "v2"
      },
      {
        "a6": "r6",
        "j2": "b8"
      },
      {
        "a6": "r6",
        "j2": "k7"
      },
      {
        "a6": "r6",
        "j2": "r6"
      },
      {
        "a6": "v2",
        "j2": "k7"
      },
      {
        "a6": "v2",
        "j2": "v2"
      }
    ],
    "true_count": 18
  },
  "q70": {
    "false_count": 0,
    "free_variables": [],
    "total_assignments": 1,
    "true_assignments": [
      {}
    ],
    "true_count": 1
  },
  "q87": {
    "false_count": 5,
    "free_variables": [
      "a6"
    ],
    "total_assignments": 6,
    "true_assignments": [
      {
        "a6": "k7"
      }
    ],
    "true_count": 1
  },
  "q96": {
    "false_count": 3,
    "free_variables": [
      "d0"
    ],
    "total_assignments": 6,
    "true_assignments": [
      {
        "d0": "b8"
      },
      {
        "d0": "k7"
      },
      {
        "d0": "r6"
      }
    ],
    "true_count": 3
  }
}
```

## Reproduction and freeze verification

Run this standalone encoder with:

```sh
python /workspace/scratch/b108cef64e7b/q55/transfer_encoder.py
```

It writes only `inputs/transfer_04.json` and `transfer_selection.md`, neither of
which is listed in the freeze manifest. The existing source file
`transfer_encoder.py` is also outside that manifest. It checks the exact
manifest digest and every listed frozen-file digest before and after writing.

Input SHA-256: `3b2d2d338e4fb765197753645f7f34823998e01da1c9cfe5f1e8130b0aa5667e`.

Before-write verification:

```json
{
  "all_match": true,
  "frozen_files_verified": 15,
  "manifest_sha256": "1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba",
  "verified_utc": "2026-11-30T19:07:04.123285+00:00"
}
```

After-input-write verification:

```json
{
  "all_match": true,
  "frozen_files_verified": 15,
  "manifest_sha256": "1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba",
  "verified_utc": "2026-11-30T19:07:04.128473+00:00"
}
```

The encoder performs one further hash verification after saving this report and
prints its result. No synthesizer/checker outcomes are claimed here. The parent
agent will run the frozen pipeline and report its actual successes, failures,
and missed structure.
