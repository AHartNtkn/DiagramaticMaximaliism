# Exact readback and all-length proof for v1

The authoritative source is the retained `../source/native-data.json`. The source hash in `certificate.json` is checked by `python instrument.py verify`. All statements below are derived from that source and the rational identities checked by the delivered code; no external mathematical reference is required.

## Native recurrence and marks

For a latent start `s`, let `F_s(w)` be the native probability of the finite emitted word `w`. The empty word is `ε`. The complete transition table gives

\[
F_s(\varepsilon)=1,\qquad
F_s(bu)=\sum_t p(s,b,t)F_t(u).
\]

The sum is over target states and adds the probabilities of distinct transition alternatives emitting the same bit. This is the same path-sum semantics as the participant's specification.

Every arrow in `native-transitions.svg` denotes exactly one native `(source, bit, target, probability)` record. A repeated state name denotes a reference to the identical state, not another state. An arrow's fraction is conditional on its source. No probability is encoded by spacing, arrow length, color or placement. Every native record is drawn; zero-probability triples are omitted as specified by the source.

For a start distribution `mu` and a word `w`, the interactive mass display gives the row vector `mu M_w`. Its state entry is the sum of probabilities of all latent paths ending at that state after emitting `w`. The displayed probability is the sum of those entries. The conditional display divides each entry by their sum when the sum is nonzero. The code displays an undefined conditional distribution for a zero-probability prefix. These analysis quantities are not extra observations for the external test.

## A finite invariant span of future columns

Use source state order `s0,...,s9`. Let

\[
V_w=(F_{s_0}(w),\ldots,F_{s_9}(w))^\mathsf{T}.
\]

Then `V_ε = 1` and `V_bu = M_b V_u`. The prefix bit is placed on the **left** of the existing word. This differs from appending a bit to an observed prefix, which advances a row mass vector on the right. Both operations obey the same source emission order.

The constructor starts with the column `V_ε`. For each retained column `V_w`, it tests `M_0 V_w` and `M_1 V_w` by exact rational elimination. It adds a tested column if and only if it is linearly independent of the columns retained so far, retaining the actual word `0w` or `1w` as its label. It then processes every added column. There can be at most ten retained independent columns in `Q^10`, so this procedure terminates after testing at most twenty candidate columns. No arbitrary length cutoff is used.

When the procedure stops, let `L` be the span of the retained columns. Every retained column has had both images tested. A rejected image belonged to the span at the time of rejection and therefore belongs to the final span. An accepted image is a retained column. Consequently,

\[
V_\varepsilon\in L,\qquad M_0L\subseteq L,\qquad M_1L\subseteq L.
\]

Induction on word length proves `V_w in L` for every binary word. The base case is the empty-word column. If `V_u in L`, either prefix operation gives `V_bu = M_b V_u in L`. Conversely, every retained column is the probability column of an actual native word, so `L` is exactly the span of all word columns.

For any two available starts `a,c` with row distributions `mu_a,mu_c`, write `d = mu_a - mu_c`. Then

\[
\bigl(\forall w\in\{0,1\}^*:P_a(w)=P_c(w)\bigr)
\quad\Longleftrightarrow\quad
\bigl(\forall j:dV_{w_j}=0\bigr).
\]

The forward implication applies equality to the retained actual words. For the reverse implication, a linear functional vanishing on every basis column vanishes on their span, which includes every word column. If a basis comparison differs, its actual word is a concrete witness. Thus the equivalence test is both sound and complete for the requested property.

An external test on `n` emitted bits assigns its result to the observed words of length `n`. Equality of all their probabilities gives the same probability for each possible result by summation. Conversely, if word `w` has different probabilities, the test that asks whether the observed prefix equals `w` distinguishes those initializations probabilistically. The result asserts equality of probability laws, not equality of individual sampled sequences or an ability to identify a setting with certainty from one sample.

## The computed certificate

The constructor returns six independent columns, labeled in this order:

\[
B=(\varepsilon,0,00,10,000,100).
\]

Each column's ten exact entries is in `certificate.json`, displayed by the page under “All state probabilities on the basis words.” `instrument.py verify` and the independent JavaScript implementation check every one of the sixty entries using the native recurrence.

The twelve closure identities are below. In each coefficient tuple, positions follow the displayed basis order. Thus a tuple `c` means `sum_j c_j V_(B_j)`.

