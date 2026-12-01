"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {spawnSync} = require("node:child_process");
const Q88 = require("./explorer.js");

const projections = ["full", "hue", "grid", "both"];
const keys = ["ArrowDown", "ArrowRight", "ArrowUp", "ArrowLeft", "Home", "End"];
let compares = 0;
let actions = 0;
let ties = 0;
let mountedEdits = 0;
let mountedProjections = 0;
let mountedTies = 0;

function unitTests() {
  const document = Q88.parseExact('{"outer":[9007199254740993,{"x":-9007199254740993}],"str":"9007199254740993"}');
  assert.deepStrictEqual(document, {outer: [9007199254740993n, {x: -9007199254740993n}], str: "9007199254740993"});
  assert.deepStrictEqual(Q88.parseExact(Q88.stringifyExact(document)), document);
  const projected = Q88.projectScene({
    A: {x: "-1/10", y: "4/3", hue: "red", number: 19, shape: 7},
    B: {x: "1/4", y: "5/6", hue: "green", number: null, shape: 3},
    C: {x: "1/4", y: "5/6", hue: "purple", number: 4, shape: 0},
    D: {x: "1/2", y: "7/6", hue: "yellow", number: 5, shape: 0},
  }, "both", ["if", ["eq", ["rat", 1, 2], "1/2"], 1, ["rat", 1, 3]]);
  assert.deepStrictEqual(projected, {
    A: {x: "-1/1", y: "4/1", hue: "merged", number: 19, shape: 7},
    B: {x: "0/1", y: "2/1", hue: "merged", number: null, shape: 3},
    C: {x: "0/1", y: "2/1", hue: "purple", number: 4, shape: 0},
    D: {x: "1/1", y: "3/1", hue: "yellow", number: 5, shape: 0},
  });
  assert.equal(Q88.nativeProbe(projected, {op: "collinear", entities: ["B", "C", "A", "D"]}), false);
  assert.equal(Q88.nativeProbe(projected, {op: "collinear", entities: ["B", "C", "A"]}), true);
  assert.equal(Q88.nativeProbe(projected, {op: "in_rect", point: "B", low: "B", high: "D"}), true);
  assert.equal(Q88.nativeProbe(projected, {op: "in_rect", point: "B", low: "D", high: "B"}), false);
  const access = {root: "r", nodes: [{id:"r", children:["a", "b", "c"]}, {id:"a", children:[]}, {id:"b", children:[]}, {id:"c", children:[]}], entity_sites:{}};
  assert.deepStrictEqual(Q88.navigateSite(access, "r", "child:2"), {site:"c",cost:3,accepted:true});
  assert.deepStrictEqual(Q88.navigateSite(access, "c", "next_sibling"), {site:"c",cost:0,accepted:false});
  assert.deepStrictEqual(Q88.navigateSite(access, "c", "previous_sibling"), {site:"b",cost:1,accepted:true});
  assert.equal(Q88.navigateFocus([], null, "Home").focus, null);
}

function oracle(subject, requestPath, request) {
  fs.writeFileSync(requestPath, Q88.stringifyExact(request));
  const result = spawnSync(process.env.PYTHON || "python3", [
    "-I", path.join(__dirname, "checker.py"), "--query", subject, requestPath,
  ], {encoding:"utf8", maxBuffer:8 * 1024 * 1024});
  assert.equal(result.status, 0, `${JSON.stringify(request)}\n${result.stderr || result.error || ""}`);
  compares += 1;
  return Q88.parseExact(result.stdout);
}

