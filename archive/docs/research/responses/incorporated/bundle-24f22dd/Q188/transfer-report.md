# Q188 second-designer transfer report

## Result and scope

The frozen guide led a second designer from a held-out nonlinear matrix brief
to a circular operating track. The figure lets the operator choose either of
two inequivalent matrices satisfying the stated request. Adding a native
inequality changes the permitted track to a semicircle. An impossible requested
value is refused. The implementation is `transfer.html`; its complete operator
instructions are also supplied separately in `transfer-operator.md`.

This result is a manually derived, exact finite-resolution interface for this
brief. It is not an automatic general compiler, a claim of optimal interface
quality, or a human usability study. The mathematical ideal track describes
the whole real family. The electronic device exposes a declared finite subset
and reports when a real-feasible request is unavailable at that resolution.

## 1. Independence record

The second designer first read the frozen `designer-guide.md`, then the
previously undisclosed `heldout_native_brief.md`. It did not inspect the primary
brief, figure, or implementation. The initial transfer design was written to
`transfer-design-frozen.md` before the primary designer was told the held-out
subject or the chosen interaction family.

The frozen files had these SHA-256 hashes:

| File | Hash |
|---|---|
| Guide | `a7169b44525e2e7c0cb7cae26bdebc55cd2062ffe4fb67124c1fd281e8a6d9e4` |
| Held-out brief | `97ead8eed24b2596c9a0e2505121b23db5153c8418ff7be17d37cdf67fba3ba1` |
| Initial transfer design | `162eaf803c8fd9dc94371ef0d7305426c96e8d19a8fe247294f65b0315bbb59a` |

The brief was selected deliberately by a separate model agent, not sampled
randomly. It specified a nonlinear continuous family and an ambiguous scalar
purpose. That author inherited the overall Q188 discussion. The second
designer had previously audited general ambiguity and comparison issues,
including recoverable state-space geometry. This is therefore a model-agent
holdout with known limits, not independent evidence about human invention or
absence of relevant prior knowledge.

The two changed-brief cases were read together with the held-out subject;
they were not separately revealed after the transfer design was frozen. The
subject itself was withheld from the primary designer until the circle design
was fixed. After that freeze, the primary designer requested an explicit
continuous-path certificate and suggested concatenating rational-chart paths
through the top seam. That suggestion was adopted and is recorded below as
post-freeze audit assistance. A separate reviewer later found a release-event
guard error; the second designer fixed it and added a regression test.

## 2. Native input and complete outcome relation

The native state is the entrywise specified matrix

\[
M=\begin{pmatrix}a&b\\b&d\end{pmatrix},\qquad
a+d=3,\quad ad-b^2=2,\quad M\succ0.
\]

The ordered basis is fixed. Two matrices related by a basis change remain
different states unless their entries are equal. The initial state is
\(\operatorname{diag}(1,2)\). Every continuous path through the specified family
is authorized. No metric, direction, or monotonicity requirement is supplied.
The task is to make \(b=2/5\).

Eliminate \(d\) using the trace equation:

\[
a(3-a)-b^2=2
\quad\Longleftrightarrow\quad
(2a-3)^2+(2b)^2=1.
\]

Define the observables

\[
u=a-d=2a-3,\qquad v=2b.
\]

Their feasible values form the unit circle. The inverse is

\[
a=\frac{3+u}{2},\qquad b=\frac v2,\qquad
d=\frac{3-u}{2}. \tag{1}
\]

Consequently this is a bijection between the native family and the circle;
there is no quotient by basis change. To verify the converse, substitute
\(u^2+v^2=1\) in (1): the trace is 3 and determinant is
\((9-u^2-v^2)/4=2\). Also \(1\le a\le2\), and

\[
\begin{pmatrix}x&y\end{pmatrix}M
\begin{pmatrix}x\\y\end{pmatrix}
=a\left(x+\frac ba y\right)^2+\frac2a y^2>0
\]

for every nonzero \((x,y)\). Thus positivity is checked directly.

For a general requested value \(b=c\), the outcome relation is

\[
v=2c,\qquad u^2=1-4c^2.
\]

There are no outcomes when \(|c|>1/2\), one when \(|c|=1/2\), and two when
\(|c|<1/2\). The two are distinguished by the sign of \(a-d\). No scalar
control for \(b\) alone can recover a unique native matrix in the last case.

For the specified \(c=2/5\), the two matrices are

\[
\begin{pmatrix}6/5&2/5\\2/5&9/5\end{pmatrix}
\quad\text{and}\quad
\begin{pmatrix}9/5&2/5\\2/5&6/5\end{pmatrix}.
\]

These results are given in this report for verification. They are not stored
as target answers in the figure and are omitted from the separate operator
instructions. The figure obtains every displayed entry by the same decoder.

