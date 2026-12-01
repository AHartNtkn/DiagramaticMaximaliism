# Q63 schema, executable interfaces, and trusted premises

## 1. Runtime and commands

The delivered Python programs require only the standard library. Verification was performed with Python 3.12. Every numerical certificate uses integers, canonical rational strings, or the explicitly declared quadratic field Q(sqrt(3)); no floating-point heuristic participates in a mathematical decision.

```sh
python3 -m unittest discover -v
python3 analyzer.py --output reports/rebuilt-training.json
python3 -I checker.py reports/rebuilt-training.json
python3 -I checker.py --manifest freeze-manifest.json
python3 gallery.py --data-dir . --output gallery.html
```

`python3 -I checker.py` without a positional path checks `reports/training.json` relative to the checker file. The checker can be copied by itself into an empty directory and passed an absolute certificate path. It imports no producer or sibling module. `build_checker.py` assembles the seven audited source sections into the delivered standalone file; rebuilding is unnecessary for verification.

Generic graph input is a JSON dictionary with integer `n`, undirected `edges` as distinct pairs of vertex indices, optional integral `vertex_colors`, and optional `id`:

```json
{"id":"triangle","n":3,"edges":[[0,1],[0,2],[1,2]]}
```

```sh
python3 analyzer.py --graph input.json --crossing-budget 4 --output report.json
python3 -I checker.py report.json
```

The generic producer accepts a connected simple graph. Its bounded proof vocabulary may return `UNKNOWN` and exit 2. The checker rejects `UNKNOWN` as a proof certificate. A successful graph certificate certifies equal crossing/genus upper and lower bounds. A syntactically valid graph is not promised to fall inside the producer's successful search fragment.

The standalone domain producers and tests are also runnable:

```sh
python3 -I graph_generate.py --output graph-rebuilt.json
python3 incidence_generate.py --output incidence-rebuilt.json
python3 braid_generate.py --output braid-rebuilt.json
python3 -I test_graph_certificates.py
python3 -I test_incidence.py
python3 -I test_braid.py
python3 -I test_integration.py
```

## 2. JSON parsing and status

The checker rejects duplicate dictionary keys, floats, NaN, and Infinity at parsing. Domain schemas distinguish Boolean flags from integer counts and permutation entries. Canonical rational strings have positive denominators and no reducible fraction spelling. The optional quadratic coordinate encoding is detailed in the incidence section.

Successful top-level output has `status: "VERIFIED"`, the recomputed conclusions, `isolated_mode`, and the observed `sibling_imports` list. The last list must be empty. Failure returns exit 1 and a JSON error with `status: "REJECTED"`. A verifier exception is not a mathematical impossibility certificate.

## 3. Integrated bundle

`reports/training.json` has schema `q63.bundle.v1` and exactly these fields:

| Field | Meaning and verification |
|---|---|
| `schema` | Exact schema identifier. |
| `incidence` | Fano, AG(2,3), Pappus and Desargues records, in that order. Positive/negative incidence, coordinate equations, finite-field identifications, obstructions, symmetries and intersection counts are recomputed. |
| `graphs` | K4, K5, K3,3, Heawood and Möbius–Kantor records. Graph identities, rotations, exact rational drawings, upper/lower bounds and visual groups are checked. |
| `braids` | Complete `q63-braid-v1` section described below. |
| `levi_bridge` | `point_vertices` and `block_vertices` are disjoint, jointly bijective maps onto the Heawood vertices, preserving their point/line colors. Every reconstructed incidence edge must equal the verified graph edge set. |
| `readers` | One row per Fano realization, with two 49-case workloads. Numeric probe outcomes and mathematical answers are derived from the verified coordinates/incidence; exact optimal reading costs are replayed. |
| `spatial_graphs` | Moment-curve straight-segment R3 drawings of each same graph. Vertex i must be exactly (i,i²,i³); every edge must equal its source edge. |
| `finite_protocols` | Explicit finite state/move/query families for decomposition and task-dependent warrants. They are finite mathematical input models, not inferred real-world scene semantics. |
| `fano_motion` | Exact parameterized five-to-three motion and triangle-family/sector lower-bound theorem instantiations. |
| `comparisons` | Seven finite-catalogue Pareto comparisons. Every metric/law/group/source field is regenerated from the verified domain records before frontier arithmetic is checked. |

The standalone checker also accepts a single graph certificate, a single incidence certificate, or the standalone braid section. Domain record names are not accepted as substitutes for mathematical witnesses.

## 4. Finite protocols

A protocol certificate has `id`, `model`, and `result`. The model fields are:

| Field | Type / exact interpretation |
|---|---|
| `states` | Nonempty list of records `{id, semantic, burden, answer, cues}`. `id` and `semantic` are strings, `burden` a nonnegative integer, and `cues` a fixed-length Boolean vector. Equality of semantic strings is the declared finite decoder. |
| `moves` | Directed pairs of state IDs. Every pair must preserve the semantic string. Reflexive/transitive closure is computed, not supplied. |
| `edits` | Pairs of valid state IDs whose sensitivity is tested. These are probes, not asserted legal moves. |
| `scalar_probes` | Numeric/outcome columns, one entry per state. Finite-model columns are explicit input; geometric reader columns are derived and bound separately. |
| `spatial_probes` | Additional outcome columns. Their domain-independent geometric semantics is verified for the Fano reader instances. |
| `target` | A declared state ID used for positive-cue warrant classification. |

