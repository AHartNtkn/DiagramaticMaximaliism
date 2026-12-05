"""Public equality networks read from the pixels of a framed binary grid."""
from __future__ import annotations

import itertools
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping


SIDES = "NESW"
CELL = 7
Port = tuple[str, int]
Node = tuple[int, int, str]
Endpoint = tuple[int, Port]
Pixels = tuple[tuple[int, ...], ...]


def native_four_port(kind: str, bits: tuple[int, int, int, int]) -> bool:
    """Native equalities, specified without any image or drawing parser."""
    north, east, south, west = bits
    if kind == "cross":
        return north == south and east == west
    if kind == "join":
        return north == east == south == west
    raise ValueError("unknown native four-port primitive")


def synthesize_crossing_patch() -> dict:
    """Separate native future signatures, then choose a public binary code.

    Alphabetic ordering of native names and numeric ordering of raw patches
    are the explicitly chosen tie breaker.  Optics alone does not select it.
    """
    assignments = tuple(itertools.product((0, 1), repeat=4))
    names = ("cross", "join")
    signatures = {
        name: tuple(native_four_port(name, b) for b in assignments)
        for name in names
    }
    groups: dict[tuple[bool, ...], list[str]] = {}
    for name in names:
        groups.setdefault(signatures[name], []).append(name)
    classes = sorted(tuple(sorted(v)) for v in groups.values())
    physical_states = (0, 1)
    if len(classes) > len(physical_states):
        raise ValueError("the available patches cannot separate the tasks")
    code = {
        name: physical_states[i]
        for i, group in enumerate(classes)
        for name in group
    }
    return {
        "code": code,
        "native_classes": [list(group) for group in classes],
        "all_assignments_checked": len(assignments),
        "separating_assignments": [
            list(b) for b in assignments
            if native_four_port("cross", b) != native_four_port("join", b)
        ],
        "cross_relation": [list(b) for b in assignments
                           if native_four_port("cross", b)],
        "join_relation": [list(b) for b in assignments
                          if native_four_port("join", b)],
    }


DESIGN = synthesize_crossing_patch()
CODE = DESIGN["code"]
DECODE = {value: name for name, value in CODE.items()}


@dataclass(frozen=True)
class Tile:
    """Raw observed arm-presence bits and one physical marker bit."""

    arms: str = ""
    marker: int = 0

    def __post_init__(self) -> None:
        if any(d not in SIDES for d in self.arms):
            raise ValueError("unknown direction")
        if len(set(self.arms)) != len(self.arms):
            raise ValueError("duplicate arm")
        object.__setattr__(self, "arms", "".join(d for d in SIDES
                                                 if d in self.arms))
        if self.marker not in (0, 1):
            raise ValueError("the patch is a bit")
        if self.marker and len(self.arms) != 4:
            raise ValueError("a marker requires four arms")


def all_tiles() -> tuple[Tile, ...]:
    tiles = [Tile("".join(d for i, d in enumerate(SIDES) if mask >> i & 1))
             for mask in range(16)]
    return tuple(tiles + [Tile(SIDES, 1)])


def native_tile(kind: str) -> Tile:
    return Tile(SIDES, CODE[kind])


def tile_pixels(tile: Tile) -> Pixels:
    image = [[0] * CELL for _ in range(CELL)]
    for d in tile.arms:
        if d == "N":
            points = ((y, 3) for y in range(4))
        elif d == "E":
            points = ((3, x) for x in range(3, 7))
        elif d == "S":
            points = ((y, 3) for y in range(3, 7))
        else:
            points = ((3, x) for x in range(4))
        for y, x in points:
            image[y][x] = 1
    if tile.marker:
        # The reserved northwest center patch is exactly one changed pixel.
        image[2][2] = 1
    return tuple(tuple(row) for row in image)


def glyph_pixels(rows: tuple[str, ...]) -> Pixels:
    image = [[0] * CELL for _ in range(CELL)]
    for y, row in enumerate(rows, 1):
        for x, char in enumerate(row, 2):
            image[y][x] = int(char)
    return tuple(tuple(row) for row in image)


