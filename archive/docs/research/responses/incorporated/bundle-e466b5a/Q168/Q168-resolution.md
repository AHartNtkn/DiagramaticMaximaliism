# Q168 resolution: derive the calibration from the distinction the task requires

## Result and evidence status

The request has a positive resolution for a growing family of finite subsets, arbitrary ordered integer layouts, and a specified electronic reader. One additional binary measurement determines the complete class of optimal layouts without identifying the reader's two unknown gains.

In the calibrated harmful regime (`h=1`), the repair is derived: **at most four addressed glyphs at consecutive positions, with one unaddressed position between consecutive runs**. For a subset of `[n]`, the smallest sufficient span in that regime is

\[
L^*(n)=n+\left\lfloor\frac{n-1}{4}\right\rfloor.
\]

The same physical interference leaves the subset's integer convex hull unchanged. Changing the task to computing that hull makes the compact layout optimal again.

This is an exact device theorem. The numerical records are produced by the included executable realization of two admissible devices. They are **not measurements of a physical prototype or of human readers**. The model's locality, symmetry, stationarity, registration and threshold are engineering premises, stated below. The calibration learns the remaining decision-relevant inequality. Sections 8–9 explain exactly what response-only or weaker evidence licenses.

Files: [verification program](q168_verify.py), [computed records](Q168-results.json), [figure generator](q168_figures.py), [calibration figure](Q168-calibration.svg), [equal-count comparison](Q168-same-counts.svg), [repair figure](Q168-repair.svg). Every numerical result below is reproducible; the proofs establish the claims for arbitrary lengths and real-valued admissible gains.

## 1. Native subject, drawings, reader and objective

### 1.1 Native subject and allowed drawings

For every integer `n >= 1`, the subject is a subset

\[
S\subseteq[n],\qquad x_i=\mathbf1\{i\in S\}.
\]

The first native task is to return **the exact subset**, equivalently its characteristic vector `x`. Every subset is legal.

A layout chooses integers

\[
0=z_1<z_2<\cdots<z_n.
\]

At position `z_i`, an addressed glyph records `x_i`: a filled center for `1`, an unfilled center for `0`. Its index remains `i` when it moves. Glyph diameter, unit intensity and the physical length `u` of one lattice step are fixed. A glyph is narrower than a lattice step.

The positions depend on `n` and calibration evidence, **not on `S`**. Thus the geometry does not encode extra answer bits. All layouts encode the same `n` independent membership bits, in the same order, with exactly `n` glyphs.

An unaddressed lattice position is a gap. It is distinct from an addressed glyph whose value is `0`. Both contribute zero fill intensity, but only the latter has a native index and is returned by a registered scan. Index labels, outlines, arrows and guide lines belong to a separate registration or explanatory channel and contribute no fill signal. Registration gives `n` and the positions, never `S`.

### 1.2 Realizable reader

The device is a registered line reader followed by a finite digital smoothing stage and a comparator. Its certified front end supplies the filled-center bits at the registered lattice positions. The smoothing stage has fixed, unknown gains `a,b`; the public interface exposes only the comparator result at a requested registered center.

For that requested center,

\[
y_i=\mathbf1\left\{
x_i+
a\!\sum_{j:\lvert z_j-z_i\rvert=1}\!x_j+
b\!\sum_{j:\lvert z_j-z_i\rvert=2}\!x_j
\ge\frac12
\right\},
\tag{1}
\]

where

\[
0\le b\le a<\frac12.
\tag{2}
\]

The central gain is `1`; influence beyond two lattice steps is exactly zero. Equation (1) is directly realizable by finite additions, multiplication by fixed gains and a threshold comparison. The supplied program realizes the worked devices exactly using integer gains `100,a_int,b_int` and threshold `50`. It therefore avoids numerical rounding at the threshold.

The engineering premises are: finite support, nonnegative symmetric gains, `b <= a`, fixed gain and threshold, correct registration, and the same local rule everywhere and throughout the experiment. They are not inferred from a few successful readings. This theorem does not assume that arbitrary optical blur or a human visual system has these properties.

