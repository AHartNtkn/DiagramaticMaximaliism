# Q125 resolution 03 — Discovering competing changes from algebraic descriptions

## Result

The missing choice can be made by **searching for parameterized descriptions of the source, then deriving one-parameter actions and their preservation promises from each description**. Neither an invariant nor an edit relation is supplied to this search.

For square-free monic complex polynomials of every degree \(n\ge2\), the construction below enumerates all smallest full-rank formula descriptions in a declared algebraic language. Their minimum size is exactly \(4n-1\) tree records. At every permitted initial polynomial, at least two descriptions survive: the search derives coefficient coordinates and individually movable linear factors. These give different one-gesture source transitions. They are not entries in a prewritten editor menu.

The fresh cubic trial discovers five descriptions, including three beyond those two. Its independent verifier checks all 13 regular parameter assignments and 39 single-parameter paths, including every intermediate state. The archive supplies the complete search, verifier, inputs, exact certificates, SVG renderer, and a browser replay of the certified gestures.

The guarantee is relative to an explicit description language, scalar-manipulation device, and minimum-description criterion. There is no claim that a source alone determines a uniquely best interaction.

## 1. Source, finite input, device, and objective

### 1.1 Mathematical states and finite specifications

For each integer \(n\ge2\), let

\[
\mathcal P_n=\{p(X)=X^n+\sum_{j=0}^{n-1}a_jX^j:\ a_j\in\mathbb C,\ \Delta(p)\ne0\}.
\]

Here \(\Delta\) is the discriminant. Thus every root is simple. Equality is coefficient equality, equivalently equality as polynomials. A list of roots, their order, and a factorization tree are not part of source identity. The source structure supplies the field \(\mathbb C\), polynomial addition and multiplication, the distinguished indeterminate \(X\), and the monic degree condition.

The executable input class is unbounded in degree and coefficient size: an integer \(n\ge2\) and \(n\) Gaussian-rational coefficients, each encoded as two rational numbers. This gives a finite initial specification of a state in \(\mathcal P_n\). The mathematical construction and gesture proofs apply to every complex state; the terminating exact compiler is claimed for this finite input class. It does not claim an encoding or equality algorithm for arbitrary unspecified complex numbers.

Intermediate states range over \(\mathbb C\), even when every control vertex is algebraic. Restricting all intermediate values to algebraic numbers would invalidate continuous dragging: a continuous image of an interval in the countable set \(\overline{\mathbb Q}\) is a point. To see this, two distinct image points have a real linear projection with two distinct real values; connectedness would force the projection to include the uncountable interval between them.

An input has just this form; coefficients are in ascending powers and the leading coefficient is omitted:

```json
{
  "degree": 3,
  "coefficients": [[0, 0], [-3, 0], [-3, 0]]
}
```

No edit relation, invariant, transition distribution, proposed factorization, reader query, handles, or mode names are passed to the compiler. The supplied operations are initially constructors of polynomial descriptions. Treating a scalar in such a description as movable is the separate device policy below.

### 1.2 Search language and cost

A description is a binary formula tree. Leaves denote \(X\), scalar constants, or independently adjustable scalar slots; internal records apply \(+\) or \(\times\). Initially arbitrary formulas are permitted. A repeated printed \(X\) denotes the same indeterminate but occupies a distinct tree record. A pointer to a previously evaluated subtree, an exponentiation instruction, division, substitution, and arbitrary encoded functions are not primitives.

A formula \(T\) with slots \(t\) denotes a polynomial \(F_T(t;X)\). It qualifies if it is identically monic of degree \(n\) and its map to the \(n\) lower coefficients has generic rank \(n\). Rank is a requirement that the description provide local coordinates for the whole source family, rather than only one preselected orbit. The objective is minimum total leaf-and-operation record count. All tied descriptions are retained, subject to the equivalence in §2. This objective is specified before the fresh source is drawn.

The criterion rewards short algebraic explanations and locally independent controls. It is not a theorem about task time, comprehension, or preferred appearance. In particular, it is legitimate for a different device or description language to favor different changes.

### 1.3 Reader access and gestures

The reader can inspect the source coefficients, the selected formula, its exact parameter assignment, and derived preservation certificates. Each scalar slot has a complex coordinate pane and a mark. A gesture captures one specific slot record and varies its value while every other slot value is frozen. The formula is evaluated throughout the gesture. The interface never recomputes an inverse and silently chooses a different assignment halfway through.

A mathematical gesture is a continuous complex path with finitely many polynomial pieces. An exactly encoded gesture uses algebraic coefficients and breakpoints; its endpoints are therefore algebraic. The geometric reachability theorem permits arbitrary complex vertices, while its effective version is restricted to algebraic starting and ending assignments. Straight segments suffice in both cases. A path is admissible exactly when it stays in the regular domain defined in §3. For an exactly encoded segment, a complete exact implementation can substitute its real parameter \(u\), form the real polynomial \(|g(u)|^2\) for each required nonzero complex polynomial \(g\), and isolate real zeros on the closed parameter interval. The delivered replay instead uses the explicit sufficient certificates in §10; it is not a general complex-plane editor.

