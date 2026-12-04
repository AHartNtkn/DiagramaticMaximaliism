"""Derive finite prerequisite-to-state interpretations and jointly evaluate native reads."""

from __future__ import annotations

from collections import deque
from copy import deepcopy
from itertools import permutations, product
import json
from typing import Any


def _label_key(value: Any) -> tuple[str, Any]:
    if type(value) not in (str, int):
        raise ValueError("Lattice labels must be strings or integers, excluding bool.")
    return (type(value).__name__, value)


class _Data:
    def __init__(self, problem: dict[str, Any]):
        self.problem = problem
        self.mode = problem.get("mode", "faithful")
        if self.mode not in ("faithful", "directional"):
            raise ValueError("mode must be 'faithful' or 'directional'.")
        self.records = list(problem["records"])
        if any(type(r) is not str for r in self.records):
            raise ValueError("Prerequisite records must be distinct strings.")
        if len(set(self.records)) != len(self.records):
            raise ValueError("Prerequisite records must be distinct strings.")
        self.record_index = {r: i for i, r in enumerate(self.records)}
        self.m = len(self.records)
        self.edges: list[tuple[int, int]] = []
        for edge in problem.get("prerequisite", []):
            if not isinstance(edge, list) or len(edge) != 2:
                raise ValueError("Each prerequisite edge must be a two-label list.")
            try:
                self.edges.append(tuple(self.record_index[r] for r in edge))
            except KeyError as error:
                raise ValueError("Prerequisite edge names an unknown record.") from error
        adjacent = [[] for _ in self.records]
        for r, s in self.edges:
            if s not in adjacent[r]:
                adjacent[r].append(s)
        self.paths: list[list[list[int] | None]] = []
        for r in range(self.m):
            paths: list[list[int] | None] = [None] * self.m
            paths[r] = [r]
            pending = deque([r])
            while pending:
                current = pending.popleft()
                for nxt in adjacent[current]:
                    if paths[nxt] is None:
                        assert paths[current] is not None
                        paths[nxt] = paths[current] + [nxt]
                        pending.append(nxt)
            self.paths.append(paths)
        self.reach = [[self.paths[r][s] is not None for s in range(self.m)]
                      for r in range(self.m)]
        self.classes: list[list[int]] = []
        self.class_of = [-1] * self.m
        for r in range(self.m):
            if self.class_of[r] != -1:
                continue
            equivalent = [s for s in range(self.m)
                          if self.reach[r][s] and self.reach[s][r]]
            q = len(self.classes)
            self.classes.append(equivalent)
            for s in equivalent:
                self.class_of[s] = q
        self.k = len(self.classes)
        self.qle = [[self.reach[c[0]][d[0]] for d in self.classes]
                    for c in self.classes]

        source_lattice = problem["lattice"]
        self.elements = list(source_lattice["elements"])
        if not self.elements:
            raise ValueError("A bounded lattice must have at least one element.")
        keys = [_label_key(x) for x in self.elements]
        if len(set(keys)) != len(keys):
            raise ValueError("Lattice element labels must be distinct.")
        self.element_index = {key: i for i, key in enumerate(keys)}
        self.n = len(self.elements)
        self.bottom = self.index(source_lattice["bottom"])
        self.top = self.index(source_lattice["top"])
        self.meet = self._table(source_lattice["meet"])
        self.join = self._table(source_lattice["join"])
        self.le = [[self.meet[x][y] == x for y in range(self.n)]
                   for x in range(self.n)]
        self.anchors: list[tuple[int, int, bool]] = []
        for anchor in problem.get("anchors", []):
            if anchor.get("record") not in self.record_index:
                raise ValueError("Anchor names an unknown record.")
            if type(anchor.get("value")) is not bool:
                raise ValueError("Anchor value must be Boolean.")
            self.anchors.append((self.record_index[anchor["record"]],
                                 self.index(anchor["state"]), anchor["value"]))
        self.selections: dict[str, list[int]] = {}
        for name, records in problem.get("selections", {}).items():
            if type(name) is not str:
                raise ValueError("Selection names must be strings.")
            try:
                wanted = {self.record_index[r] for r in records}
            except KeyError as error:
                raise ValueError("Selection names an unknown record.") from error
            self.selections[name] = [r for r in range(self.m) if r in wanted]
        self.joint_queries: list[tuple[str, str]] = []
        for query in problem.get("joint_queries", []):
            left, right = query["left"], query["right"]
            if left not in self.selections or right not in self.selections:
                raise ValueError("Joint query names an unknown selection.")
            self.joint_queries.append((left, right))

    def index(self, label: Any) -> int:
        try:
            return self.element_index[_label_key(label)]
        except KeyError as error:
            raise ValueError("Unknown lattice label: " + repr(label)) from error

    def _table(self, table: Any) -> list[list[int]]:
        if not isinstance(table, list) or len(table) != self.n:
            raise ValueError("Operation table must have one row per lattice element.")
        result = []
        for row in table:
            if not isinstance(row, list) or len(row) != self.n:
                raise ValueError("Operation row must have one entry per lattice element.")
            result.append([self.index(x) for x in row])
        return result

    def closure(self, selected: list[int]) -> list[int]:
        return [r for r in range(self.m) if any(self.reach[r][s] for s in selected)]

    def named_records(self, records: list[int]) -> list[str]:
        return [self.records[r] for r in records]

    def law_failure(self) -> dict[str, Any] | None:
        def failure(law: str, *values: int) -> dict[str, Any]:
            return {"law": law, "arguments": [self.elements[x] for x in values]}

        for x in range(self.n):
            if self.meet[x][x] != x or self.join[x][x] != x:
                return failure("idempotence", x)
            if (self.meet[x][self.bottom] != self.bottom
                    or self.join[x][self.bottom] != x
                    or self.meet[x][self.top] != x
                    or self.join[x][self.top] != self.top):
                return failure("bounds", x)
            for y in range(self.n):
                if (self.meet[x][y] != self.meet[y][x]
                        or self.join[x][y] != self.join[y][x]):
                    return failure("commutativity", x, y)
                if (self.meet[x][self.join[x][y]] != x
                        or self.join[x][self.meet[x][y]] != x):
                    return failure("absorption", x, y)
                for z in range(self.n):
                    if (self.meet[self.meet[x][y]][z] != self.meet[x][self.meet[y][z]]
                            or self.join[self.join[x][y]][z] != self.join[x][self.join[y][z]]):
                        return failure("associativity", x, y, z)
        return None

    def distributive_failure(self) -> dict[str, Any] | None:
        for x, y, z in product(range(self.n), repeat=3):
            left = self.meet[x][self.join[y][z]]
            right = self.join[self.meet[x][y]][self.meet[x][z]]
            if left != right:
                return {"law": "meet-distributes-over-join",
                        "arguments": [self.elements[t] for t in (x, y, z)],
                        "left": self.elements[left], "right": self.elements[right]}
        return None

    def primes(self) -> list[int]:
        return [j for j in range(self.n) if j != self.bottom
                and all(not self.le[j][self.join[x][y]]
                        or self.le[j][x] or self.le[j][y]
                        for x, y in product(range(self.n), repeat=2))]

    def irreducibles(self) -> list[int]:
        return [j for j in range(self.n) if j != self.bottom
                and all(self.join[x][y] != j or x == j or y == j
                        for x, y in product(range(self.n), repeat=2))]

    def separation_failure(self, tests: list[tuple[bool, ...]]) -> list[Any] | None:
        for x in range(self.n):
            for y in range(x + 1, self.n):
                if all(test[x] == test[y] for test in tests):
                    return [self.elements[x], self.elements[y]]
        return None