| Input column | Prefix bit | Result word | Exact coefficients in basis B |
|---|---|---|---|
| ε | 0 | 0 | `(0,1,0,0,0,0)` |
| ε | 1 | 1 | `(1,-1,0,0,0,0)` |
| 0 | 0 | 00 | `(0,0,1,0,0,0)` |
| 0 | 1 | 10 | `(0,0,0,1,0,0)` |
| 00 | 0 | 000 | `(0,0,0,0,1,0)` |
| 00 | 1 | 100 | `(0,0,0,0,0,1)` |
| 10 | 0 | 010 | `(-3/16,7/16,-1/4,-3/20,0,27/20)` |
| 10 | 1 | 110 | `(13/80,-13/80,0,2/5,0,-9/20)` |
| 000 | 0 | 0000 | `(0,0,0,0,2/3,0)` |
| 000 | 1 | 1000 | `(0,0,-1/3,0,1/2,2/3)` |
| 100 | 0 | 0100 | `(-1/48,3/16,-1/6,-1/60,0,3/20)` |
| 100 | 1 | 1100 | `(7/80,-7/80,0,-3/20,0,9/20)` |

Each identity is an equality of ten rational coordinates, checked by direct multiplication by the corresponding native matrix. These are proof coefficients, not transition probabilities; they may be negative. The checker also verifies that the basis includes the empty word, its columns are independent, every required bit/column pair is present exactly once, and the source hash and state order agree.

## The requested initialization decision

| Initialization | P(ε) | P(0) | P(00) | P(10) | P(000) | P(100) |
|---|---|---|---|---|---|---|
| setting-1 | 1 | 1/2 | 1/4 | 1/4 | 11/96 | 1/8 |
| setting-2 | 1 | 1/2 | 1/4 | 1/4 | 11/96 | 1/8 |
| setting-3 | 1 | 1/2 | 1/4 | 1/4 | 19/144 | 1/8 |

The first two rows are equal, so setting-1 and setting-2 can be exchanged for every finite emitted-word test. Either differs from setting-3 at the actual word `000`, with probability difference `11/96 - 19/144 = -5/288` in the displayed order.

There is also a short source-specific explanation independent of the six-column computation. The native outgoing distributions imply, for every word `u`,

\[
F_{s_2}(u)=\tfrac12F_{s_0}(u)+\tfrac12F_{s_1}(u).
\]

For the empty word both sides are 1. For `0u`, the right-hand coefficients of `F_s0(u)` sum to `(1/2)(2/3)+(1/2)(1/4)=11/24`, which is the coefficient from `s2`. For `1u`, they sum to `(1/2)(1/3)+(1/2)(3/4)=13/24`, again the coefficient from `s2`. These cases exhaust all nonempty words.

Consequently `F_s4 = F_s5` on every word: both equal 1 at ε; on `0u`, the `s4` expression is `(1/2)F_s2(u)` and the `s5` expression is `(1/4)F_s0(u)+(1/4)F_s1(u)`; on `1u`, both are `(1/2)F_s3(u)`.

Finally `F_s7 = F_s8` by induction on word length. They agree at ε. On `0u` the equality follows from `F_s4 = F_s5`. On `1u` both sides are one half of their respective value at the strictly shorter word `u`, so the induction hypothesis applies. This proves the equality of setting-1 and setting-2 without equating their latent states or paths.

For the failure witness, setting-1 emits `000` with probability

\[
\tfrac12\cdot\tfrac12\cdot\tfrac{11}{24}=\tfrac{11}{96}.
\]

Setting-2 assigns that word

\[
\tfrac12\left(\tfrac14\cdot\tfrac23+\tfrac14\cdot\tfrac14\right)=\tfrac{11}{96},
\]

while setting-3 assigns it

\[
\tfrac12\left(\tfrac13\cdot\tfrac23+\tfrac16\cdot\tfrac14\right)=\tfrac{19}{144}.
\]

The controls obtain the same values by mass collection, rather than by relying on these printed conclusions.

## Verification scope and attribution

`verification.json` records exact basis/closure checks, direct native readback for all basis entries, all 78 unordered pairs of the thirteen available starts, and 1,270 independent recursive path-sum checks for all ten latent starts at word lengths zero through six. The all-length proof rests on closure and induction, not on these finite sampled checks.

The participant's opening request introduced the substitution purpose and the all-word criterion. The designer introduced the basis construction, closure coordinates, diagram, prefix controls and the source-specific proof above before first contact. No reaction or participant success is asserted here. Matching the native criterion does not prove that the participant prefers this drawing or can use it unaided; actual contact remains outstanding when v1 is frozen.
