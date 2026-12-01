#!/usr/bin/env python3
"""Independent exact verifier for Q84. Run this single file under python -I."""
import argparse
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from math import isqrt, lcm
from pathlib import Path, PurePosixPath
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(value, keys):
    require(type(value) is dict and set(value) == set(keys.split()),
            f"expected record fields {keys}")


def sequence(value):
    require(type(value) is list, "expected JSON array")
    return value


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[A-Za-z0-9_.-]+", value),
            "invalid identifier")
    return value


def identifiers(value):
    ids = list(map(identifier, sequence(value)))
    require(len(set(ids)) == len(ids), "duplicate identifiers")
    return ids


def indexed(records):
    records = sequence(records)
    names = [identifier(r.get("id")) if type(r) is dict else identifier(None) for r in records]
    require(len(set(names)) == len(names), "duplicate named record")
    return dict(zip(names, records))


def rational(value):
    require(type(value) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value),
            "expected rational string")
    number = Fraction(value)
    require(str(number) == value, "noncanonical rational")
    return number


def vector(value, n):
    require(len(sequence(value)) == n, "wrong vector length")
    return tuple(map(rational, value))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def unique_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_keys,
                      parse_constant=lambda x: require(False, f"invalid JSON number {x}"))


def undirected(u, v):
    return tuple(sorted((u, v)))


def cyclic_pairs(cycle):
    return zip(cycle, cycle[1:] + cycle[:1])


def reachable(adjacency, start):
    seen, todo = {start}, [start]
    while todo:
        for target in adjacency[todo.pop()]:
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def surface(cells, vertex_ids):
    """Check edge incidence, oriented gluings, links (with multiplicity) and connectivity."""
    edges = defaultdict(list)
    links = {v: defaultdict(list) for v in vertex_ids}
    dual = {name: [] for name in cells}
    used_faces = set()
    for name, cycle in cells.items():
        require(len(set(cycle)) == len(cycle) and frozenset(cycle) not in used_faces,
                "face has repeated vertex or duplicate vertex set")
        used_faces.add(frozenset(cycle))
        for i, (u, v) in enumerate(cyclic_pairs(cycle)):
            require(u in links and v in links, "unknown face vertex")
            w = cycle[i - 1]
            links[u][w].append(v)
            links[u][v].append(w)
            edges[undirected(u, v)].append((name, i, u, v))
    boundary = set()
    for key, incidences in edges.items():
        if len(incidences) == 1:
            boundary.update(key)
        else:
            require(len(incidences) == 2, "nonmanifold edge")
            (f, i, u, v), (g, j, x, y) = incidences
            require((u, v) == (y, x), "inconsistent face orientations")
            dual[f].append((g, i, j))
            dual[g].append((f, j, i))
    for v, link in links.items():
        require(bool(link) and len(reachable(link, next(iter(link)))) == len(link),
                "unused vertex or disconnected link")
        degrees = [len(star) for star in link.values()]
        require(all(d in (1, 2) for d in degrees) and degrees.count(1) == 2 * (v in boundary),
                "vertex link must be a path or cycle")
    require(bool(dual) and len(reachable({f:[g for g, _, _ in stars] for f, stars in dual.items()},
                                          next(iter(dual)))) == len(dual), "disconnected surface")
    return edges, boundary, dual


def trim(poly):
    while poly and poly[-1] == 0:
        poly.pop()
    return poly


def divide_monic(dividend, divisor):
    remainder = dividend.copy()
    quotient = [0] * max(0, len(dividend) - len(divisor) + 1)
    while len(remainder) >= len(divisor):
        i = len(remainder) - len(divisor)
        lead = remainder[-1]
        quotient[i] = lead
        for j, c in enumerate(divisor):
            remainder[i+j] -= c * lead
        trim(remainder)
    return quotient, remainder


