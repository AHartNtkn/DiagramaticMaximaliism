# Q138 resolved: deriving replacement instructions from a complete finite table

## Result

There is a complete finite-table construction for the following declared class: binary trees of **ordered folds with arbitrary output profiles** and **cyclic row transports with arbitrary profiles**, using at most a specified number of reachable states at each vertex. The construction receives no tree, intermediate alphabet, operation name, donor, recipient, or desired result. It derives the tree, the state maps, the port coordinates, the local instructions, the exact permanent equivalence classes, and realization witnesses.

The class includes every requested mixture of ordered minimum and modular addition, on every binary tree and at every height; a difference-membership test with an arbitrary cycle subset; and every operation

\[
T_h(x,y)=x+h(y-x)\pmod m
\]

for an arbitrary function \(h:\mathbb Z_m\to\mathbb Z_m\), including noninjective functions. The retained instruction for these controls has

\[
O(nm\log(nm))+L_{\rm names}
\]

bits, where \(n=|I|\) and \(L_{\rm names}\) counts the literal spellings of the opaque names. Indexed opaque names give the requested \(O(nm\log(nm))\) bound. No height factor is hidden in it.

This resolves the **attainable structural criterion** alternative in the question. It makes no speed-separation claim against the permitted baseline: a symbolic baseline can use the same recovered instructions and obtain the same bounds. The criterion is tested under an input-law change that provably increases a necessary interface from two states to six. An exact table-based fallback handles every other finite input.

The executable files are `engine.py`, `checker.py`, `run_tests.py`, `review_checks.py`, `engine_edge_tests.py`, and `audit_checks.py`. `checker.py` imports neither the producer nor the fixture generators. `gallery.html` is a standalone reader using the retained designs, without their expanded source tables. The `figures` and `transcripts` directories supply the figures and actual execution records.

## 1. Precise contract and declared limits

Write \(N=\prod_i|X_i|\). The source gives all \(N\) values of \(F\), plus dictionaries for the input positions, their alphabets, and the output alphabet. The executable schema lists opaque strings and uses their array indices for table entries. It never parses a string as an arithmetic value or an operation name.

A derived design consists of a rooted binary tree with each original position as exactly one leaf. A vertex \(v\), whose descendant leaves form \(S_v\), has a state alphabet

\[
Z_v=\{0,\ldots,q_v-1\}.
\]

A leaf has an onto map \(e_i:X_i\to Z_i\). An internal vertex has an onto map

\[
f_v:Z_\ell\times Z_r\to Z_v.
\]

An output decoder \(d:Z_{\rm root}\to Y\) reads the final state. This decoder need not be injective or use every declared output label. Composition defines a map \(g_v:\prod_{i\in S_v}X_i\to Z_v\). Every displayed state is attained by an original assignment. No unattainable state is advertised as a possible contribution.

For a state bound \(w\), the certified class consists of all such designs with \(q_v\le w\) and one of the two local certificates below at every join. This is the class **before** the noninjective test profile is chosen. For the controls take \(w=m\). The compact storage claim applies to the controls, and more generally when the input and output dictionaries also have sizes bounded by the stated width. Every dictionary byte is charged separately.

The construction does not identify a unique hidden expression. Independent relabellings transport valid certificates to valid certificates and preserve the existence of a bounded-width design. A search may choose a different valid tree when several choices tie. No equivariant choice of a distinguished zero is required: on a translation-symmetric cycle such a zero could not be fixed by every symmetry.

The class requires reachable state alphabets and onto local maps. An arbitrary certificate on a larger alphabet with unused states cannot simply be restricted and assumed to retain its symmetry. The controls satisfy the reachability condition directly.

## 2. Elementary marks, inspections, and actions

The universal legend has a fixed vocabulary:

- an ordered line of sites, or oriented cyclic lists of sites;
- explicit port keys identifying a state with its rank or cyclic position;
- one directed arrow for each value of a unary profile;
- a pointer at one site and a Boolean mark at each selected site;
- tree edges and leaf keys;
- a permanent-class number beside each state;
- one witness pointer to a leaf input, or a pair of child-state pointers.

The elementary actions are: read an indexed site; compare ranks; move to a specified cyclic offset; follow a profile arrow; read or write one Boolean mark; follow a tree or witness pointer; and emit one original input symbol. A movement by a specified offset includes the rank lookup and modular index arithmetic. It does not include constructing an uncharged array of all moved marks.

