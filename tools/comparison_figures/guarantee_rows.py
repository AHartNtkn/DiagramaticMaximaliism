"""Draw the request-by-policy matrix from a checked service-guarantee result."""
import argparse
import html
import json
from pathlib import Path


def render(result):
    policies = result["policy_classes"]
    clients = result["clients"]
    headers = ["Staffing"] + [f"Telemetry {i}" for i in range(1, len(policies) + 1)]
    admitted = [set(result["staffing"]["feasible_requests"])]
    admitted.extend(set(policy["feasible_requests"]) for policy in policies)
    rows = []
    for request in result["query_decisions"]:
        names = ", ".join(request["clients"]) or "Empty request"
        cells = []
        for feasible in admitted:
            answer = "Yes" if request["request"] in feasible else "No"
            cells.append(f'<td class="{answer.lower()}">{answer}</td>')
        rows.append(f'<tr><th scope="row">{html.escape(names)}</th>{"".join(cells)}</tr>')
    legends = []
    for index, policy in enumerate(policies, start=1):
        mappings = []
        for world in policy["world_ids"]:
            mapping = result["interpretations"][world]["mapping"]
            pairs = (f"{client} → {mapping[client]}" for client in clients)
            mappings.append(f'<li>{html.escape(", ".join(pairs))}</li>')
        legends.append(f'<details><summary>Telemetry {index} installations</summary>'
                       f'<ul>{"".join(mappings)}</ul></details>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Joint service guarantees</title>
<style>body{{font:1rem system-ui;max-width:65rem;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse}}th,td{{padding:.45rem .75rem;border:1px solid #999}}
td{{text-align:center}}.yes{{background:#dcf1e5}}.no{{background:#f8e0de}}
details{{margin:.7rem 0}}</style>
<h1>Which accounts can serve the whole request?</h1>
<p>Read across one request. Staffing answers whether an assignment exists. Each telemetry
column gives the guarantee for a possible installation policy: every active bit can
be uniquely recovered. Expand a policy below to see which installations agree.</p>
<table><thead><tr><th scope="col">Clients</th>
{''.join(f'<th scope="col">{name}</th>' for name in headers)}
</tr></thead><tbody>{''.join(rows)}</tbody></table>{''.join(legends)}</html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.result.read_text(encoding="utf-8"))),
                           encoding="utf-8")
