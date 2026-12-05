# Q196 — Deriving a comparative diagram from native experiments

## Result

There is a constructive solution for **finite exact accounts of sequential actions or nondisturbing measurements**. The solution derives a common algebra of effects, retains every optimal correspondence under an explicit comparison policy, discovers an experiment that exposes consequential information lost by that algebra, and compiles the result into a diagram with independently checkable native readings.

The comparison policy is:

> Preserve as many distinctions between sequential effects as both accounts permit. Then determine when the common account would license omitting a continuation that still matters in a native account.

This is a stated valuation principle, not an inference about an unstated human purpose. It selects neither particular native correspondences nor a particular experiment. A designer interested in calibrated numerical predictions, physical identification, feedback control, or operations other than the declared sequencing semantics must supply the corresponding grounding or use a different contract.

The delivered implementation uses no matching command names, supplied quotient, proposed residual equation, or donor figure. The general algorithm discovers:

| Native pair | Derived effect counts | Largest common quotient | Retained bridges | Shortest differing experiment |
| --- | ---: | ---: | ---: | --- |
| Quaternion actions / square symmetries | 8 / 8 | 4 | 6 | Repeat one action; compare with doing nothing |
| Three independent propositional readings / three nonzero linear readings on two bits | 8 / 5 | 5 | 6 | Acquire the third distinct reading after two |
| Saturating charge memory / orientation memory | 5 / 3 | 3 | 2 | Repeat a pulse or its corresponding setting |

The last pair was chosen independently **after the method was fixed**, with its bridge, probe, and drawing withheld from the producer. The producer ran the unchanged method before reading the fixture's contents. The source record and independent mathematical audit are included. This is a within-session transfer test; it is not a preregistered human experiment or evidence of a general discovery success rate.

All computed claims below are reproducible with `python3 reproduce.py`. The independent checker uses a different bridge-enumeration algorithm. The full derivation, the source descriptions, and the three-valued native answers are retained in the JSON results. [Executable evidence: `engine.py`, `checker.py`, `verification.json`, `heldout-audit.md`.]

## 1. Applicability can be checked before a bridge is known

Each account must grant one of the following forms of access.

**Action access.** An explicitly enumerable, nonempty finite set of native states, an explicitly enumerable nonempty finite list of available primitive actions, and an exact total transformation for each action. Equality of native states is decidable. Performing one action after another and doing nothing have their literal execution meanings.

**Measurement access.** An explicitly enumerable, nonempty finite set of possible worlds, an explicitly enumerable nonempty finite list of exact readouts, and the value of every readout at every world. Equality of readout values is decidable. Measurements are nondisturbing: the same world supplies every reading in a sequence. The intended task concerns what can be determined from acquired readings.

The accounts may have different state sets, numbers of states, primitive names, and mathematical descriptions. Nothing identifies their native states or primitives initially. Measurement access is not silently applied to measurements that disturb their subject.

The practical implementation takes exact finite tables. Native state/world and readout values must be normalized exact labels: canonical JSON serialization must agree exactly when their native denotations are equal. For example, a source adapter must normalize numerically equal labels such as `1` and `1.0`; the program does not infer their intended mathematical equality. Rational expressions or other native expressions likewise require normalization before encoding. The supplied fixture constructor derives the tables from quaternion multiplication, square-vertex transformations, propositional valuations, and linear forms. A new designer may instead enter independently derived exact tables. The work needed to prove that a table implements its native description remains part of source preparation. The checker proves conclusions relative to those exact descriptions; it cannot establish that an idealized device model fits a physical apparatus.

Three additional decisions precede comparison:

1. **The task accepts the policy above.** The `goal` field records a human-readable purpose; the program does not pretend to understand arbitrary natural-language goals.
2. **Existing grounding is preserved.** Supplied primitive correspondences and required distinctions filter candidate bridges before maximization. The implementation accepts exact `align_primitives` and `distinguish_primitives` constraints. More elaborate semantic grounding must be checked or formalized separately before this contract is used.
3. **Resources are declared.** Every supplied primitive costs one use. The delivered runs allow at most eight derived effects per account and search words through length four. Effect closure is computed before bridge search, so membership in this size-limited scope is recognizable without knowing the bridge. A resource overflow is an explicit refusal to make a negative mathematical verdict.

These conditions do not assume that a useful bridge or a distinguishing experiment exists. The outputs distinguish no admissible alignment, a one-element common quotient, certified effect isomorphism, a discovered discrepancy, and absence of a qualifying probe within the declared length bound.

The method deliberately compares **sequential effect composition**. Replacing one native description by a different set of unit-cost primitive actions can change the experiment frontier even when both descriptions generate the same monoid. That is a change of the access contract, not merely a renaming.

## 2. Derive the common mathematical language

### 2.1 Actions

For an action account on states \(X\), identify two finite native programs exactly when they induce the same function \(X\to X\). Let \(M\) be the set of functions generated by the primitive actions and the identity. Use left-to-right execution:

\[
f\cdot g=g\circ f.
\]

Thus \(M\) is a finite monoid. Its product is derived from execution, not from corresponding native operation names. Its identity denotes doing nothing. A breadth-first closure procedure retains one shortest native program for every distinct effect, and the full primitive-to-effect map retains aliases.

The construction terminates because there are at most \(|X|^{|X|}\) functions. Every enumerated function is generated because it has a native program. Closure under appending each primitive proves that no generated function was omitted. Associativity and the identity laws follow from function composition and are also checked on the resulting tables.

### 2.2 Measurements

For a readout \(r:W\to O_r\), derive the equality relation

\[
E_r=\{(x,y)\in W^2:r(x)=r(y)\}.
\]

For a sequence of readouts, the effect is the intersection of their equality relations. Two sequences have equal effects exactly when they distinguish the same pairs of worlds:

\[
E\cdot F=E\cap F,
\qquad 1=W^2.
\]

This again gives a finite monoid, now commutative and idempotent. Its finiteness follows from the finite number of relations on \(W\). The implementation stores a canonical partition vector; the independent checker uses the actual set of equivalent pairs instead.

This construction follows from the prediction task. A readout \(t\) is determined by earlier readouts \(S\) precisely when

\[
\bigcap_{s\in S}E_s\subseteq E_t,
\]

equivalently, when appending \(t\) does not change the effect:

\[
\left(\bigcap_{s\in S}E_s\right)\cap E_t
=\bigcap_{s\in S}E_s.
\]

The relation forgets the names of output values and the particular function reconstructing one readout from others. Equal information effects do not imply equal numerical outputs. That loss is part of the comparison, not an unnoticed identification.

### 2.3 What was supplied and what was derived

The supplied shared principle is **sequencing experiments and asking whether a suffix matters**. The following are derived independently: the native effects, effect equality, the product table, identity, and a native program for every effect. The common quotient and primitive correspondences are still unknown at this point.

This is a substantial interpretation step. It is charged in the cost account. It is warranted by the stated access contracts and purpose, and would be inappropriate if the intended comparison required information this interpretation discards.

## 3. Derive every optimal bridge

A bridge is a cospan of surjective monoid homomorphisms

\[
M_A\xrightarrow{q_A}C\xleftarrow{q_B}M_B.
\]

Surjectivity means that every displayed common effect has native realizations on both sides. Multiplication and identity must be preserved. Neither account is privileged as the correct account.

The producer enumerates every equivalence relation \(\theta\) on each native effect set and checks

\[
a\mathrel\theta b
\Longrightarrow
xa\mathrel\theta xb\ \text{ and }\ ax\mathrel\theta bx
\quad\text{for every }x.
\]

Each successful relation defines a quotient monoid. For each same-size pair of quotient monoids, the producer enumerates all identity-preserving isomorphisms. It filters the resulting cospans by the supplied grounding constraints, then retains **all cospans with maximum \(|C|\)**.

**Completeness proof.** The kernel of a surjective monoid homomorphism is a congruence. The map from its congruence classes to its image is an isomorphism: it is well-defined by kernel equality, injective by the definition of kernel, surjective by assumption, and multiplicative because the original map is. Therefore every admissible cospan appears among the enumerated congruences and quotient isomorphisms. Conversely, every enumerated cospan is directly checked to be admissible. Maximizing over this finite set is exact.

The objective is maximum common cardinality, not an assertion that smaller quotients are meaningless. If the designer instead wants to preserve a designated distinction, that requirement must filter bridges before optimization. The objective does not covertly maximize disagreement: probe outcomes are computed only after the entire optimal bridge family has been fixed.

### Exact loss

For side \(i\), the diagram records every fibre

\[
q_i^{-1}(c)=\{m\in M_i:q_i(m)=c\}.
\]

The quotient forgets precisely which effect in this set was realized. It may additionally have forgotten native distinctions during effect extraction: different action histories with the same function, or measurement-value labels yielding the same equality relation.

For any finite native property \(p:M_i\to O\), define

\[
V_i(c)=\{p(m):m\in q_i^{-1}(c)\}.
\]

The property factors through the quotient if and only if every \(V_i(c)\) is a singleton. Necessity follows because a factored property is constant on each fibre; sufficiency follows by assigning that constant to the quotient class. A single mark cannot truthfully denote one outcome when this set has several members.

## 4. Discover a consequential probe from what the bridge forgets

Let \(P_A\subseteq M_A\) and \(P_B\subseteq M_B\) be the supplied primitive effects. Derive the usable common alphabet

\[
\Sigma=q_A(P_A)\cap q_B(P_B).
\]

For each side and each common letter used in a probe, choose a primitive lift from its fibre. Repeated appearances of a letter reuse the **same** chosen native primitive. Distinct tests may not be combined by independently selecting incompatible lift assignments. The result retains the full assignment for each native evaluation. Assignments are enumerated modulo primitive aliases with identical effects; all original names remain in the native primitive-to-effect map.

