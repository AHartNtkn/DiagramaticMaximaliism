# Q182 round 03 — Complete resolution package

## Deliverables

- **Q182-03-resolution.md** — the complete design principle, native applicability theorem, independent brief, proofs, same-specimen scope changes, witness controls, information obstruction and repair, comparisons, costs, and verification.
- **Q182-03-reader.html** — a self-contained reader view. It displays the native scope and complete segment choices without the producer's written proof or universal verdicts. Open it in a browser; it needs no server or external resources.
- **Q182-03-core-figure.svg/png** — a narrow view of the original claim, palette, and complete universal certificate.
- **Q182-03-scope-figure.svg/png** — the exact same labelled specimen under three different native scopes, with all derived length possibilities.
- **Q182-03-witness-figure.svg/png** — a fresh case, changing witnesses, separate versus common witnesses, and a derived modular certificate.

The native operation and its visible observations are identical across the three main scope panels. The class laws change. The first and third scopes have the same entire legal class at thirteen states; the middle scope admits a witness-free operation. The diagram exposes this difference through allowed lengths and exact completion, rather than a verdict caption.

## Reproduce

Run these commands from the unpacked package directory:

```sh
python3 q182_scope_geometry.py --self-test
python3 q182_scope_geometry.py --compile independent-native-only.json --output compiled.json --reader-data reader-data.json
node Q182-03-build-figures.cjs
node Q182-03-reader-checks.cjs
```

The Python program uses only the standard library and specifies Python 3.10 or later. The supplied run used Python 3.12.16 and Node.js 24.22.3. Native checks and reader-controller checks do not require third-party packages.

PNG regeneration additionally uses Sharp; the supplied renderer used Sharp 0.35.5. The exporter tries ordinary module resolution, then the directory named by `CODEX_PRIMARY_RUNTIME_NODE_MODULES`. If Sharp is absent, the exporter still writes complete HTML and SVG files and reports that PNG regeneration was skipped. The finished PNGs are included.

The exporter regenerates its figure data directly from the engine's reader-only JSON. No manual scene merge or installation of a browser driver is required.

## Native input format

An entry supplies `id`, `source`, and `target`. The source supplies integer cardinality `n`, a nonempty list of positive `power_laws`, and optionally an exhaustive label list and a complete native `specimen` table. A specimen is one illustrated member of the class; it does not restrict the universal quantifier to that table.

The target kind `forall_exists` has one `witness` predicate. Return atoms have `kind: returns` and a nonnegative integer `exponent`. Boolean predicates use `and` or `or` with a nonempty `args` list, or `not` with one `arg`. The kind `forall_exists_separately` supplies a nonempty list `witnesses`; those are distinct existential obligations. The supplied independent JSON is a complete executable example of these forms.

The compiler derives the orbit lengths. No length palette, segment geometry, freedom list, witness label, or expected verdict is a source field. It ignores top-level expected-answer annotations, and the independent audit file is not read during synthesis.

## Files

| File | Role |
|---|---|
| Q182-request-03.md | Original request, copied without modification |
| Q182-03-procedure.md | Procedure fixed before the exact independent brief |
| Q182-03-independent-inputs.json | Native brief, unchanged-specimen scope variants, quantifier controls, fresh specimen |
| Q182-03-independent-audit.json | Separate expected results and independently checked examples; not constructor input |
| independent-native-only.json | Flattened native entries with provenance removed |
| q182_scope_geometry.py | Complete compiler, native checker, and exhaustive verification |
| compiled.json | Producer certificates, native class counts, complete cycle types, countermodels and scope comparisons |
| reader-data.json | Native data, palettes, segment lengths and complete residual relationships without universal verdicts |
| checks.json | Native verification results and input/source hashes |
| Q182-03-reader.js | Complete renderer and interactive assembly controls |
| Q182-03-build-figures.cjs | Figure-data assembly and reproducible HTML/SVG/PNG export |
| Q182-03-figure-data.json | Generated reader-only figure input |
| Q182-03-reader-checks.cjs | Native readback, physical geometry and controller checks |
| Q182-03-reader-checks.json | Reader verification results |
| SHA256SUMS.json | Content hashes of every package member except itself |

## Results and scope

The native audit exhausted all 5,914 permutations of sizes zero through seven. It also checked 322,552 point returns, 378,496 common-witness comparisons, 576 class/predicate combinations, and 194 larger profile/predicate constructions. The report proves the unrestricted finite theorem; these finite runs audit the implementation.

The independently specified cases have results proved, refuted, proved, proved, refuted, proved, in their input order. The strong and alternative-law scopes each have 22 cycle types and 386,479,744 labelled operations. The weakened scope has 62 types and 2,123,767,296 labelled operations. Their supplied specimen is identical.

The reader audit verifies native operation reconstruction, every marked witness, all palette entries, all residual transitions, actual SVG unit counts and widths, exact adjacency, and the interactive controls. All PNG figures were visually inspected. No real-browser layout or human comprehension study is claimed.

Executable bounds are cardinality at most 1,000 and predicate depth at most 100. Individual cycle-type records are listed only when there are at most 10,000 types; the exact multiplicity description and counts are retained beyond that record threshold. An unsupported input is not a refuted theorem. The mathematical result covers every finite cardinality within the declared native syntax.

The physical choice is explicit: exact additive population is displayed through scalar length and concatenation. Additivity fixes the length assignment after that choice; it does not establish that no other medium could work. The complete residual arrangement and the allowed lengths are derived from the native input.

## Verify package hashes

```sh
python3 - <<'PY'
import hashlib
import json
from pathlib import Path

root = Path('.')
manifest = json.loads((root / 'SHA256SUMS.json').read_text())
for name, expected in manifest['files'].items():
    actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit('Hash mismatch: ' + name)
print('All package hashes match.')
PY
```
