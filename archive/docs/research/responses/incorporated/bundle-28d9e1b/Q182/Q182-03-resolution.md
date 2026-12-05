# Q182 round 03 — Draw the complete obstruction, not just the specimen

## Result

The design principle is to derive a complete native description of cases with no required witness, then choose a graphical operation that exposes why those cases can or cannot be assembled. The drawing must show the scope of permitted alternatives. A specimen remains useful for decoding the native subject, but does not carry the universal inference by itself.

For the native fragment developed here, power laws on a total finite operation determine all possible orbit lengths. The existential predicate determines which of those lengths supply witnesses. The remaining lengths describe every possible witness-free model by exact population accounting. That calculation gives a reason to select segmented lengths and concatenation, and determines every permitted cut and every necessary remainder in the figure.

The independent brief asks about thirteen states and the laws $p^{84}=\mathrm{id}$ and $p^{140}=\mathrm{id}$. The conclusion is that some state returns after two applications. The figure derived below exposes why every legal case has such a state, why the particular witness in the specimen need not persist, why a newly allowed orbit length defeats the inference without changing the specimen, and why a different power law leaves the entire legal class unchanged at this cardinality.

The result is complete for the native syntax in Section 1. It does not claim a universal depiction algorithm for arbitrary mathematics or a uniquely forced physical medium.

## 1. Procedure and native applicability, before the brief

The separately recorded procedure is Q182-03-procedure.md, with SHA-256:

    940229b61ad5049a38354da2ba732d1a248f746b958c4578eff69a820f352752

An independent agent specified the exact native brief after reading and verifying that procedure. The method was known; this is not a historically blinded experiment. The source data and expected audit results are separate files. No diagram, cycle decomposition, freedom list or expected verdict is supplied to synthesis.

### 1.1 Native inputs

The input gives a finite cardinality $n$, optionally an exhaustive enumeration of a set $S$ of that size, and one total operation $p:S\to S$. Its class is defined by positive global power laws

\[
p^{k_1}=\mathrm{id},\ldots,p^{k_t}=\mathrm{id}.
\]

The target has the form

\[
\forall p\text{ satisfying the laws},\quad
\exists x\in S\quad \phi(p,x),
\]

where $\phi$ is a Boolean formula of atoms $p^r(x)=x$, with nonnegative integer exponents. Several separately quantified witnesses are separate obligations. A conjunction under one existential quantifier retains one native state.

A supplied specimen is one member to illustrate and inspect. It does not restrict the universally quantified $p$ to that one table. No symbolic proof is supplied with the independent brief.

The physical resources are distinguishable marks, lengths, and adjacency on a page. No interval encoding, palette, modular pattern, arrangement of cases, or witness label is input. The choice to realize additive population by scalar length and concatenation is made after the native reduction, and is charged as a generic physical convention.

The applicability test checks the native syntax, positive global exponents, finite exhaustive cardinality, and any specimen's totality and satisfaction of the laws. An unsupported input is distinct from a false target. A specimen violating its stated laws is inconsistent input.

### 1.2 Native analysis

1. Derive that $p$ is invertible: any global law $p^k=\mathrm{id}$ gives the two-sided inverse $p^{k-1}$.
2. Derive its partition into disjoint finite orbits. Calculate every allowed least return length
   \[
   L=\{d:1\le d\le n,\ d\mid \gcd(k_1,\ldots,k_t)\}.
   \]
3. Evaluate the witness formula at each $d\in L$, interpreting a return atom as $d\mid r$. Let $G$ be the lengths satisfying the whole predicate and $D=L\setminus G$.
4. Prove that the witness-free native models are exactly multisets of lengths in $D$ summing to $n$, up to relabelling. This is a complete description, including disconnected orbits absent from the supplied specimen.
5. Decide whether such a multiset exists. Retain a complete certificate of impossibility or a concrete native countermodel.
6. Distinguish invariant changes from legal variations. State renaming, cyclic starting position and orbit order preserve the return predicates. Changing orbit multiplicities subject to the allowed lengths and total produces other legal models, which the universal certificate must cover; it need not preserve a particular model's witness set.

### 1.3 From that evidence to a drawing

The native obstruction is exact additive population. Require a physical operation that represents disjoint assembly without losing or duplicating a state. Choose one positive unit of length per state, and realize disjoint assembly by concatenation without gaps or overlap. Additivity then determines the segment lengths:

