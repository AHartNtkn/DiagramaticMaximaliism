"""Independent Q59 checking code, concatenated after the standalone Q55 checker.

Only standard-library names and the preceding checker's validation/geometry
functions are used. No synthesis module or kernel is imported or executed.
"""

_X_LIMIT = 4096
_X_DEPTH = 32
_X_OPERATION_LAWS = frozenset({
    "row_bijective", "column_bijective", "idempotent", "commutative",
    "associative", "left_self_distributive", "right_self_distributive",
    "two_sided_identity",
})
_X_OPPOSITE_LAW = {
    "row_bijective": "column_bijective", "column_bijective": "row_bijective",
    "left_self_distributive": "right_self_distributive",
    "right_self_distributive": "left_self_distributive",
}


def _x_nat(value, label, positive=False):
    require(type(value) is int and value >= (1 if positive else 0), label + " is not a valid cardinality")
    return value


def _x_index(value, cardinality, label):
    require(type(value) is int and 0 <= value < cardinality, label + " is not a finite index")
    return value


def _x_term_fields(term, fields):
    keys(term, ("op",) + tuple(fields), "combinator")
    require(type(term["op"]) is str, "combinator operator must be a string")


def _x_child_operator(term, accepted):
    require(type(term) is dict and type(term.get("op")) is str and term["op"] in accepted,
            "child has an inadmissible constructor")


def _x_permutation(values, cardinality):
    sequence(values, "permutation")
    require(len(values) == cardinality, "permutation has the wrong length")
    for value in values:
        _x_index(value, cardinality, "permutation image")
    require(len(set(values)) == cardinality, "permutation repeats an image")
    return list(values)


def _x_conjugate(permutation, operand):
    """Compute p q p^-1 pointwise, without a supplied operation table."""
    positions = {image: source for source, image in enumerate(permutation)}
    return tuple(permutation[operand[positions[x]]] for x in range(len(permutation)))


def _x_category_from_functions(arrows, sizes):
    identities = {}
    indexed = {}
    for position, arrow in enumerate(arrows):
        signature = (arrow["source"], arrow["target"], tuple(arrow["values"]))
        require(signature not in indexed, "function arrows are not extensionally distinct")
        indexed[signature] = position
        if arrow["source"] == arrow["target"] and arrow["values"] == list(range(sizes[arrow["source"]])):
            identities[arrow["source"]] = position
    require(set(identities) == set(range(len(sizes))), "closed functions omit a vertex identity")
    composition = []
    for first in arrows:
        row = []
        for second in arrows:
            if first["target"] != second["source"]:
                row.append(None)
                continue
            image = tuple(second["values"][x] for x in first["values"])
            signature = (first["source"], second["target"], image)
            require(signature in indexed, "function family is not closed under composition")
            row.append(indexed[signature])
        composition.append(row)
    return {"type": "category", "vertices": len(sizes),
            "source": [arrow["source"] for arrow in arrows],
            "target": [arrow["target"] for arrow in arrows],
            "units": [identities[v] for v in range(len(sizes))],
            "table": composition, "arrows": arrows, "sizes": list(sizes)}