During use, the reader may choose the order of addressed measurements and repeat them. It cannot alter threshold, contrast, scale or the native bits; expose prethreshold intensities; mask neighboring glyphs; or obtain a second rendering. The output from a repeated measurement is the same bit. Calibration can load known test patterns; that is a separate, charged activity.

The finite influence range is **not a supplied safe-spacing answer**. Knowing the range alone permits conservative pitch-three isolation, but leaves open whether a compact drawing is exact and whether a much shorter repair suffices. The decisive issue is whether several individually subthreshold contributions cross the comparator threshold together.

### 1.3 What is optimized

Require exact answers for **every** legal subset, and minimize worst-case instrument use time. A layout plus inspection/decoding policy is feasible only if it meets that exactness condition.

The scanner starts at the first registered center. One measurement costs `tau > 0`; translation by one lattice step costs `u/v > 0`. Loading and registering an `n`-glyph drawing costs `ell_n`, the same for the layouts compared at that `n`. This term includes programming the native bits and any charged per-figure setup. Device timing is a stated specification, not a supplied ranking of layouts.

We also report required substrate span, sample count, travel distance and calibration work. If a different renderer charges length-dependent preparation, that term must be added; a nondecreasing preparation cost preserves the minimum-span conclusion.

## 2. Earlier observations leave different optimal decisions possible

Two earlier records are available, with all other fill positions off.

1. At positions `(-2,-1,0,1,2)`, load `00100` and scan all five registered centers. The output is `00100`. This agrees with every admissible setting in (2), including both settings below.
2. At positions `(-2,-1,0,1)`, load `1101` and read only the zero-valued glyph at position `0`. Its report is `0`.

The second observation is exactly

\[
2a+b<\frac12.
\tag{E}
\]

The four possible neighboring weights are `a,a,b,b`. Because `a >= b >= 0`, the largest sum using at most three neighbors is `2a+b`. Consequently (E) certifies **every proper subset of the four possible neighboring positions**. In particular, every drawing with at most four addressed glyphs reads exactly, for every payload and every permitted arrangement.

Two settings consistent with all this evidence are:

| Setting | `a` | `b` | Earlier three-neighbor signal | Earlier report | Four-neighbor signal |
|---|---:|---:|---:|---:|---:|
| A | 0.18 | 0.04 | 0.40 | 0 | 0.44 |
| B | 0.22 | 0.04 | 0.48 | 0 | 0.52 |

Every isolated glyph, including a singleton scanned at nearby empty centers, reads identically in the two settings. Even all tests involving at most three filled neighbors agree. Nevertheless, Section 4 proves that A permits compact exact-subset drawings while B requires gaps when `n >= 5`.

The earlier evidence thus leaves a consequential design decision open. This is stronger than a distinction between two prelabelled instrument modes: the compatible parameter set is a region of real pairs `(a,b)`, and the decision follows from their weighted local interaction.

## 3. Derive and perform the decisive calibration

### 3.1 Why this trial

After (E), every proper neighboring subset has been bounded below threshold. There is only one unresolved maximal neighboring pattern: all four neighboring positions filled, with the addressed center unfilled. Therefore test

\[
\begin{array}{c|rrrrr}
\text{position}&-2&-1&0&1&2\\
\text{native bit}&1&1&0&1&1.
\end{array}
\]

Read only position `0`. Its one-bit report is

\[
h=\mathbf1\{2a+2b\ge\tfrac12\}.
\tag{3}
\]

The trial is derived by maximizing the still-unresolved surrounding signal. No task-error table, calibrated interference radius, or candidate-design ranking is supplied.

![Earlier and decisive calibration patterns](Q168-calibration.png)

### 3.2 Acquisition instructions

1. Use the same registered lattice, glyph size, fill intensity, gain, threshold and smoothing electronics intended for deployment.
2. Clear all other fill positions. Load the five known bits `11011` at the positions above. The experimenter knows these bits; the device receives only the physical input.
3. Register the target at position `0`. Do not mask the four lit neighbors or change exposure, threshold or magnification.
4. Request one comparator reading at that center. Record `h`, the pattern, physical scale, settings and setup/sample costs.
5. If `h=0`, select compact layouts. If `h=1`, select a minimum-span layout having no five consecutive addressed positions, as constructed in Section 4.

