"""Structural topology/chart examples; names never enter solver dispatch."""


def periodic_triangle_complex(period=3):
    def vertex(i, j):
        return (i % period) * period + (j % period)
    triangles = []
    for i in range(period):
        for j in range(period):
            triangles.append([vertex(i, j), vertex(i + 1, j), vertex(i + 1, j + 1)])
            triangles.append([vertex(i, j), vertex(i + 1, j + 1), vertex(i, j + 1)])
    loops = ([[vertex(i, 0), vertex(i + 1, 0)] for i in range(period)]
             + [[vertex(0, j), vertex(0, j + 1)] for j in range(period)])
    return triangles, loops


def probe_specs():
    triangles, loops = periodic_triangle_complex()
    return {
        "05_oblique_affine_grid": {
            "kind": "chart", "variables": ["x", "y"],
            "matrix": [[1, -1], [-1, 2]], "center": [0, 0],
            "half_widths": [1, 1], "steps": [1, 1],
            "points": [["1/2", "1/4"], ["1/2", 1]],
            "labels": ["inside", "outside"],
        },
        "06_block_product_topology": {
            "kind": "topology", "blocks": [2, 2],
            "variables": ["u", "v", "w", "z"],
        },
        "07_cup_product_obstruction": {
            "kind": "topology", "simplices": triangles, "subcomplex": loops,
        },
        "08_homology_inclusion_obstruction": {
            "kind": "topology", "simplices": [[0, 1, 2]],
            "subcomplex": [[0, 1], [1, 2], [0, 2]],
        },
        "09_topology_inconclusive_control": {
            "kind": "topology", "simplices": [[0, 1], [1, 2], [0, 2]],
            "subcomplex": [[0, 1], [1, 2], [0, 2]],
        },
    }


PROBES = probe_specs()
