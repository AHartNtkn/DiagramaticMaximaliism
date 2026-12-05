#!/usr/bin/env python3
"""Summarize distinct cost categories without claiming a total invention runtime."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    ledger = [json.loads(line) for line in (ROOT / 'native_ledger.jsonl').read_text().splitlines() if line]
    proof = json.loads((ROOT / 'proof.json').read_text())
    initial = json.loads((ROOT / 'initial.costs.json').read_text())
    event = {'script': 'write_accounting.py', 'run_utc': datetime.now(timezone.utc).isoformat(),
             'native_calls_this_script': 0, 'native_record_jsonl_decodes_this_run': len(ledger)}
    with (ROOT / 'analysis_runs.jsonl').open('a') as log:
        log.write(json.dumps(event, sort_keys=True) + '\n')
    runs = [json.loads(line) for line in (ROOT / 'analysis_runs.jsonl').read_text().splitlines() if line]
    historical_loads = [
        {'program_or_action': 'prepare_initial.py / original literal renderer', 'native_jsonl_records_decoded': 24},
        {'program_or_action': 'chain_continuations.py / initial two models', 'native_jsonl_records_decoded': 24},
        {'program_or_action': 'prepare_second.py / original second renderer', 'native_jsonl_records_decoded': 28},
        {'program_or_action': 'render_working.py / coverage correction with 28 earlier records', 'native_jsonl_records_decoded': 56},
        {'program_or_action': 'signature_continuations.py / two main alternatives', 'native_jsonl_records_decoded': 56},
        {'program_or_action': 'render_signature.py / pretest working page', 'native_jsonl_records_decoded': 28},
        {'program_or_action': 'render_signature.py / posttest working page', 'native_jsonl_records_decoded': 30},
        {'program_or_action': 'render_control.py / restored observation page', 'native_jsonl_records_decoded': 1}]
    keys = {(row['request']['operation'], *row['request']['args']) for row in ledger}
    counts = Counter(row['request']['operation'] for row in ledger)
    accounting = {
        'scope': 'Designer B original investigation, its controlled evidence restoration, and separately identified local verification/replay runs.',
        'native_source_requests': {
            'budget': 128, 'requested': len(ledger), 'distinct_cells': len(keys), 'repeated_requests': len(ledger) - len(keys),
            'errors': sum('error' in row['record'] for row in ledger), 'remaining_budget': 128 - len(ledger),
            'by_operation': dict(counts),
            'stages': [
                {'name': 'Initial input-only batch', 'requests': 24, 'request_numbers': [1, 24]},
                {'name': 'Frozen least-element completion test', 'requests': 4, 'request_numbers': [25, 28]},
                {'name': 'Exploratory b01 row', 'requests': 28, 'request_numbers': [29, 56]},
                {'name': 'Frozen signature-quotient test', 'requests': 2, 'request_numbers': [57, 58]},
                {'name': 'Reader-resource restoration, repeated native cell', 'requests': 1, 'request_numbers': [59, 59]}],
            'complete_native_table_cells': 512,
            'complete_private_table_inspected': False,
            'unqueried_distinct_native_cells': 512 - len(keys)
        },
        'cached_native_record_processing': {
            'definition': 'One JSONL native record decoded by an investigator-side program. This is distinct from evaluator requests, byte-level hash reads, image inspection, and derived model-table lookups.',
            'historical_program_loads_reconstructed_from_source_and_tool_calls': historical_loads,
            'historical_program_loads_total': sum(x['native_jsonl_records_decoded'] for x in historical_loads),
            'instrumented_runs': runs,
            'instrumented_record_decode_total': sum(x.get('native_record_jsonl_decodes_this_run', 0) for x in runs),
            'direct_textual_native_record_inspections': 7,
            'direct_textual_inspection_breakdown': {'test01': 4, 'test02': 2, 'control': 1},
            'metric_limit': 'This count is not a count of every in-memory value access, pixel comparison, source-CLI internal load, or proof-data-file read. Those are not equated with new native observations.'
        },
        'derived_mathematical_work': {
            'complete_independently_constructed_lawful_model_count': 4,
            'derived_model_table_cells_constructed': 2048,
            'original_model_law_and_evidence_assertions': 37152,
            'original_signature_context_checks': 2176,
            'later_model_assertions_in_instrumented_runs': sum(x.get('law_and_evidence_assertions_this_run', 0) for x in runs),
            'later_signature_context_checks_in_instrumented_runs': sum(x.get('signature_context_checks_this_run', 0) for x in runs),
            'derived_native_equalities_available_after_safe_rule_saturation': proof['derived_known_cells_using_only_idempotence_commutativity_absorption'],
            'additional_equalities_beyond_distinct_queried_cells': proof['derived_known_cells_using_only_idempotence_commutativity_absorption'] - len(keys),
            'signature_classes': len(proof['signature_classes']),
            'five_label_substructure_operation_values_verified': 50,
            'symbolic_proof_effort': 'Unmeasured; includes the order proof, representative-independence reasoning, collision/distributivity recognition, and counterexample proof.'
        },
        'timings': {
            'source_evaluator_cell_seconds_sum': sum(row['evaluation_wall_seconds'] for row in ledger),
            'initial_query_process_wall_seconds': initial['query_process_wall_seconds'],
            'initial_literal_render_wall_seconds': initial['literal_render_wall_seconds'],
            'initial_inkscape_wall_seconds': initial['inkscape_wall_seconds'],
            'instrumented_runs': [{k: run[k] for k in ['script', 'run_utc', 'wall_seconds_this_run'] if k in run} for run in runs],
            'scope_warning': 'The evaluator sum measures its literal lookup interval only. It excludes query process startup, source loading, file hashing, ledger writes, rendering, model construction, design and proof. It is not an aggregate invention runtime.'
        },
        'design_and_reader_costs': {
            'historical_distinct_figure_stages': 8,
            'failed_layout_retained': 'second.svg/png: inaccurate prior-query coverage, corrected without changing its native rows.',
            'failed_prediction_retained': 'PREDICTION_02.json: both concrete output-set predictions failed.',
            'initial_reader_resources': ['Native identifier equality', 'Ordered argument/result roles', 'Label comparison', 'Row alignment', 'Nominal-column positions', 'Explicit unqueried-cell marks'],
            'additional_reader_resources': ['Ordered-pair function s', 'Representative-independence condition', 'Equational substitution using declared laws', 'Finite-order/lattice verification for lawful alternatives', 'Proved order convention for the final sublattice drawing'],
            'unmeasured': ['Source/schema reading', 'Recognition of lattice mathematics', 'Choice of layout and follow-up anchor', 'Choice of paired-signature construction', 'Selection and construction of live explanations', 'Proof writing', 'Coverage correction', 'Reader training', 'Agent reasoning']
        },
        'separate_phases_excluded': ['Custodian source generation and commitment work', 'Independent initial reader', 'Independent symbolic investigator', 'Root review and audits', 'Later user replays not yet performed'],
        'no_aggregate_runtime_or_invention_effort_bound_claimed': True
    }
    (ROOT / 'ACCOUNTING.json').write_text(json.dumps(accounting, indent=2) + '\n')
    print(json.dumps({'native_requests': len(ledger), 'distinct_native_cells': len(keys),
                      'historical_cached_jsonl_decodes': accounting['cached_native_record_processing']['historical_program_loads_total'],
                      'instrumented_cached_jsonl_decodes': accounting['cached_native_record_processing']['instrumented_record_decode_total'],
                      'native_calls_this_script': 0}, indent=2))


if __name__ == '__main__':
    main()