EMPTY_PIXELS = tuple((0,) * CELL for _ in range(CELL))
PIN_PIXELS = {
    None: EMPTY_PIXELS,
    0: glyph_pixels(("111", "101", "101", "101", "111")),
    1: glyph_pixels(("010", "110", "010", "010", "111")),
}


def patch_pixels(points: Iterable[tuple[int, int]]) -> Pixels:
    image = [[0] * CELL for _ in range(CELL)]
    for y, x in points:
        image[y][x] = 1
    return tuple(tuple(row) for row in image)


# These visible patches fix orientation and the bounds of the physical frame.
CORNER_PIXELS = {
    "NW": patch_pixels(((1, 1), (1, 2), (1, 3), (2, 1), (3, 1))),
    "NE": patch_pixels(((1, 3), (1, 4), (1, 5), (2, 5))),
    "SE": patch_pixels(((4, 5), (5, 5), (5, 4))),
    "SW": patch_pixels(((5, 1), (4, 1))),
}


@dataclass
class Board:
    width: int
    height: int
    tiles: tuple[tuple[Tile, ...], ...]
    pins: dict[Port, int]


def board(rows: Iterable[Iterable[Tile]],
          pins: Mapping[Port, int] | None = None) -> Board:
    tiles = tuple(tuple(row) for row in rows)
    result = Board(len(tiles[0]) if tiles else 0, len(tiles), tiles,
                   dict(pins or {}))
    validate_board(result)
    return result


def blank_board(width: int, height: int) -> Board:
    result = Board(width, height,
                   tuple(tuple(Tile() for _ in range(width))
                         for _ in range(height)), {})
    validate_board(result)
    return result


def port_key(port: Port) -> tuple[int, int]:
    return SIDES.index(port[0]), port[1]


def port_name(port: Port) -> str:
    return port[0] + str(port[1])


def parse_port(text: str) -> Port:
    if len(text) < 2 or text[0] not in SIDES or not text[1:].isdigit():
        raise ValueError("ports have a side and a nonnegative index, e.g. E0")
    return text[0], int(text[1:])


def boundary_nodes(page: Board) -> dict[Port, Node]:
    boundary: dict[Port, Node] = {}
    if not page.width or not page.height:
        return boundary
    for x in range(page.width):
        if "N" in page.tiles[0][x].arms:
            boundary[("N", x)] = (0, x, "N")
        if "S" in page.tiles[-1][x].arms:
            boundary[("S", x)] = (page.height - 1, x, "S")
    for y in range(page.height):
        if "W" in page.tiles[y][0].arms:
            boundary[("W", y)] = (y, 0, "W")
        if "E" in page.tiles[y][-1].arms:
            boundary[("E", y)] = (y, page.width - 1, "E")
    return dict(sorted(boundary.items(), key=lambda item: port_key(item[0])))


def validate_board(page: Board) -> None:
    if page.width < 0 or page.height < 0:
        raise ValueError("negative grid dimension")
    if len(page.tiles) != page.height:
        raise ValueError("wrong row count")
    if any(len(row) != page.width for row in page.tiles):
        raise ValueError("wrong column count")
    for y, row in enumerate(page.tiles):
        for x, tile in enumerate(row):
            if x + 1 < page.width:
                if ("E" in tile.arms) != ("W" in row[x + 1].arms):
                    raise ValueError("unmatched horizontal seam")
            if y + 1 < page.height:
                if ("S" in tile.arms) != ("N" in page.tiles[y + 1][x].arms):
                    raise ValueError("unmatched vertical seam")
    boundary = boundary_nodes(page)
    if any(p not in boundary or value not in (0, 1)
           for p, value in page.pins.items()):
        raise ValueError("pins must be bits at active boundary terminals")


