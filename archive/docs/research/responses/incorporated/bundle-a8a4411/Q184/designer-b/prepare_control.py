#!/usr/bin/env python3
"""Freeze a reduced-reader-resource control before one charged replay observation."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    plan = {
        'frozen_utc': datetime.now(timezone.utc).isoformat(),
        'resource_change': 'The reader may retain only the fixed-anchor record sheets for b00 and b01. Remove the two loose probe cards for the pair b02,b03 from the current evidence.',
        'retained_native_evidence': ['initial.records.jsonl', 'test01.records.jsonl', 'second.records.jsonl'],
        'retained_cell_count': 56,
        'removed_native_evidence': 'test02.records.jsonl (two cross-label cells)',
        'inquiry': 'Do equal s(y)=(meet(b01,y),join(b01,y)) pairs support well-defined native meet and join?',
        'two_admissible_continuations': {
            'signature.continuation.chains.json': 'Agrees with all 56 retained cells and all declared laws; the quotient is well-defined.',
            'signature.continuation.forks.json': 'Agrees with all 56 retained cells and all declared laws; the quotient is not well-defined.'
        },
        'distinguishing_extra_observation': {'operation': 'meet', 'args': ['b02', 'b03']},
        'continuation_results': {'chains': 'b02', 'forks': 'b00'},
        'expected_replayed_native_result': 'b00',
        'fresh_discovery_claim': False,
        'historical_disclosure': 'The designer already knows the original native result. This is a controlled loss-and-restoration of reader evidence, not a new blind trial or a new successful prediction.',
        'extra_observation_charge': 'One repeated evaluator request, raising original-source calls from 58 to 59.'
    }
    (ROOT / 'CONTROL_FROZEN.json').write_text(json.dumps(plan, indent=2) + '\n')
    request = plan['distinguishing_extra_observation']
    (ROOT / 'control.requests.json').write_text(json.dumps([request], indent=2) + '\n')
    digest = hashlib.sha256((ROOT / 'CONTROL_FROZEN.json').read_bytes()).hexdigest()
    (ROOT / 'CONTROL_FROZEN.sha256').write_text(digest + '  CONTROL_FROZEN.json\n')
    print(json.dumps({'control_sha256': digest, 'native_calls_this_script': 0}, indent=2))


if __name__ == '__main__':
    main()
