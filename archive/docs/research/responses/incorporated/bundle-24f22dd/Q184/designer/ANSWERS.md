# Q184-02 — answers and native certificates

This is the answer view. The task definitions, legends, and figures appear first in `READER.html`. The full mathematical derivations and design decisions are in `PROPOSAL.md`. The independent implementations under `independent/` read the copied native laws and data; they never import the supplied evaluator.

## A1. Restricted factors

The relevant factor pairs `(u,k)` are

`12=(p,r), 1=(q,p), 2=(q,q), 3=(q,r), 5=(r,p), 10=(r,q)`.

A product vanishes exactly when an adjacent `k` equals the next `u`. Otherwise retain the outside pair. This is proved by the explicit maps `M_(u,k)(x)=φ_k(x)u`, where `φ_p(x,y)=y`, `φ_q(x,y)=x`, `φ_r(x,y)=x+y` over the binary scalars:

`M_(u,k) M_(v,l)(x)=φ_l(x)φ_k(v)u`.

For `12·1·5·10`, the three comparisons are `r≠q`, `p≠r`, `p≠r`. The surviving pair is `(p,q)`, whose stroke carries native ID **8**.

For replacements of the second factor:

| Second factor | Adjacent comparisons | Product |
|---:|---|---:|
| 1 | `r≠q`, `p≠r`, `p≠r` | 8 |
| 2 | `r≠q`, `q≠r`, `p≠r` | 8 |
| 3 | `r≠q`, then `r=r` | 0 |

Thus **3 is the requested annihilating replacement**. The other factors remain unchanged.

Independent native multiplication gives these successive partial products:

| Word | Partial products, beginning with its first factor |
|---|---|
| `12·1·5·10` | `12,4,4,8` |
| `12·2·5·10` | `12,8,4,8` |
| `12·3·5·10` | `12,12,0,0` |

`independent/A-pair-certificate.json` verifies all 81 products of the nine matrices. `A-triple-certificate.json` verifies all 729 triples with both parenthesizations. The induction in `PROPOSAL.md` proves the arbitrary finite word rule; enumeration alone is not being used for that extension.

## A2. Arbitrary factors

For `7·11·14`, read the rightmost card first:

- `p → r → p → q`, using cards 14,11,7.
- `q → p → r → p`, using the same cards.

The product therefore sends `p=(1,0)` to `q=(0,1)` and `q=(0,1)` to `p=(1,0)`. Its columns are q,p, so its entries are `[0 1;1 0]` and its native ID is **6**. Independent successive products are `7,13,6`.

For `12·7·1·14`:

- `p → r → q → r → 0`, using cards 14,1,7,12.
- `q → p → 0`, after which it remains 0 through cards 7 and 12.

Both columns are zero, so the result is native ID **0**. Independent successive products are `12,8,0,0`.

The six IDs `6,7,9,11,13,14` have three distinct nonzero action outputs. They have no unique nonzero output u or unique nonzero zero-input k, so A1's two-endpoint convention is undefined for them. A2 adds the necessary action information and is proved correct by `(AB)x=A(Bx)` plus reconstruction from the p and q outputs.

## B1. Boundary injection and energy

All printed pair numerators have denominator 20874. For `S={0,2,10}`, the rows with exactly one selected endpoint are:

| Boundary pair | Numerator |
|---|---:|
| 0–1 | 21306 |
| 0–9 | 9720 |
| 0–11 | 25938 |
| 1–2 | 44772 |
| 1–10 | 3366 |
| 2–9 | 12376 |
| 2–11 | 4137 |
| 9–10 | 54861 |
| 10–11 | 63810 |

Their numerator sum is 240286. Therefore

`Σ_(i∈S)q_i = 240286/20874 = 120143/10437`.

The same value is the total native edge energy `Σ_edges c_uv(t_u−t_v)^2`. The equality follows by summing `q_i=Σ_j g_ij(s_i−s_j)` over S: pairs with both endpoints in S cancel, and crossing pair differences are 1. The energy equality follows from the edgewise identity and interior equilibrium. Independent native evaluation of binary experiment 21 verifies both totals.

For the rational boundary tuple

`s=(2,−1,3/2,0,4/3,−2)`, 

the five differences from boundary 0 are `3,1/2,2,2/3,4`. Its injection is

`q_0 = [21306·3 + 6804·(1/2) + 9720·2 + 864·(2/3) + 25938·4]/20874`

`     = 191088/20874 = 31848/3479`.

The independently solved native injection tuple is

`(31848/3479, −30741/3479, 13579/1988, −51979/10437, 146059/10437, −224921/13916)`.

The independent native energy and the boundary pair energy both equal `22136939/250488`. This tuple lies outside the original 64 binary experiments. Its validity is supported by the proved rational linearity and a separate exact native solve.

