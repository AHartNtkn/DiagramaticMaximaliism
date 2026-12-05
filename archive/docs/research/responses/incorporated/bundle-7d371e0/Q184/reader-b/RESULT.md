# Reader B result: unique factorization and quotient rigidity

## Result

The native semigroup is isomorphic to the semigroup of all nine `3 × 3`
matrix units together with an absorbing zero. Its only nonempty two-sided
ideals are `{b0}` and the whole native set. Its only semigroup congruences
are equality and the universal relation. Consequently, identifying any two
distinct native names in a semigroup quotient identifies all ten names.

This conclusion uses the 44 acquired native records in
`evidence/observations.jsonl` and the declared associativity law in
`evidence/native-schema.json`. Eight records were acquired during this
encounter; the first 36 were already displayed in the delivered initial
artifact. The remaining 56 products are deductions, not acquisitions.
`verify.py` reproduces the complete deduction and the finite checks offline.

## The actual inquiry

The initial image displayed two different three-element fixed sets for
multiplication by `b1`. Right multiplication fixed `b1,b4,b7`; left
multiplication fixed `b1,b2,b3`. The two complete slices at `b0` established
that `b0` is absorbing. The comparison prompted the following question:

> Does multiplication through `b1` give every nonzero element a unique pair
> of factors from those two fixed sets, and can that factorization determine
> all products, ideals, and congruences?

The question was selected by the reader, after inspecting the initial PNG.
No native target question was supplied. Before selecting it, I recorded my
prior recognition of inverse semigroups and matrix units. No external
lookup was used. My actual chronological record is `chronology.md`; the
instrument's timestamped annotations retain the observations and predictions
before their tests.

## Observation → question → action → test → result

All times below are UTC on 2026-12-05, taken from the delivered action log.

| Stage | Available action and reason | Retained evidence | Native cost |
| --- | --- | --- | ---: |
| Initial observation, before question | Inspect the delivered image and compare the two ordered argument positions at `b1` | Initial frame 0001; observation at 18:28:16; frames 0002–0003 record observation and recognition | Initial 36 |
| Inquiry and candidate, 18:29:33–34 | Annotate the unique-factorization question, a three-way matching prediction, and failure criteria | Frames 0004–0005 | 0 |
| First unresolved composition | Change a column to right multiplication by `b4`; copy `b1*b2=b2`; follow its result into argument 1 of `b2*b4=?` | Frames 0006–0008; frame 0008 inspected before acquisition | 0 |
| First test, 18:29:43 | `observe-follow b2_then_b4` | Frame 0009: `b2*b4=b1` | 1 |
| Return calculations and second prediction, 18:30:30–33 | Copy `b2*b4=b1` and `b4*b1=b4`; trace the result `b1` into the two complete return records; annotate seven remaining factor predictions | Frames 0010–0014 | 0 |
| Direct comparison of the relevant factor slices | Change the four views to the `b4,b7` columns and rows; highlight inputs `b2,b3` | Frames 0015–0021 | 0 |
| Second test, 18:30:37 | Submit `factor-probes.json` through `observe-file` | Frame 0022: all seven predicted matching and factor conditions hold | 7 |
| Algebraic and finite-check prediction, 18:31:38 | Annotate the full multiplication rule, three unqueried products, and ideal/congruence counts before running `verify.py` | Frame 0024; `evidence/before-proof-check.png` | 0 |
| Exact proof check | Derive all 100 products from acquired equalities and associativity; check the declared laws, all 1,023 nonempty subsets, and all 45 generated pair congruences | `verification-result.json`: `PASS`; frames 0025–0026 retain the conclusion | 0 |

All 26 session frames and their state/evidence snapshots remain at their
original paths in `../instrument-b/session/frames`. Selected pivotal PNGs
are also copied into `evidence`. Earlier states and the initial artifact were
not edited. The instrument's final `verify` command reported: “Verified
frozen author files and 26 frame observation snapshots.”

## Complete proof

Write `x*y` for the native operation `compose(x,y)`, in that exact argument
order. Set `0=b0`, `e=b1`, and

