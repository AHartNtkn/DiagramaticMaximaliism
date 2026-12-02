# Q91 integration with the canonical toolkit

## 1. The requested pin and the later engine integration are different

The request names `dd41b10`. Its full commit identifier is
`dd41b101571c02448fd4307eaea5d9ef416ff061`. At that commit `tools/dm.py`
registers 31 engines. Q86, Q87, and Q88 exist as open requests, without their
implemented engine directories. The complete Git tree returned for this commit
was not truncated.

The actual Q86–Q88 implementations were retrieved at the separately recorded
commit `5c4fab43a735cedd2966a8cad8963060574f0dae`. That commit registers 34 engines.
The distinction is recorded in `UPSTREAM-SOURCES.json`; no later source is
attributed to the earlier pin.

| Contract | Full source pin | Vendored directory |
|---|---|---|
| Q83 universal realizability | `dd41b101571c02448fd4307eaea5d9ef416ff061` | `upstream/base/tools/engines/universal_realizability/` |
| Q86 conic and rigidity geometry | `5c4fab43a735cedd2966a8cad8963060574f0dae` | `upstream/integrated/tools/engines/conic_rigidity/` |
| Q87 active law enforcement | `5c4fab43a735cedd2966a8cad8963060574f0dae` | `upstream/integrated/tools/engines/law_enforcement/` |
| Q88 multimodal accessibility | `5c4fab43a735cedd2966a8cad8963060574f0dae` | `upstream/integrated/tools/engines/multimodal_access/` |

The source files are unmodified. Every entry in `UPSTREAM-SOURCES.json` records
the repository path, full commit, canonical GitHub URL, Git blob SHA-1, byte
length, and SHA-256. `interop.py` verifies both digests before executing a
producer or checker. Source provenance is auditable; a digest comparison alone
is not mathematical verification.

Sources: [requested-pin CLI](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/dm.py),
[later-pin CLI](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab43a735cedd2966a8cad8963060574f0dae/tools/dm.py),
[later integration commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/commit/5c4fab43a735cedd2966a8cad8963060574f0dae).

## 2. Live interoperability, not schema imitation

From this archive's root:

```sh
python3 -B interop.py --out upstream-runs
python3 engine.py upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 -I checker.py upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 -B interop.py --out upstream-runs --verify-q91 upstream-runs/interop-receipt.json
```

The native Q87 KKT multipliers are also translated without rerunning a solver.
The following command asks the Q91 checker to validate those proof terms and
materialize the exact receipt DAG:

```sh
python3 -I checker.py upstream-runs/interop-input.json upstream-runs/native-proof-terms.json --materialize > upstream-runs/native-proof-receipt.json
python3 -I checker.py upstream-runs/interop-input.json upstream-runs/native-proof-receipt.json
```

`--expect-root` accepts a trusted `root_sha256` from a receipt bundle. The root
transitively binds its full pipeline input. Taking that digest from the same
untrusted bundle being checked provides no independent authentication.

The first command runs five genuine source/report pairs: Q83's algebra fixture,
Q86's geometric catalog, Q87's finite four-tier fixture, Q87's rational repair
fixture, and Q88's colored-graph fixture. Each producer runs from a temporary
copy of its pinned Python sources. Each native checker then runs with `-I` in a
different temporary directory whose entire file inventory is exactly
`checker.py`, `input.json`, and `report.json`. The native checker is neither
rewritten nor replaced by a schema-shaped mock.

The adapter produces:

- `native-bundle.json`: the complete native inputs and outputs, exact source
  digests, native hash convention, process arguments, return codes, stdout,
  stderr, and checker-isolation inventories.
- `interop-input.json`: a `q91.pipeline/1` input with explicit native
  attestations and supported finite/rational slices.
- `interop-bindings.json`: the selected native record for each Q91 atom, the
  Q91 data digest, the full native input/output digests, and the exact scope of
  the translation.
- `native-proof-terms.json`: the translated native single-polytope Q87 KKT
  certificates, accepted only after Q91 checks primal feasibility, dual signs,
  complementarity, and stationarity itself.
- `native-forgery-audit.json`: actual rejections by all four pinned native
  checkers after corrupting a finite tier, rigidity rank, enforcement tier,
  or false-cue flag.
- `native-agreement.json`: exact comparisons between Q91 slice outputs and
  the native reports, produced by `--verify-q91`.
- `adapter-forgery-audit.json`: rejections of false-cue erasure, E-to-A
  relabeling, native output-hash spoofing, and a rebound Q91 input hash that
  disagrees with the native report's own input hash. These controls alter the
  adapter input and ask the checker to rematerialize a receipt, so rejection
  does not rely only on a stale outer receipt digest.

The wrapper hashes use Q91 canonical JSON: sorted keys, compact separators,
UTF-8, and `ensure_ascii=False`. The native conventions remain separate:

| Native contract | Native source binding | Canonical escaping |
|---|---|---|
| `q83.substrate/1` | report `input_sha256` | `ensure_ascii=False` |
| `q86-v1` | no native input-hash field; every report case repeats its input | adapter checks equality of each complete repeated case input and binds both documents |
| `q87.enforcement/1` → `q87.certificate/1` | certificate `source_sha256` | `ensure_ascii=True` |
| `q88-subject-1` → `q88-certificate-1` | certificate `subject_hash` | `ensure_ascii=False` |

Sources: [Q83 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/engines/universal_realizability/SCHEMA.md),
[Q86 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab43a735cedd2966a8cad8963060574f0dae/tools/engines/conic_rigidity/SCHEMA.md),
[Q87 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab43a735cedd2966a8cad8963060574f0dae/tools/engines/law_enforcement/SCHEMA.md),
[Q88 schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5c4fab43a735cedd2966a8cad8963060574f0dae/tools/engines/multimodal_access/SCHEMA.md).

### What the adapters claim

The native attestations carry the full report and remain `external_attested`
from the Q91 kernel's perspective, even though the replay actually executes
their pinned native checkers. A Q91 hash validates identity of serialized
evidence; it does not validate every equation asserted by an opaque engine.
Their `native_trace` parallel-product receipt preserves the external provenance
and every inherited refuted or unestablished soundness path. The exact metric slices are not silently added
to this product: different spaces, coordinate dimensions, and normalizers
require an explicit comparability claim.

The supported slice atoms have narrower, independently checkable meanings:

| Native evidence | Q91 kernel | Checked claim | Claim retained only in native attestation |
|---|---|---|---|
| Q83 finite sorts, operation tables, equations | `finite_algebra` | exhaustive finite equation truth and A/U classification | intrinsic geometric absorption; synthesis outside the declared finite data |
| Q83 rational sites and labels | `reader` | label discrimination and exact normalized L-infinity margin | unrelated arithmetic, atlas, lens, or synthesis claims |
| Q86 rational rigidity points and edges | `geometry` | squared edge lengths and exact rigidity-matrix rank | stress certification of universal rigidity, conic-at-infinity conditions, EDM factorization, LMI facial reduction |
| Q87 one-piece L2-squared query | `polyhedral_repair` | exact constrained minimizer and primal/KKT obligations | multiple-piece unions, L1/L-infinity optimal faces, rewriting completeness |
| Q88 explicit observation and task tables | `reader` | finite adequacy relations and each Boolean cue implication | source-expression evaluation, optimal adaptive navigation policies, full structured-view inverse |

The extraction relation itself is replayed by `interop.py` and recorded in
`interop-bindings.json`. It is adapter provenance. The isolated Q91 checker
certifies the mathematics of each supported slice, without pretending that it
implements every native interpreter.

For recognized contracts, the Q91 checker itself checks extraction consistency:
Q83's `tiers` determines its A/U profile; Q87's ledger determines A/L/E/U;
Q86 and Q88 supply no invented tier profile. Every explicit `sound:false` or
`sound:null` anywhere in the complete native output must appear in `degraded_cues` as the
canonical JSON array of dictionary keys/list indices leading to that flag.
Each Q88 per-layout cost wrapper refers to the full native report and therefore
preserves false-soundness paths from both layouts. Omitting a path or relabeling
a native E law is rejected even when a new outer receipt is requested.

This aggregate positive-warrant flag is conservative. Q87 includes rejected
rewrite candidates with proved `sound:false`, and candidates with `sound:null`
when its specified check does not produce a truth value. A natively verified
negative result remains a correct report of that negative fact; the wrapper
does not turn it into a positive warrant. Null is retained as null, included in
the conservative `degraded_cues` path list, and not promoted to a native proof.

Within Q91, `engine.py` uses the checker's `--materialize` structural interpreter
as the trusted receipt-algebra implementation. The QP solver emits independent
primal/KKT or Farkas witnesses; the checker validates their equations and signs
without importing the solver. This architecture has one structural interpreter,
not two independently implemented receipt algebras. All checker invocations run
with `-I`, and the checker has no sibling imports.

Q83's A means equation truth in its explicitly declared native algebra. Q86
has no absorption-tier field, so its rank/PSD facts are not relabeled A. Q87's
finite ledger yields one actual A, L, E, and U law in the included four-tier
fixture. Q88's subject identities are not silently identified with passive
absorption. Q88 has false cue implications even in repaired layouts: repairing
observation adequacy does not make every previously named implication sound.
Both native wrappers and reader slices preserve those false flags.

The Q91 cost order is `[repair, visual, sequential]`. A native Q88 vector is
`[visual, sequential, coarse]`; the adapter maps it to `[0, visual, sequential]`
and retains coarse cost in the native report. The two coordinate systems are
never equated. Wrapper margins without a proved common interpretation are
`null`, with norm `none`; the Q83 metric slices separately recompute their
precise margins.

## 3. Registry entry using the real `EngineSpec` interface

Install the delivered Q91 root as `tools/engines/compositional_pipeline/` and
add this complete entry to `tools/dm.py`'s existing `REGISTRY` tuple:

```python
EngineSpec(
    name="compositional_pipeline",
    stage="Compositional Pipeline Verification",
    origin="Q91",
    rel_dir="engines/compositional_pipeline",
    entrypoint="engine.py",
    checker="checker.py",
    test_cmd=(sys.executable, "run_all.py"),
    optional_deps=(),
    summary="Exact typed receipt composition, pullbacks, repair squares, and interface-aware Pareto auditing",
),
```

The existing dispatcher already adds `-I` when running a checker and already
changes the working directory to the engine's directory. No new loader is
required. After installation, these commands use the actual dispatcher:

```sh
python3 tools/dm.py run compositional_pipeline -- upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 tools/dm.py check compositional_pipeline -- upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 tools/dm.py test compositional_pipeline
python3 tools/dm.py doctor
```

`doctor` computes `len(REGISTRY)`; no count constant needs changing. Installing
Q91 alone on the requested pin would give 32 registered engines. Installing it
on the actual Q86–Q88 integration pin would give 35. This document is a blueprint;
the canonical repository has not been modified.

## 4. Repair the actual `tools/pipeline.py` boundary

The pinned pipeline is not yet a Q91 receipt compiler. Its
`_scene_ledger_summary` reduces absorption to a count, and
`_pareto_nondominated` compares that count with rounded numerical margins.
Its `_to_fraction` accepts binary floating-point inputs, and geometric margin
output uses `sqrt(float(...))` and rounding. The same pipeline Git blob,
`3a0593d14508f8350130e56a3c632200f062c237`, is present at both recorded commits.
These facts are visible in the vendored original and its
[canonical source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/pipeline.py).

The integration must make the following changes at that boundary:

1. Preserve law identities and quantified scopes. Q59 ledger entries use
   `entry["law"]`, `entry["status"]`, and `entry["holds"]`. Q55's older ledger
   stores `absorbed` records with `law` and `scope`; its own identity key is the
   pair `(law, canonical(scope))`. The subject input digest must accompany those
   identities. If two engines use different scope encodings, keep their laws
   distinct until an explicit checked correspondence identifies them. Counts
   can remain display statistics.
2. Read exact coordinates with the same duplicate-key, numeric-type, and
   rational validation used for receipt inputs. Keep rounded drawing values
   outside the proof inputs. Preserve the original input, synthesized bundle,
   and isolated source-checker result in the adapter evidence.
3. Recompute exact margin metadata. The old preconditioned scalar is a
   Euclidean separation ratio, not Q83's normalized nearest-site radius.
   If preserving its ordering, use the exact rational squared ratio and label
   it `L2_squared`; for a nearest-site radius its squared value has the extra
   factor `1/4`. Squaring preserves order for nonnegative values, but does not
   authorize addition to an L-infinity margin. Alternatively declare and
   check a different exact norm explicitly. Missing margin stays `null`.
4. Construct a `q91.pipeline/1` document from validated stage inputs, explicit
   interface signatures, and the requested candidate catalog. Invoke
   `engine.py`, then the independent `checker.py -I` path, and record both the
   input digest and resulting receipt digest in the pipeline report.
5. Derive `joint_pareto_scene_ids` from the verified Q91 catalog. Use law-set
   inclusion, all declared cost coordinates, exact comparable margins, and
   strict improvement in at least one coordinate. Never substitute law counts
   for inclusion. `{L1,L2}` and `{L3}` are incomparable as law sets even though
   their cardinalities differ.
6. Retain all candidates until the interface-preserving replacement condition
   is established. Stage-local Pareto filtering can discard the only candidate
   compatible with a later stage. Q91's catalog audit must quantify the full
   declared pullback before certifying a global frontier. Missing feasible
   candidates cannot be repaired by calling an empty result globally optimal.
7. Preserve source-checker failure and every degraded-cue flag. The existing
   `--no-verify` option cannot manufacture `checked_by_kernel` provenance. An
   unverified native claim remains external attestation. A composed receipt
   may narrow scope but may not erase failed cue implications or upgrade E to A.

Ledger identity sources:
[Q55 carriers](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/substrate_synthesizer/carriers.py),
[Q59 ledger](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/engines/compositional_synthesizer/kernel.py),
[Q59 subject focus](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/dd41b101571c02448fd4307eaea5d9ef416ff061/tools/engines/compositional_synthesizer/engine.py).

The present archive supplies the exact Q91 core and genuine Q83/Q86/Q87/Q88
interoperability. It does not claim that the legacy Q55/Q59 pipeline has already
been migrated. Its vendored legacy files are reference evidence, not a modified
second implementation.

## 5. Audit boundary and offline replay

The zero-float, zero-`assert`, and zero-sibling-import claims concern the
delivered Q91 compiler/checker and their declared code inventory. Vendored
upstream reference files retain their original syntax. In particular the old
pipeline contains numerical display approximations. Editing those files to
make a source-wide statistic look better would destroy the recorded provenance.

Replay uses the Python standard library and local pinned files. It makes no
network request, sends no messages, pushes no commit, and requires no installed
copy of the canonical repository. The native source digests authenticate the
included bytes relative to the recorded pins; neither they nor a freeze
manifest are an external signature or an independent timestamp.
