"""Check every replay frame against the source equations and proposed commitments."""
import argparse
import json
from pathlib import Path

from build import SIDES, compile_source, read_action
from flow import UnsupportedEquations


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def check_refusal(net, cert, lower, upper):
    require(same(cert["lower"], lower) and same(cert["upper"], upper), "Different proposed intervals")
    vertices = cert["vertices"]
    require(all(type(v) is int and 0 <= v < len(net.b) for v in vertices)
            and len(set(vertices)) == len(vertices), "Unknown or duplicate cut vertex")
    chosen = set(vertices)
    balance = sum(net.b[v] for v in chosen)
    floor = 0
    if cert["reason"] == "interval":
        require(not chosen and any(a > b for a, b in zip(lower, upper)), "No empty interval")
    elif cert["reason"] == "total_balance":
        require(len(chosen) == len(net.b) and balance != 0, "No total-balance contradiction")
    elif cert["reason"] == "cut":
        require(all(a <= b for a, b in zip(lower, upper)), "Cut needs ordered intervals")
        for i, edge in enumerate(net.edges):
            if edge.head in chosen and edge.tail not in chosen:
                floor += lower[i]
            if edge.tail in chosen and edge.head not in chosen:
                floor -= upper[i]
        require(floor > balance, "No cut contradiction")
    else:
        raise ValueError("Unknown refusal kind")
    require(same(cert["balance"], balance) and same(cert["required_minimum"], floor), "Incorrect cut values")


def can_reach(arcs, start, end):
    reached, pending = {start}, [start]
    while pending:
        vertex = pending.pop()
        if vertex == end:
            return True
        for other in arcs[vertex]:
            if other not in reached:
                reached.add(other)
                pending.append(other)
    return False


def check_frame(source, net, frame, active):
    lo, hi = list(net.lower), list(net.upper)
    for rec in active.values():
        e, value = rec["edge"], rec["threshold"]
        if rec["side"] == "lower":
            lo[e] = max(lo[e], value)
        else:
            hi[e] = min(hi[e], value)
    require(same(frame["assertions"], list(active.values())), "Different visible assertions")
    require(same(frame["lower"], lo) and same(frame["upper"], hi), "Different effective bounds")
    require(frame["finished"] is (lo == hi), "Incorrect finished status")
    x = frame["witness"]
    require(len(x) == len(net.edges) and all(type(v) is int and a <= v <= b
            for a, v, b in zip(lo, x, hi)), "Provisional value violates its intervals")
    totals = dict.fromkeys(source["balances"], 0)
    for value, quantity in zip(x, source["quantities"].values()):
        for row, coeff in quantity["terms"].items():
            totals[row] += coeff * value
    require(totals == source["balances"], "Provisional value violates an original equation")
    arcs = [[] for _ in net.vertices]
    for i, e in enumerate(net.edges):
        if x[i] < hi[i]:
            arcs[e.tail].append(e.head)
        if lo[i] < x[i]:
            arcs[e.head].append(e.tail)
    for op in SIDES:
        exact = []
        for i, e in enumerate(net.edges):
            if lo[i] == hi[i]:
                exact.append(False)
            elif op == "raise_min":
                exact.append(x[i] > lo[i] or can_reach(arcs, e.head, e.tail))
            else:
                exact.append(x[i] < hi[i] or can_reach(arcs, e.tail, e.head))
        require(same(frame[op], exact), "Menu disagrees with residual reachability")


def verify(source, report):
    result = compile_source(source)
    if isinstance(result, UnsupportedEquations):
        require(report == {"status": "unsupported", "reason": result.reason}, "Incorrect unsupported verdict")
        return
    net = result.network
    require(same(report["row_signs"], result.row_signs), "Different orientation")
    schema = report["schema"]
    junctions = [{"vertex": name, "balance": b} for name, b in zip(net.vertices, net.b)]
    channels = [{"edge": e.name, "minus_port": net.vertices[e.tail], "plus_port": net.vertices[e.head],
                 "source_interval": [e.lower, e.upper]} for e in net.edges]
    require(same(schema, {"junctions": junctions, "channels": channels,
                          "commitments": ["raise the lower endpoint by one", "lower the upper endpoint by one"],
                          "completion_rule": "each channel interval is a singleton and Bx=b"}),
            "Legend does not represent the source")
    if report["status"] == "infeasible":
        check_refusal(net, report["certificate"], net.lower, net.upper)
        return
    require(report["status"] == "ready", "Unexpected status")
    frames, events, actions = report["frames"], report["events"], source.get("actions", [])
    require(len(events) == len(actions) == len(frames)-1, "Wrong number of events")
    names = tuple(e.name for e in net.edges)
    active = {}
    next_id = 1
    check_frame(source, net, frames[0], active)
    for idx, action in enumerate(actions):
        before, after, event = frames[idx], frames[idx+1], events[idx]
        op, target = read_action(action, names)
        if op == "retract":
            require(target in active and same(event, {"status": "retracted", "id": target}), "Invalid retraction")
            del active[target]
            require(same(after["witness"], before["witness"]), "Retraction changed the provisional example")
        elif before[op][target]:
            require(same(event, {"status": "accepted", "id": next_id}), "Unexpected refusal or assertion id")
            side = SIDES[op]
            value = before[side][target] + (1 if op == "raise_min" else -1)
            active[next_id] = {"id": next_id, "edge": target, "side": side, "threshold": value}
            next_id += 1
        else:
            require(event["status"] == "refused" and same(before, after), "Refused move changed the drawing")
            lo, hi = before["lower"].copy(), before["upper"].copy()
            if op == "raise_min":
                lo[target] += 1
            else:
                hi[target] -= 1
            check_refusal(net, event["certificate"], lo, hi)
        check_frame(source, net, after, active)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    verify(json.loads(args.source.read_text()), report)
    print(json.dumps({"verified": True, "status": report["status"], "frames": len(report.get("frames", []))}))
