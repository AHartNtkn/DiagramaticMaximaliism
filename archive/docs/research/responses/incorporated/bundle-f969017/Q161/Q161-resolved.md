# Q161 resolved: deriving a refinement operation from laws and a task

## Result and scope

There is a concrete answer for an infinite family of sources: real vectors subject to rational affine laws, read through finitely many native affine measurements with arbitrary requested accuracy. From the laws, measurement formulas and requested predicates, the construction below derives:

1. which predicates can be determined by those measurements;
2. a finite set of exact identities relating each requested predicate to measurements;
3. the exact interval of still-compatible values of each observable predicate;
4. a choice of the next native measurement and its requested accuracy;
5. a graphical address for that operation and a finite certificate for stopping;
6. a schedule that does not spend forever refining a zero-valued predicate while another predicate has a positive witness.

The construction receives neither a drawing partition nor a refinement tree. It performs rational linear algebra on the source specification. Its next-operation rule optimizes an explicitly defined, one-step uncertainty reduction per declared probe charge. It does **not** claim a globally minimum total decision cost.

The results distinguish finite-stage soundness, success on every legal name of a specified source, and a common bound over a class. The two controls in the request are settled separately. Restrictions on another source are stated at the end. The unrestricted demand for an effective compiler that always resolves arbitrary program-defined sources is impossible; §12 gives the reduction.

All claims about the construction are proved here. The accompanying Python programs use exact rational arithmetic, generate independent examples and reader traces, and check returned certificates without reading the simulator's hidden state. References identify the external comparison results, not purported proofs of this particular compiler.

## 1. What a finite panel is allowed to assert

Fix a source specification, an immutable selected record and its version, and a task. Let a finite transcript be

\[
h=((q_1,o_1),\ldots,(q_t,o_t)),
\]

where each operation includes its native address and parameters. Define

\[
C(h)=\{s:s\text{ satisfies the source laws and every report and access dependency in }h\}.
\]

All reports concern the same selected record. Dependencies include nesting, immutable prefix extension, equality between measurements, and restrictions on legal operations. A tuple of independently plausible reports is not necessarily jointly legal.

If \(W(s)\) is the set of acceptable answers or witnesses for that selected record, stopping with \(w\) is sound exactly when

\[
\boxed{w\in\bigcap_{s\in C(h)}W(s).}\tag{1}
\]

For a single-valued task this says that the answer is constant on \(C(h)\). For a witness task, different states may have different witness sets while admitting one common witness. Requiring equality of their entire witness sets would be unnecessarily strong.

**Indistinguishability lemma.** Suppose a legal source name produces finite transcripts for which the intersection in (1) is empty. No sound strategy using just those operations can stop along that name. This applies to adaptive strategies: states admitting the same reports give the strategy the same history, hence the same next decision. Extra calculation or enlarged pixels do not remove a compatible state. Deduction can establish that a proposed state was never in \(C(h)\), or prove a stopping condition without a new report; that deduction is work and must be charged.

The lemma supplies an impossibility criterion. It is not an algorithm for calculating \(C(h)\), finding a witness or drawing a panel. The following family makes these steps effective.

## 2. Native affine contract

The unknown state is \(\theta\in\mathbb R^d\), belonging to one selected immutable record \((s,v)\). The input gives rational data

\[
A\theta=b,
\qquad q_j(\theta)=h_j\theta\quad(1\le j\le m),
\qquad f_i(\theta)=\beta_i+c_i\theta\quad(1\le i\le k).
\tag{2}
\]

The affine solution set is assumed nonempty; rational elimination checks this. Constant terms in native measurements can be moved into the known endpoint offsets, so writing \(q_j\) linearly loses no affine case.

Each probe has a stable native identifier. Requesting \((s,v,j,n)\) returns closed rational bounds

\[
q_j(\theta)\in I_j=[l_j,u_j],\qquad u_j-l_j\le2^{-n}.
\tag{3}
\]

Successive reports for the same probe are nested and concern the same \(\theta\). Arbitrary nonnegative levels are directly requestable. The source can instead require intermediate levels, but those intermediate acquisitions then have to be executed and charged; the implementation here uses direct requests.

The input also declares positive fixed probe charges \(a_j\). These are the native charges used by the next-probe score. Acquisition latency, endpoint encoding lengths, exact arithmetic, graphical updates and certificate checking are accounted for separately in §8. An accuracy condition alone does not bound these costs.

Supported tasks are:

- the three-valued exact sign of one \(f_i\);
- a native label \(i\) such that \(f_i>0\), with eventual success required when such a detectable witness exists;
- the least native label with \(f_i>0\), requiring evidence that every earlier value is nonpositive.

For the two witness tasks, when no existence promise is imposed, `none_positive` is an allowed certified output exactly when every \(f_i\le0\). Thus the output relation is explicit: return a qualifying native label, or prove that no label qualifies. Termination is only claimed on the classes specified below; boundary cases may admit neither finite result under the available access.

An optional existence promise or a known gap is an additional source law. Claims below about the **bare affine family** do not silently incorporate such promises.

The simulator's rational \(\theta\) is stored separately from the planner input. The planner sees only (2), its task, and reports obtained through (3). Knowing a rational fixture when explaining a trace does not give the planner rational-literal access to its unknown values.

### What the input supplies and the construction chooses

| Supplied by the native contract | Derived or chosen by the construction |
|---|---|
| Source equations, task predicates, stable native identifiers | Observable predicates; exact identities; dominance between witness predicates |
| Native measurement formulas and accuracy/nesting rules | Which measurement to request, and at what accuracy |
| Native costs and any access dependencies | An explicit next-operation score and a fair schedule |
| Original selected record/version; ordering if the task asks for the first label | Persistent addresses of the form \((s,v,j,n)\); proof that returned labels refer to that record |
| Optional existence/gap laws | Their consequences for stopping |
| No graphical partition or refinement tree | Interval panels, dependency edges, highlighted next operation and certificate text |