def render_pixels(page: Board) -> Pixels:
    validate_board(page)
    image = [[0] * (CELL * (page.width + 2))
             for _ in range(CELL * (page.height + 2))]

    def put(tile_y: int, tile_x: int, patch: Pixels) -> None:
        for y, row in enumerate(patch):
            for x, value in enumerate(row):
                image[CELL * tile_y + y][CELL * tile_x + x] = value

    for y, row in enumerate(page.tiles, 1):
        for x, tile in enumerate(row, 1):
            put(y, x, tile_pixels(tile))
    for name, y, x in (("NW", 0, 0), ("NE", 0, page.width + 1),
                       ("SE", page.height + 1, page.width + 1),
                       ("SW", page.height + 1, 0)):
        put(y, x, CORNER_PIXELS[name])
    for x in range(page.width):
        put(0, x + 1, PIN_PIXELS[page.pins.get(("N", x))])
        put(page.height + 1, x + 1, PIN_PIXELS[page.pins.get(("S", x))])
    for y in range(page.height):
        put(y + 1, 0, PIN_PIXELS[page.pins.get(("W", y))])
        put(y + 1, page.width + 1, PIN_PIXELS[page.pins.get(("E", y))])
    return tuple(tuple(row) for row in image)


def write_pixels(path: str | Path, pixels: Pixels) -> None:
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    if not height or not width or any(len(row) != width for row in pixels):
        raise ValueError("a PBM needs a nonempty rectangular bitmap")
    if any(value not in (0, 1) for row in pixels for value in row):
        raise ValueError("PBM pixels are bits")
    text = "P1\n{} {}\n".format(width, height)
    text += "\n".join(" ".join(map(str, row)) for row in pixels) + "\n"
    Path(path).write_text(text, encoding="ascii")


def write_board(path: str | Path, page: Board) -> None:
    write_pixels(path, render_pixels(page))


def read_pixels(path: str | Path) -> Pixels:
    # PBM comments are ignored, never interpreted as data or meaning.
    tokens = " ".join(line.split("#", 1)[0]
                      for line in Path(path).read_text(encoding="ascii").splitlines()).split()
    if len(tokens) < 3 or tokens[0] != "P1":
        raise ValueError("expected a plain monochrome P1 bitmap")
    width, height = map(int, tokens[1:3])
    if width <= 0 or height <= 0 or len(tokens) != 3 + width * height:
        raise ValueError("invalid PBM size or pixel count")
    if any(token not in ("0", "1") for token in tokens[3:]):
        raise ValueError("invalid PBM pixel")
    values = tuple(map(int, tokens[3:]))
    return tuple(values[y * width:(y + 1) * width] for y in range(height))


def parse_pixels(pixels: Pixels) -> Board:
    pixel_height = len(pixels)
    pixel_width = len(pixels[0]) if pixels else 0
    if (pixel_width < 2 * CELL or pixel_height < 2 * CELL
            or pixel_width % CELL or pixel_height % CELL
            or any(len(row) != pixel_width for row in pixels)):
        raise ValueError("image does not fit the public cell frame")
    width, height = pixel_width // CELL - 2, pixel_height // CELL - 2

    def get(y: int, x: int) -> Pixels:
        return tuple(tuple(row[CELL * x:CELL * (x + 1)])
                     for row in pixels[CELL * y:CELL * (y + 1)])

    for name, y, x in (("NW", 0, 0), ("NE", 0, width + 1),
                       ("SE", height + 1, width + 1),
                       ("SW", height + 1, 0)):
        if get(y, x) != CORNER_PIXELS[name]:
            raise ValueError("invalid visible registration patch")
    raw_decoder = {tile_pixels(tile): tile for tile in all_tiles()}
    try:
        tiles = tuple(tuple(raw_decoder[get(y + 1, x + 1)]
                            for x in range(width)) for y in range(height))
    except KeyError as exc:
        raise ValueError("unrecognized or malformed physical tile") from exc
    pin_decoder = {patch: pin for pin, patch in PIN_PIXELS.items()}
    pins: dict[Port, int] = {}
    positions = []
    for x in range(width):
        positions += [(("N", x), 0, x + 1),
                      (("S", x), height + 1, x + 1)]
    for y in range(height):
        positions += [(("W", y), y + 1, 0),
                      (("E", y), y + 1, width + 1)]
    for port, y, x in positions:
        try:
            value = pin_decoder[get(y, x)]
        except KeyError as exc:
            raise ValueError("unrecognized physical pin glyph") from exc
        if value is not None:
            pins[port] = value
    page = Board(width, height, tiles, pins)
    validate_board(page)
    return page


