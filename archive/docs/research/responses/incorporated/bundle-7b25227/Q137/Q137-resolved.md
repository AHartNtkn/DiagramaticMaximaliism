# Q137 resolved: common command models, retained alignments, and the cost of a further comparison

## 1. Result and deliverables

There is an exact construction for every input in the request. Its finite fallback enumerates mixed command-stable partitions. Its structural branch recognizes independently presented affine command models, computes the finest **witnessed descriptions**, reports the **maximal target types separately**, and answers subsequent selections without enumerating their map pairs.

The structural result applies to an unbounded family with commands that do not commute, including a family with a fixed four-command alphabet. In that family the construction discovers several incomparable maximal target types before any selection. Each type has several admissible relative alignments. A first accepted cross-pair fixes the alignment; a further cross-pair is decided by a quotient-coordinate equality. Both the alternatives and the distinction lost by each quotient have explicit command tests.

The resource result is a sharp bound for a stated reader class: deterministic, fixed-width, one-way transfer of a comparison mark between two panels. It applies after arbitrary public preprocessing and caching. It measures the decision about a fresh cross-pair, not the cost of printing maps. An attaining view changes the fields transferred after the first selection. No assumption of superiority over an indexed exact baseline is needed.

The accompanying files are:

| File | Role |
| --- | --- |
| q137.py | One raw-table entry point, with structural recognition and exact fallback. |
| q137_baseline.py | Exact partition discovery, target types, retained selections, cycle enumeration, and independent homomorphism propagation. |
| q137_affine.py | Structural recognition, closure theorem, compact phases, and indexed interactive comparisons. |
| q137_checks.py | Reproducible independent checks, controls, independent renamings, and changed command tables. |
| q137_explorer.html | Self-contained drawings with raw-table editing, target selection, tentative pairing, command following, alternatives, and refusal explanations. |

All state labels in the input are local. A left label and an identical right label are still different tagged states. Command names alone are matched.

The mathematical arguments below are self-contained. Claims about the finite controls are also executable with the supplied checks. The linked project documents provide the surrounding distinction between generating a view, retaining a witness, and transporting along an already supplied map; no supplied map is assumed here.[1–3]

## 2. The exact finite problem

Write the models as
\[
A=(A,(f_\sigma^A)_{\sigma\in\Sigma}),\qquad
B=(B,(f_\sigma^B)_{\sigma\in\Sigma}).
\]
Both state sets are finite and nonempty; the alphabet may be empty. Every command is total.

A **witnessed description** is a triple \((C,p,q)\) in which \(p:A\to C\) and \(q:B\to C\) are surjective and
\[
p f_\sigma^A=f_\sigma^C p,\qquad
q f_\sigma^B=f_\sigma^C q
\quad(\sigma\in\Sigma).
\]
The two maps belong to the data. Two triples are equivalent when a single command isomorphism of their targets carries both maps to the other two maps.

### Theorem 1 — partitions classify witnessed descriptions

On the tagged disjoint union \(X=A\sqcup B\), let \(\mathcal P\) consist of the equivalence relations \(\theta\) such that:

1. \(x\mathrel\theta y\) implies \(f_\sigma(x)\mathrel\theta f_\sigma(y)\), for every command;
2. every equivalence class meets both \(A\) and \(B\).

Then \(\mathcal P\) is in bijection with the witnessed descriptions modulo simultaneous target isomorphism. Moreover,
\[
(C_\theta,p_\theta,q_\theta)
\text{ refines }(C_\phi,p_\phi,q_\phi)
\quad\Longleftrightarrow\quad
\theta\subseteq\phi.
\]

**Proof.** Given \((C,p,q)\), use the map \(r:X\to C\) equal to \(p\) on the left and \(q\) on the right, and put \(x\theta y\) exactly when \(r(x)=r(y)\). Commutation gives stability. The two surjections give the mixed-class condition.

Conversely, use \(C_\theta=X/\theta\), with \(f_\sigma([x])=[f_\sigma(x)]\), and restrict the quotient map to each side. Stability makes each command well-defined, and mixed classes make both restrictions surjective. Starting from a triple, \([x]\mapsto r(x)\) is its simultaneous target isomorphism.

If \(\theta\subseteq\phi\), the map \([x]_\theta\mapsto[x]_\phi\) is a surjective command homomorphism carrying both maps. In the other direction, applying such a map to any equality modulo \(\theta\) gives an equality modulo \(\phi\). ∎

This gives a terminating algorithm without an assumption about algebraic structure:

1. Enumerate all mixed partitions and test command stability.
2. Retain every partition having no strictly finer mixed stable partition. These are the finest witnessed descriptions.
3. Group quotient models by command isomorphism.
4. Compare the groups by existence of a command-preserving surjection. Report their maximal types separately.

The implementation enumerates restricted-growth labels on the left first. Each block already meets the left, so it assigns right rows onto exactly those labels, rejecting violations as soon as both endpoints of an edge have assigned images. This is an exact pruning of the stated partition baseline.

A surjective homomorphism between finite models of equal cardinality is a command isomorphism: bijectivity and the commuting equations also give commutation for its inverse. Consequently, surjection induces a partial order on target isomorphism types.

Every feasible partition has a minimal feasible refinement, because the set is finite. Thus every common target is a quotient of the target of a finest witness. It is sufficient to compare the types of finest witnesses when finding maximal types. It is **not** sufficient to retain only witnesses whose target types are maximal.

### Why the two reports differ

A surjection \(C\to D\) says that one target type can be reduced to another. It does not say that a given pair \(A\to D\leftarrow B\) is obtained from a particular pair \(A\to C\leftarrow B\). The latter statement also requires both triangles to commute with the same \(C\to D\).

The four-state control in §5 has a unique full identification and a finest opposite-phase parity witness. The latter target type is a quotient of the former target type, but that parity witness does not factor through the full identification.