def _maps(data: _Data, primes: list[int]):
    if data.mode == "faithful":
        if data.k != len(primes):
            return
        candidates = permutations(primes)
    else:
        candidates = product(primes, repeat=data.k)
    for assignment in candidates:
        if data.mode == "faithful":
            order_ok = all(data.qle[q][r] == data.le[assignment[q]][assignment[r]]
                           for q, r in product(range(data.k), repeat=2))
        else:
            order_ok = all(not data.qle[q][r] or data.le[assignment[q]][assignment[r]]
                           for q, r in product(range(data.k), repeat=2))
        if not order_ok:
            continue
        if all(data.le[assignment[data.class_of[r]]][x] == value
               for r, x, value in data.anchors):
            yield tuple(assignment)


def _alpha(data: _Data, assignment: tuple[int, ...], records: list[int]) -> int:
    answer = data.bottom
    for r in records:
        answer = data.join[answer][assignment[data.class_of[r]]]
    return answer


def _gamma(data: _Data, assignment: tuple[int, ...], state: int) -> list[int]:
    return [r for r in range(data.m)
            if data.le[assignment[data.class_of[r]]][state]]


def _selection(data: _Data, assignment: tuple[int, ...], selected: list[int]) -> dict[str, Any]:
    state = _alpha(data, assignment, selected)
    closure = data.closure(selected)
    readout = _gamma(data, assignment, state)
    prior = data.bottom
    join_steps = []
    for r in selected:
        threshold = assignment[data.class_of[r]]
        after = data.join[prior][threshold]
        join_steps.append({"prior": data.elements[prior], "record": data.records[r],
                           "threshold": data.elements[threshold], "result": data.elements[after]})
        prior = after
    paths = []
    for r in closure:
        target = next(s for s in selected if data.paths[r][s] is not None)
        path = data.paths[r][target]
        assert path is not None
        paths.append({"required_record": data.records[r],
                      "selected_record": data.records[target],
                      "native_prerequisite_path": data.named_records(path)})
    incidence = []
    for r in range(data.m):
        threshold = assignment[data.class_of[r]]
        meet = data.meet[threshold][state]
        incidence.append({"record": data.records[r], "threshold": data.elements[threshold],
                          "native_meet": data.elements[meet], "satisfied": meet == threshold})
    upper_bounds = [x for x in range(data.n)
                    if all(data.le[assignment[data.class_of[r]]][x] for r in selected)]
    assert all(data.le[state][x] for x in upper_bounds)
    return {"raw_records": data.named_records(selected),
            "prerequisite_closure": data.named_records(closure),
            "native_state": data.elements[state],
            "returned_readout": data.named_records(readout),
            "source_closure_recovered_exactly": closure == readout,
            "evidence": {"join_steps": join_steps, "prerequisite_paths": paths,
                         "incidence": incidence,
                         "native_upper_bounds_of_all_generators": [data.elements[x] for x in upper_bounds],
                         "native_result_below_each_upper_bound": True}}


