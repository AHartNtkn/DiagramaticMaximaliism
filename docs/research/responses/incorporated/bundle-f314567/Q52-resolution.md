# Q52 — Resolved: minimum-burden rendering policies are decidable

**Resolution date:** 29 November 2026.

**Result.** The recognition problem in `Q52-request-01.md` is decidable on exactly the stated inputs. On every positive input, a synchronous finite automaton for a total adequate policy of minimum burden can be constructed. No supplied bound on policy size or minimum burden, and no uniform bound on the number of displays per input word, is required.

The decisive external result is Almagor, Arbel and Sheinvald, *Unambiguisability and Register Minimisation of Min-Plus Models*, ICALP 2026, **Corollary 9**: unambiguisability of integer min-plus weighted finite automata is decidable, with unrestricted ambiguity. Their Theorem 8 reduces it to the determinisability decision problem settled in their SODA 2026 paper. [1, 2]

The reduction below proves the additional fact needed here: an unambiguous automaton computing the minimum **value** suffices to recognize **all actual optimal displays**. Thus the result does not merely produce a different machine with the same numerical values.

## 1. Exact characterization

Write:

- \(D\subseteq\Sigma^*\) for the stipulated nonempty regular domain of object words;
- \(\operatorname{Adeq}(x,d)\) for the derived adequate-display relation;
- \(\beta(x,d)\) for the specified number of charged positions;
- \(\operatorname{Adeq}_x=\{d:\operatorname{Adeq}(x,d)\}\).

All display words in \(\operatorname{Adeq}_x\) have length \(|x|\). When this set is nonempty, define

\[
f(x)=\min_{d\in\operatorname{Adeq}_x}\beta(x,d).
\]

Put \(f(x)=\infty\) if no adequate display exists, including when \(x\notin D\). Define the relation

\[
\operatorname{Opt}(x,d)
\iff
\operatorname{Adeq}(x,d)\land\beta(x,d)=f(x).
\]

**Theorem 1.** Suppose every \(x\in D\) admits an adequate display. The following conditions are equivalent:

1. A synchronous regular relation is the graph of a total function \(P:D\to\Gamma^*\) satisfying \(\operatorname{Opt}(x,P(x))\) for every \(x\in D\).
2. The whole relation \(\operatorname{Opt}\) is synchronous regular.
3. The function \(f:\Sigma^*\to\mathbb N\cup\{\infty\}\) can be computed by an unambiguous integer min-plus weighted finite automaton.

Here “unambiguous” means that each input word has at most one accepting run. The weight of a run is the sum of its transition weights; a weighted automaton assigns a word the minimum weight of its accepting runs, or \(\infty\) if there are none.

The proof occupies Sections 2–5. Condition 3 is decidable by [1, Corollary 9], giving the requested recognition algorithm. Section 6 supplies terminating synthesis and an independent candidate verifier.

## 2. Computing certificates, adequacy, and charges

### 2.1 Legal cases and the reader's information

Let \(L(x,d)\) be the supplied regular legal-display relation, restricted to \(x\in D\). For \(b\in\{0,1\}\), let \(T_b(x,q)\) mean that query \(q\) is legal for \(x\) and its correct answer is \(b\). These are regular relations obtained from the supplied answer relation. The uniqueness assumption says that \(T_0\) and \(T_1\) are disjoint.

A site set is encoded by a mask \(s\in\{0,1\}^{|x|}\), with

\[
S(s)=\{i:s_i=1\}.
\]

For display words \(d,e\) of that length, define

\[
\operatorname{Agree}(d,e,s)
\iff
\forall i\;(s_i=1\Rightarrow d_i=e_i).
\]

An automaton checks this relation one synchronized position at a time. Every quantified word in the formulas below has the same length as \(x\). Thus the reader's knowledge of length and query is included without giving it the object word.

### 2.2 Certificates

Define sufficiency before imposing the size bound:

\[
\begin{aligned}
\operatorname{Cert}_b(x,d,q,s)\iff{}&
L(x,d)\land T_b(x,q)\\
&\land\neg\exists x',e\,
\bigl[
L(x',e)\land T_{1-b}(x',q)
\land\operatorname{Agree}(d,e,s)
\bigr].
\end{aligned}
\]

