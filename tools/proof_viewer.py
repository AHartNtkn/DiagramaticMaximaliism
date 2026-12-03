"""Build or replay an inspectable proof for a moving affine line and a horizontal segment."""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from audit import load_exact_json

ENGINE = Path(__file__).resolve().parent / "engines" / "dynamic_proof_repair"
T = ["var", "t"]
OUT = ["var", "out"]


def rational(value):
    if type(value) is int or isinstance(value, str) and re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", value):
        return F(value)
    raise ValueError("Use an integer or a rational string for each coefficient or endpoint")


def inputs(brief):
    if not isinstance(brief, dict) or set(brief) != {"schema", "subject", "task"} or brief["schema"] != "dm.design/1":
        raise ValueError("Expected a dm.design/1 subject and task")
    subject, task = brief["subject"], brief["task"]
    if not isinstance(subject, dict) or set(subject) != {"kind", "slope", "intercept", "segment", "parameter_domain"} or subject["kind"] != "moving_line_segment":
        raise ValueError("Specify slope, intercept, segment and parameter_domain for moving_line_segment")
    if not isinstance(task, dict) or task.get("kind") != "prove_intersection" or task.keys() - {"kind", "max_cells"}:
        raise ValueError("Expected a prove_intersection task with optional max_cells")
    if "max_cells" in task and (type(task["max_cells"]) is not int or task["max_cells"] < 1):
        raise ValueError("max_cells must be a positive integer")
    arrays = []
    for name in ("slope", "intercept", "segment", "parameter_domain"):
        raw = subject[name]
        if not isinstance(raw, list) or not raw:
            raise ValueError(f"{name} must be a nonempty list")
        values = [rational(x) for x in raw]
        if name in ("segment", "parameter_domain") and (len(values) != 2 or values[0] > values[1]):
            raise ValueError(f"{name} must have two increasing or equal endpoints")
        arrays.append(values)
    return arrays


def expr(coefficients):
    value = str(coefficients[-1])
    for c in reversed(coefficients[:-1]):
        value = ["add", str(c), ["mul", T, value]]
    return value


def native_spec(brief):
    slope, intercept, (left, right), (lo, hi) = inputs(brief)
    m, b = expr(slope), expr(intercept)
    def height(x):
        return ["add", ["mul", m, x], b]
    lo_x, hi_x = str(left), str(right)
    limits = {"max_nodes": 1, "max_branches": 1}
    if "max_cells" in brief["task"]:
        limits["max_cells"] = brief["task"]["max_cells"]
    # An affine height on a closed interval attains zero iff its endpoint
    # heights bracket zero, including coincident lines and point segments.
    return {
        "schema": "q115-v1", "parameters": ["t"],
        "base_domain": ["and", ["ge", T, str(lo)], ["le", T, str(hi)]],
        "claim": ["le", ["mul", height(lo_x), height(hi_x)], 0],
        "witness_condition": ["and", ["ge", OUT, lo_x], ["le", OUT, hi_x], ["eq", height(OUT), 0]],
        "constructors": {
            "intercept": {"args": [], "value": ["div", ["neg", b], m], "requires": True},
            "left_endpoint": {"args": [], "value": lo_x, "requires": True}},
        "policies": [{"id": "base", "constructors": ["intercept", "left_endpoint"]}],
        "candidate": {"nodes": [{"op": "intercept", "args": []}]},
        "guards": {"horizontal": ["eq", m, 0]}, "limits": limits}


def evaluate(coefficients, t):
    result = F(0)
    for c in reversed(coefficients):
        result = result * t + c
    return result


def representative(sample, known):
    if sample["kind"] == "rational":
        return F(sample["value"])
    lo, hi = F(sample["lo"]), F(sample["hi"])
    poly = list(map(F, sample["poly"]))
    # A convenient rational guess is used only after exact root verification.
    midpoint = (lo + hi) / 2
    for q in [*known, F(0), midpoint, *(midpoint.limit_denominator(k) for k in range(1, 33))]:
        if lo < q < hi and evaluate(poly, q) == 0:
            return q
    return None


