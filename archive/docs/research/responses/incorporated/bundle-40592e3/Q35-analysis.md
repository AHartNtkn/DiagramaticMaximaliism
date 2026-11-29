# Q35 — Verified results and the unresolved decision problem

## Status

**This is a partial analysis, not a complete resolution of Q35.**

The general promised-input problem has not been decided here. No reduction proving its undecidability has been established either. In particular, failure of a regular-language construction for the indecomposables does not prove undecidability.

The results below establish:

1. A decision procedure for checking any proposed finite generating set, including an effective certificate of a sufficient length bound.
2. A procedure that terminates on every finitely generated input and returns its unique minimal generating set.
3. An equivalent search over a computable family of regular languages, using a bound on the difference between the two cut positions.
4. Total decisions for the equal-length and recognizable cases, and for automatic submonoids with no nonidentity unilateral pairs.
5. An explicit promised automatic input whose indecomposable relation is not automatic.
6. A finitely generated recognizable counterexample to bounding the remaining length differences after removing unilateral factors from both ends.

Sections 4.1–4.2 decide the problem with a prescribed number of pieces and characterize the general decision by a uniform bound on minimal kit cardinality. Section 5 gives a finite-band test and a gap criterion for one-sided differences. Sections 6.5–6.10 give additional decisions and obstructions using unilateral words, unary costs and finite monoids. In particular the unary-tape decision covers arbitrary cost gaps when the other tape has full projection. Section 7.1 gives a decision for bounded word expressions and proves undecidability of testing atoms in an arbitrary automatic region. The remaining obligation is stated precisely in Section 10. The absence of a solution in this analysis is not a claim that the problem is open in the literature.

## 1. Definitions

Let

\[
M=A^*\times B^*,\qquad e=(\varepsilon,\varepsilon),
\]

with multiplication

\[
(u,v)(s,t)=(us,vt).
\]

The input specifies a submonoid \(R\subseteq M\) by a finite automaton for its canonical right-padded convolution. Write \(\square\) for the padding symbol. Padding is permitted only after the last letter on a tape, and a canonical convolution has no \((\square,\square)\) columns. The convolution of \(e\) is the empty word.

Define

\[
R_+=R\setminus\{e\},\qquad
\ell(u,v)=|u|+|v|,
\]

and

\[
\operatorname{At}(R)=R_+\setminus R_+R_+.
\]

Thus an atom is a valid nonidentity pair admitting no factorization into two valid nonidentity pairs. Products and differences of relations in these formulas are operations on pairs of words, not on their padded convolution words.

## 2. The atom theorem

**Proposition 2.1.** Every pair in \(R\) is a finite product of atoms. Every generating set for \(R\), after removal of the identity, includes every atom. Consequently,

\[
R\text{ is finitely generated}
\iff
\operatorname{At}(R)\text{ is finite}.
\]

When this set is finite, it is the unique inclusion-minimal generating set and has the smallest possible cardinality.

**Proof.** The length function is additive:

\[
\ell(rs)=\ell(r)+\ell(s).
\]

If \(r\in R_+\) is not an atom, write \(r=st\) with \(s,t\in R_+\). Both factors have strictly smaller total length. Induction on \(\ell(r)\) therefore factors every nonidentity pair into atoms; the empty product gives \(e\).

Now suppose \(r\) is an atom and is expressed as a product of nonidentity members of a generating set. This product cannot have two or more factors, since its first factor and the product of its remaining factors would give a nontrivial factorization in \(R\). The product must consist of \(r\) itself. Thus every generating set includes \(r\). These two assertions prove the conclusions. \(\square\)

The same total-length argument appears for free-monoid fibre products in Clayton, Lemma 4.3 [1]. No fibre-product hypothesis is needed for the proof above.

For a specified pair \((u,v)\), atomhood is decidable directly. Enumerate all

\[
0\le i\le |u|,\qquad 0\le j\le |v|,
\]

except \((i,j)=(0,0)\) and \((i,j)=(|u|,|v|)\). Test membership in \(R\) for both

\[
(u[0:i],v[0:j])
\quad\text{and}\quad
(u[i:|u|],v[j:|v|]).
\]

The pair is an atom exactly when it belongs to \(R_+\) and no tested cut gives two valid factors. No synchronization restriction is imposed on \(i\) and \(j\).

## 3. A complete finite-certificate test

**Theorem 3.1.** Let \(F\subseteq R_+\) be finite. Then

\[
\boxed{
R=F^*
\iff
R_+\subseteq\bigcup_{f\in F}fR.
}
\tag{1}
\]

The right side is decidable from the input automaton and the finite list \(F\).

**Proof of the equivalence.** If \(R=F^*\), take the first factor of any nonempty factorization over \(F\). The remaining product belongs to \(R\), so the right side follows.

Conversely, suppose the right side holds. Every \(r\in R_+\) has an expression \(r=fs\), where \(f\in F\) and \(s\in R\). Since \(f\ne e\), we have \(\ell(s)<\ell(r)\). Induction expresses \(s\), and hence \(r\), as a product over \(F\). The reverse inclusion \(F^*\subseteq R\) follows from the submonoid promise. \(\square\)

**Why the test is effective.** For each fixed \(f=(x,y)\), the relation

\[
fR=\{(xu,yv):(u,v)\in R\}
\]

is effectively automatic. A finite automaton first checks the two fixed prefixes. Their lengths differ by the constant \(d=|x|-|y|\). Once the prefixes have been consumed, simulating the automaton for \(R\) requires retaining at most \(|d|\) letters from the tape whose remaining word began earlier. End-of-word padding and the final retained letters are also handled by finitely many states. This constructs the canonical convolution language of \(fR\).

Therefore

\[
E_F=R_+\setminus\bigcup_{f\in F}fR
\tag{2}
\]

is effectively regular. Equation (1) holds exactly when its convolution automaton accepts no word. A nonempty \(E_F\) supplies an explicit pair showing that \(F\) is insufficient.

This argument uses fixed-prefix multiplication only. It does not assume that the product of two arbitrary automatic relations is automatic. The distinction between automatic and general rational relations, and the dependence of product closure on synchronization, are treated in [2]. Related positive closure statements are given in [3, Fact 3.11].

### Certifying a numerical bound

For \(N\ge0\), enumerate the finite set

\[
F_N=\{r\in R:1\le\ell(r)\le N\}.
\]

Then the following statements are equivalent:

\[
\begin{aligned}
&\text{Every atom has total length at most }N;\\
&R=F_N^*;\\
&E_{F_N}=\varnothing.
\end{aligned}
\tag{3}
\]

Thus a supplied bound is decidably certifiable. One can provide the input automaton, the list \(F_N\), and the finite automaton construction showing that \(E_{F_N}\) is empty. Reachability in that last finite directed graph verifies the certificate.

The unresolved issue is deciding whether such a bound exists, not checking a proposed bound.

## 4. An affirmative semidecision that returns only necessary generators

The finite-cover test gives a more direct procedure than enumerating every pair up to successive bounds.

1. Set \(F=\varnothing\).
2. Construct \(E_F\) from (2).
3. If \(E_F\) is empty, return \(F\).
4. Otherwise choose a member \(r\in E_F\) of smallest total length, add it to \(F\), and repeat.

To select a pair of smallest total length, assign each convolution column weight equal to its number of nonpadding letters, either one or two, and find a minimum-weight accepting path. This is a finite graph computation.

**Proposition 4.1.** Every pair added at Step 4 is an atom.

**Proof.** Suppose the chosen \(r\) were \(st\), with \(s,t\in R_+\). Since \(\ell(s)<\ell(r)\), minimality gives \(s\notin E_F\). Hence \(s=fu\) for some \(f\in F\) and \(u\in R\). Closure gives \(ut\in R\), so

\[
r=f(ut)\in fR,
\]

contradicting \(r\in E_F\). \(\square\)

An atom that has not yet been selected belongs to \(E_F\): a factorization \(r=fs\) with \(f\in F\) would force \(s=e\) and \(r=f\). Thus every iteration adds a previously unselected mandatory generator.

If \(R\) is finitely generated, Proposition 2.1 says that only finitely many atoms exist. The procedure selects all of them and terminates. Its output is exactly \(\operatorname{At}(R)\). If there are infinitely many atoms, it continues selecting atoms without returning a negative answer.

This proves recursive enumerability of the affirmative instances within the promised input class. It is not a total decision procedure.

### 4.1 A decision for a prescribed number of pieces

**Theorem.** Given a convolution automaton and a natural number \(k\), one can decide whether its relation equals \(F^*\) for some set of at most \(k\) pairs, and return the unique minimal kit on success. The procedure works even if the input lacks the submonoid promise. No bound on the lengths of the \(k\) pieces is required.

**Proof.** Restrict the input to canonical convolutions, reject if \(e\notin R\), and start with \(F=\varnothing\). In each round compute the regular relations \(FR\) and \(E_F=R_+\setminus FR\) of Section 3. If \(FR\not\subseteq R\), reject. If \(E_F\) is empty, return \(F\). At that point \(e\in R\) and \(FR\subseteq R\) give \(F^*\subseteq R\) by induction on the number of factors. The reverse inclusion follows by successively peeling off a positive first factor, as in Theorem 3.1. If \(E_F\) is nonempty and \(|F|=k\), reject. Otherwise adjoin an element of \(E_F\) of least total length and repeat. There are at most \(k+1\) rounds, including the final checks. This also handles \(k=0\).