In the executable worked run, A returns `0`; B returns `1`. **B is the worked selection used in the repair and held-out figures.** These are exact software-device outputs, not claimed laboratory observations.

### 3.3 What was identified

The remaining parameter region is either

\[
\{(a,b):\text{(2), (E)},\ 2a+2b<1/2\}
\]

or

\[
\{(a,b):\text{(2), (E)},\ 2a+2b\ge1/2\}.
\]

Neither region identifies `a` or `b`. Nevertheless, each determines the full class of optimal layouts and a common exact decoder.

For `n >= 5`, zero additional observations cannot distinguish the optimal actions of A and B; their optimal layout classes are disjoint. One additional observation suffices. Thus **one is the minimum number of additional binary measurements needed to identify an optimum** under the given earlier evidence. This is not a claim that calibration always minimizes total deployment expenditure; Section 5.3 gives that separate calculation.

For `n <= 4`, compact is optimal under every compatible setting. No additional calibration is needed for such a restricted deployment.

## 4. Exact characterization and optimal repair for every length

### Theorem 1: what the new bit says about every layout

Under (1), (2) and (E):

- If `h=0`, every permitted layout reports `y=x` for every subset.
- If `h=1`, a layout permits exact recovery of every subset if and only if its addressed positions have no run of five consecutive integers.

**Proof, `h=0`.** A filled center has its own signal `1`, so it reports `1`. The maximum possible signal at an unfilled center is `2a+2b<1/2`, so it reports `0`. This holds for every layout and length.

**Proof, sufficiency when `h=1`.** Without five consecutive addressed positions, each addressed center lacks at least one of the four possible neighboring glyphs. Even if every existing neighbor is filled, its signal is at most `2a+b<1/2`. Again `y=x`.

**Proof, necessity against every decoder.** Suppose positions `p,p+1,p+2,p+3,p+4` are all addressed. Compare the native vector in which all `n` glyphs are filled with the vector in which only the glyph at `p+2` is unfilled. Every other center reports `1` from its own unit signal. At `p+2`, the unfilled vector produces `2a+2b>=1/2`, also reporting `1`. Thus the complete observation vectors are identical, while the required subsets differ.

Every adaptive sequence of permitted reads therefore has the same transcript on these two inputs. Repetition and computation cannot repair the information loss. The obstruction is not merely an incorrect literal decoder. ∎

For five compact glyphs, the competing native answers are explicitly `{1,2,4,5}` and `{1,2,3,4,5}`. Both produce `11111` under B.

### Theorem 2: minimum span and every tied optimum

Let

\[
r=\lceil n/4\rceil,
\qquad g=r-1=\lfloor(n-1)/4\rfloor.
\]

In the `h=1` branch, the minimum span, measured from the first glyph through the last in lattice positions, is

\[
\boxed{L^*(n)=n+g.}
\tag{4}
\]

A canonical optimum is

\[
\boxed{z_i=(i-1)+\left\lfloor\frac{i-1}{4}\right\rfloor.}
\tag{5}
\]

**Proof.** By Theorem 1 every consecutive run has at most four addressed positions. To place `n` glyphs therefore requires at least `r` runs and at least `r-1` unaddressed positions between them. Hence `L>=n+r-1`. Equation (5) attains the bound by placing four glyphs, one gap, four glyphs, one gap, and so on, with no trailing gap. ∎

All ties are exactly the layouts consisting of `r` runs with lengths

\[
s_j\in\{1,2,3,4\},\quad \sum_{j=1}^r s_j=n,
\]

and exactly one gap between successive runs. This follows because equality in the lower bound forces both the number of runs and the number of gaps to be minimal. There are no additional minimum-span layouts.

Let `d=4r-n`, so `0<=d<=3`. Distribute these `d` missing glyph positions among the `r` runs initially of length four. The number of ties is

\[
\boxed{\binom{r+d-1}{d}.}
\tag{6}
\]

For `n=13`, `r=4`, `g=3`, `L*=16`, and there are **20** ties. The displayed repair uses run lengths `(4,4,4,1)`. It is a selected optimum, not the only optimum.