def poly_text(coefficients, variable="t"):
    terms = []
    for i, c in enumerate(coefficients):
        if not c:
            continue
        magnitude = str(abs(c))
        power = variable + (f"^{i}" if i > 1 else "") if i else ""
        term = ((magnitude if not power or abs(c) != 1 else "") +
                ("·" if power and abs(c) != 1 else "") + power)
        if terms:
            terms.append((" − " if c < 0 else " + ") + term)
        else:
            terms.append(("−" if c < 0 else "") + term)
    return "".join(terms) or "0"


def make_frames(brief, cert):
    slope, intercept, (left, right), bounds = inputs(brief)
    diagnosis = cert["diagnosis"]
    left_valid = next(p["valid_cells"] for p in cert["programs"] if p["nodes"] == [{"op":"left_endpoint","args":[]}])
    def boundary(j):
        sample = cert["cells"][j]["sample"]
        q = representative(sample,bounds)
        if q is not None:
            return str(q)
        return "root of " + poly_text(list(map(F,sample["poly"]))) + " in (" + sample["lo"]+", "+sample["hi"]+")"
    frames = []
    for i in cert["domain_cells"]:
        c = cert["cells"][i]
        sample = c["sample"]
        t = representative(sample, bounds)
        if c["kind"] == "sector" and 0 < i < len(cert["cells"]) - 1:
            lower, upper = (cert["cells"][j]["sample"] for j in (i-1, i+1))
            lo = F(lower["hi"] if lower["kind"] == "algebraic" else lower["value"])
            hi = F(upper["lo"] if upper["kind"] == "algebraic" else upper["value"])
            if lo < hi:
                middle = (lo+hi)/2
                for den in range(1, 33):
                    q = middle.limit_denominator(den)
                    if lo < q < hi:
                        t = q
                        break
        truth = i in cert["claim_cells"]
        defined = i not in diagnosis["singularity_cells"]
        good = i in diagnosis["valid_cells"]
        repaired = not good and i in left_valid and truth
        if not truth:
            diagnosis_text = "False claim · the line misses the segment."
        elif not defined:
            diagnosis_text = "Undefined construction · the line coincides with the horizontal axis."
        else:
            diagnosis_text = "Proved · the calculated intercept lies in the segment."
        if t is None:
            parameter = "the root of " + poly_text(list(map(F, sample["poly"]))) + " in (" + sample["lo"] + ", " + sample["hi"] + ")"
            geometry = None
        else:
            parameter = str(t)
            m, b = evaluate(slope, t), evaluate(intercept, t)
            a, z = m * left + b, m * right + b
            x = -b / m if m else None
            if (a*z <= 0) != truth or bool(m) != defined or (x is not None and left <= x <= right) != good or (a == 0) != (i in left_valid):
                raise ValueError("Source geometry disagrees with the checked parameter cell")
            geometry = {"m":str(m), "b":str(b), "a":str(a), "z":str(z), "x":str(x) if x is not None else None}
        region = "t = "+parameter if c["kind"] == "section" else boundary(i-1)+" < t < "+boundary(i+1)
        frames.append({"region":region,"cell":i, "kind":c["kind"], "parameter":parameter, "sample":sample, "truth":truth,
                       "defined":defined, "good":good, "repair":repaired, "geometry":geometry, "diagnosis":diagnosis_text})
    return frames


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")


def checked(directory):
    source, certificate = directory/"proof-input.json", directory/"proof-certificate.json"
    proc = subprocess.run([sys.executable, "-B", "-I", str(ENGINE/"checker.py"), str(source), str(certificate)],
                          capture_output=True, text=True)
    result = json.loads(proc.stdout)
    if proc.returncode or result.get("valid") is not True:
        raise ValueError("Proof checker rejected the construction: "+str(result["errors"]))
    return result


