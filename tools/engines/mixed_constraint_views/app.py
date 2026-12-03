#!/usr/bin/env python3
"""Run the offline constraint inspector: python app.py --port 8765.

Open http://127.0.0.1:8765. All source data stays in this local process. Ruler
edits use CutIndex only. Joint-table DP is lazy until a source certificate or
full witness is requested; generic instances use the cached solver directly.
"""
from __future__ import annotations
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from engine import Instance, Solver, discover, verify_certificate
from structure import CutIndex, compile_ruler, verify_ruler
from evidence import (audit_ruler, find_evidence, check_evidence, evidence_lines,
                      commitment_display, source_insights, verify_bundle)
from view import render_svg
from fixtures import pair, mixed, homogeneous, flag_comb


CASES = {
    'relay': ('Relay with two parity indicators', lambda: json.loads(Path(__file__).with_name('examples').joinpath('relay.json').read_text())),
    'pair': ('Parity and order pair', lambda: pair()),
    'pair_changed': ('Same pair, with the extra 011 row', lambda: pair(True)),
    'mixed_4': ('Alternating odd parity + order · 4 links', lambda: mixed(4)),
    'mixed_64': ('Alternating odd parity + order · 64 links', lambda: mixed(64)),
    'order_32': ('Homogeneous order chain · 32 tables', lambda: homogeneous(32)),
    'parity_32': ('Homogeneous parity chain · 32 tables', lambda: homogeneous(32, True)),
    'flag_comb_8': ('Order chain with parity flags · 8 stages', lambda: flag_comb(8)),
    'empty': ('Empty table', lambda: {'nodes': [{'id': 'E', 'vars': ['a'], 'rows': []}], 'edges': []}),
    'full_4': ('Unrestricted four-variable table', lambda: {'nodes': [{'id': 'F', 'vars': ['a', 'b', 'c', 'd'], 'rows': [format(i, '04b') for i in range(16)]}], 'edges': []}),
}