def read_board(path: str | Path) -> Board:
    return parse_pixels(read_pixels(path))


def graph_from_board(page: Board) -> tuple[set[Node], list[tuple[Node, Node]], dict[Port, Node]]:
    validate_board(page)
    nodes: set[Node] = set()
    edges: list[tuple[Node, Node]] = []
    for y, row in enumerate(page.tiles):
        for x, tile in enumerate(row):
            local = [(y, x, d) for d in tile.arms]
            nodes.update(local)
            if len(local) == 4 and DECODE[tile.marker] == "cross":
                pairs = (("N", "S"), ("E", "W"))
                edges.extend(((y, x, a), (y, x, b)) for a, b in pairs)
            else:
                edges.extend(zip(local, local[1:]))
            if "E" in tile.arms and x + 1 < page.width:
                edges.append(((y, x, "E"), (y, x + 1, "W")))
            if "S" in tile.arms and y + 1 < page.height:
                edges.append(((y, x, "S"), (y + 1, x, "N")))
    return nodes, edges, boundary_nodes(page)


def connected_classes(page: Board) -> tuple[dict[Node, int], list[tuple[Node, ...]],
                                          list[tuple[Node, Node]], dict[Port, Node]]:
    nodes, edges, boundary = graph_from_board(page)
    adjacency = {node: [] for node in nodes}
    for left, right in edges:
        adjacency[left].append(right)
        adjacency[right].append(left)
    classes: list[tuple[Node, ...]] = []
    index: dict[Node, int] = {}
    for start in sorted(nodes):
        if start in index:
            continue
        number = len(classes)
        queue = [start]
        index[start] = number
        members = []
        while queue:
            node = queue.pop()
            members.append(node)
            for neighbor in adjacency[node]:
                if neighbor not in index:
                    index[neighbor] = number
                    queue.append(neighbor)
        classes.append(tuple(sorted(members)))
    return index, classes, edges, boundary


def boundary_partition(page: Board) -> tuple[tuple[Port, ...], ...]:
    index, _, _, boundary = connected_classes(page)
    groups: dict[int, list[Port]] = {}
    for port, node in boundary.items():
        groups.setdefault(index[node], []).append(port)
    result = [tuple(sorted(group, key=port_key)) for group in groups.values()]
    return tuple(sorted(result, key=lambda group: port_key(group[0])))


def truth_table(page: Board) -> tuple[tuple[int, ...], ...]:
    ports = tuple(boundary_nodes(page))
    partition = boundary_partition(page)
    answers = []
    for bits in itertools.product((0, 1), repeat=len(ports)):
        values = dict(zip(ports, bits))
        if all(len({values[p] for p in group}) <= 1 for group in partition):
            answers.append(bits)
    return tuple(answers)


def find_path(edges: list[tuple[Node, Node]], start: Node, end: Node) -> tuple[Node, ...]:
    adjacency: dict[Node, list[Node]] = {}
    for left, right in edges:
        adjacency.setdefault(left, []).append(right)
        adjacency.setdefault(right, []).append(left)
    previous: dict[Node, Node | None] = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == end:
            path = []
            current: Node | None = end
            while current is not None:
                path.append(current)
                current = previous[current]
            return tuple(reversed(path))
        for neighbor in adjacency.get(node, ()):
            if neighbor not in previous:
                previous[neighbor] = node
                queue.append(neighbor)
    raise ValueError("no equality path joins the requested nodes")


@dataclass
class Answer:
    feasible: bool
    boundary_assignment: dict[Port, int]
    grid_assignment: dict[Node, int]
    conflict_ports: tuple[Port, ...] = ()
    conflict_path: tuple[Node, ...] = ()


