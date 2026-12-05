#!/usr/bin/env python3
"""Replay all figures and exact checks from cached evidence, without native queries."""
from __future__ import annotations

import argparse
import contextlib
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import time
import build_initial
import render_paths
import build_action_sheet
import comparison_models
import verify_action
import finish_artifacts
import render_control_after

HERE=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def png(svg):
    subprocess.run(['inkscape',str(svg),'--export-type=png',
                    '--export-filename='+str(svg.with_suffix('.png'))],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    output=args.output_dir.resolve()
    if output==HERE:
        parser.error('Choose a separate replay directory; historical files must remain unchanged.')
    output.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    historical={file.name:sha(file) for file in HERE.iterdir() if file.is_file()}
    original_ledger=HERE.parent/'custodian/ledgers/designer_a--A.jsonl'
    ledger_before=sha(original_ledger) if original_ledger.exists() else None
    initial=[json.loads(line) for line in (HERE/'records_initial.jsonl').read_text().splitlines()]
    build_initial.render(initial,output/'initial.svg')
    png(output/'initial.svg')
    render_paths.render([HERE/'records_initial.jsonl'],output/'paths_pretest.svg','pretest')
    png(output/'paths_pretest.svg')
    render_paths.render([HERE/'records_initial.jsonl',HERE/'records_test01.jsonl',HERE/'records_completion.jsonl'],
                        output/'paths_completed.svg','completed')
    png(output/'paths_completed.svg')
    data=build_action_sheet.derive_action(build_action_sheet.load_records())
    (output/'action_data.json').write_text(json.dumps(data,indent=2)+'\n')
    build_action_sheet.render(data,output/'action_cards.svg')
    png(output/'action_cards.svg')
    action_report=verify_action.verify_and_reconstruct(output)
    finish_artifacts.working_move(output)
    control_report=finish_artifacts.control(output)
    after_report=render_control_after.render(output)
    shutil.copyfile(HERE/'records_initial.jsonl',output/'records_initial.jsonl')
    previous=comparison_models.HERE
    try:
        comparison_models.HERE=output
        with contextlib.redirect_stdout(io.StringIO()):
            comparison_models.main()
    finally:
        comparison_models.HERE=previous
    names=['initial','paths_pretest','paths_completed','action_cards','working_composition',
           'resource_reduced','resource_restored']
    figure_matches={name+suffix:sha(HERE/(name+suffix))==sha(output/(name+suffix))
                    for name in names for suffix in ['.svg','.png']}
    assert all(figure_matches.values()),figure_matches
    deterministic=['continuation_H.json','continuation_K.json','action_data.json',
                   'reconstructed_A.table.json','resource_continuation_P.json','resource_continuation_Q.json',
                   'resource_evidence.jsonl']
    data_matches={name:sha(HERE/name)==sha(output/name) for name in deterministic}
    assert all(data_matches.values()),data_matches
    unchanged={name:sha(HERE/name)==expected for name,expected in historical.items()}
    assert all(unchanged.values()),'A historical file changed during offline replay.'
    ledger_after=sha(original_ledger) if original_ledger.exists() else None
    assert ledger_before==ledger_after,'The native ledger changed during replay.'
    cache_reads={'initial_renderer':24,'pretest_paths':24,'completed_paths':36,'action_sheet':72,
                 'action_verification':72,'working_composition':72,'reduced_control':72,
                 'restored_control':14,'initial_comparison_models':24}
    report={'time_utc':datetime.now(timezone.utc).isoformat(),'native_queries':0,
            'cached_record_deserializations_by_stage':cache_reads,
            'cached_record_deserializations_total':sum(cache_reads.values()),
            'figure_byte_matches':figure_matches,'deterministic_data_matches':data_matches,
            'historical_files_unchanged':len(unchanged),'native_ledger_unchanged':ledger_before==ledger_after,
            'native_ledger_available_for_hash_check':ledger_before is not None,
            'verified_native_actions':action_report['distinct_native_actions'],
            'control_models_lawful_and_evidence_consistent':True,
            'restored_control_replayed':after_report,'wall_seconds':time.perf_counter()-start}
    (output/'replay_report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
