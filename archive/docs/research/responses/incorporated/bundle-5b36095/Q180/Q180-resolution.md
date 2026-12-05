# Q180 · Discover an incidental relationship through the actions it permits

## Resolution

The required discovery can be done without a vocabulary of crossings, contacts, alignments, or other proposed visual features. Enumerate the **effects and observations of the permitted physical actions**, interpret their returns through the supplied native task, and synthesize a correct reader and a legal redraw. The discovered relation is an exact relation between physical actions, observed replies, and native evidence. A geometric description can be extracted afterward.

This gives a complete construction for finite, fully specified experiments. It also gives three precise limits:

1. Raw geometry does not identify omitted native meanings or omitted interaction laws.
2. Available actions and optimal interaction counts do not identify human attention, error rates, or preferences.
3. A terminating universal solver for arbitrary effectively specified infinite native families is impossible, even with total renderers and total native validators.

The principal experiment supplies a binary matrix, a named raster drawing, a rectangle-selection operation, and six lawful redraws. It does **not** supply the relevant pair of marks, the extra selected identity, a visual relation, or a repair. The program derives the required native selection, discovers that every single selection reaching that target also selects an invalid extra index, proves a two-gesture lower bound, and constructs one-gesture redraws. A separate five-index drawing, a renderer-induced band, and a projected route contact use the same action-effect analysis with independently stated physical operations.

The resulting advantage is an exact reduction in specified actions, or elimination of specified unsupported physical continuations. No measured human advantage is claimed.

### Delivered evidence

- `Q180-gallery.html`: self-contained original/repaired figures and executable reader interactions.
- `engine.py`: raw rectangle enumeration, action-image analysis, exact union-selection costs, implication extraction, and static observation synthesis.
- `finite_model.py`: general bounded finite-state synthesis with uncertain transitions and common terminal evidence.
- `physical.py`: raw flood and contact-following operations, with explicit renderer provenance.
- `run_all.py`, `verify.py`, and the input JSON files: reproduction and independent checks.
- `results.json`, `verification.json`, and `generic-model-results.json`: machine-readable evidence.

The mathematical computations use Python's standard library. Figure generation is separate from discovery. Run `python3 run_all.py`, `python3 finite_model.py`, and `python3 verify.py` from the extracted directory. Run `python3 make_gallery.py` to rebuild the gallery and figures.

## 1. What is supplied, and what is discovered

### 1.1 A contract sufficiently precise to support a decision

Let a native specimen be a mathematical structure with named indices, a query, and a decidable predicate for acceptable evidence. A physical experiment must also specify what the reader can observe and do.

| Supplied information | Its role |
|---|---|
| Native specimens and queries | Define the mathematical task and all cases over which a guarantee is claimed. |
| Valid terminal evidence | Distinguish a correct answer, a required witness, and a required physical selection. |
| Realizable rendered samples | Supply actual geometry; intended source incidences cannot substitute for these samples. |
| Name-to-mark registration, when used | Associate a physical return with native identities. An anonymous drawing does not supply this association automatically. |
| Primitive physical operations and their observations | Define the lower-level observation/action channel, including uncertainty. |
| Initial information and acquisition costs | Prevent free access to data that the reader must otherwise locate or inspect. |
| Legal redraws, specimen changes, and medium changes | Define comparisons and the scope of repair synthesis. |
| Budget and cost coordinates | Define adequacy and design dominance. |

None of these fields is a list of incidental relations to flag. In particular, a native evidence type such as “subsets of these column indices” is supplied by the mathematical task. The subset that satisfies the task is computed from the native predicate; no proposed visual inference is required.

For the executable raster experiments, a `#` is a selectable foreground sample and a `.` is background. Native names are supplied through a public registration and shown in a **nonselectable annotation layer**. Label glyphs are not silently treated as foreground samples. The principal redraw changes which named square occupies each slot. Its binary foreground raster stays the same, while the named drawing and its relations between native indices change.

All gesture counts start with the raster and name registration available. They count complete physical commands, with free exact computation on the native data. They do not measure the time needed to read a matrix, recognize a label, plan a gesture, or acquire an initially unavailable image. If loading the image costs a common amount, that cost must be added on both sides. The analyst's exhaustive scan is also separate from the reader's gesture count.

### 1.2 The general finite model

Fix a design or redraw rule \(d\), a query \(q\), and a finite state set \(X\). A state records the native specimen, unresolved physical uncertainty, and current interaction state. Thus a current selection belongs to the state. It cannot be changed by merely announcing an answer.

Let \(A\) be the finite primitive-action set, \(O\) the finite observation alphabet, and \(E\) the finite terminal-evidence type. The physical transition relation is

\[
T_d\subseteq X\times A\times O\times X.
\]

For every enabled action, its possible observations and successor states are completely specified. Physical uncertainty is expressed by multiple possible transitions, not by silently selecting a favorable one. The decidable predicate

\[
\operatorname{Good}_q(x,e)
\]

tests terminal evidence against the native task and the current physical state. For an exact-selection task, one can take \(E=\{\mathtt{done}\}\) and require that the state's selected identities equal the required native answer. This prevents a solver from replacing an unpaid selection with a free symbolic output.

The reader starts with a nonempty set \(B_0\subseteq X\) of states consistent with its initial information. A reader policy may depend on the query and its observed transcript. It may not depend on the actual hidden state.

