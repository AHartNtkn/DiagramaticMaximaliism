"""End-to-end certificate, invariance, and independent-checker tests.

Run ``python -m unittest -v test_pipeline.py`` for individual test categories,
or ``python test_pipeline.py --json results/pipeline-tests.json`` for the full
machine-readable evidence log.  ``reproduce.py`` reuses these checks and avoids
synthesizing the baseline inputs twice.
"""

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
INVARIANT_FIELDS = ("normalized", "structural", "scenes", "quality", "comparisons")


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def _json_copy(value):
    # Serialized certificates do not preserve Python reference aliases.
    return json.loads(json.dumps(value))


def _histogram(values):
    counts = Counter(json.dumps(value, sort_keys=True, separators=(",", ":")) for value in values)
    return [{"value": json.loads(value), "count": counts[value]} for value in sorted(counts)]


def _permuted(values, rng):
    result = list(values)
    rng.shuffle(result)
    if len(result) > 1 and result == list(values):
        result = result[1:] + result[:1]
    return result


def relabel_and_permute(raw, seed):
    """Rename every structural identifier and permute declaration/table arrays.

    Task IDs, variable IDs, quantifier binder IDs, relation argument positions,
    operation argument positions, and task declaration order retain their
    meanings.  Constants and every bound/free sort reference are translated.
    """
    rng = random.Random(seed)
    counter = 0

    def fresh():
        nonlocal counter
        counter += 1
        return f"u{seed:03d}_{counter:04d}_{rng.randrange(1 << 32):08x}"

    sort_ids = {sort["id"]: fresh() for sort in raw["sorts"]}
    element_ids = {
        sort["id"]: {element: fresh() for element in sort["elements"]}
        for sort in raw["sorts"]
    }
    relation_ids = {relation["id"]: fresh() for relation in raw["relations"]}
    operation_ids = {operation["id"]: fresh() for operation in raw["operations"]}

    def expression(term):
        _require(len(term) == 1, "Task expression does not have one constructor.")
        constructor, payload = next(iter(term.items()))
        if constructor == "var":
            return deepcopy(term)
        if constructor == "const":
            return {"const": {"sort": sort_ids[payload["sort"]], "element": element_ids[payload["sort"]][payload["element"]]}}
        if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            symbols = operation_ids if constructor == "op" else relation_ids
            return {constructor: {"symbol": symbols[payload["symbol"]], "args": [expression(arg) for arg in payload["args"]]}}
        if constructor in ("eq", "leq", "and", "or"):
            return {constructor: [expression(arg) for arg in payload]}
        if constructor == "not":
            return {constructor: expression(payload)}
        if constructor in ("exists", "forall"):
            return {constructor: {"var": payload["var"], "sort": sort_ids[payload["sort"]], "body": expression(payload["body"])}}
        raise AssertionError(f"Unknown task expression constructor: {constructor}")

    renamed = deepcopy(raw)
    renamed["sorts"] = _permuted([
        {"id": sort_ids[sort["id"]], "elements": _permuted([element_ids[sort["id"]][element] for element in sort["elements"]], rng)}
        for sort in raw["sorts"]
    ], rng)
    renamed["relations"] = _permuted([
        {
            "id": relation_ids[relation["id"]],
            "sorts": [sort_ids[sort] for sort in relation["sorts"]],
            "tuples": _permuted([[element_ids[sort][element] for sort, element in zip(relation["sorts"], row)] for row in relation["tuples"]], rng),
        }
        for relation in raw["relations"]
    ], rng)
    renamed["operations"] = _permuted([
        {
            "id": operation_ids[operation["id"]],
            "inputs": [sort_ids[sort] for sort in operation["inputs"]],
            "output": sort_ids[operation["output"]],
            "table": _permuted([
                {"args": [element_ids[sort][element] for sort, element in zip(operation["inputs"], row["args"])], "value": element_ids[operation["output"]][row["value"]]}
                for row in operation["table"]
            ], rng),
        }
        for operation in raw["operations"]
    ], rng)
    renamed["tasks"] = [
        {
            "id": task["id"],
            "variables": [
                {"id": variable["id"], **({"sort": sort_ids[variable["sort"]]} if "sort" in variable else {"subsets": sort_ids[variable["subsets"]]})}
                for variable in task["variables"]
            ],
            "expression": expression(task["expression"]),
        }
        for task in raw["tasks"]
    ]
    return renamed


