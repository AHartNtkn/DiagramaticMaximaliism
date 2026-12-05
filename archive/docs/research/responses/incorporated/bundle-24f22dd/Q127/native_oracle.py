"""Exact source equality for typed straight-line lets, without a diagram backend.

Signature: {rule_name: ([premise types], conclusion_type)}.
Program: {"inputs": [types], "bindings": [[rule_name, [argument refs]], ...],
          "outputs": [refs]}. Inputs and successive let results are numbered from 0.

Each word of argument positions starting at an output slot visits one record in
the unfolded ordered expression forest. Protected invocations receive an
alpha-name on first visit. Mergeable rules carry no invocation names. The
self-delimiting preorder tape is therefore independent of a binding schedule.
A key compares programs over a common signature. No native rewrite search is used.
"""


def _seq(value, description):
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{description} must be a finite list or tuple")
    return value


def _types(types):
    _seq(types, "Types")
    if not all(isinstance(t, str) for t in types):
        raise ValueError("Types must be strings")


def _ref_type(ref, available):
    if type(ref) is not int or not 0 <= ref < len(available):
        raise ValueError(f"Reference {ref!r} is out of scope")
    return available[ref]


def check(signature, program):
    """Check even syntactically dead lets; return the types of the ordered outputs."""
    if not isinstance(signature, dict):
        raise ValueError("Signature must map rule names to declarations")
    for rule, decl in signature.items():
        if (not isinstance(rule, str) or len(_seq(decl, "Rule declaration")) != 2
                or not isinstance(decl[1], str)):
            raise ValueError("Invalid rule declaration")
        _types(decl[0])
    if not isinstance(program, dict) or not {"inputs", "bindings", "outputs"} <= program.keys():
        raise ValueError("A program requires inputs, bindings, and outputs")
    _types(program["inputs"])
    available = list(program["inputs"])
    for binding in _seq(program["bindings"], "Bindings"):
        if len(_seq(binding, "Binding")) != 2:
            raise ValueError("A binding requires a rule name and its argument references")
        rule, refs = binding
        if not isinstance(rule, str) or rule not in signature:
            raise ValueError(f"Unknown rule {rule!r}")
        argtypes, result = signature[rule]
        actual = [_ref_type(r, available) for r in _seq(refs, "Argument references")]
        if actual != list(argtypes):
            raise ValueError(f"Rule {rule!r} expected {argtypes!r}, received {actual!r}")
        available.append(result)
    return tuple(_ref_type(r, available) for r in _seq(program["outputs"], "Output references"))


def native_key(signature, program, mergeable=()):
    """Expand the returned expressions, marking protected lets by first-use alpha-name.

    With n bindings, q outputs and maximum premise count r (rounded up to 1),
    at most q * sum(r**i for i in range(n+1)) tokens are emitted.
    """
    output_types = check(signature, program)
    mergeable = frozenset(mergeable)
    if not mergeable <= signature.keys():
        raise ValueError("Unknown mergeable rule")
    count_inputs = len(program["inputs"])
    alpha_names, tape = {}, []
    pending = list(reversed(program["outputs"]))
    while pending:
        ref = pending.pop()
        if ref < count_inputs:
            tape.append(("input", ref))
        else:
            rule, args = program["bindings"][ref - count_inputs]
            if rule in mergeable:
                tape.append(("rule", rule))
            else:
                name = alpha_names.setdefault(ref, len(alpha_names))
                tape.append(("invocation", rule, name))
            pending.extend(reversed(args))
    return tuple(program["inputs"]), output_types, tuple(sorted(mergeable)), tuple(tape)


def compose(signature, left, right):
    """Native cut: concatenate let lists, substituting ordered return references."""
    output_types = check(signature, left)
    check(signature, right)
    if output_types != tuple(right["inputs"]):
        raise ValueError("Left output types differ from right input types")
    bindings = [[rule, list(refs)] for rule, refs in left["bindings"]]
    right_refs = list(left["outputs"])
    count_inputs = len(left["inputs"])
    for rule, args in right["bindings"]:
        bindings.append([rule, [right_refs[r] for r in args]])
        right_refs.append(count_inputs + len(bindings) - 1)
    return {"inputs": list(left["inputs"]), "bindings": bindings,
            "outputs": [right_refs[r] for r in right["outputs"]]}