function eventFixture() {
  const doc = {};
  class Element {
    constructor(tag) {
      this.tag = tag;
      this.ownerDocument = doc;
      this.parent = null;
      this.children = [];
      this.attributes = new Map();
      this.dataset = {};
      this.listeners = new Map();
      this._text = "";
    }
    get options() { return this.children; }
    get value() { return this._value ?? this.attributes.get("value"); }
    set value(value) { this._value = value; }
    get textContent() { return this._text + this.children.map(child => child.textContent).join(""); }
    set textContent(text) { this.replaceChildren(); this._text = text; }
    setAttribute(name, value) {
      this.attributes.set(name, String(value));
      if (name.startsWith("data-")) {
        const key = name.slice(5).replace(/-([a-z])/g, (_, letter) => letter.toUpperCase());
        this.dataset[key] = String(value);
      }
    }
    removeAttribute(name) {
      this.attributes.delete(name);
      if (name === "data-incident") delete this.dataset.incident;
    }
    toggleAttribute(name, enabled) {
      if (enabled) this.setAttribute(name, "");
      else this.removeAttribute(name);
    }
    append(...items) {
      for (const item of items) {
        if (item instanceof Element) {
          item.parent = this;
          this.children.push(item);
        } else this._text += String(item);
      }
    }
    replaceChildren(...items) {
      for (const child of this.children) child.parent = null;
      this.children = [];
      this._text = "";
      this.append(...items);
    }
    matches(selector) {
      if (selector.startsWith("#")) return this.attributes.get("id") === selector.slice(1);
      if (selector.startsWith("[")) return this.attributes.has(selector.slice(1, -1));
      return this.tag === selector;
    }
    closest(selector) {
      for (let node = this; node; node = node.parent) if (node.matches(selector)) return node;
      return null;
    }
    querySelectorAll(selector) {
      return this.children.flatMap(child => [...(child.matches(selector) ? [child] : []), ...child.querySelectorAll(selector)]);
    }
    querySelector(selector) { return this.querySelectorAll(selector)[0] ?? null; }
    addEventListener(event, listener) {
      if (!this.listeners.has(event)) this.listeners.set(event, []);
      this.listeners.get(event).push(listener);
    }
    send(type, values = {}) {
      const event = {target:this, isTrusted:false, preventDefault() { this.defaultPrevented = true; }, ...values};
      const route = [];
      for (let node = this; node; node = node.parent) route.push(node);
      for (const node of route) for (const listener of node.listeners.get(type) ?? []) listener(event);
      return event;
    }
    focus() { doc.activeElement = this; this.send("focusin"); }
    getScreenCTM() { return {inverse() { return this; }}; }
    createSVGPoint() { return {x:0, y:0, matrixTransform() { return this; }}; }
  }
  doc.createElement = tag => new Element(tag);
  doc.createElementNS = (_, tag) => new Element(tag);
  const root = new Element("div");
  const template = fs.readFileSync(path.join(__dirname, "explorer.html.in"), "utf8");
  const elements = new Map();
  for (const [, tag, id] of template.matchAll(/<([a-z]+)\b[^>]*\bid="([^"]+)"/g)) {
    if (id === "q88" || id === "q88-data") continue;
    const node = new Element(tag);
    node.setAttribute("id", id);
    elements.set(id, node);
    root.append(node);
  }
  for (const pane of ["visual", "linear"]) {
    const host = elements.get(pane + "-pane");
    const child = elements.get(pane + "-content");
    host.setAttribute("data-pane", pane);
    root.children.splice(root.children.indexOf(child), 1);
    host.append(child);
  }
  return {root, elements};
}

