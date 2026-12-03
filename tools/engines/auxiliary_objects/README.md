# Derive auxiliary objects from finite tables

Start with a relation or a table of partial commands. The engine searches for shared marks that witness related tuples, or Boolean resources whose local guards and updates implement the commands. The checked reader comparison lets direct tables, tuple records and quotients compete with those objects for the same task.

From the repository root, generate a diagram and recheck its structural result and deployments against the original subject.

```bash
python3 tools/dm.py design tools/examples/briefs/auxiliary-witnesses.json --out /tmp/witnesses
python3 tools/dm.py check auxiliary_objects tools/examples/briefs/auxiliary-witnesses.json /tmp/witnesses
python3 tools/dm.py run auxiliary_objects examples/resources.json --out /tmp/resources
python3 tools/dm.py check auxiliary_objects examples/resources.json /tmp/resources
```

Open `diagram.html` in either directory. In the six-state diagram, the field-count profile selects a quotient. Choose **auxiliary evidence** and switch between the two optimal four-mark families. Selecting the two source roles highlights their incidence rows and returns every common mark for a positive pair. Equal arguments always return false. In the resource diagram, choose `coordinate_probe.0`, start at `s01` and apply `a0` twice. The first step reaches `s04`. A command with only identity effects can succeed without touching a coordinate. The second identifies the failed guard and leaves every bit unchanged. The displayed reads, comparisons and writes come from running the deployed reader. The offline page replays the checked transactions, including the separate cost of initialization.

## Input and guarantees

Native inputs are single objects with a `name` and a `signature`. Source states, commands and members of each role have distinct string names within their own list. Tables use zero-based indices.

| Signature | Subject | Optional task fields |
| --- | --- | --- |
| `symmetric_irreflexive_relation` | `states`, square symmetric Boolean `matrix` with false diagonal | `unique_evidence` requires exactly one common mark for each positive pair |
| `finite_relation` | `sorts` (one list per role), `true_tuples` (one index per role) | `unique_evidence` requires exactly one enclosing witness for each positive tuple |
| `partial_unary_operations` | `states`, `commands`, `delta` (state by command, null for blocked), optional `initial` | `identify_state` requests exact endpoints (default true). `alphabet` selects `pure` or `all_boolean` local updates (default `pure`). |

A `dm.design/1` brief uses the signature as `subject.kind` and places task fields beside `task.kind: "derive_auxiliary_objects"`. A native input keeps the subject and task fields together. `initial` selects the first source for the viewer. The checker covers every start.

| Result | Contents |
| --- | --- |
| `source.json` | Mathematical subject and task |
| `certificate.json` | Candidate records, separate minimum-record and minimum-field families, uncovered obligations where applicable |
| `decisions.json` | Literal deployments, charges, profile eligibility and every winning description |
| `verification.json` | Structural verification and executed reader checks |
| `diagram.html` | Offline subject, alternative-selection and transaction inspection |

Record and field minima are exact within the supplied structural language. The decomposition of a positive relation uses cliques for a symmetric relation and Cartesian boxes for a role-indexed relation. The dynamic search tries a binary marking on states and a local partial Boolean update for each command. If the selected alphabet cannot realize all required distinctions or blockages, the certificate identifies uncovered obligations and the alternative comparison can still return a working direct reader.

The comparison prices scalar fields under a fixed storage scheme and reader library. The row boundaries are available to readers through the common address frame, including when their placement conveys source information. An inverse index would need its own fields. These prices therefore depend on the storage convention. `data_fields` minimizes that price across the declared constructors. `auxiliary_evidence` requires explicit marks, probes or tuple records. `one_inspection` enforces the field-inspection limit for a symmetric relation. Logical records, static description size, execution cost and live semantic memory have separate units. Exhaustive enumeration of candidate records, covers and ties can grow rapidly with the subject.

Other examples include a [ternary relation](examples/ternary.json), a [cycle with an obstruction](examples/cycle.json), and [six states](examples/six-states.json) with two tied incidence families. Compare unrestricted and source-symmetry-invariant mark families with:

```bash
python3 tools/engines/auxiliary_objects/invariant_marks.py tools/engines/auxiliary_objects/examples/six-states.json
```