No further measurement of `a,b` ranks these 20 layouts under the stated objective: they all use 13 samples and the same total travel. A distinction would require a new priced quantity, such as measured arrangement-dependent stage time, or a different task distribution. The correct output under the present model is the complete tie class and one explicit representative.

### Same counts and acquisition time, with only one glyph moved

The construction also directly realizes the request's equal-count concern. Take eight glyphs and the two layouts

\[
z^{\mathrm{bad}}=(0,1,2,3,4,6,7,8),\qquad
z^{\mathrm{good}}=(0,1,2,3,5,6,7,8).
\]

Only native index `5` moves, from coordinate `4` to `5`. Both layouts have span nine, six unordered pairs of glyph positions at distance one, and five unordered pairs at distance two. Thus they agree on glyph count, span and the counts of both distances that contribute to the reader's signal. Their incidence patterns differ.

For the same subset `{1,2,4,5,6,7,8}`, with vector `11011111`, B reports `11111111` in the first layout and `11011111` in the second. The first layout has a five-position run; the second has runs of four and four. Both have the same acquisition cost, `0.36 s` under Section 5's controller. One moved glyph repairs the loss without increasing span or acquisition work.

![A one-glyph repair with equal geometric counts](Q168-same-counts.png)

The particular counts above cannot rank the layouts. The derived five-position condition can, because Theorem 1 proves its exact relation to native-answer collisions. No claim is made that every conceivable geometric statistic agrees.

![The compact drawing and a minimum-span repair](Q168-repair.png)

## 5. Use cost, calibration cost and when calibration pays

### 5.1 Exact instrument work

On a safe exact-subset layout, the all-zero vector forces every registered center to be sampled. Otherwise a singleton at an uninspected index remains possible: by (2), a singleton produces `1` only at its own center and `0` at every other registered center.

Thus every exact protocol needs, in the worst case, at least `n` samples and travel from the first through the last center. These lower bounds hold simultaneously on the all-zero input. A left-to-right scan attains both:

\[
\boxed{C(n,L)=\ell_n+n\tau+\frac{u(L-1)}v.}
\tag{7}
\]

Exact decoding copies the `n` returned membership bits; it requires linear output work. The hull decoder in Section 7 maintains the first and last positive indices using constant auxiliary storage. Equation (7) measures instrument time; it does not claim a measured human or CPU latency. The physical operation counts are `n` acquisitions, `L-1` movement steps, and one load.

Consequently the minimum-span result also gives the minimum worst-case instrument time over all allowed layouts and adaptive inspection policies.

For numerical illustration, specify a controller with `u=1 mm`, `v=100 mm/s`, `tau=0.01 s`, and `ell_n=0.20 s` for the listed fixtures. These timings are stipulated device parameters. The arbitrary-`n` theorem retains the symbolic `ell_n`; it does not infer an unbounded display's loading latency.

| `n` | Compact acquisition time | Optimal repair, exact under A and B | Uniform pitch 2, exact after (E) | Uniform pitch 3, isolated by support |
|---:|---:|---:|---:|---:|
| 5 | 0.29 s | 0.30 s | 0.33 s | 0.37 s |
| 13 | 0.45 s | 0.48 s | 0.57 s | 0.69 s |
| 17 | 0.53 s | 0.57 s | 0.69 s | 0.85 s |
| 65 | 1.49 s | 1.65 s | 2.13 s | 2.77 s |

For B and `n>=5`, the compact column is the price of an acquisition that cannot guarantee the exact-subset answer. Its minimum **correct** protocol cost is infinite under the allowed controls. For A, compact is exact and optimal.

At uniform pitch 2, an unfilled center receives at most `2b<=2a+b<1/2`; hence that comparison is valid without additional calibration. It wastes space relative to the derived repair.

### 5.2 Charge all calibration observations

The earlier singleton coupon has five glyphs and spans five positions. Its full scan costs one load, five measurements and four movement steps. The earlier three-neighbor coupon has four glyphs and spans four positions; the decisive coupon has five glyphs and spans five positions. Both ask for only the central measurement. Their loading/registration cost includes aligning that target; there is no free inter-coupon repositioning.