This finite model is an effective hypothesis, not a conclusion drawn from a finite collection of photographs. Section 8 identifies what is missing when the hypothesis cannot be justified.

## 2. A discovery construction and its completeness theorem

### 2.1 Generate physical relations before assigning a judgment

Run the permitted primitive actions on the raw sampled drawing or a verified renderer/device model. Record their input addresses, observed replies, geometric footprints, and native effects obtained through registration. For stateful interactions, repeat this from each reachable interaction state. This produces the transition relation above.

For a history \(h\), let \(B(h)\) be the states compatible with that history. After action \(a\) and observed reply \(o\), update by

\[
B[a,o]=\{x':\exists x\in B\;(x,a,o,x')\in T_d\}.
\]

The native evidence licensed by the actual history is derived, not proposed in advance:

\[
J_q(h)=\bigcap_{x\in B(h)}\{e\in E:\operatorname{Good}_q(x,e)\}.
\]

A member of this intersection is one evidence value valid in **every** compatible state. The quantifiers are \(\exists e\,\forall x\), not \(\forall x\,\exists e\). For example, two graphs may both admit a two-edge path while requiring different intermediate vertices. Seeing an identical “yes” badge does not identify a common witness.

The observable relation generated by an inspection program is the set of its possible raw transcripts, together with their physical effects and these derived evidence sets. It need not have a familiar geometric name. Its exact transcript predicate and replayable actions are already an inspection procedure. A compact relation such as “selecting both of these indices also selects that index” is a later explanation of the generated relation.

For a functional native answer, two compatible cases with different answers witness failure of identification. For a task allowing several different witnesses, a larger finite family may be needed to make the intersection empty. The construction retains the whole compatible set; it does not incorrectly promise a two-case certificate for every witness problem.

### 2.2 Exact reader synthesis

Define

\[
W_0(B)\iff \exists e\in E\;\forall x\in B\;\operatorname{Good}_q(x,e),
\]

and

\[
W_{k+1}(B)\iff W_0(B)\;\lor\;
\exists a\in A_B\;\forall o\text{ with }B[a,o]\ne\varnothing:\ W_k(B[a,o]).
\]

Here \(A_B\) consists of actions enabled in every state in \(B\). If enabledness is itself visible, its observation is explicitly part of the channel.

**Theorem 1.** \(W_k(B)\) holds exactly when there is a policy using at most \(k\) actions that terminates with acceptable native evidence for every state in \(B\) and every permitted physical outcome.

**Proof.** With zero actions, the policy must submit one common evidence value, exactly the condition defining \(W_0\). With at most \(k+1\) actions, the policy either stops or chooses a first action using only its current information. For every possible observation, its continuation must solve the corresponding successor set within \(k\) actions. The induction hypothesis proves necessity. Conversely, a witness action and a winning continuation for each possible reply form a legal policy of depth at most \(k+1\). This proves sufficiency. ∎

The construction returns the successful policy or the failed successor conditions. These are checkable against the raw transition table and native validator. It is complete for correct-policy existence and the declared optimal cost within the horizon, checking candidate actions against all possible replies. It may stop expanding a belief once acceptable terminal evidence is available; it does not claim to print every feasible transcript or every description of a visual relationship. No supplied visual conclusion is required.

If \(m=|A|\), \(r=|O|\), and \(e=|E|\), the number of syntactic policies of depth at most \(k\) is bounded by

\[
P_0=e,\qquad P_{k+1}\le e+mP_k^r.
\]

Multiplying by the number of legal candidate designs bounds literal design/policy enumeration. This is a justified finite search scope, not a practical complexity guarantee. Reusing the answer for each pair \((B,k)\) avoids recomputing identical suffix problems; there are at most \((k+1)(2^{|X|}-1)\) such pairs.

### 2.3 A bound without a supplied horizon in the finite-state case

There are at most \(2^{|X|}-1\) nonempty belief sets. The monotone iteration above therefore reaches its fixed point after at most that many strict addition rounds. A winning set has a policy whose iteration rank decreases after each action, so a policy of depth at most \(2^{|X|}-1\) suffices.

Conversely, a policy that terminates on every allowed execution has bounded depth in this finite-branching model. If its tree had arbitrarily long finite branches, one could repeatedly choose a child having arbitrarily long descendants and construct a nonterminating branch. Thus the fixed point finds every **sure-terminating** correct policy in a complete finite-state model.

This statement concerns all permitted outcomes. Almost-sure termination under a probability law is a different requirement. Infinite native or physical state families also require a separate finite abstraction with a proved preservation theorem.

### 2.4 Why this is discovery, and what it does not add

The input fixes physical operations and native validity. The output supplies:

1. actual operation parameters and raw replies;
2. the native effects and conclusions supported by those replies;
3. a failed task budget, an unsupported target-anchored effect, or a specified policy's loss;
4. legal alternative drawings, their correct reader policies, and their cost comparisons.

Neither a named geometric relation nor a proposed inference is an input. However, the primitive interaction vocabulary is still an input. A contact-following action and a rectangle brush are different physical capabilities. Deriving an unknown device's action semantics from its appearance alone is not part of the theorem.

Under exactly the same channel, task, budget, uncertainty, and redraw family, exhaustive bounded program enumeration obtains the same diagnoses. The transferable benefit is the uniform interface, reuse of belief states and action effects, and explicit certificates. There is no claimed decision power beyond complete finite search.

## 3. A useful exact specialization: selectable native subsets

