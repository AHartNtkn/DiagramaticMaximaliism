"""Run the shipped gallery's navigation and selection events in a minimal DOM."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

import gallery


HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")


# This DOM double implements only the operations that this event replay uses.
# It has no CSS layout, geometry measurement, rasterizer or accessibility tree.
DOM = r"""
const fs = require("node:fs");

class Node {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.attributes = {};
    this.listeners = {};
    this.dataset = {};
    this.style = {};
    this.classList = {add: () => {}};
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute(key, value) { this.attributes[key] = String(value); }
  removeAttribute(key) { delete this.attributes[key]; }
  addEventListener(key, callback) { this.listeners[key] = callback; }
  focus() {}
  all() {
    return this.children.flatMap(child => child instanceof Node ? [child, ...child.all()] : []);
  }
  querySelectorAll(tag) { return this.all().filter(child => child.tag === tag); }
  querySelector(tag) { return this.querySelectorAll(tag)[0]; }
}

const elements = {};
const document = {
  createElement: tag => new Node(tag),
  createTextNode: text => Object.assign(new Node("text"), {textContent: text}),
  createElementNS: (_, tag) => new Node(tag),
  getElementById: id => elements[id] ??= new Node("div")
};

document.getElementById("gallery-data").textContent = JSON.stringify([{
  raw: JSON.parse(fs.readFileSync("fixtures/controls.json")),
  certificate: JSON.parse(fs.readFileSync("controls.cert.json"))
}]);
"""

EVENTS = r"""
const pages = nav.querySelectorAll("button");
let clickCount = 0;
let selectorCount = 0;
for (const page of pages) {
  page.listeners.click();
  for (const select of view.querySelectorAll("select")) {
    select.value = select.children.length - 1;
    select.listeners.change();
    selectorCount++;
  }
  for (const tag of ["g", "button"]) {
    const controls = view.querySelectorAll(tag).filter(control => control.listeners.click);
    if (controls.length) {
      controls[controls.length - 1].listeners.click();
      clickCount++;
    }
  }
}
process.stdout.write(JSON.stringify({
  pages: pages.length, selectorChanges: selectorCount, diagramOrSelectionClicks: clickCount
}));
"""


class GalleryDOMTests(unittest.TestCase):
    @unittest.skipUnless(NODE, "Node is unavailable")
    def test_disclosed_navigation_and_selection_events(self):
        script = gallery.BODY.split("<script>", 1)[1].split("</script>", 1)[0]
        process = subprocess.run(
            [NODE, "-"], input=DOM + script + EVENTS, cwd=HERE,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout), {
            "pages": 22, "selectorChanges": 56, "diagramOrSelectionClicks": 25,
        })


if __name__ == "__main__":
    unittest.main()