def x_decode(term, _depth=0):
    """Decode the exact finite syntax independently of the synthesis kernel."""
    require(_depth <= _X_DEPTH, "combinator depth exceeds the declared limit")
    require(type(term) is dict and type(term.get("op")) is str, "combinator must be an operator record")
    operator = term["op"]

    def read(child):
        return x_decode(child, _depth + 1)

    if operator == "matching":
        _x_term_fields(term, ("digits",))
        digits = sequence(term["digits"], "matching digits")
        available = list(range(len(digits)))
        output = []
        for digit in digits:
            position = _x_index(digit, len(available), "matching deletion digit")
            output.append(available[position])
            del available[position]
        return {"type": "map", "domain": len(digits), "codomain": len(digits), "values": output}

    if operator == "fix":
        _x_term_fields(term, ("point", "child"))
        _x_child_operator(term["child"], {"matching"})
        smaller = read(term["child"])
        size = smaller["domain"] + 1
        point = _x_index(term["point"], size, "fixed-point insertion")
        output = []
        for source in range(size):
            if source == point:
                output.append(point)
            else:
                smaller_source = source if source < point else source - 1
                smaller_target = smaller["values"][smaller_source]
                output.append(smaller_target if smaller_target < point else smaller_target + 1)
        return {"type": "map", "domain": size, "codomain": size, "values": output}

    if operator == "family":
        _x_term_fields(term, ("children",))
        terms = sequence(term["children"], "matching family")
        require(bool(terms), "matching family is empty")
        decoded = [read(child) for child in terms]
        require(all(value["type"] == "map" for value in decoded), "family members must be maps")
        size = decoded[0]["domain"]
        require(size > 0 and all(value["domain"] == size and value["codomain"] == size for value in decoded),
                "matching family has inconsistent degrees")
        operators = [child["op"] for child in terms]
        if operators != ["matching"] * len(terms):
            require(operators == ["fix"] * size and len(terms) == size,
                    "family must use free matchings or a full diagonal family")
            exact([child["point"] for child in terms], list(range(size)), "diagonal family fixed points")
        return {"type": "operation", "inputs": [len(terms), size], "output": size,
                "table": [list(value["values"]) for value in decoded]}

    if operator == "transpose":
        _x_term_fields(term, ("child",))
        value = read(term["child"])
        require(value["type"] == "operation", "transpose requires an operation")
        first, second = value["inputs"]
        return {"type": "operation", "inputs": [second, first], "output": value["output"],
                "table": [list(column) for column in zip(*value["table"])]}

    if operator == "overlay":
        _x_term_fields(term, ("children",))
        projections = sequence(term["children"], "overlay projections")
        require(len(projections) == 2, "overlay requires exactly two projections")
        values = [read(projection) for projection in projections]
        require(all(value["type"] == "operation" for value in values), "overlay projections must denote operations")
        keys_to_compare = ("type", "inputs", "output", "table")
        first = {key: values[0][key] for key in keys_to_compare}
        second = {key: values[1][key] for key in keys_to_compare}
        exact(first, second, "overlay projection denotations")
        return first

    if operator == "saturate":
        _x_term_fields(term, ("children",))
        terms = sequence(term["children"], "conjugation seeds")
        require(bool(terms), "conjugation saturation has no seeds")
        for child in terms:
            _x_child_operator(child, {"matching"})
        maps = [read(child) for child in terms]
        degree = maps[0]["domain"]
        require(degree > 0 and all(value["domain"] == degree for value in maps), "seed matching degrees disagree")
        seeds = {tuple(value["values"]) for value in maps}
        require(len(seeds) == len(maps), "conjugation seeds repeat a matching")
        require(len(seeds) <= _X_LIMIT, "conjugation seed count exceeds the closure limit")
        actions = set(seeds)
        for permutation in seeds:
            actions.add(tuple(permutation.index(i) for i in range(degree)))
        closed = set(seeds)
        while True:
            additions = {_x_conjugate(action, value) for action in actions for value in closed} - closed
            if not additions:
                break
            require(len(closed) + len(additions) <= _X_LIMIT, "conjugation closure exceeds the limit")
            closed.update(additions)
        return {"type": "permutation_set", "degree": degree,
                "permutations": [list(value) for value in sorted(closed)]}

    if operator == "conjugate":
        _x_term_fields(term, ("child", "order"))
        _x_child_operator(term["child"], {"saturate"})
        domain = read(term["child"])
        order = _x_permutation(term["order"], len(domain["permutations"]))
        maps = [domain["permutations"][i] for i in order]
        positions = {tuple(value): i for i, value in enumerate(maps)}
        rows = []
        for first in maps:
            row = []
            for second in maps:
                image = _x_conjugate(first, second)
                require(image in positions, "saturated domain is not stable under its own conjugations")
                row.append(positions[image])
            rows.append(row)
        size = len(maps)
        return {"type": "operation", "inputs": [size, size], "output": size, "table": rows,
                "permutations": maps, "degree": domain["degree"]}

    if operator == "quiver":
        _x_term_fields(term, ("vertices", "source", "target"))
        count = _x_nat(term["vertices"], "quiver vertex count", True)
        sources = sequence(term["source"], "quiver sources")
        targets = sequence(term["target"], "quiver targets")
        require(bool(sources) and len(sources) == len(targets), "quiver endpoint arrays disagree")
        for endpoint in sources + targets:
            _x_index(endpoint, count, "quiver endpoint")
        return {"type": "quiver", "vertices": count, "source": list(sources), "target": list(targets)}

    if operator == "pullback":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"quiver"})
        quiver = read(term["child"])
        pairs = []
        for first, target in enumerate(quiver["target"]):
            for second, source in enumerate(quiver["source"]):
                if target == source:
                    pairs.append([first, second])
        return {**quiver, "type": "domain", "pairs": pairs, "units": None, "erase": False}

    if operator == "mark_units":
        _x_term_fields(term, ("child", "arrows"))
        _x_child_operator(term["child"], {"pullback"})
        domain = read(term["child"])
        selected = sequence(term["arrows"], "unit marks")
        require(len(selected) == domain["vertices"], "unit marks do not enumerate the vertices")
        for vertex, arrow in enumerate(selected):
            _x_index(arrow, len(domain["source"]), "unit arrow")
            require(domain["source"][arrow] == vertex and domain["target"][arrow] == vertex,
                    "unit mark does not designate a loop at its vertex")
        return {**domain, "units": list(selected)}

    if operator == "erase_units":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"mark_units"})
        return {**read(term["child"]), "erase": True}

    if operator == "choose":
        _x_term_fields(term, ("child", "digits"))
        _x_child_operator(term["child"], {"pullback", "mark_units", "erase_units"})
        domain = read(term["child"])
        digits = sequence(term["digits"], "dependent choice digits")
        source, target, units = domain["source"], domain["target"], domain["units"]
        size = len(source)
        homsets = {}
        for arrow, pair in enumerate(zip(source, target)):
            homsets.setdefault(pair, []).append(arrow)
        rows = [[None] * size for _ in range(size)]
        used = 0
        for first, second in domain["pairs"]:
            if domain["erase"] and first == units[source[first]]:
                output = second
            elif domain["erase"] and second == units[target[second]]:
                output = first
            else:
                require(used < len(digits), "dependent choices omit a composable pair")
                candidates = homsets.get((source[first], target[second]), [])
                output = candidates[_x_index(digits[used], len(candidates), "dependent output selector")]
                used += 1
            rows[first][second] = output
        require(used == len(digits), "dependent choices store a noncomposable or erased argument pair")
        return {"type": "category", "vertices": domain["vertices"], "source": source,
                "target": target, "units": units, "table": rows}

    if operator == "functions":
        _x_term_fields(term, ("sizes", "generators"))
        sizes = sequence(term["sizes"], "function-domain cardinalities")
        require(bool(sizes), "function domain list is empty")
        for size in sizes:
            _x_nat(size, "function-domain cardinality", True)
        generators = sequence(term["generators"], "function generators")
        signatures = set()
        copied = []
        for arrow in generators:
            keys(arrow, ("source", "target", "values"), "function generator")
            source = _x_index(arrow["source"], len(sizes), "function source")
            target = _x_index(arrow["target"], len(sizes), "function target")
            values = sequence(arrow["values"], "function images")
            require(len(values) == sizes[source], "function image list has the wrong domain cardinality")
            for image in values:
                _x_index(image, sizes[target], "function image")
            signature = source, target, tuple(values)
            require(signature not in signatures, "function generators repeat an extensional map")
            signatures.add(signature)
            copied.append({"source": source, "target": target, "values": list(values)})
        return {"type": "generators", "sizes": list(sizes), "arrows": copied}

    if operator == "closure":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"functions"})
        generators = read(term["child"])
        sizes = generators["sizes"]
        arrows = {(arrow["source"], arrow["target"], tuple(arrow["values"])) for arrow in generators["arrows"]}
        arrows.update((vertex, vertex, tuple(range(size))) for vertex, size in enumerate(sizes))
        require(len(arrows) <= _X_LIMIT, "function seed count exceeds the closure limit")
        while True:
            by_source = {}
            for arrow in arrows:
                by_source.setdefault(arrow[0], []).append(arrow)
            additions = set()
            for source, middle, first in arrows:
                for _, target, second in by_source.get(middle, ()):
                    result = source, target, tuple(second[image] for image in first)
                    if result not in arrows:
                        additions.add(result)
            if not additions:
                break
            require(len(arrows) + len(additions) <= _X_LIMIT, "function closure exceeds the limit")
            arrows.update(additions)
        ordered = [{"source": source, "target": target, "values": list(values)}
                   for source, target, values in sorted(arrows)]
        return _x_category_from_functions(ordered, sizes)

    if operator == "reindex":
        _x_term_fields(term, ("child", "order"))
        _x_child_operator(term["child"], {"closure"})
        category = read(term["child"])
        order = _x_permutation(term["order"], len(category["arrows"]))
        arrows = [category["arrows"][i] for i in order]
        return _x_category_from_functions(arrows, category["sizes"])

    raise CheckError("unknown combinator operator: " + operator)


