# Q131 resolved: synthesize mathematical evidence and its physical reading

## 1. Result and scope

There is a constructive solution for exact rational measurements, order questions, and signed-gap questions whose rational thresholds belong to a finite public set fixed before loading. The source class is unbounded: tuple length and rational numerator/denominator lengths have no fixed bound.

The construction has three derived stages:

1. Normalize source questions into comparisons of affine terms.
2. Compute a canonical mathematical witness: the number of distinct generated values below each term.
3. Derive a reliable numeral code for those integers from the device's permitted mark positions and observation errors.

The resulting constructor and reader use one mark language. Neither a renderer catalogue nor a dictionary assigning source judgments to visual tests is an input. Changing the question family changes the generated terms. Changing the device can change one-position rank fields into several numeral-digit fields, or conversely.

The following results close the requested obligations for this fragment:

- A uniform construction and proof for all permitted rational inputs, including ties and arbitrarily small gaps.
- A common-witness soundness theorem for every permitted observation transcript, including incomplete readings.
- Reuse of acquired evidence for a further source question that the first verdict does not determine.
- Exact capacity bounds for the specified physical channel and a raw-coordinate indistinguishability family.
- Explicit loading, convention, storage, locating, acquisition, paging, computation, and precision costs.
- Executable synthesis, an observation-only reader, independently checked fresh scenes and transcripts, and finite exhaustive tests.

The method does **not** claim globally minimum cost among every possible scene language. Its channel code is optimal for an arbitrary bounded integer field in the specified fixed-address channel. Its order-only storage is within an additive linear term of an information lower bound. These are separate claims, proved below.

The replay accompanies this report as `q131-replay/`. All original mathematical claims below are proved here; executable claims are checked by the commands in §11. Links to the supplied baselines appear in §12.

## 2. Exact input and observer specification

### 2.1 Source language and loading boundary

An instance is

\[
x=(x_0,\ldots,x_{n-1})\in(\mathbb Q\cap[0,1])^n,\qquad n\ge1.
\]

Each rational is an integer or an exact numerator/denominator string. Floating-point inputs are rejected. Names are the public integers `0,...,n-1`. There is no hidden table identifying arbitrary strings with measurements.

Before loading, the schema fixes `n`, a finite set \(T\subseteq\mathbb Q\), and the device budget. Source operations available to the constructor are rational addition, subtraction, exact comparison/equality, finite list iteration and sorting, and integer arithmetic. The only source update is replacing the entire tuple and loading again. No post-load source operation is available to the reader.

The basic query schemas are

\[
\operatorname{Compare}(i,j)=\operatorname{sgn}(x_i-x_j),
\qquad
\operatorname{GapGt}(i,j,t)=[x_j-x_i>t],\quad t\in C=\{0\}\cup T.
\]

The particular query is chosen **after** all source-dependent marks are loaded. The renderer never receives that query. Signed gap is intended; absolute distance would require the disjunction of both oriented gap comparisons when the threshold is nonnegative.

The reader also implements `Minimum(i)`, and, for the order-only schema \(C=\{0\}\), `CountBetween(i,j)`: the number of distinct original measurement values strictly between the two endpoints. That last restriction prevents confusing the number of shifted values with the number of original values.

Synthesis receives only `(n,T,device)`. The loader receives `(public convention,x)`. The reader receives only `(public convention,query,paid observations)`. The independent verifier receives the source as an audit input; the reader does not.

### 2.2 One low-level mark language

There are fixed addressed lanes. A constructor issues

\[
\operatorname{Mark}(a,z),\qquad z\in\mathbb Q\cap[0,W].
\]

The physical device stores the integer site

\[
p=Q(z)=\lfloor z+1/2\rfloor\in\{0,\ldots,W\}.
\]

The exact semantics of `Mark` remembers the intended rational coordinate only for comparison with an exact-coordinate construction. The physical scene retains **only** the quantized sites. Our synthesized constructor emits integer coordinates, so its quantization changes nothing.

After loading, the permitted commands are:

- `Open(page)`: acquire a specified page, costing one view acquisition, including the first page acquired.
- `Inspect(address)`: select one public lane and receive an integer \(y\) with \(|y-p|\le e\), where \(W,e\in\mathbb N\). This costs one site selection and one inspection.

Errors may depend on the source, query, past observations, and previous errors. There is no independence or averaging assumption. Closed endpoints are allowed. An observed coordinate can extend by `e` beyond an endpoint; this is a location report, not an additional visibility channel.

The device budget is `(W,e,H,P)`: horizontal sites `0,...,W`, `H` lane addresses per page, and at most `P` stored pages. Exactly one mark is emitted at each allocated address. Color, shape, mark count, variable headers, and variable page counts carry no additional source information. Allocation depends only on the public schema.

Lane identity is a declared hardware/addressing capability. It can be implemented by fixed rows with vertical separation `2e+1`; horizontal measurement remains noisy. A lane address costs at most \(\lceil\log_2\max(1,R)\rceil\) bits to specify when `R` addresses are allocated. The trace charges every selection. The formal active viewport is `(W+1)` horizontal sites by `H(2e+1)` vertical site units. Static labels and the addressing convention are public metadata, whose serialized sizes are reported separately. The SVGs enlarge this abstract grid for inspection; they are not measurements of human visual acuity.

No zoom operation is permitted in the main protocol. Every replay records zero precision upgrades. Section 9 accounts for changed-device loading and explains why enlarging a retained raw raster cannot recover a distinction already discarded.

### 2.3 Trust and correspondence assumptions