The executable reader uses a word RAM with words large enough for node IDs and alphabet indices, and constant-time word addition, comparison, division/remainder, and indexed access. In that model one certified local point evaluation uses a bounded number of operations. In a bit model charge the arithmetic on those words; no bit-constant claim is made. A reader who advances one tick at a time pays for those individual advances instead.

All operation-specific orderings, phases, directions, cyclic lists, profile arrows, coordinate caches, permanent-class numbers, and witness pointers are retained and charged. Removing gate names and pair-answer matrices does **not** remove the arbitrary law data in a profile. Deleting that information would make recovery of arbitrary \(h\) or \(D\) impossible.

## 3. The first structural criterion: cyclic row transport

Let \(f:A\times B\to C\) be an onto local operation and \(r=|A|\). A certificate consists of:

1. one permutation \(\alpha\) that is a cycle through all of \(A\);
2. a permutation \(\beta\) of \(B\);
3. a permutation \(\gamma\) of \(C\);
4. an anchor \(a_0\in A\);
5. the profile \(p(b)=f(a_0,b)\).

The condition checked at the join is

\[
\boxed{f(\alpha a,\beta b)=\gamma f(a,b)\quad\text{for every }(a,b).} \tag{1}
\]

No operation name occurs in this condition. The permutations are discovered by finite search through the derived local table.

### Theorem 1: exact graphical instruction

Condition (1) holds if and only if the following formula and wrap condition hold:

\[
\boxed{f(\alpha^i a_0,b)=\gamma^i\bigl(p(\beta^{-i}b)\bigr),\qquad 0\le i<r,} \tag{2}
\]

\[
\boxed{p(\beta^r b)=\gamma^r p(b).} \tag{3}
\]

**Proof.** Apply (1) \(i\) times to \((a_0,\beta^{-i}b)\) to obtain (2). Apply it \(r\) times at \((a_0,b)\), using \(\alpha^r a_0=a_0\), to obtain (3). Conversely, substituting \((i+1,\beta b)\) into (2) proves (1) away from the last site of the \(\alpha\)-cycle. At that site, (3) supplies exactly the missing wrap equation. This proves both directions. ∎

Thus the instruction is: read the left rank \(i\), move the right pointer by \(\beta^{-i}\), follow one profile arrow, then move its target by \(\gamma^i\). Only \(|B|\) profile arrows are needed. Their targets may repeat.

When \(\beta^r=\gamma^r=\mathrm{id}\), the wrap condition is automatic. In that subcase the diagonal action has \(|B|\) orbits, each meeting \(\{a_0\}\times B\) exactly once. In the general implemented class an orbit can meet that slice more than once; equation (3) then enforces consistency. The more general case still uses only \(|B|\) retained arrows.

A permutation is stored as cyclic lists plus, for each state, its cycle ID and rank. Applying its \(i\)-th power requires one modular rank calculation. These indices require linear space in the alphabet size, not a table of all powers.

### A whole-set inference

For any output set \(Q\subseteq C\), fixing the left state to \(\alpha^i a_0\) gives exactly

\[
\boxed{\{b:f(\alpha^i a_0,b)\in Q\}
=\beta^i\!\left[p^{-1}\!\left(\gamma^{-i}Q\right)\right].} \tag{4}
\]

This follows by taking the inverse image in (2). It is an inference about **every selected set at once**, including sets with holes and profiles with repeated targets. The reader moves the target mask, follows all profile arrows backward, and moves the resulting input mask. No pair-answer matrix is consulted.

For a fixed right state, testing the \(r\) left sites using (2) gives the exact inverse set in \(O(r)\) local evaluations. Arbitrary \(\beta\) does not justify describing that inverse as a single rotation.

### Why the requested cyclic laws belong

For modular addition, take \(\alpha(x)=x+1\), \(\beta=\mathrm{id}\), \(\gamma(z)=z+1\), and \(p(y)=y\). An alternative diagonal certificate uses \(\beta(y)=y+1\), \(\gamma(z)=z+2\); the output permutation is allowed to have several cycles when \(m\) is even.

For \(T_h\), take all three permutations to be unit shifts and \(p=h\). Then

\[
T_h(x+t,y+t)=T_h(x,y)+t.
\]

There is no injectivity requirement on \(h\). Moreover \(T_h(t,t)=t+h(0)\), so every output state is attained.

For \(M_D(u,v)=[v-u\in D]\), shift both inputs and leave the output fixed. Its profile is the two-colour stencil \(p(v)=[v\in D]\). Empty and full stencils use one reachable output state.

