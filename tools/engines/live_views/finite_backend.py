"""Exact finite algebra and finite-order kernels for Q61.

The mathematical family and the gesture graph are different data.  Algebraic
states retain a selected base and at most one replacement; order states retain
the actual generating edges, even when two edge sets have equal closures.
Display permutations and rational layout coordinates are independent factors.
All public return values consist solely of JSON-compatible data.
"""

from collections import deque
from copy import deepcopy
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
import re


MAX_SIZE = 8
MAX_ORDER_STATES = 50000
_RATIONAL = re.compile(r"[+-]?\d+(?:/[1-9]\d*)?\Z", re.ASCII)


def _integer(value, name, lower=0, upper=None):
    if type(value) is not int or value < lower or (upper is not None and value > upper):
        raise ValueError(f"{name} is outside its integer domain")
    return value


def _fraction(value, name="value"):
    if not isinstance(value, str) or not _RATIONAL.fullmatch(value.strip(' \t\r\n\v\f')):
        raise ValueError(f"{name} must be an exact rational string")
    try:
        return Fraction(value.strip(' \t\r\n\v\f'))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be an exact rational string") from exc


def _layout(value):
    rational = _fraction(value, "layout")
    if not -1 <= rational <= 1:
        raise ValueError("layout must lie in [-1,1]")
    return str(rational)


def _keys(value, expected, name):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError(f"{name} fields must be {', '.join(sorted(expected))}")