The constructor is executed faithfully on the stated exact input. A scene cannot authenticate an otherwise inaccessible source tuple by itself. Soundness concerns every allowed observation of a **genuine constructor output**. The independent checker separately verifies that an audited scene is such an output.

Term IDs, digit addresses, and page addresses are computed from public syntax; none is selected from source values. Source-dependent labels, pointers, highlights, and suggested inspection sites are absent. If arbitrary source names were added, their encoding and acquisition would require a separately charged dictionary. The fixed numeric-name fragment avoids that additional input channel.

## 3. Derive the mathematical evidence from the source laws

### 3.1 Normalize and generate terms

The ordered additive law gives

\[
x_j-x_i>t\iff x_i+t<x_j.\tag{1}
\]

Generate the terms

\[
L=\{(i,c):0\le i<n,\ c\in C\},\qquad
\ell_{i,c}(x)=x_i+c,\qquad M=n|C|.
\]

Offsets are sorted as rationals; IDs are ordered first by `i`, then by offset. Thus `Compare(i,j)` needs `(i,0),(j,0)`, and `GapGt(i,j,t)` needs `(i,t),(j,0)`. Generation produces \(n|C|\) terms for a family with \(n^2|C|\) pair-and-threshold query positions. No answer at one of those positions is stored.

Equation (1) is a source-language normalization rule. It mentions neither screen coordinates nor visual tests. The subsequent construction works for any finite generated family of exactly comparable terms; the additive fragment supplies the concrete normalization and reuse examples here.

### 3.2 The witness is a cardinality in the original subject

For a term \(u\in L\), define

\[
\rho_x(u)=
\left|\{v\in\mathbb Q:\exists w\in L\;(v=\ell_w(x)\land v<\ell_u(x))\}\right|.\tag{2}
\]

This counts **distinct evaluated rational values**, not term IDs and not repeated measurements. In particular, \(0\le\rho_x(u)<M\). The loader evaluates the terms, sorts their IDs by exact values, and increments an integer exactly when the next value differs. This computes (2), including equality classes.

**Lemma 1 — order recovery.** For all generated terms `u,v`,

\[
\ell_u(x)<\ell_v(x)\iff\rho_x(u)<\rho_x(v),
\qquad
\ell_u(x)=\ell_v(x)\iff\rho_x(u)=\rho_x(v).\tag{3}
\]

**Proof.** If \(\ell_u<\ell_v\), every distinct generated value below \(\ell_u\) is below \(\ell_v\), and \(\ell_u\) itself belongs to the latter set but not the former. The inclusion is proper, so the cardinality increases. Equal values have identical lower-value sets. If the values differ, totality gives one strict order and hence unequal cardinalities. This proves both equivalences. ∎

Recovered integers therefore certify cardinality facts (2); (3) turns those facts into source comparisons. They are intermediate mathematical evidence, not just Boolean answers with different labels.

**Lemma 2 — exactly what the full witness preserves.** Two inputs have the same full rank tuple if and only if they give the same answers to every comparison between generated terms.

**Proof.** One direction follows from (3). Conversely, all comparisons determine the equality classes and their strict linear order, hence the number of preceding classes for every term. ∎

Thus the witness is canonical for the complete comparison theory on `L`. It supports Boolean formulas of those comparisons after the required fields have been acquired. The executable exposes the four query forms in §2.1. The full comparison theory can distinguish more than the original query schemas require, so this lemma is not a minimum-storage claim for every restricted workload.

It also states what is lost: different rational tuples with the same generated comparison theory have identical scenes. Raw values and all possible gap magnitudes are not uniformly recoverable. A particular comparison class can nevertheless force a numerical value through the public bounds; no claim excludes such deductions.

## 4. Derive the physical code and reader together

### 4.1 Derive a reliable alphabet from the primitive observer

Two nominal integer sites `p,q` admit a common integer observation exactly when \(|p-q|\le2e\). Define

\[
s=2e+1,\qquad K=\lfloor W/s\rfloor+1.
\]

The derived code sites are

\[
0,s,2s,\ldots,(K-1)s.\tag{4}
\]

This is obtained by placing a site at zero and repeatedly choosing the least next integer site whose observation interval is disjoint from the preceding one. It is not a subject-specific drawing supplied by the designer.

**Lemma 3 — exact channel capacity.** With exactly `R` fixed lanes, the maximum number of mutually distinguishable scenes is \(K^R\).

**Proof.** Partition `0,...,W` into consecutive blocks

\[
B_k=\{ks,\ldots,\min((k+1)s-1,W)\}.
\]

Every site in `B_k` admits the common integer observation `ks+e`, since each site differs from it by at most `e`. There are `K` blocks. Two scenes with the same vector of block indices admit a common full observation vector. Hence a uniformly distinguishable code has at most one scene per block vector, or \(K^R\) scenes. Conversely, (4) gives `K` disjoint observation sets per lane; their product attains \(K^R\). The same common observation may be returned at every repetition, so adaptive rereading does not defeat the upper bound. ∎

The proof is specific to fixed-address integer sites. Additional shapes, reliably observed absence, instance-dependent counts, or other primitives would change the channel and its bound.

### 4.2 Compile rank fields into mark instructions

For `M=1`, the sole rank is publicly known to be zero; use `d=0` and no marks. For `M>1,K>=2`, choose the least integer `d` satisfying

\[
K^d\ge M.\tag{5}
\]

The implementation computes (5) by integer multiplication, without a floating-point logarithm. Write every rank in exactly `d` base-`K` digits, most significant first. The instruction for term ID `u` and digit position `j` is

