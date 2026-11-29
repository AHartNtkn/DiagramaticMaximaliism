# Q54 resolution: a finite refinement generator with certified visual evidence

## 1. Result and exact scope

The accompanying executable accepts all three requested mathematical input
classes. It generates auxiliary expressions, diagrams, inference certificates,
counterexamples when applicable, and linked source/edit views. Its common
construction mechanism is **residual refinement followed by zero-face inference
and quotienting of equal coefficient tuples**.

The end-to-end completeness claim is exactly this:

1. Every nonempty finite set with finitely many Boolean predicate tables and a
   valid implication query is decided. Every true implication receives a
   nonnegative-refinement certificate; every false one receives a source state
   satisfying all premises and falsifying the conclusion.
2. Every rational symmetric matrix of positive finite order is decided for
   universal nonnegativity over real vectors. Success includes all equality
   cases as an exact kernel basis and equivalent linear equations. Failure
   includes an explicit rational vector with negative value.
3. Every finite surjection with named partial source endomaps receives exact
   source transitions, projected alternatives, a distinct disabled outcome,
   and a source witness for each alternative. The empty surjection is accepted.

These claims are proved below. Termination is mathematical termination on finite
inputs; available memory and time still bound executable instances. No claim is
made about arbitrary mathematical theories, optimal visual design, or measured
human learning effectiveness.

The implementation and its vocabulary were frozen before the independently
chosen transfer family was selected. The frozen SHA256 is:

```text
7defb2f6e92c944a13edf2cbef056ced081d401c2eb973aad559d227783eb5a5
```

## 2. Deliverable and reproduction

`README.md` gives complete JSON examples and commands. `VOCABULARY.md` enumerates
every mathematical proposal and visual convention. The implementation is
`generator.py`; `checker.py` is an independent executable with no generator or
renderer import. `render.py` and `viewer.js` interpret a family-independent scene
grammar. The Python programs use only the standard library, on Python 3.10+.

Each generated trial provides:

| File | Role |
|---|---|
| `input.json` | The mathematical input, without construction hints |
| `construction.json` | Exact algebra, scene coordinates, identity bindings and witnesses |
| `trace.json` | Candidate proposals, selected refinements, zero faces and quotient classes |
| `observations.json` | Elementary comparisons of individual coordinates with zero |
| `verification.json` | Independently checked conclusion |
| `diagram.svg` | Standalone diagram, including source or coordinate views |
| `evidence.svg` | The proof plots without the source atlas |
| `diagram.html` | Self-contained diagrams and, for edits, working interaction logic |
| `unlabelled-construction.json` | The construction with answer/explanation text removed |

From the package directory:

```bash
python3 -m unittest discover -v
python3 freeze.py verify freeze-manifest.json
python3 reproduce.py --proofs --out reproduced-proofs --frozen freeze-manifest.json
python3 reproduce.py --inputs transfer/inputs --out reproduced-transfer --frozen freeze-manifest.json
python3 reproduce.py --inputs additional-proof-inputs --out reproduced-distinct --frozen freeze-manifest.json
```

One certificate can be checked without running synthesis:

```bash
python3 checker.py examples/quadratic_singular/input.json examples/quadratic_singular/unlabelled-construction.json examples/quadratic_singular/observations.json
```

The standalone-checker test copies only `checker.py` and the three JSON files
to a temporary directory and runs Python in isolated mode. It succeeds with the
generator and renderer unavailable.

## 3. What the system author supplies

The generator is a deterministic, rule-directed synthesizer. Its vocabulary is
authored and finite. There is no learned proposal model, external proof service,
or unreported family renderer.

### 3.1 Mathematical operations

Available operations are exact rational arithmetic and order; finite equality,
enumeration and map composition; indicators of equality to finite-valued
features; pointwise indicator products and sums; matrix multiplication,
transpose and inversion; linear forms, squares, and elementary rational shears.

Finite states use coordinate indicators. For a finite state set indexed by
$I$, define

$$\delta_i(s)=\begin{cases}1&s=i,\\0&s\ne i.\end{cases}$$

Then every supplied rational table $f$ has the exact expansion
$f(s)=\sum_i f(i)\delta_i(s)$. This is an input-binding operation. It does not
choose a diagram or establish the requested implication.

Quadratic proposals use coefficient cancellation. They do not receive a
completed diagonalization, glyphs, or a geometric proof from the input author.

### 3.2 Common rules that actually construct results

**REFINE.** Given a requested scalar expression $F$ and candidate part $P$,
construct the residual $R=F-P$ and the identity $F=P+R$. The same
`Engine.split_search` selects a candidate and computes this residual for all
three subjects. A signed identity may be generated; successful nonnegative
inference additionally requires observed nonnegative coefficients.

**ZERO_FACE.** For nonnegative weights $w_i$ and nonnegative coefficients $c_i$,

$$\sum_i c_iw_i=0\iff\forall i\;(c_i>0\Rightarrow w_i=0). \tag{ZF}$$

