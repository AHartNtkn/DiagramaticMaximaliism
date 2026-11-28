# Q25-request-01 and Q25-request-02 · Multirate closure

**Partial result.** A finite exact-disk search decides closure for any number of rates when each terminal sees at most one of them. The bound permits arbitrary static coupling between the terminal groups. Section 24 extends the decision to overlapping terminal supports when nonnegative drives separate invariant spaces with scalar rate or rank-one terminal coupling. Its four-rate examples give both verdicts. Section 25 proves that any two alternating proper couplings force a four-terminal clique at any number of rates. Section 26 uses this to decide all two-rate targets with no such clique, including signed faster coefficients on adjacent triples. With diagonal high-frequency constant and two independent rank-one residues, §27 proves that two positive interior masses suffice for every disk limit, even on a complete proper graph.

Sections 22 onward continue the notation and numbering of the incorporated response. Sections 14–21 there give the normalization, one-pole decision, two-pole decision on up to three terminals, and sparse interaction tests. The full multirate decision in Q25-request-02 would also finish Q25-request-01. [Round 01 request](../../archive/Q25-request-01.md) · [Current multirate request](../../open/Q25-request-02.md) · [Proofs and references for §§1–21](../incorporated/bundle-4b6fe12/Q25-analysis.md)

## 22. Arbitrarily many rates when each terminal sees at most one

There is a total disk-closure decision on the following input class, with arbitrary static couplings and any multiplicities. For each terminal $u$, at most one proper coefficient satisfies $(R_\ell)_{uu}>0$. Different terminals may see different rates. Positive semidefiniteness makes this a partition of the active columns into disjoint sets $T_\ell$, and each $R_\ell$ is supported on $T_\ell\times T_\ell$. Static springs can still connect these sets. The normalized connected target is in closure if and only if it has an exact disk with at most
\[
 h+2\binom h2(1+h^2)+s\,n(n+1)/2,\qquad
                     h=n+\binom n3,                                    \tag{44}
\]
vertices. The count includes massless wiring.

Use the positive frequency shift and matrices $P,X$ of §17 and put $g_\ell=(t+\lambda_\ell)^{-1}$ for the original rate $\lambda_\ell$. Let $X_\ell$ be $X$ with all columns outside $T_\ell$ set to zero, and $a_\ell=X_\ell\mathbf1$. The Taylor-coefficient identities in §21 imply
\[
 \|(P-g_\ell I)X_\ell\|_{\rm F}\to0,\quad
 X_\ell^{\mathsf T}X_\ell\to g_\ell^2R_\ell,\quad
 a_\ell^{\mathsf T}a_d,\ a_\ell^{\mathsf T}P a_d\to0\quad(\ell\ne d).
\]
Columns at inactive terminals tend to zero in norm. Nonnegativity shows that the total squared mass-root weight $a_i^2=(X\mathbf1)_i^2$ concentrates on sites dominated by a single group. More precisely, assign a site to a group maximizing $(a_\ell)_i$. On sites assigned elsewhere, $(a_\ell)_i^2\le\sum_{d\ne\ell}(a_\ell)_i(a_d)_i$. On sites assigned to $\ell$, $a_i-(a_\ell)_i$ tends to zero in summed squared norm by the same estimate for the other groups and the inactive-column bound. Thus one may use either the group weights and profiles $(a_\ell)_i^2,(X_\ell)_{i:}^{\mathsf T}/(a_\ell)_i$ or the actual weights and static profiles on its assigned sites when taking weak limits of bounded continuous statistics. For example the weighted squared difference of the profiles tends to zero there, by multiplying through by $a_i$ and using the group bounds.

Within each group (34) and (39) apply with $P,X_\ell,g_\ell$. Between different groups the total coupling weight tends to zero by $a_\ell^{\mathsf T}P a_d\to0$. The weak-probe test with (35) at the static argument of the shifted graph therefore gives simultaneous stars for finite selections from the union of the limiting supports. In the sampling proof one can use the group weights directly since $X$ dominates $X_\ell$ entrywise. Profiles with three or more positive coordinates are again isolated atoms, with at most $\binom n3$ of them in total.

