# Independent affine-engine audit

## Status and scope

**PASS for the declared affine existential scope.** The final audited engine hash is `c6d878b49944339bbb47ad6657a8da958ff2a24f44245b9c1e0ccb0a32f487c0`. The final independent run passed all 98 recorded checks, with zero required failures. No mathematical projection, certificate-completeness, or reverse-lifting error was found.

The original engine hash was `b318524c2948cd1f1eea0fad52f9a36aebb2126859d6eaea4841ce3a2e9df250`. The first run found seven accepted inputs outside the documented expression grammar and reported them before the independent designer received any trial. The engine author repaired the parser and two nonoperative structural-type checks. The final rerun rejects all seven grammar examples and the previously accepted structural-type substitutions. `ENGINE.md` now also states precisely which informational prose the verifier does not certify.

The audit read only `DISCOVERY-GUIDE-FROZEN.md`, `ENGINE.md`, and `inspect_affine.py`. It did not read, select, construct, or change an independent trial source. All executed models are synthetic algorithm controls. The engine was not edited by this auditor.

The complete executable evidence is `../engine_independent_audit.py`; the original run is `engine-independent-audit-before-repair.json`. The current rerunnable output is `engine-independent-audit.json`.

```bash
python3 Q187-03/engine_independent_audit.py \
  --output Q187-03/evidence/engine-independent-audit.json
python3 Q187-03/inspect_affine.py --self-test
```

The harness hashes the engine before and after its run and rejects a concurrent engine change.

## Grammar defect and completed repair

The documented formulas admit declared ASCII identifiers, exact decimal numbers, rational division, unary signs, addition, subtraction, affine multiplication, and parentheses. Python's expression parser admitted additional syntax before the repair:

| Accepted input | Declared quantity | Engine interpretation |
|---|---|---|
| `x # + 1 <= 0` | `x` | `x <= 0` |
| `x <= 0 # + 1` | `x` | `x <= 0` |
| `ｘ <= 0` | ASCII `x` | ASCII `x <= 0` |
| `K <= 0` | ASCII `K` | ASCII `K <= 0` |
| `𝑥 <= 0` | ASCII `x` | ASCII `x <= 0` |
| `x` followed by backslash/newline, then `+1 <= 0` | `x` | `x+1 <= 0` |
| U+00A0 surrounding `x`, followed by `<= 0` | `x` | ASCII `x <= 0` |

The comment examples discard arithmetic text. The Unicode examples identify an undeclared spelling with a declared identifier. These are grammar-boundary defects; they do not exhibit an incorrect Fourier–Motzkin projection for an input within the stated grammar.

The completed repair is a lexical character check before both `.strip()` and `ast.parse`, rejecting all characters outside ASCII letters, digits, underscore, arithmetic symbols, parentheses, decimal point, and explicitly permitted ASCII whitespace. The existing AST whitelist, exact literal check, declared-name check, and affine-product/divisor checks remain. The final independent run confirms rejection of all seven examples and 23 other unsupported forms.

## Source to normalized rows

For a literal native clause, `parse` calculates the affine difference of its left and right sides. A `<=` clause retains that difference; a `>=` clause multiplies it by `-1`; an equality records both orientations. The affine constant moves to the right side. `primitive` multiplies all coefficients and the bound by a strictly positive rational, so normalization preserves the direction of each inequality. This is the normalization required in frozen-guide §3.

The native formula's exact numeric spelling reaches `Fraction` directly. The AST's binary floating-point value is not used as a coefficient. Seven hand-calculated expression controls test decimal cancellation, rational division, unary signs, computed constant factors and divisors, scientific decimal notation, and zero factors. The independent random tests compare 235 normalized rows with separately retained rational coefficients, including both inequality directions and signed equalities. They check positive proportionality and the reported source multiplier.

This does not replace the designer's source-to-formula clause audit. Units, quantifier roles, native assumptions, and the fidelity of a prose transcription are external obligations under frozen-guide §2. The executable supports the submitted affine formula and explicit role partition.

## Inspection necessity and sufficiency

At a stage eliminating `z`, write a lower row as `a_L z + r_L <= b_L`, with `a_L < 0`, and an upper row as `a_U z + r_U <= b_U`, with `a_U > 0`. Positive multiplication by `-1/a_L` and `1/a_U`, followed by addition, produces the condition that the lower bound is at most the upper bound. The constructor performs that calculation for every lower/upper pair and retains every row whose coefficient of `z` is zero.

Every generated row has nonnegative weights over normalized native rows. Adding those weighted rows proves necessity. The verifier checks the weighted equation in every coefficient, including the bound. It independently reconstructs the expected normalized stage rows by cross multiplication, and checks all sign inventories, all carried rows, every pair descriptor, and the first derivation retained for each resulting row. The final inspection list must equal the final stage rows restricted to the varying quantities.

For sufficiency, fix the surviving quantities. The zero-coefficient rows hold by the projected conjunction. If lower bounds exist, their finite maximum is an admissible choice because every lower bound is at most every upper bound. If there are no lower bounds but upper bounds exist, their finite minimum is admissible. If neither exists, zero is admissible. Reversing all stages supplies values for every existential quantity. Earlier eliminated coefficients are zero in the stage being lifted, so all remaining nonzero terms refer to quantities already assigned. This is frozen-guide §4's bound-selection proof.

