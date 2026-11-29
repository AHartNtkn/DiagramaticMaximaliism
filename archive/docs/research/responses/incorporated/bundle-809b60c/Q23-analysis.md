# Q23-request-01 · Full ordering, partial assignments, and the remaining decision

For full naming the answer is
\[
 g(n,1)=U(n):=n+1-\min_{p\text{ prime}}D_p(n),
\]
where \(D_p(n)\) is the base-\(p\) digit sum. For a partial assignment the same number is a universal upper bound. A test below gives lower bounds even when the assignment determines no individual label. For example, choosing an unordered pair of ten points takes exactly **nine** modes. For single-point selection, (6) improves the primary lower bound at 20, 30, 35 and 210 points. Choosing a *single* point takes exactly **six** modes at ten points and **eight** at fourteen. In both degrees the decision below terminates for every subgroup. For arbitrary input, a terminating algorithm below narrows the answer to two consecutive integers. Deciding between them in every case remains open in this response.

The [companion response](Q23-results-and-remaining-gap.md) contains the earlier analysis and its five- and six-point verification programs. The later ten- and fourteen-point decisions are proved below.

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

For ten points (5) gives two tests on a prospective square-zero image in degree four. The calculation below excludes the remaining possibility of a subspace with components in both directions.

## A lower bound beyond the primary cup powers

Let \(p\) be an odd prime dividing \(n\). For the one-point assignment,
\[
                 n\ge 4p \quad\Longrightarrow\quad
                 g(n,S_{n-1})\ge p+1.                         \tag{6}
\]
For example, the primary height in equation (28a) of the companion analysis gives five modes as a lower bound at \(n=20,30\), and seven at \(n=35\) and \(210\). Formula (6) gives six at 20 and 30 points and eight at 35 and 210 points. In particular, for every prime \(p\ge5\), the primary lower bound at \(n=4p\) is \(p\), while (6) gives \(p+1\). The argument uses products in ordinary cohomology on the **ordered** configuration space.

### Square-zero invariant subspaces on the ordered cover

Use rational coefficients and put \(A_T=H^*(F_T;\mathbb Q)\) for configurations indexed by a finite set \(T\). Write \(\theta_T=\sum_{\{i,j\}\subset T}a_{ij}\). If \(W\subseteq A_{[n]}^d\) is \(S_n\)-invariant, \(d\ge2\), and every product of two elements of \(W\) is zero, then
\[
              n\ge4(d+1)\quad\Longrightarrow\quad
              W\subseteq\theta_{[n]} A_{[n]}^{d-1}.            \tag{7}
\]

**Proof.** First restrict configurations to disjoint round disks, one per moving set, with all other points fixed outside. The induced ring map keeps each within-disk edge generator in its factor and sends every other edge generator to zero, by its winding-number description.

Fix \(w\in W\) and a set \(T\) of size \(2\le m\le n/2\). Choose a disjoint copy \(T'\) of \(T\). Average \(w\) over \(S_{T'}\) and denote the result by \(v\). Invariance of \(W\) gives \(v\in W\), and the restriction with only \(T\) moving is the same class \(a\) for both \(v\) and \(w\). Restrict \(v\) now to the two moving disks. The second factor is invariant under its full symmetric group. Its invariant cohomology is the cohomology of the unordered configuration space by rational transfer, spanned by \(1\) and \(\theta_{T'}\) in degrees zero and one. [Church, Ellenberg and Farb, §4.1, following Proposition 4.1](https://arxiv.org/pdf/1309.6038)

Identify the two disk label sets. The restrictions of \(v\) and of its translate exchanging the two sets are respectively \(a_1+\theta_2 b_1\) and \(a_2+\theta_1 b_2\), where subscripts indicate the disk and the \(b_i\) are copies of a class of degree \(d-1\). This follows on edge generators. Both classes come from \(W\). Their product in bidegree \((d,d)\) is
\[
                 a_1a_2-(\theta_1 b_1)(\theta_2 b_2)=0.
\]
The minus sign comes from moving the odd edge generators past one another and the \(b_i\) into factor order. Künneth gives \(a\otimes a=(\theta_T b)\otimes(\theta_T b)\). Over the rationals this implies \(a=\pm\theta_T b\), including the case of a zero tensor. Hence \(\theta_T a=0\).

Apply this to \(\theta_{[n]}w\) of degree \(d+1\). A forest basis monomial in that degree uses at most \(2(d+1)\) labels. Restriction to its support retains it and every basis monomial supported there, and kills all other basis monomials. The retained monomials are independent in the inherited forest basis. Thus a nonzero coefficient would be detected on some \(T\) of size at most \(2(d+1)\). The hypothesis on \(n\) allows the two-disk test on every such support, and it gives \((\theta_{[n]}w)|_T=\theta_T a=0\). Consequently \(\theta_{[n]}w=0\). The degree-minus-one derivation \(\partial(a_{ij})=1\) descends by the Arnol'd three-term relation. Applying it yields \(\binom n2 w=\theta_{[n]}\partial w\), as claimed. \(\square\)

For any \(G\)-map \(f:F_n\to J_k(X)\) with \(k\ge3\), the rational image in degree \(d=k-1\) is an invariant \(W\) with zero products, since the join has dimension \(d\). Thus (7) applies to every assignment fiber when \(n\ge4k\).

### Replication that kills total winding

Write \(n=rp\) with \(r\ge2\). There is a \(C_p\)-map \(h:F_p\to F_{rp}\) for which \(h^*\theta_{[rp]}=0\) **integrally**. Index the centers cyclically. In the construction of \(v_i\) above, use exponent \(-r^2\) on each shifted representative direction. In the unit disk for center \(i\) use two offsets \(\pm v_i/8\) and \(r-2\) distinct fixed real offsets in \((1/2,1)\). Multiply the offsets by \(\min_{i\ne j}|z_i-z_j|/4\) and add \(z_i\). The disks are disjoint, and cyclic shift carries the offset pattern to the next center's pattern. The \(r^2\) differences above each pair of centers give \(r^2a_{ij}\) by shrinking offsets. Within a disk only the difference of the two rotating offsets contributes winding. The others have constant direction or deform to one by shrinking the rotating offset alone. The sum of the rotating-pair contributions is \(-r^2\theta_{[p]}\) by the cyclic edge-orbit construction. This proves the equality.

If \(k=p\) and \(X=[n]\), apply (7) with \(d=p-1\). A hypothetical map \(f\) would then give \(h^*f^*=0\) in rational degree \(p-1\). Projecting each cluster label to its center, the resulting map \(F_p\to J_p([p])\) must induce a nonzero map in this degree by the cyclic transgression and integral freeness above. This contradiction proves (6). Composition with the map of fibers gives the same lower bound for every assignment that determines an individual point.

More generally, suppose \(p\mid n\), \(n\ge4p\), and \(H\) contains no permutation of cycle type \(p^{n/p}\). The cyclic group used by \(h\) acts freely on \(G/H\). Indeed, a fixed coset is equivalent to a conjugate of its generator in \(H\), and every proper subgroup of \(C_p\) is trivial. Choosing one representative in each free orbit gives a \(C_p\)-map \(G/H\to[p]\). Replacing the cluster projection by this map in the same transgression argument gives \(g(n,H)\ge p+1\). For an unordered \(l\)-subset the cycle condition holds exactly when \(p\nmid l\).

### Two linear tests at the ten-point threshold

The two-disk restriction also gives a necessary condition below the support bound in (7). Take \(n=2p\), \(d=p-1\), and fix a partition into two sets \(T,T'\) of size \(p\), with an identification between them. Suppose \(f:F_{2p}\to J_p(X)\) exists. For each class \(u\in H^d(J_p(X);\mathbb Q)^{S_{T'}}\), write the two-disk restriction of \(f^*u\) as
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

For \(p=5\), (8) gives two computable linear systems on the matrix of a prospective integral primary pullback. Construct the domain as the fifth tensor power of functions on the fiber modulo constants, impose \(S_{10}\)-equivariance, and take the fixed subspace for the last five labels by linear algebra. Set the crossing edge generators to zero in the Arnol'd basis. The coefficient of any one edge of the second disk recovers \(b_1\) with the sign specified by putting that edge on the left. Equations (8) then involve only rational matrix coefficients, so clearing denominators gives integer equations. Every five-mode solution must pass at least one system and the mod-five transgression test. The ten-point theorem below excludes the five-mode map by a further restriction.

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

## The exact ten-point decision

Selecting one of ten points has genus **six**. More generally, for any finite \(S_{10}\)-set \(X\), if a product of two disjoint 5-cycles acts freely on \(X\), there is no \(S_{10}\)-map \(F_{10}\to J_5(X)\). This gives an exact algorithm for **every** \(H\le S_{10}\).

### Oppositely oriented disks

Make a configuration of ten from one ordered configuration of five by placing an orientation-preserving copy in one disk and an orientation-reversing copy in a disjoint disk. For example, use translates of \(z/(1+|z|)\) and \(\bar z/(1+|z|)\). Call this diagonal \(S_5\)-map \(h\). On first-disk edges \(h^*a_{ij}=a_{ij}\), on second-disk edges the pullback is \(-a_{ij}\), and on crossing edges it is zero. In particular \(h^*\theta_{[10]}=0\).

Write \(M_{0,m}\) for configurations of \(m\) labeled points on the Riemann sphere modulo Möbius transformations, and let \(C^j\subset A_{[10]}^j\) be the rational cohomology pulled back from \(M_{0,10}\). Then
\[
                        h^*C^4=0 .                              \tag{11}
\]
Indeed, \(H^*(M_{0,m};\mathbb Q)\) is generated by degree-one logarithmic winding classes of cross ratios. To see the generation, normalize three labels to \(0,1,\infty\) and add the other labels successively. Each fiber is a punctured plane, and the windings of the new point about its punctures restrict to a basis of its first cohomology. Leray–Hirsch gives the assertion inductively. In the original coordinates the normalized differences are products and ratios of differences with balanced exponents at every label, as follows from the formula for a fractional linear transformation. Equivalently their logarithmic classes are sums of cross-ratio winding classes.

For any such class \(\eta=\sum c_{ij}a_{ij}\), the incident coefficients sum to zero at each label. Summing over each disk separately gives the same sum of *internal* coefficients in the two disks, because the crossing coefficients occur once in each sum. Thus \(\partial h^*\eta=0\), with \(\partial a_{ij}=1\). Geometrically this means the class on \(F_5\) comes from \(M_{0,6}\), obtained by marking infinity and quotienting out complex affine transformations. Indeed \(F_5\) splits as that space times the affine group by normalizing two labels. Contraction along rotation is the derivation \(\partial\), as can be checked on edge generators. The kernel consists of classes from the normalized factor. The successive punctured-plane fibrations give \(H^4(M_{0,6};\mathbb Q)=0\), since there are only three moving labels after normalization. This proves (11).

### The degree-four cup calculation

