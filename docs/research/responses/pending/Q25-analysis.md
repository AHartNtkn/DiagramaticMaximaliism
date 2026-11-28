# Q25-request-02 · Two simple modes with a diagonal high-frequency constant

This supplement proves a finite two-mass decision for two independent rank-one residues on any number of terminals. The unrestricted multirate decision is open in this analysis. [Current request](../../open/Q25-request-02.md) · [Sections 1–21](../incorporated/bundle-4b6fe12/Q25-analysis.md) · [Sections 22–26](../incorporated/Q25-analysis.md)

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
