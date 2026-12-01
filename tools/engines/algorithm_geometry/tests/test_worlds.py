import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('q76_world_producer', ROOT / 'compiler.py')
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


class WorldTests(unittest.TestCase):
    def run_world(self, filename, inp, policy='first'):
        path = ROOT / 'specs' / filename
        self.assertTrue(path.exists(), 'World specification is not yet implemented')
        specification = engine.loads(path.read_text())
        return engine.execute(specification, inp, policy)

    def test_gcd_quotient_tiling_and_bezout(self):
        run = self.run_world('gcd.json', {'a': 1071, 'b': 462})
        self.assertEqual(run['certificate']['g'], 21)
        self.assertEqual(run['certificate']['quotients'], [2, 3, 7])
        x, y = run['certificate']['coefficients']
        self.assertEqual(1071*x + 462*y, 21)
        self.assertEqual(run['summary']['steps'], 3)
        self.assertEqual(run['summary']['final_potential'], 0)
        self.assertEqual(run['snapshots'][-1]['state']['tiles'][-1]['side'], 21)

    def test_sorting_choices_and_exact_crossing_count(self):
        inp = {'permutation': [3, 2, 1]}
        left = self.run_world('sorting.json', inp, 'first')
        right = self.run_world('sorting.json', inp, 'last')
        self.assertEqual(left['certificate']['sorted'], [1, 2, 3])
        self.assertEqual(left['summary']['steps'], 3)
        self.assertEqual(right['summary']['steps'], 3)
        self.assertNotEqual(left['summary']['work'], right['summary']['work'])

    def test_maxflow_zigzag_vs_shortest(self):
        inp = {'n': 4, 'source': 0, 'sink': 3,
               'edges': [[0, 1, 8], [0, 2, 8], [1, 3, 8], [2, 3, 8], [1, 2, 1]],
               'positions': [[90, 190], [300, 90], [300, 290], [510, 190]]}
        short = self.run_world('maxflow.json', inp, 'min_work')
        zig = self.run_world('maxflow.json', inp, 'max_work')
        self.assertEqual(short['certificate']['value'], 16)
        self.assertEqual(short['certificate']['capacity'], 16)
        self.assertEqual(short['summary']['steps'], 2)
        self.assertEqual(zig['summary']['steps'], 16)
        self.assertEqual(short['summary']['work'], 4)
        self.assertEqual(zig['summary']['work'], 48)
        self.assertTrue(any(any(e < 0 for e in a['path']) for a in zig['actions']))


if __name__ == '__main__':
    unittest.main()
