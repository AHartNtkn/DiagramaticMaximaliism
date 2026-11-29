# Q23 — Exact cases, effective decisions, and the remaining gap

## Status

**The requested determination for every pair \((n,H)\) is not established here.** Every input with at most five points has a terminating exact criterion, and the six-point single-selection case is resolved below. The arguments still leave, for example,

\[
g(10,S_9)\in\{5,6\},
\]

where \(S_9\) is the stabilizer of one of the ten indices. Therefore this document is not a complete resolution of Q23.

The results established below are:

1. A complete classification of the cases requiring one or two modes.
2. An effective decision procedure for every threshold \(g(n,H)\le k\) with \(n-1\le 2k-3\) and \(k\ge3\), including extraction of assignment rules after a positive decision.
3. A terminating exact algorithm for full naming, for every subgroup of odd order, and for further inputs satisfying an explicit numerical lower-bound test.
4. Prime-power exactness for choosing one point, and a stronger upper bound for that task when \(n\) is not a prime power.
5. Precise conditions under which full-ordering lower bounds survive passage to an intermediate covering.
6. An exact formula for the height of the one-point primary class, including its vanishing in the six-point example.
7. The exact value \(g(6,S_5)=4\), proved by an integer certificate and an independently executed, complete verifier. This also disproves equality of primary height plus one with genus within the family in Q23.
8. A terminating exact criterion for every subgroup on five points: three finite systems of quadratic congruences, with a proved period of \(240\). The complete classification verifier and the proof of the finite bound are included.

The positive results are proved below using the cited theorems. Failure of the available decision theorem outside its dimension range is **not** a proof that the problem in Q23 is undecidable.

## 1. Conventions and the constructive join criterion

Write \(G=S_n\), \(X=G/H\), and use the left action

\[
(a\cdot z)_i=z_{a^{-1}(i)}
\]

on ordered configurations. Write \(\beta_n\) for the braid group, reserving \(B_n\) for the unordered configuration space. Its monodromy homomorphism is

\[
\rho:\beta_n\twoheadrightarrow S_n.
\]

For \(k\ge1\), let

\[
J_k(X)=X^{*k}.
\]

The join factors are numbered. A point is written

\[
\sum_{i=1}^k t_i x_i,
\qquad t_i\ge0,\quad\sum_i t_i=1,
\]

where \(x_i\in X\) is specified only when \(t_i>0\). The group acts on the cosets and does not permute the factor numbers.

Schwarz's join theorem gives

\[
g(n,H)\le k
\quad\Longleftrightarrow\quad
\text{there is a continuous }G\text{-map }F_n\longrightarrow J_k(X).
\tag{1}
\]

The fiberwise-join theorem and the associated-bundle correspondence are recalled in [1, Propositions 1.2–1.3]. Here the same proofs apply to the coset fiber, including when the covering is not regular.

### Recovering the modes and sections

Suppose \(f:F_n\to J_k(X)\) is such a map. Its weights \(t_i\) are \(G\)-invariant. Set

\[
U_i=\{[z]_G:t_i(z)>0\}.
\tag{2}
\]

These sets are open and cover \(B_n\). On the preimage of \(U_i\), write \(x_i(z)=a_i(z)H\). Define

\[
s_i([z]_G)=[a_i(z)^{-1}\cdot z]_H.
\tag{3}
\]

Changing \(a_i\) within its coset changes the ordered tuple by an element of \(H\). Replacing \(z\) by \(b\cdot z\) replaces the coset by \(b a_iH\), and

\[
(ba_i)^{-1}\cdot(b\cdot z)=a_i^{-1}\cdot z.
\]

Thus (3) is well-defined. A positive join coordinate has a locally constant value in the finite set \(X\), so (3) is continuous and is a section of the required covering.

Conversely, sections on an open cover of cardinality \(k\), together with a subordinate partition of unity, give the fiberwise-join section and hence (1).

Equation (1) alone is not an exact decision procedure. Its role here is to construct a finite input for an actual decision theorem in §4, and to turn a positive result into the rules (2)–(3).

## 2. An explicit finite input and the universal upper bound

There is an effectively specified finite free simplicial \(S_n\)-complex \(K_n\), of dimension \(n-1\), with an equivariant strong deformation retraction

\[
R:F_n\longrightarrow |K_n|.
\tag{4}
\]

One can use the planar case of [2, Theorem 3.13]. Its face records are permutations of \([n]\) with bars inserted at any subset of the gaps. A record with \(r\) words separated by bars has dimension \(n-r\). To obtain a face, partition the letters of each word into an ordered list of nonempty subsets; within each subset retain their order from the original word. The order complex of this finite poset is \(K_n\). Relabeling the letters gives the group action.

For example, the record \(123\) has the six edges

\[
1|23,\quad2|13,\quad3|12,\quad12|3,\quad13|2,\quad23|1.
\]

This specifies a finite construction from \(n\). The cited theorem supplies its geometric realization and retraction.

### A direct \(n\)-mode construction

Each vertex of \(K_n\) is a face record. Give it color one more than the dimension of that record. Thus there are \(n\) colors. The vertices in a simplex of \(K_n\) form a strict face chain, so their colors are distinct.

The action on vertices is free. Choose one representative \(v_0\) from each vertex orbit and assign to it the coset \(H\). Assign to \(a\cdot v_0\) the coset \(aH\), retaining its color. This is a well-defined equivariant vertex map to \(J_n(X)\). Distinct colors on each source simplex make it a simplicial map.

Composing with (4) and applying (2)–(3) constructs \(n\) modes. Therefore

\[
\boxed{g(n,H)\le n.}
\tag{5}
\]

The finite enumeration of the subgroup generated by the input permutations, and then its cosets, supplies all the finite-set data used here. No initial ordering of the user's configuration is part of the resulting rule: changing the temporary ordered tuple cancels in (3).

## 3. Exactly one or two modes

### Theorem 1

For every \(n\ge2\),

\[
\boxed{
g(n,H)=1\iff H=S_n,
\qquad
g(n,H)=2\iff H=A_n.
}
\tag{6}
\]

Consequently \(A_n\nleq H\) implies \(g(n,H)\ge3\). For \(n=1\), the only value is \(1\).

### One mode and the upper bound of two

The transitive monodromy action on \(S_n/H\) has a fixed coset precisely when \(H=S_n\). This proves the first assertion.

For \(H=A_n\), put

\[
V(z)=\prod_{i<j}(z_j-z_i).
\]

The value \(V(z)^2\) depends only on the unordered configuration and never vanishes. The two slit domains

\[
\mathbb C^*\setminus\mathbb R_{>0},
\qquad
\mathbb C^*\setminus\mathbb R_{<0}
\]

cover \(\mathbb C^*\) and each admits a continuous square root. On their inverse images under \(V^2\), select the unique parity class of orderings whose Vandermonde value equals the chosen square root. These are the two required sections. This is the control in Q23.

### The lower bound: two modes force \(A_n\le H\)

Assume two modes exist. By (1), there is a \(G\)-map

\[
F_n\longrightarrow X*X.
\]

The target is a complete bipartite graph, with the two parts preserved by \(G\). Let \(T\) be its universal covering tree. Define \(\Gamma\) to be the group of pairs \((a,\widetilde a)\), where \(a\in G\) and \(\widetilde a\) is a lift to \(T\) of the graph automorphism induced by \(a\). Retaining \(a\) in the pair is necessary because the action of \(G\) on the cosets may have a kernel. There is an exact sequence

\[
1\longrightarrow\pi_1(X*X)
\longrightarrow\Gamma\xrightarrow{q}G\longrightarrow1.
\tag{7}
\]

There are no edge inversions. The map \(q\) identifies each vertex stabilizer in \(\Gamma\) with a conjugate of \(H\): an automorphism fixing a graph vertex has exactly one lift fixing a specified lift of that vertex, and a deck transformation fixing a vertex is the identity.

Lift the map from the universal cover of \(B_n\) to the graph. Uniqueness of covering lifts gives a homomorphism

\[
\varphi:\beta_n\longrightarrow\Gamma,
\qquad q\varphi=\rho.
\tag{8}
\]

If the braid action on \(T\) fixes a point, it fixes a vertex, because it has no edge inversions. Its permutation image \(S_n\) then lies in a conjugate of \(H\), forcing \(H=S_n\).

If the action preserves a line and acts on that line by translations, the commutator subgroup fixes every vertex on the line. Surjectivity of \(\rho\) gives

\[
\rho([\beta_n,\beta_n])=[S_n,S_n]=A_n.
\]

The vertex-stabilizer description following (7) then gives \(A_n\le aHa^{-1}\), hence \(A_n\le H\).

For \(n\ge5\), these two alternatives exhaust the possibilities by Culler–Vogtmann's property \(AR\) theorem for braid groups [3]. It remains to check the smaller cases, where that theorem is not applicable.

For \(n=3,4\), use

\[
\delta=\sigma_1\cdots\sigma_{n-1},
\qquad
\epsilon=\sigma_1\delta.
\]

Their permutation images have orders \(n\) and \(n-1\), and

\[
\delta^n=\epsilon^{n-1}=\Delta^2,
\]

where \(\Delta^2\) is central [4, §4.1]. If \(H\) has no element of one of those orders, the corresponding image under \(\varphi\) cannot fix a vertex: an elliptic image would belong to a vertex stabilizer whose permutation image is conjugate to \(H\). It is therefore hyperbolic. Its indicated power \(\varphi(\Delta^2)\) is hyperbolic as well. Centrality forces the entire braid image to preserve its axis and act there by translations. The preceding argument again gives \(A_n\le H\).

For \(n=3\), a proper subgroup not containing \(A_3\) has order at most two. For \(n=4\), a proper subgroup with elements of orders three and four would have order twelve. The unique index-two subgroup is \(A_4\), which has no element of order four. Thus the required missing order exists in both cases. For \(n=2\), the two subgroups and the two-mode control give the assertion directly.

Finally, the only subgroups between \(A_n\) and \(S_n\) are those two groups. This finishes the proof of (6).

## 4. A genuine effective decision theorem in a specified range

Define

\[
t(n)=\left\lceil\frac{n+2}{2}\right\rceil.
\]

### Theorem 2

For every input \((n,H,k)\) satisfying

\[
3\le k\le n,
\qquad k\ge t(n),
\tag{9}
\]

the predicate \(g(n,H)\le k\) is decidable by a terminating algorithm. A positive decision can be followed by a terminating construction of a cover and its sections.

### Proof of the decision statement

The case \(H=S_n\) is already decided by Theorem 1, so assume \([S_n:H]>1\).

For a finite set of cardinality \(m>1\), the \(k\)-fold join is \((k-2)\)-connected. In fact,

\[
J_k(X)\simeq\bigvee^{(m-1)^k}S^{k-1}.
\tag{10}
\]

Čadek–Krčál–Vokřínek [5, Theorem 1.1] give an algorithm deciding equivariant-map existence for finite free simplicial \(G\)-spaces \(P,Y\) when \(Y\) is \(d\)-connected, \(d\ge1\), and

\[
\dim P\le2d+1.
\tag{11}
\]

The finite group and its action tables can be inputs; fixing the group and the dimensions is needed for the paper's polynomial-time conclusion, not for termination.

The action on \(J_k(X)\) need not be free. To address that hypothesis, form

\[
E=G^{*n},\qquad Y=J_k(X)\times E.
\]

The action on \(Y\) is free. Since \(E\) is \((n-2)\)-connected, equivariant cellular extension over the free cells gives a map \(K_n\to E\). It follows that

\[
\operatorname{Map}_G(K_n,J_k(X))\ne\varnothing
\iff
\operatorname{Map}_G(K_n,Y)\ne\varnothing.
\tag{12}
\]

The product has a finite free simplicial model and connectivity at least \(k-2\). Substituting \(\dim K_n=n-1\) and \(d=k-2\) into (11) gives exactly (9). Apply the cited algorithm, then use (1) and (12).

### Construction after a positive decision

Enumerate the equivariant vertex maps

\[
\operatorname{sd}^{r}K_n\longrightarrow J_k(X),
\qquad r=0,1,2,\ldots.
\]

For each \(r\), there are finitely many possibilities, and the condition that each simplex maps to a target simplex is a finite check. Equivariant simplicial approximation ensures that a map appears. Termination here follows from the already-established positive decision. A failed search at any fixed subdivision is never treated as a negative decision.

Compose the resulting map with (4), then use (2)–(3). When the preceding threshold decisions have established that \(k\) is minimal, this constructs an optimal cover.

For \(n\le4\), Theorem 1 and Theorem 2 together decide every input \(H\): after excluding genus one and two, the remaining candidate thresholds satisfy (9). Section 9 extends the exact procedure to every input with \(n=5\).

## 5. Which classical lower bounds survive

### 5.1 Monotonicity has a definite direction

If \(H\le L\le S_n\), quotienting an \(H\)-assignment by \(L\) gives an \(L\)-assignment. Consequently

\[
g(n,L)\le g(n,H)\le g(n,\{1\}).
\tag{13}
\]

Thus a lower bound for full naming does not automatically bound partial naming from below. For example, full naming has genus \(n\) at prime powers, while the parity covering has genus two.

### 5.2 Restricting to a group acting freely on the cosets

Let \(P\le S_n\) satisfy

\[
P\cap aHa^{-1}=\{1\}\qquad\text{for every }a\in S_n.
\tag{14}
\]

This says exactly that the action of \(P\) on \(S_n/H\) is free. Choose one representative from each \(P\)-orbit in the coset set. Sending \(p x_0\) to \(p\) defines a \(P\)-map \(S_n/H\to P\). Therefore an \(S_n\)-map in (1) gives a \(P\)-map \(F_n\to P^{*k}\), and

\[
g(n,H)\ge g(F_n\longrightarrow F_n/P).
\tag{15}
\]

The same argument works after restricting to a \(P\)-invariant subspace of \(F_n\). Condition (14), or another explicitly proved map between fibers, is what makes this passage valid.

### 5.3 A usable digit-sum lower bound

Let \(D_p(n)\) be the sum of the base-\(p\) digits of \(n\). Vassiliev's bound for full naming is

\[
g(n,\{1\})\ge n-D_p(n)+1.
\tag{16}
\]

See [6, §2] and [7, Theorem 9]. The following extension has an extra hypothesis:

\[
\boxed{
p\nmid |H|
\quad\Longrightarrow\quad
g(n,H)\ge n-D_p(n)+1.
}
\tag{17}
\]

Here is the transfer argument needed for that extension. Expand \(n\) as a sum of \(D_p(n)\) powers of \(p\). Put configurations of those sizes in disjoint disks. Each prime-power class used here is the pullback of a class in the cohomology of the corresponding permutation group. These classes have nonzero external product in degree \(n-D_p(n)\). Restriction from each block's symmetric group to a Sylow \(p\)-subgroup preserves its nonzero mod-\(p\) class, because the index is prime to \(p\) and restriction followed by transfer multiplies by that index. The external product remains nonzero by the Künneth theorem.

