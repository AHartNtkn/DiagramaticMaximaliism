"""Exact scene-only spatial metrics and standalone inspectable SVG output.

``measure`` reads coordinates, site roles, cell values, edges, regions and pane
membership only.  It does not inspect the mathematical input or infer laws.
Its input is the validated geometry grammar documented in CONTRACT.md.

Regions are finite unions of closed, positive-area axis-aligned rectangles.
The rectangles of one region have disjoint interiors.  Consequently union
area is a sum, intersection area is a sum over rectangle pairs, and inclusion
is exactly tested by equality of intersection and smaller-region area.  The
sets are closed and each equals the closure of its interior, so an uncovered
point cannot be an area-zero exception to this inclusion test.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from html import escape
from itertools import combinations
import json


def _json(value):
    """JSON equality retains the distinctions true/1 and false/0."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on_segment(point, a, b):
    return (_orient(a, b, point) == 0
            and min(a[0], b[0]) <= point[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= point[1] <= max(a[1], b[1]))


def _proper_cross(a, b, c, d):
    return (_orient(a, b, c) * _orient(a, b, d) < 0
            and _orient(c, d, a) * _orient(c, d, b) < 0)


def _area(tiles):
    return sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in tiles)


def _intersection_area(left, right):
    return sum(max(0, min(a[2], b[2]) - max(a[0], b[0]))
               * max(0, min(a[3], b[3]) - max(a[1], b[1]))
               for a in left for b in right)


