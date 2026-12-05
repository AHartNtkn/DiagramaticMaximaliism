# Q197 resolved · A figure learned from three observations

## Result

Six dots depict the positive divisors of 12. The reader is told that selecting two dots returns the dot for their greatest common divisor, but receives no numerical labels, coordinate law, adjacency law, or native-to-dot dictionary. Three selected input/output observations force the entire dictionary. One dot is never selected or returned; its meaning is nevertheless determined. The reader can then use the inferred arrangement to compute least common multiples, which were never demonstrated.

The result includes a source-first construction, an exact logical reader, a minimal teaching certificate, an ambiguity and repair, matched strong alternatives, a source/task change, the requested cycle accounting, and an executable verifier. It establishes conditional mathematical discoverability. It makes no claim that people spontaneously perform the deductions or learn better from this lesson than from direct instruction.

Try `Q197-reader.html` before reading the solution if an unassisted attempt is wanted. The page displays the three observations and withholds feedback and numerical labels until all answers are submitted. `Q197-figure.png` and its SVG are static records of the same encounter. `Q197-verify.py` reproduces the finite mathematical results below; `Q197-build.py` derives the layout and the selected lesson from the native table.

## 1. Specify the brief before choosing a convention

### 1.1 Native subject and use

The native set is

\[
S=D(12)=\{d\in\mathbb N_{>0}:d\mid12\}=\{1,2,3,4,6,12\}.
\]

The native operations are ordinary greatest common divisor and least common multiple, restricted to this set. The native activity is finding common divisors and common multiples. Both operations are closed on this set: a gcd divides both inputs and hence 12; an lcm of two divisors of 12 also divides 12.

The interface must support three types of work: name a selected dot's integer, locate a requested integer, and select the gcd or lcm dot of two selected dots. Let the unknown decoder be a bijection \(d:V\to S\), where \(V\) is the six displayed positions. The required outputs have these exact types:

\[
\begin{aligned}
\operatorname{name}_d(p)&=d(p),\\
\operatorname{locate}_d(s)&=d^{-1}(s),\\
\operatorname{meet}_d(p,q)&=d^{-1}(\gcd(d(p),d(q))),\\
\operatorname{join}_d(p,q)&=d^{-1}(\operatorname{lcm}(d(p),d(q))).
\end{aligned}
\]

These are different from a purely numerical request such as “compute gcd(4,6).” For that numerical request, the stipulated reader already has the necessary mathematics and needs no new convention. The experiment does not manufacture a superiority claim by denying arithmetic to a comparison condition.

### 1.2 Reader knowledge and observable acts

The reader knows the meanings of positive divisor, gcd, and lcm; can enumerate six possibilities, apply divisibility, and eliminate inconsistent assignments; can distinguish six positions and retain their identities across events; and can compare horizontal and vertical positions. Ordinary integer multiplication and powers are available to every condition, including the symbolic baseline.

These are declared prerequisites, independently of any proposed figure. They can be checked on a different integer, such as 18, and on a nonmathematical point-selection task. Passing such checks would establish the relevant prerequisites for a particular participant; no participant results are asserted here. The logical reader implemented by the verifier enumerates assignments and checks the native equations. The shorter human-executable deduction is given in Section 4.

The raw medium can draw six distinct dots at finitely specified positions, identify two selected inputs by rings, and distinguish a returned dot by a second visual state. The reader can observe only these positions, identities, selections, and returned identities. No visible distance, orientation, row, or neighboring relation initially has a native interpretation.

Available operations after learning include comparison of horizontal positions, comparison of vertical positions, and selecting a dot at the resulting coordinate intersection. These are perceptual operations, not a supplied interpretation of gcd. A finite synthesis implementation must put explicit bounds on positions, drawing length, and read-program execution; Section 7 states these conditions.

### 1.3 Access and preparation budget

For the discovery condition the designer may select three exact gcd observations. No native integer is attached to a dot during this lesson. The reader retains the figure and those three records afterward, but the gcd response service is closed until test answers are committed. Thus the reader must predict the new answer; pressing an unrestricted oracle is not a substitute for interpretation.

For the matched alternatives, use the same native brief, six positions, background mathematics, scratch paper, and test questions. Allow every condition up to 120 words of condition-specific instruction, up to three gcd records, and up to six native-value labels. This is a common resource ceiling, not a requirement to spend every resource. The direct alternatives may spend their allowance on the dictionary or formula immediately. The discovery condition spends none of its native-label allowance.

