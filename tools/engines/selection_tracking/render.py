"""Read a checked observation policy and follow compatible lifted source paths."""
from html import escape
import json
from pathlib import Path


def esc(value):
    return escape(str(value))


def word(symbols):
    return json.dumps(symbols, ensure_ascii=False) if symbols else "[] (silence)"


def sheet(source, index):
    return source["sheet_names"][index] if "sheet_names" in source else f"sheet {index}"


def history_figure(source, history):
    edges = {edge["id"]: edge for edge in source["edges"]}
    route = [edges[name] for name in history["edges"]]
    origins = range(source["degree"]) if source["task"] == "all" else [source.get("initial_sheet", 0)]
    tracks = []
    for origin in origins:
        positions = [origin]
        for edge in route:
            positions.append(edge["perm"][positions[-1]])
        tracks.append(positions)
    rails = sorted(set(value for positions in tracks for value in positions))
    gap = max([110] + [9 * len(edge["id"]) + 22 for edge in route])
    left = max(93, 10 * max(len(sheet(source, i)) for i in rails) + 16)
    width, height = left + max(1, len(route)) * gap + 47, 103 + 33 * len(rails)
    ys = {value: 67 + 33 * i for i, value in enumerate(rails)}
    svg = [f'<svg role="img" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<title>Sheet after each edge of this compatible source history</title>']
    for i in rails:
        y = ys[i]
        svg.append(f'<text x="{left-12}" y="{y+4}" text-anchor="end">{esc(sheet(source,i))}</text>')
        svg.append(f'<path d="M{left},{y}H{width-25}" stroke="#c6d4d8" fill="none"/>')
    controls = [source["initial_vertex"]] + [e["dst"] for e in route]
    for tick, control in enumerate(controls):
        x = left + gap * tick
        svg.append(f'<text x="{x}" y="22" text-anchor="middle">{tick}</text>')
        svg.append(f'<text x="{x}" y="{height-9}" text-anchor="middle">{esc(control)}</text>')
        if tick:
            svg.append(f'<text x="{x-gap/2}" y="42" text-anchor="middle">{esc(route[tick-1]["id"])}</text>')
    colors = ("#045d70", "#ab4c20", "#76509b", "#17734c")
    for i, positions in enumerate(tracks):
        points = " ".join(f"{left+gap*tick},{ys[v]}" for tick,v in enumerate(positions))
        svg.append(f'<polyline points="{points}" stroke="{colors[i%len(colors)]}" stroke-width="3" fill="none"/>')
        for tick, v in enumerate(positions):
            svg.append(f'<circle cx="{left+gap*tick}" cy="{ys[v]}" r="4" fill="{colors[i%len(colors)]}"/>')
    svg.append("</svg>")
    return "".join(svg), width, height


def histories(source, report):
    parts = ["<h2>Compatible source histories</h2><p>Each drawing gives one legal history for its answer. "
             "Follow a line from its initial sheet. Source edges are named above the lines and controls below.</p>"]
    for history in report["alternatives"]:
        control, images, _ = history["state"]
        answer = ", ".join(sheet(source, i) for i in images)
        svg, _, _ = history_figure(source, history)
        parts += [f"<h3>At {esc(control)} · {esc(answer)}</h3>", '<div class="scroll">' + svg + '</div>',
                  "<p>Source path · " + esc(" → ".join(history["edges"]) or "empty path") + "</p>"]
    return "".join(parts)


def save_paths(path, source, report):
    """Export the lifted paths as a single independently viewable SVG."""
    frames = []
    for witness in report["alternatives"]:
        graph, width, height = history_figure(source, witness)
        control, images, _ = witness["state"]
        caption = f"End at {control}: " + ", ".join(sheet(source, i) for i in images)
        frames.append((graph, max(width, 9 * len(caption) + 30), height, caption))
    width = max(width for _, width, _, _ in frames) + 24
    height = sum(height + 46 for _, _, height, _ in frames) + 12
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
             '<title>Compatible source paths for the same transcript</title>',
             '<rect width="100%" height="100%" fill="white"/>',
             '<style>text{font:13px system-ui,sans-serif;fill:#17333c} .caption{font-weight:bold}</style>']
    top = 0
    for graph, _, graph_height, caption in frames:
        parts += [f'<g transform="translate(12,{top+12})"><text x="0" y="15" class="caption">{esc(caption)}</text>',
                  '<g transform="translate(0,24)">', graph, '</g></g>']
        top += graph_height + 46
    path.write_text("".join(parts) + "</svg>", encoding="utf-8")


