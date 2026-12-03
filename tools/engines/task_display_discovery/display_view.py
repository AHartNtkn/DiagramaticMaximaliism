"""Turn checked memory, routing, chain and monitor certificates into inspectable views."""
from html import escape
import json
from pathlib import Path


def labels(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def finite_program(tree):
    tag = tree[0]
    if tag == "return":
        return [tag, labels(tree[1])]
    if tag == "done":
        return tree
    if tag == "read":
        return [tag, tree[1], finite_program(tree[2]), finite_program(tree[3])]
    return [tag, tree[1], tree[2], finite_program(tree[3])]


def render(family, source, certificate, verification, status):
    data = {"family": family, "status": status}
    if family == "finite":
        title = "What must this display remember?"
        budget = source["budget"]
        intro = (f"Use {budget['bits']} mutable bits. A query may inspect {budget['query_reads']} cells. "
                 f"An edit may inspect {budget['update_reads']} and write {budget['update_writes']}.")
        data.update(states=source["states"], bits=budget["bits"])
        if status == "CHECKED":
            data.update(decoder=certificate["decoder"], loader=certificate["loader"],
                        programs={k: [[n, finite_program(t)] for n, t in v.items()]
                                  for k, v in certificate["programs"].items()})
            scope = "The routines were checked on every legal memory representation. Loading the source and storing program code have separate costs."
        else:
            cases = certificate.get("refutations", [])
            data.update(example=cases[0] if cases else None, count=len(cases))
            scope = "The obstruction covers every faithful interpretation of these bit cells with the declared inspection and write limits."
    elif family == "parity":
        title = "Which interval parities should the display store?"
        intro = ("Read the parity of any prefix and flip any named bit. Each chosen interval stores the XOR "
                 "of its source bits. Start from the zero word and try the checked routes.")
        data.update(n=source["n"], presentation=source["presentation"], budgets=source["budgets"],
                    witness=certificate.get("witness"), proof=certificate["proof"], frontier=certificate.get("query_edit_pareto_frontier", []))
        scope = ("Optimal for the declared interval-XOR designs, objective and unshared route lists." if certificate.get("optimal") else
                 "This witness satisfies the supplied budgets." if certificate.get("witness") else
                 "No design meets the supplied budgets within the checked interval-summary class.")
    elif family == "automaton":
        title = "Which histories must the monitor distinguish?"
        intro = "Append a letter and follow the selected state. The monitor reports whether the word still avoids every forbidden factor."
        data.update(alphabet=source["alphabet"], forbidden=source["forbidden"], minimum=certificate["minimum_states"],
                    budget=source.get("state_budget"))
        data.update({k: certificate[k] for k in ("transition", "accepting", "histories", "distinguishing_suffixes", "start")})
        scope = "The separating suffixes establish the minimum number of persistent states for deterministic append-only monitoring without rereading the word."
    else:
        title = "How many ordered coordinates does this lattice need?"
        intro = "Each row is an ordered chain. Its cut records how many initial elements belong to the selected ideal. Select an element to add its predecessors or remove its successors."
        chains = certificate["chains"]
        if "edges" in source:
            order = [[source["labels"][i], source["labels"][j]] for i, j in source["edges"]]
        else:
            ids = {label:i for i,label in enumerate(source["labels"])}
            items = [k for row in chains for k in row]
            order = [[a, b] for a in items for b in items if a != b and source["join"][ids[a]][ids[b]] == ids[b]]
        data.update(chains=chains, antichain=certificate["antichain"], order=order, dimension=certificate["dimension"],
                    coordinates=list(certificate.get("label_coordinates", {}).items()))
        scope = "A chain partition gives the displayed dimension. An antichain of that size proves its minimality for coordinatewise chain embeddings."
    payload = labels(data).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    return (Path(__file__).with_name("display.html").read_text(encoding="utf-8")
            .replace("{{TITLE}}", escape(title)).replace("{{INTRO}}", escape(intro)).replace("{{SCOPE}}", escape(scope))
            .replace("{{SCRIPT}}", Path(__file__).with_name("display.js").read_text(encoding="utf-8"))
            .replace("{{DATA}}", payload))
