# Q98 executable review

## Verdict and scope

Four concrete defects were reproduced and sent to the author before freeze. All four fixes are now present in the source by inspection. The root agent independently reran the final stable snapshot: all 13 behavioral tests, all 35 forgery tests, and default replay of all four development inputs passed. The root also verified that the hashes match the author's handoff. No unresolved implementation defect remains from this review.

I found no accepted false feasibility count, invalid dual cover, false Chu equation, or false quotient-factorization verdict in the cases inspected and executed. This is a bounded review result, not a proof that every possible input is handled correctly.

Reviewed directly: `engine.py`, `checker.py`, `SCHEMA.md`, `test_suite.py`, `forgery_suite.py`, all four development input JSON files, and `development/build_probes.py`, against `upload/Q98-request-01.md`. I read the relevant scope/bridge statements in `PROOFS.md`; its mathematical audit is a separate task. I did not modify anything under `q98/`, create a holdout, or inspect a holdout.

Final source hashes supplied by the author and confirmed by the root's gate:

| File | SHA-256 |
|---|---|
| `engine.py` | `c158a12c237f816190749e1336881656a9ccfbf7a074282be6dbd6621db92c7d` |
| `checker.py` | `bb47a17db0793d12bb42fb84ab6894d459c1c530ee637921b01fe9a7c0c2aa9c` |
| `SCHEMA.md` | `465b851511fbd4cb0a446bab66d80046158715a4e43c9b0a1f6aa6200d06cf18` |

## Reproduced findings

### 1. Valid singleton-variable tasks exceeded the checker's Python recursion limit

**Location:** `checker.py:assignments`.

A task with 1,100 distinct variables, each with domain `[0]`, has exactly one candidate. The engine generated its receipt successfully. The checker rejected it with `REJECT: maximum recursion depth exceeded` because it used one recursive generator frame per variable. The declared bound was on the Cartesian candidate count, not variable count; this input was within that bound.

**Impact:** completeness failure and generator/verifier disagreement for a valid input.

**Fix present:** iterative odometer enumeration. `test_long_singleton_variable_family_is_not_truncated` uses 1,500 singleton variables.

### 2. Computed observations could produce receipts forbidden by the numeric schema

**Locations:** `engine.py:encode`, `checker.py:out`, numeric encoding paragraph in `SCHEMA.md`.

The closed observation `["mul", 2**1023, 2]` uses legal 1024-bit input integers but evaluates to a 1025-bit integer. The engine returned success and wrote that result. The checker's receipt loader then rejected it with `REJECT: integer required`.

**Impact:** a successful generator invocation could emit an unverifiable receipt. This did not cause a false accepted checker verdict.

**Fix present:** both scalar encoders check numerator and denominator bounds. The schema now explicitly applies the 1024-bit bound to encoded observations; intermediate exact arithmetic may exceed it. `test_computed_receipt_number_overflow_is_rejected_before_emission` verifies rejection before receipt creation.

### 3. Explicit null reading arrows silently removed the engine's section condition

**Location:** `engine.py:solve` before `hom_tests`.

For a singleton structure `S`, the hom task `{"id":"t","source":"S","target":"S","over":null}` was accepted by the engine. `raw.get("over")` returned `None`, and `hom_tests` interpreted that as absence of the option. The checker correctly rejected it with `REJECT: unknown reading arrow` because the key was present.

**Impact:** malformed input weakened the engine's requested constraint set. The independent checker prevented end-to-end acceptance.

**Fix present:** a present `over` field must pass identifier validation. `test_null_reading_arrow_is_not_silently_omitted` covers the distinction between omission and null.

### 4. Empty-candidate profiles bypassed the checker's law-domain bound

**Location:** `checker.py:domains`, called by `Auditor.profile`.

A profile law with 18 binary typed variables has 262,144 assignments, exceeding the 200,000 limit. With `candidates:[]`, the engine rejected it while the checker accepted a correctly shaped receipt giving `candidates:[]`, `level:null`, and `tier:"U"`. The checker only applied the bound when iterating `assignments`; no offered candidate meant no such iteration.

**Impact:** the checker admitted an input outside the declared bounded language. Its U statement about an empty catalogue was still mathematically true; the defect was an admission-contract mismatch, not a false ambient impossibility theorem.

**Fix present:** `Auditor.domains` now checks the domain product eagerly, even when no candidate is evaluated. `test_profile_domain_bound_cannot_hide_behind_empty_candidates` supplies the otherwise correct forged receipt.

## Complete reproduction command

This command writes only to a temporary directory. On the pre-fix versions, it reproduces the four discrepancies. On the fixed versions, the first case must succeed in both executables, cases two and three must be rejected by the engine, and the last case must be rejected by both executables.

