"""Input validation, typed DAG semantics, and mathematical proof obligations.

Search is deliberately absent.  The producer and checker use this public
signature and the exact.py arithmetic kernel, but have separate enumeration
and certificate-acceptance code.
"""
from dataclasses import dataclass
from itertools import combinations
import json

import exact
from geometry import (AND, NOT, OR, RF, Context, Geometric, SIGNATURES, SORT_COORDS, atom,
                      compile_formula, exact_data, formula_dump, formula_variables,
                      identifier, implies, keys, pkey, rational, require, variables)


class Exhausted(Exception):
    pass


class TaintError(ValueError):
    pass


class InvalidConstruction(ValueError):
    pass


class Budget:
    def __init__(self, limit=None):
        require(limit is None or type(limit) is int and limit >= 0, 'budget must be nonnegative')
        self.limit, self.used = limit, 0

    def tick(self):
        if self.limit is not None and self.used >= self.limit:
            raise Exhausted('declared search budget exhausted')
        self.used += 1


def read_json(text):
    def forbidden(value):
        raise ValueError('floating-point and nonfinite JSON numbers are forbidden')
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'duplicate JSON field: ' + key)
            result[key] = value
        return result
    return json.loads(text, parse_float=forbidden, parse_constant=forbidden, object_pairs_hook=unique)


class Oracle:
    def __init__(self, record=False):
        self.record = record
        self.queries, self.cache = [], {}

    def valid(self, formula):
        order, polynomials, compiled = compile_formula(formula)
        return self._query(order, polynomials, compiled, [])

    def quantified(self, formula, order, kinds):
        order, polynomials, compiled = compile_formula(formula, order)
        return self._query(order, polynomials, compiled, kinds)

    def _query(self, order, polynomials, compiled, kinds):
        key = json.dumps([order, polynomials, compiled, kinds], sort_keys=True, separators=(',', ':'))
        if key in self.cache:
            return self.cache[key]
        result = exact.quantified(polynomials, compiled, len(order), kinds) if kinds else exact.decide(polynomials, compiled, len(order))
        prefix = len(order) - len(kinds)
        bad = result['counterexample_sample']
        good = result['satisfying_sample']
        summary = {'valid': result['universal'], 'satisfiable': result['existential'],
                   'counterexample': None if bad is None else {'variables': order[:prefix], 'values': bad},
                   'witness': None if good is None else {'variables': order[:prefix], 'values': good}}
        if self.record:
            summary['query'] = len(self.queries)
            self.queries.append({'variables': order, 'polynomials': polynomials, 'formula': compiled,
                                 'quantifiers': kinds, 'cad': result})
        self.cache[key] = summary
        return summary


@dataclass(frozen=True)
class Term:
    op: str
    args: tuple = ()
    option: object = None

    @property
    def depth(self):
        return 0 if self.op == 'premise' else 1 + max(a.depth for a in self.args)