A probe consists of a word \(w\in\Sigma^*\) and a proper prefix \(u\), including the empty prefix, such that

\[
[u]_C=[w]_C.
\]

Its native question is:

> May the suffix be omitted without changing the effect for any permitted native input?

For every consistent lift assignment \(s_i\), evaluate

\[
b_i(s_i)=\bigl([s_i(u)]_{M_i}=[s_i(w)]_{M_i}\bigr).
\]

Record the exact set \(B_i=\{b_i(s_i)\}\), which is one of

\[
\{\mathrm{equal}\},\quad
\{\mathrm{unequal}\},\quad
\{\mathrm{equal},\mathrm{unequal}\}.
\]

A different answer set on the two sides is a consequential comparison. For measurements it can show that one additional reading supplies information on one side and supplies none on the other. For actions it can show that a continuation which is redundant in one account changes the other account's function.

Different sets need not be disjoint. For example, \(\{\mathrm{equal},\mathrm{unequal}\}\) versus \(\{\mathrm{equal}\}\) establishes unresolved choice on one side, not disagreement for every choice. The supplied four-state/two-state cyclic-register fixture exercises precisely this case.

Search increasing word length, retaining every shortest probe with different answer sets for each bridge. Every shorter word and proper prefix is checked. Absence through length four is reported only as absence in that bounded grammar. When both quotient maps are bijective, equality is reflected as well as preserved, so every eligible probe agrees at **all** lengths; the program records that stronger proof separately.

### Native certificates

For unequal action effects, exhibit a native state \(x\) with different prefix and full outputs. For unequal measurement effects, exhibit two native worlds that agree on the prefix readings but disagree after the extra readings. For equality, retain the complete equal transformation or equality partition.

“Unequal for every lift” quantifies over lift assignments. It does **not** assert different outputs at every initial state. A single distinguishing input refutes equality of two functions.

This search is not a ranking of arbitrary invariants. Its candidates are continuations that the **derived common abstraction already identifies with stopping**. Its relevance is fixed by the operational decision of omitting that continuation. The search discovers which continuation matters and why the common record concealed it.

## 5. Compile the proof into a figure

The figure has one row for each common effect \(c\). Every native effect is drawn as a separate labelled node on its own side, placed on the row of its quotient image. A line denotes application of the quotient map. A common row never asserts native identity.

For a selected probe and selected native lifts:

| Mark | Exact reading |
| --- | --- |
| Common node \(c\) | A quotient value shared by the two maps |
| Several native nodes in one row | Distinct native effects identified by that map |
| Outer ring | Effect of the prefix |
| Orange inner disk | Effect of the full sequence |
| Ring and disk on the same native node | The suffix has equal native effect for this lift assignment |
| Ring and disk on distinct native nodes | The suffix has unequal native effect; a native witness exists |
| Three-valued caption | Quantification over every allowed native lift assignment |

The visual solution follows the proved relations: quotient equality determines rows; native equality determines node identity; information loss determines multiplicity of native nodes; the discovered probe determines the ring and disk placements. No native identities are inferred from color or arbitrary numbering.

The reader first predicts the native effect relation from the marks. The interactive reader then reveals each source's independent check. It includes all retained bridges, all shortest probes, and all native lift choices for those probes. A selected named alignment is explicitly conditional. Statements above the figure quantify over the entire retained bridge family.

![Derived information comparison](figures/knowledge.png)

In this selected information comparison, A's ring is at reading \(a,b\) and its disk is at reading \(a,b,c\). B's ring and disk coincide at its complete information effect. The reader predicts that the third reading matters on A and is redundant on B. The source check is given below.

The drawing is executable evidence, not a claim of measured visual superiority. The complete prepared quotient table can encode the same mathematical information.

## 6. Independent facts versus linear readings

### Native sources

Account A is propositional logic evaluated on all eight assignments

\[
W_A=\{0,1\}^3,
\qquad a(x)=x_1,\ b(x)=x_2,\ c(x)=x_3.
\]

Account B is linear algebra over \(\mathbb F_2\):

\[
W_B=\mathbb F_2^2,
\qquad \ell_1(u,v)=u,\quad
\ell_2(u,v)=v,\quad
\ell_3(u,v)=u+v.
\]

No correspondence between \(a,b,c\) and the three row vectors is supplied. The intended use is prediction from exact acquired readings. Constructing the equality partitions requires 24 native readout values on A and 12 on B.

### Derived effects and bridges

For A, reading a subset \(S\subseteq\{a,b,c\}\) induces an effect \(E_S\). All eight effects are different: if \(S\ne T\), choose a coordinate in their symmetric difference and two worlds differing only in that coordinate. Exactly one of the two acquisition effects distinguishes those worlds. Composition is set union on acquired coordinates.

