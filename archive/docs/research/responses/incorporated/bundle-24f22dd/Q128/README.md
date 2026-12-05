# Q128-request-03: executable evidence

This directory supplies the native inputs, frozen construction, complete compiler, independent checker, exhaustive finite checks, explicit reader-cost comparisons, and figures for the resolution. The parent report is `Q128-03-resolution.md` when packaged alongside this evidence. The original request is copied unchanged to `request/Q128-request-03.md`.

## Reproduce the mathematical result

Use Python 3.10 or later. The mathematical gate uses only the Python standard library; the recorded execution used Python 3.12.16. No installation, credentials, or network access is required. Run from this evidence directory:

```bash
python run_all.py
```

The runner resolves all evidence paths relative to its own file, so invoking it by its full path from another working directory gives the same result.

The runner exits nonzero on any failed requested gate. It writes `replay-results.json`, with the exact commands, their exit statuses and output, attempted/passed/failed/skipped gates, input and result hashes, and elapsed times. This report describes that invocation only. A preexisting browser or rendering result does not count as a gate executed by the current replay.

The default invocation performs these checks in order:

1. Check the original compiler seal, method freeze, and independently fixed fresh native specification, generator, and two JSON sources against recorded SHA-256 hashes.
2. Run the native generator in a temporary directory and require byte equality with both fixed fresh input files. The fixed source files are not overwritten.
3. Independently verify those inputs against the original three-point distance-matrix axioms, edit permissions, routes, and all 64 pin contexts per use.
4. Regenerate all ten control sources and compile the ten controls and two fresh cases using the unchanged compiler CLI.
5. Independently verify every emitted certificate through `verify_family.py` and save `replay-family-verification.json`.
6. Run the semantic and certificate-tampering unittest suite.
7. Exhaustively check all 255 nonempty relations on three Boolean coordinates, including every minimum permitted chart family, every pin context, and every ordered endpoint pair for atomic edit arguments.
8. Run all nine reader-cost protocols on both sets of 64 fresh pin contexts and require identical native answers. These are the five original readers, full-scan and pin-directed characteristic-code readers, a hand-authored native-law predicate, and a hand-authored native parametric generator.
9. Check the frozen hashes again.

`parity-blocked` intentionally returns `NEEDS_RESOURCE`: its concrete obstruction is the correct result for the restricted device. The replay passes only if the independent checker verifies that obstruction. It is not an unresolved implementation error.

The commands rewrite derived certificates and verification reports deterministically, except replay timestamps, process durations, and environment paths. They preserve the sealed compiler, frozen method, and fixed fresh-source bytes. `compiler-controls.json` is the retained historical pre-seal smoke-check record; the replay's reproducible ten-control results are `compilation-results.json`.

## Render and exercise the actual JavaScript reader

```bash
python run_all.py --render
```

This repeats the full mathematical gate, then requires **Inkscape on `PATH`** and **Node**. It produces six SVG figures, six PNG exports, `Q128-03-figures.html`, and `figure-data.json`, including the explicit characteristic-code comparator. It executes the actual `reader.js` functions through Node and writes `reader-ui-verification.json`. Missing requested dependencies cause failure; the runner does not label an SVG-only or untested JavaScript result as a successful render gate.

The renderer also writes `key-rendering-verification.json`: 30 distinct native string keys and five tuple keys undergo 35 actual SVG XML roundtrips. Escaped JSON spelling distinguishes empty strings, whitespace, punctuation, control characters, and Unicode sequences that could otherwise collide in rendered labels. This verifies the declared key encoding separately from native membership marks.

Node is selected from `--node`, then `CODEX_PRIMARY_RUNTIME_NODE`, then `PATH`. For example:

```bash
python run_all.py --render --node /usr/bin/node
```

Open `Q128-03-figures.html` directly in a browser. It is self-contained and does not require a server. Its controls add or remove native-coordinate pins, select complete alternatives, preserve compatible selections, inspect the same assignment across charts, and display separately justified native-step routes. The main witness-board endpoint reader decodes native values from incidence marks using one common row identity; it does not read saved solution rows or printed audit tuples as an oracle.

The Node check covers 128 pin contexts, 152 compatible selection contexts, 576 single-pin transitions, 912 retention/exclusion checks, and the 10 edges across the seven stored focus-to-endpoint route witnesses. It executes JavaScript functions; actual browser DOM events are a separate gate.

## Optional actual-browser gate

```bash
python run_all.py --browser
```

`--browser` implies `--render`. It additionally requires an installed **3D Slicer with QtWebEngine** and its usable Qt platform plugins. The defaults match the execution environment:

```bash
python run_all.py --browser \
  --slicer /opt/slicer/5.12.4/Slicer \
  --qt-platform-plugins /usr/lib/x86_64-linux-gnu/qt5/plugins
```

