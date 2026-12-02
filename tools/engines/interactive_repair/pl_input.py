"""Syntax and affine substitution for the bounded rational PL contract."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import re


def require(value, message):
    if not value:
        raise ValueError(message)


def fields(obj, allowed, required=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(allowed),
            "unexpected or missing fields")


def rational(x):
    require(type(x) is int or (type(x) is str and
            re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", x)),
            "expected integer or rational string")
    return Q(x)


def vector(data, length):
    require(isinstance(data, list) and len(data) == length, "wrong affine row length")
    return tuple(rational(x) for x in data)


def seq(x, allow_empty=False):
    require(isinstance(x, list) and (allow_empty or len(x) > 0), "expected list")
    return x


def box(data):
    pairs = tuple(vector(row, 2) for row in seq(data))
    require(all(lo <= hi for lo, hi in pairs), "reversed box")
    return pairs


def unit(n, i, shift=0, scale=1):
    return tuple(Q(scale if k == i else 0) for k in range(n)) + (Q(shift),)


def identity(n):
    return tuple(unit(n, j) for j in range(n))


def neg(row):
    return tuple(-a for a in row)


def sub(left, right):
    return tuple(x-y for x, y in zip(left, right))


def boxrows(bounds):
    atoms = []
    for i, (lo, hi) in enumerate(bounds):
        atoms.extend(((unit(len(bounds), i, lo, -1), False),
                      (unit(len(bounds), i, -hi), False)))
    return tuple(atoms)


def atoms(data, n, closed=False):
    rows = []
    for item in seq(data, True):
        require(isinstance(item, dict) and len(item) == 1, "expected one inequality")
        op, coeff = next(iter(item.items()))
        require(op == "le" or (not closed and op == "lt"), "unexpected inequality")
        rows.append((vector(coeff, n+1), op == "lt"))
    return tuple(rows)


def poly(obj):
    fields(obj, ("box","where"), ("box",))
    bounds = box(obj["box"])
    return bounds, boxrows(bounds) + atoms(obj.get("where", []), len(bounds), True)


def matrix(data, n, m=None):
    rows = tuple(vector(row, n+1) for row in seq(data))
    require(m is None or len(rows) == m, "wrong output dimension")
    return rows


def compose(form, inn):
    return tuple(sum((a * row[j] for a, row in zip(form[:-1], inn)), Q(0))
                 + (form[-1] if j == len(inn[0])-1 else 0)
                 for j in range(len(inn[0])))


def apply(mat, inn):
    return tuple(compose(row, inn) for row in mat)


def pull(region, inn):
    return tuple((compose(row, inn), strict) for row, strict in region)


def complement(atom):
    row, strict = atom
    return neg(row), not strict


def clamp(bounds):
    choices = []
    n = len(bounds)
    for i, (lo, hi) in enumerate(bounds):
        x = unit(n, i)
        low = unit(n, -1, lo)
        high = unit(n, -1, hi)
        choices.append((
            (((sub(x, low), False),), low),
            (((sub(low, x), False), (sub(x, high), False)), x),
            (((sub(high, x), False),), high)
        ))
    return tuple((sum((guard for guard, _ in choice), ()),
                  tuple(row for _, row in choice)) for choice in product(*choices))


def read_map(obj, n):
    fields(obj, ("clamp","pieces","map"))
    require(len(obj) == 1, "expected one map constructor")
    if "clamp" in obj:
        b = box(obj["clamp"])
        require(len(b) == n, "clamp dimension")
        return clamp(b)
    if "map" in obj:
        return (((),matrix(obj["map"],n,n)),)
    result = []
    for piece in seq(obj["pieces"]):
        fields(piece, ("when","map"), ("when","map"))
        result.append((atoms(piece["when"],n,True),matrix(piece["map"],n,n)))
    return tuple(result)


def box_image(mat, bounds):
    return tuple((row[-1]+sum(min(a*l,a*h) for a,(l,h) in zip(row,bounds)),
                  row[-1]+sum(max(a*l,a*h) for a,(l,h) in zip(row,bounds)))
                 for row in mat)


@dataclass
class Model:
    n: int
    ambient: tuple
    legal: tuple
    tasks: tuple
    repairs: tuple
    views: tuple
    charts: tuple
    cues: tuple
    gestures: tuple
    laws: tuple
    grid: Q
    menus: tuple
    baseline: tuple | None


def named(entries):
    seen = set()
    for obj in seq(entries, True):
        require(isinstance(obj, dict) and isinstance(obj.get("id"), str)
                and obj["id"] and obj["id"] not in seen, "duplicate or missing id")
        seen.add(obj["id"])
        yield obj


def parse(s):
    mandatory = ("schema","ambient","legal","tasks","grid","viewport")
    fields(s, (*mandatory,"geometry","repairs","views","charts","cues","gestures",
               "laws","baseline"), mandatory)
    require(s["schema"] == "q103.pl/1", "PL schema required")
    a,M = poly(s["ambient"])
    c,C = poly(s["legal"])
    n = len(a)
    require(n == len(c), "state dimension")
    tasks = []
    for t in named(s["tasks"]):
        fields(t, ("id","when"), ("id","when"))
        tasks.append(atoms(t["when"],n))
    require(tasks, "empty task list")
    grid = rational(s["grid"])
    require(grid > 0, "nonpositive grid")
    rectangular = not s["legal"].get("where")
    if "repairs" in s:
        repairs = tuple(read_map(x,n) for x in seq(s["repairs"]))
    else:
        require(rectangular,"nonbox legal set requires a repair menu")
        repairs = (clamp(c),)
    views = []
    for v in named(s.get("views",[])):
        fields(v, ("id","map","repairs"), ("id","map"))
        pi = matrix(v["map"],n)
        if "repairs" in v:
            menu = tuple(read_map(x,len(pi)) for x in seq(v["repairs"]))
        else:
            indices = [[j for j,x in enumerate(row[:-1]) if x] for row in pi]
            require(rectangular and all(len(ix) <= 1 for ix in indices),
                    "general view requires explicit repair menu")
            menu = (clamp(box_image(pi,c)),)
        views.append((pi,menu))
    g = matrix(s["geometry"],n) if "geometry" in s else identity(n)
    viewport = box(s["viewport"])
    charts = []
    if "charts" in s:
        for ch in seq(s["charts"]):
            fields(ch, ("map","viewport"), ("map",))
            bounds = box(ch["viewport"]) if "viewport" in ch else viewport
            if len(bounds) == len(viewport):
                require(bounds == viewport,"chart changes the fixed viewport")
            else:
                require(len(set(viewport)) == 1 and all(b == viewport[0] for b in bounds),
                        "dimension change requires the same uniform coordinate interval")
            mat = matrix(ch["map"],len(g),len(bounds))
            charts.append((apply(mat,g),bounds))
    else:
        require(len(g) == len(viewport), "default chart dimension")
        charts.append((g,viewport))
        normalized = []
        for j, ((lo,hi),(a0,a1)) in enumerate(zip(box_image(g,c),viewport)):
            factor = (a1-a0)/(hi-lo) if hi != lo else Q(0)
            normalized.append(unit(len(g),j,a0-factor*lo,factor))
        normalized = apply(normalized,g)
        if normalized != g:
            charts.append((normalized,viewport))
    cues = []
    for p in named(s.get("cues",[])):
        fields(p, ("id","meaning","choices"), ("id","meaning","choices"))
        cues.append((atoms(p["meaning"],n),tuple(atoms(z,n) for z in seq(p["choices"]))))
    gestures = []
    for k in seq(s.get("gestures",[{"all_segments":True}])):
        if k == {"all_segments":True} and k["all_segments"] is True:
            gestures.append(None)
        else:
            fields(k, ("targets",), ("targets",))
            gestures.append(tuple(read_map(z,n) for z in seq(k["targets"])))
    laws = []
    for l in named(s.get("laws",[])):
        fields(l, ("id","when","then"), ("id","then"))
        laws.append((atoms(l.get("when",[]),n),atoms(l["then"],2*n)))
    menus = tuple(map(len,[repairs,*[rs for _,rs in views],charts,
                            *[opts for _,opts in cues],gestures]))
    baseline = s.get("baseline")
    if baseline is not None:
        require(isinstance(baseline,list) and len(baseline) == len(menus)
                and all(type(i) is int and 0 <= i < m for i,m in zip(baseline,menus)),
                "invalid baseline index")
        baseline = tuple(baseline)
    return Model(n,M,C,tuple(tasks),repairs,tuple(views),tuple(charts),tuple(cues),
                 tuple(gestures),tuple(laws),grid,menus,baseline)


def read_affine_search(s):
    mandatory = ("schema","points","grid","viewport")
    fields(s,(*mandatory,"min_grid_margin","min_task_radius","objectives"),mandatory)
    require(s.get("objectives","frontier")=="frontier","unknown objective request")
    require(s["schema"] == "q103.affine/1", "affine threshold schema required")
    points, tasks = [], []
    for obj in seq(s["points"]):
        fields(obj,("at","task"),("at","task"))
        require(isinstance(obj["task"],str) and obj["task"],"nonempty task ID required")
        at = seq(obj["at"])
        points.append(vector(at,len(points[0]) if points else len(at)))
        tasks.append(obj["task"])
    grid = rational(s["grid"])
    margin = rational(s.get("min_grid_margin",0))
    radius = rational(s.get("min_task_radius",0))
    require(grid > 0 and margin >= 0 and radius >= 0,"invalid grid or lower bound")
    return tuple(points),tuple(tasks),box(s["viewport"]),grid,margin,radius


def report_types(value):
    """Return finite JSON structure with Boolean and integer values type-distinct."""
    if type(value) is dict:
        return {k:report_types(v) for k,v in value.items()}
    if type(value) is list:
        return [report_types(v) for v in value]
    require(value is None or type(value) in (int,bool,str),"invalid report scalar")
    return (type(value),value)


def same_report(actual,expected):
    return report_types(actual) == report_types(expected)