\[
h(0)=0,\quad h(a+b)=h(a)+h(b)
\quad\Longrightarrow\quad h(d)=d\,h(1).
\]

This does not prove that all media must use intervals. It gives a reason to choose a one-dimensional segmented construction, and fixes its quantitative interpretation once that generic convention is chosen. The design objective is to make one additive quantity and every partial assembly comparable by adjacency and aligned endpoints. Dot arrays or area dissections are possible alternatives; scalar length avoids adding an auxiliary height or an area interpretation for this particular quantity.

For universal existence, temporarily exclude lengths in $G$ and ask whether lengths in $D$ can exactly account for all $n$ states. The method derives the complete allowed-length palette and all residual choices:

\[
s\xrightarrow{\ d\ }s-d
\qquad(d\in D,\ d\le s).
\]

Every transition is drawn as a $d$-unit segment next to the $s-d$ units still unassigned. Equal residuals may be merged because their future possible assemblies depend only on $s$ and $D$. This diagram is the space of partial assemblies, not a history of the producer's search.

If a common divisor $m>1$ of every length in $D$ does not divide $n$, a shorter diagram can group every permitted segment into $m$-unit groups and expose the unmatched residue of the total. Otherwise the method uses the complete residual diagram. The choice between these readings is computed from the native obstruction.

If a complete assembly exists, one shortest assembly suffices for a counterexample figure. If none exists, all permitted continuations must be covered. These different evidential burdens follow from the target's quantifiers.

## 2. The independently specified brief

The set is $S=\{0,\ldots,12\}$. The operation is total and satisfies

\[
p^{84}=\mathrm{id}_S,\qquad p^{140}=\mathrm{id}_S.
\tag{1}
\]

The claim is

\[
\forall p\text{ satisfying (1)},\quad
\exists x\in S\quad p^2(x)=x.
\tag{2}
\]

A witness is one native state that returns to itself after two applications. It need not have least return length two: a fixed state also qualifies.

The supplied specimen is the complete table below. Position $i$ supplies $p(i)$:

    [6,5,4,0,1,3,2,9,10,8,7,12,11]

It has the orbits

\[
(0,6,2,4,1,5,3),\qquad
(7,9,8,10),\qquad
(11,12).
\tag{3}
\]

These orbits are derived from the table, not supplied to the designer.

The independent source also specifies two changes of scope, retaining that entire identical table:

- Drop the law with exponent $140$, keeping only $p^{84}=\mathrm{id}$.
- Replace the two laws with $p^{476}=\mathrm{id}$.

It additionally asks for separately quantified return-two and return-seven witnesses, their common-witness variant, and a fresh legal specimen. Those controls are used below.

The native source file is Q182-03-independent-inputs.json. Its SHA-256 is:

    0aeec3ce59c88cb924735759941b107664ccbb6d4353b7b53e963e13f96310ca

## 3. Complete native reduction

### 3.1 Orbits and return lengths

Because $p$ has an inverse, its forward orbit from any $x$ is periodic without a transient prefix. More explicitly, finite cardinality gives a repetition $p^i(x)=p^j(x)$ with $i<j$. Applying the inverse of $p^i$ gives $p^{j-i}(x)=x$. Let $d$ be the least positive return time. The states

\[
x,p(x),\ldots,p^{d-1}(x)
\]

are distinct; a repetition among them would give a smaller positive return by the same argument.

If two such orbits meet, applying powers of the bijection shows that their state sets are equal. Thus these sets partition $S$. For every exponent $r\ge0$, division $r=qd+t$, $0\le t<d$, gives

\[
p^r(x)=p^t(x),\qquad
p^r(x)=x\iff t=0\iff d\mid r.
\tag{4}
\]

In particular, every orbit length divides each global exponent. Conversely, any disjoint union of cycles whose lengths divide those exponents satisfies every global law. These implications prove the stated formula for $L$ and its completeness.

### 3.2 The quotient used by the figure

Two permutations on an $n$-element set are related by a bijective relabelling if and only if their multisets of orbit lengths agree. One direction follows because relabelling preserves iteration and least return lengths. For the other direction, pair equal-length orbits and map their states position by position around each cycle. The resulting bijection $h$ satisfies $hp=qh$.

The universal certificate uses this explicit quotient by conjugacy. It does not claim that a list of lengths identifies a labelled permutation. A labelled specimen remains decodable: its labels are placed in successor order on each segment, with the last position returning to the first.