For B, there are five effects: no information, each of three distinct one-dimensional readings, and complete information. Any two distinct nonzero rows are linearly independent, since over \(\mathbb F_2\) the only nonzero scalar is one. Thus any two distinct readings distinguish all four worlds.

The derived common monoid has five elements: a unit, three atoms, and a top effect. Each atom is idempotent; two distinct atoms multiply to top. Define A's projection by

\[
q_A(S)=
\begin{cases}
0,&S=\varnothing,\\
\text{the assigned atom},&|S|=1,\\
\top,&|S|\ge2.
\end{cases}
\]

B's projection is an isomorphism onto this monoid. This common quotient is largest because B has only five effects.

There are exactly six bridges. Each of the three target atoms must be an image of an A generator: joining other target elements cannot produce that atom. The three generators therefore map bijectively to the three atoms, with all subsets of size at least two forced to top. There are \(3!=6\) assignments. No world bijection exists between the eight native A worlds and four native B worlds, and none is needed.

The A projection identifies four different effects: the three pairs of acquired readings and the triple. It forgets which independent coordinate remains unread, and whether it has subsequently been read. B's projection loses no effect distinction.

This is a monoid-of-acquisitions comparison. It does not preserve every operation one might define on knowledge states. For example, for \(S=\{a,b\}\) and \(T=\{b,c\}\), the projection sends both to top, but sends \(S\cap T\) to the atom for \(b\). It therefore does not preserve the lattice meet. A task requiring common-information intersection would need a different bridge contract.

### Discovered probe and minimality

A one-letter word does not equal its empty prefix in the common monoid. For a two-letter word, two distinct atoms do not equal either proper prefix, while repeating an atom is redundant in both native accounts. Therefore no shorter probe works.

With three distinct letters,

\[
ab=abc=\top\quad\text{in the common monoid}.
\]

On A, the two-reading effect and three-reading effect differ. On B, they agree. These are the six shortest tests per bridge, one for each ordering of the three distinct readings, always with a two-letter prefix.

The exact prediction and native check are:

| Question | A | B |
| --- | --- | --- |
| Can the third distinct readout be omitted after two? | No, if complete determination of that readout matters | Yes, as an information acquisition |
| Native evidence for the displayed choice | Worlds \(000\) and \(001\) agree on \(a,b\) and disagree on \(c\) | \(\ell_3=\ell_1+\ell_2\) |
| Is the conclusion dependent on an atom dictionary? | No | No |

The named association \(a\leftrightarrow\ell_1\) is conditional. The consequence “any third distinct reading adds information on A and no information on B” holds under all six bridges. Coordinate permutations of A and invertible linear coordinate changes of B realize these symmetries natively.

### Controlled changes

The executed presentation change renames and reorders A's valuations and readouts, and changes B's coordinates to \((p,q)=(u+v,v)\), replacing the readout rows accordingly. It preserves the effect monoids, all six alignments, and the shortest length-three discrepancy.

Replacing B by \(\mathbb F_2^3\) with three coordinate readouts changes the mathematics: both effect monoids now have eight elements, and all six retained bridges are isomorphisms. The discrepancy dissolves at every word length. Swapping the original accounts reverses the direction of the additional-information conclusion. [Executed results: `knowledge_represented`, `knowledge_dissolved`, `knowledge_reversed`.]

## 7. A new pair chosen after freezing the method

The independent fixture describes two exact idealized memories. No empirical claim about a particular electrical or magnetic device is intended.

### Native source A

The charge state is \(q\in\{0,1,2\}\). A pulse and discharge are

\[
p(q)=\min(2,q+1),\qquad d(q)=0.
\]

| Initial charge | After pulse | After discharge |
| ---: | ---: | ---: |
| 0 | 1 | 0 |
| 1 | 2 | 0 |
| 2 | 2 | 0 |

The derived effects are \(I,p,c_0,c_1,c_2\), where \(c_j\) is the constant function with value \(j\). In particular, \(p^2=c_2\) and \(dp=c_1\).

### Native source B

The orientation state is \(N\) or \(S\). The independently named requests set the orientation:

| Initial orientation | After set north | After set south |
| --- | --- | --- |
| N | N | S |
| S | N | S |

Its effects are \(I,n,s\). Its two nonidentity effects satisfy \(xy=y\): the last setting determines the result.

### What the method discovered

The maximum common quotient has three values \(I,P,D\), with \(XY=Y\) for \(X,Y\in\{P,D\}\). The A projection is

\[
I\mapsto I,\qquad
\{p,c_1,c_2\}\mapsto P,\qquad
c_0\mapsto D.
\]

There are precisely two B projections: \((n,s)\mapsto(P,D)\) or \((D,P)\). The bound of three is immediate from B's three effects. For a surjection onto B's effect monoid, \(p\) and \(c_0\) must have distinct nonidentity images. Then \(p^2=c_2\) and \(c_0p=c_1\) force \(p,c_1,c_2\) to the same image. These constraints leave exactly the two orientations above.