The result records, for every state, `fiber_minimum`, `sector_minimum`, `sector_gap`, `removable_excess`, and a checked `path_to_minimum`. It also records Boolean `edits`, all `minimal_certificates` as cue-index sets, the `warrant` vector, and `reader: {scalar, scalar_plus_spatial}`. A reader value `null` means unanswerable with the given catalogue. Answer/observation equality is canonical typed JSON equality: dictionaries ignore key insertion order, while Boolean false, integer 0 and string "0" are distinct declared outcomes. Geometry-derived records must match their typed source values exactly, preventing such alternative encodings from supplying an extra observation channel.

The producer computes reachability by graph search; the checker uses transitive closure. Sufficient/minimal certificates are independently enumerated. Both reader implementations solve the proved Bellman recurrence using different finite-subset encodings.

## 5. Fano motion

`fano_motion` records the rational interval `["2/5","1/2"]`, endpoint parameters/coordinates, and `positive_polynomials`. For each polynomial the certificate gives its power coefficients and Bernstein coefficients. The verifier checks strictly positive rational Bernstein coefficients and equality at degree+1 distinct rational points; this proves the polynomial identity and positivity throughout the interval.

Endpoint coordinates/circle coefficients must equal the already verified incidence realizations. The two-crossing lower witness uses parameter `"5/6"`. The count tuple is `[2,1,2]`: triangle-family minimum, reachable-sector gap of the midpoint drawing, and removable excess. The global lower bound is restricted to the explicitly stated triangle/internal-cevian family; the schema does not assert an unrestricted mixed-chart minimum.

## 6. Pareto schema and scopes

Each comparison has `id`, `subject`, `cost_axes`, `candidates`, and `frontier`. Every candidate has `id`, exact rational/nonnegative integer `costs`, a list `laws`, a complete finite subgroup `symmetries` as permutations in a common action, and a `source` record naming the verified data and its ambient symmetry group.

The verifier checks permutation validity, identity and closure, compares actual subgroup inclusion, and recomputes strict nondominance. It also reconstructs every integrated candidate from source certificates. Subgroup order is only a report label. Static graph/incidence rows have no declared native subject-operation package and therefore use `laws: []`. Braid rows obtain their A-law sets from the verified ledger.

Fano direct-view symmetry uses Euclidean isometries; Levi symmetry uses typed cellular-map homeomorphisms, transported through the verified Levi bridge. These are distinct declared G choices. All subject permutations act on the same seven named Fano points. Graph plane-map groups preserve the unbounded face; surface-map groups do not select a distinguished face. K4's surface candidate is a sphere embedding, which explains its additional symmetries.

Each media comparison concerns the explicitly submitted candidates. Costs omitted from its vector are not silently optimized: graph bending, metric surface geometry, chart navigation and empirical perception have no asserted optimum.

## 7. Freeze and transfer

`freeze.py` refuses to overwrite an existing `freeze-manifest.json`. The manifest has schema `q63.freeze.v1`, a local UTC creation-time record, the declared freeze scope/policy, and a map from package-relative paths to SHA-256 digests. It freezes executable code, tests, training inputs, the gallery, and the consolidated proof/schema/vocabulary. It cannot hash itself; the final resolution and transfer receipt record its digest.

`checker.py --manifest freeze-manifest.json` verifies every listed file. Manifest paths cannot escape the package directory. Final run logs, the subsequently supplied transfer input/report, and `Q63-resolution.md` are outside the frozen set so results can be recorded without changing executable bytes. A copied verifier in an empty directory is separately replayed against the explicit training and transfer certificates.

The transfer is operationally held out: no input instance is constructed or tested by the producers before freeze; a separate agent supplies a fresh relabeling after freeze. The report distinguishes this from independent third-party timestamping and from ignorance of a known mathematical graph. No frozen code repair is permitted to make the held-out case pass.

## 8. Trusted mathematical base and limitations

The checker proves finite instances conditional on the mathematical results written in `PROOFS.md`: Sylvester–Gallai, Artin faithfulness, the rotation-system realization theorem, elementary planar Euler inequalities, the exhaustive drawing-search completeness lemmas, exact field arithmetic, and the explicitly proved Fano family theorem. The executable/CPython implementation is part of the trusted base. It is not a kernel-checked formal proof.

In particular, the package does not claim a complete arbitrary oriented-matroid realizer, arbitrary algebraic-number support, general knot/virtual-braid equivalence, arbitrary-surface genus minimization outside its certified bounds, minimum bend counts, or a frontier over all mathematically possible media. These are explicit capability boundaries; no unsupported value is used as an exact zero or as an obstruction in the delivered comparisons.

The following sections include the complete domain schemas.


---

# Complete braid certificate schema: q63-braid-v1

This section specifies the JSON accepted by **verify_braid(c)** in [braid_verify_fragment.py](braid_verify_fragment.py), as produced by [braid_generate.py](braid_generate.py). The complete control report is [braid_data.json](braid_data.json). The mathematical justification is in [BRAID_PROOFS_NOTES.md](BRAID_PROOFS_NOTES.md).

## 1. Top-level record and primitive types

The braid section is a JSON record with exactly the following ten fields. Unknown or missing top-level fields are rejected.

| Field | Type | Meaning |
|---|---|---|
| schema | string | Exactly "q63-braid-v1". |
| artin_convention | fixed record | The eight literal conventions in §2. |
| contracts | ordered array of two fixed records | Planar and spatial native interfaces in §3. |
| law_ledger | ordered array of fourteen fixed records | Three laws and four evaluator queries for each medium, in §4. |
| examples | nonempty array of Example records | Artin/Burau computations, singleton edit probes, and crossing bounds. |
| rewrites | nonempty array of Rewrite records | Context-preserving local or native move witnesses. |
| permutation_controls | nonempty array of Permutation records | The quotient decoder to \(S_n\) and exact minimal adjacent-swap words. |
| closure_linking | nonempty array of Closure records | Standard oriented closure cycle partitions and pairwise linking matrices. |
| counterexamples | array of exactly four fixed records | The counterexamples in §10; their order is immaterial. |
| boundaries | fixed record | The exact supported/unsupported claims in §11. |