\[
\begin{aligned}
a&=ud+j,\\
\operatorname{Mark}\!\left(a,
s\left(\left\lfloor\rho_x(u)/K^{d-1-j}\right\rfloor\bmod K\right)\right).
\end{aligned}\tag{6}
\]

The resulting scene has exactly \(R=Md\) marks, regardless of ties. Its page and row are `divMod a H`. The source-dependent number of equality classes is not used to shorten a field or to select a header.

The serialized `mark_program` records each address, term ID, divisor, modulus, and scale in (6). The rendering primitive is only `Mark`; rational term evaluation, sorting, and integer computation precede those instructions. There is no primitive called “draw an order” or “render a gap.”

If `M<=K`, each rank uses one position. Otherwise it uses several numeral digits. By Lemma 3, `d` is minimum for an **arbitrary public M-valued field**. Some particular affine fields have smaller attainable ranges; no optimality claim is made for those restricted ranges or for global compression of the whole rank tuple.

### 4.3 Recover a common witness, including incomplete acquisition

An inspection of digit `b` reports \(y=sb+\eta\), where \(-e\le\eta\le e\). Therefore

\[
\left\lfloor\frac{y+e}{s}\right\rfloor=b,\tag{7}
\]

because `0<=eta+e<s`. The reader also checks the digit range and the declared distance bound. Impossible symbols, incompatible repeated readings, and a complete numeral outside `0,...,M-1` produce `inconsistent`, with no answer.

For every term whose field is needed or has been inspected, the reader computes

\[
A_u(t)=\{r\in\{0,\ldots,M-1\}:\text{all acquired digits of field }u\text{ agree with }r\}.
\]

Its emitted witness is the collection of propositions

\[
\rho_x(u)\in A_u(t).\tag{8}
\]

If the field is fully read, this is a singleton cardinality fact. Otherwise it is a set-valued fact; the reader never substitutes one convenient member.

For `Compare`, it emits a sign only if every permitted pair of ranks has that sign. In particular, negative is warranted when `max A_left < min A_right`. Equality is warranted for two distinct term IDs only when both sets are the same singleton. Comparing the same term ID uses identity and can need no reading.

For `GapGt(i,i,0)`, the two normalized term IDs are identical, so identity gives false without acquisition. For distinct normalized term IDs, true is warranted when

\[
\max A_{i,t}<\min A_{j,0};
\]

false is warranted when

\[
\min A_{i,t}\ge\max A_{j,0}.
\]

Otherwise it returns `unknown`. For a minimum query, use the field `(i,min C)`: its rank is zero exactly when `x_i` is a minimum original measurement. For `CountBetween` in the order-only schema, apply \(h(a,b)=\max(|a-b|-1,0)\) to the candidate ranks; return an integer only if this function is constant throughout the candidate pairs. Distinct term IDs use the Cartesian candidate pairs; identical IDs use only diagonal pairs `(a,a)` and yield zero without acquisition. This counts distinct values and handles equal endpoints.

These candidate sets ignore some relations between fields. Consequently `unknown` is a conservative result, not a proof that two genuine sources remain possible. `Inconsistent` is also not a complete global authenticity test. Those distinctions are intentional: source authenticity is checked separately, and the reader's promised property is soundness for genuine scenes.

**Theorem 4 — common-witness soundness.** Fix a public convention. For every valid source `x`, every permitted query, and every finite adaptive transcript of observations from its generated scene, all emitted propositions (8) are true. Every definite answer follows from those propositions and the stated source laws.

**Proof.** Initially each actual rank lies in `0,...,M-1`. At an inspection, (7) recovers the actual stored digit under every allowed error. Filtering by that digit preserves membership of the actual rank. Induct on the transcript. This proves (8) for every source compatible with the entire paid transcript, not merely for one source chosen by the reader. A verdict is emitted only when all candidates imply it; (3), (1), and the definitions of minimum/count transfer that implication to the original measurements. ∎

**Theorem 5 — uniform budget guarantee.** Suppose `M=1`, or `K>=2` and `Md<=HP`. Every basic comparison or permitted gap query is definite after at most `2d` inspections. A minimum query needs at most `d`; an order-only count query needs at most `2d`. These bounds hold for every rational input and every allowed error sequence. If all marks fit on one page, any nonempty acquisition uses one view. In general no more than one view acquisition per inspection is needed.

**Proof.** Read all digits of the required one or two fields. Equations (7) and (5) recover their exact ranks. Apply the preceding inference rules. The addresses exist by the storage inequality. ∎

The adaptive controller reads most-significant digits first, alternating the required terms, and stops when a definite verdict follows. A separate `full_witness` mode acquires complete fields in field-major order so later reuse has exact ranks. All opens and selections are recorded. With smaller budgets, the exact definite domain of this reader is the candidate-set criterion above, applied at the last permitted transcript.

When `K=1,M>1`, or `Md>HP`, the compiler reports that its complete field construction is unavailable. That status alone does not exclude every semantic encoding. The independent impossibility bounds in §7 state when a stronger conclusion is justified.

## 5. Evidence reuse, with an ambiguity test

Use the order-only schema and the fresh input

\[
x=(37/101,\ 1/997,\ 37/101,\ 99/100,\ 1/2).
\]

Its ranks, in name order, are `(1,0,1,3,2)`. On the device `W=12,e=1`, we have `K=5,d=1`, so the scene sites are `(3,0,3,9,6)`.

