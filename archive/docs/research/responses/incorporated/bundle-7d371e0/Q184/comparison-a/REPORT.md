# Independent ordinary-table / blank-workspace encounter A

## Result and scope

The independently selected inquiry was: **Do the initial 36 literal cells determine the entire labeled arithmetic, and which native permutations preserve addition alone, multiplication alone, or both?**

They determine all 162 ordered binary cells uniquely under the supplied laws. The symmetry counts are **48 for addition, 4 for multiplication, and 2 for both**. The nonidentity joint symmetry is

\[
(a3\ a6)(a4\ a7)(a5\ a8),
\]

with a0, a1, and a2 fixed. The proof below derives these results directly from the acquired rows and the declared laws; it does not require a classification theorem for finite fields or access to the withheld source construction.

Acquisition was exactly **36 successful literal requests out of 256**, with **0 repeated requests, 0 invalid requests, and 220 slots remaining**. No additional native request was made. The 126 initially unacquired cells were derived, not acquired. The original metadata is in [initial-acquisition-metadata.json](initial-acquisition-metadata.json), and every response is in [initial-records.jsonl](initial-records.jsonl).

The initial information was preserved as two ordinary 9 by 9 complete-index tables in [initial-tables.md](initial-tables.md), using `?` for every unacquired literal cell. No inferred symmetry completion was entered into those initial tables. No diagram was supplied or constructed during this encounter. Newly constructed mathematical organization comprises the multiplication orbit, an exponent chart, a two-coordinate additive chart, a family of conjugate translations, complete derived operation tables, and explicit permutation lists.

## Actual chronology and epistemic status

[chronology.md](chronology.md) records the stages in order. [pretest.md](pretest.md) was written and hashed before the reconstruction or enumeration program was written or run. It preserves the first manual observations, selected question, live possibilities, predictions, and criteria for failure.

The following had already happened before the prediction was frozen: I identified a0 as zero from its displayed sum row; identified a1 as one by cancellation using the a4 product row; manually followed the multiplication orbit; and recognized the relation suggested by a4+a1, a4+a4, and a4+a5. Those observations are explicitly recorded as prior observations, not retrospective predictions.

The frozen predictions were unique reconstruction of all 162 cells, no further requests, symmetry counts 48/4/2, survival of exponent candidates 1 and 3, and three fixed names plus three transposed pairs for the nonidentity joint symmetry. The exact native transposed-pair list had not yet been calculated. The first execution of [verify.py](verify.py) passed every check. No runtime error or failed personal conjecture occurred. The broader multiplication candidates with exponents 5 and 7 were deliberately retained for discrimination, with rejection predicted in advance. Their complete additive failures are retained in [symmetry-candidates.json](symmetry-candidates.json); each fails 48 of the 81 ordered additive cells.

The unknown table entries were not established to be logically underdetermined. Once the observed orbit is taken into account, they are consequences awaiting derivation. The uniqueness argument below establishes that distinction. Agreement of a guessed completion with 36 records alone would not have established uniqueness.

## 1. Identify zero, one, and a generating multiplier

Write native sum as `+` and native product by juxtaposition. Let `0` and `1` denote their neutral elements, whose native names initially were not supplied.

The acquired row gives a0+x=x for every native x, so a0=0. Let α=a4. The native IDs are distinct, so α≠0. The acquired product αa1=α and the existence of α inverse imply a1=1. This is cancellation in the supplied laws, not an interpretation of the spelling `a1`.

Define two functions from the acquired complete rows:

\[
M(x)=\alpha x,\qquad T(x)=\alpha+x.
\]

Following the native outputs of M gives the following exact chart.

| Exponent j | α to power j | Native ID |
|---:|---|---|
| 0 | 1 | a1 |
| 1 | α | a4 |
| 2 | α² | a6 |
| 3 | α³ | a7 |
| 4 | α⁴ | a2 |
| 5 | α⁵ | a8 |
| 6 | α⁶ | a3 |
| 7 | α⁷ | a5 |
| 8 | 1 | a1 |

Each transition is a literal acquired cell in the a4 product row. The first eight names are distinct and are exactly the eight names other than a0. Thus every nonzero native value is a unique α^j for 0≤j<8, α⁸=1, and M⁸ is the identity on all nine names. M fixes a0, as the acquired row also states.

The supplied characteristic-three law gives x+x+x=0. In particular 2α=−α. The acquired sum α+α=a8 therefore identifies a8=−α. The acquired product αa2=a8=−α, followed by multiplication by α inverse, identifies a2=−1. Distinctness of a1 and a0 also ensures that 1 and −1 are distinct: otherwise 2=1+1=0 together with 3=0 would imply 1=0.

## 2. Every unacquired cell is forced

Multiplication by zero is forced by distributivity: x0=x(0+0)=x0+x0, and additive cancellation yields x0=0.

For nonzero x, use its unique exponent j from the chart, x=α^j. Associativity then forces

\[
xy=M^j(y).
\]

Consequently the displayed multiplier row already fixes every product.