Here are the changes to the construction of §19. Split the group-$\ell$ site measure into the isolated atoms and the remaining singleton and pair profiles. For any one such separated class, the columns $X$ restricted to its assigned sites satisfy (39) with $g_\ell$. Indeed within the group replace the indicator by a Lipschitz cutoff as in §17, then use the summed squared error on the other groups just proved and the uniform bound on $\|P\|$. This permits distinct fixed loads on all the classes in the selective grounding formula. Freeze all singleton and pair classes at load $s_0$ and send $s_0$ to infinity after the trial limit. A class of profile Gram $B=\int pp^{\mathsf T}d\mu_\ell$ contributes $B/g_\ell$ before the static diagonal correction. An isolated atom of mass $m_r$ contributes $z m_r p_rp_r^{\mathsf T}/(1+g_\ell z)$ when its mass is active. The two concentration properties in §19 follow with these constants, including the trials with only one isolated class active. The static row after the ground-state transform is recovered by the same mass-root cancellation.

Contract shrinking neighborhoods about the isolated profiles. For an atom from group $\ell$, the single-class trial now gives $\limsup G'_{rr}\le g_\ell/m_r$ by sending $z\to\infty$ in $z m_r/(1+g_\ell z)$. Distinct isolated supports remain incomparable, so the off-diagonal Green entries tend to zero as in §19. Series leaves bring their limiting diagonals to $g_\ell/m_r$ and §18 realizes the static marked limit. Restoring mass $m_r$ at each mark gives the exact core. Each discarded group-$\ell$ portion has coefficient $B/g_\ell^2$ and its factor stars use rate $1/g_\ell$ in the shifted graph. Their chords have simultaneous embeddings. For a pair-only profile the single-probe static test still forces zero static mutual conductance on any alternating pair. Equation (18) and nonnegativity of every group Gram show that the core also has zero static mutual conductance on those pairs. The polygonal cell construction of §19 restores all the stars. Inverting the shift then gives the normalized target exactly.

There are at most $h$ marks for §18, at most $\binom h2$ static pieces after thinning and at most $1+h^2$ springs per piece by its zero- or one-interior-mark reduction. Each spring introduces at most two vertices beyond the marks. Conic thinning uses at most $n(n+1)/2$ further stars per rate. This proves (44) and makes simple finite exact graph enumeration sufficient. Sections 4–5 and 14 handle the original slope, grounding, and disconnected static limit. Even if all rate groups have nonzero coupling through the same static massless region, the proof uses the actual disk and its Green matrix to impose simultaneous placement.

## 23. What the static reduction leaves open

For an additional necessary test on multirate inputs with diagonal $A$, let $S_0=\sum_\ell R_\ell$ after the slope has been removed. The high-frequency analogue of §15 gives
\[
    t(T_tW)(tz)\ \longrightarrow\
            \operatorname{diag}(S_0\mathbf1)-S_0/(1+z)
                 \qquad(t\to\infty).
\]
To check this, substitute each proper fraction in $T_tW$ and use $A=\operatorname{diag}(A\mathbf1)$. The convergence is uniform on each compact positive band. All the trials on the left belong to closure by physical scaling and (16), so $S_0$ must also admit the simultaneous star factorization (32). Unlike the slow residue, this test sums the coefficients of *all* measured rates.

The random update of §18 is specific to a static marked matrix. Take a single unit spring from a terminal to a hidden unit mass, optionally adding a direct rim spring to another terminal. At positive parameter $z$ the edge leverage for its stiffness update is $\ell(z)=1/(1+z)$. For deletion versus doubling, equation (40) requires deletion probability $(1-\ell(z))/2$ to preserve the expected response. The probabilities at $z=1$ and $z=2$ are $1/4$ and $1/3$. A single deletion-or-doubling choice cannot be unbiased at both samples. Section 19 uses (41) only after its reduction to finitely many static marks.

The unrestricted obligation is still to decide simultaneous disk closure when several rates occur at the same terminal and drive more than one terminal direction. Already for four or more terminals the two-rate argument provides local moment blocks whose arbitrary-wiring assembly need not fit in a disk. For three or more rates, a single group of sites can carry several interacting faster modes. The scalar action of the Green operator on that group's measured columns, used in (39), then need not hold. Neither the necessary profile tests nor the bounded-size results above supply a general positive witness criterion or an uncomputability reduction.

### Symbolic check of the two frequency limits

