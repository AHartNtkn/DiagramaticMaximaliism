import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import render
from rewrite_engine import demo_inputs, synthesize


class RenderBuild(unittest.TestCase):
    def parsed(self, html):
        m = re.search(r'<script id="q65-data" type="application/json">\n(.*?)\n</script>',html,re.S)
        self.assertIsNotNone(m)
        self.assertNotIn("<",m[1])
        return json.loads(m[1])

    def test_template_tokens_and_angle_chars_remain_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence, page = Path(tmp)/"record.json",Path(tmp)/"inspect.html"
            record = dict(synthesize(demo_inputs()["word-join"]),name="@@VIEWER@@<@@INSPECTOR@@")
            evidence.write_text(json.dumps(record))
            render.render(evidence,page)
            doc = self.parsed(page.read_text())
            self.assertEqual(doc["records"],[record])
            self.assertEqual(doc["comparisons"],[])

    def test_embed_checked_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence, page = Path(tmp)/"bundle.json",Path(tmp)/"inspect.html"
            record = dict(synthesize(demo_inputs()["word-mutation"]),name="before")
            evidence.write_text(json.dumps(record))
            original_run = subprocess.run
            def after_check(*args,**kwargs):
                result = original_run(*args,**kwargs)
                evidence.write_text(json.dumps(dict(record,name="after")))
                return result
            with patch.object(render.subprocess,"run",after_check):
                render.render(evidence,page)
            self.assertEqual(self.parsed(page.read_text())["records"],[record])
