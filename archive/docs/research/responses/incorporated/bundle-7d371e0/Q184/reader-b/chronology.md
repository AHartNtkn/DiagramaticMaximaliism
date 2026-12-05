# Independent encounter B: chronological mathematical record

## 0. Access and initial inspection

I read `INVITATION.md`, the delivered `instrument-b/README.md`, and
`instrument-b/session/native-schema.json`. I opened
`instrument-b/session/frames/frame-0001.png` before reading any raw native
result file. The `status` command then confirmed 36 observed cells and 36
charged requests under role `reader_b`, with allowance 256.

I have not read another investigation, another instrument, source construction,
private tables or mappings, the request attachment, `DESIGN-METHOD.md`, or
earlier Q184 files. I will use only this instrument's CLI for native access.

## 1. What I first noticed, before selecting a question

Both slices anchored at `b0` send every input to `b0`. Thus the displayed
records already establish that `b0` is absorbing; this is not a conjecture.
The two slices anchored at `b1` are different. Right multiplication by `b1`
fixes exactly `b1,b4,b7` and sends the other seven native names to `b0`.
Left multiplication by `b1` fixes exactly `b1,b2,b3` and sends the other seven
names to `b0`. The sets of fixed nonzero names intersect at `b1`. The equality
`b1*b1=b1` is directly displayed. Here and below `x*y` abbreviates the native
record `compose(x,y)`, preserving argument order.

The visual fact that prompted attention was the comparison of the two `b1`
panels: each has three nonzero horizontal lines, but their printed input names
are different. The fan of lines ending at `b0` made the contrasting fixed sets
easy to identify. Line crossings and name subscripts supplied no mathematical
evidence. I did not interpret those subscripts as coordinates.

### Prior mathematical recognition

From prior knowledge, associativity together with the stipulated unique
two-sided generalized inverse is the signature of an inverse semigroup.
The displayed slices remind me of a semigroup of matrix units with a zero:
symbols `E(i,j)` multiply by matching the second index of the first symbol
with the first index of the second. This is specialist recognition that I add,
not a result calculated by the instrument. No textual, online, or cached
lookup has been used. I will give an elementary proof instead of relying on
the classification theory of inverse semigroups.

I also recall that associativity and `x^3=x^2` imply that every square is
idempotent, since `x^4=x^3=x^2`. This does not by itself identify the operation
table. At this stage I have not decided whether all nine nonzero elements
have the proposed matrix-unit multiplication law.

## 2. Selected inquiry and reader additions

Let `e=b1`, `0=b0`, `U={b1,b4,b7}`, and `V={b1,b2,b3}`, using exactly the
fixed sets displayed in the initial comparison.

**Question.** Can every nonzero native element be written in exactly one way
as `u*v` with `u` in `U` and `v` in `V`, and does a bijective matching of `V`
with `U` then determine every native product by the matrix-unit rule? If so,
what are all the two-sided ideals and semigroup congruences?

The answer matters because an explicit coordinate bijection would replace a
100-cell multiplication table by a three-value index comparison and would
decide whether a nontrivial quotient or proper nonzero two-sided ideal can
simplify the native algebra. The delivered juxtaposition of `v2` and `v4`,
including the varying-argument distinction, supplied `U` and `V`. The
delivered ability to copy a full record and trace its result into an argument
will expose two-stage products without changing their order.

I add the symbols `0,e,U,V`, the factorization question, index coordinates,
associative calculations, elementary ideal/congruence proofs, and an offline
verification program. The instrument supplies none of these deductions. I
will not add a new graphical convention or renderer.

### Candidates and the first prediction, before new native acquisition

The candidate calculation is that the nine products in `U*V` are distinct
and exhaust the nonzero names, while `V*U` is a matching table: each row and
column has exactly one value `e`, and all other entries are `0`. This is a
concrete prediction of both cardinalities and native values. It does not
predict which of `b4,b7` matches `b2`; the subscripts are not evidence for
that choice.

A collision in `U*V`, a zero value there, or a failure of the matching rule in
`V*U` would defeat the proposed certificate. Such a failure would require
revising the classification or checking consistency with the declared laws.
I have not proved that any such failure is consistent with the initial
records and all declared laws; these are failure criteria, not claims of
logical underdetermination. The classification might already follow from
that information, but an explicit native-name coordinate map still requires
either derivation or acquisition.

For the first probe I choose the available composition `b2*b4`: `b2` is the
first displayed non-`e` member of `V`, and `b4` the first displayed non-`e`
member of `U`. I predict its value lies in `{b0,b1}`. This prediction has a
short deduction from the initial records: `e*b2=b2`, `b4*e=b4`, and hence
`e*(b2*b4)*e=b2*b4`; direct inspection of the two complete `e` slices shows
that the only native names fixed by both multiplications are `b0,b1`.
Thus this individual prediction is already entailed; the new record will
identify the matching, not establish that two-value restriction.

## 3. First trace and native result

