# Store enough evidence to construct a fresh proof

A display that predicts a conclusion may hide the evidence that establishes it. Given a supported native proof policy, the compiler tests which requests a reader can already prove using the permitted constructors. When it finds an uncovered request, it obtains a checked native witness and adds a mark for that witness. A coverage certificate licenses use of the resulting marks on every admitted request.

From the repository root run

```sh
python3 tools/dm.py run proof_interfaces build examples/rows.json /tmp/row-proof.json --reader /tmp/row-marks.json --html /tmp/row-marks.html
python3 tools/dm.py check proof_interfaces examples/rows.json /tmp/row-proof.json
python3 tools/dm.py run proof_interfaces read /tmp/row-marks.json examples/rows-query.json /tmp/row-reason.json
python3 tools/dm.py run proof_interfaces audit examples/rows.json /tmp/row-reason.json
```

The source lists four rational equations, including a redundant premise. The HTML shows the two coefficient records the compiler chose and the operations that may combine them. Reading the new query uses only the exported marks. The resulting proof multiplies original rows `u` and `v` by 3/2 and −2/3 to recover the requested vector. The audit checks that arithmetic against the original rows. Scaling all the original equations can preserve every available row-space reading while invalidating the displayed coefficients.

Change both example filenames to `trees.json` and `trees-query.json` for path evidence, or `tolerance.json` and `tolerance-query.json` for a positive rational linear slope and an unfamiliar tolerance. In the latter case a single scale witness and positive rescaling suffice for every rational tolerance. A supported request can need no new mark when the original display already carries the required evidence. A request outside the certified scope may receive a native refutation; inspect the audit's status and counterexample.

The source policy specifies accepted proof values, typed constructors and their native implementations. An implementation of request closure must find a gap or certify coverage, with an effective bound on strict rank increases. The compiler derives the requests and evidence slots relative to that structure. It does not guarantee minimum storage over all possible proof languages. The material needed to translate a fresh subject into this contract is part of the design cost. [Derivation and scope](../../../archive/docs/research/addressed/Q164-round-02.md)