Let \(P\) be the product of those block Sylow subgroups. If \(p\nmid|H|\), its coset action satisfies (14). A map to \(P^{*k}\) would force the displayed class to factor through a free \(P\)-quotient of dimension \(k-1\). This is impossible for \(k\le n-D_p(n)\), proving (17).

### 5.4 An exact algorithm for full naming and additional inputs

For \(n\ge4\), let \(s_2(n)=D_2(n)\). Then

\[
n-s_2(n)+1\ge t(n).
\tag{18}
\]

Indeed, write \(n=2m\) or \(2m+1\), where \(m\ge2\). The elementary inequality \(s_2(m)\le m-1\) gives \(s_2(n)\le\lfloor n/2\rfloor\), which is (18).

For full naming, start at \(L=n-s_2(n)+1\) and apply Theorem 2 at each threshold \(k=L,L+1,\ldots,n\). The first positive answer is the exact genus. Every test terminates, all smaller values are excluded by (16), and (5) guarantees a positive answer. The small values \(n\le3\) follow from Theorem 1 and (5).

Exactly the same algorithm works for every subgroup \(H\) of odd order, by (17). More generally, it works whenever some prime \(p\nmid|H|\) gives

\[
n-D_p(n)+1\ge t(n).
\tag{19}
\]

Thus the absence of a closed formula in the classical full-ordering literature is not itself an obstruction to an exact algorithm. The arbitrary-subgroup problem is harder because (17) need not supply a lower bound in the decidable range.

### 5.5 Relation to the classical root-ordering results

The coefficient map

\[
\{z_1,\ldots,z_n\}\longmapsto\prod_{i=1}^n(t-z_i)
\]

identifies the unordered configuration space with the space of monic square-free complex polynomials. Full ordering corresponds to \(H=\{1\}\). Selecting one root corresponds to \(H=S_{n-1}\); these are different covers.

De Concini–Procesi–Salvetti prove

\[
g(6,\{1\})=5
\]

in [1, Theorem 7.4]. This does not say that the six-sheeted single-root cover has genus five.

Arone [9, Theorems 1.1–1.3] gives a complete test for the particular full-ordering threshold \(g(n,\{1\})<n\), using an induced group-homology map with the coefficient module \(H^{n-1}(F_n;\mathbb Z)\). His vanishing theorems provide upper bounds below \(n\) for specified families of degrees. The threshold test concerns the last obstruction; on its own it does not determine smaller values of genus. The algorithm above uses the separate lower-bound and decision theorems to address all candidate values for full naming.

## 6. Choosing one distinguished point

Assume \(n\ge2\) throughout this section, and write

\[
h(n)=g(n,S_{n-1}).
\]

### 6.1 Prime powers

Vassiliev explicitly treats the single-root cover separately and proves [6, Theorem 3.2]

\[
\boxed{h(n)=n\quad\text{if }n\text{ is a prime power}.}
\tag{20}
\]

Consequently, if \(n\) is a prime power and \(H\) fixes any index, (13) and (5) give \(g(n,H)=n\). This is a valid transfer of a lower bound because there is a map from the \(H\)-assignment fiber to the single-point fiber.

### 6.2 Divisibility gives a lower bound

For every divisor \(q\ge2\) of \(n\),

\[
h(q)\le h(n).
\tag{21}
\]

To prove this, put \(r=n/q\). Fix distinct real numbers \(a_1,\ldots,a_r\) in \([-1,1]\). For a configuration \(b=\{z_1,\ldots,z_q\}\), let

\[
\eta(b)=\tfrac14\min_{i\ne j}|z_i-z_j|,
\qquad
C(b)=\{z_i+\eta(b)a_j:1\le i\le q,\ 1\le j\le r\}.
\]

The \(q\) closed disks of radius \(\eta(b)\) centered at the \(z_i\) are disjoint, and the resulting \(n\) points are distinct. The map \(C:B_q\to B_n\) is continuous. A selected point of \(C(b)\) determines its unique nearest original point \(z_i\); that operation is continuous on the pulled-back covering. Pulling an \(h(n)\)-mode cover back along \(C\) and making this assignment proves (21).

Combining (20) and (21), define

\[
M(n)=\max_{p\mid n}p^{v_p(n)}.
\]

Then

\[
h(n)\ge M(n).
\tag{22}
\]

### 6.3 A stable Sylow lemma

The following lemma is derived here from stable transfer and Freudenthal. Those ingredients are described in [8, §§1, 4–6]. The target is not assumed to have a free action.

**Lemma.** Let \(G\) be finite, \(P\) a finite free \(G\)-CW complex of dimension \(D\), and \(Y\) a \(G\)-space that is \(d\)-connected after forgetting the action. Assume \(d\ge1\) and \(D\le2d+1\). Then a \(G\)-map \(P\to Y\) exists if and only if its restriction exists for one Sylow subgroup of each prime dividing \(|G|\).

**Proof.** The trivial-group case is immediate, so assume \(G\ne\{1\}\). In genuine equivariant stable homotopy, form the cofiber sequence

\[
\Sigma_G^\infty Y_+\xrightarrow{\varepsilon}\mathbb S_G
\xrightarrow{\eta}C_Y.
\]

Let \(c:\Sigma_G^\infty P_+\to\mathbb S_G\) be augmentation and set

\[
e=\eta c\in A:=[\Sigma_G^\infty P_+,C_Y]^G.
\]

A restricted map \(P\to Y\) makes the corresponding restriction of \(e\) zero. For a Sylow subgroup \(G_p\), restriction and stable transfer therefore give

\[
[G/G_p]e=0.
\]

The coefficient here is an orbit class in the Burnside ring \(A(G)\), not in general the integer index.

The integers \([G:G_p]\) have gcd one. Choose a Bézout combination of the orbit classes having augmentation one. It annihilates \(e\) and has the form \(1+u\), with \(u\) in the augmentation ideal \(I(G)\).

The ideal \(I(G)\) acts nilpotently on \(A\). To check this directly, filter the finite free source by its cells. On the cohomology of a free cell \(G_+\wedge S^j\), the Burnside action factors through augmentation, so \(I(G)\) acts by zero. The exact sequence for each attachment shows inductively that a finite power of the ideal annihilates the cohomology of the whole source. Hence \(1+u\) acts invertibly, with inverse a finite geometric sum. It follows that \(e=0\).

Exactness of stable mapping groups now supplies a stable lift of \(c\) through \(\varepsilon\). Write

\[
T(Y)=\operatorname{hofib}_{1}
\bigl(Q_G(Y_+)\longrightarrow Q_G(S^0)\bigr),
\]

where \(Q_G\) denotes the zeroth space of the genuine equivariant suspension spectrum, after fibrant replacement, and \(1\) is the stable unit. The lift and its augmentation homotopy give a \(G\)-map \(P\to T(Y)\).

There is a natural map \(Y\to T(Y)\). Nonequivariantly, choosing a basepoint of \(Y\) splits the augmented suspension spectrum into the sphere summand and the reduced suspension spectrum. Under this splitting the map is the stable unit \(Y\to QY\), which is \((2d+1)\)-connected by Freudenthal. Since the source is free, the only connectivity condition used in equivariant cellular lifting is that of the underlying spaces. The inequality \(D\le2d+1\) therefore lifts \(P\to T(Y)\), up to homotopy, to a \(G\)-map \(P\to Y\). The converse is restriction. ∎

### 6.4 The resulting upper bound

For each prime \(p\le n\), construct a Sylow \(p\)-subgroup of \(S_n\) using the blocks in the base-\(p\) expansion of \(n\). Its smallest point orbit has size

\[
q_p=p^{v_p(n)},
\]

where \(q_p=1\) if \(p\nmid n\). This construction has the required Sylow order: the product of the Sylow orders on the blocks has valuation \((n-D_p(n))/(p-1)=v_p(n!)\).

Forget every point outside such an invariant orbit. Applying the \(q_p\)-mode construction to those coordinates, and then forgetting all but one selected role, gives a Sylow-equivariant map

\[
F_n\longrightarrow[n]^{*q_p}.
\]

For a prime power \(n\), (20) already gives the exact answer. If \(n\) is not a prime power, every \(q_p\le n/2\). Take \(k=t(n)\). All the Sylow maps then take values in \([n]^{*k}\), and

\[
\dim K_n=n-1\le2(k-2)+1.
\]

The lemma proves

\[
\boxed{
M(n)\le h(n)\le
\left\lceil\frac{n+2}{2}\right\rceil
\quad\text{if }n\text{ is not a prime power}.
}
\tag{23}
\]

This upper bound is a deduction from the proved lemma, not an assertion quoted from the root-ordering papers. Theorem 2 and subsequent witness extraction turn it into a terminating construction of a cover of the stated size. That cover is not asserted optimal when the two bounds differ.

For \(n=6\), (23) initially gives

\[
3\le h(6)\le4.
\tag{24}
\]

The cup-product obstruction proved in §8 excludes three modes, so \(h(6)=4\).

### 6.5 A separate exact example of partial naming saving modes

For \(n=4\), let \(H\) stabilize the partition \(\{\{1,2\},\{3,4\}\}\). It is the dihedral subgroup of order eight. An assignment chooses one of the three pairings of four points.

Form

\[
r_1=z_1z_2+z_3z_4,\qquad
r_2=z_1z_3+z_2z_4,\qquad
r_3=z_1z_4+z_2z_3.
\]

These three values are distinct. For example,

\[
r_1-r_2=(z_1-z_4)(z_2-z_3)\ne0,
\]

and the other differences factor in the same way. Selecting one value selects one pairing. The three-mode upper bound for three points therefore pulls back to a three-mode upper bound for this covering. Since \(A_4\nleq H\), Theorem 1 gives the matching lower bound. Hence

\[
g(4,H)=3,
\qquad g(4,\{1\})=4.
\tag{25}
\]

## 7. Why the primary obstruction is not an all-input solution

Let

\[
I_X=\ker\bigl(\mathbb Z[X]\xrightarrow{\mathrm{sum}}\mathbb Z\bigr).
\]

With the \(\beta_n\)-action induced by \(\rho\), the cocycle

\[
b\longmapsto[\rho(b)H]-[H]
\]

defines the relative Berstein–Schwarz class

\[
\beta_H\in H^1(\beta_n;I_X).
\]

For \(k\ge3\), the primary obstruction to a section of the \(k\)-fold fiberwise join is

\[
\beta_H^k\in H^k(\beta_n;I_X^{\otimes k}).
\tag{26}
\]

This is the augmentation-module form of Schwarz's join multiplication law; compare the single-root construction in [6, §3] and [10, §3 and the proof of Theorem 7.13]. Algebraically, the augmented chain complex of \(X^{*k}\) is the \(k\)-fold tensor of the augmentation complex \(\mathbb Z[X]\to\mathbb Z\), and its extension class is \(\beta_H^k\). Nonvanishing implies \(g(n,H)>k\).

At the top threshold, the primary class is complete. For \(n\ge4\), the source has dimension \(n-1\) and \(J_{n-1}(X)\) is \((n-3)\)-connected. Therefore

\[
g(n,H)\le n-1
\iff
\beta_H^{n-1}=0.
\tag{27}
\]

There are no higher-dimensional source cells that could support another obstruction. The finite cellular cochain complex with the finite-rank integral module in (27) makes this a terminating integer-linear-algebra test.

That last sentence does not apply at every smaller threshold.

### Exact primary height for selecting one point

For \(n\ge2\), write \(\omega_n\) for the relative class of the one-point covering and retain \(M(n)\) from §6.2. Then

\[
\boxed{\max\{j\ge0:\omega_n^j\ne0\}=M(n)-1.}
\tag{28a}
\]

Here the coefficient module of \(\omega_n^j\) is \(I_{[n]}^{\otimes j}\), with diagonal action.

**Prime-power lower height.** Vassiliev's Theorems 3.4–3.5 in [6] prove more than the numerical genus assertion: for a prime power \(q\), the top tensor obstruction has nonzero image under the alternating coefficient map

\[
I_{[q]}^{\otimes(q-1)}\longrightarrow
\Lambda^{q-1}I_{[q]}\cong\mathbb Z_{\mathrm{sgn}}.
\]

Thus \(\omega_q^{q-1}\ne0\). For completeness, the two smallest dimensions can be checked without inferring an abelian obstruction from the numerical genus. For \(q=2\), the braid group is \(\mathbb Z\), the module \(I_{[2]}\) is the sign module, and

\[
H^1(\mathbb Z;I_{[2]})\cong\mathbb Z/2;
\]

the defining cocycle represents its nonzero element.

For \(q=3\), use the presentation \(\beta_3=\langle s,t\mid sts=tst\rangle\) of the braid group, and put \(u=e_2-e_1\), \(v=e_3-e_1\). Denote the relative cocycle by \(b\). Then \(b(s)=u\), \(b(t)=0\). Its alternating cup square is

\[
c(g,h)=b(g)\wedge g b(h).
\]

The relation cell maps to the bar chain

\[
[s\mid t]+[st\mid s]-[t\mid s]-[ts\mid t].
\]

The value of \(c\) on this chain is \(u\wedge(v-u)=u\wedge v\). The cellular coboundary with sign coefficients is \((a,b)\mapsto3a-3b\), obtained by differentiating the braid relation. Hence the coefficient image of the square is \(1\in\mathbb Z/3\), and is nonzero.

**Replication.** If \(q\mid n\), put \(r=n/q\), choose disjoint disks \(D_1,\ldots,D_r\), and choose homeomorphisms \(h_j:\mathbb C\to D_j\). The map

\[
(z_1,\ldots,z_q)\longmapsto
\bigl(h_j(z_i)\bigr)_{(j,i)\in[r]\times[q]}
\]

is equivariant for the diagonal embedding \(S_q\to S_n\), and descends to \(B_q\to B_n\). The fiber map \((j,i)\mapsto i\) induces \(I_{[n]}\to I_{[q]}\) on the restricted modules and sends the pulled-back relative class to \(\omega_q\). Its tensor powers send the corresponding cup powers to \(\omega_q^j\). Taking \(q=M(n)\) proves \(\omega_n^{M(n)-1}\ne0\).

**Sylow upper height.** The restricted covering for a Sylow \(p\)-subgroup has genus at most \(q_p=p^{v_p(n)}\), as proved in §6.4. The relative class pulls back to zero on the total space of its covering. The cup-product lower bound for genus, with local coefficients, therefore makes the restriction of \(\omega_n^{M(n)}\) zero for every Sylow subgroup. Ordinary cohomological restriction followed by transfer multiplies by the subgroup index. Those indices have gcd one, so \(\omega_n^{M(n)}=0\). Every higher power is zero and every lower power is nonzero, proving (28a).