All designers receive the same complete native information and preparation tools. All readers may use the same finite deductive operations. If human preparation time is measured, give each condition the same declared time; no numerical time threshold is established by the mathematical result. The cost ledger below records actual resource consumption and the logical inference work instead of treating a common ceiling as proof of equal difficulty.

Nothing in this brief specifies the intended layout, dictionary, geometric reading law, or teaching pairs. Those are outputs of the construction.

## 2. Derive the organization from the native table

Define a native order from gcd:

\[
x\le y\quad\Longleftrightarrow\quad\gcd(x,y)=x.
\]

This is divisibility. Compute lower covers in that finite order: \(u\) is a lower cover of \(v\) when \(u<v\) and no \(w\) satisfies \(u<w<v\). The nonminimum elements with exactly one lower cover are

\[
J=\{2,3,4\}.
\]

Within \(J\), the only strict comparison is \(2<4\). Thus its chain partition of minimum size consists of \((2<4)\) and \(\{3\}\). For each divisor \(x\), count the members of each chain dividing \(x\):

\[
c(x)=|\{j\in\{2,4\}:j\mid x\}|,
\qquad
r(x)=|\{j\in\{3\}:j\mid x\}|.
\]

| Native value | Members of \(J\) dividing it | Derived coordinates \((c,r)\) |
|---:|---|---|
| 1 | \(\varnothing\) | \((0,0)\) |
| 2 | \(\{2\}\) | \((1,0)\) |
| 4 | \(\{2,4\}\) | \((2,0)\) |
| 3 | \(\{3\}\) | \((0,1)\) |
| 6 | \(\{2,3\}\) | \((1,1)\) |
| 12 | \(\{2,3,4\}\) | \((2,1)\) |

All six pairs occur. A three-column, two-row grid therefore gives a faithful use of the available coordinate operations. Its numerical rule is

\[
d(c,r)=2^c3^r.
\]

This formula is derived by the designer. It is **not** given to the discovery reader, and the reader's initial hypothesis class remains all \(6!=720\) bijections, not merely maps preserving the derived order.

The construction uses two ordered coordinates because one cannot suffice if gcd is to be coordinatewise minimum. Suppose an injective map \(f\) into a single total order preserved gcd as minimum. If \(f(x)\le f(y)\), then

\[
f(\gcd(x,y))=\min(f(x),f(y))=f(x),
\]

so injectivity implies \(x\mid y\). The total order would therefore force either \(2\mid3\) or \(3\mid2\), both false. The two-coordinate construction attains the bound. This is a minimum within the stated coordinate-minimum method, not a prohibition on a numbered line with an arbitrary decoder.

The horizontal direction, vertical direction, axis assignment, spacing, dot shape, and address letters remain conventional. The constructor selects the longer chain for the horizontal axis and uses increasing coordinates to the right and upward. Reflections and transposition give equivalent alternatives when the medium and comparison costs permit them.

## 3. The figure and the complete introduction

The positions are addressed as follows. Letters are references to visible positions, not abbreviations for native integers.

| | Left | Middle | Right |
|---|---|---|---|
| Upper row | D | E | F |
| Lower row | A | B | C |

Give the reader exactly this semantic instruction:

> The six dots denote the six positive divisors of 12, each exactly once, by one fixed assignment. Letters identify dots, not numbers. Each observation selects two dots with rings, then fills the dot for their greatest common divisor. No rule relating position to value is promised. Infer the assignment from three observations.

This instruction is a charged semantic bridge. In particular, “each exactly once,” “one fixed assignment,” and “greatest common divisor” do substantial work. The rings, returned-state cue, and stable position references also require a known interaction convention. There is no zero-instruction claim.

Show these three events:

| Observation | Selected dots | Returned dot |
|---:|---|---|
| 1 | A, B | A |
| 2 | C, D | A |
| 3 | C, E | B |

![Three recorded observations on the same six-dot figure](Q197-figure.png)

Every numeric value in the domain is known independently; none has yet been paired with a dot. F is neither selected nor returned. The reader need not know that the teacher chose a minimal identifying lesson. Only the three literal records are used as evidence.

## 4. Recover the dictionary without a geometric assumption

For each visible address P, write \(x_P=d(P)\) for its unknown native integer. These six integers are distinct. The observations say

\[
\gcd(x_A,x_B)=x_A,\qquad
\gcd(x_C,x_D)=x_A,\qquad
\gcd(x_C,x_E)=x_B.
\]