class Problem:
    def __init__(self, spec):
        exact_data(spec)
        keys(spec, ('version', 'parameters', 'domain', 'premises', 'policy', 'claim'),
             ('metric', 'axioms', 'active_axioms', 'label', 'base_dimension', 'guard_vocabulary', 'ambient_constants'))
        require(spec['version'] == 'Q107/1', 'unknown input version')
        self.base_dimension = spec.get('base_dimension', 2)
        require(type(self.base_dimension) is int and self.base_dimension in (2, 3), 'base_dimension must be 2 or 3')
        require(isinstance(spec.get('ambient_constants', {}), dict), 'ambient_constants must be a map')
        require(isinstance(spec['premises'], dict), 'premises must be a name-to-record map')
        require(isinstance(spec['parameters'], list), 'parameters must be a list')
        # JSON mappings have no semantic declaration order. Premise coordinate
        # expressions use parameters, never other geometric premise records.
        observations = {'coord','coord3','entry','quadrance','quadrance3','orient','dot',
                        'line_value','conic_value','circle_value','plane_value','line3_residual'}
        def parameter_expressions(value):
            if isinstance(value, list):
                require(not value or not isinstance(value[0],str) or value[0] not in observations,
                        'premise coordinates may use parameters but not geometric record references')
                for item in value:
                    parameter_expressions(item)
            elif isinstance(value,dict):
                for item in value.values():
                    parameter_expressions(item)
        parameter_expressions(spec['premises'])
        parameter_expressions(spec.get('ambient_constants',{}))
        self.spec = spec
        self.context = Context(spec)
        self.parameters = self.context.parameters
        policy = spec['policy']
        keys(policy, ('constructors', 'max_depth'), ('affine_weights', 'barycentric_weights', 'branches', 'max_branches'))
        require(isinstance(policy['constructors'], list) and len(set(policy['constructors'])) == len(policy['constructors']),
                'constructors must be a duplicate-free finite list')
        require(all(x in SIGNATURES or x == 'barycenter' for x in policy['constructors']), 'unknown native constructor')
        require(type(policy['max_depth']) is int and policy['max_depth'] >= 0, 'depth must be nonnegative')
        self.max_depth = policy['max_depth']
        self.max_branches = policy.get('max_branches', 1)
        require(type(self.max_branches) is int and self.max_branches >= 1, 'max_branches must be positive')
        self.constructors = tuple(policy['constructors'])
        self.weights = tuple(str(rational(x)) for x in policy.get('affine_weights', []))
        require(len(set(self.weights)) == len(self.weights), 'duplicate affine weights')
        self.barycentric = tuple(tuple(str(rational(x)) for x in row) for row in policy.get('barycentric_weights', []))
        require(all(len(row) >= 2 and sum(map(rational, row)) == 1 for row in self.barycentric), 'invalid affine coefficient tuple')
        require(len(set(self.barycentric)) == len(self.barycentric), 'duplicate barycentric tuples')
        if 'affine' in self.constructors:
            require(bool(self.weights), 'affine constructor requires its finite weights')
        if 'barycenter' in self.constructors:
            require(bool(self.barycentric), 'barycenter constructor requires its finite tuples')
        self.branches = tuple(policy.get('branches', ['+', '-']))
        require(len(set(self.branches)) == len(self.branches) and all(x in ('+', '-') for x in self.branches), 'invalid branch palette')
        self.axioms_raw = spec.get('axioms', {})
        require(isinstance(self.axioms_raw, dict), 'axioms must be a name-to-formula map')
        self.axiom_names = tuple(sorted(self.axioms_raw))
        for name in self.axiom_names:
            identifier(name)
        self.active = tuple(spec.get('active_axioms', self.axiom_names))
        require(len(set(self.active)) == len(self.active) and set(self.active) <= set(self.axiom_names), 'invalid active axiom names')
        self.domain = self.context.predicate(spec['domain'])
        self.axioms = {k: self.context.predicate(v) for k, v in self.axioms_raw.items()}
        claim = spec['claim']
        keys(claim, ('binders', 'predicate'))
        require(isinstance(claim['binders'], list), 'claim binders must be a list')
        self.binders = []
        bound = set(self.parameters) | set(self.context.premises)
        for binder in claim['binders']:
            keys(binder, ('name', 'sort'))
            name = identifier(binder['name'])
            require(name not in bound, 'duplicate/bound name collision')
            require(binder['sort'] in SORT_COORDS, 'unknown output sort')
            bound.add(name)
            self.binders.append((name, binder['sort']))
        self.raw_predicate = claim['predicate']
        self.guard_raw = spec.get('guard_vocabulary', {})
        require(isinstance(self.guard_raw, dict), 'guard_vocabulary must be a map')
        self.guards = {}
        for name, raw in sorted(self.guard_raw.items()):
            identifier(name)
            def polynomial_guard(value):
                if isinstance(value, list):
                    require(not value or value[0] != '/', 'guard observations must be division-free')
                    for item in value: polynomial_guard(item)
                elif isinstance(value, dict):
                    for item in value.values(): polynomial_guard(item)
            try:
                polynomial_guard(raw)
            except ValueError as exc:
                raise TaintError(str(exc)) from exc
            try:
                self.guards[name] = self.context.predicate(raw)
            except (ValueError, TypeError, KeyError) as exc:
                raise TaintError('guard must use only declared premise observations: ' + name + ': ' + str(exc)) from exc
        for name in spec.get('ambient_constants', {}):
            require(not any(variables(v.p) | variables(v.q) for v in self.context.premises[name].data), 'ambient frame seeds must be rational constants')
        if self.base_dimension == 2:
            require(all(v['sort'] not in ('Point3', 'Line3', 'Plane') for v in spec['premises'].values()), '3D seeds for a 2D input must be declared ambient_constants')
        # Validate the complete native-observation syntax before any search.
        test, unused = self.symbolic_outputs()
        test.predicate(self.raw_predicate)

    def base(self, subset=None):
        subset = self.active if subset is None else tuple(subset)
        require(set(subset) <= set(self.axiom_names), 'undeclared axiom subset')
        return AND(self.domain, *(self.axioms[x] for x in subset))

    def premise_guard(self):
        return AND(*(o['formula'] for o in self.context.obligations[:self.context.premise_obligations]))

    def wellformed_base(self, subset=None):
        return AND(self.base(subset), self.premise_guard())

    def variants(self):
        out = []
        for op in self.constructors:
            if op == 'affine':
                out.extend((op, SIGNATURES[op][0], 'Point', w) for w in self.weights)
            elif op == 'barycenter':
                out.extend((op, ('Point',) * len(w), 'Point', w) for w in self.barycentric)
            elif op in ('line_circle', 'circle_circle', 'line_conic'):
                out.extend((op, SIGNATURES[op][0], 'Point', s) for s in self.branches)
            else:
                sorts, result = SIGNATURES[op]
                out.append((op, sorts, result, None))
        return tuple(out)

    def symbolic_outputs(self):
        ctx, names = Context(self.spec), []
        for index, (name, sort) in enumerate(self.binders):
            count = SORT_COORDS[sort]
            coords = ['@output' + str(index) + '_' + str(i) for i in range(count)]
            names.extend(coords)
            data = tuple(RF.variable(v) for v in coords)
            ctx.bindings[name] = Geometric(sort, data)
            ctx.current_node = 'output:' + name
            if sort == 'Line':
                ctx.need(atom(data[0] ** 2 + data[1] ** 2, '!='), 'output-line-nonzero')
            elif sort == 'Line3':
                ctx.need(atom(sum((x ** 2 for x in data[3:]), RF(0)), '!='), 'output-line3-nonzero')
            elif sort == 'Plane':
                ctx.need(atom(sum((x ** 2 for x in data[:3]), RF(0)), '!='), 'output-plane-nonzero')
            elif sort == 'Conic':
                ctx.need(OR(*(atom(x, '!=') for x in data)), 'output-conic-nonzero')
        return ctx, names