The proof concerns every real purpose tuple. For rational purpose tuples, all arithmetic and every selected finite maximum/minimum are rational. The executable query interface accepts exact rational values and returns rational witnesses. Rejecting `sqrt(2)` as an input string does not narrow the theorem to rational purpose tuples; it limits the numerical query interface. The executable does not decide arbitrary real values from finite decimal approximations.

## Duplicate, empty, and degenerate cases

Positive normalization preserves signs; a row and its negative are distinct unless both are the all-zero row. Rows are merged only when their full coefficient-and-bound vectors agree after positive scaling. Thus `u <= 1` and `-u <= -1` remain separate. All normalized native rows remain available, including duplicate sources; all stage candidates remain available even when several produce the same retained row. A removed duplicate pair record is rejected by the verifier.

Constant rows are retained. A negative constant bound rejects every tuple; a positive or zero constant bound is harmless. Removing a hidden quantity with only lower bounds or only upper bounds introduces no artificial opposite bound. An irrelevant hidden quantity has only zero coefficients and is lifted to zero. With no constraints, all purpose tuples pass and all existential quantities are assigned zero. With no existential quantities, the final tests are the normalized native inequalities. With no purpose quantities, the conjunction decides existence and the reverse lift constructs an entire native assignment when feasible.

The 17 fixed semantic controls cover these cases, opposite inequality signs, exact boundaries, positive duplicate rows, contradictory equalities, irrelevant variables, one-sided cascades, and a projected point and line.

## Independent feasibility comparator

The independent comparator does not pair inequalities or call the engine's elimination, vertex comparator, parser, or normalization routines. For fixed rational purpose values, it takes separately retained coefficients for `A x <= b` and solves

```text
[A, -A, I] z = b,  z >= 0,
x_j = z_j - z_(d+j).
```

The identity columns give this matrix full row rank. If a nonnegative solution has dependent columns in its positive support, move along a nonzero column dependence until at least one positive coefficient becomes zero, preserving all nonnegativity and the right-hand side. Repeating produces an independent support. Extend that support to a basis; the added coefficients are zero. Enumerating bases and solving each square system with exact rational Gaussian elimination therefore decides feasibility, including systems with unbounded feasible sets or no vertices in the native `x` coordinates.

With seed `1870309`, the audit generated 72 models and compared five exact purpose tuples per model: 360 decisions, consisting of 181 feasible and 179 infeasible queries. Every returned witness was substituted into the separately retained native coefficient records. Every rejected answer was checked by reconstructing its nonnegative native combination, verifying cancellation of all existential coefficients, and confirming a strictly negative residual. All comparisons passed on both the original and corrected engines.

These finite checks support the implementation review; the all-real guarantee rests on the stage proof above.

## Certificate omission and tampering checks

All 23 required certificate mutations were rejected. The mutations remove an early or late stage, reverse stages, remove zero carries or lower/upper comparisons, remove a duplicate comparison while retaining its result, remove sign inventories, remove initial or projected rows, omit a final inspection, change source direction, change proof weights, introduce floating-point or Boolean equation coefficients, alter structural counts or stage indices, and change the embedded native formula or purpose order.

`verify(original_native_input, certificate)` binds verification to the separately supplied input. A coherently regenerated certificate for a changed native input is rejected when checked against the original input. `query(certificate, point)` instead verifies against `certificate["native"]`; it answers the instance recorded in that certificate. It cannot establish the fidelity of that instance to an independently held source without the external source-to-formula audit and source commitment. This distinction does not affect the mathematical validity of either certificate.

The original verifier admitted nonoperative structural-type substitutions: `before_row_count=True` or `1.0` could compare equal to expected integer `1`, and a floating-point provenance index could compare equal to an integer index. The corrected verifier rejects all three substitutions. A modified explanatory `guarantee` string remains unchecked, as `ENGINE.md` now explicitly states. That text does not change projected rows, required comparisons, native equations, or answers. The audit records this observation separately from mathematical certificate failures. A claim that the verifier validates arbitrary explanatory prose would exceed its checks.

The final 98 recorded checks comprise seven exact-parser controls, 30 grammar rejections, 11 input-schema checks, 17 semantic edge cases, the 360-query independent comparison, one large-number check, 23 certificate mutations, one source-binding check, six query-domain rejections, and one schema/prose observation. The independent program's final status has 97 required checks and one informational observation. The shipped self-test also passed on the corrected hash, including 216 bounded-polytope feasibility comparisons, seven grammar regressions, and three structural-type regressions.

## Large coefficients and evidence limits

A 6,001-digit integer literal in an equality produced the exact expected rational witness. A `10^-5000` coefficient and a query separated from its boundary by `10^-5000` were processed exactly. The test verifies arithmetic equality, not a floating approximation. The engine's decimal conversion limit is disabled; available memory, parsing depth, row growth, integer sizes, and execution time still bound physical runs.

Structural counters are not total costs. As `ENGINE.md` states, parsing, bit arithmetic, verification, human formalization, interpretation, drawing, and reader operations require separate accounting. This audit does not evaluate a diagram, page budget, reader performance, independent concept discovery, or historical novelty.
