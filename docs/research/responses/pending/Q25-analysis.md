# Q25-request-01 and Q25-request-02 · Multirate closure

**Partial result.** A finite exact-disk search decides closure for any number of rates when each terminal sees at most one of them. The bound permits arbitrary static coupling between the terminal groups. Section 23 gives a necessary test at the opposite end of the spectrum and identifies the outstanding decision for interacting rates.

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