It remains to justify the rejections and minimality. On any input that equals some \(G^*\), the relation is a submonoid. Every selected pair belongs to \(R\), so \(FR\subseteq R\) at every step. On such an input, Section 4 proves that each new pair is an atom. The selected atoms are distinct because \(e\in R\). If there are already \(k\) and \(E_F\ne\varnothing\), its shortest element supplies a further mandatory atom. Thus no rejection can discard a relation generated by at most \(k\) pieces. Conversely, any successful return proves \(R=F^*\), so the same atom argument applies to that run and certifies minimality. \(\square\)

### 4.2 What a uniform bound would decide

Fix an effective finite encoding of automata together with their alphabets. For \(n\ge0\), let \(b(n)\) be the largest minimal **number** of generators of a finitely generated relation described by at most \(n\) bits. Define \(h(n)\) likewise using the largest **total length** of an atom. Use zero for empty maxima. Both maxima exist because the number of descriptions is finite. The following are equivalent.

1. Q35 has a total decision on promised inputs.
2. For an arbitrary convolution automaton it is decidable whether its relation equals \(F^*\) for some finite \(F\).
3. \(b\) has a total computable upper bound.
4. \(h\) has a total computable upper bound.

**Proof.** For \(1\Rightarrow2\), run three searches in parallel. The first invokes the proposed promise decision and accepts only its **negative** answer as grounds for rejection. The second searches for a missing identity or a pair of valid factors with invalid product, also grounds for rejection. The third runs the bounded-cardinality decision of Section 4.1 for successive \(k\) and accepts on its first success. A negative answer from the first search is sound even off promise, since every nonpromised input is a negative instance of 2. A nonpromised input is eventually rejected by the second search. On promised inputs the first search handles the negative cases and the third handles the positive cases. This proves termination and correctness without assumptions on the promise decision's behavior outside its domain.

For \(2\Rightarrow3,4\), list all descriptions of size at most \(n\), use 2 to select the positive ones, and run Section 4.1 with increasing \(k\) on each of these. The finitely many returned minimal kits give both maxima exactly. For \(3\Rightarrow1\), use the bound as \(k\) in Section 4.1. For \(4\Rightarrow1\), use the bound as \(N\) in the numerical test of Section 3. Restricting 2 to promised inputs also gives 1. \(\square\)

Both equivalences already hold over two fixed binary alphabets. Encode every letter on either tape by an injective block code of a common positive length \(L\), chosen large enough for both alphabets. Replace each padding symbol by \(L\) padding symbols. The canonical convolution of the encoded pair is the uniform block image of the old convolution, so a new automaton is effective. Injectivity and compatibility with multiplication identify the two submonoids and their atoms. For arbitrary relations the image equals a finitely generated submonoid exactly when the original relation does, since all image words have unique decodings. The code preserves the number of generators and multiplies atom lengths by \(L\).

Thus a negative solution could be proved by producing **only positive examples** whose minimal ranks exceed every computable bound in their description size. Conversely, any attempted reduction with a computably bounded number of generators on its positive instances can be decided by Section 4.1, even if those generators' lengths are unknown. Cardinalities can already be exponential for the equal-length control class. On two binary tapes take \(R=\{(w,w): |w|\equiv0\bmod m\}\) for \(m\ge1\). Counting length modulo \(m\) and checking equality uses \(m\) counting states and a rejecting state. The \(2^m\) pairs with words of length \(m\) are exactly its atoms. This example supplies a lower bound in the number of states. It leaves the computability of a uniform upper bound unresolved.

## 5. An equivalent search using bounded cut differences

For each integer \(D\ge0\), define

\[
P_D=\{(u,v)\in R_+:\bigl||u|-|v|\bigr|\le D\},
\]

and

\[
C_D=R_+\setminus P_D R_+.
\tag{4}
\]

**Theorem 5.1.** The following statements hold.

1. An automaton for the canonical convolution language of \(C_D\) is effectively computable from the input and \(D\).
2. \(C_D^*=R\) for every \(D\).
3. \(R\) is finitely generated if and only if \(C_D\) is finite for some \(D\).

**Proof of 1.** The first factor in \(P_D R_+\) ends at cut positions whose difference is at most \(D\). An automaton guesses the cuts and verifies the first factor. Between the earlier and later cut, it feeds padding on the earlier-cut tape to the first-factor verifier and retains the actual letters on that tape for the second-factor verifier. The retained word has length at most \(D\). Once both cuts are reached, the automaton verifies the second factor using this finite buffer. Padding and flushing at the end need only finite control. Hence \(P_D R_+\) is automatic, and regular difference gives \(C_D\).

Equivalently, a bounded-difference automatic relation is an effective finite union of relations \(E\{f\}\), where \(E\) is length-preserving and \(f\) is a fixed unilateral pair of length at most \(D\), possibly \(e\). Fixed left multiplication preserves automaticity by Section 3, and a length-preserving automatic left factor preserves automaticity by [3, Fact 3.11].

**Proof of 2.** Induct on total length. If \(r\in C_D\), it is already a generator. Otherwise \(r\in R_+\) has a factorization \(r=ps\) with \(p\in P_D\) and \(s\in R_+\). Both factors are shorter and therefore belong to \(C_D^*\). Closure gives the reverse inclusion. The identity is the empty product.

**Proof of 3.** If \(C_D\) is finite, assertion 2 gives a finite generating set. Conversely, if \(R\) is finitely generated, its atom set is finite. Choose

\[
D\ge\max_{(u,v)\in\operatorname{At}(R)}\bigl||u|-|v|\bigr|,
\]

using \(D=0\) if the atom set is empty. Every nonatom has a first atomic factor followed by a nonidentity product of atoms. That first factor belongs to \(P_D\), so the nonatom does not belong to \(C_D\). Atoms belong to every \(C_D\). Therefore \(C_D=\operatorname{At}(R)\), which is finite. \(\square\)

Consequently,

\[
\boxed{
R\text{ finitely generated}
\iff
\exists D\ge0\; C_D\text{ finite}.
}
\tag{5}
\]

For each fixed \(D\), finiteness is decided by checking for a directed cycle on a path from an initial to an accepting state in an epsilon-free automaton for \(C_D\). If no such cycle exists, enumerate all accepted words. Their decoded pairs generate \(R\). Applying the finite cut test from Section 2 removes any nonatoms and returns the unique minimal kit.

A finite \(C_D\) need not equal the atom set at that particular \(D\); the pruning step is therefore necessary if the minimal kit is wanted. If \(C_D=\varnothing\), return the empty generating set and bound \(0\). Otherwise, the longest accepting path, weighted by one or two per column, supplies an explicit total-length bound for all atoms.

Equation (5) is a reduction to an unbounded existence question over a computable family of regular languages. It does not by itself decide that existence question.

### A finite band that detects a bound on first-factor differences

Write \(\delta(u,v)=|u|-|v|\). Complete and determinize the input automaton. On each unilateral alphabet its transitions generate a finite monoid of state transformations. Choose \(h\ge1\) bounding the lengths of shortest nonempty representatives for all transformations realized by nonempty words on either tape. This includes the identity whenever a nonempty word realizes it. The bound is effective by breadth-first search from the identity, recording whether any letter has been read.

**Lemma.** Fix \(D\ge0\) and any set \(F\subseteq R_+\) with \(|\delta(f)|\le D\) for every \(f\in F\). If every nonidentity member of \(R\) of difference at most \(D+h\) in absolute value lies in \(FR\), then \(R_+\subseteq FR\). In particular Section 3's finite-kit test can use that finite band of differences, even though the paired part of a word in the band can be arbitrarily long.

**Proof.** Consider a positive-difference pair \((xz,v)\in R\) with \(|x|=|v|\) and \(|z|>D+h\). Write \(z=pq\) with \(|p|=D\). Replace the nonempty \(q\) by a nonempty word \(t\) of length at most \(h\) with the same first-tape padding transformation on every state. Then \((xpt,v)\) is valid and nonidentity. The band hypothesis supplies a first factor \(f=(a,b)\in F\) with valid remainder. The first word \(a\) ends at or before position \(|v|+D\), since \(|a|=|b|+\delta(f)\le |v|+D\). Thus \(f\) is a prefix pair of the original as well. In checking the remainder, the paired columns end at first-word position \(|a|+|v|-|b|=|v|+\delta(f)\), at or before the start of \(t\). Everything after \(xp\) therefore acts by a unilateral transformation, and replacing \(t\) by \(q\) preserves acceptance of the remainder. This gives the same first factor for \((xz,v)\).

The case with the second tape longer exchanges the tapes. \(\square\)

**Corollary for one-sided differences.** Suppose every valid pair has \(\delta\ge0\), and use the preceding bound \(h\). If no atom has grade \(\delta\) in \(\{D+1,\ldots,D+h\}\), all atoms have grade at most \(D\). Indeed, every nonidentity pair in the band factors into atoms, whose nonnegative grades add to at most \(D+h\). Its first atom consequently has grade at most \(D\). Apply the lemma with \(F\) the atoms of grades at most \(D\). An atom in \(FR\) must itself lie in \(F\).

