"""Executable renderer contracts: artifact integrity and actual QtWebEngine DOM."""
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import struct
import tempfile
import unittest
import xml.etree.ElementTree as ET

from slicer_renderer_test import run
from check_gallery import verify as verify_gallery


ROOT = Path(__file__).resolve().parents[1]


class GalleryParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self.styles = []
        self.references = []
        self.active = None

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        for name in ('src', 'href', 'action', 'poster'):
            if name in attributes:
                self.references.append(attributes[name])
        if tag in ('script', 'style'):
            self.active = {'tag': tag, 'attributes': attributes, 'text': ''}

    def handle_data(self, text):
        if self.active is not None:
            self.active['text'] += text

    def handle_endtag(self, tag):
        if self.active is not None and self.active['tag'] == tag:
            (self.scripts if tag == 'script' else self.styles).append(self.active)
            self.active = None


class RendererArtifactContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / 'Q60-views.html').read_text()
        cls.parsed = GalleryParser()
        cls.parsed.feed(cls.html)

    def test_complete_html_payload_and_each_scene_match_manifest(self):
        manifest = json.loads((ROOT / 'view-digests.json').read_text())
        self.assertEqual(hashlib.sha256(self.html.encode()).hexdigest(), manifest['html_sha256'])
        payload_script = next(script for script in self.parsed.scripts if script['attributes'].get('id') == 'payload')
        raw = payload_script['text']
        observed = hashlib.sha256(raw.encode()).hexdigest()
        self.assertEqual(observed, payload_script['attributes']['data-sha256'])
        self.assertEqual(observed, manifest['payload_sha256'])
        scenes = json.loads(raw)['scenes']
        self.assertGreaterEqual(len(scenes), 12)
        actual = []
        for scene in scenes:
            self.assertEqual(hashlib.sha256(scene['encoded'].encode()).hexdigest(), scene['sha256'])
            actual.append({'id': json.loads(scene['encoded'])['id'], 'sha256': scene['sha256']})
        self.assertEqual(actual, manifest['scenes'])
        self.assertEqual(len(actual), len({scene['id'] for scene in actual}))

    def test_embedded_executed_client_is_the_reviewed_source(self):
        clients = [script for script in self.parsed.scripts if script['attributes'].get('type') != 'application/json']
        self.assertEqual(len(clients), 1)
        self.assertEqual(clients[0]['text'].strip(), (ROOT / 'gallery.js').read_text().strip())
        self.assertNotIn('@@', self.html)

    def test_document_has_no_external_asset_dependency(self):
        self.assertFalse(self.parsed.references)
        for style in self.parsed.styles:
            self.assertIsNone(re.search(r'@import|url\s*\(', style['text'], re.I))
        client = (ROOT / 'gallery.js').read_text()
        self.assertIsNone(re.search(r'\b(?:fetch|WebSocket|XMLHttpRequest|sendBeacon)\s*\(', client))

    def test_forged_claims_fail_fresh_replay_despite_consistent_hashes(self):
        payload_script = next(script for script in self.parsed.scripts if script['attributes'].get('id') == 'payload')
        payload = json.loads(payload_script['text'])
        scene = next(json.loads(entry['encoded']) for entry in payload['scenes']
                     if json.loads(entry['encoded'])['verdict']['status'] == 'Certified')
        name = scene['id']
        original_verdict = scene['verdict']
        forged_verdict = dict(scene['verdict'])
        forged_verdict['claims'] = ['FORGED: the checked equations prove 0 = 1']
        pattern = r'(<script[^>]*id="payload"[^>]*data-sha256=")([0-9a-f]+)("[^>]*>)([\s\S]*?)(</script>)'
        match = re.search(pattern, self.html)
        self.assertIsNotNone(match)
        with tempfile.TemporaryDirectory(prefix='q60-forged-verdict-') as temporary:
            directory = Path(temporary)
            artifacts = directory / 'artifacts'
            artifacts.mkdir()
            specifications = directory / 'specs'
            specifications.mkdir()
            for suffix in ('input', 'certificate'):
                shutil.copy2(ROOT / 'artifacts' / (name + '.' + suffix + '.json'), artifacts)
            shutil.copy2(ROOT / 'artifacts' / (name + '.input.json'), specifications / (name + '.json'))
            shutil.copy2(ROOT / 'checker.py', directory / 'checker.py')
            html_path = directory / 'Q60-views.html'
            manifest_path = directory / 'view-digests.json'

            def install_verdict(verdict):
                scene['verdict'] = verdict
                encoded = json.dumps(scene, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
                scene_hash = hashlib.sha256(encoded.encode()).hexdigest()
                payload['scenes'] = [{'encoded': encoded, 'sha256': scene_hash}]
                raw = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
                raw = raw.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
                payload_hash = hashlib.sha256(raw.encode()).hexdigest()
                html = self.html[:match.start(2)] + payload_hash + match.group(3) + raw + self.html[match.end(4):]
                (artifacts / (name + '.verdict.json')).write_text(json.dumps(verdict))
                html_path.write_text(html)
                manifest_path.write_text(json.dumps({'schema': 'q60-view-digests-v1', 'html': html_path.name,
                                                    'html_sha256': hashlib.sha256(html.encode()).hexdigest(),
                                                    'payload_sha256': payload_hash,
                                                    'scenes': [{'id': name, 'sha256': scene_hash}]}))

            install_verdict(original_verdict)
            self.assertEqual(verify_gallery(html_path, manifest_path, replay=True)['status'], 'verified')
            install_verdict(forged_verdict)
            self.assertEqual(verify_gallery(html_path, manifest_path, replay=False)['status'], 'verified')
            with self.assertRaisesRegex(ValueError, 'complete gallery verdict'):
                verify_gallery(html_path, manifest_path, replay=True)

            original_plot = json.loads(json.dumps(scene['plot']))
            scene['plot']['formulas']['forged_formula'] = '0 = 1'
            install_verdict(original_verdict)
            with self.subTest(mutation='rehashed false plot formula'):
                with self.assertRaisesRegex(ValueError, 'plot differs from the frozen renderer'):
                    verify_gallery(html_path, manifest_path, replay=True)

            scene['plot'] = original_plot
            install_verdict(original_verdict)
            self.assertEqual(verify_gallery(html_path, manifest_path, replay=True)['status'], 'verified')
            sentinel = directory / 'holdout'
            sentinel.mkdir()
            # This empty inventory sentinel encodes no mathematical system.
            (sentinel / 'spec.json').write_text('{}\n')
            with self.subTest(mutation='omitted required inventory entry'):
                with self.assertRaisesRegex(ValueError, 'omits or duplicates a required'):
                    verify_gallery(html_path, manifest_path, replay=True)


@unittest.skipIf(os.environ.get('Q60_SKIP_RENDERER_TESTS') == '1', 'browser replay explicitly omitted')
class RendererBrowserContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix='q60-real-browser-tests-')
        cls.output = Path(cls.temporary.name)
        cls.result = run(output=cls.output)
        cls.passed = {record['name']: record.get('detail') for record in cls.result.get('checks', [])}

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def assertRuntimeCheck(self, name):
        self.assertIn(name, self.passed, json.dumps(self.result.get('failures', self.result), indent=2))

    def test_real_browser_finished_without_javascript_errors(self):
        self.assertEqual(self.result['status'], 'passed', json.dumps(self.result, indent=2))
        self.assertIn('QtWebEngine', self.result['engine'])
        self.assertEqual(self.result['runtime_errors'], [])
        self.assertEqual(self.result['resource_urls'], [])

    def test_sliders_initialize_and_execute_all_endpoints(self):
        self.assertRuntimeCheck('initial slider positions equal the displayed mathematical values')
        self.assertRuntimeCheck('all slider endpoints and midpoints execute actual input handlers')
        self.assertGreaterEqual(self.result['slider_events'], 120)

    def test_real_css_filters_and_mobile_layout(self):
        self.assertRuntimeCheck('all navigation filters affect actual CSS visibility')
        self.assertRuntimeCheck('420-pixel real-browser mobile layout and screenshot')
        self.assertTrue(self.result['mobile']['no_horizontal_overflow'])
        self.assertTrue(all(' ' not in card['body_columns'].strip()
                            for card in self.result['mobile']['cards']))

    def test_invalid_scopes_are_rejected_and_visibly_warned(self):
        for name in ('invalid parameter scopes produce visible diagnostic warnings',
                     'scope predicate enforces declared rational parameter bounds',
                     'scope predicate enforces finite, negative, and nonzero assumptions'):
            self.assertRuntimeCheck(name)

    def test_digest_corruption_prevents_every_badge(self):
        self.assertRuntimeCheck('payload and individual-view corruption fail closed before badges')
        self.assertEqual(len(self.result['corruption_tests']), 2)
        for record in self.result['corruption_tests']:
            self.assertEqual(record['integrity'], 'failed')
            self.assertEqual(record['badges'], 0)
            self.assertEqual(record['cards'], 0)

    def test_mathematical_endpoints_and_euclidean_geometry(self):
        for name in ('uniform fiber endpoints and every pairwise projection',
                     'every probability slider box vertex has nonnegative linked masses',
                     'periodic circle exists only on the positive-growth display stratum',
                     'circle and normal-envelope views preserve Euclidean aspect ratio',
                     'power conjugate equality and nonpositive dual branch'):
            self.assertRuntimeCheck(name)

    def test_each_rendered_svg_exports_valid_finite_xml(self):
        self.assertEqual(len(self.result['svg_exports']), self.result['scene_count'])
        for record in self.result['svg_exports']:
            path = self.output / record['file']
            text = path.read_text()
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), record['sha256'])
            root = ET.fromstring(text)
            self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
            self.assertGreater(len(list(root)), 0)
            self.assertIsNone(re.search(r'NaN|Infinity', text))

    def test_browser_captured_desktop_and_mobile_pixels(self):
        for filename, dimensions in [('desktop.png', (1440, 1000)), ('mobile.png', (420, 900))]:
            data = (self.output / filename).read_bytes()
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II', data[16:24]), dimensions)
            self.assertGreater(len(data), 10000)


if __name__ == '__main__':
    unittest.main()
