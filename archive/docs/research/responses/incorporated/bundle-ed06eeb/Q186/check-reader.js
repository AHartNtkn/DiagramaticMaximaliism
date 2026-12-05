#!/usr/bin/env node
"use strict";

// Execute the actual inline reader script without a browser installation.
// The small DOM model supports exactly the form operations used by that script;
// it does not claim to check CSS layout.  SVG/PNG geometry is checked separately.
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const path = require("path");

class Element {
  constructor(tag) {
    this.tagName = tag;
    this.children = [];
    this.attributes = {};
    this.queries = {};
    this.value = "";
    this.textContent = "";
    this._html = "";
  }
  appendChild(child) { this.children.push(child); return child; }
  setAttribute(name, value) { this.attributes[name] = value; }
  querySelector(selector) {
    if (!this.queries[selector]) {
      this.queries[selector] = new Element(selector === ".left" || selector === ".right" ? "select" : "div");
    }
    return this.queries[selector];
  }
  set innerHTML(value) { this._html = value; this.children = []; }
  get innerHTML() { return this._html; }
}

const htmlPath = process.argv[2] || path.join(__dirname, "figures", "q186-interactive.html");
const inputPath = process.argv[3] || path.join(__dirname, "figure-input.json");
const documentText = fs.readFileSync(htmlPath, "utf8");
const input = JSON.parse(fs.readFileSync(inputPath, "utf8"));
const jsonMatch = documentText.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/);
const jsMatch = documentText.match(/<\/script><script>([\s\S]*?)<\/script>/);
assert(jsonMatch && jsMatch, "Expected embedded data and reader program");
const embedded = JSON.parse(jsonMatch[1]);
const expectedEmbedded = {cases: input.cases.map(c => {
  const copied = Object.fromEntries(Object.entries(c).filter(([key]) => key !== "demos"));
  copied.initial = {left: c.demos[0].left, right: c.demos[0].right};
  return copied;
})};
assert.deepStrictEqual(embedded, expectedEmbedded,
  "HTML data must equal the renderer input after only removing demonstrations and selecting initial operands");
const ids = {data: new Element("script"), cases: new Element("div"), verification: new Element("p")};
ids.data.textContent = jsonMatch[1];
const document = {
  createElement: tag => new Element(tag),
  getElementById: id => { assert(ids[id], `Unknown DOM id ${id}`); return ids[id]; },
};
const window = {};
vm.runInNewContext(jsMatch[1], {document, window, console}, {filename: htmlPath});
assert.strictEqual(ids.cases.children.length, input.cases.length);
assert.strictEqual(window.Q186.checks.length, input.cases.length);