Colors, layout and interval glyphs are presentation choices. The mathematical construction determines their meanings and the address that a click issues. It does not claim that source laws uniquely determine typography or geometry.

## 3. Deriving the finite certificate language

### 3.1 Eliminate the source laws

Rational elimination produces a particular solution \(\theta_0\) and a matrix \(N\) whose columns are a basis of \(\ker A\):

\[
\theta=\theta_0+Nz.
\]

Set \(r_j=h_jN\), \(d_j=h_j\theta_0\), \(g_i=c_iN\) and \(t_i=\beta_i+c_i\theta_0\). Then

\[
q_j=d_j+r_jz,\qquad f_i=t_i+g_iz.
\]

Let \(R\) have rows \(r_j\), and let \(r=\operatorname{rank}R\).

**Observability theorem, bare affine family.** A predicate value \(f_i\) is determined by the exact vector of all native measurement values iff

\[
g_i\in\operatorname{rowspan}R.
\tag{4}
\]

If (4) holds, solve \(g_i=\sum_j\mu_jr_j\). This gives an identity

\[
f_i=\kappa+\sum_j\mu_jq_j,
\quad c_i=\eta A+\sum_j\mu_jh_j,
\quad \kappa=\beta_i+\eta b.
\tag{5}
\]

The coefficients are rational. A checker verifies the two rational equalities in (5).

If (4) fails, linear algebra gives a rational vector \(w\in\ker R\) with \(g_iw\ne0\). The original-coordinate vector \(Nw\) satisfies

\[
A(Nw)=0,\quad H(Nw)=0,\quad c_i(Nw)\ne0.
\]

For any compatible \(\theta\), the states \(\theta+\tau Nw\), \(\tau\in\mathbb R\), have identical values of **every** native measurement while \(f_i\) takes every real value. Thus no finite or infinite sequence of these probes can determine its sign over this family. A new probe detecting that direction, a restricting source law, or a less demanding output is necessary. This is an access obstruction, not slow convergence.

If \(g_i=0\), (5) has \(\mu=0\): \(f_i=t_i\) is a known rational constant. Its sign is answered by rational arithmetic before requesting a measurement.

For the executable missing-access example, the source has coordinates \((u,v)\), only \(U=u\) is measurable, and the task is the sign of \(v\). The direction \((0,1)\) proves the obstruction even at the displayed fixture \(v=0\). Adding a \(V=v\) interval probe restores observability but still does not guarantee a zero verdict on every name. Adding that probe together with a known zero-or-gap law does guarantee a verdict. Alternatively, a valid exact source law \(v=0\) supplies the zero certificate immediately, or the output can be the still-compatible sign set \(\{-,0,+\}\).

### 3.2 Enumerate measurement bases, not source states

Enumerate every subset \(B\) of \(r\) native probe rows that is a basis of \(\operatorname{rowspan}R\). There are at most \(\binom mr\) such subsets. For every observable target, solve its unique expression in that basis and extend its coefficient vector by zeros outside \(B\). Deduplicate equal vectors. Call the resulting finite set \(D_i\).

For \(r=0\), the empty basis gives the constant identity. Enumeration is finite even though the permitted source states form an uncountable set. The identities, their dependencies and their certificate syntax are obtained from rational equations, not supplied by an author as refinement rules.

For \(\mu\in D_i\), interval arithmetic in (5) gives

\[
L_{i,\mu}=\kappa+\sum_j\min(\mu_jl_j,\mu_ju_j),
\qquad
U_{i,\mu}=\kappa+\sum_j\max(\mu_jl_j,\mu_ju_j).
\tag{6}
\]

Use all identities for the displayed target interval:

\[
J_i=[L_i,U_i],\qquad
L_i=\max_{\mu\in D_i}L_{i,\mu},\quad
U_i=\min_{\mu\in D_i}U_{i,\mu}.
\tag{7}
\]

Every native interval is nested. Consequently every lower bound in (6) rises, every upper bound falls, and every \(J_i\) is nested. Changing which identity is preferred cannot invalidate an earlier warranted bound.

### 3.3 These displayed scalar intervals are exact

Assume all probes have finite bounds and the reports are jointly compatible. Let

\[
P=\{z:l-d\le Rz\le u-d\}.
\]

For observable \(g_i\), maximizing \(g_iz\) over \(P\) is a feasible bounded linear program. Its dual is

\[
\min_{p,q\ge0}\ (u-d)^Tp-(l-d)^Tq
\quad\text{subject to}\quad R^T(p-q)=g_i^T.
\tag{8}
\]

Linear-programming duality gives equal attained optima. This is the sole standard optimization theorem used here; [Boyd and Vandenberghe, §5.2.4](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf) states the linear-programming case.

Choose an optimal dual solution with the fewest positive entries. If its signed support rows are dependent, a nonzero perturbation preserves the dual equality. Both sufficiently small signs of that perturbation preserve nonnegativity. Optimality forces its objective slope to be zero. Move in one direction until a positive entry becomes zero. This contradicts minimal support. The signed support is therefore independent, and cannot use both \(+r_j\) and \(-r_j\) for one probe. It extends to an enumerated basis. Its objective is exactly the corresponding upper bound in (6). Apply the same argument to \(-g_i\) for the lower bound.

Thus

\[
\boxed{J_i=f_i(C(h))}\tag{9}
\]

