# Q27-request-01 · Coherent editing with a uniform repaint radius

**Resolved.** Existence of a synchronous regular policy with some finite repaint radius is undecidable, even for a letter projection with equal fibre sizes. Section 19 gives the reduction. Section 9 gives an effective search returning a policy and radius on every positive input.

The following results are proved below. Results invoking the supplied finite-radius selector theorem are identified explicitly.

| Question | Result established here |
|---|---|
| Full Q27: regularity, all three laws, and some uniform finite radius | Undecidable (Section 19) |
| A prescribed radius \(R\), with no bound on the policy automaton | Undecidable for each prescribed radius, including zero (Section 17) |
| All three laws, with the radius requirement removed | Decidable: equal fibre cardinalities at every length are necessary and sufficient |
| Uniformly local, mutually inverse repairs for individual edits, without PutPut | Decidable by rational linear algebra; a finite radius cutoff is proved |
| Uniformly bounded fibre cardinalities | Decidable using the supplied selector theorem |
| Hidden letters in a finite group, constrained by their ordered product | Decidable using the supplied selector theorem |
| Binary hidden parity constrained by a regular Boolean function | Decidable by a mixed-derivative automaton; the exact minimum radius is computed |
| Radius zero with a letter-projection view | Equivalent to a balanced nonnegative integer automaton realization of the characteristic series |
| Replacing the integral partition by a rational fractional partition | Invalid, even when every source state belongs to exactly two valid local sections |
| Restricting automaton right languages to unions of syntactic classes | Invalid, even on a positive radius-zero instance |

Section 17 proves the fixed-budget lower bound by reducing machine acceptance versus rejection. Its spacing argument needs the budget in advance.

Section 18 gives a matching test that changes at most 37 visible body letters per computational edge, at every tape length.

The examples in Sections 4, 8, and 13 separate the required conditions. Even the conjunction of equal fibre sizes, reversible radius-zero edge maps, a local section through every state, and a rational fractional partition does not imply a coherent local partition. Sections 11–15 record the additional reformulation and the failed general synthesis routes from the subsequent analysis.

The starting problem is [Q27-request-01.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850bc707a92c249e0d7121af460961918a88/docs/research/open/Q27-request-01.md). Mathematical claims developed here are accompanied by proofs. The external results used are listed with primary or supplied sources.

## 0. Conventions and exact preliminary reductions

Write \(S_n=S\cap A^n\), and number positions from one. A section at length \(n\) is a function \(f:B^n\to S_n\) satisfying \(g(f(v))=v\). A family of sections partitions \(S_n\) when each stored state is a value of exactly one section.

Fix \(b\in B\) and put \(H_n=g^{-1}(b^n)\). For any policy satisfying the three laws, define

\[
c(x)=p(x,b^{|x|}),\qquad F(h,v)=p(h,v).
\]

Then

\[
F(c(x),g(x))=p(p(x,b^n),g(x))=p(x,g(x))=x
\]

and

\[
c(F(h,v))=p(p(h,v),b^n)=p(h,b^n)=h.
\]

Consequently

\[
x\longmapsto(g(x),c(x))
\]

is a bijection from \(S_n\) to \(B^n\times H_n\), with inverse \(F\). These maps are synchronous regular whenever \(p\) is. This proves the partition statement and equal cardinalities directly.

It also suffices to study a letter projection as the view. Replace the stored alphabet by \(A\times B\), and the stored language by

\[
S'=\{(x,g(x)):x\in S\},
\]

