# Domain-free finite core

`finite_core.py` uses the Python standard library. It derives no fresh subject assumptions. The input theorem and limits are `THEORY.md`; this file documents the complete implementation interface.

## Finite native interpretation enumeration

`RelationSpec(name, domains, shape="relation", warrant=None)` declares a typed native incidence role. `domains` is a tuple of finite tuples of distinct string atoms. Each argument position has its own domain; equal spellings in independently typed positions do not establish a native identity.

The default enumerates all subsets of the full product. Optimized exact shapes are `partial_function`, `function`, `partial_injection`, `injection`, `bijection` and `total_relation`, all on two domains. A nonempty warrant is required to record why a native premise licenses shape pruning. The program verifies that its enumeration has the declared shape; it does not prove a justification because a string was supplied.

`FiniteConstraint(specs, expression)` admits a finite expression with these exact forms:

```python
{"op": "true"}
{"op": "false"}
{"op": "member", "relation": "role", "tuple": ["native-left", "native-right"]}
{"op": "not", "arg": {"op": "false"}}
{"op": "and", "args": [{"op": "true"}, {"op": "true"}]}
{"op": "or", "args": [{"op": "false"}, {"op": "true"}]}
{"op": "implies", "left": {"op": "false"}, "right": {"op": "true"}}
{"op": "cardinality", "relation": "role", "min": 1, "max": 3}
```

The membership example's role and atoms must be declared by the actual input. Empty conjunction and disjunction denote true and false. Every node is finite, every incidence is well typed, and its evaluator is structurally total. A general bounded native predicate can be tabulated or compiled into finite Boolean constraints before this call; that translation must preserve its native meaning.

`enumerate_groundings(specs, constraint=None, native_ok=None, max_candidates=None)` returns a `GroundingResult`. Its fields are:

| Field | Meaning |
|---|---|
| `status` | `complete` only if every candidate allowed by the declared shapes was checked; otherwise `incomplete`. |
| `candidates` | Tuple of `Interpretation` records satisfying the constraints. |
| `examined` | Number of complete joint role assignments actually checked. |
| `total_after_declared_shapes` | Exact count of shape-restricted joint assignments. |
| `total_before_declared_shapes` | Exact full relation-power-set product count before shape pruning. |
| `role_counts` | Exact candidate count for each declared role. |
| `structurally_total_constraint_filter` | False when an arbitrary Python `native_ok` callback was used. |
| `shape_warrants` | The caller's recorded native justification for each shape restriction. |

An `Interpretation` has `.id`, `.tables`, `.relations` and indexed role lookup `interpretation[role_name]`. Its generated `hN` identifier is a reference to a stored interpretation record. It is not a native entity identity and does not itself align independently presented accounts.

An arbitrary `native_ok` callback is an integration convenience, not an automatically certified total predicate. A budget exhaustion establishes neither exhaustive coverage nor an impossibility result. No budget is imposed by default.

## Native transitions and complete witnesses

`NativeSystem(states, actions, reports, steps)` declares exact finite string domains and a finite native transition relation. `steps[(state, action)]` is a `frozenset` of `(report, successor_state)` tuples. A missing key denotes no legal native transition. If failure or silence can occur, add its actual report and successor explicitly.

The complete native state must retain every original selection, latent fixed interpretation, multiplicity and history datum required by the accepted work. A merely convenient current display state is not sufficient by definition.

- `advance(system, belief, action, report)` computes the exact relational successor set.
- `successors(system, belief, action)` returns every feasible report and its nonempty successor belief.
- `trace_witnesses(system, initial, path)` returns every compatible complete native state sequence for the given list of action/report records. It designates none as the actual trajectory without sufficient evidence.
- `rename_system(system, state_map, action_map, report_map)` checks the declared bijections and transports every native law. An endpoint similarity without this transported native semantics is not a presentation change certificate.

## Exact joint readings

`read_joint(belief, readers, source_id, commitment="actual")` evaluates every named reader under each same native scenario. A reader may be a finite table or a callable; the latter has the same totality qualification as other arbitrary host-language integration functions. Findings may be exact strings, integers, Booleans, tuples, lists, sets or string-keyed dictionaries. Type-sensitive comparison keeps Boolean `True` distinct from integer `1`, and simultaneous sets distinct from alternative rows.

The actual-evidence commitment returns `inconsistent_evidence`, `determined` or `underdetermined`. The possible-witness commitment returns `no_witness` or `possible_witness_relation`. Every row retains its complete native witness. Distinct answer tuples group only for reporting alternatives; their individual witnesses remain available.