## 3. Selection semantics, drawings, and explanations

Discovery is performed before a cross-pair is selected. After the user chooses an explored target type \(T\), retain
\[
\mathcal P_T(S)=
\{\theta\in\mathcal P:
C_\theta\cong T,\quad
a_i\mathrel\theta b_i\text{ for every }(a_i,b_i)\in S\}.
\tag{1}
\]
Here \(S\) is the list of accepted pairs. The user is choosing constraints on the two maps; the procedure does not posit a hidden true correspondence.

For a proposed pair \((a,b)\):

| Reading | Exact condition |
| --- | --- |
| Possible | Some \(\theta\in\mathcal P_T(S)\) has \(a\theta b\). |
| Forced | Every \(\theta\in\mathcal P_T(S)\) has \(a\theta b\). |
| Refused | No retained \(\theta\) has \(a\theta b\). |
| Accepting the pair | Replace the retained set by the nonempty subset satisfying it. |

A refused selection leaves the previous retained set unchanged. No left map is filtered independently of its right map.

For every word \(w\), an accepted \(a\theta b\) implies \(w(a)\theta w(b)\). The command-following control therefore updates the two trial states without changing their maps. A union of possible edges is only an existential display: two individually possible edges can require different map pairs. Equation (1) decides whether they can be retained together.

### A complete drawing specification

The explorer implements the following view:

- A target selector identifies a command-isomorphism type and whether it is maximal.
- The target's command table gives the meaning of its displayed marks.
- Left and right state lists preserve their local names.
- The current trial shows all possible right partners and which equalities are forced.
- A separate witness selector displays the two quotient maps of one retained partition. Changing this display does not itself accept that witness.
- Counts distinguish all retained witness classes from the subset that is finest.
- Pair, undo, reset, and command-following operations modify or inspect the selected constraints.
- Raw command-table editing and independent renaming go through the same discovery function as the built-in controls.

The displayed block numbers are local coordinates for the chosen drawing. Reordering them gives the same witnessed description. Reordering or renaming the input states transports all partitions, all edges, and every selection; it does not delete an alternative.

### Every nontrivial proposal gives a test

Take a witnessed partition with at least two classes. Choose left states \(a,a'\) in different classes and a right state \(b\) in the class of \(a\). Its displayed maps accept \((a,b)\) and reject \((a',b)\). This tests a distinction in the original states, using the proposal's marks. Each displayed command additionally satisfies the commuting equations in §2.

