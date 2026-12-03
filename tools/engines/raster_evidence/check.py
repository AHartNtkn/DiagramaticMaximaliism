"""Independent tests of source fibers, feature geometry and reader decision bounds."""
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import argparse


class CheckError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckError(message)


def exact(value):
    require(type(value) in (int, str), "rational values must be integers or strings")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise CheckError("invalid rational: " + repr(value)) from exc


def key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def answer_set(values):
    return {key(value) for value in values}


def wire_cells(events):
    """Reconstruct by interpolating anchor segments, not a row lookup formula."""
    width, height = 29, 20 * len(events)
    fields = [set(), set()]
    for panel, (first, second) in enumerate(events):
        middle, final = 4 + 8 * first, 4 + 8 * (first ^ second)
        red = [(0, 4), (4, 4), (12, middle), (16, middle),
               (24, final), (28, final)]
        blue = [(x, 16 - y) for x, y in red]
        for pigment, anchors in enumerate((red, blue)):
            for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
                for x in range(x0, x1 + 1):
                    y = Fraction(y0) + Fraction((y1 - y0) * (x - x0), x1 - x0)
                    require(y.denominator == 1, "wire segment leaves integer cell centers")
                    fields[pigment].add((x, int(y) + 20 * panel))
    cells = [int((x, y) in fields[0]) + 2 * int((x, y) in fields[1])
             for y in range(height) for x in range(width)]
    return width, height, cells


def area_rectangles(widths, orders):
    """Return colored closed rectangles as (color, x0, y0, x1, y1)."""
    result = []
    for row, (width, order) in enumerate(zip(widths, orders)):
        y0, y1 = Fraction(row), Fraction(row + 1)
        if order == 0:
            result += [(1, Fraction(0), y0, Fraction(3), y1),
                       (2, 8 - width, y0, Fraction(8), y1)]
        else:
            result += [(1, Fraction(5), y0, Fraction(8), y1),
                       (2, Fraction(0), y0, width, y1)]
    return result


def sweep_rectangles(rectangles, width, height):
    """Exact union and overlap areas of finite closed axis-aligned rectangles."""
    require(all(0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height
                for _, x0, y0, x1, y1 in rectangles), "rectangle escapes the target")
    xs = sorted({Fraction(0), Fraction(width)} |
                {x for _, x0, _, x1, _ in rectangles for x in (x0, x1)})
    ys = sorted({Fraction(0), Fraction(height)} |
                {y for _, _, y0, _, y1 in rectangles for y in (y0, y1)})
    gap_area = Fraction(0)
    overlap_area = Fraction(0)
    covered_area = Fraction(0)
    gaps = []
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            x, y = (x0 + x1) / 2, (y0 + y1) / 2
            count = sum(a < x < c and b < y < d for _, a, b, c, d in rectangles)
            area = (x1 - x0) * (y1 - y0)
            if count == 0:
                gap_area += area
                gaps.append((x0, y0, x1, y1))
            else:
                covered_area += area
                if count > 1:
                    overlap_area += area
    return {"gap_area": gap_area, "overlap_area": overlap_area,
            "covered_area": covered_area, "gaps": gaps}


def area_cells(rectangles, n, pitch):
    width, height = int(8 / pitch), int(n / pitch)
    cells = []
    for y_index in range(height):
        y = Fraction(2 * y_index + 1, 2) * pitch
        active = [(color, x0, x1) for color, x0, y0, x1, y1 in rectangles
                  if y0 <= y <= y1]
        for x_index in range(width):
            x = Fraction(2 * x_index + 1, 2) * pitch
            color = 0
            for pigment, x0, x1 in active:
                if x0 <= x <= x1:
                    color |= pigment
            cells.append(color)
    return width, height, cells