The implementation returns the exact zero and positive coefficient index lists.
Finite premise selection, quadratic equality cases, and edit-fiber membership
consume these returned lists. The transfer loop uses the returned residual to
determine its next live support and to decide when refinement has finished.

**QUOTIENT.** Identify exactly equal rational coefficient tuples while retaining
all their source indices. This constructs the grouped proof marks. It also
explains precisely what that proof view forgets.

**EMBED.** Embed one observable on a signed rail and two observables on a
coordinate plane. This is the same geometric lowering operation in all cases.
The renderer has no branch on the input family.

### 3.3 Specialized proposal policies, disclosed in full

| Input/task | Authored proposal policy | What is generated by common refinement |
|---|---|---|
| Boolean implication | Form premise defect $G$ and conclusion defect $H$; propose $H$ as a part of $G$; also try an exact rational domination scale | Residuals, their coefficient tuples, premise support, sign evidence, quantitative bound and counterexample |
| Symmetric quadratic | Propose a single rank-one square cancelling a nonzero diagonal row; use an active-coordinate shear when all diagonal entries vanish | Successive residual matrices, independent linear forms, diagonal coefficients, zero constraints and negative ray |
| Finite projection/edit | Compose and totalize the supplied maps; propose equality-indicator intersections of the current live fiber | Successive residual supports, actual outcome classes, witnesses, distinctions and paths |

These proposal policies are supplied mathematical knowledge. In particular,
the Boolean goal-to-defect translation and square-cancellation proposal are not
claimed to be discovered from nothing. The substantive reuse is that common
residuals and support inferences drive subsequent search and its evidence.

In the quadratic loop, the matrix returned by REFINE is the next residual.
In the transfer loop, no complete outcome partition is supplied before
refinement: the current residual determines which candidate indicators remain,
and ZERO_FACE of the selected part supplies its members and witness.

### 3.4 Authored visual style and gestures

The system author supplies a generic visual grammar: distinct labelled tokens
for states; regions for finite-map fibers; one token per quotient value; directed
paths for defined transitions; a crossed token for disabled; and signed
coordinate charts for rational coefficient tuples. Selecting an edit path
follows the represented map. Selecting an outcome path exposes its retained
source witness. These are reusable style rules, not inventions of this run.

The mathematical input determines how many regions, tokens, distinct outcome
pins and paths are generated; their membership and incidence; which states are
indistinguishable after projection; and which signed coefficient relations are
decisive. The input author supplies no glyphs, regions, embedding, auxiliary
expression, site vocabulary, proof sequence, witnesses, or visual style program.

## 4. Geometric evidence and its exact interpretation

### 4.1 Device convention

Every axis has the exact rational coordinates present in the construction plus
zero. Sort those values and place successive values at distinct, equally spaced
ranks. Increasing values point right in the plane and upward on vertical axes.
Zero has a labelled rail/tick. A tiny nonzero rational therefore remains
visibly on the appropriate side of zero.

This is an order embedding, not a metric chart. Pixel distance does not mean a
numerical difference. No proof uses lengths, areas, angles, affine interpolation
or convex hulls in this rank geometry. Color and quadrant shading are redundant.

Translation, scrolling and positive rescaling preserve the reading. So does
any strictly increasing re-embedding of each coordinate. A reflection requires
reversing the indicated order; it cannot silently retain the original convention.
The initial algebraic chart for a quadratic is the supplied rational invertible
matrix, or the identity when none is supplied.

### 4.2 Exactly one elementary observation

One observation compares **one coordinate of one displayed mark** with that
axis's zero tick. Its value is `lt`, `eq`, or `gt`. Examples are “this mark is
left of zero” and “this mark is on the zero rail.” A planar mark requires two
observations; a rail mark requires one.

No observation asks whether an implication holds, whether an unrestricted table
satisfies a property, or whether an entire diagram is correct. The checker
requires the complete set of coordinate observations, with no missing,
duplicated, extra or false entries.

### 4.3 Why the diagram supplies an inference

Let $\eta:X\to\mathbb R_{\ge0}^{I}$ and let a certified scalar expression be

$$v_c(x)=\sum_{i\in I}c_i\eta_i(x).$$

The construction binds each displayed coordinate to a coefficient $c_i$.
QUOTIENT binds all equal coefficients to the same mark without discarding
their indices. Observing that every such coordinate is on the nonnegative side
of zero establishes $c_i\ge0$ for every index. Therefore every summand is
nonnegative, proving $v_c\ge0$. Its zero cases follow from (ZF): if a sum of
nonnegative real numbers is zero, each summand is zero; conversely, vanishing of
all positive-coefficient terms makes the sum zero.

The output plots actual residual and square coefficients, not a Boolean verdict
encoded as a positive or negative icon. For example, the finite diagram can
expose a quantitative bound stronger than the requested implication; changing
that bound can change its geometry while preserving the implication.

