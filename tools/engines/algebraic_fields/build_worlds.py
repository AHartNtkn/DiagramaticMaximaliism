"""Deterministic pre-freeze mathematical fixtures, independent of display labels."""
import argparse
from fractions import Fraction
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_engine():
    spec = importlib.util.spec_from_file_location("q93_generation", ROOT / "synth.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rational_matrix(matrix):
    return [[str(Fraction(x)) for x in row] for row in matrix]


def block_diagonal(a, b):
    return [r + [0] * len(b) for r in a] + [[0] * len(a) + r for r in b]


def quadratic_pair(d):
    return ([[0, d, 0, 0], [d, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, d]],
            [[1, 0, 0, 0], [0, d, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])


def cubic_pencil():
    h = [[0, 1, 0], [1, 0, 1], [0, 1, -1]]
    unit = [[int(i == j) for j in range(3)] for i in range(3)]
    h2 = [[sum(h[i][k] * h[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    minus_h = [[-x for x in row] for row in h]
    h2_h = [[h2[i][j] - h[i][j] for j in range(3)] for i in range(3)]
    i_h = [[unit[i][j] - h[i][j] for j in range(3)] for i in range(3)]
    return [rational_matrix(block_diagonal(minus_h, h2_h)),
            rational_matrix(block_diagonal(unit, i_h))]


def worlds():
    geometry = json.loads((ROOT / "geometry_data.json").read_text())
    fields = geometry["fields"]
    fields["sqrt2"] = {"polynomial": ["-2", "0", "1"], "interval": ["1", "2"]}
    cases = []

    def add(name, field, kind, data):
        cases.append({"id": name, "field": fields[field], "kind": kind, "input": data})

    t, s = map(rational_matrix, quadratic_pair(2))
    add("w1_quadratic_primal", "sqrt2", "lmi", {"A": [t, s], "point": [["0", "1"]]})
    add("w1_quadratic_dual", "sqrt2", "dual", {"B": [t, s], "b": ["-3", "-3"],
                                                 "multipliers": ["1", ["0", "1"]]})
    add("w1_quadratic_face", "sqrt2", "facial", {"B": [t, s], "b": ["0", "0"],
                                                   "steps": [["1", ["0", "1"]]]})
    add("w1_quadratic_degree", "sqrt2", "degree", {"element": ["0", "1"],
        "polynomial": ["-2", "0", "1"], "quadratic_tower_obstruction": False})
    add("w1_rational_primal", "Q", "lmi", {"A": [[['-1','0'],['0','1']],
        [['1','0'],['0','-1']]], "point": ["1"]})
    add("w1_rational_degree", "Q", "degree", {"element": "1", "polynomial": ["-1", "1"],
        "quadratic_tower_obstruction": False})
    add("w1_cubic_primal", "cos7", "lmi", {"A": cubic_pencil(), "point": [["0", "1"]]})
    add("w1_cubic_degree", "cos7", "degree", {"element": ["0", "1"],
        "polynomial": fields["cos7"]["polynomial"], "quadratic_tower_obstruction": True})
    add("w1_zero_diagonal_pivot", "sqrt2", "matrix", {"matrix": [
        ["0", ["0", "1"], "0"], [["0", "1"], "0", "0"], ["0", "0", "0"]]})
    add("w1_near_root_sign", "sqrt2", "field", {"a": ["665857", "-470832"],
        "b": ["-1", "1"]})
    add("w1_retained_affine_contradiction", "Q", "facial", {
        "B": [[['1','0'],['0','0']], [['0','1/2'],['1/2','0']]],
        "b": ["0", "1"], "steps": [["1", "0"]], "terminal": ["0", "-1"]})
    for i, edm in enumerate(geometry["edm"]):
        add("w2_metric_" + str(i), edm["field"], "edm", {
            "points": edm["coordinates"], "distances": edm["squared_distances"]})
    add("w2_area_degree", "sqrt3", "degree", {"element": ["0", "1"],
        "polynomial": ["-3", "0", "1"], "quadratic_tower_obstruction": False})
    perles = geometry["perles"]
    zero, nonzero = [], []
    for determinant in perles["determinants"]:
        target = zero if determinant["value"] == ["0"] else nonzero
        target.append([i - 1 for i in determinant["triple"]])
    add("w3_perles", perles["field"], "incidence", {"points": perles["points"],
        "zero": zero, "nonzero": nonzero})
    add("w3_perles_degree", "phi", "degree", {"element": ["0", "1"],
        "polynomial": fields["phi"]["polynomial"], "quadratic_tower_obstruction": False})
    engine = load_engine()
    for i, polygon in enumerate(geometry["regular_polygons"]):
        n, g, r, reflection = polygon["n"], polygon["gram"], polygon["rotation"], polygon["reflection"]
        chords = polygon["squared_chords_by_cyclic_separation"]
        distances = [[chords[min((j - k) % n, (k - j) % n)] for k in range(n)] for j in range(n)]
        add("w3_polygon_" + str(i), polygon["field"], "edm", {
            "points": polygon["vertices"], "metric": g, "distances": distances})
        add("w3_rotation_" + str(i), polygon["field"], "isometry", {"metric": g, "map": r, "order": n})
        add("w3_reflection_" + str(i), polygon["field"], "isometry", {"metric": g, "map": reflection, "order": 2})
        field = engine.Field(fields[polygon["field"]])
        sr = engine.outmat(field, engine.mm(field, engine.mat(field, reflection), engine.mat(field, r)))
        add("w3_dihedral_" + str(i), polygon["field"], "isometry", {"metric": g, "map": sr, "order": 2})
        add("w3_polygon_degree_" + str(i), polygon["field"], "degree", {
            "element": ["0", "1"], "polynomial": fields[polygon["field"]]["polynomial"],
            "quadratic_tower_obstruction": n == 7})
    return {"schema": "q93-input-v1", "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/worlds-input.json")
    arguments = parser.parse_args()
    result = worlds()
    arguments.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"cases": len(result["cases"])}))


if __name__ == "__main__":
    main()