The witness predicate is preserved by this quotient. Equation (4) evaluates every atom on one length $d$, and Boolean combinations preserve that interpretation. When one existential state occurs in several atoms, all atoms are evaluated on the same $d$.

### 3.3 Exact existence theorem

Write

\[
\langle D\rangle
=\left\{\sum_{d\in D}a_d d:\ a_d\in\mathbb N\right\},
\]

including the empty sum $0$. Then

\[
\boxed{
\forall p\text{ satisfying the laws}\ \exists x\,\phi(p,x)
\quad\Longleftrightarrow\quad
n\notin\langle D\rangle.}
\tag{5}
\]

If a legal model has no witness, each of its orbit lengths lies in $D$, and the disjoint partition gives a sum equal to $n$. Conversely, such a sum constructs a model by assigning exactly $d$ distinct labels to each requested $d$-cycle. Every global law holds, and every state fails the witness predicate. Both directions are constructive.

For $n=0$, the empty permutation is a legal model and has no existential state. The empty sum makes the right-hand side false, as required. For $D=\varnothing$ and $n>0$, no witness-free model exists. These are handled explicitly rather than omitted from the graphical claim.

### 3.4 Exact residual certificate

Set $A_0=\mathrm{true}$ and, for $s>0$, define

\[
A_s=\bigvee_{\substack{d\in D\\d\le s}}A_{s-d}.
\tag{6}
\]

Induction on $s$ proves $A_s$ exactly when $s\in\langle D\rangle$: a nonempty assembly has a first segment $d$, leaving an assembly of $s-d$; conversely append that segment to any such assembly. All transitions strictly decrease the residual, so there is no unexamined cyclic behavior in this certificate.

The reader's residual diagram displays precisely these alternatives for every state reachable from $n$. Reordering disjoint cycles merely changes the order of removals. When two orders reach the same residual, their remaining possibilities coincide. Merging those residuals is therefore sound. No cyclic order or native witness identity is identified by this merge; it is a quotient of partial population assemblies.

## 4. Deriving the figure for the brief

The global exponents give $\gcd(84,140)=28$. The allowed lengths at size thirteen are

\[
L=\{1,2,4,7\}.
\]

The target atom is return after two applications, so

\[
G=\{1,2\},\qquad D=\{4,7\}.
\tag{7}
\]

The one-state possibility must appear even though the specimen has no fixed state. Omitting it would falsely suggest that a two-state orbit is mandatory.

The two lengths in $D$ have gcd one, and one is even while the other is odd. The procedure therefore does not choose a parity or common-divisor argument. Exact nonnegative accounting matters.

The complete residual alternatives are:

| Unassigned states | Permitted next nonwitness orbit | Remaining states |
|---:|---:|---:|
| 13 | 4 | 9 |
| 13 | 7 | 6 |
| 9 | 4 | 5 |
| 9 | 7 | 2 |
| 6 | 4 | 2 |
| 5 | 4 | 1 |

Residuals $1$ and $2$ admit neither a four-state nor a seven-state orbit. There is no zero residual.

Every segment in the figure has exactly its native number of unit positions. Every possible next segment that fits is drawn. The branches are therefore not selected examples: they exhaust the ways to start and continue a witness-free assembly.

![The original scope, its complete lawful-length palette, and every witness-free residual choice](Q182-03-core-figure.png)

A reader can now infer (2): a legal operation partitions all thirteen states into permitted orbits. If none of those orbits supplied a witness, the complete residual diagram would have a route to zero. It has none. Therefore at least one orbit has length one or two, and any state in that orbit returns after two applications.

The direct arithmetic version is $4a+7b=13$. Necessarily $b=0$ or $b=1$. These leave $13$ or $6$, neither a multiple of four. The diagram exposes the same finite obstruction through exact lengths and all alternatives. The native algebra establishes the correspondence; the visible accounting supplies the final impossibility.

## 5. What is free, necessary, or incidental

The method derives the following distinctions from the quotient and the assembly theorem:

| Feature | Status for this inference | Native justification |
|---|---|---|
| Thirteen states in total | Necessary premise of this certificate | Exact completion is tested at residual $13$ |
| Allowed orbit lengths $1,2,4,7$ | Necessary scope information | Derived from the global power laws and size bound |
| Which labels lie in an orbit | Free under relabelling | Conjugacy preserves all return predicates |
| Where a cycle is started in its written order | Incidental | Rotating the same cycle list gives the same native permutation |
| Order and page positions of disjoint orbit segments | Incidental | Disjoint union and the sum of lengths are unchanged |
| Orbit lengths actually present in the specimen | Variable within the class | Any multiset from $L$ summing to thirteen constructs a legal model |
| Presence of a two-state orbit | Not forced | The fresh $4+4+4+1$ case has none |
| Presence of a fixed state | Not forced | The original $7+4+2$ specimen has none |
| At least one length-one or length-two orbit | Forced | No complete assembly from $D=\{4,7\}$ exists |
| The particular witness labels $11,12$ | Not uniform | A different legal case has unique witness $0$ |
| Colour, unit scale, and decorative spacing | Incidental if the legend and exact counts remain readable | They are absent from the native accounting condition |

There are twenty-two conjugacy classes of legal operations in this scope, obtained from

\[
a_1+2a_2+4a_4+7a_7=13.
\]

For $a_7=0$, the possibilities for $a_4=0,1,2,3$ give respectively $7,5,3,1$ choices of $a_2$, with $a_1$ determined. For $a_7=1$, $a_4=0,1$ gives respectively $4,2$ choices. Their total is $22$.

The supplied specimen occupies one of those classes. Relabelling it never reaches the other twenty-one. The proof diagram covers them through the complete length description, rather than through an animation path from that specimen. The all-fixed identity model, the fresh case with one fixed state, and models with several qualifying orbits are all included.

## 6. Change the legal scope, keep the entire specimen

![The same specimen under three native scopes, with derived palettes and complete accounting](Q182-03-scope-figure.png)

### 6.1 Dropping one law changes the warrant

Keep exactly the table (3) and the same existential target, but impose only

\[
p^{84}=\mathrm{id}.
\tag{8}
\]

The specimen still satisfies the premise and still has witnesses $11,12$. None of its native observations changes.

The procedure nevertheless recomputes the permitted lengths:

\[
L'=\{1,2,3,4,6,7,12\},\qquad
G'=\{1,2\},\qquad
D'=\{3,4,6,7,12\}.
\]

The additional lengths must become visible even though they are absent from the unchanged specimen. A complete witness-free assembly is now

\[
13=7+6.
\]

Assign seven labels to a seven-cycle and the remaining six labels to a six-cycle. Both lengths divide $84$, and neither divides $2$. Thus the universal conclusion is false in the enlarged class.

The first lost premise is precise: the six-cycle does not satisfy $p^{140}=\mathrm{id}$, because $140$ has remainder two modulo six. Totality, bijectivity and the thirteen-state census remain valid. The failed inference is not blamed on an accidental layout change.

For the negative reading, one complete legal witness-free assembly is enough. The reader need not inspect every counterexample. The figure can therefore use a shortest complete assembly here while retaining all alternatives for the positive impossibility certificate.

### 6.2 A law change whose warrant survives

Again keep the same specimen and target, but use

\[
p^{476}=\mathrm{id}.
\tag{9}
\]

Since $476=28\cdot17$, the divisors at most thirteen are again exactly $1,2,4,7$. The procedure derives the same $L,G,D$ and the same complete residual diagram.

This is stronger than the observation that both claims happen to be true. The legal classes themselves are equal at size thirteen, because both are exactly permutations whose orbit lengths belong to that set. The new factor $17$ admits no additional orbit in thirteen states.

The size bound matters: on seventeen states, a seventeen-cycle satisfies (9) and not (1). The figure communicates its thirteen-state scope rather than extrapolating the equality of classes to every cardinality.

## 7. Witnesses may change; quantifiers may not

### 7.1 A fresh legal case

The independent fresh table is:

    [0,4,5,6,7,8,9,10,11,12,1,2,3]

It has three four-state orbits and the fixed state $0$. Every length divides both original exponents. The residual accounting predicts that a qualifying orbit is required; the displayed one-state orbit supplies it.

Its only return-two witness is $0$. The original specimen's witnesses were $11,12$, which now belong to four-state orbits and are not return-two witnesses. Neither the witness label nor its multiplicity survives, while the existential conclusion does.

This is a test against the native mathematics: evaluate the original target at every native state in each table, and compare it with the decoder's proposed witness set. It is not a claim about what an untested person will notice.

### 7.2 Separate witnesses versus one common witness

On the original class, consider

\[
\forall p\quad
(\exists x\ p^2(x)=x)\ \land\
(\exists y\ p^7(y)=y).
\tag{10}
\]

