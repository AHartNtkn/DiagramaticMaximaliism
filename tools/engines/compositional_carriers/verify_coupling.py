"""Independent finite coupling-grammar semantics and completeness checks."""
from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product

try:
    from . import verify_carriers as arithmetic
except ImportError:
    import verify_carriers as arithmetic


require = arithmetic.require


def refs(sources):
    return [{"argument": argument, "factor": factor}
            for argument, factors in enumerate(sources) for factor in range(len(factors))]


def get_factor(sources, ref):
    require(type(ref) is dict and set(ref) == {"argument", "factor"}, "invalid factor reference")
    a, f = ref["argument"], ref["factor"]
    require(type(a) is int and type(f) is int and 0 <= a < len(sources) and 0 <= f < len(sources[a]), "factor reference out of range")
    return sources[a][f]


def value_at(values, ref):
    return values[ref["argument"]][ref["factor"]]


def carrier(factor):
    return factor["carrier"]


def domain(factor):
    return carrier(factor)["domain"]


def dimension(factor):
    return carrier(factor)["dimension"]


def field_compatible(source, p):
    kind = domain(source)["kind"]
    if kind in ("chain_product", "singleton"):
        return True
    if not p:
        return kind in ("Q", "orthogonal_blocks")
    return kind == "Fp" and domain(source)["p"] == p


def to_scalar(value, p):
    if p:
        require(type(value) is int, "finite-field coupling requires integer source coordinates")
        return value % p
    return arithmetic.rational(value)


def matrix_vector(matrix, vector, p):
    answer = [sum(a*b for a, b in zip(row, vector)) for row in matrix]
    return [x % p for x in answer] if p else answer


def decode_matrix(matrix, p):
    return [[to_scalar(value, p) for value in row] for row in matrix]


def block_matrix(vector, blocks):
    rank = sum(block["size"] for block in blocks)
    matrix = [[Fraction(0) for _ in range(rank)] for _ in range(rank)]
    cursor, offset = 0, 0
    for block in blocks:
        size = block["size"]
        for i in range(size):
            for j in range(size):
                matrix[offset+i][offset+j] = arithmetic.rational(vector[cursor+i*size+j])
        cursor += size*size
        offset += size
    return matrix


def evaluate_primitive(primitive, values, sources, target):
    """Evaluate only fixed coordinate expressions; never index a state table."""
    kind = primitive["kind"]
    if kind == "constant":
        return primitive["value"]
    if kind == "projection":
        return value_at(values, primitive["input"])
    if kind == "affine":
        p = 0 if primitive["field"] == "Q" else primitive["field"]
        out = [to_scalar(x, p) for x in primitive["offset"]]
        for ref, matrix in zip(primitive["inputs"], primitive["matrices"]):
            contribution = matrix_vector(decode_matrix(matrix, p), [to_scalar(x, p) for x in value_at(values, ref)], p)
            out = [a+b for a, b in zip(out, contribution)]
        return [x % p for x in out] if p else [arithmetic.encode(x) for x in out]
    if kind == "lattice":
        flattened = [value for ref in primitive["inputs"] for value in value_at(values, ref)]
        answer = []
        for row in primitive["rows"]:
            if row["op"] == "constant":
                answer.append(row["value"])
            elif row["op"] == "coordinate":
                answer.append(flattened[row["index"]])
            else:
                function = min if row["op"] == "min" else max
                answer.append(function(flattened[i] for i in row["indices"]))
        return answer
    if kind == "permute":
        group, vector, ports = value_at(values, primitive["group"]), value_at(values, primitive["target"]), primitive["ports"]
        result = [None] * len(vector)
        for i, image in enumerate(group):
            result[ports[image]] = vector[ports[i]]
        return result
    if kind == "simplex":
        p = arithmetic.field(domain(target))
        group = value_at(values, primitive["group"])
        vector = [to_scalar(x, p) for x in value_at(values, primitive["target"])]
        vertices = [[to_scalar(x, p) for x in row] for row in primitive["vertices"]]
        d = len(vector)
        basis = [[vertices[j][i]-vertices[-1][i] for j in range(d)] for i in range(d)]
        inverse = arithmetic.invert(basis, p)
        require(inverse is not None, "dependent simplex frame")
        coefficients = matrix_vector(inverse, [a-b for a, b in zip(vector, vertices[-1])], p)
        coefficients.append(1-sum(coefficients))
        moved = [0] * (d+1)
        for i, image in enumerate(group):
            moved[image] = coefficients[i]
        out = [sum(moved[j]*vertices[j][i] for j in range(d+1)) for i in range(d)]
        return [x % p for x in out] if p else [arithmetic.encode(x) for x in out]
    if kind == "matrix_action":
        matrix = block_matrix(value_at(values, primitive["group"]), domain(get_factor(sources, primitive["group"]))["blocks"])
        change = decode_matrix(primitive["change"], 0)
        inverse = arithmetic.invert(change, 0)
        require(inverse is not None, "singular matrix-action frame")
        offset = [arithmetic.rational(x) for x in primitive["offset"]]
        vector = [arithmetic.rational(x)-b for x, b in zip(value_at(values, primitive["target"]), offset)]
        out = matrix_vector(change, matrix_vector(matrix, matrix_vector(inverse, vector, 0), 0), 0)
        return [arithmetic.encode(a+b) for a, b in zip(out, offset)]
    if kind == "projective":
        p = primitive["prime"]
        vector = value_at(values, primitive["input"])
        return arithmetic.normalize_projective(matrix_vector(primitive["matrix"], vector, p), p)
    raise ValueError("unknown coupling primitive")