def solve(page: Board) -> Answer:
    index, classes, edges, boundary = connected_classes(page)
    demands: dict[int, dict[int, Port]] = {}
    for port in sorted(page.pins, key=port_key):
        demands.setdefault(index[boundary[port]], {})[page.pins[port]] = port
    for demand in demands.values():
        if 0 in demand and 1 in demand:
            ports = (demand[0], demand[1])
            return Answer(False, {}, {}, ports,
                          find_path(edges, boundary[ports[0]], boundary[ports[1]]))
    assignment = {
        node: next(iter(demands.get(number, {0: ("N", 0)})))
        for number, members in enumerate(classes) for node in members
    }
    return Answer(True, {port: assignment[node] for port, node in boundary.items()},
                  assignment)


def check_answer(page: Board, answer: Answer) -> bool:
    """Check the supplied certificate by local equalities, without solving."""
    nodes, edges, boundary = graph_from_board(page)
    if answer.feasible:
        return (set(answer.grid_assignment) == nodes
                and all(value in (0, 1) for value in answer.grid_assignment.values())
                and all(answer.grid_assignment[a] == answer.grid_assignment[b]
                        for a, b in edges)
                and all(answer.grid_assignment[boundary[p]] == value
                        for p, value in page.pins.items())
                and answer.boundary_assignment == {
                    p: answer.grid_assignment[node] for p, node in boundary.items()})
    if len(answer.conflict_ports) != 2 or not answer.conflict_path:
        return False
    zero, one = answer.conflict_ports
    if page.pins.get(zero) != 0 or page.pins.get(one) != 1:
        return False
    edge_set = {frozenset(pair) for pair in edges}
    return (answer.conflict_path[0] == boundary[zero]
            and answer.conflict_path[-1] == boundary[one]
            and all(frozenset((a, b)) in edge_set
                    for a, b in zip(answer.conflict_path, answer.conflict_path[1:])))


def repin(page: Board, port: Port, value: int | None) -> Board:
    if port not in boundary_nodes(page):
        raise ValueError("the requested boundary terminal is absent")
    pins = dict(page.pins)
    if value is None:
        pins.pop(port, None)
    else:
        pins[port] = value
    result = Board(page.width, page.height, page.tiles, pins)
    validate_board(result)
    return result


def replace_pin_file(source: str | Path, destination: str | Path,
                     port: Port, value: int | None) -> None:
    write_board(destination, repin(read_board(source), port, value))


def glue_horizontal(left: Board, right: Board) -> Board:
    """Identify matching unpinned seam ports; all remaining pins stay visible."""
    validate_board(left)
    validate_board(right)
    if left.height != right.height or not left.width or not right.width:
        raise ValueError("horizontal gluing needs nonzero widths and equal heights")
    for y in range(left.height):
        if ("E" in left.tiles[y][-1].arms) != ("W" in right.tiles[y][0].arms):
            raise ValueError("the independently authored seam types do not match")
        if ("E", y) in left.pins or ("W", y) in right.pins:
            raise ValueError("a glued seam must not erase a pin; unpin or retain it visibly")
    pins = {p: v for p, v in left.pins.items() if p[0] != "E"}
    for (side, i), value in right.pins.items():
        if side != "W":
            pins[(side, i + left.width if side in "NS" else i)] = value
    return board((a + b for a, b in zip(left.tiles, right.tiles)), pins)


def glue_horizontal_files(left: str | Path, right: str | Path,
                          destination: str | Path) -> None:
    write_board(destination, glue_horizontal(read_board(left), read_board(right)))


def overlay_crossing_files(vertical: str | Path, horizontal: str | Path,
                           destination: str | Path, identify: bool) -> None:
    """Compose two independent one-cell PBMs, explicitly choosing identification."""
    above, across = read_board(vertical), read_board(horizontal)
    if (above.width, above.height, above.tiles) != (1, 1, ((Tile("NS"),),)):
        raise ValueError("the first fragment must be a vertical equality wire")
    if (across.width, across.height, across.tiles) != (1, 1, ((Tile("EW"),),)):
        raise ValueError("the second fragment must be a horizontal equality wire")
    if set(above.pins) & set(across.pins):
        raise ValueError("independent fragments cannot disagree on a visible pin")
    pins = dict(above.pins)
    pins.update(across.pins)
    tile = native_tile("join" if identify else "cross")
    write_board(destination, board(((tile,),), pins))


