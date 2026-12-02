# Bundle 689f8fe

Two general-theory resolution packages received at commit `689f8fe` and preserved byte-for-byte in this directory:

| File | SHA-256 | Question | Clean-room verdict | Integrated live engine |
| --- | --- | --- | --- | --- |
| [`Q101-resolution-bundle.zip`](Q101-resolution-bundle.zip) | `39e623ddbc82ff05639dc626587f988ac74c614f2ea0442019c333248014e257` | [Q101](../../addressed/Q101.md) | **ACCEPT** (`35/35` freeze, `16/16` theory, `98/98` + `14/14` custom forgeries rejected, `26/26` isolated `-I`/`-I -O` replays, `13/13` byte-identical, `2/2` blind attempt-1 holdouts) | `tools/engines/multipoint_carrier_discovery/` |
| [`Q102-resolution-package.zip`](Q102-resolution-package.zip) | `66b5e44fc64c9f585bec35ed35f598a6169db10df11bc543304b1d8fdb9e0047` | [Q102](../../addressed/Q102.md) | **ACCEPT WITH CAVEATS** (`112/112` manifest, `26/26` freeze, `112/112` tests `-I`/`-I -O`, `58/58` + `6/6` custom forgeries rejected, `11/11` isolated `-I`/`-I -O` replays, `218/218` blind attempt-1 holdout; caveat: shared-kernel recomputation checker) | `tools/engines/symbolic_auditor/` |

See [Q101 review](../../addressed/Q101.md), [Q102 review](../../addressed/Q102.md), and the [incorporated responses index](../README.md).

Read the mathematical reports in the browser. [Q101 report](Q101-resolution.md) · [Q102 report](Q102-resolution.md)
