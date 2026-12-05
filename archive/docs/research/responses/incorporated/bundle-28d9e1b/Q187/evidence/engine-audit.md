# Independent audit of the finite discovery engine

## Scope and result

This audit examined `discover.py`, `THEOREMS.md`, and the native request
`Q187-request-02.md`. It did not inspect `trial/private` or `trial/designer`.
The frozen discovery engine was not edited. Its SHA-256 during this audit was:

```text
b2a4eafa3b0df1e516d7e29f8bdb74a5e5b509f4edf693f32a3d0fcc44ade75e
```

No material error was found in the stated finite mathematical guarantee:
the greatest observation-preserving action congruence, generated separating
words, minimum deterministic predictive summary, complete enumeration of
action-compatible equivalences, and complete enumeration of nontrivial exact
two-coordinate products up to coordinate renaming and exchange.

One concrete gap was found in the original verifier: it certified the final
mathematical result without certifying the completeness or provenance of the
refinement trace. A separate supplement, `verify_discovery_trace.py`, closes
that gap without changing the frozen discovery engine or the guidance used in
the independent trial.

## Core mathematical checks

1. **Predictive equivalence.** Each refinement signature records the current
   class and every native action's successor class. Consequently a stable
   partition preserves both requested observations and native actions.
   Induction on action-word length proves that each class is observationally
   indistinguishable. The final native separating word for every distinct pair
   proves the converse. These two checks also make `discover.verify`
   independent of the refinement implementation for the final partition.

2. **Word direction and inheritance.** `evaluate` executes printed actions from
   left to right. Prefixing action `a` to an established tail word therefore
   tests that tail on the two `a`-successors. A word established for a pair of
   prior classes is constant on each prior class: this holds initially for
   empty-word observations and is preserved by the refinement signature.
   Reusing such a word for representatives of finer classes is valid.

3. **Minimum summary.** If a deterministic exact summary `h` assigns equal
   values to native states `s` and `t`, every finite action word produces equal
   decoded observations. Thus `h(s) = h(t)` implies `s ≡ t`. The map
   `h(S) → S/≡` given by `h(s) ↦ [s]` is well-defined and surjective.
   This establishes the claimed minimum cardinality. It does not establish
   minimum drawing size or fastest human reading.

4. **Complete compatible-equivalence enumeration.** Merging representatives of
   two current classes has the same closure as merging any pair selected from
   those classes. Hence enumeration over representative pairs omits no
   one-merge extension. Every action-compatible equivalence has a finite path
   from equality obtained by adding its pairs and closing; closure cannot
   introduce a pair outside that target equivalence. The independent Boolean
   relation closure and closure-under-all-extensions check therefore certify
   completeness without trusting the union-find construction.

5. **All exact two-coordinate products.** For partitions `R` and `C`, the
   preimage of coordinate pair `(U,V)` is exactly `U ∩ V`. The implemented
   cardinality and unique-pair tests establish that every intersection is a
   singleton. Action compatibility makes each axis update independent of the
   other coordinate. Conversely the coordinate-equality relations of any
   exact product with independent updates are generated congruences. Restricting
   both axes to more than one value excludes precisely the declared trivial
   products. Joint observation decoding correctly avoids imposing the full
   observation on each coordinate separately.

6. **Degenerate native inputs.** A nonempty state set with no requested
   observations produces one predictive class, including when native actions
   are present. With no actions, the initial observation partition is already
   stable. Boolean and integer observation labels remain distinct. These cases
   are exercised by the executable tests below.

## Material finding: uncertified refinement provenance

On the three-state chain `s0 → s1 → s2 → s2` with observation values `[0,0,1]`,
the native tables force one strict refinement. Nevertheless the original
`discover.verify` accepts both a missing trace and a trace declaring no strict
rounds with false initial and final counts.

The following command reproduces that finding from the package directory:

```sh
python - <<'PY'
from copy import deepcopy
from discover import derive, verify

native = {
    "states": ["s0", "s1", "s2"],
    "actions": {"a": ["s1", "s2", "s2"]},
    "observations": {"o": [0, 0, 1]},
}
result = derive(native)
assert len(result["refinement"]["rounds"]) == 1

missing = deepcopy(result)
missing.pop("refinement")
verify(native, missing)

false = deepcopy(result)
false["refinement"] = {
    "initial_experiment": ["nonexistent"],
    "initial_blocks": 999,
    "rounds": [],
    "stable_blocks": 0,
}
verify(native, false)
print("Original verifier accepts both altered refinement records.")
PY
```

This does not refute the final quotient, minimality, congruence enumeration or
product factorization. It prevents using the original verifier alone as
evidence that the reported discovery sequence and witness dependencies were
complete.

## Separate trace certificate

`audit_trace(native, result)` in `verify_discovery_trace.py` reconstructs the
canonical stage partitions directly from native tables. It requires:

- An empty initial experiment and exact initial and stable class counts.
- Every strict refinement stage, consecutive stage numbers, correct before and
  after counts, and no stages after stability.
- Exactly one record for every newly separated pair of canonical new-class
  representatives.
- Correct source states, old and new class labels, native action, successor
  states, prior class labels, and word-prefix composition.
- A prior word and reading already established for the cited prior class pair.
- Distinct native observation outcomes for every new word.
- Equality between the stable traced partition and the reported final quotient.
- A final separating word for every distinct quotient pair, with that word and
  reading justified by the recorded dependencies and with correct outcomes.

The original trace does not select an initial observation field for each pair.
The supplement therefore admits any empty-word field that separates the pair's
initial classes. After a recorded split, only its recorded word and reading,
and their copies inherited by finer classes, qualify as prior evidence.

The supplementary parser, partition reconstruction and word evaluation do not
call the engine. Its command-line mode additionally runs `discover.verify` to
check the final semantic, congruence and factorization certificate. It does not
certify the engine's counters, elapsed timings, physical rendering or human
reading performance. It expects the final trace format with dependency fields;
it is not a verifier for earlier handoff formats that omitted those fields.

## Executed verification

Run from the package directory:

```sh
python discover.py --self-test
python verify_discovery_trace.py --self-test
python verify_discovery_trace.py NATIVE.json CERTIFICATE.json
```

The last command's two path arguments identify a native model and its generated
certificate; the first two commands need no external fixture files.

The engine's existing self-test passed 40 random native models, 181 native
paired-state comparisons, 40 exhaustive small congruence comparisons, four
independently defined product controls, five certificate mutations, seven
invalid inputs, and explicit typed-label and empty-observation checks.

The supplement passed 30 valid models and rejected 25 trace mutations. Its
self-test separately confirms that the original verifier accepts three
provenance controls rejected by the supplement: a missing trace, a valid
distinguishing tail not previously established, and a valid final distinguishing
word not established by the trace. Thus those tests isolate the added
provenance obligation from final semantic correctness.

## Whether the method preselects the target idea

The inspected method explicitly preselects a family: distinctions needed for
future requested observations, followed by exact two-coordinate products whose
native actions update each coordinate independently. It also preselects the
grid interpretation for a successful product and transition tracing otherwise.
Those are substantial methodological choices, accurately declared in the
theorem document.

Within that family, the engine proposes concrete predicates and partitions
without an input quotient, coordinate, candidate concept name or visual
dictionary. State and operation names affect deterministic ordering; the
search does not branch on their semantic wording. Every compatible equivalence
and every qualifying product is retained, so the first selected factor is not
the only candidate exposed to the reader.

This supports the stated construction-family guarantee. Inspection of the
generic engine alone cannot establish that an independently authored brief was
blind, that a native observation was selected without target knowledge, or that
a reader obtained the intended insight from the delivered figure. Those are
separate trial obligations, which this audit intentionally did not inspect.
