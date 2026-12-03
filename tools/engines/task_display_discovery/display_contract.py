"""Translate subject/task briefs to the finite specialist input languages."""
# subject fields, task kind, required task fields, optional task fields, specialist
PROFILES = {
    "finite_query_system": ({"states", "queries", "updates"}, "design_bit_memory", {"budget"}, set(), "finite"),
    "bit_sequence": ({"n", "presentation"}, "design_prefix_parity", {"budgets", "routing", "admissible_designs"}, set(), "parity"),
    "append_only_words": ({"alphabet", "forbidden"}, "design_monitor", set(), {"state_budget"}, "automaton"),
    "finite_poset": ({"labels", "edges"}, "design_chain_coordinates", set(), set(), "lattice"),
    "finite_lattice": ({"labels", "join", "meet"}, "design_chain_coordinates", set(), set(), "lattice"),
}
GOALS = {row[1] for row in PROFILES.values()}


def native_profile(raw):
    if not isinstance(raw, dict):
        return None
    if raw.get("schema") in ("prefix-parity/1", "q119-prefix-parity-v1"):
        return "bit_sequence"
    if "schema" in raw:
        return None
    if {"labels", "edges"} <= raw.keys():
        return "finite_poset"
    if {"labels", "join", "meet"} <= raw.keys():
        return "finite_lattice"
    if {"alphabet", "forbidden"} <= raw.keys():
        return "append_only_words"
    if {"states", "queries", "updates", "budget"} <= raw.keys():
        return "finite_query_system"
    return None


def source(raw):
    name = native_profile(raw)
    if name:
        return PROFILES[name][-1], raw
    if not isinstance(raw, dict) or set(raw) != {"schema", "subject", "task"} or raw["schema"] != "dm.design/1":
        raise ValueError("Expected a supported display brief or native finite, parity, monitor or lattice input")
    subject, task = raw["subject"], raw["task"]
    if not isinstance(subject, dict) or not isinstance(task, dict):
        raise ValueError("Subject and task must be objects")
    name = subject.get("kind")
    if not isinstance(name, str) or name not in PROFILES:
        raise ValueError("Unsupported subject for display discovery")
    fields, goal, required, optional, family = PROFILES[name]
    if subject.keys() != fields | {"kind"}:
        raise ValueError(f"{name} needs exactly the source fields {sorted(fields)}")
    if task.get("kind") != goal or not required | {"kind"} <= task.keys() <= required | optional | {"kind"}:
        raise ValueError(f"Invalid task fields for {goal!r}")
    data = {k: v for record in (subject, task) for k, v in record.items() if k != "kind"}
    if family == "parity":
        data.update(schema="prefix-parity/1", query="read-named-prefix-parity", edit="flip-named-raw-bit")
    return family, data