This computes the primary height exactly. It does not prove equality between that height plus one and the genus.

### Vanishing in the six-point single-root case

For \(n=6\), \(H=S_5\), the primary three-mode obstruction satisfies

\[
\boxed{\beta_H^3=0.}
\tag{28}
\]

Restrict to the inverse images under \(\rho\) of Sylow subgroups of \(S_6\):

| Prime | Orbits on the six indices | Restricted mode upper bound | Index in \(S_6\) |
|---|---|---:|---:|
| \(2\) | \(4+2\) | \(2\), by selecting from the two-point orbit | \(45\) |
| \(3\) | \(3+3\) | \(3\), by selecting from a three-point orbit | \(80\) |
| \(5\) | \(5+1\) | \(1\), using the fixed point | \(144\) |

All restrictions of (26) vanish. Ordinary cohomological transfer with the stated local coefficients then gives

\[
45\beta_H^3=80\beta_H^3=144\beta_H^3=0.
\]

Since \(\gcd(45,80,144)=1\), equation (28) follows. This use of ordinary cohomological transfer is distinct from the Burnside-ring transfer in §6.3.

The source dimension is five, while \([6]^{*3}\) is a wedge of \(125\) two-spheres. Higher obstructions can still appear on the four- and five-dimensional cells. The primary calculation (28) does not decide between the two values in (24). Section 8 supplies the additional obstruction and proves that four modes are necessary.

### Why a finite Postnikov tower is not enough

Only finitely many Postnikov stages are relevant to a finite-dimensional source. Nevertheless, the choices of lifts at a stage are parameterized by cohomology groups that can have infinite free abelian summands. One must decide whether some choices make all later obstructions vanish. Merely computing the individual homotopy groups and the tower does not decide that existence problem.

For \(m=[G:H]\ge3\), (10) has at least two sphere summands. Whitehead products between distinct inclusions give infinite-order elements in

\[
\pi_{2k-3}(J_k(X)).
\]

Consequently the all-dimensional algorithm requiring finite unstable homotopy groups [11] does not cover these joins outside the range (9). The rational \(H\)-space algorithm [12] likewise cannot be invoked: the displayed rational Whitehead products obstruct its hypothesis.

The dimension-limited theorem in §4 is therefore used only where its hypotheses hold. Neither it nor an unbounded enumeration of subdivisions has supplied a negative decision for all the smaller thresholds.

## 8. Selecting one point from six: exact value and certificate

Let

\[
F_6=\{(z_1,\ldots,z_6)\in\mathbb C^6:z_i\ne z_j\text{ for }i\ne j\},
\qquad G=S_6,
\]

and let \(S_5\le S_6\) fix the sixth index. Use the unreduced convention for Schwarz genus: the genus is the least number of open sets with local sections.

**Theorem.** The covering that selects one point of an unordered six-point configuration has genus

\[
\boxed{g(6,S_5)=4.}
\]

The lower bound follows from the chain argument and finite rational and integral calculations below. The calculations are specified completely in the complete verifier `verify_genus6.py`, reproduced in the appendix; they do not rely on a numerical tolerance or a search cutoff. The matching upper bound is proved in §§6.3–6.4 above. This establishes this particular input, not an exact decision procedure for all subgroups and all numbers of points.

### 8.1. From three modes to an equivariant map

Put \(X=[6]\), with its permutation action, and \(Y=X*X*X\). A three-set cover with local sections is equivalent to a \(G\)-equivariant map

\[
f:F_6\longrightarrow Y.
\tag{S1}
\]

Indeed, a partition of unity subordinate to the three local-section domains gives the three join coordinates. Conversely, the locus where the \(i\)-th coordinate is positive gives the \(i\)-th local section. This is Schwarz's fiberwise-join construction; [1, Propositions 1.2–1.3] give the construction and the associated-bundle/equivariant-map correspondence.

Write

\[
A=\mathbb Z[X],\qquad \epsilon:A\to\mathbb Z,
\qquad I=\ker\epsilon,\qquad V=I^{\otimes3}.
\]

The join has dimension two, is simply connected, and

\[
H_2(Y;\mathbb Z)=V\cong\mathbb Z^{125}.
\]

The displayed identification is the tensor-product identification of the reduced homology of a join: its top cycles in the simplicial chain group \(A^{\otimes3}\) are precisely \(I^{\otimes3}\). In particular, \(H^4(Y;\mathbb Q)=0\).

Consequently, an equivariant map (S1) gives a \(G\)-equivariant linear map

\[
f^*:V_{\mathbb Q}^*\longrightarrow H^2(F_6;\mathbb Q)
\]

whose image \(U\) satisfies

\[
u\smile v=0\quad\text{for every }u,v\in U.
\tag{S2}
\]

Here \(V_{\mathbb Q}=V\otimes\mathbb Q\), and \(V_{\mathbb Q}^*=\operatorname{Hom}_{\mathbb Q}(V_{\mathbb Q},\mathbb Q)\). Throughout, the left action on cohomology is \(g\cdot\alpha=(g^{-1})^*\alpha\).

### 8.2. The integral cochain forced by an actual map

Let \(K\) be the free \(G\)-equivariant Salvetti model of \(F_6\). It has dimension five, and its quotient has one \(r\)-cell for each \(r\)-element subset of \(\{1,2,3,4,5\}\). The equivariant model and the quotient cell description are given in [14, Theorem 1.4 and its proof] and [2, Theorem 3.13]. Write

\[
C^r(M)=\operatorname{Hom}_{\mathbb ZG}(C_r(K),M)
\]

for cellular cochains with a \(G\)-module \(M\). Every \(C_r(K)\) is a free \(\mathbb ZG\)-module.

The following chain argument identifies the cochain needed later without making an assumption about comparison maps to a bar resolution.

#### A chain complex for the join

Consider the augmented complex

\[
L_2=A\otimes I\otimes I
\xrightarrow{d_2}
L_1=A\otimes I
\xrightarrow{d_1}
L_0=A
\xrightarrow{\epsilon}\mathbb Z,
\]

where

\[
d_1(x\otimes u)=\epsilon(x)u,
\qquad
d_2(x\otimes u\otimes v)=\epsilon(x)u\otimes v.
\tag{S3}
\]

In the second formula, the first \(u\in I\) is included in \(A\). This complex is exact in degrees zero and one, and \(\ker d_2=V\).

There is an integral \(G\)-equivariant chain map from the simplicial chains of \(Y\) to \(L\). Order a simplex's vertices by their join factors and set

\[
\begin{aligned}
[x]&\longmapsto x,\\
[x,y]&\longmapsto x\otimes(y-x),\\
[x,y,z]&\longmapsto x\otimes(y-x)\otimes(z-y).
\end{aligned}
\tag{S4}
\]

For example,

\[
\begin{aligned}
&y\otimes(z-y)-x\otimes(z-x)+x\otimes(y-x)\\
&\hspace{25mm}=(y-x)\otimes(z-y),
\end{aligned}
\]

which verifies the degree-two chain identity. On a top cycle in \(I^{\otimes3}\), expansion of the last line of (S4) leaves only \(x\otimes y\otimes z\): each other term omits one of the three labels and therefore vanishes after summation against that factor's augmentation-zero coefficients. Thus (S4) induces the identity on \(H_2(Y)=V\).

#### Recursive lifts

Choose \(e=e_6\in A\). Define an equivariant zero-cochain \(b_0\in C^0(A)\) by assigning \(e\) to the chosen representative of the unique vertex orbit. Set

\[
z_1=\delta b_0\in C^1(I).
\]

For each chosen edge representative, lift \(z_1\) to

\[
b_1=e\otimes z_1\in C^1(A\otimes I),
\qquad z_2=\delta b_1\in C^2(I^{\otimes2}).
\]

Similarly, on each chosen two-cell representative put

\[
b_2=e\otimes z_2\in C^2(A\otimes I^{\otimes2}),
\qquad z_3=\delta b_2\in C^3(V).
\tag{S5}
\]

The formulas with \(e\) prescribe values on cell-orbit representatives and are then extended equivariantly; tensoring with \(e\) is not asserted to be an equivariant coefficient homomorphism. Exactness of the augmentation sequence shows that the successive coboundaries take values in the indicated tensor powers of \(I\). Their cohomology classes are the corresponding powers of the relative Berstein–Schwarz class, but the argument below uses the explicit cochains (S5).

Suppose that (S1) exists. Equivariant cellular approximation followed by (S4) gives a chain map \(t:C_*(K)\to L_*\). It can be changed by an integral equivariant chain homotopy so that

\[
t_0=b_0,\qquad t_1=b_1.
\]

For the first adjustment, lift \(b_0-t_0\), which takes values in \(\ker\epsilon\), through \(d_1\). For the second, lift the remaining degree-one difference, which takes values in \(\ker d_1\), through \(d_2\). These lifts exist equivariantly because the source chain modules are free. After these adjustments, \(b_2-t_2\) takes values in \(\ker d_2=V\). Write it as \(a\in C^2(V)\). Since \(L_3=0\), the chain-map identity gives

\[
t_2=b_2-a,
\qquad \delta a=z_3.
\tag{S6}
\]

Thus a genuine equivariant map supplies an **integral** cochain \(a\) satisfying (S6).

#### The rational shift and the induced map on cohomology

Put

\[
\bar e=\frac16\sum_{i=1}^6e_i,
\qquad w=e_6-\bar e,
\qquad q=w\otimes z_2\in C^2(V_{\mathbb Q}).
\tag{S7}
\]

The average \(\bar e\) is invariant. Since \(\delta z_2=0\), equations (S5) and (S7) give

\[
\delta q=z_3.
\tag{S8}
\]

There is a rational equivariant chain map \(L_{\mathbb Q}\to V_{\mathbb Q}[2]\), zero below degree two, whose degree-two map is

\[
p_2(x\otimes u\otimes v)
=(x-\epsilon(x)\bar e)\otimes u\otimes v.
\]

It induces the identity on \(H_2(L)=V\). Applying it to (S6) gives

\[
p_2t_2=q-a.
\tag{S9}
\]

It follows that the class of \(q-a\), after forgetting equivariance, is exactly the \(V_{\mathbb Q}\)-valued cohomology class associated to the induced homomorphism \(H_2(K;\mathbb Q)\to V_{\mathbb Q}\). Under the natural dual identification, its coordinate map is \(f^*:V_{\mathbb Q}^*\to H^2(K;\mathbb Q)\).

Since taking invariants of rational finite-group modules is exact, restriction identifies

\[
H^2(K/G;V_{\mathbb Q})
\cong
\bigl(V_{\mathbb Q}\otimes H^2(K;\mathbb Q)\bigr)^G
\cong
\operatorname{Hom}_G\bigl(V_{\mathbb Q}^*,H^2(K;\mathbb Q)\bigr).
\tag{S10}
\]

Equations (S9)–(S10) justify the precise affine shift \(q\) used in the certificate.

### 8.3. Explicit cellular coordinates

Let \(s_i=(i,i+1)\), and let \(W_J\le S_6\) be generated by \(\{s_j:j\in J\}\). If \(s\in J\), let \(W_J^{J\setminus\{s\}}\) denote the minimal representatives of the right cosets \(W_J/W_{J\setminus\{s\}}\). In permutation notation, these are exactly the \(u\in W_J\) such that

\[
u(i)<u(i+1)\quad(i\in J\setminus\{s\}).
\]

The verifier uses the cellular differential

\[
(\delta c)_J=
\sum_{s\in J}
\sum_{u\in W_J^{J\setminus\{s\}}}
(-1)^{\operatorname{pos}(s,J)+\ell(u)}\,
u\,c_{J\setminus\{s\}},
\tag{S11}
\]

where \(\operatorname{pos}(s,J)\) starts at zero. Compare [14, §1.2, proof of Theorem 1.8] and the explicit local-coefficient formula [15, (2.1)–(2.2), Theorem 2.10]. Formula (S11) is the negative of the latter differential; multiplying every degree-\(r\) cell by \((-1)^r\) gives this convention. This is a change of cellular orientations.

Use \(b_i=e_i-e_6\), \(1\le i\le5\), as the basis of \(I\), and the lexicographic tensor basis of \(V\). Then

\[
C^1(V)\cong\mathbb Z^{625},\qquad
C^2(V)\cong\mathbb Z^{1250},\qquad
C^3(V)\cong\mathbb Z^{1250}.
\]

Write \(M_1\) and \(M_2\) for the differentials into and out of \(C^2(V)\). Direct substitution in (S5) gives

\[
(z_2)_{\{4,5\}}=b_5\otimes(b_5-b_4),
\qquad (z_2)_J=0\quad(J\ne\{4,5\}).
\]

Consequently \(6q\) is integral, with its only nonzero cell block

\[
(6q)_{\{4,5\}}
=-\sum_{i=1}^5 b_i\otimes b_5\otimes(b_5-b_4).
\tag{S12}
\]

The program constructs these matrices and cochains from (S11) and verifies \(M_2M_1=0\) and \(M_2(6q)=6z_3\).

### 8.4. All invariant images satisfying the cup-product condition

Set \(R=H^*(F_6;\mathbb Q)\). Arnold's presentation gives degree-one generators \(a_{ij}=a_{ji}\), with the exterior-algebra rules and

\[
a_{ik}a_{jk}=a_{ij}a_{jk}-a_{ij}a_{ik}
\qquad(i<j<k).
\tag{S13}
\]

An additive basis consists of products whose larger endpoints are distinct, ordered by increasing larger endpoint. These are the theorem and Corollary 3 of [13, p. 228]. They give \(\dim R^2=85\) and \(\dim R^4=274\). Permutations act by \(g a_{ij}=a_{g(i),g(j)}\).

Define

\[
\theta=\sum_{i<j}a_{ij},\qquad
\partial a_{ij}=1.
\]

The degree-minus-one derivation \(\partial\) descends through (S13), satisfies \(\partial^2=0\), and has \(\partial\theta=15\). Therefore

\[
P=1-\frac{\theta\partial}{15}
\tag{S14}
\]

is a \(G\)-equivariant algebra projection. To verify multiplicativity, expand \(P(uv)\) using the derivation rule and compare with \(P(u)P(v)\); the remaining quadratic term is zero because \(\theta^2=0\).

In degree two,

\[
R^2=W\oplus R_0^2,
\qquad W=\theta R^1=\ker P,
\qquad R_0^2=\operatorname{im}P.
\]

The dimensions are \(14\) and \(71\). Indeed, if \(\theta v=0\) for \(v\in R^1\), applying \(\partial\) gives \(15v=\theta\partial v\), so the kernel of \(v\mapsto\theta v\) is exactly \(\mathbb Q\theta\).

If \(U\le R^2\) satisfies (S2), then \(P(U)\le R_0^2\) also satisfies (S2). We now determine the possible irreducible submodules of \(P(U)\).

#### Why the calculation exhausts all possibilities

