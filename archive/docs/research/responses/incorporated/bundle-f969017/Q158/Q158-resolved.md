# Q158 resolved: derive native readings, retain the admissible alternatives

## Result and scope

The requested recovery is possible relative to explicit reading laws and permitted evidence. It does not require a supplied dictionary. In general its correct answer is a family of interpretations, together with the native statements and joint selections that are valid throughout that family. The interpretations need not be unique, invertible, or defined on every selection.

This document supplies three constructive results:

1. A finite interpretation and observation principle: enumerate an explicitly bounded interpretation language, retain entire admissible interpretations, compute their joint readings, and derive an allowed observation strategy or an indistinguishability certificate.
2. A structural recovery theorem for independently presented prerequisite systems and finite lattices. It derives the missing target tests, their native thresholds, the quotient of prerequisite records, the completed-selection sort, and every dictionary. The theorem characterizes exactly when the full reading exists. It also has a directional version with identified records.
3. The graph discriminator, including an explicit fixed target, all twelve dictionaries, the seven possible joint vertex readings, the effect of one triple test, complete finite reconstruction, and the distinction between a graph's isomorphism class and a usable dictionary for selected edges.

All proofs are below. The dependency-free Python program in this bundle executes the constructions, emits native evidence, and checks the examples. It does not claim to infer an author's intentions outside the declared laws or to implement an unbounded interpretation synthesizer.

## 1. What is input, and what is derived

A description supplies its own finite sorts, equality, relation tables and operation tables, or an explicitly bounded finite class of native models. Operation graphs can replace function tables. Its local names are identifiers. The same spelling on two sides is not an identity anchor.

The user also specifies:

- **The intended use:** which selections, constructions, predicates and joint readings must be usable, and the preservation laws they must satisfy.
- **Permitted evidence:** the native facts that may constrain a dictionary; any additional queries; and the meaning and grounding of each anchor.
- **The interpretation policy:** allowed derived sorts and formulas, direction, coverage, and whether a requested equality is native record identity or equality of a declared quotient.

An anchor is an actual assertion, such as “this source requirement is satisfied in that target state,” or “this point denotes that unordered adjacent vertex pair.” A suggested alignment chosen for convenience is an assumption, not new evidence about what the source author meant. A name with no shared referent is not an anchor.

The output derives the per-record dictionary and the formulas needed for subsequent native use. It also states the coverage of each interpretation. If a selection is undefined in one surviving interpretation, total transport of that selection is not established.

These distinctions prevent two invalid shortcuts: silently treating coincident names as evidence, and treating a successful alignment as evidence that competing alignments were intended less.

### 1.1 A general finite construction

Fix a finite effective grammar and explicit bounds. It may generate native sorts, finite products and disjoint unions, finite sets, definable subsets, and definable quotients. Bound syntax length, tuple arity and finite-set formation depth. Parameters must come from the declared parameter policy. For each candidate quotient, check equivalence; for each proposed operation or relation on it, check independence of representatives. Include any finite model-completion bounds in the input.

Enumerate all candidate dictionaries and maps generated within these bounds. Check the reading laws, permitted evidence, coverage and anchors on every applicable finite tuple. Retain the successful candidates as a set \(H\). A candidate includes the derived sorts and equality relations, not just a list of answers. Partial maps have an explicit undefined result. If nondeterministic readings are admitted, expand each interpretation into all compatible realizations of the entire new query tuple, retaining the assignments to every previously selected variable. In Section 2, an index h then includes that realization; r_h is a function. Never choose realizations separately for related coordinates.

**Finite recovery theorem.** This procedure terminates and returns exactly the admissible interpretations within the declared language and bounds. It decides whether there are none. For every finitely evaluable reader query, it computes exactly its possible answers and its universally warranted statements.

**Proof.** The bounds give finitely many syntax trees, finite derived domains, finite parameter assignments and finite maps or relation tables. Each validity check is a finite evaluation. Every returned candidate passed every required check. Every admissible candidate is enumerated and passes those checks. Evaluating the query on this complete finite set proves the answer claims. No argument identifies this bounded set with interpretations outside the language. □

This is an explicit exact-model-finding baseline. By itself it is not an efficiency advance. The structural theorem in Section 3 eliminates most of that search for a nontrivial unbounded family of finite inputs.

## 2. What all surviving interpretations warrant

For a selection \(s\), let \(r_h(s)\) be its typed native reading under \(h\in H\). Include an undefined marker if needed. Compare target identifiers using target equality; compare quotient values using the checked quotient equality. Do not compare differently typed values by their printed names.

For related selections \(s_1,\ldots,s_t\), retain

\[
\mathcal R_H(s_1,\ldots,s_t)
 =\{(r_h(s_1),\ldots,r_h(s_t)):h\in H\}.
\tag{1}
\]

Every coordinate in one tuple uses the **same** interpretation. This is essential. In general,

\[
\mathcal R_H(s,t)\ne
 \mathcal R_H(s)\times\mathcal R_H(t).
\]

A predicate of the joint answers is warranted exactly when it holds on every row of (1). A particular native value is forced exactly when all defined readings equal that value and none are undefined. For set-valued answers on a fixed target sort, certain membership is intersection and possible membership is union; these sets still do not replace the joint relation.

If \(H=\varnothing\), report inconsistent evidence or an unsupported reading. Do not report every statement as a usable consequence of an empty candidate set.

### 2.1 Reusing a fresh selection

A reusable result records:

- the source versions and the surviving interpretation identifiers;
- the selected native identifiers or terms;
- the derived native value for each surviving interpretation;
- the membership, incidence or operation facts that justify that value;
- any retained selection variables that a later query must use consistently.

The next query evaluates against that same surviving family and those retained variables. It must not choose a new dictionary independently. In the lattice construction the evidence is the full prerequisite-test vector and native joins and meets. In the graph construction it is the actual adjacent vertex pairs and their intersection vertex. Thus the result can be checked and used again without guessing what an intermediate Boolean answer referred to.

### 2.2 When an additional observation can resolve ambiguity

