"""Transfer a bijection exchange proof to two grids and check every possible mixture."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

ENGINE = Path(__file__).resolve().parents[2] / "tools" / "engines" / "proof_transfer" / "exchange.py"
DIGITS = "1234"
FIRST = "1234341221434321"
SECOND = "1324241331424231"
PINS = {"r1c2=2": 1, "r2c1=2": 1}


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def call(*args):
    subprocess.run([sys.executable, str(ENGINE), *map(str, args)], check=True)


def fact_id(cell, digit):
    row, col = divmod(cell, 4)
    return f"r{row + 1}c{col + 1}={digit}"


def unit_law(name, fact_ids):
    return {"id": name, "formula": {"eq": [{"add": [{"fact": f} for f in fact_ids]}, 1]}}


def donor():
    labels = "ABCD"
    facts = [{"id": f"f{x}{y}", "relation": "maps", "args": [x, y]} for x in labels for y in labels]
    spec = {
        "version": "fact-exchange/1", "sorts": {"label": list(labels)},
        "relations": {"maps": {"sorts": ["label", "label"], "function": True}}, "facts": facts,
        "laws": [unit_law("onto-" + y, [f"f{x}{y}" for x in labels]) for y in labels],
    }
    for side, images in [("u", "ABCD"), ("v", "BADC")]:
        spec[side] = {f"f{x}{y}": int(images[i] == y) for i, x in enumerate(labels) for y in labels}
    return spec


def grid_source(with_boxes):
    units = [[4 * r + c for c in range(4)] for r in range(4)]
    units.extend([[4 * r + c for r in range(4)] for c in range(4)])
    if with_boxes:
        units.extend([[4 * (r + dr) + c + dc for dr, dc in product(range(2), repeat=2)]
                      for r, c in product((0, 2), repeat=2)])
    facts = [{"id": fact_id(i, d), "relation": "entry",
              "args": [str(i // 4 + 1), str(i % 4 + 1), d]} for i in range(16) for d in DIGITS]
    spec = {
        "version": "fact-exchange/1", "sorts": {k: list(DIGITS) for k in ("row", "col", "digit")},
        "relations": {"entry": {"sorts": ["row", "col", "digit"], "function": True}}, "facts": facts,
        "laws": [unit_law(f"unit{j + 1}-digit{d}", [fact_id(i, d) for i in cells])
                 for j, cells in enumerate(units) for d in DIGITS],
    }
    for side, board in [("u", FIRST), ("v", SECOND)]:
        spec[side] = {fact_id(i, d): int(value == d) for i, value in enumerate(board) for d in DIGITS}
    return spec


def direct_boards(with_boxes):
    legal = set()
    for board in product(*(sorted({a, b}) for a, b in zip(FIRST, SECOND))):
        rows = [board[i:i+4] for i in range(0, 16, 4)]
        lines = rows + list(zip(*rows))
        if with_boxes:
            for r, c in product((0, 2), repeat=2):
                lines.append(rows[r][c:c+2] + rows[r+1][c:c+2])
        if all(set(line) == set(DIGITS) for line in lines):
            legal.add("".join(board))
    return legal


def read_board(values):
    board = []
    for cell in range(16):
        digit, = (d for d in DIGITS if values[fact_id(cell, d)])
        board.append(digit)
    return "".join(board)


def run(out):
    out.mkdir(parents=True)
    lesson = out / "lesson.json"
    write(out / "bijections.json", donor())
    call("produce", out / "bijections.json", out / "bijection-certificate.json")
    call("lesson", out / "bijections.json", out / "bijection-certificate.json", lesson)
    write(out / "pins.json", PINS)

    for name, with_boxes in [("latin", False), ("sudoku", True)]:
        spec = grid_source(with_boxes)
        source, certificate = out / (name + ".json"), out / (name + "-certificate.json")
        reading = out / (name + "-reading.json")
        write(source, spec)
        call("produce", source, certificate, "--lesson", lesson, "--html", out / (name + ".html"))
        call("check", source, certificate)
        call("read-pins", source, certificate, out / "pins.json", reading)
        call("check-reading", source, certificate, out / "pins.json", reading)
        cert = json.loads(certificate.read_text())
        if not cert["independent"]:
            raise ValueError("region choices were not certified independent")

        from_marks = set()
        for choices in product((False, True), repeat=len(cert["blocks"])):
            values = spec["u"].copy()
            for switch, region in zip(choices, cert["blocks"]):
                if switch:
                    values.update((f, spec["v"][f]) for f in region)
            from_marks.add(read_board(values))
        expected = direct_boards(with_boxes)
        if from_marks != expected:
            raise ValueError("generated regions and direct board enumeration disagree")
        outcome = json.loads(reading.read_text())
        pinned = {b for b in expected if b[1] == "2" and b[4] == "2"}
        if pinned:
            if outcome["status"] != "sat" or read_board(outcome["native_facts"]) not in pinned:
                raise ValueError("incorrect completion for the two entries")
        elif outcome["status"] != "unsat":
            raise ValueError("the marked reading missed the conflicting entries")
        print(f"{name}: independent regions = {len(cert['blocks'])}, legal boards = {len(expected)}, "
              f"boards satisfying both entries = {len(pinned)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    run(parser.parse_args().new_directory.resolve())
