import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class RegionTests(unittest.TestCase):
    def test_count_region_is_derived_with_exact_endpoint_closure(self):
        self.assertIsNotNone(importlib.util.find_spec("region"), "count-region derivation missing")
        from engine import synthesize
        from region import derive_region, check_region
        import exact
        req = {"format": "root-proof/1", "variables": ["x", "y"], "units": {"x": "1", "y": "1"},
               "window": {"x": ["-1", "4"], "y": ["-3", "3"]}, "model": {"=": "y*y-x"},
               "task": {"kind": "fiber_count", "parameter": "x", "classifiers": {"positive": {">": "y"}},
                        "select": {"class": "positive", "count": 1}}, "edits": []}
        atlas = synthesize(req)
        region = derive_region(req, atlas)
        self.assertTrue(check_region(req, atlas, region)["valid"])
        self.assertEqual(len(region["intervals"]), 1)
        interval = region["intervals"][0]
        low, high = exact.deserialize_sample([interval["lower"], interval["upper"]])
        self.assertEqual(exact.ra_sgn(low), 0)
        self.assertEqual(exact.ra_sgn(high-4), 0)
        self.assertFalse(interval["lower_closed"])
        self.assertTrue(interval["upper_closed"])
        region["sign_condition"]["relation"] = "<="
        with self.assertRaises(ValueError):
            check_region(req, atlas, region)


if __name__ == "__main__":
    unittest.main()