for the bare affine family. Endpoint attainment and convexity show that every intermediate scalar value is compatible too. For an unobservable predicate its image is \(\mathbb R\), by the invisible-direction argument. Different predicates' displayed intervals are **not** independent Cartesian factors: the source still satisfies all equations and all measurement relations.

With additional disjunctive promises, (7) remains a sound interval before applying those promises; it need not be their exact joint projection. The gap and existence rules below are stated explicitly rather than silently assuming that they were handled by affine elimination.

## 4. Deriving the next probe and accuracy

Write \(w_j=u_j-l_j\). For a target currently needing further evidence define

\[
\Delta_i(w)=\min_{\mu\in D_i}\sum_j|\mu_j|w_j.
\tag{10}
\]

This is the smallest width of a single derived interval expression. The actual displayed width \(U_i-L_i\) can be smaller. The distinction matters: (10) is the proved progress measure, not a claim that the measurements are independent.

For each native probe \(j\), calculate the hypothetical half-width vector \(w^{(j)}\) and

\[
G_{ij}=\Delta_i(w)-\Delta_i(w^{(j)}),
\qquad
j_*\in\arg\max_j\frac{G_{ij}}{a_j}.
\tag{11}
\]

Break ties by the stable native probe identifier. A positive score exists whenever \(\Delta_i>0\). Request

\[
n_* =\min\{n\ge0:2^{-n}\le w_{j_*}/2\}.
\tag{12}
\]

The oracle returns a nested interval of at most half the current width. If it returns a smaller interval, retain that improvement. If a current interval is a singleton, its score is zero and it is not queried by (12).

Equations (10)–(12) derive a native operation, not a division of pixels. The graphical instruction is: **open the highlighted probe row; retrieve the interval for \((s,v,j_*,n_*)\); replace that row's bounds; recompute the warranted target intervals and stopping proof.** Merely enlarging a row issues no query and changes no bound.

### Progress theorem

Let \(C_a=\sum_j a_j\). For a minimizer \(\mu^*\) in (10),

\[
G_{ij}\ge\tfrac12|\mu_j^*|w_j,
\qquad \sum_jG_{ij}\ge\tfrac12\Delta_i.
\]

Therefore the selected score satisfies \(G_{ij_*}/a_{j_*}\ge\Delta_i/(2C_a)\). Actual nesting and the requested width imply

\[
\Delta_i'\le\Delta_i-G_{ij_*}
\le\Delta_i\left(1-\frac{a_{j_*}}{2C_a}\right).
\tag{13}
\]

After a cumulative declared probe charge \(W\) spent refining that target,

\[
\Delta_i\le\Delta_{i,0}\exp[-W/(2C_a)].
\tag{14}
\]

Queries selected for another target only shrink the intervals, so cannot increase this bound. To drive a target from uncertainty \(D>\epsilon\) to \(\Delta_i\le\epsilon\) costs at most

\[
2C_a\log(D/\epsilon)+a_{\max}.
\tag{15}
\]

The last term allows the final discrete query. Formula (11) is an exact maximization of this one-step guaranteed reduction per declared charge **among the construction's halving alternatives**. The native menu permits higher precision requests too; (11) does not optimize over all legal \((j,n)\). It is not an approximation theorem for globally optimal query plans, actual endpoint-dependent reduction, or full bit cost. A costly direct probe can have the only immediate gain while several cheap probes would work together; the rule makes no contrary claim.

### Competing targets without starvation

Use phases \(\epsilon_t=2^{-t}\), beginning at \(t=0\). At a phase, visit remaining task obligations in native label order. Refine an obligation only while \(\Delta_i>\epsilon_t\), and check all stopping rules after every report. Once all remaining obligations meet that phase's tolerance, halve the tolerance.

An interval with \(U_i\le0\) permanently discharges an any-positive candidate as nonpositive. A positive target discharges its sign obligation. For the first-positive task, once a positive label \(j\) is known, only still-undecided labels earlier than \(j\) need further work. Its positive certificate is retained.

Every phase has finite work by (15). Thus a zero target cannot prevent eventual examination of a different target. If some observable \(f_i(\theta)=\gamma>0\), then as soon as \(\Delta_i<\gamma\),

\[
L_i\ge f_i(\theta)-\Delta_i>0,
\]

so the any-positive task terminates. No oracle-name-specific rate is needed for this conclusion.

### Dominance can remove a task obligation before measuring

In the bare affine family, \(f_i\le f_j\) for every state iff \(g_i=g_j\) and \(t_i\le t_j\). If their free linear parts differ, a direction makes the difference arbitrarily positive or negative. The criterion is therefore exact for this family.

For any-positive witnesses, remove a dominated label while recording its implication to a retained label; break equality ties deterministically. Positive witnesses remain available after this pruning. Do not use this pruning for a task that asks for the **first** positive label.

If an existence promise says some \(f_i>0\), and a retained label dominates all others, that label is already a witness. If several labels are equal greatest values, choose the first native label. Its finite proof uses the promise and the derived inequalities; no measurement is required. A one-predicate existence promise likewise settles its sign or first-positive task immediately. Example: \(b=a+1\), with at least one of \(a,b\) positive, implies \(b>0\). Charging an interval search for this deduction would charge work that was never needed.

## 5. Stopping rules and exact limits

For the bare affine family, (9) gives the following complete scalar stopping rules at each panel:

- \(L_i>0\): positive;
- \(U_i<0\): negative;
- \(L_i=U_i=0\): zero;
- otherwise: display all signs met by \(J_i\), and continue if the task requires one sign.

A positive witness certificate names its original native label and supplies an identity achieving a positive lower bound. A first-positive certificate additionally supplies, for each earlier label, an identity whose upper bound is nonpositive. A zero certificate may use two different identities giving lower bound zero and upper bound zero. The witness checker needs no hidden source value.