The first equation gives \(x_A\mid x_B\) and \(x_A\ne x_B\), so \(x_B\ne1\). The third equation says \(x_B\) is a proper divisor of the two distinct values \(x_C,x_E\).

Values 4, 6, and 12 do not have two distinct proper multiples in this domain. The two proper multiples of 3 are 6 and 12, whose gcd is 6, not 3. Consequently \(x_B=2\). The distinct proper multiples of 2 whose gcd is 2 are precisely 4 and 6, so

\[
\{x_C,x_E\}=\{4,6\},\qquad x_A=1.
\]

If \(x_C=6\), the second equation requires \(x_D=1\), because 1 is the only divisor of 12 coprime to 6. That contradicts \(x_A\ne x_D\). Hence \(x_C=4\), \(x_E=6\), and \(x_D=3\). The unused integer is 12, so bijectivity forces \(x_F=12\).

Thus the only interpretation is

\[
(A,B,C,D,E,F)=(1,2,4,3,6,12).
\]

No step appealed to regular spacing, visual simplicity, a low-complexity prior, or the teacher's intentions. The deduction would also work after permuting every displayed position and transporting the records accordingly.

Exhaustive consistency checking gives:

| Available evidence | Surviving bijections |
|---|---:|
| Domain and interaction contract only | 720 |
| Observation 1 | 288 |
| Observations 1–2 | 28 |
| Observations 1–3 | 1 |

One explicit rival after the first two records exchanges E and F, assigning the values \((1,2,4,3,12,6)\). It agrees with both records but says the dot for 12 is E. The third record eliminates it: gcd(4,12) would return C, whereas the observed response is B. This is a concrete ambiguity and a one-observation repair, not a presumption that a visibly regular layout must be intended.

## 5. Use the figure on unshown correspondences and operations

After identifying the dictionary, the reader can derive the geometric laws. For \(x=2^c3^r\) and \(y=2^{c'}3^{r'}\),

\[
\begin{aligned}
x\mid y&\iff c\le c'\text{ and }r\le r',\\
\gcd(x,y)&=2^{\min(c,c')}3^{\min(r,r')},\\
\operatorname{lcm}(x,y)&=2^{\max(c,c')}3^{\max(r,r')}.
\end{aligned}
\]

These statements can also be verified on the complete finite native table. The verifier checks all 36 ordered pairs for each of the three laws. They imply three useful readings of the drawing: divisibility is simultaneous coordinate comparison, gcd selects the smaller coordinate in each direction, and lcm selects the larger coordinate in each direction.

Use these held-out requests before revealing numeric labels or feedback:

| Request | Visible answer | Independent native check |
|---|---|---|
| Select the dot for lcm(3,4) | F | \(\operatorname{lcm}(3,4)=12\) |
| Predict the gcd response for E and F | E | \(\gcd(6,12)=6\) |
| Select the lcm dot of B and D | E | \(\operatorname{lcm}(2,3)=6\) |

The first request uses the dot whose correspondence was never selected, returned, or named. The second predicts an unobserved input pair. The third uses an operation that was never demonstrated. The reader page also requires all six native values, so a lucky answer to one visible-choice question is not treated as full recovery.

The figure now supports computations while it remains visible. Nothing here requires later recall after its removal; that is the different objective of the supplied Q192 package.

## 6. The exact teaching minimum

There are 15 unordered pairs of distinct dots. Repeated-input queries add no information because gcd is idempotent; reversing a pair adds no information because it is commutative. For the intended dictionary, enumerate every subset of distinct pair queries of size at most three, retain every bijection consistent with their actual outputs, and count the surviving assignments.

| Query count | Query subsets checked | Identifying subsets | Smallest surviving class |
|---:|---:|---:|---:|
| 0 | 1 | 0 | 720 |
| 1 | 15 | 0 | 36 |
| 2 | 105 | 0 | 2 |
| 3 | 455 | 7 | 1 |

The displayed three observations form the first successful triple in lexicographic address order. `Q197-build.py` selects it by this search, after deriving the grid; it is not inserted as an unexplained teaching recipe. The independent verifier recomputes the search and records all seven minimal triples.

This proves that three observations are necessary and sufficient for a **teacher-selected certificate for this intended dictionary**. By relabelling visible addresses, the two-query impossibility applies to any intended bijection. An adaptive branch with at most two queries still gives at most two distinct query constraints and cannot identify a full dictionary.

