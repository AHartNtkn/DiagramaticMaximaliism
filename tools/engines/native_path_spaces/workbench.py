"""Compile placements and read a shortest route under native prerequisite laws."""
import argparse
import json
from pathlib import Path

from paths import Source, verify_certificate


def solve(source_data, start_bits, goal_bits, via_bits):
    source = Source(source_data)
    start, goal = map(source.parse, (start_bits, goal_bits))
    via = source.parse(via_bits) if via_bits is not None else None
    if source.forbidden:
        return source.search(start, goal, via)
    route = source.native_route(start, goal if via is None else via)
    if via is not None:
        route.extend(source.native_route(via, goal)[1:])
    return {
        "schema": "path-serialization.v1", "source": source_data, "start": start_bits,
        "goal": goal_bits, "via": via_bits, "answer": len(route) - 1,
        "route": [source.bits(state) for state in route],
        "coordinate_chains": [[source.events[i] for i in group] for group in source.chains()],
    }


def check(source_data, certificate, query):
    if certificate["schema"] == "path-search.v1":
        return verify_certificate(certificate, source_data, {**query, "prefix": [query["start"]]})
    if certificate["schema"] != "path-serialization.v1" or certificate["source"] != source_data:
        raise ValueError("Unknown certificate or different native specification")
    if any(certificate[key] != value for key, value in query.items()):
        raise ValueError("The route answers a different query")
    source = Source(source_data)
    if source.forbidden:
        raise ValueError("Direct serialization requires history-independent moves")
    route = [source.parse(bits) for bits in certificate["route"]]
    start, goal = map(source.parse, (query["start"], query["goal"]))
    via = goal if query["via"] is None else source.parse(query["via"])
    minimum = (start ^ via).bit_count() + (via ^ goal).bit_count()
    if not (source.replay(route)["legal"] and route[0] == start and route[-1] == goal
            and via in route and len(route) - 1 == minimum and certificate["answer"] == minimum):
        raise ValueError("Route fails a native step, waypoint, endpoint or distance bound")
    chains = certificate["coordinate_chains"]
    events = [event for chain in chains for event in chain]
    if len(events) != source.n or set(events) != set(source.events) or len(chains) != len(source.chains()):
        raise ValueError("Coordinates must form a minimum chain partition of the native events")
    for chain in chains:
        if any(not (source.pre[source.index[b]] >> source.index[a] & 1) for a, b in zip(chain, chain[1:])):
            raise ValueError("Consecutive events in a coordinate must respect a prerequisite")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("build", "check"):
        child = sub.add_parser(command)
        child.add_argument("source", type=Path)
        child.add_argument("certificate", type=Path)
        child.add_argument("--start", required=True)
        child.add_argument("--goal", required=True)
        child.add_argument("--via")
        if command == "build":
            child.add_argument("--html", type=Path)
    args = parser.parse_args()
    query = {"start": args.start, "goal": args.goal, "via": args.via}
    try:
        data = json.loads(args.source.read_text())
        if args.command == "build":
            certificate = solve(data, args.start, args.goal, args.via)
            check(data, certificate, query)
            args.certificate.write_text(json.dumps(certificate, indent=2) + "\n")
            if args.html:
                initial = json.dumps({"source": data, **query}).replace("<", "\\u003c")
                template = Path(__file__).with_name("explorer.html").read_text()
                args.html.write_text(template.replace("SOURCE_AND_QUERY", initial))
        else:
            certificate = json.loads(args.certificate.read_text())
            check(data, certificate, query)
        answer = certificate["answer"]
        print("Unreachable under these rules" if answer is None else f"Shortest route: {answer} moves")
    except (KeyError, TypeError, ValueError, IndexError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