def values_on(sources, args):
    return [[factor["coordinates"][args[i]] for factor in factors] for i, factors in enumerate(sources)]


def formula_holds(primitive, sizes, table, sources, target):
    for args, output in zip(product(*(range(size) for size in sizes)), table):
        if evaluate_primitive(primitive, values_on(sources, args), sources, target) != target["coordinates"][output]:
            return False
    return True


def frame_columns(points, rank):
    """Every rank-column frame permitted by one rational orthogonal block."""
    for selected in permutations(points, rank+1):
        base = selected[-1]
        yield [[a-b for a, b in zip(vector, base)] for vector in selected[:-1]]


def ambient_permutation_target(factor):
    kind = domain(factor)["kind"]
    if kind == "chain_product":
        return len(set(domain(factor)["lengths"])) <= 1
    return False


def primitive_choices(sizes, table, sources, target, policy):
    """One independently found witness for each possible primitive kind."""
    choices = {}
    target_rows = [target["coordinates"][a] for a in table]
    if all(row == target_rows[0] for row in target_rows):
        choices["constant"] = {"kind": "constant", "value": target_rows[0]}
    all_refs = refs(sources)
    for ref in all_refs:
        source = get_factor(sources, ref)
        if source is target and domain(source) == domain(target) and dimension(source) == dimension(target):
            primitive = {"kind": "projection", "input": ref}
            if formula_holds(primitive, sizes, table, sources, target):
                choices["projection"] = primitive
                break
    if choices:
        return choices
    enabled = policy["coupling"]
    target_kind = domain(target)["kind"]
    rows = list(product(*(range(size) for size in sizes)))
    if "affine" in enabled and target_kind in ("Q", "Fp"):
        p = arithmetic.field(domain(target))
        selected = [ref for ref in all_refs if field_compatible(get_factor(sources, ref), p)]
        features = [[1]+[to_scalar(x, p) for ref in selected for x in get_factor(sources, ref)["coordinates"][args[ref["argument"]]]]
                    for args in rows]
        solutions = [arithmetic.solve(features, [to_scalar(row[i], p) for row in target_rows], p)
                     for i in range(dimension(target))]
        if all(solution is not None for solution in solutions):
            offset = [solution[0] for solution in solutions]
            matrices, cursor = [], 1
            for ref in selected:
                width = dimension(get_factor(sources, ref))
                matrices.append([[arithmetic.encode(value) for value in solution[cursor:cursor+width]] for solution in solutions])
                cursor += width
            choices["affine"] = {"kind": "affine", "field": p or "Q", "inputs": selected,
                                 "matrices": matrices, "offset": [arithmetic.encode(value) for value in offset]}
    if "lattice" in enabled and target_kind == "chain_product":
        selected = [ref for ref in all_refs if domain(get_factor(sources, ref))["kind"] == "chain_product"]
        lengths = [length for ref in selected for length in domain(get_factor(sources, ref))["lengths"]]
        flattened_rows = [[value for ref in selected
                           for value in get_factor(sources, ref)["coordinates"][args[ref["argument"]]]]
                          for args in rows]
        columns = list(zip(*flattened_rows)) if lengths else []
        output_rows = []
        for i, bound in enumerate(domain(target)["lengths"]):
            expected = [row[i] for row in target_rows]
            possible = []
            if len(set(expected)) == 1:
                possible.append({"op": "constant", "value": expected[0]})
            possible.extend({"op": "coordinate", "index": j} for j, column in enumerate(columns) if lengths[j] <= bound and list(column) == expected)
            for first, second in combinations_with_replacement(range(len(columns)), 2):
                for kind, function in (("min", min), ("max", max)):
                    if function(lengths[first], lengths[second]) <= bound and [function(a, b) for a, b in zip(columns[first], columns[second])] == expected:
                        possible.append({"op": kind, "indices": [first, second]})
            if not possible:
                break
            output_rows.append(possible[0])
        if len(output_rows) == dimension(target):
            choices["lattice"] = {"kind": "lattice", "inputs": selected, "rows": output_rows}
    if len(sources) == 2:
        for group_ref in all_refs:
            group = get_factor(sources, group_ref)
            group_kind = domain(group)["kind"]
            if group_kind not in ("permutation", "orthogonal_blocks"):
                continue
            for target_ref in all_refs:
                if group_ref["argument"] == target_ref["argument"]:
                    continue
                source_target = get_factor(sources, target_ref)
                if source_target is not target or domain(source_target) != domain(target) or dimension(source_target) != dimension(target):
                    continue
                d = dimension(target)
                if group_kind == "permutation":
                    degree = domain(group)["degree"]
                    if "permute" in enabled and "permute" not in choices and degree == d and ambient_permutation_target(source_target):
                        for ports in permutations(range(degree)):
                            primitive = {"kind": "permute", "group": group_ref, "target": target_ref, "ports": list(ports)}
                            if formula_holds(primitive, sizes, table, sources, target):
                                choices["permute"] = primitive
                                break
                    if "simplex" in enabled and "simplex" not in choices and target_kind in ("Q", "Fp") and degree == d+1:
                        p = arithmetic.field(domain(target))
                        for vertices in permutations(carrier(source_target)["coordinates"], degree):
                            decoded = [[to_scalar(x, p) for x in row] for row in vertices]
                            basis = [[decoded[j][i]-decoded[-1][i] for j in range(d)] for i in range(d)]
                            if arithmetic.invert(basis, p) is None:
                                continue
                            primitive = {"kind": "simplex", "group": group_ref, "target": target_ref,
                                         "vertices": list(vertices)}
                            if formula_holds(primitive, sizes, table, sources, target):
                                choices["simplex"] = primitive
                                break
                elif "matrix_action" in enabled and "matrix_action" not in choices and target_kind == "Q":
                    blocks = domain(group)["blocks"]
                    if d != sum(block["size"] for block in blocks):
                        continue
                    points = [[arithmetic.rational(value) for value in row] for row in carrier(source_target)["coordinates"]]
                    offset = [sum(row[i] for row in points)/len(points) for i in range(d)]
                    selections = [list(frame_columns(points, block["size"])) for block in blocks]
                    for selected in product(*selections):
                        columns = [column for block in selected for column in block]
                        change = [[columns[j][i] for j in range(d)] for i in range(d)]
                        if arithmetic.invert(change, 0) is None:
                            continue
                        primitive = {"kind": "matrix_action", "group": group_ref, "target": target_ref,
                                     "blocks": [block["size"] for block in blocks],
                                     "change": [[arithmetic.encode(value) for value in row] for row in change],
                                     "offset": [arithmetic.encode(value) for value in offset]}
                        if formula_holds(primitive, sizes, table, sources, target):
                            choices["matrix_action"] = primitive
                            break
    if "projective" in enabled and target_kind == "projective":
        p = arithmetic.field(domain(target))
        for ref in all_refs:
            source = get_factor(sources, ref)
            if domain(source) != domain(target):
                continue
            source_rows = [source["coordinates"][args[ref["argument"]]] for args in rows]
            matrix = arithmetic.projective_map(source_rows, target_rows, p)
            if matrix is not None:
                choices["projective"] = {"kind": "projective", "input": ref, "matrix": matrix, "prime": p}
                break
    return choices


