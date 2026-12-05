# Artifact versions and chronology limits

## Initial sheet

The tool sequence was: read METHOD.md; wait for source readiness; read B's schema and the public README/query interface; state the input-only round-robin allocation to root; write `render_records.py` and `prepare_initial.py`; run `prepare_initial.py`; report saved artifacts and hashes; stop. Root arranged a separate initial reader. Only after root reactivated this designer did the first `view_image(initial.png)` occur.

The entire initial renderer source was written before `prepare_initial.py` executed. That runner writes the B schema, exact requests, `INITIAL_FROZEN.json` and reader page before invoking the native query CLI. It captures query stdout internally and sends the literal result file directly to the literal renderer. Only hashes, paths, counts and timing metadata were printed before the first image view.

The initial file hashes were computed after query-and-render completed, not before the initial query. They preserve the state reported before the first view; they are not a separately timestamped cryptographic pre-query commitment of renderer bytes. The evidence for the write-before-execution order is the tool-call chronology and the complete runner, with its stated procedural access limits. No stronger pre-query code-hash claim is made.

The initial renderer `render_records.py`, the initial runner and the initial SVG/PNG have not been edited.

## Second sheet coverage correction

The first second-sheet renderer `render_working.py` had SHA-256 `a9251ad6423e18cb00b60d0df26615eab097faa51db7afa417d57a3c2d2ac214`, recorded in `second.sha256.json`. It called the unchanged initial renderer and adjusted the footer. Its coverage grid incorrectly classified previously queried cells absent from the current page as uninspected.

The correction added an explicit history list, marked previously queried native argument pairs as `k`, and changed the legend. The corrected renderer's SHA-256 is `9d9ed4437f9f9ac4d62a7d1858534cfc2a836cd7ed1e0343fb05a4a9afbffbac`. The earlier manifest was not rewritten. The uncorrected `second.svg` and `second.png` are retained as failed layouts.

`render_working_v1_recovered.py` was reconstructed after the correction from the original tool-written source. Its bytes must match the original a9251ad… hash; the exact-match verification is saved in `renderer_version_recovery.json`. It is labelled as a recovered version, not presented as a file that had been separately retained at first execution.

`second_corrected.svg` and `second_corrected.png` use the corrected renderer, retaining every native argument/result row from the failed page.

## Later working pages

`signature_pretest.svg` and its PNG were drawn and viewed with blank tests before the two native test calls. Their hashes and the prediction hash were reported before those calls. `signature_posttest.svg` fills those same test positions with the returned native labels. The reduced-resource page removes the two probe records from current reader evidence and explicitly marks the restored query as a replay of a historically known result.