Exact coordinates and certificates are symbolic; pixels and decimal labels are approximations. A finite display needs zoom or exact-value entry to distinguish sufficiently close positions. Pane selection, branch selection, precision, and inspection are charged in §7.

## 2. What the search discovers

### Theorem 1 — Exact minimum and exhaustive minimum layer

Every qualifying degree-\(n\) formula has at least \(4n-1\) records. The bound is attained for every \(n\ge2\). Every qualifying minimum formula is generated by the following grammar, followed by a Jacobian test:

\[
T ::= X\quad|\quad T+t_{\rm new}\quad|\quad T\cdot U.
\]

The two operands of a product use disjoint slot records. Each degree-\(d\) subtree uses at most \(d\) slots. At the root there are exactly \(n\) slots and \(n\) leaves denoting \(X\).

**Proof of the lower bound.** A formula with \(r\) leaves denoting \(X\) has degree at most \(r\), by induction through addition and multiplication. Thus \(r\ge n\). If there are \(m\) independent scalar slots, the coefficient map has rank at most \(m\), so \(m\ge n\). There are consequently at least \(2n\) leaves. A binary tree with \(L\) leaves has \(2L-1\) records, giving \(4n-1\).

At equality, every scalar slot is used once, there are exactly \(n\) \(X\)-leaves, and there are no constant leaves. A degree deficit in any subtree propagates to the root: addition cannot recover it and multiplication adds deficits. Hence an addition cannot join two subtrees with positive \(X\)-degree. A scalar-only subtree with two or more private slots passes their variation through one scalar value, making its Jacobian columns dependent in the complete coefficient map. Such a subtree is impossible. A scalar multiplication factor would put a nonconstant monomial in independent slots into the leading coefficient, contradicting universal monicity. The remaining additions therefore attach one fresh scalar to a polynomial, and the remaining multiplications join polynomial subtrees.

A degree-\(d\) subtree is itself monic and passes all its private slot variations through its \(d\) lower coefficients. More than \(d\) such slots would again force dependent columns. This proves the pruning rules. They are necessary, not sufficient; the final nonzero Jacobian determinant test is retained.

The recursively constructed Horner formula and the product of \(n\) monic linear factors both use \(n\) slots, \(n\) \(X\)-leaves, and \(2n-1\) operations. Their full rank is proved below. They attain the bound. ∎

The compiler implements the derived grammar as a dynamic program by degree and slot count. For each resulting polynomial map it computes the determinant \(J_T\) of its coefficient Jacobian and rejects \(J_T\equiv0\). Enumeration is finite for each \(n\); no polynomial running-time bound is claimed.

Two candidates are identified only when their **expanded polynomial maps agree after a permutation of scalar slots**. This removes reordered operands and duplicate syntax without altering scalar actions, their source directions, or their preservation certificates. It makes no claim about selections of arbitrary internal subtrees. Arbitrary nonlinear changes of parameter coordinates are not quotiented out: those can change which one-dimensional motions keep the other parameters fixed.

### Quadratic calibration, derived rather than entered

At \(n=2\), the only surviving seven-record maps, up to slot permutation, are

\[
H(a,b)=X(X+a)+b,\qquad R(a,b)=(X+a)(X+b).
\]

One can also see exhaustiveness directly. If the root operation is addition, the scalar side uses one slot and the other side must have two \(X\)-leaves and one slot; full rank forces the Horner expression. If it is multiplication, each side must have one \(X\)-leaf. Allocating both slots to one side loses rank, so both sides are monic linear factors. Their Jacobian determinants are respectively \(-1\) and \(b-a\), with coefficients ordered constant first.

The independent verifier also enumerates all 480 ordered seven-record trees with leaves \(X,X,a,b\) and operators \(+\) or \(\times\). It derives these same two classes without using the compiler's pruned grammar. This is a test of the discovery claim, not a call to two named constructors.

## 3. Realizations, regularity, and exact termination

A generically full-rank chart need not describe a particular input. For each candidate and input \(p\), solve

\[
F_T(t;X)=p(X),\qquad vJ_T(t)=1. \tag{1}
\]

Every solution gives a distinct regular assignment. An empty solution set rejects that candidate at that input. The usable parameter domain is

\[
U_T=\{t:\Delta(F_T(t))J_T(t)\ne0\}.
\]

The discriminant protects source simplicity; \(J_T\) protects the chosen coordinates. These are different conditions. The whole gesture, including its endpoints, must satisfy both.

**Why the exact solver terminates.** At a solution of (1), the Jacobian of those \(n+1\) equations in \((t,v)\) has block diagonal entries \(DF_T\) and \(J_T\), hence determinant \(J_T^2\ne0\). Every solution is isolated and reduced. An affine algebraic set of finite type with only isolated points has finitely many points. Thus the regular fiber is a finite reduced set, or is empty.

The compiler computes a lexicographic Gröbner basis after adjoining