def _hull_twice_area(tiles):
    points = sorted({(x, y) for x0, y0, x1, y1 in tiles
                     for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1))})
    if len(points) < 3:
        return 0
    lower, upper = [], []
    for point in points:
        while len(lower) >= 2 and _orient(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) >= 2 and _orient(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    hull = lower[:-1] + upper[:-1]
    return abs(sum(a[0] * b[1] - a[1] * b[0]
                   for a, b in zip(hull, hull[1:] + hull[:1])))


def _matching_sites(sites, transform):
    return sum(min(count, sites.get((*transform(x, y), decoration), 0))
               for (x, y, decoration), count in sites.items())


def _pane_metrics(pane, nodes, cells):
    raw_sites = [(nodes[tuple(key)], ("node", _json(key[0]))) for key in pane["nodes"]]
    raw_sites.extend((cells[tuple(key)], ("cell", _json(key[0]), _json(cells[tuple(key)]["value"])))
                     for key in pane["cells"])
    alignment = sum(a["x"] == b["x"] or a["y"] == b["y"]
                    for (a, _), (b, _) in combinations(raw_sites, 2))
    if not raw_sites:
        return alignment, 0, 0

    # Doubled coordinates keep all four central reflections exact, including
    # diagonal reflections whose images have half-integer ordinary coordinates.
    sites = Counter((2 * site["x"], 2 * site["y"], decoration)
                    for site, decoration in raw_sites)
    center_x2 = min(site["x"] for site, _ in raw_sites) + max(site["x"] for site, _ in raw_sites)
    center_y2 = min(site["y"] for site, _ in raw_sites) + max(site["y"] for site, _ in raw_sites)
    reflections = (
        lambda x, y: (2 * center_x2 - x, y),
        lambda x, y: (x, 2 * center_y2 - y),
        lambda x, y: (center_x2 + y - center_y2, center_y2 + x - center_x2),
        lambda x, y: (center_x2 - y + center_y2, center_y2 - x + center_x2),
    )
    reflection = max(_matching_sites(sites, transform) for transform in reflections)

    by_decoration = defaultdict(list)
    for x, y, decoration in sites:
        by_decoration[decoration].append((x, y))
    # A translation with any match is a difference of equally decorated sites;
    # differences between unlike decorations cannot improve the maximum.
    vectors = {(b[0] - a[0], b[1] - a[1])
               for positions in by_decoration.values()
               for a in positions for b in positions if a != b}
    translation = max((_matching_sites(sites, lambda x, y, dx=dx, dy=dy: (x + dx, y + dy))
                       for dx, dy in vectors), default=0)
    return alignment, reflection, translation


def measure(g):
    """Return the eleven exact geometry metrics, with no raw-table access.

    Proper crossings require two nonincident edges meeting transversely in
    both relative interiors.  A node-edge hit uses node identity, not equality
    of coordinates, to exclude the two declared endpoints.  Region enclosure
    is strict set inclusion and excludes empty regions.  Reflection and
    translation counts are decorated multiset matches, not automorphisms.
    """
    nodes = {tuple(node["key"]): node for node in g["nodes"]}
    cells = {tuple(cell["key"]): cell for cell in g["cells"]}
    positions = {key: (node["x"], node["y"]) for key, node in nodes.items()}
    ends = [(tuple(edge["a"]), tuple(edge["b"])) for edge in g["edges"]]
    bad_edges = set()
    crossings, hits = 0, 0
    for (i, (a, b)), (j, (c, d)) in combinations(enumerate(ends), 2):
        if {a, b}.isdisjoint((c, d)) and _proper_cross(positions[a], positions[b], positions[c], positions[d]):
            crossings += 1
            bad_edges.update((i, j))
    for index, (a, b) in enumerate(ends):
        for key, point in positions.items():
            if key not in (a, b) and _on_segment(point, positions[a], positions[b]):
                hits += 1
                bad_edges.add(index)

    all_sites = g["nodes"] + g["cells"]
    coincidence_counts = Counter((site["x"], site["y"]) for site in all_sites)
    coincidences = sum(count * (count - 1) // 2 for count in coincidence_counts.values())

    nonempty = [region["tiles"] for region in g["regions"] if region["tiles"]]
    areas = [_area(tiles) for tiles in nonempty]
    enclosure = sum(areas[i] < areas[j] and _intersection_area(left, right) == areas[i]
                    for i, left in enumerate(nonempty) for j, right in enumerate(nonempty) if i != j)
    convex, compactness = 0, Fraction(0)
    for tiles, area in zip(nonempty, areas):
        hull2 = _hull_twice_area(tiles)
        convex += area * 2 == hull2
        compactness += Fraction(area * 2, hull2)

    alignment = reflection = translation = 0
    for pane in g["panes"]:
        pane_alignment, pane_reflection, pane_translation = _pane_metrics(pane, nodes, cells)
        alignment += pane_alignment
        reflection += pane_reflection
        translation += pane_translation

    parent = {key: key for key in nodes}

    def representative(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for index, (a, b) in enumerate(ends):
        if index not in bad_edges:
            parent[representative(a)] = representative(b)
    reach_sizes = Counter(representative(key) for key in nodes)
    reach = sum(count * (count - 1) // 2 for count in reach_sizes.values())
    return {
        "marks": len(all_sites) + len(ends) + sum(len(region["tiles"]) for region in g["regions"]),
        "proper_crossings": crossings,
        "node_edge_hits": hits,
        "coincidences": coincidences,
        "enclosure_pairs": enclosure,
        "convex_regions": convex,
        "compactness_sum": [compactness.numerator, compactness.denominator],
        "grid_alignment_pairs": alignment,
        "reflection_matches": reflection,
        "translation_matches": translation,
        "crossing_free_reach_pairs": reach,
    }


def _element(maps, sort, value):
    if type(sort) is int and type(value) is int:
        elements = maps.get("elements", [])
        if 0 <= sort < len(elements) and 0 <= value < len(elements[sort]):
            return str(elements[sort][value])
    return str(value)


def _symbol(maps, field, index):
    values = maps.get(field, [])
    if type(index) is int and 0 <= index < len(values):
        return str(values[index])
    return str(index)


def _operation_key(key, S):
    role = key[0] if key else None
    if role in ("op", "opcell", "application", "res") and len(key) >= 2:
        index, arguments, direct = key[1], key[2:], True
    elif role in ("factor", "factorcell") and len(key) >= 3:
        index, arguments, direct = key[2], key[3:], False
    elif role in ("quotient", "quotientcell", "q") and len(key) >= 2:
        index, arguments, direct = key[1], key[2:], False
    else:
        return None
    operations = S.get("operations", [])
    if type(index) is not int or not 0 <= index < len(operations):
        return None
    return index, operations[index], arguments, direct


def label_key(key, maps, S, scene):
    """Attach names to an existing key; unknown key grammars remain explicit."""
    if not key:
        return "[]"
    if key[0] == "element" and len(key) == 3:
        return _element(maps, key[1], key[2])
    code = scene.get("code", scene.get("data", {}))
    if key[0] in ("L", "C"):
        return _element(maps, code.get("sort"), key[-1])
    if key[0] == "class" and len(key) == 2:
        return "Q" + str(key[1])
    if key[0] == "site" and len(key) == 2:
        return "site " + str(key[1])
    if key[0] == "class_of" and len(key) == 2:
        sorts = code.get("sorts", [])
        return "class(" + _element(maps, sorts[0] if sorts else None, key[1]) + ")"
    if key[0] == "generator" and len(key) == 3:
        sorts = code.get("sorts", [])
        return "generator(" + _element(maps, sorts[1] if len(sorts) > 1 else None, key[1]) + ", Q" + str(key[2]) + ")"
    if key[0] == "flag" and len(key) == 2:
        return "flag " + str(key[1])
    if key[0] in ("vertex", "row", "column") and len(key) >= 2:
        relation = code.get("relation")
        relations = S.get("relations", [])
        if type(relation) is int and 0 <= relation < len(relations):
            sorts = relations[relation].get("sorts", [])
            position = 1 if key[0] == "column" else 0
            if position < len(sorts):
                return _element(maps, sorts[position], key[1])
    parsed = _operation_key(key, S)
    if parsed is not None:
        index, operation, arguments, direct = parsed
        labels = [_element(maps, sort, value) if direct else str(value)
                  for sort, value in zip(operation.get("inputs", []), arguments)]
        labels.extend(str(value) for value in arguments[len(labels):])
        prefix = "" if direct else ":".join(map(str, key[:len(key) - len(arguments) - 1])) + " / "
        return prefix + _symbol(maps, "operations", index) + "(" + ", ".join(labels) + ")"
    return ":".join(map(str, key))


def label_value(cell, maps, S, scene):
    value = cell["value"]
    if value is None:
        return "⊥"
    if type(value) is bool:
        return "true" if value else "false"
    if cell["key"][0] in ("q", "class_of"):
        return "Q" + str(value)
    if cell["key"][0] == "res":
        return str(value)
    parsed = _operation_key(cell["key"], S)
    if parsed is not None and parsed[3]:
        return _element(maps, parsed[1].get("output"), value)
    return str(value)


def _axis_label(group, all_cells, axis, maps, S, scene):
    sample = group[0]
    key = sample["key"]
    code = scene.get("code", scene.get("data", {}))
    if key[0] == "relation" and len(key) == 4:
        relations = S.get("relations", [])
        if type(key[1]) is int and 0 <= key[1] < len(relations):
            position = 0 if axis == "row" else 1
            return _element(maps, relations[key[1]]["sorts"][position], key[position + 2])
    if key[0] in ("bit", "distance") and len(key) == 3:
        if axis == "column" and key[0] == "bit":
            return "b" + str(key[2])
        return _element(maps, code.get("sort"), key[1 if axis == "row" else 2])
    if key[0] == "generator" and len(key) == 3:
        if axis == "column":
            return "Q" + str(key[2])
        sorts = code.get("sorts", [])
        return _element(maps, sorts[1] if len(sorts) > 1 else None, key[1])
    if key[0] == "class_of" and axis == "column":
        sorts = code.get("sorts", [])
        return _element(maps, sorts[0] if sorts else None, key[1])
    if key[0] == "flag" and axis == "row":
        return "true" if sample["value"] else "false"
    parsed = _operation_key(sample["key"], S)
    if parsed is not None:
        _, operation, arguments, direct = parsed
        selected = arguments[:1] if axis == "row" else arguments[1:]
        sorts = operation.get("inputs", [])
        selected_sorts = sorts[:1] if axis == "row" else sorts[1:]
        labels = [_element(maps, sort, value) if direct else str(value)
                  for sort, value in zip(selected_sorts, selected)]
        labels.extend(str(value) for value in selected[len(labels):])
        return ",".join(labels) if labels else "()"
    length = min(len(cell["key"]) for cell in all_cells)
    indices = [i for i in range(1, length)
               if len({_json(cell["key"][i]) for cell in group}) == 1
               and len({_json(cell["key"][i]) for cell in all_cells}) > 1]
    if indices:
        return ":".join(str(sample["key"][i]) for i in indices)
    coordinate = "y" if axis == "row" else "x"
    return coordinate + "=" + str(sample[coordinate])


def _number(value):
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return str(value.numerator)
        # Renderer fractions are half-integer midpoints only.
        if value.denominator == 2:
            sign = "-" if value < 0 else ""
            quotient, remainder = divmod(abs(value.numerator), 2)
            return sign + str(quotient) + (".5" if remainder else "")
        raise ValueError("SVG coordinate is not an integer or half-integer")
    return str(value)


def render_svg(scene, maps, S):
    """Render every declared mark, with exact coordinates and attached labels.

    No node, cell, edge or tile is omitted.  Decorations are typography only:
    the embedded JSON is the complete geometry used by the metric evaluator.
    Edges use their own declared ``directed`` flag, never a substrate name.
    """
    g = scene["geometry"]
    node_by_key = {tuple(node["key"]): node for node in g["nodes"]}
    cell_by_key = {tuple(cell["key"]): cell for cell in g["cells"]}
    sites = g["nodes"] + g["cells"]
    points = [(site["x"], site["y"]) for site in sites]
    points.extend((x, y) for region in g["regions"] for x0, y0, x1, y1 in region["tiles"]
                  for x, y in ((x0, y0), (x1, y1)))
    if not points:
        points = [(0, 0), (280, 100)]
    texts = []

    def text(x, y, value, *, anchor="start", size=10, axis=None, tooltip=None, rotate=None,
             color="#1e293b"):
        texts.append({"x": x, "y": y, "value": str(value), "anchor": anchor,
                      "size": size, "axis": axis, "tooltip": tooltip, "rotate": rotate,
                      "color": color})

    for node in g["nodes"]:
        key = node["key"]
        if key[0] in ("L", "C"):
            stage = key[2] if key[0] == "L" else key[3]
            final_stage = 1 if key[0] == "L" else 2
            if stage == 0:
                text(node["x"] - 12, node["y"] + 4, label_key(key, maps, S, scene),
                     anchor="end", tooltip=_json(node))
            elif stage == final_stage:
                text(node["x"] + 12, node["y"] + 4, label_key(key, maps, S, scene),
                     tooltip=_json(node))
            else:
                text(node["x"], node["y"] - 10, label_key(key, maps, S, scene),
                     anchor="middle", size=9, tooltip=_json(node))
        else:
            text(node["x"] + 12, node["y"] + 4, label_key(key, maps, S, scene),
                 tooltip=_json(node))
    for pane in g["panes"]:
        pane_cells = [cell_by_key[tuple(key)] for key in pane["cells"]]
        pane_sites = [node_by_key[tuple(key)] for key in pane["nodes"]] + pane_cells
        if not pane_sites:
            continue
        xmin = min(site["x"] for site in pane_sites)
        ymin = min(site["y"] for site in pane_sites)
        heading = ":".join(map(str, pane["key"]))
        code = scene.get("code", scene.get("data", {}))
        if pane["key"][0] == "translation":
            heading = "L(" + _element(maps, code.get("sort"), pane["key"][1]) + ")"
        elif pane["key"][0] == "compose":
            heading = "L(" + _element(maps, code.get("sort"), pane["key"][1]) + ") ∘ L(" + _element(maps, code.get("sort"), pane["key"][2]) + ")"
        operation_indices = {parsed[0] for cell in pane_cells
                             if (parsed := _operation_key(cell["key"], S)) is not None}
        if operation_indices:
            heading += " · " + ", ".join(_symbol(maps, "operations", index)
                                         for index in sorted(operation_indices))
        text(xmin, ymin - 66, heading, size=12,
             tooltip=_json(pane))
        if pane["key"][0] in ("translation", "compose"):
            stage_index = 2 if pane["key"][0] == "translation" else 3
            stage_names = ("input", "output") if stage_index == 2 else ("start", "via", "end")
            stage_nodes = [node_by_key[tuple(key)] for key in pane["nodes"]]
            for stage, name in enumerate(stage_names):
                selected = [node for node in stage_nodes if node["key"][stage_index] == stage]
                if selected:
                    text(selected[0]["x"], ymin - 32, name, anchor="middle", size=8)
        if pane_cells:
            table_xmin = min(cell["x"] for cell in pane_cells)
            table_ymin = min(cell["y"] for cell in pane_cells)
            for coordinate, axis, offset in (("y", "row", 22), ("x", "column", 24)):
                groups = defaultdict(list)
                for cell in pane_cells:
                    groups[cell[coordinate]].append(cell)
                for position, group in sorted(groups.items()):
                    label = _axis_label(group, pane_cells, axis, maps, S, scene)
                    tooltip = _json({"axis": axis, "coordinate": position,
                                     "keys": [cell["key"] for cell in group]})
                    if axis == "row":
                        text(table_xmin - offset, position + 3, label, anchor="end",
                             size=9, axis=axis, tooltip=tooltip)
                    else:
                        text(position, table_ymin - offset, label, size=9,
                             axis=axis, tooltip=tooltip, rotate=-40)
    palette = ("#2563eb", "#a21caf", "#0f766e", "#c2410c", "#6d28d9", "#4d7c0f")
    if g["regions"]:
        legend_x = max(x for x, _ in points) + 100
        legend_y = min(y for _, y in points)
        text(legend_x, legend_y - 18, "Regions", size=12)
        for index, region in enumerate(g["regions"]):
            label = ":".join(map(str, region["key"])) + (" (empty)" if not region["tiles"] else "")
            text(legend_x, legend_y + index * 17, label, size=10,
                 tooltip=_json(region), color=palette[index % len(palette)])
    for cell in g["cells"]:
        text(cell["x"], cell["y"] + 3, label_value(cell, maps, S, scene),
             anchor="middle", size=9, tooltip=_json(cell))

    # Conservative text bounds keep labels and negative scene coordinates in
    # the viewBox.  Geometry coordinates themselves are never relocated.
    bounds = list(points)
    for item in texts:
        length = len(item["value"]) * item["size"] * 3 // 4 + 6
        x, y = item["x"], item["y"]
        if item["rotate"] is not None:
            bounds.extend(((x - length, y - length), (x + length, y + item["size"])))
        else:
            left = x - length if item["anchor"] == "end" else x - length // 2 if item["anchor"] == "middle" else x
            bounds.extend(((left, y - item["size"]), (left + length, y + item["size"])))
    minx, miny = min(x for x, _ in bounds) - 28, min(y for _, y in bounds) - 58
    maxx, maxy = max(x for x, _ in bounds) + 28, max(y for _, y in bounds) + 28
    title = str(scene.get("substrate", "Finite structure"))
    width = max(320, maxx - minx, len(title) * 10 + 56)
    height = max(180, maxy - miny)
    metadata = _json({"geometry": g, "scene_id": scene.get("id"), "substrate": scene.get("substrate")})
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="{minx} {miny} {width} {height}" role="img">',
        f'<title>{escape(title)}</title>',
        '<desc>Every declared node, cell, edge and region tile is rendered. '
        'Labels and tooltips identify exact keys and values. Directed edges carry midpoint arrows.</desc>',
        f'<metadata>{escape(metadata)}</metadata>',
        '<defs><marker id="direction-arrow" viewBox="0 0 8 8" markerWidth="8" markerHeight="8" '
        'refX="4" refY="4" orient="auto" markerUnits="userSpaceOnUse">'
        '<path d="M0,0 L8,4 L0,8 Z" fill="#475569"/></marker></defs>',
        f'<rect x="{minx}" y="{miny}" width="{width}" height="{height}" fill="white"/>',
        f'<text x="{minx + 20}" y="{miny + 27}" font-family="sans-serif" font-size="17" '
        f'font-weight="600" fill="#0f172a">{escape(title)}</text>',
    ]
    for index, region in enumerate(g["regions"]):
        color = palette[index % len(palette)]
        for tile_index, (x0, y0, x1, y1) in enumerate(region["tiles"]):
            tooltip = _json({"key": region["key"], "tile": tile_index,
                             "bounds": [x0, y0, x1, y1], "members": region["members"]})
            parts.append(f'<rect data-mark="region-tile" data-key="{escape(_json(region["key"]), quote=True)}" '
                         f'x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" '
                         f'fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-opacity="0.7" '
                         f'stroke-width="1.4"><title>{escape(tooltip)}</title></rect>')
    for edge in g["edges"]:
        a, b = node_by_key[tuple(edge["a"])], node_by_key[tuple(edge["b"])]
        tooltip = escape(_json(edge))
        if edge["directed"]:
            mx, my = Fraction(a["x"] + b["x"], 2), Fraction(a["y"] + b["y"], 2)
            path = f'M {a["x"]} {a["y"]} L {_number(mx)} {_number(my)} L {b["x"]} {b["y"]}'
            parts.append(f'<path data-mark="edge" d="{path}" fill="none" stroke="#64748b" '
                         f'stroke-width="1.5" marker-mid="url(#direction-arrow)"><title>{tooltip}</title></path>')
        else:
            parts.append(f'<line data-mark="edge" x1="{a["x"]}" y1="{a["y"]}" '
                         f'x2="{b["x"]}" y2="{b["y"]}" stroke="#64748b" stroke-width="1.5">'
                         f'<title>{tooltip}</title></line>')
    for cell in g["cells"]:
        value = cell["value"]
        fill = "#ccfbf1" if value is True else "#f1f5f9" if value is not None else "#fff7ed"
        parts.append(f'<rect data-mark="cell" data-key="{escape(_json(cell["key"]), quote=True)}" '
                     f'x="{cell["x"] - 16}" y="{cell["y"] - 12}" width="32" height="24" '
                     f'rx="2" fill="{fill}" stroke="#94a3b8"><title>{escape(_json(cell))}</title></rect>')
    for node in g["nodes"]:
        parts.append(f'<circle data-mark="node" data-key="{escape(_json(node["key"]), quote=True)}" '
                     f'cx="{node["x"]}" cy="{node["y"]}" r="7" fill="#0f766e" stroke="white" '
                     f'stroke-width="1.5"><title>{escape(_json(node))}</title></circle>')
    for item in texts:
        attributes = f'x="{item["x"]}" y="{item["y"]}" text-anchor="{item["anchor"]}" '
        attributes += f'font-family="monospace" font-size="{item["size"]}" fill="{item["color"]}"'
        if item["axis"]:
            attributes += f' data-axis="{item["axis"]}"'
        if item["rotate"] is not None:
            attributes += f' transform="rotate({item["rotate"]} {item["x"]} {item["y"]})"'
        tooltip = "" if item["tooltip"] is None else "<title>" + escape(item["tooltip"]) + "</title>"
        parts.append(f'<text {attributes}>{tooltip}{escape(item["value"])}</text>')
    parts.append("</svg>")
    return "\n".join(parts)