The first obligation has $D=\{4,7\}$ and uses the complete residual figure. For the second, good lengths are $\{1,7\}$ and bad lengths are $\{2,4\}$. Every bad segment has even length, while the total is thirteen. The procedure selects the shorter modular reading for that obligation. Hence (10) is true.

Now move both atoms under one existential:

\[
\forall p\quad
\exists z\ (p^2(z)=z\land p^7(z)=z).
\tag{11}
\]

The conjunction is evaluated on the same least return length. That length must divide both $2$ and $7$, so only length one qualifies. The bad lengths become $\{2,4,7\}$, and

\[
13=7+4+2
\]

is a complete witness-free assembly. The original specimen itself refutes (11): its return-two witness set is $\{11,12\}$, and its return-seven witness set is $\{0,1,2,3,4,5,6\}$. They have empty intersection.

The drawing must consequently mark the entire allowed witness alternatives for each obligation, and must combine conditions before deciding the common-witness palette. Two separately successful panels do not establish a common witness.

![Changing witnesses, separate existential choices, and the derived modular certificate](Q182-03-witness-figure.png)

### 7.3 No fixed label is the universal witness

The state labels in this brief are common handles on the same set, so it is meaningful to ask whether one label works for every legal operation. It does not. Conjugate the original specimen by the bijection exchanging $0$ with $11$ and $1$ with $12$. The return-two witness set becomes $\{0,1\}$, disjoint from the original $\{11,12\}$.

More generally, whenever a bad length $d\le n$ exists, construct a $d$-cycle and fill the remaining labels with fixed points. This is a legal native model. Relabel the bad orbit to include any proposed label. That label then fails the predicate. For $n>0$, one common label works for every model precisely when every allowed length is good.

There is also no relabelling-equivariant choice of one witness on this whole class. The identity permutation has every state as a witness and is preserved by every relabelling. Equivariance would require the selected state to be fixed by every permutation of thirteen labels, which no state is. The full witness set is equivariant and is the appropriate source-derived mark. A reader may choose any member after seeing an actual model; the figure does not promote that choice to a uniform native selector.

## 8. The scope-information obstruction and repair

Let $p_0$ be the supplied specimen. It belongs both to the class defined by (1) and to the larger class defined by (8). Every observation of $p_0$, including its entire table and all powers at all states, is identical in the two situations.

But the universal target is true in the first class and false in the second. Therefore no reading based solely on observations of that specimen can determine which universal assertion is warranted. Additional measurements of the same fully known specimen do not supply the missing class restriction.

The missing information is the global law imposed on other admissible operations. Once that law is provided, the two complete inputs are distinguishable; there is no impossibility claim about identical complete specifications. The design repair is to compile the supplied law into the complete allowed-length palette and the corresponding population diagram. The added six-state possibility becomes visible under (8), and its combination with seven states accounts for all thirteen.

This resolves the same form of ambiguity as the supplied square control. The square alone cannot identify whether perpendicularity or equal adjacent lengths defines the family. Here the displayed permutation alone cannot identify which global power laws define its family. The substantive independent construction is the derivation of the allowed cases and their complete graphical accounting, not a reworking of the square.

## 9. Reader contract and what the legend costs

The reader artifact supplies the native question, stated laws and total, the unchanged specimen, the derived palette, and the segment/remainder convention. It omits producer verdicts, program search history, and the written proof in this report.

The unlabelled cells in palette and residual panels count positions in a possible model. They are not references to the labels in the supplied specimen. A residual step constructs another hypothetical orbit on unused states; it does not modify an orbit of that specimen. A complete assembly is decoded by assigning distinct labels to its positions.

The necessary legend has mathematical content:

1. One unit position denotes one state.
2. Labels in a specimen segment follow successive applications of $p$; the last returns to the first.
3. A length $d$ is admissible exactly when it divides every global exponent and fits within the population.
4. An atom $p^r(x)=x$ holds on a segment exactly when $d$ divides $r$; joint conditions use that same segment.
5. A witness-free assembly uses only the remaining lengths. Every state must be assigned once.
6. A positive residual is unassigned population, not an omitted native orbit. A zero residual is exact completion.

Items 3–4 require the native orbit argument proved in Section 3, or its acceptance as a stated reading convention. This information is charged. The claim is not that visual perception independently establishes the orbit theorem. Once the correspondence is known, the aligned unit segments and complete alternatives make the remaining universal obstruction inspectable.

