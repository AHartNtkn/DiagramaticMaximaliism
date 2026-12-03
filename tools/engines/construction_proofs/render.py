"""Draw a checked multiset construction certificate using exact integer labels."""
import json
import xml.etree.ElementTree as ET


INK = "#18322f"
TEAL = "#08776a"
MUTED = "#506661"
PALE = "#cbd9d5"
PAPER = "#fafbf7"
MARGIN = 32


class Page:
    def __init__(self):
        self.root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", role="img",
                               attrib={"aria-labelledby": "atlas-title atlas-description"})
        ET.SubElement(self.root, "title", id="atlas-title").text = "Multiset construction atlas"
        ET.SubElement(self.root, "desc", id="atlas-description").text = (
            "Exact source rules, followed by translated production grids or residue thresholds "
            "for each accessible marker component. Arrows mean arbitrary further repetitions.")
        self.background = ET.SubElement(self.root, "rect", fill=PAPER)
        self.width = 800
        self.y = 52

    def text(self, x, y, value, size=14, color=INK, bold=False):
        node = ET.SubElement(self.root, "text", x=str(x), y=str(y), fill=color, attrib={
            "font-size": str(size), "font-family": "monospace",
            "font-weight": "bold" if bold else "normal"})
        node.text = value
        # All user-supplied labels are ASCII-escaped. Leave ample font fallback space.
        self.width = max(self.width, int(x + len(value) * size * .72 + MARGIN))

    def row(self, value, size=14, color=INK, bold=False):
        self.text(MARGIN, self.y, value, size, color, bold)
        self.y += size + 9

    def title(self, value):
        self.y += 13
        self.line(MARGIN, self.y - 20, MARGIN + 106, self.y - 20, TEAL, 3)
        self.y += 8
        self.row(value, 21, INK, True)

    def line(self, x, y, end_x, end_y, color=PALE, weight=1):
        ET.SubElement(self.root, "line", x1=str(x), y1=str(y), x2=str(end_x),
                      y2=str(end_y), stroke=color, attrib={"stroke-width": str(weight)})

    def dot(self, x, y, reached, **data):
        ET.SubElement(self.root, "circle", cx=str(x), cy=str(y), r="4.5",
                      fill=TEAL if reached else PAPER, stroke=TEAL if reached else MUTED,
                      attrib={f"data-{k}": str(v) for k, v in data.items()})

    def finish(self):
        height = self.y + 18
        self.root.attrib.update(width=str(self.width), height=str(height),
                                viewBox=f"0 0 {self.width} {height}")
        self.background.attrib.update(width=str(self.width), height=str(height))
        return ET.tostring(self.root, encoding="unicode") + "\n"


def vector(entries):
    return "(" + ", ".join(map(str, entries)) + ")"


def planar(page, source, chart):
    page.title("Translated production grids")
    i, j = chart["period_rules"]
    p, q = (vector(source["rules"][k]["v"]) for k in (i, j))
    page.row(f"Horizontal +p = {p} by R{i}     Vertical +q = {q} by R{j}")
    page.row("Each filled site is B + n p + m q. Both coordinates range over all integers ≥ 0.")
    page.row("Subtract the start from the target. Membership in any one grid suffices.")
    for order in chart["orders"]:
        a, b = order["coeff"]
        page.row(f'Carry {order["h"]} copies of R{order["rule"]} into {a} copies of R{i} and {b} of R{j}.',
                 color=MUTED)
    for base in chart["bases"]:
        x, y = MARGIN + 4, page.y + 48
        for k in range(3):
            page.line(x, y - 18*k, x + 58, y - 18*k)
            page.line(x + 18*k, y, x + 18*k, y - 50)
            for m in range(3):
                page.dot(x + 18*k, y - 18*m, True, n=k, m=m)
        page.text(x + 59, y + 4, "→", color=TEAL)
        page.text(x - 4, y - 50, "↑", color=TEAL)
        page.text(x + 96, y - 24, f'B = {vector(base["value"])}', 16, bold=True)
        terms = [f'{d} × R{o["rule"]}' for d, o in zip(base["digits"], chart["orders"]) if d]
        page.text(x + 96, y, "Base history   " + (" + ".join(terms) or "zero steps"), color=MUTED)
        page.y += 85


