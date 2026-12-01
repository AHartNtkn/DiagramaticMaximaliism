"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {spawn} = require("node:child_process");
const {pathToFileURL} = require("node:url");
const {setTimeout: sleep} = require("node:timers/promises");

const file = process.argv[2];
if (!file) throw new Error("Pass the path to the generated Explorer HTML.");
const location = pathToFileURL(path.resolve(file)).href;
const chromium = process.env.CHROMIUM || "/usr/bin/chromium";

async function waitFor(check, message) {
  for (let attempt = 0; attempt < 120; attempt += 1) {
    const result = await check();
    if (result) return result;
    await sleep(50);
  }
  throw new Error(message);
}

async function connect(url) {
  const socket = new WebSocket(url);
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, {once:true});
    socket.addEventListener("error", reject, {once:true});
  });
  let counter = 0;
  const pending = new Map();
  const exceptions = [];
  socket.addEventListener("message", (event) => {
    const data = JSON.parse(event.data);
    if (data.method === "Runtime.exceptionThrown") exceptions.push(data.params.exceptionDetails);
    if (!pending.has(data.id)) return;
    const {resolve, reject, timer} = pending.get(data.id);
    pending.delete(data.id);
    clearTimeout(timer);
    if (data.error) reject(new Error(JSON.stringify(data.error)));
    else resolve(data.result);
  });
  return {
    socket,
    exceptions,
    send(method, params = {}) {
      return new Promise((resolve, reject) => {
        const id = ++counter;
        const timer = setTimeout(() => {
          pending.delete(id);
          reject(new Error(`Chromium request timed out: ${method}`));
        }, 10000);
        pending.set(id, {resolve, reject, timer});
        socket.send(JSON.stringify({method, params, id}));
      });
    },
  };
}