\[
z=\sum_{i=0}^{n-1}k^it_i,\qquad k=0,1,2,\ldots.
\]

For two distinct assignments, equality of this linear form is a nonzero polynomial condition of degree at most \(n-1\) in \(k\). If there are \(M\) assignments, at most \((n-1)\binom M2\) integer choices fail to separate some pair. A separating choice therefore occurs after finitely many attempts.

For that choice, interpolation on the finite set expresses every \(t_i\) and \(v\) as a polynomial in \(z\). The expressions have coefficients in the input field because the set and the equations are invariant under field automorphisms fixing that field. The output is

\[
h(z)=0,\quad t_i=q_i(z),\quad v=q_v(z),
\]

with \(h\) square-free. Its roots enumerate all regular assignments. Reduced lexicographic normal forms detect this situation. If the ideal is the unit ideal, there is no assignment; conversely a proper polynomial ideal has a solution over an algebraic closure by the Nullstellensatz [S1]. This proves finite termination in exact arithmetic, without claiming feasible bounds at large degree.

**A necessary coverage boundary.** The minimum-size chart

\[
F=(X^2+a)(X+b)(X+c)+d
\]

has \(J=(b-c)(b+c)\not\equiv0\). Yet its coefficients satisfy

\[
a_3=b+c,\qquad a_1=a(b+c).
\]

It cannot produce \(X^4+X\), since that would require \(a_3=0\) and \(a_1=1\). This source is square-free: its discriminant is \(-27\). The verifier independently obtains the inconsistent Gröbner basis \([1]\). Generic rank is therefore not substituted for source-specific solvability.

**Why at least two candidates always remain.** Horner coordinates give the coefficients themselves, with a constant nonzero Jacobian and a unique assignment. In the factor product \(\prod_i(X+t_i)\), the assignments are the negated roots in every order. They exist over \(\mathbb C\), and all are distinct when the source is square-free. Its Jacobian is nonzero: if

\[
\sum_i w_i\prod_{j\ne i}(X+t_j)=0,
\]

evaluation at \(X=-t_k\) gives \(w_k\prod_{j\ne k}(t_j-t_k)=0\), hence \(w_k=0\). Thus both candidates have a regular assignment at every source in \(\mathcal P_n\).

## 4. Deriving actions, invariants, and selection meaning

Fix a chart, a regular assignment \(t\), and one selected slot \(i\). Every minimum formula uses that slot once. Consequently, with all other slots frozen,

\[
F_T(t_0,\ldots,s,\ldots,t_{n-1};X)=sD_i(X)+R_i(X),
\]

where \(D_i\) and \(R_i\) do not depend on \(s\). At a regular assignment \(D_i\ne0\), since a zero derivative would give a zero Jacobian column. The exact source action is therefore

\[
p_s=p+(s-t_i)D_i. \tag{2}
\]

This equation is a source witness for the action. It is derived by differentiating an enumerated description; it is not an input edit relation.

### Complete linear preservation promises

Write \(D_i=\sum_j d_jX^j\). Choose any \(k\) with \(d_k\ne0\). The \(n-1\) independent quantities

\[
I_j=d_ka_j-d_ja_k\quad(j\ne k) \tag{3}
\]

remain constant under (2). They characterize exactly the affine line parallel to \(d\): equality of every \(I_j\) for two coefficient vectors forces their difference to be a scalar multiple of \(d\). Any linear functional constant along the action is a linear combination of these. More generally, a polynomial that is invariant under translation by \(d\) **at every coefficient vector** is a polynomial in the \(I_j\): after the invertible linear coordinate change from \(a\) to \((a_k,I_j)\), translation invariance makes it independent of \(a_k\). This is a statement about a fixed direction on coefficient space, not a classification of functions constant accidentally on just one particular gesture. Admissibility may remove finitely many points of the line, but it does not invalidate these identities.

The implementation emits all pairwise minors \(d_ja_\ell-d_\ell a_j\), leaving pivot selection to the reader. Their coefficients depend only on frozen slot values throughout that gesture.

### Greatest factor fixed throughout a gesture

Compute the monic polynomial

\[
G_i=\gcd(p,D_i)=\gcd(R_i,D_i). \tag{4}
\]

It divides every polynomial in (2). Conversely, for \(s\ne t_i\), subtraction gives

\[
\gcd(p,p_s)=\gcd(p,(s-t_i)D_i)=G_i.
\]

Thus exactly the roots of \(G_i\) stay at their initial positions at every noninitial scalar value. Every other initial root ceases to be a root there. Divisibility, the greatest-common-divisor identity, and the corresponding nonzero cofactor resultant are source-level witnesses. No factor to retain was requested beforehand.

### What remains selected

The selected item is the particular scalar slot record \(i\) of an actual assignment \(t\) satisfying \(F_T(t)=p\). Its meaning throughout the gesture is the varying coefficient \(s\) in the fixed relation \(p_s=sD_i+R_i\). It need not be uniquely determined by the source alone.

