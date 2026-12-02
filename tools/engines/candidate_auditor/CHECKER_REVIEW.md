# Standalone verifier review

## Acceptance rule

`checker.py INPUT REPORT` reads the original declaration, recomputes the entire `q100.audit/1` report, and compares canonical JSON encodings. It accepts only complete agreement, including the input digest, every diagnostic, all witnesses, every quality coordinate, and every comparison. It does not select a subset of producer claims to check.

Canonical comparison is type-sensitive: `true` and `1` have different encodings even though Python value equality would equate them. Extra fields, absent fields, altered array order, changed rational strings, modified state indices, and omitted unfavorable findings therefore fail. Duplicate JSON keys, numeric fractions or exponents, and non-finite JSON numbers are rejected during parsing. Rational strings must have their specified reduced encoding.

The production checker has no runtime dependency on `engine.py` or any other project file. It runs under `python3 -I -O`. Its imports are `collections`, `fractions`, `hashlib`, `itertools`, `json`, `pathlib`, `re`, and `sys`. Its source has no `assert` statements, floating-point literals, `float` calls, `eval`, `exec`, dynamic imports, or dispatch on candidate/domain identifiers. The normal and optimized interpreters use the same explicit validation branches.

## Implementation independence and code reuse

This is **not a clean-room implementation**. These sections were adapted from the producer source:

- JSON validation, expression typing and exact rational evaluation;
- Cartesian enumeration, coverage, enforcement pipelines and law tiers;
- command execution, view repair, lens laws, symmetry actions, stabilizers and orbit obligations;
- conditioning formulas, modality adequacy, quality coordinates and Pareto comparison;
- report construction, encoding and canonical input hashing.

The shared source is copied into the standalone checker; it is not imported at runtime. This prevents the producer from supplying evidence that escapes recomputation, but a defect in reused semantic logic can affect both programs identically. Agreement between them alone is consequently insufficient to establish that the specified mathematics was implemented correctly. Literal expected results, exhaustive small-model comparisons, source review and the proofs supply additional evidence.

The following computations were written separately for the checker:

| Computation | Producer | Checker |
| --- | --- | --- |
| Successful ordinary reachability and shortest words | Breadth-first search from each source | Floyd–Warshall distances, then distance-decreasing lexicographic reconstruction |
| Full ordinary/coupled trace equivalence | Product-state distinguishing search | Successive partition refinement by observation/status/successor class |
| Shortest distinguishing words | Breadth-first search over ordered state pairs | A least-distinguishing-depth fixed point on unordered pairs, then lexicographic reconstruction |
| Invariant atoms and observable invariant atoms | Union/find | Symmetric Boolean transitive closure |
| Inclusion-minimal cue certificates | Subsets in increasing cardinality, excluding supersets of established certificates | Bit-mask hitting-set tests against every wrong-task state, followed by one-bit-removal minimality tests |
| True cue availability from raw observation | Quantification over equal-observation states for each cue | Intersection of cue truth sets over each observation equivalence class |

The trace partition and distinguishing-depth algorithms also cross-check each other within the production verifier: two states have the same final partition class exactly when their distinguishing word is absent.

## Why the independent algorithms verify the required claims

For ordinary reachability, Floyd–Warshall computes the minimum successful-command count for every ordered pair. Reconstructing a word always decreases that count by one. Choosing the first eligible command in lexical order gives the first word among all shortest words. This supplies cue refutations, base-return witnesses and the reachability side of E0/E1 certificates, as well as the complete reachable-state sets.

Trace partition refinement starts with equality of the initial observation. Each refinement requires equal statuses and successor classes for every command. A stable partition preserves every finite visible trace by induction on word length. A separation at a finite refinement depth gives a finite distinguishing word. The independent depth recurrence gives depth zero for unequal observations and otherwise takes the minimum of one for an immediate status difference or one plus a successor-pair depth. Thus it handles status-only distinctions and verifies the shortest-word obligation separately from partition construction.

