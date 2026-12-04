"""Draw the native supports and a selected query point."""
from collections import defaultdict, deque
from fractions import Fraction
import html
import math
import xml.etree.ElementTree as ET


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=13, fill="#142536", anchor="middle", weight="normal"):
    return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" font-weight="{weight}">{esc(value)}</text>'


def arrowhead(end, before, color, size=9):
    x, y = end
    dx, dy = x - before[0], y - before[1]
    norm = math.hypot(dx, dy) or 1
    ux, uy = dx / norm, dy / norm
    bx, by = x - size * ux, y - size * uy
    points = [(x, y), (bx - size * .45 * uy, by + size * .45 * ux),
              (bx + size * .45 * uy, by - size * .45 * ux)]
    p = " ".join(f"{a:.2f},{b:.2f}" for a, b in points)
    return f'<polygon points="{p}" fill="{color}"/>'


def graph_layout(graph, used):
    order = {v: i for i, v in enumerate(graph["vertices"])}
    adjacency = {v: set() for v in graph["vertices"]}
    for edge in graph["edges"]:
        adjacency[edge["src"]].add(edge["dst"])
        adjacency[edge["dst"]].add(edge["src"])
    unseen, parts = set(adjacency), []
    while unseen:
        start = min(unseen, key=order.get)
        found, work = {start}, [start]
        while work:
            v = work.pop()
            for w in adjacency[v] - found:
                found.add(w)
                work.append(w)
        unseen -= found
        parts.append(sorted(found, key=order.get))
    used_vertices = {e[k] for e in graph["edges"] if e["id"] in used for k in ("src", "dst")}
    parts.sort(key=lambda vs: (not bool(set(vs) & used_vertices), min(order[v] for v in vs)))
    positions, sections = {}, []
    top = 115
    for vs in parts:
        selected = set(vs)
        following = {v: set() for v in vs}
        incoming = {v: 0 for v in vs}
        for e in graph["edges"]:
            x, y = e["src"], e["dst"]
            if x in selected and x != y and y not in following[x]:
                following[x].add(y)
                incoming[y] += 1
        q = deque(v for v in vs if incoming[v] == 0)
        levels, visited = {v: 0 for v in vs}, []
        while q:
            v = q.popleft()
            visited.append(v)
            for w in sorted(following[v], key=order.get):
                levels[w] = max(levels[w], levels[v] + 1)
                incoming[w] -= 1
                if incoming[w] == 0:
                    q.append(w)
        if len(visited) == len(vs):
            groups = defaultdict(list)
            for v in vs:
                groups[levels[v]].append(v)
            height = max(285, 180 + max(map(len, groups.values())) * 90)
            last = max(levels.values())
            for level, group in groups.items():
                x = 130 if last == 0 else 115 + 810 * level / last
                for i, v in enumerate(group):
                    y = top + 125 + (i - (len(group) - 1) / 2) * 135
                    positions[v] = (x, y)
        else:
            height = 430
            for i, v in enumerate(vs):
                theta = 2 * math.pi * i / len(vs)
                positions[v] = (520 + 350 * math.cos(theta), top + 190 + 130 * math.sin(theta))
        sections.append({"vertices": vs, "top": top, "height": height,
                         "used": bool(selected & used_vertices)})
        top += height
    return positions, sections, max(300, top + 35)


