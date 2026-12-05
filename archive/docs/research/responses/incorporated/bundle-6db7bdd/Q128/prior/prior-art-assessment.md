# Q128-request-04: pinned-source assessment

## 1. Exact sources and replay

The three requested primary files were retrieved at their specified commits through the GitHub connector. Every file was checked against its Git blob SHA-1, calculated from the exact byte length and `blob` header. `provenance.json` records URLs, Git identities, byte counts, and SHA-256 digests. The downloads and extracted copies are preserved in this directory.

| Primary file | Pinned revision | Bytes | SHA-256 |
|---|---|---:|---|
| [Q128-03-evidence.zip](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/responses/pending/Q128-03-evidence.zip) | `24f22dd` | 1,348,170 | `9ab1dce2661d978e89a0782c4f188e9c729f3e54d52e25264536deff380806cf` |
| [Q191-complete.zip](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/responses/pending/Q191-complete.zip) | `24f22dd` | 4,908,117 | `d9f4992a4a23f8b9e9399e1c6855e8ff056e3db52c854d3d28ad98e11d06cbd0` |
| [instance-views.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/docs/domain-problems/instance-views.md) | `9bc7ba3` | 43,023 | `143a8d88bf5ff2f2a6c475dc2ec50c2f4381acb8e4ea7cc28d6ed6c22d09a8ad` |

The pinned round-03 archive is byte-identical to the local `Q128-03-evidence.zip`. All 79 archived files also match the existing local round-03 evidence directory; there are no missing or changed archived files. See `round03-archive-comparison.json` and `round03-tree-comparison.json`. No round-03 file was changed or replayed in place.

Q191 was replayed in a separate working copy. All eight requested commands passed, and all 68 entries in its pinned manifest matched before and after the replay. Results are in `baseline-replay-results.json`; the complete reproducible driver is `replay_baselines.py`.

| Q191 command | Replayed result |
|---|---|
| Python unittest discovery | All 42 test methods pass. |
| `q191_group_independent_audit.py` | 1,120 independent trials on 140 native matrix sources pass. |
| General checker on the independent group | Source-bound certificate verified; order 48 and two active axes. |
| General checker on the independent function | Seven levels, 65 observations, and 10,331 independently selected envelope probes verified. |
| Exact refinement checker on the extended model | All 16 levels verified, retaining old observations and nested polygon bands; 32,769 total observations. |
| `q191_truth_audit.py` | The original-law audit passes for the frozen group and function readings, including the requested eight-iterate tolerance. |
| Compact JavaScript reader | 60 group actions and 196 envelope comparisons pass; no runtime errors. |
| Extended JavaScript reader | The same counts pass, including the level-15 tolerance request. |

The JavaScript checks execute Node with a minimal DOM; neither the pinned artifact nor this replay claims a full-browser or human usability test for Q191. The replay used the installed SymPy 1.14.0. The independent certificate checkers do not import SymPy or the constructor. No packages were installed.

Three linked implementation READMEs were additionally retrieved at `9bc7ba3`, because they make the inputs and limits behind `instance-views.md` explicit: [action views](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/tools/engines/action_views/README.md), [linked witness views](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/tools/engines/linked_witness_views/README.md), and [natural correspondences](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/tools/engines/natural_correspondences/README.md). These are supplemental to the three requested primary files. Their exact bytes and provenance are also retained. Their advertised capabilities below are source inspection findings; this replay did not execute those separate engines.

## 2. What Q128-03 already resolves

Read `Q128-03-evidence/Q128-03-evidence/METHOD-FREEZE.md`, `family_synthesis.py`, `THEORY.md`, and `Q128-03-resolution.md` in the pinned extraction.

The input gives finite named variables and domains, native constraint relations, a legal focus assignment, a variation law, and a graphical language. The language consists of native-coordinate projection-incidence tables up to a supplied arity bound, with an optional common-witness incidence construction. The use contract is coherent exploration of all admissible alternatives under arbitrary native-coordinate pins and selected full assignments.