### 3.1 Discover the entire primitive-action image

Suppose the native indices form a finite set \(I\), each deterministic primitive selection returns a subset of \(I\), and successive selections add by union. Derive

\[
\mathcal F_d=\{S_a:a\in A\}\subseteq\mathcal P(I)
\]

from the raw actions. Keep the parameter values and painted samples witnessing every distinct return. The **exact** relation is membership in \(\mathcal F_d\); no feature vocabulary is needed.

The reachable selection sets after at most \(k\) gestures are

\[
R_0=\{\varnothing\},\qquad
R_{k+1}=R_k\cup\{K\cup S:K\in R_k,\ S\in\mathcal F_d\}.
\]

Breadth-first search over the \(2^{|I|}\) selected sets gives the minimum gesture count and an actual sequence. Since selection cannot remove an unwanted identity, an exact sequence for target \(T\) can use only primitive returns contained in \(T\).

This also gives an exact reusable quotient in this specialization. Two primitive commands returning the same subset have the same successor \(K\cup S\) from every current selection \(K\), the same unit cost, and no further state-changing effect. Replacing either by one retained representative preserves every selection sequence. Conversely, every sequence of retained effects lifts to the stored physical commands. Thus one breadth-first search computes costs for **all** native target subsets in at most \(2^{|I|}|\mathcal F_d|\) candidate set-union transitions, after the raw action image has been generated. Set unions operate on \(|I|\)-bit sets; this transition count is not a claim of constant bit cost. The quotient fails if equal immediate returns have different later effects, observations relevant to hidden states, or action costs; the general transition model must retain those distinctions.

**Theorem 2.** A target \(T\) is attainable exactly when it is a union of members of \(\mathcal F_d\). If attainable, it has a sequence of at most \(|T|\) gestures.

**Proof.** The state-update law makes every actual sequence such a union, and every finite union gives a sequence. Remove from a shortest sequence any gesture adding no new identity. Each remaining gesture adds at least one identity of \(T\), so at most \(|T|\) remain. ∎

This gives a complete horizon for this selection contract. A device with subtraction, reset, uncertainty, or changing hit regions must instead use the corresponding transition model; silently adding those capabilities would change the answer.

### 3.2 Extract a relationship after the action search

For each subset \(T\) and index \(b\notin T\), test

\[
T\subseteq S\Longrightarrow b\in S\qquad(S\in\mathcal F_d).
\]

Retain only antecedents that have at least one covering action and are inclusion-minimal for that consequence. These are generated implications between native identities in physical selection results. Their sites are obtained from the witnesses' actual coordinates.

Equivalently, when some primitive return covers \(T\), define

\[
\operatorname{cl}_d(T)=\bigcap\{S\in\mathcal F_d:T\subseteq S\}.
\]

An index in \(\operatorname{cl}_d(T)\setminus T\) proves that no single primitive action selects exactly \(T\). If there is no covering action, report that directly; do not obtain a warning from a vacuous implication.

**Closure is an explanation, not the complete criterion.** For

\[
\mathcal F=\{\{a,b\},\{a,c\}\},\qquad T=\{a\},
\]

the intersection of covering returns is \(T\), yet no action or union of actions selects \(T\). More generally, different actions can force different extra indices, with none forced by all. The exact action image and reachability calculation are retained so that these cases are not missed. Pairwise relations can likewise miss constraints requiring three or more selected indices.

For uncertain actions, even the unlabelled set of possible effects is insufficient. An action that might return \(A\) or \(AB\) does not guarantee exact \(A\). Keep which alternatives belong to each action and which observations distinguish them. The general solver does this.

## 4. What warrants a repair

Four judgments must be distinguished.

| Judgment | Required evidence | What it establishes |
|---|---|---|
| Warranted native use | Every compatible native case accepts the proposed evidence/effect. | The reading or action is sound in that scope. |
| Available unsupported use | A task-anchored physical execution has a native-invalid effect. | The medium permits that unsupported use. |
| Avoidable operational cost | A lower bound applies to every correct policy on the original; a lawful redraw attains a lower cost. | A specified cost can be reduced. |
| Reader loss | A specified controller or measured reader policy incurs error or extra cost. | Loss for that controller or measured population/protocol. |

Merely finding a program that makes a wrong selection is not a useful diagnosis: deliberately tapping a wrong mark is possible on adequate displays. The principal experiment therefore proves that **every** one-gesture attempt fails and exhibits a two-gesture solution. The route experiment instead reports unsupported continuations while explicitly retaining the correct one-gesture route.

### 4.1 Cost and adequacy

For a finite horizon and specified nonnegative action costs, let

\[
V_0(B)=\begin{cases}0& W_0(B),\\+\infty&\text{otherwise,}\end{cases}
\]

\[
V_{k+1}(B)=\min\left(V_0(B),\min_{a\in A_B}\left[c(a)+
\max_{o:B[a,o]\ne\varnothing}V_k(B[a,o])\right]\right).
\]

The first-action argument from Theorem 1 proves exactness. Expected cost requires probabilities; a set of allowed outcomes does not identify an expectation.

For legal redraws \(D\), a finite avoidable cost is

\[
V_d(q)-\min_{d'\in D}V_{d'}(q).
\]

An impossible original and feasible repair are reported as a feasibility change, not by subtracting infinities. With several promised tasks or other cost coordinates, retain every nondominated cost vector. Each coordinate must be evaluated on an actual realizable design. Do not combine independently optimal coordinates into a nonexistent drawing.

