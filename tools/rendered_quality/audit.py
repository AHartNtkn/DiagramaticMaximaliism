"""Evaluate mark correspondences against the geometry of final native-pixel SVGs."""

import argparse
import json
from itertools import combinations
from pathlib import Path
import re
from xml.etree import ElementTree as ET

if __package__:
    from .svg_geometry import Drawing, F, ID, contains, contrast, expand, number, overlap, require
else:
    from svg_geometry import Drawing, F, ID, contains, contrast, expand, number, overlap, require


def safe_svg(svg):
    return ET.tostring(Drawing(svg).root, encoding="unicode")


def names(xs):
    require(
        isinstance(xs, list) and xs and all(isinstance(x, str) and x for x in xs) and len(xs) == len(set(xs)),
        "Expected distinct nonempty object names",
    )


def bindings(mapping, xs):
    require(isinstance(mapping, dict) and set(mapping) == set(xs), "Incomplete mark correspondence")
    return list(mapping.values())


def pairs(records, truth):
    require(isinstance(records, list) and len(records) == len(truth), "Expected a mark for each true pair")
    require(
        all(isinstance(r, dict) and set(r) == {"from", "to", "id"} for r in records),
        "Malformed pair correspondence",
    )
    require(
        {(r["from"], r["to"]) for r in records} == truth, "Pair correspondence disagrees with the subject"
    )
    return [r["id"] for r in records]


def validate(b):
    require(isinstance(b, dict), "Expected a bound subject object")
    resolution = number(b.get("resolution", 2))
    require(resolution > 0, "Resolution must be positive")
    if b.get("kind") == "relation":
        require(
            set(b) <= {"kind", "left", "right", "pairs", "nodes", "labels", "edges", "matrix", "resolution"},
            "Unknown relation brief field",
        )
        left, right = b["left"], b["right"]
        names(left)
        names(right)
        names(left + right)
        require(
            isinstance(b["pairs"], list)
            and all(
                isinstance(p, list) and len(p) == 2 and p[0] in left and p[1] in right for p in b["pairs"]
            ),
            "Invalid relation table",
        )
        truth = {tuple(p) for p in b["pairs"]}
        require(len(truth) == len(b["pairs"]), "Duplicate incidence")
        ids = (
            bindings(b["nodes"], left + right)
            + bindings(b["labels"], left + right)
            + pairs(b["edges"], truth)
        )
        if "matrix" in b:
            m = b["matrix"]
            require(
                isinstance(m, dict) and set(m) == {"rows", "columns", "dots"}, "Unexpected matrix bindings"
            )
            ids += bindings(m["rows"], left) + bindings(m["columns"], right) + pairs(m["dots"], truth)
    else:
        require(
            b.get("kind") == "area_tiling"
            and set(b) <= {"kind", "width", "height", "tiles", "labels", "frame", "resolution"},
            "Unsupported formal subject",
        )
        require(number(b["width"]) > 0 and number(b["height"]) > 0, "Expected positive side lengths")
        ids = (
            bindings(b["tiles"], ("TL", "TR", "BL", "BR"))
            + bindings(b["labels"], ("TL", "TR", "BL", "BR"))
            + [b["frame"]]
        )
    require(
        all(isinstance(x, str) and re.fullmatch(ID, x) for x in ids) and len(set(ids)) == len(ids),
        "Mark IDs must be distinct across the supplied bindings",
    )
    return resolution


def xy(p):
    return [float(x) for x in p]


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def sub(p, q):
    return p[0] - q[0], p[1] - q[1]


def distance2(p, q):
    x, y = sub(p, q)
    return x * x + y * y


def crossing(a, b):
    p, z = a.geo
    q, w = b.geo
    u, v = sub(z, p), sub(w, q)
    denominator = det(u, v)
    if not denominator:
        return None
    x = det(sub(q, p), v) / denominator
    y = det(sub(q, p), u) / denominator
    return (p[0] + x * u[0], p[1] + x * u[1]) if 0 < x < 1 and 0 < y < 1 else None


