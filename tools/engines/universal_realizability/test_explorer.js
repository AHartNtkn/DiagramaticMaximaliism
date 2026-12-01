#!/usr/bin/env node
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const vm = require("node:vm");
const {spawnSync} = require("node:child_process");

const ROOT = __dirname;
const sourcePath = path.join(ROOT, "explorer.js");
const compilerPath = path.join(ROOT, "compiler.py");
assert.ok(fs.existsSync(sourcePath), "explorer.js must implement the independent browser interpreter");
assert.ok(fs.existsSync(compilerPath), "compiler.py must produce the complete offline explorer");
const source = fs.readFileSync(sourcePath, "utf8");
const context = vm.createContext({console});
vm.runInContext(source, context, {filename: sourcePath, timeout: 10000});
const api = context.Q83Explorer;
assert.equal(typeof api?.summarize, "function");
assert.equal(typeof api?.mount, "function");
assert.equal(typeof api?.parseJSON, "function");

function plain(value) {
    if (Array.isArray(value)) return Array.from(value, plain);
    if (value !== null && typeof value === "object") {
        return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, plain(item)]));
    }
    return value;
}

function stringifyExact(value) {
    if (typeof value === "bigint") return value.toString();
    if (Array.isArray(value)) return "[" + value.map(stringifyExact).join(",") + "]";
    if (value !== null && typeof value === "object") return "{" + Object.entries(value).map(([key, item]) => JSON.stringify(key) + ":" + stringifyExact(item)).join(",") + "}";
    return JSON.stringify(value);
}

const python = spawnSync("python3", ["-c", [
    "import json, pathlib, sys",
    "root = pathlib.Path(sys.argv[1])",
    "sys.path.insert(0, str(root))",
    "import checker, kernel",
    "entries = []",
    "for path in sorted((root / 'fixtures').glob('*.json')):",
    "    document = checker.read_json(path)",
    "    entries.append({'file': path.name, 'document': document, 'report': kernel.analyze(document)})",
    "print(json.dumps({'schema': 'q83.explorer/1', 'entries': entries}, ensure_ascii=False))",
].join("\n"), ROOT], {encoding: "utf8", maxBuffer: 64 * 1024 * 1024});
assert.equal(python.status, 0, python.stderr || python.stdout);
const bundle = api.parseJSON(python.stdout);
assert.ok(bundle.entries.length > 0, "the test must discover real fixtures");
const independentFields = ["schema", "law_truth", "absorption", "tiers", "galois", "morphisms", "cochains", "metrics", "lenses", "pareto"];
for (const entry of bundle.entries) {
    const summary = api.summarize(entry.document);
    assert.deepEqual(Object.keys(summary).sort(), independentFields.slice().sort(), "independent field inventory");
    for (const field of independentFields) {
        assert.deepEqual(plain(summary[field]), plain(entry.report[field]), `${entry.file}: browser ${field} differs from the Python report`);
    }
    assert.deepEqual(plain(api.summarize({...entry.document, name: "Renamed fixture without arithmetic significance"})), plain(summary), "fixture names must not select an implementation");
}

// Numeric JSON tokens are preserved before any rational calculation.
const large = api.parseJSON('{"positive":9007199254740993,"negative":-9007199254740995,"safe":17}');
assert.equal(large.positive, 9007199254740993n);
assert.equal(large.negative, -9007199254740995n);
assert.equal(large.safe, 17);
for (const invalid of ['{"x":1,"x":2}', '{"x":1.5}', '{"x":1e3}', '[01]', '{"x":}', '[1] trailing']) {
    assert.throws(() => api.parseJSON(invalid), undefined, `invalid exact JSON accepted: ${invalid}`);
}
const exactDocument = api.parseJSON('{"schema":"q83.substrate/1","name":"Exact numeric regression","laws":[],"media":[{"id":"large","sorts":{"S":2},"operations":{},"metric":{"points":[[9007199254740993],[9007199254740994]],"labels":[0,1],"charts":[0,1]}}],"queries":[[]]}');
const exact = api.summarize(exactDocument).metrics.large;
assert.equal(exact.delta, "1");
assert.equal(exact.diameter, "1");
assert.equal(exact.mu, "1/2");
assert.equal(exact.packing_capacity, 2);
assert.equal(exact.sharp_mu_bound, "1/2");
exactDocument.media[0].metric.points = [["0"], ["1/100000000000000000000000000000000000000000000000000"]];
const tiny = api.summarize(exactDocument).metrics.large;
assert.equal(tiny.delta, "1/100000000000000000000000000000000000000000000000000");
assert.equal(tiny.mu, "1/2");
exactDocument.media[0].metric = {points: [[0], [1], ["1000000000000000000000"]], labels: [0, 1, 2], charts: [0, 0, 1]};
const largeCapacity = api.summarize(exactDocument).metrics.large;
assert.equal(largeCapacity.packing_capacity, 1000000000000000000001n);
assert.equal(largeCapacity.sharp_mu_bound, "1/4");
assert.equal(api.parseJSON(stringifyExact(largeCapacity)).packing_capacity, 1000000000000000000001n);

