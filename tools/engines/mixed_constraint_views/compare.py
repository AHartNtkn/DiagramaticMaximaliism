#!/usr/bin/env python3
"""Compare the cost of one retained commitment on the same source and prestate."""
import argparse
import json
from pathlib import Path

from adaptive_dp import AdaptiveDP
from build import commitment
from engine import Instance, Solver, discover, verify_certificate as verify_tree_certificate
from evidence import audit_ruler, check_evidence, find_evidence
from path_dp import verify_certificate as verify_path_certificate
from structure import CutIndex, compile_ruler


def compare(raw, setup, edit):
    source = Instance.from_dict(raw)
    compiler_cost = {}
    model = compile_ruler(source, compiler_cost)
    eager = Solver(source)
    adaptive = AdaptiveDP(source)
    solvers = {'eager': eager, adaptive.algorithm: adaptive}
    preprocessing = {'source': source.load_stats, 'local_discovery': discover(source)['stats'],
                     'cut_recognition': compiler_cost}
    initialization = {'eager': eager.initial_stats, 'eager_local_discovery': eager.preprocessing_stats,
                      adaptive.algorithm: adaptive.initial_stats}
    if adaptive.algorithm == 'joint_tree_dp':
        initialization['adaptive_local_discovery'] = adaptive.preprocessing_stats
    if model:
        audit_cost = {}
        audited = audit_ruler(source, model, audit_cost)
        preprocessing['cut_coordinate_audit'] = audit_cost
        index = CutIndex(model)
        solvers['cut'] = index
        initialization['cut'] = {'segment_records': index.storage()['segment_records']}
    reports = {}
    for name, solver in solvers.items():
        solver.set_commitment(*setup)
        setup_cost = dict(solver.last_update_stats)
        before = solver.domain(edit[0])
        probe_cost = dict(solver.last_query_stats)
        if name == 'eager':
            original_masks = {edge: message.mask for edge, message in solver.messages.items()}
        solver.set_commitment(*edit)
        edit_cost = dict(solver.last_update_stats)
        after = solver.domain(edit[0])
        report = {'setup': setup_cost, 'domain_before_edit': before, 'probe': probe_cost,
                  'edit': edit_cost, 'domain_after_edit': after,
                  'final_query': solver.last_query_stats, 'retained': solver.storage()}
        if name == 'eager':
            differences = [message.mask ^ original_masks[edge] for edge, message in solver.messages.items()]
            report['changed_masks'] = sum(value != 0 for value in differences)
            report['changed_feasibility_bits'] = sum(value.bit_count() for value in differences)
        if name != 'cut':
            certificate = solver.certificate()
            certificate_work = dict(solver.last_query_stats)
            checking = {}
            checker = verify_path_certificate if name == 'balanced_joint_path_dp' else verify_tree_certificate
            if not checker(source, solver.commitments, certificate, checking):
                raise ValueError('The DP recurrence failed its source check')
            report['complete_proof'] = {'export': certificate_work, 'checking': checking}
        reports[name] = report
    if len({(r['domain_before_edit'], r['domain_after_edit']) for r in reports.values()}) != 1:
        raise ValueError('The solvers disagree on the attainable bits')
    result = {'commitments': eager.commitments, 'preprocessing_available_to_all': preprocessing,
              'initialization': initialization, 'readers': reports}
    if model:
        finding, checking = {}, {}
        proof = find_evidence(audited, eager.commitments, counters=finding)
        if not check_evidence(audited, eager.commitments, proof, counters=checking):
            raise ValueError('The cut evidence failed the source laws')
        result['common_evidence'] = {'proof': proof, 'finding': finding, 'checking': checking,
                                     'retained': audited.storage()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--setup', required=True, type=commitment, metavar='NAME=BIT')
    parser.add_argument('--edit', required=True, type=commitment, metavar='NAME=BIT')
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.source.read_text()), args.setup, args.edit)
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