@lru_cache(maxsize=64)
def cyclotomic(n):
    divisors = set()
    for d in range(1, isqrt(n)+1):
        if n % d == 0:
            divisors.update((d, n//d))
    p = [-1] + [0]*(n-1) + [1]
    for d in sorted(divisors - {n}):
        p, r = divide_monic(p, cyclotomic(d))
        require(not r, "cyclotomic division failed")
    return p


def sine_product(n, powers):
    # In Z[t]/(t^n-1), 2 sin(pi a) = t^(-n/4) (t^k - t^(-k)).
    terms = {0: 1}
    for angle, count in powers.items():
        k = int(n * angle / 2)
        for _ in range(count):
            out = defaultdict(int)
            for i, c in terms.items():
                out[(i+k-n//4) % n] += c
                out[(i-k-n//4) % n] -= c
            terms = {e:c for e,c in out.items() if c}
    poly = [terms.get(i, 0) for i in range(max(terms, default=0)+1)]
    return divide_monic(trim(poly), cyclotomic(n))[1]


def metric(angles, dual):
    n = lcm(4, *(2*a.denominator for face in angles.values() for a in face))
    sides = {}
    for f, corners in angles.items():
        for i in range(len(corners)):
            angle = corners[(i+2)%3] if len(corners) == 3 else Fraction(1,6)
            angle = min(angle, 1-angle)
            sides[f,i] = Counter() if angle == Fraction(1,6) else Counter({angle:1})
    # Each scale is encoded as integer powers of the positive generator 2 sin(pi a).
    first = next(iter(dual))
    scales, todo = {first:Counter()}, deque([first])
    while todo:
        f = todo.popleft()
        for g, i, j in dual[f]:
            excess = scales[f].copy()
            excess.update(sides[f,i])
            excess.subtract(sides[g,j])
            if g not in scales:
                scales[g] = excess
                todo.append(g)
            else:
                excess.subtract(scales[g])
                if any(excess.values()):
                    require(sine_product(n, +excess) == sine_product(n, -excess),
                            "incompatible Euclidean side lengths around dual cycle")
    return n


def disk_strip(cells, selected, edges, boundary):
    """Subdivide each selected dual cell into positively oriented flags (v,e,f)."""
    vertices = set(selected)
    require(vertices and vertices.isdisjoint(boundary), "disk needs interior vertices")
    tiles, tile_vertices = {}, set()
    for f, cycle in cells.items():
        for i, v in enumerate(cycle):
            if v not in vertices:
                continue
            center, corner = ("f", f), ("v", v)
            left = ("e", undirected(v, cycle[i-1]))
            right = ("e", undirected(v, cycle[(i+1)%len(cycle)]))
            for tile in [(corner, right, center), (corner, center, left)]:
                tiles[len(tiles)] = tile
                tile_vertices.update(tile)
    subdiv, rim_vertices, _ = surface(tiles, tile_vertices)
    require(len(tile_vertices)-len(subdiv)+len(tiles) == 1, "dual region is not a disk")
    rim = defaultdict(list)
    for edge, inc in subdiv.items():
        if len(inc) == 1:
            u,v = edge
            rim[u].append(v)
            rim[v].append(u)
    require(rim and all(len(nb) == 2 for nb in rim.values()) and
            len(reachable(rim, next(iter(rim)))) == len(rim_vertices), "multiple disk boundaries")
    # For an oriented f-edge u->v, its end v lies left of the crossing f->g.
    successor = {}
    for edge, adjacent in edges.items():
        if len(vertices.intersection(edge)) == 1:
            require(len(adjacent) == 2, "disk meets surface boundary")
            a, b = adjacent
            if a[3] not in vertices:
                a, b = b, a
            require(a[0] not in successor, "repeated face center on disk boundary")
            successor[a[0]] = (b[0], a[1], b[1])
    require(successor and set(successor) == {g for g,_,_ in successor.values()},
            "invalid dual boundary")
    first = min(successor)
    strip = [first]
    for _ in successor:
        strip.append(successor[strip[-1]][0])
    require(strip[-1] == first and len(set(strip[:-1])) == len(successor), "nonsimple disk strip")
    return strip, successor


def nonzero_class(edges, boundary, chain):
    # A dual 2-chain has coefficients potential[v] at interior vertices, zero on
    # the boundary. Its dual edge coefficients are potential[v]-potential[u].
    differences = defaultdict(list)
    for edge, incidences in edges.items():
        _, _, u, v = incidences[0]
        k = chain[edge]
        differences[u].append((v,k))
        differences[v].append((u,-k))
    start = next(iter(boundary or differences))
    potential, stack = {start:0}, [start]
    while stack:
        u = stack.pop()
        for v,k in differences[u]:
            wanted = potential[u]+k
            if v in potential:
                if potential[v] != wanted:
                    return True
            else:
                potential[v] = wanted
                stack.append(v)
    return any(potential[v] != 0 for v in boundary)


def mesh_result(m):
    record(m,"id title vertices faces loops")
    require(type(m["title"]) is str, "invalid mesh title")
    vids = identifiers(m["vertices"])
    faces, loops = indexed(m["faces"]), indexed(m["loops"])
    cells, angles, directions = {}, {}, {}
    totals = Counter()
    for f, data in faces.items():
        record(data,"id vertices angles")
        cycle = identifiers(data["vertices"])
        size = len(cycle)
        require(size in (3,4), "expected triangle or square")
        a = vector(data["angles"],size)
        require(all(0 < r < 1 for r in a) and sum(a) == size-2 and
                (size == 3 or len(set(a)) == 1), "invalid Euclidean face angles")
        cells[f], angles[f] = cycle,a
        directions[f] = [sum((1-r for r in a[1:i+1]), Fraction(0)) for i in range(size)]
        totals.update(dict(zip(cycle,a)))
    edges,boundary,dual = surface(cells,vids)
    n = metric(angles, dual)
    chi = len(vids)-len(edges)+len(faces)
    defects = {v:2-int(v in boundary)-totals[v] for v in vids}
    gb = sum(defects.values())
    require(gb == 2*chi, "Gauss-Bonnet equation failed")
    result_vertices = []
    for v in vids:
        defect = defects[v]
        result_vertices.append(dict(id=v,angle_sum=str(totals[v]),defect=str(defect),
                                    boundary=v in boundary,flat=defect == 0,
                                    slit=None if v in boundary else str(max(0,defect)),
                                    overlap=None if v in boundary else str(max(0,-defect))))
    result_loops = []
    for name, loop in loops.items():
        kind = loop.get("kind")
        disk = kind == "dual_boundary"
        if disk:
            record(loop,"id kind vertices")
            selected = identifiers(loop["vertices"])
            require(set(selected) < set(vids), "disk requires proper selection of known vertices")
            strip, boundary_steps = disk_strip(cells, selected, edges, boundary)
        else:
            record(loop,"id kind faces")
            require(kind == "strip", "unknown loop kind")
            selected = []
            strip = list(map(identifier, sequence(loop["faces"])))
        require(len(strip)>=3 and strip[0] == strip[-1] and set(strip)<=set(cells),
                "strip must be a closed face walk")
        crosses, prefixes, chain = [], [Fraction(0)], Counter()
        for f,g in zip(strip,strip[1:]):
            if disk:
                # The selected cell union specifies an edge even when f and g
                # have two paired edges. The face names alone lose this datum.
                _,i,j = boundary_steps[f]
            else:
                transitions = [(i,j) for h,i,j in dual[f] if g == h]
                require(len(transitions)==1, "strip step must cross exactly one paired edge")
                i,j = transitions[0]
            u,v = cells[f][i], cells[f][(i+1)%len(cells[f])]
            edge = undirected(u,v)
            chain[edge] += 1 if edges[edge][0][0] == f else -1
            turn = (directions[g][j] + 2 - directions[f][i]) % 2 - 1
            prefixes.append((prefixes[-1]+turn)%2)
            crosses.append({"from":f,"to":g,"edge":[u,v],"turn":str(turn)})
        curvature = sum(defects[v] for v in selected)
        nonzero = nonzero_class(edges,boundary,chain)
        require(not disk or (prefixes[-1] == curvature%2 and not nonzero),
                "disk holonomy or boundary homology failed")
        result_loops.append(dict(id=name,kind=kind,faces=strip,crossings=crosses,
                                 prefix_turns=list(map(str,prefixes)),holonomy=str(prefixes[-1]),
                                 enclosed_vertices=selected,curvature_sum=str(curvature) if disk else None,
                                 disk=disk,nonzero_homology=nonzero))
    return dict(id=m["id"],counts=dict(V=len(vids),E=len(edges),F=len(faces),
                                       boundary_edges=sum(len(e)==1 for e in edges.values()),
                                       boundary_vertices=len(boundary)),
                chi=chi,closed=not boundary,metric=dict(compatible=True,cyclotomic_order=n),
                vertices=result_vertices,gauss_bonnet=dict(sum=str(gb),target=str(2*chi)),
                loops=result_loops)


def vector_strings(v):
    return list(map(str, v))


def matrix_strings(a):
    return list(map(vector_strings, a))


def mat_vec(a, v):
    return tuple(sum(x*y for x,y in zip(row,v)) for row in a)


def mat_mul(a, b):
    cols = list(zip(*b))
    return tuple(tuple(sum(x*y for x,y in zip(row,col)) for col in cols) for row in a)


def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum((-1)**j * x * det([row[:j]+row[j+1:] for row in a[1:]])
               for j,x in enumerate(a[0]) if x)


def omega(u,v):
    return sum(u[i]*v[i+1] - u[i+1]*v[i] for i in range(0,len(u),2))


def pullback(a):
    columns = list(zip(*a))
    return tuple(tuple(omega(u,v) for v in columns) for u in columns)


def shoelace(points):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in cyclic_pairs(points)) / 2


def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def segments_meet(a,b,c,d):
    # The bounding-box test handles collinear disjoint segments.
    if any(max(a[i],b[i]) < min(c[i],d[i]) or max(c[i],d[i]) < min(a[i],b[i])
           for i in (0,1)):
        return False
    return orient(a,b,c)*orient(a,b,d) <= 0 and orient(c,d,a)*orient(c,d,b) <= 0


def polygon(raw):
    points = [vector(p,2) for p in sequence(raw)]
    n = len(points)
    require(n >= 3 and len(set(points)) == n, "repeated or missing polygon vertices")
    for i,(a,b) in enumerate(cyclic_pairs(points)):
        prev = points[i-1]
        if orient(prev,a,b) == 0:
            require(sum((a[k]-prev[k])*(b[k]-a[k]) for k in (0,1)) > 0,
                    "adjacent polygon edges overlap")
        for j in range(i+2,n):
            if i != 0 or j != n-1:
                require(not segments_meet(a,b,points[j],points[(j+1)%n]),
                        "nonadjacent polygon edges meet")
    require(shoelace(points) > 0, "polygon is not counterclockwise")
    return points


def affine_image(points, a, t):
    return [tuple(x+y for x,y in zip(mat_vec(a,p),t)) for p in points]


def shear_image(points, axis, knots, slopes):
    result = []
    for start,end in cyclic_pairs(points):
        delta = end[axis]-start[axis]
        splits = sorted((x-start[axis])/delta for x,_ in knots
                        if min(start[axis],end[axis]) < x < max(start[axis],end[axis]))
        for t in [0] + splits:
            p = [u+t*(v-u) for u,v in zip(start,end)]
            x = p[axis]
            j = sum(k < x for k,_ in knots)
            anchor_x, anchor_y = knots[max(j-1,0)]
            p[1-axis] += anchor_y + slopes[j]*(x-anchor_x)
            result.append(tuple(p))
    return result


def map_result(data):
    record(data,"id title dimension steps iterations polygon target pairs")
    d, count = data["dimension"], data["iterations"]
    require(type(data["title"]) is str and type(d) is int and d in (2,4), "invalid map header")
    require(type(count) is int and 0 <= count <= 40, "invalid iteration count")
    identity = tuple(tuple(Fraction(i==j) for j in range(d)) for i in range(d))
    form = pullback(identity)
    total_a, total_t = identity, (Fraction(0),)*d
    factors, step_results, operations = [], [], []
    affine = True
    require(bool(sequence(data["steps"])), "empty step word")
    for step in data["steps"]:
        require(type(step) is dict and "kind" in step, "missing map step kind")
        kind = step["kind"]
        if kind == "affine":
            record(step,"kind matrix translation")
            require(len(sequence(step["matrix"])) == d, "wrong matrix dimension")
            a = tuple(vector(row,d) for row in step["matrix"])
            t = vector(step["translation"],d)
            factor = det(a)
            require(factor != 0, "singular affine step")
            form_a = pullback(a)
            step_results.append(dict(kind=kind,determinant=str(factor),symplectic=form_a == form,
                                     pullback=matrix_strings(form_a)))
            if affine:
                total_a = mat_mul(a,total_a)
                total_t = tuple(x+y for x,y in zip(mat_vec(a,total_t),t))
            operations.append((affine_image,(a,t)))
        else:
            record(step,"kind knots left_slope right_slope")
            require(kind in ("shear_q","shear_p") and d == 2, "invalid shear kind or dimension")
            knots = [vector(k,2) for k in sequence(step["knots"])]
            require(knots and all(x1<x2 for (x1,_),(x2,_) in zip(knots,knots[1:])),
                    "shear knots must be nonempty and strictly increasing")
            slopes = ([rational(step["left_slope"])] +
                      [(y2-y1)/(x2-x1) for (x1,y1),(x2,y2) in zip(knots,knots[1:])] +
                      [rational(step["right_slope"])])
            factor, affine = 1, False
            operations.append((shear_image, (int(kind == "shear_q"),knots,slopes)))
            step_results.append(dict(kind=kind,determinant="1",symplectic=True,
                                     slopes=vector_strings(slopes)))
        factors.append(factor)
    volume = Fraction(1)
    for factor in factors:
        volume *= factor
    form_a = pullback(total_a) if affine else None
    if affine:
        require(det(total_a) == volume, "composite determinant mismatch")
    sympl = form_a == form if affine else volume == 1
    polygons, areas, pairs, packing = [], [], [], None
    if d == 2:
        require(sequence(data["pairs"]) == [], "2D map must have empty pairs")
        points = polygon(data["polygon"])
        initial_area = shoelace(points)
        target = data["target"]
        if target is not None:
            target_area = shoelace(polygon(target))
            packing = dict(source_area=str(initial_area),target_area=str(target_area),
                           symplectic_embedding_obstructed=initial_area>target_area)
        for i in range(count+1):
            if i:
                for fn,args in operations:
                    points = fn(points,*args)
            area = shoelace(points)
            require(area == initial_area * volume**i, "image shoelace does not match Jacobian")
            polygons.append(matrix_strings(points))
            areas.append(str(area))
    else:
        require(data["polygon"] is None and data["target"] is None and sequence(data["pairs"]),
                "4D map requires null regions and at least one pair")
        for pair in data["pairs"]:
            record(pair,"u v")
            u,v = vector(pair["u"],d),vector(pair["v"],d)
            pairs.append(dict(u=vector_strings(u), v=vector_strings(v), before=str(omega(u,v)),
                              after=str(omega(mat_vec(total_a,u),mat_vec(total_a,v)))))
    return dict(id=data["id"],dimension=d,steps=step_results,
                matrix=matrix_strings(total_a) if affine else None,
                translation=vector_strings(total_t) if affine else None,determinant=str(volume),
                pullback=matrix_strings(form_a) if affine else None,symplectic=sympl,
                volume_preserving=volume == 1,polygons=polygons,areas=areas,packing=packing,pairings=pairs)


def evaluate(source):
    record(source,"schema meshes maps")
    require(source["schema"] == "q84-input-v1", "unknown input schema")
    meshes, maps = indexed(source["meshes"]), indexed(source["maps"])
    require(meshes or maps, "empty input")
    return dict(schema="q84-certificate-v1",source=source,input_sha256=sha256(canonical(source)).hexdigest(),
                meshes=[mesh_result(m) for m in meshes.values()],maps=[map_result(m) for m in maps.values()])


def verify_certificate(cert, source=None):
    record(cert,"schema source input_sha256 meshes maps")
    if source is not None:
        require(canonical(cert["source"]) == canonical(source), "certificate not bound to supplied input")
    expected = evaluate(cert["source"])
    # Compare canonical encodings so true, 1, 1.0, and "1" remain different.
    for field in expected:
        require(canonical(cert[field]) == canonical(expected[field]), f"incorrect certificate {field}")
    return expected


def verify_manifest(path):
    path = Path(path)
    manifest = read_json(path)
    record(manifest,"algorithm files")
    require(manifest["algorithm"] == "sha256" and type(manifest["files"]) is dict and manifest["files"],
            "invalid manifest header")
    base = path.resolve().parent
    for raw,digest in manifest["files"].items():
        item = PurePosixPath(raw)
        require(bool(raw) and raw == item.as_posix() and not item.is_absolute() and
                ".." not in item.parts and item.parts and "\\" not in raw, "invalid manifest path")
        file = (base/item).resolve()
        require(file.is_relative_to(base) and file.is_file(), "missing or out-of-root manifest file")
        require(type(digest) is str and re.fullmatch("[a-f0-9]{64}",digest), "invalid SHA-256 digest")
        with file.open("rb") as stream:
            h = sha256()
            for chunk in iter(lambda:stream.read(131072),b""):
                h.update(chunk)
        require(h.hexdigest() == digest, f"manifest hash mismatch: {raw}")
    return len(manifest["files"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", nargs="?", type=Path)
    parser.add_argument("--input", type=Path, help="bind verification to an independent input")
    parser.add_argument("--manifest", type=Path, help="verify frozen file SHA-256 digests")
    parser.add_argument("--states", type=Path, help="write independent recomputation as JSON")
    args = parser.parse_args()
    if args.certificate is None and (args.manifest is None or args.input or args.states):
        parser.error("provide a certificate, or --manifest only")
    try:
        if args.manifest:
            print(f"verified {verify_manifest(args.manifest)} frozen files")
        if args.certificate:
            cert = read_json(args.certificate)
            original = read_json(args.input) if args.input else None
            if args.input:
                require(original is not None, "null independent input")
            expected = verify_certificate(cert,original)
            if args.states:
                args.states.write_bytes(canonical(expected)+b"\n")
            print(f'verified {len(expected["meshes"])} meshes and {len(expected["maps"])} maps')
    except (OSError, ValueError, RecursionError) as exc:
        print(f"verification failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