def _joint(data: _Data, assignment: tuple[int, ...], left: str, right: str) -> dict[str, Any]:
    u, v = data.selections[left], data.selections[right]
    cu, cv = data.closure(u), data.closure(v)
    x, y = _alpha(data, assignment, u), _alpha(data, assignment, v)
    meet, join = data.meet[x][y], data.join[x][y]
    raw_intersection = [r for r in u if r in v]
    completed_intersection = [r for r in cu if r in cv]
    union = [r for r in range(data.m) if r in u or r in v]
    raw_meet = _alpha(data, assignment, raw_intersection)
    completed_meet = _alpha(data, assignment, completed_intersection)
    union_image = _alpha(data, assignment, union)
    assert union_image == join
    return {"left": left, "right": right,
            "left_state": data.elements[x], "right_state": data.elements[y],
            "native_meet": data.elements[meet], "native_join": data.elements[join],
            "same_native_state": x == y,
            "image_of_raw_union": data.elements[union_image],
            "image_of_raw_intersection": data.elements[raw_meet],
            "image_of_completed_intersection": data.elements[completed_meet],
            "raw_union_preserved": union_image == join,
            "raw_intersection_preserved": raw_meet == meet,
            "completed_intersection_preserved": completed_meet == meet,
            "native_meet_readout": data.named_records(_gamma(data, assignment, meet)),
            "native_join_readout": data.named_records(_gamma(data, assignment, join))}


