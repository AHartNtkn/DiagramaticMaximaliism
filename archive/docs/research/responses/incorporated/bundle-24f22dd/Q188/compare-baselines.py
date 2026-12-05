#!/usr/bin/env python3
"""Exact finite comparison, without a timing or usability claim.

Run: python3 compare-baselines.py
The supplied full grammar is Toggle(D), for every subset D of the eight
native membership facts. It can reach every possible native edge set from
every start; its membership meanings and acceptance oracle are explicit.
"""
import importlib.util
import json
from pathlib import Path

root=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('native',root/'verify-native.py')
native=importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(native)

def direct_symbolic_commit(target):
    if not native.is_tree(target):
        raise ValueError('Not a native spanning tree')
    return target

def solver_completions(desired):
    return [s for s in native.TREES if s & desired]

def grammar_search(start,desired,maximum_changes=None):
    programs=[d for d in range(1,native.ALL+1)
              if maximum_changes is None or d.bit_count()<=maximum_changes]
    outcomes=[start ^ d for d in programs
              if native.is_tree(start ^ d) and (start ^ d)&desired]
    return programs,sorted(outcomes)

def support_minimum(start,targets):
    return sorted(y for y in targets
                  if not any((start^z)!=(start^y) and
                             ((start^z)&(start^y))==(start^z)
                             for z in targets))

start=15;desired=128
all_programs,grammar_outcomes=grammar_search(start,desired)
pair_programs,pair_outcomes=grammar_search(start,desired,2)
solver_outcomes=solver_completions(desired)
assert sorted(solver_outcomes)==grammar_outcomes
assert support_minimum(start,grammar_outcomes)==native.minimal_outcomes(start,desired)
assert pair_outcomes==native.minimal_outcomes(start,desired)
for target in solver_outcomes:
    assert direct_symbolic_commit(target)==target
for s in native.TREES:
    for i in range(len(native.EDGES)):
        desired_i=1<<i
        if s&desired_i:continue
        _,outcomes=grammar_search(s,desired_i)
        assert outcomes==sorted(t for t in native.TREES if t&desired_i)
        assert support_minimum(s,outcomes)==native.minimal_outcomes(s,desired_i)
report={
    'status':'PASS',
    'initial_brief':{
      'symbolic_valid_requested_targets':len(solver_outcomes),
      'solver_valid_requested_targets':len(solver_outcomes),
      'full_toggle_grammar_programs':len(all_programs),
      'full_grammar_valid_requested_targets':len(grammar_outcomes),
      'full_grammar_with_same_locality_policy':len(support_minimum(start,grammar_outcomes)),
      'at_most_two_toggle_grammar_programs':len(pair_programs),
      'at_most_two_toggle_valid_requested_targets':len(pair_outcomes),
      'derived_gap_destinations':len(native.minimal_outcomes(start,desired))
    },
    'all_baseline_state_intent_pairs_compared':180,
    'interpretation':'Equal native inputs plus equal locality policy give equal endpoint choices. The gap coordinate and cyclic incidence layout still require derivation or authoring for either method.',
    'not_measured':['execution-speed superiority','human learning','human action time','human error rate','authoring effort population estimate']
}
(root/'baseline-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
