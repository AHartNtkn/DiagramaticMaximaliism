# Q25-request-02 · Multirate synthesis and obstructions

Section 27 proves a finite two-mass decision for two independent rank-one residues on any number of terminals. Section 28 gives a static circular-minor decision at arbitrary pole count for terminal groups whose inverse transfer has constant off-diagonals. Section 29 extends a quantitative spring inequality to unbounded trial spectra and decides compensated two-terminal targets, including three rates with a rank-one middle residue. Section 30 separates arbitrary-rate limits by terminal support. For a diagonal high-frequency constant it gives an equivalence with local disk closure and a finite decision for a class of triangle-free inputs. The unrestricted multirate decision is open in this analysis. [Current request](../../open/Q25-request-02.md) · [Sections 1–21](../incorporated/bundle-4b6fe12/Q25-analysis.md) · [Sections 22–26](../incorporated/Q25-analysis.md)

## 27. Two simple modes with diagonal high-frequency constant

Suppose $W=A-aa^{\mathsf T}/(z+\alpha)-cc^{\mathsf T}/(z+\beta)$ is normalized, $0<\alpha<\beta$, $a,c$ are independent, and $A$ is diagonal. The terminal count, cyclic order and signs of the faster vector are arbitrary. **Disk closure is equivalent to exact realization with just two positive interior masses, no other interior vertices, and zero terminal masses.** In particular this gives a total decision even when every pair of terminals has a proper coupling and every terminal sees both rates. Enumerate two-center graphs in the prescribed disk and use real quantifier elimination. The necessity proof must retain the slow eigenvector as well as the leading Gram matrix.

Put $S=aa^{\mathsf T}+cc^{\mathsf T}$. For a disk limit §15 makes it possible to orient $a\ge0$. Choose $l$ with $a_l>0$ and choose $d$ with $a^{\mathsf T}d=1$, $c^{\mathsf T}d=0$. Thus $Sd=a$ and $d^{\mathsf T}Sd=1$. The following strengthened version of the high-frequency star test is useful:
there is a finite measure $\mu$ on the terminal probability simplex with
\[
    \int pp^{\mathsf T}\,d\mu=S,\qquad d^{\mathsf T}p\ge0
                    \quad(p\in\operatorname{supp}\mu),                  \tag{46}
\]
and every finite set of different support profiles gives simultaneously embeddable stars.

**Proof of (46).** Write $K,C$ for the mass-normalized clamped stiffness and terminal couplings of physical approximants on their positive interior masses, after static elimination of massless vertices. For an integer $J\ge2$ use the entrywise nonnegative vectors and matrices
\[
 P=J(K+JI)^{-1},\qquad X=PC,\qquad
 y=(1+\alpha)^J(K+I)^{-J}Ce_l/a_l .
\]
Here $\|P\|\le1$. First take the graph limit at fixed $J$, then let $J\to\infty$, choosing a diagonal sequence. Along it
\[
 X^{\mathsf T}X\to S,\qquad (P-I)X\to0,\qquad
                 X^{\mathsf T}y\to a,\quad y^{\mathsf T}y\to1 .
\]
For each fixed $J$ expand the Grams using the spectral measure (6). Pairing filters $f,h$ on $C$ integrates $\theta(1+\theta)f(\theta)h(\theta)$ against that measure, with terminal columns or drive $e_l/a_l$ as appropriate. The multipliers here are continuous at both compactified endpoints, and the normalized limiting target has zero slope. At the two target rates the $P$ filter tends to one, and $[(1+\alpha)/(1+\theta)]^J$ tends respectively to one and zero. This gives all four assertions, including the squared norm of $(P-I)X$. Graph-dependent hidden rates below $\alpha$ cause no exchange of limits. In particular $\|y-Xd\|\to0$ by the two identities for $d$.

Put $w=X\mathbf1$ and form the measures with weights $w_i^2$ at $p_i=X_{i:}^{\mathsf T}/w_i$ on positive-weight sites. Weak compactness yields the stated Gram. Since $y\ge0$, the integral of the squared negative part of $d^{\mathsf T}p$ is zero in the limit. This proves the inequality on the support. For the geometric conclusion use (34) with $P,X$ and scalar one. In the physical disk at frequency $J$ the switched probe bound is
\[
         \frac{(-J V_{uv}(J))P_{ij}}{X_{iu}X_{jv}} .
\]
This follows from (35) by inserting the two factors of $J$ in $X$ and one in $P$. The diagonal sequence can ensure that $J(V_{uv}(J)-W_{uv}(J))\to0$ for distinct terminals. Since $A$ is diagonal, $J W_{uv}(J)$ is bounded. Thus the sampling argument of §15 applies to disjoint neighborhoods of any finite selection, proving (46).

**Reduction to two profiles.** Every point of the support lies in $\operatorname{im}S$, since a kernel vector has zero squared pairing in the Gram integral. The probability hyperplane cuts this plane in a line, and the support contains at least two points by rank. Parametrize its compact interval hull by $x\in[L,H]$, and normalize $\mu$ to a probability. Its mean $m$ is strictly between $L,H$, and its variance $v$ is positive. Replace it by a two-point law on
\[
                   L,\qquad x_* = m+v/(m-L)\le H .
\]
Indeed $v\le(H-m)(m-L)$ by integration of $(x-L)(H-x)\ge0$. The unique weights on these two points with mean $m$ are positive, and their variance is $(m-L)(x_*-m)=v$. Every $pp^{\mathsf T}$ entry has degree at most two in this parameter, so restoring the original total weight preserves $S$. Inequality (46) holds on the whole interval by linearity. If $x_*=H$, both endpoints are original support points. If $x_*<H$, the original measure has some support point strictly between the endpoints, since a two-endpoint law would saturate the variance bound. All open-interval points have exactly the same set of positive terminal coordinates, the union of the endpoint supports. In both cases the two retained stars can be drawn simultaneously by (46).

