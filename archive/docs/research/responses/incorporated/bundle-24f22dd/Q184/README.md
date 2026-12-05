# Q184-request-02: completed mathematical design handoff

## Reading order

1. **[Q184-02-reader.html](Q184-02-reader.html)** gives six complete figures, their legends and tasks. Selected native answers are collapsed at the end. It works offline and embeds the exact sealed SVGs.
2. **[Q184-02-resolution.md](Q184-02-resolution.md)** is the primary resolution: frozen procedure, two independently supplied subjects, source-to-question derivations, proofs, figures, native outcomes, fair comparisons, completed alternatives and request closure.
3. **[designer/METHOD-CORRECTIONS.md](designer/METHOD-CORRECTIONS.md)** records the stale-preview repair, corrected symbolic-program dependency, constructive staged-route status and aggregate evaluation-budget overrun.
4. The original request remains unchanged in **[REQUEST.md](REQUEST.md)**. The original sealed designer proposal is retained as evidence and must be read with the correction addendum.

## Reproduce

Python's standard library is sufficient. The entry point checks the delivered hashes and performs work in a temporary copy, preserving the delivered files.

```bash
python reproduce.py
```

A full replay uses 4,293 additional top-level native calls and repeats the native surveys, constructions, figure generation, independent native checks, repaired symbolic calculation and graphical reader.

```bash
python reproduce.py --check-methods-only
```

This checks the repaired symbolic and graphical methods against fixed native certificates without new native evaluations.

```bash
python reproduce.py --verify-only
```

This verifies all package hashes without performing the mathematical replay. Optional `python reproduce.py --render` also exports PNGs when Inkscape is installed. Exact SVGs and corrected PNGs are already included.

## Evidence map

| Directory or file | Purpose |
|---|---|
| `DESIGN-PROTOCOL.md`, `evidence/protocol-freeze.json` | Procedure fixed before source selection |
| `sources/A`, `sources/B` | Original public native laws, tables and evaluators |
| `sealed-author` | Original private author notes/checks, revealed only after the designer's mathematical seal |
| `designer/WORKING-LOG.md`, `designer/probes` | Ordered native survey and actual design decisions |
| `designer/PROPOSAL.md`, `designer/ANSWERS.md` | Sealed derivations, proofs and selected native answers |
| `designer/figures`, `designer/rendered` | Six exact SVGs and six corrected PNG previews |
| `designer/drafts`, `designer/revisions` | Unsuccessful or superseded versions, explicitly retained |
| `designer/independent` | Separate native implementation and exact certificates |
| `designer/symbolic_comparator.py` | Symbolic preparation from only the two literal probe files |
| `designer/read_and_compare.py` | Reader of actual SVG marks and comparison with independent outputs |
| `designer/*SEAL.json` | Original artifact, mathematical, corrected-preview and final designer manifests |
| `independent` | Additional source-only A audit and direct B equation audit |
| `reader-trial` | Unchanged first reading, separately recorded corrected reading and native comparison |
| `review` | Precommitted comparison, author reveal and final independent design audit |
| `PACKAGE-MANIFEST.json` | SHA-256 of every delivered file except the manifest itself |

## Scope and accounting

This is a complete worked designer-led handoff. The mathematical questions and graphical readings are outputs of a recorded application, not inputs provided by a subject-specific task catalog. The designer's prior knowledge and inventive choices are explicit. The executable reconstruction does not claim to automate those inventions. The reader audit is a software-agent audit, not a human study.

The recorded aggregate is 103,415 top-level native calls, plus 871 separately recorded cached native-table queries. It exceeds the frozen 100,000-call aggregate ceiling. That protocol deviation is disclosed; no global-budget success is claimed. Mathematical proof and native/graphical agreement are separately established. The first stale PNG reading and original comparator dependency are preserved with their completed corrections.