In each of the four variable control arrays, **id** is a string unique within that array. Additional well-formed records are permitted, subject to the mandatory controls below. Their fields and claims are checked independently; identifiers do not exempt records from validation.

The following types are used throughout:

| Type | Exact encoding |
|---|---|
| StrandCount | JSON integer \(n\ge2\). |
| Word(n) | JSON array of integers \(a\) satisfying \(1\le |a|<n\). The letter \(a\) denotes \(\sigma_{|a|}^{\operatorname{sgn}(a)}\). The empty array denotes the identity. |
| FreeWord(n) | Array of nonzero integers of absolute value at most \(n\), denoting letters \(x_i^{\pm1}\). Reported images must equal the freely reduced computed words. |
| ArtinImages(n) | Array of \(n\) FreeWord(n) values, in basis order \(x_1,\ldots,x_n\). |
| Permutation(n) | Array of length \(n\) listing each integer \(1,\ldots,n\) once. Entry \(j-1\) is the original top-strand label arriving at bottom slot \(j\). |
| LaurentPolynomial | JSON map from canonical decimal exponent strings to nonzero integer coefficients. For example, {"0":1,"1":-1} denotes \(1-t\); {} denotes zero. |
| BurauMatrix(n) | \(n\)-by-\(n\) array of LaurentPolynomial values. |
| Offset | Zero-based integer position in the current braid word; insertion can occur at its final boundary. |
| Boolean | JSON true or false. It is not interchangeable with integer 1 or 0. |

All arithmetic is integral. The checker compares computed data with type-sensitive recursive equality, so integer assertions cannot be replaced by floating-point values or booleans. Zero Laurent coefficients, noncanonical exponent strings, unreduced free words, or incorrectly shaped matrices fail exact comparison with the computed values.

## 2. Fixed Artin and drawing conventions

The **artin_convention** record must equal:

~~~json
{
  "word_order": "left_to_right_top_to_bottom",
  "positive_overstrand": "right_incoming_strand",
  "positive_action": "x_i->x_(i+1); x_(i+1)->x_(i+1)^-1 x_i x_(i+1)",
  "composition": "rho(a1...ak)=rho(a1) o ... o rho(ak); rightmost acts first",
  "permutation": "bottom_slot_to_top_label",
  "closure": "standard_oriented_braid_closure",
  "burau_positive_block": "[[1-t,t],[1,0]] over Z[t,t^-1]",
  "burau_json": "matrix of exponent-string to nonzero integer coefficient maps"
}
~~~

For positive \(\sigma_i\), the incoming right strand passes over the incoming left strand. A negative letter reverses the assignment. The free-group action fixes every \(x_j\) with \(j\ne i,i+1\). The inverse action sends \(x_i\) to \(x_i x_{i+1}x_i^{-1}\) and \(x_{i+1}\) to \(x_i\).

The unreduced Burau generator is the identity outside the specified two-by-two block. Its inverse block is \(\left(\begin{smallmatrix}0&1\\t^{-1}&1-t^{-1}\end{smallmatrix}\right)\). Matrices multiply in word order without numerical specialization.

## 3. Fixed native-interface records

Both **contracts** records have exactly the fields **id**, **ambient**, **native_word_rules**, **local_rules**, **external_complete_equality**, and **equal_height_disjoint_crossings_allowed**.

Their order and values are fixed:

| Field | First record | Second record |
|---|---|---|
| id | plane_signed_projection | spatial_geometric_braid |
| ambient | boundary-fixed orientation-preserving planar ambient isotopy of signed strand diagrams | boundary-fixed isotopy through disjoint height-monotone strands in D2 times [0,1] |
| native_word_rules | ["far_commute"] | ["far_commute","r2_insert","r2_delete","r3"] |
| local_rules | ["r2_insert","r2_delete","r3"] | [] |
| external_complete_equality | faithful_Artin_free_group_action | faithful_Artin_free_group_action |
| equal_height_disjoint_crossings_allowed | true | true |

These strings name the contracts being checked. Altering the claimed ambient equivalence, adding R3 as a planar native rule, or changing the allowed rule lists is rejected. The checker does not infer a native interface from an image.

## 4. Fixed law and evaluator ledger

There are seven rows for **plane_signed_projection**, followed by seven rows for **spatial_geometric_braid**. Within each group, the order is the three law rows, the three ordinary evaluator rows, then the Burau row.

A law row has exactly **medium**, **law**, and **tier**:

| law | Planar tier | Spatial tier |
|---|---|---|
| far_commutativity | A | A |
| inverse_cancellation | L | A |
| Artin_R3 | L | A |

An ordinary evaluator row has exactly **medium**, **query**, **tier**, and **complete_braid_invariant**. Its tier is E in both media:

| query | complete_braid_invariant |
|---|---|
| writhe | false |
| closure_pairwise_linking | false |
| braid_equality_Artin_action | true |

The Burau evaluator row instead has exactly **medium**, **query**, **tier**, and **completeness_claim**, with values "unreduced_Burau_Laurent_matrix", "E", and "not_used_to_decide_braid_equality" in the last three fields.

The E rows describe evaluator packages. They do not reclassify a known local law as E merely because an evaluator can also check it. Burau computation is supported without using Burau equality as a complete braid-equality decision.

## 5. Example records

Every **examples** entry has exactly these fields:

| Field | Type | Checked meaning |
|---|---|---|
| id | string | Unique example identifier. |
| n | StrandCount | Fixed strand count. |
| word | Word(n) | Input presentation. |
| artin_images | ArtinImages(n) | Complete tuple of freely reduced generator images. |
| burau_matrix | BurauMatrix(n) | Exact unreduced Burau matrix. |
| writhe | integer | Sum of letter signs, not sum of signed generator indices. |
| permutation_bottom_labels | Permutation(n) | Endpoint permutation in the declared direction. |
| crossing_count | nonnegative integer | Number of letters in word. |
| edit_probes | ordered array of Probe records | One record for every word position, in increasing order. |
| crossing_bounds | Bounds record | Evidence for a minimum in the fixed-\(n\) braid decoding fiber. |

A Probe record has exactly **position**, **deletion_semantic**, and **sign_flip_semantic**. The last two are booleans computed by comparing the input Artin action with the action after, respectively, deletion of that single letter and replacement of that single letter by its negative. These are atomic counterfactual edits. They do not count removable batches.

The following example identifiers, strand counts, and words are mandatory, and their Bounds records must have **exact: true**:

| id | n | word |
|---|---:|---|
| B3_identity | 3 | [] |
| B3_positive_generator | 3 | [1] |
| B3_negative_generator | 3 | [-1] |
| B3_removable_R2_pair | 3 | [1,-1] |
| B3_positive_R3 | 3 | [1,2,1] |
| B3_negative_R3 | 3 | [-1,-2,-1] |
| B3_pure_commutator | 3 | [1,1,2,2,-1,-1,-2,-2] |
| B4_far_commutation | 4 | [1,3] |
| B4_mixed_far_commutation | 4 | [1,-3] |
| B4_contextual_R3 | 4 | [3,1,2,1,-3] |

## 6. Crossing bounds and exhaustive evidence

A Bounds record has exactly:

| Field | Type | Meaning |
|---|---|---|
| writhe_abs | nonnegative integer | Absolute writhe of the input. |
| permutation_inversions | nonnegative integer | Inversion count of its endpoint permutation. |
| nonidentity | boolean | Whether its Artin action differs from the identity. |
| lower | nonnegative integer | Certified lower bound on equivalent word length. |
| upper | nonnegative integer | Length of upper_witness. |
| upper_witness | Word(n) | A word with exactly the same Artin action as the input. |
| exact | boolean | Exactly the truth value of lower == upper. |
| lower_method | string | "elementary" or "bounded_exhaustion". |
| exhaustion | null or Exhaustion record | Null precisely for the elementary method. |

For the elementary method, first set \(L=\max(|e(w)|,\operatorname{inv}(\pi(w)),[w\ne1])\). If its parity differs from the writhe parity, increase it by one. This is the reported lower bound. The upper witness is independently checked, so a tight bound proves the exact minimum.

For bounded exhaustion, the checker recomputes the entire Exhaustion record and uses its lower bound. If the search status is EXACT, the upper witness must be the search's returned word.

An Exhaustion record has exactly:

| Field | Type | Meaning |
|---|---|---|
| status | string | "EXACT" or "UNKNOWN". |
| cap | nonnegative integer | Largest candidate word length permitted by this search. |
| elementary_lower | nonnegative integer | The elementary bound calculated above. |
| lower | nonnegative integer | Exact minimum if found; otherwise the next unexcluded eligible length. |
| upper | nonnegative integer | Length of word. |
| word | Word(n) | Returned shortest word, or the original input if no equal candidate was found. |
| candidate_count | nonnegative integer | Freely reduced candidates visited before stopping. |
| writhe_survivors | nonnegative integer | Visited candidates with the required writhe. |
| permutation_survivors | nonnegative integer | Those also having the required endpoint permutation. |
| linking_survivors | nonnegative integer | Those also having the required oriented closure linking data. |
| artin_evaluations | nonnegative integer | Complete Artin comparisons after those filters; equals linking_survivors. |

Enumeration starts at **elementary_lower**, advances lengths by two to preserve writhe parity, and stops at the smaller of **cap** and input word length. Within each length, the alphabet order is \(-(n-1),\ldots,-1,1,\ldots,n-1\); lexicographic enumeration excludes adjacent inverse pairs. A shortest word must be freely reduced. The first equal Artin action ends the search with EXACT. When the elementary lower bound already equals input length, the algorithm returns the input as an exact witness with all counters zero.

After exhaustion without a match, the returned lower bound is the least integer at least \(\max(\text{elementary_lower},\text{cap}+1)\) with the input writhe parity. UNKNOWN means that this bounded search did not find an equal candidate. It is not a proof of nonexistence of longer equal words. The enclosing Bounds.exact field is determined independently by whether its certified interval collapses; UNKNOWN does not assert that this interval must be strict.

The default synthesis cap is 8; a different nonnegative cap is an explicit input. The schema has no claimed polynomial runtime or universal fixed resource guarantee. The mandatory commutator uses cap 8 and returns minimum 6 with word [1,-2,1,-2,1,-2] and counters 667, 155, 55, 10, 10 in the order listed above.

## 7. Contextual rewrite records

A Rewrite record has exactly **id**, **n**, **medium**, **initial**, **steps**, **final**, **artin_images**, and **burau_matrix**. The initial and final values are Word(n); the medium is one of the two contract identifiers. The last two fields are the action and matrix of the initial word, and therefore also of the final word. The steps array must be nonempty.

Each Step has exactly **rule**, **offset**, **after**, and **tier**. The starting word for the first step is initial; thereafter it is the preceding after value. The checker verifies the literal unchanged prefix and suffix as well as the changed substring:

| rule | Required source substring | Required replacement |
|---|---|---|
| far_commute | [a,b] with \(\bigl||a|-|b|\bigr|\ge2\) | [b,a] |
| r2_delete | [a,-a] | [] |
| r2_insert | Empty substring at offset | [a,-a], inferred from after and checked against the strand alphabet |
| r3 | [a,b,c] with \(|a|=|c|\), adjacent absolute indices, and \(\operatorname{sgn}(a)=\operatorname{sgn}(b)\) or \(\operatorname{sgn}(b)=\operatorname{sgn}(c)\) | [sgn(c)·abs(b),sgn(b)·abs(a),sgn(a)·abs(b)] |

Offsets are zero-based. The entire after word must be valid. All four rule families receive tier A in the spatial contract. Only far_commute receives A in the planar contract; its other rules receive L. Both Artin action and Burau matrix are recomputed before and after every step. General semantic equality alone does not establish a claimed local rewrite.

The mandatory rewrite identifier set is:

~~~json
[
  "B4_far_positive_context",
  "B4_far_mixed_context",
  "B3_R2_delete",
  "B4_R2_insert_delete_context",
  "B4_contextual_positive_R3",
  "B4_contextual_negative_R3",
  "B4_spatial_R2_R3",
  "B3_R3_ppp",
  "B3_R3_ppm",
  "B3_R3_pmm",
  "B3_R3_mpp",
  "B3_R3_mmp",
  "B3_R3_mmm"
]
~~~

These identifiers must be present. Each record's claimed moves are independently validated; the checker does not derive a move from its identifier.

## 8. Symmetric permutation records

A Permutation record has exactly **id**, **n**, **word**, **permutation_bottom_labels**, **sign_flip_semantic**, **deletion_semantic**, **shortest_unsigned_word**, and **minimum_crossings**.

The input word remains signed braid syntax, but its decoder is now the endpoint permutation. The two semantic arrays have one boolean per input letter, with the same single-letter edits as §5. Sign flips preserve this decoder; single-letter deletions change it. The checker recomputes every result.

The shortest_unsigned_word is a Word(n) using only positive letters. Its permutation must equal the input permutation. Its length and minimum_crossings must both equal the inversion count. The checker requires records with n=3 and n=4; the supplied report has five records. Their exact generated identifiers are not additional fixed schema constants.

## 9. Oriented closure linking records

A Closure record has exactly **id**, **n**, **word**, **closure**, **cycles**, and **pairwise_linking**. The closure string is exactly "standard_oriented_braid_closure".

The cycles field is a partition of strand labels induced by permutation cycles. Each part is sorted numerically; the parts appear in increasing order of their least element. These arrays state cycle membership, not traversal order.

If there are \(k\) parts, pairwise_linking is a \(k\)-by-\(k\) symmetric integer matrix with zero diagonal. The checker traces original strand labels through the word, sums signs at crossings between distinct closure circles, checks that each sum is even, and divides by two. Self-crossings do not contribute to off-diagonal entries. The supplied report has five such records; the schema requires a nonempty array and validates every record.

## 10. Four fixed counterexample records

Counterexamples are indexed by kind. Exactly one record of each kind below is required, and every field and value is fixed. The checker both compares these records with their declared contracts and recomputes the relevant finite claims.

~~~json
[
  {
    "kind": "R2_individual_vs_batch",
    "n": 3,
    "word": [1,-1],
    "individual_deletion_semantic": [true,true],
    "individual_sign_flip_semantic": [true,true],
    "batch_deleted_positions": [0,1],
    "batch_semantic": false,
    "minimum_crossings": 0
  },
  {
    "kind": "writhe_and_linking_incomplete",
    "n": 3,
    "left": [],
    "right": [1,1,2,2,-1,-1,-2,-2],
    "writhe_equal": true,
    "permutation_equal": true,
    "closure_linking_equal": true,
    "braid_equal": false
  },
  {
    "kind": "symmetric_sign_quotient",
    "n": 4,
    "left": [2],
    "right": [-2],
    "permutation_equal": true,
    "braid_equal": false
  },
  {
    "kind": "knot_R1_writhe",
    "before_gauss": [],
    "after_gauss": [[1,"O",1],[1,"U",1]],
    "writhe_before": 0,
    "writhe_after": 1,
    "knot_type_preserved": true,
    "scope": "single certified Reidemeister-I curl; no general knot-equivalence algorithm"
  }
]
~~~

The R1 code lists two visits to the same crossing: crossing identifier, over/under visit, and crossing sign. This fixed one-curl witness is checked using the declared R1 schema. It does not accept arbitrary Gauss codes or implement a knot-equivalence solver.

## 11. Fixed scope and boundary record

The boundaries record must equal:

~~~json
{
  "Artin_action_complete_for_fixed_n_braid_equality": true,
  "Artin_action_complete_for_link_closure_equivalence": false,
  "writhe_is_unframed_knot_invariant": false,
  "linking_requires_oriented_closure_or_pure_braid_convention": true,
  "bounded_shortest_braid_synthesis": "EXACT_or_UNKNOWN; default word-length cap 8",
  "Burau_implemented": true,
  "Alexander_Garside_implemented": false,
  "Burau_equality_used_as_complete_decider": false,
  "B3_far_commutativity_has_instantiation": false,
  "individual_edit_sensitivity_partitions_crossing_minimum": false
}
~~~

In particular, the complete decoder decides equality of braid elements for fixed n. It does not decide whether their closures are equivalent links. The equality checker depends on the established faithfulness theorem for the Artin free-group action, stated and sourced in the proof notes. The executable verifies consequences of that theorem; it is not a proof-assistant formalization of the theorem.

## 12. Independent checker semantics and return value

The verifier fragment has no imports and calls no sibling or producer module. Its Artin evaluator substitutes individual generators in reverse word order, whereas the producer composes accumulated basis images. Its Burau evaluator uses sparse polynomial term lists and two-column updates, whereas the producer uses coefficient dictionaries and full matrix products. Its minimum checker enumerates words by integer ranks, independently of the producer's recursive freely reduced traversal. Exact matching of the resulting enumeration transcript is required.