Form $B$ with rows equal to the transposed two profiles times the square roots of their restored weights. Then $B\ge0$, $B^{\mathsf T}B=S$, and $u=Bd$ is nonnegative, has norm one, and satisfies $B^{\mathsf T}u=a$. Set
\[
      K_*=\beta I-(\beta-\alpha)uu^{\mathsf T},\qquad
                     h=K_*^{-1}B\mathbf1 .
\]
The two rows are nonzero, so $h>0$ by inverse positivity (also if $K_*$ is diagonal). Give center $i$ mass $h_i^2$, terminal leads $h_i B_{it}$ where positive, and join the centers with stiffness $-h_1h_2(K_*)_{12}$ if positive. The signs hold by $u\ge0$. The identity $K_*h=B\mathbf1$ gives the required physical diagonal at the centers, and $A\mathbf1=B^{\mathsf T}K_*^{-1}B\mathbf1$ by floating static row sums. Since $A$ is diagonal this gives exactly the prescribed polynomial part. The projections of $K_*$ yield proper coefficients $aa^{\mathsf T}$ and $S-aa^{\mathsf T}=cc^{\mathsf T}$.

The possible extra center-to-center edge fits in a disk containing the two stars. If they share a terminal, draw the edge along the two leads to that terminal and round the corner in the interior sector between them. No third lead ends at that terminal. If their terminal sets are disjoint, the first star partitions the disk into sectors (one region for a singleton). The second star is contained in the closure of one sector, with its center inside. The first center is on the boundary of this sector. In it, some face of the second star meets the first center and the second center, since all its cutting arcs run from the latter to the sector boundary. Join the centers through this face. Static connectedness of the target ensures the resulting network is connected. Conversely any such disk belongs to the closure. This completes the decision on the stated input class.

**A dense five-terminal control.** Let $b=(1,1,1,1,1)^{\mathsf T}$, $v=(0,5/2,5/2,0,0)^{\mathsf T}$. Take unit interior masses, one with leads $b$, the other with leads $v$, and a unit spring between them. Then $K_*=\left(\begin{smallmatrix}6&-1\\-1&6\end{smallmatrix}\right)$, $A=\operatorname{diag}(b+v)$, and the two residues are $(b+v)(b+v)^{\mathsf T}/2$ and $(b-v)(b-v)^{\mathsf T}/2$ at rates five and seven. The proper graph is complete. The two stars and their connecting spring fit when terminals 2 and 3 are consecutive. Put them instead at nonconsecutive positions, for example in order $1,2,4,3,5$. In any two-center realization the nonnegative normalized coupling rows factor $S=bb^{\mathsf T}+vv^{\mathsf T}$ and thus lie in $\operatorname{span}(b,v)$. On terminals $1,4,5$ each row is constant. Both rows cannot be positive there, by the exterior $K_{3,3}$ obstruction. The sole positive row must equal one there, and the cross entries of $S$ with these terminals force that row to equal $b$ everywhere. The other nonnegative row must then be $v$. The full star partitions the disk into sectors with consecutive terminal endpoints, so a second star cannot join nonconsecutive terminals 2 and 3. By the theorem this failure excludes disk approximation, even allowing unbounded hidden size.

### Symbolic check of the two-center reduction

```python
import sympy as sp


def check_two_center_reduction():
    z = sp.symbols("z", positive=True)
    b = sp.ones(5, 1)
    v = sp.Matrix([0, sp.Rational(5,2), sp.Rational(5,2), 0, 0])
    B = sp.Matrix.vstack(b.T, v.T)
    slow = (b+v)/sp.sqrt(2)
    fast = (b-v)/sp.sqrt(2)
    d = sp.Matrix([3,2,0,0,0])/(5*sp.sqrt(2))
    S = B.T*B
    u = B*d
    assert S*d == slow and u.dot(u) == 1 and fast.dot(d) == 0
    K = 7*sp.eye(2)-2*u*u.T
    assert K == sp.Matrix([[6,-1],[-1,6]])
    assert K.inv()*B*sp.ones(5,1) == sp.ones(2,1)
    A = sp.diag(*(b+v))
    target = A-slow*slow.T/(z+5)-fast*fast.T/(z+7)
    actual = A-B.T*(K+z*sp.eye(2)).inv()*B
    assert (actual-target).applyfunc(sp.cancel) == sp.zeros(5)
    assert target.subs(z,0).rank() == 4

    # Three original profiles on an affine line, including both endpoints.
    support = [0, sp.Rational(1,3), 1]
    weights = [sp.Rational(1,5), sp.Rational(3,10), sp.Rational(1,2)]
    mean = sum(w*x for w,x in zip(weights,support))
    variance = sum(w*(x-mean)**2 for w,x in zip(weights,support))
    node = mean+variance/mean
    right_weight = mean/node
    profile = lambda x: (1-x)*b/5+x*v/5
    def gram(w, x):
        row = profile(x)
        return w*row*row.T
    original = sum((gram(w,x) for w,x in zip(weights,support)),sp.zeros(5))
    assert 0 < node < 1 and 0 < right_weight < 1
    assert original == gram(1-right_weight,0)+gram(right_weight,node)


check_two_center_reduction()
```

## 28. Arbitrary rates with independent scalar loads behind terminal groups

