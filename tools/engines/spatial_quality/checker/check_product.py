"""Independent checker for nonconstant-task/independent-layout products.

This module imports neither product.py nor a producer/optimizer. It recursively
checks the base and layout certificates, evaluates requested rational layouts
with the geometric kernel, and verifies domain-wide and reachable false-cue
witnesses using the independent algebraic-number implementation in check_motion.
The Cartesian-product and separate-selector semantics are the product input
language, rather than empirical assumptions inferred from a finite sample.
"""

import copy

import sympy as sp

from check_motion import _Real, _compare
from geometry import compile_scene, evaluate_compiled, exact_sign, rational
from specification import canonical, digest


T = sp.Symbol('t')


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _encoded(value):
    return {'kind': 'rational', 'value': str(value)}


def check_product(spec, report):
    """Verify both subproofs, all product cue witnesses, and every metric."""
    from check import check

    allowed = {'mode', 'name', 'description', 'base', 'layout', 'protocol',
               'initial_parameter', 'final_parameter'}
    required = {'mode', 'base', 'layout', 'protocol', 'initial_parameter', 'final_parameter'}
    _require(isinstance(spec, dict) and not set(spec)-allowed and required <= set(spec),
             'malformed product specification')
    _require(spec['mode'] == 'product' and isinstance(spec['base'], dict)
             and spec['base'].get('mode') == 'linear' and isinstance(spec['layout'], dict)
             and spec['layout'].get('mode') == 'continuous', 'unsupported product fragment')
    _require(spec['layout'].get('query_formula', True) is True,
             'the auxiliary query must be the literal constant true')
    _require(isinstance(spec['protocol'], str) and spec['protocol'], 'invalid product protocol')
    fields = {'schema', 'mode', 'name', 'spec_sha256', 'base', 'layout', 'product_certificate',
              'trajectory', 'initial_cues', 'final_cues', 'exposure_witnesses', 'metrics'}
    _require(isinstance(report, dict) and set(report) == fields, 'malformed product report')
    _require(report['schema'] == 'q58-report/1' and report['mode'] == 'product'
             and report['name'] == spec.get('name', '') and report['spec_sha256'] == digest(spec),
             'product report identity mismatch')
    verified_base = check(spec['base'], report['base'])
    verified_layout = check(spec['layout'], report['layout'])
    rank = report['base']['geometry']['query_rank']
    _require(type(rank) is int and rank > 0, 'product mathematical query must be nonconstant')
    initial, final = rational(spec['initial_parameter']), rational(spec['final_parameter'])
    certificate = report['layout']['continuous']
    protocols = [gesture for gesture in certificate['gestures'] if gesture['id'] == spec['protocol']]
    _require(len(protocols) == 1, 'selected protocol is absent or ambiguous')
    protocol = protocols[0]
    low, high = map(rational, protocol['interval'])
    _require(low <= initial <= high and low <= final <= high,
             'selected endpoints leave the declared protocol')
    domain_low, domain_high = map(rational, certificate['interval'])
    family = spec['layout']['family']
    compiled = compile_scene(family.get('scene', {}), family.get('primitives', []), T)
    primitive_ids = [primitive['id'] for primitive in family.get('primitives', [])]
    salient = set(spec['layout'].get('salient', ['geom:' + name for name in primitive_ids]))

    def rational_truth(parameter):
        return evaluate_compiled(compiled, lambda value: exact_sign(value.subs(T, parameter)))

    def encoded_truth(encoded):
        point = _Real.parse(encoded)
        return evaluate_compiled(compiled, lambda value: point.sign(sp.Poly(value, T, domain=sp.QQ)))

    def in_interval(encoded, left, right):
        point = _Real.parse(encoded)
        return (_compare(_Real.number(left), point) <= 0
                and _compare(point, _Real.number(right)) <= 0)

    def expected_cues(parameter):
        truths = rational_truth(parameter)
        result = []
        for name in primitive_ids:
            universal, active = certificate['universal'][name], truths[name]
            incidental = active and not universal
            alternative = None
            if incidental:
                counter = certificate['counterexamples'][name]
                _require(in_interval(counter, domain_low, domain_high),
                         'same-instance alternative is not a legal layout')
                _require(not encoded_truth(counter)[name],
                         'same-instance alternative does not falsify its cue')
                alternative = {'base_input': 'unchanged', 'from_parameter': _encoded(parameter),
                               'layout_parameter': copy.deepcopy(counter)}
            result.append({
                'primitive': 'layout:geom:' + name, 'truth': active,
                'salient': 'geom:' + name in salient, 'universal': universal,
                'class': 'universal' if universal else 'incidental' if active else 'not_satisfied',
                'task_witnessing': False, 'artifact_axis': 'layout' if incidental else None,
                'same_instance_alternative': alternative,
            })
        return result

    initial_cues, final_cues = expected_cues(initial), expected_cues(final)
    _require(canonical(report['initial_cues']) == canonical(initial_cues),
             'incorrect initial cue class or same-instance alternative')
    _require(canonical(report['final_cues']) == canonical(final_cues),
             'incorrect final cue class or same-instance alternative')
    reachable = [cell for cell in certificate['cells'] if in_interval(cell['sample'], low, high)]
    exposure = []
    for cue in initial_cues:
        if cue['class'] != 'incidental' or not cue['salient']:
            continue
        name = cue['primitive'].removeprefix('layout:geom:')
        false_cell = next((cell for cell in reachable if not cell['truth'][name]), None)
        counter = None if false_cell is None else copy.deepcopy(false_cell['sample'])
        if counter is not None:
            _require(in_interval(counter, low, high) and not encoded_truth(counter)[name],
                     'reachable exposure witness is outside the protocol or does not falsify its cue')
        exposure.append({
            'primitive': cue['primitive'], 'initial_parameter': _encoded(initial),
            'reachable_false_parameter': counter, 'exposed': counter is not None,
            'base_input': 'unchanged',
        })
    _require(canonical(report['exposure_witnesses']) == canonical(exposure),
             'false product exposure or missing reachable counterexample')
    product_certificate = {
        'mathematical_domain': 'base_open_box', 'layout_domain': certificate['interval'],
        'independence': 'cartesian_product', 'query_depends_on': 'base_only',
        'primitive_scopes': ['base', 'layout'], 'base_query_rank': rank,
        'auxiliary_literals_in_minimal_task_certificates': False,
    }
    _require(canonical(report['product_certificate']) == canonical(product_certificate),
             'incorrect independent-product certificate')
    trajectory = {
        'kind': 'affine_layout_path', 'control_interval': ['0', '1'],
        'parameter_coefficients': [str(initial), str(final-initial)],
        'base_input_fixed': True, 'protocol': spec['protocol'],
        'protocol_interval': [str(low), str(high)],
        'initial_parameter': str(initial), 'final_parameter': str(final),
    }
    _require(canonical(report['trajectory']) == canonical(trajectory),
             'trajectory changes the mathematical input or leaves the protocol')
    initial_burden = sum(cue['class'] == 'incidental' and cue['salient'] for cue in initial_cues)
    final_burden = sum(cue['class'] == 'incidental' and cue['salient'] for cue in final_cues)
    exposed = sum(witness['exposed'] for witness in exposure)
    expected_metrics = {
        'sequential_cost': report['base']['metrics']['sequential_cost'],
        'parallel_cost': report['base']['metrics']['parallel_cost'],
        'initial_burden': initial_burden, 'final_burden': final_burden,
        'unrefuted_initial_burden': initial_burden-exposed,
        'exposed_initial_cues': exposed, 'gesture_dof': protocol['degrees_of_freedom'],
    }
    _require(canonical(report['metrics']) == canonical(expected_metrics),
             'product metrics disagree with checked costs or cue witnesses')
    return {'product_subreports': 2, 'auxiliary_cues': len(primitive_ids),
            'product_exposure_witnesses': len(exposure), 'product_main_query_rank': rank,
            'base_verification': verified_base, 'layout_verification': verified_layout}
