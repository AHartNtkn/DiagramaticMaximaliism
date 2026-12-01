import copy
import hashlib
import json
from pathlib import Path
import unittest
from synthesize import build_certificate,canonical


ROOT=Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_source_binding_and_exact_replay(self):
        spec=json.loads((ROOT/'specs/probability.json').read_text())
        certificate=build_certificate(spec)
        self.assertEqual(certificate['source_sha256'],hashlib.sha256(canonical(spec).encode()).hexdigest())
        self.assertEqual(certificate['replay'][-1]['state'],certificate['initial_state'])
        self.assertEqual(certificate['replay'][-1]['observation'],certificate['initial_observation'])
    def test_source_is_not_mutated(self):
        spec=json.loads((ROOT/'specs/mechanical.json').read_text()); old=copy.deepcopy(spec)
        build_certificate(spec)
        self.assertEqual(spec,old)


if __name__=='__main__': unittest.main()
