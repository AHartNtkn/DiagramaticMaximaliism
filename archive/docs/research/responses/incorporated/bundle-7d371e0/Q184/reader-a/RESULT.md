# Reader A: which multiplication symmetries preserve addition?

## Result

There are exactly **four permutations preserving `product`**, and exactly **two preserving both `product` and `sum`**.

The full arithmetic symmetries are the identity and the permutation

\[
\sigma=(a3\ a6)(a4\ a7)(a5\ a8),
\]

which fixes `a0`, `a1`, and `a2`. These conclusions follow from the public laws and the initial 36 acquired records. Three further native requests verified concrete consequences; none was logically necessary once the initial records had been interpreted algebraically.

The complete executable check is [verify.py](verify.py). Its first retained run checked all 362,880 permutations, found the stated counts, and matched all 39 acquired records. [offline-result.json](offline-result.json) records the maps, derived tables, checks, and acquisition accounting. The full encounter order is in [CHRONOLOGY.md](CHRONOLOGY.md), with literal saved actions in [work/state.json](work/state.json).

## Observation and question

I inspected [the delivered figure](work/states/000/figure.png) before reading its raw record file. Its `product(a4,x)` panel displayed the equal-name succession

\[
a1\to a4\to a6\to a7\to a2\to a8\to a3\to a5\to a1.
\]

Its `sum(a4,x)` panel displayed the cycles

\[
(a0\ a4\ a8),\qquad(a1\ a5\ a6),\qquad(a2\ a3\ a7).
\]

The first conclusion uses the literal result in one row as the input name of the next row. Neither column spacing nor the numerical appearance of a name contributes an algebraic premise.

Before choosing a question, I disclosed that I recognized the public laws as field axioms in characteristic three and knew the elementary facts about cyclic-group power maps and cubing in characteristic three. That disclosure is saved in state 001. No external lookup, previously known labeled table, or private construction was used.

The contrast between the eight-step multiplicative action and the three-step additive action prompted this question, saved in state 002:

> Classify every permutation of the nine native elements that preserves product, and determine exactly which also preserve sum.

This locates a precise boundary of the simplification “understand the arithmetic by following the product cycle.” The cycle determines multiplication, but its abstract group symmetries need not respect the other operation.

The prediction in state 002 was that the four multiplicative symmetries would be the odd power maps with exponents 1, 3, 5, and 7, with only 1 and 3 preserving addition. A failed cubing identity or successful exhaustive additive check for exponent 5 or 7 was recorded as evidence against that prediction. This was a mathematical expectation informed by disclosed prior recognition, not an answer encoded by the graphical convention.

## Available actions and native test

I selected the two `a4` panels and consistently reordered all rows and result columns according to the observed product cycle. I copied four consecutive product records and two sum records. The delivered traces verified exact result-to-argument equalities; in particular the two sum cards linked

\[
\operatorname{sum}(a4,a1)=a5,
\qquad
\operatorname{sum}(a4,a5)=a6.
\]

The product card independently displayed `product(a4,a4)=a6`. [State 013](work/states/013/figure.png) preserves this juxtaposition and both traces. The inference that these records give a polynomial relation is reader algebra, proved below.

I then changed the second panel to `sum(x,a1)` and copied three unknown contexts. The before-acquisition display is [state 019](work/states/019/figure.png). State 015 and each acquisition's `before-query.json` preserve the following predictions before the requests were submitted:

| Exact ordered request | Prediction | Native result | Saved result frame |
|---|---|---|---|
| `sum(a7,a1)` | `a8` | `a8` | [020](work/states/020/figure.png) |
| `sum(a8,a1)` | `a6` | `a6` | [021](work/states/021/figure.png) |
| `sum(a5,a1)` | `a3` | `a3` | [022](work/states/022/figure.png) |

I inspected each new figure before reading the corresponding raw response file. These requests check the same additive pair `(a4,a1)` under the three nonidentity multiplicative candidates. A result different from the prediction would have contradicted my concrete derivation or the consistency of the records with the laws. It would not have selected a different logically permissible continuation: by this stage I had identified how the initial records determine the values.

## Complete proof from native names and declared laws

Write addition and multiplication for the two native operations. Let `0` denote the additive neutral element and `1` the multiplicative neutral element; these symbols are derived names, not readings of ID suffixes.

### 1. Identify the neutral elements and the product cycle

The acquired full slice `sum(a0,x)=x` identifies `a0=0` by uniqueness of an additive neutral element. Let

\[
g=a4.
\]

Because `a4` and `a0` are distinct native names, `g` is nonzero. The acquired equality `product(a4,a1)=a4` says `g a1=g`. Multiplying by the inverse of `g` proves `a1=1`.

