"""Generate alternative depictions and connect each quality judgment to its marks."""
import base64
import html
import json
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

from .audit import compare_svgs, safe_svg, validate

INK = "#243448"
BLUE = "#25618a"
TILES = {"TL": "#e9bf9d", "TR": "#a8cbd6", "BL": "#b7d1b3", "BR": "#e8d597"}
HERE = Path(__file__).resolve().parent


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def canvas(width, height):
    return ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")


def label(svg, ident, value, x, y, anchor="middle"):
    element(svg, "text", id=ident, x=x, y=y, text_anchor=anchor,
            dominant_baseline="central", font_family="sans-serif", font_size=16, fill=INK).text = value


def pair_map(records):
    return {(e["from"], e["to"]): e["id"] for e in records}


def validated(brief):
    try:
        validate(brief)
    except (TypeError, KeyError) as exc:
        raise ValueError(f"Malformed mark correspondences: {exc}") from exc
    return brief


def bind(source):
    if not isinstance(source, dict):
        raise ValueError("Expected a JSON object describing a relation or an area tiling.")
    brief = dict(source)
    brief.pop("designs", None)
    brief.setdefault("resolution", 2)
    kind = brief.get("kind")
    allowed = {"kind", "resolution"} | ({"width","height","tiles","labels","frame"} if kind == "area_tiling"
                                        else {"left","right","pairs","nodes","labels","edges","matrix"})
    extra = set(brief) - allowed
    if extra:
        raise ValueError(f"Unsupported comparison fields {sorted(extra)}")
    resolution = brief["resolution"]
    if type(resolution) not in (int, float) or (type(resolution) is float and not math.isfinite(resolution)) or resolution <= 0:
        raise ValueError("resolution must be a finite positive number of SVG units.")
    if brief.get("kind") == "area_tiling":
        for field in ("width", "height"):
            value = brief.get(field)
            if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)) or value <= 0:
                raise ValueError(f"{field} must be a finite positive number")
        brief.setdefault("tiles", {k: f"tile-{k}" for k in TILES})
        brief.setdefault("labels", {k: f"label-{k}" for k in TILES})
        brief.setdefault("frame", "whole")
        return validated(brief)
    if brief.get("kind") != "relation":
        raise ValueError("Expected kind relation or area_tiling.")
    left, right, pairs = (brief.get(k) for k in ("left", "right", "pairs"))
    if not all(isinstance(side, list) and side and all(isinstance(v, str) and v for v in side)
               for side in (left, right)):
        raise ValueError("Supply two nonempty lists of named relation elements.")
    names = left + right
    if len(set(names)) != len(names):
        raise ValueError("The left and right element names must be distinct.")
    if not isinstance(pairs, list) or not all(isinstance(p, list) and len(p) == 2
                                              and p[0] in left and p[1] in right for p in pairs):
        raise ValueError("Each relation pair must name one left and one right element.")
    if len(set(map(tuple, pairs))) != len(pairs):
        raise ValueError("A relation pair occurs twice.")
    def ids(prefix, items):
        return {v: f"{prefix}-{i}" for i, v in enumerate(items)}

    def bindings(prefix):
        return [{"from": a, "to": b, "id": f"{prefix}-{i}"} for i, (a, b) in enumerate(pairs)]
    brief.setdefault("nodes", ids("node", names))
    brief.setdefault("labels", ids("label", names))
    brief.setdefault("edges", bindings("edge"))
    brief.setdefault("matrix", {"rows": ids("row", left), "columns": ids("col", right), "dots": bindings("dot")})
    return validated(brief)


def relation_wires(b, right):
    left = b["left"]
    margin = 36 + 20 * max(len(v) for v in left + right)
    width = max(360, 2 * margin + 160)
    height = max(150, 66 * max(len(left), len(right)))
    svg = canvas(width, height)
    points = {}
    for side, x in ((left, margin), (right, width-margin)):
        for i, v in enumerate(side):
            points[v] = (x, round((i+0.5) * height / len(side), 6))
    ids = pair_map(b["edges"])
    for a, z in b["pairs"]:
        x, y = points[a]
        x2, y2 = points[z]
        element(svg, "line", id=ids[a,z], x1=x, y1=y, x2=x2, y2=y2, stroke=BLUE, stroke_width=2)
    for side, offset, anchor in ((left, -15, "end"), (right, 15, "start")):
        for v in side:
            x,y = points[v]
            element(svg, "circle", id=b["nodes"][v], cx=x, cy=y, r=5, fill=INK)
            label(svg, b["labels"][v], v, x+offset, y, anchor)
    return ET.tostring(svg, encoding="unicode")


def relation_matrix(b):
    left, right = b["left"], b["right"]
    margin = max(64, 36+max(map(len, left))*20)
    step = max(62, 20+max(map(len, right))*20)
    width = max(245, margin + len(right)*step + 28)
    height = max(150, 62+len(left)*45)
    svg = canvas(width, height)
    xs = {v: margin + (i+.5)*step for i,v in enumerate(right)}
    ys = {v: 60 + i*45 for i,v in enumerate(left)}
    m = b["matrix"]
    for v,y in ys.items():
        label(svg, m["rows"][v], v, margin-16, y, "end")
    for v,x in xs.items():
        label(svg, m["columns"][v], v, x, 24)
    dots = pair_map(m["dots"])
    for a,z in b["pairs"]:
        element(svg, "circle", id=dots[a,z], cx=xs[z], cy=ys[a], r=5, fill=BLUE)
    return ET.tostring(svg, encoding="unicode")


