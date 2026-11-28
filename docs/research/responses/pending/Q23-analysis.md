# Q23-request-01 · Full ordering, partial assignments, and the remaining decision

For full naming the answer is
\[
 g(n,1)=U(n):=n+1-\min_{p\text{ prime}}D_p(n),
\]
where \(D_p(n)\) is the base-\(p\) digit sum. For a partial assignment the same number is a universal upper bound. A test below gives lower bounds even when the assignment determines no individual label. For example, choosing an unordered pair of ten points takes exactly **nine** modes. For single-point selection, (6) improves the primary lower bound at 30, 35 and 210 points. The argument does not determine whether choosing a *single* point of ten takes five or six. For arbitrary input, a terminating algorithm below narrows the answer to two consecutive integers. Deciding between them in every case remains open in this response.

## The upper bound from the Sylow orbits

Write \(G=S_n\), \(X=G/H\), and \(J_k(X)=X^{*k}\) with numbered join factors. Giving \(k\) assignment rules is equivalent to giving a \(G\)-map \(F_n\to J_k(X)\). From sections, take a partition of unity subordinate to their domains. In the opposite direction the positive-weight locus of the \(i\)-th factor descends to an open set, and its locally constant coset \(aH\) sends an ordered lift \(z\) to \([a^{-1}z]_H\). This is independent of the lift and the representative. Use the finite free equivariant configuration model \(K_n\) of dimension \(n-1\), and its equivariant retraction. Its cells can be enumerated from the barred permutations in Theorem 3.13 of [Blagojević and Ziegler](https://arxiv.org/pdf/1202.5504). The join correspondence also appears in Propositions 1.2–1.3 of [De Concini, Procesi and Salvetti](https://ems.press/content/serial-article-files/43019).

Here is the local-to-global fact used for the upper bound. For a finite free \(G\)-CW complex \(K\) of dimension \(D\) and an underlying \(d\)-connected target \(Y\), where \(d\ge1\) and \(D\le2d+1\), it suffices to construct a map to \(Y\) equivariant for one Sylow subgroup at each prime divisor of \(|G|\). To check the transfer step, take the cofiber \(C\) of the augmentation \(\Sigma_G^\infty Y_+\to\mathbb S_G\). The obstruction \(e\) is the composite \(\Sigma_G^\infty K_+\to\mathbb S_G\to C\). A Sylow map kills its restriction, so restriction followed by transfer gives \([G/P]e=0\). The orbit classes have relatively prime augmentations. An integer combination annihilating \(e\) therefore acts as \(1+u\) with \(u\) in the Burnside augmentation ideal. This ideal acts trivially on mapping groups out of a free cell, hence nilpotently on mapping groups out of \(K_+\) by its finite skeletal filtration. Thus \(1+u\) acts invertibly and \(e=0\). Exactness gives a stable lift of the augmentation of \(K_+\). By adjunction, with its augmentation homotopy, it gives a map into the fiber over the unit of \(Q_G(Y_+)\to Q_G(S^0)\), where \(Q_G=\Omega_G^\infty\Sigma_G^\infty\). The natural map from \(Y\) to this fiber is underlying \((2d+1)\)-connected: choosing an ordinary point of \(Y\) splits the sphere summand and identifies the map with reduced stabilization. Freudenthal and cellular lifting on the free cells of \(K\) give the desired unstable map. This is the stable Sylow argument of §6.3 of the existing pending analysis. For the equivariant stable ingredients see [Greenlees and May](https://math.uchicago.edu/~may/PAPERS/Newthird.pdf).

Fix a prime \(p\le n\). Write \(n=q_1+\cdots+q_s\) as its base-\(p\) expansion with repeated powers, so \(s=D_p(n)\). Let \(P\) be a product of Sylow groups on those blocks. It is Sylow in \(G\), since the sum of the valuations of the block factorials is \((n-s)/(p-1)=v_p(n!)\). Restriction to the coordinates of the separate blocks, followed by their retractions, gives a \(P\)-map
\[
 F_n\longrightarrow \prod_{i=1}^s K_{q_i}.
\]
The product is a free \(P\)-complex: an element fixing a point acts trivially on each factor. It has dimension \(\sum_i(q_i-1)=n-s\). A free complex of that dimension maps \(P\)-equivariantly to \(G^{*(n-s+1)}\), since the latter is \((n-s-1)\)-connected. Extend over free cell orbits successively. The block construction uses no separation assumption on the input configuration.

Take \(k=U(n)\). Every Sylow map just constructed lands in the first \(n-s+1\le k\) join factors. For \(n\ge4\), \(k\ge n+1-D_2(n)\ge\lceil(n+2)/2\rceil\): writing \(n=2m\) or \(2m+1\), the binary digit sum of \(m\ge2\) is at most \(m-1\). Thus \(n-1\le2(k-2)+1\), as required for the local-to-global argument with \(Y=G^{*k}\). For \(n=1,2,3\) the dimension bound directly gives \(g(n,1)\le n=U(n)\). For every \(n\ge2\) the reverse inequality is Vassiliev's Theorem 2.1. Quotienting the full-ordering sections proves \(g(n,H)\le U(n)\). The identification with the polynomial problem sends an unordered configuration to the coefficients of the monic polynomial with those roots. Arone studies the top threshold for this full-ordering cover. [Vassiliev](https://math.uchicago.edu/~shmuel/AAT-readings/Data%20Analysis%20/Vassilliev.cohomology%20of%20braid%20group.pdf) · [Arone](https://arxiv.org/abs/math/0505388)

This also constructs optimal rules whenever a lower bound attains the upper bound. Enumerate equivariant simplicial maps from successive barycentric subdivisions of \(K_n\) into the certified join. Equivariant simplicial approximation for a free finite source guarantees termination *after the existence proof*. Compose the map with the retraction and take positive-weight loci as above. For thresholds \(k\ge3\) with \(n-1\le2k-3\), one can also decide existence directly. To meet the free-target hypothesis use \(J_k(X)\times G^{*n}\) for \(k\le n\): the second projection is always available from the free source by dimension and connectivity. The first positive threshold above a proved lower bound gives the optimum if all the tested thresholds satisfy the dimension inequality. [Čadek, Krčál and Vokřínek, Theorem 1.1](https://arxiv.org/abs/1307.6444)

## Which lower bounds survive partial assignment?

Here is a finite test using disjoint moving blocks and coefficients in \(R=\mathbb F_p\). Take disjoint index sets \(B_i\) of sizes \(q_i=p^{a_i}\ge2\), and let \(L=\prod_i S_{B_i}\le G\) act trivially on the remaining indices. For **each** orbit of \(L\) on \(X\), choose a representative \(x\) and compute its stabilizer \(L_x\). Suppose that, for **each** block \(B_i\), this stabilizer has an orbit on \(B_i\) of size prime to \(p\). Then
\[
                   g(n,H)\ \ge\ 1+\sum_i(q_i-1).                 \tag{1}
\]

To prove this, let \(I_Z\) be the kernel of the sum map \(R[Z]\to R\) for any of the finite permutation sets. For each \(i\), choose for each representative \(x\) an allowed orbit \(O\subset B_i\) and assign to \(x\) the vector \(|O|^{-1}\sum_{b\in O} b\). It is fixed by \(L_x\), so the choices extend to an \(L\)-linear map \(R[X]\to R[B_i]\) preserving augmentation. Such a map exists exactly under the orbit condition for that block: invariant vectors have coefficients constant on each orbit, so the image of augmentation on the invariant vectors is generated by the orbit sizes.

Embed \(T=\prod_i(F_{q_i}/S_{q_i})\) into the base using disjoint disks and fixed spectator points outside. View its ordered-block cover as an \(L\)-bundle. For any fiber \(Z\), let \(b_Z\) be the connecting image of \(1\) under the augmentation sequence with local coefficients over \(T\). Naturality sends \(b_X\) to the pullback of the single-root class \(b_{B_i}\) on the \(i\)-th factor, under the coefficient map just constructed. The class \(b_X\) vanishes on any local section domain, since the selected basis vector lifts \(1\). All the classes \(b_{B_i}\) therefore vanish there as well.

For a prime power \(q\), the \((q-1)\)-st tensor cup power of the single-root class has nonzero alternating image with mod-\(p\) sign coefficients. Indeed Vassiliev's top obstruction has alternating top-cell value a unit, and every coboundary has value divisible by \(p\). The identification with the cup power follows by tensoring the augmented chain complexes of the discrete join factors (equivalently, the iterated connecting homomorphism). For \(q=2\) the cocycle of the generating exchange takes the value \(e_2-e_1\), a generator modulo 2. For \(q=3\), writing the braid generators as \(s=(12),t=(23)\) on coefficients gives \(b(s)=e_2-e_1,b(t)=0\). The alternating square on the relation \(sts=tst\) is \((e_2-e_1)\wedge(e_3-e_1)\): in the difference of the bar chains for the two words only \([st|s]\) contributes. On the sign module the relation coboundary is \(3a-3b\), which vanishes modulo 3. [Vassiliev, §§3.3–3.5](https://math.uchicago.edu/~shmuel/AAT-readings/Data%20Analysis%20/Vassilliev.cohomology%20of%20braid%20group.pdf)

Take the external product of these nonzero alternating images. The field Künneth theorem gives a nonzero class on \(T\) (the local systems are external tensor factors). Before alternating, this product has \(\sum_i(q_i-1)\) degree-one factors. If that many open section domains covered \(T\), lift each factor to cohomology relative to its corresponding open set. The relative cup product would lie in cohomology relative to their union, which is zero. This contradicts the nonzero alternating image and proves (1). This proof needs no equivariant choice of an individual point within \(O\).

In particular, if a prime attaining the minimum in \(U(n)\) is coprime to \(|H|\), use its digit blocks, omitting singletons. Each \(L_x\) has order prime to \(p\), so (1) gives \(g(n,H)=U(n)\). With one block of size \(n=p^a\), an \(H\)-orbit on the indices of size prime to \(p\) already gives \(g(n,H)=n\). The condition permits \(p\mid |H|\).

**Choosing a subset.** For a single moving block of size \(q=p^a\), a choice of \(r\) indices meets the block in
\[
        \max(0,r-(n-q))\le j\le\min(r,q).
\]
Its stabilizer has orbits of sizes \(j,q-j\) inside the block, ignoring empty orbits. Thus (1) gives a lower bound of \(q\) when this interval contains no multiple of \(p\). For ten indices and a selected pair, use \(q=9\). The only intersection sizes are 1 and 2, both units modulo 3. Also \(U(10)=9\) since 10 is not a prime power and \(10=9+1\). The two bounds match. For selecting one point the interval includes 0: a chosen spectator carries no information about which of the nine moving points to select.

## A group-theoretic reduction for the remaining inputs

Set \(t=\lceil(n+2)/2\rceil\) and \(\mathcal P=\{p\text{ prime}:t\le p\le n\}\). If some \(p\in\mathcal P\) does not divide \(|H|\), use one moving block of size \(p\) in (1). This gives \(g(n,H)\ge p\ge t\). The finite sequence of join decisions at \(k=p,\ldots,U(n)\) gives the exact genus and the construction above yields optimal sections.

Suppose, on the other hand, that every prime in \(\mathcal P\) divides \(|H|\), and put \(p=\min\mathcal P\), \(P=\max\mathcal P\). If \(P-p\ge3\), then, up to relabeling, there is an \(m\ge P\) such that
\[
                A_m\times 1\ \le H\ \le S_m\times S_{n-m}.       \tag{2}
\]
In particular, if \(H\) is transitive on the indices, this case consists just of \(A_n,S_n\). These have genus two and one, respectively, for \(n\ge2\): the squared Vandermonde admits a continuous square root on each of two slit-plane domains, and a nontrivial transitive coset action has no fixed coset for a global section.

Indeed, Cauchy's theorem gives elements of orders \(p,P\) in \(H\). Each is a single cycle since both primes exceed \(n/2\). Each cycle belongs to an orbit of size greater than \(n/2\), and there is only one such orbit \(O\). Write \(m=|O|\ge P\). The action induced on \(O\) is primitive. Otherwise it embeds in a wreath product \(S_b\wr S_c\), with \(bc=m\) and \(b,c\ge2\), whose prime divisors are at most \(m/2<p\). In the primitive action the \(p\)-cycle fixes at least three points, so Jordan's theorem gives \(A_m\) in the induced group. To obtain the *supported* subgroup, take the normal closure in \(H\) of this particular cycle. Every conjugate acts trivially outside \(O\) and evenly on \(O\). The image of the closure on \(O\) is a nontrivial normal subgroup of \(A_m\), since it lies in \(A_m\) and is normalized by the whole induced group. Simplicity gives the left inclusion in (2), and preservation of \(O\) gives the right inclusion. [Jones, Theorem 1.1](https://arxiv.org/pdf/1209.5169)

The gap hypothesis holds for all \(n\ge17\). For \(17\le n\le28\), witnesses \((p',P')\subset\mathcal P\) are \((11,17)\) for \(17\le n\le20\), \((13,17)\) for \(21\le n\le24\), and \((17,23)\) for \(25\le n\le28\). For \(n\ge29\), the fourth Ramanujan prime \(R_4=29\) gives at least four primes in \((n/2,n]\). At most one is smaller than \(t\), and the remaining three are odd and span at least four. Thus for every \(n\ge17\) all transitive inputs have a terminating exact algorithm. Every input outside (2) also has one. For this assertion, (2) includes the requirement \(m\ge P\), with \(P\) the largest prime at most \(n\). [Sondow](https://arxiv.org/abs/0907.5232)

The transitive conclusion also holds for \(n=7,8\) and every \(10\le n\le16\). For \(n=8,10,11,12,14,15,16\), respectively, take \(p=5,7,7,7,11,11,11\). If this prime divides the group order it forces primitivity as above, and its cycle fixes at least three indices, so Jordan applies directly. For \(n=7,13\), take \(p=n-2\). In the primitive case Jones's Theorem 1.2(c) for a cycle fixing two indices forces either \(A_n\le H\) or \(n-1\) to be a prime power. Neither 6 nor 12 is a prime power. This establishes the claimed extension.

## A terminating bound accurate to one mode for every subgroup

For every input with \(H\ne S_n\) there is an algorithm returning an integer \(r\) such that
\[
                            r-1\le g(n,H)\le r.                 \tag{3}
\]
It constructs \(r\) rules. One can intersect (3) with the other bounds above. The decision made at each step is stronger than existence of an equivariant join map: the map must become **nullhomotopic after forgetting the group action**.

Here is the finite-lift argument giving that decision. Let \(K\) be a finite free complex for a finite group \(G\), and let \(Y\) be a finite simply connected \(G\)-complex. Put \(D=\dim K\). At each Postnikov stage through degree \(D\), retain a finite list of equivariant lifts which are nullhomotopic on the underlying space. The list must contain a representative of every such equivariant homotopy class. It may contain duplicates.

For clarity about the computational hypotheses, take \(E=G^{*(D+4)}\), choose a simplicial \(G\)-map \(K\to E\) after subdivision, and compute the equivariant Moore–Postnikov tower of the projection \(Y\times E\to E\). Both input spaces are free and simply connected when \(G\ne1\). The trivial group needs only a constant map. Underlying this projection is a product, so its relative Postnikov tower is fiberwise equivalent to \(E\times P_jY\). In particular the ordinary constant-in-\(Y\) lift gives the reference section at every stage. It is explicit in the effective tower by composing \(e\mapsto(y_0,e)\) with the tower map. All homotopies in the computation lie over the prescribed map to \(E\). Start the list with the unique lift at the base stage. Construction of each stage and solution of an individual lifting problem there use no estimate on \(D\) relative to the connectivity of \(Y\). [Čadek, Krčál and Vokřínek, §§3–4](https://arxiv.org/pdf/1307.6444)

Fix one retained lift \(u\) at stage \(j-1\), and put \(M=\pi_j Y\). Check its integral equivariant obstruction in \(H^{j+1}(K/G;M)\) with the monodromy coefficients. Discard it if the obstruction is nonzero. Otherwise construct one equivariant lift \(v\). All lifts over this fixed map, up to homotopy over it, are obtained by adding elements of the finitely generated abelian group \(A=H^j(K/G;M)\) to \(v\). Forget equivariance and transport \(v\) along a chosen ordinary nullhomotopy of \(u\) to the fiber over the reference section. Its difference from the reference lift there is a computable element \(c\in B=H^j(K;M)\) with constant coefficients. Transporting \(v+a\) changes this element to \(c+\operatorname{res}(a)\), since principal Postnikov fiber translation commutes with homotopy lifting.

For an underlying null lift, this difference must be torsion. In fact changing the ordinary nullhomotopy changes it by an element of the image
\[
 [K,\Omega P_{j-1}Y]\ \longrightarrow\ H^j(K;M)
\]
induced by looping the \(j\)-th Postnikov invariant \(P_{j-1}Y\to K(M,j+1)\). This is the boundary at the constant map in the mapping-space exact sequence. The loop map induces zero on rational homotopy groups: the only possible target degree is \(j\), where the source group is \(\pi_{j+1}P_{j-1}Y=0\). It preserves Pontryagin products. By Milnor–Moore the rational homology algebra of the connected loop space is generated by the rational Hurewicz images, so the loop map is zero on reduced rational homology. The defining cohomology class of its Eilenberg–Mac Lane target therefore pulls back to zero rationally. This proves the assertion for every map out of \(K\). The argument takes place after forgetting equivariance, where the product projection justifies the use of ordinary loops. [Filakovský and Vokřínek, §4, sequence (2)](https://arxiv.org/pdf/1312.2337) · [Milnor and Moore, appendix](https://www.sas.rochester.edu/mth/sites/doug-ravenel/otherpapers/Milnor-Moore.pdf)

Now solve the integer linear problem
\[
                  c+\operatorname{res}(a)\in\operatorname{Tor} B.    \tag{4}
\]
The kernel of \(A\to B/\operatorname{Tor} B\) is finite. Restriction for the finite cover is rationally injective by transfer, and \(A\) is finitely generated. Smith normal form therefore gives a finite, explicitly enumerable solution set to (4), including the empty case. For each candidate, use the ordinary stage nullhomotopy decision and witness algorithm of Filakovský–Vokřínek to test whether the lift is actually homotopic to the reference section. Keep the lift and a witnessing homotopy precisely on success. Their stage algorithm applies outside the stable range, and provides the homotopy used in the next round. The torsion condition is used only to bound the candidate list. [Filakovský and Vokřínek, proof of Theorem C.1, claims (gen) and (null)](https://arxiv.org/pdf/1312.2337)

Homotopy lifting moves any prospective next-stage solution over a representative already on the list, proving exhaustiveness by induction. At stage \(D\), obstruction theory on the free cells gives an actual equivariant map to \(Y\) from any surviving lift. On the underlying \(D\)-complex the map to \(P_DY\) induces a bijection of homotopy classes, so this map is still null after forgetting equivariance. Conversely, any such map survives every stage. Thus the test terminates with the exact answer to the nullhomotopy-constrained problem.

To get (3), run this test for \(Y=J_k(G/H)\), starting at \(k=3\), and return the first positive \(k=r\). A \(g(n,H)\)-mode map becomes ordinarily null in the join with one extra factor: its image lies in the cone on the first factors with apex any *one* vertex of the extra factor. The inclusion is equivariant although the nullhomotopy need only be ordinary. Since \(H\ne S_n\), transitive monodromy gives \(g(n,H)\ge2\), so the search passes at or before \(g(n,H)+1\le U(n)+1\). A successful test supplies an equivariant join map and therefore a cover by \(r\) rules. This proves both bounds of (3).

### The smaller possibility can require a nonzero cohomology map

Let \(p\ge3\) be prime. Every \(C_p\)-map \(F_p\to J_p([p])\), with the cyclic group permuting the labels regularly, induces a **nonzero** map on \(H^{p-1}(-;\mathbb F_p)\). To see this, in the Cartan–Leray spectral sequence for the target, the generator of \(E_2^{p,0}=H^p(C_p;\mathbb F_p)\) is hit by \(d_p\) from bidegree \((0,p-1)\). The join has reduced cohomology only in degree \(p-1\), and its free quotient has dimension \(p-1\).

For the source, \(H^j(F_p;\mathbb F_p)\) is free over \(\mathbb F_p[C_p]\) for \(1\le j\le p-2\). Indeed, decompose the Arnol'd algebra by the connected-component partition of the graph of a monomial in its edge generators. The triple relations, including their monomial multiples, preserve this partition. The standard forest basis shows that degree \(j\) is supported on partitions with \(p-j\) blocks. None of these intermediate partitions is fixed by the regular \(C_p\): the blocks of an invariant partition would form a block system for a transitive group of prime degree. The partition summands thus occur in free \(C_p\)-orbits, and their direct sums over the orbits are free modules. [Arnol'd, ring presentation and additive basis](https://www.mathnet.ru/eng/mzm6827)

In the source spectral sequence the entries \(E_2^{p-i,i-1}\) vanish for \(2\le i<p\), by freeness and \(p-i>0\). Thus the degree-\(p\) base class survives to page \(p\). The map of spectral sequences is the identity on this base group at that page. If the induced map on ordinary degree \(p-1\) cohomology were zero, the transgressing target class would map to zero, contradicting naturality of \(d_p\). This proves the assertion. At \(n=p,H=S_{p-1}\), (3) therefore returns \(p+1\), while the independent prime-power theorem gives genus \(p\).

More generally, let \(p\mid n\). Replicate an ordered \(p\)-configuration in \(n/p\) disjoint disks by fixed homeomorphisms; the resulting \(F_p\to F_n\) respects the diagonal cyclic action. Project each of the \(n/p\) copies of the label set to \([p]\). Any \(p\)-mode one-point map on \(F_n\), composed with replication on its source and this projection on all its target factors, gives a \(C_p\)-map of the type just proved. In particular any five-mode solution on ten points must induce a nonzero degree-four cohomology map modulo five, detectable on the replicated five-point configurations. Searching only the ordinarily null component at that threshold necessarily misses every possible five-mode solution.

### Two rational subspaces excluded for a five-mode witness

Write \(n=2p\) with \(p\) an odd prime and \(d=p-1\). Let \(A^*=H^*(F_{2p};\mathbb Q)\), let \(a_{ij}\) be the integral winding class of \(z_j-z_i\), and put \(\theta=\sum_{i<j}a_{ij}\). Let \(\bar F_m=F_m/\operatorname{Aff}_1(\mathbb C)\), where the group consists of \(z\mapsto az+b\) with \(a\ne0\), and denote the quotient map by \(\pi_m\). If a one-point \(p\)-mode witness \(f\) exists, its image on degree-\(d\) rational cohomology is contained in **neither** of the subspaces
\[
            \pi_{2p}^* H^d(\bar F_{2p};\mathbb Q),
                \qquad \theta A^{d-1}.                          \tag{5}
\]
The proof uses two different cyclically equivariant duplications. For *any* such duplication \(h:F_p\to F_{2p}\) with the cyclic group permuting the two labels over each index in parallel with their centers, the composite of \(f h\) with the map of joins forgetting the duplicate label has nonzero pullback modulo \(p\), by the preceding transgression. It therefore also has nonzero rational pullback in degree \(d\). Indeed integral cohomology in this degree of the join is free and surjects onto mod-\(p\) cohomology; integral cohomology of \(F_p\) is torsion free by the forest basis. It suffices to kill each space of (5) rationally by some such \(h\).

For the first space, put the duplicate labels at \(z_i\pm\epsilon(z)(z_{i+1}-z_i)\), with indices cyclic and \(\epsilon=\min_{i\ne j}|z_i-z_j|/(4\max_i|z_{i+1}-z_i|)\). The duplications are disjoint and respect all complex affine changes of coordinates. Hence \(\pi_{2p}h\) factors through \(\bar F_p\). This space has cohomological dimension at most \(p-2\): normalize the first two points to 0 and 1, and forget the remaining ordered points successively. Each forgetful fibration has a punctured plane as fiber; with arbitrary local coefficients it adds at most one to the cohomological dimension by the Serre spectral sequence. In particular \(H^d(\bar F_p;\mathbb Q)=0\). [Fadell and Neuwirth, configuration-space fibrations](https://doi.org/10.7146/math.scand.a-10517)

For the second space, partition the unordered pairs of source labels into orbits of cyclic shift, each of length \(p\). Choose an oriented representative edge in each orbit, and shift it around the orbit keeping its orientation. For label \(i\in\mathbb Z/p\), let \(v_i(z)\in S^1\) be the product, over the representatives shifted by \(i\), of the inverse fourth powers of the unit complex directions of those edges. These directions transform by cyclic relabeling. Put the duplicates at \(z_i\pm\delta(z)v_i(z)\), where \(\delta=\min_{i\ne j}|z_i-z_j|/4\). Each difference between duplicates with distinct centers is homotopic through nonzero differences to the difference of the centers, by shrinking the offsets simultaneously. The four differences over each center pair therefore contribute \(4a_{ij}\) to \(h^*\theta\). The one within-center difference over \(i\) has direction \(v_i\) up to constant sign. As \(i\) varies, the shifted representatives use each edge exactly once, so these terms contribute \(-4\sum a_{ij}\). Thus \(h^*\theta=0\) integrally. This proves (5).

For ten points this gives two tests on a prospective square-zero image in degree four. A subspace with a nonzero component in each of the two directions remains possible on the evidence of these tests.

## A lower bound beyond the primary cup powers

Let \(p\) be an odd prime dividing \(n\). For the one-point assignment,
\[
                 n\ge 4p+3 \quad\Longrightarrow\quad
                 g(n,S_{n-1})\ge p+1.                         \tag{6}
\]
For example, the primary height in equation (28a) of the companion analysis gives five modes as a lower bound at \(n=30\), and seven at \(n=35\) and \(210\). Formula (6) gives six, eight and eight, respectively. The argument uses the products of translates of an ordinary cohomology class on the **ordered** configuration space.

### Classes with a bounded set of marked labels

Use rational coefficients and put \(A_T=H^*(F_T;\mathbb Q)\) for configurations indexed by a finite set \(T\). Write \(\theta_T=\sum_{\{i,j\}\subset T}a_{ij}\). Suppose \(w\in A_{[n]}^d\), \(d\ge2\), is fixed by all permutations outside a marked set \(S\) of size \(b\), and
\[
                        w\,\sigma^*w=0\qquad(\sigma\in S_n).
\]
If \(n\ge 3(d+1)+b+3\), then \(w\in\theta_{[n]}A_{[n]}^{d-1}\).

**Proof.** Restrict configurations to disjoint disks, one disk per moving set, with all other points fixed outside. The induced ring map keeps each within-disk edge generator in its factor and sends every other edge generator to zero. This follows by taking small round disks and evaluating the direction of each difference.

First take any \(T\) of size \(m\ge2\) satisfying \(n\ge 2m+|S\setminus T|+2\). Choose \(m+2\) unmarked labels outside \(T\), divided into a copy \(T'\) of \(T\) and a pair \(R\). Restrict first to the two disks for \(T\) and \(T'\cup R\). The second factor is invariant under its full symmetric group. Its invariant cohomology is the cohomology of the unordered configuration space by rational transfer. It is spanned by \(1\) and \(\theta_{T'\cup R}\) in degrees zero and one. This uses the rational braid group calculation of Arnol'd. [Church, Ellenberg and Farb, §4.1](https://arxiv.org/pdf/1309.6038)

Splitting the second disk into the \(T'\) and \(R\) disks now gives the following two restrictions, of \(w\) and its translate exchanging \(T,T'\) and fixing \(R\),
\[
                  a_1+(\theta_2+t)b_1,\qquad
                  a_2+(\theta_1+t)b_2 .
\]
Here \(t=\theta_R\), the subscripts denote the two copies, \(a\in A_T^d\) is the restriction with only \(T\) moving, and \(b_1,b_2\) are copies of the same class in \(A_T^{d-1}\). The formula for the translate follows on edge generators, so no choice of identifications between disk embeddings enters the calculation.

Their product vanishes. In tridegree \((d,d-1,1)\), moving \(t\) to the left gives precisely \((-1)^d t(a_1-\theta_1 b_1)b_2\). If \(b_2\ne0\), the Künneth isomorphism forces \(a_1=\theta_1 b_1\). If \(b_2=0\), the whole product is \(a_1a_2\), which forces \(a=0\). In both cases \(\theta_T a=0\).

It remains to show that these restrictions detect \(\theta_{[n]}w\). Its degree is \(e=d+1\). Decompose by the connected-component partition of an edge monomial, as in the transgression argument. The summand for a partition is the tensor product over its nonsingleton blocks \(B\) of \(A_B^{|B|-1}\). Indeed multiplication of the forest bases on those blocks gives precisely the forest basis of the summand. In particular, a nonzero partition component with \(c\) nonsingleton blocks has support \(T\) of size \(m=e+c\), with \(c\le e\), and survives restriction to \(T\).

The class \(\theta_{[n]}w\) is invariant under permutations outside \(S\). For a block disjoint from \(S\), its component is therefore invariant under \(S_B\). The invariant calculation above forces \(|B|=2\) for such a nonsingleton block. There can be at most one of them. Exchanging two wholly unmarked pairs would fix the partition and act by minus one on its summand, since it exchanges two degree-one edge classes. Consequently \(|S\cap T|\ge c-1\) in every possible nonzero summand, and
\[
        2m+|S\setminus T|+2
          \le 2e+c+b+3 \le 3e+b+3\le n .
\]
The disk calculation thus kills the restriction of \(\theta_{[n]}w\) to the support of every possible nonzero component. This proves \(\theta_{[n]}w=0\). The degree-minus-one derivation \(\partial(a_{ij})=1\) descends to the Arnol'd algebra by its three-term relation. Applying it to this equality gives \(\binom n2 w=\theta_{[n]}\partial w\), proving the claimed divisibility. \(\square\)

For a \(G\)-map \(f:F_n\to J_k(X)\), put \(d=k-1\ge2\). The top cohomology of the join is the tensor product of \(k\) copies of \(\widetilde H^0(X)\), naturally for maps of the numbered factors. It is generated by tensors of point indicator classes modulo constants. If the pointwise stabilizer of a set of \(s\) indices is contained in \(H\), each coset in \(X\) is fixed by the pointwise stabilizer of a conjugate set of \(s\) indices. Each generating tensor thus uses at most \(ks\) marked indices. Its pullback and every translate have zero product because \(H^{2d}(J_k(X))=0\). The lemma proves
\[
 n\ge 3k+ks+3\quad\Longrightarrow\quad
     f^* H^{k-1}(J_k(X);\mathbb Q)\subseteq
        \theta_{[n]} A_{[n]}^{k-2}.                            \tag{7}
\]

### Replication that kills total winding

Write \(n=rp\) with \(r\ge2\). There is a \(C_p\)-map \(h:F_p\to F_{rp}\) for which \(h^*\theta_{[rp]}=0\) **integrally**. Index the centers cyclically. In the construction of \(v_i\) above, use exponent \(-r^2\) on each shifted representative direction. In the unit disk for center \(i\) use two offsets \(\pm v_i/8\) and \(r-2\) distinct fixed real offsets in \((1/2,1)\). Multiply the offsets by \(\min_{i\ne j}|z_i-z_j|/4\) and add \(z_i\). The disks are disjoint, and cyclic shift carries the offset pattern to the next center's pattern. The \(r^2\) differences above each pair of centers give \(r^2a_{ij}\) by shrinking offsets. Within a disk only the difference of the two rotating offsets contributes winding. The others have constant direction or deform to one by shrinking the rotating offset alone. The sum of the rotating-pair contributions is \(-r^2\theta_{[p]}\) by the cyclic edge-orbit construction. This proves the equality.

If \(k=p\) and \(X=[n]\), take \(s=1\) in (7). A hypothetical map \(f\) would then give \(h^*f^*=0\) in rational degree \(p-1\). Projecting each cluster label to its center, the resulting map \(F_p\to J_p([p])\) must induce a nonzero map in this degree by the cyclic transgression and integral freeness above. This contradiction proves (6). Composition with the map of fibers gives the same lower bound for every assignment that determines an individual point.

More generally, suppose \(p\mid n\), \(n\ge(3+s)p+3\), and \(H\) contains no permutation of cycle type \(p^{n/p}\), where \(s\) is any support bound as in (7). The cyclic group used by \(h\) acts freely on \(G/H\). Indeed, a fixed coset is equivalent to a conjugate of its generator in \(H\), and every proper subgroup of \(C_p\) is trivial. Choosing one representative in each free orbit gives a \(C_p\)-map \(G/H\to[p]\). Replacing the cluster projection by this map in the same transgression argument gives \(g(n,H)\ge p+1\). For an unordered \(l\)-subset one may use \(s=\min(l,n-l)\), and the cycle condition holds exactly when \(p\nmid l\).

### Two linear tests at the ten-point threshold

A two-disk restriction retains a necessary condition even when the spare pair in the proof of (7) is unavailable. Take \(n=2p\), \(d=p-1\), and fix a partition into two sets \(T,T'\) of size \(p\), with an identification between them. Suppose \(f:F_{2p}\to J_p(X)\) exists. For each class \(u\in H^d(J_p(X);\mathbb Q)^{S_{T'}}\), write the two-disk restriction of \(f^*u\) as
\[
                            a_1+\theta_2 b_1 .
\]
The invariant calculation gives this decomposition uniquely. There is a **single sign** \(\epsilon\in\{1,-1\}\) such that
\[
                          a_1=\epsilon\,\theta_1 b_1             \tag{8}
\]
for every such \(u\) and every ordered partition into two sets of size \(p\).

Indeed the block-exchanging translate restricts to \(a_2+\theta_1 b_2\). The \((d,d)\)-component of the zero product is
\(a_1a_2-(\theta_1 b_1)(\theta_2 b_2)\), by graded commutativity. Thus \(a\otimes a=(\theta_T b)\otimes(\theta_T b)\). Over the rationals this forces \(a=\pm\theta_T b\), including when either vector is zero. For a fixed partition the input space of \(u\)'s is the union of the kernels of the two linear maps \(u\mapsto a\mp\theta_T b\). A vector space cannot be a union of two proper linear subspaces, so one sign works for the whole input space. Equivariance transports this sign to every ordered partition.

For \(p=5\), (8) gives two computable linear systems on the matrix of a prospective integral primary pullback. Construct the domain as the fifth tensor power of functions on the fiber modulo constants, impose \(S_{10}\)-equivariance, and take the fixed subspace for the last five labels by linear algebra. Set the crossing edge generators to zero in the Arnol'd basis. The coefficient of any one edge of the second disk recovers \(b_1\) with the sign specified by putting that edge on the left. Equations (8) then involve only rational matrix coefficients, so clearing denominators gives integer equations. Every five-mode solution must pass at least one system and the mod-five transgression test. Determining whether such a primary map extends through the remaining integral obstructions is still necessary for a positive answer.

There is an integral form of (8) that uses every input \(u\). Let \(a(u)\) be its pure first-disk restriction. For each edge \(e\) of the second disk, let \(b_e(u)\) be its coefficient in bidegree \((d-1,1)\), putting the edge on the left. Average \(u\) over permutations of the second disk over the rationals. This keeps \(a(u)\) and replaces each \(b_e(u)\) by their common mean. Hence (8) is equivalent to
\[
             \binom p2 a(u)=\epsilon\,\theta_T\sum_e b_e(u)
             \quad\text{for all }u .                           \tag{9}
\]
Both sides are integral on integral classes. The factor \(\binom p2\) is divisible by \(p\), so (9) must be imposed before reducing the matrix modulo \(p\).

The mod-\(p\) constraint can also be imposed on the **same pure disk restriction**. More generally, use \(r\) disks of \(p\) labels for \(n=rp\) and let \(C_p\) shift labels in all disks simultaneously. Let \(y\) be any invariant mod-\(p\) top class on \(J_p([p])\) transgressing to a chosen generator \(z\in H^p(C_p;\mathbb F_p)\). The join map folding the \(r\) label sets to \([p]\) pulls \(y\) back to a class \(u\) on \(J_p([n])\). For any \(p\)-mode one-point witness,
\[
                    r\,d_p(a(u))= z                            \tag{10}
\]
in the Cartan–Leray spectral sequence of the single moving disk \(F_p\) with its regular cyclic action. Here \(a(u)\) is obtained by restricting \(f^*u\) to the first disk with all other points fixed. The induced class is cyclically invariant even though the fixed spectator configuration itself need not be.

To verify (10), first keep all \(r\) disks moving independently. In the spectral sequence of \(F_p^r\) for the diagonal cyclic group, the ordinary cohomology in degrees \(1,\ldots,p-2\) is free over the cyclic group algebra. Each Künneth summand has a free factor by the partition argument above, and tensoring a free module with any module over the field, with diagonal action, gives a free module. Thus \(z\) survives to page \(p\), as for the single disk. The pulled-back class transgresses to \(z\) by naturality. Its mixed Künneth summands in degree \(p-1\) again have a free factor. Their invariant parts consist of norms, which are permanent cycles because the transfer to the quotient restricts to the norm. The pure Künneth components are equal up to their disk identifications. Indeed the fold is invariant under disk permutations, \(f\) is equivariant, and relabeling the restriction map permutes the cohomology factors by its formula on the edge generators. Each pure component is therefore the pullback of \(a(u)\) by one coordinate projection. Such projections are cyclically equivariant. The incoming differentials from intermediate rows into any positive-column base entry used here vanish by freeness, and all outgoing differentials from bidegree \((0,p-1)\) before page \(p\) land in positive columns of intermediate rows. Summing the \(r\) pure transgressions proves (10). At ten points the required value on a single disk is \(3z\) over \(\mathbb F_5\).

## Boundary of the results

For the point stabilizer \(S_9\le S_{10}\), repeating each point of a five-point configuration in two disjoint copies of the plane gives the lower bound five. A choice from the ten points projects to a choice from the original five. The upper bound six follows from the stable Sylow argument: for \(p=2,3,5,7\) the digit blocks of 10 have a block of size \(2,1,5,1\), respectively. Selecting from that block gives each Sylow group a map into the sixfold join, and \(9\le 2(6-2)+1\) permits transfer and destabilization. The fivefold join is only 3-connected, and \(9>2\cdot3+1\). On every Sylow restriction five modes already suffice, so the transferred ordinary primary obstruction vanishes even at this threshold. These facts neither construct five modes nor rule them out. The existing pending analysis treats the six-point single-selection case and the low-dimensional obstruction calculations separately. An all-input criterion still requires deciding the unstable thresholds of partial assignments such as this one.