def subsets(names):
    return [tuple(row) for size in range(len(names) + 1) for row in combinations(names, size)]


def minimal_sets(rows):
    rows = [tuple(row) for row in rows]
    return [list(row) for row in rows if not any(set(other) < set(row) for other in rows)]


def serialize_dag(outputs):
    nodes, indices = [], {}

    def visit(term):
        if term in indices:
            return indices[term]
        args = [visit(a) for a in term.args]
        name = 'n' + str(len(nodes))
        node = {'id': name, 'premise': term.option} if term.op == 'premise' else {'id': name, 'op': term.op, 'args': args}
        if term.op != 'premise' and term.option is not None:
            node['option'] = list(term.option) if isinstance(term.option, tuple) else term.option
        nodes.append(node)
        indices[term] = name
        return name
    roots = {name: visit(term) for name, term in outputs.items()}
    return {'nodes': nodes, 'outputs': roots}


def read_dag(problem, dag):
    """Check DAG topology and the fixed premise-only signature, with no search."""
    try:
        exact_data(dag)
        keys(dag, ('nodes', 'outputs'))
        require(isinstance(dag['nodes'], list) and isinstance(dag['outputs'], dict), 'DAG node/output schema')
        terms, sorts, depths = {}, {}, {}
        declared_ids = {node['id'] for node in dag['nodes'] if isinstance(node, dict) and isinstance(node.get('id'), str)}
        variants = {(op, inputs, out, option) for op, inputs, out, option in problem.variants()}
        for node in dag['nodes']:
            require(isinstance(node, dict), 'DAG node must be a record')
            if 'premise' in node:
                if set(node) - {'id', 'premise'}:
                    raise TaintError('premise node adds an undeclared data channel')
                keys(node, ('id', 'premise'))
                if node['premise'] not in problem.context.premises:
                    raise TaintError('node accesses an undeclared premise/answer channel')
                term = Term('premise', (), node['premise'])
                sort, depth = problem.context.premises[node['premise']].sort, 0
            else:
                if set(node) - {'id', 'op', 'args', 'option'}:
                    raise TaintError('constructor node adds an undeclared data channel')
                keys(node, ('id', 'op', 'args'), ('option',))
                require(isinstance(node['op'], str), 'constructor label must be a string')
                if node['op'] not in SIGNATURES and node['op'] != 'barycenter':
                    raise TaintError('unregistered operation or answer/oracle channel')
                require(node['op'] in problem.constructors, 'known constructor is outside the selected policy')
                require(isinstance(node['args'], list) and all(isinstance(a, str) for a in node['args']),
                        'constructor argument references must be strings')
                if any(a not in declared_ids for a in node['args']):
                    raise TaintError('argument refers to undeclared external data')
                require(all(a in terms for a in node['args']), 'node reference is forward or cyclic')
                option = node.get('option')
                if isinstance(option, list):
                    option = tuple(option)
                inputs = tuple(sorts[a] for a in node['args'])
                typed_choices = [v for v in variants if v[0] == node['op'] and v[1] == inputs]
                require(bool(typed_choices), 'constructor argument types or arity do not match its signature')
                choices = [v for v in typed_choices if v[3] == option]
                if len(choices) != 1:
                    raise TaintError('literal coefficient or branch is outside the declared policy')
                sort = choices[0][2]
                term = Term(node['op'], tuple(terms[a] for a in node['args']), option)
                depth = 1 + max(depths[a] for a in node['args'])
                require(depth <= problem.max_depth, 'constructor depth exceeds policy')
            require(isinstance(node['id'], str) and node['id'] not in terms, 'duplicate or invalid DAG node identifier')
            terms[node['id']], sorts[node['id']], depths[node['id']] = term, sort, depth
        require(set(dag['outputs']) == {name for name, unused in problem.binders}, 'DAG outputs do not match bound witnesses')
        outputs = {}
        for name, sort in problem.binders:
            ref = dag['outputs'][name]
            require(ref in terms and sorts[ref] == sort, 'DAG output has invalid reference/type')
            outputs[name] = terms[ref]
        # Every stored record must be used by a returned witness.
        reachable = set()
        def mark(ref):
            if ref in reachable:
                return
            reachable.add(ref)
            node = next(n for n in dag['nodes'] if n['id'] == ref)
            for a in node.get('args', []):
                mark(a)
        for ref in dag['outputs'].values():
            mark(ref)
        require(reachable == set(terms), 'unused DAG records are not part of the declared proof')
        return outputs
    except TaintError:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise InvalidConstruction(str(exc)) from exc