```python
import sympy as sp


def assert_zero_matrix(matrix, label):
    assert matrix.applyfunc(sp.factor) == sp.zeros(*matrix.shape), label


def check_two_rate_profile_limits():
    t = sp.symbols("t", positive=True)
    slow = t**2
    fast = slow + 3
    rates = sp.diag(slow, fast)
    # Eigenbasis of the clamped pencil, with two terminal columns.
    columns = sp.Matrix([[2, 1], [1, -1]])
    j = 1/t
    x = (j-t)*(rates+j*sp.eye(2)).inv()*columns
    p = t*(rates+t*sp.eye(2)).inv()
    for k in range(5):
        actual = (x.T * p**k * x).applyfunc(lambda value: sp.limit(value, t, 0))
        expected = columns.T*columns if k == 0 else columns[0, :].T*columns[0, :]
        assert_zero_matrix(actual - expected, "two-rate profile filter")
    z = sp.symbols("z", positive=True)
    constant = sp.diag(8, 5)
    target = constant - columns.T*(sp.diag(1, 4)+z*sp.eye(2)).inv()*columns
    shifted = t*(target.subs(z, t+t*z) - sp.diag(*(target.subs(z, t)*sp.ones(2, 1))))
    leading = columns.T*columns
    expected = sp.diag(*(leading*sp.ones(2, 1))) - leading/(1+z)
    assert_zero_matrix(shifted.applyfunc(lambda value: sp.limit(value, t, sp.oo))-expected,
                       "high-frequency pole coalescence")


check_two_rate_profile_limits()
```

## 24. Separating overlapping rates by nonnegative terminal drives

A terminal can see every pole while other terminal drives isolate invariant spaces of the response. The following test decides closure for some such inputs. It uses only algebraic data of the normalized target. Choose the shift $t=1$. Write $R_\ell=C_\ell^{\mathsf T}C_\ell$ with $C_\ell$ of full row rank. On $E=\bigoplus_\ell\mathbb R^{\mathrm{rank}(R_\ell)}$ let $G$ act as $g_\ell I$ on summand $\ell$, where $g_\ell=(t+\lambda_\ell)^{-1}$. Stack the $g_\ell C_\ell$ to form $U$ and put $r=\dim E$. For an orthogonal projection $\Pi$ write $U_\Pi=\Pi U$.

**Theorem.** Suppose $E$ is an orthogonal sum of nonzero $G$-invariant spaces $E_b$ with projections $\Pi_b$ satisfying both conditions below.

1. The vectors $G^j U d$ for $d\in\mathbb R^n_{\ge0}$ such that $Ud\in E_b$, and $0\le j<r$, span $E_b$.
2. On each $E_b$ either $G$ acts as a scalar or $U_{\Pi_b}$ has rank one.

For a normalized connected target with these data, disk closure is equivalent to exact disk realization on at most
\[
 h+2\binom h2(1+h^2)+(s+1)\left[\binom n3+r\bigl(1+n(n+1)/2\bigr)\right],
 \qquad h=n+\binom n3.                                                   \tag{45}
\]
Existence of the decomposition is decidable. Enumerate at most $r$ projections of given positive ranks, impose symmetry, idempotence, orthogonality, sum to the identity and commutation with $G$. For each block require a basis of the indicated vectors by enumerating their exponents and using an existential rank test on their drives. The scalar and rank alternatives are algebraic. Orthogonal changes of the chosen Gram factors preserve these tests. A failed decomposition test gives no verdict on closure. A successful test permits a finite graph search with real quantifier elimination at (45).

**Recovering spatial classes.** Start with shifted approximants as in §22. All inner products between fixed polynomial columns $p(P)Xd$ converge to those between $p(G)Ud$, by the Taylor identities $X^{\mathsf T}P^jX\to U^{\mathsf T}G^jU$ for $j\ge0$. Terminal mass can be set to zero at vanishing cost by the zero-slope argument of §14. For each $b$ choose a basis from condition 1 and let $S_b$ have these basis columns. Let $Y_b$ have the corresponding physical columns. Crucially $Y_b$ is entrywise nonnegative even if the chosen factors $C_\ell$ have negative entries. Put $w_b=Y_b\mathbf1$. For $b\ne c$ both $w_b^{\mathsf T}w_c$ and $w_b^{\mathsf T}P w_c$ tend to zero. Choose fixed matrices $K_b,D_b$ such that $GS_b=S_bK_b$ and $\Pi_b U=S_bD_b$. Expanding squared norms in the polynomial-column inner products gives
\[
      PY_b-Y_bK_b\longrightarrow0,\qquad
      X-\sum_bY_bD_b\longrightarrow0
\]
in Frobenius norm. Give each site to a block maximizing its entry of $w_b$, breaking ties by index, and let $J_b$ indicate its assigned sites. On sites assigned elsewhere $(w_b)_i^2\le\sum_{c\ne b}(w_b)_i(w_c)_i$. Thus $J_bY_b-Y_b\to0$ and $J_b X-Y_bD_b\to0$. The latter remains valid with signs in $D_b$. In particular with $a=X\mathbf1$,
\[
      (J_ba)^{\mathsf T}P(J_ca)\to0\qquad(b\ne c).
\]
This follows by substituting the $Y_b$ approximations and using the reducing spaces in the limiting inner product. Here and below $\|P\|\le1/t$ uniformly.

