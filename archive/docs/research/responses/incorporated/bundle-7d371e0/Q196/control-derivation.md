# Supplied diagnostic: portions and response amplitudes

This is the control stated in Q196-request-02. It is not a new transfer example or evidence that an unseen comparison was discovered.

## Exact native accounts

The portion account specifies

\[
S=\{(u,v,w)\in\mathbb R_{\ge0}^3:u+v+w=1\}.
\]

The response-amplitude account specifies

\[
Q=\{(a,b,c)\in\mathbb R_{\ge0}^3:a^2+b^2+c^2=1\}.
\]

The component names and the three pure landmarks are aligned. That information is compatible with more than one meaning for corresponding numerical marks.

## First relationship: exact contribution accounting

The map

\[
F:Q\to S,\qquad F(a,b,c)=(a^2,b^2,c^2)
\]

is a bijection. Its inverse is

\[
F^{-1}(u,v,w)=(\sqrt u,\sqrt v,\sqrt w).
\]

Nonnegativity makes each inverse square root unique. The respective normalization laws prove that both maps have the stated codomains, and squaring a nonnegative square root, or taking the nonnegative square root of a square, proves the two inverse identities. This relationship preserves all three contributions to the unit budget.

### When the laws force squaring, with separate component functions

Suppose an admissible contribution bridge must have the coordinatewise form

\[
(a,b,c)\longmapsto(f_1(a),f_2(b),f_3(c)),
\]

where each \(f_i:[0,1]\to[0,1]\) is monotone, fixes zero and one, and satisfies

\[
f_1(a)+f_2(b)+f_3(c)=1
\quad\text{for every }(a,b,c)\in Q.
\]

Define \(g_i(t)=f_i(\sqrt t)\). For every nonnegative \(s,t,r\) with \(s+t+r=1\),

\[
g_1(s)+g_2(t)+g_3(r)=1.
\]

For any \(x\in[0,1]\), use \((s,t,r)=(1-x,x,0)\) and \((1-x,0,x)\). Since each \(g_i(0)=0\), these equations give \(g_2(x)=g_3(x)\). Similarly, use \((x,1-x,0)\) and \((0,1-x,x)\) to obtain \(g_1(x)=g_3(x)\). Thus all three functions equal one monotone function \(g\).

For \(s,t\ge0\) with \(s+t\le1\), compare the equations for \((s,t,1-s-t)\) and \((s+t,0,1-s-t)\). Subtraction gives

\[
g(s+t)=g(s)+g(t).
\]

Because \(g(1)=1\), repeated addition gives \(g(1/n)=1/n\) and \(g(k/n)=k/n\). For any real \(x\in[0,1]\), rational numbers approaching \(x\) from below and above, together with monotonicity, imply \(g(x)=x\). Therefore

\[
f_i(a)=g_i(a^2)=a^2
\quad\text{for each }i.
\]

The uniqueness conclusion uses the coordinatewise form and the full contribution law. Pure landmarks and componentwise order alone do not imply it. Allowing arbitrary maps that mix components also changes the admissible class.

## Second relationship: jointly reported numerical readings

Directly comparing \((u,v)\) to \((a,b)\) is a relationship between projected observations, not a second bijection between full native triples.

For the portion account, the third reading is forced to be \(w=1-u-v\), so its possible first-two-reading pairs form

\[
T=\{(x,y)\in\mathbb R_{\ge0}^2:x+y\le1\}.
\]

For the amplitude account, the third reading is forced to be the nonnegative square root of \(1-a^2-b^2\), so the corresponding set is

\[
D=\{(x,y)\in\mathbb R_{\ge0}^2:x^2+y^2\le1\}.
\]

There is an exact directional implication

\[
T\subsetneq D.
\]

For nonnegative \(x,y\), if \(x+y\le1\), then

\[
x^2+y^2\le(x+y)^2\le1.
\]

Strictness is witnessed by \((x,y)=(2/3,2/3)\). The portion account would require

\[
w=1-2/3-2/3=-1/3,
\]

while the amplitude account permits