def coordinate_figure(frame, segment):
    left, right = segment
    geom = frame["geometry"]
    if geom is None:
        return ('<p>The parameter is specified by its isolating interval. Select a proof step to inspect its '
                'checked conditions. No approximate coordinates are drawn at this algebraic boundary.</p>')
    m, b = F(geom["m"]), F(geom["b"])
    span = right-left or F(1)
    lo, hi = left-span/2, right+span/2
    def screen_x(x):
        return 40+520*(x-lo)/(hi-lo)
    def px(x):
        return f"{float(screen_x(x)):.3f}"
    extent = max(abs(m*lo+b), abs(m*hi+b)) or F(1)
    def screen_y(y):
        return 135-100*y/extent
    def py(y):
        return f"{float(screen_y(y)):.3f}"
    a, z = F(geom["a"]), F(geom["z"])
    intercept = F(geom["x"]) if geom["x"] is not None else None
    # Stroke width and marker radii are expressed in this same 600-unit
    # viewBox. Keep the canvas at least that wide when it scrolls on mobile.
    # Algebraically distinct coordinates too close to separate need an order
    # reading; plotting rounded or overlapping circles would assert contact.
    unresolved_height = any(0 < abs(screen_y(h)-screen_y(0)) < 14 for h in (a,z))
    unresolved_position = intercept is not None and any(
        0 < abs(screen_x(intercept)-screen_x(x)) < 14 for x in (left,right))
    if unresolved_height or unresolved_position:
        order = {}
        for role,x in [("left endpoint",left),("right endpoint",right),("axis intercept",intercept)]:
            if x is not None:
                order.setdefault(x,[]).append(role)
        ordered = " &lt; ".join(" = ".join(names) + f" ({x})" for x,names in sorted(order.items()))
        return ('<div class="order-figure" data-reading="unresolved-at-display-scale">'
                '<p><strong>Unresolved at drawing scale.</strong> Distinct features would overlap. '
                'Read their exact order instead.</p><p data-mark="segment intercept" data-reading="exact-order">'+
                ordered+'</p><p data-mark="heights line" data-reading="exact-heights">Endpoint heights: '+
                f'{a} (left), {z} (right).</p></div>')
    def line(mark, x1, y1, x2, y2):
        return f'<line data-mark="{mark}" x1="{px(x1)}" y1="{py(y1)}" x2="{px(x2)}" y2="{py(y2)}"/>'
    def dot(mark, x, y):
        return f'<circle data-mark="{mark}" cx="{px(x)}" cy="{py(y)}" r="5"/>'
    def caption(x, text):
        return f'<text x="{px(x)}" y="161" text-anchor="middle">{text}</text>'
    parts = ['<svg viewBox="0 0 600 220" role="img" aria-label="Moving affine line, horizontal segment, and endpoint heights">',
             line('axis',lo,0,hi,0), line('line',lo,m*lo+b,hi,m*hi+b), line('segment',left,0,right,0)]
    for x in dict.fromkeys(segment):
        parts.extend([line('heights',x,0,x,m*x+b), dot('heights',x,m*x+b),
                      caption(x, str(x))])
    if geom["x"] is not None:
        x = F(geom["x"])
        if lo <= x <= hi:
            parts.append(dot('intercept',x,0))
        else:
            side = 'left' if x < lo else 'right'
            parts.append(f'<text data-mark="intercept" x="300" y="203" text-anchor="middle">Intercept beyond the {side} edge</text>')
    if frame["repair"]:
        parts.append(dot('repair',left,0))
    parts.append('</svg>')
    return ''.join(parts)


def step_content(frame, segment):
    g = frame["geometry"]
    left, right = segment
    endpoint_values = f" Here h({left}) = {g['a']} and h({right}) = {g['z']}." if g else ""
    heights = ("The endpoints have heights h(L) and h(R) on the supplied line h(x) = m(t)x + b(t)." +
               endpoint_values)
    if frame["defined"]:
        intercept = "The slope is nonzero, so solving h(x) = 0 gives the unique axis intercept x = −b(t)/m(t)."
        if g:
            intercept += f" Here m = {g['m']}, b = {g['b']} and x = {g['x']}."
    else:
        intercept = "The slope is zero. Dividing by m(t) is undefined, so this step supplies no point."
    if frame["good"]:
        conclusion = "The intercept lies between the two closed endpoints. Its zero height supplies the required intersection."
    elif frame["repair"]:
        conclusion = f"The original intercept formula fails. The checked endpoint construction uses x = L = {left}. Its height is zero, so it supplies a witness even though there is no unique intercept."
    else:
        conclusion = "The endpoint heights have the same strict sign. Every intervening height is their affine interpolation, so the line misses the whole segment."
    return [
        ("Read the endpoint heights", "line heights segment", heights),
        ("Construct the axis intercept", "line axis intercept", intercept),
        ("Test the intersection claim", "segment heights " + ('repair' if frame["repair"] else 'intercept'), conclusion)]