It does not follow that a learner can identify an arbitrary unknown bijection in three adaptively chosen queries. Such a learner's fixed decision tree has at most \(6^3=216\) outcome leaves, fewer than 720 dictionaries. Here the designer knows the intended dictionary and jointly chooses its figure and teaching inputs. The selected input pairs are part of the communication and are charged below.

## 7. A general design rule that precedes interpretation

### 7.1 Identifiability criterion

Fix a source, a reader repertoire, a finite set of promised typed queries \(Q\), a drawing, and every semantic assignment \(H\) allowed by the stated initial information. Do not restrict \(H\) to aesthetically preferred assignments unless that preference is independently specified and charged. For a transcript \(t\), define

\[
H_t=\{h\in H:h\text{ satisfies every literal instruction and observation in }t\}.
\]

Two assignments are task-equivalent if they give the same promised output for every \(q\in Q\). They need not be equal dictionaries.

**Criterion.** Under finite deductive reasoning, a nonempty \(H_t\) logically determines every promised output if and only if every pair of its members is task-equivalent. Meeting a separate computation budget additionally requires the cost checks in Section 7.2.

**Proof.** If the outputs agree, use any surviving assignment to calculate their common output; the actual assignment is among the survivors. If two survivors disagree on a promised query, both satisfy the complete evidence available to the reader. A single output cannot be correct under both. The pair and the distinguishing query certify ambiguity. An empty survivor set certifies an inconsistent contract or observation, not successful identification. ∎

For a fixed intended assignment \(h_*\), remove task-equivalent rivals from consideration. Each available demonstration eliminates a specified subset of the remaining rivals. The teaching problem is to choose demonstrations whose eliminated subsets cover every such rival. This is a finite hitting-set formulation. In the main example there are 719 inequivalent rivals and 15 possible gcd queries.

### 7.2 Joint construction with explicit bounds

Another designer can apply the following rule before possessing a native-to-visible interpretation:

1. Specify the native finite tables and required typed outputs. List prior knowledge and raw observations independently of the intended solution.
2. Fix bounded languages for drawings, instructions, and candidate read programs; allowable experiments; address conventions; and resource costs. Include symbolic, labelled, permuted, and direct treatments in the same comparison.
3. Enumerate candidate drawings, all allowed semantic assignments, and candidate read programs. Check every required native input against the proposed read program.
4. For each candidate intended assignment, derive the actual outcomes of possible teaching interventions. Retain rival assignments by literal consistency, not by guessing teacher intent.
5. Search for a lesson whose surviving assignments are task-equivalent. A surviving inequivalent pair is a failure certificate for that lesson. If the full permitted observation menu still leaves such a pair, that menu cannot solve the task for that drawing and reader.
6. Charge the introduction, its selected inputs and outputs, the computation needed to recover a usable reader procedure, and subsequent use. Choose a nondominated design or minimize explicitly supplied weights. Report ties.

For a decidable complete finite search, the bounds must include drawing-code length, mark count, coordinate precision, message length, experiment count or tree depth, and read-program execution steps. Every instruction must have a decidable truth condition on the finite hypothesis set. Each experiment must have a deterministic finite outcome table, or explicit bounded state/history semantics. A finite grammar alone does not impose these bounds or semantics. Require terminating programs or enforce a step limit; a program-length limit alone does not make correctness testing finite. Infinite native families require a separately justified finite quotient or a different proof.

Under these conditions, enumeration terminates. Direct checking proves soundness; enumeration of every permitted choice proves completeness **relative to the languages, reader, and budgets**. Failure of one construction is not a global impossibility result unless every admitted construction has been excluded.

A designer may not privately select a cheap decoder and then treat it as available to the reader. The decoder must be prior knowledge, explicitly communicated, or recoverable by the specified inference procedure. In this example the six assignments are recovered by the proof in Section 4; the coordinate law follows from inspecting them and is independently checked on all native pairs. A brute-force logical reader would perform at most \(720+288+28=1,036\) gcd consistency tests along the displayed transcript. That computation is not a model of spontaneous visual perception.

### 7.3 A structural construction for other finite lattice subjects

There is also a source-driven shortcut within the general search. From a proposed meet table, derive the order, calculate least upper bounds, and check lattice and distributive laws. If they hold, compute the nonzero join-irreducibles \(J\), partition them into chains, and map each native value to the lengths of the prefixes below it in those chains. Enumerate chain partitions when choosing a coordinate budget; reject this shortcut when its assumptions or output budget fail.