Use the actual static harmonic probabilities $p_i=X_{i:}^{\mathsf T}/a_i$ and site weights $a_i^2$, ignoring zero weights. Pass to weak limits on the compact simplex for the measures of the finitely many blocks. A scalar block satisfies $(P-g_b I)J_bX\to0$. Thus the displacement estimate (34), with weights $J_ba$, separates any two distinct profile neighborhoods with disjoint closures in this block. In a rank-one block the limiting Gram is $U_{\Pi_b}^{\mathsf T}U_{\Pi_b}$, which is nonzero by condition 1. As it is the integral of $pp^{\mathsf T}$ against that block's measure, the measure is supported on its one-dimensional range. The simplex meets that line in exactly one probability vector $p_b$. This yields one class for this entire block.

For any finite selection of distinct profiles in a scalar block, or the sole profile of a rank-one block, apply the two-probe sampling argument (35). Within each scalar block use (34). Across blocks use the displayed cross-block estimate, which bounds the restricted sum because every physical summand is nonnegative. Choose positive-measure neighborhoods with the incident terminal coordinates bounded below. The independent samples are from disjoint sets of sites, by block assignment even when the profiles in different blocks coincide. The expected path-meeting bound for each independent pair of leads tends to zero. Thus all selected stars admit a joint disk embedding. Two distinct selected centers sharing three terminals are impossible, since adding a vertex outside the disk adjacent to those three terminals would give a $K_{3,3}$ subgraph. Consequently there are at most $\binom n3$ profiles with at least three positive entries, counted with their block labels, and their supports are pairwise incomparable. In each scalar block these profiles are isolated atoms since all other profiles lie on the closed one-skeleton of the simplex.

**Independent loading.** Split each scalar block into its isolated atoms of support size at least three and a residual class for its singleton and pair profiles. Implement this with disjoint fixed neighborhoods around the atoms whose closures miss the other support points. Each resulting indicator $J_e$ selects columns $X_e=J_eX$ with $(P-g_bI)X_e\to0$. Indeed one can replace the neighborhood indicator on block $b$ by a Lipschitz function equal to it on a neighborhood of the limiting support. The weighted error tends to zero. Equation (39), applied to $J_ba,J_bX$, proves the assertion, also for the residual class by subtraction. Keep a rank-one block as one class.

For fixed nonnegative class loads $q_e$ put $Q=\sum_e q_eJ_e$. The limiting increment of the loaded response over its free static value is the sum of matrices $F_e(q_e)$, where
\[
 F_e(z)=
 \begin{cases}
     z B_e/(1+g_b z), & B_e=\lim X_e^{\mathsf T}X_e
                      \quad\text{for a scalar class},\\
     z U_{\Pi_b}^{\mathsf T}(I+zG)^{-1}U_{\Pi_b},
                      &\text{for a rank-one block}.
 \end{cases}
\]
For clarity, on a scalar class $(I+P Q)X_e=(1+g_b q_e)X_e+o(1)$. On a rank-one block $(I+P Q)Y_b=Y_b(I+q_e K_b)+o(1)$ by the assignment and invariance estimates. $I+q_eK_b$ is invertible by similarity to a positive definite operator. These trial solutions give the inverse actions up to $o(1)$ because
\[
 (I+P Q)^{-1}=I-PQ^{1/2}(I+Q^{1/2}P Q^{1/2})^{-1}Q^{1/2}
\]
has norm at most $1+\|P\|\|Q\|$. Substitute in $X^{\mathsf T}Q(I+P Q)^{-1}X$ and use orthogonality to obtain the sum. In particular the inverse applied to $X$ agrees up to $o(1)$ with $X$ on classes with load zero, even when other classes have different fixed loads. Every rank-one block has $F_e(z)=f_e(z)p_bp_b^{\mathsf T}$, where $f_e(z)=\mathbf1^{\mathsf T}F_e(z)\mathbf1$ is a positive sum of functions $z/(1+g_\ell z)$. An isolated scalar atom also has this form. Each such $d_e=f_e(\infty)$ is finite and positive.