Non-singleton reports can jointly certify zero. For example, with probes \(U=u,V=v,S=u+v\), reports \(U,V\in[0,1]\) and \(S\in[-1,0]\) force \(u=v=0\). Thus the obstruction is not “finite intervals never prove equality.”

**Worst-name zero obstruction.** Let an observable \(f_i\) be nonconstant on the affine solution set, and suppose its actual value is zero. Choose legal nested rational reports with each actual probe value strictly between the endpoints at every level. Such names exist, by choosing successively smaller rational neighborhoods. For every finite transcript, a sufficiently small perturbation along a law-preserving direction on which \(f_i\) changes leaves all acquired probe values within their intervals. Both positive and negative values remain compatible. Hence no method restricted to these reports can guarantee an exact-zero verdict on all names of this state.

This proves a limit for **all** allowed finite sequences of native refinements on the chosen interior name. It does not infer impossibility merely because one displayed trace was truncated.

For an observable predicate with a known gap \(f_i=0\) or \(|f_i|\ge\delta\), intersect the scalar interval with the permitted sign classes. An interval of width less than \(\delta\) meets at most one class, giving a uniform sign rule including zero. For a first-positive task, observability and a gap for each relevant predicate make the earlier-zero obligations decidable too. A gap alone does not make an invisible direction observable.

Without that gap, first-positive success is guaranteed when a positive observable predicate exists and every earlier predicate is observable and strictly negative; more generally, a finite positive certificate and finite certificates of every earlier predicate's nonpositivity suffice. At earlier zero values, success on every legal name need not hold. §6 gives an explicit obstruction and a repair.

## 6. Independently specified examples and reader traces

All fractions below are exact. Initial intervals are actual level-0 reports and are charged. Subsequent centered reports in these fixtures are generated by the simulator. They are not axioms revealed to the planner.

### 6.1 Same source, changed task: sum versus difference

Source: two unconstrained reals \((u,v)\). Native probes are \(U=u\), \(V=v\), \(S=u+v\), with equal declared charges. Initial reports are all \([-1/2,1/2]\). For the displayed run the hidden state is \((1/4,-1/8)\).

For the sum task, elimination produces the identities

\[
u+v=S=U+V.
\]

Initially \(\Delta=\min(w_S,w_U+w_V)=1\). Halving \(U\) or \(V\) leaves this minimum equal to one; halving \(S\) lowers it to one half. Thus (11) selects \(S\).

| New report | Displayed interval for \(u+v\) | Reading |
|---|---|---|
| Initial three reports | \([-1/2,1/2]\) | Three signs possible |
| \(S\), level 1 | \([-1/8,3/8]\) | Three signs possible |
| \(S\), level 2 | \([0,1/4]\) | Nonnegative; zero still possible |
| \(S\), level 3 | \([1/16,3/16]\) | Positive certificate |

This uses three initialization reads and three refinement reads. A policy acquiring only ever more accurate \(U\) remains inconclusive: even after exact \(u=1/4\) is known, both \(v=-3/8\) and \(v=0\) satisfy the unrefined \(V,S\) reports, and their sums have opposite signs. The alternative native operation \(S\) settles the task. This is a genuine choice between source inspections.

Change only the task to \(u-v\). The derived identities are

\[
u-v=U-V=2U-S=S-2V.
\]

The initial expression widths are \(2,3,3\). Halving either \(U\) or \(V\) improves the minimum by \(1/2\); halving \(S\) gives no improvement. The stable identifier tie rule selects \(U\), and then \(V\).

| New report | Displayed interval for \(u-v\) | Reading |
|---|---|---|
| Initial three reports | \([-1,1]\) | Three signs possible |
| \(U\), level 1: \([0,1/2]\) | \([-1/2,1]\) | Unresolved |
| \(V\), level 1: \([-3/8,1/8]\) | \([-1/8,7/8]\) | Unresolved |
| \(U\), level 2: \([1/8,3/8]\) | \([0,3/4]\) | Nonnegative |
| \(V\), level 2: \([-1/4,0]\) | \([1/8,5/8]\) | Positive certificate |

The input measurement menu is unchanged. The mathematical derivation changes which part of the depiction opens.

![Computed sum and difference refinement traces](figures/affine-refinement.svg)

### 6.2 Changed law eliminates acquisition

Keep the sum task and probe formulas, but add \(u+v=0\) as a source law. The compiler derives the constant zero identity before initializing the measurement panel. It returns zero with **zero** acquisitions. It charges input reading, rational elimination, proof checking and displaying the equality.

This is a separate legal source; the example state can be \((1/4,-1/4)\). The previous hidden state does not satisfy the changed law and is not reused.

### 6.3 Harmless affine re-description

Introduce \(r=u+v\), \(t=u-v\). Then

\[
U=(r+t)/2,\quad V=(r-t)/2,\quad S=r.
\]

The sum task is now \(r\). Keep the same native probe identifiers, costs, oracle answers and original record. This is an invertible rational affine change of coordinates. It changes neither which probe sets are independent modulo the laws nor which coefficient vectors \(\mu\) satisfy (5). Consequently it changes neither (6)–(12) nor the resulting operation sequence. The generated trace verifies this equality.

The same argument applies to any rational affine isomorphism between the solution sets that preserves the native measurements, tasks, identifiers and costs. Renaming a coordinate does not change access. Adding an exact equality oracle, changing a probe price, or forgetting a selected record identifier does change the contract.

### 6.4 Competing labels: any positive versus first positive

Use independent reals \((a,b)\), native probes \(A=a,B=b\), and initial intervals \([-1/2,1/2]\). The hidden fixture is \((0,1/4)\). Both task predicates are their correspondingly labelled values.

