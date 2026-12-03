"""Query-independent affine loading, then inspection of only stored geometry.

The loader never evaluates the source expression, areas, or verdicts.  The
reader receives only vertex records and does not receive source rows.
"""
import argparse
import json
from pathlib import Path
from fractions import Fraction
from copy import deepcopy


def _exact(value):
    if isinstance(value, (float, bool)):
        raise ValueError("Only exact rational values are accepted")
    if isinstance(value, str) and "/" in value:
        n, d = value.split("/")
        if int(d) == 0:
            raise ValueError("zero denominator")
        return Fraction(int(n), int(d))
    return Fraction(value)


def load_scene(certificate, rows, radius=2):
    d = len(certificate["source"]["variables"])
    triangles = certificate["triangles"]
    radius = _exact(radius)
    if radius <= 0:
        raise ValueError("radius must be positive")
    coordinate_bound = max([sum(abs(c) for c in a)
                            for t in triangles for point in (t["u"], t["v"])
                            for a in point] + [1]) * max(radius, 1)
    spacing = 2 * coordinate_bound + 1
    # Compile sparse instructions once; zero coefficients are not traversed
    # or multiplied again for each row.
    compiled = [
        [
            [(Fraction(a[0]), tuple((i, c) for i, c in enumerate(a[1:]) if c))
             for a in point]
            for point in (triangle["u"], triangle["v"])
        ]
        for triangle in triangles
    ]
    loaded = []
    for i, row in enumerate(rows):
        values = tuple(_exact(x) for x in row)
        if len(values) != d or any(abs(x) > radius for x in values):
            raise ValueError("Row violates the declared arity/radius contract")
        measurements = []
        for j, instruction in enumerate(compiled):
            origin = (j * spacing, -i * spacing)
            vertices = [origin]
            for point in instruction:
                local = tuple(constant + sum(
                    (coefficient * values[index] for index, coefficient in terms),
                    Fraction(0)) for constant, terms in point)
                vertices.append(tuple(x + shift for x, shift in zip(local, origin)))
            measurements.append({
                "id": f"row-{i}-measurement-{j}",
                "vertices": [[str(x), str(y)] for x, y in vertices],
                "vertex_ids": [f"row-{i}-measurement-{j}-vertex-{k}" for k in range(3)]
            })
        loaded.append(measurements)
    return {"format": "quadratic-point-scene/1", "row_count": len(loaded),
            "measurement_count": len(triangles), "radius": str(radius),
            "spacing": str(spacing), "rows": loaded,
            "source_scale": certificate["source_scale"],
            "measurement_polynomial": deepcopy(certificate["derived_measurement"]["basis"][0]),
            "reader": deepcopy(certificate["reader"])}


def _measure(polynomial, vertices):
    origin = vertices[0]
    values = [coordinate - origin[axis] for vertex in vertices[1:]
              for axis, coordinate in enumerate(vertex)]
    result = Fraction(0)
    for term in polynomial:
        value = Fraction(term["coefficient"])
        for coordinate, power in zip(values, term["powers"]):
            value *= coordinate ** power
        result += value
    return result


def _reader(program, measured):
    if program["operation"] == "sum":
        return sum((measured[i] for i in program["measurements"]), Fraction(0))
    if program["operation"] == "equals_zero":
        return _reader(program["argument"], measured) == 0
    raise ValueError("Unknown reader instruction")


def read_row(scene, index):
    if type(index) is not int or not 0 <= index < scene["row_count"]:
        raise ValueError("Invalid row handle")
    measured = []
    for record in scene["rows"][index]:
        vertices = [tuple(Fraction(c) for c in point) for point in record["vertices"]]
        measured.append(_measure(scene["measurement_polynomial"], vertices))
    total = sum(measured, Fraction(0))
    return {"judgment": _reader(scene["reader"], measured), "double_areas": measured,
            "double_area_sum": total, "located_row": index,
            "inspected_vertex_records": 3 * len(measured)}


def render_row(scene, index, readings):
    """Draw the selected row using the same scale for every signed area."""
    from xml.etree import ElementTree as ET

    records = scene["rows"][index]
    local = []
    for record in records:
        origin, u, v = [tuple(map(Fraction, point)) for point in record["vertices"]]
        local.append([(Fraction(0), Fraction(0))] + [
            (x - origin[0], y - origin[1]) for x, y in (u, v)
        ])
    extent = max((abs(v) for group in local for pt in group for v in pt), default=1) or 1
    columns = min(3, max(1, len(local)))
    rows = (len(local) + columns - 1) // columns
    width, height = 360 * columns, 64 + 290 * rows
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(width), height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(svg, "title").text = f"Spatial evidence for row {index}"
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="#faf8f1")

    def label(x, y, value, size=14):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill="#192f35",
                      attrib={"font-family": "sans-serif", "font-size": str(size)}).text = value

    total = readings["double_area_sum"]
    label(12, 28, f"Row {index}   ·   Signed double-area sum = {total}", 17)
    for j, vertices in enumerate(local):
        left, top = 360 * (j % columns), 290 * (j // columns) + 55
        plotted = [(left + 180 + 99 * float(x / extent),
                    top + 100 - 99 * float(y / extent)) for x, y in vertices]
        area = readings["double_areas"][j]
        shape = ET.SubElement(svg, "polygon",
                              points=" ".join(f"{x:.4f},{y:.4f}" for x, y in plotted),
                              fill="#cee2dc" if area >= 0 else "#edcfbc", stroke="#355c64")
        ET.SubElement(shape, "title").text = f"Measurement {j}, signed double area {area}"
        for name, (x, y), exact in zip(("O", "U", "V"), plotted, vertices):
            point = ET.SubElement(svg, "circle", cx=str(x), cy=str(y), r="3", fill="#203e46")
            ET.SubElement(point, "title").text = f"{name} = ({exact[0]}, {exact[1]})"
        label(left + 10, top + 223, f"Measurement {j + 1}   ·   Signed double area = {area}")
        u, v = vertices[1:]
        label(left + 10, top + 245, f"U − O = ({u[0]}, {u[1]})", 13)
        label(left + 10, top + 264, f"V − O = ({v[0]}, {v[1]})", 13)
    return ET.tostring(svg, encoding="unicode") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    load = commands.add_parser("load", help="place points for all rows without evaluating their judgments")
    load.add_argument("certificate", type=Path)
    load.add_argument("rows", type=Path, help="JSON list of rational rows")
    load.add_argument("--radius", required=True, help="positive viewport bound for all source coordinates")
    load.add_argument("--output", required=True, type=Path)
    read = commands.add_parser("read", help="read exact geometry for a single row")
    read.add_argument("scene", type=Path)
    read.add_argument("index", type=int)
    read.add_argument("--svg", type=Path, help="draw the queried row with its exact witnesses")
    args = parser.parse_args()
    try:
        if args.command == "load":
            from check_certificate import check_certificate

            cert = json.loads(args.certificate.read_text())
            check_certificate(cert)
            rows = json.loads(args.rows.read_text())
            if not isinstance(rows, list) or not all(isinstance(row, list) for row in rows):
                raise ValueError("rows must be a list of coordinate lists")
            scene = load_scene(cert, rows, args.radius)
            args.output.write_text(json.dumps(scene, indent=2) + "\n")
        else:
            scene = json.loads(args.scene.read_text())
            result = read_row(scene, args.index)
            if args.svg:
                args.svg.write_text(render_row(scene, args.index, result), encoding="utf-8")
            print(json.dumps(result, default=str, indent=2))
    except (OSError, TypeError, ValueError, KeyError, IndexError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