The independent checker validates the coefficient identities and scene binding,
checks the observations, and derives the conclusion from them. It imports no
synthesis code and uses no implication solver or eigenvalue/PSD oracle. Its
verdict calculation does not read answer labels, displayed equations, or plot
explanations. Deleting those fields leaves the verification result unchanged.

### 4.4 Broader lemma and its precise boundary

The preceding inference is sound for every finite conic presentation with
certified nonnegative amplitudes. A negative coefficient is a complete
refutation criterion only if the corresponding coordinate ray is realizable:
there must be an $x_i$ with $\eta(x_i)=e_i$, or a certified positive multiple.
Then $v_c(x_i)=c_i<0$.

This hypothesis holds for finite coordinate indicators and for the independent
square amplitudes constructed below. It does not hold for arbitrary dependent
square expansions: $2x^2-x^2$ has a negative displayed coefficient in that
dependent expansion but is nonnegative. Accordingly the checker verifies the
invertibility needed for quadratic ray realization.

This is a broader soundness lemma for the reusable rules. The executable input
formats and end-to-end completeness claim remain those in Section 1.

## 5. Finite Boolean implication: proof of completeness

For premises $\Gamma$ and conclusion $Q$, construct

$$G(s)=\sum_{P\in\Gamma}(1-P(s)),\qquad H(s)=1-Q(s).$$

Here $G$ is a nonnegative integer and $H\in\{0,1\}$. All premises hold exactly
when $G=0$, and the conclusion holds exactly when $H=0$.

The requested conclusion supplies the candidate part $H$. REFINE constructs

$$G=H+R,\qquad R=G-H. \tag{1}$$

The diagram plots the coefficient tuple $(R(s),H(s))$, identifying equal tuples.
If every mark lies on or to the right of the vertical zero rail and on or above
the horizontal zero rail, then $R,H\ge0$. Under the premises, (1) is a zero
sum of two nonnegative terms. Hence $H=0$ and $Q$ holds.

Conversely, suppose the implication is true. If $G=0$, truth gives $H=0$, so
$R=0$. If $G\ge1$, then $H\le1$, so $R=G-H\ge0$. Thus every true implication
has the generated nonnegative refinement.

If it is false, some state has $G=0,H=1$, hence $R=-1$. Conversely, because
$G$ is a nonnegative integer and $H$ is Boolean, $R<0$ implies exactly
$G=0,H=1$. The source index of such a negative mark is the requested
counterexample. This proves both soundness and completeness.

### 5.1 Empty and degenerate cases

With empty premises, $G=0$ identically. The construction succeeds exactly when
$H=0$ for every state, as required. If no state satisfies the premises, the
generated premise support is empty; the same nonnegative identity proves the
vacuous implication. No exceptional drawing or inference rule is required.

When all coefficient tuples agree, the quotient has one mark. When the
conclusion is among the premises, its defect is already one of the summands of
$G$; the same subtraction constructs the remaining defect sum. Duplicate
premise names are rejected because the input denotes a set of premise names.

### 5.2 One object view, several queries

The source atlas groups states by their complete predicate signature, using
sorted predicate names. Every source has its own token and identity. This atlas
depends only on the table. Query-specific residuals and coefficient plots are
additional views; changing the queries leaves the source atlas identical.
`finite_multiple_queries` demonstrates four queries on one table, and the
metamorphic test compares the source scene under changed query lists.

### 5.3 Bounded observations on an unbounded family

For every $k\ge1$, take $N=3k$ distinct states with these three $(P,Q)$ value
pairs, each repeated $k$ times:

| $(P,Q)$ | $(R,H)$ for $P\Rightarrow Q$ |
|---|---|
| $(1,1)$ | $(0,0)$ |
| $(0,1)$ | $(1,0)$ |
| $(0,0)$ | $(0,1)$ |

There are exactly three proof marks and six coordinate observations, independent
of $N$. Each observation is an individual comparison with zero. The same
nonnegative-sum inference then proves the implication for every state.

This need not depend on repeated complete truth rows. Add predicates $I_j$,
one for each state $j$, with $I_j(i)=1$ exactly when $i=j$. All full signatures
are now distinct. The query still uses only $P,Q$, so its generated residual
diagram still has the same three marks and six observations. The supplied
`finite_distinct_12` and `finite_distinct_90` demonstrate this stronger variant.

The costs are separate:

- The fixed-$P,Q$ input and binding certificate have $O(N)$ records; construction
  and checking read all states. Identifier bit lengths are additional.
- The distinct-full-signature variant explicitly supplies $N(N+2)$ Boolean
  entries, so reading its input is quadratic in $N$.
- The proof panel has three geometric marks. Its member index/provenance data
  still has $N$ indices; complete SVG tooltips and JSON are not constant-byte files.
- The source atlas has $N$ state tokens. The entire deliverable is not a
  constant-size diagram.