def _x_facts(value):
    """Evaluate registered laws from a freshly decoded finite interpretation."""
    if value["type"] == "operation":
        rows, columns = value["inputs"]
        output = value["output"]
        table = value["table"]
        images = set(range(output))
        facts = {
            "row_bijective": columns == output and all(set(row) == images for row in table),
            "column_bijective": rows == output and all({table[a][b] for a in range(rows)} == images for b in range(columns)),
        }
        if rows != columns or columns != output:
            return facts
        diagonal = all(table[a][a] == a for a in range(output))
        symmetry = all(table[a][b] == table[b][a] for a in range(output) for b in range(output))
        associative = left_distributive = right_distributive = True
        for a, b, c in itertools.product(range(output), repeat=3):
            if table[table[a][b]][c] != table[a][table[b][c]]:
                associative = False
            if table[a][table[b][c]] != table[table[a][b]][table[a][c]]:
                left_distributive = False
            if table[table[a][b]][c] != table[table[a][c]][table[b][c]]:
                right_distributive = False
        units = any(all(table[unit][a] == a and table[a][unit] == a for a in range(output))
                    for unit in range(output))
        facts.update({"idempotent": diagonal, "commutative": symmetry,
                      "associative": associative, "left_self_distributive": left_distributive,
                      "right_self_distributive": right_distributive, "two_sided_identity": units})
        return facts
    require(value["type"] == "category", "law evaluation requires a bound operation or category")
    source, target, table = value["source"], value["target"], value["table"]
    count = len(source)
    composable = endpoints = associativity = True
    for first in range(count):
        for second in range(count):
            result = table[first][second]
            if (result is not None) != (target[first] == source[second]):
                composable = False
            if result is not None and (source[result] != source[first] or target[result] != target[second]):
                endpoints = False
            if target[first] == source[second]:
                for third in range(count):
                    if target[second] == source[third]:
                        left = table[result][third]
                        right = table[first][table[second][third]]
                        if left != right:
                            associativity = False
    facts = {"composable_domain": composable, "endpoint_output": endpoints, "associative": associativity}
    if value["units"] is not None:
        facts["identities"] = all(table[value["units"][source[a]]][a] == a and
                                  table[a][value["units"][target[a]]] == a for a in range(count))
    return facts


def x_profile(term):
    """Derive universal A/E classes from syntax, never from input truth."""
    value = x_decode(term)
    operator = term["op"]
    if value["type"] == "operation":
        if operator == "overlay":
            projections = [x_profile(child) for child in term["children"]]
            schema = "overlay:" + json.dumps([projection["schema"] for projection in projections], separators=(",", ":"))
            absorbed = set().union(*(set(projection["A"]) for projection in projections))
        elif operator == "transpose":
            child = x_profile(term["child"])
            schema = "opposite:" + child["schema"]
            absorbed = {_X_OPPOSITE_LAW.get(law, law) for law in child["A"]}
        elif operator == "conjugate":
            schema = "conjugation"
            absorbed = {"row_bijective", "idempotent", "left_self_distributive"}
        else:
            require(operator == "family", "operation has no universal-rule schema")
            pointed = term["children"][0]["op"] == "fix"
            schema = "pointed_matching_family" if pointed else "matching_family"
            absorbed = {"row_bijective"}
            if pointed:
                absorbed.add("idempotent")
        applicable = (_X_OPERATION_LAWS if value["inputs"] == [value["output"], value["output"]]
                      else {"row_bijective", "column_bijective"})
    else:
        require(value["type"] == "category", "only operation and category terms have bound law profiles")
        applicable = {"composable_domain", "endpoint_output", "associative"}
        if value["units"] is not None:
            applicable.add("identities")
        absorbed = {"composable_domain", "endpoint_output"}
        if operator in {"closure", "reindex"}:
            schema = "finite_function_closure"
            absorbed.update({"associative", "identities"})
        else:
            require(operator == "choose", "category has no universal-rule schema")
            erased = term["child"]["op"] == "erase_units"
            if erased:
                schema = "unit_endpoint_choices"
                absorbed.add("identities")
            else:
                schema = "endpoint_choices" + ("_unmarked" if value["units"] is None else "")
    return {"schema": schema, "A": sorted(set(applicable) & absorbed),
            "L": [], "E": sorted(set(applicable) - absorbed)}