If the formula proves that \(X+t_i\) divides the complete source polynomial, its mark may instead be placed at the source root \(r_i=-t_i\). The renderer recognizes this only when that linear factor reaches the root of the formula through multiplication operations. An expression \(X+t_i\) below an addition need not be a source factor and is not labeled as a source root.

An unordered root set is determined by the source. Ordered slot assignments, a captured root, and its path history are additional interface state. Permuting factor slots does not change polynomial identity, but forgetting that permutation during a gesture can change the selected root.

## 5. Distinct changes for every degree; global reachability

Both surviving families give nonzero actions with independent coefficient directions. They differ in one-gesture source transitions, not merely in appearance.

Start from the same source \(p=X^n-1\).

* In the discovered Horner chart, changing only the constant slot reaches \(q=X^n-4\). The straight constant path never reaches zero, so every intermediate polynomial is square-free. Since \(q-p=-3\), the initial and final polynomials have no common root. One factor-slot gesture must retain \(n-1\) roots, so it cannot perform this transition.
* In the discovered factor chart, move the root \(1\) to \(2\), fixing all other \(n\)th roots of unity. The real segment from \(1\) to \(2\) meets no other root. With \(Q=(X^n-1)/(X-1)=\sum_{j=0}^{n-1}X^j\), the endpoint is \((X-2)Q\), and its difference from \(p\) is \(-Q\). All \(n\) lower coefficients change. One Horner-slot gesture changes exactly one, so it cannot perform this transition.

These statements hold for every \(n\ge2\), with explicit source predicates \(\gcd(p,q)=1\), respectively \(Q\mid p,q\).

The distinction concerns one gesture and its preservation promises. It does not claim different eventual reachability after arbitrary gesture sequences.

### Theorem 2 — Reachability within a regular chart

For any two assignments \(a,b\in U_T\), at most \(4n\) straight scalar segments join them in \(U_T\), or at most \(2n\) captured gestures with one intermediate waypoint each.

**Proof.** Set \(h(t)=\Delta(F_T(t))J_T(t)\). Choose a staging tuple \(c\) such that all tuples obtained by replacing an initial sequence of coordinates of \(a\) by those of \(c\), and likewise of \(b\) by those of \(c\), satisfy \(h\ne0\). Each requirement is a nonzero polynomial condition on the relevant coordinates of \(c\): substituting the coordinates of \(a\), or of \(b\), witnesses nonvanishing. A finite union of proper polynomial zero sets does not exhaust \(\mathbb C^n\), so such a \(c\) exists. Gaussian-rational choices exist because they are dense and the permissible set is open and nonempty. For algebraic \(a,b\), exact tests and enumeration find one.

The resulting route uses \(2n\) coordinate lines. On each line, the restriction of \(h\) is a nonzero univariate polynomial, because its endpoints are permissible. There are only finitely many forbidden scalar values. Choose one waypoint so that neither of the two connecting line segments meets a forbidden value. Each forbidden value excludes at most two real rays of waypoint positions, so an algebraic waypoint exists. For algebraic endpoints it can be found by enumeration with exact segment tests. This yields at most \(4n\) segments. ∎

For an arbitrary partial chart this promises reachability only between its regular assignments. Since Horner and the full factor product cover every square-free source, each of those families can eventually reach every source. For exact effective waypoint search, the starting assignments are algebraic; the topological existence proof also applies to arbitrary complex assignments.

## 6. Why offer these candidates, and what the criterion excludes

All retained candidates meet the same declared optimum, provide locally independent scalar controls, and yield inspectable equations (2)–(4). Keeping ties is appropriate because no requested transition or reading task ranks their benefits. The following are stated uses of already-discovered candidates, not information used to discover them.

| Proposal | Stated use and advantage | Promise within one gesture | What it can destroy |
|---|---|---|---|
| Horner coordinates | Adjust or inspect one coefficient. The assignment is unique; a cached coefficient array needs one field-record update. | The other \(n-1\) coefficients remain equal to their initial values. | Every initial root can move; the constant-slide example has no retained root. |
| Full factor coordinates | Relocate one selected simple root while keeping the others exact. A cached ordered root array needs one field-record update if coefficient materialization is not required. | The other \(n-1\) linear factors remain divisors. | All lower coefficients can change; the root \(1\to2\) example changes every one. |

Both are nontrivial, and each makes its advertised quantity an exposed scalar. Neither is asserted to minimize every resource.

**Keeping the state fixed.** Stasis preserves every predicate and needs no source update. It provides no nonzero action and fails the full-rank coordinate criterion. It remains preferable when the only requirement is to prevent change. Our criterion excludes it explicitly rather than deriving that exclusion from algebra alone.

**Arbitrary replacement.** An unrestricted replacement command can request any legal endpoint and can guarantee only whatever is separately checked. Its endpoint family has \(n\) independent complex coordinates. For \(n\ge2\), varying one scalar in a minimum formula while freezing the others gives the affine line (2), so it cannot implement arbitrary replacement as one gesture. Replacement can instead accept \(n\) values, or a reference to a previously stored complete state. That gives it a different payload or lookup cost. It remains useful for importing a fully specified target; it has no automatic factor or coefficient preservation promise.

