#!/usr/bin/env python3
"""Exact schedule diagrams, visible-label readback, and native schedule controls.

Python 3 standard library only. No acceptance rule is assumed or computed.
Validation and trace equations follow the supplied public/native.py and native spec.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
WIDTH, LEFT, PLOT_LEFT, PLOT_WIDTH = 1600, 64, 440, 1096
INK, MUTED, BLUE, ORANGE, GRID = "#142c3f", "#53697b", "#147d92", "#bd5a17", "#cbd8df"


def reject_constant(value):
    raise ValueError("invalid JSON numeric constant: " + value)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + repr(key))
        result[key] = value
    return result


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def json_text(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


def validate_case(case):
    if not isinstance(case, dict) or set(case) != {"case_id", "jobs"}:
        raise ValueError("batch keys must be exactly case_id and jobs")
    if not isinstance(case["case_id"], str) or not case["case_id"]:
        raise ValueError("case_id must be a nonempty string")
    if not isinstance(case["jobs"], list) or not case["jobs"]:
        raise ValueError("jobs must be a nonempty array")
    seen = set()
    for i, job in enumerate(case["jobs"]):
        if not isinstance(job, dict) or set(job) != {"id", "duration", "due"}:
            raise ValueError("job " + str(i) + " keys must be exactly id, duration, due")
        if not isinstance(job["id"], str) or not job["id"] or job["id"] in seen:
            raise ValueError("job IDs must be nonempty, distinct strings")
        seen.add(job["id"])
        if type(job["duration"]) is not int or job["duration"] <= 0:
            raise ValueError("duration must be a positive integer")
        if type(job["due"]) is not int or job["due"] < 0:
            raise ValueError("due must be a nonnegative integer")
    return case


def read_case(path):
    return validate_case(parse_json(Path(path).read_text(encoding="utf-8")))


def validate_order(case, order):
    validate_case(case)
    if not isinstance(order, list) or any(not isinstance(x, str) for x in order):
        raise ValueError("schedule must be an array of job-ID strings")
    ids = {job["id"] for job in case["jobs"]}
    if len(order) != len(ids) or set(order) != ids:
        raise ValueError("schedule must list each job ID exactly once")
    return order


def trace(case, order):
    validate_order(case, order)
    source = {job["id"]: (i, job) for i, job in enumerate(case["jobs"])}
    result, clock = [], 0
    for position, identity in enumerate(order):
        i, job = source[identity]
        finish = clock + job["duration"]
        result.append(dict(source_ordinal=i, run_position=position, id=identity,
                           duration=job["duration"], due=job["due"],
                           start=clock, finish=finish))
        clock = finish
    return result


def swap_adjacent(case, order, left):
    validate_order(case, order)
    if type(left) is not int or not 0 <= left < len(order) - 1:
        raise ValueError("left must identify two neighboring run positions")
    result = order.copy()
    result[left], result[left + 1] = result[left + 1], result[left]
    return result


def relation(finish, due):
    return "before" if finish < due else "equal" if finish == due else "after"


def comparison(case, first, second):
    a = {r["id"]: r for r in trace(case, first)}
    b = {r["id"]: r for r in trace(case, second)}
    return [dict(source_ordinal=i, id=j["id"],
                 start_a=a[j["id"]]["start"], finish_a=a[j["id"]]["finish"],
                 start_b=b[j["id"]]["start"], finish_b=b[j["id"]]["finish"],
                 delta_start=b[j["id"]]["start"]-a[j["id"]]["start"],
                 delta_finish=b[j["id"]]["finish"]-a[j["id"]]["finish"])
            for i, j in enumerate(case["jobs"])]


def element(parent, name, **attrs):
    return ET.SubElement(parent, "{" + NS + "}" + name,
                         {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def lines(value, chars):
    value = str(value)
    return [value[i:i+chars] for i in range(0, len(value), chars)] or [""]


def text(parent, x, y, value, size=17, fill=INK, chars=110, field=None, role=None):
    attrs = dict(x=x, y=y, fill=fill, font_size=size,
                 font_family="DejaVu Sans Mono, monospace")
    if field is not None:
        attrs["data_field"] = field
    if role is not None:
        attrs["data_role"] = role
    node = element(parent, "text", **attrs)
    for k, line in enumerate(lines(value, chars)):
        span = element(node, "tspan", x=x, dy=0 if k == 0 else size + 5)
        span.text = line
    return len(lines(value, chars)) * (size + 5)


def field(parent, x, y, key, value, chars=35):
    text(parent, x, y, key.replace("_", " "), 12, MUTED, chars=chars+4)
    return 17 + text(parent, x, y + 23, json_text(value), 17, chars=chars, field=key)


def line(parent, x1, y1, x2, y2, color=GRID, width=1):
    element(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width)


def title(parent, y, value):
    text(parent, LEFT, y, value, 26, chars=90)
    return y + 40


def clock_x(value, horizon):
    # Nearest whole SVG coordinate, with integer arithmetic throughout.
    return PLOT_LEFT + (2 * value * PLOT_WIDTH + horizon) // (2 * horizon)


def draw_schedule(root, y, case, order, schedule_name):
    rows = trace(case, order)
    group = element(root, "g", data_role="schedule", data_name=schedule_name)
    y = title(group, y, "Schedule " + schedule_name + " / run positions")
    horizon = max(sum(j["duration"] for j in case["jobs"]),
                  max(j["due"] for j in case["jobs"]))
    y += text(group, LEFT, y, "Clock span [0, " + str(horizon) + "]", 15, MUTED, chars=145) + 8
    line(group, PLOT_LEFT, y, PLOT_LEFT + PLOT_WIDTH, y, INK)
    for k in range(5):
        x = PLOT_LEFT + PLOT_WIDTH * k // 4
        line(group, x, y-4, x, y+4, INK)
    y += 20
    for row in rows:
        lane = element(group, "g", data_role="trace-row")
        id_height = field(lane, LEFT, y+10, "id", row["id"], 30)
        pheight = field(lane, LEFT, y+id_height+17, "run_position", row["run_position"], 13)
        field(lane, 230, y+id_height+17, "source_ordinal", row["source_ordinal"], 13)
        bar_y = y + 22
        line(lane, PLOT_LEFT, bar_y+10, PLOT_LEFT + PLOT_WIDTH, bar_y+10)
        xs, xf, xd = [clock_x(row[k], horizon) for k in ("start", "finish", "due")]
        element(lane, "rect", x=xs, y=bar_y, width=max(1, xf-xs), height=20,
                rx=3, fill=BLUE)
        line(lane, xd, bar_y-7, xd, bar_y+27, ORANGE, 3)
        numeric = ["start", "finish", "duration", "due"]
        heights = [field(lane, PLOT_LEFT+274*k, y+67, key, row[key], 23)
                   for k, key in enumerate(numeric)]
        lower = y + 67 + max(heights) + 12
        diff_height = field(lane, PLOT_LEFT, lower, "finish_minus_due",
                            row["finish"]-row["due"], 48)
        field(lane, PLOT_LEFT+600, lower, "finish_due_relation",
              relation(row["finish"], row["due"]), 32)
        height = max(id_height+pheight+40, lower-y+diff_height+22)
        line(lane, LEFT, y+height, WIDTH-LEFT, y+height)
        y += height + 18
    return y + 25


def draw_native(root, y, case):
    y = title(root, y, "Native source / original record ordinals")
    y += text(root, LEFT, y, "Every job record is printed below. Source order imposes no run order.",
              15, MUTED, chars=145) + 15
    for i, job in enumerate(case["jobs"]):
        row = element(root, "g", data_role="native-job")
        heights = [field(row, LEFT, y, "source_ordinal", i, 10),
                   field(row, 250, y, "id", job["id"], 42),
                   field(row, 760, y, "duration", job["duration"], 31),
                   field(row, 1150, y, "due", job["due"], 31)]
        height = max(heights) + 22
        line(row, LEFT, y+height, WIDTH-LEFT, y+height)
        y += height + 18
    return y + 25


def draw_comparison(root, y, case, first, second):
    y = title(root, y, "Identity-aligned changes / B minus A")
    y += text(root, LEFT, y, "Signed time differences describe these traces; they do not rank the schedules.",
              15, MUTED, chars=145) + 15
    for values in comparison(case, first, second):
        row = element(root, "g", data_role="comparison-row")
        height = max(field(row, LEFT, y, "source_ordinal", values["source_ordinal"], 11),
                     field(row, 250, y, "id", values["id"], 100)) + 20
        y += height
        for keys in [("start_a", "start_b", "delta_start"),
                     ("finish_a", "finish_b", "delta_finish")]:
            heights = [field(row, LEFT+490*k, y, key, values[key], 40)
                       for k, key in enumerate(keys)]
            y += max(heights)+18
        line(row, LEFT, y, WIDTH-LEFT, y)
        y += 22
    return y + 25


def make_svg(case, schedules):
    validate_case(case)
    if len(schedules) not in (1, 2):
        raise ValueError("one or two schedules are required")
    for order in schedules:
        validate_order(case, order)
    root = ET.Element("{" + NS + "}svg", {"width":str(WIDTH), "data-format":"workbench-v0"})
    title_node = element(root, "title")
    title_node.text = "Exact workbench schedule and native job records"
    background = element(root, "rect", x=0, y=0, width=WIDTH, height=1, fill="#f8faf9")
    y = title(root, 58, "WORKBENCH / choose a schedule, retain the native facts")
    text(root, LEFT, y, "case id (JSON string)", 12, MUTED)
    y += 24
    y += text(root, LEFT, y, json_text(case["case_id"]), 18, chars=132, role="case-id") + 16
    y += text(root, LEFT, y, "Blue: processing interval [start, finish). Orange: due mark. Exact labels determine equality.",
              15, MUTED, chars=145) + 9
    y += text(root, LEFT, y, "Geometry uses rounded screen coordinates; bars have minimum width one. No acceptance rule is computed.",
              15, MUTED, chars=145) + 30
    for i, order in enumerate(schedules):
        y = draw_schedule(root, y, case, order, "AB"[i])
    if len(schedules) == 2:
        y = draw_comparison(root, y, case, *schedules)
    y = draw_native(root, y, case)
    y += text(root, LEFT, y, "Controls: workbench.py render, swap, compare, orders, readback. Full instructions: GUIDE.md.",
              15, MUTED, chars=145) + 10
    y += text(root, LEFT, y, "All identity labels are exact JSON strings; visual line wrapping adds no characters.",
              15, MUTED, chars=145) + 35
    root.set("height", str(y))
    root.set("viewBox", "0 0 " + str(WIDTH) + " " + str(y))
    background.set("height", str(y))
    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def visible_text(node):
    return "".join(span.text or "" for span in node.findall("{" + NS + "}tspan"))


def visible_fields(group):
    result = {}
    for node in group.findall("{" + NS + "}text"):
        key = node.get("data-field")
        if key:
            if key in result:
                raise ValueError("duplicate visible field: " + key)
            result[key] = parse_json(visible_text(node))
    return result


def readback(svg):
    root = ET.fromstring(svg)
    if root.tag != "{" + NS + "}svg" or root.get("data-format") != "workbench-v0":
        raise ValueError("not a workbench-v0 SVG")
    case_nodes = [n for n in root.iter() if n.get("data-role") == "case-id"]
    if len(case_nodes) != 1:
        raise ValueError("exactly one visible case-id label is required")
    jobs = []
    for row in (n for n in root.iter() if n.get("data-role") == "native-job"):
        f = visible_fields(row)
        if set(f) != {"source_ordinal", "id", "duration", "due"}:
            raise ValueError("wrong native visible fields")
        if type(f["source_ordinal"]) is not int or f["source_ordinal"] != len(jobs):
            raise ValueError("native ordinals must be consecutive in visible source order")
        jobs.append({k:f[k] for k in ("id", "duration", "due")})
    case = validate_case(dict(case_id=parse_json(visible_text(case_nodes[0])), jobs=jobs))
    schedules, traces = [], []
    groups = [n for n in root.iter() if n.get("data-role") == "schedule"]
    if len(groups) not in (1, 2):
        raise ValueError("expected one or two visible schedules")
    for i, group in enumerate(groups):
        if group.get("data-name") != "AB"[i]:
            raise ValueError("schedule labels must be A, then optional B")
        records = [visible_fields(n) for n in group if n.get("data-role") == "trace-row"]
        order = [r.get("id") for r in records]
        expected = trace(case, order)
        for actual, native in zip(records, expected):
            wanted = dict(native, finish_minus_due=native["finish"]-native["due"],
                          finish_due_relation=relation(native["finish"], native["due"]))
            if actual != wanted or any(type(actual[k]) is not type(wanted[k]) for k in wanted):
                raise ValueError("visible schedule values disagree with native trace")
        schedules.append(order)
        traces.append(expected)
    cmp_rows = [visible_fields(n) for n in root.iter() if n.get("data-role") == "comparison-row"]
    wanted_cmp = comparison(case, *schedules) if len(schedules) == 2 else []
    if cmp_rows != wanted_cmp or any(
            type(a[k]) is not type(b[k]) for a, b in zip(cmp_rows, wanted_cmp) for k in b):
        raise ValueError("visible comparison values disagree with native trace")
    return dict(case=case, orders=schedules, traces=traces,
                comparisons=cmp_rows,
                acceptance="not computed")


def emit_diagram(case, schedules, path):
    svg = make_svg(case, schedules)
    payload = readback(svg)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    return payload


def order_argument(args, case):
    if args.order is not None:
        order = parse_json(args.order)
    elif args.order_file is not None:
        order = parse_json(Path(args.order_file).read_text(encoding="utf-8"))
    else:
        order = [j["id"] for j in case["jobs"]]
    return validate_order(case, order)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("render", "swap"):
        p = sub.add_parser(command)
        p.add_argument("case_file")
        selection = p.add_mutually_exclusive_group()
        selection.add_argument("--order", help="complete JSON schedule")
        selection.add_argument("--order-file", help="file with a complete JSON schedule")
        p.add_argument("--svg", required=True, help="output SVG path")
        if command == "swap":
            p.add_argument("--left", required=True, type=int)
    p = sub.add_parser("compare")
    p.add_argument("case_file")
    for name in ("first", "second"):
        selection = p.add_mutually_exclusive_group(required=True)
        selection.add_argument("--"+name, help="complete JSON schedule " + name)
        selection.add_argument("--"+name+"-file", help="file with complete JSON schedule " + name)
    p.add_argument("--svg", required=True)
    p = sub.add_parser("orders")
    p.add_argument("case_file")
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--limit", type=int)
    p = sub.add_parser("readback")
    p.add_argument("svg_file")
    args = parser.parse_args(argv)
    try:
        if args.command == "readback":
            result = readback(Path(args.svg_file).read_text(encoding="utf-8"))
        else:
            case = read_case(args.case_file)
            if args.command == "orders":
                if args.offset < 0 or (args.limit is not None and args.limit < 0):
                    raise ValueError("offset and limit must be nonnegative")
                ids = [j["id"] for j in case["jobs"]]
                count = 0
                for i, order in enumerate(itertools.permutations(ids)):
                    if i < args.offset:
                        continue
                    if args.limit is not None and count >= args.limit:
                        break
                    print(json_text(list(order)))
                    count += 1
                return 0
            if args.command == "compare":
                schedules = []
                for name in ("first", "second"):
                    raw = getattr(args, name)
                    if raw is None:
                        raw = Path(getattr(args, name+"_file")).read_text(encoding="utf-8")
                    schedules.append(parse_json(raw))
            else:
                order = order_argument(args, case)
                if args.command == "swap":
                    order = swap_adjacent(case, order, args.left)
                schedules = [order]
            result = emit_diagram(case, schedules, args.svg)
        print(json_text(result))
        return 0
    except (OSError, ValueError, TypeError, ET.ParseError) as error:
        print("error: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