The reader can safely disregard orbit order, cyclic starting positions, label names and which qualifying length supplies a witness. They cannot disregard the total, an admissible length absent from the specimen, or the dependency of several atoms on the same state.

Reader transfer checks include:

- Decode the fresh $4+4+4+1$ case and identify its actual witness.
- Explain why $7+6$ is allowed after dropping the exponent-$140$ law and identify that law as the first broken original premise.
- Retain the positive certificate under exponent $476$ at thirteen states.
- Reject the common-witness conclusion for the unchanged $7+4+2$ specimen.
- Avoid claiming that one observed witness label, or one observed qualifying orbit length, is forced throughout the class.

These are exact mathematical checks. No empirical reading-speed, salience or comprehension claim is made.

## 10. Comparison with alternatives

### A representative specimen with a caption

The original specimen visibly supplies return-two witnesses. A caption restating the universal conclusion does not explain why the other twenty-one cycle types are covered or why dropping one law changes the conclusion. A caption supplying the complete orbit reduction and nonnegative accounting proof can be sufficient, but then it carries the missing argument. That information cannot be credited to the specimen alone.

### Direct symbolic proof

The shortest proof is to derive $L=\{1,2,4,7\}$ and suppose no witness exists. Then $13=4a+7b$ for nonnegative integers $a,b$. Since $b\le1$, neither possible $b$ gives an integral $a$. This is shorter than designing and teaching the figure.

The visual construction offers a different access to the same proof: every permissible partial assembly is displayed with exact quantitative correspondence. There is no claimed asymptotic or empirical advantage over the direct argument.

### Sampled animation

An animation of conjugates of the specimen preserves its cycle type and visits only one of the twenty-two native types. An animation that changes orbit types can visit more, but samples alone do not certify that all types have been covered. The complete length reduction and residual certificate provide that missing coverage. If an animation incorporates those certificates, its universal warrant comes from them.

### Prepared cycle decomposition and integer-partition conventions

A prepared cycle notation or functional digraph exposes the orbit decomposition directly. The cycle-type equation and a two-case integer argument are strong fixed conventions for this use. A Ferrers-style or segmented integer-partition diagram can also show the exact accounting once the relevant parts are known.

The present method does not claim to invent cycles, partitions, dynamic programming or length addition. Its design contribution is the native derivation of which parts are permitted, which count as witnesses, which missing parts must nevertheless be drawn, which branches must be exposed, and which freedoms may be ignored. The size and target then select an exact residual arrangement or a modular grouping.

The strongest prepared convention can match the mathematical certificate. If the reader already knows that convention, it may require less teaching. The source does not arrive with that convention or its decisive allowed parts; deriving those is the work performed here.

### Costs

For given $L,G,D$, the residual graph has at most $n+1$ vertices and at most $n\,|D|$ transitions. Computing a dynamic program and a shortest counterexample path is polynomial in the explicit cardinality and palette size. These are not polynomial bounds in the bit length of a huge binary-encoded $n$.

A unit-segment rendering additionally spends physical width proportional to the displayed count. A fixed page may not suffice for large inputs. A valid modular certificate can compress the display; otherwise use a verified compressed arithmetic certificate or additional indexed pages. Cropping away residual branches would remove the universal warrant.

The native front end must also derive divisors, validate the specimen, evaluate the predicate and establish the orbit correspondence. Those are selection and teaching costs. Full labelled-model enumeration is not required for the theorem or the construction.

## 11. Boundaries and completeness

The positive theorem covers every finite $n$ and every target in the declared Boolean return syntax. It includes empty state sets, one-state sets, all-good and all-bad palettes, fixed states, multiple witnesses, arbitrarily many disjoint orbits, and separately versus jointly quantified witnesses.

The static reader artifacts specialize that procedure to the independently supplied cases. Their complete positive diagrams, counterexample assemblies, witness alternatives and same-specimen scope controls address the requested distinction between a visible fact about one case and a warranted universal conclusion.

The executable compiler has explicit resource limits: $n\le1000$, Boolean predicate depth at most $100$, and at most $10{,}000$ individually listed cycle types. If there are more cycle types, it retains the exact multiplicity description and counts without listing every type. The mathematical theorem has no such cardinality or predicate-depth bound.

