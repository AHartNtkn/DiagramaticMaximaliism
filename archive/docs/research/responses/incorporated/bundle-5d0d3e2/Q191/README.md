# Q191-request-03: complete resolution and reproducible apparatus

Start with **Q191-request-03-resolved.md**. Open **Q191-request-03-models.html**
directly in a browser for the reusable path/strip/target apparatus; it has no
network dependencies. **Q191-request-03-geometry.png** shows the actual design
failures that forced area and then a column moment.

The result has three distinct scopes: complete promised operations of the
delivered models; complete bounded polynomial-feature discovery and a proved
conditional shear bridge; and an explicit negative decision on unrestricted
resource-sensitive finite-state discovery, with constructed growing alternatives.
The report does not claim discovery completeness across the original remit.

## What is included

| Files | Purpose |
|---|---|
| `Q191-request-03.md` | Original request, preserved verbatim |
| `DISCOVERY_PROTOCOL.md`, `design/`, `author-private/` | Prospective protocol, actual guided designer trial, failed candidates, source-author disclosure, exact proofs and frozen logs |
| `sources/`, `design_recognizer.py`, `compile_geometry.py` | Original laws, recovered coordinates, and the separate generator given the successful interpretation |
| `models/`, `geometry_reader.py`, `query_adapter.py`, `reader.js` | Delivered native-source-free geometry and explicit target injection |
| `OPERATOR_GUIDE.md`, `RESOURCE_ACCOUNTING.md` | Exact frozen trial instructions and full reader-cost clarification; the original guide remains unchanged for provenance |
| `operator/` | Eleven independently selected/frozen questions, one excluded pilot, complete geometric readings, actual histories and frozen answers |
| `prepared_solver.py`, `audit_independent.py`, `audit_models.py` | Direct native and prepared symbolic comparators, post-answer native replay, and general exact verification |
| `feature_closure.py`, `FEATURE_CLOSURE.md` | Complete bounded feature discovery, checkable positive/negative certificates, and horizon alternative |
| `polynomial_board.py` | Visible nonlinear sum/product-area fallback for polynomial laws |
| `growing_machine.py`, `GROWING_MACHINE.md` | Local-rule/tape fallback, finite-bound extraction, finite-input run-until-halt interface and exact encoder/decoder fixture |
| `evidence/` | All audits, certificates, reviews, releases and apparatus freeze |
| `MANIFEST.json`, `reproduce.py`, `package_bundle.py` | File hashes, portable reproduction runner, and package creation/verification |

The native domain, target syntax, coordinate/evidence relations and resource
contracts are stated in the report. The counterexamples do not assert that
all geometries are impossible. The exact reader does not claim shortest
histories or constant-time arbitrary-precision arithmetic.

## Requirements

The recorded environment uses Python 3.12.16, SymPy 1.14.0, Matplotlib 3.10.8
and Node 24.22.3. The Python geometry reader, query adapter and independent
operator use only the standard library. The algebra/discovery/native audits
need SymPy. Matplotlib is needed only to redraw the static figure. Node is
needed for the JavaScript/DOM audit, not for opening the HTML.

Install the Python packages in an appropriate environment with:

```sh
python -m pip install -r requirements.txt
```

## Reproduce without changing the historical evidence

```sh
python reproduce.py
```

This verifies the manifest, copies the package to a fresh temporary directory,
checks all freeze hashes and chronology, reproduces the independent geometric
readings, runs the native audit, checks feature certificates, exercises the
nonlinear/local-machine alternatives and verifies the JavaScript reader.
It writes logs and a summary in the new directory. The original files remain
unchanged. To repeat the broader development diagnostics as well:

```sh
python reproduce.py --full
```

An explicit `--output-dir` must be outside this package. Reproduction checks
the mathematics, code and preserved experimental record. It does not recreate
the original prospective agent trial as a new independent experiment.

## Use the geometry for a new question

A request file for `read` has `runs`, and may have `register_input` and/or
`function_input`. Each run is a command label and a signed integer power;
polynomial vectors are constant coefficient first. These supplied files are
complete examples extracted from the operator's frozen questions:

```sh
python geometry_reader.py read models/primary-model.json examples/history-request.json
python geometry_reader.py construct models/changed-model.json examples/target-request.json
python query_adapter.py models/changed-model.json examples/raw-target.json
```

For a standalone executable example with an already supplied request, use:

```sh
python operator/operate.py --output-dir /tmp/q191-operator-rerun
```

That command replays every frozen operator question using only the geometry.
It opens no native source and invokes no prepared solver. The separate native
audit is:

```sh
python audit_independent.py
```

## Verification limits

All global native-map checks use exact polynomial identities. Finite histories
and sampled inputs supplement the all-history/all-degree proofs; they do not
replace them. The HTML was checked with exact JavaScript comparisons and a
minimal DOM event harness. The PNG was visually inspected. No full browser
layout test or human usability study is claimed. Five concrete implementation
defects found during review were fixed before the apparatus freeze.

All delivery findings in the requirements and mathematics reviews are closed.
The explicit general-discovery limitation is a mathematical conclusion, not a
pending implementation item.