```bash
python3 -I - <<'PY'
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

root = Path('/workspace/scratch/8cc08904b196/q98')
singleton = {'id': 'S', 'sorts': {'s': 1}, 'ops': [], 'rels': []}
binary = {'id': 'S', 'sorts': {'s': 2}, 'ops': [], 'rels': []}
cases = {
    'singleton_variables': {
        'version': 'q98-finite-1',
        'tasks': [{'id': 't', 'vars': [
            {'name': 'x' + str(i), 'domain': [0]} for i in range(1100)
        ]}]
    },
    'oversized_observation': {
        'version': 'q98-finite-1',
        'tasks': [{'id': 't'}],
        'quotients': [{'id': 'q', 'states': [
            {'task': 't', 'observation': ['mul', 2**1023, 2]}
        ]}]
    },
    'null_reading': {
        'version': 'q98-finite-1',
        'structures': [singleton],
        'tasks': [{'id': 't', 'source': 'S', 'target': 'S', 'over': None}]
    },
    'empty_candidate_bound': {
        'version': 'q98-finite-1',
        'structures': [binary],
        'profiles': [{
            'id': 'P', 'structure': 'S', 'candidates': [],
            'laws': [{
                'id': 'L', 'sort': 's',
                'vars': [{'name': 'x' + str(i), 'structure': 'S', 'sort': 's'}
                         for i in range(18)],
                'left': ['var', 'x0'], 'right': ['var', 'x0']
            }]
        }]
    }
}

with tempfile.TemporaryDirectory() as temporary:
    folder = Path(temporary)
    for label, data in cases.items():
        source = folder / (label + '.json')
        receipt = folder / (label + '.receipt.json')
        source.write_text(json.dumps(data), encoding='utf-8')
        generated = subprocess.run(
            ['python3', '-I', str(root / 'engine.py'),
             '--input', str(source), '--output', str(receipt)],
            capture_output=True, text=True, timeout=30)
        print(label, 'engine:', generated.returncode,
              (generated.stdout + generated.stderr).strip())
        if label == 'empty_candidate_bound':
            encoded = json.dumps(data, sort_keys=True, separators=(',', ':'),
                                 ensure_ascii=False).encode('utf-8')
            proof = {
                'version': 'q98-receipt-1',
                'input_sha256': hashlib.sha256(encoded).hexdigest(),
                'axioms': {}, 'normalizers': {},
                'profiles': {'P': {'candidates': [], 'level': None, 'tier': 'U'}},
                'tasks': {}, 'polarities': {}, 'transports': {}, 'quotients': {},
                'validated': {'structures': ['S'], 'arrows': [], 'compositions': [],
                              'transport_compositions': [], 'identities': []}
            }
            receipt.write_text(json.dumps(proof), encoding='utf-8')
        if receipt.exists():
            verified = subprocess.run(
                ['python3', '-I', str(root / 'checker.py'),
                 '--input', str(source), '--receipt', str(receipt)],
                capture_output=True, text=True, timeout=30)
            print(label, 'checker:', verified.returncode,
                  (verified.stdout + verified.stderr).strip())
PY
```

## Other verification performed

- Independently ran the then-current 8 behavioral tests and 35 forgery tests; all passed. The four new regressions were added afterward by the author.
- Compared every development input with the corresponding `build_probes.py` function result in memory; all four matched.
- Exercised 142 option/type mutations across tasks, polarities, normalizers, and profile candidates after the null-reading fix; no further generator/checker acceptance asymmetry appeared.
- Replayed 172 small unary-operation/normalizer and incidence/identity-transport cases through separately loaded implementations, including empty row and column families.
- A task with exactly 200,000 candidates passed both isolated CLIs. The 200,001-candidate version was rejected by the engine.
- In a temporary copy, the default checker discovered and verified an adjacent receipt. Removing that receipt caused rejection. A valid temporary freeze manifest passed; changing a frozen file then caused hash rejection before receipt replay.
- The initial default run against the working tree failed while an adjacent receipt still used the earlier root schema. The author regenerated all four receipts, and the root confirmed successful default replay; this transient state is not an additional open defect.

The checker is substantively independent of the engine at the implementation level: it imports no sibling module, evaluates generated homomorphism tests directly instead of importing the engine's expression compiler, checks normalizer distances through rank-ordered dynamic programming instead of the engine's breadth-first search, and computes Galois derivatives with set intersections. It still uses the same stated mathematical definitions, as it must.

## Declined judgments and remaining gate

- I do not certify the intended infinite or geometric meaning of user-supplied finite tables. Those identifications require the stated instantiation bridges.
- I do not interpret finite A/L/E/U minima as minima over omitted algorithms, proofs of geometric locality, or global impossibility. The final schema explicitly restricts them to the supplied normalizer catalogue and declared resource provenance.
- I do not infer native-operation compatibility from an unrelated Chu map. The executable verifies the structures, arrows, and incidence transports actually declared; broader package-transport claims need the corresponding equations.
- I did not perform a new mathematical audit of `PROOFS.md`, establish asymptotic performance guarantees, or exhaust every malformed JSON input.
- I make no claim about an unseen holdout, first-attempt replay, or freeze chronology. Those belong to the subsequent controlled process. SHA-256 equality alone establishes byte identity relative to the supplied digest.

The root's final pre-freeze gate has passed against the stable snapshot above. Freeze before introducing the separate blind instantiation. No further implementation change is requested by this review.