def evaluate_outputs(problem, outputs):
    ctx, cache = Context(problem.spec), {}
    dag = serialize_dag(outputs)
    term_ids = {}
    def assign(term):
        if term in term_ids:
            return
        for a in term.args:
            assign(a)
        term_ids[term] = 'n' + str(len(term_ids))
    for term in outputs.values():
        assign(term)

    def evaluate(term):
        if term in cache:
            return cache[term]
        if term.op == 'premise':
            out = ctx.premises[term.option]
        else:
            args = [evaluate(a) for a in term.args]
            ctx.current_node = term_ids[term]
            out = ctx.construct(term.op, args, term.option)
        cache[term] = out
        return out
    for name, term in outputs.items():
        ctx.bindings[name] = evaluate(term)
    return ctx, dag


def semantic_key(ctx, value):
    """A safe congruence key: roots and original partial domains are retained."""
    return (value.key(), tuple((r['name'], r['radicand'].key()) for r in ctx.roots),
            tuple((o['roots_before'], o['formula']) for o in ctx.obligations))


def check_context(problem, ctx, subset, oracle, predicate=None, stop_early=True):
    base = problem.base(subset)
    records, prefix, total = [], [], True
    for obligation in ctx.obligations:
        if not total and stop_early:
            prefix.append(False)
            continue
        body = implies(AND(base, ctx.graph(obligation['roots_before'])), obligation['formula'])
        result = oracle.valid(body)
        records.append({'node': obligation['node'], 'reason': obligation['reason'],
                        'roots_before': obligation['roots_before'], 'check': result})
        total = total and result['valid']
        prefix.append(total)
    observation = None
    if total:
        predicate = problem.raw_predicate if predicate is None else predicate
        out = ctx.predicate(predicate)
        observation = oracle.valid(implies(AND(base, ctx.graph()), out))
    valid = total and observation['valid']
    failure = next((r['check']['counterexample'] for r in records if not r['check']['valid']), None)
    if total and not valid:
        failure = observation['counterexample']
    return {'valid': valid, 'total': total, 'step_checks': records, 'prefix_validity': prefix,
            'observation': observation, 'counterexample': failure}