Within that contract, Q128-03 already derives the alternative relation, independent product factors, every eligible native scope, all minimum-price adequate families, equality links, chart-removal witnesses, and concrete surviving false alternatives when the device is insufficient. It can derive a wider scope excluding a particular false alternative or construct a common-witness board. Exact join reconstruction supplies coverage for all pin contexts and finite sequences of the specified reader actions. Selected assignments are retained jointly. Native-step permissions are carried separately; they are not inferred from endpoint sets.

The round also already supplies a fresh-source sequence, readback from displayed marks, source-appropriate edit evidence, actual browser verification, physical construction/reading counts, and nine explicit reader protocols. Its stronger baselines include a rich product-address characteristic code, direct native-law calculation, an authored identical family, a symbolic row table, and packed records. The main fresh source's full native constraint already lists its twelve alternatives; the report explicitly credits that translation to the source author.

**Remaining distinction for round 04:** Q128-03 is not a discovery procedure for arbitrary intermediate descriptions or for a semantic role change of a selected constituent. Its native variables, coherent-alternative use, eligible scopes, and witness construction are fixed in advance. Native field values and full assignments pass among these tables; a new type such as an effect, a quotient position, a chosen construction history, or a selectable abstract part is not invented by the source-independent compiler. A field projection or global witness table must not be relabelled as a newly discovered change of mathematical commitment.

This is a scope distinction, not a defect in the prior result. It would be inaccurate to say that Q128-03 merely drew individually correct charts: it already proves and executes their joint interpretation and selected-witness transfer.

## 3. What Q191 already resolves

The normative source and reading contracts are in `Q191-complete/Q191/MODEL_CONTRACT.md`. Mathematical construction, proofs, comparisons, and limits are in `Q191-resolved.md`; implementation entry points are `compile_group` and `compile_band` in `q191_model.py`.

### 3.1 Native laws determine coordinates and identifications

A group source designates exactly an abelian presentation `Z^n / R Z^m`, with the named generators and integer relation columns. It does not supply the resulting periods, cyclic seams, active axes, or generator displacements. Smith reduction produces certified integer changes of coordinates and inverse matrices, and the display uses integer ticks with appropriate residues and free directions. Encoding and readback are inverse on native elements; addition, inverse, equality, and every finite generator walk commute with readback. A comparison produces original native relation coefficients or a separating homomorphism.

This is already genuine geometry construction from native laws, rather than a search through preprovided coordinate charts. It also already makes presentation choices explicit: valid multiplier choices can change axis orientation without changing native meaning. Adding the designated-generator word metric changes the necessary incidence structure to a unit-edge Cayley graph. The change is justified by the new native operation, not by aesthetics. See Q191 §§2–3.

### 3.2 Evidence determines a reusable model and qualified readings

The other source class is one fixed function with a justified rational global Lipschitz bound and rational interval observations. These data determine exact lower and upper polygon envelopes. Every compatible function lies in the band, and both boundary functions are compatible. Evaluation, interval integration, and interval maximum have exact feasible ranges under those observations. Threshold questions can be true, false, or intrinsically undetermined.

For iteration, the same midpoint polygon and diagonal support cobweb steps at a later chosen rational start. A propagated error bound and a second interval-strip reader supply sound enclosures. Q191 expressly distinguishes an inconclusive enclosure from intrinsic ambiguity: its orbit intervals are not claimed to be the exact jointly feasible orbit set of one fixed function. Separate ordinate choices must not be silently combined as if they all belonged to one native function. See Q191 §§4–5.

Refinement retains every old observation. The link between scales is equality of rational abscissae and inclusion of allowed ordinate intervals, not equality of the moving midpoint approximation. A stricter reader query caused acquisition of 32,704 further samples on a complete reusable mesh, not answer-specific sampling along that orbit. All acquisition costs remain charged, including observations hidden at a coarser display stage. See Q191 §§6–7.

### 3.3 Questions after model construction are already demonstrated

The contract, fresh sources, models, and subsequent reader questions have distinct hash records. Different reader agents selected new words, points, intervals, thresholds, and tolerances after the geometry was frozen and read from compiled geometry. The independent source-law audit was performed afterward. The extended function question was completed rather than abandoned at the first inadequate coarse bound. See Q191 §7 and the `evidence/` records.

Consequently, round 04 cannot claim post-construction query choice, reusable native readback, qualified approximate answers, or observation-driven scale refinement as capabilities absent from the starting point. Q191 also already compares ordinary symbolic reduction, the strongest same-access authored construction, and a stronger general presentation complex, while declining universal optimality claims (§9).