def hits_disk(line, node, padding):
    start, end = line.geo
    v = sub(end, start)
    length2 = distance2(start, end)
    t = max(0, min(1, sum(a * b for a, b in zip(sub(node.geo[:2], start), v)) / length2)) if length2 else 0
    nearest = (start[0] + t * v[0], start[1] + t * v[1])
    return distance2(node.geo[:2], nearest) <= (node.geo[2] + padding) ** 2


class Audit:
    def __init__(self, drawing, b, r):
        self.d, self.b, self.r = drawing, b, r
        self.white = "#ffffff"
        self.readings = []
        self.events = []
        self.bound = 1
        self.sites = 0
        self.mode = ""
        self.geometry = {}

    def mark(self, ident, tag):
        m = self.d.marks.get(ident)
        return m if m and m.tag == tag else None

    def kind_check(self, ids):
        extra = set(self.d.marks) - set(ids)
        require(not extra, "Unattributed or mixed-grammar marks: " + ", ".join(sorted(extra)))

    def reading(self, id, ok, marks, success, failure):
        self.readings.append({"id": id, "ok": bool(ok), "marks": marks, "reason": success if ok else failure})
        if ok:
            self.events.append({"kind": id, "role": "evidence", "marks": marks})

    def label(self, ident, text, bg):
        mark = self.mark(ident, "text")
        if not mark or mark.text != text or not mark.visible(self.r) or not contrast(mark.fill, bg):
            return None
        for other in self.d.marks.values():
            if (
                other.id != ident
                and other.shown
                and (other.fill != "none" or other.stroke != "none")
                and overlap(mark.box, other.clip)
                and overlap(mark.box, other.box)
            ):
                # Interior area labels sit on a filled tile and a hollow frame.
                if self.mode == "area_tiling" and other.tag == "rect":
                    if other.fill != "none" and other.order > mark.order:
                        return None
                    if other.stroke != "none" and not contains(expand(other.geo, -other.sw / 2), mark.box):
                        return None
                    continue
                return None
        return mark

    def relation(self):
        b = self.b
        truth = set(map(tuple, b["pairs"]))
        nodes = b["nodes"]
        labels = b["labels"]
        edges = {(p["from"], p["to"]): p["id"] for p in b["edges"]}
        m = b.get("matrix", {})
        mid = (
            set(m.get("rows", {}).values())
            | set(m.get("columns", {}).values())
            | {p["id"] for p in m.get("dots", [])}
        )
        self.mode = "matrix" if mid.intersection(self.d.marks) else "wires"
        if self.mode == "matrix":
            self.kind_check(mid)
            row = {x: self.label(i, x, self.white) for x, i in m["rows"].items()}
            col = {z: self.label(i, z, self.white) for z, i in m["columns"].items()}
            dots = {(p["from"], p["to"]): self.mark(p["id"], "circle") for p in m["dots"]}
            clear = all(row.values()) and all(col.values())
            if clear:
                clear = (
                    all(t.anchor == "middle" for t in col.values())
                    and all(t.baseline == "central" for t in row.values())
                    and max(t.box[2] for t in row.values()) + self.r <= min(t.geo[0] for t in col.values())
                    and max(t.box[3] for t in col.values()) + self.r <= min(t.geo[1] for t in row.values())
                )
            for marks, axis in ((row, 1), (col, 0)):
                for a, c in combinations(filter(None, marks.values()), 2):
                    clear = clear and abs(a.geo[axis] - c.geo[axis]) >= self.r
            good = {}
            for (x, z), dot in dots.items():
                ok = (
                    dot
                    and row[x]
                    and col[z]
                    and dot.visible(self.r)
                    and contrast(dot.fill, self.white)
                    and dot.geo[:2] == (col[z].geo[0], row[x].geo[1])
                    and dot.stroke == "none"
                )
                if ok:
                    radius = dot.geo[2]
                    ok = all(
                        abs(t.geo[0] - dot.geo[0]) >= 2 * radius + self.r
                        for k, t in col.items()
                        if k != z and t
                    )
                    ok = ok and all(
                        abs(t.geo[1] - dot.geo[1]) >= 2 * radius + self.r
                        for k, t in row.items()
                        if k != x and t
                    )
                good[x, z] = bool(ok)
            globally = bool(clear and all(good.values()))
            self.sites = len(row) * len(col)
            for x in b["left"]:
                for z in b["right"]:
                    ids = [m["rows"][x], m["columns"][z]] + ([dots[x, z].id] if dots.get((x, z)) else [])
                    yes = (x, z) in truth
                    ok = (clear and good.get((x, z), False)) if yes else globally
                    self.reading(
                        f"{x} → {z}",
                        ok,
                        ids,
                        ("A visible dot marks this named cell." if yes else "The identified cell is empty."),
                        "The row, column or dot cannot establish this entry at the stated resolution.",
                    )
            return
        self.kind_check(list(nodes.values()) + list(labels.values()) + list(edges.values()))
        shapes = {x: self.mark(ident, "circle") for x, ident in nodes.items()}
        lines = {k: self.mark(i, "line") for k, i in edges.items()}
        labels_ok = {x: self.label(labels[x], x, self.white) for x in nodes}
        points_ok = {}
        for name, shape in shapes.items():
            label = labels_ok[name]
            ok = (
                shape
                and shape.visible(self.r)
                and contrast(shape.fill, self.white)
                and shape.stroke == "none"
                and label
            )
            if ok:
                px, py, r = shape.geo
                # A node label is on its object's horizontal lane and next to the node.
                left, top, right, bottom = label.box
                gap = max(0, left - px, px - right)
                ok = top <= py <= bottom and r <= gap <= r + 2 * label.font
                for other_name, other in shapes.items():
                    if other and other_name != name:
                        ok = ok and distance2((px, py), other.geo[:2]) >= (r + other.geo[2] + self.r) ** 2
                        ox, oy, _ = other.geo
                        if top <= oy <= bottom and max(0, left - ox, ox - right) <= gap:
                            ok = False
            points_ok[name] = bool(ok)

        def wired(pair, line):
            x, z = pair
            a, c = shapes[x], shapes[z]
            if not (
                line
                and a
                and c
                and points_ok[x]
                and points_ok[z]
                and line.visible(self.r, "stroke")
                and contrast(line.stroke, self.white)
            ):
                return False
            if line.sw > min(a.geo[2], c.geo[2]):
                return False
            if set(line.geo) != {a.geo[:2], c.geo[:2]} or line.order >= min(a.order, c.order):
                return False
            if any(hits_disk(line, n, line.sw / 2) for name, n in shapes.items() if n and name not in pair):
                return False
            return True

        good = {k: wired(k, l) for k, l in lines.items()}
        for (k, a), (j, c) in combinations(lines.items(), 2):
            if not good[k] or not good[j]:
                continue
            if (
                det(sub(a.geo[1], a.geo[0]), sub(c.geo[1], c.geo[0])) == 0
                and det(sub(c.geo[0], a.geo[0]), sub(a.geo[1], a.geo[0])) == 0
            ):
                # Positive-length coincidence is not a traceable crossing.
                axis = int(a.geo[0][0] == a.geo[1][0])
                l1, h1 = sorted(p[axis] for p in a.geo)
                l2, h2 = sorted(p[axis] for p in c.geo)
                if min(h1, h2) > max(l1, l2):
                    good[k] = good[j] = False
                continue
            p = crossing(a, c)
            if p and not set(k) & set(j):
                if any(distance2(p, n.geo[:2]) <= (n.geo[2] + self.r) ** 2 for n in shapes.values() if n):
                    good[k] = good[j] = False
                else:
                    self.events.append(
                        {
                            "kind": "proper crossing",
                            "role": "incidental",
                            "marks": [a.id, c.id],
                            "point": xy(p),
                            "reason": "These edge interiors intersect, but the subject assigns no incidence here.",
                        }
                    )
        self.bound = max(1, max(sum((x, z) in truth for z in b["right"]) for x in b["left"]))
        self.sites = len(lines)
        globally = all(points_ok.values()) and all(good.values())
        for x in b["left"]:
            for z in b["right"]:
                yes = (x, z) in truth
                ids = [nodes[x], labels[x], nodes[z], labels[z]] + (
                    [edges[x, z]] if yes else [i for (v, _), i in edges.items() if v == x]
                )
                ok = good[x, z] if yes else globally
                self.reading(
                    f"{x} → {z}",
                    ok,
                    ids,
                    (
                        "A visible segment connects these named nodes."
                        if yes
                        else "Tracing the incident segments yields no connection to the queried node."
                    ),
                    "The geometry, labels or visibility fails to establish this named incidence reading.",
                )

    def area(self):
        self.mode = "area_tiling"
        b = self.b
        keys = ("TL", "TR", "BL", "BR")
        ids = b["tiles"]
        labels = b["labels"]
        self.kind_check(list(ids.values()) + list(labels.values()) + [b["frame"]])
        tiles = {k: self.mark(ids[k], "rect") for k in keys}
        frame = self.mark(b["frame"], "rect")
        okframe = bool(
            frame
            and frame.visible(self.r, "stroke")
            and contains(frame.clip, expand(frame.geo, frame.sw / 2))
            and contrast(frame.stroke, self.white)
            and frame.fill == "none"
        )
        self.reading(
            "whole rectangle",
            okframe,
            [b["frame"]],
            "The displayed outline delimits the whole.",
            "The outline is missing, clipped or unresolvable.",
        )
        good = {}
        for k, rect in tiles.items():
            lab = self.label(labels[k], k, rect.fill) if rect else None
            ok = bool(
                rect
                and rect.visible(self.r)
                and lab
                and contains(rect.geo, lab.box)
                and contrast(rect.fill, self.white)
            )
            if rect and ok:
                for other in tiles.values():
                    if (
                        other
                        and other.order > rect.order
                        and other.shown
                        and other.fill != "none"
                        and overlap(rect.geo, other.geo)
                        and overlap(rect.geo, other.clip)
                    ):
                        ok = False
                # Reserve the interior of the label for its own contrasting background.
                if rect.stroke != "none" and not contains(expand(rect.geo, -rect.sw / 2), lab.box):
                    ok = False
            if rect and frame and rect.order > frame.order:
                # A later filled tile may swallow the inner half of the frame.
                okframe = okframe and frame.sw / 2 >= self.r
            good[k] = ok
            self.reading(
                f"piece {k}",
                ok,
                [ids[k], labels[k]],
                "The label identifies a fully visible rectangular piece.",
                "The labelled piece is absent, clipped, obscured or too small for this reading.",
            )
        topology = False
        alignment = None
        if frame and all(tiles.values()):
            l, t, r, d = frame.geo
            tl, tr, bl, br = (tiles[k] for k in keys)
            u = tl.geo[2]
            v = bl.geo[2]
            y = tl.geo[3]
            topology = (
                l < u < r
                and l < v < r
                and t < y < d
                and [q.geo for q in (tl, tr, bl, br)]
                == [(l, t, u, y), (u, t, r, y), (l, y, v, d), (v, y, r, d)]
            )
            distinguish = True
            for a, c in combinations(tiles.values(), 2):
                vertical = (a.geo[2] == c.geo[0] or c.geo[2] == a.geo[0]) and min(a.geo[3], c.geo[3]) > max(
                    a.geo[1], c.geo[1]
                )
                horizontal = (a.geo[3] == c.geo[1] or c.geo[3] == a.geo[1]) and min(a.geo[2], c.geo[2]) > max(
                    a.geo[0], c.geo[0]
                )
                if vertical or horizontal:
                    later = max((a, c), key=lambda q: q.order)
                    seam = (
                        later.sw >= self.r
                        and contrast(later.stroke, a.fill)
                        and contrast(later.stroke, c.fill)
                    )
                    distinguish = distinguish and (contrast(a.fill, c.fill) or seam)
            okframe = okframe and all(contrast(frame.stroke, q.fill) for q in tiles.values())
            if topology:
                w, h = number(b["width"]), number(b["height"])
                unit_x, unit_y = w / (r - l), h / (d - t)
                self.geometry = {
                    "whole_area": str(w * h),
                    "area_unit_per_pixel": str(unit_x * unit_y),
                    "piece_areas": {
                        k: str((q.geo[2] - q.geo[0]) * (q.geo[3] - q.geo[1]) * unit_x * unit_y)
                        for k, q in tiles.items()
                    },
                    "upper_split": str((u - l) * unit_x),
                    "lower_split": str((v - l) * unit_x),
                    "row_height": str((y - t) * unit_y),
                }
                if frame.sw >= min(min(q.geo[2] - q.geo[0], q.geo[3] - q.geo[1]) for q in tiles.values()):
                    okframe = False
            if topology and distinguish and all(good.values()) and abs(u - v) < self.r:
                alignment = (u, y)
            topology = topology and distinguish
        ids_all = [b["frame"], *ids.values(), *labels.values()]
        ok = bool(topology and okframe and all(good.values()))
        self.reading(
            "area additivity",
            ok,
            ids_all,
            "The two rows cover the whole, have disjoint interiors and meet along visible boundaries; adding the four piece areas gives the area of the whole.",
            "The whole and four labelled pieces do not expose a complete, resolvable partition.",
        )
        if alignment:
            self.events.append(
                {
                    "kind": "aligned row cuts",
                    "role": "incidental",
                    "marks": list(ids.values()),
                    "point": xy(alignment),
                    "reason": "The two row cuts agree within the stated resolution. Placing them at one third and two thirds of the width keeps all four pieces and their sum while breaking alignment.",
                }
            )
        self.bound = 4
        self.sites = 4

    def report(self):
        if self.b["kind"] == "relation":
            self.relation()
        else:
            self.area()
        failed = sum(not r["ok"] for r in self.readings)
        return {
            "status": "supported",
            "adequate": not failed,
            "mode": self.mode,
            "readings": self.readings,
            "events": self.events,
            "geometry": self.geometry,
            "viewport": xy((self.d.width, self.d.height)),
            "boxes": {i: xy(m.box) for i, m in self.d.marks.items()},
            "metrics": {
                "failed_readings": failed,
                "incidental_events": sum(e["role"] == "incidental" for e in self.events),
                "inspection_bound": self.bound,
                "inspection_sites": self.sites,
            },
        }


