#!/usr/bin/env python3
"""Q88 independent finite checker.  This module imports only Python stdlib.

The observation optimizer evaluates reachable belief subsets in increasing
cardinality; navigation distances use Floyd--Warshall.  No producer code or
certificate-supplied semantics participate in verification.
"""

import argparse
import copy
import hashlib
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path


class Rejection(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Rejection(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def load_json_text(text):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result

    def forbidden_number(value):
        raise Rejection("floats and nonfinite JSON numbers are forbidden: " + value)

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_float=forbidden_number,
                          parse_constant=forbidden_number)
    except (json.JSONDecodeError, UnicodeError) as error:
        raise Rejection("invalid JSON: " + str(error)) from error


def load_json(path):
    return load_json_text(Path(path).read_text(encoding="utf-8"))


def exact_keys(value, keys, where):
    require(type(value) is dict, where + " must be a dictionary")
    require(set(value) == set(keys), where + " fields disagree: " + repr(sorted(set(value) ^ set(keys))))


def identifier(value, where):
    require(type(value) is str and bool(value), where + " must be a nonempty string")
    return value


def integer(value, where):
    require(type(value) is int, where + " must be an integer, excluding Boolean")
    return value


def integral_value(value, where):
    """Integer-valued expression outputs admit exact integral rationals."""
    if isinstance(value, Fraction):
        require(value.denominator == 1, where + " must be integer-valued")
        return value.numerator
    return integer(value, where)


def boolean(value, where):
    require(type(value) is bool, where + " must be Boolean")
    return value


def number(value, where):
    require(type(value) is int or isinstance(value, Fraction), where + " must be an exact number, excluding Boolean")
    return value


def sequence(value, where):
    require(type(value) is list, where + " must be an array")
    return value


def rational_text(value):
    value = Fraction(number(value, "rational"))
    return str(value.numerator) + "/" + str(value.denominator)


def parse_rational(value, where, allow_integer=False):
    if allow_integer and type(value) is int:
        return Fraction(value)
    require(type(value) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)/[1-9][0-9]*", value) is not None,
            where + " must be a canonical rational string")
    result = Fraction(value)
    require(rational_text(result) == value, where + " is not canonical")
    return result