\[
c^2=1-4/9-4/9=1/9,
\qquad c=1/3.
\]

Thus raw pair feasibility transfers from portions to amplitudes, but not conversely. Swapping the account order reverses the direction of the transfer. It does not produce an equivalence.

### Full triple identity is a different claim

If a nonnegative triple satisfies both native laws under coordinatewise identity, then

\[
0=(u+v+w)^2-(u^2+v^2+w^2)=2(uv+uw+vw).
\]

Each summand is nonnegative, so at most one coordinate is positive. The sum condition makes that coordinate one. Therefore the full triple sets intersect only at their three pure states. The inclusion between the two projected pair sets must not be stated as an inclusion between the original triple sets.

## The selected numerical pair must keep an explicit meaning

The supplied two-panel figure keeps the same requested coordinates \(x=y=2/3\). The panels ask different questions:

| Interpretation | Portion-account request | Amplitude-account request |
| --- | --- | --- |
| Reported numerical magnitudes | \(u=v=2/3\) | \(a=b=2/3\) |
| Contributions to the unit budget | \(u=v=2/3\) | \(a^2=b^2=2/3\) |

In contribution coordinates, the amplitude account requires \(c^2=1-x-y\). Its projected set is the same triangle \(T\). The displayed point lies in different relations to the two native regions across these meanings.

Separately, the native amplitude state \((2/3,2/3,1/3)\) has the exact contribution correspondent \((4/9,4/9,1/9)\). Keeping that native state fixed while changing coordinates must move its plotted point from \((2/3,2/3)\) to \((4/9,4/9)\). That operation differs from keeping the requested numerical pair fixed, as the supplied figure does.

The figure displays the native regions and query point but no printed verdict. Its question is: for each account in each panel, can a nonnegative third native reading complete the selected request? The reviewer first predicts from the plotted marks. The native calculations above, or the exact script, then reveal the evidence.

## Grounding and an attainable separating observation

The two numerical readings agree at zero and one and preserve order on \([0,1]\). At an interior amplitude \(t\), their predictions are \(t\) and \(t^2\). For example, \(t=1/2\) gives \(1/2\) and \(1/4\).

If the designer has an apparatus or trusted record that calibrates both readings on the same preparation, a paired interior observation separates these two hypotheses. Merely computing their predicted observations is not performing that calibration. If the hypotheses range over all monotone calibrations, one observation generally does not determine the whole calibration; it only eliminates the candidates contradicted at that point.

When no joint calibration resource is supplied, the question of use can still select what is being compared: raw reported magnitudes or additive contributions. This selects a meaning for the mathematical query. It does not create an empirical identification of two physical phenomena.

## Decisions that do not require choosing a relationship

For single-coordinate attainability, either reading permits every value in \([0,1]\). At a requested value \(t\), direct raw readings have native completions

\[
(t,0,1-t)\in S,
\qquad(t,0,\sqrt{1-t^2})\in Q.
\]

The contribution reading instead uses

\[
(t,0,1-t)\in S,
\qquad(\sqrt t,0,\sqrt{1-t})\in Q.
\]

Consequently, a use restricted to whether one coordinate can attain any specified value in the unit interval can proceed without choosing between these interpretations. This invariance concerns the stated attainability decision, not equality of the associated native values or triples.

## Source and computation record

The native equations and the distinguished point are supplied by `Q196-request-02.md`. All mathematical claims above have explicit proofs. `control_check.py` uses exact rational arithmetic for the selected requests and completions. Its additional 2,401-point rational grid check is explicitly labelled as finite checking and is not used as a proof of the continuous statements.

`control_figure.py` generates `figures/control.png` and `figures/control.svg` with standard plotting tools. The nonstraight boundary is sampled at 2,001 angular coordinates for drawing; exact membership remains a native algebraic calculation. The script checks that visible SVG text prints none of the words `yes`, `no`, `feasible`, or `infeasible`, preserving the prediction-first presentation.

Reproduction:

```sh
python3 control_check.py
python3 control_figure.py
```
