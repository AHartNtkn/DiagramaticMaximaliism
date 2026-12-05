# Q182 round 02 — Derive the distinction before choosing the geometry

## Result

There is a constructive answer for the unary-map fragment specified below. First derive a native normal form that exposes exactly how the proposed inference could fail. Determine which native distinctions the reader must retain to distinguish that failure from success. Only then select a geometric arrangement and an operation that preserve those distinctions.

For a composite with a certified split, this process produces two data: the value of a derived map $f$ and the identity of a state within that value's fibre. The composite preserves the first datum and resets the second. Separating those data into coordinates gives a reason to construct a projection. For a finite permutation, the same native analysis instead requires an invertible successor action and retention of return lengths. The same unknown-coefficient calculation then produces a cyclic action or an involution. Neither the coordinates nor any of those transformations is supplied with the claims.

The decisive inference for the finite-map discriminator is **exhaustion of the state set**, not cancellation of two drawn symbols. Without exhaustion, a projection still proves idempotence, but it need not prove identity.

This is a method for the stated native fragment, with a complete implementation and figures. It is not a decision algorithm for arbitrary mathematical theories, nor a claim that mathematics uniquely determines a picture. The selection of elementary point coordinates is an explicit design choice justified below; the affine interpolation calculation alone would only establish a conditional realization.

## 1. Procedure and native applicability test

This procedure is stated before the worked inputs. The separate file `Q182-02-procedure.md` records the procedure fixed before the exact independently specified inputs. Its SHA-256 digest is

`4c019d606380b44fcaeb5dc48182ac82a8c44fc26e1d9354ef675741430cc0e6`.

The independent specification is `Q182-02-independent-inputs.json`. Related example ideas were discussed before that specification; this is not a blinded experiment. Its independence is concrete: it specifies types, maps, equations, cardinalities and targets, with no coordinates, gestures or geometric interpretation. Expected answers stored for auditing are excluded from the compiler's input whitelist.

### 1.1 Starting information

Supply a typed unary signature, native premises and a target. A finite specimen supplies total tables and exhaustive finite enumerations. The mathematical procedure handles symbolic split laws and finite cardinality premises by the uniform theorem proved below. The executable typed-map branch requires complete finite tables or the supported exact piecewise translations of the natural numbers. Its finite permutation-class branch is a separate bounded enumerator.

Composition words are written outermost first: `s t q r` denotes $s\circ t\circ q\circ r$. It acts on a state by applying $r$, then $q$, then $t$, then $s$. The empty word denotes the identity on its specified type.

The general physical resources are a page, distinguishable labelled marks, and a separate movable cursor. Native state marks remain fixed. For the operational construction we permit two real coordinates and an affine cursor operation with initially unknown coefficients. This is a charged restriction on the realization search, not a theorem about all possible pictures. No input says what the coordinates mean, which native values to align, or whether the cursor should collapse distinctions, cycle, or reverse direction.

### 1.2 Native tests

1. **Check the source.** Check types, totality, stated equations and the completeness declaration for finite enumerations. Reject inconsistent premises as inconsistent; do not call them counterexamples to the conclusion.
2. **Certify native rewriting.** Use the supplied orientation of composition equations only if every rule strictly shortens the word and all typed critical pairs join. Strict length decrease gives termination. Disjoint reductions commute; overlapping reductions are the checked critical pairs. Induction on reduction length then gives confluence. This makes the resulting normal forms certificates of equality in the supplied presentation.
3. **Search the requested word, not a map-name dictionary.** For an endomap word $p$, enumerate every proper nonempty cut $p=uv$. A split certificate is a type-correct cut for which $vu$ reduces to the appropriate identity. Set $g=u$ and $f=v$. These may be composite maps. The search is complete over these finitely many cuts and this certificate test. It is not complete for every semantic consequence of arbitrary map tables or theories.
4. **Compute the native failure condition.** A split certificate gives the exact classification in Section 3. For the target $p=\mathrm{id}$, failure is precisely an unselected state. For $p^2=p$, that same state is permissible. This decision precedes layout.
5. **For permutation return questions, compute native cycles.** Check bijectivity. For a finite class defined by the supported constraints, enumerate its permutations and calculate the least common multiple of their cycle lengths. A proposed exponent fails exactly when a permissible cycle length does not divide it. Return an actual permissible permutation and state when it fails. The implementation bounds class enumeration at seven states; its single-action affine reader construction is for three states.
6. **Distinguish unsupported from false.** Failure to find a split certificate, an unsupported input language, or failure of a chosen physical realization does not refute a theorem. It identifies which certificate or capability the present method lacks.

