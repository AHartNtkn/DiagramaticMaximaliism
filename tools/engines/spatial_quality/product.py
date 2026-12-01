"""A nonconstant mathematical task with independent optional layout geometry.

Specification::

    {"mode": "product", "name": "...", "base": LINEAR_SPEC,
     "layout": CONTINUOUS_SPEC_WITH_CONSTANT_TRUE_QUERY,
     "protocol": "gesture-id", "initial_parameter": "1/2",
     "final_parameter": "1/4"}

The mathematical instance is only the base open-box vector x. The legal display
family is the Cartesian product of the base family and the full layout interval.
The layout parameter t is a legal layout choice, never another mathematical
input. All base and layout selectors have separate namespaces; no primitive or
site combines them. The query is the nonconstant base query Q(x). Auxiliary raw
or geometric observations depend only on t. The specified gesture fixes x and
linearly interpolates the two declared rational layout parameters inside the
selected closed protocol interval.

Fixing any t in the product turns every auxiliary test into a known constant.
Pruning those tests from any correct reading tree yields a correct base tree of
no greater cost. Conversely a base tree ignores the layout. Both optimal costs
therefore equal the base costs. If a certificate is satisfied at (x,t), delete
all auxiliary literals: every x' satisfying its remaining base literals can be
paired with that same t and must have the original answer. Hence no auxiliary
literal belongs to an inclusion-minimal task certificate. A true nonuniversal
auxiliary cue is incidental and is classified by its same-instance alternative
layout. A differing-instance counterexample may also exist; layout elimination
has precedence in the reported artifact subtype.

Nested layout reports analyze t as their standalone mathematical parameter.
Their standalone classification is not the product classification. The complete
initial_cues/final_cues records below apply the product interpretation explicitly.
The inherited base report gives the family-wide base cue classes, while these
two lists evaluate every auxiliary cue at the requested initial/final layout.
"""

import copy

import sympy as sp

from geometry import compile_scene, evaluate_compiled, exact_sign, rational
from linear_scene import analyze_linear_scene
from motion import analyze_motion
from specification import digest


T = sp.Symbol('t')


def _validate_spec(spec):
    allowed = {'mode', 'name', 'description', 'base', 'layout', 'protocol',
               'initial_parameter', 'final_parameter'}
    required = {'mode', 'base', 'layout', 'protocol', 'initial_parameter', 'final_parameter'}
    if not isinstance(spec, dict) or set(spec)-allowed or not required <= set(spec):
        raise ValueError('malformed product specification')
    if spec['mode'] != 'product':
        raise ValueError('product mode is required')
    if not isinstance(spec['base'], dict) or spec['base'].get('mode') != 'linear':
        raise ValueError('the product base must use the affine open-box fragment')
    if not isinstance(spec['layout'], dict) or spec['layout'].get('mode') != 'continuous':
        raise ValueError('the product layout must use the polynomial continuous fragment')
    if spec['layout'].get('query_formula', True) is not True:
        raise ValueError('the auxiliary layout query must be the literal constant true; the product query is the base query')
    if not isinstance(spec['protocol'], str) or not spec['protocol']:
        raise ValueError('protocol must be a nonempty gesture identifier')
    return rational(spec['initial_parameter']), rational(spec['final_parameter'])


def _encoded(value):
    return {'kind': 'rational', 'value': str(value)}


