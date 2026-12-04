"""Compare decisions and shared-witness explanations across complete rendered designs."""

from fractions import Fraction
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .witness_layouts import check_current_subject, dm, incidence, native_readings, read, write
else:
    from witness_layouts import check_current_subject, dm, incidence, native_readings, read, write


def direct_readings(view, brief, matrix):
    checked = {row["id"] for row in view.get("readings", []) if row["ok"]}
    rows = []
    for i, j in combinations(range(len(matrix)), 2):
        # Symmetry allows either duplicated entry in a direct adjacency display.
        evidence = [f"{brief['left'][a]} → {brief['right'][b]}" for a, b in ((i, j), (j, i))]
        visible = [site for site in evidence if site in checked]
        rows.append({"states": [f"s{i+1}", f"s{j+1}"], "related": bool(matrix[i][j]) if visible else None,
                     "direct_entries": visible, "visible_common_marks": []})
    return rows


def representations(cert):
    states = cert["source"]["states"]
    n = len(states)
    matrix = cert["source"]["matrix"]
    if not n:
        raise ValueError("The direct renderer needs a nonempty state axis.")
    left = [f"s{i+1}" for i in range(n)]
    right = [f"t{i+1}" for i in range(n)]
    yield "direct", "direct", [], {
        "kind": "relation", "left": left, "right": right,
        "pairs": [[left[i], right[j]] for i in range(n) for j in range(n) if matrix[i][j]]}
    candidates = cert["candidates"]
    minimum = cert["minimum_records"]
    families = [(f"minimum-{i}", "minimum", indices)
                for i, indices in enumerate(minimum["families"], 1) if indices]
    edges = [i for i, record in enumerate(candidates) if len(record["support"]) == 2]
    if len(edges) > minimum["value"]:
        families.append(("pair-witnesses", "larger", edges))
    for name, category, indices in families:
        supports = [candidates[i]["support"] for i in indices]
        # Check the larger family under the same decoder and optional exact-evidence task.
        counts = {}
        for support in supports:
            for pair in combinations(sorted(support), 2):
                counts[pair] = counts.get(pair, 0) + 1
        for i, j in combinations(range(n), 2):
            count = counts.get((i, j), 0)
            if bool(count) != bool(matrix[i][j]) or (cert["task"]["unique_evidence"] and count > 1):
                raise ValueError(f"Family {name} violates the shared-witness task at {states[i]}, {states[j]}.")
        yield name, category, supports, incidence(states, candidates, indices)


def rendered_layouts(folder, brief, resolution, order_by_support):
    def render(target, drawing):
        target.mkdir()
        write(target / "incidence.json", {**drawing, "resolution": resolution})
        dm("compare", target / "incidence.json", "--out", target / "gallery")
        return read(target / "gallery" / "report.json")["designs"]

    ordinary = render(folder, brief)
    for layout, view in ordinary.items():
        yield layout, view, folder, layout
    if order_by_support:
        positions = {left: i for i, left in enumerate(brief["left"])}
        supports = {right: [] for right in brief["right"]}
        for left, right in brief["pairs"]:
            supports[right].append(positions[left])
        def mean(right):
            rows = supports[right]
            return Fraction(sum(rows), len(rows)) if rows else len(positions)
        reordered = sorted(brief["right"], key=mean)
        if reordered != brief["right"] and reordered != list(reversed(brief["right"])):
            target = folder / "mean-order"
            result = render(target, {**brief, "right": reordered})
            yield "Mean source position", result["Listed order"], target, "Listed order"


