# Independent audit of the matrix transfer device

**Disposition:** the two concrete pointer defects found in review are corrected.
The prior reproductions now preserve the committed matrix, and the original
pointer can still complete its own gesture. No unresolved defect remains within
the reviewed scope.

The reviewer implemented the separate spanning-tree figure, not this matrix
device. The matrix author made the corrections; the reviewer did not patch the
matrix implementation or its checkers.

## Corrected defects and observed results

| Defect | Exact reproduction | Corrected behavior |
|---|---|---|
| Release coordinates were ignored | Restricted mode; pointerdown at `(218,104)`, then pointerup at forbidden `(422,104)` without an intervening pointermove | The release is checked, refused, and the committed matrix remains `[[1,0],[0,2]]`. |
| Another pointer could commit the active gesture | Full mode; pointerdown ID 1 at `(150,240)`, pointermove ID 2 at `(422,104)`, pointerup ID 2 at `(422,104)` | ID 2 is ignored; the committed matrix remains `[[1,0],[0,2]]`. Releasing the original ID 1 at `(218,104)` then commits `[[6/5,2/5],[2/5,9/5]]`. |

The current handler stores an active pointer ID. A second pointerdown and
nonowner move, up, and cancel events are ignored. The existing regression suite
also exercises those interleavings.

## Verification rerun

Run from this directory:

```sh
node transfer-dom-verify.js
python transfer-verify.py
```

Both commands passed during the final review. Results include:

- All 480 actual HTML-decoded native matrices independently checked; 241 satisfy
  the additional inequality.
- Both requested branches at off-diagonal entry `2/5` remain operable.
- All 721 full-circle and restricted own-point hit checks pass.
- Target changes preserve the committed matrix; impossible targets, finite
  resolution limitations and malformed targets are distinguished.
- Polynomial identities and 30 exact path samples pass.
- Five corrupt export records are rejected by the strengthened metadata check.

The decoder and continuous-path formulas were also reviewed algebraically.
Every path parameter remains in `[-1,1]`; the two formulas agree at their top
seam; restricted paths remain on the left semicircle. Matrix equality is
entrywise in the fixed ordered basis.

## Evidence limits

The event checks execute the actual HTML script with an explicit DOM test
double. They do not establish browser layout, physical pointing performance, or
human usability. Browser execution was unavailable in this environment.

The counts 230,400 and 58,081 describe endpoint pairs covered by the proved path
construction, not that many separately executed JavaScript certificates. The
current outputs use this corrected terminology. The documented snap convention
now states its `10^-14` squared-distance tolerance and deterministic tie order.
Export validation now checks canonical sample IDs, decoded matrix and
observables, and the declared path's endpoints, rule, seam and resolution.

## Reviewed revisions

| File | SHA-256 |
|---|---|
| `transfer.html` | `5345b8932027cb24940e3612fd31c0e146f414a8e6079ca1f8feb29efd529f64` |
| `transfer-dom-verify.js` | `aea85405c40bd025966e4b55d825e6529977fb242f8d0e910012f58d9e95b74e` |
| `transfer-verify.py` | `716f45277ea7ae2bd15a319ccf30812d2f80af385742da77fa1adcda57c7d828` |
