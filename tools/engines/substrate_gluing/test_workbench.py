"""Offline packaging, precision and injection regression tests (no browser dependency)."""
from html.parser import HTMLParser
import copy
import subprocess
import sys
import json
from pathlib import Path
import tempfile
import unittest

import engine
import workbench


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.network = []
        self.scripts = {}
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ("href", "src", "action", "srcset"):
            if name in attrs and not attrs[name].startswith("#"):
                self.network.append((tag, name, attrs[name]))
        if tag == "script":
            self.active = attrs["id"]
            self.scripts[self.active] = ""

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = None

    def handle_data(self, text):
        if self.active:
            self.scripts[self.active] += text


class WorkbenchPackageTests(unittest.TestCase):
    def test_embeds_original_declaration_exactly_and_no_external_resource(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            position = [2**60 + 1, "1/7"]
            identity = {"matrix": [[1, 0], [0, 1]], "offset": [0, 0]}
            spec = {
                "schema": "q81-1", "id": "</script><script>bad()</script>@@SCRIPT@@",
                "title": "Exact coordinates and script terminators",
                "components": [
                    {"id": side, "family": "point", "states": ["p"], "anchors": {"p": position}}
                    for side in ["left", "right"]
                ],
                "interface": [{"id": "seam", "left": "p", "right": "p"}],
                "bridges": [{"id": "identity", "kind": "explicit", "maps": [identity, identity],
                             "contract": "isometry", "reader_probes": []}],
                "queries": [{"id": "equal", "semantic": "equality", "native": ["class_equal"],
                             "local": False, "external": False}],
                "lenses": [{"id": "point", "states": ["p"], "views": ["v"], "get": [0], "put": [[0]]}]
            }
            cert = engine.certificate(spec)
            inp, proof, out = [base / name for name in ("input", "cert", "out.html")]
            inp.write_text(json.dumps(spec))
            proof.write_text(json.dumps(cert))
            workbench.emit([inp], [proof], out)
            parser = Page()
            parser.feed(out.read_text())
            self.assertEqual(parser.network, [])
            self.assertEqual(set(parser.scripts), {"q81-data", "q81-script"})
            data = json.loads(parser.scripts["q81-data"])
            self.assertEqual(data["specs"], [spec])
            self.assertEqual(data["certificates"], [cert])
            self.assertEqual(parser.scripts["q81-script"],Path(workbench.__file__).with_name("workbench.js").read_text())
            self.assertTrue(cert["analysis"]["lenses"][0]["PutPut"])
            forged = copy.deepcopy(cert)
            forged["analysis"]["lenses"][0]["PutPut"] = False
            proof.write_text(json.dumps(forged))
            original = out.read_bytes()
            result = subprocess.run(
                [sys.executable, "-I", workbench.__file__, "--inputs", str(inp),
                 "--certificates", str(proof), "--out", str(out)],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0, "public renderer accepted a forged lens law")
            self.assertIn("independent verification", result.stderr)
            self.assertEqual(out.read_bytes(), original)
            cert["input_sha256"] = "0" * 64
            proof.write_text(json.dumps(cert))
            with self.assertRaisesRegex(ValueError, "verification"):
                workbench.emit([inp], [proof], out)
            with self.assertRaises(ValueError):
                workbench.emit([inp], [], out)


if __name__ == "__main__":
    unittest.main()