For addition, choose the unique i with 0≤i<8 and x=M^i(α). Every nonzero x has such an i because the same orbit covers all nonzero names. The inverse of M^i is M to power −i, with exponents reduced modulo 8. Distributivity and M⁸=id imply

\[
\begin{aligned}
M^i\bigl(T(M^{-i}(y))\bigr)
&=M^i\bigl(\alpha+M^{-i}(y)\bigr)\\
&=M^i(\alpha)+M^i(M^{-i}(y))\\
&=x+y.
\end{aligned}
\]

Hence the exact reconstruction rule is

\[
x+y=
\begin{cases}
y,&x=0,\\
(M^i\circ T\circ M^{-i})(y),&x=M^i(\alpha)\ne0.
\end{cases}
\]

The right sides refer only to finite compositions of the acquired M and T rows, the identified neutral names, and the fixed exponent chart. They force a value for every ordered pair. If two labeled fields satisfy the public laws and the acquired records, their M and T functions are identical and these formulas force every sum and product to agree. That proves uniqueness of the complete labeled arithmetic, independently of the later consistency checks.

[derived-tables.md](derived-tables.md) gives both full tables. [derived-arithmetic.json](derived-arithmetic.json) preserves the same tables in a machine-readable format and explicitly labels them as derived data.

## 3. A coordinate calculation obtained from the rows

The acquired cells α+1=a5 and α+a5=a6, together with α²=a6, give

\[
\alpha^2=\alpha+(1+\alpha)=1+2\alpha=1-\alpha.
\]

Every native value can be written uniquely as p+qα, with p,q∈{0,1,2} and coefficient arithmetic modulo 3. To prove uniqueness, a relation p+qα=0 with q≠0 would make α one of 0,1,−1, contrary to the distinct native names a4,a0,a1,a2. If q=0, then p=0. The nine coefficient pairs therefore give nine distinct native values, exhausting the nine-name domain.

| Native ID | p | q | Value p+qα |
|---|---:|---:|---|
| a0 | 0 | 0 | 0 |
| a1 | 1 | 0 | 1 |
| a2 | 2 | 0 | −1 |
| a3 | 2 | 1 | −1+α |
| a4 | 0 | 1 | α |
| a5 | 1 | 1 | 1+α |
| a6 | 1 | 2 | 1−α |
| a7 | 2 | 2 | −1−α |
| a8 | 0 | 2 | −α |

Thus the coordinate rules are exactly

\[
(p,q)+(r,s)=(p+r,q+s),
\]

\[
(p,q)(r,s)=(pr+qs,\ ps+qr+2qs),
\]

with every coefficient reduced modulo 3. The multiplication formula follows by expanding (p+qα)(r+sα) and substituting α²=1+2α. The coordinate chart is a newly constructed organization, not a supplied interpretation of the native ID strings.

## 4. Exactly 48 additive automorphisms

An automorphism of addition here means a permutation f of the nine native IDs such that f(x+y)=f(x)+f(y) for every ordered pair. Such an f fixes zero and obeys

\[
f(p+q\alpha)=p f(1)+q f(\alpha),
\]

because coefficients are repeated addition modulo 3. Therefore f is uniquely determined by the ordered pair u=f(1), v=f(α).

There are eight choices for nonzero u. For each u, v must avoid the three-value set {0,u,−u}; otherwise the images are linearly dependent and f cannot be injective. Exactly six choices remain. Conversely, each of these 8·6 choices gives an additive bijection: a zero linear combination of u and v would either force both coefficients zero or place v in {0,u,−u}. Thus the image of the nine distinct coefficient pairs has nine distinct values.

The count is therefore 8·6=48, without reliance on an enumeration result. Addition alone allows, for example, x↦−x. That permutation fails multiplication at (1,1): the image of 1·1 is −1, whereas the product of the two images is (−1)(−1)=1.

## 5. Exactly four multiplicative automorphisms

An automorphism of multiplication is again a permutation of all nine native IDs preserving the binary product. Such a permutation fixes zero and one. For zero, its image is an absorbing element because the permutation is surjective, and any absorbing element b satisfies b=b0=0. For one, its image multiplies every value to itself, so it is the multiplicative identity.

The nonzero values are the powers of α. The image of α uniquely determines every other image. If f(α)=α^k, then

\[
f(\alpha^j)=\alpha^{kj}.
\]

This is bijective on the eight exponents modulo 8 exactly when k is odd. For k∈{1,3,5,7}, it preserves multiplication because multiplication adds exponents modulo 8. Each map extends by f(0)=0. There are exactly four such automorphisms.

Two explicit failures distinguish multiplication from the joint arithmetic. Let f_k(α^j)=α^(kj).

| Candidate | Additive pair | Image of their sum | Sum of their images | Result |
|---|---|---|---|---|
| k=5 | (a1,a4) | f₅(a5)=a7 | a1+a8=a6 | a7≠a6 |
| k=7 | (a1,a4) | f₇(a5)=a4 | a1+a5=a3 | a4≠a3 |

