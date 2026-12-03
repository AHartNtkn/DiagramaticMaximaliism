"""Check source-bound affine presentations, complete basis menus and cost witnesses."""

import argparse
import json
from pathlib import Path

from render import validate_display


def require(ok, message):
    if not ok:
        raise ValueError(message)


def dot(row, state):
    return (row & state).bit_count() % 2


def terms(indices):
    row = 0
    for i in indices:
        row ^= 1 << i
    return row


def independent(rows):
    pending = [r for r in rows if r]
    rank = 0
    while pending:
        pivot = max(pending)
        column = 1 << (pivot.bit_length() - 1)
        reduced = [r ^ pivot if r & column else r for r in pending]
        pending = [r for r in reduced if r]
        rank += 1
    return rank


def project(rows, state):
    return sum(dot(row, state) << i for i, row in enumerate(rows))


def verify(subject, cert):
    require(cert.get("schema") == "affine-activity-views/1", "unknown certificate schema")
    require(cert["subject"] == subject, "report describes a different source")
    validate_display(cert)
    m, model = len(subject["variables"]), cert["model"]
    d = model["dimension"]
    equations = subject.get("equations", [])
    rows = [terms(eq["terms"]) for eq in equations]
    rhs = [eq["value"] for eq in equations]
    require((rows, rhs) == (model["constraint_rows"], model["constraint_values"]), "source constraints differ")
    require(d == m - independent(rows), "affine coordinates omit source states")
    base = model["base_state"]
    require([dot(r, base) for r in rows] == rhs, "invalid affine origin")
    tangents = [project(model["normal_rows"], 1 << j) for j in range(d)]
    require(all(project(rows, direction) == 0 for direction in tangents), "illegal direction in parameterization")
    # validate_display also verifies the free-coordinate minor is the identity,
    # both directions of every view, its centered values, and all one-cell edits.
    maps = subject.get("maps", [])
    views = cert["views"]
    require(len(views) == 1 + len(maps), "wrong number of derived views")
    free = [(1 << i, subject["variables"][i], "coordinate") for i in model["free_indices"]]
    for i, view in enumerate(views):
        structural = []
        name = None
        if i:
            mapping = maps[i-1]
            name = mapping["name"]
            for label, indices in zip(mapping["outputs"], mapping["rows"]):
                row = terms(indices)
                structural.append((row, f"{name}[{label}]" + (" XOR 1" if dot(row, base) else ""), "map"))
        chosen = []
        normalized = []
        for item in structural + free:
            row = project(tangents, item[0])
            if independent(normalized + [row]) > len(normalized):
                chosen.append(item)
                normalized.append(row)
        fields = list(zip(view["row_source"], view["labels"], view["roles"]))
        require(fields == chosen and normalized == view["rows"], "incorrect stored coordinates or label")
        require(view["id"] == (f"split-{i-1}" if i else "atoms") and view["map_name"] == name
                and view["map_rank"] == view["roles"].count("map"), "incorrect map attribution")
        expected_cost = {"source_reads": m, "display_writes": d, "live_bits": d,
                         "dense_matrix_metadata_bits": 2*d*d + 2*m*d,
                         "xors": sum(r.bit_count()-1 for r in normalized),
                         "validation_xors": sum(max(0,r.bit_count()-1) for r in rows)}
        require(view["build"] == expected_cost, "incorrect build charges")

    transfers = []
    witnesses = []
    for target in views:
        for host in views:
            if target is host:
                continue
            # A source observation's displayed support is its response to each
            # possible physical unit edit of the host, by linearity.
            read = [project(host["unit_edits"], row) for row in target["row_source"]]
            write = [project(host["row_source"], step) for step in target["unit_edits"]]
            transfers.append({"target": target["id"], "host": host["id"], "read_masks": read,
                              "toggle_masks": write, "read_factor": max(map(int.bit_count, read), default=0),
                              "write_factor": max(map(int.bit_count, write), default=0)})
            for kind, masks in (("query", read), ("translation", write)):
                idx = next((k for k, mask in enumerate(masks) if mask.bit_count() > 1), None)
                if idx is None:
                    continue
                w = {"kind": kind, "preferred": target["id"], "other": host["id"],
                     "preferred_cell": idx, "preferred_cost": 1, "other_cost": masks[idx].bit_count()}
                if kind == "query":
                    w.update(source_mask=target["row_source"][idx], source_constant=target["row_constants"][idx],
                             instance_answer=target["instance_bits"][idx])
                else:
                    delta = target["unit_edits"][idx]
                    w.update(source_delta=delta, preserved_map_outputs={
                        mapping["name"]: [label for label, entry in zip(mapping["outputs"], mapping["rows"])
                                          if not dot(terms(entry), delta)] for mapping in maps})
                witnesses.append(w)
    require(transfers == cert["transfers"], "incorrect route transfer or overhead")
    require(witnesses == cert["witnesses"], "missing or incorrect separating experiment")
    return {"verified": True, "dimension": d, "views": len(views), "witnesses": len(witnesses)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(json.loads(args.source.read_text()), json.loads(args.certificate.read_text()))))
