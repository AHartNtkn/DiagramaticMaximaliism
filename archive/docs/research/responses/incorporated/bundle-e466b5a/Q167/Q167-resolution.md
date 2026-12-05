# Q167 resolved: deriving calculation, native construction, and their state cost

## Result

There is a constructive answer on an explicit growing class. From a finite algebra's native operation tables, the method derives:

1. **A calculation that forgets some native distinctions while preserving every operation.** Its answer is a generated equivalence class to which the native result belongs. That class need not be the exact set of outcomes possible for the particular term.
2. **A reusable native construction that implements those calculations.** Its answer is a closed set of native values, its operation tables, and an exact minimum retained-state requirement. When possible, one native value per summary mark suffices. When that fails, the construction identifies the additional values that must remain distinguishable.

These activities do not ask for positive and negative certificates of one assertion. One evaluates an arbitrary supplied term at a coarser resolution. The other constructs a single interpretation that works for *all* terms. An elementary change of native addition leaves every calculation in one common generated quotient unchanged but increases that quotient's smallest exact native realization from two states to arbitrarily many states.

The added interest principle is explicit:

> Seek a smallest nonconstant view through which every native operation remains executable; determine whether the same readings can also be used as exact native constructions, and charge the state needed to make them so.

This principle establishes conditional reasons to offer activities. It does not infer a person's aims from an operation table. The final choice is grounded in native distinctions and measured resources; it need not be uniquely ranked.

The deliverables are `Q167-explorer.html`, `Q167-law-change.svg`, the executable `engine.py`, the independent `checker.py`, exact native inputs and outputs, and verification receipts. The image is an exact rendering of checked tables, not generated illustrative imagery.

## 1. What the procedure receives

An input is a nonempty finite set of labelled native values, together with a finite signature of total operations and their complete tables. An operation has an arity and one result for each argument tuple. Arity zero supplies native constants. The JSON format uses integer positions to refer to native values; labels and operation names have no computational significance.

The implementation accepts any such finite, single-sorted, total algebra. Its mathematical scope is unbounded finite size. Its independent exhaustive checker supports arbitrary supplied algebras through eight values, and verified group tables through sixteen values. The latter checking limit is a limit of the supplied exhaustive verification program, not of the producer or the proofs.

The main growing examples have the same native set

\[
A_n=\{0,1\}^n,\qquad n\ge2,
\]

the same native constant `zero`, and one binary operation `combine`. We change only `combine`:

- In \(V_n\), it is bitwise addition modulo two.
- In \(C_n\), interpret the same bitstrings as binary integers and add modulo \(2^n\).

Both input files use the same bitstring labels. Neither supplies a quotient, a distinguished coordinate, parity, a section, a task grammar, a workload, a question predicate, or a desired relationship between activities. The engine never tests the strings `V`, `C`, `zero`, or `combine`. Renaming and reordering native values, and renaming operation symbols, leaves its mathematical results unchanged after transport.

### Ordinary access and resource model

The designer can inspect the native tables and compare native values for equality. The reader can use a public table and a native-value classifier. These are charged separately from a retained value register. A register with \(d\) distinguishable states costs \(\lceil\log_2d\rceil\) fixed-width bits. There is no uncharged history or step counter from which an erased value can be recovered.

This is a count of distinguishable states per retained value. It is not the total working memory for evaluating an arbitrary expression tree, the number of pixels, the bytes used by JavaScript, or the whole artifact's storage. The interactive encounter uses a left fold and one current-value register. An expression evaluator may need several registers and a stack under either a raw or a reduced notation.

## 2. The first activity follows from operation preservation

Suppose a native value \(x\in A\) is replaced by a displayed mark \(q(x)\). We require each native operation \(f:A^r\to A\) to be executable using only its arguments' marks. Thus some operation \(\bar f\) on marks must satisfy

\[
q(f(x_1,\ldots,x_r))
=\bar f(q(x_1),\ldots,q(x_r)). \tag{1}
\]

