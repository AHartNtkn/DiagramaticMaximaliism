#!/usr/bin/env python3
"""Private, one-shot constructor. No investigative or property-search interface."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import sys
import time
import tracemalloc

BASE = Path(__file__).resolve().parent.parent
PRIVATE = BASE / "custodian"
PUBLIC = BASE / "sources"


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def write_new(path, value):
    data = encoded(value)
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    path.chmod(0o444)
    return {"path": str(path.relative_to(BASE)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def append_event(event):
    with (PRIVATE / "construction-events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def validate_shape(native):
    names = native["elements"]
    if not 8 <= len(names) <= 16 or len(names) != len(set(names)):
        raise ValueError("Invalid native enumeration")
    if not 1 <= len(native["operations"]) <= 3:
        raise ValueError("Invalid operation count")
    name_set = set(names)
    for operation in native["operations"].values():
        if operation["arity"] != 2:
            raise ValueError("This constructor only declares binary operations")
        rows = operation["table"]
        if len(rows) != len(names):
            raise ValueError("Wrong row count")
        if any(len(row) != len(names) for row in rows):
            raise ValueError("Wrong column count")
        if any(value not in name_set for row in rows for value in row):
            raise ValueError("A result is not a native name")


def build():
    outputs = [PRIVATE / "native-A.json", PRIVATE / "native-B.json", PRIVATE / "mappings.json", PUBLIC / "schema.json"]
    if any(path.exists() for path in outputs):
        raise RuntimeError("Refusing to instantiate or replace a retained source twice")
    if not (PRIVATE / "selection-chronology.jsonl").exists():
        raise RuntimeError("Missing pre-generation selection chronology")
    wall_start = time.perf_counter_ns()
    cpu_start = time.process_time_ns()
    tracemalloc.start()
    started = timestamp()
    append_event({"timestamp_utc": started, "event": "native_generation_started", "constructor": "custodian/build_sources.py", "tables_previously_instantiated": 0})

    a_names = ["a" + str(index) for index in range(9)]
    a_coordinates = [(index % 3, index // 3) for index in range(9)]

    def a_label(first, second):
        return a_names[3 * (second % 3) + (first % 3)]

    a_sum = []
    a_product = []
    for a, b in a_coordinates:
        sum_row = []
        product_row = []
        for c, d in a_coordinates:
            sum_row.append(a_label(a + c, b + d))
            product_row.append(a_label(a * c + 2 * b * d, a * d + b * c))
        a_sum.append(sum_row)
        a_product.append(product_row)
    native_a = {"elements": a_names, "operations": {"sum": {"arity": 2, "table": a_sum}, "product": {"arity": 2, "table": a_product}}}

    b_names = ["b" + str(index) for index in range(10)]
    b_coordinates = [None] + [(i, j) for i in range(1, 4) for j in range(1, 4)]
    b_product = []
    for left in b_coordinates:
        row = []
        for right in b_coordinates:
            if left is None or right is None or left[1] != right[0]:
                row.append("b0")
            else:
                row.append(b_names[1 + 3 * (left[0] - 1) + right[1] - 1])
        b_product.append(row)
    native_b = {"elements": b_names, "operations": {"compose": {"arity": 2, "table": b_product}}}
    validate_shape(native_a)
    validate_shape(native_b)

    mappings = {
        "A": {"construction": "F_3[t]/(t^2+1)", "elements": {name: {"constant_coefficient": pair[0], "t_coefficient": pair[1]} for name, pair in zip(a_names, a_coordinates)}, "formula": {"sum": "(a,b)+(c,d)=((a+c) mod 3,(b+d) mod 3)", "product": "(a,b)*(c,d)=((ac+2bd) mod 3,(ad+bc) mod 3)"}},
        "B": {"construction": "Three-by-three matrix units with absorbing zero", "elements": {name: ({"zero": True} if pair is None else {"row": pair[0], "column": pair[1]}) for name, pair in zip(b_names, b_coordinates)}, "formula": "E_ij E_kl = E_il if j=k; otherwise zero; zero annihilates both arguments"}
    }
    schema = {
        "schema_version": 1,
        "partial_access": {
            "condition": "Native name interpretations and the familiar source constructions are withheld initially. These public laws and names are initial non-cell information. Exact native values are fixed by the privately committed complete tables; access is through individually charged literal cell requests.",
            "law_scope": "The listed laws are true defining laws for the chosen subjects. They are not claimed to characterize a unique labeled table or to disclose the complete native construction.",
            "native_names": "Element IDs are literal opaque names. Their spelling is not a declared coordinate interpretation or semantic ordering."
        },
        "budget": {"maximum_charged_requests_per_role": 256, "scope": "Combined across A and B for each named role", "charged": "Every submitted cell item, including repeats and malformed items, consumes one slot. A malformed batch consumes one slot. Initial acquisition consumes the receiving reader role's slots. Attempts after slot 256 are logged and refused.", "comparison": "Comparison roles must receive the same initial information and have separate allowances of 256. Naming roles and enforcing reader separation are procedural responsibilities."},
        "sources": {
            "A": {
                "elements": a_names,
                "operations": {"sum": {"arity": 2}, "product": {"arity": 2}},
                "declared_laws": [
                    "For all x,y,z: sum(sum(x,y),z)=sum(x,sum(y,z)); sum(x,y)=sum(y,x).",
                    "There exists an element z such that sum(z,x)=x for all x; for every x there exists y with sum(x,y)=z.",
                    "For all x,y,z: product(product(x,y),z)=product(x,product(y,z)); product(x,y)=product(y,x).",
                    "There exists an element u distinct from the additive neutral element z such that product(u,x)=x for all x; every x distinct from z has a y with product(x,y)=u.",
                    "For all x,y,z: product(x,sum(y,z))=sum(product(x,y),product(x,z)).",
                    "For every x: sum(x,sum(x,x)) equals the additive neutral element."
                ]
            },
            "B": {
                "elements": b_names,
                "operations": {"compose": {"arity": 2}},
                "declared_laws": [
                    "For all x,y,z: compose(compose(x,y),z)=compose(x,compose(y,z)).",
                    "There exists an absorbing element z such that compose(z,x)=compose(x,z)=z for every x.",
                    "For every x there exists a unique y satisfying compose(compose(x,y),x)=x and compose(compose(y,x),y)=y.",
                    "For every x: compose(compose(x,x),x)=compose(x,x)."
                ]
            }
        }
    }
    metadata = [write_new(outputs[0], native_a), write_new(outputs[1], native_b), write_new(outputs[2], mappings), write_new(outputs[3], schema)]
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    event = {
        "timestamp_utc": timestamp(), "event": "native_generation_completed", "started_utc": started,
        "retained_sources": ["A", "B"], "native_elements": {"A": 9, "B": 10},
        "native_operation_cells_generated": {"A.sum": 81, "A.product": 81, "B.compose": 100},
        "total_native_operation_cells_generated": 262,
        "wall_elapsed_ns": time.perf_counter_ns() - wall_start,
        "process_cpu_elapsed_ns": time.process_time_ns() - cpu_start,
        "tracemalloc_current_bytes": current_memory, "tracemalloc_peak_bytes": peak_memory,
        "validation": "Native name uniqueness, permitted sizes and operation counts, rectangular dimensions, and result-name closure only; no algebraic property search.",
        "property_searches": 0, "drawings": 0, "outputs": metadata,
        "cost_limitations": "Python construction timing excludes model reasoning and tool transport latency. Model token cost is not observable to this author."
    }
    append_event(event)
    return {"event": "native_generation_completed", "output_files": len(metadata), "native_values_printed": False, "wall_elapsed_ns": event["wall_elapsed_ns"]}


def main():
    if sys.argv[1:] != ["--initialize"]:
        print("Usage: python custodian/build_sources.py --initialize", file=sys.stderr)
        return 2
    try:
        metadata = build()
    except Exception as error:
        print(json.dumps({"error": type(error).__name__, "message": str(error)}, sort_keys=True), file=sys.stderr)
        return 1
    print(json.dumps(metadata, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