Under the numerical timing specification:

| Evidence | Loads | Samples | Additional movement steps | Time |
|---|---:|---:|---:|---:|
| Earlier isolated-fill scan | 1 | 5 | 4 | 0.29 s |
| Earlier three-neighbor trial | 1 | 1 | 0 | 0.21 s |
| Additional four-neighbor trial | 1 | 1 | 0 | 0.21 s |
| **All calibration evidence** | **3** | **7** | **4** | **0.71 s** |

The decision-identifying additional evidence costs **0.21 s**; the earlier evidence costs **0.50 s**. No complete native drawing is scanned for free before the charged reading.

If coupons must be printed or manually mounted, their preparation cost replaces the stated load term. The relevant glyph counts and spans are given above; those activities are not covered by the numerical controller assumption.

### 5.3 Identifying the optimum and buying the calibration are different decisions

Before the additional trial, the block-of-four repair is correct under both remaining regimes. Thus a designer can act conservatively without learning `h`.

For `N` future `n`-glyph drawings, the additional trial saves `g u/v` per drawing only when `h=0`, because then the gaps can be removed. If `pi` is the supplied prior probability of that regime, the expected net saving relative to immediately using the conservative repair is

\[
\boxed{\pi N g u/v-C_{\mathrm{cal}}.}
\tag{8}
\]

Calibration is favored by this expenditure objective exactly when (8) is positive; equality is a tie. For `n=13`, `N=100`, `pi=1/2` and the example timings, it saves `1.50-0.21=1.29 s` in expectation. This is a conditional planning calculation, not an inferred probability of reader type.

With no prior and a worst-case-over-device **total-cost** objective, performing the additional calibration is not better: its `h=1` branch pays the extra cost and still needs the conservative repair. The true optimum can be identified with one measurement, but buying that identification is not universally profitable. No expected-cost ranking is licensed without the required objective or prior.

## 6. Transfer to previously unused subsets and layouts

Theorem 1 does not enumerate subsets. Its proof bounds the signal at every center using the same local coefficients. It therefore applies to every `n`, every bit vector and every permitted arrangement, including translations and unfamiliar nonuniform gaps.

What must remain fixed is the lattice unit and phase, glyph size and fill intensity, registration, comparator threshold, finite-stencil electronics and permitted controls. On a larger modular device, the same local rule must hold across module joins. This invariance is an engineering premise; it is not established by a finite coupon.

Here are native inputs that were not used in calibration. The canonical repair (5) was chosen from the calibration output, not from these payloads.

| `n` | Native characteristic vector | Compact report under B | Repaired report under B | Hull from either report |
|---:|---|---|---|---|
| 13 | `0011011110000` | `0011111110000` | `0011011110000` | `[3,9]` |
| 17 | `00010110111000100` | `00010111111000100` | `00010110111000100` | `[4,15]` |

For the 13-glyph drawing, the true answer is

\[
S=\{3,4,6,7,8,9\}.
\]

The competing answer `S union {5}` produces the same compact report. Under the selected repair, the coordinates are

\[
(0,1,2,3,5,6,7,8,10,11,12,13,15),
\]

and the device returns the true membership vector. A moved glyph keeps its native index; a gap adds no native element.

The verifier also checks 2,000 independently generated, translated, irregular layouts of lengths up to 99. On layouts without five consecutive addressed positions it verifies exact recovery. On layouts with such a run it constructs the all-filled/one-hole collision. These computations supplement the arbitrary-length proof; they are not a statistical estimate of deployment accuracy.

## 7. Change the mathematical use without changing the physical conditions

Use the same subsets and the same drawings, but ask for the integer convex hull:

\[
H(S)=
\begin{cases}
\varnothing,&S=\varnothing,\\
\{\min S,\min S+1,\ldots,\max S\},&S\ne\varnothing.
\end{cases}
\tag{9}
\]

Let `Y={i:y_i=1}`. Under the calibrated model,

\[
\boxed{H(Y)=H(S)}
\tag{10}
\]

for every permitted layout, even when `h=1`.