In a finite lattice, the nonminimum elements with a unique lower cover are exactly the join-irreducibles. If u is the unique lower cover of x, every strict predecessor of x is at most u, so a join of strict predecessors cannot equal x. Conversely, if distinct lower covers u,v exist, their join is x: a smaller join would lie above u below x and force it to equal u, contradicting the distinct maximal strict predecessor v. A nonminimum element has at least one lower cover by finiteness. This proves the equivalence used in the table construction.

Here is the remaining proof, so the construction does not rely on a supplied geometric interpretation. In a finite distributive lattice:

* Every value \(x\) is the join of the join-irreducibles below it. Induct on the number of strict predecessors. A nonzero value that is not join-irreducible is a join of two strictly smaller values, to which induction applies.
* A join-irreducible \(j\) is join-prime. If \(j\le a\vee b\), distributivity gives \(j=(j\wedge a)\vee(j\wedge b)\); join-irreducibility forces \(j\le a\) or \(j\le b\).
* Consequently \(I(x)=\{j\in J:j\le x\}\) determines \(x\), and every downward-closed subset \(I\) equals \(I(\bigvee I)\). The reverse inclusion follows from join-primality and downward closure. The empty subset corresponds to the minimum.
* Meet corresponds to intersection of these subsets, and join to union. Intersecting a downward-closed subset with a chain gives a prefix; its length therefore converts meet and join into coordinatewise minimum and maximum.

Comparisons between different chains can restrict which coordinate tuples are valid. A full rectangle is justified here because \(\{2<4\}\) and \(\{3\}\) have no comparisons between them. It must not be assumed for every chain partition of every subject. The shortcut certifies its outputs; the bounded enumeration supplies general completeness within the chosen design language.

## 8. Charge the introduction and its assumptions

Keep different resources separate unless an application provides exchange rates.

| Resource | Charge or scope in this construction |
|---|---|
| Native mathematics | The independently specified domain and native gcd/lcm knowledge, available to every treatment |
| Semantic bridge | The entire quoted instruction, including bijectivity, fixed assignment, and identification of the returned state with gcd |
| Visual interaction | Stable addresses, two selected-input cues, returned-state cue, and identity across events |
| Figure | Six dots, six optional address letters, their coordinates, and the response mechanism; no numerical labels in discovery |
| Demonstration selection | The chosen input pair for each of the three records |
| Demonstration outcomes | Three returned-dot identities; no extra offscreen examples |
| Decoder acquisition | The finite deduction in Section 4, or charged exhaustive consistency checking |
| Use after learning | Two coordinate extrema plus intersection selection for a gcd/lcm dot; numerical identification also requires the recovered dictionary or formula |
| Designer computation | Native order/cover calculation and the finite candidate/teaching search; the search has 720 candidate dictionaries and 15 queries |
| Human acquisition | Unmeasured; operation counts are not times or success probabilities |

For one explicit serialization, order the 15 possible distinct input pairs and encode a selected pair with four bits. Encode a returned dot with three bits. The three complete observation records then require 21 payload bits, before the source, interaction, event framing, and message-decoder conventions. This is an actual fixed-field encoding, not a lower bound on all possible encodings.

For comparison, a rank among 720 permutations fits in ten bits if the reader already has the corresponding permutation-unranking procedure and native/visible enumeration conventions. Those preparations and its decoding work must be charged. Conversely, a short formula can specify an entire structured dictionary. Neither the 21-bit record format nor a uniform prior proves that the three-observation lesson is the globally shortest introduction.

The reader does not exploit a rule such as “the teacher always picks a minimal lesson.” Adding that rule would alter the initial knowledge and its cost. The present proof uses only consistency.

### Exact choice when labels and observations have different prices

Extend the intervention menu to permit an independently known native-value anchor on one dot. Exhaustive search gives these and only these nondominated pairs of counts:

| Native anchors | Gcd observations | Example |
|---:|---:|---|
| 0 | 3 | The main lesson |
| 1 | 2 | A=1; then (C,D) returns A and (C,E) returns B |
| 3 | 1 | A=1, B=2, F=12; then (D,E) returns D |
| 5 | 0 | Name any five dots; infer the sixth by bijection |

Let \(a>0\) price one complete anchor and \(g>0\) one complete observation, including addressing and event-type conventions where relevant. The exact optimum **within this intervention menu** is

\[
\min\{3g,\ a+2g,\ 3a+g,\ 5a\}.
\]

