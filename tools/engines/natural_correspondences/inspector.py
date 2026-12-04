"""Draw selected native items, their collision laws and the information left after a merger."""

from html import escape
import json


def node(expr, term):
    kind = expr["kind"]
    if kind == "atom":
        return term, []
    if kind == "iterate":
        if not expr["height"]:
            return term, []
        child = {**expr, "height": expr["height"] - 1}
        kind = "triple"
    elif kind in ("power", "blocks", "triple"):
        child = expr["args"][0]
    if kind == "triple":
        if term["kind"] == "singleton":
            return "one", [node(child, term["label"])]
        if term["kind"] == "ordered_pair":
            return "ordered pair", [("first", [node(child, term["first"])]),
                                    ("second", [node(child, term["second"])])]
        return term["color"] + " triple", [node(child, t) for t in term["labels"]]
    if kind == "power":
        return "record", [(str(i), [node(child, v)]) for i, v in enumerate(term)]
    if kind == "blocks":
        return "equal-label blocks", [("{" + ", ".join(map(str, slots)) + "}", [node(child, v)])
                                      for slots, v in term]
    if kind == "sum":
        return "tag " + str(term[0]), [node(expr["args"][term[0]], term[1])]
    if kind == "product":
        return "product", [(str(i), [node(x, t)]) for i, (x, t) in enumerate(zip(expr["args"], term))]
    if term["kind"] == "colored_multiset":
        return term["color"] + " multiset", [(f"{weight} copies", [(v, [])]) for v, weight in term["weights"]]
    return term["kind"], [(v, []) for v in term.get("entries", term.get("labels", []))]


def tree(mark):
    caption, children = mark
    descendants = "<ul>" + "".join(tree(c) for c in children) + "</ul>" if children else ""
    return "<li><span>" + escape(str(caption)) + "</span>" + descendants + "</li>"


def panel(title, expr, value):
    return f'<div><h3>{escape(title)}</h3><ul class="tree">{tree(node(expr, value))}</ul></div>'


