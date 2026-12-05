#!/usr/bin/env python3
"""Build native-only inputs and exact synthesis/reader evidence for Q186."""
from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

from synthesize import synthesize, compose

ROOT = Path(__file__).resolve().parent


def native_inputs() -> dict[str, dict]:
    tables = {}
    for key, twist in (("s3", True), ("c6", False)):
        tables[key] = [[((a % 3 + (-1 if twist and a // 3 else 1) * (b % 3)) % 3)
                        + 3 * ((a // 3) ^ (b // 3)) for b in range(6)] for a in range(6)]
    tables["m4"] = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 2, 2, 2], [3, 3, 3, 3]]
    tables["v4"] = [[a ^ b for b in range(4)] for a in range(4)]
    result = {key: {"elements": [f"x{i}" for i in range(len(table))], "multiplication": table}
              for key, table in tables.items()}
    result["s3_parity"] = dict(result["s3"], observations=[[a // 3 for a in range(6)]])
    return result


def renamed(spec: dict, order: list[int]) -> dict:
    inverse = {old: new for new, old in enumerate(order)}
    table = spec["multiplication"]
    ans = {"elements": [f"opaque-{31 + 17*i}" for i in range(len(order))],
           "multiplication": [[inverse[table[a][b]] for b in order] for a in order]}
    if "observations" in spec:
        ans["observations"] = [[o[a] for a in order] for o in spec["observations"]]
    return ans


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def verify_reader(spec: dict, certificate: dict) -> dict:
    """Reader computation uses only visible maps/bits; table is an external oracle."""
    table, names = spec["multiplication"], spec["elements"]
    maps = certificate["profiles"]["maps"]
    repair = certificate["repair"]
    observations = spec.get("observations", [list(range(len(names)))])
    records = []
    for a, b in itertools.product(range(len(names)), repeat=2):
        answer = compose(maps[a], maps[b])
        equal_codes = [x for x in range(len(names)) if maps[x] == answer]
        assert table[a][b] in equal_codes
        assert all(o[x] == o[table[a][b]] for o in observations for x in equal_codes)
        scalar = certificate["scalar"]["selected"]
        scalar_answer = None
        if scalar:
            scalar_answer = [scalar["truth"][2*x+y] for x, y in zip(scalar["codes"][a], scalar["codes"][b])]
            assert scalar_answer == scalar["codes"][table[a][b]]
        repaired_map = compose(repair["maps"][a], repair["maps"][b])
        repaired_bits = [repair["truth"][2*x+y] for x, y in zip(repair["codes"][a], repair["codes"][b])]
        joint_equal = [x for x in range(len(names))
                       if repair["maps"][x] == repaired_map and repair["codes"][x] == repaired_bits]
        assert table[a][b] in joint_equal
        assert all(o[x] == o[table[a][b]] for o in observations for x in joint_equal)
        records.append({"left": a, "right": b, "read_paths": [[i, maps[b][i], maps[a][maps[b][i]]]
                                                                   for i in range(len(answer))],
                        "map_answer": answer, "scalar_answer": scalar_answer,
                        "repair_answer": {"map": repaired_map, "bits": repaired_bits},
                        "native_answer": table[a][b]})
    return {"all_native_products_checked": len(records), "products": records}


def figure_case_from_certificate(certificate: dict, *, case_id: str, title: str,
                                 labels: list[str] | None, demos: list[dict],
                                 obstruction: str, pure_profile_comparison: bool = False) -> dict:
    """Adapt computed data to drawing syntax without inspecting a source name.

    The selected mode, positions, maps, bits, and truth function depend only
    on the repair certificate.  A pure-profile view is an explicit comparison,
    never a substitute selection rule.  Other arguments are annotations.
    """
    initial = certificate["scalar"]["initial"]
    display = certificate["profiles"] if pure_profile_comparison else certificate["repair"]
    port_count = display["minimum_ports"]
    bit_count = 0 if pure_profile_comparison else display["retained_bits"]
    truth = initial["truth"] if pure_profile_comparison else display["truth"]
    mode = "hybrid" if port_count and bit_count else "transport" if port_count else "scalar"
    names = certificate["elements"]
    labels = names if labels is None else labels
    if len(labels) != len(names):
        raise ValueError("One explanatory label is required per native value")
    elements = []
    for i, name in enumerate(names):
        element = {"id": name, "label": labels[i]}
        if port_count:
            element["map"] = display["maps"][i]
            element["baseline"] = initial["codes"][i]
        if mode != "transport":
            element["bits"] = display["codes"][i] if not pure_profile_comparison else []
        elements.append(element)
    answer = {"id": case_id, "title": title, "mode": mode,
              "ports": [str(i+1) for i in range(port_count if port_count else bit_count)],
              "elements": elements, "demos": demos, "obstruction": obstruction}
    if mode != "scalar":
        answer["baseline_truth"] = initial["truth"]
    if mode != "transport":
        answer["truth"] = truth
    if pure_profile_comparison:
        answer["comparison"] = "pure-context-profile"
    return answer


def make_figures(results: dict) -> dict:
    cases = []
    labels = {"s3": ["e", "r", "r²", "s", "rs", "r²s"],
              "m4": ["e", "s", "a", "b"],
              "c6": ["e", "r", "r²", "s", "rs", "r²s"]}
    demos = {
        "s3": [{"left": "x1", "right": "x1", "expected": "x2",
                "caption": "r · r = r². Follow the right operand first. Parity reads 0 for e, r, and r²."},
               {"left": "x3", "right": "x1", "expected": "x5",
                "caption": "s · r = r²s. The order of the two panels matters."}],
        "m4": [{"left": "x1", "right": "x2", "expected": "x3",
                "caption": "s · a = b. First the two routes merge at port 1; s sends that endpoint to port 2."},
               {"left": "x2", "right": "x1", "expected": "x2",
                "caption": "a · s = a. Reversing the panels sends both routes to port 1."}],
        "c6": [{"left": "x3", "right": "x1", "expected": "x4",
                "caption": "s · r = rs. The separate three-port and two-port sets preserve both distinctions."}]
    }
    cases = [
        figure_case_from_certificate(results["s3"], case_id="s3",
            title="Six native values: derived reversible routes", labels=labels["s3"], demos=demos["s3"],
            obstruction="Every adequate scalar bit would factor through parity, so e, r and r² coincide."),
        figure_case_from_certificate(results["m4"], case_id="m4",
            title="Four native values: derived convergence", labels=labels["m4"], demos=demos["m4"],
            obstruction="Every adequate scalar bit would factor through units versus resets, so a and b coincide."),
        figure_case_from_certificate(results["c6"], case_id="c6",
            title="C6 comparison: the minimum pure route display", labels=labels["c6"], demos=demos["c6"],
            obstruction="Binary evidence matches S3. This pure route comparison needs five ports; the selected repair uses three plus one bit.",
            pure_profile_comparison=True),
        figure_case_from_certificate(results["c6"], case_id="c6-repair",
            title="C6: retain one bit and derive three routes", labels=labels["c6"],
            demos=[{"left": "x3", "right": "x1", "expected": "x4",
                    "caption": "s · r = rs. Follow the three routes and apply XOR to the retained parity bits."}],
            obstruction="Only pairs with equal parity need repair. Three cyclic routes separate those pairs; the parity bit remains necessary."),
        figure_case_from_certificate(results["v4"], case_id="v4",
            title="Four native values: keep independent sites",
            labels=["".join(map(str, code)) for code in results["v4"]["repair"]["codes"]],
            demos=[{"left": "x1", "right": "x3", "expected": "x2",
                    "caption": "Compute the same derived Boolean rule at each registered site."}],
            obstruction="No new physical capability is required: two independent XOR sites suffice."),
    ]
    return {"schema": "q186-figures-v1", "product_order": "follow right operand, then left operand", "cases": cases}


def main() -> None:
    inputs, results, summary = native_inputs(), {}, {}
    rng = random.Random(186)
    for key, spec in inputs.items():
        write_json(ROOT / "inputs" / f"{key}.json", spec)
        result = synthesize(spec)
        results[key] = result
        write_json(ROOT / "certificates" / f"{key}.json", result)
        write_json(ROOT / "certificates" / f"{key}-reader.json", verify_reader(spec, result))
        expected = (result["selected_kind"],
                    result["scalar"]["selected"]["bits"] if result["scalar"]["selected"] else None,
                    result["profiles"]["minimum_ports"],
                    result["repair"]["minimum_ports"], result["repair"]["retained_bits"])
        checks = 0
        for _ in range(12):
            order = list(range(len(spec["elements"])))
            rng.shuffle(order)
            altered = synthesize(renamed(spec, order))
            obtained = (altered["selected_kind"],
                        altered["scalar"]["selected"]["bits"] if altered["scalar"]["selected"] else None,
                        altered["profiles"]["minimum_ports"],
                        altered["repair"]["minimum_ports"], altered["repair"]["retained_bits"])
            assert obtained == expected
            checks += 1
        summary[key] = {"selected_kind": expected[0], "scalar_bits": expected[1], "context_ports": expected[2],
                        "repair_ports": expected[3], "retained_bits": expected[4],
                        "initial_bits": result["repair"]["initial_bits"],
                        "residual_pairs": result["repair"]["residual_required_pairs"],
                        "left_stable_partitions": result["profiles"]["stable_partitions"],
                        "partitions_examined": result["profiles"]["partitions_examined"],
                        "scalar_native_evaluations": result["scalar"]["native_multiplication_evaluations"],
                        "profile_native_evaluations": result["profiles"]["native_multiplication_evaluations"],
                        "scalar_cover_transitions": result["scalar"]["cover_transitions"],
                        "profile_cover_transitions": result["profiles"]["cover_transitions"],
                        "repair_cover_transitions": result["repair"]["cover_transitions"],
                        "scalar_retention_cover_transitions": result["repair"]["scalar_retention_cover_transitions"],
                        "design_table_reads": result["design_table_reads"],
                        "renaming_checks": checks,
                        "selected_partitions": result["profiles"]["selected_partitions"],
                        "maps": result["profiles"]["maps"]}
    write_json(ROOT / "figure-input.json", make_figures(results))
    write_json(ROOT / "synthesis-summary.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