def partition_board(groups: Iterable[Iterable[int]], n: int) -> Board:
    """Author every partition of n top-boundary terminals in at most n² cells."""
    groups = tuple(sorted((tuple(sorted(group)) for group in groups),
                          key=lambda group: group[0] if group else -1))
    flat = tuple(i for group in groups for i in group)
    if n < 0 or sorted(flat) != list(range(n)) or any(not g for g in groups):
        raise ValueError("groups must partition exactly 0,...,n-1")
    if n == 0:
        return blank_board(0, 0)
    height = len(groups)
    arms = [[set() for _ in range(n)] for _ in range(height)]
    marker = [[0 for _ in range(n)] for _ in range(height)]
    for y, group in enumerate(groups):
        for x in group:
            for r in range(y + 1):
                arms[r][x].add("N")
                if r < y:
                    arms[r][x].add("S")
        if len(group) > 1:
            for x in range(group[0], group[-1] + 1):
                if x > group[0]:
                    arms[y][x].add("W")
                if x < group[-1]:
                    arms[y][x].add("E")
    # Every four-arm intersection is a bus crossed by another class's wire.
    for y in range(height):
        for x in range(n):
            if len(arms[y][x]) == 4:
                marker[y][x] = CODE["cross"]
    return board(tuple(tuple(Tile("".join(d for d in SIDES if d in arms[y][x]),
                                  marker[y][x]) for x in range(n))
                       for y in range(height)))


def compose(pages: Iterable[Board],
            pairs: Iterable[tuple[Endpoint, Endpoint]] = (),
            hide: Iterable[Endpoint] = ()) -> tuple[Board, dict[Endpoint, Port]]:
    """Compose observed boundary relations, then compile a public fresh page.

    An endpoint is ``(input_position, (side, offset))``, with zero-based input
    positions and visible geometric side/offsets.  ``pairs`` imposes equality
    on its selected endpoints.  Selected endpoints must be unpinned.  ``hide``
    separately removes selected *unpinned* terminals from the result boundary.
    Pair endpoints are NOT hidden automatically: an ordinary gluing request
    explicitly lists both endpoints in ``hide``.  An endpoint may appear in
    multiple pairs; identification is their transitive closure.

    Every surviving endpoint is kept in input order, then N/E/S/W side order
    and increasing offset.  It is reindexed to N0,N1,... on the new page.
    The returned mapping is this public reindexing.  Pins on all surviving
    endpoints are preserved, including inconsistent pins after identification.

    No original internal vertex, graph history, or persistent identifier is
    used.  Native internal structure is discarded only under the proved
    boundary-relation equivalence.  The entire new raster must be charged.
    """
    pages = tuple(pages)
    for page in pages:
        validate_board(page)
    endpoints = tuple((i, port) for i, page in enumerate(pages)
                      for port in boundary_nodes(page))
    endpoint_set = set(endpoints)
    pairs = tuple(pairs)
    hidden = set(hide)

    def require_endpoint(endpoint: Endpoint) -> None:
        if endpoint not in endpoint_set:
            raise ValueError("a requested endpoint is not an exposed input terminal")

    def require_unpinned(endpoint: Endpoint) -> None:
        require_endpoint(endpoint)
        i, port = endpoint
        if port in pages[i].pins:
            raise ValueError("identification or hiding may not erase a pinned terminal")

    for left, right in pairs:
        require_unpinned(left)
        require_unpinned(right)
    for endpoint in hidden:
        require_unpinned(endpoint)

    parent = {endpoint: endpoint for endpoint in endpoints}

    def find(endpoint: Endpoint) -> Endpoint:
        root = endpoint
        while parent[root] != root:
            root = parent[root]
        while parent[endpoint] != endpoint:
            next_endpoint = parent[endpoint]
            parent[endpoint] = root
            endpoint = next_endpoint
        return root

    def unite(left: Endpoint, right: Endpoint) -> None:
        parent[find(right)] = find(left)

    for i, page in enumerate(pages):
        for group in boundary_partition(page):
            for port in group[1:]:
                unite((i, group[0]), (i, port))
    for left, right in pairs:
        unite(left, right)
    surviving = tuple(endpoint for endpoint in endpoints if endpoint not in hidden)
    groups: dict[Endpoint, list[int]] = {}
    reindex: dict[Endpoint, Port] = {}
    pins: dict[Port, int] = {}
    for index, endpoint in enumerate(surviving):
        groups.setdefault(find(endpoint), []).append(index)
        target = ("N", index)
        reindex[endpoint] = target
        i, port = endpoint
        if port in pages[i].pins:
            pins[target] = pages[i].pins[port]
    compiled = partition_board(groups.values(), len(surviving))
    result = Board(compiled.width, compiled.height, compiled.tiles, pins)
    validate_board(result)
    return result, reindex