After loading, ask `Compare(1,3)`. The recorded run opens page zero, inspects address `1` with reading `-1`, then address `3` with reading `9`. Equation (7) yields ranks `0` and `3`. The reader concludes `x_1<x_3`.

The **same two acquired rank facts**, with no new selection or view, answer:

- `Minimum(1)`: true, because rank zero means no distinct original value is smaller.
- `CountBetween(1,3)`: `3-0-1=2`, counting the distinct values `37/101` and `1/2`.

The first verdict does not determine either general property. For the same five-name schema and the same first query, the input `(4/5,1/10,4/5,1/5,4/5)` still gives `x_1<x_3`, but the count between is zero. The input `(0,1/5,0,3/5,0)` also gives that strict order, but `x_1` is not minimum. These are countermodels to recovering the further answers from the order verdict alone.

The count formula follows because dense ranks enumerate the distinct values without omissions: for endpoint ranks `a<b`, exactly the ranks `a+1,...,b-1` lie strictly between them. Equal endpoint ranks give count zero. Repeated names with equal values contribute one value to that count.

For arbitrary signed shifts, `Minimum(i)` uses `(i,min C)`. Indeed the minimum generated value is `min_k x_k + min C`; its rank is zero exactly when `x_i` is a minimum. Reusing an original, zero-shift field for this inference is valid when `min C=0`. Otherwise acquisition of the minimum-shift field is charged.

### A definite verdict must not invent a definite witness

Consider the public order-only schema `n=4,W=3,e=1`. Here `K=2,d=2`. Compare sources

\[
(0,2/3,1/3,1),\qquad(1/3,2/3,0,1).
\]

The first ranks of name `0` are respectively `0` and `1`; name `1` has rank `2` in both. Reading only the most-significant digit of those two fields gives the same transcript and the common witness

\[
\rho(0)\in\{0,1\},\qquad\rho(1)\in\{2,3\}.
\]

This proves `x_0<x_1`. It does not prove `Minimum(0)`: the two genuine sources disagree. The replay's reused minimum query returns `unknown` in both cases. It never reports the invented singleton witness `rho(0)=0`.

This tests the stronger requirement of recoverable evidence. Agreement on an answer alone would not license choosing one source-specific witness from an ambiguous transcript.

## 6. Discriminating family: exact order survives algebra but fails on the display

### 6.1 A fixed raw affine construction fails

Take the exact construction

\[
\operatorname{Mark}(i,W x_i).
\]

For `W>0`, comparison of its exact rational coordinates proves every source order. Now apply the device quantizer required in §2.2.

At `W=12`, let

\[
x=(59/120,61/120,1),\qquad x'=(61/120,59/120,1).
\]

The intended coordinates are `(59/10,61/10,12)` and `(61/10,59/10,12)`. Both physical scenes are exactly

\[
(6,6,12).
\]

The required comparison of names `0,1` has opposite signs. Every physical observation transcript possible for one scene is possible for the other. No reader can give a definite sign on their common transcript while remaining sound for both. The limit already holds with `e=0`; extra allowed noise cannot restore information.

This is uniform over finite raw resolutions. For any integer `W>=1`, the distinct rationals `1/(8W)` and `3/(8W)` produce intended sites `1/8` and `3/8`, both rounded to zero. Swap their names. The same proof applies. `W=0` is constant already.

The excluded design class here is the specified fixed raw map `z=W x_i`, with one mark per name, followed by the device quantizer and no auxiliary source-dependent marks or metadata. Repeated inspections, cropping, or enlargement of the **retained** identical scenes do not help. This argument does not exclude every affine function of the full source tuple. A raw construction supplemented with a separately encoded order is outside this class and must pay for that evidence. Section 6.3 gives a separately proved limit for bounded adaptive affine views.

### 6.2 Gain of the derived construction

On the same `W=12,e=1` device, the synthesized order-only scenes for the close reversed inputs are `(0,3,6)` and `(3,0,6)`. Their required rank fields use disjoint observation sets. Two inspections distinguish them for **every** allowed error sequence. Ties are also recoverable by equal exact ranks.

The improvement does not make a measurement instrument more precise. Exact comparison was performed and charged at loading; the display encodes its richer order witness with separated symbols. It exchanges metric location for robust order information. Section 9 gives the additional evidence needed when the task requires a gap distinction.

### 6.3 Even bounded fresh affine zoom cannot give a uniform raw guarantee

A stronger raw-view class may retain the exact measurements and rerender views `round(a+b x_i)` with `0<=b<=S`, chosen adaptively from the query and past readings. This already pays for retained exact data and fresh rendering.

For `e>=1`, take two source worlds that swap `c-delta,c+delta`, with both values in `[0,1]` and

\[
2S\delta\le2e-1.
\]

For the same next view, corresponding nominal coordinates differ by at most

\[
2b\delta+1\le2e,
\]

because each rounding contributes at most one half-unit. Thus the integer observation intervals intersect. Choose a common answer to each inspection. Induction on the common history makes every subsequent view choice identical and preserves indistinguishability. No finite inspection strategy with a finite magnification cap `S` uniformly decides all rational separations in this class.

This proof assumes no separate noiseless visibility or clipping oracle. For repeated zooms that multiply a starting cap `S_0` by at most `zeta>1`, it excludes uniform decisiveness after `k` upgrades whenever `2 S_0 zeta^k delta <= 2e-1`. It supplies a necessary resource increase, not a sufficiency theorem for arbitrary camera placement. The main constructive protocol uses no such upgrades.

## 7. Information limits and the permitted definite domain