The field laws imply `x0=0`: distributivity gives `x0=x(0+0)=x0+x0`, and additive cancellation gives the assertion. They also imply that a product of two nonzero elements is nonzero: if `xy=0` with `x` nonzero, multiplying by `x`'s inverse gives `y=0`. Thus the nonzero elements form a group under product.

Starting from the identified unit, the acquired product slice gives:

| Exponent `i` | Native name of `g^i` |
|---:|---|
| 0 | `a1` |
| 1 | `a4` |
| 2 | `a6` |
| 3 | `a7` |
| 4 | `a2` |
| 5 | `a8` |
| 6 | `a3` |
| 7 | `a5` |
| 8 | `a1` |

The first eight entries are distinct and exhaust the nonzero names. Therefore `g` has order exactly eight. Associativity determines every nonzero product by

\[
g^i g^j=g^{i+j\bmod 8}.
\]

### 2. Derive the additive coordinates

The laws give `1+1+1=0`. Since `1` and `0` are distinct, the three elements `0`, `1`, and `2=1+1` are distinct, and `2=-1`.

The fourth power `g^4=a2` satisfies `(g^4)^2=1` and differs from `1`. Hence

\[
(g^4-1)(g^4+1)=0.
\]

There are no zero divisors, so `g^4+1=0`, giving `a2=-1=2`.

The three acquired addition cycles now assign each label a unique expression `c+d g` with `c,d` taken modulo three:

| Native name | `c` | `d` | Derived expression |
|---|---:|---:|---|
| `a0` | 0 | 0 | `0` |
| `a1` | 1 | 0 | `1` |
| `a2` | 2 | 0 | `2` |
| `a3` | 2 | 1 | `2+g` |
| `a4` | 0 | 1 | `g` |
| `a5` | 1 | 1 | `1+g` |
| `a6` | 1 | 2 | `1+2g` |
| `a7` | 2 | 2 | `2+2g` |
| `a8` | 0 | 2 | `2g` |

Every entry is justified by a displayed translation from one of the identified constants `a0`, `a1`, or `a2`. All nine names are distinct. Therefore these expressions are a bijective labeling by pairs `(c,d)`; no numerical meaning was assumed for the original labels.

In particular, `product(a4,a4)=a6` and the additive expressions prove

\[
g^2=1+2g.
\]

Associativity, commutativity, distributivity, and characteristic three give the complete arithmetic formulas

\[
(c+dg)+(e+fg)=(c+e)+(d+f)g,
\]

\[
(c+dg)(e+fg)=(ce+df)+(cf+de+2df)g,
\]

with coefficients reduced modulo three. Consequently the public laws and the initial slices determine the entire labeled pair of operation tables. There is no remaining table ambiguity relevant to the inquiry.

### 3. Classify all permutations preserving product

Let `p` be a permutation preserving product. Surjectivity and product preservation imply that `p(0)` is absorbing and `p(1)` is a unit. Those elements are unique, so `p(0)=0` and `p(1)=1`.

Since every nonzero name is a power of `g`, product preservation implies

\[
p(g^i)=p(g)^i.
\]

Write `p(g)=g^k`. This map is bijective on the eight nonzero elements exactly when multiplication by `k` is bijective on exponent residues modulo eight, which holds exactly when `gcd(k,8)=1`. The possible exponents are thus `1,3,5,7`.

Conversely, each of the four maps

\[
\phi_k(0)=0,\qquad \phi_k(g^i)=g^{ki\bmod 8}
\]

is a permutation and preserves product, including products with zero. This proves completeness, not merely existence of four examples.

Their exact native maps are:

| Input | `phi_1` | `phi_3` | `phi_5` | `phi_7` |
|---|---|---|---|---|
| `a0` | `a0` | `a0` | `a0` | `a0` |
| `a1` | `a1` | `a1` | `a1` | `a1` |
| `a2` | `a2` | `a2` | `a2` | `a2` |
| `a3` | `a3` | `a6` | `a3` | `a6` |
| `a4` | `a4` | `a7` | `a8` | `a5` |
| `a5` | `a5` | `a8` | `a7` | `a4` |
| `a6` | `a6` | `a3` | `a6` | `a3` |
| `a7` | `a7` | `a4` | `a5` | `a8` |
| `a8` | `a8` | `a5` | `a4` | `a7` |

### 4. Determine which preserve sum

The identity `phi_1` preserves both operations.

For `phi_3`, commutativity and distributivity expand the cube as

\[
(x+y)^3=x^3+3x^2y+3xy^2+y^3=x^3+y^3.
\]