def _binder_signature(raw):
    result = []

    def visit(term):
        constructor, payload = next(iter(term.items()))
        if constructor == "var":
            result.append(("var", payload))
        elif constructor in ("exists", "forall"):
            result.append((constructor, payload["var"]))
            visit(payload["body"])
        elif constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            for argument in payload["args"]:
                visit(argument)
        elif constructor in ("eq", "leq", "and", "or"):
            for argument in payload:
                visit(argument)
        elif constructor == "not":
            visit(payload)

    for task in raw["tasks"]:
        result.append(("task", task["id"]))
        result.extend(("free", variable["id"]) for variable in task["variables"])
        visit(task["expression"])
    return result


REQUIRED = ('z6','z4','sierpinski','circle','path4','square4','diagonal4','k23','c5','loop5')


class ValidationContext:
    def __init__(self, raw_inputs=None, bundles=None):
        self.manifest=json.loads((ROOT/'test_inputs.json').read_text())
        self.expected={Path(e['input']).stem:e['tasks'] for e in self.manifest['fixtures']}
        self.names=list(self.expected)
        self.raw={} if raw_inputs is None else dict(raw_inputs)
        for e in self.manifest['fixtures']:
            name=Path(e['input']).stem
            self.raw.setdefault(name,json.loads((ROOT/e['input']).read_text()))
        self.bundles={} if bundles is None else dict(bundles)
        from evaluate import OBSERVATIONS
        self.observations=OBSERVATIONS

    def bundle(self,name):
        if name not in self.bundles:
            from synth import synthesize
            self.bundles[name]=synthesize(self.raw[name])
        return self.bundles[name]

    def check(self,name,bundle=None):
        from checker import check
        return check(self.raw[name],self.bundle(name) if bundle is None else bundle,self.observations)


def verify_controls(context):
    results=[]
    for name in context.names:
        raw,b=context.raw[name],context.bundle(name)
        checked=context.check(name)
        _require(checked['accepted'] is True,name+': rejected')
        qualifying=sorted({s['substrate'] for s in b['scenes'] if s['ledger']['qualifies']})
        if name in REQUIRED:
            _require(len(qualifying)>=2,name+': fewer than two law-absorbing families')
        for s in b['scenes']:
            if s['substrate'] in ('sign_rail','raw_table','raw_matrix'):
                _require(not s['ledger']['qualifies'] and not s['ledger']['absorbed'],
                         name+': baseline counted as law-absorbing')
        tests=[]
        for expectation in context.expected[name]:
            ti=next(i for i,t in enumerate(raw['tasks']) if t['id']==expectation['task'])
            expression=raw['tasks'][ti]['expression']
            outputs=[]
            for q in b['quality']:
                t=q['tasks'][ti]
                _require(t['cases']==expectation['cases'],name+': case count')
                if t['unsupported']:
                    continue
                values=t['answers']
                if 'op' in expression:
                    op=next(o for o in raw['operations'] if o['id']==expression['op']['symbol'])
                    si=b['maps']['sorts'].index(op['output'])
                    values=[None if v is None else b['maps']['elements'][si][v] for v in values]
                _require(_histogram(values)==expectation['answer_counts'],name+': task answer histogram')
                _require(t['total']==sum(t['costs']) and t['worst']==max(t['costs'],default=0),
                         name+': total/worst')
                outputs.append(q['scene'])
            _require(outputs,name+': task unsupported by every view')
            tests.append({'task':expectation['task'],'cases':expectation['cases'],
                          'supported_scenes':outputs,'answer_counts':expectation['answer_counts']})
        results.append({'input':name,'accepted':True,'scene_count':len(b['scenes']),
                        'qualifying_families':qualifying,'tasks':tests})
    return results


def verify_invariance(context):
    from synth import synthesize
    from checker import check
    results=[]
    for name in ('z6','circle','square4','loop5'):
        b=context.bundle(name)
        for seed in (13,37):
            raw=relabel_and_permute(context.raw[name],seed)
            renamed=synthesize(raw)
            _require(check(raw,renamed,context.observations)['accepted'],name+': renamed rejected')
            for field in INVARIANT_FIELDS:
                _require(renamed[field]==b[field],name+': renamed '+field+' differs')
            _require(renamed['tasks']==b['tasks'],name+': normalized tasks changed')
            _require(_binder_signature(raw)==_binder_signature(context.raw[name]),'task binders altered')
            results.append({'input':name,'seed':seed,'equal_fields':list(INVARIANT_FIELDS),
                            'normalized_tasks_equal':True,'accepted':True})
    return results