**Omissions.** Minimum-size enumeration can omit useful longer formulas, repeated-parameter formulas, nonlinear coordinate changes, parameterizations with extra slots, and descriptions tailored to a particular orbit. The language also omits DAG reuse, powers as single instructions, division, substitution, and transcendental functions. For example, \(p(X-s)\) describes translation of all roots while preserving their pairwise differences; substitution is not a primitive here, and the parameter appears repeatedly after expansion. A device allowing several captured controls at once would admit further changes. These are explicit boundaries of the construction, not unexamined candidates claimed to be inferior.

## 7. Gesture versus command: charge acquisition, maintenance, and reading

Compare a gesture with the command “in this chart and assignment, set slot \(i\) to \(s\), following this admissible path.” They have the same source semantics (2). A command specifying only an endpoint leaves intermediate-state semantics unspecified; to compare complete motions, charge the path or the same deterministic path policy on both sides.

Use a field-record model for algebraic operation counts, supplemented by bit cost for reading, writing, isolating, and comparing exact numbers. A field operation is not assumed constant time as bit lengths grow. Let \(L\) denote target acquisition and \(B\) the encoding length of the requested value or path.

| Charge | Direct gesture | Equivalent command |
|---|---|---|
| Initialization | Discover chart; obtain a regular assignment; draw and index its marks. | Discover chart; obtain the same assignment; establish slot addresses. |
| Target location | Acquire chart, inverse branch, pane, and mark; pay \(L\), including search or zoom. | Supply the chart, branch, and slot address, or search for them; pay the corresponding \(L\). |
| Target value or path | Precision, waypoints, and exact-entry assistance must communicate the intended \(B\) bits. | Encode the same value or path in \(B\) bits, unless a stored name substitutes lookup cost. |
| Source update | Apply (2), with the same required source caches as the command. | Apply the identical equation. |
| Legality | Certify the whole path against discriminant and chart Jacobian. | The same certificate for the same path. |
| Inspection | Read the relevant marks, values, coefficients, or certificates. | Read the corresponding result or report; the command itself is not evidence. |

Fixed-length binary addresses for \(n\) named slots need \(\lceil\log_2n\rceil\) bits. A prefix-free variable-length address scheme has at least that worst-case length. A visual scan is not free because the points were already drawn. Root isolation and branch acquisition are initialization costs. The factor chart has \(n!\) ordered assignments; printing all of them, as the small exact replay does, is factorial output. A practical implementation can expose them lazily, but must still charge whichever assignment and selection it acquires.

For a cached coefficient vector, a Horner gesture updates one record. For a factor gesture, if coefficients must remain materialized, write \(p=(X-r)Q\). Then moving \(r\) to \(s\) gives \(p_s=p+(r-s)Q\). Computing \(Q\) by synthetic division and updating coefficients costs \(O(n)\) field operations. In the \(X^n-1\) example all \(n\) coefficient records change, giving an \(\Omega(n)\) write lower bound for that cache. Maintaining only the root list changes one root record, but producing the coefficient vector later still costs work.

The reading tradeoff is also explicit. In a raw root array, returning the scalar value \(a_{n-1}=-\sum_i r_i\) requires probing every root in the worst case: change an unread root slightly, preserving distinctness, and the answer changes. In a coefficient array, that coefficient is one direct probe. Conversely, a cached selected root is one root-record probe. For the reverse comparison, take real square-free polynomials in a sufficiently small neighborhood of \(X^n-1\). Specify a fixed small disk about \(1\) that selects exactly one root throughout that neighborhood. The query asks for that root's exact value in a fixed canonical algebraic-number encoding, not a lazy reference to the input polynomial. Every coefficient affects this nonzero simple root, since implicit differentiation gives

