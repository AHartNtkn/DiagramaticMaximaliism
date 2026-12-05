# Q188 resolved: derive an interaction coordinate from lawful changes

## Result and claim

The main construction is an operable diagram for changing a **labelled spanning
tree**. Its movable gap changes the native edge set. The gap and its cyclic
track are derived from legal completions of an independently specified brief.
The operator chooses the outcome; no producer-selected final tree is supplied.

A second designer applied a frozen guide to an undisclosed nonlinear matrix
brief. That application produced a **circular track**, two explicit native
branches, a restricted semicircle when an inequality is added, and a refusal
when the requested value is impossible. Its native decoder and authorized
continuous paths are proved below.

These results establish two constructions and a recorded transfer of a design
procedure. They do not establish a universal interface compiler, a uniquely
best geometry, superiority to equally expressive grammar search, or human
learnability. Those broader claims are distinguished from the obligations of
this request, rather than silently treated as established.

### Deliverables

| File | Purpose |
|---|---|
| `figure.html` | Complete standalone spanning-tree interface; open in a browser |
| `physical-figure.svg` | Printable construction: put one opaque token on a labelled slot |
| `physical-triangle.svg` | The same physical design on a different allowed starting tree |
| `physical-one-choice.svg`, `physical-blocked.svg` | The independently specified restriction changes |
| `transfer.html` | Complete standalone finite-resolution matrix interface |
| `designer-guide.md` | Guidance frozen before disclosure of the second brief |
| `baseline-design.md` | Main mathematical design frozen before disclosure of its variants |
| `transfer-design-frozen.md`, `transfer-report.md` | Second designer's frozen design and full derivation |
| `operator-review.md`, `operator-prediction.md` | Independent diagram reading, predictions and native readback |
| `verify-native.py`, `verify-engine.cjs` | Independent exact native oracle and comparison with the actual JS engine |
| `figure-event-check.js`, `verify-variants.cjs` | Actual application handlers tested through a documented DOM test double |
| `transfer-verify.py`, `transfer-dom-verify.js` | Matrix-native checking and actual-handler checking |
| `compare-baselines.py` | Executable exact comparison with symbolic, solver and grammar baselines |
| `briefs/` | Unmodified independent native briefs |

The HTML files have no external runtime dependencies beyond a browser. The
mathematical verification scripts use Python's standard library and Node's
built-in modules. Browser execution was unavailable in the production
environment: the Chromium launcher had no executable, and one installation
attempt was refused with HTTP 403. Consequently **no browser integration test
or human usability experiment is claimed**. The provided physical construction
is independently reproducible without a browser. Actual JavaScript event
handlers, exact native outputs, and generated SVG geometry were checked by the
methods reported in section 8.

## 1. What must be supplied, derived, and chosen

Let \(X\) be the native state family, with its specified equality. A law is a
predicate on states. Authorization is a relation on endpoints or a predicate
on paths. These are different data: knowing that \(x,y\in X\) does not imply
that replacing \(x\) by \(y\) is authorized. The main brief explicitly
authorizes every pair of spanning trees of its fixed graph. The matrix brief
explicitly authorizes continuous paths within its stated family.

For a current state \(x\), an intended reading \(q\), and a requested value
\(v\), first determine

\[
F_x(v)=\{y\in X:A(x,y)\text{ and }q(y)=v\},
\]

where \(A\) includes the actual authorization. For path-restricted briefs,
replace endpoint authorization by an explicit permissible path witness.
Distinguish an empty set, one state, several states, and a positive-dimensional
set. A solver's arbitrary answer does not resolve a missing operator choice.

An interface adds a physical event interpretation and may add a locality or
preservation policy. Those additions must be named. In this construction,
minimal changed support is an added locality policy. Required edges are native
constraints. Polygon size, origin, reflection, color and hit-region radius are
display or device conventions. None is described as the user's unstated
intention.

An exact device coordinate \(h\) is useful when it has an explicit native
decoder \(d\). If displayed coordinates \(e(x)\) satisfy

\[
d(e(x))=x,
\]

then the diagram retains the distinctions needed for native readback. If the
intended quantity alone has several preimages, retain an additional coordinate
or expose a choice. Do not quotient distinct native states merely because they
have the same intended reading.