**Remaining distinction for round 04:** Q191 supplies recognizable native source classes and constructive geometric recipes for their declared operations. It does not give a general procedure that discovers, during a task, which previously unprovided intermediate kind or grouping should become selectable, invents both sides of that transition, and resolves competing meanings of the same pretransition selection. An application of Smith coordinates or an observation-band zoom is a strong existing baseline, not by itself the new discovery experiment.

## 4. What the pinned instance-views guide already provides

The following local references identify the exact sections in the 184-line pinned `instance-views.md`.

| Existing result | Native input or design choice supplied | What is already derived or certified |
|---|---|---|
| Action atlas, “Derive the objects a selection can refer to” | Finite states and total command tables; a fixed constructor grammar | All reachable action effects; profiles, inverse images and kernels; joint execution incidences; history/effect distinction; all compatible targets of a selected subset. |
| Visible translation criterion, “What passes from one view to another?” | Native map and two visible readings | Translation exists exactly when the target reading is constant on each source visible fibre; a conflicting pair diagnoses failure. The analogous multiargument relation condition tests all compatible tuples. |
| Linked witness editor | Source and target finite sets, a supplied surjection, readings, partial edits, authorized successor relations and any policies | Which edits/readings descend; coarsest necessary refinement; unique or ambiguous lifts; whole-script execution from one original witness; symmetry obstruction to an unprovided choice. |
| Natural correspondences | Both constructor expressions, collision laws and preservation policy | All admissible natural pairings in the finite-support language; changes under label mergers; retained choice codes and reverse readings. The useful pair of constructor descriptions is supplied. |
| Distance hierarchy | Native finite metric and threshold-chain interpretation | The induced hierarchy, its loss of general metric information, and exact recovery on ultrametrics. |
| Joint projections | A native relation and eligible panel scopes | Exact natural-join adequacy, surviving false tuples, sufficient covers, and a common-witness construction. |
| History choice | Native rooted move graph and symmetry policy | Exact existence criterion for symmetry-respecting endpoint-to-history choices; literal extension along every move only for rooted out-trees. Saving actual history supports a different promise. |
| Formal concepts | Native object/attribute incidence | A derived concept kind and order; object-side and attribute-side transport can select different target concepts even from one source concept. |
| Linear observations | Native vector space and observation maps | Compatibility equations, fibres, minimum separating menus, and obstructions to selecting one lift without extra structure. |
| Factorization category | Finite category and a selected arrow | Native factorization pairs and their typed mediating arrows; invariance up to the declared categorical equivalence. |
| Operation-stable quotient | Finite algebra and initial visible partition | The coarsest refinement preserving the readings and all operations, with distinguishing operation contexts. |
| Elementary net regions | Native labelled state-change graph and firing convention | Candidate places, state/event separation, exact net realization when possible, and minimum-place covers. |
| Independent controls | Native legal joint table and, optionally, named moves | Unique finest independent factor partition and separate command-locality tests. |
| Repair enrichment | Native repair and existing view | Exact descent criterion and minimal answer-preserving extra distinctions when descent fails. |
| View choice under a reader tariff | A finite candidate menu and task-conditioned costs | A linked pair can beat every single view, with switching charged under the specified reader. |

These findings are explicit in the pinned guide, not extrapolations from section titles. In particular, it already gives the saturating-level example where two effect/end pairs yield one subset of possible starts, and following two individually valid links becomes wrong if their common execution witnesses are discarded. It also already gives the formal-concept example in which transporting object marks and attribute marks yields different target extents. Those are direct precedents for “one selected appearance, different legitimate commitments.”

The supplemental READMEs confirm the supplied choices. `linked_witness_views` literally receives `W`, `V`, and the surjection `p`; it does not invent them. `natural_correspondences` receives `left` and `right` constructor expressions. `action_views` does derive several kinds from command tables without a supplied view map, but its effect/profile/fibre/kernel constructors and displays are prescribed, and its comparison searches an explicit cache-plan menu. Its source inspection warns that a full effect counts as one cell for a fixed source size and that its implemented complete-answer-table builder is not proved optimal. These resources cannot be silently carried into a stronger round-04 cost claim.