def verify_sensitivity(context):
    original=deepcopy(context.raw['circle'])
    original['relations'][0]['tuples'].remove(['aa12','ab06'])
    _require(original==context.raw['circle_flip'],'not a literal single incidence edit')
    old,new=context.bundle('circle'),context.bundle('circle_flip')
    a,b=old['structural']['incidences'][0],new['structural']['incidences'][0]
    _require(a['topology'] and not b['topology'],'topology flag')
    _require((len(a['concepts']),len(b['concepts']))==(7,10),'FCA edit counts')
    _require((len(a['covers']),len(b['covers']))==(8,15),'FCA edit covers')
    _require([s['ledger'] for s in old['scenes']] != [s['ledger'] for s in new['scenes']],
             'incidence edit did not update ledger')
    _require(old['quality']!=new['quality'],'incidence edit did not update quality')
    original=deepcopy(context.raw['loop5'])
    entry=next(t for t in original['operations'][0]['table'] if t['args']==['aa11','aa11'])
    entry['value']='aa11'
    _require(original==context.raw['latin_flip'],'not a literal single operation edit')
    loop,changed=context.bundle('loop5'),context.bundle('latin_flip')
    la,lb=loop['structural']['operation_laws'][0],changed['structural']['operation_laws'][0]
    _require(la['row_bijective'] and la['column_bijective'],'original loop not Latin')
    _require(not lb['row_bijective'] and not lb['column_bijective'],'edit not detected')
    loop_kinds={s['substrate'] for s in loop['scenes']}
    edited_kinds={s['substrate'] for s in changed['scenes']}
    _require({'latin_table','translation_matching'} <= loop_kinds,'loop views missing')
    _require(not {'latin_table','translation_matching'} & edited_kinds,'invalid Latin route retained')
    _require(loop['comparisons']!=changed['comparisons'],'edit Pareto certificate unchanged')
    graph_old,graph_new=context.bundle('square4'),context.bundle('diagonal4')
    ga,gb=graph_old['structural']['graphs'][0],graph_new['structural']['graphs'][0]
    _require(ga['obstruction'] is None and gb['obstruction']['type']=='tie','diagonal obstruction')
    _require('cut_panel' in {s['substrate'] for s in graph_old['scenes']},'square cuts missing')
    _require('symmetric_distance' in {s['substrate'] for s in graph_new['scenes']},'diagonal distance missing')
    return [
        {'pair':['circle','circle_flip'],'changed_coordinates':1,'concept_counts':[7,10],
         'cover_counts':[8,15],'ledgers_changed':True,'quality_changed':True,
         'pareto_changed':old['comparisons']!=new['comparisons']},
        {'pair':['loop5','latin_flip'],'changed_coordinates':1,'lost_routes':sorted(loop_kinds-edited_kinds),
         'ledgers_changed':True,'pareto_changed':True},
        {'pair':['square4','diagonal4'],'changed_undirected_edges':1,'changed_relation_coordinates':2,
         'cut_route_replaced':True,'obstruction':gb['obstruction']}]


def verify_isolation(context,names=None):
    results=[]
    with tempfile.TemporaryDirectory(prefix='q55r2-isolated-') as directory:
        d=Path(directory)
        shutil.copyfile(ROOT/'checker.py',d/'checker.py')
        (d/'observations.json').write_text(json.dumps(context.observations))
        for name in (context.names if names is None else names):
            (d/'input.json').write_text(json.dumps(context.raw[name]))
            (d/'bundle.json').write_text(json.dumps(context.bundle(name)))
            completed=subprocess.run([sys.executable,'-I',str(d/'checker.py'),
                str(d/'input.json'),str(d/'bundle.json'),str(d/'observations.json')],
                cwd=d,capture_output=True,text=True,timeout=180)
            _require(completed.returncode==0,name+': isolated checker: '+completed.stdout+completed.stderr)
            output=json.loads(completed.stdout)
            _require(output['accepted'],name+': isolated checker rejected')
            _require(not (d/'synth.py').exists() and not (d/'carriers.py').exists(),
                     'isolated directory has generator modules')
            results.append({'input':name,'accepted':True,'isolated_python':True,
                            'available_programs':['checker.py']})
    return results