Three observations are strictly best when \(a/g>1\); one anchor plus two observations is strictly best when \(1/2<a/g<1\); five anchors are strictly best when \(a/g<1/2\). There are ties at the boundaries. Three anchors plus one observation only attains the minimum in the tie at \(a/g=1/2\). The type of introduction therefore depends on which independent observations are cheap. This calculation does not exclude a cheaper direct formula from a larger message language.

## 9. Strong alternatives under the same allowance

The complete treatments are in `Q197-baselines.md`. Every treatment receives the same native source, the same permitted resources, and both numerical and diagram-interpretation tests. The direct condition is given a dictionary for the latter; it is not deliberately deprived of the information needed to succeed.

Actual condition-specific instruction lengths and interventions are:

| Treatment | Instruction words | Gcd records | Individually stated native-to-dot pairs |
|---|---:|---:|---:|
| Discovery | 52 | 3 | 0 |
| Reflected discovery | 52 | 3 | 0 |
| Coordinate formula | 52 | 0 | 0; the formula specifies the entire dictionary |
| Fully labelled grid | 44 | 0 | 6 printed labels |
| Direct instruction | 49 | 0 | 6 assignments stated in row order |

Word counts use whitespace separation and exclude the common native brief, interface help, control labels, and test prompts. Labels and recorded input/output events are charged separately, so a zero in the individual-pair column is not a claim that a formula conveys no dictionary information. The complete messages are checked in `Q197-ui-validation.json`. These counts do not estimate comprehension effort.

### 9.1 An equally correct and equally cheap depiction

Reflect the diagram horizontally. Its decoder is

\[
d_{\mathrm{mirror}}(c,r)=2^{2-c}3^r.
\]

Gcd now takes the larger displayed column and the smaller row; lcm takes the smaller column and the larger row. Both still require two coordinate comparisons when minimum and maximum have equal cost. Transporting the observations yields (C,B)→C, (A,F)→C, and (A,E)→B, with exactly the same survivor counts. The reflection is as correct, as discoverable under the stated evidence, and as cheap to use in this primitive model.

More generally, let \(\sigma\) permute the six visible positions. Replace a decoder \(d\) by \(d\circ\sigma^{-1}\) and every observation \((p,q)\mapsto r\) by \((\sigma p,\sigma q)\mapsto\sigma r\). This bijects the candidate sets and preserves every consistency test. If observation and use costs are invariant under \(\sigma\), every transported protocol has identical cost. Thus a preference for one layout vanishes rigorously in that model. Geometry alone contributes no identifying information when all bijections are initially allowed.

### 9.2 A concise permuted competitor

Shift only the upper row one column to the right, cyclically. Its decoder is

\[
d_{\mathrm{shift}}(c,r)=2^{(c-r)\bmod3}3^r.
\]

The native values by position become \((1,2,4,12,3,6)\). This is a short rule, not a random lookup table. Its transported observations again leave 720, 288, 28, and 1 candidates. A reader can undo the shift, apply the coordinate extrema, and shift the answer back. Charge its subtraction/modular reductions and inverse coordinate map explicitly; do not replace it with a fictitious six-entry memorization burden. No human timing comparison follows from this operation count.

### 9.3 A concise complete symbolic explanation

Give this instruction directly:

> Number columns 0, 1, 2 from left to right and rows 0, 1 from bottom to top. The dot in column c and row r denotes 2^c times 3^r. To find a GCD dot, take the smaller column and smaller row. For an LCM dot, take the larger column and larger row.

The factor assignment, origins, and directions are all stated. This gives the complete dictionary and use rule immediately. It may be preferable to the discovery lesson for a reader fluent in the notation.

An exact bounded meaning of “best concise” is available instead of an unsupported universal shortest-text claim. Fix the arithmetic expression grammar with leaves c, r, and constants 0 through 12; binary addition, multiplication, and nonnegative integer power; and all intermediate values between 0 and 4096 on the six coordinates. Count binary operations. Define \(0^0=1\) for this grammar. Exhaustive semantic enumeration shows that no expression with zero, one, or two operations denotes all six correct values. The formula \((2^c)(3^r)\) uses three operations, so it is minimum-size in this grammar, with seven syntax-tree nodes. `Q197-symbolic.py` supplies the complete reproducible enumeration.

That grammar is explicit rather than universal. It does not establish minimum English word count, minimum human effort, or superiority to primitive dictionary lookup, a different expression vocabulary, or printed labels. The bounded optimization prevents a weak symbolic baseline; it cannot make the notion of shortest explanation independent of a language.

### 9.4 Labelled and direct treatments