def _alignment(data: _Data, assignment: tuple[int, ...]) -> dict[str, Any]:
    chosen_tests = [tuple(data.le[j][x] for x in range(data.n)) for j in assignment]
    forgotten_states = data.separation_failure(chosen_tests)
    return {"id": "I:" + (".".join(str(x) for x in assignment) if assignment else "empty"),
            "class_thresholds": [data.elements[x] for x in assignment],
            "readout_separates_native_states": forgotten_states is None,
            "nonseparated_native_states": forgotten_states,
            "distinct_records_with_equal_tests": [
                {"records": [data.records[r], data.records[s]],
                 "mutually_required": data.class_of[r] == data.class_of[s]}
                for r in range(data.m) for s in range(r + 1, data.m)
                if assignment[data.class_of[r]] == assignment[data.class_of[s]]],
            "record_tests": [{"record": data.records[r],
                              "quotient_class": data.class_of[r],
                              "native_threshold": data.elements[assignment[data.class_of[r]]],
                              "true_states": [data.elements[x] for x in range(data.n)
                                              if data.le[assignment[data.class_of[r]]][x]]}
                             for r in range(data.m)],
            "readout": [{"state": data.elements[x],
                         "satisfied_records": data.named_records(_gamma(data, assignment, x))}
                        for x in range(data.n)],
            "selections": {name: _selection(data, assignment, selected)
                           for name, selected in data.selections.items()},
            "joint_queries": [_joint(data, assignment, left, right)
                              for left, right in data.joint_queries]}


def _ordered_unique(values: list[Any]) -> list[Any]:
    result = []
    seen = set()
    for value in values:
        key = json.dumps(value, sort_keys=True)
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def solve(problem: dict[str, Any]) -> dict[str, Any]:
    """Return every interpretation, native certificates, and correlated answers.

    Completeness is relative to the explicitly declared faithful or directional
    reading.  Faithful interpretations require separating tests and hence
    distributivity.  Directional interpretations work for any finite bounded
    lattice with the required prime tests.  An empty alignment set grants no
    answers.
    """
    data = _Data(problem)
    base: dict[str, Any] = {"status": "no_alignment", "mode": data.mode,
                            "alignment_count": 0, "alignments": [],
                            "selection_answers": {}, "joint_answers": [],
                            "possible_new_anchors": []}
    failure = data.law_failure()
    if failure is not None:
        base["reason"] = "The native tables do not define a bounded lattice."
        base["native_law_counterexample"] = failure
        return base
    primes = data.primes()
    tests = [tuple(data.le[j][x] for x in range(data.n)) for j in primes]
    separation = data.separation_failure(tests)
    distributivity = data.distributive_failure()
    base["derivation"] = {
        "quotient_classes": [data.named_records(c) for c in data.classes],
        "prerequisite_order_on_classes": data.qle,
        "nonzero_join_irreducibles": [data.elements[j] for j in data.irreducibles()],
        "nonzero_join_primes": [data.elements[j] for j in primes],
        "derived_native_tests": [{"threshold": data.elements[j],
                                  "true_states": [data.elements[x] for x in range(data.n)
                                                  if data.le[j][x]]}
                                 for j in primes],
        "native_states_separated": separation is None,
        "nonseparated_native_states": separation,
        "lattice_distributive": distributivity is None,
        "distributivity_counterexample": distributivity,
    }
    if data.mode == "faithful" and (distributivity is not None or separation is not None):
        base["reason"] = "The declared complete distributive reading fails on the native lattice."
        return base
    assignments = list(_maps(data, primes))
    alignments = [_alignment(data, assignment) for assignment in assignments]
    base["alignment_count"] = len(alignments)
    base["alignments"] = alignments
    if not alignments:
        base["reason"] = ("No order isomorphism satisfies every anchor."
                          if data.mode == "faithful"
                          else "No monotone map satisfies every anchor.")
        return base
    base["status"] = "ok"
    for name in data.selections:
        possible = {_label_key(a["selections"][name]["native_state"]) for a in alignments}
        answers = [x for x in data.elements if _label_key(x) in possible]
        base["selection_answers"][name] = {"possible_native_states": answers,
                                           "native_state_certain": len(answers) == 1}
    for i, (left, right) in enumerate(data.joint_queries):
        rows = [a["joint_queries"][i] for a in alignments]
        base["joint_answers"].append({
            "left": left, "right": right,
            "possible_joint_states": _ordered_unique([[r["left_state"], r["right_state"]] for r in rows]),
            "possible_native_meets": _ordered_unique([r["native_meet"] for r in rows]),
            "possible_native_joins": _ordered_unique([r["native_join"] for r in rows]),
            "all_raw_unions_preserved": all(r["raw_union_preserved"] for r in rows),
            "all_raw_intersections_preserved": all(r["raw_intersection_preserved"] for r in rows),
            "all_completed_intersections_preserved": all(r["completed_intersection_preserved"] for r in rows),
            "all_native_states_equal": all(r["same_native_state"] for r in rows),
            "all_native_states_distinct": all(not r["same_native_state"] for r in rows),
        })
    for r in range(data.m):
        for x in range(data.n):
            truth = [data.le[a[data.class_of[r]]][x] for a in assignments]
            if any(truth) and not all(truth):
                base["possible_new_anchors"].append({
                    "kind": "cross-source-satisfaction-observation",
                    "record": data.records[r], "state": data.elements[x],
                    "if_true": [alignments[i]["id"] for i, value in enumerate(truth) if value],
                    "if_false": [alignments[i]["id"] for i, value in enumerate(truth) if not value],
                })
    return base