The quotient forgets whether an input-dependent pulse, setting charge to one, or setting charge to two was performed. It retains the distinction between that class, discharge, and doing nothing.

The shortest discovered question is whether a second pulse or corresponding orientation request can be omitted:

\[
P^2=P\quad\text{in the common quotient},
\qquad p^2\ne p,
\qquad n^2=n,
\qquad s^2=s.
\]

There is no length-one test: neither primitive class is the quotient identity. At length two, repeating discharge is redundant on both sides; repeating the pulse class is the unique discrepancy for each bridge.

![Derived memory comparison](figures/heldout.png)

The diagram predicts that repeating the charge action is not uniformly redundant, while repeating its matched orientation setting is redundant. The native check starts at charge zero: one pulse gives one and two pulses give two. For both initial orientations, a repeated north setting returns north, and a repeated south setting returns south.

At charge one or two the pulse outputs agree. The function inequality is therefore existential in the initial state, exactly as the certificate states.

The conclusion survives both bridges. Whether pulse is associated with north or south is an additional interpretation choice. A convention may choose one, but a physical identification requires an independently grounded observation or design requirement.

### Executed changes and transfer record

Changing charge coordinates to \(z=2-q\), changing both sides' local names and state orders, and transporting all actions leaves the complete bridge and shortest-probe families unchanged under transport. The independent checker verifies the full correspondence, not merely the counts.

Changing charge capacity from two units to one produces \(I,c_0,c_1\). Both native effect monoids then have three elements and are isomorphic. Repetition is redundant on both sides at all lengths. This is an actual change of behavior, rather than a change of notation.

The fixed protocol's SHA-256 is `4b045f1592de16a24bfaf079276d657cfab120d7b4b8e89c7f574cc89955b362`. The fixture author knew the declared method and scope, but supplied neither the bridge nor the useful experiment. The producer and independent audit agreed on both. `heldout-provenance.json` records the sequence and exact input hash. Later mutations are controlled checks, not additional withheld examples.

## 8. The quaternion/square diagnostic

This example is a required diagnostic, not evidence of independent discovery: the request itself reveals its quotient and square probe.

The input grants all seven nonidentity element-actions as native primitives on each side. Q's actions are right multiplication on the eight unit quaternions. The square actions are the seven nonidentity transformations

\[
v\mapsto a+(-1)^b v\pmod4.
\]

The identity is obtained by doing nothing. No centers, quotient maps, or cross-action names are passed to the engine. The full action access matters: a presentation granting only two selected generators would have a different primitive-cost contract and could make some quotient classes unavailable as one-step probes.

The algorithm derives eight effects per side. Their largest common quotient has order four. To verify maximality independently, every quotient of a group is a group, with equal-size kernel cosets, so the quotient size divides eight. A size-eight common quotient would give an isomorphism. Direct squaring gives one nonidentity element squaring to identity in Q and five in the square group, ruling that out. Quotienting each by its two-element center gives the four-element group in which every nonidentity element has order two.

The order-two kernel is unique on each side. A normal subgroup of order two has its nonidentity element fixed by conjugation, so it is central; the centers here have exactly two elements. Thus the only maximal kernels are the centers. There are six isomorphisms between the quotients: the first nonidentity generator has three possible images, and the second has two remaining independent images.

For a nonidentity common class \(x\), the discovered word is \(xx\) with empty prefix. Its common effect is the identity. Native squaring gives:

| Native quotient-class type | Number of such classes | Square of either representative |
| --- | ---: | --- |
| Q: nonidentity class | 3 | Nonidentity central element |
| Square: rotation class | 1 | Nonidentity central element |
| Square: reflection class | 2 | Identity |

Representative choice cannot change the result. For the central involution \(z\),

\[
(gz)^2=g^2z^2=g^2.
\]

Every one of the six bridges therefore has two shortest residual tests with different native answers, and one nonidentity class on which the square answers agree. A particular Q class being the agreeing rotation match is conditional. Each Q class is that match under two of the six bridges.

![Quaternion and square comparison under one conditional alignment](figures/groups.png)

In the displayed alignment, \(i\)'s class matches the rotation class and \(j\)'s class matches a reflection class. The selected \(j\)-class test predicts that Q's action does not return to the identity effect, whereas the square's reflection does. The native checks are \(j^2=-1\) and \(s^2=1\). Changing the alignment changes which named Q class supplies that example, not the count of two discrepancies.

## 9. When a plausible comparison misleads

Consider exact readouts

\[
(u,v,u+v)
\quad\text{and}\quad
(u,v,1+u+v)
\qquad\text{over }\mathbb F_2.
\]

Flipping a readout's output labels leaves its equality partition unchanged. Consequently, these accounts have identical information-effect monoids and all eligible redundancy tests agree at every length. The implementation verifies that result.

But at \(u=v=0\), their third outputs are respectively zero and one. Therefore the information diagram cannot warrant equal **calibrated values**.

