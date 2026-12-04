import unittest
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from recipes import check_certificate, decode_readings, synthesize
from workbench import acquire


class StripTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((Path(__file__).parent / 'examples/reservoir.json').read_text())

    def test_native_grid_and_word_order(self):
        certificate = synthesize(self.source)
        check_certificate(self.source, certificate)
        double = 'double apricot'
        exchange = 'exchange lime and apricot'
        words = [tuple(row['word']) for row in certificate['basis']]
        self.assertIn((exchange, double), words)
        # Native closed forms give an independent source interpreter on this family.
        for a, p, l in product(range(4), repeat=3):
            measurements = {(): a+p+l, (double,): 2*a+p+l, (exchange,double): 2*l+p+a}
            self.assertEqual(decode_readings(certificate, [measurements[w] for w in words]), l)

    def test_control_removed(self):
        del self.source['controls']['exchange lime and apricot']
        certificate = synthesize(self.source)
        check_certificate(self.source, certificate)
        l, r = ([Fraction(x) for x in certificate['witnesses'][s]] for s in ('left','right'))
        self.assertNotEqual(l[2], r[2])
        self.assertEqual(l[0], r[0])
        self.assertEqual(l[1]+l[2], r[1]+r[2])
        with TemporaryDirectory() as d:
            cases = acquire(self.source, dict.fromkeys(self.source['kinds'], 0),
                            certificate, Path(d), True)['cases']
            self.assertEqual([s['length'] for s in cases['left']['steps']],
                             [s['length'] for s in cases['right']['steps']])

    def test_fractional_readback_and_modified_drawing(self):
        certificate = synthesize(self.source)
        sample = {'apricot':'9/4', 'plum':'0', 'lime':'7/3'}
        with TemporaryDirectory() as d:
            out = Path(d)
            report = acquire(self.source, sample, certificate, out, True)
            self.assertEqual(report['cases']['sample']['native_task'],'7/3')
            self.assertEqual(acquire(self.source, sample, certificate, out, False), report)
            svg = out/'sample-0-0.svg'
            svg.write_text(svg.read_text().replace('width="55"', 'width="56"', 1))
            with self.assertRaises(ValueError):
                acquire(self.source, sample, certificate, out, False)


class WireTests(unittest.TestCase):
    def test_subdivision_and_connectivity_promise(self):
        from wire_census import read
        graph = Path(__file__).parent/'examples/subdivided-diamond.svg'
        self.assertEqual(read(graph, connected=True), {'disks':5,'ports':12,'cycle_rank':2})
        with self.assertRaises(ValueError):
            read(graph, connected=False)
