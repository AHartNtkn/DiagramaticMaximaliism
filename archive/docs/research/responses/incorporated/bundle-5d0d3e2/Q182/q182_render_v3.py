#!/usr/bin/env python3
"""Generic checked proof-card renderer with disclosed reader-review corrections.

Reads q182-05-reader-v1 only.  It checks local table operations and source
provenance without consulting a planner, search alternatives, or native oracle.
Writes a complete HTML reader and one SVG per source/proof card.

Version 3 preserves the frozen proof and native plan.  It uses the engine's
canonical domain-index branch IDs for both JSON and visible panel references.
It also states the four CASE polarity rules and supplies HTML continuation links.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import itertools
import json
import math
import re
from pathlib import Path
from typing import Any


INK = "#213440"
MUTED = "#516d7d"
LINE = "#b9ccd7"
TEAL = "#087b69"
BLUE = "#176998"
RED = "#b43f47"


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def literal(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).replace(" ", "\\u0020")


def name(value: str) -> str:
    return value if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value) else literal(value)


def key(value: Any) -> str:
    return literal(value)


def row_key(row: Any) -> str:
    return literal(row)


def escape(value: Any) -> str:
    return html.escape(str(value), quote=True)


def factor_key(factor: dict[str, Any]) -> tuple:
    return (tuple(sorted(factor["bag"])), tuple(factor["scope"]),
            tuple(sorted(row_key(row) for row in factor["rows"])))


def factor_set(factors: list[dict[str, Any]]) -> tuple:
    return tuple(sorted(factor_key(factor) for factor in factors))


class Checker:
    def __init__(self, reader: dict[str, Any]):
        require(reader.get("schema") == "q182-05-reader-v1", "Wrong reader schema")
        self.reader = reader
        self.native = reader["native"]
        require(self.native.get("schema") == "q182-05-native-v1", "Wrong native schema")
        self.domains = self.native["domains"]
        self.prefix = self.native["prefix"]
        self.order = [p["var"] for p in self.prefix]
        require(all(p["q"] in ("forall", "exists") for p in self.prefix), "Unknown quantifier")
        require(len(self.order) <= 4 and len(self.native["atoms"]) <= 5, "Native size bound exceeded")
        require(all(isinstance(v, str) and v for v in self.order), "Variable labels must be nonempty strings")
        require(len(self.order) == len(set(self.order)), "Repeated variable")
        require(set(self.order) == set(self.domains), "Incomplete variable domains")
        for var, domain in self.domains.items():
            require(isinstance(domain, list) and 1 <= len(domain) <= 3, "Domain size outside promised range")
            require(all(type(v) in (str, int) for v in domain), "Untyped value")
            require(len({key(v) for v in domain}) == len(domain), "Repeated domain value")
        self.nodes: list[tuple[str, dict[str, Any], bool]] = []
        self.checks = 0

    def yes(self, condition: bool, message: str) -> None:
        self.checks += 1
        require(condition, message)

    def scope_order(self, scope: set[str]) -> list[str]:
        return [v for v in self.order if v in scope]

    def relation(self, f: dict[str, Any]) -> None:
        self.yes(set(f["scope"]).issubset(self.domains), "Unknown live coordinate")
        self.yes(len(set(f["scope"])) == len(f["scope"]), "Repeated live coordinate")
        self.yes(len(set(f["bag"])) == len(f["bag"]), "Repeated atom provenance")
        seen = set()
        for row in f["rows"]:
            self.yes(len(row) == len(f["scope"]), "Bad tuple arity")
            self.yes(row_key(row) not in seen, "Repeated relation tuple")
            seen.add(row_key(row))
            for var, value in zip(f["scope"], row):
                self.yes(key(value) in {key(v) for v in self.domains[var]}, "Out-of-domain value")

    def restrict(self, f: dict[str, Any], var: str, value: Any) -> dict[str, Any]:
        if var not in f["scope"]:
            return f
        at = f["scope"].index(var)
        return {"bag": f["bag"], "scope": [v for v in f["scope"] if v != var],
                "rows": [row[:at] + row[at+1:] for row in f["rows"]
                         if key(row[at]) == key(value)]}

    def all_rows(self, scope: list[str]) -> list[list[Any]]:
        return [list(row) for row in itertools.product(*(self.domains[v] for v in scope))]

    def merged(self, left: dict[str, Any], right: dict[str, Any]) -> tuple[dict, list]:
        scope = self.scope_order(set(left["scope"]) | set(right["scope"]))
        shared = [v for v in scope if v in left["scope"] and v in right["scope"]]
        rows, pairs = [], []
        for i, lrow in enumerate(left["rows"]):
            la = dict(zip(left["scope"], lrow))
            for j, rrow in enumerate(right["rows"]):
                ra = dict(zip(right["scope"], rrow))
                if all(key(la[v]) == key(ra[v]) for v in shared):
                    merged = {**la, **ra}
                    row = [merged[v] for v in scope]
                    rows.append(row)
                    pairs.append({"left": i, "right": j, "row": row,
                                  "shared": [la[v] for v in shared]})
        return {"bag": sorted(left["bag"] + right["bag"]), "scope": scope, "rows": rows}, pairs

    def eliminated(self, f: dict[str, Any], var: str, quantifier: str) -> tuple[dict, list]:
        scope = [v for v in f["scope"] if v != var]
        present = {row_key(row): i for i, row in enumerate(f["rows"])}
        out, grid = [], []
        for row in self.all_rows(scope):
            assignment = dict(zip(scope, row))
            cells = []
            for value in self.domains[var]:
                full = {**assignment, var: value}
                native_row = [full[v] for v in f["scope"]]
                index = present.get(row_key(native_row))
                cells.append({"value": value, "present": index is not None, "input_row": index})
            keep = any(c["present"] for c in cells) if quantifier == "exists" else all(c["present"] for c in cells)
            grid.append({"surviving": row, "cells": cells, "keep": keep})
            if keep:
                out.append(row)
        return {"bag": f["bag"], "scope": scope, "rows": out}, grid

    def check_state(self, node: dict, expected: dict | None) -> dict:
        state = node["state"]
        for var, value in state["alpha"].items():
            self.yes(var in self.domains and key(value) in {key(v) for v in self.domains[var]}, "Invalid fixed context value")
        for f in state["factors"]:
            self.relation(f)
        if expected is not None:
            self.yes(state["alpha"] == expected["alpha"], "Changed fixed native context")
            self.yes(state["live_prefix"] == expected["live_prefix"], "Changed quantifier order")
            self.yes(factor_set(state["factors"]) == factor_set(expected["factors"]), "Incorrect factor transition")
        return state

    def walk(self, node: dict, path: str, expected: dict | None = None) -> bool:
        self.yes(node["id"] == path, "Proof node ID does not match its canonical native branch path")
        state = self.check_state(node, expected)
        factors = state["factors"]
        prefix = state["live_prefix"]
        op = node["op"]
        position = len(self.nodes)
        self.nodes.append((path, node, False))
        if op == "MERGE":
            left, right = node["inputs"]
            self.yes(factor_key(left) in factor_set(factors) and factor_key(right) in factor_set(factors), "Merge input is not current")
            self.yes(set(left["bag"]).isdisjoint(right["bag"]), "Duplicated source provenance")
            out, pairs = self.merged(left, right)
            self.yes(factor_key(out) == factor_key(node["output"]), "Incorrect natural join")
            shared = self.scope_order(set(left["scope"]) & set(right["scope"]))
            self.yes(node["shared"] == shared, "Incorrect common coordinate interface")
            self.yes(node["merge_kind"] == ("JOIN" if shared else "PRODUCT"), "Wrong join/product rule")
            node["_render_pairs"] = pairs
            remain = [f for f in factors if set(f["bag"]) not in (set(left["bag"]), set(right["bag"]))]
            nxt = {"alpha": state["alpha"], "live_prefix": prefix, "factors": remain + [node["output"]]}
            truth = self.walk(node["next"], path + ".next", nxt)
        elif op == "ELIM":
            var, quantifier = node["variable"], node["quantifier"]
            self.yes(bool(prefix) and prefix[-1] == {"q": quantifier, "var": var}, "Elimination exchanged dependencies")
            self.yes(row_key(node["domain"]) == row_key(self.domains[var]), "Incorrect eliminated domain")
            uses = [f for f in factors if var in f["scope"]]
            self.yes(len(uses) == 1 and factor_key(uses[0]) == factor_key(node["input"]), "Premature projection of common variable")
            out, grid = self.eliminated(node["input"], var, quantifier)
            self.yes(factor_key(out) == factor_key(node["output"]), "Incorrect quantified fibre")
            node["_render_grid"] = grid
            remain = [f for f in factors if f is not uses[0]]
            nxt = {"alpha": state["alpha"], "live_prefix": prefix[:-1], "factors": remain + [node["output"]]}
            truth = self.walk(node["next"], path + ".next", nxt)
        elif op == "VACUOUS":
            var, quantifier = node["variable"], node["quantifier"]
            self.yes(bool(prefix) and prefix[-1] == {"q": quantifier, "var": var}, "Invalid vacuity order")
            self.yes(all(var not in f["scope"] for f in factors), "Non-vacuous variable erased")
            self.yes(row_key(node["domain"]) == row_key(self.domains[var]), "Wrong vacuous domain")
            self.yes(key(node["default"]) == key(self.domains[var][0]), "Wrong irrelevant-choice default")
            nxt = {"alpha": state["alpha"], "live_prefix": prefix[:-1], "factors": factors}
            truth = self.walk(node["next"], path + ".next", nxt)
        elif op == "CASE":
            var, quantifier = node["variable"], node["quantifier"]
            self.yes(bool(prefix) and prefix[0] == {"q": quantifier, "var": var}, "Case split used unavailable input")
            self.yes(row_key(node["domain"]) == row_key(self.domains[var]), "Wrong case domain")
            values, truths = [], []
            for i, branch in enumerate(node["branches"]):
                value = branch["value"]
                self.yes(key(value) in {key(v) for v in self.domains[var]}, "Case value outside domain")
                self.yes(key(value) not in values, "Duplicate case branch")
                values.append(key(value))
                nxt = {"alpha": {**state["alpha"], var: value}, "live_prefix": prefix[1:],
                       "factors": [self.restrict(f, var, value) for f in factors]}
                domain_index = [key(v) for v in self.domains[var]].index(key(value))
                truths.append(self.walk(branch["proof"], path + ".branch" + str(domain_index), nxt))
            self.yes(bool(truths), "No retained case branch")
            if quantifier == "forall":
                truth = all(truths)
                if truth:
                    self.yes(set(values) == {key(v) for v in self.domains[var]}, "Universal coverage omitted a value")
            else:
                truth = any(truths)
                if not truth:
                    self.yes(set(values) == {key(v) for v in self.domains[var]}, "Existential refutation omitted a value")
        elif op == "CLOSED":
            self.yes(not prefix, "Unprocessed quantifier at closed node")
            self.yes(len(factors) <= 1, "Uncombined terminal obligations")
            self.yes(all(not f["scope"] for f in factors), "Free variable at closed node")
            truth = all(bool(f["rows"]) for f in factors)
            self.yes(node["truth"] is truth, "Wrong terminal Boolean evidence")
        else:
            raise ValueError("Unsupported proof operation: " + str(op))
        self.nodes[position] = (path, node, truth)
        return truth

    def run(self) -> dict:
        atoms = self.native["atoms"]
        self.yes(len({a["id"] for a in atoms}) == len(atoms), "Repeated native atom identifier")
        for atom in atoms:
            self.yes(isinstance(atom["id"], str) and bool(atom["id"]), "Invalid native atom identifier")
            self.yes(len(set(atom["vars"])) == len(atom["vars"]), "Repeated native atom coordinate")
            self.yes(set(atom["vars"]).issubset(self.domains), "Unbound native atom coordinate")
            self.yes(all(isinstance(row, list) and len(row) == len(atom["vars"]) for row in atom["rows"]), "Native tuple arity mismatch")
            self.relation({"bag": [atom["id"]], "scope": atom["vars"], "rows": atom["rows"]})
        leaves = self.reader["leaves"]
        self.yes(len(leaves) == len(atoms), "Missing native leaves")
        expected = []
        for atom in atoms:
            scope = self.scope_order(set(atom["vars"]))
            rows = [[dict(zip(atom["vars"], row))[v] for v in scope] for row in atom["rows"]]
            expected.append({"bag": [atom["id"]], "scope": scope, "rows": rows})
        self.yes(factor_set(leaves) == factor_set(expected), "A leaf is not a supplied native atom")
        initial = {"alpha": {}, "live_prefix": self.prefix, "factors": expected}
        truth = self.walk(self.reader["proof"], "root", initial)
        return {"status": "pass", "local_checks": self.checks, "proof_nodes": len(self.nodes),
                "truth": truth, "source_leaves": len(leaves),
                "typed_values": "JSON literals distinguish numbers from strings",
                "search_trace_used": False}


def relation_table(factor: dict, prefix: str = "") -> tuple[list[str], list[list[str]]]:
    headers = ["row"] + [name(v) for v in factor["scope"]] + ["present"]
    rows = [[prefix + str(i)] + [literal(v) for v in row] + ["1"] for i, row in enumerate(factor["rows"])]
    if not rows:
        rows = [["∅"] + ["—"] * len(factor["scope"]) + ["0"]]
    return headers, rows


def label_factor(f: dict) -> str:
    return " ∧ ".join(name(v) for v in f["bag"]) or "empty conjunction"


def prefix_text(prefix: list[dict]) -> str:
    return " ".join(("∀" if p["q"] == "forall" else "∃") + name(p["var"]) for p in prefix)


def context_text(state: dict) -> str:
    fixed = ", ".join(name(v) + "=" + literal(value) for v, value in state["alpha"].items()) or "no outer value fixed"
    return fixed + " · remaining " + (prefix_text(state["live_prefix"]) or "no quantifiers")


def wrap(text: str, width: int) -> list[str]:
    if not text:
        return [""]
    lines = []
    for paragraph in str(text).splitlines() or [""]:
        while len(paragraph) > width:
            split = paragraph.rfind(" ", 0, width + 1)
            if split < width // 3:
                split = width
            lines.append(paragraph[:split])
            paragraph = paragraph[split:].lstrip()
        lines.append(paragraph)
    return lines


class Canvas:
    def __init__(self, title: str, subtitle: str):
        self.items = []
        self.width = 1120
        self.y = 34
        self.table_id = 0
        self.text(title, size=27, weight=700, maxchars=66)
        self.text(subtitle, size=14, color=MUTED, maxchars=115)
        self.y += 15

    def text(self, text: str, size: int = 16, color: str = INK,
             weight: int = 400, maxchars: int = 103) -> None:
        for line in wrap(text, min(maxchars, int((self.width - 56) / size))):
            self.items.append(f'<text x="28" y="{self.y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(line)}</text>')
            self.y += size + 7

    def heading(self, title: str) -> None:
        self.y += 10
        self.text(title, size=19, weight=700, maxchars=90)

    def table(self, headers: list[str], rows: list[list[str]], kind: str) -> None:
        table_id = "t" + str(self.table_id)
        self.table_id += 1
        self.items.append(f'<g data-table-id="{table_id}" data-kind="{escape(kind)}" data-columns="{len(headers)}" data-records="{len(rows)+1}">')
        columns = len(headers)
        available = self.width - 56
        cell_w = available / columns
        chars = max(5, int((cell_w - 18) / 8.5))
        records = [headers] + rows
        for ridx, row in enumerate(records):
            require(len(row) == columns, "Renderer table column mismatch")
            lines = [wrap(str(value), chars) for value in row]
            h = 14 + max(len(xs) for xs in lines) * 20
            for cidx, group in enumerate(lines):
                x = 28 + cell_w * cidx
                fill = "#e9f1f6" if ridx == 0 else ("#edf7f3" if kind == "alignment" else "#ffffff")
                self.items.append(f'<rect data-grid="{escape(kind)}" data-row="{ridx}" data-col="{cidx}" x="{x:.4f}" y="{self.y}" width="{cell_w:.4f}" height="{h}" fill="{fill}" stroke="{LINE}"/>')
                for j, value in enumerate(group):
                    self.items.append(f'<text x="{x+8:.4f}" y="{self.y+22+20*j}" font-family="DejaVu Sans Mono,monospace" font-size="14" fill="{INK}" font-weight="{600 if ridx==0 else 400}">{escape(value)}</text>')
            self.y += h
        self.y += 18
        self.items.append("</g>")

    def finish(self) -> str:
        height = math.ceil(self.y + 18)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{height}" viewBox="0 0 {self.width} {height}" role="img">'
                f'<rect width="{self.width}" height="{height}" fill="white"/>'
                '<g font-family="DejaVu Sans,Arial,sans-serif">' + "".join(self.items) + "</g></svg>")


def make_cards(reader: dict, checker: Checker) -> list[dict]:
    title = reader.get("title") or reader.get("id") or "Finite native claim"
    cards = []
    source = Canvas("Native input and reading contract", title)
    source.text(prefix_text(reader["native"]["prefix"]) + " . " +
                (" ∧ ".join(name(a["id"]) for a in reader["native"]["atoms"]) or "True"), size=19, weight=600)
    source.heading("Declared finite domains")
    source.table(["coordinate", "complete domain"], [[name(v), ", ".join(literal(x) for x in checker.domains[v])] for v in checker.order] or [["none", "one empty assignment"]], "domains")
    source.text("An atom lists every permitted tuple. Missing tuples are false. Repeated coordinate names refer to the same value. Numbers and quoted strings are distinct.", maxchars=108)
    for f in reader["leaves"]:
        source.heading("Native atom " + label_factor(f))
        source.table(*relation_table(f, "s"), "native")
    source.text("The following cards are a local proof. They omit the producer's alternative plans and search history. Each derived relation retains its generating operation.")
    cards.append({"id": "source", "op": "SOURCE", "title": "Native source", "svg": source.finish()})
    for number, (path, node, truth) in enumerate(checker.nodes, 1):
        op = node["op"]
        heading = {"MERGE": node.get("merge_kind", "JOIN"), "ELIM": node.get("quantifier", "").upper()}.get(op, op)
        c = Canvas(f"{number}. {heading}", context_text(node["state"]))
        c.text("Panel reference: " + path, size=13, color=MUTED)
        if op == "MERGE":
            left, right = node["inputs"]
            c.heading("Left relation · " + label_factor(left))
            c.table(*relation_table(left, "L"), "left")
            c.heading("Right relation · " + label_factor(right))
            c.table(*relation_table(right, "R"), "right")
            shared = node["shared"]
            if shared:
                c.text("One common coordinate value must serve both rows: " + ", ".join(name(v) for v in shared) + ". The shared-key cell below is one binding used on both sides.", color=TEAL, weight=600)
            else:
                c.text("The live coordinate sets are disjoint. Any permitted left row can be paired with any permitted right row.", color=TEAL, weight=600)
            c.heading("Every compatible pair")
            rows = []
            out_index = {row_key(row): i for i, row in enumerate(node["output"]["rows"])}
            for pair in node["_render_pairs"]:
                common = ", ".join(name(v) + "=" + literal(x) for v, x in zip(shared, pair["shared"])) or "no common coordinate"
                rows.append([common, "L" + str(pair["left"]), "R" + str(pair["right"]),
                             "J" + str(out_index[row_key(pair["row"])])])
            c.table(["same common value", "left row", "right row", "joined row"],
                    rows or [["no compatible pair", "—", "—", "∅"]], "alignment")
            c.heading("Derived relation")
            c.table(*relation_table(node["output"], "J"), "output")
            c.text("Readback: restrict a joined tuple to the two source scopes. A common coordinate keeps its one value. The complete pair list warrants that no compatible choice was omitted.")
        elif op == "ELIM":
            f, out = node["input"], node["output"]
            var, quantifier = node["variable"], node["quantifier"]
            c.heading("Input relation · " + label_factor(f))
            c.table(*relation_table(f, "I"), "input")
            c.text(("Choose one supporting column per surviving row." if quantifier == "exists" else
                    "Every column must support the same surviving row.") +
                   " The columns exhaust the declared domain of " + name(var) + ".", color=TEAL, weight=600)
            headers = [name(v) for v in out["scope"]] + [name(var) + "=" + literal(v) for v in node["domain"]] + ["ANY" if quantifier == "exists" else "ALL"]
            if not out["scope"]:
                headers = ["surviving tuple"] + headers
            rows = []
            for g in node["_render_grid"]:
                fixed = [literal(v) for v in g["surviving"]] if out["scope"] else ["()"]
                cells = ["1 · I" + str(z["input_row"]) if z["present"] else "0" for z in g["cells"]]
                rows.append(fixed + cells + ["1" if g["keep"] else "0"])
            c.table(headers, rows, "fibres")
            c.heading("Derived relation on surviving coordinates")
            c.table(*relation_table(out, "Q"), "output")
            c.text("Readback: " + ("select any displayed supporting value of " + name(var) + " at the chosen surviving tuple." if quantifier == "exists" else
                                   "use the column for the actual value of " + name(var) + "; all columns have been required at that one surviving tuple."))
        elif op == "CASE":
            quantifier, var = node["quantifier"], node["variable"]
            every = (quantifier == "forall" and truth) or (quantifier == "exists" and not truth)
            c.text("Complete declared domain: " + ", ".join(literal(v) for v in node["domain"]))
            c.text(("Every domain value is required for this certificate." if every else
                    "One displayed decisive value suffices under this quantifier; this is not a claim about omitted choices."),
                   color=TEAL, weight=600)
            rows = []
            for i, branch in enumerate(node["branches"]):
                rows.append([name(var) + "=" + literal(branch["value"]), branch["proof"]["id"]])
            c.table(["fixed native value", "continue at panel"], rows, "cases")
            c.text("The same fixed value restricts every current factor in its branch. Choices in different branches may differ only when the original prefix permits that dependence.")
            for i, branch in enumerate(node["branches"]):
                c.heading("Branch " + literal(branch["value"]) + " · restricted factors")
                for f in branch["proof"]["state"]["factors"]:
                    c.text(label_factor(f), size=15, weight=600)
                    c.table(*relation_table(f, "B"), "restriction")
        elif op == "VACUOUS":
            c.text("Coordinate " + name(node["variable"]) + " appears in no current factor.")
            c.table(["complete nonempty domain"], [[literal(v)] for v in node["domain"]], "vacuous")
            c.text("The player controlling this irrelevant choice may use the first declared value. An opponent's value is observed and ignored. No native condition changes.")
        elif op == "CLOSED":
            c.text("No quantified variable remains. All native obligations have been combined.", weight=600)
            for f in node["state"]["factors"]:
                c.table(*relation_table(f, "Z"), "closed")
            if not node["state"]["factors"]:
                c.text("The conjunction has no atoms and is true.")
            c.text("The empty tuple survives." if truth else "No empty tuple survives.",
                   size=22, color=TEAL if truth else RED, weight=700)
            c.text("This terminal fact is justified by the preceding local cards. It is not supplied as a native theorem or a solved input relation.")
        cards.append({"id": path, "op": heading, "title": f"{number}. {heading}", "svg": c.finish()})
    return cards


LEGEND = """<p>Each table lists a complete finite relation. A repeated coordinate name denotes one binding. A number and a quoted string are different values.</p>
<p><strong>Join:</strong> align the identical common values before combining rows. <strong>Product:</strong> the live coordinate sets are disjoint. <strong>Exists:</strong> one supporting value per surviving tuple suffices. <strong>Forall:</strong> every domain-value column must support the same surviving tuple.</p>
<p><strong>CASE uses both the quantifier and the verdict being established:</strong> proving a universal requires every value; proving an existential requires one successful value; refuting a universal requires one failing value; refuting an existential requires every value to fail. The declared domain remains visible in all four cases. A terminal surviving empty tuple is true; an empty terminal relation is false.</p>
<p>To recover native evidence, read the selected cards backward: restrict joined tuples, select existential support, and follow the actual universal value. An existential choice may use only earlier values in the original prefix. Native-to-table translation and these reading rules are part of the required information.</p>"""


def html_reader(reader: dict, cards: list[dict], truth: bool) -> str:
    title = escape(reader.get("title") or reader.get("id") or "Finite native claim")
    toc = "".join(f'<li><a href="#p{i}">{escape(card["title"])}</a></li>' for i, card in enumerate(cards))
    indices = {card["id"]: i for i, card in enumerate(cards)}
    nodes = {}
    def visit(node):
        nodes[node["id"]] = node
        if "next" in node:
            visit(node["next"])
        for branch in node.get("branches", []):
            visit(branch["proof"])
    visit(reader["proof"])
    panels = []
    for i, card in enumerate(cards):
        path = card["id"]
        node = nodes.get(path)
        targets = []
        if node is None:
            targets.append((reader["proof"]["id"], "Start the selected proof"))
        elif "next" in node:
            targets.append((node["next"]["id"], "Continue the proof"))
        else:
            for branch in node.get("branches", []):
                targets.append((branch["proof"]["id"], "Continue with " + name(node["variable"]) + "=" + literal(branch["value"])))
        links = "".join(f'<li><a href="#p{indices[target]}" data-proof-source="{escape(path)}" data-proof-target="{escape(target)}">{escape(label)} → {escape(target)}</a></li>' for target, label in targets)
        navigation = f'<nav class="proof-nav" aria-label="Proof continuations"><ul>{links}</ul></nav>' if links else '<p class="foot">Terminal evidence. Use the table of contents to review an earlier card.</p>'
        panels.append(f'<section id="p{i}" data-proof-id="{escape(path)}"><h2>{escape(card["title"])}</h2><div class="figure">{card["svg"]}</div>{navigation}</section>')
    panels = "".join(panels)
    verdict = "Proved true" if truth else "Refuted"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>body{{margin:0;background:#f0f5f7;color:{INK};font:17px/1.55 system-ui,sans-serif}}main{{max-width:1160px;margin:auto;padding:30px 24px 70px}}h1,h2{{line-height:1.2}}h1{{font-size:32px}}h2{{font-size:23px}}.legend,section{{background:white;border:1px solid {LINE};border-radius:7px;padding:22px;margin:22px 0}}.figure{{overflow:auto}}svg{{display:block;width:100%;height:auto;min-width:800px}}a{{color:{BLUE}}}.foot{{font-size:14px;color:{MUTED}}}@media(max-width:600px){{main{{padding:20px 12px}}section{{padding:12px}}}}</style></head><body><main>
<h1>{title}</h1><p><strong>{verdict} under the displayed native information contract.</strong> This verdict is justified by the selected cards below.</p><p>This reader gives the native source and one complete selected local proof. The producer's search trace, rejected plans and cost comparisons are withheld. Continuation links below each card follow its printed references.</p>
<div class="legend">{LEGEND}</div><nav><ol>{toc}</ol></nav>{panels}
<p class="foot">All native rows and retained case branches are present. The cards were checked by local relation operations. No external resources are loaded; no empirical comprehension advantage is claimed.</p>
</main></body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reader")
    parser.add_argument("--out", required=True, help="Output filename prefix, without extension")
    args = parser.parse_args()
    reader = json.loads(Path(args.reader).read_text())
    checker = Checker(reader)
    audit = checker.run()
    cards = make_cards(reader, checker)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    (out.parent / (out.name + "-reader.html")).write_text(html_reader(reader, cards, audit["truth"]))
    svg_files = []
    for i, card in enumerate(cards):
        name = out.name + f"-panel-{i:02d}.svg"
        (out.parent / name).write_text(card["svg"])
        svg_files.append(name)
    audit.update({"renderer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "reader_sha256": hashlib.sha256(Path(args.reader).read_bytes()).hexdigest(),
                  "svg_files": svg_files,
                  "layout": "Complete local tables; shared-coordinate alignment; exhaustive quantified fibres; labelled case references"})
    (out.parent / (out.name + "-render-checks.json")).write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps({"status": audit["status"], "local_checks": audit["local_checks"],
                      "panels": len(cards), "html": str(out.parent / (out.name + "-reader.html"))}, indent=2))


if __name__ == "__main__":
    main()