def verify_outputs(problem, outputs, subset, oracle, predicate=None):
    ctx, dag = evaluate_outputs(problem, outputs)
    result = check_context(problem, ctx, subset, oracle, predicate)
    result['depth'] = max((t.depth for t in outputs.values()), default=0)
    result['dag'] = dag
    return result


def polynomial_substitution(poly, values):
    out = RF(0)
    for mon, c in poly.items():
        term = RF(c)
        for name, power in mon:
            term = term * values.get(name, RF.variable(name)) ** power
        out = out + term
    return out


def formula_substitution(f, values):
    if type(f) is bool:
        return f
    if f[0] == 'atom':
        return atom(polynomial_substitution(dict(f[2]), values), f[1])
    if f[0] == 'not':
        return NOT(formula_substitution(f[1], values))
    args = [formula_substitution(a, values) for a in f[1]]
    return AND(*args) if f[0] == 'and' else OR(*args)


def conjuncts(f):
    return f[1] if type(f) is not bool and f[0] == 'and' else (f,)


def linear_witness(f, names):
    """Gaussian elimination of universally required linear output equations.

    This is only a semantic decision reduction. It never produces a native DAG
    or supplies numbers to the constructor enumerator.
    """
    outputs = set(names)
    rows = []
    for clause in conjuncts(f):
        if type(clause) is bool or clause[0] != 'atom' or clause[1] != '=':
            continue
        coefficients, constant, linear = [{} for unused in names], {}, True
        for mon, q in clause[2]:
            out_part = [(v, e) for v, e in mon if v in outputs]
            rest = tuple((v, e) for v, e in mon if v not in outputs)
            if not out_part:
                constant[rest] = constant.get(rest, 0) + q
            elif len(out_part) == 1 and out_part[0][1] == 1:
                col = names.index(out_part[0][0])
                coefficients[col][rest] = coefficients[col].get(rest, 0) + q
            else:
                linear = False
                break
        if linear and any(coefficients):
            rows.append([RF(c) for c in coefficients] + [-RF(constant)])
    guards, pivots, rank = [], [], 0
    for col in range(len(names)):
        available = [i for i in range(rank, len(rows)) if rows[i][col].p]
        pivot = min(available, key=lambda i: (bool(variables(rows[i][col].p) | variables(rows[i][col].q)), i)) if available else None
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        value = rows[rank][col]
        guards.append(atom(value, '!='))
        rows[rank] = [x / value for x in rows[rank]]
        for i in range(len(rows)):
            if i != rank and rows[i][col].p:
                factor = rows[i][col]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[rank])]
        pivots.append(col)
        rank += 1
    values = {name: RF(0) for name in names}
    for row, col in enumerate(pivots):
        values[names[col]] = rows[row][-1]
    return values, AND(*guards), rank == len(names)


