# Target authorship and translation record

## Separation from the method author

The target author received this method freeze declaration before selecting
the committed challenge:

- Method commitment: `e6d60a4d221ef7c0036a6bb91727a585a6682320fe705e4b58520a36d5e77a2c`.
- Method freeze time: `2026-12-05T15:09:29.966671+00:00`.

After that declaration the target author read only the authorized files
`interface.md` and `native.py` from the method directory. The target author
did not read the geometric engine, visual interpreter, source packet,
controls, protocol implementation, or method outputs, and did not run a
design or evaluation procedure.

One native challenge and one one-constant variant were authored and
committed. No alternative native packet was tested against the method. The
case was selected for a native reason: simultaneous affine equations can
have consistent proper subfamilies and an inconsistent full system. The
four-variable instance strengthens the requested pairwise diagnostic to
consistency of every proper subfamily. This choice was made without seeing
a result produced by the method.

## Supplied mathematical expertise

The author used elementary affine algebra over the two-element field to
specify four equations and to choose the change of one constant. The author
knew how to add the equations to prove inconsistency, and how to construct
assignments for the proper subfamilies. That native expertise is supplied;
no claim is made that the method discovered the mathematical subject or
invented the challenge.

## Input translation

The public input has four binary variable domains and four prefix formulas.
Each formula was transcribed by replacing field addition with integer
addition followed by reduction modulo two. The packet author selected no
truth table, correspondence, visible mark, coordinate, arrangement,
depiction class, or native-to-geometric adapter. The changed packet alters
one equation's right-hand side; its title also identifies it as the changed
instance. Native IDs and all other mathematical data remain the same.

The runtime designer receives only `primary.json`, `changed.json`, and
`brief.md`. The private proofs, checker, and checker output are for
independent verification after a design has been produced.

## Precommitment checks

The only executable precommitment check is native-only:

```
python3 target/private/check_native.py --out target/private/native_checks.json
```

The checker imports only standard-library modules. It does not import
`native.py` or any other method code. It checks exact packet transcription,
all sixteen assignments per packet, all fifteen nonempty queries per
packet, and the native proofs' explicit witnesses. Its full result is
hashed with the other files in `target/commitment.json` before release of
the public packet to the method author. The commitment records its own
UTC timestamp and the hashes of the two authorized interface files.
