# Q187 — Complete resolution and reproducible evidence

## Reading order

1. Open **Q187-reader.html**. It embeds all five SVG figures and keeps the native answers hidden until each answer panel is opened. It has no remote dependencies.
2. Read **Q187-resolution.md** for the constructive theorem, all proofs, the native-to-mark translations, repairs and contrasts, physical bounds, comparisons and exact scope.
3. Use **designer-guide.md** to apply the method to a new native brief without a worked answer. It is the final complete mathematical handoff.
4. Read **cold-audit.md** for the separate agent's post-freeze application to increments 12, 20 and 34. **handoff.md** is the original frozen text that agent received. Its SHA-256 is `c3995a529610f1506932fd2d832edd9f318581a729eb4a7487968409a979e373`.

The original request is included as **Q187-request-01.md**. The mathematical construction is deliberately partial, on an advance union of native classes that requires different spatial meanings. It is not a universal theory or a claim of superior human performance.

## Implemented scope

**derive_arithmetic.py** derives and verifies witnesses or obstructions for finite rational move vectors in a positive ambient dimension, with coefficients in `Z`, `Q`, or `Q_nonnegative`. It also handles `N` for a nonempty list of positive integer scalar increments. Its inputs are only move vectors, a start, a target, and a coefficient law. Empty move lists are accepted for the first three laws. A rational start or target is accepted; the forward integer branch checks the displacement's integrality explicitly.

**derive_circle.py** accepts the four polynomial entries of a 2-by-2 matrix. It recognizes symmetry, zero trace and square equal to the identity on the unit circle, then derives the signed eigenvector continuation and its endpoint permutation for every matrix in that polynomial subclass.

The broader compact semialgebraic finite-choice theorem is an exact mathematical construction using the named real-algebraic library operations. It is specified in the report and guide. The circle program is not a general semialgebraic solver. **build_figures.py** provides the drawing primitives and composes the delivered examples; it is not presented as an automatic renderer for every in-scope theorem input.

## Reproduce the evidence

The run recorded in **verification.json** used Python 3.12.16, SymPy 1.14.0, NumPy 2.3.5, Matplotlib 3.10.8 and Pillow 13.0.0. The exact package pins are in **requirements.txt**. With Python 3.12 and these packages available, run from this directory:

```bash
python3 build_figures.py
python3 verify_delivery.py
```

The first command regenerates the four main plates, their exact inputs and certificates, exported reader data, and the self-contained five-plate reader packet. The independent agent's SVG is preserved as delivered. The second command regenerates the cold-case inputs and certificates, extracts and runs the independent audit's complete verification program, and writes the verification and cost ledgers. An assertion or certificate failure causes a nonzero exit. No network is used by either command.

To install the pinned dependencies in a fresh Python 3.12 environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_figures.py
.venv/bin/python verify_delivery.py
```

Recorded result:

```json
{
  "status": "passed",
  "arithmetic_checks": 3417,
  "circle_degrees": 19,
  "native_fixture_certificates": 18,
  "formal_reader_cases": 8,
  "evidence": "verification.json"
}
```

The arithmetic suite includes exact gcd and determinant comparisons, dependent spans, known primal and dual cone instances, bounded exhaustive integer dynamic programming, rational inequality cases, input rejection and four rejected certificate mutations. The circle suite also checks a nontrivial constant phase and rejects an invalid family. The formal reader receives relation data without native verdicts. Its outputs are compared with exact native equations and certificates, and altered continuation/threshold data are tested.

These checks establish program behavior and exact identities on the stated cases. They do not measure a human reader's comprehension, speed or visual acuity. The 3,417 figure is a count of deterministic checks, including bounded target comparisons; it is not a count of independent design applications.

## Apply the arithmetic program

```bash
python3 derive_arithmetic.py inputs/probe_integer.json probe-integer-result.json
python3 derive_arithmetic.py inputs/cold_N_62.json cold-forward-result.json
python3 derive_arithmetic.py --self-test
```

The input has exactly four fields. An actual delivered example is:

```json
{
  "increments": [[2, 1], [1, 2]],
  "start": [0, 0],
  "target": [1, 0],
  "coefficients": "Q_nonnegative"
}
```

Use JSON integers or exact rational strings such as `"2/3"`. Floats, Boolean coefficients, duplicate JSON keys, nonfinite constants and extra fields are rejected. The result gives its construction, exact certificate, mark dictionary, structural bounds and instrumented counters. `verify_certificate(native, result)` checks the conclusion and native identities without repeating the search algorithm. It checks mathematical fields, not the prose legend or the accuracy of reported timing/counters. Smith elementary-operation counts are uninstrumented and explicitly recorded as such.

## Apply the polynomial matrix program

```bash
python3 derive_circle.py inputs/circle_first.json circle-result.json
python3 derive_circle.py --selftest
```

Each matrix entry is a list of terms `[coefficient, x_exponent, y_exponent]`. Exponents are nonnegative integers. An empty term list is zero. The polynomial `x^2-y^2`, for example, is `[[1,2,0],[-1,0,2]]`. Input files give only the native matrix, not a graph, degree, phase or endpoint permutation. The program computes those quantities exactly.

## Files and evidence boundaries

| Files | Role |
|---|---|
| `inputs/`, `certificates/` | Eighteen native inputs and their derived exact evidence |
| `reader-data.json` | Eight formal reading cases, with no native verdict fields |
| `verification.json` | Exact checks, independent-program output, reader results and limitations |
| `case-costs.json` | Algorithm counters, structural bounds and numeric-label lengths for each implemented case |
| `figures/metrics.json` | Raster dimensions and conservative bounds for meaningful positions |
| `figures/*.svg`, `figures/*.png` | Main plates and the raster preview of the independent figure |
| `cold-audit.svg` | The independent agent's original A4 figure |
| `verify_cold.py` | The complete program extracted verbatim from the independent audit |
| `manifest.sha256` | SHA-256 hashes of the delivered files, except the manifest itself |

The independent figure's PNG preview was produced with Inkscape from the supplied SVG. Its recreation is optional; the reader embeds the original SVG. All mathematical calculations use exact rational or algebraic expressions. Floating point is used only for rendering. Exported SVG/PNG metadata may change on regeneration, so a rebuilt image need not have the original file hash even when the mathematical data and drawing agree.

After unpacking, verify the original delivered bytes with:

```bash
sha256sum -c manifest.sha256
```

The full ZIP includes the report, guide, original request, frozen handoff, independent application, complete programs, figures, input fixtures, exact certificates and verification results. There are no implementation placeholders or unfinished claimed cases.