**Proof.** A filled glyph is never lost. If `h=0`, there are no false positives. If `h=1`, any false positive requires all four neighboring fill positions, including filled positions strictly to its left and right. It therefore lies strictly between genuine selected indices. It cannot change the first or last selected index. An all-zero input gives an all-zero report. These statements prove (10), including the empty case. ∎

Thus compact layouts are exact for the hull task under both compatible regimes. The all-zero-versus-singleton argument still requires all `n` samples in the worst case. Compact has the smallest span and therefore the smallest instrument time.

For the pictured subset, both compact native alternatives have hull `[3,9]`. The apparent filling of index `5` impairs exact membership, count and parity, but not the hull. Nonemptiness is preserved as a further consequence. No threshold, viewing condition, exposure or inspection primitive was changed.

This is a task change on a growing set of common native inputs. It does not replace the subset with a precomputed answer badge.

## 8. Resolve the two-mark diagnostic and its response-only qualification

### 8.1 Physically visible report format

For the diagnostic's ideal instruments, compact inspection returns either the ordered pair or its count. An unequal pair gives visibly different reports, such as the two-coordinate report `(0,1)` versus the scalar `1`, if that distinction is physically exposed.

For the ordered-pair task, compact costs one inspection with the ordered instrument and cannot distinguish `01` from `10` with the count-only instrument. Spaced inspection costs two and is exact in both. For the count task, compact costs one and is exact in both. These conclusions follow by comparing actual observation equality with required-answer equality.

### 8.2 A recorded task answer can be a guess

If the record contains only the respondent's chosen pair, one correct answer does not distinguish the two accounts. Use this protocol:

1. Independently choose `01` or `10` with probability `1/2` on every trial.
2. Keep the chosen orientation hidden from the respondent except through the tested compact view. It is known to the experimenter, not disclosed in instructions.
3. Allow only the tested inspection. Ask for one of the responses `01` or `10`; record correctness and time.

A count-only observation is always `1`. Conditional on any previous history and guessing strategy, the current correct orientation remains a fair bit. Therefore

\[
\Pr(\text{all }k\text{ correct}\mid\text{count-only})=2^{-k}.
\tag{11}
\]

With a perfect ordered reader, all responses are correct. The rule “declare ordered after `k` correct answers; declare count-only at the first error” has false-ordered probability `2^-k` and false-count probability zero under these two ideal response models.

Seven successes give false-ordered probability `1/128 = 0.0078125`; ten give `1/1024 = 0.0009765625`. These are error rates of the test under a stated model, **not posterior probabilities** that the reader is count-only. Every finite all-correct record remains possible under guessing.

With early stopping, the expected sample count under count-only is

\[
\sum_{j=0}^{k-1}2^{-j}=2(1-2^{-k});
\]

under the perfect ordered reader it is `k`. Worst-case cost is `k` compact inspections, plus `k` stimulus setups and response-entry costs if all trials are needed.

### 8.3 Allowing response lapses

One error no longer excludes an ordered reader if lapses are possible. For an explicit alternative model, suppose independent ordered responses have accuracy `p>=0.9`; count-only still has accuracy `0.5` under hidden balanced orientation.

Use 25 trials and classify as ordered when at least 19 are correct. Exact binomial sums give

\[
\Pr_{.5}(K\ge19)=0.007316648960113525,
\]

\[
\sup_{p\ge.9}\Pr_p(K\le18)
=\Pr_{.9}(K\le18)
=0.00947636069150657.
\]

The executable computes these as rational sums before decimal conversion. This costs 25 exposures, setups and responses. It supports a confidence-qualified classification under the specified response laws; it does not prove a zero-error deployment guarantee or identify a perceptual cause.

For independent deployment-distributed trials with zero errors in `m` observations, the one-sided `1-delta` confidence upper bound on error probability is

\[
q\le1-\delta^{1/m}.
\tag{12}
\]

Indeed, `(1-q)^m=delta` at the boundary. With 100 zero-error observations and `delta=.05`, the bound is about `0.029513`, not zero.

Population mixtures add another ambiguity. If a fraction `pi` resolves orientation with lapse rate `eta` and the rest guesses, aggregate accuracy is

\[
p=\frac12+\pi\left(\frac12-\eta\right).
\]