function checkMountedHandlers(world) {
  const {root, elements} = eventFixture();
  const app = Q88.mount(root, {worlds:[world]});
  function select(id, value) {
    const input = elements.get(id);
    if (id === "repair-toggle") input.checked = value;
    else input.value = String(value);
    input.send("change");
  }
  function checkSync() {
    const {state, focus} = app.getState();
    for (const pane of ["visual", "linear"]) {
      const paneElement = elements.get(pane + "-pane");
      assert.equal(paneElement.dataset.state, String(state));
      const selected = paneElement.querySelectorAll("[data-focus]").filter(node => node.attributes.get("tabindex") === "0");
      assert.deepStrictEqual(selected.map(node => node.dataset.focus), focus === null ? [] : [focus]);
    }
  }
  function key(pane, focus, key) {
    const button = elements.get(pane + "-pane").querySelectorAll("[data-focus]").find(node => node.dataset.focus === focus);
    button.focus();
    assert(button.send("keydown", {key}).defaultPrevented);
    assert.equal(root.ownerDocument.activeElement.dataset.focus, app.getState().focus);
    checkSync();
  }
  function pointer(x, y) {
    const scene = root.querySelector("#q88-scene");
    const fields = {clientX:x, clientY:y, pointerId:1, button:0};
    scene.send("pointerdown", fields);
    scene.send("pointerup", fields);
    checkSync();
  }
  const coordinate = text => Number(text.split("/")[0]);
  for (const [li, layout] of world.spec.layouts.entries()) {
    select("layout-select", li);
    for (const state of world.certificate.states.keys()) {
      select("state-select", state);
      const base = {kind:"view", layout:layout.id, state};
      const {visual, focus_ids} = Q88.query(world, base);
      for (const repaired of [false, true]) {
        select("repair-toggle", repaired);
        for (const projection of projections) {
          select("projection-select", projection);
          const expected = Q88.query(world, {...base, repaired, projection}).scene;
          const rendered = root.querySelector("#q88-scene");
          assert.equal(rendered.dataset.projection, projection);
          assert.equal(rendered.dataset.repaired, String(repaired));
          for (const node of rendered.querySelectorAll("[data-focus]")) {
            if (node.dataset.focus.startsWith("e:")) {
              assert.deepStrictEqual(Q88.parseExact(node.dataset.attrs), expected[node.dataset.focus.slice(2)]);
            }
          }
          checkSync();
          mountedProjections += 1;
        }
      }
      if (focus_ids.length) {
        key("visual", focus_ids[0], "End");
        assert.equal(app.getState().focus, focus_ids.at(-1));
        key("linear", focus_ids.at(-1), "Home");
        assert.equal(app.getState().focus, focus_ids[0]);
      }
      if (visual.actions.length) {
        pointer((20 + coordinate(visual.actions[0].anchor[0])) / 2, 420);
        assert.equal(app.getState().state, state);
        assert.equal(app.getState().last.reason, "tie");
        mountedTies += 1;
      }
      for (const action of visual.actions) {
        pointer(...action.anchor.map(coordinate));
        assert.equal(app.getState().last.action, action.id);
        assert.equal(app.getState().state, action.target);
        select("state-select", state);
        key("linear", "a:" + action.id, "Enter");
        assert.equal(app.getState().last.action, action.id);
        assert.equal(app.getState().state, action.target);
        select("state-select", state);
        mountedEdits += 1;
      }
    }
  }
}

