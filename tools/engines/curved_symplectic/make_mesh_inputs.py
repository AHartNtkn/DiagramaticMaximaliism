"""Build the ten Q84 training meshes. Vertex and face identifiers are opaque."""


def _face(name, vertices, angles=None):
    vertices = list(vertices)
    if angles is None:
        angles = ["1/2" if len(vertices) == 4 else "1/3"] * len(vertices)
    return {"id": name, "vertices": vertices, "angles": list(angles)}


def _disk(name, *vertices):
    return {"id": name, "kind": "dual_boundary", "vertices": list(vertices)}


def _strip(name, *faces):
    return {"id": name, "kind": "strip", "faces": list(faces)}


def _mesh(name, title, faces, loops):
    # Preserve first reference order without assigning any significance to IDs.
    vertices = list(dict.fromkeys(v for face in faces for v in face["vertices"]))
    return {"id": name, "title": title, "vertices": vertices,
            "faces": faces, "loops": loops}


def _tetrahedron():
    faces = [
        _face("slope-ab", ("apex", "alder", "birch")),
        _face("slope-bc", ("apex", "birch", "cedar")),
        _face("slope-ca", ("apex", "cedar", "alder")),
        _face("base", ("cedar", "birch", "alder")),
    ]
    return _mesh("tetrahedron", "Regular tetrahedron", faces, [_disk("apex-disk", "apex")])


def _octahedron():
    ring = ["east", "north", "west", "south"]
    faces = []
    for i, v in enumerate(ring):
        w = ring[(i + 1) % len(ring)]
        faces.append(_face("upper-" + v, ("zenith", v, w)))
        faces.append(_face("lower-" + v, ("nadir", w, v)))
    return _mesh("octahedron", "Regular octahedron", faces, [
        _disk("north-pole", "zenith"),
        _strip("out-and-back", "upper-west", "lower-west", "upper-west"),
    ])


def _cube():
    ring = ["sw", "se", "ne", "nw"]
    top = ["top-" + v for v in ring]
    faces = [_face("roof", top), _face("floor", reversed(ring))]
    for i, side in enumerate(("south", "east", "north", "west")):
        j = (i + 1) % len(ring)
        faces.append(_face(side, (ring[i], ring[j], top[j], top[i])))
    return _mesh("cube", "Cube", faces, [
        _disk("corner", "top-ne"),
        _strip("reverse-corner", "east", "roof", "north", "east"),
        _disk("equator", *top),
        _strip("out-and-back", "south", "floor", "south"),
    ])


def _fan(name, title, count, sevenths=False):
    rim = [f"rim-{i}" for i in range(count)]
    faces = []
    for i, v in enumerate(rim):
        angles = None
        if sevenths:
            # Each even rim vertex has angle pi/7 in both incident faces.
            # Reflection across each radial edge therefore matches its lengths.
            angles = ("2/7", "1/7", "4/7") if i % 2 == 0 else ("2/7", "4/7", "1/7")
        faces.append(_face(f"sector-{i}", ("apex", v, rim[(i + 1) % count]), angles))
    return _mesh(name, title, faces, [_disk("apex-disk", "apex")])


def _torus(triangulated):
    n = 5 if triangulated else 4

    def vertex(x, y):
        return f"node-{x % n}.{y % n}"

    def tile(x, y):
        return f"tile-{x % n}.{y % n}"

    faces = []
    for y in range(n):
        for x in range(n):
            sw, se = vertex(x, y), vertex(x + 1, y)
            nw, ne = vertex(x, y + 1), vertex(x + 1, y + 1)
            name = tile(x, y)
            if not triangulated:
                faces.append(_face(name, (sw, se, ne, nw)))
            else:
                if (x, y) == (1, 1):
                    triangles = ((sw, se, nw), (se, ne, nw))
                else:
                    triangles = ((sw, se, ne), (sw, ne, nw))
                for suffix, triangle in zip(("-a", "-b"), triangles):
                    faces.append(_face(name + suffix, triangle))
    if triangulated:
        # Deleting sw--ne removes one corner at either endpoint; inserting
        # se--nw adds one corner at either endpoint. Reassign all faces unit
        # equilateral metrics. The two disks across sw--se meet in one edge.
        positive, negative = vertex(1, 1), vertex(2, 1)
        return _mesh("flipped_torus", "Equilateral torus with one diagonal flipped", faces, [
            _disk("cancellation", positive, negative),
            _disk("positive", positive),
            _disk("negative", negative),
            _disk("flat", vertex(4, 4)),
        ])
    row = [tile(x, 0) for x in range(n + 1)]
    column = [tile(0, y) for y in range(n + 1)]
    return _mesh("flat_torus", "Flat square torus", faces, [
        _disk("local-disk", vertex(1, 1)),
        _strip("longitude", *row),
        _strip("meridian", *column),
    ])


def _mixed_patch():
    faces = [
        _face("square", ("southwest", "southeast", "northeast", "northwest")),
        _face("triangle", ("northwest", "northeast", "tip"), ("1/4", "1/4", "1/2")),
    ]
    return _mesh("mixed_patch", "Square joined to a right-isosceles triangle", faces,
                 [_strip("out-and-back", "square", "triangle", "square")])


def mesh_inputs() -> list:
    """Return fresh, deterministic mesh records in the training exhibition order."""
    return [
        _tetrahedron(),
        _octahedron(),
        _cube(),
        _torus(triangulated=False),
        _fan("flat_fan", "Six equilateral triangles", 6),
        _fan("saddle_fan", "Seven equilateral triangles", 7),
        _fan("double_fan", "Twelve equilateral triangles", 12),
        _torus(triangulated=True),
        _fan("sevenths_fan", "Alternating sevenths-angle triangles", 6, sevenths=True),
        _mixed_patch(),
        _mesh("mixed_digon", "Triangle and square · two distinct crossed edges", [
            _face("f", ("c", "a", "b")),
            _face("g", ("c", "b", "d", "a")),
        ], [_disk("corner", "c")]),
    ]
