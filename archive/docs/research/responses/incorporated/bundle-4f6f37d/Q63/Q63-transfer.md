# Q63 post-freeze transfer: transfer_01

## Result

**PASS.** The frozen analyzer produced an exact graph certificate for a fresh relabeling of `KG(5,2)` (the Petersen graph). The input JSON gives only neutral ID `transfer_01`, vertex count, and the complete edge list. The package checker and a checker copied with the certificate alone into an otherwise empty temporary directory both verified it under `python3 -I -B`, with no sibling imports. The independent audit also passed without importing Q63 production code. All 33 frozen file hashes and the manifest hash match before construction and after the runs. No production repairs were made.

| Quantity | Certified value | Independent evidence |
|---|---:|---|
| Vertices | 10 | Enumerated two-subsets of a five-element set |
| Edges | 15 | Enumerated disjoint subset pairs |
| Degree at each vertex | 3 | Complete adjacency lists |
| Connected | yes | Reachability from every vertex |
| Girth | 5 | 0 triangles, 0 four-cycles, 12 five-cycles |
| Diameter | 2 | All-pairs distances |
| Bipartite | no | Explicit five-cycles |
| Crossing number | 2 | Equal lower and upper bounds |
| Minimum orientable genus | 1 | Equal lower and upper bounds |
| Full graph automorphism order | 120 | Complete adjacency-preserving bijection search; equality with the induced S5 action |
| Plane-map Aut_vis order | 2 | Exact routes, rotation and outer-face preservation |
| Euclidean Aut_vis order of the rational plane drawing | 1 | Exact pairwise squared distances |
| Surface-map Aut_vis order of the torus map | 6 | Exact cyclic orders, allowing global orientation reversal |

All values in this table are reproduced by `independent_audit.py`; `independent-audit-recorded.json` gives the full results. `verified.json` is the frozen checker's result. The plane-map group is a subgroup of the selected surface-map group in this labeling; the intersection has order 2. This comparison uses the explicit permutation lists, not only their orders.

## Freeze and construction order

- Manifest creation recorded locally: `2026-11-30T23:57:11.841317+00:00`.
- First full hash check: `2026-11-30T23:57:56.257388+00:00`.
- Immediate preconstruction full hash check: `2026-11-30T23:58:47.248510+00:00`.
- Fresh seed generated: `2026-11-30T23:58:47.248798+00:00`.
- Input construction recorded: `2026-11-30T23:58:47.248855+00:00`.
- Final full hash check: `2026-12-01T00:03:42.897980+00:00`.

The manifest SHA-256 is `3413639d4d4098c05ebaa91725ffe7e62c69789336c9c0760c1c679d029ae598`. The unchanged standalone checker SHA-256 is `b28808352fbefaf6fdd4349caf7d968b95a39472b905206e2e9699805f7988ca`. These times are local process records; they are not an external timestamp authority. The parent task states that this graph had not been constructed or tested with this implementation before the freeze. This receipt establishes the recorded local order of operations, not prior ignorance of Petersen facts or absence of all unrecorded earlier work.

`construction.json` records all construction data. The 32-byte seed came from `secrets.token_bytes(32)` after the hash check:

```text
7f95499ce88fe3c749e28affbe51f0b8c10848c435dc9b79088eaabc6fc6b159
```

The recorded relabeling was generated with `random.Random(int.from_bytes(seed_bytes, 'big')).shuffle(list(range(10)))`. Its image list is:

```text
[1, 0, 8, 3, 9, 2, 4, 7, 5, 6]
```

Thus canonical subset index `i` maps to input vertex `permutation[i]`:

| Canonical index | Two-subset | Input vertex |
|---:|---|---:|
| 0 | {0,1} | 1 |
| 1 | {0,2} | 0 |
| 2 | {0,3} | 8 |
| 3 | {0,4} | 3 |
| 4 | {1,2} | 9 |
| 5 | {1,3} | 2 |
| 6 | {1,4} | 4 |
| 7 | {2,3} | 7 |
| 8 | {2,4} | 5 |
| 9 | {3,4} | 6 |