STYLE = """
*{box-sizing:border-box}body{font:16px/1.55 system-ui,sans-serif;color:#192e34;margin:0;background:#f5f6f2}
main{max-width:900px;margin:auto;padding:32px 22px}h1{font-family:Georgia,serif;font-weight:500;font-size:2.4rem;line-height:1.15;margin:0 0 .5em}
.figure-scroll{overflow-x:auto}.figure-scroll svg{min-width:600px}.premise.active,.order-figure .focus{font-weight:650;color:#12584c}.premise{color:#4a5d5c}
section{background:white;padding:20px;border:1px solid #c7d3ce;border-radius:8px;margin:16px 0}select,button{font:inherit;color:inherit;padding:8px;border:1px solid #aabbb2;border-radius:5px;background:white}
select{width:min(100%,35rem)}button{cursor:pointer;text-align:left}button[aria-pressed=true]{background:#174e49;color:white}button:focus-visible,select:focus-visible{outline:3px solid #b6531a}
nav{display:flex;flex-wrap:wrap;gap:6px}svg{display:block;width:100%;max-height:330px;background:#fafcf9}svg text{font:13px system-ui,sans-serif;fill:#1b3437}svg line{stroke-width:3}
[data-mark=axis]{stroke:#b1bab7}[data-mark=segment]{stroke:#1f645e;stroke-width:8;stroke-linecap:round}[data-mark=line]{stroke:#9f4a19;stroke-width:4;stroke-dasharray:9 4}
[data-mark=heights]{stroke:#58617e;fill:white;stroke-width:2}line[data-mark=heights]{stroke-dasharray:3 3}
circle[data-mark=intercept],circle[data-mark=repair]{stroke:#162b55;stroke-width:2;fill:#f5cc45}svg.inspect [data-mark]{opacity:.23}svg.inspect [data-mark].focus{opacity:1}
label{font-weight:600;display:block}#diagnosis{font-weight:650}details{margin:12px 0}summary{cursor:pointer}#inference{min-height:3em}.fine{color:#4a5d5c;font-size:.93rem}
"""
SCRIPT = """
const cell=document.querySelector('#cell');
const buttons=[...document.querySelectorAll('[data-step]')];
let step=0;
function display(){
  const frame=document.getElementById('frame-'+cell.value);
  for(const f of document.querySelectorAll('.frame')) f.hidden=f!==frame;
  const row=frame.querySelectorAll('.step-data')[step];
  document.querySelector('#diagnosis').textContent=frame.dataset.diagnosis;
  document.querySelector('#inference').textContent=row.textContent;
  document.querySelector('#cell-evidence').textContent=frame.dataset.region + ' · Certificate cell ' + cell.value + '.';
  const premises=row.dataset.premises.split(' ');
  for(const el of document.querySelectorAll('[data-premise]'))el.classList.toggle('active',premises.includes(el.dataset.premise));
  for(const [i,button] of buttons.entries())button.setAttribute('aria-pressed',String(step===i));
  const marks=row.dataset.marks.split(' ');
  for(const el of frame.querySelectorAll('[data-mark]'))el.classList.toggle('focus',el.dataset.mark.split(' ').some(mark=>marks.includes(mark)));
  frame.querySelector('svg')?.classList.add('inspect');
}
if(cell){cell.addEventListener('change',display);buttons.forEach((b,i)=>b.addEventListener('click',()=>{step=i;display()}));display();}
"""