def x_check_ledger(term, ledger, homogeneous=True):
    """Check every universal claim and every explicit E-law countercode."""
    require(type(homogeneous) is bool, "homogeneity flag must be Boolean")
    keys(ledger, ("schema", "parameter_scope", "entries", "L", "qualifies"), "compositional law ledger")
    value = x_decode(term)
    profile = x_profile(term)
    facts = _x_facts(value)
    if value["type"] == "operation":
        if homogeneous:
            require(value["inputs"] == [value["output"], value["output"]], "homogeneous ledger has incompatible cardinalities")
            applicable = set(_X_OPERATION_LAWS)
        else:
            applicable = {"row_bijective", "column_bijective"}
    else:
        applicable = set(facts)
    exact(ledger["schema"], profile["schema"], "law-profile schema")
    exact(ledger["parameter_scope"], "all finite sizes admitted by this parametric type", "law-profile parameter scope")
    exact(ledger["L"], [], "local-rewrite classes")
    entries = sequence(ledger["entries"], "compositional law entries")
    require(all(type(entry) is dict and type(entry.get("law")) is str for entry in entries), "malformed law entry")
    exact([entry["law"] for entry in entries], sorted(applicable), "complete ordered applicable law catalogue")
    for entry in entries:
        law = entry["law"]
        absorbed = law in profile["A"]
        required = ("law", "status", "holds", "rule") + (() if absorbed else ("countercode",))
        keys(entry, required, "compositional law entry")
        require(type(entry["holds"]) is bool, "law truth must be Boolean")
        exact(entry["holds"], facts[law], "decoded truth for " + law)
        exact(entry["status"], "A" if absorbed else "E", "enforcement class for " + law)
        exact(entry["rule"], profile["schema"] if absorbed else "finite_countercode", "proof rule for " + law)
        if absorbed:
            require(facts[law], "universal law is contradicted by its decoded term")
        else:
            witness = x_decode(entry["countercode"])
            witness_profile = x_profile(entry["countercode"])
            require(witness["type"] == value["type"], "countercode changes the semantic type")
            exact(witness_profile["schema"], profile["schema"], "countercode parametric schema")
            require(law in witness_profile["E"], "countercode does not expose the declared external law")
            witness_facts = _x_facts(witness)
            require(law in witness_facts and witness_facts[law] is False,
                    "countercode does not refute its declared external law")
    require(type(ledger["qualifies"]) is bool, "qualification must be Boolean")
    exact(ledger["qualifies"], any(law in profile["A"] for law in applicable), "compositional qualification")


def _x_operators(term):
    result = {term["op"]}
    if "child" in term:
        result.update(_x_operators(term["child"]))
    for child in term.get("children", ()):
        result.update(_x_operators(child))
    return result


def _x_geometry(term):
    """Independently realize the declared finite layout from decoded syntax."""
    geometry = {"nodes": [], "cells": [], "edges": [], "regions": [], "panes": []}

    def point(address, x, y):
        return {"key": list(address), "x": x, "y": y}

    def pane(address, nodes=(), cells=()):
        geometry["panes"].append({"key": list(address), "nodes": [node["key"] for node in nodes],
                                  "cells": [cell["key"] for cell in cells]})
        geometry["nodes"].extend(nodes)
        geometry["cells"].extend(cells)

    def edge(source, target):
        geometry["edges"].append({"a": list(source), "b": list(target), "directed": True})

    if term["op"] == "transpose":
        return _x_geometry(term["child"])
    if term["op"] == "overlay":
        offset = 0
        for projection, child in enumerate(term["children"]):
            part = _x_geometry(child)

            def address(key):
                return ["projection", projection] + list(key)

            for field in ("nodes", "cells"):
                for mark in part[field]:
                    geometry[field].append({**mark, "key": address(mark["key"]), "y": mark["y"] + offset})
            for link in part["edges"]:
                edge(address(link["a"]), address(link["b"]))
            for panel in part["panes"]:
                geometry["panes"].append({"key": address(panel["key"]),
                                          "nodes": [address(key) for key in panel["nodes"]],
                                          "cells": [address(key) for key in panel["cells"]]})
            offset += max((mark["y"] for field in ("nodes", "cells") for mark in part[field]), default=0) + 100
        return geometry

    value = x_decode(term)
    if value["type"] == "operation":
        require(term["op"] in {"family", "conjugate"}, "operation layout has no declared matching expansion")
        maps = value["permutations"] if term["op"] == "conjugate" else value["table"]
        for row_index, mapping in enumerate(maps):
            nodes = []
            for stage in range(2):
                for element in range(len(mapping)):
                    nodes.append(point(("match", row_index, stage, element),
                                       70 + 220 * row_index + 100 * stage, 65 + 35 * element))
            pane(("match", row_index), nodes=nodes)
            for source, target in enumerate(mapping):
                edge(("match", row_index, 0, source), ("match", row_index, 1, target))
        return geometry

    require(value["type"] == "category", "layout requires a bound semantic type")
    vertices, arrow_count = value["vertices"], len(value["source"])
    quiver_nodes = [point(("vertex", vertex), 100 + 200 * vertex, 60) for vertex in range(vertices)]
    quiver_nodes.extend(point(("arrow", arrow), 80 + 85 * arrow, 190) for arrow in range(arrow_count))
    pane(("quiver",), nodes=quiver_nodes)
    for arrow in range(arrow_count):
        edge(("vertex", value["source"][arrow]), ("arrow", arrow))
        edge(("arrow", arrow), ("vertex", value["target"][arrow]))
    if value["units"] is not None:
        cells = []
        for vertex, unit in enumerate(value["units"]):
            cells.append({**point(("unit", vertex), 100 + 200 * vertex, 270), "value": unit})
        pane(("units",), cells=cells)
    if term["op"] in {"closure", "reindex"}:
        for arrow, mapping in enumerate(value["arrows"]):
            nodes = []
            for stage, vertex in enumerate((mapping["source"], mapping["target"])):
                for element in range(value["sizes"][vertex]):
                    nodes.append(point(("function", arrow, stage, element),
                                       60 + 190 * arrow + 80 * stage, 350 + 30 * element))
            pane(("function", arrow), nodes=nodes)
            for source, target in enumerate(mapping["values"]):
                edge(("function", arrow, 0, source), ("function", arrow, 1, target))
    else:
        erased = term["child"]["op"] == "erase_units"
        applications = []
        for first, row in enumerate(value["table"]):
            for second, result in enumerate(row):
                if result is None:
                    continue
                reserved = erased and (first == value["units"][value["source"][first]] or
                                       second == value["units"][value["target"][second]])
                if not reserved:
                    applications.append(point(("application", first, second), 70 + 85 * second, 360 + 65 * first))
                    edge(("application", first, second), ("arrow", result))
        if applications:
            pane(("applications",), nodes=applications)
    return geometry