class Application:
    def __init__(self):
        self.instance = self.model = self.index = self.solver = None
        self.audited = None
        self.selected = None
        self.revision = 0
        self.current_evidence = None
        self.lock = threading.RLock()

    def load(self, raw):
        instance = Instance.from_dict(raw)
        compiler_stats = {}
        model = compile_ruler(instance, compiler_stats)
        audit_stats = {}
        audited = audit_ruler(instance, model, audit_stats) if model is not None else None
        index = CutIndex(model) if model is not None else None
        solver = None if model is not None else Solver(instance)
        metadata = discover(instance) if model is not None else solver.metadata
        self.instance, self.model, self.index, self.solver = instance, model, index, solver
        self.audited = audited
        self.revision += 1
        self.metadata, self.selected = metadata, instance.variables[0]
        insights = source_insights(audited) if audited is not None else self._fallback_insights()
        source = instance.to_dict()
        response = {'source': source, 'metadata': metadata,
                    'svg': render_svg(instance, model, metadata), 'variables': list(instance.variables),
                    'mode': 'ruler' if model is not None else 'joint_separator_dp',
                    'proof': model.proof if model is not None else None,
                    'ruler': model.to_dict() if model is not None else None,
                    'source_insights': insights,
                    'load_stats': {'source': instance.load_stats, 'discovery': metadata['stats'],
                                   'compiler_attempt': compiler_stats,
                                   'recognized_compiler': model.stats if model is not None else None,
                                   'immutable_evidence_audit': audit_stats if model is not None else None,
                                   'initial_dp': solver.initial_stats if solver is not None else None},
                    'display_work': {'static_factor_records': len(instance.nodes),
                                     'static_edge_records': len(instance.edges),
                                     'static_cut_records': model.cut_count if model is not None else 0,
                                     'note': 'Scene generation and initial display read O(n) records. The static scene is retained across edits.'}}
        response['status'] = self.status()
        return response

    def _fallback_insights(self):
        for node, facts in self.metadata['nodes'].items():
            if facts['empty']:
                return [f'{node} has no allowed row; the complete source is inconsistent before any commitment.']
            if facts['affine']:
                eq = facts['affine'][0]
                return [f'Before selection, table {node} implies {" XOR ".join(eq["variables"])} = {eq["rhs"]}. The full joint-separator recurrence transports this law through the tree.']
            if facts['implications']:
                clause = facts['implications'][0]
                return [f'Before selection, table {node} implies {clause["antecedent"]} ≤ {clause["consequent"]}. The full joint-separator recurrence checks its consequences across the tree.']
        return ['No exact cut coordinate was certified. The complete source tables and joint separator assignments determine all displayed outcomes.']

    def _loaded(self):
        if self.instance is None:
            raise ValueError('Load an instance first')

    def status(self):
        self._loaded()
        active = self.index if self.index is not None else self.solver
        query_stats = []
        extraction_stats, checking_stats = {}, {}
        if self.index is not None:
            count = self.index.count(); query_stats.append(dict(self.index.last_query_stats))
            first = self.index.first(); query_stats.append(dict(self.index.last_query_stats))
            last = self.index.last(); query_stats.append(dict(self.index.last_query_stats))
            domain = self.index.domain(self.selected); query_stats.append(dict(self.index.last_query_stats))
            feasible = count > 0
            coordinate = self.audited.coordinates[self.selected]
            if coordinate.kind == 'flag':
                formula = f'{self.selected} = {coordinate.rhs} XOR [t = {coordinate.index}]'
            else:
                formula = f'{self.selected} = [{coordinate.index} < t]'
            commitments, exclusions = commitment_display(self.audited, self.index.commitments, extraction_stats)
            proof = find_evidence(self.audited, self.index.commitments, counters=extraction_stats.setdefault('feasibility', {}))
            checked = check_evidence(self.audited, self.index.commitments, proof,
                                     counters=checking_stats.setdefault('feasibility', {}))
            if not checked or proof['feasible'] != feasible:
                raise AssertionError('The dynamic cut evidence disagrees with the index')
            selected_tests = []
            for bit in (0, 1):
                probe = {'variable': self.selected, 'value': bit}
                selected_proof = find_evidence(self.audited, self.index.commitments, probe,
                                               extraction_stats.setdefault('selected_' + str(bit), {}))
                valid = check_evidence(self.audited, self.index.commitments, selected_proof, probe,
                                       checking_stats.setdefault('selected_' + str(bit), {}))
                if not valid or selected_proof['feasible'] != (bit in domain):
                    raise AssertionError('The selected-bit evidence disagrees with the index')
                selected_tests.append({'value': bit, 'feasible': selected_proof['feasible'],
                                       'lines': evidence_lines(selected_proof, len(commitments)),
                                       'certificate': selected_proof, 'verified': valid})
            self.current_evidence = {'certificate': proof, 'selected_tests': selected_tests,
                                     'selected': self.selected, 'domain': list(domain)}
            evidence = {'formula': formula, 'source_nodes': list(coordinate.source_nodes),
                        'source_group': coordinate.source_group,
                        'source_node_count': coordinate.source_node_count,
                        'lines': evidence_lines(proof, len(commitments)),
                        'certificate': proof, 'verified': checked,
                        'selected_tests': selected_tests,
                        'reuse': 'Reuse the loaded source theorem for another variable: intersect its proposed bound or point restriction with the current restrictions. The two tests below add a literal without replacing an existing commitment.',
                        'meaning': 'The source theorem was independently audited once at load. Every displayed dynamic proof is checked against its immutable coordinates and the exact current commitments. Each surviving cut gives one completion; first–last spans may have excluded positions. Source-group numbers are zero-based.'}
        else:
            feasible = self.solver.feasible(); query_stats.append(dict(self.solver.last_query_stats))
            domain = self.solver.domain(self.selected); query_stats.append(dict(self.solver.last_query_stats))
            count = first = last = None
            commitments = [{'variable': v, 'value': bit, 'rule': 'tested at owner ' + self.instance.owner[v]} for v, bit in self.solver.commitments.items()]
            exclusions = []
            self.current_evidence = None
            evidence = {'formula': 'Attainable bits from all surviving rows at the variable owner.',
                        'source_nodes': list(self.instance.members[self.selected]),
                        'lines': ['Cached joint separator messages report ' + ('a surviving completion.' if feasible else 'no surviving completion.'),
                                  'Export the source recurrence certificate to check every current support and exclusion against the complete tables.'],
                        'selected_tests': [],
                        'reuse': 'After another commitment, the cached solver reuses every unaffected message; the exported recurrence checks the resulting joint supports.',
                        'meaning': 'Joint separator messages preserve correlations. Export the source certificate to check every surviving and excluded separator assignment.'}
        return {'mode': 'ruler' if self.index is not None else 'joint_separator_dp',
                'revision': self.revision,
                'feasible': feasible, 'selected': self.selected, 'domain': list(domain),
                'cut_count': count, 'first': first, 'last': last,
                'commitments': commitments,
                'excluded_cuts': exclusions,
                'evidence': evidence,
                'stats': {'last_update': dict(active.last_update_stats),
                          'queries': query_stats, 'displayed_commitment_records': len(commitments),
                          'evidence_extraction': extraction_stats,
                          'evidence_checking': checking_stats,
                          'note': ('Ruler edit + status costs O(c + log N): O(log N) index maintenance/queries and O(c) extraction, checking and display for c commitments. A crossed-bound refusal checks two reasons in O(1) after the O(N) source audit; a k-point cover checks O(k), and a positive cut checks all c commitments. No all-variable/all-cut scan occurs on an edit.' if self.index is not None else
                                   'Generic DP edits can inspect O(N) source/message records. The commitment display costs O(c). Full source certificate export and checking are O(N+c).')}}

    def select(self, variable):
        self._loaded()
        if variable not in self.instance.owner:
            raise ValueError('Unknown variable')
        self.selected = variable
        return self.status()

    def edit(self, variable, value):
        self._loaded()
        if value is not None and (type(value) is not int or value not in (0, 1)):
            raise ValueError('A commitment must be 0, 1, or null')
        if variable not in self.instance.owner:
            raise ValueError('Unknown variable')
        active = self.index if self.index is not None else self.solver
        previous = active.commitments.get(variable)
        active.set_commitment(variable, value)
        if previous != value:
            self.revision += 1
        self.selected = variable
        return self.status()

    def probe(self, variable, value):
        """An additional literal; never overwrite or withdraw a commitment."""
        self._loaded()
        if self.audited is None:
            raise ValueError('The compact probe endpoint requires an audited cut coordinate; select the variable to inspect the generic DP domain')
        probe = {'variable': variable, 'value': value}
        finding, checking = {}, {}
        certificate = find_evidence(self.audited, self.index.commitments, probe, finding)
        verified = check_evidence(self.audited, self.index.commitments, certificate, probe, checking)
        if not verified:
            raise AssertionError('Probe evidence failed checking')
        return {'probe': probe, 'revision': self.revision, 'certificate': certificate,
                'feasible': certificate['feasible'], 'verified': verified,
                'lines': evidence_lines(certificate, len(self.index.commitments)),
                'stats': {'finding': finding, 'checking': checking}}

    def compact_certificate(self):
        self._loaded()
        if self.audited is None:
            raise ValueError('No cut coordinate was certified; export the source recurrence certificate')
        current = self.current_evidence
        bundle = {'kind': 'cut-evidence-bundle-v1',
                  'source': self.instance.to_dict(), 'model': self.audited.to_dict(),
                  'commitments': dict(self.index.commitments), 'revision': self.revision,
                  'certificate': current['certificate'], 'selected': current['selected'],
                  'domain': current['domain'],
                  'selected_tests': [{'value': item['value'], 'certificate': item['certificate']}
                                     for item in current['selected_tests']]}
        checking = {}
        verified = verify_bundle(bundle, checking)
        if not verified:
            raise AssertionError('Cold source checking rejected the exported cut proof')
        bundle.update({'verified': verified, 'checking_stats': checking,
                       'cost_note': 'The dynamic proof is compact. This self-contained export additionally copies the full source and model and audits them in O(N); positive-cut checking reads all c commitments. Run python evidence.py FILE.json to check the export independently.'})
        return bundle

    def _source_solver(self):
        self._loaded()
        rebuilt = False
        if self.index is not None:
            if self.solver is None or self.solver.commitments != self.index.commitments:
                self.solver = Solver(self.instance, self.index.commitments)
                rebuilt = True
        elif self.solver is None:
            self.solver = Solver(self.instance)
            rebuilt = True
        self.source_materialization_stats = {
            'rebuilt_for_current_commitments': rebuilt,
            'local_discovery': dict(self.solver.preprocessing_stats) if rebuilt else None,
            'initial_dp': dict(self.solver.initial_stats) if rebuilt else None,
            'note': 'Reused solver state incurs no new materialization; a rebuilt state pays both local discovery and bulk DP initialization.'}
        return self.solver

    def certificate(self):
        solver = self._source_solver()
        certificate = solver.certificate()
        generation_stats = dict(solver.last_query_stats)
        checking = {}
        verified = verify_certificate(self.instance, solver.commitments, certificate, checking)
        if not verified:
            raise AssertionError('Source certificate failed independent checking')
        ruler_checking = {}
        ruler_verified = verify_ruler(self.instance, self.model, ruler_checking) if self.model is not None else None
        return {'source': self.instance.to_dict(), 'commitments': dict(solver.commitments),
                'certificate': certificate, 'verified': verified, 'checking_stats': checking,
                'materialization_stats': dict(self.source_materialization_stats),
                'generation_stats': generation_stats,
                'ruler_proof': self.model.proof if self.model is not None else None,
                'ruler_verified': ruler_verified, 'ruler_checking_stats': ruler_checking,
                'cost_note': 'Explicit certificate export copies c commitments and materializes/checks O(n) source/message records, for O(n+c) work. Initial commitments are filtered before the two DP passes; export is not part of the logarithmic cut-index update.'}

    def witness(self):
        solver = self._source_solver()
        witness = solver.witness()
        return {'assignment': witness,
                'meaning': 'This is one satisfying assignment. It is not the set of possible completions.' if witness is not None else 'No satisfying assignment survives the current commitments.',
                'stats': solver.last_query_stats,
                'materialization_stats': dict(self.source_materialization_stats),
                'cost_note': 'A full assignment writes every named variable and therefore has linear output cost.'}