Two input vertices are adjacent exactly when the corresponding subsets are disjoint. No graph-name theorem lookup was invoked. The analyzer receives no subset names, Petersen name, expected crossing number, genus, or symmetry order.

## Lower bounds and explicit upper witnesses

The independent audit derives `n=10`, `m=15`, and `g=5`. The girth-deletion inequality gives

```text
cr(G) >= ceil(m - g(n-2)/(g-2))
      = ceil(15 - 5*8/3)
      = ceil(5/3) = 2.
```

Deleting at most one original edge per crossing gives a planar subgraph, and the planar girth inequality bounds its edge count. This is the mathematical lower-bound contract proved in the frozen `PROOFS.md` and recomputed here from the adjacency data. The certificate's two crossings are between original edge IDs `(0,10)` and `(3,9)`, namely `{0,2}` with `{4,7}`, and `{1,5}` with `{3,9}`. The planarization has 12 vertices, 19 edges, and 9 faces, so its Euler characteristic is 2. The audit verifies every route, strand alternation, all rational coordinates, all nonincident vertex/segment and segment/segment exclusions, global rotation, and the outer face `[0,6,9,8,4]`. This gives the upper bound 2 and therefore the exact crossing number 2.

For closed orientable cellular embeddings, the girth-Euler inequality gives

```text
h >= ceil((m(g-2)-g(n-2))/(2g))
  = ceil((15*3-5*8)/10)
  = ceil(1/2) = 1.
```

The supplied original-graph rotation has 10 vertices, 15 edges and 5 faces, so `10-15+5=0=2-2h` and `h=1`. This attains the lower bound. The independent audit also enumerates all `2^10=1024` oriented cyclic-order assignments for this cubic graph. It finds 40 genus-1, 664 genus-2 and 320 genus-3 assignments, counting simultaneous reversal separately. Each of the 40 genus-1 assignments has induced map-automorphism order 6. Thus 6 is the maximum order over minimum-genus orientable cellular embeddings under the declared ambient group. No plane symmetry optimum is asserted.

## Aut_vis scope

The full automorphism group acts on the 10 original vertices. Plane-map Aut_vis additionally preserves the original-edge routes, cyclic orders with one global orientation choice, and the selected unbounded face. Surface-map Aut_vis preserves the original-graph cyclic orders with one global orientation choice. Both permit global orientation reversal. Euclidean Aut_vis additionally preserves every squared distance between the 12 rational planarization points.

These are exact groups for the supplied witnesses. Their orders do not describe every drawing of this graph. The surface maximality assertion has the specific finite enumeration justification above. The independent automorphism routine uses incremental adjacency preservation, separately from the production distance-pruned implementation, and its complete result equals all 120 permutations induced by permuting the five ground elements.

## Insufficient budget boundary

The same input with crossing budget 1 returned exit 2 and:

```json
{"status":"UNKNOWN","reason":"no matching-crossing witness within the declared budget","crossing_lower_bound":2}
```

The full edge list remains in `budget1.json`. The standalone checker rejected that record with exit 1 and error `unsupported certificate kind or UNKNOWN search result`. This is the expected incomplete-search boundary: it does not promote an absent drawing into a certificate. Since the independently proved lower bound is 2, budget 1 cannot supply a matching upper witness.

## Executions, logs and isolation

The transfer runner was invoked as `python3 -I -B reports/transfer/run_transfer.py` from the package directory. It records the exact subprocess argument vectors, working directories, start and finish times, return codes, stdout/stderr files and hashes in `commands.json`. The independent audit replay has the same data in `independent-audit-command.json`. The first five subprocesses set `PYTHONDONTWRITEBYTECODE=1`; all production command lines also use `-B`. The checker command lines additionally use `-I`.