// A field modulus is an integer-typed schema value, not a rational scalar.
const modularCochain = {id: "modulus-regression", direction: "cochain", degree: 0, kind: "modular", previous: [[0]], next: [[0]], value: [0], n_previous: 1};
for (const modulus of ["3/2", "3", "3/1", 1.5, true, null, undefined, 0, 1, 4, 4n, -3, -3n]) {
    assert.throws(() => api.summarize({...exactDocument, cochains: [{...modularCochain, modulus}]}), undefined, `invalid modulus accepted: ${String(modulus)}`);
}
for (const modulus of [2, 3, 5, 2n, 3n, 5n]) {
    assert.equal(api.summarize({...exactDocument, cochains: [{...modularCochain, modulus}]}).cochains[modularCochain.id].closed, true);
}

class MockNode {
    constructor(tagName, ownerDocument, namespaceURI = null) {
        this.tagName = tagName;
        this.ownerDocument = ownerDocument;
        this.namespaceURI = namespaceURI;
        this.children = [];
        this.attributes = {};
        this.listeners = new Map();
        this.parentNode = null;
        this.value = "";
        this.disabled = false;
        this.id = "";
        this._text = "";
    }
    set textContent(value) { this._text = String(value); this.replaceChildren(); }
    get textContent() { return this._text + this.children.map(child => child.textContent).join(""); }
    appendChild(child) {
        if (child.parentNode) {
            child.parentNode.children = child.parentNode.children.filter(node => node !== child);
        }
        child.parentNode = this;
        this.children.push(child);
        return child;
    }
    append(...children) {
        for (const child of children) this.appendChild(typeof child === "string" ? this.ownerDocument.createTextNode(child) : child);
    }
    replaceChildren(...children) {
        for (const child of this.children) child.parentNode = null;
        this.children = [];
        for (const child of children) this.appendChild(child);
    }
    setAttribute(name, value) {
        this.attributes[name] = String(value);
        if (name === "id") this.id = String(value);
    }
    getAttribute(name) { return this.attributes[name] ?? null; }
    addEventListener(type, callback) {
        if (!this.listeners.has(type)) this.listeners.set(type, []);
        this.listeners.get(type).push(callback);
    }
    dispatchEvent(event) {
        event.target = this;
        for (const callback of this.listeners.get(event.type) || []) callback.call(this, event);
        return true;
    }
    click() { if (!this.disabled) this.dispatchEvent({type: "click"}); }
}

class MockDocument {
    constructor() { this.body = new MockNode("body", this); }
    createElement(name) { return new MockNode(name, this); }
    createElementNS(namespace, name) { return new MockNode(name, this, namespace); }
    createTextNode(text) { const node = new MockNode("#text", this); node._text = String(text); return node; }
    getElementById(id) {
        function find(node) {
            if (node.id === id) return node;
            for (const child of node.children) { const result = find(child); if (result) return result; }
            return null;
        }
        return find(this.body);
    }
}

function change(document, id, value) {
    const control = document.getElementById(id);
    assert.ok(control, `missing interactive control ${id}`);
    control.value = String(value);
    control.dispatchEvent({type: "change"});
}

function descendants(node) {
    return [node, ...node.children.flatMap(descendants)];
}