The necessary question is exact:

> Must output values zero and one retain their independently calibrated meanings, or may a readout's output labels be reversed?

If reversal is permitted, the drawing should record the value dictionary \(0\leftrightarrow1\) for the third readout. If calibrated values must be fixed and the first two readings refer to the same grounded inputs, it should show a discrepancy at the zero-zero input. Without either condition, the warranted claim is only equality of dependence structure.

An attainable calibration, when the measurement resources are available, is to prepare the common situation in which the first two calibrated readings are zero and independently observe the third. That observation decides the parity offset. A model's prediction of this observation is not the observation itself. No physical calibration is performed or claimed in this work.

There is also a literal no-alignment case in the delivered inputs. Require both A primitives \(a,b\) to align with the same B primitive, while requiring their quotient values to remain distinct. These constraints imply both equality and inequality of \(q_A(a),q_A(b)\). The engine returns zero admissible bridges and the independent checker certifies that verdict. A visual correspondence would be unwarranted until the contradictory grounding is corrected.

## 10. Symmetry, presentation changes, and limits

### Symmetry cannot supply missing grounding

Suppose two ungrounded two-element sets admit both bijections. An equivariant rule selecting one bijection \(h:A\to B\) would have to satisfy \(h\circ\tau^{-1}=h\) after swapping only A's elements, where \(\tau\) is A's transposition. This contradicts injectivity. Canonical names cannot solve this problem.

The implementation may order effects and quotient classes for serialization, but it retains all bridges modulo simultaneous target renaming. An unqualified comparison must hold under every retained bridge. An existential bridge gives only a possible interpretation. Exact lift assignments are retained so that several readings can be interpreted consistently through the same choice.

### Presentation-invariance theorem

Assume a native re-description gives a bijection of states, a bijection of supplied primitive effects preserving unit cost, and conjugates every action by the state bijection. Then it induces a monoid isomorphism of derived effects. For measurements, use a bijection of worlds and bijective recodings of each readout's values that preserve its equality relation. The same conclusion follows.

These isomorphisms transport congruences, surjective maps, and all admissible bridge pairs bijectively. They preserve quotient cardinalities. If grounding and primitive availability are transported too, they transport each common word, consistent lift assignment, prefix equality, and native answer. Consequently the shortest qualifying lengths and all claims quantified over the full bridge family are invariant. Numerical effect IDs, selected shortest recipe spellings, and screen row order need not be invariant.

Changing a basis with explicitly transported formulas satisfies this theorem. Adding a composite action as a new unit-cost primitive does not satisfy its cost assumption. Neither arbitrary mathematical re-presentation nor arbitrary changes in the available experiment set are claimed to leave bounded search costs unchanged.

### Finite soundness and completeness theorem

For any two inputs satisfying the stated finite access contract and resource limit, any well-formed finite grounding clauses of the supported form, and any positive word-length bound, the algorithm terminates and returns:

1. the exact generated native effect monoids;
2. every maximum-cardinality admissible common quotient cospan, modulo simultaneous target renaming;
3. for each cospan, every shortest qualifying residual probe within the bound and every consistent primitive lift assignment;
4. exact native certificates for the displayed effect comparisons;
5. a figure whose quotient incidences and equality marks decode to those certificates.

Termination follows from the finite effect sets, finitely many equivalence relations and finite bijections, and finitely many bounded words, prefixes, and lift assignments. Exactness of effect closure was proved in Section 2; completeness of bridges in Section 3; enumeration of all bounded word/prefix/lift choices proves the probe claim. The renderer's incidence and marker contract proves the final claim, and its actual output is independently decoded by `check_figures.py`.

This theorem is relative to an explicit comparison objective and experiment grammar. It does not assert that every mathematically interesting comparison is a maximum common quotient or a redundant-continuation question.

### Why unrestricted exact descriptions do not give a universal algorithm

For any program \(T\), define total exact functions

\[
A(n)=0,\qquad B_T(n)=
\begin{cases}
1,&T\text{ halts within }n\text{ steps},\\
0,&\text{otherwise}.
\end{cases}
\]

A distinguishing input exists exactly when \(T\) halts. A terminating method that always supplied a witness or correctly certified that no witness exists would decide halting. Such a decider cannot exist: if \(H(p,p)\) correctly decided whether program \(p\) halts on its own code, define a program that loops exactly when \(H(p,p)\) says it halts, and run it on its own code. Either answer contradicts the defined behavior. This is the diagonal obstruction underlying the computability limit; see Turing's original treatment of machine decidability and diagonalization [3].

Some restriction on admissible descriptions or guarantees is necessary. The finite access contract and explicit bounds used here provide one sufficient restriction; the argument does not exclude other decidable classes, including infinite ones.

## 11. Compare all costs fairly

For \(N\) readings of a prepared comparison, charge