### 1.3 The design decision, before layout

Derive the native information the reader needs, including information needed in nearby failing cases. Test proposed simplifications against that requirement. Retain a successful case and a close failure in the same construction domain; otherwise a constructor could draw a constant affirmative answer whenever the intended premises hold.

For the split branch, require the figure to preserve each state identity, equality of $f$-values, and the $g$-selected state at each $f$-value. The reader must be able to recover $gf(b)$ at an arbitrary displayed $b$ from source data, without receiving a computed $gf$ table. Section 4 derives coordinate separation from these obligations.

For the permutation branch, preserve each state identity and the successor relation. A count of states alone cannot compute the result of repeated application. A noninjective reset cannot implement a nontrivial permutation. The native cycle structure therefore requires a different action.

Only after these decisions does the affine solver operate. Given three affinely independent reference points and their required native successors, it solves the same six scalar equations for an unknown affine map in every branch. It does not retrieve a projection or rotation matrix by name.

### 1.4 What is human supplied

The designer supplies the source's formal meaning, target and exhaustive-versus-prefix distinction. The mathematical development supplies the split classification, the cycle argument, and the criterion that the figure must support source-faithful local evaluation across nearby failing cases. This symbolic work contributes the invariant, the failure condition and the universal validity argument. The remaining task is to discover and certify a visible interpretation of that work.

The design choices are to make native equality of $f$-values visible by coordinate equality, distinguish remaining states by another coordinate, use a separate cursor, and prefer one uniform affine operation where it exists. Label order, spacing and colour are also discretionary. None is asserted to be forced by the abstract theorem. The contribution is a justified route to this geometry from the native obligations, together with failure tests and an exact realization—not the discovery of the native theorem from pixels.

## 2. Independently specified claim

The first independent input has four primitive maps:

\[
A\xrightarrow{t}C\xrightarrow{s}B\xrightarrow{r}D\xrightarrow{q}A.
\]

Its premises are that all maps are total, $A,B$ are finite with equal cardinality, and

\[
qrst=\mathrm{id}_A.
\]

Its target is

\[
stqr=\mathrm{id}_B.
\]

For the specimen, $A=\{a_0,a_1\}$, $B=\{b_0,b_1\}$, $C=\{c_0,c_1,c_2\}$, and $D=\{d_0,d_1,d_2\}$. The primitive tables are:

| Map | Complete table |
|---|---|
| $t$ | $a_0\mapsto c_2,\ a_1\mapsto c_0$ |
| $s$ | $c_0\mapsto b_0,\ c_1\mapsto b_0,\ c_2\mapsto b_1$ |
| $r$ | $b_0\mapsto d_2,\ b_1\mapsto d_0$ |
| $q$ | $d_0\mapsto a_0,\ d_1\mapsto a_0,\ d_2\mapsto a_1$ |

The cut search runs on `s t q r`:

| Cut | Reverse product | Certified identity? |
|---|---|---|
| $s\mid tqr$ | $tqrs$ | No |
| $st\mid qr$ | $qrst$ | Yes, by the supplied equation |
| $stq\mid r$ | $rstq$ | No |

It therefore derives $g=st:A\to B$, $f=qr:B\to A$, and $p=gf=stqr$. In this specimen the other reverse products also fail semantically: $tqrs(c_1)=c_0\ne c_1$ and $rstq(d_1)=d_0\ne d_1$. The method was not handed maps named “section”, “retraction”, $f$, or $g$.

The resulting source tables are $f(b_0)=a_1, f(b_1)=a_0$ and $g(a_0)=b_1, g(a_1)=b_0$. These tables determine the figure. The target table is not an input to its constructor.

## 3. Exact native classification

Let $f:B\to A$, $g:A\to B$, and $fg=\mathrm{id}_A$. Define

