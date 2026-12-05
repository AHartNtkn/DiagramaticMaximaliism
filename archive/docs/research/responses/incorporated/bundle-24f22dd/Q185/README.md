# Q185 request 02 — complete resolution and reproducible experiment

Read **[Q185-resolution-02.md](Q185-resolution-02.md)** for the procedure,
actual diagrams, mathematical proofs, controls, donor intervention, native
law change, and the precise limits of the result.

The completed blind experiment produced six accepted scene proposals across
four isolated invocations. The selected figures use common spatial
intersection and its dimension to answer the native questions. All recorded
resources and input commitments remain unchanged. The result is a bounded
construction demonstration and a derived reusable theorem; it is not a
universal claim about learned diagram invention.

## Recheck the complete result

Extract the archive and run this command from the `q185r2` directory:

```bash
python3 replay.py
```

It uses Python's standard library. It checks frozen hashes, the independent
author's commitment, the independently computed native answers, every
submitted scene and exported SVG, the fixed selection rule, independently
reconstructed geometry of all four selected SVGs, the recorded spatial
rearrangements, donor-reader swaps, and the changed native law. It writes
`checks.json` and prints the aggregate result. It copies scenes to temporary
directories during verification and does not rewrite the archived SVGs.

This reproduces verification of the saved results. It does not reproduce the
learned model's internal generation: exact weights and sampling seeds were
not exposed. The supplied prompts, allowed-file inventories, proposals,
receipts, interpretations, and effort ledgers preserve that run's evidence.

## Apply the constructive consequence without a learned model

The blind results yield a recognized family: four predicates for which
every triple is satisfiable and all four together are unsatisfiable. The
condition requires four triple queries and one full-family query. The
constructor checks it and derives native witnesses; no geometry or witness
dictionary is required in the input.

```bash
python3 derived_family.py target/public/primary.json --law closed --out applications/closed
python3 derived_family.py target/public/primary.json --law strict --out applications/strict
```

Each command produces a finished scene, SVG, native certificate, and
verification record. `--law closed` uses the triangular fan and perimeter;
`--law strict` uses four half-square triangles and a positive-dimension
reader. The input format is specified by `interface.md` and instantiated in
`target/public/primary.json`. Its formulas are native mathematical
predicates, not geometric prescriptions.

To reproduce the supplied constructor demonstrations and the rejection of
the ineligible changed packet:

```bash
python3 derived_family.py --demo
```

Read `derived_family_proof.md` for the full theorem. This constructor was
extracted **after** the blind trial. It is excluded from the frozen
proposer's inputs, and its demonstrations are not counted as blind
invention successes.

## Apply the general learned procedure to another native packet

The generic procedure uses `planner_prompt.txt`, the exact scene language,
the native interpreter, source observations, and the fixed submission
service. It permits at most three initial proposals, each with at most
three revisions. A failure stays a failure; neither new primitives nor a
root-authored geometric hint may be added during the invocation.

This complete setup command prepares a new ordinary application using the
provided example:

```bash
python3 setup_run.py target/public/primary.json --mode donor --out applications/new_donor --brief target/public/brief.md
```

Give the resulting `applications/new_donor/invocation_brief.txt` to a fresh
learned designer with no prior conversation history. It lists the complete
allowed files and executable submission commands. Use a fresh output
directory for each application. The modes are `donor`, `direct`,
`changed_donor`, and `changed_target`.

For a new mathematical case, supply another complete native packet in the
same documented syntax. The current interpreter admits at most four finite
integer variables, sixteen assignments, and two to four predicates. Its
questions are conjunction feasibility. It is not a general importer for
arbitrary mathematical notation or arbitrary donor image formats.

The setup utility was written after the experiment and only binds file
paths to the unchanged method. An ordinary new application is not evidence
of another blind trial. A new blind trial additionally requires the
freeze/independent-author commitment sequence in `protocol.md`.

## Inspect the drawings

| Role | Exact checked SVG | Presentation |
|---|---|---|
| Closed donor, selected | `runs/donor/submissions/candidate2_v0.svg` | `runs/donor/candidate2.png` |
| Closed donor, alternative | `runs/donor/submissions/candidate1_v0.svg` | `runs/donor/candidate1.png` |
| Direct control | `runs/direct/submissions/candidate1_v0.svg` | `runs/direct/candidate1.png` |
| Strict donor, selected | `runs/changed_donor/submissions/candidate1_v0.svg` | `presentation/strict_triangle_reader_guide.png` |
| Strict donor, alternative | `runs/changed_donor/submissions/candidate2_v0.svg` | `runs/changed_donor/star.png` |
| Changed native law | `runs/changed_target/submissions/candidate1_v0.svg` | `runs/changed_target/selected.png` |
| Prepared road control | `comparisons/primary/prepared-road.svg` | Exact SVG itself |

The strict reader guide was added after the trial to separate coincident
coloured outlines. It changes no submitted coordinates, primitive kinds,
reader, or receipt. Its code and preservation checks are in `presentation/`.

PNG regeneration uses Matplotlib; the tested version is recorded in
`runtime_environment.json`. All native/geometry verification works without
Matplotlib. A complete rendering command is:

```bash
python3 rasterize.py runs/donor/submissions/candidate2_v0.svg applications/fan.png --title 'Three filled triangles and an outer perimeter'
```

Create the destination directory first if it does not already exist. The
provided example construction commands create `applications/`.

## Evidence map

| Files | Purpose |
|---|---|
| `REQUEST.md` | Unmodified request being resolved |
| `method_manifest.json`, `freeze_receipt.json` | The 27-file pre-target method commitment |
| `target/commitment.json` | Independent target authorship commitment |
| `target/public/` | Native-only inputs available to designers |
| `target/private/` | Previously withheld independent native checker and proofs, released for audit |
| `source.py`, `donor/` | Feature generation, active probes, and donor artifacts |
| `native.py`, `geometry.py`, `visual.py`, `verify.py`, `submit.py` | Frozen native/visual resources, validator, and immutable submission service |
| `runs/` | Four invocation records, every proposal, selected SVGs, meanings, and effort accounting |
| `controls.py`, `controls_proof_notes.md`, `comparisons/` | Explicitly prepared controls, excluded from blind designer inputs |
| `independent_svg_check.py` | Post-trial exact vector-geometry checker importing no method geometry or native module |
| `replay.py`, `checks.json` | Portable aggregate verification and its result |
| `derived_family.py`, `derived_family_proof.md`, `derived/` | Post-trial constructive reach theorem and executable constructor |
| `requirements_audit.md` | Requirement-by-requirement closure audit and retained qualifications |
| `MANIFEST.sha256` | Integrity of all packaged deliverable files |

Original invocation records preserve their absolute execution paths. They
are historical evidence, not commands to resubmit after moving the package.
Use `replay.py` for portable verification, `derived_family.py` for the proved
family, and `setup_run.py` to create fresh path bindings.

## Source references

The supplied predecessor archive is
[Q185-resolution.zip at ed06eeb](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/docs/research/responses/pending/Q185-resolution.zip).
Its Git blob identity matches the local predecessor bytes;
`predecessor_identity.json` records that check. The other supplied reference
is [Q142 at b10c8fa](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q142.md).
The resolution distinguishes their supplied drawing/proof conventions from
the choices actually made in this experiment.