Every \(S_{10}\)-invariant subspace \(W\subset A_{[10]}^4\) whose pairwise products vanish satisfies
\[
                         W\subseteq\theta_{[10]} A_{[10]}^3+C^4. \tag{12}
\]
Here is a proof with a finite rank certificate. Put \(B^*=\ker\partial\) in \(A_{[10]}^*\). This is the cohomology from \(M_{0,11}\) with the eleventh label at infinity. Since \(\partial\theta_{[10]}=45\), the map \(P=1-\theta_{[10]}\partial/45\) is a multiplicative equivariant projection onto \(B^*\) with kernel \(\theta_{[10]} A_{[10]}^*\). This follows by the derivation rule and \(\theta_{[10]}^2=0\). It suffices to show \(P(W)\subseteq C^4\).

For a partition \(\lambda\vdash10\), let \(e_\lambda\) be the row symmetrizer times the column antisymmetrizer of the row-filled tableau. Its normalized form is a primitive idempotent. It picks one line from each copy of the Specht representation of shape \(\lambda\) and kills the other types. Set \(E=e_\lambda B^4\), \(L=e_\lambda C^4\), with respective dimensions \(m,l\). The inclusion \(C^*\hookrightarrow B^*\) and the dimensions can be checked before the cup calculation. Forget the eleventh label on \(M_{0,11}\). The fiber is a sphere with ten punctures. Cross-ratio windings involving the forgotten label give all differences of puncture windings on that fiber, spanning its degree one cohomology. Thus Leray–Hirsch gives injectivity and the associated graded has rows \(C^*\) and \(C^*\) tensored with the nine-dimensional standard representation in fiber degree one. The filtration is equivariant, so for each cycle type \(\tau\) the traces satisfy
\[
 B_j=A_j-B_{j-1},\qquad C_j=B_j-(m_1(\tau)-1) C_{j-1},
 \qquad B_{-1}=C_{-1}=0.
\]
The first equality uses the affine-group splitting with the invariant generator \(\theta_{[10]}\). For cycle counts \(m_i(\tau)\), the trace \(A_j\) is \((-1)^j\) times the coefficient of \(q^{10-j}\) in
\[
 \prod_i\prod_{a=0}^{m_i(\tau)-1}
       \left(\sum_{e\mid i}\mu(e)q^{i/e}-ia\right).
\]
Indeed one counts ordered distinct Frobenius orbits of the indicated lengths, with a choice of cyclic start in each orbit. The polynomial is the count of squarefree monic polynomials of that factorization type times the size of its permutation centralizer. The equivariant trace formula identifies its coefficients with the stated characters. Apply Proposition 4.1 to the indicator of the cycle type, which on \(S_{10}\) is a character polynomial by interpolation in the cycle counts. The program takes inner products with the Specht characters by the Murnaghan–Nakayama rule. [Church, Ellenberg and Farb, Proposition 4.1](https://arxiv.org/pdf/1309.6038)

For \(v\in e_\lambda P(W)\) every product of two translates of \(v\) vanishes. Test these products on the following explicit tori. Rank the ten labels from 0 to 9. Fix the first label at the origin and place each following label on a circle of strictly larger radius, with independent angles. An edge restricts to the angle generator of its higher-ranked label. Writing the nine generators as \(t_1,\ldots,t_9\), the restriction of \(\theta_{[10]}\) is \(\sum_{j=1}^9 j t_j\). Mod out by this element. In the resulting exterior algebra on eight generators, restriction of a representative monomial agrees with restriction of its \(P\)-projection. Different rankings of the labels evaluate translates on the same torus after identifying angles by rank. Wedge the two degree-four evaluations and take the coefficient in top degree. On \(E\) this is a quadratic form in the coordinates of \(v\).

These forms define linear equations on \(\operatorname{Sym}^2 E\). Their common kernel contains \(\operatorname{Sym}^2 L\). Indeed \(C^4\) is invariant, and \(H^8(M_{0,10};\mathbb Q)=0\) by the seven punctured-plane fibrations above. The certificate checks, for **every** shape with \(m>0\), that the equations have rank at least
\[
                      \binom{m+1}{2}-\binom{l+1}{2}.
\]
It follows that the kernel equals \(\operatorname{Sym}^2 L\). Therefore \(v\otimes v\) projects to zero in \(\operatorname{Sym}^2(E/L)\), forcing \(v\in L\). This holds in each primitive idempotent. Over \(\mathbb Q\) the translates of its image generate the corresponding isotypic summand of any invariant subspace, whence \(P(W)\subseteq C^4\). This proves (12).

### Lower bound, upper bound, and construction

If \(f:F_{10}\to J_5(X)\) were equivariant, its degree-four rational pullback image would satisfy (12), since the join has dimension four. Equations (11) and \(h^*\theta_{[10]}=0\) give \(h^*f^*=0\) in degree four. Under the free cyclic action in the theorem there is an equivariant map \(X\to[5]\), obtained by labeling each orbit cyclically. Compose \(fh\) with its fivefold join. The result is a cyclically equivariant map \(F_5\to J_5([5])\) with zero rational pullback in degree four. The cyclic transgression proved above requires nonzero mod-five pullback, and the integral join and ordered-space cohomology are free. This contradiction proves the lower bound. In particular it applies to \(X=[10]\). Its six-mode upper bound follows by the stable Sylow argument with digit blocks of minimum sizes \(2,1,5,1\) for \(p=2,3,5,7\), respectively. The equivariant subdivision search at six therefore terminates and its positive-weight loci construct an optimal cover.

For arbitrary \(H\le S_{10}\), first handle \(A_{10}\) and \(S_{10}\) by the parity and global rules. If \(7\nmid |H|\), use (1) on a seven-point block to get genus at least seven. Otherwise \(H\) contains a 7-cycle. If it also contains a product of two disjoint 5-cycles, each \(H\)-orbit has size divisible by five, and one orbit contains the seven moved points. Thus \(H\) is transitive. As in (2), the 7-cycle forces primitivity, and Jordan's theorem then gives \(A_{10}\le H\). For every remaining \(H\), the cyclic group generated by the product of two disjoint 5-cycles acts freely on \(S_{10}/H\), since fixing a coset would put a conjugate in \(H\). The new lower bound gives at least six. In both lower-bound cases every threshold still to test lies in the stable decision range \(9\le2k-3\). Test successively through \(U(10)=9\) and construct the first successful cover as above. This proves the all-subgroup ten-point claim.

### Using two moving disks in larger configurations

For any \(n\), let \(c\in S_n\) have \(r\ge2\) disjoint cycles of length five and fix the other \(n-5r\) labels. If \(c\) acts freely on \(X= S_n/H\), then \(g(n,H)\ge6\). Equivalently, it suffices that \(H\) omit the cycle type of \(c\). In particular, selecting one point of **any multiple of five greater than five** takes at least six modes. This includes \(n=15\), where the primary lower bound is five and (6) does not apply.

The argument works at any odd prime \(p\) for which the opposite-disk map \(h:F_p\to F_{2p}\) annihilates every \(S_{2p}\)-invariant square-zero rational subspace in degree \(d=p-1\). Equations (11) and (12) prove the hypothesis at five. Use \(r\) moving disks of \(p\) labels each and fix any spectators outside. Suppose \(f:F_n\to J_p(X)\) exists. Choose a \(C_p=\langle c\rangle\)-map \(X\to[p]\) by numbering each orbit cyclically. On the product \(F_p^r\) the composite of \(f\) with this join projection gives a cyclically equivariant map to \(J_p([p])\). Pull back an invariant mod-\(p\) class \(y\) transgressing to \(z\ne0\) in \(H^p(C_p;\mathbb F_p)\). Write \(a_i\in H^d(F_p;\mathbb F_p)\) for the pure Künneth component in disk \(i\) of this pullback. Each \(a_i\) is cyclically invariant because the decomposition is invariant. By the intermediate-row freeness and norm-transfer argument of (10), the components satisfy
\[
             \sum_{i=1}^r d_p(a_i)=z.                           \tag{13}
\]
There is no requirement on how permuting disks acts on the chosen map \(X\to[p]\).

Fix two of the disks \(i,j\). Holding all other labels still gives a restriction of \(f\) along \(F_{2p}\to F_n\), with the \(2p\) selected points in a disk disjoint from the fixed points. This restriction is equivariant under the full \(S_{2p}\) on those labels. Its rational pullback in degree \(d\) therefore has invariant square-zero image. Composing with \(h\) kills the whole image. One can instead place the two copies directly into disks \(i,j\) in the original product: both composites have the same pullback on the edge generators, since only within-copy differences contribute and their signs are opposite. Integral cohomology of \(F_p\) is torsion free, and the integral top cohomology of the join surjects onto its mod-\(p\) cohomology. Thus this two-disk evaluation also kills the mod-\(p\) pullback of \(y\).

To read this zero in (13), first set the factors other than \(i,j\) constant. On cohomology this retains exactly the two pure components and the mixed components supported on those two factors. The projection to these Künneth summands respects the cyclic action, regardless of the chosen fixed configurations. Each invariant mixed component is a norm. The opposite diagonal into the two retained factors uses the identity and complex conjugation, both commuting with cyclic relabeling. Thus the mixed components still map to norms. By naturality, complex conjugation induces the identity on the base group containing \(d_p(a_j)\). Transgressing the zero evaluation gives
\[
                        d_p(a_i)+d_p(a_j)=0
                        \qquad(i\ne j).                          \tag{14}
\]
For \(r=2\), (14) immediately contradicts (13). For \(r\ge3\), the equations on any three indices force all three transgressions to vanish since \(2\) is invertible modulo \(p\). This again contradicts (13). Hence no \(p\)-mode map exists.

### The criterion at twice an odd prime

For \(n=2p\) and \(d=p-1\), the same opposite-disk construction kills both \(\theta_{[n]}A^{d-1}\) and the pullback of \(H^d(M_{0,n})\). The cross-ratio argument now lands in \(H^d(M_{0,p+1})=0\). Consequently, if the inclusion (12) in these degrees holds for every square-zero invariant subspace, it excludes \(p\) modes for every fiber on which a product of two \(p\)-cycles acts freely. For \(p\ge5\) this would suffice to decide **every** subgroup at that \(n\). Choose a prime \(q\) strictly between \(p\) and \(2p\) by Bertrand's theorem. If \(q\nmid|H|\), (1) already reaches the stable threshold \(p+1\). If \(H\) contains both a \(q\)-cycle and a product of two \(p\)-cycles, all its orbits have sizes divisible by \(p\) and one is larger than \(p\). It is transitive, a case covered by the group-theoretic reduction above. In the other case with \(q\mid|H|\), the cyclic exclusion reaches \(p+1\). This deduction uses (12) at the specific degree in question. The ten-point computation verifies that hypothesis for \(p=5\).

For the one-point fiber alone a smaller representation test suffices. Write \(V_m=\widetilde H^0([m])\), functions modulo constants. It suffices to prove the indicated containment on the image of
\[
                  \Lambda^{p-1}V_{2p}\otimes V_{2p}
                    \ \longrightarrow\ V_{2p}^{\otimes p},
\]
where the first \(p-1\) factors are antisymmetrized. To verify this reduction, work first over \(\mathbb F_p\) on the regular cyclic set \([p]\). The module \(V_p\) is the group algebra modulo the norm of a basis vector, a single Jordan block of size \(p-1\). Its odd tensor power \(V_p^{\otimes p}\) is a direct sum of one such block and free blocks. Indeed tensoring \(0\to\mathbb F_p\to\mathbb F_p[C_p]\to V_p\to0\) by a module with diagonal action gives a free middle term. Successive tensorings interchange the stable classes of the trivial module and \(V_p\), by comparison with the augmentation sequence whose kernel is also a block of size \(p-1\) and by Schanuel's lemma. As \((p-1)!\) is invertible, antisymmetrizing splits off \(\Lambda^{p-1}V_p\otimes V_p\), a copy of \(V_p\) on the cyclic group. Uniqueness of Jordan block sizes makes its complement free. In that complement all cyclic invariants are norms and survive the spectral sequence by transfer. The nonzero transgression can thus be taken entirely in the alternating summand. Folding the two disks commutes with antisymmetrization. All the alternating tensors modulo \(p\) lift from the integral alternating image, so vanishing of its rational pullback again contradicts transgression.

### Reproducing the rank certificate

Run the following block with Python 3 and NumPy using 64-bit integers. It constructs the dimensions \(m,l\), finds \(m\) independent Young projections of four-edge monomials by evaluations on ranked tori, and certifies the required ranks modulo 101. Independence and rank lower bounds over the rationals follow from nonzero minors modulo 101. The finite seed limits only control the search for witnesses. A failed search raises an assertion and cannot certify a rank.

The four edges are sorted with exterior signs. The formula in \(\mathrm{column}\) is their zero-based lexicographic index. The quotient matrix evaluates \(9t_9=-\sum_{j<9}j t_j\), multiplying the entire degree-four evaluation by 9. Repeated angle generators give zero. The complementary four-subset and its orientation compute the wedge pairing. The upper triangle of the symmetrized matrix represents the corresponding symmetric bilinear form in odd characteristic. All products preceding modular reduction fit in signed 64-bit integers. The only random choices choose edge monomials or label permutations, with fixed seeds. Every claimed lower bound is checked by elimination.

```python
from itertools import combinations, permutations, product
from math import comb, factorial, prod
from collections import Counter
from functools import lru_cache
from random import Random
import numpy as np

# Default: degree four on ten sites. Pass 9 for degree three on nine sites.
import sys
n = int(sys.argv[1]) if len(sys.argv)>1 else 10
assert n in (9,10)
d = n-6
prime = 101
edges = list(combinations(range(n), 2))
left, right = np.array(edges).T
edge_id = np.zeros((n, n), dtype=np.uint8)
for i, (u, v) in enumerate(edges):
    edge_id[u,v] = edge_id[v,u] = i
words = np.array(list(combinations(range(len(edges)), d)))
binoms = np.array([[comb(len(edges)-1-i, d-j) for i in range(len(edges))] for j in range(d)])
def parity(seq):
    return (-1)**sum(int(i > j) for i, j in combinations(seq, 2))
def group(blocks):
    rows = []
    for images in product(*(permutations(block) for block in blocks)):
        g = list(range(n))
        for block, image in zip(blocks, images):
            for i, j in zip(block, image):
                g[i] = j
        rows.append(g)
    return np.array(rows,dtype=np.uint8)
def young(shape):
    rows = []
    for j, size in enumerate(shape):
        start = sum(shape[:j])
        rows.append(range(start, start+size))
    cols = [[r[j] for r in rows if j < len(r)] for j in range(shape[0])]
    R, C = group(rows), group(cols)
    G = R[:,C].reshape(-1,n)
    return edge_id[G[:,left], G[:,right]], np.tile([parity(c) for c in C],len(R))
def orient(a):
    s = np.ones(len(a), dtype=int)
    for i,j in combinations(range(d),2):
        s[a[:,i] > a[:,j]] *= -1
    return s, np.sort(a,axis=1)
def column(op, signs, seed):
    s, a = orient(op[:,seed])
    index = len(words)-1-sum(binoms[j,a[:,j]] for j in range(d))
    v = np.zeros(len(words),dtype=int)
    np.add.at(v,index,signs*s)
    nz = np.flatnonzero(v % prime)
    return nz, v[nz] % prime

def mask(t):
    return sum(1 << j for j in t)
masks = [mask(t) for t in combinations(range(n-2),d)]
quot = np.zeros(((1<<(n-1)),len(masks)),dtype=int)
for t in combinations(range(n-1),d):
    if n-2 not in t:
        quot[mask(t),masks.index(mask(t))] = n-1
    else:
        for j in range(n-2):
            if j not in t:
                v = t[:-1]+(j,)
                quot[mask(t),masks.index(mask(v))] = -(j+1)*parity(v)
fullmask = (1<<(2*d))-1
on_face = [v for v in masks if v<=fullmask]
face_columns = [masks.index(v) for v in on_face]
dual = [masks.index(fullmask ^ v) for v in on_face]
sgn = np.array([parity(tuple(j for j in range(2*d) if v>>j&1) +
                       tuple(j for j in range(2*d) if not v>>j&1)) for v in on_face])

def insert(basis, v):
    v = v.copy() % prime
    for j, row in sorted(basis.items()):
        v = (v-v[j]*row) % prime
    nz = np.flatnonzero(v)
    if len(nz):
        j = int(nz[0])
        basis[j] = v*pow(int(v[j]),-1,prime) % prime


def evaluate(order, w, polys):
    t = (np.maximum(order[left],order[right])-1)[w]
    s, t = orient(t)
    key = np.minimum((1 << t).sum(axis=1),((1<<(n-1))-1))
    s[np.any(t[:,1:] == t[:,:-1],axis=1)] = 0
    vectors = []
    for ix,c in polys:
        coeff = np.zeros((1<<(n-1)),dtype=int)
        np.add.at(coeff,key[ix],s[ix]*c)
        vectors.append(coeff @ quot % prime)
    return np.stack(vectors)

def check(shape, m, l):
    op, signs = young(shape)
    rng = Random(715)
    flags = [np.array(rng.sample(range(n),n)) for _ in range(7)]
    basis, polys = {}, []
    for trial in range(2500):
        seed = tuple(sorted(rng.sample(range(len(edges)),d)))
        nz,c = column(op,signs,seed)
        if not len(nz):
            continue
        local = [(np.arange(len(nz)),c)]
        v = np.concatenate([evaluate(g,words[nz],local)[0] for g in flags])
        old = len(basis)
        insert(basis,v)
        if len(basis) > old:
            polys.append((nz,c))
        if len(basis) == m:
            break
    assert len(polys) == m
    keep = np.unique(np.concatenate([ix for ix,c in polys]))
    w = words[keep]
    polys = [(np.searchsorted(keep,ix),c) for ix,c in polys]
    rng = Random(23)
    evaluated, quadratic = [], {}
    target = (m*(m+1)-l*(l+1))//2
    for trial in range(150):
        v = evaluate(np.array(rng.sample(range(n),n)),w,polys)
        for u in [*evaluated,v]:
            form = (v[:,dual]*sgn) @ u[:,face_columns].T
            insert(quadratic,(form+form.T)[np.triu_indices(m)])
        evaluated.append(v)
        if len(quadratic) == target:
            return target
    raise AssertionError((shape,len(quadratic),target))

def partitions(n, maximum=10):
    if not n:
        yield ()
    for i in range(min(n,maximum),0,-1):
        for rest in partitions(n-i,i):
            yield (i,)+rest

@lru_cache(None)
def character(shape, cycles):
    if not cycles:
        return int(not shape)
    beta = tuple(x+len(shape)-1-i for i,x in enumerate(shape))
    total = 0
    for i, start in enumerate(beta):
        end = start-cycles[0]
        if end < 0 or end in beta:
            continue
        new = sorted(beta[:i]+beta[i+1:]+(end,),reverse=True)
        smaller = [x-len(new)+1+j for j,x in enumerate(new)]
        total += (-1)**(new.index(end)-i)*character(
            tuple(x for x in smaller if x),cycles[1:])
    return total

def divisors(n):
    return [i for i in range(1,n+1) if not n%i]
def mobius(n):
    return 1 if n==1 else -sum(mobius(i) for i in divisors(n)[:-1])
def traces(cycles):
    counts = Counter(cycles)
    polynomial = {0:1}
    for i,m in counts.items():
        terms = {i//e:mobius(e) for e in divisors(i)}
        for j in range(m):
            terms[0] = -i*j
            nxt = Counter()
            for a,x in polynomial.items():
                for b,y in terms.items():
                    nxt[a+b] += x*y
            polynomial = nxt
    size = factorial(n)//prod(i**m*factorial(m) for i,m in counts.items())
    B = C = 0
    for j in range(d+1):
        B = (-1)**j*polynomial.get(n-j,0)-B
        C = B-(counts[1]-1)*C
    return size,B,C

data = {t:traces(t) for t in partitions(n)}
ranks = []
for shape in partitions(n):
    mult = [sum(size*character(shape,t)*v[j] for t,(size,*v) in data.items())
            for j in range(2)]
    assert all(x % factorial(n) == 0 for x in mult)
    m,l = (x//factorial(n) for x in mult)
    assert 0 <= l <= m
    if m:
        ranks.append(check(shape,m,l if n==10 else 0))
print(len(ranks),sum(ranks))
```

The default run returns (27, 729), the number of shapes checked and the sum of the certified quadratic ranks. The nine-site run below uses the same verifier.

### A top-dimensional detector at every prime power

Let \(q=p^a\ge2\), \(D=q-1\), and \(P\) be a Sylow \(p\)-subgroup of \(S_q\). Every \(P\)-map
\[
                          F_q\longrightarrow J_q([q])
\]
induces a nonzero map on ordinary degree-\(D\) cohomology over \(\mathbb F_p\), hence also over \(\mathbb Q\). This statement does not require the intermediate cohomology of \(F_q\) to be free on restriction to a cyclic subgroup.

**Proof.** The reduced real permutation representation of \(S_q\) gives a rank-\(D\) bundle on \(F_q/S_q\), oriented in the sign local system. Its Euler class modulo \(p\) is nonzero. Indeed the section taking the vector of real parts minus their mean has as its transverse zero locus the unique codimension-\(D\) cell on which all real parts coincide. Its signed top-cell value is a unit. The codimension-\((D-1)\) incidence coefficients into that cell have absolute values \(\binom qj\), \(1\le j<q\), all divisible by \(p\). This is the sign-coefficient cell computation used above. Pullback to \(F_q/P\) preserves nonvanishing, since transfer back multiplies by the prime-to-\(p\) index. [Vassiliev, Theorem 2.5.1 and §§3.3–3.5](https://math.uchicago.edu/~shmuel/AAT-readings/Data%20Analysis%20/Vassilliev.cohomology%20of%20braid%20group.pdf)

Work with the free \(D\)-dimensional model \(K_q\) and a simplicial representative of the putative map \(f\) after subdivision. Write \(Y=J_q([q])\). On \(Y\) send a vertex bearing label \(j\) to \(e_j-\frac1q\mathbf 1\) in the **real** representation, extending linearly. This section of the associated representation bundle over \(K_q/P\), via \(f\), is nonzero on the \((D-1)\)-skeleton. On each oriented \(D\)-simplex its local Euler obstruction is zero unless all \(q\) labels occur, and otherwise is the sign of the oriented affine simplex, since its interior contains zero with local degree \(+1\) or \(-1\). Thus the mod-\(p\) Euler cocycle is the composite \(\phi f_D\), where the equivariant cochain \(\phi\) on \(Y\) is supported on top simplices with distinct labels. The division by \(q\) here describes the real barycenter only.

The span \(L\) over \(\mathbb F_p\) of these oriented simplices is a direct summand of \(C_D(Y;\mathbb F_p)\) as a permutation module. Its generators have trivial stabilizer under \(P\), since all labels occur and the join factors are numbered. Hence \(L\) is free over \(\mathbb F_p[P]\). It is also injective: the regular module of a finite group over a field is isomorphic to the coinduced module of the field, for which extension of homomorphisms reduces to extension of linear maps of vector spaces.

Suppose the ordinary map on top homology were zero. The target has no \((D+1)\)-chains, so \(f_D\) sends every \(D\)-cycle to zero as a chain. Its composite with the equivariant projection to \(L\) consequently factors through \(\partial C_D(K_q)\). By injectivity of \(L\), the resulting map on boundaries extends to \(C_{D-1}(K_q)\). Composing the extension with \(\phi|_L\) expresses \(\phi f_D\) as an equivariant coboundary, contradicting the nonzero Euler class. Duality over the field gives the ordinary cohomology assertion. The integral forest basis on the source and the wedge-of-spheres cohomology of the join justify the rational consequence. \(\square\)

In particular (3) returns \(q+1\) for the single-point assignment at **every** prime power \(q\ge2\): the genus is \(q\) and an ordinarily null \(q\)-mode map would contradict the detector. Thus the one-mode ambiguity of that algorithm occurs in an infinite family even at nonprime degrees.

There is also a strict lower bound at larger sizes. For odd \(p\), let \(q=p^a\) and \(n=rq\) with \(r\ge4\). Then
\[
                              g(n,S_{n-1})\ge q+1 .              \tag{15}
\]
Use \(P\) on the \(q\) centers, acting in parallel on the \(r\) labels over each. Orient one representative of each \(P\)-orbit of unordered center pairs and transport the orientation. This is well-defined since an odd-order group cannot interchange the endpoints of a stabilized pair. For center \(i\), form \(v_i(z)\) by multiplying the \((-r^2)\)-th powers of the unit edge directions with initial endpoint \(i\). The \(v_i\) transform equivariantly, and their winding classes sum to \(-r^2\theta_{[q]}\), since every edge occurs once. The rotating pair of offsets and \(r-2\) fixed offsets used above now give a \(P\)-map \(h:F_q\to F_n\) with \(h^*\theta_{[n]}=0\). If \(f\) used \(q\) modes, (7) with \(n\ge4q\) would put all its ordinary top pullbacks in the ideal generated by \(\theta_{[n]}\). Folding the labels to the centers after \(fh\) contradicts the prime-power detector. The same conclusion holds for any assignment fiber admitting a \(P\)-map to the centers on restriction to this parallel action, a finite stabilizer test. For example, selecting one of 36 points requires at least ten modes, whereas the primary lower bound is nine. More generally the improvement is strict at \(n=4q\) for every odd prime power \(q>4\).

### Products of prime-power blocks

Here is a top-dimensional version of (1). Fix one prime \(p\), let \(q_i=p^{a_i}\ge2\) for \(1\le i\le b\), and let \(P=\prod_i P_i\) act coordinatewise on \(K=\prod_i F_{q_i}\), with \(P_i\) a Sylow subgroup of \(S_{q_i}\). Put \(D=\sum_i(q_i-1)\). Let \(X\) be a finite \(P\)-set admitting a \(P\)-map \(\lambda_i:X\to[q_i]\) for each \(i\), where the other factors act trivially on \([q_i]\). Then every \(P\)-map
\[
                         K\longrightarrow J_{D+1}(X)
\]
induces a nonzero homomorphism on ordinary degree-\(D\) cohomology both modulo \(p\) and rationally.

**Proof.** Replace each source factor by its finite free configuration model. The product of the mod-\(p\) Euler classes used in the preceding proof is nonzero on \(K/P\), by the field Künneth isomorphism with the external tensor product of the sign systems. Denote the target by \(Y\). A vertex of \(Y\) carries a label \(x\) and a join-factor number. In the reduced real permutation representation of block \(i\), assign to it the centered vector for \(\lambda_i(x)\) and extend affinely. On a simplex of dimension \(q_i-1\), its Euler cochain \(c_i\) is supported where the \(q_i\) projected labels are distinct, with value the corresponding orientation sign. These values define an equivariant cocycle in that degree on the whole target. Indeed, on the boundary of a simplex one degree higher the signed face contributions cancel: either a label is missing, or exactly one label is repeated and its two possible omissions have opposite oriented contributions. Pullback along a simplicial representative of the map gives the Euler class of block \(i\) on the quotient, by the section obstruction on the \((q_i-1)\)-skeleton.

Order target vertices on each simplex by join-factor number. The simplicial cup product \(c_1\smile\cdots\smile c_b\) evaluates on a top simplex by using consecutive faces of dimensions \(q_i-1\), adjacent faces sharing an endpoint. For naturality on a subdivided source, order the vertices of each simplex first by their image's join-factor number, breaking ties by barycentric subdivision depth on a barycentric source. Equal factor numbers within an image simplex already mean equal image vertices. These compatible orders are \(P\)-invariant. The cup product therefore pulls back on the quotient to the nonzero external Euler product above. Its support consists only of simplices with trivial stabilizer: fixing a simplex fixes each numbered vertex, and all labels of each block occur on its designated face. Thus the span of its support is a free, injective summand of \(C_D(Y;\mathbb F_p)\). If the ordinary homology map were zero, the projection of the top chain map to that summand would factor through the source boundaries. The extension argument of the preceding proof would make the Euler product an equivariant coboundary. This proves nonvanishing modulo \(p\). Integral cohomology of the product configuration space is torsion free by Künneth and the forest bases, and the target's top integral cohomology surjects onto its mod-\(p\) cohomology, giving rational nonvanishing. \(\square\)

Under the hypotheses of (1), each \(P\)-stabilizer \(P_x\) fixes a label in every block. Indeed it preserves an orbit of the conjugate stabilizer \(L_x\) of size prime to \(p\). This gives all the maps \(\lambda_i\) by choosing images on orbit representatives. Embed the configurations in disjoint disks with the remaining sites fixed. If the lower bound \(D+1\) of (1) equals the genus, the theorem shows that **every optimal map has nonzero ordinary top pullback**. In particular, for every full ordering with \(n\ge2\), algorithm (3) returns exactly \(U(n)+1\), one more than the optimum. To see this, use the nonsingleton digit blocks of a prime attaining the minimum in \(U(n)\). The fiber is free, so all the label maps exist, and \(D+1=U(n)\). The inclusion of the optimal join in the next join has an ordinary cone contraction, which attains the algorithm's threshold.

For another application, act on the \(n\) labels by **two** copies of each block, with any remaining labels fixed. Suppose \(D\ge2\), \(n\ge4(D+1)\), and each stabilizer on \(X=S_n/H\) for this action fixes a label in each block. Then \(g(n,H)\ge D+2\). In disjoint disks embed one orientation-preserving and one orientation-reversing copy of each configuration, giving a \(P\)-map \(h:K\to F_n\). Edges in corresponding copies have opposite winding classes and edges between disks have zero winding, so \(h^*\theta_{[n]}=0\). By (7) the top image of any \((D+1)\)-mode map would pull back to zero along \(h\). The product detector gives the contradiction. This argument permits \(p=2\) and arbitrarily many independent blocks.

## A finite set of possible degrees for each fixed mode count

Write \(h(m)=g(m,S_{m-1})\) for choosing one point, with \(h(1)=1\), and let \(M(m)\) be the largest prime power dividing \(m\), with \(M(1)=1\). Suppose \(H\) preserves an \(r\)-element subset with \(1\le r\le n/2\). Then
\[
 \begin{split}
 g(n,H)&\ge q
       \quad\text{whenever }q=p^a\le n,\quad n\bmod q<r\bmod p,\\
 g(n,H)&>r,\\
 h(n-j)&\le g(n,H)\max_{r-j\le t\le r}h(t)
       \quad (0\le j<r).                                      \tag{16}
 \end{split}
\]

For the first assertion, realize \(n=bq+s\) as \(b\) copies of the \(q\) moving labels and \(s\) fixed spectators, where \(s=n\bmod q\). Placing the copies in separate disks gives a map from \(F_q\) equivariant for the diagonal action of a Sylow \(p\)-subgroup \(P\) of \(S_q\). The coset fiber maps to the \(r\)-subsets. In any such subset the number of selected moving labels is between \(r-s\) and \(r\), so under the displayed condition it is prime to \(p\). The stabilizer in \(P\) of the subset permutes those selected moving labels and has a fixed one, since all nontrivial orbits have cardinality divisible by \(p\). Its center is a fixed label of \([q]\). Choosing one such center at each orbit representative therefore gives a \(P\)-map from the \(r\)-subset fiber to \([q]\). Fewer than \(q\) modes would now give a \(P\)-map \(F_q\to J_{q-1}([q])\). Its inclusion in \(J_q([q])\) has an ordinary cone contraction, contradicting the prime-power detector above (or equivalently the restricted Euler class).

The \(r\) consecutive integers \(n-r+1,\ldots,n\) all exceed \(r\). By the Sylvester–Schur theorem one has a prime divisor \(p>r\). For \(r=1\) any prime divisor of \(n\) works. Then \(n\bmod p<r=r\bmod p\), and the first bound gives \(g(n,H)\ge p>r\). [Erdős, *On prime factors of consecutive integers*](https://combinatorica.hu/~p_erdos/1955-04.pdf)

For the last assertion of (16), vary \(n-j\) points inside a disk and add \(j\) fixed points outside. Each mode for \(H\) selects an unordered \(r\)-subset on this input. The number \(t\) of selected moving points is locally constant and lies between \(r-j\) and \(r\). On each open piece with a given \(t\), apply the \(h(t)\) one-point rules to that selected configuration. For a fixed rule number take the union of its domains across the disjoint pieces, allowing empty domains. The selected point is continuous on this union. This gives the stated number of one-point rules for \(n-j\) points, identifying the disk with the plane.

In particular, let \(k\ge2\). If an intransitive \(H\) has genus at most \(k\), take an orbit of size \(r\le n/2\). Then \(r<k\). For every \(0\le j<r\), all prime divisors of \(n-j\) are at most \(k\), since any larger prime would give \(n\bmod p\le j<r\) in (16). Also \(M(n-j)\le kr\), by (16), \(M(t)\le h(t)\), and \(h(t)\le t\). For \(j=0\), the stronger bound \(p^{v_p(n)}\le k\) holds whenever \(p\mid n\) and \(p\nmid r\), by the first assertion. In particular all such \(n\) divide the explicit integer
\[
                       \prod_{p\le k}p^{\lfloor\log_p(k(k-1))\rfloor}.
\]
For transitive \(H\) with \(A_n\nleq H\) and \(n\ge17\), the earlier prime-cycle reduction gives \(g(n,H)\ge\lceil(n+2)/2\rceil\), hence \(n\le2k-2\). Thus apart from \(S_n,A_n\) there are effectively only finitely many candidate inputs with genus at most a specified \(k\). The divisibility bound alone leaves the decisions on the finite candidate list to be proved.

For instance, no intransitive subgroup in degree \(n\ge5\) has genus at most three. An orbit of size \(r=1\) would require \(M(n)\le3\), hence \(n\mid6\); the exact six-point one-root value is four. For \(r=2\), both \(n-1,n\) must have prime factors at most three and largest prime power divisor at most six. They belong to \(\{1,2,3,4,6,12\}\). There are no consecutive entries ending at \(n\ge5\). Larger \(r\) already forces four modes. This gives a uniform negative threshold decision even where the individual genus is unknown.

### The four-point formula and the three-mode threshold

For four points the exact value is one for \(S_4\), two for \(A_4\), four if \(H\) fixes a label, and three otherwise. The nontrivial upper bound is
\[
                         g(4,\langle(12)(34)\rangle)=3.          \tag{17}
\]
Indeed every subgroup on four letters without a fixed point contains a double transposition. In the intransitive case it acts on two pairs, with both projections onto \(C_2\) surjective, and contains their simultaneous flip. In the transitive case its order is a multiple of four. A Sylow 2-subgroup either contains a 4-cycle, whose square works, or contains a Klein four group, which includes a double transposition (commuting distinct transpositions are disjoint). Monotonicity now gives the upper bound. A point fixed by \(H\) gives the four-point one-root lower bound. The two-mode classification in §3 of the companion analysis gives the lower bound of three whenever \(A_4\nleq H\).

Here are the integral obstruction and a reproducible modular calculation for (17). Use \(G=S_4\), \(Z=\langle(12)(34)\rangle\), \(X=G/Z\), and \(I=\ker(\mathbb Z[X]\to\mathbb Z)\). The obstruction to three modes is \(b_X^3\in H^3(B_4;I^{\otimes3})\), the three successive augmentation connecting maps applied to 1, as in (1). It is the only obstruction because the join is simply connected and the base has a three-dimensional model. Restriction to \(F_4\) kills this class, so it is torsion. Every torsion class in this group is killed by 24: the cover has degree 24 and its degree-three integral cohomology with these now constant coefficients is free. Consequently it is enough to check that an integral cocycle for the obstruction is a coboundary modulo 8 and modulo 3. Indeed these checks put the class in \(24H^3\) by the coefficient exact sequences and coprimality, and a torsion element of \(24H^3\) is zero.

The following matrix instructions specify that check. Index the 12 cosets by their lexicographically least permutations in one-line notation, in increasing order. Let \(*\) be the last coset. Write \(u_i=e_i-e_*\), \(u_*=0\); use all other \(u_i\) as the basis of \(I\). For \(w\in S_4\) the matrix \(A_w\) has column \(i\) equal to \(u_{wi}-u_{w*}\). For a set \(J\subseteq\{1,2,3\}\) of adjacent-generator indices use the Salvetti boundary terms \((L,w,e)\) defined as follows. Omit the element of \(J\) at zero-based position \(a\) in increasing order to obtain \(L\). Use every \(w\in\langle(j,j+1):j\in J\rangle\) with \(w(t)<w(t+1)\) for \(t\in L\), with sign \(e=(-1)^a\operatorname{sgn}(w)\). These are the signed minimal parabolic representatives in the cellular differential, with the indicated choice of cell orientations. [De Concini, Procesi and Salvetti, §5](https://ems.press/content/serial-article-files/43019)

Start with \(b_{\varnothing}=1\). In increasing order of \(k=|J|\le3\) set \(b_J=\sum e\,u_{w*}\otimes A_w^{\otimes(k-1)}b_L\) for \(k>0\), summing those boundary terms. This is the differential of the lift \(e_*\otimes b_L\) at each connecting map; its augmentation part vanishes by the cocycle equation. Put \(b=b_{\{1,2,3\}}\). The matrix \(M\) of the last coboundary has three column blocks in lexicographic order of \(L\) of size two. Each is \(\sum_w e A_w^{\otimes3}\) using the boundary of the full set. Thus \(M\) has 1,331 rows and 3,993 columns. To reproduce the modular reductions use this pseudocode on \([M\mid b]\), first with \((p,m)=(2,8)\) and then with \((3,3)\).

```text
while m > 1:
    reduce every entry to the interval [0,m)
    scan coefficient columns left to right, using rows below the pivots so far
    if a column contains an entry prime to p in those rows:
        move its first such row to the next pivot position
        subtract multiples of that row modulo m to clear its column below
    record the number of pivot rows
    discard the pivot rows (their variables can be solved by back substitution)
    check every remaining entry, including the right-hand side, is divisible by p
    divide the remaining matrix and m by p
```

The pivot counts are \((991,14,0)\) at two, and \((1005)\) at three. The right-hand-side checks pass in every round, proving the required congruences. Dropping the pivot variables is optional because their columns are zero in the remaining rows. The positive decision constructs sections by simplicial enumeration as above.

For the threshold of three modes the only degrees \(n\ge5\) still requiring attention are five and six. Indeed all intransitive inputs there and in higher degrees require at least four by (16). For transitive inputs outside \(A_n,S_n\), the earlier prime-cycle argument gives at least four for \(n=7,8\) and every \(n\ge10\). At nine, divisibility by five would force primitivity; a 5-cycle fixes four letters and Jordan's theorem gives \(A_9\). Otherwise a moving block of five gives the lower bound five. At six, the order must be divisible by five to avoid the same block bound. The only transitive groups of degree six with order divisible by five and index greater than two are the transitive \(A_5,S_5\), of orders 60 and 120. This last finite enumeration can be reproduced without a transitive-group library by taking conjugacy classes of all subgroups of \(S_6\):

```gap
G := SymmetricGroup(6);;
hs := List(ConjugacyClassesSubgroups(G), Representative);;
Print(SortedList(List(Filtered(hs, h -> IsTransitive(h,[1..6])
    and Size(h) mod 5 = 0 and Index(G,h)>2), Size)));
```

Both six-point exceptions have genus between three and four. Here is the four-mode construction for the smaller subgroup, which also works for the larger one by containment (use the index-two alternating subgroup in the transitive \(S_5\); it is transitive since its orbits would otherwise be two triples and its order is divisible by five). The transitive \(A_5\) has double transpositions and products of disjoint 3-cycles: its involutions are even, and a single 3-cycle in this primitive group would force \(A_6\) by Jordan. A 5-cycle fixes a coset in \(X=S_6/A_5\) on restriction to a Sylow 5-subgroup.

For a Sylow 2-subgroup, use the action on blocks of four and two. Combine the three-mode map (17) on the first block with two modes for ordering the second. The fiber product of these choices maps to \(X\) by choosing a coset fixed by the double transposition on the first block. The product of an \(a\)-mode and a \(b\)-mode map needs at most \(a+b-1\) modes: take the barycentric subdivision of the product cell structure on the two joins, color a cell by dimension, and at its barycenter use one label from each face, selected by its least occupied factor. Dimensions strictly increase in each chain of faces. Thus four modes suffice for this Sylow subgroup.

For a Sylow 3-subgroup use \(E=C_3\times C_3\) on two triples. Each of the two diagonal lines \(K_\pm=\{(s,\pm s)\}\) fixes a coset of \(X\), since their generators are products of disjoint 3-cycles. Over \((F_3/C_3)^2\), let \(u_i\) be the first Chern class of the standard character of the \(i\)-th cyclic factor. The complex two-plane representation with characters \((s,t)\mapsto s+t,s-t\) (writing character exponents additively) has Euler class
\[
                        (u_1+u_2)(u_1-u_2)=0 .
\]
Each square vanishes by the two-dimensional model for the corresponding factor. The real rank is four and the base has dimension four, so this is the only obstruction to a unit section. It gives an \(E\)-map \(F_3^2\to S^3\) into this representation sphere. On each of its two coordinate circles triangulate with an invariant regular triangle; the sphere is the join of the circles. Every face stabilizer is contained in one of \(K_\pm\) and fixes a coset. Coloring its barycentric subdivision by face dimension therefore produces an \(E\)-map to \(J_4(X)\). Forgetting crossing constraints gives the initial \(F_6\to F_3^2\). The stable Sylow lemma at \(n=6,k=4\) now gives four global modes. This leaves a genuine three-versus-four decision for the two transitive six-point covers. At five the finite decision of §9 of the companion analysis applies.

In particular, all six-point subgroups other than those two have an exact decision: for the intransitive ones the lower bound four reaches the stable range, and for the remaining transitive ones the preceding classification applies.

In fact the six-point values away from those two exceptions have a closed formula. If \(5\nmid |H|\), a single block of five gives five modes as a lower bound. If \(3\nmid |H|\), the two blocks of three in (1) give the same lower bound. Both equal \(U(6)=5\). Among the subgroup classes in the displayed GAP enumeration, filtering by \(15\mid |H|\) gives exactly the point-stabilizing and transitive copies of each of \(A_5,S_5\), and \(A_6,S_6\). The two point-stabilizing copies both have genus four. For the smaller one choose a point and a parity of ordering; the product of these fibers is \(S_6/A_5\), since the stabilizer of a point contains odd permutations. On each Sylow subgroup choose a point from a smallest orbit. For the 2-subgroup the orbit of size two takes two modes; adding the two-mode parity choice takes at most three by the product construction above. For the 3-subgroup an orbit of three takes three modes by restriction to \(F_3\) and parity is constant. The 5-subgroup fixes both choices. The stable lemma gives four global modes, and the one-root lower bound gives equality. The values for \(A_6,S_6\) are the sign and trivial controls.

There is also an exact algorithm for all subgroups on seven or eight points. At seven an intransitive orbit has size prime to seven, giving the full seven. At eight an odd orbit gives eight by (16); for an orbit of even size at most four, the seven-block bound gives seven. All these bounds reach the stable range, and the transitive cases were settled above.

For a four-mode budget the only possible exceptions to (,g(n,H)>4,) at (nge7), apart from (S_n,A_n), are the one-root subgroup (S_{11}) and its alternating subgroup (A_{11}) fixing the same point at (n=12). To see this, the transitive lower bounds just given are at least five in every degree (nge7). For an intransitive input (16) allows an orbit of size (r=1,2,3). For (r=2) both (n-1,n) must divide 24: only the primes two and three occur, with prime powers at most eight. No two divisors of 24 are consecutive with larger member at least seven. For (r=3) each of (n-2,n-1,n) divides 72 by the prime-power cap of twelve. The positive divisors of 72 have no run of three ending at seven or higher. For (r=1) the prime-power cap of four gives (nmid12), hence (n=12). Both 7 and 11 must divide (|H|), since omitting either gives a block lower bound exceeding four. On the eleven remaining labels the 11-cycle gives transitivity and primitivity, and the 7-cycle fixes four labels, so Jordan gives (A_{11}le Hle S_{11}). This confines the unresolved four-mode decision in all degrees above six to these two subgroups.

## Fourteen points and the seven-point obstruction

Choosing one of fourteen points requires **eight** modes. Consequently there is an exact decision for **every** subgroup on fourteen points. More generally, choosing one point of \(7r\) requires at least eight modes for every \(r\ge2\), including 21.

Here is the cohomology calculation used in the proof. In \(A=H^*(F_{14};\mathbb Q)\) put \(B=\ker\partial\) and let \(C\) be the pullback from \(M_{0,14}\), as in the ten-point proof. Suppose \(W\subseteq A^6\) is \(S_{14}\)-invariant and all products of two elements of \(W\) vanish. On every isotypic component of \(W\) indexed by a hook or by a partition of the form \((a,2,1^b)\), one has
\[
                          W_\lambda\subseteq\theta A^5+C^6.       \tag{18}
\]
A hook here means \((a,1^b)\), including \((14)\). The table contains all types in the assertion having positive multiplicity in \(B^6\). The columns \(m,l\) are their multiplicities in \(B^6,C^6\), respectively. The last column is the rank certified below.

| \(\lambda\) | Sum of contents | \(m\) | \(l\) | Quadratic rank |
|---|---:|---:|---:|---:|
| \((13,1)\) | 77 | 1 | 0 | 1 |
| \((12,2)\) | 65 | 5 | 0 | 15 |
| \((12,1^2)\) | 63 | 6 | 1 | 20 |
| \((11,2,1)\) | 52 | 28 | 3 | 400 |
| \((11,1^3)\) | 49 | 14 | 2 | 102 |
| \((10,2,1^2)\) | 39 | 65 | 10 | 2,090 |
| \((10,1^4)\) | 35 | 20 | 2 | 207 |
| \((9,2,1^3)\) | 26 | 80 | 14 | 3,135 |
| \((9,1^5)\) | 21 | 21 | 4 | 221 |
| \((8,2,1^4)\) | 13 | 56 | 13 | 1,505 |
| \((8,1^6)\) | 7 | 11 | 4 | 56 |
| \((7,2,1^5)\) | 0 | 19 | 7 | 162 |

**Deduction of the genus.** Folding two copies of seven labels into seven centers gives the cyclic transgression in the alternating summand described above. More explicitly, the degree-six classes needed in that argument lift from \(\Lambda^6 V_{14}\otimes V_{14}\), with \(V_m\) the functions on \([m]\) modulo constants. The sixth exterior power of the standard representation is the hook \((8,1^6)\). Tensoring a hook with the permutation representation restricts it to \(S_{13}\) and induces it back: the branching rule removes one box and then adds one. Each resulting partition is a hook or has only one box outside the first row and column. Tensoring with the standard representation gives a summand of this calculation. Thus (18) applies to the pullback of the whole alternating summand of any seven-mode map. The opposite-disk map kills \(\theta\) and \(C^6\), by the cross-ratio argument preceding the ten-point certificate with \(p=7\). The transgressing class cannot pull back to zero. This excludes seven modes; the stable Sylow bound gives eight. For this upper bound a Sylow subgroup can select from a smallest orbit, of size at most seven at every prime, and eight is in the stable range. For arbitrary \(H\le S_{14}\), if \(13\nmid |H|\) then a free block gives at least thirteen modes. If \(13\mid |H|\) and \(H\) is intransitive, the 13-cycle forces the remaining point to be fixed, giving the lower bound eight. The transitive case was settled by the prime-cycle reduction. Every outstanding test from eight upward is in the stable range, and a positive test constructs the optimal local rules as in the first section.

For an intransitive \(H\) the value at fourteen is explicitly **eight** for the point-stabilizing copies of \(A_{13},S_{13}\), and **thirteen** for every other subgroup. In fact \(U(14)=13\). Failing divisibility by thirteen gives this lower bound via one block; failing divisibility by seven gives it via two seven-blocks in (1). If both primes divide the order, the transitive action on the thirteen moving sites is primitive, and a 7-cycle fixes six of those sites. Jordan's theorem places \(A_{13}\) in this point stabilizer. For the upper bound for \(A_{13}\), choose a point together with the parity of its full ordering as in the six-point argument. At odd primes the parity choice is constant on a Sylow group and the smallest orbit needs at most seven modes. At two there is an orbit of size two, giving at most three modes together with parity. The stable lemma therefore gives eight.

For \(7r\) sites, fold all \(r\) copies onto the same seven labels. Use a transgressing class \(y\) in the alternating summand on the join of seven-label fibers. Its folded class lifts from the integral alternating tensors on \(7r\) labels, since these agree with exterior powers up to the factor \(6!\), a unit modulo seven. When all but two disks are held still, \(V_{7r}|_{S_{14}}\) is the direct sum over \(\mathbb Q\) of \(V_{14}\) and trivial representations. Every type in the restriction of \(\Lambda^6 V_{7r}\otimes V_{7r}\) therefore occurs in some exterior power of \(V_{14}\), or such a power tensored with \(V_{14}\). The same branching rule and (18) kill the opposite-disk evaluation on these inputs. Integral freeness passes this vanishing to the selected mod-seven class. In the notation of (13) the pair evaluations give \(d_7(a_i)+d_7(a_j)=0\) for every pair, by the mixed-component norm argument proving (14). For two disks the sum contradicts (13) directly; for at least three, the pair equations force every summand to vanish because two is invertible modulo seven. This proves the stated bound for every \(r\).

### Proof and reproduction of (18)

The projection \(1-\theta\partial/91\) identifies \(A/(\theta)\) with \(B\) equivariantly as rings, over the rationals and modulo 101. Project \(W\) to this quotient. We test cup products on the same ranked tori as at ten points, now with thirteen angles and the relation \(\sum_{j=1}^{13}j t_j=0\). Each degree-six evaluation therefore has \(\binom{12}{6}=924\) coordinates. Two evaluations pair by wedging complementary six-subsets.

We describe how to obtain the multiplicity spaces without handling all permutations of fourteen labels. Color the labels with multiplicities \((a,b,c)\), \(c\le1\), and take vectors on which \(S_a\times S_b\times S_c\) acts by the sign of the middle factor. On this space the central sum of all transpositions acts on each Specht type by its sum of contents (column minus row over its boxes). The multiplicity of the prescribed sign character in each type can be checked by Frobenius reciprocity or the horizontal and vertical strip rules. Equivalently use the character inner products in the ten-point proof: for the extra color character at a cycle type, distribute the cycles among three bins of capacities \(a,b,c\) and sum the signs of the permutations in the middle bin. Compute \(B,C\) by the displayed trace recursion there through degree six at \(n=14\). These finite sums give the table and the dimensions in the calls to the verifier. For each reported rank the sign character occurs **once** in the tested Specht type for that profile. Where a profile contains two copies of that character in the same type we skip that eigenspace and use a profile in which its multiplicity is one. The eigenvalues used in each profile are distinct modulo 101. For the standard branching, tensor and content rules see [A. Okounkov and A. Vershik, *A new approach to representation theory of symmetric groups*](https://arxiv.org/abs/math/0503040).

On the resulting space \(E\) of dimension \(m\) let \(L\) be the part coming from \(C^6\), of dimension \(l\). Every pair of rankings evaluates translates of a vector \(v\in E\) on the same twelve-generator exterior algebra. The wedge pairing yields a quadratic form. The common kernel of the corresponding linear forms on \(\operatorname{Sym}^2 E\) contains \(\operatorname{Sym}^2 L\): all products of two classes in \(C^6\) vanish since \(M_{0,14}\) has cohomological dimension eleven. In each row the certificate produces rank \((m(m+1)-l(l+1))/2\), so equality holds in this kernel containment. For \(v\) in the projected square-zero space, \(v\otimes v\) must lie in this kernel, which implies \(v\in L\). In any submodule of that Specht type the translates of the sign-character part span the submodule, by irreducibility and semisimplicity. This proves (18).

**How the colored evaluations work.** In homology the little-disks product places configurations side by side and the generating loop revolves one about the other. A coordinate subtorus of a ranked torus is obtained by adjoining one label at a time. Use the product when its angle is fixed and the generating loop when its angle varies. Moving the old configuration into a sufficiently small disk gives these homotopies for all radii in increasing order. Putting the new loop before the previously introduced angles changes the orientation by the same overall sign \((-1)^{\binom62}\) for every degree-six subtorus. The little-disks homology operations are the graded-commutative product and the degree-one Gerstenhaber bracket. On homogeneous inputs \(u,v\) the loop operation is \((-1)^{|u|}[u,v]\), up to the common choice of loop orientation. This convention makes the loop generator graded symmetric. [Sinha, *The homology of the little disks operad*](https://arxiv.org/abs/math/0610236) · [Cohen and Voronov, Theorem 2.1.1](https://math.stanford.edu/~ralph/main.pdf)

Evaluate these homology operations with identical even letters of color 0, identical odd letters of color 1, and a single even letter of color 2 when present. Each coordinate functional of the resulting algebra gives a cohomology class with the required sign symmetry, because interchanging two odd inputs changes the sign. For an explicit Gerstenhaber algebra use the free Lie superalgebra on the parity-shifted letters, shift its parity back and take the graded symmetric algebra, extending the bracket by the graded Leibniz rule. Lie brackets in the program are supercommutators of words in the tensor algebra. The procedure stores independent bracket words in echelon form and keeps only degrees needed for six loops. Sorting products of Lie factors includes their Koszul signs and a repeated odd factor vanishes. Thus the columns computed by the program are evaluations of actual cohomology classes. The measured full column rank on a set of flags proves they span the required quotient space.

All linear rank bounds are taken modulo 101. The ordered configuration cohomology is integrally free, the sign projector divides by a divisor of \(14!\), and both 91 and all differences of the relevant distinct contents are units at 101. Thus the projected cohomology spaces and their isotypic summands reduce from lattices over \(\mathbb Z_{(101)}\). In particular any mod-101 basis used for the calculation lifts to a basis over that local ring, so nonzero modular minors bound the rational ranks from below. This avoids any assumption about lifting a particular word-echelon basis.

Run the following with Python 3, NumPy and SciPy. The signed columns for the thirteenth angle implement the torus relation, clearing a factor of thirteen. Swapping differently colored entries of a flag counts the odd entries crossed by an odd letter. The complementary-mask order reverses the list of six-subsets. Floating-point matrix multiplication is used only for dot products of integer residues: each absolute sum is bounded by \(924\cdot100^2\) in a wedge pairing or \(48\cdot100^2\) in the row reduction. Both are exact in binary64 and fit in the ensuing signed 32-bit conversion. All other matrix operations use integer residues. The seed and finite trial limits select witnesses, and every required rank is checked before the program reports success.


```python
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from random import Random
import numpy as np
from scipy.sparse import csr_matrix

p, n, d = 101, 14, 6
def shifted(word):
    return sum(letter != 1 for letter in word) % 2
def odd(word):
    return 1 - shifted(word)

# Pivot words index independent Lie polynomials in the tensor algebra.
polys = {(j,): {(j,): 1} for j in range(3)}
@lru_cache(None)
def bracket(word, letter):
    v = Counter()
    sign = 1 if shifted(word) and letter != 1 else -1
    for t, a in polys[word].items():
        v[t+(letter,)] += a
        v[(letter,)+t] += sign*a
    v = {t:a%p for t,a in v.items() if a%p}
    result = {}
    while v:
        t = min(v)
        a = result[t] = v[t]
        if t not in polys:
            polys[t] = {u:c*pow(a,-1,p)%p for u,c in v.items()}
            break
        for u,c in polys[t].items():
            value = (v.get(u,0)-a*c)%p
            if value:
                v[u] = value
            else:
                v.pop(u,None)
    return result

for length in range(1,d+1):
    for word in sorted(w for w in polys if len(w)==length):
        for j in range(3):
            if word.count(2)+(j==2) <= 1:
                bracket(word,j)

def normalize(factors):
    pairs = list(combinations(factors,2))
    if any(a==b and odd(a) for a,b in pairs):
        return 0, ()
    return (-1)**sum(a>b and odd(a) and odd(b) for a,b in pairs), tuple(sorted(factors))

@lru_cache(None)
def operation(factors,j,loop):
    if not loop:
        s,v = normalize(factors+((j,),))
        return {v:s} if s else {}
    out = Counter()
    for i,w in enumerate(factors):
        exponent = sum(map(odd,factors)) + (j!=1)*sum(map(odd,factors[i+1:]))
        for t,c in bracket(w,j).items():
            s,v = normalize(factors[:i]+(t,)+factors[i+1:])
            out[v] += s*(-1)**exponent*c
    return {v:c%p for v,c in out.items() if c%p}

@lru_cache(None)
def products(color,k):
    words = sorted(w for w in polys if len(w)-1<=k and
                   all(w.count(i)<=color[i] for i in range(3)))
    out = []
    def visit(rem,left,start,factors):
        if not left:
            if not any(rem):
                out.append(factors)
            return
        for i in range(start,len(words)):
            w = words[i]
            residual = tuple(rem[j]-w.count(j) for j in range(3))
            if min(residual)>=0 and sum(residual)>=left-1:
                visit(residual,left-1,i+odd(w),factors+(w,))
    visit(color,sum(color)-k,0,())
    return out

def sparse(values,rows,cols,shape):
    return csr_matrix((np.array(values,dtype=np.int32),(rows,cols)),shape=shape)

@lru_cache(None)
def step(color,j,k,loop):
    target = tuple(a+(i==j) for i,a in enumerate(color))
    src, dest = products(color,k), products(target,k+loop)
    ix = {v:i for i,v in enumerate(dest)}
    rows,cols,values = [],[],[]
    for i,u in enumerate(src):
        for v,c in operation(u,j,loop).items():
            rows.append(ix[v]); cols.append(i); values.append(c%p)
    return sparse(values,rows,cols,(len(dest),len(src)))

def masks(size,k):
    return sorted(sum(1<<j for j in S) for S in combinations(range(size),k))
def torus_quotient():
    full,short = masks(n-1,d),masks(n-2,d)
    ix = {v:i for i,v in enumerate(short)}
    rows,cols,values = [],[],[]
    for i,u in enumerate(full):
        if u in ix:
            rows.append(ix[u]); cols.append(i); values.append(n-1)
        else:
            v = u^(1<<(n-2))
            for j in range(n-2):
                if not v & (1<<j):
                    rows.append(ix[v|(1<<j)]); cols.append(i)
                    values.append(-(-1)**((v>>(j+1)).bit_count())*(j+1))
    return sparse(values,rows,cols,(len(short),len(full)))
Q = torus_quotient()

def evaluate(seq):
    color = tuple(int(i==seq[0]) for i in range(3))
    arr = {0: np.ones((1,1),dtype=np.int32)}
    for length,j in enumerate(seq[1:],2):
        nxt = {}
        for k in range(max(0,d-n+length),min(d,length-1)+1):
            parts = []
            if k in arr:
                parts.append(step(color,j,k,0) @ arr[k])
            if k-1 in arr:
                parts.append(step(color,j,k-1,1) @ arr[k-1])
            nxt[k] = np.concatenate(parts,axis=1)%p
        color = tuple(a+(i==j) for i,a in enumerate(color))
        arr = nxt
    return (Q @ arr[d].T)%p

def reduce_rows(A):
    A = A.copy()%p
    piv = []
    for j in range(A.shape[1]):
        r = len(piv)
        nz = np.flatnonzero(A[r:,j])
        if not len(nz):
            continue
        i = r+nz[0]
        A[[r,i]] = A[[i,r]]
        A[r] = A[r]*pow(int(A[r,j]),-1,p)%p
        c = A[:,j].copy(); c[r] = 0
        A = (A-c[:,None]*A[r])%p
        piv.append(j)
        if len(piv)==len(A):
            break
    return piv,A

def transpositions(seq):
    terms = Counter()
    for i,j in combinations(range(n),2):
        a,b = seq[i],seq[j]
        t = list(seq); t[i],t[j] = b,a
        if a==b:
            sign = -1 if a==1 else 1
        else:
            sign = (-1)**seq[i+1:j].count(1) if 1 in (a,b) else 1
        terms[tuple(t)] += sign
    return terms

masks12 = masks(n-2,d)
signs = np.array([(-1)**(sum(j for j in range(n-2) if u>>j&1)-d*(d-1)//2)
                  for u in masks12])
def verify(profile,table,skip=()):
    rng = Random(852)
    labels = [j for j,a in enumerate(profile) for _ in range(a)]
    def flag():
        seq = labels.copy(); rng.shuffle(seq)
        return tuple(seq)
    size = sum(m for m,l in table.values())
    eq,selected = None,[]
    for trial in range(200):
        s = flag(); z = evaluate(s)
        k = 0 if eq is None else len(eq)
        U = z if eq is None else np.concatenate([eq,z])
        ids = reduce_rows(U.T)[0]
        new = [j-k for j in ids if j>=k]
        if new:
            selected.append((s,new))
        eq = U[ids]
        if len(eq)==size:
            break
    assert len(eq)==size
    cols = reduce_rows(eq)[0]
    shifted_eq = []
    for s,ids in selected:
        shifted_eq.append(sum(c*evaluate(t)[np.ix_(ids,cols)] for t,c
                              in transpositions(s).items())%p)
    T = reduce_rows(np.column_stack((eq[:,cols],np.concatenate(shifted_eq))))[1][:,size:]
    for t,(m,l) in table.items():
        piv,R = reduce_rows(T-t*np.eye(size,dtype=int))
        free = [j for j in range(size) if j not in piv]
        assert len(free)==m
        if t in skip:
            continue
        V = np.zeros((size,m),dtype=int)
        V[free] = np.eye(m,dtype=int); V[piv] = -R[:len(piv),free]%p
        tri = np.triu_indices(m)
        target = (m*(m+1)-l*(l+1))//2
        flags,rows,basis = [],[],[]
        rank = 0
        for trial in range(350):
            z = ((evaluate(flag())[:,cols] @ V)%p).astype(float)
            if not z.any():
                continue
            dual = z[::-1]*signs[:,None]
            for prior in [*flags,z]:
                h = (prior.T @ dual).astype(np.int32)
                rows.append((h+h.T)[tri]%p)
            flags.append(z)
            if len(rows)<target+max(50,target//4) and trial<349:
                continue
            for i in range(0,len(rows),48):
                block = np.array(rows[i:i+48])
                for piv,R in basis:
                    block = (block-(block[:,piv].astype(float) @ R.astype(float)).astype(np.int32))%p
                piv,R = reduce_rows(block)
                if piv:
                    basis.append((piv,R[:len(piv)]))
                rank += len(piv)
            rows = []
            if rank>=target:
                break
        assert rank==target,(t,rank,target)
        print(profile,t,m,l,rank,flush=True)

verify((7,6,1),{21:(21,4),13:(56,13),0:(19,7),7:(22,8)},skip=(7,))
verify((7,7,0),{7:(11,4)})
verify((11,2,1),{77:(1,0),65:(5,0),63:(12,2),52:(28,3),49:(14,2)},skip=(63,))
verify((10,3,1),{63:(6,1),52:(28,3),49:(28,4),39:(65,10),35:(20,2)},skip=(52,49))
verify((9,4,1),{49:(14,2),39:(65,10),35:(40,4),26:(80,14),21:(21,4)},skip=(49,39,35,21))
```

## Unordered pairs inside clusters and the four-mode decision

For every \(n\ge7\) and \(H\le S_n\) with \(A_n\nleq H\), one has **\(g(n,H)\ge5\)**. In particular, choosing one of twelve points requires at least five modes. We first give the winding construction that resolves the two remaining four-mode candidates identified above.

Let \(q=p^a\ge2\), let \(m=bq+s\) with \(b\ge2\), \(0\le s<q\), and suppose that for every \(S_m\)-invariant square-zero subspace of \(H^{q-1}(F_m;\mathbb Q)\) its degree-\((q-1)\) classes lie in the ideal of \(\theta_{[m]}\). If \(H\) preserves an \(r\)-subset and \(s< r\bmod p\), then
\[
                              g(m,H)\ge q+1.                    \tag{19}
\]
The square-zero condition here means that the product of any two elements of the subspace vanishes. By (7) the hypothesis holds for \(q\ge3\) and \(m\ge4q\). Thus (19) strictly improves the first inequality of (16) in that range, including at powers of two. For \(r=1\), this extends (15) to \(p=2\).

**Proof.** At center \(z_i\) of an ordered \(q\)-configuration form the circle-valued function
\[
 u_i(z)=\prod_{j\ne i}
 \left(\frac{z_j-z_i}{|z_j-z_i|}\right)^{-b^2}.
\]
Adjoin a choice \(t_i\in S^1\) with \(t_i^2=u_i(z)\) for every center, giving a finite cover \(\pi:\widehat F\to F_q\) with the group of independent sign changes \(N=(C_2)^q\) acting freely and transitively in each fiber. The cover may be disconnected. A Sylow \(p\)-subgroup \(P\le S_q\) acts by permuting centers and roots together. Over \(\widehat F\) place the two ordered offsets \(\pm t_i/8\) and \(b-2\) distinct fixed real offsets in \((1/2,1)\) at each center, all scaled by a quarter of the minimum intercenter distance. This is an ordered configuration of \(bq\) sites. Embed the plane containing them into a disk and add \(s\) fixed points outside. The resulting map \(h:\widehat F\to F_m\) is equivariant for \(N\rtimes P\), acting on the sites by flips within clusters and permutations of clusters.

The \(b^2\) differences between sites at two distinct centers contribute \(b^2\pi^*a_{ij}\) in total, by shrinking all offsets. Within cluster \(i\) only the difference between the two rotating points contributes winding, with class \([t_i]=[u_i\circ\pi]/2\) rationally. Summing over \(i\) counts each unordered center pair twice with exponent \(-b^2\). All spectator differences have zero winding, so \(h^*\theta_{[m]}=0\). The disk embedding preserves the original winding classes, for example by the radial embedding used in the opposite-disk proof.

For a coset in \(X=S_m/H\), take its assigned \(r\)-subset and count how many selected points lie in each cluster. The total of these counts is between \(r-s\) and \(r\), prime to \(p\). The projection to \(P\) of the coset stabilizer preserves the count vector. On each of its center orbits the count is constant, so it must have a singleton orbit with count nonzero modulo \(p\). Choosing a fixed center for each coset orbit gives an \((N\rtimes P)\)-map \(X\to[q]\), with \(N\) acting trivially on the target. For a hypothetical \(q\)-mode map, compose \(h\), that map, and the induced map on joins. The composite descends to a \(P\)-map \(F_q\to J_q([q])\) because it is constant on the \(N\)-orbits. Its ordinary rational top pullback vanishes after \(\pi^*\) by the square-zero hypothesis and the computed winding. Transfer makes \(\pi^*\) rationally injective, even on this possibly disconnected cover. This contradicts the prime-power top detector. The proof uses transfer only over the rationals on the auxiliary cover; its degree may be divisible by \(p\). \(\square\)

**The required degree-three calculation.** For every \(m\ge9\), all \(S_m\)-invariant square-zero subspaces \(W\subset H^3(F_m;\mathbb Q)\) lie in \(\theta_{[m]}A^2\). At nine points project by \(1-\theta\partial/36\). Use the first rank verifier in this response with argument `9`. The target exterior algebra now has seven angle generators after the relation. Set the seventh to zero and wedge the two degree-three evaluations in the remaining six generators. Each pairing of two different flags gives a quadratic constraint on the primitive Young subspace, including in this odd degree, since its two evaluations are translates of the same vector. For the fifteen partitions with positive multiplicity \(m_\lambda\), in reverse lexicographic order, the character recursion gives
\[
              (m_\lambda)=(1,2,3,3,5,3,1,5,2,4,2,2,2,1,1).
\]
The program verifies rank \(m_\lambda(m_\lambda+1)/2\) in each case, reporting \((15,77)\). The resulting kernel on each symmetric square is zero, forcing the projected invariant subspace to be zero. For more sites restrict \(W\) to nine at a time in one disk with fixed spectators. Each restriction is invariant under permutation of those nine labels and is square-zero, so the restriction of \(\theta_{[m]}W\) to every such disk vanishes. A degree-four forest uses at most eight labels and is detected on any nine containing its support. Hence \(\theta_{[m]}W=0\), and applying \(\partial\) proves the assertion.

Take \(m=12,q=4,b=3,r=1\) in (19). The lower bound of five applies also to the point-stabilizing \(A_{11}\). These were the only two possible exceptions above six points, proving the universal four-mode assertion. More explicitly, **\(g(n,H)\le4\)** iff one of the following holds:

- \(n\le4\);
- \(n=5\) and \(H\) is transitive;
- \(n=6\) and \(15\mid|H|\);
- \(n\ge7\) and \(A_n\le H\).

At five, each intransitive orbit gives the prime-power lower bound five. A transitive group contains a 5-cycle fixing a coset, and the other two Sylow groups have full-ordering block constructions of at most four modes. The stable lemma applies. The six-point row follows from the subgroup classification and constructions above. The trivial and sign covers give the last row's upper bounds.

For a **five**-mode budget and \(n\ge10\), the only candidates outside the trivial and sign covers are now the two point-stabilizing groups \(S_{11},A_{11}\) at twelve points. Here are the details of the finite enumeration from (16). For orbit size \(r=1,2,3,4\) let \(D_r\) be the products of powers of \(2,3,5\) with each individual prime power at most \(5r\), allowing the zeroth powers. Retain \(n\ge2r\) with \(n,n-1,\ldots,n-r+1\in D_r\). For \(p=2,3,5\) discard \(n\) when any power \(5<q=p^a\le n\) satisfies \(n\bmod q<r\bmod p\). The lists in order of \(r\) are
\[
 (2,3,4,5,6,10,12,15,20,30,60),\qquad (4,5,6),\qquad (6,10),\qquad () .
\]
For \(r=1\) every surviving degree at least ten other than twelve is a multiple of five, excluded by (13)–(14) at five. For \(r=3,n=10\) a product of two 5-cycles fixes no three-subset, so the ten-point theorem excludes five. At twelve the 7-cycle and 11-cycle argument again leaves just the two stated groups. The transitive bounds are at least six throughout \(n\ge10\). The exact status of five modes for the two candidates is still unresolved.

## Exchanging two pairs of modes in the twelve-point construction

The twelve-point upper bound uses a four-point orbit of a Sylow 2-subgroup. One possible compression would use a four-mode rule on that orbit together with a continuous homotopy that interchanges the first two modes with the last two. This extra compatibility is impossible, even on the four-point orbit itself.

Precisely, let \(Y=J_4([4])\) and let \(\tau\) permute its join factors by \((1\,3)(2\,4)\), preserving the labels. For every \(S_4\)-map \(f:F_4\to Y\), the maps \(f\) and \(\tau f\) are in distinct equivariant homotopy classes. The same holds with a Sylow 2-subgroup of \(S_4\) in place of \(S_4\).

**Proof.** Such a homotopy is equivalent to a section over \(B_4\times S^1\) with fiber \(Y\), braid monodromy permuting labels and circle monodromy \(\tau\). Cut the circle at one point to recover the homotopy. Work over \(\mathbb F_2\). Write \(D\) for the two-term complex \(\mathbb F_2[4]\xrightarrow{\epsilon}\mathbb F_2\) in degrees one and zero. The augmented chain complex of the join, shifted up one degree, is \(D^{\otimes4}\). It is exact except in degree four, where its cycles are \(I^{\otimes4}\) with \(I=\ker\epsilon\). A section would give an augmentation-preserving equivariant chain map from the universal-cover cellular chains into the augmented join chains, by cellular approximation on the free source. The obstruction to this chain map is the fourth connecting class of 1 in \(H^4(B_4\times S^1;I^{\otimes4})\). Indeed one lifts 1 successively through the four differentials, taking each coboundary before the next lift. Changing the lifts alters the final cocycle by a coboundary, by exactness in the lower degrees.

Use the Salvetti cochains from (17) times the one-cell circle. The top cocycle has 81 coordinates. The last differential has 324 columns, three blocks from the Salvetti faces and one from \(1+\tau\). The following verifier gives a separating functional on these columns and pairs it with the cocycle. It works in the basis \(u_i=e_i+e_3\) for \(0\le i<3\). To obtain the lifts, split \(D\) into the contractible summand \(e_3\mapsto1\) and the degree-one summand \(I\). Contract the first slot in the former summand, leaving words entirely in \(I\) as top cycles. This is the operator `fill` in the verifier. The incidence sums in `terms` are precisely the minimal parabolic representatives from (17), with all signs equal to one in this field.

```python
from functools import lru_cache
from itertools import combinations, permutations, product

# Words use 0 for the empty slot, 1 for e_3, and 2+i for e_i+e_3.
def unit(i):
    return {2+i} if i<3 else set()

@lru_cache(None)
def action(w, word):
    columns = []
    for i in word:
        if i == 0:
            columns.append({0})
        elif i == 1:
            columns.append({1} | unit(w[3]))
        else:
            columns.append(unit(w[i-2]) ^ unit(w[3]))
    return set(product(*columns))

def swap(word):
    return word[2:]+word[:2]

@lru_cache(None)
def terms(J):
    result = []
    for j in J:
        L = tuple(t for t in J if t!=j)
        for w in permutations(range(4)):
            if any(set(w[:i+1]) != set(range(i+1)) for i in range(3) if i not in J):
                continue
            if all(w[i]<w[i+1] for i in L):
                result.append((L,w))
    return result

def fill(chain):
    result = set()
    for t in chain:
        for i,slot in enumerate(t):
            if slot<2:
                if slot==0:
                    result ^= {t[:i]+(1,)+t[i+1:]}
                break
    return result

h = {}
for degree in range(5):
    for circle in range(min(degree,1)+1):
        for J in combinations(range(3),degree-circle):
            chain = {(0,0,0,0)} if degree==0 else set()
            for L,w in terms(J):
                for t in h[L,circle]:
                    chain ^= action(w,t)
            if circle:
                chain ^= h[J,0] ^ {swap(t) for t in h[J,0]}
            if degree<4:
                h[J,circle] = fill(chain)
            else:
                obstruction = chain

top = list(product(range(2,5),repeat=4))
support = {top[j] for j in (11,17,19,25,32,48,61,65,69,73)}
assert obstruction <= set(top) and len(obstruction & support)%2==1
full = (0,1,2)
for t in top:
    assert len(({t} ^ {swap(t)}) & support)%2==0
    for L in combinations(full,2):
        column = set()
        for face,w in terms(full):
            if face==L:
                column ^= action(w,t)
        assert len(column & support)%2==0
print("Verified 324 coboundary columns and the nonzero obstruction pairing.")
```

The pairing with the obstruction is one, and every coboundary pairs to zero. Pullback along \((F_4/P)\times S^1\to B_4\times S^1\), for a Sylow 2-subgroup \(P\), preserves this nonzero class because transfer multiplies it by the odd index three. This proves both assertions. The test excludes this particular interchange of modes. The established twelve-point bounds for selecting one point remain five through seven.

## Boundary of the results

Choosing one point takes exactly six modes at ten points and eight at fourteen. In each of those degrees every subgroup has an exact decision and an optimal-cover construction. For arbitrary input (3) constructs a cover and leaves at most one mode of uncertainty. For example, choosing one of twelve points requires at least five modes by (19) and at most seven by the stable Sylow upper bound. Other unresolved instances include the transitive six-point copies of \(A_5,S_5\). No all-input decision between the two candidates is established here.