def audit_svg(svg, brief):
    try:
        return Audit(Drawing(svg), brief, validate(brief)).report()
    except (ValueError, KeyError, TypeError, RecursionError, ArithmeticError) as exc:
        return {
            "status": "unsupported",
            "adequate": None,
            "reason": str(exc),
            "readings": [],
            "events": [],
            "metrics": {},
            "boxes": {},
        }


def compare_svgs(brief, designs):
    reports = {name: audit_svg(svg, brief) for name, svg in designs.items()}

    def dominates(a, b):
        if a["status"] != "supported" or b["status"] != "supported":
            return False
        if a["adequate"] != b["adequate"]:
            return a["adequate"]
        if not a["adequate"]:
            return False
        costs = ("incidental_events", "inspection_bound", "inspection_sites")
        x, y = a["metrics"], b["metrics"]
        return all(x[k] <= y[k] for k in costs) and any(x[k] < y[k] for k in costs)

    return {
        "designs": reports,
        "dominance": [[i, j] for i, a in reports.items() for j, b in reports.items() if dominates(a, b)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="JSON subject with mark correspondences")
    parser.add_argument("designs", nargs="+", metavar="NAME=SVG")
    args = parser.parse_args()
    designs = {}
    for arg in args.designs:
        name, sep, path = arg.partition("=")
        if not sep or not name or name in designs:
            parser.error("Use a distinct NAME=SVG for each drawing")
        designs[name] = Path(path).read_text(encoding="utf-8")
    print(
        json.dumps(
            compare_svgs(json.loads(args.brief.read_text(encoding="utf-8")), designs),
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