| Refinement | Current \(A\) interval | Current \(B\) interval |
|---|---|---|
| \(A\), level 1 | \([-1/4,1/4]\) | \([-1/2,1/2]\) |
| \(B\), level 1 | \([-1/4,1/4]\) | \([0,1/2]\) |
| \(A\), level 2 | \([-1/8,1/8]\) | \([0,1/2]\) |
| \(B\), level 2 | \([-1/8,1/8]\) | \([1/8,3/8]\) |

The any-positive task returns native label \(B\) with lower bound \(1/8\). Refining \(A\) forever could never supply a positive witness, while phased scheduling reaches \(B\).

For the first-positive task, \(B\)'s positive certificate remains valid but is insufficient. Every finite centered \(A\)-transcript admits \((a,b)=(\varepsilon,1/4)\) and \((-\varepsilon,1/4)\) for sufficiently small positive rational \(\varepsilon\). Both states satisfy an existence promise. Their first positive labels are respectively \(A\) and \(B\). No finite legal refinement of either coordinate can settle the first label on this name: more \(B\) readings do not restrict \(a\), and finitely many \(A\) readings still straddle zero.

Attainable repairs are explicit:

- change the requested output to any positive label;
- add the valid law \(a=0\), after which \(B\)'s certificate also proves it is first;
- supply a known zero-or-gap promise for \(a\), allowing a sufficiently narrow interval to prove its zero value;
- supply exact rational access to \(a\), which is stronger source access.

The unresolved preview in the executable is accompanied by this proof; a step limit by itself is not an impossibility certificate.

![Positive witness versus first-positive limit](figures/witness-limit.svg)

## 7. Selection identity through every stage

Every acquisition and derived assertion is indexed by the same \((s,v)\). A proof node records its target label and the identities and reports on which it depends. A report issued for \((s',v')\ne(s,v)\) cannot satisfy that proof node. A display coordinate is an address of such a node, not the native identity of the selected record.

Induct on the acquisition sequence. Initially, (2) concerns the selected record. Each query's contract gives (3) for that same record. Formula (5) therefore concerns that record; evaluating its lower or upper bound preserves the reference. A returned label and its certificate thus concern the original selection, even if the drawing was reordered or changed coordinates. Under a re-description \(T\), the proof additionally checks the transport equation \(f'\circ T=f\), and similarly for the probes. Composing transports preserves that equation by substitution.

This identity assumption is necessary. Suppose two distinct stored records have values \(-1,+1\), but every inspection reports only the unordered pair. One world assigns \(+1\) to the originally selected record; a second world swaps the assignments. Every allowed report is identical. A displayed positive value proves that one record is positive, but cannot prove positivity of the selected one. Retaining an immutable record identifier and obtaining identifier-bound reports, or supplying a verified transport relation, repairs the failure. Numerical equality and membership in one quotient class do not establish identity.

The source here is static. If the subject moves or mutates, a version or history relation and its verified transport become additional native input. The construction does not infer motion identities from unchanged pixels.

## 8. Pointwise success, uniform bounds and the complete cost ledger

### 8.1 What is guaranteed

| Task/class | Finite-stage soundness | Eventual success on every legal name | Common resource bound |
|---|---|---|---|
| Nonconstant observable scalar, actual value nonzero | Yes | Yes | No finite precision bound over arbitrarily small magnitudes |
| Nonconstant scalar, value zero | Yes | Not on every name | Proper interior names prevent termination |
| Any positive label, some observable predicate positive | Yes | Yes, by phases | A positive margin promise gives common acquisition/precision bounds |
| First positive label | Yes | When positivity and every earlier nonpositivity have finite evidence | Earlier zero can obstruct all-names success; observability plus a gap repairs it |
| Predicate invisible to all native probes, bare affine family | Yes | No sign can be determined | Add source access/laws or change output |
| Predicate constant by affine law | Yes | Immediate finite symbolic work | Determined by input/proof sizes |

For the witness guarantee, constants and derived dominance are handled first. On the bare affine family, any unobservable label has the entire real line as its value on every full measurement fibre, so it cannot individually be certified positive there. The completeness claim for detecting a positive native label therefore exactly matches the availability of an observable positive label. Extra promises can improve this conclusion, as the dominance example shows.

### 8.2 Explicit common bounds with a margin

Let \(q\) be the number of retained observable, nonconstant scalar obligations, \(a_{\min}>0\), \(a_{\max}\), \(C_a=\sum_ja_j\), and

\[
M=\max_{i,\mu\in D_i,j}|\mu_j|.
\]

Assume nonconstant obligations remain, so \(M>0\). Level-0 initialization gives \(w_j\le1\) and hence

\[
\overline\Delta_i=\min_{\mu\in D_i}\sum_j|\mu_j|
\]

as a source-independent initial bound. Through phase \(R\), a valid upper bound on additional declared probe charges is

\[
\sum_{i=1}^{q}\left(2C_a\log\max(1,\overline\Delta_i)+a_{\max}\right)
+qR(2C_a\log2+a_{\max}).
\tag{16}
\]

Initialization adds \(\sum_ja_j\). The number of refinement calls is at most (16) divided by \(a_{\min}\), rounded up. This bound is conservative; deductions about other predicates and early stopping can save work.

For a selected probe, take a minimizer after hypothetical halving in (10). It proves

\[
G_{ij}\le Mw_j/2.
\]

While the active obligation has \(\Delta_i>\epsilon_R\), (11) implies

\[
w_j>\frac{a_{\min}\epsilon_R}{C_aM}.
\]

Thus every requested precision through phase \(R\) satisfies