def checkpoints(report):
    rows = []
    for point in report["checkpoints"]:
        answer = ", ".join(f"{v} / {s}" for v, s in point["answers"])
        rows.append(f"<tr><th>{point['time']}</th><td>{'yes' if point['required'] else 'no'}</td>"
                    f"<td>{esc(point['status'])}</td><td>{esc(answer)}</td></tr>")
    return ("<h2>Checkpoints</h2><table><thead><tr><th>Tick</th><th>Answer due</th><th>Tracking</th>"
            "<th>Possible answers, control / sheet indices</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")


def controllers(cert):
    ctl = cert.get("controller") if "minimum_states" in cert else cert
    if not ctl or not ctl.get("feasible"):
        return "<p>" + esc(cert["reason"]) + "</p>"
    parts = ["<h2>Controller by tick</h2>"]
    for layer in ctl["layers"]:
        parts.append(f"<details><summary>Tick {layer['time']} · {len(layer['slots'])} reachable registers</summary>"
                     "<table><thead><tr><th>Register</th><th>Answer at deadline</th><th>Read</th>"
                     "<th>Report → next register</th></tr></thead><tbody>")
        actions = {row["register"]: row for row in layer["actions"]}
        for slot in layer["slots"]:
            action = actions.get(slot["register"], {})
            updates = ", ".join(f"{word(a['observation'])} → {a['register']}" for a in action.get("next", []))
            parts.append(f"<tr><td>{slot['register']}</td><td>{esc(slot.get('answer') or '—')}</td>"
                         f"<td>{esc(action.get('mode','—'))}</td><td>{esc(updates)}</td></tr>")
        parts.append("</tbody></table></details>")
    return "".join(parts)


def write_view(path: Path, source, report, command):
    name = source.get("name", "Selected object")
    if command == "plan":
        price = report["optimal_cost"]
        conclusion = ("No policy using this sensor menu meets every deadline." if price is None else
                      f"The minimum worst-case observation and retargeting cost is {price}.")
        data = {"nodes": report["nodes"], "root": report["root"], "deadlines": source["answer_times"],
                "sheetNames": source.get("sheet_names")}
        payload = json.dumps(data, ensure_ascii=True).replace("<", "\\u003c")
        body = ('<h2>Follow an observation</h2><p>Choose the mode before motion, then the report the reader '
                'actually receives. Costs shown include the worst remaining continuation.</p><div id="policy"></div>'
                '<button id="back" type="button">Back one observation</button> '
                '<button id="download" type="button">Save transcript</button>'
                f'<script id="data" type="application/json">{payload}</script>'
                '<h2>Illustrated observation sequence</h2><p>' +
                esc(" → ".join(f"{x['mode']} ({word(x['observation'])})" for x in report["example"]["transcript"])
                    or "No observation interval.") + "</p>" + histories(source, report["example"]))
    elif command == "trace":
        miss = report["first_unresolved_required_time"]
        conclusion = (f"At tick {report['end_time']} there are {len(report['answers'])} possible answers. "
                      + ("Every reached deadline has a unique answer." if miss is None else
                         f"The first missed deadline was tick {miss}."))
        body = ""
        if miss is not None:
            repair = report["repair"]
            if repair:
                alternatives = ", ".join(f"{a['mode']} (worst remaining cost {a['worst_remaining_cost']})"
                                         for a in repair["guaranteed_alternatives"])
                body = (f"<h2>Which earlier observation was needed?</h2><p>At tick {repair['time']}, "
                        f"{esc(repair['mode_used'])} reported {esc(word(repair['report']))}. After that report "
                        "the remaining menu could no longer guarantee all deadlines. From the same prior observations "
                        f"these modes would have preserved that guarantee: {esc(alternatives)}.</p>")
            else:
                body = "<p>The allowed menu had no policy guaranteeing all deadlines from the start.</p>"
        save_paths(path.with_name("paths.svg"), source, report)
        body += '<p><a href="paths.svg">Source paths as SVG</a></p>' + checkpoints(report) + histories(source, report)
    else:
        if command == "memory":
            minimum = report["minimum_states"]
            conclusion = ("No register capacity can meet all deadlines." if minimum is None else
                          f"The least capacity is {minimum} persistent states ({report['minimum_bits']} fixed-width bits).")
        else:
            outcome = "feasible" if report["feasible"] else "infeasible"
            conclusion = f"This device is {outcome} with {report['capacity']} register states and cost bound {report['cost_bound']}."
        body = controllers(report)
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    page = template.replace("<!--RESULT-->", body).replace("<!--SUBJECT-->", esc(name)).replace("<!--CLAIM-->", esc(conclusion))
    path.write_text(page, encoding="utf-8")
