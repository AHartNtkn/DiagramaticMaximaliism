# Independent blind holdout author record

## Protocol

This family was authored by the separately dispatched `/root/blind_holdout` agent after the parent had frozen the implementation and public specification. The existing `FREEZE.json` records `created_utc` as `2026-12-02T02:20:00.826078+00:00` and its stage as `FROZEN_BEFORE_HOLDOUT_AUTHOR_DISPATCH`.

The only preexisting parent-work file contents read by this author were `SCHEMA.md` and `FREEZE.json`. The author did not read `engine.py`, `checker.py`, `PROOFS.md`, `make_probes.py`, existing probes, tests, certificates, research notes, or execution results, and did not inspect parent history. The author did not import or execute the engine or checker. No trial execution or feedback-driven revision preceded submission.

The five candidate inputs were derived directly from the declared grammar and exact mathematics below. Python standard-library operations wrote JSON, round-tripped JSON syntax, and checked the stated small rational calculations. The final manifest uses SHA-256 of the exact written input bytes and of the existing freeze-manifest bytes. Each input path was checked for existence before any input was written, and every write used exclusive creation; an existing path would have caused failure. A tool-runtime interruption preceded the successful writes; metadata checks established that none of the six intended input/expectation files existed before retrying. No candidate was rewritten.

`EXPECTED.json` records the independently derived mathematical verdicts. `INPUT_MANIFEST.json` is the submission commitment. The manifest was written after the candidate inputs, this reasoning record, and expectations were final. It precedes any parent evaluation. The author returns only after this commitment has been written. The parent is responsible for checking the unchanged core against the freeze and executing the unchanged inputs on their first attempt.

These records document the session protocol. They are not a cryptographic proof of the author's ignorance or an external attestation of wall-clock chronology. The author hashes `FREEZE.json`; the author does not read the four frozen core files to recompute their contents' hashes.

## 1. Continuous parallelogram theorem and boundary closure

Input: `parallelogram_offset_continuous.json`.

Required verdict: `CERTIFIED_FREE_THEOREM`.

The parameter domain is all pairs of real numbers `(t,u)`. The nominated ambient assumption is `a>0`, and the Gram matrix is `a I`. The points are

- `O=(0,0)`, `U=(t,0)`, `V=(0,u)`;
- `W=U+V-O=(t,u)`;
- `E=(0,1)`, `Z=U+E-O=(t,1)`.

Every coordinate and construction is native affine syntax. The first target is the parallelogram identity

`q(O,W)+q(U,V)-2(q(O,U)+q(O,V))=0`.

Indeed, each of `q(O,W)` and `q(U,V)` equals `a(t^2+u^2)`, and the sum of the two side quadrances equals that same polynomial. The target residual is identically zero. This is a universal algebraic identity between four potentially nonzero geometric measurements, with arbitrary real side parameters.

The second target is

`q(O,Z)=a(1+t^2)>0`.

Its cone decomposition is `a*1^2+a*t^2`. The first summand is strictly positive under the axiom `a>0`; the second is nonnegative. In the declared proof language, the first term has constant square `1` and one strictly positive axiom factor, so it supplies the required strictness witness.

The sole optional assumption is necessary for this conjunction. Without it, `a=0,t=0,u=0` satisfies every retained assumption and gives `q(O,Z)=0`, falsifying strict positivity. Thus the unique inclusion-minimal proving support is `{scale_positive}`, and the minimum cardinality is one. The full-theory witness `a=1` establishes nonvacuity.

Both parameters are cut at zero. The nine canonical cells, in the declared lexicographic order, include all four quadrants, all four open half-axes, and the origin. The profile order is `(parallelogram, orientation, offset_quadrance)`, with exact polynomials `(0,t*u,a(1+t^2))`. The signs are:

| Cell | t sign | u sign | Profile |
|---|---:|---:|---|
| 0 | - | - | `(0,1,1)` |
| 1 | - | 0 | `(0,0,1)` |
| 2 | - | + | `(0,-1,1)` |
| 3 | 0 | - | `(0,0,1)` |
| 4 | 0 | 0 | `(0,0,1)` |
| 5 | 0 | + | `(0,0,1)` |
| 6 | + | - | `(0,-1,1)` |
| 7 | + | 0 | `(0,0,1)` |
| 8 | + | + | `(0,1,1)` |

On an open quadrant, the appropriate sign of `t*u` is the product of two strictly positive cell-bound polynomials. On an axis singleton, the zero coordinate is an equality assumption and annihilates the product. Therefore every profile proof is an exact elementary cone or equality identity.

There are three distinct sign tuples. The zero-orientation fiber is the union of both coordinate axes, including the origin, and is connected: its canonical indices are `{1,3,4,5,7}`. Each positive-orientation quadrant is a separate connected component, and each negative-orientation quadrant is a separate connected component. A connected set joining quadrants with opposite signs of `t` would meet `t=0`, which has a different profile. Consequently the minimum number of connected profile strata is `1+2+2=5`.

## 2. Sound post-hoc display relayed through affine geometry

Input: `affine_sign_relay_plot.json`.

Required verdict: `REJECTED_POST_HOC_PLOT`.

Let `f(t)=t^3-t-1` and `s=sign(f(t))`. The only diagnostic leaf is a lookup with output values `(-5,1,9)` for signs `(-1,0,1)`. Its exact interpolating polynomial is

`L(s)=1+7s+s^2`.

The declared point construction first forms `Seed=(L(s),2)` and `Anchor=(1,2)`, then takes their midpoint. Translating that midpoint from `Anchor` to `O` gives

`Horizontal=((7s+s^2)/2,0)`.