The validator checks declarations against the two fixed native contracts and verifies each supplied finite witness. It does not prove arbitrary ambient-isotopy claims from pixels, classify unsupported media, infer general curvature facts, or accept failed bounded search as global nonrealizability.

On success, verify_braid returns a record with the integer fields **examples**, **rewrites**, **rewrite_steps**, **semantic_crossing_probes**, **permutation_controls**, **closure_linking_controls**, and **counterexamples**. In the supplied report these are respectively 10, 13, 15, 27, 5, 5, and 4. The probe count is the number of marked positions; each position has two edit tests. Failed assertions reject the certificate by exception.

The section can be replayed independently from the package directory:

~~~bash
python3 -I -c 'import json,runpy; v=runpy.run_path("braid_verify_fragment.py"); print(v["verify_braid"](json.load(open("braid_data.json"))))'
~~~

The consolidated checker incorporates the same verifier entry. This schema documents the existing training controls and does not introduce, construct, or evaluate a transfer structure.


---

# Incidence certificate schema `q63.incidence.v1`

`incidence_data.json` is a JSON array. Each element can be passed independently to `verify_incidence(c)`. Acceptance returns only recomputed facts. Rejection raises `ValueError`; malformed Python values may additionally produce `TypeError` or `KeyError`, which a command-line checker should catch as rejection. JSON objects require exactly the documented keys; optional keys are stated explicitly. Identifiers are nonempty strings of length at most 128. All explicit counts are nonnegative integers, excluding booleans.

## Top-level keys

| Key | Meaning |
|---|---|
| `schema` | Exactly `q63.incidence.v1`. |
| `kind` | Exactly `incidence`. |
| `id` | Subject identifier, never used to select a theorem. |
| `points` | Ordered list of 3–12 distinct identifiers. This order indexes every permutation. |
| `blocks` | List of `{id,points}` records. At least two distinct blocks; each has at least two distinct known point identifiers. No unordered point pair may belong to two blocks. |
| `automorphisms` | Exhaustive point–line-preserving group, in the group format below. |
| `realizations` | List of geometry certificates. May be empty when an obstruction is supplied. |
| `finite_model` | Optional independently verified finite affine/projective plane model. |
| `sg_obstruction` | Optional Sylvester–Gallai obstruction instance. |
| `pseudoline_obstruction` | Optional projective-pseudoline Euler obstruction instance. |

At least one checked obstruction or realization must be supplied.

## Group format

`{ "order": n, "permutations": [[i0,...,ik], ...] }`.

Every row is a permutation of `0..len(points)-1`. Its entry at position `j` is the image index of `points[j]`. Rows must be distinct and lexicographically sorted. `order` must equal their number. The checker recomputes the full target group; supplying only generators or only a proper subgroup is rejected. Point–line dualities are excluded.

## Finite model

`{ "geometry": "projective_plane" | "affine_plane", "modulus": p, "point_coordinates": [...] }`.

`p` is a prime integer at most 31. Coordinates correspond positionally to `points`. Affine coordinates are all pairs over `F_p`; projective coordinates are all nonzero triples normalized so their first nonzero coordinate is one. The checker enumerates the full expected point set and line family and compares them with the certificate. The 12-point enumeration cap means the supplied controls are the projective plane of order two and affine plane of order three.

## SG obstruction

`{ "pair_cover": [[p,q,block],...], "noncollinear": {"block": b, "on": [p,q], "off": r} }`.

`pair_cover` has one row for every unordered point pair. Each row places the earlier point-list index first. The referenced block must include both points and at least one further point. The noncollinearity witness references two distinct members and one nonmember of a block. Its geometric consequence uses exact supporting-line incidence, not a segment-only interpretation.

## Pseudoline obstruction

`{ "point_count": V, "edge_count": E, "euler_characteristic": 1, "simple_edge_bound": 3V-3 }`.

The checker derives `V,E` from the incidence structure, checks the sufficient subdivision premises from the proof document, and requires the strict contradiction `E>3V-3`. No numerical field in the object is trusted as an input to the derivation.

## Realization

Required keys:

- `id`: distinct within the subject;
- `decoder`: exactly `marked_point_on_support`;
- `points`: map from every point identifier to its exact `[x,y]` coordinate;
- `primitives`: map from every block identifier to a segment or circle record;
- `curved_count`: number of circle primitives;
- `noncollinear`: three known point identifiers with nonzero determinant;
- `symmetry`: subgroup certificates described below;
- `intersection_counts`: exact primitive-pair counts described below.

Optional keys are `quadratic_field` and `curve_minimum`.

Without `quadratic_field`, each scalar coordinate is a canonical rational string, such as `"0"`, `"-3"`, or `"3/2"`. Denominators are positive and fractions are reduced. Noncanonical forms such as `"0/2"`, decimal literals, and JSON numbers are rejected.

With `quadratic_field: d`, every scalar coordinate is `[a,b]`, where `a,b` are canonical rational strings denoting `a+b*sqrt(d)`. Therefore a point is `[[ax,bx],[ay,by]]`. The integer `d` must satisfy `2<=d<=31` and must not be a perfect square. The checker implements exact field arithmetic and exact real ordering, with no floating-point conversion. Circle coefficients remain rational strings.

A segment is `{ "kind": "segment", "endpoints": [p,q] }`. Its endpoints are distinct incident marked points. All and only the declared block members must lie on the complete supporting line; all members must lie between the endpoints, inclusively.

A circle is `{ "kind": "circle", "equation": [u,v,w] }`, denoting `x²+y²+ux+vy+w=0`. The squared radius must be positive. The block must have three noncollinear marked points, and every marked-point membership/nonmembership must match the block.