def primitive_kinds(sizes, table, sources, target, policy):
    return set(primitive_choices(sizes, table, sources, target, policy))


def support(kind):
    return frozenset() if kind in ("constant", "projection") else frozenset(["coupling:"+kind])


def plan_supports(sizes, table, sources, targets, policy):
    choices = [primitive_kinds(sizes, table, sources, target, policy) for target in targets]
    if any(not kinds for kinds in choices):
        return set()
    possible = {frozenset().union(*(support(kind) for kind in selected)) for selected in product(*choices)}
    return {selected for selected in possible if not any(other < selected for other in possible)}


def verify_primitive(primitive, sources, target, policy):
    kind = primitive.get("kind")
    require(kind in ("constant", "projection") or kind in policy["coupling"], "undeclared coupling primitive")
    d, target_domain = dimension(target), domain(target)
    if kind == "constant":
        require(set(primitive) == {"kind", "value"} and len(primitive["value"]) == d, "constant coupling dimensions")
    elif kind == "projection":
        require(set(primitive) == {"kind", "input"}, "projection primitive fields")
        source = get_factor(sources, primitive["input"])
        require(source is target and domain(source) == target_domain and dimension(source) == d, "projection must use the same selected output factor")
    elif kind == "affine":
        require(set(primitive) == {"kind", "field", "inputs", "matrices", "offset"}, "affine primitive fields")
        require(target_domain["kind"] in ("Q", "Fp"), "affine target domain")
        p = arithmetic.field(target_domain)
        require(primitive["field"] == (p or "Q"), "affine field mismatch")
        require(len(primitive["offset"]) == d and len(primitive["matrices"]) == len(primitive["inputs"]), "affine primitive dimensions")
        for ref, matrix in zip(primitive["inputs"], primitive["matrices"]):
            source = get_factor(sources, ref)
            require(field_compatible(source, p), "affine source field mismatch")
            require(len(matrix) == d and all(len(row) == dimension(source) for row in matrix), "affine matrix shape")
            for row in matrix:
                for value in row:
                    arithmetic.scalar(value, p)
        for value in primitive["offset"]:
            arithmetic.scalar(value, p)
    elif kind == "lattice":
        require(set(primitive) == {"kind", "inputs", "rows"} and target_domain["kind"] == "chain_product", "lattice primitive typing")
        lengths = []
        for ref in primitive["inputs"]:
            source = get_factor(sources, ref)
            require(domain(source)["kind"] == "chain_product", "lattice source domain")
            lengths.extend(domain(source)["lengths"])
        require(len(primitive["rows"]) == d, "lattice row count")
        for row, bound in zip(primitive["rows"], target_domain["lengths"]):
            if row["op"] == "constant":
                require(set(row) == {"op", "value"} and type(row["value"]) is int and 0 <= row["value"] < bound, "lattice constant bound")
            elif row["op"] == "coordinate":
                i = row["index"]
                require(set(row) == {"op", "index"} and type(i) is int and 0 <= i < len(lengths) and lengths[i] <= bound, "lattice coordinate bound")
            else:
                require(row["op"] in ("min", "max") and set(row) == {"op", "indices"} and len(row["indices"]) == 2, "lattice row formula")
                require(all(type(i) is int and 0 <= i < len(lengths) for i in row["indices"]), "lattice row index")
                function = min if row["op"] == "min" else max
                require(function(lengths[i] for i in row["indices"]) <= bound, "lattice formula ambient bound")
    elif kind in ("permute", "simplex", "matrix_action"):
        require(len(sources) == 2 and primitive["group"]["argument"] != primitive["target"]["argument"], "action argument typing")
        group, acted = get_factor(sources, primitive["group"]), get_factor(sources, primitive["target"])
        require(acted is target and domain(acted) == target_domain and dimension(acted) == d, "action target must be the same selected output factor")
        if kind == "permute":
            require(set(primitive) == {"kind", "group", "target", "ports"} and domain(group)["kind"] == "permutation", "permutation action fields")
            require(domain(group)["degree"] == d and sorted(primitive["ports"]) == list(range(d)) and ambient_permutation_target(acted), "permutation action dimension")
        elif kind == "simplex":
            require(set(primitive) == {"kind", "group", "target", "vertices"} and domain(group)["kind"] == "permutation", "simplex action fields")
            require(target_domain["kind"] in ("Q", "Fp") and domain(group)["degree"] == d+1, "simplex action dimension")
            vertices = primitive["vertices"]
            require(len(vertices) == d+1 and len({arithmetic.canonical(row) for row in vertices}) == d+1 and all(row in carrier(acted)["coordinates"] for row in vertices), "simplex vertices outside finite frame catalogue")
            p = arithmetic.field(target_domain)
            decoded = [[to_scalar(value, p) for value in row] for row in vertices]
            require(arithmetic.invert([[decoded[j][i]-decoded[-1][i] for j in range(d)] for i in range(d)], p) is not None, "simplex frame is dependent")
        else:
            require(set(primitive) == {"kind", "group", "target", "blocks", "change", "offset"} and domain(group)["kind"] == "orthogonal_blocks" and target_domain["kind"] == "Q", "matrix action fields")
            blocks = domain(group)["blocks"]
            require(primitive["blocks"] == [block["size"] for block in blocks], "matrix action block ranks")
            require(sum(block["size"] for block in blocks) == d, "matrix action rank")
            change = decode_matrix(primitive["change"], 0)
            require(len(change) == d and all(len(row) == d for row in change) and arithmetic.invert(change, 0) is not None, "matrix action change of basis")
            points = [[arithmetic.rational(value) for value in row] for row in carrier(acted)["coordinates"]]
            mean = [sum(row[i] for row in points)/len(points) for i in range(d)]
            require(primitive["offset"] == [arithmetic.encode(value) for value in mean], "matrix action offset is not the prescribed centroid")
            start = 0
            for block in blocks:
                size = block["size"]
                columns = [[change[i][j] for i in range(d)] for j in range(start, start+size)]
                require(any(columns == selected for selected in frame_columns(points, size)), "matrix action basis outside finite block-frame catalogue")
                start += size
    elif kind == "projective":
        require(set(primitive) == {"kind", "input", "matrix", "prime"}, "projective primitive fields")
        source = get_factor(sources, primitive["input"])
        require(target_domain["kind"] == "projective" and domain(source) == target_domain and primitive["prime"] == arithmetic.field(target_domain), "projective primitive typing")
        p, matrix = primitive["prime"], primitive["matrix"]
        require(len(matrix) == 3 and all(len(row) == 3 for row in matrix) and all(type(value) is int and 0 <= value < p for row in matrix for value in row), "projective matrix entries")
        require(arithmetic.invert(matrix, p) is not None, "singular projective primitive")
    else:
        raise ValueError("unknown coupling primitive")
    return True


def verify_plan(sizes, table, sources, targets, plan, policy):
    require(type(plan) is dict and set(plan) == {"components"} and len(plan["components"]) == len(targets), "cross plan factor count")
    used = frozenset()
    for primitive, target in zip(plan["components"], targets):
        verify_primitive(primitive, sources, target, policy)
        require(formula_holds(primitive, sizes, table, sources, target), "cross-sort realization law fails")
        used |= support(primitive["kind"])
    return used