\[
E=B\setminus g(A),\qquad e=f|_E:E\to A.
\]

First, $g$ is injective: $g(a)=g(a')$ implies $a=f(g(a))=f(g(a'))=a'$. Consequently

\[
\Phi:A\sqcup E\longrightarrow B,
\qquad
\Phi(\operatorname{in}_A a)=g(a),\quad
\Phi(\operatorname{in}_E z)=z
\]

is a bijection. Its two restrictions are injective and have disjoint images; their images together equal $B$. Under this bijection,

\[
f\Phi=[\mathrm{id}_A,e],\qquad g=\Phi\operatorname{in}_A.
\]

Thus $p=gf$ fixes every selected state $g(a)$, and every $z\in E$ goes to the selected state $g(e(z))$. The latter differs from $z$, since $z\notin g(A)$.

Conversely, any sets $A,E$ and map $e:E\to A$ give a split pair on $A\sqcup E$ by these formulas. This is an exact classification, not an analogy suggested by a diagram. It yields

\[
\boxed{p=\mathrm{id}_B\iff E=\varnothing},\qquad
\boxed{p^2=p\text{ for every }E}.
\]

For finite $A,B$, the bijection also gives

\[
|B|=|A|+|E|.
\]

Equal finite cardinalities force $E=\varnothing$. Infinite cardinal equality does not justify subtracting the cardinal of $A$; Section 7 gives a concrete counterexample.

This classification determines what the picture has to distinguish before a line, column or cursor motion is chosen. It also contributes the entire logical reason that makes the subsequent visual inference sound. The figure makes that reason recoverable through source marks and an operation.

## 4. From that classification to the geometry

### 4.1 Reject inadequate simplifications

The following are tests against the stated operational reader contract, not claims that each abstraction is useless for every possible proof.

| Proposed retained data or action | Native reason it is inadequate for this contract |
|---|---|
| Only $f(b)$ | An extra state $z$ and $g(f(z))$ have the same retained value although they are distinct states. The changed identity case becomes indistinguishable at that value. |
| Only “selected” versus “unselected” | Two selected states for distinct indices become indistinguishable; the reader cannot recover which state is the output. |
| A reversible action for every split pair | If $z\in E$, then $p(z)=p(g(f(z)))$ although $z\ne g(f(z))$. A reversible action on injectively placed state marks cannot have those endpoints. |
| Only one satisfying equal-size specimen | It has no extras. It does not test whether the proposed reading would incorrectly license the nearby unequal or infinite case. |

The retained datum must therefore separate the value $f(b)$ from the identity of $b$ within that fibre. In a finite specimen, number each fibre with its selected state numbered zero and its other states assigned distinct positive integers. Write that number as $r_b$. Then

\[
b\longmapsto(f(b),r_b)
\]

is injective into $A\times\mathbb N$. Its image need not be the whole product. In these native coordinates,

\[
p:(a,r)\longmapsto(a,0).
\]

This calculation supplies the design reason: one independent datum must persist, and the other must reset. Use equality of the first screen coordinate to expose equality of $f$-values; use the second coordinate to preserve state distinctions that the operation may remove from the cursor position. The geometric idea is obtained here, before solving an affine realization.

### 4.2 Derive the gesture rather than name it

Retain a contrast class with at least two selected states and one extra. Call its reference states $u,v,z$, with

\[
p(u)=u,\quad p(v)=v,\quad p(z)=u,
\qquad u,v,z\text{ distinct}.
\]

A faithful one-dimensional affine realization is impossible. An affine map $x\mapsto ax+b$ fixing two distinct coordinates must have $a=1,b=0$, so it cannot move the coordinate of $z$. The same argument on a line rules out three collinear reference marks in the plane.

Choose the three noncollinear marks as an affine coordinate frame:

\[
\rho(u)=(0,0),\quad\rho(v)=(1,0),\quad\rho(z)=(0,1).
\]

For an unknown map

\[
T(x,y)=(ax+by+c,\ dx+ey+h),
\]

the native constraints require

\[
T(0,0)=(0,0),\quad T(1,0)=(1,0),\quad T(0,1)=(0,0).
\]

Solving gives $c=h=0, a=1, d=b=e=0$, hence