Let \(\mathcal O\) be a finite set of legally executable additional tests. A test has native arguments that can be selected without knowing the missing dictionary, an independently grounded meaning, a finite answer set, and a known cost. Let \(o(h)\) be the answer predicted by interpretation or source completion \(h\). A table of predictions is not itself evidence that a test is executable or meaningful.

For a requested reading \(v:H\to V\), define

\[
h\equiv_{\mathcal O} h'
\quad\Longleftrightarrow\quad
\forall o\in\mathcal O\;o(h)=o(h').
\tag{2}
\]

**Observation theorem.** The tests in \(\mathcal O\) can determine \(v\) in every admissible case if and only if \(v\) is constant on every class of (2).

**Proof.** If it is constant, ask all tests and identify the response class. If it is not, choose \(h,h'\) in one class with different readings. Any adaptive strategy receives the same response from both at its first query, therefore chooses the same next query and receives the same next response. Induction gives identical transcripts. It cannot decide their different readings. □

The procedure returns either a source-level test or strategy, or this pair of indistinguishable interpretations. To resolve a specific pair, any test with different predicted answers suffices. To resolve the entire reading with one test, every answer class of that test must be homogeneous for \(v\). Merely splitting some candidates is not sufficient.

For positive test costs, an exact minimum worst-case cost is obtained by dynamic programming over candidate subsets:

\[
 C(S)=
 \begin{cases}
 0,&v\text{ is constant on }S,\\
 \min_o\bigl(c(o)+\max_{a:S_{o,a}\ne\varnothing}C(S_{o,a})\bigr),
    &\text{otherwise},
 \end{cases}
\tag{3}
\]

where \(S_{o,a}=\{h\in S:o(h)=a\}\). Only tests that split \(S\) are considered. If none can lead to homogeneous classes, the cost is infinite. Each recursive branch has fewer candidates, so the recurrence terminates. Any uninformative first test can be deleted at positive saved cost. For an informative first test o, induction on the smaller response subsets gives the minimum possible cost of every correct continuation; minimizing over first tests therefore proves optimality of (3), not merely termination. Asking a test again is unnecessary because its answer is already fixed on the current branch. Each path uses at most min(|O|, |H|−1) tests. The program implements this recurrence with exact rational costs.

**Boundary for fully known sources.** With the reading policy and permitted evidence held fixed, if both native structures are fixed and fully known, a native-only query with fixed native arguments has the same answer under all dictionaries. It cannot distinguish a pure dictionary permutation. A resolving observation must reveal a previously unavailable native fact about the source, or establish a new independently grounded cross-source anchor. Testing whether the target integer 2 is even does not identify which source prerequisite denotes its corresponding test. Adding a preservation requirement for an already known relation changes the semantic policy; it is not a newly informative query of the unchanged native table.

## 3. Structural theorem: prerequisites and lattice states

This family has different native kinds and independently supplied descriptions. The prerequisite source does not name lattice states. The state source does not name prerequisite records.

### 3.1 Inputs and intended reading

The first source is a finite set \(A\) of records with a preorder \(\preceq\). The meaning of \(a\preceq b\) is “completing \(b\) requires completing \(a\).” A finite prerequisite-arc presentation denotes its reflexive transitive closure. Mutual prerequisite relations are permitted.

The second source is a finite bounded lattice

\[
L=(L,\wedge,\vee,0,1)
\]

specified by its native identifiers and operation tables. For clarity, this notation describes one proposed assignment of the native operation and constant roles; the raw input need not supply that assignment, as Section 3.1.1 explains. The validity of the proposed lattice tables is checked. Distributivity is **not** an assumed input property.

The intended reading is an unknown Boolean predicate

\[
R:A\times L\longrightarrow\{0,1\},
\]

where \(R(a,x)\) says that state \(x\) satisfies prerequisite record \(a\). The following laws are supplied as the meaning of this reading; none of the individual values of \(R\) are supplied except explicit anchors:

\[
\begin{aligned}
 R(a,0)&=0,&R(a,1)&=1, \tag{B}\\
 R(a,x\wedge y)&=R(a,x)\land R(a,y), \tag{M}\\
 R(a,x\vee y)&=R(a,x)\lor R(a,y), \tag{J}\\
 a\preceq b
 &\Longleftrightarrow
 \forall x\in L\;(R(b,x)\Rightarrow R(a,x)), \tag{E}\\
 x\ne y
 &\Longrightarrow
 \exists a\in A\;R(a,x)\ne R(a,y). \tag{S}
\end{aligned}
\]

These are substantial semantic assumptions. In particular, (J) rules out a requirement that can be satisfied only by combining two states that separately fail it. Law (E) requires exact prerequisite entailment, and (S) requires that the requirements distinguish every pair of native states. The algorithm does not infer that these are the author's desired laws.

What is withheld is the table \(R\), any identification of source records with target states or target predicates, the target's distinguished derived elements, the completed-selection sort, and the selection dictionary.

### 3.1.1 Deriving the operation roles as well

The most general implemented input names native binary operations arbitrarily and gives their tables, together with named native constants. It does not designate meet, join, false or true roles. Enumerate ordered choices of two distinct operation names and two distinct constant names. For each choice, check the bounded-lattice laws and run the theorem below. Retain every successful role assignment and every satisfaction dictionary under it. Thus the role dictionary is also output.

With two operation names and two constant names, there are four role assignments to check. The search language here allows these native operations directly; it does not silently search arbitrary composite operations. A broader bounded operation-expression language can be handled by Section 1.1 at its stated cost.

For the divisor example, call the two native operation tables `amber` and `indigo` and the native constants `tau` and `upsilon`. Their independently supplied values happen to be the gcd table, the lcm table, state 1 and state 36. Their names do not specify their reading roles. Both lattice orientations pass the native laws. Before any cross-source evidence, the two prerequisite-chain assignments for each orientation give four dictionaries. The joint readings of the selections S,T from Section 4 are

\[
(12,18),\ (18,12),\ (2,3),\ (3,2).
\]

An independently grounded observation that native state 1 satisfies no source prerequisite rejects the reversed orientation. The two ordinary-orientation dictionaries remain. The additional observation R(a0,2)=true then leaves one. In the raw input format the first observation is an exact empty readout, expanded to explicit false satisfaction anchors for all source records. It is a supplied semantic observation, not a fact inferred from the numeral `1`.

The oriented format is a convenience for an already specified orientation. The raw format and its transcript demonstrate that the operation-role dictionary can instead be withheld, searched, and constrained by separately priced evidence. No use of a shared command-name vocabulary is necessary.

### 3.2 The exact characterization

Define the source equivalence

\[
a\sim b\quad\Longleftrightarrow\quad
 a\preceq b\text{ and }b\preceq a,
\]

and let \(P=A/{\sim}\), ordered by the induced prerequisite order. Distinct stored records may have the same class. This equality is not native record identity.

A native state \(j\ne0\) is **join-prime** if

\[
j\le x\vee y\quad\Longrightarrow\quad
j\le x\text{ or }j\le y.
\tag{4}
\]

The order \(x\le y\) is computed from \(x\wedge y=x\). Let \(\operatorname{Pr}(L)\) be all such states, with the induced order. A state \(j\ne0\) is join-irreducible if \(j=x\vee y\) implies \(j=x\) or \(j=y\); write \(J(L)\) for these states.

**Native reading theorem.** A predicate satisfying (B)–(S) exists if and only if \(L\) is distributive and

\[
P\cong J(L).
\tag{5}
\]

In that case \(J(L)=\operatorname{Pr}(L)\), and **every** admissible reading is uniquely of the form

\[
R_\theta(a,x)=[\theta([a])\le x]
\tag{6}
\]

for an order isomorphism \(\theta:P\to J(L)\). Anchors filter this entire family using their actual Boolean values.

For every downward-closed subset \(U\subseteq P\), the recovered native state and its inverse reading are

\[
\alpha_\theta(U)=\bigvee_{p\in U}\theta(p),
\qquad
\gamma_\theta(x)=\{p\in P:\theta(p)\le x\}.
\tag{7}
\]

The empty join is \(0\). These functions are inverse order isomorphisms. They preserve union/join and intersection/meet. No completed-subset sort or dictionary (7) is an input table.

This uses the finite lattice phenomenon underlying Birkhoff's theorem [1,2]. The derivation below proves the stronger statement needed here: the supplied reading laws force exactly this native dictionary family.

### 3.3 Proof, including derivation of the missing dictionary

Fix a prerequisite \(a\). Its true states

\[
F_a=\{x\in L:R(a,x)=1\}
\]

form a nonempty set, because \(1\in F_a\). By (M) they are closed under finite meets. They are upward closed: if \(x\le y\), then \(x=x\wedge y\), so \(R(a,x)=1\) forces \(R(a,y)=1\). Therefore

\[
j_a=\bigwedge F_a
\]

is itself in \(F_a\) and

\[
R(a,x)=1\quad\Longleftrightarrow\quad j_a\le x.
\tag{8}
\]

Law (B) gives \(j_a\ne0\). Law (J), applied to (8), says exactly that \(j_a\) satisfies (4). Thus the unknown Boolean predicate is forced to be a native threshold test; this is where the missing target interpretation is derived.

Law (E) now becomes

\[
a\preceq b\quad\Longleftrightarrow\quad j_a\le j_b.
\tag{9}
\]

For the nontrivial direction from entailment to order, evaluate the implication at the native state \(j_b\). Consequently \(j_a=j_b\) exactly when \(a\sim b\), and the thresholds define an order embedding \(\theta:P\to\operatorname{Pr}(L)\).

For any \(x\in L\), put

\[
s_x=\bigvee\{\theta(p):\theta(p)\le x\}.
\]

Then \(s_x\le x\). Every prerequisite true at \(x\) is true at \(s_x\), because its threshold participates in that join. Every prerequisite true at \(s_x\) is true at \(x\), because \(s_x\le x\). By (S),

\[
s_x=x.
\tag{10}
\]

Let \(U\subseteq P\) be downward closed. For \(r\in P\), finite join-primality gives

\[
\begin{aligned}
\theta(r)\le\alpha_\theta(U)
&\Longleftrightarrow
 \exists p\in U\;\theta(r)\le\theta(p)\\
&\Longleftrightarrow
 \exists p\in U\;r\le p\\
&\Longleftrightarrow r\in U.
\end{aligned}
\tag{11}
\]

For \(U=\varnothing\), both sides are false because \(\theta(r)\ne0\). Equations (10) and (11) prove that the functions in (7) are inverse.

The downward-closed subsets of a poset are closed under union and intersection, which distribute over one another. Hence \(L\) is distributive. Their nonempty join-irreducible subsets are exactly the principal subsets \(\downarrow p\): a principal subset cannot be a union of two proper downward-closed subsets, and every downward-closed subset is the finite union of its principal subsets. Under (7), \(\downarrow p\) maps to \(\theta(p)\). Thus the image is precisely \(J(L)\).

Conversely, in a finite distributive lattice every nonzero join-irreducible is join-prime: if \(j\le x\vee y\), then

\[
j=j\wedge(x\vee y)=(j\wedge x)\vee(j\wedge y),
\]

so irreducibility gives \(j\le x\) or \(j\le y\). Every element of a finite lattice is the join of its nonzero join-irreducibles below it, by induction: an element that is neither zero nor irreducible splits as a join of two strictly smaller elements. Therefore all the tests \([j\le-]\) distinguish the states. An order isomorphism in (5), substituted into (6), satisfies all five laws. Formula (8) makes the threshold unique. This proves completeness of the family. □

The empty case is included: if \(A=\varnothing\), law (S) forces \(L\) to have one state, and the empty dictionary is the unique reading. If \(L\) has one state and \(A\ne\varnothing\), (B) is inconsistent.

### 3.4 Inspectable structural algorithm

1. Compute the source preorder and its mutual-prerequisite quotient \(P\).
2. Validate the bounded lattice tables; compute \(\le\) from the meet table.
3. Compute every nonzero join-prime by (4). This derives the possible Boolean tests directly from native operations.
4. Check whether these tests distinguish all native states. If not, return two distinct states with identical complete prime-test vectors. No subfamily can satisfy (S).
5. Search all order isomorphisms \(P\to\operatorname{Pr}(L)\). Filter them by anchors. This is the remaining unknown assignment, not an input dictionary.
6. For a raw selection of source records, take its prerequisite closure, pass to classes, evaluate (7), and return the full native satisfaction vector. For related selections, use the same isomorphism and return their joint native values.

A raw selection \(S\) need not already be complete. Its denotation is \(\downarrow\{[a]:a\in S\}\). Distinct raw selections can denote the same completed state. The reader reports that equality explicitly; it does not claim to recover which raw selection was originally written.

The implementation also has an independent small-input model finder. It enumerates all bounded Boolean functions on the native state table, checks (M) and (J) directly, and then checks prerequisite assignments, (E), (S) and anchors. Comparing its results with the structural procedure verifies that the derived threshold sort has not silently discarded alternative readings.

### 3.5 A common inferential step on the entire family

For downward-closed \(U,V\), every surviving interpretation satisfies

\[
\begin{aligned}
\alpha_\theta(U\cup V)
 &=\alpha_\theta(U)\vee\alpha_\theta(V),\\
\alpha_\theta(U\cap V)
 &=\alpha_\theta(U)\wedge\alpha_\theta(V).
\end{aligned}
\tag{12}
\]

For raw selections, use intersections of their **closures** in the second equation. In general closure of an intersection of raw selections is smaller.

There is also a local construction step. If \(p\notin U\) and every \(q<p\) belongs to \(U\), then \(U\cup\{p\}\) is downward closed and

\[
\alpha_\theta(U)\lessdot
\alpha_\theta(U\cup\{p\}),
\tag{13}
\]

where \(x\lessdot y\) means \(x<y\) with no native state strictly between them. Indeed, there is no subset strictly between \(U\) and \(U\cup\{p\}\), and (7) is an order isomorphism. Conversely, if a downward-closed set strictly extends another by more than one element, adjoining a minimal new element gives an intermediate downward-closed set; hence every cover has this form.

A prerequisite diagram can therefore certify an elementary state transition, a merge, a common prerequisite state, and the inference

\[
R(a,x\vee y)\Longrightarrow R(a,x)\lor R(a,y)
\]

in every independently presented target accepted by the theorem. These are uniform proofs for arbitrarily large finite inputs, not claims extrapolated from sample answer lists.

### 3.6 Directional, partial, and identifying interpretations

Dropping (E) and (S), and requiring only that prerequisite implication be respected, changes the admissible class. It must be declared as a different reading policy.

For a finite poset \(Q\) and a finite bounded lattice \(L\), all bounded lattice homomorphisms

\[
\gamma:L\longrightarrow\operatorname{Down}(Q)
\]

are exactly

\[
\gamma_f(x)=\{q:f(q)\le x\}
\tag{14}
\]

for monotone maps \(f:Q\to\operatorname{Pr}(L)\). Define

\[
\alpha_f(U)=\bigvee_{q\in U}f(q).
\]

Then

\[
\alpha_f(U)\le x\quad\Longleftrightarrow\quad U\subseteq\gamma_f(x).
\tag{15}
\]

**Proof.** Evaluate a proposed \(\gamma\) at each requirement \(q\). Membership in \(\gamma(-)\) is a bounded Boolean lattice homomorphism, so the threshold proof (8) gives a unique \(f(q)\in\operatorname{Pr}(L)\). Downward closure of every \(\gamma(x)\) forces monotonicity, by evaluation at \(f(r)\) whenever \(q\le r\). Conversely monotonicity makes (14) downward closed, and primality and threshold order give both operation laws. Finally, a finite join is below \(x\) exactly when each of its joinands is below \(x\), proving (15). □

Thus \(\alpha_f\) is a left adjoint to \(\gamma_f\); it preserves unions, but need not preserve intersections or be invertible. For two incomparable source requirements \(q,r\) and the two-state lattice \(\{0,1\}\), the only choice is \(f(q)=f(r)=1\). Then

\[
\alpha_f(\{q\})\wedge\alpha_f(\{r\})=1,
\qquad
\alpha_f(\{q\}\cap\{r\})=0.
\]

This is a concrete, correct one-way reading that identifies two distinct requirements and refuses an invalid joint inference. The directional mode in the program implements this finite monotone-map search.

A partial reading is obtained by declaring a source domain \(Q\), validating the restricted policy there, and reporting selections outside the domain as undefined. If completing a selected requirement needs prerequisites outside that domain, either include them in the domain or report that this completion is not covered. A successful partial reading does not certify the whole source.

## 4. Reproducible prerequisite reader

Supply four source records with just two prerequisite arcs:

\[
a_0\prec a_1,\qquad b_0\prec b_1.
\]

Independently supply target native states

\[
1,2,3,4,6,9,12,18,36
\]

with meet = gcd, join = lcm, bottom = 1 and top = 36. The program receives their operation tables. It never uses a supplied task-to-prime assignment or prime factorization to recover the dictionary.

The structural algorithm derives the native threshold states

\[
\operatorname{Pr}(L)=\{2,3,4,9\},
\]

with order \(2<4\) and \(3<9\), and exactly these two dictionaries:

| Source record | Dictionary 0 | Dictionary 1 |
|---|---:|---:|
| \(a_0\) | 2 | 3 |
| \(a_1\) | 4 | 9 |
| \(b_0\) | 3 | 2 |
| \(b_1\) | 9 | 4 |

The native threshold means divisibility. For example, the first dictionary yields \(R(a_1,x)=[4\mid x]\); this is an output of table inspection, not an input association.

Choose fresh raw selections

\[
S=\{a_1,b_0\},\qquad T=\{a_0,b_1\}.
\]

Their completed sets are \(\{a_0,a_1,b_0\}\) and \(\{a_0,b_0,b_1\}\). The joint native answers are precisely

\[
\{(12,18),(18,12)\}.
\]

Each separate answer set is \(\{12,18\}\), but \((12,12)\) and \((18,18)\) are impossible. Every dictionary warrants

\[
\gcd(\alpha(S),\alpha(T))=6,
\qquad
\operatorname{lcm}(\alpha(S),\alpha(T))=36.
\]

The sources alone do not decide which coordinate is 12. No additional native-only operation-table query can select a dictionary, since both dictionaries use exactly those known tables.

Now supply an explicitly new semantic anchor:

> Requirement \(a_0\) is satisfied in target state 2.

Its predicted truth values are 1 and 0 in the two dictionaries. It retains dictionary 0. This is one grounded Boolean observation after its arguments are named; it is not inferred by the engine.

With that same dictionary retained, select a new raw set \(U=\{b_1\}\). The reader returns native state 9, completed source records \(\{b_0,b_1\}\), and the satisfaction vector

\[
(R(a_0,9),R(a_1,9),R(b_0,9),R(b_1,9))=(0,0,1,1).
\]

Alongside the earlier selection \(S\), it returns gcd(12,9) = 3 and lcm(12,9) = 36. The common prerequisite is \(b_0\), whose native threshold is 3. The same compiled dictionary supplies all of this evidence.

### 4.1 Changed source: separate answers survive, the joint reading fails

Use two **distinct stored selection records** \(X,Y\). Initially their membership lists are

\[
X=\{a_0,a_1\},\qquad Y=\{b_0,b_1\}.
\]

Their separate possible native answers are both \(\{4,9\}\), but their joint answers are \((4,9)\) and \((9,4)\). Hence their meet is always 1 and their join is always 36.

Change only the membership list attached to \(Y\), making it \(\{a_0,a_1\}\). Keep its stored identifier distinct from \(X\)'s. Both separate answer sets remain exactly \(\{4,9\}\). The joint answers are now \((4,4)\) and \((9,9)\), so neither the previous meet nor the previous join statement survives. Distinct selection records now denote the same completed subset; the reader must preserve that semantic equality.

This effect does not require two equal subset denotations. With four incomparable prerequisites and the divisor lattice of 210, each two-prerequisite selection can denote any of the six two-prime products. Two disjoint two-prerequisite selections always have gcd 1. Change one selection so the two subsets intersect in exactly one prerequisite. Their separate possible answer sets are unchanged, but their gcd is now always a prime and never 1. The program checks this stronger variant as well.

### 4.2 Harmless re-encoding

Let \(\rho:L\to L'\) be a bijection transporting both native operation tables and the constants, and let \(\sigma\) rename source records while transporting prerequisite arcs and anchors. Then

\[
\theta\longmapsto\rho\circ\theta\circ\bar\sigma^{-1}
\]

is a bijection between the admissible dictionary families. Equations (6) and (7) commute with these bijections because threshold order and finite joins do. Thus returned native values change by \(\rho\), and translating them back gives the same answers.

Duplicating a source record and declaring mutual prerequisite relations also leaves completed-state answers unchanged: the two distinct records have the same class in \(P\). It would not be harmless for a different reading that required their literal stored identities to remain distinct.

## 5. The graph discriminator

### 5.1 Exact evidence and a fixed target

The source diagram has three points \(a,b,c\). The only initial observations are the three Boolean pair tests

\[
M(a,b)=M(a,c)=M(b,c)=1.
\]

Their meaning is that the corresponding distinct native edges have a common endpoint. The hidden source is a finite simple graph. The initial interface does not return endpoint identifiers with observable equality; that stronger interface would already expose triple concurrence.

To make both descriptions precise while keeping alternative target readings, use one fixed target with native vertex identifiers

\[
V=\{s,l_1,l_2,l_3,x,y,z\}
\]

and adjacency pairs

\[
\{s,l_1\},\{s,l_2\},\{s,l_3\},
\{x,y\},\{x,z\},\{y,z\}.
\]

Its complete native adjacency table is known. The target consists of a star and a disjoint triangle. The source is permitted to interpret into either three-edge subgraph; full coverage of the target is not required. No cross-source names are anchored.

Construct the target derived sort

\[
D_V=\{(u,v):\operatorname{Adj}(u,v)\}/
\sim,
\tag{16}
\]

where (u,v) is equivalent to (u′,v′) exactly when either u=u′ and v=v′, or u=v′ and v=u′. There are twelve ordered records and six quotient values. A point dictionary is an injection \(f:\{a,b,c\}\to D_V\) preserving and reflecting the observed pair relation. This derives adjacent-pair values from the native vertex sort; no target edge table or per-point dictionary is supplied.

There are exactly twelve such dictionaries: the six bijections to the star's edges and the six bijections to the triangle's edges. Mixed choices fail a pair test because the two target subgraphs have disjoint vertex sets. The program checks all 120 injections before this filtering.

The fixed target's own triple facts are already known. A later observation is about the original source's selected edges, and restricts which known target facts can correctly interpret them. It is not an attempt to discover a hidden fact in that already specified target.

### 5.2 What can be selected before the extra test

For each admissible dictionary and each pair of distinct source points, set

\[
m_f(p,q)=\text{the unique vertex of }f(p)\cap f(q).
\]

Uniqueness holds because two distinct two-element subsets in a simple graph cannot have two common vertices.

For the selection \((a,b)\), the possible native vertices are \(s,x,y,z\), and no one literal vertex is forced. The complete joint relation is

\[
\begin{aligned}
\{(m_f(a,b),m_f(a,c),m_f(b,c)):f\}
=\{(s,s,s)\}\cup\operatorname{Perm}(x,y,z).
\end{aligned}
\tag{17}
\]

It has seven tuples. Its three marginal sets would allow 64 combinations if multiplied independently; 57 of those are spurious.

Every surviving dictionary warrants:

- each selected pair has a unique native common endpoint;
- the three pair witnesses are either all equal or all distinct;
- exactly two equal witnesses and a third different witness is impossible.

It warrants neither “all equal” nor “all distinct.” A single source point can be read as a target adjacent vertex pair, but not as one uniquely distinguished endpoint of that pair.

To use a reading again, retain the dictionary or its joint constraints. If \(m(a,b)=s\) is retained as a target reading, then \(m(a,c)=s\). If \(m(a,b)=x\), the second value is \(y\) or \(z\). The marginal set \(\{s,x,y,z\}\) alone cannot support this use.

### 5.3 Exactly what one triple test resolves

Permit one source-native observation

\[
T(a,b,c)=[\exists v\;I(v,a)\land I(v,b)\land I(v,c)].
\tag{18}
\]

The test's arguments are the three original edge identifiers, so it can be posed without a target dictionary. Its meaning explicitly requires the **same** vertex in all three incidences.

| Observed bit | Dictionaries retained | Joint vertex readings | Remaining freedom |
|---|---:|---|---|
| 1 | 6 | Only \((s,s,s)\) | Permute the three star edges/leaf roles |
| 0 | 6 | The six permutations of \((x,y,z)\) | Permute the three triangle edges/vertex roles |

The test resolves the equality pattern of the three pair witnesses. It does not choose the remaining point-to-edge dictionary. In either case, a point has three possible edge values, and two distinct points have six ordered joint edge values, not nine.

For these distinct pairwise-adjacent edges,

\[
T(a,b,c)\quad\Longleftrightarrow\quad m(a,b)=m(a,c).
\tag{19}
\]

If the two pair witnesses equal \(v\), then \(v\) is incident with all three edges. Conversely a common endpoint must be the unique endpoint of each pair intersection. Thus the new source-level distinction is derived from the particular equality disagreement in (17).

### 5.4 Why the root alternatives are precisely star and triangle

Write two adjacent distinct edges as \(a=\{u,v\}\) and \(b=\{u,w\}\), with three distinct vertices. The third edge meets both. If it uses \(u\), the three are concurrent. Otherwise it must be \(\{v,w\}\), and they form a triangle.

If these are all the source edges and isolated vertices are excluded, this proves there are exactly two root isomorphism classes. If additional source edges are allowed, the assertion describes the selected three-edge subgraph. If isolated vertices are allowed, their number and identifiers are unrecoverable from this edge view.

Changing the native source from star to triangle preserves all three separate pair readings, including existence and uniqueness of each pair endpoint. It falsifies the proposed joint equality of those endpoints. The triple test detects this change.

### 5.5 Constructing all finite roots, including the missing equality

For an arbitrary finite pair view \(H=(E,M)\), with a simple hidden graph and no isolated hidden vertices, enumerate partitions \(\Pi\) of the adjacency-pair set \(M\). For a block \(B\), let \(S_B\subseteq E\) be the edge identifiers mentioned by its pairs. Accept the partition exactly when

\[
B=\binom{S_B}{2}
\quad\text{for every block, and each }e\in E
\text{ belongs to at most two }S_B.
\tag{20}
\]

Create a native-vertex role for each block. If edge identifier \(e\) belongs to \(k\) such blocks, add \(2-k\) fresh degree-one endpoint roles for that edge. Connect its two roles.

**Proof of completeness.** Any simple root gives one block for all pairs of edges incident with each vertex of degree at least two. Distinct such vertices cannot account for the same adjacent edge pair, since two distinct simple edges have at most one common endpoint. These blocks partition \(M\), satisfy (20), and each edge uses at most its two endpoints. Conversely, an accepted partition produces exactly the specified adjacent pairs. Two different reconstructed edges cannot have the same two endpoint roles: their pair would then belong to two blocks. Thus the reconstruction is simple. Vertices of degree one are the required new roles, and the no-isolates hypothesis accounts for every remaining vertex. □

For \(H=K_3\), the one-block partition gives a star and the three-singleton partition gives a triangle. The previously missing native equality is exactly the partition of the three pair records. Restricting the search to maximal cliques would wrongly delete the triangle reading.

This is the clique-partition reconstruction baseline [3]. It is useful here because it exposes the equality to be learned, rather than merely naming an unlabelled root.

If **all** triple concurrence tests are allowed, form a record \(\{e,f\}\) for each adjacent pair, and for every true triple identify its three pair records. Take the equivalence closure. Its classes are exactly the native vertices of degree at least two: identifications only equate records for the same endpoint, and all pairs of edges at a vertex are connected through such true triples. Two intersecting edge-pair records link through their three-edge union; two disjoint pair records {e,f} and {g,h} link through {e,g}. Degree-two vertices give singleton classes. Add the missing degree-one roles as above. This obtains the endpoint equality without partition search. It uses at most \(\binom{|E|}{3}\) triple queries. One test suffices for the three-point discriminator; it need not settle independent ambiguities in a larger graph.

### 5.6 Root uniqueness is weaker than a selected dictionary

Even an isomorphism class of roots does not suffice. In \(K_4\), send an edge to its complementary two-element vertex subset:

\[
\{i,j\}\longmapsto\{1,2,3,4\}\setminus\{i,j\}.
\]

For two distinct two-element subsets, intersection is nonempty exactly when the complements intersect. Hence this map preserves all pairwise edge readings. But it sends the concurrent triple \(12,13,14\) to the nonconcurrent triangle \(34,24,23\). No vertex permutation induces it. A triple observation rejects that proposed native incidence interpretation.

This is why graph reconstruction up to isomorphism and a usable interpretation of a fixed selection are different claims. The strong-isomorphism distinction is also documented in [3, Section 3.3].

A harmless vertex renaming \(\rho\), in contrast, induces \([u,v]\mapsto[\rho(u),\rho(v)]\) and a bijection \(f\mapsto\rho_*\circ f\) on admissible dictionaries. Then \(m_{\rho_*\circ f}=\rho\circ m_f\). Native incidence and witness equality survive exactly.

## 6. Costs, author contribution, and limits

### 6.1 Costs that cannot be hidden in the dictionary

For the generic bounded construction, let \(D\) bound evaluated derived-domain size. A free Boolean relation of arity \(k\) has \(2^{D^k}\) possible tables; a partial function between two \(D\)-element sorts has \((D+1)^D\) possible tables; an equivalence relation has at most \(D^D\) possibilities. Unrestricted finite-set formation repeatedly exponentiates domain size. Syntax bounds and finite evaluation do not make this cheap. Enumerating every answer also costs at least its output length.

For the structural prerequisite construction, let \(r=|A|\), \(N=|L|\), and \(n=|P|\). With explicit tables and constant-time indexed lookups:

| Work | Conservative bound |
|---|---:|
| Prerequisite closure | \(O(r^3)\) |
| Lattice-law validation | \(O(N^3)\) |
| Compute all prime thresholds | \(O(N^3)\) |
| Check threshold separation | \(O(N^3)\) |
| Test all candidate order isomorphisms, before anchors | \(O(n!\,n^2)\), after checking equal sizes |
| Check anchors on \(w\) retained candidates | \(O(wk)\) for \(k\) anchors |
| One raw-selection closure | \(O(r^2)\) using the reachability table |
| Its native state under one dictionary | \(O(n)\) table joins |
| Full satisfaction vector for that state | \(O(r)\) threshold comparisons |
| Extra explicit least-upper-bound and prerequisite-path certificate | \(O(Nr+r^2)\) per selection, including the corresponding output |
| List all dictionaries | \(\Omega(wn)\) output |

The implementation can inspect native equalities and tables in these bounds; the optional independent Boolean model finder has an exponential \(2^N\) test search. The directional search has at most \(|\operatorname{Pr}(L)|^n\) assignments before monotonicity and anchor filtering. The structural method derives thresholds before assignment search; it does not claim to remove all isomorphism or symmetry costs.

For a graph view with \(q=|M|\), the direct root search enumerates \(\operatorname{Bell}(q)\le q^q\) partitions for \(q\ge1\), followed by polynomial checks. The empty set has one partition. For \(m\) source points and \(d\) derived target edges, direct injective matching examines at most \(d!/(d-m)!\) assignments when \(m\le d\). In the discriminator this is 120, of which twelve survive.

For the observation theorem with \(h\) candidates and \(t\) finite tests, response vectors and pair obstructions can be computed directly in \(O(h^2t)\). After constructing predictions, dynamic programming for (3) considers at most \(2^h\) candidate subsets and uses \(O(th2^h)\) dictionary operations. Exact rational-arithmetic bit costs and generating native predictions are additional. A binary query of a named triple supplies one bit. The addresses of its selected records, source access, and the cost of performing the native incidence test are separate from that bit count.

### 6.2 Exactly what the author supplies

The author supplies native tables or evaluators; the reading laws and interpretation bounds; the admissible direction and equality policy; actual anchor assertions; and any additional native observations. For the positive lattice family, the author supplies (B)–(S) and either a stated operation orientation or the raw operations for role search, not \(J(L)\), the threshold assignment, the completed-selection sort, or the formulas (6)–(7). Those are derived.

The schema selecting (B)–(S) is a fixed semantic contribution, not a negligible discovery by the program. In the raw-operation format, role search additionally checks at most k(k−1)c(c−1) assignments for k native operation names and c native constant names; the two-operation/two-constant fixture checks four. An exact empty-readout observation is supplied as r satisfaction bits. In this four-dictionary fixture its two possible predicted vectors are all false and all true, so it distinguishes one bit of orientation uncertainty. The later single satisfaction anchor distinguishes the remaining chain swap. Explicit lattice tables require \(\Theta(N^2\log N)\) bits for their indexed operation entries, plus identifiers; a full prerequisite relation uses \(r^2\) Boolean entries. An anchor needs its two identifiers and a truth value. Materializing all completed subsets can have exponential size; the reader does not do that to answer a single raw selection.

No count above is a measured human reading-time claim. The reader transcript is reproducible mathematical and computational evidence.

### 6.3 Failure boundaries

- With no declared reading policy, there is no fact of the native tables that selects an author's unstated intention. The two native dictionaries in Section 4 have identical input evidence and disagree on a particular target state. Any input-only deterministic rule returns the same choice in either possible intended use, so it cannot guarantee both. Returning the full family is the justified answer.
- Changing the permitted laws changes that family. In particular, a directional reading does not inherit all the joint inferences of a faithful reading.
- Full lattice recovery fails exactly as characterized by the theorem: failure of distributivity, nonisomorphic prerequisite/test posets, or inconsistent anchors. A nonseparating prime-test vector gives a concrete native obstruction.
- A bounded interpretation search is complete only within its stated language and bounds. Removing the bounds gives an enumeration, not an asserted terminating decision procedure.
- Native identifier symmetry cannot be removed by arbitrary sorting. Sorting may order a report; it cannot certify an intended dictionary.
- Missing native equality information cannot be manufactured from pairwise Boolean agreement. Conversely, equality-bearing witness handles are stronger evidence than Boolean existence tests.
- The graph results assume simple graphs. Parallel edges invalidate uniqueness of pair endpoints; loops change the endpoint model. Unseen isolated vertices require independent evidence.
- A source change requires checking its new native facts and retained anchors. A bijective re-encoding transports them and preserves the proven readings; it is not a substantive source change.

## 7. Comparison with the stated baselines

| Baseline | What it gives | What this resolution additionally establishes |
|---|---|---|
| A supplied dictionary | One proposed native reading that can be checked | Thresholds, quotient classes and dictionaries are derived; all admissible alternatives are retained |
| Isomorphism of finite structures | A matching after both signatures and compared sorts are fixed | Native sorts can differ in cardinality and meaning: four prerequisite records versus nine states; the test sort is derived before isomorphism search |
| Exact symbolic model finding | A satisfying interpretation, or all models if exhaustively requested | The general benchmark is the same finite problem; the structural theorem replaces Boolean-table search with native thresholds and order matching, with a completeness proof |
| Quotient of a supplied common vocabulary | Identifications compatible with already paired commands or facts | The cross-sort reading and needed tests are not supplied as a common command dictionary; the native laws force them |
| Standard line-graph reconstruction | Roots of an edge-adjacency view | The construction retains selected-edge dictionaries and native witness equality; the \(K_4\) example shows why a root isomorphism class alone does not settle them |

The linked project implementations were inspected at commit `7b980d0`:

- `shared_command_views` explicitly requires the same command names on both sides and derives common command-respecting quotients [4].
- `natural_correspondences` searches within supplied constructor expressions and collision laws, including naturality through label maps [5].
- `proof_transfer` derives native bindings and proof obligations within a supplied fact-and-law interface [6].

The present construction supplies a different missing stage: derive an admissible native test sort and the whole interpretation family from independent native structures and explicit reading laws. It makes no claim that these existing tools already provide that stage or that this method subsumes every feature of them.

## 8. Requirement closure

| Request | Resolution |
|---|---|
| Native operations, reading, anchors, allowed evidence | Sections 1, 3.1 and 5.1 specify them explicitly |
| Withhold sort translation, derived values and dictionary | Operation roles searched in Section 3.1.1; native values derived by (8), (9), (11), and (16); input fixtures have no cross-source assignment |
| Explicit hypotheses and arbitrary-pair boundary | Sections 1.1, 3.2, 5.4 and 6.3 |
| Constructive family of interpretations | Finite recovery theorem; structural algorithm; complete graph partition search |
| What all interpretations warrant and what changes | Equation (1), the two-state-pair reader, and seven graph joint tuples |
| Resolving source-level distinction when possible | Observation theorem, exact adaptive plan, and triple test (19); pure dictionary symmetry correctly needs a new grounded anchor |
| Partial, directional, identifying readings | Sections 2 and 3.6; source preorder quotient; explicit directional counterexample |
| Fresh selection and related selection with native evidence | Section 4 and program certificates |
| Positive family beyond line graphs | Entire prerequisite/lattice theorem and inferential steps (12)–(13) |
| Changed source with separate readings preserved | Sections 4.1 and 5.4 |
| Harmless re-encoding | Sections 4.2 and 5.6 |
| Search and supplied information priced | Section 6 |
| Baseline comparisons | Section 7 |
| Inspectable construction and reproducible transcript | Executable package, literal input fixtures, generated certificates and reader transcript |

The requirements are settled within the stated hypotheses. Residual ambiguity is an explicit result with witnesses, not an omitted dictionary that a person must finish.

## 9. Executed verification and reproduction

The complete bundle uses Python 3.10 or later and only its standard library. From the extracted `q158_resolution` directory, run:

```bash
python3 run_q158.py verify --out artifacts/verification.json
python3 run_q158.py demo --out artifacts
python3 run_q158.py check examples/graph.json artifacts/graph_certificate.json
python3 run_q158.py check examples/lattice.json artifacts/lattice_certificate.json
python3 run_q158.py check examples/lattice_unoriented.json artifacts/unoriented_certificate.json
```

These commands were executed successfully. The generated reader transcript and all certificates are included.

| Validation | Executed result |
|---|---:|
| Every labelled simple graph on zero through four vertices | 76 native inputs |
| Returned graph roots checked against their pair tables | 104 |
| Equality comparisons with fixed source edge labels | 1,020 |
| Every labelled poset on zero through three elements | 24 |
| Structural lattice solver compared with independent Boolean-table search | 52 cases |
| Admissible lattice alignments checked in that enumeration | 273 |
| Directional adjunction instances | 11,290 |
| Native binary-operation preservation instances | 16,208 |
| Additional lattice fixture assertions | 27 |
| Operation-role discovery assertions | 13 |
| Graph discriminator before/after either triple answer | 12 / 6 interpretations |
| Operation roles and dictionary discovery stages | 4 / 2 / 1 interpretations |

The graph checks reconstruct the actual endpoint-equality relations, not only an unlabelled graph isomorphism class. Native isolated vertices are deliberately ignored by reconstruction, as required by its declared scope. The independent lattice finder enumerates Boolean truth tables and checks the original reading laws; it does not invoke the threshold construction or add a prime-coverage assumption.

`check` is a reproducibility checker: it compares the complete claimed result with exact recomputation and checks the input-version digest. It reuses the producer's parser and enumeration. The independent small-input searches and forward native checks above are separate validation. These finite checks complement the proofs; they are not presented as a formal verification of the universal theorems.

The files are organized as follows:

- `Q158-resolved.md`: this complete mathematical resolution.
- `README.md`: input semantics, exact commands and API documentation.
- `run_q158.py`: unified solver, certificate checker and reader transcript.
- `q158/lattices.py`: operation-role search, threshold derivation, all faithful/directional dictionaries, native evidence and independent Boolean model finder.
- `q158/graphs.py`: derived adjacent-pair sort, all dictionary alternatives, clique-partition roots, triple reconstruction and native controls.
- `q158/evidence.py`: correlated readings, observation obstructions and optimal adaptive plans.
- `examples/`: three complete native input files; none supplies the missing per-record dictionary.
- `artifacts/`: computed certificates, full reader evidence, the executed transcript and verification results.

## References

[1] Matthew Doty. *Birkhoff's Representation Theorem For Finite Distributive Lattices*. Archive of Formal Proofs, 2022. https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html

[2] Mathlib contributors. `Mathlib.Order.Birkhoff`, including `OrderIso.lowerSetSupIrred` and meet/join preservation. https://leanprover-community.github.io/mathlib4_docs/Mathlib/Order/Birkhoff.html

[3] James Anderson and Anton Bernshteyn. *Borel Line Graphs*. DOI: 10.1017/jsl.2024.50. Sections 3.1 and 3.3 state the clique-partition characterization and the distinction involving the strong isomorphism theorem. https://www.cambridge.org/core/journals/journal-of-symbolic-logic/article/borel-line-graphs/4D1A37B022357B27ABFFD6C2C8ABA769

[4] DiagramaticMaximaliism, `shared_command_views/README.md`, commit `7b980d0`. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/shared_command_views/README.md

[5] DiagramaticMaximaliism, `natural_correspondences/README.md`, commit `7b980d0`. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/natural_correspondences/README.md

[6] DiagramaticMaximaliism, `proof_transfer/README.md`, commit `7b980d0`. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/proof_transfer/README.md