### 4.2 A precise free-to-ignore condition

Suppose the original and redraw agree on the observations and state changes of a restricted action set, and one correct policy using those actions has cost \(c\) on both. The changed relationship imposes no extra cost on that policy. To prove equality of *optimal* costs, also give a matching lower bound.

For example, an independently registered-name command selects \(A\) in one action on both banded and unbanded drawings. Starting from an empty selection, a nonempty required selection needs at least one action. The optimum is therefore exactly one on both. The band has no unavoidable gesture penalty under that expanded contract.

The three-sample control in `run_all.py` makes the same point for inspections. Two binary samples determine their XOR; a third sample is an independent nuisance bit. Across all eight source/layout cases, two inspections are necessary and sufficient, with or without the nuisance sample. A reader required to scan all three pays three, but that is a different policy contract. The visible extra sample alone does not establish that cost.

Necessary marks can nevertheless impose a joint action constraint: all three principal squares are legitimate named indices, yet their arrangement prevents a one-gesture exact selection required by the native task. Counting removable or unused marks cannot express this obstruction.

## 5. Principal result: a matrix kernel and a rectangle brush

### 5.1 Native subject and evidence, before inspecting the drawing

The subject is an indexed matrix over \(\mathbb F_2\), with distinct column indices \(A,B,C\):

\[
M=\begin{pmatrix}1&0&1\\0&1&0\end{pmatrix}.
\]

The fixed task is: **physically select the support of the unique nonzero null vector**. The matrix is public native data. The validator enumerates all nonzero binary vectors and tests \(Mx=0\); it receives no target subset from the visual analysis.

The equations are \(x_A+x_C=0\) and \(x_B=0\). Thus the only nonzero solution is \((1,0,1)\), and the required physical selection is \(\{A,C\}\). The equality of columns \(A\) and \(C\) does not identify their indices: they remain distinct selectable native indices.

### 5.2 Raw drawing and available action

The selectable image has width 27 and height 12. In the original, the masks are

\[
\begin{aligned}
A&=\{3,4,5,6\}\times\{4,5,6,7\},\\
B&=\{11,12,13,14\}\times\{4,5,6,7\},\\
C&=\{19,20,21,22\}\times\{4,5,6,7\}.
\end{aligned}
\]

The three masks are disjoint and have no foreground contact. Every native column index must retain one separately selectable mask; deleting \(B\) is not a lawful redraw. A primitive command chooses any inclusive integer-pixel rectangle and selects every named mask having at least one painted sample in that rectangle. Commands add selected identities by union. No removal or direct native-name selection is available in this contract.

There are exactly

\[
\frac{27\cdot28}{2}\frac{12\cdot13}{2}=29,484
\]

primitive rectangles. The engine enumerates all of them from the raster. It uses no test for betweenness, alignment, or a supplied troublesome pair.

### 5.3 The discovered relation and actual native failure

The computed primitive action image is exactly

\[
\mathcal F=
\{\varnothing,A,B,C,AB,BC,ABC\},
\]

where, for example, \(AB\) denotes the subset \(\{A,B\}\), not a product or a new native index. The only nontrivial inclusion-minimal positive implication is

\[
\boxed{A,C\in S\Longrightarrow B\in S.}
\]

The engine derives both the antecedent and consequent from the action returns. It then compares them with the independently derived null-vector support.

A reader dragging the rectangle spanning the two required named squares obtains \(ABC\). This is a native-invalid answer because

\[
M(1,1,1)^T=(0,1)^T\ne0.
\]

The defect is not inferred from the number of marks. It is the specific relation between a physical selection and the native equation.

**One-gesture lower bound.** Any rectangle meeting both outer masks has an x interval reaching from the left mask to the right mask. It therefore spans all x coordinates of the middle mask. Its y interval meets \(\{4,5,6,7\}\), the vertical support of all three masks. It must therefore meet the middle mask. No one-gesture exact answer exists. Two rectangles selecting the singleton masks \(A\) and \(C\) give an exact answer. Hence the optimum is exactly two.

This argument applies to every permitted rectangle, including rectangles touching only a boundary sample of a square. It does not depend on assuming that a reader draws a full bounding rectangle.

### 5.4 Synthesize a redraw of the same matrix

The legal redraw family consists of all six assignments of the three named masks to the same three slots. The matrix columns retain their native indices; the matrix does not change. The analyzer evaluates every redraw, rather than receiving a repaired order.

In the displayed repair, the left-to-right order is \(A,C,B\). A single rectangle selects \(AC\), so the task optimum is one. Four of the six orders attain that minimum. The report preserves those ties; the gallery displays one.

![Exact original and repaired principal drawings](figures/principal.svg)

Every native singleton remains selectable in one gesture. Every native subset remains attainable by a union of singleton selections. The source matrix, all three distinct indices, the null-vector answer, and both named basis selections remain meaningful. The repair changes some acquisition costs.

For the same matrix, \(AB\) and \(BC\) are both bases. If the brief also values selecting each of these specified bases, evaluate the three tasks \((AC,AB,BC)\):

| Slot order, up to reversal | Null-support \(AC\) | Basis \(AB\) | Basis \(BC\) |
|---|---:|---:|---:|
| \(A,B,C\) | 2 | 1 | 1 |
| \(A,C,B\) | 1 | 2 | 1 |
| \(B,A,C\) | 1 | 1 | 2 |