function checkWorld(subject, requestPath, world) {
  const {spec, certificate} = world;
  const worlds = [world];
  for (const [li, layout] of spec.layouts.entries()) {
    for (const state of certificate.states.keys()) {
      const base = {layout: layout.id, state};
      const request = (kind, extra = {}) => oracle(subject, requestPath, {kind, ...base, ...extra});
      const model = Q88.createState(worlds, {layout: li, state});
      const view = Q88.query(world, {kind:"view", ...base});
      assert.deepStrictEqual(Q88.toLinear(view.visual), view.linear);
      assert.deepStrictEqual(Q88.toVisual(view.linear), view.visual);
      assert.deepStrictEqual(view.visual, certificate.layouts[li].bridge[state].visual);
      assert.deepStrictEqual(Q88.query(world, {kind:"step", ...base, action:"noop"}), request("step", {action:"noop"}));

      for (const repaired of [false, true]) {
        for (const projection of projections) {
          const selected = {projection, repaired};
          const expectedView = request("view", selected);
          assert.deepStrictEqual(Q88.query(world, {kind:"view", ...base, ...selected}), expectedView);
          const observed = Q88.query(world, {kind:"observe", ...base, ...selected, reader:"vis"});
          assert.deepStrictEqual(observed, request("observe", {...selected, reader:"vis"}));
          assert.deepStrictEqual(observed, certificate.layouts[li].audits[`${projection}/${repaired ? "repaired" : "raw"}`].observations[state]);
        }
        const selected = {repaired, reader:"seq"};
        const observed = Q88.query(world, {kind:"observe", ...base, ...selected});
        assert.deepStrictEqual(observed, request("observe", selected));
        assert.deepStrictEqual(observed, certificate.layouts[li].audits[`seq/${repaired ? "repaired" : "raw"}`].observations[state]);
      }

      for (const key of keys) {
        const indexes = new Set([0, Math.floor(view.focus_ids.length / 2), view.focus_ids.length - 1]);
        for (const index of indexes) {
          const focus = view.focus_ids[index];
          if (focus === undefined) continue;
          const moved = Q88.reduce(worlds, {...model, focus}, {type:"key", key});
          assert.deepStrictEqual({focus:moved.focus}, request("navigate", {focus, key}));
        }
      }
      for (const [index, focus] of view.focus_ids.entries()) {
        assert.equal(Q88.reduce(worlds, {...model, focus}, {type:"key", key:"ArrowDown"}).focus, view.focus_ids[Math.min(index + 1, view.focus_ids.length - 1)]);
        const prefix = focus[0];
        const tag = {e:"entities", w:"witnesses", a:"actions"}[prefix];
        assert(view.visual[tag].some(({id}) => id === focus.slice(2)));
        assert(view.linear.children.find(group => group.tag === tag).children.some(({key}) => key === focus.slice(2)));
      }

      let illegal = "";
      while (spec.actions.some(({id}) => id === illegal)) illegal += "_";
      for (const absent of [illegal, ...spec.actions.map(({id}) => id).filter(id => !view.visual.actions.some(action => action.id === id))]) {
        const rejection = request("step", {action:absent});
        assert.deepStrictEqual(Q88.query(world, {kind:"step", ...base, action:absent}), rejection);
        assert.deepStrictEqual(Q88.reduce(worlds, model, {type:"action", action:absent}), {...model, last:rejection});
      }

      for (const action of view.visual.actions) {
        actions += 1;
        const [x, y] = action.anchor;
        const pointer = Q88.query(world, {kind:"pointer", ...base, x, y});
        const step = Q88.query(world, {kind:"step", ...base, action:action.id});
        assert.deepStrictEqual(pointer, request("pointer", {x, y}));
        assert.deepStrictEqual(step, request("step", {action:action.id}));
        const pointerModel = Q88.reduce(worlds, model, {type:"pointer", x, y});
        const keyModel = Q88.reduce(worlds, {...model, focus:`a:${action.id}`}, {type:"key", key:"Enter"});
        assert.equal(pointerModel.state, action.target);
        assert.equal(keyModel.state, action.target);
        assert.equal(pointerModel.focus, keyModel.focus);
        const after = Q88.query(world, {kind:"view", layout:layout.id, state:action.target});
        assert.deepStrictEqual(Q88.toVisual(after.linear), after.visual);
        assert.deepStrictEqual(after.answers, certificate.answers[action.target]);
      }
      if (view.visual.actions.length) {
        const [x] = view.visual.actions[0].anchor;
        const midpoint = Q88.rationalText(Q88.addRational(x, 20), 2);
        const pointer = Q88.query(world, {kind:"pointer", ...base, x:midpoint, y:"839/2"});
        assert.deepStrictEqual(pointer, request("pointer", {x:midpoint, y:"839/2"}));
        assert.equal(pointer.reason, "tie");
        assert.equal(Q88.reduce(worlds, model, {type:"pointer", x:midpoint, y:"839/2"}).state, state);
        ties += 1;
      }
      assert.deepStrictEqual(Q88.query(world, {kind:"pointer", ...base, x:20, y:420}), request("pointer", {x:20, y:420}));
    }

    const base = {kind:"navigate", layout:layout.id, state:0};
    for (const node of layout.access.nodes) {
      for (const key of ["parent", "first_child", "next_sibling", "previous_sibling", ...node.children.map((_, index) => `child:${index}`), `child:${node.children.length}`]) {
        const request = {...base, key, site:node.id};
        const result = Q88.query(world, request);
        assert.deepStrictEqual(result, oracle(subject, requestPath, request));
        const state = Q88.createState(worlds, {layout:li, site:node.id});
        const model = Q88.reduce(worlds, state, {type:"navigate_site", key});
        assert.equal(model.site, result.site);
        assert.equal(model.travel, result.cost);
      }
    }
  }
  checkMountedHandlers(world);
  console.log(`Node model and checker agreement passed for ${spec.id}`);
}

unitTests();
const args = process.argv.slice(2);
if (args.length % 2 !== 0) throw new Error("Pass subject and certificate paths in pairs.");
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "q88-node-"));
try {
  for (let index = 0; index < args.length; index += 2) {
    const subject = path.resolve(args[index]);
    const spec = Q88.parseExact(fs.readFileSync(subject, "utf8"));
    const certificate = Q88.parseExact(fs.readFileSync(args[index + 1], "utf8"));
    checkWorld(subject, path.join(dir, "request.json"), {spec, certificate});
  }
  console.log(`Node exact unit tests passed. Oracle checks: ${compares}. Legal actions: ${actions}. Exact ties: ${ties}.`);
  if (args.length) console.log(`Mounted handlers: ${mountedProjections} projection/repair selections, ${mountedEdits} edits through both handlers, ${mountedTies} rejected SVG ties.`);
} finally {
  fs.rmSync(dir, {recursive:true, force:true});
}
