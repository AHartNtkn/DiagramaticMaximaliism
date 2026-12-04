# Q157 — Complete construction and reproduction

Read **Q157-resolution.md** for the theorem, all proofs, the control, two growing source families, the fresh vector source, the changes of laws and access, the dialogue, and the scope/cost analysis.

Open **Q157-demo.html** in a browser. It is self-contained, works offline, and accepts edited graph or finite-field vector data. The input fixtures are source data, not expected capability menus. Every change regenerates the certificates and checks every line order. The reader selects actual intervals; desired answer sets are never automatically selected.

## Files

| File | Purpose |
|---|---|
| Q157-resolution.md | Complete research answer. |
| q157.py | Exact Python generator, complete line synthesis, native certificates, self-tests. |
| Q157-engine.js | Independently written exact finite-field/graph JavaScript implementation. |
| Q157-demo.html | Complete offline interactive demonstration, including the JavaScript engine. |
| Q157-checks.json | Saved Python test results, including all five-vector native certificates. |
| Q157-independent-checks.py / .json | Independent all-proper-subset and determinant-based audit. |
| Q157-check-browser-engine.cjs | Independent native-certificate checker for the JavaScript engine. |
| Q157-check-ui.cjs | DOM-event functional checks for the actual demonstration scripts. |
| Q157-cross-check.cjs | Exact Python/JavaScript agreement on the supplied finite-field and graph fixtures. |
| make_figures.py | Recompute every illustrated selection and write the three PNG/SVG figures. |
| examples/ | Complete graph, vector, and finite satisfaction-table inputs. |
| MANIFEST.json | SHA-256 hashes of the delivered files. |

## Run the exact construction

Python 3.10 or later is sufficient; the main program has no third-party dependencies.

    python3 q157.py --self-test --out Q157-checks.json
    python3 q157.py --input examples/five-vectors.json --out five-line.json
    python3 q157.py --input examples/five-vectors.json --intervals 2 --out five-two-intervals.json
    python3 q157.py --input examples/changed-law.json --out changed-line.json
    python3 q157.py --input examples/rank-two-five.json --intervals 3 --out rank-two.json
    python3 q157.py --input examples/truth-horn.json --out horn.json

The JSON output lists the native source, every minimal support and blocking deletion, native positive/negative evidence and minimality witnesses, status facts, every maximal feasible bundle, every minimal infeasible bundle, and device-equivalent capabilities. Use **--omit-certificates** only to omit the potentially large native evidence from the output.

The algorithm is finite and exhaustive. Certificate enumeration can be exponential, and line-order enumeration is factorial. The mathematical theorem is uniform over finite inputs; it does not promise useful runtime for large inputs. The browser explicitly caps the input at seven native identifiers.

## Input schemas

Identifiers are distinct nonempty strings. The displayed target remains one of the native identifiers, but it is excluded from its alternative support and deletion sets.

### Finite simple graph

    {
      "type": "graph",
      "vertices": ["0", "1", "2"],
      "edges": [
        {"id": "a", "u": "0", "v": "1"},
        {"id": "b", "u": "1", "v": "2"},
        {"id": "c", "u": "2", "v": "0"}
      ]
    }

Loops and parallel edges are outside this adapter's stated class. Graph vertices remain native endpoint names. The induced assertions are equality of endpoint values.

### Indexed vector family

    {
      "type": "vectors",
      "p": 2,
      "vectors": [
        {"id": "a", "coords": [1, 0]},
        {"id": "b", "coords": [0, 1]},
        {"id": "c", "coords": [1, 1]}
      ]
    }

**p** is a prime integer, or **0** for the rational field in Python. Coordinates are integers or rational strings such as "3/7"; floating-point JSON coordinates are rejected. Denominators in a prime field must be invertible. The browser supports only integer coordinates and primes from 2 through 997. The indexed family permits equal vectors under distinct identifiers, with that identity distinction explicit.

### Finite satisfaction table

    {
      "type": "truth",
      "atoms": ["p", "q", "r"],
      "valuations": [
        [0, 0, 0], [0, 0, 1], [0, 1, 0], [0, 1, 1],
        [1, 0, 0], [1, 0, 1], [1, 1, 1]
      ]
    }

This model has the implication from p and q to r. A row is one permitted valuation, and the column order is exactly the **atoms** order. No desired conclusion is supplied. The generic input supports logical entailment, including explicitly marked vacuous entailments from inconsistent premises. The operational recovery interpretation is proved separately for the graph/vector classes.

## Independent verification

    python3 Q157-independent-checks.py --out Q157-independent-checks.json
    node Q157-check-browser-engine.cjs
    node Q157-check-ui.cjs
    node Q157-cross-check.cjs

The independent Python audit tests every proper subset rather than copying the immediate-deletion test. It also uses determinant/minor rank calculations rather than Gaussian elimination for its rational-span checks.

The JavaScript native checker tests all 63 nonempty simple graphs on four named vertices, 100 deterministic indexed-vector inputs over F2, and the rank-two F11 source. Its native checks use independent connectivity and exhaustive linear combinations.

The DOM-event checker executes the actual HTML scripts with a minimal test DOM. It checks the real pointer handlers, native feedback, changed laws, changed interval budgets, fresh source data, keyboard selection, invalid inputs, and unavailable/trivial statuses. It is a functional interaction check, not a rendered-browser test. A browser executable was unavailable in the execution environment; no browser screenshot verification is claimed. Static PNG figures were visually inspected.

The cross-language check compares every generated requirement and every maximal profile on six fixtures at all three demonstrated interval budgets: 18 exact agreement cases.

## Regenerate the figures

The existing figures can be opened without plotting dependencies. To regenerate them, use Python with Matplotlib:

    python3 make_figures.py

The script imports the exact generator, recomputes the relevant families and profiles, and asserts that every marked selection has the claimed number of intervals. It writes:

- Q157-control.png and Q157-control.svg
- Q157-five-vector.png and Q157-five-vector.svg
- Q157-families.png and Q157-families.svg

## Device and semantic boundaries

The base figure has a fixed line, one selectable token per native identifier, direct native-set decoding, and one contiguous interval per selection. Wider interval budgets are explicit changes. The claims do not exclude copied tokens, a changing layout, command evaluation that selects a computed set, circles, squares, polygons, or a different chosen capability.

Every offered capability promises access to all its minimal certificates. Restricting that quantifier to one chosen certificate changes the problem and can remove a demonstrated conflict. The source and the code do not infer user interests or score the offered activities.
