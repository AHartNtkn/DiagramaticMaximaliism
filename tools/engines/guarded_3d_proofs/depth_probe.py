"""One compact, finite-versus-finite incidence/lifting depth comparison."""
from fractions import Fraction
from model import Term, serialize_dag


def request(scale=1, depth=2, lifted=False):
    s = Fraction(scale)
    if s <= 0:
        raise ValueError('scale must be a positive rational')
    t = {'param':'t'}
    value = s.numerator if s.denominator == 1 else str(s)
    point = lambda x,y:{'sort':'Point','coordinates':[x,y]}
    return {'version':'Q107/1','base_dimension':2,'parameters':['t'],'domain':True,
            'premises':{'O':point(0,0),'E':point(1,0),'F':point(0,value),'P':point(t,0)},
            'metric':[value,0,1], 'guard_vocabulary':{},
            'policy':{'constructors':(['paraboloid','project_xz'] if lifted else [])+['join','parallel','meet'],
                      'max_depth':depth,'max_branches':1},
            'claim':{'binders':[{'name':'X','sort':'Point'}],
                     'predicate':{'op':'and','args':[
                         {'op':'=','lhs':['coord','X',0],'rhs':t},
                         {'op':'=','lhs':['coord','X',1],'rhs':['*',value,['square',t]]}]}}}


def planar_cover():
    seed = lambda name:Term('premise',(),name)
    o,e,f,p = [seed(name) for name in ('O','E','F','P')]
    vertical = Term('join',(o,f))
    horizontal = Term('join',(o,e))
    diagonal = Term('join',(e,f))
    first = Term('meet',(vertical,Term('parallel',(p,diagonal))))
    slope = Term('join',(e,first))
    squared = Term('meet',(vertical,Term('parallel',(p,slope))))
    output = Term('meet',(Term('parallel',(p,vertical)),Term('parallel',(squared,horizontal))))
    return [{'guard':{'cells':[[]]},'dag':serialize_dag({'X':output})}]