### 7.1 Fixed storage cannot support unbounded tuple lengths

Assign `n` distinct rational levels in `[0,1]` to the `n` names in all `n!` ways. Different assignments give different pair-order answer functions. Since the pair is selected after loading, two different functions cannot have a common complete observation: choose a pair on which their answers differ.

By Lemma 3, every uniformly decisive scene in this channel therefore satisfies

\[
K^R\ge n!,\qquad R\ge\lceil\log_K(n!)\rceil\quad(K\ge2).\tag{9}
\]

If ties are admitted, the exact number of weak orders on the names is

\[
A_n=\sum_{k=1}^n k!\,S(n,k),
\]

where `S(n,k)` counts partitions into `k` nonempty subsets. Choose the equality partition, then order its classes; every such weak order has rational representatives in `[0,1]`. Thus `A_n` replaces `n!` for the stronger bound.

For shifted terms, their affine identities constrain the attainable weak orders. It would be invalid to substitute `M!` merely because there are `M` terms. The `n!` lower bound remains available because original order questions remain in the workload.

Equation (9) is a **storage** bound, not a lower bound on inspections for a single pair query. A large table can answer one pair with one entry. Recovering the complete order does also require at least `ceil(log_K(n!))` inspections under the canonical block-observation adversary, since a depth-`h` adaptive tree then has at most `K^h` leaves.

For `K=1`, all fixed-lane scenes admit a common observation, so no nonconstant source question has a uniform decisive encoding through this channel. A schema whose questions are all source-independent can still be answered without marks. This explains why a compiler failure and a general impossibility statement must be distinguished.

### 7.2 Order storage is close to the general lower bound

For the order-only schema, our storage is

\[
R_{\rm rank}=n\lceil\log_K n\rceil.
\]

Using

\[
\ln(n!)=\sum_{j=1}^n\ln j\ge\int_1^n\ln u\,du
=n\ln n-n+1,
\]

gives

\[
R_{\rm rank}-\log_K(n!)\le n+\frac{n-1}{\ln K}.\tag{10}
\]

For fixed `K>=2`, the additive overhead is linear in `n`. The construction retains local access to two term fields. Equation (10) does not extend unchanged to all shifted workloads.

### 7.3 Arbitrary thresholds chosen after loading are impossible at fixed finite storage

Already with two names, let `x_0=0` and let `x_1` range over all rationals in `(0,1)`. For any `a<b`, a rational `t` strictly between them distinguishes the queries `x_1-x_0>t`. Consequently there are infinitely many different complete answer functions if the post-load threshold is unrestricted.

Finite `K^R` cannot distinguish them. Therefore fixed finite storage requires restricting the source/question family to finitely many distinguishable answer functions, or allowing qualified answers. A finite public threshold set is one sufficient restriction; unbounded charged storage is an alternative if unrestricted thresholds must remain exact. Infinitely many syntactic thresholds can still be feasible if they induce only finitely many distinct tests, so finiteness of the threshold set itself is not claimed necessary. The present fragment chooses the finite public threshold set and explicitly rejects undeclared thresholds. This is a proved boundary, not an unfinished implementation task.

## 8. Costs and comparisons

Let `L_in` be the source's exact bit length, `B` bound the bit lengths of evaluated affine numerators and denominators, `M=n|C|`, `d` satisfy (5), and `R=Md`.

| Resource | Construction and accounting |
|---|---|
| Synthesis | Normalize the query schemas, generate `M` term descriptors, derive `s,K,d`, and generate `R` primitive mark instructions. No source values are used. |
| Public convention | Rational offsets, term IDs, device parameters, and the generated address/code schedule. The executable serializes the expanded schedule; `artifacts/summary.json` records actual public JSON bytes. It is public but not treated as zero-size. |
| Loading | Read `L_in` bits; perform `M` rational additions, sort `M` term IDs using exact comparisons, scan equality classes, and emit `R` marks. The sorting construction uses `O(M log M)` comparisons. Exact arithmetic cost depends on `B` and is not charged as constant-bit work. |
| Loader memory | Source plus `M` affine values and term/rank arrays: `O(L_in+MB+M log M)` bits, excluding output serialization. Exact input may be released after loading. |
| Persistent physical storage | Exactly `R` marks and `ceil(R/H)` stored pages. A direct binary serialization of the sites uses at most `R ceil(log_2(W+1))` payload bits, with a separately counted fixed schema/header. |
| Finding evidence | Compute the public term ID, then `address=u d+j`, page and row. Threshold lookup and integer address arithmetic are charged computation. Every selection costs one operation and is logged with its full address; `selected_address_bits` records the fixed-width bound. No source-dependent locator is transmitted. |
| Acquiring evidence | At most `2d` inspections for compare/gap/count, `d` for minimum; one view if the required acquisition is on one already specified page, otherwise every actual open is charged, including the first. Repeated opens count again. |
| Reader computation | The executable examines at most `R_obs` observations and `f M d` candidate-digit constraints per call, where `f` is the number of queried or observed fields. It materializes candidate lists using `O(f M log M)` bits. Integer operation costs and the public convention are additional. |
| Adaptive computation | With `q` inspections, the controller calls the pure reader `q+1` times at loop heads and once when assembling the return value: at most `2d+2` calls for a two-field query. This implementation is not a claim of logarithmic total CPU time. |
| Evidence reuse | Previously acquired observations remain charged to their original transcript. A new deduction from that transcript has zero new inspections/views, with its inference computation still required. |
| Precision change | Zero in the original run. Changing the device requires a new public program and a fresh load, with both loads and both conventions accounted separately. Reacquiring exact source data after it was discarded would be an extra source-access operation, absent from this protocol. |