def _x_read_geometry(term, geometry):
    """Read values from displayed ports, without using term parameter values."""
    if term["op"] == "transpose":
        child = _x_read_geometry(term["child"], geometry)
        require(child["type"] == "operation", "display transpose requires an operation")
        return {"type": "operation", "table": [list(column) for column in zip(*child["table"])],
                "cost": child["cost"]}
    if term["op"] == "overlay":
        readings = []
        for projection, child in enumerate(term["children"]):
            prefix = ["projection", projection]
            part = {"nodes": [], "cells": [], "edges": [], "regions": [], "panes": []}
            for field in ("nodes", "cells"):
                part[field] = [{**mark, "key": mark["key"][2:]} for mark in geometry[field]
                               if mark["key"][:2] == prefix]
            part["edges"] = [{**edge, "a": edge["a"][2:], "b": edge["b"][2:]}
                             for edge in geometry["edges"] if edge["a"][:2] == prefix]
            readings.append(_x_read_geometry(child, part))
        exact(readings[0]["table"], readings[1]["table"], "displayed overlay projection values")
        return {"type": "operation", "table": readings[0]["table"],
                "cost": min(reading["cost"] for reading in readings)}

    addresses = {tuple(mark["key"]) for mark in geometry["nodes"]}
    values = {tuple(mark["key"]): mark["value"] for mark in geometry["cells"]}
    outgoing, incoming = {}, {}
    for edge in geometry["edges"]:
        source, target = tuple(edge["a"]), tuple(edge["b"])
        outgoing.setdefault(source, []).append(target)
        incoming.setdefault(target, []).append(source)

    def one_target(source, prefix):
        targets = [target for target in outgoing.get(source, ()) if target[:len(prefix)] == prefix]
        require(len(targets) == 1, "displayed map port has no unique target")
        return targets[0][-1]

    if term["op"] in {"family", "conjugate"}:
        row_ids = sorted({key[1] for key in addresses if key[0] == "match"})
        maps = []
        degree = None
        for row in row_ids:
            domain = sorted(key[3] for key in addresses if key[:3] == ("match", row, 0))
            exact(domain, list(range(len(domain))), "displayed matching source indices")
            degree = len(domain) if degree is None else degree
            require(len(domain) == degree, "displayed matching degrees disagree")
            images = [one_target(("match", row, 0, element), ("match", row, 1)) for element in domain]
            _x_permutation(images, degree)
            maps.append(images)
        require(bool(maps), "displayed matching family is empty")
        if term["op"] == "family":
            return {"type": "operation", "table": maps, "cost": 2}
        lookup = {tuple(mapping): position for position, mapping in enumerate(maps)}
        require(len(lookup) == len(maps), "displayed conjugation maps are not extensionally distinct")
        table = []
        for permutation in maps:
            row = []
            for operand in maps:
                conjugated = _x_conjugate(permutation, operand)
                require(conjugated in lookup, "displayed conjugate has no matching identity")
                row.append(lookup[conjugated])
            table.append(row)
        return {"type": "operation", "table": table, "cost": 2 * degree * (len(maps) + 2)}

    arrow_ids = sorted(key[1] for key in addresses if len(key) == 2 and key[0] == "arrow")
    vertex_ids = sorted(key[1] for key in addresses if len(key) == 2 and key[0] == "vertex")
    exact(arrow_ids, list(range(len(arrow_ids))), "displayed arrow indices")
    exact(vertex_ids, list(range(len(vertex_ids))), "displayed vertex indices")
    source, target = [], []
    for arrow in arrow_ids:
        starts = [key[1] for key in incoming.get(("arrow", arrow), ()) if len(key) == 2 and key[0] == "vertex"]
        finishes = [key[1] for key in outgoing.get(("arrow", arrow), ()) if len(key) == 2 and key[0] == "vertex"]
        require(len(starts) == len(finishes) == 1, "displayed arrow has ambiguous endpoints")
        source.append(starts[0])
        target.append(finishes[0])
    units = [values[("unit", vertex)] for vertex in vertex_ids] if values else None
    table = [[None] * len(arrow_ids) for _ in arrow_ids]
    if term["op"] in {"closure", "reindex"}:
        maps = []
        for arrow in arrow_ids:
            domain = sorted(key[3] for key in addresses if key[:3] == ("function", arrow, 0))
            exact(domain, list(range(len(domain))), "displayed function domain indices")
            maps.append([one_target(("function", arrow, 0, point), ("function", arrow, 1)) for point in domain])
        lookup = {(source[a], target[a], tuple(mapping)): a for a, mapping in enumerate(maps)}
        require(len(lookup) == len(maps), "displayed typed function maps are not injective on arrows")
        for first in arrow_ids:
            for second in arrow_ids:
                if target[first] == source[second]:
                    composed = tuple(maps[second][point] for point in maps[first])
                    key = source[first], target[second], composed
                    require(key in lookup, "displayed composite function has no identified output arrow")
                    table[first][second] = lookup[key]
    else:
        erased = term["child"]["op"] == "erase_units"
        for first in arrow_ids:
            for second in arrow_ids:
                if target[first] != source[second]:
                    continue
                if erased and first == units[source[first]]:
                    table[first][second] = second
                elif erased and second == units[target[second]]:
                    table[first][second] = first
                else:
                    table[first][second] = one_target(("application", first, second), ("arrow",))
    return {"type": "category", "vertices": len(vertex_ids), "source": source, "target": target,
            "units": units, "table": table,
            "cost": len(geometry["nodes"]) + len(geometry["cells"]) + len(geometry["edges"])}


