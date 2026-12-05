# Authored controls: what the generated concepts explain

These examples supplement the separately authored controller trial. The buffer illustration was selected with knowledge that a smaller predictive account might exist. Its concept and visual dictionary are withheld from the generic input, but it is not claimed to be a blinded source selection. The parity example was already disclosed by the request and is not evidence of concept discovery.

## 1. Reader figure: an alarm on a bounded native history

The native state is a word of length at most seven over A,B,C. Typing a letter appends it and retains only the last seven letters. The alarm is 1 precisely when the retained word is ABACABA. The capability is to predict that alarm after every future finite word.

**Read before the answers.** Use the following figure to append CABA to ABA and to BAA. Then read ABABACABA from empty. In the last task, pay particular attention to the fourth letter.

![Generated predictive units and their native letter actions](figures/01-history.png)

The native-only input has 3,280 histories and 9,840 transition entries. It contains no prefix, suffix, failure link, latent state, quotient or figure field. The generic program generates eight classes. In source order, their first representatives are

\[
\epsilon, A, AB, ABA, ABAC, ABACA, ABACAB, ABACABA.
\]

The actual split experiments, in discovery order, are

\[
A,\ BA,\ ABA,\ CABA,\ ACABA,\ BACABA.
\]

The present alarm already separates the full target from all other histories. Each generated experiment then separates another provisional identification. The strict class counts are 2,3,4,5,6,7,8. One additional pass establishes action stability. The detailed records give the source pair, prefixed action, earlier experiment, successor states and two outcomes.

### The compact mathematical characterization was an additional step

Inspecting the eight representatives suggests a formula: the class of h is the longest suffix of h that is also a prefix of the target word. The generic engine does not print that verbal formula. It produces the complete class membership sets and defining experiment predicates. Recognizing the suffix formula from those sets is an explicitly added mathematical interpretation. It was checked on all 3,280 native histories and is proved below; merely noticing the representative names would not establish it.

Let p=ABACABA, L=7, and

\[
k(h)=\max\{j\in\{0,\ldots,L\}:p[0:j]\text{ is a suffix of }h\}.
\tag{6}
\]

For any next letter a,

\[
k(\operatorname{last}_L(ha))=k(p[0:k(h)]a).
\tag{7}
\]

To prove (7), a nonempty matching prefix of length j at the end of ha has a prefix of length j−1 at the end of h. Therefore j−1≤k(h), and that shorter prefix is also a suffix of p[0:k(h)]. Conversely, any prefix ending p[0:k(h)]a also ends ha. Truncation at L cannot remove a suffix of length at most L. The possible matching lengths therefore coincide. The alarm equals 1 exactly when k=L.

Equation (7) proves that the eight computed updates suffice for every future word. The classes are genuinely distinct: for i<j, append p[j:L] to the representative p[0:j]. It reaches p, whereas p[0:i]p[j:L] has length below L and cannot trigger the alarm. Thus no smaller exact predictive summary can solve the stated capability. This is a direct native proof independent of the program's finite checks.

The mechanism is the established pattern-matching construction associated with Knuth, Morris and Pratt. That authored method is a stronger comparator than a raw history table and is credited as such. The present result is recovery from the general finite procedure and a verified source-to-figure construction, not historical novelty in pattern matching. See Knuth, Morris and Pratt, *Fast Pattern Matching in Strings*, SIAM Journal on Computing 6(2), 323–350 (1977), <https://doi.org/10.1137/0206024>.

### Selected readings and rivals

The figure gives these state paths:

\[
\begin{aligned}
ABA\text{ then }CABA &: 3\to4\to5\to6\to7,\\
BAA\text{ then }CABA &: 1\to0\to1\to2\to3.
\end{aligned}
\]

Their final alarms are 1 and 0. The histories ABA and BAA have the same length, the same counts of each letter, the same final letter, and the same current alarm. Those familiar summaries cannot license the requested substitution. The generated word CABA states exactly what their depiction lost: a difference in the native continuation that completes the target.

Starting empty and typing ABABACABA gives

\[
0,1,2,3,2,3,4,5,6,7.
\tag{8}
\]

A rival that resets to zero at every mismatch makes an incorrect prediction. At the fourth letter, ABAB still ends in AB; the required update is 3→2 under B. Resetting to zero would lose that live suffix and miss the eventual alarm. The B-panel visibly preserves it. This changed use is not a different labelling of the four-row parity example: it asks for a predictive memory under arbitrary native composition, and the failure is loss of a surviving continuation.

### What determined the drawing

The eight classes are the new units. A marked port denotes one class. A path denotes the exact effect of one native input letter on that class. Repeated port numbers across the three panels denote the same class; changing panels is an indexed reference operation, charged as such. The printed strings are representative names justified by (6), not assertions that every native history in that class equals the representative.

