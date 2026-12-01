#!/usr/bin/env python3
"""Complete exact synthesis for finite rational two-player games.

Normal games: Nash support polytopes, CE vertices, best-response regions,
mixed-strategy strict-domination certificates and exact welfare separation.
Trees: perfect-recall validation, realization-plan quotient, complete pure
subgame-perfect equilibria, and all pure backward-induction continuations.
"""
import argparse
import copy
import json
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

from exact import affine_dimension, dot, encode, scalar, unique_sorted, vertices


def _subsets(n):
    return [list(subset) for size in range(1, n + 1)
            for subset in combinations(range(n), size)]


def _simplex(n):
    return [([F(1)] * n, F(1))], [([F(i == j) for j in range(n)], F(0))
                                 for i in range(n)]


def _expand(points, support, n):
    answer = []
    for point in points:
        full = [F(0)] * n
        for index, value in zip(support, point):
            full[index] = value
        answer.append(full)
    return unique_sorted(answer)


def _full_support(points):
    return bool(points) and all(any(point[k] > 0 for point in points)
                                for k in range(len(points[0])))


def _pure(A, B):
    m, n = len(A), len(A[0])
    return [[i, j] for i in range(m) for j in range(n)
            if all(A[i][j] >= A[k][j] for k in range(m))
            and all(B[i][j] >= B[i][k] for k in range(n))]


def _payoffs(A, B, x, y):
    return [sum((x[i] * y[j] * M[i][j]
                 for i in range(len(x)) for j in range(len(y))), F(0))
            for M in (A, B)]


def _profile(A, B, x, y):
    return {"x": x, "y": y, "payoffs": _payoffs(A, B, x, y),
            "joint": [a * b for a in x for b in y]}


def _in_support_cell(A, B, cell, x, y):
    I, J = cell["I"], cell["J"]
    if any(value != 0 for i, value in enumerate(x) if i not in I):
        return False
    if any(value != 0 for j, value in enumerate(y) if j not in J):
        return False
    row_values = [dot(row, y) for row in A]
    column_values = [sum((x[i] * B[i][j] for i in range(len(x))), F(0))
                     for j in range(len(y))]
    return (all(row_values[i] == max(row_values) for i in I)
            and all(column_values[j] == max(column_values) for j in J))


def _nash(A, B):
    m, n = len(A), len(A[0])
    cells = []
    for I in _subsets(m):
        for J in _subsets(n):
            xe, xi = _simplex(len(I))
            xe.extend(([B[i][j] - B[i][J[0]] for i in I], F(0)) for j in J[1:])
            xi.extend(([B[i][J[0]] - B[i][j] for i in I], F(0))
                      for j in range(n) if j not in J)
            xv = vertices(len(I), xe, xi)
            if not _full_support(xv):
                continue
            ye, yi = _simplex(len(J))
            ye.extend(([A[i][j] - A[I[0]][j] for j in J], F(0)) for i in I[1:])
            yi.extend(([A[I[0]][j] - A[i][j] for j in J], F(0))
                      for i in range(m) if i not in I)
            yv = vertices(len(J), ye, yi)
            if not _full_support(yv):
                continue
            cells.append({"I": I, "J": J,
                          "x_vertices": _expand(xv, I, m),
                          "y_vertices": _expand(yv, J, n),
                          "dimension": affine_dimension(xv) + affine_dimension(yv)})
    if not cells:
        raise ArithmeticError("finite bimatrix game unexpectedly has no Nash support")
    positive = [cell for cell in cells if cell["dimension"] > 0]
    candidates = unique_sorted([cell["x_vertices"][0] + cell["y_vertices"][0]
                                for cell in cells if cell["dimension"] == 0])
    isolated = [_profile(A, B, point[:m], point[m:]) for point in candidates
                if not any(_in_support_cell(A, B, cell, point[:m], point[m:])
                           for cell in positive)]
    return {"cells": cells, "isolated": isolated, "pure": _pure(A, B),
            "cardinality": "continuum" if positive else len(candidates),
            "support_pairs": [[cell["I"], cell["J"]] for cell in cells]}


def _ce(A, B):
    m, n = len(A), len(A[0])
    d = m * n
    eqs, nonnegative = _simplex(d)
    inequalities = [a for a, _ in nonnegative]
    for i in range(m):
        for other in range(m):
            if i == other:
                continue
            row = [F(0)] * d
            for j in range(n):
                row[i * n + j] = A[i][j] - A[other][j]
            inequalities.append(row)
    for j in range(n):
        for other in range(n):
            if j == other:
                continue
            row = [F(0)] * d
            for i in range(m):
                row[i * n + j] = B[i][j] - B[i][other]
            inequalities.append(row)
    points = vertices(d, eqs, [(a, F(0)) for a in inequalities])
    if not points:
        raise ArithmeticError("finite bimatrix game unexpectedly has no CE vertex")
    return {"inequalities": inequalities, "vertices": points,
            "dimension": affine_dimension(points)}


