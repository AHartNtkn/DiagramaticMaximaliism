# Q127 request 02 — complete resolution and replay

Read `Q127-request-02-resolution.md` for the native specification, discovery algorithm, correctness proofs, obstructions, comparisons, costs, and obligation-by-obligation resolution. The original request is included as `Q127-request-02.md`.

## Run

Use Python 3.10 or newer. The synthesis and verification programs require only the standard library. From this directory:

```bash
python verify.py
python rewrite_audit.py
python -m unittest discover -v
python render.py
```

The first two commands regenerate `verification.json` and `rewrite_verification.json`. The third runs 12 regression tests. The renderer regenerates `figures.svg`; it also regenerates `figures.png` when Inkscape is available. Both figure formats are already included.

## Evidence

- `inputs.json` supplies native rules, equations, and proof records. It supplies no diagram dictionary or inferred merging policy.
- `geometry.py` synthesizes the policy and implements figure validation, equality, readback, and composition.
- `native_oracle.py` independently evaluates native observations. Only synthesis consults it; using a compiled figure does not.
- `verify.py` checks the requested examples, nonliteral policy inference, rejection controls, 2,421 bounded native records under each of four policies, and 9,557 composition cuts per policy.
- `rewrite_audit.py` generates literal native rewrite edges for all 447 records in a separate bounded universe under four policies. The resulting equivalence classes match both the native observer and the figures.
- `manifest.json` records the byte lengths and SHA-256 digests of the supplied files other than the manifest itself.

The finite replay checks the implementation. Theorems 2–4 establish exact policy discovery, the proof/figure correspondence, and composition for arbitrary finite proofs in the declared accepted class. Rejection of a presentation is not a claim that no other geometry can express it.