def make_handler(application):
    class Handler(BaseHTTPRequestHandler):
        def _origin_allowed(self):
            host = self.headers.get('Host', '')
            valid_hosts = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
            if host not in valid_hosts:
                return False
            origin = self.headers.get('Origin')
            return origin is None or origin in {'http://' + h for h in valid_hosts}

        def _send(self, status, payload, content_type='application/json; charset=utf-8'):
            body = payload.encode('utf-8') if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self._origin_allowed():
                self._send(403, {'error': 'Only the local inspector origin is allowed'})
                return
            path = urlsplit(self.path).path
            try:
                with application.lock:
                    if path == '/':
                        self._send(200, Path(__file__).with_name('viewer.html').read_text(), 'text/html; charset=utf-8')
                    elif path == '/api/cases':
                        self._send(200, [{'id': name, 'label': value[0]} for name, value in CASES.items()])
                    elif path == '/api/certificate':
                        self._send(200, application.certificate())
                    elif path == '/api/evidence':
                        self._send(200, application.compact_certificate())
                    elif path == '/api/witness':
                        self._send(200, application.witness())
                    else:
                        self._send(404, {'error': 'Unknown local route'})
            except (ValueError, KeyError, TypeError) as exc:
                self._send(400, {'error': str(exc)})

        def do_POST(self):
            if not self._origin_allowed() or self.headers.get('Content-Type', '').split(';')[0].strip() != 'application/json':
                self._send(403, {'error': 'Local JSON requests only'})
                return
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if length < 0:
                    raise ValueError('Invalid content length')
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError('Expected a JSON dictionary')
                with application.lock:
                    path = urlsplit(self.path).path
                    if path == '/api/load':
                        raw = CASES[data['case']][1]() if 'case' in data else data['instance']
                        result = application.load(raw)
                    elif path == '/api/select':
                        result = application.select(data['variable'])
                    elif path == '/api/edit':
                        result = application.edit(data['variable'], data['value'])
                    elif path == '/api/probe':
                        result = application.probe(data['variable'], data['value'])
                    else:
                        self._send(404, {'error': 'Unknown local route'})
                        return
                    self._send(200, result)
            except (ValueError, KeyError, TypeError) as exc:
                self._send(400, {'error': str(exc)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), make_handler(Application()))
    print(f'constraint inspector: http://127.0.0.1:{server.server_port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