## 4. The second structural criterion: ordered folds

A fold certificate consists of orderings

\[
a_0,\ldots,a_{r-1},\qquad b_0,\ldots,b_{r-1}
\]

of the two equally sized input alphabets, and a profile \(p_0,\ldots,p_{r-1}\in C\), such that

\[
\boxed{f(a_i,b_j)=p_{\min(i,j)}.} \tag{5}
\]

Equivalently, each set of matrix positions satisfying \(\min(i,j)=k\) has one output label. This is a condition on the derived operation, not an attached name for a supplied gate.

The recognizer peels a constant row and constant column with the same value, then recurses on the remaining rows and columns. It backtracks over all eligible pairs. If (5) holds, its first row and column have the required constant value; induction proves completeness of this search. Conversely, every peeled pair fixes precisely the positions whose first removed index is its rank, proving (5).

For ordinary minimum the profile is bijective. One can also characterize that uncoloured case algebraically: use a bijective row and column to identify both input alphabets with the output alphabet; the resulting operation is associative, commutative, idempotent, and chooses one of its two arguments. The relation \(a\le b\iff f(a,b)=a\) is then a total order. Associativity proves transitivity, commutativity proves antisymmetry, idempotence proves reflexivity, and the choice property proves comparability. The operation is the lesser element in that derived order.

### Theorem 2: exact suffix inference

At a fixed right rank \(j=k\), an output set \(Q\) accepts exactly the left ranks

\[
\boxed{\{i<k:p_i\in Q\}\;\cup\;
\begin{cases}\{k,\ldots,r-1\},&p_k\in Q,\\\varnothing,&p_k\notin Q.\end{cases}} \tag{6}
\]

**Proof.** For \(i<k\), equation (5) returns \(p_i\). For every \(i\ge k\), it returns \(p_k\). These cases partition all ranks. ∎

The graphic instruction folds the upper suffix onto the fixed partner's site, then follows the profile arrows. It decides an entire suffix at once. A scalar truth table is unnecessary. Repeated profile targets are allowed and are charged as retained arrows.

## 5. Deriving the hierarchy from the expanded table

For every nonempty subset \(S\subseteq I\), compute the contextual equivalence

