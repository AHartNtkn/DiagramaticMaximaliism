#!/usr/bin/env python3
"""Generate one offline HTML gallery from Q64 raw and certificate pairs."""

import argparse
import hashlib
import json
from pathlib import Path


def load_pair(raw_path, certificate_path):
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
    if raw.get("version") != 1 or certificate.get("version") != 1:
        raise ValueError("the gallery supports schema version 1")
    canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    if hashlib.sha256(canonical.encode()).hexdigest() != certificate.get("input_sha256"):
        raise ValueError(f"input hash mismatch for {raw_path}")
    if not isinstance(certificate.get("results"), dict):
        raise ValueError("certificate results must be a JSON object")
    return {"raw": raw, "certificate": certificate}


def safe_payload(controls):
    return (json.dumps(controls, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
            .replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--extra", nargs=2, action="append", default=[], type=Path,
                        metavar=("RAW", "CERTIFICATE"))
    args = parser.parse_args()
    try:
        controls = [load_pair(*pair) for pair in [(args.raw, args.certificate), *args.extra]]
        args.output.write_text(HEAD + safe_payload(controls) + BODY, encoding="utf-8")
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


HEAD = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Q64 · Coupled dualities</title>
<style>
:root{color-scheme:light;--bg:#eef1ef;--surface:#ffffff;--ink:#162630;--muted:#52636e;--line:#d8e1e2;--fine:#e8eeef;--nav:#182b37;--nav-line:#34505f;--accent:#00655e;--accent-light:#def2ee;--violet:#584584;--violet-light:#f0eaf7;--warn:#933e31;--warn-light:#fae8e5;--mono:ui-monospace,"Cascadia Mono","Courier New",monospace}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.49 system-ui,-apple-system,sans-serif}
button,select{font:inherit;color:inherit}
button,select,summary{cursor:pointer}
button:focus-visible,select:focus-visible,summary:focus-visible,.lattice-node:focus-visible,.transfer-node:focus-visible{outline:3px solid #bb7119;outline-offset:3px}
header.hero{background:var(--nav);color:#f7fcfb;border-bottom:1px solid var(--nav-line)}
.hero-inner{max-width:1560px;margin:auto;padding:25px 42px 30px;display:flex;align-items:end;justify-content:space-between;gap:24px}
.hero p{margin:0 0 8px;color:#a7d0cb;font:700 12px/1.4 var(--mono);letter-spacing:.12em;text-transform:uppercase}
.hero h1{margin:0;font-size:clamp(2rem,5vw,3.5rem);font-weight:660;letter-spacing:-.065em;line-height:1.03}
.hero label{display:grid;gap:4px;color:#d3e5e6;font-size:.8rem}
.hero select{background:#233b47;color:#f7fcfb;border:1px solid #57717e;padding:7px 10px;min-width:126px}
.workspace{max-width:1560px;margin:auto;display:grid;grid-template-columns:220px minmax(0,1fr);gap:28px;padding:28px 42px 42px}
aside{min-width:0}
#navigation{position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:auto;scrollbar-width:thin}
.nav-section{margin:0 0 19px}
.nav-section h2{margin:0 0 5px;padding-left:8px;color:var(--muted);font:700 .74rem/1.4 var(--mono);letter-spacing:.11em;text-transform:uppercase}
.nav-section button{display:block;width:100%;text-align:left;padding:7px 8px;color:var(--ink);border:1px solid transparent;border-radius:5px;background:transparent;overflow-wrap:anywhere}
.nav-section button:hover{background:#e2eae7}
.nav-section button[aria-current="page"]{background:var(--accent-light);border-color:#b8dcd5;color:#074e49;font-weight:650}
main{min-width:0}
.section-heading{display:flex;align-items:start;justify-content:space-between;gap:16px;margin:0 0 14px}
.section-heading h2{margin:0;font-size:clamp(1.55rem,3vw,2.2rem);line-height:1.12;letter-spacing:-.045em;overflow-wrap:anywhere}
.subtitle{color:var(--muted);margin:6px 0 0}
.pane-grid,.subgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.pane,.details-card{background:var(--surface);border:1px solid var(--line);border-radius:10px;min-width:0;overflow:hidden}
.pane{display:flex;flex-direction:column}
.pane-header{padding:14px 17px 11px;border-bottom:1px solid var(--fine)}
.pane-header h3,.details-card h3{margin:0;font-size:1.08rem;letter-spacing:-.02em}
.pane-header p{margin:3px 0 0;color:var(--muted);font-size:.84rem}
.pane-content{padding:13px 16px;min-width:0}
.pane-content.diagram{padding:5px 5px 10px}
.details-card{margin-top:14px;padding:14px 17px}
.details-card > p{margin:7px 0;color:var(--muted)}
.details-card > :last-child{margin-bottom:0}
.subtitle,.note,.table-scroll,.fact,.tabular{overflow-wrap:anywhere}
.note{margin:7px 0;color:var(--muted);font-size:.86rem}
.selection{border-left:4px solid var(--accent);padding-left:14px}
.measure{display:grid;grid-template-columns:minmax(100px,.32fr) minmax(0,1fr);gap:4px 12px;margin:11px 0 0}
.measure dt{color:var(--muted)}
.measure dd{margin:0;min-width:0;overflow-wrap:anywhere}
.exact,.opaque,table.numbers td{font-family:var(--mono);font-variant-numeric:tabular-nums}
.status{display:inline-block;padding:2px 7px;border:1px solid #b9d6d1;border-radius:4px;color:#134f4a;background:var(--accent-light);font-size:.77rem;font-weight:650;white-space:nowrap}
.status.bad{border-color:#e3b8b2;color:#80382d;background:var(--warn-light)}
.status.edit{border-color:#d4c6e6;color:#513a7a;background:var(--violet-light)}
button.control,select.control{border:1px solid #b8c8cd;padding:5px 9px;border-radius:5px;background:#fff;max-width:100%}
button.control:hover{border-color:var(--accent);background:var(--accent-light)}
button.control[aria-pressed="true"]{background:var(--accent-light);color:#074e49;border-color:#79b6ae}
.controls{display:flex;flex-wrap:wrap;align-items:end;gap:8px 13px;margin:10px 0}
.controls label{display:grid;gap:4px;font-size:.85rem;min-width:0}
.set-list{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
.set-list button{white-space:normal;overflow-wrap:anywhere}
.table-scroll,.svg-scroll{max-width:100%;overflow:auto}
.svg-scroll{line-height:0}
svg{display:block;width:100%;height:auto}
.lattice-line{stroke:#8da4ac;stroke-width:1.25}
.lattice-line.active{stroke:var(--accent);stroke-width:2.1}
.lattice-node,.transfer-node{cursor:pointer;color:var(--ink)}
.lattice-node rect,.transfer-node rect{fill:#f8fbfa;stroke:#9fb2b7;stroke-width:1}
.lattice-node text,.transfer-node text{fill:currentColor;font:600 12px var(--mono);pointer-events:none}
.lattice-node:hover rect,.transfer-node:hover rect{stroke:#00655e;stroke-width:2}
.lattice-node[aria-pressed="true"],.transfer-node[aria-pressed="true"]{color:#fff}
.lattice-node[aria-pressed="true"] rect,.transfer-node[aria-pressed="true"] rect{fill:var(--accent);stroke:var(--accent)}
.lattice-node.related rect,.transfer-node.related rect{fill:var(--violet-light);stroke:#b09ac8}
.diagram-label{font:11px var(--mono);fill:var(--muted)}
table{border-collapse:collapse;margin:8px 0;font-size:.87rem;width:100%}
th,td{padding:5px 9px;text-align:left;border-bottom:1px solid var(--fine);vertical-align:top}
thead th{background:#f1f6f5;color:#334c56}
tbody tr.highlight{background:var(--accent-light)}
tbody tr.mismatch{background:var(--warn-light)}
table.numbers td{text-align:right}
table.numbers th{white-space:nowrap}
table.numbers th:first-child{text-align:left}
details{margin:8px 0}
summary{font-weight:600}
#footer{margin-top:18px;color:var(--muted);font-size:.81rem;overflow-wrap:anywhere}
#footer code{font-size:.78rem}
@media(max-width:1030px){.workspace{grid-template-columns:170px minmax(0,1fr);gap:17px;padding-left:22px;padding-right:22px}.hero-inner{padding-left:22px;padding-right:22px}}
@media(max-width:760px){.workspace{grid-template-columns:minmax(0,1fr);padding:14px}.hero-inner{padding:19px 14px}.hero p{font-size:10px}.hero label{font-size:.74rem}.hero select{min-width:0}.section-heading{gap:8px}#navigation{position:static;display:flex;gap:12px;overflow-x:auto;padding:3px 2px}.nav-section{margin:0;flex:0 0 auto;max-width:190px}.nav-section button{padding:4px 8px}}
@media(max-width:520px){.pane-grid,.subgrid{grid-template-columns:minmax(0,1fr)}.hero h1{font-size:2.05rem}.hero-inner{align-items:center}.measure{grid-template-columns:1fr;gap:0}.measure dd{margin-bottom:6px}}
</style>
</head>
<body>
<header class="hero"><div class="hero-inner">
  <div><p>Q64 · Certificate gallery</p><h1>Coupled dualities</h1></div>
  <label id="dataset-label" hidden>Input and certificate<select id="dataset"></select></label>
</div></header>
<div class="workspace">
  <aside><nav id="navigation" aria-label="Views"></nav></aside>
  <main id="view" tabindex="-1"></main>
</div>
<noscript>This offline gallery requires JavaScript to render and edit the diagrams.</noscript>
<script type="application/json" id="gallery-data">"""


BODY = r"""</script>
<script>
"use strict";

function parsePayload(payload) {
  // Preserve large JSON integers as decimal strings before parsing. Masks are read by BigInt.
  return JSON.parse(payload.replace(
    /("(?:\\.|[^"\\])*")|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)/g,
    (token, string, number) => !string && /^-?\d{16,}$/.test(number) ? JSON.stringify(number) : token
  ));
}

const svgNS = "http://www.w3.org/2000/svg";
let datasets;
let view;
let nav;
let datasetControl;
let active = null;
let raw;
let certificate;
let results;

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function svgElement(tag, attributes, text) {
  const node = document.createElementNS(svgNS, tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function graph(width, height, label, minWidth = 0) {
  const shell = el("div", undefined, "svg-scroll");
  const drawing = svgElement("svg", {viewBox: [0, 0, width, height].join(" "), role: "group", "aria-label": label});
  if (minWidth) drawing.style.minWidth = minWidth + "px";
  shell.append(drawing);
  return [shell, drawing];
}

function button(label, action, pressed) {
  const control = el("button", label, "control");
  control.type = "button";
  if (pressed !== undefined) control.setAttribute("aria-pressed", pressed);
  control.addEventListener("click", action);
  return control;
}

function chooser(label, options, selected, update) {
  const wrapper = el("label", label);
  const input = el("select", undefined, "control");
  options.forEach((name, i) => {
    const option = el("option", name);
    option.value = i;
    input.append(option);
  });
  input.value = selected;
  input.addEventListener("change", () => update(Number(input.value)));
  wrapper.append(input);
  return wrapper;
}

function panel(title, description) {
  const root = el("section", undefined, "pane");
  const header = el("div", undefined, "pane-header");
  header.append(el("h3", title));
  if (description) header.append(el("p", description));
  const content = el("div", undefined, "pane-content");
  root.append(header, content);
  return [root, content];
}

function card(title, className = "") {
  const root = el("section", undefined, ("details-card " + className).trim());
  root.append(el("h3", title));
  return root;
}

function disclosure(title, content) {
  const details = el("details");
  details.append(el("summary", title), content);
  return details;
}

function heading(title, subtitle, status) {
  const shell = el("div", undefined, "section-heading");
  const text = el("div");
  text.append(el("h2", title));
  if (subtitle) text.append(el("p", subtitle, "subtitle"));
  shell.append(text);
  if (status) shell.append(status);
  return shell;
}

function badge(text, style = "") {
  return el("span", text, ("status " + style).trim());
}

function measure(entries) {
  const list = el("dl", undefined, "measure");
  for (const [key, value] of entries) {
    const definition = el("dd");
    if (value instanceof Node) definition.append(value);
    else definition.textContent = value;
    list.append(el("dt", key), definition);
  }
  return list;
}

function table(headers, rows, options = {}) {
  const shell = el("div", undefined, "table-scroll");
  const grid = el("table", undefined, options.numeric ? "numbers" : "");
  const head = el("thead");
  const headRow = el("tr");
  for (const title of headers) headRow.append(el("th", title));
  head.append(headRow);
  const body = el("tbody");
  rows.forEach((values, i) => {
    const row = el("tr", undefined, options.rowClasses?.[i]);
    values.forEach((value, j) => {
      const cell = el(j === 0 && options.rowHead ? "th" : "td");
      if (value instanceof Node) cell.append(value);
      else cell.textContent = value;
      row.append(cell);
    });
    body.append(row);
  });
  grid.append(head, body);
  shell.append(grid);
  return shell;
}

const lookup = (items, id) => items.find(item => item.id === id);
const sequence = size => Array.from({length: size}, (_, index) => index);
const bit = i => 1n << BigInt(i);
const has = (mask, i) => (BigInt(mask) & bit(i)) !== 0n;
const subtype = (first, second) => (BigInt(first) & BigInt(second)) === BigInt(first);
const equalMask = (first, second) => BigInt(first) === BigInt(second);
const indices = (mask, names) => sequence(names.length).filter(i => has(mask, i));
const members = (mask, names) => "{" + indices(mask, names).map(i => names[i]).join(", ") + "}";
const fullMask = size => bit(size) - 1n;
const isZero = value => value.every(coefficient => coefficient === "0");
const fits = (text, n) => text.length > n ? text.slice(0, n - 1) + "…" : text;
const yesNo = truth => truth ? "yes" : "no";

function scalar(value) {
  const terms = [];
  value.forEach((coefficient, i) => {
    if (coefficient === "0") return;
    const negative = coefficient.startsWith("-");
    const magnitude = negative ? coefficient.slice(1) : coefficient;
    const power = i ? "ζ" + (i > 1 ? "^" + i : "") : "";
    const term = (magnitude === "1" && power ? "" : magnitude + (power ? "·" : "")) + power;
    terms.push((negative ? "−" : terms.length ? "+" : "") + term);
  });
  return terms.join(" ") || "0";
}

function matrix(values, rowLabels, columnLabels, format = value => value, rowClasses) {
  return table(["", ...columnLabels], values.map((row, i) => [
    rowLabels[i], ...row.map(format)
  ]), {numeric: true, rowHead: true, rowClasses});
}

function coversOf(size, strictlyBelow) {
  const pairs = [];
  for (const a of sequence(size)) for (const b of sequence(size)) {
    if (strictlyBelow(a, b) && !sequence(size).some(c => strictlyBelow(a, c) && strictlyBelow(c, b))) {
      pairs.push([a, b]);
    }
  }
  return pairs;
}

function levels(size, covers) {
  const predecessors = sequence(size).map(() => []);
  for (const [a, b] of covers) predecessors[b].push(a);
  const rank = Array(size);
  function height(i) {
    if (rank[i] === undefined) rank[i] = Math.max(0, ...predecessors[i].map(j => height(j) + 1));
    return rank[i];
  }
  return sequence(size).map(height);
}

function interactiveSvgNode(group, label, selected, className, update) {
  group.setAttribute("class", className);
  group.setAttribute("role", "button");
  group.setAttribute("tabindex", "0");
  group.setAttribute("aria-label", label);
  group.setAttribute("aria-pressed", selected);
  group.addEventListener("click", () => update(false));
  group.addEventListener("keydown", event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      update(true);
    }
  });
}

function lattice(nodes, covers, selected, update, title, reverse = false, related = []) {
  if (!nodes.length) return el("p", "The poset is empty.", "note");
  const k = levels(nodes.length, covers);
  const top = Math.max(...k);
  const rows = sequence(top + 1).map(level => sequence(nodes.length).filter(i => k[i] === level));
  const maxSize = Math.max(...rows.map(row => row.length));
  const width = Math.max(300, 88 * maxSize + 34);
  const height = 66 * top + 86;
  const [shell, drawing] = graph(width, height, title, Math.max(240, width * .86));
  const positions = Array(nodes.length);
  rows.forEach((row, r) => row.forEach((index, j) => {
    positions[index] = [(j + 1) * width / (row.length + 1), 40 + 66 * (reverse ? r : top - r)];
  }));
  for (const [i, j] of covers) {
    const [x1, y1] = positions[i];
    const [x2, y2] = positions[j];
    drawing.append(svgElement("line", {
      x1, y1, x2, y2, class: "lattice-line" + (i === selected || j === selected ? " active" : "")
    }));
  }
  nodes.forEach(({short, label}, i) => {
    const [x, y] = positions[i];
    const group = svgElement("g", {transform: "translate(" + x + " " + y + ")"});
    interactiveSvgNode(group, label, i === selected,
      "lattice-node" + (i !== selected && related.includes(i) ? " related" : ""), keyboard => update(i, keyboard));
    group.append(svgElement("title", {}, label),
      svgElement("rect", {x: -34, y: -14, width: 68, height: 28, rx: 5}),
      svgElement("text", {"text-anchor": "middle", dy: ".35em"}, fits(short, 8)));
    drawing.append(group);
  });
  return shell;
}

function focusSelected(container, keyboard, paneIndex) {
  if (!keyboard) return;
  container.querySelectorAll('.lattice-node[aria-pressed="true"], .transfer-node[aria-pressed="true"]')
    [paneIndex]?.focus({preventScroll: true});
}

function relationView(record, result) {
  const root = el("div");
  const pair = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel("Left supports", "Set inclusion increases upward.");
  const [right, rightBody] = panel("Right supports", "Set inclusion increases upward.");
  const detail = card("Selected concept", "selection");
  let selected = 0;
  leftBody.classList.add("diagram");
  rightBody.classList.add("diagram");
  pair.append(left, right);
  root.append(heading("Concept lattice", record.id), pair, detail);
  const nodes = result.concepts.map(([extent, intent], i) => [{
    short: "L" + (i + 1) + " · " + indices(extent, record.left).length,
    label: "Left support " + members(extent, record.left)
  }, {
    short: "R" + (i + 1) + " · " + indices(intent, record.right).length,
    label: "Right support " + members(intent, record.right)
  }]);
  function draw() {
    leftBody.replaceChildren(lattice(nodes.map(x => x[0]), result.covers, selected,
      (i, keyboard) => select(i, keyboard, 0), "Left concept lattice"));
    rightBody.replaceChildren(lattice(nodes.map(x => x[1]), result.covers, selected,
      (i, keyboard) => select(i, keyboard, 1), "Right concept lattice", true));
    const concept = result.concepts[selected];
    if (!concept) return;
    const [extent, intent] = concept;
    detail.replaceChildren(el("h3", "Selected concept"), measure([
      ["Left support A", members(extent, record.left)],
      ["Right support A′", members(intent, record.right)],
      ["Galois closure", "A″ = A and (A′)″ = A′"]
    ]));
  }
  function select(i, keyboard, pane) {
    selected = i;
    draw();
    focusSelected(pair, keyboard, pane);
  }
  draw();
  return root;
}

function topologyDiagram(relation, topology, selected, update, related = []) {
  const quotient = topology.quotient;
  const reps = quotient.map(mask => indices(mask, relation.left)[0]);
  const covers = coversOf(reps.length, (a, b) => a !== b && has(topology.order[reps[a]], reps[b]));
  const nodes = quotient.map((mask, i) => {
    const support = indices(mask, relation.left);
    return {
      short: support.length === 1 ? relation.left[support[0]] : "[" + (i + 1) + "]",
      label: "Specialization class " + members(mask, relation.left)
    };
  });
  return lattice(nodes, covers, selected, update, "Specialization quotient", false, related);
}

function topologyView(record, result) {
  const root = el("div");
  const pair = el("div", undefined, "pane-grid");
  const [orderPane, orderBody] = panel("Specialization order", "x ≤ y when every open containing x contains y. Indistinguishable points share a node.");
  const [setsPane, setsBody] = panel("Open and closed sets", "Select either set to show its complement.");
  const detail = card("Selected open and closed pair", "selection");
  let selectedClass = -1;
  let selectedOpen = result.opens[0];
  orderBody.classList.add("diagram");
  pair.append(orderPane, setsPane);
  root.append(heading("Finite topology", record.id), pair, detail);
  function drawOrder() {
    orderBody.replaceChildren(topologyDiagram(record, result, selectedClass, (i, keyboard) => {
      selectedClass = i;
      drawOrder();
      drawSets();
      focusSelected(orderBody, keyboard, 0);
    }));
  }
  function drawSets() {
    const selection = selectedClass < 0 ? 0n : BigInt(result.quotient[selectedClass]);
    const universe = fullMask(record.left.length);
    const highlightedOpen = BigInt(selectedOpen);
    const highlightedClosed = universe ^ highlightedOpen;
    const openList = el("div", undefined, "set-list");
    const closedList = el("div", undefined, "set-list");
    result.opens.forEach((mask, i) => openList.append(button(members(mask, record.left),
      () => pick(mask, "#opens", i), equalMask(mask, highlightedOpen))));
    result.closed.forEach((mask, i) => closedList.append(button(members(mask, record.left),
      () => pick(universe ^ BigInt(mask), "#closed", i), equalMask(mask, highlightedClosed))));
    openList.id = "opens";
    closedList.id = "closed";
    setsBody.replaceChildren(el("strong", "Open sets"), openList, el("strong", "Closed sets"), closedList);
    if (selection !== 0n) setsBody.append(el("p",
      "Open sets containing " + members(selection, record.left) + " · " +
      result.opens.filter(mask => subtype(selection, mask)).map(mask => members(mask, record.left)).join(", "),
      "note"));
    detail.replaceChildren(el("h3", "Selected open and closed pair"), measure([
      ["Open set U", members(highlightedOpen, record.left)],
      ["Closed set X ∖ U", members(highlightedClosed, record.left)],
      ["Indistinguishability classes", result.quotient.map(mask => members(mask, record.left)).join(", ") || "∅"]
    ]));
  }
  function pick(mask, listId, i) {
    selectedOpen = mask;
    drawSets();
    setsBody.querySelectorAll(listId + " button")[i]?.focus({preventScroll: true});
  }
  drawOrder();
  drawSets();
  return root;
}

function examineMap(source, target, sourceSize, images) {
  const preimages = target.opens.map(mask => images.reduce(
    (preimage, image, x) => has(mask, image) ? preimage | bit(x) : preimage, 0n));
  const badOpen = preimages.map(mask => !source.opens.some(open => equalMask(mask, open)));
  const pairs = [];
  for (const x of sequence(sourceSize)) for (const y of sequence(sourceSize)) {
    const premise = has(source.order[x], y);
    const conclusion = has(target.order[images[x]], images[y]);
    pairs.push({x, y, premise, conclusion, failed: premise && !conclusion});
  }
  return {preimages, badOpen, pairs, continuous: !badOpen.some(Boolean),
          monotone: !pairs.some(pair => pair.failed)};
}

function mapClassLinks(sourceClasses, targetClasses, images) {
  const sourceToTarget = sourceClasses.map(() => []);
  const targetToSource = targetClasses.map(() => []);
  sourceClasses.forEach((source, i) => targetClasses.forEach((target, j) => {
    if (images.some((image, x) => has(source, x) && has(target, image))) {
      sourceToTarget[i].push(j);
      targetToSource[j].push(i);
    }
  }));
  return {sourceToTarget, targetToSource};
}

function mapView(record, result) {
  const src = lookup(raw.relations, record.source);
  const dst = lookup(raw.relations, record.target);
  const srcTopology = lookup(results.topologies, record.source);
  const dstTopology = lookup(results.topologies, record.target);
  const root = el("div");
  root.append(heading("Map preimages", record.id + " · " + record.source + " → " + record.target));
  const pair = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel("Source order", record.source + " · select a class to highlight its images.");
  const [right, rightBody] = panel("Target order", record.target + " · select a class to highlight classes meeting its preimage.");
  leftBody.classList.add("diagram");
  rightBody.classList.add("diagram");
  pair.append(left, right);
  const editor = card("Point images");
  const controls = el("div", undefined, "controls");
  const diagnosis = card("Continuity and monotonicity witnesses");
  diagnosis.id = "map-result";
  const tables = el("div", undefined, "subgrid");
  const quotient = card("Original final topology");
  editor.append(controls);
  root.append(pair, editor, diagnosis, tables, quotient);
  let images = [...record.table];
  let sourceSelection = -1;
  let targetSelection = -1;
  let selectedSide = -1;
  function drawOrders() {
    const links = mapClassLinks(srcTopology.quotient, dstTopology.quotient, images);
    const sourceRelated = selectedSide === 1 ? links.targetToSource[targetSelection] : [];
    const targetRelated = selectedSide === 0 ? links.sourceToTarget[sourceSelection] : [];
    leftBody.replaceChildren(topologyDiagram(src, srcTopology, sourceSelection, (i, keyboard) => {
      selectedSide = 0;
      sourceSelection = i;
      targetSelection = -1;
      drawOrders();
      focusSelected(leftBody, keyboard, 0);
    }, sourceRelated));
    rightBody.replaceChildren(topologyDiagram(dst, dstTopology, targetSelection, (i, keyboard) => {
      selectedSide = 1;
      targetSelection = i;
      sourceSelection = -1;
      drawOrders();
      focusSelected(rightBody, keyboard, 0);
    }, targetRelated));
  }
  function drawResults() {
    const edited = images.some((image, i) => image !== record.table[i]);
    const live = examineMap(srcTopology, dstTopology, src.left.length, images);
    const local = badge(edited ? "Edited · local recomputation" : "Original · supplied certificate", edited ? "edit" : "");
    diagnosis.dataset.continuous = live.continuous;
    diagnosis.dataset.monotone = live.monotone;
    const orderFailures = live.pairs.filter(pair => pair.failed).map(({x, y}) =>
      src.left[x] + " ≤ " + src.left[y] + " but " + dst.left[images[x]] + " ≰ " + dst.left[images[y]]);
    const openFailures = dstTopology.opens.flatMap((mask, i) => live.badOpen[i] ? [
      members(mask, dst.left) + " pulls back to " + members(live.preimages[i], src.left)
    ] : []);
    diagnosis.replaceChildren(el("h3", "Continuity and monotonicity witnesses"), local, measure([
      ["Continuous", yesNo(live.continuous)],
      ["Order-preserving", yesNo(live.monotone)],
      ["Agreement", yesNo(live.continuous === live.monotone)],
      ["Original certificate", "Continuous " + yesNo(result.continuous) + " · order-preserving " + yesNo(result.monotone)],
      ["Failed open preimages", openFailures.join("; ") || "None"],
      ["Failed order pairs", orderFailures.join("; ") || "None"]
    ]));
    const [preimages, preimagesBody] = panel("Preimages of every target open");
    preimagesBody.append(table(["Target open", "Source preimage", "Open?"], dstTopology.opens.map((mask, i) =>
      [members(mask, dst.left), members(live.preimages[i], src.left), yesNo(!live.badOpen[i])]),
      {rowClasses: live.badOpen.map(failed => failed ? "mismatch" : "")}));
    const [order, orderBody] = panel("Every ordered pair of source points");
    orderBody.append(table(["(x, y)", "x ≤ y", "f(x) ≤ f(y)", "Implication"], live.pairs.map(pair =>
      ["(" + src.left[pair.x] + ", " + src.left[pair.y] + ")", yesNo(pair.premise), yesNo(pair.conclusion),
        pair.failed ? "fails" : "holds"]), {rowClasses: live.pairs.map(pair => pair.failed ? "mismatch" : "")}));
    tables.replaceChildren(preimages, order);
    reset.disabled = !edited;
  }
  const reset = button("Reset images", () => {
    images = [...record.table];
    for (const [i, select] of [...controls.querySelectorAll("select")].entries()) select.value = images[i];
    sourceSelection = -1;
    targetSelection = -1;
    selectedSide = -1;
    drawOrders();
    drawResults();
  });
  for (const [x, name] of src.left.entries()) {
    controls.append(chooser("Image of " + name, dst.left, images[x], image => {
      images[x] = image;
      sourceSelection = srcTopology.quotient.findIndex(mask => has(mask, x));
      targetSelection = dstTopology.quotient.findIndex(mask => has(mask, image));
      selectedSide = -1;
      drawOrders();
      drawResults();
    }));
  }
  controls.append(reset);
  quotient.append(measure([
    ["All target sets with open preimage", result.quotient_opens.map(mask => members(mask, dst.left)).join(", ")],
    ["Quotient map", yesNo(result.quotient_map)]
  ]));
  const comparison = lookup(results.spatial, record.id + "/order");
  if (comparison) quotient.append(disclosure("Original order-task layouts", comparisonView(comparison)));
  drawOrders();
  drawResults();
  return root;
}

function orbitMask(mask, permutation) {
  return permutation.reduce((image, y, x) => has(mask, x) ? image | bit(y) : image, 0n);
}

function normalityStencil(operation, group, selected, g, onSelect) {
  const mask = group.subgroups[selected];
  const taskId = operation.id + "/" + mask;
  const task = lookup(results.tasks, taskId);
  const comparison = lookup(results.spatial, taskId);
  const n = operation.elements.length;
  const before = [];
  const after = [];
  const width = Math.max(330, 132 + 46 * n);
  const center = width / 2;
  const rowHeight = 24;
  const [shell, drawing] = graph(width, rowHeight * n + 29, "Mirror comparison of subgroup membership", width * .82);
  drawing.append(svgElement("line", {
    x1: center, x2: center, y1: 7, y2: rowHeight * n + 20, stroke: "#788e9c", "stroke-dasharray": "3 3"
  }));
  operation.table.forEach((multiply, conjugator) => {
    const y = 18 + conjugator * rowHeight;
    const row = svgElement("g", {});
    interactiveSvgNode(row, "Conjugate by " + operation.elements[conjugator],
      g === conjugator, "lattice-node", onSelect.bind(null, conjugator));
    row.append(svgElement("title", {}, operation.elements[conjugator]),
      svgElement("rect", {x: 4, y: y - 8, width: 50, height: 16, rx: 3}),
      svgElement("text", {x: 29, y: y + 4, "text-anchor": "middle"}, fits(operation.elements[conjugator], 6)));
    drawing.append(row);
    multiply.forEach((gx, x) => {
      const conjugate = operation.table[gx][group.inverses[conjugator]];
      const a = Number(has(mask, x));
      const b = Number(has(mask, conjugate));
      before.push(String(a));
      after.push(String(b));
      const lane = 16 + 21 * x;
      const color = a === b ? "#00655e" : "#a3382d";
      for (const [direction, value] of [[-1, a], [1, b]]) {
        const point = svgElement("circle", {cx: center + direction * (lane + 6 * value), cy: y, r: 3.6, fill: color});
        point.append(svgElement("title", {}, operation.elements[conjugator] + " · " +
          operation.elements[x] + " · " + (direction < 0 ? "x ∈ H" : "g x g⁻¹ ∈ H") + " = " + value));
        drawing.append(point);
      }
    });
  });
  const symmetric = before.every((value, i) => value === after[i]);
  const bound = task?.kind === "equal" && task.a.length === before.length &&
    before.every((value, i) => value === task.a[i] && after[i] === task.b[i]) &&
    comparison?.truth === symmetric && group.normal.some(value => equalMask(value, mask)) === symmetric;
  const block = el("div");
  block.dataset.reflection = symmetric;
  block.append(shell,
    el("p", "Each row fixes g and each mirrored lane fixes x. A dot is shifted away from the axis by six diagram units exactly when its membership bit is 1. The axis reflects the entire point set exactly when H is normal.", "note"),
    badge(symmetric ? "Reflection holds" : "Reflection fails", symmetric ? "" : "bad"),
    el("p", bound ? "All plotted bits match the certificate’s source-bound equality task." :
      "The plotted bits were computed from the raw operation table and its certified inverse indices.", "note"));
  if (comparison) block.append(disclosure("Compare the three certified layouts", comparisonView(comparison)));
  return block;
}

function permutationPicture(permutation, names, label) {
  const width = Math.max(260, 65 * permutation.length + 30);
  const [shell, drawing] = graph(width, 115, label, Math.max(220, width * .82));
  const position = i => (i + 1) * width / (permutation.length + 1);
  const colors = ["#00655e", "#736097", "#af572e", "#34759c", "#693d49", "#868236"];
  permutation.forEach((image, i) => {
    const path = svgElement("line", {x1: position(i), y1: 34, x2: position(image), y2: 79,
      stroke: colors[i % colors.length], "stroke-width": 2});
    path.append(svgElement("title", {}, names[i] + " → " + names[image]));
    drawing.append(path);
  });
  for (const [y, ty] of [[34, 19], [79, 100]]) names.forEach((name, i) => {
    const x = position(i);
    drawing.append(svgElement("circle", {cx: x, cy: y, r: 4, fill: "#233d49"}),
      svgElement("text", {x, y: ty, "text-anchor": "middle", class: "diagram-label"}, fits(name, 8)));
  });
  return shell;
}

function groupView(operation, group, algebra, algebraResult) {
  const root = el("div");
  const membersOf = mask => members(mask, operation.elements);
  const leftNodes = group.subgroups.map(mask => ({short: "H" + mask, label: "Subgroup " + membersOf(mask)}));
  const covers = coversOf(group.subgroups.length, (a, b) => a !== b && subtype(group.subgroups[a], group.subgroups[b]));
  const pair = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel("Subgroup lattice", "Subgroup inclusion increases upward.");
  const [right, rightBody] = algebra
    ? panel("Fixed-field lattice", "Field inclusion increases upward.")
    : panel("Conjugate subgroup lattice", "At right, send each subgroup H to gHg⁻¹.");
  leftBody.classList.add("diagram");
  rightBody.classList.add("diagram");
  pair.append(left, right);
  const detail = card("Subgroup and fixed field", "selection");
  const symmetry = card("Conjugation and normality");
  const action = card("Permutation action");
  const quotient = card("Quotient multiplication");
  const groupActions = raw.actions.filter(a => a.operation === operation.id && lookup(results.actions, a.id)?.valid);
  const actionChoices = groupActions.map(a => a.id);
  if (algebra) actionChoices.unshift("Roots of " + algebra.id);
  const initial = group.subgroups.findIndex(mask => !group.normal.some(value => equalMask(value, mask)));
  let selected = initial < 0 ? Math.min(1, group.subgroups.length - 1) : initial;
  let conjugator = group.identity;
  let actionChoice = 0;
  const controls = el("div", undefined, "controls");
  const conjugatorChooser = chooser("Conjugating element g", operation.elements, conjugator, index => {
    conjugator = index;
    draw();
  });
  const orbitStrip = el("div", undefined, "set-list");
  const stencil = el("div");
  const actionStrip = el("div");
  symmetry.append(controls, orbitStrip, stencil);
  controls.append(conjugatorChooser);
  if (actionChoices.length > 1) action.append(chooser("Action", actionChoices, actionChoice, i => {
    actionChoice = i;
    drawAction();
  }));
  action.append(actionStrip);
  root.append(heading(algebra ? "Subgroups and fixed fields" : "Subgroups and conjugation",
    algebra ? algebra.id + " · operation " + operation.id : operation.id), pair, detail, symmetry);
  if (actionChoices.length) root.append(action);
  root.append(quotient);
  function select(i, keyboard, pane) {
    selected = i;
    draw();
    focusSelected(pair, keyboard, pane);
  }
  function chooseConjugator(i, keyboard) {
    conjugator = i;
    conjugatorChooser.querySelector("select").value = i;
    draw();
    focusSelected(stencil, keyboard, 0);
  }
  function drawAction() {
    if (!actionChoices.length) return;
    const rootAction = algebra && actionChoice === 0;
    const selectedAction = rootAction ? null : groupActions[actionChoice - Number(Boolean(algebra))];
    const permutation = rootAction ? algebraResult.root_permutations[conjugator] : selectedAction.table[conjugator];
    const names = rootAction ? algebra.roots.map((_, i) => "r" + (i + 1)) : selectedAction.points;
    actionStrip.replaceChildren(el("p", "Images under " + operation.elements[conjugator], "note"),
      permutationPicture(permutation, names, "Permutation of points by the selected element"),
      table(["Point", "Image", ...(rootAction ? ["Exact root coordinates"] : [])], names.map((name, i) =>
        [name, names[permutation[i]], ...(rootAction ? [algebra.roots[i].join(", ")] : [])])));
    if (rootAction) {
      const field = algebraResult.fixed_spaces[selected];
      actionStrip.append(measure([
        ["Root orbits under H", field.root_orbits.map(mask => members(mask, names)).join(", ")],
        ["Factor coefficient order", "constant term first; entries are exact ambient basis coordinates"]
      ]));
      const factors = el("div");
      field.factors.forEach((factor, i) => {
        factors.append(el("p", "Orbit " + members(field.root_orbits[i], names), "note"),
          matrix(factor, factor.map((_, j) => "T^" + j), algebra.basis));
      });
      actionStrip.append(disclosure("Exact orbit factorization", factors));
    } else {
      const actionResult = lookup(results.actions, selectedAction.id);
      actionStrip.append(measure([["Fixed points of g", members(actionResult.fixed[conjugator], names)],
        ["Orbits of the whole action", actionResult.orbits.map(mask => members(mask, names)).join(", ")]]));
    }
  }
  function draw() {
    const mask = group.subgroups[selected];
    const conjugates = group.orbits.find(orbit => orbit.some(value => equalMask(value, mask)));
    const related = group.subgroups.flatMap((subgroup, i) =>
      conjugates.some(value => equalMask(value, subgroup)) ? [i] : []);
    const perm = group.conjugations[conjugator];
    const field = algebraResult?.fixed_spaces[selected];
    const rightNodes = algebra ? algebraResult.fixed_spaces.map((entry, i) => ({
      short: "F" + entry.subgroup + " · " + entry.degree,
      label: "Fixed field of " + membersOf(group.subgroups[i]) + ", degree " + entry.degree
    })) : group.subgroups.map(subgroup => {
      const image = orbitMask(subgroup, perm);
      return {short: "H" + image, label: "Conjugate subgroup " + membersOf(image)};
    });
    leftBody.replaceChildren(lattice(leftNodes, covers, selected,
      (i, keyboard) => select(i, keyboard, 0), "Subgroups ordered by inclusion", false, related));
    rightBody.replaceChildren(lattice(rightNodes, covers, selected,
      (i, keyboard) => select(i, keyboard, 1), algebra ? "Fixed fields ordered by inclusion" : "Conjugate subgroups",
      Boolean(algebra), related));
    const normal = group.normal.some(value => equalMask(value, mask));
    const characteristic = group.characteristic.some(value => equalMask(value, mask));
    detail.replaceChildren(el("h3", algebra ? "Selected subgroup and fixed field" : "Selected subgroup"), measure([
      ["H", membersOf(mask)],
      ["gHg⁻¹", membersOf(orbitMask(mask, perm))],
      ["Normal", yesNo(normal) + " · invariant under every inner automorphism"],
      ["Characteristic", yesNo(characteristic) + " · invariant under every abstract automorphism"],
      ...(field ? [
        ["Fixed-field degree over ℚ", String(field.degree)],
        ["Pointwise stabilizer", membersOf(field.pointwise_stabilizer)],
        ["Setwise stabilizer", membersOf(field.setwise_stabilizer)]
      ] : [])
    ]));
    if (field) detail.append(el("p", "Exact rational RREF basis of the fixed field", "note"),
      matrix(field.basis, field.basis.map((_, i) => "v" + (i + 1)), algebra.basis));
    orbitStrip.replaceChildren(...conjugates.map((subgroup, i) => {
      const control = button("H" + subgroup + " " + membersOf(subgroup), () => {
        selected = group.subgroups.findIndex(value => equalMask(value, subgroup));
        draw();
        orbitStrip.children[i]?.focus({preventScroll: true});
      }, equalMask(subgroup, mask));
      return control;
    }));
    stencil.replaceChildren(normalityStencil(operation, group, selected, conjugator, chooseConjugator));
    const factor = group.quotients.find(entry => equalMask(entry.kernel, mask));
    quotient.hidden = !factor;
    if (factor) {
      const labels = factor.cosets.map((_, i) => "C" + (i + 1));
      quotient.replaceChildren(el("h3", "Quotient multiplication"), measure(factor.cosets.map((coset, i) =>
        [labels[i], membersOf(coset)])), matrix(factor.table, labels, labels, i => labels[i]));
    }
    drawAction();
  }
  draw();
  return root;
}

function rational(value) {
  const [numerator, denominator = "1"] = String(value).split("/");
  return [BigInt(numerator), BigInt(denominator)];
}

function reciprocal(value) {
  const [n, d] = rational(value);
  return n === 1n ? String(d) : d + "/" + n;
}

function plotNumber(value) {
  const [n, d] = rational(value);
  return Number(n) / Number(d);
}

function complexCoordinate(value, component, order) {
  if (value.slice(1).every(x => x === "0")) return {
    label: component === "real" ? value[0] : "0",
    position: component === "real" ? plotNumber(value[0]) : 0
  };
  const trig = component === "real" ? Math.cos : Math.sin;
  return {
    label: (component === "real" ? "Re(" : "Im(") + scalar(value) + ")",
    position: value.reduce((sum, coefficient, k) =>
      sum + plotNumber(coefficient) * trig(2 * Math.PI * k / order), 0)
  };
}

function sectionPicture(x, y, xLabel, yLabel) {
  const width = 360;
  const height = 250;
  const ox = width / 2;
  const oy = 115;
  const max = Math.max(1, Math.abs(x.position), Math.abs(y.position));
  const canPlot = Number.isFinite(max);
  const a = canPlot ? 83 * (x.position / max) : 0;
  const b = canPlot ? 83 * (y.position / max) : 0;
  const [shell, drawing] = graph(width, height, "Coordinate section, x " + x.label + ", y " + y.label, 255);
  drawing.append(svgElement("line", {x1: 35, y1: oy, x2: 325, y2: oy, stroke: "#8ca2a8"}),
    svgElement("line", {x1: ox, y1: 16, x2: ox, y2: 211, stroke: "#8ca2a8"}),
    svgElement("text", {x: 32, y: 229, class: "diagram-label"}, "x · " + fits(xLabel, 38)),
    svgElement("text", {x: 32, y: 244, class: "diagram-label"}, "y · " + fits(yLabel, 38)));
  if (canPlot) drawing.append(
    svgElement("polyline", {
      points: [ox + a + "," + oy, ox + a + "," + (oy - b), ox + "," + (oy - b)].join(" "),
      stroke: "#9880b5", "stroke-width": 1.55, fill: "none", "stroke-dasharray": "4 4"
    }),
    svgElement("line", {x1: ox, y1: oy, x2: ox + a, y2: oy - b, stroke: "#00655e", "stroke-width": 2.5}),
    svgElement("circle", {cx: ox + a, cy: oy - b, r: 5, fill: "#00655e"}));
  if (!canPlot) shell.append(el("p", "The coordinates exceed the drawing range. Exact values appear below.", "note"));
  return shell;
}

function samplesView(record, result) {
  const root = el("div");
  const controls = el("div", undefined, "controls");
  const picture = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel("Orthogonal coordinate section",
    "The plot uses one common scale for the two displayed real axes.");
  const [right, rightBody] = panel("Exact sample coefficients", "cᵢ = ⟨v, χᵢ⟩ in the weighted inner product.");
  const sampleData = card("Sample and reconstruction");
  const axes = record.rows.flatMap((name, i) => [
    {label: "Re " + name, component: "real", row: i},
    {label: "Im " + name, component: "imaginary", row: i}
  ]);
  let sample = 0;
  let xAxis = 0;
  let yAxis = axes.length > 2 ? 2 : 1;
  const names = record.samples.map(entry => entry.id);
  const xChooser = chooser("Horizontal axis", axes.map(axis => axis.label), xAxis, i => {
    xAxis = i;
    if (yAxis === i) yAxis = axes.findIndex((_, j) => j !== i);
    draw();
  });
  const yChooser = chooser("Vertical axis", axes.map(axis => axis.label), yAxis, i => {
    yAxis = i;
    if (xAxis === i) xAxis = axes.findIndex((_, j) => j !== i);
    draw();
  });
  controls.append(chooser("Sample vector", names, sample, i => {
    sample = i;
    draw();
  }));
  if (result.orthonormal && axes.length) controls.append(xChooser, yChooser);
  picture.append(left, right);
  root.append(controls, picture, sampleData);
  if (!result.orthonormal || !axes.length) left.hidden = true;
  leftBody.classList.add("diagram");
  function draw() {
    const entry = result.samples[sample];
    const input = record.samples[sample];
    if (result.orthonormal && axes.length) {
      xChooser.querySelector("select").value = xAxis;
      yChooser.querySelector("select").value = yAxis;
      const coords = [axes[xAxis], axes[yAxis]].map(axis =>
        complexCoordinate(entry.coefficients[axis.row], axis.component, record.cyclotomic));
      leftBody.replaceChildren(sectionPicture(...coords, axes[xAxis].label, axes[yAxis].label),
        measure([[axes[xAxis].label, coords[0].label], [axes[yAxis].label, coords[1].label],
          ["Omitted axes", String(axes.length - 2)]]));
    }
    const scalarRows = entry.coefficients.map((coefficient, i) => [
      record.rows[i], scalar(coefficient),
      result.orthonormal ? scalar(coefficient) + " · " + record.rows[i] : "—"
    ]);
    rightBody.replaceChildren(table(["Row χᵢ", "Exact cᵢ", "Orthogonal term"], scalarRows, {
      rowHead: true, rowClasses: scalarRows.map((_, i) =>
        result.orthonormal && [axes[xAxis]?.row, axes[yAxis]?.row].includes(i) ? "highlight" : "")
    }), el("p", result.orthonormal
      ? "The full projection is Σ cᵢχᵢ. Its squared norm is Σ |cᵢ|²; this plot displays two real coordinates."
      : "The report gives exact inner products and the reconstruction expression. Projection requires orthonormal rows.", "note"));
    sampleData.replaceChildren(el("h3", "Sample and reconstruction"),
      measure([["Sample", input.id], ["Permutation character verified", yesNo(entry.permutation_character)],
        ["Squared residual norm", scalar(entry.residual_norm)]]),
      matrix([input.values, entry.reconstruction], ["v", "Σ cᵢχᵢ"], record.cols, scalar));
  }
  draw();
  return root;
}

function pairingView(record, result) {
  const root = el("div");
  const rowBadge = badge(result.orthonormal ? "Orthonormal rows" : "Row Gram differs from identity",
    result.orthonormal ? "" : "bad");
  root.append(heading("Pairing and orthogonality", record.id + " · operation " + record.operation, rowBadge));
  const rawPairing = card("Pairing values");
  rawPairing.append(measure([
    ["Scalar field", "ℚ(ζ" + record.cyclotomic + ") · ζ = exp(2πi/" + record.cyclotomic + ")"],
    ["Column weights", record.weights.join(", ")],
    ["Complete orthonormal system", yesNo(result.complete)],
    ["Genuine irreducible characters", yesNo(result.characters)]
  ]), matrix(record.values, record.rows, record.cols, scalar));
  root.append(rawPairing);
  const pair = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel("Weighted row Gram", "X W X* with W = diag(w).");
  const [right, rightBody] = panel("Column Gram", "X*X; expected diagonal entries 1/w for a complete system.");
  leftBody.append(matrix(result.row_gram, record.rows, record.rows, scalar));
  rightBody.append(matrix(result.column_gram, record.cols, record.cols, scalar),
    el("p", "Expected diagonal · " + record.weights.map(reciprocal).join(", "), "note"));
  pair.append(left, right);
  root.append(pair);
  if (record.samples.length) root.append(samplesView(record, result));
  if (result.central_idempotents.length) {
    const operation = lookup(raw.operations, record.operation);
    root.append(disclosure("Central idempotents in the group algebra",
      matrix(result.central_idempotents, record.rows, operation.elements, scalar)));
  }
  const comparison = lookup(results.spatial, record.id + "/gram");
  if (comparison) root.append(disclosure("Compare the three exact Gram layouts", comparisonView(comparison)));
  return root;
}

function transferView(record, result) {
  const source = lookup(raw.pairings, record.source);
  const target = lookup(raw.pairings, record.target);
  const genuine = result.restriction_valid && lookup(results.pairings, source.id).characters &&
    lookup(results.pairings, target.id).characters;
  const root = el("div");
  root.append(heading(genuine ? "Induction and restriction" : "Linear map and adjoint",
    record.id + " · " + source.id + " → " + target.id,
    badge(result.reciprocity ? "Reciprocity verified" : "Reciprocity failed", result.reciprocity ? "" : "bad")));
  const interaction = card(genuine ? "Character correspondence" : "Row correspondence");
  const diagram = el("div");
  const details = el("div");
  const diagramControls = el("div", undefined, "controls");
  diagram.id = "transfer-diagram";
  details.id = "transfer-weights";
  interaction.append(el("p", "Select a row at either end to read every coefficient against the other end. Lines mark nonzero coefficients.", "note"), diagramControls, diagram, details);
  const matrices = el("div", undefined, "pane-grid");
  const [left, leftBody] = panel(genuine ? "Restriction on columns" : "Forward map on columns", "Target columns by source columns.");
  const [right, rightBody] = panel(genuine ? "Induction on columns" : "Weighted adjoint on columns", "Source columns by target columns.");
  leftBody.append(matrix(record.matrix, target.cols, source.cols, scalar));
  rightBody.append(matrix(result.adjoint, source.cols, target.cols, scalar));
  matrices.append(left, right);
  root.append(interaction, matrices);
  let side = 0;
  let selected = source.rows.length ? 0 : -1;
  let other = -1;
  const labels = [source.rows, target.rows];
  const y = index => 55 + 37 * index;
  const columns = [67, 433];
  const coefficients = (s, t) => result.coefficients[t][s];
  const hasEdge = (s, t) => !isZero(coefficients(s, t));
  for (const i of [0, 1]) diagramControls.append(chooser(i ? "Target row" : "Source row",
    ["Choose a row", ...labels[i]], i === side && selected >= 0 ? selected + 1 : 0, j => {
      side = i;
      selected = j - 1;
      other = -1;
      draw();
    }));
  function draw() {
    const height = 59 + 37 * Math.max(source.rows.length, target.rows.length, 1);
    const [shell, drawing] = graph(500, height, "Source and target rows with nonzero edges", 305);
    drawing.append(svgElement("text", {x: columns[0], y: 23, class: "diagram-label", "text-anchor": "middle"}, "Source rows"),
      svgElement("text", {x: columns[1], y: 23, class: "diagram-label", "text-anchor": "middle"}, "Target rows"));
    function isSelected(s, t) {
      return selected >= 0 && (side === 0 ? selected === s : selected === t);
    }
    source.rows.forEach((name, s) => target.rows.forEach((destination, t) => {
      if (!hasEdge(s, t)) return;
      const active = isSelected(s, t);
      const path = svgElement("line", {x1: columns[0] + 44, x2: columns[1] - 44, y1: y(s), y2: y(t),
        stroke: active ? "#00655e" : "#b1c4c7", "stroke-width": active ? 2.4 : 1});
      path.append(svgElement("title", {}, name + " → " + destination + " · " + scalar(coefficients(s, t))));
      drawing.append(path);
    }));
    labels.forEach((names, pane) => names.forEach((name, i) => {
      const group = svgElement("g", {transform: "translate(" + columns[pane] + " " + y(i) + ")"});
      const related = selected >= 0 && pane !== side &&
        (side === 0 ? hasEdge(selected, i) : hasEdge(i, selected));
      interactiveSvgNode(group, (pane ? "Target row " : "Source row ") + name,
        pane === side && i === selected, "transfer-node" + (related ? " related" : ""), keyboard => {
          const previous = pane !== side ? selected : -1;
          side = pane;
          selected = i;
          other = previous;
          draw();
          focusSelected(diagram, keyboard, 0);
        });
      group.append(svgElement("title", {}, name), svgElement("rect", {x: -44, y: -13, width: 88, height: 26, rx: 4}),
        svgElement("text", {"text-anchor": "middle", dy: ".35em"}, fits(name, 11)));
      drawing.append(group);
    }));
    for (const [i, input] of [...diagramControls.querySelectorAll("select")].entries()) {
      input.value = i === side && selected >= 0 ? selected + 1 : 0;
    }
    diagram.replaceChildren(shell);
    if (selected < 0) {
      details.replaceChildren(el("p", "Select a source or target row.", "note"));
      return;
    }
    const rows = labels[1 - side].map((_, i) => {
      const s = side === 0 ? selected : i;
      const t = side === 0 ? i : selected;
      const value = scalar(coefficients(s, t));
      return [source.rows[s], target.rows[t], value, result.reciprocity ? value : "unverified"];
    });
    details.replaceChildren(table(["Source row χ", "Target row ψ", "⟨Mχ, ψ⟩", "⟨χ, M†ψ⟩"], rows,
      {rowClasses: rows.map((_, i) => i === other ? "highlight" : "")}));
  }
  draw();
  return root;
}

function lessRational(a, b) {
  return a[0] * b[1] < b[0] * a[1];
}

function normalizedCoordinate(value, low, high) {
  if (!lessRational(low, high)) return .5;
  const offset = value[0] * low[1] - low[0] * value[1];
  const span = high[0] * low[1] - low[0] * high[1];
  return Number(offset * high[1] * 1000000n / (span * value[1])) / 1000000;
}

function coordinateRange(values) {
  return values.reduce(([low, high], value) => [
    lessRational(value, low) ? value : low, lessRational(high, value) ? value : high
  ], [values[0], values[0]]);
}

function layoutPicture(layout) {
  if (!layout.points.length && !layout.rectangles.length) {
    return el("p", "The layout has no marks.", "note");
  }
  const xValues = layout.points.map(point => point[0]);
  const yValues = layout.points.map(point => point[1]);
  for (const [xmin, ymin, xmax, ymax] of layout.rectangles) {
    xValues.push(xmin, xmax);
    yValues.push(ymin, ymax);
  }
  const xBounds = coordinateRange(xValues.map(rational));
  const yBounds = coordinateRange(yValues.map(rational));
  const width = 480;
  const padding = 25;
  const height = Math.min(460, Math.max(124, 60 + 12 * Math.max(layout.points.length, layout.rectangles.length)));
  const tx = x => padding + (width - 2 * padding) * normalizedCoordinate(rational(x), ...xBounds);
  const ty = y => height - padding - (height - 2 * padding) * normalizedCoordinate(rational(y), ...yBounds);
  const [root, drawing] = graph(width, height, layout.name + " layout", 270);
  if (layout.native === "reflection") {
    const axis = tx("0");
    drawing.append(svgElement("line", {x1: axis, x2: axis, y1: 9, y2: height - 9,
      stroke: "#78919a", "stroke-dasharray": "4 4"}));
  }
  for (const [xmin, ymin, xmax, ymax] of layout.rectangles) {
    const rect = svgElement("rect", {x: tx(xmin), y: ty(ymax), width: tx(xmax) - tx(xmin),
      height: ty(ymin) - ty(ymax), fill: "#def2ee", stroke: "#a6c9c5", "stroke-width": .6});
    rect.append(svgElement("title", {}, "[" + xmin + ", " + xmax + "] × [" + ymin + ", " + ymax + "]"));
    drawing.append(rect);
  }
  layout.points.forEach(([x, y], i) => {
    const value = layout.values[i];
    const point = svgElement("circle", {cx: tx(x), cy: ty(y), r: layout.points.length > 65 ? 1.6 : 3.3,
      fill: "#00655e"});
    point.append(svgElement("title", {}, "(" + x + ", " + y + ")" + (value === undefined ? "" : " · " + value)));
    drawing.append(point);
    if (value !== undefined && layout.points.length <= 20) {
      const anchor = tx(x) < width / 2 ? "start" : "end";
      drawing.append(svgElement("text", {x: tx(x) + (anchor === "start" ? 9 : -9), y: ty(y) + 4,
        "text-anchor": anchor, class: "diagram-label"}, value));
    }
  });
  return root;
}

function comparisonView(comparison) {
  const root = el("div");
  root.append(el("p", "The frontier minimizes each exact metric across the three declared candidates. Equal metric vectors remain on the frontier together.", "note"),
    badge(comparison.truth ? "Task holds" : "Task fails", comparison.truth ? "" : "bad"));
  const names = {summary: "Summary", paired: "Paired scalars", spatial: "Spatial"};
  const headers = ["Layout", "Native test", "Sequential", "Parallel", "Marks", "Area", "Crossings", "Derived cells", "Frontier"];
  const rows = comparison.layouts.map(layout => [
    names[layout.name], layout.native, layout.sequential, layout.parallel, layout.marks, layout.area,
    layout.crossings, layout.derived_answer_cells, yesNo(comparison.frontier.includes(layout.name))
  ]);
  root.append(table(headers, rows, {rowHead: true, rowClasses: comparison.layouts.map(layout =>
    comparison.frontier.includes(layout.name) ? "highlight" : "")}));
  const body = el("div");
  const options = el("div", undefined, "controls");
  const starting = comparison.layouts.findIndex(layout => layout.name === "spatial");
  options.append(chooser("Layout", comparison.layouts.map(layout => names[layout.name]), starting, draw));
  root.append(options, body, el("p",
    "Parallel counts assume the declared ideal primitive. Exact coordinates and metric values are in the certificate. SVG coordinates are scaled for display.", "note"));
  function draw(i) {
    const layout = comparison.layouts[i];
    body.replaceChildren(layoutPicture(layout));
    const nativeExplanation = {
      reflection: "Reflection fixes the point set across the dashed axis exactly when the paired scalars agree.",
      enclosure: "Each point lies in its own rectangle exactly when the corresponding inclusion implication holds.",
      scalar: layout.name === "summary"
        ? "Each cell is a derived discrepancy. Zero means the corresponding comparison holds."
        : "Each row displays two attached source values for a scalar comparison."
    };
    body.append(el("p", nativeExplanation[layout.native], "note"));
  }
  if (starting >= 0) draw(starting);
  return root;
}

function comparisonsView() {
  const root = el("div");
  root.append(heading("Spatial Pareto comparisons", "Six exact metrics · three candidates per source task"));
  const content = card("Select a source task");
  const body = el("div");
  const initial = results.spatial.findIndex(item => !item.truth);
  const selected = initial === -1 ? 0 : initial;
  const controls = el("div", undefined, "controls");
  controls.append(chooser("Source task", results.spatial.map(item => item.id), selected, draw));
  content.append(controls, body);
  root.append(content);
  function draw(i) {
    body.replaceChildren(comparisonView(results.spatial[i]));
  }
  draw(selected);
  return root;
}

function ledgerView() {
  const root = el("div");
  root.append(heading("Law ledger", "A · absorbed under the declared grammar   E · externally checked   U · unestablished"));
  const content = card("Declared laws and proof references");
  content.append(table(["Grammar", "Law", "Tier", "Source binding", "Proof", "Counterexample"], results.ledger.map(entry => [
    entry.grammar, entry.law, entry.tier, entry.source_binding, entry.proof,
    entry.counterexample === null ? "—" : JSON.stringify(entry.counterexample)
  ]), {rowHead: true}));
  root.append(content);
  return root;
}

const sources = [
  ["Fields and groups", () => [
    ...results.algebras.map(result => {
      const algebra = lookup(raw.algebras, result.id);
      const operation = lookup(raw.operations, algebra.operation);
      const group = lookup(results.groups, algebra.operation);
      return ["Field " + result.id, () => groupView(operation, group, algebra, result)];
    }),
    ...results.groups.filter(group => group.valid && !results.algebras.some(entry =>
      lookup(raw.algebras, entry.id).operation === group.id)).map(group =>
      ["Group " + group.id, () => groupView(lookup(raw.operations, group.id), group)])
  ]],
  ["Pairings", () => [
    ...results.pairings.map(result => ["Pairing " + result.id, () => pairingView(lookup(raw.pairings, result.id), result)]),
    ...results.linear_maps.map(result => ["Adjoint " + result.id, () => transferView(lookup(raw.linear_maps, result.id), result)])
  ]],
  ["Relations and maps", () => [
    ...results.relations.map(result => ["Relation " + result.id, () => relationView(lookup(raw.relations, result.id), result)]),
    ...results.topologies.filter(result => result.valid).map(result =>
      ["Topology " + result.id, () => topologyView(lookup(raw.relations, result.id), result)]),
    ...results.maps.filter(result => result.valid !== false).map(result =>
      ["Map " + result.id, () => mapView(lookup(raw.maps, result.id), result)])
  ]],
  ["Certificate", () => [
    ...(results.spatial.length ? [["Spatial comparisons", comparisonsView]] : []),
    ...(results.ledger.length ? [["Law ledger", ledgerView]] : [])
  ]]
];

function openView(control, render) {
  if (active) active.removeAttribute("aria-current");
  active = control;
  if (control) control.setAttribute("aria-current", "page");
  const footer = el("div");
  footer.id = "footer";
  footer.append(document.createTextNode("Bound input SHA-256 "), el("code", certificate.input_sha256));
  view.replaceChildren(render(), footer);
}

function selectDataset(index) {
  ({raw, certificate} = datasets[index]);
  results = certificate.results;
  datasetControl.value = index;
  nav.replaceChildren();
  let first;
  for (const [title, items] of sources) {
    const choices = items();
    if (!choices.length) continue;
    const section = el("section", undefined, "nav-section");
    section.append(el("h2", title));
    for (const [label, render] of choices) {
      const item = el("button", label);
      item.type = "button";
      item.addEventListener("click", () => openView(item, render));
      if (!first) first = [item, render];
      section.append(item);
    }
    nav.append(section);
  }
  if (first) openView(...first);
  else openView(null, () => heading("No derived views", "This input supplies no applicable structural blocks."));
}

function startGallery() {
  datasets = parsePayload(document.getElementById("gallery-data").textContent);
  view = document.getElementById("view");
  nav = document.getElementById("navigation");
  datasetControl = document.getElementById("dataset");
  datasets.forEach((_, index) => {
    const option = el("option", "Input " + (index + 1));
    option.value = index;
    datasetControl.append(option);
  });
  document.getElementById("dataset-label").hidden = datasets.length < 2;
  datasetControl.addEventListener("change", () => selectDataset(Number(datasetControl.value)));
  selectDataset(0);
}

if (typeof document !== "undefined") startGallery();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