For a device event \(g\), correctness requires that the committed result
\(d(g(e(x)))\) satisfy native laws and authorization. The device must also
expose the consequences it promises. During a preview, the committed state
and the preview are distinct stored values; the preview is not passed off as
an already enacted native change.

## 2. Constructive design procedure

The complete frozen procedure is in `designer-guide.md`. Its operational core
is as follows.

1. Derive the outcome relation from the native description and the purpose,
   before choosing handles or gestures.
2. If needed, add an explicit small-change policy. For finite sets of native
   facts, order changes by inclusion of their changed supports. Preserve all
   incomparable minimal outcomes.
3. Find observables that recover the native state in the intended local family.
   Prove the inverse decoder; expose every extra branch distinction it needs.
4. Compute relations between permissible changes: native incidence,
   continuation, dependence, boundaries, and identifications.
5. Use those relations to construct the operating geometry. Assign physical
   pointing and movement to the derived coordinate, state the commit rule, and
   derive the behavior of all other readings from the decoder.
6. Recompute after a native constraint, starting state, or purpose changes. An
   unjustified control must be changed or refused.

The procedure is not a supplied list of tree swaps or matrix rotations. It
does, however, use mathematical reasoning, native predicates, finite search,
algebra, generic drawing, and explicit physical conventions. Those are charged
resources. The guide does not uniquely determine observables or visual style;
the second designer's choices are recorded rather than concealed.

Two independently recognizable structural conditions drive the constructions:

| Condition derived from the native description | Interaction derived after recognizing it |
|---|---|
| Minimal outcomes are \(U\setminus\{f\}\), and the possible missing edges lie on a native simple cycle | A labelled cycle with one movable gap; dropping on \(f\) chooses that missing edge |
| Two recoverable affine observables satisfy \(u^2+v^2=1\), with a proved inverse to native entries | A point on a calibrated circle; its horizontal position retains the branch distinction |

The first condition can be checked by finite predicates and endpoint incidence
without assuming a gap gesture. The second follows by eliminating a native
equation and completing a square before an angle or a draggable point is
introduced. Thus the defining relations do work in determining both the
controls and their geometry. The circle and gap metaphors are justified design
choices, not the only possible choices.

## 3. Independently specified main brief

The native-brief author supplied

\[
V=\{A,B,C,D,E\},\qquad
E=\{AB,BC,CD,DE,AC,BD,CE,AE\},
\]

the family of spanning trees on this fixed labelled graph, initial state

\[
T_0=\{AB,BC,CD,DE\},
\]