\[
a\equiv_S a'\quad\Longleftrightarrow\quad
\forall e\in\prod_{i\notin S}X_i:\ F(a,e)=F(a',e). \tag{7}
\]

The implementation forms these signatures during preprocessing. They are not retained as part of the reader's design.

The first search uses exactly these classes as local states. For each disjoint split \(S=A\sqcup B\), it derives the local operation by substitution and tests the two structural criteria. Dynamic programming tries the splits and both input orientations. Any accepted tree is correct, but failure of this first search is not a completeness result.

The complete search additionally enumerates every canonical partition of the assignments on \(S\) with at most \(w\) classes that **refines** (7). These classes are possible latent states. For each candidate parent map and each pair of retained child maps, it checks whether the child-state pair determines the parent state. If it does, the resulting local table is tested for a fold or cyclic certificate. One feasible subtree per assignment-to-state map suffices.

### Theorem 3: completeness and exact fallback

With `--complete --max-states w`, the producer terminates and returns a compact design whenever one exists in the declared reachable, width-\(w\) class. If none exists, it returns an exact quotient-table design.

**Proof.** There are finitely many subsets and at most \(w^{P_S}\) labelled maps on the \(P_S=\prod_{i\in S}|X_i|\) assignments of any subset. Canonical naming removes only output-state renamings.

In any correct candidate design, equality of a latent state implies equality of the final output in every exterior, so its assignment partition refines (7). Its leaf maps are therefore enumerated. Induct upward through its tree. Once the two child maps are retained, their actual parent map is enumerated, its factorization through the child states succeeds, and its local certificate is found. Coordinate renaming preserves both certificate conditions. A different retained subtree with the same assignment-to-state map can replace the candidate subtree, since every ancestor uses only that map. The actual root map is consequently reached and its decoder is determined by the original output values.

The factorization recurrence and root decoder enforce equality on every original assignment. A separate checker also compares a returned design against the entire expanded table; all delivered designs were checked. If complete compact search fails, choose any binary tree and use (7) at each vertex. Equivalent child assignments remain equivalent after substituting the other child's assignment, so a well-defined parent operation exists. Its explicit table gives an exact fallback. ∎

Default production uses the first search and then that fallback. A default `exact_fallback` means **the fast search did not certify compactness**. Only the completed exhaustive search establishes non-membership at the selected width. The checker certifies a returned design; it does not certify an unexecuted search or infer non-membership from a status label.

### Why latent refinements are necessary

Two saved regressions actually exercise the complete search. A 16-cell table generated from a cyclic profile followed by a two-colour decoder has no certified tree using only its minimal contextual states; complete search finds a compact latent design. The larger regression has 64 cells and is generated by

\[
F(x,y,z)=\left[\min\bigl(x+h(y-x)\bmod4,z\bigr)=3\right],
\qquad h=(0,0,1,1).
\]

The fast search returns the exact fallback. Complete search recovers a four-state internal cyclic instruction. At its output the permanent quotient is \((0,0,0,1)\), so three distinct latent coordinates really are interchangeable for the whole function. They remain useful coordinates for describing the local instruction. Both designs pass the independent checker. The saved full search took about 33.28 seconds on this execution environment; that is a measurement, not a complexity guarantee.

## 6. Permanent interchangeability and current-context equality

A latent coordinate is not automatically a minimal contribution. Retain a map \(q_v\) from its states to their exact permanent classes.

Initialize the root partition by equality of decoded output labels. At a join \(f:A\times B\to C\), given the parent partition \(q_C\), define

\[
a\sim_A a'\quad\Longleftrightarrow\quad
\forall b\in B:\ q_C(f(a,b))=q_C(f(a',b)), \tag{8}
\]

and define the right partition by equal columns.

### Theorem 4: the retained partition is exact

For original assignments on a region, equality of \(q_v(g_v(a))\) is exactly (7).

**Proof.** At the root this follows from the decoder. Induct downward. An exterior of the left region consists independently of a right-region assignment and an exterior of the parent. If (8) holds, the parent's induction hypothesis gives equal final outputs in every such exterior. If it fails at some \(b\), the parent's induction hypothesis supplies an exterior distinguishing the two parent classes. Onto-ness supplies an original right assignment realizing \(b\). Since the two leaf sets are disjoint, these assignments combine into a distinguishing exterior of the left region. The right case is identical. ∎

This computes the partitions using \(O(nw^2)\) local entries, apart from finite signature grouping. Only one class number per state is retained. The independent checker uses this recurrence and checks the complete source semantics separately.

A fixed recipient exterior gives a continuation \(E_b:Z_v\to Y\). Equality of \(E_b(z)\) and \(E_b(z')\) can be strictly weaker than equality of their permanent-class labels. The figure uses current masks or pointer locations for the former and persistent class numbers for the latter. Every accepted mask is a union of permanent classes.

## 7. Loading, substitution, all acceptable contributions, and realizations

The design is finalized before any example is supplied. A donor and recipient are **separately loaded**: translate their \(n\) inputs through the leaf keys, evaluate the \(n-1\) joins, and retain one state at each of the \(2n-1\) vertices. No intermediate mark is free.

For substitution at region \(S\), start with the donor's state at that vertex. Ascend to the root, combining it at each join with the recipient's stored sibling state. Induction up this path proves that the decoded result is exactly \(F(a_S,b_{I\setminus S})\). If the path has \(H\) joins, this constructs \(H\) new join results; the executable trace also records the initial donor-region state.

For a desired output \(y\), initialize the root mask with all states decoded as \(y\). Descend the same path, taking the inverse image under the fixed-sibling slice at each join. Equations (4) and (6), or a scan of at most \(w\) indexed candidates, compute these inverse sets. Induction proves that the final mask is exactly

\[
Q_S=\{z:E_b(z)=y\}. \tag{9}
\]

The permanent contributions are \(q_S(Q_S)\). Their positions are the marked sites and class labels at the selected region. No raw table is needed after production.

For each state retain one realizing input index at a leaf, or one pair of realizing child states at an internal vertex. Such a pair exists because local maps are onto. Following these pointers writes a complete original assignment, one leaf at a time. The implementation uses one output dictionary and a traversal stack; it does not repeatedly copy every partial tuple on a long branch.

The complete family is specified exactly by

\[
\mathcal R_S(Q)=\{a_S:g_S(a_S)\in Q\}. \tag{10}
\]

At a join it is the disjoint union, over accepted child-state pairs \((a,b)\), of

\[
\mathcal R_A(\{a\})\times\mathcal R_B(\{b\}). \tag{11}
\]

Distinct pairs describe disjoint assignment sets because each assignment has one state in each child. This gives an executable enumeration and a graphical location for the family: reverse the marked profile/fold instructions, then follow the child diagrams. An individual representative of each accepted permanent class uses any marked state of that class and its witness pointers.

All inverse-pair scans and every emitted assignment are charged. `enumerate_realizations` scans local pairs as needed, maintains one mutable partial assignment, and copies only a completed output assignment. It never consults the source table.

## 8. The required six-level trace, with all acceptable replacements

![The instruction derived from the opaque six-level table: exact hierarchy, port orders, cycles and profile arrows.](figures/recovered_diagram.png)

Take

\[
U=\min(x,h)+u\pmod6,\qquad V=v,\qquad D'=\{0,1,3\}.
\]

Fix \(h=3,u=1\). The visible instructions first move the reflected comparison stencil, then undo the cyclic shift, then unfold the suffix at site 3. They give:

| Exterior | Accepted \(U=v-D'\) | Accepted folded value \(U-u\) | All accepted original \(x\) |
|---|---|---|---|
| \(v=2\) | \(\{1,2,5\}\) | \(\{0,1,4\}\) | \(\{0,1\}\) |
| \(v=3\) | \(\{0,2,3\}\) | \(\{1,2,5\}\) | \(\{1,2\}\) |

![Every site and mask in the two changed-exterior inverse traces, without gate names or pair-answer matrices.](figures/whole_set_trace.png)

In both rows, site 3 is unmarked. Therefore the **entire suffix** \(\{3,4,5\}\) is rejected by equation (6). The remaining marked sites give every answer. This is a whole-set inference through two unlike instructions after the operation names and pair-answer matrices have been removed. The static figure draws the actual stencil positions and the fold; the interactive gallery executes the recovered, independently relabelled design.

The recorded four-input run constructs seven state marks and evaluates three joins for each separate load. Each inverse trace evaluates 18 candidate local states and initializes 20 Boolean membership cells, then emits two leaf entries when witnesses are requested. These are logical counters; drawing the figure and returning the masks are additional charged output.

The donor values \(x=4\) and \(x=5\) both reach site 3 when \(h=3\), and both then reach \(U=4\) when \(u=1\). Their difference disappears. Set \(h=5,u=1,v=3\): their folded values are 4 and 5, their shifted values are 5 and 0, and the differences from \(v\) are 4 and 3. The first is outside \(D'\), the second belongs to \(D'\). Thus the same upstream difference survives another exterior.

For the larger derived region \(S=\{x,h\}\), leave only \(u=1,v\) outside. At folded value \(q\), every realization is exactly

\[
\{(q,h):q\le h\le5\}\ \sqcup\ \{(x,q):q<x\le5\}. \tag{12}
\]

This family has \(11-2q\) assignments. At \(v=2\), accepted classes \(q\in\{0,1,4\}\) have \(11+9+3=23\) realizations. At \(v=3\), accepted classes \(q\in\{1,2,5\}\) have \(9+7+1=17\) realizations. Equation (12) gives every original assignment and locates each family as two rays meeting at the marked rank. One representative is \((q,q)\).

## 9. Periods, a law change, and a necessary extra resource

For any cycle subset \(D\), define

\[
H_D=\{t\in\mathbb Z_m:D+t=D\}. \tag{13}
\]

This is a subgroup: it includes zero, is closed under adding translations, and includes inverses. The rows of the comparison law at \(u,u'\) are equal exactly when

\[
D+u=D+u'\quad\Longleftrightarrow\quad u'-u\in H_D. \tag{14}
\]

Consequently, when both upstream calculations attain every cycle value, the permanent contributions at the \(U\) boundary are exactly the cosets of \(H_D\), with \(m/|H_D|\) distinct classes. The same conclusion applies at the \(V\) boundary.

This is also a necessary state count for **any** exact interface: merging two different cosets would force equal predictions for a context that distinguishes their rows. A binary encoding needs at least \(\lceil\log_2(m/|H_D|)\rceil\) bits per contribution.

For six sites, \(D=\{0,2,4\}\) has periods \(\{0,2,4\}\) and two parity classes; \(D'=\{0,1,3\}\) has only the zero period and six singleton classes. Equal cardinality of the two stencils therefore does not determine permissible merging. In either case the actual acceptable sites after changing \(v\) are \(v-D\), visible by moving the stencil.

There is also a separate **input-law change**, with the comparison law fixed. Start with

\[
F_+(x,h,u,v)=[v-(x+h+u)\in\{0,2,4\}].
\]

The six \(x\)-values have exactly two permanent classes, parity. Replace only the first addition by the ordered fold:

\[
F_\wedge(x,h,u,v)=[v-(\min(x,h)+u)\in\{0,2,4\}].
\]

Every pair \(x<x'\) is now distinguishable: take \(h=x+1,u=0,v=x\). The two folded values are \(x\) and \(x+1\), so one comparison succeeds and the other fails. Six interface states, rather than two, are necessary at \(x\). For example, \(x=0\) and \(x'=2\) agree under the old law at \(h=1,u=0,v=0\), but differ under the new law.

The revised design retains six ordered sites before the fold. The two-class quotient at \(U\) still exists. This proves that a quotient valid at one boundary cannot simply be propagated across a changed input law. Both full laws are separately compiled from their relabelled tables. A harmless renaming, tested separately, changes neither the semantic answers nor these state-count facts.

## 10. The further composite law with its recipe withheld

The test-only generator chooses

\[
h=(0,1,1,4,0,3)
\]

and embeds its operation in

\[
F(x,y,z,u,v)=
\bigl[v-(\min(T_h(x,y),z)+u)\in\{0,1,3\}\bigr]. \tag{15}
\]

The producer receives only the 7,776 expanded entries, with independently shuffled position order, each input alphabet, and output names. Neither the recipe nor \(h\) is passed to it. It discovers a cyclic transport join on the two relevant leaves, followed by the other recovered instructions. The saved six-arrow profile may differ from the displayed vector because its coordinate keys differ; the complete equality check validates the translation.

Each row of \(T_h\)'s scalar operation has four distinct outputs, and each column has five. Independently permuting either input alphabet or the output alphabet preserves these counts. Addition has six distinct outputs in every row and column. An uncoloured six-level ordered fold has row-image counts \(1,2,3,4,5,6\). An onto coloured fold with six output states has a bijective six-entry profile and the same counts. Thus the recovered operation is neither addition nor a fold in any such port coordinates. It tests the transferable cyclic criterion itself.

![The recovered noninjective profile and simultaneous transport of a complete two-input family.](figures/hidden_profile_motion.png)

A further whole-set trace uses \(x=2,z=3,u=1\):

- At \(v=2\), the downstream instructions require \(T_h(2,y)\in\{0,1\}\). Equation (4) requires \(h(y-2)\in\{4,5\}\). The profile has precisely one such arrow, from site 3, so **all acceptable \(y\) form \(\{5\}\)**.
- At \(v=3\), they require \(T_h(2,y)\in\{1,2\}\). The profile targets must lie in \(\{5,0\}\); its two matching arrows start at 0 and 4. Moving those sites by 2 gives **all acceptable \(y\) as \(\{0,2\}\)**.

These are inverse queries through the arbitrary profile, the fold, the cyclic shift, and the comparison stencil. The transcript records them from the retained design, without the source table.

A specific boundary of the criterion is also tested. Change modular addition only at \((0,0)\), from 0 to 1. Its row-image sizes become \((5,6,6,6,6,6)\), and its column-image sizes are the same. A full cyclic row transport would preserve row-image size while cycling through every row, which is impossible. An onto six-state fold would have image sizes \(1,\ldots,6\), also impossible. This two-input function attains all six output labels, and its six rows and six columns are pairwise distinct. Consequently both leaf encodings must be bijective at width six. Attaining six output labels also forces the six-state root decoder to be bijective. Thus any local certificate would have to describe this same table up to independent port permutations; a latent-state or root-decoder change cannot evade the obstruction at width six. The producer returns an exact table fallback. This is a failure of the stated local criterion, **not** a quadratic lower bound against all possible descriptions: addition plus one explicitly recorded exception is another compact vocabulary that could be declared.

## 11. Resource accounting and the permitted baseline

### Retained design

For the width-\(m\) controls, the complete retained design charges:

| Data | Bound in bits |
|---|---:|
| Child/parent pointers and original leaf-position IDs | \(O(n\log n)\) |
| Leaf encodings and alphabet-index keys | \(O(nm\log m)\) |
| Per-port orders, permutations, phases, ranks, cycle lists and cycle-position keys | \(O(nm\log m)\) |
| Every unary profile and comparison stencil | \(O(nm\log m)\) |
| Exact permanent-class maps | \(O(nm\log m)\) |
| One realizing child-state pair per state | \(O(nm\log m)\) |
| Root decoder and source-dependent legend data | \(O(nm\log m)\) |
| Literal opaque dictionaries | \(L_{\rm names}\) |

The executable JSON also has this asymptotic size: field names come from a fixed schema, and each integer takes \(O(\log(nm))\) characters. Actual serialized byte sizes are reported separately. The generic renderer and universal action legend are independent of the source. The delivered gallery's display aliases and all figures are additional measured artifacts, not uncharged information used by the reader.

Crucially, the design does not store all descendant leaf IDs at every vertex, which would cost \(\Theta(n^2)\) on a chain. It stores tree pointers. Nor does it store full original-input witness tuples at every state of every vertex; it stores child-state pairs. Query scope traversal and witness expansion are charged when performed.

### Loading and subsequent work

Let \(H\) be the number of joins above the selected region, \(s=|S|\), \(c\) the number of representatives requested, and \(K\) the number of complete assignments emitted.

| Operation | Charged work |
|---|---:|
| Load one example | \(n\) leaf translations, \(n-1\) join evaluations, \(2n-1\) stored marks |
| Store donor and recipient | Two separate loads; \(O(n\log m)\) state bits per example |
| One substitution | \(H\) local evaluations and \(H\) new join states, plus trace output |
| All acceptable contribution states | \(O(Hm+m)\) indexed mask/point operations, plus returned trace |
| Display accepted permanent classes | Scan the selected sites/class numbers; at most \(m\) sites |
| One original-input witness | \(O(s)\) pointer visits and exactly \(s\) emitted input entries |
| \(c\) witnesses | \(O(cs)\) work and output |
| Enumerate all originals | Local pair scans charged; \(O((K+1)s m^2)\) is a conservative bound for the included backtracking enumerator; \(Ks\) emitted input entries |

A streamed inverse calculation needs \(O(m)\) mask space and a path stack. The executable also returns the per-join masks as an explanatory trace; retaining this trace costs \(O(Hm)\) additional entries. Its default witness option expands one witness per accepted state, not merely per permanent class, and reports those output entries. `include_witnesses=False` omits that expansion. Explicitly constructing a mask with \(k\) marked sites costs at least its \(k\) writes. A stencil plus a rotation offset can be retained compactly, but does not print an explicit family for free.

The HTML gallery additionally redraws the tree and the selected instruction. Charge its vector-mark construction, coordinate layout, selected-region traversal, displayed labels, and trace/output formatting separately from the logical query. Its counters record those additional constructions; browser layout and text rasterization are not measured. It does not retain a complete descendant-leaf list at every vertex.

The allowed baseline can compile precisely the same orders, cyclic lists, profiles, masks and witness pointers. On the same substitution it has the same bounds. There is no asymptotic reader advantage asserted. The established result is the decidable structural support criterion, the instructions it generates, and a proved failure of the cheaper permanent identification after changing the law.

### Preprocessing against the expanded input

Input parsing reads \(N\) outputs and all dictionary bytes. The first pass inspects \((2^n-1)N\) table entries when it forms all subset signatures; the transcripts record this count. It then examines splits and local certificates. Both certificate recognizers are finite; a loose bound for a width-\(w\) local recognition is \(O((w!)^2 w^2)\) word operations.

The implemented complete search enumerates assignment partitions, **not** compact instruction strings. For a region with \(P_S\) original assignments it can consider up to \(w^{P_S}\) maps. A deliberately loose bound on enumerated combination work, including all parent and child choices and charging dictionary accesses as index operations, is

\[
O\!\left(3^n w^{3N}\bigl[nN+(w!)^2w^2\bigr]\right), \tag{16}
\]

For a deterministic worst-case bound on dictionary hashing and lookup work, one may additionally multiply (16) by \((2^n+w^N+N+w!)(n+N+w)\): this permits a scan of the largest index and a comparison of a longest stored tuple at every lookup. Input-name processing and the bit cost of integer arithmetic are additional. Thus (16) alone is an indexing-level count, not an unqualified physical-runtime bound for Python dictionaries. Temporary storage can be bounded by \(O(n\,2^nNw^N+w\,w!)\) words. These are preprocessing costs; they are not retained-design bounds. The algorithm is not presented as a polynomial-time discovery theorem. The supplied regression shows why merely omitting this step would leave a completeness gap.

Independent checking reads all \(N\) source rows, evaluates the \(n-1\) joins on each, verifies local covariance/fold conditions and all caches, and checks permanent partitions and witnesses. Its cost is separate from later use of a trusted, checked design.

## 12. Executable evidence and reproduction

Python 3.10 or later and the standard library suffice for the producer, both checkers, and all mathematical tests. Open `gallery.html` directly for the reader. Figure regeneration additionally uses Matplotlib.

From the unpacked directory:

```sh
python3 run_tests.py
python3 review_checks.py
python3 engine_edge_tests.py
python3 audit_checks.py --out transcripts/audit.json
python3 engine.py produce examples/mixed_six.table.json mixed.design.json
python3 checker.py examples/mixed_six.table.json mixed.design.json
python3 build_gallery.py --design mixed.design.json --out mixed.gallery.html
python3 engine.py produce examples/latent_refinement.table.json latent.design.json --complete --max-states 4
python3 checker.py examples/latent_refinement.table.json latent.design.json
```

`reviewer_fixtures.py` makes expanded, independently relabelled tables. The producer accepts only their `positions`, `outputs`, and `values` data. The reviewer recipes and reverse keys are used by the tests to interpret the results, and are not imported by `engine.py`.

The independent gallery audit verifies **11 saved designs against all 26,441 expanded rows**. The nine main fixtures cover the supplied six-level example, its independent relabelling, the periodic mask, the changed input law, the hidden noninjective profile, an eight-leaf balanced mixed calculation, an unbalanced calculation, two growing calculations joined by a mask, and the broken-symmetry fallback. The two additional fixtures require latent refinement.

The checker verifies complete source semantics, tree coverage, disjoint child regions, local certificates including cyclic wrap, rank/cycle caches, parent pointers, reachability, witness pointers, and exact permanent partitions. Nine deliberately damaged designs are rejected in `review_checks.py`; the other test scripts also reject damaged metadata and check singleton alphabets, ignored inputs, unequal alphabets, unused outputs, and fallback laws. The inverse-query tests state their sampled or exhaustive extent explicitly; the 26,441-row count refers to full semantic checking, not a claim to have enumerated every pair of full donor and recipient assignments.

`transcripts/tests.json`, `transcripts/independent_checks.json`, `transcripts/latent_refinement.json`, `transcripts/latent_root_and_mutations.json`, and `audit_transcript.json` record the actual values, costs and checks. The gallery evaluator additionally checks all 11,664 assignments across its four delivered designs, together with 180 inverse queries, 90 substitutions, and 124 state realizations. Its actual UI script is exercised through an explicitly limited DOM harness. Browser rendering was unavailable in the execution environment; the transcript does not claim a browser screenshot or layout check. The static PNG figures were visually inspected.

The written proofs establish correctness for arbitrary sizes; finite runs validate the delivered implementation and specified examples.

## 13. Relationship to the supplied engines and closure

The linked [composition engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/tools/engines/compositional_carriers/README.md) takes supplied finite sorts, typed operations, relations and an admissibility policy. The linked [constraint-view engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/tools/engines/mixed_constraint_views/README.md) takes local tables and a supplied tree, and explicitly permits a symbolic baseline to compile the same indices. Here the only semantic input is the global expanded function table; the hierarchy and all local instructions are derived and checked.

| Requested issue | Resolution |
|---|---|
| Discover grouping and local contribution laws | Finite subset/refinement synthesis, Theorem 3 |
| Original positions and alphabet names may be independently changed | Explicit keys; permutation search; independently shuffled test tables |
| Construction precedes examples | Producer API has no donor, recipient or desired-result arguments |
| Replace a region with many inputs on either side | Arbitrary binary trees and path substitution; no bound on height or region sizes |
| Find all acceptable contributions and realize them | Equations (9)–(12), exact masks, witnesses and enumeration |
| Distinguish temporary agreement from permanent interchangeability | Theorem 4 and the \(x=4,5\) exterior change |
| Compact min/add mixed controls, arbitrary comparison subset | Linear state-profile storage, including every key and cache |
| Equal-size masks with different periods | Coset theorem and necessary two-versus-six-state interfaces |
| Input-law change and harmless renaming | Separate recompilation tests; proved parity-to-six-state failure |
| Transfer beyond supplied operation names | General cyclic condition and withheld noninjective \(T_h\) embedding |
| Whole-set graphical inference with tables removed | Mask transport and suffix pullback, shown in figures and gallery |
| Fair comparison and every cost charged | Attainable-criterion result; matched baseline, loading, mask, witness, output and preprocessing costs |
| Outside the stated class | Exact fallback, with no unsupported compactness or lower-bound claim |

There are no unresolved claims required by the requested construction. The limitations above are the declared class, cost model, and exact fallback boundary.
