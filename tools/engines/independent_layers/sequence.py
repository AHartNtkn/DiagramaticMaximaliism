from copy import deepcopy

from fanout import compile_convention, flip, change_relation
from scene import Replay


def queries(requests):
    return [(f"{index:02d}-{q['task']}", q["task"], q.get("pair"))
            for index, q in enumerate(requests)]


def run(spec):
    r, a, b = spec["relation"], spec["left"], spec["right"]
    c = compile_convention(r, spec.get("height", 1), spec.get("public_format", "auto"))
    replay = Replay()
    previous = replay.scene("scene-000", c, r, a, b,
                            operations=queries(spec["questions"]))
    for number, change in enumerate(spec.get("changes", []), 1):
        kind = change["kind"]
        name = f"scene-{number:03d}"
        args = {"previous": previous["name"], "operations": queries(change["queries"])}
        left, right = previous["left"], previous["right"]
        if kind == "replace":
            if change["side"] == "left":
                a = change["row"]
                args["right"] = right
            elif change["side"] == "right":
                b = change["row"]
                args.update({"left": left, "reused_side": "left"})
            else:
                raise ValueError("replacement side must be left or right")
        elif kind == "flip":
            side, member = change["side"], change["name"]
            if side not in ("left", "right"):
                raise ValueError("flip side must be left or right")
            layer, work = flip(c, previous[side], member)
            if side == "left":
                a = list(a)
                a[member - 1] ^= 1
                left = layer
            else:
                b = list(b)
                b[member - 1] ^= 1
                right = layer
                args["reused_side"] = "left"
            args.update({"left": left, "right": right,
                         "transition": {"kind": "bit_flip", "from": previous["name"],
                                        "side": side, "name": member, "work": work}})
        elif kind == "relation":
            x, y = change["pair"]
            c, left, right, work = change_relation(c, left, right, x, y, change["value"],
                                                  prefer=change.get("public_format"))
            r = deepcopy(r)
            r[x - 1][y - 1] = int(change["value"])
            # All left marks remain reusable. If the complete raw-right strip
            # was acquired, retain it instead and recompute its paid warm view.
            raw = previous["operations"][-1]["evidence_after"]["right"]
            complete = all(c["tree_cells"] + i in raw for i in range(c["n"]))
            args.update({"left": left, "right": right,
                         "reused_side": "right" if complete else "left",
                         "raw_reuse": complete,
                         "transition": {"kind": "relation_edit", "from": previous["name"],
                                        "pair": [x, y], "work": work}})
        else:
            raise ValueError("change kind must be replace, flip, or relation")
        previous = replay.scene(name, c, r, a, b, **args)
    return replay.scenes