def render(source, query, result):
    method = result["method"]
    side = query.get("side", "left")
    other = "right" if side == "left" else "left"
    stages = []
    for i, stage in enumerate(result["trace"]):
        mapping = query.get("maps", [])[i - 1] if i else {}
        title = "Initial selection" if not i else f"After label map {i}"
        law = ", ".join(f"{escape(k)} → {escape(v)}" for k, v in mapping.items())
        parts = [f"<h2>{title}</h2>", f"<p>{law}</p>" if law else "", '<div class="columns">',
                 panel(f"Selected {side} item", source[side], stage["source"]),
                 panel(f"Partner in the {other} description", source[other], stage["partner"]), "</div>"]
        if "possible_partners" in stage:
            parts.append(f"<p>{stage['possible_partners']} distinct native partners, requiring "
                         f"{stage['whole_partner_bits']} bits to retain the whole selection.</p>")
        if "selected_position" in stage:
            pos = stage["selected_position"]
            parts.append(f"<p>Selected trial {pos['position']} has label {escape(pos['label'])}. "
                         f"Its block contains positions {', '.join(map(str, pos['block']))}.</p>")
        if "chart" in stage:
            chart = stage["chart"]
            parts.append(f"<p>{chart['count']} possible partners for this source after synchronized histories. "
                         f"Retain rank {chart['selected']['rank']} using {chart['bits']} bits. "
                         f"Exchange the readings and retain rank {stage['return_rank']} to recover the source.</p>")
            if "outer_readout" in stage:
                policy = stage["outer_readout"]
                parts.append(f"<p>To read only the outer constructor after any later identifications, "
                             f"retain class {policy['selected_class']} using {policy['bits']} bits.</p>")
                if policy["separating_mergers"]:
                    witness = policy["separating_mergers"][0]
                    mapping = ", ".join(f"{escape(k)} → {v}" for k, v in witness["label_map_to_classes"].items())
                    parts.append(f"<p>The identification {mapping} separates this reading from class "
                                 f"{witness['other_class']}. One outer pair collapses to a singleton.</p>")
            rows = []
            for index, record in enumerate(chart["types"]):
                formula = ("label " + str(record["label"]) if record["kind"] == "leaf" else
                           "children " + ", ".join(str(k) for k in record["children"]))
                rows.append(f"<tr><td>{index}</td><td>{escape(formula)}</td><td>{record['count']}</td></tr>")
            parts.append("<details><summary>Why this many partners?</summary>"
                         "<p>Multiply the two child counts. Double the result only for different unordered child types.</p>"
                         "<table><tr><th>Subtree type</th><th>Construction</th><th>Possible readings</th></tr>"
                         + "".join(rows) + "</table></details>")
        stages.append(f'<section id="stage-{i}">' + "".join(parts) + "</section>")
    evidence = ""
    if "collision_rule" in result:
        rows = result["collision_rule"]["evidence"]
        evidence = ("<h2>Merge two of three labels</h2><table><tr><th>Triple color</th>"
                    "<th>Roles on the left</th><th>Roles on the right</th></tr>" +
                    "".join(f"<tr><td>{r['color']}</td><td>{', '.join(r['source'])}</td>"
                            f"<td>{', '.join(r['target'])}</td></tr>" for r in rows) + "</table>")
    if "alignment" in result:
        a = result["alignment"]
        evidence += (f"<h2>Comparison on full supports</h2><p>{len(a['solutions'])} complete natural alignments. "
                     "An alignment must be a bijection on each shape table and commute with every surjection.</p>")
        if result.get("obstruction"):
            evidence += f"<p>{escape(result['obstruction'])}.</p>"
            if "shape_witness" in result:
                w = result["shape_witness"]
                evidence += (f"<p>On {len(w['labels'])} labels: {escape(w['kind'])}. "
                             f"The left has {w['left_count']} and the right {w['right_count']}.</p>"
                             "<details><summary>Native shapes in the failed comparison</summary><pre>"
                             + escape(json.dumps(w, indent=2, ensure_ascii=False)) + "</pre></details>")
        else:
            evidence += f"<p>The selected alignment has index {result['selected_alignment']}.</p>"
        pairs = "".join(f"<tr><th>{n}</th><td>{x}</td><td>{y}</td></tr>"
                        for n, (x, y) in enumerate(a["shape_sizes"]))
        evidence += "<table><tr><th>Support size</th><th>Left shapes</th><th>Right shapes</th></tr>" + pairs + "</table>"
    if method == "named positions":
        evidence = ("<p>Every position belongs to exactly one block. When its label changes, move it to the block "
                    "carrying the new label. Reading the label of each position recovers the record.</p>")
    links = " · ".join(f'<a href="#stage-{i}">{"Initial selection" if i == 0 else "Map " + str(i)}</a>'
                       for i in range(len(stages)))
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>Follow a selected correspondence</title><style>body{font:1rem/1.5 system-ui;margin:2rem auto;'
            'max-width:72rem;padding:0 1rem;color:#17363c}h1,h2,h3{line-height:1.18}.columns{display:grid;'
            'grid-template-columns:repeat(auto-fit,minmax(min(19rem,100%),1fr));gap:1rem}.columns>div{background:#edf4f3;'
            'padding:.8rem 1rem;overflow:auto}section{border-top:1px solid #aabcb9;margin-top:2rem}li{list-style:none}'
            '.tree,.tree ul{margin:.25rem 0;padding-left:.9rem}.tree ul{border-left:1px solid #397c87}.tree li li:before{'
            'content:"";display:inline-block;width:.7rem;border-top:1px solid #397c87;vertical-align:middle;margin-left:-.9rem;'
            'margin-right:.2rem}table{border-collapse:collapse}th,td{text-align:left;padding:.3rem .8rem;'
            'border-bottom:1px solid #b6c6c3}a{color:#245c78}pre{overflow:auto}</style>'
            f'<main><h1>Follow a selected correspondence</h1><p>{escape(method.capitalize())}</p>'
            + evidence + '<nav>' + links + '</nav>' + "".join(stages)
            + '<details><summary>Input descriptions and selection</summary><pre>'
            + escape(json.dumps({"source": source, "selection": query}, ensure_ascii=False, indent=2))
            + '</pre></details></main></html>\n')
