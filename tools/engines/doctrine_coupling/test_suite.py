#!/usr/bin/env python3
"""Exact semantic and adversarial tests; no third-party dependencies."""
import copy
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent

class KernelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / 'checker.py'
        if not path.exists():
            cls.kernel = None
            return
        spec = importlib.util.spec_from_file_location('q91_kernel_test', path)
        cls.kernel = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.kernel)

    def require_kernel(self):
        self.assertIsNotNone(self.kernel, 'standalone exact checker has not been implemented')
        return self.kernel

    def test_rational_boolean_rejected(self):
        k = self.require_kernel()
        with self.assertRaises(ValueError):
            k.q(True)

    def test_duplicate_json_key_rejected(self):
        k = self.require_kernel()
        with self.assertRaises(ValueError):
            k.loads('{"x":1,"x":2}')

    def test_json_decimal_rejected(self):
        k = self.require_kernel()
        with self.assertRaises(ValueError):
            k.loads('{"x":0.25}')

    def test_qp_certificate_triangle(self):
        k = self.require_kernel()
        data = {'A':[[-1,0],[0,-1],[1,1]], 'b':[0,0,2],
                'point':[2,2], 'weights':[1,1], 'law_ids':['x','y','sum']}
        cert = {'status':'feasible','point':['1','1'],'multipliers':['0','0','2']}
        self.assertEqual(k.verify_qp(data,cert)['cost'], '2')
        cert['multipliers'][2] = '1'
        with self.assertRaises(ValueError):
            k.verify_qp(data,cert)

    def test_law_count_does_not_dominate(self):
        k = self.require_kernel()
        a = {'id':'a','laws':['L1','L2'],'costs':['0'],'margin':'1','interface':'x'}
        b = {'id':'b','laws':['L3'],'costs':['1'],'margin':'0','interface':'x'}
        self.assertFalse(k.dominates(a,b))

    def test_independent_projection_solver(self):
        path = ROOT / 'engine.py'
        self.assertTrue(path.exists(), 'untrusted certificate producer is missing')
        spec = importlib.util.spec_from_file_location('q91_producer_test', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        data = {'A': [[1,1],[-1,-1]], 'b':[1,-1], 'point':[0,0], 'weights':[1,4]}
        cert = module.solve_qp(data)
        self.assertEqual(cert['point'], ['4/5','1/5'])
        self.require_kernel().verify_qp(data, cert)

    def test_farkas_solver_empty_line(self):
        path = ROOT / 'engine.py'
        self.assertTrue(path.exists(), 'untrusted certificate producer is missing')
        spec = importlib.util.spec_from_file_location('q91_producer_test2', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        data = {'A': [[1],[-1]], 'b':[0,-1], 'point':[0], 'weights':[1]}
        cert = module.solve_qp(data)
        self.assertEqual(cert['status'], 'infeasible')
        self.require_kernel().verify_qp(data, cert)

    def test_local_external_composite_map_is_reported(self):
        k = self.require_kernel()
        data = {'states': [[0],[1],[2]], 'legal':[1,2], 'metric':'L1', 'edges':[],
                'queries':[2], 'laws':[{'id':'p','truth':[False,True,False]}], 'rules':[[1,0],[2,0]]}
        output, profile, cost = k.finite_repair(data)
        self.assertEqual(profile['E'], ['p'])
        self.assertEqual(output['queries'][0]['target'], 1)

    def test_linkage_symmetry_requires_edge_preservation(self):
        k = self.require_kernel()
        data = {'points':[[1,1],[-1,1],[-1,-1],[1,-1]],
                'edges':[{'ends':[0,1],'squared_length':4}], 'vertex':0,
                'symmetry':{'matrix':[[0,-1],[1,0]],'permutation':[1,2,3,0]}}
        with self.assertRaises(ValueError):
            k.geometry(data)

    def test_rigid_placement_moves_all_vertices(self):
        k = self.require_kernel()
        data = {'points':[[0,0],[1,0]], 'edges':[{'ends':[0,1],'squared_length':1}],
                'vertex':0,'symmetry':None,'point':[3,4]}
        output = k.geometry(data)
        self.assertEqual(output['points'], [['3','4'],['4','4']])
        self.assertEqual(output['point'], ['3','4'])

    def test_external_repair_must_preserve_local_laws(self):
        k = self.require_kernel()
        data = {'states':[[0],[1]],'legal':[1],'metric':'L1','edges':[],'queries':[0],
                'rules':[[1,0]],'laws':[{'id':'local_zero','truth':[True,False]}]}
        with self.assertRaises(ValueError):
            k.finite_repair(data)

if __name__ == '__main__':
    unittest.main(verbosity=2)