Here is a finite decision for a different class in request 02. It allows arbitrarily many interacting modes, a dense proper graph and several nonconsecutive terminal groups. On this class the inequalities at high frequency already force the joint geometry needed for synthesis.

Assume diagonal $A=W(\infty)$ in the normalized problem. Let $S=\sum_\ell R_\ell$. Suppose its positive diagonal indices partition into groups on which $S$ is strictly positive of rank one, with all entries between groups zero. No index can be inactive in a connected normalized input with diagonal $A$, since every residue would have zero row there and static force balance would give a zero row of $W(0)$. Let $B$ have one positive factor row per group, supported precisely on that group, so $S=B^{\mathsf T}B$. Write
\[
         A-W(z)=B^{\mathsf T}H(z)B,\qquad
         H(z)=I/z-K_0/z^2+O(z^{-3}).                                   \tag{47}
\]
The function $H$ on the $k$ groups exists and is unique. Each residue is supported in $\operatorname{im} S$ as a linear map, and $B$ has full row rank. Require as a further **input hypothesis** that every off-diagonal entry of $H(z)^{-1}$ is constant in $z$. These hypotheses are effective algebraic tests.

**Decision.** Draw a star for each group with one spoke to each of its terminals and centers in the disk interior. Apply the following finite tests.

1. The groups form a noncrossing partition. In particular the disjoint stars can be drawn as stated.
2. Put $K_s=H(0)^{-1}$. Require $(K_s)_{ij}\le0$ for distinct groups and put $h=K_s^{-1}B\mathbf1$. A pair of centers that do not bound a common complementary region of the stars must have $(K_s)_{ij}=0$.
3. For each complementary region, on its incident centers in their boundary order form the zero-row-sum Laplacian with off-diagonals $h_i(K_s)_{ij}h_j$. Require it to be a circular planar static response. One center contributes the zero form.

Circular minors suffice in step 3. These tests accept exactly the disk limits under the input hypotheses, and every accepted target has an exact disk. The inverse condition holds automatically if $\sum_\ell\operatorname{rank}R_\ell=k$. It can also hold when the difference between this sum and $k$ is arbitrarily large.

**The group pencil.** Take the minimal symmetric realization with diagonal positive operator $\Lambda$ and terminal rows stacked as $C$, so $C^{\mathsf T}C=B^{\mathsf T}B$. Write $C=UB$ where $U^{\mathsf T}U=I_k$. Then $H=U^{\mathsf T}(\Lambda+zI)^{-1}U$ and $K_0=U^{\mathsf T}\Lambda U$. Complete $U$ to an orthogonal matrix and write the stiffness in these coordinates as $\left(\begin{smallmatrix}K_0&J^{\mathsf T}\\J&D\end{smallmatrix}\right)$. Hence
\[
  H(z)^{-1}=zI+K_0-J^{\mathsf T}(D+zI)^{-1}J,\qquad
  H(z)^{-1}-K_s=zI+\sum_{\eta}\frac{zT_\eta}{\eta(\eta+z)}.             \tag{48}
\]
Here $D\succ0$ if nonempty and $T_\eta=J^{\mathsf T}P_\eta(D)J\succeq0$. Under the input hypothesis each $T_\eta$ is diagonal by uniqueness of partial fractions, and $K_s$ and $K_0$ have the same off-diagonals. With no orthogonal complement the sum is empty. Also $K_s\succ0$, so if its off-diagonals are nonpositive its inverse is nonnegative with positive diagonal and $h>0$.

**Why the regions are forced.** For any target in closure, the signed static circular minors of $W(z)$ on disjoint row and column sets have the required signs at every positive $z$, by §§3 and 14. Write $b_p=B_{ip}$ for terminal $p$ of group $i$. The mutual conductance between two different terminals of the same group has leading term $b_p b_q/z$. Between different groups $i,j$ it has leading expansion $-b_p b_q(K_0)_{ij}/z^2+O(z^{-3})$. This gives the sign in step 2. Interleaved pairs from two different groups would have an alternating product of order $z^{-2}$, bounded above by a nonalternating product of order $O(z^{-4})$ by the order-two circular minor. This proves step 1.

For a noncrossing partition draw disjoint stars, for instance inside disjoint neighborhoods of the group hulls, keeping the rim contacts fixed. The incidence graph between stars and complementary regions is a tree. To see this, insert one star at a time in the one region containing its interior. A star with $m$ spokes splits that region into $m$ regions, also for $m=1$. Each previously incident center stays incident to exactly one of the new regions because the new star has endpoints only on previously unused rim terminals. At a prior center the sector of the old region is connected, as it is at a new center in each new region. Thus a region vertex of the incidence tree is replaced by a star-shaped tree, reattaching its old neighbors once each. This also shows that two stars can share at most one complementary region.

If centers $i,j$ have no common region, an intervening third star on their incidence-tree path has two spokes whose terminal endpoints separate a terminal from $i$ and a terminal from $j$ in cyclic order. Indeed the two components of the path at that star lie in distinct sectors of its spokes. Let $p,q$ be these terminals of $i,j$ and $u,v$ the two terminals of the intervening star. If $(K_0)_{ij}<0$, the alternating product for $pq,uv$ has strictly positive leading term of order $z^{-3}$. Each nonalternating product has order $O(z^{-4})$, again impossible. This proves the forced zeros in step 2.

For any region choose one representative terminal for each incident center in the region's center order. Such representatives exist because one can draw disjoint arcs from a small inner circle of the region to its incident centers in their facial order and continue them along one spoke each to the rim. These disjoint arcs preserve cyclic order, allowing reversal of all labels. For disjoint row and column sets of the selected groups, multiply the corresponding minor of $W(z)$ of order $m$ by $z^{2m}$ and take the limit. The result is the same minor of $K_0$ times the positive representative-port factors. Thus every circular minor in step 3 has the required sign, also after the further positive scaling by $h_i$ on each row and column. This establishes necessity without any bound on the approaching disks.

