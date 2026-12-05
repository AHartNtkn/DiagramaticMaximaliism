"""Exercise the delivered board on independently specified affine-map compositions."""
import argparse
import importlib.util
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("board", root / "release/diagram-a.py")
board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(board)
names = [f"{letter}{i}" for letter in "ab" for i in range(4)]


def compose(left, right, changed):
    # a_i(x) = x+i; b_i(x) = -x+i. The control adds offsets irrespective of sign.
    letter = "a" if left[0] == right[0] else "b"
    sign = 1 if changed or left[0] == "a" else -1
    return letter + str((int(left[1]) + sign * int(right[1])) % 4)


def exercise(changed, output):
    label = "direct-product" if changed else "affine"
    state = dict(source=label, schema={"operations": {"compose": {"arity": 2}}, "elements": names},
                 order=names, records=[], cards=[], traces=[], notes=[], charged_requests=0)
    state["panels"] = [board.panel(state, f"compose:{side}:{anchor}")
                       for anchor in ("b0", "a1") for side in (0, 1)]
    for panel in state["panels"]:
        for query in board.panel_requests(state, panel):
            result = compose(*query["args"], changed)
            board.add_records(state, [dict(**query, value=result, source=label)])
    state["charged_requests"] = len(state["records"])
    drawing = board.render(state)
    ElementTree.fromstring(drawing)
    if output is not None:
        output.mkdir(parents=True, exist_ok=True)
        (output / (label + ".svg")).write_text(drawing)
    observations = board.cache(state)

    def read(left, right):
        return observations[board.key("compose", [left, right])]["value"]

    fixed = {x for x in names if all(read(x, a) == read(a, x) for a in ("b0", "a1"))}
    central = {x for x in names if all(compose(x,y,changed) == compose(y,x,changed) for y in names)}
    assert fixed == central == (set(names) if changed else {"a0","a2"})
    assert read("b0","a1") == ("b1" if changed else "b3")
    assert read("a1","b0") == "b1"
    print(label, len(observations), "literal cells; common agreements:", ", ".join(sorted(fixed)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="Write both SVG boards to this directory")
    args = parser.parse_args()
    for control in (False, True):
        exercise(control, args.output)
