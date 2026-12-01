"""Offline compiler boundary checks; mathematical replay lives in test_dom.mjs."""
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class CompileTests(unittest.TestCase):
    def test_inline_json_cannot_terminate_script(self):
        from compile_html import render
        cert = {'schema': 'q61/1', 'source': {'id': 'safe', 'title': '</script><img src=x onerror=alert(1)>',
                'kind': 'probability', 'layout_enabled': True},
                'initial_state': {'arm': 'fiber', 'u': '1', 'layout': '0'}, 'analysis': {}, 'replay': []}
        html = render(cert)
        scripts = re.findall(r'<script(?: [^>]*)?>(.*?)</script>', html, re.S)
        self.assertEqual(len(scripts), 3)
        payload = next(s for s in scripts if s.lstrip().startswith('{'))
        self.assertEqual(json.loads(payload), cert)
        self.assertNotIn('<img src=x', html)
        class References(HTMLParser):
            def __init__(self):
                super().__init__()
                self.external = []
            def handle_starttag(self, tag, attrs):
                self.external.extend((tag, key, value) for key, value in attrs if key in ('src', 'href'))
        references = References()
        references.feed(html)
        self.assertEqual(references.external, [])
        self.assertNotRegex(html, r'(?i)https?://')

    def test_unsupported_schema_fails_closed(self):
        from compile_html import render
        with self.assertRaises(ValueError):
            render({'schema': 'unverified/99'})


if __name__ == '__main__':
    unittest.main()
