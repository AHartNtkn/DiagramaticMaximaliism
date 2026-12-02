# Blind post-freeze holdout: first-attempt observation report

## Result

The frozen compiler accepted the first selected World 4 input on its first and only construction attempt. The standalone copied checker accepted the resulting receipt in an isolated directory. Both commands returned exit status **0**. All **43 of 43** mathematical expectations recorded before compilation matched the result. All **68** frozen path digests matched the freeze manifest immediately before and after the attempt. The manifest bytes also remained unchanged.

This report records the completed experiment. It changes no implementation, schema, proof, or pre-freeze evidence.

## Selection and chronology

The independently dispatched selector read `HOLDOUT-PROTOCOL.md`, `SCHEMA.md`, the generic `engine.py` and relevant generic `checker.py` functions, and the freeze manifest. It did not inspect a development world input, development receipt, native interoperability input, or fixture generator. Reading frozen paths as opaque bytes for mandatory SHA-256 checks did not inspect their content.

The selected subject is **a cyclic phase quotient with clipped two-channel telemetry and a first-coordinate display**. The finite interface eligibility and catalog penalties below are explicitly declared mathematical design data; they do not assert physical performance.

- Manifest creation preceded dispatch, with the supplied manifest identity checked before selection.
- Fresh selection time: `2026-12-02T00:14:18.799197+00:00`.
- Expectations recorded before compilation: `2026-12-02T00:19:36.565306+00:00`.
- First compiler attempt started: `2026-12-02T00:20:05.466649+00:00`.
- Isolated verification finished: `2026-12-02T00:20:05.622077+00:00`.
- No input revision, compiler retry, checker dry run, or frozen-file edit occurred.

Fresh `os.urandom(32)` seed:

```text
fda0e9f0a28596214772af8f3556756531427155add532080e0d52daf603fc8b
```

`holdout/selection.json` preserves the exact byte-to-parameter formulas. The resulting parameters were:

| Parameter | Value | Declared role |
|---|---:|---|
| Coarse modulus | 4 | Quotient phase labels |
| Fine factor | 2 | Fine modulus is 8 |
| a | 6 | First coordinate upper bound |
| b | 13/5 | Second coordinate upper bound |
| r | 4/5 | First-coordinate excess above a |
| s | 1/3 | Second-coordinate excess above b |
| wx | 1/4 | First-coordinate quadratic weight |
| wy | 4/3 | Second-coordinate quadratic weight |
| d | 2 | Metric-site and catalog-margin unit |
| t | 1/3 | Catalog penalty unit |

## Declared expectations and observed mathematics

Every expected value below was recorded in `holdout/expectations.json` before the compiler was invoked. `holdout/attempt-1.json` records each JSON path, expected value, observed value, and pass result.

### 1. Finite algebra and quotient

The finite algebra has sorts Fine = 0 through 7 and Coarse = 0 through 3. The declared operations are addition modulo the respective modulus, quotient q(i) = i mod 4, and section s(j) = j. Its output size is 8 + 4 = **12**.

The checker classified fine associativity, quotient homomorphism, and q after s = identity as **A**. It classified section additivity as **U**, with first lexicographic counterexample **(1,3)**: s(1 + 3 mod 4) = 0, while s(1) + s(3) mod 8 = 4. This negative mathematical result was expected; the receipt correctly reports the failed equation.

The finite square uses translation by 2 on both phase sorts. All eight equations q(i + 2 mod 8) = q(i) + 2 mod 4 hold, and the recorded square status is **commutes** over its entire declared finite domain.

### 2. Weighted polyhedral repair and reader binding

The repair region is [0,6] × [0,13/5], the query is **(34/5,44/15)**, and the weight vector is **(1/4,4/3)**. The observed unique repaired point is **(6,13/5)**. In the declared inequality row order, the KKT multipliers are **(0,2/5,0,8/9)**. The exact added repair penalty is:

```text
(1/4)(4/5)^2 + (4/3)(1/3)^2 = 208/675.
```

All four nontrivial rectangle inequalities retain tier **E**. No composition promotes them to A.

The reader's `data.point` was an explicit null slot, filled by its declared binding to `clip.output.point`. Its affine map is the first-coordinate projection, so its output point is **(6)**. The eight state observations equal the requested quotient-class task values. Adequacy holds, the zero-class cue is sound, and its degraded-cue list is empty.

Its separately declared metric sites are 0, 2, and 6, labeled idle, active, and active. The minimum unequal-label distance is 2; at scale 1 its exact L-infinity margin is **1**. That certificate concerns these metric sites.

The SERIES result costs are **(208/675,3,1)**. Its composite margin is null because not every child declares a metric margin. All five receipts have checked kernel provenance; none uses external attestation.

### 3. Actual nontrivial pullback

The finite coupling has domains with 2, 3, and 2 values:

| Domain | Ordered values |
|---|---|
| phase-size | 12; 13 |
| telemetry | (6,13/5); (0,13/5); (6,0) |
| visible | (6); (0) |

The first seam maps phase-size values to active or parked and maps telemetry values to active, parked, active. This is declared interface eligibility. The second seam maps telemetry to its first coordinate and compares that value with the visible coordinate.

