# Preserve a reading across a destructive inspection

You get one specimen. Before a compulsory opening a sensor may flash one bit at a time. Opening returns some original information and permanently disables the sensors. The compiler derives which bits to accumulate before opening and how a later reader recovers the requested original facts from just the record and release. A failed design returns two original specimens with identical available evidence and different answers.

From the repository root run

```sh
python3 tools/dm.py run destructive_inspections examples/branches.json /tmp/inspection.json --specimen 11001 --html /tmp/inspection.html
python3 tools/dm.py check destructive_inspections examples/branches.json /tmp/inspection.json
```

The example has hidden bits at named vertices. An allowed edge test flashes the parity of its endpoints. Opening reveals vertex A and consumes the other bits. To read the original E, the reader probes AB, BD and DE, folding their flashes into one cell. On the given specimen those flashes are 0, 1 and 1. The frozen cell contains 0, so E equals the revealed A, namely 1. An unavailable edge to E leaves a pair of indistinguishable initial specimens. If only A matters, the release suffices by itself. The HTML traces what the reader retained after each native action. Its explanatory history is extra material for reviewing a run; the decoder receives the frozen record and release alone.

**Native inputs.** Supply either a graph with `vertices`, indexed `root`, `targets`, and named positively priced `edges`, or a binary circuit. [Graph example](examples/branches.json) · [Circuit example](examples/circuit.json)

The circuit has `n` independent initial bits and topologically ordered `gates` of type `input`, `zero`, `copy` or `xor`. Only the gates named in `probes` may be read. Integer bit masks in `release_rows` and `target_rows` specify the fixed release B and the desired linear target T. Bit i in a mask selects coordinate i. The optional `--specimen` string runs the protocol on concrete bits in coordinate order. Omit it to derive a protocol or obstruction for every specimen.

**What is optimal.** If every target row is in the span of the legal sensors and release rows, the minimum retained bits are rank(B,T) − rank(B). This applies even to nonlinear frozen encodings. The growing theorem assumes one prescribed release. Several tasks announced after the release can share a sufficient frozen record by stacking their target rows. For a graph the native costs determine a minimum-weight terminal connection; general partial-terminal search can enumerate edge subsets. On arbitrary circuits the compiler guarantees minimum retention and reports the actual acquisition schedule. Acquisition costs can differ among minimum-retention implementations. [Proofs, adaptive controls and checks](../../../archive/docs/research/addressed/Q163.md)