- The **six proof observations** are counted after the independently checked
  binding has established which states map to the three marks. This is not a
  constant-time check of an arbitrary raw table.

### 5.4 A one-entry change destroys the implication

In `finite_basic`, state $a$ has $P(a)=Q(a)=1$, so its coefficient tuple is
$(0,0)$. Change only $Q(a)$ to $0$. Now

$$G(a)=0,\quad H(a)=1,\quad R(a)=-1.$$

Its new mark is $(-1,1)$, left of the zero rail. Reusing the original assertion
that both summands are nonnegative would wrongly conclude $Q(a)=1$. The new
diagram exposes the failed premise of that reason and names $a$ as the exact
counterexample. Both the table and the arithmetic can be checked directly.

## 6. Two sound constructions and a reading that distinguishes them

For the input in `finite_two_constructions`, the generated defect tables are

$$G=(0,2,1,1),\qquad H=(0,1,0,0).$$

The ordinary construction gives

$$G=H+(0,1,1,1). \tag{2}$$

The rational-domination proposal computes
$\alpha=\max_{G_i>0}H_i/G_i=1/2$. The same REFINE rule gives

$$\tfrac12G=H+(0,0,\tfrac12,\tfrac12). \tag{3}$$

Both diagrams show nonnegative coordinates and prove $G=0\Rightarrow H=0$.
They expose different quantitative evidence. From (2), $H=1$ requires at least
one failed premise. From (3), it requires at least two. The first identity and
its sign observations alone do not establish the second bound.

The edit in `finite_tight_edit` changes one premise entry at the second state,
reducing its $G$ value from 2 to 1 while leaving $H=1$. The implication stays
true. The unit-scale residual becomes zero there. Reusing scale $1/2$ would
produce residual $-1/2$, so that stronger reason is invalid. The new generator
output keeps the unit construction and no longer proposes the stronger bound.

Thus the alternatives differ on a concrete reading and a concrete table edit,
not merely color or layout. Their geometry is still a rank chart: the stronger
bound follows from the certified scale and observed signs, not measured slope.

## 7. Rational quadratics: construction and proof

Let $A=A^\mathsf T\in\mathbb Q^{n\times n}$, $n>0$. If the input supplies an
invertible rational $C$, start with $x=Cz$ and residual $R=C^\mathsf T A C$;
otherwise start with $C=I$.

### 7.1 One generated refinement

For an active index $j$ with $d=R_{jj}\ne0$, propose the row linear form

$$\ell=R_{j,*}/d,$$

so $\ell_j=1$. REFINE constructs

$$z^\mathsf T Rz=d(\ell z)^2+z^\mathsf T R'z,
\qquad R'=R-d\ell^\mathsf T\ell. \tag{4}$$

For every $k$,
$R'_{jk}=R_{jk}-d\ell_j\ell_k=R_{jk}-R_{jk}=0$.
Symmetry also gives a zero $j$th column. Previously inactive rows stay zero,
since their coefficients in $\ell$ are zero. The square's original-coordinate
linear form is $\ell C^{-1}$.

The proposer enumerates all available diagonal pivots. The common search orders
them by the number of nonzero linear coefficients, then their total rational
bit lengths, then the pivot index. The returned residual is searched again.

### 7.2 Zero diagonal with a nonzero off-diagonal entry

If all active diagonal entries vanish but $R\ne0$, choose active $i<j$ with
$R_{ij}\ne0$. Let $E$ be the identity with $E_{ji}=1$. It is an invertible
rational shear. Replace $z=Ez'$ and update

$$C\leftarrow CE,\qquad R\leftarrow E^\mathsf T R E.$$

The new $i$th diagonal entry is $R_{ii}+2R_{ij}+R_{jj}=2R_{ij}\ne0$.
Thus the next refinement is available. Only active coordinates are changed.
This handles, in particular, the indefinite matrix with diagonal zero and
off-diagonal entries one.

### 7.3 Termination and invertibility

Every refinement removes one active index. If the residual is zero, append the
remaining coordinate forms with coefficient zero. Hence at most $n$ square
refinements occur, and all arithmetic is rational.

The maintained invariant is

$$x^\mathsf T A x=
\sum_{r\text{ already emitted}}d_r\ell_r(x)^2+
(C^{-1}x)^\mathsf T R(C^{-1}x). \tag{5}$$

Equation (4) preserves (5), and a shear preserves the residual term by
substitution. At termination it gives

$$A=L^\mathsf T D L,$$

where $L$ has the emitted original-coordinate forms as rows and $D$ is diagonal.

To prove $L$ invertible, express those rows in the final chart. Order columns by
the sequence of eliminated pivots, followed by the remaining active indices.
Each emitted row has coefficient 1 at its pivot and 0 at earlier pivots.
Later shears involve only still-active coordinates, so they preserve those
coefficients. The appended zero-residual coordinates finish a unit triangular
matrix after that column permutation. Therefore $LC_{\mathrm{final}}$, and
hence $L$, is invertible. Set $B=L^{-1}$.