If the proposal identifies distinct left states \(a,a'\), then no target reading based on their images distinguishes them. Stability also identifies the images of \(w(a)\) and \(w(a')\) for every word \(w\). The original inequality \(a\ne a'\) has been lost. The affine family in §8 exhibits the exact pairs lost in every maximal quotient.

### Separating competing proposals

The cross-equalities of a mixed partition determine all its equalities. For example, if two left states lie in the same class, choose any right state in that class as a bridge. Therefore different witnessed partitions have different sets of cross-pairs. Incomparable witnessed partitions each admit a cross-pair that the other refuses.

A stronger certificate separates target types when a single pair does not suffice. For a witness \(\theta\), select, in each mixed class \(D\), one \(a_D\in A\cap D\) and one \(b_D\in B\cap D\). Require:
\[
(a,b_D)\quad(a\in A\cap D),\qquad
(a_D,b)\quad(b\in B\cap D),
\]
with the duplicate anchor written once. There are \(|A|+|B|-|C_\theta|\) pairs in this list. A witnessed partition \(\phi\) accepts them all exactly when \(\theta\subseteq\phi\). Thus a target type \(T\) accepts this selection exactly when there is a surjection \(C_\theta\to T\). Incomparable maximal target types each have such a separating selection.

### Refusal certificate

For a failed trial, delete earlier constraints one at a time whenever the remaining constraints and the trial still admit no witness of the explored type. The resulting finite set is inclusion-minimal inconsistent. This is not a claim of minimum cardinality.

The certificate can be checked by listing the witnesses of that type and marking at least one violated pair for each. If the trial fails even with no prior selections, the explanation says that the target type itself forbids it. The structural branch gives shorter command or quotient-label certificates in §7.

For a fixed labeled target \(T\), a partition of type \(T\) denotes all pairs obtained by postcomposing its quotient maps with every isomorphism \(C_\theta\to T\). This preserves every literal pair into \(T\), despite displaying one simultaneous-isomorphism class only once.

## 4. Independent exact baselines

### 4.1 Starting-state propagation

For a proposed finite target \(C\), choose starting states whose forward command orbits jointly cover the source. Guess their images in \(C\). Whenever an image of \(x\) is assigned, assign the image of each \(f_\sigma(x)\) to \(f_\sigma^C\) of that image. Reject a conflicting assignment; at the end reject a nonsurjective assignment.

Every homomorphism appears, because its actual starting-state images are among the guesses. Every retained guess is a surjective homomorphism, because every command edge is checked by propagation. Repeating independently for \(A\) and \(B\), then pairing the resulting maps and quotienting by one simultaneous target relabeling, gives exactly the partitions of that type.

One starting state per strongly connected class with no incoming edge from another class suffices, and no smaller number suffices. A generating set must meet each of those classes, and every vertex is reachable from one of them. The implementation finds a minimum starting-state set from a depth-first finishing order and forward reachability. A transitive action therefore requires one starting state per side.

For \(g_A,g_B\) starting states and \(c=|C|\), the baseline has \(c^{g_A}\) and \(c^{g_B}\) image guesses before pruning. It is permitted to cache valid maps, pair constraints, and partner indices. An unindexed rescan of all maps is not imposed as a handicap.

### 4.2 The single-permutation baseline

If the only command is a permutation, every quotient command is a permutation: every target state has a predecessor, and the target is finite.

A source cycle of length \(\ell\) maps onto one target cycle of length \(d\) if and only if \(d\mid\ell\). For any such assignment there are exactly \(d\) phase choices, obtained by choosing the image of one starting state. Surjectivity requires every target cycle to be hit on each side.

Enumerate target cycle-length multisets, assignments of each source cycle onto a dividing-length target cycle, and every phase. Identify simultaneous rotations and permutations of equal-length target cycles only after the two maps have been recorded. This independently reconstructs all permutation witnesses.

The number of target cycles is at most the smaller of the two source cycle counts. Every target cycle length divides some cycle length on each side. These facts give a finite target-signature enumeration, including repeated target lengths.

### 4.3 What is charged

The exact solver pays for discovery, isomorphism and surjection checks, storage of alternatives, indices, selection state, and output. If it stores \(K\) full partitions, that alone takes \(K(|A|+|B|)\) block labels. A bipartite display can have \(|A||B|\) edges. These are actual costs, not assumed constant-size marks.

The structural solver pays for raw-table inspection, recognition, coordinate construction, closure computations, displayed labels, partner indices, selection retention, and the requested answer. Section 9 states the comparison bound separately from these initial costs.

## 5. All required controls

The code measures witness classes modulo one simultaneous target isomorphism.

| Input | All witness classes | Finest witness classes | Maximal target types |
| --- | ---: | ---: | --- |
| One 6-cycle and one 4-cycle | 3 | 2 | One 2-cycle |
| Left cycles \((2,3)\), right cycles \((1,6)\) | 8 | 5 | \((1,2)\), \((1,3)\) |
| Left cycles \((2,3)\), right cycles \((1,2,4)\) | 15 | 11 | \((1,2)\) |
| Identical four-state joint tables in the request | 4 | 2 | The four-state joint model |
| Changed second command on the right | 1 | 1 | One state |
| Affine family of §8 at \(p=2,k=1\) | 7 | 4 | Two distinct four-state types |

These counts are asserted in q137_checks.py, not inferred from a drawing.

### 5.1 Two cycles

For cycle lengths \(m,n\), every common target is a single cycle of length dividing both. Put \(d=\gcd(m,n)\). The finest target is the \(d\)-cycle, with all \(d\) relative phases retained.

Choose local starting states and write left and right states as \(a_i,b_j\). A normalized phase \(\delta\in\mathbb Z/d\mathbb Z\) means
\[
p(a_i)=i,\qquad q(b_j)=j+\delta.
\]
Before selection, every single cross-pair is possible, by choosing \(\delta=i-j\). After retaining \((a_0,b_0)\), the possible pairs are exactly
\[
i\equiv j\pmod d.
\]
There are \(n/d\) right partners for every left state. These equalities are forced across the retained maps even when several original right states have the same image.

For \(m=6,n=4\), the retained start pairing rejects \((a_1,b_2)\). The quotient identifies \(a_0,a_2,a_4\) and separately \(a_1,a_3,a_5\); it identifies \(b_0,b_2\) and separately \(b_1,b_3\). The phase alternatives are uncertainty about alignment. The parity prediction after selection is exact.

### 5.2 Competing periods and the split

For \((2,3)\) against \((1,6)\), the right fixed point requires a fixed target state. There can be at most two target cycles, because the left has two cycles. A nonfixed second target cycle can have period two or three, giving maximal types \((1,2)\) and \((1,3)\).

In the period-two view, the left 3-cycle collapses to the fixed point. The 2-cycle is retained and the right 6-cycle maps to it with two relative phases. In the period-three view, the left 2-cycle collapses, and the retained period-three cycle has three relative phases.

The command test \(s^2(x)=x\) holds on every state of type \((1,2)\), while a state on the 3-cycle of \((1,3)\) fails it. The test \(s^3(x)=x\) reverses the distinction. A tentative pair with the right fixed point also separates the capabilities: pairing it to a left 2-cycle state is possible in the period-three type and impossible in the period-two type.

A target retaining both a 2-cycle and a 3-cycle would need those two target cycles as well as a fixed point for the right fixed point. The two left source cycles cannot surject onto three target cycles. Even without that count, neither source cycle could supply the required fixed point while still covering its retained nonfixed cycle.

The complete type counts are:

| Target cycle lengths | Witness classes before split | Witness classes after split |
| --- | ---: | ---: |
| \((1)\) | 1 | 1 |
| \((1,1)\) | 2 | 6 |
| \((1,2)\) | 2 | 8 |
| \((1,3)\) | 3 | 0 |

After the right 6-cycle is split into 2- and 4-cycles, neither right nonfixed cycle can cover a 3-cycle. The period-three type disappears. A period-two target can be covered by the right 2-cycle, the right 4-cycle, or both. The respective relative-phase counts are \(2,2,4\), totaling eight.

There are also **three finest witnesses of type \((1,1)\)**. Map the left 2-cycle to a fixed mark \(X\) and its 3-cycle to a fixed mark \(Y\). Map the right fixed point to \(X\). Assign the right 2- and 4-cycles to \(X\) or \(Y\), requiring at least one to hit \(Y\). There are three assignments. None lifts to a period-two witness: the left 2-cycle would have to map to a nonfixed target cycle, while the right fixed point paired with it must remain fixed. The other three two-fixed-point witnesses do lift. Thus eight plus three gives eleven finest witnesses.

For a split of a labeled right cycle \(r_0,\ldots,r_5\) into the contiguous even-length cycles \((r_0,r_1)\) and \((r_2,r_3,r_4,r_5)\), both old parity witnesses remain stable. Both old two-fixed-point witnesses and the singleton witness also remain. Exactly the three period-three witnesses fail. This states which old map pairs survive, as well as which target types survive.

### 5.3 The interacting four-state commands

Let
\[
s(i)=i+1\pmod4,\qquad
t(i)=(0,1,0,1)_i.
\]
Any isomorphism commuting with \(s\) is a rotation \(i\mapsto i+c\). Testing \(t(i+c)=t(i)+c\pmod4\) leaves only \(c=0\). Thus the identical joint models have a unique full identification.

The only congruences of a single 4-cycle are equality, parity, and the total relation. On parity, \(s\) swaps the two states and \(t\) is the identity. There are two relative parity alignments. Only the aligned one is obtained from the unique full identification. The opposite alignment is therefore another finest witnessed description, although its two-state target type is nonmaximal.

Now change only the right second command to
\[
t'(i)=(0,0,2,2)_i.
\]
The two second-command tables alone are isomorphic: the bijection
\[
0\mapsto0,\quad1\mapsto2,\quad2\mapsto1,\quad3\mapsto3
\]
intertwines \(t\) and \(t'\). It does not intertwine the joint tables.

The full joint models cannot be isomorphic. In particular their parity quotients have respectively an identity second command and a constant second command; those quotient commands are not isomorphic. Since equality, parity, and total collapse exhaust the possible kernels imposed by \(s\), only the singleton common description survives.

An additional reviewer mutation in the executable checks changes the right second command to the identity. The same raw-table entry point returns one singleton witness and two parity witnesses, with no full witness. No case label is consulted by discovery.

## 6. Recognizing the structural class from raw tables

The class is stated algebraically, but the caller supplies only the two tables.

For some prime \(p\) and integer \(r\ge1\), suppose a subset of the named commands acts on each side as the basis translations of
\[
V=\mathbb F_p^r.
\]
These translations act freely and transitively. All remaining commands must be affine in the resulting separate coordinates:
\[
f_j^A(x)=L_j^Ax+c_j^A,\qquad
f_j^B(y)=L_j^By+c_j^B.
\tag{2}
\]
The two linear maps in a command may differ. They need not be invertible, and the extra commands need not commute with one another or with the translations.

### Recognition algorithm

1. Check equal source cardinality \(N=p^r\) for a prime \(p\).
2. Enumerate subsets of \(r\) named command symbols.
3. Choose an independent working origin in each source. Traverse the candidate generator edges, assigning coordinate \(x+e_i\) along generator \(i\).
4. Reject if an already assigned coordinate disagrees, two rows receive the same coordinate, or the traversal does not assign all \(N\) rows.
5. For each other command, infer \(c=f(0)\) and the columns \(f(e_i)-c\). Check equation (2) on every row on each side.

A successful traversal verifies the whole regular translation action; it is not merely a check of generator orders. A successful affine fit verifies all table entries. If every candidate fails, use the exact finite fallback.

An origin is a coordinate choice, not a cross-model identification. Choosing both first stored rows as origins does not require their quotient images to agree. Every admissible phase remains in the answer. The resulting descriptions are transported under independent row renamings.

This recognizer is sufficient for the stated class; it need not recognize translation actions generated only by long unnamed words. The exact fallback still applies to those inputs.

## 7. The structural theorem and the next selection

Let \(H\le V\). For \(\delta\in V\), define
\[
E_j(\delta)=(L_j^A-I)\delta+c_j^A-c_j^B.
\]

### Theorem 2 — all common descriptions of recognized affine inputs

Every witnessed description is uniquely described by a subspace \(H\) and a coset \(\delta+H\), subject to
\[
\begin{aligned}
L_j^AH&\subseteq H,\\
\operatorname{im}(L_j^A-L_j^B)&\subseteq H,\\
E_j(\delta)&\in H
\end{aligned}
\qquad\text{for every }j.
\tag{3}
\]
Its normalized two maps are
\[
p_H(x)=x+H,\qquad q_{H,\delta}(y)=y+\delta+H,
\tag{4}
\]
and its target commands are induced by the left affine commands. The first two lines of (3) also imply \(L_j^BH\subseteq H\).

The exact refinement criterion is
\[
(K,\epsilon+K)\preceq(H,\delta+H)
\iff K\subseteq H\text{ and }\epsilon-\delta\in H.
\tag{5}
\]
The target types for feasible \(H\)'s are distinct exactly when their subspaces differ. There is a surjection from the type of \(K\) to the type of \(H\) exactly when \(K\subseteq H\).

**Proof.** The named translations induce a transitive action of the elementary abelian group \(V\) on every quotient. Its stabilizer is a subgroup \(H\), hence an \(\mathbb F_p\)-subspace. Because \(V\) is abelian, all stabilizers are \(H\). After identifying the image of the left origin with \(0+H\), equivariance forces the left map to be \(x\mapsto x+H\), and forces the right map to be \(y\mapsto y+\delta+H\).

The left command descends precisely when \(L_j^AH\subseteq H\). The equation for the right map reads
\[
L_j^By+c_j^B+\delta
\equiv L_j^A(y+\delta)+c_j^A\pmod H
\quad\text{for all }y.
\]
Putting \(y=0\) gives \(E_j(\delta)\in H\). Subtracting that equation gives \(\operatorname{im}(L_j^A-L_j^B)\subseteq H\). These conditions are also sufficient. Their independence of the representative of \(\delta+H\) follows from invariance of \(H\).

A translation-equivariant map \(V/K\to V/H\) must be \(x+K\mapsto x+t+H\), and requires \(K\subseteq H\). If this inclusion holds, \(t=0\) commutes with every induced affine command, so the type comparison is exact. An isomorphism therefore requires equality of the subspaces. A simultaneous refinement of the normalized witnesses must carry \(p_K(0)\) to \(p_H(0)\), forcing \(t=0\); its right triangle is then exactly \(\epsilon-\delta\in H\). ∎

### Computing all finest witnesses without enumerating subspaces

Let \(M\) be the smallest subspace invariant under every \(L_j^A\) and containing every \(\operatorname{im}(L_j^A-L_j^B)\). For each \(\delta\in V\), set
\[
H_\delta=
\operatorname{span}_{L_1^A,\ldots,L_s^A}
\bigl(M\cup\{E_j(\delta):1\le j\le s\}\bigr).
\tag{6}
\]
The notation denotes repeated linear span and application of the listed matrices, stopping when dimension no longer grows. At most \(r\) strict dimension increases are possible.

Each \((H_\delta,\delta+H_\delta)\) is feasible. Given any feasible \((H,\delta+H)\), choose a representative \(\delta\in V\). Equation (3) implies \(H_\delta\subseteq H\), so (6) refines it. Consequently:

- form the at most \(p^r=N\) candidates from (6);
- identify duplicate subspace/coset pairs;
- remove those strictly refined by another candidate, using (5);
- separately take the inclusion-minimal feasible subspaces among these candidates to get the maximal target types.

This computes every finest witness. It does not discard a phase merely because its target type is below another type.

### The admissible alignments of one explored target

For a feasible \(H\), define
\[
W_H=\{v\in V:(L_j^A-I)v\in H\text{ for every }j\}.
\tag{7}
\]
It is a subspace with \(H\subseteq W_H\). Solve the affine linear equations \(E_j(\delta)\in H\) for one solution \(\delta_0\). All admissible normalized phases are exactly
\[
D_H=\delta_0+W_H/H.
\tag{8}
\]
Thus a basis and one offset retain all the phases. There are
\[
m_H=p^{\dim W_H-\dim H}
\]
normalized map-pair classes.

For the fixed labeled target \(C_H=A/H\), every command automorphism is translation by a member of \(W_H/H\). Therefore the literal map pairs are precisely
\[
p(x)=x+t+H,\qquad
q(y)=y+t+\delta+H,
\quad t\in W_H/H,\quad\delta+H\in D_H.
\tag{9}
\]
There are \(m_H^2\) such literal pairs initially. The compact data in (8) and (9) preserve all of them.

### Corollary 2.1 — exact criterion for a fresh pair

Before any anchor, \((a,b)\) is possible exactly when
\[
a-b-\delta_0\in W_H.
\tag{10}
\]
An accepted pair \((a_0,b_0)\) pins
\[
\delta_* = a_0-b_0+H.
\]
Afterward, a further pair \((a,b)\) is possible exactly when
\[
(a-b)-(a_0-b_0)\in H.
\tag{11}
\]
Every possible pair in (11) is then forced across the retained map pairs. Target automorphisms in (9) still remain, but they preserve these cross-equalities.

If \(m_H=1\), the initial maps already agree on every cross-equality, so no anchor is needed. If \(m_H>1\), no initially possible cross-pair is forced: it determines exactly one of the \(m_H\) phases. **One accepted cross-pair is sufficient, and zero is insufficient, to make all retained witnesses agree on the cross-equality relation.** The possible and forced predicates themselves are already exactly computable before selection. For an initially possible trial \((a,b)\), an anchor makes it forced precisely when \(a_0-b_0\equiv a-b\pmod H\); any other admissible phase makes it impossible. Further compatible pairs give no additional alignment information. Incompatible pairs are refused.

The theorem concerns cross-equality, not identification of target labels. Even after the phase is fixed, (9) retains all simultaneous target translations.

### Short refusal explanations

Before an anchor, put \(d=a-b\). If the trial fails, some extra command has \(E_j(d)\notin H\). Let \(w\) be the named translation word with displacement \(f_j^A(a)-a\). If \(a\) and \(b\) had the same target image, then command preservation would require
\[
q(w(b))=p(f_j^A(a))=q(f_j^B(b)).
\]
But
\[
f_j^B(b)-w(b)\equiv-E_j(d)\not\equiv0\pmod H.
\]
The quotient marks exhibit the two different right images. This is a concrete command experiment contradicting the proposed pair.

After an anchor, translate \(a_0\) to \(a\). The same word forces the right target image of \(b_0+(a-a_0)\). Equation (11) fails exactly when the proposed \(b\) has a different quotient mark.

### Independent origins and renaming

Move the left and right working origins by \(u,v\), respectively. The new coordinates satisfy \(x'=x-u\), \(y'=y-v\), and
\[
c_j^{A\prime}=c_j^A+(L_j^A-I)u,\quad
c_j^{B\prime}=c_j^B+(L_j^B-I)v,\quad
\delta'=\delta+v-u.
\]
Then
\[
E'_j(\delta')=E_j(\delta)+(L_j^A-L_j^B)v.
\]
The added term belongs to \(M\). Hence \(H'_{\delta'}=H_\delta\), and the resulting partitions are exactly transported copies of the original partitions. Coordinate changes cannot supply an unsupported cross-pair.