def native_svg(graph, walks, assignments, title, subtitle):
    uses = defaultdict(set)
    for i, walk in enumerate(walks):
        for eid in walk:
            uses[eid].add(i)
    positions, sections, height = graph_layout(graph, uses)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 {height}" role="img" aria-label="{esc(title)}">',
           '<rect width="1040" height="100%" fill="#ffffff"/>',
           '<g font-family="Arial, sans-serif">',
           text(26, 34, title, 23, anchor="start", weight="bold"),
           text(26, 61, subtitle, 13, anchor="start"),
           text(26, 89, "Blue: first walk    Green: second walk    Purple: same edge ID used by both    Gray: unused supplied edge", 12, anchor="start")]
    for section in sections:
        if walks and not section["used"]:
            out.append(text(26, section["top"] + 10, "Additional supplied records: indexed and charged; not used by the witness", 12, "#64748b", anchor="start"))
    groups = defaultdict(list)
    for e in graph["edges"]:
        groups[(e["src"], e["dst"])].append(e)
    for (source, target), records in groups.items():
        x, y = positions[source]
        xx, yy = positions[target]
        for i, e in enumerate(records):
            if not uses[e["id"]]:
                color = "#8a949e"
            elif len(uses[e["id"]]) > 1:
                color = "#8052ad"
            elif 0 in uses[e["id"]]:
                color = "#2468b4"
            else:
                color = "#168764"
            stroke = 4 if len(uses[e["id"]]) > 1 else 3
            if source == target:
                start, end = (x + 17, y - 15), (x + 17, y + 15)
                c1, c2 = (x + 110, y - 100), (x + 110, y + 100)
                out.append(f'<path data-native-edge="{esc(e["id"])}" d="M {start[0]} {start[1]} C {c1[0]} {c1[1]} {c2[0]} {c2[1]} {end[0]} {end[1]}" fill="none" stroke="{color}" stroke-width="{stroke}"/>')
                out.append(arrowhead(end, c2, color))
                tx, ty = x + 140, y - 12
            else:
                dx, dy = xx - x, yy - y
                distance = math.hypot(dx, dy)
                offset = (i - (len(records) - 1) / 2) * 140 + (65 if (target, source) in groups else 0)
                cx, cy = (x + xx) / 2 - dy / distance * offset, (y + yy) / 2 + dx / distance * offset
                ds, de = math.hypot(cx - x, cy - y), math.hypot(xx - cx, yy - cy)
                start = (x + (cx - x) / ds * 23, y + (cy - y) / ds * 23)
                end = (xx - (xx - cx) / de * 23, yy - (yy - cy) / de * 23)
                out.append(f'<path data-native-edge="{esc(e["id"])}" d="M {start[0]:.2f} {start[1]:.2f} Q {cx:.2f} {cy:.2f} {end[0]:.2f} {end[1]:.2f}" fill="none" stroke="{color}" stroke-width="{stroke}"/>')
                out.append(arrowhead(end, (cx, cy), color))
                tx, ty = (x + 2 * cx + xx) / 4, (y + 2 * cy + yy) / 4 - 12
            out.append(text(tx, ty, e["label"], 17, color, weight="bold"))
            out.append(text(tx, ty + 32, e["id"], 11, color))
    aliases = defaultdict(list)
    for name, vertex in assignments.items():
        aliases[vertex].append(name)
    for i, vertex in enumerate(graph["vertices"]):
        x, y = positions[vertex]
        out.append(f'<circle data-native-vertex="{esc(vertex)}" cx="{x:.2f}" cy="{y:.2f}" r="23" stroke="#24384b" stroke-width="2" fill="#f5f8fb"/>')
        inside = vertex if len(str(vertex)) <= 5 else f"v{i}"
        out.append(text(x, y + 5, inside, 14, weight="bold"))
        if inside != vertex:
            out.append(text(x, y + 43, vertex, 11))
        if aliases[vertex]:
            out.append(text(x, y + 60, " = ".join(aliases[vertex]), 10, "#334d65"))
    out.extend([text(26, height - 15, "Purple identifies one native edge used by two or more walks.", 12, anchor="start"), "</g></svg>"])
    svg = "\n".join(out)
    root = ET.fromstring(svg)
    assert len(root.findall(".//{http://www.w3.org/2000/svg}circle")) == len(graph["vertices"])
    drawn_edges = [p.get("data-native-edge") for p in root.findall(".//{http://www.w3.org/2000/svg}path")]
    assert len(drawn_edges) == len(graph["edges"])
    assert sorted(drawn_edges) == sorted(str(e["id"]) for e in graph["edges"])
    return svg



def observation_svg(source, reading):
    """Plot native evaluation positions on a one- or two-coordinate box."""
    if not 1 <= len(source["box"]) <= 2:
        return ""
    def fraction(q):
        return Fraction(*q) if isinstance(q, list) else Fraction(q)
    def location(point):
        coordinates = []
        for q, (low, high) in zip(point, source["box"]):
            low, high = fraction(low), fraction(high)
            position = (fraction(q) - low) / (high - low) if low != high else Fraction(1, 2)
            coordinates.append(float(position))
        x = 65 + 330 * coordinates[0]
        y = 150 if len(coordinates) == 1 else 260 - 220 * coordinates[1]
        return x, y

    x, y = location(reading["point"])
    pieces = ['<svg role="img" aria-label="Source observations and query point on the native box" viewBox="0 0 470 300" width="470">',
              '<rect x="65" y="40" width="330" height="220" fill="#f4f8fa" stroke="#aabac6"/>']
    active = {term["column"]: term for term in reading.get("terms", [])}
    for i, observation in enumerate(source["observations"]):
        a, b = location(observation["point"])
        label = esc(observation["name"])
        color = "#156858" if i in active else "#697985"
        if i in active:
            weight = fraction(active[i]["weight"])
            pieces.append(f'<path d="M {a} {b} L {x} {y}" stroke="{color}" stroke-width="2"><title>{label}, weight {weight}</title></path>')
        pieces.append(f'<circle cx="{a}" cy="{b}" r="5" fill="{color}"><title>{label}</title></circle>')
        pieces.append(text(a, b-8, observation["name"], size=12))
    pieces.append(f'<path d="M {x-6} {y} l 6 -6 l 6 6 l -6 6 z" fill="#a74315"><title>Selected native query point</title></path>')
    return "".join(pieces) + "</svg>"
