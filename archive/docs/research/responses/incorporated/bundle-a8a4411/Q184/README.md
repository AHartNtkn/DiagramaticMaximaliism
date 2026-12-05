# Q184-03 completed investigation

## Read or use the work

1. Open **Q184-03-reader.html** to inspect both original initial sheets before revealing the historical questions and tests. Every figure is embedded; the page works offline.
2. Read **Q184-03-resolution.md** for the integrated method, complete proofs, comparisons, accounting and closure table.
3. Open **Q184-03-workbench.html** to conduct a separate exploration. It starts with the same 24 literal records for each source. It supports consistent identifier reordering, copying and rearranging native record cards, working notes, prediction-before-query and JSON export. The complete native tables are embedded for its offline evaluator, so viewing the page source reveals them.

The two HTML pages are post-trial deliverables. The original instrument states and predictions remain in `designer-a/` and `designer-b/`. The reader page distinguishes the historical states from later corrections and control illustrations.

## Reproduce from an extracted archive

From the parent of `q184v3`, use an empty output directory:

```sh
python3 q184v3/reproduce.py --output-dir /tmp/q184-03-check
```

The full replay requires Python 3.10 or newer, Node.js and Inkscape on PATH. It checks package hashes before making a separate working copy, verifies all mathematical and chronological claims, rebuilds 15 SVG/PNG figure pairs and both standalone HTML pages, and leaves the supplied package and native ledgers unchanged. No source evaluator request is made. Its report and per-stage logs are written to the requested output directory. If no output directory is supplied, it creates a new temporary directory and prints its location.

For a Python-only integrity check:

```sh
python3 q184v3/reproduce.py --hashes-only
```

For direct native calculations using A's derived action cards:

```sh
python3 q184v3/designer-a/calculator.py compose a06 a07
python3 q184v3/designer-a/calculator.py inverse a07
```

These return `a03` and `a10`, respectively, with their decoding traces.

## Evidence map

| Path | Content |
|---|---|
| `REQUEST.md` | Exact request answered |
| `METHOD.md` | Method frozen before source selection |
| `sources/` | Public schemas, commitments and literal query interface |
| `custodian/private/` | Exact native tables, source generator, original selection notes and construction counters; released after the recorded gates |
| `custodian/ledgers/` | Every original evaluator request and response |
| `designer-a/` | Original figures, complete continuations, frozen predictions, faithful-action construction, calculator, resource control and replay programs |
| `designer-b/` | Original and corrected figures, complete continuations, frozen predictions, failed quotient, resource control and replay programs |
| `reader/` | Unchanged independent first readings of the two original sheets |
| `symbolic/` | Strong independent symbolic investigations with the same initial information and individual budgets |
| `evidence/` | Method freeze, release records and coordinator-assistance disclosure |
| `review/` | Independent audit, exact checks, provenance repair records and artifact checks |
| `PACKAGE-MANIFEST.json` | Length and SHA-256 for every other packaged file |

## Scope that must accompany the results

B supplies the structural ambiguity and failed prediction: two full lawful tables fit all 56 pretest cells but disagree on the proposed quotient. A's first prediction is a local native-label guess. Both inverse failure on A's classes and faithfulness of its action can already be deduced from its initial 24 cells; later acquisition determines the exact labelled action cards. The audit supplies this retrospective strengthening.

The sources were familiar, hand-selected finite algebras, not a random sample. Native access during discovery was deliberately partial. Independent readers proposed the initial completion questions, not the later main constructions. Both resource restorations are charged repeats in retrospective evidence-removal controls. The symbolic routes used fewer native requests. No human-performance, psychological-necessity, autonomous-invention or efficiency claim is made.

## Preserved artifact versions

B's first second-sheet coverage error remains in `second.svg` and `second.png`. The original renderer was recovered exactly as `render_working_v1_recovered.py`; its SHA-256 matches the preserved original manifest. The corrected renderer is a distinct version.

B's later after-control caption correction preserves the preceding completed seal, renderer and figure in `post_seal_corrections/2026-12-05_control_after_caption/`. Its current after-state figure changes only that caption. A's restored-control illustration was added after the completed observation and is explicitly labelled as a later replay. The integrated report credits each correction and does not treat it as fresh discovery.

## Implementation notes

The complete historical proof and replay programs are Python standard-library programs. Inkscape rasterizes the exact SVGs. The workbench is plain JavaScript with no external page dependencies. Its pure rendering and state transitions are checked by `check_workbench.js`; browser pointer interactions and human usability were not tested. The archival source generator is supplied for inspection and independent construction; the default replay verifies its mathematical definitions against all committed cells without issuing new oracle requests.

To rebuild the archive after a deliberate edit:

```sh
python3 q184v3/build_bundle.py
```

That writes a new package manifest and `Q184-03-resolution.zip` next to the directory. Rebuilding an archive does not change any historical prediction or source commitment.