\[
n\le\max\left(0,\left\lceil\log_2
\frac{2C_aM}{a_{\min}\epsilon_R}\right\rceil\right).
\tag{17}
\]

If the witness promise is that at least one detectable positive value is at least \(\delta>0\), choose \(R\) with \(2^{-R}<\delta\). All such sources terminate by that phase. If every relevant predicate is observable and its value is zero or has magnitude at least \(\delta\), the gap stopping rule settles the sign obligations by that phase, including first-positive tasks. A fixed known gap can be used as a direct accuracy target; incremental phases are needed only when the separating margin is unknown.

### 8.3 Work that cannot be hidden in the query count

For a run with \(T\) replies, full work is

\[
\begin{split}
&\text{read/validate specification}+\text{compile identities}\
&+\sum_{t<T}\bigl(\text{native acquisition}_t+\text{read reply}_t
+\text{bound/score calculation}_t+\text{graphical update}_t\bigr)\
&+\text{write certificate}+\text{independent certificate check}.
\end{split}\tag{18}
\]

The measured ledgers distinguish initialization from refinements, native probe charges, rational endpoint bit lengths and serialized data sizes. They do not call these bit lengths elapsed processor time.

Let \(B\le\binom mr\) be the number of probe bases. Direct exact elimination, basis enumeration and all ordered dominance comparisons take finitely many rational operations; a conservative bound is \(O((k\binom mr+k^2)(d+m+\operatorname{rows}(A))^3)\). A direct per-panel implementation of all bounds and all hypothetical scores takes \(O(kBm+Bm^2)\) rational operations. The implemented first-positive verdict can additionally use \(O(k^2)\) comparisons, and its direct precision-search loop uses \(O(n+1)\) iterations for a request at level \(n\). These are arithmetic-operation counts, not unit-time bounds for arbitrarily large rational numbers. The compiler can be exponential in the number of probes. The source family removes enumeration of real states, not every combinatorial expense.

A full redraw uses \(O(m+k)\) interval marks, plus the characters actually printed. Transcript retention and export also cost their actual encoded lengths. Pixel positions may be rounded; comparisons and certificate labels use exact rationals. A renderer must not use rounded coordinates as proof that a bound is positive.

The generated `figures/manifest.json` records the delivered image byte sizes, SVG element and text counts, and viewer byte size. These output measures supplement the exact text-panel ledger; neither is passed off as a measurement of renderer running time.

A scalar certificate can be reduced to at most two identities. A first-positive certificate can need one inequality for every earlier label. The supplied demo exports all derived identities for inspection and charges their actual number and encoded size. Checking each identity uses rational multiplication/addition on the original matrix entries; checking the transcript includes source/version addresses, endpoint order, requested accuracy and nesting. This is separate from the planner's internal checks. The checker trusts the declared native source contract, including simultaneous containment of the actual source values; it does not claim to establish joint feasibility for every unrelated measurement from arbitrary invented reports. A transcript by itself cannot prove that an external measurement device was truthful.

The accuracy contract places **no** bound on the bit lengths of rational endpoint encodings or on acquisition time. Thus (16)–(17) alone are not a common bound on (18). For a uniform full-cost theorem, add explicit source bounds such as: replies at level \(n\) have at most \(B_0+n\) bits per endpoint, and acquisition takes at most a known \(T_j(n)\). With fixed finite specification sizes, (16), (17), these reply bounds and the arithmetic-operation counts give a computable finite full-cost bound. Without such a contract, report actual costs; do not infer them from accuracy.

## 9. Control one: the sign of an interval-named real

At a panel \([a,b]\), without additional laws, the exact feasible sign set is

\[
S([a,b])=(\{-\}\text{ if }a<0)
\cup(\{0\}\text{ if }a\le0\le b)
\cup(\{+\}\text{ if }b>0).
\tag{19}
\]

| Panel | Warranted reading |
|---|---|
| \(a>0\) | Positive |
| \(b<0\) | Negative |
| \(a=b=0\) | Exactly zero |
| \(a=0<b\) | Nonnegative; zero or positive |
| \(a<0=b\) | Nonpositive; negative or zero |
| \(a<0<b\) | All three signs remain possible |

For \(x>0\), if \(2^{-n}<x\), then \(a_n\ge x-2^{-n}>0\). The negative case is symmetric. Every nonzero value therefore has a finite sign certificate on every legal name. There is no common precision bound over all nonzero reals: arbitrarily small positive and negative values fit the same finite centered reports.

For zero, take the legal name

\[
I_n=[-2^{-n-1},2^{-n-1}].
\tag{20}
\]

For every finite sequence of requested levels, positive and negative rationals remain in the narrowest acquired interval, and have legal continuations. No finite zero verdict is sound on this name. A different legal name that returns \([0,0]\) does certify zero. The all-names distinction is essential.

With the known promise \(x=0\) or \(|x|\ge\delta\), the feasible signs become

\[
S_\delta([a,b])=(\{-\}\text{ if }a\le-\delta)
\cup(\{0\}\text{ if }a\le0\le b)
\cup(\{+\}\text{ if }b\ge\delta).
\tag{21}
\]

An interval of width strictly less than \(\delta\) meets at most one of these classes. Request

\[
n_\delta=\min\{n\ge0:2^{-n}<\delta\}.
\]

For direct precision access, that is one query, with a possibly nonconstant precision cost. With \(\delta=1/8\), level 4 suffices. Equality of widths is insufficient: \([0,\delta]\) still permits zero and positive. A gap-isolated zero interval need not be a singleton.

An exact rational literal \(p/q\), \(q>0\), supplies different access: after reading and validating it, the sign is the sign of \(p\). An identity such as \(e-e=0\) needs its symbolic identity check, not an invented numerical search. “Symbolic description” without a specified decidable syntax does not guarantee an equality procedure; §12 proves why.

