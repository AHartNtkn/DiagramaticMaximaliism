#!/usr/bin/env node
"use strict";
/* Browser inferences are performed exclusively with trusted Playwright mouse drags. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { pathToFileURL } = require("node:url");
const { spawnSync } = require("node:child_process");
const root = path.resolve(__dirname, "..");
const Q = require(path.join(root, "engine.js"));
const A = require(path.join(root, "analyzer.js"));
let playwright;
try { playwright = require("playwright"); }
catch (_) { playwright = require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES || "/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules", "playwright")); }
const reportDir = path.join(root, "reports", "browser");
fs.mkdirSync(reportDir, { recursive: true });
const slug = value => value.replace(/[^A-Za-z0-9._-]/g, "_");
const same = (a, b) => Q.stable(a) === Q.stable(b);

function check(file, specFile, problem, kind, requireGoal) {
  const args = ["-I", path.join(root, "checker.py"), "--spec", specFile, "--problem", problem, kind, file];
  if (requireGoal) args.push("--require-goal");
  const result = spawnSync("python3", args, { encoding: "utf8", maxBuffer: 8 * 1024 * 1024 });
  assert.equal(result.status, 0, "Isolated checker rejected " + file + "\n" + result.stdout + "\n" + result.stderr);
  const parsed = JSON.parse(result.stdout);
  assert.equal(parsed.status, "ok");
  return parsed;
}
function choose(spec, problem, state, selector) {
  const rule = typeof selector === "string" ? selector : selector.rule;
  const matches = Q.candidates(spec, problem, state).filter(candidate => candidate.rule === rule &&
    (!selector.path || same(candidate.path, selector.path)) &&
    (!selector.handle || same(candidate.handle, selector.handle)) &&
    (!selector.params || Object.entries(selector.params).every(([name, value]) => same(candidate.params[name], value))));
  assert(matches.length > 0, "No legal instance matches replay selector " + JSON.stringify(selector));
  return matches[0];
}
function choiceDeadEnd(spec, problem) {
  const first = Q.candidates(spec, problem, problem.initial).filter(target => target.search === "choice");
  const queue = first.map(target => [target]);
  const visited = new Set();
  for (let index = 0; index < queue.length && index < 150; ++index) {
    const trace = queue[index], state = trace[trace.length - 1].state;
    const key = Q.stable(state);
    if (visited.has(key) || Q.isGoal(spec, problem, state)) continue;
    visited.add(key);
    const analysis = A.analyze(spec, problem, state, spec.analysis && spec.analysis.mode === "obligations" ? 256 : 1);
    if (analysis.status === "dead") return trace;
    const next = Q.candidates(spec, problem, state);
    if (trace.length < 4) for (const target of next) queue.push(trace.concat(target));
  }
  return null;
}
async function xy(page, point) {
  return page.evaluate(point => {
    const svg = document.getElementById("proof-canvas");
    const p = svg.createSVGPoint(); p.x = point[0]; p.y = point[1];
    const out = p.matrixTransform(svg.getScreenCTM());
    return [out.x, out.y];
  }, point);
}
async function move(page, point, steps = 8) {
  const [x, y] = await xy(page, point);
  await page.mouse.move(x, y, { steps });
}
async function begin(page, handle) {
  const center = await page.evaluate(handle => {
    const candidates = window.Workbench.handles().filter(item => JSON.stringify(item.path) === JSON.stringify(handle));
    if (!candidates.length) throw new Error("No rendered mathematical handle " + JSON.stringify(handle));
    return candidates[candidates.length - 1].center;
  }, handle);
  await page.mouse.move(center[0], center[1]);
  await page.mouse.down();
  assert.equal(await page.evaluate(() => window.Workbench.snapshot().dragging), true);
}
async function pageModifier(page, direction) {
  await move(page, [540, 355]);
  const before = await page.evaluate(() => window.Workbench.snapshot().page);
  await move(page, direction === "next" ? [1004, 385] : [76, 385]);
  const after = await page.evaluate(() => window.Workbench.snapshot().page);
  assert.equal(after, before + (direction === "next" ? 1 : -1));
}
async function illegalDrop(page, injection) {
  const before = await page.evaluate(() => window.Workbench.snapshot());
  await begin(page, []);
  if (injection) await page.evaluate(() => {
    const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    circle.setAttribute("cx", "540"); circle.setAttribute("cy", "744"); circle.setAttribute("r", "20");
    circle.setAttribute("data-target-id", "FORGED-DROP-TARGET");
    circle.setAttribute("fill", "red");
    document.getElementById("proof-canvas").appendChild(circle);
  });
  await move(page, [540, 744]);
  await page.mouse.up();
  const after = await page.evaluate(() => window.Workbench.snapshot());
  assert(same(after.state, before.state));
  assert(same(after.steps, before.steps));
  assert.equal(after.dragging, false);
}
async function checkTreeView(page, spec, problem) {
  if (!spec.view || spec.view.kind !== "rectangles") return false;
  const before = await page.evaluate(() => window.Workbench.exportProof());
  await page.check("#tree-view-toggle");
  const expected = [];
  function visit(term, address) {
    if (!Array.isArray(term)) return;
    expected.push(address);
    for (let i = 1; i < term.length; ++i) visit(term[i], address.concat(i));
  }
  visit(problem.initial, []);
  const handles = await page.evaluate(() => window.Workbench.handles());
  for (const address of expected) assert(handles.some(handle => same(handle.path, address)), "The generic tree toggle omitted a constructor handle");
  assert.equal((await page.evaluate(() => window.Workbench.snapshot())).rendered_view, "tree");
  await begin(page, expected[expected.length - 1]);
  await move(page, [540, 744]);
  await page.mouse.up();
  assert(same(await page.evaluate(() => window.Workbench.exportProof()), before));
  await page.uncheck("#tree-view-toggle");
  assert.equal((await page.evaluate(() => window.Workbench.snapshot())).rendered_view, "rectangles");
  return true;
}
async function replayDrag(page, spec, problem, target, basename, stepIndex, specFile, coverage) {
  const all = Q.candidates(spec, problem, (await page.evaluate(() => window.Workbench.snapshot())).state).filter(candidate => same(candidate.handle, target.handle));
  const index = all.findIndex(candidate => candidate.id === target.id);
  assert(index >= 0);
  const targetPage = Math.floor(index / 4);
  await begin(page, target.handle);
  let snapshot = await page.evaluate(() => window.Workbench.snapshot());
  if (snapshot.packet.pages > 1 && coverage.pageRoundTrips === 0) {
    await pageModifier(page, "next");
    await pageModifier(page, "previous");
    ++coverage.pageRoundTrips;
  }
  for (let current = 0; current < targetPage; ++current) await pageModifier(page, "next");
  snapshot = await page.evaluate(() => window.Workbench.snapshot());
  const expected = Q.compile(spec, problem, snapshot.state, target.handle, targetPage);
  assert(same(snapshot.packet, expected), "The live browser packet differs from the command-line compiler");
  const displayed = await page.evaluate(() => Array.from(document.querySelectorAll(".target-card")).map(node => {
    const circle = node.querySelector(".drop-disc circle");
    return { id: node.getAttribute("data-target-id"), point: [Number(circle.getAttribute("cx")), Number(circle.getAttribute("cy"))], radius: Number(circle.getAttribute("r")), preview: !!node.querySelector(".successor-preview"), proxy: node.querySelector(".proxy-caption").textContent, text: node.textContent };
  }));
  assert.equal(displayed.length, expected.targets.length);
  for (let slot = 0; slot < displayed.length; ++slot) {
    assert.equal(displayed[slot].id, expected.targets[slot].id);
    assert.deepEqual(displayed[slot].point, expected.targets[slot].point);
    assert.equal(displayed[slot].radius, expected.radius);
    assert.equal(displayed[slot].preview, true);
    assert.equal(displayed[slot].proxy, "handle proxy");
    assert(displayed[slot].text.includes("Search: " + expected.targets[slot].search));
    assert(displayed[slot].text.includes(expected.targets[slot].bidirectional ? "Exact reverse available now" : "No exact reverse; undo available"));
    const previewAnalysis = snapshot.target_analyses[expected.targets[slot].id];
    if (previewAnalysis) {
      assert(same(previewAnalysis.state, expected.targets[slot].state));
      assert(displayed[slot].text.includes(previewAnalysis.status === "dead" ? "Certified dead end — undo needed" : previewAnalysis.status === "reachable" ? "Completion certified" : "Completion unknown at budget"));
      const analysisFile = path.join(reportDir, basename + "-step-" + String(stepIndex).padStart(3, "0") + "-slot-" + slot + ".analysis.json");
      fs.writeFileSync(analysisFile, JSON.stringify(previewAnalysis, null, 2) + "\n");
      check(analysisFile, specFile, problem.id, "--analysis", false);
      ++coverage.analysisChecks;
    }
  }
  const stateAnalysisFile = path.join(reportDir, basename + "-step-" + String(stepIndex).padStart(3, "0") + ".analysis.json");
  fs.writeFileSync(stateAnalysisFile, JSON.stringify(snapshot.analysis, null, 2) + "\n");
  check(stateAnalysisFile, specFile, problem.id, "--analysis", false); ++coverage.analysisChecks;
  if (problem.goal_regions && problem.goal_regions.length) {
    const regions = await page.evaluate(() => Array.from(document.querySelectorAll(".current-diagram .goal-region")).map(node => {
      const rect = node.querySelector("rect");
      return { region: JSON.parse(node.getAttribute("data-goal-region")), width: Number(rect.getAttribute("width")), height: Number(rect.getAttribute("height")) };
    }));
    assert.deepEqual(regions.map(item => item.region), problem.goal_regions);
    for (const item of regions) assert(Math.abs(item.width / item.height - item.region[2] / item.region[3]) < 1e-10);
    ++coverage.geometryGoalChecks;
  }
  const packetFile = path.join(reportDir, basename + "-step-" + String(stepIndex).padStart(3, "0") + ".targets.json");
  fs.writeFileSync(packetFile, JSON.stringify(snapshot.packet, null, 2) + "\n");
  check(packetFile, specFile, problem.id, "--targets", false);
  const visible = snapshot.packet.targets.find(candidate => candidate.id === target.id);
  assert(visible, "Expected inference was not reachable on its target page");
  await move(page, visible.point, 12);
  assert.equal(await page.evaluate(() => window.Workbench.snapshot().hovered), target.id, "A pointer over a legal disc must display the speculative successor highlight");
  await page.mouse.up();
  const after = await page.evaluate(() => window.Workbench.snapshot());
  assert(same(after.state, target.state), "Pointer release did not apply exactly the previewed inference");
  assert.equal(after.steps.length, snapshot.steps.length + 1);
  assert.equal(after.steps[after.steps.length - 1].target, target.id);
  ++coverage.drags;
}
async function downloadedCertificate(page, filename, button = "#export-button") {
  const pending = page.waitForEvent("download");
  await page.click(button);
  const download = await pending;
  await download.saveAs(filename);
  return JSON.parse(fs.readFileSync(filename, "utf8"));
}
async function checkLabelEscaping(page, spec) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), "q71-label-escape-"));
  const clone = JSON.parse(JSON.stringify(spec));
  const payload = '</script><img src=x onerror="window.q71Injected=true">';
  clone.name = payload;
  for (const rule of clone.rules) rule.label = payload;
  fs.writeFileSync(path.join(directory, "labels.json"), JSON.stringify(clone));
  const html = path.join(directory, "labels.html");
  const built = spawnSync("python3", [path.join(root, "generate.py"), "--worlds", directory, "--out", html], { encoding: "utf8" });
  assert.equal(built.status, 0, built.stderr);
  await page.goto(pathToFileURL(html).href);
  await page.waitForFunction(() => !!window.Workbench);
  const target = Q.candidates(clone, clone.problems[0], clone.problems[0].initial)[0];
  if (target) { await begin(page, target.handle); await move(page, [540, 744]); await page.mouse.up(); }
  const result = await page.evaluate(() => ({ scripts: document.querySelectorAll("script").length, images: document.querySelectorAll("img").length, injected: !!window.q71Injected, title: document.getElementById("world-name").textContent }));
  assert.deepEqual(result, { scripts: 4, images: 0, injected: false, title: payload });
  fs.rmSync(directory, { recursive: true, force: true });
}

async function main() {
  for (const file of fs.readdirSync(reportDir)) {
    if (/\.(history|canonical|targets|analysis)\.json$/.test(file)) fs.unlinkSync(path.join(reportDir, file));
  }
  const generated = spawnSync("python3", [path.join(root, "generate.py")], { encoding: "utf8" });
  assert.equal(generated.status, 0, generated.stderr);
  let executable = process.env.Q71_CHROMIUM_EXECUTABLE;
  let browserSource = "Q71_CHROMIUM_EXECUTABLE";
  if (!executable) {
    const systemProbe = spawnSync("/usr/bin/chromium", ["--version"], { encoding: "utf8" });
    if (systemProbe.status === 0) { executable = "/usr/bin/chromium"; browserSource = "system Chromium"; }
    else {
      const packaged = (await import("@sparticuz/chromium")).default;
      executable = await packaged.executablePath();
      browserSource = "npm @sparticuz/chromium";
    }
  }
  const browser = await playwright.chromium.launch({ executablePath: executable, headless: true, args: ["--no-sandbox", "--disable-dev-shm-usage"] });
  const context = await browser.newContext({ viewport: { width: 1440, height: 1200 }, acceptDownloads: true });
  await context.route(/^https?:\/\//, route => route.abort("blockedbyclient"));
  const page = await context.newPage();
  const errors = [], requests = [];
  page.on("pageerror", error => errors.push(String(error)));
  page.on("request", request => { if (/^https?:/.test(request.url())) requests.push(request.url()); });
  const reports = [], deadEnds = [], coverage = { drags: 0, pageRoundTrips: 0, illegalDrops: 0, injectedDropRejections: 0, undoChecks: 0, resetChecks: 0, deadEndWarnings: 0, labelEscapingChecks: 0, analysisChecks: 0, geometryGoalChecks: 0, treeViewChecks: 0, canonicalChecks: 0 };
  let firstSpec;
  try {
    await page.goto(pathToFileURL(path.join(root, "workbench.html")).href);
    await page.waitForFunction(() => !!window.Workbench);
    const files = fs.readdirSync(path.join(root, "worlds")).filter(file => file.endsWith(".json")).sort();
    for (const file of files) {
      const specFile = path.join(root, "worlds", file);
      const spec = JSON.parse(fs.readFileSync(specFile, "utf8"));
      if (!firstSpec) firstSpec = spec;
      for (const problem of spec.problems) {
        if (!Array.isArray(problem.replay)) continue;
        await page.selectOption("#world-select", spec.id);
        await page.selectOption("#problem-select", problem.id);
        const basename = slug(spec.id + "-" + problem.id);
        if (await checkTreeView(page, spec, problem)) ++coverage.treeViewChecks;
        await illegalDrop(page, false); ++coverage.illegalDrops;
        await illegalDrop(page, true); ++coverage.injectedDropRejections;
        let current = problem.initial;
        const targets = [];
        for (let index = 0; index < problem.replay.length; ++index) {
          const target = choose(spec, problem, current, problem.replay[index]);
          await replayDrag(page, spec, problem, target, basename, index + 1, specFile, coverage);
          targets.push(target); current = target.state;
        }
        let certificate = await page.evaluate(() => window.Workbench.exportProof());
        assert(same(certificate.final, current));
        assert.equal(certificate.goal_reached, Q.isGoal(spec, problem, current));
        if (targets.length) {
          const beforeUndo = certificate;
          await page.click("#undo-button");
          const undone = await page.evaluate(() => window.Workbench.snapshot());
          assert.equal(undone.steps.length, targets.length - 1);
          assert(same(undone.state, targets.length === 1 ? problem.initial : targets[targets.length - 2].state));
          ++coverage.undoChecks;
          await replayDrag(page, spec, problem, targets[targets.length - 1], basename, targets.length, specFile, coverage);
          certificate = await page.evaluate(() => window.Workbench.exportProof());
          assert(same(certificate, beforeUndo), "Undo followed by the same physical drag changed the certificate");
        }
        const certificateFile = path.join(reportDir, basename + ".history.json");
        const exported = await downloadedCertificate(page, certificateFile);
        assert(same(exported, certificate), "The downloaded proof differs from the displayed proof");
        const checked = check(certificateFile, specFile, problem.id, "--history", certificate.goal_reached);
        const canonicalFile = path.join(reportDir, basename + ".canonical.json");
        const canonical = await downloadedCertificate(page, canonicalFile, "#export-canonical-button");
        assert.equal(Object.hasOwn(canonical, "steps"), false, "Canonical proofs must not require raw drag-step records");
        const expectedCanonical = { ...certificate, format: "q71-canonical-v1" };
        delete expectedCanonical.steps;
        assert(same(canonical, expectedCanonical), "The canonical proof differs from the normalized full-history payload");
        assert(same(canonical, await page.evaluate(() => window.Workbench.exportCanonical())));
        const canonicalChecked = check(canonicalFile, specFile, problem.id, "--canonical", certificate.goal_reached);
        ++coverage.canonicalChecks;
        const events = await page.evaluate(() => window.Workbench.audit());
        assert(events.some(event => event.type === "pointerdown"));
        assert(events.some(event => event.type === "pointermove"));
        assert(events.some(event => event.type === "pointerup"));
        assert(events.every(event => event.trusted), "Pointer replay used synthetic, untrusted events");
        reports.push({ calculus: spec.id, problem: problem.id, inference_count: certificate.steps.length, goal_reached: certificate.goal_reached, certificate: path.relative(root, certificateFile), canonical_certificate: path.relative(root, canonicalFile), goal_key: certificate.goal_key, derivation_key: certificate.derivation_key, trusted_pointer_events: events.length, checker: checked.status, canonical_checker: canonicalChecked.status });
        await page.click("#reset-button");
        const reset = await page.evaluate(() => window.Workbench.snapshot());
        assert(same(reset.state, problem.initial)); assert.equal(reset.steps.length, 0); ++coverage.resetChecks;
        if (coverage.deadEndWarnings === 0) {
          const trace = choiceDeadEnd(spec, problem);
          if (trace) {
            for (let i = 0; i < trace.length; ++i) await replayDrag(page, spec, problem, trace[i], basename + "-dead-end", i + 1, specFile, coverage);
            const stopped = await page.evaluate(() => window.Workbench.snapshot());
            assert(stopped.notice.includes("Certified dead end — undo needed"));
            assert.equal(Q.isGoal(spec, problem, stopped.state), false);
            assert.equal(stopped.analysis.status, "dead");
            const remainingMoves = Q.candidates(spec, problem, stopped.state).length;
            const finalAnalysisFile = path.join(reportDir, basename + "-dead-end.analysis.json");
            fs.writeFileSync(finalAnalysisFile, JSON.stringify(stopped.analysis, null, 2) + "\n");
            check(finalAnalysisFile, specFile, problem.id, "--analysis", false); ++coverage.analysisChecks;
            const partialFile = path.join(reportDir, basename + "-dead-end.history.json");
            const partial = await downloadedCertificate(page, partialFile);
            assert.equal(partial.goal_reached, false);
            check(partialFile, specFile, problem.id, "--history", false);
            await page.click("#undo-button");
            assert.equal((await page.evaluate(() => window.Workbench.snapshot())).steps.length, trace.length - 1);
            await page.click("#reset-button");
            ++coverage.deadEndWarnings;
            deadEnds.push({ calculus: spec.id, problem: problem.id, steps: trace.length, first_search: trace[0].search, remaining_legal_moves: remainingMoves, certificate: path.relative(root, partialFile), analysis: path.relative(root, finalAnalysisFile), warning: stopped.notice });
          }
        }
        assert.deepEqual(errors, [], "Browser reported runtime errors");
      }
    }
    assert(reports.length > 0, "No replay problems were declared");
    await checkLabelEscaping(page, firstSpec); ++coverage.labelEscapingChecks;
    assert.deepEqual(requests, [], "The offline workbench made a network request");
    assert.deepEqual(errors, []);
    const report = { status: "ok", browser: { executable, source: browserSource, version: browser.version() }, inference_input: "trusted pointerdown / pointermove / pointerup", network_policy: "All HTTP(S) requests blocked by the browser test context", network_requests: requests, coverage, dead_ends: deadEnds, problems: reports };
    fs.writeFileSync(path.join(root, "reports", "browser-replay.json"), JSON.stringify(report, null, 2) + "\n");
    process.stdout.write(JSON.stringify(report, null, 2) + "\n");
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error.stack || error); process.exitCode = 1; });