\[
\boxed{T(x,y)=(x,0)}.
\]

Projection is the result. Two dimensions are minimal **for this contrast class within affine actions**. This is not a claim that an individual equal-size specimen requires two dimensions: its marks all lie on the baseline. With only one selected state a constant map on a line may suffice. The general renderer uses the same planar construction for these degenerate cases.

### 4.3 Extend the frame using source data alone

Choose distinct real labels $\alpha(a)$ for the finitely many indices. Put the selected state $g(a)$ at $(\alpha(a),0)$. For each other $b$ with $f(b)=a$, put it at $(\alpha(a),r_b)$, where the positive numbers $r_b$ differ within that fibre. Then

\[
\rho(gf(b))=T(\rho(b))
\]

for every state. This follows directly: both endpoints have first coordinate $\alpha(f(b))$, and the second coordinate of the selected endpoint is zero. Distinct states have distinct coordinates.

The constructor groups states by $f(b)$ and marks the value $g(a)$. It does not test $gf(b)=b$ to decide where to draw a state; it does not use a target verdict. Changing the target from identity to idempotence leaves every mark and the cursor operation unchanged.

Only the cursor moves. Native labels do not merge or change identity. Intermediate animation positions are not assigned native meanings; the certified relation is between the starting and ending state marks.

## 5. The reader's figure and inference

Open `Q182-02-reader.html` before the producer explanation if desired. It is self-contained and displays source premises, legends and fixed native marks, with controls for a separate cursor. It omits compiler verdicts, proof-search traces, the target-composite table, and answer-dependent highlighting. The static views are `Q182-02-composite.svg`, `Q182-02-fibres.svg`, and `Q182-02-permutations.svg`, with PNG copies.

![Source-derived composite figure and its changed finite census](Q182-02-composite.png)

The legend needed for the fibre figure is short:

1. A state dot labelled $b$ is one native value of $B$.
2. Its column header is the native value $f(b)\in A$.
3. The starred state in column $a$ is $g(a)$.
4. Move the separate cursor to that column's starred state.

The header and dot have different display roles. Even when $A=B=S$, the header for $a$ is an index annotation and the dot labelled $a$ names the native state; this does not introduce a second native state with that name.

The reader can decode the complete $f$ table from columns and the complete $g$ table from stars. Starting at $b$, the cursor finishes at the starred state in column $f(b)$, so the endpoint label is $g(f(b))$. This proves the interpretation of the operation without asserting the desired identity.

For the composite specimen there are two columns, exactly one starred state in each, and exactly two states in the exhaustive enumeration. Every state is therefore starred. The operation leaves each selected state fixed, so the reader obtains $stqr(b)=b$ for both $b_0,b_1$.

The universal finite proof uses the same count with arbitrary finite cardinality $n$. There are $n$ distinct selected states because $fg=\mathrm{id}$. The exhaustive state set has $n$ states. A further state would make at least $n+1$, contradicting the census. Therefore every state is selected, and applying the cursor operation fixes every state. The six-state view is a specimen of this argument, not evidence obtained by sampling six arbitrary cases.

A literal dot census requires distinguishable labels at the available display scale. If that resource is insufficient, use a symbolic finite cardinality certificate or an indexed enumeration across pages. A cropped viewport does not establish exhaustiveness.

For $A=B=\varnothing$, there are no state marks; both identities hold vacuously. There is no map from a nonempty $B$ to empty $A$, so that supposed split input is inconsistent. The procedure and tests treat the empty valid case explicitly.

No claim of measured human comprehension is made. The reader argument is a mathematical decoding proof. The artifact tests establish its implemented endpoints and the separation of reader evidence from producer answers.

## 6. A changed hypothesis and a changed inference

The independent input changes $B$ to $\{b_0,b_1,b_2\}$ and adds $r(b_2)=d_0$. It keeps the other primitive entries and $qrst=\mathrm{id}_A$, while removing equal cardinality.

The procedure finds the same split $st\mid qr$. Source evaluation gives

\[
f(b_2)=q(d_0)=a_0,\qquad g(a_0)=s(t(a_0))=b_1.
\]