![A zero report with and without the gap promise](figures/zero-gap.svg)

## 10. Control two: first event in an infinite binary execution

The source is one immutable execution \(b:\mathbb N\to\{0,1\}\), with zero-based native positions. A prefix of length \(n\) gives exactly \(b_0,\ldots,b_{n-1}\). Native addresses are \((s,v,i)\). Prefix extension preserves every earlier address and bit value.

If all acquired bits are zero, the panel says precisely

\[
\forall i<n,\ b_i=0.
\]

If the first one is at \(j<n\), the certificate consists of the index and the acquired prefix through \(j\), checked by

\[
b_j=1,\qquad\forall i<j,\ b_i=0.
\tag{22}
\]

A highlighted one alone proves an event, not that it is first.

Under the occurrence promise \(\exists j\ b_j=1\), the Boolean existence answer is already true before reading. The first-index task still needs information. Request prefix lengths \(1,2,4,\ldots\), retaining earlier bits. If the first one is at \(j\), the successful length \(N\) satisfies

\[
j+1\le N<2(j+1),\quad
\text{calls}=1+\lceil\log_2(j+1)\rceil.
\]

Acquiring new bits, incrementally scanning them and appending their marks costs \(O(N)\) under a per-bit contract. If every request retransmits its complete prefix, fewer than \(2N\) bits are returned. Independent raw-prefix verification uses \(j+1\) bit checks. The included run has \(j=13\), five calls, sixteen distinct acquired bits and thirty-one returned bits under complete-prefix transmission.

For every proposed common prefix bound \(B\), the promised executions \(0^B10^\omega\) and \(0^{B+1}10^\omega\) agree through length \(B\) but have different answers. There is no common finite prefix bound. This is unbounded **finite** work on different promised executions; the infinite all-zero branch is not a promised execution.

Without the promise, every acquired all-zero prefix also extends to an execution with a later one. On \(0^\omega\), permanent absence cannot be certified by prefix access alone. Repairs include a known deadline, asking only about the first \(K\) positions, or a stronger source definition/model. An explicit finite-state model can prove absence by a reachable closed set of states whose transitions emit only zero; charge graph acquisition and closure checking. Repeated displayed bits alone do not establish such a state invariant.

If the source definition itself is \(0^N10^\omega\) with \(N\) written in binary, structural evaluation returns \(N\). Charge the specification and its check, not \(N+1\) fictitious black-box reads. The executable includes this contrast with \(N=10^6\).

The domain \(E=2^{\mathbb N}\setminus\{0^\omega\}\) is not compact: \(0^n10^\omega\) converges to the excluded zero execution. Every compact subclass of \(E\) has a finite deadline, since the sets “a one appears before \(n\)” form an increasing open cover and admit a finite subcover. More generally, a terminating algorithm on a compact legal-name space has a finite subcover of its halting cylinders. This establishes existence of a bound, not computability of that bound from an arbitrary class description. Compactness of denoted values alone does not control arbitrarily redundant oracle encodings.

![First-event certificate and unresolved all-zero prefix](figures/prefix-control.svg)

## 11. Comparison with the specified baselines

### Finite compatible-case search

For finite explicitly enumerated states and a finite query menu, a belief-state search can stop when (1) holds and minimize a declared cost by solving the resulting finite policy problem. For deterministic reports and positive costs, its recursion uses the worst compatible successor of each query. A query leaving the belief unchanged on some branch must not be treated as automatic progress. This already chooses observations; merely translating such a supplied tree into a picture adds no acquisition theorem.

Here the states range over an affine real solution set. Elimination, probe-span tests, basis identities, exact interval projection and the contraction theorem replace enumeration of possible real states. The result remains an adaptive observation policy, and finite probe-basis enumeration may be exponential. No general speedup over every finite-state solver is claimed.

### Adaptive sensing