## 8. A growing family with interacting commands and competing maximal types

Fix a prime \(p\) and \(k\ge1\). On each side take
\[
V=\mathbb F_p^k\times\mathbb F_p^k\times\mathbb F_p,
\quad x=(u,v,z).
\]
Name all \(2k+1\) basis translations, and one further command:
\[
f_A(u,v,z)=(u+v,v,z),\qquad
f_B(u,v,z)=(u+v,v,z-1).
\tag{12}
\]
The raw tables have \(p^{2k+1}\) rows each. With \(k=1\), there are four commands for every prime \(p\), so the admitted family grows even with a fixed alphabet.

For a candidate phase \(\delta=(s,t,c)\),
\[
E(\delta)=(t,0,1).
\]
The common linear part fixes this vector. Thus
\[
H_t=\langle(t,0,1)\rangle
\]
is the candidate kernel in (6). The \(p^k\) distinct lines \(H_t\) are pairwise incomparable and all feasible. They are exactly the maximal target types.

Use quotient coordinates
\[
\pi_t(u,v,z)=(u-zt,v)=(w,v).
\tag{13}
\]
The target has \(p^{2k}\) states. Its commands are:

| Source command | Target action |
| --- | --- |
| Translate \(u_i\) by \(1\) | \((w,v)\mapsto(w+e_i,v)\) |
| Translate \(v_i\) by \(1\) | \((w,v)\mapsto(w,v+e_i)\) |
| Translate \(z\) by \(1\) | \((w,v)\mapsto(w-t,v)\) |
| \(f\) | \((w,v)\mapsto(w+v,v)\) |

