"""Derive a binary-mark language and exact translations from lattice orders."""


def bits(mask):
    """Yield set-bit indices in storage order, without a semantic preference."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def tables(source):
    """Validate a finite order and derive its two binary lattice operations."""
    if not isinstance(source, dict):
        raise ValueError("source must be a JSON record with a leq matrix")
    rel = source.get("leq")
    if not isinstance(rel, list) or not rel:
        raise ValueError("leq must be a nonempty square Boolean matrix")
    n = len(rel)
    if any(not isinstance(row, list) or len(row) != n for row in rel):
        raise ValueError("leq must be square")
    if any(type(v) is not bool for row in rel for v in row):
        raise ValueError("leq entries must be Boolean")
    labels = source.get("labels", [str(i) for i in range(n)])
    if not isinstance(labels, list) or len(labels) != n or any(not isinstance(s, str) for s in labels):
        raise ValueError("labels must give one string per element")
    up = [sum(1 << j for j in range(n) if rel[i][j]) for i in range(n)]
    down = [sum(1 << i for i in range(n) if rel[i][j]) for j in range(n)]
    for i in range(n):
        if not rel[i][i]:
            raise ValueError("order is not reflexive")
        for j in range(n):
            if i != j and rel[i][j] and rel[j][i]:
                raise ValueError("order is not antisymmetric")
            if rel[i][j] and up[j] & ~up[i]:
                raise ValueError("order is not transitive")
    full = (1 << n) - 1
    bottoms = [i for i in range(n) if up[i] == full]
    tops = [i for i in range(n) if down[i] == full]
    if len(bottoms) != 1 or len(tops) != 1:
        raise ValueError("order lacks bottom or top")

    def extreme(candidates, ideals):
        matches = [x for x in bits(candidates) if not candidates & ~ideals[x]]
        if len(matches) != 1:
            raise ValueError("order is not a lattice")
        return matches[0]

    meet = [[extreme(down[x] & down[y], down) for y in range(n)] for x in range(n)]
    join = [[extreme(up[x] & up[y], up) for y in range(n)] for x in range(n)]
    return meet, join, bottoms[0], tops[0], down


def subset_joins(basis, join, bottom):
    """One source join-table lookup per nonempty subset."""
    values = [bottom] * (1 << len(basis))
    for mask in range(1, len(values)):
        low = mask & -mask
        values[mask] = join[values[mask ^ low]][basis[low.bit_length() - 1]]
    return values


def compile_lattice(source):
    meet, join, bottom, top, down = tables(source)
    rel = source["leq"]
    n = len(rel)
    # A nonzero j is irreducible precisely when its strict lower ideal has a maximum.
    basis = []
    for j in range(n):
        strict = down[j] & ~(1 << j)
        if j != bottom and any(down[x] == strict for x in bits(strict)):
            basis.append(j)
    codes = [sum(1 << b for b, j in enumerate(basis) if rel[j][x]) for x in range(n)]

    # Prime irreducibles characterize distributivity. Failure supplies an actual
    # meet-over-join counterexample with first argument j.
    witness = next(([j, x, y] for j in basis for x in range(n) for y in range(n)
                    if rel[j][join[x][y]] and not rel[j][x] and not rel[j][y]), None)
    distributive = witness is None
    rules = []
    if distributive:
        # Complete direct unary basis. Avoid a needless powerset enumeration.
        rules = [{"premise": 1 << b, "conclusion": q}
                 for b, j in enumerate(basis) for q, k in enumerate(basis)
                 if b != q and rel[k][j]]
    else:
        values = subset_joins(basis, join, bottom)
        hulls = [codes[x] for x in values]
        for mask, hull in enumerate(hulls):
            for q in bits(hull & ~mask):
                if all(not (hulls[mask ^ (1 << b)] & (1 << q)) for b in bits(mask)):
                    rules.append({"premise": mask, "conclusion": q})
    rules.sort(key=lambda r: (r["premise"].bit_count(), r["premise"], r["conclusion"]))
    normalized_source = {"name": str(source.get("name", "finite lattice")),
                         "labels": list(source.get("labels", map(str, range(n)))),
                         "leq": [list(row) for row in rel]}
    return {"version": 1, "source": normalized_source, "basis": basis,
            "codes": codes, "rules": rules, "distributive": distributive,
            "witness": witness, "bottom": bottom, "top": top,
            "meet": meet, "join": join}


def close(artifact, mask):
    """One simultaneous implication round; accepts a raw join-generating mask."""
    if type(mask) is not int or not 0 <= mask < 1 << len(artifact["basis"]):
        raise ValueError("selection mask is out of range")
    result = mask
    for rule in artifact["rules"]:
        if mask & rule["premise"] == rule["premise"]:
            result |= 1 << rule["conclusion"]
    return result


def compile_map(domain, codomain, function):
    """Verify f, then derive bundle transport and all shortest exact AND tests.

    Artifacts must be compiler outputs or independently verified artifacts.
    tests[b].target is a target BIT index; threshold is a source ELEMENT index.
    """
    dm, dj, dz, dt, _ = tables(domain["source"])
    cm, cj, cz, ct, _ = tables(codomain["source"])
    n, m = len(dm), len(cm)
    if not isinstance(function, (list, tuple)) or len(function) != n:
        raise ValueError("function must supply one target index per source element")
    f = list(function)
    if any(type(y) is not int or not 0 <= y < m for y in f):
        raise ValueError("function target index out of range")
    if f[dz] != cz or f[dt] != ct:
        raise ValueError("function does not preserve both bounds")
    for x in range(n):
        for y in range(n):
            if f[dm[x][y]] != cm[f[x]][f[y]] or f[dj[x][y]] != cj[f[x]][f[y]]:
                raise ValueError("function does not preserve meet and join")
    dr, cr = domain["source"]["leq"], codomain["source"]["leq"]
    db = domain["basis"]
    values = None if domain["distributive"] else subset_joins(db, dj, dz)
    tests = []
    for b, q in enumerate(codomain["basis"]):
        h = dt
        for x in range(n):
            if cr[q][f[x]]:
                h = dm[h][x]
        if values is None:
            below = [i for i, j in enumerate(db) if dr[j][h]]
            # In a distributive source the unique irredundant decomposition
            # consists of the maximal irreducibles below the threshold.
            mask = sum(1 << i for i in below
                       if not any(i != k and dr[db[i]][db[k]] for k in below))
            minimal = [mask]
        else:
            minimal = [mask for mask, value in enumerate(values) if value == h
                       and all(values[mask ^ (1 << i)] != h for i in bits(mask))]
        minimum_cost = min(mask.bit_count() for mask in minimal)
        minimum = [mask for mask in minimal if mask.bit_count() == minimum_cost]
        tests.append({"target": b, "threshold": h,
                      "minimal": minimal, "minimum": minimum})
    return {"version": 1, "function": f,
            "columns": [codomain["codes"][f[j]] for j in db], "tests": tests}


def transport(domain, codomain, arrow, mask):
    """Translate a legal selection. Raw masks must first be closed explicitly."""
    if type(mask) is not int or mask not in domain["codes"]:
        raise ValueError("transport expects a closed source selection")
    if codomain["distributive"]:
        # A prime target mark pulls back to exactly one source mark, even when
        # the source is not distributive. The certified singleton test is unique.
        return sum(1 << test["target"] for test in arrow["tests"]
                   if mask & test["minimum"][0])
    raw = 0
    for b in bits(mask):
        raw |= arrow["columns"][b]
    return close(codomain, raw)


def evaluate(artifact, term, valuation):
    """Evaluate JSON lattice terms on closed selections.

    ['var',name], ['zero'], ['one'], ['meet',left,right], ['join',left,right].
    """
    # Explicit postorder stack avoids an interpreter recursion bound on finite terms.
    pending, values = [(term, False)], []
    while pending:
        node, ready = pending.pop()
        if not isinstance(node, list) or not node:
            raise ValueError("term must be a nonempty JSON array")
        op = node[0]
        if ready:
            right, left = values.pop(), values.pop()
            if op == "meet":
                values.append(left & right)
            elif artifact["distributive"]:
                values.append(left | right)
            else:
                values.append(close(artifact, left | right))
        elif op == "var" and len(node) == 2:
            value = valuation[node[1]]
            if type(value) is not int or value not in artifact["codes"]:
                raise ValueError("variable valuation must be a closed selection")
            values.append(value)
        elif op == "zero" and len(node) == 1:
            values.append(0)
        elif op == "one" and len(node) == 1:
            values.append((1 << len(artifact["basis"])) - 1)
        elif op in ("meet", "join") and len(node) == 3:
            pending.extend([(node, True), (node[2], False), (node[1], False)])
        else:
            raise ValueError("unknown operation or incorrect term arity")
    return values[0]