def _envelopes(A, B):
    m, n = len(A), len(A[0])
    row, column = [], []
    for i in range(m):
        eqs, ineqs = _simplex(n)
        ineqs.extend(([A[i][j] - A[k][j] for j in range(n)], F(0))
                     for k in range(m) if k != i)
        row.append({"strategy": i, "vertices": vertices(n, eqs, ineqs)})
    for j in range(n):
        eqs, ineqs = _simplex(m)
        ineqs.extend(([B[i][j] - B[i][k] for i in range(m)], F(0))
                     for k in range(n) if k != j)
        column.append({"strategy": j, "vertices": vertices(m, eqs, ineqs)})
    return {"row": row, "column": column}


def _domination(A, B):
    answer = []
    for player, M in enumerate((A, [list(col) for col in zip(*B)])):
        own, other = len(M), len(M[0])
        for target in range(own):
            gains = [[M[k][j] - M[target][j] for j in range(other)]
                     for k in range(own)]
            bound = max(abs(value) for row in gains for value in row)
            if bound == 0:
                continue
            # The target itself permits margin zero. Bound the margin below
            # by -bound and above by bound to make a compact exact LP.
            eqs = [([F(1)] * own + [F(0)], F(1))]
            ineqs = [([F(i == k) for i in range(own)] + [F(0)], F(0))
                      for k in range(own)]
            ineqs.extend(([gains[k][j] for k in range(own)] + [F(-1)], F(0))
                          for j in range(other))
            ineqs.extend([([F(0)] * own + [F(1)], -bound),
                          ([F(0)] * own + [F(-1)], -bound)])
            candidates = vertices(own + 1, eqs, ineqs)
            margin = max(point[-1] for point in candidates)
            if margin > 0:
                weights = min(point[:-1] for point in candidates if point[-1] == margin)
                answer.append({"player": player, "strategy": target,
                               "weights": weights, "margin": margin})
    return answer


def _welfare(A, B, nash, ce):
    m, n = len(A), len(A[0])
    social = [A[i][j] + B[i][j] for i in range(m) for j in range(n)]
    best_nash = max(dot(social, [a * b for a in x for b in y])
                    for cell in nash["cells"] for x in cell["x_vertices"]
                    for y in cell["y_vertices"])
    best_ce = max(dot(social, point) for point in ce["vertices"])
    gap = best_ce - best_nash
    witness = (next(point for point in ce["vertices"] if dot(social, point) == best_ce)
               if gap > 0 else None)
    return {"nash_max": best_nash, "ce_max": best_ce, "witness": witness, "gap": gap}


def solve_game(normal):
    """Return numerical exact certificates; encode() produces JSON scalars.

    Existing exact ordered-field scalars are preserved. This is the public
    entry point for the independently supplied algebraic parameter layer.
    """
    try:
        A = [[scalar(value) for value in row] for row in normal["A"]]
        B = [[scalar(value) for value in row] for row in normal["B"]]
    except (KeyError, TypeError, ZeroDivisionError) as exc:
        raise ValueError("malformed payoff matrices") from exc
    if not A or not A[0] or len(B) != len(A):
        raise ValueError("both players need nonempty rectangular payoff matrices")
    n = len(A[0])
    if any(len(row) != n for row in A + B):
        raise ValueError("payoff matrices have incompatible shapes")
    nash, ce = _nash(A, B), _ce(A, B)
    return {"nash": nash, "ce": ce, "envelopes": _envelopes(A, B),
            "domination": _domination(A, B), "welfare": _welfare(A, B, nash, ce)}


def _label(value, description):
    if not isinstance(value, str):
        raise ValueError(f"{description} must be an opaque string")
    return value