\[
(u_1,u_2,u_3)=(b1,b4,b7),\qquad
(v_1,v_2,v_3)=(b1,b2,b3).
\]

The indices in this notation are assigned after inspecting the acquired
matching records. They are not interpretations of the digits in native
names. They also do not denote the instrument's view identifiers.

The initial records give `u_i*e=u_i`, `e*v_j=v_j`, and two-sided absorption
by `0`. The acquired factor values are:

| `u_i*v_j` | `v1=b1` | `v2=b2` | `v3=b3` |
| --- | --- | --- | --- |
| `u1=b1` | `b1` | `b2` | `b3` |
| `u2=b4` | `b4` | `b5` | `b6` |
| `u3=b7` | `b7` | `b8` | `b9` |

All nine results are distinct and exhaust the nonzero native names. Thus
the function

\[
E:\{1,2,3\}^2\longrightarrow S\setminus\{0\},
\qquad E(i,j)=u_i*v_j
\]

is a bijection. This proves the requested existence and uniqueness of the
factorization, using literal native equalities alone.

The acquired reverse products are:

| `v_j*u_k` | `u1=b1` | `u2=b4` | `u3=b7` |
| --- | --- | --- | --- |
| `v1=b1` | `b1` | `b0` | `b0` |
| `v2=b2` | `b0` | `b1` | `b0` |
| `v3=b3` | `b0` | `b0` | `b1` |

Therefore `v_j*u_k=e` when `j=k`, and `0` otherwise. For arbitrary
`i,j,k,l`, associativity gives

\[
\begin{aligned}
E(i,j)*E(k,l)
  &=(u_i*v_j)*(u_k*v_l)\\
  &=u_i*(v_j*u_k)*v_l\\
  &=\begin{cases}
      u_i*e*v_l=E(i,l),&j=k,\\
      u_i*0*v_l=0,&j\ne k.
    \end{cases}
\end{aligned}
\]

Together with absorption, this determines every native product. It is the
matrix-unit multiplication law. The proof needs associativity and the
acquired equalities; it does not require an inverse-semigroup classification
theorem. The other declared laws serve as independently checked consistency
conditions for the resulting complete table.

### Two-sided ideals

A two-sided ideal is a nonempty subset `I` such that `S*I` and `I*S` are
subsets of `I`. The set `{0}` and the full set `S` satisfy this definition.
Suppose `I` has a nonzero member `E(i,j)`. For every `p,q` in `{1,2,3}`,

\[
E(p,i)*E(i,j)*E(j,q)=E(p,q).
\]

Closure of `I` under multiplication on both sides therefore puts all nine
nonzero names in `I`. Multiplication by `0` puts `0` in `I` as well. Hence
`I=S`. If `I` has no nonzero member, its nonemptiness gives `I={0}`. This
proves the complete classification. With a convention allowing the empty
ideal, `∅` is the one additional ideal.

### Congruences and quotients

A semigroup congruence `θ` is an equivalence relation preserved by left and
right multiplication. Equality and the universal relation are congruences.
Suppose `θ` relates two distinct names.

First, if `E(i,j) θ 0`, then for arbitrary `p,q`, multiplication on the left
by `E(p,i)` and on the right by `E(j,q)` gives

\[
E(p,q)\mathrel{\theta}0.
\]

Thus every name is equivalent to `0`, so `θ` is universal.

Second, suppose `E(i,j) θ E(k,l)` with `(i,j)≠(k,l)`. Multiply on the left
by `E(i,i)` and on the right by `E(j,j)`. The first side remains `E(i,j)`.
The second side is nonzero only when `i=k` and `l=j`, which would make the
two original names equal. Hence the second side is `0`. The first case now
forces `θ` to be universal. These two cases cover every identification of
distinct native names, proving that there are exactly two congruences.

### Additional direct consequences and a counterexample

The idempotents are exactly `b0,b1,b5,b9`, since `E(i,j)^2=E(i,j)` exactly
when `i=j`; every other nonzero square is `0`. The generalized inverse of
`E(i,j)` is `E(j,i)`. Indeed, the first generalized-inverse equation for a
nonzero `E(k,l)` can hold only when `k=j` and `l=i`, and these indices also
satisfy the second equation. The generalized inverse of `0` is `0` because
`y*0*y=y` forces `y=0`.

