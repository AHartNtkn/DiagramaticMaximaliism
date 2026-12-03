"""Render the discovered quotients or the row comparisons of a selected type."""
import unicodedata
import xml.etree.ElementTree as ET

from affine import AffineView, recognize
from partitions import Model


def render(raw, result):
    left, right = (Model.from_json(raw[side]) for side in ("left", "right"))
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", role="img",
                     attrib={"aria-labelledby": "heading"})
    ET.SubElement(svg, "title", id="heading").text = "Shared command views"
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="#fbfaf5")
    y, width = 18, 560

    def line(label, *, size=16, bold=False, x=24, color="#17314a", code=False):
        nonlocal width
        label = str(label)
        node = ET.SubElement(svg, "text", x=str(x), y=str(y), fill=color, attrib={
            "font-family": "monospace" if code else "sans-serif",
            "font-size": str(size), "font-weight": "bold" if bold else "normal"})
        node.text = label
        units = sum(1 if unicodedata.east_asian_width(c) in ("F", "W") else 0.75 for c in label)
        width = max(width, int(x + units * size) + 28)

    def heading(label):
        nonlocal y
        y += 32
        line(label, size=20, bold=True)

    def row(label):
        nonlocal y
        y += 25
        line(label)

    heading("Shared command views")
    selected = result.get("selection")
    if not selected:
        row(f'{result["finest_count"]} finest witnessed descriptions')
        for kind in result["types"]:
            count = kind.get("state_count") or len(kind["target"]["states"])
            qualifier = "maximal" if kind["maximal"] else "admits a finer target"
            row(f'Target {kind["id"]} · {count} states · {qualifier}')
    elif result["method"] == "affine":
        cert = recognize(left, right)
        view = AffineView.build(cert, selected["target"]["kernel"])
        stage = view.start()
        row("A pair is possible exactly when its two row codes agree.")
        gap = max(250, 100 + 14 * max(map(len, left.states + right.states)))

        def panel(title, state):
            nonlocal y
            bits = state.mark_bits
            ET.SubElement(svg, "line", x1="24", x2=str(2*gap), y1=str(y + 11),
                          y2=str(y + 11), stroke="#c4d1ca")
            heading(f'{title} · {bits} {"bit" if bits == 1 else "bits"}')
            y += 27
            for column, names, mark in ((0, left.states, state.left_mark),
                                        (1, right.states, state.right_mark)):
                xpos = 24 + column * gap
                line("Right" if column else "Left", x=xpos, bold=True)
                start = y
                for i, name in enumerate(names):
                    y += 24
                    value = format(mark(i), f"0{bits}b") if bits else "ε"
                    ET.SubElement(svg, "rect", x=str(xpos - 4), y=str(y - 16),
                                  width=str(max(29, 10 * bits + 10)), height="20",
                                  rx="3", fill="#d9eee6")
                    line(value, x=xpos, code=True, bold=True, color="#00684f")
                    line(name, x=xpos + max(38, 12 * bits + 15))
                y = start
            y += max(left.size, right.size) * 24

        panel("Before selection", stage)
        if selected["retained_pairs"]:
            a, b = selected["retained_pairs"][0]
            anchored = stage.retain(left.states.index(a), right.states.index(b))
            panel(f"After pairing {a} with {b}", anchored)
    else:
        maps = selected["retained_maps"]
        heading(f'Target {selected["target_type"]} · {len(maps)} retained witnesses')
        row("Partners across retained witnesses (• means forced)")
        for a in left.states:
            cells = []
            for b in right.states:
                agrees = [m["left_map"][a] == m["right_map"][b] for m in maps]
                if any(agrees):
                    cells.append(("• " if all(agrees) else "") + b)
            row(f'{a}   →   {", ".join(cells)}')

    if selected:
        for event in selected["attempts"]:
            a, b = event["pair"]
            verdict = "retained" if event["accepted"] else "refused"
            row(f"{a} / {b}   {verdict}")
        for query in selected["queries"]:
            a, b = query["pair"]
            verdict = "forced" if query["forced"] else "possible" if query["possible"] else "impossible"
            row(f"{a} / {b}   {verdict}")
    height = y + 30
    svg.set("viewBox", f"0 0 {width} {height}")
    svg.set("width", str(width))
    svg.set("height", str(height))
    return ET.tostring(svg, encoding="unicode") + "\n"