`verify_gallery.py` opens only the generated local HTML in Slicer's offscreen QtWebEngine. It dispatches actual DOM change/click events, reads visible selection and route incidences, and compares them with the independent native verification. It writes `browser-ui-verification.json`, bound to the SHA-256 of the exact HTML checked. Expected coverage is 128 pin contexts, 152 complete selections, 80 route-edge checks, three button actions, and two incidence-mark clicks. These are programmatic browser checks, not a human usability study. The supplied browser launcher uses the environment-specific offscreen QtWebEngine flags stated in `verify_gallery.py`; it does not install a browser or Qt packages.

## Native interface and complete compiler API

`METHOD-FREEZE.md` is the normative contract. Source JSON declares finite native variables and value alphabets, extensional constraint relations, a legal focus assignment, editable coordinates, and either simultaneous valid replacement or explicitly supplied directed native steps. The device declares the maximum number of native coordinates per chart and whether the additional common-witness identifier resource is allowed. It does not supply a desired factor partition, chart family, or witness assignment.

Compile a source and independently verify the resulting certificate:

```bash
python family_synthesis.py fresh/ultrametric-steps.json certificates/ultrametric-steps.json
python verify_family.py fresh/ultrametric-steps.json certificates/ultrametric-steps.json
```

The reusable functions in `family_synthesis.py` are:

| Function | Contract |
|---|---|
| `compile_source(source)` | Validate native input; derive legal and allowed alternatives; derive the finest independent product partition; enumerate all eligible native scopes; find every minimum sites-plus-headers cover; emit chart necessity witnesses, a scope obstruction or a common-witness fallback, and the corresponding stopping certificate. |
| `read_family(certificate, pins=None, family_id=None)` | Reconstruct compatible full native assignments from emitted chart tuples and marks or witness incidences. No use of saved `alternative_rows`, `legal_rows`, source membership, or `decoded_key_audit` as a reader oracle. |
| `transport_selection(certificate, pins=None, selected_assignments=None, chart_selection=None, family_id=None)` | Retain full selected native assignments through pins/chart changes and project those same assignments to destination charts. It does not reset independent marginal selections. |
| `plan_edits(certificate, a, b, family_id=None)` | For valid replacement, derive a recursive proof of monotone indivisible simultaneous patches from reconstructed alternatives. For native steps, search the separately retained directed step records and return a supplied-step route when it exists. |

The independent semantics in `reference_model.py` do not import the producer. They enumerate native meanings, full set partitions, and all weighted subsets of eligible scopes separately. `verify_family.py` checks exact primary-optimum ties, displayed readback, necessity witnesses, obstructions, source-derived routes, work counts, and edit proofs against that reference.

The native-chart primary price is membership sites plus coordinate-header registrations. All minimum-price families are retained. The displayed family is selected among those ties by fewest charts and then stable lexicographic identity order. Witness fallback and arbitrary packed binary record encodings are outside that native-scope optimization claim.

## Checks and results to expect

| Case or gate | Expected result |
|---|---|
| Fresh valid replacement | 12 legal assignments and 12 alternatives; all scopes of width at most two leave a ghost; a common-witness board succeeds. |
| Fresh native steps | 12 legal assignments, 24 supplied directed steps, seven endpoints reachable from focus, and one minimum family consisting of all three pair charts; 27 sites + six headers = 33. |
| Product controls | Two independent synchronized pairs factor separately; adding one native equality merges the factors. |
| Directed-route controls | Identical endpoint alternatives with different permitted directed paths; endpoint charts alone do not determine route permissions. |
| Boundary controls | Zero native coordinates, singleton value alphabets, exact optimum ties, restricted-device refusal, wider-scope repair, and common-witness fallback. |
| Exhaustive finite gate | 255 nonempty Boolean relations; 6,885 native pin contexts; 9,936 minimum-family pin readings; 4,608 endpoint pairs; 5,552 checked atomic patches; 165 native-family stops and 90 witness stops. |
| Cost gates | All nine reader protocols agree on all 64 pin contexts for each fresh use. Separate construction, source preparation, data access, identity, decoding, comparison, and answer-emission counts. |

These figures are executable assertions or results in `fresh/verify_native.py`, `exhaustive_controls.py`, `test_verifier.py`, `baseline_costs.py`, and the generated reports. The general proof and the exact scope limitations are in `THEORY.md` and `METHOD-FREEZE.md`.

## Cost interpretation and source limitation

The fresh native constraint already lists the twelve legal distance triples. For simultaneous replacement, this relation is the full allowed-alternative relation. The experiment therefore does not claim to discover those twelve alternatives from a withheld intensional description. The native generator supplies that translation, and source preparation is charged separately. The native-step variant additionally derives the seven reachable alternatives.

`baseline-costs.json` compares the compiler's selected family, an identical authored family, a direct native-value row table, direct native-constraint evaluation, and packed binary native records with an explicit shared codebook. An identical authored family ties use costs. A direct table legitimately reuses the already supplied twelve rows. The packed baseline needs 72 data bits plus six codebook bits for the twelve-row case, or 42 plus six for the seven-row case; identities, coordinate-to-codebook references, and decoding lookups are separate charges. These constructions show why the native-chart optimum must not be presented as an optimum over all encodings.