def tiling(b, staggered=False, clipped=False):
    w, h = b["width"], b["height"]
    # Separate axis calibration remains valid for this area-sum argument.
    # Integer boundaries keep adjacent rectangles exact in the serialized SVG.
    ratio = w / h
    if ratio >= 340 / 225:
        w, h = 340, max(110, round(340 / ratio))
    else:
        w, h = max(160, round(225 * ratio)), 225
    x,y = 25,25
    H = h // 2
    a = round(w*.40)
    c = round(w*(.67 if staggered else .40))
    rects = {"TL": (x,y,a,H), "TR": (x+a,y,w-a,H),
             "BL": (x,y+H,c,h-H), "BR": (x+c,y+H,w-c,h-H)}
    svg = canvas(math.ceil(w+50), math.ceil(h+50))
    if clipped:
        defs = element(svg, "defs")
        clip = element(defs, "clipPath", id="proof-crop")
        element(clip, "rect", x=x,y=y,width=c,height=h)
    for name,(tx,ty,tw,th) in rects.items():
        attrs = {"clip_path": "url(#proof-crop)"} if clipped and name == "BR" else {}
        element(svg, "rect", id=b["tiles"][name], x=tx, y=ty, width=tw, height=th, fill=TILES[name], **attrs)
    element(svg, "rect", id=b["frame"], x=x,y=y,width=w,height=h,fill="none",stroke=INK,stroke_width=2)
    for name,(tx,ty,tw,th) in rects.items():
        label(svg, b["labels"][name], name, tx+tw/2, ty+th/2)
    return ET.tostring(svg, encoding="unicode")


def generate(b):
    if b["kind"] == "relation":
        return {"Listed order": relation_wires(b, b["right"]),
                "Reversed order": relation_wires(b, list(reversed(b["right"]))),
                "Incidence matrix": relation_matrix(b)}
    return {"Aligned cuts": tiling(b), "Staggered cuts": tiling(b, staggered=True),
            "Clipped tile": tiling(b, staggered=True, clipped=True)}


def read_json(path):
    def distinct(pairs):
        obj = {}
        for k,v in pairs:
            if k in obj:
                raise ValueError(f"Duplicate brief field {k!r}")
            obj[k] = v
        return obj
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def render_comparison(brief, reports, images):
    cards = []
    for name, result in reports["designs"].items():
        if name in images:
            image_url = "data:image/svg+xml;base64," + base64.b64encode(images[name].encode()).decode()
            visual = (f'<div class="picture"><div class="art"><img src="{image_url}" '
                      f'alt="{html.escape(name, quote=True)}"><div class="overlay" aria-hidden="true"></div></div></div>')
        else:
            visual = '<p class="missing">This figure falls outside the supported drawing language.</p>'
        status = result.get("status", "unsupported").lower()
        verdict = ("All requested readings available" if result.get("adequate") else "A requested reading is unavailable"
                   ) if status == "supported" else "Unsupported figure"
        cards.append(f'<article data-name="{html.escape(name, quote=True)}"><h2>{html.escape(name)}</h2><p class="verdict">{verdict}</p>'
                     + visual + '<div class="judgments"></div><p class="explanation" aria-live="polite"></p></article>')
    if brief["kind"] == "relation":
        task = "Read the finite relation"
        desc = "Inspect which left elements are related to which right elements. An intersection between unrelated routes can be visible even though it adds no incidence."
    else:
        task = "Read the area argument"
        desc = (f"The four piece areas should sum to the area of a {brief['width']} × {brief['height']} rectangle. "
                "Each row may be cut at a different horizontal position. Does the drawing show complete coverage with disjoint interiors?")
    data = json.dumps(reports, ensure_ascii=False).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = (HERE / "comparison.html").read_text(encoding="utf-8")
    values = {"TASK": task, "DESCRIPTION": desc, "RESOLUTION": html.escape(str(brief["resolution"])),
              "CARDS": "".join(cards), "REPORT": data}
    return re.sub(r"\{\{([A-Z]+)\}\}", lambda m: values[m.group(1)], template)


def compare_figures(source_path, directory):
    """Write a self-contained workbench to an existing, caller-owned staging directory."""
    source_path, directory = Path(source_path), Path(directory)
    source = read_json(source_path)
    brief = bind(source)
    if "designs" in source:
        paths = source["designs"]
        if not isinstance(paths, dict) or len(paths) < 2 or not all(
            isinstance(k, str) and k.strip() and isinstance(v, str) and v for k,v in paths.items()
        ):
            raise ValueError("designs must map at least two names to SVG files.")
        svgs = {name: (source_path.parent / path).read_text(encoding="utf-8") for name,path in paths.items()}
    else:
        svgs = generate(brief)
    report = compare_svgs(brief, svgs)
    names, images = {}, {}
    for i,(name,raw) in enumerate(svgs.items(), 1):
        if report["designs"][name]["status"].lower() == "supported":
            images[name] = safe_svg(raw)
            filename = f"figure-{i}.svg"
        else:
            filename = f"figure-{i}.svg.txt"
        (directory/filename).write_text(images.get(name, raw), encoding="utf-8")
        names[name] = filename
    write_json(directory/"replay.json", {**brief, "designs": names})
    write_json(directory/"report.json", report)
    (directory/"index.html").write_text(render_comparison(brief, report, images), encoding="utf-8")
    supported = len(images)
    return {"status": "CHECKED" if supported == len(svgs) else "PARTIAL" if supported else "UNSUPPORTED",
            "supported": supported, "candidates": len(svgs), "workbench": "index.html",
            "report": "report.json", "replay": "replay.json", "dominance": report.get("dominance", [])}
