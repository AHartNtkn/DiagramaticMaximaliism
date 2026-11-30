# Drawing reachability in a continuous state space

A reachability diagram can answer two different design briefs. One gives each state a fixed panel of scalar readings and compares states by comparing their panels coordinate by coordinate. Another draws the set reachable from a selected state and lets the user test a target against its boundary. The first brief can fail even when every finite sample admits two readings. For compact convex reachable sets, the second has an exact geometric certificate for every excluded target.

## A disk in which motion can only contract a state

Let the states be points x in the closed unit disk in the plane. An allowed operation multiplies x by a real number in [0,1]. The composite of any finite sequence of contractions is a contraction, so the reachable set is

$$
D(x)=\{t x\mid 0\le t\le1\}.
$$

Thus each unit direction gives one radial chain and the origin is below every state. This is a compact semialgebraic model. Each reachable set is a compact convex segment containing x. If y lies in D(x), then D(y) is contained in D(x). The segments vary continuously with the starting state. Pairing tx with tx′ gives the Hausdorff-distance bound $d_H(D(x),D(x'))\le \|x-x'\|$, including at the origin.

**Every finite sample has a two-reading panel.** Group its nonzero points by their ray. List the ray blocks in any order for the first reading, and in reverse block order for the second. Within each block list the points in increasing radius in both readings. If the origin is present, put it first in both lists. Use the two ranks as a point's readings. Points on one ray compare by radius. Points on distinct rays have opposite strict rank comparisons, so neither is declared reachable from the other. The method works for arbitrarily many sample points with the same two readings per point. The block order can depend on the sample.

**No finite panel of continuous readings works on the whole disk.** Suppose $f_1,\ldots,f_k$ did work, so that y lies in D(x) exactly when $f_j(y)\le f_j(x)$ for all j. Each reading is nondecreasing with radius along each ray. To each unit vector v assign the subset

$$
 S(v)=\{j\mid f_j(v)>f_j(0)\}.
$$

There are at most $2^k$ such subsets. Choose distinct unit vectors v and w with the same subset S. For j outside S, monotonicity gives $f_j(tw)=f_j(0)=f_j(v)$ throughout $0\le t\le1$. For every j in S, continuity at zero gives $f_j(tw)<f_j(v)$ for sufficiently small positive t. There are finitely many readings, so a single positive t works for them all. The panels would declare tw reachable from v. That point is on a different ray. This contradiction uses continuity only at the origin and applies to every finite number of readings, including continuous semialgebraic ones.

**What to draw.** Draw the segment from 0 to the selected x. A learner can specify a point on the segment by its contraction factor t. For x≠0 the point's factor is unique. To check a proposed target from coordinates alone, compute $t=(x\cdot y)/(x\cdot x)$ and verify $0\le t\le1$ and $y=t x$. At x=0 only y=0 is feasible, and every contraction factor produces it. The point, the command and the inclusion test have different semantics precisely in this degenerate case. The construction works without a convention for ranking or naming nearby directions.

## Three readings at a chosen geometric resolution (provably sharp)

Suppose the disk display must expose every impossible target at distance at least $\varepsilon \in (0,1]$ from the reachable segment. It can handle arbitrarily fine resolutions with **three** continuous semialgebraic gauges, and no fewer suffice. Read $r=\|x\|$; at $x \ne 0$ write $v = x/r$, $\lambda(r) = \min(1, 2r/\varepsilon)$ and $\delta = \varepsilon/8$. Define

$$
F_1(x)=\lambda(r)(2+v_1)+\delta r,\qquad
F_2(x)=\lambda(r)(2+v_2)+\delta r,\qquad
F_3(x)=\lambda(r)(2-v_1-v_2)+\delta r,
$$

with $F_1(0)=F_2(0)=F_3(0)=0$. Each reading is continuous at the origin and strictly increasing with radius along every ray, so every attainable target passes all three comparisons. Suppose $F_i(y) \le F_i(x)$ for $i=1,2,3$. Summing the three inequalities gives $6\lambda(r_y) + 3\delta r_y \le 6\lambda(r_x) + 3\delta r_x$, which forces $r_y \le r_x$ because $6\lambda(r) + 3\delta r$ is strictly increasing. If $r_y \le \varepsilon/2$, then $0 \in D(x)$ already puts $y$ within $\varepsilon$ of $D(x)$. Otherwise $r_x \ge r_y > \varepsilon/2$, so $\lambda(r_x) = \lambda(r_y) = 1$, and summing yields $v_y$ close enough to $v_x$ that $\operatorname{dist}(y, [0, x]) < \varepsilon$ (specifically, each coordinate excess $v_{y,i} - v_{x,i}$ is at most $\delta(r_x - r_y) \le \varepsilon/8$, bounding $\|v_y - v_x\| < \varepsilon$).

**Two readings never suffice.** Suppose $f_1, f_2$ were continuous isotone readings valid at resolution $\varepsilon \in (0,1]$. Apply the intermediate value theorem to the continuous function $h(v) = (f_1(v)-f_2(v)) - (f_1(-v)-f_2(-v))$ on the unit circle $S^1$: since $h(-v) = -h(v)$, some antipodal pair satisfies $f_1(v)-f_2(v) = f_1(-v)-f_2(-v)$. Whichever of $v, -v$ has the larger value of $f_2$ then also has the larger (or equal) value of $f_1$, so the panel declares it able to reach its antipode, even though $\operatorname{dist}(-v, [0, v]) = 1 \ge \varepsilon$.

The exact same construction generalizes to the closed unit ball $B^m$ in $\mathbb{R}^m$ with $\delta = \varepsilon/(2m^2)$ and the $m+1$ readings $\lambda(r)(m + v_i) + \delta r$ ($1 \le i \le m$) and $\lambda(r)(m - \sum_{i=1}^m v_i) + \delta r$, matching the Borsuk–Ulam lower bound $m+1$ for every $m \ge 1$ and every $\varepsilon \in (0,1]$. The proof assumes exact comparisons of the scalar readings; rounded screen displays require an additional error analysis.

## A separating line or plane for an excluded target

More generally let X be a compact semialgebraic subset of real m-space. Suppose the graph of D is semialgebraic, each D(x) is nonempty, compact and convex, and D varies continuously in Hausdorff distance. For a selected pair (x,y), take p to be the point of D(x) nearest to y. Existence follows from compactness and uniqueness from strict convexity of squared Euclidean distance on a convex set. The graph of p is specified by membership and comparison of squared distances with every z in D(x). For rationally specified inputs, real quantifier elimination constructs a semialgebraic formula for that graph.

The point p changes continuously with (x,y). For any convergent input sequence, compactness gives convergent subsequences of its nearest points. Hausdorff convergence puts each limit in D(x) and approximates each competing z in D(x) by points in the corresponding input sets. Passing to the limit in their distance inequalities makes every subsequential limit nearest to y. Uniqueness makes them all p.

If p=y, the target is attainable. Otherwise put $u=y-p$. For every z in D(x) the whole segment from p to z is available when minimizing distance to y. The one-sided derivative of squared distance along that segment gives $u\cdot(z-p)\le0$. Thus the hyperplane through p normal to u separates the whole reachable set from y, with strict gap

$$
 u\cdot y-\max_{z\in D(x)}u\cdot z=\|y-p\|^2>0.
$$

The unnormalized u varies continuously and vanishes on attainable pairs. Its normalization can lose continuity at the boundary. This construction supplies a pair-dependent witness and a checker. A further requirement to express membership by a domain-specific operation, such as giving actual mixing weights, requires a witness in that operation language. [A mixing witness and its checker](domain-problems/mixing/README.md)

When reachability is reflexive and transitive, y lies in D(x) precisely when D(y) is contained in D(x). For each fixed direction u, the support value $h_u(x)=\max_{z\in D(x)}u\cdot z$ is a continuous semialgebraic reading. The full family of directions compares the sets exactly. The disk example rules out replacing this family by *any* finite set of continuous scalar readings in general, even when a uniform finite-sample rank bound is given. It still permits the directly manipulable segment and the separating line through p.

## When a fixed-size continuous panel suffices across all resolutions

For general compact semialgebraic convex reachability domains with Hausdorff-continuous fibres and uniform finite-sample order dimension $d$, the [Q53 review](../archive/docs/research/addressed/Q53.md) establishes the following sharp picture:

- **Exact computable panels with no resolution loss:**
  - *Ambient dimension 1:* $D(x) = [a(x), b(x)]$ is captured exactly by the two continuous semialgebraic readings $(b(x), -a(x))$, with no finite-sample promise needed.
  - *All rational semilinear domains (arbitrary mixed fibre ranks):* Every compact rational piecewise-linear convex reachability domain—including compact rational polyhedral mixing and finite-group orbitope models—admits an **exact**, computable continuous rational piecewise-affine panel given by the support functions $h_v(x) = \max_{z \in D(x)} v \cdot z$ over the signed nonzero target normals $v$ of its defining linear inequalities, with no finite-sample promise needed.
  - *Finite-width preorders:* Finite width $w$ yields an exact continuous semialgebraic panel of $w$ readings.
- **Uniformly bounded panels across every positive resolution $\varepsilon > 0$:**
  - *Radial $m$-balls:* Exact sharp count $m+1$ for every $\varepsilon \in (0, 1]$.
  - *Constant-rank and full-ambient-rank domains:* Every domain whose fibres all share the same affine rank $r$ admits a common continuous semialgebraic count at most $(q+1)(d+1)$ (where $q = m(m+1)/2 + m$ encodes the affine $r$-plane), with an oracle-free per-resolution construction whose returned count stays uniformly bounded.
- **Normal forms and regularization:** At every $\varepsilon > 0$, passing from arbitrary continuous readings to continuous rational polynomial-maxima $(Tp)(x) = \max_{z \in D(x)} p(z)$ adds **zero** reading-count overhead. Dropping continuity for discontinuous semialgebraic readings saves at most a factor of $\dim X + 1$ (shifting $\varepsilon/2$ to $\varepsilon$).
- **Sharp obstructions:**
  - *Formula complexity must grow even when count stays bounded:* Both a 2-dimensional rational fence in $\mathbb{R}^5$ and an all-full-rank planar disk-cap domain have a fixed common count ($B = 6$) across all $\varepsilon > 0$, yet admit **no** finite exact semialgebraic realizer (even discontinuous) and **no** jointly semialgebraic family $f_i(\varepsilon, x)$ across $(0, \varepsilon_0)$. Fixed-template or bounded-degree certificate search is therefore incomplete.
  - *Semialgebraicity is essential:* Dropping only the semialgebraic hypothesis refutes the uniform-count conjecture—there is a compact, path-connected set $X \subset \mathbb{R}^3$ with Hausdorff-continuous convex ideals of rank $\le 1$ and finite-sample dimension $\le 5$ everywhere whose minimum continuous panel count grows without bound as $\varepsilon \downarrow 0$.

The only surviving open residual—nonlinear mixed-rank semialgebraic domains with discontinuous lower-rank traces $D(x) \cap \{z : \dim D(z) < r\}$ and uniform oracle-free computation of the numerical bound $B$—is [parked in the archive](../archive/docs/research/deferred/Q53.md) with an explicit reopening trigger.