## 5. Concrete obligations still requiring new work in round 04

The novelty cannot consist only of another fibre theorem, a retained-witness join, a minimum cover in the old projection language, a known constructor atlas, or a later query against an already fixed geometric recipe. Those are available tools for the new construction.

The additional obligations are the following, inferred directly from `Q128-request-04.md` against the verified starting points:

1. **Discover the proposed interpretation before receiving its description.** The independently selected native brief may provide laws, known kinds and real intended uses. It must not provide the useful quotient, intermediate kind, grouping, paired pictures, or correspondence that the method claims to discover. Record which evidence suggests the candidate and which competing hypotheses are rejected. Credit a human mathematical recognition or translation when it is supplied.
2. **Locate the useful transition in an actual task.** Explain what operation is unavailable, expensive, or misleading at that stage and why the proposed interpretation helps. “The object has several valid pictures” does not determine when to change. A single rich overview or symbolic redescription may be the selected design when transition and orientation costs exceed the benefit.
3. **Name the commitment before transporting it.** A selected native constituent, its equivalence class, an operation affecting one constituent, and an operation affecting every constituent identified by a quotient are different typed requests. Preserve the native identity, relation, choice or permitted ambiguity actually required; mere agreement of highlights is insufficient.
4. **Execute entry, work, and return.** The new view must supply the claimed reading/action, with a native answer or a precisely qualified set of answers on return. If several return witnesses remain, expose them, retain the missing information, or request an explicit allowed choice. An arbitrary canonical representative must be labelled as a policy, not recovered actual history.
5. **Support a later unannounced constituent or query.** The independent reader should choose after the constructed model is fixed, and use its stable semantic rules. An answer list selected before construction, or a new native solver call at every switch whose data are absent from the model, would not establish this.
6. **Test both presentation and semantic change.** A relabelling or alternative presentation should preserve the designated native meaning under the appropriate correspondence. Changing a law or intention must be allowed to change the derived grouping, operation, transition, or adequacy decision. These are different tests.
7. **Prove combined use and possible omission.** Establish an invariant for joint selected states through arbitrary legal sequences of the promised operations; exhibit an incompatible combined use if coverage fails. Identify when one view is sufficient or one proposed view contributes no needed native operation at the declared costs.
8. **Charge the whole transition and compare concrete alternatives.** Include native-to-intermediate translation, convention instruction, construction, access, switching, retained choices, orientation recovery and answer readback. Compare an actual rich overview, hand-specified projections with linked identities, and ordinary symbolic redescription under the same source access and task. A storage-only saving does not establish a better handoff.
9. **Make information-loss limits constructive.** A conflicting pair of native states should lead to the alternative warranted drawings or a qualified transition: an ambiguity set, retained discriminator, explicit section/policy, additional evidence, or a different promise. The claim of impossibility alone does not supply the requested usable sequel.

No fresh subject is selected or proposed in this assessment.

## 6. The supplied word control and what it does not establish

For the disclosed `ABAB` control, the native position map to a primitive-block position is many-to-one: positions 0 and 2 correspond to the first position of `AB`. A substitution at position 0 and substitution of that block position followed by repetition have different scopes of action. They produce the distinct native words `BBAB` and `BBBB`. A position list, shortest-block calculation, or shared highlight can be individually correct while omitting that scope. This is already the request's stated counterexample, not the undisclosed fresh discovery.

A correct control must make the one-position and whole-fibre commitments separately selectable and return their actual native words. It must also distinguish the old selected role from recomputing a primitive block after the edit: the result `BBBB` has a different shortest block, and that fact does not retroactively change which operation was requested. These are consequences of the two operations in the supplied control, not evidence that the useful block interpretation has been discovered independently.

## 7. Reproduction and preservation

Run the checked baseline commands in their isolated copy by invoking:

```sh
python prior/replay_baselines.py
```

The driver retains complete stdout/stderr, command arguments, timing and exit status in `baseline-replay-results.json`. The pinned Q191 extraction and both original archives remain unchanged. The local round-03 directory remains unchanged. Source inspection can be repeated from the exact extracted paths and the six URL/hash records in `provenance.json`.
