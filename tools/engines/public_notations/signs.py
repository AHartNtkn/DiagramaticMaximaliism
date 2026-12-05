"""Signed integer strips on an observable monochrome grid."""
from __future__ import annotations

from pathlib import Path



def load_pbm(path):
    lines = Path(path).read_text(encoding="ascii").splitlines()
    words = " ".join(line.split("#", 1)[0] for line in lines).split()
    if len(words) < 3 or words[0] != "P1":
        raise ValueError("expected a P1 binary grid")
    width, height = map(int, words[1:3])
    if width <= 0 or height <= 0:
        raise ValueError("positive page dimensions required")
    if len(words[3:]) != width * height or any(x not in ("0", "1") for x in words[3:]):
        raise ValueError("wrong number of binary cells")
    cells = list(map(int, words[3:]))
    return [cells[y * width:(y + 1) * width] for y in range(height)]


def save_pbm(path, grid):
    if not grid or not grid[0] or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("nonempty rectangular grid required")
    if any(bit not in (0, 1) for row in grid for bit in row):
        raise ValueError("binary cells required")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("P1\n{} {}\n{}\n".format(len(grid[0]), len(grid),
                    "\n".join(" ".join(map(str, row)) for row in grid)), encoding="ascii")


def make_grid(values, coefficients, magnitude_bits=4, gaps=None, mode="sub"):
    values, coefficients = list(values), list(coefficients)
    if not values or len(values) != len(coefficients) or magnitude_bits < 1:
        raise ValueError("matching nonempty operand and coefficient lists required")
    if mode not in ("sub", "add") or coefficients[0] != 1:
        raise ValueError("invalid subject or first coefficient")
    if any(c not in (-1, 1) for c in coefficients):
        raise ValueError("coefficients must be -1 or +1")
    if mode == "sub" and len(values) > 1 and coefficients[1] != -1:
        raise ValueError("a subtraction strip has second coefficient -1")
    if mode == "add" and any(c != 1 for c in coefficients):
        raise ValueError("addition has positive coefficients")
    if any(type(v) is not int or abs(v) >= (1 << magnitude_bits) for v in values):
        raise ValueError("integer operand exceeds the declared magnitude capacity")
    gaps = [0] * (len(values) + 1) if gaps is None else list(gaps)
    if len(gaps) != len(values) + 1 or any(type(g) is not int or g < 0 for g in gaps):
        raise ValueError("give one nonnegative gap before, between and after operands")
    width = len(values) + sum(gaps)
    grid = [[0] * width for _ in range(magnitude_bits + 3)]
    x = gaps[0]
    for i, (v, coefficient) in enumerate(zip(values, coefficients)):
        grid[0][x] = 1
        grid[1][x] = int(coefficient == -1) if mode == "sub" and i >= 2 else 0
        grid[2][x] = int(v < 0)
        for bit in range(magnitude_bits):
            grid[3 + bit][x] = (abs(v) >> bit) & 1
        x += 1 + gaps[i + 1]
    return grid


def decode_grid(grid, mode="sub"):
    if mode not in ("sub", "add") or len(grid) < 4:
        raise ValueError("unknown subject or insufficient rows")
    if not grid[0] or any(len(r) != len(grid[0]) for r in grid):
        raise ValueError("nonempty rectangular grid required")
    if any(b not in (0, 1) for r in grid for b in r):
        raise ValueError("nonbinary grid")
    columns = [x for x in range(len(grid[0])) if grid[0][x]]
    if not columns:
        raise ValueError("no operands")
    for x in range(len(grid[0])):
        if not grid[0][x] and any(row[x] for row in grid):
            raise ValueError("marks in an unoccupied column")
    values, coefficients = [], []
    for i, x in enumerate(columns):
        if (mode == "add" or i < 2) and grid[1][x]:
            raise ValueError("marked reserved coefficient cell")
        magnitude = sum(grid[y][x] << (y - 3) for y in range(3, len(grid)))
        if grid[2][x] and magnitude == 0:
            raise ValueError("negative zero is not a legal operand")
        values.append(-magnitude if grid[2][x] else magnitude)
        coefficient = 1 if mode == "add" or i == 0 else (-1 if i == 1 else 1 - 2 * grid[1][x])
        coefficients.append(coefficient)
    return {"values": values, "coefficients": coefficients,
            "columns": columns, "magnitude_bits": len(grid) - 3,
            "scan_cells": len(grid) * len(grid[0])}


def leaf(index, value):
    return {"leaf": index, "value": value}


def native_program(tree):
    """A flat postfix encoding of a native tree, with no interpreter depth limit."""
    if isinstance(tree, list):
        return tree
    program, pending = [], [(tree, False)]
    while pending:
        node, visited = pending.pop()
        if "leaf" in node:
            program.append(["leaf", node["leaf"], node["value"]])
        elif visited:
            program.append([node["op"]])
        else:
            pending.extend(((node, True), (node["right"], False), (node["left"], False)))
    return program


def native_eval(tree):
    values = []
    for instruction in native_program(tree):
        if len(instruction) == 3 and instruction[0] == "leaf":
            values.append(instruction[2])
        elif len(instruction) == 1 and instruction[0] in ("sub", "add") and len(values) >= 2:
            b, a = values.pop(), values.pop()
            values.append(a - b if instruction[0] == "sub" else a + b)
        else:
            raise ValueError("invalid native construction instruction")
    if len(values) != 1:
        raise ValueError("native construction must produce one value")
    return values[0]


def native_leaves(tree):
    return [(instruction[1], instruction[2]) for instruction in native_program(tree)
            if instruction[0] == "leaf"]