This requirement is equivalent to the following condition on the equivalence relation \(\theta=\ker q\):

\[
x_i\mathrel\theta y_i\ (1\le i\le r)
\quad\Longrightarrow\quad
f(x_1,\ldots,x_r)\mathrel\theta f(y_1,\ldots,y_r). \tag{2}
\]

An equivalence relation satisfying (2) for every native operation is a congruence. Necessity follows by applying (1) to equal argument marks. Sufficiency follows by defining \(\bar f\) on classes using any representatives; (2) makes the result independent of those choices.

Consequently, finding congruences is forced by the declared calculation requirement. A list of candidate question predicates is unnecessary.

The procedure discards the one-class relation, because it preserves no nonconstant distinction, and discards identity as an initial compression proposal, because it saves no states. Among the remaining congruences it retains **every quotient of smallest cardinality**. This is a declared minimum-state decision rule, not a universal importance ranking. If no proper nonconstant quotient exists, the procedure certifies that this particular kind of compression is unavailable.

For every retained quotient \(q:A\twoheadrightarrow Q\), structural induction on a native term \(t\) proves

\[
q(t_A(x_1,\ldots,x_j))
=t_Q(q(x_1),\ldots,q(x_j)). \tag{3}
\]

The reader's question is therefore:

> **Which of these generated sets will the result of this native calculation belong to?**

The answer is a class \(q^{-1}(a)\), a specific subset of native values. It is not an assertion that the original native result has been recovered.

## 3. The second activity is forced by reusing the same reading

The designer next asks what it would mean to attach one native value \(s(a)\) to each mark \(a\), then reuse *every* calculation in the small table as a native construction.

The assignments must satisfy \(q(s(a))=a\). Reuse of a one-operation term requires

\[
f_A(s(a_1),\ldots,s(a_r))
=s(f_Q(a_1,\ldots,a_r)). \tag{4}
\]

Constants are included. Conversely, if (4) holds for the finitely many primitive operation-table rows, structural induction proves it for every native term. Thus a map \(s\) supports the proposed reuse exactly when it is an operation-preserving section of \(q\).

This is the reader's different question:

> **Can I choose actual native values for these marks once, so that every later calculation on those choices agrees with the small table?**

Its answer is one reusable map and a closed native selection. Its quantifier dependence is

\[
\exists s\;\forall\text{ native operation instances},
\]

and hence, by induction, one assignment for all terms. Giving a preimage of each requested mark separately only establishes pointwise choices. It does not establish their compatibility with composition.

### Exact repair when one native value per mark is impossible

The construction does not stop at a failed section test. For every set-theoretic transversal \(r:Q\to A\) satisfying \(qr=1_Q\), it computes

\[
C_r=\langle r(Q)\rangle_A,
\]

the least subset containing the selected representatives and closed under every native operation, including all native constants. It then computes

\[
\boxed{m(q)=\min_{qr=1_Q}|C_r|.} \tag{5}
\]

It returns all minimizing choices, all distinct minimum closed sets, their exact native operation tables, and the projection to \(Q\).

**Minimum-realization theorem.**

\[
m(q)=\min\{|C|:C\subseteq A,\ C\text{ is closed under all native operations},\ q(C)=Q\}. \tag{6}
\]

Every transversal's closure is a candidate on the right. Conversely, in any closed \(C\) that maps onto \(Q\), choose one native value of \(C\) from each class. Its generated closure lies in \(C\). These two inequalities prove (6).

Moreover,

\[
\boxed{m(q)=|Q|\quad\Longleftrightarrow\quad q\text{ has an operation-preserving section}.} \tag{7}
\]

A section has a closed image of size \(|Q|\). Conversely, a closed set of that size that maps onto \(Q\) has exactly one value per class; its inverse assignment satisfies (4).

