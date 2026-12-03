"""Render the exact data of a completed carrier/readings handoff as one offline page."""
from fractions import Fraction
from html import escape
import json
from pathlib import Path

from engines.continuous_carrier_discovery.exact import Poly, Rat


def text(value):
    return escape(str(value), quote=True)


def polynomial(terms, variables):
    pieces = []
    for coefficient, powers in sorted(terms, key=lambda term: tuple(term[1]), reverse=True):
        value = Fraction(coefficient)
        if not value:
            continue
        factors = [name if exponent == 1 else f"{name}^{exponent}"
                   for name, exponent in zip(variables, powers) if exponent]
        if abs(value) != 1 or not factors:
            factors.insert(0, str(abs(value)))
        term = " · ".join(factors)
        pieces.append((" − " if value < 0 else " + " if pieces else "") + term)
    return "".join(pieces).strip() or "0"


def formula(expression, variables):
    numerator = polynomial(expression["num"], variables)
    denominator = polynomial(expression["den"], variables)
    return numerator if denominator == "1" else f"({numerator}) / ({denominator})"


def display_values(values):
    return ", ".join(text(v) for v in values)


def point_data(carrier, inputs, report):
    variables = inputs["variables"]
    dimension = len(variables)
    # The bridge builds one closed parameter box for each admitted global chart.
    box = [(Fraction(a), Fraction(b)) for a, b in inputs["domain"]["boxes"][0]]
    decoders = [Rat.from_json(p, dimension) for p in carrier["maps"]["decode"]]
    charts = {c["id"]: [Rat.from_json(p, dimension) for p in c["map"]] for c in report["charts"]}
    tasks = {t["id"]: [Poly.from_json(p, dimension) for p in t["observables"]] for t in inputs["tasks"]}
    profiles = {p["id"]: p for p in inputs["profiles"]}
    points = set()
    if dimension == 1:
        lo, hi = box[0]
        points.update((lo + (hi - lo) * i / 64,) for i in range(65))
    else:
        middle = tuple((lo + hi) / 2 for lo, hi in box)
        points.add(middle)
        for axis, bounds in enumerate(box):
            for endpoint in bounds:
                point = list(middle)
                point[axis] = endpoint
                points.add(tuple(point))
    evidence = {}
    for i, row in enumerate(report["rows"]):
        witness = row.get("collision") or row.get("quantization_collision")
        if not witness:
            continue
        pair = []
        for field in ("left", "right"):
            point = tuple(map(Fraction, witness[field]))
            if len(point) != dimension or any(not lo <= t <= hi for (lo, hi), t in zip(box, point)):
                raise ValueError("Collision point outside the checked parameter box")
            raw = [m.evaluate(point) for m in charts[row["chart"]]]
            profile = profiles[row["profile"]]
            sensor = profile.get("sensor", "identity")
            observed = raw if sensor == "identity" else [
                sum(Fraction(c) * v for c, v in zip(coeffs, raw)) for coeffs in sensor
            ]
            bins = None
            if "quantization_collision" in row:
                bins = [(value / Fraction(profile["h"]) + Fraction(1, 2)) // 1 for value in observed]
            pair.append((point, observed, bins, tasks[row["task"]][witness["observable"]].evaluate(point)))
            points.add(point)
        evidence[i] = pair
    ordered = sorted(points)
    return ordered, [[d.evaluate(p) for d in decoders] for p in ordered], evidence


def number_at(value, lo, hi, start, end):
    if hi == lo:
        return (start + end) / 2
    return start + float((value - lo) / (hi - lo)) * (end - start)


def plot(source_names, window, coords, witness_indices):
    if len(source_names) < 2:
        return "", {}
    x_index = source_names.index(next(iter(window)))
    y_index = next(i for i in range(len(source_names)) if i != x_index)
    xs = [c[x_index] for c in coords]
    ys = [c[y_index] for c in coords]
    lo, hi = min(xs), max(xs)
    low, high = min(ys), max(ys)
    xy = {i: (round(number_at(x, lo, hi, 88, 622), 3), round(number_at(y, low, high, 206, 31), 3))
          for i, (x, y) in enumerate(zip(xs, ys))}
    path = " ".join(f"{x},{y}" for x, y in xy.values())
    title = f"Sampled {source_names[y_index]} against {source_names[x_index]}"
    markers = "".join(f'<circle class="witness" cx="{xy[i][0]}" cy="{xy[i][1]}" r="5"><title>Checked witness</title></circle>'
                      for i in sorted(witness_indices))
    labels = [(lo, 88, 231), (low, 48, 208)]
    if hi != lo:
        labels.append((hi, 622, 231))
    if high != low:
        labels.append((high, 48, 39))
    ticks = "".join(f'<text x="{x}" y="{y}">{text(label)}</text>' for label, x, y in labels)
    return (f'<figure><figcaption>{text(title)}</figcaption><svg viewBox="0 0 670 250" role="img" aria-label="{text(title)}">'
            '<path class="axes" d="M88 27V206H622"/>'
            f'<text x="355" y="249">{text(source_names[x_index])}</text><text x="72" y="16">{text(source_names[y_index])}</text>'
            f'{ticks}<polyline class="curve" points="{path}"/>{markers}'
            '<circle class="current" r="8" fill="none"/></svg></figure>'), xy


def section(source, carrier, inputs, report, index, input_file, result_file):
    names = source["subject"]["variables"]
    native = inputs["variables"]
    points, coords, evidence = point_data(carrier, inputs, report)
    lookup = {point: i for i, point in enumerate(points)}
    examples = {lookup[p] for pair in evidence.values() for p, _, _, _ in pair}
    if len(native) == 1:
        picture, xy = plot(names, source["window"], coords, examples)
    else:
        picture, xy = "", {}
    initial = min(examples) if examples else len(points) // 2
    def paired(labels, values):
        return " · ".join(f"{name} = {value}" for name, value in zip(labels, values))
    def interval(labels, intervals):
        return " · ".join(f"{name} ∈ [{a}, {b}]" for name, (a, b) in zip(labels, intervals))
    decode = [f"{name} = {formula(p, native)}" for name, p in zip(names, carrier["maps"]["decode"])]
    encode = [f"{name} = {formula(p, names)}" for name, p in zip(native, carrier["maps"]["encode"])]
    chunks = [f'<section class="carrier"><h2>{text(carrier["id"])}</h2><div class="mapping"><div><h3>Source window</h3>'
              f'<p>{text(interval(source["window"], source["window"].values()))}</p><p>{text(" · ".join(encode))}</p></div>'
              f'<div><h3>Parameter window</h3><p>{text(interval(native, inputs["domain"]["boxes"][0]))}</p>'
              f'<p>{text(" · ".join(decode))}</p></div></div>',
              '<h3>Inspect a state</h3>', picture]
    if len(native) > 1:
        chunks.append('<p>The samples include the box center, each axis endpoint with the other coordinates fixed at the center, and all checked witness points.</p>')
    chunks.append(f'<label for="sample-{index}">Sample</label> <input id="sample-{index}" class="sample" type="range" min="0" max="{len(points)-1}" value="{initial}" step="1">')
    states = [{"parameter": paired(native, point), "source": paired(names, c), "xy": xy.get(i)}
              for i, (point, c) in enumerate(zip(points, coords))]
    chunks.append(f'<div class="state" aria-live="polite"><span class="parameter">{text(states[initial]["parameter"])}</span>'
                  f'<strong class="source">{text(states[initial]["source"])}</strong></div>')
    if evidence:
        chunks.append('<h3>Where two states give the same reading</h3>')
    for i, pair in evidence.items():
        row = report["rows"][i]
        gauge = row["chart"]
        quantized = "quantization_collision" in row
        label = "Quantized bin" if quantized else "Observed value"
        shared = pair[0][2] if quantized else pair[0][1]
        chunks.append(f'<article class="pair"><h4>{text(gauge)} · {text(row["task"])}</h4>'
                      f'<p>Reader {text(row["profile"])}. {label} at both states: <strong>{display_values(shared)}</strong>.</p>'
                      f'<table><thead><tr><th>Parameter</th><th>Source</th><th>Observed value</th><th>Task value #{1 + (row.get("collision") or row["quantization_collision"])["observable"]}</th><th>Inspect</th></tr></thead><tbody>')
        for j, (point, observed, _, value) in enumerate(pair, 1):
            which = lookup[point]
            chunks.append(f'<tr><td>{text(states[which]["parameter"])}</td><td>{text(states[which]["source"])}</td>'
                          f'<td>{display_values(observed)}</td><td>{text(value)}</td><td><button type="button" data-index="{which}">State {j}</button></td></tr>')
        chunks.append('</tbody></table></article>')
    chunks.append('<h3>What each reading establishes</h3>')
    for front in report["frontiers"]:
        task, profile = front["task"], front["profile"]
        task_spec = next(t for t in inputs["tasks"] if t["id"] == task)
        profile_spec = next(p for p in inputs["profiles"] if p["id"] == profile)
        completeness = "Complete" if front["complete"] else "Partial"
        chunks.append(f'<h4>{text(task)} · {text(profile)}</h4><p>{completeness} frontier: {display_values(front["candidates"]) or "none"}. '
                      f'Tolerance {text(task_spec["tolerance"])} · resolution step {text(profile_spec["h"])}.</p>'
                      '<table><thead><tr><th>Candidate reading</th><th>Exact recovery</th><th>At this resolution</th></tr></thead><tbody>')
        for row in report["rows"]:
            if row["task"] == task and row["profile"] == profile:
                chunks.append(f'<tr><td>{text(row["candidate"])}</td><td>{text(row["status"])}</td>'
                              f'<td>{text(row.get("resolution", "—"))}</td></tr>')
        chunks.append('</tbody></table>')
    if any(row["status"] == "INCONCLUSIVE" or row.get("resolution") == "INCONCLUSIVE" for row in report["rows"]):
        chunks.append('<p class="note">INCONCLUSIVE means the search or error bound did not decide this claim. '
                      'It supplies neither a proof of recovery nor a counterexample.</p>')
    payload = json.dumps(states, ensure_ascii=True).replace("<", "\\u003c")
    chunks.append(f'<p><a href="{text(input_file)}">Reading input</a> · <a href="{text(result_file)}">Checked reading result</a></p>')
    chunks.append(f'<script type="application/json" class="samples">{payload}</script></section>')
    return "".join(chunks)


def write_reading_viewer(spec, directory, summary):
    """Write diagram.html from checked artifacts produced by compare_readings."""
    directory = Path(directory)
    carriers = {c["id"]: c for c in json.loads((directory / "carrier-result.json").read_text())["carriers"]}
    parts = []
    for i, comparison in enumerate(summary["comparisons"]):
        result = directory / comparison["readings"]
        inputs = result.with_name(result.name.removesuffix("-result.json") + "-input.json")
        parts.append(section(spec, carriers[comparison["carrier"]], json.loads(inputs.read_text()),
                             json.loads(result.read_text()), i, inputs.name, result.name))
    if not parts:
        parts.append(f'<section><h2>No supported chart for this handoff</h2><p>Carrier report: {text(summary["carrier_status"])}. '
                     'A reading comparison requires a verified state chart whose parameter box can be derived from the supplied source window.</p></section>')
    template = Path(__file__).with_name("reading_viewer.html").read_text(encoding="utf-8")
    path = directory / "diagram.html"
    path.write_text(template.replace("<!-- RESULTS -->", "".join(parts)), encoding="utf-8")
    return path
