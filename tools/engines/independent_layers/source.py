"""Read a relation, two independently supplied membership rows and a query sequence."""

MODES = {"fanout", "bitmap", "edges", "relationtree", "runrank", "rectangles", "auto"}


def member(value, n):
    if type(value) is not int or not 1 <= value <= n:
        raise ValueError("names must be integers in 1..n")
    return value


def pair(value, n):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("a pair needs two names")
    return [member(name, n) for name in value]


def bit(value):
    if type(value) not in (int, bool) or value not in (0, 1):
        raise ValueError("a membership or relation entry must be binary")
    return int(value)


def row(values, n):
    if not isinstance(values, list) or len(values) != n:
        raise ValueError("an input row must contain n binary entries")
    return [bit(value) for value in values]


def questions(values, n, mode):
    if not isinstance(values, list) or not values:
        raise ValueError("supply at least one question")
    result = []
    for value in values:
        query = {"task": value} if isinstance(value, str) else value
        task = query["task"]
        if task == "verify":
            result.append({"task": task, "pair": pair(query["pair"], n)})
        elif task == "find" or (task == "acquire_right" and mode == "fanout"):
            result.append({"task": task})
        else:
            raise ValueError(f"unsupported task {task!r} for {mode}")
    return result


def format_choice(value):
    if value not in ("sparse", "dense", "auto", "successor_xor"):
        raise ValueError("public_format must be sparse, dense or auto")
    return value


def parse(source):
    matrix = source["relation"]
    if not isinstance(matrix, list) or not matrix:
        raise ValueError("relation must be a nonempty square binary matrix")
    n, mode = len(matrix), source.get("mode", "fanout")
    if mode not in MODES:
        raise ValueError(f"unknown layout {mode!r}")
    spec = {"mode": mode, "relation": [row(r, n) for r in matrix],
            "left": row(source["left"], n), "right": row(source["right"], n),
            "questions": questions(source.get("questions", source.get("queries", ["find"])), n, mode),
            "changes": []}
    if mode == "fanout":
        height = source.get("height", 1)
        if type(height) is not int or not 1 <= height <= max(1, (n - 1).bit_length()):
            raise ValueError("height must be in 1..max(1,ceil(log2 n))")
        spec.update(height=height, public_format=format_choice(source.get("public_format", "auto")))
    elif mode in ("auto", "runrank") and "k" in source:
        k = source["k"]
        if type(k) is not int or not 0 <= k <= n:
            raise ValueError("k must be an integer in 0..n")
        spec["k"] = k
    for item in source.get("changes", []):
        if mode != "fanout":
            raise ValueError("a sequence of edits requires mode fanout")
        kind = item["kind"]
        change = {"kind": kind, "queries": questions(item.get("queries", ["find"]), n, mode)}
        if kind == "relation":
            change.update(pair=pair(item["pair"], n), value=bit(item["value"]))
            if "public_format" in item:
                change["public_format"] = format_choice(item["public_format"])
        elif kind in ("replace", "flip"):
            if item["side"] not in ("left", "right"):
                raise ValueError("side must be left or right")
            change["side"] = item["side"]
            if kind == "flip":
                change["name"] = member(item["name"], n)
            else:
                change["row"] = row(item["row"], n)
        else:
            raise ValueError(f"unknown change {kind!r}")
        spec["changes"].append(change)
    return spec
