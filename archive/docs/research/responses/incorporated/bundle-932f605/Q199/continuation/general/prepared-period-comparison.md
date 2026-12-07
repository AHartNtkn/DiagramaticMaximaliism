# A stronger native proof, using the same frozen graphical method

This separate application comparison was added after the public method was frozen. It does not alter the native compiler, theorem, public entry, original example or the method supplied for prospective handoffs.

## Native derivation

For the same source bit `a`, initial pair `(a,1-a)` and XOR recurrence,

`x(2)=a XOR (1-a)=1`,

`x(3)=(1-a) XOR 1=a`,

`x(4)=1 XOR a=1-a`.

The pair at positions three and four equals the initial pair. Determinism of the native recurrence then proves, by induction, `x(n+3)=x(n)` for every `n`. The native sequence is therefore the periodic repetition of `(a,1-a,1)`.

This is ordinary native mathematics. It supplies a stronger computational proof without supplying a different graphical relation. Its computational consequence is to retain the initial source choice `a` and update a residue in `{0,1,2}` on each pulse. When the pulse sequence ends and the selector arrives, emit the indicated literal entry of that native period.

The prepared controller has two disjoint families of ongoing states, indexed by `a`. Every ongoing transition preserves that index. It therefore retains the same initial source selection through all later questions. The residue is also encoded in the actual current controller-state identity, which is visibly tracked by the same state disk as before. These are actual distinguishable states; neither `a` nor the residue is an invisible free register. The one tape bit is unused. The original four-bit allowance is more than sufficient.

At the explicit session stop, the shared halt state need not retain `a`, because the original service promises no later question after termination. Retention after termination would be an additional native use; the original four-tape-bit procedure happens to retain the pair, but that extra capability is not part of this comparison.

## Exact equal-permission comparison

Both procedures receive the source bit once, then the identical later query framing and exact same bit stream. Both return the same sequence of native answers and obey the same rule that source law and selected witness do not change during the session.

For each query the prepared controller executes one query-begin input, `n+1` pulse/terminator inputs, one selector input and one literal output. Initial source input costs one; final stop input and halt cost two. Hence

`t_prepared = 3 + sum_i(n_i+4)`.

No work arithmetic is hidden: the residue update is a specified successor between three actually printed control states. The source-dependent native reply is a literal output at the appropriate source/residue/selector state. The current-state identity is fully charged by the controller size and graphical routing.

| Quantity | Direct recurrence proof | Prepared period-three proof |
|---|---:|---:|
| Scalar transitions | `7+sum(22+7n+2j)` | `3+sum(n+4)` |
| Actual source observations | 1 | 1 |
| Later query bits | `1+sum(n+3)` | `1+sum(n+3)` |
| Output bits | One per query | One per query |
| Controller states | 62 | 20 |
| Allocated tape bits | 4 | 1 unused |
| Ruled worksheet cells with the delivered legends | 44,505 | 8,536 |
| Sufficient glyph work | `32*44505*(t+1)` | `32*8536*(t+1)` |

The same native primitive costs, native teaching, source effect costs and query normalization/readback terms must be added to both columns. The same fixed renderer and raster-location rule determine both glyph-work bounds. The prepared alternative also pays for obtaining, checking and elaborating the period-three lemma; that proof is not supplied at zero preparation cost. No human speed comparison follows from these machine counts.

For the disclosed sample `(7,0),(2,1),(0,0),(12,1)` with source bit one, both return `0,1,1,0`. The direct procedure uses 246 scalar transitions; the prepared procedure uses 40. The prepared printed-instruction replay charges 703,046 modeled glyph actions for the four-query session, under its conservative transition bound. This is a formal replay measurement, not a human observation.

The comparison demonstrates why failure of a conservative resource bound is not a native impossibility theorem. Better native mathematics yields a smaller computation and a smaller figure through exactly the same graphical construction. It also demonstrates why one should retain a strong prepared native alternative rather than infer benefit from merely having produced a correct diagram.

## Executable evidence

`prepared_period_alternative.py` constructs the complete 20-state controller and calls the frozen compiler module's existing validation, rendering and readers. The direct native recurrence and period procedure are compared on the same 266 sessions and 434 later replies. Every prepared successor is replayed through the printed geometry; the 34 routes have maximum route-only charge 290. The changed-law check confirms that the XOR answer at source zero, index three is zero while the changed OR-law answer is one. Neither controller claims automatic law-change detection.

The read-only command is:

```bash
python prepared_period_alternative.py
```

Regeneration, which writes only the explicitly selected directory, is:

```bash
python prepared_period_alternative.py --write .
```

The output files are `prepared-period-controller.json`, `prepared-period-worksheet.svg` and `prepared-period-comparison.json`. The public method and its hashes in `method-freeze.json` remain unchanged.

This is a constructive native optimization with a native proof. It is not a new compiler family, a successful search through a catalogue of graphical forms, or evidence of universal optimality. Fair certified design search remains a separately priced inherited option when its certificate checker and search schedule are available; no unperformed search is reported here as a measured competitor.