For each partition \(\lambda\vdash6\), fill its Young diagram along rows by \(1,\ldots,6\), and form

\[
c_\lambda=
\left(\sum_{r\in\operatorname{Row}_\lambda}r\right)
\left(\sum_{s\in\operatorname{Col}_\lambda}\operatorname{sgn}(s)s\right).
\]

The normalized Young symmetrizer is a primitive idempotent. It acts with rank one on the irreducible representation of shape \(\lambda\) and with rank zero on every other irreducible representation. See [16, Theorem 4.3, p. 46]; the rank-one assertion also follows by writing the corresponding simple group-algebra summand as a matrix algebra and using primitivity. Therefore, if shape \(\lambda\) has multiplicity \(m\) in \(R_0^2\), the image of \(c_\lambda\) has dimension \(m\), and the irreducible submodules of this isotypic summand correspond to rational lines in that image.

The verifier computes the integer matrix \(Y_\lambda=c_\lambda(15P)\). If \(h_\lambda\) is the product of hook lengths, it checks

\[
Y_\lambda^2=15h_\lambda Y_\lambda.
\]

Thus its rational rank is exactly \(\operatorname{tr}(Y_\lambda)/(15h_\lambda)\). Modular pivots only select independent columns; their number is checked against this exact rank.

The resulting decomposition and necessary cup tests are:

| Shape \(\lambda\) | Irreducible dimension | Multiplicity in \(R_0^2\) | Lines whose generated module satisfies (S2) |
|---|---:|---:|---|
| \((5,1)\) | 5 | 1 | None |
| \((4,2)\) | 9 | 1 | None |
| \((4,1,1)\) | 10 | 2 | One line, denoted \(U_{10}\) after taking its orbit span |
| \((3,3)\) | 5 | 1 | None |
| \((3,2,1)\) | 16 | 2 | One line, denoted \(U_{16}\) after taking its orbit span |

Every other partition has multiplicity zero. The dimension check is

\[
5+9+2\cdot10+5+2\cdot16=71.
\]

For each multiplicity-one shape, the square of the selected nonzero vector is nonzero. For a multiplicity-two shape, let \(v_1,v_2\) be the two selected columns, divided by their common integer gcd. All rational lines are represented by \(v_1+t v_2\), together with the line \(\mathbb Qv_2\). Reducing their squares with (S13), the gcd of their coordinate polynomials is

\[
\begin{array}{c|c|c}
\lambda&\text{gcd}&\text{accepted }t\\ \hline
(4,1,1)&8t^2-2&-1/2\\
(3,2,1)&2t+2&-1.
\end{array}
\]

The line at infinity is excluded by its nonzero square in both cases. For \((4,1,1)\), \(t=1/2\) has zero square but fails \(v\smile gv=0\): the permutation \((0,1,4,5,2,3)\) in zero-based image notation gives a nonzero product coordinate equal to \(144\) in the program's normalization. Each accepted vector is checked against all \(720\) permutations. This verifies that its entire orbit span satisfies (S2), since

\[
(gv)\smile(hv)=g\bigl(v\smile(g^{-1}hv)\bigr).
\]

Semisimplicity over \(\mathbb Q\) completes the exhaustion argument. Any invariant submodule satisfying (S2) is a direct sum of irreducible submodules, and each of those appears among the tested lines. Hence every invariant \(U\) satisfying (S2) obeys

\[
\boxed{U\subseteq S:=W\oplus U_{10}\oplus U_{16},\qquad\dim S=40.}
\tag{S15}
\]

Only the inclusion (S15) is used. No assertion that \(S\) itself satisfies (S2) is needed.

### 8.5. Every rational cohomology class with image in \(S\)

Let \(E\) be the rational permutation module with basis \(e_{ij}\), \(i<j\). Its basis is indexed by the same pairs as the degree-one generators. The cup-product quotient is the surjection

\[
\mathcal R:\Lambda^2 E\longrightarrow R^2,
\qquad e_{ij}\wedge e_{kl}\longmapsto a_{ij}a_{kl}.
\tag{S16}
\]

Since \(\mathbb QG\) is semisimple, every equivariant map \(V_{\mathbb Q}^*\to R^2\) lifts through (S16). The pair-indexed orthonormal basis identifies \(\Lambda^2E\) with its dual. Thus all such lifts are transposes of maps

\[
F:\Lambda^2E\longrightarrow V_{\mathbb Q},
\qquad F\in\operatorname{Hom}_G(\Lambda^2E,V_{\mathbb Q}).
\tag{S17}
\]

In matrix coordinates the resulting cohomology map is \(\mathcal R F^{\mathsf T}\).

The space (S17) has a basis of \(29\) maps in the verifier. Their construction is exhaustive: unordered pairs of distinct edges have precisely two permutation orbits, according to whether the edges meet. For a representative wedge \(r\), let \(T\) be the stabilizer of its two edges as an unordered pair and let \(\chi:T\to\{\pm1\}\) record whether a permutation reverses their wedge order. A map (S17) is determined on this orbit by a vector \(v\in V_{\mathbb Q}\) with

\[
tv=\chi(t)v\quad(t\in T).
\]

The operator \(\sum_{t\in T}\chi(t)t\) projects onto this subspace after division by \(|T|\). Its rank is determined exactly by its trace, and the program checks that its selected columns have that rank. Extending each selected vector equivariantly gives all maps (S17).

#### Cellular representatives and the factor eight

There is a crossed homomorphism from the braid group to the pair module,

\[
c:\operatorname{Br}_6\longrightarrow E,
\qquad c(\sigma_i)=e_{i,i+1},
\qquad c(uv)=c(u)+u c(v).
\]

The braid relations verify its existence directly. On a standard pure generator encircling the diagonal \(z_i=z_j\), its value is \(2e_{ij}\); this follows by conjugating \(\sigma_i^2\). Consequently, on the pure braid group,

\[
[c]=2\sum_{i<j}a_{ij}\otimes e_{ij}.
\]

Applying \(E\otimes E\to\Lambda^2E\) to its cup square gives

\[
8\sum_{e<f}a_ea_f\otimes(e\wedge f).
\tag{S18}
\]

The factor is \(2^2\) from the two pure-generator values, times \(2\) because the ordered terms \((e,f)\) and \((f,e)\) agree after both degree-one factors and both coefficient factors are interchanged.

The verifier uses the negative of this exterior cup cocycle. Its value \(U_{ij}\in\Lambda^2E\) on the two-cell \(\{i,j\}\) is

\[
U_{ij}=
\begin{cases}
-2e_{i,i+1}\wedge e_{j,j+1},&j>i+1,\\[2mm]
-2\bigl(e_{i,i+1}\wedge e_{i,i+2}
+e_{i,i+1}\wedge e_{i+1,i+2}
+e_{i,i+2}\wedge e_{i+1,i+2}\bigr),&j=i+1.
\end{cases}
\tag{S19}
\]

These formulas follow by evaluating the cup cocycle on the bar chains

\[
[a\mid b]-[b\mid a]
\]

for a commuting relation and

\[
[a\mid b]+[ab\mid a]-[b\mid a]-[ba\mid b]
\]

for \(aba=bab\), with the global negative sign in (S19). The degree-two cells in (S11) retain the standard relation-cell orientations, while the degree-one orientations are reversed.

For each \(F\) in (S17), define the cellular cochain \(C_F\) by \((C_F)_{ij}=F(U_{ij})\). Its image under (S10) is

\[
-8\mathcal R F^{\mathsf T}.
\tag{S20}
\]

The scalar \(-8\) is nonzero over \(\mathbb Q\). Therefore these cochains span all rational degree-two cohomology classes. Their maps have image in \(S\) exactly when \(\mathcal RF^{\mathsf T}\) has image in \(S\).

Let \(Q\) be a rational matrix with kernel \(S\). The verifier solves the linear equations

\[
Q\mathcal R F^{\mathsf T}=0
\tag{S21}
\]

in the \(29\)-dimensional space (S17). The solution space has dimension \(16\). Its chosen rational basis is rescaled to integral vectors, producing \(16\) integral cochains. Put their columns in a matrix \(C\), and set

\[
L=[\,M_1\mid C\,]\in\operatorname{Mat}_{1250\times641}(\mathbb Z).
\tag{S22}
\]

It follows from (S10), (S16)–(S21) that

\[
\operatorname{col}_{\mathbb Q}(L)
=\{v\in\ker(M_2\otimes\mathbb Q):
\text{the cohomology map of }[v]\text{ has image in }S\}.
\tag{S23}
\]

The \(M_1\) columns account for every coboundary. This establishes the completeness required for the subsequent exclusion; it is not enough merely to find some classes with image in \(S\).

### 8.6. The integral contradiction

The program specifies an integral row vector \(\lambda\in\mathbb Z^{1250}\), with \(90\) nonzero entries, and checks the exact identities

\[
\boxed{\lambda L=0,\qquad \lambda(6q)=22.}
\tag{S24}
\]

The final dot products use arbitrary-precision integer arithmetic. All entries of \(\lambda\) and every matrix construction are included in the program. To check the second value against (S12), use the program's zero-based coordinate indexing. The ten possible nonzero coordinates of \(6q\) are

\[
1148+25i\text{ with value }+1,
\qquad1149+25i\text{ with value }-1,
\quad0\le i<5.
\]

Among those coordinates, \(\lambda\) is nonzero only at \(1148\), where its value is \(22\).

If an equivariant map (S1) existed, §8.2 would give an integral \(a\) such that \(q-a\) represents its induced cohomology map. By (S2), (S15), and (S23),

\[
q-a\in\operatorname{col}_{\mathbb Q}(L).
\]

Applying (S24) would give

\[
\lambda a=\lambda q=\frac{22}{6}=\frac{11}{3}.
\]

The left side is an integer, a contradiction. Hence (S1) does not exist and

\[
g(6,S_5)\ge4.
\tag{S25}
\]

### 8.7. Verification scope

Run the companion certificate with Python and its stated NumPy and SymPy dependencies:

```text
python verify_genus6.py
```

The calculation uses finite permutation enumeration, the integral rewrite rule (S13), exact polynomial gcds, exact rational nullspaces, and the integral identities (S24). Reduction modulo seven is used only to choose candidate bases. For every completeness claim, the selected rank is checked against an exact trace rank, or the computed rational nullspace is checked against the entire original system. The cup-product contractions use bounded integer arrays; the program checks the relevant coefficient bounds. The final certificate dot products use arbitrary-precision integers.

The independent mathematical obligations are the Salvetti differential (S11), Arnold's ring presentation (S13), the primitive Young-symmetrizer fact, and the explicit arguments in §§8.1–8.2 and §8.5 connecting these calculations to a genuine equivariant map. Those obligations are stated above rather than inferred from successful matrix identities.


### 8.8. Matching upper bound and the optimal-cover construction

Sections 6.3–6.4 supply the four-mode upper bound. Together with the exclusion just proved, they give \(g(6,S_5)=4\). For this threshold the hypotheses of Theorem 2 hold: the source dimension is five and the fourfold join is two-connected. Its positive decision followed by the terminating simplicial-map search in §4, then formulas (2)–(3), constructs an optimal cover and its sections.

The primary height from (28a) is two, so this example proves within the family of Q23 that genus need not equal primary height plus one.

## 9. An exact decision for every subgroup on five points

Let

\[
F_5=\{(z_1,\ldots,z_5)\in\mathbb C^5:z_i\ne z_j\ (i\ne j)\},
\qquad B_5=F_5/S_5,
\]

and use the unreduced Schwarz genus. This section gives a terminating exact criterion for

\[
g(5,H)=\operatorname{genus}(F_5/H\longrightarrow B_5)
\]

for every subgroup \(H\le S_5\) given by generators. In particular, it resolves the algorithmic gap at the three-fold join in dimension four. It does not give a numerical value for \(H=\operatorname{AGL}(1,5)\): the finite secondary-obstruction systems specified below have not been evaluated for that input.

**Theorem 3.** For every \(H\le S_5\), the condition \(g(5,H)\le3\) is equivalent to solvability of one of three effectively computable finite systems of quadratic congruences. Each system has variables ranging over \(\{0,\ldots,239\}\), and its coefficient group is finite and annihilated by \(120\). A positive answer constructs a three-mode cover. Consequently, together with the two-mode classification and the stable-range decision theorem, \(g(n,H)\) has an exact terminating algorithm for every \(n\le5\).

The finite algebra input is certified by the complete companion program `verify_genus5_squarezero.py`. The secondary-obstruction computations use the constructive Moore–Postnikov algorithms in [5, Theorem 3.3 and Proposition 3.7]; those two results do not require the stable dimension inequality. The effectivity section below specifies their use.

### 9.1. The join and its first two homotopy groups

Set

\[
G=S_5,\qquad X=G/H,\qquad m=|X|,
\qquad I=\ker(\mathbb Z[X]\xrightarrow{\epsilon}\mathbb Z),
\qquad V=I^{\otimes3}.
\]

The case \(H=G\) is immediate, so suppose \(m>1\). Let \(J=X*X*X\). The join criterion says

\[
g(5,H)\le3
\quad\Longleftrightarrow\quad
\text{there is a }G\text{-equivariant map }F_5\to J.
\tag{F1}
\]

Let \(K\) be a finite free \(G\)-equivariant Salvetti model for \(F_5\). Its dimension is four, and \(K/G\) has one cell for each subset of the four standard Coxeter generators. In particular, it has six two-cells [15]. We use

\[
C^j(M)=\operatorname{Hom}_{\mathbb ZG}(C_j(K),M)
\]

for its local-coefficient cellular cochains.

The simply connected two-dimensional complex \(J\) is homotopy equivalent to a wedge of \(r=(m-1)^3\) two-spheres. Its homotopy groups in the relevant degrees are naturally

\[
\pi_2(J)=V,\qquad \pi_3(J)=\Gamma(V).
\tag{F2}
\]

Here \(\Gamma\) is Whitehead's integral quadratic functor. If \(v_1,\ldots,v_r\) is a basis of the free abelian group \(V\), then \(\Gamma(V)\) is free abelian of rank \(r(r+1)/2\), with one Hopf generator for each \(v_i\) and one Whitehead-product generator for each pair \(i<j\). Its action by \(G\) is induced functorially by the matrices on \(V\) [17; 18].

Thus a primary lift is controlled by a degree-three obstruction with coefficients in \(V\). Once it exists, the only remaining obstruction to a map on the four-dimensional source is a class

\[
o(a)\in H^4(B_5;\Gamma(V)).
\tag{F3}
\]

There are no cells of dimension five or higher on which a further existence obstruction could arise.

### 9.2. Exactly three possible rational linear families

Write \(A=H^*(F_5;\mathbb Q)\). Arnold's presentation has degree-one generators \(a_{ij}=a_{ji}\), the exterior-algebra rules, and