Different `(pi,eta)` pairs give the same observable accuracy. Repeated answers from one person do not establish independent between-person variation. An application to people requires a stated participant population, matched task, geometry, viewing distance, fixation/eccentricity, contrast, exposure and allowed interactions, with uncertainty assessed at the relevant independent sampling unit. No human performance or causal inference is made by the device theorem.

### 8.4 The diagnostic's design also depends on the error loss

For balanced unequal pairs, let one inspection cost `t` and an incorrect answer cost `lambda`. Under count-only, compact optimal guessing costs `t+lambda/2`; spaced costs `2t`. Under ordered reporting, compact costs `t`.

Consequently the preferred layouts differ between settings only if `lambda>2t`, unless exactness is a hard constraint. At `lambda=2t`, compact and spaced tie under count-only. At `lambda<2t`, compact minimizes this expected loss under both settings. Detecting an interaction need not change a rational design choice.

## 9. General criterion, impossibility and required extra measurements

### 9.1 Interference matters exactly when it erases a required distinction

For a fixed layout/device, let `K(x)` be an actually obtainable report, or the finite transcript of a specified permitted inspection policy, and let `T(x)` be the native task. At the level of available information, a decoder exists precisely when

\[
\boxed{K(x)=K(x')\Longrightarrow T(x)=T(x').}
\tag{13}
\]

**Proof.** Any decoder gives the same answer on equal observations, proving necessity. Conversely, if (13) holds, assign to each observed value the unique task answer of its compatible inputs, proving sufficiency. Equivalently, `T=g composed with K` for a decoder `g`. For sequential controls, the same statement applies to the transcript of a fixed allowed policy; identical outcomes under every control obstruct every adaptive policy. ∎

For an effectively specified finite input family, the decoder can be constructed by a lookup table. On an infinite family, this information criterion alone makes no computability or finite-acquisition claim about an infinite list of hypothetical observations. The main device has a finite `n`-bit report and the explicit linear decoders already given.

This is independent of whether the physical interaction concerns crossings, shape, area, repeated glyphs or another encoding. The physical experiment must determine which required distinctions survive. A feature count alone does not supply those observations.

### 9.2 Identify an optimal action, not necessarily a whole reader

Let an action include the layout, inspection policy and decoder. Let `O(theta)` be the set of minimum-cost exact actions under reader setting `theta`. Given calibration transcript `D`, let `Theta_D` be all compatible settings. Assuming the minima are attained, the transcript licenses an optimal action exactly when

\[
\boxed{\bigcap_{\theta\in\Theta_D}O(\theta)\ne\varnothing.}
\tag{14}
\]

**Proof.** A member of the intersection is optimal for every remaining setting. Conversely, an action justified solely by the transcript must be optimal for each setting that could have produced it. ∎

A feasible additional trial settles the decision if each of its nonempty report branches satisfies (14). Including the decoder in the action avoids falsely declaring success when the same drawing needs incompatible decoding rules in different settings.

In the main family, the earlier region fails (14) for `n>=5`. The derived trial splits it into two regions where (14) holds. The all-zero cost witness, collision witness and span bound compute the optimal actions; they are not assumed as labels.

### 9.3 When the available trials cannot rank the options

If, beyond the already available singleton record, further calibration is restricted to at most four addressed glyphs, A and B give the same reports on **every** feasible additional calibration input. The existing singleton record also agrees. Yet their optimal exact-subset layouts for `n>=5` are different. No adaptive sequence of such restricted trials can settle the choice: induction on the transcript shows that every next observed response agrees under A and B.

The correct conclusion is then: use the conservative repair for exactness, while the need for its extra span remains unidentifiable. The additional measurement that changes this conclusion is the five-glyph central-hole trial, or a newly available measurement of prethreshold signal that establishes which side of `2a+2b=1/2` the device occupies.

Similarly, if the device is noisy rather than deterministic, a single threshold report does not establish (E) or (3) as exact inequalities. Repetition can support a probabilistic decision under stated noise laws. Exact zero-error transport would require an independently certified margin or a stronger measurement that bounds the worst-case signal relative to threshold.

