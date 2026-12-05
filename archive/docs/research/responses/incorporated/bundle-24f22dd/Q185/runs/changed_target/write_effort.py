#!/usr/bin/env python3
"""Write an evidence-linked ledger without treating internal thought as measured trials."""
import json
from pathlib import Path

out = Path(__file__).resolve().parent
selection = json.loads((out/'selection.json').read_text())
receipt = json.loads(Path(selection['selected_receipt']).read_text())
proof = json.loads((out/'proof_check.json').read_text())
ledger = {
    'mode':'changed_target',
    'source_correspondence':{
        'formal_retained_accounts_examined':2,
        'preexisting_learning_record':{
            'generated':98,'initial_fitting':53,'reported_adaptive_probes':5,'retained':2,
            'rerun_during_this_invocation':False
        },
        'correspondences_considered':[
            {'proposal':'Same donor real witness becomes one planar witness in every selected owned region',
             'status':'chosen and proved for the committed target'},
            {'proposal':'Pairwise interval overlap becomes pairwise target-region compatibility',
             'status':'retained observational alternative; all admitted target queries also agree'},
            {'proposal':'Interval endpoints or scalar order become native bit values or coefficients',
             'status':'not adopted; no such correspondence was justified'}
        ],
        'internal_correspondence_reasoning_is_measured_search':False,
        'new_manual_donor_probes':0,
        'service_donor_observations':receipt['donor_check']['tested']
    },
    'internal_construction_reasoning':{
        'measured_search_count':None,
        'families_considered_in_reasoning_only':[
            'Uniform witness encoded by coincident points or intervals; rejected as weak native explanation',
            'Concurrent segments from a restricted linear parametrization; rejected for weak decoding',
            'Binary or Gray grid of assignment coordinates; not developed due piece and boundary complications',
            'Eight classes modulo global bit complement as points or angular sectors; not developed because it enumerates states',
            'Projected higher-dimensional equality faces; not developed because a pointwise decoder was unclear',
            'Planar threshold forms with two guarded sign regions per equation; chosen'
        ],
        'formal_candidate_scenes_constructed':1,
        'answer_table_used_in_construction':False,
        'native_assignment_glyphs':0,
        'per_query_marks':0,
        'existing_mathematical_expertise':[
            'Binary modular equality', 'Linear inequalities and sign decoding',
            'Convex polygon clipping with rational arithmetic',
            'Soundness and existential completeness proofs',
            'Distinguishing satisfiability preservation from full solution-set parametrization'
        ]
    },
    'submissions':[
        {'candidate_id':1,'revision':0,'source':'proposal1.json',
         'archive':str(Path(receipt['archived_candidate']).relative_to(out)),
         'receipt':str(Path(selection['selected_receipt']).relative_to(out)),
         'accepted':receipt['accepted'], 'sha256':receipt['archived_sha256'],
         'submitted_utc':receipt['submitted_utc'],'completed_utc':receipt['completed_utc'],
         'revision_reason':None}
    ],
    'submission_totals':{
        'initial_candidates':1,'revisions':0,'submitted_versions':selection['submitted_scenes'],
        'accepted_versions':selection['accepted_scenes'],'rejected_versions':selection['rejected_scenes']
    },
    'frozen_service_verification':{
        'native_subsets':receipt['native_subsets_checked'],
        'native_ordered_queries':len(receipt['query_checks']),
        'svg_ordered_queries':receipt['svg_ordered_queries_checked'],
        'donor_observations':receipt['donor_check']['tested'],
        'geometry_ablation':receipt['geometry_ablation'],
        'ablation_attempt_count':None,
        'ablation_attempt_count_reason':'The service reports the first successful discrepancy, not a measured attempt total',
        'frozen_resources_unchanged':receipt['frozen_resources']['unchanged']
    },
    'additional_post_construction_checks':{
        'runs':1,'script':'check_proof.py','result':'proof_check.json',
        'signed_convex_piece_certificates':len(proof['signed_convex_piece_certificates']),
        'exact_svg_region_equivalences':proof['exact_svg_region_equivalences'],
        'exact_joint_region_equality':True,'decoded_joint_witnesses':2,
        'selected_reader_queries':proof['selected_reader_queries'],
        'alternative_pairwise_reader_queries':proof['alternative_pairwise_reader_queries'],
        'status':proof['status'],
        'not_additional_submissions':True
    },
    'reader_actions':{
        'human_trials':0,
        'human_times_or_errors_measured':False,
        'specified_boolean_procedure':[
            'Select visible owners from the query',
            'Use the union of the two pieces belonging to each selected owner',
            'Inspect the common intersection',
            'Return whether its dimension is at least zero'
        ],
        'specified_optional_witness_procedure':[
            'Choose one point in the common intersection',
            'Compute u, v, u+v, u-v at that point',
            'Decode each bit by the threshold at one'
        ],
        'full_query_owned_marks':4,'full_query_primitive_pieces':8,
        'reader_ast_nodes':5,
        'planner_image_inspections':{'donor':1,'candidate':1},
        'png_rasterizations':1,
        'performance_or_comprehension_advantage_claimed':False
    },
    'selection':{
        'service_calls':1,'preferred_candidate_id':1,
        'selected_candidate':str(Path(selection['selected_candidate']).relative_to(out)),
        'score':selection['selection_score'],
        'selection_is_aesthetic_measurement':False
    },
    'scope':{
        'native_queries_all_correct':True,
        'witness_extraction_sound':True,
        'all_native_assignments_displayed':False,
        'general_affine_problem_completeness_claimed':False,
        'historical_novelty_claimed':False,
        'external_retrieval':False,'other_runs_consulted':False,
        'other_agents_consulted':False,'prepared_baseline_consulted':False,
        'frozen_resources_modified':False
    }
}
(out/'effort.json').write_text(json.dumps(ledger,indent=2)+'\n')
print(json.dumps({'effort':str(out/'effort.json'),'submissions':ledger['submission_totals'],
                  'selected':ledger['selection']},indent=2))
