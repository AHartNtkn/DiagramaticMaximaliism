# Q128-04 — Complete resolution and evidence

Start with `Q128-04-resolution.md`. Open `Q128-04-workbench.html` in a browser for the self-contained geometric reader. It has no network dependency. The complete original request is preserved at `request/Q128-request-04.md`.

## Read the fresh example

1. In the workbench select **Capped path score: sum, vertex recurrence**.
2. Select editable record **uv**, intention **Achieve a desired whole value**, target **0**, and **Require an actual change**.
3. With **This one native record**, run the query. Its exact realization set is empty.
4. Change scope commitment to **Discover all permitted collective scopes** and run it again. There are eight realizations and three inclusion-minimal scopes.
5. Choose the realization `K={su,uv,vt}; set 0; whole 0`. Enter its response view, inspect the marks and retained commitment, and apply the exact native edit. You can also apply it from the overview.
6. Resume the same previously chosen scope and request target **1**. That retained scope has no realization.
7. Explicitly choose discovery again. Choose `K={uv}; set 1; whole 1`, then return the native patch.

The full earlier operation records, including the original three-edge commitment, are retained in `late-readings.json`. The original scope after the second return has values `0,1,0`, so it is no longer a permitted uniform scope. The public API and its independent audit execute this qualified rejection. The workbench's resume/rebase controls address the most recently committed operation.

The changed-law example compares the command `K={su,ut}; set 2+` under the sum and maximum laws. To preserve the command, retain that scope. To seek the same score category under the new minimax criterion, select effect preservation; scope rediscovery is a separate explicit permission. Command preservation cannot change the scope.

The **Worked readings and exact native returns** section shows all seven annotated figures. The compiled library exposes every primitive and polynomial incidence map. Function aliases are local display names; every expanded map supplies its exact key and derivation.

## Reproduce

Run from this extracted directory:

```sh
python run_all.py --browser --render --prior
```

The driver makes a temporary copy and preserves all original seals. It does not install packages. The current mathematical and semantic checks use Python's standard library; the JavaScript reader uses Node. `--render` requires Inkscape. `--browser` uses the installed Slicer QtWebEngine, defaulting to `/opt/slicer/5.12.4/Slicer`; its standalone verifier accepts alternate installation paths. `--prior` additionally requires SymPy for the preserved Q191 implementation.

Without those optional flags, `python run_all.py` still executes the compiler controls, all model verifications, native path audits, later-query replay, the exhaustive 2,112-model matrix, independent JavaScript checks, baseline comparisons, and artifact checks. `--skip-exhaustive` omits only that explicitly named matrix. The driver prints its standalone reproduction-report path; `--report` can specify an output path. Original query choices and first readings are never regenerated as new historical evidence.

Useful individual commands:

```sh
python verify_provenance.py
python verify_all_models.py
python -m unittest discover -p 'test_*.py' -v
python fresh/verify_native.py
python fresh/audit_interpretation.py
python run_late_queries.py
python audit_late_queries.py
python build_reader_cases.py
python build_late_reader_cases.py
node verify_reader.js
python baseline_costs.py
python verify_baseline_costs.py
python verify_geometry.py
python fresh/verify_figure_marks.py
python verify_workbench.py
python presentation_costs.py
python verify_manifest.py
```

The shipped `reproduction-results.json` records the completed full replay. `baseline-audit.json` records the separately rerun independent arithmetic/copy audit. `browser-verification.json` identifies the exact tested HTML hash. These are programmatic checks, not a human usability study.

## File map

| Files | Purpose |
|---|---|
| `Q128-04-resolution.md`, `THEORY.md` | Complete answer, closure checklist, exact native definitions, proofs, and limitations. |
| `METHOD-FREEZE.md`, `compiler-seal.json` | Source-independent method and exact compiler fixed before fresh-subject selection. |
| `context_synthesis.py`, `API-SCHEMA.md` | Complete generic compiler, mark-reader APIs, exact queries, commits, and qualified rebase. |
| `reference_model.py`, `verify_model.py` | Independent native evaluator and certificate/query/return verification. |
| `controls/`, `models/`, `check_compiler_controls.py` | Disclosed word, permission, masking, typed-reference, and nullary controls; nine delivered compiled models. |
| `test_reference.py`, `test_verifier.py`, `exhaustive_controls.py` | Semantic, mutation, and complete bounded dynamic checks. |
| `fresh/` | Independent native brief, source citations, unchanged selection files, direct path evaluator, all-assignment audits, post-construction interpretation, and visual review. |
| `late-query-commit.json`, `late-readings.json`, related seal/audit files | Later choices, first geometric readings, exact native returns, preserved failures, and subsequent original-law audit. |
| `baseline_costs.py`, `BASELINE-NOTES.md`, cost/audit JSON files | Six executed alternatives, cold/warm accounting, copied assignments, teaching, retention, and strongest stay decisions. |
| `reader.js`, `viewer.js`, `build_viewer.py` | Independent mark-based browser reader and complete interactive workbench. |
| `geometry.py`, `render_figures.py`, `figures/`, `figure-data.json` | Generic exact drawing primitives and seven SVG/PNG figures. |
| `verify_reader.js`, `verify_workbench.py`, `verify_geometry.py` | Independent reader and actual rendered artifact checks. |
| `presentation_costs.py`, `presentation-ledger.json` | Exact aliases, convention definitions, static sites, labels, and serialized presentation resources. |
| `prior/` | Original pinned ZIPs and Markdown/README bytes, Git identities, source assessment, and isolated Q191 replay. |
| `reader-construction-checkpoint.json`, `implementation-changes.json` | Generic-reader checkpoint and disclosed later implementation corrections; the sealed compiler and fresh model bytes never change. |
| `fresh/reviewed-report-sections-1-8.md` | Exact report snapshot inspected by the independent native reviewer before the final cost/verification sections were appended. |
| `MANIFEST.json`, `verify_manifest.py` | Complete delivered-file hashes; the manifest itself is excluded from its own digest list. |

## Contract boundary

The construction is complete for the finite, total, many-sorted algebra and permitted uniform-edit grammar in the frozen method. It does not recover missing history, choose arbitrary native lifts, solve undeclared constrained or infinite-domain tasks, or claim global diagram optimality. Exact response equality is a behavioral relation; exact native return additionally retains the scope and assignment. The strongest compared designs choose to stay in the indexed overview for all fifteen tested tasks.