The existentially quantified case is exactly a counterexample to the proposed certificate. It uses the same query and length, agrees at every inspected position, and has the opposite answer.

Crucially, \(L(x',e)\) ranges over **all legal displays**. It is not restricted by adequacy or by the policy being synthesized. Auxiliary automaton states and the charge annotation introduced later are not reader observations.

Finite automata are closed effectively under intersection, union, projection, and complement: use synchronized products, forget quantified tracks, and determinize before complementing. These operations applied to the displayed formula construct \(\operatorname{Cert}_b\).

### 2.3 Inclusion-minimal short certificates

The property \(|S(s)|\le r\) is regular: count selected positions up to \(r\), with one overflow state. Define

\[
\begin{aligned}
\operatorname{MinCert}_b(x,d,q,s)\iff{}&
\operatorname{Cert}_b(x,d,q,s)\land |S(s)|\le r\\
&\land\forall i\in S(s)\,
\neg\operatorname{Cert}_b(x,d,q,s\setminus\{i\}).
\end{aligned}
\]

Here \(s\setminus\{i\}\) denotes the mask obtained by changing its \(i\)-th bit from 1 to 0.

This is genuine inclusion-minimality. Sufficiency is upward closed: agreement at more inspected positions only removes possible counterexamples. If a proper subset \(R\subsetneq S\) were sufficient, choosing \(i\in S\setminus R\) would make \(S\setminus\{i\}\) sufficient as well. The converse follows immediately from the definition. All tested subsets have size at most \(r\).

A one-hot bit track marks the deleted position. Projecting that track recognizes a successful one-position deletion, and complementing excludes all such deletions. This constructs \(\operatorname{MinCert}_b\). The empty mask is allowed; its deletion test is vacuous.

### 2.4 Adequacy and useful positions

Put \(T=T_0\cup T_1\). Then

\[
\begin{aligned}
\operatorname{Adeq}(x,d)\iff{}&L(x,d)\\
&\land\neg\exists q\,
\left[
T(x,q)\land
\neg\exists b,s\,
\bigl(\operatorname{Cert}_b(x,d,q,s)\land |S(s)|\le r\bigr)
\right].
\end{aligned}
\]

The quantification over \(b\) is a union of two regular relations. This gives the adequate-display automaton.

For a single marked position \(i\), put

\[
\operatorname{Useful}(x,d,i)
\iff
\exists q,b,s\,
\bigl[
\operatorname{MinCert}_b(x,d,q,s)\land i\in S(s)
\bigr].
\]

This existential quantifier preserves every alternative short minimal certificate. It does not choose one proof and discard the positions used only by another proof.

Let \(H\subseteq\Gamma\) be the supplied conspicuous alphabet. On adequate displays, the charge predicate is

\[
\operatorname{Charged}(x,d,i)
\iff
\operatorname{Adeq}(x,d)\land d_i\in H
\land\neg\operatorname{Useful}(x,d,i).
\]

This is regular with a one-hot position track. A blank or a nonconspicuous symbol may still supply evidence; membership in \(H\) determines charging, not which observations can certify an answer.

### 2.5 The exact charge word

Construct the regular relation

\[
E(x,d,c)
\iff
\operatorname{Adeq}(x,d)
\land
\forall i\;(c_i=1\Longleftrightarrow\operatorname{Charged}(x,d,i)),
\qquad c\in\{0,1\}^{|x|}.
\]

To construct it, recognize a mismatch using a one-hot position track, project that track away, and complement. For every adequate pair \((x,d)\), there is exactly one accepted word \(c\), and

\[
\beta(x,d)=\sum_{i=1}^{|x|}c_i.
\]

The charge word is computed from the original raw input; it is not an additional input annotation. Each position contributes either 0 or 1, even if several queries credit it.

Finally, regular-language equality decides whether

\[
\{x:\exists d\,\operatorname{Adeq}(x,d)\}=D.
\]

If equality fails, a word in the regular difference is an object with no adequate display. The required total policy does not exist.

## 3. Compiling the minimum burden into a weighted automaton

Determinize an automaton recognizing \(E\). For each of its transitions

\[
p\xrightarrow{(a,\gamma,j)}p',
\qquad j\in\{0,1\},
\]

make a weighted transition reading \(a\), of weight \(j\), retaining \(\gamma,j\) as transition labels for reconstruction. Keep the initial and accepting states. Denote the resulting weighted automaton by \(A\).

An accepting run on \(x\) chooses an adequate display \(d\) and its exact charge word \(c\). Conversely, each adequate display determines one accepting run: the annotation is unique and the automaton for \(E\) is deterministic. Its run weight is \(\beta(x,d)\). Therefore

\[
A(x)=f(x).
\]

The weighted automaton can have arbitrarily many accepting runs as word length grows. Its costs are nevertheless only 0 and 1.

There can be parallel transitions with the same source, input letter, and destination but different retained display labels. Preserve them in \(A\). For applying a weighted-automata theorem formulated with one weight per source/letter/destination triple, use a separate copy that replaces each parallel family by one transition of minimum weight. This preserves the minimum-value function. The original labelled \(A\) is used when reconstructing displays, so tied display options are preserved.

The reverse construction in the request is exact as well. Given a 0/1-weighted automaton with nonempty support, use that regular support as the object domain, and give each transition a distinct display symbol. A legal display is an accepting sequence of transition records with the indicated input letters; finite control checks the initial state, successive source/destination matches, and final state. Declare precisely the weight-1 transition symbols conspicuous, use a constant query answer, and set \(r=0\). Every display is adequate and its burden is its run weight. Thus actual optimum-run selection is a special case of the rendering problem, not just an analogy.

## 4. A regular optimal policy gives an unambiguous value automaton

Suppose \(P(x,d)\) is a synchronous regular total optimal policy. Intersect its graph with \(E\):

\[
E_P(x,d,c)\iff P(x,d)\land E(x,d,c).
\]

For each \(x\in D\), exactly one pair \((d,c)\) satisfies this relation: policy functionality determines \(d\), and exact charging determines \(c\). Determinize an automaton for \(E_P\). Project its input labels to the object-letter track, assigning weight \(c_i\) to each transition while retaining transition identities.

Every \(x\in D\) then has exactly one accepting run. There are no accepting runs outside \(D\). The unique run has weight \(\beta(x,P(x))=f(x)\). This proves condition 1 implies condition 3 of Theorem 1.

Determinism here concerns a recognizer of the **paired complete words**. It does not require choosing a display prefix before reading the object suffix.

## 5. An unambiguous value automaton recognizes actual optimal displays

This proves the direction left open by the request's weighted-automata baseline.

### 5.1 Form the difference product

Suppose \(U\) is an unambiguous integer-weighted automaton with \(U(x)=A(x)\) for every word. Synchronize \(A\) and \(U\) on their object letters. Keep \(A\)'s display labels and assign each product transition the integer weight

\[
w(e_A,e_U)=w_A(e_A)-w_U(e_U).
\]

Call this product \(G\). On an accepted input \(x\), \(U\) has exactly one accepting run. Consequently every accepting path \(\pi\) of \(G\) satisfies

\[
\operatorname{wt}_G(\pi)
=\operatorname{wt}_A(\pi_A)-U(x)
=\operatorname{wt}_A(\pi_A)-f(x)
\ge0.
\]

Equality holds exactly when the display on \(\pi_A\) is optimal. Every \(x\in D\) has a weight-zero accepting product path, because the finite nonempty set of its adequate displays has a minimum.

Unambiguity is essential in this argument: an arbitrary accepting run of an ambiguous value-equivalent machine need not have the word's minimum value.

### 5.2 Recognize precisely the zero-weight accepting paths

Remove every vertex of \(G\) that is not both reachable from its initial vertex \(s\) and able to reach a final vertex. The remaining finite directed graph has no negative-weight cycle. Otherwise an initial-to-cycle path, enough repetitions of that cycle, and a cycle-to-final path would form a negative-weight accepting path. Repetition changes the input word, but the preceding nonnegativity statement holds for every accepted input word.

For each remaining vertex \(v\), define

\[
h(v)=\min\{\operatorname{wt}(\rho):\rho\text{ is a path from }v\text{ to a final vertex}\}.
\]

These are finite integers, computable by shortest paths: each vertex can reach a final vertex, and removing nonnegative cycles never increases the weight of a path. In particular,

\[
h(s)=0,\qquad h(t)\le0\quad\text{for every final vertex }t.
\]

The first equality uses the existence of a zero-weight accepting path and the nonnegativity of every accepting path. The second inequality uses the empty path starting at a final vertex.

For an edge \(e:u\to v\), define its reduced cost

\[
\widehat w(e)=w(e)+h(v)-h(u).
\]

The shortest-path inequality \(h(u)\le w(e)+h(v)\) gives \(\widehat w(e)\ge0\). For any accepting path \(\pi:s\to t\), telescoping gives

\[
\operatorname{wt}_G(\pi)
=\sum_{e\in\pi}\widehat w(e)+h(s)-h(t)
=\sum_{e\in\pi}\widehat w(e)-h(t).
\]

Every term on the right is nonnegative. Hence

\[
\operatorname{wt}_G(\pi)=0
\iff
\bigl(\forall e\in\pi,\ \widehat w(e)=0\bigr)
\land h(t)=0.
\]

Thus an ordinary finite automaton recognizes exactly the zero-weight accepting paths: retain only zero-reduced-cost edges and make precisely the original final vertices with \(h(t)=0\) accepting.

### 5.3 Project to actual displays

Erase the \(U\)-transition information and the charge track, retaining the object and display letters. The resulting finite automaton recognizes exactly \(\operatorname{Opt}\):

- Every retained accepting path has difference zero, so its display has minimum burden.
- Every optimal display has its accepting \(A\)-run and can be paired with the unique accepting \(U\)-run. Their difference is zero, so that display is retained.

This proves condition 3 implies condition 2. It gives **all** optimal displays, including ties.

The natural construction has a single initial state, no epsilon transitions, and no initial or final weights, matching the model used in [1]. If initial or final weights are used in an implementation, add their differences as boundary edges before computing potentials. After restricting to zero-reduced-cost accepting paths, treat the retained boundary edges as epsilon transitions and eliminate those epsilon transitions. This does not add display sites.

### 5.4 Select one optimal display

Fix a linear order on the finite display alphabet. Strict lexicographic order on equal-length words is synchronous regular: track whether the first differing letter has already made the first word smaller or larger.

Define

\[
P_{\mathrm{lex}}(x,d)
\iff
\operatorname{Opt}(x,d)
\land
\neg\exists e\,
\bigl[\operatorname{Opt}(x,e)\land e<_{\mathrm{lex}}d\bigr].
\]

Projection and complement construct its automaton. Each fibre \(\operatorname{Opt}_x\) is finite and nonempty, so it has exactly one lexicographic minimum. This proves condition 2 implies condition 1 and finishes Theorem 1.

## 6. A terminating decision and synthesis procedure

The requested algorithm is as follows.

1. Construct the certificate, minimal-certificate, adequacy, and exact-charge automata from Section 2.
2. Check that the projection of \(\operatorname{Adeq}\) to object words equals \(D\). If it does not, return **NO**, together with an object word having no adequate display.
3. Construct the 0/1-weighted automaton \(A\) of Section 3.
4. Apply the unambiguisability decision algorithm of [1, Theorem 8 and Corollary 9] to its minimum-value function. If it answers **NO**, return **NO**. By Theorem 1, no required regular policy exists.
5. If it answers **YES**, enumerate finite deterministic automata over \(\Sigma\times\Gamma\), and apply the finite verification procedure below to each. Return the first accepted candidate.

The final enumeration halts: Theorem 1 guarantees a synchronous regular policy, and every regular language has a finite deterministic recognizer appearing in the enumeration. This supplies synthesis even if the external decision algorithm is used only for its Boolean answer. There is no guessed bound and no unverified equivalence test.

### 6.1 Complete verification of a policy candidate

For a candidate relation \(P\), check:

1. **Domain and adequacy:** \(P\subseteq\operatorname{Adeq}\) and \(\operatorname{proj}_x(P)=D\), by regular-language inclusion and equality.
2. **Functionality:** test emptiness of
   \[
   \{(x,d,e):P(x,d)\land P(x,e)\land d\ne e\}.
   \]
   Inequality is recognized by recording whether any synchronized position differs.
3. **Optimality:** form the regular relation
   \[
   R(x,d,c,e,k)
   \iff P(x,d)\land E(x,d,c)\land E(x,e,k).
   \]
   Give a synchronized transition weight \(c_i-k_i\). An accepting path of positive weight is precisely a selected display more expensive than an adequate rival for the same object.

Positive accepting-path existence is decidable by finite weighted-graph calculations. Trim to vertices on accepting paths. If a positive cycle remains, repeating it enough times yields a positive accepting path. If no positive cycle remains, deleting cycles never decreases a path's weight, so a maximum-weight accepting path can be chosen simple. Check the finitely many simple paths, or negate all weights and use a shortest-path algorithm. Reject the candidate exactly when a positive accepting path exists.

Every candidate test terminates. The construction checks rivals among **all** adequate displays, independently of the selected policy.

### 6.2 Constructing the entire optimal-display relation

There is also an effective way to obtain an equivalent unambiguous \(U\), even if [1] is used only as a decision procedure. After a positive answer, enumerate integer-weighted finite automata by finite description length, retain those that are unambiguous, and test equivalence with \(A\) as follows. This enumeration eventually examines every finite state count and every finite integer weight.

First compare their regular domains. Unambiguity is decidable by a synchronized pair-of-runs automaton that records whether two runs have used distinct transition records and accepts if both runs are accepting. For an unambiguous candidate with the same domain, form \(A-U\). If it has a negative-weight accepting path, the candidate is not equivalent. This is a finite shortest-path test with negative-cycle detection after trimming.

If no accepting path is negative, compute the minimum accepting-path weight \(m\). If \(m>0\), reject the candidate. If \(m=0\), the construction in Section 5.2 recognizes its zero-weight accepting paths. Project their labels to the input word, obtaining a regular language \(Z\). Accept the candidate exactly when \(Z=D\).

Indeed, nonnegativity says every \(A\)-run costs at least the candidate's unique value; \(Z=D\) says each input also has an \(A\)-run attaining that value. These two inequalities are exactly value equivalence. After a positive unambiguisability decision, this enumeration therefore terminates. Section 5 then constructs \(\operatorname{Opt}\) and its lexicographic policy.

## 7. What is constructible, including negative instances

The request's conditional concern about recognition failure does not arise: recognition is decidable. Its positive-input enumerator remains valid and supplies Step 5 above. The precise constructive status is:

| Requested quantity or task | Result |
|---|---|
| Certificates and short inclusion-minimal certificates | Effective synchronous regular relations, Section 2 |
| Adequate displays and exact charge words | Effective synchronous regular relations, Section 2 |
| Whether every object admits an adequate display | Decidable, with a counterexample object if not |
| A minimum-burden display for a fixed object | Computable by enumerating its finitely many display words, or by shortest paths in the layered run graph of \(A\) |
| Verification of a proposed regular optimal policy | Decidable, Section 6.1 |
| Existence of a regular optimal policy | Decidable, Theorem 1 and [1] |
| Construction of a regular optimal policy on a positive input | Effective and terminating, Section 6 |
| Construction of all optimal displays on a positive input | Effective synchronous regular relation, Sections 5 and 6.2 |

Even when a total adequate input has no regular optimal policy, its lexicographically first optimal display is computable separately for every object: enumerate the finite fibre, compare integer burdens, and break ties lexicographically. What fails in that case is realization by one synchronous finite automaton, not per-object computability.

No upper bound on optimal burden follows or is needed. For example, with a constant task and \(r=0\), a domain of unary words can have exactly one legal display with one conspicuous event at every position. The unique policy is regular while its minimum burden is \(|x|\), which is unbounded.

## 8. The controls and the nonexistence example

### 8.1 Duplicate evidence and a constant crossing

Fix a length and query. Let the legal cases have answers \(b\in\{0,1\}\) and observations \((b,b,\times)\), with the third observation constant across all cases. Take \(r\ge1\).

Both \(\{1\}\) and \(\{2\}\) certify the answer. The empty set does not, because both answers are possible with that same known length and query. Therefore both singleton sets are inclusion-minimal, and both first and second positions are useful.

The third position is in no inclusion-minimal certificate: deleting it leaves exactly the same agreeing alternative cases because its observation is constant. If \(\times\in H\), it is charged. Whether particular strokes were necessary for producing the display does not alter this certificate argument.

Variation only between different lengths or different queries would not prove singleton minimality; the reader already knows both of those quantities.

### 8.2 A crossing outcome used by a second query

Instead take legal observations \((b,b,s)\) with independently variable \(b,s\in\{0,1\}\), and add a query whose answer is \(s\). For \(r\ge1\), position 3 is a minimal singleton certificate for that query. It is therefore useful, including in cases where its outcome is a conspicuous crossing. This follows from the task relation rather than from a preassigned useful-symbol class.

### 8.3 An unrelated alignment

An exact control uses legal observation pairs \((t,u)\) realizing all four elements of \(\{0,1\}^2\). Let \(t\) be the exposed truth value of equality of the designated lengths, and \(u\) an unrelated alignment outcome. The query asks for \(t\), and \(r\ge1\).

The only inclusion-minimal certificate is the singleton position exposing \(t\). The alignment alone permits both answers; adding it to the sufficient singleton makes a nonminimal set. Therefore its conspicuous outcome is charged.

More generally, the required independence has a precise meaning: every wrong-answer alternative agreeing at the other inspected positions can be changed to agree also at the alignment position while preserving its answer and those other observations. Under that condition, deleting the alignment position from a certificate preserves sufficiency, so no minimal certificate uses it. Without such a condition, an alignment can correlate with the answer and legitimately become evidence under the specified semantics.

### 8.4 Constant answers and proof validity

If all legal cases of the same length and query have the same answer, the empty set is a certificate. It is then the unique inclusion-minimal certificate, because it is a proper sufficient subset of every nonempty set.

Accordingly, a constant yes-answer does not demand an inspected justification. A task requiring proof verification must encode correctness of proposed proofs, or another answer distinction that requires evidence, in its legal cases and query answers. That requirement does not follow from the truth of the identity alone.

For \(r=0\), an adequate display necessarily has the empty certificate for each legal query. No position belongs to a short minimal certificate, so every conspicuous position is charged.

### 8.5 Two modes: no regular selector, even with arbitrary ties

Use the regular object domain

\[
D=\{\#w:w\in\{a,b\}^*\}.
\]

There is one query per object, with constant answer 0, and \(r=0\). Let \(C\) be the sole conspicuous display symbol, \(\square\) a blank, and \(M_A,M_B\) distinct uncharged mode markers. Give \(\#w\) precisely these two displays:

\[
d_A(\#w)=M_A\,e_A(w),\qquad
d_B(\#w)=M_B\,e_B(w),
\]

where

\[
e_A(a)=C,\quad e_A(b)=\square,
\qquad
e_B(a)=\square,\quad e_B(b)=C.
\]

These legal-pair relations are synchronous regular. Both displays are adequate by the empty certificate, and their burdens are

\[
\beta(\#w,d_A)=\#_a(w),\qquad
\beta(\#w,d_B)=\#_b(w).
\]

Suppose a regular optimal policy existed. Intersect its graph with displays whose first symbol is \(M_A\), project to object words, and remove the fixed initial \(\#\). This gives a regular language \(K\subseteq\{a,b\}^*\) satisfying

\[
a^i b^j\in K\quad\text{if }i<j,
\qquad
a^i b^j\notin K\quad\text{if }i>j.
\]

Take a DFA for \(K\). Two distinct even-length prefixes \(a^i,a^k\), with \(i<k\), reach the same state. Set \(j=i+1\). Since both exponents are even, \(i<j<k\). Appending \(b^j\) must then accept \(a^i b^j\) and reject \(a^k b^j\) from the same DFA state, a contradiction.

Neither word is a tie. Therefore arbitrary tie choices do not repair the obstruction. This proves that not every valid input has a policy; it does not obstruct deciding which inputs do. Here “one task” means one query per object, not a singleton object domain.

The length-zero case also causes no exception to the general construction: the charge word and site mask are empty, the burden is zero, and ordinary initial-state acceptance handles any legal empty input/display pair.

## 9. Relation to the cited literature

The finitely ambiguous result cited in the request assumes a single constant bounding accepting runs for **all** words. It is not a theorem about arbitrary finite automata merely because each individual finite word has finitely many runs. Klimann, Lombardy, Mairesse and Prieur decide unambiguous and sequential value equivalence under that uniform constant bound. [3]

Kirsten and Lombardy extended this to polynomially ambiguous min-plus automata, where one polynomial bounds the number of accepting runs as a function of word length. That hypothesis is also absent from Q52. [4]

Filiot, Jecker, Lhote, Pérez and Raskin study delay determinization and resolving nondeterminism on the fly with regret bounds. Their online requirements do not match a policy specified by a regular graph on complete paired words. [5]

The unrestricted result in [1] supplies the decision theorem actually required here. Theorem 1 proves why numerical unambiguisability is the right criterion despite the request for actual displays. The solution is an application of that theorem with an explicit reduction; no literature-wide originality claim is made.

## 10. Closure of the requested endpoint

Every mathematical endpoint in the request is settled:

- The burden is derived from raw legal cases and minimal short certificates.
- Existence of adequate displays for all objects is decidable.
- Existence of a synchronous regular globally optimal policy is decidable.
- A policy automaton is constructible on every positive input.
- All optimal displays are additionally recognizable by a finite automaton on exactly those total adequate inputs admitting such a policy.
- The duplicate-evidence, crossing, swap, alignment, constant-answer, and count-comparison controls have the stated formal behavior under the precise qualifications above.

The result assumes exactly the supplied finite-alphabet synchronous model and fixed input integer \(r\). It does not require a bound on achieved cost, the number of legal displays, or policy size. The algorithm established here is a decidability and synthesis result; no efficient running-time claim is asserted.

## References

1. **Shaull Almagor, Guy Arbel, Sarai Sheinvald.** *Unambiguisability and Register Minimisation of Min-Plus Models.* ICALP 2026, LIPIcs 374, Article 159, pp. 159:1–159:14. **Theorem 8 and Corollary 9.** [Published article and DOI](https://doi.org/10.4230/LIPIcs.ICALP.2026.159); [full published HTML](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.159/LIPIcs.ICALP.2026.159.html); [full-version preprint](https://arxiv.org/abs/2512.09484).
2. **Shaull Almagor, Guy Arbel, Sarai Sheinvald.** *Determinization of Min-Plus Weighted Automata is Decidable.* SODA 2026, pp. 247–257. [Published article](https://doi.org/10.1137/1.9781611978971.11); [full proof, Theorem 20.5](https://arxiv.org/html/2503.23826v1).
3. **Ines Klimann, Sylvain Lombardy, Jean Mairesse, Christophe Prieur.** *Deciding unambiguity and sequentiality from a finitely ambiguous max-plus automaton.* Theoretical Computer Science 327(3), 2004, pp. 349–373. [Published article](https://doi.org/10.1016/j.tcs.2004.02.049); [author preprint](https://arxiv.org/abs/0709.4117).
4. **Daniel Kirsten, Sylvain Lombardy.** *Deciding Unambiguity and Sequentiality of Polynomially Ambiguous Min-Plus Automata.* STACS 2009, pp. 589–600. [Published article](https://doi.org/10.4230/LIPIcs.STACS.2009.1850).
5. **Emmanuel Filiot, Ismaël Jecker, Nathan Lhote, Guillermo A. Pérez, Jean-François Raskin.** *On Delay and Regret Determinization of Max-Plus Automata.* LICS 2017. [Author preprint](https://arxiv.org/abs/1701.02903).
