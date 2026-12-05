# Q181 deliverables

Start with `Q181-resolution.md` for the complete mathematical argument, scope,
cost model, examples, and sources. Open `Q181-reader.html` for a standalone
sheet of figures, legends, source premises, and questions without printed
feasibility verdicts, assignment lists, or the producer trace. Its inline SVGs
need no network connection.

The report uses relative image paths so it remains portable with this folder.
Every figure is supplied as SVG and PNG.

## Reproduce

The exact checkers require Python 3.10+ and only its standard library:

```sh
python3 assignment_check.py
python3 linear_check.py
python3 design_check.py
```

Figure generation also requires matplotlib. The executed version is pinned
in `requirements.txt`:

```sh
python3 build_figures.py
```

The source inputs give permissions and a reference matching, or rational
matrices and right sides. They do not give exchange cycles, selected row
supports, row weights, coordinates, or a verdict label.

## Evidence

- `assignment_check.json`: exact agreement on all 4,096 diagonal-permitting
  four-worker permission relations, plus the displayed examples and renamings.
- `linear_check.json`: exact certificates, deletion witnesses, physical width
  calculations, and agreement with an independent interval oracle on 820
  one-variable systems.
- `design_check.json`: all 24 four-card line orders, the four-contact grid,
  the separated-length counterexample, and the symbolic mixture-width identity.
- `figure-build.json`: generated figure names, the exact bounded layout
  objective, search count, native linear analyses, and elapsed build time.
- `readback-check.md`: results of an independent AI reader given only the
  reader sheet and its images; this is not a human study.

The assignment layout optimum refers to per-connected-set placements before
rigid rotation and packing. The linear checker enumerates minimal infeasible
supports; it does not claim to optimize every geometry objective over all
certificate mixtures. The report states exactly which additional optimum
claims are proved for the worked instances.

`MANIFEST.sha256` records the contents of every other deliverable in this
folder. The source report, complete code, evidence and figures are all included
in the archive.
