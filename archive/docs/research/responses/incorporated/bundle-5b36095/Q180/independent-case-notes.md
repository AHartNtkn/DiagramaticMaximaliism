# Independently specified transfer instance

This instance was authored by a separate agent after the parent chose an
action-based audit. It is a synthetic transfer check, not statistical validation
or a claim that the author did not know how the geometry might affect selection.
The builder supplies no target set, visual relation, warning site, proposed
inference, or detector. Its matrix checks concern native semantics only.

## Native subject and task

There are five distinct column indices, in order `p,q,r,s,t`. The public native
matrix is over the field GF(2):

```
1 0 0 0 1
0 1 0 0 0
0 0 1 0 1
0 0 0 1 1
```

The fixed task is to select the support of the unique nonzero null vector. The
four equations give `p=t`, `q=0`, `r=t`, `s=t`. The two null vectors are therefore
`00000` and `10111`; the required identity set is `{p,r,s,t}`. The first four
columns are the four basis vectors, so rank is exactly four.

In the source-change control the second row's final entry changes from 0 to 1.
The equations become `p=q=r=s=t`, and the unique nonzero null vector is `11111`.
The sampled raster and identity registration are exactly unchanged. This is an
explicit change of the mathematical subject under the same selection task.

## Raw depiction and lawful redraw

The raster is 32 by 24 pixels, with origin at the upper left. Each identity is
registered to the four-neighbour painted region reached from its anchor. The
builder renders a two-by-two square beginning at each anchor. No two squares
touch. The anchors are public registration data for native identities; they are
not a list of relations or problematic sites.

| Index | Original anchor | Repaired anchor |
|---|---:|---:|
| p | (2,3) | (2,3) |
| q | (14,11) | (30,11) |
| r | (26,5) | (26,5) |
| s | (5,20) | (5,20) |
| t | (24,18) | (24,18) |

Only `q` moves in the candidate redraw. The native matrix and all five identities
are preserved. The parent analyzer is responsible for deriving the permitted
rectangle effects, exact task costs, and any explanation of their difference.

The contract can additionally ask for the pair `{p,q}`. Under that enlarged
task family the same redraw need not dominate the original; the analyzer should
check both task costs before making a design ranking. This auxiliary request is
not silently included in the main single-matrix task.

## Reproduction

Run `python3 independent_case.py` in this directory. The builder writes
`inputs/holdout-original.json`, `inputs/holdout-repair.json`, and
`inputs/holdout-source-changed.json`, while checking the native rank and null
vectors by complete enumeration. It does not call or duplicate the audit engine.