\[
a_{ik}a_{jk}=a_{ij}a_{jk}-a_{ij}a_{ik}\qquad(i<j<k).
\tag{F4}
\]

A basis consists of products with distinct larger endpoints [13]. Hence \(\dim A^2=35\) and \(\dim A^4=24\). The group permutes the indices.

Define

\[
\theta=\sum_{i<j}a_{ij},\qquad \partial(a_{ij})=1,
\]

with \(\partial\) extended as a derivation of degree \(-1\). It respects (F4), has \(\partial^2=0\), and satisfies \(\partial\theta=10\). The algebra projection

\[
P=1-\frac{\theta\partial}{10}
\]

splits \(A\) as \(\Lambda(\theta)\otimes A_0\), where \(A_0=\ker\partial\). In degree two put

\[
S_0=A_0^2,\qquad S_1=W=\theta A^1.
\tag{F5}
\]

Their dimensions are \(26\) and \(9\). Both have every pairwise product zero. For \(W\), this follows from \(\theta^2=0\). For \(A_0^2\), note that \(A^5=0\), while multiplication by \(\theta\) is injective on \(A_0\), since \(\partial(\theta u)=10u\) there. Therefore \(A_0^4=0\).

Use the partition notation for rational Specht modules. The degree-two decomposition is

\[
A^2\cong 2[4,1]\oplus2[3,2]\oplus2[3,1,1]\oplus[2,2,1].
\tag{F6}
\]

The module \(W\) is \([4,1]\oplus[3,2]\). Let \(W_{32}\) be its unique summand of type \([3,2]\), of dimension five. In the twelve-dimensional isotypic subspace of type \([3,1,1]\), define

\[
U=\{u\in (A_0^2)_{[3,1,1]}:
       w u=0\text{ for every }w\in W_{32}\}.
\]

The verifier proves that \(U\) is a single irreducible summand, of dimension six. Define the third space by

\[
S_2=W_{32}\oplus U,
\qquad \dim S_2=11.
\tag{F7}
\]

Its products vanish: the products within \(W_{32}\) vanish because it is a subspace of \(W\), the products within \(U\) vanish because it is a subspace of \(A_0^2\), and the mixed products vanish by the definition of \(U\).

**Classification lemma.** If \(T\le A^2\) is \(G\)-invariant and \(uv=0\) for all \(u,v\in T\), then \(T\) is a subspace of at least one of \(S_0,S_1,S_2\). These are the three maximal invariant subspaces with this property.

Here is why the finite calculation proves the lemma. A primitive Young symmetrizer has a rank-one action on its Specht module and zero action on the other irreducible modules [16]. Its image in an isotypic summand therefore identifies the multiplicity space. For each partition \(\lambda\), the verifier computes its Young matrix \(Y_\lambda\), checks

\[
Y_\lambda^2=h_\lambda Y_\lambda,
\]

and obtains its exact rational rank as \(\operatorname{tr}(Y_\lambda)/h_\lambda\), where \(h_\lambda\) is the hook product. These ranks prove (F6).

For the two-dimensional multiplicity spaces of types \([4,1]\) and \([3,2]\), write a vector as \(v_1+t v_2\), also allowing the projective point at infinity. The exact gcd of all coordinate polynomials of

\[
(v_1+t v_2)\,g(v_1+t v_2),\qquad g\in S_5,
\]

has precisely two rational projective roots. They give the unique primitive line in \(A_0^2\) and the unique central line in \(W\). Consequently, a square-zero invariant subspace can use at most one of these two copies of either type. The entire isotypic subspace of type \([3,1,1]\), including cross products between its two copies, and the summand of type \([2,2,1]\), have zero products and lie in \(A_0^2\).

The remaining mixed products give the following annihilators:

| Central summand required in \(T\) | Permitted type \([4,1]\) | Permitted type \([3,2]\) | Permitted multiplicity in type \([3,1,1]\) | Permitted type \([2,2,1]\) |
|---|---|---|---:|---|
| Central \([4,1]\) | Central copy only | Central copy only | 0 | None |
| Central \([3,2]\) | Central copy only | Central copy only | 1, namely \(U\) | None |

Each entry is checked by an exact rational nullspace of all 120 orbit-product equations. If \(T\) uses neither central copy, it lies in \(S_0\). If it uses central \([4,1]\), it lies in \(S_1\), whether or not it also uses central \([3,2]\). If it uses central \([3,2]\) without central \([4,1]\), it lies in \(S_2\). This proves completeness, including the possibility of both central summands. The verifier also checks invariance and all pairwise products in each final space directly.

### 9.3. The integral primary affine lattices

Choose \(e\in X\), write \(\bar e=m^{-1}\sum_{x\in X}x\), and use the augmentation complex

\[
\mathbb Z[X]\otimes I^{\otimes2}
\longrightarrow\mathbb Z[X]\otimes I
\longrightarrow\mathbb Z[X]\longrightarrow\mathbb Z.
\]

The differentials augment the first factor and then include the next \(I\) into \(\mathbb Z[X]\). Its homology in degree two is \(V\), and it is exact below degree two. The chain map from the join sends

\[
[x]\mapsto x,\qquad
[x,y]\mapsto x\otimes(y-x),\qquad
[x,y,z]\mapsto x\otimes(y-x)\otimes(z-y).
\tag{F8}
\]

It induces the identity on \(H_2(J)=V\).

On chosen cell-orbit representatives define recursively

\[
b_0=e,\quad z_1=\delta b_0,\quad
b_1=e\otimes z_1,\quad z_2=\delta b_1,\quad
b_2=e\otimes z_2,\quad z_3=\delta b_2.
\]

Values on other cells are extended equivariantly. The cochain \(z_3\in C^3(V)\) represents the primary obstruction. Set

\[
q=(e-\bar e)\otimes z_2\in C^2(V_{\mathbb Q}),
\qquad \delta q=z_3.
\tag{F9}
\]

The primary lifts are the integral solutions of \(\delta a=z_3\), modulo integral two-coboundaries. This description is sufficient as well as necessary. One explicit model makes this clear: let the simplices of \(P\) in dimension \(s\) be augmentation-one chain maps \(C_*(\Delta^s)\to L\), where \(L\) is the displayed augmentation complex truncated in degrees zero through two, and let simplicial operators act by precomposition. This is the simplicial chain-map realization of the complex. Nonequivariantly, \(L\) splits as \(\mathbb Z[0]\oplus V[2]\) plus contractible pairs: use \(\mathbb Z[X]=\mathbb Ze\oplus I\) in every first tensor factor. Consequently the augmentation-one component \(P\) is a \(K(V,2)\). Formula (F8) gives a \(G\)-map \(J\to P\) inducing the identity on \(\pi_2\), so it is an explicit equivariant second Postnikov stage. This is the same chain-to-simplicial correspondence underlying the cochain models in [5, §2.15].

Each integral \(a\) with \(\delta a=z_3\) gives the chain map

\[
t_0=b_0,\qquad t_1=b_1,\qquad t_2=b_2-a,
\]

with all higher maps zero. Its chain identities are precisely the recursive definitions and \(\delta a=z_3\). Thus it gives a genuine primary-stage map. Conversely, exactness below degree two and the free source modules normalize every primary map to this form. Normalized maps are homotopic precisely when their cochains differ by \(\delta C^1(V)\). The set of lifts, when nonempty, is therefore an affine copy of \(H^2(B_5;V)\). This argument can be made on a simplicial subdivision; cellular chain equivalence gives the stated Salvetti coordinates.

The rational class of a primary lift is represented by \(q-a\). To see its normalization, use (F8) to normalize the chain map in degrees zero and one to \(b_0,b_1\), using exactness and the free source modules. Its degree-two map then has the form \(b_2-a\). The rational chain projection

\[
x\otimes u\otimes v\longmapsto
(x-\epsilon(x)\bar e)\otimes u\otimes v
\]

sends this map to \(q-a\) and induces the identity on degree-two homology. Hence restriction gives the corresponding coordinate map

\[
\rho([q-a])\in
\operatorname{Hom}_G(V_{\mathbb Q}^*,A^2).
\tag{F10}
\]

Here rational restriction is an isomorphism

\[
H^2(B_5;V_{\mathbb Q})
\cong (V_{\mathbb Q}\otimes A^2)^G,
\]

because invariants for a finite group are exact over \(\mathbb Q\).

For \(j=0,1,2\), define the rational linear space

\[
L_j=\{z\in Z^2(B_5;V_{\mathbb Q}):
       \operatorname{im}\rho([z])\subseteq S_j\}
\]

and the integral affine set

\[
\mathcal A_j=(q+L_j)\cap C^2(V).
\tag{F11}
\]

The sign in (F11) is immaterial since \(L_j\) is linear. Every element automatically satisfies \(\delta a=z_3\). Every primary lift whose rational coordinate map has image in \(S_j\) belongs to \(\mathcal A_j\).

These sets are computable by rational linear algebra and integer Smith normal form. The restriction map is computed on the finite free model by evaluating equivariant cochains on every group translate. The Arnold degree-one classes are obtained from pairwise crossing cocycles, normalized to evaluate to one on a pure braid winding strand \(i\) once positively around strand \(j\); their cup products give the displayed basis of degree two. Thus the coordinate map in (F10), and each linear condition defining \(L_j\), are finite rational matrix calculations. For example, find an integer matrix \(D_j\) with rational kernel \(L_j\), and solve

\[
D_j a=D_j q,\qquad a\in\mathbb Z^{6r}.
\]

If the right side is not integral, or the integer system is inconsistent, discard the family. Otherwise compute one solution \(a_j\) and an integral basis \(\ell_{j,1},\ldots,\ell_{j,s_j}\) for the saturated lattice

\[
\Lambda_j=L_j\cap C^2(V).
\]

Then

\[
\mathcal A_j=a_j+\sum_{i=1}^{s_j}\mathbb Z\ell_{j,i},
\qquad s_j\le6r.
\tag{F12}
\]

Using integral cochains in (F11) retains all torsion primary choices. No choice is discarded merely because its rational cohomology class vanishes. An implementation using a simplicial subdivision can use its number of two-cell orbits in place of six; the same finite procedure and proof apply.

### 9.4. All obstruction values on these families are 120-torsion

Fix one nonempty family \(\mathcal A_j\). Its primary maps extend over the three-skeleton, and the obstruction (F3) to extending over the four-skeleton is well-defined independently of the chosen three-cell fillings: changing those fillings changes its cocycle by a coboundary.

On the pure cover \(F_5\), the join bundle is a product. Rationally, the next Postnikov invariant of a wedge of two-spheres is the universal quadratic cup-product invariant. Its coordinates are degree-four products of degree-two classes; equivalently, \(H^4(K(V,2);\mathbb Q)\) is the symmetric square of \(V_{\mathbb Q}^*\), with the natural quadratic coefficient identification [17; 18]. Every class in \(S_j\) has zero product with every other class in \(S_j\). Therefore

\[
\operatorname{res}\bigl(o(a)\otimes\mathbb Q\bigr)=0
\qquad(a\in\mathcal A_j).
\]

Restriction is rationally injective by transfer, so \(o(a)\) is torsion.

The pure braid group acts trivially on \(\Gamma(V)\). Arnold's integral basis shows that \(H^4(F_5;\mathbb Z)\) is free abelian. Since \(\Gamma(V)\) is free abelian, \(H^4(F_5;\Gamma(V))\) is free abelian as well. Restriction annihilates the torsion subgroup

\[
T=\operatorname{Tor}H^4(B_5;\Gamma(V)).
\]

For this covering of degree \(|S_5|=120\), restriction followed by transfer is multiplication by \(120\), including with the indicated local coefficients. Consequently

\[
120T=0.
\tag{F13}
\]

The group \(T\) is finite because the cochain groups of the finite source, with these finite-rank coefficients, are finitely generated.

### 9.5. Quadratic dependence, including the local coefficients

The following argument uses the actual third-stage invariant of this join bundle. It does not assume the existence of an unrestricted universal Pontryagin-square operation for arbitrary local systems.

Choose one primary section \(a_j\). It identifies the pulled-back second stage, up to fibre homotopy, with the local Eilenberg–MacLane group bundle

\[
E=K_{B_5}(V,2)\longrightarrow B_5
\]

with its zero section. Let \(\kappa\in H^4(E;\Gamma(V))\) be the next invariant. The obstruction of a section is its pullback of \(\kappa\).

Let \(\mu:E\times_{B_5}E\to E\) be fibrewise addition. The cross-effect

\[
\mu^*\kappa-\operatorname{pr}_1^*\kappa
-\operatorname{pr}_2^*\kappa+\pi^*0^*\kappa
\tag{F14}
\]

restricts to zero on the fibrewise wedge. Its relative class is unique: the restriction from degree-three cohomology of the fibrewise product to that of the wedge is surjective, as follows from the two projections and subtraction of the common zero-section restriction.

The fibrewise smash \(K(V,2)\wedge K(V,2)\) is three-connected and has fourth homology \(V\otimes V\). The relative cohomology group in degree four is therefore

\[
\operatorname{Hom}_{\mathrm{local}}(V\otimes V,\Gamma(V)).
\]

This also follows directly from the relative Serre spectral sequence: its first possible fibre cohomology degree is four, so only base degree zero contributes. Thus (F14), pulled back along two sections, is an induced bilinear cup pairing in their degree-two classes. This argument retains the monodromy action throughout.

For \(x\in\Lambda_j\), write

\[
F(x)=o(a_j+x).
\]

Its second cross-effect

\[
b(x,y)=F(x+y)-F(x)-F(y)+F(F0)
\tag{F15}
\]

is bilinear. The function factors through primary cohomology classes; writing it on the cochain lattice is harmless and preserves torsion choices. Every value in (F15) lies in \(T\), by the preceding torsion argument.

Induction using bilinearity gives, for integer \(t\ge0\),

\[
F(x+ty)-F(x)
=t\bigl(F(y)-F(F0)\bigr)
 +\binom t2 b(y,y)+t b(x,y).
\tag{F16}
\]

For \(t=240\), each coefficient on the right is a multiple of \(120\), because \(\binom{240}{2}=120\cdot239\). Equations (F13) and (F16) imply

\[
F(x+240y)=F(x)
\qquad(x,y\in\Lambda_j).
\tag{F17}
\]

This proves a universal period. The fact that the coefficient group \(\pi_3(J)\) is free abelian does not remove the obstruction: its cohomology group can have torsion. Equation (F13), rather than freeness alone, supplies the finite bound needed here.

### 9.6. The explicit finite congruence criterion

For a nonempty family, abbreviate its basis by \(\ell_1,\ldots,\ell_s\). Compute the following elements of \(T\):

\[
\begin{aligned}
c&=o(a_j),\\
u_i&=o(a_j+\ell_i)-c,\\
d_i&=o(a_j+2\ell_i)-2o(a_j+\ell_i)+c,\\
b_{ih}&=o(a_j+\ell_i+\ell_h)-o(a_j+\ell_i)-o(a_j+\ell_h)+c
\quad(i<h).
\end{aligned}
\]

