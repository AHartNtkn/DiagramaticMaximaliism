#!/usr/bin/env python3
"""Complete structured-program -> scalar bit controller -> spatial worksheet tool.

No source-specific procedure, whole-word arithmetic, addressing operation, or
native proposition oracle is part of the interpreter. An input instruction
receives exactly one bit from its named external port. All tape storage is a
fixed number of explicitly initialized binary cells.

Commands:
  python native_bit_compiler.py demo --output-dir PATH
  python native_bit_compiler.py check
  python native_bit_compiler.py compile program.json controller.json
  python native_bit_compiler.py render controller.json worksheet.svg
  python native_bit_compiler.py run controller.json inputs.json
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class InvalidProgram(ValueError):
    pass


def bit(value: Any) -> int:
    if type(value) is not int or value not in (0, 1):
        raise InvalidProgram(f"Expected a literal bit, got {value!r}")
    return value


def fields(node: dict[str, Any], required: set[str]) -> None:
    if not isinstance(node, dict) or set(node) != required:
        raise InvalidProgram(f"Expected exactly fields {sorted(required)}, got {node!r}")


def port_name(value: Any) -> str:
    if not isinstance(value, str) or not value or len(value) > 128:
        raise InvalidProgram("Port names must have between 1 and 128 characters")
    if any(ord(char) < 33 or ord(char) > 126 for char in value):
        raise InvalidProgram("Port names must use printable nonspace ASCII")
    return value


class Compiler:
    def __init__(self) -> None:
        self.code: list[dict[str, Any]] = []

    def emit(self, instruction: dict[str, Any], origin: str) -> int:
        index = len(self.code)
        self.code.append({**instruction, "origin": origin})
        return index

    def test(self, test: dict[str, Any], zero: int, one: int, origin: str) -> dict[str, Any]:
        if test.get("kind") == "tape":
            fields(test, {"kind"})
            return {"op": "branch_tape", "zero": zero, "one": one, "origin": origin}
        if test.get("kind") == "input":
            fields(test, {"kind", "port"})
            return {"op": "branch_input", "port": port_name(test["port"]),
                    "zero": zero, "one": one, "origin": origin}
        raise InvalidProgram(f"Unknown test {test!r}")

    def build(self, node: dict[str, Any], after: int, origin: str) -> int:
        if not isinstance(node, dict):
            raise InvalidProgram(f"Program node must be a JSON record: {node!r}")
        op = node.get("op")
        if op == "seq":
            fields(node, {"op", "items"})
            if not isinstance(node["items"], list):
                raise InvalidProgram("seq.items must be a list")
            result = after
            for index in range(len(node["items"]) - 1, -1, -1):
                result = self.build(node["items"][index], result, f"{origin}.items[{index}]")
            return result
        if op == "write":
            fields(node, {"op", "bit"})
            return self.emit({"op": "write", "bit": bit(node["bit"]), "next": after}, origin)
        if op == "move":
            fields(node, {"op", "direction"})
            if node["direction"] not in ("L", "R"):
                raise InvalidProgram("move.direction must be L or R")
            return self.emit({"op": "move", "direction": node["direction"], "next": after}, origin)
        if op == "emit":
            fields(node, {"op", "port", "value"})
            port = port_name(node["port"])
            if node["value"] == "head":
                return self.emit({"op": "emit_head", "port": port, "next": after}, origin)
            return self.emit({"op": "emit_const", "port": port,
                              "bit": bit(node["value"]), "next": after}, origin)
        if op == "if":
            fields(node, {"op", "test", "zero", "one"})
            zero = self.build(node["zero"], after, f"{origin}.zero")
            one = self.build(node["one"], after, f"{origin}.one")
            instruction = self.test(node["test"], zero, one, origin)
            return self.emit({k: v for k, v in instruction.items() if k != "origin"}, origin)
        if op == "while":
            fields(node, {"op", "test", "body"})
            guard = self.emit({"op": "halt"}, origin)
            body = self.build(node["body"], guard, f"{origin}.body")
            self.code[guard] = self.test(node["test"], after, body, origin)
            return guard
        if op == "halt":
            fields(node, {"op"})
            return self.emit({"op": "halt"}, origin)
        raise InvalidProgram(f"Unknown program operation: {op!r}")


def compile_program(specification: dict[str, Any]) -> dict[str, Any]:
    fields(specification, {"format", "tape", "head", "program", "legend"})
    if specification["format"] != "native-bit-program-v1":
        raise InvalidProgram("Expected native-bit-program-v1")
    tape = specification["tape"]
    if not isinstance(tape, list) or not tape:
        raise InvalidProgram("The initial tape is a nonempty explicit list of bits")
    tape = [bit(x) for x in tape]
    head = specification["head"]
    if type(head) is not int or not 0 <= head < len(tape):
        raise InvalidProgram("Initial head is outside the finite tape")
    legend = specification["legend"]
    if not isinstance(legend, list) or not all(isinstance(x, str) for x in legend):
        raise InvalidProgram("legend must be a list of text lines")
    compiler = Compiler()
    halt = compiler.emit({"op": "halt"}, "implicit-final-halt")
    entry = compiler.build(specification["program"], halt, "program")
    result = {"format": "native-bit-controller-v1", "tape": tape, "head": head,
              "entry": entry, "code": compiler.code, "legend": legend}
    validate_controller(result)
    return result


def validate_controller(controller: dict[str, Any]) -> None:
    fields(controller, {"format", "tape", "head", "entry", "code", "legend"})
    if controller["format"] != "native-bit-controller-v1":
        raise InvalidProgram("Expected native-bit-controller-v1")
    if not isinstance(controller["tape"], list) or not controller["tape"]:
        raise InvalidProgram("A controller must declare a nonempty fixed binary tape")
    for value in controller["tape"]:
        bit(value)
    if type(controller["head"]) is not int or not 0 <= controller["head"] < len(controller["tape"]):
        raise InvalidProgram("Invalid initial head")
    code = controller["code"]
    if not isinstance(code, list) or not code:
        raise InvalidProgram("The instruction list cannot be empty")
    if type(controller["entry"]) is not int or not 0 <= controller["entry"] < len(code):
        raise InvalidProgram("Invalid entry instruction")
    if not isinstance(controller["legend"], list) or not all(isinstance(x, str) for x in controller["legend"]):
        raise InvalidProgram("Invalid legend")
    for instruction in code:
        op = instruction.get("op")
        requirements = {
            "halt": {"op", "origin"},
            "write": {"op", "bit", "next", "origin"},
            "move": {"op", "direction", "next", "origin"},
            "emit_head": {"op", "port", "next", "origin"},
            "emit_const": {"op", "port", "bit", "next", "origin"},
            "branch_tape": {"op", "zero", "one", "origin"},
            "branch_input": {"op", "port", "zero", "one", "origin"},
        }
        if op not in requirements:
            raise InvalidProgram(f"Unknown controller instruction: {op!r}")
        fields(instruction, requirements[op])
        if not isinstance(instruction["origin"], str):
            raise InvalidProgram("Instruction origin must be text")
        for successor in ("next", "zero", "one"):
            if successor in instruction:
                target = instruction[successor]
                if type(target) is not int or not 0 <= target < len(code):
                    raise InvalidProgram("Controller successor is out of range")
        if "bit" in instruction:
            bit(instruction["bit"])
        if "port" in instruction:
            port_name(instruction["port"])
        if op == "move" and instruction["direction"] not in ("L", "R"):
            raise InvalidProgram("Controller direction must be L or R")


@dataclass
class Execution:
    status: str
    transitions: int
    input_bits: dict[str, int]
    outputs: dict[str, list[int]]
    tape: list[int]
    head: int
    state: int
    events: list[dict[str, Any]]
    trace: list[dict[str, Any]]

    def as_dict(self) -> dict[str, Any]:
        return dict(self.__dict__)


def run(controller: dict[str, Any], inputs: dict[str, list[int]],
        max_steps: int = 1_000_000, keep_trace: bool = False) -> Execution:
    validate_controller(controller)
    if type(max_steps) is not int or max_steps < 0:
        raise InvalidProgram("max_steps must be a nonnegative integer")
    streams: dict[str, list[int]] = {}
    for port, values in inputs.items():
        port_name(port)
        if not isinstance(values, list):
            raise InvalidProgram("Each input port supplies a list of literal bits")
        streams[port] = [bit(value) for value in values]
    positions = {port: 0 for port in streams}
    tape = list(controller["tape"])
    head, state = controller["head"], controller["entry"]
    steps = 0
    outputs: dict[str, list[int]] = {}
    events: list[dict[str, Any]] = []
    trace: list[dict[str, Any]] = []
    status = "step_limit"
    while steps < max_steps:
        instruction = controller["code"][state]
        op = instruction["op"]
        before_state, before_head = state, head
        branch = "*"
        if op == "branch_input":
            port = instruction["port"]
            position = positions.get(port, 0)
            if position >= len(streams.get(port, [])):
                status = "blocked_input"
                break
            value = streams[port][position]
            positions[port] = position + 1
            branch = str(value)
            state = instruction["one" if value else "zero"]
            events.append({"kind": "input", "port": port, "bit": value,
                           "transition": steps + 1, "state": before_state})
        elif op == "branch_tape":
            branch = str(tape[head])
            state = instruction["one" if tape[head] else "zero"]
        elif op == "write":
            tape[head] = instruction["bit"]
            state = instruction["next"]
        elif op == "move":
            target = head + (1 if instruction["direction"] == "R" else -1)
            if not 0 <= target < len(tape):
                status = "tape_boundary_fault"
                break
            head, state = target, instruction["next"]
        elif op in ("emit_head", "emit_const"):
            port = instruction["port"]
            value = tape[head] if op == "emit_head" else instruction["bit"]
            outputs.setdefault(port, []).append(value)
            events.append({"kind": "output", "port": port, "bit": value,
                           "transition": steps + 1, "state": before_state,
                           "tape": list(tape), "head": head})
            state = instruction["next"]
        elif op == "halt":
            status = "halted"
        else:
            raise AssertionError(op)
        steps += 1
        if keep_trace:
            trace.append({"step": steps, "state": before_state, "head": before_head,
                          "op": op, "branch": branch, "next": state,
                          "next_head": head, "tape": list(tape)})
        if status == "halted":
            break
    return Execution(status, steps, positions, outputs, tape, head, state, events, trace)


def instruction_label(instruction: dict[str, Any]) -> str:
    op = instruction["op"]
    if op == "halt":
        return "HALT"
    if op == "write":
        return f"W{instruction['bit']}"
    if op == "move":
        return instruction["direction"]
    if op == "branch_tape":
        return "?T"
    if op == "branch_input":
        return f"?P={instruction['port']}"
    if op == "emit_head":
        return f"!P={instruction['port']}:T"
    return f"!P={instruction['port']}:{instruction['bit']}"


RULES = [
    "The blue disk marks the current state; the blue diamond marks the tape head.",
    "Each state rail is an inset square. These shapes differ from text characters.",
    "W0/W1 write at tape head; L/R move tape head by one bit cell.",
    "?T branches on tape bit; ?P=name reads one bit from the named port.",
    "!P=name:T emits the head bit; !P=name:0/1 emits the stated literal bit.",
    "Execute the action. Remember branch 0/1, or * for a nonbranch action.",
    "Return to the disk; erase it, leaving its square. Scan right to the double bar.",
    "Move one cell right to a branch slot. Inspect; repeat three moves if no match.",
    "B matches either 0 or 1. On the matching slot, move one cell right.",
    "Follow its vertical v/^ arrows until <, then scan left to the inset square.",
    "Place the state disk there. Numeric labels are optional; no comparison is used.",
    "Locate markers by returning to the frame and a serpentine full scan.",
    "Missing input waits. Crossing the allocated tape boundary is a fault.",
    "HALT ends the session. All writes, moves, I/O and scans are charged.",
]


def worksheet_model(controller: dict[str, Any]) -> dict[str, Any]:
    validate_controller(controller)
    code = controller["code"]
    q = len(code)
    labels = [f"{row}: {instruction_label(instruction)}" for row, instruction in enumerate(code)]
    label_width = max(max(map(len, labels)), 8)
    matrix_x = label_width + 5
    tape_y = 3 * q + 3
    legend = RULES + controller["legend"]
    width = max(matrix_x + 3 * q + 2, 2 * len(controller["tape"]) + 8,
                max(map(len, legend), default=0) + 4)
    height = tape_y + 5 + len(legend)
    cells: dict[tuple[int, int], str] = {}
    for row, instruction in enumerate(code):
        y = 3 * row + 1
        cells[(1, y)] = "@STATE" if row == controller["entry"] else "@RAIL"
        cells[(matrix_x - 1, y)] = "@GATE"
        text = labels[row]
        for offset, char in enumerate(text):
            cells[(3 + offset, y)] = char
        destinations: dict[int, set[str]] = {}
        if "next" in instruction:
            destinations.setdefault(instruction["next"], set()).add("*")
        if "zero" in instruction:
            destinations.setdefault(instruction["zero"], set()).add("0")
            destinations.setdefault(instruction["one"], set()).add("1")
        for target, tags in destinations.items():
            cells[(matrix_x + 3 * target, y)] = "B" if tags == {"0", "1"} else next(iter(tags))
    for column in range(q):
        x = matrix_x + 3 * column + 1
        diagonal_y = 3 * column + 1
        for y in range(3 * q):
            cells[(x, y)] = "v" if y < diagonal_y else "^" if y > diagonal_y else "<"
    for index, value in enumerate(controller["tape"]):
        x = 3 + 2 * index
        cells[(x, tape_y)] = str(value)
        cells[(x, tape_y + 1)] = "@HEAD" if index == controller["head"] else "."
    for index, char in enumerate("TAPE"):
        cells[(3 + index, tape_y - 1)] = char
    for row, line in enumerate(legend):
        for column, char in enumerate(line):
            cells[(2 + column, tape_y + 4 + row)] = char
    if any(not (0 <= x < width and 0 <= y < height) for x, y in cells):
        raise AssertionError("A glyph lies outside the computed rectangle")
    return {"states": q, "matrix_x": matrix_x, "tape_y": tape_y,
            "width": width, "height": height, "cells": cells,
            "glyph_cells": width * height, "nonblank_glyphs": len(cells),
            "tape_cells": len(controller["tape"]), "legend": legend}


def trace_route(controller: dict[str, Any], model: dict[str, Any], state: int,
                branch: str) -> tuple[int, int]:
    """Execute exactly the printed branch/column/diagonal reading rule.

    The return count charges literal glyph inspections and adjacent moves,
    not a free direct-index successor lookup.
    """
    cells = model["cells"]
    x, y = 1, 3 * state + 1
    actions = 0
    while cells.get((x, y), " ") != "@GATE":
        actions += 1
        x += 1
        actions += 1
        if x >= model["width"]:
            raise InvalidProgram("No printed start-slots delimiter")
    actions += 1
    x += 1
    actions += 1
    while True:
        tag = cells.get((x, y), " ")
        actions += 1
        if tag == branch or (tag == "B" and branch in ("0", "1")):
            break
        for _ in range(3):
            x += 1
            actions += 1
        if x >= model["width"]:
            raise InvalidProgram("No printed route for this branch")
    x += 1
    actions += 1
    while True:
        arrow = cells[(x, y)]
        actions += 1
        if arrow == "<":
            break
        if arrow not in ("v", "^"):
            raise AssertionError("Broken vertical arrow route")
        y += 1 if arrow == "v" else -1
        actions += 1
    while cells.get((x, y), " ") not in ("@RAIL", "@STATE"):
        actions += 1
        x -= 1
        actions += 1
        if x < 0:
            raise InvalidProgram("No printed state-rail square")
    actions += 1
    if cells[(x, y)] not in ("@RAIL", "@STATE") or y % 3 != 1:
        raise AssertionError("Route did not end at a state rail")
    return (y - 1) // 3, actions


def verify_routes(controller: dict[str, Any]) -> dict[str, int]:
    model = worksheet_model(controller)
    checked, maximum = 0, 0
    for state, instruction in enumerate(controller["code"]):
        branches = []
        if "next" in instruction:
            branches.append(("*", instruction["next"]))
        if "zero" in instruction:
            branches.extend([("0", instruction["zero"]), ("1", instruction["one"])])
        for branch, expected in branches:
            actual, actions = trace_route(controller, model, state, branch)
            if actual != expected:
                raise AssertionError((state, branch, actual, expected))
            if actions > 4 * model["glyph_cells"]:
                raise AssertionError("Route exceeds its proved conservative bound")
            checked += 1
            maximum = max(maximum, actions)
    return {"routes_checked": checked, "maximum_route_primitive_actions": maximum}


def run_worksheet(controller: dict[str, Any], inputs: dict[str, list[int]],
                  max_steps: int = 1_000_000) -> dict[str, Any]:
    """Replay the printed glyph instructions, not the controller successor table.

    Parsed native port names designate the already specified one-bit interfaces.
    The modeled glyph count charges scans, text reads, routes and writes. Host
    dictionaries/index arithmetic are replay machinery, not reader primitives.
    """
    model = worksheet_model(controller)
    cells = dict(model["cells"])
    width, height = model["width"], model["height"]
    n_cells = model["glyph_cells"]
    streams = {port_name(name): [bit(x) for x in values] for name, values in inputs.items()}
    positions = {name: 0 for name in streams}
    outputs: dict[str, list[int]] = {}
    glyph_actions = 0
    maximum_transition = 0
    transitions = 0
    status = "step_limit"

    def locate(token: str) -> tuple[int, int]:
        nonlocal glyph_actions
        glyph_actions += 2 * (width + height)
        for y in range(height):
            columns = range(width) if y % 2 == 0 else range(width - 1, -1, -1)
            for x in columns:
                glyph_actions += 2
                if cells.get((x, y), " ") == token:
                    return x, y
        raise InvalidProgram(f"Printed marker {token} is missing")

    def head() -> tuple[int, int, str]:
        nonlocal glyph_actions
        x, y = locate("@HEAD")
        glyph_actions += 2
        value = cells.get((x, y - 1), " ")
        if value not in ("0", "1"):
            raise InvalidProgram("Tape head does not point to a literal bit")
        return x, y, value

    def route(x: int, y: int, branch: str) -> tuple[int, int]:
        nonlocal glyph_actions
        cells[(x, y)] = "@RAIL"
        glyph_actions += 1
        while cells.get((x, y), " ") != "@GATE":
            glyph_actions += 2
            x += 1
            if x >= width:
                raise InvalidProgram("Missing printed delimiter")
        glyph_actions += 2
        x += 1
        while True:
            glyph_actions += 1
            tag = cells.get((x, y), " ")
            if tag == branch or (tag == "B" and branch in ("0", "1")):
                break
            x += 3
            glyph_actions += 3
            if x >= width:
                raise InvalidProgram("No matching printed branch slot")
        x += 1
        glyph_actions += 1
        while True:
            glyph_actions += 1
            arrow = cells.get((x, y), " ")
            if arrow == "<":
                break
            if arrow not in ("^", "v"):
                raise InvalidProgram("Broken printed vertical route")
            y += -1 if arrow == "^" else 1
            glyph_actions += 1
        while cells.get((x, y), " ") not in ("@RAIL", "@STATE"):
            glyph_actions += 2
            x -= 1
            if x < 0:
                raise InvalidProgram("Missing printed state-rail square")
        glyph_actions += 2
        cells[(x, y)] = "@STATE"
        return x, y

    while transitions < max_steps:
        before = glyph_actions
        sx, sy = locate("@STATE")
        label_chars: list[str] = []
        x = sx + 1
        glyph_actions += 1
        while cells.get((x, sy), " ") != "@GATE":
            glyph_actions += 2
            label_chars.append(cells.get((x, sy), " "))
            x += 1
            if x >= width:
                raise InvalidProgram("Missing printed action delimiter")
        glyph_actions += 1
        label = "".join(label_chars).strip()
        if ": " not in label:
            raise InvalidProgram("Malformed literal action label")
        action = label.split(": ", 1)[1].strip()
        glyph_actions += 16
        branch = "*"
        if action == "HALT":
            status = "halted"
        elif action in ("W0", "W1"):
            hx, hy, _ = head()
            cells[(hx, hy - 1)] = action[1]
            glyph_actions += 1
        elif action in ("L", "R"):
            hx, hy, _ = head()
            target_x = hx - 2 if action == "L" else hx + 2
            if cells.get((target_x, hy), " ") != ".":
                status = "tape_boundary_fault"
                break
            cells[(hx, hy)] = "."
            cells[(target_x, hy)] = "@HEAD"
            glyph_actions += 4
        elif action == "?T":
            _, _, branch = head()
        elif action.startswith("?P="):
            port = action[3:]
            position = positions.get(port, 0)
            if position >= len(streams.get(port, [])):
                status = "blocked_input"
                break
            branch = str(streams[port][position])
            positions[port] = position + 1
        elif action.startswith("!P="):
            port, value = action[3:].rsplit(":", 1)
            if value == "T":
                _, _, value = head()
            if value not in ("0", "1"):
                raise InvalidProgram("Printed output is not a literal bit")
            outputs.setdefault(port, []).append(int(value))
        else:
            raise InvalidProgram(f"Unknown printed action {action!r}")
        if status != "halted":
            sx, sy = locate("@STATE")
            route(sx, sy, branch)
        transitions += 1
        charge = glyph_actions - before
        if charge > 32 * n_cells:
            raise AssertionError(("Worksheet transition bound exceeded", charge, 32*n_cells))
        maximum_transition = max(maximum_transition, charge)
        if status == "halted":
            break
    tape = [int(cells[(3 + 2*i, model["tape_y"])]) for i in range(model["tape_cells"])]
    return {"status": status, "transitions": transitions, "input_bits": positions,
            "outputs": outputs, "tape": tape, "modeled_glyph_actions": glyph_actions,
            "maximum_modeled_transition_actions": maximum_transition,
            "sufficient_actions_per_transition": 32*n_cells}


def render_svg(controller: dict[str, Any], output: Path, pitch: int = 18) -> dict[str, Any]:
    if type(pitch) is not int or pitch < 12:
        raise InvalidProgram("pitch must be an integer at least 12")
    model = worksheet_model(controller)
    width, height = model["width"], model["height"]
    pixels_w, pixels_h = width * pitch, height * pitch
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{pixels_w}" height="{pixels_h}" viewBox="0 0 {pixels_w} {pixels_h}">',
              '<rect width="100%" height="100%" fill="white"/>',
              '<g stroke="#e1e6ec" stroke-width="0.5">']
    for x in range(width + 1):
        pieces.append(f'<path d="M{x*pitch},0 V{pixels_h}"/>')
    for y in range(height + 1):
        pieces.append(f'<path d="M0,{y*pitch} H{pixels_w}"/>')
    pieces.append('</g>')
    pieces.append(f'<rect x="0.5" y="0.5" width="{pixels_w-1}" height="{pixels_h-1}" fill="none" stroke="#203040"/>')
    pieces.append(f'<g font-family="monospace" font-size="{pitch-3}" text-anchor="middle">')
    for (x, y), char in sorted(model["cells"].items(), key=lambda item: (item[0][1], item[0][0])):
        if char in ("@STATE", "@RAIL"):
            pieces.append(f'<rect x="{(x+0.13)*pitch}" y="{(y+0.13)*pitch}" width="{0.74*pitch}" height="{0.74*pitch}" fill="white" stroke="#172635" stroke-width="1.5"/>')
            if char == "@STATE":
                pieces.append(f'<circle cx="{(x+0.5)*pitch}" cy="{(y+0.5)*pitch}" r="{0.27*pitch}" fill="#005e91"/>')
            continue
        if char == "@GATE":
            for offset in (0.3, 0.7):
                pieces.append(f'<path d="M{(x+offset)*pitch},{(y+0.15)*pitch} V{(y+0.85)*pitch}" stroke="#166448" stroke-width="2.5"/>')
            continue
        if char == "@HEAD":
            cx, cy, radius = (x+0.5)*pitch, (y+0.5)*pitch, 0.4*pitch
            pieces.append(f'<path d="M{cx},{cy-radius} L{cx+radius},{cy} L{cx},{cy+radius} L{cx-radius},{cy} Z" fill="#005e91"/>')
            continue
        color = "#172635"
        if x >= model["matrix_x"] and y < 3 * model["states"]:
            color = "#a0a8af" if (x - model["matrix_x"]) % 3 == 1 else "#a11a36"
        pieces.append(f'<text x="{(x+0.5)*pitch}" y="{(y+0.79)*pitch}" fill="{color}">{html.escape(char)}</text>')
    pieces.extend(['</g>', '</svg>'])
    output.write_text("\n".join(pieces), encoding="utf-8")
    return {key: model[key] for key in ("states", "width", "height", "glyph_cells", "nonblank_glyphs", "tape_cells")} | {
        "pitch": pitch, "pixel_width": pixels_w, "pixel_height": pixels_h,
        "svg_sha256": hashlib.sha256(output.read_bytes()).hexdigest(), **verify_routes(controller)}


def seq(*items: dict[str, Any]) -> dict[str, Any]:
    return {"op": "seq", "items": list(items)}


def moves(direction: str, count: int) -> dict[str, Any]:
    return seq(*({"op": "move", "direction": direction} for _ in range(count)))


def write(value: int) -> dict[str, Any]:
    return {"op": "write", "bit": value}


def choose_tape(zero: dict[str, Any], one: dict[str, Any]) -> dict[str, Any]:
    return {"op": "if", "test": {"kind": "tape"}, "zero": zero, "one": one}


def copy_right_two() -> dict[str, Any]:
    return choose_tape(*(seq(moves("R", 2), write(value), moves("L", 2)) for value in (0, 1)))


def recurrence_program() -> dict[str, Any]:
    initialization = {"op": "if", "test": {"kind": "input", "port": "source"},
                      "zero": seq(write(0), moves("R", 1), write(1), moves("L", 1)),
                      "one": seq(write(1), moves("R", 1), write(0), moves("L", 1))}
    update = choose_tape(*(
        seq(moves("R", 1), choose_tape(*(
            seq(write(x ^ y), moves("L", 1), write(y)) for y in (0, 1))))
        for x in (0, 1)))
    projection = {"op": "if", "test": {"kind": "input", "port": "query"},
                  "zero": {"op": "emit", "port": "answer", "value": "head"},
                  "one": seq(moves("R", 1), {"op": "emit", "port": "answer", "value": "head"}, moves("L", 1))}
    query_body = seq(copy_right_two(), moves("R", 1), copy_right_two(), moves("L", 1),
                     moves("R", 2),
                     {"op": "while", "test": {"kind": "input", "port": "query"}, "body": update},
                     projection, moves("L", 2))
    program = seq(initialization,
                  {"op": "while", "test": {"kind": "input", "port": "query"}, "body": query_body})
    return {"format": "native-bit-program-v1", "tape": [0, 0, 0, 0], "head": 0,
            "program": program,
            "legend": [
                "Native source: receive one bit a once. Retain x0=a and x1=1-a.",
                "Native law: for every n>=0, x[n+2]=x[n] XOR x[n+1].",
                "Query record: 1, then n copies of 1, then 0, then selector j (0/1).",
                "Reply: x[n+j] for that SAME retained infinite trajectory. Stop record: 0.",
                "Tape cells 0,1 retain x0,x1; cells 2,3 are the current recurrence pair.",
                "No new source bit is read on later questions. All four tape cells are literal bits.",
                "Native transitions: 7 + sum(22 + 7*n + 2*j) for a finite completed session.",
            ]}


def encode_queries(queries: list[tuple[int, int]], stop: bool = True) -> list[int]:
    result: list[int] = []
    for n, selector in queries:
        if type(n) is not int or n < 0:
            raise InvalidProgram("n must be a nonnegative integer")
        bit(selector)
        result.extend([1] + [1] * n + [0, selector])
    if stop:
        result.append(0)
    return result


def native_value(a: int, n: int) -> int:
    x, y = a, 1 - a
    for _ in range(n):
        x, y = y, x ^ y
    return x


def audit_demo() -> dict[str, Any]:
    specification = recurrence_program()
    controller = compile_program(specification)
    route_results = verify_routes(controller)
    sessions, replies, maximum_t = 0, 0, 0
    for a in (0, 1):
        cases = [[(n, selector)] for n in range(65) for selector in (0, 1)]
        cases.append([(n, selector) for n in range(40, -1, -1) for selector in (1, 0)])
        cases.append([(0, 0), (1000, 1), (1, 0), (1000, 0), (0, 1)])
        cases.append([])
        for queries in cases:
            execution = run(controller, {"source": [a], "query": encode_queries(queries)})
            if execution.status != "halted":
                raise AssertionError(execution.status)
            expected = [native_value(a, n + selector) for n, selector in queries]
            if execution.outputs.get("answer", []) != expected:
                raise AssertionError((a, queries, expected, execution.outputs))
            bound = 7 + sum(22 + 7 * n + 2 * selector for n, selector in queries)
            if execution.transitions != bound:
                raise AssertionError((execution.transitions, bound))
            if execution.input_bits["source"] != 1 or execution.tape[:2] != [a, 1-a]:
                raise AssertionError("The selected source witness was not retained")
            for event in execution.events:
                if event["kind"] == "output" and event["tape"][:2] != [a, 1-a]:
                    raise AssertionError("A later reading changed the retained witness")
            sessions += 1
            replies += len(queries)
            maximum_t = max(maximum_t, execution.transitions)
    waiting = run(controller, {"source": [0], "query": []})
    if waiting.status != "blocked_input" or waiting.transitions != 5:
        raise AssertionError("Missing future input was fabricated")
    no_source = run(controller, {"source": [], "query": [0]})
    if no_source.status != "blocked_input" or no_source.transitions != 0:
        raise AssertionError("An unavailable source bit became an input")
    too_small = compile_program({"format": "native-bit-program-v1", "tape": [0], "head": 0,
                                 "program": moves("R", 1), "legend": []})
    if run(too_small, {}).status != "tape_boundary_fault":
        raise AssertionError("Unallocated tape was silently granted")
    merged = compile_program({"format": "native-bit-program-v1", "tape": [0], "head": 0,
                              "program": choose_tape(seq(), seq()), "legend": []})
    verify_routes(merged)
    graphic_inputs = {"source": [1], "query": encode_queries([(2, 1), (0, 0), (3, 0)])}
    graphical = run_worksheet(controller, graphic_inputs)
    scalar = run(controller, graphic_inputs)
    for key in ("status", "transitions", "input_bits", "outputs", "tape"):
        if graphical[key] != getattr(scalar, key):
            raise AssertionError(("Printed procedure differs from scalar program", key))
    hostile_ports = compile_program({"format": "native-bit-program-v1", "tape": [0], "head": 0,
        "program": {"op": "if", "test": {"kind": "input", "port": "T:R*B01"},
                    "zero": {"op": "emit", "port": "R:T", "value": 0},
                    "one": {"op": "emit", "port": "R:T", "value": 1}}, "legend": []})
    hostile_run = run_worksheet(hostile_ports, {"T:R*B01": [1]})
    if hostile_run["outputs"] != {"R:T": [1]}:
        raise AssertionError("A port name was confused with a route/action glyph")
    model = worksheet_model(controller)
    return {"sessions_checked": sessions, "later_replies_checked": replies,
            "maximum_checked_native_transitions": maximum_t,
            "unavailable_input_and_boundary_checks": 3,
            "merged_branch_renderer_check": True,
            "printed_instruction_replay": graphical,
            "adversarial_native_port_names_check": True,
            "native_cost_formula": "7 + sum(22 + 7*n + 2*j)",
            "source_bits_consumed_per_session": 1,
            "fixed_literal_tape_bits": 4,
            "states": len(controller["code"]),
            "width_glyph_cells": model["width"], "height_glyph_cells": model["height"],
            "surface_glyph_cells": model["glyph_cells"],
            "graphical_primitive_bound": "32*N*(t+1), plus teaching, native I/O and external bit effects",
            **route_results}


def read_json(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    demo = sub.add_parser("demo")
    demo.add_argument("--output-dir", type=Path, required=True)
    compile_command = sub.add_parser("compile")
    compile_command.add_argument("program")
    compile_command.add_argument("controller", type=Path)
    render = sub.add_parser("render")
    render.add_argument("controller")
    render.add_argument("worksheet", type=Path)
    render.add_argument("--pitch", type=int, default=18)
    run_command = sub.add_parser("run")
    run_command.add_argument("controller")
    run_command.add_argument("inputs")
    run_command.add_argument("--max-steps", type=int, default=1_000_000)
    run_command.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    if args.command == "check":
        print(json.dumps(audit_demo(), indent=2, sort_keys=True))
    elif args.command == "demo":
        args.output_dir.mkdir(parents=True, exist_ok=True)
        specification = recurrence_program()
        controller = compile_program(specification)
        write_json(args.output_dir / "recurrence-native-program.json", specification)
        write_json(args.output_dir / "recurrence-bit-controller.json", controller)
        results = audit_demo()
        results["renderer"] = render_svg(controller, args.output_dir / "recurrence-worksheet.svg")
        queries = [(7, 0), (2, 1), (0, 0), (12, 1)]
        inputs = {"source": [1], "query": encode_queries(queries)}
        write_json(args.output_dir / "recurrence-example-inputs.json", inputs)
        execution = run(controller, inputs, keep_trace=True)
        write_json(args.output_dir / "recurrence-example-trace.json", execution.as_dict())
        results["example_queries"] = queries
        results["example_replies"] = execution.outputs
        results["example_transitions"] = execution.transitions
        results["compiler_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        write_json(args.output_dir / "recurrence-verification.json", results)
        print(json.dumps(results, indent=2, sort_keys=True))
    elif args.command == "compile":
        controller = compile_program(read_json(args.program))
        write_json(args.controller, controller)
        print(json.dumps({"states": len(controller["code"]), **verify_routes(controller)}))
    elif args.command == "render":
        print(json.dumps(render_svg(read_json(args.controller), args.worksheet, args.pitch), indent=2))
    elif args.command == "run":
        print(json.dumps(run(read_json(args.controller), read_json(args.inputs), args.max_steps,
                             args.trace).as_dict(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
