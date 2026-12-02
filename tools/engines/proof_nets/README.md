# Check proof nets, shared reductions, and rewrite diagrams

Supply a bundle of unit-free multiplicative linear-logic proof structures, typed sharing graphs, or word/path and ordered-tree rewrite systems. For a proof structure the checker reconstructs the formula links and tests the Danos–Regnier switchings. For a sharing graph it checks each reduction and can compare graphs by their unfolding, normal form, or graph isomorphism.

The example includes a proof structure with a cycle, two sharing graphs with the same unfolding but different sharing, and rewrite systems with joining and nonjoining peaks. The output records concrete switching or rewrite witnesses, so an invalid net can be inspected at the offending edges.

From the repository root, run

```sh
engine=tools/engines/proof_nets
python3 "$engine/engine.py" --input "$engine/examples/inputs.json" --output /tmp/net-evidence.json
python3 "$engine/checker.py" /tmp/net-evidence.json
```

The confluence check for terminating splice rules uses the supported word/path and ordered-tree fragments. For general double-pushout graph rewriting, a context can distinguish vertices identified by an isomorphism of two bare reducts. Joinability of ordinary critical pairs then gives insufficient evidence of confluence.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q65.md)