def _pairs(value, n, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list of pairs")
    result = []
    for pair in value:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError(f"{name} must be a list of pairs")
        a = _integer(pair[0], name, 0, n - 1)
        b = _integer(pair[1], name, 0, n - 1)
        if a >= b:
            raise ValueError(f"{name} must respect the fixed linear extension a<b")
        result.append((a, b))
    if len(set(result)) != len(result):
        raise ValueError(f"{name} may not repeat a pair")
    return sorted(result)


def validate(spec):
    """Reject every specification outside the stated finite input language."""
    if not isinstance(spec, dict) or spec.get("kind") not in ("algebra", "order"):
        raise ValueError("unsupported finite mathematical language")
    common = {"id", "title", "kind", "layout_enabled"}
    _keys(spec, common | ({"tables"} if spec["kind"] == "algebra" else
                         {"n", "relations", "editable_pairs"}), "specification")
    for name in ("id", "title"):
        if not isinstance(spec[name], str) or not spec[name]:
            raise ValueError(f"{name} must be a nonempty string")
    if type(spec["layout_enabled"]) is not bool:
        raise ValueError("layout_enabled must be Boolean")
    if spec["kind"] == "algebra":
        tables = spec["tables"]
        if not isinstance(tables, list) or len(tables) < 2:
            raise ValueError("algebra requires at least two operation tables")
        n = None
        for table in tables:
            _keys(table, {"name", "cells"}, "operation table")
            if not isinstance(table["name"], str) or not table["name"]:
                raise ValueError("table name must be a nonempty string")
            cells = table["cells"]
            if not isinstance(cells, list):
                raise ValueError("cells must be a square array")
            if n is None:
                n = _integer(len(cells), "table size", 3, MAX_SIZE)
            if len(cells) != n:
                raise ValueError("all tables must have the same size")
            for row in cells:
                if not isinstance(row, list) or len(row) != n:
                    raise ValueError("cells must be a square array")
                for value in row:
                    _integer(value, "table entry", 0, n - 1)
    else:
        n = _integer(spec["n"], "n", 3, MAX_SIZE)
        _pairs(spec["relations"], n, "relations")
        _pairs(spec["editable_pairs"], n, "editable_pairs")


def _initial(spec):
    if spec["kind"] == "algebra":
        n = len(spec["tables"][0]["cells"])
        return {"base": 0, "edit": None, "order": list(range(n)), "layout": "0"}
    return {"active": list(range(spec["n"])),
            "edges": [list(pair) for pair in sorted(map(tuple, spec["relations"]))],
            "layout": "0"}


def initial(spec):
    validate(spec)
    return _initial(spec)


def _validate_state(spec, state):
    if spec["kind"] == "algebra":
        _keys(state, {"base", "edit", "order", "layout"}, "algebra state")
        n = len(spec["tables"][0]["cells"])
        base = _integer(state["base"], "base", 0, len(spec["tables"]) - 1)
        order = state["order"]
        if (not isinstance(order, list) or any(type(x) is not int for x in order)
                or sorted(order) != list(range(n))):
            raise ValueError("display order must be a permutation of the labels")
        edit = state["edit"]
        if edit is not None:
            if not isinstance(edit, list) or len(edit) != 3:
                raise ValueError("edit must be null or [row,col,value]")
            r, c, v = [_integer(x, "edit coordinate", 0, n - 1) for x in edit]
            if v == spec["tables"][base]["cells"][r][c]:
                raise ValueError("an unchanged base cell must be normalized to edit=null")
    else:
        _keys(state, {"active", "edges", "layout"}, "order state")
        active = state["active"]
        if not isinstance(active, list) or not active:
            raise ValueError("active must be a nonempty sorted label list")
        for point in active:
            _integer(point, "active point", 0, spec["n"] - 1)
        if active != sorted(set(active)):
            raise ValueError("active labels must be sorted and distinct")
        pairs = _pairs(state["edges"], spec["n"], "edges")
        if state["edges"] != [list(pair) for pair in pairs]:
            raise ValueError("edge generators must be sorted")
        if any(a not in active or b not in active for a, b in pairs):
            raise ValueError("edge endpoints must be active")
    if _layout(state["layout"]) != state["layout"]:
        raise ValueError("state layout must use a canonical rational string")


def _action(action, fields):
    _keys(action, {"type"} | set(fields), "action")


def _algebra_step(spec, state, action):
    result = deepcopy(state)
    n = len(state["order"])
    kind = action.get("type")
    if kind == "choose":
        _action(action, {"index"})
        result["base"] = _integer(action["index"], "table index", 0, len(spec["tables"]) - 1)
        result["edit"] = None
    elif kind == "edit":
        _action(action, {"row", "col", "value"})
        r = _integer(action["row"], "row", 0, n - 1)
        c = _integer(action["col"], "col", 0, n - 1)
        v = _integer(action["value"], "value", 0, n - 1)
        result["edit"] = None if v == spec["tables"][state["base"]]["cells"][r][c] else [r, c, v]
    elif kind == "swap":
        _action(action, {"a", "b"})
        a = _integer(action["a"], "display position a", 0, n - 1)
        b = _integer(action["b"], "display position b", 0, n - 1)
        result["order"][a], result["order"][b] = result["order"][b], result["order"][a]
    else:
        raise ValueError("unknown algebra gesture")
    return result


@lru_cache(maxsize=8192)
def _closure(active, edges):
    relation = set(edges) | {(x, x) for x in active}
    for k in active:
        incoming = [a for a in active if (a, k) in relation]
        outgoing = [b for b in active if (k, b) in relation]
        relation.update((a, b) for a in incoming for b in outgoing)
    return tuple(sorted(relation))


def _covers(active, closure):
    relation = set(closure)
    return tuple((a, b) for a, b in closure if a != b and not any(
        c != a and c != b and (a, c) in relation and (c, b) in relation for c in active))


def _beats(active, closure):
    relation = set(closure)
    result = []
    for x in active:
        upper = [y for y in active if y != x and (x, y) in relation]
        lower = [y for y in active if y != x and (y, x) in relation]
        for target in upper:
            if all((target, y) in relation for y in upper):
                result.append({"point": x, "kind": "up", "target": target})
                break
        for target in lower:
            if all((y, target) in relation for y in lower):
                result.append({"point": x, "kind": "down", "target": target})
                break
    return result


def _order_step(spec, state, action):
    result = deepcopy(state)
    kind = action.get("type")
    if kind == "toggle":
        _action(action, {"a", "b"})
        a = _integer(action["a"], "a", 0, spec["n"] - 1)
        b = _integer(action["b"], "b", 0, spec["n"] - 1)
        if [a, b] not in spec["editable_pairs"]:
            raise ValueError("pair is not an editable generator")
        if a not in state["active"] or b not in state["active"]:
            raise ValueError("both toggle endpoints must be active")
        edges = set(map(tuple, state["edges"]))
        edges.symmetric_difference_update({(a, b)})
        result["edges"] = [list(pair) for pair in sorted(edges)]
    elif kind == "collapse":
        _action(action, {"point"})
        point = _integer(action["point"], "point", 0, spec["n"] - 1)
        active = tuple(state["active"])
        closure = _closure(active, tuple(map(tuple, state["edges"])))
        choices = [beat for beat in _beats(active, closure) if beat["point"] == point]
        if not choices:
            raise ValueError("collapse is legal only at a beat point")
        survivors = tuple(x for x in active if x != point)
        if not survivors:
            raise ValueError("the last active point cannot be deleted")
        induced = tuple((a, b) for a, b in closure if a != point and b != point)
        result["active"] = list(survivors)
        result["edges"] = [list(pair) for pair in _covers(survivors, induced)]
    else:
        raise ValueError("unknown order gesture")
    return result


def _step(spec, state, action):
    if not isinstance(action, dict):
        raise ValueError("action must be a record")
    kind = action.get("type")
    if kind == "reset":
        _action(action, set())
        return _initial(spec)
    if kind == "layout":
        _action(action, {"value"})
        if not spec["layout_enabled"]:
            raise ValueError("the layout gesture is absent from this gesture catalogue")
        result = deepcopy(state)
        result["layout"] = _layout(action["value"])
        return result
    return (_algebra_step if spec["kind"] == "algebra" else _order_step)(spec, state, action)


def step(spec, state, action):
    validate(spec)
    _validate_state(spec, state)
    return _step(spec, state, action)


@lru_cache(maxsize=8192)
def _table_diagnostics(table):
    n = len(table)
    identity = next((e for e in range(n) if all(table[e][x] == x and table[x][e] == x
                                             for x in range(n))), None)
    left = next(((a, b, c, table[a][b]) for a in range(n) for b in range(n)
                 for c in range(b + 1, n) if table[a][b] == table[a][c]), None)
    right = next(((a, b, c, table[b][a]) for a in range(n) for b in range(n)
                  for c in range(b + 1, n) if table[b][a] == table[c][a]), None)
    associativity = next(((a, b, c, table[table[a][b]][c], table[a][table[b][c]])
                          for a, b, c in product(range(n), repeat=3)
                          if table[table[a][b]][c] != table[a][table[b][c]]), None)
    return identity, left, right, associativity


def _algebra_observe(spec, state):
    table = deepcopy(spec["tables"][state["base"]]["cells"])
    if state["edit"] is not None:
        r, c, v = state["edit"]
        table[r][c] = v
    identity, left, right, associativity = _table_diagnostics(tuple(map(tuple, table)))
    return {"table": table, "identity": identity,
            "left_cancel": left is None, "right_cancel": right is None,
            "associative": associativity is None,
            "assoc_witness": None if associativity is None else list(associativity),
            "left_collision": None if left is None else list(left),
            "right_collision": None if right is None else list(right),
            "translations": deepcopy(table), "order": list(state["order"]),
            "layout": state["layout"]}


def _rational_rank(matrix):
    if not matrix:
        return 0
    work = [[Fraction(value) for value in row] for row in matrix]
    if not work[0]:
        return 0
    rank = 0
    for column in range(len(work[0])):
        pivot = next((r for r in range(rank, len(work)) if work[r][column]), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        scale = work[rank][column]
        work[rank] = [value / scale for value in work[rank]]
        for r in range(rank + 1, len(work)):
            scale = work[r][column]
            if scale:
                work[r] = [a - scale * b for a, b in zip(work[r], work[rank])]
        rank += 1
        if rank == len(work):
            break
    return rank


@lru_cache(maxsize=8192)
def _order_complex(active, closure):
    relation = set(closure)
    simplices = []
    for size in range(1, len(active) + 1):
        degree = tuple(chain for chain in combinations(active, size)
                       if all((a, b) in relation for a, b in combinations(chain, 2)))
        if not degree:
            break
        simplices.append(degree)
    ranks = [0]
    for degree in range(1, len(simplices)):
        rows = {simplex: index for index, simplex in enumerate(simplices[degree - 1])}
        matrix = [[0] * len(simplices[degree]) for _ in rows]
        for column, simplex in enumerate(simplices[degree]):
            for deleted in range(len(simplex)):
                face = simplex[:deleted] + simplex[deleted + 1:]
                matrix[rows[face]][column] = (-1) ** deleted
        ranks.append(_rational_rank(matrix))
    ranks.append(0)
    betti = [len(degree) - ranks[k] - ranks[k + 1] for k, degree in enumerate(simplices)]
    while len(betti) > 1 and betti[-1] == 0:
        betti.pop()
    return tuple(simplices), tuple(ranks), tuple(betti or [0])


def _order_observe(spec, state):
    active = tuple(state["active"])
    closure = _closure(active, tuple(map(tuple, state["edges"])))
    relation = set(closure)
    active_mask = sum(1 << x for x in active)
    opens = []
    for mask in range(1 << spec["n"]):
        if mask & ~active_mask:
            continue
        subset = [x for x in active if mask & (1 << x)]
        if all(mask & (1 << a) for a, b in relation if b in subset):
            opens.append(subset)
    _, _, betti = _order_complex(active, closure)
    return {"active": list(active), "closure": [list(pair) for pair in closure],
            "covers": [list(pair) for pair in _covers(active, closure)],
            "opens": opens, "beats": _beats(active, closure), "betti": list(betti),
            "layout": state["layout"]}


def _observe(spec, state):
    return (_algebra_observe if spec["kind"] == "algebra" else _order_observe)(spec, state)


def observe(spec, state):
    validate(spec)
    _validate_state(spec, state)
    return _observe(spec, state)


def classify_truth_table(rows, initial_index=0):
    """Classify initially true cues by every inclusion-minimal certificate.

    A certificate C fixes the *observed truth values* of its cues.  It certifies
    the initial task value precisely when every row agreeing on C has that
    value.  Initially false cues can therefore be certificate members; their
    true-cue warrant class is null.  An empty certificate is retained when the
    task is constant.  Inconsistent task values on identical cue rows correctly
    yield no certificate.
    """
    if not isinstance(rows, list) or not rows:
        raise ValueError("truth rows must be a nonempty list")
    _integer(initial_index, "initial index", 0, len(rows) - 1)
    for row in rows:
        _keys(row, {"predicates", "task"}, "truth row")
        if not isinstance(row["predicates"], dict):
            raise ValueError("predicates must be a Boolean record")
    names = sorted(rows[0]["predicates"])
    if any(not isinstance(name, str) or not name for name in names):
        raise ValueError("predicate identifiers must be nonempty strings")
    for row in rows:
        if set(row["predicates"]) != set(names) or any(type(v) is not bool for v in row["predicates"].values()):
            raise ValueError("all rows must have the same Boolean predicate fields")
        try:
            json.dumps(row["task"], sort_keys=True, allow_nan=False)
        except (ValueError, TypeError) as exc:
            raise ValueError("task values must be finite JSON data") from exc
    start = rows[initial_index]
    task_key = lambda value: json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    target = task_key(start["task"])
    disagreements = []
    for row in rows:
        if task_key(row["task"]) != target:
            disagreements.append({name for name in names if row["predicates"][name] != start["predicates"][name]})
    certificates = []
    for size in range(len(names) + 1):
        for candidate in combinations(names, size):
            selected = set(candidate)
            if any(set(existing) <= selected for existing in certificates):
                continue
            if all(selected & difference for difference in disagreements):
                certificates.append(list(candidate))
    used = {name for certificate in certificates for name in certificate}
    classes = {}
    for name in names:
        if not start["predicates"][name]:
            classes[name] = None
        elif all(row["predicates"][name] for row in rows):
            classes[name] = "Universal"
        elif name in used:
            classes[name] = "Discriminative"
        else:
            classes[name] = "Incidental"
    return {"minimal_certificates": certificates, "classes": classes}


def _state_key(state):
    if "base" in state:
        return state["base"], None if state["edit"] is None else tuple(state["edit"])
    return tuple(state["active"]), tuple(map(tuple, state["edges"]))


def _algebra_graph(spec):
    states, paths, index = [], [], {}
    n = len(spec["tables"][0]["cells"])
    for base, table in enumerate(spec["tables"]):
        edits = [None] + [[r, c, value] for r, c, value in product(range(n), repeat=3)
                          if value != table["cells"][r][c]]
        for edit in edits:
            state = {"base": base, "edit": edit, "order": list(range(n)), "layout": "0"}
            index[_state_key(state)] = len(states)
            states.append(state)
            path = [] if base == 0 else [{"type": "choose", "index": base}]
            if edit is not None:
                path.append({"type": "edit", "row": edit[0], "col": edit[1], "value": edit[2]})
            paths.append(path)

    def transitions():
        for source, state in enumerate(states):
            for base in range(len(spec["tables"])):
                yield source, {"type": "choose", "index": base}, index[(base, None)]
            for r, c, value in product(range(n), repeat=3):
                edit = None if value == spec["tables"][state["base"]]["cells"][r][c] else (r, c, value)
                yield source, {"type": "edit", "row": r, "col": c, "value": value}, index[(state["base"], edit)]
            yield source, {"type": "reset"}, 0
            for a, b in product(range(n), repeat=2):
                yield source, {"type": "swap", "a": a, "b": b}, source

    return states, paths, transitions(), []


def _beat_retract(source, target, point, before, after):
    beat = next(item for item in before["beats"] if item["point"] == point)
    retract_target = beat["target"]
    mapping = {x: retract_target if x == point else x for x in before["active"]}
    source_order = set(map(tuple, before["closure"]))
    target_order = set(map(tuple, after["closure"]))
    monotone = all((mapping[a], mapping[b]) in target_order for a, b in source_order)
    retract = all(mapping[x] == x for x in after["active"])
    comparable = all(((x, mapping[x]) if beat["kind"] == "up" else (mapping[x], x)) in source_order
                     for x in before["active"])
    if not (monotone and retract and comparable and before["betti"] == after["betti"]):
        raise RuntimeError("beat retraction failed its exact mathematical checks")
    return {"source": source, "target": target, "point": point, "kind": beat["kind"],
            "retract_target": retract_target, "map": [[x, mapping[x]] for x in before["active"]],
            "comparison": "id<=ir" if beat["kind"] == "up" else "ir<=id"}


def _order_graph(spec):
    states = [_initial(spec)]
    paths = [[]]
    index = {_state_key(states[0]): 0}
    todo = deque([0])
    transitions, retracts = [], []
    while todo:
        source = todo.popleft()
        state = states[source]
        before = _order_observe(spec, state)
        actions = [{"type": "toggle", "a": a, "b": b}
                   for a, b in sorted(map(tuple, spec["editable_pairs"]))
                   if a in state["active"] and b in state["active"]]
        actions += [{"type": "collapse", "point": point}
                    for point in sorted({beat["point"] for beat in before["beats"]})]
        actions.append({"type": "reset"})
        for action in actions:
            result = _step(spec, state, action)
            key = _state_key(result)
            if key not in index:
                if len(states) >= MAX_ORDER_STATES:
                    raise ValueError(f"order reachability exceeds the supported {MAX_ORDER_STATES}-state limit")
                index[key] = len(states)
                states.append(result)
                paths.append(paths[source] + [action])
                todo.append(index[key])
            target = index[key]
            transitions.append((source, action, target))
            if action["type"] == "collapse":
                retracts.append(_beat_retract(source, target, action["point"], before,
                                             _order_observe(spec, result)))
    return states, paths, iter(transitions), retracts


def _law_definitions(kind):
    if kind == "algebra":
        return [
            ("closed_operation", "A", "A fixed total n by n table has entries in the declared label set."),
            ("identity", "E", "An exact external finite search tests the two identity equations."),
            ("left_cancel", "E", "An exact external finite search tests injectivity of every left translation."),
            ("right_cancel", "E", "An exact external finite search tests injectivity of every right translation."),
            ("associative", "E", "An exact external finite search compares the two triple products."),
        ]
    return [
        ("partial_order", "A", "Reflexive reachability of generators respecting a fixed linear extension defines a partial order."),
        ("connected", "E", "Rational boundary-matrix ranks compute the zeroth Betti number."),
        ("betti_reference", "E", "Rational boundary-matrix ranks are compared with the initial Betti vector."),
    ]


def _law_values(kind, observation, reference):
    if kind == "algebra":
        return {"closed_operation": True, "identity": observation["identity"] is not None,
                "left_cancel": observation["left_cancel"], "right_cancel": observation["right_cancel"],
                "associative": observation["associative"]}
    relation = set(map(tuple, observation["closure"]))
    active = observation["active"]
    poset = (all((a, a) in relation for a in active)
             and all(a == b or (b, a) not in relation for a, b in relation)
             and all((a, c) in relation for a, b in relation for x, c in relation if b == x))
    return {"partial_order": poset, "connected": observation["betti"][0] == 1,
            "betti_reference": observation["betti"] == reference["betti"]}


def _signature(kind, observation):
    if kind == "algebra":
        return [observation["identity"] is not None, observation["left_cancel"],
                observation["right_cancel"], observation["associative"]]
    return [observation["betti"], sorted({beat["point"] for beat in observation["beats"]}),
            len(observation["opens"])]


def _predicates(kind, observation, reference):
    if kind == "algebra":
        return {"identity": observation["identity"] is not None,
                "left_cancel": observation["left_cancel"], "right_cancel": observation["right_cancel"],
                "associative": observation["associative"]}
    return {"betti_reference": observation["betti"] == reference["betti"],
            "connected": observation["betti"][0] == 1, "no_beats": not observation["beats"]}


def _exposure(spec, observations, paths):
    task = "associative" if spec["kind"] == "algebra" else "betti_reference"
    semantic = [_predicates(spec["kind"], observation, observations[0]) for observation in observations]
    rows = []
    for values in semantic:
        for collinear in (True, False):
            rows.append({"predicates": {**values, "anchor_collinearity": collinear}, "task": values[task]})
    classification = classify_truth_table(rows, 0)
    catalogue = []
    for name in sorted(rows[0]["predicates"]):
        warrant = classification["classes"][name]
        exposed, witness, missing = None, None, None
        if warrant == "Incidental":
            if name == "anchor_collinearity":
                exposed = spec["layout_enabled"]
                if exposed:
                    witness = [{"type": "layout", "value": "1"}]
                else:
                    missing = {"type": "layout", "value": "1"}
            else:
                target = next(i for i, values in enumerate(semantic) if not values[name])
                exposed, witness = True, deepcopy(paths[target])
        catalogue.append({"id": name, "primitive": "collinearity" if name == "anchor_collinearity" else "raw_semantic",
                          "initial_truth": rows[0]["predicates"][name],
                          "warrant": warrant, "exposed": exposed, "witness": witness,
                          "missing_gesture": missing})
    return {"task": task, "certificate_convention": "agreement_with_initial_truth_values",
            "minimal_certificates": classification["minimal_certificates"],
            "catalogue": catalogue,
            "complete": all(cue["exposed"] for cue in catalogue if cue["warrant"] == "Incidental"),
            "truth_cell_count": len(rows),
            "layout_truth_cells": ["layout=0", "layout!=0"],
            "reachability": "Every listed semantic state is reachable; an absent layout gesture fixes layout=0."}


def analyze(spec):
    """Exhaustively certify the finite family and its exact gesture graph.

    The finite graph is quotiented by display permutations and layout.  Every
    semantic projection is independent of these two coordinates, which proves
    the corresponding claims for all permutations and all rational layouts.
    Layout's Boolean cue has precisely the two truth cells 0 and nonzero; both
    cells remain in the warrant domain when the layout gesture is absent.
    """
    validate(spec)
    kind = spec["kind"]
    states, paths, transitions, retracts = (_algebra_graph if kind == "algebra" else _order_graph)(spec)
    observations = [_observe(spec, state) for state in states]
    values = [_law_values(kind, observation, observations[0]) for observation in observations]
    signatures = [_signature(kind, observation) for observation in observations]
    gesture_names = ["choose", "edit", "reset", "swap"] if kind == "algebra" else ["toggle", "collapse", "reset"]
    if spec["layout_enabled"]:
        gesture_names.append("layout")
    counts = {name: (None if name == "layout" else 0) for name in gesture_names}
    crossings = {name: {"count": 0, "witness": None} for name in gesture_names}
    laws = []
    for name, tier, protocol in _law_definitions(kind):
        checks = {}
        for gesture in gesture_names:
            gauge = gesture in ("layout", "swap")
            checks[gesture] = {"classification": "preserves", "method": "gauge_independence" if gauge else "exhaustive",
                               "checked_transitions": None if gauge else 0, "truth_changes": 0,
                               "true_to_false": 0, "preserves_when_true": True, "counterexample": None}
        laws.append({"id": name, "native_tier": tier, "native_protocol": protocol,
                     "initial_holds": values[0][name], "family_holds": all(value[name] for value in values),
                     "counterexample_state": next((i for i, value in enumerate(values) if not value[name]), None),
                     "gestures": checks})
    for source, action, target in transitions:
        gesture = action["type"]
        counts[gesture] += 1
        event = {"source": source, "action": action, "target": target}
        if signatures[source] != signatures[target]:
            crossings[gesture]["count"] += 1
            if crossings[gesture]["witness"] is None:
                crossings[gesture]["witness"] = event
        for law in laws:
            check = law["gestures"][gesture]
            if check["checked_transitions"] is not None:
                check["checked_transitions"] += 1
            before, after = values[source][law["id"]], values[target][law["id"]]
            if before != after:
                check["classification"] = "crosses"
                check["truth_changes"] += 1
                check["true_to_false"] += int(before and not after)
                check["preserves_when_true"] = check["true_to_false"] == 0
                if check["counterexample"] is None:
                    check["counterexample"] = {**event, "before": before, "after": after}
    classes, class_index = [], {}
    for i, signature in enumerate(signatures):
        key = json.dumps(signature, separators=(",", ":"))
        if key not in class_index:
            class_index[key] = len(classes)
            classes.append({"signature": signature, "states": []})
        classes[class_index[key]]["states"].append(i)
    records = []
    for state, observation in zip(states, observations):
        record = {"state": state, "observation": observation}
        if kind == "order":
            simplices, ranks, _ = _order_complex(tuple(state["active"]), tuple(map(tuple, observation["closure"])))
            record["complex"] = {"simplices": [[list(simplex) for simplex in degree] for degree in simplices],
                                 "boundary_ranks": list(ranks)}
        records.append(record)
    scope = {
        "kind": kind,
        "initial_size_range": [3, MAX_SIZE],
        "layout_domain": ["-1", "1"],
        "warrant_domain_includes_disabled_layouts": True,
        "finite_graph_quotient": "Display permutations and rational layout coordinates are omitted from the semantic graph.",
        "finite_graph_counting": "Each declared discrete action is counted at each canonical semantic state; swaps use all ordered position pairs.",
        "boundary_claim": "A discrete transition crosses the declared signature boundary exactly when its source and target signatures differ.",
        "unsupported_languages": "rejected",
    }
    if kind == "algebra":
        scope.update({"family": "Every supplied base and every replacement of at most one entry of that selected base.",
                      "edit_semantics": "Each diagnostic edit replaces the previous edit relative to the selected base.",
                      "table_names_used_for_dispatch": False,
                      "native_tiers_are_separate_from_gesture_preservation": True})
        panes = {"operation_table": ["table", "order"], "translations": ["translations", "left_collision", "right_collision"],
                 "law_diagnostics": ["identity", "associative", "assoc_witness", "left_cancel", "right_cancel"]}
        signature_fields = ["identity_exists", "left_cancel", "right_cancel", "associative"]
        state_fields, gauge_fields = ["base", "edit", "order", "layout"], ["order", "layout"]
    else:
        scope.update({"family": "All generator states reachable by the declared toggles, legal beat collapses, and reset.",
                      "fixed_linear_extension": "Every generator and editable pair satisfies a<b.",
                      "maximum_reachable_states": MAX_ORDER_STATES,
                      "open_convention": "Downsets are declared open.",
                      "homology_coefficients": "Q",
                      "topology_limit": "Betti vectors are rational homology invariants, not a complete homotopy classification; each beat deletion has a separate monotone retraction certificate."})
        panes = {"hasse": ["active", "covers"], "open_incidence": ["active", "opens"],
                 "topology": ["closure", "beats", "betti"]}
        signature_fields = ["betti", "beat_points", "open_count"]
        state_fields, gauge_fields = ["active", "edges", "layout"], ["layout"]
    return {"laws": laws,
            "strata": {"kind": "finite_signature_partition", "signature_fields": signature_fields,
                       "classes": classes, "crossings": crossings,
                       "layout_cue_boundary": {"parameter": "layout", "equation": "layout=0",
                                               "locus": ["0"] if spec["layout_enabled"] else [],
                                               "dimension": 0 if spec["layout_enabled"] else -1,
                                               "leaf_dimension": 1 if spec["layout_enabled"] else 0,
                                               "gesture_enabled": spec["layout_enabled"]}},
            "exposure": _exposure(spec, observations, paths),
            "synchronization": {"state_fields": state_fields, "panes": panes,
                                "rule": "all panes are recomputed from one canonical state", "gauge_fields": gauge_fields},
            "scope": scope,
            "finite": {"states": records, "gesture_counts": counts, "reachable_state_count": len(states),
                       "beat_retracts": retracts}}


def replay_actions(spec):
    """Choose deterministic legal demonstrations from the input, never its ID."""
    validate(spec)
    actions = []
    if spec["layout_enabled"]:
        actions.extend([{"type": "layout", "value": "1"}, {"type": "layout", "value": "0"}])
    if spec["kind"] == "algebra":
        n = len(spec["tables"][0]["cells"])
        actions.append({"type": "swap", "a": 0, "b": n - 1})
        for index in range(len(spec["tables"])):
            actions.append({"type": "choose", "index": index})
            value = (spec["tables"][index]["cells"][0][0] + 1) % n
            actions.append({"type": "edit", "row": 0, "col": 0, "value": value})
        actions.append({"type": "reset"})
        return actions
    state = _initial(spec)
    for action in actions:
        state = _step(spec, state, action)
    candidates = sorted(map(tuple, spec["editable_pairs"]))
    chosen = None
    initial_betti = _order_observe(spec, state)["betti"]
    for a, b in candidates:
        action = {"type": "toggle", "a": a, "b": b}
        trial = _step(spec, state, action)
        observation = _order_observe(spec, trial)
        if chosen is None:
            chosen = action
        if observation["beats"] or observation["betti"] != initial_betti:
            chosen = action
            break
    if chosen is not None:
        actions.append(chosen)
        state = _step(spec, state, chosen)
    while True:
        beats = _order_observe(spec, state)["beats"]
        if not beats:
            break
        action = {"type": "collapse", "point": beats[0]["point"]}
        actions.append(action)
        state = _step(spec, state, action)
    actions.append({"type": "reset"})
    return actions