If unrestricted reader behavior is allowed on untested inputs, no finite experiment proves uniform transfer to all lengths. Given any finite tested set, define a second reader that agrees there and changes its report on an untested longer input. Both fit the data and can require different repairs. Locality and stationarity, or an alternative explicit restriction/distributional guarantee, are therefore essential premises. They cannot be inferred from finite success alone.

## 10. Comparisons on the same inputs

| Baseline | What it establishes here | What it leaves unresolved |
|---|---|---|
| Ideal indexed inspection | Reading each native bit takes `n` exact ideal samples. | It omits the measured channel and movement cost; it predicts no A/B distinction. |
| Number of glyphs or filled glyphs | Compact and repaired drawings of one subset have the same counts. | Those counts are independent of `a,b`, so cannot distinguish the different optimal decisions. |
| Counts of adjacency or other incidental relations | A repair changes specified geometric relations, which can be counted exactly. | A count cannot establish harm: the same compact geometry is exact under A and lossy under B. After calibration, a derived forbidden footprint becomes useful. |
| Isolated calibration | Every singleton is exact, including its nearby empty samples. | A and B agree on all such tests; cumulative four-neighbor interference remains possible. |
| Direct testing of the complete candidate drawings | An observed error rejects the tested drawing for that task/input. | Passing finitely many arbitrary examples does not establish arbitrary-length exactness without a model. |
| Derived local calibration plus the specified device model | One additional target sample determines the regime; the proof derives exact optimal layouts and held-out consequences for all `n`. | It depends on the stated physical invariants; it supplies no human attention estimate. |

Direct task testing is not intrinsically inferior or exponentially expensive. An intelligently selected direct test can use the same central-hole witness and be equally economical. The contribution is the derivation of that witness, the necessary-and-sufficient layout condition, and its transfer proof. Merely listing all complete candidate error tables is one exhaustive alternative: for a fixed layout and `n` independent bits it has `2^n` native entries, but that is not a lower bound on every testing method. Testing every possible length by a finite list is impossible without additional structure.

The supplied project sources draw the relevant boundaries explicitly:

- The [raster evidence engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/tools/engines/raster_evidence/README.md) takes a complete finite table of source/layout/raster cases and specified sampling modes; the supplier must justify their physical realization. Its exact indexed sampling and ignored registration pigment do not measure human distraction.
- [Q108](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q108.md) synthesizes relative to finite rational grids and supplied deterministic adaptive read costs, and explicitly distinguishes that scope from an empirical reader study.
- [Judging diagram quality](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/docs/domain-problems/diagram-quality.md) separates exact counts of crossings or unused marks from empirical attention, and mathematical certificates from the cost of locating them.

The present result adds a learned interaction before optimization. It does not replace a human experiment with a nuisance weight or relabel a supplied observation table as a physical derivation.

## 11. Reproduction and verification

Run with Python 3.10 or newer; the verifier uses only the standard library:

```sh
python3 q168_verify.py --output Q168-results.json
```

The completed checks are:

- 225 admissible coefficient pairs on the explicitly bounded 0.01 grid, including 12 pairs exactly on the four-neighbor threshold; 7,200 local response cases.
- Every one of the 16,382 bit vectors of lengths 1 through 13, using 65,528 full scans across the tested device/layout combinations.
- 131,072 anchored occupancy patterns of spans 1 through 18, independently verifying the minimum span and the complete tie counts for `n=1,...,15`.
- 2,000 translated irregular layouts, with exact-recovery checks or explicit collision construction as appropriate.
- The actual calibration transcript, held-out vectors, physical costs and exact binomial diagnostic calculations.

These are finite consistency checks. Theorems 1–2 and the locality argument, rather than the finite checks, establish the continuum of admissible gains and unbounded native lengths.

To regenerate the already supplied SVG and PNG drawings, install/use `matplotlib` and run:

```sh
python3 q168_figures.py
```

The deliverable supplies the native family, feasible observations, earlier ambiguity, derived discriminating trial, complete optimum and its ties, exact information-loss witness, interpretable repair, held-out transfer, unchanged-physics task reversal, charged calibration/use costs, response-only statistical conclusions, and the exact obstruction when feasible trials cannot settle the decision.