where the notation denotes synchronized tracks. The new view \(g'\) projects the second track. A policy transfers by

\[
p'((x,g(x)),v)=(p(x,v),v).
\]

Conversely, apply \(p'\) to \((x,g(x))\) and project its first track. Both transfers preserve regularity and all three laws. They preserve the same repaint radius: the added visible track changes only at the edited position. This reduction does not bound the fibre cardinalities.

Throughout the remaining sections, synchronous regular relations use equal-length tracks. The symbol \(a_*\) denotes any fixed stored letter when a filler is needed; the alphabet is nonempty.


## 1. Fixed-radius charts, including canonical boundary tables

Fix a visible letter \(b\) and an integer \(R \ge 0\). Write

\[
H_n=g^{-1}(b^n),\qquad H=\bigcup_n H_n.
\]

For a visible word \(v\) of length \(n\) and position \(j\), let

\[
I_{n,j}=[j-R,j+R]\cap[1,n].
\]

Use a fresh symbol \(\#\) for positions outside the word. The padded window \(W_R(v,j)\) is the word of length \(2R+1\) whose offset-\(d\) symbol is \(v_{j+d}\) when \(1 \le j+d \le n\), and is \(\#\) otherwise. Let

\[
\Omega_R=(B\cup\{\#\})^{2R+1},\qquad
T_R=A^{\Omega_R}.
\]

Both alphabets are finite. At a position \(j\) of a length-\(n\) chart word, call a window \(\omega\) compatible with that boundary shape if its \(\#\) symbols occur exactly at the offsets outside \([1,n]\). A table \(t_j\) is **normalized** at this position if

\[
t_j(\omega)=a_*\quad
\text{for every window incompatible with that boundary shape}.
\]

Only the left and right distances truncated at \(R\) are relevant, so normalized table words form an effectively regular language. This normalization matters: unused table entries must not create several different codes for the same section.

Define evaluation by

\[
E_R(t,v)_j=t_j(W_R(v,j)).
\]

Its graph is synchronous regular. An automaton can verify each claimed output letter after buffering at most \(R\) positions and can handle the two boundaries by finite control.

Let \(C_R\) be the normalized table words such that, for every visible word \(v\) of the same length,

\[
E_R(t,v)\in S,\qquad g(E_R(t,v))=v.
\]

The language \(C_R\) is effectively regular: a violation is witnessed by a visible word \(v\) and its uniquely evaluated word \(x\), followed by a failure of membership in the given graph of \(g\). Projection and complementation give the construction.

### Proposition 1

A radius-\(R\) synchronous regular lens exists if and only if there is a regular language \(K\) contained in \(C_R\) such that, for every \(n\),

\[
E_R:K_n\times B^n\longrightarrow S_n
\]

is bijective.

#### Forward direction

Given a lens, put

\[
F(h,v)=p(h,v)\qquad(h\in H_n,\ v\in B^n).
\]

If \(v\) and \(w\) differ only at \(i\), apply locality to the source \(F(h,v)\). Its view is \(v\), and PutPut gives

\[
p(F(h,v),w)=F(h,w).
\]

Thus \(F(h,v)\) and \(F(h,w)\) agree outside the radius-\(R\) interval around \(i\). Consequently, changing visible letters outside \(I_{n,j}\) one at a time proves that \(F(h,v)_j\) depends only on \(W_R(v,j)\).

Define \(t(h)_j\) on each compatible window by that value, and set every incompatible-window entry to \(a_*\). This is a unique normalized chart.

The graph of \(h \longrightarrow t(h)\) is synchronous regular. Here is an automata construction that avoids an implicit infinite conjunction over positions. For each of the finitely many windows \(\omega\), mark one position \(j\). If \(\omega\) is compatible there, construct a visible word \(v^\omega\) by putting its prescribed letters at the offsets from \(j\) and putting \(b\) everywhere else. The relation between the marked position and \(v^\omega\) is regular because \(R\) is fixed. Run the automaton for \(F(h,v^\omega)\), and check whether its output at \(j\) differs from the entry \(t_j(\omega)\). Existentially choosing \(j\), \(\omega\), and the synchronized auxiliary words recognizes exactly the bad pairs \((h,t)\), apart from malformed boundary tables, which are checked separately. Complementation inside \(H\times T_R^*\) yields the graph of the correct table assignment.

Its image \(K\) is therefore regular. Evaluation at \(b^n\) gives

\[
E_R(t(h),b^n)=p(h,b^n)=h,
\]

so different base states have different chart words. The lens laws give the bijection

\[
H_n\times B^n\longrightarrow S_n,
\qquad(h,v)\longmapsto p(h,v),
\]

and hence the stated bijection for \(K_n\).

#### Reverse direction

For each \(x\), the bijection determines a unique chart \(t\) with

\[
E_R(t,g(x))=x.
\]

Set \(p(x,v)=E_R(t,v)\). Its graph is regular by composition and projection of the regular chart and evaluation relations. The same chart is retained after every update, which proves all three laws. A change of visible position \(i\) affects evaluation at position \(j\) only if the window at \(j\) uses \(i\), proving radius \(R\).

The empty word causes no exception: its only chart code is the empty table word, and the onto promise requires the empty stored state.

### What Proposition 1 does not prove

For a supplied regular \(K\), the conditions can be checked. Proposition 1 gives no bound on the states of \(K\) and no decision for existence of such a regular exact cover. In particular, regular uniformization of a total relation does not enforce this bijective coverage.

## 2. Bounded fibres reduce to the supplied selector theorem

Assume a bound \(K \ge 1\) on every fibre is supplied. One may first verify the bound using a synchronous product that guesses \(K+1\) distinct stored words with the same view.

For each \(1 \le k \le K\), the language

\[
V_k=\{v:|g^{-1}(v)|=k\}
\]

is effectively regular. Existence of at least \(k\) distinct preimages is a fixed synchronous product followed by projection; subtract the analogous language for \(k+1\).

Project each \(V_k\) to unary length words. If two different cardinalities occur at the same length, no lens exists. Otherwise let \(E_k\) be the regular unary language of lengths whose fibres have size \(k\). These length classes partition all lengths.

For each \(k\), construct a relation \(Q_k\) from visible words to words over the finite alphabet \(A^k\):

* If the length belongs to \(E_k\), the \(k\) output tracks must enumerate the fibre of the input without repetition.
* At every other length, the unique allowed output has \(a_*\) in every output coordinate at every position.

The relation is synchronous regular and total on \(B^*\). The second clause is a length-only totalization; changing a visible letter cannot cross from one length class to another.

Apply the finite-spatial-radius selector theorem from the supplied `streaming-and-locality.md` separately to the finitely many relations \(Q_k\).

### Proposition 2

All these selector tests succeed if and only if the Q27 input has a regular lens with a uniform finite radius. Positive selector outputs effectively give such a lens.

#### Proof from selectors to a lens

On a length in \(E_k\), write the selected tuple as

\[
(F^k_1(v),\ldots,F^k_k(v)).
\]

The tracks are distinct and enumerate the fibre. If \(x=F^k_i(g(x))\), define

\[
p(x,v)=F^k_i(v).
\]

The index \(i\) is unique. The graph is a finite union of regular synchronous compositions, conditioned on the regular length languages \(E_k\). Retaining \(i\) proves the lens laws. If the synthesized radii are \(R_k\), their maximum is a valid radius for \(p\).

#### Proof from a lens to selectors

For each relevant length, order the at-most-\(K\) states in \(H_n\) lexicographically, and call the \(i\)th state \(h_i(n)\). For fixed \(i\), the graph of this choice is regular: being the \(i\)th word means membership in \(H_n\) and having exactly \(i-1\) lexicographically smaller same-length members of \(H\). This uses only a fixed number of synchronized word variables.

On lengths in \(E_k\), use the tuple

\[
(p(h_1(n),v),\ldots,p(h_k(n),v)).
\]

It is regular and enumerates the fibre by the laws. Its spatial radius is the radius of the lens: for adjacent visible words \(v,w\), PutPut identifies \(p(h_i(n),w)\) with the result of updating the source \(p(h_i(n),v)\) to \(w\). On the other lengths use the fixed filler tuple. This gives a regular finite-radius selector for every \(Q_k\).

This result is conditional only on the supplied selector theorem; it does not extend that theorem to unbounded tuple arity.

### Computing a fibre bound instead of supplying it

The bounded-fibre subclass can be recognized, and a bound computed, after the equal-fibre-cardinality test from section 5 succeeds. Form a deterministic automaton for

\[
H=\{h:g(h)=b^{|h|}\}.
\]

Remove states that are unreachable or cannot reach acceptance, and let \(q_H\) be the number of remaining states. Regard transitions with different letters as different directed edges even when their endpoints agree. The numbers \(|H_n|\) are bounded uniformly in \(n\) if and only if both following conditions hold:

1. Every cyclic strongly connected component is a simple directed cycle. Equivalently, each of its vertices has exactly one internal outgoing edge, counting distinct letters separately.
2. No accepting path visits two distinct cyclic strongly connected components.

Both conditions are finite graph tests. To see necessity of the first, a cyclic strongly connected component that is not a simple cycle has a vertex with two different internal outgoing edges. Complete each edge to a closed walk from that vertex. Repeating these two closed walks suitable numbers of times gives two distinct closed walks of the same positive length. Arbitrary concatenations of these two walks, between fixed access and accepting suffix paths, give exponentially many words at a sequence of lengths. Different edge paths have different labels because the automaton is deterministic.

For the second condition, take an accepting path through two cyclic components, with closed walks of lengths \(\ell_1,\ell_2\) at respective visited vertices. Let \(\ell=\operatorname{lcm}(\ell_1,\ell_2)\). For each \(k\), distribute \(k\) increments of length \(\ell\) between repetitions in the first and second components. The \(k+1\) distributions give accepting paths of the same length. They are distinct because they leave the first component at different times, and hence label distinct words.

Conversely, under the two conditions an accepting path visits at most one cyclic component, whose internal walk follows its unique directed cycle. Remove all complete traversals of that cycle. The resulting accepting path has no repeated state, so its length is less than \(q_H\). Given this reduced labeled path and the original total length, the number of deleted traversals is uniquely determined. Since the cycle has only one internal successor at each vertex, these data reconstruct at most one original accepting path. Thus reduction is injective on accepted words of any fixed length, and the safe bound

\[
K=\sum_{\ell=0}^{q_H-1}|A|^\ell
\]

works. The onto promise guarantees \(H\) is nonempty, so \(q_H \ge 1\).

After equal-fibre cardinalities have been established, this bound for \(H_n\) bounds every visible fibre. Proposition 2 therefore gives a decision and synthesis procedure for the bounded-fibre subclass without requiring a supplied bound. If the two graph conditions fail, this particular subclass procedure reports unbounded fibres; that fact alone does not decide Q27.

## 3. A complete parity-constraint subclass

Here the visible alphabet is specifically \(B=\{0,1\}\). Let

\[
\varphi:\{0,1\}^*\longrightarrow\mathbb F_2
\]

be regular, meaning that the language on which its value is one is recognized by a supplied DFA. For \(n \ge 1\), define

\[
S_n=\left\{(v,a)\in\{0,1\}^n\times\{0,1\}^n:
\bigoplus_{j=1}^n a_j=\varphi(v)\right\},
\qquad g(v,a)=v.
\]

Define \(S_0=\{\epsilon\}\) independently of \(\varphi(\epsilon)\). This gives a promised regular, onto instance, with fibre cardinality \(2^{n-1}\) at positive length.

For each \(n\), use the unique algebraic normal form

\[
\varphi_n(v)=\sum_{U\subseteq[1,n]}c_{n,U}\prod_{i\in U}v_i
\quad(c_{n,U}\in\mathbb F_2).
\]

Existence and uniqueness follow by induction on the number of variables. If \(t\) is the last variable and \(f_0,f_1\) are the two restrictions, then \(f(v,t)=f_0(v)\oplus t(f_0(v)\oplus f_1(v))\). Restricting any proposed multilinear expression to \(t=0\) and \(t=1\) recovers those two uniquely determined expressions. This also shows that a function independent of a variable has no monomial using that variable.

Give a nonempty support \(U\) diameter \(\max(U)-\min(U)\), and give the empty support diameter zero. Let \(D\) be the supremum of the diameters with coefficient one, taking \(D=0\) if there are no positive-diameter supports.

### Proposition 3

For a given integer \(R \ge 0\), the parity instance has a radius-\(R\) lens if and only if \(D \le 2R\). If this condition holds, it has a synchronous regular radius-\(R\) lens. Therefore a uniform finite-radius lens exists exactly when \(D\) is finite, and its least possible radius is

\[
R_{\min}=\lceil D/2\rceil.
\]

#### Necessity

Fix a positive length and one orbit. By Proposition 1's locality argument, its hidden output at \(j\) is a Boolean function \(f_j\) of the visible variables in \(I_{n,j}\). Every monomial of its algebraic normal form therefore has support in that interval. Legality requires

\[
\varphi_n=\sum_{j=1}^n f_j.
\]

A monomial that remains in this sum must occur in at least one summand, so its support has diameter at most \(2R\). This proof uses no regularity assumption on the proposed lens.

#### Sufficiency: an explicit local parity witness

For \(0 \le i \le n\), set

\[
P_i(v)=\varphi(v_1\cdots v_i0^{n-i}),
\]

and for \(1 \le i \le n\) set

\[
d_i(v)=P_i(v)\oplus P_{i-1}(v).
\]

In algebraic normal form, \(d_i\) is precisely the sum of the monomials whose maximum index is \(i\). Under \(D \le 2R\), it consequently depends only on

\[
v_{\max(1,i-2R)},\ldots,v_i.
\]

Assign \(d_i\) to output position \(\max(1,i-R)\), and assign the constant \(P_0(v)=\varphi(0^n)\) to position one. Equivalently, with \(m=\min(n,R+1)\), define

\[
F_1(v)=P_m(v),
\]

\[
F_j(v)=d_{j+R}(v)\quad(2\le j\le n-R),
\]

and set \(F_j(v)=0\) at all remaining positions \(j \ge 2\).

For position one, \(P_m\) depends only on the first \(R+1\) input positions; the dependence of \(\varphi(0^n)\) on length is permitted. For the other nonzero positions, \(d_{j+R}\) depends only on the radius-\(R\) interval around \(j\). Every \(d_i\) is assigned exactly once, so telescoping gives

\[
\bigoplus_{j=1}^nF_j(v)=P_0(v)\oplus\bigoplus_{i=1}^nd_i(v)=\varphi(v).
\]

Now define

\[
p((v,a),w)=\bigl(w,a\oplus F(v)\oplus F(w)\bigr),
\]

where the bitwise XOR is positionwise. Its output parity is

\[
\varphi(v)\oplus\varphi(v)\oplus\varphi(w)=\varphi(w).
\]

GetPut and PutPut follow by cancellation of identical \(F\) terms; PutGet follows from the first output track. For a one-position change of \(v\), locality of \(F\) proves radius \(R\). At length zero define the unique update to be the identity.

#### Effective regularity of the construction

Let the DFA for \(\varphi^{-1}(1)\) be \((Q,q_0,\delta,H)\). For a word of length \(n\), annotate each cut \(i\) by

\[
q_i=\delta(q_0,v_1\cdots v_i),\qquad
Z_i=\{q\in Q:\delta(q,0^{n-i})\in H\}.
\]

These annotations have finite domains and are verified by

\[
q_i=\delta(q_{i-1},v_i),\quad Z_n=H,\quad
Z_{i-1}=\delta_0^{-1}(Z_i).
\]

Then \(P_i(v)\) is the truth value of \(q_i\in Z_i\), and \(d_i=P_i\oplus P_{i-1}\). Thus the sequence of \(d_i\) and the bit \(P_0\) have synchronous regular graphs. To verify the proposed output \(F\), retain its first bit until the first \(\min(n,R+1)\) differences have been accumulated, and verify the other bits against differences shifted left by \(R\). This requires a buffer of fixed size \(R\); the remaining trailing proposed bits must be zero. This explicitly constructs a finite synchronous automaton for \(F\).

Finally, use two copies of that automaton and require the output hidden bit to equal \(a_j\oplus F_j(v)\oplus F_j(w)\) at each position. Projection gives the requested three-track automaton for \(p\).

### Computing \(D\) and deciding the subclass

For distinct positions \(i<j\), define

\[
\Delta_i\Delta_j\varphi(v)=
\varphi(v)\oplus\varphi(v^{\{i\}})\oplus
\varphi(v^{\{j\}})\oplus\varphi(v^{\{i,j\}}),
\]

where superscripts specify bit flips. Differentiating a multilinear monomial gives zero unless its support includes both positions. For a support that does include them, differentiation removes exactly those two indices. Distinct original supports give distinct resulting supports. Consequently

\[
\Delta_i\Delta_j\varphi\not\equiv0
\quad\Longleftrightarrow\quad
\text{some ANF support includes both }i,j.
\]

It follows that

\[
D=\sup\{j-i:\exists v\;\Delta_i\Delta_j\varphi(v)=1\},
\]

with value zero when the set is empty.

Build a DFA on bit words with exactly one first mark \(I\) and one later mark \(J\). Run four copies of the \(\varphi\) DFA, flipping the indicated letters in the indicated copies. At the end, accept exactly when the XOR of the four acceptance bits is one. A phase track enforces \(I\) before \(J\) and no other marks.

Inside the phase after \(I\) and before \(J\), retain only states reachable immediately after an \(I\), through zero or more unmarked letters, and from which a \(J\) followed by an unmarked suffix can lead to acceptance. Let the resulting directed graph use only unmarked transitions.

* If the derivative language is empty, \(D=0\).
* If that middle graph has a directed cycle, repetition of the cycle gives accepted marked words with arbitrarily large gap, so \(D\) is infinite.
* Otherwise the middle graph is a DAG. Let \(L\) be the greatest number of unmarked edges between a possible post-\(I\) entry state and a possible pre-\(J\) exit state. Then \(D=L+1\), because the transition reading \(J\) accounts for the final position in the gap.

These are finite graph computations. If the original DFA has \(m\) states, the middle graph has at most \(m^4\) states, so any finite positive \(D\) is at most \(m^4\). The test computes the exact \(D\), the least radius, and the explicit regular lens above.

## 4. The parity-AND obstruction

Take \(\varphi(v)=\bigwedge_{i=1}^n v_i\) at positive length. Its ANF has the single support \([1,n]\), of diameter \(n-1\). Proposition 3 therefore rules out every uniform finite radius, even for nonregular lenses.

Nevertheless, every single visible edit has a radius-zero fibre bijection. When \(v,w\) differ only at \(i\), define

\[
a'_j=a_j\ (j\ne i),\qquad
a'_i=a_i\oplus\operatorname{AND}(v)\oplus\operatorname{AND}(w).
\]

The output parity is correct, and reversing the edit applies the same XOR again. This gives a local perfect matching for every individual visible edge. These edge matchings cannot be selected coherently with any uniform finite repaint radius. Equal local conditional counts also hold: after fixing all hidden bits except \(a_i\), exactly one choice of \(a_i\) satisfies the parity condition, for every visible word.

## 5. Omitting locality: equal fibres suffice effectively

The external theorem used here is the effective, label-preserving correspondence between accepting computations of equivalent \(\mathbb N\)-automata over the same input alphabet. This is the Béal–Lombardy–Sakarovitch result cited in References 4–5. Sakarovitch states this precise effective form on page 12 of the primary Dagstuhl abstract collection. This section applies that theorem; the reduction to it is proved below.

Source: <https://drops.dagstuhl.de/storage/16dagstuhl-seminar-proceedings/dsp-vol10031/DagSemProc.10031.1/DagSemProc.10031.1.pdf>

### Proposition 4

If the radius condition is omitted, a synchronous regular lens exists if and only if all fibres at each fixed length have equal cardinality. This condition is decidable, and the positive case is effective by the cited accepting-computation correspondence.

#### Deciding the cardinality condition

Determinize the graph automaton of \(g\), with initial row \(\alpha\), final column \(\beta\), and state set \(Q\). For each visible letter \(c\), form the nonnegative integer matrix

\[
M_c(q,r)=|\{a\in A:\delta(q,(a,c))=r\}|.
\]

Then

\[
\alpha M_{v_1}\cdots M_{v_n}\beta=|g^{-1}(v)|.
\]

Compare this weighted automaton to the automaton having transition matrix \(M_b\) for every visible letter. Its value at \(v\) is \(|g^{-1}(b^{|v|})|\). More explicitly, form

\[
T_c=\begin{pmatrix}M_c&0\\0&M_b\end{pmatrix},
\qquad
\lambda=(\alpha,-\alpha),\qquad
\rho=\binom{\beta}{\beta}.
\]

Compute a basis for \(\operatorname{span}_{\mathbb Q}\{\lambda T_w:w\in B^*\}\): start with \(\lambda\), multiply each basis row by each \(T_c\), and add a row whenever it is linearly independent of those retained. There are at most \(2|Q|\) basis additions. Equal fibre sizes hold exactly when every basis row annihilates \(\rho\). If they all do, every word's difference is zero. If some basis row does not, that row is a linear combination of word rows, so some word has a nonzero difference.

#### Constructing the lens after equality succeeds

Treat every positive integer transition multiplicity as that many distinct parallel transitions. The first automaton's accepting paths over \(v\) are in bijection with stored words \(x\) with \(g(x)=v\): its original graph run is deterministic on \((x,v)\). The second automaton's accepting paths over \(v\) are in bijection with words \(h\) satisfying \(g(h)=b^{|v|}\). Its visible labels are \(v\), while its distinct parallel-transition identities retain the stored letters of \(h\).

Apply the accepting-computation correspondence theorem over the visible alphabet. Its finite-state, label-preserving path correspondence gives a synchronous regular family of bijections

\[
\Phi_v:g^{-1}(v)\longrightarrow H_{|v|}.
\]

Set

\[
p(x,v)=\Phi_v^{-1}\bigl(\Phi_{g(x)}(x)\bigr).
\]

The output has view \(v\). Updating to the old view applies a bijection and its inverse. For PutPut,

\[
\begin{aligned}
p(p(x,v),w)
&=\Phi_w^{-1}\!\left(
  \Phi_v\!\left(\Phi_v^{-1}\!\left(\Phi_{g(x)}(x)\right)\right)
  \right)\\
&=\Phi_w^{-1}\bigl(\Phi_{g(x)}(x)\bigr)
=p(x,w).
\end{aligned}
\]

Inversion and synchronous composition make the graph of \(p\) regular. This construction does not require \(\Phi_{b^n}\) to be the identity. The literal canonical coordinate of Section 0 is \(\Phi_{b^n}^{-1}\Phi_{g(x)}(x)\). No locality bound follows.

## Source for the bounded-fibre selector reduction

The finite-spatial-radius selector theorem used in Proposition 2 is the supplied document:

<https://raw.githubusercontent.com/AHartNtkn/DiagramaticMaximaliism/03763f194f19aea4de5c7703df1d1835913c3536/docs/research/addressed/streaming-and-locality.md>

That argument computes a finite cutoff using Boolean block-effect sets in a finite transition monoid. Proposition 1's exact-cover constraint is an additional synthesis requirement; these lemmas do not claim that the same cutoff handles it.

## 6. Finite-group product constraints reduce to one selector

Let \(G\) be a finite group, let \(\varphi:B^* \longrightarrow G\) be regular, and at positive lengths set

\[
S_n=\{(v,a)\in B^n\times G^n:a_1\cdots a_n=\varphi(v)\},
\qquad g(v,a)=v.
\]

Again use the unique empty state at length zero. Set \(u(\epsilon)=\epsilon\), and impose the product constraint on the selector only at positive lengths; no assumption on \(\varphi(\epsilon)\) is needed. For this subclass, existence of a regular coherent lens of radius \(R\) is equivalent to existence of a regular selector \(u(v)\in G^n\) of the product constraint whose spatial radius is \(R\).

The forward direction uses a regular choice of one base state per length followed by the lens, with PutPut providing locality. For example, at positive length one can choose the hidden base word \((\varphi(b^n),e,\ldots ,e)\).

For the reverse direction, fix such a selector \(u\). For each legal source \((v,a)\), define group elements \(q_0,\ldots ,q_n\) by

\[
q_0=e,\qquad q_j=u_j(v)^{-1}q_{j-1}a_j.
\]

Induction gives

\[
q_j=(u_1(v)\cdots u_j(v))^{-1}(a_1\cdots a_j),
\]

so \(q_n=e\). Equivalently,

\[
a_j=q_{j-1}^{-1}u_j(v)q_j.
\]

Define an edit to \(w\) by retaining these \(q_j\) and setting

\[
a'_j=q_{j-1}^{-1}u_j(w)q_j.
\]

The product of the \(a'_j\) telescopes to \(u_1(w)\ldots u_n(w)=\varphi(w)\). Recovering the \(q_j\) from the updated state gives the same elements, so all lens laws follow. A one-position visible edit can change \(a'_j\) only where \(u_j\) changes, giving the same radius. All group computations use finite state, and the regular selector graph may be composed synchronously with them, so the resulting lens is regular.

Applying the supplied selector theorem therefore decides the finite-group product subclass. The parity subclass is its special case \(G=\mathbb F_2\); Proposition 3 additionally computes its exact least radius by mixed Boolean derivatives.

## 7. Individual reversible edge repairs have an effective radius bound

This section solves a weaker problem than Q27. For each pair of visible words that differ at one position, ask for mutually inverse bijections between their fibres that change stored letters only within a uniform radius of that position. The bijections need not satisfy PutPut across different visible edges.

Let \(D\) be a complete deterministic automaton for the graph of \(g\), with \(q\) states, initial row \(\alpha\), final column \(\beta\), and transition matrices \(D_{(a,b)}\). Thus each \(D_{(a,b)}\) is a zero-one matrix with one entry equal to one in each row. Let

\[
M_b=\sum_{a\in A}D_{(a,b)}.
\]

For a paired word \(z\), write \(D_z\) for its transition product. For a visible word \(u\), write \(M_u\) for the corresponding product of the \(M_b\). Empty products are identity matrices. Work with vector spaces over the rationals, and define

\[
L=\operatorname{span}\{\alpha D_z:z\in(A\times B)^*\},
\qquad
C=\operatorname{span}\{D_z\beta:z\in(A\times B)^*\}.
\]

These spaces are effective by finite-dimensional span closure. For \(R \ge 0\), define

\[
L_R=\operatorname{span}\left(
\{\alpha M_u:|u|<R\}\ \cup\
\{\ell M_u:\ell\in L,\ |u|=R\}\right),
\]

\[
C_R=\operatorname{span}\left(
\{M_u\beta:|u|<R\}\ \cup\
\{M_u c:c\in C,\ |u|=R\}\right).
\]

In particular, \(L_0=L\) and \(C_0=C\).

### Proposition 5

Individual reversible edge repairs with radius \(R\) exist if and only if

\[
\ell(M_b-M_c)r=0
\quad\text{for all }\ell\in L_R,\ r\in C_R,
\ b,c\in B.
\tag{*}
\]

The spaces satisfy the exact recurrences

\[
L_{R+1}=\operatorname{span}\left(\{\alpha\}\cup
\bigcup_{b\in B}L_RM_b\right),
\]

\[
C_{R+1}=\operatorname{span}\left(\{\beta\}\cup
\bigcup_{b\in B}M_bC_R\right).
\]

Both chains are descending and are stationary by index \(q-1\). Therefore existence of some uniform radius is decidable, and whenever it exists a radius at most \(q-1\) works. A synchronous regular family of mutually inverse edge bijections can then be constructed. The least radius for this weaker problem is also obtained by testing the finitely many indices before stationarity.

#### Why conditional cardinalities characterize an edge bijection

Fix visible words that differ only at position \(i\), with central letters \(b,c\). Let

\[
J=[i-R,i+R]\cap[1,n].
\]

Partition each visible fibre according to its stored letters at positions outside \(J\). A supported bijection must preserve each such outside assignment. Hence a bijection exists precisely when the two finite sets in every corresponding part have the same cardinality. If those cardinalities agree, their lexicographically ordered lists can be paired by rank. This pairing is a bijection, and reversing the visible edge uses its inverse.

#### The count factorization and the boundaries

Fix one outside stored assignment. Before the central position, either there are at least \(R\) positions, or the left endpoint clips the interval.

In the first case the fixed outside prefix contributes \(\alpha D_z\), and the \(R\) unfixed stored positions with prescribed visible word \(u\) contribute \(M_u\), where \(|u|=R\). Thus the left row is \(\alpha D_z M_u\).

In the clipped case there is no fixed outside prefix. If the entire prefix before the edited site has visible word \(u\), with \(|u|<R\), the left row is \(\alpha M_u\).

The right side has the dual alternatives \(M_w D_t \beta\) with \(|w|=R\), or \(M_w \beta\) with \(|w|<R\). The two conditional cardinalities therefore differ by

\[
\ell(M_b-M_c)r
\]

for rows and columns in the generating sets defining \(L_R,C_R\).

For the converse, take the atomic spanning rows \(\alpha D_zM_u\) and columns \(M_wD_t\beta\), together with the clipped-boundary generators. Every pair of these atomic generators is realized by concatenating the indicated contexts and one central position. Arbitrary rational linear combinations need not themselves be realized by a word, which is why the atomic generators are used first. Left and right contexts are independent; clipping one boundary does not constrain the other. Bilinearity then extends the equalities to their spans, giving exactly condition \((*)\).

#### The recurrences and cutoff

Multiplying the generators of \(L_R\) on the right by every \(M_b\) produces all short terms of lengths one through \(R\) and all long terms of length \(R+1\). Adjoining \(\alpha\) supplies length zero. This proves the left recurrence. Prepending a visible letter proves the right recurrence.

The space \(L\) is closed under right multiplication by each \(M_b\), because it is closed under each \(D_{(a,b)}\) and \(M_b\) is their sum. Also \(\alpha\) belongs to \(L\). Hence \(L_1\) is a subspace of \(L_0\). The recurrence is monotone with respect to subspace inclusion, so induction proves that the entire left chain is descending. The right proof is identical.

If either chain has two consecutive equal spaces, its recurrence makes all later spaces equal. Otherwise the dimension strictly decreases at every step. Every \(L_R\) includes the nonzero row \(\alpha\), and every \(C_R\) includes the nonzero column \(\beta\). The latter is nonzero because the graph automaton accepts at least one word; the onto promise in fact includes the empty word. A chain of subspaces of dimension at most \(q\), all with dimension at least one, has at most \(q-1\) strict decreases. Its stationary space is therefore already reached at index at most \(q-1\).

If \((*)\) holds at one index, it holds at all later indices, since both spaces decrease. If it fails at the stationary spaces, no radius works. If it holds there, radius \(q-1\) works, and earlier indices can be tested to obtain the least one.

#### Effective regular edge bijections

Fix a successful \(R\). For input source \(x\), recover its old view with the given graph automaton, and mark the unique position at which the requested new view differs. The interval \(J\) is regular to mark because its radius is fixed. Require the proposed output to agree with \(x\) outside \(J\) and to have the requested new view.

For each fibre and fixed outside assignment, there are at most

\[
N=|A|^{2R+1}
\]

legal completions. For each \(0 \le k < N\), the assertion that a given completion has exactly \(k\) lexicographically smaller legal completions is synchronous regular: guess \(k\) distinct smaller completions and exclude the existence of \(k+1\), always imposing agreement with the fixed outside assignment and the prescribed visible word. Pair the input and output exactly when their ranks agree. A finite union over the possible ranks gives a synchronous regular function on the one-edit domain. Applying it in the reverse direction preserves the same outside assignment and the same rank, so the two edge operations are mutually inverse. On an unchanged visible word it may be defined as the identity.

This family is not asserted to satisfy PutPut. The parity-AND instance from section 4 satisfies this weaker criterion already at radius zero and has no coherent lens of any uniform finite radius.

## 8. Two further counterexamples

### 8.1 Two-element fibres and reversible radius-zero repairs do not suffice

Take \(A=\{0,1\}\times\{0,1\}\), \(B=\{0,1\}\), and write a stored word as \((v,h)\). Let \(g(v,h)=v\). Set \(S_0=\{\epsilon\}\), allow both hidden bits at length one, and for \(n\ge2\) require

\[
h_j=0\quad(1<j<n),\qquad
h_1\oplus h_n=v_1v_n.
\tag{8.1}
\]

This is regular. A finite automaton retains the first visible and hidden bits, delays the check on each later hidden bit until it knows whether that position was last, and checks (8.1) at the end. Every positive-length visible fibre has exactly two states.

Each individual visible edit has a mutually inverse radius-zero repair. If \(v,w\) differ at the first position, change

\[
h_1\longmapsto h_1\oplus(v_1\oplus w_1)v_n.
\]

For an edit at the last position, change

\[
h_n\longmapsto h_n\oplus v_1(v_n\oplus w_n).
\]

Interior edits preserve all hidden bits. At length one, preserve the hidden bit. The displayed XOR is applied twice under an edit followed by its reversal, so these maps are inverse bijections. Each changes only the edited stored position.

There is nevertheless no coherent policy with any uniform finite radius, even without the regularity requirement.

Suppose such a policy has radius \(R\), and choose \(n\ge2\) with \(n-1>R\). Fix one section supplied by its partition, and hold all interior visible bits fixed. The first hidden output cannot change when only the last visible bit changes. The last hidden output cannot change when only the first visible bit changes. These conclusions follow by applying locality to the states of the section and using PutPut to identify the updated state with the section's value.

Thus there are functions \(f,k:\{0,1\}\to\{0,1\}\) satisfying

\[
f(u)\oplus k(v)=uv
\qquad(u,v\in\{0,1\}).
\]

XOR the four equations. Each value of \(f\) and \(k\) appears twice, giving zero on the left; only \(u=v=1\) contributes on the right, giving one. This is a contradiction.

In particular, the complete individual-repair test of Section 7 cannot replace the coherent synthesis requirement.

### 8.2 Every stored state can belong to a local section without admitting a partition

First consider two stored positions, each with alphabet \(\{0,1,2,3\}\), and visible letter

\[
\gamma(a)=\lfloor a/2\rfloor.
\]

Allow the endpoint pairs

\[
E=\{0,1,2,3\}^2
   \setminus\{(0,0),(0,2),(2,0),(2,3)\}.
\]

Each of the four visible fibres has three states. A radius-zero section chooses one row from each pair \(\{0,1\},\{2,3\}\), and one column from each such pair. Its four values form a Cartesian rectangle in \(E\).

The complete list of allowable rectangles is:

| Row set | Column set |
|---|---|
| \(\{0,3\}\) | \(\{1,3\}\) |
| \(\{1,2\}\) | \(\{1,2\}\) |
| \(\{1,3\}\) | \(\{0,2\}\) |
| \(\{1,3\}\) | \(\{0,3\}\) |
| \(\{1,3\}\) | \(\{1,2\}\) |
| \(\{1,3\}\) | \(\{1,3\}\) |

Their union is \(E\), so every stored state belongs to a radius-zero section. But they cannot partition \(E\). The pair \((0,1)\) belongs only to the first rectangle, and \((2,2)\) belongs only to the second. Selecting both leaves

\[
\{(1,0),(1,3),(3,0),(3,2)\},
\]

which is not a Cartesian rectangle.

This yields an input with no finite coherent repaint radius by separating the endpoints by arbitrary interior length. More precisely, use the same stored alphabet and view \(\gamma\). At length \(n\ge2\), require the endpoint pair to lie in \(E\) and require every interior stored letter to be either \(0\) or \(2\). At length one allow all four stored letters, and include the empty word.

The resulting stored language is regular and its view is onto. Every stored state belongs to a radius-zero section. At lengths at least two, use one of the listed endpoint rectangles and set each interior stored letter to twice its visible bit. At length one, select one stored letter from each visible pair, choosing the given letter in its pair. At length zero use the unique empty section.

If a coherent policy had radius \(R\), choose \(n-1>R\) and fix the interior visible bits. Each section in its partition would restrict to one of the endpoint rectangles. The three states over one fixed endpoint view give exactly three such sections, which would partition \(E\). The preceding argument excludes that partition.

This example rules out replacing the exact-cover condition by the assertion that every stored state extends to some local section.

## 9. The exact decision problem

For each fixed \(R\), Section 1 effectively constructs a finite table alphabet \(T_R\), a regular valid-section language \(C_R\), and a regular evaluation relation \(E_R\).

The decision problem in these coordinates is

\[
\exists R\ge0\ \exists\text{ regular }K\subseteq C_R:
\quad
E_R:K_n\times B^n\longrightarrow S_n
\text{ is bijective for every }n.
\tag{9.1}
\]

For a supplied automaton for \(K\), its validity, injectivity and coverage can all be checked. Equivalently, after equal fibre cardinalities are established, one may require disjoint section values and

\[
|K_n|=|H_n|\qquad\text{for every }n.
\]

Indeed, validity and disjointness give an injection into each finite fibre, and the equal cardinality forces surjectivity. This equivalence still quantifies over arbitrary regular \(K\).

A complete affirmative resolution of Q27 needs a terminating synthesis procedure for (9.1), including a justified finite cutoff or another terminating negative argument. A complete negative resolution needs a reduction proving undecidability while preserving all input promises and treating every possible finite radius.

The results above supply neither. The finite cutoff for individual edge repairs does not impose PutPut. The supplied selector theorem chooses one value per visible word; it does not partition an unbounded family of preimages. A reduction from a general automatic-graph colouring problem would also need to prove that its specially constructed local sections have exactly the required overlap and coverage properties; no such reduction is asserted here.

### Positive semidecision remains available

Enumerate \(R\) and finite automata on the three policy tracks. For each candidate, the following failure conditions are synchronous regular and can be checked by emptiness:

1. A legal source and an equal-length visible target have no policy output.
2. The same source and target have two distinct outputs.
3. An output is illegal or has a view different from the requested target.
4. Updating a source to its present view changes that source.
5. Updating first to \(v\) and then to \(w\) differs from updating directly to \(w\).
6. A one-position visible edit changes a stored position farther than \(R\) from that edit.

The first test uses projection and complementation. The others use synchronized products, existential auxiliary tracks, inequality checks, and finite position-distance checks. Thus this enumeration returns a certified automaton and radius on every positive input. It does not establish termination on negative inputs.

## 10. Sources and verification scope

1. Anthony Hart, [Q27-request-01.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850bc707a92c249e0d7121af460961918a88/docs/research/open/Q27-request-01.md), supplied problem statement.
2. Anthony Hart, [Finite coherent editing theorem, Q13](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/03763f194f19aea4de5c7703df1d1835913c3536/docs/research/addressed/Q13.md), supplied reference. The partition argument needed here is proved in Sections 0 and 1.
3. Anthony Hart, [Streaming translation and the radius of a word display edit](https://raw.githubusercontent.com/AHartNtkn/DiagramaticMaximaliism/03763f194f19aea4de5c7703df1d1835913c3536/docs/research/addressed/streaming-and-locality.md), supplied finite-spatial-radius selector theorem. Sections 2 and 6 invoke that theorem.
4. Marie-Pierre Béal, Sylvain Lombardy and Jacques Sakarovitch, [Conjugacy and Equivalence of Weighted Automata and Functional Transducers](https://doi.org/10.1007/11753728_9), CSR 2006, LNCS 3967, pp. 58–69. Section 5 invokes its effective correspondence between accepting computations of equivalent \(\mathbb N\)-automata.
5. Jacques Sakarovitch, “From multiplicity awareness to computation correlation,” p. 12 of [Dagstuhl Seminar 10031: Quantitative Models—Expressiveness and Analysis](https://drops.dagstuhl.de/storage/16dagstuhl-seminar-proceedings/dsp-vol10031/DagSemProc.10031.1/DagSemProc.10031.1.pdf), 2010. This primary source states the computation-correspondence result used in Section 5.
6. J. Nathan Foster et al., [Combinators for Bidirectional Tree Transformations: A Linguistic Approach to the View-Update Problem](https://www.cis.upenn.edu/~bcpierce/papers/lenses-toplas-final.pdf), supplied source for the lens-law terminology.

7. Raymond Hemmecke, Akimichi Takemura and Ruriko Yoshida, [Computing holes in semi-groups and its applications to transportation problems](https://arxiv.org/pdf/math/0607599), Contributions to Discrete Mathematics 4(1), 2009, Section 5. Source of the finite neighbour table used in Section 13.
8. Aliaume Lopez, [Commutative N-Rational Series of Polynomial Growth](https://drops.dagstuhl.de/storage/00lipics/lipics-vol327-stacs2025/LIPIcs.STACS.2025.67/LIPIcs.STACS.2025.67.pdf), STACS 2025, Article 67, introduction, Problem 1. Section 14 limits its assertion about the general rational-series membership problem to what this paper states.

The mathematical arguments in the report were independently checked. Finite calculations additionally checked the parity construction on bounded examples, the matrix criterion on the projection, prefix-XOR, adjacent-pair-swap and parity–AND examples, and the six-rectangle enumeration in Section 8.2. The subsequent pass also checked the four-rectangle example in Section 12, all twenty-four charts and the odd-cycle certificate in Section 13, and the Section 15 construction for path lengths 1 through 8 and prefix parameters 1 through 4. Appendix A gives the complete finite verifier for Section 13. These finite calculations are supporting checks; the all-length claims rely on the proofs.

## 11. Radius zero as a constrained integer automaton realization

Assume the view is a letter projection \(\pi:A\to B\), as permitted by Section 0. Write \(\chi_S:A^*\to\{0,1\}\) for the characteristic series. The following is an exact reformulation; it does not give a bound on the number of states.

**Proposition 6.** A regular radius-zero lens exists if and only if there are a finite dimension \(d\), vectors \(\alpha\in\mathbb N^{1\times d}\), \(\beta\in\mathbb N^{d\times1}\), and matrices \(N_a\in\mathbb N^{d\times d}\) such that

\[
\alpha N_{a_1}\cdots N_{a_n}\beta=\chi_S(a_1\cdots a_n)
\]

for every word, and the matrix

\[
\sum_{a:\pi(a)=b}N_a
\]

is independent of \(b\in B\). Call this last requirement *entrywise balance*.

**Proof.** Given a regular exact cover \(K\) by radius-zero tables, take a trim partial deterministic automaton for \(K\). Every transition then lies on an accepting path, so its table \(t\) satisfies \(\pi(t(b))=b\) for every \(b\). Replace each transition labelled by a table \(t:B\to A\) by one transition labelled \(t(b)\) for each \(b\). Each table satisfies \(\pi(t(b))=b\). For every source and target state, the number of resulting transitions is the same for each visible letter. An accepting path on a stored word determines its visible word and a table word. The exact-cover property gives exactly one such path for words in \(S\) and none otherwise. Thus its transition counts give the required matrices.

Conversely, expand each integer transition weight into that many distinct parallel transitions, and interpret integer boundary weights as distinct boundary choices. Every accepted stored word has exactly one accepting path, since its total weight is one. For each ordered pair of states \((q,r)\), entrywise balance gives the same number \(m_{qr}\) of transitions whose labels have each visible value. Order those transitions separately for each visible value, and pair their \(k\)-th members, for \(1\le k\le m_{qr}\). A paired set determines a table \(t_{qrk}\), with one stored letter for each visible letter.

Use these table-labelled transitions and the original boundary choices. Every accepting table path evaluates, for every visible word, to an accepting stored path. Conversely, the unique accepting stored path specifies its table transition at every position. Two distinct accepting table paths cannot have the same table word: evaluating both on any visible word would contradict unambiguity of the stored automaton. The resulting regular table language therefore evaluates bijectively onto every fibre. Proposition 1 constructs the lens. \(\square\)

The unknown dimension and the requirement of nonnegative **integer** entries are essential obligations of any proposed decision procedure. The proposition does not reduce the problem to checking the matrices of the supplied DFA.

## 12. Syntactic congruence does not supply a sufficient normalization

A possible finite search would restrict every automaton state's right language to a union of syntactic-congruence classes of \(S\). The following positive instance refutes that restriction, even after classes are refined by visible value.

Let

\[
A_0=\{u,t,x,y\},\qquad A_1=\{r,s,d,e,f,g\},
\]

and send every letter of \(A_i\) to visible value \(i\). Define

\[
\begin{aligned}
S_2={}&(\{u,r\}\times\{x,d\})\mathbin{\dot\cup}
(\{u,s\}\times\{y,e\})\\
&\mathbin{\dot\cup}(\{t,r\}\times\{y,f\})\mathbin{\dot\cup}
(\{t,s\}\times\{x,g\}).
\end{aligned}
\]

Each rectangle selects one letter of each visible value at each position. The four rectangles are disjoint, so they give a radius-zero lens and four states in each visible fibre.

For a complete promised instance, introduce fresh letters \(a_0,a_1\), with the indicated views, and use \(S_n=\{a_0,a_1\}^n\) for \(n\ne2\). The length-two policy and these trivial policies form one regular radius-zero policy.

The letters \(x,y\) are syntactically congruent: for all words \(l,r'\),

\[
lxr'\in S\iff lyr'\in S.
\]

Indeed, the only accepting contexts for either letter have \(|l|=1\), \(r'=\epsilon\), and \(l\in\{u,t,r,s\}\). Both letters have visible value zero.

Suppose a trim balanced integer automaton for \(\chi_S\) had every state right language saturated under this congruence. Take the accepting path on \(rd\), and let \(q\) be its state after reading \(r\). Entrywise balance forces a transition of visible value zero from the same predecessor into \(q\). Its letter must be \(u\): the only accepted words ending in \(d\) are \(ud,rd\). If \(R_q\) denotes the right language of \(q\), then

\[
d\in R_q\subseteq u^{-1}S\cap r^{-1}S=\{x,y,d\}.
\]

Unambiguity makes each suffix's acceptance weight zero or one. Syntactic saturation puts both \(x,y\) in \(R_q\), or neither. The one-letter suffix counts of visible values zero and one are therefore \((2,1)\) or \((0,1)\). Both contradict entrywise balance, since multiplication by the terminal vector gives equal one-letter suffix counts from every state.

Thus a positive instance can require right languages that split a syntactic-congruence class. This refutes the proposed normalization. It does not refute every possible state bound.


## 13. A zero-one target with a fractional local atlas and no integral local atlas

This is a counterexample to replacing integer refinement by a rational cone.
It does not prove undecidability of Q27.

### Finite endpoint relation

Use pairwise disjoint alphabets

\[
X=\{X_0,X_1,X_2\},\quad Z=\{Z_0,\ldots,Z_5\},\quad
Y=\{Y_0,\ldots,Y_3\},
\]

and the following neighbour sets:

| \(z\) | \(N_X(z)\) | \(N_Y(z)\) |
|---|---|---|
| 0 | \(\{0,1\}\) | \(\{0,3\}\) |
| 1 | \(\{0,1\}\) | \(\{1,2\}\) |
| 2 | \(\{0,2\}\) | \(\{0,1\}\) |
| 3 | \(\{0,2\}\) | \(\{2,3\}\) |
| 4 | \(\{1,2\}\) | \(\{0,2\}\) |
| 5 | \(\{1,2\}\) | \(\{1,3\}\) |

Let

\[
W=\{W_{xz}:z\in\{0,\ldots,5\},\ x\in N_X(z)\}.
\]

There are twelve letters in \(W\). Assign visible value zero to every letter
of \(X\cup Y\), and visible value one to every letter of \(Z\cup W\).
The first stored position uses \(X\cup Z\); the second uses \(Y\cup W\).
Define the allowed pairs \(E\) by

\[
E_{00}=X\times Y,
\]

\[
E_{10}=\{(Z_z,Y_y):y\in N_Y(z)\},
\]

\[
E_{01}=\{(X_x,W_{xz}):x\in N_X(z)\},
\]

\[
E_{11}=\{(Z_z,W_{xz}):x\in N_X(z)\}.
\]

Every visible fibre has twelve points, so \(|E|=48\).

### The complete chart list is a two-to-one cover

A radius-zero chart must choose one row in \(X\), one row in \(Z\), one
column in \(Y\), and one column in \(W\). Its four outputs form a
transversal rectangle. The two incidences with \(W\) force that letter to be
\(W_{xz}\), where the chosen rows are \(X_x,Z_z\). The other incidences
then say exactly

\[
x\in N_X(z),\qquad y\in N_Y(z).
\]

Consequently all valid charts, with no missing or extra charts, are

\[
C_{xyz}=\{X_x,Z_z\}\times\{Y_y,W_{xz}\},
\quad x\in N_X(z),\ y\in N_Y(z).
\]

There are twenty-four. Every source point lies in precisely two of them:

* \((Z_z,Y_y)\) permits the two choices in \(N_X(z)\).
* \((X_x,W_{xz})\) and \((Z_z,W_{xz})\) permit the two choices in
  \(N_Y(z)\).
* For every \((X_x,Y_y)\), exactly two indices \(z\) satisfy both neighbour
  conditions; this follows directly from the six-row table.

Thus giving every chart rational weight \(1/2\) produces the zero-one
characteristic function of \(E\) exactly. For an explicit balanced rational automaton, use twenty-four disjoint two-step paths, one per chart, each with initial weight \(1/2\). At each step provide its two stored-letter transitions, one of each visible value, with weight one. Every source word has two accepting paths and total weight one; all other words have weight zero. Each state pair has equal transition-weight sums for the two visible values. Thus this is a nonnegative rational balanced realization of the characteristic function.

### No integral exact cover exists

Write \(k_{xyz}\in\{0,1\}\) for whether the chart \(C_{xyz}\) is selected.
Whenever two charts meet, their selection indicators must sum to one,
because each common source point belongs to exactly those two valid charts.

The following is a cycle of nine charts, where consecutive triples and the
last and first triples denote intersecting charts:

\[
(2,1,5),\ (2,1,2),\ (0,1,2),\ (0,0,2),\ (0,0,0),
\]

\[
(0,3,0),\ (1,3,0),\ (1,3,5),\ (1,1,5).
\]

Along the cycle the equations alternate \(k\) and \(1-k\), and returning
after nine edges yields \(k=1-k\). Hence \(k=1/2\), contradicting the
integrality requirement. In fact, the overlap graph is connected, so giving
every chart weight \(1/2\) is its unique real exact cover. The verification in Appendix A checks connectedness and every displayed incidence.

### Individual radius-zero repairs still exist

The conditional counts agree for each endpoint edit. For a fixed column
\(Y_y\), there are three rows in each visible class. For a fixed
\(W_{xz}\), there is one row in each visible class. For a fixed row
\(X_x\), there are four columns in each visible class. For a fixed row
\(Z_z\), there are two columns in each visible class. Pairing corresponding
conditional fibres by rank gives inverse radius-zero repairs for every
individual visible edge.

Thus equal fibre counts, individual reversible local repairs, extension of
every source point to a local chart, and a rational fractional exact cover
all hold simultaneously. Their conjunction does not imply an integral local
atlas.

### A full promised instance with no finite radius

Add fresh letters \(I_0,I_1\) with their indicated visible values. Include
the empty word and, at length one, the two words \(I_0,I_1\). At every
length \(n\ge2\), require the endpoint pair to lie in \(E\), and require
each interior letter to be \(I_0\) or \(I_1\). The view is the stated
letter projection. This is regular, onto, and length preserving, with every
fibre of positive length at least two having twelve states.

At every length \(n\ge2\), every state lies in exactly two radius-zero charts, obtained from the
twenty-four endpoint rectangles and the uniquely prescribed interior
outputs. The fractional atlas and the reversible individual edge repairs
extend directly.

If a coherent policy had finite radius \(R\), choose \(n\) with
\(n-1>R\) and fix the interior visible letters. In any orbit section, the
first endpoint output is independent of the last visible letter, and the
last endpoint output is independent of the first visible letter. Its
restriction is therefore one of the twenty-four endpoint rectangles.
Since the twelve orbit sections over one fixed endpoint view partition all
forty-eight endpoint states, they would give an integral exact cover of
\(E\), which has just been excluded. No finite radius exists, even for
nonregular policies.

### Source and verification

The six-row neighbour table is Vlach's \(3\times4\times6\) transportation
example. Its all-zero-one two-dimensional margins and unique fractional
solution are reproduced in Section 5 of Raymond Hemmecke, Akimichi Takemura,
and Ruriko Yoshida, *Computing holes in semi-groups and its applications to
transportation problems*, Contributions to Discrete Mathematics 4(1), 2009:

<https://arxiv.org/pdf/math/0607599>

The conversion to transversal rectangles and the lens obstruction are
proved above. Appendix A provides a complete Python verification using only the standard library.


## 14. Obstructions to proposed general reductions

This note establishes limitations of proposed reductions. It does not settle Q27.

### 1. Replication saturates chart syntax but changes fibre multiplicities

Let \(C,B,A\) be finite alphabets. For each \(c\in C\), let
\(t_c:B\to A\) be a distinct table. Let \(T\subseteq C^*\) be regular.
Fix \(L\ge |B|\), replace each \(t_c\) by a block of \(L\) copies, and let
\(S^{(L)}\) be the union of the evaluations of these repeated charts, with the
visible word recorded as a separate track.

Every radius-zero valid chart for \(S^{(L)}\) is one of the repeated designated
charts. Indeed, use a visible block equal to \(b^L\). Every permitted source
word has a constant hidden output throughout that block. Hence all physical
tables of a valid chart agree at \(b\). Varying \(b\) shows that its physical
tables are identical within the block. Next choose a visible block listing
every letter of \(B\). The resulting output identifies the entire common
table, and therefore identifies one \(c\), because the tables are distinct.
Doing this in every block forces the resulting logical word to belong to
\(T\).

However, this does not preserve the exact-cover problem. On the diagnostic
visible word that lists all letters in every block, evaluation is injective on
\(T\). On other visible words, two designated charts may still overlap. If
such an overlap occurs at length \(n\), one visible fibre of \(S^{(L)}\) has
cardinality \(|T_n|\), while another has smaller cardinality. No lens can then
exist. Thus replication cannot be used to remove extra charts from a
two-to-one cover without a further construction that restores equal fibres.

### 2. A local matching completion admits edge-dependent charts

The following describes a second obstruction, including the version that uses
a free binary word rather than one global bit.

Let \(C\) be a regular language of vertex words. Each \(c\in C_n\) has one
distinguished position \(h(c)\), and the marked relation is regular. Suppose
that for each visible word \(v\in B^n\), an evaluation map \(e_v\) has fibres
of size one or two on \(C_n\). Thus \(e_v(c)=e_v(d)\), \(c\ne d\), defines a
partial matching \(M_v\). Assume the matching partner, or the fact that no
partner exists, is determined by visible letters in a fixed neighbourhood of
\(h(c)\). The dependence on the complete hidden word \(c\) is unrestricted.
Assume also that the evaluation and the matching relations are synchronous
regular and that \(e_v(c)\), as a function of \(v\) for fixed \(c\), has a
uniform finite spatial radius.

Consider the standard completion whose designated charts are labelled by
\((c,Z)\), \(Z\in\{0,1\}^n\). When \(c\) is matched to \(d\), evaluation
retains \(Z\), so the two preimages of the resulting source point are
\((c,Z)\) and \((d,Z)\). When \(c\) is unmatched, evaluation erases the bit at
\(h(c)\), so the two preimages differ precisely in that bit. Suppose this
erased position and the retained data have the proposed local synchronous
encoding. Every source point then has exactly two designated preimages.

Despite that exact two-to-one property, the resulting Q27 instance has a
regular local atlas independently of whether the union of the matchings
\(M_v\) has a regular two-colouring.

### Construction

Index the new atlas by pairs \((c,U)\), where \(U\) supplies a bit at every
position except \(h(c)\). These indices form a regular language. Fix a
lexicographic order on equal-length vertex words.

* If \(c\) is unmatched at \(v\), output its completed source value with the
  head bit erased and all other bits equal to \(U\).
* If \(c\) is matched to \(d\), retain the bits \(U\) outside \(h(c)\) and
  choose the head bit so that

  \[
  \bigoplus_{j=1}^n Z_j=
  \begin{cases}
  0,&c<d,\\
  1,&d<c.
  \end{cases}
  \]

For an unmatched \(c\), the indices \((c,U)\) enumerate its erased-bit
source points exactly once. For a matched pair \(c<d\), the indices with
first coordinate \(c\) enumerate exactly the even-parity binary words, and
those with first coordinate \(d\) enumerate exactly the odd-parity binary
words. Each enumeration is bijective because specifying all but one bit
uniquely specifies a binary word of the prescribed parity. This remains true
if \(h(c)\ne h(d)\). Hence all source points over every visible word are
covered exactly once.

The construction is synchronous regular: the matching relation, equal-length
lexicographic comparison, and binary parity are regular. For a fixed index
\((c,U)\), changes to the matching choice affect only the bit at \(h(c)\),
and the assumed local visible determination of that choice gives a uniform
spatial radius. Combine this with the radius of the original evaluation.
The atlas therefore induces a regular coherent lens by retaining its index.

The selected head bit depends on the incident matched edge. It need not be a
single colour assigned to \(c\) independently of the visible profile. A
colouring reduction using this completion therefore requires a separate
argument excluding these edge-dependent charts. Merely proving that the
designated chart-overlap graph has the desired colouring problem does not
exclude them.

### 3. A rational-series source problem that is not established undecidable

Aliaume Lopez's STACS 2025 paper identifies the following
as a longstanding open problem as of that publication: decide whether a supplied
\(\mathbb Z\)-rational series is \(\mathbb N\)-rational. Consequently that
problem cannot be cited as an established undecidable source for Q27.

Source: Aliaume Lopez, *Commutative N-Rational Series of Polynomial Growth*,
STACS 2025, introduction, Problem 1:

<https://drops.dagstuhl.de/storage/00lipics/lipics-vol327-stacs2025/LIPIcs.STACS.2025.67/LIPIcs.STACS.2025.67.pdf>


## 15. A uniformly local change of orientation in the anchor–matching construction

This is a counterexample to extracting a constant component orientation from a long degree-two bridge using only the anchor–matching gadget. It does not decide Q27.

### 1. A regular promised input

The visible alphabet is binary. At length `n+1`, the first visible bit is an anchor control `a`, and the remaining bits are `q_1,...,q_n`. There are path vertices `1,...,n`, represented by a unique stored head at the corresponding position. The last query bit is ignored both as an edge selector and in the isolation tests; equivalently, edge-query values outside indices 1 through n-1 are zero.

For `1 <= i < n`, let edge `{i,i+1}` belong to `M(q)` precisely when `q_i=1` and the adjacent edge-query bits, when present, are zero. Thus `M(q)` is a matching. Every matching of the path is realized by its indicator word, with the unused last query bit set to zero. Changing one query bit changes only matching edges whose indices differ from it by at most one.

Stored words retain their visible bits. The first stored position additionally has an anchor bit `u`. Exactly one other position has a head; the remaining positions have a blank hidden symbol. The legal heads are:

* A private head `P` at an unmatched vertex `j`, with arbitrary anchor bit `u`.
* An edge head `Q_(d,z)` at the left endpoint `i` of a matched edge `{i,i+1}`, where `d,z` are bits. Its anchor bit must be `u=d` when `a=0`, and `u=z` when `a=1`.

This stored language is regular: matching membership is checked with a bounded query window; a finite automaton checks one head, retains the first anchor bit and control, and verifies the eventual `Q_(d,z)` requirement. The view is letter projection. Every visible fibre has

`2 * (# unmatched vertices) + 4 * (# matched edges) = 2n`

states, so the view is onto. For lengths zero and one, use the unique letter-projection copy of each visible word. These finite exceptions have the identity-coordinate policy and do not affect the construction.

The same construction works with unary-frontier vertex encodings. Moving a vertex head one step then changes a bounded number of stored positions.

### 2. The canonical radius-two lens

Put `r_j = j mod 2`. Its section parameters are `(j,d)`, with `1 <= j <= n` and a bit `d`. Define `F_(j,d)(a,q)` as follows:

* Its anchor bit is `d XOR (a AND r_j)`.
* If `j` is unmatched, its private head is at `j`.
* If `j` belongs to a matched edge, place `Q_(d,d XOR r_j)` at that edge's left endpoint.

For each fixed `(a,q)`, these `2n` sections enumerate the fibre exactly once. A private vertex receives its two possible anchor values. A matched edge has endpoints of opposite `r`-values, so its four `(j,d)` choices yield all four pairs `(d,z)`.

Retaining `(j,d)` defines a synchronous regular lens `p_ref`. Changing the anchor control affects only the anchor position. Changing `q_i` affects matching membership only at edges `i-1,i,i+1`, so the section's head can change only within distance two of the edited query position. Hence radius two suffices.

### 3. A view-preserving local involution

Fix an arbitrary integer `K >= 1`. Choose the complete adjacent blocks

`{1,2}, {3,4}, ..., {2K-1,2K}`

that fit in the current path. Define `sigma_q` on a stored state:

* If its head is private and its chosen two-vertex block has both vertices unmatched, move the private head to the other vertex of that block.
* Otherwise leave it unchanged.

Leave the anchor letter, all visible letters, and all edge heads unchanged.

Both vertices are legal private vertices in the only case where a head moves. Therefore `sigma_q` is a view-preserving involution of the whole fibre, for either anchor control value.

This involution is synchronous regular. Its automaton needs only a finite position counter up to `2K`, parity, and bounded query buffering. Its spatial dependence has radius at most three: deciding whether either vertex of a chosen block is matched requires only the three incident edges, each of whose membership tests reads adjacent query bits. The bound is independent of `K` and of the path length. Position dependence is allowed in Q27.

### 4. Conjugation preserves the lens laws and a fixed radius

Write `sigma(x)` for the preceding view-preserving involution, using the query bits stored in `x`. Define

`p_new(x,v) = sigma(p_ref(sigma(x),v))`.

Conjugation by a view-preserving bijection preserves all three lens laws. For example,

`p_new(p_new(x,v),w)`

equals

`sigma(p_ref(p_ref(sigma(x),v),w))`

because the two middle applications of `sigma` cancel, and this is `p_new(x,w)` by PutPut for `p_ref`.

Regularity follows by synchronous composition. For a one-bit visible edit at position `i`, put `x' = sigma(x)` and `y' = p_ref(x',v)`. The words `x',y'` agree outside distance two from `i`. Applying the radius-three local map `sigma` to both can create differences only within distance five. Since `sigma(x')=x`, radius five suffices for `p_new`, uniformly in `K` and the path length.

### 5. Its base anchor orientation has one domain wall

At the all-zero query word, every vertex is private. Consequently `sigma` swaps every chosen pair; call this permutation `pi`.

Start with private vertex `j`, anchor control zero, and anchor bit `d`. Updating only the anchor control to one under `p_new` gives the same private vertex `j`, with anchor bit

`d XOR r_(pi(j))`.

Thus the base anchor colour is

`f_j = 1 XOR r_j` for `j <= 2K`, and `f_j = r_j` for `j > 2K`.

When `n > 2K`, the two vertices `2K` and `2K+1` have the same `f`-colour. The parity orientation flips once at that edge and is constant on either side. The domain wall can be arbitrarily far from both ends: choose `K` large and then `n` much larger than `2K`. Nevertheless the coherent lens has radius at most five, independently of both choices.

This also explains the failure of the aggregate-count invariant. In a chosen two-vertex block that is entirely private, the involution exchanges its two opposite colours. If a matching edge touches the block, the involution is disabled there. Every block preserves its colour counts, while private vertices near matching boundaries change their anchor permutations.

### Consequence for the reduction attempt

Long degree-two bridges and a distant anchor do not by themselves force a component-wide colour orientation. A proof using that conclusion is invalid. Additional pin modes or rigidity constraints would need to forbid these view-dependent private-head swaps; the argument above does not claim that every such additional constraint can be bypassed.


## 16. Scope of the preceding reductions

Sections 11–15 exclude several candidate normalizations and reductions. Section 17 settles prescribed budgets, and Section 19 treats the existential quantifier over all budgets.

## 17. Undecidability at every prescribed repaint radius

**Theorem.** Fix any integer \(r\ge 0\). No algorithm decides whether a promised input of Q27 admits a synchronous regular policy of radius at most \(r\). This holds for a letter projection with equal-sized fibres at each length. On the positive inputs of the reduction there is a radius-zero regular policy. On its designated negative inputs even an arbitrary policy of radius at most \(r\) is impossible.

We first prove the theorem for zero. We use the distinction between a machine accepting and rejecting, with no requirement on a machine that runs forever. No total algorithm can distinguish these two halting outcomes on all deterministic machine/input pairs. Indeed, a decider with arbitrary answers on divergence would give a machine which, on its own description, runs the decider on the diagonal pair and halts with the opposite answer.

### Two matchings and two prescribed colours

Fix a machine and its input. At word length \(m\ge1\), use configurations of a one-sided tape machine on \(m\) cells. A second track records the history as a prefix of occupied cells, with one finite letter appended per step. The letter records the previous control state, overwritten symbol and head displacement. Each track has regular format, including a unique head on the work tape. The step relation is synchronous regular. An automaton checks the head move and the changed tape symbol, checks the single history append, and compares the appended letter to the finite transition information. The two checks can occur at different positions. The step is disabled on running out of space, and both halting states have no successor.

The step is a partial injection. Its last history letter determines the old head position, old symbol and old state, and popping it recovers the old history. Initial configurations have empty history, hence no predecessor. Separate the edges by the parity \(k=0,1\) of the source history length. Each class is an undirected matching since a vertex has at most one predecessor and successor and their edges have different parities. The initial words (the fixed input followed by blanks) and the rejecting words are regular. Use a separate nonhalting initial control state.

Lift each vertex \(x\) to four vertices \(c=(x,s_0,s_1)\), broadcasting the two bits in every letter. For colour \(k\), let \(T_k\) follow the matching partner of \(x\) if present and leave \(x\) fixed otherwise. In both cases flip \(s_k\) and keep the other bit. These are synchronous regular fixed-point-free involutions. Write \(C_m\) for the lifted vertices, \(I\) for the lifts of initial words, and \(J\) for the lifts of rejecting words. On these two sets prescribe
\[
 t(c)=s_0\oplus s_1\quad(c\in I),\qquad
 t(c)=1\oplus s_0\oplus s_1\quad(c\in J).
\]

If the machine accepts after \(T\) steps, the union \(D\) of the unlifted components meeting initial words is regular and disjoint from rejecting words. At each length the component of a start is its forward path, as there is no predecessor of the start and the step is injective. Each such path is a prefix of the true computation of length at most \(T\) steps. Thus \(D\) is the union of the first \(T+1\) iterated synchronous images of the initial language, counting the zeroth image. The regular bit
\[
 f(c)=s_0\oplus s_1\oplus [x\notin D]
\]
agrees with both prescriptions and changes across every \(T_k\)-edge. If the machine rejects, at some sufficiently large finite length the whole rejecting run fits. Along any lift of that run, a bit which changes at every step and starts at \(s_0\oplus s_1\) must end at \(s_0\oplus s_1\), contradicting the rejecting prescription.

### Encoding one vertex per section

Use three visible letters \(0,1,P\). The first site is an anchor with effective control \(a=1\) for visible letter 1 and \(a=0\) otherwise. The remaining \(L=3m\) sites form a body, in triples corresponding to logical positions \(j=1,\ldots,m\). Use this format at lengths \(1+3m\) with \(m\ge1\) and \(C_m\ne\varnothing\). At all other lengths use one trivial stored copy of each visible word. This length test is effectively unary regular by projection. Include the visible letter at every stored site and project it to obtain the view.

The stored anchor has one extra bit \(u\). At body site \(i\), write \(q_i\) for the visible letter. The stored data field for a vertex \(c\) at logical position \(j=\lceil i/3\rceil\) is the following entry \(E_j(c,q_i)\).

- For \(P\), give the full letter \(c_j\).
- For \(k=0,1\), give the ordered pair of letters at \(j\) of the endpoints \(c,T_k(c)\), ordering the *words* by their \(s_k\) bits, zero first. The other lift bit is common to both entries.

At a constant body query \(k\), the full data field identifies exactly one unordered edge. At any query containing \(P\), the two lift bits can be read there. A query using both 0 and 1 also gives both lift bits, by reading the common bit of each type. With the bits known one reads \(c_j\) at every site, directly or by selecting its endpoint in the ordered pair. Thus all queries except constant 0 and constant 1 identify exactly one vertex among legal data.

### Six binary tracks and their legal values

The body also carries two binary tracks for each \(k\in\{0,1,P\}\). For either track, define a gate \(b_i=[q_i=k]\). For the two \(P\)-tracks set all gates to zero if \(c\notin I\cup J\). For a proposed track word \(w\), compute its syndrome by starting at zero and iterating \(h_i=w_i\oplus b_i h_{i-1}\). Its syndrome is \(h_L\). These computations use finite state. At a constant edge query the gates for every track are independent of the choice of endpoint, including the inactive \(P\)-tracks.

A pair of tracks is active if all its gates are one. Require syndrome zero on every inactive track. At most one pair is active. Write \((h^0,h^1)\) for the two syndromes in that pair. Require \(h^a=u\). For the active \(P\)-pair require in addition \(h^0\oplus h^1=t(c)\). These rules, existence of a vertex giving the data field, and the stated format define the stored language. It is effectively regular by guessing the vertex and its two partners, verifying their synchronous graphs on triples and performing the six finite computations. This definition uses only the machine.

Each track has exactly \(2^{L-1}\) words of either prescribed syndrome, since its last letter has coefficient one. Put \(N=2^{6(L-1)}\). For a fixed visible word and fixed \(u\), each data word identifying a vertex admits \(N\) noise choices. This includes an active pin, where the two syndromes are determined. Each data word identifying an edge admits \(2N\) choices, equally divided between the two values of \(h^0\oplus h^1\). Thus every fibre has size \(2|C_m|N\). In particular the view is onto, functional and length preserving.

### A regular colouring gives a radius-zero policy

Suppose \(f\) is as in the accepting case. Index the sections by \(c\), a bit \(d\), and an independent string \(z_1,\ldots,z_{L-1}\) of bits for each of the six tracks. Write \(u=d\oplus a f(c)\) and use the data fields of \(c\). For the first and second tracks of each pair respectively set \(z_0=d\) and \(z_0=d\oplus f(c)\). Set \(z_L=0\) for each track and output
\[
 w_i=z_i\oplus b_i z_{i-1}.
\]
The syndrome equals \((\prod_i b_i)z_0\), by iterating the recurrence. For fixed \(c,d,q\) the intermediate bits give a bijection onto all words of that syndrome, since \(z_i\) is recovered successively from \(w_i,b_i,z_{i-1}\). For a data word identifying a vertex, the anchor gives \(d\) and the six bijections give every legal output once. For an edge data word, \(h^0\oplus h^1\) selects its unique endpoint of that colour and \(h^0=d\). This again covers each legal output once. Each section depends on the visible letter at the very same site only, including in the noise formula.

The graph of evaluation from these indices is synchronous regular. Pack \(c\) by repeating its letters in triples, store \(d\) at the anchor and use the six body tracks for the noise indices with a fixed last filler. A finite automaton verifies \(f\), the two partners, the ordered data and the adjacent noise equations. Retaining the unique index and evaluating at the new view gives the three laws and a regular radius-zero policy.

### Every radius-zero policy propagates the pins

At a fixed special length, take the partition into sections from Section 0. Within a section each site's output depends only on its own visible letter, by changing the other positions one at a time. In a logical triple the three data tables agree entry by entry. Indeed, for each query letter use that letter throughout the triple. Legality requires the three data values to coincide. Next use the diagnostic query \((0,1,P)^m\). It identifies a unique vertex \(c\) and reads *every* entry of the common table at every logical position. The section therefore uses the data of this very \(c\) at every query. This argument puts no restrictions on its six noise tables.

Keep the sections whose anchor has \(u=0\) at visible anchor 0. For each vertex there are exactly \(N\) such sections by evaluation at the diagnostic query. Give each section a bit equal to its anchor output at visible anchor 1. This bit is independent of all body queries. Write \(H(c)\) for the number of the \(N\) sections of vertex \(c\) with bit one.

Use the constant body query \(k\in\{0,1\}\) and fix one of its edge data words. Exactly the sections of its two endpoints can give this word. At anchor 0 the retained sections give precisely the legal words with \(u=0\), once each. Their first active syndrome is zero. Changing only the anchor to 1 preserves all six body tracks, so each section bit must equal the second active syndrome. Exactly \(N\) of the legal words have that syndrome one. Hence
\[
 H(c)+H(T_k(c))=N.
\]
At constant query \(P\), the analogous anchor change gives bit \(t(c)\) for *every* retained section over a pinned vertex. Thus \(H(c)=N t(c)\) there. Starting from either extreme \(0\) or \(N\), the edge equation forces the complementary extreme at each step. Along the finite lifted rejecting path it contradicts the terminal pin. This proves impossibility even for sections chosen without a regularity requirement. The argument permits arbitrary intermediate counts on components with no pins.

### Passing to a prescribed positive radius

For a given \(r\), replace every physical site of the zero-radius instance by a block of \(r+1\) sites. At its first site keep the original visible and hidden data. Every other site is a plain copy of its own independently editable visible letter, with a unique stored encoding. The block boundaries are positional and regular. At lengths not divisible by the block size use the trivial copy. Any zero-radius solution extends at radius zero. Conversely, restrict a radius-at-most-\(r\) solution to views with a fixed filler on every plain site. These sites have unique encodings and two distinct first sites are farther apart than \(r\). Restricting and compressing therefore gives a radius-zero policy on the original instance, with all three laws. Regularity, when required, is preserved by inserting and erasing the fixed fillers. The accepting and rejecting cases would be separated by any fixed-budget decider, proving the theorem.

As a finite check on the encoding, take a one-cell vertex with bits \(x,s_0,s_1\), let the first involution flip \(x,s_0\), let the second flip \(s_1\), and pin the vertices with \(x=0\) to \(s_0\oplus s_1\). Enumeration over all 27 body queries and both values of each anchor control and output verified the data multiplicities, the noise bijections onto their syndrome classes, and disjointness of the two endpoint images at each edge query.

The block size here depends on the prescribed budget. For one constructed instance, a policy using a larger radius can read several sites of a diagnostic triple. The step identifying a single vertex from its three tables then needs a new argument. Section 19 uses a different construction for the existential-radius decision.

## 18. Testing one matching with a bounded number of substitutions

Section 17 uses a constant query on the entire body to test an edge. The same machine reduction admits an experiment in which the number of visible substitutions for each edge is bounded independently of the tape length. This localizes the remaining geometric question to the neighbourhoods of the selected sites.

### Data at a neutral query

Use the two involutions and pins of Section 17. Write the unlifted tape configuration as an ordinary word, including its history track, and prepend a key cell carrying the two lift bits. Denote this injective code by \(U(c)\). Only the key carries the lift bits. There is a constant \(D\) such that \(U(c)\) and \(U(T_k c)\) differ in at most \(D\) letters. A genuine step edits the old and new head cells and the history append cell. A dummy matching step preserves the unlifted word. In either case one key bit changes, so \(D=4\) suffices for this tape convention.

At each logical position \(j\), give three possible answers. All are effective synchronous functions of the pointed vertex word.

* At the neutral query \(N\), return \(U_j(c)\) and two fields. Field \(k\) is \(s_k(c)\) if \(U_j(c)\ne U_j(T_k c)\), and a blank otherwise.
* At query \(k\in\{0,1\}\), return the common lift bit \(s_{1-k}(c)\) and the ordered pair of raw letters of this edge at \(j\). Order the endpoints by their \(s_k\) bits.

Write \(E_j(c,b)\) for these answers. As in Section 17, make three physical copies per logical position. Write \(D_q(c)\) for the concatenated answers at a body profile \(q\). For any fixed \(q\), the data word \(D_q(c)\) has either one preimage or exactly the two endpoints of a single matching edge.

Indeed, once the lift bits are given, every raw letter is read directly at a neutral site or from the corresponding entry of an ordered pair. The complete raw word determines the vertex. At the all-neutral query the key gives both bits. If queries of both matching types occur, the two common-bit fields give both bits. In the remaining case only one matching type \(k\) occurs among the nonneutral queries. A second preimage must have the opposite \(s_k\) bit. At every queried \(k\)-site its raw letter must then be the letter of \(T_k c\). At a neutral site, equality of data excludes a nonblank field \(k\), since that field would reveal the differing bit. Hence \(U_j(c)=U_j(T_k c)\) there. Combining these readings identifies the second vertex as \(T_k c\). This argument includes profiles that use different queries at different copies of one logical position.

### Regular fibres of constant cardinality

Append a final replica of the logical key after all triples. Use two syndrome tracks for each matching and two for the pin, with the recurrence of Section 17. For matching \(k\), the gate at physical site \(i\) in logical position \(j\) is
\[
 b_i=[E_j(c,q_i)=E_j(T_k c,q_i)].
\]
All its gates are one precisely when that edge collapses to one data word. For the pin use \(b_i=[c\in I\cup J][q_i=N]\). The pin is active at the all-neutral query on a pinned vertex. The key distinguishes all vertices there. The data lemma implies at most one pair is active.

Require syndrome zero on inactive tracks and use the anchor and pin constraints of Section 17 on active tracks. The terminal key ensures that the legal noise sets agree for the two representatives of a collapsed edge. Indeed at a collapse of type \(k\) its terminal query must be \(k\), since both other queries at the key reveal \(s_k\). Thus the final gates of the other matching and pin are zero. Their zero-syndrome conditions prescribe zero last letters regardless of all preceding gates. For the active pair all gates are one at either endpoint. This terminal condition is needed because earlier inactive gates can depend on the endpoint. Membership is synchronous regular by guessing the vertex, verifying its two partners, and running the six finite syndrome computations.

At fixed anchor output and fixed data the number of noise words is \(N_L=2^{6(L-1)}\) at a singleton, and \(2N_L\) at an edge, for physical body length \(L\). For an active pin the prescribed difference of syndromes fixes the second bit once the first is known (or conversely). At a collapsed edge the two syndrome differences occur equally often. Thus the projection is onto with equal fibres. Unused lengths have the trivial copy as before.

On an accepting machine use the regular colouring of Section 17. For each vertex and noise index use the same local encoding \(w_i=z_i\oplus b_i z_{i-1}\). Even if an earlier inactive gate depends on the endpoint, each endpoint bijectively covers the entire inactive noise set at a collapsed edge, by the final-gate rule. The active syndrome difference chooses its unique endpoint. At a singleton the anchor and the track inverses recover the whole index. This gives a synchronous regular radius-zero policy.

### The finite experiment on a rejecting computation

At radius zero the three copies identify each section's entire data table by the diagnostic profile that reads \(N,0,1\) on each triple. The extra terminal key has the same data table as the logical key copies, because using identical queries at these sites requires equal answers. It can be set neutral in the diagnostic. Each section consequently has one vertex at every query. At the neutral base there are \(N_L\) sections over each vertex with anchor output zero at control zero. Their anchor bits at control one define the count \(H(c)\) of Section 17.

To test the edge \(d=T_k c\), query \(k\) at all copies of the logical sites where \(E_j(c,N)\ne E_j(d,N)\), and at the final key. All other body queries stay neutral. At every neutral site the two responses agree, and every type-\(k\) response agrees by construction. Exactly \(c,d\) collide. The only sites that can have different neutral responses belong to the union of the raw difference supports for
\[
 (c,d),\qquad(c,T_{1-k}c),\qquad(d,T_{1-k}d).
\]
Outside that union both vertices have the same raw letter and blank discrepancy fields. Thus at most \(9D+1\) physical substitutions suffice, including the terminal key. Changing only the anchor on this profile shows \(H(c)+H(d)=N_L\). At the all-neutral profile the pin pair gives \(H(c)=N_L t(c)\) for pinned vertices. The finite rejecting path again contradicts the terminal pin.

A finite check used all 100 ordered pairs of involutions on a four-vertex set, lifted by two bits. It tested all 81 profiles on the key, two raw binary sites and the terminal key. All 8,100 combinations had the stated singleton or two-endpoint data classes. Each targeted sparse query collapsed precisely its specified edge. Direct enumeration of the six-track building block also checked all 16 four-site gate patterns for both boundary seeds.

For a positive spatial budget, a section's stored letters outside the union of the selected neighbourhoods are still fixed throughout this edge test. The bound counts neighbourhoods, while their widths depend on the proposed policy. Proving that the complete set of sections over the two endpoints contributes to this same edge at arbitrary widths is the remaining step for this construction.

## 19. Undecidability when the policy chooses its own radius

**Theorem.** There is no algorithm deciding Q27-request-01. This holds for a letter projection with equal-sized fibres at each length. On one side of the reduction there is a synchronous regular policy with a finite radius. On the other side every family of sections violates every proposed uniform finite radius, even without a regularity condition.

The proof uses two experiments on the same body word. A reference experiment measures the fraction of sections carrying a particular bit at the left anchor. A second experiment forces that bit on a regular subset of the stored body words. An edit at the right end switches experiments while leaving the bit at the left unchanged. Constructing a policy in the positive case requires more than the resulting counting inequality. We prove that the forced words can be assigned to sections by permuting a bounded prefix, with all gates farther away preserved.

### Two streams read from one finite input

Given a deterministic machine on a specified input, effectively construct a total deterministic finite-state transducer on an alphabet of power-of-two size \(m\ge2\). Each transition appends a nonempty word to each of two output streams. A regular language \(E\) marks eligible finite inputs. The construction has these properties.

1. If the machine accepts, no eligible input gives equal streams, and no infinite input gives identical infinite streams.
2. If it rejects, arbitrarily long eligible inputs give equal streams.

Here are details of the computation-history construction. Use a one-tape machine with a left end, representing a configuration as a nonempty finite tape segment with one marked head and state. Start with a fixed segment containing the input. Append one blank cell at the right of the represented segment at each ordinary step, allowing a head move into that cell. An accepting configuration has no successor. At rejection enter a deterministic cleanup relation which changes the word to a fixed terminal configuration \(C_*\). For example, first relabel each cell by a cleanup symbol, with a distinguished first cell. In cleanup mode truncate one final cell per step down to the distinguished singleton \(C_*\). The ordinary successor, relabelling and truncation relations are synchronous regular on end-padded pairs. A finite automaton checks an ordinary transition by its bounded head window and copies elsewhere. Consecutive lengths differ by at most one throughout.

Use a start token emitting \((\#,\#C_0\#)\). A block for a successor pair \((C,D)\) emits \((C\#,D\#)\). Encode the cells by tokens emitting one symbol on each side, except that the last cell token on the longer side can emit two symbols while its partner emits one. Use a separate delimiter token. Such complete blocks form a regular language: expand the last cell token to the aligned pair and the one possible padded pair and run the successor test. Ordinary symbol tokens exclude the delimiter. Also allow a closing token at a block boundary emitting \((C_*\#e,e)\), followed by any number of tokens emitting \((e,e)\), where \(e\) is fresh. Eligibility means a start, zero or more complete blocks, the close and zero or more of these padding tokens. Its prefix language is regular. On the first token leaving the prefix language, output two fresh distinct poison symbols, one exclusive to each stream, and continue in that sink. Extra alphabet letters can lead to this sink. Thus all transitions emit between one and a fixed \(L\) symbols per side.

In an infinite equal pair of streams the first top configuration must be \(C_0\), since its delimiter position is already fixed on the bottom. A block cannot remain unfinished forever: its non-delimiter tokens keep extending the top past that fixed delimiter. Inductively each completed top configuration equals the previously emitted bottom configuration, and the block supplies its actual successor. A close can match only at \(C_*\). The same delimiter comparison applies to finite equal eligible streams. These facts prove both properties, since a rejecting computation reaches the singleton and padding preserves equality. This uses the computation-history shift of the Post correspondence reduction. The nonempty emissions, infinite-input assertion and eligible padding are included here because ordinary finite correspondence alone would not give the required gap. [Computation histories and correspondence](https://www.cis.upenn.edu/~cis2620/notes/tcbook-u-comp.pdf)

Code the output alphabet by distinct positive digits in \(\{1,\ldots,D\}\) and choose a power of two \(b>2D+2\) with \(b\ge 2m\). For an input prefix of length \(k\), let \(X_k,Y_k\) be the two finite base-\(b\) fractions, read most significant digit first, and put \(F_k=-(X_k-Y_k)^2\), with \(F_0=0\). In the accepting case there are constants \(J\) and \(\eta>0\) with \(F_k\le-\eta\) on every word of length \(k\ge J\). Indeed, prefixes on which the streams still agree up to the shorter length form a finitely branching prefix tree. Unbounded depth would give an infinite branch, and nonempty emissions would give equal infinite streams. Hence every length-\(J\) input already has differing digits at some position \(h\le LJ\). With missing digits counted as zero, the difference there dominates all later digits by at least \(b^{-h}(1-D/(b-1))\). At any finite length \(n\), unequal stream words also satisfy \(|X_n-Y_n|\ge b^{-Ln}\) by the denominator bound and the positive final digits.

### A regular test on a uniformly counted seed word

For each query word \(w\) of length \(n\ge1\), consider a seed word \(z\) of that length over a finite product alphabet. All counts below are fractions under uniform independent coordinates. Read both words in logical order, starting at the end of the physical row where experiments are switched. Put \(t=2m\) and \(\theta=1/[2(t-1)]\). A seed carries a fair stop bit and a uniform guessed query letter at each site. Let \(k\) be the first stop, if any. Define a test \(A(w,z)\) by these rules.

* If the first stop is at \(k\), require agreement with the guessed query at all sites through \(k\). In addition require a latent coin test on the guessed prefix with success probability
  \[
  \tfrac12+\lambda t^k(F_k-F_{k-1}).
  \]
* If there is no stop, require agreement with the guessed query everywhere. In this case the latent test succeeds with probability \(\theta+(1-\theta)\rho^n\mathbf1_E(w)\). Use an independent die of success probability \(\theta\) at the first site. On its failure require eligibility of the guessed word and independent successes of probability \(\rho\) at all sites.

Here \(\lambda>0\) is a sufficiently small fixed dyadic rational, and \(\rho>0\) a dyadic rational chosen with \(\rho/t<\min(1,\lambda)b^{-2L}\). All the tests have deterministic finite automata on the seed. We detail the first coin, since an arbitrary computable prefix probability would be insufficient.

For side \(U\) write \(P_U=b^{-\ell_U}\) for the place value after the first \(k-1\) emissions and \(r_U\) for the fraction encoded by the last emission. The increment is \(I_U=P_U r_U\), and likewise for side \(V\). Expand
\[
 F_k-F_{k-1}
 =-2(X_{k-1}-Y_{k-1})(I_U-I_V)-(I_U-I_V)^2 .
\]
Each product in the expansion has at least one increment. To realize \(t^k\) times the product, put the constant \(t\) in its coefficient and multiply one increment by \(t^{k-1}\). That scaled increment is a success probability: at each earlier transition of emission length \(l\) require an independent success of probability \(t b^{-l}\le1\), then accept with probability \(r_U\) (or \(r_V\)) at the stop. The unscaled increment uses \(b^{-l}\) instead. A factor \(X_{k-1}\) is itself a finite-state success probability. Compare independent uniform base-\(b\) digits with each emitted digit until the first difference, accepting just when the random digits are smaller and rejecting a tie at the end of the prefix. One can pack \(L\) random digits into each seed letter. Use independent coordinates for distinct factors. The transducer state on the guessed word supplies every emission. Thus the scaled expansion is a fixed signed sum \(\sum c_j p_j\) of finite-state success probabilities with integer coefficients. Choose dyadic \(\lambda\) with \(\lambda\sum |c_j|\le1/2\). Choose test \(j\) with probability \(\lambda|c_j|\), complement its answer for a negative coefficient, and allocate an unconditional success mass \(1/2-\lambda\sum_{c_j<0}|c_j|\); the remaining mass fails. These are nonnegative dyadic choices. This realizes the stated coin with finitely many seed coordinates. Dice of denominator \(2(t-1)\) are uniform finite alphabets as well.

A stop at \(k\) and the required guess have joint probability \(t^{-k}\); no stop and a correct whole guess have probability \(t^{-n}\). Summing the disjoint cases telescopes. In particular
\[
 \Pr_z A(w,z)=\theta+\lambda F_n
             +(1-\theta)(\rho/t)^n\mathbf1_E(w).                 \tag{1}
\]
The baseline identity is \(\frac12\sum_{k=1}^n t^{-k}=\theta(1-t^{-n})\). For an accepting machine (1) is at most \(\theta\) for every word: an eligible word has unequal streams and the bonus is smaller than \(\lambda b^{-2Ln}\). For a rejecting machine (1) exceeds \(\theta\) on arbitrarily long words.

### The row, the experiments and the count forced by locality

Use a visible alphabet with a binary control and an independent query-letter component at every site. Store the visible word verbatim. At length at least four use the following hidden layout: a left anchor at site one, an arbitrary plain gap, a unique separator, a nonempty body, and a right control at the last site. Allow every such separator position. All gap and separator letters have a unique encoding given their role and visible letter. Shorter lengths have the plain copy. The anchor uses its visible control \(a\) and stores a bit \(u\). The right control selects reference or test mode. Only the query components in the body affect the experiments. Number body sites \(1,\ldots,n\) **from right to left**, so site 1 is adjacent to the mode control. Each stores a seed letter and four noise bits. Add to the seed an independent die at site 1 defining a reference bit \(T(z)\) with \(\Pr[T(z)=1]=\theta\).

There are two pairs of noise tracks, each pair indexed by \(j=0,1\). For a pair with gates \(b_i\) use the same gates on both tracks. Its syndrome on track \(j\) starts at zero and updates by \(s_i^j=y_i^j\oplus b_i s_{i-1}^j\), where \(y_i^j\) is the stored noise bit. Call the pair active when every gate is one. The reference pair has all gates one except that its first gate requires reference mode. For the test pair, the gate at each site through the first stop (or all sites if there is no stop) requires the local query to equal the local guess. Later sites have gate one. The first gate additionally requires test mode and the latent coin test to succeed. This last test uses only the seed, including its guess. Thus the test pair is active precisely in test mode with \(A(w,z)\).

For an inactive pair require both final syndromes zero. For an active pair require \(s_n^a=u\) and \(s_n^0\oplus s_n^1=T(z)\) in the reference experiment or \(s_n^0\oplus s_n^1=1\) in the test experiment. These are regular constraints: one may guess and verify the initial latent-test flag and read the body in reverse. Reversal, projection and intersection preserve regularity. The construction of the legal language and of its letter projection is effective. For any fixed layout, visible word, \(u\) and \(z\), the four required final syndromes are uniquely specified. Any choices of the first \(n-1\) noise bits on each track extend uniquely by the four last bits. There are exactly \(N=2^{4(n-1)}\) choices. This proves the input promises and equal fibre sizes.

Suppose a policy has radius \(R\). On a rejecting computation choose a word from (1) with \(n>R+1\) and put the separator more than \(R\) sites from the left anchor. Fix the visible row except for the two controls. Evaluation of sections is a bijection onto each visible fibre. The sections with this separator at one corner of the four control settings have it at every corner: either single control change leaves that stored site fixed, and there is exactly one separator. Within those sections retain the ones with \(u=0\) at \(a=0\). Their membership and their bit at \(a=1\) are independent of mode, because changing mode preserves the anchor. Let \(H\) be the fraction of retained sections whose bit at \(a=1\) is one.

Changing \(a\) preserves the entire body and its syndromes. At \(a=0\) each seed occurs exactly \(N\) times among retained sections in each mode. In reference mode every section therefore has bit \(T(z)\) at \(a=1\), giving \(H=\theta\). In test mode the same bit must be one whenever \(A(w,z)\) holds. Hence \(H\ge\Pr_z A(w,z)>\theta\), a contradiction. Only the two controls were edited. A policy can inspect the whole row and can use arbitrary hidden choices in the gap without changing this count.

### One bounded regular policy in the accepting case

Fix an accepting machine. We construct a chart index consisting of the layout, a raw seed \(z^0\), a bit \(d\), and four independent strings of \(n-1\) bits. Set \(f=T(z^0)\). We need a bijection from raw seeds to displayed seeds \(z\) for each query and mode such that reference mode has \(T(z)=f\) and test mode has \(A(w,z)\Rightarrow f=1\). We also need the gates and displayed seeds to change locally.

Use the identity in reference mode. Choose \(K\ge J\) so large that \(m^{-K}\le\theta\) and \(\theta 2^{-K}<\lambda\eta\). For \(n\le K\), (1) shows that in test mode a permutation of all seeds can place every forced seed in the image of raw seeds with \(f=1\). For \(n>K\), keep the suffix after \(K\) fixed. Split length-\(K\) seed prefixes according as a stop has occurred or all \(K\) sites continue. Preserve this split. In each part the fraction of raw prefixes with \(f=1\) is \(\theta\), independently of every suffix. For the part with a stop, the *unconditional* fraction of prefixes already forced is exactly
\[
 \theta(1-t^{-K})+\lambda F_K
 \ \le\ \theta-\lambda\eta\ <\ \theta(1-2^{-K}).
\]
This follows by summing just the stopped cases through \(K\). The part itself has mass \(1-2^{-K}\), and its forced prefixes are determined by the first \(K\) query letters. In the all-continue part, reserve every prefix with all \(K\) guesses correct, whether or not it eventually qualifies. Its conditional fraction is \(m^{-K}\le\theta\). Thus for each part one prefix permutation places the required set in the image of the \(f=1\) prefixes. Complete the permutation by any bijection of the remaining equally numerous elements. There are finitely many query prefixes, so fix a table for them, independent of the suffix. Use this permutation in test mode. All long words and short words now satisfy the required implication.

On a chart put \(u=d\oplus af\). On each noise pair use boundary bits \(h_0^0=d,\ h_0^1=d\oplus f\), the independent chart bits \(h_i^j\) for \(1\le i<n\), and \(h_n^j=0\). Encode
\[
                 y_i^j=h_i^j\oplus b_i h_{i-1}^j.
\]
Substitution into the syndrome recurrence gives \(s_n^j=(\prod_i b_i)h_0^j\). The seed permutation therefore enforces every active constraint, and both inactive syndromes vanish. Conversely at a fixed view and layout the displayed seed gives the raw seed and \(f\); the anchor gives \(d\). Inverting the recurrence recovers the interior chart bits, with terminal zero exactly because the prescribed syndromes hold. Hence evaluation is bijective onto the fibre. Decode the chart from the stored row and evaluate it at the requested view. This gives all three laws and a synchronous regular graph by the finite tables, finite-state recurrences and projection over chart indices.

For locality consider an edit at one body site with a fixed chart. Outside the first \(K\) sites the displayed seed is fixed. A change inside the prefix, or a mode switch, preserves whether a stop occurred by \(K\). Consequently every later gate uses exactly the same rule as before: either all are one, or they test local agreement up to the first stop of the fixed suffix. The latent coin result can affect only gate 1. For an edit *outside* the prefix, the displayed seed and latent coin stay fixed and only the edited site's local agreement can change. The noise encoding uses the gate at its own site and fixed chart bits. The anchor depends only on its own control. These observations give, for example, radius \(K+1\) on all layouts, including short bodies. Preserving the stop split is what permits changing the prefix without repainting a long suffix.

A decider for Q27 would therefore accept every constructed input from an accepting machine and reject every one from a rejecting machine. Such a total separator is impossible: apply it to the description of a machine on its own code, and make a diagonal machine halt with the opposite answer. The construction is effective without knowing which machines halt or the value of \(K\). Together with the candidate enumeration in the request, this gives semidecision and witness extraction on positive inputs and excludes a total decision algorithm. It settles the existential-radius question independently of the fixed-budget construction in Sections 17–18.

## Appendix A. Complete finite verification for Section 13

Save the following as `verify_vlach_lens_obstruction.py` and run `python3 verify_vlach_lens_obstruction.py`. All checks use exact arithmetic. The odd-cycle equations are the certificate excluding every integral partition, so exhaustive enumeration of all subsets of charts is unnecessary.

```python
"""Verify a uniform fractional local atlas with no integral local atlas.

Only the Python standard library is required.  All arithmetic is exact.
The input data are Vlach's 3 x 4 x 6 transportation example, written as
neighbour sets and converted from triangles to transversal rectangles.
"""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import product


NX = ((0, 1), (0, 1), (0, 2), (0, 2), (1, 2), (1, 2))
NY = ((0, 3), (1, 2), (0, 1), (2, 3), (0, 2), (1, 3))

X = tuple(("X", i) for i in range(3))
Z = tuple(("Z", i) for i in range(6))
Y = tuple(("Y", i) for i in range(4))
W = tuple(("W", x, z) for z in range(6) for x in NX[z])


def visible(letter):
    return int(letter[0] in ("Z", "W"))


S = set(product(X, Y))
S.update((Z[z], Y[y]) for z in range(6) for y in NY[z])
S.update((X[x], ("W", x, z)) for z in range(6) for x in NX[z])
S.update((Z[z], ("W", x, z)) for z in range(6) for x in NX[z])

# Enumerate all radius-zero charts; none are omitted by the construction.
charts = []
chart_by_triple = {}
for x, z, y, w in product(X, Z, Y, W):
    rectangle = frozenset(product((x, z), (y, w)))
    if rectangle <= S:
        index = len(charts)
        charts.append(rectangle)
        triple = (x[1], y[1], z[1])
        assert w == ("W", triple[0], triple[2])
        assert triple not in chart_by_triple
        chart_by_triple[triple] = index

assert len(S) == 48
assert len(charts) == 24
fibres = Counter(tuple(map(visible, point)) for point in S)
assert fibres == Counter({view: 12 for view in product((0, 1), repeat=2)})

incidence = defaultdict(list)
for index, chart in enumerate(charts):
    for point in chart:
        incidence[point].append(index)
assert set(incidence) == S
assert all(len(indices) == 2 for indices in incidence.values())
assert all(
    sum((Fraction(1, 2) for _ in indices), Fraction(0)) == 1
    for indices in incidence.values()
)

# Conditional counts agree for each edit, so each individual edit has an
# invertible radius-zero repair.
for column in Y + W:
    counts = [sum((row, column) in S for row in rows) for rows in (X, Z)]
    assert counts[0] == counts[1]
for row in X + Z:
    counts = [sum((row, column) in S for column in columns) for columns in (Y, W)]
    assert counts[0] == counts[1]

adjacency = [set() for _ in charts]
for first, second in incidence.values():
    adjacency[first].add(second)
    adjacency[second].add(first)

reached = {0}
queue = deque([0])
while queue:
    for neighbour in adjacency[queue.popleft()]:
        if neighbour not in reached:
            reached.add(neighbour)
            queue.append(neighbour)
assert len(reached) == 24

odd_cycle = (
    (2, 1, 5),
    (2, 1, 2),
    (0, 1, 2),
    (0, 0, 2),
    (0, 0, 0),
    (0, 3, 0),
    (1, 3, 0),
    (1, 3, 5),
    (1, 1, 5),
)
cycle_indices = tuple(chart_by_triple[triple] for triple in odd_cycle)
assert len(set(cycle_indices)) == len(cycle_indices) == 9
for first, second in zip(cycle_indices, cycle_indices[1:] + cycle_indices[:1]):
    intersection = charts[first] & charts[second]
    assert intersection
    assert any(set(incidence[point]) == {first, second} for point in intersection)

# Each point requires the two incident chart weights to sum to one.  On the
# displayed odd cycle these equations force every weight to be 1/2.  Since
# the entire overlap graph is connected, 1/2 is the unique real solution.
# Therefore no integer exact cover exists.
print("48 source points; four visible fibres of size 12.")
print("Exactly 24 valid radius-zero charts; every source point lies in two.")
print("All conditional counts for individual radius-zero edits agree.")
print("The chart-overlap graph is connected and has the verified 9-cycle:")
print(odd_cycle)
print("The unique fractional exact cover gives every chart weight 1/2.")
print("No integral exact cover exists.")
```