What is not claimed is also precise: arbitrary predicates involving several unrelated native states, several operations, or additional relations may not reduce to one orbit length. They require a different native assembly theorem. Failure of this applicability test gives no theorem of impossibility for those subjects.

The project notes already establish representative transfer, quantified observation guards and joint-observation semantics. They expressly leave depiction choice or arrangement as supplied. The additional step here is the additive obstruction's physical realization and complete residual arrangement, with the scope-sensitive freedom list derived from the native quotient:

- [Q148: representative arguments and compatible witnesses](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/archive/docs/research/addressed/Q148.md).
- [Q166 round 02: quantified readings from observations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/archive/docs/research/addressed/Q166-round-02.md).
- [Q179: realizable joint observations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/archive/docs/research/addressed/Q179.md).

## 12. Deliverables and verification

The accompanying code constructs native certificates and reader data from the independent source, with the audit-expectation file excluded from synthesis. The complete Python implementation is q182_scope_geometry.py. Native results are in checks.json; rendered-figure results are in Q182-03-reader-checks.json.

The native checks passed:

- All $5{,}914$ permutations of sets of size zero through seven.
- $322{,}552$ point-return checks against direct native table powers.
- $378{,}496$ common-witness checks, retaining both predicates at the same state.
- $576$ class/predicate comparisons against exhaustive native enumeration.
- $194$ constructed thirteen-state profile/predicate comparisons.
- Exact decoding of labelled segments, empty cases, scope changes, unsupported-input guards, and relabelling of complete witness sets.

The three scopes retain the same complete specimen record and hash. The native class censuses are:

| Scope | Conjugacy classes | Labelled native operations |
|---|---:|---:|
| Powers $84$ and $140$ | 22 | 386,479,744 |
| Power $84$ only | 62 | 2,123,767,296 |
| Power $476$ | 22 | 386,479,744 |

These counts are exact combinatorics, not sampled estimates. A profile with $a_d$ orbits of length $d$ has

\[
\frac{n!}{\prod_d d^{a_d}a_d!}
\]

labelled realizations: order all labels, then divide by the $d$ possible cyclic starts of every $d$-cycle and by permutations of cycles of the same length. The implementation also checks the sum against an independent recurrence that first chooses the orbit of a distinguished state.

The reader audit passed $1{,}501$ assertions. It checks native successor reconstruction, full witness sets, every allowed palette length, every reachable remainder and permitted edge, actual rendered unit counts and widths, exact adjacency, the unchanged specimen, and the interactive controls. All three PNG figures were visually inspected. No real-browser layout audit or human comprehension study is claimed.

Reproduce from the package directory:

    python3 q182_scope_geometry.py --self-test
    python3 q182_scope_geometry.py --compile independent-native-only.json --output compiled.json --reader-data reader-data.json
    node Q182-03-build-figures.cjs
    node Q182-03-reader-checks.cjs

The Python compiler uses only the standard library. The completed reader HTML has no external dependencies. PNG regeneration uses the optional Sharp package; SVG and HTML generation remain available without it.

The validation distinguishes three tasks: proving native case coverage, checking the generated certificate against the source, and checking that the renderer preserves the certificate's counts and transitions. Finite implementation audits supplement the unbounded proofs above.

The completed requirement mapping is:

| Request | Resolution |
|---|---|
| A design principle before an independent brief | Complete witness-free native assembly, Section 1 and the frozen procedure |
| Derive freedoms and preserve required relationships | Conjugacy quotient, witness predicate and total accounting, Sections 3 and 5 |
| A drawing whose visible warrant covers every case | Complete residual choices and exact segment lengths, Section 4 |
| Keep the specimen fixed while changing legal cases | Identical full table under laws (1), (8), (9), Section 6 |
| Discover that a changed scope preserves the warrant | Equal allowed-length sets imply equal legal classes at size thirteen |
| Include absent, disconnected and exceptional cases | Complete orbit grammar, fixed-state alternative, empty case, and twenty-two native types |
| Track changing and joint witnesses | Fresh case, separate/common quantifiers and relabellings, Section 7 |
| Predict a new case or locate the first broken premise | Reader transfer checks, Section 9 |
| Locate insufficient information and repair it | Same full specimen, opposite universal scopes; add the derived scope palette, Section 8 |
| Compare against strong alternatives and charge the legend | Section 10 and the six-item reader contract |

No unresolved mathematical dependency is used in the stated result. The code and figures implement the declared native fragment; the boundaries above do not substitute for missing steps in its proof.