All three profiles are nondominated within the full six-order search. Restricting attention to only \(AC\) and \(AB\) would be different: the third order improves both. Consequently the incomparability claim is made for the displayed **three-task** contract, not for an incorrectly truncated comparison. No human preference selects a unique design from these profiles.

### 5.5 Change the mathematical subject while retaining the selectable marks

Keep the original named geometry and the same null-vector task, but change the matrix to

\[
M'=\begin{pmatrix}1&0&1\\0&1&1\end{pmatrix}.
\]

Its equations give \(x_A=x_B=x_C\), so the unique nonzero null vector is \((1,1,1)\). The exact same physical return \(ABC\) is now correct and takes one gesture. The selected samples, native registration, and physical action relation have not changed; the public native matrix has.

These two fully specified inputs are not claimed to be semantically indistinguishable: their matrix tables differ. They demonstrate that the geometric relation cannot receive a native verdict independently of the source mathematics.

### 5.6 All native cases in the declared family

The complete principal native family consists of all rank-two binary \(2\times3\) matrices with nonzero columns. There are \(3^3-3=24\): choose each column from the three nonzero vectors, excluding the three constant-column choices. Each has exactly one nonzero null vector.

The executable evaluates all 24 matrices on all six layouts, for 144 source/layout cases. Exactly six matrices have null support \(ABC\); the other 18 require a pair. For each layout, one pair occupies the two outer slots. The complete audit gives 108 cases with optimum one and 36 with optimum two. Thus the claims about the displayed matrices sit within an exhaustive declared native domain, not a visual inference checked only on its positive example.

### 5.7 Ordinary symbolic reading

Symbolically computing \((1,0,1)\) already solves the algebraic question. It does not satisfy this experiment's additional demand for a physical selection. If the interface accepts a native-index list in one submission, it solves the selection task in one action on either drawing. The geometric cost then disappears. If the task asks only for the vector, gesture cost is inapplicable. The result therefore concerns an explicitly required physical action, not a claim that the drawing is superior to algebra.

## 6. Route and filled-region diagnostics

### 6.1 Projected strands: a physically available unsupported continuation

The original source consists of a \(W\!\!\to E\) strand at height \(z=0\) and an \(N\!\!\to S\) strand at height \(z=1\). Orthographic projection produces foreground samples

\[
\{(x,10):2\le x\le18\}\ \cup\
\{(10,y):2\le y\le18\}.
\]

The native incidence is the matching \(\{WE,NS\}\). The shared projected sample does not make the source strands incident.

A permitted contact-following gesture starts at a named endpoint, moves between four-neighbour foreground samples, and stops at the first different named endpoint. The physical adapter performs graph search on those raw samples. It does not test for a crossing. From \(W\), it discovers returns \(E,N,S\) and a 16-step coordinate path to each. Turning toward \(N\) or \(S\) is a physically available unsupported native continuation.

For the junction control, both strands have \(z=0\) and their common point is a native junction. The raster stays identical, and all three endpoint returns are now natively connected to \(W\).

The same-matching repair redraws the two matched pairs as separated horizontal paths, preserving all four names and both native incidences. Endpoint positions are allowed to change. This does not claim to separate four fixed alternating boundary endpoints in one plane. Each matched pair still has a 16-step, one-gesture route; unmatched returns disappear.

![Projected contact, junction control, and same-matching repair](figures/routes.svg)

The original and repair both admit a correct one-gesture \(W\)-to-\(E\) path. Therefore the repair is not credited with a reduction in optimum route gestures. It improves a contract requiring **every physically permitted first-terminal continuation** to respect native incidence. Under a deliberately chosen straight path, the original already succeeds. Actual confusion or error reduction requires reader evidence.

There are infinitely many walks if revisits are allowed, but the endpoint search is complete: remove repeated-vertex loops from a successful walk. Its endpoints and first-terminal property remain, yielding a simple path of at most the number of foreground samples minus one steps. Search stops expansion at every other terminal and thus finds every possible return.

### 6.2 A renderer-induced band between filled regions

The native painted stencils \(A\) and \(B\) are disjoint. Each has a rectangular region and a narrow facing tip. On row \(y=7\), the left tip ends at \(x=9\) and the right begins at \(x=11\), leaving sample \((10,7)\) unpainted in the source stencil.

The renderer dilates each foreground sample horizontally by one sample. Both tips then paint \((10,7)\), creating a one-sample-high band in the actual raster. The physical command floods the four-neighbour foreground class reached from a tapped sample and returns all registered identities reached by that class. It uses the actual raster, not the source stencil's intended separation.

The complete action image is

\[
\mathcal F_{\mathrm{band}}=\{\varnothing,AB\}.
\]

The native subject is a public partition. The fixed task is to select the block containing \(A\). For partition \(\{\{A\},\{B\}\}\), every foreground tap gives an invalid union. No number of union-add flood gestures can select exactly \(A\). For partition \(\{\{A,B\}\}\), the same raster and same foreground tap give the correct one-gesture answer.

The lawful repair family translates \(B\)'s source stencil rightward by 0, 1, 2, 3, or 4 samples, keeping the renderer and partition fixed. At displacement one, the dilated tips still touch. At displacement two, a blank sample separates them. The action image becomes \(\{\varnothing,A,B\}\). The search therefore derives displacement two as the first feasible repair in that family; it is not given a band location or a gap detector.

