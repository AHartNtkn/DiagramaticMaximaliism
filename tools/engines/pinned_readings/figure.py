"""Render the checked sign branches, their restricted readings and a path preview."""

from html import escape
import math

import sympy as sp

from engine import compile_source, number, vector


def text(value):
    return escape(str(value))


def display_point(names, values):
    return ", ".join(f"{text(name)} = {text(value)}" for name, value in zip(names, values))


def branch_reading(branch):
    geometry = branch["geometry"]
    proof = branch["challenge"]
    if geometry["kind"] == "empty_linear":
        weights = ", ".join(text(x) for x in branch["linear"]["inconsistency"])
        return f"The linear rows contradict one another. Combination weights ({weights})."
    if geometry["kind"] == "empty_radius":
        return f"No point has the required radius in this section (squared radius {text(geometry['radius_squared'])})."
    if proof["constant_on_branch"]:
        return f"Fixed at <strong>{text(proof['branch_value'])}</strong>."
    if "component_values" in proof:
        values = proof["component_values"]
        return f"Two isolated settings. Negative side {text(values['-'])}, positive side {text(values['+'])}."
    return "The restricted reading varies."


def preview(compiled, cert):
    """Project path parameter and challenge reading for a checked exact path."""
    segments = cert["witness"]["path"]["segments"]
    branch = cert["branches"][cert["initial_branch"]]
    reading = compiled.readings[cert["query"]["challenge"]]
    values = []
    try:
        for j, segment in enumerate(segments):
            start = compiled.reduced_point(vector(segment["from"]))
            end = compiled.reduced_point(vector(segment["to"]))
            t = sp.Dummy("fraction", real=True, nonnegative=True)
            x = start + t * (end - start)
            if segment["kind"] == "radial_arc":
                g = branch["geometry"]
                center = vector(g["center"])
                chord = x - center
                norm = (chord.T * compiled.metric * chord)[0]
                x = center + chord * sp.sqrt(number(g["radius_squared"]) / norm)
            # Only the preview is numerical. All endpoint and path assertions are checked exactly.
            y = reading.constant + (reading.linear.T * x)[0] + (x.T * reading.H * x)[0]
            sample = sp.lambdify(t, y, modules="math")
            for i in range(41):
                values.append(((j + i / 40) / len(segments), float(sample(i / 40))))
        lo = min(y for _, y in values)
        hi = max(y for _, y in values)
        if not math.isfinite(hi - lo) or hi == lo:
            return "<p>The exact path is listed below. Its variation is outside the preview’s numeric resolution.</p>"
        coords = " ".join(f"{40 + 390*t:.2f},{122 - 98*(y-lo)/(hi-lo):.2f}" for t, y in values)
    except (ValueError, OverflowError, ZeroDivisionError, TypeError, NameError):
        return "<p>The exact path is listed below. This number is outside the preview’s numeric range.</p>"
    return f'''<figure><svg viewBox="0 0 465 153" role="img" aria-label="Challenge reading along the certified path">
    <path d="M40 17 V126 H435" fill="none" stroke="#52657a"/><polyline fill="none" stroke="#006857" stroke-width="3" points="{coords}"/>
    <text x="42" y="145">start</text><text x="406" y="145">end</text>
    </svg><figcaption>Reading along the drag, from {text(cert['initial_value'])} to {text(cert['witness']['value'])}. Samples give a numerical preview.</figcaption></figure>'''


def branch_map(cert):
    """Join a sign branch to each proved singleton value, or mark it varying."""
    rows, targets = [], []
    for branch in cert["branches"]:
        proof = branch["challenge"]
        if proof is None:
            labels = ["empty"]
        elif proof["constant_on_branch"]:
            labels = ["= " + proof["branch_value"]]
        elif "component_values" in proof:
            labels = list(dict.fromkeys("= " + v for v in proof["component_values"].values()))
        else:
            labels = ["varies"]
        for label in labels:
            if label not in targets:
                targets.append(label)
        rows.append(labels)
    height = 36 * max(len(rows), len(targets)) + 35
    items = [f'<figure><svg viewBox="0 0 430 {height}" role="img" aria-label="Each branch linked to its checked challenge values">',
             '<text x="10" y="17">Sign branch</text><text x="275" y="17">Reading</text>']
    for i, labels in enumerate(rows):
        y = 43 + 36 * i
        initial = " · selected" if i == cert["initial_branch"] else ""
        items.append(f'<text x="10" y="{y+4}">{i+1}{initial}</text>')
        for label in labels:
            stop = 43 + 36 * targets.index(label)
            line = "#8c918d" if label == "empty" else "#006857"
            items.append(f'<path d="M123 {y} L262 {stop}" stroke="{line}" fill="none"/>')
        items.append(f'<circle cx="123" cy="{y}" r="4" fill="#263e47"/>')
    for j, label in enumerate(targets):
        y = 43 + 36 * j
        items.append(f'<circle cx="262" cy="{y}" r="4" fill="#006857"/><text x="275" y="{y+4}"><title>{text(label)}</title>{text(label[:16])}</text>')
    return ''.join(items) + '</svg><figcaption>Branches meeting one value have the same reading there. An empty branch supplies no possible specimen. Full values and sign choices appear below.</figcaption></figure>'