Exactly **3 of 12** Cartesian assignments satisfy both seams:

```text
(0,0,0), (0,2,0), (1,1,1).
```

The `live-configuration` PULLBACK binds the **actual** algebra output size 12, actual repaired point (6,13/5), and actual bound reader point (6) to assignment **(0,0,0)**. Every child and every domain has an explicit checked binding. Its cost vector is **(208/675,3,2)**.

### 4. Universal synchronization and an exact noncommutation defect

The rectangle projection square reports **commutes for all rational inputs (real completion)**. Its sufficient hypotheses are a diagonal metric and coordinate-separated constraint rows. All three declared probes agree. Both the SERIES and PULLBACK synchronization records name this same repair region, metric, and directly bound first-coordinate reader.

A separate coupled-budget region uses x ≥ 0, y ≥ 0, x + y ≤ 6 with the same weights. At query **(6,6)**, its certified ambient repair is **(18/19,96/19)** and its active-row multiplier is **48/19**. The projected legal set is [0,6], so repairing the projected query leaves 6 unchanged. The exact observed defect is:

```text
pi(rho(6,6)) - rho_projected(pi(6,6))
  = 18/19 - 6
  = -96/19.
```

That defect square is analysis evidence and is not used to satisfy a synchronization declaration.

### 5. Exhaustive joint Pareto frontier and pruning comparison

The catalog declares four first-stage and three second-stage designs. Interface equality retains **6 of 12** candidate pairs. Joint laws are set unions, costs add coordinatewise, and margin is the minimum.

The exact joint Pareto frontier has **four** rows:

| First stage / second stage | Laws | Cost vector | Margin |
|---|---|---|---:|
| blue-basic / blue-decoder | decode, phase-class | (2/3,1/3,1/3) | 4 |
| blue-basic / blue-checked | checksum, decode, phase-class | (2/3,1,1/3) | 4 |
| blue-enriched / blue-decoder | decode, phase-class, status | (1,0,1/3) | 4 |
| blue-enriched / blue-checked | checksum, decode, phase-class, status | (1,2/3,1/3) | 6 |

Both red joint rows are dominated. Unrestricted first-stage pruning retains red-fast and blue-enriched, removes blue-basic, and loses exactly **two** global frontier objective vectors: those of the two blue-basic continuations. Pruning only among identical interfaces removes red-slow, retains red-fast, blue-basic, and blue-enriched, and reproduces **all four** exact global frontier objective vectors. The reported `safe_objectives_equal` is true.

These catalog rows are an explicit finite design model. They are not implicit references to atomic receipt costs or an empirical latency model.

## Commands and preserved evidence

The sole compiler command, from the frozen package directory, was:

```sh
python3 -B engine.py holdout/input.json holdout/receipt.json
```

Its complete stdout was:

```json
{"compiled":true,"receipts":5,"root_sha256":"6aca7c6937d3d37ff44b89e51bfe8ad952fca0115440cee0a1a9dcca2106043a"}
```

The isolated directory had exactly `checker.py`, `input.json`, and `receipt.json` before and after checking. The copied checker SHA-256 was `23bf647f9c7dc802c7d3d32ef4cc9f1be72db77224240fd9830754144171cfb0`. Its command was:

```sh
python3 -I -B checker.py input.json receipt.json
```

Its complete stdout was:

```json
{"accepted":true,"checked_by_kernel":5,"external_attested":0,"input_sha256":"97f2945285a60c87696f6431be3bdd5e3ec1917c56ca8cd9d714fed0cac5f8c2","receipts":5,"root_sha256":"6aca7c6937d3d37ff44b89e51bfe8ad952fca0115440cee0a1a9dcca2106043a","schema":"q91.verification/1"}
```

Both stderr streams were empty. The attempt record preserves the exact commands, working directories, exit statuses, output streams, timestamps, all 43 comparison results, and both complete frozen path-to-digest maps.

| Digest | SHA-256 |
|---|---|
| Freeze manifest bytes | `9cb36ce6b29dc01de1205d3cac10cfeb01a59c3889f6b5b05b4e767a3bf6d0fe` |
| Canonical input | `97f2945285a60c87696f6431be3bdd5e3ec1917c56ca8cd9d714fed0cac5f8c2` |
| Preserved first-attempt receipt root | `6aca7c6937d3d37ff44b89e51bfe8ad952fca0115440cee0a1a9dcca2106043a` |
| Precompiled expectations file bytes | `edbf3e4552fa5587c8679116dbd0e64a7d737b315f5b8fae14227b73a8defa42` |
| First-attempt receipt file bytes | `238dcad7e55a3c00d35ce826821b472bc7b880232ba18ce45b8bb37c345d5ba8` |

The receipt root was additionally recomputed directly from the canonical bundle after removing `root_sha256`, and it matched. Canonical input hashing used sorted keys, compact separators, UTF-8, and `ensure_ascii=False`.

## Scope of the experiment

This result establishes first-attempt transfer to the selected subject under the recorded within-session protocol, with the frozen source bytes unchanged. The self-issued manifest and session timestamps are not an independently authenticated timestamp or an external proof of novelty. Later `run_all.py --require-holdout` execution is replay of this preserved experiment; it cannot replace its first-attempt record.