The 15 pair weights are newly constructed boundary equivalents. They are not the conductances of the original 18 physical edges. In particular, the boundary-pair worksheet does not label physical edges 9 and 10 or display their currents.

## B2. Constructing the controls and reading direction

The positive scale is `D=6958`, and the native boundary assignment is `s=(x,0,1,0,0,z)`. The two exact equations are

`D j9 = 2912x−490−2954z`,

`D j10 = 1224x−1869+1683z`.

Setting both currents to zero gives

`2912x−2954z=490`,

`1224x+1683z=1869`.

The determinant is

`2912·1683+2954·1224 = 8516592`.

The unique solution is

`x=(490·1683+2954·1869)/8516592 = 38/51`,

`z=(2912·1869−1224·490)/8516592 = 29/51`.

Both values lie strictly between 0 and 1, so the figure's crossing gives an admissible control pair.

### Direct native certificate, independent of the response coordinates

At these controls the full vertex-temperature tuple, in vertex order 0 through 11, is

`(38,0,51,23,29,29,29,18,6,0,0,29)/51`.

Its six interior equilibrium sums, with the common factor `1/51` omitted, are:

| Interior vertex | Weighted differences to its neighbors | Sum |
|---:|---|---:|
| 3 | `−28−18+46` | 0 |
| 4 | `−18+18+0` | 0 |
| 5 | `0+0+0` | 0 |
| 6 | `−33+0+33` | 0 |
| 7 | `9−33+24` | 0 |
| 8 | `−24+6+18` | 0 |

The boundary values agree with the task. Positivity and connection to the boundary prove uniqueness, so this is the native solution. Since `t4=t5=t6=29/51`, both queried currents are zero.

A direct derivation of these control values is also possible. If the two currents vanish, then `t4=t5=t6=z`, because the equilibrium equation at 5 forces `t5=s11=z`. Vertex 3 gives `t3=(1+3z)/6`. Vertex 4 then gives `4x=7z−1`. Vertices 8 and 7 give `t8=t7/3` and `t7=18z/29`. Vertex 6 gives `2t7=3z−1`. Combining the last two equations yields `51z=29`, and then `x=38/51`.

### Overview point Q

At `Q=(1/2,9/10)`, the point is above both zero-current loci. Since edge 9's z coefficient is negative and edge 10's is positive:

| Edge | Exact current | Native direction |
|---|---:|---|
| 9, listed `(4,5)` | `−1209/4970` | `5→4` |
| 10, listed `(5,6)` | `2577/69580` | `5→6` |

These values are independently computed from all 12 native equations in `supplement-verification.json`.

### Detail point P

At `P=(1/2,3/4)`, the exact scaled currents are `−2499/2` and `21/4`, giving:

| Edge | Exact current | Native direction |
|---|---:|---|
| 9 | `−51/284` | `5→4` |
| 10 | `3/3976` | `5→6` |

C9 is absent from the detail rectangle. At `x=1/2` its height is `483/1477`, which is below the rectangle's lower height `7/10`, so P is above C9. P is also above C10, but its native-coordinate separation from C10 is only `7/2244`. The overview would provide about 1.78 pixels of vertical separation; the detail provides about 17.78 pixels. The revised detail task preserves the original exact question while meeting the declared 8-pixel reading rule. It was not the first trial.

## B changed law

After doubling only edge 10's conductance, the new equations are

`10091 j9 = 4600x−1286−3766z`,

`10091 j10 = 2448x−3738+3366z`.

At `P=(1/2,3/4)`, independent native evaluation gives

`j9=−3621/20182`, `j10=21/20182`.

These differ from the original current magnitudes. The original coefficients therefore cannot simply be reused after changing the law.

The common-zero controls **remain `(38/51,29/51)`**. Substitution in the new equations verifies this. More directly, the native temperature certificate has `t5=t6`, so the edge-10 term is zero in both endpoint equations regardless of that edge's positive conductance. All other terms and all boundary values remain the same. The positivity/uniqueness proof then establishes the same solution for every positive choice of that conductance, not merely the checked value 2.

## Verification and reading scope

`read_and_compare.py` reads the actual A SVG endpoint heights and incidence, actual B pair-row marks and exact labels, and B control-line vertical order. It produces `reader-results.json` before comparing those results with independent native certificates. It does not use native answer fields to generate the graphical reading. The exact common point uses the rational equations printed in the reader legend, because pixel measurement is not an exact rational solver.

The independent checker verifies all 81 A pairs, all 729 A triples, all 64 B binary cases, a fresh rational B tuple, all selected reader tasks, and the changed-law consequences. Its separate full-system solve and exact native multiplication support the graphical outcomes. The proofs establish the stated arbitrary-word and rational-boundary extensions. This is software verification of specified readings; no human performance result is asserted.