The independent checker replays every CHART, COORDINATE, REFINE and
NULL_COORDINATE step and additionally checks

$$BL=LB=I,\qquad B^\mathsf T A B=D,\qquad L^\mathsf T D L=A.$$

### 7.4 Geometric inference, equality, and refutation

Set $y=Lx$. The coefficient rail groups equal values of $d_i$; its retained
members identify every square amplitude $y_i^2$. Its mathematical meaning is

$$x^\mathsf T A x=\sum_i d_i y_i^2. \tag{6}$$

If each pin is on or above zero, then every $d_i\ge0$. Since every square is
nonnegative, (6) proves the universal claim. ZERO_FACE gives exactly

$$x^\mathsf T A x=0\iff y_i=0\text{ for every }i\text{ with }d_i>0.$$

The remaining coordinates are arbitrary real numbers. Hence the equality set is

$$\ker A=\operatorname{span}\{B e_i:d_i=0\}.$$

These columns are independent because $B$ is invertible, so the returned list
is an exact basis. If no coefficient is zero, equality holds only at $x=0$.
If $A=0$, every coefficient is zero and equality holds for every real vector.

If a pin lies below zero, choose that index $i$ and take the rational vector
$x=B e_i$. Then $y=e_i$ and $x^\mathsf T A x=d_i<0$. This both supplies a
counterexample and proves completeness of the coefficient-sign criterion.

### 7.5 Generated controls

For

$$A_+=\begin{pmatrix}1&1\\1&1\end{pmatrix},$$

the executable generates $y_1=x_1+x_2$, $y_2=x_2$, and $D=(1,0)$. Thus
$q=(x_1+x_2)^2$ and equality is precisely $x_1+x_2=0$, with basis $(-1,1)$.

Changing only the bottom-right entry gives

$$A_- =\begin{pmatrix}1&1\\1&0\end{pmatrix},\qquad
q=(x_1+x_2)^2-x_2^2.$$

The second coefficient pin moves from zero to $-1$. The exact negative witness
is $(-1,1)$, with value $-1$. The original single-square reason would be wrong
on this changed input, and the new rail exposes the missing negative term.

The zero-diagonal control gives $D=(2,-1/2)$ and witness $(-1/2,1/2)$, with
value $-1/2$. The rational-chart control uses

$$A=\begin{pmatrix}2&1&0\\1&2&1\\0&1&2\end{pmatrix},\qquad
C=\begin{pmatrix}1&1/2&0\\0&1&1/3\\0&0&1\end{pmatrix}.$$

Its generated original-coordinate forms are
$x_1+x_2/2$, $x_2+2x_3/3$, and $x_3$, with coefficients $2,3/2,4/3$.
All are positive; equality holds only at zero. Other supplied controls cover
the zero matrix, a negative scalar, and positive/negative coefficients of
magnitude $10^{-30}$.

## 8. Transfer: exact depiction and editing

Let $\pi:S\twoheadrightarrow T$ and let $e:S\rightharpoonup S$. Define the
mathematical readout in the disjoint tagged set $T+\{\bot\}$:

$$o_e(s)=\begin{cases}\pi(e(s))&e(s)\text{ defined},\\\bot&e(s)\text{ undefined}.\end{cases}$$

The input supplies only the finite maps. Their composition and totalization
generate this observable; the input supplies no outcome partition.

For target $t$, construct the selection defect $c_t(s)=1[\pi(s)\ne t]$.
ZERO_FACE selects precisely $\pi^{-1}(t)$. Start with its indicator $F_t$.
For each live feature value $a$, propose

$$P_a(s)=F_t(s)\,1[o_e(s)=a].$$

REFINE constructs $F_t=P_a+R$. Replace $F_t$ in the next iteration by this
returned residual. ZERO_FACE supplies the positive support of the selected
part, its source members, and a witness. Continue until the residual is zero.

### 8.1 Exactness proof

Each selected part is an indicator of a subset of the current live support.
Its residual is the indicator of the complementary subset within that support.
Thus parts are pairwise disjoint. Every iteration removes at least one source
state because only feature values on the live support are proposed. The process
terminates and partitions the original fiber.

Each nonempty part has a constant $o_e$ value and an actual source witness.
Every original source is removed by exactly one part, so no possible outcome is
omitted. Only nonempty parts generate outcome tokens/paths, so no spurious
outcome is introduced. Therefore the displayed alternatives are exactly

$$\{\pi(e(s)):s\in\pi^{-1}(t),e(s)\text{ defined}\}
\cup\{\bot:\exists s\in\pi^{-1}(t),e(s)\text{ undefined}\}.$$

No convex combination or path interior denotes another source or target.
Partiality is a tagged outcome, not a target string or an enabled identity edit.

### 8.2 Views and operation