Every element of \(C_r\) is the value of a term built from the selected representatives and native constants. An executor that must make its exact current native value recoverable needs at least \(|C_r|\) distinguishable states: two different native values cannot have one identical retained state and one identical exact decoder. Thus \(\lceil\log_2 m(q)\rceil\) bits are necessary. The returned native table on a minimum \(C_r\) attains that bound.

This lower bound is relative to the explicit construction contract. It does not rule out compressed symbolic formulas or fewer states for a restricted workload.

If (7) fails, the new reader question is:

> **What additional native state must I retain to perform these smaller calculations exactly on chosen native values?**

The answer is a compiled native algebra and its minimum state count, not another isolated numerical correction.

## 4. The generating procedure and its completeness

The executable procedure is fixed before the examples are supplied.

1. Begin with equality on native values.
2. For each discovered congruence, merge each pair of distinct classes in turn. Saturate the merge by identifying operation results whenever all their argument classes agree. Repeat table scans until no further equality is forced.
3. Continue until no new congruence is found.
4. Select every proper nonconstant congruence with the smallest number of classes. No spelling-based tie is treated as meaningful.
5. For each selected quotient, construct its operation tables. Enumerate every transversal, compute its generated native closure, and test every section equation until either a violation is found or all pass. Retain all minima and all actual sections.
6. For each pair of selected congruences, form their intersection. Deduplicate equal intersections and analyze their native realizations by the same procedure. These are the joint-reading offers. Compute every factor projection from each such joint to any selected quotient.
7. Render the selected classes, the small operation table, the chosen minimum native realization, and a native failed equation where one-value-per-mark reuse fails. Show the state thresholds for each offer.

This does not return formulas up to a syntax budget. It searches a finite semantic space, proves the optimum under a stated interest principle, and changes the available construction according to the native operations.

### Why the congruence search is complete

Each equality added by saturation is required in every congruence extending the seed merge. At a fixed point, equal argument classes always have equal output classes, so the resulting relation is itself a congruence. It is therefore the least congruence extending the seed.

Let \(\theta\) be any congruence not yet reached, and let a reached congruence \(p\) refine it. If \(p\ne\theta\), two different \(p\)-classes lie in one \(\theta\)-class. Merging those classes and saturating gives a strictly coarser congruence still refining \(\theta\). Repeating reaches \(\theta\) after finitely many merges. Starting at equality therefore reaches every congruence.

Transversal enumeration is complete because it visits the Cartesian product of the class membership lists. Closure is least by induction on successive operation applications. Equations (6) and (7) prove the optimization and section claims. A failed native equation is returned for each nonsection assignment; the full enumeration establishes that no assignment has been missed.

### Why joint readings are derived rather than supplied

For two generated quotients, an encoder supports both full readings exactly when equal encoded messages imply equality in both quotients. The coarsest such relation is

\[
\theta_{\rm joint}=\theta_1\cap\theta_2. \tag{8}
\]

Intersections of congruences preserve every native operation. Its classes are the attained pairs \((q_1(x),q_2(x))\), not an assumed full Cartesian product. Their number is the exact minimum message count for both readings. Factor projections are obtained from membership, not supplied by a designer.

The implementation analyzes every pair of initial offers. Its completeness claim is exactly the initial minimum quotients, their minimum native realizations, and their pairwise joint views. It makes no claim to enumerate every human activity.

## 5. A growing native law change

Write native bitstrings as integers when convenient. Both laws give a two-class quotient

\[
q(x)=x\bmod2,
\]

with the same small table:

| combine | 0 | 1 |
|---|---:|---:|
| 0 | 0 | 1 |
| 1 | 1 | 0 |

The engine derives this partition from the native tables. Parity is a mathematical description of one returned partition, not an input predicate.

### Bitwise addition: one reading serves both activities

For any nonconstant two-state quotient of \(V_n\), let \(a\) be a native value in its nonzero class. Since \(a+a=0\), the set \(\{0,a\}\) is closed. The assignment

\[
s(0)=0,\qquad s(1)=a
\]

preserves zero and addition. Thus \(m(q)=2\).