A second translation gives `Tip=((7s+s^2)/2,1)`. With `Vertical=(0,1)`, the displayed orientation is

`orient(O,Tip,Vertical)=(7s+s^2)/2`.

Thus the expanded claim depends only on the reserved answer sign, even though the dependence travels through a midpoint, two translations, and a determinant. The exact three-sign equivalence is:

| s | Orientation | `s>=0` | Orientation `>=0` |
|---:|---:|---|---|
| -1 | -3 | false | false |
| 0 | 0 | true | true |
| 1 | 4 | true | true |

The plot faithfully displays `f(t)>=0`. It derives its geometry from the answer sign and therefore receives the diagnostic verdict rather than native certification. This conclusion neither asserts universal truth of `f(t)>=0` nor relies on whether the cubic's roots are rational.

## 3. Omitted rational collinearity stratum

Input: `collinear_rational_hole.json`.

Required verdict: `REJECTED_INCOMPLETE_STRATA`.

For real `t`, let `O=(0,0)`, `A=(3,2)`, and `B=(3t,4/3)`. The signed double area is

`det(A,B)=4-6t=-6(t-2/3)`.

The target asserts strict positivity of its square:

`(4-6t)^2=36(t-2/3)^2>0`.

The domain has three canonical cells at the rational cut `2/3`; the cover selects only indices `0` and `2`. On the first cell, the exact strict cone identity is `36(2/3-t)(2/3-t)>0`. On the third cell, it is `36(t-2/3)(t-2/3)>0`. Both proofs use two copies of a strictly positive open-bound assumption and a constant square.

At the omitted singleton `t=2/3`, the points are `O=(0,0)`, `A=(3,2)`, `B=(2,4/3)`. They are pairwise distinct, and `B=(2/3)A`, so they are collinear. The target residual is zero and the strict comparison fails. This is a countermodel on the omitted stratum, together with universal proofs on both declared cells, exactly as required for the incomplete-strata verdict.

## 4. Integer rectangle expanding on all four sides

Input: `four_sided_integer_growth.json`.

Required verdict: `CERTIFIED_FREE_THEOREM`.

For each integer `n>=0`, define the half-open lattice rectangle

`R_n=[-n,2n+1) x [-2n,n+2)`.

Its widths are `3n+1` and `3n+2`, so its cardinality is

`F(n)=(3n+1)(3n+2)=9n^2+9n+2`.

The proposed successor is exactly the coordinate substitution `n -> n+1`:

`R_(n+1)=[-n-1,2n+3) x [-2n-2,n+3)`.

The five partition pieces are the old rectangle and four strips:

| Piece | x interval | y interval | Area |
|---|---|---|---|
| Old | `[-n,2n+1)` | `[-2n,n+2)` | `(3n+1)(3n+2)` |
| Left | `[-n-1,-n)` | `[-2n-2,n+3)` | `3n+5` |
| Right | `[2n+1,2n+3)` | `[-2n-2,n+3)` | `6n+10` |
| Bottom | `[-n,2n+1)` | `[-2n-2,-2n)` | `6n+2` |
| Top | `[-n,2n+1)` | `[n+2,n+3)` | `3n+1` |

The complete symbolic endpoint orders are

`-n-1 <= -n <= 2n+1 <= 2n+3`

and

`-2n-2 <= -2n <= n+2 <= n+3`.

Their consecutive differences are respectively `(1,3n+1,2)` and `(2,3n+2,1)`. Each difference is a positive constant or a nonnegative rational linear combination of `n>=0` and a positive constant. Hence all endpoint-order certificates have direct cone identities.

These orders define three x slots and three y slots. The left and right strips each select their full column of three slots. The bottom, old, and top rectangles each select one of the three remaining middle-column slots. Thus all nine successor slots are selected exactly once, with no slot outside the successor selected. Half-open endpoint ownership makes this an exact disjoint lattice partition.

The four added areas sum to `18n+18`. Direct subtraction gives `F(n+1)-F(n)=18n+18`. At `n=0`, the old rectangle is `[0,1) x [0,2)` and has count two, equal to the declared base and `F(0)`. This proves the claimed count by the specified induction rule. There are nine symbolic partition atoms and no optional axioms.

## 5. Coordinate symmetry without metric compatibility

Input: `bilateral_metric_gap.json`.

Required verdict: `REJECTED_INSUFFICIENT_SUBSTRATE`.

The construction uses `A=(-1,0)`, `B=(1,0)`, their affine midpoint `(0,0)`, and `Apex=(0,t)`. The Gram matrix is

`G=[[a,c],[c,b]]`,

with only the two nominated assumptions `a>0` and `b>0`. The target asks for equal quadrances from the apex to the two base endpoints. Exact expansion gives

`q(A,Apex)=a+2ct+bt^2`,

`q(B,Apex)=a-2ct+bt^2`,

and therefore the claim residual is `4ct`.

Choose the rational assignment `a=1`, `b=1`, `c=1/2`, `t=1`. Both nominated assumptions hold, but the two quadrances are three and one, and the residual is two. The Gram matrix is even positive definite: its quadratic form satisfies

`x^2+xy+y^2=(x+y/2)^2+3y^2/4>0`

for every nonzero pair `(x,y)`. Thus this failure does not require an indefinite or degenerate metric. Coordinate symmetry alone does not impose zero cross term. The complete-cover native specification has a full-theory rational countermodel and must receive the insufficient-substrate verdict.

## Submission commitment

The inputs and expectations above were fixed before any implementation result was observed. No certificate is supplied by the author. All mathematical expectations are independent of the bounded search engine's eventual success or failure. A search failure must remain visible as a first-attempt failure or inconclusive result; it must not lead to changing these committed inputs.