The middle terms vanish by the declared characteristic-three law. Thus `phi_3` preserves sum for every pair. It already preserves product and is bijective by the previous step. Its exact native permutation is the `sigma` stated above. Since `3^2=9` is congruent to `1` modulo eight, `sigma^2` is the identity; its fixed elements are precisely `a0`, `a1`, and `a2`, as the map table directly shows.

For the remaining candidates, use the acquired equality `a4+a1=a5`:

\[
\phi_5(a4+a1)=\phi_5(a5)=a7,
\]

but

\[
\phi_5(a4)+\phi_5(a1)=a8+a1=a6\ne a7.
\]

Similarly,

\[
\phi_7(a4+a1)=\phi_7(a5)=a4,
\]

but

\[
\phi_7(a4)+\phi_7(a1)=a5+a1=a3\ne a4.
\]

The unequal native names are distinct elements. These are complete counterexamples to additivity. The final equalities on their right sides were both derived from the initial slices and directly checked by the new native requests in states 021 and 022. The state 020 request also confirms the positive witness `phi_3(a4+a1)=a8=phi_3(a4)+phi_3(a1)`; the general cubing proof, rather than that single witness, establishes additivity of `phi_3`.

These four cases exhaust every product-preserving permutation. Therefore exactly the identity and `sigma` preserve both operations.

## Offline verification and scope

From the `q184v4` directory, run:

```sh
python3 reader-a/verify.py --output reader-a/recomputed-verification.json
```

This complete program reads only files under `reader-a`. It does not call the evaluator, access a private table, import a result from another investigator, or use the network.

It reconstructs multiplication from the acquired product cycle. Independently of the coordinate formula, it reconstructs addition from the acquired anchored sum slice: for `x` nonzero, put `s=x/g`; distributivity gives

\[
x+y=s\bigl(g+s^{-1}y\bigr).
\]

The sum in parentheses is an acquired `sum(a4,...)` entry. The program compares this reconstruction with the coordinate formulas on all 81 ordered pairs, checks the laws on all 729 ordered triples where applicable, matches all 39 acquired records, and enumerates all 9! permutations without assuming the four-candidate classification.

The saved run reports four product automorphisms and two arithmetic automorphisms. It additionally counts 48 additive failures among the 81 ordered pairs for each of `phi_5` and `phi_7`, and zero for `phi_1` and `phi_3`. These counts concern the law-derived tables; they are not extra native acquisitions.

The program also checks saved frame hashes and the three acquisitions' request/response hashes, reasons, predictions, roles, and returned budget metadata. The first run verified all 26 frame manifests then present; the conclusion annotation subsequently created state 026. The author-supplied `replay` action then reproduced all 27 saved SVGs and all 27 saved PNGs byte for byte. Its retained result is [replay-stdout.json](replay-stdout.json); the regenerated frames are under `replay/`. Neither check spends native requests.

## Access and cost accounting

| Category | Count |
|---|---:|
| Initial acquired ordered cells, charged to `reader_a` | 36 |
| Additional literal requests | 3 |
| Repeats | 0 |
| Malformed or failed native submissions | 0 |
| Cached `ask` calls | 0 |
| Total charged requests | 39 |
| Distinct acquired ordered cells | 39 |
| Remaining allowance | 217 |

The acquisition metadata reports successive cumulative costs 37, 38, and 39 and a common committed source-table hash. No private ledger was read; the native returned metadata and retained request/response files support the accounting. Direct evaluator calls outside the instrument were not used.

The reader accessed the invitation, the delivered ordinary instructions, the public native schema, the public access contract, command help, the supplied initial figure and own saved records, and files generated during this encounter. No other reader's files, request attachment, private construction, source tables, private ledger, earlier project files, or author implementation were inspected. Executing the delivered instrument is not a claim to have inspected its implementation.

## Author and reader contributions

The delivered instrument supplied the initial literal facts, the public laws, anchored views for either argument position, common native ordering, consistent reordering, copied records and unknown contexts, result-to-argument traces, annotations, literal acquisition, and replayable states. Those actions exposed and retained the exact equal-name relations used here.

The reader supplied the question, recognition of the field and cyclic group, the relevance criterion, power notation, the proof of neutral elements, the derivation of coordinates and full tables, the automorphism classification, predictions, selected test cells, counterexamples, and executable exhaustive verification. The polynomial relation, cycles as mathematical constructions, and automorphism maps were not solver outputs of the delivered artifact. No new graphical convention or renderer was added.

One nonblocking display defect was preserved: long captions on copied cards 8 and 9 extend beyond their card boundaries in state 019 and later frames. Operation, argument, and result text remains legible. No essential action failed, and the author renderer was not changed. There were no failed native predictions or failed verifier runs. The two rejected additive candidates are retained with their exact counterexamples rather than omitted from the account.