def threshold(page, summary, yield_rules, source, counter):
    if summary["empty"]:
        page.row("Increment 0 is the only attainable increment.", color=TEAL)
        return
    g, b, weights = summary["g"], summary["b"], summary["w"]
    by_yield = {}
    for rid in yield_rules:
        by_yield.setdefault(source["rules"][rid]["v"][counter], rid)
    ds = sorted(by_yield)
    page.row("Available increments   " + "   ".join(f"+{d} (R{by_yield[d]})" for d in ds))
    page.row(f"Increment k = {g} × (r + {b} j), j ≥ 0. Other counts are excluded.")
    page.row("Open = impossible    Filled = attainable    → = every later column")
    page.row(f"At a filled site, another +{g*b} advances one column.", color=MUTED)
    roots = [w // b for w in weights]
    # A large Apéry set can have a different boundary in every row.
    # Use three row-relative positions instead of a quadratic incidence matrix.
    relative = max(roots) > 8
    columns = [-1, 0, 1] if relative else list(range(max(roots) + 2))
    labels = ["t−1", "t", "t+1"] if relative else list(map(str, columns))
    if relative:
        page.row("Each row uses its own threshold column t. Earlier nonnegative columns are open.")
    spacing = 48 if relative else 36
    x0 = MARGIN + max(76, 12 * (len(str(b)) + 3))
    detail = x0 + len(columns) * spacing + 34
    page.text(MARGIN, page.y, "r  /  j", color=MUTED)
    for col, label in enumerate(labels):
        page.text(x0 + col * spacing - 3, page.y, label, color=MUTED)
    page.text(detail, page.y, "First attainable k and how to reach it", color=MUTED)
    page.y += 28
    for r, (w, first) in enumerate(zip(weights, roots)):
        y = page.y - 4
        page.text(MARGIN, page.y, str(r))
        boundary_column = 1 if relative else first
        page.line(x0 + boundary_column * spacing, y, detail - 26, y, TEAL)
        for col, position in enumerate(columns):
            index = first + position if relative else position
            if index < 0:
                continue
            page.dot(x0 + col * spacing, y, index >= first, residue=r, column=index, increment=g*(r+b*index))
        page.text(detail - 28, page.y, "→", color=TEAL)
        pred = summary["pred"][r]
        reason = "zero steps" if pred is None else (
            f'row {pred["residue"]} first + {ds[pred["yield"]]} via R{by_yield[ds[pred["yield"]]]}')
        annotation = f"   t = {first}" if relative else ""
        page.text(detail, page.y, f"{g*w}{annotation}   ·   {reason}")
        page.y += 24
    page.row("Closure check for each available d and row r:", color=MUTED)
    page.row(f"first[(r + d/{g}) mod {b}] ≤ first[r] + d. Starting at 0 preserves the thresholds.",
             color=MUTED)


def counters(page, source, chart):
    c = chart["counter"]
    page.title(f"Counter s{c} with conserved total of other species")
    page.row("Zero or one marker selects the applicable group below. Subtract the initial counter.")
    if chart["dormant_rules"]:
        ids = ", ".join(f"R{i}" for i in chart["dormant_rules"])
        page.row(f"At least two input markers required   {ids}", color=MUTED)
    page.row("Zero markers", 17, bold=True)
    threshold(page, chart["zero_summary"], chart["global_rules"], source, c)
    for component in chart["components"]:
        page.y += 12
        page.row("One marker   " + "  ·  ".join(f"s{i}" for i in component["vertices"]), 17, bold=True)
        page.row("Start and finish in this group. These zero-yield routes join each vertex to the root.")
        page.row(f'Root s{component["root"]}', color=MUTED)
        for tree, reverse in (("out_tree", False), ("in_tree", True)):
            for edge in component[tree]:
                s, t = edge["parent"], edge["vertex"]
                if reverse:
                    s, t = t, s
                page.row(f's{s}  ── R{edge["rule"]} ──→  s{t}', color=MUTED)
        threshold(page, component["summary"], chart["global_rules"] + component["yield_rules"], source, c)


def draw(certificate):
    """Render all charts of a previously checked certificate, before any query."""
    source = certificate["source"]
    page = Page()
    page.row("Multiset construction atlas", 27, bold=True)
    page.row("A rule may fire when its entire input is present. Unconsumed inventory carries through.")
    page.title("Source coordinates and rule guards")
    for i, name in enumerate(source["species"]):
        page.row(f"s{i}   {json.dumps(name, ensure_ascii=True)}")
    for i, rule in enumerate(source["rules"]):
        page.row(f'R{i}   {vector(rule["u"])}  →  {vector(rule["v"])}')
    for chart in certificate["charts"]:
        if chart["kind"] == "production2":
            planar(page, source, chart)
        else:
            counters(page, source, chart)
    if not certificate["charts"]:
        page.row("No exact chart compiled. Identical endpoints have the zero-step history.", color=MUTED)
    return page.finish()