def x_check_bound(normalized, scene):
    """Check typed role faithfulness, exact geometry, and primitive readings."""
    keys(scene, ("id", "term", "binding", "focus", "geometry", "ledger"), "composed scene")
    _x_nat(scene["id"], "scene identifier")
    value = x_decode(scene["term"])
    binding = scene["binding"]
    require(type(binding) is dict and type(binding.get("mode")) is str, "malformed binding")
    operations, sizes = normalized["operations"], normalized["sizes"]

    def operation(index):
        return operations[_x_index(index, len(operations), "bound operation symbol")]

    def compare_unary(symbol, input_sort, output_sort, values, label):
        bound = operation(symbol)
        exact(bound["inputs"], [input_sort], label + " input sort")
        exact(bound["output"], output_sort, label + " output sort")
        exact(bound["table"], [{"args": [i], "value": result} for i, result in enumerate(values)], label + " full interpretation")

    homogeneous = True
    if binding["mode"] == "operation":
        keys(binding, ("mode", "symbol"), "operation binding")
        require(value["type"] == "operation", "bound binary symbol requires an operation term")
        bound = operation(binding["symbol"])
        require(len(bound["inputs"]) == 2, "operation binding must be binary")
        exact(value["inputs"], [sizes[sort] for sort in bound["inputs"]], "bound operation input cardinalities")
        exact(value["output"], sizes[bound["output"]], "bound operation output cardinality")
        expected_rows = [{"args": [first, second], "value": result}
                         for first, row in enumerate(value["table"]) for second, result in enumerate(row)]
        exact(bound["table"], expected_rows, "bound operation interpretation")
        homogeneous = bound["inputs"] == [bound["output"], bound["output"]]
        require(homogeneous or not (_x_operators(scene["term"]) & {"fix", "conjugate"}),
                "fixed-point/conjugation roles identify different raw sorts")
        focus = {"sorts": sorted(set(bound["inputs"] + [bound["output"]])),
                 "operations": [binding["symbol"]], "relations": []}
    elif binding["mode"] == "category":
        keys(binding, ("mode", "objects", "arrows", "source", "target", "composition", "identity"), "endpoint binding")
        require(value["type"] == "category", "endpoint binding requires a category-shaped term")
        vertices = _x_index(binding["objects"], len(sizes), "bound vertex sort")
        arrows = _x_index(binding["arrows"], len(sizes), "bound arrow sort")
        role_symbols = [binding[key] for key in ("source", "target", "composition")]
        if binding["identity"] is not None:
            role_symbols.append(binding["identity"])
        for symbol in role_symbols:
            operation(symbol)
        require(len(set(role_symbols)) == len(role_symbols), "distinct typed operation roles alias one symbol")
        exact(value["vertices"], sizes[vertices], "bound vertex cardinality")
        exact(len(value["source"]), sizes[arrows], "bound arrow cardinality")
        compare_unary(binding["source"], arrows, vertices, value["source"], "source role")
        compare_unary(binding["target"], arrows, vertices, value["target"], "target role")
        composition = operation(binding["composition"])
        exact(composition["inputs"], [arrows, arrows], "composition input sorts")
        exact(composition["output"], arrows, "composition output sort")
        expected_rows = [{"args": [first, second], "value": result}
                         for first, row in enumerate(value["table"])
                         for second, result in enumerate(row) if result is not None]
        exact(composition["table"], expected_rows, "partial-composition interpretation")
        if binding["identity"] is not None:
            require(value["units"] is not None, "bound unit operation has no selected geometric units")
            compare_unary(binding["identity"], vertices, arrows, value["units"], "identity role")
        focus = {"sorts": sorted({vertices, arrows}), "operations": sorted(role_symbols), "relations": []}
    else:
        raise CheckError("unknown binding mode")
    exact(scene["focus"], focus, "composed scene focus")
    x_check_ledger(scene["term"], scene["ledger"], homogeneous)
    exact(scene["geometry"], _x_geometry(scene["term"]), "compositional geometric realization")
    _, _, _, statistics = _geometry(scene["geometry"])
    statistics["forced_crossings"] = 0
    reading = _x_read_geometry(scene["term"], scene["geometry"])
    exact(reading["table"], value["table"], "geometry-derived operation/composition")
    reader = {"focus": focus, "operations": {}, "relations": {}, "distances": {}}
    if binding["mode"] == "operation":
        reader["operations"][binding["symbol"]] = lambda args, rows=reading["table"], cost=reading["cost"]: (rows[args[0]][args[1]], cost)
    else:
        for field in ("source", "target", "units", "vertices"):
            exact(reading[field], value[field], "geometry-derived " + field)
        reader["operations"][binding["source"]] = lambda args, values=reading["source"]: (values[args[0]], 2)
        reader["operations"][binding["target"]] = lambda args, values=reading["target"]: (values[args[0]], 2)
        reader["operations"][binding["composition"]] = lambda args, rows=reading["table"], cost=reading["cost"]: (rows[args[0]][args[1]], cost)
        if binding["identity"] is not None:
            reader["operations"][binding["identity"]] = lambda args, units=reading["units"]: (units[args[0]], 1)
    return reader, statistics


