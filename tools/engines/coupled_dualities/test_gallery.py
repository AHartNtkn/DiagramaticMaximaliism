"""Exercise standalone gallery generation and browser interactions."""

import hashlib
import html.parser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")
CHROMIUM = os.environ.get("Q64_TEST_CHROMIUM") or shutil.which("chromium")
NODE_MODULES = os.environ.get("CODEX_PRIMARY_RUNTIME_NODE_MODULES", "")
PLAYWRIGHT = Path(NODE_MODULES) / "playwright" if NODE_MODULES else None


def has_chromium():
    if not CHROMIUM:
        return False
    try:
        return subprocess.run([CHROMIUM, "--version"], capture_output=True, timeout=3).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


class GalleryParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.payload = ""
        self.reading_payload = False
        self.reading_program = False
        self.program = ""
        self.scripts = 0
        self.external = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "script":
            self.scripts += 1
            self.reading_payload = attributes.get("id") == "gallery-data"
            self.reading_program = not self.reading_payload
        if "src" in attributes or tag == "link":
            self.external.append((tag, attrs))

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_payload = False
            self.reading_program = False

    def handle_data(self, data):
        if self.reading_payload:
            self.payload += data
        if self.reading_program:
            self.program += data


def control(relation_id="r"):
    relation = {
        "id": relation_id, "left": ["p", "q"], "right": ["zero", "upper", "all"],
        "matrix": [[0, 0, 1], [0, 1, 1]],
    }
    raw = {
        "version": 1, "relations": [relation], "operations": [], "actions": [],
        "algebras": [], "pairings": [], "linear_maps": [],
        "maps": [{"id": "f", "source": relation_id, "target": relation_id, "table": [0, 1]}],
    }
    cert = {
        "version": 1,
        "input_sha256": hashlib.sha256(json.dumps(
            raw, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode()).hexdigest(),
        "results": {
            "relations": [{"id": relation_id, "concepts": [[0, 7], [2, 6], [3, 4]],
                           "covers": [[0, 1], [1, 2]]}],
            "groups": [], "actions": [], "algebras": [], "pairings": [], "linear_maps": [],
            "topologies": [{"id": relation_id, "valid": True, "opens": [0, 2, 3],
                            "closed": [0, 1, 3], "order": [3, 2], "quotient": [1, 2]}],
            "maps": [{"id": "f", "preimages": [0, 2, 3], "continuous": True,
                      "monotone": True, "bad_open": None, "bad_order": None,
                      "quotient_opens": [0, 2, 3], "quotient_map": True}],
            "tasks": [{"id": "f/order", "kind": "subset",
                       "a": ["1", "1", "0", "1"], "b": ["1", "1", "0", "1"]}],
            "spatial": [], "ledger": [],
        },
    }
    return raw, cert


class GalleryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.output = self.directory / "gallery.html"

    def generate(self, *controls):
        files = []
        for index, (raw, cert) in enumerate(controls):
            pair = [self.directory / f"{index}-{kind}.json" for kind in ("raw", "certificate")]
            for path, document in zip(pair, (raw, cert)):
                path.write_text(json.dumps(document), encoding="utf-8")
            files.append(pair)
        command = [sys.executable, str(HERE / "gallery.py"), *map(str, files[0]), str(self.output)]
        for pair in files[1:]:
            command.extend(["--extra", *map(str, pair)])
        return subprocess.run(command, text=True, capture_output=True)

    def test_opaque_script_text_stays_data_and_extra_documents_are_embedded(self):
        hostile_id = '</script><script>alert("x")</script>'
        examples = [control(hostile_id), control("next")]
        process = self.generate(*examples)
        self.assertEqual(process.returncode, 0, process.stderr)
        parser = GalleryParser()
        parser.feed(self.output.read_text(encoding="utf-8"))
        self.assertEqual(parser.scripts, 2)
        self.assertEqual(parser.external, [])
        self.assertEqual(json.loads(parser.payload), [
            {"raw": raw, "certificate": cert} for raw, cert in examples
        ])

    def test_rejects_a_certificate_for_different_raw_input(self):
        raw, _ = control("different")
        _, certificate = control()
        process = self.generate((raw, certificate))
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("input hash", process.stderr)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(NODE, "Node is unavailable")
    def test_shipped_javascript_reports_exact_changed_map_witnesses(self):
        process = self.generate(control())
        self.assertEqual(process.returncode, 0, process.stderr)
        parser = GalleryParser()
        parser.feed(self.output.read_text(encoding="utf-8"))
        assertions = r"""
const assert = require('node:assert/strict');
const topology = {opens: [0, 2, 3], order: [3, 2]};
const original = examineMap(topology, topology, 2, [0, 1]);
assert.equal(original.continuous, true);
assert.equal(original.monotone, true);
const reversed = examineMap(topology, topology, 2, [1, 0]);
assert.equal(reversed.continuous, false);
assert.equal(reversed.monotone, false);
assert.deepEqual(reversed.preimages, [0n, 1n, 3n]);
assert.deepEqual(reversed.badOpen, [false, true, false]);
assert.deepEqual(reversed.pairs.filter(pair => pair.failed),
                 [{x: 0, y: 1, premise: true, conclusion: false, failed: true}]);
assert.deepEqual(mapClassLinks([1, 2, 4], [1, 2], [1, 1, 0]), {
  sourceToTarget: [[1], [1], [0]], targetToSource: [[2], [0, 1]]
});
assert.deepEqual(mapClassLinks([3], [1, 2], [0, 1]), {
  sourceToTarget: [[0, 1]], targetToSource: [[0], [0]]
});
const parsed = parsePayload('{"mask":9223372036854775809,"id":"9223372036854775809"}');
assert.equal(has(parsed.mask, 63), true);
assert.equal(has(parsed.mask, 0), true);
assert.equal(parsed.id, '9223372036854775809');
"""
        run = subprocess.run([NODE, "-"], input=parser.program + assertions,
                             text=True, capture_output=True, timeout=15)
        self.assertEqual(run.returncode, 0, run.stderr)

    @unittest.skipUnless(NODE and PLAYWRIGHT and PLAYWRIGHT.is_dir() and has_chromium(),
                         "Chromium and Playwright are unavailable")
    def test_dual_selection_and_live_map_witnesses(self):
        process = self.generate(control())
        self.assertEqual(process.returncode, 0, process.stderr)
        script = r"""
const { chromium } = require(process.argv[1]);
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({executablePath: process.argv[2], args: ["--no-sandbox"]});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.goto(process.argv[3]);
    await page.getByRole("button", {name: "Left support {q}", exact: true}).click();
    const selected = page.locator('[aria-pressed="true"].lattice-node');
    assert.equal(await selected.count(), 2);
    assert.equal(await selected.nth(1).getAttribute("aria-label"), "Right support {upper, all}");

    await page.getByRole("button", {name: "Map f", exact: true}).click();
    assert.equal(await page.locator("#map-result").getAttribute("data-continuous"), "true");
    await page.getByLabel("Image of q", {exact: true}).selectOption("0");
    await page.getByLabel("Image of p", {exact: true}).selectOption("1");
    assert.equal(await page.locator("#map-result").getAttribute("data-continuous"), "false");
    assert.equal(await page.locator("#map-result").getAttribute("data-monotone"), "false");
    assert.match(await page.locator("#map-result").innerText(), /p ≤ q.*q ≰ p/s);
    assert.match(await page.locator("#map-result").innerText(), /\{q\}.*\{p\}/s);
    await page.getByRole("button", {name: "Reset images", exact: true}).click();
    assert.equal(await page.locator("#map-result").getAttribute("data-continuous"), "true");
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
        browser = subprocess.run(
            [NODE, "-e", script, str(PLAYWRIGHT), CHROMIUM, self.output.as_uri()],
            text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(browser.returncode, 0, browser.stderr)


if __name__ == "__main__":
    unittest.main()