def solve_unoriented(problem: dict[str, Any]) -> dict[str, Any]:
    """Discover operation and bound roles as well as satisfaction tests.

    Native algebra schema:
      native_algebra = {
        'elements': [1, 2],
        'operations': {'amber': [[1,1],[1,2]], 'indigo': [[1,2],[2,2]]},
        'constants': {'tau': 1, 'upsilon': 2}
      }

    No operation or constant has a supplied lattice role.  The fixed finite
    search grammar assigns two distinct declared binary operation names to
    meet/join and two distinct declared constant names to bottom/top.  It
    does not search composite terms or arbitrary derived operations.

    A readout_anchors item {'state': 1, 'satisfied_records': []} asserts that
    the complete observed readout at native state 1 is empty.  This is
    evidence, not an inference from the spelling or magnitude of 1.

    Interpretation IDs encode native operation indices, constant indices,
    and threshold indices.  They are stable under added anchors for the
    same native input.  Different native input versions need a caller's
    version identifier before IDs can be compared.
    """
    native = problem["native_algebra"]
    elements = list(native["elements"])
    if not elements:
        raise ValueError("The native algebra must have at least one state.")
    element_keys = {_label_key(x) for x in elements}
    if len(element_keys) != len(elements):
        raise ValueError("Native state labels must be distinct.")
    operations = native["operations"]
    constants = native["constants"]
    if not isinstance(operations, dict) or any(type(name) is not str for name in operations):
        raise ValueError("Native operations must be a dictionary from names to binary tables.")
    if not isinstance(constants, dict) or any(type(name) is not str for name in constants):
        raise ValueError("Native constants must be a dictionary from names to native state labels.")
    if len(operations) < 2 or len(constants) < 2:
        raise ValueError("This search grammar requires two distinct operation names and two distinct constant names.")
    for table in operations.values():
        if not isinstance(table, list) or len(table) != len(elements):
            raise ValueError("Native binary table has the wrong row count.")
        for row in table:
            if not isinstance(row, list) or len(row) != len(elements):
                raise ValueError("Native binary table has the wrong column count.")
            if any(_label_key(x) not in element_keys for x in row):
                raise ValueError("Native binary operation returns an unknown state.")
    if any(_label_key(value) not in element_keys for value in constants.values()):
        raise ValueError("A native constant names an unknown state.")
    records = list(problem["records"])
    anchors = deepcopy(problem.get("anchors", []))
    for observation in problem.get("readout_anchors", []):
        state = observation["state"]
        if _label_key(state) not in element_keys:
            raise ValueError("Readout anchor names an unknown native state.")
        satisfied = observation["satisfied_records"]
        if not isinstance(satisfied, list) or any(r not in records for r in satisfied):
            raise ValueError("Readout anchor names an unknown prerequisite record.")
        anchors.extend({"record": r, "state": state, "value": r in satisfied} for r in records)
    operation_names = list(operations)
    constant_names = list(constants)
    attempts = []
    branches = []
    alignments = []
    valid_bounded_lattice_assignments = 0
    for meet_index, join_index in permutations(range(len(operation_names)), 2):
        for bottom_index, top_index in permutations(range(len(constant_names)), 2):
            meet_name, join_name = operation_names[meet_index], operation_names[join_index]
            bottom_name, top_name = constant_names[bottom_index], constant_names[top_index]
            role_id = "D:" + ".".join(str(x) for x in (meet_index, join_index, bottom_index, top_index))
            dictionary = {
                "native_meet_operation": meet_name,
                "native_join_operation": join_name,
                "native_bottom_constant": bottom_name,
                "native_top_constant": top_name,
                "native_bottom_state": constants[bottom_name],
                "native_top_state": constants[top_name],
            }
            oriented = {
                "records": records,
                "prerequisite": deepcopy(problem.get("prerequisite", [])),
                "lattice": {"elements": elements, "bottom": constants[bottom_name],
                            "top": constants[top_name], "meet": operations[meet_name],
                            "join": operations[join_name]},
                "anchors": anchors,
                "selections": deepcopy(problem.get("selections", {})),
                "joint_queries": deepcopy(problem.get("joint_queries", [])),
                "mode": problem.get("mode", "faithful"),
            }
            result = solve(oriented)
            if "native_law_counterexample" not in result:
                valid_bounded_lattice_assignments += 1
            attempt = {"id": role_id, "native_role_dictionary": dictionary,
                       "status": result["status"], "alignment_count": result["alignment_count"]}
            if "reason" in result:
                attempt["reason"] = result["reason"]
            if "native_law_counterexample" in result:
                attempt["native_law_counterexample"] = result["native_law_counterexample"]
            attempts.append(attempt)
            if not result["alignments"]:
                continue
            branches.append({"id": role_id, "native_role_dictionary": dictionary,
                             "derivation": result["derivation"],
                             "alignment_count": result["alignment_count"]})
            for alignment in result["alignments"]:
                alignment["id"] = role_id + "/" + alignment["id"]
                alignment["role_assignment_id"] = role_id
                alignment["native_role_dictionary"] = dictionary
                alignments.append(alignment)
    answer = {
        "kind": "lattice_unoriented",
        "status": "ok" if alignments else "no_alignment",
        "mode": problem.get("mode", "faithful"),
        "role_search": {
            "native_operation_names": operation_names,
            "native_constant_names": constant_names,
            "tested_role_assignments": len(attempts),
            "valid_bounded_lattice_assignments": valid_bounded_lattice_assignments,
            "surviving_role_assignments": len(branches),
        },
        "role_search_attempts": attempts,
        "discovered_role_dictionaries": branches,
        "alignment_count": len(alignments),
        "alignments": alignments,
        "selection_answers": {},
        "joint_answers": [],
        "possible_new_anchors": [],
    }
    if not alignments:
        answer["reason"] = "No searched operation/bound role assignment has an admissible interpretation."
        return answer
    for name in problem.get("selections", {}):
        possible = {_label_key(a["selections"][name]["native_state"]) for a in alignments}
        values = [x for x in elements if _label_key(x) in possible]
        answer["selection_answers"][name] = {"possible_native_states": values,
                                               "native_state_certain": len(values) == 1}
    for i, query in enumerate(problem.get("joint_queries", [])):
        rows = [a["joint_queries"][i] for a in alignments]
        answer["joint_answers"].append({
            "left": query["left"], "right": query["right"],
            "possible_joint_states": _ordered_unique([[r["left_state"], r["right_state"]] for r in rows]),
            "possible_native_meets": _ordered_unique([r["native_meet"] for r in rows]),
            "possible_native_joins": _ordered_unique([r["native_join"] for r in rows]),
            "all_raw_unions_preserved": all(r["raw_union_preserved"] for r in rows),
            "all_raw_intersections_preserved": all(r["raw_intersection_preserved"] for r in rows),
            "all_completed_intersections_preserved": all(r["completed_intersection_preserved"] for r in rows),
            "all_native_states_equal": all(r["same_native_state"] for r in rows),
            "all_native_states_distinct": all(not r["same_native_state"] for r in rows),
        })
    for r in records:
        for state in elements:
            truth = []
            for alignment in alignments:
                test = next(t for t in alignment["record_tests"] if t["record"] == r)
                truth.append(any(_label_key(state) == _label_key(x) for x in test["true_states"]))
            if any(truth) and not all(truth):
                answer["possible_new_anchors"].append({
                    "kind": "cross-source-satisfaction-observation",
                    "record": r, "state": state,
                    "if_true": [a["id"] for a, value in zip(alignments, truth) if value],
                    "if_false": [a["id"] for a, value in zip(alignments, truth) if not value],
                })
    return answer