def _x_key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _x_encode_matching(images):
    _x_permutation(images, len(images))
    remaining = list(range(len(images)))
    digits = []
    for image in images:
        position = remaining.index(image)
        digits.append(position)
        del remaining[position]
    return {"op": "matching", "digits": digits}


def _x_encode_family(table, pointed=False):
    require(bool(table) and bool(table[0]), "operation family has an empty degree")
    degree = len(table[0])
    require(all(len(row) == degree for row in table), "operation rows have unequal lengths")
    if pointed:
        require(len(table) == degree, "diagonal insertion requires a square operation")
    children = []
    for row_index, row in enumerate(table):
        _x_permutation(row, degree)
        if pointed:
            require(row[row_index] == row_index, "operation does not fix its diagonal address")
            smaller = []
            for source, target in enumerate(row):
                if source != row_index:
                    smaller.append(target if target < row_index else target - 1)
            children.append({"op": "fix", "point": row_index, "child": _x_encode_matching(smaller)})
        else:
            children.append(_x_encode_matching(list(row)))
    return {"op": "family", "children": children}


def _x_encode_conjugation(table):
    degree = len(table)
    require(degree > 0 and all(len(row) == degree for row in table), "conjugation binding requires square translations")
    for row in table:
        _x_permutation(row, degree)
    require(len({tuple(row) for row in table}) == degree, "translation-to-matching map is not injective")
    saturation = {"op": "saturate", "children": [_x_encode_matching(list(row)) for row in table]}
    native = x_decode(saturation)["permutations"]
    require(len(native) == degree, "conjugation orbit has additional maps")
    lookup = {tuple(mapping): position for position, mapping in enumerate(native)}
    order = [lookup[tuple(row)] for row in table]
    term = {"op": "conjugate", "child": saturation, "order": order}
    exact(x_decode(term)["table"], table, "translation conjugation interpretation")
    return term


def _x_operation_terms(table, disabled):
    """Enumerate the declared grammar productions from finite row data."""
    leaves = []
    for transpose in (False, True):
        if transpose and "transpose" in disabled:
            continue
        rows = [list(column) for column in zip(*table)] if transpose else table
        generated = []
        if not ({"matching", "family"} & disabled):
            try:
                generated.append(_x_encode_family(rows))
            except CheckError:
                pass
            if "fix" not in disabled:
                try:
                    generated.append(_x_encode_family(rows, True))
                except CheckError:
                    pass
        if not ({"matching", "saturate", "conjugate"} & disabled):
            try:
                generated.append(_x_encode_conjugation(rows))
            except CheckError:
                pass
        for term in generated:
            leaves.append({"op": "transpose", "child": term} if transpose else term)
    leaves.sort(key=_x_key)
    result = list(leaves)
    if "overlay" not in disabled:
        for left_index, left in enumerate(leaves):
            left_laws = set(x_profile(left)["A"])
            for right in leaves[left_index + 1:]:
                right_laws = set(x_profile(right)["A"])
                if not left_laws <= right_laws and not right_laws <= left_laws:
                    term = {"op": "overlay", "children": [left, right]}
                    x_decode(term)
                    result.append(term)
    return sorted(result, key=_x_key)


def _x_encode_choices(source, target, table, units=None, erase=False, vertices=None):
    require(bool(source) and len(source) == len(target), "choice encoding has inconsistent arrow sets")
    vertex_count = max(source + target) + 1 if vertices is None else _x_nat(vertices, "choice vertex count", True)
    domain = {"op": "pullback", "child": {"op": "quiver", "vertices": vertex_count,
                                            "source": list(source), "target": list(target)}}
    if units is not None:
        domain = {"op": "mark_units", "child": domain, "arrows": list(units)}
    if erase:
        require(units is not None, "unit erasure lacks unit marks")
        domain = {"op": "erase_units", "child": domain}
    selections = []
    for first in range(len(source)):
        for second in range(len(source)):
            output = table[first][second]
            if target[first] != source[second]:
                require(output is None, "input stores a noncomposable product")
                continue
            if erase and (first == units[source[first]] or second == units[target[second]]):
                forced = second if first == units[source[first]] else first
                require(output == forced, "input violates syntactic unit insertion")
                continue
            choices = [arrow for arrow in range(len(source))
                       if source[arrow] == source[first] and target[arrow] == target[second]]
            require(output is not None and output in choices, "input product lacks the dependent endpoint type")
            selections.append(choices.index(output))
    term = {"op": "choose", "child": domain, "digits": selections}
    x_decode(term)
    return term