[Golovin and Krause](https://arxiv.org/html/1003.3967v5), §§2–5, formulate adaptive policies from partial observations and derive greedy guarantees under a known probabilistic model and adaptive-submodularity assumptions. The present source reports are adversarial within an accuracy contract, with no prior. Its guarantee is the direct inequality (13), not an assumed information-gain or adaptive-submodularity guarantee. The graphical address and exact certificate still require the source-specific compilation above.

### Quotient and fibre hierarchies

Two states are equivalent at a view when the acquired information does not distinguish them. A many-to-one observation therefore leaves a fibre of compatible states. That language describes why a task may fail to descend to a coarse view; it does not by itself select the next available probe or accuracy.

The linked [parametric_zoom engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/parametric_zoom/README.md) already **derives** finite quotients and fibres from supplied finite group/ring tables, posets or transition systems. Its [implementation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/parametric_zoom/synth.py) chooses reduction steps and connects fine indices to coarse addresses. It should not be described as merely rendering a supplied hierarchy. Its fully specified finite source differs from the partially acquired real source here.

The linked [chart_conditioning engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/chart_conditioning/README.md) evaluates declared candidate transformations and grid resolutions against supplied predicates and perturbations. Better readability can preserve or improve use of already acquired information; it does not make a further source report. The distinction is implemented here by keeping graphical enlargement separate from (12).

The linked [selection_tracking engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/selection_tracking/README.md) derives observation policies and compatible histories from finite motion/observation laws and supplied sheet permutations. Its README separates the problem of deriving those laws from curve equations and lists preprocessing, displayed figures and source-witness recovery among costs excluded from its optimization. Equation (18) explicitly includes those relevant costs for this contract, and §7 retains the original-selection requirement.

### Finite-prefix monitoring

[Bauer, Leucker and Schallhart, Definition 8](https://www.pspace.org/a/publications/JLC2010.pdf), give true/false/inconclusive semantics according to all infinite continuations of a prefix. Section 10 specializes that test to a binary event and adds the requested least-index witness. The occurrence promise changes the continuation set and settles the Boolean task, without supplying the witness index.

### Finite evidence and open sets

[Pauly, §§3–4](https://arxiv.org/html/1204.3763v3), develops represented spaces, names and Sierpiński-valued semidecision maps. A finite halting computation determines an open cylinder of **names**. For an extensional predicate to be semidecidable, correctness and eventual acceptance must apply across all legal names of every satisfying value.

A finite closed-interval report can have a closed compatibility set of values, even a singleton. Therefore “every finite witness corresponds to an ordinary open subset of real values” would be false as stated. Receiving \([0,0]\) is a finite name-level certificate, but accepting only names with such a report does not semidecide zero on all interval names. This explains the control's boundary; it does not choose (11), derive measurement identities, transport a selected label or account for display/checking work.

### Symbolic evaluation and uniform refinement

Both remain valid baselines. Symbolic constants are handled before acquiring anything. Uniformly increasing every observable probe's precision also makes every derived expression width tend to zero and therefore solves the nonzero scalar and detectable positive-witness cases. The contribution here is the explicit task-dependent native choice, pruning and identity/cost account. In the sum example, uniform rounds spend readings on \(U,V\) after their values are already irrelevant to the chosen shortest certificate. No universal superiority over uniform refinement is asserted; compilation itself has a cost.

## 12. Why an unrestricted effective answer is impossible

Given a machine \(e\), construct a total program answering precision requests. At level \(n\), simulate \(e\) for \(n\) steps. If it halted at a step \(t\le n\), return \([2^{-t},2^{-t}]\); otherwise return \([0,2^{-n}]\). Count halting steps from one.

These intervals are rational, nested and satisfy the accuracy contract. They denote

\[
x_e=\begin{cases}2^{-t},&e\text{ halts at step }t,\\0,&e\text{ never halts}.\end{cases}
\]

If a uniform effective construction took every such finite source program and always produced a sound terminating exact-sign answer, running it would decide whether \(e\) halts. The diagonal halting argument rules this out: a putative halting decider permits a program that loops exactly when that decider says it halts, and halts otherwise, producing a contradiction when applied to its own program text.

This is an effectiveness obstruction for unrestricted program descriptions, separate from the indistinguishability obstruction for a limited observation interface. A complete source definition may determine one mathematical answer without supplying a uniformly terminating procedure for discovering it. The reduction does not prevent the restricted affine construction or ordinary exact evaluation in a decidable syntax.

## 13. Deliverables and reproduction

The accompanying files include the complete affine compiler and independent certificate checker, separate source/fixture inputs, exact trace data, the two control implementations, and inspectable SVG/PNG figures with a local trace viewer. All source decisions use exact fractions; plotting alone converts them to pixel coordinates.

Run from this directory:

```sh
python3 affine_refinement.py demo
python3 affine_refinement.py selfcheck
python3 audit_affine.py
python3 controls.py
python3 build_figures.py
```

The README specifies complete generation and checking commands. No package download is required for the two mathematical engines or the independent affine audit. Figure regeneration uses matplotlib; the delivered figures and viewer require no Python installation to inspect. The affine engine implements bare affine deductions and the stated existence/promise rules. The general observable zero-or-gap result is a proved extension in §§5 and 8; its scalar stopping rule is executable in `controls.py`. The affine engine does not claim complete deduction for arbitrary additional disjunctive promises.

The checked examples cover changed tasks, changed laws, affine re-description, a finite positive certificate, a symbolic zero certificate, a promise-derived witness with no acquisitions, and finite previews whose nontermination limits are proved above. Rejected certificate mutations exercise source identity and the actual inequalities. Executable checks are evidence about the implementation; the theorems above supply the infinite-source and all-future-stage arguments that a finite test cannot establish.

The independent `audit_affine.py` enumerates vertices in original coordinates, without calling the compiler's elimination routines. Its reproducible audit checks 48 rational polyhedra, 288 exact endpoints, 144 gain cases and eight task/identity cases. The affine self-check additionally verifies all eight supplied traces, coordinate invariance, three promise cases, ten rejected certificate alterations and three rejected invalid callback reports. The controls module passes 26 checks. These counts are generated results, not a proof by sampling of the mathematical theorems.

The optional `node check_viewer.js` exercises all eight viewer replays and their SVG numeric attributes against a deterministic DOM model. It is a JavaScript logic check, not a browser layout test. The static figures were also inspected as rendered images.

## 14. What another source still requires

A designer applying this method elsewhere must establish the following source-specific facts:

1. **A denotation for reports and identity.** Which selected record each report refers to, which states satisfy it, and what histories or version relations are legal.
2. **An effective deduction language.** Here it is rational affine identities and linear inequalities. For nonlinear sources, a replacement must come with soundness and any claimed completeness; polynomial substitution alone is not a proof of those properties.
3. **Legal acquisition primitives and prices.** A desired split must correspond to an available source operation. A renderer cannot manufacture an equality oracle, finer sample, derivative or root identity.
4. **A proved progress rule or an obstruction.** Here it is (13), phases, and the invisible-direction/interior-name proofs. A new scoring heuristic needs its own success argument.
5. **A complete witness check and work account.** Include the operations that identify the original selection, read the data, compute the decision, update its depiction and check the returned witness.

These are limits of the stated theorem, not unanswered obligations within its declared family. Q161's requested design is realized for that family, the controls and intrinsic-limit cases have explicit resolutions, and the unrestricted effective extension is ruled out rather than presumed.