`join_readings(readings)` intersects those same complete scenario references. It rejects different source identities and different actual/possible commitments. The source identity must bind the exact native scenario universe and the interpretation of its keys; a filename alone is insufficient. Findings from different times require a common original-scenario/trace witness or an explicit native path relation. Current-state names alone do not establish persistence.

If a reader returns a mathematical witness relation, preserve that whole relation as its value, or enlarge the common scenario by the explicitly shared assignment before joining. Independently possible columns must not be multiplied together. `json_value(value)` serializes exact finite types with explicit tuple, set and map tags when ordinary JSON would erase a distinction.

## Future-state closure and observations

`build_belief_machine(system, initial_beliefs, output)` enumerates the complete reachable evidence machine. It records report feasibility explicitly, including the empty evidence state. `output` supplies the accepted native joint answer for each nonempty belief; it must cover the original task rather than an implementation-selected subset.

For a minimality claim, that output must also exclude internal interpretation-record keys, timestamps, execution counters and other metadata unless the accepted native job requests them. Keep complete witness references internally for sound combination, then project the exact promised native contribution before residual comparison. Native relations should be compared as sets or in a canonical order; an arbitrary enumeration order is not a native distinction. Retaining extra fields remains sound but produces a quotient minimal only for that stronger output contract.

`minimize_machine(machine)` returns the exact residual quotient, with `.blocks`, `.block_of`, `.outputs`, `.transitions` and `.refinement_rounds`. `distinguishing_suffix(machine, left, right)` returns a shortest finite action/report suffix giving different required answers or feasibility, or `None` for equivalent states. These are the residual constructions credited to Q198.

`resolving_policy(system, initial_belief, answer, observation_actions)` returns a minimum worst-case unit-cost guaranteed resolving policy, or the closed nonwinning-belief obstruction. Each observation must be enabled in every compatible state. Its native transitions must preserve the original target answer. If an observation physically changes the subject, first include the original target datum in the native state; forcing a new answer is not learning the old one. Nondeterministic inconclusive reports are handled adversarially without an unstated fairness assumption.

## Complete executable example

This is a synthetic interface control, not either independently authored transfer brief. The native job says two left and two right records denote a one-to-one assignment, but gives no assignment. A permitted inspection of the first left record reports its right partner. The code derives both initial joint possibilities and an exact one-observation clarification.

```python
import json
from finite_core import (
    RelationSpec, FiniteConstraint, NativeSystem, enumerate_groundings,
    read_joint, advance, resolving_policy, build_belief_machine,
    minimize_machine,
)

role = RelationSpec(
    "assignment",
    (("left0", "left1"), ("right0", "right1")),
    shape="bijection",
    warrant="The original native job states that every left and right record has exactly one partner.",
)
native_constraint = FiniteConstraint((role,), {"op": "true"})
grounding = enumerate_groundings((role,), native_constraint)
assert grounding.status == "complete" and len(grounding.candidates) == 2

partners = {
    candidate.id: dict(candidate["assignment"])
    for candidate in grounding.candidates
}
states = tuple(partners)
native = NativeSystem(
    states=states,
    actions=("inspect_left0",),
    reports=("right0", "right1"),
    steps={
        (state, "inspect_left0"): frozenset({(partners[state]["left0"], state)})
        for state in states
    },
)
readers = {
    "first_partner": {state: partners[state]["left0"] for state in states},
    "second_partner": {state: partners[state]["left1"] for state in states},
}
source = "synthetic-two-record-control;complete-interpretation-enumeration-v1"
initial = read_joint(states, readers, source)
assert initial["status"] == "underdetermined"
assert {tuple(row["findings"].values()) for row in initial["rows"]} == {
    ("right0", "right1"), ("right1", "right0")
}

observed = advance(native, states, "inspect_left0", "right1")
settled = read_joint(observed, readers, source)
assert settled["status"] == "determined"
assert settled["rows"][0]["findings"] == {
    "first_partner": "right1", "second_partner": "right0"
}

policy = resolving_policy(native, states, partners, ("inspect_left0",))
assert policy["guaranteed_steps"] == 1

machine = build_belief_machine(
    native, (states,),
    lambda belief: [row["findings"] for row in read_joint(belief, readers, source)["rows"]],
)
quotient = minimize_machine(machine)
assert len(quotient.blocks) == 4
print(json.dumps({
    "initial": initial,
    "after_recorded_inspection": settled,
    "guaranteed_observations": policy["guaranteed_steps"],
    "residual_states_including_inconsistent_evidence": len(quotient.blocks),
}, indent=2))
```

Run `python verify_finite_core.py` for the full independently enumerated controls. No fresh-subject expected answer is imported by that verifier.