let checkedDemos = 0;
let checkedPathButtons = 0;
let checkedNativeProducts = 0;
let checkedNativeUiProducts = 0;
let checkedCertificateElements = 0;
const nativeProductChecks = [];
for (let i = 0; i < input.cases.length; i++) {
  const nativeCase = input.cases[i];
  const section = ids.cases.children[i];
  const byId = Object.fromEntries(nativeCase.elements.map(e => [e.id, e]));
  const baseKey = nativeCase.id === "c6-repair" ? "c6" : nativeCase.id;
  const inputDirectory = path.dirname(inputPath);
  const nativeSpec = JSON.parse(fs.readFileSync(path.join(inputDirectory, "inputs", `${baseKey}.json`), "utf8"));
  const certificate = JSON.parse(fs.readFileSync(path.join(inputDirectory, "certificates", `${baseKey}.json`), "utf8"));
  assert.deepStrictEqual(certificate.elements, nativeSpec.elements);
  assert.strictEqual(nativeCase.elements.length, nativeSpec.elements.length);
  const isComparison = nativeCase.comparison === "pure-context-profile";
  const source = isComparison ? certificate.profiles : certificate.repair;
  const expectedMode = source.minimum_ports
    ? (!isComparison && source.retained_bits ? "hybrid" : "transport") : "scalar";
  assert.strictEqual(nativeCase.mode, expectedMode,
    "Selected drawing syntax must be determined by certificate positions and retained bits");
  const sourceTruth = nativeCase.mode === "transport" ? null : source.truth;
  if (sourceTruth) assert.deepStrictEqual(nativeCase.truth, sourceTruth);
  if (nativeCase.mode !== "scalar") {
    assert.strictEqual(nativeCase.ports.length, source.minimum_ports);
    assert.deepStrictEqual(nativeCase.baseline_truth, certificate.scalar.initial.truth);
  } else {
    assert.strictEqual(nativeCase.ports.length, source.retained_bits);
  }
  nativeCase.elements.forEach((e, index) => {
    assert.strictEqual(e.id, nativeSpec.elements[index]);
    if (nativeCase.mode !== "scalar") {
      assert.deepStrictEqual(e.map, source.maps[index]);
      assert.deepStrictEqual(e.baseline, certificate.scalar.initial.codes[index]);
    }
    if (nativeCase.mode !== "transport") assert.deepStrictEqual(e.bits, source.codes[index]);
    checkedCertificateElements++;
  });
  const liveCase = window.Q186.data.cases[i];
  let caseProducts = 0;
  for (let a = 0; a < nativeSpec.elements.length; a++) {
    for (let b = 0; b < nativeSpec.elements.length; b++) {
      const left = liveCase.elements[a], right = liveCase.elements[b];
      const actualValue = window.Q186.operate(liveCase,
        window.Q186.valueOf(liveCase, left), window.Q186.valueOf(liveCase, right));
      const actual = window.Q186.resolve(liveCase, actualValue);
      const expectedIndex = nativeSpec.multiplication[a][b];
      const expectedId = nativeSpec.elements[expectedIndex];
      assert.strictEqual(actual.id, expectedId,
        `Native mismatch for ${nativeCase.id}: ${a} * ${b}`);
      checkedNativeProducts++;
      caseProducts++;
      section.querySelector(".left").value = left.id;
      section.querySelector(".right").value = right.id;
      section.querySelector(".left").onchange();
      assert.strictEqual(section.querySelector(".answer").textContent,
        `${left.label} · ${right.label} = ${liveCase.elements[expectedIndex].label}`);
      checkedNativeUiProducts++;
    }
  }
  nativeProductChecks.push({id: nativeCase.id, nativeProducts: caseProducts});
  for (const demo of nativeCase.demos) {
    const leftSelect = section.querySelector(".left");
    const rightSelect = section.querySelector(".right");
    leftSelect.value = demo.left;
    rightSelect.value = demo.right;
    leftSelect.onchange();
    const left = byId[demo.left], right = byId[demo.right], expected = byId[demo.expected];
    assert.strictEqual(section.querySelector(".answer").textContent,
      `${left.label} · ${right.label} = ${expected.label}`);
    if (nativeCase.mode !== "scalar") {
      const buttons = section.querySelector(".traces").children;
      assert.strictEqual(buttons.length, nativeCase.ports.length + 1);
      for (let j = 1; j < buttons.length; j++) {
        const button = section.querySelector(".traces").children[j];
        const text = button.textContent;
        button.onclick();
        const selected = section.querySelector(".traces").children.filter(
          b => b.attributes["aria-pressed"] === "true");
        assert.strictEqual(selected.length, 1);
        assert.strictEqual(selected[0].textContent, text);
        assert(section.querySelector(".graph").innerHTML.includes("#b25300"));
        checkedPathButtons++;
      }
    }
    checkedDemos++;
  }
}

for (const c of embedded.cases) {
  assert(!("table" in c) && !("multiplication" in c) && !("demos" in c));
}
const result = {
  script: "actual inline reader JavaScript",
  execution: "Node VM with a minimal form DOM; no CSS/browser-layout claim",
  closedProductCount: window.Q186.checks.reduce((n, c) => n + c.products, 0),
  associativityCheckCount: window.Q186.checks.reduce((n, c) => n + c.associativityChecks, 0),
  nativeDemonstrationsChecked: checkedDemos,
  embeddedDataMatchesFigureInput: true,
  certificateElementDiagramsChecked: checkedCertificateElements,
  nativeMultiplicationProductsChecked: checkedNativeProducts,
  nativeUiAnswersChecked: checkedNativeUiProducts,
  nativeProductChecks,
  interactivePathButtonsChecked: checkedPathButtons,
  embeddedNativeMultiplicationTables: 0,
};
console.log(JSON.stringify(result, null, 2));