The source pane has one token per source state, grouped by the generated
projection fibers. Selecting a source highlights its image. The preview marks
its exact successor and successor image, or the crossed disabled outcome. The
enabled edit button follows the exact source path; a disabled edit cannot apply.

The related pane has one token per target and a separate disabled cross.
Selecting a target draws a path to each exact alternative. Activating an
alternative selects its retained source witness and exposes the corresponding
source transition. A target self-loop and disabled cross are distinct.

Thus a source edit is visible as movement of the selected state/preview between
tokens and possibly between projection regions. Projection uncertainty is
visible as multiple outgoing paths whose source witnesses lie in one fiber.
This uses generated membership and incidence, rather than a printed list alone.

The common rule that discovers the usable distinction is REFINE applied to the
composed outcome feature, with ZERO_FACE selecting the live support and each
nonempty part. The token shapes and click-to-follow gesture are authored generic
style; the alternatives, their source distinctions and witness paths are derived.

### 8.3 Required control and relabelling

The generated results are:

| Input | Outcomes at $u$ | Witnesses |
|---|---|---|
| $e(a)=c,e(b)=b$ | $v,u$ | $a,b$ respectively |
| Delete $e(b)$ | $v,\bot$ | $a,b$ respectively |

At $v$, the only outcome is disabled because both $c,d$ have undefined edits.

Both inputs were also tested after relabelling and reordering both sets.
The source relabelling is $a\mapsto\text{delta}$,
$b\mapsto\text{alpha}$, $c\mapsto\text{beta}$,
$d\mapsto\text{gamma}$; target relabelling is
$u\mapsto\text{disabled}$ and $v\mapsto\Omega$.
The target literally named `disabled` remains distinct from the disabled tag.
The outcome sets transform under these relabellings, and every returned witness
remains valid. Reordering can change the selected witness: the disabled outcome
at $v$ uses $c$ originally and uses $\text{gamma}$, the renamed $d$, after
reordering. The selector chooses the first valid source in the current input order.

### 8.4 Independently chosen unbounded family

The independent `transfer_chooser` agent selected the following family after
the freeze, without inspecting the implementation or vocabulary. For every
$n\ge2$,

$$S_n=\mathcal P(\{1,\ldots,n\}),\quad T_n=\{0,\ldots,n\},\quad\pi(U)=|U|.$$

The edits insert 1 when absent, remove 1 when present, and toggle 1 only when
2 is present. This gives $2^n$ source states and $n+1$ targets. The supplied
instances use $n=2,3,6$, with 4, 8 and 64 source states.

The chooser independently predicted, for target $k$,

$$O_{\rm insert}(k)=\{k+1:k<n\}\cup\{\bot:k>0\},$$
$$O_{\rm remove}(k)=\{k-1:k>0\}\cup\{\bot:k<n\},$$
$$O_{\rm toggle}(k)=\{k-1:2\le k\le n\}
\cup\{k+1:1\le k<n\}\cup\{\bot:k<n\}.$$

For example, at $k=2$ and $n\ge3$, the gated toggle has outcomes $1,3,\bot$:

| Source witness | Exact edit | Projected outcome |
|---|---|---|
| $\{1,2\}$ | $\{2\}$ | $1$ |
| $\{2,3\}$ | $\{1,2,3\}$ | $3$ |
| $\{1,3\}$ | Undefined | Disabled |

The frozen generator produced all three distinctions without modification or
construction hints. Every predicted target/edit set matched, across **42**
target/edit cases. The theorem in Section 8.1 applies to every $n\ge2$, not only
the tested instances. `transfer/FAMILY.md` proves the prediction formulas by
membership cases; `selection.json` records all selected inputs and witnesses.

### 8.5 Freeze provenance and results

| Event | Time in America/New_York (EST) |
|---|---|
| Generator/checker/renderer/viewer/vocabulary freeze | 2026-11-29 15:19:44.185748 |
| Independent family selection | 2026-11-29 15:22:02 |
| Frozen transfer run began | 2026-11-29 15:23:40.245550 |
| Frozen transfer run completed | 2026-11-29 15:23:40.554905 |

The machine-readable records retain UTC timestamps, five hours ahead of these
displayed Eastern Standard Times.

The manifest records the content hash of every executable core file, test file,
and the vocabulary. The runner verified the same fingerprint before and after
the trial. All seven transfer inputs passed. There were no post-freeze changes
to those files and no transfer failures in this run.

The complete brief, including the control and transfer input class, was known
before implementation. A renderer/model fixture exercised the four-state
control before the freeze; this exposure is recorded in the manifest. The
additional subset family was selected by a separate agent only afterward. This
is a prospective instance-transfer test within the declared input class, not
a blinded discovery of an unknown input language or a human-independent study.

## 9. Ablation and reuse evidence

The executable exposes `--disable REFINE` and `--disable ZERO_FACE`. Removing
either rule produces `SearchExhausted`, not a false mathematical judgment, on
each of these previously successful derivations:

| Input | REFINE removed | ZERO_FACE removed |
|---|---|---|
| `finite_basic` | Cannot construct the residual part and its identity | Cannot derive the selected zero support used by the implication inference |
| `quadratic_chart` | Cannot construct the next residual square decomposition | Cannot derive the required exact equality conditions |

Parsing, rendering and the independent checker remain unchanged. The tests
also verify that the unchanged checker still accepts the original certificates.
The ablation records are in `examples/run-report.json`.

The common operation is not merely a compulsory trace entry: its returned
residual or support is consumed by the next construction step. The source code
and complete candidate traces expose that dependency. The same calls construct
the fiber splits and witness classes in the transfer trial.

## 10. Information loss, auxiliaries and choices

**Finite proofs.** Summing premise defects forgets which particular premise
failed. Grouping equal $(R,H)$ tuples forgets source identity and unqueried
predicates in that proof view. The stable source atlas and retained member
indices preserve access to those facts. The distinct-full-signature examples
make this loss explicit: many unique source signatures map to three proof marks.

**Quadratics.** $x\mapsto y=Lx$ is bijective. Passing to amplitudes $y_i^2$
forgets signs of coordinates; grouping equal $d_i$ further hides which amplitude
contributes at a coefficient pin. The certificate retains every linear form and
index. The sign loss preserves nonnegativity and exact zero conditions, but it
does not identify an arbitrary original vector from its amplitudes.

**Edits.** The target view identifies source states with equal projection. It
deliberately forgets which source was selected. Outcome splitting identifies
sources with equal projected post-edit value while retaining a preimage list
and one witness. It preserves exactly the requested alternatives. It need not
show every internal distinction in a source label, since the mathematical input
models source states as distinct finite identities.

**Auxiliaries.** Defects, scaled residuals, square linear forms, coordinate
changes, selection defects and outcome indicators are generated auxiliary
expressions. They are bound to input values or coefficients by exact identities.
No latent source state or target value is added by a proof mixture.

**Choices not determined by the facts.** State-list order, token glyphs, region
layout, rank spacing, colors, witness selection among equivalent sources, pivot
tie breaking and the optional initial coordinate chart are conventions. They
are disclosed in `VOCABULARY.md`. Changing them consistently preserves the
proved relations; they are not claimed unique or perceptually optimal.

## 11. Construction and certificate costs

All counts below separate arithmetic/record counts from rational bit lengths,
label lengths and rendered byte size.

For a finite table with $N$ states and $m$ predicates, source indexing reads
$Nm$ entries. For a query with $p$ premises, defect construction takes $O(Np)$
additions; residual construction and coefficient grouping scan $N$ states.
Sorting the distinct tuples adds its ordinary finite sorting cost. At most two
scale constructions are retained. The full binding and source views grow with
the supplied table even when the proof observations remain bounded.

For an order-$n$ quadratic, this reference implementation constructs all active
square candidates and recomputes exact chart inverses. It uses $O(n^4)$ rational
arithmetic operations and can publish $O(n^4)$ rational entries in SEARCH traces.
It does not claim the optimized $O(n^3)$ arithmetic cost of a specialized
elimination implementation. The visible coefficient rail has at most $n$ marks;
retained coordinate equations require up to $n^2$ rational coefficients.

For a finite edit system with $N$ source states, $M\le N$ targets and $q$ edits,
let $k_t$ be the number of nonempty outcome classes in fiber $t$. Publishing all
indicator candidates uses $O(N\sum_t k_t^2)$ coefficient records per edit.
Since $\sum_t k_t\le N$, $O(qN^3)$ is a conservative arithmetic/record bound,
including the implementation's list scans. The source and quotient panes have
$N$ and $M+1$ tokens; the relevant outcome paths are at most $M+1$ per target.
This implementation favors explicit traces over minimum storage.

For exact bit complexity, each rational operation incurs its actual integer
arithmetic and reduction cost on the intermediate numerators/denominators.
No bound stated here treats arbitrarily large rationals as fixed-size machine
numbers. The proof requires only exactness and termination, not a bit-optimal
complexity claim.

## 12. Validation evidence and limits

The frozen suite has **47 passing tests**. Its executable scope checks include:

- 64 two-state, three-predicate Boolean tables, with 24 queries each: **1,536**
  implication queries checked against direct finite semantics.
- All **125** symmetric $2\times2$ matrices with independent entries in
  $\{-2,-1,0,1,2\}$.
- All **729** symmetric $3\times3$ matrices with independent entries in
  $\{-1,0,1\}$.
- **42** rational congruence cases of orders 1 through 7 with known signed
  diagonal constructions.
- Empty premises, vacuous intersections, zero and singular matrices,
  zero-diagonal shears, very small rationals, and an exact 5,001-digit rational.
- Deliberate corruption of algebra, witnesses, kernel bases, plot coordinates,
  group memberships, source scenes and observations.
