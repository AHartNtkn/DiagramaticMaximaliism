import unittest

def inverse_request(branches=2, guards=True):
    t = {'param': 't'}
    x = ['coord', 'X', 0]
    eq = lambda a,b=0: {'op':'=','lhs':a,'rhs':b}
    nz = {'op':'!=','lhs':t,'rhs':0}
    return {'version':'Q107/1','base_dimension':2,'parameters':['t'],'domain':True,
            'premises':{'O':{'sort':'Point','coordinates':[0,0]},
                        'L':{'sort':'Line','coefficients':[0,1,0]},
                        'M':{'sort':'Line','coefficients':[t,1,-1]}},
            'guard_vocabulary':{'zero':eq(t)} if guards else {},
            'policy':{'constructors':['meet'],'max_depth':1,'max_branches':branches},
            'claim':{'binders':[{'name':'X','sort':'Point'}],
                     'predicate':{'op':'and','args':[eq(['coord','X',1]),
                       {'op':'or','args':[{'op':'and','args':[eq(t),eq(x)]},
                                         {'op':'and','args':[nz,eq(['*',t,x],1)]}]}]}}}

class GuardedTests(unittest.TestCase):
    def test_emitted_bounded_negative_round_trip(self):
        import engine, checker
        spec = {'version':'Q107/1','base_dimension':2,'parameters':[], 'domain':True,
                'premises':{'O':{'sort':'Point','coordinates':[0,0]},
                            'P':{'sort':'Point','coordinates':[2,0]}},
                'policy':{'constructors':['midpoint'],'max_depth':0,'max_branches':1},
                'claim':{'binders':[{'name':'X','sort':'Point'}],
                         'predicate':{'op':'=','lhs':['coord','X',0],'rhs':1}}}
        cert = engine.solve(spec)
        self.assertEqual(cert['status'],'NO_COVER_WITHIN_BUDGET')
        self.assertTrue(checker.verify(cert))

    def test_synthesis_on_empty_domain(self):
        import engine, checker
        spec = inverse_request()
        spec['domain'] = False
        cert = engine.solve(spec)
        self.assertEqual(cert['status'],'PROVED')
        self.assertEqual(cert['cover'],[])
        self.assertTrue(checker.verify(cert))

    def test_audit_rejects_infeasible_stored_branch(self):
        import copy, engine
        spec = inverse_request(3)
        cert = engine.solve(spec)
        cover = copy.deepcopy(cert['cover'])
        extra = copy.deepcopy(cover[0])
        extra['guard'] = {'cells':[]}
        cover.append(extra)
        self.assertEqual(engine.audit(spec,cover)['status'],'REJECTED_INVALID_CONSTRUCTION')

    def test_guarded_reciprocal(self):
        import engine, checker
        cert = engine.solve(inverse_request())
        self.assertEqual(cert['status'], 'PROVED')
        self.assertEqual(len(cert['cover']), 2)
        self.assertTrue(checker.verify(cert))

    def test_single_reciprocal_unbounded_obstruction(self):
        import engine, checker
        cert = engine.solve(inverse_request(1))
        self.assertEqual(cert['status'], 'OBSTRUCTED')
        self.assertEqual(cert['obstruction']['kind'], 'rational_pole')
        self.assertTrue(checker.verify(cert))

    def test_constant_guard_obstruction(self):
        import engine, checker
        cert = engine.solve(inverse_request(3,False))
        self.assertEqual(cert['status'], 'OBSTRUCTED')
        self.assertEqual(cert['obstruction']['scope'], 'all-finite-covers')
        self.assertTrue(checker.verify(cert))

    def test_guard_output_reference_rejected(self):
        from model import Problem, TaintError
        spec = inverse_request()
        spec['guard_vocabulary']['leak'] = {'op':'=','lhs':['coord','X',0],'rhs':0}
        with self.assertRaises(TaintError):
            Problem(spec)

if __name__ == '__main__':
    unittest.main()
