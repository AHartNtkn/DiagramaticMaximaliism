#!/usr/bin/env python3
"""Compile native pulse programs into target-independent port-gluing graphs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

LIMITS = dict(nodes=4096, depth=64, literal_bits=256, support=4096,
              normalization_work=1_000_000, memory=8)


class ContractError(ValueError):
    pass


def normalize(pulse):
    stats = dict(ast_nodes=0, max_depth=0, max_literal_bits=0,
                 normalization_work=0, max_intermediate_support=0,
                 max_offset_bits=0)

    def charge(amount):
        stats["normalization_work"] += amount
        if stats["normalization_work"] > LIMITS["normalization_work"]:
            raise ContractError("normalization work exceeds the fixed resource domain")

    def integer(value):
        if type(value) is not int:
            raise ContractError("offsets and shifts must be JSON integers, not booleans")
        bits = abs(value).bit_length()
        stats["max_literal_bits"] = max(stats["max_literal_bits"], bits)
        if bits > LIMITS["literal_bits"]:
            raise ContractError("integer literal exceeds 256 bits")
        return value

    def visit(node, depth):
        if not isinstance(node, dict) or not isinstance(node.get("op"), str):
            raise ContractError("every pulse must be an operation record")
        stats["ast_nodes"] += 1
        stats["max_depth"] = max(stats["max_depth"], depth)
        if stats["ast_nodes"] > LIMITS["nodes"] or depth > LIMITS["depth"]:
            raise ContractError("AST size or depth exceeds the fixed resource domain")
        op = node["op"]
        fields = {"flip": {"op", "offset"}, "seq": {"op", "args"},
                  "shift": {"op", "by", "arg"}, "echo": {"op", "by", "arg"}}
        if op not in fields or set(node) != fields[op]:
            raise ContractError(f"invalid fields or operation: {op!r}")
        if op == "flip":
            support, expanded = {integer(node["offset"])}, 1
            charge(1)
        elif op == "seq":
            if not isinstance(node["args"], list):
                raise ContractError("seq args must be a list")
            support, expanded = set(), 0
            for child in node["args"]:
                part, count = visit(child, depth + 1)
                charge(len(part))
                support.symmetric_difference_update(part)
                expanded += count
                if len(support) > LIMITS["support"]:
                    raise ContractError("intermediate support exceeds 4096 offsets")
                stats["max_intermediate_support"] = max(stats["max_intermediate_support"], len(support))
        else:
            shift = integer(node["by"])
            part, expanded = visit(node["arg"], depth + 1)
            charge(len(part))
            translated = {k + shift for k in part}
            if op == "shift":
                support = translated
            else:
                charge(len(part))
                support = part ^ translated
                expanded *= 2
        if len(support) > LIMITS["support"]:
            raise ContractError("intermediate support exceeds 4096 offsets")
        stats["max_intermediate_support"] = max(stats["max_intermediate_support"], len(support))
        stats["max_offset_bits"] = max(stats["max_offset_bits"], *(abs(k).bit_length() for k in support), 0)
        return support, expanded

    support, expanded = visit(pulse, 0)
    stats["expanded_primitive_flips_per_press"] = expanded
    stats["final_support"] = len(support)
    return sorted(support), stats


def compile_source(source):
    if not isinstance(source, dict) or source.get("family") != "cyclic-register-pulse-v1":
        raise ContractError("source family must be cyclic-register-pulse-v1")
    if not isinstance(source.get("name"), str) or "pulse" not in source:
        raise ContractError("source needs a name and pulse")
    if set(source) - {"name", "family", "pulse", "description"}:
        raise ContractError("source fields are name, family, pulse, and optional description")
    support, stats = normalize(source["pulse"])
    offset = min(support) if support else 0
    taps = [k - offset for k in support]
    width = max(taps, default=0)
    if width > LIMITS["memory"]:
        raise ContractError(f"derived memory {width} exceeds prototype limit {LIMITS['memory']}; no reachability claim")
    states = [format(s, f"0{width}b") if width else "" for s in range(1 << width)]
    arcs = []
    if support:
        mask = (1 << width) - 1
        for s in range(1 << width):
            history = sum((s >> (j - 1)) & 1 for j in taps if j) % 2
            for press in (0, 1):
                arcs.append(dict(id=len(arcs), source=s, destination=((s << 1) | press) & mask,
                                 target=press ^ history, press=press))
    else:
        for press in (0, 1):
            arcs.append(dict(id=len(arcs), source=0, destination=0, target=0, press=press))
    model = dict(format="cyclic-port-model-v1", name=source["name"],
                 mode="nonzero" if support else "zero",
                 history_width=width, target_shift=str(offset), states=states, arcs=arcs,
                 seam="identical first and final port words; phase zero retained",
                 native_action="press(i), with original indices modulo n",
                 supported_n="every integer n >= 1")
    receipt = dict(format="cyclic-pulse-compilation-v1",
                   support=support, normalized_taps=taps,
                   recognition=stats, limits=LIMITS,
                   graph_counts=dict(vertices=len(states), arcs=len(arcs)),
                   n_chosen=False, target_chosen=False)
    return model, receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--receipt", help="optional normalization and resource counts")
    args = p.parse_args()
    try:
        source = json.loads(Path(args.source).read_text())
        model, receipt = compile_source(source)
    except (ContractError, json.JSONDecodeError, OSError) as exc:
        raise SystemExit(f"CONTRACT FAILURE: {exc}") from exc
    Path(args.output).write_text(json.dumps(model, indent=2) + "\n")
    if args.receipt:
        Path(args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(dict(model=args.output, receipt=args.receipt,
                          vertices=len(model["states"]), arcs=len(model["arcs"]),
                          memory=model["history_width"])))


if __name__ == "__main__":
    main()