def _x_encode_regular(source, target, table, vertices=None):
    vertex_count = max(source + target) + 1 if vertices is None else _x_nat(vertices, "regular vertex count", True)
    incoming = [[arrow for arrow, endpoint in enumerate(target) if endpoint == vertex]
                for vertex in range(vertex_count)]
    require(all(incoming), "regular-function representation has an empty incoming fibre")
    local_indices = [{arrow: position for position, arrow in enumerate(fibre)} for fibre in incoming]
    maps = []
    for arrow in range(len(source)):
        images = []
        for preceding in incoming[source[arrow]]:
            composed = table[preceding][arrow]
            require(composed in local_indices[target[arrow]], "regular action leaves its target fibre")
            images.append(local_indices[target[arrow]][composed])
        maps.append({"source": source[arrow], "target": target[arrow], "values": images})
    closed = {"op": "closure", "child": {"op": "functions", "sizes": [len(fibre) for fibre in incoming],
                                            "generators": maps}}
    native = x_decode(closed)
    require(len(native["arrows"]) == len(maps), "regular closure changes the number of distinct arrows")
    lookup = {(arrow["source"], arrow["target"], tuple(arrow["values"])): position
              for position, arrow in enumerate(native["arrows"])}
    order = [lookup[(arrow["source"], arrow["target"], tuple(arrow["values"]))] for arrow in maps]
    term = {"op": "reindex", "child": closed, "order": order}
    exact(x_decode(term)["table"], table, "regular-function action faithfulness")
    return term


def x_expected_candidates(normalized, disabled=()):
    """Re-enumerate the disclosed search fragment; no synthesizer is called.

    The enclosing bundle checker validates the full disabled-name registry,
    including legacy expansion primitives. This function applies native gates.
    """
    require(type(disabled) in (list, tuple) and all(type(name) is str for name in disabled),
            "disabled combinators must be a string sequence")
    disabled = set(disabled)
    operations, sizes = normalized["operations"], normalized["sizes"]
    candidates, production_records = [], []

    def binary_rows(operation):
        stored = {tuple(row["args"]): row["value"] for row in operation["table"]}
        return [[stored.get((first, second)) for second in range(sizes[operation["inputs"][1]])]
                for first in range(sizes[operation["inputs"][0]])]

    for symbol, operation in enumerate(operations):
        if len(operation["inputs"]) != 2:
            continue
        rows = binary_rows(operation)
        if any(result is None for row in rows for result in row):
            continue
        binding = {"mode": "operation", "symbol": symbol}
        count = 0
        for term in _x_operation_terms(rows, disabled):
            value = x_decode(term)
            if value["inputs"] != [sizes[sort] for sort in operation["inputs"]] or value["output"] != sizes[operation["output"]]:
                continue
            homogeneous = operation["inputs"] == [operation["output"], operation["output"]]
            if not homogeneous and (_x_operators(term) & {"fix", "conjugate"}):
                continue
            exact(value["table"], rows, "independent operation production")
            candidates.append({"term": term, "binding": binding})
            count += 1
        production_records.append({"production": "operation_compositions", "symbol": symbol, "constructed": count})

    unary = []
    for symbol, operation in enumerate(operations):
        if len(operation["inputs"]) != 1:
            continue
        count = sizes[operation["inputs"][0]]
        stored = {tuple(row["args"]): row["value"] for row in operation["table"]}
        if len(stored) == count:
            unary.append((symbol, operation, [stored[(i,)] for i in range(count)]))

    for source_symbol, source_operation, source in unary:
        arrow_sort, vertex_sort = source_operation["inputs"][0], source_operation["output"]
        targets = [(symbol, values) for symbol, declaration, values in unary
                   if declaration["inputs"] == [arrow_sort] and declaration["output"] == vertex_sort]
        products = [(symbol, declaration) for symbol, declaration in enumerate(operations)
                    if declaration["inputs"] == [arrow_sort, arrow_sort] and declaration["output"] == arrow_sort]
        for target_symbol, target in targets:
            for composition_symbol, composition in products:
                rows = binary_rows(composition)
                try:
                    bare = _x_encode_choices(source, target, rows, vertices=sizes[vertex_sort])
                except CheckError:
                    continue
                if x_decode(bare)["vertices"] != sizes[vertex_sort]:
                    continue
                units = []
                for unit_symbol, declaration, values in unary:
                    if declaration["inputs"] == [vertex_sort] and declaration["output"] == arrow_sort:
                        if all(source[arrow] == vertex and target[arrow] == vertex for vertex, arrow in enumerate(values)):
                            units.append((unit_symbol, values))
                if not units:
                    units = [(None, None)]
                for unit_symbol, values in units:
                    role_symbols = [source_symbol, target_symbol, composition_symbol]
                    if unit_symbol is not None:
                        role_symbols.append(unit_symbol)
                    if len(set(role_symbols)) != len(role_symbols):
                        continue
                    binding = {"mode": "category", "objects": vertex_sort, "arrows": arrow_sort,
                               "source": source_symbol, "target": target_symbol,
                               "composition": composition_symbol, "identity": unit_symbol}
                    choices = []
                    if not ({"quiver", "pullback", "choose"} & disabled):
                        if unit_symbol is None:
                            choices.append(bare)
                        elif "mark_units" not in disabled:
                            choices.append(_x_encode_choices(source, target, rows, values, vertices=sizes[vertex_sort]))
                            if "erase_units" not in disabled:
                                try:
                                    choices.append(_x_encode_choices(source, target, rows, values, True, vertices=sizes[vertex_sort]))
                                except CheckError:
                                    pass
                    if not ({"functions", "closure", "reindex"} & disabled):
                        try:
                            regular = _x_encode_regular(source, target, rows, vertices=sizes[vertex_sort])
                            if unit_symbol is None or x_decode(regular)["units"] == values:
                                choices.append(regular)
                        except CheckError:
                            pass
                    candidates.extend({"term": term, "binding": binding} for term in choices)
                    production_records.append({"production": "category_compositions", "binding": binding,
                                               "constructed": len(choices)})
    indexed = {_x_key(candidate): candidate for candidate in candidates}
    return [indexed[key] for key in sorted(indexed)], sorted(production_records, key=_x_key)
