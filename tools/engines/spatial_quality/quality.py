"""Pareto comparison with no weighting or scalarization."""


def pareto_front(vectors):
    def value(x):
        return (1, 0) if x is None else (0, x)

    def dominates(a, b):
        if len(a) != len(b):
            raise ValueError('quality vectors must use the same coordinates')
        return all(value(x) <= value(y) for x, y in zip(a, b)) and any(value(x) < value(y) for x, y in zip(a, b))

    return [name for name, vector in vectors.items()
            if not any(dominates(other, vector) for other_name, other in vectors.items() if other_name != name)]


def quality_vector(report):
    if report['mode'] == 'product':
        metrics = report['metrics']
        return [metrics['sequential_cost'], metrics['parallel_cost'], metrics['final_burden'],
                metrics['unrefuted_initial_burden']]
    if report['mode'] not in {'finite', 'linear'}:
        raise ValueError('compare motion protocols separately; do not conflate their reachable sets')
    metrics = report['metrics']
    if report['mode'] == 'finite':
        exposures = report['gestures']['exposure']
        unrefuted = max((e['artifacts'] - e['exposed'] for e in exposures), default=0)
    else:
        gesture = report['gesture_report']
        unrefuted = gesture['unwarranted_specialization_count'] - gesture['exposed_unwarranted_count']
    return [metrics['sequential_cost'], metrics['parallel_cost'], metrics['max_unwarranted_burden'], unrefuted]