A fully labelled grid prints 1,2,4 on the lower row and 3,6,12 on the upper row. Alongside it, state the coordinate extrema rule. Its labels and instruction fit the common allowance, and there is no acquisition ambiguity.

A direct treatment gives the same six assignments and permits ordinary arithmetic. It can compute a requested native gcd/lcm, then locate the answer. Alternatively it can use the same coordinate rule. For purely numerical questions, no new visual convention is needed at all. For visible-input questions, the explicit dictionary makes the comparison genuinely eligible.

The result is therefore a complete discovery construction, with a grid whose learned readout uses available spatial operations. It is not a theorem that discovery is preferable to telling. Informational equivalence and computational equivalence depend on the permitted operations; the distinction is also central to Larkin and Simon's analysis [S1]. That paper does not test this lesson or establish its acquisition speed.

## 10. Change the source or the promised use

Replace 12 by 6. The native values are \(\{1,2,3,6\}\). Put A,B on the lower row and C,D on the upper row, with intended values \((1,2,3,6)\). A single observation selecting B,C and returning A leaves exactly two dictionaries:

\[
(1,2,3,6),\qquad(1,3,2,6).
\]

To see why, a gcd distinct from both inputs requires two incomparable proper values. In this domain the only pair is \(\{2,3\}\), whose gcd is 1; the remaining dot must denote 6.

The native permutation \(\tau\) exchanging 2 and 3 and fixing 1 and 6 preserves gcd:

\[
\tau(\gcd(x,y))=\gcd(\tau x,\tau y).
\]

Hence \(d\) and \(\tau\circ d\) induce exactly the same visible gcd function. Every future gcd observation has the same output under both, even if queries are chosen adaptively. The complete table cannot distinguish them.

For the task “locate the named integer 2,” the two dictionaries are inequivalent. Add one independently identified prime anchor, for example B=2. This resolves the ambiguity; an anchor for 1 or 6 does not. Thus changing the native source requires a different kind of introduction, not simply more of the original observations.

For the task “select the gcd or lcm dot of these selected dots,” the two dictionaries are equivalent. The same prime swap also preserves lcm, so both give every required visible output. The single observation is already sufficient and no prime anchor should be added for identifiability. Changing the promised use changes which ambiguities matter.

The asymmetry between the two prime-exponent chains for 12 makes its full gcd structure rigid. Equal chain lengths for 6 permit the prime swap. This is a structural reason for the change, not a report of a human preference.

## 11. The cyclic control, with its information charged

Let native states be \(s_0,\ldots,s_{n-1}\), with \(s_i\) succeeded by \(s_{i+1\bmod n}\), and let displayed vertices have cyclic addresses \(v_0,\ldots,v_{n-1}\), where \(n\ge3\).

If the instruction promises that successor always takes one adjacent step in a globally consistent direction, every dictionary has the form

\[
s_i\longmapsto v_{a+\varepsilon i\bmod n},
\quad a\in\mathbb Z/n,\quad\varepsilon\in\{+1,-1\}.
\]

There are exactly \(2n\) such dictionaries. Naming the vertex for \(s_0\) leaves two directions; showing its successor selects one. With only bijectivity, there are \(n!\) dictionaries, \((n-1)!\) after one named vertex, and \((n-2)!\) after assigning its distinct successor. The last count is one for n=3, but exceeds one for every n≥4.

The adjacent-step law is an explicit instruction that restricts the hypothesis class. Charge its literal description and the decoder's understanding of adjacency and consistent direction. Under the additional modeling choice of a uniform prior on all \(n!\) dictionaries, learning that the structural law holds contributes event information

\[
\log_2\frac{n!}{2n}.
\]

Within that class, a named initial vertex contributes \(\log_2 n\) bits and the direction contributes one bit. These quantities sum to \(\log_2(n!)\). They are prior-dependent uncertainty reductions, not lower bounds on the length of the literal phrase “adjacent in a consistent direction.” A short law can specify a highly selective regularity. For n=3, the structural restriction removes nothing because \(3!=2\cdot3\).

Conversely, nonadjacent competitors can be concise. For n=7, the dictionary \(s_i\mapsto v_{2i\bmod7}\) has a short arithmetic description and successor advances two displayed steps. It is not a randomly chosen 7-entry codebook. Price its multiplier, modular arithmetic, origin, and role assignment against the corresponding costs of the adjacent rule.

The control therefore checks accounting. It does not establish discovery because its useful geometric law is supplied in the instruction. In the six-dot construction, gcd-as-coordinate-minimum is withheld and derived only after literal observation identifies the dictionary.