The constructor therefore draws an extra state $b_2$ in column $a_0$, above the selected state $b_1$. The first cursor application takes $b_2$ to $b_1$, exhibiting a false reverse identity. This is recognized natively, before promising a proof: the complete census is now $3=2+1$.

Now change the requested conclusion to

\[
(stqr)^2=stqr.
\]

No state needs to disappear from the figure and no new geometry is required. After the first application the cursor is on a star; the second application leaves it there. This proves the new target at every displayed state. Universally, the same reading applies at any state of any split pair, including an infinite one, because it uses the local selected-state property and not a census. For an arbitrary infinite split pair this is a schema for an arbitrary state and its selected endpoint, not a claim that all its states have an injective placement on a finite page.

The implementation reruns its native target analysis and checks that its geometric output is identical for the two targets, except for the question presented to the reader. An invalid identity and a valid idempotence are thus read from the same source figure.

## 7. The finite/infinite discriminator

For endomaps of a finite set $S$, set $A=B=S$. The preceding exhaustive census proves

\[
fg=\mathrm{id}_S\Longrightarrow gf=\mathrm{id}_S.
\]

To generate a nearby infinite failure, take the split classification with $A=\mathbb N$, one extra state $E=\{*\}$, and $e(*)=0$. Identify $A\sqcup E$ with $\mathbb N$ by sending $*$ to $0$ and $a\in A$ to $a+1$. Transporting the maps gives exactly

\[
g(n)=n+1,\qquad f(n)=\max(n-1,0).
\]

Directly, $f(g(n))=\max(n,0)=n$ for every natural number. But $g(f(0))=g(0)=1\ne0$. For $n\ge1$, $g(f(n))=n$.

The corresponding scene has selected state $1$ and extra state $0$ in column $0$; column $a\ge1$ has selected state $a+1$. The open continuation is explicit. The cursor starts at $0$ and finishes at $1$, so failure is witnessed in a finite visible portion. A second application stays at $1$, as idempotence requires.

![Equal finite census, unequal finite census, and infinite continuation](Q182-02-fibres.png)

There is no exhaustive finite total to compare with the number of selected states. Equal infinite cardinalities leave the extra state possible. The display therefore does not license the finite exhaustion argument. It does not say that all infinite split pairs fail the reverse identity; the identity maps on $\mathbb N$ provide a counterexample to that overstatement.

The exact formulas, rather than the displayed window, certify the global premise. The implementation composes their interval formulas exactly. It does not infer a universal statement by checking a finite prefix.

## 8. An incompatible outcome from the same procedure

The second independent input specifies the set

\[
S=\{\mathrm{cedar},\mathrm{fern},\mathrm{moss}\},
\]

a total bijection $\rho:S\to S$ with no fixed value, and the target $\rho^9=\mathrm{id}_S$. The specimen is

\[
\mathrm{cedar}\mapsto\mathrm{moss}\mapsto\mathrm{fern}\mapsto\mathrm{cedar}.
\]

No geometry is specified. The supplied input is a primitive permutation with a return query. Its native constraints require an invertible action, so the procedure extracts cycles. A cycle of length two would leave a third state that must be fixed, contrary to the premise. Length one is forbidden. Hence every permissible map is a cycle of length three. There are exactly two labelled choices, each has return exponent three, and nine is a multiple of three.

This native reasoning requires preserving distinctions under the action. A projection with an extra state would violate bijectivity. In one dimension, an affine map of a finite set either preserves its linear order or reverses it; it therefore cannot have a three-cycle. Three affinely independent points permit the required successor action.

Use the same reference coordinates, assigned in the declared label order:

\[
\mathrm{cedar}=(0,0),\quad\mathrm{fern}=(1,0),\quad\mathrm{moss}=(0,1).
\]

The same affine interpolation solver receives the three native successor constraints and derives

\[
C(x,y)=(y,1-x-y).
\]

Calculation gives $C^2(x,y)=(1-x-y,x)$ and $C^3(x,y)=(x,y)$. Its linear part has determinant one; it is invertible. To see its relation to a rotation, let the affine change of coordinates $H$ send cedar, moss and fern respectively to $(1,0)$, $(-1/2,\sqrt3/2)$ and $(-1/2,-\sqrt3/2)$. Then $HCH^{-1}$ and the Euclidean rotation through one third of a turn agree on these three noncollinear points, so they are the same affine map. The original $C$ is not a Euclidean rotation in the right-triangle coordinates, and the figure does not rely on measuring a Euclidean angle.

