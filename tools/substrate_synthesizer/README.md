# Uniform multi-substrate synthesizer (Q55 round 01)

This directory promotes the stdlib-only executable synthesizer and isolated checker from the [Q55 round-01 resolution](../../archive/docs/research/addressed/Q55.md) for routine use. The complete untouched frozen archive, full resolution report, and pre-rendered offline 25-diagram gallery remain preserved in [bundle-a91129d](../../archive/docs/research/responses/incorporated/bundle-a91129d/README.md).

## What it does

Given **one** tag-free declarative JSON specification (`sorts`, `relations`, `operations`, `tasks`; see [SCHEMA.md](SCHEMA.md)) with at most 8 elements per sort and at most 250,000 candidate sort/element renumberings:

1. **Canonicalizes** the structure over all within-sort and equal-size-sort permutations, guaranteeing identifier-blind structural routing.
2. **Discovers** strong congruences and certified binary direct products of homogeneous operation reducts, formal concept lattices / specialization preorders / finite topologies of binary incidences, and exact Djoković partial-cube cuts (or tie / tie-free distance-mismatch obstructions) on symmetric irreflexive binary relations.
3. **Synthesizes** competing certified visual substrates across nine authored scene grammars (`operation_table`, `product_grid`, `quotient_fibres`, `incidence_matrix`, `bipartite`, `concept_hasse`, `node_link`, `cut_panel`, `distance_panel`) and computes exact 8-coordinate Pareto comparisons (`CONTRACT.md`, `vocabulary.json`).
4. **Verifies independently** via `checker.py` (zero sibling imports) under `python3 -I`.

## Quick start

Run from this directory (`tools/substrate_synthesizer/`) using Python 3.10+ (standard library only):

```sh
python3 synth.py inputs/z6.json /tmp/q55-z6
python3 -I checker.py inputs/z6.json /tmp/q55-z6/certificate.json observations.json
python3 -m unittest discover -v
```

To run the full 10-input reproduction (including `freeze.json` hash verification, relabelling invariance, single-incidence sensitivity, mutation rejections, and the blind `S3` transfer oracle check):

```sh
python3 reproduce.py
python3 verify_transfer.py
```

All 15 frozen files listed in `freeze.json` remain byte-identical to the frozen Q55 round-01 package (`freeze.json` SHA-256 `1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba`).

[SCHEMA.md](SCHEMA.md) · [CONTRACT.md](CONTRACT.md) · [All tools](../README.md) · [Q55 review and Round-02 delta](../../archive/docs/research/addressed/Q55.md)