Frames 0006--0008 replace the `b0` column by the `b4` column, copy the complete
initial record `b1*b2=b2`, and follow its result into argument 1 of the unknown
record `b2*b4=?`. I inspected frame 0008 before requesting that destination.
`observe-follow b2_then_b4` acquired one new cell. Frame 0009 prints
`b2*b4=b1`. Total: 37 requests and 37 distinct observed cells.

This establishes the first nontrivial match. Combined with the already
observed records `b1*b2=b2` and `b4*b1=b4`, associativity gives
`(b2*b4)*b2=b2` and `b4*(b2*b4)=b4`. Thus `b2` and `b4` are generalized
inverses, without acquiring `b4*b2` yet. The return product `p=b4*b2` is
idempotent because `p*p=b4*(b2*b4)*b2=b4*b1*b2=p`. It is nonzero because
`b2*p*b4=(b2*b4)*(b2*b4)=b1`, whereas `b2*b0*b4=b0`.

### Next prediction, recorded before the remaining factor probes

I predict `b3*b7=b1`, `b2*b7=b0`, and `b3*b4=b0`. Together with the initial
records and `b2*b4=b1`, these values would complete the matching table. I
predict that the four products `b4*b2,b4*b3,b7*b2,b7*b3` are precisely the
four distinct names `b5,b6,b8,b9`, in an order not assumed in advance. The
specific product `b4*b2` is already proved to be a nonzero idempotent; its
native name has not yet been identified.

Any different sandwich value or any repeated, zero, or previously used
factor value would change the proposed coordinate certificate. I will
acquire exactly these seven cells. The old zero and `b1` slices remain in
earlier frames; four revised panels will juxtapose the relevant `b4` and
`b7` row and column slices. Unknown records outside the chosen seven remain
unknown in the figure.

## 4. Seven-cell result and final proof-check prediction

Frame 0022 displays the results of `factor-probes.json`:

| Native ordered arguments | Literal result |
| --- | --- |
| `b3,b7` | `b1` |
| `b2,b7` | `b0` |
| `b3,b4` | `b0` |
| `b4,b2` | `b5` |
| `b4,b3` | `b6` |
| `b7,b2` | `b8` |
| `b7,b3` | `b9` |

The prediction is confirmed. Total access is 44 distinct native cells and
44 charged requests, comprising the author's initial 36 and my eight new
requests. The available allowance is 212. No repeats, errors, direct
evaluator requests, cache-based observation commands, or resets have occurred.

I now introduce coordinate names by the observed factor products, not by
native subscripts. Set `(u1,u2,u3)=(b1,b4,b7)` and
`(v1,v2,v3)=(b1,b2,b3)`, where these `u` and `v` indices are mathematical
notation and are unrelated to the instrument's view identifiers.
Define `E(i,j)=ui*vj`. The resulting array is
`[[b1,b2,b3],[b4,b5,b6],[b7,b8,b9]]`. Its row-major numerical appearance is an
observed result, not an assumption used to choose the matching.

**Prediction before the offline proof check.** Associativity and the acquired
factor records will derive a complete table satisfying
`E(i,j)*E(k,l)=E(i,l)` when `j=k` and `b0` otherwise. Every one of the 44
observed cells will agree with that table. In particular, the unobserved
cells `b6*b8`, `b8*b6`, and `b6*b6` are predicted to be `b5`, `b9`, and `b0`.
I predict exactly four idempotents (`b0,b1,b5,b9`), exactly two nonempty
two-sided ideals (`{b0}` and the full set), and exactly two semigroup
congruences (equality and the universal relation).

The offline check will derive all 100 products using only acquired cells
and the declared associativity law, check all acquired equalities, check the
declared laws on that table, enumerate the 1,023 nonempty subsets for the
ideal property, and compute the congruence generated by each of the 45
distinct unordered pairs. A mismatch, a third ideal, or a generated
non-universal congruence will invalidate the corresponding claim. This is
reader-supplied exact finite computation. It makes no native requests and
does not turn unobserved cells into observed records in the instrument.

## 5. Offline check and completion

I copied the 44 acquired literal records and public schema into `evidence`,
exported the three displayed record copies through the delivered action,
and saved the CLI access status. I wrote and ran `verify.py` only after the
proof-check prediction had been annotated in frame 0024. The first run
returned `PASS`: 100 products derived, 44 observed equalities preserved,
1,000 associativity triples checked, all declared laws satisfied, exactly
two nonempty ideals among 1,023 subsets, and a universal generated
congruence for each of 45 distinct unordered pairs. The three unqueried
product predictions also passed. No failed computation was discarded.

The complete elementary proofs and the precise offline verification scope
are in `RESULT.md`. `verification-result.json` and the derivation and
congruence certificates preserve the computational result. Native access
remains at 44, with 212 requests unused.

The conclusion annotation created frame 0025. An explicit final `render`
created frame 0026. `verify` then confirmed the frozen author-file hashes
and all 26 frame observation snapshots. No frozen author code or initial
artifact was edited.

One nonfatal documentation discrepancy is retained: `export-copies`
returned a JSONL path and logged its reason but produced no new figure,
despite the README's broad statement that material actions render figures.
The copied records remained unchanged in the display; the subsequent
explicit render preserved the final figure. This required no code repair.
No essential action failed, and no recorded prediction was false.

