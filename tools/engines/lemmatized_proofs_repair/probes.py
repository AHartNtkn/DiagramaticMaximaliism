"""Complete contrasting probe suite. Presentation names are not solver inputs."""
from copy import deepcopy
from proof_probes import incidence_family, one_parameter_incidence_family, metric_section_family, primitive_requests
from repair_probes import PROBES as REPAIR
from topology_chart_probes import PROBES as TOPOLOGY_CHART
from extra_probes import PROBES as EXTRA


def all_probes():
    out = {
        '01_claim_only_spatial_incidence': (incidence_family(), 'PROVED'),
        '01b_pinned_incidence_family_extended': (one_parameter_incidence_family(), 'PROVED'),
        '02_claim_only_quadric_metric_section': (metric_section_family(), 'PROVED'),
    }
    for i, request in enumerate(primitive_requests()):
        out['primitive_%02d_%s' % (i+1, request['claim']['operation'])] = (request, 'PROVED')
    for name, request in REPAIR.items():
        out[name] = (deepcopy(request), 'INCONCLUSIVE' if name == 'degree_five_control' else 'CERTIFIED')
    for name, request in TOPOLOGY_CHART.items():
        out[name] = (deepcopy(request), 'INCONCLUSIVE' if name.endswith('inconclusive_control') else 'CERTIFIED')
    for name, request in EXTRA.items():
        out[name] = (deepcopy(request), 'INCONCLUSIVE')
    return out
