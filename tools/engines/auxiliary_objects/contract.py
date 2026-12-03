"""Lower a public mathematical task to one finite subject."""
GOAL = "derive_auxiliary_objects"
# Mathematical source fields, optional source fields and optional task fields.
SIGNATURES = {
    "symmetric_irreflexive_relation": ({"name", "states", "matrix"}, set(), {"unique_evidence"}),
    "finite_relation": ({"name", "sorts", "true_tuples"}, set(), {"unique_evidence"}),
    "partial_unary_operations": ({"name", "states", "commands", "delta"}, {"initial"}, {"identify_state", "alphabet"}),
}


def subject(raw):
    if not isinstance(raw, dict):
        raise ValueError("Expected one auxiliary-object subject")
    if "signature" in raw:
        return raw
    if raw.get("schema") != "dm.design/1" or set(raw) != {"schema", "subject", "task"}:
        raise ValueError("Expected a native finite subject or a dm.design/1 brief")
    spec, task = raw["subject"], raw["task"]
    if not isinstance(spec, dict) or not isinstance(task, dict) or task.get("kind") != GOAL:
        raise ValueError("Expected a finite subject with the derive_auxiliary_objects task")
    sig = spec.get("kind")
    if not isinstance(sig, str) or sig not in SIGNATURES:
        raise ValueError("Unsupported subject signature")
    required, optional, options = SIGNATURES[sig]
    if not required | {"kind"} <= spec.keys() <= required | optional | {"kind"}:
        raise ValueError(f"Invalid fields for {sig}. Required: {sorted(required)}, optional: {sorted(optional)}")
    if not task.keys() <= options | {"kind"}:
        raise ValueError(f"Unsupported task field for {sig}: {sorted(task.keys()-options-{'kind'})}")
    return {"signature": sig, **{k:v for obj in (spec, task) for k,v in obj.items() if k != "kind"}}