async function test() {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "q88-browser-"));
  const processHandle = spawn(chromium, [
    "--headless", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
    "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
    "--disable-component-update", "--disable-extensions", "--remote-debugging-port=0",
    `--user-data-dir=${profile}`, "--window-size=1460,1000", location,
  ], {stdio:["ignore", "ignore", "pipe"]});
  const exited = new Promise(resolve => processHandle.once("close", resolve));
  let spawnError;
  processHandle.once("error", error => { spawnError = error; });
  let stderr = "";
  processHandle.stderr.on("data", chunk => { stderr += chunk; });
  let client;
  try {
    const port = await waitFor(() => {
      if (spawnError) throw spawnError;
      if (processHandle.exitCode !== null) throw new Error(stderr);
      try { return fs.readFileSync(path.join(profile, "DevToolsActivePort"), "utf8").split("\n")[0]; }
      catch (error) { if (error.code !== "ENOENT") throw error; return null; }
    }, "Chromium did not open a DevTools port.");
    const target = await waitFor(async () => {
      const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      return pages.find(page => page.type === "page" && page.url === location);
    }, "Chromium did not open the Explorer.");
    client = await connect(target.webSocketDebuggerUrl);
    await client.send("Runtime.enable");
    const evaluate = async (expression) => {
      const result = await client.send("Runtime.evaluate", {expression, returnByValue:true, awaitPromise:true});
      assert.equal(result.exceptionDetails, undefined, JSON.stringify(result.exceptionDetails));
      return result.result.value;
    };
    await waitFor(() => evaluate("Boolean(window.q88Explorer)"), "Explorer did not initialize.");
    const report = await evaluate(`(() => {
      const {Q88, q88Explorer: app} = window;
      const data = Q88.parseExact(document.querySelector("#q88-data").textContent);
      const change = (id, value) => {
        const input = document.getElementById(id);
        if (input.type === "checkbox") input.checked = value;
        else input.value = String(value);
        input.dispatchEvent(new Event("change", {bubbles:true}));
      };
      const assert = (condition, message) => {
        if (!condition) throw Error(message);
      };
      const panes = ["visual", "linear"];
      const record = (pane, focus) => [...document.querySelectorAll('[data-pane="' + pane + '"] [data-focus]')].find(node => node.dataset.focus === focus);
      const sync = () => {
        const current = app.getState();
        for (const pane of panes) {
          const host = document.querySelector('[data-pane="' + pane + '"]');
          assert(host.dataset.state === String(current.state), "Rendered state disagrees in " + pane);
          const focused = [...host.querySelectorAll("[data-focus][tabindex='0']")];
          assert(focused.length === (current.focus === null ? 0 : 1), "Roving tabindex disagrees in " + pane);
          assert(current.focus === null || focused[0].dataset.focus === current.focus, "Focus disagrees in " + pane);
        }
      };
      const keyboard = (pane, focus, key) => {
        const node = record(pane, focus);
        assert(node, "Missing record " + focus + " in " + pane);
        node.focus();
        node.dispatchEvent(new KeyboardEvent("keydown", {key, bubbles:true, cancelable:true}));
        sync();
        assert(document.activeElement.dataset.focus === app.getState().focus, "Native focus disagrees in " + pane);
      };
      const pointer = (x, y) => {
        const svg = document.querySelector("#q88-scene");
        const point = new DOMPoint(x, y).matrixTransform(svg.getScreenCTM());
        const props = {bubbles:true, cancelable:true, clientX:point.x, clientY:point.y, pointerId:1, button:0};
        svg.dispatchEvent(new PointerEvent("pointerdown", props));
        svg.dispatchEvent(new PointerEvent("pointerup", props));
        sync();
      };
      let tested = 0;
      let projections = 0;
      let ties = 0;
      for (const [wi, world] of data.worlds.entries()) {
        change("world-select", wi);
        assert(app.getState().world === wi, "Wrong world");
        for (const [li, layout] of world.spec.layouts.entries()) {
          change("layout-select", li);
          assert(app.getState().layout === li, "Wrong layout");
          change("task-select", world.spec.tasks.length - 1);
          assert(app.getState().task === world.spec.tasks.length - 1, "Wrong task");
          for (const [state] of world.certificate.states.entries()) {
            change("state-select", state);
            sync();
            const {focus_ids, visual, answers} = Q88.query(world, {kind:"view", layout:layout.id, state});
            assert(document.querySelector("#task-answer").textContent === Q88.stringifyExact(answers[app.getState().task]), "Wrong displayed task answer");
            for (const repaired of [false, true]) {
              change("repair-toggle", repaired);
              for (const projection of ["full", "hue", "grid", "both"]) {
                change("projection-select", projection);
                const svg = document.querySelector("#q88-scene");
                const selected = Q88.query(world, {kind:"view", layout:layout.id, state, projection, repaired});
                assert(svg.dataset.projection === projection && svg.dataset.repaired === String(repaired), "Wrong SVG projection");
                for (const entity of visual.entities) {
                  const marker = record("visual", "e:" + entity.id);
                  assert(marker && marker.dataset.attrs === Q88.stringifyExact(selected.scene[entity.id]), "Wrong projected SVG attributes");
                }
                for (const witness of visual.witnesses) {
                  const marker = record("linear", "w:" + witness.id);
                  assert(marker?.dataset.active === String(witness.active), "Missing witness active flag");
                }
                sync();
                projections += 1;
              }
            }
            if (focus_ids.length > 0) {
              for (const pane of panes) {
                const previous = focus_ids[Math.max(0, focus_ids.length - 2)];
                const next = focus_ids[Math.min(1, focus_ids.length - 1)];
                for (const [from, key, target] of [
                  [focus_ids[0], "End", focus_ids.at(-1)], [focus_ids.at(-1), "Home", focus_ids[0]],
                  [focus_ids[0], "ArrowRight", next], [focus_ids[0], "ArrowDown", next],
                  [focus_ids.at(-1), "ArrowLeft", previous], [focus_ids.at(-1), "ArrowUp", previous],
                ]) {
                  keyboard(pane, from, key);
                  assert(app.getState().focus === target, key + " moved to wrong focus");
                }
              }
            }
            if (visual.actions.length) {
              const x = Number(visual.actions[0].anchor[0].split("/")[0]);
              pointer((20 + x) / 2, 420);
              assert(state === app.getState().state && app.getState().last.reason === "tie", "SVG did not reject exact tie");
              ties += 1;
            }
            for (const action of visual.actions) {
              const focus = "a:" + action.id;
              keyboard("linear", focus, "Enter");
              assert(action.target === app.getState().state && app.getState().last.action === action.id, "Linear key did not apply action");
              change("state-select", state);
              keyboard("visual", focus, " ");
              assert(action.target === app.getState().state && app.getState().last.action === action.id, "Visual key did not apply action");
              change("state-select", state);
              pointer(...action.anchor.map(value => Number(value.split("/")[0]) / Number(value.split("/")[1])));
              assert(action.target === app.getState().state && app.getState().last.action === action.id, "SVG pointer did not apply action");
              change("state-select", state);
              tested += 1;
            }
          }
        }
      }
      return {tested, projections, ties};
    })()`);
    assert(report.projections > 0);

    const genuine = await evaluate(`(() => {
      const data = Q88.parseExact(document.querySelector("#q88-data").textContent);
      const found = data.worlds.findIndex(world => world.certificate.layouts[0].bridge.some(view => view.visual.actions.length));
      if (found < 0) return null;
      const choose = (id, value) => {
        const select = document.getElementById(id);
        select.value = String(value);
        select.dispatchEvent(new Event("change", {bubbles:true}));
      };
      choose("world-select", found);
      choose("layout-select", 0);
      const index = data.worlds[found].certificate.layouts[0].bridge.findIndex(view => view.visual.actions.length);
      choose("state-select", index);
      const {id, target, anchor} = data.worlds[found].certificate.layouts[0].bridge[index].visual.actions[0];
      const svg = document.querySelector("#q88-scene");
      svg.scrollIntoView({block:"center"});
      const x = Number(anchor[0].split("/")[0]);
      const point = new DOMPoint(x, 420).matrixTransform(svg.getScreenCTM());
      const start = new DOMPoint(25, 405).matrixTransform(svg.getScreenCTM());
      return {id, index, target, x:point.x, y:point.y, startX:start.x, startY:start.y};
    })()`);
    if (genuine) {
      await client.send("Input.dispatchMouseEvent", {type:"mouseMoved", x:genuine.startX, y:genuine.startY});
      await client.send("Input.dispatchMouseEvent", {type:"mousePressed", x:genuine.startX, y:genuine.startY, button:"left", buttons:1, clickCount:1});
      await client.send("Input.dispatchMouseEvent", {type:"mouseMoved", x:genuine.x, y:genuine.y, button:"left", buttons:1});
      await client.send("Input.dispatchMouseEvent", {type:"mouseReleased", x:genuine.x, y:genuine.y, button:"left", buttons:0, clickCount:1});
      const state = await evaluate("({state:q88Explorer.getState().state, action:q88Explorer.getState().last?.action})");
      assert.deepStrictEqual(state, {state:genuine.target, action:genuine.id});
      await evaluate(`(() => {
        const input = document.getElementById("state-select");
        input.value = String(${genuine.index});
        input.dispatchEvent(new Event("change", {bubbles:true}));
        const id = "a:" + ${JSON.stringify(genuine.id)};
        [...document.querySelectorAll('[data-pane="linear"] [data-focus]')].find(node => node.dataset.focus === id).focus();
      })()`);
      await client.send("Input.dispatchKeyEvent", {type:"keyDown", key:"Enter", code:"Enter", windowsVirtualKeyCode:13});
      await client.send("Input.dispatchKeyEvent", {type:"keyUp", key:"Enter", code:"Enter", windowsVirtualKeyCode:13});
      const keyboard = await evaluate("({state:q88Explorer.getState().state, action:q88Explorer.getState().last?.action})");
      assert.deepStrictEqual(keyboard, state);
    }
    assert.deepStrictEqual(client.exceptions, []);
    console.log(`Chromium DOM: ${report.projections} projection/repair selections, ${report.tested} legal edits through each handler, ${report.ties} rejected SVG ties, trusted SVG drag and keyboard edit ${genuine ? "passed" : "unavailable"}.`);
  } finally {
    client?.socket.close();
    processHandle.kill();
    await exited;
    fs.rmSync(profile, {recursive:true, force:true});
  }
}

test().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