The normalized finest witnesses for this type are
\[
p_t=\pi_t,\qquad
q_{t,\alpha}=\pi_t+(\alpha,t),
\quad \alpha\in\mathbb F_p^k.
\tag{14}
\]
There are \(p^k\) phases per type and \(p^{2k}\) finest witnessed descriptions in total.

### These commands interact after quotienting

Apply a \(v_i\)-translation and then \(f\). Reversing their order changes the result by a nonzero \(u_i\)-translation. That translation remains nonzero in every \(V/H_t\): a nonzero \(u\)-basis vector cannot belong to a line whose generator has nonzero \(z\)-coordinate. Thus the quotient still exposes a failure of commutation.

### Tests separating target types

For \(t\in\mathbb F_p^k\), let \(w_t\) be the named word that translates by \((t,0,1)\). It acts as the identity on target type \(H_t\). On type \(H_{t'}\), it translates \(w\) by \(t-t'\), so it fixes no state if \(t\ne t'\).

A single tentative pair can also separate these particular types: before any anchor, type \(H_t\) permits \((a,b)\) exactly when
\[
v_a-v_b=t.
\tag{15}
\]
Thus the view offers a command experiment and a selection criterion before the user chooses a preferred behavior.

No common target can simultaneously refine two different maximal types. Its kernel would have to lie in \(H_t\cap H_{t'}=0\), but every feasible kernel must contain an error vector with last coordinate \(1\).

### What each actual collapse loses

The quotient identifies precisely
\[
(u,v,z)\sim(u+\lambda t,v,z+\lambda),
\quad\lambda\in\mathbb F_p.
\tag{16}
\]
For \(t=0\), this loses the \(z\) value. For \(t\ne0\), it loses the distinction between changing \(z\) and the corresponding change in \(u\). Equation (13) displays exactly what remains.

For \(p=2,k=1\), type \(t=0\) identifies \(x\) with \(x+(0,0,1)\); type \(t=1\) identifies \(x\) with \(x+(1,0,1)\). In the first, the named \(z\)-translation is invisible. In the second it is the nontrivial \(u\)-translation.

### Fresh selections

For every type,
\[
W_{H_t}=\{(s,0,c):s\in\mathbb F_p^k,\ c\in\mathbb F_p\}.
\]
There are \(p^k\) admissible phases. Before anchoring, use (15). After retaining \((a_0,b_0)\), use
\[
\pi_t(a)-\pi_t(b)=\pi_t(a_0)-\pi_t(b_0).
\tag{17}
\]
Every left state has \(p^{k+1}\) possible original right partners before selection and exactly \(p\) afterward. The latter multiplicity is the deliberate collapse (16), not remaining phase uncertainty.

## 9. A sharp paid bound for the further comparison

### Reader class

Fix the raw input, target type, generated drawings, all preprocessing and caches, and the previously accepted selection. These are public. A fresh left state is privately selected in the left panel and a fresh right state in the right panel. The left reader sends **one deterministic fixed-width binary mark**. The right reader must decide exactly whether this pair is possible for the retained maps.

The algorithm and layout are unrestricted. Either reader may use the raw tables and any publicly constructed index or cache. Local computation is allowed; its time, storage, and display costs are reported separately. A selected left row name, pointer position, color, or coordinate sent to the right is part of the charged mark. It cannot be an uncharged second channel. The output verdict is displayed separately.

This is a precise class of readers for carrying a selected mark between panels. It is not a claim about an unrestricted reader who can inspect both selected states directly, or about human response time.

### Theorem 3 — exact one-way comparison cost

Let \(R\subseteq A\times B\) be the possible-pair relation at the current selection. For \(a\in A\), write
\[
N_R(a)=\{b:(a,b)\in R\},
\quad
h=|\{N_R(a):a\in A\}|.
\]
The minimum worst-case mark length is exactly
\[
\boxed{\lceil\log_2h\rceil\text{ bits}.}
\tag{18}
\]

**Lower bound.** If two left states with different partner sets send the same mark, choose a right state in the symmetric difference of those sets. The right reader has the same private state, public data, and message in the two cases, but the correct answers differ. Hence all \(h\) distinct partner sets need distinct messages. A fixed-width \(b\)-bit mark has at most \(2^b\) values.

**Attainment.** Index the distinct partner sets, send the index of \(N_R(a)\), and test whether the right state belongs to that indexed set. This uses exactly the length in (18). ∎

The proof allows a competitor to precompute and store the entire relation \(R\). Such a cache cannot reveal the newly selected left row without a message distinguishing its partner set. Consequently the bound survives equal indexing, caching, and source access. The indexed exact baseline can attain it too; the result is an optimality theorem for this decision, rather than a claimed universal running-time separation.

### Applying the theorem to the structural view

Before an anchor, (10) gives the partner set
\[
N(a)=a-\delta_0+W_H.
\]
Different cosets of \(W_H\) give disjoint partner sets. After an anchor,
\[
N(a)=a-\delta_*+H.
\]
Therefore the sharp lengths are
\[
\begin{aligned}
B_{\rm initial}&=\left\lceil\log_2 |V/W_H|\right\rceil,\\
B_{\rm anchored}&=\left\lceil\log_2 |V/H|\right\rceil.
\end{aligned}
\tag{19}
\]
The first message is a coordinate of \(a\) modulo \(W_H\); the right panel compares it with \(b+\delta_0\) modulo \(W_H\). Once anchored, send a coordinate of \(a-a_0\) modulo \(H\), and compare with \(b-b_0\) modulo \(H\).

Coordinates can be encoded as one integer in a fixed interval, giving the exact ceilings in (19). For \(p=2\), each coordinate is already a single bit.

### An attaining view and a changed design choice

For the family in §8 with \(p=2\), draw each row with two coordinate fields:

- \(v\), a \(k\)-bit field;
- \(w=u-zt\), a \(k\)-bit field.

Before anchoring, transfer only \(v_a\); the right reader tests \(v_a=v_b+t\), using the origins of (12). With independently reconstructed origins, replace \(t\) in that test by the \(v\)-coordinate of the computed \(\delta_0\). After anchoring, transfer both coordinate differences \(v_a-v_{a_0}\) and \(w_a-w_{a_0}\). The right reader compares them with the corresponding differences from its retained anchor.

The exact bounds are:

| Comparison state | Distinct partner sets | Minimum transferred bits |
| --- | ---: | ---: |
| Before the first accepted pair | \(2^k\) | \(k\) |
| After the first accepted pair | \(2^{2k}\) | \(2k\) |

A view that always transfers the full quotient label spends \(k\) extra bits on each initial comparison. A view that permanently transfers only the first field cannot decide every comparison after anchoring, even with arbitrary public caches. A two-field drawing with a stage-dependent transmitted mark attains both bounds using one set of row labels. Thus the bound changes the design choice on the same fresh-pair decision, in the same growing family, as selection state changes.

For the fixed-four-command family \(k=1\), the corresponding exact lengths are \(\lceil\log_2p\rceil\) and \(\lceil\log_2p^2\rceil\).

![The same original trial is possible with a one-bit mark before an anchor, then refused with a two-bit mark after an anchor selects phase zero.](Q137-comparison-marks.png)

This drawing uses the actual solver outputs for type \(H_0=\langle(0,0,1)\rangle\) at \(p=2,k=1\). The left trial state is \(a_5=(1,0,1)\), the right trial is \(b_0=(0,0,0)\), and the anchor is \((a_0,b_0)\) with \(a_0=(0,0,0)\). Both panels use independent source coordinates. The numerical agreement of the anchor coordinates is accepted as a selection, never assumed from their spelling.

The explorer also implements the general attaining construction of Theorem 3 as a two-panel board. It groups left rows with identical possible-partner sets, displays their optimal fixed-width codes, and transfers only the code. The right-side test uses the received code, its selected right row, and the public codebook. It handles overlapping partner sets as well as affine cosets.

### Preprocessing, retention, inspection, and output are separate costs

Let \(N=p^r\), let \(s\) be the number of extra affine commands, and let \(h_0=\dim H\), \(w_0=\dim W_H\).

| Stage or resource | Explicit charge |
| --- | --- |
| Raw input | Read \(2|\Sigma|N\) table entries; each entry is a local row index. |
| Recognition | Try candidate translation-symbol subsets; verify all traversed edges and all affine rows. A direct bound is \(O(\binom{|\Sigma|}{r}|\Sigma|Nr^2)\) field operations, plus integer work to detect the prime power. |
| Finest-witness discovery | At most \(N\) closure candidates. Direct Gaussian elimination and dimension-increasing closure give \(O(N(s+1)r^4+N^2r^3)\) field operations. |
| Stored structural alternatives | At most \(N\) subspace/coset descriptors, each \(O(r^2)\) field symbols, before optional further compression. |
| Expanded type output | The command matrices can be referenced once in the compact construction. The supplied CLI instead emits explicit quotient actions per displayed type, costing \(O(T(s+1)r^2)\) field symbols for \(T\) types. |
| Prepare one explored target | Solve its affine phase system, construct quotient labels modulo \(H\) and \(W_H\), and index right rows by those labels. A direct construction uses \(O((s+1)r^3+Nr^2)\) field operations and \(O(Nr+r^2(s+1))\) field symbols beyond the input. |
| Display row labels | Printing both labels for all \(2N\) rows costs \(O(Nr\log p)\) bits; showing a selected subset is charged by what is actually printed. |
| Retain an anchor | Retain one local row reference per side, \(2\lceil\log_2N\rceil\) bits. Alternatively store the selected phase modulo \(H\), with \(O(r\log p)\) bits. A full audit history costs additional space. |
| Inspect a fresh comparison | Read the source marks used by the chosen message and the destination marks used for comparison. In a bit-serial realization, each inspected or copied bit is charged; the \(B\) transferred bits in (19) require \(B\) message writes and \(B\) destination reads. |
| Local processing | With precomputed quotient labels, verdict-only vector subtraction and equality use \(O(r)\) field operations per further comparison; vector equality is not declared a one-bit operation. The supplied Python mark packer additionally scans up to \(O(r^2)\) coordinates to find nonpivot positions and constructs an \(O(r\log p)\)-bit integer. An intrinsic refusal certificate additionally uses \(O(sr^2)\) field operations. Those costs are separate from the sharp message length. |
| Verdict | Display one answer bit; if the left panel also needs it, send one acknowledgment bit back. |
| List all partners | Before anchoring, output \(p^{w_0}\) original row identifiers; afterward, output \(p^{h_0}\). Each identifier costs at least its chosen finite encoding length. |

The indexing arrays, caches, row references, and displays are charged to either competitor identically. Dense answer tables are allowed, but their construction and storage are charged. Expanding all literal maps or all drawing edges is optional and charged when requested.

For the exact browser board, let \(\ell=|A|\), \(n=|B|\), and let \(K\) be the number of retained partition witnesses. Its direct codebook compilation uses at most \(\ell nK\) target-label equality checks. With \(h\) distinct neighborhoods, its codebook and reverse acceptance lists store \(O(\ell+hn)\) row/code references, in addition to the explicit witnesses, printed labels, and transferred strings. A retained-family change recompiles this codebook; a trial-row change reuses it. The present destination test scans its accepted-code list. The affine projection construction avoids this generic relation table. These different setup and local costs do not alter the sharp transferred-bit count.

For the family of §8 at \(p=2\), a pre-anchor partner list has \(2^{k+1}\) original row identifiers and a post-anchor list has two. Those are different tasks from transmitting the optimal \(k\)- or \(2k\)-bit answer-test mark. No map-printing lower bound is used to infer (19).

## 10. Executable use and verification

Run with Python 3.10 or later and its standard library:

    python3 q137_checks.py
    python3 q137.py examples/six-four.json
    python3 q137.py --cross-check examples/affine-two-types.json
    python3 q137.py --method exact examples/changed-joint.json
    node q137_explorer_checks.js

The optional static-figure command is python3 q137_draw.py; it requires matplotlib. The solvers and Python checks have no dependency outside the Python standard library. The interactive drawing has no network or package dependency.

The raw schema is:

    {
      "left": {
        "states": ["L0", "L1"],
        "commands": {"s": [1, 0]}
      },
      "right": {
        "states": ["R0", "R1"],
        "commands": {"s": [1, 0]}
      }
    }

An output index belongs to its own side's states list. The same strings on opposite sides do not identify states. Input discovery does not receive a correspondence, a target, coordinates, or a preferred reading.

After discovery, add target_type, an ID from that output, and optional pairs and queries, each a list of [left_label, right_label]. Pairs are attempted in order; a refusal does not erase prior accepted constraints. Queries inspect the resulting selection. In the unified entry point, list_partners requests partner lists explicitly. A target_kernel can select another feasible affine quotient after the structural chart has been generated.

The baseline's output numbers target states separately for each witnessed partition; its accompanying target table makes those numbers unambiguous. The type's representative target and a witness's numbered target are related by isomorphism, not by assumed equality of their row numbers.

Open q137_explorer.html for fresh selections. It uses exact enumeration and is intended for moderate finite inputs; the structural CLI provides the compact method for larger recognized inputs. Its built-in cases are raw table inputs to the same function as edited JSON. Selecting another displayed witness changes the displayed maps but does not narrow the retained witness set. A table edit starts discovery again; an old target ID is not silently reused.

### Independent checks supplied

The reproducible checks cover:

1. The gcd prediction, all initial cross-pairs, and the specified incompatible successor pair.
2. Both competing-period types, the split, all type counts, and the three nonmaximal but finest two-fixed-point witnesses.
3. The unique full identification, both parity phases, and collapse to one state after the requested change.
4. Direct tagged-union Bell-partition enumeration against the pruned partition solver on 80 deterministic random small inputs.
5. Starting-state propagation against direct enumeration of every surjective function on those small inputs.
6. Minimum forward-generator cardinality checked against all smaller starting-state subsets.
7. Independent cycle-signature discovery and every cycle phase, against both other baselines.
8. Independent row permutations and state renamings, plus a reviewer-style command replacement through the raw JSON entry point.
9. Structural all-partition and finest-witness results against the general solver on independently renamed affine tables with differing linear parts.
10. Every candidate cross-pair before and after every possible first anchor for each maximal type of the small interacting affine family.
11. The unified entry point's automatic structural branch, automatic exact fallback, and reviewer replacement, each invoked as a subprocess.
12. The explorer's executable JavaScript checks: all six fixtures, exact witness transport under six independent renamings, an inclusion-minimal three-pair refusal, and every left-right mark comparison in every fixture type before and after a compatible anchor.

The tests check mathematical outputs and independent enumerations. They do not merely compare two implementations of the displayed formulas. Finite checks complement the proofs; they are not offered as proofs for unbounded sizes.

The static drawing was rendered and visually inspected. The browser logic and handlers were checked, but this environment did not supply a runnable browser for a full rendered-page inspection. The HTML is supplied with that verification limitation stated explicitly.

## 11. Completion against the request

| Requirement | Resolution |
| --- | --- |
| Raw, independently named command tables only | §2 input and §6 verified recognition; exact fallback otherwise. |
| Finest common descriptions with both maps | Theorem 1 and equations (4)–(6). |
| Maximal target types reported separately | §2 and Theorem 2; controls explicitly distinguish the notions. |
| Every map pair of an explored type retained | Equation (1), or compact equations (8)–(9). |
| Further selections use the same two maps | Exact joint filtering; structural criterion (11). |
| Possible partners, forced consequences, refusals | §3 and Corollary 2.1, with finite or command-level certificates. |
| Useful nontrivial proposals before task selection | General distinction and separation certificates; cycle tests; §8's command words. |
| Actual information lost by a collapse | Parity identifications in §5 and exact fibres (16). |
| Alternative drawings under renaming remain eligible | Tagged partitions and the explicit origin-change calculation. |
| All required controls and reviewer changes | §5, the raw editor, and executable checks. |
| Two independent exact baselines | §4, with independent cycle discovery as well. |
| Growing family with interacting commands | §§6–8; fixed alphabet when \(k=1\). |
| Structural fresh-selection criterion | Equations (10)–(11), including exactly when an anchor is needed. |
| Paid advantage or sharp stated-reader bound | Theorem 3 and its attained change from \(k\) to \(2k\) bits. |
| Equal indexing, caching, and source access | Explicitly admitted in Theorem 3; charged in §9. |
| Building, storage, display, selection, inspection, and output | Separate cost ledger in §9. |
| Drawings accepting fresh selections | Complete self-contained explorer, with table editing. |

The finite fallback is exponential in general; this is permitted by the request. The sharp resource theorem is conditional on its explicitly stated reader class. Neither qualification leaves a conjecture needed by the construction or its correctness proof.

## References

1. [Generating related kinds inside one model](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/docs/domain-problems/instance-views.md).
2. [Correspondences and symmetry in one finite model](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/archive/docs/research/addressed/finite-model-choices.md).
3. [Transport when the model map is given](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/tools/engines/lattice_languages/README.md).

The numbered theorems in this resolution are proved here. No claim of historical priority is made.