def page(brief, cert, result):
    slope, intercept, segment, domain = inputs(brief)
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>Does the moving line meet the segment?</title><style>'+STYLE+'</style><main>',
             '<h1>Does the moving line meet the segment?</h1>',
             f'<p>For each t in [{domain[0]}, {domain[1]}], does y = m(t)x + b(t) cross or touch y = 0 at some x in [{segment[0]}, {segment[1]}]?</p>',
             f'<p>m(t) = {poly_text(slope)}<br>b(t) = {poly_text(intercept)}</p>']
    if result["status"] == "INCONCLUSIVE":
        parts += ['<section><h2>Inconclusive</h2><p>The search supplied no classification or proof for this domain.</p><p>'+
                  escape(cert["reason"])+'</p></section>']
    else:
        frames = make_frames(brief, cert)
        title = ("The claim fails on part or all of this domain." if result["status"] == "REFUTED"
                 else "The claim holds throughout this domain.")
        parts += [f'<p>{title} The line meets the segment exactly when its two endpoint heights have product ≤ 0. '
                  'Every intermediate height is an affine interpolation of the two.</p>',
                  '<section><label for="cell">Inspect a parameter value</label><select id="cell">']
        start = next((f["cell"] for f in frames if f["good"]), frames[0]["cell"])
        for f in frames:
            label = (f"t = {f['parameter']} · boundary" if f["kind"]=="section" else f"t = {f['parameter']} · sample inside an open interval")
            parts.append(f'<option value="{f["cell"]}"'+(' selected' if f["cell"]==start else '')+'>'+escape(label)+'</option>')
        parts += ['</select><p id="diagnosis" role="status"></p><p id="cell-evidence"></p><p class="fine">One value is shown for each checked sign cell. The classifications cover the entire domain, including isolated boundaries.</p>']
        for f in frames:
            parts += [f'<div class="frame" id="frame-{f["cell"]}" data-region="{escape(f["region"],quote=True)}" data-truth="{f["truth"]}" data-defined="{f["defined"]}" data-repair="{f["repair"]}" data-diagnosis="{escape(f["diagnosis"],quote=True)}" hidden>',
                      '<div class="figure-scroll">'+coordinate_figure(f, segment)+'</div>']
            if f["geometry"]:
                parts.append('<details><summary>Exact readings at this parameter</summary><dl>')
                for code, name in (("m","Slope"),("b","Intercept at x = 0"),("a","Left endpoint height"),
                                   ("z","Right endpoint height"),("x","Axis intercept")):
                    value = f["geometry"][code]
                    parts.append(f'<dt>{name}</dt><dd data-reading="value-{code}">{value if value is not None else "undefined"}</dd>')
                parts.append('</dl></details>')
            for (label,marks,text),premises in zip(step_content(f, segment), ("affine endpoints", "affine slope", "affine endpoints slope" if f["good"] else "affine endpoints")):
                parts.append(f'<span class="step-data" data-premises="{premises}" data-marks="{marks}" hidden>{escape(text)}</span>')
            parts.append('</div>')
        parts += ['<p class="fine">Dashed orange shows the moving line. Green shows the segment. Endpoint samples and the marked witness use exact values in the selected step. Vertical scale adapts to the sample.</p>',
                  '<h2>Proof steps</h2><nav aria-label="Proof steps">']
        for j,(label,_,_) in enumerate(step_content(frames[0], segment)):
            parts.append(f'<button data-step="{j}" type="button">{label}</button>')
        parts += ['</nav><p id="inference" aria-live="polite"></p><h3>Premises used by this step</h3><ul><li class="premise" data-premise="affine">The height is affine in x at this t.</li><li class="premise" data-premise="endpoints">The segment contains both endpoints and every point between them.</li><li class="premise" data-premise="slope">The intercept formula requires a nonzero slope.</li></ul></section>']
    parts += ['<p><a href="brief.json">Subject and claim</a> · <a href="proof-input.json">Construction and witness obligations</a> · '
              '<a href="proof-certificate.json">Sign cells and certified programs</a> · <a href="proof-check.json">Checker result</a></p>',
              '<noscript>Enable JavaScript to select proof steps and inspect the diagrams.</noscript></main><script>'+SCRIPT+'</script></html>']
    return '\n'.join(parts)


def summary(cert, verdict):
    if not verdict["claims_verified"]:
        if cert["status"] != "INCONCLUSIVE":
            raise ValueError("The engine did not verify the supplied brief: "+str(cert.get("reason")))
        return {"status":"INCONCLUSIVE", "claims_verified":False, "reason":cert["reason"]}
    refuted = cert["diagnosis"]["refutation_cells"]
    return {"status":"REFUTED" if refuted else "CHECKED", "claims_verified":True,
            "parameter_cells":len(cert["domain_cells"]), "false_cells":refuted,
            "undefined_construction_cells":cert["diagnosis"]["singularity_cells"]}


