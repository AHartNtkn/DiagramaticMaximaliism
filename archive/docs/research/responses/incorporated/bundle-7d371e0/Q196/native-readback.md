# Native checks — reveal after the figure prediction is recorded

The original specifications and the commissioning record are stipulated inputs.
The new Willow observations below are possible future outcomes, not observations
obtained during this work. The exact enumeration is reproduced by `derive.py`
and checked using different algorithms by `checker.py`.

## Staffing prediction for Maple and Pine

Rowan can complete Maple's job and Sable can complete Pine's job. Each is eligible
for its assigned client, each receives one whole job, and no client is assigned
twice. Thus the requested pair has a native witness. Every pair of distinct
clients has a witness by the same assignment argument. Three clients cannot all
receive a whole job from two workers in one window.

## Telemetry prediction under each interpretation

In the field with two elements, the native equations are

\[
L=x_{\mathrm{copper}}+x_{\mathrm{gold}}+x_{\mathrm{iron}},
\qquad R=x_{\mathrm{silver}}+x_{\mathrm{gold}}.
\]

Only Maple's and Pine's channels are active for this request. All other bits
are known zero. Let `m` and `p` abbreviate the values on those two channels for
a fixed installation dictionary.

| Surviving interpretation | Native equations restricted to this request | Native check |
|---|---|---|
| Maple uses silver | `L=p`, `R=m` | For every received pair, the native active message is uniquely recovered. |
| Pine uses silver | `L=m`, `R=p` | For every received pair, the native active message is uniquely recovered. |
| Willow uses silver | `L=m+p`, `R=0` | Distinct messages `(m,p)=(0,0)` and `(1,1)` both give `(L,R)=(0,0)`. |

Each row is true for both literal dictionaries in that interpretation class.
Copper and iron have the same native singleton signature but remain distinct
channel labels. In the first two rows the corresponding decoder is complete
on all four possible messages. In the third, one explicit collision suffices
to refute unique recovery for every message.

The promise is native **channel-bit recoverability when the receiver knows the
active-channel list**. Resolving the admission decision alone does not provide
one client-labelled decoder independent of the unresolved installation. For
example, the two successful rows attach `L` and `R` to Maple and Pine differently.

## Why the dictionary ambiguity has exactly these alternatives

A known one on a sole active native channel gives copper `(1,0)`, silver `(0,1)`,
gold `(1,1)`, iron `(1,0)`. The supplied Birch record is `(1,1)`, so Birch must use
gold. Each client uses one distinct channel. The other three client labels can
be assigned to the other three channels in six ways. The admission decisions
group these into three classes of two according to the client using silver.

Willow alone at known one therefore gives `(0,1)` exactly when Willow uses
silver. This rejects the Maple–Pine telemetry promise. A result `(1,0)` leaves
Maple or Pine using silver; both cases admit that promise. A test of Maple or
Pine has a `(1,0)` branch in which the Maple–Pine decision remains ambiguous.
Birch's known-one outcome is already fixed. Thus Willow is the only permitted
single-client test that settles this particular request in every possible
outcome branch. Neither `(0,0)` nor `(1,1)` for Willow is compatible with the
declared six dictionaries; such a result requires revisiting the premises.

## Direction of transfer and larger requests

Write `C={Birch,Maple,Pine,Willow}`, `N={Maple,Pine,Willow}`, and let `d` be the
client using silver. The native proofs give exactly

\[
\mathcal S=\{Q\subseteq C: |Q|\le2\},\qquad
\mathcal T_d=\{Q\subseteq C: |Q|\le2,\ N\setminus\{d\}\nsubseteq Q\}.
\]

Every singleton channel has a nonzero signature. Two different nonzero
signatures give an injective map from their four messages to four received
pairs; copper and iron have identical signatures and are the only bad pair.
Three channels allow eight messages but only four received pairs, so their
map cannot be injective. This proves the capacity rule printed in the figure.

For every remaining dictionary, `T_d` is a strict subset of `S`. Telemetry
approval implies staffing approval; the pair `N \ {d}` refutes the converse.
The quantifiers are distinct: every dictionary has one failing pair, while no
one named pair fails in every dictionary. The figure preserves that distinction.

## Readback scope

Compare these native checks with the previously saved prediction. Record any
correction, distinguishing the guaranteed admission decision from knowledge of
a client-labelled decoding map. Do not rewrite the original prediction record.