\[
\frac{\partial r}{\partial a_k}=-\frac{r^k}{p'(r)}\ne0.
\]

In a raw coefficient-probe model without root preprocessing, an exact answer must therefore inspect every coefficient on some such inputs: perturb any unread coefficient by a sufficiently small rational amount. The disk still selects one simple root, but its value changes. The reader has observed identical records and cannot return two different canonical answers. This is a probe lower bound, not an additional universal root-solving lower bound. If the requested answer is a polynomial plus an isolating disk, that data can already denote the root. These statements concern specified raw-access and output models; caching either scalar answer changes the accounting and adds maintenance cost.

Direct manipulation supplies a spatially stable relation between a captured mark and (2), plus continuous inspection of a path. A command can perform the same algebra with the same data. There is no unsupported claim of a universal speed advantage for the gesture.

## 8. An added user requirement, symmetry, and transported selection

Add one genuine requirement:

> Every named chart handle must have a continuous value determined by the present polynomial alone over the whole square-free family. Reopening the same source must recover the same names without path history.

For a chart \(F_T\), this asks for a global continuous assignment \(\sigma\) with \(F_T(\sigma(p))=p\). The Horner chart satisfies it, since its slot values are coefficients. The full factor chart does not satisfy it for any \(n\ge2\).

For the quadratic, let \(z\) follow the two straight paths \(1\to i\to-1\), and put

\[
p_z=X^2-z^2.
\]

The two source coefficients return to their starting values. No root collision occurs: along either leg \(|z|^2=2u^2-2u+1\ge1/2\). A continuously followed root that starts at \(1\) is \(z\) and ends at \(-1\). Its negative behaves oppositely. Thus neither ordering of the factors can return to itself continuously along this source loop. A source-only continuous naming would have to do exactly that, which is a contradiction.

For higher degree, multiply this quadratic by distinct fixed linear factors whose roots lie outside a disk enclosing these two moving roots. A continuous ordering cannot transfer a label to an isolated fixed root without a collision. The same transposition obstruction remains. This is the elementary instance of path lifting and monodromy for covering maps [S2].

The requirement therefore removes the ordered factor chart and retains Horner. It need not select a unique winner: for cubics, both

\[
X(X(X+c)+b)+a
\quad\text{and}\quad
(X+c)(X^2+b)+a
\]

have polynomial inverses from their coefficients. In the second case \(c=a_2\), \(b=a_1\), and \(a=a_0-a_1a_2\). Both pass the new requirement. Other tied candidates need separate checking.

This is a requirement about **names of the offered chart slots**. A requirement for globally continuous names of all roots would be impossible even if the screen used coefficient coordinates. Changing a layout does not remove the source loop.

For a selected root, keeping the starting assignment and lifting the path gives an unambiguous continuation while roots remain simple. Locally, each simple root is an implicit function of the coefficients because \(p'(r)\ne0\); finitely many such neighborhoods along a compact path give continuation, and their disjoint root neighborhoods give uniqueness. At a fixed endpoint there are \(n\) possible selected roots and \(n!\) possible complete labelings. Their discrete information alone needs at least \(\lceil\log_2n\rceil\), respectively \(\lceil\log_2(n!)\rceil\), bits when all possibilities are allowed; precision and stored values are additional costs.

The replay checks a factor-only exchange too. Starting with selected root \(A=-1\) and root \(B=1\), move

\[
(-1,1)\to(i,1)\to(i,-1)\to(1,-1).
\]

Each stroke moves one root and preserves the other. The squared separations are respectively

\[
2u^2-4u+4,\quad4u^2-4u+2,\quad2u^2+2,
\]

which are strictly positive for \(0\le u\le1\). The source returns to \(X^2-1\), while the selected root goes from \(-1\) to \(1\). Consequently a source endpoint and a selected-root endpoint are different kinds of state.

At a collision, even a known past does not always determine a unique continuous continuation. For \(p_t=X^2-t^2\), the root paths \(t\) and \(-|t|\) agree for \(t\le0\) and disagree for \(t>0\). Our square-free domain excludes precisely this ambiguity rather than assigning an unexplained identity at the collision.

**Ties and symmetries.** Slot permutations and algebraic operand identities are removed as redundant descriptions, but assignment permutations are retained when they affect selected names. Preview order has no mathematical priority. A policy can return the invariant set of tied alternatives. It cannot make an equivariant unique choice between alternatives that a symmetry exchanges without adding symmetry-breaking information: applying that symmetry to the alleged fixed choice would have to both preserve and exchange it. A coordinate convention or a user-selected branch supplies extra information and must be identified as such.

## 9. Fresh specification with no intended interaction supplied

The search grammar, ranking, regularity rule, and compiler were fixed before the fresh data were drawn. From the first three bytes of the recorded compiler hash, \(104,139,158\), the rule \(b\mapsto(b\bmod19)-9\) gives the ascending real coefficients \(0,-3,-3\). There was one draw, producing

\[
p=X^3-3X^2-3X,\qquad\Delta(p)=189.
\]

Only the JSON in §1 was passed to discovery. This is a fresh source specification in the declared class, not a blind human-usability experiment or a new application domain. No intended interaction was supplied to the compiler.

The first run exposed a division by zero in SymPy 1.14.0's FGLM order-conversion step. The repair computes a lexicographic Gröbner basis directly from the same equations. It does not change the source, candidate grammar, objective, or admissibility filter. `backend-repair.patch` and `fresh_cubic.provenance.json` record the pretrial hash, final hash, repair, input rule, and output hashes. The original source was retained after the repair.

The resulting five minimum descriptions are as follows. Variable names are renamed locally for readability; the JSON records the exact slot indices.

| Formula | Regular assignments at this source | One selected scalar and its direction \(D\) | Derived fixed factor |
|---|---:|---|---|
| \((X+c)(X^2+b)+a\) | 1 | Move \(c\): \(D=X^2+b\) | \(\gcd(p,X^2+b)\) |
| \(X(X(X+c)+b)+a\) | 1 | Move \(a\): \(D=1\) | \(1\) |
| \(X(X+b)(X+c)+a\) | 2 | Move \(b\): \(D=X(X+c)\) | \(\gcd(p,X(X+c))\) |
| \((X+a)(X^2+cX+b)\) | 3 | Move \(a\): \(D=X^2+cX+b\) | The quadratic factor |
| \((X+a)(X+b)(X+c)\) | 6 | Move \(a\): \(D=(X+b)(X+c)\) | The other two linear factors |

Every formula has 11 tree records. Every assignment has three slots, so the independent test certifies \(3(1+1+2+3+6)=39\) paths.

For a concrete new action, the first chart has \((c,b,a)=(-3,-3,-9)\). Increasing \(c\) by \(1/8\) gives

\[
q=p+\tfrac18(X^2-3).
\]

This holds \(a_1\) and \(a_0+3a_2\) fixed while changing both \(a_0\) and \(a_2\). It retains no root, since \(\gcd(p,X^2-3)=1\). It is therefore neither a single Horner gesture nor a single full-factor gesture. The verifier certifies the entire segment, so this is a third substantive alternative rather than a new drawing of one of the quadratic modes.

For comparison, the factor chart can move the zero root by increasing its negated-root slot by \(1/4\). The resulting source is

\[
p+\tfrac14(X^2-3X-3),
\]

retaining the two nonzero roots and changing all three lower coefficients. These claims are exact gcd and coefficient statements in the supplied checks.

The SVG gallery displays all five formulas. Each pane labels a scalar or a proven source root, gives its approximate coordinate with an axis scale, and shows a certified target. Exact assignments, source directions, fixed factors, and path polynomials remain available in the JSON. The browser replay exposes every returned assignment and every certified slot segment. Its pointer gesture and numeric command set the same rational progress value on the same segment; changing the chosen slot or assignment resets to the original source.

## 10. Independent checks and replay

`constructor_search.py` performs discovery. `check_discovery.py` does not import it. The checker reconstructs formulas from tree data and source coefficients, using a separate monomial encoding and independent enumeration of unrestricted minimum trees for degrees two and three.

The raw quadratic enumeration has 480 ordered trees, 34 distinct expanded polynomials, six universally monic slot-permutation classes, and two generically regular classes. The cubic enumeration has 1,384 distinct expanded polynomials, 36 monic classes, and five generically regular classes. These raw counts differ from counts after the compiler's proven pruning; the retained classes, not incompatible intermediate denominators, are compared.

For each supplied source the checker independently filters those generic classes by the solvability of (1). It then verifies:

1. Exact equality of the independently enumerated and reported chart classes.
2. The complete coefficient map, every source derivative, the Jacobian, and every emitted invariant identity.
3. Equality of the ideal generated by the source equations with the reported univariate graph ideal, using independently reconstructed reduced lexicographic Gröbner bases. This checks completeness of the inverse assignments, not just their substitution.
4. Every assignment's exact source equality and nonzero Jacobian, and consistency of its approximate preview coordinates.
5. For every branch and slot, equation (2), a nonzero dyadic step, monicity, full-path discriminant and Jacobian nonvanishing, the gcd certificate, and the nonzero resultant of the remaining initial and final factors.

The full-path certificate is an exact coefficient inequality. For each substituted polynomial \(g(u)=g_0+\sum_{j>0}g_ju^j\), the checker requires

\[
|g_0|>\sum_{j>0}|g_j|.
\]

Then \(|g(u)|\ge|g_0|-\sum_{j>0}|g_j|>0\) throughout \([0,1]\). It applies this separately to the discriminant and chart Jacobian. Sample evaluations are additional checks; they do not establish the continuous claim. The test tries dyadic steps \(2^{-1},\ldots,2^{-44}\), and explicitly fails if that replay budget does not produce a certificate. It is not advertised as a complete decision procedure for arbitrary paths.

Boundary regressions include:

* **An interior source collision:** \(X^2-1+2u\) has square-free endpoints but discriminant \(4-8u\), zero at \(u=1/2\).
* **An interior coordinate singularity without source collision:** for \(X(X+a)(X+b)+c\), take \(a=1,b=3/2-u,c=1\). Its chart Jacobian is \(1/2-u\), while its discriminant \(u^4-13u^2/2-343/16\) has no zero on \([0,1]\).
* **Missing chart at a square-free source:** the quartic example in §3 gives the unit ideal.
* **Generic versus source-specific availability:** \(X^3+1\) has four regular charts, although five generic cubic charts exist. The omitted chart's only parameter assignments there have zero Jacobian.
* **Out-of-class input:** the public compiler rejects \(X^2\), whose discriminant vanishes.
* **Selection transport:** the coefficient loop and three factor strokes of §8 return the source but exchange continuously followed roots.
* **Disabled assertions:** running the verifier with `python -O` or `-OO` fails immediately instead of reporting an unchecked success.

The implementation uses Python 3.10 or later and SymPy 1.14.0. The documented Gröbner-basis, polynomial-gcd, discriminant, and exact-root APIs are the symbolic primitives [S3]. Independent here means separate enumeration, reconstruction, and certificate logic; both programs still use the same SymPy arithmetic implementation. The hand proofs above provide a separate justification of the construction. This is not a formally verified algebra library.

`check_gesture_demo.cjs` additionally executes the actual embedded browser input and command handlers with a small DOM test adapter. It checks all 39,039 discrete tick states against independent numeric formula-tree evaluations, root-mark sign and slider orientation, resets, invalid input, and 78 command/range equivalence cases. These finite display tests supplement the exact continuous-path certificates. Native browser hit-testing and keyboard dispatch were not tested; the available browser launcher lacked an executable.

After extracting the archive, run:

```bash
python -m pip install -r requirements.txt
python replay.py
```

The replay regenerates discovery and checks from the supplied input, verifies the recorded results, runs the quadratic calibration and boundary regressions, checks the algebraic coefficient loop, renders the SVG gallery, and validates the generated replay data. If Node.js is available it also runs the embedded-handler checks; otherwise it explicitly records that stage as not run. Open `gesture-demo.html` to manipulate the certified segments, or `drawings/index.html` for static pictures. Individual stages can also be run directly:

```bash
python constructor_search.py fresh_cubic.json -o fresh_cubic.charts.json
python check_discovery.py fresh_cubic.json fresh_cubic.charts.json -o fresh_cubic.checks.json
python check_discovery.py
python render_discovery.py fresh_cubic.charts.json fresh_cubic.checks.json --out drawings
python make_gesture_demo.py fresh_cubic.charts.json fresh_cubic.checks.json -o gesture-demo.html
node check_gesture_demo.cjs
```

The browser replay accepts only the paths certified in the supplied data. Approximate JavaScript arithmetic draws their positions and coefficient labels; it is not used to assert mathematical legality. The algebraic certificates cover every real progress value on each segment. The complete proof supports further admissible gestures, while implementing a general-purpose exact geometric editor lies outside this delivered replay.

## 11. Requirement resolution

| Request | Resolution |
|---|---|
| Precisely specified unbounded subjects and equality | §1: all degree families; finite Gaussian-rational starting specifications; complex intermediate states; coefficient equality. |
| No supplied modes, invariant, edits, parts, query, or workload | §1 and executable JSON; generic formula search precedes the derived actions. |
| Declared search language, device, access, and criterion | §§1–2: binary \(+/\times\) trees, captured scalar motion, source certificates, minimum record count and full rank. |
| Two materially different change families for the same source | §§2–5: both discovered at every source; explicit separating transitions for every degree. |
| Preservation and selected-item meaning | §4: affine direction, complete linear invariants, greatest fixed factor, slot identity and root divisibility. |
| Two useful proposals and trivial baselines | §§6–7: coefficient and root access/maintenance advantages; explicit stasis and replacement comparison. |
| Added genuine user requirement | §8: continuous source-only handle names reject the ordered factor chart and retain two cubic ties. |
| Symmetries and ties | §§2 and 8: precise quotient, retained assignment histories, no unsupported canonical choice. |
| Construction or sharp boundary over the class | Theorems 1–2; guaranteed Horner/factor coverage; partial-chart counterexample; monodromy obstruction. |
| Gesture versus command with full costs | §7: acquisition, exact payload, initialization, caches, path validation, and inspection. |
| Fresh source with interaction withheld | §9 and provenance: single post-freeze hash-derived draw, no interaction fields; backend repair disclosed. |
| Executable input, pictures/replay, independent source checks | §10 and archive: complete source, exact reports, SVG gallery, browser replay, boundary tests. |

No requested issue is left contingent on a future proof or an unimplemented part of the stated discovery procedure. The exclusions are declared limits of the proved model and delivered replay.

## References and evidence

**[S1]** The Stacks Project, [Theorem 10.34.1, Hilbert Nullstellensatz](https://stacks.math.columbia.edu/tag/00FV). Used for the exact emptiness equivalence in §3.

**[S2]** Allen Hatcher, [*Algebraic Topology*, revised §1.3, Covering Spaces](https://pi.math.cornell.edu/~hatcher/AT/ATch1.3rev.pdf). General path-lifting framework; the particular root-exchange obstruction is proved explicitly in §8.

**[S3]** SymPy, [Polynomial manipulation reference, version 1.14.0](https://docs.sympy.org/latest/modules/polys/reference.html). API reference for the exact algebra used in the executable files. The replay pins the version it tested.

**Problem sources.** [Q125's supplied-observation construction](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/be98b48/docs/domain-problems/affine-observation-edits.md) and [the linked pending response directory](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/18feb17/docs/research/responses/pending) motivate the distinction between deriving handles for supplied changes and choosing the changes. The current construction supplies the missing choice under the declared grammar and criterion; it does not assume those earlier edit policies.

**Executable evidence.** `fresh_cubic.provenance.json`, `fresh_cubic.charts.json`, `fresh_cubic.checks.json`, `replay-results.json`, and `SHA256SUMS` record the trial, certificates, verification result, and delivered bytes. The mathematical results in this document are established by their displayed proofs, with these checks as independent finite tests.