def depth_feasible(cases, depth):
    """Search for a decision tree of bounded depth; never compute a cost value.

    Candidate partitions are obtained from EVERY physical pixel.  Memoization
    stores only failed bounded-existence obligations, not optimal subcosts.
    """
    answers = [key(case["answer"]) for case in cases]
    columns = list(zip(*(case["raster"]["cells"] for case in cases)))
    failed = set()

    def search(indices, remaining):
        if len({answers[i] for i in indices}) <= 1:
            return True
        if remaining == 0:
            return False
        obligation = (indices, remaining)
        if obligation in failed:
            return False
        examined = set()
        for column in columns:
            groups = {}
            for index in indices:
                groups.setdefault(column[index], []).append(index)
            partition = tuple(sorted(tuple(group) for group in groups.values()))
            if len(partition) <= 1 or partition in examined:
                continue
            examined.add(partition)
            # Test the hardest-looking branches first without discarding any.
            ordered = sorted(partition, key=lambda group: len({answers[i] for i in group}),
                             reverse=True)
            if all(search(group, remaining - 1) for group in ordered):
                return True
        failed.add(obligation)
        return False

    return search(tuple(range(len(cases))), depth)


def verify_policy(policy, cases, width):
    """Validate every reachable branch and return the actual worst path length."""
    def visit(node, indices, used):
        require(isinstance(node, dict), "policy node must be a mapping")
        if "answer" in node:
            require(all(key(cases[i]["answer"]) == key(node["answer"]) for i in indices),
                    "policy leaf gives a wrong source answer")
            return 0
        pixel = node.get("pixel")
        require(type(pixel) is int and 0 <= pixel < len(cases[0]["raster"]["cells"]),
                "policy pixel is invalid")
        require(pixel not in used, "policy repeats an already acquired pixel")
        require(node.get("xy") == [pixel % width, pixel // width],
                "policy coordinate does not match its pixel index")
        groups = {}
        for index in indices:
            groups.setdefault(str(cases[index]["raster"]["cells"][pixel]), []).append(index)
        branches = node.get("branches")
        require(isinstance(branches, dict) and set(branches) == set(groups),
                "policy has missing or unreachable branches")
        return 1 + max(visit(branches[color], group, used | {pixel})
                       for color, group in groups.items())
    return visit(policy, list(range(len(cases))), set())


def adjacency_geometry(pair, width):
    p, q = pair
    px, py, qx, qy = p % width, p // width, q % width, q // width
    if qx == px + 1 and qy == py:
        return ["vertical", px + 1, py]
    if qx == px and qy == py + 1:
        return ["horizontal", py + 1, px]
    raise CheckError("adjacency support is not an ordered adjacent pixel pair")


def feature_structure(feature, raster):
    kind, support = feature["kind"], feature["support"]
    width, count = raster["width"], len(raster["cells"])
    require(isinstance(support, list) and support and
            all(type(p) is int and 0 <= p < count for p in support), "invalid feature support")
    if kind in ("sample", "intersection"):
        require(len(support) == 1, "point feature has non-singleton support")
        geometry = []
    elif kind == "adjacency":
        require(len(support) == 2, "adjacency support must have two pixels")
        geometry = adjacency_geometry(support, width)
    elif kind == "alignment":
        require(len(support) == 4, "alignment support must have four pixels")
        first = adjacency_geometry(support[:2], width)
        second = adjacency_geometry(support[2:], width)
        require(first[:2] == second[:2] and first[2] < second[2],
                "alignment supports do not have a common line and distinct ordered spans")
        geometry = first[:2] + [first[2], second[2]]
    elif kind == "separation":
        require(len(support) >= 3, "separation needs two endpoints and a zero run")
        x, y = support[0] % width, support[0] // width
        if support[-1] // width == y and support == list(range(support[0], support[0] + len(support))):
            require(support[-1] // width == y, "separation wraps across raster rows")
            geometry = ["horizontal", y, x + 1, x + len(support) - 1]
        else:
            require(support == [support[0] + i * width for i in range(len(support))],
                    "separation support is not a straight contiguous run")
            geometry = ["vertical", x, y + 1, y + len(support) - 1]
    else:
        raise CheckError("unknown feature kind: " + str(kind))
    require(feature.get("geometry", []) == geometry, "feature geometry disagrees with its support")
    if kind == "sample":
        require(type(feature.get("value")) is int and feature["value"] in range(4),
                "sample feature has an invalid value")
    elif "value" in feature:
        require(feature["value"] == -1, "non-sample feature has an unexpected value")
    if "pixel_coordinates" in feature:
        require(feature["pixel_coordinates"] == [[p % width, p // width] for p in support],
                "feature pixel coordinates are inconsistent")
    if "physical_centers" in feature:
        pitch = exact(raster["pitch"])
        expected = [[Fraction(2 * (p % width) + 1, 2) * pitch,
                     Fraction(2 * (p // width) + 1, 2) * pitch] for p in support]
        got = [[exact(x) for x in point] for point in feature["physical_centers"]]
        require(got == expected, "feature physical centers are inconsistent")


def feature_holds(feature, cells):
    values = [cells[p] for p in feature["support"]]
    kind = feature["kind"]
    different = lambda a, b: a != 0 and b != 0 and a != b
    if kind == "sample":
        return values[0] == feature["value"]
    if kind == "intersection":
        return values[0] == 3
    if kind == "adjacency":
        return different(*values)
    if kind == "alignment":
        return different(*values[:2]) and different(*values[2:])
    return different(values[0], values[-1]) and all(v == 0 for v in values[1:-1])


def feature_signature(feature):
    return (feature["kind"], tuple(feature["support"]), feature.get("value", -1),
            tuple(feature.get("geometry", [])))


def discover_signatures(raster, support_bound):
    """Independently enumerate the grammar using row/column line sequences."""
    width, height, cells = raster["width"], raster["height"], raster["cells"]
    found = {("sample", (p,), value, ()) for p, value in enumerate(cells)}
    found |= {("intersection", (p,), -1, ()) for p, value in enumerate(cells) if value == 3}
    groups = {}
    for direction, line_count, length, stride in (("horizontal", height, width, 1),
                                                 ("vertical", width, height, width)):
        for line in range(line_count):
            start = line * width if direction == "horizontal" else line
            indices = [start + j * stride for j in range(length)]
            nonzero = [j for j, p in enumerate(indices) if cells[p] != 0]
            for left, right in zip(nonzero, nonzero[1:]):
                if cells[indices[left]] == cells[indices[right]]:
                    continue
                support = tuple(indices[left:right + 1])
                if right == left + 1 and support_bound >= 2:
                    boundary = "vertical" if direction == "horizontal" else "horizontal"
                    geometry = (boundary, right, line)
                    found.add(("adjacency", support, -1, geometry))
                    groups.setdefault((boundary, right), []).append((line, support))
                elif right > left + 1 and len(support) <= support_bound:
                    found.add(("separation", support, -1,
                               (direction, line, left + 1, right)))
    if support_bound >= 4:
        for boundary, entries in groups.items():
            for (span1, support1), (span2, support2) in combinations(sorted(entries), 2):
                found.add(("alignment", support1 + support2, -1, boundary + (span1, span2)))
    return found


def compatible_indices(cases, observed, support):
    return [i for i, case in enumerate(cases)
            if all(case["raster"]["cells"][p] == observed[p] for p in support)]


def verify_analysis(analysis, cases, case_index):
    raster = cases[case_index]["raster"]
    observed, support = raster["cells"], analysis["support"]
    feature_structure(analysis, raster)
    require(feature_holds(analysis, observed), "reported feature is absent in its selected drawing")
    require(analysis.get("observed_values") == [observed[p] for p in support],
            "reported support values differ from the raster")
    require("same_source_optional_alternative" in analysis, "missing same-source optionality result")
    if "same_source_optional_alternative" in analysis:
        alternatives = [i for i, case in enumerate(cases)
                        if case["source"] == cases[case_index]["source"]
                        and not feature_holds(analysis, case["raster"]["cells"])]
        claimed_alternative = analysis["same_source_optional_alternative"]
        require(claimed_alternative in alternatives if alternatives else claimed_alternative is None,
                "incorrect same-source optionality result")
    relation_indices = [i for i, case in enumerate(cases)
                        if feature_holds(analysis, case["raster"]["cells"])]
    support_indices = compatible_indices(cases, observed, support)
    relation_answers = answer_set(cases[i]["answer"] for i in relation_indices)
    support_answers = answer_set(cases[i]["answer"] for i in support_indices)
    all_answers = answer_set(case["answer"] for case in cases)
    require(analysis.get("relation_case_indices") == relation_indices, "wrong relation fiber")
    require(analysis.get("support_case_indices") == support_indices, "wrong support-transcript fiber")
    require(answer_set(analysis.get("relation_answers", [])) == relation_answers,
            "wrong relation answer set")
    require(answer_set(analysis.get("support_answers", [])) == support_answers,
            "wrong support answer set")
    require(analysis.get("relation_warrant") is (len(relation_answers) == 1),
            "wrong relation-warrant claim")
    require(analysis.get("support_warrant") is (len(support_answers) == 1),
            "wrong support-warrant claim")
    require(analysis.get("supplies_required_fact") is (relation_answers != all_answers),
            "wrong partial-fact claim")
    fixed = []
    if all(isinstance(case["answer"], list) for case in cases):
        for coordinate in range(len(cases[0]["answer"])):
            constrained = {cases[i]["answer"][coordinate] for i in relation_indices}
            possible = {case["answer"][coordinate] for case in cases}
            if len(constrained) == 1 and len(possible) > 1:
                fixed.append({"coordinate": coordinate, "value": next(iter(constrained))})
    require(analysis.get("entailed_coordinates") == fixed, "wrong entailed answer coordinates")
    claimed = analysis.get("minimum_answer_certificate_in_support")
    minimum_size = None
    unique_support = list(dict.fromkeys(support))
    for size in range(len(unique_support) + 1):
        if any(len(answer_set(cases[i]["answer"] for i in
                              compatible_indices(cases, observed, subset))) == 1
               for subset in combinations(unique_support, size)):
            minimum_size = size
            break
    if minimum_size is None:
        require(claimed is None, "claimed certificate does not determine the answer")
    else:
        require(isinstance(claimed, list) and len(claimed) == minimum_size and
                len(set(claimed)) == len(claimed) and set(claimed) <= set(support),
                "claimed support certificate is not minimum or uses unacquired pixels")
        compatible = compatible_indices(cases, observed, claimed)
        require(len(answer_set(cases[i]["answer"] for i in compatible)) == 1,
                "claimed certificate does not determine the answer")


def case_records(spec, name, cases):
    """Read explicit observations or reconstruct the two supplied rendering families."""
    from model import json_value

    records = []
    expected = set()
    if spec["family"] == "tiles":
        orders = [(0,) * spec["n"]] if spec.get("orders") == "AB" else product((0, 1), repeat=spec["n"])
        expected = set(product(product((Fraction(5), Fraction(19, 4)), repeat=spec["n"]), orders))
    elif spec["family"] == "wires":
        expected = set(product(product((0, 1), repeat=2), repeat=spec["n"]))
    for c in cases:
        raster = c.raster.to_dict()
        if spec["family"] == "wires":
            if spec["question"] == "history":
                events = tuple(zip(c.source[::2], c.source[1::2]))
            else:
                events = tuple((a, a ^ b) for a, b in zip(c.layout, c.source))
            require(events in expected, "illegal or duplicate wire history")
            expected.remove(events)
            require(c.answer == c.source, "incorrect wire task target")
            w, h, cells = wire_cells(events)
            require((w, h, cells) == (raster["width"], raster["height"], raster["cells"]),
                    "wire raster differs from independent construction")
        elif spec["family"] == "tiles":
            require((c.source, c.layout) in expected, "illegal or duplicate tile case")
            expected.remove((c.source, c.layout))
            rects = area_rectangles(c.source, c.layout)
            n = spec["n"]
            areas = sweep_rectangles(rects, 8, n)
            require(c.answer == (areas["overlap_area"] == 0 and areas["gap_area"] == 0),
                    "tile answer differs from exact sweep")
            pitch = Fraction(1) if name == "coarse" else Fraction(1, 4)
            w, h, cells = area_cells(rects, n, pitch)
            require((w, h, cells, pitch) ==
                    (raster["width"], raster["height"], raster["cells"], c.raster.pitch),
                    "tile raster differs from independent construction")
        records.append({"source": json_value(c.source), "layout": json_value(c.layout),
                        "answer": json_value(c.answer), "raster": raster})
    require(not expected, "legal enumeration is incomplete")
    return records


def check_reader(claim, cases):
    width = cases[0]["raster"]["width"]
    require(claim["worlds"] == len(cases), "incorrect world count")
    require(claim["pixels"] == len(cases[0]["raster"]["cells"]), "incorrect pixel count")
    cost = claim["cost"]
    if cost == "infinity":
        pair = claim["ambiguity_pair"]
        require(isinstance(pair, list) and len(pair) == 2 and
                all(type(i) is int and 0 <= i < len(cases) for i in pair), "invalid collision indices")
        a, b = (cases[i] for i in pair)
        require(a["answer"] != b["answer"] and a["raster"] == b["raster"], "invalid collision")
        require(claim["policy"] is None, "a collision excludes a total reader")
    else:
        require(type(cost) is int and cost >= 0 and claim["ambiguity_pair"] is None,
                "invalid finite cost or contradictory collision")
        require(verify_policy(claim["policy"], cases, width) == cost, "incorrect policy cost")
        require(cost == 0 or not depth_feasible(cases, cost - 1), "a cheaper decision tree exists")


def verify(spec, report):
    from subject import parse

    modes, actual, bound, baseline = parse(spec)
    require((report["actual"], report["support_bound"], report["baseline"]) ==
            (actual, bound, baseline), "wrong experiment or observed case")
    require(set(report["modes"]) == set(modes), "missing or unknown acquisition mode")
    records = {name: case_records(spec, name, cases) for name, cases in modes.items()}
    for name, cases in records.items():
        require(report["cases"] == [{k: v for k, v in c.items() if k != "raster"} for c in cases],
                "wrong source, layout or target")
        out = report["modes"][name]
        raster = cases[actual]["raster"]
        require(out["raster"] == raster and out["scan_cost"] == len(raster["cells"]),
                "incorrect observation or acquisition charge")
        check_reader(out["reader"], cases)
        features = out["features"]
        signatures = discover_signatures(raster, bound)
        require(len(features) == len(signatures) and {feature_signature(f) for f in features} == signatures,
                "incomplete or duplicated geometric feature list")
        for f in features:
            verify_analysis(f, cases, actual)
        if baseline is not None and name != baseline:
            old = records[baseline]
            subset = [i for i, c in enumerate(old) if c["raster"] == old[actual]["raster"]]
            prior = len(old[actual]["raster"]["cells"])
            after = out["after_baseline"]
            require(after["possible_cases"] == subset and after["prior_samples"] == prior,
                    "incorrect retained information")
            check_reader(after["reader"], [cases[i] for i in subset])
            cost = after["reader"]["cost"]
            require(after["total_cost"] == ("infinity" if cost == "infinity" else prior + cost),
                    "incorrect total acquisition cost")
        else:
            require("after_baseline" not in out, "unexpected conditional reader")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    spec, report = (json.loads(path.read_text()) for path in (args.source, args.report))
    verify(spec, report)
    print(json.dumps({"verified": True, "modes": list(report["modes"]), "cases": len(report["cases"])}))