Every individual grade \(g\) has an effective regular atom language. A nontrivial factorization of a grade-\(g\) pair has first-factor grade at most \(g\), so intersecting \(C_g\) from (4) with that grade gives the exact atoms. Hence the gap premise is decidable for each proposed \(D\). Once a gap is found, testing the finitely many remaining grades decides finite generation, including the possibility of infinitely many atoms in one grade. If atomic grades are unbounded, every window of \(h\) consecutive positive grades contains an atom. This gives a bound on gaps between occupied grades. Deciding whether any empty window exists still requires a termination argument.

## 6. Total decisions on specified subclasses

### 6.1 Every valid pair has equal coordinate lengths

Let \(L\subseteq(A\times B)^*\) be the convolution language. In this case convolution preserves multiplication. Writing \(L_+=L\setminus\{\varepsilon\}\), the atom language is

\[
L_+\setminus L_+L_+.
\]

It is effectively regular. Its finiteness is decidable; if finite, decode its words to obtain the required kit. A useful-state cycle gives infinitely many atoms and therefore a negative answer.

### 6.2 Recognizable relations

Here “recognizable” means a finite union

\[
R=\bigcup_{i=1}^k U_i\times V_i
\]

of products of regular one-tape languages. This is stronger than automaticity.

Finite unions of such products are effectively closed under Boolean operations. They are also closed under componentwise product because

\[
(U\times V)(U'\times V')=(UU')\times(VV').
\]

It follows that \(\operatorname{At}(R)=R_+\setminus R_+R_+\) is effectively recognizable. Decide its finiteness and enumerate it in the finite case.

If only a convolution automaton is supplied, with the additional promise that its relation is recognizable, first enumerate finite unions of products of regular languages. Each candidate has an effectively constructed convolution automaton, so equality with the input is decidable by regular symmetric difference and emptiness. The additional promise guarantees that an equal candidate will be found. Apply the preceding construction to that candidate. This gives a total procedure on the recognizable subclass without requiring a product description as extra input.

### 6.3 No nonidentity unilateral pairs

Define

\[
K_A=\{u:(u,\varepsilon)\in R\},\qquad
K_B=\{v:(\varepsilon,v)\in R\}.
\]

These are effectively regular submonoids of the respective free monoids.

**Proposition 6.1.** If \(K_A=K_B=\{\varepsilon\}\) and \(R\) is finitely generated, every pair in \(R\) has equal coordinate lengths.

**Proof.** Suppose \(R=F^*\), with finite \(F\subseteq R_+\). Every generator has two nonempty coordinates. For any fixed \(v\), a product whose second coordinate is \(v\) uses at most \(|v|\) generators. Its first coordinate therefore ranges over a finite set. The symmetric statement also holds.

Let the input automaton have \(n\) states. An accepted pair with \(|u|-|v|\ge n\) has a first-tape-only padding tail of length at least \(n\). An accepting run repeats a state in this tail. Repeating the loop gives infinitely many different first words paired with the same \(v\), a contradiction. Thus positive length differences are bounded. Negative differences are bounded symmetrically.

If \((u,v)\in R\) had a nonzero difference \(d=|u|-|v|\), the powers \((u^k,v^k)\in R\) would have differences \(kd\), contradicting boundedness. \(\square\)

Thus this subclass has a total decision: test whether an unequal-length valid pair exists. If one exists, answer no. Otherwise apply Section 6.1.

The one-sided versions give additional negative tests:

- If \(K_A=\{\varepsilon\}\) and a valid pair satisfies \(|u|>|v|\), then \(R\) is not finitely generated.
- If \(K_B=\{\varepsilon\}\) and a valid pair satisfies \(|v|>|u|\), then \(R\) is not finitely generated.

Also, finite generation of \(R\) implies finite generation of \(K_A\) and \(K_B\). In a factorization with empty second coordinate, every factor has empty second coordinate. Therefore the atoms of \(K_A\), paired with \(\varepsilon\), are precisely the unilateral first-coordinate atoms of \(R\), and symmetrically for \(K_B\). Their finiteness is decidable by the ordinary one-tape construction.

### 6.4 Fixed-coordinate atomic fibres

For a fixed \(y\in B^*\), let

\[
L_y^+=\{x\in A^*:(x,y)\in R_+\}.
\]

Fixing one tape of the supplied automaton makes this an effectively regular one-tape language. For any fixed \(v\),

\[
\{u:(u,v)\in\operatorname{At}(R)\}
=L_v^+\setminus\bigcup_{v=yt}L_y^+L_t^+.
\tag{6}
\]

There are exactly \(|v|+1\) possible cuts \(v=yt\). Thus the atomic fibre over a specified second word is effectively regular, and its finiteness is decidable. The symmetric result holds with the first word fixed. An infinite such fibre certifies non-finite-generation, but these tests do not cover every possible infinite atom set.

### 6.5 What an unbounded length difference forces on the longer tape

For a one-tape language \(K\), let \(\operatorname{Fact}(K)\) be the set of contiguous factors of its words. Write \(\pi_A\) for first-coordinate projection.

**Proposition.** Suppose \(R\) is finitely generated and contains a pair whose first word is longer than its second. Then
\[
\operatorname{Fact}(\pi_A R)=\operatorname{Fact}(K_A).
\]
The counterpart for the other tape follows by symmetry. Both languages in the equality are effectively regular, so a failed equality certifies infinitely many atoms.

**Proof.** First fix any \((u,v)\in R\) with \(|u|>|v|\). Take a large power \((u^n,v^n)\). Its padding tail on the first tape contains more complete copies of \(u\) than there are states in the input automaton. On an accepting run two copy boundaries in that tail have the same state. Pump between them. This gives accepted pairs with the second word fixed at \(v^n\) and an arbitrarily long block of consecutive copies of \(u\) in the first word.

In a factorization over a finite kit \(F\), at most \(|v^n|\) pieces can consume a second-tape letter. Their first words have uniformly bounded total length. Removing these pieces splits the factor sequence into at most \(|v^n|+1\) runs of unilateral pieces. On the first tape these runs cover the rest of the long periodic block. Some single run must cover at least \(2|u|\) consecutive letters of that block once the block is sufficiently long. Its first word lies in \(K_A\) and contains \(u\). This argument also covers \(v=\varepsilon\).

Given any \((x,y)\in R\), prepend sufficiently many copies of one positive-difference pair. The resulting pair has positive difference and its first word contains \(x\). The preceding paragraph therefore puts \(x\) in \(\operatorname{Fact}(K_A)\). Conversely \(K_A\subseteq\pi_A R\). The factor closure of a regular language is effective by taking as possible starts the accessible states and as possible ends the coaccessible states of its automaton. \(\square\)

For example, take \(R=((ab)^*\times\{\varepsilon\})\cup(\{a,b\}^*\times y^+)\). It is closed under multiplication and has positive differences. Both first-tape letters occur in \(K_A\), but \(aa\) occurs only in the larger factor language. The proposition rules out a finite kit.

### 6.6 Interval fibres on a unary tape

Suppose the second alphabet is \(\{b\}\), and every pair satisfies \(|v|\le |w|\), where \(w\) is its first word. Write \(P=\pi_A R\) and \(V(w)=\{k:(w,b^k)\in R\}\). These sets can be read by marking a single position *between* letters of \(w\). The position \(k\) is the end of the paired part of the convolution, with both endpoints allowed.

**Theorem.** There is a total decision with synthesis in each of the following cases.

1. For every \(w\in P\), \(V(w)=[l(w),|w|]\), or for every \(w\in P\), \(V(w)=[0,h(w)]\).
2. Every \(V(w)\) for \(w\in P\) is an integer interval \([l(w),h(w)]\), and the projection satisfies the following cut condition: \(u,uv,vt,t\in P\) implies \(v\in P\). In particular this covers \(P=A^*\).

The hypotheses are effective. Projection is regular. On a marked word an automaton can guess two additional positions and test whether they are valid marks on either side of a missing mark. A failure of the interval property is exactly such a witness. The required endpoint tests in case 1 are also regular. In case 2, a finite monoid recognizing \(P\) suffices to test the cut condition on the triples of realizable word images.

**Extremal costs.** Over \(P\) let \(l(w)=\min V(w)\) and \(h(w)=\max V(w)\). Their marked positions are effectively regular by guessing a smaller or larger valid position and using regular difference. Closure gives
\[
 l(xy)\le l(x)+l(y),\qquad h(xy)\ge h(x)+h(y)
 \quad(x,y\in P).
\]
For each endpoint \(g=l,h\), one can compute the regular language \(E_g\) of nonempty \(w\in P\) admitting no split \(w=xy\), \(x,y\in P\setminus\{\varepsilon\}\), with \(g(w)=g(x)+g(y)\).