def parse_endpoint(value: object) -> Endpoint:
    """Read a public selector ``[input_position, "N0"]`` from a request."""
    if (not isinstance(value, list) or len(value) != 2
            or type(value[0]) is not int or value[0] < 0
            or not isinstance(value[1], str)):
        raise ValueError("an endpoint selector is [nonnegative input index, port name]")
    return value[0], parse_port(value[1])


def compose_files(sources: Iterable[str | Path], destination: str | Path,
                  request: Mapping, include_truth_table: bool = False) -> dict:
    """Apply a public pairs/hide request using only independently read PBMs.

    Example request:
      {"pairs": [[[0,"E0"],[1,"W0"]]],
       "hide": [[0,"E0"],[1,"W0"]]}
    The JSON is an operation request, not a source-state or decoding sidecar.
    """
    if not isinstance(request, Mapping) or set(request) - {"pairs", "hide"}:
        raise ValueError("composition requests have only pairs and hide fields")
    raw_pairs, raw_hide = request.get("pairs", []), request.get("hide", [])
    if not isinstance(raw_pairs, list) or not isinstance(raw_hide, list):
        raise ValueError("pairs and hide must be lists")
    pairs = []
    for pair in raw_pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("each equality request needs two endpoint selectors")
        pairs.append((parse_endpoint(pair[0]), parse_endpoint(pair[1])))
    hidden = [parse_endpoint(endpoint) for endpoint in raw_hide]
    pages = tuple(read_board(path) for path in sources)
    result, reindex = compose(pages, pairs, hidden)
    write_board(destination, result)
    return {
        "result": describe(result, include_truth_table),
        "reindex": [{"input": i, "from": port_name(port), "to": port_name(target)}
                    for (i, port), target in reindex.items()],
    }


def node_name(node: Node) -> str:
    y, x, d = node
    return f"r{y}c{x}{d}"


def describe(page: Board, include_truth_table: bool = True) -> dict:
    answer = solve(page)
    if not check_answer(page, answer):
        raise AssertionError("the native certificate failed local checking")
    nodes, edges, boundary = graph_from_board(page)
    raster = render_pixels(page)
    result = {
        "grid": [page.width, page.height],
        "physical_pixels": len(raster) * len(raster[0]),
        "black_pixels": sum(map(sum, raster)),
        "ports": [port_name(p) for p in boundary],
        "partition": [[port_name(p) for p in group]
                      for group in boundary_partition(page)],
        "pins": {port_name(p): v for p, v in sorted(page.pins.items(),
                                                  key=lambda item: port_key(item[0]))},
        "feasible": answer.feasible,
        "boundary_witness": {port_name(p): v for p, v in answer.boundary_assignment.items()},
        "grid_witness": {node_name(p): v for p, v in sorted(answer.grid_assignment.items())},
        "conflict_ports": [port_name(p) for p in answer.conflict_ports],
        "conflict_path": [node_name(p) for p in answer.conflict_path],
        "certificate_checked": True,
        "active_half_edges": len(nodes),
        "equality_edges": len(edges),
    }
    if include_truth_table:
        result["truth_table"] = [list(row) for row in truth_table(page)]
    return result


def inspect_file(path: str | Path, include_truth_table: bool = True) -> dict:
    return describe(read_board(path), include_truth_table)