These are exact native counterexamples. Their derived right-hand sums follow directly from the coordinate chart or the reconstruction formula. All 48 failed ordered additive pairs for each candidate are preserved in the runnable output.

## 6. Exactly two joint automorphisms

Any permutation preserving both operations fixes one and takes the relation α²+α−1=0 to the same relation at its image. The polynomial factors as

\[
X^2+X-1=(X-\alpha)(X-(-1-\alpha)).
\]

To check the factorization, the two proposed roots sum to −1 and multiply to −1, using α²=1−α. They are distinct, as their native IDs are a4 and a7. A field has no zero divisors: if bc=0 and b≠0, multiplication by b inverse gives c=0. Consequently these are the only roots. The image of α has at most two choices, and its image together with the fixed one determines the whole field by the coordinate formula. Hence there are at most two joint automorphisms.

The identity is one. The other is F(x)=x³. Commutativity, distributivity, and characteristic three give

\[
(x+y)^3=x^3+3x^2y+3xy^2+y^3=x^3+y^3,
\qquad (xy)^3=x^3y^3.
\]

On nonzero exponents F is j↦3j modulo 8, which is a permutation; it fixes zero. Thus F is a joint automorphism. It is nonidentity because F(α)=α³=a7≠a4. Its square is identity since 3·3≡1 modulo 8. The complete native action is

| x | F(x) |
|---|---|
| a0 | a0 |
| a1 | a1 |
| a2 | a2 |
| a3 | a6 |
| a4 | a7 |
| a5 | a8 |
| a6 | a3 |
| a7 | a4 |
| a8 | a5 |

Therefore the joint group is exactly the identity and the three-pair permutation stated at the start. This proves the predicted intersection, independently of testing four candidates.

## 7. Runnable offline verification and exact boundary

Run from any working directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/comparison-a/verify.py
```

The program uses only the Python standard library and files in this comparison directory. It does not invoke the native query program or read source-construction, ledger, instrument, graphical-reader, or other comparison files. It checks request/response hashes, the frozen prediction hash, the 36 successful initial records, and the returned acquisition metadata. It reconstructs 162 cells, checks all 36 acquired cells against them, checks each ternary field law on 729 ordered triples, checks each binary field law on 81 ordered pairs, verifies identities/inverses/characteristic, compares the coordinate rules against the reconstructed arithmetic, and enumerates all 8!=40,320 permutations fixing zero. Every automorphism of either operation must fix zero by the preceding arguments, so this enumeration is exhaustive.

The successful first-run output is [first-run-results.json](first-run-results.json); rerunning regenerates [check-results.json](check-results.json) and the derived tables/permutation lists. These checks establish finite consistency and verify the concrete classification. The algebraic arguments above establish uniqueness and exhaustiveness. The acquired metadata, rather than a private ledger inspection, supplies the stated acquisition accounting. No independent inspection of the complete native table was performed during this encounter.

## 8. What the ordinary tables afforded and what was added

The supplied ordinary tables already provided named row and column alignment, direct lookup of the two complete rows of each operation, visible repeated zero values, and explicit blanks. Following a row output to the column with that same native name was possible from those tables alone. Identifying neutral values and following the eight-value orbit did not require a new picture. The shared second-argument index also allowed the two a4 rows to be read as functions on the same nine-name set.

I added the exponent chart by composing the multiplier row, used distributivity to construct the conjugation rule for all additive translations, introduced and justified coordinates p+qα, and generated complete operation tables and symmetry lists. These choices count as investigator design and mathematical work. In particular, the ordinary tables were structured input, and the blank workspace allowed substantial further organization. The result does not measure elapsed-time advantage, reader performance, or total effort against any graphical encounter, and it gives no evidence about another investigator's discovery route.

## Complete file inventory for this encounter

| File | Purpose |
|---|---|
| `INVITATION.md` | Supplied encounter instructions |
| `native-schema.json` | Supplied native names and laws |
| `initial-requests.json` | Byte-for-byte copy of the permitted initial request list |
| `initial-records.jsonl` | All 36 literal acquired response records |
| `initial-acquisition-metadata.json` | Literal CLI stdout, hashes and accounting |
| `initial-tables.md` | Frozen ordinary complete-index tables, before inquiry |
| `chronology.md` | Actual stages, pre-run hashes, outcome and access boundary |
| `pretest.md` | Frozen first observations, question, predictions and criteria |
| `verify.py` | Complete runnable offline reconstruction and verification |
| `first-run-results.json` | Preserved output of the first resolving execution |
| `check-results.json` | Most recent verification summary |
| `derived-arithmetic.json` | Complete derived tables, orbit and coordinates |
| `derived-tables.md` | Readable complete derived operation tables |
| `symmetry-candidates.json` | All automorphisms and all rejected additive cells |
| `REPORT.md` | This report and complete proofs |

Every path in this inventory is relative to `/workspace/scratch/9c08d122ac26/q184v4/comparison-a/`.