## Intersection counts

The exact keys are:

- `segment_segment_crossings`;
- `segment_circle_crossings`;
- `segment_circle_tangencies`;
- `circle_circle_crossings`;
- `circle_circle_tangencies`;
- `marked_pair_intersections`;
- `unmarked_pair_crossings`;
- `unmarked_pair_tangencies`.

The first five count unmarked events. `marked_pair_intersections` counts incidences of primitive pairs at marked points; a point on three primitives contributes three. The last two are the sums of the appropriate first five entries. The metric is therefore **primitive-pair events**, not a count of distinct geometric coordinate locations. Endpoints are always marked, so unmarked segment intersections occur in segment interiors. Tangency is counted once, not with algebraic multiplicity two. The checker derives all values from exact determinant and quadratic-root sign tests.

## Symmetry

`symmetry` has required keys `primitive_colored` and `euclidean`, each in the exhaustive group format. The former preserves segment/circle kinds in the incidence automorphism group; it does not assert geometric realizability of those permutations. The latter preserves exact squared distances and segment endpoint incidence and therefore is exactly the subgroup induced by plane isometries, including reflections.

The optional `topological` key has `{order,permutations,proof}`, where `proof` is exactly `local_invariants_equal_isometries`. It is accepted only when the necessary topological invariant upper bound equals the Euclidean lower bound as sets of permutations. The necessary invariants are primitive kinds, segment endpoint incidence, and marked-point circle/segment or circle/circle crossing/touch relations. When the optional key is absent, the returned result reports the lower and upper orders without claiming equality.

## Curvature optimum

`curve_minimum` is `{ "method": method, "value": n }`.

- `method="sg_plus_upper"` requires a validated SG obstruction and an exact one-circle realization, proving `n=1`.
- `method="nonnegative_plus_upper"` requires an all-straight realization, proving `n=0`.

No method accepts a guessed nonzero optimum or a lower bound without a matching upper witness.

## Returned facts

`verify_incidence` returns subject point/block counts, the recomputed automorphism order, obstruction conclusions when certified, and each realization's exact incidence status, coefficient field, curved count, optimum if certified, crossing/tangency counts, primitive-colored and Euclidean orders, and exact or bounded topological group status.

## Reproduction

```sh
python3 incidence_generate.py --output incidence_data.json
python3 -I test_incidence.py
```

The fragment itself contains no command-line main, reads no files, imports no sibling modules, performs no network access, and uses only Python's standard library. Concatenating its source before the root checker's command-line entry point preserves isolated `python3 -I checker.py` operation.


---

# Exact graph certificates

Schema identifier: `Q63.graph.v1`. The file `graph_data.json` has a `certificates` list. `verify_graph(c)` verifies one list member and returns derived facts. It raises `ValueError` on a rejected certificate. All integer fields reject booleans. Unknown graph names have no special meaning to the checker: the mathematical input is the vertex count and complete edge list.

## Input graph

| Field | Exact meaning |
|---|---|
| `kind` | The literal string `graph`. |
| `id` | An informational subject label; it is not used as a theorem or lookup key. |
| `n` | The vertex set is exactly `{0,...,n-1}`. |
| `edges` | Lexicographically sorted distinct pairs `[u,v]`, with `0 <= u < v < n`. The supplied graph must be connected and simple. An edge ID is its list index. |
| `vertex_colors` | Optional total list of integer vertex types. Color preservation is an additional restriction on graph automorphisms. |

## Drawing in the plane

`planar` records the following data.

| Field | Exact meaning |
|---|---|
| `crossings` | Distinct pairs `[a,b]` of independent original edge IDs, with `a<b`. Pair index `i` denotes a transverse topological crossing of original edges `a` and `b`. The planarization vertex assigned to it is `n+i`. |
| `edge_crossing_orders` | One list per original edge `[u,v]`, ordered from its smaller endpoint `u` to `v`. Its members are exactly the indices of crossings incident with that edge, with no repeats. |
| `claimed_crossings` | Must equal the length of `crossings`. |
| `rotation` | One cyclic neighbor list for every original vertex and every crossing vertex. Every list must equal the complete neighbor set of the reconstructed planarization, up to order. |
| `outer_face` | A vertex walk specifying a face of that rotation system, up to cyclic shift. It selects the unbounded face when passing from the sphere to the plane. |
| `positions` | Optional rational coordinates of every planarization vertex, encoded as canonical reduced strings such as `"-13/7"` and `"0"`. All supplied controls include positions. |

For an original edge `[u,v]` with crossing-order list `[i1,...,ir]`, the checker constructs the path

\[
u,\ n+i_1,\ldots,\ n+i_r,\ v.
\]

Consecutive path vertices define the complete planarization edge list. At crossing vertex `n+i`, the two path neighbors belonging to each original edge must occupy opposite positions in its cyclic list. Thus the two original-edge strands alternate. The checker verifies connectedness and

\[
|V_{\mathrm{pl}}|-|E_{\mathrm{pl}}|+|F_{\mathrm{pl}}|=2.
\]

When positions are supplied, the checker also verifies distinct vertex coordinates, absence of vertices on nonincident segments, absence of intersections between nonincident segments, agreement of all local cyclic orders with one global geometric orientation, and agreement of `outer_face` with the unbounded geometric face. These checks use exact determinants and rational comparisons. The original graph is drawn by the complete paths above; the crossing vertices are *not* decoded vertices of the original graph.

`incidental_example`, when present, has the same format as `planar`. It must have strictly more crossings than the certified minimum. It therefore records an eliminable crossing count under the declared operation of semantics-preserving graph redraw. The supplied `K4` certificate has a one-crossing example and a zero-crossing minimum.

