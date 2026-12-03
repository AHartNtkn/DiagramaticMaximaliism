"""Match every requested state and task to an independently checked transcript."""

from copy import deepcopy

from independent_check import check_scenes as check_static
from independent_dynamic_check import check_scenes as check_fanout


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expected_codec(preference, matrix):
    if preference != "auto":
        return "successor_xor" if preference == "sparse" else preference
    n = len(matrix)
    size = n * n
    exceptions = sum(entry != (j == i or j == i + 1)
                     for i, row in enumerate(matrix) for j, entry in enumerate(row))
    word_bits = max(64, (size + 1).bit_length())
    dense = ((size + word_bits - 1) // word_bits) * word_bits
    sparse = 2 * exceptions * max(1, (size - 1).bit_length())
    return "successor_xor" if sparse <= dense else "dense"


def static_mode(spec):
    if spec["mode"] != "auto":
        return spec["mode"]
    if "k" in spec:
        return "runrank"
    matrix = spec["relation"]
    n = len(matrix)
    classes = {tuple(r) for r in matrix if any(r)}
    if not classes:
        return "rectangles"
    identity = all(bit == (i == j) for i, r in enumerate(matrix) for j, bit in enumerate(r))
    successor = all(bit == (i == j or j == i + 1)
                    for i, r in enumerate(matrix) for j, bit in enumerate(r))
    if identity or successor:
        return "relationtree"
    return "rectangles" if len(classes) + 2 * (n - 1).bit_length() + 2 < n else "bitmap"


def check_case(spec, scenes):
    steps = [None, *spec["changes"]]
    require(isinstance(scenes, list) and len(scenes) == len(steps),
            "expected one scene initially and after each change")
    rows = {"left": list(spec["left"]), "right": list(spec["right"])}
    matrix = deepcopy(spec["relation"])
    mode = spec["mode"]
    queries = spec["questions"]
    codec = expected_codec(spec["public_format"], matrix) if mode == "fanout" else None
    for i, (change, scene) in enumerate(zip(steps, scenes)):
        name = f"scene-{i:03d}"
        require(scene["name"] == name, f"expected {name}")
        transition = scene.get("transition")
        if change:
            kind = change["kind"]
            queries = change["queries"]
            if kind == "replace":
                rows[change["side"]] = list(change["row"])
            elif kind == "flip":
                rows[change["side"]][change["name"] - 1] ^= 1
                require(transition and transition.get("kind") == "bit_flip" and
                        all(transition.get(k) == change[k] for k in ("side", "name")),
                        f"{name}: expected named membership flip")
            else:
                a, b = change["pair"]
                matrix[a - 1][b - 1] = change["value"]
                if "public_format" in change:
                    codec = expected_codec(change["public_format"], matrix)
                require(transition and transition.get("kind") == "relation_edit" and
                        transition.get("pair") == [a, b], f"{name}: expected named relation edit")
            require(scene.get("reuse_from") ==
                    {"scene": scenes[i - 1]["name"], "operation": len(scenes[i - 1]["operations"]) - 1},
                    f"{name}: evidence must come from the preceding state")
            if kind in ("replace", "flip"):
                other = "right" if change["side"] == "left" else "left"
                require(scene.get("reused_side") == other, f"{name}: wrong unchanged layer")
        else:
            require(scene.get("reuse_from") is None, "initial evidence must start empty")
        if not change or change["kind"] == "replace":
            require(transition is None, f"{name}: unexpected single-edit record")
        elif transition.get("from") != scenes[i - 1]["name"]:
            raise ValueError(f"{name}: wrong edit predecessor")
        require(scene["sources"] == rows, f"{name}: membership rows disagree with the input")
        convention = scene["convention"]
        if mode == "fanout":
            require(scene["source_relation"] == matrix and convention["mode"] == "fanout" and
                    convention["requested_height"] == spec["height"] and
                    convention["relation_code"]["mode"] == codec, f"{name}: public convention disagrees")
        else:
            require(convention["relation"] == matrix and convention["requested_mode"] == mode and
                    convention["mode"] == static_mode(spec), f"{name}: public layout disagrees")
            if convention["mode"] == "runrank":
                require(convention["k"] == spec.get("k", len(matrix)), f"{name}: run bound disagrees")
        expected = [(q["task"], q.get("pair")) for q in queries]
        actual = [(op["task"], op.get("pair")) for op in scene["operations"]]
        require(actual == expected, f"{name}: requested questions disagree")
    auditor = check_fanout if mode == "fanout" else check_static
    return auditor({s["name"]: s for s in scenes})