**The disk bound.** Call a class large if it consists of an atom with at least three positive coordinates. Freeze the other classes at a common static load and take that load to infinity after the approximant limit. As in §19, subtract the diagonal static grounding by the physical ground-state transform. Writing $L_t=(T_t W)(0)$ and $D=\sum_{\rm other}F_e(\infty)$, this gives free static limit $L_c=L_t+D-\operatorname{diag}(D\mathbf1)$. For any selection of large classes whose masses are retained the limit is $L_c+\sum_{\rm retained}F_e(z)$. Their mass concentrates at their respective original profiles. Indeed for each fixed freezing load the mass-root static harmonic matrix on retained sites after the ground-state transform is the restriction of $(I+P Q)^{-1}X$, just estimated. Multiplication by the transformed mass root cancels the division by the ground state. Taking a diagonal sequence makes these assertions hold jointly for the free static network and the finitely many single-class trials, uniformly on compact positive bands by §3 or by a diagonal choice on increasing bands.

Contract the disjoint neighborhoods of the large profiles in the harmonic drawing, as in §§16 and 19. For $n=2$ there are no such profiles. For $n\ge3$ the estimate (37) and clipping proof of §19 give free response $L_c$ in the limit. Testing the uniform drive with mark $e$ pinned and the other marks free on the single-class trial gives $\liminf 1/G'_{ee}\ge f_e(z)$ for each $z>0$. Hence $\limsup G'_{ee}\le1/d_e$, and the same clipped-energy estimate gives the limiting marked harmonic row $p_e$. Incomparability of distinct large supports now gives $G'_{eu}\to0$ by the hitting inequality of §19. Series leaves bring the limiting diagonal to $1/d_e$. Section 18 realizes the resulting finite marked static form with at most $h+2\binom h2(1+h^2)$ vertices, also covering the case of no large marks. At each large mark attach the scalar load $d_e f_e/(d_e-f_e)$ from §16. Its effective increment is $f_e(z)p_ep_e^{\mathsf T}$.

For a remaining rank-one class use its single probability and the same scalar load at a new center with leads $d_e(p_e)_i$ to its one or two terminals. Its response is
\[
 d_e\bigl(\operatorname{diag}(p_e)-p_ep_e^{\mathsf T}\bigr)
       + f_e(z)p_ep_e^{\mathsf T}.
\]
For a residual scalar class use conic Carathéodory on its compact set of singleton and pair profiles to split $B_e$ into at most $n(n+1)/2$ terms, and use this formula term by term. All chosen chords are jointly noncrossing by the star test. For any two terminals alternating with a chosen chord the single-probe static argument of §17 forces their mutual entry in $L_t$ to be zero. Monotonicity and the off-diagonal sign then make that entry of $T_tW$ identically zero. The increments of the separate classes are entrywise nonnegative, so their individual cross entries and their limits at infinity vanish on this pair. In particular the corresponding entry in $L_c$ is zero. Section 19's polygonal-cell assembly embeds these one- and two-terminal modules along the chords of the core, including multiple modules on the same chord. The scalar loads have only private leaves, which can be placed beside their center. The sum restores exactly $T_tW$.

There are at most $r$ blocks and at most $\binom n3$ large marks. Each scalar load uses a center and at most $s$ private leaves by the interlacing calculation of §16. Counting even already existing large centers again gives (45). The exact inverse shift of §14 restores $W$ with the same bound. The converse follows by using the exact disk at every precision.