## Surface embedding

`surface.rotation` is a cyclic neighbor list for the original graph, with no crossing vertices. The checker computes face walks and requires

\[
n-m+f=2-2\,\mathtt{surface.genus}.
\]

Rotations construct connected, closed, orientable, cellular embeddings. The supplied `surface.genus` also has to equal the independently computed girth–Euler lower bound, so its value is the graph's minimum orientable genus, not merely the genus of one embedding. `K4` uses its sphere embedding; the other four controls use torus embeddings. The surface coordinates are combinatorial cyclic orders and face identifications; no unverified square-torus coordinate claim is made.

## Crossing lower bounds

All lower-bound records have a `girth` field, recomputed by breadth-first shortest-cycle search, and an integer `value`.

`method: "girth-deletion"` requires

\[
\mathtt{value}=\max\left(0,\left\lceil m-\frac{g(n-2)}{g-2}\right\rceil\right).
\]

For a forest the value is zero. The exact proof is in `GRAPH_PROOFS.md`.

`method: "exhaustive-matching-extension"` proves one unit more than a sharp girth-deletion lower bound. With `k=value-1`, the checker first proves skewness at least `k`; it then enumerates all `k`-edge deletion sets modulo *computed* automorphisms, all relevant cyclic rotations, and all possible single-crossing reinsertions. The currently supported exhaustive bound has `1 <= k <= 3`. Its `audit` dictionary must equal the independently recomputed dictionary, including the number of tested rotation assignments and zero successful complete reinsertions. This method verifies the Möbius–Kantor value 4.

`lower_bound.value` must equal `planar.claimed_crossings`. The checker never promotes a drawing's upper bound to a minimum without this equality.

## Automorphisms and visible symmetry

`symmetry.automorphisms` is the complete, lexicographically sorted list of all permutations preserving adjacency. A permutation is written as its image list `[p(0),...,p(n-1)]`. The checker independently enumerates it by exhaustive backtracking, using degrees, distances and already assigned images only as necessary-condition pruning.

The required ambient-group string is:

`cellular-map homeomorphisms, allowing global orientation reversal; plane maps fix the outer face`

| Field | Exact subgroup |
|---|---|
| `plane_automorphisms` | Original graph permutations extending to the crossing vertices by their original-edge pairs, preserving all edge routes and cyclic orders either everywhere forward or everywhere backward, and preserving the chosen outer face. |
| `surface_automorphisms` | Original graph permutations preserving all surface cyclic orders either everywhere forward or everywhere backward. |
| `plane_euclidean_isometries` | Members of the plane-map group also preserving every squared pairwise distance between the supplied rational planarization coordinates. This equals the subgroup induced by Euclidean isometries of the supplied finite drawing. |
| `color_preserving_automorphisms` | When `vertex_colors` is supplied, the complete subgroup preserving every vertex type. |
| `color_preserving_plane_automorphisms` | The intersection of the typed graph group with the plane-map group. |
| `color_preserving_surface_automorphisms` | The intersection of the typed graph group with the surface-map group. |

These groups are distinct measurements. An automorphism of the sphere embedding can move the outer face and therefore fail to be a plane-map automorphism. A topological plane-map automorphism can fail to preserve Euclidean distances. A duality exchanging point and line vertices is not a color-preserving incidence automorphism.

## Definitions of the mandatory graph inputs

The producer generates complete graphs and complete bipartite graphs directly from their definitions. The Heawood input uses points `p=1,...,7` as the nonzero three-bit vectors over `F_2`; original vertex `p-1` denotes point `p`. Lines, in order, are the XOR triples

\[
123,\ 145,\ 167,\ 246,\ 257,\ 347,\ 356.
\]

Line `j` is graph vertex `7+j`, and membership determines the edge list. The two vertex types therefore have automorphism order 168; ignoring those types gives order 336.

The Möbius–Kantor input uses the generalized Petersen definition with parameters `(8,3)`: outer edges `i—(i+1 mod 8)`, spokes `i—(8+i)`, and inner edges `(8+i)—(8+(i+3 mod 8))`. Duplicate undirected edge descriptions are removed. Its bipartition is given by colors `i mod 2` on outer vertices and `1-(i mod 2)` on inner vertices. The corresponding typed incidence automorphism order is 48, while the untyped graph order is 96.

## Producer interface and explicit boundary

`synthesize_graph(n, edges, colors=None, graph_id="anonymous", crossing_budget=4)` accepts complete graph data without using graph names. It returns a fully checked certificate or a record with `status: "UNKNOWN"` and a specific boundary. Success certifies both minima. The supported search has `n <= 16`, maximum degree at most 4, and crossing budget at most 4. It searches drawings in which no original edge crosses more than one other edge; upper witnesses from that search are valid without an additional premise. Exhaustive lower proofs from that search require the skewness premise proved above. Failure to find a witness does not itself prove a crossing minimum.

The surface producer enumerates all rotations at the girth–Euler lower bound and chooses one with the largest computed map-symmetry subgroup. If that genus lower bound is not attained, it returns `UNKNOWN`. This is an honest bounded synthesizer rather than a claim to decide all crossing numbers or all genera.

The complete executable `graph_generate.py` imports only Python standard-library modules. `graph_generate_tail.py` is its producer section for concatenation; it is not a separate standalone executable. `graph_verify_fragment.py` imports only the standard library and has no sibling imports. All helper identifiers are prefixed `graph_` (or `GraphFraction`), allowing concatenation into the root isolated checker.

```sh
python3 -I graph_generate.py --output graph_data.json
python3 -I test_graph_certificates.py
python3 -I graph_generate.py --input input_graph.json --output graph_certificate.json
```
