"""Compile native route and path-comparison operations for a typed directed source."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import json


DEFAULT_LIMITS = {
    "max_valuations": 4096,
    "max_arrows": 20000,
    "max_rules": 100000,
    "max_critical_pairs": 100000,
    "max_rewrite_steps": 1000000,
    "max_irreducible_states": 100000,
    "max_relator_length": 200000,
    "max_route_states": 200000,
}


class NativeError(ValueError):
    def __init__(self, status, message, evidence=None):
        super().__init__(message)
        self.status, self.evidence = status, evidence

    def as_dict(self):
        result = {"status": self.status, "message": str(self)}
        if self.evidence is not None:
            result["evidence"] = self.evidence
        return result


def require(condition, message, status="invalid_source", evidence=None):
    if not condition:
        raise NativeError(status, message, evidence)


def within(value, limit, name):
    require(value <= limit, f"Resource limit exceeded: {name} ({value} > {limit}). "
            "No unsupported equality or absence conclusion follows.",
            "resource_limit", {"resource": name, "used": value, "limit": limit})


def bits(value, length):
    return [(value >> i) & 1 for i in range(length)]


def suffix(word, ending):
    return not ending or (len(ending) <= len(word) and word[-len(ending):] == ending)


def strongly_connected(names, generators):
    adjacency = {name: [] for name in names}
    reverse = {name: [] for name in names}
    for g in generators.values():
        adjacency[g["src"]].append(g["dst"])
        reverse[g["dst"]].append(g["src"])
    visited, finishing = set(), []
    for start in names:
        if start in visited:
            continue
        visited.add(start)
        stack = [(start, iter(adjacency[start]))]
        while stack:
            node, targets = stack[-1]
            target = next(targets, None)
            if target is None:
                finishing.append(node)
                stack.pop()
            elif target not in visited:
                visited.add(target)
                stack.append((target, iter(adjacency[target])))
    classes, component = [], {}
    for start in reversed(finishing):
        if start in component:
            continue
        block, stack = [], [start]
        component[start] = len(classes)
        while stack:
            node = stack.pop()
            block.append(node)
            for target in reverse[node]:
                if target not in component:
                    component[target] = len(classes)
                    stack.append(target)
        classes.append(block)
    return classes, component


@dataclass(frozen=True)
class Rule:
    id: int
    src: str
    dst: str
    left: tuple[str, ...]
    right: tuple[str, ...]
    evidence: dict

    def export(self):
        return {"id": self.id, "src": self.src, "dst": self.dst,
                "left": list(self.left), "right": list(self.right),
                "evidence": self.evidence}


@dataclass(frozen=True)
class Arrow:
    id: int
    src: str
    dst: str
    word: tuple[str, ...]
    table: tuple[int, ...] | None = None

    def export(self):
        result = {"id": self.id, "src": self.src, "dst": self.dst,
                  "word": list(self.word)}
        if self.table is not None:
            result["table"] = list(self.table)
        return result


class NativeSource:
    def _base(self, data, object_names, limits):
        self.data = json.loads(json.dumps(data))
        self.kind = data["kind"]
        self.limits = dict(DEFAULT_LIMITS)
        if limits:
            require(not set(limits) - set(self.limits), "Unknown resource-limit name.")
            self.limits.update(limits)
        require(all(type(x) is int and x > 0 for x in self.limits.values()),
                "Resource limits must be positive integers.")
        require(isinstance(object_names, list) and object_names
                and all(isinstance(x, str) and x for x in object_names)
                and len(set(object_names)) == len(object_names),
                "Objects must have distinct nonempty names.")
        self.objects = tuple(object_names)
        raw_generators = data.get("generators", [])
        require(isinstance(raw_generators, list), "generators must be a list.")
        self.generators = {}
        for g in raw_generators:
            require(isinstance(g, dict) and isinstance(g.get("name"), str)
                    and g["name"] and g.get("src") in self.objects
                    and g.get("dst") in self.objects,
                    "Every generator needs a name and declared source/target objects.")
            require(g["name"] not in self.generators, "Generator names must be unique.")
            self.generators[g["name"]] = dict(g)
        self.alphabet = tuple(sorted(self.generators))
        self.letter_index = {a: i for i, a in enumerate(self.alphabet)}
        self.outgoing = {o: tuple(a for a in self.alphabet
                                  if self.generators[a]["src"] == o)
                         for o in self.objects}
        self.rules = []
        self.arrows = None
        self.identities = {}
        self.right_products = {}
        self.arrow_index = {}
        self.inverse_arrow_ids = {}

    def word_key(self, word):
        return len(word), tuple(self.letter_index[a] for a in word)

    def word_types(self, src, word):
        require(src in self.objects, f"Unknown source object: {src}", "invalid_query")
        require(isinstance(word, (list, tuple)) and all(isinstance(a, str) for a in word),
                "A native word must be a list of generator names.", "invalid_query")
        types = [src]
        for index, a in enumerate(word):
            require(a in self.generators, f"Unknown native generator: {a}", "invalid_query")
            g = self.generators[a]
            require(g["src"] == types[-1],
                    f"Step {index + 1}: {a} requires {g['src']}, not {types[-1]}.",
                    "invalid_query", {"index": index, "generator": a,
                                      "actual_type": types[-1], "required_type": g["src"]})
            types.append(g["dst"])
        return types

    def word_target(self, src, word):
        return self.word_types(src, word)[-1]

    def _add_rule(self, src, dst, left, right, evidence):
        left, right = tuple(left), tuple(right)
        if left == right:
            return None
        require(self.word_key(left) > self.word_key(right),
                "A derived rule did not decrease shortlex.", "internal_error")
        require(self.word_target(src, left) == dst == self.word_target(src, right),
                "A rule changed its endpoint types.", "internal_error")
        within(len(self.rules) + 1, self.limits["max_rules"], "rules")
        rule = Rule(len(self.rules), src, dst, left, right, evidence)
        self.rules.append(rule)
        return rule

    def _find_redex(self, src, word):
        types = self.word_types(src, word)
        for position in range(len(word)):
            for rule in self.rules:
                if (rule.src == types[position]
                        and tuple(word[position:position + len(rule.left)]) == rule.left):
                    return position, rule
        return None

    def _generic_normalize(self, src, word):
        target = self.word_target(src, word)
        original, current, steps = tuple(word), tuple(word), []
        while (redex := self._find_redex(src, current)) is not None:
            within(len(steps) + 1, self.limits["max_rewrite_steps"], "rewrite steps")
            position, rule = redex
            after = current[:position] + rule.right + current[position + len(rule.left):]
            steps.append({"rule": rule.id, "position": position,
                          "before": list(current), "after": list(after)})
            current = after
        return {"src": src, "dst": target, "input": list(original),
                "normal_form": list(current), "steps": steps}

    def normalize(self, src, word):
        return self._generic_normalize(src, word)

    def verify_normalization(self, proof):
        require(isinstance(proof, dict), "Malformed normalization proof.", "invalid_certificate")
        src, word = proof.get("src"), proof.get("input")
        target = self.word_target(src, word)
        require(proof.get("dst") == target, "Proof has the wrong target type.", "invalid_certificate")
        current = tuple(word)
        require(isinstance(proof.get("steps"), list), "Missing proof steps.", "invalid_certificate")
        for step in proof["steps"]:
            require(isinstance(step, dict) and type(step.get("rule")) is int
                    and 0 <= step["rule"] < len(self.rules),
                    "Invalid rewrite-rule index.", "invalid_certificate")
            rule, position = self.rules[step["rule"]], step.get("position")
            require(type(position) is int and 0 <= position <= len(current),
                    "Invalid rewrite position.", "invalid_certificate")
            require(step.get("before") == list(current), "Incorrect before-word.", "invalid_certificate")
            types = self.word_types(src, current)
            require(types[position] == rule.src and current[position:position + len(rule.left)] == rule.left,
                    "The stated rule does not match that typed subword.", "invalid_certificate")
            current = current[:position] + rule.right + current[position + len(rule.left):]
            require(step.get("after") == list(current), "Incorrect after-word.", "invalid_certificate")
            require(self.word_target(src, current) == target,
                    "A proof step changed target type.", "invalid_certificate")
        require(proof.get("normal_form") == list(current), "Incorrect final normal form.", "invalid_certificate")
        require(self._find_redex(src, current) is None,
                "Claimed normal form is reducible.", "invalid_certificate")
        if "arrow" in proof:
            aid = proof["arrow"]
            require(self.arrows is not None and type(aid) is int and 0 <= aid < len(self.arrows)
                    and self.arrows[aid].src == src and self.arrows[aid].dst == target
                    and self.arrows[aid].word == current,
                    "Incorrect semantic-arrow identifier.", "invalid_certificate")
        return True

    def compare(self, src, left, right):
        lp, rp = self.normalize(src, left), self.normalize(src, right)
        self.verify_normalization(lp)
        self.verify_normalization(rp)
        equal = lp["dst"] == rp["dst"] and lp["normal_form"] == rp["normal_form"]
        result = {"status": "equal" if equal else "different", "equal": equal,
                  "src": src, "left": list(left), "right": list(right),
                  "left_target": lp["dst"], "right_target": rp["dst"],
                  "left_normal_form": lp["normal_form"], "right_normal_form": rp["normal_form"],
                  "left_proof": lp, "right_proof": rp}
        if equal:
            result["certificate"] = {"kind": "common_normal_form", "word": lp["normal_form"],
                                     "proof_use": "left normalizes to this word; reverse the right proof"}
        elif lp["dst"] != rp["dst"]:
            result["certificate"] = {"kind": "different_target_types",
                                     "left": lp["dst"], "right": rp["dst"]}
        else:
            result["certificate"] = {"kind": "distinct_normal_forms",
                                     "left": lp["normal_form"], "right": rp["normal_form"],
                                     "reason": "checked termination and critical-pair joins"}
        return result

    def arrow_of(self, src, word):
        self.word_target(src, word)
        require(self.arrows is not None, "A finite arrow enumeration is unavailable.", "unsupported")
        arrow = self.identities[src]
        for a in word:
            arrow = self.right_products[arrow, a]
        return arrow

    def _finite_groupoid(self):
        inverses = {}
        first_failure = None
        for name in self.alphabet:
            g = self.generators[name]
            aid = self.arrow_of(g["src"], [name])
            candidates, found = [], None
            for b in self.arrows:
                if b.src != g["dst"] or b.dst != g["src"]:
                    continue
                ab, ba = self.compose_ids(aid, b.id), self.compose_ids(b.id, aid)
                row = {"arrow": b.id, "word": list(b.word), "forward_then_candidate": ab,
                       "candidate_then_forward": ba,
                       "left_identity": ab == self.identities[g["src"]],
                       "right_identity": ba == self.identities[g["dst"]]}
                candidates.append(row)
                if row["left_identity"] and row["right_identity"]:
                    found = b
                    break
            if found is None:
                if first_failure is None:
                    first_failure = {"generator": name, "arrow": aid,
                                     "src": g["src"], "dst": g["dst"],
                                     "inverse_candidates": candidates,
                                     "candidate_enumeration_complete": True}
            else:
                self.inverse_arrow_ids[aid] = found.id
                inverses[name] = {"src": g["dst"], "dst": g["src"],
                                  "word": list(found.word), "arrow": found.id,
                                  "forward_then_inverse": self.identities[g["src"]],
                                  "inverse_then_forward": self.identities[g["dst"]]}
        if first_failure is None:
            return {"status": "yes", "reason": "Every native generator has a checked native two-sided inverse.",
                    "inverses": inverses, "finite_arrows": len(self.arrows)}
        return {"status": "no", "reason": "A native generator has no inverse among all generated arrows.",
                "inverses": inverses, "counterexample": first_failure,
                "finite_arrows": len(self.arrows)}

    def _rank_one(self):
        if self.groupoid["status"] != "yes" or self.arrows is None:
            return {"status": "not_applicable", "reason": "This construction requires an enumerated groupoid."}
        aliases = {}
        for a in self.alphabet:
            aid = self.arrow_of(self.generators[a]["src"], [a])
            aliases.setdefault(aid, []).append(a)
        paired, edges, primitive_inverse = set(), [], {}
        for aid in sorted(aliases, key=lambda i: min(aliases[i])):
            if aid in paired:
                continue
            representative = min(aliases[aid])
            iid = self.groupoid["inverses"][representative]["arrow"]
            if iid not in aliases:
                return {"status": "not_applicable",
                        "reason": "A primitive edge's inverse requires a longer native word.",
                        "generator": representative,
                        "inverse_word": self.groupoid["inverses"][representative]["word"]}
            forward_name = min(aliases[aid] + aliases[iid])
            forward_id = self.arrow_of(self.generators[forward_name]["src"], [forward_name])
            reverse_id = iid if forward_id == aid else aid
            reverse_name = min(aliases[reverse_id])
            for name in aliases[forward_id]:
                primitive_inverse[name] = reverse_name
            for name in aliases[reverse_id]:
                primitive_inverse[name] = forward_name
            arrow = self.arrows[forward_id]
            edges.append({"id": len(edges), "src": arrow.src, "dst": arrow.dst,
                          "forward": forward_name, "reverse": reverse_name,
                          "forward_arrow": forward_id, "reverse_arrow": reverse_id,
                          "forward_aliases": sorted(aliases[forward_id]),
                          "reverse_aliases": sorted(aliases[reverse_id])})
            paired.update((aid, iid))
        parent = {o: o for o in self.objects}
        def find(o):
            while parent[o] != o:
                parent[o] = parent[parent[o]]
                o = parent[o]
            return o
        tree, chords = [], []
        for edge in edges:
            a, b = find(edge["src"]), find(edge["dst"])
            if a != b:
                parent[a] = b
                tree.append(edge)
            else:
                chords.append(edge)
        components = {find(o) for o in self.objects}
        if len(components) != 1:
            return {"status": "not_applicable", "reason": "The paired primitive graph is disconnected.",
                    "edges": edges, "connected_components": len(components)}
        rank = len(edges) - len(self.objects) + 1
        if rank != 1:
            return {"status": "tree" if rank == 0 else "not_applicable",
                    "reason": "The paired primitive graph has cycle rank " + str(rank) + ".",
                    "cycle_rank": rank, "edges": edges,
                    "tree_edges": [e["id"] for e in tree]}
        root = min(self.objects)
        adjacency = {o: [] for o in self.objects}
        for e in tree:
            adjacency[e["src"]].append((e["dst"], e["forward"]))
            adjacency[e["dst"]].append((e["src"], e["reverse"]))
        paths, queue = {root: ()}, deque([root])
        while queue:
            o = queue.popleft()
            for target, a in adjacency[o]:
                if target not in paths:
                    paths[target] = paths[o] + (a,)
                    queue.append(target)
        chord = chords[0]
        back = tuple(primitive_inverse[a] for a in reversed(paths[chord["dst"]]))
        cycle = paths[chord["src"]] + (chord["forward"],) + back
        generator = self.arrow_of(root, cycle)
        current, powers = self.identities[root], [{"exponent": 0, "arrow": self.identities[root]}]
        order = None
        for exponent in range(1, len(self.arrows) + 1):
            current = self.compose_ids(current, generator)
            powers.append({"exponent": exponent, "arrow": current})
            if current == self.identities[root]:
                order = exponent
                break
        require(order is not None, "A finite group element had no finite order.", "internal_error")
        degrees = {o: 0 for o in self.objects}
        for e in edges:
            degrees[e["src"]] += 1
            degrees[e["dst"]] += 1
        square = len(self.objects) == len(edges) == 4 and all(v == 2 for v in degrees.values())
        result = {"status": "rank_one", "cycle_rank": 1, "objects": list(self.objects),
                  "edges": edges, "root": root, "tree_edges": [e["id"] for e in tree],
                  "tree_paths": {o: list(w) for o, w in paths.items()},
                  "chord_edge": chord["id"], "cycle_word": list(cycle),
                  "cycle_arrow": generator, "order": order, "powers": powers,
                  "disk_boundary": {"word": list(cycle), "repeat": order},
                  "elementary_square_fill": square and order == 1,
                  "construction": "filled_square" if square and order == 1
                                  else "disk_attached_along_repeated_cycle",
                  "proof": "The paired graph has one independent cycle; its image has order d. "
                           "The kernel of the integer cycle group is dZ.",
                  "aliases_merged_only_by_native_semantic_equality": True}
        if len(cycle) * order <= self.limits["max_relator_length"]:
            try:
                result["disk_boundary_proof"] = self.normalize(root, cycle * order)
            except NativeError as error:
                if error.status != "resource_limit":
                    raise
                result["disk_boundary_proof"] = {"kind": "compressed_power_certificate",
                                                 "powers": powers,
                                                 "expanded_proof_status": error.as_dict()}
        else:
            result["disk_boundary_proof"] = {"kind": "compressed_power_certificate", "powers": powers}
        return result

    def plan(self, task="compare"):
        require(task in ("witness", "compare", "full_homotopy"), "Unknown reading task.", "invalid_query")
        common = {"task": task, "native_source_kind": self.kind,
                  "native_positions": list(self.objects),
                  "primitive_edges": [{"name": a, "src": self.generators[a]["src"],
                                       "dst": self.generators[a]["dst"]} for a in self.alphabet],
                  "auxiliary_positions": "Edge/region interiors are not new native objects.",
                  "witness_decoder": "Each displayed native edge is its named generator. "
                                     "A macro edge must display its native-word decoder."}
        if task == "witness":
            return {**common, "status": "supported", "construction": "directed_boundary_graph",
                    "region_semantics": "Optional selection aids authorize no equality of histories.",
                    "comparison_permission": False,
                    "direction_rule": "Use native forward edges only."}
        if task == "compare":
            return {**common, "status": "supported", "construction": "directed_comparison_cells",
                    "region_semantics": "A rule cell replaces its displayed forward boundary word "
                                        "by the other, in a typed context. It supplies no inverse 1-edge.",
                    "rules": [r.export() for r in self.rules], "comparison_permission": True,
                    "direction_rule": "Native edges retain direction; equality proofs may be read either way."}
        status = self.groupoid["status"]
        if status == "yes":
            return {**common, "status": "supported", "construction": "ordinary_path_homotopy",
                    "region_semantics": "Use the complete derived relation cells and the displayed native "
                                        "inverse-word decoders for geometric reverse edges.",
                    "groupoid": self.groupoid, "rank_one": self.rank_one,
                    "rules": [r.export() for r in self.rules]}
        return {**common, "status": "rejected" if status == "no" else "unknown",
                "construction": None, "groupoid": self.groupoid,
                "fallback": "directed_comparison_cells",
                "scope": "This decision concerns unrestricted reversals with native inverse/cancellation "
                         "witnesses, not every weaker comparison of pre-existing forward paths."}

    def stats(self):
        return {"objects": len(self.objects), "generators": len(self.generators),
                "derived_arrows": None if self.arrows is None else len(self.arrows),
                "rules": len(self.rules), "groupoid": self.groupoid["status"],
                "rank_one_status": self.rank_one["status"]}

    def export(self):
        result = {"schema": "path-permissions-1", "source": self.data, "kind": self.kind,
                  "objects": self.export_objects(),
                  "generators": [self.export_generator(a) for a in self.alphabet],
                  "alphabet": list(self.alphabet),
                  "orientation": {"kind": "shortlex", "alphabet": list(self.alphabet)},
                  "rules": [r.export() for r in self.rules], "confluence": self.confluence,
                  "groupoid": self.groupoid, "rank_one": self.rank_one,
                  "stats": self.stats(), "limits": dict(self.limits)}
        if self.arrows is not None:
            result.update(arrows=[a.export() for a in self.arrows], identities=self.identities,
                          right_products=[{"arrow": a, "generator": g, "result": b}
                                          for (a, g), b in sorted(self.right_products.items())])
        if hasattr(self, "irreducible_analysis"):
            result["irreducible_analysis"] = self.irreducible_analysis
        return result

    def export_objects(self):
        return [{"name": o} for o in self.objects]

    def export_generator(self, a):
        return dict(self.generators[a])


class Programs(NativeSource):
    def __init__(self, data, limits=None):
        raw_objects = data.get("objects")
        require(isinstance(raw_objects, list) and all(isinstance(o, dict) for o in raw_objects),
                "Program objects must be {name,bits} records.")
        self._base(data, [o.get("name") for o in raw_objects], limits)
        self.bits = {}
        for o in raw_objects:
            count = o.get("bits")
            require(type(count) is int and count >= 0, "Object bit counts must be nonnegative integers.")
            require(count < self.limits["max_valuations"].bit_length(),
                    "Resource limit exceeded: source valuations.", "resource_limit",
                    {"object": o["name"], "bits": count, "limit": self.limits["max_valuations"]})
            within(1 << count, self.limits["max_valuations"], "source valuations")
            self.bits[o["name"]] = count
        for a, g in self.generators.items():
            update = g.get("update")
            require(isinstance(update, list) and len(update) == self.bits[g["dst"]],
                    f"Generator {a} needs one Boolean expression per target bit.")
            for expr in update:
                self._check_expr(expr, self.bits[g["src"]])
            g["table"] = tuple(self._eval_update(update, mask)
                               for mask in range(1 << self.bits[g["src"]]))
        self._enumerate()
        self.confluence = {"kind": "finite_semantic_prefix_normalization", "checked": True,
                           "proof": "Every word normalizes by prefix composition to the shortest-lex "
                                    "native representative of its full function table. Every rule decreases "
                                    "shortlex and preserves that table; therefore irreducibles are unique.",
                           "critical_pairs": [], "critical_pairs_required": False}
        self.groupoid = self._finite_groupoid()
        self.groupoid["structural_precheck"] = self._groupoid_precheck()
        require((self.groupoid["status"] == "yes") == self.groupoid["structural_precheck"]["eligible"],
                "Finite inverse search disagrees with the bijection/SCC criterion.", "internal_error")
        self.rank_one = self._rank_one()

    @staticmethod
    def _check_expr(expr, source_bits):
        if type(expr) is int and expr in (0, 1):
            return
        require(isinstance(expr, list) and expr and isinstance(expr[0], str), "Malformed Boolean expression.")
        op = expr[0]
        if op == "bit":
            require(len(expr) == 2 and type(expr[1]) is int and 0 <= expr[1] < source_bits,
                    "Boolean bit index is outside the source valuation.")
        elif op == "not":
            require(len(expr) == 2, "not takes one argument.")
            Programs._check_expr(expr[1], source_bits)
        elif op in ("xor", "and", "or"):
            require(len(expr) == 3, f"{op} takes two arguments.")
            Programs._check_expr(expr[1], source_bits)
            Programs._check_expr(expr[2], source_bits)
        else:
            raise NativeError("invalid_source", f"Unknown Boolean operation: {op}")

    @staticmethod
    def _eval_expr(expr, mask):
        if type(expr) is int:
            return expr
        op = expr[0]
        if op == "bit":
            return (mask >> expr[1]) & 1
        if op == "not":
            return 1 - Programs._eval_expr(expr[1], mask)
        a, b = Programs._eval_expr(expr[1], mask), Programs._eval_expr(expr[2], mask)
        return a ^ b if op == "xor" else a & b if op == "and" else a | b

    @staticmethod
    def _eval_update(update, mask):
        return sum(Programs._eval_expr(expr, mask) << i for i, expr in enumerate(update))

    def evaluate(self, src, word):
        target = self.word_target(src, word)
        table = tuple(range(1 << self.bits[src]))
        for name in word:
            g = self.generators[name]
            table = tuple(self._eval_update(g["update"], value) for value in table)
        return target, table

    def trace(self, src, word, input_value):
        self.word_target(src, word)
        require(type(input_value) is int and 0 <= input_value < (1 << self.bits[src]),
                "Input valuation is out of range.", "invalid_query")
        rows = [{"type": src, "value": input_value, "bits": bits(input_value, self.bits[src])}]
        value = input_value
        for name in word:
            g = self.generators[name]
            value = self._eval_update(g["update"], value)
            rows.append({"generator": name, "type": g["dst"], "value": value,
                         "bits": bits(value, self.bits[g["dst"]])})
        return rows

    def _enumerate(self):
        self.arrows, queue = [], deque()
        def add(src, dst, table, word):
            key = (src, dst, table)
            if key in self.arrow_index:
                return self.arrow_index[key]
            within(len(self.arrows) + 1, self.limits["max_arrows"], "generated arrows")
            aid = len(self.arrows)
            self.arrow_index[key] = aid
            self.arrows.append(Arrow(aid, src, dst, word, table))
            queue.append(aid)
            return aid
        for o in sorted(self.objects):
            self.identities[o] = add(o, o, tuple(range(1 << self.bits[o])), ())
        while queue:
            aid = queue.popleft()
            f = self.arrows[aid]
            for name in self.outgoing[f.dst]:
                g = self.generators[name]
                table = tuple(g["table"][value] for value in f.table)
                bid = add(f.src, g["dst"], table, f.word + (name,))
                self.right_products[aid, name] = bid
        self.prefix_rules = {}
        for (aid, name), bid in sorted(self.right_products.items()):
            f, h = self.arrows[aid], self.arrows[bid]
            rule = self._add_rule(f.src, h.dst, f.word + (name,), h.word,
                                  {"kind": "computed_function_composition", "arrow": aid,
                                   "generator": name, "product": bid})
            if rule is not None:
                self.prefix_rules[aid, name] = rule
                require(self.evaluate(rule.src, rule.left) == self.evaluate(rule.src, rule.right),
                        "Derived program rule failed a full truth-table check.", "internal_error")

    def normalize(self, src, word):
        target = self.word_target(src, word)
        original, current, steps = tuple(word), tuple(word), []
        aid = self.identities[src]
        for name in original:
            bid = self.right_products[aid, name]
            rule = self.prefix_rules.get((aid, name))
            if rule is not None:
                require(current[:len(rule.left)] == rule.left, "Prefix normalization invariant failed.", "internal_error")
                within(len(steps) + 1, self.limits["max_rewrite_steps"], "rewrite steps")
                after = rule.right + current[len(rule.left):]
                steps.append({"rule": rule.id, "position": 0, "before": list(current), "after": list(after)})
                current = after
            aid = bid
        require(current == self.arrows[aid].word, "Prefix normalization has the wrong result.", "internal_error")
        return {"src": src, "dst": target, "input": list(original),
                "normal_form": list(current), "steps": steps, "arrow": aid}

    def compose_ids(self, first, second):
        a, b = self.arrows[first], self.arrows[second]
        require(a.dst == b.src, "Noncomposable arrows.", "invalid_query")
        return self.arrow_index[a.src, b.dst, tuple(b.table[value] for value in a.table)]

    def compare(self, src, left, right):
        result = super().compare(src, left, right)
        lt, lv = self.evaluate(src, left)
        rt, rv = self.evaluate(src, right)
        require(result["equal"] == (lt == rt and lv == rv),
                "Normal forms disagree with native full-function equality.", "internal_error")
        if not result["equal"] and lt == rt:
            witness = next(i for i in range(len(lv)) if lv[i] != rv[i])
            result["certificate"] = {"kind": "valuation_counterexample", "input": witness,
                                     "input_bits": bits(witness, self.bits[src]),
                                     "left_output": lv[witness], "right_output": rv[witness],
                                     "left_bits": bits(lv[witness], self.bits[lt]),
                                     "right_bits": bits(rv[witness], self.bits[rt]),
                                     "left_trace": self.trace(src, left, witness),
                                     "right_trace": self.trace(src, right, witness)}
        return result

    def _groupoid_precheck(self):
        classes, component = strongly_connected(self.objects, self.generators)
        failures = []
        for name in self.alphabet:
            g = self.generators[name]
            target_values = set(range(1 << self.bits[g["dst"]]))
            bijective = len(g["table"]) == len(target_values) and set(g["table"]) == target_values
            returning = component[g["src"]] == component[g["dst"]]
            if not bijective:
                first_input, collision = {}, None
                for input_value, output_value in enumerate(g["table"]):
                    if output_value in first_input:
                        collision = (first_input[output_value], input_value)
                        break
                    first_input[output_value] = input_value
                failures.append({"generator": name, "reason": "not_bijective",
                                 "collision_inputs": None if collision is None else list(collision),
                                 "missing_outputs": sorted(target_values - set(g["table"]))})
                break
            if not returning:
                seen, queue = {g["dst"]}, deque([g["dst"]])
                while queue:
                    for step in self.outgoing[queue.popleft()]:
                        target = self.generators[step]["dst"]
                        if target not in seen:
                            seen.add(target)
                            queue.append(target)
                failures.append({"generator": name, "reason": "no_native_return_control_path",
                                 "reachable_from_target": sorted(seen)})
                break
        return {"eligible": not failures, "criterion": "Every generator is bijective and each control edge lies in a strongly connected component.",
                "strongly_connected_components": classes, "failures": failures}

    def export_objects(self):
        return [{"name": o, "bits": self.bits[o]} for o in self.objects]

    def export_generator(self, name):
        g = dict(self.generators[name])
        g["table"] = list(g["table"])
        return g


class Presentation(NativeSource):
    def __init__(self, data, limits=None):
        self._base(data, data.get("objects"), limits)
        equations = data.get("equations", [])
        require(isinstance(equations, list), "equations must be a list.")
        self.equations = equations
        seen = set()
        for index, eq in enumerate(equations):
            require(isinstance(eq, dict) and eq.get("src") in self.objects
                    and isinstance(eq.get("left"), list) and isinstance(eq.get("right"), list),
                    "Each equation needs src, left, and right.")
            src, left, right = eq["src"], tuple(eq["left"]), tuple(eq["right"])
            target = self.word_target(src, left)
            require(target == self.word_target(src, right), "Equation paths must be parallel.")
            if self.word_key(left) < self.word_key(right):
                left, right = right, left
            key = src, left, right
            if key not in seen:
                self._add_rule(src, target, left, right, {"kind": "native_equation", "equation": index})
                seen.add(key)
        self.confluence = self._check_critical_pairs()
        try:
            self.irreducible_analysis = self._irreducible_automaton()
        except NativeError as error:
            if error.status != "resource_limit":
                raise
            self.irreducible_analysis = {"finite": None, "status": "incomplete",
                                        "reason": "The equality calculus is certified; the optional finite-arrow analysis exceeded its limit.",
                                        "resource_limit": error.as_dict()}
        if self.irreducible_analysis["finite"] is True:
            try:
                self._enumerate_normal_forms()
            except NativeError as error:
                if error.status != "resource_limit":
                    raise
                self.arrows = None
                self.identities, self.right_products, self.arrow_index = {}, {}, {}
                self.irreducible_analysis["enumeration"] = error.as_dict()
        try:
            self.groupoid = self._presentation_groupoid()
        except NativeError as error:
            if error.status != "resource_limit":
                raise
            self.groupoid = {"status": "unknown",
                             "reason": "The equality calculus is certified; optional inverse analysis exceeded its limit.",
                             "inverses": getattr(self, "_partial_inverse_evidence", {}),
                             "resource_limit": error.as_dict()}
        self.rank_one = self._rank_one()

    def _check_critical_pairs(self):
        pairs, seen = [], set()
        for i, first in enumerate(self.rules):
            for second in self.rules[i:]:
                for offset in range(-len(second.left) + 1, len(first.left)):
                    lower, upper = min(0, offset), max(len(first.left), offset + len(second.left))
                    merged = [None] * (upper - lower)
                    compatible = True
                    for start, word in ((0, first.left), (offset, second.left)):
                        for j, letter in enumerate(word):
                            at = start + j - lower
                            if merged[at] is not None and merged[at] != letter:
                                compatible = False
                                break
                            merged[at] = letter
                    if not compatible:
                        continue
                    word = tuple(merged)
                    src = self.generators[word[0]]["src"]
                    try:
                        types = self.word_types(src, word)
                    except NativeError:
                        continue
                    p1, p2 = -lower, offset - lower
                    if types[p1] != first.src or types[p2] != second.src:
                        continue
                    red1 = word[:p1] + first.right + word[p1 + len(first.left):]
                    red2 = word[:p2] + second.right + word[p2 + len(second.left):]
                    if red1 == red2:
                        continue
                    unordered = tuple(sorted((red1, red2), key=self.word_key))
                    key = src, word, unordered
                    if key in seen:
                        continue
                    seen.add(key)
                    within(len(seen), self.limits["max_critical_pairs"], "critical pairs")
                    join1, join2 = self.normalize(src, red1), self.normalize(src, red2)
                    self.verify_normalization(join1)
                    self.verify_normalization(join2)
                    pair = {"src": src, "word": list(word),
                            "first": {"rule": first.id, "position": p1, "result": list(red1)},
                            "second": {"rule": second.id, "position": p2, "result": list(red2)},
                            "first_join": join1, "second_join": join2}
                    require(join1["normal_form"] == join2["normal_form"],
                            "Shortlex orientation has an unresolved critical pair. "
                            "No complete negative equality decision has been admitted.",
                            "unsupported", pair)
                    pair["common_normal_form"] = join1["normal_form"]
                    pairs.append(pair)
        return {"kind": "shortlex_termination_and_all_typed_critical_pairs", "checked": True,
                "critical_pairs": pairs, "critical_pairs_required": True,
                "enumeration": "All compatible nonempty overlaps, including inclusions, of every pair "
                               "of rule left sides; symmetric duplicate and identical-reduct cases omitted."}

    def _irreducible_automaton(self):
        forbidden = tuple(r.left for r in self.rules)
        prefixes = {()}
        for word in forbidden:
            prefixes.update(word[:i] for i in range(1, len(word)))
        prefixes = tuple(sorted(prefixes, key=self.word_key))
        def advance(memory, letter):
            word = memory + (letter,)
            if any(suffix(word, f) for f in forbidden):
                return None
            return max((p for p in prefixes if suffix(word, p)), key=len)
        starts = [(o, ()) for o in self.objects]
        seen, queue = set(starts), deque(starts)
        within(len(seen), self.limits["max_irreducible_states"], "irreducible-word automaton states")
        graph = {}
        while queue:
            node = queue.popleft()
            graph[node] = []
            for name in self.outgoing[node[0]]:
                memory = advance(node[1], name)
                if memory is None:
                    continue
                target = self.generators[name]["dst"], memory
                graph[node].append((name, target))
                if target not in seen:
                    within(len(seen) + 1, self.limits["max_irreducible_states"], "irreducible-word automaton states")
                    seen.add(target)
                    queue.append(target)
        indegree = {n: 0 for n in seen}
        for edges in graph.values():
            for _, t in edges:
                indegree[t] += 1
        zero = deque(n for n in seen if indegree[n] == 0)
        removed = 0
        while zero:
            n = zero.popleft()
            removed += 1
            for _, t in graph[n]:
                indegree[t] -= 1
                if indegree[t] == 0:
                    zero.append(t)
        return {"finite": removed == len(seen), "automaton_states": len(seen),
                "criterion": "Normal forms are typed words avoiding every rule left side. "
                             "Their finite automaton accepts finitely many words iff its reachable graph is acyclic.",
                "cyclic_remainder": [{"type": o, "suffix": list(w)}
                                     for o, w in sorted(seen) if indegree[o, w] > 0]}

    def _enumerate_normal_forms(self):
        self.arrows, queue = [], deque()
        def add(src, dst, word):
            key = src, dst, word
            if key in self.arrow_index:
                return self.arrow_index[key]
            within(len(self.arrows) + 1, self.limits["max_arrows"], "generated normal-form arrows")
            aid = len(self.arrows)
            self.arrow_index[key] = aid
            self.arrows.append(Arrow(aid, src, dst, word))
            queue.append(aid)
            return aid
        for o in sorted(self.objects):
            self.identities[o] = add(o, o, ())
        while queue:
            aid = queue.popleft()
            a = self.arrows[aid]
            for name in self.outgoing[a.dst]:
                nf = tuple(self.normalize(a.src, a.word + (name,))["normal_form"])
                bid = add(a.src, self.generators[name]["dst"], nf)
                self.right_products[aid, name] = bid
        self.irreducible_analysis["enumeration"] = {"status": "complete", "arrows": len(self.arrows)}

    def compose_ids(self, first, second):
        a, b = self.arrows[first], self.arrows[second]
        require(a.dst == b.src, "Noncomposable arrows.", "invalid_query")
        result = first
        for name in b.word:
            result = self.right_products[result, name]
        return result

    def _presentation_groupoid(self):
        if self.arrows is not None:
            return self._finite_groupoid()
        length_preserved = all(len(eq["left"]) == len(eq["right"]) for eq in self.equations)
        if length_preserved and self.alphabet:
            return {"status": "no", "inverses": {}, "reason": "All native equations preserve word length. "
                    "A nonempty generator-plus-return word cannot equal an empty identity word.",
                    "counterexample": {"generator": self.alphabet[0], "kind": "positive_length_grading"}}
        inverses = {}
        self._partial_inverse_evidence = inverses
        for name in self.alphabet:
            g = self.generators[name]
            candidates = {()}
            for rule in self.rules:
                if not rule.right:
                    if rule.left[:1] == (name,):
                        candidates.add(rule.left[1:])
                    if rule.left[-1:] == (name,):
                        candidates.add(rule.left[:-1])
            for candidate in sorted(candidates, key=self.word_key):
                try:
                    if self.word_target(g["dst"], candidate) != g["src"]:
                        continue
                    forward = self.normalize(g["src"], (name,) + candidate)
                    backward = self.normalize(g["dst"], candidate + (name,))
                except NativeError as error:
                    if error.status == "invalid_query":
                        continue
                    raise
                if not forward["normal_form"] and not backward["normal_form"]:
                    inverses[name] = {"src": g["dst"], "dst": g["src"], "word": list(candidate),
                                      "forward_proof": forward, "backward_proof": backward}
                    break
        if len(inverses) == len(self.generators):
            return {"status": "yes", "inverses": inverses,
                    "reason": "Native inverse words have checked two-sided rewrite proofs for every generator."}
        return {"status": "unknown", "inverses": inverses,
                "reason": "Convergence decides the supplied word comparisons, but the implemented inverse search "
                          "has no complete finite-arrow enumeration and has not proved every inverse or a no-inverse obstruction."}


class GraphOnly(NativeSource):
    """Native type checking and routing without semantic closure or confluence."""
    def __init__(self, data, limits=None):
        require(isinstance(data, dict) and data.get("kind") in ("programs", "presentation"),
                "kind must be 'programs' or 'presentation'.")
        if data["kind"] == "programs":
            raw_objects = data.get("objects")
            require(isinstance(raw_objects, list) and all(isinstance(o, dict) for o in raw_objects),
                    "Program objects must be {name,bits} records.")
            self._base(data, [o.get("name") for o in raw_objects], limits)
            declared_bits = {}
            for o in raw_objects:
                require(type(o.get("bits")) is int and o["bits"] >= 0,
                        "Object bit counts must be nonnegative integers.")
                declared_bits[o["name"]] = o["bits"]
            for name, g in self.generators.items():
                require(isinstance(g.get("update"), list)
                        and len(g["update"]) == declared_bits[g["dst"]],
                        f"Generator {name} needs one Boolean expression per target bit.")
                for expr in g["update"]:
                    Programs._check_expr(expr, declared_bits[g["src"]])
        else:
            self._base(data, data.get("objects"), limits)
            equations = data.get("equations", [])
            require(isinstance(equations, list), "equations must be a list.")
            for eq in equations:
                require(isinstance(eq, dict) and eq.get("src") in self.objects
                        and isinstance(eq.get("left"), list) and isinstance(eq.get("right"), list),
                        "Each equation needs src, left, and right.")
                require(self.word_target(eq["src"], eq["left"]) == self.word_target(eq["src"], eq["right"]),
                        "Equation paths must be parallel.")

    def route(self, src, dst, via=None):
        require(src in self.objects and dst in self.objects
                and (via is None or via in self.objects),
                "Route endpoints and waypoint must be declared native interfaces.", "invalid_query")
        first = src, via is None or src == via
        distance, parent, queue = {first: 0}, {}, deque([first])
        while queue:
            node = queue.popleft()
            for name in self.outgoing[node[0]]:
                target_type = self.generators[name]["dst"]
                target = target_type, node[1] or target_type == via
                if target not in distance:
                    within(len(distance) + 1, self.limits["max_route_states"], "route-search states")
                    distance[target] = distance[node] + 1
                    parent[target] = node, name
                    queue.append(target)
        nodes = list(distance)
        ids = {node: i for i, node in enumerate(nodes)}
        target = (dst, True)
        reachable = target in distance
        route_nodes = []
        if reachable:
            node = target
            while True:
                route_nodes.append(node)
                if node == first:
                    break
                node = parent[node][0]
            route_nodes.reverse()
        word = [parent[node][1] for node in route_nodes[1:]]
        result = {"schema": "native-route-1",
                  "src": src, "dst": dst, "via": via,
                  "status": "reachable" if reachable else "unreachable",
                  "length": distance[target] if reachable else None,
                  "word": word, "route": [ids[node] for node in route_nodes],
                  "records": [{"object": node[0], "visited": node[1],
                               "distance": distance[node],
                               "parent": None if node == first else ids[parent[node][0]],
                               "generator": None if node == first else parent[node][1]}
                              for node in nodes],
                  "certificate": "Closed reachable set with native predecessor edges and shortest-distance inequalities.",
                  "equality_analysis": "Not required: no function-category closure or equation-convergence check was performed."}
        verify_route(self.data, result, self.limits)
        return result


def route(source_data, src, dst, via=None, limits=None):
    return GraphOnly(source_data, limits).route(src, dst, via)


def graph_plan(source_data, limits=None):
    return GraphOnly(source_data, limits).plan("witness")


def verify_route(source_data, certificate, limits=None):
    graph = GraphOnly(source_data, limits)
    require(isinstance(certificate, dict) and certificate.get("schema") == "native-route-1",
            "Unknown route evidence format.", "invalid_certificate")
    src, dst, via = certificate.get("src"), certificate.get("dst"), certificate.get("via")
    require(src in graph.objects and dst in graph.objects and (via is None or via in graph.objects),
            "Invalid route query.", "invalid_certificate")
    first = src, via is None or src == via
    records = certificate.get("records")
    require(isinstance(records, list), "Missing route-search records.", "invalid_certificate")
    nodes, index = [], {}
    for i, record in enumerate(records):
        require(isinstance(record, dict) and record.get("object") in graph.objects
                and type(record.get("visited")) is bool
                and type(record.get("distance")) is int and record["distance"] >= 0,
                "Invalid reached-state record.", "invalid_certificate")
        node = record["object"], record["visited"]
        require(node not in index, "Duplicate reached-state record.", "invalid_certificate")
        index[node] = i
        nodes.append(node)
    require(first in index, "Reachable-set certificate omits its start.", "invalid_certificate")
    for i, node in enumerate(nodes):
        record = records[i]
        if node == first:
            require(record["distance"] == 0 and record.get("parent") is None
                    and record.get("generator") is None,
                    "Invalid starting record.", "invalid_certificate")
        else:
            p, name = record.get("parent"), record.get("generator")
            require(type(p) is int and 0 <= p < len(nodes) and isinstance(name, str)
                    and name in graph.generators,
                    "Invalid native predecessor.", "invalid_certificate")
            predecessor, g = nodes[p], graph.generators[name]
            require(g["src"] == predecessor[0] and g["dst"] == node[0]
                    and node[1] == (predecessor[1] or node[0] == via)
                    and record["distance"] == records[p]["distance"] + 1,
                    "Predecessor edge, waypoint state, or distance is incorrect.", "invalid_certificate")
        for name in graph.outgoing[node[0]]:
            target_type = graph.generators[name]["dst"]
            target = target_type, node[1] or target_type == via
            require(target in index, "Recorded reachable set is not closed.", "invalid_certificate")
            require(records[index[target]]["distance"] <= record["distance"] + 1,
                    "An enabled edge violates the shortest-distance labels.", "invalid_certificate")
    target = dst, True
    reachable = target in index
    answer = records[index[target]]["distance"] if reachable else None
    require((certificate.get("length") is None or type(certificate.get("length")) is int)
            and certificate.get("status") == ("reachable" if reachable else "unreachable")
            and certificate.get("length") == answer,
            "Incorrect reachability or shortest-length answer.", "invalid_certificate")
    route_ids, word = certificate.get("route"), certificate.get("word")
    require(isinstance(route_ids, list) and isinstance(word, list)
            and all(type(i) is int and 0 <= i < len(nodes) for i in route_ids),
            "Invalid route witness.", "invalid_certificate")
    if not reachable:
        require(not route_ids and not word, "An absent target cannot have a path witness.", "invalid_certificate")
    else:
        require(route_ids and nodes[route_ids[0]] == first and nodes[route_ids[-1]] == target
                and len(route_ids) - 1 == answer and len(word) == answer,
                "Route endpoints or length are wrong.", "invalid_certificate")
        for previous, current, name in zip(route_ids, route_ids[1:], word):
            require(records[current]["parent"] == previous and records[current]["generator"] == name,
                    "Route does not follow its stated native predecessor word.", "invalid_certificate")
        require(graph.word_target(src, word) == dst, "Native word has the wrong final interface.", "invalid_certificate")
    return True


def Source(data, limits=None):
    require(isinstance(data, dict), "A native source must be a JSON object.")
    if data.get("kind") == "programs":
        return Programs(data, limits)
    if data.get("kind") == "presentation":
        return Presentation(data, limits)
    raise NativeError("invalid_source", "kind must be 'programs' or 'presentation'.")


def verify_comparison(source_data, result, limits=None):
    """Rebuild native rules and check the actual proof/counterexample, not stats."""
    source = Source(source_data, limits)
    require(isinstance(result, dict),
            "Expected comparison evidence.", "invalid_certificate")
    src, left, right = result.get("src"), result.get("left"), result.get("right")
    for side, word in (("left", left), ("right", right)):
        proof = result.get(side + "_proof")
        require(isinstance(proof, dict) and proof.get("src") == src and proof.get("input") == word,
                "Comparison proof has the wrong input.", "invalid_certificate")
        source.verify_normalization(proof)
        require(result.get(side + "_normal_form") == proof["normal_form"]
                and result.get(side + "_target") == proof["dst"],
                "Comparison summary disagrees with its proof.", "invalid_certificate")
    if isinstance(source, Programs):
        lt, lv = source.evaluate(src, left)
        rt, rv = source.evaluate(src, right)
        equal = lt == rt and lv == rv
    else:
        equal = (result["left_target"] == result["right_target"]
                 and result["left_normal_form"] == result["right_normal_form"])
    require(type(result.get("equal")) is bool and result["equal"] == equal
            and result.get("status") == ("equal" if equal else "different"),
            "Incorrect comparison answer.", "invalid_certificate")
    certificate = result.get("certificate", {})
    if equal:
        require(certificate.get("kind") == "common_normal_form"
                and certificate.get("word") == result["left_normal_form"],
                "Invalid equality witness.", "invalid_certificate")
    elif result["left_target"] != result["right_target"]:
        require(certificate.get("kind") == "different_target_types"
                and certificate.get("left") == result["left_target"]
                and certificate.get("right") == result["right_target"],
                "Incorrect type-separation witness.", "invalid_certificate")
    elif isinstance(source, Programs):
        probe = certificate.get("input")
        require(certificate.get("kind") == "valuation_counterexample"
                and type(probe) is int and 0 <= probe < len(lv) and lv[probe] != rv[probe],
                "Invalid native valuation counterexample.", "invalid_certificate")
        require(certificate.get("left_output") == lv[probe] and certificate.get("right_output") == rv[probe]
                and certificate.get("input_bits") == bits(probe, source.bits[src])
                and certificate.get("left_bits") == bits(lv[probe], source.bits[lt])
                and certificate.get("right_bits") == bits(rv[probe], source.bits[rt])
                and certificate.get("left_trace") == source.trace(src, left, probe)
                and certificate.get("right_trace") == source.trace(src, right, probe),
                "Counterexample values or native traces are incorrect.", "invalid_certificate")
    else:
        require(certificate.get("kind") == "distinct_normal_forms"
                and certificate.get("left") == result["left_normal_form"]
                and certificate.get("right") == result["right_normal_form"],
                "Invalid normal-form separation witness.", "invalid_certificate")
    return True