**Constructing the disk.** Realize each region Laplacian by a static disk in that region, with its incident centers as its only marked boundary vertices. This is possible by the circular planar response theorem, including zero conductances and disconnected static blocks. The sectors at each center let the drawings meet only there. The centers' total static Laplacian after summation is
\[
  L_{\rm in}=\operatorname{diag}(h)K_s\operatorname{diag}(h)
                   -\operatorname{diag}\bigl((h_i(B\mathbf1)_i)_i\bigr).
\]
Indeed every nonzero mutual occurs in exactly one region and $K_s h=B\mathbf1$. Use physical terminal spokes of stiffness $h_i b_p$ and center masses $h_i^2$. At each center $i$ attach one private leaf for each positive diagonal entry $(T_\eta)_{ii}$, giving the load $h_i^2 z(T_\eta)_{ii}/[\eta(\eta+z)]$. A spring of stiffness $h_i^2(T_\eta)_{ii}/\eta$ and mass equal to that stiffness divided by $\eta$ does this. The leaves fit in sectors at their centers. After their elimination and static reduction of the region disks, the center block is exactly $\operatorname{diag}(h)H(z)^{-1}\operatorname{diag}(h)$ by (48). The spoke stiffnesses at the terminals yield $A$, since it is diagonal and $A\mathbf1=B^{\mathsf T}H(0)B\mathbf1=B^{\mathsf T}h$. The Schur complement is therefore (47). Every retained interior component meets a terminal, and the normalized static rank makes the full network connected. This gives exact synthesis and the required arbitrary-precision witnesses on this class.

**Separating examples.** Put four terminals in order and take groups $d=\{1,3\}$, $b=\{2\}$ and $c=\{4\}$, with every terminal spoke of unit stiffness and each center of unit mass. Place unit internal springs $db,dc$ and attach any number of private leaves of different positive rates to $b$. This is a disk, with centers $b,c$ on opposite sides of the $d$ star. Every interior eigenvector that vanishes at the three centers must vanish at the leaves: distinct rates allow at most one nonzero leaf value and balance at $b$ excludes it. Thus the observable dimension grows by one per leaf while the leading rank stays three. Adding a positive spring $bc$ in the algebraic model violates step 2, so the resulting rational input is outside disk closure when the weights are rational. The contradiction uses the order-$z^{-3}$ term and holds for all choices of the private loads.

There is an obstruction to iterating (48) as an unrestricted disk test. Take three terminals, a two-site path between 1 and 2 and a second two-site path between 2 and 3. Each path has unit terminal leads, unit internal spring and unit masses on both interior sites. This exact disk has diagonal $S=\operatorname{diag}(1,2,1)$, hence three singleton groups. In (47) it has $H_{13}=0$ and $H_{12},H_{23}>0$ at every positive argument. The cofactor formula gives $(H^{-1})_{13}=H_{12}H_{23}/\det H>0$ even though this entry tends to zero at infinity. This inverse cannot be the clamped terminal pencil of a passive inner network with one center per group, since its off-diagonal is positive. Failure of the inverse condition is therefore inconclusive. The proof above works because all of the residual frequency dependence in (48) can be supplied at individual centers.

### Symbolic check of separating group sectors and the inverse condition

```python
import sympy as sp


def check_group_sectors():
    z = sp.symbols("z", positive=True)
    B = sp.Matrix([[1,0,1,0],[0,1,0,0],[0,0,0,1]])
    A = sp.eye(4)
    for cross in (0,1):
        graph = sp.zeros(8)
        def spring(i, j, weight):
            d = sp.eye(8)[:,i]-sp.eye(8)[:,j]
            return weight*d*d.T
        for i,j,k in ((0,4,1),(2,4,1),(1,5,1),(3,6,1),
                      (4,5,1),(4,6,1),(5,7,2),(5,6,cross)):
            graph += spring(i,j,k)
        pencil = graph+sp.diag(0,0,0,0,z,z,z,z)
        response = A-pencil[:4,4:]*pencil[4:,4:].inv()*pencil[4:,:4]
        representative = [0,1,3]
        H = (A-response).extract(representative, representative)
        Hinv = H.inv().applyfunc(sp.cancel)
        Kstatic = sp.Matrix([[4,-1,-1],[-1,2+cross,-cross],[-1,-cross,2+cross]])
        assert (Hinv-Kstatic-sp.diag(z,z+2*z/(z+2),z)).applyfunc(sp.cancel) == sp.zeros(3)
        assert (response-A+B.T*H*B).applyfunc(sp.cancel) == sp.zeros(4)
        minor = response[0,1]*response[2,3]-response[0,2]*response[1,3]
        assert sp.limit(z**3*minor,z,sp.oo) == -cross
        assert response.subs(z,0).rank() == 3

    # Two independent length-three paths sharing only the middle terminal.
    leads = sp.Matrix([[1,0,0],[0,1,0],[0,1,0],[0,0,1]])
    pair = sp.Matrix([[2,-1],[-1,2]])
    F = leads.T*(sp.diag(pair,pair)+z*sp.eye(4)).inv()*leads
    D = sp.diag(1,1/sp.sqrt(2),1)
    H = D*F*D
    far = sp.factor(H.inv()[0,2])
    assert H[0,2] == 0 and far.is_positive and sp.limit(far,z,sp.oo) == 0


check_group_sectors()
```

