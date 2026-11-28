# Q37 — Finite bridge generation is undecidable

**Status: resolved.** The requested general recognition algorithm does not exist. This holds for fixed alphabets and fixed independence relations, with every input produced by the reduction satisfying the submonoid promise.

The proof below constructs, from a binary Post correspondence problem (PCP) instance, a finite asynchronous automaton for a relation R such that

\[
\boxed{
R\text{ is finitely generated}
\iff
\text{the PCP instance has no solution}.
}
\]

In every finitely generated instance produced by the construction, the same explicitly specified set H of 25 valid pairs generates R. In every other instance, one PCP solution gives an explicit infinite family of indecomposable valid pairs. The only external undecidability theorem used is Post's theorem for nonempty binary tile words and nonempty tile sequences [1]. All subsequent reductions are proved here.

## 1. What the bridge calculus generates

Let M_A and M_B be the two trace monoids, and let 1 denote the pair of their identities. Multiplication below is componentwise multiplication in M_A × M_B.

For any F ⊆ R, composition and the two adjacent-exchange calculi derive exactly the pairs whose traces belong to F*. Indeed, a composition multiplies traces and an exchange preserves a trace. Conversely, an expression as a product of elements of F gives a derivation, and the completeness of adjacent exchanges permits any word representative of its resulting traces. Since R is a submonoid, every completed product in such a derivation belongs to R.

Define

\[
\lambda(a,b)=|a|+|b|.
\]

Exchanges preserve each length, λ is additive, and λ(r) = 0 exactly when r = 1. Define

\[
\operatorname{At}(R)=
\{r\in R\setminus\{1\}:
\nexists x,y\in R\setminus\{1\}\ (r=xy)\}.
\]

Every generating set includes At(R): a product of two or more nonidentity generators would decompose the element. Conversely, induction on λ shows that At(R) generates R. If a nonidentity element is not an atom, split it into two nonidentity factors of strictly smaller λ and apply induction. Consequently,

\[
R\text{ is finitely generated}
\iff
\operatorname{At}(R)\text{ is finite}.
\tag{1}
\]

Thus the atoms are the unique minimal generating set. Membership and atomicity of an individual pair remain decidable as described in the request: for a fixed total length there are finitely many word representatives and finitely many possible factors. The issue is deciding finiteness of the entire atom set.

## 2. Fixed alphabets and the exact independence relations

Use the left alphabet

\[
A=\{x_0,x_1,y_0,y_1\}
\]

with precisely the independent ordered pairs

\[
I_A=
\{(x_i,y_j),(y_j,x_i):i,j\in\{0,1\}\}.
\tag{2}
\]

There are no other independent pairs. In particular, x₀ and x₁ are dependent, and y₀ and y₁ are dependent. The independence graph is K₂,₂.

For a binary word u, write x(u) for the word obtained by replacing each bit i by x_i; define y(v) similarly. Every left trace has a word representative x(u)y(v), and

\[
[x(u)y(v)]=[x(u')y(v')]
\iff u=u'\text{ and }v=v'.
\]

To verify this, exchanges preserve the order of the x-letters and the order of the y-letters; conversely, all y-letters can be exchanged past all subsequent x-letters. Therefore

\[
M_A\cong\{0,1\}^*\times\{0,1\}^*.
\]

Use the right alphabet