def case_html(source, compiled, cert):
    q = cert["query"]
    title = {"forced": "Forced on every compatible specimen",
             "movable": "Changes along a legal drag",
             "component": "Fixed on this component, different elsewhere"}[cert["verdict"]]
    witness = cert["witness"]
    native = source["coordinates"]
    body = [f"<h2>{title}</h2><p>Selected <strong>{text(q['challenge'])} = {text(cert['initial_value'])}</strong> at {display_point(native,q['point'])}.</p>"]
    if cert["verdict"] != "forced":
        body.append(f"<p>Witness at {display_point(native,witness['point'])} gives <strong>{text(witness['value'])}</strong>.</p>")
    if cert["verdict"] == "component":
        sep = witness["separation"]
        body.append(f"<p>The separator <code>{text(sep['separator_native'])}</code> changes from {text(sep['initial_separator'])} to {text(sep['endpoint_separator'])}. The locks exclude its zero.</p>")
    if cert["verdict"] == "movable":
        body.append(preview(compiled, cert))
        for segment in witness["path"]["segments"]:
            body.append(f"<p>Traverse 0 ≤ s ≤ 1 with {display_point(native,segment['expressions'])}.</p>")
    body.append(branch_map(cert))
    body.append("<h3>Sign branches</h3><table><thead><tr><th>Locked root signs</th><th>Section</th><th>Challenge</th></tr></thead><tbody>")
    for idx, branch in enumerate(cert["branches"]):
        signs = ", ".join(f"{text(k)}: {v:+}" for k,v in branch["signs"].items()) or "No square locks"
        g = branch["geometry"]
        label = {"affine": "Affine space", "sphere": "Ellipsoid section", "point": "Point",
                 "empty_linear": "Empty", "empty_radius": "Empty"}[g["kind"]]
        if "dimension" in g and g["dimension"] >= 0:
            label += f", dimension {g['dimension']}"
        if idx == cert["initial_branch"]:
            signs += " (selected)"
        body.append(f"<tr><td>{signs}</td><td>{label}</td><td>{branch_reading(branch)}</td></tr>")
    body.append("</tbody></table><details><summary>Branch equations and restricted readings</summary>")
    variables = [f"u{i}" for i in range(len(compiled.variables))]
    body.append(f"<p>Native coordinates equal origin + basis × u. Origin {text(cert['preprocessing']['legal_origin'])}, basis {text(cert['preprocessing']['legal_basis']['data'])}. Reduced coordinates: {text(', '.join(variables))}.</p>")
    for i,b in enumerate(cert["branches"]):
        lin, g = b["linear"], b["geometry"]
        body.append(f"<h4>Branch {i+1}</h4><p>A u = b with A = {text(lin['A']['data'])}, b = {text(lin['b'])}.</p>")
        if "basis" in lin and b["challenge"]:
            r = b["challenge"]
            body.append(f"<p>At native center {text(g['native_center'])}, take displacements B v in reduced coordinates with B = {text(lin['basis']['data'])}. "
                        f"The reading is vᵀ H v + lᵀ v + c with H = {text(r['H']['data'])}, l = {text(r['linear'])}, c = {text(r['constant'])}.</p>")
            if "K" in g:
                body.append(f"<p>vᵀ K v = {text(g['radius_squared'])}, K = {text(g['K']['data'])}.</p>")
    return "".join(body) + "</details>"


def render(source, result):
    compiled = compile_source(source)
    cases = result.get("cases", [{"certificate": result}])
    options, sections = [], []
    for i, record in enumerate(cases):
        cert = record["certificate"]
        names = ", ".join(map(text, cert["query"]["pins"])) or "No pins"
        options.append(f'<option value="{i}">{names}</option>')
        attr = " hidden" if i else ""
        sections.append(f'<section id="case-{i}"{attr}>{case_html(source, compiled, cert)}</section>')
    release_summary = ""
    if "minimal_releases_to_at_least" in result:
        parts = ["<h3>Smallest release sets by inclusion</h3>"]
        for target, sets in result["minimal_releases_to_at_least"].items():
            goal = "a different compatible value" if target == "component" else "a legal drag"
            labels = [" + ".join(map(text, group)) or "already possible" for group in sets]
            parts.append(f"<p>For {goal}: {' or '.join(labels) or 'unavailable'}.</p>")
        release_summary = "".join(parts)
    return ''.join(['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pinned readings</title>
<style>body{font:17px/1.5 system-ui,sans-serif;margin:2rem auto;padding:0 1rem;max-width:60rem;color:#122e38;background:#fafbf9}h2{color:#006857}table{border-collapse:collapse}th,td{padding:.45rem;text-align:left;border-bottom:1px solid #ccd3d5}th{background:#e5f1ed}section{overflow-wrap:anywhere}select{max-width:100%;font:inherit}figure{max-width:30rem;margin:1rem 0}svg{width:100%}summary{cursor:pointer}figcaption{font-size:.9em}header{border-bottom:2px solid #006857;padding-bottom:1rem}</style>
<header><h1>''',text(source.get("name","Pinned readings")),'''</h1><label>Retained pins <select id="pins">''',
            "".join(options),'</select></label></header>',release_summary,"".join(sections),
            '''<script>document.querySelector('#pins').addEventListener('change', e => {
for (const section of document.querySelectorAll('section')) section.hidden = section.id !== 'case-'+e.target.value;
});</script></html>'''])
