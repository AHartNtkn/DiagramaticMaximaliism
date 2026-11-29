# Responses from commit 0771a40

| Request | Submitted material | Review |
| --- | --- | --- |
| [Q02-request-05](../../../archive/Q02-request-05.md) | [Response](Q02R5.md), [full proof](Q02_request05_resolved.md), [decision procedure](uniform_decision.py), [12 certificates, gzip](uniform_decision_results.json.gz) | [Decision](../../../addressed/Q02.md) |
| [Q06-request-03](../../../archive/Q06-request-03.md) | [Port-graph construction](Q06R3.md) | [Decision](../../../addressed/Q06.md) |

## Replay the Q02 certificates

From this directory run the following with Python 3 and gzip. The program reads plain JSON. The decompressed file is 72,599,241 bytes with SHA-256 digest `d5d1ac39a62706c94b6e766975be612487d673ea2c660c0eb9406e167a29f408`.

```sh
gzip -dc uniform_decision_results.json.gz > uniform_decision_results.json
python3 -IB uniform_decision.py --verify uniform_decision_results.json
python3 -IB uniform_decision.py --self-test
```

The later [full Q06 round-03 manuscript](Q06-request-03.md), including the checking kernel in Appendix A, is archived alongside the original response. [Submission at intake](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/98a5c85/docs/research/responses/pending/Q06-request-03.md) · [Reviewed decision](../../../addressed/Q06.md#request-03--finite-port-graph-presentation-at-arbitrary-product-depth)