`stronger_baselines.py` supplies three additional concrete competitors. A generic characteristic vector stores one membership bit at each of the 27 native-product addresses. Its explicit mixed-radix decoder uses three coordinate identities, nine ordered domain entries, three radices, and one address convention; no full native tuple table accompanies it. It therefore uses 27 binary sites for either fresh use, beating the 108-site witness board and tying the three-pair family's site count while using fewer coordinate-header registrations. Decoder, key, and arithmetic operations remain separate charges. Two characteristic-code readers are supplied: a full scan reads 1,728 bits across 64 contexts; a pin-directed reader calculates compatible addresses and reads 216 bits, charging 432 additions and 432 multiplications for addressing. Both readers are checked against individual mutation of each of the 27 membership bits in each fresh case.

The two native-law comparators use a supplied case analysis of the strong triangle inequality and a canonical diameter/lower-distance generator. Their source conformance and native-step reachability assumptions are checked independently; their human mathematical discovery is credited as supplied work, not assigned zero cost or attributed to the frozen compiler. Each comparator and both characteristic-code protocols are checked on both complete sets of 64 pin contexts in `stronger-baselines.json`.

Operation vectors are not measured human times. A native-value entry is not silently counted as one binary membership site. Incidence and packed-bit protocols scan their entire bit arrays per query. The native-value table reads pinned columns first and remaining values only for rows surviving the pins; native-constraint evaluation likewise filters pins before relation tests. Source indices and reachability are separately prepared. No claim excludes better indexed or incremental algorithms. For the coherent witness board, construction costs count three physical focus frames and three physical selection rings, while separately recording one logical focus binding and one logical selection binding. That physical-marker accounting was corrected during the renderer audit; it did not change the sealed compiler or mathematical certificates.

Route evidence is separately retained and priced. Reachability from the focus does not imply a route between every pair of selectable endpoints, nor a route whose intermediate assignments preserve every current pin. Monotone patch indivisibility concerns the old/final-coordinate interval; it is not a claim about unrestricted primitive native edits, elapsed time, or actual history.

## File map and provenance

| Path | Role |
|---|---|
| `request/Q128-request-03.md` | Unchanged original request. |
| `METHOD-FREEZE.md`, `compiler-seal.json`, `fresh/SELECTION-COMMIT.json` | Frozen method, compiler hash and blindness declaration, independently fixed native source hashes. A present-day hash replay verifies byte integrity, not historical chronology by itself. |
| `fresh/` | Original fresh native inputs, source generator, mathematical specification, and independent distance-function verification. |
| `controls.py`, `controls/`, `compiler-controls.json` | Reproducible ten-control generator and sources, plus the historical pre-seal smoke record. |
| `family_synthesis.py`, `certificates/`, `compilation-results.json` | Sealed generic producer and derived outputs. |
| `reference_model.py`, `verify_family.py`, `test_verifier.py` | Independent semantics/checker and semantic/tampering suite. |
| `exhaustive_controls.py`, `exhaustive-results.json` | Exhaustive finite coverage and recorded result. |
| `baseline_costs.py`, `baseline-costs.json` | Executable cost protocols, every per-context answer, and separate operation vectors. |
| `stronger_baselines.py`, `stronger-baselines.json` | Generic product-address characteristic code and two hand-authored native-law comparators, source conformance audits, complete pin-context agreement, and explicit operation vectors. |
| `render_figures.py`, `reader.js`, `verify_reader.js` | Incidence renderer, interactive reader, and Node verification. |
| `key-rendering-verification.json` | Actual SVG XML roundtrips for 30 string keys and five tuple keys, including whitespace/control/Unicode distinctions. |
| `figures/`, `Q128-03-figures.html`, `figure-data.json` | Six SVG/PNG figures, interactive gallery, and exact drawn-site metadata. |
| `verify_gallery.py`, `browser-ui-verification.json` | Optional actual-browser DOM test and its HTML-bound result. |
| `run_all.py`, `replay-results.json`, `replay-family-verification.json` | This integration runner, exact executed-gate record, and independent verification of all twelve saved certificates. |
| `prior/prior-art-assessment.md`, `prior/provenance.json` | Pinned prior-source assessment and exact primary URLs, Git blob identities, byte counts, and SHA-256 records. These provenance entries describe the inspected prior sources; their old archives are not duplicated here. |

The frozen compiler SHA-256 is `689f868911d68580b025de744f6d79be52c4d8b2f1d711fe319388e4fbfeff6f`. The frozen method SHA-256 is `0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9`. The runner checks both constants and every fresh hash recorded in the selection commit before and after replay. No compiler mutation is needed to reproduce this evidence.
