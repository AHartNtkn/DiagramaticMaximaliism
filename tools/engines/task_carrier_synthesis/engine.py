#!/usr/bin/env python3
"""Exact task-conditioned finite geometric synthesis; Python standard library only.

The finite universe and the reader model are explicit JSON data.  See SCHEMA.md
and PROOFS.md for the mathematical contract.  No subject names select algorithms.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import re
import sys


RATIONAL = re.compile(r"[+-]?[0-9]+(?:/[0-9]+)?\Z")


def number(value):
    """Parse exact JSON rational data; Booleans and decimal notation are not numbers."""
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str) and RATIONAL.fullmatch(value):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"Invalid rational: {value!r}") from exc
    if isinstance(value, Fraction):
        return value
    raise ValueError(f"Expected integer or rational string, got {value!r}")


def rational(value):
    if value is None:
        return None
    value = number(value)
    return f"{value.numerator}/{value.denominator}"


def key(value):
    """Semantic equality distinguishes Boolean, numeric, string and tuple values."""
    if type(value) is bool:
        return ("b", value)
    if type(value) is int or isinstance(value, Fraction):
        return ("q", Fraction(value))
    if isinstance(value, str):
        return ("s", value)
    if isinstance(value, (tuple, list)):
        return ("t", tuple(key(v) for v in value))
    raise ValueError(f"Unsupported semantic value {value!r}")


def numeric(value):
    if type(value) is bool or not isinstance(value, (int, Fraction)):
        raise ValueError("Arithmetic requires exact scalar numbers")
    return Fraction(value)


def boolean(value):
    if type(value) is not bool:
        raise ValueError("A predicate must return a Boolean")
    return value


def evaluate(expr, args):
    """Interpret the small exact expression language, without eval or task access."""
    if type(expr) is bool:
        return expr
    if not isinstance(expr, list):
        return number(expr)
    op = expr[0]
    if op == "arg":
        return args[expr[1]]
    if op == "coord":
        v = evaluate(expr[1], args)
        if not isinstance(v, tuple):
            raise ValueError("coord expects a tuple")
        try:
            return v[expr[2]]
        except IndexError as exc:
            raise ValueError("Coordinate index exceeds dimension") from exc
    if op == "tuple":
        return tuple(evaluate(x, args) for x in expr[1:])
    if op == "if":
        return evaluate(expr[2] if boolean(evaluate(expr[1], args)) else expr[3], args)
    values = [evaluate(x, args) for x in expr[1:]]
    if op == "eq":
        return key(values[0]) == key(values[1])
    if op in {"and", "or"}:
        bits = [boolean(x) for x in values]
        return all(bits) if op == "and" else any(bits)
    if op == "not":
        return not boolean(values[0])
    nums = [numeric(v) for v in values]
    if op == "add":
        return sum(nums, Fraction(0))
    if op == "mul":
        out = Fraction(1)
        for v in nums:
            out *= v
        return out
    if op == "sub":
        return nums[0] - nums[1]
    if op == "neg":
        return -nums[0]
    if op == "mod":
        a, m = nums
        if a.denominator != 1 or m.denominator != 1 or m <= 0:
            raise ValueError("mod requires integer operands and a positive modulus")
        return Fraction(a.numerator % m.numerator)
    if op == "le":
        return nums[0] <= nums[1]
    if op == "lt":
        return nums[0] < nums[1]
    if op == "min":
        return min(nums)
    if op == "max":
        return max(nums)
    if op == "floor":
        return Fraction(nums[0].numerator // nums[0].denominator)
    raise ValueError(f"Unknown expression operator {op!r}")


def validate_expr(expr, arity):
    if type(expr) is bool:
        return
    if not isinstance(expr, list):
        number(expr)
        return
    if not expr or not isinstance(expr[0], str):
        raise ValueError("Malformed expression")
    op = expr[0]
    if op == "arg":
        if len(expr) != 2 or type(expr[1]) is not int or not 0 <= expr[1] < arity:
            raise ValueError("Invalid argument index")
        return
    if op == "coord":
        if len(expr) != 3 or type(expr[2]) is not int or expr[2] < 0:
            raise ValueError("Invalid coordinate expression")
        validate_expr(expr[1], arity)
        return
    sizes = {"sub": 2, "neg": 1, "mod": 2, "eq": 2, "le": 2,
             "lt": 2, "not": 1, "if": 3, "floor": 1}
    variadic = {"tuple", "add", "mul", "and", "or", "min", "max"}
    if op in sizes:
        if len(expr) - 1 != sizes[op]:
            raise ValueError(f"Wrong number of operands for {op}")
    elif op in variadic:
        if op in {"min", "max"} and len(expr) == 1:
            raise ValueError(f"{op} requires an operand")
    else:
        raise ValueError(f"Unknown expression operator {op!r}")
    for child in expr[1:]:
        validate_expr(child, arity)


def reject_floats(value):
    if isinstance(value, float):
        raise ValueError("Floating point values are forbidden")
    if isinstance(value, dict):
        for k, v in value.items():
            reject_floats(k)
            reject_floats(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            reject_floats(v)


def require_int(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def named(items, label):
    names = [x.get("name") for x in items]
    if any(not isinstance(s, str) or not s for s in names) or len(set(names)) != len(names):
        raise ValueError(f"{label} names must be distinct nonempty strings")
    return names


def table_index(values, n):
    out = 0
    for v in values:
        out = out * n + v
    return out


def blocks_of(values):
    labels, blocks, result = {}, [], []
    for i, val in enumerate(values):
        k = key(val)
        if k not in labels:
            labels[k] = len(blocks)
            blocks.append([])
        j = labels[k]
        blocks[j].append(i)
        result.append(j)
    return result, blocks


def grid(family):
    axes = [[number(v) for v in axis] for axis in family["axes"]]
    points = list(product(*axes))
    if "filter" in family:
        points = [p for p in points if boolean(evaluate(family["filter"], (p,)))]
    return points


def terms_ops(term):
    if term[0] == "var":
        return set()
    out = {term[1]}
    for t in term[2:]:
        out.update(terms_ops(t))
    return out


def validate_term(term, variables, ops):
    if not isinstance(term, list) or len(term) < 2:
        raise ValueError("Malformed law term")
    if term[0] == "var":
        if len(term) != 2 or type(term[1]) is not int or not 0 <= term[1] < variables:
            raise ValueError("Invalid law variable")
    elif term[0] == "call":
        if term[1] not in ops or len(term) - 2 != ops[term[1]]["arity"]:
            raise ValueError("Unknown law operation or wrong arity")
        for t in term[2:]:
            validate_term(t, variables, ops)
    else:
        raise ValueError("Unknown law term constructor")


def validate(spec):
    """Validate all structural types, references and finite expression interfaces."""
    reject_floats(spec)
    if spec.get("schema_version") != 1 or type(spec.get("schema_version")) is not int:
        raise ValueError("schema_version must be 1")
    subject = spec["subject"]
    elements = subject["elements"]
    if (not isinstance(elements, list) or not elements or
            any(not isinstance(x, str) for x in elements) or len(set(elements)) != len(elements)):
        raise ValueError("elements must be a nonempty list of distinct strings")
    n = len(elements)
    ops, rels = subject.get("operations", {}), subject.get("relations", {})
    if not isinstance(ops, dict) or not isinstance(rels, dict):
        raise ValueError("Signature maps must be dictionaries")
    for kind, entries in (("operation", ops), ("relation", rels)):
        for name, entry in entries.items():
            if not isinstance(name, str) or not name:
                raise ValueError("Signature names must be nonempty strings")
            arity = require_int(entry["arity"], "arity")
            values = entry["table"]
            if not isinstance(values, list) or len(values) != n ** arity:
                raise ValueError("Wrong table length")
            if kind == "operation" and any(type(v) is not int or not 0 <= v < n for v in values):
                raise ValueError("Operation output is not an element index")
            if kind == "relation" and any(type(v) is not bool for v in values):
                raise ValueError("Relation table is not Boolean")
    tasks = spec["tasks"]
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("At least one task is required")
    named(tasks, "Task")
    for task in tasks:
        r = require_int(task["arity"], "Task arity")
        if not isinstance(task["table"], list) or len(task["table"]) != n ** r:
            raise ValueError("Wrong task table length")
        if any(type(v) not in (bool, int, str) for v in task["table"]):
            raise ValueError("Task values must be Boolean, integer or string")
        for field, entries in (("required_operations", ops), ("required_relations", rels)):
            names = task.get(field, [])
            if not isinstance(names, list) or len(set(names)) != len(names) or any(s not in entries for s in names):
                raise ValueError(f"Invalid {field}")
    families = spec["families"]
    if not isinstance(families, list):
        raise ValueError("families must be a list")
    family_names = named(families, "Family")
    for fam in families:
        axes = fam["axes"]
        if not isinstance(axes, list):
            raise ValueError("axes must be a list")
        for axis in axes:
            if not isinstance(axis, list) or not axis or len(set(map(number, axis))) != len(axis):
                raise ValueError("Each axis must have distinct rational entries")
        if "filter" in fam:
            validate_expr(fam["filter"], 1)
        domain = grid(fam)
        for field, entries in (("operations", ops), ("relations", rels)):
            for name, expr in fam.get(field, {}).items():
                if name not in entries:
                    raise ValueError(f"Unknown native {field} symbol {name}")
                r = entries[name]["arity"]
                validate_expr(expr, r)
                for args in product(domain, repeat=r):
                    v = evaluate(expr, args)
                    if field == "relations":
                        boolean(v)
                    elif (not isinstance(v, tuple) or len(v) != len(axes) or
                          any(type(x) is bool or not isinstance(x, (Fraction, int)) for x in v)):
                        raise ValueError("Native operation must return a point tuple")
        cues = fam.get("cues", [])
        if (not isinstance(cues, list) or len(set(cues)) != len(cues) or
                any(s not in fam.get("relations", {}) for s in cues)):
            raise ValueError("Each cue needs a native relation formula")
        prims = fam.get("primitives", [])
        named(prims, "Primitive")
        for prim in prims:
            arity = require_int(prim["arity"], "Primitive arity")
            validate_expr(prim["expr"], arity)
            for cost in prim.get("resources", {}).values():
                if number(cost) < 0:
                    raise ValueError("Resources cannot be negative")
            for args in product(domain, repeat=arity):
                key(evaluate(prim["expr"], args))
    profiles = spec["profiles"]
    if not isinstance(profiles, list) or not profiles:
        raise ValueError("At least one profile is required")
    named(profiles, "Profile")
    for prof in profiles:
        for field in ("weights", "sequential_weights"):
            weights = prof.get(field, {})
            if not isinstance(weights, dict) or any(number(v) < 0 for v in weights.values()):
                raise ValueError("Weights must be nonnegative rational maps")
        for field in ("switch_cost", "coupling_cost", "budget"):
            if field in prof and number(prof[field]) < 0:
                raise ValueError(f"{field} cannot be negative")
        if "enabled_primitives" in prof:
            enabled = prof["enabled_primitives"]
            all_names = {p["name"] for f in families for p in f.get("primitives", [])}
            if not isinstance(enabled, list) or len(set(enabled)) != len(enabled) or any(x not in all_names for x in enabled):
                raise ValueError("Invalid enabled_primitives")
        overrides = prof.get("observations", {})
        if any(f not in family_names for f in overrides):
            raise ValueError("Unknown observation family")
        validate_expr(prof.get("observation", ["arg", 0]), 1)
        for expr in overrides.values():
            validate_expr(expr, 1)
        for fam in families:
            expr = overrides.get(fam["name"], prof.get("observation", ["arg", 0]))
            for p in grid(fam):
                key(evaluate(expr, (p,)))
    named(spec.get("laws", []), "Law")
    for law in spec.get("laws", []):
        variables = require_int(law["variables"], "Law variable count")
        require_int(law["tier"], "Law tier")
        validate_term(law["lhs"], variables, ops)
        validate_term(law["rhs"], variables, ops)
    if type(spec.get("linked", False)) is not bool:
        raise ValueError("linked must be Boolean")


def contexts(table, arity, n):
    """The one-variable sections of a complete finite table."""
    for position in range(arity):
        for rest in product(range(n), repeat=arity - 1):
            row = []
            for x in range(n):
                args = rest[:position] + (x,) + rest[position:]
                row.append(table[table_index(args, n)])
            yield row


def signature(tasks):
    return (set().union(*(set(t.get("required_operations", [])) for t in tasks)),
            set().union(*(set(t.get("required_relations", [])) for t in tasks)))


def syntactic(subject, tasks):
    n = len(subject["elements"])
    required_ops, required_rels = signature(tasks)
    predicates = list(tasks) + [subject.get("relations", {})[x] for x in sorted(required_rels)]
    rows = [row for p in predicates for row in contexts(p["table"], p["arity"], n)]
    observations = [tuple(key(row[a]) for row in rows) for a in range(n)]
    # Here observations already have type tags; use ordinary immutable keys.
    labels = {}
    part = [labels.setdefault(x, len(labels)) for x in observations]
    trace = [part[:]]
    translations = [row for f in sorted(required_ops)
                    for row in contexts(subject["operations"][f]["table"],
                                        subject["operations"][f]["arity"], n)]
    while True:
        labels = {}
        signatures = [(part[a], tuple(part[row[a]] for row in translations)) for a in range(n)]
        nxt = [labels.setdefault(x, len(labels)) for x in signatures]
        if nxt == part:
            break
        part = nxt
        trace.append(part[:])
    return part, trace


def partitions(n):
    """All restricted-growth strings, with no heuristic cutoff."""
    def extend(prefix, largest):
        if len(prefix) == n:
            yield tuple(prefix)
            return
        for i in range(largest + 2):
            yield from extend(prefix + [i], max(largest, i))
    if n == 0:
        yield ()
    else:
        yield from extend([0], 0)


def refines(a, b):
    return all(a[i] != a[j] or b[i] == b[j] for i in range(len(a)) for j in range(i))


def saturated(part, table, arity):
    n = len(part)
    outputs = {}
    for args, val in zip(product(range(n), repeat=arity), table):
        inp = tuple(part[a] for a in args)
        k = key(val)
        if inp in outputs and outputs[inp] != k:
            return False
        outputs[inp] = k
    return True


def congruent(subject, part, required_ops):
    for name in required_ops:
        op = subject["operations"][name]
        if not saturated(part, [part[x] for x in op["table"]], op["arity"]):
            return False
    return True


def quotient(subject, tasks):
    part, trace = syntactic(subject, tasks)
    blocks = [[a for a in range(len(part)) if part[a] == k] for k in range(max(part) + 1)]
    representatives = [b[0] for b in blocks]
    n, k = len(part), len(blocks)
    opnames, relnames = signature(tasks)
    def descend(entry, operation=False):
        vals = []
        for args in product(range(k), repeat=entry["arity"]):
            v = entry["table"][table_index([representatives[a] for a in args], n)]
            vals.append(part[v] if operation else v)
        return {"arity": entry["arity"], "table": vals}
    return {"tasks": [t["name"] for t in tasks], "partition": part, "blocks": blocks,
            "operations": {x: descend(subject["operations"][x], True) for x in sorted(opnames)},
            "relations": {x: descend(subject["relations"][x]) for x in sorted(relnames)},
            "tasks_on_quotient": {t["name"]: descend(t) for t in tasks},
            "refinement_trace": trace}


def native_preservation(subject, family, points, mapping):
    n = len(mapping)
    preserved = []
    for name, expr in family.get("operations", {}).items():
        op = subject["operations"][name]
        if all(key(evaluate(expr, tuple(points[mapping[a]] for a in args))) == key(points[mapping[out]])
               for args, out in zip(product(range(n), repeat=op["arity"]), op["table"])):
            preserved.append(name)
    relations = []
    for name, expr in family.get("relations", {}).items():
        rel = subject["relations"][name]
        if all(boolean(evaluate(expr, tuple(points[mapping[a]] for a in args))) == out
               for args, out in zip(product(range(n), repeat=rel["arity"]), rel["table"])):
            relations.append(name)
    return sorted(preserved), sorted(relations)


def term_subject(term, args, subject):
    if term[0] == "var":
        return args[term[1]]
    op = subject["operations"][term[1]]
    vals = [term_subject(t, args, subject) for t in term[2:]]
    return op["table"][table_index(vals, len(subject["elements"]))]


def term_native(term, args, family):
    if term[0] == "var":
        return args[term[1]]
    vals = tuple(term_native(t, args, family) for t in term[2:])
    return evaluate(family["operations"][term[1]], vals)


def ambient_laws(spec, family, points):
    valid = []
    n = len(spec["subject"]["elements"])
    domain_keys = {key(p) for p in points}
    for law in spec.get("laws", []):
        names = terms_ops(law["lhs"]) | terms_ops(law["rhs"])
        if not names <= set(family.get("operations", {})):
            continue
        if any(key(evaluate(family["operations"][name], args)) not in domain_keys
               for name in names
               for args in product(points, repeat=spec["subject"]["operations"][name]["arity"])):
            continue
        if not all(term_subject(law["lhs"], args, spec["subject"]) ==
                   term_subject(law["rhs"], args, spec["subject"])
                   for args in product(range(n), repeat=law["variables"])):
            continue
        if all(key(term_native(law["lhs"], args, family)) == key(term_native(law["rhs"], args, family))
               for args in product(points, repeat=law["variables"])):
            valid.append((law, names))
    return valid


def synthesize(spec, quotients):
    subject, tasks = spec["subject"], spec["tasks"]
    n = len(subject["elements"])
    # Enumerate all refinements satisfying the operation congruence conditions.
    # Task/relation saturation follows from refinement of the syntactic quotient.
    admitted = set()
    for part in partitions(n):
        if any(refines(part, q["partition"]) and congruent(subject, part, t.get("required_operations", []))
               for t, q in zip(tasks, quotients)):
            admitted.add(part)
    candidates, domains = [], {}
    for family in spec["families"]:
        points = grid(family)
        domains[family["name"]] = points
        native_laws = ambient_laws(spec, family, points)
        mappings = set()
        for part in admitted:
            k = max(part) + 1
            if k <= len(points):
                for placement in permutations(range(len(points)), k):
                    mappings.add(tuple(placement[b] for b in part))
        for mapping in sorted(mappings):
            ops, rels = native_preservation(subject, family, points, mapping)
            if not set(family.get("cues", [])) <= set(rels):
                continue
            kernel = blocks_of(mapping)[0]
            if not any(saturated(kernel, t["table"], t["arity"]) and
                       set(t.get("required_operations", [])) <= set(ops) and
                       set(t.get("required_relations", [])) <= set(rels) for t in tasks):
                continue
            laws = [law for law, names in native_laws if names <= set(ops)]
            candidates.append({"id": f"c{len(candidates)}", "family": family["name"],
                               "map": list(mapping), "kernel": kernel, "dimension": len(family["axes"]),
                               "preserved_operations": ops, "preserved_relations": rels,
                               "absorbed_laws": sorted(l["name"] for l in laws),
                               "absorbed_law_tier": max((l["tier"] for l in laws), default=0),
                               "cue_warrant": True})
    return candidates, domains


def make_links(spec, candidates):
    if not spec.get("linked", False):
        return []
    ops, rels = signature(spec["tasks"])
    tiers = {x["name"]: x["tier"] for x in spec.get("laws", [])}
    result = []
    for left in candidates:
        for right in candidates:
            if left["id"] == right["id"] or left["kernel"] != right["kernel"]:
                continue
            if any(not ops <= set(c["preserved_operations"]) or not rels <= set(c["preserved_relations"])
                   for c in (left, right)):
                continue
            forward = sorted(set(zip(left["map"], right["map"])))
            laws = sorted(set(left["absorbed_laws"]) & set(right["absorbed_laws"]))
            result.append({"id": f"l{len(result)}", "left": left["id"], "right": right["id"],
                           "kernel": left["kernel"], "forward": [list(x) for x in forward],
                           "backward": [list(x) for x in sorted((b, a) for a, b in forward)],
                           "dimension": left["dimension"] + right["dimension"],
                           "absorbed_laws": laws,
                           "absorbed_law_tier": max((tiers[x] for x in laws), default=0),
                           "cue_warrant": True})
    return result


def collision(observations, targets):
    previous = {}
    for i, (obs, target) in enumerate(zip(observations, targets)):
        k, t = key(obs), key(target)
        if k in previous and previous[k][1] != t:
            return [previous[k][0], i]
        previous.setdefault(k, (i, t))
    return None


def fiber_masks(values):
    groups = {}
    for i, v in enumerate(values):
        k = key(v)
        groups[k] = groups.get(k, 0) | (1 << i)
    return sorted(groups.values(), key=lambda m: (m & -m).bit_length())


def actions_for(spec, views, domains, task, profile):
    n, r = len(spec["subject"]["elements"]), task["arity"]
    worlds = list(product(range(n), repeat=r))
    families = {f["name"]: f for f in spec["families"]}
    actions, view_observations = [], []
    for v, candidate in enumerate(views):
        family = families[candidate["family"]]
        points = domains[family["name"]]
        mapped = [points[i] for i in candidate["map"]]
        observe = profile.get("observations", {}).get(family["name"], profile.get("observation", ["arg", 0]))
        observed = [evaluate(observe, (p,)) for p in mapped]
        obs_worlds = [tuple(observed[a] for a in w) for w in worlds]
        view_observations.append(obs_worlds)
        for p, prim in enumerate(family.get("primitives", [])):
            if "enabled_primitives" in profile and prim["name"] not in profile["enabled_primitives"]:
                continue
            for args in product(range(r), repeat=prim["arity"]):
                outputs = [evaluate(prim["expr"], tuple(mapped[w[a]] for a in args)) for w in worlds]
                # Local observation is essential: other views cannot license this query.
                if collision(obs_worlds, outputs) is not None:
                    continue
                actions.append({"id": f"v{v}:p{p}:" + ",".join(map(str, args)), "view": v,
                                "resources": prim.get("resources", {}), "blocks": fiber_masks(outputs)})
    joint = [tuple(obs[i] for obs in view_observations) for i in range(len(worlds))]
    responses = []
    for i in range(len(worlds)):
        responses.append(tuple(next(j for j, b in enumerate(a["blocks"]) if (b >> i) & 1) for a in actions))
    return actions, joint, responses


def optimal_cost(actions, targets, weights, switch=Fraction(0), overhead=Fraction(0)):
    """Top-down Bellman optimizer with the full recursively reachable certificate."""
    priced = []
    for a in actions:
        cost = sum((number(v) * number(weights.get(k, 0)) for k, v in a["resources"].items()), Fraction(0))
        priced.append({"id": a["id"], "view": a["view"], "cost": cost, "blocks": a["blocks"]})
    target_keys = [key(x) for x in targets]
    root = (1 << len(targets)) - 1
    choices = {}
    @lru_cache(maxsize=None)
    def visit(mask, view):
        kinds = {target_keys[i] for i in range(len(targets)) if (mask >> i) & 1}
        if len(kinds) == 1:
            choices[mask, view] = None
            return Fraction(0)
        best, choice = None, None
        for a in priced:
            parts = [mask & b for b in a["blocks"] if mask & b]
            if len(parts) < 2:
                continue
            vals = [visit(s, a["view"]) for s in parts]
            if any(x is None for x in vals):
                continue
            total = a["cost"] + (switch if view != a["view"] else 0) + max(vals)
            if best is None or total < best:
                best, choice = total, a["id"]
        choices[mask, view] = choice
        return best
    cost = visit(root, 0)
    states = [{"mask": mask, "view": view, "cost": rational(visit(mask, view)),
               "choice": choices[mask, view]} for mask, view in sorted(choices)]
    cert = {"actions": [{**a, "cost": rational(a["cost"])} for a in priced],
            "states": states, "root_mask": root, "root_view": 0, "overhead": rational(overhead)}
    return (None if cost is None else cost + overhead), cert


def feasible(evaluation):
    return all(evaluation[k] for k in ("task_soundness", "operational_soundness", "cue_warrant",
                                      "kernel_adequacy", "primitive_adequacy")) and evaluation["C_P"] is not None


def evaluate_all(spec, candidates, links, domains):
    by_id = {c["id"]: c for c in candidates}
    evaluations = []
    for record in candidates + links:
        is_link = "left" in record
        views = [by_id[record["left"]], by_id[record["right"]]] if is_link else [record]
        for task in spec["tasks"]:
            sound = saturated(record["kernel"], task["table"], task["arity"])
            operational = all(set(task.get("required_operations", [])) <= set(v["preserved_operations"]) and
                              set(task.get("required_relations", [])) <= set(v["preserved_relations"]) for v in views)
            for profile in spec["profiles"]:
                actions, observed, responses = actions_for(spec, views, domains, task, profile)
                obs_witness = collision(observed, task["table"])
                prim_witness = collision(responses, task["table"])
                switch = number(profile.get("switch_cost", 0)) if is_link else Fraction(0)
                overhead = number(profile.get("coupling_cost", 0)) if is_link else Fraction(0)
                cp, cp_cert = optimal_cost(actions, task["table"], profile.get("weights", {}), switch, overhead)
                cs, cs_cert = optimal_cost(actions, task["table"], profile.get("sequential_weights", {}), switch, overhead)
                e = {"id": record["id"], "kind": "linked" if is_link else "single",
                     "task": task["name"], "profile": profile["name"], "task_soundness": sound,
                     "operational_soundness": operational, "cue_warrant": True,
                     "kernel_adequacy": obs_witness is None, "primitive_adequacy": prim_witness is None,
                     "observation_witness": obs_witness, "primitive_witness": prim_witness,
                     "C_P": rational(cp), "C_seq": rational(cs), "dimension": record["dimension"],
                     "absorbed_laws": record["absorbed_laws"], "absorbed_law_tier": record["absorbed_law_tier"],
                     "certificate_P": cp_cert, "certificate_seq": cs_cert}
                e["within_budget"] = feasible(e) and ("budget" not in profile or cp <= number(profile["budget"]))
                evaluations.append(e)
    return evaluations


def dominates(a, b):
    if not feasible(a) or not feasible(b):
        return False
    av = (number(a["C_P"]), a["dimension"], -a["absorbed_law_tier"])
    bv = (number(b["C_P"]), b["dimension"], -b["absorbed_law_tier"])
    return all(x <= y for x, y in zip(av, bv)) and any(x < y for x, y in zip(av, bv))


def frontier(rows):
    good = [x for x in rows if feasible(x)]
    return [x["id"] for x in good if not any(dominates(y, x) for y in good)]


def summaries(spec, candidates, links, evaluations):
    index = {(x["id"], x["task"], x["profile"]): x for x in evaluations}
    frontiers, briefs, obstructions = [], [], []
    for task in spec["tasks"]:
        for profile in spec["profiles"]:
            rows = [x for x in evaluations if x["task"] == task["name"] and x["profile"] == profile["name"]]
            singles = [x for x in rows if x["kind"] == "single"]
            frontiers.append({"task": task["name"], "profile": profile["name"], "members": frontier(rows),
                              "single_members": frontier(singles),
                              "budget_members": frontier([x for x in rows if x["within_budget"]]),
                              "single_budget_members": frontier([x for x in singles if x["within_budget"]])})
            if not any(x["within_budget"] for x in singles):
                coverage = []
                for x in singles:
                    witness = None
                    if not x["operational_soundness"]:
                        reason = "operation"
                    elif not x["task_soundness"]:
                        reason = "task"
                    elif not x["kernel_adequacy"]:
                        reason, witness = "observation_kernel", x["observation_witness"]
                    elif not x["primitive_adequacy"]:
                        reason, witness = "primitive_kernel", x["primitive_witness"]
                    else:
                        reason = "budget"
                    coverage.append({"id": x["id"], "reason": reason, "witness": witness, "lower_bound": x["C_P"]})
                obstructions.append({"task": task["name"], "profile": profile["name"],
                                     "budget": rational(number(profile["budget"])) if "budget" in profile else None,
                                     "coverage": coverage,
                                     "empty_families": [f["name"] for f in spec["families"]
                                                        if not any(c["family"] == f["name"] for c in candidates)]})
    for profile in spec["profiles"]:
        scores = []
        for record in candidates + links:
            rows = [index[record["id"], t["name"], profile["name"]] for t in spec["tasks"]]
            sound = all(feasible(x) for x in rows)
            # A task-brief cost is defined only for a valid implementation.
            # Raw access prices remain in evaluations, but assigning a cheap
            # price to an invalid brief would falsify componentwise dominance.
            worst = None if not sound else max(number(x["C_P"]) for x in rows)
            scores.append({"id": record["id"], "kind": "linked" if "left" in record else "single",
                           "sound": sound, "cue_warrant": True, "worst_cost": rational(worst)})
        good = [x for x in scores if x["sound"] and x["cue_warrant"] and x["worst_cost"] is not None]
        best = min((number(x["worst_cost"]) for x in good), default=None)
        single_good = [x for x in good if x["kind"] == "single"]
        single_best = min((number(x["worst_cost"]) for x in single_good), default=None)
        strict = [{"id": x["id"], "single_lower_bound": rational(single_best), "linked_cost": x["worst_cost"]}
                  for x in good if x["kind"] == "linked" and
                  (single_best is None or number(x["worst_cost"]) < single_best)]
        briefs.append({"profile": profile["name"], "tasks": [t["name"] for t in spec["tasks"]],
                       "scores": scores, "frontier": [x["id"] for x in good if number(x["worst_cost"]) == best],
                       "linked_strictly_better_than_all_singles": strict})
    task_shifts, flips, winners = [], [], []
    f_index = {(x["task"], x["profile"]): x["single_members"] for x in frontiers}
    for profile in spec["profiles"]:
        for t, u in combinations(spec["tasks"], 2):
            a, b = f_index[t["name"], profile["name"]], f_index[u["name"], profile["name"]]
            task_shifts.append({"profile": profile["name"], "from_task": t["name"], "to_task": u["name"],
                                "from_frontier": a, "to_frontier": b, "common": [x for x in a if x in b]})
        mins, sets = [], []
        for task in spec["tasks"]:
            rows = [index[c["id"], task["name"], profile["name"]] for c in candidates]
            good = [x for x in rows if feasible(x)]
            minimum = min((number(x["C_P"]) for x in good), default=None)
            mins.append(rational(minimum))
            sets.append([x["id"] for x in good if number(x["C_P"]) == minimum])
        winners.append({"profile": profile["name"], "tasks": [t["name"] for t in spec["tasks"]],
                        "minimum_costs": mins, "minimizers": sets,
                        "common": [c["id"] for c in candidates if all(c["id"] in s for s in sets)]})
    for task in spec["tasks"]:
        for pa, pb in combinations(spec["profiles"], 2):
            for ca, cb in combinations(candidates, 2):
                a, b = ca["id"], cb["id"]
                aa, ba = index[a, task["name"], pa["name"]], index[b, task["name"], pa["name"]]
                ab, bb = index[a, task["name"], pb["name"]], index[b, task["name"], pb["name"]]
                if dominates(ba, aa) and dominates(ab, bb):
                    a, b, aa, ba, ab, bb = b, a, ba, aa, bb, ab
                if dominates(aa, ba) and dominates(bb, ab):
                    flips.append({"task": task["name"], "profile_a": pa["name"], "profile_b": pb["name"],
                                  "a": a, "b": b, "costs": [aa["C_P"], ba["C_P"], ab["C_P"], bb["C_P"]]})
    comparisons = {"task_shifts": task_shifts, "modality_flips": flips, "no_single_winner": winners}
    return frontiers, briefs, comparisons, obstructions


def solve(spec):
    """Return a complete finite-universe synthesis result and exact certificates."""
    validate(spec)
    qs = [quotient(spec["subject"], [task]) for task in spec["tasks"]]
    if len(spec["tasks"]) > 1:
        qs.append(quotient(spec["subject"], spec["tasks"]))
    candidates, domains = synthesize(spec, qs)
    links = make_links(spec, candidates)
    evaluations = evaluate_all(spec, candidates, links, domains)
    fronts, briefs, comps, obs = summaries(spec, candidates, links, evaluations)
    return {"schema_version": 1, "subject_size": len(spec["subject"]["elements"]), "quotients": qs,
            "candidates": candidates, "links": links, "evaluations": evaluations, "frontiers": fronts,
            "briefs": briefs, "comparisons": comps, "obstructions": obs,
            "enumeration": {"family_domains": {name: [[rational(x) for x in p] for p in ps]
                                                for name, ps in domains.items()},
                            "candidate_counts": {f["name"]: sum(c["family"] == f["name"] for c in candidates)
                                                 for f in spec["families"]},
                            "universe": "finite_grid_all_task_sufficient_maps"}}


def load_json(path):
    def no_float(value):
        raise ValueError(f"Floating point value is forbidden: {value}")
    with open(path, encoding="utf-8") as handle:
        return json.load(handle, parse_float=no_float, parse_constant=no_float)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = solve(load_json(args.input))
        text = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    except (ValueError, KeyError, TypeError, IndexError, RecursionError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
