# Refinement diagrams

Exact, proof-producing diagram generator, renderer, and standalone certificate checker for three mathematical input families: finite Boolean predicate models, rational symmetric quadratic forms, and finite surjections with partial endomaps.

Python **3.10+** (standard library only) is required for generation, rendering, and certificate checking. Node.js is needed only for the JavaScript viewer model regression test inside `test_render.py`.

## Quick start

Run the test suite from the repository root:

```bash
python3 -m unittest discover -s tools/refinement_diagrams -v
```

Generate a diagram and certificate bundle from any input JSON (for example, one of the compact inputs in `examples/`):

```bash
python3 tools/refinement_diagrams/generator.py \
  tools/refinement_diagrams/examples/quadratic_singular.json \
  --out /tmp/refinement-demo
```

This writes `input.json`, `construction.json`, `trace.json`, `observations.json`, `diagram.svg`, `evidence.svg`, and `diagram.html` into `--out`. Open `diagram.html` locally in a browser to inspect interactive source/target transitions and witnesses.

To test rule ablations (disabling one or more of `REFINE`, `ZERO_FACE`, `QUOTIENT`, `EMBED`):

```bash
python3 tools/refinement_diagrams/generator.py \
  tools/refinement_diagrams/examples/quadratic_singular.json \
  --out /tmp/refinement-ablation --disable REFINE
```

## Standalone checker

`checker.py` imports neither `generator.py` nor `render.py`, uses only exact `Fraction` arithmetic, and ignores `answer_labels`, `equations`, and explanatory text. It can run in an isolated Python process containing only `checker.py` and the three JSON files:

```bash
python3 -I tools/refinement_diagrams/checker.py \
  /tmp/refinement-demo/input.json \
  /tmp/refinement-demo/construction.json \
  /tmp/refinement-demo/observations.json
```

Exit status is `0` with `{"valid": true, ...}` on stdout for a verified certificate, `1` for an invalid certificate or malformed input, and `2` for wrong CLI usage.

## Input schemas

Every input is a JSON object with no duplicate keys. Names are unique strings within their sets. Rational numbers must be JSON integers or ASCII strings matching `[+-]?[0-9]+(?:/[0-9]+)?` with a positive integer denominator (write `"-1/2"`, not `"1/-2"`, `"1/+2"`, floats, decimal strings, Booleans, or non-ASCII digits).

### 1. Finite Boolean model (`kind: "finite"`)

```json
{
  "kind": "finite",
  "objects": ["a", "b", "c"],
  "predicates": {"P": [1, 0, 0], "Q": [1, 1, 0]},
  "queries": [
    {"premises": ["P"], "conclusion": "Q"}
  ]
}
```

- `objects` and `queries` must be nonempty.
- Each predicate maps to one `0`/`1` (or `false`/`true`) value per object.
- Each query has distinct declared `premises` (possibly empty) and a declared `conclusion`.

### 2. Rational quadratic form (`kind: "quadratic"`)

```json
{
  "kind": "quadratic",
  "A": [[2, 1, 0], [1, 2, 1], [0, 1, 2]],
  "change": [[1, "1/2", 0], [0, 1, "1/3"], [0, 0, 1]]
}
```

- `A` must be a nonempty square symmetric rational matrix.
- `change` (optional) is an invertible rational matrix of the same order representing `x = C z`.
- Certifies either `x^T A x >= 0` with an exact `L`, `B = L^-1`, diagonal `D`, and kernel basis, or produces an exact rational negative witness `x` with `x^T A x < 0`.

### 3. Projection and partial edits (`kind: "system"`)

```json
{
  "kind": "system",
  "S": ["a", "b", "c", "d"],
  "T": ["u", "v"],
  "pi": ["u", "u", "v", "v"],
  "edits": {"e": {"a": "c", "b": "b"}}
}
```

- `pi` maps each source in `S` (in order) to a target in `T` and must be onto `T`. `S = T = []` is allowed.
- `edits` is a nonempty map of named partial endomaps on `S` (omitted keys are undefined).
- Undefined transitions use a disjoint tagged `disabled` outcome that never collides with a target named `"disabled"`.

## Files

| File | Role |
|---|---|
| `generator.py` | Shared refinement search (`REFINE`, `ZERO_FACE`, `QUOTIENT`, `EMBED`) and subject proposals |
| `checker.py` | Standalone exact certificate and observation verifier |
| `render.py`, `viewer.js` | Family-independent SVG/HTML renderer and interactive state/witness model |
| `VOCABULARY.md` | Complete inventory of authored mathematical rules, visual grammar, and observation boundary |
| `examples/` | Compact sample JSON inputs across all three families |
| `test_*.py` | Behavioral, exhaustive, certificate-mutation, ablation, and viewer-model tests |

## Provenance and hardening notes

The untouched frozen Q54 submission (SHA256 `7defb2f6e92c944a13edf2cbef056ced081d401c2eb973aad559d227783eb5a5`) is archived in [`../../archive/docs/research/responses/incorporated/bundle-60d1fa9/Q54-resolution.zip`](../../archive/docs/research/responses/incorporated/bundle-60d1fa9/Q54-resolution.zip).

This promoted copy keeps the mathematical constructions, scene grammar, and certificate format (`q54-refine-1`) identical while adding three input/trace-validation hardening fixes:

1. **Aligned strict ASCII rational parsing:** Both `generator.py` and `checker.py` enforce `[+-]?[0-9]+(?:/[0-9]+)?\Z` with strictly positive integer denominators, rejecting signed denominators (`1/-2`, `1/+2`) and non-ASCII digits (e.g. `'١/٢'`).
2. **Duplicate JSON key rejection in CLI:** `generator.py` loads input JSON with `object_pairs_hook=_no_duplicate_keys`, matching `checker.py`.
3. **Trace-rule whitelist in checker:** `checker.py` rejects unrecognized trace `rule` names so unvalidated trace nodes cannot slip through or inflate `trace_nodes_checked`.