**Four-rate controls.** For four terminals in order take $p=(1,1,1,0)^{\mathsf T}/3$, $q=(1,0,1,1)^{\mathsf T}/3$ and put $f(z)=z/(z+1)+z/(z+3)$, $j(z)=z/(z+2)+z/(z+4)$. Use the static $2(\operatorname{diag}(p)-pp^{\mathsf T})+2(\operatorname{diag}(q)-qq^{\mathsf T})$ and the increment $f pp^{\mathsf T}+j qq^{\mathsf T}$. Drives at 2 and 4 respectively generate the first and second two-dimensional blocks under $G$, because the two eigenvalues in each block are distinct and both coefficients are nonzero. Terminals 1 and 3 each see all four poles. The two stars fit in the triangular cells $123$ and $134$, with private loads given by §16. On five terminals instead take $p=(1,1,1,1,0)^{\mathsf T}/4$ and $q=(1,1,1,0,1)^{\mathsf T}/4$ with the same formulas. Drives at 4 and 5 again generate the two blocks. Both positive-mass profiles see terminals $1,2,3$, contradicting joint star embeddability. This rejects uniform approximation for every normalized static part on these five-terminal proper data.

### Symbolic check for the four-rate controls

The positive check constructs the four interior vertices and eliminates their full physical pencil. It also checks the nonnegative drive criterion from the input residues in both examples.

```python
import sympy as sp


def check_overlapping_rates():
    z = sp.symbols("z", positive=True)
    rates = [1, 3, 2, 4]
    for n, first, second in [(4, (0, 1, 2), (0, 2, 3)),
                             (5, (0, 1, 2, 3), (0, 1, 2, 4))]:
        p, q = [sp.Matrix([sp.Rational(int(i in support), len(support))
                           for i in range(n)]) for support in (first, second)]
        groups = (p, p, q, q)
        # Residue of z/(z+lambda) in the convention of the request is lambda.
        g = sp.diag(*(sp.Rational(1, 1 + rate) for rate in rates))
        u = g * sp.Matrix.vstack(*(sp.sqrt(rate) * v.T for rate, v in zip(rates, groups)))
        left = u[:, next(iter(set(first) - set(second)))]
        right = u[:, next(iter(set(second) - set(first)))]
        basis = sp.Matrix.hstack(left, g*left, right, g*right)
        assert basis.rank() == 4 and basis[:2, 2:] == sp.zeros(2)
        assert basis[2:, :2] == sp.zeros(2)
        assert u[:2, :].rank() == u[2:, :].rank() == 1
        if n == 5:
            assert len(set(first) & set(second)) == 3
            continue
        graph = sp.zeros(8)
        mass = sp.zeros(8)
        target = sp.zeros(n)

        def spring(i, j, k):
            graph[i, i] += k
            graph[j, j] += k
            graph[i, j] -= k
            graph[j, i] -= k

        for idx, (v, a, b) in enumerate(((p, 1, 3), (q, 2, 4))):
            center, leaf = 4+2*idx, 5+2*idx
            f = z/(z+a) + z/(z+b)
            target += 2*sp.diag(*v) + (f-2)*v*v.T
            for i, weight in enumerate(v):
                if weight:
                    spring(i, center, 2*weight)
            # The one-port 2*f/(2-f) equals m*z + k*z/(z+pole).
            total = sp.Integer(a+b)
            k = 2*(a-b)**2/total**2
            pole = 2*a*b/total
            mass[center, center] = 4/total
            spring(center, leaf, k)
            mass[leaf, leaf] = k/pole
        pencil = graph + z*mass
        response = pencil[:n, :n] - pencil[:n, n:]*pencil[n:, n:].inv()*pencil[n:, :n]
        assert (response-target).applyfunc(sp.cancel) == sp.zeros(n)
        assert target.subs(z, 0).rank() == n-1


check_overlapping_rates()
```

## 25. Where proper couplings can cross at arbitrary rates

Let $H$ have the terminals as vertices, with edge $ij$ when some proper residue has a nonzero $ij$ entry, in either sign. If the normalized target is in disk closure and two edges of $H$ alternate, **all six pairs of their four endpoints belong to $H$**. In particular if $H$ has no four-vertex clique, all its straight polygon chords are noncrossing. The assertion imposes no restriction on the rate count.

Use the joint measure of §21 at $t-\delta$. Its probability profiles see precisely cliques of $H$, and every proper edge has a support profile seeing both ends. For two alternating edges choose such a profile for each. If their four endpoints do not form a clique, there is a missing pair $u,v$ with one endpoint on each edge. The two profiles must be distinct. In small neighborhoods of the first and second profile their $u$- and $v$-coordinates respectively are bounded below. The sum of the nonnegative Green weights between these neighborhoods tends to zero because it is bounded by a constant times $Z_{:u}^{\mathsf T}P_-Z_{:v}\to-W''_{uv}(t-\delta)/2=0$. The two-probe bound (35) now embeds both stars simultaneously, which would give disjoint paths between alternating terminal pairs. This contradiction proves the assertion.

