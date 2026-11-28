# Q25-request-02 · Terminal-support decomposition

Section 30 separates arbitrary-rate limits by terminal support. For a diagonal high-frequency constant it gives an equivalence with local disk closure and a finite decision for a class of triangle-free inputs. The unrestricted decision remains unresolved.

[Round 02 request](../../archive/Q25-request-02.md) · [Sections 1–21](../incorporated/bundle-4b6fe12/Q25-analysis.md) · [Sections 22–26](../incorporated/Q25-analysis.md) · [Sections 27–29](../incorporated/bundle-eeef792/Q25-analysis.md)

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