def _rational(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, F)):
        raise ValueError("payoffs and chance probabilities must be exact rational strings")
    try:
        return F(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational scalar") from exc


def _validate_players(spec):
    _label(spec.get("id"), "game id")
    players = spec.get("players")
    if not isinstance(players, list) or len(players) != 2:
        raise ValueError("only exactly two players are supported")
    for player in players:
        _label(player, "player label")
    return players


def _normal_input(spec):
    players = _validate_players(spec)
    strategies = spec.get("strategies")
    if not isinstance(strategies, list) or len(strategies) != 2:
        raise ValueError("two strategy-label lists are required")
    for actions in strategies:
        if not isinstance(actions, list) or not actions:
            raise ValueError("each player needs at least one strategy")
        for action in actions:
            _label(action, "strategy label")
        if len(set(actions)) != len(actions):
            raise ValueError("strategy labels must be distinct within each player")
    m, n = map(len, strategies)
    matrices = []
    for key in ("A", "B"):
        M = spec.get(key)
        if not isinstance(M, list) or len(M) != m or any(
                not isinstance(row, list) or len(row) != n for row in M):
            raise ValueError("payoff matrix dimensions disagree with strategy labels")
        matrices.append([[_rational(value) for value in row] for row in M])
    return {"players": players, "strategies": strategies, "A": matrices[0], "B": matrices[1]}


class _Tree:
    def __init__(self, spec):
        self.players = _validate_players(spec)
        raw_nodes = spec.get("nodes")
        if not isinstance(raw_nodes, list) or not raw_nodes:
            raise ValueError("tree needs a nonempty node list")
        self.nodes, self.infos = {}, {}
        for node in raw_nodes:
            if not isinstance(node, dict):
                raise ValueError("tree nodes must be records")
            key = _label(node.get("id"), "node id")
            if key in self.nodes:
                raise ValueError("duplicate tree node id")
            self.nodes[key] = node
        self.root = _label(spec.get("root"), "root node id")
        if self.root not in self.nodes:
            raise ValueError("tree root is absent")
        self.children, self.payoffs, self.chance, self.actions = {}, {}, {}, {}
        self.node_info = {}
        for key, node in self.nodes.items():
            flags = ["payoffs" in node, "chance" in node,
                     any(field in node for field in ("player", "info", "edges"))]
            if sum(flags) != 1:
                raise ValueError("node must be exactly terminal, chance or decision")
            if flags[0]:
                p = node["payoffs"]
                if not isinstance(p, list) or len(p) != 2:
                    raise ValueError("terminal needs exactly two rational payoffs")
                self.payoffs[key] = [_rational(value) for value in p]
                self.children[key] = []
            elif flags[1]:
                edges = node["chance"]
                if not isinstance(edges, list) or not edges or any(not isinstance(e, dict) for e in edges):
                    raise ValueError("chance node needs a nonempty edge list")
                probabilities = [_rational(edge.get("prob")) for edge in edges]
                if any(p < 0 for p in probabilities) or sum(probabilities) != 1:
                    raise ValueError("chance probabilities must be nonnegative and sum exactly to one")
                self.children[key] = [_label(edge.get("to"), "edge target") for edge in edges]
                self.chance[key] = probabilities
            else:
                player = node.get("player")
                if type(player) is not int or player not in (0, 1):
                    raise ValueError("decision owner must be player index zero or one")
                info = _label(node.get("info"), "information-set id")
                edges = node.get("edges")
                if not isinstance(edges, list) or not edges or any(not isinstance(e, dict) for e in edges):
                    raise ValueError("decision node needs a nonempty edge list")
                actions = [_label(edge.get("action"), "action label") for edge in edges]
                if len(set(actions)) != len(actions):
                    raise ValueError("duplicate action at a decision node")
                children = [_label(edge.get("to"), "edge target") for edge in edges]
                self.children[key] = children
                self.actions[key] = dict(zip(actions, children))
                self.node_info[key] = info
                if info not in self.infos:
                    self.infos[info] = {"id": info, "player": player, "actions": actions,
                                        "nodes": [], "own_history": None}
                record = self.infos[info]
                if record["player"] != player or set(record["actions"]) != set(actions):
                    raise ValueError("information-set nodes have incompatible owners or actions")
                record["nodes"].append(key)
        indegree = {key: 0 for key in self.nodes}
        for children in self.children.values():
            for child in children:
                if child not in self.nodes:
                    raise ValueError("edge target is absent from the node list")
                indegree[child] += 1
        if indegree[self.root] != 0 or any(indegree[key] != 1 for key in self.nodes if key != self.root):
            raise ValueError("node incidence is not a rooted tree")
        self.preorder = []
        visited = set()
        stack = [(self.root, ((), ()))]
        while stack:
            key, histories = stack.pop()
            if key in visited:
                raise ValueError("cycle or repeated node in tree")
            visited.add(key)
            self.preorder.append(key)
            if key in self.node_info:
                info = self.node_info[key]
                record = self.infos[info]
                player = record["player"]
                own = histories[player]
                if any(previous == info for previous, _ in own):
                    raise ValueError("absentminded information set is unsupported")
                if record["own_history"] is None:
                    record["own_history"] = [list(pair) for pair in own]
                elif record["own_history"] != [list(pair) for pair in own]:
                    raise ValueError("information partition violates perfect recall")
                for action, child in reversed(list(self.actions[key].items())):
                    extended = list(histories)
                    extended[player] = own + ((info, action),)
                    stack.append((child, tuple(extended)))
            else:
                stack.extend((child, histories) for child in reversed(self.children[key]))
        if len(visited) != len(self.nodes):
            raise ValueError("tree has unreachable or disconnected nodes")
        self.postorder = list(reversed(self.preorder))
        self.descendants = {}
        for key in self.postorder:
            desc = {key}
            for child in self.children[key]:
                desc.update(self.descendants[child])
            self.descendants[key] = desc
        self.terminals = [key for key in self.nodes if key in self.payoffs]
        self.terminal_index = {key: i for i, key in enumerate(self.terminals)}
        self.own_infos = [[info for info, record in self.infos.items() if record["player"] == p]
                          for p in (0, 1)]
        self.full_plans = self.plans(self.own_infos)
        self.full_index = [{tuple(plan): i for i, plan in enumerate(plans)}
                           for plans in self.full_plans]

    def plans(self, own_infos):
        return [[list(plan) for plan in product(*(self.infos[info]["actions"] for info in infos))]
                for infos in own_infos]

    def choices(self, plans, own_infos=None):
        own_infos = self.own_infos if own_infos is None else own_infos
        return {info: action for infos, plan in zip(own_infos, plans)
                for info, action in zip(infos, plan)}

    def evaluate(self, start, choices, distributions=False):
        values, laws = {}, {}
        for key in self.postorder:
            if key not in self.descendants[start]:
                continue
            if key in self.payoffs:
                values[key] = self.payoffs[key]
                if distributions:
                    laws[key] = [F(key == terminal) for terminal in self.terminals]
            elif key in self.chance:
                children, probs = self.children[key], self.chance[key]
                values[key] = [sum((p * values[child][k] for child, p in zip(children, probs)), F(0))
                               for k in (0, 1)]
                if distributions:
                    laws[key] = [sum((p * laws[child][k] for child, p in zip(children, probs)), F(0))
                                 for k in range(len(self.terminals))]
            else:
                action = choices[self.node_info[key]]
                child = self.actions[key][action]
                values[key] = values[child]
                if distributions:
                    laws[key] = laws[child]
        return (values[start], laws[start]) if distributions else values[start]

    def quotient(self):
        keys, classes, full_to_reduced = [[], []], [[], []], [[], []]
        for player in (0, 1):
            lookup = {}
            infos = self.own_infos[player]
            for index, plan in enumerate(self.full_plans[player]):
                choices = dict(zip(infos, plan))
                key = tuple((info, choices[info]) for info in infos
                            if all(choices[previous] == action
                                   for previous, action in self.infos[info]["own_history"]))
                keys[player].append([list(pair) for pair in key])
                if key not in lookup:
                    lookup[key] = len(classes[player])
                    classes[player].append([])
                reduced = lookup[key]
                classes[player][reduced].append(index)
                full_to_reduced[player].append(reduced)
        return keys, classes, full_to_reduced

    def subgame_roots(self):
        roots = []
        for key in self.nodes:
            if key != self.root and key in self.payoffs:
                continue
            if key in self.node_info and len(self.infos[self.node_info[key]]["nodes"]) != 1:
                continue
            desc = self.descendants[key]
            if all(not any(node in desc for node in record["nodes"])
                   or all(node in desc for node in record["nodes"])
                   for record in self.infos.values()):
                roots.append(key)
        return roots

    def backward_induction(self):
        continuations = {}
        for key in self.postorder:
            if key in self.payoffs:
                continuations[key] = [({}, self.payoffs[key])]
                continue
            children = self.children[key]
            candidates = []
            for selected in product(*(continuations[child] for child in children)):
                choices = {}
                for child_choices, _ in selected:
                    choices.update(child_choices)
                if key in self.chance:
                    value = [sum((p * selected[i][1][k] for i, p in enumerate(self.chance[key])), F(0))
                             for k in (0, 1)]
                    candidates.append((choices, value))
                else:
                    info = self.node_info[key]
                    player = self.infos[info]["player"]
                    maximum = max(value[player] for _, value in selected)
                    for i, action in enumerate(self.actions[key]):
                        value = selected[i][1]
                        if value[player] == maximum:
                            candidates.append(({**choices, info: action}, value))
            continuations[key] = candidates
        result = []
        for choices, _ in continuations[self.root]:
            result.append([self.full_index[p][tuple(choices[info] for info in self.own_infos[p])]
                           for p in (0, 1)])
        return unique_sorted(result)

    def subgame_perfect(self, roots, full_to_reduced):
        records, memberships = [], []
        for root in roots:
            desc = self.descendants[root]
            infos = [info for info, record in self.infos.items() if record["nodes"][0] in desc]
            own_infos = [[info for info in infos if self.infos[info]["player"] == p] for p in (0, 1)]
            plans = self.plans(own_infos)
            A, B = [], []
            for left in plans[0]:
                arow, brow = [], []
                for right in plans[1]:
                    value = self.evaluate(root, self.choices((left, right), own_infos))
                    arow.append(value[0]); brow.append(value[1])
                A.append(arow); B.append(brow)
            pure = _pure(A, B)
            records.append({"root": root, "information_sets": infos, "full_plans": plans,
                            "A": A, "B": B, "pure": pure})
            local_index = [{tuple(plan): i for i, plan in enumerate(p)} for p in plans]
            restrictions = []
            for player in (0, 1):
                positions = [self.own_infos[player].index(info) for info in own_infos[player]]
                restrictions.append([local_index[player][tuple(plan[k] for k in positions)]
                                     for plan in self.full_plans[player]])
            memberships.append((restrictions, {tuple(pair) for pair in pure}))
        pure_full = [[i, j] for i in range(len(self.full_plans[0]))
                     for j in range(len(self.full_plans[1]))
                     if all((restriction[0][i], restriction[1][j]) in pairs
                            for restriction, pairs in memberships)]
        perfect_information = all(len(record["nodes"]) == 1 for record in self.infos.values())
        induction = self.backward_induction() if perfect_information else None
        if induction is not None and induction != pure_full:
            raise ArithmeticError("backward induction and subgame deviation checks disagree")
        all_nash = len(roots) == 1
        return {"pure_full": pure_full,
                "pure_reduced": unique_sorted([[full_to_reduced[0][i], full_to_reduced[1][j]]
                                                for i, j in pure_full]),
                "subgames": records, "perfect_information": perfect_information,
                "backward_induction": {"pure_full": induction} if induction is not None else None,
                "all_nash_certified_spe": all_nash,
                "mixed_scope": ("all Nash equilibria are SPE because there are no proper nonterminal subgames"
                                if all_nash else "complete pure SPE; mixed SPE not enumerated")}


def _tree_input(spec):
    tree = _Tree(spec)
    keys, classes, full_to_reduced = tree.quotient()
    A, B, distributions = [], [], []
    for left_class in classes[0]:
        left = tree.full_plans[0][left_class[0]]
        arow, brow, drow = [], [], []
        for right_class in classes[1]:
            right = tree.full_plans[1][right_class[0]]
            values, law = tree.evaluate(tree.root, tree.choices((left, right)), True)
            arow.append(values[0]); brow.append(values[1]); drow.append(law)
        A.append(arow); B.append(brow); distributions.append(drow)
    normal = {"players": tree.players,
              "strategies": [[f"r{i}" for i in range(len(classes[0]))],
                             [f"c{j}" for j in range(len(classes[1]))]], "A": A, "B": B}
    roots = tree.subgame_roots()
    reduction = {"information_sets": list(tree.infos.values()), "full_plans": tree.full_plans,
                 "realization_keys": keys, "classes": classes, "full_to_reduced": full_to_reduced,
                 "terminals": tree.terminals, "terminal_distributions": distributions,
                 "subgame_roots": roots}
    return normal, reduction, tree.subgame_perfect(roots, full_to_reduced)


def synthesize(spec):
    if not isinstance(spec, dict):
        raise ValueError("game specification must be a JSON object")
    if spec.get("kind") == "normal":
        normal = _normal_input(spec)
        reduction, spe = None, None
    elif spec.get("kind") == "tree":
        normal, reduction, spe = _tree_input(spec)
    else:
        raise ValueError("unsupported game kind; expected normal or tree")
    result = {"schema": "q66/1", "input": copy.deepcopy(spec), "normal": normal,
              "reduction": reduction, **solve_game(normal), "spe": spe}
    return encode(result)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args(argv)
    try:
        result = synthesize(json.loads(args.input.read_text(encoding="utf-8")))
    except (ValueError, ArithmeticError) as exc:
        parser.exit(2, f"invalid or unsupported game: {exc}\n")
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