The JSON byte counts are implementation overhead, not an information lower bound. They include human-readable serialization. The mathematical convention can instead describe addresses by formulas. Conversely, treating a large generated lookup table as free would be invalid; this implementation records its size.

### Comparison with direct answers and precomputed evidence

| Method | Loading/storage | Post-load acquisition | What the evidence warrants |
|---|---|---|---|
| One answer for a query known before loading | One answer symbol after evaluation | One symbol | Fails the required timing: the query is selected later. |
| Explicit independent entries for all pair/threshold answers | `Theta(n^2 |C|)` table entries, with the relevant finite answer alphabet encoded through the same physical channel | One addressed entry, or its code digits | That entry's verdict; no additional witness statistic is guaranteed. |
| Independently repeated two-field evidence for every query | Up to `Theta(n^2 |C| d)` stored digit marks, plus an index | Read the selected certificate | Valid but duplicates reusable term evidence. Interning identical term fields recovers the construction's reuse mechanism. |
| Derived term ranks | `M d` marks; exact loading as above | At most `2d` digit inspections | Cardinality facts, source order/threshold proof, and the demonstrated further deductions. |
| Raw exact coordinates passed through this device | `n` marks and affine loading | Two positions, potentially indefinitely ambiguous | Only distinctions that survive quantization and noise; §6 defeats uniform exact order. |
| Retained exact rational numerals | Storage and acquisition grow with input bit length | Read enough numeral digits for the requested exact arithmetic | Can retain all metric information if the charged storage is allowed to grow. |

The answer-table row describes an explicitly uncompressed table, not every answer-based encoding. Optimal compression of the complete order-answer function can reach the same weak-order quotient. The present advantage is a constructive, source-interpretable witness with reusable fields and proved acquisition bounds, not an information-theoretic separation from every compressed answer scheme.

No claim follows about human learning, preference, or unaided reading speed. The results concern the specified mathematical reader and observer.

## 9. Supplied control and changed-device synthesis

### 9.1 Changing the task changes the generated mathematical witness

For the supplied inputs

\[
x=(0,1/10,1),\qquad x'=(0,3/5,1),
\]

the order-only ranks are `(0,1,2)` in both cases. Consequently the order-only physical scenes are identical. Those scenes cannot determine whether `x_1-x_0>1/4`; the two sources supply the required counterexample. The reader reports that the threshold is outside the declared workload rather than inventing a metric interpretation of ranks.

Now change the pre-load task to include `T={1/4}`. The same normalizer generates six terms. In the executable's public order

\[
(0,0),(0,1/4),(1,0),(1,1/4),(2,0),(2,1/4),
\]

the ranks are:

| Source | Generated rank tuple | `rho(0,1/4)` | `rho(1,0)` | First gap `>1/4` |
|---|---|---:|---:|---|
| `(0,1/10,1)` | `(0,2,1,3,4,5)` | 2 | 1 | false |
| `(0,3/5,1)` | `(0,1,2,3,4,5)` | 1 | 2 | true |
| `(0,1/4,1)` | `(0,1,1,2,3,4)` | 1 | 1 | false, at exact equality |

At `W=12,e=1`, the permitted sites are `0,3,6,9,12`; hence `K=5`. Three terms require one digit each; six terms require two. With the same available twelve-lane page, changing the task therefore increases actual stored marks from `3` to `12`. The added distinction is paid for.

One complete transcript for the first metric source is:

| Selected address | Public term/digit | Nominal site, checked by auditor | Reader's noisy observation | Decoded digit |
|---:|---|---:|---:|---:|
| 2 | `x_0+1/4`, first | 0 | -1 | 0 |
| 3 | `x_0+1/4`, second | 6 | 6 | 2 |
| 4 | `x_1`, first | 0 | 1 | 0 |
| 5 | `x_1`, second | 3 | 2 | 1 |

The reader receives the address and observation columns, plus the public convention; it does not receive nominal sites. It reconstructs ranks `2` and `1`, which justify the false gap verdict. Costs are four selections, four inspections, and one acquired page. The transcript files distinguish the reader input from the audit scene.

### 9.2 Changing the device changes the generated mark program

Keep the same six terms and the same source, but increase `W` from `12` to `15`, holding `e=1`. The same calculation gives `K=6`, so every rank fits in one position.

| Pre-load task and device | Terms `M` | Alphabet `K` | Digits `d` | Stored marks | Full two-field acquisition |
|---|---:|---:|---:|---:|---:|
| Order, `W=12,e=1` | 3 | 5 | 1 | 3 | 2 inspections |
| Order plus threshold `1/4`, `W=12,e=1` | 6 | 5 | 2 | 12 | 4 inspections |
| Same gap task, `W=15,e=1` | 6 | 6 | 1 | 6 | 2 inspections |

The third row trades a larger horizontal site span for fewer stored lanes and fewer inspections. It is a fresh synthesis and load on a changed device, not a free precision change during a query. More generally, one-position fields become feasible at

\[
W\ge(2e+1)(M-1).
\]

The replay includes SVGs for every scene and page. `artifacts/device-comparison.png` shows the two metric programs side by side; its labels are public and its source-dependent marks are only the dots. The mathematical observer, rather than unmeasured human reading behavior, determines the guarantees.

### 9.3 A fresh threshold example, with a boundary case

At threshold `1/3`, use four names with