def build(brief, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    source = native_spec(brief)
    write_json(directory/"brief.json", brief)
    write_json(directory/"proof-input.json", source)
    run = subprocess.run([sys.executable, "-B", str(ENGINE/"engine.py"), str(directory/"proof-input.json"),
                          "-o", str(directory/"proof-certificate.json")], capture_output=True, text=True)
    if run.returncode not in (0, 2) or not (directory/"proof-certificate.json").is_file():
        raise ValueError("Proof synthesis failed: "+run.stderr.strip())
    cert = load_exact_json(directory/"proof-certificate.json")
    verdict = checked(directory)
    result = summary(cert, verdict)
    write_json(directory/"proof-check.json", verdict)
    (directory/"diagram.html").write_text(page(brief, cert, result), encoding="utf-8")
    return result


class FigureReadings(HTMLParser):
    """Extract mathematical readings, step bindings and coordinate geometry.

    Style, ordinary prose and script packaging are outside this check. The
    browser interaction suite separately exercises the shipped event handlers.
    """

    def __init__(self):
        super().__init__()
        self.records = []
        self.svg = False
        self.text_tag = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "svg":
            self.svg = True
        if self.svg:
            coordinates = {k:v for k,v in attrs if k in {
                "viewbox", "transform", "x", "y", "x1", "y1", "x2", "y2", "cx", "cy",
                "r", "d", "points", "width", "height", "data-mark"}}
            self.records.append(("geometry",tag,coordinates))
        bindings = {k:v for k,v in attrs if k in {
            "data-region","data-truth","data-defined","data-repair","data-diagnosis","data-mark","data-marks",
            "data-premises","data-premise","data-step","data-reading"}}
        if bindings:
            self.records.append(("binding",a.get("id"),bindings))
        if tag == "option":
            self.records.append(("parameter selection",a.get("value"),"selected" in a))
        if tag in {"option","text"} or a.get("data-reading") in {"exact-order","exact-heights"} or a.get("data-reading","").startswith("value-"):
            self.text_tag = tag
            self.records.append(("reading", ""))

    def handle_data(self, data):
        if self.text_tag:
            label, text = self.records[-1]
            self.records[-1] = (label,text+data)

    def handle_endtag(self, tag):
        if tag == self.text_tag:
            self.text_tag = None
        if tag == "svg":
            self.svg = False


def figure_readings(html):
    reader = FigureReadings()
    reader.feed(html)
    reader.close()
    return reader.records


def replay(brief, directory):
    directory = Path(directory)
    spec = native_spec(brief)
    # JSON Booleans and integers compare equal in Python. Bind their types too.
    def same(a, b):
        return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    if not same(load_exact_json(directory/"brief.json"), brief) or not same(load_exact_json(directory/"proof-input.json"), spec):
        raise ValueError("The proof input or bundled brief differs from the supplied source")
    cert = load_exact_json(directory/"proof-certificate.json")
    verdict = checked(directory)
    if not same(load_exact_json(directory/"proof-check.json"), verdict):
        raise ValueError("The recorded checker result differs from the fresh check")
    result = summary(cert, verdict)
    displayed = figure_readings((directory/"diagram.html").read_text(encoding="utf-8"))
    if displayed != figure_readings(page(brief, cert, result)):
        raise ValueError("The displayed figure differs from the reconstruction from the original brief and checked certificate")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="Create a new output directory")
    mode.add_argument("--check", type=Path, help="Replay the certificate and verify the displayed artifact")
    args = parser.parse_args()
    try:
        brief = load_exact_json(args.brief)
        if args.check:
            result = replay(brief, args.check)
        else:
            if args.out.exists():
                raise ValueError("Choose a new output directory")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
                staging = Path(temp)/"output"
                result = build(brief, staging)
                staging.rename(args.out)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(2, str(exc)+"\n")


if __name__ == "__main__":
    main()
