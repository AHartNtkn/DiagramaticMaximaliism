# Independent kernel review

Reviewed `q99/checker.py` against `upload/Q99-request-01.md` and the restrictions in `work/PLAN.md`. This review did not edit the checker, engine, public probes, or main test suite. The root implementer corrected the incidence calculation during review.

Reviewed checker SHA-256 after that correction:

`8075c1ccc8a4335379ac9ed51b50ab1929a751b4bf0a32f5e93076424b6ae6fd`

## Result

No unresolved false acceptance was found in the stated exact polynomial / affine construction / rational grid / integer rectangle fragment. This is a source review with targeted executions, not a machine-checked metatheorem or an unrestricted completeness claim.

### Corrected cell-incidence calculation

The original `connected_profile_count` used Manhattan adjacency of axis-cell indices. That is not the connected-component relation for arbitrary unions of cells. For the canonical decomposition of `[0,1]^2`, label `{(0,0)}` and `(0,1)^2` with profile A and every other cell with profile B. The A union is connected; the B union is connected. Facet adjacency reported three components. Comparing every face/closure incidence reports two.

The corrected implementation was inspected and the regression returned `2`. Qualification: the abstract A/B labeling above is not realizable by continuous polynomial sign observations constant on those cells. It establishes the graph algorithm defect; it is not a forged accepted polynomial-profile certificate.

Runnable reproduction from the delivered project parent:

```python
import runpy
from fractions import Fraction
from types import SimpleNamespace

kernel = runpy.run_path("q99/checker.py")
axis = [
    ("point", Fraction(0), Fraction(0)),
    ("open", Fraction(0), Fraction(1)),
    ("point", Fraction(1), Fraction(1)),
]
cells = [
    {"indexes": (i, j), "bounds": [axis[i], axis[j]]}
    for i in range(3) for j in range(3)
]
profiles = {
    k: ("A",) if cell["indexes"] in ((0, 0), (1, 1)) else ("B",)
    for k, cell in enumerate(cells)
}
count = kernel["connected_profile_count"](SimpleNamespace(cells=cells), profiles)
if count != 2:
    raise SystemExit(f"Incorrect connected-component count: {count}")
print(count)
```

### Necessary scope qualification

`has_geometry` establishes syntactic use of a geometric measurement. It does not establish semantic necessity or a nonzero contribution from that measurement: an observation can add zero times a coordinate measurement to a scalar polynomial. The root implementer agreed to state this limitation and the corresponding general collapse result. The acceptance claim must remain relative to the frozen grammar and fixed arithmetic/affine background.

The integer result's empty optional axiom support is relative to its fixed counting, additivity, and induction background. Its profile list is not a claim that the numerical values or signs of every listed observation remain constant throughout the integer family. The returned result explicitly limits profile-stratum minimization to the real-family fragment.

## Soundness checks

### All legal layouts and cell coverage

Proof targets are polynomials in every declared layout variable and parameter. `check_cone` compares exact polynomial identities; a supplied representative cannot discharge a universal identity. Ambient constraints depend only on layout variables, so the single checked full-theory layout also supplies a legal layout at each parameter-cell representative. The real parameter-domain construction includes finite endpoints, cut points, intervening open intervals, and unbounded tails. Products enumerate every canonical cell.

The full-theory layout witness rules out vacuous certification from inconsistent optional axioms. Every subset of those axioms inherits that witness. Model assignments must specify exactly the declared variables and obey parameter-domain and retained-axiom checks.

### Polynomial proofs and models

Equality multipliers contribute zero under the named equality assumptions. Every cone term has a positive rational coefficient, a square, and products of named nonnegative assumptions. Strictness requires a nonzero constant square with only strictly positive factors. Polynomial equality binds this sum to the actual parsed target.

Countermodels are independently evaluated against the parsed claim after checking the retained assumptions. They instantiate the stated affine plane and declared symmetric bilinear form; the checker does not assume positive definiteness unless the selected specification implies it.

### Support minimality

Each of the `2^k` subsets must have either a proof over every cell or a falsifying model obeying that subset. The checker derives inclusion-minimal and minimum-cardinality supports from the proved masks. It does not infer non-entailment from proof-search failure. A hand-derived Pythagorean envelope supplied all eight classifications and returned exactly `[["orthogonal_axes"]]` with minimum support size `1`.

### Rectangle induction

The parsed claim is tied by polynomial equality to the declared rectangle area minus the proposed closed form. The successor rectangle is checked against substitution `n -> n + 1`. The distinguished old piece must equal the old rectangle, and universal endpoint-order proofs use `n >= start`. Every endpoint is accounted for. The atom multiplicity check verifies a half-open partition of the successor, including absence of overlap and absence of excess pieces. Integral affine endpoints justify lattice counting by width times height. Base, shell increment, and universal closed-form difference are independently checked.

An independently constructed square envelope was accepted by the actual isolated CLI. Eight mutations were rejected:

| Mutation | Checker reason |
|---|---|
| Rebind the claim's right side to zero | Inductive claim must state rectangle count equals the declared closed form |
| Replace successor by the old rectangle | Next rectangle is not the successor of the declared construction |
| Delete the top shell piece | Inductive pieces overlap, leave a gap, or extend outside the successor |
| Duplicate the right shell piece | Inductive pieces overlap, leave a gap, or extend outside the successor |
| Select the right shell as the old piece | Old rectangle is not preserved by identity inclusion |
| Replace `2n+1` by `3n+1` | Claimed increment differs from the geometric shell count |
| Replace base `1` by `0` | False induction base |
| Omit endpoint `n` | Axis omits or invents an endpoint |

## Executed validation

All driver processes used `python3 -I`. The square envelope was also passed through a child `python3 -I q99/checker.py` process on stdin; exit status was `0` and the verdict was `CERTIFIED_FREE_THEOREM`. The hand-derived identity and Pythagorean envelopes used the checker loaded with `runpy.run_path`, avoiding sibling imports and the untrusted engine.

- Accepted a zero-coordinate identity with empty support and one profile class.
- Rejected 42 type mutations at version, support mask, cell index, and profile sign sites: Boolean, null, string, array, record, and floating JSON values.
- Rejected duplicate JSON keys, `NaN`, `Infinity`, decimal and exponential JSON numbers, and trailing text.
- Accepted the hand-derived square induction envelope; rejected the eight mutations above.
- Accepted the hand-derived eight-subset Pythagorean support envelope.
- Rejected a purported countermodel that did not falsify the target.
- Rejected a purported countermodel that violated a retained orthogonality axiom.
- Replayed the corrected face-incidence regression and obtained `2`.
- Parsed the checker AST: zero floating constants, zero `assert` statements, and only standard-library imports. The descriptive `spec["name"]` is validated and echoed, with no dispatch on its value.

No claim is made here about the unfinished engine, final documentation, later blind holdout, or the complete adversarial suite; those are separate validation tasks.
