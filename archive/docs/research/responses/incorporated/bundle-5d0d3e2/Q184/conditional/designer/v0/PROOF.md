# Exact construction and replacement theorem

All premises come from `retained-public/NATIVE-SPECIFICATION.md`: a finite connected undirected resistor graph, three distinct fixed terminals A,B,C, positive rational resistances, rational potential clamps, internal zero-current balance, and the stated external-bench family. The complete runnable implementation is `instrument.py`; `check.py` independently compares its reduced readings with equations assembled from the original resistor lists.

## 1. Terminal current map

Let T=(A,B,C), and let J be the ordered list of internal junctions. For each resistor entry between u and v of resistance r, add 1/r to L_uu and L_vv, and subtract 1/r from L_uv and L_vu. Repeated endpoint pairs contribute once per resistor entry. This defines a symmetric rational Laplacian L with zero row sums.

Given terminal potentials v_T, internal balance is

\[
L_{JJ}v_J=-L_{JT}v_T.
\]

If J is nonempty, L_JJ is invertible. Indeed, extend a vector d on J by zero at T. Then

\[
d^T L_{JJ}d=\sum_{(u,v,r)}(d_u-d_v)^2/r.
\]

Zero energy forces equal values across every resistor. Connectedness and the zero terminal values force d=0. Thus L_JJ has trivial kernel. Rational elimination supplies the unique rational v_J.

Consequently the terminal currents entering the module satisfy

\[
I_T=\Lambda v_T,
\qquad
\Lambda=L_{TT}-L_{TJ}L_{JJ}^{-1}L_{JT}.
\]

If J is empty, define Lambda=L_TT. This convention needs no inverse of an empty physical system.

The code obtains the same Lambda without explicitly constructing a Schur complement: for each b in A,B,C, clamp all three terminals to the unit vector e_b and read the terminal-current vector. Linearity and uniqueness imply that this is column b of Lambda. The two zero-potential leads are clamped, not floating. This distinction matters: clamping only one lead yields constant potentials and zero currents throughout a connected passive module.

## 2. Three nonnegative pair conductances

Lambda is rational and symmetric by the displayed formula. Constant terminal potentials extend constantly to J and cause zero current, so Lambda has zero row sums.

For distinct a,b, consider the basis experiment e_b. Every internal potential lies between 0 and 1. To see this, the internal balance equation writes each potential as a positive weighted average of its neighbors. An internal maximum above 1 must equal every neighboring potential; repeating along the connected graph reaches a terminal with potential 0 or 1, a contradiction. The corresponding minimum argument excludes values below 0. At terminal a, held at 0, each current from a to a neighbor is therefore nonpositive. Hence Lambda_ab <= 0.

Define

\[
g_{AB}=-\Lambda_{AB},\quad
g_{AC}=-\Lambda_{AC},\quad
g_{BC}=-\Lambda_{BC}.
\]

These are nonnegative rational values. The readback is exactly

\[
\begin{aligned}
I_A&=g_{AB}(v_A-v_B)+g_{AC}(v_A-v_C),\\
I_B&=g_{AB}(v_B-v_A)+g_{BC}(v_B-v_C),\\
I_C&=g_{AC}(v_C-v_A)+g_{BC}(v_C-v_B).
\end{aligned}
\]

Thus a positive label g denotes an undirected resistor of resistance 1/g between that named pair. A zero label means that edge is absent. Symmetry and zero row sums show that these three labels determine every entry of Lambda.

The positive-labeled edges connect A,B,C. For any terminal vector v, let w be its unique extension satisfying internal balance. Then

\[
v^T\Lambda v=\sum_{(u,z,r)}(w_u-w_z)^2/r.
\]

The original graph's connectedness makes this zero precisely for constant v. If the positive-labeled triangle were disconnected, a vector constant on each of its connected parts but unequal between two parts would have zero triangle energy. That contradicts the equality of its current map with Lambda. Therefore the generated triangle, after omitting zero edges, is itself an eligible connected module.

## 3. Replacement theorem

For two eligible modules M and N, these conditions are equivalent:

1. Their ordered triples (g_AB,g_AC,g_BC) agree exactly.
2. Their terminal current maps Lambda_M and Lambda_N agree.
3. In every permitted external bench with the fixed A,B,C correspondence, replacing M by N leaves every outside reading unchanged.

The equivalence of 1 and 2 follows from symmetry and zero row sums.