Annotate the two quotient marks with \(0\) and \(a\). Reading one cell now returns both the coarse answer and its exact selected native value. There is no conflict between these two arrangements: the same annotated table supports both. A reader still chooses whether this particular retained distinction serves their purposes.

For completeness, all two-state quotients of \(V_n\) are kernels of nonzero linear functionals to \(\mathbb F_2\). A homomorphism is fixed by the images of the \(n\) coordinate generators; there are \(2^n-1\) nonzero choices. Each has \(2^{n-1}\) choices for \(a\). The engine retains all such partitions and sections. Their symmetry is not used to declare one named coordinate preferable.

### Modular addition: the same table cannot be reused that way

For \(C_n\), any nonzero-class representative \(a\) is odd. When \(n\ge2\),

\[
a+a=2a\not\equiv0\pmod{2^n}. \tag{9}
\]

Indeed, divisibility of \(2a\) by \(2^n\) would require the odd number \(a\) to be divisible by \(2^{n-1}\). Equation (9) violates the required native realization of the small table's \(1+1=0\). Thus no section exists.

More strongly, an odd \(a\) generates all \(2^n\) native values under addition. If \(ia=ja\pmod{2^n}\), multiplication by an odd number cannot introduce factors of two, so \(2^n\mid i-j\). The first \(2^n\) multiples are therefore distinct. Every transversal includes such an \(a\), and hence

\[
\boxed{m(q)=2^n.} \tag{10}
\]

The two-state quotient is unique: a homomorphism to the two-element group is fixed by the image of the generator \(1\), and a nonconstant one must send it to the nonzero value.

| Native law on \(2^n\) values | Smallest nonconstant summary | Smallest exact native realization of that summary | Register cost |
|---|---:|---:|---|
| Bitwise addition \(V_n\) | 2 states | 2 states | 1 bit for either activity |
| Addition modulo \(2^n\), \(n\ge2\) | 2 states | \(2^n\) states | 1 bit for the summary; \(n\) for exact native construction |

The quotient table and both class sizes are identical across the two laws. Every calculation using only that table has the same answer. The reusable native constructions differ. This proves that the second activity is not recoverable by selecting another target of the first activity.

### Exact residual operation

In an abelian group, choose any transversal \(r\) with \(r(0)=0\). Every native value has a unique expression

\[
x=h+r(a),\qquad a=q(x),\quad h\in\ker q.
\]

Substitution in native addition gives the exact operation

