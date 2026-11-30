# Q55 revision 2 — executable resolution

The package implements one finite-table schema, structural discovery, thirteen
carrier grammars (ten qualifying structural families and three negative/raw
baselines), native universal-law certificates, a separate checker, geometric
quality measurements and unweighted Pareto comparison. All source code is
complete. Python 3.10+ and its standard library are sufficient.

Read `Q55-resolution.md` for results, `PROOFS.md` for proofs and exact scope,
`VOCABULARY.md` for every authored detector/lowering/proof/metric, `SCHEMA.md`
for the input grammar, and `CONTRACT.md` for certificate and scene semantics.
`Q55-gallery.html` is a self-contained interactive inspection file.

## Reproduce

From this directory:

```bash
python3 freeze.py verify freeze.json
python3 -m unittest discover -v
python3 reproduce.py --results reproduced
python3 build_gallery.py reproduced reproduced-gallery.html
```

Reproduction checks the content manifest before and after all calculations,
regenerates developer inputs in a temporary directory and compares their bytes,
runs every developer control and every `inputs/transfer*.json` input through the
same pipeline, independently checks all results, and records the verification,
relabelling, single-edit, isolated-checker and forged-certificate evidence.

`reproduced/validation.json` gives the aggregate result. Each input directory has
`bundle.json`, `verification.json`, one semantic scene JSON and one inspectable
SVG per view. `summary.json` retains structural/ledger/quality summaries;
`summary.csv` gives one row per input, scene and task. The complete bundles also
retain every task answer, every assignment's probe count and every admitted
counterconfiguration.

The freeze deliberately precedes selection of the new transfer theory. See
`transfer_selection.md` and the transfer input for that prospective record.
Run `freeze.py verify` again after any proposed rerun. Modifying a frozen source,
policy, control, proof or vocabulary file invalidates the manifest.

## Generate and check a single input

```bash
python3 synth.py inputs/loop5.json one-result
python3 -I checker.py inputs/loop5.json one-result/bundle.json observations.json
```

The checker needs only `checker.py`, the raw input, the unlabelled mathematical
bundle and the observation-policy JSON. It imports no generator, carrier module,
renderer or evaluator. Names in the bundle are explicit input-reference maps;
there are no explanatory labels to trust. SVG files are inspection artifacts;
the exact semantic geometry in the bundle is the checked mathematical display.

To check in an isolated directory:

```bash
python3 - <<'PY'
from pathlib import Path
import shutil, subprocess, sys, tempfile
with tempfile.TemporaryDirectory() as directory:
    d=Path(directory)
    for source,target in [('checker.py','checker.py'),('inputs/loop5.json','input.json'),
                          ('one-result/bundle.json','bundle.json'),('observations.json','observations.json')]:
        shutil.copyfile(source,d/target)
    subprocess.run([sys.executable,'-I',str(d/'checker.py'),str(d/'input.json'),
                    str(d/'bundle.json'),str(d/'observations.json')],cwd=d,check=True)
PY
```

## Supply a fresh theory

Encode finite sets, relation tuples, operation rows and typed task expressions in
exactly the schema of `SCHEMA.md`. An unknown operation row is undefined; names
are opaque. Do not add a theory name, a kind field, coordinates, a decomposition
or a preferred renderer. Run the same two commands above with the new JSON path.
The supplied schema example is complete and can be run without filling any code.

A new input needs no code change. New mathematical vocabulary does: this is a
finite authored generic search library, not an unrestricted theorem or visual
language inventor. The engine rejects canonicalization above its declared cap
(8 elements per sort, 250,000 relabellings). Partial and heterogeneous operations
remain valid inputs, but the current primary algebra carriers target total
homogeneous reducts. Missing views and omitted symbols are reported explicitly.

## Reading law certificates

A local ledger first states input-independent carrier laws and their proof-rule
names. It partitions every registered native property into absorbed/external,
records concrete excluded classes and supplies complete valid countercodes for
illustrated externally enforced properties. Proofs never infer universality
from one successful input. The input-obligation list additionally accounts for
every discovered claim of the supplied structure as absorbed, externally checked
or omitted by that view. This prevents a product or congruence from disappearing
from the comparison merely because another carrier was selected.

A qualifying view has at least one discovered structural law enforced by its
syntax. Raw tables, raw matrices and post-hoc sign rails do not qualify. The
permutation carriers enforce row cancellation; bijective columns, a unit and
associativity are separately checked and never smuggled into wellformedness.

## Reading quality comparisons

Each task has three explicit fronts in each comparison mode:

- `structural_frontier`: views that both answer the task and qualify structurally.
- `feasible_frontier`: all views that answer the task, including raw baselines.
- `frontier`: the complete diagnostic set, including unsupported lower bounds.

Sequential comparison uses loss, support, total and worst-case probes. Joint
comparison adds exact spatial exposure and incidental-defect axes. Costs are
minimized and benefits maximized separately; no scalar score combines them.
A nondominated alternative is not asserted to be perceptually superior.

Crossing minima are scoped: convex graph vertex orders and permutations within
existing Hasse height-level slots. Other templates carry a zero general lower
bound, not a claim of an exact minimum. Reflection/translation count decorated
site alignments, not semantic automorphisms. The probe model assumes named
address lookup and free arithmetic on observed values; it is not a measured
human-time model.
