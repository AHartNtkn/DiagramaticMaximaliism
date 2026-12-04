#!/usr/bin/env python3
"""Compress induced local tables into controlled unary mechanisms.

Input: compiled reader certificates, with no native operation tables.
For each local table, fix all operands except the first.  A resulting unary
transition is implemented as a constant reset, a uniform cyclic shift, or its
unchanged finite table.  This is a declared implementation pass after quotient
derivation, not a restriction on what the source algebra may mean.

Python 3.10 or later; standard library only.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter
from typing import Sequence

from quotients import address


def check_values(values: Sequence[int], states: int) -> None:
    if states < 1:
        raise ValueError("A local alphabet needs at least one state")
    if any(not isinstance(value, int) or value < 0 or value >= states for value in values):
        raise ValueError("A transition value lies outside its local alphabet")


def compress_transition(values: Sequence[int], states: int) -> dict:
    """Classify a unary transition by equalities of its actual table entries."""
    values = tuple(values)
    check_values(values, states)
    if len(values) != states:
        raise ValueError("A unary transition needs one output per local state")
    if all(value == values[0] for value in values):
        return {"kind": "reset", "states": states, "value": values[0]}
    delta = values[0] % states
    if all((value - state) % states == delta for state, value in enumerate(values)):
        return {"kind": "cyclic_shift", "states": states, "delta": delta}
    return {"kind": "table", "states": states, "values": list(values)}


def execute_transition(descriptor: dict, value: int) -> int:
    states = descriptor["states"]
    check_values([value], states)
    kind = descriptor["kind"]
    if kind == "reset":
        check_values([descriptor["value"]], states)
        return descriptor["value"]
    if kind == "cyclic_shift":
        check_values([descriptor["delta"]], states)
        return (value + descriptor["delta"]) % states
    if kind == "table":
        table = descriptor["values"]
        check_values(table, states)
        if len(table) != states:
            raise ValueError("Wrong fallback transition length")
        return table[value]
    raise ValueError(f"Unknown transition mechanism: {kind}")


def controlled_transitions(table: Sequence[int], states: int, arity: int) -> list[dict]:
    """Infer T(u)=f(u,c2,...,cr) for every tuple of fixed controls."""
    if arity < 1:
        raise ValueError("The local operation must have positive arity")
    check_values(table, states)
    if len(table) != states ** arity:
        raise ValueError("Wrong local operation table length")
    result = []
    for controls in itertools.product(range(states), repeat=arity - 1):
        transition = [table[address((value,) + controls, states)] for value in range(states)]
        result.append(compress_transition(transition, states))
    return result


class Intern:
    def __init__(self, prefix: str):
        self.prefix = prefix
        self.values: dict[str, dict] = {}
        self.keys: dict[str, str] = {}

    def add(self, value: dict) -> str:
        key = json.dumps(value, sort_keys=True, separators=(",", ":"))
        if key not in self.keys:
            identifier = f"{self.prefix}{len(self.values):03d}"
            self.keys[key] = identifier
            self.values[identifier] = value
        return self.keys[key]


def execute_local(bundle: dict, program_id: str, inputs: Sequence[int]) -> int:
    program = bundle["coordinate_programs"][program_id]
    if len(inputs) != program["arity"]:
        raise ValueError("Wrong local mechanism arity")
    states = program["states"]
    check_values(inputs, states)
    section = address(inputs[1:], states)
    descriptor_id = program["controlled_descriptors"][section]
    return execute_transition(bundle["descriptors"][descriptor_id], inputs[0])


def compile_mechanisms(certificates: dict) -> dict:
    descriptors = Intern("d")
    programs = Intern("p")
    compiled = {}
    section_uses: Counter = Counter()
    for name in sorted(certificates):
        certificate = certificates[name]
        if certificate.get("format") != "local-reader/1":
            raise ValueError(f"Unknown local-reader certificate: {name}")
        sizes = certificate["coordinate_sizes"]
        operations = {}
        for operation_name in sorted(certificate["operations"]):
            operation = certificate["operations"][operation_name]
            if len(operation["local_tables"]) != len(sizes):
                raise ValueError("The number of tables does not match the coordinate count")
            program_ids = []
            for states, table in zip(sizes, operation["local_tables"]):
                sections = controlled_transitions(table, states, operation["arity"])
                section_uses.update(section["kind"] for section in sections)
                descriptor_ids = [descriptors.add(section) for section in sections]
                program_ids.append(programs.add({
                    "states": states,
                    "arity": operation["arity"],
                    "controlled_descriptors": descriptor_ids,
                }))
            operations[operation_name] = {"arity": operation["arity"], "coordinate_programs": program_ids}
        compiled[name] = {
            "coordinate_sizes": list(sizes),
            "codes": {label: list(code) for label, code in certificate["codes"].items()},
            "operations": operations,
        }
    result = {
        "format": "local-mechanisms/1",
        "variable_operand": 0,
        "control_order": "remaining operands, in source argument order",
        "descriptors": descriptors.values,
        "coordinate_programs": programs.values,
        "certificates": compiled,
        "summary": {
            "certificates": len(compiled),
            "controlled_sections": sum(section_uses.values()),
            "descriptor_uses_by_kind": dict(sorted(section_uses.items())),
            "unique_descriptors": len(descriptors.values),
            "unique_descriptors_by_kind": dict(sorted(Counter(value["kind"] for value in descriptors.values.values()).items())),
            "unique_coordinate_programs": len(programs.values),
        },
    }
    result["summary"]["local_input_tuples_checked"] = verify_mechanisms(certificates, result)
    return result


def verify_mechanisms(certificates: dict, bundle: dict) -> int:
    """Check EVERY local-table input tuple, including all fixed-control choices."""
    if bundle.get("format") != "local-mechanisms/1":
        raise ValueError("Unknown mechanism format")
    if set(bundle["certificates"]) != set(certificates):
        raise ValueError("The mechanism bundle has a different certificate set")
    checked = 0
    for name, source in certificates.items():
        compiled = bundle["certificates"][name]
        if compiled["coordinate_sizes"] != source["coordinate_sizes"] or compiled["codes"] != source["codes"]:
            raise ValueError("Compression changed the operand denotation dictionary")
        if set(compiled["operations"]) != set(source["operations"]):
            raise ValueError("Compression changed the operation signature")
        for operation_name, operation in source["operations"].items():
            target = compiled["operations"][operation_name]
            if target["arity"] != operation["arity"]:
                raise ValueError("Compression changed an operation arity")
            if len(target["coordinate_programs"]) != len(source["coordinate_sizes"]):
                raise ValueError("Compression changed the number of coordinates")
            for coordinate, (states, table, program_id) in enumerate(zip(
                source["coordinate_sizes"], operation["local_tables"], target["coordinate_programs"]
            )):
                program = bundle["coordinate_programs"][program_id]
                if program["states"] != states or program["arity"] != operation["arity"]:
                    raise ValueError("Compression changed a local state alphabet or arity")
                for inputs in itertools.product(range(states), repeat=operation["arity"]):
                    expected = table[address(inputs, states)]
                    actual = execute_local(bundle, program_id, inputs)
                    if actual != expected:
                        raise ValueError(f"Incorrect compression: {name}, {operation_name}, coordinate {coordinate}, inputs {inputs}, expected {expected}, got {actual}")
                    checked += 1
    return checked


class MechanismReader:
    """Execute compressed mechanisms using the unchanged element-code dictionary."""

    def __init__(self, bundle: dict, certificate_name: str):
        if bundle.get("format") != "local-mechanisms/1":
            raise ValueError("Unknown mechanism format")
        self.bundle = bundle
        self.certificate = bundle["certificates"][certificate_name]
        self.codes = {label: tuple(code) for label, code in self.certificate["codes"].items()}
        self.names = {code: label for label, code in self.codes.items()}
        if len(self.names) != len(self.codes):
            raise ValueError("The operand-code dictionary is not injective")

    def trace(self, operation_name: str, operands: Sequence[str]) -> dict:
        operation = self.certificate["operations"][operation_name]
        if len(operands) != operation["arity"]:
            raise ValueError("Wrong mechanism reader arity")
        codes = [self.codes[label] for label in operands]
        output = []
        actions = []
        for coordinate, program_id in enumerate(operation["coordinate_programs"]):
            program = self.bundle["coordinate_programs"][program_id]
            inputs = tuple(code[coordinate] for code in codes)
            descriptor_id = program["controlled_descriptors"][address(inputs[1:], program["states"])]
            descriptor = self.bundle["descriptors"][descriptor_id]
            result = execute_transition(descriptor, inputs[0])
            output.append(result)
            actions.append({"coordinate": coordinate, "inputs": list(inputs), "descriptor": descriptor, "result": result})
        code = tuple(output)
        if code not in self.names:
            raise ValueError("The mechanism result has no native element name")
        return {"operation": operation_name, "operands": list(operands), "operand_codes": [list(code) for code in codes], "actions": actions, "result_code": output, "result": self.names[code]}

    def apply(self, operation_name: str, operands: Sequence[str]) -> str:
        return self.trace(operation_name, operands)["result"]