There is also a static constraint on **every proper chord $ab$ crossed by no proper chord**. For any alternating terminal pair $u,v$, a profile seeing $a,b$ misses at least one of $u,v$, since $uv$ is not proper. The single-probe estimate of §17 at $t-\delta$ applies to $Z$ after normalizing its row to a probability. It gives $W_{uv}(t-\delta)=0$. In particular $A_{uv}=0$ for the constant at infinity since this entry has no proper coefficient. Finally $L_A=A-\operatorname{diag}(A\mathbf1)$ is a circular planar static response for every normalized disk limit, by the static circular minors as $z\to\infty$.

## 26. Two rates when no four terminals are pairwise properly coupled

Under the stated graph hypothesis there is a total decision, with arbitrary numbers of terminals and arbitrary ranks of the two residues. The test below accepts exactly the disk limits. Every accepted normalized target has an exact disk. Write the proper coefficients as $P,Q$ in increasing rate order $\alpha<\beta$, with $W=A-P/(z+\alpha)-Q/(z+\beta)$. Assume the usual normalized input conditions, including static force balance and connectedness.

1. Require noncrossing chords for $H$, static circular planarity for $L_A$, and $A_{uv}=0$ on every pair alternating with a proper chord.
2. Seek a decomposition of $(P,Q)$ into the following terms, extended by zero outside their labels. At each singleton allow two nonnegative coefficients. On each edge allow two positive semidefinite matrices $P_e,Q_e$ with $P_e$ and $P_e+Q_e$ entrywise nonnegative. On each triple of pairwise adjacent vertices allow **one** term of any of the forms
   \[
      (0,0),\quad (0,cc^{\mathsf T}),\quad (aa^{\mathsf T},T)
   \]
   with $c>0$ or $a>0$ on the triple as applicable, $T\succeq0$, and $aa^{\mathsf T}+T$ entrywise nonnegative.

The second step is a finite real feasibility test. Both the signs and the allowance for a signed faster cross coefficient are important.

**Necessity.** Section 25 proves step 1. Use the common slow and fast moment measure $\nu$ of §20, with slow profile $p$ and nonnegative row $\xi$. Its slow Gram is $P$ and the Gram of $\xi$ is $P+Q$. A missing proper pair has zero entries in both Grams. Thus almost surely the support of $p$ (where defined) and the support of $\xi$ are each a clique of $H$. By (43), where $v>0$ the latter support is contained in the former. Group this region by the support of $p$, of size at most three. In each group the resulting matrices $P_E,Q_E=S_E-P_E$ are positive semidefinite, and $P_E$ and $S_E$ are entrywise nonnegative. For a given triple there is at most one limiting slow profile positive on that triple by §20's joint stars. Hence the slow Gram on a triple, if nonzero, has the required form $aa^{\mathsf T}$.

It remains to allocate the fast Gram on $v=0$. Split it by the support of $\xi$, again of size at most three. Singleton and pair contributions can be added to their respective faster matrices. For a triple already carrying slow Gram, add its fast-only positive semidefinite, entrywise nonnegative contribution to $T$. For a triple with no slow Gram, the integrated three-by-three matrix is doubly nonnegative. Its nonnegative triangular factorization from [R1, Appendix D.3](../incorporated/bundle-ccef628/Q18-analysis.md) uses at most one vector positive on all three labels. Give that vector to the triple and allocate the other factors to the edges and singletons. This yields precisely step 2.

**Sufficiency and joint embedding.** Each singleton is synthesized with private leaves. Each edge is synthesized with diagonal constant by [R1, Appendix D] as in AD.2, including vanishing local residues or static cross entry. Each triple is synthesized with diagonal constant in a three-terminal disk by [R1, Appendix AD.1](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-ad-complete-three-terminal-decision-for-two-visible-rates) or by one fast star. These local constant diagonals are uniquely fixed by floating static row sums. It remains to place these modules and the static response $L_A$ in the prescribed disk.

Draw the convex polygon, and cut it along all non-rim edges of $H$. A proper triple bounds an entire triangular cell. Every side is a rim edge or a cut, and strict convexity leaves no other polygon vertex in that triangle. Different proper triples therefore have disjoint open interiors. For $n=2$ only the edge and singleton constructions are needed.