## 3. Why this geometry and control follow

The task observable \(v=2b\) leaves a two-way ambiguity. Adding \(u=a-d\)
resolves it, and the feasible pair \((u,v)\) is a circle. This derives both
the two visible coordinate meanings and the closed track from the native
equations. The selected point denotes one matrix by (1).

The marker's vertical position controls \(b\). Its horizontal position
controls the diagonal difference, while the diagonal sum remains 3.
Moving right increases \(a\) and decreases \(d\) by equal amounts. The
operator can therefore predict the other diagonal's response before committing.
A horizontal line at \(v=2c\) states the purpose; its intersections with the
track expose the alternatives without choosing one. The route around the
circle is continuous, whereas the projection to \(b\) folds at the top and
bottom. Those two fold points are exactly the one-outcome cases.

This is an edit of matrix entries in the fixed ordered basis. It is not a
proof-preserving rearrangement, a selection in another view, or merely a
different basis for an unchanged matrix.

## 4. Complete exact device semantics

The figure uses generic points, a curve, axes, labels, pointing, and placement.
Native calculations use exact rational arithmetic. To obtain finitely many
exact snap targets, derive a rational chart on each semicircle by setting

\[
t=\frac{v}{1+|u|}.
\]

For \(-1\le t\le1\) and side \(s\in\{-1,+1\}\), solving this equation with
\(u^2+v^2=1\) gives

\[
u=s\frac{1-t^2}{1+t^2},\qquad
v=\frac{2t}{1+t^2}. \tag{2}
\]

Conversely, \(v/(1+|u|)=t\) for every value in (2). At \(t=\pm1\), both
sides denote the same point. This explicit equality is respected by the
device's sample identifiers.

The chosen resolution is \(t=k/120\), with integer \(-120\le k\le120\).
The full device has \(2\cdot241-2=480\) distinct native states. The left
semicircle has 241. The intended request is exactly selectable. Some other
native states are not: for example, \(b=1/4\) requires
\(u=\pm\sqrt3/2\), whereas every selectable state has rational entries.
The interface reports that resolution limitation separately from native
impossibility. It never treats an approximation as exact task success.

The SVG coordinate system is 640 by 480 units, with center \((320,240)\)
and radius 170. A pointer operation starts between 60% and 140% of that
radius. Subsequent pointer positions are projected radially to the unit
circle; the nearest allowed snap point is previewed. The center disk of
radius 12 has no direction and is guarded. A squared-distance improvement
of at most \(10^{-14}\) is treated as a tie; the fixed search order begins
at the top and moves counterclockwise. The preview prints the actual exact
native state, allowing
the operator to inspect this device choice before committing.

Only a release, click, or Enter key commits a matrix. The release position
is checked independently of earlier move events. A forbidden release leaves
the committed matrix unchanged. Arrow keys preview adjacent sample positions;
Escape cancels a preview. Undo returns to the previous committed matrix.
Changing the purpose alone leaves the matrix unchanged. Changing the native
brief resets to its specified initial matrix and is labelled accordingly.

Floating-point computation selects a sample identifier from screen input.
It is not used to establish native equality, determinant, positivity, or
target satisfaction. The sample identifier is decoded using integer
numerators and denominators, and every displayed fraction is reduced.

### Continuous authorization for each atomic commit

Let \(D_s(t)\) denote the matrix decoded through (2) and (1). For starting
\((s_0,t_0)\) and ending \((s_1,t_1)\):

- If \(s_0=s_1\), use \(D_{s_0}((1-r)t_0+rt_1)\), \(0\le r\le1\).
- If the signs differ, use \(D_{s_0}(t_0+2r(1-t_0))\) for
  \(0\le r\le1/2\), then \(D_{s_1}(1+(2r-1)(t_1-1))\) for
  \(1/2\le r\le1\).

All parameter values stay in \([-1,1]\). The two expressions agree at
\(r=1/2\), because both give \((u,v)=(0,1)\). Their denominators are
positive, so the path is continuous and legal at every real time. No
straight chord is treated as a native path. The chosen top-seam witness is
an explicit convention, not an inferred shortest path or a promise that
\(b\) changes monotonically. It proves reachability between every ordered
pair of selectable states. The export records which witness rule applies.

## 5. Changed briefs and guards

**Additional inequality.** The requirement \(a\le d\) is exactly \(u\le0\).
The permitted geometry becomes a left semicircle. Its two boundary points
are retained, and the right arc is visibly forbidden. Pointing right is
rejected rather than repaired to another matrix. For any two allowed snap
states, the same-side path above remains within the left semicircle. The
original task has one remaining outcome.

**Changed purpose.** The request \(b=3/5\) would require \(v=6/5\), outside
the circle. The figure reports that \(|b|\le1/2\) and makes no native
change. This is a consequence of the native equations, independent of the
device's finite resolution.