def native_coefficients(tree):
    """Check native meaning by traversing right edges, independently of block synthesis."""
    tree = native_tree_from_program(tree) if isinstance(tree, list) else tree
    coefficients, pending = [], [(tree, 1)]
    while pending:
        node, coefficient = pending.pop()
        if "leaf" in node:
            coefficients.append(coefficient)
        elif node["op"] in ("sub", "add"):
            right_sign = -coefficient if node["op"] == "sub" else coefficient
            pending.extend(((node["right"], right_sign), (node["left"], coefficient)))
        else:
            raise ValueError("unknown native operation")
    return coefficients


def check_native_witness(values, coefficients, witness, mode="sub"):
    """Check the full future-use invariant, not just the currently evaluated number."""
    program = native_program(witness)
    if mode not in ("sub", "add"):
        return False
    if any(not (len(instruction) == 3 and instruction[0] == "leaf"
                and type(instruction[1]) is int and type(instruction[2]) is int)
           and instruction != [mode] for instruction in program):
        return False
    return (native_leaves(witness) == list(enumerate(values))
            and native_coefficients(witness) == list(coefficients)
            and native_eval(witness) == sum(c * v for c, v in zip(coefficients, values)))


def native_replace(tree, index, value):
    program = [["leaf", instruction[1], value if instruction[1] == index else instruction[2]]
               if instruction[0] == "leaf" else list(instruction)
               for instruction in native_program(tree)]
    if isinstance(tree, list):
        return program
    return native_tree_from_program(program)


def native_tree_from_program(program):
    nodes = []
    for instruction in program:
        if len(instruction) == 3 and instruction[0] == "leaf":
            nodes.append(leaf(instruction[1], instruction[2]))
        elif len(instruction) == 1 and instruction[0] in ("sub", "add") and len(nodes) >= 2:
            right, left = nodes.pop(), nodes.pop()
            nodes.append({"op": instruction[0], "left": left, "right": right})
        else:
            raise ValueError("invalid native construction instruction")
    if len(nodes) != 1:
        raise ValueError("native construction must produce one tree")
    return nodes[0]


def native_text(tree):
    tree = native_tree_from_program(tree) if isinstance(tree, list) else tree
    pieces, pending = [], [tree]
    while pending:
        node = pending.pop()
        if isinstance(node, str):
            pieces.append(node)
        elif "leaf" in node:
            pieces.append(str(node["value"]))
        else:
            glyph = " - " if node["op"] == "sub" else " + "
            pending.extend((")", node["right"], glyph, node["left"], "("))
    return "".join(pieces)


def canonical_tree(values, coefficients, mode="sub"):
    # This constructs a lawful native witness; it does not recover chronology.
    nodes = [leaf(i, v) for i, v in enumerate(values)]
    if mode == "add":
        out = nodes[0]
        for node in nodes[1:]:
            out = {"op": "add", "left": out, "right": node}
        return out
    out, j = nodes[0], 1
    while j < len(nodes):
        if coefficients[j] != -1:
            raise ValueError("a block must start at a negative coefficient")
        block = nodes[j]
        j += 1
        while j < len(nodes) and coefficients[j] == 1:
            block = {"op": "sub", "left": block, "right": nodes[j]}
            j += 1
        out = {"op": "sub", "left": out, "right": block}
    return out


def read_page(path, mode="sub"):
    data = decode_grid(load_pbm(path), mode)
    tree = canonical_tree(data["values"], data["coefficients"], mode)
    answer = sum(c * v for c, v in zip(data["coefficients"], data["values"]))
    if not check_native_witness(data["values"], data["coefficients"], tree, mode):
        raise AssertionError("native witness failed the independent full-class check")
    return dict(data, value=answer, native_witness=native_program(tree), witness_text=native_text(tree),
                native_class_checked=True,
                annotation_bits=max(0, len(data["values"]) - 2) if mode == "sub" else 0)


def combine(left_path, right_path, output_path, mode="sub"):
    left, right = read_page(left_path, mode), read_page(right_path, mode)
    values = left["values"] + right["values"]
    sign = -1 if mode == "sub" else 1
    coefficients = left["coefficients"] + [sign * x for x in right["coefficients"]]
    bits = max(left["magnitude_bits"], right["magnitude_bits"])
    grid = make_grid(values, coefficients, bits, mode=mode)
    save_pbm(output_path, grid)
    return {"input_scan_cells": left["scan_cells"] + right["scan_cells"],
            "output_write_cells": len(grid) * len(grid[0]), "result": read_page(output_path, mode)}


def replace_page(input_path, index, value, output_path, mode="sub"):
    grid = load_pbm(input_path)
    data = decode_grid(grid, mode)
    if not 0 <= index < len(data["values"]):
        raise ValueError("leaf index is outside the ordered operand list")
    bits = max(data["magnitude_bits"], abs(value).bit_length(), 1)
    added_rows = bits - data["magnitude_bits"]
    # Page growth is public and charged; old columns and coefficients persist.
    grid.extend([[0] * len(grid[0]) for _ in range(added_rows)])
    x = data["columns"][index]
    grid[2][x] = int(value < 0)
    for bit in range(bits):
        grid[3 + bit][x] = (abs(value) >> bit) & 1
    save_pbm(output_path, grid)
    return {"input_scan_cells": data["scan_cells"],
            "operand_cell_writes": bits + 1,
            "added_magnitude_rows": added_rows,
            "expansion_cells": added_rows * len(grid[0]),
            "fresh_page_cells_if_copied": len(grid) * len(grid[0]),
            "result": read_page(output_path, mode)}
