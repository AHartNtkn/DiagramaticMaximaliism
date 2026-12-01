"""Behavioral tests for exact continuous derivation, not render snapshots."""
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class EngineContract(unittest.TestCase):
    def engine(self):
        self.assertTrue((ROOT / 'engine.py').exists(), 'continuous derivation engine is not implemented')
        from engine import derive
        return derive

    def base(self):
        return {'schema':'cg/1','name':'arbitrary label','states':['a','b','h'],
                'parameters':['alpha','beta'],
                'domain':['a > 0','b > 0','h >= 0'],
                'equations':['h**2-alpha*(a**2+b**2)-beta*a*b'],
                'functionals':{},'fields':{},
                'tasks':[{'kind':'inequality','lhs':'h','rhs':'(a+b)/2','relation':'<=','variables':['a','b']}]}

    def test_derive_symbolic_conic_and_full_parameter_boundaries(self):
        import sympy as s
        derive=self.engine()
        proof=derive(self.base())
        q=proof['quadratics'][0]
        a,b=s.symbols('alpha beta')
        self.assertEqual(s.expand(s.sympify(q['symmetric']['A'],locals={'alpha':a,'beta':b})-(2*a+b)),0)
        self.assertEqual(s.expand(s.sympify(q['symmetric']['B'],locals={'alpha':a,'beta':b})-(2*a-b)),0)
        self.assertEqual(len(q['symmetric']['parameter_boundaries']),5)

    def test_name_has_no_effect_on_derivation(self):
        derive=self.engine()
        spec=self.base(); a=derive(spec);spec['name']='not a recognized world';b=derive(spec)
        a.pop('spec_sha256');b.pop('spec_sha256')
        self.assertEqual(a,b)

    def test_renaming_variables_preserves_correct_geometry(self):
        derive=self.engine(); spec=self.base()
        spec['states']=['x','y','z'];spec['domain']=['x > 0','y > 0','z >= 0']
        spec['equations']=['z**2-alpha*(x**2+y**2)-beta*x*y']
        spec['tasks'][0].update(lhs='z',rhs='(x+y)/2',variables=['x','y'])
        q=derive(spec)['quadratics'][0]
        self.assertEqual(q['variables'],['x','y']);self.assertEqual(q['height'],'z')

    def test_ablation_removes_actual_reduction_data(self):
        derive=self.engine()
        q=derive(self.base(),disabled={'pullback'})['quadratics'][0]
        self.assertNotIn('reduced',q)

    def test_rejects_executable_expression(self):
        derive=self.engine();spec=self.base()
        spec['equations']=["__import__('os').system('false')"]
        with self.assertRaises(ValueError):derive(spec)


if __name__ == '__main__':
    unittest.main()
