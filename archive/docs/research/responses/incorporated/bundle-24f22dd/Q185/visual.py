"""Reusable exact scene renderer, visible-SVG parser, and geometric reader.

The scene and reader grammars are independent of native subjects.  Owner strings
are used only to select glyphs; no geometric predicate branches on an ID.  All
marks of one selected owner denote their union.  A polygon is a simple closed
polygon in the supplied cyclic order; concave polygons are triangulated exactly.

SVG glyph coordinates are integers obtained from one common rational affine
calibration.  The calibration, owner names, and reader program are visibly
printed and are read back.  No hidden geometric/native-answer metadata is used.
Point dots denote their centres and segment strokes denote their centre lines.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from html import escape
from itertools import combinations
import json
from math import ceil, gcd
from pathlib import Path
import re
import textwrap
import xml.etree.ElementTree as ET

from geometry import (
    area as convex_area, canonical_region, common_dimension, contains,
    contains_region_point, convex_dimension, convex_hull, determinant,
    edges, intersect_all, intersect_convex, intersect_regions,
    intersect_segments, orientation, point, rational, rectangle,
    region_dimension, union_regions,
)

LIMITS = {
    "marks": 32, "pieces_per_mark": 32, "vertices": 512,
    "reader_nodes": 256, "reader_depth": 24, "query_owners": 32,
    "coordinate_numerator": 10**9, "coordinate_denominator": 10**9,
    "svg_bytes": 2_000_000, "area_subproblems": 100_000,
}
PALETTE = ("#2563eb", "#dc2626", "#059669", "#9333ea", "#ea580c",
           "#0891b2", "#be185d", "#4d7c0f", "#4338ca", "#a16207")
XMLNS = "http://www.w3.org/2000/svg"


class SceneError(ValueError):
    pass


class _PositiveInfinity:
    def __repr__(self):
        return "+infinity"


INFINITY = _PositiveInfinity()


def _check_coordinate(value):
    result = rational(value)
    if abs(result.numerator) > LIMITS["coordinate_numerator"] or result.denominator > LIMITS["coordinate_denominator"]:
        raise SceneError("Coordinate exceeds the declared rational bound")
    return result


def _check_point(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise SceneError("A point must have exactly two rational coordinates")
    return _check_coordinate(value[0]), _check_coordinate(value[1])


def _name(value, field):
    if not isinstance(value, str) or not value or len(value) > 96 or any(ord(c) < 32 for c in value):
        raise SceneError(f"Invalid {field}")
    return value


def _polygon_vertices(vertices):
    values = tuple(_check_point(p) for p in vertices)
    if len(values) > 1 and values[0] == values[-1]:
        values = values[:-1]
    if len(values) < 3 or len(set(values)) != len(values):
        raise SceneError("A polygon needs at least three distinct cyclic vertices")
    boundary = tuple(zip(values, values[1:] + values[:1]))
    for i, (a, b) in enumerate(boundary):
        for j in range(i + 1, len(boundary)):
            c, d = boundary[j]
            overlap = intersect_segments(a, b, c, d)
            adjacent = j == i + 1 or (i == 0 and j == len(boundary) - 1)
            if adjacent:
                common = set((a, b)) & set((c, d))
                if len(common) != 1 or overlap != (next(iter(common)),):
                    raise SceneError("Adjacent polygon edges overlap or fail to meet once")
            elif overlap:
                raise SceneError("A polygon must be simple, without nonadjacent edge crossings")
    signed = sum((determinant(a, b) for a, b in boundary), Fraction(0))
    if not signed:
        raise SceneError("A polygon must have positive area")
    return values if signed > 0 else tuple(reversed(values))


def triangulate(vertices):
    """Exact ear clipping for a simple planar polygon; no hull filling."""
    active = list(_polygon_vertices(vertices))
    changed = True
    while changed and len(active) > 3:
        changed = False
        for i in range(len(active)):
            if orientation(active[i - 1], active[i], active[(i + 1) % len(active)]) == 0:
                del active[i]
                changed = True
                break
    result = []
    while len(active) > 3:
        for i in range(len(active)):
            a, b, c = active[i - 1], active[i], active[(i + 1) % len(active)]
            if orientation(a, b, c) <= 0:
                continue
            triangle = convex_hull((a, b, c))
            excluded = {(i - 1) % len(active), i, (i + 1) % len(active)}
            if any(contains(triangle, p) for j, p in enumerate(active) if j not in excluded):
                continue
            result.append(triangle)
            del active[i]
            break
        else:
            raise SceneError("No valid ear found in the supplied polygon")
    result.append(convex_hull(active))
    return canonical_region(result)


def piece_region(piece):
    if not isinstance(piece, dict):
        raise SceneError("Each primitive must be a dictionary")
    kind = piece.get("kind")
    if kind == "point":
        return ((_check_point(piece["at"]),),)
    if kind == "segment":
        return (convex_hull((_check_point(piece["from"]), _check_point(piece["to"]))),)
    if kind == "rect":
        bounds = piece["bounds"]
        if len(bounds) != 4:
            raise SceneError("A rectangle needs four bounds")
        return (rectangle(*(_check_coordinate(v) for v in bounds)),)
    if kind == "polygon":
        return triangulate(piece["vertices"])
    raise SceneError(f"Unknown primitive kind: {kind!r}")


def _piece_vertices(piece):
    kind = piece["kind"]
    if kind == "point":
        return (_check_point(piece["at"]),)
    if kind == "segment":
        return (_check_point(piece["from"]), _check_point(piece["to"]))
    if kind == "rect":
        return rectangle(*(rational(v) for v in piece["bounds"]))
    return tuple(_check_point(v) for v in piece["vertices"])


def validate_reader(reader):
    unary = {"common", "union", "hull", "dimension", "area", "span_x", "span_y",
             "len", "not", "first", "last", "project_x", "project_y", "connected"}
    binary = {"ge", "gt", "eq", "le", "lt", "intersects", "contains", "touches"}
    loops = {"all_pairs", "any_pairs", "all_marks", "any_marks"}
    environments = {"selected", "pair", "one"}
    count = 0

    def visit(node, depth):
        nonlocal count
        count += 1
        if count > LIMITS["reader_nodes"] or depth > LIMITS["reader_depth"]:
            raise SceneError("Reader exceeds the declared syntax bound")
        if type(node) in (int, bool):
            return
        if isinstance(node, str):
            if node not in environments:
                raise SceneError("Strings in a reader may only name generic environments")
            return
        if not isinstance(node, (list, tuple)) or not node or not isinstance(node[0], str):
            raise SceneError("Reader expressions must be constants, environments, or operation arrays")
        operation, arguments = node[0], node[1:]
        if operation in environments:
            valid = len(arguments) == 0
        elif operation in unary:
            valid = len(arguments) == 1
        elif operation in binary:
            valid = len(arguments) == 2
        elif operation in loops:
            valid = len(arguments) in (1, 2)
        elif operation in ("and", "or"):
            valid = True
        else:
            valid = False
        if not valid:
            raise SceneError(f"Unknown operation or wrong arity: {operation!r}")
        for argument in arguments:
            visit(argument, depth + 1)

    visit(reader, 0)
    return count


def validate_scene(scene):
    if not isinstance(scene, dict) or not isinstance(scene.get("marks"), list):
        raise SceneError("A scene must supply a mark list")
    if len(scene["marks"]) > LIMITS["marks"]:
        raise SceneError("Too many marks")
    mark_ids, owners, vertices = set(), set(), 0
    for mark in scene["marks"]:
        identifier, owner = _name(mark["id"], "mark id"), _name(mark["owner"], "owner")
        if identifier in mark_ids:
            raise SceneError("Mark IDs must be distinct")
        mark_ids.add(identifier)
        owners.add(owner)
        pieces = mark["pieces"]
        if not isinstance(pieces, list) or len(pieces) > LIMITS["pieces_per_mark"]:
            raise SceneError("Invalid primitive list")
        for piece in pieces:
            piece_region(piece)
            vertices += len(_piece_vertices(piece))
    for witness in scene.get("witness_points", []):
        _name(witness["id"], "witness id")
        if "label" in witness:
            _name(witness["label"], "witness label")
        _check_point(witness["at"])
        vertices += 1
    if vertices > LIMITS["vertices"]:
        raise SceneError("Too many primitive vertices")
    nodes = validate_reader(scene["reader"])
    return {"marks": len(mark_ids), "owners": len(owners), "vertices": vertices, "reader_nodes": nodes}


def scene_regions(scene):
    """Aggregate by visible owner; names are never interpreted mathematically."""
    validate_scene(scene)
    result = {}
    for mark in scene["marks"]:
        value = union_regions(*(piece_region(piece) for piece in mark["pieces"]))
        result[mark["owner"]] = union_regions(result.get(mark["owner"], ()), value)
    return result


class ExactMeasure:
    """Union area by recursive inclusion/exclusion, with exact memoization."""
    def __init__(self):
        self.count = 0
        self.cache = {}

    def _area(self, pieces):
        if pieces in self.cache:
            return self.cache[pieces]
        self.count += 1
        if self.count > LIMITS["area_subproblems"]:
            raise SceneError("Exact area exceeded its declared subproblem budget")
        if not pieces:
            return Fraction(0)
        last, rest = pieces[-1], pieces[:-1]
        intersections = canonical_region(intersect_convex(last, p) for p in rest)
        intersections = tuple(p for p in intersections if convex_dimension(p) == 2)
        result = convex_area(last) + self._area(rest) - self._area(intersections)
        self.cache[pieces] = result
        return result

    def area(self, value):
        if value is None:
            return INFINITY
        pieces = tuple(p for p in canonical_region(value) if convex_dimension(p) == 2)
        return self._area(pieces)


def union_area(value):
    return ExactMeasure().area(value)


def region_contains(first, second, measure=None):
    """Exact closed inclusion of finite unions, including lower dimensions."""
    if first is None or second == ():
        return True
    if second is None:
        return False
    measure = ExactMeasure() if measure is None else measure
    for piece in canonical_region(second):
        dim = convex_dimension(piece)
        if dim == 0:
            if not contains_region_point(first, piece[0]):
                return False
        elif dim == 1:
            axis = 0 if piece[0][0] != piece[1][0] else 1
            low, high = sorted((piece[0][axis], piece[1][axis]))
            cut = intersect_regions(first, (piece,))
            intervals = sorted((min(p[axis] for p in q), max(p[axis] for p in q)) for q in cut)
            if not intervals or intervals[0][0] != low:
                return False
            reached = low
            for a, b in intervals:
                if a > reached:
                    return False
                reached = max(reached, b)
            if reached != high:
                return False
        elif measure.area(intersect_regions(first, (piece,))) != convex_area(piece):
            return False
    return True


def _region(value):
    if value is None or isinstance(value, tuple):
        return value
    raise SceneError("Expected a geometric region")


def _list(value):
    if not isinstance(value, list):
        raise SceneError("Expected a list of regions")
    return value


def _boolean(value):
    if type(value) is not bool:
        raise SceneError("Expected a Boolean result")
    return value


def _compare(operation, first, second):
    allowed = lambda x: type(x) in (int, bool) or isinstance(x, Fraction) or x is INFINITY
    if not allowed(first) or not allowed(second):
        raise SceneError("Comparisons accept scalar results only")
    if first is INFINITY or second is INFINITY:
        order = 0 if first is second else 1 if first is INFINITY else -1
    else:
        order = (first > second) - (first < second)
    return {"ge": order >= 0, "gt": order > 0, "eq": order == 0,
            "le": order <= 0, "lt": order < 0}[operation]


def _span(value, axis):
    if value is None:
        return INFINITY
    coordinates = [p[axis] for piece in value for p in piece]
    return max(coordinates) - min(coordinates) if coordinates else Fraction(0)


def _project(value, axis):
    if value is None:
        raise SceneError("Projection of the whole plane is unbounded and not a finite region")
    result = []
    for piece in value:
        low, high = min(p[axis] for p in piece), max(p[axis] for p in piece)
        result.append(convex_hull(((low, 0), (high, 0)) if axis == 0 else ((0, low), (0, high))))
    return canonical_region(result)


def _connected(values):
    """Connectivity of the contact graph, not connectivity within each glyph."""
    if not values:
        return False
    reached, todo = {0}, [0]
    while todo:
        index = todo.pop()
        for other in range(len(values)):
            if other not in reached and region_dimension(intersect_regions(values[index], values[other])) >= 0:
                reached.add(other)
                todo.append(other)
    return len(reached) == len(values)


def evaluate_reader(reader, selected):
    validate_reader(reader)
    measure = ExactMeasure()

    def evaluate(node, environment):
        if type(node) in (int, bool):
            return node
        if isinstance(node, str):
            if node not in environment:
                raise SceneError(f"Environment {node!r} is unavailable here")
            return environment[node]
        operation, arguments = node[0], node[1:]
        if operation in ("selected", "pair", "one"):
            return evaluate(operation, environment)
        if operation in ("all_pairs", "any_pairs", "all_marks", "any_marks"):
            values = environment["selected"] if len(arguments) == 1 else _list(evaluate(arguments[0], environment))
            body = arguments[-1]
            pairwise = operation.endswith("pairs")
            bindings = ([a, b] for a, b in combinations(values, 2)) if pairwise else ([a] for a in values)
            results = (_boolean(evaluate(body, dict(environment, **{"pair" if pairwise else "one": binding})))
                       for binding in bindings)
            return all(results) if operation.startswith("all") else any(results)
        if operation == "and":
            return all(_boolean(evaluate(argument, environment)) for argument in arguments)
        if operation == "or":
            return any(_boolean(evaluate(argument, environment)) for argument in arguments)
        values = [evaluate(argument, environment) for argument in arguments]
        if operation in ("ge", "gt", "eq", "le", "lt"):
            return _compare(operation, *values)
        if operation == "not":
            return not _boolean(values[0])
        if operation == "len":
            return len(_list(values[0]))
        if operation in ("first", "last"):
            sequence = _list(values[0])
            if not sequence:
                raise SceneError("Cannot select an element of an empty list")
            return sequence[0 if operation == "first" else -1]
        if operation == "common":
            return intersect_all(_list(values[0]))
        if operation == "union":
            return union_regions(*_list(values[0]))
        if operation == "connected":
            return _connected(_list(values[0]))
        if operation in ("intersects", "contains", "touches"):
            a, b = map(_region, values)
            if operation == "contains":
                return region_contains(a, b, measure)
            dim = region_dimension(intersect_regions(a, b))
            if operation == "intersects":
                return dim >= 0
            # Declared resource meaning: contact with a dimension drop in both.
            return 0 <= dim < min(region_dimension(a), region_dimension(b))
        value = _region(values[0])
        if operation == "hull":
            return None if value is None else canonical_region([convex_hull(p for piece in value for p in piece)])
        if operation == "dimension":
            return region_dimension(value)
        if operation == "area":
            return measure.area(value)
        if operation in ("span_x", "span_y"):
            return _span(value, 0 if operation == "span_x" else 1)
        if operation in ("project_x", "project_y"):
            return _project(value, 0 if operation == "project_x" else 1)
        raise SceneError(f"Unhandled reader operation: {operation}")

    return evaluate(reader, {"selected": list(selected)})


def evaluate_scene(scene, query, reader=None):
    owners = scene_regions(scene)
    if len(query) > LIMITS["query_owners"]:
        raise SceneError("Too many query owners")
    if len(set(query)) != len(query):
        raise SceneError("Query owners must be distinct")
    if any(owner not in owners for owner in query):
        raise SceneError("Query refers to an absent visible owner")
    return evaluate_reader(scene["reader"] if reader is None else reader, [owners[owner] for owner in query])


read_scene = evaluate_scene


def read_bool(scene, query, reader=None):
    return _boolean(evaluate_scene(scene, query, reader))


def _lcm(a, b):
    return a // gcd(a, b) * b


def render_svg(scene, path=None, title="Geometric construction", show_reader=True):
    """Render actual primitive geometry, visible owner labels, and calibration."""
    validate_scene(scene)
    points = [p for mark in scene["marks"] for piece in mark["pieces"] for p in _piece_vertices(piece)]
    points.extend(_check_point(w["at"]) for w in scene.get("witness_points", []))
    points = points or [point(0, 0)]
    min_x, max_x = min(p[0] for p in points), max(p[0] for p in points)
    min_y, max_y = min(p[1] for p in points), max(p[1] for p in points)
    span = max(max_x - min_x, max_y - min_y, Fraction(1, 10))
    denominator = 1
    for p in points:
        for coordinate in p:
            denominator = _lcm(denominator, coordinate.denominator)
    scale = denominator * max(1, ceil(Fraction(520, 1) / (span * denominator)))
    drawing_w, drawing_h = int(scale * (max_x - min_x)), int(scale * (max_y - min_y))
    unit = max(drawing_w, drawing_h, 100)
    font = max(12, ceil(Fraction(unit, 42)))
    margin = 5 * font
    width = max(drawing_w + 2 * margin, 66 * font)
    title_font = ceil(Fraction(3, 2) * font)
    title_columns = max(16, (width - 2*margin) // title_font)
    title_lines = textwrap.wrap(str(title), width=title_columns, break_long_words=True,
                                break_on_hyphens=False) or [""]
    title_bottom = 2 * font * len(title_lines)
    tx = (width - drawing_w) // 2 - int(scale * min_x)
    ty = margin + title_bottom + int(scale * max_y)
    footer_y = margin + title_bottom + drawing_h + margin
    program = json.dumps(scene["reader"], separators=(",", ":"), ensure_ascii=False)
    program_lines = ([program[i:i + 102] for i in range(0, len(program), 102)] or [""]) if show_reader else []
    line_step = 2 * font
    def xy(value):
        x, y = _check_point(value)
        return int(scale * x + tx), int(-scale * y + ty)

    # Place labels before emitting geometry, then reserve enough top space.
    label_positions, occupied_labels = [], []
    for mark in scene["marks"]:
        display_points = [xy(p) for piece in mark["pieces"] for p in _piece_vertices(piece)] or [xy((0, 0))]
        label_x = (min(p[0] for p in display_points) + max(p[0] for p in display_points)) // 2
        label_y = min(p[1] for p in display_points) - font
        label_w = max(font, ceil(len(mark["owner"]) * font * Fraction(3, 5)))
        while any(abs(label_x - px) < (label_w + pw) / 2 + font and abs(label_y - py) < 2*font
                  for px, py, pw in occupied_labels):
            label_y -= 2 * font
        occupied_labels.append((label_x, label_y, label_w))
        label_positions.append((label_x, label_y))
    minimum_label_y = title_bottom + 2 * font
    label_shift = max(0, minimum_label_y - min((y for _, y in label_positions), default=minimum_label_y))
    ty += label_shift
    footer_y += label_shift
    label_positions = [(x, y + label_shift) for x, y in label_positions]
    height = footer_y + line_step * (4 + len(program_lines) if show_reader else 3)
    pixel_height = max(300, round(1100 * height / width))
    fragments = [f'<svg xmlns="{XMLNS}" width="1100" height="{pixel_height}" viewBox="0 0 {width} {height}">',
                 '<rect width="100%" height="100%" fill="#ffffff"/>',
                 f'<text class="figure-title" font-family="sans-serif" font-size="{title_font}" font-weight="600">']
    for index, line in enumerate(title_lines):
        fragments.append(f'<tspan x="{margin}" y="{2*font*(index+1)}">{escape(line)}</tspan>')
    fragments.append('</text>')
    owners = list(dict.fromkeys(mark["owner"] for mark in scene["marks"]))
    colors = {owner: PALETTE[index % len(PALETTE)] for index, owner in enumerate(owners)}
    for index, mark in enumerate(scene["marks"]):
        color = colors[mark["owner"]]
        rank = owners.index(mark["owner"])
        segment_width = max(2, font//6) + 2*(len(owners)-rank-1)
        fragments.append(f'<g class="mark" id="mark-{index}" stroke="{color}" fill="{color}" stroke-width="{max(2, font//6)}">')
        display_points = []
        for piece in mark["pieces"]:
            kind = piece["kind"]
            if kind == "point":
                x, y = xy(piece["at"])
                fragments.append(f'<circle class="glyph-point" cx="{x}" cy="{y}" r="{max(3,font//4)}"/>')
                display_points.append((x, y))
            elif kind == "segment":
                x1, y1 = xy(piece["from"])
                x2, y2 = xy(piece["to"])
                fragments.append(f'<line class="glyph-segment" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{segment_width}"/>')
                display_points.extend(((x1, y1), (x2, y2)))
            elif kind == "rect":
                x0, y0, x1, y1 = map(rational, piece["bounds"])
                left, top = xy((x0, y1))
                right, bottom = xy((x1, y0))
                fragments.append(f'<rect class="glyph-rect" x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill-opacity="0.13"/>')
                display_points.extend(((left, top), (right, bottom)))
            else:
                vertices = [xy(p) for p in piece["vertices"]]
                points_attribute = " ".join(f"{x},{y}" for x, y in vertices)
                fragments.append(f'<polygon class="glyph-polygon" points="{points_attribute}" fill-opacity="0.13"/>')
                display_points.extend(vertices)
        label_x, label_y = label_positions[index]
        fragments.append(f'<text class="owner-label" x="{label_x}" y="{label_y}" text-anchor="middle" font-family="sans-serif" font-size="{font}" stroke="white" stroke-width="{max(3,font//4)}" paint-order="stroke fill">{escape(mark["owner"])}</text>')
        fragments.append('</g>')
    for witness in scene.get("witness_points", []):
        x, y = xy(witness["at"])
        label = witness.get("label", witness["id"])
        fragments.append(f'<g class="witness-decoration"><circle class="witness-point" cx="{x}" cy="{y}" r="{max(2,font//5)}" fill="#111827"/>')
        fragments.append(f'<text class="witness-label" x="{x+font//2}" y="{y-font//2}" font-family="sans-serif" font-size="{font}" fill="#111827">{escape(label)}</text></g>')
    fragments.append(f'<text class="coordinate-map" x="{margin}" y="{footer_y}" font-family="monospace" font-size="{font}">X = {scale}*x + {tx}; Y = -{scale}*y + {ty}</text>')
    fragments.append(f'<text x="{margin}" y="{footer_y+line_step}" font-family="sans-serif" font-size="{font}">Dots denote centres; strokes denote centre lines; labels name owners.</text>')
    if show_reader:
        fragments.append(f'<text x="{margin}" y="{footer_y+2*line_step}" font-family="sans-serif" font-size="{font}">Reader AST:</text>')
        fragments.append(f'<text class="reader-program" font-family="monospace" font-size="{font}">')
        for index, line in enumerate(program_lines):
            fragments.append(f'<tspan x="{margin}" y="{footer_y+(3+index)*line_step}">{escape(line)}</tspan>')
        fragments.append('</text>')
    fragments.append('</svg>')
    svg = "".join(fragments)
    if len(svg.encode()) > LIMITS["svg_bytes"]:
        raise SceneError("SVG exceeds the declared size bound")
    if path is not None:
        Path(path).write_text(svg)
    return svg


def parse_svg(source, reader=None):
    """Read emitted visible primitives and visible labels, never data-owner."""
    if isinstance(source, Path):
        source = source.read_text()
    elif not isinstance(source, str):
        raise SceneError("SVG source must be text or a path")
    elif not source.lstrip().startswith("<"):
        source = Path(source).read_text()
    if len(source.encode()) > LIMITS["svg_bytes"]:
        raise SceneError("SVG exceeds the declared size bound")
    root = ET.fromstring(source)
    if root.tag != f"{{{XMLNS}}}svg":
        raise SceneError("Expected an SVG root")
    maps = [e for e in root.iter() if e.get("class") == "coordinate-map"]
    if len(maps) != 1:
        raise SceneError("Expected one visible coordinate calibration")
    calibration = "".join(maps[0].itertext())
    match = re.fullmatch(r"X = ([1-9][0-9]*)\*x \+ (-?[0-9]+); Y = -([1-9][0-9]*)\*y \+ (-?[0-9]+)", calibration)
    if match is None:
        raise SceneError("Malformed visible coordinate calibration")
    sx, tx, sy, ty = map(int, match.groups())
    if sx != sy:
        raise SceneError("Expected the same affine scale on both axes")

    def xy(x, y):
        return [str((rational(x)-tx)/sx), str((ty-rational(y))/sx)]

    def coordinate(element, name):
        if name not in element.attrib:
            raise SceneError(f"Missing visible geometric coordinate {name}")
        return rational(element.get(name))

    marks = []
    for group in root:
        if group.get("class") != "mark":
            continue
        if group.get("transform"):
            raise SceneError("Unexpected additional transform")
        labels = [e for e in group if e.get("class") == "owner-label"]
        if len(labels) != 1:
            raise SceneError("Each mark needs exactly one visible owner label")
        owner = "".join(labels[0].itertext())
        pieces = []
        for element in group:
            kind = element.get("class")
            if element.get("transform"):
                raise SceneError("Unexpected primitive transform")
            if kind == "glyph-point":
                pieces.append({"kind": "point", "at": xy(coordinate(element, "cx"), coordinate(element, "cy"))})
            elif kind == "glyph-segment":
                pieces.append({"kind": "segment", "from": xy(coordinate(element, "x1"), coordinate(element, "y1")),
                               "to": xy(coordinate(element, "x2"), coordinate(element, "y2"))})
            elif kind == "glyph-rect":
                x, y, width, height = (coordinate(element, k) for k in ("x", "y", "width", "height"))
                if width < 0 or height < 0:
                    raise SceneError("Negative visible rectangle extent")
                lo, hi = xy(x, y+height), xy(x+width, y)
                pieces.append({"kind": "rect", "bounds": [lo[0], lo[1], hi[0], hi[1]]})
            elif kind == "glyph-polygon":
                tokens = element.get("points", "").split()
                vertices = []
                for token in tokens:
                    pair = token.split(",")
                    if len(pair) != 2:
                        raise SceneError("Invalid visible polygon vertex")
                    vertices.append(xy(*pair))
                pieces.append({"kind": "polygon", "vertices": vertices})
        marks.append({"id": group.get("id", f"mark-{len(marks)}"), "owner": owner, "pieces": pieces})
    if reader is None:
        programs = [e for e in root.iter() if e.get("class") == "reader-program"]
        if len(programs) != 1:
            raise SceneError("Expected one visible reader program")
        reader = json.loads("".join(programs[0].itertext()))
    witnesses = []
    for group in root:
        if group.get("class") != "witness-decoration":
            continue
        if group.get("transform"):
            raise SceneError("Unexpected witness transform")
        dots = [e for e in group if e.get("class") == "witness-point"]
        labels = [e for e in group if e.get("class") == "witness-label"]
        if len(dots) != 1 or len(labels) != 1:
            raise SceneError("Each witness needs one visible dot and one visible label")
        if dots[0].get("transform") or labels[0].get("transform"):
            raise SceneError("Unexpected witness transform")
        witnesses.append({"id": f"visible-witness-{len(witnesses)}",
                          "label": "".join(labels[0].itertext()),
                          "at": xy(coordinate(dots[0], "cx"), coordinate(dots[0], "cy"))})
    scene = {"marks": marks, "reader": reader}
    if witnesses:
        scene["witness_points"] = witnesses
    validate_scene(scene)
    return scene


def read_svg(source, query, reader=None):
    return evaluate_scene(parse_svg(source, reader), query)


def scalar_json(value):
    if value is INFINITY:
        return "+infinity"
    if isinstance(value, Fraction):
        return str(value)
    if type(value) in (int, bool):
        return value
    raise SceneError("Result is not a scalar")