- A consistently corrupted alternate bound, with arithmetic and geometry
  adjusted to scale $1/4$, rejected while the original unit proof remains sound.
- Answer-text deletion, isolated checker execution, and both rule ablations.

There are 14 generated proof controls, two extra distinct-signature bounded
observation examples, and seven post-freeze transfer inputs. All their
certificates verify. Their raw results and times are included.

The unchanged JavaScript transition model was also executed against the complete
transfer data: **244** source-edit cases, **50** target/edit cases, and **83**
outcome-witness selections passed. These exercise actual preview, apply,
disabled and witness state changes in Node. SVGs were rasterized and visually
inspected.

**Validation limit:** browser DOM events were not executed in this environment.
Playwright had no installed browser executable, and the Chromium wrapper pointed
to a missing binary. The HTML and its event bindings are supplied in full; the
underlying transition functions were tested. This limitation is not presented
as a successful end-to-end browser test.

## 13. Comparison with the requested baselines

Jamnik, Bundy and Green's reported DIAMOND workflow has a user choose the initial
diagram and construct example proofs; the system abstracts and verifies a
schematic proof. The paper calls it an interactive proof checker and identifies
automated discovery as future work [1, pp. 299, 317–318]. Here the input author
supplies no example proof. Within the declared classes, fixed proposal rules
construct the intermediate expressions, and exact identities justify all
instances without generalizing from a finite sample.

Penrose separates Domain declarations, Substance assertions, and Style mappings
to visual primitives/constraints. Reusable Domain/Style packages can let an end
user supply Substance alone; Style specifies visual meaning, not only cosmetics
[2, Section 3]. This implementation likewise supplies authored generic visual
semantics. Its additional task-specific deliverable is an explicit chain from
generated algebra to elementary geometric observations to a checked judgment.
It does not claim that eliminating per-instance style input eliminates authored
visual knowledge.

The controls' convex-hull and congruence baselines remain useful comparisons.
This implementation uses exact quadratic congruence, but constructs it through
the common residual rule. Its finite proof uses the generated nonnegative
residual $G-H$, with optional stronger domination, rather than requiring a
supplied convex hull. The reuse claim rests on the actual synthesis dependency,
ablation and transfer trace, not on rendering both baselines with one graphics API.

## 14. Requirement closure and remaining scope boundary

| Requirement | Resolution |
|---|---|
| Mathematical data without supplied visual design | Three documented mathematical JSON formats |
| Reusable primitives and executable search | Frozen vocabulary and common `split_search`, ZERO_FACE, QUOTIENT, EMBED |
| Construction, visible meanings and inference | Input-bound algebra and scene certificates, elementary observations, scope proofs |
| Finite true/false/empty cases and repeated queries | Complete theorem, counterexamples and stable source atlas |
| Unbounded family with bounded observations | Three marks and six comparisons; distinct-full-signature variant included |
| Arbitrary rational symmetric matrices and all equality cases | Rational refinement/congruence theorem and exact kernel or negative witness |
| Rational invertible change, singular and off-diagonal examples | Generated controls and independently replayed chart steps |
| Evidence surviving removal of verdict and oracle | Unlabelled certificates and isolated standalone checker |
| Changed input defeating the original reason | One-entry finite failure and one-entry quadratic failure |
| Two sound constructions with different consequences | Unit versus tight domination, plus a distinguishing reading/edit |
| Common rule ablation on both proof families | REFINE and ZERO_FACE ablations with fixed parser/renderer/checker |
| Full-source edit, quotient ambiguity and reason witnesses | Generated paths, exact alternatives, apply/disabled controls |
| Specified edit/deletion/relabel controls | Four frozen transfer runs, all checked |
| Independent unbounded transfer family and freeze provenance | Post-freeze subset family, three instances, hash/time/chooser records |
| Fresh-family instructions and broader guarantee | README experiment procedure and finite-conic soundness lemma |
| Prior-art and omitted designer input accounting | Sections 3 and 13 |

No mathematical case within the stated input classes is left open. Outside
those classes, a new mathematical adapter and its identity/realizability proof
would be required. General invention of visual languages and empirical claims
about usability are not asserted by this result.

## References

[1] Mateja Jamnik, Alan Bundy and Ian Green. *On Automating Diagrammatic Proofs
of Arithmetic Arguments*. Journal of Logic, Language and Information 8,
297–321 (1999). [DOI](https://doi.org/10.1023/A:1008323427489).
[Author-hosted paper](https://www.cl.cam.ac.uk/~mj201/publications/pub910.jolli1999.pdf).

[2] Katherine Ye et al. *Penrose: From Mathematical Notation to Beautiful
Diagrams*. ACM Transactions on Graphics 39(4), Article 144 (2020).
[DOI](https://doi.org/10.1145/3386569.3392375).
[Official paper](https://penrose.cs.cmu.edu/media/Penrose_SIGGRAPH2020.pdf).
[Project page](https://penrose.cs.cmu.edu/siggraph20).