def verify_tampering(context):
    from checker import check
    cases=[]
    def reject(name,label,mutate):
        b=_json_copy(context.bundle(name))
        mutate(b)
        try:
            check(context.raw[name],b,context.observations)
        except (ValueError,KeyError,TypeError,IndexError,AssertionError) as e:
            cases.append({'test':label,'rejected':True,'error':str(e)})
            return
        raise AssertionError('accepted tampering: '+label)
    def scene(b,kind):
        return next(s for s in b['scenes'] if s['substrate']==kind)
    def wrong_cell(b):
        c=scene(b,'symmetric_table')['geometry']['cells'][0]
        c['value']=(c['value']+1)%6
    reject('z6','operation-cell-fidelity',wrong_cell)
    reject('z6','universal-proof-rule',lambda b:scene(b,'symmetric_table')['ledger']['absorbed'][0].__setitem__('proof_rule','trust_input'))
    reject('z6','omitted-exclusion',lambda b:scene(b,'symmetric_table')['ledger']['illegal_states']['excluded'].clear())
    reject('z6','sign-rail-qualification',lambda b:scene(b,'sign_rail')['ledger'].__setitem__('qualifies',True))
    reject('z6','omitted-input-obligation',lambda b:scene(b,'symmetric_table')['ledger']['input_obligations'].pop())
    def forged_input_absorption(b):
        obligation=next(x for x in scene(b,'symmetric_table')['ledger']['input_obligations']
                        if x['enforcement']=='external')
        obligation['enforcement']='absorbed'
        obligation['proof_rules']=['unordered_arguments']
    reject('z6','forged-input-absorption',forged_input_absorption)
    reject('square4','omitted-sign-rail-obligations',lambda b:scene(b,'sign_rail')['ledger']['input_obligations'].clear())
    reject('circle','native-order-cycle',lambda b:scene(b,'order_hasse')['code']['edges'].append(list(reversed(scene(b,'order_hasse')['code']['edges'][0]))))
    reject('circle','duplicate-region-masks',lambda b:scene(b,'order_regions')['code']['masks'].__setitem__(1,scene(b,'order_regions')['code']['masks'][0]))
    reject('circle','wrong-region-members',lambda b:scene(b,'order_regions')['geometry']['regions'][0]['members'].clear())
    reject('loop5','missing-composition-edge',lambda b:scene(b,'translation_matching')['geometry']['edges'].pop())
    reject('loop5','invalid-Lehmer-digit',lambda b:scene(b,'latin_table')['code']['lehmer'][0].__setitem__(0,5))
    reject('square4','cut-bit-fidelity',lambda b:scene(b,'cut_panel')['geometry']['cells'][0].__setitem__('value',1-scene(b,'cut_panel')['geometry']['cells'][0]['value']))
    reject('k23','false-cut-obstruction',lambda b:b['structural']['graphs'][0].__setitem__('obstruction',None))
    reject('loop5','false-associativity',lambda b:b['structural']['operation_laws'][0].__setitem__('associative',True))
    reject('circle','decorative-pane',lambda b:scene(b,'order_hasse')['geometry']['panes'].append({'key':['bonus'],'nodes':[],'cells':[]}))
    reject('circle','decorative-region',lambda b:scene(b,'order_hasse')['geometry']['regions'].append({'key':['bonus'],'tiles':[[1,1,2,2]],'members':[]}))
    metrics=['marks','proper_crossings','node_edge_hits','coincidences','enclosure_pairs',
             'convex_regions','grid_alignment_pairs','reflection_matches','translation_matches',
             'crossing_free_reach_pairs','forced_crossings']
    for metric in metrics:
        reject('circle','metric-'+metric,lambda b,m=metric:b['quality'][0].__setitem__(m,b['quality'][0][m]+1))
    reject('circle','metric-compactness',lambda b:b['quality'][0].__setitem__('compactness_sum',[1,3]))
    reject('circle','task-worst',lambda b:b['quality'][0]['tasks'][0].__setitem__('worst',999))
    reject('circle','pareto-frontier',lambda b:b['comparisons'][0]['joint'].__setitem__('frontier',[]))
    return cases


def run_validation(raw_inputs=None,bundles=None):
    c=ValidationContext(raw_inputs,bundles)
    result={'controls':verify_controls(c),'invariance':verify_invariance(c),
            'sensitivity':verify_sensitivity(c),'isolation':verify_isolation(c),
            'tampering':verify_tampering(c)}
    result['counts']={k:len(v) for k,v in result.items()}
    result['status']='passed'
    return result


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context=ValidationContext()

    def test_controls(self):
        verify_controls(self.context)

    def test_invariance(self):
        verify_invariance(self.context)

    def test_single_edits(self):
        verify_sensitivity(self.context)

    def test_isolated_checker(self):
        verify_isolation(self.context,('z6','circle','k23','loop5'))

    def test_tampering(self):
        verify_tampering(self.context)


if __name__=='__main__':
    if '--json' in sys.argv:
        parser=argparse.ArgumentParser()
        parser.add_argument('--json',type=Path,required=True)
        args=parser.parse_args()
        evidence=run_validation()
        args.json.parent.mkdir(parents=True,exist_ok=True)
        args.json.write_text(json.dumps(evidence,indent=2)+'\n')
        print(json.dumps(evidence['counts']))
    else:
        unittest.main()