and the purpose \(AE\in T'\). All transitions between legal trees were
authorized. No change-cost, preferred final tree, mandatory edge, control,
layout, candidate edit, or gesture interpretation was supplied.

Native equality is equality of the edge subsets on these fixed vertex labels.
An unlabeled graph isomorphism does not identify two states. The figure edits
the edge subset itself; moving a label or selecting a proposed addition does
not do so.

The brief was deliberately chosen by a separate model agent for small exact
checking and ambiguity. It was not randomly sampled. Its author knew the
overall request, but did not receive a preferred interaction. That is the
scope of the independence claim.

### 3.1 Derive the local changes

For an absent desired edge \(e\), enumerate every legal \(Y\) with \(e\in Y\).
For each, calculate

\[
\Delta_T(Y)=T\mathbin{\triangle}Y.
\]

Retain \(Y\) exactly when no qualifying \(Z\) satisfies
\(\Delta_T(Z)\subsetneq\Delta_T(Y)\). This policy avoids unnecessary native
membership changes, while refusing to choose between incomparable options.
It is a design policy, not a hidden addition to the brief's authorization.

**Proposition 1.** For every finite simple graph, spanning tree \(T\), and
absent edge \(e=uv\), these minimal outcomes are exactly

\[
T'=T\cup\{e\}\setminus\{f\},\qquad f\in P_T(u,v),
\]

where \(P_T(u,v)\) is the edge set of the unique tree path from \(u\) to
\(v\).

**Proof.** The unique path together with \(e\) is a simple cycle \(C\).
There is no second cycle in \(T+e\): any cycle must use \(e\), and deleting
that edge from the cycle would give a second \(u\)-to-\(v\) path in the
tree. Every tree \(Y\) with \(e\in Y\) must omit some \(f\in P_T(u,v)\),
because otherwise \(C\subseteq Y\). The state \(T+e-f\) has no cycle and
remains connected: the rest of \(C\) supplies an alternative route between
the endpoints of \(f\). Its changed support is \(\{e,f\}\), a subset of
\(\Delta_T(Y)\). No proper subset of \(\{e,f\}\) can perform the request:
the empty change leaves \(e\) absent, adding only \(e\) makes a cycle, and
removing only \(f\) leaves \(e\) absent. Therefore these and only these
supports are minimal. □

The executable producer first enumerates the native predicate and computes
minimal supports. Independently, it reconstructs the path by graph traversal.
Their agreement is checked over every legal start and request. The derivation
does not use a precomputed table of successful edits.

### 3.2 Derive the visible coordinate and geometry

Put \(U=T\cup\{e\}\) and \(C=P_T(u,v)\cup\{e\}\). In the family
\(\{U\setminus\{h\}:h\in C\}\), exactly one cycle edge is absent.
Consequently the missing edge \(h\) is an injective native coordinate, with
inverse

\[
d_U(h)=U\setminus\{h\}.
\]

The source tree corresponds to \(h=e\). A destination \(h=f\ne e\) performs
the requested insertion. The native endpoint-incidence relation gives the
cyclic order of vertices and edges. A regular polygon realizes that order;
its starting corner and reflection do not change the native interpretation.
The polygon's side count is calculated from the cycle, not fixed in advance.

The person takes hold of the **gap**. Moving it to the slot labelled \(f\)
selects \(d_U(f)\). The movement does not ask a separate solver to decide
which edge to remove. Every allowed removal has a distinct visible slot.

For the initial brief, the cycle is \(A-B-C-D-E-A\), so the control has five
slots and four destination choices. There are 24 authorized trees with
\(AE\) present; the local policy exposes four in this chart. The other
authorized trees are not declared illegal. Section 3.4 proves reachability
through successive charts. Counts are reproduced by `verify-native.py` and
`compare-baselines.py`.

### 3.3 Complete operating contract

In `figure.html`, select an absent edge in the native graph or its menu. The
initial requested edge is AE. The generated cycle displays an amber gap and
every eligible removal. Inspect a slot's preview, drag the gap to it, and
release. Clicking a slot or activating its keyboard control performs the same
discrete replacement.

The native tree remains fixed during the drag. A valid release commits
\(T+e-f\); a release outside the eligible hit regions cancels. Each hit region
has radius 31 SVG units in a viewBox of width 500. The native values remain
finite edge memberships, so floating screen coordinates never become native
numeric data. Keyboard controls supply exact alternatives to pointing.

The commit promise is:

- \(e\) becomes present and \(f\) becomes absent;
- every other edge membership stays fixed;
- connectedness, acyclicity, and four-edge cardinality are preserved;
- every active required or forbidden edge condition is satisfied.

The exact degree change at a vertex \(w\) is

\[
\deg_{T'}(w)-\deg_T(w)
=\mathbf1_{w\in e}-\mathbf1_{w\in f}.
\]

The figure prints the native edge set, degree tuple, legality, and whether the
initial AE purpose is currently met. A later request for another edge does
not silently make AE mandatory. The operator can explicitly require AE if
that preservation promise is wanted.

The printed construction uses one opaque token. Put it on AE initially; place
it on an eligible labelled slot to commit. The printed decoder reads all cycle
edges except the selected gap, together with the explicitly listed unchanged
edges. Lifting a token is a preview; the last committed tree persists. For a
later move from gap \(g\) to gap \(h\) in the same printed chart,

\[
T_h=T_g\cup\{g\}\setminus\{h\}.
\]

Thus a later move restores the previous gap edge. It does not repeatedly add
AE. This distinction was checked and corrected in the printed instructions.
The physical slot radius is 24/1000 of page width; the slot label determines
the exact discrete value.

### 3.4 Reachability and actual restrictions

Let \(R\) be required edges and \(D\) forbidden edges, with the current tree
legal. A desired \(e\in D\) is refused. Otherwise the eligible removals are
the edges of \(P_T(u,v)\setminus R\). If that set is empty, every possible
state satisfying the desired insertion would include the required cycle, so
the request is impossible. No other rearrangement can repair it.

**Proposition 2.** For any two trees \(T,S\) satisfying the same required and
forbidden edge conditions, the derived exchanges reach \(S\) from \(T\) in
exactly \(|S\setminus T|\) gestures.

**Proof.** If \(T\ne S\), choose \(e\in S\setminus T\). Its cycle in
\(T+e\) has an edge \(f\notin S\), since a tree cannot include the entire
cycle. Every required edge belongs to \(S\), so this \(f\) is removable.
The inserted \(e\) is not forbidden. The exchange increases
\(|T\cap S|\) by one without removing an edge of \(S\). Iterate. Each
gesture inserts one edge, so fewer than \(|S\setminus T|\) gestures cannot
insert all the initially missing target edges. □

This is a reachability theorem. The live operator is not supplied with a
solved target \(S\), and the implementation does not use this proof to choose
the operator's destination.

## 4. Changes withheld from the primary designer

The native author wrote the following variants before seeing the design. The
primary designer froze `baseline-design.md` before opening them. The same
derivation handles all three.

| Change to the native input | Derived interaction | Native consequence |
|---|---|---|
| Require AB, CD and DE; request AE from \(T_0\) | Only the BC slot remains eligible | \(\{AB,CD,DE,AE\}\) is the unique permitted outcome |
| Require all four edges of \(T_0\); request AE | No eligible destination; guard explains the required cycle | The tree stays \(T_0\); the requested native state does not exist |
| Start at \(T_1=\{AC,BC,BD,CE\}\); request AE | The path is A–C–E, so the generated track is a triangle | Either AC or CE may be removed; BC and BD stay fixed |

These are changes in admissibility or the starting state, not requests to use
a particular gesture. The last row changes the actual geometry. The first two
change its choice structure and can remove the operation entirely.

The primary HTML was written before its author received the variants, but its
first file hash was recorded after that message. Accordingly, the record
supports a **prior frozen mathematical rule**, not a cryptographically
timestamped pre-disclosure implementation. The same implementation required no
variant-specific change. Its later wording correction distinguishes four
minimal outcomes from all 24 authorized AE-containing trees.

## 5. Independent operator review

A reviewer received the initial printed figure, instructions, and AE purpose,
without producer solution code or target-outcome data. The reviewer chose
destinations and wrote predictions before recording placement instructions.
The reviewer was the separate native-brief author, not a human participant.

| Operator-selected placement | Recovered native tree | Degrees A,B,C,D,E |
|---|---|---|
| From \(T_0\), put the gap on BC | \(\{AB,CD,DE,AE\}\) | \((2,1,1,2,2)\) |
| From \(T_1\), put the gap on AC | \(\{BC,BD,CE,AE\}\) | \((1,2,2,1,2)\) |
| In the first chart, move gap BC to CD | \(\{AB,BC,DE,AE\}\) | \((2,2,1,1,2)\) |

For example, the first outcome is the path B–A–E–D–C. It is visibly connected
and acyclic and has four edges. The reviewer independently checked all six
initial destinations across the two printed figures and every distinct
successive pair of permitted gaps. `operator-check.py` does not import the
producer or its outcome data.

The reviewer found the repeated-placement wording defect and a text overlap
in the triangle. Both were corrected and re-inspected. The final review
records the original defects and the revised image hashes.

This review establishes that this model agent could read the control,
predict consequential changes, issue a reproducible physical placement
instruction, and recover the changed native tree. No person or actuator was
observed moving a physical token. The separate actual-handler tests exercise
software pointer and keyboard callbacks through a DOM test double; they are
not a browser usability observation.

## 6. Second designer, fresh native brief

The guide was frozen before the primary designer read the held-out file. A
second designer read that guide and then the file, without inspecting the
primary brief, figure, or implementation. The second designer froze its
interaction design before revealing the subject to the primary designer.

The new native state is a symmetric matrix in a **fixed ordered basis**,

\[
M=\begin{pmatrix}a&b\\b&d\end{pmatrix},\qquad
a+d=3,\qquad ad-b^2=2,\qquad M>0.
\]

Native equality is entrywise equality. Basis changes do not identify states.
Start at \(M_0=\operatorname{diag}(1,2)\). Authorized changes are continuous
paths within this family. The purpose is \(b=2/5\). No path, angle, control,
renderer, orientation, or preferred diagonal response was supplied.

### 6.1 Derivation and exact native readback

Eliminating \(d\) gives

\[
a(3-a)-b^2=2
\quad\Longleftrightarrow\quad
(2a-3)^2+(2b)^2=1.
\]

Therefore take the recoverable observables

\[
u=a-d=2a-3,\qquad v=2b.
\]

The feasible values form a circle, with inverse

\[
M(u,v)=
\begin{pmatrix}
(3+u)/2&v/2\\
v/2&(3-u)/2
\end{pmatrix},\qquad u^2+v^2=1.
\]

This is a bijection, and both directions are continuous. Substitution gives
trace 3 and determinant \((9-u^2-v^2)/4=2\). Also \(1\le a\le2\), and

\[
(x\;y)M(x\;y)^\mathsf T
=a\left(x+\frac ba y\right)^2+\frac2a y^2>0
\]

for every nonzero pair \((x,y)\). This proves positive definiteness without
assuming the display's verdict. Conversely, every state in the given native
family satisfies the circle equation and is recovered entrywise.

The circle is therefore the operating geometry, rather than a chosen
illustration of a solver's answer. Horizontal movement changes \(a\) and
\(d\) in opposite directions. Vertical movement changes \(b\). The point's
horizontal position retains the branch that a single b-slider would discard.

The requested \(b=2/5\) is the line \(v=4/5\). Its two intersections have
\(u=\pm3/5\), giving the two distinct native matrices

\[
M_-=
\begin{pmatrix}6/5&2/5\\2/5&9/5\end{pmatrix},
\qquad
M_+=
\begin{pmatrix}9/5&2/5\\2/5&6/5\end{pmatrix}.
\]

The operator chooses an intersection. Neither the purpose nor the original
laws warrant choosing one silently. Initial state \(M_0\) is the leftmost
point \((-1,0)\), and both outcomes are reachable by continuous legal paths.

### 6.2 Changed constraints and impossibility

The held-out additional inequality \(a\le d\) becomes \(u\le0\), so the
legal operating track becomes the left semicircle. The purpose now has only
\(M_-\) as an outcome. Pointer requests on the forbidden side are refused.

The other held-out purpose, \(b=3/5\), would require \(v=6/5\), inconsistent
with \(u^2+v^2=1\). The interface reports impossibility and does not change
the committed matrix. These facts follow from the changed native equations;
no target-state solution list is supplied to the interface.

### 6.3 Finite physical resolution and continuous authorization

The implemented device has 480 exact selectable native matrices, obtained by
deriving the rational parametrization

\[
u=s\frac{1-t^2}{1+t^2},\qquad
v=\frac{2t}{1+t^2},\qquad
s\in\{-1,+1\},\qquad t=k/120,
\]

with \(-120\le k\le120\). The two signs agree at \(t=\pm1\), and each
such duplicate is identified once. Thus the full device has
\(2\cdot241-2=480\) states, and its restricted version has 241. The intended
value is exact at \(k=60\) on each side. This resolution is a device choice,
not an additional native law.

All native arithmetic uses integer fractions. Screen calculations select a
sample identifier; they do not approximate the native invariants. The preview
shows the exact resulting entries before commitment. A real-feasible request
with no selectable exact sample is distinguished from native impossibility.
For example, \(b=1/4\) requires \(u=\pm\sqrt3/2\), so it cannot be reached
by this rational device. The interface says so; it does not round and claim
success.

Every endpoint commit is accompanied by an explicit continuous path witness.
Within one sign, interpolate \(t\) linearly. Between signs, interpolate to
\(t=1\) on the first side and then from \(t=1\) on the second side. The two
decoders agree at \((u,v)=(0,1)\), and \(1+t^2\) never vanishes. In the
restricted device, both signs are -1, so the witness remains on the left
semicircle. This convention is explicit and makes no claim about shortest
paths or monotonic b. The native path is not a straight screen chord and need
not be the pointer's trajectory.

This path certificate was made explicit after the primary designer audited
the already frozen transfer design. The circular control, coordinates,
rational samples, ambiguity handling and native guards were frozen before
that feedback. The transfer report records this distinction.

### 6.4 What the transfer tests

The tested claim is that another designer can use the frozen relation-first
guide to derive a warranted control and readback on this fresh brief without
being given its crucial gesture family. The observed outcome supports that
claim for this application. The guide required mathematical work and did not
uniquely determine the axis normalization, radius, sample denominator, pointer
projection or tie convention. Those contributions are charged to the designer.

This is a model-agent transfer, using deliberately selected tractable briefs.
It is not a population estimate, a claim about arbitrary native theories, or
evidence that the geometric constructions are historically new.

## 7. Comparisons with equally credited resources

### 7.1 Exact finite comparison

`compare-baselines.py` implements direct symbolic validation, an exhaustive
native completion solver, and a supplied grammar

\[
\operatorname{Toggle}(D)(T)=T\mathbin{\triangle}D,
\qquad \varnothing\ne D\subseteq E.
\]

For any fixed start, this grammar reaches every other edge subset. It is
therefore complete for endpoint choices on this finite brief. It is not
weakened to a convenient small repertoire of handcrafted tree swaps.

| Method on the initial AE request | Exact result |
|---|---|
| Symbolically submit a complete native edge set and check it | Any of the 24 authorized qualifying trees is accepted |
| Exact completion solver, then redraw | 24 qualifying native outcomes; choosing one needs a policy or operator choice |
| Search all 255 nonempty Toggle programs | The same 24 qualifying outcomes |
| Full grammar search plus the same minimal-support policy | The same four outcomes as the gap construction |
| A separately restricted grammar of one- or two-fact toggles | 36 candidates, four qualifying outcomes; the size restriction must be charged |
| Derived gap chart | Four destinations, with an exact missing-edge coordinate and native cyclic incidence |

The same equality of endpoint choices is checked for all 180 legal
start/missing-edge pairs. The structural method has no demonstrated advantage
in endpoint expressivity or execution speed over the full grammar. Its
contribution here is the derivation of an interpretable operation and its
geometry without receiving a subject-specific edit list or coordinate binding.
An equally resourced grammar method may perform that derivation too.

For direct editing, a whole edge set counts as **one transaction**, not four
artificially separate commits. For the preselected AE figure, choosing a gap
is one placement after reading the instructions. These different input
contents do not establish a time or cognitive advantage. No such measurement
was made.

### 7.2 Resource ledger

| Resource | Symbolic editing | Solver then redraw | Supplied grammar search | This construction |
|---|---|---|---|---|
| Native laws, equality, initial state and authorization | Same input | Same input | Same input | Same input |
| Intended membership | Operator can encode it in the submitted state | Query | Acceptance predicate | Query |
| Candidate native changes | Operator supplies one result | Solver enumerates | Grammar enumerates; grammar is charged | Derived from native predicates |
| Locality / preservation policy | Optional; charge it if used | Optional; charge it if used | Same minimal-support rule when compared | Explicit added minimal-support rule |
| Choosing between surviving states | Operator's submitted state | Declared policy or operator choice | Declared policy or operator choice | Visible gap choice |
| Native-to-visible and visible-to-native meanings | Native text syntax | Renderer and query meanings must be supplied | Shape meanings and bindings must be supplied or derived | Missing-edge decoder derived; graphic conventions supplied |
| General machinery | Parsing and exact checking | Exact solving and checking | Interpreter, grammar, search and exact checking | Finite search, graph traversal, algebra, layout and exact checking |
| Operator input | Whole native state | Query plus sufficient branch choice | Depends on generated interface | Requested edge plus removal choice |
| Feedback | Checker can print all native data | Renderer can print all native data | Can use the same feedback | Edge set, degrees, legal guards and purpose status |

The renderer and structural recognizer are not free just because they are
called general. Supplying the gap decoder and polygon renderer to another
method incurs the same design information. Supplying this entire constructor
as a grammar production gives that grammar the same capability.

### 7.3 Research and project baselines

EDDIE is a substantive interaction-synthesis comparator: its author draws
static shapes and selects draggable snap points; the system generates and
ranks free-variable choices and presents previews. Its supplied geometry,
snap-point meanings and author selections matter to the comparison. This
construction begins earlier, from the native brief, while still charging its
own mathematical and graphical rules. [Sarracino et al., CHI 2017, especially
pp. 6–8](https://goto.ucsd.edu/~john/files/papers/eddie.pdf).

Bloom supplies nonlinear constraint-driven interactivity, but its documented
authoring workflow identifies draggable inputs and supplies a mouse-position
projection. Those are exactly the coordinate and gesture meanings that this
request withholds. Bloom could implement derived meanings once they are
provided. [Bloom interactivity documentation](https://penrose.cs.cmu.edu/docs/bloom/tutorial/interactivity).

Sketch-n-Sketch provides a further comparison: bidirectional evaluation
updates a supplied rendering program from changes to its output and permits
custom lenses. Its program and lenses are semantic resources, not free native
input. [Mayer, Kunčak and Chugh, 2018](https://arxiv.org/abs/1809.04209).

The linked project examples already delimit their input languages:

- The polynomial example searches a formula grammar under a one-scalar-slot
  device restriction and separately derives a spatial root test.
  [Polynomial edit readings](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/docs/domain-problems/polynomial-edit-readings.md).
- The affine engine already derives support-minimal kernel lines, legal
  intervals and pivot charts. A new fixed-margin-table example alone would
  repeat that achievement.
  [Affine handles](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/tools/engines/affine_handles/README.md).
- Q117 supplies ordered-root-line meanings and supported edit definitions;
  its intake trial demonstrates transfer within that language.
  [Q117](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q117.md).

The present result adds a discrete incidence-derived gap control and a separate
nonlinear transfer. It does not claim to subsume those engines.

## 8. Verification, evidence and corrections

### 8.1 Exact checks for the tree construction

The independent Python checker enumerates all 256 edge subsets, finding 45
trees. It compares the finite-predicate minimal supports with the cycle
derivation for all 180 start/missing-edge pairs, yielding 464 valid exchanges.
The derived cycle lengths are three in 96 pairs, four in 64 pairs, and five
in 20 pairs.

It then checks every required-edge subset of the starting tree and every
forbidden-edge subset of its complement. This gives 46,080
start/restriction/intent cases: 29,696 returned outcomes and 27,296 impossible
requests. The actual JavaScript pure functions agree with this independently
written oracle in every case. Native incidence is checked for each generated
cycle. This checks all restrictions of the implemented kind, not just the
three illustrated variants.

The shortest exchange distances are also checked for all 2,025 ordered pairs
of native trees. They equal \(|S\setminus T|\), as Proposition 2 proves.
The implementation's actual pointer and keyboard handlers pass the initial,
changed-brief, repeated-action, cancellation, stale-action, and invalid-input
checks under the documented DOM test double.

These are finite exhaustive checks, not a proof of the JavaScript engine or
the test harness for every possible graph. The mathematical propositions have
the wider finite-graph scope stated in their hypotheses.

### 8.2 Checks for the matrix construction

The independent checker verifies symmetry, trace, determinant, positive
definiteness, exact decoding and distinctness for all 480 selectable matrices,
including all 480 outputs exported by the actual JavaScript. It identifies
241 permitted matrices in the restricted device. Symbolic polynomial
identities and the path construction prove legality throughout each declared
continuous path; exact intermediate values are additionally tested.

The path-classification loop covers 230,400 ordered full-device pairs and
58,081 restricted pairs. These counts do not mean that every real point on
each path was numerically sampled. The continuous claim rests on the algebraic
identity and interval argument, not finite sampling.

The actual-handler tests check both target branches, a second start and
action, guarded releases, request changes without native mutation,
native-impossible versus resolution-limited targets, keyboard boundary
behavior, cancellation and undo. The point-selection test covers each of the
480 full-circle sample positions and each of the 241 restricted positions.

### 8.3 Corrections made during review

The main figure's text was corrected to distinguish four minimal outcomes from
all 24 authorized outcomes. The paper decoder's repeated-placement semantics
was corrected, and the triangle's explanatory text was moved clear of its
slots. An independent review of the matrix interface found that release
coordinates must be evaluated on the release event rather than inherited from
the last move event; the code and regression tests were corrected. The same review found that a second pointer could interfere with an active
drag. Pointer ownership is now enforced and regression-tested. Snap-distance
ties are declared explicitly. The native export checker also rejects five
corrupted sample/path metadata records.

### 8.4 Reproduction

From the extracted directory:

```sh
python3 verify-native.py
node verify-engine.cjs
node figure-event-check.js
node verify-variants.cjs
python3 operator-check.py
python3 compare-baselines.py
node transfer-dom-verify.js
python3 transfer-verify.py
```

`verify-engine.cjs` invokes the independent Python oracle itself. It checks
46,080 cases and is the longest finite check in this list. The other commands
can be run separately. Open either HTML file for live operation, or print the
physical SVG and follow its token instructions. `make-physical.py` regenerates
the four physical figures. Optional browser-check code is provided separately;
its presence is not a claim that a real browser was exercised here.

## 9. What the evidence cannot decide

### 9.1 The missing-policy obstruction

Suppose the same supplied brief and gesture are compatible with two hidden
intended policies whose permitted outcome sets are disjoint. A deterministic
designer sees identical input under both interpretations and must return the
same result. It cannot guarantee membership in both disjoint sets. Therefore
it cannot infer which hidden intention was meant.

This is the issue illustrated by the supplied quadratic example. Holding the
larger root fixed and holding the sum fixed yield different coefficient pairs
under the same stated smaller-root change. Lawful motion alone does not pick
one. A usable response is to expose the policy or outcome choice, or declare
and justify an added convention. If the user permits any valid outcome, no
clarification is logically necessary; the designer must simply avoid claiming
that its convention was inferred uniquely.

The tree and matrix devices expose the consequential choices directly. The
tree shows which native membership is relinquished. The matrix shows which
diagonal becomes larger. An added actual constraint can remove the ambiguity
or make the operation impossible.

### 9.2 Why no absolute grammar-escape claim follows

Any finite implementation of this designer is itself a program. An executable
grammar able to express that program, with the same constants, primitives and
input meanings, can express the same behavior. No input/output test can prove
that one extensionally equal implementation is discovery and another is only
implementation. A finite test suite also cannot exclude a sufficiently large
lookup table by observations alone.

The defensible distinctions are informational and procedural: what native
brief was supplied, what subject-specific edit and coordinate meanings were
withheld, which general resources were available, what rule was frozen before
a new brief, and what was actually derived afterward. The source, guide,
independent checks and access-limited reviews provide that record here. They
support a bounded discovery claim without asserting that the method stands
outside every possible grammar.

## 10. Resolution of the requested obligations

| Requested obligation | Resolution |
|---|---|
| Begin with native data; license the changes | Two independent briefs state native equality and authorization explicitly |
| Withhold controls, meanings, repair policy and renderer | None supplied by either native brief; added resources are recorded |
| Derive controls and geometry from relevant mathematics | Minimal completions yield a missing-edge coordinate and cycle; elimination yields a recoverable circle |
| Give an operable figure, not an animation | Two standalone interactive implementations and a printable token construction |
| Let a reviewer choose an action without a solved target | Access-limited reviewer chose destinations and recorded predictions first |
| Predict a consequence or invariant and recover the native result | Exact edge-set/degree readback and exact matrix-entry decoding, with independent native checkers |
| Continue from another start or action | Exhaustive tree checks, triangle variant, repeated gap placement, matrix second-action tests |
| Expose ambiguous or impossible changes | All gap choices, matrix branch choice, guarded required edges, semicircle restriction and impossible target refusal |
| Blind change of subject, constraint or use | Prior frozen tree rule plus withheld variants; separate frozen-guide matrix transfer |
| Fair comparisons | Full endpoint-complete Toggle grammar, symbolic and solver baselines, research comparators, equal resource ledger |
| Give a second designer usable guidance | Frozen guide applied and reported by a separate designer on an undisclosed brief |
| State wider unproved scope | No universal compiler, unique optimal geometry, human-usability result or advantage over equally expressive grammars asserted |
| Identify the actual native change | Labelled edge membership changes and fixed-basis matrix-entry changes; neither is mere proof rearrangement or cross-view selection |

The stated constructions and their mathematical promises are resolved. The
wider conjecture remains a separately delimited research claim, with a precise
transfer test and explicit limits on what these two cases establish.
