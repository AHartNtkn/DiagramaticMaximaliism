"""Read finite source data and simulated acquisition requests."""

from fractions import Fraction


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= set(value) <= set(required) | set(optional):
        raise ValueError(f"Expected fields {required} with optional {optional}")


def number(value):
    if type(value) not in (int, str):
        raise ValueError("Measurements and offsets must use exact rationals")
    return Fraction(value)


def natural(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"Expected an integer at least {minimum}")
    return value


def check_query(query, names):
    if not isinstance(query, dict) or query.get("kind") not in ("compare", "gap_gt", "minimum", "count_between"):
        raise ValueError("Unknown measurement query")
    keys = ["kind", "i"]
    if query["kind"] != "minimum":
        keys.append("j")
    if query["kind"] == "gap_gt":
        keys.append("t")
    fields(query, keys)
    for key in ("i", "j"):
        if key in query and natural(query[key]) >= names:
            raise ValueError("Query specifies an unknown name")
    if "t" in query:
        number(query["t"])


def validate(spec):
    fields(spec, ("source", "device"), ("thresholds", "trials"))
    source = spec["source"]
    if not isinstance(source, list) or not source or not all(0 <= number(x) <= 1 for x in source):
        raise ValueError("Supply a nonempty list of measurements in [0,1]")
    if not isinstance(spec.get("thresholds", []), list):
        raise ValueError("Expected a threshold list")
    for t in spec.get("thresholds", []):
        number(t)
    device = spec["device"]
    fields(device, ("width", "error", "lanes", "pages"))
    for key in device:
        natural(device[key], int(key in ("lanes", "pages")))
    trials = spec.get("trials", [])
    if not isinstance(trials, list):
        raise ValueError("Expected a trial list")
    for trial in trials:
        fields(trial, ("query",), ("options", "reuse"))
        check_query(trial["query"], len(source))
        opts = trial.get("options", {})
        fields(opts, (), ("read_budget", "view_budget", "noise", "full_witness"))
        for key in ("read_budget", "view_budget"):
            if key in opts:
                natural(opts[key])
        if type(opts.get("full_witness", False)) is not bool:
            raise ValueError("full_witness must be Boolean")
        noise = opts.get("noise", 0)
        cycle = noise if isinstance(noise, list) else [noise]
        if not cycle or any(type(n) is not int or abs(n) > device["error"] for n in cycle):
            raise ValueError("Simulation noise must fit the device error radius")
        if not isinstance(trial.get("reuse", []), list):
            raise ValueError("Expected a list of questions for evidence reuse")
        for query in trial.get("reuse", []):
            check_query(query, len(source))
