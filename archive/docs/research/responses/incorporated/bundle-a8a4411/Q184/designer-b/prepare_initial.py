#!/usr/bin/env python3
"""Freeze schema-only choices, query initial cells, draw, and hash without viewing values."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import time

from render_records import render


ROOT = Path(__file__).resolve().parent
SOURCES = ROOT.parent / 'sources'


def main() -> None:
    if (ROOT / 'initial.records.jsonl').exists():
        raise SystemExit('Initial records already exist; refusing duplicate charged requests.')
    schema = json.loads((SOURCES / 'schema.json').read_text())['sources']['B']
    (ROOT / 'B.schema.json').write_text(json.dumps(schema, indent=2) + '\n')
    operations = sorted(schema['operations'])
    tuples = {op: list(itertools.product(sorted(schema['elements']), repeat=schema['operations'][op]['arity']))
              for op in operations}
    eligible = {op: tuples[op][:len(tuples[op]) // 2] for op in operations}
    requests = []
    position = 0
    while len(requests) < 24:
        appended = False
        for op in operations:
            if position < len(eligible[op]) and len(requests) < 24:
                requests.append({'operation': op, 'args': list(eligible[op][position])})
                appended = True
        if not appended:
            break
        position += 1
    (ROOT / 'initial.requests.json').write_text(json.dumps(requests, indent=2) + '\n')
    plan = {
        'frozen_utc': datetime.now(timezone.utc).isoformat(),
        'source': 'B', 'role': 'designer_b',
        'schema_knowledge': 'The declared identities are recognized as lattice axioms. This is mathematical prior knowledge. Identifiers are only distinct names; their spelling order has no declared algebraic significance. No native values have been substantively inspected.',
        'input_only_batch_rule': 'For each operation, take the first half of lexicographically ordered native argument tuples. Traverse positions of those lists in round-robin sorted-operation order and stop at 24 total requests.',
        'operation_order': operations, 'requests': requests, 'cell_budget': 128,
        'initial_cells': len(requests),
        'layout': 'Separate panels in sorted-operation order. Native record order follows request order within each operation. Native result identifiers are placed on nominal spelling-order columns. Literal L and R argument roles are printed. A coverage matrix labels every queried pair + and every uninspected pair ?. No algebra, rank, invariant, score, preferred subset, explanation or solver is computed.',
        'pre_view_state': 'Query result files and render output are saved without displaying table values or textual value summaries. First substantive value inspection requires a later PNG view.'
    }
    (ROOT / 'INITIAL_FROZEN.json').write_text(json.dumps(plan, indent=2) + '\n')
    reader = '''# Source B: pre-question reading page

This page accompanies `initial.png` and `initial.svg`. It states no discovered question, proposed answer or source-generation story.

## Native meanings

There are sixteen distinct native identifiers, b00 through b15. There are two total binary operations `meet` and `join`, both from B × B to B. Each is commutative, associative and idempotent. They obey the two absorption identities `meet(x,join(x,y)) = x` and `join(x,meet(x,y)) = x`. Those identities are mathematical information. The identifiers and their spelling order are names, not a supplied algebraic order.

The designer recognizes these as lattice axioms. No lattice diagram or derived partial order has been computed for this sheet. Any later use of recognized mathematics must be identified and justified.

## Reading the sheet

The operation name heads each panel. Every displayed row gives the ordered left and right native arguments, `L` and `R`. The labelled ring gives that operation's native result. The ring's column is determined only by identifier spelling. The same printed identifier always denotes the same element. Two different printed identifiers denote distinct elements. Horizontal lengths and vertical adjacency have no declared algebraic meaning.

The small grids show native input pairs: left arguments label rows and right arguments label columns. `+` means the pair's native result was requested and appears above. `?` means it has not been inspected; it is not an absent relation, zero value, or inferred value.

## How the sheet was selected

For each operation, form lexicographically ordered input tuples and retain the first half. Traverse those lists round-robin in alphabetical operation order and stop after twenty-four requests. This asks `join(b00,b00)` through `join(b00,b11)` and the corresponding twelve `meet` cells. Selection was frozen before values were returned. The investigator's total native-query allowance is 128 cells, counting repeated requests.

## Allowed moves

Copy or juxtapose records; follow identical printed identifiers; trace a finite labelled path; reorder all marks consistently by a stated permutation; add a mark for a suspected equality or difference; request an additional literal native cell. Preserve argument/result roles and identifier equality. Keep uninspected pairs visible as uninspected. To make a physical working sheet, print or copy the native rows; no software is required to compare their labels.

Arithmetic, a new mathematical convention, or a derived feature must be stated as an added reader cost. A visual pattern is initially an observation, not a theorem.

## Independent reading prompt

Inspect the image before reading any literal-record file. Write what exact labelled incidences, repetitions or contrasts you notice. You may propose any question the sheet suggests, or record that it suggests none. Do not assume that another investigator selected a question.
'''
    (ROOT / 'READER_PREQUESTION.md').write_text(reader)
    started = time.perf_counter()
    process = subprocess.run([sys.executable, str(SOURCES / 'query.py'), 'designer_b', 'B',
                              '@' + str(ROOT / 'initial.requests.json'), '--out', str(ROOT / 'initial.records.jsonl')],
                             check=True, capture_output=True, text=True)
    (ROOT / 'initial.query.metadata.json').write_text(process.stdout)
    query_elapsed = time.perf_counter() - started
    started = time.perf_counter()
    render(ROOT / 'B.schema.json', ROOT / 'initial.records.jsonl', ROOT / 'initial.svg',
           'B · literal working sheet before any question')
    render_elapsed = time.perf_counter() - started
    started = time.perf_counter()
    process = subprocess.run(['inkscape', str(ROOT / 'initial.svg'), '--export-type=png',
                              '--export-filename=' + str(ROOT / 'initial.png')],
                             check=True, capture_output=True, text=True)
    (ROOT / 'initial.inkscape.log').write_text(process.stdout + process.stderr)
    png_elapsed = time.perf_counter() - started
    (ROOT / 'initial.costs.json').write_text(json.dumps({
        'native_cells_requested': len(requests), 'cell_budget': 128,
        'query_process_wall_seconds': query_elapsed, 'literal_render_wall_seconds': render_elapsed,
        'inkscape_wall_seconds': png_elapsed,
        'cached_records_read_by_renderer': len(requests),
        'designer_native_values_inspected': 0,
        'designer_human_style_effort': 'Unmeasured; includes schema recognition, batch allocation, drawing choices, code construction and reading the method.',
        'source_generation': 'Separate custodian phase; excluded from these timings.',
        'external_review': 'Separate phase; no review recorded yet.'
    }, indent=2) + '\n')
    selected = ['B.schema.json', 'INITIAL_FROZEN.json', 'initial.requests.json', 'initial.records.jsonl',
                'render_records.py', 'prepare_initial.py', 'READER_PREQUESTION.md',
                'initial.svg', 'initial.png', 'initial.costs.json', 'initial.query.metadata.json', 'initial.inkscape.log']
    manifest = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in selected}
    (ROOT / 'initial.sha256.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'status': 'saved_before_any_value_view', 'root': str(ROOT), 'sha256': manifest}, indent=2))


if __name__ == '__main__':
    main()