For 2 implies 3, fix any allowed external resistor graph and potential clamps. Eliminate the module's internal junction potentials. In each balance equation at A,B,C, the module contributes exactly the corresponding entry of Lambda v_T. No other external equation depends on the module. Equal Lambda therefore gives the same rational equations for every unclamped external vertex. The public uniqueness argument gives the same external potentials. Every external resistor current is its unchanged endpoint-potential difference divided by its unchanged resistance. Every clamp current is the corresponding sum of incident external currents and, when the clamp acts at a terminal, its unchanged module current. Thus all stated outside readings agree.

This argument applies to floating terminals and to external resistors connecting terminal pairs or connecting terminals to further external vertices. It also applies separately to detached external connected parts. Replacement of one connected module by another preserves which external vertices are connected through A,B,C, so the condition of one clamp per connected part remains satisfied.

For 3 implies 2, contrapose. If the matrices differ, some column differs. Clamp all terminals to that column's unit vector. The current furnished by at least one of these clamps differs; this is an allowed outside reading. The code selects the first differing column in A,B,C order and returns both exact current vectors. In particular, an unequal g_AB can be witnessed by B=1,A=C=0, because the current at A is -g_AB. No enumeration of arbitrary benches is needed.

## 4. Stock equality and the initial vocabulary

The Q_old tuple for each of m1,m3,m4 is:

- Internal count 1; resistor-entry count 3.
- Resistance multiset {2,3,6}, each with multiplicity 1.
- Terminal degrees (1,1,1).

The Q_old tuple for each of m6,m7 is:

- Internal count 2; resistor-entry count 7.
- Resistance multiset {4 twice,5 once,6 twice,12 twice}.
- Terminal degrees (2,2,2).

These are equal-summary certificates for the entire supplied Q_old grammar because those four fields are exactly that grammar, including all three named terminal degrees and the complete multiset. No adjacency query is part of Q_old. Q0 adds the triangle labels immediately and distinguishes the unequal terminal maps in both groups. No failure of all Q0 readings is asserted.

The first catalog's exact ordered triples are:

| Module | g_AB | g_AC | g_BC |
|---|---:|---:|---:|
| m1 | 1/6 | 1/12 | 1/18 |
| m2 | 1/6 | 1/12 | 1/18 |
| m3 | 1/6 | 1/18 | 1/12 |
| m4 | 1/12 | 1/6 | 1/18 |
| m5 | 1/6 | 1/12 | 1/18 |
| m6 | 1/6 | 1/12 | 1/18 |
| m7 | 1/8 | 1/8 | 19/324 |

`python instrument.py catalog` reproduces the table. `python instrument.py compare m1 m3` gives the fully clamped witness A=1,B=C=0 with currents (1/4,-1/6,-1/12) and (2/9,-1/6,-1/18), respectively. Their equality of inventory readings does not survive Q0's new readings.

## 5. Checks and resource bounds

`python check.py` verifies the seven catalog triples, 280 original-versus-triangle primitive experiments, 120 original-versus-triangle external-bench experiments, all 21 catalog pair decisions, all 15 unequal-pair native witnesses, and rejection of an external connected part without a clamp. The 40 checked modules comprise the 7 supplied records, 3 explicit edge cases, and 30 deterministic designer-generated connected graphs. The test seed is 18405. These are finite software checks, not an exhaustive native family or a fresh respondent encounter.

The mathematical proof covers every eligible finite module and every permitted finite external bench. It does not cover dynamics, active elements, manufacturing variation, nonlinear behavior, lead permutation, or external access to original internal junctions; none belongs to the stated activity.

If a module has n internal junctions and m resistor entries, the implementation performs three dense n-by-n eliminations to construct the response matrix: O(n^3+m+n^2) exact rational arithmetic operations, up to a constant factor of three, and O(n^2+m) stored rational entries/native data. Bit cost depends on the sizes of intermediate integers. The program does not impose a fixed internal-junction limit. Available memory and run time remain finite. It does not promise an instant result for arbitrarily large input.

Once the three labels are known, replacement comparison is three exact rational comparisons. A reduced external bench solve depends on its number of external vertices, not on the original module's internal-junction count; `--check-native` deliberately performs a second solve using the original module. SVG dimensions expand for long exact labels and inventory strings. No digit is rounded away. Large catalogs and large exact labels require scrolling or zooming; exact JSON values remain available through the same supplied controls.

The SVGs were rendered with Inkscape and the supplied PNGs were visually inspected. No executable browser was available or used. Inkscape emitted environment warnings while returning success and creating the inspected images; no browser interaction or accessibility testing is claimed.