Then the exact obstruction function is

\[
Q_j(t_1,\ldots,t_s)
=c+\sum_i t_i u_i
 +\sum_i\binom{t_i}{2}d_i
 +\sum_{i<h}t_i t_h b_{ih}.
\tag{F18}
\]

Smith normal form writes \(T\) as a direct sum of cyclic groups whose orders divide \(120\). Consequently, (F18) is a finite system of explicitly computed quadratic congruences.

The promised criterion is

\[
\boxed{
g(5,H)\le3
\iff
\text{for some nonempty }\mathcal A_j,
\ Q_j(t)=0\text{ for some }t\in\{0,\ldots,239\}^{s_j}.
}
\tag{F19}
\]

At most \(3\cdot240^{6(m-1)^3}\) tuples are tested using cellular Salvetti coordinates. This bound is intentionally coarse. Before that search, each polynomial requires only \(1+2s+\binom{s}{2}\) individual obstruction evaluations.

To prove necessity, an actual map has a square-zero invariant rational degree-two image, so the classification places its primary lift in some \(\mathcal A_j\). Reduce its lattice coordinates modulo \(240\) using (F17). To prove sufficiency, a solution of (F19) has an integral primary lift and zero secondary class. Adjusting the three-cell fillings by a cochain whose coboundary is the secondary cocycle then permits extension over every four-cell. The source has dimension four, so the resulting map proves (F1).

### 9.7. Effective evaluation of each specified obstruction and construction

No unstable map-existence oracle is required to evaluate (F18). Here is a direct application of a published constructive algorithm.

Take the finite free \(G\)-complex \(E_0=G^{*5}\), which is three-connected. A simplicial subdivision of the four-dimensional free source admits a computable equivariant map \(g:K\to E_0\): color each vertex of its barycentric subdivision by the dimension of the simplex it denotes, choose one label for each free vertex orbit, and extend the labels equivariantly. The five dimensions provide the five join factors.

Now use the projection

\[
\psi:J\times E_0\longrightarrow E_0.
\]

Its domain and codomain are finite, free \(G\)-simplicial spaces and are simply connected. Its fibre is exactly \(J\). Apply [5, Theorem 3.3] to compute its equivariant Moore–Postnikov tower through stage four, and pull the tower back along \(g\). The theorem computes each stage and each invariant without a stable dimension assumption. In its explicit simplicial model, a primary lift is a degree-two cochain solving the prescribed degree-three coboundary equation. Cellular Salvetti coordinates and subdivision coordinates are related by computable cellular chain maps; this only changes the coordinates of (F11).

For each primary lift used in (F18), evaluate the next invariant on it. This is a computable degree-four cocycle with coefficients in \(\Gamma(V)\). Finite local-coefficient cochain matrices and Smith normal form determine its cohomology class. Equivalently, [5, Proposition 3.7] decides whether this one specified primary lift extends to the third stage and computes a lift when it does. This proposition concerns a specified lift, not the unbounded collection of all primary choices.

After a zero value in (F19), the third-stage lift extends to the fourth stage automatically because the obstruction would be in degree five. Proposition 3.7 constructs that extension. The fourth stage has the required correspondence with maps on a four-dimensional free source [5, Theorem 3.5]. To obtain an actual finite simplicial witness, one may now enumerate equivariant simplicial maps on subdivisions of \(K\) into \(J\) until one is found. This final witness search terminates because (F19) has already proved existence; it is not being used to decide a negative instance. Alternatively, the cellular construction adjusts the three-cell fillings and fills the resulting nullhomotopic attaching three-spheres.

An elementary interpretation of the individual obstruction calculations is also available. The attaching map of each four-cell gives a map \(S^3\to J\). In its finite mapping cone, the integral products of the degree-two generators give its Hopf and Whitehead coordinates in \(\Gamma(V)\): diagonal products give Hopf coordinates, and products of distinct generators give Whitehead coordinates. These are finite cochain calculations. The action on these coordinates is functorial in the integral matrices on \(V\), so the final obstruction quotient is computed by integer linear algebra.

Finally, from a witness \(f:K\to X^{*3}\), let \(U_i\subset K/G\) be the locus where join weight \(i\) is positive. The label in that join factor gives a local section. The three sets cover \(K/G\); transporting through the explicit homotopy model and covering homotopy lifting gives the required open cover of \(B_5\).

### 9.8. Scope of the result

The classification verifier is complete code and has been executed successfully. It proves precisely the classification of invariant subspaces above. It does not contain an implementation of the cited Moore–Postnikov algorithms or a computed solution of the congruences for \(\operatorname{AGL}(1,5)\).

For \(n\le4\), the three-fold join and all larger joins lie in the known decision range \(n-1\le2k-3\). For \(n=5\), only \(k=3\) remained outside that range after handling one and two modes. Criterion (F19) fills that case. One and two modes are decided by the previously proved subgroup classification; four and five modes for \(n=5\) are decided in the stable range. Trying these finitely many values in increasing order and constructing a witness after the first positive answer is therefore a terminating exact algorithm for every \(n\le5\).

This argument does not establish an all-input algorithm for arbitrary \(n\). The special ingredients used here are the complete three-family classification in degree two and the four-dimensional source, which leaves only one secondary obstruction after the primary stage.

## 10. The exact unresolved obligation

The task still requires a terminating decision, or a structural exact formula, for arbitrary \(H\) at the thresholds

\[
3\le k<t(n),
\]

when no independent lower bound has excluded those values. Section 9 settles every input with five points, and the six-point computation addresses one further instance. A concrete instance still left here is

\[
\text{Does }F_{10}\longrightarrow[10]^{*5}
\text{ admit an }S_{10}\text{-equivariant map?}
\]

Here \(M(10)=5\) and \(t(10)=6\), so its answer would decide \(g(10,S_9)=5\) or \(6\), but would not by itself settle every input. This document has neither constructed that map nor excluded it. It has not established undecidability of the all-input problem, either.

The distinction matters: a finite-dimensional reduction, a vanishing primary obstruction, and a correct method for extracting a cover after a positive decision are all available. The missing result is the exact decision for the remaining unstable partial-naming cases.

## References