def claim_truth(problem, subset, oracle):
    ctx, output_names = problem.symbolic_outputs()
    predicate = ctx.predicate(problem.raw_predicate)
    wellformed = AND(*(o['formula'] for o in ctx.obligations[ctx.premise_obligations:]))
    target = AND(wellformed, predicate)
    base = problem.wellformed_base(subset)
    if not output_names:
        check = oracle.valid(implies(base, target))
        return {'valid': check['valid'], 'method': 'quantifier-free', 'check': check,
                'counterexample': check['counterexample']}
    values, guards, unique = linear_witness(target, output_names)
    reduced = formula_substitution(target, values)
    if unique:
        regular = oracle.valid(implies(AND(base, guards), reduced))
        if not regular['valid']:
            return {'valid': False, 'method': 'linear-unique-counterexample',
                    'semantic_witness': {k: v.dump() for k, v in values.items()},
                    'regularity': formula_dump(guards), 'check': regular,
                    'counterexample': regular['counterexample']}
    defined = oracle.valid(implies(base, guards))
    if defined['valid']:
        check = oracle.valid(implies(base, reduced))
        if unique or check['valid']:
            return {'valid': check['valid'], 'method': 'linear-unique' if unique else 'rational-witness',
                    'semantic_witness': {k: v.dump() for k, v in values.items()},
                    'definedness': defined, 'check': check, 'counterexample': check['counterexample']}
    order = list(problem.parameters) + output_names
    check = oracle.quantified(implies(base, target), order, ['exists'] * len(output_names))
    return {'valid': check['valid'], 'method': 'quantifier-elimination', 'check': check,
            'counterexample': check['counterexample']}


def fixed_supports(problem, outputs, oracle):
    rows = []
    for subset in subsets(problem.axiom_names):
        consistency = oracle.valid(problem.base(subset))
        proof = verify_outputs(problem, outputs, subset, oracle)
        rows.append({'axioms': list(subset), 'consistent': consistency['satisfiable'],
                     'valid': proof['valid'], 'total': proof['total'],
                     'prefix_validity': proof['prefix_validity'], 'counterexample': proof['counterexample'],
                     'checks': {'steps': proof['step_checks'], 'observation': proof['observation']}})
    all_valid = [r['axioms'] for r in rows if r['valid']]
    consistent_valid = [r['axioms'] for r in rows if r['valid'] and r['consistent']]
    count = max((len(r['prefix_validity']) for r in rows), default=0)
    prefixes = [minimal_sets([r['axioms'] for r in rows if r['prefix_validity'][i]]) for i in range(count)]
    consistent_prefixes = [minimal_sets([r['axioms'] for r in rows if r['consistent'] and r['prefix_validity'][i]]) for i in range(count)]
    return {'scope': 'fixed-emitted-DAG-totality-and-native-observation', 'table': rows,
            'minimal': minimal_sets(all_valid), 'minimal_consistent': minimal_sets(consistent_valid),
            'construction_prefix_minimal': prefixes,
            'construction_prefix_minimal_consistent': consistent_prefixes}


def truth_supports(problem, oracle, outputs=None):
    rows = []
    for subset in subsets(problem.axiom_names):
        consistency = oracle.valid(problem.wellformed_base(subset))
        construction = verify_outputs(problem, outputs, subset, oracle) if outputs is not None else None
        if construction is not None and construction['valid']:
            truth = {'valid': True, 'method': 'native-witness', 'verification': construction,
                     'counterexample': None}
        else:
            truth = claim_truth(problem, subset, oracle)
        rows.append({'axioms': list(subset), 'consistent': consistency['satisfiable'],
                     'valid': truth['valid'], 'decision': truth})
    return {'scope': 'semantic-claim-in-declared-real-algebraic-model-class', 'table': rows,
            'minimal': minimal_sets([r['axioms'] for r in rows if r['valid']]),
            'minimal_consistent': minimal_sets([r['axioms'] for r in rows if r['valid'] and r['consistent']])}


def raw_dependencies(raw, binder_names):
    found = set()
    if isinstance(raw, list):
        for x in raw:
            found.update(raw_dependencies(x, binder_names))
    elif isinstance(raw, dict):
        for x in raw.values():
            found.update(raw_dependencies(x, binder_names))
    elif isinstance(raw, str) and raw in binder_names:
        found.add(raw)
    return found


def local_predicate(problem, binder):
    raw = problem.raw_predicate
    clauses = raw['args'] if isinstance(raw, dict) and raw.get('op') == 'and' else [raw]
    names = {x for x, unused in problem.binders}
    selected = [f for f in clauses if raw_dependencies(f, names) <= {binder}]
    return {'op': 'and', 'args': selected}