Choose a finite static disk for $L_A$ by the circular planar response theorem, taking limits or disconnected boundary blocks in its non-strict version. Split it into its direct terminal edges and its connected components after deleting the terminals, with incident leads restored. The attachment set of each piece is a clique for nonzero static mutual conductance, by strict positivity of the interior Green matrix of a connected piece. Positivity precludes cancellation between pieces. Therefore no attachment pair crosses any cut by step 1. The convex hull of the attachments lies in a closed cell, with either incident cell available for a hull contained in a cut. Assign the piece to one such cell. The union of pieces assigned to a cell inherits a disk embedding in the cell's terminal order. In a cell that will contain a proper triple replace the union by at most three static rim springs, using its three-terminal static Laplacian. Its entries fix the three spring stiffnesses and its zero row sums fix the diagonal. In every other cell keep the embedded static union. These constructions allow narrow collars along the sides. Put each triple module in its triangular cell, each edge module in a side collar and each singleton module in a terminal sector. They share only prescribed terminals. If $n=2$ the static response is just one possible spring in parallel.

The sum of the proper coefficients is $(P,Q)$. The static module supplies exactly the off-diagonals of $A$ and all other constant matrices are diagonal. Floating static row sums force the full constant to equal $A$. All retained vertices meet a terminal by a path and the normalized static rank ensures connectedness. The disk realizes $W$ identically. Quantifier elimination in step 2 and the static minors decide membership. Positive instances also admit the graph enumeration for arbitrary precision specified in round 01.

**Order-sensitive control.** On terminals $1,2,3,4$ put two unit interior masses in each of the triangles $123$ and $143$. In either ordered triple $(a,b,c)$, one site attaches by unit springs to $a,b$, the second by a spring of stiffness two to $c$, and they join by a unit spring. The clamped block is $\left(\begin{smallmatrix}3&-1\\-1&3\end{smallmatrix}\right)$, with rates $2,4$. In local coordinates the two coefficients are the outer squares of $(1,1,2)/\sqrt2$ and $(1,1,-2)/\sqrt2$. The polynomial coefficient is diagonal. The proper graph has just the edge $24$ missing, and step 2 takes precisely the two triangle terms. In the order $1,2,3,4$ the construction is an exact disk. Keep the same rational terminal matrix and change the order to $1,2,4,3$. The proper edges $14$ and $23$ now cross, and their endpoints include the missing pair $24$. Section 25 excludes every sequence of trial disks in this order. Thus the cyclic order changes the verdict even with the same masses, rates and signed residue data.

### Symbolic check for the change of cyclic order

```python
import sympy as sp


def check_triangle_cells():
    z = sp.symbols("z", positive=True)
    stiffness = sp.zeros(8)
    slow = sp.zeros(4)
    fast = sp.zeros(4)
    for k, (a, b, c) in enumerate(((0, 1, 2), (0, 3, 2))):
        x, y = 4+2*k, 5+2*k
        for i, j, weight in ((a,x,1), (b,x,1), (c,y,2), (x,y,1)):
            direction = sp.eye(8)[:,i]-sp.eye(8)[:,j]
            stiffness += weight*direction*direction.T
        u = sp.eye(4)[:,a]+sp.eye(4)[:,b]
        v = 2*sp.eye(4)[:,c]
        slow += (u+v)*(u+v).T/2
        fast += (u-v)*(u-v).T/2
    pencil = stiffness + sp.diag(0,0,0,0,z,z,z,z)
    actual = pencil[:4,:4]-pencil[:4,4:]*pencil[4:,4:].inv()*pencil[4:,:4]
    target = stiffness[:4,:4]-slow/(z+2)-fast/(z+4)
    assert (actual-target).applyfunc(sp.cancel) == sp.zeros(4)
    assert target.subs(z,0).rank() == 3 and fast[0,2] < 0
    # The alternating pairs for an ordered quadruple are its two diagonals.
    def both_diagonals_proper(order):
        i, j, k, l = order
        return all(slow[u,v] != 0 or fast[u,v] != 0 for u,v in ((i,k),(j,l)))
    assert not both_diagonals_proper((0,1,2,3))
    assert both_diagonals_proper((0,1,3,2))
    assert slow[1,3] == fast[1,3] == 0


check_triangle_cells()
```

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
