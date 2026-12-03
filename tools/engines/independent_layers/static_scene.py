"""Build a scene for a static layout from the same raw rows as the fanout reader."""

from layouts import compile_relation, load, Reader, ProbeDevice


def run(source, name):
    convention = compile_relation(source["relation"], source["mode"], source.get("k"))
    left = load(convention, "left", source["left"])
    right = load(convention, "right", source["right"])
    reader = Reader(convention, ProbeDevice(convention, left, right))
    operations = [reader.operation(f"question_{i}", q["task"], q.get("pair"))
                  for i, q in enumerate(source["questions"])]
    return {"name": name, "convention": convention, "left": left, "right": right,
            "sources": {"left": source["left"], "right": source["right"]},
            "operations": operations}