## 12. Verification, evidence boundary, and requirement coverage

Run from the extracted package:

```bash
python3 Q197-build.py
python3 Q197-verify.py --materials Q197-synthesis.json --output Q197-verification.json
python3 Q197-symbolic.py --output Q197-symbolic-verification.json
```

The build command requires Matplotlib; the two mathematical verification programs use only Python's standard library. The builder computes the native order, lower covers, join-irreducibles, chain coordinates, all candidate dictionaries, and the shortest successful teaching sets before rendering. The verifier derives gcd/lcm independently from divisibility and cross-checks the generated point coordinates and literal demonstration records.

Verified finite claims include all 720 dictionaries; all 576 query subsets through size three for the intended dictionary; the exact anchor/observation Pareto frontier; all 36 native pairs for each coordinate law; transported mirror and cyclic-row-shift readings; the four-state ambiguity, full-table invariance, and prime anchor; and all cycle permutations for n=3 through 8. The mathematical arguments above establish the stated general claims; finite enumeration checks the concrete implementation and optima.

The arithmetic-expression verifier evaluates every bounded semantic vector with at most two binary operations and checks the three-operation formula. Keeping one expression per semantic vector at each cost is sound because all permitted operations depend only on those six evaluated values.

The interactive reader supplies the promised observation/access restriction and held-out questions. Automated browser checks can establish that the page follows that protocol, but cannot establish that a human learns its meaning. No human acquisition, timing, preference, or spontaneous-adoption result is asserted.

| Request in Q197 | Resolution |
|---|---|
| Start before choosing a convention | Independent source, typed use, prerequisites, medium, and resource ceiling in Section 1 |
| Derive arrangement and introduction together | Native-table chain construction plus exhaustive teaching search in Sections 2 and 6 |
| Keep the operative interpretation withheld | All 720 bijections retained initially; no coordinate law in the learner instruction |
| Price the anchor itself | Semantic bridge, bijection, selection/response cues, addresses, and chosen records charged in Section 8 |
| Demonstrate unshown native use | Untouched F, new input pair, and undemonstrated lcm in Section 5 |
| Distinguish only task-relevant readings | Exact task-equivalence criterion and the divisor-of-6 example |
| Handle ambiguity and repair | E/F rival after two records; prime-swap obstruction and the required anchor after a source change |
| Compare strong alternatives | Equal-cost reflection, concise row permutation, minimum bounded arithmetic formula, full labels, and direct arithmetic |
| Show dependence on source/use/background | D6 changes the anchoring requirement; task quotient can remove it; known formulas/direct labels change acquisition cost |
| Account for the cyclic control | Exact counts, literal-message versus uncertainty accounting, and concise nonadjacent competitor |
| Separate identifiability from people adopting it | Conditional proof only; no empirical learning claim |

## Sources and relation to the supplied project work

**[P1]** [Derive a dictionary between native views, commit 9bc7ba3](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/tools/engines/view_dictionaries/README.md). This engine takes native preservation laws and observations as inputs, retains compatible dictionaries, and resolves query-relevant ambiguity. Here the source-to-layout construction and choice/cost of the teaching observations are additionally explicit; the reader is not given the coordinate law.

**[P2]** [Derive a notation that another author can use, commit 9bc7ba3](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/tools/engines/public_notations/README.md). This engine separates native operations from raw writable/scannable marks and prices physical action. Its README excludes codebook-distribution and computation costs from its finite objective. Those costs are explicit in the present acquisition problem.

**[P3]** [Q192 package, commit 24f22dd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/responses/pending/Q192-package.zip). The package supplies a legend-bearing teaching figure and tests recovery of a native strategy after the teaching materials are removed. Q197 instead keeps the figure available and asks the reader to identify its withheld dictionary while using it. The three project sources were read at the specified commits.

**[S1]** Jill H. Larkin and Herbert A. Simon (1987), “Why a Diagram Is (Sometimes) Worth Ten Thousand Words,” *Cognitive Science* 11, 65–99. [University-hosted paper](https://mechanism.ucsd.edu/bill/teaching/F12/cs200/Readings/larkin.whyadiagramissometimesworth.1987.pdf). Used only for the distinction between informational equivalence and computation under specified operators. It provides no experimental evidence about this new figure.

All construction-specific mathematical claims are proved above or exhaustively reproduced by the supplied complete code. No historical novelty claim is made for divisor lattices, their coordinate structure, or teaching-set enumeration.