\[
B=\{s,d,\#,e,\alpha,\tau,\beta\},
\qquad I_B=\varnothing.
\tag{3}
\]

The symbols s and e are letters, not identity notation. The right monoid is free.

For compactness, write

\[
\langle u,v;w\rangle
:=([x(u)y(v)],w).
\]

This notation denotes one cross-language pair; u and v specify the two ordered binary projections of its left trace. It is not a three-language extension of the proof rules. In this notation,

\[
\langle u,v;w\rangle\langle u',v';w'\rangle
=\langle uu',vv';ww'\rangle.
\tag{4}
\]

Let \(\widehat w=\langle\varepsilon,\varepsilon;w\rangle\).

## 3. A fixed automaton recognizing inequality

Consider a six-state automaton with states

\[
E=0,\quad P_0=1,\quad P_1=2,\quad D=3,\quad L=4,\quad R=5.
\]

Its initial state is E and its final states are D, L, R. For each bit a ∈ {0,1}, include these transitions; each row specifies two transitions as a varies.

| Source | Binary pair label | Target |
|---|---|---|
| E | (a, ε) | P_a |
| P_a | (ε, a) | E |
| P_a | (ε, 1−a) | D |
| D | (a, ε) | D |
| D | (ε, a) | D |
| E | (a, ε) | L |
| L | (a, ε) | L |
| E | (ε, a) | R |
| R | (ε, a) | R |

There are 18 transitions, each reading exactly one binary letter in total. The accepted relation is

\[
T=\{(u,v):u\ne v\}.
\tag{5}
\]

**Proof.** Returning from P_a to E reads the equal pair (a,a), so successive returns read equal prefixes. Entering D reads unequal bits at the next position, after which its loops read arbitrary suffixes of the two words. Entering L reads a nonempty suffix only on the first word; entering R reads a nonempty suffix only on the second word. These three cases describe exactly unequal words: either their first differing position exists or one is a proper prefix of the other. The state E is not final, so equal words are rejected. ∎

This is an auxiliary automaton used to define finite word pairs. Its states will not be states of the bridge proof language.

## 4. Encode accepting paths using 22 fixed word pairs

Put

\[
P=d^6\#.
\]

Define the fixed finite set G as follows:

\[
\begin{aligned}
G={}&\{\widehat s\}\\
&{}\cup\{\langle a,b;d^{6-p}\#d^q\rangle:
          p\xrightarrow{(a,b)}q\text{ is a transition above}\}\\
&{}\cup\{\widehat{d^{6-f}e}:f\in\{3,4,5\}\}.
\end{aligned}
\tag{6}
\]

It has 1 + 18 + 3 = 22 distinct members. Every right word in G is nonempty. The three finish words are d³e, d²e, and de.

For binary words u,v define

\[
\kappa(u,v)=
\langle u,v;\ sP^{|u|+|v|}d^6e\rangle.
\tag{7}
\]

**Lemma.**

\[
\boxed{\kappa(u,v)\in G^*\iff u\ne v.}
\tag{8}
\]

**Proof.** Suppose κ(u,v) is a product over G and put N = |u| + |v|. Its right word starts with s, ends with e, and has exactly N copies of #. Therefore its factorization must consist of the start pair, N transition pairs, and one finish pair, in that order. The start pair is the only generator with s. The finish pairs are the only generators with e. Every other generator has one #, and all generators have nonempty right words.

For N > 0, write the transition state indices as

\[
(p_1,q_1),\ldots,(p_N,q_N)
\]

and let f be the chosen final state. The d-blocks between the separators must all have length 6. The first, intermediate, and last blocks respectively give

\[
6-p_1=6,
\qquad q_j+6-p_{j+1}=6,
\qquad q_N+6-f=6.
\]

Hence

\[
p_1=0,\qquad q_j=p_{j+1},\qquad q_N=f.
\tag{9}
\]

These transitions form an accepting path in the inequality automaton. Their binary projections concatenate to u and v by (4), so u ≠ v by (5).

For N = 0, the only possible product would be a start pair followed immediately by a finish pair. Its right word is sd^(6−f)e, which is not sd⁶e for f ∈ {3,4,5}. Thus κ(ε,ε) is correctly rejected.

Conversely, if u ≠ v, choose an accepting path from (5). Every transition reads one binary letter, so it has exactly N transitions. Multiply the start pair, the transition pairs, and its finish pair. The matching state indices make each d-block have length 6, yielding precisely κ(u,v). ∎

The lemma concerns membership in the ordinary submonoid G*. Arbitrary products of G are allowed. An incorrectly aligned sequence of transition pairs merely has a right word different from the prescribed word in (7).

## 5. Introduce the PCP instance

Take a finite nonempty list of nonempty binary word pairs

\[
(h_1,g_1),\ldots,(h_t,g_t).
\]

A PCP solution is a nonempty index sequence i₁,…,i_k such that

\[
h_{i_1}\cdots h_{i_k}=g_{i_1}\cdots g_{i_k}.
\]

Deciding whether such a sequence exists is undecidable [1].

For each tile define

\[
z_i=\langle h_i,g_i;P^{|h_i|+|g_i|}\rangle,
\qquad Z=\{z_1,\ldots,z_t\},
\]

and form the rational set

\[
K=\widehat s\,Z^+\,\widehat{d^6e}.
\tag{10}
\]

Here Z⁺ means a nonempty product of tile pairs. By (4), its members are precisely

\[
\kappa(h_{i_1}\cdots h_{i_k},
       g_{i_1}\cdots g_{i_k}),\qquad k\ge1.
\]

The exponents add because word lengths add under concatenation. Applying (8) gives

\[
\boxed{
K\subseteq G^*
\iff
\text{the PCP instance has no solution}.
}
\tag{11}
\]

Both G and the alphabets are fixed. Only the finite list Z depends on the PCP instance.

## 6. The promised rational submonoid

Define

\[
H=G\cup\{\widehat\alpha,\widehat\tau,\widehat\beta\},
\qquad
C=\widehat\alpha\,\widehat\tau^{\,*}\,K\,\widehat\beta,
\]

\[
\boxed{R=(H\cup C)^*.}
\tag{12}
\]

The set H has 25 members and is independent of the PCP instance. The rational expression (12) gives a finite asynchronous automaton. Its denotation includes the identity and is closed under multiplication for every input, so the promise does not require any separate recognition procedure.

Every element of H and every element of C has a nonempty right word. Therefore

\[
r\in R\setminus\{1\}\ \Longrightarrow
|\text{right word of }r|>0.
\tag{13}
\]

### 6.1 No PCP solution: an explicit finite kit

If the PCP instance has no solution, (11) gives K ⊆ G*. Hence C ⊆ H*, and

\[
R=H^*.
\tag{14}
\]

The 25 word pairs in H are an explicit finite answer for every positive instance in the reduction. They are all valid: H ⊆ R directly from (12).

### 6.2 A PCP solution: infinitely many mandatory generators

Suppose the PCP instance has a solution and choose

\[
k=\langle u,u;w\rangle\in K\setminus G^*.
\]

For every n ≥ 0 define

\[
c_n=\widehat\alpha\,\widehat\tau^{\,n}\,k\,\widehat\beta
    =\langle u,u;\alpha\tau^n w\beta\rangle.
\tag{15}
\]

These belong to C ⊆ R and are pairwise distinct, since their right words have different numbers of τ letters.

First, c_n ∉ H*. In any product over H giving its right word, the fresh letters force the order

\[
\widehat\alpha,
\quad n\text{ copies of }\widehat\tau,
\quad\text{a product over }G,
\quad\widehat\beta.
\]

No G-factor can precede or interrupt the τ-block: each contributes a nonempty word over {s,d,#,e}. The intervening G-product must have the same left trace as k and right word w, so it equals k. This would give k ∈ G*, contrary to its choice.

Now suppose c_n = ab with a,b ∈ R nonidentity. By (12), expand a and b into products of elements of H ∪ C. Since c_n ∉ H*, the resulting product must use at least one element of C.

Every C-factor begins with α and ends with β in its right word. The right word of c_n has its unique α at the first position and its unique β at the last position. Consequently that C-factor uses the entire right word. All factors preceding or following it must have empty right word. By (13), those factors are identities. The expanded product therefore has only one nonidentity factor, contradicting that both a and b were nonidentity.

Thus every c_n is indecomposable. Equation (1) now implies that R is not finitely generated.

Combining the two cases proves

\[
\boxed{
R\text{ is finitely generated}
\iff K\subseteq G^*
\iff\text{the PCP instance has no solution}.
}
\tag{16}
\]

## 7. An explicit four-state input automaton

The rational-expression construction can be given directly in the request's input format. Use states 0,1,2,3, with 0 the sole initial and final state. Include the following transitions:

| Source | Label | Target |
|---|---|---|
| 0 | h, for each h ∈ H | 0 |
| 0 | \(\widehat\alpha\) | 1 |
| 1 | \(\widehat\tau\) | 1 |
| 1 | \(\widehat s\) | 2 |
| 2 | z_i, for each tile i | 3 |
| 3 | z_i, for each tile i | 3 |
| 3 | \(\widehat{d^6e\beta}\) | 0 |

A successful path is a concatenation of single H-loops and completed excursions labelled by elements of C. Its relation is exactly (12). The transition 2 → 3 ensures that the tile sequence is nonempty.

Each mathematical label \(\langle u,v;w\rangle\) is supplied as the actual word pair \((x(u)y(v),w)\). Every transition has nonempty right label. There are no inverse or erasure equations, and no additional rule is added to the proof calculus.

The labels z_i on the auxiliary-state transitions are not being asserted as bridge axioms. The complete C-labelled excursions are valid pairs by (12); all H-labelled loops are valid by H ⊆ R. The proof of finite generation uses only these valid pairs and closure under multiplication.

## 8. Undecidability and a smaller right alphabet

A decision algorithm for the promised inputs would decide whether the R in (12) is finitely generated. By (16), its answer would decide whether an arbitrary binary PCP instance has no solution, and negating the answer would decide PCP. This contradicts [1]. This proves the requested general negative answer.

There is also no procedure that halts with a positive answer exactly on the finitely generated promised inputs. Such a procedure, applied to (12), would semidecide PCP nonsolvability. PCP solvability is semidecidable by enumerating nonempty tile sequences. Running both procedures in parallel would decide PCP, again a contradiction.

The right alphabet can be reduced from seven letters to two. For example, use the fixed homomorphism

| Right letter | Binary code |
|---|---|
| s | 000 |
| d | 001 |
| # | 010 |
| e | 011 |
| α | 100 |
| τ | 101 |
| β | 110 |

All codewords have length three and are distinct, so concatenation has unique decoding. Applying this injective homomorphism to every right label preserves rationality, the submonoid promise, and finite generation in both directions. Hence undecidability already holds for the fixed pair

\[
\boxed{
M_A=\{0,1\}^*\times\{0,1\}^*,
\qquad M_B=\{0,1\}^*.
}
\tag{17}
\]

In alphabet-and-independence notation, A is the four-letter alphabet (2), and the binary B has empty independence relation.

## 9. The controls in the request

### Individual membership and atomicity

The reduction uses only positive words and exchanges. It therefore preserves the stated decidability of membership and of atomicity for any fixed pair. The obstruction is deciding the global finiteness condition (1), even though every positive instance of this reduction has the same finite kit H.

### Fully commuting operations

If both alphabets are fully commuting, identify the pair monoid with ℕᵈ. The effective semilinear relation supplied by the automaton has a Presburger membership formula φ(v). Its atoms are defined by

\[
\operatorname{Atom}(v)\equiv
\phi(v)\land v\ne0\land
\neg\exists x,y\,
\bigl(\phi(x)\land\phi(y)\land x\ne0\land y\ne0\land v=x+y\bigr).
\]

Finite generation is exactly the Presburger sentence

\[
\exists N\in\mathbb N\ \forall v\in\mathbb N^d\,
\left(\operatorname{Atom}(v)\Rightarrow\sum_jv_j\le N\right).
\]

The effective semilinearity and Presburger decision procedure stipulated in the request therefore give a decision procedure. On a positive answer, find a bound N and enumerate the finitely many atoms within it to return generators. The independence relation (2) is not fully commuting: it preserves two independent noncommutative binary words.

### The group control

The role of inverse moves can be seen directly. For an automaton accepting a subgroup, use one initial state q₀ and discard states that are not both accessible and coaccessible. Choose for each remaining state q a prefix label p_q from q₀ and a suffix label t_q to a final state, choosing p_q₀ = 1 by the empty prefix. For an edge q → r with group label g, both p_q g t_r and p_r t_r are accepted. Subgroup closure gives

\[
(p_qgt_r)(p_rt_r)^{-1}=p_qgp_r^{-1}
\]

as a valid group element. These finitely many edge corrections, together with chosen final prefix labels, generate every accepted path label by cancellation of adjacent inverse state prefixes. This construction uses inverse operations. Those operations are absent from Q37. In the reduction above, all state indices instead occur in positive right words, and membership in the prescribed words is proved by (9).

### The two supplied examples

For the finite kit {(a,xx),(b,y)}, multiplication gives (ab,xxy), and the left exchange ab = ba yields (ba,xxy). A product whose left trace is a power of a uses no factor with b, so its restriction is exactly

\[
\{(a^n,x^{2n}):n\ge0\}.
\]

Its right-padded convolution is

\[
\{(a,x)^n(\square,x)^n:n\ge0\},
\]

which is not regular: pumping a nonempty prefix from the first block changes its length without changing the second block's length. Thus asynchronous finite generation does not imply right-padded synchronous recognizability.

For the second example,

\[
R=\{(ab^nc,z):n\ge0\}^*
\]

has the finite asynchronous description

\[
\bigl((a,\varepsilon)(b,\varepsilon)^*(c,z)\bigr)^*.
\]

Every nonidentity member has positive right z-exponent. Each displayed generator has exponent one and therefore cannot be a product of two nonidentity members. They form an infinite set of atoms, as claimed.

### The separately posed synchronous problem

The present reduction uses a nonfree left trace monoid with independence graph K₂,₂. It makes no assertion about the separate question requiring both component monoids to be free and the input relation to be right-padded synchronous. Q37 explicitly separates that question. The general promised problem asked in Q37 is settled by (16)–(17).

## 10. Runnable verification

The accompanying `Q37-check.py` uses Python 3.10 or later and only the standard library. Run:

```bash
python3 Q37-check.py
```

It implements the 18-edge inequality automaton, the finite sets G and H, the candidate map κ, and the four-state automaton in Section 7. It checks:

- all 961 pairs of binary words of lengths at most four against both (5) and (8);
- the candidate expression (10) on 30 nonempty tile sequences;
- four atoms from a solvable PCP instance by enumerating every possible nontrivial prefix/suffix split in the three free-word projections;
- sixteen padded candidates from a nonsolvable one-tile instance against H*;
- the counts of 18 transitions, 22 G-generators, and 25 H-generators.

The executed checks all passed. These finite checks verify the concrete indexing and constructions. The unbounded conclusions follow from the proofs above.

## Reference

[1] Emil L. Post, **“A variant of a recursively unsolvable problem,”** *Bulletin of the American Mathematical Society* **52** (1946), 264–268. [DOI: 10.1090/S0002-9904-1946-08555-9](https://doi.org/10.1090/S0002-9904-1946-08555-9). [Scan of the original paper](https://cburdine.github.io/files/Post_Correspondence_Paper_1946.pdf). The opening paragraph states the problem for non-null words over a two-letter alphabet and nonempty tile sequences; the paper proves its recursive unsolvability.