| Run | Start UTC | Finish UTC | Exit |
|---|---|---|---:|
| analyzer-budget4 | 2026-11-30T23:58:47.249326+00:00 | 2026-11-30T23:58:47.320085+00:00 | 0 |
| checker-package | 2026-11-30T23:58:47.320695+00:00 | 2026-11-30T23:58:47.388859+00:00 | 0 |
| checker-isolated | 2026-11-30T23:58:47.390046+00:00 | 2026-11-30T23:58:47.457151+00:00 | 0 |
| analyzer-budget1 | 2026-11-30T23:58:47.457857+00:00 | 2026-11-30T23:58:47.504810+00:00 | 2 |
| checker-budget1 | 2026-11-30T23:58:47.505178+00:00 | 2026-11-30T23:58:47.559332+00:00 | 1 |
| independent-audit | 2026-12-01T00:03:42.738324+00:00 | 2026-12-01T00:03:42.892164+00:00 | 0 |

The temporary directory is `/workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/isolated-hhiqvbg0`. Its complete file list before and after execution is `certificate.json`, `checker.py`; no other files were present. The copied files' hashes equal the originals. Its checker result reports `isolated_mode: true` and `sibling_imports: []`. `isolation.json` records these checks. Runtime: Python `3.12.14`; all execution and independent auditing use only its standard library.

### analyzer-budget4

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package`.

```sh
python3 -B analyzer.py --graph /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/input.json --crossing-budget 4 --output /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/certificate.json
```

stdout: `analyzer-budget4.stdout.txt`; stderr: `analyzer-budget4.stderr.txt`; exit: `0`.

### checker-package

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package`.

```sh
python3 -I -B checker.py /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/certificate.json --manifest /workspace/scratch/d2b74b2ad4fd/q63/package/freeze-manifest.json --output /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/verified.json
```

stdout: `checker-package.stdout.txt`; stderr: `checker-package.stderr.txt`; exit: `0`.

### checker-isolated

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/isolated-hhiqvbg0`.

```sh
python3 -I -B checker.py certificate.json
```

stdout: `checker-isolated.stdout.txt`; stderr: `checker-isolated.stderr.txt`; exit: `0`.

### analyzer-budget1

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package`.

```sh
python3 -B analyzer.py --graph /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/input.json --crossing-budget 1 --output /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/budget1.json
```

stdout: `analyzer-budget1.stdout.txt`; stderr: `analyzer-budget1.stderr.txt`; exit: `2`.

### checker-budget1

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package`.

```sh
python3 -I -B checker.py /workspace/scratch/d2b74b2ad4fd/q63/package/reports/transfer/budget1.json
```

stdout: `checker-budget1.stdout.txt`; stderr: `checker-budget1.stderr.txt`; exit: `1`.

### independent-audit

Working directory: `/workspace/scratch/d2b74b2ad4fd/q63/package`.

```sh
python3 -I -B reports/transfer/independent_audit.py
```

stdout: `independent-audit-recorded.json`; stderr: `independent-audit-recorded.stderr.txt`; exit: `0`.

## Limits

This is one operational post-freeze transfer from a specified graph construction, not an externally blinded experiment or evidence of prior ignorance. Random relabeling checks that success follows adjacency data rather than a supplied graph-name label; it does not make the graph family novel.

The frozen synthesizer supports `n<=16`, maximum degree at most 4, and crossing budget at most 4. It searches upper witnesses in which each crossed original edge participates in at most one crossing, and requires the computed girth-Euler genus lower bound to be attained. A failure in those bounded searches is reported as `UNKNOWN`. Success here proves the stated minima because independently checked lower and upper witnesses agree. It does not prove completeness for arbitrary graphs or arbitrary drawings. This graph-only transfer makes no additional spatial-embedding, incidence, or braid claim.

The isolated checker is operationally self-contained; the producer and the checker use the same declared proof contract and share verifier-source ancestry. The separate audit supplies an additional implementation with no production imports, not an external formal proof assistant. Every resulting claim and its scope are in `receipt.json`, and artifact hashes are in `SHA256SUMS`.

## Replay

The recorded certificate and input are sufficient for deterministic replay without drawing a new seed. From the package directory, rerun the budget-4 analyzer and checker commands above with fresh output paths, or run `python3 -I -B reports/transfer/independent_audit.py`. The one-shot transfer runner uses exclusive creation for provenance files, so replay should use the explicit commands rather than overwrite this receipt's provenance.