There is no identity: for a candidate `E(i,j)` to act as a left identity on
all three diagonal elements, its second index would have to equal all three
different indices. The zero cannot be an identity either.

The observed records `b2*b4=b1` and `b4*b2=b5` are a direct counterexample to
commutativity. The unqueried products predicted before the offline check
were deduced as `b6*b8=b5`, `b8*b6=b9`, and `b6*b6=b0`. They remain
unobserved native cells in the delivered instrument.

## Reproduction and exact-check scope

Run from any working directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/reader-b/verify.py
```

After moving this directory, run `python verify.py` from its new location.
The program requires only Python's standard library and the three supplied
files `evidence/native-schema.json`, `evidence/observations.jsonl`, and
`evidence/access-status.json`. It uses no network, evaluator calls, instrument
imports, private tables, or other investigation. It does not parse native
subscripts as coordinates: it derives the fixed sets and matches them using
the acquired equalities.

The program constructs each deduced cell by reassociating its two acquired
factorizations, evaluating their acquired middle product, and evaluating
the remaining acquired products. It exports those premises for every cell
to `derivation-certificate.json`. It then checks all 44 acquired equalities
against the deduced table, all 1,000 associativity triples, the absorbing-zero
equations, the cubic law, and uniqueness of every generalized inverse.

For ideals it examines all `2^10−1=1,023` nonempty subsets. For congruences
it starts with each of the `10*9/2=45` distinct unordered pairs and repeatedly
adds every equivalence forced by multiplication on either side. All 45
closures have one equivalence class. Every nonidentity congruence relates
some distinct pair; therefore this is a complete finite check of the claim.
The joins and their multiplicative reasons are exported to
`congruence-certificates.json`.

Outputs are `derived-table.json`, `derivation-certificate.json`,
`congruence-certificates.json`, and `verification-result.json`. The full table
is explicitly marked as a deduction. Re-running the verifier overwrites
only these reader-produced outputs.

## Access, authorship, and limitations

| Item | Count or status |
| --- | --- |
| Role and source | `reader_b`, source `B` only |
| Initial native requests | 36 |
| Reader native requests | 8: one traced destination, then seven explicit cells |
| Total charged requests | 44 of 256 |
| Remaining allowance | 212 |
| Distinct acquired native cells | 44 |
| Repeated requests, native errors, direct evaluator calls, role resets | 0 each |
| Observation actions served from the cache | 0 |
| Products inferred rather than acquired | 56 |
| Textual, online, or cached mathematical lookup | None |
| Frozen author code changes | None; final integrity verification passed |

The author supplied the literal operation interface, initial acquisition,
ordered-argument panels, common name order, colors, full-record copies,
identity traces, highlighting, acquisition commands, annotation history,
and retained figures. Juxtaposing the two `b1` panels contributed the
concrete fixed sets that motivated the inquiry. The traces helped maintain
argument identity through the inverse calculations; they did not apply
associativity or prove those calculations.

I supplied the question, specialist recognition, factor and coordinate
notation, probe choices, deductions, classification proofs, and verification
program. The two small coordinate tables in this document are my additional
mathematical notation, not a pre-delivered diagram type. I supplied no new
renderer and made no change to the author instrument.

No native action failed, and no recorded mathematical prediction was false.
A nonfatal documentation discrepancy was observed: `export-copies` saved and
logged its JSONL output but did not generate a new frame, although the
README broadly states that material actions produce SVG/PNG output. Its
displayed copies were unchanged; a later explicit `render` retained the
final state. No repair of the frozen code was attempted. All essential
actions used by the inquiry worked.

The selected inquiry is complete under the public declared laws. The record
does not claim that the eight additional observations were information-
theoretically necessary, nor that failed-certificate alternatives were
consistent with every initial law. It establishes a concrete acquisition
and proof path, with its actual predictions and cost.
