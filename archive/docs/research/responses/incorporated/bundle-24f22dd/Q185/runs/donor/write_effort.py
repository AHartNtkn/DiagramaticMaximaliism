"""Assemble the ledger from immutable service receipts and explicit reasoning notes."""
import json
from pathlib import Path

out = Path(__file__).resolve().parent
receipts = [json.loads((out / 'submissions' / f'candidate{i}_v0-receipt.json').read_text()) for i in (1, 2)]
selection = json.loads((out / 'selection.json').read_text())
checks = json.loads((out / 'interpretation_checks.json').read_text())
ledger = {
    'mode': 'donor',
    'source_correspondence': {
        'supplied_feature_search': {'generated': 98, 'adaptive_observations': 5, 'retained_accounts': 2,
                                   'performed_by_this_runtime': False},
        'accounts_considered': [
            {'account': 'nonempty simultaneous intersection', 'source_warrant': 'retained donor account plus direct closed-interval proof', 'target_use': 'reader in both submitted candidates'},
            {'account': 'nonempty singleton and pairwise intersections', 'source_warrant': 'retained donor account plus direct closed-interval proof', 'target_use': 'rejected as target bridge; full query gives true although native is false'},
        ],
        'literal_geometry_transfer': {'account': 'closed collinear intervals with simultaneous intersection', 'outcome': 'proved impossible for target pairwise/joint pattern', 'submitted': False},
        'new_source_learning_runs': 0,
        'source_validation_observations_per_submitted_reader': [r['donor_check']['tested'] for r in receipts],
    },
    'target_construction': {
        'initial_candidates': 2, 'revisions': 0, 'submitted_versions': 2,
        'accepted_versions': 2, 'rejected_versions': 0,
        'parameter_sweep': False,
        'internal_reasoning_is_not_a_measured_search_count': True,
        'internal_symbolic_ideas': [
            'Binary parity states as discrete points',
            'Separated perimeter sectors for possible defect positions',
            'Concurrent half-plane restrictions intersected with a broken line',
            'Concave polygon variants',
            'Triangle boundaries and a planar tetrahedral incidence arrangement',
            'Two separated parity-coordinate squares with exact binary corners',
        ],
        'target_specific_expertise': [
            'F2 cycle cancellation and odd defect parity',
            'Quotient by simultaneous bit complementation',
            'Parity-coordinate inverse and interpolation rounding proof',
            'Single-defect witnesses sufficient for every proper conjunction',
            'Planar triangle subdivision with an unfilled outer perimeter',
        ],
        'submissions': [
            {key: r[key] for key in ('candidate_id', 'revision', 'accepted', 'submitted_utc', 'completed_utc',
                                     'candidate_sha256', 'archived_candidate', 'budget', 'native_subsets_checked',
                                     'svg_ordered_queries_checked', 'geometry_ablation')}
            for r in receipts
        ],
        'mechanically_selected_candidate': selection['selected_candidate'],
        'mechanical_selection_score': selection['selection_score'],
        'prose_preferred_candidate_id': 1,
        'prose_preference_reason': 'Exact native membership at all eight parity-coordinate corners and a direct native coordinate map',
        'timing_claim': 'Receipt timestamps record verifier calls only; reasoning and human reader timings were not measured',
    },
    'reader_actions': {
        'generic_reader': ['ge', ['dimension', ['common', 'selected']], 0],
        'fixed_reader_ast_nodes': 5,
        'native_formula_access': False,
        'query_indexed_marks': False,
        'native_assignment_decorations': 0,
        'conceptual_procedure': 'Select owned regions; form their common intersection; decide nonemptiness',
        'sequential_binary_intersections_for_query_of_size_k': 'k-1',
        'full_query_binary_intersections': 3,
        'full_query_emptiness_decisions': 1,
        'counts_are_measured_human_actions': False,
        'optional_witness_extraction': {
            'candidate1': 'Read square and coordinates; round with the selected diagonal; apply parity inverse',
            'candidate2': 'Read a vertex of the selected intersection; apply its single-defect assignment',
        },
    },
    'presentation_inspection': {'own_svgs_rasterized_with_frozen_rasterizer': 2, 'pngs_visually_inspected': 2,
                                'scene_changes_after_inspection': 0},
    'post_construction_interpretation_verification': checks,
    'unresolved_submitted_failures': [],
    'resources_modified': False,
    'external_retrievals': 0,
    'other_run_reads': 0,
    'private_target_reads': 0,
    'subagents_or_agent_messages_during_invocation': 0,
    'claims': {'universal_success': False, 'speed_advantage': False, 'historical_novelty': False,
               'absence_of_relevant_prior_training': False},
}
(out / 'effort.json').write_text(json.dumps(ledger, indent=2) + '\n')
print(json.dumps({'effort_file': str(out / 'effort.json'), 'submitted': ledger['target_construction']['submitted_versions'],
                  'accepted': ledger['target_construction']['accepted_versions'], 'selected_candidate_id': 2}, indent=2))