**Changed start and action.** The interaction contract is independent of the
initial sample. The exact verifier covers all 480 states. The continuous-path
proof applies to all 230,400 ordered pairs, and to all 58,081 ordered pairs
among the restricted variant's 241 states. These are theorem-coverage counts,
not counts of individually simulated JavaScript paths. The event-handler
test also selects a second start by a pointer position, performs a different
pointer action, and checks the resulting distinct native matrix.

## 6. Additional choices and fair accounting

The guide supplies a sequence of obligations, not all decisions needed to
finish this figure. The following additions were required and are charged
to this designer:

| Choice | Status |
|---|---|
| Observe diagonal difference and twice the off-diagonal | Manually selected from the native equations; the bijection is proved |
| Use horizontal and vertical screen coordinates for those readings | Physical calibration convention |
| Unit circle as operating track | Derived by eliminating the trace variable |
| Rational charts | Family-specific algebra derived above |
| Denominator 120 | Finite device-resolution choice |
| Radial projection and nearest sample | Declared Euclidean screen-input policy |
| Release-to-commit | Interaction convention; continuous witness supplied separately |
| Top seam for cross-side witness | Added after primary-designer audit; no endpoint preference |
| Colors, labels, hit regions, undo, and layout | Generic implementation work |
| Branch choice | Left to the operator; never inferred from the scalar purpose |

Direct symbolic editing can enter an entire symmetric matrix in one
transaction and run the same native checker. An exact completion solver can
return both solutions of \(u^2=1-4c^2\), let a user select one, and redraw.
Both can make the same native changes. The present difference is that the
recoverable feasible-value set supplies the track and its branch semantics,
so the operator acts on those relationships while seeing the coupled entries.

A supplied grammar with circle dragging, side selection, decoder (1), and
parameterization (2) can produce this figure too. Those meanings and formulas
must be charged as supplied resources if the grammar receives them. If it
receives the same native algebra and the same structural derivation rules,
there is no demonstrated advantage for this method over that equally capable
search. No runtime, usability, or description-length superiority is claimed.

## 7. Verification and corrections

Run:

```sh
node transfer-dom-verify.js
python transfer-verify.py
```

The Node test executes the actual script from `transfer.html` with an explicit
DOM test double. It verifies both target branches through pointer handlers,
preview versus commit, another start and action, the restricted-side guard,
native impossibility versus resolution limitation, invalid input, an invalid
release, keyboard boundary behavior, cancellation, commit, and undo. It also
checks that each of 721 allowed sample positions across the two briefs selects
its own identifier. These are handler tests, not browser input tests.

The independent Python checker reads all 480 states exported by that script
and verifies the original matrix equations, positivity, and exact readback.
It checks that the exported set equals the stated finite device set. It also
checks the polynomial numerator identities establishing circle membership,
trace, and determinant for every real chart parameter. The written proof
above supplies the positivity and continuity arguments. Thirty exact rational
path evaluations provide additional implementation checks; they are not used
as a substitute for the all-parameter identities.

The export checker validates the exact matrix, observables, canonical sample
identifier, and the declared continuous-path certificate's endpoints and rule.
It does not authenticate a historical interaction log. Five deliberately
corrupted sample/path metadata records are rejected.

An independent reviewer found that the original pointerup handler used its
last move-event preview without checking the release coordinates. A valid
pointerdown followed directly by a forbidden pointerup could therefore commit
the stale preview. The handler now processes the release position, and the
specific no-intervening-move regression passes. The reviewer also found
that a second pointer could previously move or release the first pointer's
drag. The handler now tracks its owning pointer identifier and ignores other
pointers' down, move, cancel, and release events until the operation ends.
An interleaved-pointer regression checks this correction.

`transfer-dom-results.json` records the handler results.
`transfer-device-states.json` records the actual generated states for the
independent native check. `transfer-initial.svg` was generated from the actual
renderer, then rasterized by Inkscape and visually inspected. The standalone
HTML browser test is supplied as `transfer-browser-verify.py`, but it could
not run in this environment: the installed Chromium launcher points to an
absent executable. No successful browser run or human operation is claimed.

## 8. Claim tested and scope left open

This application tests the following concrete claim: a second designer,
given the frozen relation-first procedure and a fresh native brief without
controls or renderer, can derive a warranted interaction family, identify
its ambiguous outcomes, make its control geometry recover the native state,
and implement guards and changed-brief behavior.

The evidence supports that claim for this matrix brief: the circle and
semicircle arose from the held-out equations, and the resulting native changes
are proved and executable. It does not establish that the guide determines
a unique design, that every native family admits such a low-dimensional
track, that the procedure is automatic, or that operators understand this
figure more readily than the equally informed baselines. Those stronger
claims are not conclusions of this transfer trial.