![Original rendered band and a separating redraw](figures/fill.svg)

| Required native selection | Original | Separated redraw |
|---|---:|---:|
| \(A\) | Impossible | 1 gesture |
| \(AB\) | 1 gesture | 2 gestures |
| \(A\), with an independent registered-name command | 1 gesture | 1 gesture |

The final row establishes exactly when this formally irrelevant band is free to ignore. The first two rows preserve the real tradeoff when both singleton and group selection matter.

The grid guarantee has a checkable physical premise. If horizontal dilation radius is at most \(R\), and the two tips are the only possible route between the stencils, leaving at least \(2R+1\) blank source samples between the tips guarantees at least one blank rendered sample. Here \(R=1\); translating by two changes the source gap from one to three blank samples. Without a bound on renderer spread, a fixed gap has no universal certificate.

## 7. Independent transfer: five matrix indices in two dimensions

This input was authored separately from the analyzer. It is a synthetic transfer check, not a blinded experiment or a usability study. Its builder supplies the native matrix, five calibrated masks, and a candidate redraw. It supplies no target selection, visual implication, defect site, or detector. The analyzer remains unchanged.

The native matrix is

\[
N=\begin{pmatrix}
1&0&0&0&1\\
0&1&0&0&0\\
0&0&1&0&1\\
0&0&0&1&1
\end{pmatrix},
\]

with indices \(p,q,r,s,t\). The fixed task remains selection of the unique nonzero null support. The first four columns are a basis. The equations give \(p=t\), \(q=0\), \(r=t\), \(s=t\), hence the required support is \(\{p,r,s,t\}\).

Every mask is a \(2\times2\) square on a \(32\times24\) raster:

| Native index | Original upper-left sample | Candidate redraw |
|---|---:|---:|
| \(p\) | \((2,3)\) | \((2,3)\) |
| \(q\) | \((14,11)\) | \((30,11)\) |
| \(r\) | \((26,5)\) | \((26,5)\) |
| \(s\) | \((5,20)\) | \((5,20)\) |
| \(t\) | \((24,18)\) | \((24,18)\) |

The analyzer checks all 158,400 integer-pixel rectangles. The original has 23 distinct selection effects. It derives, among other minimal implications,

\[
p,t\in S\Longrightarrow q\in S,
\qquad
r,s\in S\Longrightarrow q\in S.
\]

Neither implication was supplied. They explain why one rectangle cannot select the computed null support. A top rectangle selects \(p,r\), and a bottom rectangle selects \(s,t\), so the exact optimum is two.

After the permitted candidate redraw moves \(q\) rightward, one rectangle selects \(p,r,s,t\) without \(q\); the optimum becomes one. The report calls this **assessment of an independently supplied candidate**, not a second claim of withheld-repair synthesis. Actual synthesis without a supplied repair has already been established by the exhaustive principal and flood redraw searches.

![Independent two-dimensional selection experiment](figures/transfer.svg)

Changing only the final column of \(N\) to \((1,1,1,1)^T\) makes the unique nonzero null vector \(11111\). The original all-five return then becomes correct. The raw selectable raster and name registration remain exactly identical.

If selecting the specified pair \(\{p,q\}\) is an additional task, its cost changes from one to two under this candidate redraw: a rectangle reaching both the relocated \(p\) and \(q\) also reaches \(r\). The two candidate cost vectors are consequently \((2,1)\) and \((1,2)\). This is incomparability between these two candidates, not a proof of optimality among every possible relocation of five squares.

All original and repaired masks are disjoint. A fixed crossing/contact detector reports no interaction in either drawing. The relation relevant to the task is an action-induced inclusion constraint. A detector vocabulary that explicitly computes the complete rectangle-action relation could find it too; the result does not claim otherwise.

## 8. Identification limits and attainable remedies

The supplied contract can omit information that no amount of analysis of the same raster supplies. The following are literal indistinguishability arguments.

### 8.1 Omitted native interpretation

Suppose the input gives a banded raster and its flood response \(AB\), but omits the native partition and required evidence. Two completions agree on every supplied physical datum: one requires the singleton block \(A\), while the other requires the block \(AB\). The same action is invalid in the first and valid in the second. A method receiving only their common input cannot choose both warranted judgments.

**Missing evidence:** a native query/validator and the identity-to-mark association. A renderer identity pass, source metadata, or controlled intervention that changes one named source while tracking its marks can supply the association. Once the singleton partition is specified, the certified two-sample translation above is an attainable repair. When the native table is already supplied, the two cases are semantic controls rather than ambiguous inputs.

### 8.2 Omitted action law

The same visible banded raster can be displayed by an interface whose command selects a registered native identity, or by an interface whose command floods connected foreground samples. These interfaces can return \(A\) and \(AB\), respectively, at the same apparent location. A static photograph does not determine which interaction law applies.

**Missing evidence:** actual action trials, the device's specified hit/selection semantics, and any uncertainty bound. Under the flood law, separate the rendered sets. Under the registered-name law, the exact one-action lower and upper bounds show no unavoidable singleton cost to repair. If both commands are available, both belong to the model.

### 8.3 Omitted reader behavior

Now suppose both commands are available and their laws are known. Reader policy \(P_0\) always uses the registered-name command and succeeds. Reader policy \(P_1\) uses the foreground flood and returns the wrong union. The native task, drawing, and available operations are identical. Without a policy or behavior data, the observed-input contract is compatible with error probabilities zero and one, and with mixtures between them.