\[
(h,a)+(h',b)
=\bigl(h+h'+c(a,b),\ a+b\bigr),\qquad
c(a,b)=r(a)+r(b)-r(a+b). \tag{11}
\]

The correction lies in \(\ker q\) by equation (1). This formula is derived after the quotient and representatives, and can be checked directly in native tables. The generic engine uses restricted native tables, so it needs no group-specific correction template.

For modular addition with \(r(1)=1\), write \(x=2t+b\). Then

\[
(t,b)+(u,c)=\bigl(t+u+bc\pmod{2^{n-1}},\ b\mathbin\oplus c\bigr). \tag{12}
\]

For the bitwise law the higher bits combine by XOR and this carry term vanishes. The subject has therefore generated the question about tracking an additional setting: (12) specifies exactly what it is and how it changes.

Recovering an arbitrary original native input requires \(n\) bits under **both** laws. The one-bit native construction for \(V_n\) applies to the chosen closed pair \(\{0,a\}\); it does not recover a general \(x\) from its class.

## 6. Short encounters with the actual figures

![One summary, two native laws](Q167-law-change.svg)

In the static figure, the columns are the two generated classes. Blue native values form a minimum closed selection. Arrows apply `combine` with `001`. Red arrows in the modular panel return summary 1 to 0; their native endpoint shows the changed higher bits. In the interactive figure, its separate legend uses red specifically for leaving the selected one-value-per-mark assignment.

### Encounter A: a fresh native calculation

Open `Q167-explorer.html`, keep `V3`, and read the preselected native values `011` and `101`. Both lie in summary class 1. The small table returns class 0:

\[
\{000,010,100,110\}.
\]

Expanding the native evidence gives `combine(011,101) = 110`.

Change the subject to `C3`. The same summary reading returns the same class, while direct native calculation gives `000`. This fresh pair demonstrates exactly what the summary retains and loses. Producing the expanded exact value uses the native operation table and is charged as an additional lookup.

### Encounter B: construct and use one interpretation for a whole term family

On `V3`, choose the parity summary and the native assignment `q0 → 000; q1 → 001`. Keep one retained bit. Starting at `000`, press **Apply operation** with operand `q1` three times. The exact constructed native values are

\[
001,\quad000,\quad001.
\]

The same table reading gives both the summary and its chosen native result. The closed selection and primitive-operation certificate justify every later sequence, including longer ones not used in discovery.

On `C3`, the operation `combine(001,001) = 010` is a native failure of that interpretation. All possible representative choices were checked, so selecting a different odd value does not repair it. The minimum closed native set has eight values.

At one retained bit, the interaction runs the summary and retains no exact native marker. Increase the budget to three bits; it resets to `000`. Three applications of the selected `001` now give

\[
001,\quad010,\quad011.
\]

The full eight-state figure supports both readings. The remaining choice is whether exact native execution is wanted enough to retain the extra two bits.

An additional fresh check of (12) is \(5+5+1\pmod8=3\): native states are `101`, `010`, `011`, while summary states are 1, 0, 1. The higher-bit coordinate changes from 2 to 1 to 1. This calculation can be checked by native table lookup without relying on the figure.

## 7. Different purposes on one subject, and when their choice disappears

Consider the eight native pairs

\[
M=\mathbb Z/2\times\mathbb Z/4,
\quad (a,b)+(c,d)=(a+c\bmod2,b+d\bmod4).
\]

Its native input again gives only zero and the full operation table. The method derives three two-state quotients. In coordinate notation they are

\[
q_A(a,b)=a,\qquad q_B(a,b)=b\bmod2,\qquad
q_C(a,b)=a+(b\bmod2)\bmod2.
\]

| Derived reading | Reader's words | Minimum exact native realization |
|---|---|---:|
| \(q_A\) | “Keep the first coordinate of the result.” | 2 states, using \(\{(0,0),(1,0)\}\) |
| \(q_B\) | “Keep the parity of the second coordinate.” | 4 states, using \(\{(0,0),(0,1),(0,2),(0,3)\}\) |
| \(q_C\) | “Keep the combined parity of the coordinates.” | 2 states, for example using \(\{(0,0),(1,0)\}\) |

The proof of the cost for \(q_B\) is native: every odd-second-coordinate value has order four, and \((0,1)\) generates a four-value closed selection. The other two have order-two representatives of their nonzero classes.

The first two quotients retain incomparable distinctions:

- \((0,0)\) and \((0,1)\) have equal \(q_A\) but unequal \(q_B\).
- \((0,0)\) and \((1,0)\) have unequal \(q_A\) but equal \(q_B\).

Neither full reading can be recovered from the other. A preference for smaller native realizations does not justify silently discarding \(q_B\): it would discard a distinction that the competing view does not retain.

The additional information that settles an intended A/B choice is concrete: must future calculations return the first coordinate, the second coordinate's parity, or both independently? With no such information, all incomparable offers remain available.

### Genuine resource change under the same procedure

Their generated joint view is

\[
q_{AB}(a,b)=(a,b\bmod2).
\]

All four pairs occur. Recovering both full readings on every input needs at least four messages, since inputs with different pairs must be distinguished. Two retained bits attain the bound. The same joint view also determines \(q_C\).

For an exact native realization of the joint view, eight states are necessary. A closed selection mapping onto it has an odd-second-coordinate element \(r\). Its four-element cyclic subgroup supplies only two joint marks. A further native value \(x\) supplying another joint mark gives a disjoint translate of that subgroup, supplying four additional values. The selection is all of \(M\).

Thus the generated cost table is:

| Promise | Retained states | Bits |
|---|---:|---:|
| Read \(q_A\) | 2 | 1 |
| Read \(q_B\) | 2 | 1 |
| Read both independently | 4 | 2 |
| Exact native realization covering \(q_A\) | 2 | 1 |
| Exact native realization covering \(q_B\) | 4 | 2 |
| Exact native realization covering both | 8 | 3 |

In the explorer choose `M`, then its joint view. At two bits, one retained joint mark returns all three coarse readings; the factor maps are displayed. At three bits, the native construction also fits. Lowering the budget below a view's threshold erases its active state; increasing it starts at zero. This behavior is included in the interaction checks.

## 8. Raw depiction, ordinary calculation, and charged costs

Let \(N=|A|\) and \(R=\sum_fN^{\operatorname{arity}(f)}\), the number of native operation-table rows. Let \(L\) be the number of congruences. Saturation has at most \(N\) scans per seed: every nonfinal scan merges at least two equivalence classes. There are at most \(L\binom N2\) seeds. Hence the producer uses at most

\[
L\binom N2NR
\]

native table-row visits in congruence discovery. Union-find operations, tuple construction, comparisons, hashing, and output serialization are additional computational work; row counts do not claim to count all CPU instructions.

For a quotient with class sizes \(n_1,\ldots,n_k\), it visits exactly

\[
T=\prod_i n_i
\]

transversals. Each closure uses at most \((N-k+1)R\) row visits, since each nonfinal pass adds a native value. Section checking uses at most \(R_k=\sum_fk^{\operatorname{arity}(f)}\) equations per transversal. There are at most \(T\) distinct minimum restricted tables, each with at most \(R\) rows. A conservative total bound per analyzed quotient is

\[
R+T\bigl((N-k+1)R+R_k+C+R\bigr),
\]

where \(C\) is the number of constant symbols. The code additionally records pairwise intersection and factor-map scans. The method is exact finite search, with no polynomial-time claim.

### Measured producer work

These counts include the pairwise joint views and are read from the delivered output files. The native signature is zero plus one binary operation, so \(R=N^2+1\).

| Input | Native rows | Congruence-discovery row visits | Transversals examined | Closure row visits | Section-equation visits |
|---|---:|---:|---:|---:|---:|
| \(V_3\) | 65 | 9,555 | 224 | 11,676 | 980 |
| \(C_3\) | 65 | 4,485 | 16 | 1,680 | 32 |
| \(V_4\) | 257 | 389,355 | 9,920 | 1,921,120 | 31,120 |
| \(C_4\) | 257 | 79,413 | 64 | 27,816 | 96 |
| \(M\) | 65 | 6,175 | 64 | 4,756 | 160 |

The producer stops a section test at its first violation. The independent checker additionally visits all section-equation instances for each transversal. Proof checking and figure production are additional to the producer counts.

### Evidence production and reading

- A quotient certificate can be checked by scanning the \(R\) native rows against the proposed class table. The classifier itself has \(N\) entries. Listing every class member requires \(N\) native names.
- A successful section uses \(k\) native names and \(R_k\) operation equations. Printing native names costs their encoded lengths. Its later use requires no repeat of those proofs if the certificate is trusted.
- In the supplied finite negative certificates, every failed transversal has a native violated equation; reading all of them costs at least their output length. The group proof “every odd representative has nonzero double” compresses that argument mathematically; it is an explicit proof, not free evidence hidden in the generic compiler.
- A minimum realization table on \(m\) values has \(R_m\) rows. Its lower-bound certificate also requires checking the alternatives or using the family proof.
- The figures have public marks and labels. The two-state summary does not make the entire figure two bits long. The static law-change figure depicts \(N\) native values and \(N\) applications of one native action per panel.

### Comparison with the raw source

For indexed operation tables, a raw binary calculation costs one native table lookup. With preclassified operands, a quotient calculation costs one small-table lookup. If two operands arrive as native names, the latter also needs two classifier lookups. There is no proved lookup-time speedup.

For a left fold receiving native inputs one by one, the raw method uses one native lookup per update and an \(N\)-state accumulator. The quotient method uses a classifier lookup and a quotient lookup per update, with a \(k\)-state accumulator. Preclassifying the stream must be charged. An exact constructed native system uses one lookup per update on an \(m(q)\)-state accumulator.

The compact formulas for XOR and modular addition are available to the ordinary symbolic baseline as well. It can retain a low bit or an \(n\)-bit modular counter and attains the same state bounds. If native labels are opaque \(n\)-bit strings that must be read completely, both methods must pay that input cost. The figure has no established human-reading-time advantage over those formulas.

For one already-known numerical question, the exhaustive discovery and certification above are more work than a single native lookup. The reasons to offer the generated activities are the proved loss of native distinctions, the availability or failure of a reusable native construction, and the exact retained-state alternatives. A quantitative time preference would additionally require actual access costs and a reuse count. No such preference is invented here.

## 9. The requested two-command control

Words execute left to right. Put \(A(x,y)=(x\oplus1,y)\).

With independent \(B(x,y)=(x,y\oplus1)\), the complete effects are:

| Initial state | AB | BA |
|---|---|---|
| 00 | 11 | 11 |
| 01 | 10 | 10 |
| 10 | 01 | 01 |
| 11 | 00 | 00 |

Starting at `00`, the first intermediate states are `10` for AB and `01` for BA. Hence the common final-state function cannot recover that event. Since the two complete functions agree, replacing AB by BA in any fixed prefix/suffix context preserves final effects.

Now replace B by \(B(x,y)=(x,y\oplus x)\):

| Initial state | AB | BA |
|---|---|---|
| 00 | 11 | 10 |
| 01 | 10 | 11 |
| 10 | 00 | 01 |
| 11 | 01 | 00 |

The first intermediate states from `00` are now `10` and `00`. The proposed adjacent exchange fails on every state. Both commands remain bijections, so an arbitrary prefix ranges over all initial states and an arbitrary suffix preserves inequality of outputs. Thus the same isolated adjacent exchange fails in every fixed prefix/suffix context.

Other equalities survive: AA and BB remain the identity, and ABAB = BABA; under the conditional law their common effect flips only the second bit. Under the original law those four-command words are the identity.

`control.py` checks every table entry, the involutions, the four-command equality, and all 961 pairs of prefixes and suffixes of length at most four. The preceding bijection proof establishes the unbounded-context claim. These named control activities are not supplied to the substantive algebra-discovery procedure.

## 10. Renaming, limits of preference, and scope

Let \(\pi:A\to A'\) be a bijection transporting each native operation. Then

\[
\theta\longmapsto\{(\pi x,\pi y):x\mathrel\theta y\}
\]

bijects congruences and preserves their numbers of classes. It sends each transversal to a transversal, each generated closure to the corresponding generated closure, every failed equation to the transported failed equation, and every section to a section. Intersections and factor maps commute with the same transport. All optimization values and the entire set of alternatives are therefore invariant under renaming.

The engine uses index order only to serialize partitions, assignments, and witnesses. The first displayed choice is an example, not an invariantly preferred native direction. The HTML allows selection of every generated minimum native choice and every initial or joint view.

No native-table procedure can identify an unspecified person's unique best purpose. On the same mixed subject, one admissible preference can require full recovery of \(q_A\), and another can require full recovery of \(q_B\). With a one-bit retained-state limit, the required partitions differ. The subject and device data are identical, so a procedure receiving only those data has no evidence that determines which preference the person has. Returning the concrete incomparable alternatives and their joint cost is therefore the appropriate design decision under the stated principle.

The positive scope is exact: finite total algebras; all smallest proper nonconstant operation-respecting summaries; all minimum closed native realizations of them; and all pairwise joint views. The growing-family theorems hold for every \(n\ge2\). Neither a syntax catalogue, a universal ranking of human aims, nor an empirical claim of faster human reading is needed for that result.

## 11. Reproduction and verification

The mathematical programs use Python 3.10 or newer and only the standard library. From the extracted directory:

```sh
python3 checker.py suite --work-dir verification
python3 control.py verification/control-evidence.json
python3 render.py --reports verification --out .
node check_interaction.js .
```

The first command regenerates native inputs, invokes the producer as a separate process, independently audits its outputs, and repeats each run with permuted native indices and new labels and operation names. It imports no producer functions. A single new input can be run and checked using:

```sh
python3 engine.py discover verification/V3.input.json example-output.json
python3 checker.py audit verification/V3.input.json example-output.json
```

The checker uses all set partitions for native sizes at most eight. For the sixteen-value group inputs, it first verifies a group operation, then enumerates all subsets and all normal-subgroup coset partitions. Generated closures are independently checked as intersections of all closed native subsets. It verifies all transversals, all minima, section equations, obstructions, restricted native tables, pairwise intersections and factor projections.

The completed suite passed **18 producer results**: seven principal subjects, two nongroup controls, and a renamed copy of each. The original runs check **10,323 transversal records** and **160,825 section-equation instances**; the renamed runs repeat those counts. Nongroup controls exercise nonassociative binary operations, conflicting native constants, unary operations, and ternary operations. `verification/verification.json` records the results.

`check_interaction.js` executes the HTML's actual inline JavaScript in a minimal DOM harness. It checked **75 views**, **855 minimum native choices**, and **2,920 native transitions**, the fresh calculations, and erasure when a summary no longer fits the budget. This checks interaction logic and arithmetic, not browser layout. `verification/interaction-verification.json` states that limit explicitly. The exact SVG was rendered to PNG and visually inspected. An optional `check_ui.py` is supplied for browser testing on a computer with Playwright and Chromium; it was not completed in this environment because the Chromium launcher had no browser binary.

### Relationship to the linked starting points

The [support/blocker workbench](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/tools/engines/subject_activities/README.md) declares explanation and deletion-blocker activities, while the [clarification workbench](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/main/tools/engines/design_clarifications/README.md) receives a completion-success task grammar. The present construction receives neither. Its added principle is stated in the first section; its equations, alternative constructions, and law-dependent failure are derived above.

## 12. Requirement closure

| Requirement | Resolution |
|---|---|
| Native subject, no supplied question predicates or desired correspondences | Finite native operation tables; generic operation-preservation equations derive quotients, realizations and factors |
| At least two materially different activities | Term evaluation into a class; construction of one native interpretation for all terms |
| Checkable reason to offer each | Minimum nonconstant retained state; existence or minimum cost of a reusable native construction |
| Actual figures and fresh native encounters | Interactive table, native action graph, fresh `011`/`101` calculation and three-step execution |
| Growing native class and proofs | \(V_n\) and \(C_n\) for every \(n\ge2\); finite-algebra correctness proofs |
| Fixed procedure, changed native law | Identical small quotient table; \(m=2\) versus \(m=2^n\) |
| New reader question | Exact additional native state and its compiled operation after coherent one-value-per-mark reuse fails |
| Cheap joint use where available | Annotated two-state table in \(V_n\); generated four-state joint reading on \(M\) |
| Incomparable purposes and needed information | Distinct native coordinate readings on \(M\); user chooses needed full reading or pays for their joint |
| Raw and symbolic baselines charged | Source/classifier lookups, search, certificates, public tables, output size and register state separated |
| Renaming | Transport proof plus permuted-index and renamed-symbol checks |
| Reproducible search and verification | Complete producer, independent checker, native inputs, output certificates, interaction checks and receipts |

No mathematical question stated in the request remains unresolved within this declared effective class and interest principle.
