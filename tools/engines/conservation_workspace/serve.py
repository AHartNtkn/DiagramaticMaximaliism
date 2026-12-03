"""Explore a construction locally. Each browser session carries its own action sequence."""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs

from build import build, draw


def page(source, actions):
    report = build(dict(source, actions=actions))
    contents = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Conservation workspace</title>',
                '<style>body{max-width:60rem;margin:2rem auto;padding:0 1rem;font:1rem/1.5 system-ui}'
                'button{padding:.35rem .6rem;margin:.2rem}svg{max-width:100%;height:auto}button span{color:#654}'
                'th,td{text-align:left;padding:.2rem .5rem}</style><h1>Conservation workspace</h1>']
    if report["status"] != "ready":
        return "".join(contents) + "<pre>" + escape(json.dumps(report, indent=2)) + "</pre></html>"
    frame = report["frames"][-1]
    terms = list(source["quantities"])
    contents.append(draw(report))
    if report["events"]:
        last = report["events"][-1]
        if last["status"] == "refused":
            cert = last["certificate"]
            message = "The proposed bounds have an empty interval."
            if cert["reason"] == "cut":
                rows = ", ".join(list(source["balances"])[v] for v in cert["vertices"])
                message = (f"Rows {rows} require total net inflow {cert['balance']}; "
                           f"the proposed bounds force at least {cert['required_minimum']}.")
            contents.append("<p><strong>Refused.</strong> " + escape(message) + "</p>")
        else:
            contents.append(f'<p>{last["status"].capitalize()} assertion {last["id"]}.</p>')

    def button(action, label):
        data = escape(json.dumps(action), quote=True)
        return f'<button type="submit" name="action" value="{data}">{escape(label)}</button>'

    history = escape(json.dumps(actions), quote=True)
    contents.append(f'<form method="post" action="/"><input type="hidden" name="history" value="{history}">')
    contents.append("<table><tr><th>Quantity</th><th>Choose a commitment or request its refusal reason</th></tr>")
    for i, name in enumerate(terms):
        contents.append("<tr><td>" + escape(name) + "</td><td>")
        for op, label in (("raise_min", "Raise minimum"), ("lower_max", "Lower maximum")):
            if frame["lower"][i] != frame["upper"][i]:
                contents.append(button({op: name}, label if frame[op][i] else f"Explain refusal: {label}"))
        contents.append("</td></tr>")
    contents.append("</table><h2>Active assertions</h2>")
    for a in frame["assertions"]:
        pred = "≥" if a["side"] == "lower" else "≤"
        contents.append(button({"retract": a["id"]}, f"Retract #{a['id']} · {terms[a['edge']]} {pred} {a['threshold']}"))
    if not frame["assertions"]:
        contents.append("<p>No commitments.</p>")
    title = "Finished object" if frame["finished"] else "One provisional completion"
    contents.append(f"</form><details><summary>{title}</summary><ul>")
    for name, value in zip(terms, frame["witness"]):
        contents.append(f"<li>{escape(name)} = {value}</li>")
    contents.append("</ul></details></html>")
    return "".join(contents)


def handler(source):
    class Handler(BaseHTTPRequestHandler):
        def display(self, actions):
            if self.path != "/":
                self.send_error(404)
                return
            try:
                data = page(source, actions).encode()
            except (ValueError, KeyError, TypeError) as exc:
                self.send_error(400, explain=str(exc))
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self.display(source.get("actions", []))

        def do_POST(self):
            try:
                body = self.rfile.read(int(self.headers["Content-Length"])).decode()
                fields = parse_qs(body)
                actions = json.loads(fields["history"][0]) + [json.loads(fields["action"][0])]
            except (KeyError, ValueError, TypeError) as exc:
                self.send_error(400, explain=str(exc))
                return
            self.display(actions)
    return Handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--empty", action="store_true", help="start without any assertions")
    args = parser.parse_args()
    subject = json.loads(args.source.read_text())
    if args.empty:
        subject["actions"] = []
    with HTTPServer(("127.0.0.1", args.port), handler(subject)) as server:
        print(f"Open http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
