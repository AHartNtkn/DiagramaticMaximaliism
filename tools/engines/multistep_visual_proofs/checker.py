#!/usr/bin/env python3
"""Independent mathematical acceptance of Q104 certificates.

The checker never imports the synthesizer. It reconstructs typed constructor
semantics, checks exact decision queries and supplied samples, and uses its own
finite enumeration for negative construction claims. A CAD trace is compared
as mathematical data, not as bytes: algebraic scalars are decoded and compared
by exact equality, and isolating intervals are checked by Sturm root counts.
"""
from fractions import Fraction
from itertools import product
import argparse
import json
from pathlib import Path
import sys

# Make the explicit sibling modules available in Python's isolated CLI mode.
_MODULE_DIRECTORY = str(Path(__file__).resolve().parent)
if _MODULE_DIRECTORY not in sys.path:
    sys.path.insert(0, _MODULE_DIRECTORY)

import exact
from geometry import (AND, NOT, OR, RF, Context, atom, comparison, compile_formula,
                      exact_data, formula_dump, formula_variables, implies, keys, pvalue,
                      rational, require)
from model import (Budget, Exhausted, InvalidConstruction, Oracle, Problem, TaintError, Term,
                   evaluate_outputs, formula_substitution, linear_witness,
                   local_predicate, minimal_sets, read_dag, read_json, subsets)


def _same_scalars(left, right):
    require(isinstance(left, list) and isinstance(right, list) and len(left) == len(right),
            'exact scalar list has the wrong length')
    joined = exact.deserialize_sample(left + right)
    count = len(left)
    return all(exact.ra_zero(joined[i] - joined[count + i]) for i in range(count))


def _scalar_record(value):
    return isinstance(value, dict) and value.get('type') == 'real_algebraic'


def _math_equal(supplied, expected):
    """Equality of finite exact mathematical data, allowing root re-isolation."""
    if _scalar_record(supplied) or _scalar_record(expected):
        return _same_scalars([supplied], [expected])
    if type(expected) is bool or type(expected) is int:
        return type(supplied) is type(expected) and supplied == expected
    if isinstance(expected, str):
        if not isinstance(supplied, str):
            return False
        try:
            return rational(supplied) == rational(expected)
        except ValueError:
            return supplied == expected
    if expected is None:
        return supplied is None
    if isinstance(expected, list):
        return (isinstance(supplied, list) and len(supplied) == len(expected) and
                all(_math_equal(a, b) for a, b in zip(supplied, expected)))
    if isinstance(expected, dict):
        return (isinstance(supplied, dict) and set(supplied) == set(expected) and
                all(_math_equal(supplied[k], expected[k]) for k in expected))
    return supplied == expected


def _formula_from_query(record):
    order = record['variables']
    polynomials = []
    for terms in record['polynomials']:
        polynomial = {}
        for term in terms:
            monomial = tuple(sorted((name, exponent) for name, exponent in zip(order, term[1:])
                                    if exponent))
            polynomial[monomial] = polynomial.get(monomial, Fraction(0)) + rational(term[0])
        polynomials.append(RF(polynomial))

    def visit(node):
        op = node['op']
        if op in ('true', 'false'):
            return op == 'true'
        if 'poly' in node:
            return atom(polynomials[node['poly']], op)
        args = [visit(a) for a in node['args']]
        if op == 'and':
            return AND(*args)
        if op == 'or':
            return OR(*args)
        if op == 'not':
            return NOT(args[0])
        if op == 'implies':
            return implies(*args)
        return AND(implies(*args), implies(args[1], args[0]))
    return visit(record['formula'])


def _evaluate_formula(formula, assignment):
    if type(formula) is bool:
        return formula
    if formula[0] == 'atom':
        return comparison(exact.ra_sgn(pvalue(dict(formula[2]), assignment)), formula[1])
    if formula[0] == 'not':
        return not _evaluate_formula(formula[1], assignment)
    values = [_evaluate_formula(arg, assignment) for arg in formula[1]]
    return all(values) if formula[0] == 'and' else any(values)


def _encode_sample(values):
    """Give exact algebraic constants rational polynomial graph equations.

    Each introduced root is constrained to the supplied isolating interval.
    Exact deserialization first proves that this graph has the stated unique
    real value. The graph is useful when checking a quantified countermodel.
    """
    exact.deserialize_sample(values)
    names, constraints, memo = [], [], {}

    def scalar(value):
        if isinstance(value, str):
            return RF(rational(value))
        key = json.dumps(value, sort_keys=True, separators=(',', ':'))
        if key in memo:
            return memo[key]
        coefficients = [scalar(x) for x in value['defining_polynomial']]
        expressions = [scalar(x) for x in value['expression']]
        name = '@certificate_root' + str(len(names))
        names.append(name)
        root = RF.variable(name)
        polynomial = sum((q * root ** i for i, q in enumerate(coefficients)), RF(0))
        lower, upper = map(rational, value['isolating_interval'])
        constraints.extend((atom(polynomial, '='), atom(root - lower, '>'), atom(upper - root, '>')))
        result = sum((q * root ** i for i, q in enumerate(expressions)), RF(0))
        memo[key] = result
        return result
    result = [scalar(value) for value in values]
    return result, names, AND(*constraints)