The reader follows the given successor relation three times and returns to the initial state; three such returns give nine applications. Coverage of every permissible input follows from the preceding native three-state argument, not from viewing one orientation of one triangle. Reversing the cycle gives the inverse action and the same return conclusion.

Now replace “no fixed values” with “at most one fixed value”, keeping the target exponent nine. The native class now has five maps: the two three-cycles and three transpositions with one fixed state. Its least common return exponent is six. The specified changed specimen exchanges cedar and fern and fixes moss.

The same interpolation equations now give

\[
R(x,y)=(1-x-y,y),\qquad R^2=\mathrm{id}.
\]

This is an affine involution with fixed line $2x+y=1$. Nine applications equal one application. The cursor therefore takes cedar to fern after nine steps, refuting the proposed identity. The native counterexample is found before rendering; no change of drawing convention is needed to manufacture the failed return.

![Ninth-return question and its changed native hypothesis](Q182-02-permutations.png)

The selected actions are incompatible in a precise sense. The split contrast action has rank one and is noninjective; these permutation actions are invertible. The three-cycle has order three; the changed specimen has order two. One cannot use the reset reading to justify either permutation return. These are outputs of native analysis and one generic solver, not three matrices supplied as a lookup table.

## 9. An information obstruction and a usable repair

### 9.1 What finitely many queries cannot establish

Suppose a deterministic procedure is given only value-query access to $f,g:\mathbb N\to\mathbb N$, the global premise $fg=\mathrm{id}$, and finitely many answers. It cannot soundly certify $gf=\mathrm{id}$ after terminating on the identity pair.

Run it on $f=g=\mathrm{id}$. Choose $K$ greater than every argument in its finite query transcript. Define

\[
g_K(n)=\begin{cases}n&n<K,\\n+1&n\ge K,\end{cases}
\qquad
f_K(n)=\begin{cases}n&n\le K,\\n-1&n>K.\end{cases}
\]

For $n<K$, $f_K(g_K(n))=n$. For $n\ge K$, $g_K(n)=n+1>K$, so $f_K(g_K(n))=n$. Thus the global premise holds. Both functions also agree with the identity on every queried argument. By induction over the deterministic adaptive queries, the entire transcript is unchanged. Yet

\[
g_K(f_K(K))=K+1\ne K.
\]

A certificate issued from that transcript would therefore be wrong for this pair. This is a finite-query information obstruction. It is not an impossibility theorem about all finite drawings: a finite formula or global certificate can carry information unavailable in an oracle transcript.

### 9.2 Repair with a global return certificate

Supply the missing global information in the form $g^m=\mathrm{id}$ for a known positive integer $m$. Finiteness of the whole state set is no longer necessary.

For an arbitrary state $y$, put $x=g^{m-1}(y)$. Then $g(x)=y$, and the original premise gives $f(y)=f(g(x))=x$. Hence $g(f(y))=g(x)=y$.

This gives a usable finite figure. The law $g^m=\mathrm{id}$ makes $g^{m-1}$ a two-sided inverse of $g$. The first positive return $d$ of $y$ exists and satisfies $d\le m$. The states $y,g(y),\ldots,g^{d-1}(y)$ are distinct: equality at positions $i<j<d$, followed by the inverse of $g^i$, would give the smaller positive return $j-i$. Draw these $d$ states and their $g$-successor edges. The last state $x'=g^{d-1}(y)$ has $g(x')=y$, so $fg=\mathrm{id}$ gives $f(y)=x'$ and hence $gf(y)=y$. At most $m$ state marks are required. Since $y$ was arbitrary, this construction proves the universal conclusion without an exhaustive census of the whole domain. The three-cycle reader panel supplies the orbit geometry for $m=3$.

Here the procedure selects cyclic successor evidence rather than an unavailable exhaustive census of the whole domain. The additional certificate is stated openly; it is not inferred from observing a few returns.

## 10. Alternatives, costs and comparison