To see this, annotate \(x\#y\) with the three verified marks for \(g(x),g(y),g(xy)\), ignoring the separator in the whole-word test. A finite-state machine counts one signed unit per letter before each relevant mark. Give the three counts signs so the weight of a complete path is respectively \(l(x)+l(y)-l(xy)\) or \(h(xy)-h(x)-h(y)\). Every accepting path has nonnegative total weight. Trim the graph, use one start and one final sink, and assign each state its shortest-path distance from the start. The distances exist since a useful negative cycle would give negative accepting paths. Replacing each edge weight by its weight plus the source distance minus the destination distance gives nonnegative weights. Every accepting path of original weight zero has new total weight equal to the fixed negative of the sink distance. If this target is negative there are no such paths. Otherwise a bounded counter suffices to recognize them. Empty trim graphs give the empty language directly. Project away the separator and marks and take the difference inside \(P\setminus\{\varepsilon\}\) to obtain \(E_g\).

A pair \((w,b^{g(w)})\) with \(w\in E_g\) is an atom. Any nontrivial factorization would attain the endpoint with two nonempty first words, forcing equality in the corresponding bound and the endpoint in each factor. Conversely, induction on word length gives an endpoint-attaining partition of every \(w\) into words of \(E_g\).

**Case 1.** For intervals with upper endpoint \(|w|\), test finiteness of \(E_l\). An infinite result gives infinitely many atoms. Otherwise take every valid cost on the finite list \(E_l\). The endpoint-attaining partition realizes \(l(w)\), and its upper endpoints sum to \(|w|\). The sum of integer intervals contains every integer between its endpoints. Thus these pieces generate every valid pair. For intervals starting at zero apply the same argument to \(E_h\).

**Case 2.** Reject if either extremal language is infinite. Otherwise let \(N\) bound the word lengths in both, taking \(N=0\) if both are empty. Use as kit all valid pairs of first-word length at most \(2N\). To prove sufficiency, fix a nonempty \(w\) and its partitions attaining the two endpoints. Call their sets of boundaries \(L\) and \(H\), respectively, including both ends. At each \(i\in H\), use the upper partition up to \(i\) and the lower partition from the first \(j\in L\) with \(j\ge i\). Use \(w[i:j]\) as a single piece if \(i<j\). It has length at most \(N\). Its prefix on the left, the prefix through \(j\), its suffix on the right and the suffix from \(i\) all lie in \(P\), by the two given partitions. The cut condition puts \(w[i:j]\) in \(P\). Each such partition realizes an interval of costs. The partitions at \(0\) and \(|w|\) attain \(l(w)\) and \(h(w)\), respectively.

For consecutive \(i,i'\in H\), take \(j'\) the first lower boundary at or after \(i'\). The two partitions agree before \(i\) and after \(j'\). Merge their intervening pieces into the single word \(w[i:j']\), of length at most \(2N\). Closure makes every cost previously realized on that substring valid on the merged piece. Its fibre is an interval, so this coarser partition connects the cost intervals of the two consecutive partitions. The resulting union contains every integer from \(l(w)\) through \(h(w)\). Each piece used belongs to the kit, and the identity covers the empty word. \(\square\)

### 6.7 A unary tape with a positive unilateral piece

Suppose \(B=\{b\}\) and \((\varepsilon,b^m)\in R\) for some \(m>0\). Here the words on the unary tape may have any lengths relative to their partners. The existence of such an \(m\), and one witness, are decidable on \(K_B\).

**Theorem.** Finite generation is decidable under this hypothesis, with effective extraction of the minimal kit.

**Proof.** For \(w\in A^*\) and \(r\in\mathbb Z/m\mathbb Z\), denote by \(c_r(w)\) the least \(k\equiv r\bmod m\) such that \((w,b^k)\in R\), if it exists. In that residue, multiplication by the unilateral piece gives exactly the costs \(c_r(w)+m\mathbb N\). If the input DFA has \(s\) states, every defined minimum is at most \(|w|+ms\). Otherwise the padding tail repeats a pair consisting of a state and the length modulo \(m\), and shortening that loop gives a smaller accepted cost in the same residue.

Each minimum therefore has a regular representation by a marked position of \(w\) or by its right endpoint with a bounded excess. In this representation a finite automaton checks feasibility and excludes the existence of a smaller feasible cost of the same residue by a second guessed mark or bounded excess. Closure gives
\[
 c_r(x)+c_t(y)\ \ge\ c_{r+t}(xy)
\]
whenever the two terms on the left exist, and guarantees existence on the right.

For a candidate \((w,b^{c_j(w)})\ne e\), a nontrivial factorization must use the minima of its two factor residues. Replacing a nonminimal factor by its minimum would otherwise reduce the total cost by a positive multiple of \(m\) while keeping the product valid. It follows that the candidate is decomposable exactly when some split \(w=xy\) has \(r+t=j\) and equality in the displayed inequality, with both resulting pairs nonidentity. The paths on \(x\#y\) verifying the three minima form a finite automaton as in Section 6.6. Count each bounded excess on a final transition of the corresponding verifier. Empty \(x\) or \(y\) is allowed exactly when its factor has positive cost. For each residue choice, the nonnegative-total-weight argument in Section 6.6 recognizes paths of weight zero. Erasing the separator and auxiliary annotations gives a regular test on \(w\) for decomposability of the minimum in residue \(j\).

Test finiteness of the complementary languages of words giving indecomposable minima in each of the finitely many residues. An infinite language gives infinitely many atoms. If all are finite, enumerate their pairs and add \((\varepsilon,b^m)\). Every remaining nonminimal pair is a minimum times copies of this last piece. Every decomposable minimum factors into shorter minima by total length, so induction proves generation. Checking the enumerated pieces by Section 2 yields the minimal kit, including the correct treatment of unilateral pairs over \(w=\varepsilon\). \(\square\)

In particular, a unary second tape *longer* on at least one valid pair gives a total decision. With trivial \(K_B\), Section 6.3 rules out finite generation. Otherwise the theorem applies. This leaves the nonnegative differences \(|w|-k\) as the case to investigate for arbitrary unary fibres.

### 6.8 When powers can be generated by unilateral pieces

Let \(U=K_A\times K_B\). This recognizable submonoid is contained in \(R\) because its two unilateral halves can be composed. Consider the condition
\[
 \forall r\in R\ \exists n\ge1\quad r^n\in U.
\]

**Proposition.** The condition is decidable. On the inputs satisfying it, Q35 has a total decision with synthesis.

**Proof.** Let \(\phi\) take a pair to the two transition-monoid elements of its words in deterministic automata for \(K_A,K_B\), and let \(T\) be the resulting finite product monoid. Membership in \(U\) depends only on \(\phi\). For each element of \(T\), compute its positive powers and test whether one is accepting. Its preimage is a rectangle of regular languages, so intersection with \(R\) tests whether the element actually occurs. This decides the displayed condition. In particular, every idempotent occurring in \(\phi(R)\) has its whole preimage in \(U\).

Suppose \(R=F^*\) with finite \(F\). In descriptions of a pair allow factors from \(U\) and from \(F\), and minimize the number \(k\) of factors from \(F\setminus U\). Group each of those \(k\) factors with the \(U\)-factor following it, inserting identities as needed. Up to one leading \(U\)-factor this gives a sequence of \(k\) blocks. Color each edge \(i<j\) between the \(k+1\) block boundaries by the \(\phi\)-image of the intervening product. For \(k+1\) at least the finite Ramsey number for a monochromatic triangle with \(|T|\) colors, three boundaries give a triangle of one color \(t\). Multiplicativity gives \(t^2=t\). The intervening product is in \(R\), so the segment with this image belongs to \(U\). Replacing that nonempty sequence of blocks by one \(U\)-factor contradicts minimality. Thus \(k\) is uniformly bounded.

Consequently \(R\) is a finite union of products \(U f_1 U\cdots f_k U\) of bounded length with \(f_i\in F\). Every such product is recognizable by Section 6.2. Recognizability of a supplied automatic relation is decidable. If it fails, the preceding implication rules out finite generation. If it holds, Section 6.2 decides and synthesizes the kit. [Monadic decomposability of regular relations](https://doi.org/10.4230/LIPIcs.ICALP.2019.103) \(\square\)

The hypothesis is substantive. In the request's example \(m\ge n\) the mixed element \((a,b)\) has no positive power in \(U\), even though the kit is finite.

### 6.9 A unary tape with arbitrary gaps and an additive baseline

**Theorem.** Suppose \(B=\{b\}\), every valid \((w,b^k)\) has \(0\le k\le |w|\), and \(P=\pi_A R\). Write \(V(w)=\{k:(w,b^k)\in R\}\). Suppose there is a choice \(c(a)\in\{0,1\}\) for each first-tape letter such that its additive extension satisfies \(c(w)\in V(w)\) for every \(w\in P\). Finite generation is decidable with synthesis, allowing arbitrary gaps in the fibres. The baseline hypothesis is decidable. It always holds when \(P=A^*\), since one can choose any valid cost for each individual letter and concatenate those pairs.

Represent \((w,b^k)\) by the marked word \(x\#y\), where \(w=xy\) and \(k=|x|\). The language of valid marked words is regular by switching from paired to unilateral transitions at the mark. The projection \(P\) is regular. For each candidate \(c\), a violation of the baseline condition is a rejected mark on a word in \(P\) with \(|x|=c(xy)\). Emptiness under this linear constraint is decidable from the Parikh image of a regular language. Write \(d(w,k)=k-c(w)\) for the signed deviation. It adds under composition.

**1. Test for uniform changes of cost.** Decide whether there are integers \(C\ge m\ge1\) such that every valid cost of deviation \(d\ge C\) can be lowered by \(m\) on the same word, and every valid cost of deviation \(d\le-C\) can be raised by \(m\). For a test of lowering, write \(w=xyz\), \(k=|xy|\), and \(|y|=m\). The two marks after \(xy\) and after \(x\) have regular validity tests. Hence the possible pairs \((m,d)\) for which the former is valid and the latter invalid form an effectively semilinear set by taking letter counts separately on the three blocks. For raising, use \(k=|x|\) and interchange the tests. The inequalities \(C\ge m\) and \(0\le c(w)\le|w|\) ensure that any required mark is in range. Presburger arithmetic decides whether both sets avoid their respective forbidden regions for some \(m,C\), and gives witnesses.

Failure rules out finite generation. Indeed, given any finite generating set, each tile of deviation \(j\) may be replaced by a valid pair on its same word of deviation zero. Choose \(m\) divisible by every nonzero \(|j|\), using \(m=1\) if there are none. If no positive value \(j\) occurs \(m/j\) times in a tiling, its total positive deviation is bounded by the number of distinct positive values times \(m\). For larger total deviation some such group can be reset, subtracting exactly \(m\). The negative argument is identical with signs reversed.

**2. Generate the two extreme costs in each residue.** Fix witnesses from step 1 and choose \(M\) divisible by \(m\) and every integer from 1 to \(C\). Adjoin the pair \((\varepsilon,b^M)\) to \(R\) as a generator. Because the unary coordinate is commutative, the resulting relation \(U\) consists exactly of all \((w,b^{k+iM})\) with \(k\in V(w)\), \(i\ge0\). It is automatic by guessing the end of the original second word and checking the number of extra letters modulo \(M\). A finite kit for \(R\) would give a finite kit for \(U\). Apply Section 6.7, rejecting if \(U\) has infinite rank. Retain every atom of \(U\) with nonempty first word, including atoms of cost zero. All these atoms belong to \(R\). Indeed an element newly obtained by adding a positive multiple of \(M\) to a cost on a nonempty word is decomposable. A least cost for a nonempty \(w\) in any occupied residue modulo \(M\) factors using only retained atoms. A factor \((\varepsilon,b^{iM})\), \(i>0\), could be omitted to give a smaller cost in the same residue in \(U\), whose minimum is also the minimum in \(R\).

Apply the same construction to the anti-isomorphic submonoid obtained by sending \((w,b^k)\) to \((w^{\mathrm{rev}}, b^{|w|-k})\). This relation is automatic because reversing \(x\#y\) gives \(y^{\mathrm{rev}}\#x^{\mathrm{rev}}\), with the required complementary cost. Pulling the retained atoms back gives pieces generating a largest cost in \(R\) in every occupied residue for each word. Again rejection rules out finite generation of \(R\). Take the finite set \(F\) of pieces from both tests and include every valid cost on each of their first words. This is finite since costs are bounded by first-word length.

**3. Cover all costs far from the baseline.** Let \(J\) bound the absolute deviations of the finite expanded kit \(F\), using \(J=0\) when \(F\) is empty. Put \(q=M/m\) and \(T=qJ+CM\). In an \(F\)-tiling with total deviation greater than \(T\), one can lower the cost by exactly \(M\) using \(F\) on the same tile words. If at least \(q\) tiles have deviation at least \(C\), decrease each of \(q\) such tiles by \(m\) using step 1 and the expansion of \(F\). Otherwise those tiles contribute at most \(qJ\). For every smaller positive value \(1\le j<C\), a group of \(M/j\) occurrences can be reset to the baseline. If no such group exists their total positive deviation is less than \(CM\), contradicting the assumed total deviation. The same proof raises a total deviation below \(-T\) by \(M\). Starting from the largest cost in its residue and iterating proves that every valid pair with deviation greater than \(T\) is generated by \(F\). Starting from the least cost proves the counterpart below \(-T\).

**4. Decide the remaining deviations.** For any fixed integer \(d\), put
\[
 L_d=\{w:c(w)+d\in V(w)\}.
\]
Regularity of \(L_d\) is decidable. A Parikh automaton guesses the mark \(w=xy\), verifies its regular validity condition and imposes \(|x|=c(w)+d\) on its letter counts. Its complement also has a Parikh automaton. It accepts an out-of-range value by a linear test, or guesses the mark and verifies rejection. The prescribed length makes the mark unique whenever it exists. Regular separability for two Parikh automata is decidable. Applied to complementary languages, a separator must equal \(L_d\). In the positive case enumerate finite automata until both separation inclusions hold, using emptiness of a Parikh automaton intersected with a regular language for each test. [Clemente, Czerwiński, Lasota and Paperman, ICALP 2017](https://doi.org/10.4230/LIPIcs.ICALP.2017.117)

If \(R\) is finitely generated, every \(L_d\) is regular. To see this, fix a finite kit with tile deviations of absolute value at most \(J\ge1\). In a tiling of total deviation \(d\), reset a nonempty group of nonzero deviations summing to zero whenever possible. The order of tiles is preserved and the total cost is unchanged. In the surviving list there cannot be both a positive value \(i\) occurring at least \(J\) times and a negative value \(-j\) occurring at least \(J\) times. A group of \(j\) of the former and \(i\) of the latter would sum to zero. Thus one sign has total absolute deviation at most \(J^3\), and the other at most \(J^3+|d|\). At most \(2J^3+|d|\) nonzero tiles survive. Their possible ordered lists are finite. For such a list of tile words \(w_1,\ldots,w_s\) with deviations summing to \(d\), arbitrary intervening baseline words give precisely the pattern \(P w_1 P\cdots w_s P\). Each pattern lies in \(L_d\) by closure and the baseline hypothesis. The reset argument gives the reverse inclusion in the finite union. Hence failure of any required regularity test certifies infinite rank.

Compute regular languages \(L_i\) for \(|i|\le T\) and for the finitely many additional \(i=d-d(f)\) with \(|d|\le T,\ f\in F\), rejecting on failure. Let \(L_i^+=L_i\setminus\{\varepsilon\}\). Since every cost is bounded by word length, nonidentity is exactly nonempty first word. From \(L_d^+\) at each central deviation \(|d|\le T\), subtract the following regular languages.

- For all \(i+j=d\) with \(|i|,|j|\le T\), subtract \(L_i^+ L_j^+\).
- For every \(f=(p,b^k)\in F\), subtract \(p L_{d-d(f)}^+\) and \(L_{d-d(f)}^+ p\).

Every subtraction witnesses a proper valid cut. Conversely, in any nontrivial decomposition either both factors have central deviation or one has deviation outside this range. In the latter case step 3 factors that factor over \(F\). Use its first piece if it was the left factor, or its last piece if it was the right factor. The remaining product is valid and nonidentity. The resulting language is exactly the first words of atoms of deviation \(d\). An infinite language gives a negative answer. Otherwise enumerate these central atoms and adjoin them to \(F\). Every outside atom belongs to \(F\) by step 3, so the result generates \(R\). Section 2 prunes it to the minimal kit. This completes the algorithm.

**Additive baselines on a submonoid.** More generally the algorithm applies whenever the projection itself admits a homomorphism \(c:P\to\mathbb N\) with \(c(w)\in V(w)\) on all of \(P\). This hypothesis can be tested after a necessary preliminary check. The projected submonoid \(P\) is regular. Its one-tape atoms form the regular language \(P_+\setminus P_+P_+\). Infinitely many projected atoms rule out finite generation of \(R\), since a finite kit would project to a finite generating set. Otherwise enumerate the projected atoms \(H\). Enumerate the finitely many assignments \(c(h)\in V(h)\) for \(h\in H\). For each, use a finite automaton parsing words into \(H\)-blocks and recording \(c(h)\) at the end of each block. Two copies reading the same word can disagree on total cost exactly when their product has a joint accepting path of nonzero weight difference. This is decidable by the Parikh image of paths. An assignment passing this test gives a well-defined additive \(c\) on \(P\), valid by composition of the chosen pairs. Every valid additive section occurs among the assignments, including the empty assignment for \(P=\{\varepsilon\}\).

For this version each letter-count test involving \(c(w)\) is performed with an additional accepting \(H\)-parse of the **whole word**, summing its transition costs. In step 1 the parse runs across both guessed marks. In step 4 the complement of \(L_d\) also includes the regular language outside \(P\). All parses of a given word in \(P\) have the same cost, so these Parikh tests are exact. The reset and concatenation arguments use additivity only on \(P\). In particular the theorem applies to every finitely generated projection with unique factorization over its atoms. Failure to find an additive section on a finitely generated projection leaves the general unary problem undecided by this test.

The same decision works if an additive baseline is valid for **all sufficiently long words** of \(P\). To test this version when \(P=H^*\) is finitely generated, allow each proposed \(c(h)\) any value in \([0,|h|]\) and check independence of parsing as before. For each well-defined assignment, the words in \(P\) on which the baseline cost is invalid have a Parikh automaton. Their possible lengths are effectively semilinear by projecting the transition counts of accepting paths subject to its terminal constraints. Test boundedness and, on success, choose \(N\ge1\) greater than every exceptional length. The tested range covers every additive eventual baseline, since on \(h^n\) for large \(n\) its value \(n c(h)\) must lie between zero and \(n|h|\).

Apply the theorem to \(R_N=\{e\}\cup\{(w,b^k)\in R:|w|\ge N\}\). Its projection has the required everywhere-valid baseline. Finite generation of \(R_N\) is equivalent to that of \(R\). One direction adjoins the finitely many valid pairs on shorter words. For the other, suppose \(R\) has a finite kit with first-word lengths bounded by \(D\). Its positive tiles all consume at least one letter. In a tiling of a word of length at least \(N\), finish each block as soon as it reaches length \(N\) and attach any final short remainder to the preceding block. Every block has length between \(N\) and \(2N+D\), so the valid pairs in this finite range generate \(R_N\). The identity-only case requires no blocks. Thus the cutoff can be implemented and the final kit for \(R\) obtained effectively.

For a positive control with gaps, take all \((w,b^k)\) with \(k\le|w|\) even. The baseline can be zero, and the single letters at cost zero together with all bigrams at cost two generate it. For a negative control on \(A=\{a,s\}\), take all costs \(k\le |w|\) with \(k\equiv |w|_a\bmod2\). This automatic submonoid has the baseline \(c(w)=|w|_a\), but all \((as^na,\varepsilon)\) are atoms. In a proper cut with total cost zero both costs would be zero, whereas each nonempty side of that word at any interior cut has one \(a\). These controls have full first projection and neither has a nonidentity second-tape unilateral pair.

### 6.10 A bounded least cost without an additive choice

Retain the unary shorter-tape model of Section 6.9. There is also a total decision if some \(K\ge0\) satisfies \(\min V(w)\le K\) for every \(w\in P\). The hypothesis is decidable. Mark a feasible cost and exclude every smaller feasible mark on the same word by regular projection and difference. The set of positions of the remaining marks has effectively semilinear lengths, giving either a bound or unboundedness. The anti-isomorphism of Section 6.9 gives the same result when \(|w|-\max V(w)\) is uniformly bounded.

**Proof.** First decide whether some \(D\ge m\ge1\) allows the cost of every valid pair of cost at least \(D\) to be lowered by \(m\) on its same word. The regular two-mark and Presburger test of Section 6.9 applies with \(d=k\). This is necessary for a finite kit. Given such a kit with maximum tile cost \(J\), group consecutive tiles until their total cost first exceeds \(K\), then start the next group. A complete group has cost in \([K+1,K+J]\) and the final remainder costs at most \(K\). Each complete group can be replaced on its word by a valid cost at most \(K\). Fix one such replacement per group. The saving is between 1 and \(K+J\). Take \(m\) divisible by all those positive integers. In any tiling of sufficiently large total cost there are enough groups that some saving \(i\) occurs at least \(m/i\) times. Replace those groups to save exactly \(m\). If \(J=0\) the necessary condition holds vacuously above zero.

Reject on failure. Otherwise choose \(M\) divisible by \(m\) and by all integers from 1 to \(K+D\). The reversed complementary-cost hull at modulus \(M\), as in Section 6.9, either rules out finite generation or supplies a finite set generating the greatest cost in each occupied residue. Expand its tile words to all their valid costs. Use Section 6.4 to test the atomic fibres at all costs \(0,\ldots,K\), rejecting if any is infinite. Add their atoms to the kit. These atoms generate **all** valid pairs of cost at most \(K\) since costs are nonnegative and additive. Call the resulting finite set \(G\), with maximum cost \(J'\) (zero if empty).

There is an effective \(T\) such that any \(G\)-tiling of total cost greater than \(T\) can be replaced by a \(G\)-tiling on the same word costing exactly \(M\) less. Put \(q=M/m\). With at least \(q\) tiles costing at least \(D\), lower \(q\) of them by \(m\). For tiles from the expanded extremal kit this variant is in \(G\). For added low-cost atoms the lowered pair still has cost at most \(K\) and hence is generated by \(G\). Otherwise there are fewer than \(q\) such large tiles. They cost at most \(qJ'\) in total and separate the remaining tiles into at most \(q\) runs. Within each run, group consecutive tiles until their cost first exceeds \(K\). Each complete group costs at most \(K+D\), and all incomplete remainders cost at most \(qK\) in total. A complete group can be reset to a cost at most \(K\), using \(G\), with a saving \(i\) between 1 and \(K+D\). If no saving occurs \(M/i\) times, there are at most \((K+D)M\) complete groups. Thus \(T=q(J'+K)+(K+D)^2 M\) suffices. Above this threshold some selection saves exactly \(M\).

Starting from the maximum in its residue now generates every valid cost greater than \(T\). For the other costs test the finitely many atomic fibres with Section 6.4. An infinite fibre certifies infinite rank. Otherwise their atoms together with \(G\) contain every atom, so they give the desired finite kit. The proof permits arbitrarily long stretches of zero-cost tiles between positive costs. A replacement of a whole group uses the synthesis for its bounded output cost and places no bound on its first-word length. \(\square\)

### 6.11 A finite unary kit outside the baseline and endpoint tests

Let the first alphabet be \(\{x,y\}\) and denote a second word by its cost, the number of copies of \(b\). Take the submonoid generated by the following finite kit.

| First word | Allowed costs for this tile |
| --- | --- |
| \(x\) | \(0,1\) |
| \(xy\) | \(0\) |
| \(yx\) | \(2\) |
| \(yy\) | \(0,1,2\) |
| \(yyy\) | \(0,1,2,3\) |

Its projection is \(P=\{x,xy,yx,yy,yyy\}^*\). For \(w\in P\), let \(i\) be the number of consecutive \(yx\) blocks at its start and \(j\) the number of consecutive \(xy\) blocks at its end, taking each run maximal. Then its fibre is exactly
\[
 V(w)=[2i,\ |w|-2j]\cap\mathbb Z.
\]

**Proof.** At an initial \(yx\) the only possible first tile is \(yx\). At a terminal \(xy\) the only possible last tile is \(xy\). These forced tiles are disjoint on any word with a parsing. They contribute \(2i\) and zero respectively. The remaining word, if nonempty, begins with \(x\) or \(yy\) and ends with \(x\) or \(yy\). Each maximal run of at least two \(y\)'s splits into \(yy\) and \(yyy\) tiles and realizes every cost from zero to its length. Between those runs, each nonempty segment starts and ends with \(x\) and has only isolated \(y\)'s. Cutting between adjacent \(x\)'s gives blocks \(x(yx)^n\). For \(0\le h\le n\), the parsing \((xy)^h x (yx)^{n-h}\) gives costs \(2(n-h)\) and \(2(n-h)+1\). These cover every integer from zero to the block length. Summing the independent intervals proves the formula.

The relation is automatic. In the marked-word representation of Section 6.9, the cost mark must lie at or after the end of the initial run and at or before the start of the terminal run. Those boundaries can be marked and verified by finite automata, and membership in \(P\) is regular.

The words \((yx)^n\) have the single cost \(2n\), while \((xy)^n\) have the single cost zero. Thus both the least cost and the deficit from length to greatest cost are unbounded. An additive baseline valid even just on all sufficiently long words would force \(c(yx)=2\) and \(c(xy)=0\) by taking powers. But \(x\cdot yx=xy\cdot x\) in \(P\) forces \(c(yx)=c(xy)\). Finally \(x,xy,yx\) belong to \(P\) while \(y\) does not, so the cut hypothesis of Section 6.6 also fails. The explicit kit and fibre formula establish that each failed hypothesis is compatible with finite generation.

## 7. Atoms need not be automatic under the promise

Let \(A=\{a,b,\#\}\), \(B=\{c\}\), and define

\[
S_1=\{(\#a^n,\varepsilon):n\ge0\},
\qquad
S_2=\{(\#b^m,c^m):m\ge0\}.
\]

Set

\[
R=\{e\}\cup S_1\cup S_2
\cup\{(u,v):u\text{ has at least two }\#\text{ letters}\}.
\tag{7}
\]

**Automaticity.** The convolution language of \(S_1\) is

\[
(\#,\square)(a,\square)^*.
\]

For \(S_2\), it is

\[
\{(\#,\square)\}
\cup
(\#,c)(b,c)^*(b,\square).
\]

The last relation in (7) is recognizable, hence automatic: it imposes a regular condition on the first word and no condition on the second word. The finite union is automatic.

**Closure.** Every nonidentity member has at least one \(\#\) in its first word. The product of two nonidentity members therefore has at least two and belongs to the last relation in (7). Products with \(e\) are unchanged. Thus this is a promised input.

Restrict to the recognizable relation

\[
K=\{(\#a^n\#b^m,c^k):n,m,k\ge1\}.
\]

A pair in \(K\) can factor nontrivially only into two factors each having one \(\#\). Each such factor must belong to \(S_1\cup S_2\) and must start its first word with \(\#\). Hence the first-word cut is forced to lie immediately before the second \(\#\). Since \(n,m\ge1\), the two factors must be

\[
(\#a^n,\varepsilon)
\quad\text{and}\quad
(\#b^m,c^m).
\]

Consequently,

\[
K\cap R_+R_+
=\{(\#a^n\#b^m,c^m):n,m\ge1\}.
\tag{8}
\]

Intersect the convolution language of (8) with the regular language

\[
(\#,c)(a,c)^+(\#,c)(b,\square)^+.
\]

The second word ends at the second \(\#\), so its length is \(n+2\). Equation (8) then forces \(m=n+2\). The intersection is exactly

\[
\{(\#,c)(a,c)^n(\#,c)(b,\square)^{n+2}:n\ge1\}.
\tag{9}
\]

This language is not regular: for a sufficiently long word, pumping a DFA loop within the first repeated block changes its length without changing the length of the final repeated block, violating their difference of two. Thus \(R_+R_+\) is not automatic.

If \(\operatorname{At}(R)\) were automatic, then

\[
R_+R_+=R_+\setminus\operatorname{At}(R)
\]

would be automatic by Boolean closure, a contradiction.

This example disproves the claim that the submonoid promise makes the full atom relation automatic. It does not prove undecidability: all members of \(S_1\) are already unilateral atoms, so its failure of finite generation has a direct certificate.

### 7.1 Testing atoms within a specified region

Independent bounds on the shapes of the two words give a decision procedure. An arbitrary regular constraint on their convolution can make even the existence of one atom undecidable.

**Proposition.** Fix nonempty words \(a_1,\ldots,a_k\) on the first tape and \(b_1,\ldots,b_j\) on the second. One can compute a Presburger formula for the exponent tuples whose pair
\[
(a_1^{m_1}\cdots a_k^{m_k},\,b_1^{n_1}\cdots b_j^{n_j})
\]
is an atom of \(R\).

**Proof.** Both \(R_+\) and \(R_+R_+\) have effective asynchronous finite automata. For the product, join the final states of the first machine to the initial states of the second by empty transitions. For either machine, split transition labels into single-tape letter steps, retaining intermediate control states. On each tape, simultaneously parse its word as a product of the displayed powers. A finite-state parser chooses when to advance to the next block at a copy boundary and records one event of that block's type for each completed copy. Empty blocks are allowed. The Parikh image of the resulting regular accepting-path language, projected to the copy events, gives an effective semilinear set of exponent tuples. Conversely, every accepting run and every prescribed parsing of its two words can be combined, so this set contains *all* exponent tuples for an accepted pair. Thus even an ambiguous bounded expression causes no problem. Subtract the two tuple sets in Presburger arithmetic to obtain precisely the asserted atoms. \(\square\)

Total length is a linear form in these exponents. Its boundedness is a Presburger sentence, and a successful bound permits enumeration by Section 2. This also decides Q35 whenever a finite family of such rectangles covers an automatic superset of its atoms, for example \(C_D\) from Section 5. Coverage by a proposed family is decidable by regular inclusion. Whether every infinite atom set has such a rectangle witnessing its infinitude requires a separate argument.

**Theorem.** There exists a fixed promised automatic submonoid \(S\) for which each of the following questions about an input convolution automaton \(D\) is undecidable.

1. Does \(D\) contain any atom of \(S\)?
2. Does \(D\) contain only finitely many atoms of \(S\)?

This holds even when every pair accepted by \(D\) belongs to \(S\).

**Proof.** Use a payload alphabet \(\Gamma=\{0,1,!,t\}\) and two fresh first-tape markers \(c,d\). Let \(S=\{e\}\cup P\cup Q\cup J\), where
\[
\begin{aligned}
P &= \{(c,z):z\in\Gamma^*\},\\
Q &= \{(du,w):u,w\in\Gamma^*,\ |u|=|w|,\ u\ne w\},\\
J &= \{(x,v):x\text{ contains at least two markers},\ v\in\Gamma^*\}.
\end{aligned}
\]
Here \(x\) ranges over \((\Gamma\cup\{c,d\})^*\). Each set is automatic. In particular \(Q\) is obtained from a length-preserving automatic relation by fixed left multiplication. Each nonidentity pair contains a marker on its first tape, so the product of any two such pairs lies in \(J\).

For \(u,v\in\Gamma^*\) with \(|u|\le |v|\), consider \((cdu,v)\in J\). Its left word has precisely two markers, which forces any nontrivial factorization to have one marker in each factor. Only \(P\) can start with \(c\), so the first cut on the left is immediately after \(c\). The second factor belongs to \(Q\) precisely when the suffix of \(v\) of length \(|u|\) differs from \(u\). Hence
\[
(cdu,v)\in\operatorname{At}(S)
\quad\Longleftrightarrow\quad
u\text{ is a suffix of }v.
\]
This includes \(u=\varepsilon\), for which there is no unequal word of the same length.

Barceló, Figueira and Libkin prove that deciding whether a given right-padded automatic relation contains a suffix pair is undecidable. The alphabet can be binary by uniform fixed-length coding, and interchanging the two tapes interchanges the conventions for the order of the suffix test. [Theorem 5.1 and its proof](https://arxiv.org/pdf/1304.4150)

Given that binary relation \(T\), intersect it with \(|u|\le|v|\), then prefix \(cd\) on the first tape. These effective operations give the region \(D\) for the first reduction. For the second, first form
\[
T'=\{(u\,!\,t^i,v\,!\,t^j):(u,v)\in T,\ i,j\ge0\}.
\]
To recognize this region, check each tape's marker and tail independently and feed padding to the \(T\)-automaton on each tape starting at its marker. Stop that simulation before the first column where both payloads have ended. The letters \(!,t\) are fresh for \(T\). Consequently \(u\,!\,t^i\) is a suffix of \(v\,!\,t^j\) exactly when \(i=j\) and \(u\) is a suffix of \(v\). Apply the same length filter and first-tape prefix to \(T'\). Each original witness gives infinitely many distinct atoms in the resulting region, and absence of a witness gives an empty intersection. This proves both claims. \(\square\)

Every element of \(P\) is already an atom because it has exactly one marker. The global answer for \(S\) is therefore always negative. The variable input in this theorem is the region \(D\). Converting regional undecidability into a reduction for Q35 would require varying the promised submonoid and controlling its atoms outside the region as well.

### 7.2 Why changing just a bounded number of marker layers is insufficient

Suppose a designated first-tape letter has additive count \(g\). Assume every pair of grade \(g\ge k\) is valid, for a fixed \(k\ge1\), and that there is a decision and synthesis procedure for the grade-zero submonoid. These assumptions give a total decision for \(R\).

Indeed the grade-zero atoms are atoms of \(R\). If they are infinite, stop. Otherwise proceed in increasing grades \(m=1,\ldots,2k-1\). Let \(F_{<m}\) be all atoms already found, and \(F_0\) the grade-zero atoms. Within the automatic grade-\(m\) slice, the decomposable pairs are precisely those in
\[
 \bigcup_{f\in F_{<m}} fR_+
 \quad\cup\quad
 \bigcup_{f\in F_0}R_+ f .
\]
In a nontrivial factorization with first factor of grade less than \(m\), take its first atom. If the first factor has grade \(m\), take the last atom of the grade-zero second factor. Both choices leave a nonidentity remainder. The reverse implication follows from membership in the displayed products. Fixed left multiplication is automatic by Section 3. For fixed right multiplication one can guess where the prescribed suffix begins on each tape, checking those letters and supplying padding to the prefix verifier on a tape that has reached its cut. Thus the remaining atoms at this grade have an effective regular language. Test finiteness and enumerate or return a negative answer. Finally every pair of grade at least \(2k\) splits on its first tape just after its \(k\)-th marker, putting the entire second word in either factor. Both resulting grades are at least \(k\). This exhausts all grades. The same proof applies if \(g\) counts occurrences of letters in a fixed marker set.

In the fixed example of Section 7.1 the unrestricted grade-two region enforces the promise, and the grade-one atoms already decide global finite generation. This grade argument explains the same issue even if the lower layers of a proposed example have nontrivial finite kits.

### 7.3 Checking the input promise is undecidable

The equivalence in Section 4.2 does not require a test for the promise. In fact, no such test exists, even on inputs containing \(e\).

**Proof.** Given a right-padded automatic relation \(T\subseteq\Gamma^*\times\Gamma^*\), use the suffix-intersection problem from Section 7.1. Adjoin distinct fresh first-tape letters \(c,d\). Form the automatic relation
\[
 S=\{e\}\cup P\cup Q\cup J,\quad
 P=\{(c,z):z\in\Gamma^*\},\quad Q=\{(du,u):u\in\Gamma^*\},
\]
where \(J\) consists of all pairs with at least two markers on the first tape. Here \(Q\) is a fixed left translate of the diagonal. Let
\[
 L_T=S\setminus\{(cdu,v):(u,v)\in T\}.
\]
This difference is effective by fixed-prefix multiplication. Every product of nonidentity elements of \(S\) lies in \(J\). Consequently a failure of closure in \(L_T\) must land in the displayed exceptional set. Such a product contains exactly two markers. Its two factors therefore have one marker each, and the first letters force them to be from \(P\) and \(Q\), in that order. Explicitly they must be \((c,z),(du,u)\), and their product is \((cdu,zu)\). Conversely these factors survive for every \(u,z\). Thus closure fails precisely when \(T\) contains a pair \((u,v)\) with \(u\) a suffix of \(v\). This condition is undecidable by the cited suffix theorem. \(\square\)

In particular there is no effective construction assigning every convolution automaton another such automaton for a submonoid while preserving the relation on every promised input. Equality with its proposed output would decide the promise. In the reduction above every member of \(P\) is an atom on the promised instances, so all those instances have infinite rank. Deciding the promise and deciding finite generation under the promise are distinct obligations.

## 8. Removing unilateral end factors does not bound the remaining differences

The following finitely generated recognizable example rules out another potential shortcut.

Let

\[
H=\{a,aba,abab,abbb,bb\},\qquad P=H^*,
\]

and

\[
F=\{(h,\varepsilon):h\in H\}
\cup\{(b,y),(\varepsilon,y)\}.
\]

Then \(R=F^*\) is the recognizable relation

\[
R=(P\times y^*)
\cup(PbP\times y^+)
\cup(\{a,b\}^*\times y^{\ge2}).
\tag{10}
\]

To verify (10), put \(Q=\{a,ab,bb\}\). Parsing a word from the right gives

\[
\{a,b\}^*=Q^*\cup bQ^*.
\]

Indeed, a final \(a\) is parsed alone; a final \(b\) with a preceding letter is parsed as \(ab\) or \(bb\). Only a single initial \(b\) can remain.

Next, parse any sequence of \(Q\)-words from the left. Whenever the next word is \(ab\), pair it with the following \(Q\)-word, if one exists. These pairs are \(aba,abab,abbb\), all in \(H\). The other \(Q\)-words, \(a\) and \(bb\), are already in \(H\). Only a final \(ab\) can remain. Thus

\[
Q^*=P\cup Pab.
\]

Since \(a\in P\), these identities imply

\[
\{a,b\}^*=P\cup bP\cup Pb\cup bPb.
\]

Every first word therefore needs at most two uses of the mixed generator \((b,y)\). Extra \(y\)'s are supplied by \((\varepsilon,y)\). Zero mixed uses give exactly \(P\); one gives \(PbP\). This proves (10).

For every \(n\ge2\), consider

\[
r_n=(ba^nb,y^2).
\]

It belongs to \(R\), since

\[
r_n=(b,y)(a,\varepsilon)^n(b,y).
\]

The first word has no nonempty prefix in \(P\): the only word of \(H\) starting with \(b\) is \(bb\), whereas it starts with \(ba\). It also has no nonempty suffix in \(P\), as inspection of the possible final words from \(H\) shows. In particular, it is in neither \(P\) nor \(PbP\).

Removing a nonempty unilateral second-coordinate factor from either end would leave at most one \(y\), and (10) would then require the first word to belong to \(P\) or \(PbP\). This is impossible. Removing a unilateral first-coordinate factor is excluded by the prefix and suffix observations.

Therefore \(r_n\) has no nonidentity unilateral factor at either end, but

\[
|ba^nb|-|y^2|=n
\]

is unbounded. The relation nevertheless has the seven generators in \(F\). A test that treats unbounded differences after unilateral end removal as a negative certificate is unsound.

### 8.1 Both signs of length difference can retain an unbounded comparison

The power hypothesis of Section 6.8 cannot be replaced by the existence of positive and negative differences. There is a finite kit over two binary tapes whose automatic relation disagrees with every recognizable relation even on the region \(|u|>|v|+D\), for each fixed \(D\).

Let \(\Sigma=\{a,b\}\), \(H=\{a,ab,bb,bbb\}\) and \(z=ba\). Use the words of \(H\) as unilateral generators on each tape and include all sixteen pairs in \(\Sigma^2\times\Sigma^2\) as mixed generators. Let \(K(w)\) be the set of possible numbers of mixed pieces in a single-tape parsing of \(w\), where a mixed piece may be any bigram. Then
\[
 (u,v)\in R\quad\Longleftrightarrow\quad K(u)\cap K(v)\ne\varnothing .
\]
Indeed matched bigrams can be paired in order, because all sixteen pairs are available. All intervening unilateral pieces can be used independently.

To compute \(K(w)\), first observe that
\[
 H^*=\{\varepsilon\}\cup a\Sigma^*\cup bb\Sigma^* .
\]
In a word starting with \(a\) or \(bb\), each maximal run of at least two \(b\)'s splits into words of lengths two and three. A singleton run can use its preceding \(a\) to make \(ab\). The remaining \(a\)'s are generators. Conversely, every nonempty product starts with \(a\) or \(bb\). In particular the nonempty part is a right ideal, and every even-length prefix of a word in \(H^*\) belongs to \(H^*\).

Write \(w=z^k p\) with \(k\) maximal. The initial \(k\) bigrams are forced to be mixed because no \(H\)-word can begin a parsing at \(ba\). The remainder is empty, belongs to \(H^*\), or is the single letter \(b\). The last case has no parsing. For even \(|p|\), every even prefix of \(p\) parses unilaterally, and its complement parses in mixed bigrams. Thus \(K(w)=[k,|w|/2]\).

For odd \(|p|\) with \(p\in H^*\), let \(s\) be the smallest length of an odd \(H\)-word occurring in \(p\) after an even-length prefix. The first odd piece in any parsing starts at such a position, so an occurrence exists and any parsing has at most \((|p|-s)/2\) mixed pieces in \(p\). Take a shortest occurrence and write \(p=xhy\) there, with \(x,y\) both even in length. One may parse any even prefix of \(x\) unilaterally and the rest in mixed bigrams. One may also absorb any even prefix of \(y\) into the unilateral parsing that begins with \(h\), since \(H^*\setminus\{\varepsilon\}\) is a right ideal. Parse the rest of \(y\) in mixed bigrams. These choices realize all counts from zero to \((|p|-s)/2\). Therefore \(K(w)=[k,(|w|-s)/2]\). With \(s=0\) in the even case, all nonempty intervals have the same formula and \(s\in\{0,1,3\}\).

These formulae give a convolution automaton. The end of the maximal initial \(z^k\) and the value of \(s\) have regular one-tape tests, including the parity check at a candidate occurrence in \(p\). Interval intersection asks whether \(2k(u)+s(v)\le |v|\) and \(2k(v)+s(u)\le|u|\). Each compares a marked prefix on one tape with the length of the other tape up to an offset of at most three.

For \(u_k=z^k a^{2k}\) and \(v_m=a^{2m}\) the respective intervals are \([k,2k]\) and \([0,m]\). Thus \((u_k,v_m)\in R\) exactly when \(k\le m\). For \(D<k<l\), testing both \(u_k\) and \(u_l\) against \(v_k\) gives different answers and both pairs have first word longer by more than \(D\). Any relation agreeing on that region must consequently have infinitely many distinct rows. A finite union of rectangles has only finitely many rows, since the set of rectangles whose first component contains a given word determines its entire row. This proves the claim.

## 9. The controls in the request

For

\[
R=\{(a^m,b^n):m\ge n\ge0\},
\]

every pair has the factorization

\[
(a^m,b^n)=(a,b)^n(a,\varepsilon)^{m-n}.
\]

Both displayed generators are atoms, so they form the unique minimal kit. This also shows why unequal coordinate lengths alone cannot be a negative test when unilateral pairs exist.

For \(W=(ab^*c)^*\) and a letter-for-letter renaming \(\rho\), put

\[
R=\{(w,\rho(w)):w\in W\}.
\]

Every valid factor has equal coordinate lengths. A nonempty word in \(W\) splits at its block boundaries, and an individual block \(ab^nc\) has no nonempty proper prefix in \(W\). Therefore

\[
\operatorname{At}(R)
=\{(ab^nc,\rho(ab^nc)):n\ge0\}.
\]

This is an infinite set, so no finite kit exists despite the automatic input.

## 10. Exact remaining obligation

The general problem would be settled by either of the following:

1. A total procedure deciding whether some \(N\) satisfies (3), equivalently whether some \(D\) satisfies (5), with a proof of termination on negative instances; or
2. A computable reduction from an undecidable problem to automata whose recognized relations always satisfy the identity and multiplication-closure promises, with a proof of both directions of the finite-generation equivalence.

Section 4.2 also gives an equivalent route through the growth of minimal kit cardinality on positive inputs. No computable majorant or proof excluding all such majorants is established here. The following statements do not replace that obligation:

- Atomhood of each specified finite pair is decidable.
- Every proposed finite kit or numerical bound is decidably checkable.
- The positive semidecision terminates on every positive input.
- The general atom relation can fail to be automatic.
- Inclusion or boundedness is undecidable in a larger class of rational transducers.

In particular, the known undecidability of unknown resynchronization bounds for one-way nondeterministic transducers [4] is not a reduction for this problem. It concerns containment of two transducers modulo an unknown resynchronizer, rather than finite generation of one supplied synchronous submonoid.

All positive procedures above use automaton states only to perform the decision or certificate check. The returned proof pieces are concrete members of \(R\), and their intermediate products belong to \(R\) by the promised closure. They do not introduce auxiliary proof judgments. The missing result concerns total decidability for the full promised class.

## References

[1] Ashley Clayton. *On finitary properties for fiber products of free semigroups and free monoids*. Semigroup Forum 101 (2020), 326–357. Lemma 4.3 gives the atom argument for fibre products; Theorem 5.6 gives a finite-generation decision for fibre products over free monoids, not for arbitrary automatic submonoids. <https://doi.org/10.1007/s00233-020-10127-0>

[2] María Emilia Descotte, Diego Figueira, and Santiago Figueira. *Closure Properties of Synchronized Relations*. STACS 2019, article 22. <https://doi.org/10.4230/LIPIcs.STACS.2019.22>

[3] Emanuele D’Osualdo, Roland Meyer, and Georg Zetzsche. *First-order logic with reachability for infinite-state systems*. LICS 2016. Fact 3.11 states product closure with a recognizable right factor and with a length-preserving automatic left factor. <https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/DOMZ-lics16.pdf>

[4] Denis Kuperberg and Jan Martens. *Regular Resynchronizability of Origin Transducers Is Undecidable*. MFCS 2020, article 58. Theorem 20 and Corollary 25 concern unknown resynchronization bounds and are not a finite-generation theorem for the input class in Q35. <https://doi.org/10.4230/LIPIcs.MFCS.2020.58>
