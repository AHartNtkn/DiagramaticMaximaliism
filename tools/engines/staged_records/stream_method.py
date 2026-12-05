#!/usr/bin/env python3
"""Native one-way streams: derive records, legal updates and adaptive choices.

The input is a Boolean task circuit, independent source variables and a
public read order.  Each native read flashes one bit and erases its cell.
A fresh reader then sees only the public position and the declared record.
At the end, that reader must choose panel F; the two payload bits are
independent, and opening one destroys the other.  No observation history,
residual function, controller or sufficient record is supplied as input.

Raw formula example:
  {"variables":["a0","a1","b0","b1"],
   "read_order":["a0","a1","b0","b1"],
   "formula":{"op":"and","args":[
       {"op":"eq","args":["a0","b0"]},
       {"op":"eq","args":["a1","b1"]}]},
   "medium":{"kind":"marker","positions":4}}

Formula terms are variable names, Boolean constants, or dictionaries with
op and args.  Operations are and, or, xor, eq, not and copy.  Alternatively
provide a topologically ordered gates list with id/op/args and an output
reference.  gate_access is end_only (default) or early.  The early compiler
is deliberately scoped to consecutive equality pairs.

Marker updates may place its one marker at any declared position while
the current flash is visible; one Set operation is charged per read.
boolean_register supplies CopyFlash, XorFlash, Not, And and Clear on the
declared bit cells. At each read, at most one CopyFlash or XorFlash may
execute, and it must be the first instruction. The flash then closes;
only Not, And and Clear on stored cells may execute before handoff.
Its exact implementation here is for matching equalities; the generic
residual count alone is NOT claimed to establish register implementability
for arbitrary circuits.

For the local_cells diagnostic, the capture controller may choose its one
permitted instruction as a function of the old record AND current flash.
Neither its chosen instruction/slot nor an actuation history survives the
handoff. Resource meters and optional audit histories are external test
instrumentation and are never inputs to a fresh reader.
Local-cell execution does not retain a data-dependent write counter. It
reports the installed policy's source-independent worst-case write bound;
exact per-run write counts can be derived from an explicitly requested
external audit history.

Usage: python3 stream_method.py --selftest
       python3 stream_method.py --demo stream_examples
       python3 stream_method.py --compile INPUT.json OUTPUT.json
       python3 stream_method.py --check INPUT.json PLAN.json
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from itertools import product
import json
from typing import Any, Callable


def _nat(value: Any, name: str, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _bit(value: Any) -> int:
    if type(value) not in (int, bool) or value not in (0, 1):
        raise ValueError("a native value must be a bit")
    return int(value)


@dataclass(frozen=True)
class Node:
    op: str
    args: tuple[int, ...] = ()
    data: int | None = None


@dataclass(frozen=True)
class Circuit:
    variables: tuple[str, ...]
    nodes: tuple[Node, ...]
    root: int

    def evaluate_vector(self, inputs: list[int] | tuple[int, ...]) -> int:
        if len(inputs) != len(self.variables):
            raise ValueError("wrong source assignment length")
        inputs = [_bit(bit) for bit in inputs]
        values: list[int] = []
        for node in self.nodes:
            args = [values[i] for i in node.args]
            if node.op == "var":
                value = inputs[node.data]
            elif node.op == "const":
                value = node.data
            elif node.op == "and":
                value = int(all(args))
            elif node.op == "or":
                value = int(any(args))
            elif node.op == "xor":
                value = sum(args) & 1
            elif node.op == "eq":
                value = int(args[0] == args[1])
            elif node.op == "not":
                value = 1 - args[0]
            elif node.op == "copy":
                value = args[0]
            else:
                raise AssertionError("unrecognized compiled Boolean operation")
            values.append(int(value))
        return values[self.root]

    def evaluate(self, assignment: dict[str, int]) -> int:
        if set(assignment) != set(self.variables):
            raise ValueError("assignment must give exactly the declared variables")
        return self.evaluate_vector([assignment[name] for name in self.variables])


def _circuit(spec: dict[str, Any]) -> Circuit:
    variables = spec["variables"]
    if (not isinstance(variables, list) or any(not isinstance(v, str) or not v for v in variables)
            or len(set(variables)) != len(variables)):
        raise ValueError("variables must be distinct nonempty names")
    order = spec["read_order"]
    if not isinstance(order, list) or len(order) != len(variables) or set(order) != set(variables):
        raise ValueError("read_order must be a permutation of variables")
    nodes: list[Node] = []
    intern: dict[Node, int] = {}

    def add(node: Node) -> int:
        if node not in intern:
            intern[node] = len(nodes)
            nodes.append(node)
        return intern[node]

    environment = {name: add(Node("var", data=i)) for i, name in enumerate(variables)}

    def operation(op: str, args: tuple[int, ...]) -> int:
        if op not in ("and", "or", "xor", "eq", "not", "copy"):
            raise ValueError(f"unsupported Boolean operation {op!r}")
        required = {"eq": 2, "not": 1, "copy": 1}.get(op)
        if required is not None and len(args) != required:
            raise ValueError(f"{op} requires {required} arguments")
        return add(Node(op, args))

    def expression(term: Any, env: dict[str, int]) -> int:
        if type(term) is bool:
            return add(Node("const", data=int(term)))
        if isinstance(term, str):
            if term not in env:
                raise ValueError(f"unknown or forward reference {term!r}")
            return env[term]
        if not isinstance(term, dict):
            raise ValueError("a formula term must be a name, Boolean or operation")
        if set(term) == {"var"}:
            return expression(term["var"], env)
        if term.get("op") == "const":
            if type(term.get("value")) is not bool:
                raise ValueError("a constant value must be Boolean")
            return add(Node("const", data=int(term["value"])))
        args = term.get("args")
        if not isinstance(args, list):
            raise ValueError("operation args must be a list")
        return operation(term.get("op"), tuple(expression(arg, env) for arg in args))

    if "formula" in spec:
        if "gates" in spec or "output" in spec:
            raise ValueError("supply a formula or a gate DAG, not both")
        root = expression(spec["formula"], environment)
    else:
        for gate in spec["gates"]:
            name = gate["id"]
            if not isinstance(name, str) or not name or name in environment:
                raise ValueError("gate identifiers must be new nonempty names")
            environment[name] = expression({key: value for key, value in gate.items() if key != "id"}, environment)
        root = expression(spec["output"], environment)
    if spec.get("gate_access", "end_only") not in ("end_only", "early"):
        raise ValueError("gate_access must be end_only or early")
    return Circuit(tuple(variables), tuple(nodes), root)



def _matching_equalities(circuit: Circuit) -> list[tuple[str, str]] | None:
    """Recognize a conjunction of equalities on disjoint variable pairs.

    Conjunction reassociation, permutation, duplicate conjuncts and copy
    gates are harmless. Unused source variables are allowed and ignored.
    """
    pairs: set[tuple[int, int]] = set()
    used: dict[int, int] = {}
    visited_conjunctions: set[int] = set()

    def unwrap(index: int) -> int:
        while circuit.nodes[index].op == "copy":
            index = circuit.nodes[index].args[0]
        return index

    def visit(index: int) -> bool:
        index = unwrap(index)
        node = circuit.nodes[index]
        if node.op == "const":
            return node.data == 1
        if node.op == "and":
            if index in visited_conjunctions:
                return True
            visited_conjunctions.add(index)
            return all(visit(arg) for arg in node.args)
        args = node.args
        if node.op == "not":
            inner = circuit.nodes[unwrap(args[0])]
            if inner.op != "xor" or len(inner.args) != 2:
                return False
            args = inner.args
        elif node.op != "eq":
            return False
        first, second = (circuit.nodes[unwrap(arg)] for arg in args)
        if first.op != "var" or second.op != "var":
            return False
        a, b = sorted((first.data, second.data))
        if a == b:
            return True
        if (a in used and used[a] != b) or (b in used and used[b] != a):
            return False
        used[a], used[b] = b, a
        pairs.add((a, b))
        return True

    if not visit(circuit.root):
        return None
    return [(circuit.variables[a], circuit.variables[b]) for a, b in sorted(pairs)]


def _equality_stages(order: list[str], pairs: list[tuple[str, str]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    stages = []
    for position in range(len(order) + 1):
        frontier = [i for i, pair in enumerate(pairs) if sum(v in seen for v in pair) == 1]
        completed = [i for i, pair in enumerate(pairs) if all(v in seen for v in pair)]
        observed = {str(i): next(v for v in pairs[i] if v in seen) for i in frontier}
        width = (1 << len(frontier)) + int(bool(completed))
        stages.append({"position": position, "frontier": frontier,
                       "frontier_observed_variables": observed,
                       "completed_pairs": completed, "width": width,
                       "reject_code": (1 << len(frontier)) if completed else None})
        if position < len(order):
            seen.add(order[position])
    return stages


def recognize_matching_equalities(spec: dict[str, Any]) -> list[tuple[str, str]] | None:
    """Recognize the raw task syntax; a conveyor order need not yet be chosen."""
    syntax = dict(spec)
    syntax.setdefault("read_order", list(spec["variables"]))
    return _matching_equalities(_circuit(syntax))


def _explicit_residuals(circuit: Circuit, order: list[str], limit: int) -> dict[str, Any]:
    n = len(order)
    if n > limit:
        raise ValueError(f"unrecognized structural class: explicit residual compilation is limited to {limit} variables")
    truth = []
    variable_index = {v: i for i, v in enumerate(circuit.variables)}
    for word in range(1 << n):
        inputs = [0] * n
        for i, name in enumerate(order):
            inputs[variable_index[name]] = word >> (n - i - 1) & 1
        truth.append(circuit.evaluate_vector(inputs))
    stages = []
    code_maps = []
    for position in range(n + 1):
        block = 1 << (n - position)
        first_prefix: dict[tuple[int, ...], int] = {}
        for prefix in range(1 << position):
            residual = tuple(truth[prefix * block:(prefix + 1) * block])
            first_prefix.setdefault(residual, prefix)
        residuals = sorted(first_prefix)
        codes = {residual: i for i, residual in enumerate(residuals)}
        stages.append({"position": position, "width": len(residuals),
                       "residuals": [list(row) for row in residuals],
                       "representative_prefixes": [first_prefix[row] for row in residuals]})
        code_maps.append(codes)
    updates = []
    for position, stage in enumerate(stages[:-1]):
        table = []
        for residual in stage["residuals"]:
            half = len(residual) // 2
            table.append([code_maps[position + 1][tuple(residual[:half])],
                          code_maps[position + 1][tuple(residual[half:])]])
        updates.append(table)
    return {"method": "explicit_residuals", "stages": stages,
            "update_tables": updates,
            "terminal_choices": [row[0] for row in stages[-1]["residuals"]],
            "enumerated_complete_assignments": 1 << n}


def _register_program(order: list[str], pairs: list[tuple[str, str]], bits: int) -> dict[str, Any]:
    pair_of = {variable: i for i, pair in enumerate(pairs) for variable in pair}
    frontier_cells: dict[int, int] = {}
    flag: int | None = None
    seen: set[str] = set()
    steps = []
    for position, variable in enumerate(order):
        operations = []
        if variable in pair_of:
            pair = pair_of[variable]
            mate = next(v for v in pairs[pair] if v != variable)
            if mate not in seen:
                occupied = set(frontier_cells.values()) | ({flag} if flag is not None else set())
                free = next((i for i in range(bits) if i not in occupied), None)
                if free is None:
                    raise AssertionError("frontier bound did not provide enough register cells")
                frontier_cells[pair] = free
                operations.append({"op": "CopyFlash", "cell": free})
            else:
                cell = frontier_cells.pop(pair)
                operations.extend([{"op": "XorFlash", "cell": cell},
                                   {"op": "Not", "cell": cell}])
                if flag is None:
                    flag = cell
                else:
                    operations.extend([{"op": "And", "cell": flag, "other": cell},
                                       {"op": "Clear", "cell": cell}])
        seen.add(variable)
        steps.append({"position": position, "variable": variable, "operations": operations,
                      "frontier_cells_after": {str(k): v for k, v in sorted(frontier_cells.items())},
                      "flag_cell_after": flag})
    return {"bits": bits, "steps": steps, "final_flag_cell": flag,
            "write_instructions": sum(len(step["operations"]) for step in steps),
            "unused_cells_are_zero_after_each_handoff": True}


def compile_raw(spec: dict[str, Any]) -> dict[str, Any]:
    circuit = _circuit(spec)
    order = spec["read_order"]
    pairs = _matching_equalities(circuit)
    access = spec.get("gate_access", "end_only")
    medium = spec.get("medium", {"kind": "marker"})
    kind = medium.get("kind", "marker")
    if kind not in ("marker", "boolean_register"):
        raise ValueError("this compiler supports marker and matching-equality boolean_register media")
    base = {"source_laws": deepcopy(spec), "read_order": list(order),
            "variables": list(circuit.variables), "gate_access": access,
            "public_clock_positions": len(order) + 1,
            "persistent_history_channel": False}
    if pairs is not None:
        stages = _equality_stages(order, pairs)
        result = dict(base, method="matching_equality", pairs=[list(pair) for pair in pairs],
                      stages=stages, enumerated_complete_assignments=0)
        if access == "early":
            if len(order) != 2 * len(pairs) or any(set(order[i:i + 2]) not in
                    [set(pair) for pair in pairs] for i in range(0, len(order), 2)):
                raise ValueError("early-release construction requires consecutive equality pairs")
            result["method"] = "early_interleaved_equality"
            result["minimum_states"] = 2 if pairs else 1
            result["minimum_bits"] = 1 if pairs else 0
            result["stage_widths_are_end_only_comparison"] = True
        else:
            result["minimum_states"] = max(stage["width"] for stage in stages)
            result["minimum_bits"] = (result["minimum_states"] - 1).bit_length()
        result["register_program"] = _register_program(order, pairs,
            result["minimum_bits"]) if access == "end_only" else None
    else:
        if access != "end_only":
            raise ValueError("general early-release controller synthesis is outside this structural compiler")
        if kind != "marker":
            raise ValueError("a residual count alone does not prove legal Boolean-register updates for this circuit")
        result = dict(base, **_explicit_residuals(circuit, order, spec.get("explicit_limit", 12)))
        result["minimum_states"] = max(stage["width"] for stage in result["stages"])
        result["minimum_bits"] = (result["minimum_states"] - 1).bit_length()
    if kind == "marker":
        capacity = _nat(medium.get("positions", result["minimum_states"]), "marker positions", 1)
        enough = capacity >= result["minimum_states"]
        result["medium"] = {"kind": kind, "positions": capacity,
                            "used_positions": result["minimum_states"],
                            "physical_scaffold_positions": capacity,
                            "set_cost_per_observation": 1}
    else:
        capacity = _nat(medium.get("bits", result["minimum_bits"]), "register bits")
        enough = capacity >= result["minimum_bits"]
        result["medium"] = {"kind": kind, "bits": capacity,
                            "used_bits": result["minimum_bits"],
                            "native_update_primitives": ["CopyFlash", "XorFlash", "Not", "And", "Clear"]}
    result["status"] = "possible" if enough else "impossible"
    result["frozen_decision_states"] = (2 if pairs else 1) if pairs is not None else result["stages"][-1]["width"]
    result["frozen_decision_bits"] = (result["frozen_decision_states"] - 1).bit_length()
    if not enough:
        if access == "early":
            peak = 1 if order else 0
        else:
            peak = next(i for i, stage in enumerate(result["stages"])
                        if stage["width"] == result["minimum_states"])
        result["obstruction"] = {"position": peak, "required_states": result["minimum_states"],
                                 "available_states": capacity if kind == "marker" else 1 << capacity,
                                 "kind": "native residual distinctions exceed surviving record states"}
    result["cost_claim"] = "memory capacity optimum; update and total cost optima are not claimed"
    verify(spec, result)
    return result


def compile(spec: dict[str, Any]) -> dict[str, Any]:
    return compile_raw(spec)


def initial_record(plan: dict[str, Any]) -> int | tuple[int, ...]:
    if plan["status"] != "possible":
        raise ValueError("the declared medium cannot implement this protocol")
    return 0 if plan["medium"]["kind"] == "marker" else (0,) * plan["minimum_bits"]


def _check_marker(plan: dict[str, Any], position: int, record: int) -> None:
    _nat(position, "public position")
    if position > len(plan["read_order"]):
        raise ValueError("public position is past end-of-tape")
    _nat(record, "marker position")
    width = ((1 if position == 0 else plan["minimum_states"]) if plan["method"] == "early_interleaved_equality"
             else plan["stages"][position]["width"])
    if record >= width:
        raise ValueError("marker position has no derived meaning at this public phase")


def _marker_update(plan: dict[str, Any], position: int, record: int, flash: int) -> int:
    _check_marker(plan, position, record)
    if position >= len(plan["read_order"]):
        raise ValueError("there is no flash after end-of-tape")
    flash = _bit(flash)
    if plan["method"] == "explicit_residuals":
        return plan["update_tables"][position][record][flash]
    if plan["method"] == "early_interleaved_equality":
        if next_action(plan, position, record)["kind"] != "read":
            raise ValueError("this policy has already selected a release")
        return flash if position % 2 == 0 else record ^ flash
    before, after = plan["stages"][position:position + 2]
    if before["reject_code"] is not None and record == before["reject_code"]:
        return after["reject_code"]
    values = {pair: record >> i & 1 for i, pair in enumerate(before["frontier"])}
    variable = plan["read_order"][position]
    pair = next((i for i, names in enumerate(plan["pairs"]) if variable in names), None)
    if pair is not None:
        if pair in values:
            if values.pop(pair) != flash:
                return after["reject_code"]
        else:
            values[pair] = flash
    return sum(values[pair] << i for i, pair in enumerate(after["frontier"]))


def _register_step(plan: dict[str, Any], position: int, record: tuple[int, ...],
                   flash: int) -> tuple[int, ...]:
    """Capture once, close the flash, then execute stored-cell instructions."""
    flash = _bit(flash)
    if len(record) != plan["minimum_bits"] or any(type(bit) is not int or bit not in (0, 1) for bit in record):
        raise ValueError("incorrect Boolean-register record")
    if not 0 <= position < len(plan["read_order"]):
        raise ValueError("there is no flash at this public position")
    if plan["method"] == "early_interleaved_equality":
        if next_action(plan, position, record)["kind"] != "read":
            raise ValueError("this policy has already selected a release")
        captured = flash if position % 2 == 0 else record[0] ^ flash
        del flash
        return (captured,)
    instructions = plan["register_program"]["steps"][position]["operations"]
    flash_positions = [i for i, instruction in enumerate(instructions)
                       if instruction["op"] in ("CopyFlash", "XorFlash")]
    if flash_positions not in ([], [0]):
        raise ValueError("a read permits only one first-position capture; its flash cannot reopen")
    cells = list(record)
    if flash_positions:
        capture = instructions[0]
        if capture["op"] == "CopyFlash":
            cells[capture["cell"]] = flash
        else:
            cells[capture["cell"]] ^= flash
    del flash
    for instruction in instructions[1 if flash_positions else 0:]:
        op, cell = instruction["op"], instruction["cell"]
        if op == "Not":
            cells[cell] ^= 1
        elif op == "And":
            cells[cell] &= cells[instruction["other"]]
        elif op == "Clear":
            cells[cell] = 0
        else:
            raise ValueError("illegal register instruction")
    return tuple(cells)


def update_record(plan: dict[str, Any], position: int, record: int | tuple[int, ...],
                  flash: int) -> int | tuple[int, ...]:
    """The only data inputs are old record and the current transient flash."""
    if plan["status"] != "possible":
        raise ValueError("no protocol fits the declared medium")
    return (_marker_update(plan, position, record, flash) if plan["medium"]["kind"] == "marker"
            else _register_step(plan, position, record, flash))


def final_choice(plan: dict[str, Any], record: int | tuple[int, ...]) -> int:
    if plan["status"] != "possible":
        raise ValueError("no protocol fits the declared medium")
    if plan["medium"]["kind"] == "marker":
        _check_marker(plan, len(plan["read_order"]), record)
    elif (len(record) != plan["minimum_bits"]
          or any(type(bit) is not int or bit not in (0, 1) for bit in record)):
        raise ValueError("incorrect final Boolean-register record")
    if plan["method"] == "early_interleaved_equality":
        bit = record if plan["medium"]["kind"] == "marker" else (record[0] if record else 0)
        return 1 - bit
    if plan["medium"]["kind"] == "boolean_register":
        if len(record) != plan["minimum_bits"]:
            raise ValueError("incorrect final register record")
        flag = plan["register_program"]["final_flag_cell"]
        return 1 if flag is None else _bit(record[flag])
    _check_marker(plan, len(plan["read_order"]), record)
    return (plan["terminal_choices"][record] if plan["method"] == "explicit_residuals"
            else 1 - record)


def next_action(plan: dict[str, Any], position: int, record: int | tuple[int, ...]) -> dict[str, Any]:
    """A fresh reader gets public position plus record, never a past flash."""
    if plan["status"] != "possible":
        raise ValueError("no protocol fits the declared medium")
    if not 0 <= position <= len(plan["read_order"]):
        raise ValueError("public position is out of range")
    if plan["medium"]["kind"] == "marker":
        _check_marker(plan, position, record)
    elif (len(record) != plan["minimum_bits"]
          or any(type(bit) is not int or bit not in (0, 1) for bit in record)):
        raise ValueError("incorrect Boolean-register record")
    if plan["method"] == "early_interleaved_equality" and position > 0 and position % 2 == 0:
        mismatch = record if plan["medium"]["kind"] == "marker" else record[0]
        if mismatch:
            return {"kind": "choose", "panel": 0}
    if position == len(plan["read_order"]):
        return {"kind": "choose", "panel": final_choice(plan, record)}
    return {"kind": "read", "variable": plan["read_order"][position]}


def _eqterm(a: Any, b: Any) -> tuple:
    return ("eq",) + tuple(sorted((a, b), key=repr))


def _andterm(*terms: Any) -> Any:
    flat = []
    for term in terms:
        if term == ("const", 0):
            return ("const", 0)
        if term == ("const", 1):
            continue
        flat.extend(term[1:] if term[0] == "and" else [term])
    flat = sorted(set(flat), key=repr)
    return ("const", 1) if not flat else flat[0] if len(flat) == 1 else ("and", *flat)


def _verify_register(plan: dict[str, Any]) -> None:
    """Check one first-position capture, blind stored-cell updates and provenance."""
    program = plan["register_program"]
    bits = plan["minimum_bits"]
    if program["bits"] != bits or len(program["steps"]) != len(plan["read_order"]):
        raise ValueError("register dimensions differ from the memory claim")
    cells: list[Any] = [("const", 0)] * bits
    seen: set[str] = set()
    writes = 0
    for position, step in enumerate(program["steps"]):
        variable = plan["read_order"][position]
        if step["position"] != position or step["variable"] != variable:
            raise ValueError("register program uses a noncurrent flash")
        flash_positions = [i for i, instruction in enumerate(step["operations"])
                           if instruction["op"] in ("CopyFlash", "XorFlash")]
        if flash_positions not in ([], [0]):
            raise ValueError("a register program repeats or reopens its one native flash")
        flash = ("var", variable)
        for instruction in step["operations"]:
            cell = instruction["cell"]
            if type(cell) is not int or not 0 <= cell < bits:
                raise ValueError("register instruction exceeds declared cells")
            op = instruction["op"]
            if op == "CopyFlash":
                cells[cell] = flash
            elif op == "XorFlash":
                cells[cell] = ("xor", cells[cell], flash)
            elif op == "Not":
                old = cells[cell]
                cells[cell] = _eqterm(old[1], old[2]) if old[0] == "xor" else ("not", old)
            elif op == "And":
                other = instruction["other"]
                if type(other) is not int or not 0 <= other < bits:
                    raise ValueError("register instruction reads an undeclared cell")
                cells[cell] = _andterm(cells[cell], cells[other])
            elif op == "Clear":
                cells[cell] = ("const", 0)
            else:
                raise ValueError("register operation is not physically permitted")
            writes += 1
        seen.add(variable)
        expected_frontier = {i for i, pair in enumerate(plan["pairs"]) if sum(v in seen for v in pair) == 1}
        completed = [pair for pair in plan["pairs"] if all(v in seen for v in pair)]
        association = {int(k): v for k, v in step["frontier_cells_after"].items()}
        flag = step["flag_cell_after"]
        if set(association) != expected_frontier:
            raise ValueError("register record omits a pending native equality")
        if len(set(association.values())) != len(association) or flag in association.values():
            raise ValueError("distinct pending facts alias the same bit cell")
        occupied = set(association.values())
        for pair, cell in association.items():
            expected = ("var", next(v for v in plan["pairs"][pair] if v in seen))
            if not 0 <= cell < bits or cells[cell] != expected:
                raise ValueError("pending bit no longer denotes its original endpoint")
        if completed:
            if type(flag) is not int or not 0 <= flag < bits:
                raise ValueError("completed comparisons have no legal flag cell")
            expected = _andterm(*[_eqterm(("var", a), ("var", b)) for a, b in completed])
            if cells[flag] != expected:
                raise ValueError("comparison flag does not denote the original equalities")
            occupied.add(flag)
        elif flag is not None:
            raise ValueError("a flag was invented before any comparison")
        if any(cells[i] != ("const", 0) for i in range(bits) if i not in occupied):
            raise ValueError("a supposedly blank cell retains an uncharged past fact")
    expected_flag = program["steps"][-1]["flag_cell_after"] if program["steps"] else None
    if program["final_flag_cell"] != expected_flag or program["write_instructions"] != writes:
        raise ValueError("incorrect final flag or write cost")


def verify(spec: dict[str, Any], plan: dict[str, Any]) -> bool:
    circuit = _circuit(spec)
    if plan["source_laws"] != deepcopy(spec) or plan["read_order"] != spec["read_order"]:
        raise ValueError("plan does not belong to this raw native source")
    if (plan["variables"] != list(circuit.variables)
            or plan["gate_access"] != spec.get("gate_access", "end_only")
            or plan["public_clock_positions"] != len(spec["read_order"]) + 1
            or plan["persistent_history_channel"] is not False):
        raise ValueError("the stated handoff or public clock differs from the native contract")
    pairs = _matching_equalities(circuit)
    method = plan["method"]
    if method in ("matching_equality", "early_interleaved_equality"):
        if pairs is None or [list(pair) for pair in pairs] != plan["pairs"]:
            raise ValueError("claimed matching decomposition is not in the supplied circuit")
        expected_stages = _equality_stages(spec["read_order"], pairs)
        if plan["stages"] != expected_stages or plan["enumerated_complete_assignments"] != 0:
            raise ValueError("incorrect native frontier or width certificate")
        if method == "early_interleaved_equality":
            order = spec["read_order"]
            if (spec.get("gate_access", "end_only") != "early" or len(order) != 2 * len(pairs)
                    or any(set(order[i:i + 2]) not in [set(pair) for pair in pairs]
                           for i in range(0, len(order), 2))):
                raise ValueError("early construction violates its native order/access scope")
            minimum = 2 if pairs else 1
        else:
            if spec.get("gate_access", "end_only") != "end_only":
                raise ValueError("end-only width is not an optimum claim for this access law")
            minimum = max(stage["width"] for stage in expected_stages)
            _verify_register(plan)
    elif method == "explicit_residuals":
        if spec.get("gate_access", "end_only") != "end_only":
            raise ValueError("explicit residual theorem assumes the end-only gate")
        stages = plan["stages"]
        n = len(spec["read_order"])
        if len(stages) != n + 1 or stages[0]["width"] != 1:
            raise ValueError("invalid residual-stage dimensions")
        first = stages[0]["residuals"][0]
        if len(first) != 1 << n:
            raise ValueError("initial residual has incorrect domain")
        for word in range(1 << n):
            assignment = {v: word >> (n - i - 1) & 1 for i, v in enumerate(spec["read_order"])}
            if first[word] != circuit.evaluate(assignment):
                raise ValueError("initial residual differs from the raw task circuit")
        reachable = {0}
        for position, stage in enumerate(stages):
            rows = [tuple(row) for row in stage["residuals"]]
            if (stage["width"] != len(rows) or len(set(rows)) != len(rows)
                    or reachable != set(range(len(rows)))
                    or any(len(row) != 1 << (n - position) or any(v not in (0, 1) for v in row) for row in rows)):
                raise ValueError("residual classes are duplicate, unreachable or malformed")
            for code, prefix in enumerate(stage["representative_prefixes"]):
                if not 0 <= prefix < 1 << position:
                    raise ValueError("residual representative is not a legal original prefix")
                block = 1 << (n - position)
                if tuple(first[prefix * block:(prefix + 1) * block]) != rows[code]:
                    raise ValueError("residual does not denote its stated original prefix")
            if position < n:
                table = plan["update_tables"][position]
                if len(table) != len(rows):
                    raise ValueError("residual update table has wrong domain")
                reachable = set()
                for code, row in enumerate(rows):
                    half = len(row) // 2
                    if len(table[code]) != 2:
                        raise ValueError("a flash update has the wrong observation alphabet")
                    for flash in (0, 1):
                        new = table[code][flash]
                        if not 0 <= new < stages[position + 1]["width"]:
                            raise ValueError("residual update refers to a nonexistent mark")
                        expected = row[flash * half:(flash + 1) * half]
                        if tuple(stages[position + 1]["residuals"][new]) != expected:
                            raise ValueError("update is not the native next-variable cofactor")
                        reachable.add(new)
        if plan["terminal_choices"] != [row[0] for row in stages[-1]["residuals"]]:
            raise ValueError("final action does not follow the terminal residual")
        minimum = max(stage["width"] for stage in stages)
    else:
        raise ValueError("unknown construction method")
    if plan["minimum_states"] != minimum or plan["minimum_bits"] != (minimum - 1).bit_length():
        raise ValueError("incorrect minimum retained-state count")
    frozen = (2 if pairs else 1) if method in ("matching_equality", "early_interleaved_equality") else plan["stages"][-1]["width"]
    if plan["frozen_decision_states"] != frozen or plan["frozen_decision_bits"] != (frozen - 1).bit_length():
        raise ValueError("incorrect frozen-decision memory comparison")
    raw_medium = spec.get("medium", {"kind": "marker"})
    kind = raw_medium.get("kind", "marker")
    if plan["medium"]["kind"] != kind:
        raise ValueError("certificate changed the permitted medium")
    if kind == "marker":
        capacity = raw_medium.get("positions", minimum)
        if plan["medium"]["positions"] != capacity or plan["medium"]["used_positions"] != minimum:
            raise ValueError("incorrect marker capacity")
        if plan["medium"]["physical_scaffold_positions"] != capacity or plan["medium"]["set_cost_per_observation"] != 1:
            raise ValueError("incorrect marker scaffold or update cost")
        enough = capacity >= minimum
    elif kind == "boolean_register":
        capacity = raw_medium.get("bits", (minimum - 1).bit_length())
        if plan["medium"]["bits"] != capacity or plan["medium"]["used_bits"] != (minimum - 1).bit_length():
            raise ValueError("incorrect register capacity")
        if plan["medium"]["native_update_primitives"] != ["CopyFlash", "XorFlash", "Not", "And", "Clear"]:
            raise ValueError("certificate changed the register's permitted native operations")
        enough = (1 << capacity) >= minimum
    else:
        raise ValueError("unrecognized native update medium")
    if plan["status"] != ("possible" if enough else "impossible"):
        raise ValueError("incorrect capacity obstruction claim")
    if not enough:
        obstruction = plan["obstruction"]
        if obstruction["required_states"] != minimum or obstruction["available_states"] != (capacity if kind == "marker" else 1 << capacity):
            raise ValueError("obstruction counts disagree with the native medium")
        position = _nat(obstruction["position"], "obstruction position")
        if position > len(spec["read_order"]):
            raise ValueError("obstruction is outside the native sequence")
        if ((method == "early_interleaved_equality" and position != 1)
                or (method != "early_interleaved_equality" and plan["stages"][position]["width"] != minimum)):
            raise ValueError("claimed obstruction is not present at its named native cut")
    return True


class NativeTapeGate:
    """The native execution boundary; its API never returns an old symbol."""

    def __init__(self, spec: dict[str, Any], assignment: dict[str, int], payloads: tuple[int, int]) -> None:
        circuit = _circuit(spec)
        if set(assignment) != set(circuit.variables):
            raise ValueError("native initialization needs exactly the independent source bits")
        self.source_laws = deepcopy(spec)
        self.read_order = tuple(spec["read_order"])
        self.gate_access = spec.get("gate_access", "end_only")
        self.__unread = {name: _bit(value) for name, value in assignment.items()}
        self.__payloads: tuple[int, int] | None = tuple(_bit(value) for value in payloads)
        if len(self.__payloads) != 2:
            raise ValueError("there are exactly two native payload panels")
        self.__position = 0

    @property
    def public_position(self) -> int:
        return self.__position

    def read_next(self) -> int:
        if self.__payloads is None or self.__position == len(self.read_order):
            raise ValueError("there is no legal next native flash")
        name = self.read_order[self.__position]
        value = self.__unread.pop(name)
        self.__position += 1
        return value

    def open_panel(self, panel: int) -> int:
        _bit(panel)
        if self.__payloads is None:
            raise ValueError("second opening, reset and copying are unavailable")
        if self.gate_access == "end_only" and self.__position != len(self.read_order):
            raise ValueError("the payload gate has not yet unlocked")
        value = self.__payloads[panel]
        self.__payloads = None
        self.__unread.clear()
        return value


def execute(spec: dict[str, Any], plan: dict[str, Any], device: NativeTapeGate,
            audit_sink: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    """Execute with stateless reader calls; resource meters are external observers."""
    verify(spec, plan)
    if device.source_laws != plan["source_laws"]:
        raise ValueError("device and protocol have different native laws")
    if device.public_position != 0:
        raise ValueError("a new execution requires the initial native stream position")
    record = initial_record(plan)
    reads = sets = bit_writes = 0
    while True:
        position = device.public_position
        action = next_action(plan, position, record)
        if action["kind"] == "choose":
            answer = device.open_panel(action["panel"])
            if audit_sink is not None:
                audit_sink({"event": "choose", "public_position": position,
                            "record": list(record) if isinstance(record, tuple) else record,
                            "panel": action["panel"], "answer": answer})
            return {"answer": answer, "chosen_panel": action["panel"],
                    "final_record": list(record) if isinstance(record, tuple) else record,
                    "native_stream_observations": reads, "native_panel_openings": 1,
                    "marker_set_operations": sets, "register_write_instructions": bit_writes,
                    "public_clock_positions": plan["public_clock_positions"],
                    "history_available_to_controller": False}
        flash = device.read_next()
        record = update_record(plan, position, record, flash)
        reads += 1
        if plan["medium"]["kind"] == "marker":
            sets += 1
        elif plan["method"] == "early_interleaved_equality":
            bit_writes += 1
        else:
            bit_writes += len(plan["register_program"]["steps"][position]["operations"])
        if audit_sink is not None:
            audit_sink({"event": "flash_then_handoff", "variable": action["variable"],
                        "flash": flash, "public_position_after": position + 1,
                        "record_after": list(record) if isinstance(record, tuple) else record})
        # The old flash is absent at the fresh-reader action boundary.
        del flash


def run(spec: dict[str, Any], assignment: dict[str, int], payloads: tuple[int, int] = (0, 1),
        audit_sink: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    plan = compile_raw(spec)
    return execute(spec, plan, NativeTapeGate(spec, assignment, payloads), audit_sink)


def describe_record(plan: dict[str, Any], position: int,
                    record: int | tuple[int, ...]) -> dict[str, Any]:
    """Return original-source meanings; these labels are derived, not inputs."""
    if plan["method"] == "explicit_residuals":
        _check_marker(plan, position, record)
        return {"meaning": "the task after substituting the observed original prefix",
                "remaining_variables": plan["read_order"][position:],
                "residual_truth_values": plan["stages"][position]["residuals"][record]}
    if plan["method"] == "early_interleaved_equality":
        bit = record if isinstance(record, int) else (record[0] if record else 0)
        if position % 2:
            return {"completed_pairs_equal": plan["read_order"][:position - 1],
                    "original_endpoint": plan["read_order"][position - 1], "value": bit}
        return {"all_completed_pairs_equal": not bool(bit),
                "release_on_mismatch": bool(bit), "original_prefix_length": position}
    stage = plan["stages"][position]
    if plan["medium"]["kind"] == "marker":
        _check_marker(plan, position, record)
        if stage["reject_code"] is not None and record == stage["reject_code"]:
            return {"meaning": "at least one completed original pair is unequal",
                    "completed_pairs": [plan["pairs"][i] for i in stage["completed_pairs"]]}
        values = {str(pair): record >> i & 1 for i, pair in enumerate(stage["frontier"])}
        equal = True
    else:
        if position == 0:
            return {"completed_pairs_equal": True, "remembered_original_endpoints": []}
        step = plan["register_program"]["steps"][position - 1]
        values = {pair: record[cell] for pair, cell in step["frontier_cells_after"].items()}
        equal = True if step["flag_cell_after"] is None else bool(record[step["flag_cell_after"]])
    return {"completed_pairs_equal": equal,
            "completed_pairs": [plan["pairs"][i] for i in stage["completed_pairs"]],
            "remembered_original_endpoints": [
                {"variable": stage["frontier_observed_variables"][pair], "value": value}
                for pair, value in values.items()]}


def separating_pasts(plan: dict[str, Any], position: int, first: int,
                     second: int) -> dict[str, Any]:
    """Produce two pasts and ONE common future that requires different choices.

    Both worlds may use payloads (0,1). Whichever panel a merged controller
    opens, it receives the same response in both worlds, but the required
    original answers differ.  This is a necessity witness for a distinction.
    """
    if first == second:
        raise ValueError("choose two distinct residual classes")
    if not 0 <= position <= len(plan["read_order"]):
        raise ValueError("position is out of range")
    if plan["method"] == "early_interleaved_equality":
        if position != 1 or {first, second} != {0, 1}:
            raise ValueError("the early-law lower bound uses the first unfinished pair")
        order = plan["read_order"]
        prefix_a = {order[0]: first}
        prefix_b = {order[0]: second}
        suffix = {name: 0 for name in order[1:]}
        suffix[order[1]] = first
        answer_a, answer_b = 1, 0
    elif plan["method"] == "explicit_residuals":
        stage = plan["stages"][position]
        if not (0 <= first < stage["width"] and 0 <= second < stage["width"]):
            raise ValueError("residual class is out of range")
        n = len(plan["read_order"])
        a, b = stage["residuals"][first], stage["residuals"][second]
        suffix_index = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
        def unpack(word: int, names: list[str]) -> dict[str, int]:
            return {name: word >> (len(names) - i - 1) & 1 for i, name in enumerate(names)}
        prefix_a = unpack(stage["representative_prefixes"][first], plan["read_order"][:position])
        prefix_b = unpack(stage["representative_prefixes"][second], plan["read_order"][:position])
        suffix = unpack(suffix_index, plan["read_order"][position:])
        answer_a, answer_b = a[suffix_index], b[suffix_index]
    else:
        stage = plan["stages"][position]
        if not (0 <= first < stage["width"] and 0 <= second < stage["width"]):
            raise ValueError("residual class is out of range")
        order = plan["read_order"]
        observed = set(order[:position])
        def prefix_for(code: int) -> dict[str, int]:
            prefix = {name: 0 for name in order[:position]}
            if stage["reject_code"] is not None and code == stage["reject_code"]:
                pair = plan["pairs"][stage["completed_pairs"][0]]
                prefix[pair[1]] = 1
            else:
                for i, pair in enumerate(stage["frontier"]):
                    prefix[stage["frontier_observed_variables"][str(pair)]] = code >> i & 1
            return prefix
        prefix_a, prefix_b = prefix_for(first), prefix_for(second)
        good = second if first == stage["reject_code"] else first
        suffix = {name: 0 for name in order[position:]}
        for i, pair in enumerate(stage["frontier"]):
            mate = next(name for name in plan["pairs"][pair] if name not in observed)
            suffix[mate] = good >> i & 1
        def evaluate_pair_assignment(prefix: dict[str, int]) -> int:
            values = dict(prefix, **suffix)
            return int(all(values[a] == values[b] for a, b in plan["pairs"]))
        answer_a, answer_b = evaluate_pair_assignment(prefix_a), evaluate_pair_assignment(prefix_b)
    if answer_a == answer_b:
        raise AssertionError("constructed pasts do not require distinct final choices")
    return {"position": position, "classes": [first, second],
            "past_a": prefix_a, "past_b": prefix_b, "common_future": suffix,
            "required_panels": [answer_a, answer_b], "same_payloads": [0, 1],
            "response_to_panel_0_in_both_worlds": 0,
            "response_to_panel_1_in_both_worlds": 1}


def check_separating_pasts(spec: dict[str, Any], witness: dict[str, Any]) -> bool:
    circuit = _circuit(spec)
    position = _nat(witness["position"], "separation position")
    if position > len(spec["read_order"]):
        raise ValueError("separating past is longer than the native stream")
    if (set(witness["past_a"]) != set(spec["read_order"][:position])
            or set(witness["past_b"]) != set(spec["read_order"][:position])
            or set(witness["common_future"]) != set(spec["read_order"][position:])):
        raise ValueError("pasts and future do not follow the native read order")
    answers = [circuit.evaluate(dict(witness[key], **witness["common_future"]))
               for key in ("past_a", "past_b")]
    if answers != witness["required_panels"] or answers[0] == answers[1]:
        raise ValueError("the common native continuation does not discriminate these pasts")
    if witness["same_payloads"] != [0, 1]:
        raise ValueError("payload witness must exhibit the two different requested answers")
    if witness["response_to_panel_0_in_both_worlds"] != 0 or witness["response_to_panel_1_in_both_worlds"] != 1:
        raise ValueError("claimed native panel responses differ from the supplied common payloads")
    return True


def _update_outcomes(word: int, flash: int, cells: int, operations: tuple[str, ...]) -> dict[int, dict[str, Any]]:
    outcomes: dict[int, dict[str, Any]] = {}
    if "Keep" in operations:
        outcomes[word] = {"op": "Keep"}
    for cell in range(cells):
        if "CopyFlash" in operations:
            new = (word & ~(1 << cell)) | (flash << cell)
            outcomes.setdefault(new, {"op": "CopyFlash", "cell": cell})
        if "XorFlash" in operations:
            new = word ^ (flash << cell)
            outcomes.setdefault(new, {"op": "XorFlash", "cell": cell})
    if not outcomes:
        raise ValueError("the medium permits no update for this flash")
    return outcomes


def _local_medium(spec: dict[str, Any], cells: int | None,
                  operations: tuple[str, ...] | None) -> tuple[int, tuple[str, ...]]:
    medium = spec.get("medium", {})
    if medium.get("kind") == "local_cells":
        declared_cells = _nat(medium["cells"], "declared cell count")
        declared_operations = tuple(medium["operations"])
        if cells is not None and cells != declared_cells:
            raise ValueError("search changed the declared record capacity")
        if operations is not None and operations != declared_operations:
            raise ValueError("search changed the physically permitted updates")
        cells, operations = declared_cells, declared_operations
    if cells is None:
        raise ValueError("a local-update cell capacity must be supplied")
    _nat(cells, "cell count")
    operations = ("Keep", "CopyFlash") if operations is None else tuple(operations)
    if not set(operations) <= {"Keep", "CopyFlash", "XorFlash"}:
        raise ValueError("unsupported physical update operation")
    return cells, operations


def synthesize_local_updates(spec: dict[str, Any], cells: int | None = None,
                             operations: tuple[str, ...] | None = None) -> dict[str, Any]:
    """Exact joint update/final-action search for a stated local-update medium.

    Complete source prefixes are used by the OFFLINE constructor, not by
    the emitted controller. Each emitted update depends only on public
    position, old cell word and current flash. This is deliberately an
    explicit finite baseline, used here to verify the physical-update gap.
    """
    circuit = _circuit(spec)
    if spec.get("gate_access", "end_only") != "end_only":
        raise ValueError("this local-update search assumes the locked end gate")
    cells, operations = _local_medium(spec, cells, operations)
    n = len(spec["read_order"])
    target = {word: circuit.evaluate({v: word >> (n - i - 1) & 1
              for i, v in enumerate(spec["read_order"])}) for word in range(1 << n)}
    failed_policies: list[dict[str, Any]] = []
    checked = 0

    def search(position: int, prefix_to_word: dict[int, int], tables: list[list[dict[str, Any]]]):
        nonlocal checked
        if position == n:
            checked += 1
            required: dict[int, int] = {}
            first_prefix: dict[int, int] = {}
            for prefix, word in sorted(prefix_to_word.items()):
                if word in required and required[word] != target[prefix]:
                    earlier = first_prefix[word]
                    failed_policies.append({"updates": [[dict(row) for row in table] for table in tables],
                        "collision": {"record": word, "histories": [earlier, prefix],
                                      "required_panels": [target[earlier], target[prefix]]}})
                    return None
                required[word], first_prefix[word] = target[prefix], prefix
            return {"updates": [[dict(row) for row in table] for table in tables],
                    "final_choices": {str(word): answer for word, answer in sorted(required.items())}}
        groups = sorted({(word, bit) for word in prefix_to_word.values() for bit in (0, 1)})
        choices = [_update_outcomes(word, flash, cells, operations) for word, flash in groups]
        for selected in product(*[sorted(options) for options in choices]):
            table = [{"old_record": word, "flash": flash, "new_record": new,
                      "instruction": options[new]}
                     for (word, flash), options, new in zip(groups, choices, selected)]
            mapping = {(row["old_record"], row["flash"]): row["new_record"] for row in table}
            new_prefixes = {(prefix << 1) | flash: mapping[word, flash]
                            for prefix, word in prefix_to_word.items() for flash in (0, 1)}
            result = search(position + 1, new_prefixes, tables + [table])
            if result is not None:
                return result
        return None

    policy = search(0, {0: 0}, [])
    result = {"source_laws": deepcopy(spec), "cells": cells, "operations": list(operations),
            "status": "possible" if policy is not None else "impossible",
            "policy": policy, "complete_update_policies_examined": checked,
            "search_exhausted": policy is None,
            "losing_policy_collisions": failed_policies if policy is None else [],
            "final_action_is_synthesized_with_updates": True,
            "all_unreachable_update_table_entries_are_irrelevant": True}
    if policy is not None:
        result["worst_case_write_instructions"] = local_policy_write_bound(result)
    return result


def local_policy_write_bound(result: dict[str, Any]) -> int:
    """Compute a source-independent bound from the installed public policy.

    The value is the exact maximum for this native class: every Boolean
    continuation is an admissible stream. The dynamic-programming states
    belong to OFFLINE analysis of the policy, not to its runtime record.
    """
    if result.get("status") != "possible" or result.get("policy") is None:
        raise ValueError("a write bound requires an executable installed policy")
    best_cost = {0: 0}
    for table in result["policy"]["updates"]:
        lookup = {(row["old_record"], row["flash"]): row for row in table}
        if len(lookup) != len(table):
            raise ValueError("a local update table has duplicate decisions")
        following: dict[int, int] = {}
        for record, cost in best_cost.items():
            for flash in (0, 1):
                if (record, flash) not in lookup:
                    raise ValueError("installed policy omits a reachable flash update")
                row = lookup[record, flash]
                new_cost = cost + int(row["instruction"]["op"] != "Keep")
                following[row["new_record"]] = max(following.get(row["new_record"], -1), new_cost)
        best_cost = following
    return max(best_cost.values())


def verify_local_policy(spec: dict[str, Any], result: dict[str, Any]) -> bool:
    if result.get("status") not in ("possible", "impossible"):
        raise ValueError("unknown local-controller result status")
    if result["source_laws"] != deepcopy(spec):
        raise ValueError("local controller is for a different native source")
    circuit = _circuit(spec)
    n = len(spec["read_order"])
    cells, operations = _local_medium(spec, result["cells"], tuple(result["operations"]))
    policies = ([result["policy"]] if result["status"] == "possible"
                else result["losing_policy_collisions"])
    for item in policies:
        tables = item["updates"]
        if len(tables) != n:
            raise ValueError("controller does not implement every native flash")
        endings: dict[int, tuple[int, int]] = {}
        for source in range(1 << n):
            record = 0
            assignment = {v: source >> (n - i - 1) & 1 for i, v in enumerate(spec["read_order"])}
            for position, variable in enumerate(spec["read_order"]):
                flash = assignment[variable]
                matches = [row for row in tables[position] if row["old_record"] == record and row["flash"] == flash]
                if len(matches) != 1:
                    raise ValueError("controller is not a single-valued fresh-reader update")
                row = matches[0]
                allowed = _update_outcomes(record, flash, cells, operations)
                if row["new_record"] not in allowed or row["instruction"] != allowed[row["new_record"]]:
                    raise ValueError("controller uses an unavailable physical update")
                record = row["new_record"]
            expected = circuit.evaluate(assignment)
            endings[source] = record, expected
            if result["status"] == "possible" and item["final_choices"].get(str(record)) != expected:
                raise ValueError("final action does not follow from the surviving record")
        if result["status"] == "impossible":
            collision = item["collision"]
            a, b = collision["histories"]
            if (endings[a][0] != endings[b][0] or endings[a][1] == endings[b][1]
                    or collision["record"] != endings[a][0]
                    or collision["required_panels"] != [endings[a][1], endings[b][1]]):
                raise ValueError("claimed update policy has no stated conflicting pasts")
    if result["status"] == "impossible":
        # Exhaustive coverage is checked independently of the supplied table
        # list, by counting all reachable update-effect choices and matching
        # their serialized tables. Unreachable entries cannot affect any run.
        supplied = {json.dumps(item["updates"], sort_keys=True) for item in policies}
        enumerated: set[str] = set()
        def visit(position: int, prefix_words: dict[int, int], tables: list[list[dict[str, Any]]]) -> None:
            if position == n:
                enumerated.add(json.dumps(tables, sort_keys=True))
                return
            keys = sorted({(word, flash) for word in prefix_words.values() for flash in (0, 1)})
            possibilities = [_update_outcomes(word, flash, cells, operations) for word, flash in keys]
            for values in product(*[sorted(options) for options in possibilities]):
                table = [{"old_record": word, "flash": flash, "new_record": new,
                          "instruction": options[new]}
                         for (word, flash), options, new in zip(keys, possibilities, values)]
                lookup = {(row["old_record"], row["flash"]): row["new_record"] for row in table}
                new_prefixes = {(prefix << 1) | bit: lookup[word, bit]
                                for prefix, word in prefix_words.items() for bit in (0, 1)}
                visit(position + 1, new_prefixes, tables + [table])
        visit(0, {0: 0}, [])
        if supplied != enumerated or len(policies) != len(enumerated):
            raise ValueError("the impossibility certificate does not cover every legal update policy")
        if result["complete_update_policies_examined"] != len(enumerated) or not result["search_exhausted"]:
            raise ValueError("incorrect exhaustive-search claim")
    elif result.get("worst_case_write_instructions") != local_policy_write_bound(result):
        raise ValueError("reported write bound differs from the installed public policy")
    return True


def execute_local_policy(spec: dict[str, Any], result: dict[str, Any], device: NativeTapeGate,
                         audit_sink: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    verify_local_policy(spec, result)
    if result["status"] != "possible" or result["source_laws"] != device.source_laws:
        raise ValueError("no valid local controller for this native device")
    if device.public_position != 0:
        raise ValueError("a new local-controller execution requires an unread stream")
    record = 0
    policy = result["policy"]
    for position in range(len(spec["read_order"])):
        flash = device.read_next()
        row = next(row for row in policy["updates"][position]
                   if row["old_record"] == record and row["flash"] == flash)
        instruction = row["instruction"]
        if instruction["op"] == "CopyFlash":
            record = (record & ~(1 << instruction["cell"])) | (flash << instruction["cell"])
        elif instruction["op"] == "XorFlash":
            record ^= flash << instruction["cell"]
        elif instruction["op"] != "Keep":
            raise ValueError("illegal local write instruction")
        if record != row["new_record"]:
            raise AssertionError("native update differs from its certified effect")
        if audit_sink is not None:
            audit_sink({"event": "flash_then_handoff", "position": position + 1,
                        "flash": flash, "instruction": row["instruction"], "record": record})
        del flash, row, instruction
    panel = policy["final_choices"][str(record)]
    answer = device.open_panel(panel)
    return {"answer": answer, "chosen_panel": panel, "final_record": record,
            "native_stream_observations": len(spec["read_order"]), "native_panel_openings": 1,
            "register_write_instructions_bound": result["worst_case_write_instructions"],
            "write_bound_depends_only_on_installed_policy": True,
            "record_cells": result["cells"],
            "history_available_to_controller": False}


def check_audit_trace(spec: dict[str, Any], plan: dict[str, Any], events: list[dict[str, Any]]) -> bool:
    """Check recorded native receipts and updates, without authenticating receipts."""
    verify(spec, plan)
    record = initial_record(plan)
    position = 0
    terminal = False
    for event in events:
        if terminal:
            raise ValueError("a trace continued after its destructive release")
        expected = next_action(plan, position, record)
        if event["event"] == "flash_then_handoff":
            if expected["kind"] != "read" or event["variable"] != expected["variable"]:
                raise ValueError("trace observes a wrong or unavailable native cell")
            record = update_record(plan, position, record, event["flash"])
            position += 1
            visible = list(record) if isinstance(record, tuple) else record
            if event["record_after"] != visible or event["public_position_after"] != position:
                raise ValueError("retained mark is inconsistent with the current native receipt")
        elif event["event"] == "choose":
            visible = list(record) if isinstance(record, tuple) else record
            if (expected["kind"] != "choose" or expected["panel"] != event["panel"]
                    or event["record"] != visible or event["public_position"] != position):
                raise ValueError("fresh reader's choice does not follow from the surviving record")
            _bit(event["answer"])
            terminal = True
        else:
            raise ValueError("unknown native trace event")
    if not terminal:
        raise ValueError("trace has not reached a warranted native answer")
    return True