def _read_rf(raw):
    keys(raw, ('numerator', 'denominator'))

    def polynomial(terms):
        require(isinstance(terms, list), 'polynomial term list required')
        result = {}
        for term in terms:
            require(isinstance(term, list) and len(term) == 2 and isinstance(term[1], list),
                    'named sparse polynomial term required')
            powers = []
            for entry in term[1]:
                require(isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str) and
                        type(entry[1]) is int and entry[1] > 0, 'invalid named polynomial exponent')
                powers.append(tuple(entry))
            require(len({name for name, unused in powers}) == len(powers), 'repeated monomial variable')
            monomial = tuple(sorted(powers))
            require(monomial not in result, 'duplicate polynomial monomial')
            result[monomial] = rational(term[0])
        return result
    denominator = polynomial(raw['denominator'])
    return RF(polynomial(raw['numerator']), denominator), RF(denominator)


class Verifier:
    def __init__(self, certificate, budget=None):
        exact_data(certificate)
        keys(certificate, ('version', 'input', 'status', 'queries'),
             ('proof', 'claim_supports', 'policy_supports', 'truth', 'reference_truth', 'search',
              'candidate', 'reason', 'audit', 'consistency', 'reference_consistency',
              'active_consistent', 'reference_consistent', 'diagnostics', 'budget', 'premise_check'))
        require(certificate['version'] == 'Q104-certificate/1', 'unknown certificate version')
        require(isinstance(certificate['status'], str), 'certificate status must be a string')
        require(isinstance(certificate['queries'], list), 'exact queries must be a list')
        self.certificate = certificate
        self.problem = Problem(certificate['input'])
        self.oracle = Oracle(record=True)
        self.budget = Budget(budget)
        self.checked_queries, self.checked_samples = {}, 0
        self.semantic_decisions = {}

    def sample(self, supplied, formula, order=None, kinds=(), wanted=True):
        keys(supplied, ('variables', 'values'))
        if order is None:
            order = sorted(formula_variables(formula))
        free = order[:len(order) - len(kinds)] if kinds else list(order)
        names, values = supplied['variables'], supplied['values']
        require(isinstance(names, list) and isinstance(values, list) and len(names) == len(values),
                'countermodel variable/value arity mismatch')
        require(all(isinstance(x, str) for x in names) and len(set(names)) == len(names) and
                set(names) == set(free), 'countermodel must assign precisely the free query variables')
        decoded = exact.deserialize_sample(values)
        if not kinds:
            truth = _evaluate_formula(formula, dict(zip(names, decoded)))
        else:
            expressions, root_names, graph = _encode_sample(values)
            substituted = formula_substitution(formula, dict(zip(names, expressions)))
            remaining = list(order[len(free):])
            result = self.oracle.quantified(implies(graph, substituted), root_names + remaining, list(kinds))
            truth = result['valid']
        require(truth is wanted, 'supplied exact sample does not have the claimed truth value')
        self.checked_samples += 1

    def stack(self, supplied, expected):
        require(isinstance(supplied, dict) and set(supplied) == set(expected), 'CAD stack schema mismatch')
        for field in expected:
            if field != 'isolators':
                require(_math_equal(supplied[field], expected[field]), 'incorrect exact CAD stack field: ' + field)
        intervals = supplied['isolators']
        require(isinstance(intervals, list), 'CAD isolator list required')
        coefficients = exact.deserialize_sample(expected['union_squarefree'])
        chain = exact.ra_sturm(coefficients)
        count = exact.ra_sturm_count(chain, '-infinity', '+infinity')
        require(len(intervals) == count, 'CAD isolators omit or duplicate a real root')
        previous = None
        for interval in intervals:
            require(isinstance(interval, list) and len(interval) == 2, 'isolator must have two endpoints')
            lower, upper = map(rational, interval)
            require(lower < upper and (previous is None or previous <= lower), 'isolators must be ordered and disjoint')
            require(not exact.ra_zero(exact.ra_p_evaluate(coefficients, lower)) and
                    not exact.ra_zero(exact.ra_p_evaluate(coefficients, upper)) and
                    exact.ra_sturm_count(chain, lower, upper) == 1,
                    'isolator does not isolate exactly one real root')
            previous = upper

    def query(self, index):
        require(type(index) is int and 0 <= index < len(self.certificate['queries']), 'invalid exact-query reference')
        if index in self.checked_queries:
            return self.checked_queries[index]
        record = self.certificate['queries'][index]
        keys(record, ('variables', 'polynomials', 'formula', 'quantifiers', 'cad'))
        order, kinds = record['variables'], record['quantifiers']
        require(isinstance(order, list) and all(isinstance(v, str) and v for v in order) and
                len(set(order)) == len(order), 'query variables must be distinct strings')
        require(isinstance(kinds, list) and len(kinds) <= len(order) and
                all(k in ('exists', 'forall') for k in kinds), 'invalid query quantifiers')
        result = self.oracle._query(order, record['polynomials'], record['formula'], kinds)
        expected = self.oracle.queries[result['query']]['cad']
        supplied = record['cad']
        require(isinstance(supplied, dict) and set(supplied) == set(expected), 'CAD result schema mismatch')
        for field in expected:
            if field not in ('cells', 'satisfying_sample', 'counterexample_sample'):
                require(_math_equal(supplied[field], expected[field]), 'incorrect exact CAD result field: ' + field)
        cells = supplied['cells']
        require(isinstance(cells, list) and len(cells) == len(expected['cells']), 'CAD cell count is incomplete')
        level_polynomials = {level['level']: [exact.ra_mp_read(p, level['level'])
                                            for p in level['polynomials']]
                             for level in expected['levels']}
        for cell, genuine in zip(cells, expected['cells']):
            require(isinstance(cell, dict) and set(cell) == set(genuine), 'CAD cell schema mismatch')
            for field in genuine:
                if field not in ('sample', 'stack_certificate', 'witness_child'):
                    require(_math_equal(cell[field], genuine[field]), 'incorrect CAD cell claim: ' + field)
            require(_same_scalars(cell['sample'], genuine['sample']), 'CAD sample denotes a different stratum point')
            decoded = exact.deserialize_sample(cell['sample'])
            polynomials = level_polynomials.get(cell['level'], [])
            signs = [exact.ra_sgn(exact.ra_mp_evaluate(p, decoded)) for p in polynomials]
            require(signs == cell['signs'], 'supplied CAD signs are false at its exact sample')
            if cell['level'] == len(order) and 'truth' in cell:
                require(exact.ra_formula_eval(record['formula'], signs) is cell['truth'],
                        'supplied CAD terminal truth disagrees with its signs')
            if 'stack_certificate' in genuine:
                self.stack(cell['stack_certificate'], genuine['stack_certificate'])
            if 'witness_child' in genuine:
                child = cell['witness_child']
                require(type(child) is int and child in cell['children'] and
                        cells[child].get('truth') is cell['truth'], 'invalid quantified CAD witness child')
            self.checked_samples += 1
        formula = _formula_from_query(record)
        free = order[:len(order) - len(kinds)] if kinds else list(order)
        for field, wanted in (('satisfying_sample', True), ('counterexample_sample', False)):
            sample = supplied[field]
            require((sample is None) == (expected[field] is None), 'incorrect CAD sample existence claim')
            if sample is not None:
                self.sample({'variables': free, 'values': sample}, formula, order, kinds, wanted)
        self.checked_queries[index] = (formula, order, kinds, result)
        return self.checked_queries[index]

    def summary(self, supplied, formula, order=None, kinds=()):
        keys(supplied, ('valid', 'satisfiable', 'counterexample', 'witness'), ('query',))
        if order is None:
            order = sorted(formula_variables(formula))
        result = (self.oracle.quantified(formula, list(order), list(kinds)) if kinds
                  else self.oracle.valid(formula))
        for field in ('valid', 'satisfiable'):
            require(type(supplied[field]) is bool and supplied[field] is result[field],
                    'incorrect mathematical decision: ' + field)
        if 'query' in supplied:
            actual_formula, actual_order, actual_kinds, unused = self.query(supplied['query'])
            free_count = len(order) - len(kinds)
            require(actual_kinds == list(kinds) and
                    set(actual_order[:len(actual_order) - len(kinds)]) == set(order[:free_count]) and
                    (not kinds or actual_order[-len(kinds):] == list(order[-len(kinds):])),
                    'query reference has different variable binding')
            equivalence = AND(implies(actual_formula, formula), implies(formula, actual_formula))
            require(self.oracle.valid(equivalence)['valid'], 'query reference is not the reconstructed obligation')
        for field, wanted in (('counterexample', False), ('witness', True)):
            sample = supplied[field]
            require((sample is None) == (result[field] is None), 'incorrect witness/counterexample existence')
            if sample is not None:
                self.sample(sample, formula, list(order), kinds, wanted)
        return result

    def outputs(self, outputs, subset, supplied):
        keys(supplied, ('valid', 'total', 'step_checks', 'prefix_validity', 'observation',
                        'counterexample', 'depth', 'dag'))
        require(read_dag(self.problem, supplied['dag']) == outputs, 'verification DAG denotes different constructors')
        depth = max((term.depth for term in outputs.values()), default=0)
        require(type(supplied['depth']) is int and supplied['depth'] == depth, 'incorrect DAG depth')
        ctx, unused = evaluate_outputs(self.problem, outputs)
        core = {name: value for name, value in supplied.items() if name not in ('depth', 'dag')}
        result = self.context(ctx, subset, core, self.problem.raw_predicate)
        result['depth'] = depth
        return result

    def context(self, ctx, subset, supplied, predicate):
        keys(supplied, ('valid', 'total', 'step_checks', 'prefix_validity', 'observation', 'counterexample'))
        base, total, prefix, position = self.problem.base(subset), True, [], 0
        failure_formula = None
        require(isinstance(supplied['step_checks'], list), 'step-check list required')
        for obligation in ctx.obligations:
            if not total:
                prefix.append(False)
                continue
            require(position < len(supplied['step_checks']), 'a constructor obligation is missing')
            row = supplied['step_checks'][position]
            keys(row, ('node', 'reason', 'roots_before', 'check'))
            for field in ('node', 'reason', 'roots_before'):
                require(row[field] == obligation[field], 'step obligation metadata is incorrect: ' + field)
            formula = implies(AND(base, ctx.graph(obligation['roots_before'])), obligation['formula'])
            result = self.summary(row['check'], formula)
            total = total and result['valid']
            prefix.append(total)
            if not total:
                failure_formula = formula
            position += 1
        require(position == len(supplied['step_checks']), 'undeclared constructor step checks')
        require(supplied['prefix_validity'] == prefix, 'incorrect construction-prefix validity')
        valid = False
        if total:
            formula = implies(AND(base, ctx.graph()), ctx.predicate(predicate))
            result = self.summary(supplied['observation'], formula)
            valid = result['valid']
            if not valid:
                failure_formula = formula
        else:
            require(supplied['observation'] is None, 'an undefined construction cannot have a certified observation')
        require(type(supplied['total']) is bool and supplied['total'] is total, 'incorrect constructor totality')
        require(type(supplied['valid']) is bool and supplied['valid'] is valid, 'incorrect native proof validity')
        if valid:
            require(supplied['counterexample'] is None, 'a valid proof has no counterexample')
        else:
            require(supplied['counterexample'] is not None, 'invalid proof must give its exact failing instance')
            self.sample(supplied['counterexample'], failure_formula, wanted=False)
        return {'valid': valid, 'total': total, 'prefix_validity': prefix}

    def truth(self, subset, supplied, outputs=None):
        require(isinstance(supplied, dict) and isinstance(supplied.get('method'), str), 'semantic claim decision required')
        method = supplied['method']
        if method == 'native-witness':
            keys(supplied, ('valid', 'method', 'verification', 'counterexample'))
            require(outputs is not None, 'native semantic decision lacks its output DAG')
            result = self.outputs(outputs, subset, supplied['verification'])
            require(result['valid'] and supplied['valid'] is True and supplied['counterexample'] is None,
                    'native witness does not prove the semantic claim')
            return True
        ctx, names = self.problem.symbolic_outputs()
        target = ctx.predicate(self.problem.raw_predicate)
        target = AND(*(o['formula'] for o in ctx.obligations[ctx.premise_obligations:]), target)
        base = AND(self.problem.base(subset),
                   *(o['formula'] for o in ctx.obligations[:ctx.premise_obligations]))
        kinds, order = (), None
        if method == 'quantifier-free':
            keys(supplied, ('valid', 'method', 'check', 'counterexample'))
            require(not names, 'quantifier-free claim decision omitted output witnesses')
            formula = implies(base, target)
        elif method in ('linear-unique', 'rational-witness', 'linear-unique-counterexample'):
            guard_field = 'regularity' if method == 'linear-unique-counterexample' else 'definedness'
            keys(supplied, ('valid', 'method', 'semantic_witness', guard_field, 'check', 'counterexample'))
            values, guards, unique = linear_witness(target, names)
            require(isinstance(supplied['semantic_witness'], dict) and set(supplied['semantic_witness']) == set(names),
                    'semantic witness must assign every output coordinate')
            for name, value in values.items():
                supplied_value, supplied_denominator = _read_rf(supplied['semantic_witness'][name])
                require(not (supplied_value - value).p,
                        'semantic elimination witness is not the exact solved value')
                require(self.oracle.valid(implies(AND(base, guards), atom(supplied_denominator, '!=')))['valid'],
                        'supplied semantic witness has an additional undefined denominator')
            if method == 'linear-unique-counterexample':
                require(unique, 'regular-locus refutation requires a unique linear solution')
                require(_math_equal(supplied['regularity'], formula_dump(guards)),
                        'regular-locus counterexample changed its pivot conditions')
                formula = implies(AND(base, guards), formula_substitution(target, values))
            else:
                defined = self.summary(supplied['definedness'], implies(base, guards))
                require(defined['valid'], 'semantic elimination has an unproved denominator')
                require(method != 'linear-unique' or unique, 'negative linear decision lacks uniqueness')
                formula = implies(base, formula_substitution(target, values))
        elif method == 'quantifier-elimination':
            keys(supplied, ('valid', 'method', 'check', 'counterexample'))
            order = list(self.problem.parameters) + names
            kinds = ('exists',) * len(names)
            formula = implies(base, target)
        else:
            raise ValueError('unknown semantic decision method: ' + method)
        result = self.summary(supplied['check'], formula, order, kinds)
        require(type(supplied['valid']) is bool and supplied['valid'] is result['valid'], 'incorrect semantic-claim validity')
        if method == 'rational-witness':
            require(result['valid'], 'a failed particular witness does not refute an existential claim')
        if method == 'linear-unique-counterexample':
            require(not result['valid'], 'a regular-locus test cannot establish global existential truth')
        if result['valid']:
            require(supplied['counterexample'] is None, 'true claim cannot have a semantic counterexample')
        else:
            require(supplied['counterexample'] is not None, 'false claim requires an exact countermodel')
            self.sample(supplied['counterexample'], formula, order, kinds, False)
        return result['valid']

    def family(self, supplied, expected, label):
        require(isinstance(supplied, list), label + ' must be a list of axiom subsets')
        normalized = []
        for row in supplied:
            require(isinstance(row, list) and len(set(row)) == len(row) and
                    set(row) <= set(self.problem.axiom_names), label + ' has an invalid axiom subset')
            normalized.append(frozenset(row))
        require(len(set(normalized)) == len(normalized) and set(normalized) == {frozenset(x) for x in expected},
                label + ' is not the exact inclusion-minimal family')

    def support_rows(self, supplied):
        require(isinstance(supplied, list), 'support table must be a list')
        indexed = {}
        for row in supplied:
            require(isinstance(row, dict) and isinstance(row.get('axioms'), list), 'support row needs an axiom list')
            names = row['axioms']
            require(len(set(names)) == len(names) and set(names) <= set(self.problem.axiom_names), 'invalid support subset')
            key = frozenset(names)
            require(key not in indexed, 'duplicate support subset')
            indexed[key] = row
        require(set(indexed) == {frozenset(s) for s in subsets(self.problem.axiom_names)},
                'support table does not cover every axiom subset')
        return indexed

    def supports(self, outputs, supplied):
        keys(supplied, ('scope', 'table', 'minimal', 'minimal_consistent', 'construction_prefix_minimal'),
             ('construction_prefix_minimal_consistent',))
        require(supplied['scope'] == 'fixed-emitted-DAG-totality-and-native-observation', 'incorrect proof-support scope')
        indexed = self.support_rows(supplied['table'])
        valid, consistent_valid, rows = [], [], []
        for subset in subsets(self.problem.axiom_names):
            row = indexed[frozenset(subset)]
            keys(row, ('axioms', 'consistent', 'valid', 'total', 'prefix_validity', 'counterexample', 'checks'))
            keys(row['checks'], ('steps', 'observation'))
            consistent = self.oracle.valid(self.problem.base(subset))['satisfiable']
            require(type(row['consistent']) is bool and row['consistent'] is consistent, 'incorrect support consistency')
            ctx, dag = evaluate_outputs(self.problem, outputs)
            verification = {'valid': row['valid'], 'total': row['total'],
                            'step_checks': row['checks']['steps'], 'prefix_validity': row['prefix_validity'],
                            'observation': row['checks']['observation'], 'counterexample': row['counterexample'],
                            'depth': max((x.depth for x in outputs.values()), default=0), 'dag': dag}
            checked = self.outputs(outputs, subset, verification)
            rows.append((list(subset), consistent, checked['prefix_validity']))
            if checked['valid']:
                valid.append(list(subset))
                if consistent:
                    consistent_valid.append(list(subset))
        self.family(supplied['minimal'], minimal_sets(valid), 'minimal proof supports')
        self.family(supplied['minimal_consistent'], minimal_sets(consistent_valid), 'minimal consistent proof supports')
        count = len(rows[0][2]) if rows else 0
        require(isinstance(supplied['construction_prefix_minimal'], list) and
                len(supplied['construction_prefix_minimal']) == count, 'construction prefix support count is incorrect')
        for index in range(count):
            self.family(supplied['construction_prefix_minimal'][index],
                        minimal_sets([names for names, unused, flags in rows if flags[index]]), 'prefix supports')
        if 'construction_prefix_minimal_consistent' in supplied:
            require(len(supplied['construction_prefix_minimal_consistent']) == count, 'consistent prefix support count')
            for index in range(count):
                self.family(supplied['construction_prefix_minimal_consistent'][index],
                            minimal_sets([names for names, consistent, flags in rows if consistent and flags[index]]),
                            'consistent prefix supports')

    def claim_supports(self, supplied, outputs=None):
        keys(supplied, ('scope', 'table', 'minimal', 'minimal_consistent'))
        require(supplied['scope'] == 'semantic-claim-in-declared-real-algebraic-model-class', 'incorrect semantic-support scope')
        indexed = self.support_rows(supplied['table'])
        valid, consistent_valid = [], []
        for subset in subsets(self.problem.axiom_names):
            row = indexed[frozenset(subset)]
            keys(row, ('axioms', 'consistent', 'valid', 'decision'))
            premise_context = Context(self.problem.spec)
            wellformed_base = AND(self.problem.base(subset),
                                  *(o['formula'] for o in premise_context.obligations))
            consistent = self.oracle.valid(wellformed_base)['satisfiable']
            require(type(row['consistent']) is bool and row['consistent'] is consistent, 'incorrect semantic support consistency')
            truth = self.truth(subset, row['decision'], outputs)
            require(type(row['valid']) is bool and row['valid'] is truth, 'incorrect semantic support validity')
            self.semantic_decisions[frozenset(subset)] = row['decision']
            if truth:
                valid.append(list(subset))
                if consistent:
                    consistent_valid.append(list(subset))
        self.family(supplied['minimal'], minimal_sets(valid), 'minimal semantic supports')
        self.family(supplied['minimal_consistent'], minimal_sets(consistent_valid), 'minimal consistent semantic supports')

    def policy_supports(self, emitted, supplied):
        keys(supplied, ('scope', 'complete', 'table', 'minimal', 'minimal_consistent'))
        require(supplied['scope'] == 'bounded-policy-construction-existence' and supplied['complete'] is True,
                'bounded-policy supports require the declared complete scope')
        indexed = self.support_rows(supplied['table'])
        valid, consistent_valid = [], []
        for subset in subsets(self.problem.axiom_names):
            row = indexed[frozenset(subset)]
            keys(row, ('axioms', 'consistent', 'valid', 'basis'), ('dag', 'search', 'counterexample'))
            consistent = self.oracle.valid(self.problem.base(subset))['satisfiable']
            require(type(row['consistent']) is bool and row['consistent'] is consistent,
                    'incorrect bounded-policy support consistency')
            require(type(row['valid']) is bool, 'bounded-policy validity must be Boolean')
            basis = row['basis']
            if basis in ('emitted-dag', 'alternative-dag'):
                outputs = emitted if basis == 'emitted-dag' else read_dag(self.problem, row['dag'])
                require(row['valid'] and self._candidate(outputs, subset=subset, tick=False),
                        'the supplied DAG does not establish this policy-support row')
                if 'dag' in row:
                    require(read_dag(self.problem, row['dag']) == outputs, 'policy-support DAG disagrees with its basis')
                require(row.get('counterexample') is None, 'valid policy row cannot have a counterexample')
            elif basis == 'false-claim':
                decision = self.semantic_decisions.get(frozenset(subset))
                require(not row['valid'] and decision is not None and decision['valid'] is False,
                        'a false-claim policy obstruction needs a checked semantic countermodel')
                require(row.get('counterexample') is not None, 'false-claim policy row omits its exact countermodel')
                supplied_decision = dict(decision)
                supplied_decision['counterexample'] = row['counterexample']
                require(not self.truth(subset, supplied_decision, emitted), 'policy countermodel does not refute the claim')
            elif basis == 'exhaustive-search':
                require(row['valid'] is False and isinstance(row.get('search'), dict) and
                        row['search'].get('complete') is True,
                        'a negative policy-support row requires complete finite exhaustion')
                self.no_construction(subset)
            else:
                raise ValueError('unknown bounded-policy support basis: ' + str(basis))
            if row['valid']:
                valid.append(list(subset))
                if consistent:
                    consistent_valid.append(list(subset))
        self.family(supplied['minimal'], minimal_sets(valid), 'minimal bounded-policy supports')
        self.family(supplied['minimal_consistent'], minimal_sets(consistent_valid), 'minimal consistent bounded-policy supports')

    def _total(self, context, subset):
        base = self.problem.base(subset)
        for obligation in context.obligations:
            formula = implies(AND(base, context.graph(obligation['roots_before'])), obligation['formula'])
            if not self.oracle.valid(formula)['valid']:
                return False
        return True

    def _candidate(self, outputs, predicate=None, subset=None, tick=True):
        if tick:
            self.budget.tick()
        subset = self.problem.active if subset is None else subset
        context, unused = evaluate_outputs(self.problem, outputs)
        if not self._total(context, subset):
            return False
        predicate = self.problem.raw_predicate if predicate is None else predicate
        return self.oracle.valid(implies(AND(self.problem.base(subset), context.graph()),
                                         context.predicate(predicate)))['valid']

    def no_construction(self, subset=None):
        """Complete, separately authored bottom-up syntax enumeration.

        Only globally undefined subterms are pruned: every permitted DAG is
        strict, so a total output DAG cannot use such an ancestor. No semantic
        root-name quotient and no producer catalogue are trusted.
        """
        subset = self.problem.active if subset is None else subset
        sorts = ('Point', 'Line', 'Circle', 'Conic')
        pool = {sort: [] for sort in sorts}
        seen, generated = set(), 0
        for name, value in self.problem.context.premises.items():
            term = Term('premise', (), name)
            context, unused = evaluate_outputs(self.problem, {'@candidate': term})
            self.budget.tick()
            generated += 1
            if self._total(context, subset):
                pool[value.sort].append(term)
                seen.add(term)
        for depth in range(1, self.problem.max_depth + 1):
            additions = {sort: [] for sort in sorts}
            for op, inputs, result, option in self.problem.variants():
                for arguments in product(*(pool[sort] for sort in inputs)):
                    if max(t.depth for t in arguments) != depth - 1:
                        continue
                    term = Term(op, tuple(arguments), option)
                    if term in seen:
                        continue
                    seen.add(term)
                    self.budget.tick()
                    generated += 1
                    context, unused = evaluate_outputs(self.problem, {'@candidate': term})
                    if self._total(context, subset):
                        additions[result].append(term)
            for sort in sorts:
                pool[sort].extend(additions[sort])
        possible = []
        for name, sort in self.problem.binders:
            predicate = local_predicate(self.problem, name)
            possible.append([term for term in pool[sort] if self._candidate({name: term}, predicate, subset)])
        checked = 0
        for choices in product(*possible):
            outputs = {name: term for (name, unused), term in zip(self.problem.binders, choices)}
            checked += 1
            require(not self._candidate(outputs, subset=subset), 'a permitted native construction exists; negative certificate is false')
        return {'complete': True, 'generated_terms': generated,
                'retained_total_terms': sum(map(len, pool.values())), 'output_tuples_checked': checked}

    def run(self):
        certificate, problem = self.certificate, self.problem
        status = certificate['status']
        for index in range(len(certificate['queries'])):
            self.query(index)
        search = certificate.get('search')
        if search is not None:
            require(isinstance(search, dict) and type(search.get('complete')) is bool,
                    'search report needs an explicit completeness Boolean')
            for key in ('generated', 'retained', 'checks'):
                if key in search:
                    require(type(search[key]) is int and search[key] >= 0, 'search counts must be nonnegative integers')
        if 'budget' in certificate:
            budget = certificate['budget']
            keys(budget, ('limit', 'used'))
            require((budget['limit'] is None or type(budget['limit']) is int and budget['limit'] >= 0) and
                    type(budget['used']) is int and budget['used'] >= 0 and
                    (budget['limit'] is None or budget['used'] <= budget['limit']),
                    'invalid finite-search budget accounting')
        result = {'status': 'VERIFIED', 'certified_status': status,
                  'verification': 'independent exact reconstruction and mathematical sample checks'}
        if status in ('FALSE_CLAIM', 'INSUFFICIENT_AMBIENT_AXIOMS', 'NO_CONSTRUCTION_IN_POLICY',
                      'REJECTED_NON_TOTAL_CONSTRUCTION', 'REJECTED_NATIVE_OBSERVATION'):
            require(self._total(Context(problem.spec), problem.active),
                    'non-total premise signature must be reported before claim or construction failure')
        if status in ('FALSE_CLAIM', 'INSUFFICIENT_AMBIENT_AXIOMS', 'NO_CONSTRUCTION_IN_POLICY'):
            for field, subset in (('active_consistent', problem.active),
                                  ('reference_consistent', problem.axiom_names)):
                require(type(certificate.get(field)) is bool and certificate[field] is
                        self.oracle.valid(problem.base(subset))['satisfiable'],
                        'incorrect or missing assumption-consistency metadata: ' + field)
                result[field] = certificate[field]
        if status == 'PROVED':
            keys(certificate['proof'], ('dag', 'depth', 'vacuous', 'verification', 'supports'))
            proof = certificate['proof']
            outputs = read_dag(problem, proof['dag'])
            checked = self.outputs(outputs, problem.active, proof['verification'])
            require(checked['valid'], 'the active assumptions do not validate the supplied proof')
            require(type(proof['depth']) is int and proof['depth'] == checked['depth'], 'incorrect proof depth')
            vacuous = not self.oracle.valid(problem.base())['satisfiable']
            require(type(proof['vacuous']) is bool and proof['vacuous'] is vacuous,
                    'incorrect empty-domain/vacuity classification')
            self.supports(outputs, proof['supports'])
            self.claim_supports(certificate['claim_supports'], outputs)
            self.policy_supports(outputs, certificate['policy_supports'])
            result['depth'] = checked['depth']
            result['vacuous'] = vacuous
            result['minimal_consistent_supports'] = proof['supports']['minimal_consistent']
            result['minimal_consistent_policy_supports'] = certificate['policy_supports']['minimal_consistent']
        elif status == 'FALSE_CLAIM':
            require(not self.truth(problem.axiom_names, certificate['truth']), 'reference assumptions do not refute this claim')
            require(self.oracle.valid(problem.base(problem.axiom_names))['satisfiable'], 'reference assumptions are inconsistent')
        elif status == 'INSUFFICIENT_AMBIENT_AXIOMS':
            require(not self.truth(problem.active, certificate['truth']), 'active assumptions already prove the claim')
            require(self.truth(problem.axiom_names, certificate['reference_truth']), 'reference assumptions do not restore the claim')
        elif status == 'NO_CONSTRUCTION_IN_POLICY':
            require(search is not None and search['complete'] is True, 'negative construction claim requires complete search')
            require(self.truth(problem.active, certificate['truth']), 'no-construction status requires a true active claim')
            require(self.truth(problem.axiom_names, certificate['reference_truth']), 'reference truth report is false')
            result['independent_search'] = self.no_construction()
        elif status in ('REJECTED_POST_HOC_TAINT', 'REJECTED_INVALID_CONSTRUCTION'):
            expected = TaintError if status == 'REJECTED_POST_HOC_TAINT' else InvalidConstruction
            rejected = False
            try:
                read_dag(problem, certificate['candidate'])
            except expected:
                rejected = True
            require(rejected, 'candidate does not have the declared taint or construction-invalidity failure')
        elif status == 'REJECTED_NON_TOTAL_PREMISES':
            premise_context = Context(problem.spec)
            audit = self.context(premise_context, problem.active, certificate['premise_check'], True)
            require(not audit['total'], 'premise signature is total; premise rejection was not justified')
            result['premises_total'] = False
        elif status in ('REJECTED_NON_TOTAL_CONSTRUCTION', 'REJECTED_NATIVE_OBSERVATION'):
            outputs = read_dag(problem, certificate['candidate'])
            audit = self.outputs(outputs, problem.active, certificate['audit'])
            if status == 'REJECTED_NON_TOTAL_CONSTRUCTION':
                require(not audit['total'], 'candidate is total; non-total rejection was not justified')
            else:
                require(audit['total'] and not audit['valid'], 'native-observation rejection was not justified')
        elif status == 'INCONCLUSIVE':
            if search is not None:
                require(search['complete'] is False, 'inconclusive construction search cannot claim completed exhaustion')
            if 'truth' in certificate:
                self.truth(problem.active, certificate['truth'])
            if 'reference_truth' in certificate:
                self.truth(problem.axiom_names, certificate['reference_truth'])
            result['mathematical_conclusion'] = None
            result['verification'] = 'unresolved status; supplied exact query results checked, no theorem or impossibility certified'
        else:
            raise ValueError('unsupported certificate status: ' + status)
        result['exact_queries_checked'] = len(self.checked_queries)
        result['exact_samples_checked'] = self.checked_samples
        return result


def verify(certificate, budget=None):
    """Verify a certificate, raising ValueError for a mathematical rejection.

    A finite verifier budget limits only its independent negative enumeration.
    Reaching that budget raises Exhausted and can never certify impossibility.
    """
    try:
        return Verifier(certificate, budget).run()
    except (KeyError, TypeError, IndexError, ZeroDivisionError) as error:
        raise ValueError('invalid mathematical certificate: ' + str(error)) from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', nargs='?', help='certificate JSON; standard input when omitted')
    parser.add_argument('--budget', type=int, default=None, help='independent negative-search bound')
    args = parser.parse_args(argv)
    try:
        source = Path(args.certificate).read_text(encoding='utf-8') if args.certificate else sys.stdin.read()
        result = verify(read_json(source), args.budget)
    except (Exhausted, MemoryError, RecursionError) as error:
        result = {'status': 'INCONCLUSIVE', 'reason': str(error) or type(error).__name__}
        code = 2
    except (ValueError, OSError) as error:
        result = {'status': 'REJECTED_CERTIFICATE', 'reason': str(error)}
        code = 1
    else:
        code = 0
    print(json.dumps(result, sort_keys=True, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