**Missing evidence:** action/error logs or an explicitly specified controller. To estimate a human repair effect, compare the original and repair under a specified assignment and task protocol, recording errors and costs. A fixation observation alone does not establish a native inference. The deterministic flood contract already justifies a geometric repair for users required to use that operation; a population error reduction remains unmeasured.

### 8.4 Incomplete calibration and physical uncertainty

For any finite set of tested world/action pairs with an untested pair, two total channels can agree on every test and differ at that pair: one returns the target, the other a strict superset. They fit the same calibration record but yield incompatible universal guarantees.

**Missing evidence:** exhaustive coverage of a finite declared domain, a justified parametric channel model, or a certified physical bound. Merely repeating already-tested pairs does not settle an untested discrepancy. Under a bound, put every permitted outcome into the transition relation and synthesize robustly. Under bounded dilation, the explicit gap rule above supplies an attainable repair.

The same issue arises when a nominal sample grid cannot distinguish two native cases. For state-preserving inspections and fixed native evidence sets, identical allowed observation trees with disjoint valid evidence sets preclude a correct reader. For state-changing actions, the test must instead use the compatible successor states at each feasible stopping history; initial disjointness alone is insufficient. A finer channel or an extra independently registered observation can repair an observation obstruction only if it is actually available and separates the cases.

### 8.5 What an observation collision proves

Consider state-preserving inspections, fixed native answer/witness sets, and two cases with identical allowed observation trees through budget \(k\). Any deterministic reader sees the same history and chooses the same terminal evidence. If the valid evidence sets are disjoint, a zero-error policy at that budget is impossible. Randomization cannot provide sure correctness: fix its random seed and apply the same argument.

For state-changing actions, the general condition is that **every feasible common stopping history leaves no common acceptable terminal evidence among its compatible successor states**. An action might otherwise make evidence valid that was invalid initially. The belief-state theorem uses precisely the successor-state predicate, so it does not confuse an initial observation collision with an irreversible obstruction.

For two distinct singleton answers with stated prior probabilities \(p\) and \(1-p\), their identical observation law forces the same output distribution. Average error is at least \(\min(p,1-p)\), which is \(1/2\) at equal priors. No population error number follows without the prior and observation-law assumptions. Every shortcut must be included before claiming the trees are identical.

Conversely, if two designs have corresponding action/observation/effect trees, native validity, and costs, every admitted policy has the same performance on both. A visual difference outside the specified channel has no operational significance in that contract.

### 8.6 No unrestricted effective completeness theorem

Here is an obstruction even when all individual rendering and native-validation computations terminate. Let \(P\) be an arbitrary machine, and let native cases be integers \(n\ge0\). Define

\[
b_P(0)=0,\qquad
b_P(n)=\mathbf 1[\text{\(P\) halts within \(n\) simulated steps}]\quad(n>0).
\]

This native function is total: it uses bounded simulation. Render each case as a finite image bearing its numeral and an identical calibration tile. The permitted observation channel reads only the tile, not the numeral; the reader does not receive \(n\) separately. Rendering and every allowed observation are total.

If \(P\) never halts, the constant answer zero is universally correct. If \(P\) halts, case zero and a sufficiently large case require different answers but have identical allowed observations, so no universally correct reader exists. A solver deciding universal readability for all such effectively described infinite families would therefore decide nonhalting and, by complement, halting. The diagonal program that halts exactly when that decider says it does not halt contradicts the existence of such a decider.

Thus the finite-domain or other effective abstraction premise is essential. The result does not infer undecidability from a nonterminating renderer, an unspecified physical effect, or an empirical difficulty. Giving the reader access to the numeral changes this particular contract and removes its observation obstruction, as it should.

## 9. Baselines and the precise additional benefit

### 9.1 Fixed geometric feature vocabulary

The linked sampled-drawing engine scans a declared grammar including pixel equalities, pigment mixtures, neighbour boundaries, aligned boundaries, and bracketed runs. Its task meanings are checked against the supplied finite source/layout table. It explicitly states the limits of its grammar and sampling channel. [Raster evidence baseline](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/raster_evidence/README.md)

A crossing/contact-only scan misses the principal and transfer selection constraints: all the named masks are separated. The present method derives the entire image of the supplied physical operation, so it can discover an implication absent from that scan. This is not a theorem that every finite vocabulary fails: a vocabulary encoding the entire raster, registration, and action law can reproduce the same result. A feature summary is adequate exactly for downstream decisions that factor through it.

### 9.2 Marked sites outside minimal task certificates

Q52 charges specified conspicuous sites outside every applicable inclusion-minimal short certificate, then optimizes that declared burden. It distinguishes reading and justification requirements from this site accounting. [Declared-burden baseline](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q52.md)

Certificate membership does not determine physical selection cost. In the principal task, the matrix can already be known and the null vector can already be computed; an exact physical selection still needs two original gestures. Conversely, the independent nuisance sample can be skipped at no optimal inspection cost. If certificates are expanded to include complete feasible action histories and their state changes, they can express the present obstruction, but that expansion supplies precisely the missing operational information.

### 9.3 Finite enumeration of bounded inspection programs

With the same complete input, this baseline already settles the diagnosis and repair. Theorem 1 is an exact organization of that search. No additional expressive power or asymptotic improvement is asserted. Reusable belief states, quotients by identical physical effects in the deterministic selection specialization, and raw replay certificates are the transferable benefits.

