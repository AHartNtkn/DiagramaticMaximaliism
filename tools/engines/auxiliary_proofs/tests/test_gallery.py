"""Validate complete offline packaging and safe embedded claim data."""

import json
import re
import unittest

import gallery


class GalleryTests(unittest.TestCase):
    def test_bundle_round_trip_and_script_boundary_escaping(self):
        title = '</script><script>alert("bad")</script> & \u2028'
        bundle = {"items": [{"id": "safe", "family": "B", "title": title,
                             "claim": {"kind": "count"}, "result": {"status": "unknown"}}]}
        rendered = gallery.build(bundle)
        payload = re.search(r'<script id="bundle" type="application/json">(.*?)</script>', rendered, re.S).group(1)
        self.assertEqual(json.loads(payload), bundle)
        self.assertNotIn(title, rendered)
        self.assertNotIn("__BUNDLE_JSON__", rendered)
        self.assertIn("connect-src 'none'", rendered)

    def test_no_external_scripts_fonts_or_styles(self):
        rendered = gallery.build({"items": []})
        self.assertNotRegex(rendered, r'<(?:script|link)[^>]+(?:src|href)=["\']https?://')
        self.assertNotIn("@import", rendered)
        self.assertIn('viewBox="0 0 960 530"', rendered)
        self.assertIn("Sliders and curves show numerical display instances", rendered)

    def test_malformed_bundle_rejected(self):
        with self.assertRaises(ValueError):
            gallery.build({})
        with self.assertRaises(ValueError):
            gallery.build({"items": [{"claim": {}}]})


if __name__ == "__main__":
    unittest.main()