\[
C_{\rm total}(N)=C_{\rm source}+C_{\rm effects}+C_{\rm bridge}
+C_{\rm probe}+C_{\rm certificates}+C_{\rm presentation}
+N\,C_{\rm reading}.
\]

Source formalization and the derivation of sequencing semantics are not free. All three methods below receive the same available native sources and intended task.

| Method | Discovery and preparation | Reading a selected question |
| --- | --- | --- |
| Ordinary native symbolic work | Derive the correspondence and useful equation using native mathematics; prove each side's answer | Evaluate or recall the native argument; e.g. \(p^2=c_2\ne p\), while \(n^2=n\) and \(s^2=s\) |
| Best prepared common symbolic account | Receive the same bridge family, probe, loss data, and certificates; store a quotient map table and outcome table or a shorter derived formula | Lookup the selected pair of answer sets, or apply the prepared formula |
| Proposed diagram | Pay the same mathematical preparation, then assign rows, node identities, prefix/full marks, legends, and native references | Determine whether the two markers coincide on each side and inspect any conditional-choice caption |

For these selected questions, the prepared symbolic answer can be just two relation symbols with the necessary quantifiers. The diagram displays more context: which native effects were identified and where the residual change takes place. No theorem or measurement here establishes that this context is faster to read. For a one-off question, the ordinary symbolic calculation can require less preparation.

### Reproducible construction counts

The producer's exact traversal counts for the three main runs are:

| Count | Q / square | Independent / linear readings | Charge / orientation |
| --- | ---: | ---: | ---: |
| Native primitive-table entries | 84 | 36 | 10 |
| Generated effects, A / B | 8 / 8 | 8 / 5 | 5 / 3 |
| Set partitions tested, both sides | 8,280 | 4,192 | 57 |
| Successful congruences, A / B | 6 / 6 | 61 / 12 | 6 / 3 |
| Identity-preserving quotient bijections tested | 5,046 | 312 | 4 |
| Retained maximum bridges | 6 | 6 | 2 |
| Word/prefix pairs checked across retained bridges | 216 | 612 | 20 |
| Native lift evaluations during probe search | 180 | 324 | 8 |
| Native nodes plus common nodes in one figure | 20 | 18 | 11 |
| Quotient-map incidences drawn in one figure | 16 | 13 | 8 |

The quotient-bijection count includes candidates rejected by invariant filters; it is not a count of successful maps. Probe-search lift evaluations include agreeing candidates examined before or at the first successful length. Certificate counts are smaller because only the shortest differing probes are retained. These are operation counts for this implementation, not lower bounds or human-time measurements.

If a native effect monoid has \(m\) elements, this producer tests its \(B_m\) set partitions, where \(B_m\) is the Bell number. Its congruence check costs at most a constant times \(m^2\) comparisons per partition. For quotient size \(k\), it may try \((k-1)!\) identity-preserving bijections per quotient pair. For alphabet size \(a\) and bound \(L\), there are \(\sum_{\ell=1}^L\ell a^\ell\) word/proper-prefix pairs per bridge. A word's lift assignments multiply the available primitive-fibre sizes over its distinct letters. The method is exact and deliberately small-scale.

The independent checker uses a different and less redundant route: congruence closure generated by identified pairs, followed by all images of a minimal generating set. It checks all bridge sizes, not only the retained maximum. `verification.json` records measured producer, checker, and rendering times for the local run. No extrapolation from those times to human comprehension or larger inputs is made.

### Reading and check costs

The native action comparison can be checked by evaluating each sequence at every native state, retaining the prefix value while executing the full word. A counterexample proves inequality; equality requires the exhaustive table or another native proof. The measurement comparison can be checked by comparing equality relations on all pairs of worlds. The delivered certificates retain such exhaustive finite semantics.

The prepared symbolic table and figure both avoid repeating this native work on every reading. Each receives the same precomputation. A diagram may not claim an advantage by charging correspondence search to symbolic work and excluding it from its own cost. The three selected native formulas are already short; the result here is explanatory correctness and explicit loss, not a demonstrated speed improvement.

## 12. Independent verification and use on new material

The independent checker imports no producer code. It reconstructs action effects directly and measurement effects as relations on world pairs. It checks the complete effect sets, every product, all surjective homomorphisms, all grounding clauses, the full maximum bridge family, every shortest bounded probe, all lift assignments, and every native witness. It verifies all-length agreement only when justified by bijective projections.

Its congruence enumerator is independently checked against exhaustive equivalence enumeration on all 11 labelled three-element monoid tables whose identity is fixed at index zero. Corruption tests reject omitted bridges, omitted probes, omitted lifts, false action and measurement witnesses, changed primitive semantics, wrong products, false all-length claims, and violated grounding. All 11 tests pass.