The complete compatible-equivalence search returns eight relations but no nontrivial exact product. Independent coordinate axes are therefore rejected within the promised construction. The transition panels retain the action dependence. The algorithm determines the paths; the compositor chooses three panels and vertical placement. It does not claim that the lettering, typography or placement was mathematically unique.

## 2. A changed requested reading warrants a different repair

Keep the same native history update, but request the number of A letters in the retained word. This is a change of use, not a change of the source transitions. The original alarm concept is insufficient: histories A and AA denote the same old unit but have different current counts.

**Read before the answer.** Starting with ABACABA, type C and then A. Use the shift and sum in the next figure to determine the two successive counts.

![Derived age indicators and their dependent shift](figures/02-count-control.png)

The generic experiment-refinement stage now produces 128 classes. A compact interpretation follows from the same kind of generated continuations. Let c_j(h) be the native count after appending j copies of B, for 0≤j≤7. Pad a short history on the left with non-A positions. Then

\[
b_j(h)=c_j(h)-c_{j+1}(h),\qquad 0\le j<7,
\tag{9}
\]

is the indicator that the j-th position from the oldest end is A. This formula follows because the next appended B contributes no A and removes exactly that position. The full mask is obtained from the eight native experiment results; it was not an input coordinate.

Its update under a letter a is

\[
(b_0,b_1,\ldots,b_6)
\longmapsto
(b_1,b_2,\ldots,b_6,\mathbf 1_{a=A}),
\qquad
\text{count}=\sum_{j=0}^6 b_j.
\tag{10}
\]

Equation (10) proves sufficiency for every future word. Equation (9) proves that different masks are distinguishable by the requested experiments. Every seven-bit mask is attained by a length-seven A/B word, so the 128 masks are in bijection with the 128 predictive classes.

The selected counts are **3 and 4**. More consequentially, the new diagram retains an age distinction that the alarm diagram was entitled to discard. It also does not falsely assert independent coordinate updates: the new oldest bit depends on the previous second-oldest bit. The arrows depict that dependence. For example, histories BABBBBB and BBBBBBB have the same oldest bit, but appending B makes their oldest bits differ. The single oldest-bit equivalence therefore fails the action-compatibility test.

Recognizing successive count differences as expiring A indicators is additional mathematical work, prompted by the generated experiments. It is a completed compression beyond the automatic independent-product construction. The script verifies the full native-to-mask map, all 9,840 native updates, and 22,960 survival-difference identities. It performs generic refinement to obtain the 128 classes; it does not claim to have run the unnecessary full compatible-equivalence enumeration for this separate shift construction.

The result is a different repair for a precisely different lost capability. A fallback path suffices when a partial target match can still be completed; age-dependent shifts are required when future expiration affects a count. Neither repair is prescribed for every difficult subject.

## 3. The disclosed parity discriminator

Let E={000,011,101,110} and U={0,1}³. For every choice of one or two coordinate positions, their projected value sets coincide. After fixing x=1 and y=0, however, E permits only z=1 while U permits z=0 or z=1.

**Figure and task.** Inspect the permitted z values at the selected row and column before using the equation below.

![The same pair projections and different third-reading sets](figures/03-parity-control.png)

The single equation x⊕y⊕z=0 makes the three two-to-one dependencies consequences of one relation. Any coordinate is the exclusive-or of the other two. Three separate pair-projection diagrams erase precisely that three-way constraint. A full relation table preserves it but requires the reader to discover or be given its composition law.

The parity name and this comparison were already supplied in the request. This control verifies that a proposed interpretation can preserve the distinction, but does not establish discovery of the parity idea. The independent controller trial supplies the separate withheld-concept evidence.

The earlier auxiliary-witness construction is also an exact but different account. If a factor denotes a Cartesian product of allowed value sets for the three roles, every nonempty valid factor for E is a singleton. Allowing both bit values at any one role, while fixing one permitted value for each other role, would admit a tuple of opposite parity. Four singleton factors are therefore necessary. That fact shows the limitation of the product-witness vocabulary; it does not show that the native relation has no concise algebraic explanation. The new work makes its own proposal vocabulary equally explicit rather than claiming to search every explanation.

## 4. Reproducibility and evidence limits

`build_illustrations.py` regenerates the native history tables, calls the generic discovery program, checks the compact interpretations, produces the three SVG figures, and uses Inkscape for their PNG previews when available. Its formal history reader parses the actual SVG path endpoints and reconstructs all 24 displayed transitions before answering the native test words. It does not read an answer attribute from the SVG.

The figures have exact 297×210 mm canvases. History ports have 11.5 mm vertical pitch; the smallest text is approximately 10.77 points. Their exact dictionaries, action-panel indexing and arithmetic are part of the reading contract. These are geometric and formal-readback checks, not measurements of human comprehension, speed or spontaneous recognition.