### 10.1 Direct symbolic reasoning

The direct finite proof is shorter than the design process: $fg=\mathrm{id}$ makes $g$ injective; an injection between finite sets of equal size is surjective; for every $b$ choose $a$ with $g(a)=b$, obtaining $gf(b)=gfg(a)=g(a)=b$. The empty case is vacuous. The standard separation between a left inverse and the additional surjectivity needed for a right inverse also appears as `Function.LeftInverse.rightInverse_of_surjective` in [Mathlib's function documentation](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Logic/Function/Basic.html#Function.LeftInverse.rightInverse_of_surjective).

There is no claimed speed advantage over this proof. If the intended reader already understands finite injective-implies-surjective reasoning, the symbolic proof requires less setup. The visual construction earns its extra work when the purpose is to expose exactly which states a composite fixes, make the finite/infinite distinction operational, or compare identity with idempotence using the same source data.

### 10.2 Prepared conventions for the same use

| Convention | Available inference and required teaching | Choosing and constructing it |
|---|---|---|
| Complete two-set function diagram, with $f$ and $g$ arrows | Follow $f$ then $g$; identify the $g$-selected states; use a complete finite census. It can establish the same proof. The reader must track the two map directions and the two display roles when the native sets are equal. | Once selected, construction is direct: $\vert A\vert +\vert B\vert $ value marks and $\vert A\vert +\vert B\vert $ directed map incidences, before any merging of reciprocal strokes. Choosing it already assumes that function-following will expose the reason. |
| Sparse incidence or one-hot matrices for $f,g$ | Read unique entries, compose, and use finite rank or permutation reasoning. Sparse storage needs one entry per map argument; a dense pair of matrices uses $2\vert A\vert \vert B\vert $ slots. | This is a complete prepared language. It adds matrix interpretation and, if used, the relevant finite-dimensional theorem. Sparse cost is comparable to arrows; dense storage is not the strongest comparison. |
| Functional digraph of the primitive permutation | Follow directed edges; repeated application is path length; the cycle gives a return. | This is a strong prepared choice for the second input. It has one state vertex and one successor edge per state. There is no claimed asymptotic advantage for the affine triangle. |
| Derived fibre coordinates and reset | Read $f$ by a column and $g$ by its star; move the cursor; use the explicit census only for identity. | Native extraction first identifies what must be preserved and reset. The implementation then uses $\vert B\vert $ state marks, $\vert A\vert $ headers and $\vert A\vert $ selected-state marks, plus guides. The new legend has to be taught. |

The functional-digraph convention and its interpretation of powers as directed paths are explicitly described in the author-hosted [combinatorics chapter, Section 5.5](https://mathweb.ucsd.edu/~ebender/CombText/ch-5.pdf). That is a prepared alternative, not a discovery credited to this method.

The column construction requires $O(\vert A\vert +\vert B\vert )$ work after the relevant native $f,g$ tables are known: group each state once, record one selection per index, and emit one state mark. Evaluating derived words additionally costs their lengths times the relevant domain sizes by table lookup. Cut search, native rewriting and the mathematical classification are selection costs that an already-prepared convention may avoid. The exact affine solve has constant size; it is not the expensive part of discovering the interpretation.

Permutation-class enumeration takes up to $n!$ candidates in this implementation. That is an explicit bounded verification method, not a scalable general theorem prover. The three-state class also has the short direct argument in Section 8, so no computational speed claim depends on enumeration.

### 10.3 Why choose this geometric alternative?

The choice criterion here is to expose the failure distinction with one uniform local operation while preserving source map data. The native reset normal form gives a direct construction satisfying that criterion. Fibre equality becomes coordinate equality; the selected state becomes the zero residual coordinate; the native composite becomes a coordinate reset. A census and a local operation then support two different conclusions without redrawing the source.

Arrows and sparse matrices also work. Native semantics does not force rejection of them. The method justifies a choice and explains its costs; it does not claim a unique or empirically best geometry. For permutation iteration, a prepared cycle diagram may be preferable to teaching affine coordinates. The contribution there is the native decision that a reset is wrong, the exact gesture synthesis, and the changed-hypothesis counterexample.

## 11. Scope, validation and requirement closure

The unrestricted theorems above are proved mathematically. The executable checks audit the finite constructors and exact supported formulas; their finite coverage is not substituted for the proofs.

The supplied implementation checks all 174 nonempty split pairs with $1\le\vert A\vert \le\vert B\vert \le4$, plus the empty pair. For each, it reconstructs both native maps from reader data, verifies distinct state coordinates and exact cursor endpoints, and checks identity and idempotence. It also checks typed rewriting, native renaming, the independent composite cut, the two three-state permutation classes, and exact global interval compositions for tail-shift defects at $0,1,7,1000$. The latter checks operate on whole intervals, not sampled values. Detailed results are in `checks.json`.

The independent input generates five runs: original composite identity, changed composite identity, changed composite idempotence, original ninth-return claim, and changed ninth-return claim. Their results are respectively proved, refuted, proved, proved, refuted. The independent producer record gives the witness and scope for each; the reader record excludes those verdicts. Tests replace expected-answer annotations with nonsense and confirm unchanged compilation.

The reader and static figures are generated from the reader records. `Q182-02-reader-checks.cjs` checks the implemented operation and document contract; `Q182-02-reader-checks.json` records the results. Static PNG views are inspected for readable labels and visible distinctions. No browser-engine execution or human comprehension study is claimed.

| Request | Resolution |
|---|---|
| A principle before choosing geometry | Native failure classification and retained-distinction tests, Sections 1, 3 and 4. |
| Native applicability test before an independent claim | Typed rewrite/cut and native permutation tests precede Section 2; exact input and frozen procedure are separate artifacts. |
| The first geometric decision | Preserve $f(b)$, distinguish states in its fibre, and reset only that distinction; derive coordinate separation before affine solving. |
| Actual reader figure with producer solution concealed | Self-contained reader HTML and three static figure sets, with reader-only data. |
| Native reason and universal coverage | Exact split classification, exhaustive finite census, and the three-state cycle argument. |
| A close false case | One additional finite state; the prescribed infinite shift; the changed permutation condition. |
| Change the inference and have the procedure react | Identity becomes idempotence with the same source figure and a different evidential requirement. |
| A real incompatible visual inference | Noninjective reset versus invertible order-three/order-two actions, all derived by the same interpolation solver. |
| Sound obstruction and usable repair | Finite-query impossibility on $\mathbb N$; a global return certificate yields a finite orbit proof for arbitrary selected state. |
| Alternatives and costs | Direct proof, complete arrows, sparse/dense matrices, and functional digraphs compared in Section 10. |
| Human contributions and limits | Native classification, coordinate conventions and affine preference disclosed; unsupported input is distinct from falsehood. |

The remaining limitations define the result's scope: arbitrary native theories may lack the supplied certificates; not every permutation has the implemented three-point affine scene; a finite page cannot provide an exhaustive literal dot census of an infinite set. None is used as an unproved premise of the claimed construction. The information obstruction includes the additional certificate and argument that repair it.

## 12. Reproduce

From the unpacked package directory, run:

```sh
python3 q182_native_first.py --self-test
python3 q182_native_first.py --compile Q182-02-independent-inputs.json --output independent-compiled.json --reader-data independent-reader.json
node Q182-02-build-figures.cjs
node Q182-02-reader-checks.cjs
```

The native compiler uses only the Python standard library. The figure builder and its rendering dependency are documented in `README.md`; the completed HTML, SVG and PNG artifacts are supplied, so opening the result does not require regenerating it.

## Project context

This resolves the distinction raised in the attached request and the project's [visual-proof methods note](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/docs/domain-problems/visual-proofs.md): selecting a depiction and solving its internal proof obligations is a conditional construction. The additional step here is the native failure classification and the resulting decision about which data to preserve, which distinction an operation may erase, and when a census is indispensable. The affine calculation is then the realization certificate.

The earlier [fixed-strand response](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/docs/research/responses/pending/Q182-resolution-package.zip) does not establish this first decision. Its results are not used as premises of the present proof. The project's [construction-guard note](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/docs/toolkit/constructing-proof-and-reference-figures.md) remains relevant to checking a reader interpretation once chosen; Sections 3–4 supply the preceding native design step for this result.