The earlier decisions such a search assumes are substantive: which actions are physically available, what their replies cost, how replies map to native evidence, which worlds remain possible, and what edits are lawful. None can be obtained solely by enumerating programs after omitting it from the specification.

### 9.4 Combinations of calibrated measurements

Q151 derives native binary readings under a calibrated affine measurement law and states its stable-address and access assumptions. Its supplied scalar operations and their calibration define that scope. [Calibrated-measurement baseline](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q151.md)

In the present construction, those measurements can be the primitive observations. If the full physical channel reduces to their calibrated values, their combinations can give the same answer. If they omit the effects of an actual selection operation, knowing the mathematical answer does not settle selection feasibility. The principal reader already has the matrix; the remaining obstruction is in the command's native return. A lossless raw measurement together with the action evaluator can again reproduce the analysis.

### 9.5 Checking a supplied proposed inference

Checking \(h\Rightarrow e\) against every native case is the test \(e\in J_q(h)\). It is a necessary step, but one supplied inference does not enumerate histories, possible native evidence, or legal edits. The construction performs those searches. Conversely, a complete enumerator wrapped around a universal checker is extensionally equivalent. Native meaning remains supplied by the task in either approach.

### 9.6 Domain-level comparison

The linked quality framework distinguishes native validity, actual inspection costs, legal redraws, and reader-dependent claims. This resolution supplies a relation-independent search over the admitted physical action semantics and makes its completeness and nonidentification boundaries explicit. [Diagram-quality framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/docs/domain-problems/diagram-quality.md)

There is no asserted unique optimum beyond the declared costs. The principal's three task profiles and the flood singleton/group profiles demonstrate why preserving incomparable alternatives is necessary.

## 10. Verification and exact scope of the evidence

The independent verifier uses direct per-pixel rectangle intersection rather than the engine's row-bitset calculation, and literal action-sequence enumeration rather than its selected-state breadth-first search. It checks the following finite domains:

| Check | Scope |
|---|---:|
| All action-effect families on three native identities | 256 families |
| Family/target minimum-cost comparisons | 2,048 |
| Literal action sequences of length at most three | 28,416 |
| Minimal positive implications | 309 |
| Forced-extra truth-table comparisons | 2,048 |
| Independent raw rectangle enumeration, with multiplicities | 187,884 rectangles |
| Four-state, two-binary-observation tables with all Boolean tasks | 4,096 table/task pairs |
| Successful state/policy replays | 7,520 |
| Principal native matrices and layouts | 24 × 6 = 144 |
| Independent transfer inputs | 3 |
| Flood translations and registered-name controls | 5 each |
| Route coordinate paths | 16 across 8 start/layout pairs |

It also checks two closure-insufficiency examples and the common-witness quantifier. The general finite-state module separately exercises uncertain irreversible returns, observation collisions, permitted name shortcuts, route safety under different native subjects, and physically stored selection states. These are finite executable controls for the implementations; Theorems 1 and 2 supply the general arguments.

The raw inputs have 19 cases: seven principal matrix/layout inputs, three independently authored transfer inputs, six flood inputs, and three route inputs. The principal and flood repair sets are exhausted. The five-index redraw is an assessed candidate. No benchmark of human attention, salience, cursor control, or task preference is present.

## 11. Request closure

| Requirement | Resolution |
|---|---|
| Discover without a supplied incidental relation or site list | Enumerate raw physical action effects and derive their native implications; principal input supplies neither the selected pair nor its extra return. |
| Show an actual inspection or action and the original native decision | Raw brush, flood, and coordinate-path witnesses; native null-vector, partition, and incidence validators. |
| Distinguish warranted, harmless, unsupported, and costly uses | Separate universal validity, physical availability, exact optimal cost, and measured-policy loss. |
| Explain when required marks create an unavoidable burden | Exact one-gesture obstruction for the computed null support; infinite flood-only singleton obstruction. |
| Explain when a relation is free to ignore | Independent-name one-action proof and nuisance-sample two-inspection proof. |
| Produce and assess repairs of the same subject | Exhaustive six-order and five-translation searches; independent two-dimensional candidate assessment. |
| Preserve useful readings and incomparable alternatives | All named subset selections remain available in the principal; three nondominated task profiles and the flood singleton/group tradeoff are retained. |
| Change mathematics while holding comparable marks fixed | Matrix, partition, and junction controls with identical selectable rasters and registration. |
| Transfer beyond a crossing/contact detector | Rectangle-induced inclusion constraints in separated masks; unchanged analyzer applied to flood and trace operations. |
| Give a completeness scope | Finite interaction theorem, policy bound, finite-state termination bound, exact rectangle counts, and complete union-selection horizon. |
| Identify insufficient contracts and missing evidence | Explicit paired completions for omitted meaning, action law, behavior, and untested calibration; bounded repairs after supplying the missing premise. |
| Compare with exhaustive search and other baselines | Exact equivalence where assumptions agree; interface and certificates supply the transferable benefit. |
| Avoid an invented human optimum | No attention claim; all design rankings are conditioned on explicit costs, tasks, and legal edits. |

Every requested mathematical and operational issue is resolved within the stated effective contracts. Claims that cannot follow from the supplied kind of data are ruled out by explicit indistinguishable-input or undecidability arguments, rather than being treated as inferred properties of readers.