def evaluate(cert, output, resolution, order_by_support):
    source = cert["source"]
    matrix = source["matrix"]
    truth = {(f"s{i+1}", f"s{j+1}"): bool(matrix[i][j])
             for i, j in combinations(range(len(matrix)), 2)}
    positive = sum(truth.values())
    families, designs = {}, {}
    for rep, kind, supports, brief in representations(cert):
        folder = output / rep
        families[rep] = {"category": kind, "gallery": f"{rep}/gallery/index.html",
                         "witness_supports": [[source["states"][i] for i in support] for support in supports]}
        for layout, view, target, panel in rendered_layouts(folder, brief, resolution, order_by_support):
            rows = (direct_readings(view, brief, matrix) if kind == "direct"
                    else native_readings(view, brief, matrix)["source_pairs"])
            supported = view["status"] == "supported"
            for row in rows:
                value = row["related"]
                if value is None:
                    row["reading_premises"] = None
                elif kind == "direct":
                    row["reading_premises"] = 1
                else:
                    row["reading_premises"] = 2 if value else len(supports)
                if row["related"] is not None and row["related"] != truth[tuple(row["states"])]:
                    raise ValueError("The display returned the wrong source judgment.")
            yes = sum(row["related"] is True for row in rows)
            no = sum(row["related"] is False for row in rows)
            explained = sum(bool(row["visible_common_marks"]) for row in rows)
            complete = supported and yes + no == len(truth)
            designs[f"{rep}/{layout}"] = {
                "representation": rep, "gallery": str((target / "gallery/index.html").relative_to(output)),
                "panel": panel, "status": view["status"], "source_pairs": rows,
                "positive_decisions": yes, "negative_decisions": no, "witnessed_positives": explained,
                "decision_complete": complete, "shared_witness_complete": complete and explained == positive,
                "worst_reading_premises": max((row["reading_premises"] for row in rows
                                               if row["related"] is not None), default=0),
                "incidental_events": view["metrics"].get("incidental_events"),
                "inspection_sites": view["metrics"].get("inspection_sites")}
    frontiers = {}
    for task in ("decision", "shared_witness"):
        eligible = {name: (row["incidental_events"], row["inspection_sites"], row["worst_reading_premises"])
                    for name, row in designs.items() if row[f"{task}_complete"]}
        frontier = [name for name, cost in eligible.items()
                    if not any(other != cost and all(a <= b for a, b in zip(other, cost))
                               for other in eligible.values())]
        baseline = {cost for name, cost in eligible.items()
                    if families[designs[name]["representation"]]["category"] != "larger"}
        gains = [name for name in frontier if eligible[name] not in baseline]
        frontiers[task] = {"adequate_designs": list(eligible), "nondominated": frontier,
                           "tradeoffs_lost_without_larger_families": gains}
    return {"resolution": resolution,
            "scope": {"representations": "direct symmetric table, all minimum covers, and the distinct pair supports",
                      "layouts": "listed and reversed right axes with straight segments, and a dot matrix",
                      "additional_order": "mean incident source-row position" if order_by_support else None,
                      "queries": "all unordered pairs of distinct named states; the diagonal is false by the source law",
                      "pareto_costs": ["incidental_events", "inspection_sites", "worst_reading_premises"],
                      "eligibility": "every source query decided; shared_witness also needs a visible common mark for every yes"},
            "states": {f"s{i+1}": v for i, v in enumerate(source["states"])},
            "direct_column_states": {f"t{i+1}": v for i, v in enumerate(source["states"])},
            "positive_pairs": positive, "negative_pairs": len(truth) - positive,
            "representations": families, "designs": designs, "frontiers": frontiers}


def compare(brief_path, output, resolution, bundle=None, order_by_support=False):
    if output.exists():
        raise ValueError("Choose a new output directory.")
    if brief_path is not None:
        raw = read(brief_path)
        if (not isinstance(raw, dict) or not isinstance(raw.get("subject"), dict)
                or raw["subject"].get("kind") != "symmetric_irreflexive_relation"
                or not isinstance(raw.get("task"), dict)
                or raw["task"].get("kind") != "derive_auxiliary_objects"):
            raise ValueError("Supply a symmetric_irreflexive_relation and derive_auxiliary_objects task.")
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "comparison"
        stage.mkdir()
        if bundle is None:
            design = stage / "source-design"
            dm("design", brief_path, "--portable", "--out", design)
        else:
            design = bundle / "design"
        dm("check", "auxiliary_objects", design / "brief.json", design)
        cert = read(design / "certificate.json")
        if cert["source"]["signature"] != "symmetric_irreflexive_relation":
            raise ValueError("The saved bundle must describe a symmetric irreflexive relation.")
        if bundle is not None and brief_path is not None:
            check_current_subject(cert["source"], brief_path)
        report = evaluate(cert, stage, resolution, order_by_support)
        write(stage / "comparison.json", report)
        stage.rename(output)
    return report


def describe(report, output):
    print(f"Compared {len(report['designs'])} drawings on {report['positive_pairs']} positive "
          f"and {report['negative_pairs']} negative source pairs.")
    for task, frontier in report["frontiers"].items():
        print(f"{task}: {', '.join(frontier['nondominated']) or 'no fully adequate design'}")
        print("  Trade-offs lost without larger families: "
              + (", ".join(frontier["tradeoffs_lost_without_larger_families"]) or "none among these designs"))
    print(output / "comparison.json")