const document = new MockDocument();
const mounted = api.mount(bundle, document);
assert.equal(typeof mounted.getState, "function");
let homomorphismsExercised = 0;
let atlasesExercised = 0;
let queriesExercised = 0;
for (let index = 0; index < bundle.entries.length; index += 1) {
    const entry = bundle.entries[index];
    change(document, "q83-doctrine", index);
    assert.equal(mounted.getState().entryIndex, index);
    assert.ok(document.body.textContent.includes(entry.document.name));
    for (let query = 0; query < entry.document.queries.length; query += 1) {
        change(document, "q83-query", query);
        assert.equal(mounted.getState().queryIndex, query);
        const galoisText = document.getElementById("q83-galois").textContent;
        for (const law of entry.report.galois[query].closure) assert.ok(galoisText.includes(law));
        queriesExercised += 1;
    }
    for (const medium of entry.document.media) {
        change(document, "q83-medium", medium.id);
        assert.equal(mounted.getState().mediumId, medium.id);
        assert.ok(document.getElementById("q83-medium-details").textContent.includes(medium.id));
        if (medium.metric) {
            const circles = descendants(document.getElementById("q83-metric-plot")).filter(node => node.tagName === "circle");
            assert.equal(circles.length, medium.metric.points.length);
            for (const circle of circles) {
                assert.ok(Number.isFinite(Number(circle.getAttribute("cx"))));
                assert.ok(Number.isFinite(Number(circle.getAttribute("cy"))));
            }
        }
    }
    for (const morphism of entry.document.morphisms || []) {
        change(document, "q83-medium", morphism.source);
        change(document, "q83-morphism", morphism.id);
        const apply = document.getElementById("q83-apply-morphism");
        assert.equal(apply.disabled, false);
        apply.click();
        const state = mounted.getState();
        assert.equal(state.mediumId, morphism.target);
        assert.equal(state.lastTransition.morphism, morphism.id);
        assert.equal(state.lastTransition.source, morphism.source);
        assert.equal(state.lastTransition.target, morphism.target);
        assert.deepEqual(plain(state.lastTransition.before), plain(entry.report.tiers[morphism.source]));
        assert.deepEqual(plain(state.lastTransition.after), plain(entry.report.tiers[morphism.target]));
        assert.ok(document.getElementById("q83-transformation").textContent.includes("injective"));
        assert.ok(document.getElementById("q83-transformation").textContent.includes("surjective"));
        homomorphismsExercised += 1;
    }
    for (const atlas of entry.document.atlases || []) {
        change(document, "q83-atlas", atlas.id);
        assert.equal(mounted.getState().atlasId, atlas.id);
        const text = document.getElementById("q83-atlas-details").textContent;
        assert.ok(text.includes("not recomputed in browser"));
        assert.ok(text.includes(entry.report.atlases[atlas.id].status));
        atlasesExercised += 1;
    }
    // A plotted candidate is an actual medium-selection control.
    change(document, "q83-query", entry.document.queries.length ? 0 : -1);
    const candidates = descendants(document.getElementById("q83-pareto-plot")).filter(node => node.tagName === "circle" && node.getAttribute("data-medium") !== null);
    if (candidates.length) {
        const candidate = candidates[candidates.length - 1];
        candidate.click();
        assert.equal(mounted.getState().mediumId, candidate.getAttribute("data-medium"));
    }
    const costArity = entry.report.pareto.rows[0].cost.length;
    for (let coordinate = 0; coordinate < costArity; coordinate += 1) {
        change(document, "q83-cost-axis", coordinate);
        assert.equal(mounted.getState().costIndex, coordinate);
    }
}
assert.ok(document.body.textContent.includes("A/U only"));
assert.ok(document.body.textContent.includes("finite candidate frontier"));
assert.ok(document.body.textContent.includes("verified fragment"));
assert.ok(homomorphismsExercised > 0);
assert.ok(atlasesExercised > 0);
assert.ok(queriesExercised > 0);

const temporary = fs.mkdtempSync(path.join(os.tmpdir(), "q83-explorer-test-"));
try {
    fs.mkdirSync(path.join(temporary, "fixtures"));
    fs.mkdirSync(path.join(temporary, "reports"));
    for (const filename of ["compiler.py", "checker.py", "explorer.js"]) fs.copyFileSync(path.join(ROOT, filename), path.join(temporary, filename));
    for (const entry of bundle.entries) {
        fs.copyFileSync(path.join(ROOT, "fixtures", entry.file), path.join(temporary, "fixtures", entry.file));
        fs.writeFileSync(path.join(temporary, "reports", entry.file), stringifyExact(entry.report));
    }
    const compiled = spawnSync("python3", [path.join(temporary, "compiler.py")], {encoding: "utf8"});
    assert.equal(compiled.status, 0, compiled.stdout + compiled.stderr);
    const html = fs.readFileSync(path.join(temporary, "explorer.html"), "utf8");
    const embeddedSource = html.match(/<script id="q83-code">([\s\S]*?)<\/script>/);
    assert.ok(embeddedSource, "the output must embed the executable explorer source");
    assert.equal(embeddedSource[1], source, "the compiler must embed frozen explorer.js unchanged");
    const externalURLs = html.replaceAll("http://www.w3.org/2000/svg", "").match(/(?:https?|ftp):\/\/[^\s"'<>]+/g);
    assert.equal(externalURLs, null, "offline output must not include external URLs");
    assert.equal(/<(?:script|link|iframe|img)[^>]+(?:src|href)\s*=/i.test(html), false, "offline output must not load external resources");
    const data = html.match(/<script id="q83-data" type="application\/json">([\s\S]*?)<\/script>/);
    assert.ok(data, "missing embedded fixture/report bundle");
    const embeddedBundle = api.parseJSON(data[1]);
    assert.deepEqual(Array.from(embeddedBundle.entries, entry => entry.file), Array.from(bundle.entries, entry => entry.file));
    for (const entry of embeddedBundle.entries) {
        for (const field of independentFields) {
            assert.deepEqual(plain(api.summarize(entry.document)[field]), plain(entry.report[field]), `embedded ${entry.file}: ${field}`);
        }
    }
    // Missing reports must fail closed, rather than produce a partially checked page.
    fs.unlinkSync(path.join(temporary, "reports", bundle.entries[0].file));
    const incomplete = spawnSync("python3", [path.join(temporary, "compiler.py")], {encoding: "utf8"});
    assert.notEqual(incomplete.status, 0, "missing checked report was accepted");
} finally {
    fs.rmSync(temporary, {recursive: true, force: true});
}

console.log(`PASS: ${bundle.entries.length} fixtures; all ${independentFields.length} independent fields; ${queriesExercised} query, ${homomorphismsExercised} homomorphism, and ${atlasesExercised} atlas handlers; exact large integers; offline compiler and unchanged source.`);