def semantic_json(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else {"rational": rational_text(value)}
    if type(value) in (list, tuple):
        return [semantic_json(item) for item in value]
    require(value is None or type(value) in (bool, int, str), "invalid semantic value")
    return value


def semantic_constant(value):
    if type(value) is dict:
        exact_keys(value, ["rational"], "semantic rational")
        result = parse_rational(value["rational"], "semantic rational")
        require(result.denominator != 1, "integral semantic rationals must be integers")
        return result
    if type(value) is list:
        return tuple(semantic_constant(item) for item in value)
    require(value is None or type(value) in (bool, int, str), "invalid serialized semantic constant")
    return value


def semantic_equal(left, right):
    return canonical(semantic_json(left)) == canonical(semantic_json(right))


FIXED_ARITIES = {"var": 1, "rat": 2, "if": 3, "not": 1, "eq": 2, "ne": 2,
                 "lt": 2, "le": 2, "sub": 2, "div": 2, "mod": 2, "xor": 2}
VARIADIC = {"add", "mul", "min", "max", "and", "or", "list"}


def validate_expression(expr, names, where="expression"):
    if expr is None or type(expr) in (bool, int, str):
        return
    require(type(expr) is list and len(expr) >= 1 and type(expr[0]) is str,
            where + " is not an expression")
    operation, args = expr[0], expr[1:]
    require(operation in FIXED_ARITIES or operation in VARIADIC, where + ": unknown operation " + operation)
    if operation in FIXED_ARITIES:
        require(len(args) == FIXED_ARITIES[operation], where + ": wrong arity for " + operation)
    if operation in ("min", "max"):
        require(bool(args), where + ": min/max requires an argument")
    if operation == "var":
        require(type(args[0]) is str and args[0] in names, where + ": unknown variable")
    elif operation == "rat":
        integer(args[0], where + " numerator")
        require(integer(args[1], where + " denominator") > 0, where + ": denominator must be positive")
    else:
        for arg in args:
            validate_expression(arg, names, where)


def evaluate(expr, assignment):
    if expr is None or type(expr) in (bool, int, str):
        return expr
    require(type(expr) is list and bool(expr) and type(expr[0]) is str, "invalid expression")
    operation, args = expr[0], expr[1:]
    require(operation in FIXED_ARITIES or operation in VARIADIC, "unknown operation: " + operation)
    if operation in FIXED_ARITIES:
        require(len(args) == FIXED_ARITIES[operation], "wrong expression arity")
    if operation == "var":
        require(type(args[0]) is str and args[0] in assignment, "unknown variable")
        return assignment[args[0]]
    if operation == "rat":
        numerator = integer(args[0], "rational numerator")
        denominator = integer(args[1], "rational denominator")
        require(denominator > 0, "rational denominator must be positive")
        return Fraction(numerator, denominator)
    if operation == "if":
        return evaluate(args[1] if boolean(evaluate(args[0], assignment), "if condition") else args[2], assignment)
    values = [evaluate(arg, assignment) for arg in args]
    if operation == "list":
        return tuple(values)
    if operation in ("eq", "ne"):
        result = semantic_equal(values[0], values[1])
        return result if operation == "eq" else not result
    if operation in ("and", "or", "not", "xor"):
        values = [boolean(value, operation + " operand") for value in values]
        if operation == "and":
            return all(values)
        if operation == "or":
            return any(values)
        if operation == "not":
            return not values[0]
        return values[0] != values[1]
    if operation == "mod":
        left, right = [integral_value(value, "mod operand") for value in values]
        require(right > 0, "mod divisor must be positive")
        return left % right
    values = [number(value, operation + " operand") for value in values]
    if operation == "add":
        return sum(values)
    if operation == "mul":
        result = 1
        for value in values:
            result *= value
        return result
    if operation == "min" or operation == "max":
        require(bool(values), "min/max requires at least one argument")
        return (min if operation == "min" else max)(values)
    if operation == "sub":
        return values[0] - values[1]
    if operation == "div":
        require(values[1] != 0, "division by zero")
        return Fraction(values[0]) / Fraction(values[1])
    if operation == "lt":
        return values[0] < values[1]
    if operation == "le":
        return values[0] <= values[1]
    raise Rejection("unimplemented operation: " + operation)


def indexed_records(records, where):
    sequence(records, where)
    result = {}
    for record in records:
        require(type(record) is dict and "id" in record, where + " record needs id")
        key = identifier(record["id"], where + " id")
        require(key not in result, where + " has duplicate id " + key)
        result[key] = record
    return result


ATTRIBUTES = {"x", "y", "hue", "number", "shape"}
PROJECTIONS = ("full", "hue", "grid", "both")
CERTIFICATE_SCOPE = {
    "mathematical": "Exact finite declared states, native calls, projections, costs, candidate layouts, and guarded edits.",
    "empirical_assumptions": [],
    "empirical_claims": [],
    "optimality_domain": "Declared repaired layouts; per-task worst-case costs summed with fresh starts.",
    "bridge_domain": "Canonical full structured editing views, not projected viewport observations.",
}


def project_scene(scene, projection, epsilon):
    require(projection in PROJECTIONS, "unknown projection")
    result = copy.deepcopy(scene)
    for attrs in result.values():
        if projection in ("grid", "both"):
            for name in ("x", "y"):
                quotient = Fraction(attrs[name]) / epsilon
                attrs[name] = rational_text(quotient.numerator // quotient.denominator)
        if projection in ("hue", "both") and attrs["hue"] in ("red", "green"):
            attrs["hue"] = "merged"
    return result


def primitive(call, scene):
    operation = call["op"]
    if operation == "attr":
        return scene[call["entity"]][call["attr"]]
    if operation in ("same_x", "same_y", "same_hue"):
        attribute = operation[5:]
        values = [scene[name][attribute] for name in call["entities"]]
        return all(value == values[0] for value in values[1:])
    if operation in ("le_x", "le_y"):
        attribute = operation[3:]
        return Fraction(scene[call["left"]][attribute]) <= Fraction(scene[call["right"]][attribute])
    if operation == "collinear":
        points = [(Fraction(scene[name]["x"]), Fraction(scene[name]["y"])) for name in call["entities"]]
        return all((b[0] - a[0]) * (c[1] - a[1]) == (b[1] - a[1]) * (c[0] - a[0])
                   for a, b, c in itertools.combinations(points, 3))
    if operation == "in_rect":
        point, low, high = [scene[call[key]] for key in ("point", "low", "high")]
        for coordinate in ("x", "y"):
            require(Fraction(low[coordinate]) <= Fraction(high[coordinate]), "rectangle bounds are reversed")
        return all(Fraction(low[c]) <= Fraction(point[c]) <= Fraction(high[c]) for c in ("x", "y"))
    raise Rejection("unknown primitive operation")


def convert_to_linear(visual):
    groups = []
    for plural, singular in (("entities", "entity"), ("witnesses", "witness"), ("actions", "action")):
        groups.append({"tag": plural, "children": [
            {"tag": singular, "key": record["id"], "fields": {key: copy.deepcopy(value)
                for key, value in record.items() if key != "id"}}
            for record in visual[plural]]})
    return {"tag": "subject", "context": copy.deepcopy(visual["context"]),
            "children": groups, "access": copy.deepcopy(visual["access"])}


def convert_to_visual(linear):
    exact_keys(linear, ("tag", "context", "children", "access"), "linear view")
    require(linear["tag"] == "subject", "linear root tag must be subject")
    groups = sequence(linear["children"], "linear sections")
    require(len(groups) == 3, "linear view needs exactly three sections")
    result = {"context": copy.deepcopy(linear["context"]), "access": copy.deepcopy(linear["access"])}
    for group, plural, singular in zip(groups, ("entities", "witnesses", "actions"), ("entity", "witness", "action")):
        exact_keys(group, ("tag", "children"), "linear section")
        require(group["tag"] == plural, "linear section order/tag mismatch")
        result[plural] = []
        for child in sequence(group["children"], "linear records"):
            exact_keys(child, ("tag", "key", "fields"), "linear record")
            require(child["tag"] == singular, "linear record tag mismatch")
            identifier(child["key"], "linear key")
            require(type(child["fields"]) is dict and "id" not in child["fields"], "invalid linear fields")
            result[plural].append(dict(id=child["key"], **copy.deepcopy(child["fields"])))
    return result


class Model:
    def __init__(self, subject):
        exact_keys(subject, ("schema", "id", "title", "description", "variables", "constraint", "entities",
                             "witnesses", "actions", "tasks", "laws", "layouts", "summary"), "subject")
        require(subject["schema"] == "q88-subject-1", "unknown subject schema")
        self.subject = copy.deepcopy(subject)
        self.id = identifier(subject["id"], "subject id")
        for key in ("title", "description"):
            require(type(subject[key]) is str, key + " must be a string")
        self.variables = {}
        for variable in sequence(subject["variables"], "variables"):
            exact_keys(variable, ("name", "domain"), "variable")
            name = identifier(variable["name"], "variable name")
            require(name not in self.variables, "duplicate variable name")
            domain = sequence(variable["domain"], "variable domain")
            require(bool(domain), "variable domain must be nonempty")
            for value in domain:
                integer(value, "domain value")
            require(len(set(domain)) == len(domain), "duplicate domain value")
            self.variables[name] = domain
        self.entities = indexed_records(subject["entities"], "entities")
        self.witnesses = indexed_records(subject["witnesses"], "witnesses")
        self.actions = indexed_records(subject["actions"], "actions")
        require("noop" not in self.actions, "noop is a reserved action id")
        self.tasks = indexed_records(subject["tasks"], "tasks")
        self.laws = indexed_records(subject["laws"], "laws")
        self.layouts = indexed_records(subject["layouts"], "layouts")
        require(bool(self.layouts), "at least one layout is required")
        self._validate_semantic_declarations()
        names = list(self.variables)
        self.states = []
        for values in itertools.product(*(self.variables[name] for name in names)):
            assignment = dict(zip(names, values))
            if boolean(evaluate(subject["constraint"], assignment), "constraint"):
                self.states.append(assignment)
        require(len(self.states) >= 2, "at least two legal states are required")
        self.state_lookup = {tuple(state[name] for name in names): index for index, state in enumerate(self.states)}
        self.answer_values = [[evaluate(task["expr"], state) for task in self.tasks.values()] for state in self.states]
        self.answers = [semantic_json(row) for row in self.answer_values]
        require(len({canonical(row) for row in self.answers}) > 1, "at least one nonconstant task is required")
        self.entity_rows, self.witness_rows, self.action_rows = [], [], []
        self.summary_values = []
        for state_index, state in enumerate(self.states):
            for law in self.laws.values():
                require(boolean(evaluate(law["expr"], state), "law " + law["id"]),
                        "false law " + law["id"] + " at state " + str(state_index))
            self.entity_rows.append([{**{key: copy.deepcopy(entity[key]) for key in ("id", "label", "kind", "incidence")},
                                      "value": semantic_json(evaluate(entity["value"], state))}
                                     for entity in self.entities.values()])
            self.witness_rows.append([{**{key: copy.deepcopy(witness[key]) for key in ("id", "label", "kind", "incidence")},
                                       "active": boolean(evaluate(witness["when"], state), "witness guard"),
                                       "value": semantic_json(evaluate(witness["value"], state))}
                                      for witness in self.witnesses.values()])
            enabled = []
            for declaration_index, action in enumerate(self.actions.values()):
                if boolean(evaluate(action["guard"], state), "action guard"):
                    target = dict(state)
                    for name, expr in action["updates"].items():
                        target[name] = integral_value(evaluate(expr, state), "action update")
                    key = tuple(target[name] for name in names)
                    require(key in self.state_lookup, "action " + action["id"] + " leaves the legal state set")
                    enabled.append({"id": action["id"], "label": action["label"], "source": state_index,
                                    "target": self.state_lookup[key], "witnesses": list(action["witnesses"]),
                                    "anchor": [rational_text(80 + 120 * declaration_index), "420/1"]})
            self.action_rows.append(enabled)
            self.summary_values.append(semantic_json([evaluate(expr, state) for expr in subject["summary"]]))
        self.layout_data = {}
        self._certificate = None
        for layout in self.layouts.values():
            self._prepare_layout(layout)

    def _expr(self, expression, where):
        validate_expression(expression, self.variables, where)

    def _validate_semantic_declarations(self):
        self._expr(self.subject["constraint"], "constraint")
        for entity in self.entities.values():
            exact_keys(entity, ("id", "label", "kind", "value", "incidence"), "entity")
            require(type(entity["label"]) is str, "entity label must be a string")
            require(entity["kind"] in ("point", "edge", "token"), "unknown entity kind")
            incidence = sequence(entity["incidence"], "entity incidence")
            require(all(type(ref) is str and ref in self.entities for ref in incidence), "dangling entity incidence")
            if entity["kind"] == "point":
                require(not incidence, "point incidence must be empty")
            if entity["kind"] == "edge":
                require(len(incidence) == 2, "edge requires two incidences")
            self._expr(entity["value"], "entity value")
        for witness in self.witnesses.values():
            exact_keys(witness, ("id", "label", "kind", "when", "value", "incidence"), "witness")
            require(type(witness["label"]) is str, "witness label must be a string")
            identifier(witness["kind"], "witness kind")
            require(all(type(ref) is str and ref in self.entities for ref in sequence(witness["incidence"], "witness incidence")),
                    "dangling witness incidence")
            self._expr(witness["when"], "witness condition")
            self._expr(witness["value"], "witness value")
        for action in self.actions.values():
            exact_keys(action, ("id", "label", "guard", "updates", "witnesses"), "action")
            require(type(action["label"]) is str, "action label must be a string")
            self._expr(action["guard"], "action guard")
            require(type(action["updates"]) is dict and set(action["updates"]) <= set(self.variables), "illegal update variable")
            for expr in action["updates"].values():
                self._expr(expr, "action update")
            require(all(type(ref) is str and ref in self.witnesses for ref in sequence(action["witnesses"], "action witnesses")),
                    "dangling action witness")
        for task in self.tasks.values():
            exact_keys(task, ("id", "label", "expr"), "task")
            require(type(task["label"]) is str, "task label must be a string")
            self._expr(task["expr"], "task expression")
        for law in self.laws.values():
            exact_keys(law, ("id", "expr"), "law")
            self._expr(law["expr"], "law expression")
        for expr in sequence(self.subject["summary"], "summary"):
            self._expr(expr, "summary expression")

    def _validate_call(self, call, sequential, access):
        operation = call.get("op")
        base = {"id", "op"} | ({"site"} if sequential else set())
        if operation == "attr":
            exact_keys(call, base | {"entity", "attr"}, "attribute call")
            require(call["entity"] in self.entities and call["attr"] in ATTRIBUTES, "invalid attribute selector")
        else:
            require(not sequential, "sequential calls must be scalar attribute reads")
            if operation in ("same_x", "same_y", "same_hue", "collinear"):
                exact_keys(call, base | {"entities"}, "equality call")
                refs = sequence(call["entities"], "call selectors")
                require(len(refs) >= (3 if operation == "collinear" else 2), "too few geometric selectors")
                require(all(type(ref) is str and ref in self.entities for ref in refs), "dangling geometric selector")
            elif operation in ("le_x", "le_y"):
                exact_keys(call, base | {"left", "right"}, "order call")
                require(call["left"] in self.entities and call["right"] in self.entities, "dangling order selector")
            elif operation == "in_rect":
                exact_keys(call, base | {"point", "low", "high"}, "rectangle call")
                require(all(call[key] in self.entities for key in ("point", "low", "high")), "dangling rectangle selector")
            else:
                raise Rejection("unknown primitive operation: " + repr(operation))
        if sequential:
            require(type(call["site"]) is str and access["entity_sites"][call["entity"]] == call["site"],
                    "sequential site must be the selected entity's site")

    def _prepare_layout(self, layout):
        exact_keys(layout, ("id", "label", "attrs", "visual", "sequential", "access", "redundancy", "claims", "epsilon"), "layout")
        require(type(layout["label"]) is str, "layout label must be a string")
        validate_expression(layout["epsilon"], {}, "epsilon")
        epsilon = Fraction(number(evaluate(layout["epsilon"], {}), "epsilon"))
        require(epsilon > 0, "epsilon must be positive")
        exact_keys(layout["attrs"], self.entities, "layout attributes")
        for attrs in layout["attrs"].values():
            exact_keys(attrs, ATTRIBUTES, "entity attributes")
            for expr in attrs.values():
                self._expr(expr, "attribute expression")
        access = layout["access"]
        exact_keys(access, ("root", "nodes", "entity_sites"), "accessibility tree")
        nodes = indexed_records(access["nodes"], "accessibility nodes")
        require(type(access["root"]) is str and access["root"] in nodes, "unknown accessibility root")
        parents = {}
        for node in nodes.values():
            exact_keys(node, ("id", "children"), "accessibility node")
            children = sequence(node["children"], "node children")
            require(all(type(child) is str and child in nodes for child in children), "dangling accessibility child")
            require(len(set(children)) == len(children), "duplicate child")
            for child in children:
                require(child not in parents, "accessibility node has more than one parent")
                parents[child] = node["id"]
        require(access["root"] not in parents and set(parents) == set(nodes) - {access["root"]}, "invalid rooted tree parents")
        visited, pending = set(), [access["root"]]
        while pending:
            current = pending.pop()
            require(current not in visited, "accessibility cycle")
            visited.add(current)
            pending.extend(nodes[current]["children"])
        require(visited == set(nodes), "accessibility tree is disconnected")
        exact_keys(access["entity_sites"], self.entities, "entity sites")
        sites = list(access["entity_sites"].values())
        require(all(type(site) is str and site in nodes for site in sites), "dangling entity site")
        require(len(set(sites)) == len(sites), "multiple entities assigned to one site")
        visual = indexed_records(layout["visual"], "visual calls")
        sequential = indexed_records(layout["sequential"], "sequential calls")
        for call in visual.values():
            self._validate_call(call, False, access)
        for call in sequential.values():
            self._validate_call(call, True, access)
        redundancy = indexed_records(layout["redundancy"], "redundancy candidates")
        addressed = set()
        for candidate in redundancy.values():
            exact_keys(candidate, ("id", "entity", "expr"), "redundancy candidate")
            require(candidate["entity"] in self.entities and candidate["entity"] not in addressed, "duplicate/dangling redundancy entity")
            addressed.add(candidate["entity"])
            self._expr(candidate["expr"], "redundancy expression")
        claims = indexed_records(layout["claims"], "claims")
        for claim in claims.values():
            exact_keys(claim, ("id", "probe", "task", "answer"), "claim")
            require(claim["probe"] in visual and visual[claim["probe"]]["op"] != "attr", "claim needs a Boolean visual probe")
            require(claim["task"] in self.tasks, "dangling claim task")
            semantic_constant(claim["answer"])
        raw = []
        candidate_values = []
        for state in self.states:
            scene = {}
            for entity, attrs in layout["attrs"].items():
                values = {key: evaluate(expr, state) for key, expr in attrs.items()}
                values["x"] = rational_text(values["x"])
                values["y"] = rational_text(values["y"])
                require(type(values["hue"]) is str, "hue must be a string")
                if values["number"] is not None:
                    values["number"] = integral_value(values["number"], "number")
                values["shape"] = integral_value(values["shape"], "shape")
                require(values["shape"] >= 0, "shape must be nonnegative")
                scene[entity] = values
            raw.append(scene)
            row = []
            for candidate in redundancy.values():
                value = integral_value(evaluate(candidate["expr"], state), "redundant shape")
                require(value >= 0, "redundant shape must be nonnegative")
                row.append(value)
            candidate_values.append(row)
            for call in visual.values():
                primitive(call, scene)
        node_ids = list(nodes)
        distance = {left: {right: (0 if left == right else None) for right in node_ids} for left in node_ids}
        for parent, node in nodes.items():
            children = node["children"]
            for j, child in enumerate(children):
                distance[parent][child] = j + 1
                distance[child][parent] = 1
                if j:
                    distance[children[j - 1]][child] = 1
                    distance[child][children[j - 1]] = 1
        for middle in node_ids:
            for left in node_ids:
                if distance[left][middle] is None:
                    continue
                for right in node_ids:
                    if distance[middle][right] is not None:
                        candidate = distance[left][middle] + distance[middle][right]
                        if distance[left][right] is None or candidate < distance[left][right]:
                            distance[left][right] = candidate
        require(all(value is not None for row in distance.values() for value in row.values()), "unreachable read site")
        self.layout_data[layout["id"]] = {"epsilon": epsilon, "raw": raw, "candidate_values": candidate_values,
                                        "nodes": nodes, "parents": parents, "distance": distance,
                                        "repair_indices": None, "repaired": None, "minimal_repairs": None}

    def scenes_for_subset(self, layout_id, indices):
        layout, data = self.layouts[layout_id], self.layout_data[layout_id]
        scenes = copy.deepcopy(data["raw"])
        for state_index, scene in enumerate(scenes):
            for index in indices:
                candidate = layout["redundancy"][index]
                scene[candidate["entity"]]["shape"] = data["candidate_values"][state_index][index]
        return scenes

    def observation_rows(self, layout_id, scenes, reader, projection="full"):
        require(reader in ("vis", "seq"), "unknown reader")
        layout = self.layouts[layout_id]
        calls = layout["visual" if reader == "vis" else "sequential"]
        epsilon = self.layout_data[layout_id]["epsilon"]
        return [[primitive(call, projected) for call in calls]
                for projected in (project_scene(scene, projection, epsilon) for scene in scenes)]

    def adequate(self, observations):
        known = {}
        for row, answers in zip(observations, self.answers):
            signature, target = canonical(row), canonical(answers)
            if signature in known and known[signature] != target:
                return False
            known[signature] = target
        return True

    def ensure_repair(self, layout_id):
        data = self.layout_data[layout_id]
        if data["repair_indices"] is not None:
            return
        count = len(self.layouts[layout_id]["redundancy"])
        for cardinality in range(count + 1):
            adequate_subsets = []
            for indices in itertools.combinations(range(count), cardinality):
                scenes = self.scenes_for_subset(layout_id, indices)
                if all(self.adequate(self.observation_rows(layout_id, scenes, reader, projection))
                       for reader, projection in (("vis", "full"), ("seq", "full"), ("vis", "both"))):
                    adequate_subsets.append(indices)
            if adequate_subsets:
                data["repair_indices"] = adequate_subsets[0]
                data["repaired"] = self.scenes_for_subset(layout_id, adequate_subsets[0])
                candidates = self.layouts[layout_id]["redundancy"]
                data["minimal_repairs"] = [[candidates[index]["id"] for index in subset] for subset in adequate_subsets]
                return
        raise Rejection("no adequate redundant repair for layout " + layout_id)

    def audit(self, layout_id, scenes, reader, projection="full"):
        observations = self.observation_rows(layout_id, scenes, reader, projection)
        groups = {}
        for state, row in enumerate(observations):
            groups.setdefault(canonical(row), []).append(state)
        partition = sorted(groups.values(), key=lambda group: group[0])
        collisions = []
        task_ids = list(self.tasks)
        for left in range(len(self.states)):
            for right in range(left + 1, len(self.states)):
                if canonical(observations[left]) == canonical(observations[right]):
                    differing = [task_ids[j] for j in range(len(task_ids))
                                 if canonical(self.answers[left][j]) != canonical(self.answers[right][j])]
                    if differing:
                        collisions.append({"left": left, "right": right, "tasks": differing})
        claims = []
        if reader == "vis":
            layout = self.layouts[layout_id]
            probe_indices = {call["id"]: index for index, call in enumerate(layout["visual"])}
            for claim in layout["claims"]:
                j, q = probe_indices[claim["probe"]], task_ids.index(claim["task"])
                counterexample = next((state for state, row in enumerate(observations)
                                       if row[j] is True and canonical(self.answers[state][q]) != canonical(claim["answer"])), None)
                claims.append({"id": claim["id"], "sound": counterexample is None, "counterexample": counterexample})
        return {"adequate": not collisions, "observations": observations, "partition": partition,
                "collisions": collisions, "claims": claims}

    def optimal_readers(self, layout_id, reader, observations):
        layout, data = self.layouts[layout_id], self.layout_data[layout_id]
        sequential = reader == "seq"
        calls = layout["sequential" if sequential else "visual"]
        sites = [call["site"] if sequential else None for call in calls]
        root = layout["access"]["root"] if sequential else None
        positions = list(dict.fromkeys([root] + sites))
        state_count = len(self.states)
        full = (1 << state_count) - 1
        outcome_masks = []
        for j in range(len(calls)):
            grouped = {}
            for state, row in enumerate(observations):
                key = canonical(row[j])
                if key not in grouped:
                    grouped[key] = [row[j], 0]
                grouped[key][1] |= 1 << state
            outcome_masks.append([tuple(grouped[key]) for key in sorted(grouped)])

        def partition(mask, j):
            return [(value, mask & outcome) for value, outcome in outcome_masks[j] if mask & outcome]

        reachable, pending = {full}, [full]
        while pending:
            mask = pending.pop()
            for j in range(len(calls)):
                parts = partition(mask, j)
                if len(parts) > 1:
                    for _, child in parts:
                        if child not in reachable:
                            reachable.add(child)
                            pending.append(child)
        beliefs = sorted(reachable, key=lambda mask: (mask.bit_count(), mask))
        members = {mask: [state for state in range(state_count) if mask & (1 << state)] for mask in beliefs}
        cost_lists, policy_lists = [], []
        for task in range(len(self.tasks)):
            values, choices, leaves = {}, {}, {}
            for mask in beliefs:
                answers = {canonical(self.answers[state][task]) for state in members[mask]}
                if len(answers) == 1:
                    leaves[mask] = self.answers[members[mask][0]][task]
                    for position in positions:
                        values[(mask, position)] = 0
                    continue
                parts_by_probe = [partition(mask, j) for j in range(len(calls))]
                for position in positions:
                    best, selected = None, None
                    for j, parts in enumerate(parts_by_probe):
                        if len(parts) < 2:
                            continue
                        future = [values[(child, sites[j])] for _, child in parts]
                        if any(cost is None for cost in future):
                            continue
                        travel = data["distance"][position][sites[j]] if sequential else 0
                        candidate = travel + 1 + max(future)
                        if best is None or candidate < best:
                            best, selected = candidate, j
                    values[(mask, position)] = best
                    choices[(mask, position)] = selected

            def policy(mask, position):
                cost = values[(mask, position)]
                if cost is None:
                    return {"impossible": True, "cost": None}
                if mask in leaves:
                    return {"answer": copy.deepcopy(leaves[mask]), "cost": 0}
                selected = choices[(mask, position)]
                return {"probe": calls[selected]["id"], "cost": cost,
                        "branches": [{"value": copy.deepcopy(value), "tree": policy(child, sites[selected])}
                                     for value, child in partition(mask, selected)]}

            cost_lists.append(values[(full, root)])
            policy_lists.append(policy(full, root))
        return cost_lists, policy_lists

    def bridge_at(self, layout_id, state):
        self.ensure_repair(layout_id)
        scene = self.layout_data[layout_id]["repaired"][state]
        entities = [{**copy.deepcopy(record), "attrs": copy.deepcopy(scene[record["id"]])}
                    for record in self.entity_rows[state]]
        visual = {"context": {"world": self.id, "layout": layout_id, "state": state,
                              "values": copy.deepcopy(self.states[state])},
                  "entities": entities, "witnesses": copy.deepcopy(self.witness_rows[state]),
                  "actions": copy.deepcopy(self.action_rows[state]),
                  "access": copy.deepcopy(self.layouts[layout_id]["access"])}
        return {"visual": visual, "linear": convert_to_linear(visual)}

    def focus_ids(self, state):
        return (["e:" + key for key in self.entities] + ["w:" + key for key in self.witnesses]
                + ["a:" + action["id"] for action in self.action_rows[state]])

    def lens_for_bridge(self, bridge):
        size = len(self.states)
        get = [pair["linear"]["context"]["state"] for pair in bridge]
        put = [[convert_to_visual(bridge[target]["linear"])["context"]["state"] for target in range(size)]
               for _ in range(size)]
        inverse = (len({canonical(pair["visual"]) for pair in bridge}) == size
                   and len({canonical(pair["linear"]) for pair in bridge}) == size
                   and all(canonical(convert_to_visual(pair["linear"])) == canonical(pair["visual"])
                           and canonical(convert_to_linear(pair["visual"])) == canonical(pair["linear"])
                           for pair in bridge))
        getput = all(put[source][get[source]] == source for source in range(size))
        putget = all(get[put[source][target]] == target for source in range(size) for target in range(size))
        putput = all(put[put[source][middle]][target] == put[source][target]
                     for source in range(size) for middle in range(size) for target in range(size))
        commute = True
        for state, pair in enumerate(bridge):
            decoded = convert_to_visual(pair["linear"])
            linear_actions = {record["id"]: record for record in decoded["actions"]}
            for action in pair["visual"]["actions"]:
                other = linear_actions.get(action["id"])
                commute = commute and other is not None and canonical(other) == canonical(action)
                if other is not None:
                    commute = commute and get[action["target"]] == other["target"]
            commute = commute and pair["visual"]["context"]["state"] == state
        return {"get": get, "put": put, "getput": getput, "putget": putget, "putput": putput,
                "inverse": inverse, "actions_commute": commute,
                "focus_ids": [self.focus_ids(state) for state in range(size)]}

    def summary_report(self):
        semantic_records = []
        for state in range(len(self.states)):
            semantic_records.append({
                "entities": [{key: copy.deepcopy(record[key]) for key in ("id", "kind", "incidence", "value")}
                             for record in self.entity_rows[state]],
                "witnesses": copy.deepcopy(self.witness_rows[state]),
                "actions": [{"id": action["id"], "label": action["label"],
                             "target": copy.deepcopy(self.states[action["target"]]),
                             "witnesses": copy.deepcopy(action["witnesses"])}
                            for action in self.action_rows[state]],
                "answers": self.answers[state]})
        collisions, state_collisions = [], []
        task_ids, witness_ids = list(self.tasks), list(self.witnesses)
        for left in range(len(self.states)):
            for right in range(left + 1, len(self.states)):
                if canonical(self.summary_values[left]) != canonical(self.summary_values[right]):
                    continue
                state_collisions.append({"left": left, "right": right})
                if canonical(semantic_records[left]) == canonical(semantic_records[right]):
                    continue
                collisions.append({"left": left, "right": right,
                                   "tasks": [key for j, key in enumerate(task_ids)
                                             if canonical(self.answers[left][j]) != canonical(self.answers[right][j])],
                                   "witnesses": [key for j, key in enumerate(witness_ids)
                                                 if canonical(self.witness_rows[left][j]) != canonical(self.witness_rows[right][j])]})
        return {"observations": copy.deepcopy(self.summary_values),
                "state_injective": not state_collisions, "state_collisions": state_collisions,
                "collisions": collisions}

    def expected_certificate(self):
        if self._certificate is not None:
            return copy.deepcopy(self._certificate)
        results = []
        for layout_id, layout in self.layouts.items():
            self.ensure_repair(layout_id)
            data = self.layout_data[layout_id]
            audits = {}
            for repair_name, scenes in (("raw", data["raw"]), ("repaired", data["repaired"])):
                for projection in PROJECTIONS:
                    audits[projection + "/" + repair_name] = self.audit(layout_id, scenes, "vis", projection)
                audits["seq/" + repair_name] = self.audit(layout_id, scenes, "seq")
            costs, policies = {}, {}
            for reader, case in (("vis", "full/repaired"), ("seq", "seq/repaired"), ("coarse", "both/repaired")):
                costs[reader], policies[reader] = self.optimal_readers(layout_id, reader, audits[case]["observations"])
            vector = [None if any(value is None for value in costs[reader]) else sum(costs[reader])
                      for reader in ("vis", "seq", "coarse")]
            bridge = [self.bridge_at(layout_id, state) for state in range(len(self.states))]
            results.append({"id": layout_id,
                            "repair": [layout["redundancy"][index]["id"] for index in data["repair_indices"]],
                            "minimal_repairs": copy.deepcopy(data["minimal_repairs"]),
                            "scenes": {"raw": copy.deepcopy(data["raw"]), "repaired": copy.deepcopy(data["repaired"])},
                            "audits": audits, "costs": costs, "policies": policies, "vector": vector,
                            "bridge": bridge, "lens": self.lens_for_bridge(bridge)})
        ids = [result["id"] for result in results]
        vectors = [tuple((1, 0) if value is None else (0, value) for value in result["vector"]) for result in results]
        front = [ids[j] for j, vector in enumerate(vectors)
                 if not any(all(a <= b for a, b in zip(other, vector)) and any(a < b for a, b in zip(other, vector))
                            for i, other in enumerate(vectors) if i != j)]
        minimizers = {reader: [ids[j] for j, vector in enumerate(vectors)
                              if vector[coordinate] == min(other[coordinate] for other in vectors)]
                      for coordinate, reader in enumerate(("vis", "seq", "coarse"))}
        simultaneous = [key for key in ids if all(key in subset for subset in minimizers.values())]
        inversions = [[ids[i], ids[j]] for i, left in enumerate(vectors) for j, right in enumerate(vectors)
                      if left[0] < right[0] and left[1] > right[1]]
        result = {"schema": "q88-certificate-1", "scope": copy.deepcopy(CERTIFICATE_SCOPE),
                  "subject_hash": hashlib.sha256(canonical(self.subject).encode("utf-8")).hexdigest(),
                  "subject": self.id, "states": copy.deepcopy(self.states), "answers": copy.deepcopy(self.answers),
                  "laws": list(self.laws), "layouts": results,
                  "pareto": {"front": front, "minimizers": minimizers, "simultaneous": simultaneous, "inversions": inversions},
                  "summary": self.summary_report()}
        self._certificate = result
        return copy.deepcopy(result)

    def query(self, request):
        require(type(request) is dict, "query request must be a dictionary")
        require({"kind", "layout", "state"} <= set(request), "query needs kind, layout, state")
        if "world" in request:
            require(request["world"] == self.id, "query names another world")
        layout_id = request["layout"]
        require(type(layout_id) is str and layout_id in self.layouts, "query names an unknown layout")
        state = integer(request["state"], "query state")
        require(0 <= state < len(self.states), "query state out of range")
        kind = request["kind"]
        common = {"kind", "layout", "state", "world"}
        allowed = {
            "view": common | {"projection", "repaired"},
            "observe": common | {"projection", "repaired", "reader"},
            "step": common | {"action"}, "pointer": common | {"x", "y"},
            "navigate": common | {"site", "focus", "key"},
        }
        require(type(kind) is str and kind in allowed and set(request) <= allowed[kind], "unknown query kind or fields")
        self.ensure_repair(layout_id)
        if kind in ("view", "observe"):
            projection = request.get("projection", "full")
            require(projection in PROJECTIONS, "unknown projection")
            repaired = boolean(request.get("repaired", True), "repaired option")
            scene = project_scene(self.layout_data[layout_id]["repaired" if repaired else "raw"][state],
                                  projection, self.layout_data[layout_id]["epsilon"])
            if kind == "observe":
                reader = request.get("reader")
                require(reader in ("vis", "seq"), "observe needs vis or seq reader")
                return [primitive(call, scene) for call in self.layouts[layout_id]["visual" if reader == "vis" else "sequential"]]
            return {**self.bridge_at(layout_id, state), "answers": copy.deepcopy(self.answers[state]),
                    "focus_ids": self.focus_ids(state), "scene": scene}
        if kind == "step":
            action = request.get("action")
            require(type(action) is str, "step action must be a string")
            if action == "noop":
                return {"state": state, "accepted": True, "action": "noop", "reason": "legal"}
            for record in self.action_rows[state]:
                if record["id"] == action:
                    return {"state": record["target"], "accepted": True, "action": action, "reason": "legal"}
            return {"state": state, "accepted": False, "action": None, "reason": "illegal"}
        if kind == "pointer":
            require("x" in request and "y" in request, "pointer needs x and y")
            x = parse_rational(request["x"], "pointer x", True)
            y = parse_rational(request["y"], "pointer y", True)
            choices = [("noop", state, Fraction(20), Fraction(420))]
            choices += [(action["id"], action["target"], Fraction(action["anchor"][0]), Fraction(action["anchor"][1]))
                        for action in self.action_rows[state]]
            distances = [(action, target, (x - ax) ** 2 + (y - ay) ** 2) for action, target, ax, ay in choices]
            minimum = min(distance for _, _, distance in distances)
            best = [(action, target) for action, target, distance in distances if distance == minimum]
            if len(best) == 1:
                action, target = best[0]
                result = {"state": target, "accepted": True, "action": action, "reason": "legal"}
            else:
                result = {"state": state, "accepted": False, "action": None, "reason": "tie"}
            result["distances"] = [{"action": action, "distance": rational_text(distance)} for action, _, distance in distances]
            return result
        require("key" in request and type(request["key"]) is str, "navigation needs key")
        require(("site" in request) != ("focus" in request), "navigate needs exactly one of site/focus")
        key = request["key"]
        if "focus" in request:
            ids = self.focus_ids(state)
            require(type(request["focus"]) is str and request["focus"] in ids, "unknown focus id")
            index = ids.index(request["focus"])
            if key in ("ArrowDown", "ArrowRight"):
                index = min(index + 1, len(ids) - 1)
            elif key in ("ArrowUp", "ArrowLeft"):
                index = max(0, index - 1)
            elif key == "Home":
                index = 0
            elif key == "End":
                index = len(ids) - 1
            else:
                raise Rejection("unknown focus navigation key")
            return {"focus": ids[index]}
        data = self.layout_data[layout_id]
        site = request["site"]
        require(type(site) is str and site in data["nodes"], "unknown navigation site")
        target, cost = site, 0
        parent = data["parents"].get(site)
        children = data["nodes"][site]["children"]
        if key == "parent":
            if parent is not None:
                target, cost = parent, 1
        elif key == "first_child":
            if children:
                target, cost = children[0], 1
        elif key in ("next_sibling", "previous_sibling"):
            if parent is not None:
                siblings = data["nodes"][parent]["children"]
                index = siblings.index(site) + (1 if key == "next_sibling" else -1)
                if 0 <= index < len(siblings):
                    target, cost = siblings[index], 1
        elif re.fullmatch(r"child:(?:0|[1-9][0-9]*)", key):
            index = int(key[6:])
            if index < len(children):
                target, cost = children[index], index + 1
        else:
            raise Rejection("unknown site navigation key")
        return {"site": target, "cost": cost, "accepted": cost != 0}


def verify_policy(model, layout_id, reader, task_index, tree, optimum, observations):
    layout, data = model.layouts[layout_id], model.layout_data[layout_id]
    sequential = reader == "seq"
    calls = layout["sequential" if sequential else "visual"]
    indices = {call["id"]: index for index, call in enumerate(calls)}
    root = layout["access"]["root"] if sequential else None

    def walk(belief, position, node):
        require(type(node) is dict, "policy node must be a dictionary")
        answers = {canonical(model.answers[state][task_index]) for state in belief}
        if "answer" in node:
            exact_keys(node, ("answer", "cost"), "policy leaf")
            require(integer(node["cost"], "policy leaf cost") == 0, "policy leaf cost must be zero")
            require(len(answers) == 1 and canonical(node["answer"]) in answers, "policy leaf is not an exact constant answer")
            return 0
        if "impossible" in node:
            exact_keys(node, ("impossible", "cost"), "impossible policy")
            require(node["impossible"] is True and node["cost"] is None, "invalid impossible policy")
            raise Rejection("impossible policy supplied below a finite policy")
        exact_keys(node, ("probe", "cost", "branches"), "policy branch")
        require(type(node["probe"]) is str and node["probe"] in indices, "policy names an unknown probe")
        reported = integer(node["cost"], "policy branch cost")
        require(reported > 0, "policy branch cost must be positive")
        j = indices[node["probe"]]
        grouped = {}
        for state in belief:
            grouped.setdefault(canonical(observations[state][j]), []).append(state)
        require(len(grouped) > 1, "policy call must be informative")
        branches = sequence(node["branches"], "policy branches")
        require(len(branches) == len(grouped), "policy outcome coverage mismatch")
        for branch in branches:
            exact_keys(branch, ("value", "tree"), "policy outcome")
        keys = [canonical(branch["value"]) for branch in branches]
        require(keys == sorted(grouped), "policy outcome order/values mismatch")
        site = calls[j]["site"] if sequential else None
        children = [walk(grouped[key], site, branch["tree"]) for key, branch in zip(keys, branches)]
        travel = data["distance"][position][site] if sequential else 0
        attained = travel + 1 + max(children)
        require(reported == attained, "policy branch reports an incorrect attained cost")
        return attained

    if optimum is None:
        exact_keys(tree, ("impossible", "cost"), "impossible policy")
        require(tree["impossible"] is True and tree["cost"] is None, "unjustified finite/impossible policy")
        return
    attained = walk(list(range(len(model.states))), root, tree)
    require(attained == optimum, "policy does not attain the independently computed optimum")


def first_difference(expected, actual, path="certificate"):
    if type(expected) is not type(actual):
        return path + ": type mismatch"
    if type(expected) is dict:
        if set(expected) != set(actual):
            return path + ": field mismatch"
        for key in expected:
            found = first_difference(expected[key], actual[key], path + "." + key)
            if found:
                return found
    elif type(expected) is list:
        if len(expected) != len(actual):
            return path + ": length mismatch"
        for index, (left, right) in enumerate(zip(expected, actual)):
            found = first_difference(left, right, path + "[" + str(index) + "]")
            if found:
                return found
    elif expected != actual:
        return path + ": value mismatch"
    return None


def verify_certificate(model, certificate):
    expected = model.expected_certificate()
    exact_keys(certificate, expected, "certificate")
    supplied_layouts = sequence(certificate["layouts"], "certificate layouts")
    require(len(supplied_layouts) == len(expected["layouts"]), "certificate layout count mismatch")
    for actual, reference in zip(supplied_layouts, expected["layouts"]):
        exact_keys(actual, reference, "layout certificate")
        require(actual["id"] == reference["id"], "layout order/id mismatch")
        for reader, case in (("vis", "full/repaired"), ("seq", "seq/repaired"), ("coarse", "both/repaired")):
            require(type(actual["policies"]) is dict and reader in actual["policies"], "missing policy reader")
            policies = sequence(actual["policies"][reader], "task policies")
            require(len(policies) == len(model.tasks), "policy task count mismatch")
            for q, tree in enumerate(policies):
                verify_policy(model, actual["id"], reader, q, tree, reference["costs"][reader][q],
                              reference["audits"][case]["observations"])
        require(type(actual["bridge"]) is list and len(actual["bridge"]) == len(model.states), "bridge state count mismatch")
        for pair in actual["bridge"]:
            exact_keys(pair, ("visual", "linear"), "bridge pair")
            require(canonical(convert_to_visual(pair["linear"])) == canonical(pair["visual"]), "visual/linear records fail inverse preservation")
            require(canonical(convert_to_linear(pair["visual"])) == canonical(pair["linear"]), "linear/visual records fail inverse preservation")
        recomputed_lens = model.lens_for_bridge(actual["bridge"])
        require(first_difference(recomputed_lens, actual["lens"], "lens") is None, "lens tables or flags disagree with actual views")
    difference = first_difference(expected, certificate)
    require(difference is None, difference or "certificate mismatch")
    return {"ok": True, "subject": model.id, "states": len(model.states), "tasks": len(model.tasks),
            "layouts": len(model.layouts), "audits": 10 * len(model.layouts),
            "policies": 3 * len(model.layouts) * len(model.tasks),
            "bridge_states": len(model.layouts) * len(model.states),
            "legal_actions": sum(len(row) for row in model.action_rows),
            "producer_modules_imported": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", action="store_true", help="interpret an independent explorer query")
    parser.add_argument("subject")
    parser.add_argument("input", help="certificate or query JSON")
    args = parser.parse_args(argv)
    try:
        model = Model(load_json(args.subject))
        document = load_json(args.input)
        result = model.query(document) if args.query else verify_certificate(model, document)
        print(canonical(result))
        return 0
    except (Rejection, OSError, ValueError, TypeError, KeyError, IndexError, RecursionError) as error:
        print(canonical({"ok": False, "error": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