\[
x_0=5/8,\quad x_1=1/8,\quad x_2=7/8,
\]

and vary `x_3`:

| `x_3` | `x_3-x_1` | `rho(x_1+1/3)` | `rho(x_3)` | Gap `>1/3` |
|---:|---:|---:|---:|---|
| `3/8` | `1/4` | 2 | 1 | false |
| `1/2` | `3/8` | 1 | 2 | true |
| `11/24` | `1/3` | 1 | 1 | false |

All three have the same original order `1<3<0<2`. The normalized shifted evidence separates the gap answers and preserves exact equality. The same two rank facts also distinguish whether the gap equals the threshold: the first and third rows have the same strict verdict but different equality answers.

Eight fields on `W=12,e=1` require sixteen digit marks. Changing only `W` to `21` gives `K=8`, reducing the generated scene to eight marks and its full pair reading to two inspections. This second example is also checked by the independent verifier.

## 10. Why the construction step is closed

The external synthesis input has no media list, no candidate renderer functions, no rank-layout option, and no mapping from a source judgment to a visual predicate. The executable follows this dependency chain:

\[
\begin{array}{c}
\text{source query syntax and additive order law}\\
\downarrow\\
\text{generated affine terms and lower-value cardinalities}\\
\downarrow\\
\text{device confusion relation and separated integer sites}\\
\downarrow\\
\text{primitive mark instructions and the inverse observation rule}.
\end{array}
\]

Every arrow has an explicit algorithm and a proof in §§3–4. The source-to-visual relation is a theorem about the generated program. It is not an input dictionary. The code never branches on case names such as the supplied control or the fresh examples; those names exist only in the audit runner.

This is a constructive compiler for a stated comparison fragment. It does not claim to discover arbitrary mathematical axioms, find every useful possible diagram, or optimize every semantics and physical design simultaneously. Those broader claims are unnecessary for the fragment theorem requested in the attachment. The constructor and reader are produced together under the same observation semantics, and physical feasibility is checked before loading.

The supplied baselines clarify the missing link:

| Baseline | Verified boundary | What this result supplies |
|---|---|---|
| Cross-stage composition [B1] | Combines supplied media, charts, cue assignments, and permitted variants. | A construction from source syntax and common mark primitives without that design catalogue. |
| Task display discovery [B2] | Its generic finite engine genuinely synthesizes bounded encodings from finite command tables; other families have stated grammars. | Unbounded rational inputs, source-interpretable reusable witnesses, and an explicit physical error model in one fragment. |
| Quadratic spatial warrants [B3] | Genuinely derives measurements and placements, but its exact reader consumes stored rational coordinates; its README identifies the SVG as an illustration. | A constructor whose mathematical witness is recoverable through paid physical observations, with exact failure/separation bounds. |
| Q129 replay [B4] | Derives observations and reading strategies for a supplied source-to-drawing construction. | The source-to-scene construction step as well as the reader. |

The comparison does not reduce the quadratic or finite-display engines to catalogue selection. Their substantive construction steps address different declared models.

## 11. Executable, independent checks, and tested range

### 11.1 Run the complete replay

From the `q131-replay` directory, using Python 3.10 or newer:

```sh
python3 -m unittest discover -v
python3 make_replay.py --output artifacts > generation-summary.json
python3 -I independent_check.py artifacts/fixtures.json > artifacts/verification.json
python3 exhaustive_checks.py --output artifacts/exhaustive-results.json > exhaustive-run.log
```

The compiler, reader, verifier, tests, SVG generation, and exhaustive checks use only the standard library. `render_preview.py` optionally regenerates the delivered PNG overview using Pillow. PNG generation is not needed to check the theorem, sites, or transcripts.

To execute the reader on an existing paid transcript without supplying source data:

```sh
python3 -I q131.py read < artifacts/metric_control_small/reader-input-0.json
```

The reader CLI rejects top-level input other than exactly `public`, `query`, and `observations`. The replay also runs this interface in fresh subprocesses with empty working directories. The exhaustive runner executes the actual reader functions in a restricted namespace without the loader, renderer, source tuple, or nominal scene coordinates.

### 11.2 Independent verification

`independent_check.py` imports no producer code. It recomputes source ranks from the distinct-lower-values definition (2), decodes numerals by repeated division, reconstructs candidate witnesses from observed symbols, and independently enumerates their possible verdicts. It checks source truth separately from observation-only deduction.

It verifies every public term and mark instruction, scene site, selected address, noisy reading, page transition, declared budget stop, charge, and reused witness. Mutation tests reject corrupted sites, changed witness term IDs, incorrect candidate sets or verdicts, missing page/inspection charges, false budget-stop claims, impossible observations, and unpermitted threshold claims.

The delivered replay has:

- **19 source/device cases**, including the supplied control, reversed subpixel positions, exact ties, negative shifts, four-name threshold cases, paging, and an input with denominator `10^80`.
- **26 reader runs**: 22 definite, 2 `unknown` from limited acquisition budgets, and 2 unsupported undeclared-threshold queries.
- **4 evidence-reuse queries**: two new definite answers from the fresh order witness and two correctly unresolved minimum questions from ambiguous evidence.
- **59 paid inspections and 23 view acquisitions** across those runs, individually logged.
- **35 passing unit and mutation tests**.

The finite behavioral checks cover:

| Check family | Exact executed range |
|---|---|
| Order-only rational grid | All 120 tuples for `n=1,...,4` over `{0,1/2,1}`; every ordered comparison, minimum, and count query. |
| Shifted rational grid | All 84 tuples for `n=1,...,3` over `{0,1/4,1/2,1}` with threshold `1/4`; includes equality boundaries. |
| Noise | Every integer error vector from `{-1,0,1}` on each query's required fields, and every prefix of those vectors. |
| Further rational samples | 16 seeded cases through `n=8`, with denominator draws from 2 through 997 and positive/negative shifts. These are samples, not exhaustive rational coverage. |
| Channel capacity | 39 finite integer-device cases plus 2 additional rational-noise confusion-graph boundary checks; 201,776 candidate code subsets enumerated. The latter 2 do not extend the integer-device executable's input type. |
| Adaptive acquisition | 1,040 traces across inspection budgets, view budgets, and permitted noise cycles. |

The main behavioral suites check **328,986 complete** and **162,899 partial** observation tuples, with **957,224 checks that the true rank belongs to the emitted witness**. Including 11 separate boundary checks, they perform **491,896 isolated-reader invocations**. These counts are recorded in `artifacts/exhaustive-results.json`; simulator-internal calls are not silently added to that count.

The finite runs are independent checks of the implementation. The uniform guarantee over arbitrary tuple lengths and rational bit lengths is the mathematical proof in §§3–4, not extrapolation from those runs. The proof is written mathematics, not a claim of a machine-checked proof assistant development.

### 11.3 File map

| File | Purpose |
|---|---|
| `q131.py` | Complete synthesis, loading, physical observation reading, adaptive acquisition, and CLI. |
| `independent_check.py` | Independent verification of scenes, evidence, source truth, and resource ledgers. |
| `test_q131.py`, `test_independent_check.py` | Unit, boundary, interface-separation, and mutation tests. |
| `exhaustive_checks.py` | Independent source oracle, isolated reader, finite exhaustive noise/channel checks, and seeded cases. |
| `make_replay.py` | Reproducible inputs, public programs, SVG scenes, reader-only inputs/outputs, and transcripts. |
| `fresh_example.py` | A complete additional exact input, independently validated, with commands in `README.md`. |
| `render_preview.py` | Optional PNG overview from scene sites and public labels. |
| `artifacts/fixtures.json` | All replay inputs, generated scenes, paid transcripts, and reuse records. |
| `artifacts/verification.json` | Independent acceptance report. |
| `artifacts/exhaustive-results.json` | Exact ranges, counts, and results of the behavioral checks. |
| `artifacts/summary.json` | Actual source/public/scene JSON byte counts and declared viewport/storage sizes. |
| `artifacts/*/scene-page-*.svg` | Rendered physical outputs, with public labels and source-dependent dots only. |

## 12. Requirement closure and references

| Requirement in Q131 | Resolution |
|---|---|
| Effective source with an unbounded instance class | Exact rational tuples with arbitrary finite length and bit length, §2.1. |
| Source operations, questions, and common mark/read language | §§2.1–2.2. |
| Physical budget, noise, adaptation, and costs | §§2.2, 4.3, 8. |
| No supplied renderers or judgment-to-visual dictionary | Source normalization, witness theorem, and device-derived primitive program, §§3–4 and 10. |
| Instance loaded before query | Separate `synthesize`, `render`, and observation-only `read` interfaces, §§2.1 and 11. |
| Labels, source access, exact arithmetic, correspondences | Explicit assumptions and paid addresses, §§2.3 and 8. |
| Reusable mathematical witness and original interpretation | Distinct-lower-value cardinalities, Lemmas 1–2. |
| Further question not determined by first verdict | Minimum/count reuse and countermodels, §5; threshold equality example, §9.3. |
| Soundness under ambiguous observations | Set-valued common witnesses and Theorem 4; genuine ambiguity replay in §5. |
| Definite inputs/questions at the budget | Theorem 5, precise candidate-set criteria, and impossibility domains, §§4.3 and 7. |
| Direct-answer, enumerated-evidence, exact-coordinate comparisons | §8. |
| Exact construction defeated physically | Identical raw scenes requiring opposite answers, §6.1. |
| Lower bound and proved improvement | Lemma 3, §6.2, and §7. |
| Changed task/device changes choice | Generated shifted fields and one/two-digit switch, §9. |
| Fresh outputs and reader transcripts | 19 replay cases, independent verifier, §11. |
| Uniform theorem separated from executable coverage | Theorems 4–5 versus explicitly bounded checks, §11.2. |
| Human learning claims | None are made. |

**Disposition:** the construction, soundness, separation, reuse, resource, and replay obligations are resolved for the stated fragment. Fixed finite storage for unbounded lengths or arbitrary post-load rational thresholds is excluded by proved lower bounds, rather than left as an open promise. Global optimization over all possible visual languages is not asserted.

### Referenced supplied work

- **[B1]** [Cross-stage composition README, commit 422b494](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/cross_stage_composition/README.md), especially its declared supplied grids, expressions, proof rules, and variants.
- **[B2]** [Task display discovery README, commit 422b494](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/task_display_discovery/README.md), including the finite query system, its bounded decoder search, and the specialist families.
- **[B3]** [Quadratic spatial warrants README, commit 422b494](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/422b494/tools/engines/quadratic_spatial_warrants/README.md), especially the derived placements/measurements and the exact-coordinate reader limitation.
- **[B4]** [Q129 replay archive, commit 0eedc6c](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0eedc6c/docs/research/responses/pending/Q129-replay.zip), `Q129-resolution.md` §§2.1, 4.3–4.5, 8.1, 11; `model.py`; `engine.py`.