def analyze_product(spec):
    """Analyze an independent layout product without collapsing its metrics."""
    initial, final = _validate_spec(spec)
    base = analyze_linear_scene(spec['base'])
    rank = base['geometry']['query_rank']
    if rank <= 0:
        raise ValueError('the product requires a nonconstant mathematical base query')
    layout = analyze_motion(spec['layout'])
    certificate = layout['continuous']
    selected = [gesture for gesture in certificate['gestures'] if gesture['id'] == spec['protocol']]
    if len(selected) != 1:
        raise ValueError('selected protocol is absent or ambiguous')
    protocol = selected[0]
    low, high = map(rational, protocol['interval'])
    if not low <= initial <= high or not low <= final <= high:
        raise ValueError('initial and final parameters must lie in the selected protocol interval')
    family = spec['layout']['family']
    compiled = compile_scene(family.get('scene', {}), family.get('primitives', []), T)

    def truth_at(parameter):
        return evaluate_compiled(compiled, lambda value: exact_sign(value.subs(T, parameter)))

    initial_truth, final_truth = truth_at(initial), truth_at(final)
    primitive_ids = [primitive['id'] for primitive in family.get('primitives', [])]
    salient = set(spec['layout'].get('salient', ['geom:' + name for name in primitive_ids]))

    def cues(parameter, truths):
        result = []
        for name in primitive_ids:
            universal = certificate['universal'][name]
            active = truths[name]
            incidental = active and not universal
            alternative = None
            if incidental:
                alternative = {
                    'base_input': 'unchanged', 'from_parameter': _encoded(parameter),
                    'layout_parameter': copy.deepcopy(certificate['counterexamples'][name]),
                }
            result.append({
                'primitive': 'layout:geom:' + name, 'truth': active,
                'salient': 'geom:' + name in salient,
                'universal': universal,
                'class': 'universal' if universal else 'incidental' if active else 'not_satisfied',
                'task_witnessing': False,
                'artifact_axis': 'layout' if incidental else None,
                'same_instance_alternative': alternative,
            })
        return result

    initial_cues, final_cues = cues(initial, initial_truth), cues(final, final_truth)
    reachable_ids = set(protocol['reachable_cells'])
    reachable = [cell for cell in certificate['cells'] if cell['id'] in reachable_ids]
    exposure = []
    for cue in initial_cues:
        if cue['class'] != 'incidental' or not cue['salient']:
            continue
        name = cue['primitive'].removeprefix('layout:geom:')
        false_cell = next((cell for cell in reachable if not cell['truth'][name]), None)
        exposure.append({
            'primitive': cue['primitive'], 'initial_parameter': _encoded(initial),
            'reachable_false_parameter': None if false_cell is None else copy.deepcopy(false_cell['sample']),
            'exposed': false_cell is not None, 'base_input': 'unchanged',
        })
    initial_burden = sum(cue['class'] == 'incidental' and cue['salient'] for cue in initial_cues)
    final_burden = sum(cue['class'] == 'incidental' and cue['salient'] for cue in final_cues)
    exposed = sum(witness['exposed'] for witness in exposure)
    return {
        'schema': 'q58-report/1', 'mode': 'product', 'name': spec.get('name', ''),
        'spec_sha256': digest(spec), 'base': base, 'layout': layout,
        'product_certificate': {
            'mathematical_domain': 'base_open_box', 'layout_domain': certificate['interval'],
            'independence': 'cartesian_product', 'query_depends_on': 'base_only',
            'primitive_scopes': ['base', 'layout'], 'base_query_rank': rank,
            'auxiliary_literals_in_minimal_task_certificates': False,
        },
        'trajectory': {
            'kind': 'affine_layout_path', 'control_interval': ['0', '1'],
            'parameter_coefficients': [str(initial), str(final-initial)],
            'base_input_fixed': True, 'protocol': spec['protocol'],
            'protocol_interval': [str(low), str(high)],
            'initial_parameter': str(initial), 'final_parameter': str(final),
        },
        'initial_cues': initial_cues, 'final_cues': final_cues,
        'exposure_witnesses': exposure,
        'metrics': {
            'sequential_cost': base['metrics']['sequential_cost'],
            'parallel_cost': base['metrics']['parallel_cost'],
            'initial_burden': initial_burden, 'final_burden': final_burden,
            'unrefuted_initial_burden': initial_burden-exposed,
            'exposed_initial_cues': exposed, 'gesture_dof': protocol['degrees_of_freedom'],
        },
    }
