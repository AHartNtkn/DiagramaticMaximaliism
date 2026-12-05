"""Check that a fresh native subject can be read directly from SVG marks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import json

from draw import figure
from synthesize import synthesize


def cyclic(names):
    n = len(names)
    table = [(a + b) % n for a in range(n) for b in range(n)]
    return {'elements': names, 'operations': [{'name': 'add<&>', 'table': table}]}


class DrawTests(unittest.TestCase):
    def test_read_both_inputs_and_result_from_marks(self):
        source = cyclic(['zero & unmarked', '<toggle>'])
        certificate = synthesize(source)
        for family in certificate['families']:
            for layout in family['layouts']:
                for a in range(2):
                    for b in range(2):
                        names = source['elements']
                        tree, answer = figure(source, certificate, 'add<&>', names[a], names[b],
                                              layout['id'], None)
                        # Parse the exported XML and use only the board marks and the figure's key.
                        ns = {'s': 'http://www.w3.org/2000/svg'}
                        picture = ET.fromstring(ET.tostring(tree.getroot()))
                        boards = {}
                        key = {}
                        for row in picture.findall('s:g', ns):
                            marks = tuple(site.get('data-mark') for site in row.findall('s:rect', ns))
                            if row.get('data-role') == 'key':
                                key[marks] = row.findall('s:text', ns)[-1].text
                            else:
                                boards[row.get('data-role')] = marks
                        self.assertEqual(key[boards['left']], names[a])
                        self.assertEqual(key[boards['right']], names[b])
                        self.assertEqual(key[boards['result']], names[(a+b) % 2])
                        self.assertEqual(answer, names[(a+b) % 2])

    def test_refusal_does_not_create_a_drawing(self):
        script = Path(__file__).with_name('draw.py')
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'cyclic.json'
            source.write_text(json.dumps(cyclic(['a', 'b', 'c'])))
            output = Path(directory) / 'drawing.svg'
            run = subprocess.run([sys.executable, str(script), str(source), 'add<&>', 'a', 'b',
                                  str(output)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn('No faithful uniform binary-site layout', run.stderr)
            self.assertFalse(output.exists())

    def test_singleton_readback(self):
        source = cyclic(['only'])
        tree, answer = figure(source, synthesize(source), 'add<&>', 'only', 'only', None, None)
        self.assertEqual(answer, 'only')
        self.assertEqual([e.text for e in tree.getroot().iter('text')].count('Empty board'), 4)


if __name__ == '__main__':
    unittest.main()