[1] C. De Concini, C. Procesi, M. Salvetti, *On the equation of degree 6*, Commentarii Mathematici Helvetici **79** (2004), 605–617. [Authoritative PDF](https://ems.press/content/serial-article-files/43019). Propositions 1.2–1.3 and Theorem 7.4.

[2] P. V. M. Blagojević, G. M. Ziegler, *Convex equipartitions via equivariant obstruction theory*, Israel Journal of Mathematics **200** (2014), 49–77. [arXiv:1202.5504](https://arxiv.org/abs/1202.5504). Theorem 3.13.

[3] M. Culler, K. Vogtmann, *A group theoretic criterion for property FA*, Proceedings of the American Mathematical Society **124** (1996), 677–683. [Author PDF](https://marc-culler.info/static/home/papers/PropertyFA.pdf). Property \(AR\) for braid groups on at least five strands.

[4] J. González-Meneses, *The nth root of a braid is unique up to conjugacy*, Algebraic & Geometric Topology **3** (2003), 1103–1118. [Journal PDF](https://msp.org/agt/2003/3-2/agt-v3-n2-p18-p.pdf). Section 4.1.

[5] M. Čadek, M. Krčál, L. Vokřínek, *Algorithmic solvability of the lifting-extension problem*, Discrete & Computational Geometry **57** (2017), 915–965. [arXiv:1307.6444](https://arxiv.org/abs/1307.6444). Theorem 1.1 and the discussion of subdivision enumeration; Theorems 3.3 and 3.5 and Proposition 3.7 supply the individual Moore–Postnikov stages and lifts used in §9.

[6] V. A. Vasil'ev, *Braid group cohomologies and algorithm complexity*, Functional Analysis and Its Applications **22** (1988), 182–190. [PDF](https://math.uchicago.edu/~shmuel/AAT-readings/Data%20Analysis%20/Vassilliev.cohomology%20of%20braid%20group.pdf). Section 2 concerns full ordering; Theorem 3.2 concerns choosing one root.

[7] R. N. Karasev, *The genus and the category of configuration spaces*. [arXiv:0905.0555](https://arxiv.org/abs/0905.0555). Lemma 6 and Theorem 9.

[8] J. P. C. Greenlees, J. P. May, *Equivariant stable homotopy theory*. [Author PDF](https://math.uchicago.edu/~may/PAPERS/Newthird.pdf). Equivariant lifting and Freudenthal in §1, transfer in §§4–5, augmentation-ideal nilpotence for finite free sources in §6.

[9] G. Arone, *A note on the homology of \(\Sigma_n\), the Schwartz genus, and solving polynomial equations*. [arXiv:math/0505388](https://arxiv.org/abs/math/0505388). Theorems 1.1–1.5.

[10] A. Espinosa Baro, M. Farber, S. Mescher, J. Oprea, *Sequential topological complexity of aspherical spaces and sectional categories of subgroup inclusions*, Mathematische Annalen **391** (2025), 4555–4605. [Journal article](https://link.springer.com/article/10.1007/s00208-024-03033-1). Section 3 on relative Berstein–Schwarz classes and sectional category; the proof of Theorem 7.13 invokes Schwarz's join multiplication law.

[11] L. Vokřínek, *Decidability of the extension problem for maps into odd-dimensional spheres*, Discrete & Computational Geometry **57** (2017), 1–11. [arXiv:1401.3758](https://arxiv.org/abs/1401.3758). Theorem 1 and the equivariant extension in §5.

[12] F. Manin, *Rational homotopy type and computability*, Foundations of Computational Mathematics **23** (2023), 1817–1849. [arXiv:2007.10632, revised version](https://arxiv.org/abs/2007.10632). Theorem A. The revised paper is important: its abstract explicitly distinguishes proved decidability results from the conjectural converse.

[13] V. I. Arnol'd, *The cohomology ring of the colored braid group*, Mathematical Notes **5** (1969), 138–140; Russian original, Matematicheskie Zametki **5** (1969), 227–231. The theorem and Corollary 3 on original p. 228 give the ring presentation and additive basis. [Publication record and original PDF](https://www.mathnet.ru/eng/mzm6827). [DOI](https://doi.org/10.1007/BF01098313).

[14] M. Salvetti, *The homotopy type of Artin groups*, Mathematical Research Letters **1** (1994), 565–577. Theorem 1.4 and §1.2, proof of Theorem 1.8. [DOI](https://doi.org/10.4310/MRL.1994.v1.n5.a5). The local-coefficient formula is also stated explicitly in [15].

[15] F. Callegaro, *Salvetti complex, spectral sequences and cohomology of Artin groups*, Annales de la Faculté des Sciences de Toulouse **23** (2014), 267–296. Formulas (2.1)–(2.2) and Theorem 2.10. [Journal PDF](https://www.numdam.org/item/AFST_2014_6_23_2_267_0.pdf).

[16] W. Fulton and J. Harris, *Representation Theory: A First Course*, Graduate Texts in Mathematics **129**, Springer. Theorem 4.3, p. 46, gives the Young-symmetrizer construction of irreducible representations and the primitive-idempotent statement. [Publisher record](https://link.springer.com/book/10.1007/978-1-4612-0979-9).

[17] J. H. C. Whitehead, *A certain exact sequence*, Annals of Mathematics **52** (1950), 51–110. Chapter II develops \(\Gamma\) and its functoriality; the exact sequence identifies \(\pi_3\) of a simply connected two-dimensional complex with \(\Gamma(\pi_2)\). [Original paper](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/jhcw1.pdf). [DOI](https://doi.org/10.2307/1969511).

[18] P. J. Hilton, *On the homotopy groups of the union of spheres*, Journal of the London Mathematical Society **30** (1955), 154–172. The sphere and Whitehead-product decomposition gives the indicated basis of \(\pi_3(\bigvee S^2)\). [DOI](https://doi.org/10.1112/jlms/s1-30.2.154).

## Appendix A. Complete verifier for six points and recorded result

The following is the complete source of `verify_genus6.py`. It was executed independently with Python 3, NumPy 2.3.5, and SymPy 1.14.0. It takes no input files and makes no network requests. Install NumPy and SymPy if needed, then run `python3 verify_genus6.py` without Python's optimization flags, so that assertions remain enabled.

The recorded final certificate was:

```text
EXACT CERTIFICATE VERIFIED: lambda L=0; lambda(6q)=22; lambda q=11/3.
Therefore q+image_Q(L) has no integral point.
```

The finite-width integer calculations were also checked for their coefficient sizes: the cellular matrices have entries of absolute value at most 3, the Young matrices at most 180, the linear constraint matrix at most 207, and the final matrix L at most 108. Together with the contraction bounds checked in the program and the displayed matrix dimensions, these bounds exclude integer overflow. The final separating-functional identities use arbitrary-precision integers.

```python
#!/usr/bin/env python3
"""Exact algebra certificate for g(6,S_5) >= 4.

Run: python verify_genus6.py
Dependencies: numpy, sympy. No input files, network, or random choices.

Notation:
  G=S_6; I=ker(Z^6 -> Z), b_i=e_i-e_5 for 0<=i<5; V=I^tensor3.
  C^2 has cells (i,j), 0<=i<j<5, in lexicographic order, and each
  coefficient block has basis b_a tensor b_b tensor b_c, lexicographically.
  A=H^*(F_6;Q) is the Orlik--Solomon algebra; a_ij has degree one.

The program verifies:
  1. Every G-invariant subspace U<=A^2 with U*U=0 lies in a particular
     40-dimensional subspace S (defined and exhaustively certified below).
  2. An explicit matrix L spans all rational 2-cochains whose cohomology
     image V^* -> A^2 lies in S, together with all 2-coboundaries.
  3. An integral row lambda satisfies lambda L=0 and lambda(6q)=22,
     where dq=beta^3. Thus q+image_Q(L) has no integral point.

The final implication for genus uses the chain-level join identification
explained in the accompanying proof. All matrix and polynomial certificates
here are exact. Modular pivots only select candidate bases; every selected
basis used for a completeness claim is also checked over Q.
"""

from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from math import factorial, gcd

import numpy as np
import sympy as sp

N = 6
D = 125
PERMS = sorted(permutations(range(N)), key=lambda w: sum(
    w[i] > w[j] for i in range(N) for j in range(i+1, N)))


def pivots_mod(A, prime=7):
    A = A.copy() % prime
    row, pivots = 0, []
    for col in range(A.shape[1]):
        nz = np.flatnonzero(A[row:, col])
        if not len(nz):
            continue
        j = row + int(nz[0])
        A[[row, j]] = A[[j, row]]
        A[row] = A[row] * pow(int(A[row, col]), -1, prime) % prime
        ids = np.flatnonzero(A[row+1:, col]) + row + 1
        if len(ids):
            A[ids] = (A[ids] - A[ids, col, None] * A[row][None, :]) % prime
        pivots.append(col)
        row += 1
        if row == A.shape[0]:
            break
    return pivots


def primitive(v):
    v = np.asarray(v, dtype=np.int64)
    g = reduce(gcd, (abs(int(x)) for x in v.flat), 0)
    return v // g if g else v


def integral_columns(M):
    columns = []
    for j in range(M.cols):
        v = M[:, j]
        den = sp.ilcm(*[sp.denom(x) for x in v])
        columns.append(primitive(np.array(v*den, dtype=np.int64).ravel()))
    return np.column_stack(columns) if columns else np.zeros((M.rows, 0), dtype=np.int64)


def transposition(i):
    w = list(range(N))
    w[i], w[i+1] = w[i+1], w[i]
    return tuple(w)


def parity(w):
    return (-1) ** sum(w[i] > w[j] for i in range(N) for j in range(i+1, N))


def partitions(m, upper=None):
    if m == 0:
        yield ()
        return
    if upper is None:
        upper = m
    for x in range(min(m, upper), 0, -1):
        for tail in partitions(m-x, x):
            yield (x,) + tail


def partition_group(blocks):
    for choices in product(*(permutations(block) for block in blocks)):
        w = list(range(N))
        for block, images in zip(blocks, choices):
            for old, new in zip(block, images):
                w[old] = new
        yield tuple(w)


# Salvetti cochains with the indicated integral local coefficients.
@lru_cache(None)
def cells(k):
    return tuple(combinations(range(N-1), k))


@lru_cache(None)
def parabolic(J):
    blocks, start = [], 0
    for i in range(N-1):
        if i not in J:
            blocks.append(tuple(range(start, i+1)))
            start = i+1
    blocks.append(tuple(range(start, N)))
    return tuple(partition_group(blocks))


@lru_cache(None)
def boundary_terms(J):
    terms = []
    for pos, s in enumerate(J):
        K = tuple(t for t in J if t != s)
        for w in parabolic(J):
            if all(w[t] < w[t+1] for t in K):
                terms.append((K, w, (-1)**pos * parity(w)))
    return tuple(terms)


@lru_cache(None)
def tensor_action(w, power):
    if power == 0:
        return np.ones((1, 1), dtype=np.int64)
    A = np.zeros((N-1, N-1), dtype=np.int64)
    for i in range(N-1):
        if w[i] < N-1:
            A[w[i], i] += 1
        if w[N-1] < N-1:
            A[w[N-1], i] -= 1
    return np.kron(tensor_action(w, power-1), A)


def coboundary(k, power):
    low, high = cells(k), cells(k+1)
    ix = {J: i for i, J in enumerate(low)}
    d = (N-1)**power
    M = np.zeros((len(high)*d, len(low)*d), dtype=np.int64)
    for hi, J in enumerate(high):
        for K, w, sign in boundary_terms(J):
            lo = ix[K]
            M[hi*d:(hi+1)*d, lo*d:(lo+1)*d] += sign*tensor_action(w, power)
    return M


beta = {(): np.ones(1, dtype=np.int64)}
betas = {0: beta}
for power in (1, 2, 3):
    out = {J: np.zeros((N-1)**power, dtype=np.int64) for J in cells(power)}
    d = (N-1)**(power-1)
    for J in out:
        for K, w, sign in boundary_terms(J):
            i = w[N-1]
            if i < N-1:
                out[J][i*d:(i+1)*d] += sign*(tensor_action(w, power-1) @ beta[K])
    beta = out
    betas[power] = beta
M1, M2 = coboundary(1, 3), coboundary(2, 3)
sixq = np.concatenate([-np.kron(np.ones(5, dtype=np.int64), betas[2][J]) for J in cells(2)])
beta3 = np.concatenate([betas[3][J] for J in cells(3)])
assert not np.any(M2 @ M1)
assert np.array_equal(M2 @ sixq, 6*beta3)
print('Salvetti identities and d(6q)=6 beta^3 verified.', flush=True)


# Orlik--Solomon algebra. The chosen NBC basis has distinct larger endpoints.
EDGES = tuple((i, j) for j in range(1, N) for i in range(j))
EDGEIX = {e: i for i, e in enumerate(EDGES)}


def normal_form(word):
    if len(set(word)) < len(word):
        return 0, ()
    sign = (-1)**sum(word[i] > word[j] for i in range(len(word)) for j in range(i+1, len(word)))
    return sign, tuple(sorted(word))


@lru_cache(None)
def reduce_sorted(word):
    for t in range(len(word)-1):
        a, k = EDGES[word[t]]
        b, l = EDGES[word[t+1]]
        if k == l:
            assert a < b
            ans = {}
            # a_ak a_bk = a_ab a_bk - a_ab a_ak.
            for factor, last in ((1, (b, k)), (-1, (a, k))):
                new = word[:t] + (EDGEIX[(a, b)], EDGEIX[last]) + word[t+2:]
                sign, sorted_word = normal_form(new)
                if sign:
                    for key, value in reduce_sorted(sorted_word).items():
                        ans[key] = ans.get(key, 0) + factor*sign*value
            return {key: value for key, value in ans.items() if value}
    return {word: 1}


def reduce_word(word):
    sign, sorted_word = normal_form(tuple(word))
    return {key: sign*value for key, value in reduce_sorted(sorted_word).items()} if sign else {}


def os_basis(k):
    return tuple(w for w in combinations(range(15), k) if len({EDGES[e][1] for e in w}) == k)


B2, B4 = os_basis(2), os_basis(4)
IX2, IX4 = {w: i for i, w in enumerate(B2)}, {w: i for i, w in enumerate(B4)}
assert (len(B2), len(B4)) == (85, 274)
CUP = np.zeros((274, 85, 85), dtype=np.int64)
for i, x in enumerate(B2):
    for j, y in enumerate(B2):
        for w, c in reduce_word(x+y).items():
            CUP[IX4[w], i, j] += c
assert np.array_equal(CUP, CUP.swapaxes(1, 2))


@lru_cache(None)
def os_action(w):
    A = np.zeros((85, 85), dtype=np.int64)
    for col, word in enumerate(B2):
        new = tuple(EDGEIX[tuple(sorted((w[EDGES[e][0]], w[EDGES[e][1]])))] for e in word)
        for ww, c in reduce_word(new).items():
            A[IX2[ww], col] += c
    return A


# P15 = 15*P, where P is induced by a_e -> a_e-theta/15.
P15 = 15*np.eye(85, dtype=np.int64)
for j, (a, b) in enumerate(B2):
    for e in range(15):
        for sign, f in ((1, b), (-1, a)):
            for word, c in reduce_word((e, f)).items():
                P15[IX2[word], j] -= sign*c
assert np.array_equal(P15 @ P15, 15*P15)
assert int(np.trace(P15)) == 15*71


def hook_product(shape):
    value = 1
    for i, size in enumerate(shape):
        for j in range(size):
            value *= size-j + sum(shape[ii] > j for ii in range(i+1, len(shape)))
    return value


def young_matrix(shape):
    rows, used = [], 0
    for size in shape:
        rows.append(tuple(range(used, used+size)))
        used += size
    cols = [tuple(row[j] for row in rows if len(row) > j) for j in range(shape[0])]
    R = sum((os_action(w) for w in partition_group(rows)), np.zeros((85, 85), dtype=np.int64))
    A = sum((parity(w)*os_action(w) for w in partition_group(cols)), np.zeros((85, 85), dtype=np.int64))
    return R @ A @ P15


def contraction(v):
    # This bound also ensures the following int64 products cannot overflow.
    assert int(abs(v).max()) < 10000
    assert int(abs(CUP).max()) <= 4
    return np.einsum('kij,i->kj', CUP, v, optimize=True)


# Exhaustive rational classification via primitive Young symmetrizers.
# Their images identify the multiplicity spaces, so every irreducible
# invariant subspace gives a projective line in the corresponding image.
expected = {(5, 1): 1, (4, 2): 1, (4, 1, 1): 2, (3, 3): 1, (3, 2, 1): 2}
kept, total = {}, 0
t = sp.Symbol('t')
for shape in partitions(6):
    Y = young_matrix(shape)
    scale = 15*hook_product(shape)
    assert np.array_equal(Y @ Y, scale*Y)
    assert int(np.trace(Y)) % scale == 0
    multiplicity = int(np.trace(Y)) // scale
    assert multiplicity == expected.get(shape, 0)
    piv = pivots_mod(Y)
    assert len(piv) == multiplicity
    total += factorial(6)//hook_product(shape)*multiplicity
    if not multiplicity:
        continue
    vectors = [Y[:, j].copy() for j in piv]
    common = reduce(gcd, (abs(int(x)) for x in np.concatenate(vectors)), 0)
    vectors = [v//common for v in vectors]
    if multiplicity == 1:
        assert np.any(contraction(vectors[0]) @ vectors[0])
        print('Excluded square-zero irreducible', shape, '(nonzero self-square).', flush=True)
        continue
    v1, v2 = vectors
    C1, C2 = contraction(v1), contraction(v2)
    coefficients = [C1 @ v1, C1 @ v2 + C2 @ v1, C2 @ v2]
    polynomial = None
    for aa, bb, cc in zip(*coefficients):
        if not (aa or bb or cc):
            continue
        f = sp.Poly(int(aa)+int(bb)*t+int(cc)*t*t, t)
        polynomial = f if polynomial is None else sp.gcd(polynomial, f)
    roots = sp.solve(polynomial.as_expr(), t)
    assert all(root.is_Rational for root in roots)
    candidates = []
    for root in roots:
        num, den = map(int, sp.fraction(root))
        candidates.append((str(root), den*v1+num*v2))
    if not np.any(coefficients[2]):
        candidates.append(('infinity', v2))
    accepted = []
    for root, v in candidates:
        Cv = contraction(v)
        if all(not np.any(Cv @ (os_action(g) @ v)) for g in PERMS):
            accepted.append(root)
            kept[shape] = v
    assert accepted == {(4, 1, 1): ['-1/2'], (3, 2, 1): ['-1']}[shape]
    print('Square-zero multiplicity lines', shape, 'gcd', polynomial.as_expr(), 'accepted', accepted, flush=True)
assert total == 71

W = np.zeros((85, 15), dtype=np.int64)
for e in range(15):
    for f in range(15):
        for word, c in reduce_word((f, e)).items():
            W[IX2[word], e] += c
source = np.column_stack([W] + [os_action(g) @ kept[shape] for shape in ((4, 1, 1), (3, 2, 1)) for g in PERMS])
S = source[:, pivots_mod(source)]
assert S.shape[1] == 40
left_kernel = sp.Matrix(S.T.tolist()).nullspace()
Q = integral_columns(sp.Matrix.hstack(*left_kernel)).T
assert Q.shape == (45, 85)
assert not np.any(Q @ source)
print('Every invariant square-zero subspace lies in the certified 40-dimensional S.', flush=True)


# Generate all coefficient homomorphisms F:Lambda^2 E -> V.
WEDGE = tuple(combinations(range(15), 2))
WEDGEIX = {pair: i for i, pair in enumerate(WEDGE)}


def edge_action(w, e):
    i, j = EDGES[e]
    return EDGEIX[tuple(sorted((w[i], w[j])))]


def wedge_action(w, pair):
    i, j = [edge_action(w, e) for e in pair]
    return ((i, j), 1) if i < j else ((j, i), -1)


allF = []
for ref, required_rank in (((EDGEIX[(0, 1)], EDGEIX[(0, 2)]), 16), ((EDGEIX[(0, 1)], EDGEIX[(2, 3)]), 13)):
    stabilizer, representatives = [], {}
    for g in PERMS:
        dest, sign = wedge_action(g, ref)
        representatives.setdefault(dest, (g, sign))
        if dest == ref:
            stabilizer.append((g, sign))
    projector = sum((sign*tensor_action(g, 3) for g, sign in stabilizer), np.zeros((D, D), dtype=np.int64))
    assert np.array_equal(projector @ projector, len(stabilizer)*projector)
    exact_rank = int(np.trace(projector)) // len(stabilizer)
    piv = pivots_mod(projector)
    assert len(piv) == exact_rank == required_rank
    for j in piv:
        v = primitive(projector[:, j])
        F = np.zeros((D, 105), dtype=np.int64)
        for dest, (g, sign) in representatives.items():
            F[:, WEDGEIX[dest]] = sign*(tensor_action(g, 3) @ v)
        for i in range(5):
            g = transposition(i)
            for col, pair in enumerate(WEDGE):
                dest, sign = wedge_action(g, pair)
                assert np.array_equal(tensor_action(g, 3) @ F[:, col], sign*F[:, WEDGEIX[dest]])
        allF.append(F)
assert len(allF) == 29


# Negative exterior cup square of c(sigma_i)=e_{i,i+1} in our Salvetti
# orientations (degree-k cells differ from the standard choice by (-1)^k).
def add_wedge(v, e, f, weight):
    if e < f:
        v[WEDGEIX[(e, f)]] += weight
    elif f < e:
        v[WEDGEIX[(f, e)]] -= weight


universal_cups = []
for i, j in cells(2):
    v = np.zeros(105, dtype=np.int64)
    ei, ej = EDGEIX[(i, i+1)], EDGEIX[(j, j+1)]
    if j > i+1:
        add_wedge(v, ei, ej, -2)
    else:
        em = EDGEIX[(i, j+1)]
        add_wedge(v, ei, em, -2)
        add_wedge(v, ei, ej, -2)
        add_wedge(v, em, ej, -2)
    universal_cups.append(v)
universal_cups = np.stack(universal_cups)
cochains = np.stack([(universal_cups @ F.T).ravel() for F in allF], axis=1)
assert not np.any(M2 @ cochains)

# R is OS multiplication Lambda^2 E -> A^2. The restriction of F(c wedge c)
# to the pure braid group is -8 R F^T, which determines its rational class.
R = np.zeros((85, 105), dtype=np.int64)
for col, word in enumerate(WEDGE):
    for w, c in reduce_word(word).items():
        R[IX2[w], col] = c
images = np.stack([R @ F.T for F in allF])
constraints = np.einsum('ab,mbc->acm', Q, images, optimize=True).reshape(-1, 29)
independent_rows = pivots_mod(constraints.T)
small = sp.Matrix(constraints[independent_rows].tolist())
kernel = small.nullspace()
Z = integral_columns(sp.Matrix.hstack(*kernel))
assert len(independent_rows) == 13 and Z.shape == (29, 16)
assert not np.any(constraints @ Z)
# The selected rows are independent over Q (they are independent mod7).
# The 16 independent nullspace columns satisfy every row, so they are the
# complete rational kernel of all constraints, not just the selected rows.
allowed_cups = cochains @ Z
L = np.column_stack([M1, allowed_cups])
assert len(pivots_mod(L)) == 505
print('All rational cohomology classes allowed by S are generated; rank witness 505.', flush=True)


# Exact integral separating functional. Its support uses the C^2 ordering
# specified in the module docstring. It can be verified without saturation,
# Smith normal form, numerical tolerances, or a rational-rank assumption.
SPARSE_LAMBDA = {
    3: -180, 8: -360, 12: 40, 13: 160, 16: 500, 17: -20, 18: -20,
    25: -40, 27: 220, 28: -520, 35: -220, 37: 40, 38: 520, 40: 520,
    42: -520, 50: -40, 53: -160, 58: 360, 63: 180, 65: 20,
    66: -500, 68: 20, 77: -40, 78: 200, 80: 40, 82: -40,
    85: 40, 88: -200, 127: 240, 128: 240, 132: 805, 133: 640,
    136: -1045, 141: -880, 152: 475, 153: 640, 157: 240, 158: 240,
    160: -715, 165: -880, 176: 165, 180: -165, 258: 110, 266: -110,
    278: -110, 290: 110, 326: 110, 330: -110, 384: 55, 396: -55,
    404: -55, 420: 55, 476: 55, 480: -55, 507: -132, 511: 132,
    527: 132, 535: -132, 551: -132, 555: 132, 633: -176, 641: 176,
    653: 176, 665: -176, 701: -176, 705: 176, 759: -88, 771: 88,
    779: 88, 795: -88, 851: -88, 855: 88, 888: -66, 892: 66,
    928: 66, 940: -66, 952: -66, 960: 66, 1014: -66, 1022: 66,
    1054: 66, 1070: -66, 1102: -66, 1110: 66, 1144: -22,
    1148: 22, 1204: 22, 1220: -22, 1228: -22, 1240: 22,
}
lam = np.array([SPARSE_LAMBDA.get(i, 0) for i in range(1250)], dtype=object)
assert not np.any(lam @ L.astype(object))
value = int(lam @ sixq.astype(object))
assert value == 22
print('EXACT CERTIFICATE VERIFIED: lambda L=0; lambda(6q)=22; lambda q=11/3.', flush=True)
print('Therefore q+image_Q(L) has no integral point.', flush=True)
```


## Appendix B. Complete classification verifier for five points

The following is the complete source of `verify_genus5_squarezero.py`. It was independently executed with Python 3, NumPy 2.3.5, and SymPy 1.14.0. Run `python3 verify_genus5_squarezero.py` without optimization flags. It verifies the three-family classification used in §9; the finite congruence criterion is proved there using the cited constructive obstruction algorithms.

The final output was:

```text
CLASSIFICATION VERIFIED: every S5-invariant square-zero subspace lies in S0, S1, or S2.
```

```python
#!/usr/bin/env python3
"""Certify all S5-invariant square-zero subspaces of H^2(F_5; Q).

Run with: python verify_genus5_squarezero.py
Dependencies: NumPy and SymPy. No input files, randomness, or network.

The output proves the finite algebra statement used in Section 9 of Q23-results-and-remaining-gap.md:
every invariant square-zero subspace lies in one of three explicit invariant
square-zero spaces of dimensions 26, 9, and 11. This program verifies that
classification; it does not evaluate the subsequent Postnikov obstructions
for a subgroup H.

All arithmetic is exact. Modular elimination only selects columns, and the
number selected is checked against the exact trace rank of a scaled Young
idempotent. Polynomial gcds and nullspaces are computed over Q. Products
using int64 have an explicit conservative bound check.
"""

from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from math import factorial, gcd

import numpy as np
import sympy as sp

N = 5
EDGES = tuple((i, j) for j in range(1, N) for i in range(j))
EDGEIX = {edge: i for i, edge in enumerate(EDGES)}
PERMS = tuple(permutations(range(N)))


def multiply(A, B):
    bound = int(abs(A).max(initial=0))*int(abs(B).max(initial=0))*A.shape[-1]
    assert bound < 2**62
    return A @ B


def pivots_mod(A, prime=7):
    A = A.copy() % prime
    row, pivots = 0, []
    for col in range(A.shape[1]):
        nonzero = np.flatnonzero(A[row:, col])
        if not len(nonzero):
            continue
        j = row + int(nonzero[0])
        A[[row, j]] = A[[j, row]]
        A[row] = A[row]*pow(int(A[row, col]), -1, prime) % prime
        ids = np.flatnonzero(A[row+1:, col]) + row + 1
        A[ids] = (A[ids]-A[ids, col, None]*A[row][None, :]) % prime
        pivots.append(col)
        row += 1
        if row == A.shape[0]:
            break
    return pivots


def integer_columns(columns, row_count):
    out = []
    for column in columns:
        denominator = sp.ilcm(*[sp.denom(x) for x in column])
        v = np.array(column*denominator, dtype=np.int64).ravel()
        common = reduce(gcd, (abs(int(x)) for x in v), 0)
        out.append(v//common)
    return np.column_stack(out) if out else np.zeros((row_count, 0), dtype=np.int64)


def normal_form(word):
    if len(set(word)) < len(word):
        return 0, ()
    sign = (-1)**sum(word[i] > word[j] for i in range(len(word)) for j in range(i+1, len(word)))
    return sign, tuple(sorted(word))


@lru_cache(None)
def reduce_sorted(word):
    for t in range(len(word)-1):
        a, k = EDGES[word[t]]
        b, l = EDGES[word[t+1]]
        if k == l:
            assert a < b
            result = {}
            # a_ak*a_bk = a_ab*a_bk - a_ab*a_ak, for a<b<k.
            for factor, last in ((1, (b, k)), (-1, (a, k))):
                new = word[:t]+(EDGEIX[(a, b)], EDGEIX[last])+word[t+2:]
                sign, sorted_word = normal_form(new)
                if sign:
                    for key, value in reduce_sorted(sorted_word).items():
                        result[key] = result.get(key, 0)+factor*sign*value
            return {key: value for key, value in result.items() if value}
    return {word: 1}


def reduce_word(word):
    sign, sorted_word = normal_form(tuple(word))
    return {key: sign*value for key, value in reduce_sorted(sorted_word).items()} if sign else {}


def os_basis(degree):
    return tuple(word for word in combinations(range(10), degree)
                 if len({EDGES[e][1] for e in word}) == degree)


B2, B4 = os_basis(2), os_basis(4)
IX2 = {word: i for i, word in enumerate(B2)}
IX4 = {word: i for i, word in enumerate(B4)}
assert (len(B2), len(B4)) == (35, 24)
CUP = np.zeros((24, 35, 35), dtype=np.int64)
for i, u in enumerate(B2):
    for j, v in enumerate(B2):
        for word, coefficient in reduce_word(u+v).items():
            CUP[IX4[word], i, j] += coefficient
assert np.array_equal(CUP, CUP.swapaxes(1, 2))


@lru_cache(None)
def action(g):
    A = np.zeros((35, 35), dtype=np.int64)
    for j, word in enumerate(B2):
        new = tuple(EDGEIX[tuple(sorted((g[EDGES[e][0]], g[EDGES[e][1]])))] for e in word)
        for key, coefficient in reduce_word(new).items():
            A[IX2[key], j] += coefficient
    return A


def partition_group(blocks):
    for images in product(*(permutations(block) for block in blocks)):
        g = list(range(N))
        for block, image in zip(blocks, images):
            for a, b in zip(block, image):
                g[a] = b
        yield tuple(g)


def parity(g):
    return (-1)**sum(g[i] > g[j] for i in range(N) for j in range(i+1, N))


def partitions(n, upper=None):
    if n == 0:
        yield ()
        return
    if upper is None:
        upper = n
    for x in range(min(n, upper), 0, -1):
        for tail in partitions(n-x, x):
            yield (x,)+tail


def hook_product(shape):
    result = 1
    for i, size in enumerate(shape):
        for j in range(size):
            result *= size-j+sum(shape[ii] > j for ii in range(i+1, len(shape)))
    return result


def young_matrix(shape):
    rows, used = [], 0
    for size in shape:
        rows.append(tuple(range(used, used+size)))
        used += size
    cols = [tuple(row[j] for row in rows if len(row) > j) for j in range(shape[0])]
    R = sum((action(g) for g in partition_group(rows)), np.zeros((35, 35), dtype=np.int64))
    A = sum((parity(g)*action(g) for g in partition_group(cols)), np.zeros((35, 35), dtype=np.int64))
    return multiply(R, A)


def contract(v):
    assert int(abs(CUP).max())*int(abs(v).max())*35 < 2**62
    return np.einsum('kij,i->kj', CUP, v, optimize=True)


# Partial(a*b)=b-a; W consists of theta*a with theta=sum_e a_e.
PARTIAL = np.zeros((10, 35), dtype=np.int64)
W = np.zeros((35, 10), dtype=np.int64)
for j, (a, b) in enumerate(B2):
    PARTIAL[b, j] += 1
    PARTIAL[a, j] -= 1
for e in range(10):
    for f in range(10):
        for word, coefficient in reduce_word((f, e)).items():
            W[IX2[word], e] += coefficient
P10 = 10*np.eye(35, dtype=np.int64)-multiply(W, PARTIAL)
assert np.array_equal(multiply(P10, P10), 10*P10)
assert int(np.trace(P10)) == 260


def tag_line(v):
    if not np.any(multiply(PARTIAL, v)):
        return 'primitive'
    if not np.any(multiply(P10, v)):
        return 'central'
    return 'mixed'


expected_multiplicities = {(4, 1): 2, (3, 2): 2, (3, 1, 1): 2, (2, 2, 1): 1}
vectors, lines = {}, {}
t = sp.Symbol('t')
total = 0
for shape in partitions(N):
    Y = young_matrix(shape)
    h = hook_product(shape)
    assert np.array_equal(multiply(Y, Y), h*Y)
    assert int(np.trace(Y)) % h == 0
    multiplicity = int(np.trace(Y))//h
    assert multiplicity == expected_multiplicities.get(shape, 0)
    pivots = pivots_mod(Y)
    assert len(pivots) == multiplicity
    total += factorial(N)//h*multiplicity
    if not multiplicity:
        continue
    basis = [Y[:, j].copy() for j in pivots]
    common = reduce(gcd, (abs(int(x)) for x in np.concatenate(basis)), 0)
    basis = [v//common for v in basis]
    vectors[shape] = basis
    print('Specht type', shape, 'dimension', factorial(N)//h, 'multiplicity', multiplicity, flush=True)
    if shape in ((3, 1, 1), (2, 2, 1)):
        assert all(not np.any(multiply(contract(v), multiply(action(g), w)))
                   for v in basis for w in basis for g in PERMS)
        assert all(not np.any(multiply(PARTIAL, v)) for v in basis)
        print('  Entire isotypic subspace is square-zero and primitive.', flush=True)
        continue

    v1, v2 = basis
    C1, C2 = contract(v1), contract(v2)
    common_polynomial = None
    infinity_allowed = True
    for g in PERMS:
        gv1, gv2 = multiply(action(g), v1), multiply(action(g), v2)
        coefficients = (multiply(C1, gv1), multiply(C1, gv2)+multiply(C2, gv1), multiply(C2, gv2))
        for aa, bb, cc in zip(*coefficients):
            if cc:
                infinity_allowed = False
            if not (aa or bb or cc):
                continue
            f = sp.Poly(int(aa)+int(bb)*t+int(cc)*t*t, t)
            common_polynomial = f if common_polynomial is None else sp.gcd(common_polynomial, f)
    assert common_polynomial is not None and not infinity_allowed
    roots = sp.solve(common_polynomial.as_expr(), t)
    assert len(roots) == 2 and all(root.is_Rational for root in roots)
    lines[shape] = {}
    for root in roots:
        num, den = map(int, sp.fraction(root))
        v = den*v1+num*v2
        assert all(not np.any(multiply(contract(v), multiply(action(g), v))) for g in PERMS)
        name = tag_line(v)
        assert name in ('primitive', 'central') and name not in lines[shape]
        lines[shape][name] = v
    assert set(lines[shape]) == {'primitive', 'central'}
    print('  Exactly the primitive and central multiplicity lines are square-zero.', flush=True)
assert total == 35


# Determine all multiplicity directions annihilated by each central module.
annihilators = {}
for shape in ((4, 1), (3, 2)):
    central = lines[shape]['central']
    Ccentral = contract(central)
    for other, basis in vectors.items():
        equations = np.stack([
            np.concatenate([multiply(Ccentral, multiply(action(g), v)) for g in PERMS])
            for v in basis], axis=1)
        nullspace = sp.Matrix(equations.tolist()).nullspace()
        Z = integer_columns(nullspace, len(basis))
        assert not np.any(multiply(equations, Z))
        annihilators[(shape, other)] = Z
        expected = 1 if other in ((4, 1), (3, 2)) else int(shape == (3, 2) and other == (3, 1, 1))
        assert Z.shape[1] == expected
        if other in ((4, 1), (3, 2)):
            v = multiply(np.column_stack(basis), Z[:, 0])
            assert sp.Matrix(np.column_stack([v, lines[other]['central']]).tolist()).rank() == 1
        print('Central', shape, 'annihilator multiplicity in', other, '=', expected, flush=True)


def verify_space(name, spanning_columns, expected_dimension):
    # An exact nullspace verifies that the modularly selected columns span
    # the entire supplied rational space, not just its reduction modulo7.
    selected = spanning_columns[:, pivots_mod(spanning_columns)]
    assert selected.shape[1] == expected_dimension
    annihilator = integer_columns(sp.Matrix(selected.T.tolist()).nullspace(), 35).T
    assert annihilator.shape == (35-expected_dimension, 35)
    assert not np.any(multiply(annihilator, spanning_columns))
    for j in range(selected.shape[1]):
        assert not np.any(multiply(contract(selected[:, j]), selected))
    for i in range(N-1):
        g = list(range(N))
        g[i], g[i+1] = g[i+1], g[i]
        assert not np.any(multiply(annihilator, multiply(action(tuple(g)), selected)))
    print(name, ': dimension', expected_dimension, '; invariant; every pairwise cup product zero.', flush=True)


A0 = integer_columns(sp.Matrix(PARTIAL.tolist()).nullspace(), 35)
Ucoeff = annihilators[((3, 2), (3, 1, 1))][:, 0]
Uvector = multiply(np.column_stack(vectors[(3, 1, 1)]), Ucoeff)
T = np.column_stack([multiply(action(g), lines[(3, 2)]['central']) for g in PERMS]
                    + [multiply(action(g), Uvector) for g in PERMS])
verify_space('S0 = ker(partial) in degree2', A0, 26)
verify_space('S1 = theta times degree1', W, 9)
verify_space('S2 = central(3,2) plus its primitive(3,1,1) annihilator', T, 11)

print('CLASSIFICATION VERIFIED: every S5-invariant square-zero subspace lies in S0, S1, or S2.', flush=True)
```