For a legal state, a selected set of true cues certifies its task precisely when every wrong-task state lacks at least one selected cue. The checker tests this as a bit-mask intersection. The certification property is upward closed, so a certifying subset is inclusion-minimal exactly when removing each of its selected cues destroys certification. This computes every minimal subset, including the empty subset when all legal states have the same task.

Catalogue membership alone does not establish that the actual observation reveals a cue. At a state, the verifier intersects the true-cue sets of every state with the same observation. It retains precisely those catalogue-minimal certificates whose cues belong to that intersection. This filtering is exact because every subset of an available cue set is available: a raw-minimal certificate must also be catalogue-minimal. Global cue factorization, its complete failed equal-observation pairs, local `Unavailable` classifications, raw certificates and the `cue_access_sound` comparison coordinate are checked separately. The declared observation and E0–E3 partitions do not change when an audit predicate reads a hidden state coordinate.

## Reproducible checks completed before freeze

Run the independent-algorithm tests with:

```sh
python3 -I -O checker_algorithms_test.py
```

The delivered test runner completed these exhaustive comparisons:

| Test family | Number checked | Compared results |
| --- | ---: | --- |
| One-command abstract deterministic transition systems with one to three states, binary observations and `ok`/`refused` statuses | 1,796 | Every ordered source pair; exact shortest successful words; trace partitions; least distinguishing words against direct finite-word enumeration |
| Two-command, three-state deterministic systems with binary observations | 5,832 | Exact shortest successful words, trace partitions and distinguishing words against direct finite-word enumeration |
| Three-state, three-cue declarations with binary task answers, crossed with all five observation equivalence partitions | 20,480 | Catalogue and raw minimal certificates; all cue reports; local raw availability/classification; failed observation pairs; global cue-access soundness |

The cue family includes all 4,096 cue/task truth assignments for each of the five observation partitions. It checks the new raw-observation fields against literal truth-table calculations as well as comparing the producer and checker.

The one-command family tests the graph routines on arbitrary deterministic status-labelled transitions. The candidate interpreter imposes the additional rule that refused commands retain the source state.

All five public probe inputs were also accepted using freshly produced reports from a temporary directory holding only a copied `checker.py`, the input and the report. Both programs ran under `-I -O` for that check. The public probe runner separately verifies 504 literal expectations across five bundles, nine candidates and four comparisons; its results and hashes are recorded in `reports/public_probe_results.json`.

Additional replay commands are:

```sh
python3 -I -O checker.py --self-test
python3 -I -O test_suite.py
python3 -I -O test_probes.py
python3 -I -O forgery_suite.py
```

`--self-test` checks literal shortest-path, status-only distinction, rational-encoding and type-sensitive-comparison cases. It is intentionally smaller than the delivered regression and forgery suites. Final suite counts are recorded by the project verification results; this note does not substitute its small internal sanity check for those suites.

## Semantic conditions reviewed

The source review checked strict Boolean/rational separation, integer coordinate indices, variable scopes, missing repairs, empty legal sets, preservation of legal states by retractions, runtime lookup paths, successful-edge reachability, complete cue/start refutation searches, cue factorization through the actual observation, null lens results, symmetry descent, exact rational rounding, signed Voronoi margins and unavailable comparison coordinates.

Two distinct symmetry obligations are enforced. First, an orbit selector must satisfy all transported admissibility requirements; checking only the source-pair stabilizer is insufficient when anchors do not transport. Second, existence of a selector does not imply that the declared repaired put is equivariant. The report therefore checks every equation `g put(x,t) = put(g x,g t)` over legal sources, legal view targets and the view-descending subgroup, with either undefined side counted as a failure. Synchronization soundness requires these checks as well as the view, lens and actual-edit obligations.

## Limits of the conclusion

An accepted report establishes the recomputed finite declaration, subject to the implementation boundary above. It does not establish that an external application implements the declaration, that a lookup-free expression was not derived from a table, that finite base returns are continuous holonomy, that finite edge cuts are topological singularities, or that no candidate outside the submitted menu dominates an alternative. These distinctions are part of the specified claim, not assumptions inferred from successful execution.

The blind holdout is generated after freezing the four designated files. This review and its exhaustive tests were prepared before that generation and make no claim of having inspected the unseen holdout.