All 12 supplied cases pass the independent checker. The figure decoder checks all 94 frames, including complete frame coverage, actual quotient-edge endpoints, row alignment, native and common node labels, selected prefix/full marker locations, marker coincidence, the displayed equation, and the three-valued captions. Six figure tests pass, including deliberate corruption of a ring position, line endpoint, label, caption, and frame omission. The actual reader script is exercised through all 94 frames in a minimal DOM harness, with 88 prediction/reveal checks. An additional seven-frame check exercises the no-alignment and no-probe reader branches. The harness checks interaction logic, not browser layout. The three main static figures were rasterized and visually inspected.

### Complete reproduction

Python 3.10 or later suffices for the mathematical discovery, independent verification, SVG generation, and standalone reader generation. Node is used only for the optional reader-interaction check.

```sh
python3 reproduce.py
python3 checker_selftest.py
python3 check_figures_selftest.py
node check_reader.js figures/comparisons.html
```

The native input files demonstrate the entire accepted schema. A new action input supplies `kind`, `states`, and a dictionary from local primitive names to successor-index arrays. A new measurement input supplies `kind`, `worlds`, and a dictionary from local readout names to exact value arrays. Both sides include their own descriptions; no cross-name agreement is required. Optional grounding clauses have complete examples in `inputs/knowledge_anchored.json` and `inputs/inconsistent.json`.

The independently chosen input can be run directly, without any prepared result:

```sh
python3 engine.py inputs/heldout.json --out results/heldout.json
python3 checker.py results/heldout.json
python3 render.py results/heldout.json --out heldout-figure
```

The renderer's output is complete: open the resulting `comparisons.html` to select alignments and tests, make native predictions, and reveal the checks. The saved SVG is the first explicitly conditional drawing. To increase the experiment bound or effect budget, use the implemented `--bound` or `--max-effects` options; the report states exactly which bounds were used.

## 13. Relation to the supplied prior work

The shared-command engine assumes corresponding command names and the interpretation of agreement through a common quotient. It derives targets and maps within that architecture, but leaves target selection to the designer [1]. Here the command dictionary is not an input: independently generated effect monoids are compared by their derived composition tables, and an explicit policy selects the complete optimal target family.

The view-dictionary engine can infer some native operation roles and retain dictionary uncertainty. Its source nevertheless supplies the lawful interpretation class, query, and available independent probes; its README assigns inference of those conditions to a separate design step [2]. Here a declared operational objective generates the experiment grammar, the common abstraction induces the eligibility test, and search derives a shortest consequential continuation with native certificates. The independently supplied memory pair tests that additional step.

Neither prior work nor the present result eliminates the need for semantic grounding when the conclusion concerns one physical phenomenon. The present result states precisely what mathematical discovery can supply before that grounding, and which proposed readings must wait for it.

## 14. Closure of the requested issues

| Requirement | Resolution |
| --- | --- |
| Begin with two exact descriptions and state their access | Sections 1–2 and every native input |
| Do not supply the successful dictionary or probe | Congruence/quotient search and residual-word search; independently chosen memory fixture |
| Charge derivation of the common language | Independent effect construction and Section 11 |
| Give both accounts equal standing | Surjective cospans, symmetric objective, retained alternatives, side-swap check |
| Explain alignment and forgotten distinctions | Exact fibres and extraction losses; Sections 3, 6, 7 |
| Derive a consequential experiment | Shortest redundant-continuation tests with native witnesses |
| Let readers predict before native checking | Ring/disk reading and prediction/reveal interaction |
| Preserve symmetry and conditional names | Complete bridge families and conditional drawings |
| Resolve the group diagnostic without counting it as discovery evidence | Section 8 plus the separate transfer test |
| Try a harmless description change and a substantive change | Executed coordinate transports, capacity reduction, independent-third-bit replacement, and side reversal |
| Exhibit misleading or unwarranted correspondence | Even/odd parity and inconsistent grounding |
| Name missing grounding and an attainable observation | Calibrated polarity question and zero-zero native observation |
| Compare native symbols and the best prepared common account | Full cost ledger, exact construction counts, no unsupported speed claim |
| Give another designer a complete construction | Producer, independent checker, input schema, renderer, reader, and reproduction command |

The result resolves the design problem within its stated, independently recognizable scope. It does not replace the scope with a claim of universal semantic discovery.

## Sources

1. Anthony Hart, [“Find a shared view of two command models”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/tools/engines/shared_command_views/README.md), commit `ed06eeb`, blob `3e01297066543fb1aaf119be5b47575cbc1ecc18`. Read at the linked revision.
2. Anthony Hart, [“Derive a dictionary between native views”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/tools/engines/view_dictionaries/README.md), commit `ed06eeb`, blob `5ed6ee10cc80658f8adb704aa8266ebc6e29984b`. Read at the linked revision.
3. A. M. Turing, [“On Computable Numbers, with an Application to the Entscheidungsproblem”](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf), especially Sections 8 and 11. The reduction and modern halting diagonal argument used above are written out explicitly.

All case-specific mathematical claims are additionally supported by the complete native sources, proofs in this report, and the executable certificates in the accompanying bundle.