## 29. A spring inequality for disk limits with unbounded hidden spectra

Let $C^{\mathsf T}(\Lambda+zI)^{-1}C=A-W(z)$ be a minimal symmetric realization of the normalized target. For nonnegative terminal drives $u,v$, put $f=Cu$, $g=Cv$ in this Euclidean spectral space. Individual entries of these two vectors need not be positive. Let $\alpha,\gamma$ be the least and greatest target rates, $c_j=u^{\mathsf T}R_jv$, $c=\sum_j c_j$ and $J=\sum_j(\gamma-\lambda_j)c_j$. Write
\[
  M=\sum_{\alpha<\lambda_j<\gamma}(\gamma-\lambda_j)^2
            [u\ v]^{\mathsf T}R_j[u\ v].
\]
Every disk limit satisfies
\[
   c_1\ge0,\quad c\ge0,\qquad
    2\max(0,-J)^2\le c\bigl(\sqrt{M_{11}M_{22}}+M_{12}\bigr).           \tag{49}
\]
The drives can be quantified simultaneously by real quantifier elimination. The inequality applies also with arbitrary wiring. [R1, Appendix AK.1](../incorporated/bundle-ccef628/Q18-analysis.md#ak1-a-quantitative-rejection-with-full-rank-intermediate-residues) proves it for exact networks. Here the trial networks may carry arbitrarily large or small physical rates with nonzero spectral weight and have unbounded terminal-coupling norms. The extension gives a total closure decision for the compensated two-terminal inputs below.

**Controlling the trial generators.** Fix $x,y>0$, let $d=xu+yv$ and use $K_N,C_N$ for the physical clamped stiffness and terminal couplings. Use the following nonnegative trial columns, with integer $m\ge3$:
\[
 f_N=\left[m(K_N+mI)^{-1}\right]^3 C_Nu,\quad
 g_N=\left[m(K_N+mI)^{-1}\right]^3 C_Nv,\quad
 w_N=(1+\alpha)^m(K_N+I)^{-m}C_Nd .
\]
Set $h_N=xf_N+yg_N$ and $T_N=\gamma I-K_N$. Along a diagonal sequence taking the graph limit before $m\to\infty$, the Gram inner products of $f_N,g_N,T_N f_N,T_N g_N,w_N$ converge to the corresponding inner products of $f,g,(\gamma I-\Lambda)f,(\gamma I-\Lambda)g,P_\alpha Cd$. In fact each fixed filter, including its product by $\gamma-\theta$ where used, is bounded near zero and $O(\theta^{-2})$ at infinity. The products multiplied by $\theta(1+\theta)$ are continuous kernels for the compact measure of (6). On every target rate the cubic filter tends to one and the last filter isolates precisely $\alpha$. This proves the Gram convergence without bounding $\|K_N\|$ or $\|C_N\|$. It gives $c\ge0$ and the same slow filter applied separately to $u,v$ gives $c_1\ge0$.

In particular $f_N^{\mathsf T}T_Ng_N\to J$ and, with $r_N=T_Nh_N-(\gamma-\alpha)w_N$,
\[
          \|r_N\|^2\longrightarrow (x,y)M(x,y)^{\mathsf T}.
\]
Define $p_i=xf_{N,i}/h_{N,i}$ when the denominator is positive and zero otherwise. The exact algebraic identity of [R1, Appendix AK] reads
\[
 xy f_N^{\mathsf T}T_Ng_N =
 \sum_i h_{N,i}(T_Nh_N)_i p_i(1-p_i)
 +\sum_{i<j}(T_N)_{ij}h_{N,i}h_{N,j}(p_i-p_j)^2 .
\]
The second term is nonnegative since $K_N$ has nonpositive off-diagonals. In the first term the part using $w_N$ is nonnegative. The remaining multiplier has squared norm at most $xy f_N^{\mathsf T}g_N/4$, because $p_i(1-p_i)\le1/4$ and $h_{N,i}^2p_i(1-p_i)=xy f_{N,i}g_{N,i}$. Taking limits and applying Cauchy–Schwarz therefore gives
\[
    xyJ\ \ge\ -\tfrac12\sqrt{xy c}\,
                              \sqrt{(x,y)M(x,y)^{\mathsf T}} .
\]
For $J<0$, square and minimize over $x/y>0$, using the infimum
$2(\sqrt{M_{11}M_{22}}+M_{12})$ of the squared quadratic norm divided by $xy$. Zero diagonal entries are covered by limits. This proves (49).

**Two-terminal decision.** Suppose a single strictly positive terminal vector lies in the kernel of every strictly intermediate residue. There may be arbitrarily many such rates and either endpoint residue may be nonsingular. Subject to the elementary normalized and off-diagonal checks, disk closure is equivalent to
\[
           c_1\ge0,\qquad c\ge0,\qquad J\ge0
\]
for the two coordinate drives. Necessity follows directly from the pre-minimization inequality at the compensating vector. The positive pair and three-pole path construction of [R1, Appendix AK](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-ak-removing-the-fastest-mode-in-a-compensated-two-terminal-drive) proves sufficiency with finite exact disks. In particular **all three-rate two-terminal inputs with middle residue of rank one are decided**, including either sign of its cross coefficient and arbitrary outer ranks. If the middle cross coefficient is negative, the middle residue has a strictly positive kernel vector. If it is nonnegative, nonnegativity of $c_1$ and $c$ gives nonnegative partial cross sums, and the prefix construction of §21 applies. Consequently every two-terminal input of total proper dimension at most three is now decided in closure.

For example, at rates $1,2,3$ prescribe $R_1=\mathbf1\mathbf1^{\mathsf T}+e_1e_1^{\mathsf T}$, $R_2=t(2,-1)^{\mathsf T}(2,-1)$ and $R_3=(2,1)^{\mathsf T}(2,1)$, with constant diagonal fixed by the floating row sums. At $t=1$ the cross coefficients are $(1,-2,2)$, with $J=0$, and the finite path construction applies. At $t=5/4$ they are $(1,-5/2,2)$, with $J=-1/2$. The same middle compensator $(1,2)$ makes (49) reject even approximation. The cross impulse is strictly positive for every positive time in this negative example, since $1-5X/2+2X^2>0$ for real $X$.

There is a useful general reading of the proof. For any two nonnegative trial vectors $f_N,g_N$ obtained from nonnegative terminal drives by positive combinations of resolvent powers, their limiting spectral columns can be used instead of $Cu,Cv$ provided their Gram products with $T_N$ converge. An extra cubic filter tending to the identity on the target rates ensures this convergence. If $(\gamma I-\Lambda)(xf+yg)$ is a norm limit of similarly accessible nonnegative spectral columns, the first summand has asymptotically nonnegative lower limit and $f^{\mathsf T}(\gamma I-\Lambda)g\ge0$. To see this, take a fixed filter approximation to that vector first and then let its spectral error go to zero in the Cauchy–Schwarz bound. Thus testing a compensated pair need not require that the compensation be the projection onto a single slow mode.

### Symbolic check of the compensated bound

```python
import sympy as sp


def check_compensated_bound():
    x, y = sp.symbols("x y", positive=True)
    f, g = sp.Matrix([1,3,0]), sp.Matrix([2,1,1])
    T = sp.Matrix([[-2,1,0],[1,-1,2],[0,2,-3]])
    h = x*f+y*g
    p = [x*f[i]/h[i] for i in range(3)]
    diagonal = sum(h[i]*(T*h)[i]*p[i]*(1-p[i]) for i in range(3))
    off = sum(T[i,j]*h[i]*h[j]*(p[i]-p[j])**2
              for i in range(3) for j in range(i+1,3))
    assert sp.cancel(x*y*f.dot(T*g)-diagonal-off) == 0
    drive = sp.Matrix([1,2])
    for t, expected in [(1,0),(sp.Rational(5,4),-sp.Rational(1,2))]:
        mid = t*sp.Matrix([2,-1])*sp.Matrix([[2,-1]])
        assert mid*drive == sp.zeros(2,1)
        assert 2+mid[0,1] == expected and 1+mid[0,1]+2 > 0
        assert sp.sqrt(mid[0,0]*mid[1,1])+mid[0,1] == 0


check_compensated_bound()
```

## 30. Separating the sets of terminals reached by moving sites

This decomposition is valid at **every pole count**. Write $W=A-\sum_\ell R_\ell/(z+\lambda_\ell)$ and $L_\infty=A-\operatorname{diag}(A\mathbf1)$. If $W$ belongs to disk closure, the coefficients split as
\[
       R_\ell=\sum_S R_{S,\ell},\qquad R_{S,\ell}\succeq0,\qquad
             \operatorname{im}R_{S,\ell}\subseteq
                   \operatorname{im}R_\ell\cap\mathbb R^S .             \tag{50}
\]
Here $\mathbb R^S$ is the coordinate subspace of a nonempty terminal set $S$. Only nonzero families are retained. Draw one star per retained set, joined to every terminal of that set. These stars admit a simultaneous disk embedding. Put
\[
 D_S(z)=\sum_\ell R_{S,\ell}/(z+\lambda_\ell),\qquad
 W_S(z)=\operatorname{diag}(D_S(0)\mathbf1)-D_S(z).
\]
Every pair in $S$ has a proper coupling in $W_S$. For each $S$ the function $L_\infty+W_S$ on the original terminals belongs to disk closure, allowing disconnected limits. In particular, **when $A$ is diagonal**, membership is equivalent to existence of (50) with the indicated embedded stars and each $W_S$ in disk closure on its own terminals in the inherited order. A one-terminal response has the usual scalar interpretation. This equivalence localizes the unknown decision to complete proper interaction graphs, with real allocations of the coefficients shared between the local problems. An arbitrary total membership algorithm on rational local inputs alone would not justify quantifying over these real allocations.

**Positive propagation preserves support in the limit.** Use the positive shift $t$ and the matrices $X,P$ of §17, with negligible terminal masses set to zero. Fix $0<\delta<t$. Set $Z=(I-\delta P)^{-1}X$, $a=Z\mathbf1$ and $p_i=Z_{i:}^{\mathsf T}/a_i$ where $a_i>0$. All entries are nonnegative, the total $\sum_i a_i^2$ stays bounded, and
\[
  PZ\le Z/\delta,\qquad Pa\le a/\delta,\qquad
                         0\le P^j X\le\delta^{-j}Z.                     \tag{51}
\]
Take joint weak subsequential limits $\mu$ of the simplex measures with weights $a_i^2$, and $\nu$ on pairs $(p_i,p_j)$ with weights $a_iP_{ij}a_j$. Both marginals of $\nu$ are bounded by $\mu/\delta$. For any coordinate $u$ and continuous nonnegative $\phi$,
\[
 \int \phi(p)q_u\,d\nu(p,q)
                \le \delta^{-1}\int\phi(p)p_u\,d\mu(p).
\]
This is (51) for $PZ$ at each site. Domination of the corresponding finite measures extends the inequality to Borel indicators. On $\{p_u=0\}$ it gives $q_u=0$ almost surely for $\nu$. By symmetry and the finitely many coordinates, $\operatorname{supp}(p)=\operatorname{supp}(q)$ for $\nu$-almost every pair. Here support of a vector means its positive coordinate set. This argument separates different such sets even when their closures in the simplex meet.

Partition the limiting simplex by $E_S=\{p:\operatorname{supp}(p)=S\}$. To implement the labels on the finite sites, threshold all coordinates at $\epsilon>0$ and send $\epsilon\downarrow0$ through continuity levels of $\mu$ after the graph limit. At each fixed level the labels are continuous off a set of zero limiting marginal mass. In the limit of the levels they agree almost surely with the support labels for both measures. A diagonal subsequence therefore gives site indicators $J_S$ with the restricted $a_i^2$ measures tending weakly to $\mu|_{E_S}$ and
\[
                \sum_{\text{different labels }i,j}a_iP_{ij}a_j\to0 .
\]
For weak convergence one may diagonalize on a countable dense family of continuous functions. Labels of zero limiting mass can be kept with zero contributions.

For any column $b$ with $|b_i|\le C a_i$, the norm $\|[P,J_S]b\|$ tends to zero for fixed $C$. Indeed the squared norm is at most $C^2\sum_i(\sum_{j\ {\rm differently\ labelled}}P_{ij}a_j)^2$, bounded by $C^2/\delta$ times the displayed cross sum. Applying this to the columns of $P^jX$ and telescoping, using $\|P\|\le1/t$, gives
\[
                  P^jJ_SX-J_SP^jX\longrightarrow0                     \tag{52}
\]
for every fixed $j$. It applies to $a,P a,\ldots$ as well by (51). The geometric series for $P_-=(I-\delta P)^{-1}P$ has uniformly bounded operator-norm tails. Consequently the cross sum between any two distinct classes also tends to zero with $P_-$: apply (52)'s commutator argument to $a$ for each power and then bound the tail by $\|a\|^2$. For each class of positive limiting weight choose a fixed positive lower bound on the coordinates in $S$ attained on a subset of positive limiting weight. Sampling sites there in their assigned class, on disjoint physical site sets even when profile neighborhoods meet, gives the simultaneous stars by (35), at the physical shift $t-\delta$ as in §21. Indeed $Z$ is the mass-normalized terminal extension there, and $P_-$ is its mass-normalized Green matrix. The switched pair sum is bounded by a fixed multiple of the cross sum on the two sampled classes. Port-to-port conductances at that argument are uniformly bounded.

**Spectral splitting.** Write $X_S=J_SX$ and $g_\ell=(t+\lambda_\ell)^{-1}$. The polynomial $b(x)=\prod_\ell(x-g_\ell)$ satisfies $\|b(P)X\|_{\rm F}\to0$ by the ordinary Gram moment limits. Equation (52) passes this property to every $X_S$. The matrix spectral measures of $P$ on $X_S$ have bounded mass and compact support in $[0,1/t]$. Pass to weak limits. Integration of $b^2$ shows that these limits have weights $B_{S,\ell}\succeq0$ only at $g_\ell$. All mixed moments of different classes vanish by (52), hence $\sum_S B_{S,\ell}=g_\ell^2R_\ell$ by polynomial interpolation. The column $X_{S,:u}$ tends to zero in norm for $u\notin S$, by $X\le Z$ and the weak limits of the labelled measures. This proves (50) for $R_{S,\ell}=B_{S,\ell}/g_\ell^2$, including the range inclusion by positive semidefinite summation. Moreover (52) and geometric-series tails give $(I-\delta P)^{-1}X_S-J_SZ\to0$. Thus
\[
  \sum_\ell B_{S,\ell}/(1-\delta g_\ell)^2
          =\int_{E_S}pp^{\mathsf T}\,d\mu .
\]
For positive class weight every entry restricted to $S\times S$ on the right is strictly positive. Every pair there consequently has a nonzero proper coefficient. Section 21 shows that $S$ is a clique of the input proper graph, since $\int pp^{\mathsf T}\,d\mu=W'(t-\delta)$.

**Extracting one physical response.** For fixed class loads $q_S\ge0$ use $Q=\sum q_SJ_S$. The static Schur increment $X^{\mathsf T}Q(I+PQ)^{-1}X$ tends to
\[
                \sum_{S,\ell}\frac{q_S B_{S,\ell}}{1+q_Sg_\ell}.
\]
To verify the inverse, use as trial solution $\sum_S(I+q_SP)^{-1}X_S$. Each summand is concentrated on its own class up to $o(1)$ in Frobenius norm, by (52) and uniform polynomial approximation to the scalar inverse on $[0,1/t]$. Multiplying by $I+PQ$ now gives $X+o(1)$. Its inverse has norm at most $1+\|P\|\|Q\|$ by the identity in §24. This proves the formula, including for sets of differing rates and ranks.

Keep load $z$ on the chosen class and freeze all others at a constant load $q$. Correct the static diagonal grounding by the positive ground-state transform of §17 and then send $q\to\infty$. The displayed formula gives a physical limit whose constant off-diagonals at infinity are exactly those of $A$, with shifted proper term $-D_S(t+z)$. Its static row sums are zero. In detail the increment of a live class is $D_S(t)-D_S(t+z)$, and that of a frozen class tends to $D_S(t)$. The grounding correction only changes a constant diagonal. Thus the limit is $T_t(L_\infty+W_S)$, which identifies that diagonal as well. At fixed $q$ the inverse bound and resolvent identity give equicontinuity in $z$ on compact bands, so the pointwise formula converges uniformly there. After the graph limit, the frozen contribution is constant in $z$. A diagonal sequence therefore realizes the required band limit even for real coefficient allocations. The negative shift of §14 applies because all its measured poles have shifted rates $t+\lambda_\ell>t$. This establishes the claimed closure of $L_\infty+W_S$.

If $A$ is diagonal, the columns outside $S$ in this extracted limit vanish identically. Demote those terminals by (19) to get closure on $S$ alone, with its inherited cyclic order. On $S$, every distinct pair must have strictly negative static off-diagonal, since (18) would make a pair with zero static entry identically zero. For the converse, place each local approximant in a thin disk neighborhood of its own embedded star, with the given contacts on the rim. Different neighborhoods can meet just at shared terminals. Their responses add and the floating row sums give $W=\sum_S W_S$. Their union is connected since the global static matrix is connected and the local pieces connect their terminals. This proves sufficiency. For general $A$ the single-class extraction retains one copy of $L_\infty$ for each separate trial, which does not establish an additive allocation of that static network.

**A decision consequence at arbitrary terminal count.** Suppose $A$ is diagonal and the proper graph is triangle-free. For each proper edge $S$ form the available spaces $V_\ell(S)=\operatorname{im}R_\ell\cap\mathbb R^S$. If at most three rates have nonzero spaces on that edge, with middle space of dimension one when there are three, there is a total closure decision. In (50) enumerate the singleton and edge terms and test simultaneous star placement. Quantify each term's positive semidefinite matrices with sum $R_\ell$ and specified range. Singleton synthesis is scalar. For each edge with a genuine cross response, use the one-, two-, or three-rate two-terminal conditions of §§15, 20 and 29, with diagonal constant fixed by its own floating row sums. Enumerate the locally nonzero rates, including zero allocations on available spaces. The three-rate test is applicable because the middle local rank is at most one. Edges with no proper cross response can instead be allocated to singletons. All local conditions are semialgebraic. The necessity and sufficiency just proved justify the existential test over real allocations. Feasible algebraic allocations and finite exact modules exist on acceptance. In particular the number of distinct rates in the input can grow with the number of terminal pairs.

**Six-rate control.** On terminals $1,2,3$ use two proper edges $12,23$. On each put rank-one residues with local vectors $(1,1)$, $(2,-1)$ and $(2,1)$ in increasing rate order. Take rates $1,2,3$ on $12$ and $4,5,6$ on $23$, with $A$ diagonal fixed by static row sums. The range of each residue meets just its own edge among the allowable singleton and edge coordinate spaces. Thus every allocation in (50) is forced. Both triples have cross coefficients $(1,-2,2)$ and $J=0$ in §29. Each has an exact two-port disk, and the two fit together at terminal 2. If the middle residue on $12$ is multiplied by $5/4$, its $J$ becomes $-1/2$. Static connectivity and the positive leading cross sum persist. The forced allocation and §29 exclude all disk approximants for the modified input.

The following check constructs each accepted module as a three-mass path in parallel with a fast star. It also checks the forced allocation and the strict inequality after the change.

```python
import sympy as sp


def check_six_rate_support_split():
    z = sp.symbols("z", positive=True)
    eye = sp.eye(3)
    pair_vectors = [sp.Matrix(v) for v in ((1,1), (2,-1), (2,1))]
    for middle_scale in (1, sp.Rational(5,4)):
        target = sp.zeros(3)
        physical = sp.zeros(3)
        for start, base in ((0,1), (1,4)):
            ports = eye[:,start:start+2]
            rates = [base+j for j in range(3)]
            residues = [v*v.T for v in pair_vectors]
            if start == 0:
                residues[1] = middle_scale*residues[1]
            proper = sum((r/(z+k) for r,k in zip(residues,rates)),sp.zeros(2))
            constant = sp.diag(*(proper.subs(z,0)*sp.ones(2,1)))
            target += ports*(constant-proper)*ports.T
            for residue in residues:
                lifted = ports*residue*ports.T
                assert lifted.rank() == 1
                assert {i for i in range(3) if lifted[i,i]} == {start,start+1}
            J = sum((rates[-1]-k)*r[0,1] for k,r in zip(rates,residues))
            assert J == (2-2*middle_scale if start == 0 else 0)
            if middle_scale != 1:
                continue

            spectrum = sp.diag(*rates)
            left = sp.Matrix([1,2,sp.sqrt(2)])
            right = sp.Matrix([1,-1,1/sp.sqrt(2)])
            first, last = left/left.norm(), right/right.norm()
            residual = spectrum*first-first*first.dot(spectrum*first)
            basis = sp.Matrix.hstack(first,-residual/residual.norm(),last)
            assert (basis.T*basis).applyfunc(sp.simplify) == eye
            K = (basis.T*spectrum*basis).applyfunc(sp.simplify)
            assert K[0,2] == 0 and K[0,1] < 0 and K[1,2] < 0
            B = sp.Matrix.hstack(left.norm()*eye[:,0],right.norm()*eye[:,2])
            h = K.inv()*B*sp.ones(2,1)
            assert all(x.is_positive for x in h.applyfunc(sp.simplify))
            # Masses h_i^2, springs -h_i h_j K_ij, terminal leads h_i B_it.
            path = sp.diag(*(B.T*h))-B.T*(K+z*eye).inv()*B
            star = pair_vectors[2]*pair_vectors[2].T/2
            fast = sp.diag(*(star*sp.ones(2,1)/rates[-1]))-star/(z+rates[-1])
            physical += ports*(path+fast)*ports.T
        assert target.subs(z,0).rank() == 2 and target[0,2] == 0
        if middle_scale == 1:
            assert (physical-target).applyfunc(sp.cancel) == sp.zeros(3)


check_six_rate_support_split()
```
